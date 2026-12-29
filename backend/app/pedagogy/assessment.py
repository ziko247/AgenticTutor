"""F08/F10. Five independent answers, no result or hints until the last one."""

from app.core.config import BACKEND_DIR
from app.pedagogy import advanced
from app.pedagogy.exercise_bank import Exercise, PrintBank
from app.pedagogy.program_bank import ProgramTask, exam_series
from app.pedagogy.training import grade
from app.pedagogy.training_selection import TOPICS

EXAM = PrintBank.model_validate_json(
    (
        BACKEND_DIR.parent / "evaluation/datasets/lesson-assessments/python/level-1/print.json"
    ).read_bytes()
)
if (
    EXAM.purpose != "assessment"
    or EXAM.review not in {"pilot", "approved"}
    or len(EXAM.items) != 10
):
    raise ValueError("Expected two pilot assessments")
PASS = 4


def questions(series: int, lesson="print") -> list[Exercise] | list[ProgramTask]:
    """A and B are fixed. Reuse their structure with fresh literals after B."""
    if lesson in advanced.LESSONS:
        return advanced.exam_series(lesson, series)
    if lesson != "print":
        return exam_series(lesson, series)
    start = (series - 1) % 2 * 5
    tasks = EXAM.items[start : start + 5]
    if series <= 2:
        return tasks
    # Replace literals consistently in the prompt, starter, options and grading key.
    word = f"Module{series}"
    number = f"000{series}"
    replacements = (
        [
            ("Grenade", word),
            ("Rang  6", f"Rang  {series + 10}"),
            ("009", number),
            ("En ligne", f"Poste {series}"),
            ("Retour", f"Page {series}"),
        ]
        if start == 0
        else [
            ("Sable", word),
            ("Zone  5", f"Zone  {series + 10}"),
            ("016", number),
            ("Hors ligne", f"Canal {series}"),
            ("Options", f"Mode {series}"),
        ]
    )
    result = []
    for task, (old, new) in zip(tasks, replacements, strict=True):
        data = task.model_dump()
        for key in ("prompt", "starter", "answer", "output", "explanation"):
            if isinstance(data[key], str):
                data[key] = data[key].replace(old, new)
        if task.options:
            options = [s.replace(old, new).replace(old.lower(), new.lower()) for s in task.options]
            shift = series % 4
            data["options"] = options[shift:] + options[:shift]
            data["answer"] = (task.answer - shift) % 4
        result.append(Exercise.model_validate(data))
    return result


def results(series, answers, lesson="print"):
    tasks = questions(series, lesson)
    missed = [
        task.focus for task, answer in zip(tasks, answers, strict=True) if not grade(task, answer)
    ]
    return 5 - len(missed), missed


def assessment_state(row, plan, sequence, lesson="print"):
    if row is None:
        return {"status": "ready" if plan["ready"] else "locked", "series": 1}
    series, score = row["series"], row["score"]
    if score is None:
        index = len(row["answers"])
        task = questions(series, lesson)[index]
        return {
            "status": "active",
            "series": series,
            "position": index + 1,
            "question": {
                k: getattr(task, k) for k in ("id", "prompt", "format", "starter", "options")
            },
        }
    _, missed = results(series, row["answers"], lesson)
    if score >= PASS:
        status = "passed"
    else:
        status = "ready" if plan["ready"] and sequence >= row["training_sequence"] + 2 else "review"
    return {
        "status": status,
        "series": series + (status == "ready"),
        "score": score,
        "topics": [TOPICS[key] for key in missed],
    }
