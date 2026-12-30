<p align="center">
  <img src="assets/agentictutor-mark.svg" alt="" width="56" height="56">
</p>

<h1 align="center">AgenticTutor</h1>

AgenticTutor est un projet de fin d’année. Le parcours Python comprend 24 leçons, 8 chapitres et 3 niveaux. Le tuteur tient compte des essais et propose des indices. Ollama peut formuler une question de réflexion hors épreuve. Les règles du serveur déterminent les notes et les passages. Les exemples de la page d’accueil restent prédéfinis.

[Guide du code par fonctionnalité](GUIDE_DU_CODE.md) · Écrans, API, décisions du tuteur, schéma et tests.

**Rapports** · [Phase 1 – Tuteur local](evaluation/phase-1.md) · [Phase 2 – Adaptation en séance](evaluation/phase-2.md) · [Phase 3 – Suivi bayésien](evaluation/phase-3.md) · [Phase 4 – Orchestration](evaluation/phase-4.md) · [Phase 5 – Séances et évaluation](evaluation/phase-5.md) · [Phase 6 – Banque pilote](evaluation/phase-6.md) · [Phase 7 – Trois essais](evaluation/phase-7.md) · [Phase 8 – Sélection adaptative](evaluation/phase-8.md) · [Phase 9 – Validation](evaluation/phase-9.md) · [Phase 10 – Six leçons](evaluation/phase-10.md) · [Phase 11 – Niveau 2](evaluation/phase-11.md) · [Phase 12 – Niveau 3](evaluation/phase-12.md) · [Phase 13 – Tests de passage](evaluation/phase-13.md) · [Phase 14 – Ollama dans les trois niveaux](evaluation/phase-14.md)

## Aperçu de l’application

### Accueil

[![Page d’accueil avec un exemple interactif de boucle Python](assets/screenshots/accueil.png)](assets/screenshots/accueil.png)

Le tableau de bord présente un compte de démonstration en Python niveau 1. La capture des leçons montre le prototype de mise en page.

| Connexion | Tableau de bord |
| --- | --- |
| [![Formulaire de connexion AgenticTutor](assets/screenshots/connexion.png)](assets/screenshots/connexion.png) | [![Tableau de bord avec le défi du jour, le calendrier et l’accès aux leçons](assets/screenshots/tableau-de-bord.png)](assets/screenshots/tableau-de-bord.png) |

| Diagnostic | Leçons Python |
| --- | --- |
| [![Première question de contexte du diagnostic Python](assets/screenshots/diagnostic.png)](assets/screenshots/diagnostic.png) | [![Leçon Afficher un message avec le sommaire et les conseils](assets/screenshots/lecons.png)](assets/screenshots/lecons.png) |

## 1. Installer les prérequis sur Windows

