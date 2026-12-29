from datetime import UTC, datetime

import pytest

from app.pedagogy.assessment import questions, results
from app.pedagogy.program_bank import FOCI
from app.pedagogy.training import BANKS, FORMATS, grade, training_item, view
from app.pedagogy.training_selection import select

NOW = datetime(2026, 12, 29, tzinfo=UTC)


@pytest.mark.parametrize("lesson", FOCI)
def test_lesson_bank(lesson):
    bank = BANKS[lesson]
    assert len(bank) == 50
    assert {item.format for item in bank.values()} == set(FORMATS)
    assert {item.focus for item in bank.values()} == set(FOCI[lesson])
    assert len({(t.prompt, t.starter) for t in bank.values()}) == len(bank)
    programs = {item.solutions[0] for item in bank.values()}
    for item in bank.values():
        assert grade(item, item.answer) is True, item.id
        assert len(set(item.hints)) == 2
        other = bank[item.equivalent]
        assert (
            other.id != item.id
            and other.focus == item.focus
            and other.difficulty == item.difficulty
        )
        if item.format == "debug":
            assert grade(item, item.starter) is False, item.id
        if item.options:
            assert item.options[item.answer] == item.output
    for series in range(1, 5):
        tasks = questions(series, lesson)
        assert len(tasks) == 5
        assert results(series, [t.answer for t in tasks], lesson) == (5, [])
        for task in tasks:
            assert not task.hints and not task.equivalent
            assert task.solutions[0] not in programs
            programs.add(task.solutions[0])


@pytest.mark.parametrize("lesson", FOCI)
def test_full_route_and_review(lesson):
    history = []
    for i in range(50):
        state = view(history, NOW, lesson=lesson)
        assert state["plan"]["ready"] == (i >= 8)
        assert "solution" not in state["item"]
        key = state["item"]["id"]
        assert key not in {r["item"] for r in history}
        task = training_item(key)
        history.append(
            {
                "item": key,
                "attempt": 1,
                "correct": True,
                "answer": task.answer,
                "assistance": "none",
            }
        )
    assert view(history, NOW, lesson=lesson)["item"] is None
    for focus in FOCI[lesson]:
        key = view(history, NOW, lesson=lesson, review_focus=focus)["item"]["id"]
        extra = training_item(key)
        assert extra.focus == focus and grade(extra, extra.answer)


@pytest.mark.parametrize("lesson", FOCI)
def test_two_hints_then_equivalent(lesson):
    bank = BANKS[lesson]
    history = []
    first = select(bank, history, 0)[0]
    for i, help_level in enumerate(("hint_1", "hint_2", "solution"), 1):
        history.append(
            {
                "item": first.id,
                "attempt": i,
                "correct": False,
                "answer": "print(0)",
                "assistance": help_level,
            }
        )
        current = view(history, NOW, first, lesson=lesson)["item"]
        assert len(current["hints"]) == min(i, 2)
        assert ("solution" in current) == (i == 3)
    assert view(history, NOW, lesson=lesson)["item"]["id"] == first.equivalent


def test_structural_grading():
    assert grade(BANKS["assignment"]["assignment-001"], "billets=1\nprint(1)") is False
    assert grade(BANKS["arithmetic"]["arithmetic-001"], "arbres=11\nprint(5+arbres)")
    assert grade(BANKS["strings"]["strings-001"], 'ville="Fès"\nprint("Cap sur "+ville)')
    assert not grade(BANKS["strings"]["strings-001"], 'ville="Fès"\nprint("Cap sur"+ville)')
    assert not grade(BANKS["input"]["input-001"], 'couleur="bleu"\nprint("Code "+couleur)')
    conversion = BANKS["conversion"]["conversion-001"]
    assert grade(conversion, "perles=input()\nprint(5+int(perles))")
    assert grade(conversion, "perles=input()\nprint(perles+5)") is False
    assert grade(conversion, "perles=input()\nprint(46)") is False
    assert grade(conversion, "perles=input()\nprint(eval(perles))") is None
    assert grade(conversion, "import os") is None
