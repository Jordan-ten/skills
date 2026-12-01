# Format des données de la vue d'ensemble

La page est construite à partir d'un seul fichier de données : `.claude/plans/pitch/<pitch-slug>.overview.json`.
Un exemple complet est dans `references/example.overview.json` : il montre tous les formats, `action`, `deduced`, `objective` et des parcours conformes aux règles ci-dessous. Lis-le avant d'écrire un nouveau fichier, et construis-le sans avertissement pour vérifier tes outils.

## Concepts

| Mot | Sens dans la page |
|---|---|
| **Tâche** | Une ligne du tableau du pitch « Main User Tasks ». Une capacité vue par un rôle. Son numéro est sa place dans le tableau du pitch. |
| **Issue (ticket)** | L'issue GitHub du milestone qui couvre la tâche. Une tâche a zéro ou un ticket principal. |
| **Lot** | Un lot de livraison du pitch (« Lot 1 », « Lot 2 »). C'est la colonne Category du tableau du pitch. Un pitch sans lot a un seul lot. |
| **Parcours** | Une histoire du début à la fin qui enchaîne plusieurs tâches, racontée par un ou deux rôles. Elle montre comment les tâches fonctionnent ensemble. |
| **MoSCoW** | La priorité d'une tâche, avec les couleurs du Notion du pitch : **Must** vert, **Should** bleu, **Could** ambre, **Won't** rouge (titre barré). Les quatre niveaux sont affichés, avec un filtre par niveau. |

## Champs

```jsonc
{
  "pitch": {
    "title": "Name of the pitch, as in Notion",
    "artifactTitle": "Two to four words",        // name of the Artifact
    "summary": "2 or 3 short sentences, 350 characters at most: the problem, why now, what the pitch adds",
    "objective": "optional, one sentence",  // the goal to reach, shown in a box under the summary
    "badges": ["fr", "en"],                       // optional chips about the pitch subject
    "badgesLabel": "optional, for screen readers",
    "source": { "capture": "...", "analysis": "...", "milestone": "270 — title" }
  },
  "issueBaseUrl": "https://github.com/<org>/<repo>/issues/",
  "artifactUrl": "set after the first publish",
  "lots": [{ "id": 1, "title": "Lot 1 · …" }],       // no subtitle under a lot title
  "tasks": [{
    "n": 1, "lot": 1, "p": "must",               // p: must | should | could | wont
    "ticket": "25030",                            // optional, number as a string
    "title": "Role : action, as in the pitch",   // never changed
    "action": "L'admin voit les langues des sites",   // shown on the page: an action sentence you interpret (subject + verb + complement)
    "where": "UI : screen to open",               // optional, how to check it
    "format": "liste",                    // liste | regle | avant-apres | matrice (see "Formats d'affichage")
    "scen": [{ "sit": "...", "res": "...", "tags": ["limite"], "deduced": true }]
  }],
  "parcours": [{
    "id": "p1", "label": "P1", "lot": 1, "title": "...",     // no subtitle under a parcours title
    "objective": "optional, the goal this parcours proves reached",
    "steps": [{ "sit": "A simple sentence: subject + verb (L'admin invite un collaborateur)", "res": "optional, only on key steps and the last one", "tasks": [1, 4] }]
  }]
}
```

Écris du texte brut seulement. Le script de construction l'échappe. N'écris pas de HTML.

## Objectif du pitch

Le champ s'appelle `objective` et la page l'affiche sous le label « Objectif » : c'est ce que le pitch veut atteindre, en une phrase qui commence par une majuscule et se vérifie (« Aucun email du survey ne part en anglais. »). Il vient de la section « Objectives » du pitch. Le problème et le besoin sont dans le `summary`, pas ici. `successIndicator` et `outcome` sont les anciens noms : la page les lit encore, mais n'en écris plus.

## Règle du résumé du pitch

Le `summary` est court : 2 ou 3 phrases, 350 caractères au maximum. Il dit le problème, pourquoi maintenant, et ce que le pitch ajoute, en une phrase. Il ne décrit pas la solution en détail : ce sont les tâches et les parcours qui le font. Pas de liste d'emails, de champs ou de règles dans le résumé. `build_overview.py` avertit quand il dépasse 350 caractères.

## Règles des tâches

