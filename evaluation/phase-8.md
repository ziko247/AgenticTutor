# Phase 8 · Choisir le prochain exercice

**29 décembre 2026 · Python niveau 1 · F04, F07, F08 à F10 et F13**

Dans « Afficher un message », le troisième exercice dépend déjà des deux premiers. L’objectif est de proposer un défi à l’élève qui réussit seul et de donner une nouvelle occasion de comprendre une erreur à celui qui la répète. Le pilote utilise les [50 exercices d’entraînement](../content/exercises/python/level-1/print.json). Les dix questions d’évaluation restent à part.

## Démonstration sur deux comptes

Ouvrir `/dashboard/lessons?lesson=print` avec deux comptes Python de niveau 1 qui n’ont pas commencé cet entraînement. Descendre jusqu’à **Entraînement guidé**. Valider chaque réponse, puis cliquer sur **Continuer l’entraînement** quand la question est terminée.

| Étape | Élève A | Élève B |
| --- | --- | --- |
| Afficher Bienvenue | `print("Bienvenue")` | `print(Bienvenue)`, puis `print("Bienvenue")` |
| Lire `print("Olive")` | Choisir `Olive` | Choisir `"Olive"`, puis `Olive` |
| Bilan des deux questions | Deux réussites au premier essai | Deux réussites avec indice |
| Estimation interne, arrondie | 94 % | 14 % |
| Troisième exercice proposé | `print-015`, lire `print("2 < 5")`, intermédiaire | `print-011`, lire `print('Soleil')`, facile |
| Pourquoi ? | L’élève peut aborder une expression écrite dans une chaîne. | Les deux premiers essais révèlent une confusion sur les guillemets. Le tuteur propose de relire l’explication. |

Pour B, répondre `Soleil` sans guillemets au premier essai. L’alerte sur les guillemets disparaît. Pour montrer aussi le délai de quinze minutes, suivre la [variante de la soutenance](../DEMO_SOUTENANCE.md) où B rate les trois essais du QCM. Pendant la pause, le serveur garde la lecture de `Soleil` en réserve et propose de compléter `print(___)` pour afficher Pluie.

### Aller jusqu’à la recommandation avec A

| N° | Format | Réponse du parcours sans erreur |
| --- | --- | --- |
| 3 | Lecture | `2 < 5` |
| 4 | Complétion | `Réussi` |
| 5 | Correction | `print("C'est prêt.")` |
| 6 | Mise en situation | `print('Salle 2 : "La mer"')` |
| 7 | Écriture | `print('Il dit "oui".')` |
| 8 | QCM | Troisième choix, `Tapez "OK".` |

L’écran affiche huit exercices terminés dans six formats. Le lien **Passer à l’exercice de validation** apparaît. L’élève peut aussi continuer à s’entraîner. Un rechargement conserve le conseil.

## Données et calcul

Le serveur relit les tentatives du compte et de la version de banque dans `app_private.training_attempts`. Il recalcule la recommandation avant d’accepter une réponse. La même suite d’essais au même instant donne la même décision. Aucun changement de schéma, appel à Ollama ou entraînement de modèle n’est nécessaire.

Le suivi bayésien des connaissances (BKT) part de 25 %. Pour une bonne réponse, les poids des hypothèses « acquis » et « à apprendre » valent respectivement `p × 0,90` et `(1 − p) × g`. Pour une erreur, ils valent `p × 0,10` et `(1 − p) × (1 − g)`. Le rapport du premier poids à leur somme donne la probabilité actualisée `q`. L’estimation suivante vaut `q + (1 − q) × 0,12`.

La probabilité supposée de réussir sans maîtriser la notion, `g`, vaut 0,25 pour le QCM à quatre choix, 0,15 pour la lecture et 0,10 pour les autres formats. Ces paramètres sont provisoires. L’ancienne vérification à trois choix conserve son propre réglage.

Seul le premier essai évalué d’un exercice modifie l’estimation. Les essais suivants comptent pour la réussite, les indices et la correction. Un envoi hors grille ne consomme aucun essai. Le pourcentage interne mesure une hypothèse de maîtrise. L’interface affiche séparément les exercices terminés, les réussites et les corrections après trois échecs.

## Règles de sélection

