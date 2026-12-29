"""F08–F10. Three tries per training task, independently of lesson completion."""

import ast
from datetime import datetime, timedelta
from itertools import zip_longest
from math import ceil
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.core.config import BACKEND_DIR
from app.pedagogy import advanced
from app.pedagogy.exercise_bank import Exercise, PrintBank, printed_text
from app.pedagogy.program_bank import FOCI, ProgramTask, build, program_grade, training_bank
from app.pedagogy.training_selection import TOPICS, observe, select

BANK = PrintBank.model_validate_json(
    (BACKEND_DIR.parent / "content/exercises/python/level-1/print.json").read_bytes()
)
if BANK.purpose != "training" or BANK.review not in {"pilot", "approved"}:
    raise ValueError("Only the selected training pilot may be served")
# Stable tie-breaker only. The student's history determines the difficulty and format.
FORMATS = ("write", "quiz", "read", "complete", "debug", "scenario")


def rotation():
    for difficulty in ("easy", "medium", "hard"):
        groups = {kind: [] for kind in FORMATS}
        for item in BANK.items:
            if item.difficulty == difficulty:
                groups[item.format].append(item)
        for group in zip_longest(*groups.values()):
            yield from (item for item in group if item is not None)


ITEMS = {item.id: item for item in rotation()}
BANKS = {
    "print": ITEMS,
    **{lesson: training_bank(lesson) for lesson in FOCI},
    **{lesson: advanced.training_bank(lesson) for lesson in advanced.LESSONS},
}
COOLDOWN = timedelta(minutes=15)


class Submission(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: int = Field(gt=0)
    item: str = Field(max_length=40)
    sequence: int = Field(ge=1, le=2147483647)
    answer: (
        Annotated[str, Field(max_length=500, pattern=r"^[^\x00]*$")]
        | Annotated[int, Field(ge=0, le=3)]
    )


def grade(item: Exercise | ProgramTask, answer: str | int) -> bool | None:
    """None means no reliable verdict, so do not charge an attempt."""
    if item.format == "quiz":
        if type(answer) is not int or not 0 <= answer < 4:
            return None
        return answer == item.answer
    if not isinstance(answer, str) or not answer.strip():
        return None
    if item.format == "read":
        return answer == item.output
    if isinstance(item, ProgramTask):
        if item.id.split("-")[0] in advanced.LESSONS:
            return advanced.grade_code(item, answer)
        return program_grade(item, answer)
    if item.format == "complete" and item.starter.startswith("___") and answer.isidentifier():
        return answer == item.answer
    code = item.starter.replace("___", answer) if item.format == "complete" else answer
    output = printed_text(code)
    if output is not None:
        return output == item.output
    try:
        statements = ast.parse(code).body
    except SyntaxError:
        return False
    except (ValueError, RecursionError, UnicodeError):
        return None
    # Missing call, misspelt print, missing quotes and nested print are teachable errors.
    match statements:
        case [ast.Expr(value=ast.Name() | ast.Constant())]:
            return False
        case [ast.Expr(value=ast.Call(func=ast.Name(id=name), args=args, keywords=[]))]:
            if name.lower() == "print" and all(
                isinstance(a, (ast.Name, ast.Constant))
                or (
                    isinstance(a, ast.Call)
                    and isinstance(a.func, ast.Name)
                    and a.func.id == "print"
                )
                for a in args
            ):
                return False
    return None


def remaining(history: list[dict], now: datetime, items=ITEMS) -> int:
    for row in reversed(history):
        if (
            row["item"] in items
            and items[row["item"]].format == "quiz"
            and row["assistance"] == "solution"
        ):
            return max(0, ceil((row["created_at"] + COOLDOWN - now).total_seconds()))
    return 0


def training_item(key):
    lesson = key.split("-")[0]
    if key in BANKS[lesson]:
        return BANKS[lesson][key]
    _, _, focus, number = key.split("-")
    if lesson in advanced.LESSONS:
        return advanced.build(lesson, int(number), "write", "easy", review_focus=focus)
    if lesson != "print":
        return build(lesson, int(number), "write", "easy", focus, review=True)
    output = {
        "inner": f'Page "{number}"',
        "literal": f"{number} + 1",
        "spacing": f"Rang  {number}",
        "call": f"Billet {number}",
        "delimiters": f"Case{number}",
        "exact": f"Bravo {number} !",
    }[focus]
    return ITEMS["print-037"].model_copy(
        update={
            "id": key,
            "focus": focus,
            "output": output,
            "answer": f"print({output!r})",
            "prompt": f"Affichez exactement `{output}` avec une instruction print.",
            "hints": [
                f"Vérifiez {TOPICS[focus]}.",
                "Entourez le message d’apostrophes dans print(…).",
            ],
            "explanation": "Les apostrophes délimitent le texte. Les signes à l’intérieur restent visibles.",
            "equivalent": None,
        }
    )


def view(
    history: list[dict],
    now: datetime,
    submitted: Exercise | ProgramTask | None = None,
    review_focus=None,
    lesson="print",
) -> dict:
    """Explicit allowlist. Never serialize an Exercise or send future hints to the browser."""
    bank = BANKS[lesson]
    wait = remaining(history, now, bank)
    items = bank | {r["item"]: training_item(r["item"]) for r in history if r["item"] not in bank}
    recommended, plan = select(items, history, wait, review_focus)
    if recommended is None and not wait and (not plan["ready"] or review_focus):
        state = observe(items, history)
        focus = review_focus or next(
            (k for k, v in state.errors.items() if v >= 2),
            state.focus or next(iter(bank.values())).focus,
        )
        recommended = training_item(f"{lesson}-review-{focus}-{len(history) + 1}")
        plan.update(
            reason="review",
            message=f"Reprenons {TOPICS[focus]} avec une nouvelle valeur.",
            review=True,
        )
    item = submitted or recommended
    closed = [r for r in history if r["correct"] or r["assistance"] == "solution"]
    result = {
        "version": BANK.version,
        "sequence": len(history) + 1,
        "completed": len(closed),
        "solved": sum(r["correct"] for r in closed),
        "has_next": recommended is not None,
        "first_correct": sum(r["correct"] and r["attempt"] == 1 for r in history),
        "first_count": sum(r["attempt"] == 1 for r in history),
        "wait": wait,
        "plan": plan,
        "item": None,
    }
    if item is None:
        return result
    attempts = [r for r in history if r["item"] == item.id]
    last = attempts[-1] if attempts else None
    done = bool(last and (last["correct"] or last["assistance"] == "solution"))
    result["item"] = {
        "id": item.id,
        "format": item.format,
        "difficulty": item.difficulty,
        "prompt": item.prompt,
        "starter": item.starter,
        "options": item.options,
        "tries": len(attempts),
        "previous": last["answer"] if last else None,
        "done": done,
        "correct": last["correct"] if last else None,
        "hints": item.hints[: min(len(attempts), 2)],
    }
    if done:
        result["item"]["solution"] = item.options[item.answer] if item.options else item.answer
        result["item"]["explanation"] = item.explanation
    return result
