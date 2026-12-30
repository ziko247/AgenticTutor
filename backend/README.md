# Backend — FastAPI et Supabase local

**Phase 14.** Le schéma reste à 19. Relancer FastAPI après mise à jour du code et des fichiers de cours. Les 24 leçons passent par `POST /api/v1/me/lessons/tutor`. Démarrer Ollama en local sur 11434 avec `qwen3.5:4b`. Pour le second modèle installé, définir `$env:TUTOR_MODEL='qwen3.5:9b'` avant le lancement de l’API. Avec `$env:TUTOR_ENABLED='false'`, le serveur emploie les questions du cours. Les 18 nouveaux passages sont réservés à la démonstration locale en attendant la relecture. Voir [phase 14](../evaluation/phase-14.md).

## Parcours Python et tests de passage (F03, F08 à F10, F13)

**Phases 11 et 13.** Appliquer `npx.cmd --no-install supabase migration up --local` depuis la racine puis redémarrer FastAPI et Next.js. Le schéma 18 ajoute les leçons intermédiaires, le schéma 19 les tests de niveau. Pour les niveaux 2 et 3, lire `GET /api/v1/me/lessons/advanced?level=2` ou `?level=3`. Utiliser `POST /api/v1/me/lessons/level-test` avec `level` et `action` parmi `read`, `start` et `answer`. [Contrat, critères et résultats](../evaluation/phase-13.md).

**Phase 12.** Appliquer `npx.cmd --no-install supabase migration up --local` depuis la racine puis redémarrer l’API et Next.js. Le schéma 17 étend les leçons autorisées sans réinitialisation. Pour un compte placé au niveau 3, `GET /api/v1/me/lessons/advanced` lit les résultats et `POST /api/v1/me/lessons/training` reçoit par exemple `{"lesson":"parameters"}`. L’accès aux autres niveaux et aux leçons verrouillées est refusé. Voir le [protocole](../evaluation/phase-12.md).

**Phase 10.** Appliquer `npx.cmd --no-install supabase migration up --local` à la racine. Le schéma 16 conserve les données et renomme `print_assessments` en `lesson_assessments`. Redémarrer les deux services. Chaque requête à `POST /api/v1/me/lessons/training` précise `lesson` en plus des champs de phase 9. Sans ce champ, le serveur reprend `print`. Une leçon verrouillée renvoie HTTP 403. Voir [la recette](../evaluation/phase-10.md).

**Phase 9.** Le schéma 15 ajoute les épreuves de la première leçon. Le relais `POST /api/v1/me/lessons/training` reçoit `{"start": <séquence>}` pour ouvrir une série autorisée. Une réponse utilise le contrat `submission` et l’identifiant de la question en cours. Un objet vide reprend la série. Les statuts de `exam` sont `locked`, `ready`, `active`, `review` et `passed`. Voir [le protocole](../evaluation/phase-9.md).

En [phase 8](../evaluation/phase-8.md), le serveur rejoue les essais enregistrés et renvoie dans `plan` le motif du choix, les objectifs et un avis de préparation à la validation. La [sélection](app/pedagogy/training_selection.py) utilise le schéma 14 existant. Redémarrer FastAPI pour charger la nouvelle règle. Le bilan des leçons conserve son historique distinct.

La migration `20261229000100_print_training.sql` passe au schéma 14. Appliquer `npx.cmd --no-install supabase migration up --local` à la racine du projet, puis redémarrer les services. La [phase 7](../evaluation/phase-7.md) utilise `POST /api/v1/me/lessons/training`. Un objet vide reprend la série. Une soumission contient la version de banque, le numéro de séquence, l’identifiant d’exercice et la réponse. Le serveur lit uniquement le lot d’entraînement du pilote Python. Le modèle local n’est pas requis pour les indices préparés.

## Services locaux

FastAPI fournit les sondes de santé, les routes de profil et le diagnostic persistant. PostgreSQL local contient le schéma privé, les rôles limités et les questionnaires versionnés. Après envoi d’un diagnostic noté, FastAPI renvoie les bonnes réponses de la version passée et refuse toute modification des réponses soumises. Le tuteur Python utilise Ollama sur le même poste.

## Orchestration des leçons (F04 à F07 et F15)

La [phase 4](../evaluation/phase-4.md) ajoute la table privée `lesson_decisions` via `20261222000100_lesson_decisions.sql`. [L’orchestrateur](app/orchestration/lesson.py) renvoie avec la progression, l’aide et la prédiction un champ `step` qui contient `action`, `reason`, `target` et `explanation`, ou vaut `null`. Le serveur écrit la décision dans la transaction de l’événement. Si le contexte change pendant une génération, la réponse est écartée avec HTTP 409. Aucun service supplémentaire à installer.

## Suivi de maîtrise (F04, F07, F11, F13)

