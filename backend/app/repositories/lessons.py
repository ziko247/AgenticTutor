from uuid import UUID

from psycopg.rows import dict_row

from app.core.database import Database
from app.repositories.tutor import history, load_evidence


def has_python_lessons(database: Database, user_id: UUID) -> bool:
    with database.transaction_for(user_id) as connection:
        row = connection.execute(
            """SELECT 1 FROM app_private.diagnostic_attempts a
               JOIN app_private.questionnaires q ON q.id = a.questionnaire_id
               JOIN app_private.profiles p ON p.user_id = a.user_id
               WHERE a.user_id = %s AND a.is_current AND a.state = 'completed'
                 AND a.placement_level = 1 AND q.language_code = 'python'
                 AND coalesce(p.preferred_language, q.language_code) = 'python'""",
            (user_id,),
        ).fetchone()
    return row is not None


def load_progress(database: Database, user_id: UUID) -> list[dict]:
    with (
        database.transaction_for(user_id) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        rows = cursor.execute(
            """SELECT lesson, code, checked, answer, section, caret, revision, completed
                   FROM app_private.lesson_progress WHERE user_id = %s
                   ORDER BY updated_at DESC""",
            (user_id,),
        ).fetchall()
        evidence = load_evidence(connection, user_id) if rows else []
        for row in rows:
            row["evidence"] = [e for e in evidence if e["lesson"] == row["lesson"]]
            row["events"] = history(connection, user_id, row["lesson"]) if row["checked"] else []
        return rows


def save_progress(database: Database, user_id: UUID, draft: dict, completed: bool) -> dict | None:
    with database.transaction_for(user_id) as connection:
        row = connection.execute(
            """INSERT INTO app_private.lesson_progress AS current
                   (user_id, lesson, code, checked, answer, section, caret, revision, completed)
               VALUES (%(user_id)s, %(lesson)s, %(code)s, %(checked)s, %(answer)s,
                       %(section)s, %(caret)s, %(revision)s, %(completed)s)
               ON CONFLICT (user_id, lesson) DO UPDATE SET
                   code = excluded.code, checked = excluded.checked, answer = excluded.answer,
                   section = excluded.section, caret = excluded.caret, revision = excluded.revision,
                   completed = current.completed OR excluded.completed,
                   updated_at = clock_timestamp()
               WHERE current.revision < excluded.revision
               RETURNING completed""",
            {**draft, "user_id": user_id, "completed": completed},
        ).fetchone()
        if not row:
            return None
        for kind, reason in draft["events"]:
            connection.execute(
                """INSERT INTO app_private.lesson_events
                   (user_id,lesson,revision,kind,reason,fingerprint,response_ms)
                   VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                (
                    user_id,
                    draft["lesson"],
                    draft["revision"],
                    kind,
                    reason,
                    draft.get("fingerprint") if kind == "check" else None,
                    draft.get("response_ms") if kind == "check" else None,
                ),
            )
        events = history(connection, user_id, draft["lesson"]) if draft["checked"] else []
        return {
            "completed": row[0],
            "events": events,
            "evidence": load_evidence(connection, user_id, draft["lesson"])
            if draft["events"]
            else None,
        }
