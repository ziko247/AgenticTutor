import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.api.profile import identity
from app.main import create_app
from app.pedagogy.python_lessons import QUIZ_ANSWERS, check_answer


def test_published_solutions():
    root = Path(__file__).resolve().parents[3] / "content/curricula/python/level-1"
    lessons = [
        lesson
        for file in ("premiers-programmes.json", "texte-et-interaction.json")
        for lesson in json.loads((root / file).read_text(encoding="utf-8"))["lessons"]
    ]
    assert [lesson["id"] for lesson in lessons] == list(QUIZ_ANSWERS)
    for lesson in lessons:
        assert QUIZ_ANSWERS[lesson["id"]] == lesson["check"]["correct"]
        assert set(lesson["explanations"]) == {"guided", "standard", "concise"}
        assert check_answer(lesson["id"], lesson["exercise"]["solution"]).status == "correct"


@pytest.mark.parametrize(
    "lesson, code, status, hint",
    [
        ("print", "print( 'Bonjour' ) # message", "correct", "Bonjour"),
        ("print", "print(Bonjour)", "incorrect", "guillemets"),
        ("print", "print('bonjour')", "incorrect", "majuscule"),
        ("print", "print('Bonjour'", "incorrect", "syntaxe"),
        ("print", "  ", "incorrect", "Écrivez"),
        ("print", "print('Bonjour')\nprint('autre')", "unsupported", "seul appel"),
        ("assignment", "pages_lues=12\n\nprint((pages_lues))", "correct", "12"),
        ("assignment", "pages_lues=12", "partial", "Ajoutez"),
        ("assignment", "pages_lues=12\nprint('pages_lues')", "partial", "guillemets"),
        ("assignment", "pages_lues=12\nprint(12)", "partial", "nom"),
        ("assignment", "pages_lues=11\nprint(pages_lues)", "incorrect", "12"),
        ("assignment", "pages_lues='12'\nprint(pages_lues)", "unsupported", "entier"),
        ("assignment", "pages_lues=12;print(pages_lues)", "partial", "nouvelle ligne"),
        ("arithmetic", "pages=12\nprint(5+pages)", "correct", "17"),
        ("arithmetic", "pages=12\nprint(pages - 5)", "partial", "addition"),
        ("arithmetic", "pages=12\nprint(17)", "partial", "addition"),
        ("arithmetic", "pages=12\nprint(pages+4)", "partial", "deux termes"),
        ("arithmetic", "pages=12\nprint(12+5)", "partial", "deux termes"),
        ("strings", "ville='Rabat'\nprint('Cap sur ' + ville)", "correct", "Rabat"),
        ("strings", "ville=Rabat", "incorrect", "guillemets"),
        ("strings", "ville='Rabat'\nprint('Cap sur'+ville)", "partial", "espace"),
        ("input", "prenom='Salma'\nprint('Bonjour '+prenom)", "incorrect", "input"),
        ("input", "prenom=input()\nprint('Bonjour '+'prenom')", "partial", "sans guillemets"),
        ("input", "prenom=input()", "partial", "print"),
        ("input", "prenom=input()\nprint('Bonjour '+prenom)\nprint(1)", "unsupported", "seul"),
        ("conversion", "places=input()\nprint(places+2)", "partial", "int"),
        ("conversion", "places=input()\nprint(int(places)+'2')", "partial", "guillemets"),
        ("conversion", "places=input()\nprint(2+int(places))", "correct", "7"),
        ("conversion", "places=int(input())\nprint(2+places)", "correct", "7"),
        ("conversion", "places=int(5)\nprint(places+2)", "incorrect", "input"),
        ("conversion", "places=input()\nprint(int(input())+2)", "partial", "places"),
    ],
)
def test_feedback(lesson, code, status, hint):
    feedback = check_answer(lesson, code)
    assert feedback.status == status
    assert hint in feedback.message


def test_code_is_never_executed(tmp_path):
    marker = tmp_path / "unexpected"
    code = f"open({str(marker)!r}, 'w')\nprint('Bonjour')"
    assert check_answer("print", code).status == "unsupported"
    assert not marker.exists()


def test_check_access_and_input(monkeypatch):
    app = create_app()
    client = TestClient(app)
    path = "/api/v1/me/lessons/check"
    body = {"lesson": "print", "code": "print('Bonjour')"}
    assert client.post(path, json=body).status_code == 401
    app.dependency_overrides[identity] = lambda: "test"
    monkeypatch.setattr("app.api.lessons.db", lambda request: MagicMock())
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda database, user: True)
    monkeypatch.setattr("app.orchestration.lesson.history", lambda *args: [])
    monkeypatch.setattr("app.orchestration.lesson.load_evidence", lambda *args: [])
    for invalid in ({"lesson": "other"}, {"code": "x" * 501}, {"user_id": "other"}):
        assert client.post(path, json={**body, **invalid}).status_code == 422
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda database, user: False)
    assert client.post(path, json=body).status_code == 403


def test_progress_requires_both_answers_and_a_verified_account(monkeypatch):
    app = create_app()
    client = TestClient(app)
    path = "/api/v1/me/lessons/progress"
    draft = {
        "lesson": "print",
        "code": "print('Bonjour')",
        "checked": True,
        "answer": 0,
        "revision": 1,
        "section": "quiz",
        "caret": 0,
    }
    assert client.get(path).status_code == 401
    assert client.put(path, json=draft).status_code == 401
    app.dependency_overrides[identity] = lambda: "test"
    monkeypatch.setattr("app.api.lessons.db", lambda request: MagicMock())
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda database, user: False)
    assert client.get(path).status_code == 403
    assert client.put(path, json=draft).status_code == 403
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda database, user: True)
    monkeypatch.setattr(
        "app.orchestration.lesson.save_progress",
        lambda db, user, body, passed: (passed, None),
    )
    monkeypatch.setattr("app.orchestration.lesson.history", lambda *args: [])
    monkeypatch.setattr("app.orchestration.lesson.load_evidence", lambda *args: [])
    for invalid in (
        {"user_id": "other"},
        {"completed": True},
        {"answer": 3},
        {"revision": 0},
        {"answer": False},
        {"code": "\x00"},
        {"section": "unknown"},
    ):
        assert client.put(path, json={**draft, **invalid}).status_code == 422
    for change in ({"checked": False}, {"answer": 1}, {"answer": None}, {"code": "print(Bonjour)"}):
        assert client.put(path, json={**draft, **change}).json()["completed"] is False
    assert client.put(path, json=draft).json()["completed"] is False
    assert client.put(path, json={**draft, "lesson": "assignment"}).status_code == 403
    monkeypatch.setattr("app.api.lessons.can_access", lambda *args, **kwargs: True)
    assignment = {
        **draft,
        "lesson": "assignment",
        "code": "pages_lues=12\nprint(pages_lues)",
        "answer": 1,
    }
    assert client.put(path, json=assignment).json()["completed"] is True
    monkeypatch.setattr("app.orchestration.lesson.save_progress", lambda *args: None)
    assert client.put(path, json=draft).status_code == 409
