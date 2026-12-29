"""F08/F13. The two lesson namespaces and ownership remain independent in PostgreSQL."""

from datetime import UTC, datetime

import pytest

from app.orchestration.training import train
from app.pedagogy.training import BANK, BANKS, Submission, remaining
from app.repositories.training import load_attempts

pytestmark = pytest.mark.integration


def test_separate_attempts_and_quiz_pause(database, students):
    # Exercise the service independently of placement. HTTP admission is tested separately.
    user, other = students

    def read(lesson):
        return train(database, user, None, lesson=lesson)

    first = read("assignment")
    second = read("strings")
    task = BANKS["assignment"][first["item"]["id"]]
    submission = Submission(version=1, item=task.id, sequence=1, answer=task.answer)
    assert train(database, user, submission, lesson="strings") is None
    assert train(database, user, submission, lesson="assignment")["item"]["correct"]
    assert read("strings") == second
    assert train(database, other, None, lesson="assignment") == first
    for i in range(3):
        state = read("assignment")
        quiz = BANKS["assignment"][state["item"]["id"]]
        assert quiz.format == "quiz"
        wrong = Submission(
            version=1, item=quiz.id, sequence=state["sequence"], answer=(quiz.answer + 1) % 4
        )
        result = train(database, user, wrong, lesson="assignment")
        assert ("solution" in result["item"]) == (i == 2)
    assert read("assignment")["wait"] > 0 and not read("strings")["wait"]
    with database.transaction_for(user) as conn:
        rows = load_attempts(conn, user, BANK.version, "assignment")
        assert len(rows) == 4
        assert remaining(rows, datetime.now(UTC), BANKS["assignment"]) > 0
        assert not load_attempts(conn, user, BANK.version, "strings")
    with database.transaction_for(other) as conn:
        assert not load_attempts(conn, user, BANK.version, "assignment")
