# Phase 2 · Adapter l’aide pendant une leçon

**Bilan rétrospectif du 22 décembre 2026 · Python niveau 1 · F05 à F07, F09, F10 et F15**

Un étudiant saisit `print(Bonjour)`. Le correcteur repère l’absence de guillemets. L’étudiant change uniquement les espaces et vérifie à nouveau. Faut-il proposer une explication plus longue ? Le programme a gardé exactement la même structure. Le tuteur attend un essai différent pour conclure que la difficulté se répète.

Cette phase a étendu le [pilote de conversion](phase-1.md) aux six leçons. Les liens ci-dessous désignent le code actuel. La [phase 3](phase-3.md) a ensuite ajouté le suivi de maîtrise et la [phase 4](phase-4.md) a réuni les décisions dans un orchestrateur.

## Démonstration sur « Afficher un message »

Sur un compte de test Python niveau 1 sans historique pour cette leçon, ouvrez [l’exercice](http://127.0.0.1:3000/dashboard/lessons?lesson=print#exercise). Vérifiez chaque programme avant de demander de l’aide.

| Action | Réaction attendue | Pourquoi |
| --- | --- | --- |
| Saisir `print(Bonjour)` et demander un indice | Une piste sur le texte et les guillemets | Le correcteur reconnaît un nom là où il attend une chaîne. |
| Vérifier `print( Bonjour ) # essai` | Pas de passage automatique à l’exemple | Les espaces et le commentaire ne changent pas l’arbre syntaxique. |
| Vérifier `print(BonJour)` et redemander un indice | Un autre exemple | Le nom a changé. La même difficulté apparaît sur deux programmes distincts. |
| Répondre `Lune` à la question courte | Retour au programme initial | Cette étape isole la lecture d’une chaîne. |
| Vérifier `print("Bonjour")` | Un nouveau cas sur `Bus 8` | L’étudiant vient de réussir après une aide. Le nouveau texte permet de tester le transfert. |
| Répondre `Bus` puis `Midi !` au second cas | Un autre essai, puis une réussite | Le serveur corrige chaque question une fois. Recharger conserve l’état. |

L’exercice et le QCM suffisent pour terminer la leçon. Les prédictions restent facultatives.

## Du programme à la question suivante

1. [Le correcteur](../backend/app/pedagogy/python_lessons.py) analyse l’arbre syntaxique Python sans exécuter le code. Pour reconnaître les renvois, `code_fingerprint` calcule une empreinte de la structure. Pour une syntaxe illisible, il utilise le texte nettoyé aux extrémités.
2. [Le journal](../backend/app/repositories/tutor.py) fournit les 64 derniers événements de vérification, d’aide, de QCM ou d’ouverture du corrigé de la leçon, ainsi que les prédictions déjà traitées. Une saisie en cours ne compte pas comme tentative.
3. [Les règles](../backend/app/pedagogy/adaptation.py) regroupent les erreurs consécutives de même motif et distinguent les programmes. Après trois essais distincts ou après l’exemple et deux essais, elles peuvent isoler la notion dans une question courte.
4. [Le tuteur](../backend/app/pedagogy/lesson_tutor.py) utilise les [passages relus](../content/curricula/python/level-1/tutor-sources.json). Une question hors corpus appelle une précision. L’introduction accepte des questions générales sans alimenter le journal d’une leçon.
5. [La banque](../content/curricula/python/level-1/practice.json) fournit une question simple et deux cas de transfert par notion, soit 18 questions préparées. Le serveur vérifie l’identifiant attendu puis compare le texte de sortie après retrait des espaces extérieurs.

## Comment mesurer une reprise ?

[La requête SQL](runners/lesson_outcomes.sql) distingue les nouvelles tentatives avec ou sans aide et les prédictions simples ou de transfert. Le [test du compteur](../backend/tests/integration/test_lesson_events.py) simule une erreur, une aide, un renvoi identique, une correction puis une prédiction autonome juste. Il obtient une reprise assistée réussie sur une et un transfert sans aide enregistrée réussi sur un.

Ces deux observations viennent d’un scénario construit. Une aide envoyée a pu rester illisible ou être ignorée. Les durées incluent les pauses et plafonnent à une heure. Une comparaison entre étudiants demanderait des tâches de difficulté comparable et une mesure indépendante de l’apprentissage.

## Reproduire la vérification

Après le [démarrage local](../README.md), exécutez depuis `backend/` avec [l’environnement Python du projet](../backend/README.md) et la base locale de test, puis depuis `frontend/` avec Edge ou Chrome configuré.

~~~powershell
python -m pytest tests/unit/test_adaptation.py tests/integration/test_lesson_events.py --run-integration -q
cd ../frontend
npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python tutor"
~~~

Les tests d’adaptation, les compteurs et les deux parcours navigateur du tuteur ont été rejoués avec la phase 4. Les résultats groupés figurent dans [son rapport](phase-4.md). Le [guide du code](../GUIDE_DU_CODE.md) indique les fonctions et leurs lignes.

**Pour la soutenance.** « Je distingue une modification de présentation d’un nouvel essai. Si la même erreur persiste, je change la forme de l’aide. Après la correction, je propose un autre programme pour voir si l’étudiant sait réutiliser l’idée. »
