"""F08–F10. Three tries per training task, independently of lesson completion."""

import ast
from datetime import datetime, timedelta
from itertools import zip_longest
from math import ceil
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.core.config import BACKEND_DIR
from app.pedagogy.exercise_bank import Exercise, PrintBank, printed_text

BANK = PrintBank.model_validate_json(
    (BACKEND_DIR.parent / "content/exercises/python/level-1/print.json").read_bytes()
)
if BANK.purpose != "training" or BANK.review not in {"pilot", "approved"}:
    raise ValueError("Only the selected training pilot may be served")
ITEMS = {item.id: item for item in BANK.items}
# Fixed rotation until phase 8. Start with a program, then a quiz, across all six formats.
FORMATS = ("write", "quiz", "read", "complete", "debug", "scenario")


def rotation():
    for difficulty in ("easy", "medium", "hard"):
        groups = {kind: [] for kind in FORMATS}
        for item in BANK.items:
            if item.difficulty == difficulty:
                groups[item.format].append(item.id)
        for group in zip_longest(*groups.values()):
            yield from (key for key in group if key is not None)


ORDER = tuple(rotation())
COOLDOWN = timedelta(minutes=15)


class Submission(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: int = Field(gt=0)
    item: str = Field(max_length=40)
    sequence: int = Field(ge=1, le=3 * len(ITEMS))
    answer: (
        Annotated[str, Field(max_length=500, pattern=r"^[^\x00]*$")]
        | Annotated[int, Field(ge=0, le=3)]
    )


def grade(item: Exercise, answer: str | int) -> bool | None:
    """None means no reliable verdict, so do not charge an attempt."""
    if item.format == "quiz":
        if type(answer) is not int or not 0 <= answer < 4:
            return None
        return answer == item.answer
    if not isinstance(answer, str) or not answer.strip():
        return None
    if item.format == "read":
        return answer == item.output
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


def remaining(history: list[dict], now: datetime) -> int:
    for row in reversed(history):
        if ITEMS[row["item"]].format == "quiz" and row["assistance"] == "solution":
            return max(0, ceil((row["created_at"] + COOLDOWN - now).total_seconds()))
    return 0


def choose(history: list[dict], wait: int) -> Exercise | None:
    if history and history[-1]["assistance"] in ("hint_1", "hint_2"):
        return ITEMS[history[-1]["item"]]
    seen = {row["item"] for row in history}
    available = {key for key in ORDER if key not in seen}
    for row in reversed(history):
        if row["assistance"] != "solution":
            continue
        failed = ITEMS[row["item"]]
        variant = failed.equivalent
        if wait and failed.format == "quiz":
            # Reserve the replacement for after the timeout, even if it is free text.
            available.discard(variant)
            continue
        if variant in available and not (wait and ITEMS[variant].format == "quiz"):
            return ITEMS[variant]
    return next(
        (ITEMS[k] for k in ORDER if k in available and not (wait and ITEMS[k].format == "quiz")),
        None,
    )


def view(item: Exercise | None, history: list[dict], now: datetime) -> dict:
    """Explicit allowlist. Never serialize an Exercise or send future hints to the browser."""
    closed = [r for r in history if r["correct"] or r["assistance"] == "solution"]
    result = {
        "version": BANK.version,
        "sequence": len(history) + 1,
        "completed": len(closed),
        "solved": sum(r["correct"] for r in closed),
        "total": len(ITEMS),
        "wait": remaining(history, now),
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
