# Phase 9 · Valider « Afficher un message » avant de poursuivre

**29 décembre 2026 · Python niveau 1 · F04, F07, F08, F10, F11 et F13**

Une réponse corrigée avec un indice et une réponse trouvée seul n’apportent pas la même information. L’entraînement prépare l’étudiant. Une épreuve indépendante vérifie ensuite s’il sait réutiliser ce qu’il vient de travailler. Le serveur débloque la deuxième leçon à partir de quatre bonnes réponses sur cinq.

## Démonstration

Sur un compte Python de niveau 1 sans historique d’entraînement, ouvrir `/dashboard/lessons?lesson=print`. Les cinq leçons suivantes portent un cadenas. Essayer `?lesson=assignment` ou `?lesson=conversion` renvoie à la première leçon. Même les bonnes réponses à l’exercice libre et à sa vérification ne suffisent plus à la terminer.

Suivre les huit réponses du [parcours A de phase 8](phase-8.md). Au huitième exercice, la réussite au premier essai atteint 8/8, soit 100 %. Choisir **Commencer l’épreuve**. Le tuteur et les indices sont indisponibles. Chaque réponse envoyée est définitive. On peut quitter la page après le deuxième envoi et retrouver la troisième question à la reprise.

| Question | Parcours parfait | Parcours avec deux erreurs |
| --- | --- | --- |
| QCM | `Grenade` | `'Grenade'` |
| Lecture | `Rang  6` avec deux espaces | `Rang 6` avec un espace |
| Complétion | `009` | `009` |
| Correction de code | `print("En ligne")` | `print("En ligne")` |
| Écriture | `print('Bouton "Retour"')` | `print('Bouton "Retour"')` |
| Résultat | 5/5, 100 %, leçon suivante accessible | 3/5, 60 %, révision des guillemets et des espaces |

**Après 3/5**, ouvrir directement la leçon suivante pour vérifier la redirection. Sur ce parcours précis, répondre `Soleil` puis `print("Cap Ouest.")` en entraînement. La série B s’ouvre après ces deux réussites autonomes. Pour tester le seuil exact, choisir la première proposition, volontairement fausse, puis saisir `Zone  5` avec deux espaces, `016`, `print("Hors ligne")` et `print('Menu "Options"')`. La note de 4/5 débloque « Donner un nom à une valeur ». La progression affiche une leçon sur trois.

## Trois mesures différentes

| Indicateur | Calcul | Utilisation |
| --- | --- | --- |
| Réussite au premier essai | Premiers essais justes divisés par les premiers essais évalués | Une série parfaite affiche 100 %. Un indice suivi d’une réussite ne réécrit pas le premier essai. |
| Maîtrise en entraînement | Mise à jour bayésienne de [phase 8](phase-8.md), une observation par exercice | Le serveur utilise la probabilité complète pour le seuil de 80 %. L’écran affiche la partie entière du pourcentage. |
| Note de l’épreuve | Nombre de bonnes réponses sur cinq, à raison de 20 points de pourcentage chacune | À partir de 4/5, la validation est acquise. Les révisions ultérieures la conservent. |

Le bilan détaillé des activités libres garde son historique propre. Une note de 100 % à l’épreuve peut donc coexister avec une estimation différente, ou une activité libre encore non évaluée.

## Décisions et données

