# Python niveau 1

Le chapitre [Premiers programmes](premiers-programmes.json) suit la [fiche de provenance du TP InseeFrLab](../../../sources/inseefrlab/README.md).

## Texte et interaction

[Le chapitre 2](texte-et-interaction.json) est une création en français pour AgenticTutor, rédigée avec l’aide de l’IA. Les exemples, exercices, corrigés et QCM sont originaux. Les trois styles poursuivent les mêmes objectifs. Le porteur du projet a validé le 21 décembre 2026 les trois [passages du pilote](tutor-sources.json) sur les chaînes, la saisie et la conversion. La seconde revue du même jour ajoute l’affichage, l’affectation et l’addition du chapitre 1. Ces six passages alimentent le tuteur local. Les [18 prédictions](practice.json) ont été rédigées pour l’entraînement local. Chaque notion propose une question simple et deux cas de réexamen. Les sorties attendues restent côté serveur. Les autres contenus restent à relire avant publication.

| Leçon | Prérequis | Critère de réussite |
| --- | --- | --- |
| Assembler du texte | Affectation et affichage | Joindre un préfixe et une variable avec une espace au bon endroit. |
| Lire une réponse avec input | Concaténation | Construire une salutation à partir du prénom saisi. |
| Convertir une saisie en entier | Saisie et addition | Convertir la saisie avant d’ajouter deux places. |

Les exemples de saisie simulent les deux programmes affichés. Le champ numérique accepte les chiffres de 0 à 9 et un signe facultatif. Ces simulations ne lancent aucun interpréteur. Le correcteur analyse la structure des réponses dans `backend/app/pedagogy/python_lessons.py`.

### Références consultées

- InseeFrLab, [Types de base et variables](../../../sources/inseefrlab/types-variables-standard.qmd), profil français, révision `05bebb86e404c2e757b0cdee054aa292598b338a`, licence MIT. Sections sur les chaînes et les types de nombres.
- Contributeurs d’Interactive Tutorials, anglais, licence Apache-2.0. [Basic String Operations](https://github.com/ronreiter/interactive-tutorials/blob/master/tutorials/learnpython.org/en/Basic%20String%20Operations.md), objet Git `5920c61f6bd08c13fe63fafac5cdac29f5e6995f`. [Input and Output](https://github.com/ronreiter/interactive-tutorials/blob/master/tutorials/learnpython.org/en/Input%20and%20Output.md), objet Git `3ff9030ddfef69efd0844a32de75c561d13a3ce6`.
- La [piste Python](https://github.com/exercism/python/blob/main/config.json) et le [cas canonique Hello World](https://github.com/exercism/problem-specifications/blob/main/exercises/hello-world/canonical-data.json) ont servi à comparer les formats. Aucun contenu Exercism n’a été importé.
