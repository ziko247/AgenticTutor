"""F05/F06. Route a question or a verified difficulty to a reviewed passage."""

import re
import unicodedata

from app.pedagogy.adaptation import topic
from app.pedagogy.conversion_tutor import OFF_TOPIC, Plan, choose
from app.rag.conversion import PASSAGES, retrieve

# Analogy and prediction, independent of the exercise answer.
EXAMPLES = {
    "print": (
        "Dans print('Salut'), les guillemets délimitent le message. À l’écran, on lit Salut.",
        "Quels caractères voyez-vous si le message est « Coucou » ?",
    ),
    "assignment": (
        "Si score vaut 8, afficher score donne 8. Afficher « score » donne le mot score.",
        "Si score passe à 9, lequel des deux affichages change ?",
    ),
    "arithmetic": (
        "Avec 4 crayons, afficher le total après 3 achats donne 7. La variable de départ vaut encore 4.",
        "Quel total liriez-vous avec 2 crayons de plus au lieu de 3 ?",
    ),
    "strings": (
        "« Bon » et « soir » donnent « Bonsoir ». Dans « Bon jour », une espace fait partie du texte.",
        "Que donnent « Chat » et « noir » si aucune des chaînes ne contient d’espace ?",
    ),
    "input": (
        "Même si vous tapez 07 au clavier, input() conserve les deux caractères du texte « 07 ».",
        "Si vous tapez 09, quel texte Python reçoit-il ?",
    ),
    "conversion": (
        "Pour trois billets, le guichet reçoit « 3 ». Avec deux textes, « 3 » + « 1 » donne « 31 ». Avec deux entiers, 3 + 1 donne 4.",
        "Que faut-il convertir pour compter les billets ?",
    ),
}
HINTS = {
    "print": "Repérez le début et la fin du texte à afficher.",
    "assignment": "Comparez le nom de la variable à gauche de = et celui utilisé dans le calcul ou l’affichage.",
    "arithmetic": "Repérez le nombre de départ et le nombre à ajouter.",
    "strings": "Regardez les caractères juste avant et juste après le signe +. L’espace doit faire partie du texte.",
    "input": "La valeur doit venir du clavier. Repérez où le programme la lit.",
    "conversion": "Repérez le moment où la saisie doit devenir un nombre.",
}


def search(question, lesson):
    plain = unicodedata.normalize("NFKD", question.lower()).encode("ascii", "ignore").decode()
    if re.search(r"\b(int|convert\w*|conversion|valueerror|decimal\w*)\b", plain):
        return "conversion"
    if re.search(r"\b(input|saisi\w*|clavier)\b", plain):
        return "input"
    if re.search(r"\b(concat\w*|assembl\w*|espace\w*|coll\w*|deux chaines|deux textes)\b", plain):
        return "strings"
    if re.search(r"\b(addition\w*|somme|calcul\w*|ajout\w*)\b", plain) or "+" in plain:
        return lesson if lesson in ("strings", "conversion") else "arithmetic"
    if re.search(r"\b(variables?|affect\w*|assign\w*|nom|valeur)\b", plain) or "=" in plain:
        return "assignment"
    if re.search(r"\b(print|affich\w*|guillemets?)\b", plain):
        return "print"
    return next(iter(retrieve(question)), None)


def intervention(lesson, question, action, style, reason, repeated):
    key = search(question, lesson) if question else topic(lesson, reason)
    if OFF_TOPIC.search(question) or key not in PASSAGES:
        return Plan(
            "clarify",
            "Je ne trouve pas de passage validé pour cette demande.",
            [],
            "Quelle partie de la leçon voulez-vous revoir ?",
        )
    if key == "conversion" and (not question or "conversion" in retrieve(question)):
        return choose(
            question, action, style, reason == "missing_conversion", repeated and not question
        )
    example, prediction = EXAMPLES[key]
    if not question and (action == "example" or (action == "hint" and repeated)):
        return Plan("example", example, [key], prediction)
    if not question and action == "hint":
        text = HINTS[key]
        if reason == "quoted_name":
            text = "Entre guillemets, le nom devient du texte. Que voulez-vous afficher, le nom ou sa valeur ?"
        elif reason == "syntax":
            text = (
                "Vérifiez les parenthèses et les guillemets par paires avant de relire cette règle."
            )
        elif reason == "literal":
            text = "Comparez les caractères du texte et de la consigne, y compris les majuscules."
    else:
        action = "explain"
        text = PASSAGES[key]
    if style == "guided":
        text += " " + (PASSAGES[key] if action == "hint" else example)
    elif style == "concise":
        text = text.split(". ")[0].rstrip(".") + "."
    return Plan(action, text, [key], prediction)
