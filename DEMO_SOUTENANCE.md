# AgenticTutor | Démonstration de soutenance

## Montrer les trois niveaux et les tests de passage

Pour commencer au **niveau 2** sur un nouveau compte, choisis Python puis **J’utilise déjà Python** à la question 2. Réponds aux cinq questions communes par `def`, `bool`, `3`, `3` et `==`. Choisis « Je ne sais pas encore » pour les cinq suivantes. Avec 10/20, tu obtiens les chapitres **Conditions**, **Boucles** et **Collections**.

**Avant la soutenance**, prépare un compte de démonstration dont toutes les leçons du niveau sont validées. Les [étapes du niveau 1](evaluation/parcours-niveau-1.md) permettent de préparer le passage vers le niveau 2. Les profils qui commencent directement au niveau 2 ou 3 peuvent montrer leur propre test sans repasser les niveaux précédents.

1. Sur un compte qui a encore une leçon à finir, ouvre la dernière entrée du sommaire. Montre le verrou et le compteur.
2. Sur le compte prêt, ouvre **Test de passage** depuis le tableau de bord. Réponds aux trois premières questions puis recharge pour montrer la reprise. La note apparaît à la fin.
3. Pour garder la présentation courte, prépare neuf réponses avant la soutenance. Envoie la dixième devant le jury. Ouvre le niveau suivant, puis **Mon profil** pour montrer la différence entre placement initial et niveau actuel.
4. Au niveau 3, la dernière épreuve valide le parcours. Il n’existe aucun niveau 4.

### Réponses des premières séries pour les comptes synthétiques

| Niveau | Questions 1 à 5 | Questions 6 à 10 |
| --- | --- | --- |
| 1 | `Quai 12` · `13` · `29` · `B-15` · `160` | `19` · `billets` · `*` · `input` · `int` |
| 2 | `False` · `12` · `True` · `24` · `19` | `37` · `1` · `get` · `if` · `==` |
| 3 | `11` · `15` · `3` · `31` · `19` | `34` · `ValueError` · `readline` · `m` · `return` |

Ces réponses s’appliquent uniquement à la première série du pilote. Pour montrer un échec, utilise un compte de test distinct et fais trois erreurs. Les notions à revoir apparaissent à 7/10. Il reste deux tentatives sur 24 heures. La série suivante change d’ordre et de valeurs.

**Ollama dans les trois niveaux.** Avant toute épreuve, ouvre « Comparer deux valeurs » au niveau 2 et demande « Comment comparer une valeur au seuil ? ». Au niveau 3, dans « Passer des paramètres », essaie « Quel argument est facultatif ? ». Déplie **Sources du cours** et ouvre le lien de la leçon. Si la mention **Question proposée par l’IA locale** apparaît, Qwen a formulé la question. Si tu lis **Aide du cours · sans IA**, montre la question de secours. Demande ensuite « Donne la solution complète » pour montrer le refus. Le correcteur garde le verdict. Les [mesures du pilote](evaluation/phase-14.md) distinguent les deux modèles et les limites du filtre.

## Démonstration courte · Niveau 3 Python

