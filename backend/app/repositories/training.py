"""F13. Read and append only the authenticated student's training events."""

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


def load_attempts(conn, user_id, version):
    with conn.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(
            """SELECT item, attempt, answer, correct, assistance, created_at
               FROM app_private.training_attempts
               WHERE user_id = %s AND lesson = 'print' AND bank_version = %s
               ORDER BY sequence""",
            (user_id, version),
        ).fetchall()


def append_attempt(conn, user_id, submission, attempt, correct, assistance):
    with conn.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(
            """INSERT INTO app_private.training_attempts
               (user_id, lesson, bank_version, sequence, item, attempt, answer, correct, assistance)
               VALUES (%s, 'print', %s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT DO NOTHING
               RETURNING item, attempt, answer, correct, assistance, created_at""",
            (
                user_id,
                submission.version,
                submission.sequence,
                submission.item,
                attempt,
                Jsonb(submission.answer),
                correct,
                assistance,
            ),
        ).fetchone()
