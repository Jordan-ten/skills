---
name: analyze-pitch
description: Slash-only. À utiliser uniquement quand l'utilisateur lance explicitement /analyze-pitch avec le nom d'un pitch capturé. Lit une capture locale de pitch et écrit une analyse (résumé, lexique ancré dans le code, scénarios Given/When/Then en blocs gherkin, filtrés par MoSCoW. L'analyse est toujours écrite en français). Ne jamais déclencher depuis une demande en langage naturel.
disable-model-invocation: true
allowed-tools: Read, Write, Bash, Glob, Grep, AskUserQuestion
---

# Analyze Pitch

Les fichiers de pitch sont dans `.claude/plans/pitch/`, relatif au répertoire de travail courant (`backend/` ou `frontend/`).

Transforme une capture locale de pitch en contexte métier : résumé, lexique, scénarios. Aucun détail d'implémentation technique.

La capture est faite par `/capture-pitch`. Ce skill n'appelle jamais Notion.

## Arguments

`$ARGUMENTS` — nom du pitch ou chemin d'une capture, puis des options. Si le pitch est vide, liste `.claude/plans/pitch/*.md` (sans `*.analysis.md`) et demande à l'utilisateur de choisir.

Option : `--milestone <title|number>` — compare les tâches choisies avec les issues d'un milestone GitHub existant, puis écrit ou met à jour la section `Milestone` de l'analyse (issue en lien et statut du board de chaque tâche). Sans cette option, le skill n'appelle jamais GitHub.

Si aucune capture n'existe, dis à l'utilisateur de lancer `/capture-pitch` d'abord et arrête-toi.

## Étapes

1. **Lire la capture.** `.claude/plans/pitch/<pitch-slug>.md`. Montre sa date `fetched_at` à l'utilisateur. Si le pitch a pu changer depuis, propose un rafraîchissement avec `/capture-pitch`.
2. **Demander les niveaux MoSCoW.** Montre les tâches groupées par catégorie avec leur priorité. Demande quels niveaux garder (`1 = Must`, `2 = Should`, `3 = Could`, `4 = Won't` ; réponses comme « 1 », « 1 et 2 », « tous »). Continue avec les tâches choisies seulement.
3. **Lire le code pour le lexique et le comportement actuel.** Fais-le en silence. Dans `backend/src/` et `frontend/src/` :
   - trouve le ou les modules NestJS du pitch (`src/<domain>/`) ;
   - note les noms déjà utilisés : entités, propriétés, types GraphQL, services, queues ;
   - note ce que le produit fait déjà sur les flux que le pitch change : ce qu'un utilisateur peut faire
     aujourd'hui, et ce qui manque. C'est la section `Current behavior`.
   Utilise ces noms dans les scénarios. Ne garde dans le lexique que les termes essentiels (voir les règles). N'invente pas un nouveau mot quand le code en a déjà un.
4. **Vérifier le milestone (seulement avec `--milestone`).** Lis entièrement `../tnx-plan-refine-issue/references/milestone-context.md` et suis son contrat pour le milestone donné. Puis, pour chaque tâche choisie, cherche une issue ouverte ou fermée du milestone qui la couvre déjà. Compare sur le sens, pas seulement sur les mots. Note le numéro de l'issue et son statut sur le board (voir la section `Milestone`).
   **Mets à jour la section `Milestone` de l'analyse** : crée-la si elle n'existe pas ; sinon rafraîchis-la. Une ligne par tâche choisie avec son niveau MoSCoW, le nom de la tâche, l'issue en lien (`[#n](url)`) et son statut actuel sur le board, relu avec `gh issue view <n> --json projectItems`. Une issue ajoutée au milestone depuis la dernière fois ajoute une ligne ; un statut qui a changé est remplacé ; une issue qui n'est plus dans le milestone perd sa ligne. Mets aussi à jour `milestone:` dans l'en-tête. Ne change aucun scénario à cause de cela. Ne modifie rien sur GitHub.
5. **Écrire l'analyse.** Chemin : `.claude/plans/pitch/<pitch-slug>.analysis.md`. Écris le fichier tout de suite, avant tout retour. N'écrase une analyse existante qu'après avoir prévenu l'utilisateur.
6. **Itérer.** Donne le chemin, les titres de sections et le nombre de scénarios. Demande des corrections (scénario, terme du lexique, périmètre). Mets à jour le fichier et redemande jusqu'à ce que l'utilisateur dise « ok ».

## Format du fichier

````markdown
---
capture: <pitch-slug>.md
capture_fetched_at: <valeur de la capture>
moscow: [<niveaux retenus>]
milestone: <titre ou numéro, seulement avec --milestone>
generated_at: <AAAA-MM-JJ HH:mm>
---

# Analyse : <titre du pitch>

## Résumé

<8 lignes au plus pour toute la section, une ligne par champ.>

- **Problème** : <1 ligne : qui est bloqué, et par quoi>
- **Solution proposée** : <1 ligne : ce qui change pour l'utilisateur>
- **Dans le périmètre** : <1 ligne, ou quelques mots par élément>
- **Hors périmètre** : <1 ligne, ou quelques mots par élément>
- **Contraintes clés** : <1 ligne, seulement les contraintes qui changent un scénario>

## Comportement actuel

<Ce que le produit fait aujourd'hui sur les flux que ce pitch change, rien d'autre : pas ce qui manque, pas ce que le pitch ajoute.
5 puces au plus, une ligne chacune. Enlève toute la section quand le pitch n'ajoute que des flux neufs.>

- <Tâche ou flux> : <ce que le produit fait aujourd'hui>

## Lexique

| | Terme PM | Dans le code | Note |
|---|----------|--------------|------|
| 🔀 | <terme du pitch> | `<NomDansLeCode>` | <8 mots au plus> |
| 🆕 | <terme du pitch> | — | <ce que c'est> |

## Milestone

Seulement avec `--milestone`. Enlève la section sinon.

**Avancement : <n> %**

<barre de 20 carrés : 🟩 faits, ⬜ restants>

_Must n % (poids p) · Should n % (poids p) · …_

| MoSCoW | Tâche | Issue | Statut |
|--------|-------|-------|--------|
| Must | [<nom de la tâche>](#<ancre>) | [#123](<url de l'issue>) | In development |

## Tâches retenues (MoSCoW <niveaux>)

### <Catégorie>

- [Must] <tâche>

## Scénarios

### <Titre de la tâche>

**Contexte** : <2 lignes au plus. Qui fait quoi : un rôle, un verbe au présent, un complément. Puis le
pourquoi en quelques mots, seulement s'il n'est pas évident.>

#### Nominal case — <titre court du scénario>

ORIGIN <pitch | deduced> · CHECK <e2e | unit | manual>

```gherkin
Given <état initial>
When <intention de l'utilisateur>
Then <résultat observable>
```

#### Edge case — <titre court du scénario> (si le pitch en dit assez)

ORIGIN deduced · CHECK manual

```gherkin
Given <état initial>
And <autre état>
When <intention de l'utilisateur>
Then <résultat observable>
```

<details open>
<summary>Questions ouvertes (<nombre de questions>)</summary>

> **[Domaine]** Question précise ?
> _Pourquoi ça compte_ : raison courte

</details>

<details>
<summary>Décisions (<nombre de blocs>)</summary>

Légende : ✅ ajouté · ❌ retiré · ✏️ modifié · ⏳ à trancher

#### ✅ Tâche <n> · <objet en quelques mots>
```diff
+ <ce qui est ajouté>
```

#### ❌ Tâche <n> · <objet en quelques mots>
```diff
- <ce qui est retiré> : <raison>
```

#### ✏️ Tâche <n> · <objet en quelques mots>
```diff
- <avant>
+ <après>
```

#### ⏳ Tâche <n> · <objet en quelques mots>
```diff
@@ <question : le fait du code, puis la question> @@
  Recommandé : <ta réponse recommandée>
```

</details>
````

## Règles

- Comportement observable seulement : pas de noms de tables, de resolvers ou de migrations.
- **`Lexique` : seulement les termes essentiels, pas tous les termes.** Un terme est essentiel quand un
  scénario ou une issue l'emploie et qu'un lecteur le comprendrait mal sans la ligne. Il faut en plus qu'il
  soit nouveau ou différent du code. `🔀` : le code utilise un autre mot que le pitch. `🆕` : le mot n'existe
  pas encore dans le code. Pas de ligne pour un terme que le pitch et le code disent pareil, ni pour un terme
  secondaire, ni pour un détail du code (constante, champ, service). 8 lignes au plus ; au-delà, garde les
  plus utiles. Une icône, trois colonnes, une ligne par terme. `Dans le code` : un seul nom, en code (`—` pour
  🆕), jamais un chemin de fichier ni une liste de noms. `Note` : 8 mots au plus, ou vide. Les 🆕 viennent en
  dernier.
- **`Tâches retenues` : seulement la liste des tâches gardées, par catégorie.** Une puce par tâche, avec son
  niveau MoSCoW. Pas de commentaire, pas de ligne « sans scénario » : une tâche hors périmètre n'est pas listée
  (sa raison est dans `Décisions`).
- **`Milestone` : une barre d'avancement, puis quatre colonnes.** La barre vient de `python3 ${CLAUDE_PLUGIN_ROOT}/skills/issue-workflow/scripts/milestone_progress.py <analyse> --write` : lance-le après chaque mise à jour du tableau, ne la calcule jamais à la main (Must 75 %, Should 20 %, Could 5 %, selon les statuts ; règles dans `issue-workflow/references/update-notion.md`). `MoSCoW` : la première colonne, `Must`, `Should` ou `Could` (jamais `Won't`, une tâche écartée n'a pas de ligne). `Tâche` : le nom de la tâche en lien vers sa section dans `Scénarios` (`[nom](#ancre)`), sans autre texte. L'ancre est le titre `### Tâche <n> — <nom>` en minuscules, sans ponctuation, avec des tirets à la place des espaces (`tâche-1--detect-the-variable-placeholders`). `Issue` : un lien markdown
  `[#123](url)` ; l'url est `gh repo view --json url -q .url` plus `/issues/123`. `Statut` : le statut de la
  tâche sur le board « Tennaxia ESG », pas ouvert ou fermé. Lis-le avec
  `gh issue view <n> --json projectItems --jq '.projectItems[].status.name'`. Les statuts possibles sont :
  `Task List`, `In development`, `Ready for review`, `To be tested`, `To be fixed`, `To be deployed (prod)`,
  `Deployed, changelog pending`, `Completed`, `Aborted`. Une issue qui n'est pas sur le board : `Sans statut`.
  Pas de colonne `Note`. Pas de ligne `Tâches sans issue`, pas de commentaire. Une tâche gardée sans issue garde sa ligne,
  avec `—` dans `Issue` et `Statut`. Une tâche hors périmètre n'a pas de ligne.
- **`Questions ouvertes` est une section repliable, à la fin du fichier, sans titre `##`**, juste avant `Décisions` :
  un bloc `<details>` avec `<summary>Questions ouvertes (n)</summary>`. Ouvre-le (`<details open>`) s'il y a au
  moins une question ; sinon laisse-le replié, avec `_Aucune question ouverte._` dedans. Mêmes lignes vides que
  pour `Décisions`.
- **`Décisions` est une section repliée, à la fin du fichier, sans titre `##`** : un bloc `<details>` avec `<summary>Décisions (n)</summary>`, `n` étant
  le nombre de blocs. Garde une ligne vide après `</summary>` et avant `</details>`, sinon le markdown ne
  s'affiche pas. S'il reste un bloc ⏳, écris `<details open>` : l'utilisateur doit le voir à la review.
- **`Décisions` : seulement ce que les scénarios ne montrent pas.** Un bloc par décision, jamais un paragraphe :
  un titre (statut, tâche, objet), puis un bloc ` ```diff ` qui porte la couleur du statut : `+` (vert) pour ✅,
  `-` (rouge) pour ❌, un `-` puis un `+` (avant, après) pour ✏️, `@@ … @@` pour ⏳. Dans le bloc, seulement la
  ligne qui change : pas de clé, pas de date, pas d'identifiant, pas de version.
  - ✅ **ajouté** : une tâche que l'utilisateur ajoute, ou la priorité MoSCoW d'une tâche sans valeur dans
    Notion (`+ Priorité Must`).
  - ❌ **retiré** : une tâche hors périmètre, un scénario ou un champ écarté. La raison est sur la même ligne,
    après `:`, et elle est obligatoire.
  - ✏️ **modifié** : un renommage de tâche (garde l'ancien titre), ou une décision qui change un choix déjà écrit.
  - ⏳ **à trancher** : ce qui attend l'utilisateur. Quand il répond, le bloc devient un ✅, ❌ ou ✏️, ou disparaît
    si la réponse est déjà dans un scénario.
  - **Pas de ✅ qui répète un scénario ou une règle déjà écrits ailleurs** (limite, format de saisie, ordre…).
  - L'analyse garde l'état courant : une décision qui change se modifie sur place. L'historique n'est pas gardé.
- **`Comportement actuel` dit ce qui existe déjà**, en 5 puces au plus, une ligne chacune, en comportement
  visible par l'utilisateur. Une puce par tâche qui change un flux existant. Ancré dans le code lu à
  l'étape 3, jamais deviné : un comportement que le code ne montre pas ne s'écrit pas. Quand le pitch
  ne crée que du neuf, enlève la section. Elle alimente le `Previous behavior` des issues (phase 5).
- **`Résumé` reste court** : 8 lignes au plus, une ligne par champ. Pas de paragraphe, pas de
  reprise du pitch, pas de redite de ce que disent le lexique ou les scénarios. Le `Problème` tient
  en une ligne : qui est bloqué, et par quoi. Le détail vit dans les scénarios.
- **Un scénario = un titre, une ligne de méta, un bloc gherkin.** Titre en `####` : `Nominal case`,
  `Edge case` ou `Error case` — ces trois libellés restent en anglais, comme les mots-clés Gherkin, parce
  que les issues et les autres skills les lisent. Puis un tiret et un titre court, en français. Sous le titre, une seule ligne
  `ORIGIN <pitch | deduced> · CHECK <mode>`. Puis les étapes dans un bloc ` ```gherkin `, avec les
  mots-clés `Given`, `When`, `Then` (et `And` pour une étape de plus), un seul par ligne.
- **Rien d'autre dans le bloc gherkin** : ni `ORIGIN`, ni `CHECK`, ni commentaire. Le bloc garde la même
  forme dans l'issue (phase 5 du workflow) : seul son texte est traduit en anglais simple.
- `CHECK` est ajouté quand les scénarios sont validés, pas dans le premier jet.
- `ORIGIN pitch` : le texte du pitch (capture ou sous-pages) dit ce comportement. `ORIGIN deduced` : il
  vient du code, de l'analyse ou du bon sens, le pitch ne le dit pas. Dans le doute, `deduced`. Le PM
  relira les scénarios `deduced`.
- Un `When` dit ce que l'utilisateur veut faire, pas où il clique (pas de nom de bouton ni de champ).
- Peu de scénarios, bien choisis : un cas limite seulement s'il change le résultat visible.
- Au moins un scénario nominal par tâche choisie.
- Sans `--milestone`, n'appelle pas GitHub.
- Une correspondance avec un milestone est un indice pour l'utilisateur. Ne retire jamais une tâche ou un scénario parce qu'une issue semble le couvrir.
- Ne modifie jamais le fichier de capture. Les corrections vont dans l'analyse.
- **L'analyse s'écrit toujours en français**, quelle que soit la langue du pitch : titres de sections,
  texte, titres de scénarios et étapes `Given` / `When` / `Then`. Restent en anglais : les clés de
  l'en-tête, `ORIGIN`, `CHECK`, les mots-clés Gherkin et les libellés `Nominal case` / `Edge case` /
  `Error case`. La traduction en anglais simple se fait au moment des issues (phase 5).
- **`Contexte` d'une tâche** : 2 lignes au plus, et il porte l'action de l'utilisateur — un rôle, un
  verbe au présent, un complément (« Le manager affecte un contributeur à plusieurs tâches d'un
  coup »). Le pourquoi tient en quelques mots après, seulement s'il n'est pas évident. Pas de rappel
  du pitch, pas de reprise des scénarios.
