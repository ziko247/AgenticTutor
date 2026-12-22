"""F06/F07. One optional next action for the current Python lesson."""

from dataclasses import dataclass
from typing import Literal

from app.pedagogy.adaptation import assistance, observed, topic
from app.pedagogy.python_lessons import QUIZ_ANSWERS, Lesson

POLICY = "python-steps-v1"
Action = Literal[
    "clarify",
    "hint",
    "example",
    "prerequisite",
    "review",
    "transfer",
    "retry",
    "quiz",
    "revisit",
    "advance",
]


@dataclass(frozen=True)
class Step:
    action: Action
    reason: str
    target: Lesson
    explanation: str


def choose_step(row, events, feedback, task, skill):
    lesson = row["lesson"]
    if not feedback:
        if row.get("answer") is not None:
            return Step(
                "retry",
                "code_pending",
                lesson,
                "Votre réponse au QCM est enregistrée. Il reste à vérifier le programme.",
            )
        return None
    if feedback.status == "unsupported":
        return Step(
            "clarify",
            "outside_grid",
            lesson,
            "Le correcteur ne reconnaît pas cette forme. Cet essai ne change pas votre estimation.",
        )
    if feedback.reason == "syntax" or (feedback.status != "correct" and not feedback.reason):
        return Step(
            "retry",
            "incomplete",
            lesson,
            "Il faut d’abord une instruction lisible pour évaluer cette notion.",
        )

    mode = task["mode"] if task else None
    if mode == "transfer":
        return Step(
            "transfer",
            "independent_check",
            lesson,
            "Ce nouveau programme permet de vérifier votre raisonnement sans reprendre la réponse précédente.",
        )
    if mode == "review":
        return Step(
            "review",
            "simplify",
            lesson,
            "La même difficulté revient. Cette question isole une étape du programme.",
        )
    if mode == "retry":
        return Step(
            "revisit",
            "prediction_missed",
            lesson,
            "La prédiction reste à revoir. Suivez chaque valeur dans l’exemple guidé.",
        )
    if feedback.status == "correct":
        if row.get("answer") != QUIZ_ANSWERS[lesson]:
            return Step(
                "quiz",
                "quiz_pending",
                lesson,
                "Le programme est juste. La question de vérification porte sur un autre exemple.",
            )
        if skill["status"] == "review":
            return Step(
                "revisit",
                "low_estimate",
                lesson,
                "Vous avez terminé la leçon. Vos premiers essais suggèrent de revoir l’exemple.",
            )
        return Step(
            "advance",
            "objectives_met",
            lesson,
            "Vous avez réussi le programme et la vérification. Le bilan propose la suite de votre parcours.",
        )

    if mode == "done":
        return Step(
            "retry",
            "review_passed",
            lesson,
            "Vous avez réussi la question intermédiaire. Appliquez la même idée dans votre programme.",
        )
    reason, count = observed(row, events)
    if not reason:
        return None
    last = next((e for e in events if e["kind"] == "check" or assistance(e)), None)
    if last and assistance(last):
        return Step(
            "retry",
            "support_received",
            lesson,
            "Vous avez reçu de l’aide pour cet essai. Modifiez le programme puis vérifiez-le.",
        )
    key = topic(lesson, reason)
    if key != lesson:
        return Step(
            "prerequisite",
            "related_skill",
            key,
            "Cette erreur concerne une autre notion. Vous pouvez la revoir sans perdre votre code.",
        )
    if count >= 2:
        return Step(
            "example",
            "repeated",
            lesson,
            "Deux programmes différents présentent la même difficulté. Un autre exemple peut aider.",
        )
    if skill["status"] == "review":
        return Step(
            "example",
            "low_estimate",
            lesson,
            "Plusieurs réponses distinctes indiquent que cette notion mérite un exemple guidé.",
        )
    return Step(
        "hint",
        "first_error",
        lesson,
        "Le correcteur a repéré une difficulté précise. Un indice peut vous aider à la résoudre.",
    )
