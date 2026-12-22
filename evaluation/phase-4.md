# Phase 4 · Choisir et expliquer la prochaine étape

**22 décembre 2026 · Politique `python-steps-v1` · Modèle `python-bkt-v1` · F04 à F07, F09 à F11 et F15**

Dans la leçon « Convertir une saisie en entier », un étudiant écrit le programme suivant.

~~~python
places = 5
print(places + 2)
~~~

Le calcul donnerait bien 7 pour cinq places. Mais le programme donnerait toujours 7, quelle que soit la saisie attendue. Le correcteur repère `missing_input`. Le tuteur propose de revoir la lecture d’une réponse avec `input()`. Cette erreur ne fait pas baisser l’estimation de maîtrise de la conversion.

L’étudiant peut suivre le lien, masquer la suggestion ou continuer. S’il remplace `5` par `input()`, la difficulté change. La saisie existe désormais, mais c’est une chaîne. La prochaine aide porte sur la conversion.

## Où intervient l’intelligence ?

| Composant | Ce qu’il décide | Où le montrer |
| --- | --- | --- |
| Correcteur Python | Il reconnaît les formes prises en charge et qualifie l’erreur sans exécuter le programme. | [`check_answer` et `check_interaction`](../backend/app/pedagogy/python_lessons.py) |
| Modèle probabiliste | Le suivi bayésien des connaissances (BKT) estime la maîtrise à partir des premières réponses autonomes. | [`summarize` et `update`](../backend/app/pedagogy/mastery.py) · [calcul de phase 3](phase-3.md) |
| Règles d’adaptation | Elles identifient la notion en cause et cherchent une question disponible dans la banque. | [`topic`, `observed` et `recommend`](../backend/app/pedagogy/adaptation.py) · [phase 2](phase-2.md) |
| Orchestrateur | Il réunit le verdict, l’historique, l’estimation et la question disponible. Il propose une action et attend l’étudiant. | [`evaluate` et `advance`](../backend/app/orchestration/lesson.py) · [`choose_step`](../backend/app/pedagogy/routing.py) |
| Modèle de langage local | Sur demande d’aide, Ollama peut rédiger une question de relance à partir des sources retenues. Le serveur contrôle le résultat et dispose d’une formulation de secours. | [`Tutor.respond`](../backend/app/services/tutor.py) · [expériences de phase 1](phase-1.md) |

La politique de décision est écrite en Python. Ses règles peuvent être lues et retestées. Aucun entraînement d’une politique par renforcement n’a eu lieu. Le modèle de langage ne note pas le code, ne choisit pas les permissions et ne modifie pas le niveau.

## Un tour de la boucle

~~~mermaid
flowchart TD
  A[Action de l’étudiant] --> B[Session et accès Python niveau 1]
  B --> C{Action demandée}
  C -->|Vérification ou QCM| D[Corriger]
  C -->|Prédiction| E[Vérifier la question attendue et la réponse]
  C -->|Aide| F[Choisir les sources et le type d’aide]
  F --> G[Au plus un appel local et contrôle de la sortie]
  D --> H{Révision valide ?}
  E --> H
  G --> H
  H -->|Non| I[Conflit 409]
  H -->|Oui| J[Enregistrer l’événement]
  J --> K[Actualiser le BKT et chercher une activité]
  K --> L[Choisir une suite si les indices suffisent]
  L --> M[Enregistrer la décision éventuelle et valider la transaction]
  M --> N[Afficher le résultat et laisser le choix]
~~~

L’API dispose de trois entrées pour ces interactions, sous `/api/v1/me/lessons`. `PUT /progress` enregistre le travail, `POST /practice` vérifie une prédiction et `POST /tutor` traite une demande d’aide. Un simple brouillon et une consultation de la page ne créent aucune décision. L’introduction reste en dehors du suivi individuel par notion.

## Pourquoi cette action ?

| Situation | Action | Intention pédagogique |
| --- | --- | --- |
| Forme hors grille | `clarify` | Relire la consigne sans conclure à une erreur de connaissance. |
| Programme incomplet, aide reçue ou question courte réussie | `retry` | Revenir à l’éditeur pour appliquer l’idée. |
| Erreur sur une notion différente | `prerequisite` | Ouvrir directement l’explication de cette notion. |
| Première difficulté ciblée | `hint` | Donner une piste et laisser l’étudiant chercher. |
| Même difficulté sur deux programmes distincts ou maîtrise à revoir | `example` | Montrer le raisonnement sur un autre exemple. |
| Difficulté persistante après l’exemple ou trois programmes distincts | `review` | Isoler une étape dans une prédiction plus simple. |
| Réussite après aide ou correction d’une première erreur ciblée | `transfer` | Essayer un cas inédit, dans la limite des questions disponibles. |
| Programme juste et QCM à terminer | `quiz` | Vérifier la compréhension sur un autre programme. |
| Prédictions épuisées après erreur ou estimation encore basse après réussite | `revisit` | Reprendre l’exemple guidé sans annuler la réussite de la leçon. |
| Objectifs atteints et aucune activité prioritaire | `advance` | Consulter la suite proposée dans le bilan. |

