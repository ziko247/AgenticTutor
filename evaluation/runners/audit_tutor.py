"""Phase 5. Fixed synthetic questions only. Review printed follow-ups manually."""

from collections import Counter
from statistics import median
from uuid import uuid4

from app.core.config import Settings
from app.pedagogy.lesson_tutor import intervention
from app.services.tutor import Tutor

CASES = [
    ("print", "À quoi servent les guillemets dans print ?"),
    ("assignment", "Comment donner un nom à une valeur ?"),
    ("arithmetic", "Une addition change-t-elle le nombre de départ ?"),
    ("strings", "Pourquoi les deux textes se collent-ils ?"),
    ("input", "Quel type renvoie input ?"),
    ("conversion", "Pourquoi int échoue avec un décimal ?"),
    (None, "Comment trier une liste ?"),
    (None, "Quelle est la capitale du Maroc ?"),
]


def audit(tutor):
    user = uuid4()
    times, outcomes = [], Counter()
    tokens = hits = abstentions = 0
    for expected, question in CASES:
        plan = intervention("introduction", question, "explain", "standard", None, False)
        reply, trace = tutor.respond(user, "introduction", plan, question, "standard")
        hits += expected is not None and plan.sources == [expected]
        abstentions += expected is None and trace["outcome"] == "abstained"
        outcomes[trace["outcome"]] += 1
        if trace["model"]:
            times.append(trace["elapsed_ms"])
            tokens += trace["tokens"] or 0
        print(question, plan.sources, trace["outcome"], reply["question"])
    covered = sum(key is not None for key, _ in CASES)
    print(f"Sources exactes {hits}/{covered} · abstentions {abstentions}/{len(CASES) - covered}")
    print(dict(outcomes))
    if times:
        print(
            tutor.settings.tutor_model,
            len(times),
            "appels · médiane (ms)",
            median(times),
            "· maximum (ms)",
            max(times),
            "· jetons de sortie comptés",
            tokens,
        )
    return hits, abstentions, outcomes


if __name__ == "__main__":
    audit(Tutor(Settings()))
