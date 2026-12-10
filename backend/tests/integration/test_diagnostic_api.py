from datetime import date, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.profile import identity
from app.main import create_app

pytestmark = pytest.mark.integration


def test_legacy_python_resume_and_result(database, admin, students):
    owner, other = students
    # Before adaptive routing, attempts referenced the fixed v1 bank.
    attempt_id = admin.execute(
        """INSERT INTO app_private.diagnostic_attempts
           (user_id, questionnaire_id, client_request_id, create_payload_hash)
           SELECT %s, id, %s, %s FROM app_private.questionnaires
           WHERE language_code='python' AND version=1 RETURNING id""",
        (owner, uuid4(), "0" * 64),
    ).fetchone()[0]
    app = create_app()
    app.state.database = database
    app.dependency_overrides[identity] = lambda: owner
    client = TestClient(app)
    root = "/api/v1/diagnostic"
    url = f"{root}/attempts/{attempt_id}"
    try:
        original = client.get(root + "/current").json()
        questions = original["questions"]
        answers = {q["id"]: 0 for q in questions[:12]}
        answers["experience"] = 3
        saved = client.put(
            url, json={"revision": original["revision"], "step": 12, "answers": answers}
        )
        assert saved.status_code == 200, saved.text
        resumed = client.get(root + "/current").json()
        assert resumed["id"] == str(attempt_id) and resumed["step"] == 12
        assert resumed["answers"] == answers and resumed["questions"] == questions
        assert resumed["questionnaire_version"] == 1 and resumed["score"] is None
        answers.update({q["id"]: len(q["options"]) - 1 for q in questions[6:]})
        result = client.put(
            url,
            json={
                "revision": resumed["revision"],
                "step": 15,
                "answers": answers,
                "complete": True,
            },
        )
        assert result.status_code == 200, result.text
        assert result.json()["score"] == 0 and result.json()["placement_level"] is None
        assert client.get(root + "/latest-result").json() == result.json()
        app.dependency_overrides[identity] = lambda: other
        assert client.get(root + "/latest-result").json() is None
        assert client.get(root + "/current").json() is None
    finally:
        admin.execute("DELETE FROM app_private.diagnostic_attempts WHERE id=%s", (attempt_id,))


def test_python_five_common_five_adapted(database, students):
    app = create_app()
    app.state.database = database
    app.dependency_overrides[identity] = lambda: students[0]
    client = TestClient(app)
    root = "/api/v1/diagnostic"
    attempt = client.post(
        root + "/attempts", json={"language": "python", "request_id": str(uuid4())}
    ).json()
    url = root + "/attempts/" + attempt["id"]

    def save(answers):
        response = client.put(
            url, json={"answers": answers, "revision": attempt["revision"], "step": 1}
        )
        assert response.status_code == 200, response.text
        return response.json()

    context = {q["id"]: 0 for q in attempt["questions"][:6]}
    attempt = save({**context, "experience": 2})
    first = attempt["questions"]
    answers = {q["id"]: 0 for q in first}
    attempt = save({**answers, "experience": 2})
    attempt = save({**attempt["answers"], "experience": 3})
    second = attempt["questions"]
    assert len(first) == len(second) == 16
    assert first[:11] == second[:11]
    assert {q["id"] for q in first[11:]}.isdisjoint(q["id"] for q in second[11:])
    assert set(attempt["answers"]) == {q["id"] for q in first[:11]}
    assert client.get(root + "/current").json() == attempt
    attempt = save({**attempt["answers"], second[-1]["id"]: 1})
    attempt = save({**attempt["answers"], "experience": 1})
    assert attempt["questions"] == first
    assert second[-1]["id"] not in attempt["answers"]
    assert client.post(
        root + "/reset", json={"attempt_id": attempt["id"], "revision": attempt["revision"]}
    ).is_success


