"""F08–F10. Constrained, non-executing Python levels 2 and 3 exercises."""

import ast
import json
import re
from typing import Literal, get_args

from app.pedagogy.program_bank import ROOT, SLOTS, ProgramTask

AdvancedLesson = Literal[
    "parameters",
    "returns",
    "scope",
    "classes",
    "objects",
    "inheritance",
    "exceptions",
    "files",
    "modules",
]
IntermediateLesson = Literal[
    "compare",
    "branches",
    "logic",
    "forloop",
    "whileloop",
    "accumulate",
    "lists",
    "dicts",
    "comprehension",
]
LEVELS = {3: get_args(AdvancedLesson), 2: get_args(IntermediateLesson)}
LESSONS = {lesson: level for level, order in LEVELS.items() for lesson in order}


def load_bank(level, purpose):
    path = (
        f"content/exercises/python/level-{level}/templates.json"
        if purpose == "training"
        else f"evaluation/datasets/lesson-assessments/python/level-{level}/series.json"
    )
    data = json.loads((ROOT / path).read_bytes())
    if (
        data["purpose"] != purpose
        or data["version"] != 1
        or data["review"] not in ("pilot", "approved")
        or tuple(data["topics"]) != LEVELS[level]
    ):
        raise ValueError(f"Unexpected level {level} bank")
    return data


TEMPLATES = {
    lesson: variants
    for level in LEVELS
    for lesson, variants in load_bank(level, "training")["topics"].items()
}
EXAMS = {level: load_bank(level, "assessment") for level in LEVELS}
TOPICS = {t["focus"]: t["topic"] for variants in TEMPLATES.values() for t in variants}


def build(lesson, number, kind, level, *, exam_value=None, review_focus=None):
    variants = TEMPLATES[lesson]
    template = variants[("easy", "medium", "hard").index(level)]
    key = f"{lesson}-{number:03}"
    equivalent = f"{lesson}-{((number - 1) ^ 1) + 1:03}"
    n = number + 7
    if review_focus:
        template = next(t for t in variants if t["focus"] == review_focus)
        key = f"{lesson}-review-{review_focus}-{number}"
        n = 10000 + number
        equivalent = None
    if exam_value is not None:
        key = f"{lesson}-exam-{number:03}"
        template = EXAMS[LESSONS[lesson]]["topics"][lesson][(number - 1) % 5]
        n = exam_value
        equivalent = None
    values = {
        "n": n,
        "triple": n * 3,
        "double": n * 2,
        "twiceplus": (n + 1) * 2,
        "plus1": n + 1,
        "plus3": n + 3,
        "plus4": n + 4,
        "minus1": n - 1,
        "minus3": n - 3,
        "square": n * n,
        "squareplus": n * n + 1,
    }
    marked = template["code"].format(**values)
    hole = re.search(r"«([^»]+)»" if LESSONS[lesson] == 2 else r"\[([^\]]+)\]", marked)
    if not hole and kind not in ("quiz", "read"):
        raise ValueError(key)
    token = hole[1] if hole else ""
    code = marked.replace(hole[0], token) if hole else marked
    output = template["output"].format(**values)
    options = None
    starter = marked.replace(hole[0], "___") if hole else code
    answer = code
    instruction = template.get("instruction", "").format(**values)
    if kind in ("read", "quiz"):
        starter = code
        prompt = "Qu’affiche ce programme ?"
        answer = output
        if kind == "quiz":
            options = [str(v) for v in (n, n + 1, n + 3, n * 2, 0) if str(v) != output][:3]
            answer = (number + LEVELS[LESSONS[lesson]].index(lesson) + number // 5) % 4
            options.insert(answer, output)
    elif kind == "complete":
        answer = token
        prompt = instruction + " Saisissez uniquement ce qui remplace `___`."
    elif kind == "debug":
        starter = marked.replace(hole[0], template["wrong"].format(**values))
        prompt = instruction + " Corrigez le programme en conservant sa structure."
    else:
        prompt = instruction + " Rendez le programme entier en remplaçant `___`."
        if kind == "scenario":
            prompt = f"Le résultat attendu est {output}. " + prompt
    context = template.get("context", "").format(**values)
    hints = (
        None
        if exam_value is not None
        else [f"Vérifiez {template['topic']}.", template["hint"].format(**values)]
    )
    return ProgramTask(
        key,
        kind,
        level,
        template["focus"],
        (context + " " + prompt).strip(),
        starter,
        options,
        answer,
        output,
        template.get("explanation", "").format(**values),
        hints,
        equivalent,
        (code,),
    )


def training_bank(lesson):
    tasks = {}
    for level, formats in SLOTS:
        for kind in formats:
            for _ in range(2):
                task = build(lesson, len(tasks) + 1, kind, level)
                tasks[task.id] = task
    return tasks


def exam_series(lesson, series):
    exam = EXAMS[LESSONS[lesson]]
    cycle, slot = divmod(series - 1, 2)
    return [
        build(lesson, (series - 1) * 5 + i, kind, level, exam_value=value + 100 * cycle)
        for i, ((level, kind), value) in enumerate(
            zip(exam["formats"], exam["series"][slot], strict=True), 1
        )
    ]


def grade_code(item, answer):
    """Match the requested edit. Neither the starter nor the answer is executed."""
    if item.format == "debug" and answer.strip() == item.starter:
        return False
    source = item.starter.replace("___", answer.strip()) if item.format == "complete" else answer
    try:
        tree = ast.parse(source)
        expected = ast.parse(item.solutions[0])
        if ast.dump(tree) == ast.dump(expected):
            return True
        # Unrelated imports and calls fall outside the stated editing task.
        allowed = {ast.dump(node.func) for node in ast.walk(expected) if isinstance(node, ast.Call)}
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)) and item.focus not in (
                "module",
                "aliasimport",
                "directimport",
            ):
                return None
            if isinstance(node, ast.Call) and ast.dump(node.func) not in allowed:
                return None
    except SyntaxError:
        return False
    except (ValueError, RecursionError, UnicodeError):
        return None
    return False
