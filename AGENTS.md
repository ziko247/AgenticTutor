# AgenticTutor — Guide pour les agents de développement

## Lire avant de modifier

1. `README.md` : état réel, fonctionnalités prévues et progression.
2. `CAHIER_DES_CHARGES_AGENTICTUTOR.md` : exigences F01–F20, priorités et recette.
3. `docs/architecture/README.md` : frontières entre composants et flux.
4. Le README du composant concerné, puis les décisions dans `docs/decisions/`.

## Conception des cours et des exercices

Pour reprendre le chantier du curriculum, lire d’abord la [fiche des sources](docs/conception/sources-du-curriculum.md), le [profil par notion](docs/conception/profil-par-notion-python.md) et [content/README.md](content/README.md). Le dossier `docs/` peut être absent d’un clone. Les décisions essentielles pour la reprise figurent ci-dessous.

- Commencer par la conception d’une leçon Python. Pour les dix parcours, organiser cours, chapitres, leçons, exemples, exercices et évaluations. Faire relire une première fiche avant de proposer un import ou une implémentation.
- Pour les leçons de programmation, lire les sources sous [Interactive Tutorials, dossier tutorials](https://github.com/ronreiter/interactive-tutorials/tree/master/tutorials). Pour Rust, compléter avec [le livre officiel](https://github.com/rust-lang/book). Pour HTML, CSS et JavaScript navigateur, utiliser [mdn/curriculum](https://github.com/mdn/curriculum) pour les objectifs et [mdn/content](https://github.com/mdn/content) pour les leçons et défis.
- Pour Python, Java, C, C++, C#, JavaScript, Go et Rust, lire le `config.json` de la piste Exercism et les fichiers de chaque exercice sélectionné. Les dépôts portent respectivement les noms `python`, `java`, `c`, `cpp`, `csharp`, `javascript`, `go` et `rust` dans [l’organisation Exercism](https://github.com/exercism). Consulter aussi les [spécifications et cas canoniques](https://github.com/exercism/problem-specifications). Vérifier la couverture piste par piste, en particulier les prérequis en C.
- Utiliser les fichiers d’origine et enregistrer le chemin, la révision, les auteurs, la langue, les adaptations, la licence et le statut de revue. Les notices Apache-2.0, MIT et CC BY-SA applicables sont à vérifier au niveau de l’élément repris. Séparer ressources approuvées, exercices d’entraînement et lots finaux d’évaluation. Les réponses, indices et variantes proposés par l’IA s’appuient sur le corpus validé. Les variantes destinées à la banque passent en revue avant publication.
- État de reprise : choix des familles de sources documenté. La sélection pédagogique, les traductions et l’import restent à réaliser. La banque locale de 100 exercices est une banque de démonstration.

## Décision de conception pour le prochain onboarding

Cette section retrace la conception initiale. Pour l’implémentation Python actuelle, lire « État actuel : diagnostic connecté » en fin de fichier. Le placement et la répartition de cinq questions communes et cinq adaptées y sont déjà livrés.

Le prototype utilise six questions de profil et une banque technique fixe par langage. Pour la prochaine version, suivre la [fiche de conception](docs/conception/01-perimetre-et-parcours-etudiant.md) et la section 8.1 du cahier des charges. Après inscription, proposer dix langages au choix puis six questions de contexte. Le débutant complet entre directement au niveau 1. Une première expérience correspond au niveau 2 pressenti et l’usage du langage au niveau 3 pressenti. Les autres étudiants passent dix questions techniques dans le langage choisi, dont certaines communes et certaines sélectionnées selon l’expérience déclarée. Le diagnostic complet compte 16 questions. Les six questions de contexte ne rapportent aucun point. Chaque bonne réponse aux dix questions de code rapporte 2 points, pour une note sur 20. Le résultat peut modifier le placement dans les deux sens. La note indique un niveau 1 de 0 à 6/20, un niveau 2 de 8 à 14/20 et un niveau 3 de 16 à 20/20. L’expérience déclarée oriente le choix des questions. Pour les étudiants qui passent le diagnostic, la note fixe le niveau de départ. Préciser la répartition des questions avant l’implémentation. Prévoir leçons, exercices et explications par niveau, puis un test de passage. Le niveau organise le parcours, les résultats par notion guident le prochain exercice et l’étudiant peut changer de style d’explication à tout moment sans changer de niveau. AgenticTutor recommande le test lorsque les réponses évaluées montrent que l’étudiant maîtrise les notions du niveau. L’étudiant peut aussi demander à passer le test plus tôt.

## État du projet

Le frontend utilise désormais Next.js App Router, TypeScript et Tailwind CSS. Lire frontend/README.md pour les commandes, routes et frontières. Landing, Auth et profil connectés, dashboard protégé et diagnostic persistant sont implémentés. Le jalon 1 backend est implémenté (FastAPI live/ready, Supabase local, migration et tests RLS). Comptes et profil connectés en local au jalon 2 ; tuteur local sur les six leçons Python du niveau 1. La direction backend retenue est FastAPI + Supabase PostgreSQL et Supabase CLI/Docker en local. La conception figure dans docs/architecture/README.md et docs/decisions/0002-backend-fastapi-supabase.md ; Auth côté serveur Next.js est retenu et implémenté dans la décision 0003.


Le diagnostic propose désormais 10 langages/technologies, avec choix initial unique et note sur 20. Les brouillons v2 sont séparés des anciens v1. Le pilote du tuteur est décrit en fin de fichier.

La landing décrit désormais le produit cible au présent à la demande explicite du porteur. Conserver ce positionnement éditorial, mais ne pas cocher les fonctions métier ni annoncer des routes métier opérationnelles dans les formulaires. Le diagnostic est multilangage et lié au compte.

## Reprise de la tranche actuelle

- Première priorité convenue : landing, authentification et onboarding pour apprendre Python.
- La landing enrichie utilise `frontend/src/app/page.tsx` et les styles en fin de `frontend/src/styles/globals.css` : surfaces menthe/vert/citron, cinq notions, exemple de boucle, profils et FAQ.
- La démo de boucle interactive est prédéfinie dans `frontend/src/features/tutor/lesson-preview.tsx` ; elle ne représente pas un tuteur IA connecté.
- `/sign-in` et `/sign-up` utilisent `frontend/src/features/auth/auth-form.tsx`. Validation puis Server Actions Supabase Auth, cookies HttpOnly ; /dashboard exige une session validée.
- `/dashboard` : page serveur dans frontend/src/app/dashboard/page.tsx, styles dans frontend/src/styles/dashboard.css. Le menu du compte ouvre le profil, les paramètres, le diagnostic ou la déconnexion. Le tableau de bord affiche l’activité sur 365 jours, le défi quotidien et, pour Python niveau 1, l’accès aux leçons sous le calendrier. Le défi ouvre la page `/dashboard/exercises`. Les validations quotidiennes sont enregistrées dans app_private.exercise_activity.
- `/onboarding` utilise les fichiers `questions.ts`, `storage.ts` et `onboarding.tsx` dans `frontend/src/features/diagnostic/`. Les réponses et l'avancement sont enregistrés via FastAPI dans Supabase ; la note sur 20 est calculée côté serveur et reste indicative. Les anciens brouillons localStorage ne sont pas importés.
- Les captures et sept tests Playwright ont servi à vérifier la tranche précédente ; relancer les contrôles adaptés après toute modification. Consulter `frontend/README.md` pour les commandes et `CHROME_PATH`.
- Le backend fournit uniquement le socle local et les probes de santé. Auth, récupération et profil sont implémentés au jalon 2. Les exercices adaptatifs et métriques pédagogiques restent à développer.
- Préserver le bloc Next.js généré dans `frontend/AGENTS.md` et lire la documentation locale de Next avant de modifier le frontend.
- Les changements frontend peuvent être non commités : inspecter `git status` avant toute opération Git et préserver le travail existant.

## Où travailler

- `frontend/` : interface, composants, parcours et client HTTP.
- `backend/app/` : API, métier pédagogique, orchestration, intégrations et persistance.
- `content/` : ressources pédagogiques autorisées, exercices, programmes et futurs schémas de validation.
- `evaluation/` : jeux figés et outils d'évaluation scientifique/pédagogique.
- `data/` : documentation des données locales ; données privées et brutes ignorées.
- `docs/` : architecture, décisions, maquettes, guides et rapport.
- `scripts/` : automatisation de développement et préparation des contenus.
- `deploy/` : future configuration d'hébergement.
- Tests techniques : `backend/tests/`, `frontend/tests/` et `tests/e2e/`.

## Conventions et frontières

- Documentation et interface en français ; noms de fichiers et identifiants de code en anglais.
- Garder les noms Fxx dans les tâches et les changements pour retrouver les exigences.
- Les règles de maîtrise et de sélection vivent dans `backend/app/pedagogy/`, indépendamment du fournisseur de LLM.
- L'orchestrateur coordonne des services et des outils autorisés ; il ne décide pas des permissions.
- Les contrôles d'accès et la validation des entrées restent côté serveur.
- Les routes API délèguent aux services ; la persistance passe par les repositories.
- Les sorties du LLM sont non fiables jusqu'à validation. Prévoir l'abstention et les erreurs.
- Les prompts sont versionnés dans `backend/app/prompts/`, sans secrets ni données privées.
- Le frontend utilisera FastAPI pour le métier ; il n’accède directement ni aux tables ni aux fournisseurs d’IA. Une exception limitée à Supabase Auth est proposée dans la décision 0002, à confirmer avant le branchement des comptes.
- Séparer contenus d'apprentissage, fixtures de tests et lots finaux d'évaluation.
- Ne pas ajouter d'agents autonomes distincts pour chaque module sans besoin démontré.

## Pendant l’implémentation

À chaque phase, livrer les deux documents suivants en français avant de déclarer la phase terminée.

- Créer `evaluation/phase-N.md` sur le modèle de [la phase 3](evaluation/phase-3.md). Inclure l’objectif, un exemple à reproduire, les données et les choix techniques, les règles ou calculs, les tests réellement exécutés, leurs résultats et les limites. Distinguer scénarios synthétiques et mesures auprès d’étudiants. Ajouter le lien dans `evaluation/README.md`.
- Actualiser [GUIDE_DU_CODE.md](GUIDE_DU_CODE.md) pour la soutenance. Pour chaque fonctionnalité et concept, indiquer le rôle, le fichier, le symbole et un lien vers sa définition avec `#L<numéro>`. Suivre le trajet interface, API, décision, données et tests quand il existe. Vérifier aussi les références des phases précédentes après formatage avec `python evaluation/runners/check_code_guide.py` depuis la racine. Corriger les références déplacées.

- Réaliser une petite tranche fonctionnelle liée à un critère de recette.
- Documenter les décisions retenues et les commandes réellement exécutables.
- À chaque évolution du projet, vérifier si les instructions de lancement du README racine ou des guides concernés doivent changer ; les maintenir exactes et à jour, y compris prérequis, services, variables, ports et commandes.
- Choisir et verrouiller les versions des dépendances lors de l'initialisation du composant.
- Ajouter les tests utiles au comportement, à la sécurité et à l'intégration modifiés.
- Consulter frontend/README.md et package.json pour les runners configurés.
- Signaler clairement ce qui n'a pas été exécuté ou mesuré.
- Mettre à jour les chemins, README et checklists après les changements.
- Cocher une fonctionnalité seulement après implémentation et vérification ; un dossier vide ne satisfait pas une exigence.
- Conserver les originaux et les modifications utilisateur existantes.

## Données et secrets

Ne jamais committer de clés, fichiers `.env` réels, conversations d'étudiants, exports personnels ou documents non autorisés. Les exemples doivent être synthétiques. Utiliser `data/raw/` et `data/private/` localement selon `data/README.md`. Les index et résultats générés ne sont pas des sources de référence.

## Prochain travail proposé

Le domaine pilote est Python et la première stack frontend est actée dans docs/decisions/0001-first-frontend.md. La prochaine tranche est le diagnostic persistant (jalon 3). Les tâches restent non réalisées dans le README tant qu'elles ne sont pas vérifiées.

## Exemples multilangages de la landing

Les exemples et sélecteurs sont dans frontend/src/features/tutor/{examples,language-select,lesson-preview,worked-example}. La page importe deux composants clients ; les sélections sont indépendantes et réinitialisent les indices du hero. Contenus statiques, pas de runtime multilangage ni de backend ajouté.

## Diagnostic multilangage actuel

Le parcours commence par un choix unique parmi 10 langages et technologies. Il contient ensuite 6 questions de profil non notées et 10 questions techniques spécifiques : chaque bonne réponse vaut 2 points, soit une note sur 20. Les banques restent à valider pédagogiquement. Navigation, revue et reprise locale sont conservées. Le format v2 est enregistré sous agentictutor.onboarding.v2 ; les anciens brouillons v1 restent intacts mais ne sont pas repris dans les nouveaux tests. Changer de langage demande confirmation et réinitialise le diagnostic courant. Aucun backend n’est branché à ce parcours, ni authentification réelle. Les commandes frontend sont inchangées.

## Simplification interne du frontend

Les identifiants, libellés et l’ordre des langages sont centralisés dans frontend/src/lib/languages.ts. Le diagnostic est uniquement à choix unique ; ses banques utilisent des tuples de quatre chaînes et une couverture typée de tous les langages. Questions, ordre des options, score et format de brouillon v2 sont inchangés. Le favicon est passé de 83 540 à 80 524 octets ; comparaison des pixels identique à 16, 32, 64, 128 et 2048 pixels. Les commandes de lancement sont inchangées.
## Fondation backend : jalon 1 livré

Lire docs/architecture/backend-foundation.md, backend-data-model.md, backend-api-contract.md et backend-roadmap.md dans le même dossier. Le contrat actuel reste 6 profils + 10 techniques, note sur 20. Le format local v2 ne versionne pas les questions : ne pas importer des indices sans preuve de correspondance. Historique SQL unique sous supabase/migrations/, configuration dans supabase/config.toml, instantané des dix banques dans supabase/seed.sql. API dans backend/app/main.py ; accès Psycopg et configuration dans app/core/. Rôle app_owner sans LOGIN, runtime limité app_runtime, schéma app_private non exposé à la Data API. transaction_for(UUID) exige une future identité vérifiée, jamais un user_id libre fourni par HTTP. Le runtime ordinaire ne peut pas écrire les résultats ; prévoir le chemin de complétion dédié au jalon 3.

Lire backend/README.md pour npm.cmd ci/db:start à la racine, uv sync --frozen et tools.setup_local depuis backend/, puis uvicorn. La CLI 3.1.0 et les dépendances Python sont verrouillées. Sur ce Windows, le Python du venv est bloqué par Application Control ; le guide donne la commande vérifiée avec le Python de base et PYTHONPATH, sans modification de sécurité.

Vérifications du 15 novembre 2026 : 18 tests passent (dont intégration réelle), Ruff lint/format, reset local et seed propres, live/ready via HTTP. Tests DB opt-in avec pytest --run-integration : cible locale dédiée uniquement, identités synthétiques supprimées, pas d’exécution parallèle sur une base partagée. Aucun secret à afficher ; backend/.env et l’état CLI restent ignorés. Préserver le frontend. Prochaine tranche : diagnostic persistant ; compte-first/diagnostic-first et édition après résultat restent ouverts. Auth et profil implémentés au jalon 2 ; aucun tuteur IA connecté.

## Tableau de bord provisoire : validation du 15 novembre 2026

État historique du prototype, remplacé par le jalon 2 ci-dessous. Lint, typecheck, build et 12 tests navigateur passent, incluant dashboard responsive et clavier. Hallmark rendu : 0 FAIL/REFLEX/WARN, captures desktop/mobile inspectées ; prototype simple, sans nouvelle dépendance. Le prochain branchement Auth devra protéger les vraies données et remplacer la navigation d’aperçu par une transition après inscription/session confirmée.

## Jalon 2 : comptes et profil connectés

L’inscription et la connexion utilisent maintenant Supabase Auth via des Server Actions Next.js et des cookies HttpOnly. /dashboard est protégé ; le profil est enregistré par FastAPI, éditable et isolé par RLS. Déconnexion et récupération de mot de passe sont connectées. Cette tranche remplace les aperçus d’authentification décrits dans les sections historiques. Le diagnostic reste local jusqu’au jalon 3.

Lire docs/guides/milestone-2-auth.md pour les commandes. Après démarrage de Supabase, exécuter python -m tools.configure_auth depuis backend/ avec son environnement, puis redémarrer FastAPI et Next.js. Les instructions Windows utilisant le Python de base restent valables. Décision : docs/decisions/0003-server-auth-sessions.md.

## Défilement

Lenis est initialisé dans frontend/src/components/smooth-scroll.tsx depuis le layout racine. Il respecte prefers-reduced-motion, les ancres et les zones défilables imbriquées. Les commandes de lancement ne changent pas ; relancer npm.cmd ci après mise à jour du lockfile frontend.

## État actuel : diagnostic connecté

Phase 4, F04 à F07 et F15. L’[orchestrateur](backend/app/orchestration/lesson.py) réunit le correcteur, le suivi bayésien et la sélection de l’activité. [La règle de décision](backend/app/pedagogy/routing.py) propose une seule suite facultative. Conserver l’écriture atomique des décisions et des événements, la vérification du contexte après génération et le choix de l’étudiant. Voir [le bilan](evaluation/phase-4.md).

F02, F08–F10, Leçons Python : un diagnostic Python terminé au niveau 1 ouvre `/dashboard/lessons`. « Premiers programmes » propose « Afficher un message » (`?lesson=print`), « Donner un nom à une valeur » (`?lesson=assignment`) et « Calculer avec des variables » (`?lesson=arithmetic`). « Texte et interaction » poursuit avec `strings`, `input` et `conversion`. Contenus sous `content/curricula/python/level-1/`, sommaire dans `frontend/src/features/lessons/curriculum.ts` et correction dans `backend/app/pedagogy/python_lessons.py`. Les exemples de saisie sont simulés. F13, reprise du chapitre. La page appelle `PUT /dashboard/lessons/progress` qui transmet le brouillon à FastAPI (`GET` et `PUT /api/v1/me/lessons/progress`). L’API vérifie le code sans l’exécuter et contrôle le QCM. Une leçon terminée le reste en cas de révision. Le tableau de bord reprend la dernière leçon inachevée à la section enregistrée. Conserver les tests de cohérence du corrigé et du QCM. L’introduction accepte également les questions générales.

F05 à F07, F09 et F15, phase 2. Lire `GUIDE_DU_CODE.md`. Le panneau `tutor-panel.tsx` utilise `POST /dashboard/lessons/tutor` relayé vers `/api/v1/me/lessons/tutor`. Les six extraits relus sont dans `tutor-sources.json`. `app/pedagogy/lesson_tutor.py` choisit l’aide et `adaptation.py` propose les prédictions de `practice.json`. Le serveur vérifie la réponse via `POST /api/v1/me/lessons/practice`. Ollama utilise `qwen3.5:4b` et `lessons_v4.txt` pour la question de réflexion. Préserver le repli sans génération et la séparation entre modèle et verdict. Les événements restent dans `app_private.lesson_events` sous RLS. Une sauvegarde seule ne compte pas comme essai. Conserver les essais du pilote de conversion dans `evaluation/phase-1.md`.

F04, F07, F11 et F13, phase 3. Le [bilan](frontend/src/features/lessons/mastery.tsx) lit `GET /api/v1/me/lessons/mastery`. Le calcul dans `backend/app/pedagogy/mastery.py` utilise le journal chronologique des six leçons, indépendamment de la fenêtre courte d’aide. Préserver l’isolement par compte, les premiers essais autonomes, le statut non évalué et la reprise distincte de la recommandation. Voir [le protocole](evaluation/phase-3.md). Le modèle n’est pas calibré. Les notions du diagnostic ne sont pas encore reliées au bilan.

### Préférences du diagnostic pour le parcours Python

La leçon pilote lit `attempt.answers.difficulty` dans le diagnostic terminé du compte. La question est « Quel point de départ vous rassure ? ». L’API renvoie l’indice de l’option, y compris pour le parcours dispensé du test technique. En l’absence de réponse connue, utiliser Standard.

| Indice | Réponse du diagnostic | Variante initiale |
| --- | --- | --- |
| `0` | Des explications très guidées | Pas à pas |
| `1` | Un équilibre entre indices et autonomie | Standard |
| `2` | Des défis pour me tester | En bref |

Le score technique sert au placement. La leçon affiche directement l’explication. Le seul sélecteur des leçons est dans `/dashboard/settings`, rubrique « Leçons Python ». Par défaut « Suivre le diagnostic » est actif (`profiles.lesson_style` à NULL). Le désactiver fixe le style actuel et propose `guided`, `standard` ou `concise`. Le réactiver remet la préférence à NULL. Le PATCH du profil utilise la révision courante et laisse les réponses du diagnostic intactes.

Usages prévus pour des tranches ultérieures :

- `rhythm` guidera les rappels d’étude selon le rythme souhaité par l’étudiant.
- `subject` guidera la sélection d’exercices sur la page Exercices selon le contexte d’apprentissage de Python choisi dans le diagnostic.

F02/F03 : le premier accès authentifié ouvre `/onboarding`. Le profil est créé à cette première visite. Les connexions suivantes ouvrent `/dashboard`, qui permet de reprendre un diagnostic en cours.

F03 : depuis le schéma 7, PostgreSQL attribue le niveau de départ à partir de la note des tentatives Python adaptatives. Un niveau 1 avec une note représente un test passé. La dispense se reconnaît à sa note NULL.

F02/F03 : la migration `20261201000100_python_five_adapted.sql` (schéma 6) active la sélection 5 + 5 pour les nouvelles tentatives Python. Les tentatives antérieures conservent leur questionnaire. Les cinq questions communes sont aux positions 7 à 11, la variante aux positions 12 à 16.

F02/F03, Python v1 : après six réponses de contexte, FastAPI et PostgreSQL peuvent terminer une tentative « Jamais, je découvre » au niveau 1 avec `score` et `correct_count` à NULL. Le récapitulatif, le dashboard et le profil affichent la dispense. La migration `20261130000300_python_beginner_placement.sql` porte le marqueur de disponibilité à 5.

/onboarding nécessite une session. Les Server Actions de frontend/src/features/diagnostic/actions.ts passent par FastAPI (backend/app/api/diagnostic.py) ; les tentatives et réponses appartiennent au compte via RLS. Le score est calculé côté base à partir du questionnaire versionné. F03/F10 : après l’envoi, la tentative est verrouillée et le récapitulatif présente la correction des questions techniques passées. Recommencer permet d’ouvrir une tentative vierge et conserve l’historique. Les anciens brouillons localStorage ne sont pas importés. Les mentions de diagnostic local et de jalon 3 non démarré dans les sections historiques ci-dessus sont dépassées.

Appliquer les migrations avec npx.cmd --no-install supabase migration up --local après db:start sur une base existante, puis redémarrer FastAPI et Next.js. Ne pas utiliser db:reset : il efface les données locales. Voir README.md pour le lancement complet.

La récupération de mot de passe exige un échange PKCE de récupération et un cookie signé lié à la session. La commande tools.configure_auth crée AUTH_RECOVERY_SECRET en local. La sonde de disponibilité exige le schéma 19 (`20261229000600_python_level_tests.sql`).

## Phase 9 · Progression stricte

La [phase 9](evaluation/phase-9.md) remplace les règles historiques de fin de leçon pour `print`. Seule la note de l’épreuve ouvre la suite. Préserver les anciens brouillons, la séparation des lots et le contrôle d’accès côté serveur.

## Phase 10 · Six leçons

La [phase 10](evaluation/phase-10.md) applique la même règle aux six leçons Python du niveau 1. La clé `lesson` isole les réponses et épreuves du compte. Garder les tables du schéma 16, la distinction entre activités libres et validation, et la séparation des exemples d’entraînement et d’évaluation. Toute modification des énoncés déjà utilisés demande une nouvelle version. Les variantes restent réservées au pilote local.

## Phase 12 · Python niveau 3

La [phase 12](evaluation/phase-12.md) ouvre neuf leçons après un diagnostic Python de 16 à 20/20. Préserver la séparation des parcours et des séries, les prérequis vérifiés par le serveur et la reprise des réponses envoyées. À cette étape, le tuteur conversationnel était limité au niveau 1. Ne pas confondre styles d’explication, placement et tests de passage.

## Phases 11 et 13 · Niveau 2 et progression

Les [leçons de niveau 2](evaluation/phase-11.md) utilisent le moteur du niveau 3. Le [test de passage](evaluation/phase-13.md) exige les leçons du niveau et 8/10, avec trois soumissions sur 24 heures. Utiliser `current_level` pour le parcours, conserver `placement_level` pour le diagnostic, et garder le tuteur hors des épreuves. Les [sources proposées pour Ollama](evaluation/plan-ollama.md) attendent une relecture.

## Phase 14 · Aide locale dans les 24 leçons

La [phase 14](evaluation/phase-14.md) utilise la consigne V4 au niveau 1 et V5 aux niveaux 2 et 3. Conserver la vérification des droits et du contexte avant et après génération, le repli, la séparation des épreuves et le statut de démonstration des 18 nouveaux extraits. La relecture humaine reste nécessaire avant publication. Ne pas inclure le code de l’étudiant ni sa question libre dans la consigne V5.
