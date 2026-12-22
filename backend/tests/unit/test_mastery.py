from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.profile import identity
from app.main import create_app
from app.pedagogy.adaptation import recommend
from app.pedagogy.mastery import INITIAL, PREREQUISITES, predict, profile, summarize, update
from app.pedagogy.python_lessons import QUIZ_ANSWERS, code_fingerprint

NOW = datetime(2026, 12, 21, tzinfo=UTC)


def event(kind, reason, **fields):
    return {
        "kind": kind,
        "reason": reason,
        "outcome": None,
        "action": None,
        "item": None,
        "created_at": NOW,
        **fields,
    }


def test_bayes_update_and_transition():
    assert predict(INITIAL, "check") == pytest.approx(0.30)
    assert update(INITIAL, "check", True) == pytest.approx(0.78)
    assert update(INITIAL, "check", False) == pytest.approx(0.12 + 0.88 * 0.025 / 0.70)
    assert update(INITIAL, "quiz", True) < update(INITIAL, "check", True)
    assert update(INITIAL, "quiz", True) > INITIAL
    for form in ("check", "quiz", "transfer"):
        for p in (0, 0.01, 0.3, 0.8, 0.99, 1):
            assert 0 <= update(p, form, False) <= update(p, form, True) <= 1


def test_support_and_uncertainty():
    events = [
        event("check", "syntax"),
        event("check", "incorrect"),
        event("check", "unsupported"),
        event("check", "missing_input"),
        event("help", "request", action="hint", outcome="generated"),
        event("check", "correct"),
    ]
    skill = summarize("conversion", events)
    assert skill["status"] == "unknown" and skill["estimate"] is skill["updated_at"] is None
    assert skill["assisted"] == skill["hints"] == 1
    assert skill["observations"] == 0
    events.append(
        event("practice", "assisted", action="transfer", item="v1-conversion-1", outcome="correct")
    )
    assert summarize("conversion", events)["observations"] == 0
    events.append(
        event(
            "practice", "unassisted", action="transfer", item="v1-conversion-2", outcome="correct"
        )
    )
    skill = summarize("conversion", events)
    assert skill["status"] == "initial" and skill["observations"] == skill["successes"] == 1
    assert skill["forms"] == ["transfer"] and skill["updated_at"] == NOW


@pytest.mark.parametrize("lesson", PREREQUISITES)
def test_first_attempt_per_task_only(lesson):
    events = [
        event("help", "request", outcome="abstained"),
        event("check", "correct"),
        event("quiz", "correct"),
    ]
    result = summarize(lesson, events)
    assert result["estimate"] == 92 and result["success_rate"] == 100
    assert result["status"] == "likely" and result["observations"] == 2
    assert summarize(lesson, events * 40 + [event("quiz", "incorrect")]) == result
    assert summarize(lesson, [event("solution", "opened"), *events])["observations"] == 1


def test_independent_evidence_can_recover_after_first_error():
    events = [event("check", "missing_quotes"), event("check", "correct"), event("quiz", "correct")]
    lower = summarize("print", events)
    assert lower["observations"] == 2 and lower["success_rate"] == 50
    assert lower["status"] == "review"
    extra = event("practice", "unassisted", action="transfer", item="v1-print-1", outcome="correct")
    after = summarize("print", events + [extra, extra])
    assert after["observations"] == 3 and after["estimate"] > lower["estimate"]
    assert after["success_rate"] == 67
    assert [p["estimate"] for p in after["timeline"]] == [15, 41, 83]
    assert [p["form"] for p in after["timeline"]] == ["check", "quiz", "transfer"]
    assert summarize("print", [extra, *events])["estimate"] != after["estimate"]


def test_recommend_prerequisite_without_reopening_completion():
    assert set(PREREQUISITES) == set(QUIZ_ANSWERS)
    completed = {"print"}
    profile_data = profile({}, completed, {"print"})
    assert profile_data["recommendation"] == {
        "lesson": "print",
        "reason": "prerequisite",
        "before": "assignment",
        "section": "exercise",
    }
    assert profile({}, completed, set())["recommendation"]["lesson"] == "assignment"
    assert completed == {"print"}
    assert profile({}, set(), set())["recommendation"]["lesson"] == "print"
    assert profile({}, set(PREREQUISITES), set())["recommendation"] is None


def test_choose_weaker_branch_and_avoid_skipping_prerequisites():
    weak = summarize("strings", [event("quiz", "incorrect")])
    strong = summarize("arithmetic", [event("quiz", "correct")])
    skills = {"arithmetic": strong, "strings": weak}
    assert profile(skills, {"print", "assignment"}, set())["recommendation"]["lesson"] == "strings"
    assert profile(skills, {"print"}, set())["recommendation"]["lesson"] == "assignment"
    assert (
        profile({}, {"print", "assignment", "strings", "input"}, set())["recommendation"]["lesson"]
        == "arithmetic"
    )


@pytest.mark.parametrize("kind,reason", [("check", "missing_quotes"), ("quiz", "incorrect")])
def test_new_prediction_after_correcting_an_error(kind, reason):
    row = {"lesson": "print", "code": "print('Bonjour')", "checked": True}
    events = [
        event("check", "correct", id=2, fingerprint=code_fingerprint(row["code"])),
        event(kind, reason, id=1, fingerprint="first"),
    ]
    assert recommend(row, events)["item"] == "v1-print-1"


def test_mastery_endpoint_account_and_payload(monkeypatch):
    app = create_app()
    client = TestClient(app)
    path = "/api/v1/me/lessons/mastery"
    assert client.get(path).status_code == 401
    uid = uuid4()
    app.dependency_overrides[identity] = lambda: uid
    monkeypatch.setattr("app.api.lessons.db", lambda request: None)
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda db, user: False)
    assert client.get(path).status_code == 403
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda db, user: user == uid)
    monkeypatch.setattr(
        "app.orchestration.lesson.load_progress",
        lambda db, user: [
            {
                "lesson": "print",
                "section": "quiz",
                "completed": False,
                "code": "private text",
                "evidence": [event("quiz", "correct", lesson="print")],
                "events": [],
                "checked": False,
            }
        ],
    )
    response = client.get(path + "?user_id=" + str(uuid4()))
    assert response.status_code == 200 and "private text" not in response.text
    data = response.json()
    assert len(data["skills"]) == 6 and data["skills"][0]["observations"] == 1
    assert all(s["estimate"] is None for s in data["skills"][1:])
    assert data["version"] == "python-bkt-v1"
    assert data["activity"]["sessions"] == 1
    assert "fingerprint" not in response.text
