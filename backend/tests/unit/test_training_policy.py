from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from app.pedagogy.training import ITEMS, Submission, grade, remaining, view
from app.pedagogy.training_selection import difficulty_focus, observe, select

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


def choose(history, wait):
    return select(ITEMS, history, wait)[0]


def test_all_tasks_and_solutions():
    history = []
    assert len(ITEMS) == 50
    seen = set()
    for i in range(50):
        item = choose(history, 0)
        assert item.id not in seen
        seen.add(item.id)
        if i <= 8:
            assert view(history, NOW)["plan"]["ready"] == (i == 8)
        assert grade(item, item.answer) is True
        assert grade(item, (item.answer + 1) % 4 if item.options else "erreur") is False
        history.append(event(item, 1, True))
    assert choose(history, 0) is None
    assert view(history, NOW)["solved"] == 50
    assert view(history, NOW)["plan"]["reason"] == "exhausted"


def test_disclosure_and_variant():
    item = choose([], 0)
    history = []
    for i in range(3):
        assert choose(history, 0) is item
        current = view(history, NOW)["item"]
        assert current["hints"] == item.hints[:i]
        assert not {"answer", "output", "solution", "explanation", "equivalent"} & current.keys()
        history.append(event(item, i + 1))
    assert view(history, NOW, submitted=item)["item"]["solution"] == item.answer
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
    assert not select(ITEMS, history, 0)[1]["ready"]


def test_two_paths_and_recovery():
    first, quiz = ITEMS["print-037"], ITEMS["print-001"]
    clean = [event(first, 1, True), event(quiz, 1, True)]
    task, plan = select(ITEMS, clean, 0)
    assert (task.id, task.difficulty, plan["reason"]) == ("print-015", "medium", "challenge")
    assert observe(ITEMS, clean).probability == pytest.approx(0.94, abs=0.005)
    for _ in range(2):
        clean.append(event(choose(clean, 0), 1, True))
    assert choose(clean, 0).difficulty == "hard"

    assisted = [event(first, 1) | {"answer": "print(Bienvenue)"}]
    initial = observe(ITEMS, assisted)
    assisted.extend([event(first, 2), event(first, 3, True)])
    assert observe(ITEMS, assisted).probability == initial.probability
    assert observe(ITEMS, assisted).errors == {"delimiters": 1}
    assert not observe(ITEMS, assisted).independent_code
    assert select(ITEMS, assisted, 0)[1]["reason"] == "reinforce"
    assisted.extend([event(quiz, 1), event(quiz, 2, True)])
    task, plan = select(ITEMS, assisted, 0)
    assert (task.id, task.difficulty, plan["reason"]) == ("print-011", "easy", "review")
    assert plan["review"] and not plan["ready"]
    assert observe(ITEMS, assisted).probability == pytest.approx(0.14, abs=0.005)
    assisted.append(event(task, 1, True))
    assert not observe(ITEMS, assisted).errors
    assert not select(ITEMS, assisted, 0)[1]["review"]


def test_foundation_then_original_topic():
    history = []
    for key in ("print-016", "print-035"):
        item = ITEMS[key]
        history.extend([event(item, 1) | {"answer": "print(?)"}, event(item, 2, True)])
    foundation, plan = select(ITEMS, history, 0)
    assert plan["reason"] == "prerequisite" and plan["review"]
    assert (foundation.focus, foundation.difficulty) == ("delimiters", "easy")
    history.append(event(foundation, 1, True))
    assert choose(history, 0).focus == "inner"


def test_minimum_alone_is_not_enough():
    history = [event(t, 1, True) for t in ITEMS.values() if t.format == "read"][:8]
    task, plan = select(ITEMS, history, 0)
    assert not plan["ready"] and task.format != "read"
    history.extend(event(ITEMS[key], 1, True) for key in ("print-001", "print-021"))
    task, plan = select(ITEMS, history, 0)
    assert not plan["ready"] and plan["reason"] == "code"
    history.append(event(task, 1, True))
    assert select(ITEMS, history, 0)[1]["ready"]
    assert not select(ITEMS, history, 5)[1]["ready"]
    history.append(event(choose(history, 0), 1))
    assert not select(ITEMS, history, 0)[1]["ready"]


def test_visible_mistakes():
    item = ITEMS["print-037"]
    assert difficulty_focus(item, 'print("BIENVENUE")') == "exact"
    assert difficulty_focus(item, 'print("Bienvenue ")') == "spacing"
    assert difficulty_focus(item, "print(Bienvenue)") == "delimiters"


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