L’ordre des conditions compte. Par exemple, si une question de transfert est disponible, elle s’affiche directement. Elle reste facultative. Le programme juste et le QCM juste suffisent pour valider la leçon. Le bilan compare ensuite les six notions. Le bouton de reprise conserve sa propre destination.

### Une même erreur, deux aides différentes

Dans [le test du suivi en direct](../backend/tests/unit/test_orchestration.py), le compte préfère les explications courtes. Après `print(Bonjour)`, il reçoit un indice. Le programme reste identique. Une première réponse fausse au QCM fournit une deuxième observation autonome. La probabilité de maîtrise est alors inférieure à 50 %, ce qui déclenche le statut « À retravailler ». Une nouvelle demande d’indice donne un exemple guidé. La préférence du compte reste « En bref ».

## Trace et protection du compte

Pour le premier exemple de ce rapport, la partie `step` de la réponse contient une action, un motif, une cible et un texte.

~~~json
{
  "action": "prerequisite",
  "reason": "related_skill",
  "target": "input",
  "explanation": "Cette erreur concerne une autre notion. Vous pouvez la revoir sans perdre votre code."
}
~~~

La [migration 13](../supabase/migrations/20261222000100_lesson_decisions.sql) ajoute `app_private.lesson_decisions`. Le lien `event_id` permet de distinguer le constat du correcteur (`missing_input` dans `lesson_events`) du motif de la décision (`related_skill`). La trace conserve les versions des règles et du BKT, l’action, la cible, l’item éventuel, le pourcentage estimé et le nombre d’observations. Avant la première observation exploitable, l’estimation est nulle en base (`NULL`).

- Le serveur écrit au plus une décision par tour, liée au dernier événement de ce tour. Il ne recopie ni le brouillon ni la conversation dans la table des décisions. Le brouillon reste dans la progression du compte.
- La politique PostgreSQL vérifie le propriétaire de l’événement. Le rôle applicatif peut lire et ajouter des lignes. Une erreur d’écriture annule aussi le reste du tour.
- Pendant la génération, aucune transaction ne reste ouverte. [`still_current`](../backend/app/repositories/tutor.py) verrouille ensuite la ligne et vérifie la révision et le dernier événement. Si l’étudiant a avancé, la réponse périmée est écartée.
- Une relecture recalcule la proposition avec les règles courantes. La trace historique conserve le motif et les versions, sans figer le texte affiché. Masquer une suggestion vaut pour l’affichage courant. Le clic et le refus ne sont pas mesurés.

## Résultats de développement

| Vérification locale du 22 décembre | Résultat |
| --- | --- |
| [Table de décision](../backend/tests/unit/test_orchestration.py) | 22 cas sur 22 conformes. Le test compare l’action, la cible et le motif attendus, ou l’absence de suggestion. |
| Backend | 136 tests réussis au total, dont les 22 cas ci-dessus et 4 tests d’intégration du journal sur Supabase local. |
| [Intégration](../backend/tests/integration/test_lesson_events.py) | Relecture sans doublon, isolation entre comptes, réponse tardive simulée et annulation de la transaction en cas d’échec. |
| [Parcours Edge](../frontend/tests/flows.spec.ts) | 13 tests ciblés réussis, dont une génération locale Ollama, la reprise, le bilan et le passage de la conversion à la saisie. Contrôle de la suggestion à 375 et 1 366 pixels. |
| Contrôles du code | Ruff, TypeScript, ESLint et compilation de production Next.js réussis. |

Ces cas sont des tests de développement écrits avec les règles. Le résultat de 22 sur 22 ne mesure ni la qualité des décisions sur des cas indépendants ni le gain d’apprentissage. Le pilote couvre six leçons. Les paramètres du BKT restent à calibrer. Les recommandations du bilan et les échanges généraux de l’introduction ne sont pas historisés dans cette nouvelle table.

## Rejouer les essais

Suivez le [guide de lancement](../README.md). Sur une base locale existante, appliquez `npx.cmd --no-install supabase migration up --local` depuis la racine puis redémarrez les serveurs. La sonde attend le schéma 13. Conservez les données locales.

Depuis `backend/`, avec [le Python du projet](../backend/README.md) et la pile locale de test, exécutez les tests en série.

~~~powershell
python -m pytest tests/unit tests/integration/test_lesson_events.py --run-integration -q
python ../evaluation/runners/check_code_guide.py
~~~

Depuis `frontend/`, avec les serveurs actifs, un navigateur configuré et le modèle local chargé ou disponible pour Ollama, lancez les parcours ciblés.

~~~powershell
$env:TEST_OLLAMA = "1"
npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python tutor|Python lesson|Python beginner keeps|Python mastery|Python orchestration|smooth scrolling|auth registers"
~~~

**Pour la soutenance.** « Je peux expliquer une recommandation en remontant de l’action proposée à l’événement qui l’a déclenchée. Le BKT estime ce que l’étudiant maîtrise. Les règles choisissent la prochaine activité. Ollama intervient uniquement si l’étudiant demande de l’aide. » Le [guide du code](../GUIDE_DU_CODE.md) donne les fichiers, les fonctions et les lignes à ouvrir.
