from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.profile import identity
from app.main import create_app
from app.pedagogy.level_test import ORDER, availability, questions


def test_rolling_window():
    now = datetime.now(UTC)
    times = [now - timedelta(hours=h) for h in (23, 21, 17)]
    assert availability(times, now) == (0, now + timedelta(hours=1))
    assert availability(times, now + timedelta(hours=1)) == (1, None)


@pytest.mark.integration
def test_passage(database, students):
    user, other = students
    app = create_app()
    app.state.database = database
    app.dependency_overrides[identity] = lambda: user
    client = TestClient(app)
    url = "/api/v1/me/lessons/level-test"
    root = "/api/v1/diagnostic"
    row = client.post(
        root + "/attempts", json={"language": "python", "request_id": str(uuid4())}
    ).json()
    response = client.put(
        root + "/attempts/" + row["id"],
        json={
            "answers": {q["id"]: 0 for q in row["questions"][:6]},
            "step": 5,
            "revision": row["revision"],
            "complete": True,
        },
    )
    assert response.status_code == 200, response.text
    assert response.json()["current_level"] == 1

    def request(level, action="read", **extra):
        return client.post(url, json={"level": level, "action": action, **extra})

    def complete_lessons(level):
        with database.transaction_for(user) as conn:
            for lesson in ORDER[level]:
                conn.execute(
                    """INSERT INTO app_private.lesson_progress
                (user_id,lesson,code,checked,section,caret,revision,completed,exam_score)
                VALUES(%s,%s,'',false,'next',0,1,true,4)""",
                    (user, lesson),
                )

    assert request(1).json()["status"] == "locked"
    assert request(1, "start", series=1).status_code == 409
    assert request(2).status_code == 403
    assert request(1, score=10).status_code == 422

    def submit(level, series, correct):
        state = request(level, "start", series=series).json()
        assert state["status"] == "active"
        if level == 1:
            denied = client.post(
                "/api/v1/me/lessons/tutor",
                json={"lesson": "print", "revision": 1, "action": "hint"},
            )
            assert denied.status_code == 403
        assert request(level, "start", series=series).status_code == 409
        for i, task in enumerate(questions(level, series), 1):
            assert "score" not in state and "answer" not in state["question"]
            assert request(level).json() == state
            answer = task["answer"] if i <= correct else "?"
            state = request(level, "answer", series=series, position=i, answer=answer).json()
            if i == 1:
                assert (
                    request(level, "answer", series=series, position=i, answer=answer).status_code
                    == 409
                )
        assert state["score"] == correct
        return state

    complete_lessons(1)
    failed = submit(1, 1, 7)
    assert failed["status"] == "ready" and failed["remaining"] == 2 and failed["topics"]
    assert request(2).status_code == 403
    passed = submit(1, 2, 8)
    assert passed["next_level"] == 2
    assert request(1).status_code == 403
    current = client.get(root + "/current").json()
    assert current["placement_level"] == 1 and current["current_level"] == 2
    assert request(2).json()["remaining"] == 3
    complete_lessons(2)
    for series in (1, 2, 3):
        failed = submit(2, series, 5)
    assert failed["status"] == "cooldown" and failed["retry_at"]
    assert request(2, "start", series=4).status_code == 409
    with database.transaction_for(other) as conn:
        assert not conn.execute(
            "SELECT * FROM app_private.level_tests WHERE user_id=%s", (user,)
        ).fetchall()
    app.dependency_overrides[identity] = lambda: other
    assert request(2).status_code == 403