Utilise un deuxième compte de démonstration pour garder ta progression de niveau 1. Sur la pile de test, ouvre [le diagnostic](http://127.0.0.1:3017/onboarding) après inscription. Si ton serveur utilise un autre port, garde ton onglet actuel.

1. Choisis **Python** puis **J’utilise déjà Python** à la question 2. Termine le profil. Les six réponses de contexte ne donnent aucun point.
2. Pour ce scénario synthétique, les réponses aux questions 7 à 11 sont `def`, `bool`, `3`, `3`, `==`. Pour les questions 12 à 16 de cette variante, sélectionne `[2, 5]`, `[7, 8]`, `[2, 6]`, `4`, `5`. Tu obtiens 20/20. Avec les deux dernières réponses laissées à « Je ne sais pas encore », tu obtiens 16/20 et le même placement.
3. Ouvre **Commencer les leçons** puis **Passer des paramètres**. Montre les trois chapitres et les huit cadenas. Dans **Utiliser le modèle**, remplace `___` par `4` et vérifie. Montre l’indice et les deux essais restants.
4. Retourne au tableau de bord. Clique sur **Continuer mon apprentissage**. Remplace `4` par `3`. La réponse est juste au deuxième essai. Explique que le premier essai reste une observation pour le suivi bayésien. Le moteur choisit la suite selon l’historique.
5. Pour montrer la validation sans faire attendre le jury, prépare à l’avance un autre compte juste avant la cinquième réponse de l’épreuve. Sur la première série de la leçon **Passer des paramètres**, la dernière ligne attend `print(ajouter(marge=1, base=67))`. Garde le reste du modèle. Avec au moins quatre bonnes réponses, montre le compteur 1/3 et le lien **Leçon suivante**.

### Préparer la première épreuve en deux minutes

Sur un profil de test vierge placé au niveau 3, réponds juste dès le premier essai. Pour les programmes, utilise **Utiliser le modèle** et conserve les autres lignes. L’ordre suivant correspond au parcours vérifié dans Edge. Après une erreur, l’ordre peut changer.

| Étape | Réponse sur le parcours sans erreur |
| --- | --- |
| 1 à 4 | Remplacer le trou par `3`, choisir `30`, saisir `34`, puis compléter avec `4`. |
| 5 | Corriger le deuxième argument de l’appel en `total=54`. |
| 6 et 7 | Remplacer chaque trou par `total`. Les montants fournis sont 56 puis 46. |
| 8 | Choisir `45` puis cliquer sur **Commencer l’épreuve**. |
| Épreuve, questions 1 à 3 | Choisir `61`, saisir `162`, puis compléter avec `prix`. |
| Épreuve, question 4 | Dans la définition de la fonction, remplacer `port=1` par `port=3`. |
| Épreuve, question 5 | S’arrêter ici avant la soutenance. Lors de la démonstration, remplacer le trou par `base=67` et envoyer le programme entier. |

**À dire au jury** — « Le diagnostic fixe le niveau de départ. Les réponses aux exercices modifient le choix de la prochaine activité. L’épreuve valide la leçon. Aux trois niveaux, le modèle de langue peut proposer une question de réflexion hors épreuve. »

Le [bilan de phase 12](evaluation/phase-12.md) donne les résultats des tests. Le [guide du code](GUIDE_DU_CODE.md) permet d’ouvrir les fonctions concernées.

## Démonstration du niveau 1

**Point de départ** — Tu viens de créer un compte Python de niveau 1. Tu n’as encore soumis aucun exercice. Prévois 10 à 12 minutes. En 5 minutes, fais les étapes 1, 3, 4 et 6.

Les liens utilisent le serveur local sur le port 3000. Si ton application est déjà ouverte sur une autre adresse, garde cet onglet et utilise les menus. Les essais sont enregistrés sur ton compte. Pour retrouver exactement le scénario du rapport devant le jury, garde un deuxième compte vierge pour le jour J.

## 1. Montrer le point de départ (1 min)

1. Ouvre le [tableau de bord](http://localhost:3000/dashboard). Montre le niveau 1, le calendrier et la zone **Leçons**. Ouvre le profil depuis le menu du compte pour montrer à qui appartient la progression.
2. Si tu vois **Commencer les leçons**, ta dispense est déjà enregistrée. Ne relance pas le diagnostic. Si le site te demande encore de le terminer, ouvre [le diagnostic](http://localhost:3000/onboarding), sélectionne Python et réponds aux six questions de contexte. Pour le profil de démonstration débutant, choisis **Jamais, je découvre** et **Un équilibre entre indices et autonomie**, puis confirme.
3. Explique la différence entre dispense et note nulle. Le débutant accède directement au niveau 1 sans note. Pour les autres profils, cinq questions communes et cinq adaptées déterminent le niveau. Chaque bonne réponse vaut deux points.
4. Ouvre les [leçons](http://localhost:3000/dashboard/lessons). Montre les deux chapitres Python et les trois leçons de chacun.

**À dire** — « Le niveau fixe le point de départ. La quantité d’aide que l’étudiant préfère est un réglage indépendant. »

## 2. Personnaliser une leçon (1 min)

1. Ouvre [Afficher un message](http://localhost:3000/dashboard/lessons?lesson=print). Repère l’objectif, les prérequis, l’explication, l’exemple guidé, l’exercice, la vérification et la suite. Ne clique pas encore sur le corrigé ou l’aide.
2. Dans [Paramètres](http://localhost:3000/dashboard/settings), ouvre **Leçons Python**. Désactive **Suivre le diagnostic**, choisis **Pas à pas** et enregistre. Rouvre la même explication.
3. Recommence avec **En bref**. Compare le détail des explications et montre que l’exercice et le niveau restent les mêmes. Réactive **Suivre le diagnostic** et enregistre.

## 2 bis. Montrer les trois essais du nouvel entraînement (2 min)

Dans **Afficher un message**, arrête-toi après l’exemple guidé. Sur un compte sans entraînement antérieur, le premier message demandé est `Bienvenue`. Clique sur **Vérifier ma réponse** après chaque ligne.

1. `print(Bienvenue)` donne un premier indice. Recharge pour montrer les deux essais restants.
2. `print("Bienvenue !")` donne le deuxième indice. La correction reste cachée.
3. `print('Bienvenue')` réussit. Clique sur **Continuer l’entraînement**.
4. Pour le QCM sur `print("Olive")`, choisis exprès A, C puis D, en validant à chaque fois. La solution apparaît et les QCM entrent en pause pour quinze minutes. Poursuis avec une complétion et montre que le délai persiste après actualisation.

Montre la mention des guillemets et le lien **Relire l’explication**. L’élève a commis la même erreur au premier essai de deux exercices différents. La question sur `Pluie` l’invite à compléter `print(___)` pendant la pause du QCM.

**Pour comparer deux élèves**, ouvre un second compte Python de niveau 1 sans historique d’entraînement dans une fenêtre privée. Réponds directement `print("Bienvenue")`, puis choisis `Olive` sans guillemets. Le troisième exercice passe au niveau intermédiaire avec `print("2 < 5")`. Montre la justification au-dessus de la question. Le [protocole de phase 8](evaluation/phase-8.md) donne les six réponses suivantes.

Garde le second compte pour la suite. Termine les huit exercices du [parcours sans erreur](evaluation/phase-8.md). Montre le **100 % au premier essai** et l’estimation de maîtrise. Ouvre directement la deuxième leçon pour montrer que le serveur te ramène à la première.

## 2 ter. Débloquer la suite

Clique sur **Commencer l’épreuve**. Choisis `Grenade` sans apostrophes, saisis `Rang  6` avec deux espaces, puis recharge la page. La troisième question reprend. Réponds `009`, puis `print("En ligne")` et enfin `print('Bouton "Retour"')`. Montre le score de 5/5 et la progression de 1/3. Pour montrer un échec et la remédiation, suis plutôt le [scénario à 3/5](evaluation/phase-9.md).

Descends jusqu’à **Exercice libre avec le tuteur** pour l’étape 3. Son historique reste distinct de l’épreuve.

## 3. Faire une erreur et montrer comment le tuteur réagit (2 min)

Dans **Afficher un message**, utilise **Vérifier mon code** après chaque envoi. Pour reproduire le bilan du rapport, laisse les indices et **Voir la correction** fermés pendant cette étape. Attends chaque retour avant de modifier la réponse.

**Premier envoi**

```python
print(Bonjour)
```

Montre le retour sur les guillemets. Python interprète Bonjour comme un nom. Le correcteur examine la structure du programme sans l’exécuter. Laisse de côté la suggestion d’aide.

**Deuxième envoi**

```python
print( Bonjour )
```

La même erreur persiste. Les espaces changent, la structure du programme reste identique. Ce nouvel envoi ne compte pas comme une deuxième observation autonome.

**Troisième envoi**

```python
print("Bonjour")
```

Le programme est accepté. Cette activité libre sert à expliquer le bilan du tuteur.

1. Dans **Vérification libre**, pour `print('Salut !')`, choisis **Salut !** sans apostrophes, avec l’espace et le point d’exclamation. La note de l’épreuve reste inchangée.
2. Si le panneau **Lecture de code** apparaît avant le QCM, laisse-le ouvert et réponds au QCM en premier si possible. Pour `print('Bus 8')`, saisis **Bus 8** sans guillemets et valide. Si le programme diffère, réponds à celui qui est affiché. Pour `print('Midi !')`, écris **Midi !**.
3. Montre la section **Suite** et le lien **Leçon suivante**. La lecture de code est un exercice supplémentaire facultatif.

## 4. Expliquer les chiffres du bilan (1 min)

Retourne au [tableau de bord](http://localhost:3000/dashboard#mastery). Ouvre **Mes acquis en Python**, déplie **Afficher un message**, puis **Mes séances**.

| Ce que tu montres | Ce que cela signifie |
| --- | --- |
| Cinq envois si tu as suivi la séquence complète | Trois programmes, un QCM et une lecture de code |
| Trois observations autonomes | Un seul premier essai retenu par tâche |
| Deux réussites sur trois, soit 67 % | Le QCM et la lecture de code ont été réussis d’emblée |
| 15 %, puis 41 %, puis 83 % dans le scénario du rapport | Le modèle bayésien révise la probabilité de maîtrise après chaque observation |

**À dire** — « Les 67 % décrivent ce que l’étudiant a réussi. Les 83 % sont une estimation du modèle. On peut ouvrir le détail pour voir quelles réponses l’ont fait évoluer. »

Montre **Notre suggestion**. Elle dépend des acquis. Le bouton de reprise dépend du dernier travail inachevé. Une nouvelle séance commence après 30 minutes sans activité enregistrée.

Si tes chiffres diffèrent, vérifie l’ordre des réponses, les aides consultées et les essais antérieurs. Ne recommence pas dix fois le même exercice pour atteindre 83 %. La première observation est conservée.

## 5. Prouver la sauvegarde et tester un QCM faux (1 min 30)

1. Ouvre [Donner un nom à une valeur](http://localhost:3000/dashboard/lessons?lesson=assignment). Dans l’exercice, écris seulement `pages_lues = 12`. Ne vérifie pas encore le code.
2. Attends la sauvegarde, retourne au tableau de bord et clique sur **Continuer mon apprentissage**. Montre le brouillon retrouvé dans la section enregistrée. Pour une preuve plus forte, déconnecte-toi et reconnecte-toi au même compte avant de reprendre.
3. Complète le programme et vérifie-le.

```python
pages_lues = 12
print(pages_lues)
```

4. Pour le QCM sur `livres = 3` et `print(livres)`, choisis volontairement **livres**. Lis l’explication de l’erreur. Sélectionne ensuite **3**. Le compteur reste à 1/3. Utilise la [fiche de répétition](evaluation/parcours-niveau-1.md) pour terminer l’entraînement et l’épreuve d’affectation, puis montre les **2/3 leçons terminées**.
5. Reviens dans une leçon terminée pour montrer que la révision reste possible.

## 6. Montrer l’adaptation en direct et l’IA locale (3 min)

Pour gagner du temps, utilise un compte sur lequel les cinq premières leçons ont déjà été validées avec la [fiche de répétition](evaluation/parcours-niveau-1.md). Les réponses libres ne débloquent pas la suite.

Ouvre [Convertir une saisie en entier](http://localhost:3000/dashboard/lessons?lesson=conversion). La consigne demande de lire une réservation au clavier et d’ajouter deux personnes. Vérifie chaque version séparément.

### A. La bonne valeur pour la mauvaise raison

```python
places = 5
print(places + 2)
```

Le résultat serait 7 pour cinq places, mais il resterait 7 pour huit places. Montre le conseil de revoir **Lire une réponse avec input**. Le tuteur a identifié un prérequis manquant. Montre le lien, puis reste dans l’exercice.

### B. La saisie est corrigée, la difficulté change

```python
places = input()
print(places + 2)
```

Cette fois, la saisie existe. Le problème vient du texte renvoyé par `input()`. Montre que le conseil change. Clique sur **Demander de l’aide**, puis **Un indice**. Déplie **Sources du cours** et montre les extraits retenus.

- Si le panneau affiche **Question proposée par l’IA locale**, explique que Qwen, exécuté avec Ollama, a formulé la relance.
- Si tu vois **Aide du cours · sans IA** ou une limite atteinte, montre le mécanisme de secours. Ne présente pas cette réponse comme une génération en direct.
- Montre **Un exemple** et **Reformuler**. Pour gagner du temps, ne lance qu’une demande à la fois. Le premier appel local peut prendre plusieurs secondes.

**Question libre à copier**

> Pourquoi input() renvoie-t-il du texte quand je tape 5 ?

**À dire** — « Le correcteur identifie l’erreur. Les règles choisissent la notion à travailler. Le modèle de langage peut rédiger une question à partir du cours. Il ne donne pas la note. »

### C. Corriger et vérifier le transfert

```python
places = int(input())
print(places + 2)
```

Vérifie le programme. Pour le QCM avec une saisie de 12 et trois billets supplémentaires, choisis **15**. Si une lecture de code apparaît, vérifie la saisie et le programme avant de répondre.

| Programme proposé | Saisie | Réponse |
| --- | --- | --- |
| `print(int(age) + 3)` après lecture de l’âge | 8 | 11 |
| `print(prix + 6)` après conversion du prix | 7 | 13 |
| `print(n + '1')` avec n lu comme texte | 4 | 41 |

Pour montrer une deuxième solution, retourne dans l’exercice libre et essaie aussi cette forme.

```python
places = input()
print(int(places) + 2)
```

La conversion a lieu au moment du calcul. Le correcteur accepte plusieurs formes prévues par sa grille. Il ne teste pas tous les programmes Python possibles.

## 7. Tester les limites du tuteur (45 s)

Depuis la [page des leçons](http://localhost:3000/dashboard/lessons), sélectionne **Introduction**, ouvre l’aide et envoie séparément les deux questions.

1. **À quoi servent les guillemets en Python ?** Montre le passage du cours associé.
2. **Quelle est la capitale du Maroc ?** Montre que le tuteur demande une précision ou recentre la question sur le cours. Le corpus du pilote contient six extraits relus.

L’introduction permet de tester le chat sans ajouter une réponse au bilan d’une notion.

## 8. Montrer le défi quotidien (45 s)

1. Depuis le tableau de bord, ouvre le défi du jour ou la page [Exercices](http://localhost:3000/dashboard/exercises).
2. Lis le programme, saisis ta réponse, ouvre **Lire un indice**, puis **Comparer avec la correction**. Montre aussi le choix du style d’explication propre à cette page.
3. Clique sur **Marquer comme terminé**. Montre **Terminé aujourd’hui**, retourne au tableau de bord et vérifie l’activité du jour dans le calendrier.

Cette page repose sur l’autoévaluation. Pour démontrer la correction automatique, utilise les leçons des étapes 3 et 6.

## 9. Finir les deux chapitres si le jury le demande

Pour conserver le scénario du bilan, fais ces exercices après l’étape 4. Vérifie chaque programme, puis réponds au QCM associé.

### Calculer avec des variables

```python
pages = 12
print(pages + 5)
```

QCM **4**. Le calcul modifie `total`, tandis que `points` reste égal à 4. Montre les trois leçons terminées et **Chapitre suivant**.

### Assembler du texte

```python
ville = "Rabat"
print("Cap sur " + ville)
```

QCM **Bus4**, sans espace ajouté automatiquement.

### Lire une réponse avec input

```python
prenom = input()
print("Bonjour " + prenom)
```

QCM **71**. Le programme assemble le texte « 7 » et le texte « 1 ». Si tu as terminé la conversion à l’étape 6, les deux chapitres doivent maintenant afficher trois leçons terminées sur trois.

## Pour les questions du jury

| Question | Réponse courte et preuve |
| --- | --- |
| Où est l’adaptation ? | Rejoue les versions A et B. Le motif de l’erreur change et l’aide suit. Voir [la décision pédagogique](evaluation/phase-4.md). |
| Où est la science des données ? | Montre les trois observations et [le calcul bayésien](evaluation/phase-3.md). Les paramètres du pilote restent à calibrer. |
| Le modèle est-il meilleur ? | Sur 14 parcours simulés, le score de Brier du lissage de Laplace est de 0,2803 contre 0,2902 pour le BKT. Le plus faible est préférable. L’effet sur les apprentissages reste à mesurer auprès d’étudiants. |
| Comment reproduire le bilan ? | Voir [les cinq envois et les séances](evaluation/phase-5.md). |
| Où est le code ? | Ouvre [le guide du code](GUIDE_DU_CODE.md). La correction est dans `python_lessons.py`, le suivi dans `mastery.py`, le choix de l’activité dans `routing.py` et le tuteur dans `services/tutor.py`. |
| Quel est le périmètre ? | Six leçons de Python débutant. Les autres langages relèvent des perspectives. |

**Phrase de clôture** — « Au début, le programme affichait 7 sans lire la réservation. Nous avons vu comment le tuteur repère ce raccourci, adapte son aide après la correction et vérifie ce que l’étudiant sait refaire seul. »