1. Installez [Git](https://git-scm.com/download/win), [Node.js](https://nodejs.org/en/download) (20.9 ou plus récent, avec npm), [uv](https://docs.astral.sh/uv/getting-started/installation/) et [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/).
2. Ouvrez Docker Desktop et attendez que le moteur soit démarré.
3. Ouvrez une nouvelle fenêtre PowerShell. Vérifiez les installations et laissez uv installer Python 3.12 si nécessaire.

~~~powershell
git --version
node --version
npm.cmd --version
uv --version
docker info --format '{{.ServerVersion}}'
uv python install 3.12
~~~

Utilisez `npm.cmd` dans PowerShell pour éviter le blocage de `npm.ps1` par la politique d’exécution de Windows. Les commandes du projet utilisent la version de Supabase CLI verrouillée dans le dépôt.

## 2. Premier lancement

### Terminal 1 · Supabase

Dans PowerShell, placez-vous dans le dossier où vous voulez ranger le projet. Si le dépôt est déjà sur votre ordinateur, ouvrez directement son dossier racine, celui qui contient ce README, `backend/` et `frontend/`. Sinon, récupérez-le avec ces commandes.

~~~powershell
git clone https://github.com/ziko247/AgenticTutor.git
cd AgenticTutor
~~~

Pour activer la connexion Google en local sur un nouveau poste, créez `supabase/.env.local` et ajoutez les deux variables ci-dessous avec les identifiants de votre client OAuth Google. Ce fichier est ignoré par Git. Configurez aussi le client Google avec `http://127.0.0.1:58421/auth/v1/callback` comme URI de redirection. Ne partagez pas le secret.

~~~text
GOOGLE_OAUTH_CLIENT_ID=votre-client-id
GOOGLE_OAUTH_CLIENT_SECRET=votre-secret
~~~

Le fournisseur Google est activé dans la configuration fournie. Pour travailler uniquement avec e-mail et mot de passe, réglez `enabled = false` dans la section `[auth.external.google]` de votre configuration locale avant le premier démarrage.

Depuis la racine, installez les outils du dépôt, démarrez Supabase et appliquez les migrations locales. Attendez la fin de chaque commande avant de passer à la suivante. Le premier démarrage télécharge les images Docker.

~~~powershell
npm.cmd ci
npm.cmd run db:start
npx.cmd --no-install supabase migration up --local
~~~

### Terminal 2 · FastAPI

Ouvrez un deuxième terminal PowerShell à la racine du dépôt. Les commandes installent les dépendances Python, configurent l’accès à la base et l’authentification, puis démarrent l’API.

~~~powershell
cd backend
uv sync --frozen --python 3.12
uv run python -m tools.setup_local
uv run python -m tools.configure_auth
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
~~~

`setup_local` et `configure_auth` préparent les fichiers locaux `backend/.env` et `frontend/.env.local`, dont la clé de récupération. Ces fichiers sont ignorés par Git. Si Windows bloque le Python de l’environnement virtuel, utilisez les commandes avec le Python de base du [guide backend](backend/README.md).

Laissez ce terminal ouvert. Ouvrez [la vérification de disponibilité](http://127.0.0.1:8000/api/v1/health/ready) dans le navigateur. Elle doit afficher `{"status":"ready"}`.

### Terminal 3 · Application web

Ouvrez un troisième terminal PowerShell à la racine du dépôt.

~~~powershell
cd frontend
npm.cmd ci
npm.cmd run dev
~~~

Laissez ce terminal ouvert. Allez sur [http://127.0.0.1:3000](http://127.0.0.1:3000) et créez un compte. Le premier accès ouvre le diagnostic. Les connexions suivantes ouvrent le tableau de bord, où vous pouvez reprendre un diagnostic en cours. En local, la confirmation d’adresse e-mail est désactivée. Pour tester la récupération du mot de passe, ouvrez le lien reçu dans [Mailpit](http://127.0.0.1:58424) avec le même navigateur.

## 3. Lancements suivants

Démarrez Docker Desktop. Ouvrez trois terminaux à la racine du dépôt et lancez les commandes dans cet ordre.

**Terminal 1**

~~~powershell
npm.cmd run db:start
~~~

**Terminal 2**

~~~powershell
cd backend
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
~~~

**Terminal 3**

~~~powershell
cd frontend
npm.cmd run dev
~~~

Laissez les terminaux 2 et 3 ouverts, puis ouvrez [l’application](http://127.0.0.1:3000). Les commandes d’installation servent au premier lancement et après une mise à jour des dépendances. Relancez `npm.cmd ci` dans le dossier dont le fichier `package-lock.json` a changé, ou `uv sync --frozen --python 3.12` dans `backend/` si les dépendances Python ont changé.

Si une mise à jour ajoute des migrations, relancez `npx.cmd --no-install supabase migration up --local` depuis la racine après le démarrage de Supabase, avant de lancer FastAPI. Si vous aviez déjà configuré Auth avant l’ajout de la clé de récupération, relancez une fois `uv run python -m tools.configure_auth` depuis `backend/`.

Pour arrêter le projet, faites `Ctrl+C` dans les terminaux 2 et 3, puis exécutez `npm.cmd run db:stop` dans le terminal 1. Les comptes et diagnostics restent dans les volumes Docker. `npm.cmd run db:reset` efface et reconstruit la base locale.

## 4. Avancement du projet

**Parcours disponible.** À son premier accès, l’étudiant choisit un langage dans le diagnostic et répond à six questions de contexte. En Python, le débutant complet peut commencer au niveau 1 sans note technique. Les autres profils passent cinq questions communes puis cinq adaptées. Le serveur attribue le niveau selon la note. Les neuf autres langages conservent leur questionnaire fixe et leur note sur 20. La pile locale `agentictutor-main` utilise le schéma 19 (`20261229000600_python_level_tests.sql`). Sur une base existante, lancer `npx.cmd --no-install supabase migration up --local` à la racine et redémarrer FastAPI et Next.js.

**Python niveau 2.** Un placement de 8 à 14/20 ou la réussite du niveau 1 donne accès à neuf leçons sur les conditions, les boucles et les collections. [Protocole de test](evaluation/phase-11.md).

**Python niveau 3.** Une note de 16 à 20/20 ouvre neuf leçons sur les fonctions, les objets et la robustesse des programmes. Chaque leçon propose 50 variantes d’entraînement et une épreuve de cinq questions. Les réponses envoyées et la note sont enregistrées sur le compte. [Tester le niveau 3](evaluation/phase-12.md).

**Changer de niveau.** Après toutes les leçons validées, ouvrir **Test de passage** dans le sommaire ou depuis le tableau de bord. Une note de 8/10 suffit. Trois soumissions sont possibles sur 24 heures par niveau. Une réussite au niveau 3 valide le parcours. Le profil distingue le niveau actuel du placement au diagnostic.

**Python niveau 1.** Chaque leçon dispose de 50 exercices et de deux séries réservées de cinq questions. Après au moins huit exercices et vérification des acquis, réussir 4/5 ouvre la suite. Les anciennes validations par code et QCM restent enregistrées mais exigent désormais une épreuve pour débloquer la leçon suivante. La validation de `print` obtenue en phase 9 reste acquise. [Répéter la démonstration](evaluation/parcours-niveau-1.md).

**Quelle étape essayer ensuite ?** Dans les six leçons du niveau 1, le serveur associe l’erreur observée à la notion concernée, tient compte des premiers essais et propose une suite. Les conseils sont facultatifs dans les leçons accessibles. Le serveur vérifie les prérequis dans l’ordre du cours. Le [rapport de phase 4](evaluation/phase-4.md) montre comment retrouver le motif d’une décision.

**Mes acquis en Python.** Le [bilan du tableau de bord](http://127.0.0.1:3000/dashboard#mastery) estime la maîtrise de six notions par suivi bayésien (BKT). Ouvrez une notion pour voir comment chaque réponse autonome modifie son estimation et retrouver les erreurs répétées sur plusieurs programmes. « Mes séances » regroupe les activités du compte et détaille les trois dernières séances. Une pause de 30 minutes sépare deux séances. Une suggestion tient compte des prérequis et des questions disponibles. La reprise de la leçon reste indépendante. Les paramètres sont expérimentaux. [Comprendre le calcul et comparer les prévisions](evaluation/phase-3.md).

**Tuteur local en français.** Ouvrez [les leçons Python](http://127.0.0.1:3000/dashboard/lessons). Le niveau 1 utilise six extraits relus et propose des lectures de code facultatives. Les niveaux 2 et 3 utilisent un extrait de démonstration par leçon, en attente de relecture. Après deux erreurs, demandez un indice pour obtenir un exemple. Le serveur cite la source et contrôle la question proposée par Ollama. Les épreuves de leçon et de niveau se passent sans tuteur.

Pour activer la génération, lancer Ollama sur ce poste au port 11434 et vérifier que `ollama list` contient `qwen3.5:4b`. Si besoin, télécharger le modèle avec `ollama pull qwen3.5:4b`. Sans Ollama, le panneau propose une aide issue du cours. Les autres commandes restent identiques. Voir [configuration du pilote](backend/README.md) et [comparaison des modèles](evaluation/phase-1.md).

**Pilote Leçons Python.** Depuis la barre supérieure ou le calendrier du tableau de bord, les étudiants Python de niveau 1 peuvent lire l’introduction puis les six leçons de « Premiers programmes » et « Texte et interaction ». Dans le deuxième chapitre, les étudiants assemblent des chaînes, lisent une saisie et la convertissent en entier. Deux simulations permettent de changer la saisie et d’observer le résultat. Le bouton « Vérifier mon code » permet de corriger sa réponse et de réessayer. Le serveur analyse la structure des instructions sans les exécuter. Le code libre et le QCM servent à réviser. Seule l’épreuve valide la leçon. Le tableau de bord affiche le nombre de leçons terminées par chapitre. « Continuer mon apprentissage » rouvre la dernière leçon inachevée avec le brouillon, le curseur et la réponse au QCM. Après les six leçons, « Revoir les chapitres » ouvre le sommaire. Le diagnostic détermine le style de l’explication. Pour choisir un autre style, ouvrez **Paramètres → Leçons Python** et désactivez « Suivre le diagnostic ». Réactivez cette option pour retrouver le choix du diagnostic. [Sources des deux chapitres](content/curricula/python/level-1/README.md)

Les cases cochées correspondent au parcours vérifié en local. Le détail des exigences et des critères de recette figure dans le [cahier des charges](CAHIER_DES_CHARGES_AGENTICTUTOR.md).

- [x] Poser le socle Next.js, FastAPI et Supabase PostgreSQL, avec migrations et tests d’isolation entre comptes.
- [x] Présenter le projet sur la page d’accueil et proposer des exemples de code interactifs prédéfinis (F02, partie livrée).
- [x] Créer un compte, se connecter, se déconnecter et récupérer son mot de passe en local. Protéger le tableau de bord et enregistrer le profil (F01, partie livrée).
- [x] Choisir un langage, répondre à 6 questions de profil et 10 questions techniques, reprendre le diagnostic et obtenir une note sur 20 calculée côté serveur (F02/F03, partie livrée).
- [x] Consulter la correction des questions techniques et verrouiller les réponses après l’envoi (F03/F10, diagnostic).
- [x] F02/F03, Python : après six réponses de contexte, « Jamais, je découvre » ouvre le niveau 1 sans note technique. Pour les nouvelles tentatives, les deux profils expérimentés ont cinq questions communes puis cinq adaptées. Modifier l’expérience conserve les réponses communes et retire les réponses devenues incompatibles.
- [x] F03, Python : pour une tentative adaptative notée, la base enregistre le niveau 1 de 0 à 6/20, le niveau 2 de 8 à 14/20 et le niveau 3 de 16 à 20/20. Le dashboard affiche la note et le niveau de départ.
- [x] F02/F03, compatibilité vérifiée sur la pile de recette locale : reprise d’une tentative Python à questionnaire fixe, lecture de son résultat, isolation entre deux comptes et parcours noté des neuf autres langages.
- [ ] Faire valider les questions par l’encadrant. Cartographier les cinq notions Python et leurs prérequis, puis calculer une première estimation de maîtrise par notion (F03, F04).
- [x] F02, F08–F10, Python niveau 1 : vérifier une réponse rédigée, obtenir une explication, réessayer et répondre à la question de compréhension.
- [x] F02, Python niveau 1 : changer le style des leçons dans les paramètres du compte et rétablir à tout moment celui du diagnostic.
- [x] Parcourir « Premiers programmes » du premier affichage au calcul avec des variables, dans les deux sens.
- [x] F08, F10 et F13 — passer à « Texte et interaction », essayer les deux simulations, corriger les trois exercices et reprendre chaque chapitre depuis le tableau de bord.
- [x] F13, Python niveau 1 — enregistrer les brouillons et les leçons terminées, afficher la progression du chapitre et reprendre depuis le tableau de bord.
- [x] Proposer 100 exercices d’entraînement sur une page dédiée accessible depuis le défi du jour, avec indice, réponse et trois styles de correction.
- [x] Suivre les exercices terminés, relever le défi du jour et consulter le calendrier des 365 derniers jours. Un exercice compte une fois par jour et par compte, à l’heure de Casablanca, dès que l’étudiant le marque comme terminé.
- [x] F08 à F10, F14 — préparer et vérifier hors ligne 50 exercices et 10 questions d’évaluation pour la première leçon Python. [Contrôles et fiche de relecture](evaluation/phase-6.md).
- [x] F08 à F10, F13 — intégrer les trois essais, les deux indices, la correction différée et le délai QCM de quinze minutes au pilote « Afficher un message ».
- [x] F04, F07, F08 et F13 — adapter l’entraînement « Afficher un message » aux premiers essais, expliquer chaque choix et recommander la validation à partir de huit exercices distincts. [Comparer deux parcours](evaluation/phase-8.md).
- [x] F07, F08, F10, F11 et F13 — contrôler la progression côté serveur, noter cinq questions, reprendre après un échec et distinguer réussite et maîtrise. [Phase 9](evaluation/phase-9.md).
- [x] F04, F07 à F11 et F13 — appliquer les mêmes critères de validation aux six leçons, contrôler les réponses et isoler les essais par leçon. [Phase 10](evaluation/phase-10.md).
- [x] F02 à F04, F07 à F11 et F13 — ouvrir le niveau 3 après placement, adapter l’entraînement et vérifier les neuf leçons en base et dans le navigateur. [Phase 12](evaluation/phase-12.md).
- [x] F02 à F04, F07 à F11 et F13 — neuf leçons Python intermédiaires, 450 variantes d’entraînement et deux séries par leçon. [Phase 11](evaluation/phase-11.md).
- [x] F03, F10 et F13 — tests de passage 1 → 2 et 2 → 3, épreuve finale et quota par compte. [Phase 13](evaluation/phase-13.md).
- [x] F05 à F07, F09 et F15 — tester le tuteur local aux trois niveaux, avec relance facultative, sources et repli. [Phase 14](evaluation/phase-14.md).
- [ ] Faire relire les [18 extraits du pilote](evaluation/plan-ollama.md) avant diffusion et évaluer les aides auprès d’étudiants.
- [ ] Faire relire le corpus avant publication et mesurer les résultats avec des étudiants.
- [ ] Préparer les niveaux Python 2 et 3 et les deux tests de passage.
- [x] F05, F06, F09 et F15 — tester le tuteur local sur la conversion en entier, afficher les extraits du cours et changer d’exemple après deux essais distincts présentant la même erreur.
- [x] F05 à F07, F09 et F15 — étendre le tuteur aux six leçons Python, proposer une étape plus simple puis un nouveau cas, conserver les réponses évaluées et vérifier la reprise.
- [x] F04, F07, F11 et F13 — afficher les estimations et les observations des six leçons Python, proposer une activité avec ses prérequis et comparer deux modèles sur des parcours synthétiques.
- [x] F04 à F07 et F15 — relier les décisions des six leçons Python au correcteur, à la maîtrise et aux activités, expliquer la suite et enregistrer la décision avec son événement.
- [ ] Calibrer les paramètres du suivi et mesurer l’effet pédagogique avec des étudiants.
- [x] F11 à F13 et F15 — reconstituer les séances des six leçons, montrer les observations et les difficultés récurrentes, comparer les prévisions et mesurer les réponses du tuteur sur un lot synthétique.
- [ ] Étendre les mesures à l’introduction, vérifier les quotas en charge et mesurer le coût complet par séance (F15, NF11).
- [ ] Ajouter les permissions de gestion, le signalement et les demandes d’accès ou de suppression des données. Vérifier la confirmation d’e-mail, les quotas, la résistance aux consignes malveillantes et la restauration avant déploiement (F01, F16, F17).
- [ ] Après le MVP, étudier les variantes d’exercices, la révision espacée, l’espace enseignant, l’exécution isolée de code, d’autres domaines et le vocal (F18 à F20 et extensions).

Le diagnostic couvre Python, C, C++, C#, Java, HTML, CSS, JavaScript, Go et Rust. Les nouveaux diagnostics sont enregistrés sur le compte dans Supabase. Les anciens brouillons restent dans leur navigateur d’origine.

## 5. Sources du curriculum

Le domaine pilote est Python. Pour les dix parcours, la structure cible est **cours → chapitres → leçons → exemples → exercices → évaluations**. Interactive Tutorials fournit des candidats pour les leçons de programmation, Exercism pour les exercices et les tests, et MDN pour les objectifs, les leçons et les défis HTML, CSS et JavaScript côté navigateur. Le livre officiel complète la couverture limitée de Rust. En C, la progression devra être construite à partir des exercices de pratique. [Tutoriels sources](https://github.com/ronreiter/interactive-tutorials/tree/master/tutorials) · [Pistes Exercism](https://exercism.org/tracks) · [Parcours MDN](https://developer.mozilla.org/en-US/docs/Learn_web_development) · [Livre Rust](https://github.com/rust-lang/book)

Les 100 exercices actuels forment la banque de démonstration du projet. Les sources externes ont été examinées pour le futur curriculum. Avant publication, chaque élément sélectionné doit être relié à une notion, versionné, attribué selon sa licence et relu. Le tuteur prévu s’appuiera sur ce corpus pour expliquer, donner des indices et adapter la suite. Le premier livrable proposé est une fiche de leçon Python à discuter avant tout import. [Fiche de conception locale](docs/conception/sources-du-curriculum.md) · [Règles des contenus](content/README.md)

## Adresses locales

| Adresse | Utilisation |
|---|---|
| http://127.0.0.1:3000 | Application |
| http://127.0.0.1:3000/onboarding | Diagnostic, après connexion |
| http://127.0.0.1:8000/docs | Documentation de l’API |
| http://127.0.0.1:58423 | Supabase Studio |
| http://127.0.0.1:58424 | Mailpit |

## Organisation du dépôt

- `frontend/` contient l’interface Next.js et les tests navigateur. Le défilement Lenis respecte la préférence de réduction des animations. [Guide frontend](frontend/README.md)
- `backend/` contient l’API FastAPI, la configuration locale et les tests Python. [Guide backend](backend/README.md)
- `supabase/` contient la configuration de la base, les migrations et les questionnaires de départ.
- `content/`, `evaluation/` et `data/` regroupent les contenus, l’évaluation et les règles de gestion des données.
- `docs/` contient le [guide d’authentification](docs/guides/milestone-2-auth.md), l’[architecture](docs/architecture/README.md) et les [décisions techniques](docs/decisions/README.md). Pour reprendre le projet dans un autre IDE, ouvrez la racine et faites lire [AGENTS.md](AGENTS.md) à l’agent.

Mainteneur : [ziko247](https://github.com/ziko247). Licence à définir avant réutilisation ou distribution.
