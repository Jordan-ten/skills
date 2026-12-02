# Phase 1 — Capturer, analyser et écrire tous les scénarios

But : une copie locale du pitch, puis une analyse complète du pitch, écrite d'un seul jet : résumé, lexique ancré dans le code, et les
scénarios (nominal, edge, erreur) de **toutes** les tâches. L'utilisateur la relit **à la fin, en une fois**,
en annotant le fichier avec `/plannotator-annotate`. Les annotations déclenchent les corrections. La phase se
termine à l'approbation.

Pas de question tâche par tâche : tu écris, l'utilisateur relit. Tout se dit en français.

Les lots et les tâches viennent du pitch : ils ne sont pas discutés. Si l'utilisateur veut en changer un,
note-le dans `Questions ouvertes` de l'analyse (demande au PM) et continue.

## Étapes

1. **Choisir la review, avant tout le reste.** Pose une seule `AskUserQuestion` :
   `Review annotée avec Plannotator (/plannotator-annotate) (recommandé)` / `Sans Plannotator : je valide dans
   le chat`. Écris le choix dans le fichier d'état à l'étape 2 : `review: a-faire` (Plannotator) ou
   `review: sautee` (chat). Ce choix ne change rien d'autre : l'analyse est écrite pareil.
2. **Capturer le pitch.** Utilise `${CLAUDE_PLUGIN_ROOT}/skills/capture-pitch/SKILL.md` (entrée : le nom ou
   l'URL donnés à `/issue-workflow`). Cette étape n'a pas de porte de validation : enchaîne sur l'étape 3.
   - Si une capture existe, montre sa date `fetched_at` et demande `Rafraîchir` / `Garder cette capture`.
     Ne rafraîchis pas sans réponse.
   - Ne modifie jamais le contenu copié. N'explore pas le code ici.
   - Montre le nombre de sous-pages lues et de tâches trouvées. Liste chaque `> Not captured: <raison>` et
     demande, une seule fois, si l'un d'eux bloque (seulement s'il y en a).
   - Crée `.claude/plans/pitch/<slug>.workflow.md` (format dans `SKILL.md`) avec `phase: analyse`,
     `review` (valeur choisie à l'étape 1), `parcours_phase: a-decider`, `page_validee: non`. Écris-y le choix rafraîchir ou garder
     et les parties non capturées.
3. **Préparer.** Utilise `${CLAUDE_PLUGIN_ROOT}/skills/analyze-pitch/SKILL.md`, étapes 1, 2 et 3 (lire la
   capture, niveaux MoSCoW, lexique ancré dans le code).
   - Demande une fois si un milestone GitHub existe déjà pour ce pitch. Si oui, passe-le à `analyze-pitch`
     (`--milestone`) et note-le dans `milestone:` du fichier d'état. Sinon `milestone: none` : il sera choisi
     en phase 3.
   - **Subagents pour le code.** Lance des subagents `Explore` **en parallèle**, un par lot du tableau
     « Main User Tasks » (un seul pour le lexique et le comportement actuel). Donne-leur les termes, les
     tâches et le lexique. Demande en retour 15 lignes au plus par lot : tableau « terme du pitch → terme du
     code → fichier » (le fichier ne va pas dans le lexique), mots absents du code, états atteignables, champs et mots du code (avec fichier), et une
     ligne par tâche disant ce que le produit fait déjà sur ce flux (ou « rien »).
4. **Écrire l'analyse** `.claude/plans/pitch/<slug>.analysis.md` (format d'`analyze-pitch`, étape 5), avec les
   scénarios de **toutes** les tâches gardées. Écris le fichier tout de suite, toi-même : le lexique, le
   `Comportement actuel` et les scénarios.
5. **Auditer toi-même, avant la review.** Cherche ce qui manque, par tâche puis sur l'ensemble :
   - un état ou un champ du **lexique** et du code qu'aucun scénario ne couvre ;
   - une **contrainte** (« Key constraints ») sans scénario, ou un scénario qui contredit le **hors-périmètre** ;
   - une `Questions ouvertes` qui touche la tâche ;
   - ce que dit le pitch (capture, sous-pages) et que l'analyse a oublié : tag `ajout` ;
   - une dépendance avec une **autre tâche**, ou deux tâches qui disent la même chose autrement ;
   - une issue existante du **milestone** qui couvre déjà le cas (seulement si un milestone est noté) ;
   - **sur l'ensemble** (dès 2 tâches) : deux tâches qui posent des règles contradictoires (statut, droit,
     limite) ; un état produit par une tâche et jamais consommé, ou consommé sans être atteignable ; une même
     règle écrite de deux façons ; un cas à la frontière entre deux tâches (rôle, suppression, état
     intermédiaire) qu'aucune ne couvre.

   Audite aussi chaque scénario avec `${CLAUDE_PLUGIN_ROOT}/shared/scenario-findings.md` (structure, accord
   avec le code, couverture, design, style déclaratif du `When`, sobriété, mode de vérification). La source est
   l'analyse du pitch : un scénario du pitch n'a ni How to test, ni flag, ni `Open questions` d'issue.

   **Ne pose aucune question ici.** Une trouvaille dont la réponse est claire (code, pitch) : corrige le
   scénario (pas de bloc `Décisions` si le scénario le dit déjà). Une trouvaille qui demande une décision :
   écris-la dans `Décisions`, en bloc ⏳ (le fait du code et la question, puis ta réponse recommandée).
   L'utilisateur la tranche en annotant. Une capacité absente du pitch va dans `Questions ouvertes`, jamais dans une tâche.
6. **Remplir le fichier d'état** : tableau `Tâches` (numéro, titre, lot, MoSCoW, `Scénarios validés : non`,
   `Issue : —`).