1. Garder la même question tant qu’il reste un essai après une erreur. Exclure ensuite les exercices déjà vus et respecter la pause des QCM.
2. Après une correction, privilégier la variante prévue si elle reste disponible. Une erreur répétée peut donner priorité à une base plus simple. Les variantes des QCM en pause sont réservées jusqu’à l’expiration.
3. Repérer les difficultés visibles dans la réponse, comme un espace manquant, une majuscule ou des guillemets. Si le cas est ambigu, utiliser l’objectif indiqué par l’auteur. Après deux premiers essais incorrects sur le même point, proposer de le revoir. Pour les signes à conserver dans une chaîne, reprendre d’abord les délimiteurs si un exercice facile reste disponible. La première leçon n’a aucune leçon préalable.
4. Viser le niveau facile au départ. Deux réussites autonomes consécutives et au moins 80 % de maîtrise permettent de viser le niveau intermédiaire. Quatre et au moins 90 % permettent de viser le niveau difficile. Une erreur remet la série à zéro. Parmi les exercices disponibles, privilégier la difficulté la plus proche puis varier les formats.
5. À l’approche du huitième exercice, rechercher les formats manquants et une production de code autonome. Si la banque est épuisée, arrêter les propositions. Une série épuisée ne vaut pas automatiquement validation.

Le conseil de passer à la validation demande au moins huit exercices distincts clos, trois formats, une écriture, correction de code ou mise en situation réussie du premier coup, deux réussites autonomes consécutives et une estimation d’au moins 80 %. Il faut aussi avoir résolu les erreurs répétées, terminé la question en cours et attendu la fin d’une éventuelle pause du QCM. Une question close après trois erreurs compte dans le volume travaillé, sans ajouter de réussite.

## Contrôles réalisés

| Contrôle | Résultat |
| --- | --- |
| Suite backend standard | 189 tests réussis. Les 21 tests d’intégration sont exclus par défaut. Un avertissement de dépréciation du client de test Starlette subsiste. |
| Intégration ciblée avec Supabase local | 1 test réussi séparément parmi les 21. Reprise, isolation des comptes, refus d’une autre question, pause et expiration. |
| Parcours synthétiques | Deux trajectoires distinctes, retour aux bases, reprise après indice, huit exercices insuffisants sans diversité, parcours des 50 exercices sans répétition et fin de banque vérifiés par tests unitaires. |
| Edge avec Playwright | 8 scénarios réussis, dont le parcours parfait, les indices et la pause du QCM, la reprise et le bilan. Contrôle du débordement du panneau à 375 pixels. |
| Qualité du code | Ruff sur les fichiers Python modifiés, TypeScript et ESLint sur le périmètre modifié. |

Depuis la racine, utiliser l’environnement du [guide de lancement](../README.md). Sur ce poste, `$python` désigne Python 3.12 avec les dépendances du backend dans `PYTHONPATH`. Pour Edge, configurer `CHROME_PATH` et `PLAYWRIGHT_BASE_URL` selon les services lancés. Réserver les tests d’intégration à la base locale de développement.

```powershell
& $python -m pytest backend/tests -q
Push-Location backend
& $python -m pytest tests/integration/test_training.py --run-integration -q
Pop-Location
& $python evaluation/runners/check_code_guide.py
Push-Location frontend
npm.cmd run test:e2e -- tests/flows.spec.ts -g "print training|adaptive training|Python lessons check typed|Python mastery tracks|Python orchestration|Python lesson resumes|Python lesson retries|Python tutor supports"
Pop-Location
```

## Limites et suite

Il s’agit de scénarios synthétiques. Aucun gain d’apprentissage n’a été mesuré auprès d’étudiants. Les seuils, les catégories d’erreurs et la banque pilote restent à valider pédagogiquement. Si une difficulté persiste après épuisement des exercices correspondants, la banque ne permet plus de vérifier sa résolution sur une nouvelle question.

Le pilote concerne uniquement « Afficher un message ». L’historique du bilan général reste indépendant. La validation existante est encore accessible en descendant dans la page. La phase 9 devra contrôler la progression côté serveur et distinguer la note de réussite de l’estimation de maîtrise. Les définitions à montrer au jury figurent dans le [guide du code](../GUIDE_DU_CODE.md).
