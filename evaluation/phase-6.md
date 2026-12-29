# Phase 6 · Préparer les exercices de la leçon « Afficher un message »

**29 décembre 2026 · Python débutant · F08, F09, F10, F14, F15**

Le pilote actuel utilise un exercice de code, un QCM et quelques lectures de code facultatives. Avec un seul exercice, difficile de distinguer un élève qui a retenu la correction d’un élève qui sait réutiliser la notion. Cette phase prépare plusieurs occasions de vérifier le même objectif, avec une réponse différente à chaque fois.

**Livraison hors ligne.** Les deux lots sont en attente de relecture (`pending`). Aucun changement dans le compte, l’interface ou la base. Les contrôles portent sur les contenus. Le parcours élève utilise encore les règles de la phase 5.

## Fiche à relire en premier

**Objectif.** Dès la première leçon, écrire un appel à `print` qui reproduit un message à l’identique. Aucun prérequis de programmation. La leçon explique qu’une chaîne est délimitée par deux apostrophes ou deux guillemets doubles. Exemple guidé dans le cours actuel, `print("Bonsoir")` affiche `Bonsoir`.

**Exercice [print-035](../content/exercises/python/level-1/print.json#L653).** Le programme suivant doit afficher `C'est prêt.` sur une ligne.

```python
print('C'est prêt.')
```

L’apostrophe du mot ferme la chaîne trop tôt. Au premier échec, demander de repérer les trois apostrophes. Au deuxième, suggérer de choisir une autre paire de signes pour encadrer la phrase. Après le troisième, expliquer pourquoi `print("C'est prêt.")` convient. Pour vérifier le transfert, [print-044](../content/exercises/python/level-1/print.json#L799) inverse la difficulté. Cette fois, des guillemets doubles doivent rester visibles à l’écran.

**Critère de réussite.** La ligne produite contient exactement les caractères demandés. Les espaces et la casse comptent. Lors de la revue, vérifier en particulier si l’exemple guidé prépare suffisamment aux signes intérieurs. Pour les QCM qui distinguent un ou deux espaces, vérifier la lisibilité en police à chasse fixe. Le futur rendu devra conserver les espaces successifs, y compris dans les options.

## Composition des lots

| Format | Facile | Intermédiaire | Difficile | Total |
| --- | ---: | ---: | ---: | ---: |
| QCM à quatre choix | 4 | 4 | 2 | 10 |
| Lecture de code | 4 | 4 | 2 | 10 |
| Compléter le code | 3 | 3 | 2 | 8 |
| Corriger une erreur | 3 | 3 | 2 | 8 |
| Écrire une instruction | 3 | 4 | 3 | 10 |
| Mise en situation | 1 | 2 | 1 | 4 |
| **Entraînement** | **18** | **20** | **12** | **50** |

- [Banque d’entraînement v1](../content/exercises/python/level-1/print.json). Chaque exercice propose deux indices distincts et renvoie à une autre tâche de même objectif et de même difficulté. Une variante peut changer de format. Le futur sélecteur devra vérifier qu’elle est encore inédite.
- [Évaluation de la leçon v1](datasets/lesson-assessments/python/level-1/print.json). Les cinq premières questions constituent la série A, les cinq suivantes la série B. Chaque paire vérifie le même objectif au même niveau dans le même format. Chaque série comprend une production de code. Les deux séries sont sans aide et sans lien de variante. Elles servent à la validation de la leçon. Pour mesurer scientifiquement les acquis, il faudra un autre jeu tenu à l’écart du développement.
- Les exercices sont des propositions originales en français préparées avec assistance IA pour AgenticTutor. La [leçon de référence v2](../content/curricula/python/level-1/premiers-programmes.json) reprend le TP référencé dans la [fiche de provenance](../content/sources/inseefrlab/README.md). Aucun exercice tiers importé. La licence de publication des nouveaux lots reste à préciser. La validation antérieure de l’extrait du tuteur ne couvre pas les exercices.

Les réponses restent dans les fichiers de travail. Ne pas importer ces fichiers dans le frontend, les ajouter à l’index du tuteur ou envoyer les corrigés dans les réponses de l’API. Les personnes ayant accès au dépôt peuvent lire les solutions. Il faudra renouveler les deux séries avant une évaluation dont les participants connaissent les réponses.

## Contrat de contenu

Le [modèle Python](../backend/app/pedagogy/exercise_bank.py) interdit les champs inconnus. La langue, le niveau, les prérequis, l’origine, la version et la revue sont communs à tout le lot. Pour retrouver une correction, conserver l’identifiant de la tâche et la version du lot. Prochaine révision publiée dans un nouveau lot versionné, sans écraser les versions référencées par des essais.

| Champs | Interprétation |
| --- | --- |
| `id`, `format`, `difficulty`, `focus`, `seconds` | Identifiant stable, activité, difficulté, difficulté pédagogique ciblée et durée indicative. Les durées sont proposées, sans chronométrage d’étudiants. |
| `prompt`, `starter`, `options` | Consigne, fragment de départ éventuel et quatre propositions pour un QCM. |
| `hints`, `equivalent` | Deux aides successives et une variante en entraînement uniquement. |
| `answer` | Indice de 0 à 3 pour un QCM, texte pour une lecture, fragment pour un trou, instruction complète dans les autres cas. |
| `output`, `explanation` | Ligne attendue sans son saut final et justification du corrigé. |

Les [six familles d’erreurs](../backend/tools/review_print.py#L31) couvrent l’appel, les délimiteurs, la copie exacte, les espaces, le texte confondu avec du code et les guillemets intérieurs. Le champ `focus` indique ce qu’on souhaite vérifier. Seule la réponse effective permettra d’attribuer une erreur à l’étudiant.

Le contrôle inspecte l’arbre syntaxique d’un appel isolé à `print` avec une chaîne constante. Il accepte les deux styles de guillemets. Pour une complétion, il insère le fragment dans le trou unique. Pour un QCM, il exige une seule bonne proposition dans cette grille. Aucun appel à Python fourni par l’étudiant n’est exécuté. Cette grille de relecture ne remplace pas le correcteur de l’application.

## Règles validées pour les phases suivantes

Ces règles décrivent le comportement à implémenter. Les boutons actuels ne les appliquent pas encore.

| Situation en entraînement | Réaction prévue |
| --- | --- |
| Premier échec évaluable | Conserver le travail. Indice 1, deux essais restants, même exercice. |
| Deuxième échec | Indice 2, dernier essai sur la même question. Aucun choix correct mis en évidence. |
| Troisième échec de code ou de lecture | Clore la tâche, expliquer la solution et demander une autre tâche de même objectif. |
| Troisième échec au QCM | Clore le QCM, expliquer la correction, bloquer la reprise de cette épreuve 15 minutes côté serveur. Autoriser la révision et les autres entraînements de la leçon. À échéance, proposer une question équivalente inédite. |
| Réussite | Conserver le nombre d’essais et les aides. Une réussite guidée appelle une vérification autonome sur un cas inédit. |
| Brouillon, requête rejouée, incident technique, réponse hors grille | Aucun essai supplémentaire. Demander une précision si la réponse est hors grille. |

**Progression stricte.** La sélection visera au moins huit tâches distinctes dans trois formats, puis une épreuve de cinq questions inédites sans assistance. Une tâche soumise trois fois compte pour une seule. Les critères convenus incluent une maîtrise estimée d’au moins 80 %, quatre réponses justes sur cinq, une production de code autonome et aucun prérequis bloquant. En cas d’échec, prévoir une remédiation avant une nouvelle série. L’accès direct à la leçon suivante restera bloqué côté serveur jusqu’à validation. Il faudra traiter l’épuisement des séries avant d’activer ce verrou.

**Indicateurs.** Huit premières réponses justes sans aide sur huit donnent 100 % de réussite. La probabilité de maîtrise est un autre indicateur. Les répétitions restent visibles dans l’historique sans compter comme autant de nouvelles observations autonomes. Les QCM actuels ont trois options. Évaluer l’hypothèse de hasard de 1/4 pour les nouveaux QCM avant de changer le calcul existant.

## Trace proposée pour l’observatoire (F15)

Exemple synthétique d’une étape après le deuxième échec. Le format est spécifié ici pour préparer l’instrumentation. Le serveur n’émet pas encore cette trace.

```json
{
  "schema": 1,
  "trace_id": "demo-035",
  "span_id": "decision-2",
  "parent_span_id": "submit-2",
  "stage": "routing",
  "status": "ok",
  "duration_ms": 4,
  "bank_version": 1,
  "exercise_id": "print-035",
  "attempt": 2,
  "verdict": "incorrect",
  "evidence": false,
  "reason": "syntax",
  "action": "hint_2"
}
```

Un identifiant de trace regroupe les opérations d’une soumission. Le lien parent permet de reconstruire le chemin. Le statut technique reste distinct du verdict pédagogique. Ici le routage a fonctionné, la réponse est fausse et cet essai répété ne produit aucune nouvelle observation autonome. Prévoir les étapes de correction, suivi, décision, recherche, génération éventuelle, contrôle et sauvegarde. Exclure identifiants personnels, texte des étudiants et solutions. Accès réservé aux personnes autorisées.

## Reproduire les contrôles

Depuis la racine, avec les dépendances du backend déjà installées sous Windows, reprendre le Python de base du projet.

```powershell
$homeLine = Get-Content backend/.venv/pyvenv.cfg -TotalCount 1
$python = Join-Path ($homeLine -replace '^home = ', '') 'python.exe'
$env:PYTHONPATH = "$PWD\backend\.venv\Lib\site-packages;$PWD\backend"
$env:PYTHONUTF8 = '1'
& $python -m tools.review_print
& $python -m pytest backend/tests/test_exercise_bank.py -q
& $python -m pytest backend/tests -q
& $python evaluation/runners/check_code_guide.py
```

Pour une fiche annotable, lancer `& $python -m tools.review_print --sheet`. Le fichier local `evaluation/results/revue-print.md` contient les solutions et reste ignoré par Git. La commande refuse de remplacer une fiche existante. Archiver ses annotations avant une nouvelle génération.

**Résultats du 29 décembre.** Python 3.12.16 et Pydantic 2.14.3. Les 50 exercices et les 10 questions réservées passent le contrôle. La fiche a été générée. Les 33 tests ciblés passent. Sur l’ensemble du serveur, 168 tests passent et les 20 tests d’intégration restent désactivés. Un avertissement de dépréciation concerne le client de test Starlette et httpx. Ruff a contrôlé le style et le format des trois fichiers Python. Aucun test navigateur ou essai auprès d’étudiants pendant cette phase.

**Limites.** Les contrôles détectent les doublons exacts de cible ou de couple consigne et programme. Ils ne mesurent ni la proximité pédagogique entre deux exercices ni l’efficacité des indices. Relire notamment les QCM sur les espaces et les tâches où le texte ressemble à du code. La validation humaine du pilote précède sa publication et l’extension aux cinq autres leçons.
