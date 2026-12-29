import pytest

from app.orchestration.training import train
from app.pedagogy.assessment import EXAM, questions
from app.pedagogy.training import Submission, training_item
from app.repositories.assessment import latest
from app.repositories.lessons import can_access, load_progress

pytestmark = pytest.mark.integration


def submit(database, user, state, value):
    task = state["exam"].get("question") or state["item"]
    body = Submission(
        version=state["version"], sequence=state["sequence"], item=task["id"], answer=value
    )
    return train(database, user, body)


def test_strict_pass_after_remediation(database, students):
    user, other = students[1], students[0]

    def read():
        return train(database, user, None)

    def practice():
        state = read()
        task = training_item(state["item"]["id"])
        return submit(database, user, state, task.answer)

    assert not can_access(database, user, "assignment")
    for _ in range(8):
        assert train(database, user, None, read()["sequence"]) is None
        practice()
    ready = read()
    assert ready["first_correct"] == ready["first_count"] == 8
    for series in (1, 2, 3):
        current = train(database, user, None, read()["sequence"])
        assert current["exam"]["series"] == series
        assert current["item"] is None
        assert not can_access(database, user, "print", assistance=True)
        with database.transaction_for(other) as conn:
            assert latest(conn, user, EXAM.version) is None
        assert train(database, user, None, current["sequence"]) is None
        assert submit(database, user, ready, "test") is None
        for i, task in enumerate(questions(series)):
            assert current == read()
            assert current["exam"]["position"] == i + 1
            assert set(current["exam"]["question"]) == {
                "id",
                "starter",
                "prompt",
                "options",
                "format",
            }
            assert "score" not in current["exam"]
            if not task.options:
                assert submit(database, user, current, 0)["unsupported"]
                assert current == read()
            value = task.answer
            if i == 0:
                value = (value + 1) % 4
            if i == 1 and series < 3:
                value = "erreur"
            before = current
            current = submit(database, user, current, value)
            assert submit(database, user, before, value) is None
        if series < 3:
            assert current["exam"]["score"] == 3
            assert current["exam"]["status"] == "review"
            assert not can_access(database, user, "assignment")
            assert train(database, user, None, current["sequence"]) is None
            assert practice()["exam"]["status"] == "review"
            assert practice()["exam"]["status"] == "ready"
    assert read()["exam"]["score"] == 4
    assert read()["exam"]["status"] == "passed"
    assert can_access(database, user, "print", assistance=True)
    assert can_access(database, user, "assignment")
    assert not can_access(database, user, "arithmetic")
    assert not can_access(database, other, "assignment")
    assert load_progress(database, user)[0]["completed"]
    assert train(database, user, None, current["sequence"]) is None
