from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from app.pedagogy.training import ITEMS, ORDER, Submission, choose, grade, remaining, view

NOW = datetime(2026, 12, 29, tzinfo=UTC)


def event(item, attempt, correct=False):
    return {
        "item": item.id,
        "attempt": attempt,
        "created_at": NOW,
        "assistance": "none" if correct else ("hint_1", "hint_2", "solution")[attempt - 1],
        "answer": item.answer if correct else (0 if item.options else "erreur"),
        "correct": correct,
    }


def test_all_tasks_and_solutions():
    history = []
    assert len(ORDER) == len(ITEMS) == 50
    for key in ORDER:
        item = choose(history, 0)
        assert item.id == key
        assert grade(item, item.answer) is True
        assert grade(item, (item.answer + 1) % 4 if item.options else "erreur") is False
        history.append(event(item, 1, True))
    assert choose(history, 0) is None
    assert view(None, history, NOW)["solved"] == 50


def test_disclosure_and_variant():
    item = choose([], 0)
    history = []
    for i in range(3):
        assert choose(history, 0) is item
        current = view(item, history, NOW)["item"]
        assert current["hints"] == item.hints[:i]
        assert not {"answer", "output", "solution", "explanation", "equivalent"} & current.keys()
        history.append(event(item, i + 1))
    assert view(item, history, NOW)["item"]["solution"] == item.answer
    assert choose(history, 0).id == item.equivalent


def test_cooldown_boundary_and_reserved_replacement():
    quiz = ITEMS["print-001"]
    history = [event(quiz, i) for i in (1, 2, 3)]
    assert remaining(history, NOW) == 900
    assert remaining(history, NOW + timedelta(seconds=899.9)) == 1
    assert remaining(history, NOW + timedelta(minutes=15)) == 0
    assert choose(history, 0).id == quiz.equivalent
    while item := choose(history, 1):
        assert item.format != "quiz" and item.id != quiz.equivalent
        history.append(event(item, 1, True))
    assert choose(history, 0).id == quiz.equivalent


def test_retry_priority_and_exhaustion():
    history = []
    for _ in ITEMS:
        item = choose(history, 0)
        history.extend(event(item, i) for i in (1, 2, 3))
    assert choose(history, 0) is None


@pytest.mark.parametrize(
    "value", ["", "   ", "print(x + y)", "print(input())", "print('x');exit()", 0]
)
def test_ungraded(value):
    assert grade(ITEMS["print-037"], value) is None


@pytest.mark.parametrize("answer", [True, -1, 4, "\x00", "é" * 501, ["test"]])
def test_invalid_submission(answer):
    with pytest.raises(ValidationError):
        Submission(item="print-001", version=1, sequence=1, answer=answer)


def test_exact_whitespace_and_alternate_delimiters():
    assert grade(ITEMS["print-025"], " 12 ") is True
    assert grade(ITEMS["print-025"], "12") is False
    assert grade(ITEMS["print-022"], "'Pluie'") is True
    assert grade(ITEMS["print-037"], "print('Bienvenue'") is False
