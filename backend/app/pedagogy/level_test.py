"""F03, F10. Final tests use a separate corpus and never call the tutor."""

import json
from datetime import timedelta

from app.core.config import BACKEND_DIR
from app.pedagogy.advanced import LEVELS
from app.pedagogy.python_lessons import QUIZ_ANSWERS

ORDER = {1: tuple(QUIZ_ANSWERS), **LEVELS}
PASS = 8
LIMIT = 3
WINDOW = timedelta(hours=24)
BANK = json.loads(
    (BACKEND_DIR.parent / "evaluation/datasets/level-tests/python/v1.json").read_bytes()
)
if (
    BANK["purpose"] != "level_test"
    or BANK["version"] != 1
    or BANK["review"] not in ("pilot", "approved")
    or [len(q) for q in BANK["levels"]] != [10, 10, 10]
):
    raise ValueError("Unexpected level test bank")


def questions(level, series):
    items = []
    for i, template in enumerate(BANK["levels"][level - 1]):
        n = 12 + i + 10 * (series - 1)
        values = {
            "n": n,
            "small": n - 1,
            "plus": n + 2,
            "three": n + 3,
            "sum": n + 9,
            "cost": 2 * n + 1,
            "double": 2 * n,
            "twice3": 2 * n + 3,
            "square": n * n,
        }
        items.append({key: value.format(**values) for key, value in template.items()})
    start = 3 * (series - 1) % 10
    return items[start:] + items[:start]


def evaluate(level, series, answers):
    missed = [
        task["topic"]
        for task, answer in zip(questions(level, series), answers, strict=True)
        if answer.strip() != task["answer"]
    ]
    return 10 - len(missed), list(dict.fromkeys(missed))


def availability(submitted, now):
    recent = sorted(t for t in submitted if t > now - WINDOW)
    return max(0, LIMIT - len(recent)), recent[-LIMIT] + WINDOW if len(recent) >= LIMIT else None


def present(level, completed, latest, submitted, now):
    remaining, retry = availability(submitted, now)
    state = {
        "level": level,
        "completed": completed,
        "required": len(ORDER[level]),
        "remaining": remaining,
        "retry_at": retry,
        "threshold": PASS,
        "total": 10,
    }
    if latest and latest["score"] is not None:
        score, topics = evaluate(level, latest["series"], latest["answers"])
        state.update(score=score, topics=topics)
        if latest["score"] >= PASS:
            return {**state, "status": "passed", "next_level": level + 1 if level < 3 else None}
    if completed < len(ORDER[level]):
        return {**state, "status": "locked"}
    if latest and latest["score"] is None:
        index = len(latest["answers"])
        task = questions(level, latest["series"])[index]
        return {
            **state,
            "status": "active",
            "series": latest["series"],
            "position": index + 1,
            "question": {"prompt": task["prompt"], "code": task["code"]},
        }
    return {
        **state,
        "status": "ready" if remaining else "cooldown",
        "series": latest["series"] + 1 if latest else 1,
    }
