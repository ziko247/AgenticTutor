from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.api.profile import identity
from app.main import create_app
from app.pedagogy.assessment import questions, results
from app.pedagogy.training import ITEMS, grade, training_item, view
from app.repositories.lessons import unlocked


def test_new_series_and_no_overlap():
    seen = {t.output for t in ITEMS.values()}
    for series in range(1, 21):
        tasks = questions(series)
        outputs = {task.output for task in tasks}
        assert len(outputs) == 5 and not seen.intersection(outputs)
        assert results(series, [task.answer for task in tasks]) == (5, [])
        seen.update(outputs)


def test_exhausted_student_can_recover():
    now = datetime.now(UTC)
    history = [
        {
            "item": task.id,
            "attempt": 1,
            "correct": True,
            "assistance": "none",
            "answer": task.answer,
        }
        for task in ITEMS.values()
    ]
    state = view(history, now, review_focus="spacing")
    task = training_item(state["item"]["id"])
    assert task.focus == "spacing" and grade(task, task.answer)
    history.append(
        {
            "item": task.id,
            "attempt": 1,
            "correct": False,
            "assistance": "hint_1",
            "answer": "print('x')",
        }
    )
    assert view(history, now)["item"]["id"] == task.id
    history.append(
        {
            "item": task.id,
            "attempt": 2,
            "correct": True,
            "assistance": "none",
            "answer": task.answer,
        }
    )
    for _ in range(2):
        task = training_item(view(history, now)["item"]["id"])
        history.append(
            {
                "item": task.id,
                "attempt": 1,
                "correct": True,
                "assistance": "none",
                "answer": task.answer,
            }
        )
    assert view(history, now)["plan"]["ready"]


def test_no_skip_even_with_old_progress():
    assert unlocked({"assignment", "arithmetic"}) == {"print"}
    assert unlocked({"print", "strings"}) == {"print", "assignment"}


def test_locked_requests_are_rejected_before_grading(monkeypatch):
    app = create_app()
    app.dependency_overrides[identity] = uuid4
    monkeypatch.setattr("app.api.lessons.db", lambda request: None)
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda *args: True)
    monkeypatch.setattr("app.api.lessons.can_access", lambda *args, **kwargs: False)
    client = TestClient(app)
    base = "/api/v1/me/lessons/"
    draft = {"lesson": "assignment", "revision": 1}
    for route, body in [
        ("check", {"lesson": "assignment", "code": "print(12)"}),
        ("practice", {**draft, "item": "v1-assignment-1", "answer": "12"}),
        ("tutor", {**draft, "action": "hint"}),
        ("training", {"start": 1, "score": 5}),
    ]:
        assert client.post(base + route, json=body).status_code == (
            422 if route == "training" else 403
        )
    assert (
        client.put(
            base + "progress",
            json={
                **draft,
                "code": "",
                "checked": False,
                "answer": None,
                "section": "exercise",
                "caret": 0,
            },
        ).status_code
        == 403
    )
