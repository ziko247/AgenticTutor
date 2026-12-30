# Évaluation pédagogique et qualité de l'IA

Le [bilan de la phase 1](phase-1.md) décrit les essais de développement. Les lots finaux restent à constituer.

### Phase 14 · Tuteur local aux trois niveaux

Le [bilan du tuteur](phase-14.md) décrit la sélection du passage, la protection des épreuves et la comparaison à chaud des modèles 4B et 9B. Les [18 nouveaux extraits du pilote](plan-ollama.md) restent à relire avant diffusion.

### Phase 13 · Tests de passage

Le [bilan](phase-13.md) explique la promotion et le quota.

### Phase 11 · Python niveau 2

Le [protocole](phase-11.md) couvre les conditions, les boucles, les collections et le parcours d’un compte placé à 10/20.

### Phase 12 · Python niveau 3

Le [protocole de phase 12](phase-12.md) présente les neuf leçons, les deux banques, les règles de validation et le parcours de test dans Edge.

### Phase 10 · Entraînement et validation des six leçons

Le [bilan de phase 10](phase-10.md) explique la correction des programmes, la sélection et l’isolement des résultats. La [fiche de répétition](parcours-niveau-1.md) permet de préparer un compte de démonstration jusqu’à la fin du niveau.

### Phase 9 · Validation et progression stricte

Le [protocole de phase 9](phase-9.md) reproduit une réussite parfaite, un échec à 3/5 et une seconde série réussie à 4/5. Il distingue la réussite observée, la maîtrise estimée et la note de l’épreuve.

### Phase 8 · Sélection adaptative

Le [protocole de phase 8](phase-8.md) compare deux élèves fictifs face aux mêmes questions. Il explique ce qui change après un indice, une erreur répétée ou une réussite autonome et quand le tuteur recommande la validation.

### Phase 7 · Entraînement guidé et délai du QCM

Le [protocole de phase 7](phase-7.md) reproduit les trois essais, la reprise des indices et le délai serveur de quinze minutes. Le pilote utilise les 50 exercices. Les dix questions réservées ne sont pas servies.

### Phase 6 · Banque pilote Python

La [fiche de relecture et les contrôles](phase-6.md) portent sur 50 exercices et deux séries de cinq questions réservées à la validation de la première leçon. Les lots étaient hors ligne à cette étape.

### Phase 5 · Séances et évaluation

Le [protocole et les résultats](phase-5.md) couvrent le regroupement des événements, la comparaison des prévisions, deux parcours rejoués et un audit du tuteur sur huit questions synthétiques.

### Phase 4 · Orchestration pédagogique

Le [rapport de phase 4](phase-4.md) suit une décision depuis l’erreur de code jusqu’à la suggestion affichée et à sa trace en base. Le [guide de soutenance](../GUIDE_DU_CODE.md) relie les concepts aux définitions. Après chaque phase, lancer `python evaluation/runners/check_code_guide.py` à la racine pour contrôler les liens et les numéros de ligne.

### Phase 3 · Suivi des connaissances

Le [protocole de phase 3](phase-3.md) décrit les premières réponses retenues, les paramètres BKT et la comparaison avec le taux de réussite. Lancer `python ../evaluation/runners/compare_mastery.py` depuis `backend/` avec le `PYTHONPATH` du projet. Le script utilise uniquement des parcours synthétiques.

### Phase 2 · Adaptation en séance

Le [rapport de phase 2](phase-2.md) reprend le cas des guillemets et les critères de passage à une question de transfert.

Dans `backend/`, utiliser l’environnement du projet et la pile Supabase locale de test. Lancer `python -m pytest tests/unit/test_adaptation.py tests/integration/test_lesson_events.py --run-integration -q`. Depuis `frontend/`, lancer `npm.cmd run test:e2e -- tests/flows.spec.ts -g "Python tutor"` avec les services démarrés et `CHROME_PATH` défini si nécessaire.

[La requête de mesure](runners/lesson_outcomes.sql) compte, par leçon, les essais distincts après une erreur identifiable, avec ou sans intervention entre les deux vérifications. Elle distingue ensuite les prédictions simples et les nouveaux cas, ainsi que les aides enregistrées. Les soumissions identiques consécutives sont regroupées. La durée d’une réponse commence à la première modification du code ou à l’affichage de la prédiction. Elle inclut les pauses et plafonne à une heure.

Le [test des compteurs](../backend/tests/integration/test_lesson_events.py) crée un exemple synthétique sous RLS. Une erreur, une aide, une répétition identique, une correction et une prédiction juste produisent une seule reprise assistée et une réussite sur un nouveau cas sans aide enregistrée. Ces compteurs décrivent le parcours. Ils ne permettent pas d’attribuer une progression au tuteur.

### Reproduire les essais locaux de phase 1

Utiliser la pile Supabase locale active et Ollama avec `qwen3.5:4b`, `qwen3.5:9b` et `qwen3-embedding:0.6b` installés. Fermer les autres usages de ces modèles pendant les mesures. Le script les décharge entre les séries. Depuis `backend/`, avec l’environnement Python du projet et `PYTHONPATH` incluant le répertoire courant, lancer les commandes suivantes.

~~~powershell
$env:PYTHONPATH = (Get-Location).Path
uv run python ../evaluation/runners/compare_tutor.py
uv run python ../evaluation/runners/compare_tutor.py --guided
~~~

Sur le poste où le Python du venv est bloqué, conserver le `PYTHONPATH` et le Python de base du guide backend. La première commande de comparaison utilise la réponse libre V1, la seconde la question guidée V3. La consigne intermédiaire V2 est archivée dans `backend/app/prompts/`. Le script imprime les classements puis écrit les appels synthétiques, la grille mélangée et sa clé dans `results/pilot-…/`. Le délai maximal de mesure est plus long que le délai d’attente du tuteur. Ne pas utiliser de texte d’étudiant pour ces mesures.

| Dossier | Contenu prévu |
|---|---|
| `datasets/questions/` | Questions documentaires, références et cas hors corpus |
| `datasets/corrections/` | Réponses annotées et grilles de référence |
| `datasets/adaptation/` | Profils/scénarios et actions pédagogiques attendues |
| `datasets/security/` | Cas synthétiques d'injection et de résistance aux entrées malveillantes |
| `runners/` | Futurs outils d'exécution et de calcul des métriques |
| `results/` | Résultats générés locaux, ignorés par Git sauf le marqueur de dossier |

Les objectifs de volume et seuils proposés se trouvent dans les sections 15–16 du cahier des charges. Les jeux finaux doivent rester distincts des exemples utilisés pour ajuster les prompts et les règles. Ne pas exposer ces jeux finaux au tuteur en production.

Chaque expérience devra conserver la configuration, les versions des données/prompts/modèles/règles, la date, les effectifs et la méthode de calcul. Les résultats sélectionnés, anonymisés et relus pour le rapport iront dans `docs/report/`.

Les tests techniques de l'application vont dans les dossiers de tests des composants ; ce dossier mesure surtout la qualité des explications, corrections, décisions et comparaisons au parcours fixe.
