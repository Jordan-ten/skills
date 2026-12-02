# Phase 3 — Créer les issues et clore

But : une issue GitHub par tâche validée, créée avec `tnx-plan-create-issue`, sans doublon, puis l'analyse
et la page à jour avec les issues créées (la page seulement si la phase 2 a eu lieu : `parcours_phase: faite`). C'est
la première phase qui écrit sur GitHub : rien n'est créé avant un oui.

Phase 2 sautée (`parcours_phase: sautee`) : il n'y a ni `overview.json`, ni page, ni parcours. Les étapes 1 à 6 sont
inchangées. À l'étape 7, ne fais que la mise à jour de l'analyse. Les conditions et le rapport qui parlent de
la page, de `overview.json` ou des parcours sont sans objet.

Langue : l'analyse est en **français**, les issues sont en **anglais simple**. Traduis le titre, le
contexte, les règles et le texte des scénarios avant de les mettre dans l'issue. Restent tels quels : les
mots-clés `Given`, `When`, `Then`, `And`, et les libellés `Nominal case` / `Edge case` / `Error case`.

Ici l'ordre est une contrainte : une création est irréversible et un échec au milieu ne doit ni créer de
doublon ni perdre un numéro.

## Étapes

1. **Chercher l'existant** (lecture seule) :
   `gh issue list --milestone "<milestone>" --state all --json number,title,state`, et la section
   `Milestone` de l'analyse. Une tâche déjà couverte : demande `Réutiliser
   #<n>` / `Créer quand même` / `Pas d'issue`. Note le choix dans le fichier d'état (`existante #n` ou
   `aucune (choix)`).
2. **Réglages communs, une seule fois** (`AskUserQuestion`, 4 questions maximum par lot, ≤ 4 options) :
   milestone (il doit exister : sinon dis-le et arrête-toi, ne le crée pas), équipe, labels, priorité par
   niveau MoSCoW (recommandé : Must → P1, Should → P2, Could → P3), planning, assignation. Écris-les dans
   `Réglages communs` du fichier d'état et mets le milestone dans `milestone:`.
3. **Préparer** titre et corps de chaque issue selon `${CLAUDE_PLUGIN_ROOT}/skills/issue-workflow/references/issue-from-task.md`.
   Montre le tableau : n, titre, Type, priorité, nombre de scénarios.
4. **Valider le contenu** : montre les corps complets par lot de 5 issues au plus, avec une question par
   lot : `Créer ces issues` / `Changer quelque chose`. Boucle jusqu'au oui. C'est la validation que
   `tnx-plan-create-issue` demande à son étape 3 : ne la redemande pas.
5. **Créer**, une tâche à la fois : lis `<racine du repo>/.claude/skills/tnx-plan-create-issue/SKILL.md`
   (`git rev-parse --show-toplevel`) ; c'est un skill du repo projet, pas du plugin. Suis ses étapes 1, 5,
   6, 7, 8 et 9 :
   - formulaire : template `new-feature` (Type `Feature`), body préparé à l'étape 3, avec les scénarios
     Gherkin dans un bloc `Scenarios` replié, dans `Business Rules` (voir `issue-from-task.md`) ;
   - saute son étape 3 (contenu déjà validé) et son étape 4 (utilise `Réglages communs`) ;
   - n'utilise jamais « Yes, and start right away » : aucune branche n'est créée ici.

   Après chaque création, écris `#<numéro>` dans la ligne de la tâche du fichier d'état, avant la suivante.
6. **Échec** : arrête-toi à la première erreur et rapporte-la. Avant de recréer quoi que ce soit, relance la
   recherche de l'étape 1 : une création a pu réussir sans que le numéro soit noté.

7. **Clore**, sans nouvelle question (rien à décider, on propage) :
   - **Analyse** : dis ce que tu vas changer, puis modifie seulement `milestone:` dans l'en-tête, la section
     `Milestone` (une ligne par tâche : nom en lien vers sa section `Scénarios`, issue en lien, statut du board). Applique l'étape 4 de `${CLAUDE_PLUGIN_ROOT}/skills/analyze-pitch/SKILL.md`.
     Ne change aucun scénario. Ne modifie rien sur GitHub.
   - **Vue d'ensemble** (seulement si `parcours_phase: faite` ; sinon saute cette puce) : lance `${CLAUDE_PLUGIN_ROOT}/skills/build-scenario-overview/SKILL.md` en mise à jour
     avec `--milestone <milestone> --refresh-tickets` (réponds « mettre à jour » à son étape 2) : tâches,
     tickets, parcours validés en phase 2 gardés tels quels. Saute la boucle de corrections des parcours.
     Republie vers le même `artifactUrl`, sauf si l'utilisateur a refusé de publier en phase 2.

Mets `phase: done` dans le fichier d'état quand tout est fait. C'est la dernière phase : pas de `/clear`.

## Conditions de sortie

- [ ] Chaque tâche `oui` a dans le fichier d'état `#<numéro>`, `existante #<numéro>` ou `aucune (choix)`.
- [ ] Chaque numéro créé répond à `gh issue view <n>` et a le bon milestone, le bon Type et les bons champs du
      board (prouve avec le rapport de `tnx-plan-create-issue`).
- [ ] Le texte de chaque issue créée est en anglais simple.
- [ ] Aucune tâche n'a deux issues : relis `gh issue list` du milestone et compare avec le fichier d'état.
- [ ] L'utilisateur a dit oui avant la première création.
- [ ] Les réglages communs et le numéro de chaque issue créée sont dans le fichier d'état.
- [ ] Le tableau `Milestone` de l'analyse liste chaque issue du fichier d'état.
- [ ] *(phase 2 faite)* Dans `<slug>.overview.json`, chaque tâche qui a une issue a son `ticket`, le nombre de
      scénarios par tâche est celui de l'analyse, et `build_overview.py` se termine sans `error:`.
- [ ] *(phase 2 faite)* La page est republiée au même lien, ou l'utilisateur avait refusé de publier.
- [ ] Le rapport final est donné : nombres (tâches, Must, tickets) et tâches `Must` sans ticket (aucune sans
      choix explicite). Phase 2 faite : ajoute le lien de la page, le nombre de parcours et les tâches dans
      aucun parcours. Phase 2 sautée : dis qu'il n'y a pas de page.

À la fin, dis la suite : `/issue-workflow <pitch> --update` reporte les issues et leur avancement dans Notion ; chaque issue s'implémente avec `/feature-implementation-workflow <issue>`.
