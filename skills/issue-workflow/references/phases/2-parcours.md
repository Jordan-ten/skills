# Phase 2 — Parcours et vue d'ensemble (optionnelle)

Cette phase n'a lieu que si l'utilisateur l'a choisie à la fin de la phase 1 (`parcours_phase: faite` une fois
terminée). Sautée, rien de ce qui suit n'est produit : pas de `overview.json`, pas de page, pas de tableau
`Parcours`, et le workflow passe à la phase 3 avec `parcours_phase: sautee` et `page_validee: n/a`.

But : des parcours de bout en bout validés par l'utilisateur, et une vue d'ensemble publiée qui montre les
lots, les tâches, leurs scénarios validés et les parcours. Elle est construite avec des scénarios déjà validés,
puis seulement mise à jour : on y ajoute ou on y corrige, on n'y supprime rien.

Utilise `${CLAUDE_PLUGIN_ROOT}/skills/build-scenario-overview/SKILL.md` en entier (y compris la boucle de
corrections des parcours, étape 5) et son `references/data-format.md`.

Contraintes :
- **Lots et tâches** : recopie-les depuis le tableau « Main User Tasks » du pitch, dans son ordre, avec ses
  numéros. Aucune question sur le découpage. Le `title` reste celui du pitch ; la page affiche
  une phrase d'action interprétée, dans le champ `action` (règle de `data-format.md`). Les tâches `hors périmètre` et les Won't restent dans la page
  (la page ne retire jamais rien) : liste-les à l'utilisateur.
- **Parcours** : vérifie pour chacun que
  - chaque numéro de tâche d'une étape existe dans la page (une tâche `hors périmètre` ou Won't peut être citée) ;
  - les étapes s'enchaînent : l'action d'une étape suit ce que produit la précédente, même si le résultat n'est affiché que sur les étapes clés ;
  - les rôles sont ceux des tâches citées ;
  - le parcours est **relié à la phrase « Problem »** de l'analyse : dis quelle partie du problème il
    prouve résolue, en une ligne. Un parcours qu'on ne peut relier à rien est une trouvaille : demande si
    on le garde. Marque aussi un parcours de bout en bout `candidat e2e` quand un seul test e2e peut le
    parcourir (propose, l'utilisateur tranche).

  Corrige avec l'utilisateur jusqu'à un « ok » explicite, puis mets `Validé : oui` dans le fichier d'état.
  Quand tous sont validés, liste les tâches `Must` dans aucun parcours : l'utilisateur décide pour chacune
  (l'ajouter à un parcours, ou accepter qu'elle soit seule).
- Les scénarios de la page viennent de l'analyse, jamais d'ailleurs. Une correction va d'abord dans
  l'analyse.
- Avant la phase 3 il n'y a en général pas de tickets : n'appelle `gh issue list` que si un milestone est
  noté dans le fichier d'état.
- Publie seulement après un oui de l'utilisateur. Une page privée suffit.
- **Validation des scénarios sur la page** : après la publication, la page sert à relire les scénarios avant les issues.
  Dis combien de scénarios sont « à confirmer » (puce « À confirmer seulement ») et invite l'utilisateur à les relire.
  Pose une seule `AskUserQuestion` : `Scénarios validés` / `Corriger quelque chose`. Pour une correction : écris-la
  d'abord dans l'analyse, mets à jour `overview.json`, reconstruis et republie vers le même lien (on ajoute ou on corrige,
  on ne supprime rien), puis repose la question. Un scénario « à confirmer » que l'utilisateur valide perd son étiquette
  seulement sur sa décision écrite. Quand c'est « Scénarios validés », mets `page_validee: oui` dans le fichier d'état.
- Remplis le tableau `Parcours` du fichier d'état à partir de `<slug>.overview.json`. Mets `parcours_phase: faite` et
  `phase: issues`.

## Conditions de sortie

- [ ] `<slug>.overview.json` est écrit et `build_overview.py` s'est terminé sans `error:`.
- [ ] Lots et tâches identiques au tableau « Main User Tasks » de la capture (mêmes numéros, même ordre,
      même lot). Aucune tâche n'est retirée, même `hors périmètre` ou Won't.
- [ ] Le nombre de scénarios par tâche est le même dans l'analyse et dans `overview.json`.
- [ ] Chaque parcours est validé, et chaque étape renvoie à des tâches existantes.
- [ ] Chaque parcours validé a une ligne `Problème couvert` dans le fichier d'état (ou la décision de le
      garder sans lien), et un parcours `candidat e2e` est marqué comme tel.
- [ ] Chaque tâche `Must` dans aucun parcours a une décision explicite.
- [ ] La page est publiée (lien dans `artifactUrl`), ou l'utilisateur a refusé de publier.
- [ ] L'utilisateur a validé les scénarios sur la page (`page_validee: oui` dans le fichier d'état). Chaque scénario
      « à confirmer » a une décision (validé, corrigé ou retiré à sa demande), écrite dans l'analyse.
- [ ] Le tableau `Parcours` du fichier d'état est rempli, et chaque décision de l'utilisateur (parcours
      validé, tâche `Must` seule) est écrite dans `overview.json` ou le fichier d'état.
