# Audit des scénarios

Les scénarios sont ce que l'agent vérifie le plus. Tout le reste de l'issue est du contexte.

Le workflow feature n'utilise que « Lire l'issue » : l'issue arrive déjà raffinée. « Trouvailles » et
« Écrire dans l'issue » servent `bug-fix-workflow` (scénario de non-régression).

Langues : les trouvailles, les questions et le verdict sont en français. Ce qui est écrit dans l'issue
(scénarios, How to test, `Out of scope:`, `Design:`, flag) est en anglais simple.

## Lire l'issue

Deux formats de body existent. Détecte lequel.

**New feature** (template général `new-feature`) :

- `### Description` (puces `Pitch`, `Task`, `Design`, `Feature flag`, chacune optionnelle)
- `### Previous behavior` (optionnel)
- `### Business Rules` : des puces, une ligne `**Out of scope:** ...` (optionnelle), puis
  `<details><summary>Scenarios</summary>` avec un titre en gras par scénario et un bloc `gherkin`
  (`**Nominal case: ...**`, `**Edge case: ...**`, `**Error case: ...**`)
- `### How to test` : une case `- [ ] **Scenario ...**` par scénario important, avec ses étapes numérotées

**Ancienne checklist** (ancien template `feature-checklist`, issues déjà créées) :

- `## Context` (la dernière ligne peut être `Out of scope: ...`, puis `Design: <url>`)
- `## Reproduction steps` (parcours utilisateur jusqu'au cas nominal)
- `<details><summary>Scenarios</summary>` avec un titre en gras par scénario et un bloc `gherkin`
- `## How to test` avec des groupes `###` de cases `- [ ]`, un groupe par scénario important
- `### Technical notes` (optionnel)

**Issue raffinée** (le body a le marqueur `<!-- traace-agent-refined`) : les scénarios sont dans
`## Test scenarios`. Utilise les sections publiées telles quelles. Les `## Open questions` sont des
inconnues déjà connues : mets chacune dans le grill, ne réponds jamais seul. Le texte d'origine est
dans un bloc `<details>`.

Autre format : prends les scénarios là où ils sont, et dis dans le verdict que le format n'est pas
standard.

## Trouvailles

Les vérifications sur la structure, l'accord avec le code, la couverture et le design sont dans
`${CLAUDE_PLUGIN_ROOT}/shared/scenario-findings.md`, avec le format d'une question. Lis-le et applique-les
au body de l'issue.

Ajoute ces deux vérifications, propres à une issue :

- **Synchro.** Chaque groupe `How to test` vient d'un scénario, et chaque scénario important a un
  groupe (ou une case, dans le format `new-feature`) ou, dans l'ancienne checklist seulement, une ligne
  `Automated test:`. Dans l'ancienne checklist, `Reproduction steps` mène au cas nominal.
- **Mode de vérification.** Chaque scénario a un mode : une case ou un groupe `How to test` (`manual`), ou
  un test automatique. Format `new-feature` : le mode automatique n'est pas écrit dans l'issue (il vit dans
  l'analyse ou le plan). Ancienne checklist : ligne `Automated test: <e2e | unit> — <titre>` dans
  `### Technical notes`. Un scénario sans mode est une trouvaille : recommande un mode (tableau de `shared/scenario-findings.md`).
- **Points ouverts.** Les marques `<to confirm>` et les `Open questions` de l'issue. Chacun est une
  trouvaille.

Verdict : `ready` (aucune trouvaille), `gaps` (des trouvailles, toutes closables par l'utilisateur),
`blocked` (une trouvaille demande une autre personne que l'utilisateur, ou l'issue contredit le code
d'une façon que l'utilisateur ne peut pas trancher).

## Écrire dans l'issue

Seules ces parties changent dans le body de l'issue : les scénarios, les groupes How to test
correspondants, `Out of scope:` et `Design:`. Tout le reste reste identique à l'octet près, y compris le
`<details>` d'origine d'une issue raffinée. Tout ce que tu écris est en **anglais simple**.

Format `new-feature` : le design est la puce `- **Design:** [<nom>](<url>)` de `### Description`, et
`Out of scope` une ligne de `### Business Rules`, avant le bloc `Scenarios`. Ancienne checklist : `Design:` est une ligne de
`## Context`, après `Out of scope:` quand les deux existent : `Design: <url>`. Le lien est un lien Figma ou
Claude Design. Ajoute-la seulement quand l'utilisateur
donne un lien design dans le grill et que l'issue n'en a pas. Le skill n'ouvre jamais le lien : il le
stocke et vérifie qu'il est là.

- Nouveau scénario : titre en gras avec le bon préfixe, puis le flag (ci-dessous), puis un bloc
  `gherkin`. Format `new-feature` : dans le bloc `Scenarios` de `### Business Rules` (après `**Out of scope:**`). Ancienne
  checklist : dans le `<details>` replié ; garde la ligne vide après `</summary>` et avant `</details>`.
- Nouvelle case ou nouveau groupe `How to test` seulement quand un utilisateur peut faire la vérification
  à la main. Sinon, ancienne checklist : écris `Automated test: <e2e | unit> — <titre du scénario>` dans
  `### Technical notes` ; format `new-feature` : n'écris rien dans l'issue (pas de `Technical notes`). Dans
  l'ancienne checklist, le groupe a le même flag machine, juste sous son titre `###`. Dans le format
  `new-feature`, le flag n'est que dans le bloc `Scenarios`, sous le titre du scénario ; la case de `How to test` n'en a pas.
- Un scénario modifié modifie son groupe. Scénarios et How to test restent synchronisés.
- Issue raffinée : écris dans `## Test scenarios` avec le même style que la section.
- Montre le diff du body avant d'écrire.

### Flag d'un scénario ajouté

Deux lignes juste sous le titre en gras du scénario :

```markdown
**Edge case: a user without the right**
<!-- feature-implementation-workflow: added YYYY-MM-DD -->
_Added during planning. To review by the PO._
```

- Le commentaire HTML est pour les outils. Il est invisible dans le rendu. Sers-t'en pour retrouver les
  scénarios ajoutés par ce skill. Au deuxième run, ne réécris jamais un scénario flaggé sans demander à
  l'utilisateur.
- La ligne en italique est pour les humains. Le PO la supprime, et peut supprimer le commentaire, une
  fois le scénario relu.
- Le titre ne change jamais : le plan le cite tel quel.
- Un scénario déjà existant garde son texte et n'a pas de flag. Un scénario que l'utilisateur modifie
  pendant le grill garde son texte avec la modification, et reçoit aussi le flag.

Une issue créée depuis un pitch peut avoir des scénarios flaggés `<!-- issue-workflow: deduced ... -->`
(déduits du code, pas dans le pitch). Traite-les comme des scénarios flaggés : ne les réécris pas sans
demander à l'utilisateur.

### Label d'approbation

Quand l'issue a le label `scenarios-approved`, l'approbation du PO ne couvre pas les scénarios ajoutés,
ni les scénarios flaggés `deduced` que le PO n'a pas encore relus.
Dis-le à la fin du run. Ne retire et n'ajoute jamais un label.
