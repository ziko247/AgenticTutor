import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.profile import identity
from app.main import create_app
from app.pedagogy.first_programs import check_answer


def test_published_solutions():
    path = (
        Path(__file__).resolve().parents[3]
        / "content/curricula/python/level-1/premiers-programmes.json"
    )
    lessons = json.loads(path.read_text(encoding="utf-8"))["lessons"]
    assert [lesson["id"] for lesson in lessons] == ["print", "assignment", "arithmetic"]
    for lesson in lessons:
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
    for invalid in ({"lesson": "other"}, {"code": "x" * 501}, {"user_id": "other"}):
        assert client.post(path, json={**body, **invalid}).status_code == 422
    monkeypatch.setattr("app.api.lessons.db", lambda request: None)
    monkeypatch.setattr("app.api.lessons.has_python_lessons", lambda database, user: False)
    assert client.post(path, json=body).status_code == 403
