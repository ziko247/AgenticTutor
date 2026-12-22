from uuid import UUID

from psycopg.rows import dict_row

from app.core.database import Database


def history(conn, user_id, lesson):
    # Keep answered items even when a long session pushes them out of the recent window.
    with conn.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(
            """SELECT * FROM (
                (SELECT id,kind,reason,action,fingerprint,outcome,item FROM app_private.lesson_events
                 WHERE user_id=%s AND lesson=%s AND kind IN ('check','help','solution','quiz')
                 ORDER BY id DESC LIMIT 64)
                UNION ALL
                SELECT id,kind,reason,action,fingerprint,outcome,item FROM app_private.lesson_events
                 WHERE user_id=%s AND lesson=%s AND kind='practice'
            ) events ORDER BY id DESC""",
            (user_id, lesson, user_id, lesson),
        ).fetchall()


def load_context(database: Database, user_id: UUID, revision: int, lesson: str):
    with database.transaction_for(user_id) as conn, conn.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute(
            """SELECT l.lesson,l.code,l.checked,
                coalesce(p.lesson_style, CASE o.ordinal WHEN 0 THEN 'guided'
                    WHEN 2 THEN 'concise' ELSE 'standard' END) AS style
            FROM app_private.lesson_progress l
            JOIN app_private.profiles p ON p.user_id=l.user_id
            JOIN app_private.diagnostic_attempts d ON d.user_id=l.user_id AND d.is_current
            LEFT JOIN app_private.diagnostic_answers da ON da.attempt_id=d.id AND da.question_id IN
                (SELECT id FROM app_private.questions WHERE source_key='difficulty')
            LEFT JOIN app_private.answer_options o ON o.id=da.option_id
            WHERE l.user_id=%s AND l.lesson=%s AND l.revision=%s""",
            (user_id, lesson, revision),
        ).fetchone()
        if row:
            row["events"] = history(conn, user_id, lesson)
        return row


def record_help(database: Database, user_id: UUID, revision: int, details: dict) -> int | None:
    # An inference may finish after the student has changed their draft.
    with database.transaction_for(user_id) as conn:
        row = conn.execute(
            """INSERT INTO app_private.lesson_events
                (user_id,lesson,revision,kind,reason,action,sources,outcome,model,elapsed_ms,tokens)
                SELECT user_id,lesson,revision,'help',%(reason)s,%(action)s,%(sources)s,%(outcome)s,
                    %(model)s,%(elapsed_ms)s,%(tokens)s
                FROM app_private.lesson_progress
                WHERE user_id=%(user_id)s AND lesson=%(lesson)s AND revision=%(revision)s
                RETURNING id""",
            {**details, "user_id": user_id, "revision": revision},
        ).fetchone()
        return row[0] if row else None


def load_evidence(conn, user_id: UUID, lesson: str | None = None):
    # Replay independently of the short-term tutor window, in the same transaction.
    with conn.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(
            """SELECT lesson, kind, reason, action, outcome, item, created_at
                 FROM app_private.lesson_events
                WHERE user_id=%s AND (%s::text IS NULL OR lesson=%s) ORDER BY id""",
            (user_id, lesson, lesson),
        ).fetchall()


def record_practice(database: Database, user_id: UUID, details: dict):
    with database.transaction_for(user_id) as conn:
        row = conn.execute(
            """INSERT INTO app_private.lesson_events
               (user_id,lesson,revision,kind,reason,action,item,outcome,response_ms)
               SELECT user_id,lesson,revision,'practice',%(reason)s,%(action)s,%(item)s,
                      %(outcome)s,%(response_ms)s
               FROM app_private.lesson_progress
               WHERE user_id=%(user_id)s AND lesson=%(lesson)s AND revision=%(revision)s
               ON CONFLICT DO NOTHING RETURNING id""",
            {**details, "user_id": user_id},
        ).fetchone()
        if row:
            return {"id": row[0], "evidence": load_evidence(conn, user_id, details["lesson"])}
