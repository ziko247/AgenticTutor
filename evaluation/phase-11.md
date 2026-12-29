# Phase 11 · Python niveau 2

**F02 à F04, F07 à F11 et F13 · Pilote local**

## Objectif et exemple à reproduire

Un diagnostic Python de 8 à 14/20 ouvre les trois chapitres du niveau 2. Dans **Conditions**, ouvrir **Comparer deux valeurs**. Pour tester si 8 atteint un seuil de 8, utiliser le modèle et remplacer le trou par `>`. Vérifier que l’indice laisse deux essais, puis saisir `>=` dans le programme. La condition devient vraie et la sortie vaut 9. Le premier essai reste compté comme une erreur.

**Boucles** introduit `for`, `while` et les accumulateurs. **Collections** couvre les listes, les dictionnaires et les compréhensions. La [fiche des sources](../content/curricula/python/level-2/README.md) distingue le cours, les exercices et les séries réservées.

## Données, calculs et décision

Les neuf leçons proposent trois styles. Les 27 modèles donnent 450 variantes d’entraînement. Les 45 modèles d’épreuve, avec deux jeux de valeurs, donnent 90 questions initiales. Le serveur compare les structures syntaxiques du code sans exécuter les réponses. Les marqueurs de trou du niveau 2 préservent les crochets des listes.

Le [moteur commun](../backend/app/pedagogy/advanced.py) garde l’ordre propre à chaque niveau. Au premier essai, le [sélecteur](../backend/app/pedagogy/training_selection.py) met à jour la maîtrise estimée. La réussite au premier essai est le nombre de réponses correctes dès le départ divisé par le nombre de tâches commencées. Après au moins huit activités, trois formats et les autres [critères de maîtrise](phase-12.md), l’étudiant doit obtenir au moins 4/5 à l’épreuve. Le schéma 18 étend les trois tables de progression sans supprimer les résultats précédents.

## Vérifications

- Dans `backend`, `python -m pytest --run-integration -q` a donné 255 réussites avec le schéma 18. Les tests vérifient les prérequis et l’isolation des comptes aux niveaux 2 et 3.
- Dans `frontend`, `npm.cmd run test:e2e -- -g "intermediate Python"` a validé le parcours dans Edge, du diagnostic à 10/20 aux trois compteurs à 3/3. Le scénario a envoyé 72 réponses d’entraînement et 45 réponses d’épreuve.
- Un contrôle local des seuls corrigés du projet a vérifié les sorties des 9 exemples, 450 activités et 90 questions initiales.

## Limites

Les variantes réutilisent des structures. Une solution de forme différente peut sortir de la grille. Les résultats concernent des comptes synthétiques. La relecture des contenus et l’étude de leur efficacité auprès des étudiants restent à faire. Le chat Ollama attend la revue de ses sources. Voir le [guide du code](../GUIDE_DU_CODE.md).
