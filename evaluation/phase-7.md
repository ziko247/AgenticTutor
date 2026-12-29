# Phase 7 · Trois essais sur la même question

**29 décembre 2026 · Python niveau 1 · F08, F09, F10 et F13**

Après une erreur, l’étudiant garde sa réponse et reçoit une piste. L’objectif est de lui laisser une deuxième chance, puis une troisième, avant de lui montrer une solution. Le pilote porte sur les 50 exercices de « Afficher un message ». Les deux séries d’évaluation restent réservées.

## Reproduire le scénario

Prendre un compte Python de niveau 1 qui n’a pas encore commencé cet entraînement. Dans `/dashboard/lessons?lesson=print`, descendre jusqu’à **Entraînement guidé**, après l’exemple. Cliquer sur **Vérifier ma réponse** après chaque essai.

| Envoi | Réponse | Ce que l’étudiant peut vérifier |
| --- | --- | --- |
| 1 | `print(Bienvenue)` | Premier indice. Après actualisation, la réponse reste dans l’éditeur et il reste deux essais. |
| 2 | `print("Bienvenue !")` | Deuxième indice. La solution reste cachée. |
| 3 | `print('Bienvenue')` | Réussite au dernier essai. Le panneau affiche la référence et son explication. |
| 4 à 6 | Continuer, puis sélectionner successivement les propositions 1, 3 et 4 pour `print("Olive")`. | Après le troisième échec, la correction devient visible et la pause des QCM commence. |
| Reprise | Continuer et recharger. | Le compte peut travailler la fonction manquante dans `___("Café")`. Le compteur reste actif. |

L’exercice de lecture sur les délimiteurs associé à ce QCM est réservé pour la fin de la pause. Si une autre question a déjà reçu un premier ou un deuxième essai, elle reste prioritaire. Une variante peut demander de saisir du texte plutôt que de choisir parmi quatre propositions.

## Ce qui est enregistré

La [migration du schéma 14](../supabase/migrations/20261229000100_print_training.sql) ajoute `app_private.training_attempts`. Appliquer `npx.cmd --no-install supabase migration up --local` depuis la racine, puis relancer FastAPI et Next.js. Aucun effacement de données. Les commandes de démarrage habituelles restent valables.

Chaque ligne associe au compte une leçon, une version de banque, un numéro de séquence, une activité, un numéro d’essai, la réponse envoyée, le verdict, l’aide révélée et l’horodatage. Les réponses sont privées et les règles RLS limitent leur accès au compte authentifié. Le rôle applicatif peut consulter et ajouter des lignes. Les brouillons non soumis du panneau ne sont pas enregistrés. Le journal ne contient ni les questions d’évaluation ni les corrigés de la banque.

Le [relais Next.js](../frontend/src/app/dashboard/lessons/training/route.ts) vérifie que le compte de la page correspond à la session. FastAPI exige l’accès au parcours Python de niveau 1. Envoyer `{}` à `POST /api/v1/me/lessons/training` reprend la question en cours ou ouvre la suivante si la dernière est close. Exemple de première soumission synthétique.

```json
{"submission":{"version":1,"sequence":1,"item":"print-037","answer":"print(Bienvenue)"}}
```

Le [service](../backend/app/orchestration/training.py) recalcule la tâche autorisée. Une séquence déjà utilisée, un exercice différent ou une version périmée déclenche HTTP 409 sans débit supplémentaire. La clé unique en base bloque aussi deux insertions concurrentes de même séquence.

## Règles de correction et de reprise

- Le [correcteur](../backend/app/pedagogy/training.py) traite les six formats. Un QCM utilise un indice de 0 à 3. La lecture exige une sortie exacte. Pour une complétion, les espaces du fragment sont conservés. Pour le code, le serveur lit l’arbre syntaxique d’un appel à `print` avec une chaîne constante. Il n’exécute pas la réponse.
- Une erreur de syntaxe ou un oubli de guillemets peut être évalué. Une forme hors grille comme `print(input())` ou une réponse vide ne consomme aucun essai. Le serveur ne communique ni la prochaine aide ni la référence avant clôture. Une première erreur ouvre l’indice 1, une deuxième ouvre l’indice 2. Une réussite ou le troisième échec clôt la tâche.
- La durée restante vaut le maximum entre zéro et la différence, arrondie à la seconde supérieure, entre la fin de la pause et l’heure PostgreSQL. La pause expire quinze minutes après le troisième échec au QCM. L’horloge du navigateur ne pilote que l’affichage.
- La reprise privilégie une question entamée puis une variante encore inédite après échec. À défaut, la rotation alterne les formats par difficulté croissante. Une question close n’est jamais rejouée dans la même version du lot. Le compteur indique les exercices clos et les réussites, y compris les réussites après indice.

## Contrôles réalisés

Les tests utilisent des données synthétiques. Les résultats ne mesurent pas un gain pédagogique.

| Contrôle | Résultat |
| --- | --- |
| Tests serveur par défaut | 185 réussis. 21 tests d’intégration désactivés par défaut. Un avertissement de dépréciation du client Starlette/httpx. |
| [Test PostgreSQL ciblé](../backend/tests/integration/test_training.py) avec activation explicite | 1 réussi sur la pile locale. Deux comptes synthétiques isolés. Rejeu, mauvaise version, quatrième tentative, demande d’un autre QCM et écriture pour autrui refusés. |
| [Politique de correction](../backend/tests/unit/test_training_policy.py) | Les 50 références passent. Vérification des indices, variantes, fin de banque, espaces, formes hors grille et frontière des 900 secondes. |
| Playwright sous Edge | 7 scénarios réussis, dont le rechargement après erreur, la largeur de 375 pixels, le délai persistant, la validation historique, la reprise, le tuteur et le bilan. |
| Vérifications statiques | Ruff et format sur les huit fichiers Python concernés, TypeScript sans émission, ESLint ciblé. |

Le premier test navigateur attendait une lecture de code pendant la pause. Cette lecture est précisément la variante réservée. Le test vérifie maintenant la complétion proposée pendant le délai. Pour contrôler l’expiration sans modifier la durée réelle, le test SQL recule uniquement les dates des essais du compte synthétique de seize minutes. La limite exacte est vérifiée en test unitaire.

### Rejouer les tests ciblés

Depuis la racine, avec Python 3.12 et les dépendances du backend installées, utiliser les variables PowerShell définies dans [la phase 6](phase-6.md). Les tests d’intégration exigent la pile locale dédiée et le schéma 14. Pour le navigateur, les deux services doivent être lancés et `CHROME_PATH` doit désigner le navigateur installé.

```powershell
& $python -m pytest backend/tests/unit/test_training_policy.py -q
Push-Location backend
& $python -m pytest tests/integration/test_training.py --run-integration -q
Pop-Location
& $python evaluation/runners/check_code_guide.py
Push-Location frontend
npm.cmd run test:e2e -- tests/flows.spec.ts -g "print training"
Pop-Location
```

## Limites et suite

Le statut `pilot` autorise le lot d’entraînement dans cette expérimentation locale. La relecture pédagogique pour publication reste ouverte. Les indices sont préparés, sans appel à Ollama. La pause concerne les QCM de cette série. Les anciennes activités de validation et leurs aides restent accessibles séparément. Les nouveaux essais n’alimentent pas encore le BKT, les séances ou le verrouillage des leçons. La phase 8 doit sélectionner les exercices d’après les difficultés observées. La phase 9 traitera la maîtrise, les huit exercices minimum et la progression stricte. Le [guide du code](../GUIDE_DU_CODE.md) indique les définitions à présenter au jury.
