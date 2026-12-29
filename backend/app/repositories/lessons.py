from uuid import UUID

from psycopg.rows import dict_row

from app.core.database import Database
from app.pedagogy.python_lessons import QUIZ_ANSWERS
from app.pedagogy.training import BANK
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


def unlocked(completed):
    allowed = set()
    for lesson in QUIZ_ANSWERS:
        allowed.add(lesson)
        if lesson not in completed:
            break
    return allowed


def can_access(database, user_id, lesson, *, assistance=False):
    if lesson in ("print", "introduction") and not assistance:
        return True
    with database.transaction_for(user_id) as conn:
        if (
            assistance
            and conn.execute(
                "SELECT 1 FROM app_private.print_assessments WHERE user_id=%s AND score IS NULL",
                (user_id,),
            ).fetchone()
        ):
            return False
        if lesson in ("print", "introduction"):
            return True
        rows = conn.execute(
            """SELECT lesson FROM app_private.lesson_progress WHERE user_id=%s AND
               CASE WHEN lesson='print' THEN exam_score IS NOT NULL ELSE completed END""",
            (user_id,),
        ).fetchall()
        return lesson in unlocked({row[0] for row in rows})


def load_progress(database: Database, user_id: UUID) -> list[dict]:
    with (
        database.transaction_for(user_id) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        rows = cursor.execute(
            """SELECT lesson, code, checked, answer, section, caret, revision, exam_score,
                   CASE WHEN lesson='print' THEN exam_score IS NOT NULL ELSE completed END AS completed
                   FROM app_private.lesson_progress WHERE user_id = %s
                   ORDER BY updated_at DESC""",
            (user_id,),
        ).fetchall()
        allowed = unlocked({r["lesson"] for r in rows if r["completed"]})
        rows = [r for r in rows if r["lesson"] in allowed]
        evidence = load_evidence(connection, user_id) if rows else []
        for row in rows:
            if row["lesson"] == "print":
                row["training"] = cursor.execute(
                    """SELECT count(*) AS total, count(*) FILTER (WHERE correct) AS correct
                       FROM app_private.training_attempts
                       WHERE user_id=%s AND bank_version=%s AND attempt=1""",
                    (user_id, BANK.version),
                ).fetchone()
                if row["training"]["total"] and not row["completed"]:
                    row["section"] = "exercise"
            row["evidence"] = [e for e in evidence if e["lesson"] == row["lesson"]]
            row["events"] = history(connection, user_id, row["lesson"]) if row["checked"] else []
        return rows


def save_progress(connection, user_id: UUID, draft: dict, completed: bool) -> tuple | None:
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
           RETURNING CASE WHEN lesson='print' THEN exam_score IS NOT NULL ELSE completed END""",
        {**draft, "user_id": user_id, "completed": completed},
    ).fetchone()
    if not row:
        return None
    event_id = None
    for kind, reason in draft["events"]:
        event_id = connection.execute(
            """INSERT INTO app_private.lesson_events
               (user_id,lesson,revision,kind,reason,fingerprint,response_ms)
               VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
            (
                user_id,
                draft["lesson"],
                draft["revision"],
                kind,
                reason,
                draft.get("fingerprint") if kind == "check" else None,
                draft.get("response_ms") if kind == "check" else None,
            ),
        ).fetchone()[0]
    return row[0], event_id
