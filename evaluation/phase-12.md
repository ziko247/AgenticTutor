# Phase 12 · Le parcours Python de niveau 3

**29 décembre 2026 · F02, F03, F04, F07 à F11 et F13**

## Objectif

Un étudiant qui obtient au moins 16/20 au diagnostic Python peut commencer directement les fonctions. Il avance ensuite leçon par leçon. Le serveur vérifie son placement et ses résultats avant de lui servir une activité. Le [niveau 2](phase-11.md) et les [tests de passage](phase-13.md), réalisés ensuite, permettent aussi de rejoindre ce parcours par promotion.

| Chapitre | Leçons dans l’ordre |
| --- | --- |
| Fonctions | Passer des paramètres, renvoyer un résultat, comprendre la portée des variables |
| Programmation orientée objet | Définir une classe, manipuler des objets, hériter et redéfinir une méthode |
| Robustesse des programmes | Traiter les exceptions, lire et écrire des fichiers, importer des modules |

## Exemple à reproduire

1. Utiliser un compte de test placé au niveau 3. Ouvrir **Commencer les leçons**, puis **Passer des paramètres**. Le sommaire affiche huit cadenas.
2. Cliquer sur **Utiliser le modèle**. Dans la dernière ligne, écrire `print(cout(8, 4))`. Le prix demandé est 3. Après vérification, la question reste ouverte, un indice apparaît et il reste deux essais.
3. Revenir au tableau de bord. Choisir **Continuer mon apprentissage**. La réponse envoyée est toujours visible. Remplacer 4 par 3 et vérifier. Le résultat est 24. Cette réussite au deuxième essai ne change pas le résultat du premier.
4. Essayer d’ouvrir `/dashboard/lessons?lesson=modules`. Le serveur renvoie vers la première leçon inachevée. Un appel direct à l’API d’entraînement pour cette leçon verrouillée reçoit un refus HTTP 403.
5. Une fois l’épreuve disponible, répondre aux cinq questions. Avec 4/5 ou 5/5, **Renvoyer un résultat** devient accessible et le chapitre passe à 1/3. La [fiche de démonstration](../DEMO_SOUTENANCE.md) permet de préparer le compte.

## Données et choix techniques

- Les [sources du cours](../content/curricula/python/level-3/README.md) décrivent les trois styles et la provenance. Le style ne change ni le placement ni les prérequis.
- Les [27 modèles](../content/exercises/python/level-3/templates.json) donnent 50 variantes par leçon, réparties en 25 paires. Les six formats sont l’écriture guidée, le QCM, la lecture, le fragment manquant, le débogage et la mise en situation. Les 450 variantes partagent des structures et changent de valeurs.
- Les [45 modèles d’épreuve](datasets/lesson-assessments/python/level-3/series.json) sont distincts. Deux jeux de valeurs produisent 90 questions initiales. Après ces deux séries, les valeurs changent à nouveau. Les épreuves du pilote restent distinctes d’un futur jeu scientifique indépendant.
- Le code envoyé reste du texte. Le [correcteur](../backend/app/pedagogy/advanced.py) compare les arbres syntaxiques de la réponse et du modèle. Il accepte notamment des guillemets différents. Un programme qui affiche directement la valeur attendue ne résout pas l’exercice sur les paramètres. Les contenus de fichiers sont fictifs.
- Le [schéma 17](../supabase/migrations/20261229000400_advanced_python.sql) étend les contraintes de trois tables. Chaque tentative et chaque note restent rattachées au compte et à la leçon. La migration locale a conservé les données. Le tableau de bord relit les premiers essais et les notes avec `GET /api/v1/me/lessons/advanced`.

## Ce que calcule le moteur

Le [sélecteur](../backend/app/pedagogy/training_selection.py) met à jour l’estimation bayésienne sur le premier essai de chaque exercice. Il choisit ensuite une difficulté, un format et éventuellement une notion à revoir. Le taux de réussite affiché est le nombre de premiers essais justes divisé par le nombre d’exercices commencés. Il peut atteindre 100 % alors que le modèle conserve une incertitude.

Après deux erreurs sur la même question, deux indices sont visibles. La troisième erreur donne la correction. Pour un QCM, elle suspend les autres QCM pendant 15 minutes. Une réponse classée hors grille ne consomme aucun essai.

L’épreuve exige huit exercices terminés dans au moins trois formats, une réussite autonome en code, deux premiers essais justes de suite, une estimation d’au moins 80 %, aucune difficulté répétée en attente, aucun nouvel essai en cours et aucune pause QCM. L’épreuve accepte une réponse par question et donne sa note après la cinquième. En dessous de 4/5, l’étudiant reprend l’entraînement avant une nouvelle série.

## Vérifications du pilote local

| Contrôle exécuté | Résultat observé |
| --- | --- |
| Suite backend avec Supabase local | 244 tests réussis, dont le parcours des neuf leçons et l’isolement entre deux comptes. Un avertissement de dépréciation concerne le client de test FastAPI. |
| Contrôle ponctuel des références Python | Les 9 exemples, 450 corrigés d’entraînement et 90 corrigés des séries A et B ont produit les sorties prévues. Seules les références du projet ont été exécutées, avec des fichiers en mémoire. |
| Edge et Playwright, cinq scénarios ciblés | 5 réussites. Seuils à 14 et 16, accès refusés, reprise d’une erreur, largeur de 375 px, régression au niveau 1 et parcours complet de niveau 3. |
| Compte synthétique placé à 20/20 | 72 exercices et 45 réponses d’épreuve, reprise pendant l’épreuve sur les fichiers et 3/3 dans les trois chapitres. |
| Analyse du code | Ruff et son contrôle de format sur le backend, TypeScript et ESLint sur les fichiers frontend modifiés ont réussi. |

Pour reproduire les tests, démarrer les services selon le [README](../README.md). L’essai local a utilisé Next.js sur 3017 et FastAPI sur 8017. Adapter l’adresse à la pile déjà active. Utiliser le Python du projet comme dans le [guide backend](../backend/README.md).

```powershell
Push-Location backend
python -m pytest --run-integration -q
Pop-Location
python evaluation/runners/check_code_guide.py
Push-Location frontend
$env:PLAYWRIGHT_BASE_URL = 'http://127.0.0.1:3017'
$env:CHROME_PATH = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
npm.cmd run test:e2e -- -g "advanced Python|level one validates|Python placement: 14|Python placement: 16"
Pop-Location
```

## Limites

Le niveau 3 conserve les réponses envoyées. Un texte en cours de saisie qui n’a jamais été envoyé peut être perdu. Le correcteur attend une modification précise et peut refuser un algorithme équivalent écrit autrement. Le tuteur conversationnel et le bilan détaillé par notion restent au niveau 1. Les exercices avancés emploient des indices préparés. Ces tests synthétiques mesurent le comportement de l’application. La relecture pédagogique, la calibration du modèle et la mesure des apprentissages auprès d’étudiants restent à faire.

Voir le [guide du code](../GUIDE_DU_CODE.md) pour passer de l’écran aux fonctions et aux tests.
