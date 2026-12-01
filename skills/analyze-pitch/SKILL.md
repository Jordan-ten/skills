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

Option : `--milestone <title|number>` — compare les tâches choisies avec les issues d'un milestone GitHub existant. Sans cette option, le skill n'appelle jamais GitHub.

Si aucune capture n'existe, dis à l'utilisateur de lancer `/capture-pitch` d'abord et arrête-toi.

## Étapes

1. **Lire la capture.** `.claude/plans/pitch/<pitch-slug>.md`. Montre sa date `fetched_at` à l'utilisateur. Si le pitch a pu changer depuis, propose un rafraîchissement avec `/capture-pitch`.
2. **Demander les niveaux MoSCoW.** Montre les tâches groupées par catégorie avec leur priorité. Demande quels niveaux garder (`1 = Must`, `2 = Should`, `3 = Could`, `4 = Won't` ; réponses comme « 1 », « 1 et 2 », « tous »). Continue avec les tâches choisies seulement.
3. **Lire le code pour le lexique et le comportement actuel.** Fais-le en silence. Dans `backend/src/` et `frontend/src/` :
   - trouve le ou les modules NestJS du pitch (`src/<domain>/`) ;
   - note les noms déjà utilisés : entités, propriétés, types GraphQL, services, queues ;
   - note ce que le produit fait déjà sur les flux que le pitch change : ce qu'un utilisateur peut faire
     aujourd'hui, et ce qui manque. C'est la section `Current behavior`.
   Utilise ces noms dans le lexique. N'invente pas un nouveau mot quand le code en a déjà un.
4. **Vérifier le milestone (seulement avec `--milestone`).** Lis entièrement `../tnx-plan-refine-issue/references/milestone-context.md` et suis son contrat pour le milestone donné. Puis, pour chaque tâche choisie, cherche une issue ouverte ou fermée du milestone qui la couvre déjà. Compare sur le sens, pas seulement sur les mots. Note le numéro de l'issue et son état. Ne change aucun scénario à cause de cela. Ne modifie rien sur GitHub.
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

**Problème** : <1 ligne : qui est bloqué, et par quoi>
**Solution proposée** : <1 ligne : ce qui change pour l'utilisateur>
**Dans le périmètre** : <1 ligne, ou quelques mots par élément>
**Hors périmètre** : <1 ligne, ou quelques mots par élément>
**Contraintes clés** : <1 ligne, seulement les contraintes qui changent un scénario>

## Comportement actuel

<Ce que le produit fait aujourd'hui sur les flux que ce pitch change. 5 puces au plus, une ligne chacune.
Enlève toute la section quand le pitch n'ajoute que des flux neufs.>

- <Tâche ou flux> : <ce qu'un utilisateur peut faire aujourd'hui, et ce qui manque ou ne va pas>

> Rien n'existe encore pour : <liste des tâches qui créent un flux neuf, ou « rien »>

## Lexique

| Terme PM | Terme du code | Module / fichier | Notes |
|----------|---------------|------------------|-------|

> Nouveaux termes : termes du pitch qui n'existent pas encore dans le code.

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

## Décisions

> <Décision de l'utilisateur : priorité d'une tâche sans valeur dans Notion, tâche hors périmètre et sa
> raison, scénario changé. Une ligne chacune.>

## Déjà couvert par des issues existantes

Seulement avec `--milestone`. Enlève la section sinon.

| Tâche | Issue | État | Note |
|-------|-------|------|------|
| <tâche> | #123 | ouverte / fermée | <couverture totale ou partielle> |

Tâches sans issue : <liste, ou « aucune »>.

## Questions ouvertes

> **[Domaine]** Question précise ?
> _Pourquoi ça compte_ : raison courte
````

## Règles

- Comportement observable seulement : pas de noms de tables, de resolvers ou de migrations.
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