7. **Review annotée.** *Seulement si `review: a-faire`. Avec `review: sautee`, saute à « Validation dans le chat »
   ci-dessous.* Montre : le chemin du fichier, le nombre de tâches, de scénarios (dont `deduced`), de
   blocs ⏳ et de `Questions ouvertes`. Puis dis à l'utilisateur de lancer
   `/plannotator-annotate <chemin de <slug>.analysis.md>` (slash uniquement : tu ne peux pas le lancer), et
   arrête-toi. Mets `review: en-cours`. Le résultat de la commande revient dans la conversation :
   - **Approuvé** (« The user approved. » ou `decision: approved`) : `review: approuvee`. Une approbation avec
     notes : applique les notes qui touchent le fichier. Passe aux conditions de sortie.
   - **Fermé sans retour** : dis-le en une phrase, ne fais rien d'autre. Ce n'est pas une approbation.
   - **Annotations** : applique-les (voir « Appliquer les annotations »), puis demande une fois, avec
     `AskUserQuestion` : `Relancer la review (recommandé)` / `Corrections suffisantes, continuer` / `Arrêter`.
     Sur `Relancer`, redonne la commande et arrête-toi. Sur `Corrections suffisantes`, `review: approuvee`
     et note « sans relecture » dans `next_action` du fichier d'état.

## Validation dans le chat (`review: sautee`)

Montre le récapitulatif (chemin du fichier, nombre de tâches, de scénarios dont `deduced`, de blocs ⏳ et de
`Questions ouvertes`), puis pose une seule `AskUserQuestion` : `Valider l'analyse` / `Changer quelque chose` /
`Arrêter`. Sur `Changer quelque chose`, l'utilisateur dit quoi : applique-le comme une annotation (voir
« Appliquer les annotations »), puis redemande. Sur `Valider l'analyse`, passe aux conditions de sortie.
Aucune review n'est lancée.

## Appliquer les annotations

- Écris chaque changement dans `<slug>.analysis.md` tout de suite, dans la forme d'`analyze-pitch` : titre
  `#### <type> — <titre court>`, ligne `ORIGIN … · CHECK …`, puis un bloc ` ```gherkin ` avec `Given` / `When` /
  `Then`. Observable, vrais noms et vraies valeurs. Jamais d'`ORIGIN` ni de `CHECK` à l'intérieur du bloc.
- **Décisions.** Une annotation qui retire, renomme ou ajoute quelque chose que les scénarios ne montrent pas
  devient un bloc de `Décisions` : ✅ ajouté, ❌ retiré (avec sa raison), ✏️ modifié. Chaque bloc est un
  ` ```diff ` colorié, avec seulement la ligne qui change. Pas de bloc pour un changement que le scénario
  montre déjà. Format et règles : `analyze-pitch/SKILL.md` (« Décisions : seulement ce que les scénarios ne
  montrent pas »). Une décision qui change se modifie sur place.
