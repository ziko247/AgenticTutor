from pathlib import Path

import psycopg
import pytest

from app.api.lessons import Draft, HelpRequest
from app.orchestration import lesson
from app.repositories.tutor import history, load_evidence

pytestmark = pytest.mark.integration


def test_history_belongs_to_account_and_lesson(database, students):
    a, b = students
    sql = """INSERT INTO app_private.lesson_events (user_id,lesson,revision,kind,reason)
           VALUES (%s,%s,1,'check','missing_quotes')"""
    with database.transaction_for(a) as conn:
        conn.execute(sql, (a, "print"))
        conn.execute(sql, (a, "assignment"))
        assert len(history(conn, a, "assignment")) == 1
        assert len(history(conn, a, "print")) == 1
        assert len(load_evidence(conn, a, "print")) == 1
        assert len(load_evidence(conn, a)) == 2
    with database.transaction_for(b) as conn:
        assert not history(conn, a, "print")
        assert not history(conn, b, "print")
        assert load_evidence(conn, b) == []
        assert load_evidence(conn, a) == []
    with pytest.raises(psycopg.errors.InsufficientPrivilege), database.transaction_for(b) as conn:
        conn.execute(sql, (a, "input"))
    with pytest.raises(psycopg.errors.UniqueViolation), database.transaction_for(a) as conn:
        conn.execute(sql, (a, "print"))


def test_development_metrics(database, students):
    query = (
        Path(__file__).resolve().parents[3] / "evaluation/runners/lesson_outcomes.sql"
    ).read_text()
    with database.transaction_for(students[1]) as conn:
        for i, (kind, reason, fingerprint, action, outcome) in enumerate(
            [
                ("check", "missing_conversion", "a", None, None),
                ("help", "missing_conversion", None, "hint", "generated"),
                ("check", "missing_conversion", "a", None, None),
                ("check", "correct", "b", None, None),
                ("practice", "unassisted", None, "transfer", "correct"),
            ],
            1,
        ):
            conn.execute(
                """INSERT INTO app_private.lesson_events
                (user_id, lesson, revision,kind,reason,fingerprint,action,outcome)
                VALUES (%s, 'conversion', %s,%s,%s,%s,%s,%s)""",
                (students[1], i, kind, reason, fingerprint, action, outcome),
            )
        assert conn.execute(query).fetchall() == [
            ("conversion", "retry_with_support", 1, 1),
            ("conversion", "transfer_unassisted", 1, 1),
        ]
        metrics = Path(__file__).resolve().parents[3] / "evaluation/runners/tutor_metrics.sql"
        assert conn.execute(metrics.read_text()).fetchone()[2:4] == ("generated", 1)


def test_decision_trace_and_late_reply(database, students, monkeypatch):
    a, b = students
    # The strings lesson is only visible after the three chapter 1 assessments.
    with database.transaction_for(a) as conn:
        for prerequisite in ("print", "assignment", "arithmetic"):
            conn.execute(
                """INSERT INTO app_private.lesson_progress
                   (user_id,lesson,code,checked,section,caret,revision,completed,exam_score)
                   VALUES (%s,%s,'',false,'next',0,1,true,5)""",
                (a, prerequisite),
            )
    draft = Draft(
        lesson="strings",
        code='ville="Rabat"\nprint("Cap sur"+ville)',
        checked=True,
        section="exercise",
        caret=0,
        answer=None,
        revision=1,
        submit=True,
    )
    assert lesson.submit(database, a, draft)["step"].action == "hint"
    draft.revision = 2
    draft.code = 'ville="Rabat"\nprint("Cap  sur "+ville)'
    assert lesson.submit(database, a, draft)["step"].action == "example"
    draft.revision = 3
    draft.submit = False
    lesson.submit(database, a, draft)
    row = next(r for r in lesson.progress(database, a) if r["lesson"] == "strings")
    assert row["step"].action == "example"
    with database.transaction_for(a) as conn:
        row.update(
            style="standard",
            events=history(conn, a, "strings"),
            evidence=load_evidence(conn, a, "strings"),
        )
    monkeypatch.setattr(lesson, "load_context", lambda *_: row)

    class SlowTutor:
        def respond(self, *args):
            draft.revision = 4
            draft.submit = True
            draft.code = 'ville="Rabat"\nprint("Cap sur "+ville)'
            assert lesson.submit(database, a, draft)["step"].action == "transfer"
            return {}, {}

    assert (
        lesson.ask(
            database, a, HelpRequest(lesson="strings", action="hint", revision=3), SlowTutor()
        )
        is None
    )
    query = """SELECT d.action,d.observations,d.item FROM app_private.lesson_decisions d
             JOIN app_private.lesson_events e ON e.id=d.event_id WHERE e.lesson='strings'
             ORDER BY event_id"""
    with database.transaction_for(a) as conn:
        outcomes = Path(__file__).resolve().parents[3] / "evaluation/runners/decision_outcomes.sql"
        assert [row[1:] for row in conn.execute(outcomes.read_text())] == [
            ("example", 1, 1, 1),
            ("hint", 1, 1, 0),
            ("transfer", 1, 0, 0),
        ]
        assert conn.execute(query).fetchall() == [
            ("hint", 1, None),
            ("example", 1, None),
            ("transfer", 1, "v1-strings-1"),
        ]
        assert len(history(conn, a, "strings")) == 3
        other = conn.execute(
            """INSERT INTO app_private.lesson_events (user_id,lesson,revision,kind,reason)
            VALUES (%s,'strings',5,'solution','opened') RETURNING id""",
            (a,),
        ).fetchone()[0]
    with database.transaction_for(b) as conn:
        assert not conn.execute(query).fetchall()
        assert not conn.execute(outcomes.read_text()).fetchall()
    assert lesson.overview(database, a)["activity"]["recurring"] == [
        {"lesson": "strings", "reason": "prefix", "count": 2}
    ]
    assert lesson.overview(database, b)["activity"]["sessions"] == 0
    with pytest.raises(psycopg.errors.InsufficientPrivilege), database.transaction_for(b) as conn:
        conn.execute(
            """INSERT INTO app_private.lesson_decisions
        (event_id,policy_version,mastery_version,action,reason,target,observations)
        VALUES (%s,'test','test','retry','test','strings',0)""",
            (other,),
        )


def test_decision_failure_rolls_back_turn(database, students, monkeypatch):
    def fail(*args):
        raise RuntimeError("trace unavailable")

    monkeypatch.setattr(lesson, "record_decision", fail)
    draft = Draft(
        lesson="arithmetic",
        code="pages=12\nprint(17)",
        checked=True,
        section="exercise",
        caret=0,
        answer=None,
        revision=1,
        submit=True,
    )
    with pytest.raises(RuntimeError, match="trace unavailable"):
        lesson.submit(database, students[1], draft)
    with database.transaction_for(students[1]) as conn:
        assert not history(conn, students[1], "arithmetic")
    assert not any(r["lesson"] == "arithmetic" for r in lesson.progress(database, students[1]))
