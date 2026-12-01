# Phase 3 — Construire les scénarios

But : des scénarios complets et validés pour chaque tâche (nominal, edge, erreur). Tout se dit en français.
C'est le cœur du workflow et la phase la plus longue.

Les lots et les tâches viennent du pitch : ils ne sont pas discutés. Si l'utilisateur veut en changer un,
note-le dans `Questions ouvertes` de l'analyse (demande au PM) et continue.

Prends les tâches dans l'ordre du pitch, en sautant celles déjà `oui` ou `hors périmètre` dans le fichier
d'état (la phase est reprenable).

## Compléter

Avant de montrer une tâche, cherche ce qui manque dans ses scénarios :

- un état ou un champ du **lexique** et du code qu'aucun scénario ne couvre ;
- une **contrainte** (« Key constraints ») sans scénario, ou un scénario qui contredit le **hors-périmètre** ;
- une `Questions ouvertes` de l'analyse qui touche la tâche ;
- ce que dit le pitch (capture, sous-pages) et que l'analyse a oublié : tag `ajout` ;
- une dépendance avec une **autre tâche**, ou deux tâches qui disent la même chose autrement ;
- une issue existante du **milestone** qui couvre déjà le cas (seulement si un milestone est noté).

Puis audite les scénarios avec `${CLAUDE_PLUGIN_ROOT}/shared/scenario-findings.md` (structure, accord avec
le code, couverture, design) et son format de question. Cet audit inclut le style déclaratif du `When`, la
sobriété (fusion des scénarios qui disent la même chose) et le mode de vérification. La source est l'analyse du pitch : un scénario du
pitch n'a ni How to test, ni flag, ni `Open questions` d'issue.

## Contraintes

- Ce sont des propositions : l'utilisateur décide. N'ajoute jamais un scénario que ni le pitch ni le code
  ne justifient. Une capacité absente du pitch va dans `Questions ouvertes`, pas dans une tâche.
- **Subagent pour le code** : explore le code d'une tâche avec un subagent `Explore`, pas dans cette
  conversation. Donne-lui la tâche, ses scénarios et le lexique. Demande en retour 15 lignes au plus :
  états atteignables, champs et mots du code (avec fichier), et ce qui contredit un scénario.
- Une question par trouvaille, avec le fait du code derrière et ta réponse recommandée en premier.
  Une question dont le code connaît la réponse ne se pose pas.
- Écris chaque changement dans `<slug>.analysis.md` (section `Scénarios`) tout de suite, dans la forme
  d'`analyze-pitch` : titre `#### <type> — <titre court>`, ligne `ORIGIN … · CHECK …`, puis un bloc
  ` ```gherkin ` avec `Given` / `When` / `Then`. Observable, vrais noms et vraies valeurs, au moins un
  `Nominal case` par tâche. Jamais d'`ORIGIN` ni de `CHECK` à l'intérieur du bloc.
- **Origine.** Avant de clore une tâche, vérifie le champ `ORIGIN` de chaque scénario (ligne de méta
  au-dessus du bloc gherkin) : `pitch` seulement
  si le texte du pitch dit ce comportement, sinon `deduced`. Un scénario que l'utilisateur ajoute ou
  change pendant le grill et que le pitch ne dit pas devient `deduced`. Montre l'origine dans la liste de
  la tâche. Les scénarios `deduced` seront signalés au PM dans l'issue (phase 5).
- **Mode de vérification.** Avant de clore une tâche, donne un mode à chaque scénario (`e2e`, `unit` ou
  `manual`, tableau de `shared/scenario-findings.md`) et écris-le dans l'analyse, sur une ligne
  `CHECK <mode>`, sur la même ligne de méta que `ORIGIN`, au-dessus du bloc gherkin. Montre les modes dans la liste de la tâche, avec ta recommandation
  (`e2e` par défaut). Un seul changement de mode à la fois ne demande pas de question : l'utilisateur le
  dit en validant la tâche.
- Clos chaque tâche avec une `AskUserQuestion` : `Valider la tâche` / `Changer quelque chose` / `Hors
  périmètre`. `Hors périmètre` demande une ligne de raison, écrite dans `Décisions` de l'analyse.
  Mets à jour la ligne de la tâche dans le fichier d'état (`oui` ou `hors périmètre`).
- Mets `phase: parcours` quand toutes les tâches sont `oui` ou `hors périmètre`, et après la relecture
  d'ensemble ci-dessous si elle a eu lieu.

## Relecture d'ensemble (6 tâches validées ou plus)

L'audit regarde une tâche à la fois : il peut rater une contradiction entre deux tâches. Quand 6 tâches ou
plus sont `oui`, propose `Relire tous les scénarios ensemble` / `Passer aux parcours`. Si l'utilisateur
accepte, relis tous les scénarios validés de `<slug>.analysis.md` d'un coup et cherche :

- deux tâches qui posent des règles contradictoires (statut, droit, limite) ;
- un état produit par une tâche et jamais consommé, ou consommé sans être atteignable ;
- une même règle écrite de deux façons ;
- un cas à la frontière entre deux tâches (rôle, suppression, état intermédiaire) qu'aucune ne couvre.

Une question par trouvaille, avec la réponse recommandée en premier. N'en pose aucune déjà tranchée plus
haut. Écris chaque décision dans l'analyse tout de suite. Arrête-toi quand la liste est vide ou que
l'utilisateur dit stop. Sans trouvaille, ne pose aucune question.

## Conditions de sortie

- [ ] Chaque tâche du fichier d'état est `oui` ou `hors périmètre`. Chaque `hors périmètre` a une raison dans
      `Decisions`.
- [ ] Chaque tâche `oui` a au moins un `Nominal case` dans l'analyse, et plus aucune trouvaille ouverte.
- [ ] Chaque scénario d'une tâche `oui` a, dans l'analyse, une ligne de méta
      `ORIGIN <pitch | deduced> · CHECK <e2e | unit | manual>` au-dessus de son bloc ` ```gherkin `.
- [ ] Chaque décision de l'utilisateur (scénario changé, `hors périmètre`, raison) est écrite dans l'analyse
      ou le fichier d'état : rien ne reste seulement dans la conversation.
- [ ] Avec 6 tâches `oui` ou plus : la relecture d'ensemble est faite, ou l'utilisateur l'a refusée.
- [ ] Les questions pour le PM sont dans `Questions ouvertes`. Aucune ne bloque la création des issues, ou
      l'utilisateur a dit lesquelles bloquent.
