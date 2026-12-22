from pathlib import Path

import psycopg
import pytest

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
