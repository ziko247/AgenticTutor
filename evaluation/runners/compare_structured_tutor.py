"""F05–F07. Comparaison locale de relances sur six demandes synthétiques."""

from statistics import median
from uuid import uuid4

from app.core.config import Settings
from app.pedagogy.structured_tutor import choose
from app.services.tutor import Tutor

QUESTIONS = [
    ("forloop", "Pourquoi la boucle ne visite-t-elle pas la borne finale ?"),
    ("parameters", "Quel argument est facultatif ?"),
    ("lists", "Comment choisir un indice ?"),
    ("exceptions", "Quand traite-t-on une erreur ?"),
    ("whileloop", "Quand la boucle se termine-t-elle ?"),
    ("objects", "Comment deux noms peuvent-ils désigner le même objet ?"),
]


def compare(model):
    tutor = Tutor(Settings(tutor_model=model, tutor_enabled=True))
    times = []
    accepted = 0
    for index, (lesson, question) in enumerate([QUESTIONS[0], *QUESTIONS]):
        plan = choose(lesson, question, "explain", "standard", None, 0)
        reply, trace = tutor.respond(uuid4(), lesson, plan, question, "standard")
        elapsed = trace["elapsed_ms"]
        outcome = trace["outcome"]
        print(lesson if index else "Préchauffage", outcome, elapsed, "ms", reply["question"])
        if outcome not in {"generated", "rejected"}:
            raise RuntimeError(f"Mesure interrompue pour {model} ({outcome})")
        if index:
            times.append(elapsed)
            accepted += outcome == "generated"
    print(model, "relances acceptées", accepted, "/", len(times), "médiane", median(times), "ms")


if __name__ == "__main__":
    for size in ("4b", "9b"):
        compare("qwen3.5:" + size)
