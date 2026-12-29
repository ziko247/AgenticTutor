import pytest

from app.orchestration.training import train
from app.pedagogy.advanced import LEVELS
from app.pedagogy.assessment import questions
from app.pedagogy.training import Submission, training_item
from app.repositories.lessons import can_access, load_advanced_progress

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("level", LEVELS)
def test_nine_lessons(database, students, level):
    order = LEVELS[level]
    user, other = students
    for i, lesson in enumerate(order):
        assert can_access(database, user, lesson)
        if i + 1 < len(order):
            assert not can_access(database, user, order[i + 1])
        for _ in range(8):
            state = train(database, user, None, lesson=lesson)
            assert state["exam"]["status"] == "locked"
            item = training_item(state["item"]["id"])
            submission = Submission(
                version=state["version"],
                sequence=state["sequence"],
                item=item.id,
                answer=item.answer,
            )
            state = train(database, user, submission, lesson=lesson)
            assert state["item"]["correct"]
        assert state["exam"]["status"] == "ready"
        state = train(database, user, None, state["sequence"], lesson)
        assert not can_access(database, user, lesson, assistance=True)
        assert can_access(database, user, "print", assistance=True)
        for task in questions(1, lesson):
            assert state["exam"]["question"]["id"] == task.id
            assert state["item"] is None
            assert "answer" not in state["exam"]["question"]
            body = Submission(
                version=state["version"],
                sequence=state["sequence"],
                item=task.id,
                answer=task.answer,
            )
            train(database, user, body, lesson=lesson)
            state = train(database, user, None, lesson=lesson)
        assert state["exam"]["status"] == "passed"
        report = load_advanced_progress(database, user, level)
        assert report["training"][lesson] == {"correct": 8, "total": 8, "score": 5}
        assert sum(row["completed"] for row in report["progress"]) == i + 1
    assert not load_advanced_progress(database, other, level)["progress"]
    assert not can_access(database, user, "assignment")
    assert not can_access(database, other, order[1])