def test_attempt_lifecycle_and_isolation(database, students, admin):
    app = create_app()
    app.state.database = database
    app.dependency_overrides[identity] = lambda: students[0]
    client = TestClient(app)
    assert client.get("/api/v1/diagnostic/current").json() is None
    activity = "/api/v1/me/activity"
    mark = activity + "/python/python-1"
    latest = "/api/v1/diagnostic/latest-result"
    assert client.get(latest).json() is None
    assert client.put(mark).status_code == 409
    request_id = str(uuid4())
    response = client.post(
        "/api/v1/diagnostic/attempts", json={"language": "python", "request_id": request_id}
    )
    assert response.status_code == 200, response.text
    attempt = response.json()
    assert len(attempt["questions"]) == 16
    assert attempt["context_decision"] is None
    assert client.get("/api/v1/me/profile").json()["preferred_language"] == "python"
    assert (
        client.post(
            "/api/v1/diagnostic/attempts", json={"language": "python", "request_id": request_id}
        ).json()["id"]
        == attempt["id"]
    )
    answers = {q["id"]: i % len(q["options"]) for i, q in enumerate(attempt["questions"])}
    payload = {
        "revision": attempt["revision"],
        "step": 15,
        "review": True,
        "answers": answers,
        "complete": False,
    }
    saved = client.put("/api/v1/diagnostic/attempts/" + attempt["id"], json=payload)
    assert saved.status_code == 200, saved.text
    attempt = saved.json()
    assert attempt["answers"] == answers
    assert attempt.get("corrections", {}) == {}
    assert attempt["context_decision"] == "provisional_level_2"
    assert (
        client.put("/api/v1/diagnostic/attempts/" + attempt["id"], json=payload).status_code == 409
    )

    def answer_timestamps():
        return admin.execute(
            "SELECT question_id, answered_at FROM app_private.diagnostic_answers "
            "WHERE attempt_id=%s ORDER BY question_id",
            (attempt["id"],),
        ).fetchall()

    partial = dict(list(answers.items())[:2])
    partial[next(iter(partial))] = 1
    for selection in (partial, {}, answers):
        update = {**payload, "revision": attempt["revision"], "review": False, "answers": selection}
        response = client.put("/api/v1/diagnostic/attempts/" + attempt["id"], json=update)
        assert response.status_code == 200, response.text
        attempt = response.json()
        assert attempt["answers"] == selection

    before = answer_timestamps()
    payload.update(revision=attempt["revision"], review=False, step=14)
    moved = client.put("/api/v1/diagnostic/attempts/" + attempt["id"], json=payload)
    assert moved.status_code == 200
    assert answer_timestamps() == before
    attempt = moved.json()
    payload.update(revision=attempt["revision"], complete=True)
    done = client.put("/api/v1/diagnostic/attempts/" + attempt["id"], json=payload)
    assert done.status_code == 200, done.text
    result = done.json()
    assert result["completed"] and result["score"] == 2 * result["correct_count"]
    corrections = result["corrections"]
    assert set(corrections) == {q["id"] for q in result["questions"] if q["kind"] == "technical"}
    assert (
        sum(answers[key] == option for key, option in corrections.items())
        == result["correct_count"]
    )
    assert client.get(latest).json()["corrections"] == corrections
    assert client.put(activity + "/python/missing").status_code == 404
    assert client.put(activity + "/rust/rust-1").status_code == 409
    for _ in range(2):
        assert client.put(mark).status_code == 200
    stats = client.get(activity).json()
    assert stats["completed"] == ["python-1"]
    assert stats["days"] == {stats["today"]: 1}
    today = date.fromisoformat(stats["today"])
    oldest = today - timedelta(days=364)
    for day in (oldest, oldest - timedelta(days=1)):
        admin.execute(
            "INSERT INTO app_private.exercise_activity (user_id, day, exercise_id) VALUES (%s,%s,%s)",
            (students[0], day, "python-1"),
        )
    assert client.get(activity).json()["days"] == {stats["today"]: 1, oldest.isoformat(): 1}
    app.dependency_overrides[identity] = lambda: students[1]
    assert client.get(activity).json()["days"] == {}
    assert client.get(latest).json() is None
    assert client.put(mark).status_code == 409
    assert client.get("/api/v1/diagnostic/current").json() is None
    assert (
        client.put("/api/v1/diagnostic/attempts/" + attempt["id"], json=payload).status_code == 404
    )
    app.dependency_overrides[identity] = lambda: students[0]
    payload.update(revision=result["revision"], complete=False, review=True)
    edited = client.put("/api/v1/diagnostic/attempts/" + result["id"], json=payload)
    assert edited.status_code == 409, edited.text
    assert client.get("/api/v1/diagnostic/current").json() == result
    first_key = next(iter(corrections))
    changed = {**answers, first_key: (answers[first_key] + 1) % 4}
    assert (
        client.put(
            "/api/v1/diagnostic/attempts/" + result["id"],
            json={**payload, "complete": True, "answers": changed},
        ).status_code
        == 409
    )
    assert (
        client.put(
            "/api/v1/diagnostic/attempts/" + result["id"],
            json={**payload, "complete": True},
        ).json()
        == result
    )
    assert (
        client.post(
            "/api/v1/diagnostic/reset",
            json={"attempt_id": result["id"], "revision": result["revision"]},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/diagnostic/current").json() is None
    assert client.get(latest).json()["id"] == result["id"]