- **Admission.** Huit exercices distincts terminés, au moins trois formats, une production de code autonome, deux réussites consécutives au premier essai, maîtrise estimée d’au moins 80 %, aucune erreur récurrente non résolue, aucun essai en cours et aucune pause du QCM. Un exercice terminé après trois échecs compte une seule fois dans le volume.
- **Épreuve.** Le serveur lit la [banque réservée](datasets/lesson-assessments/python/level-1/print.json) du pilote local. L’API présente une seule question à la fois sans correction ni indice. La règle des trois essais concerne l’entraînement. Une réponse hors grille ne fait pas avancer l’épreuve. Le correcteur lit la structure du code sans l’exécuter.
- **Remédiation.** Après un échec, le serveur vise les deux premiers points manqués selon les exercices disponibles. Il demande deux nouvelles réussites consécutives au premier essai et vérifie de nouveau les critères d’admission. Le nombre de deux exercices est un choix du pilote.
- **Épuisement.** Après A et B, les mêmes cinq formats reviennent avec des valeurs paramétrées. Après épuisement des 50 tâches, si une révision est nécessaire, le serveur propose des productions numérotées. Ces variantes évitent une impasse. Leur équivalence pédagogique reste à mesurer.
- **Sauvegarde.** La [migration 15](../supabase/migrations/20261229000200_print_assessments.sql) ajoute `print_assessments` et `lesson_progress.exam_score`. Les réponses envoyées restent isolées par compte avec RLS. Un verrou transactionnel par compte sérialise les réponses. Un doublon ou un identifiant périmé renvoie 409. La note et la validation sont enregistrées dans la même transaction. Le texte encore en cours de frappe dans l’épreuve n’est pas enregistré.
- **Accès.** Le serveur autorise les leçons terminées et la première leçon inachevée dans l’ordre du cours. Il refuse les écritures et les aides hors parcours avec HTTP 403. L’interface redirige aussi les URL directes. Les brouillons antérieurs restent en base. Un ancien compte doit réussir la nouvelle épreuve de la première leçon pour retrouver la suite. Les cinq leçons suivantes gardent leur validation par code et QCM.

## Vérifications du 29 décembre

| Contrôle | Résultat observé |
| --- | --- |
| Suite backend | 193 tests réussis. 22 tests d’intégration exclus par défaut. Un avertissement Starlette concerne le client de test. |
| Supabase local | 2 tests d’intégration relancés séparément parmi les 22. Reprise, isolation, doublons, aide refusée, deux échecs puis réussite à 4/5 sur la troisième série. |
| Données synthétiques | Les 20 premières séries donnent des sorties distinctes et leurs corrigés obtiennent 5/5. Le test d’épuisement vérifie la reprise après 50 tâches. |
| Edge et Playwright | 18 scénarios réussis lors du premier passage, deux attentes de compteurs à corriger et un test de latence désactivé. Les six scénarios ciblés du dernier passage réussissent, dont les deux corrigés et le nouveau parcours 3/5 puis 4/5. Le parcours parfait inclut une reprise mobile à 375 pixels. |
| Qualité | Ruff, TypeScript et ESLint sur les fichiers concernés. Les références figurent dans le [guide du code](../GUIDE_DU_CODE.md). |

Depuis la racine avec le Python et les variables du [guide de lancement](../README.md), sur la base locale de développement uniquement, appliquer la migration puis redémarrer FastAPI et Next.js. Les tests navigateur ont utilisé Edge et `PLAYWRIGHT_BASE_URL=http://127.0.0.1:3017` avec l’API sur 8017.

```powershell
npx.cmd --no-install supabase migration up --local
& $python -m pytest backend/tests -q
Push-Location backend
& $python -m pytest tests/integration/test_training.py tests/integration/test_assessment.py --run-integration -q
Pop-Location
& $python evaluation/runners/check_code_guide.py
Push-Location frontend
npm.cmd run test:e2e -- tests/flows.spec.ts -g "strict assessment|adaptive training|Python beginner keeps|Python tutor changes|Python mastery tracks|print training"
Pop-Location
```

## Limites

Les résultats décrivent des comptes synthétiques. Ils ne mesurent aucun gain d’apprentissage. Les séries sont ouvertes au pilote local uniquement. Elles nécessitent encore une revue pédagogique avant publication. Les corrigés sont lisibles dans le dépôt et cette fiche. Il faudra donc un lot indépendant pour une étude avec des participants. Le tuteur intégré est désactivé pendant l’épreuve, sans surveillance des ressources externes. Les cinq autres leçons n’ont pas encore de banque équivalente.