`GET /api/v1/me/lessons/mastery` exige le même compte Python niveau 1 que les leçons. Le serveur renvoie six estimations, la suggestion et les données de reprise. Le code et les événements bruts restent côté serveur pour cette route. Les réponses de progression et de prédiction renvoient l’estimation de la leçon après une activité enregistrée. Le calcul reprend les événements du schéma 12 et ne demande ni migration ni modèle Ollama. Voir [les paramètres et le protocole](../evaluation/phase-3.md).

## Tuteur des six leçons Python (F05 à F07, F09, F15)

L’API appelle uniquement `http://127.0.0.1:11434/api/chat` avec `qwen3.5:4b`. Le modèle doit être installé dans Ollama. Vérifier avec `ollama list`. Si nécessaire, `ollama pull qwen3.5:4b` télécharge le modèle. Démarrer l’application Ollama ou lancer `ollama serve` si aucun service n’écoute. Sans modèle, le cours et les questions de secours restent disponibles.

`POST /api/v1/me/lessons/tutor` accepte `lesson`, la révision du brouillon, une action (`hint`, `example` ou `explain`) et une question facultative de 300 caractères maximum. Le compte doit avoir accès au parcours Python 1. Une révision dépassée donne HTTP 409. Le serveur choisit le style du compte ou du diagnostic, puis l’aide et les sources. Le modèle reçoit une question et un contexte pédagogique limité, sans identifiant ni copie automatique du brouillon. La question libre reste sur le poste.

Le corps de `PUT /api/v1/me/lessons/progress` accepte `submit: true` lors d’une vérification explicite. Pour chaque leçon, le serveur enregistre l’événement dans la transaction du brouillon. La table privée `lesson_events` isole les comptes par RLS. Une empreinte de la structure du code distingue deux vérifications différentes. Les traces d’aide gardent le motif, les sources, l’action, le modèle, l’issue, le délai et les jetons produits. Une aide renvoyée ne prouve pas que l’étudiant l’a lue. Les textes des échanges ne sont pas conservés dans ce journal.

Les variables facultatives de `.env.example` contrôlent l’activation, le modèle et les quotas par minute. Le pilote autorise une génération simultanée, six par compte et vingt au total par minute, sur un seul processus. Le compteur repart à zéro au redémarrage. Pour tester l’aide sans IA, mettre `TUTOR_ENABLED=false` et redémarrer FastAPI. Voir [la comparaison locale](../evaluation/phase-1.md).

`POST /api/v1/me/lessons/practice` vérifie la révision, la question proposée et la sortie prédite. Une question déjà traitée ne peut pas être validée deux fois. `GET` et `PUT` sur `/api/v1/me/lessons/progress` renvoient aussi la proposition en cours. La durée `response_ms` vient du navigateur et reste indicative. Les décisions et leurs tests figurent dans le [guide du code](../GUIDE_DU_CODE.md).

## Progression des leçons Python (F10, F13)

Sur une base existante, appliquer `npx.cmd --no-install supabase migration up --local` à la racine puis redémarrer FastAPI et Next.js. La sonde de disponibilité attend le schéma 19.

`GET /api/v1/me/lessons/progress` renvoie les leçons visitées du compte, de la plus récente à la plus ancienne. `PUT` sur la même route reçoit `lesson`, `code`, `checked`, `answer` (indice ou `null`), `section`, `caret` et `revision`. Ces routes exigent une session et le niveau 1 de Python. Les lignes de `app_private.lesson_progress` sont isolées par RLS. Une révision inférieure ou égale à celle en base donne HTTP 409.

Le serveur vérifie lui-même le code quand `checked` vaut `true`. Dans les six leçons, seule l’épreuve valide le passage. Le serveur conserve cette validation lors des modifications suivantes. La route de vérification seule reste disponible.

`POST /api/v1/me/lessons/check` exige une session et un diagnostic courant terminé au niveau 1 de Python. Le corps contient `lesson` (`print`, `assignment`, `arithmetic`, `strings`, `input` ou `conversion`) et `code` (500 caractères maximum). Le service analyse les instructions avec `ast.parse` sans exécuter ni enregistrer le code. Il renvoie `status` (`correct`, `partial`, `incorrect` ou `unsupported`) et un message en français. Le contrôle porte sur les formes demandées par ces six exercices. Un autre programme valide peut sortir de ce cadre.

Depuis `backend/`, lancer `uv run pytest tests/unit/test_python_lessons.py` pour vérifier les corrigés et les erreurs fréquentes.

## Prérequis

