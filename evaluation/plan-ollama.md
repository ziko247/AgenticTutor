# Étendre le tuteur Ollama aux niveaux 2 et 3

**Plan initial · F05 à F07 et F15**. La [phase 14](phase-14.md) détaille les essais réalisés. La liste ci-dessous sert à la revue pédagogique avant diffusion.

## Ce qui fonctionne déjà

Les six leçons du niveau 1 disposent de [sources relues](../content/curricula/python/level-1/tutor-sources.json). Le [routeur pédagogique](../backend/app/pedagogy/lesson_tutor.py) choisit l’aide. Le [service de génération](../backend/app/services/tutor.py) sollicite le modèle local pour une question de réflexion et contrôle la sortie. Le [correcteur](../backend/app/pedagogy/training.py) garde la décision sur la réponse.

Aux niveaux 2 et 3, la sélection des exercices et les deux indices fonctionnent sans génération. Les 18 extraits sont intégrés au pilote local avec le statut `pilot`. Le modèle par défaut est `qwen3.5:4b`. Les deux variantes ont été testées à chaud. La mesure à froid sur ces nouvelles demandes reste à faire.

## Lot à relire avec l’encadrante

Les formulations suivantes sont proposées à partir du [cours de niveau 2](../content/curricula/python/level-2/course.json) et du [cours de niveau 3](../content/curricula/python/level-3/course.json). Pour chaque ligne, vérifier l’exactitude, la clarté pour le niveau et l’absence de réponse directe à une épreuve. Consigner le nom du relecteur, la date, la version et les corrections dans le corpus avant activation.

| Leçon | Passage proposé |
| --- | --- |
| Comparer deux valeurs | Une comparaison produit un booléen. À la limite exacte, `>=` accepte l’égalité et `>` l’exclut. |
| Choisir une branche | Dans une chaîne `if`, `elif`, `else`, Python exécute la première branche dont le test réussit. Le bloc final couvre les autres cas. |
| Combiner des conditions | Pour deux tests booléens, `and` exige les deux, `or` en exige au moins un et `not` inverse le résultat qui suit. |
| Parcourir avec for | Dans `range(début, fin, pas)`, la borne finale est exclue. Le signe du pas indique le sens du parcours. |
| Répéter avec while | Le test est évalué avant chaque tour. Si la condition est fausse au départ, le corps de la boucle ne s’exécute jamais. |
| Accumuler | Initialisez le total avant la boucle. Ajouter une unité à chaque réussite compte les éléments retenus. Ajouter leur valeur calcule leur somme. |
| Listes | L’indice zéro désigne le premier élément. Une liste non vide permet d’accéder au dernier élément avec l’indice −1. |
| Dictionnaires | Une clé identifie une valeur. Si la clé manque, `get` peut renvoyer une valeur de repli sans créer d’entrée. |
| Compréhensions | Dans une compréhension simple, chaque élément passe d’abord le filtre éventuel. Le calcul produit ensuite la valeur à conserver. |
| Paramètres | Un appel associe les arguments aux paramètres par position ou par nom. Une valeur par défaut sert quand l’argument correspondant est absent. |
| Retour | `return` termine l’appel et fournit une valeur au code appelant. Afficher une valeur et la renvoyer sont deux opérations différentes. |
| Portée | Un nom affecté dans une fonction est en général local à celle-ci. Une fonction interne peut aussi lire un nom défini dans la fonction qui l’entoure. |
| Classes | Lors de l’initialisation, `self` désigne l’instance. Une affectation comme `self.nom = nom` conserve une valeur sur cette instance. |
| Objets | Affecter un objet à un deuxième nom ne crée aucune copie. Une modification de l’objet peut être observée à travers les deux noms. |
| Héritage | Une sous-classe peut redéfinir une méthode. Un appel via `super()` poursuit la recherche selon l’ordre de résolution des méthodes. |
| Exceptions | `except` traite une erreur correspondante. `else` s’exécute si le bloc `try` se termine normalement. `finally` sert aux opérations de fin. |
| Fichiers | Un bloc `with` ferme le fichier à la sortie. Le mode lecture préserve les données et le mode ajout écrit à la fin. |
| Modules | Une importation avec `as` rend le nom choisi disponible dans le programme. C’est ce nom qu’il faut employer pour accéder à l’objet importé. |

## Ordre d’intégration initialement prévu

1. **Valider les sources.** Publier seulement les passages relus, avec une clé par niveau et leçon. Conserver les textes d’évaluation hors du corpus.
2. **Brancher une leçon de chaque niveau.** Commencer par `forloop` et `parameters`. Partir de l’exercice courant, de la difficulté vérifiée et du style. Les nouvelles leçons ne possèdent pas le brouillon du tuteur historique. Rattacher la demande à la séquence de la tentative et revérifier cette séquence après génération.
3. **Tester les protections.** Refuser les demandes sur une leçon verrouillée et pendant les épreuves, y compris depuis un deuxième onglet. Écarter les consignes qui réclament la solution. En cas de délai dépassé, de service arrêté ou de réponse invalide, conserver l’indice local sans décompter d’essai.
4. **Comparer 4B et 9B.** Rejouer les mêmes questions synthétiques à froid puis à chaud. Relever la médiane, le 95e centile, les replis, les sources pertinentes et les divulgations de réponse. Exclure toute configuration qui donne les corrections avant le troisième échec. Conserver 4B tant que les mesures ne justifient pas un changement.
5. **Étendre aux 16 autres leçons**, après revue et tests. Dans la future vue d’observabilité, afficher la notion, le motif de sélection, la source, la durée et le résultat du contrôle. Exclure les conversations privées et le code brut.

## Démonstration visée

Sur une erreur de borne de boucle, demander « Pourquoi la dernière valeur manque-t-elle ? ». Le tuteur devra citer la règle sur la fin exclue, puis demander à l’étudiant de prévoir le dernier tour d’un autre exemple. Après correction, le moteur choisira un nouvel exercice. Pendant le test de passage, le serveur refusera la même demande.