- Garde l'ordre du pitch. Ne trie jamais par priorité. Les puces de niveau MoSCoW de la page filtrent.
- Affiche tous les niveaux MoSCoW (Must, Should, Could, Won't). Une tâche sans valeur dans Notion
  a la priorité donnée dans les « Décisions » de l'analyse. Si l'analyse n'en donne aucune, demande à l'utilisateur.
- **Mettre à jour = ajouter ou corriger, jamais supprimer.** Une vue d'ensemble qui existe déjà garde toutes ses tâches (y compris les tâches `hors périmètre` du workflow et les Won't), ses scénarios, ses tickets et ses parcours. On ajoute les nouveaux lots, tâches et parcours à côté de l'existant. Retirer quelque chose demande une demande explicite de l'utilisateur.
- **`title` ne change jamais** : c'est le titre du pitch, tel quel. La page affiche à la place `action`, une **phrase d'action que tu interprètes** à partir de la tâche : un sujet (le rôle), un verbe conjugué au présent, un complément, 14 mots au maximum, sans deux-points ni préfixe « Email : » ou « Application : » (« L'admin voit les langues des sites dans le tableau des sites »). Ne recopie pas le titre du pitch. Sans `action`, la page retombe sur `title`. Quand l'analyse change un terme du pitch (par exemple langue d'interface et langue de contenu), utilise la formulation de l'analyse.
- Une tâche Should sans ticket n'a pas besoin de marque. La page affiche déjà « pas de ticket ».
- `where` commence par `UI :` (un écran), `Email :` (un email à déclencher) ou `Hors UI :`. La page ne l'affiche pas (inutile à l'étape de validation des scénarios) ; il sert à écrire les issues.
- **Pas de note sous une tâche** (ni texte en italique, ni champ `note`). Les décisions, les conflits entre le pitch et l'analyse et les tickets partiels vont dans l'analyse, pas dans la page. `build_overview.py` refuse une tâche qui a un `note`.

## Formats d'affichage d'une tâche

Chaque tâche a **un seul format**, choisi pour montrer au mieux ses scénarios. Le champ est `format` (défaut : `liste`, ou `regle` quand il y a un `table`). Les cas limites restent toujours dans la barre « Cas limites », quel que soit le format.

| Format | Quand | Ce que la page montre | Données |
|---|---|---|---|
| `liste` | Les scénarios racontent des **actions différentes** (inviter, rejeter, importer…). C'est le format par défaut et le plus sûr. | « Cas nominaux » en lignes situation puis résultat, avec le chevron. | `scen` seulement |
| `regle` | Plusieurs scénarios appliquent la **même règle** avec d'autres valeurs (priorité, repli, calcul). Exemples : profil, sinon site, sinon organisation. | Une ligne « Règle » (une phrase) et un tableau d'exemples : conditions en colonnes, **dernière colonne = résultat en gras**. | `rule`, `table` |
| `avant-apres` | La tâche **change un comportement existant** (migration, renommage, remplacement d'un réglage). | Un tableau « situation, avant, après », la colonne « Après » en gras avec un liseré, « Avant » en gris. | `table` (3 colonnes ou plus), `rule` optionnelle |
| `matrice` | Il faut croiser des **rôles ou des états** avec ce qu'ils peuvent faire ou voient, et chaque cellule a le même poids (qui peut quoi). | Un tableau à double entrée : première colonne en gras, cellules centrées. | `table` |

### Comment choisir

1. Les scénarios répondent-ils à la même question avec d'autres valeurs ? Prends `regle`.
2. La tâche remplace ou migre quelque chose qui existe déjà ? Prends `avant-apres`.
3. Faut-il lire « qui peut quoi » ou « quel état donne quoi » en un coup d'œil ? Prends `matrice`.
4. Sinon, ou en cas de doute, prends `liste`.

### Données d'un tableau

```jsonc
"format": "regle",                                   // regle | avant-apres | matrice
"rule": "one sentence, present tense",               // regle ; optionnelle sinon
"table": { "cols": ["Qui", "Site", "Langue obtenue"],
           "rows": [{ "cells": ["...", "...", "..."], "tags": [] }] }
```

- `table.cols` : 2 à 5 colonnes. `table.rows` : 2 à 6 lignes, une par scénario d'exemple (nominal ou variante), avec les mêmes valeurs que le scénario. Un `tags` de ligne (`confirmer`, …) s'affiche sous la dernière cellule.
- Les scénarios restent dans `scen` (ils servent aux issues et au compte). Ceux qui sont une ligne du tableau portent `"inTable": true` : la page ne les affiche pas en liste. Les autres `limite` restent dans la barre « Cas limites ». `build_overview.py` avertit quand le nombre de lignes diffère du nombre de scénarios `inTable`, et refuse un format qui ne correspond pas aux données.
- Un tableau n'est jamais obligatoire. Pas de tableau pour des scénarios qui racontent des actions différentes.

## Règles des scénarios

Un scénario tient en deux courtes lignes : une situation, puis un résultat. La page dessine le chevron devant le résultat : n'écris pas de flèche dans le texte.

- `sit` : ce qui se passe, avec une personne comme sujet. Pas de `Given`, `When`, `Then`.
- `res` : ce que la personne voit ou reçoit. Une phrase.
- Nomme les personnes par rôle métier (admin, chargé RSE, fournisseur invité). Nomme les valeurs comme l'utilisateur les voit (« Navigateur »).
- Pas de mots de code (pas de nom d'entité, de champ, de queue ou de classe). Les noms d'outils que l'équipe utilise déjà, comme Novu ou Auth0, sont acceptés.
- Prends les scénarios dans l'analyse. Fusionne un bloc gherkin (`Given` / `When` / `Then`) en une ligne. N'invente pas une règle que l'analyse ne dit pas.
- Mets le cas nominal en premier, puis les cas limites.

Affichage : la page montre les scénarios sans tag `limite` sous « Cas nominaux », et replie ceux qui ont `limite` dans une barre pleine largeur « Cas limites » (sans compteur). Donne donc toujours `limite` à un cas limite ou d'erreur, et jamais à un cas nominal. Une puce « À confirmer seulement » filtre la page sur les scénarios `confirmer`.

Les tags s'affichent au-dessus du scénario. Tags, seulement quand c'est vrai :

| Tag | À utiliser quand |
|---|---|
| `limite` | le scénario est un cas limite ou un cas d'erreur |
| `confirmer` | l'analyse le marque « à confirmer », le liste comme question ouverte, ou le scénario est déduit (voir `deduced` ci-dessous) |
| `ajout` | l'analyse n'a pas de scénario pour lui. Il vient du pitch, d'une question ouverte ou d'une décision. |
| `verifier` | l'analyse dit de vérifier le ticket pour lui |

### Scénario déduit : toujours « à confirmer »

Un scénario que le pitch ne dit pas doit toujours montrer l'étiquette `confirmer`. Il l'est quand :
- le champ `ORIGIN` de l'analyse vaut `deduced` (ligne de méta au-dessus du bloc gherkin) ;
- ou son issue porte le flag « To review by the PO » (`issue-workflow: deduced` ou `feature-implementation-workflow: added`).

Mets `"deduced": true` sur le scénario : `build_overview.py` ajoute `confirmer` tout seul. Ne retire jamais cette étiquette sans une décision écrite de l'utilisateur.

## Règles des tickets

- La source est la section de l'analyse « Déjà couvert par des issues existantes ». Avec `--refresh-tickets`,
  ou quand cette section manque, lis le milestone avec `gh issue list` (lecture seule).
- Compare sur le sens, pas sur les mots. Un ticket principal par tâche.
- Un ticket qui ne couvre qu'une partie de la tâche reste le ticket de la tâche.
- N'invente jamais un numéro. Aucun ticket trouvé : laisse `ticket` de côté. La page affiche « pas de ticket ».

## Règles des parcours

Un parcours est une **frise verticale d'actions** : un cercle numéroté par étape, l'action en titre, et le résultat seulement quand il est le point de l'étape : une courte citation en italique avec un filet gris à gauche (le violet est réservé à l'objectif), sous l'action.

- Écris 3 à 6 parcours. Chacun est une histoire avec un début et une fin clairs, pour un ou deux rôles.
- Donne à chaque parcours son `lot` (champ non affiché). Préfère un seul lot par parcours, pour qu'il reste lisible. Ne mélange les lots que si l'histoire l'exige.
- **Pas de sous-titre** sous le titre d'un parcours (ni « Lot 2 », ni la liste des acteurs) : le titre dit l'histoire, les acteurs apparaissent dans les phrases des étapes.
- **3 à 6 étapes. Une étape = une action.** `sit` est l'action, une **phrase simple** de 10 mots au maximum avec le sujet qui agit et un verbe au présent (« L'admin place le français en premier »), jamais « Rôle : action ». Deux actions, deux étapes. Le script avertit au-delà de 14 mots.
- **`res` est facultatif.** Mets-le seulement sur 1 à 3 étapes clés, quand ce qui se passe est le point du parcours (par exemple la langue obtenue), en une courte phrase. La **dernière étape a toujours un `res`** : il prouve le parcours (le script refuse sinon). Le détail de ce qui se passe est dans les scénarios de la tâche, que la pastille de tâche ouvre.
- `tasks` liste les tâches dont l'étape montre le scénario qui fonctionne. Ne liste pas une tâche pour une étape qui ne fait que la toucher.
- Utilise les parcours pour montrer ce que les tâches seules ne peuvent pas montrer : un réglage fait par un admin, puis son effet sur une autre personne.
- Chaque tâche qu'une personne peut voir dans le produit est dans au moins un parcours. Une tâche sans effet visible (par exemple des traductions faites dans un outil) peut rester dehors. La construction avertit à ce sujet. Dis-le dans ton rapport.
- `objective` reprend l'objectif du pitch, seulement quand il convient à ce parcours.
- Les ids sont `p1`, `p2`… et les labels `P1`, `P2`… dans l'ordre affiché.

## Texte de la page

Le texte de la page est en français. Ce fichier et le skill sont aussi en français.
