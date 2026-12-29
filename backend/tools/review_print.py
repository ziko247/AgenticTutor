"""Check both draft lots offline. The optional review sheet contains solutions."""

import argparse
from collections import Counter

from app.core.config import BACKEND_DIR
from app.pedagogy.exercise_bank import PrintBank

ROOT = BACKEND_DIR.parent
TRAINING = ROOT / "content/exercises/python/level-1/print.json"
ASSESSMENT = ROOT / "evaluation/datasets/lesson-assessments/python/level-1/print.json"
SHEET = ROOT / "evaluation/results/revue-print.md"
# Easy, medium, hard. Initial pilot quota, not a cap for future banks.
PLAN = {
    "quiz": (4, 4, 2),
    "read": (4, 4, 2),
    "complete": (3, 3, 2),
    "debug": (3, 3, 2),
    "write": (3, 4, 3),
    "scenario": (1, 2, 1),
}
FORMATS = {
    "quiz": "QCM",
    "read": "Lecture de code",
    "complete": "Compléter le code",
    "debug": "Corriger une erreur",
    "write": "Écrire une instruction",
    "scenario": "Mise en situation",
}
LEVELS = {"easy": "facile", "medium": "intermédiaire", "hard": "difficile"}
MISTAKES = {
    "call": "Nom de la fonction ou parenthèses incorrects",
    "delimiters": "Guillemets oubliés, dépareillés ou recopiés dans la sortie",
    "exact": "Majuscule, accent ou ponctuation modifiés",
    "spacing": "Espaces ajoutés ou oubliés",
    "literal": "Texte confondu avec une instruction, un nombre ou un calcul",
    "inner": "Confusion entre les délimiteurs et les signes à afficher",
}


def check_lots(training: PrintBank, assessment: PrintBank):
    if training.purpose != "training" or assessment.purpose != "assessment":
        raise ValueError("Lots inversés")
    counts = Counter((x.format, x.difficulty) for x in training.items)
    for kind, quotas in PLAN.items():
        for level, minimum in zip(("easy", "medium", "hard"), quotas, strict=True):
            if counts[kind, level] < minimum:
                raise ValueError(f"Quota non atteint pour {kind} / {level}")

    outputs, tasks = set(), set()
    for item in training.items + assessment.items:
        task = (item.prompt, item.starter)
        if item.output in outputs or task in tasks:
            raise ValueError(f"{item.id} : cible ou tâche déjà utilisée")
        outputs.add(item.output)
        tasks.add(task)

    if len(assessment.items) != 10:
        raise ValueError("Deux séries de cinq questions sont attendues")
    first, second = assessment.items[:5], assessment.items[5:]
    if {x.format for x in first} != {"quiz", "read", "complete", "debug", "write"}:
        raise ValueError("Formats incomplets en évaluation")
    for a, b in zip(first, second, strict=True):
        if (a.format, a.focus, a.difficulty) != (b.format, b.focus, b.difficulty):
            raise ValueError(f"{a.id} et {b.id} ne vérifient pas la même compétence")


def review_sheet(training, assessment):
    yield "# Relecture pédagogique · Afficher un message"
    yield "Document de travail avec corrigés. Réservé à la relecture."
    yield (
        "Vérifier la clarté, le niveau, les espaces, les deux aides et la variante. "
        "Pour chaque réserve, noter l’identifiant et la modification souhaitée."
    )
    for bank in (training, assessment):
        title = "Entraînement" if bank.purpose == "training" else "Évaluation réservée"
        yield f"## {title} · v{bank.version} ({bank.review})"
        for i, item in enumerate(bank.items):
            if bank.purpose == "assessment" and i in (0, 5):
                yield "### Série A" if i == 0 else "### Série B"
            yield (
                f"#### {item.id} · {FORMATS[item.format]} · {LEVELS[item.difficulty]} "
                f"· {item.seconds} s estimées"
            )
            yield f"Erreur à surveiller — {MISTAKES[item.focus]}."
            yield item.prompt
            if item.starter:
                yield f"```python\n{item.starter}\n```"
            if item.options:
                yield (
                    "```text\n"
                    + "\n".join(
                        f"{letter}. {option}"
                        for letter, option in zip("ABCD", item.options, strict=True)
                    )
                    + "\n```"
                )
            if item.hints:
                yield f"1. {item.hints[0]}\n2. {item.hints[1]}"
            answer = "ABCD"[item.answer] if item.options else item.answer
            yield f"Réponse de référence\n\n```text\n{answer}\n```"
            yield item.explanation
            if item.equivalent:
                yield f"Variante proposée : {item.equivalent}"
            yield "- [ ] Relu et accepté\n- [ ] À modifier"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet", action="store_true", help="Écrire la fiche de relecture locale")
    args = parser.parse_args()
    training, assessment = (
        PrintBank.model_validate_json(path.read_bytes()) for path in (TRAINING, ASSESSMENT)
    )
    check_lots(training, assessment)
    for bank in (training, assessment):
        print(f"{bank.purpose} v{bank.version} : {len(bank.items)} exercices, revue {bank.review}")
    if args.sheet:
        SHEET.parent.mkdir(parents=True, exist_ok=True)
        if SHEET.exists():
            parser.error(
                f"Fiche déjà présente. Renommez-la pour conserver les annotations : {SHEET}"
            )
        with SHEET.open("x", encoding="utf-8") as file:
            file.write("\n\n".join(review_sheet(training, assessment)) + "\n")
        print(SHEET)


if __name__ == "__main__":
    main()
