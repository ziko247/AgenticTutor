"""F06, F07, F15. Decision table for the six Python lessons."""

import pytest

from app.orchestration.lesson import evaluate, plan_help
from app.pedagogy.python_lessons import Feedback, check_answer, code_fingerprint
from app.pedagogy.routing import choose_step


@pytest.mark.parametrize(
    "lesson,reason,count,mode,answer,low,expected,target,why",
    [
        ("print", None, 0, None, None, False, None, None, None),
        ("print", None, 0, None, 1, False, "retry", None, "code_pending"),
        ("print", "unsupported", 1, None, None, False, "clarify", None, "outside_grid"),
        ("assignment", "syntax", 1, None, None, False, "retry", None, "incomplete"),
        ("print", "incorrect", 1, None, None, False, "retry", None, "incomplete"),
        ("print", "missing_quotes", 1, None, None, False, "hint", None, "first_error"),
        ("assignment", "quoted_name", 1, None, None, True, "example", None, "low_estimate"),
        ("assignment", "quoted_name", 2, "example", None, False, "example", None, "repeated"),
        (
            "assignment",
            "missing_print",
            1,
            None,
            None,
            False,
            "prerequisite",
            "print",
            "related_skill",
        ),
        ("input", "prefix", 1, None, None, False, "prerequisite", "strings", "related_skill"),
        (
            "conversion",
            "missing_input",
            1,
            None,
            None,
            False,
            "prerequisite",
            "input",
            "related_skill",
        ),
        (
            "conversion",
            "integer_operand",
            1,
            None,
            None,
            True,
            "prerequisite",
            "arithmetic",
            "related_skill",
        ),
        ("strings", "prefix", 3, "review", None, True, "review", None, "simplify"),
        ("input", "missing_input", 3, "retry", None, True, "revisit", None, "prediction_missed"),
        ("input", "missing_input", 3, "done", None, True, "retry", None, "review_passed"),
        ("arithmetic", "correct", 1, None, None, False, "quiz", None, "quiz_pending"),
        ("arithmetic", "correct", 1, None, 0, False, "quiz", None, "quiz_pending"),
        ("arithmetic", "correct", 1, None, 2, False, "advance", None, "objectives_met"),
        ("conversion", "correct", 1, "transfer", 0, True, "transfer", None, "independent_check"),
        ("conversion", "correct", 1, "done", 0, True, "revisit", None, "low_estimate"),
        ("strings", "correct", 1, "done", 1, False, "advance", None, "objectives_met"),
        ("assignment", "correct", 1, "retry", 1, False, "revisit", None, "prediction_missed"),
    ],
)
def test_next_step(lesson, reason, count, mode, answer, low, expected, target, why):
    row = {"lesson": lesson, "code": "x", "checked": bool(reason), "answer": answer}
    events = [
        {"kind": "check", "reason": reason, "fingerprint": code_fingerprint("x" * i)}
        for i in range(1, count + 1)
    ]
    status = reason if reason in ("correct", "unsupported", "incorrect") else "partial"
    feedback = Feedback(status, "", reason if status == "partial" else None) if reason else None
    step = choose_step(
        row,
        events,
        feedback,
        {"mode": mode} if mode else None,
        {"status": "review" if low else "unknown"},
    )
    if expected is None:
        assert step is None
    else:
        assert (step.action, step.target) == (expected, target or lesson)
        assert step.reason == why
        assert step.explanation


def test_unknown_program_requests_clarification():
    row = {
        "lesson": "print",
        "code": "f()",
        "checked": True,
        "events": [],
        "evidence": [],
        "style": "standard",
    }
    plan, _, _ = plan_help(row, "", "hint")
    assert plan.action == "clarify"


def test_mastery_changes_the_same_first_hint_without_changing_preferences():
    code = "print(Bonjour)"
    check = {
        "kind": "check",
        "reason": "missing_quotes",
        "fingerprint": code_fingerprint(code),
        "id": 1,
        "created_at": 1,
    }
    row = {
        "lesson": "print",
        "code": code,
        "checked": True,
        "style": "concise",
        "events": [check],
        "evidence": [check],
    }
    feedback = check_answer("print", code)
    before = evaluate(row, row["events"], row["evidence"], feedback)
    assert before["step"].action == "hint"
    assert plan_help(row, "", "hint")[0].action == "hint"
    quiz = {"kind": "quiz", "reason": "incorrect", "id": 2, "created_at": 2}
    row["events"].insert(0, quiz)
    row["evidence"].append(quiz)
    after = evaluate(row, row["events"], row["evidence"], feedback)
    assert after["mastery"]["status"] == "review"
    assert after["step"].reason == "low_estimate"
    plan, style, _ = plan_help(row, "", "hint")
    assert plan.action == after["step"].action == "example"
    assert style == "guided" and row["style"] == "concise"
