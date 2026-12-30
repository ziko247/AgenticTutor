# Frontend AgenticTutor

**Phase 14.** Le panneau Tuteur des niveaux 2 et 3 attend le chargement de la position d’entraînement. La réponse indique si la question vient du cours ou du modèle. Le lien de source ouvre l’explication correspondante. Pour les deux scénarios Edge, lancer `npm.cmd run test:e2e -- tests/flows.spec.ts -g "Ollama tutor level"` avec les services locaux démarrés. Voir [le bilan](../evaluation/phase-14.md).

**Phases 11 à 13.** Appliquer le schéma 19 avec `npx.cmd --no-install supabase migration up --local` à la racine, puis redémarrer les services. Le niveau actuel ouvre le parcours Python correspondant. Le profil distingue le placement du diagnostic et les promotions. Le [test du niveau 3](../evaluation/phase-12.md) couvre les neuf leçons. Le serveur redirige vers la première leçon inachevée si une leçon est verrouillée. Après huit exercices et vérification de la maîtrise, **Commencer l’épreuve** ouvre cinq questions. Les [scénarios de recette](../evaluation/phase-10.md) couvrent la reprise et le seuil de 4/5.

**Phase 8.** Le panneau indique combien d’exercices et de formats l’étudiant a terminés. Il explique pourquoi la difficulté change et propose de relire le cours si une erreur se répète. Relancer FastAPI avant de tester la nouvelle interface. Les deux scénarios se lancent avec `npm.cmd run test:e2e -- tests/flows.spec.ts -g "print training|adaptive training"`. Voir [la comparaison des parcours](../evaluation/phase-8.md).

**Phase 7.** Après migration au schéma 14, ouvrir `/dashboard/lessons?lesson=print`. Le [panneau guidé](src/features/lessons/training-panel.tsx) utilise le relais `POST /dashboard/lessons/training` et les données du compte actif. Pour tester avec les services lancés, exécuter `npm.cmd run test:e2e -- tests/flows.spec.ts -g "print training"` depuis frontend. Voir [le protocole](../evaluation/phase-7.md).

Le frontend utilise Next.js App Router, TypeScript et Tailwind CSS. Les dépendances exactes sont verrouillées dans `package-lock.json`. Les polices Rethink Sans et Hanken Grotesk sont distribuées localement par les paquets Fontsource.

## Lancer

Installer Node.js 20.9 au minimum, puis lancer les commandes depuis la racine du dépôt :

```bash
cd frontend
npm ci
npm run dev
```

Ouvrir http://127.0.0.1:3000.

Sous Windows PowerShell, si l’exécution de npm.ps1 est bloquée, utiliser ces commandes depuis frontend/ :

```powershell
npm.cmd ci
npm.cmd run dev
```

Pour les lancements suivants, npm.cmd run dev suffit ; relancer npm.cmd ci lorsque les dépendances changent.

## Routes

| Route | Fonction |
|---|---|
| `/` | Landing enrichie : cinq notions, exemple Python interactif prédéfini, boucle expliquée, profils et FAQ |
| `/sign-in` | Connexion Supabase Auth |
| `/sign-up` | Inscription Supabase Auth ; session valide → diagnostic |
| `/dashboard` | Statistiques, défi du jour, calendrier et accès aux leçons Python |
| `/dashboard/exercises` | Exercices accessibles depuis le défi du jour |
| `/dashboard/lessons` | Parcours Python des niveaux 1 à 3, sous le même accès protégé que le tableau de bord |
| `/dashboard/lessons/level-test` | [Passage au niveau suivant ou épreuve finale](../evaluation/phase-13.md), avec reprise |
| `/dashboard/profile` | Informations du compte et dernier score |
| `/dashboard/settings` | Mode sombre ou clair dans le navigateur et style des leçons sur le compte Python aux trois niveaux |
| `/onboarding` | Choix du langage, questions, revue avant envoi et correction en lecture seule |

Les formulaires valident les champs et affichent les erreurs ainsi qu'un état de vérification. Un bouton permet de voir le mot de passe. Ils utilisent les Server Actions Next.js et Supabase Auth. Au premier accès authentifié, `/onboarding` ouvre le choix du langage et initialise le profil. Un utilisateur qui possède déjà un profil arrive sur `/dashboard`, où il peut reprendre son diagnostic. Le dashboard vérifie l’identité côté serveur et charge uniquement le profil du compte connecté. Aucun mot de passe n'est sauvegardé. La récupération passe par `/forgot-password` et `/reset-password`.

Le diagnostic commence par un choix parmi 10 langages et technologies, suivi de 6 questions de profil et 10 questions techniques. Chaque bonne réponse vaut 2 points : note finale sur 20. Le résultat donne un repère, sans certifier le niveau de l'étudiant. Les banques doivent être validées pédagogiquement.

## Persistance du diagnostic

Le diagnostic nécessite une connexion. FastAPI enregistre les réponses, la progression et le résultat dans Supabase, associés au compte ; le score est calculé côté serveur. Les anciens brouillons locaux restent intacts mais ne sont pas importés automatiquement. Si l'enregistrement échoue, un message invite à réessayer.

Après l’envoi, chaque question technique passée indique si la réponse est correcte et affiche la réponse attendue en cas d’erreur. Toute modification de la tentative soumise est refusée par l’API. Recommencer ouvre une tentative vierge et conserve le résultat précédent.

## Leçons Python

