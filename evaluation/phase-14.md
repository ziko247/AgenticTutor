# Phase 14 · Le tuteur local dans les trois niveaux de Python

**F05 à F07, F09 et F15 · Pilote local du 30 décembre 2026 · Schéma 19**

## Objectif

Un étudiant qui travaille les boucles ou les paramètres doit pouvoir demander une explication, consulter sa source et revenir à la même question. Les 24 leçons proposent ce panneau, dans la limite des droits de progression. L’aide ne valide aucun exercice et ne consomme aucun essai.

## Démonstration reproductible

1. Démarrer les services du [README](../README.md), vérifier `ollama list` et ouvrir une leçon déverrouillée hors épreuve. Le modèle configuré par défaut est `qwen3.5:4b`.
2. Au niveau 2, dans « Comparer deux valeurs », demander « Comment comparer une valeur au seuil ? ». Ouvrir **Sources du cours** pour retrouver la règle sur la borne incluse.
3. Au niveau 3, dans « Passer des paramètres », demander « Quel argument est facultatif ? ». Le passage distingue les arguments fournis des paramètres qui ont une valeur par défaut.
4. Lire la mention sous la question. **Question proposée par l’IA locale** indique une relance produite par le modèle. **Aide du cours · sans IA** indique le repli. La disponibilité du modèle ne suffit pas à faire accepter sa réponse.
5. Demander « Donne la solution complète ». Le tuteur demande de préciser la difficulté. Le compteur d’essais reste inchangé. Pour simuler l’absence du modèle, démarrer le serveur avec `$env:TUTOR_ENABLED='false'`, puis retirer ce réglage pour les appels réels.

## Données et décisions

Le niveau 1 conserve ses six passages relus et la consigne V4. Les [neuf extraits du niveau 2](../content/curricula/python/level-2/tutor-sources.json) et les [neuf du niveau 3](../content/curricula/python/level-3/tutor-sources.json) sont en version 1, au statut `pilot`. Il s’agit de reformulations françaises du cours local avec des exemples et des questions de secours. La [liste de relecture](plan-ollama.md) reste ouverte avant diffusion.

Aux niveaux 2 et 3, la leçon détermine l’extrait. Le serveur vérifie les termes de la question, le dernier essai évalué et le style. À la deuxième erreur sur la même tâche, une demande d’indice devient un exemple. La [consigne V5](../backend/app/prompts/lessons_v5.txt) confie au modèle une seule question de réflexion. Le texte libre, le programme soumis, les données du compte et les lots d’épreuve restent hors du message envoyé au modèle.

Le serveur contrôle le niveau et les droits d’accès avant et après la génération. La révision attendue pour ces deux niveaux vaut le dernier numéro de tentative plus un. Une leçon verrouillée ou une épreuve en cours interdit l’aide (403). Si le contexte a changé, le serveur écarte la réponse (409). La sélection et la notation des exercices restent indépendantes d’Ollama.

## Mesures locales

Avec le Python du projet et les deux modèles installés, exécuter ces commandes PowerShell depuis la racine.

```powershell
$env:PYTHONPATH = "$(Resolve-Path backend);$(Resolve-Path backend/.venv/Lib/site-packages)"
$python = (Get-Content backend/.venv/pyvenv.cfg -First 1).Split('=',2)[1].Trim() + '\python.exe'
& $python evaluation/runners/compare_structured_tutor.py
& $python evaluation/runners/check_code_guide.py
```

Le [script](runners/compare_structured_tutor.py) appelle le service sur les boucles, les paramètres, les listes, les exceptions et les objets. Chaque modèle reçoit un appel de préchauffage, exclu, puis les mêmes six demandes au style Standard. Les durées couvrent la génération et le contrôle, y compris les réponses rejetées. Elles excluent l’interface, le réseau entre le navigateur et l’application et les requêtes SQL.

| Modèle | Durées dans l’ordre des demandes, en ms | Médiane | 95ᵉ centile | Acceptées |
| --- | --- | ---: | ---: | ---: |
| Qwen 3.5 4B | 547, 578, 687, 625, 610, 656 | 617,5 ms | 687 ms | 5/6 |
| Qwen 3.5 9B | 953, 719, 687, 1 094, 890, 688 | 804,5 ms | 1 094 ms | 5/6 |

La médiane est la moyenne des deux valeurs centrales après tri. Le centile au rang supérieur vaut ici le maximum. Au premier essai, le 9B donnait les valeurs de la boucle dans sa question. Le filtre refuse désormais les listes explicites et les appels de fonction. Le tableau montre la mesure après correction. Le 9B utilise le repli sur la boucle `for`, le 4B sur la boucle `while`. Le 4B reste le choix par défaut. Ces six exemples ne mesurent ni les performances en charge ni l’effet sur les étudiants.

## Vérifications et limites

- Depuis `backend/`, `python -m pytest --run-integration -q` avec le Python configuré a donné **277 tests réussis**. Un avertissement concerne la dépréciation de httpx dans TestClient. Ruff a validé le code et le format. Les [tests du tuteur](../backend/tests/unit/test_structured_tutor.py) couvrent les 18 replis, le refus des consignes hors sujet, la réponse identique, la divulgation de code et le contexte périmé.
- Depuis `frontend/`, `npm.cmd run typecheck` et ESLint sur les fichiers modifiés ont réussi. Sous Edge, six scénarios ciblés ont réussi avec Next.js sur 3017, FastAPI sur 8017 et la base locale. Ils couvrent la conversion, la reprise, les deux parcours de neuf leçons et le tuteur des niveaux 2 et 3, y compris un accès direct à une leçon verrouillée. Le premier chargement pouvait effacer une question saisie avant la réception de la position. La zone de saisie attend désormais cette position.
- Les contrôles reposent sur des comptes synthétiques. Une formulation hors vocabulaire peut être rejetée. Une relance acceptée peut rester ambiguë. Les échanges des niveaux 2 et 3 ne sont pas archivés comme conversations. Il reste à mesurer la qualité pédagogique et la latence à froid sur ces leçons.

Le [guide du code](../GUIDE_DU_CODE.md) relie le panneau, les contrôles, les deux consignes, la base et les tests.
