import ast
import json

import pytest

from app.pedagogy.advanced import LESSONS, LEVELS, TEMPLATES
from app.pedagogy.assessment import questions
from app.pedagogy.program_bank import ROOT
from app.pedagogy.training import BANKS, FORMATS, grade, training_item


@pytest.mark.parametrize("level", LEVELS)
def test_course_order(level):
    course = json.loads((ROOT / f"content/curricula/python/level-{level}/course.json").read_bytes())
    lessons = [lesson for chapter in course["chapters"] for lesson in chapter["lessons"]]
    assert tuple(row["id"] for row in lessons) == LEVELS[level]
    for row in lessons:
        assert set(row["explanations"]) == {"guided", "standard", "concise"}
        ast.parse(row["example"]["code"])


@pytest.mark.parametrize("lesson", LESSONS)
def test_advanced_bank(lesson):
    bank = BANKS[lesson]
    assert len(bank) == 50
    assert {task.format for task in bank.values()} == set(FORMATS)
    targets = set()
    for item in bank.values():
        assert bank[item.equivalent].equivalent == item.id
        assert bank[item.equivalent].focus == item.focus
        assert len(item.hints) == 2
        targets.add(item.solutions[0])
    assert len(targets) == 50
    tasks = list(bank.values())
    for series in (1, 2, 3):
        exam = questions(series, lesson)
        assert len(exam) == 5
        for item in exam:
            assert item.solutions[0] not in targets
            targets.add(item.solutions[0])
            assert item.hints is None
        tasks.extend(exam)
    for variant in TEMPLATES[lesson]:
        key = f"{lesson}-review-{variant['focus']}-101"
        review = training_item(key)
        assert review.id == key
        tasks.append(review)
    for task in tasks:
        ast.parse(task.solutions[0])
        assert grade(task, task.answer) is True
        assert len(str(task.answer)) <= 500
        if task.format == "quiz":
            assert len(set(task.options)) == 4
            assert task.options[task.answer] == task.output
            assert grade(task, (task.answer + 1) % 4) is False
        elif task.format == "debug":
            assert grade(task, task.starter) is False
        else:
            assert grade(task, "erreur") is not True


def test_constrained_edits():
    task = training_item("files-001")
    assert grade(task, task.answer.replace('"', "'")) is True
    assert grade(task, task.answer.replace('"r"', '"w"')) is False
    assert grade(task, 'exec("pass")') is None
    assert grade(task, "") is None
    assert grade(task, "def f(:") is False
    assert grade(training_item("parameters-001"), "print(24)") is False