- Node.js 20.9+ et npm ; la CLI Supabase 3.1.0 est verrouillée dans le package racine.
- Docker Desktop installé, avec son moteur démarré.
- Python 3.12 et [uv](https://docs.astral.sh/uv/getting-started/installation/). Les dépendances Python sont verrouillées dans `uv.lock`.

Aucun compte Supabase hébergé ni clé IA n'est nécessaire. La première exécution télécharge les images Docker et les dépendances.

## Premier lancement

Depuis la **racine du dépôt**, dans PowerShell :

~~~powershell
npm.cmd ci
docker desktop start
npm.cmd run db:start
cd backend
uv sync --frozen --python 3.12
uv run python -m tools.setup_local
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
~~~

Si Docker tourne déjà, sa commande de démarrage est inutile. Sur les autres shells, `npm` remplace `npm.cmd`. FastAPI tourne sur l'hôte ; la CLI orchestre les conteneurs Supabase sans deuxième fichier Compose.

Le premier `db:start` applique les migrations et le seed sur la base neuve. `tools.setup_local` vérifie la cible locale, crée un mot de passe aléatoire pour `app_runtime` et écrit `backend/.env`, ignoré par Git. Ne pas copier le mot de passe de remplacement de `.env.example` : ce fichier documente les variables. Une configuration existante visant une autre base est refusée. Ne jamais placer la connexion administrateur dans le serveur HTTP.

Pour les lancements suivants : `npm.cmd run db:start` à la racine, puis les deux commandes `uv run` depuis `backend/`. Le script de configuration conserve le mot de passe existant et le réapplique après une reconstruction de la base.

### Cas vérifié sur ce poste Windows : Python du venv bloqué

Application Control bloque ici `.venv/Scripts/python.exe`. Les tests et le serveur ont été exécutés avec le Python installé et les dépendances isolées du projet, sans changer les règles Windows. Après installation des dépendances, depuis `backend/` :

~~~powershell
$backendPython = uv python find --system 3.12
$env:PYTHONPATH = (Join-Path (Get-Location).Path '.venv\Lib\site-packages') + ';' + (Get-Location).Path
& $backendPython -m tools.setup_local
& $backendPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000
~~~

Dans ce même terminal, remplacer ensuite `uv run pytest` par `& $backendPython -m pytest`, et `uv run ruff` par `& $backendPython -m ruff`. Si la politique bloque aussi l'installation ou le Python de base, faire résoudre ce blocage par l'administrateur ; ne pas désactiver les protections.

## Adresses et probes

| Service | Adresse |
|---|---|
| API FastAPI | http://127.0.0.1:8000 |
| OpenAPI interactif | http://127.0.0.1:8000/docs |
| Supabase API/Auth local | http://127.0.0.1:58421 |
| PostgreSQL local | 127.0.0.1:58422 |
| Studio local | http://127.0.0.1:58423 |
| Boîte de mails locale | http://127.0.0.1:58424 |

~~~powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/live
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/ready
~~~

- `live` : HTTP 200, `{"status":"ok"}`, sans accès réseau.
- `ready` : HTTP 200, `{"status":"ready"}`, après vérification de la connexion, du rôle limité et de la version du schéma.
- Sans configuration DB, en cas de panne ou de rôle/schéma incompatible : `ready` renvoie HTTP 503 avec un message générique ; `live` reste disponible.

Les routes GET/PUT/PATCH `/api/v1/me/profile` vérifient l’identité côté serveur. Depuis le schéma 8, PATCH accepte aussi une mise à jour du style seul avec `{"revision": 1, "lesson_style": "guided"}`. Envoyer la révision courante du profil et l’une des valeurs `guided`, `standard`, `concise` ou `null` pour suivre le diagnostic. Une révision périmée donne HTTP 409. Les modifications du prénom et du langage conservent ce réglage.

Sur une base existante, appliquer les migrations depuis la racine avec `npx.cmd --no-install supabase migration up --local` après `db:start`, puis redémarrer FastAPI et Next.js.

## Configuration

Le serveur lit `backend/.env` et les variables du processus ; ces dernières ont priorité.

| Variable | Valeur par défaut / usage |
|---|---|
| DATABASE_URL | Absente : live disponible, ready à 503 ; connexion de app_runtime uniquement |
| DATABASE_POOL_SIZE | 4, entre 1 et 20, par processus |
| DATABASE_TIMEOUT | 2 secondes pour acquérir une connexion |
| CORS_ORIGINS | `["http://127.0.0.1:3000"]` ; pas de wildcard ni cookies |

Les requêtes SQL ont un délai de 1,5 seconde et les verrous de 1 seconde. Le pool utilise des transactions explicites ; `transaction_for(UUID)` initialise `app.user_id` pour la transaction seulement. **L'appelant futur devra fournir le UUID d'une identité vérifiée côté serveur**, jamais un identifiant envoyé librement par le navigateur. RLS ne remplace pas cette authentification.

## Migrations et données locales

Source unique : `../supabase/migrations/`. Aucun historique Alembic ni création automatique de tables au démarrage. Le rôle sans connexion `app_owner` possède les objets ; la CLI applique le DDL avec l'administrateur local. `app_runtime` ne possède pas les tables et n'a ni privilège superutilisateur ni bypass RLS.

Le schéma `app_private` n'est pas exposé à la Data API. Il contient langues, profils, questionnaires, questions/options/corrections, tentatives, réponses et suivi d'import. Les profils, tentatives et imports sont isolés par utilisateur ; les réponses héritent du propriétaire de la tentative. Les scores ne sont pas modifiables par les écritures ordinaires du runtime. Le futur calcul de résultat devra recevoir un chemin d'écriture dédié et testé au jalon 3.

`../supabase/seed.sql` fige la version 1 des dix banques existantes : 160 questions, dont 100 techniques et 100 clés de correction. Texte, options et règles viennent du frontend au 15 novembre 2026 ; aucune validation pédagogique supplémentaire n'est revendiquée. Les versions publiées sont immuables : créer une nouvelle version pour changer le contenu. Les brouillons localStorage v2 ne sont pas importés.

Pour **effacer et reconstruire uniquement la base locale**, vérifier la cible `agentictutor-main` et l'absence de données à conserver, arrêter FastAPI, puis depuis la racine :

~~~powershell
npm.cmd run db:reset
cd backend
uv run python -m tools.setup_local
~~~

Le reset détruit les données locales. Ne pas utiliser de cible distante/partagée. Pour arrêter les services en conservant leurs volumes : `npm.cmd run db:stop` depuis la racine. Les conteneurs disparaissent alors de Docker Desktop ; `npm.cmd run db:start` les recrée au prochain démarrage. Arrêter FastAPI avec `Ctrl+C`.

## Vérifications

Depuis `backend/` après configuration :

~~~powershell
uv run ruff check app tools tests
uv run ruff format --check app tools tests
uv run pytest -q
uv run pytest --run-integration -q
~~~

Par défaut, seuls les tests unitaires tournent ; les tests d'intégration sont explicitement ignorés. Le dernier appel exige la pile locale dédiée et crée deux identités synthétiques via Auth, puis les supprime. Il teste avec le vrai rôle runtime : isolation A/B, contexte absent et réutilisation du pool après commit/rollback, droits SQL, clés étrangères, publication, réponses terminées et nettoyage en cascade. Ne pas lancer cette suite en parallèle sur une base partagée : un test modifie temporairement le marqueur de version avant de le restaurer.

Résultats sur ce poste : **18 tests réussis**, lint et format réussis, reconstruction propre puis seed réussis, probes HTTP live/ready vérifiées. Un avertissement de dépréciation upstream signale l'utilisation de httpx par TestClient ; il ne fait pas échouer les tests. Le démarrage sur un second ordinateur n'est pas encore vérifié.

## Fichiers et suite

| Emplacement | Rôle actuel |
|---|---|
| app/main.py | Fabrique FastAPI, durée de vie du pool, CORS et probes |
| app/core/config.py | Configuration typée |
| app/core/database.py | Pool Psycopg synchrone, contrôle du rôle et transactions utilisateur |
| tools/ | Configuration locale et garde de cible des tests |
| tests/unit/ et tests/integration/ | Tests isolés et accès réel à Supabase |
| ../supabase/ | Configuration CLI, migrations SQL et seed |
| app/api/, models/, schemas/, repositories/, services/ | Dossiers réservés aux prochaines routes métier |
| app/pedagogy/, orchestration/, rag/, llm/, prompts/ | Dossiers réservés au futur tutorat |
| migrations/ | Réservé ; ne pas y créer un second historique SQL |

Les handlers HTTP sont synchrones pour l'accès SQL bloquant. Psycopg suffit pour cette tranche ; aucun ORM n'est ajouté. Lire le [plan](../docs/architecture/backend-roadmap.md), le [contrat cible](../docs/architecture/backend-api-contract.md) et la [décision 0002](../docs/decisions/0002-backend-fastapi-supabase.md). Prochaine tranche : authentification et profil, après clarification de la frontière navigateur/Auth.

## Jalon 2 : comptes et profil connectés

L’inscription et la connexion utilisent maintenant Supabase Auth via des Server Actions Next.js et des cookies HttpOnly. /dashboard est protégé ; le profil est enregistré par FastAPI, éditable et isolé par RLS. Déconnexion et récupération de mot de passe sont connectées. Cette tranche remplace les aperçus d’authentification décrits dans les sections historiques. Le diagnostic reste local jusqu’au jalon 3.

Lire [le guide complet](../docs/guides/milestone-2-auth.md) pour les commandes. Après démarrage de Supabase, exécuter python -m tools.configure_auth depuis backend/ avec son environnement, puis redémarrer FastAPI et Next.js. Les instructions Windows utilisant le Python de base restent valables. Décision : docs/decisions/0003-server-auth-sessions.md.
