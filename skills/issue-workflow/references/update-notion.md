# Mode `--update` — mettre Notion à jour

But : après la phase 3 (et à tout moment ensuite), refléter dans la base « Hill Chart » du pitch Notion
les issues GitHub et leur avancement. Le mode est répétable : on le relance quand les issues avancent.

Entrée : `/issue-workflow <pitch> --update`. Il ne change pas `phase:` dans le fichier d'état. Il exige
un milestone (`milestone:` différent de `none`) et au moins une issue dans le tableau `Tâches`.

Seule écriture sur Notion du workflow, limitée au tableau des tâches (base « Hill Chart ») et à ses lignes : jamais le reste de la page du pitch. Elle n'a lieu qu'après un oui (étape 4).

## Étapes

1. **Rafraîchir l'analyse** (GitHub, lecture seule) : applique l'étape 4 de
   `${CLAUDE_PLUGIN_ROOT}/skills/analyze-pitch/SKILL.md` avec `--milestone <milestone>`. Elle remet à jour
   les colonnes `Issue` et `Statut` du tableau `Milestone`. Puis recalcule la barre :
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/issue-workflow/scripts/milestone_progress.py <analyse> --write`.
2. **Lire Notion** : suis le skill `tnx-doc-notion-access`. Ouvre la page du pitch (`source_url` de la
   capture), puis la base « Hill Chart » (`<database>` de la section Task Tracker). Colonnes : `Tasks`
   (titre), `Main Task`, `MoSCoW`, `Progress`, `github issue` (URL), `Design`, `Comments`, `Assignation`.
3. **Préparer le diff** (rien n'est écrit) :
   - **Faire correspondre** chaque ligne du tableau `Milestone` à une ligne Notion : titre identique ; sinon
     ancien titre d'un bloc `Décisions` ✏️ ; sinon, demande à l'utilisateur (une question à la fois).
   - **`github issue`** : l'URL de l'issue (`gh repo view --json url -q .url` + `/issues/<n>`).
   - **`Progress`** : `python3 …/milestone_progress.py <analyse> --json` donne l'option de chaque tâche.
     Table de correspondance :

     | Sans issue | Task List | In development | To be fixed | Ready for review | To be tested | To be deployed (prod), Deployed changelog pending, Completed |
     |---|---|---|---|---|---|---|
     | 🛑 Not started | 🔄 Ready - 0% | 🔄 Delivery - 25% | 🔄 Delivery - 25% | 🔄 Delivery - 50% | 🔄 Delivery - 75% | ✅ Shipped |

     `Aborted` : ne change pas `Progress`, signale-le. Les options `⁉️ Discovery` ne sont jamais écrites
     par ce mode ; si une ligne en a une et que son issue n'est pas démarrée (`Task List`), laisse-la.
     Ne fais jamais reculer une ligne `✅ Shipped` : signale l'écart.
   - **Modifier les tâches si besoin**, seulement ce que l'analyse a décidé : `Tasks` (renommage ✏️),
     `MoSCoW` (priorité ajoutée ou changée), nouvelle ligne pour une tâche ✅ ajoutée par l'utilisateur
     (avec `Main Task`). Une tâche ❌ retirée n'est pas supprimée : mets `MoSCoW` à `❌ Won't` et la raison
     dans `Comments`. Ne touche à aucune autre colonne ni à une ligne que l'analyse ne mentionne pas.
4. **Valider** : montre un tableau `Tâche | Champ | Avant → Après`, avec seulement les lignes qui changent
   (et la barre d'avancement). Une `AskUserQuestion` : `Écrire dans Notion` / `Changer quelque chose` /
   `Arrêter`. Aucun changement : dis-le et arrête-toi, sans question.
5. **Écrire** : une ligne à la fois avec `notion-update-page` (`update_properties`) ; nouvelle ligne avec
   `notion-create-pages` (parent : la base Hill Chart). Noms de propriété exacts. `Progress` est une
   propriété `status` : donne le nom exact de l'option, emoji compris. À la première erreur, arrête-toi et
   rapporte-la.
6. **Relire** : relis la base et compare. Rapporte le nombre de lignes modifiées et l'avancement du
   milestone (`Avancement : n %`). Mets `updated_at` à jour dans le fichier d'état.

## Barre d'avancement (milestone)

Calculée par `milestone_progress.py`, jamais à la main. Chaque tâche du tableau `Milestone` a un avancement
selon son statut : `Task List` ou sans issue 0 %, `In development` 25 %, `Ready for review` 50 %,
`To be tested` 75 %, fini (`To be deployed (prod)`, `Deployed, changelog pending`, `Completed`) 100 %.
`To be fixed` compte 25 %. `Aborted` est ignoré.

Poids par priorité : **Must 75 %, Should 20 %, Could 5 %**. L'avancement d'un niveau est la moyenne de ses
tâches. Un niveau qui n'a aucune tâche donne son poids aux autres (les poids sont recalculés sur 100) : la
barre peut donc atteindre 100 %. Avec les trois niveaux, 75 % veut dire que tous les `Must` sont finis.
`Won't` n'est jamais compté. Seules les tâches du tableau `Milestone` comptent (une tâche hors périmètre
n'y a pas de ligne).

Exemple (Must 69 %, Should 25 %) :

```
**Avancement : 60 %**

🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜⬜⬜⬜⬜

_Must 69 % (poids 79) · Should 25 % (poids 21)_
```
