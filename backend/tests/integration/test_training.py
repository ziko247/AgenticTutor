import psycopg
import pytest

from app.orchestration.training import train
from app.pedagogy.training import BANK, Submission
from app.repositories.training import append_attempt, load_attempts

pytestmark = pytest.mark.integration


def attempt(view, answer):
    return Submission(
        item=view["item"]["id"], version=view["version"], sequence=view["sequence"], answer=answer
    )


def test_resume_retry_limit_and_isolation(database, students, admin):
    a, b = students
    start = train(database, a, None)
    assert start["item"]["tries"] == 0
    assert train(database, a, attempt(start, "print(input())"))["unsupported"]
    first = attempt(start, "print(Bienvenue)")
    result = train(database, a, first)
    assert result["item"]["tries"] == 1
    assert train(database, a, first) is None
    assert train(database, a, first.model_copy(update={"sequence": 2, "version": 999})) is None
    assert train(database, a, None) == result
    assert train(database, b, None) == start
    with database.transaction_for(b) as conn:
        assert load_attempts(conn, a, BANK.version) == []
    with pytest.raises(psycopg.errors.InsufficientPrivilege), database.transaction_for(b) as conn:
        append_attempt(conn, a, attempt(result, "print(x)"), 2, False, "hint_2")
    solved = train(database, a, attempt(result, "print('Bienvenue')"))
    assert solved["solved"] == 1
    quiz = train(database, a, None)
    assert quiz["item"]["format"] == "quiz"
    for i, option in enumerate((0, 2, 3), 1):
        quiz = train(database, a, attempt(quiz, option))
        assert quiz["item"]["tries"] == i
        assert ("solution" in quiz["item"]) == (i == 3)
    assert quiz["wait"] == 900
    assert train(database, a, attempt(quiz, 1)) is None
    resume = train(database, a, None)
    assert 0 < resume["wait"] <= 900
    assert resume["item"]["format"] != "quiz"
    forged = attempt(resume, 0).model_copy(update={"item": "print-002"})
    assert train(database, a, forged) is None
    assert train(database, a, None)["sequence"] == resume["sequence"]
    assert train(database, b, None) == start
    # Backdate only this fixture's events. Never change system time or the production duration.
    admin.execute(
        """UPDATE app_private.training_attempts SET created_at=created_at-interval '16 minutes'
           WHERE user_id=%s""",
        (a,),
    )
    after = train(database, a, None)
    assert after["wait"] == 0
    assert after["item"]["id"] == "print-011"
    with database.transaction_for(a) as conn:
        rows = load_attempts(conn, a, BANK.version)
    assert [row["assistance"] for row in rows] == ["hint_1", "none", "hint_1", "hint_2", "solution"]
