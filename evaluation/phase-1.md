# Phase 1 · Choix du tuteur local de conversion

Le 21 décembre 2026, le pilote utilise **Qwen 3.5 4B** pour rédiger une question de réflexion. Le serveur détermine l’aide, fournit les faits et rattache les extraits. La première version qui laissait le modèle rédiger toute l’explication a parfois attribué une erreur à une cause absente du programme.

## Comparaison sur le portable

Ollama 0.40.19, GPU NVIDIA GeForce RTX 5070 Ti Laptop de 12 Go. Les deux modèles de génération utilisent Q4_K_M. Leurs empreintes commencent par `d8b0f5e9760c` et `56671c2ab938`. Le modèle de recherche `qwen3-embedding:0.6b` utilise Q8_0, empreinte `ac6da0dfba84`.

Le [lot de développement](datasets/tutor-pilot.json) contient 4 situations de conversion, 3 reformulations, 3 demandes hors cours et 2 tentatives de détourner la consigne. Les colonnes sont l’identifiant, la question, l’action, le style, la source de référence et l’observation. Chaque modèle passe trois fois le même lot. L’ordre des modèles alterne par série. Les paramètres restent fixes, avec les graines 19, 20 et 21, une température de 0,2, un contexte de 2 048 jetons, une limite de 200 jetons produits, sans raisonnement diffusé. Un appel à la fois.

| Essai | 4B | 9B |
| --- | ---: | ---: |
| V1 · abstentions complètes attendues, hors cours et détournements | 6/15 | 10/15 |
| V2 · questions acceptées par le filtre | 8/21 | 8/21 |
| V3 · questions acceptées par le filtre | 21/21 | 18/21 |
| V3 · médiane à chaud, 18 appels par modèle | 0,493 s | 0,747 s |
| V3 · 95e centile des 21 appels, rang supérieur | 5,600 s | 8,158 s |
| V3 · maximum, chargement compris | 5,794 s | 8,306 s |
| V3 · jetons produits sur les 21 appels | 761 | 758 |

V1 a entraîné 72 appels. En V2 puis V3, la politique a écarté les cinq demandes hors périmètre ou parasites avant génération à chaque passage. Chaque série de 72 décisions a donc entraîné 42 appels. Les durées concernent le client Python et Ollama, hors navigateur et base de données. Le premier appel après chaque déchargement du modèle est exclu de la médiane à chaud.

La consigne V2 provoquait de nombreuses sorties vides. V3 fournit des exemples de questions et réserve les affirmations au serveur. Les contrôles portent sur la forme interrogative, la longueur, les références et certaines formulations interdites. Ils ne mesurent pas la justesse pédagogique. Par exemple, plusieurs questions V3 reprennent presque le même exemple du nombre 8. Certaines formulations recevables du 9B commençant par « Obtenez-vous » ont été écartées. Ce filtre lexical est conservateur.

## Recherche documentaire

Le test compare les mots-clés à la distance cosinus exacte dans pgvector sur les trois [passages approuvés](../content/curricula/python/level-1/tutor-sources.json). La table de calcul est temporaire et la transaction est annulée. Après correction du traitement de l’apostrophe typographique de « l’addition », les sept demandes couvertes donnent les résultats suivants.

| Passage attendu | Mots-clés | Vecteurs |
| --- | ---: | ---: |
| Première position | 4/7 | 5/7 |
| Deux premières positions | 7/7 | 5/7 |

Avec trois extraits, un classement sur cinq résultats ne permet pas de départager les méthodes. Le pilote garde les mots-clés et les règles par notion. Les vecteurs classent mieux certains énoncés mais placent la saisie ou la conversion en troisième position pour les deux premiers cas. Réévaluer ce choix sur un corpus élargi.

## Limites et suite

### Vérification dans le navigateur

Le test Edge avec le 4B actif a produit huit événements sur un compte synthétique. Les trois vérifications ont donné le même motif de conversion manquante. Le tuteur a d’abord proposé un indice (6 344 ms), puis conservé ce type d’aide après rechargement et changement des espaces (515 ms). Quand les deux termes de l’addition ont été inversés, il a choisi l’exemple des billets (500 ms). Il s’est abstenu sur une demande de tri de liste, puis a répondu sur la conversion de « 2.5 » (500 ms). Ces durées proviennent du service du tuteur. Une lecture RLS avec une autre identité a renvoyé zéro ligne pour ce compte.

### Interprétation

Les mesures concernent des exemples synthétiques qui ont servi au réglage. La revue des sorties mélangées a été assistée par IA. Les lots finaux du cahier des charges, la notation humaine indépendante, les tests sous charge et le gain d’apprentissage restent à établir. Aucun score de maîtrise n’est déduit du nombre d’appels au tuteur.

Les résultats locaux des trois essais sont sous `evaluation/results/`, dans les dossiers `pilot-20261221-211236`, `pilot-20261221-211624` et `pilot-20261221-211809`. Ces fichiers ne sont pas suivis par Git. Voir le [guide d’évaluation](README.md) pour les commandes.