Après un diagnostic Python terminé au niveau 1, l’introduction ouvre le chapitre « Premiers programmes ». Le [sommaire](src/features/lessons/curriculum.ts) réunit les deux chapitres. Les liens utilisent `/dashboard/lessons?lesson=` avec `print`, `assignment`, `arithmetic`, puis `strings`, `input` et `conversion` pour « Texte et interaction ». Les deux dernières leçons proposent des saisies simulées dans l’exemple guidé. Par défaut, `attempt.answers.difficulty` détermine l’explication (0 pour Pas à pas, 1 pour Standard, 2 pour En bref). Si la réponse manque, la page affiche Standard.

Dans **Paramètres → Leçons Python**, désactiver « Suivre le diagnostic » conserve le style actuel et permet d’en choisir un autre. Chaque changement est enregistré sur le compte via FastAPI. Réactiver le suivi efface le choix manuel. Le sélecteur reste dans les paramètres. Les corrections de la page Exercices gardent leurs propres réglages.

« Vérifier mon code » envoie au serveur jusqu’à 500 caractères. Le correcteur vérifie la forme demandée par chaque exercice sans exécuter le code. Après une modification, le message précédent disparaît. La question de compréhension donne un retour indépendant. La page sauvegarde le brouillon après 400 ms de pause et dès la vérification ou le choix d’une réponse. Le serveur confirme la fin de la leçon quand le code vérifié et la réponse au QCM sont justes. La progression reste acquise si l’étudiant retravaille son code.

Au niveau 1, « Continuer mon apprentissage » rouvre la dernière leçon inachevée à la section enregistrée avec la saisie, le curseur et la réponse au QCM. Si toutes les leçons visitées sont terminées, le bouton ouvre la première leçon restante. Chaque chapitre affiche sa progression sur trois leçons. Une fois les six leçons terminées, « Revoir les chapitres » ouvre le sommaire. Dans les six leçons, le panneau Tuteur permet de demander un indice, un exemple ou une reformulation et de consulter les sources. Le bouton « Demander de l’aide » y mène aussi sur mobile. La route Next.js `/dashboard/lessons/tutor` vérifie le compte puis relaie la demande à FastAPI. Sur l’introduction, seule la question libre est disponible. [PracticePanel](src/features/lessons/practice-panel.tsx) affiche les lectures de code facultatives sous le code. La route `/dashboard/lessons/practice` relaie la réponse au serveur. Pour tester avec Ollama, définir `$env:TEST_OLLAMA='1'` avant de lancer `npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python tutor"`. Avec la pile locale, tester depuis `frontend/` avec `npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python lesson|Python beginner keeps"`.

Le texte de l’introduction est dans [le JSON du niveau 1](../content/curricula/python/level-1/introduction.json). La [fiche InseeFrLab](../content/sources/inseefrlab/README.md) indique le fichier d’origine, la révision et la licence du support.

## Bilan par notion

Sur `/dashboard#mastery`, [MasteryOverview](src/features/lessons/mastery.tsx) affiche les estimations renvoyées par FastAPI et conserve un accès séparé à la reprise. Une leçon met à jour son estimation après une réponse évaluée. Les ancres de navigation entre leçons sont gérées par Next.js pour éviter un défilement vers la leçon précédente. Lancer `npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python mastery"` avec les services locaux démarrés.

## Organisation

- `src/app/` : routes, metadata, layout et page introuvable.
- `src/components/brand.tsx` : marque et navigation partagées.
- `src/features/auth/auth-form.tsx` : formulaires connectés à Supabase Auth.
- `src/features/diagnostic/` : questions, stockage et parcours.
- `src/features/tutor/lesson-preview.tsx` : exemple prédéfini de la landing.
- `src/styles/tokens.css` : couleurs, polices et échelle de design.
- `src/styles/globals.css` : styles communs, responsive, focus et mouvement réduit.
- `tests/flows.spec.ts` : tests navigateur des parcours réels.

## Dernier état vérifié

La landing a été enrichie avec des surfaces colorées et du contenu Python concret. Les sept tests Playwright ont été relancés après ce changement ; des captures desktop et mobile ont été inspectées. Lint et build de production ont également été vérifiés pendant cette tranche. Relancer les commandes ci-dessous pour vérifier l’état courant.

## Vérifier

```bash
npm run lint
npm run typecheck
npm run build
npm run test:e2e
```

Les tests E2E utilisent par défaut le serveur sur le port 3000. Sur une pile de recette séparée, définir `PLAYWRIGHT_BASE_URL` (application), `PLAYWRIGHT_MAILPIT_URL` (boîte de réception locale) et `SUPABASE_URL` (API Supabase) dans le terminal qui lance Playwright. La récupération de mot de passe utilise la boîte de réception de cette pile. Pour utiliser Edge sous Windows :

```powershell
$env:CHROME_PATH = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
npm.cmd run test:e2e
```

Pour lancer la version optimisée : `npm run build`, puis `npm start`. Ne pas utiliser un serveur dev et un build simultanément dans le même dossier lors d'un déploiement.

## Suggestion dans la leçon (F06 et F07)

Dans les six leçons, [PythonLesson](src/features/lessons/python-lesson.tsx) affiche la proposition de FastAPI sous le résultat du code. L’étudiant peut masquer le lien ou poursuivre librement. Une prédiction se présente directement dans [PracticePanel](src/features/lessons/practice-panel.tsx). Les règles restent côté serveur. Voir [la démonstration de phase 4](../evaluation/phase-4.md). Après passage au schéma 14 et démarrage des services, lancer `npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python orchestration"`.

## À développer

Le bilan et la recommandation restent à étendre au-delà des six leçons Python. Les banques du diagnostic doivent être validées pédagogiquement. La confirmation obligatoire d’e-mail et le SMTP hébergé restent à valider avant déploiement.

La landing présente la vision du produit. Les exemples de code sont prédéfinis et ne sont pas exécutés. Lenis respecte la préférence de réduction des animations.
