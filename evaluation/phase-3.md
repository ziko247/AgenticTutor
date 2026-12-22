# Phase 3 · Estimer les acquis en Python

**22 décembre 2026 · Modèle expérimental `python-bkt-v1` · F04, F07, F11 et F13**

Sur un compte de test, l’étudiant oublie les guillemets dans `print(Bonjour)`, corrige son code, réussit le QCM puis prédit correctement la sortie d’un autre programme. Il a réussi deux des trois tâches au premier essai, soit 67 %. Le suivi bayésien estime sa maîtrise à 83 % après cette séquence. La première valeur résume ses réponses. La seconde dépend aussi des hypothèses du modèle et de l’ordre des observations. Aucune des deux ne modifie la note de placement.

## Quelles réponses comptent ?

Le [calcul](../backend/app/pedagogy/mastery.py) relit les événements du compte par ordre d’insertion. Une notion correspond à l’objectif principal d’une leçon. Le journal persiste déjà sous RLS dans `app_private.lesson_events`. Il permet de recalculer le bilan sans modifier les données historiques. Une leçon terminée avant la mise en place du journal peut donc rester non évaluée.

- **Code**. Le premier résultat interprétable est retenu. Une erreur ciblée sur un autre prérequis, une erreur de syntaxe, une réponse vide ou hors grille ne fournissent pas de preuve sur l’objectif. L’algorithme ignore les corrections et les renvois ultérieurs du même exercice.
- **QCM**. La première réponse compte. Le QCM vérifie un autre programme et ne possède pas de bouton d’indice propre. On le traite comme une tâche indépendante, même si le tuteur a été consulté pour le code. C’est une hypothèse à vérifier.
- **Aide**. Si une aide a été renvoyée, le corrigé ouvert ou une question simplifiée traitée avant la première vérification exploitable du code, cet exercice est compté à part. Le serveur ignore les abstentions. L’ouverture ou l’envoi d’une aide ne permet pas de savoir si elle a été lue.
- **Prédiction**. Une première erreur ciblée corrigée ou une réussite avec aide peut ouvrir une nouvelle question. Seules les deux variantes de transfert propres à la leçon et signalées sans aide entrent dans le modèle. Le retour à un exercice plus simple reste de l’entraînement.
- **Brouillons et temps**. L’enregistrement, la navigation, la vitesse et les demandes d’aide ne changent pas à eux seuls la probabilité.

Le bilan retient donc au plus quatre réponses distinctes par notion dans le pilote. La date visible correspond à la dernière réponse retenue. Les corrections de la page Exercices et les questions du diagnostic restent en dehors du calcul. Leur correspondance avec ces objectifs reste à valider.

## Calcul et paramètres

Le modèle reprend les équations de mise à jour du [suivi bayésien des connaissances, Yudelson, Koedinger et Gordon, section 2.1](https://www.cs.cmu.edu/~ggordon/yudelson-koedinger-gordon-individualized-bayesian-knowledge-tracing.pdf#page=2). Les paramètres ci-dessous ont été choisis pour tester le fonctionnement. Ils n’ont pas été ajustés sur des étudiants.

| Paramètre | Valeur du pilote |
| --- | --- |
| Probabilité initiale de maîtrise | 0,25 |
| Transition vers la maîtrise après une occasion de pratique | 0,12 |
| Erreur malgré la maîtrise | 0,10 |
| Réussite sans maîtrise | 0,10 pour le code, 1/3 pour le QCM, 0,15 pour une prédiction |
| Oubli | Aucun dans cette version |

Pour une probabilité de maîtrise `p`, une probabilité d’erreur `s` et de réussite sans maîtrise `g`, la prévision de réussite est `p × (1 − s) + (1 − p) × g`. Après observation, on calcule deux poids.

| Réponse | Poids A, maîtrise | Poids B, maîtrise encore absente |
| --- | --- | --- |
| Juste | p × (1 − s) | (1 − p) × g |
| Fausse | p × s | (1 − p) × (1 − g) |

On obtient `q = A / (A + B)` puis `p suivant = q + (1 − q) × 0,12`. L’arrondi intervient à l’affichage. Aucune valeur initiale ne s’affiche en l’absence d’observation.

Le premier essai donne un « Premier repère ». À partir de deux réponses, la notion est « À retravailler » sous 50 % ou « À consolider » au-dessus. « Acquis probable » demande au moins 80 %, deux réussites et deux formats observés. Le score reste incertain avec si peu d’exercices.

## Recommandation

Le graphe reprend les prérequis des deux chapitres. L’affichage précède l’affectation. L’affectation précède le calcul et l’assemblage de texte. L’assemblage prépare la saisie. La conversion demande la saisie et le calcul.

Le serveur privilégie une prédiction disponible sur un prérequis encore fragile. Sinon, il choisit parmi les leçons accessibles et inachevées, en commençant par la plus faible déjà évaluée. L’ordre du cours départage les autres. Après les six leçons, il peut proposer un dernier cas ou la relecture d’une explication. Cette suggestion reste facultative et le bouton de reprise conserve sa destination.

## Comparaison reproductible

Depuis `backend/`, utiliser l’environnement Python du projet avec `PYTHONPATH` incluant le dossier courant.

~~~powershell
python -m pytest tests/unit/test_mastery.py -q
python ../evaluation/runners/compare_mastery.py
~~~

Le [script](runners/compare_mastery.py) construit 14 parcours synthétiques. Pour chacune des 29 réponses après la première d’un parcours, il compare deux prévisions calculées avant de lire le résultat. La référence utilise la proportion de réponses justes déjà observées. Le score de Brier est la moyenne des écarts au carré entre probabilité prévue et résultat binaire. Un score plus faible correspond à une erreur plus faible.

| Prévision | Score de Brier sur ces scénarios |
| --- | ---: |
| Fréquence observée | 0,4349 |
| BKT du pilote | 0,2902 |

Ce jeu énumère des cas courts, avec plusieurs suites après une erreur et une référence non lissée. Il vérifie le calcul et ne mesure ni l’efficacité du tutorat ni la qualité prédictive sur de vrais étudiants. Pour le mesurer, figer les paramètres, séparer les étudiants d’entraînement et de test, puis contrôler les prévisions et leur calibration sur un lot inédit.
