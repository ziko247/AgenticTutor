# Source du chapitre « Types de base et variables »

Ce chapitre bilingue fait partie de la formation « Initiation à Python » d’InseeFrLab. Romain Avouac en est l’auteur principal. Le dépôt crédite aussi Yves-Laurent Bénichou, Olivier Chateau, Thomas Faria et Antoine Palazzolo.

- Fichier d’origine : `source/fundamentals/types-variables/tutorial.qmd`.
- Révision importée : `05bebb86e404c2e757b0cdee054aa292598b338a`.
- Licence : MIT. La notice originale figure dans [LICENSE](LICENSE).
- SHA-256 avant et après renommage : `5ede51a8184cdeb3a5c5c1b929999e5b0f27b8d67e63633d48dba4a88e3098b6`.

[Fichier d’origine à cette révision](https://github.com/InseeFrLab/formation-python-initiation/blob/05bebb86e404c2e757b0cdee054aa292598b338a/source/fundamentals/types-variables/tutorial.qmd) · [Chapitre publié](https://inseefrlab.github.io/formation-python-initiation/source/fundamentals/types-variables/tutorial.html)

## Trois versions pour le niveau 1 de Python

| Version | Contenu |
| --- | --- |
| [Pas à pas](../../adaptations/python/types-variables/types-variables-guided.qmd) | Explications détaillées en français, avec des questions avant les calculs et une lecture des résultats. |
| [Standard](types-variables-standard.qmd) | Original bilingue renommé, conservé à l’octet près. Utiliser le profil Quarto `fr` pour la version française. |
| [En bref](../../adaptations/python/types-variables/types-variables-concise.qmd) | Rappels de syntaxe et explications courtes en français. |

AgenticTutor a produit les deux adaptations par IA à partir du profil français de la révision indiquée ci-dessus. Chaque fichier reprend les sections Nombres, Chaînes de caractères, Variables et Exercices dans l’ordre du TP. Le code, les erreurs volontaires et toute la section Exercices, corrigés compris, restent identiques. Les adaptations se lisent sans sélectionner de profil Quarto. Conserver la [notice MIT](LICENSE) avec les copies.

Le porteur du projet a relu les trois versions du TP. Le [chapitre « Premiers programmes »](../../curricula/python/level-1/premiers-programmes.json) adapte « La fonction `print` », « Assignation et opérations » et « Opérations arithmétiques de base ». La version Standard de la deuxième leçon conserve le paragraphe original sur l’assignation. Les exemples, les exercices et les questions de vérification du chapitre ont été écrits pour AgenticTutor. Les nouvelles leçons restent à relire sur le plan pédagogique.

## Points à vérifier dans les corrigés d’origine

- Questions de compréhension, réponse 8. La restriction de `len()` aux séquences est inexacte. La fonction compte aussi les clés d’un dictionnaire.
- Les `f-strings`, premier cas. La question porte sur `format()`, qui accepte un entier. L’erreur illustrée dans la solution vient de la concaténation directe d’une chaîne et d’un entier avec `+`.
