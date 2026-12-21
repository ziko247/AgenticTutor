"""F06/F07. Recent events arrive newest first. A draft is never an observation."""

import json

from app.core.config import BACKEND_DIR
from app.pedagogy.python_lessons import code_fingerprint

ITEMS = json.loads(
    (BACKEND_DIR.parent / "content/curricula/python/level-1/practice.json").read_text("utf-8")
)["items"]

TOPICS = {
    "missing_quotes": "print",
    "missing_print": "print",
    "literal": "print",
    "assignment": "assignment",
    "variable": "assignment",
    "quoted_name": "assignment",
    "initial_value": "assignment",
    "operands": "arithmetic",
    "prefix": "strings",
    "missing_input": "input",
    "integer_operand": "arithmetic",
    "missing_conversion": "conversion",
}


def topic(lesson, reason):
    if reason == "addition":
        return "strings" if lesson in ("strings", "input") else "arithmetic"
    return TOPICS.get(reason, lesson)


def identifiable(lesson, reason):
    # Only a problem with the target skill can lower its estimated mastery.
    return reason == "correct" or (
        reason in {*TOPICS, "addition"} and topic(lesson, reason) == lesson
    )


def observed(row, events):
    checks = [e for e in events if e["kind"] == "check"]
    if (
        not row["checked"]
        or not checks
        or checks[0]["fingerprint"] != code_fingerprint(row["code"])
    ):
        return None, 0
    reason = checks[0]["reason"]
    if reason in ("incorrect", "unsupported", "partial"):
        return None, 0
    distinct = set()
    for check in checks:
        if check["reason"] != reason:
            break
        distinct.add(check["fingerprint"])
    return reason, len(distinct)


def assistance(event):
    return event["kind"] == "solution" or (
        event["kind"] == "help" and event["outcome"] != "abstained"
    )


def success_window(events):
    """First successful check in the current streak and prior episode boundary."""
    first = previous = 0
    failed = False
    for event in events:
        if event["kind"] != "check":
            continue
        if event["reason"] != "correct":
            failed = True
        elif failed:
            previous = event["id"]
            break
        else:
            first = event["id"]
    return first, previous


def recommend(row, events):
    reason, count = observed(row, events)
    if not reason:
        return None
    lesson = row["lesson"]
    supported = False
    checks = [e for e in events if e["kind"] == "check"]
    if reason == "correct":
        # Consecutive checks of a correct answer keep the same follow-up.
        first, previous = success_window(events)
        supported = any(
            previous < e["id"] < first and (assistance(e) or e["kind"] == "practice")
            for e in events
        )
        initial_quiz = next((e for e in reversed(events) if e["kind"] == "quiz"), None)
        corrected = any(
            e["id"] < first and e["reason"] != "correct" and identifiable(lesson, e["reason"])
            for e in checks
        ) or (initial_quiz and initial_quiz["reason"] == "incorrect")
        if not supported and not corrected:
            return None
        key = lesson
        indices = [1, 2]
    else:
        if count < 2:
            return None
        boundary = next((e["id"] for e in checks if e["reason"] != reason), 0)
        example = any(
            e["id"] > boundary and e["kind"] == "help" and e["action"] == "example" for e in events
        )
        if count < 3 and not example:
            return {
                "mode": "example",
                "message": "Cette difficulté revient. Demandez un autre exemple au tuteur.",
            }
        key = topic(lesson, reason)
        indices = [0]

    # A given prediction counts once per lesson, even after refresh or resubmission.
    for index in indices:
        item = f"v1-{key}-{index}"
        done = next((e for e in events if e["item"] == item), None)
        if not done:
            code, _, *value = ITEMS[key][index]
            return {
                "mode": "transfer" if index else "review",
                "item": item,
                "code": code,
                "input": value[0] if value else None,
                "message": [
                    "Reprenons une étape avant de revenir à votre code.",
                    "Vous avez réussi avec de l’aide. Essayez ce nouveau cas sans indice."
                    if reason == "correct" and supported
                    else "Vérifiez votre raisonnement sur un nouveau cas, sans indice.",
                    "Le premier résultat est incorrect. Essayez un autre cas.",
                ][index],
            }
        if done["outcome"] == "correct":
            return {
                "mode": "done",
                "message": "Exact ! Revenez à votre code pour appliquer cette idée."
                if not index
                else "Exact ! Vous avez réussi ce nouveau cas. Poursuivez la leçon.",
            }
    return {
        "mode": "retry",
        "message": "Résultat incorrect. Relisez l’explication, puis revenez à votre programme.",
    }


def grade(item, answer):
    _, key, index = item.split("-")
    return answer.strip() == ITEMS[key][int(index)][1]
