# Contenus pédagogiques versionnés

**Phases 6 et 7.** La [banque pilote Python](exercises/python/level-1/print.json) pour « Afficher un message » est distincte du fichier de démonstration `exercises/python.json`. Le statut `pilot` limite son usage à l’entraînement local. La publication générale reste à valider. FastAPI ne fournit que la question courante, ses indices débloqués et, à la clôture, sa correction. Aucun import du fichier côté navigateur. Les séries réservées restent sous `evaluation/datasets/lesson-assessments/`. Voir [la fiche de contrôle](../evaluation/phase-6.md) et [le parcours du pilote](../evaluation/phase-7.md).

- `sources/` conserve les originaux et leurs licences. La [fiche InseeFrLab](sources/inseefrlab/README.md) réunit les trois versions du TP Python et les points à relire.
- `adaptations/` contient les variantes françaises proposées pour la revue pédagogique.
- `curricula/` : notions, objectifs, liens de prérequis et parcours du domaine pilote.
- `resources/` : ressources dont l'utilisation et la publication sont autorisées.
- `exercises/` : exercices avec notions, difficultés, indices et corrections de référence.
- Le [contrat de validation du pilote](../backend/app/pedagogy/exercise_bank.py) décrit les champs et les corrigés de la première leçon.

La banque de démonstration regroupe dix fichiers JSON dans `exercises/`, un par langage. Chaque exercice original possède un identifiant stable, un extrait à lire, une question, un indice, une réponse et trois explications. Git conserve les versions. Ces contenus de développement attendent une validation pédagogique.

Pour les exercices de démonstration, le score du diagnostic suggère « Avec une image » sous 10/20, « Pas à pas » de 10 à 14 et « L’essentiel » à partir de 16. Le choix du lecteur vaut pour la séance en cours.

Chaque élément devra avoir un identifiant stable, une version, une origine/licence et un statut de validation. Seuls les contenus validés pourront être utilisés par le tuteur. Les changements de correction doivent rester rattachables aux anciennes tentatives.

Ne pas déposer ici de cours privés sans autorisation. Les imports bruts restent localement dans `data/raw/`. Les lots d'évaluation finaux sont séparés dans `evaluation/datasets/`.
