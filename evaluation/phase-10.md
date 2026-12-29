# Phase 10 · Six leçons Python avec progression stricte

**29 décembre 2026 · Niveau 1 · F04, F07 à F11 et F13**

La phase 9 réservait l’épreuve à « Afficher un message ». Chaque leçon possède maintenant son propre entraînement, sa propre épreuve et sa propre note. L’objectif est de vérifier que l’étudiant sait réutiliser la notion sur un autre exemple.

## Reproduire la démonstration

Sur un compte de niveau 1, terminer « Afficher un message » selon la [fiche de répétition](parcours-niveau-1.md). Ouvrir « Donner un nom à une valeur ». Le premier exercice demande d’affecter 1 à `billets` puis d’afficher la valeur de la variable.

```python
billets = 1
print("billets")
```

Un premier indice apparaît. Actualiser la page pour retrouver le code et les deux essais restants. Remplacer ensuite la deuxième ligne par `print(billets)`. L’exercice est réussi avec aide. Le premier essai reste incorrect. Les questions suivantes peuvent donc différer du parcours sans faute.

Pour montrer une réussite parfaite, suivre la [fiche complète](parcours-niveau-1.md) sur un autre compte. Elle donne les réponses dans l’ordre testé. Le tableau de bord affiche six scores distincts et deux chapitres à 3/3.

## Contenu et correction

| Leçon | Ce que le correcteur cherche | Exemple de réponse insuffisante |
| --- | --- | --- |
| Afficher un message | Appel à print et texte exact | Oublier les guillemets |
| Donner un nom à une valeur | Affecter l’entier demandé et relire le nom | Afficher directement le nombre |
| Calculer avec des variables | Additionner la variable et le bon terme | Afficher un total écrit en dur |
| Assembler du texte | Concaténer dans l’ordre en conservant les espaces | Oublier l’espace final du préfixe |
| Lire une réponse avec input | Lire une valeur et la réutiliser | Écrire directement le prénom simulé |
| Convertir une saisie en entier | Convertir la saisie avant l’addition | Concaténer des chiffres ou ignorer input |

Le premier lot reprend les 50 exercices de phase 6. Le [générateur](../backend/app/pedagogy/program_bank.py) construit les cinq autres à partir de [contextes français](../content/exercises/python/level-1/programs.json). Chaque nouvelle banque contient 25 paires d’exercices, soit 18 faciles, 20 intermédiaires et 12 difficiles. Les six formats sont l’écriture, le QCM, la lecture, la complétion, la correction et la mise en situation. Les **300 exercices** comprennent des variantes paramétrées. Ce nombre ne désigne pas 300 concepts différents.

Les [contextes réservés](datasets/lesson-assessments/python/level-1/programs.json) sont distincts. Chaque leçon propose deux séries initiales de cinq questions, soit **60 questions de validation**. Après les deux séries, les valeurs changent. Les réponses de référence restent sur le serveur et dans les fichiers de travail.

Le correcteur compare les arbres syntaxiques des programmes aux formes acceptées. Les espaces autour des opérateurs et le choix des délimiteurs de chaîne peuvent varier. Une addition numérique accepte aussi les termes inversés. La conversion peut se faire à la lecture ou au moment du calcul. Le serveur ne lance aucun programme soumis. Une construction hors grille peut être refusée sans décompter d’essai. La grille ne couvre pas toutes les solutions Python valides.

## Règles de décision et données

- En entraînement, trois essais par tâche, deux indices progressifs puis correction. Après trois échecs au QCM, une pause de quinze minutes s’applique aux QCM de la leçon concernée.
- La [sélection adaptative](phase-8.md) utilise le premier essai de chaque exercice. Le modèle BKT reste distinct du taux de réussite. Dans les cinq nouvelles banques, le point à revoir est celui ciblé par la question. Cette attribution ne prouve pas la cause exacte de l’erreur.
- L’admission demande huit exercices distincts terminés dans au moins trois formats, une production de code autonome, deux réussites consécutives au premier essai et au moins 80 % de maîtrise. Une erreur récurrente non résolue, un essai en cours ou une pause de QCM empêchent le démarrage.
- L’[épreuve](phase-9.md) comporte cinq réponses définitives sans tuteur. À partir de 4/5, le serveur valide la leçon. En cas d’échec, il demande une remédiation et deux nouvelles réussites autonomes avant de réexaminer les critères.
- Le [schéma 16](../supabase/migrations/20261229000300_level_one_assessments.sql) conserve les essais et les résultats antérieurs. Les clés distinguent compte, leçon et version. Seule une note d’épreuve validée ouvre la suite. Les anciennes validations libres restent en base mais ne suffisent plus. Une leçon déjà enregistrée peut être rouverte sans créer de révision vide.

## Vérifications

Les essais portent sur des comptes synthétiques. La suite standard donne **209 tests réussis** et 23 tests d’intégration exclus par défaut. Trois tests ciblés ont été exécutés séparément avec Supabase local. Ils vérifient notamment la séparation des comptes, le refus d’une réponse associée à une autre leçon et le délai de reprise du QCM. Le client de test Starlette signale encore un avertissement de dépréciation.

Les 16 nouveaux tests unitaires parcourent les cinq banques et leurs variantes, les indices, les exercices de reprise et le correcteur. Le test Edge du parcours complet passe par les champs et boutons des cinq nouvelles leçons, soit 65 réponses après la première leçon. Les tests de reprise vérifient aussi l’actualisation et la reconnexion. Ruff, TypeScript et ESLint ont contrôlé le code modifié.

Depuis la racine avec le Python configuré selon le [README](../README.md), appliquer la migration locale puis redémarrer FastAPI et Next.js avant les tests. Les essais navigateur utilisent Edge avec `PLAYWRIGHT_BASE_URL=http://127.0.0.1:3017` et l’API sur 8017.

```powershell
npx.cmd --no-install supabase migration up --local
& $python -m pytest backend/tests -q
Push-Location backend
& $python -m pytest tests/integration/test_training.py tests/integration/test_assessment.py tests/integration/test_lesson_banks.py --run-integration -q
Pop-Location
& $python evaluation/runners/check_code_guide.py
Push-Location frontend
npm.cmd run test:e2e -- tests/flows.spec.ts -g "level one validates|Python lesson resumes|strict assessment"
Pop-Location
```

## Limites et suite

Les contenus originaux, rédigés avec assistance IA, sont réservés au pilote local. Une relecture pédagogique, une mesure auprès d’étudiants et un jeu indépendant restent nécessaires. Les résultats de ces tests vérifient le comportement logiciel. Le diagnostic sait attribuer les niveaux 2 et 3, mais les leçons de ces niveaux et les tests de passage restent à développer. Le [guide du code](../GUIDE_DU_CODE.md) indique les définitions à présenter au jury.