- Une annotation qui répond à un bloc ⏳ : le bloc devient un ✅, ❌ ou ✏️, ou disparaît si la réponse est déjà
  dans un scénario.
- Une annotation `hors périmètre` pour une tâche est une décision ❌ et demande une raison. Sans raison dans
  l'annotation, demande-la. Mets la ligne de la tâche à `hors périmètre` dans le fichier d'état.
- Une annotation qui demande de changer un lot ou une tâche : note-la dans `Questions ouvertes` (demande au PM).
- **Origine.** `pitch` seulement si le texte du pitch dit ce comportement, sinon `deduced`. Un scénario que
  l'utilisateur ajoute ou change en annotant et que le pitch ne dit pas devient `deduced`. Les scénarios
  `deduced` sont signalés au PM dans l'issue (phase 3).
- **Mode de vérification.** Chaque scénario a un mode (`e2e`, `unit` ou `manual`, tableau de
  `shared/scenario-findings.md`) sur la ligne `CHECK <mode>`, sur la même ligne de méta que `ORIGIN`. Défaut :
  `e2e`. Un changement de mode vient d'une annotation.
- Après les changements, revérifie les scénarios touchés : structure, accord avec le code, contradiction avec
  les autres tâches. Une nouvelle trouvaille qui demande une décision va dans `Décisions`, en bloc ⏳.
- Ne propose jamais un scénario que ni le pitch ni le code ne justifient : l'utilisateur seul ajoute.
- Fin d'un tour : liste les changements, une ligne chacun, sans recopier les scénarios.

## Conditions de sortie

- [ ] `.claude/plans/pitch/<slug>.md` existe, avec `source_url` et `fetched_at` dans l'en-tête.
- [ ] La capture est à jour, ou l'utilisateur a choisi de garder l'ancienne. Le nombre de sous-pages lues et de
      tâches trouvées est affiché. Chaque `> Not captured: <raison>` est listé, et l'utilisateur a dit s'il
      bloque ou non.
- [ ] Le fichier d'état existe avec `pitch:`, `phase:` et `review:`, et contient le choix rafraîchir ou garder.
- [ ] `.claude/plans/pitch/<slug>.analysis.md` existe, avec l'en-tête (`capture`, `capture_fetched_at`,
      `moscow`, `generated_at`).
- [ ] Les niveaux MoSCoW gardés sont notés dans l'en-tête. Une tâche sans priorité dans Notion a sa priorité
      dans `Décisions`.
- [ ] Chaque tâche du fichier d'état est `oui` ou `hors périmètre`. Chaque `hors périmètre` a une raison dans
      `Décisions`.
- [ ] Chaque tâche `oui` a au moins un `Nominal case`, écrit dans la forme d'`analyze-pitch` : titre, ligne
      `ORIGIN <pitch | deduced> · CHECK <e2e | unit | manual>`, puis un bloc ` ```gherkin ` avec
      `Given` / `When` / `Then`.
- [ ] Chaque tâche qui change un flux existant a sa puce dans `Comportement actuel`, ou la section est
      absente parce que le pitch ne crée que des flux neufs.
- [ ] L'audit d'ensemble est fait (tâche par tâche et entre tâches). Aucun bloc ⏳ ne reste dans
      `Décisions` : chacun est tranché.
- [ ] `Décisions` est en blocs ` ```diff ` (statut ✅ ❌ ✏️, raison sur la ligne de chaque ❌), sans bloc qui
      répète un scénario.
- [ ] La review est terminée : `/plannotator-annotate` a rendu une approbation, ou l'utilisateur a choisi
      `Corrections suffisantes, continuer` (`review: approuvee`), ou `review: sautee` et l'utilisateur a validé
      l'analyse dans le chat.
- [ ] Chaque décision de l'utilisateur (annotation appliquée, `hors périmètre`, raison) est écrite dans
      l'analyse ou le fichier d'état : rien ne reste seulement dans la conversation.
- [ ] Les questions pour le PM sont dans `Questions ouvertes`. Aucune ne bloque la création des issues, ou
      l'utilisateur a dit lesquelles bloquent.
- [ ] Le milestone est noté dans l'analyse et le fichier d'état (`none` si aucun).
