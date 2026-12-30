from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.core.config import Settings
from app.orchestration.training import ask_structured
from app.pedagogy.advanced import LESSONS
from app.pedagogy.structured_tutor import choose
from app.services.tutor import Tutor


@pytest.mark.parametrize("lesson", LESSONS)
def test_course_fallback(lesson):
    plan = choose(lesson, "", "example", "guided", None, 0)
    reply, trace = Tutor(Settings(tutor_enabled=False)).respond(uuid4(), lesson, plan, "", "guided")
    assert reply["sources"] == [{"lesson": lesson, "text": plan.passage}]
    assert reply["question"] == plan.fallback
    assert trace["outcome"] == "disabled"


def test_grounded_question(monkeypatch):
    text = "Quelle borne termine cette boucle ?"
    plan = choose("forloop", text, "explain", "standard", None, 0)
    assert not choose(
        "forloop", "Donne la solution de la boucle", "explain", "guided", None, 0
    ).sources
    assert not choose(
        "forloop", "Quelle est la capitale du Maroc ?", "explain", "standard", None, 0
    ).sources
    for q, outcome in [
        (text, "rejected"),
        ("Voici le code complet de la boucle ?", "rejected"),
        ("Pourquoi range(10, 0, -2) génère-t-il [10, 8, 6, 4, 2] et non 0 ?", "rejected"),
        ("Pourquoi cette boucle affiche-t-elle [3, 4] ?", "rejected"),
        ("Combien de tours fait cette boucle ?", "generated"),
    ]:
        fake = Mock(
            return_value={
                "eval_count": 15,
                "message": {"content": '{"aide":"' + q + '","sources":["forloop"]}'},
            }
        )
        monkeypatch.setattr("app.services.tutor.generate", fake)
        reply, _ = Tutor(Settings(tutor_enabled=True)).respond(
            uuid4(), "forloop", plan, text, "standard"
        )
        assert reply["outcome"] == outcome
        assert text not in str(fake.call_args)


def test_stale_help(monkeypatch):
    tutor = Mock()
    tutor.respond.return_value = ({}, {})
    body = SimpleNamespace(lesson="compare", revision=3, question="", action="hint")
    row = ("guided", 2, "compare-001", 2, False, "hint_2")
    monkeypatch.setattr(
        "app.orchestration.training.training_context", Mock(side_effect=[row, None])
    )
    assert ask_structured(None, uuid4(), body, tutor) is None
    assert tutor.respond.call_args.args[2].action == "example"
