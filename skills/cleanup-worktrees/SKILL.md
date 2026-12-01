---
name: cleanup-worktrees
description: Slash-only. À utiliser uniquement quand l'utilisateur lance /cleanup-worktrees. Audite les workspaces Orca du repo (review-<n>, qa-<n>, branches de feature), classe chacun (safe, review, wip, keep) selon la PR, le travail non commité, les commits non poussés et l'activité, puis supprime après accord seulement ceux qui ne perdent rien. Récupère de l'espace disque. Ne jamais déclencher depuis une demande en langage naturel.
disable-model-invocation: true
argument-hint: "[--idle-days N]"
allowed-tools: Bash(python3 *), Bash(git *), Bash(gh *), Bash(orca-ide *), Bash(orca *), Bash(/home/jcontent/.config/orca/linux-orca-cli-shim/orca *), Bash(df *), Bash(du *), Read, AskUserQuestion
---

# Nettoyer les workspaces Orca

`review-workflow`, `qa-workflow` et les features créent un workspace par PR. Ils s'accumulent
(`node_modules` dans chacun). Ce skill récupère le disque sans perdre de travail.

Travail non commité = perdu à la suppression. Un workspace propre dont la branche existe encore se
recrée. Les portes ci-dessous sont la seule revue : personne ne relit une suppression.

## Étapes

1. **Mesurer avant.** `df -h /home` (note la ligne).

2. **Auditer.** Lance le script, depuis le checkout principal du repo (jamais depuis un workspace enfant) :

   ```bash
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/cleanup-worktrees/scripts/audit.py [--idle-days N]
   ```

   Il lit les chemins dans Orca (`orca worktree list` et `ps`), jamais tapés à la main. Défaut :
   `--idle-days 14`. Il ne supprime rien. Les buckets sont des **conseils**, pas des permissions :

   | Bucket | Sens | Suite |
   |---|---|---|
   | `keep` | checkout principal, épinglé, workspace parent (Review, QA, Shaping), workspace courant, terminal ou agent actif, activité récente | ne pas toucher |
   | `safe` | PR mergée, rien de modifié ni de non poussé, aucun terminal actif | supprimable |
   | `review` | propre, mais PR non mergée (ouverte, fermée ou absente) et inactif | décision de l'utilisateur |
   | `wip` | fichiers modifiés, ou commits non poussés sans PR mergée | jamais supprimé sans décision explicite |

3. **Présenter le tableau** en français : une ligne par workspace avec bucket, taille, PR, raison. Dis le
   total récupérable (`safe`). Ne fais pas de résumé de plus.

4. **Demander quoi supprimer** (`AskUserQuestion`, cases multiples) :
   - `safe` : proposé en un bloc ("tous les `safe`, X MB").
   - `review` : un par un, avec la PR et l'âge. Pour un workspace de PR fermée sans merge, rappelle que
     la branche reste sur GitHub.
   - `wip` : montre `git -C <path> status --short` et `git -C <path> log origin/main..HEAD --oneline`
     d'abord. N'offre la suppression qu'avec un avertissement clair : le travail non commité est
     perdu. Les fichiers `scratch` (non suivis) : nomme-les.
   - `keep` : jamais proposé.

5. **Supprimer** les workspaces confirmés, un par un, avec Orca (il garde l'état de l'interface cohérent) :

   ```bash
   ORCA=${ORCA_CLI_COMMAND:-orca-ide}
   $ORCA worktree rm --worktree "id:<id du JSON>" --json
   ```

   - Pas de `--force` sauf pour un `wip` que l'utilisateur a explicitement condamné.
   - Pas de `--delete-branch`. La branche locale est gardée : aucun commit perdu.
   - Si la commande refuse, rapporte l'erreur. Ne contourne pas avec `rm -rf`.
   - Ne tue jamais un processus pour libérer un workspace actif : reclasse-le en `keep`.

6. **Mesurer après.** `df -h /home`, puis relance le script pour confirmer la liste restante.

## Réponse

`df` avant et après avec l'espace récupéré, la liste des workspaces supprimés, et pour chaque workspace
gardé une raison en une ligne (actif, épinglé, travail non commité, décision de l'utilisateur).

## Règles

- Jamais de suppression en dehors d'Orca (`rm -rf`, `git worktree remove`) : l'interface perdrait la trace.
- Le bucket est un conseil. Un workspace que l'utilisateur ouvre ou épingle gagne toujours.
- Aucun workspace sans PR et sans commit propre n'est `safe` : il va en `review`.
- Ne touche jamais au repo `main` ni aux workspaces parents.
