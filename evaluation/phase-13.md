# Phase 13 · Tests de passage et fin du parcours Python

**F03, F10 et F13 · Pilote local**

## Objectif

Vérifier qu’un étudiant peut mobiliser les acquis de plusieurs chapitres avant de changer de niveau. La note initiale reste dans le diagnostic. La vue `app_private.python_levels` détermine le niveau actuel à partir du placement et des tests réussis.

| Niveau | Prérequis | Résultat à partir de 8/10 |
| --- | --- | --- |
| 1 | 6 leçons validées | Accès aux conditions du niveau 2 |
| 2 | 9 leçons validées | Accès aux fonctions du niveau 3 |
| 3 | 9 leçons validées | Mention « Parcours validé » |

La progression stricte s’applique au pilote. L’option de passage anticipé de la conception initiale reste désactivée. Le format de dix questions, le seuil de 8/10 et le décompte à la soumission sont les choix retenus pour les essais. Leur pertinence pédagogique reste à évaluer.

## Démonstration reproductible

1. Sur un compte Python de niveau 1, ouvrir la dernière entrée du sommaire. Vérifier le nombre de leçons restantes. Une ouverture directe par l’URL ne contourne pas ce contrôle.
2. Après les six validations, ouvrir **Test de passage** sur le tableau de bord. Commencer la première série. Saisir `Quai 12` pour le premier affichage.
3. Envoyer la réponse et actualiser. La question 2 reste affichée. Le test ne fournit aucun indice et ne donne aucun verdict intermédiaire.
4. Terminer les dix questions. À 7/10, la page indique les notions à revoir et le niveau reste inchangé. À 8/10, le bouton **Ouvrir le niveau 2** apparaît.
5. Consulter le profil. Le diagnostic garde le placement d’origine. Le niveau actuel indique 2. Voir les [réponses de démonstration](../DEMO_SOUTENANCE.md).

## Données et calculs

Les [30 modèles réservés](datasets/level-tests/python/v1.json) sont originaux, en français et rédigés avec assistance IA. Le lot local version 1 attend une revue pédagogique. Chaque niveau comprend six lectures de code et quatre fragments à compléter. Le serveur change les valeurs et décale l’ordre de trois positions à chaque série. Certains mots-clés restent les mêmes. La correction compare les réponses textuelles après retrait des espaces extérieurs. La casse et les espaces internes comptent.

Chaque bonne réponse rapporte un point. Seule la dixième réponse déclenche le calcul de la note. Un étudiant dispose de trois soumissions par niveau sur 24 heures glissantes. Trois envois à 9 h, 11 h et 15 h libèrent la prochaine place à 9 h le lendemain. La base fournit l’heure. L’écran affiche l’heure de Casablanca.

Le [schéma 19](../supabase/migrations/20261229000600_python_level_tests.sql) conserve la série, les réponses, la note et l’horodatage. Les politiques de sécurité limitent la lecture et l’écriture au compte connecté. La transaction verrouille le profil pour sérialiser les envois. L’API refuse une position ou une série périmée. Le niveau effectif correspond au maximum entre le placement et le niveau acquis, plafonné à trois. Un nouveau diagnostic ne supprime pas une promotion acquise.

## Contrat et séparation du tuteur

La page appelle `POST /dashboard/lessons/level-test/turn`. Next.js vérifie le compte et transmet à `POST /api/v1/me/lessons/level-test`. Pour consulter le niveau 2, envoyer `{"level":2,"action":"read"}`. Pour commencer, transmettre `action=start` et la série renvoyée. Pour répondre, transmettre `action=answer`, la série, la position et le texte. Le serveur renvoie 403 en cas de mauvais niveau, 409 pour une action interdite ou périmée et 422 pour une entrée mal formée.

Ollama ne reçoit ni les questions ni les réponses de ce lot. Le point d’accès du tuteur bloque l’aide pendant une épreuve en cours. Le [plan Ollama](plan-ollama.md) détaille les sources à relire et les vérifications prévues pour les niveaux 2 et 3.

## Tests exécutés

- Depuis `backend`, `python -m pytest -q --run-integration --tb=short` a donné **257 réussites** avec Supabase local. Un avertissement de dépréciation concerne le client de test FastAPI. Les [tests du passage](../backend/tests/integration/test_level_tests.py) couvrent les notes 7 et 8, la conservation du diagnostic, les doublons, les comptes distincts, le tuteur bloqué et la quatrième tentative refusée. La libération de la place est vérifiée avec des horodatages synthétiques.
- Depuis `frontend`, `npm.cmd run test:e2e -- -g "intermediate Python|advanced Python|level one validates|Python lessons check typed|Python placement: 14|Python placement: 16"` a donné **7 réussites dans Edge**. Trois comptes ont terminé leur niveau de départ et leur test à 10/10. Le navigateur a rechargé chaque série à la quatrième question. Les deux promotions et la validation finale sont visibles. Next.js utilisait le port 3017, FastAPI le port 8017. Voir les variables dans le [protocole de niveau 3](phase-12.md).
- Ruff et le contrôle de format backend, TypeScript et ESLint sur les fichiers frontend modifiés ont réussi. Les liens sont vérifiés depuis la racine avec `python evaluation/runners/check_code_guide.py`.

## Limites

Le pilote mesure le fonctionnement logiciel sur des comptes synthétiques. Les modèles restent peu nombreux et les réponses attendues sont courtes. Un test réussi ne démontre pas à lui seul la capacité à développer un programme complet. La calibration du seuil, l’évaluation auprès d’étudiants et la mesure de l’effet du tuteur restent à faire. Le texte non envoyé ne survit pas à un rechargement. Après une promotion, la navigation se concentre sur le niveau acquis et les anciens résultats restent en base.

Le [guide du code](../GUIDE_DU_CODE.md) relie chaque écran aux décisions serveur et aux tests.
