---
name: issue-workflow
description: >
  Slash uniquement. À utiliser seulement quand l'utilisateur lance explicitement /issue-workflow avec
  le nom ou l'URL Notion d'un pitch. Mène un pitch PM jusqu'aux issues GitHub en trois phases, chacune
  avec des conditions de sortie à prouver : analyse (capture du pitch, scénarios de toutes les tâches, relus par
  l'utilisateur en une fois, par annotation), parcours et vue d'ensemble (phase optionnelle), création des issues. Reprenable : relancer la commande continue là où on s'est arrêté. Ne jamais
  déclencher depuis une demande en langage naturel.
disable-model-invocation: true
allowed-tools: Bash(gh *), Bash(git *), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/skills/build-scenario-overview/scripts/*), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/skills/issue-workflow/scripts/*), Read, Write, Edit, Glob, Grep, Agent, AskUserQuestion, Skill, Artifact, mcp__claude_ai_Notion__notion-fetch, mcp__claude_ai_Notion__notion-query-data-sources, mcp__claude_ai_Notion__notion-update-page, mcp__claude_ai_Notion__notion-create-pages
---

# Workflow du pitch aux issues

But : passer d'un pitch Notion à une issue GitHub par tâche, avec des scénarios et des parcours validés
par l'utilisateur. Ensuite chaque issue s'implémente avec `/feature-implementation-workflow <issue>`.

Entrée : `/issue-workflow <nom-ou-url-notion-du-pitch> [--phase <nom>] [--update]`. Sans `--phase`, le run
reprend là où le fichier d'état l'indique.

`--update` ne lance aucune phase : il met à jour la base de tâches du pitch dans Notion (lien des issues,
`Progress` déduit du statut GitHub, tâches modifiées si l'analyse l'a décidé) et rafraîchit la barre
d'avancement du milestone. Lis `${CLAUDE_PLUGIN_ROOT}/skills/issue-workflow/references/update-notion.md` et
suis-le, puis arrête-toi. Il est répétable, après la phase 3.

Le workflow a trois phases. Chaque phase a un but et des conditions de sortie : elle se termine seulement
quand elles sont vraies et prouvées. Ensuite l'utilisateur décide de continuer. Lis le fichier d'une phase
quand tu y entres, pas avant.

| # | Phase | Skill utilisé | Fichier |
|---|---|---|---|
| 1 | Capturer le pitch, analyser et écrire les scénarios de toutes les tâches, puis review annotée de l'utilisateur | `capture-pitch`, `analyze-pitch`, `/plannotator-annotate` | `1-analyse.md` |
| 2 | **Optionnelle.** Valider les parcours, construire et publier la vue d'ensemble | `build-scenario-overview` | `2-parcours.md` |
| 3 | Créer une issue par tâche, puis mettre à jour l'analyse (et la page si la phase 2 a eu lieu) | `tnx-plan-create-issue`, `analyze-pitch`, `build-scenario-overview` | `3-issues.md` |

Au lancement, tu demandes si l'utilisateur veut la review annotée avec Plannotator ou valider dans le chat. En phase 1, tu écris tous les scénarios sans poser de question tâche par tâche. L'utilisateur relit l'analyse
une seule fois, à la fin, en annotant `<slug>.analysis.md` avec `/plannotator-annotate` (la review de diff
`/plannotator-review` ne convient pas à un fichier markdown). Les annotations déclenchent les corrections.

La phase 2 est la seule phase optionnelle. À la fin de la phase 1, l'utilisateur choisit de la faire ou de
la sauter (voir « Passage d'une phase à l'autre »). Sautée, il n'y a ni parcours, ni vue d'ensemble, ni page :
la phase 3 crée les issues à partir de l'analyse seule.

Fichiers de phase : `${CLAUDE_PLUGIN_ROOT}/skills/issue-workflow/references/phases/`.

## Skills appelés

Les skills `capture-pitch`, `analyze-pitch` et `build-scenario-overview` sont en slash uniquement. Lis
leur `SKILL.md` dans `${CLAUDE_PLUGIN_ROOT}/skills/<nom>/SKILL.md` et suis-le, avec les écarts écrits dans
le fichier de phase. Ne recopie pas leurs règles.

Les fichiers du pitch sont dans `.claude/plans/pitch/`, relatif au dossier de travail courant
(`backend/` ou `frontend/`). Le workflow s'exécute toujours depuis le même dossier.

## Fichier d'état

`.claude/plans/pitch/<slug>.workflow.md`, créé en phase 1, tenu à jour par chaque phase. C'est la mémoire
du workflow : il permet la reprise. Il joue le rôle du fichier de run de
`${CLAUDE_PLUGIN_ROOT}/shared/run-state.md` : mêmes moments d'écriture (passage de phase avant la question,
puis après chaque décision validée) et même règle `--phase`. Ajoute-y `status: ready | in-progress | done` et
`next_action: <une phrase>`.

```markdown
---
pitch: <slug>
phase: analyse | parcours | issues | done   # prochaine phase à lancer
milestone: <titre ou numéro, ou none>
updated_at: <AAAA-MM-JJ HH:mm>
review: a-faire | en-cours | approuvee | sautee   # review annotée de l'analyse (phase 1) ; sautee = validation dans le chat, sans Plannotator
parcours_phase: a-decider | faite | sautee   # phase 2 optionnelle ; a-decider jusqu'au choix de fin de phase 1
page_validee: non | oui | n/a   # scénarios validés sur la page (phase 2) ; n/a si la phase 2 est sautée
---

## Réglages communs
<rempli en phase 3 : milestone, équipe, labels, priorité par niveau MoSCoW, planning, assignation>

## Tâches

| n | Titre | Lot | MoSCoW | Scénarios validés | Issue |
|---|---|---|---|---|---|
| 1 | ... | 1 | Must | non | — |

## Parcours

| id | Titre | Validé | Problème couvert | Candidat e2e |
|---|---|---|---|---|
| p1 | ... | non | — | — |
```

Le tableau `Tâches` est rempli en phase 1, le tableau `Parcours` en phase 2 (absent si la phase 2 est sautée).
`Scénarios validés` : `oui`, `non` ou `hors périmètre`. `Issue` : `#<numéro>`, `existante #<numéro>`,
`aucune (choix)` ou `—`. Les numéros `n` sont ceux du tableau du pitch.

## Passage d'une phase à l'autre

À la fin d'une phase :

1. Affiche les conditions de sortie en liste. Chaque ligne : ✅ ou ❌, et la preuve en quelques mots
   (fichier et section, commande et résultat). Une condition sans preuve est ❌.
2. Tout est ✅ : mets à jour `phase:` dans le fichier d'état, puis pose une seule `AskUserQuestion` :
   `Clear, puis passer à la phase <n+1>` / `Passer à la phase <n+1>` / `Refaire quelque chose` /
   `Arrêter`. Recommande `Clear` après la phase 1 ; recommande `Passer` sinon.
3. Un ❌ : corrige-le, ou reviens à la phase qui possède la cause. Ne propose jamais de continuer avec un ❌.

**Fin de la phase 1 (choix sur la phase 2).** La question de l'étape 2 a d'autres options :
`Passer à la phase 2 (parcours et vue d'ensemble)` / `Sauter la phase 2, créer les issues (phase 3)` /
`Refaire quelque chose` / `Arrêter` (ajoute `Clear, puis …` devant la réponse choisie si tu le recommandes).
Recommande de **faire** la phase 2 quand le pitch a plusieurs tâches liées ou plusieurs rôles ; recommande de la
**sauter** pour un pitch court (1 à 3 tâches) ou sans enchaînement entre tâches. Écris le choix dans le fichier
d'état avant la suite :
- Faire : `parcours_phase: faite` quand la phase 2 est terminée, `phase: parcours` d'ici là.
- Sauter : `parcours_phase: sautee`, `page_validee: n/a`, `phase: issues`. Dis que les scénarios ne seront donc
  pas relus sur une page : ils sont validés par la review annotée de la phase 1, et les corps d'issue sont
  validés en phase 3.

À part la phase 2 choisie ainsi, ne saute jamais une phase et ne commence jamais la suivante avant ce passage.

## Garder un contexte léger

Tout le workflow se joue en une session. Les fichiers sont la mémoire (capture, analyse, vue d'ensemble,
fichier d'état, GitHub) : un `/clear` ne perd rien si tout est écrit. On n'utilise pas `/compact` : un
résumé perd des détails et garde un souvenir périmé.

- **Avant chaque gate** : toute décision de l'utilisateur est écrite dans un fichier. C'est une condition
  de sortie de chaque phase.
- **Sur `Clear`** : dis à l'utilisateur de lancer `/clear` (le modèle ne peut pas le faire), puis de relancer
  `/issue-workflow <pitch>`. Arrête-toi. Au retour, suis « Reprise ».
- **Subagents** : pour lire beaucoup et rendre peu (code du lexique et des lots de tâches en phase 1).
  Les questions et les décisions restent dans l'agent principal, ainsi que toute la phase 3 (écritures
  GitHub irréversibles).
- Après un `/clear`, fais confiance aux fichiers, jamais au souvenir.

## Reprise

1. Lis `.claude/plans/pitch/<slug>.workflow.md`. Absent : commence à la phase 1.
2. Ne fais pas confiance à `phase:`. Revérifie les conditions de sortie de la phase juste avant. Si l'une
   échoue, reviens à cette phase et dis pourquoi. Si `parcours_phase: sautee`, la phase 2 n'est pas « la phase
   juste avant » la phase 3 : revérifie la phase 1, et ne réclame rien de la phase 2. Si `review: en-cours`,
   reprends à l'étape « Review annotée » de la phase 1 : redonne la commande `/plannotator-annotate`. Si `review: sautee`, reprends à « Validation dans le chat ».
3. `--phase <nom>` : l'utilisateur choisit la phase. Dis quelles conditions des phases précédentes ne sont
   pas prouvées, sans bloquer, et mets `phase:` à jour.
4. Dis à l'utilisateur où le run reprend (phase et `next_action`), puis continue.

## Règles

- Réponds en français. Les issues (titre, corps, commentaires) sont en anglais simple.
- Le produit s'appelle Tennaxia (règle de nommage de `AGENTS.md`).
- Les lots et les tâches viennent du tableau « Main User Tasks » du pitch. Ne les redécoupe pas, ne les
  renomme pas, n'en ajoute pas, n'en fusionne pas. Un changement est une demande au PM : note-la dans
  `Questions ouvertes` de l'analyse. Le travail du workflow porte sur les scénarios et les parcours.
- N'invente jamais un scénario, une règle métier ou un numéro d'issue. Un cas que le pitch ne dit pas est
  une proposition : l'utilisateur décide. Une capacité absente du pitch devient une question pour le PM
  dans `Questions ouvertes`, jamais une tâche.
- Une question dont le code connaît la réponse ne se pose pas. Explore d'abord, ne demande que des décisions.
- Une seule question à la fois avec `AskUserQuestion`. La réponse recommandée est la première option.
- Aucune écriture sur Notion, sauf en mode `--update` : seulement le tableau des tâches du pitch (base « Hill Chart ») et ses lignes, après un oui. Jamais le reste de la page. Avant la phase 3, aucune écriture sur GitHub. Les actions vers l'extérieur
  (créer des issues, publier la page) n'ont lieu qu'après un oui donné dans la phase.
- La capture n'est jamais modifiée. Les corrections vont dans l'analyse.
