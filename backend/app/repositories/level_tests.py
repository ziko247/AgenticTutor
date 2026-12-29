"""Account-scoped reads and writes for F03/F13, within the caller's transaction."""

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.pedagogy.level_test import ORDER, WINDOW


def lock_level(conn, user_id):
    # Same lock as diagnostic changes. Serializes two tabs on this account.
    conn.execute("SELECT user_id FROM app_private.profiles WHERE user_id=%s FOR UPDATE", (user_id,))
    row = conn.execute(
        "SELECT current_level FROM app_private.python_levels WHERE user_id=%s", (user_id,)
    ).fetchone()
    return row[0] if row else None


def snapshot(conn, user_id, level):
    now = conn.execute("SELECT clock_timestamp()").fetchone()[0]
    count = conn.execute(
        """SELECT count(*) FROM app_private.lesson_progress
      WHERE user_id=%s AND lesson=ANY(%s) AND exam_score>=4""",
        (user_id, list(ORDER[level])),
    ).fetchone()[0]
    with conn.cursor(row_factory=dict_row) as cur:
        latest = cur.execute(
            """SELECT series,answers,score FROM app_private.level_tests
         WHERE user_id=%s AND level=%s ORDER BY series DESC LIMIT 1""",
            (user_id, level),
        ).fetchone()
    times = conn.execute(
        """SELECT submitted_at FROM app_private.level_tests
      WHERE user_id=%s AND level=%s AND submitted_at>%s""",
        (user_id, level, now - WINDOW),
    ).fetchall()
    return count, latest, [r[0] for r in times], now


def start(conn, user_id, level, series):
    conn.execute(
        "INSERT INTO app_private.level_tests(user_id,level,series) VALUES (%s,%s,%s)",
        (user_id, level, series),
    )


def record(conn, user_id, level, series, answers, score, now):
    conn.execute(
        """UPDATE app_private.level_tests SET answers=%s,score=%s,submitted_at=%s
      WHERE user_id=%s AND level=%s AND series=%s AND score IS NULL""",
        (Jsonb(answers), score, now if score is not None else None, user_id, level, series),
    )
