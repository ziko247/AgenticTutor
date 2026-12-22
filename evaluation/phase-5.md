# Phase 5 · Séances, évolution des acquis et évaluation du tuteur

**22 décembre 2026 · Python niveau 1 · F11, F12, F13 et F15**

Un étudiant envoie cinq réponses et son bilan retient trois observations. D’où vient cet écart ? Pour le comprendre, ouvrez [Mes acquis en Python](http://127.0.0.1:3000/dashboard#mastery) sur un compte de démonstration qui commence le parcours.

## 1. Reproduire le bilan

Dans « Afficher un message », vérifiez successivement `print(Bonjour)`, `print( Bonjour )` et `print('Bonjour')`. Réussissez ensuite le QCM puis la prédiction « Bus 8 » sans consulter le corrigé.

| Événement | Effet sur le bilan | Maîtrise estimée |
| --- | --- | ---: |
| Premier programme, guillemets absents | Première réponse autonome au code | 15 % |
| Espaces modifiés | Même structure, même erreur | 15 % |
| Programme corrigé | Exercice réussi, première réponse déjà observée | 15 % |
| QCM réussi | Deuxième observation autonome | 41 % |
| Prédiction réussie | Troisième observation autonome | 83 % |

« Mes séances » compte les cinq envois. Le détail de la notion affiche trois points, dont deux réponses justes. Les 67 % de réussite et les 83 % de maîtrise répondent à deux questions différentes. Le premier chiffre décrit les réponses. Le second dépend aussi des hypothèses du [modèle bayésien](phase-3.md).

Pour faire apparaître un point à revoir, essayez aussi `print(Salut)` sans guillemets. Les deux noms distincts déclenchent le même motif. Deux versions qui diffèrent seulement par les espaces ne suffisent pas. Les difficultés sont regroupées sur tout l’historique par notion concernée. Une erreur ancienne peut donc rester visible après une réussite.

## 2. Comment le serveur reconstitue une séance

Le serveur relit les événements du compte pour les six leçons. Après au moins 30 minutes sans événement, l’action suivante ouvre une nouvelle séance. Ce seuil est une convention du pilote. Une lecture silencieuse de 40 minutes peut donc séparer deux réponses. L’intervalle affiché va du premier au dernier événement enregistré et ne mesure pas le temps de concentration.

Le bilan affiche le nombre total de séances et les trois dernières à l’heure de Casablanca. Il compte les vérifications de code, les QCM et les prédictions comme réponses. Il compte les demandes d’aide séparément. Ouvrir un corrigé marque une activité sans ajouter de réponse. Les sauvegardes automatiques et le chat de l’introduction restent hors du calcul.

Les données proviennent du journal existant, sous les droits du compte. Les empreintes des programmes restent sur le serveur. La phase 5 n’ajoute aucune copie du code ni du texte des conversations. Les séances sont recalculées à la lecture. Changer le seuil modifierait aussi le regroupement des événements passés.

## 3. Quel modèle prévoit le mieux la prochaine réponse ?

Nous avons rejoué les 14 parcours synthétiques de la phase 3. À partir de la deuxième réponse de chaque parcours, chaque modèle annonce une probabilité avant de voir le résultat. Les 29 prévisions ont le même poids. Les deux scores sont meilleurs quand ils sont plus faibles.

| Prévision | Score de Brier | Perte logarithmique |
| --- | ---: | ---: |
| BKT du pilote | 0,2902 | 0,7859 |
| Fréquence des réussites précédentes | 0,4349 | 5,0111 |
| Fréquence lissée de Laplace | **0,2803** | **0,7596** |

Le score de Brier mesure l’erreur quadratique moyenne. La perte logarithmique pénalise fortement une prédiction certaine contredite par le résultat. Nous bornons à 0,000001 la probabilité du résultat observé avant le logarithme naturel. Ce choix influe particulièrement sur la fréquence brute.

Après un seul échec, la fréquence brute annonce 0 % de réussite. Le lissage de Laplace ajoute une réussite et un échec fictifs et annonce ainsi 1/3. Cette référence simple obtient les meilleurs scores sur ce lot. Le BKT en production conserve ses paramètres afin de garder une comparaison reproductible.

| Probabilité annoncée par le BKT | Prévisions | Prévision moyenne | Réussite observée |
| --- | ---: | ---: | ---: |
| Moins de 50 % | 23 | 36,0 % | 43,5 % |
| De 50 % à moins de 80 % | 6 | 70,1 % | 33,3 % |
| Au moins 80 % | 0 | — | — |

Seules deux des six réponses du deuxième groupe sont justes. Cet écart invite à examiner le calibrage sur des parcours indépendants. Les scénarios synthétiques partagent des débuts de parcours et ne représentent pas un échantillon d’étudiants.

## 4. Que change la recommandation ?

Le [rejeu](runners/compare_paths.py) présente les mêmes programmes aux deux politiques. Le parcours fixe demande de réessayer après une erreur et propose le QCM après une réussite.

| Programme ou série | Parcours fixe | Parcours adaptatif |
| --- | --- | --- |
| Deux noms sans guillemets, puis texte correct | Réessai, réessai, QCM | Indice, exemple, prédiction |
| Valeur fixe, puis saisie sans conversion, puis entier | Réessai, réessai, QCM | Retour à la saisie, indice sur la conversion, prédiction |

La [requête de suivi](runners/decision_outcomes.sql) compte, par version de politique et par conseil, les programmes distincts suivis d’un nouvel essai dans la même leçon et les réussites à cet essai. Une absence de nouvel essai reste distincte d’un échec. La requête couvre les vérifications avec empreinte et décision enregistrée. Elle ne révèle pas si l’étudiant a suivi le conseil.

## 5. Que vaut l’aide générée ?

Un passage local avec Qwen 3.5 4B, en style standard, a couvert six questions de cours et deux demandes hors périmètre. Le système a retrouvé les six passages attendus et s’est abstenu pour les deux autres questions. Sur six appels, le filtre a accepté cinq relances et remplacé celle sur les guillemets par la question préparée.

| Mesure du service de tutorat | Résultat de cette exécution |
| --- | ---: |
| Durée médiane | 859,5 ms |
| Durée maximale | 8 593 ms |
| Jetons de sortie comptés | 177 |

La durée couvre la génération et le contrôle de la relance. Elle exclut le navigateur et les accès à la base. Le nombre de jetons ne mesure ni la consommation électrique ni le coût complet. Ces six appels ne caractérisent pas les performances sous charge.

**Relecture des cinq questions acceptées.** Les relances sur les chaînes, la saisie et la conversion restent centrées sur la notion visée. Deux formulations sont ambiguës. Pour l’affectation, écrire 5 puis le nom x ne définit pas la variable. Pour le calcul, les guillemets autour de 10 peuvent faire penser à une chaîne. Une meilleure formulation serait « Si x vaut 10 et que vous affichez x + 5, combien vaut encore x ? ». Cette revue ponctuelle ne garantit pas l’exactitude des prochaines générations.

La [requête de mesure du tuteur](runners/tutor_metrics.sql) distingue les résultats, dont les réponses rejetées et les indisponibilités. Elle donne les effectifs, la médiane, le 95ᵉ centile et les jetons connus pour les demandes enregistrées. Les réponses périmées écartées avant enregistrement n’y figurent pas.

## 6. Reproduire les contrôles

Depuis `backend/`, utilisez [l’environnement Python du projet](../backend/README.md) avec le dossier backend dans `PYTHONPATH`. Les tests d’intégration exigent la pile locale de recette et des comptes synthétiques. Ils exercent les deux requêtes SQL dans le contexte du compte. Seul le dernier script appelle Ollama, avec les limites configurées.

~~~powershell
python -m pytest tests/unit tests/integration/test_lesson_events.py --run-integration -q
python ../evaluation/runners/compare_mastery.py
python ../evaluation/runners/compare_paths.py
python ../evaluation/runners/check_code_guide.py
python ../evaluation/runners/audit_tutor.py
~~~

Depuis `frontend/`, avec les services actifs et le navigateur configuré, lancez le test du bilan et celui des conseils.

~~~powershell
npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python mastery|Python orchestration"
~~~

Les 139 tests backend sélectionnés et les deux parcours Edge ont réussi. Le bilan a été contrôlé à 375 et 1 366 pixels de largeur. Les points d’entrée figurent dans le [guide du code](../GUIDE_DU_CODE.md).

## 7. Ce qui reste à établir

Pour calibrer les paramètres, réserver des parcours d’étudiants consentants, séparer les comptes entre apprentissage et évaluation et conserver un lot final indépendant. Comparer les prévisions au lissage de Laplace sur ce lot avant tout changement de modèle.

Pour mesurer l’effet pédagogique, répartir les participants entre parcours fixe et adaptatif en équilibrant le niveau initial. Proposer les mêmes objectifs et une épreuve différée commune sans indice. Comparer la réussite sur de nouveaux exercices, documenter les abandons et quantifier l’incertitude. Aucun gain d’apprentissage chez des étudiants n’a été mesuré durant cette phase.
