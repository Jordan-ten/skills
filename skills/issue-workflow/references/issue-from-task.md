# Issue à partir d'une tâche

Une tâche du pitch donne une issue de type `Feature`, avec le template général `new-feature` de
`tnx-plan-create-issue` (formulaire `.github/ISSUE_TEMPLATE/new-feature.yml` du repo projet : c'est la seule
source des sections). Le corps est écrit par l'aide `tnx-plan-write-issue-description` (skill du repo projet,
lu par `tnx-plan-create-issue` : ne l'appelle pas toi-même), qui suit ses propres règles (anglais simple,
mots du produit, pas de noms de code). Ce fichier dit quoi lui donner, et ce que tu ajoutes toi-même après.

## Ce que tu donnes à l'aide (en anglais simple)

| Entrée | Source dans l'analyse ou la vue d'ensemble | Section du formulaire |
|---|---|---|
| Besoin (2 à 4 lignes) | Titre de la tâche (`Rôle : action`), `note` de la tâche (vue d'ensemble ; sans phase 2, prends la ligne de la tâche dans la capture), « Problème » et « Solution proposée » de l'analyse (la tâche seulement). Traduits. | `Description` |
| Liens | Pitch, tâche Notion, lien design s'il existe dans l'analyse ou le pitch. Jamais d'URL devinée. | Puces `Pitch`, `Task`, `Design` de `Description` |
| Comportement actuel | Section `Comportement actuel` de l'analyse, la puce de cette tâche. Rien si la tâche crée un flux neuf. Traduit. | `Previous behavior` |
| Règles métier | Un résultat par puce, vu par l'utilisateur, sans les scénarios (tu les ajoutes toi-même, voir plus bas). Finir par `**Out of scope:**` avec le « Hors périmètre » de l'analyse qui concerne la tâche et les décisions `hors périmètre` voisines. | `Business Rules` |
| How to test | Une case par scénario de mode `manual`, et par scénario important (le nominal, les cas à vrai risque). Étapes numérotées : préparation, actions avec vraies valeurs, résultat. Seulement ce qu'un utilisateur peut faire à la main. | `How to test` |

## Le détail des scénarios : dans `Business Rules`, en bloc replié

Les scénarios détaillés sont toujours dans l'issue : `feature-implementation-workflow` et `run-qa-scenarios`
les lisent. Avec le template `new-feature`, ils vont à la fin de la section `Business Rules`, **après**
`**Out of scope:**`, dans un bloc replié nommé `Scenarios`. L'aide ne les connaît pas (son skill est dans le
repo projet, on n'y touche pas) : ne les lui donne pas. **Après** son retour, ajoute le bloc toi-même, juste
avant `### How to test` :

````markdown
### Business Rules

- A user can do X.

**Out of scope:** ...

<details>
<summary>Scenarios</summary>

**Nominal case: a user does X**

```gherkin
Given ...
When ...
Then ...
```

**Edge case: a user without the right**
<!-- issue-workflow: deduced YYYY-MM-DD -->
_Deduced from the code, not stated in the pitch. To review by the PO._

```gherkin
Given ...
```

</details>

### How to test
````

- Tous les scénarios de la tâche, un par bloc : `Nominal case`, `Edge case`, `Error case`. Chaque tag de la
  tâche (`limite`, `confirmer`, …) donne le type du scénario. Sans tag, un scénario après le premier est un
  `Edge case`.
- Garde la ligne vide après `</summary>` et avant `</details>`, sinon GitHub n'affiche pas le markdown.
- Les mots-clés `Given`, `When`, `Then` restent tels quels ; le reste est en anglais simple.
- Chaque case de `How to test` correspond à un scénario du bloc, avec le même nom.
- Pas d'`Out of scope` dans le bloc : il reste au-dessus.

## Flag PO sur les scénarios déduits

Un scénario dont le champ `ORIGIN` de l'analyse vaut `deduced` reçoit deux lignes juste sous son titre en gras, avant
le bloc `gherkin` (voir l'exemple ci-dessus ; même forme que le flag de `feature-implementation-workflow`).
Un scénario `ORIGIN pitch` n'a pas de flag. Le bloc gherkin de l'analyse est copié tel quel ; la ligne de méta `ORIGIN … · CHECK …` ne part jamais dans l'issue. Le titre ne change jamais. Ne pose ni ne retire jamais le
label `scenarios-approved`. Dans le rapport de la phase 3, dis combien de scénarios sont flaggés.

## Règles

- **Pas de section `### Technical notes` et pas de ligne `Source:`** dans l'issue (décidé le 2026-11-18). Le mode de vérification (`CHECK`) et l'URL du pitch (hors de la puce `Pitch`, qui est un lien de la tâche) restent dans l'analyse et la capture.
- Titre : `[Menu > Page] ...` avec les mots du produit. `tnx-plan-create-issue` infère le menu et la page ;
  montre-les dans le tableau de l'étape 3 de la phase 3.
- Un scénario marqué `confirmer` ou une question dans `Questions ouvertes` qui touche la tâche devient une
  marque `<to confirm>` pour l'aide : ne crée pas l'issue avant que l'utilisateur ait tranché.
- Ne copie jamais le pitch en entier : seulement la tâche. Un parcours n'est pas copié non plus : l'issue
  décrit une tâche.
- N'invente aucun scénario pour « compléter » : tous les scénarios viennent de l'analyse validée en phase 1.
