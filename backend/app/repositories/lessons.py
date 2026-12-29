from uuid import UUID

from psycopg.rows import dict_row

from app.core.database import Database
from app.pedagogy import advanced
from app.pedagogy.python_lessons import QUIZ_ANSWERS
from app.pedagogy.training import BANK
from app.repositories.tutor import history, load_evidence


def has_python_lessons(database: Database, user_id: UUID, level=1) -> bool:
    with database.transaction_for(user_id) as connection:
        row = connection.execute(
            """SELECT 1 FROM app_private.python_levels
               WHERE user_id=%s AND current_level=%s""",
            (user_id, level),
        ).fetchone()
    return row is not None


def unlocked(completed, order=QUIZ_ANSWERS):
    allowed = set()
    for lesson in order:
        allowed.add(lesson)
        if lesson not in completed:
            break
    return allowed


def can_access(database, user_id, lesson, *, assistance=False):
    if lesson in ("print", "introduction") and not assistance:
        return True
    order = advanced.LEVELS.get(advanced.LESSONS.get(lesson), QUIZ_ANSWERS)
    with database.transaction_for(user_id) as conn:
        if (
            assistance
            and conn.execute(
                """SELECT 1 FROM app_private.lesson_assessments
                   WHERE user_id=%s AND lesson=ANY(%s) AND score IS NULL
                   UNION ALL SELECT 1 FROM app_private.level_tests
                   WHERE user_id=%s AND level=%s AND submitted_at IS NULL""",
                (user_id, list(order), user_id, advanced.LESSONS.get(lesson, 1)),
            ).fetchone()
        ):
            return False
        if lesson in ("print", "introduction"):
            return True
        rows = conn.execute(
            """SELECT lesson FROM app_private.lesson_progress WHERE user_id=%s AND
               exam_score IS NOT NULL""",
            (user_id,),
        ).fetchall()
        return lesson in unlocked({row[0] for row in rows}, order)


def load_advanced_progress(database, user_id, level):
    with database.transaction_for(user_id) as conn:
        rows = conn.execute(
            """SELECT t.lesson, count(*) FILTER (WHERE t.correct), count(*), p.exam_score
               FROM app_private.training_attempts t
               LEFT JOIN app_private.lesson_progress p USING (user_id, lesson)
               WHERE t.user_id=%s AND t.lesson=ANY(%s) AND t.bank_version=%s AND t.attempt=1
               GROUP BY t.lesson,p.exam_score""",
            (user_id, list(advanced.LEVELS[level]), BANK.version),
        ).fetchall()
    return {
        "training": {
            lesson: {"correct": correct, "total": total, "score": score}
            for lesson, correct, total, score in rows
        },
        "progress": [
            {"lesson": lesson, "completed": score is not None, "section": "exercise"}
            for lesson, _, _, score in rows
        ],
    }


def load_progress(database: Database, user_id: UUID) -> list[dict]:
    with (
        database.transaction_for(user_id) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        rows = cursor.execute(
            """SELECT lesson, code, checked, answer, section, caret, revision, exam_score,
                   exam_score IS NOT NULL AS completed
                   FROM app_private.lesson_progress WHERE user_id = %s
                   ORDER BY updated_at DESC""",
            (user_id,),
        ).fetchall()
        allowed = unlocked({r["lesson"] for r in rows if r["completed"]})
        rows = [r for r in rows if r["lesson"] in allowed]
        evidence = load_evidence(connection, user_id) if rows else []
        stats = cursor.execute(
            """SELECT lesson,count(*) AS total,count(*) FILTER (WHERE correct) AS correct
               FROM app_private.training_attempts WHERE user_id=%s AND bank_version=%s AND attempt=1 GROUP BY lesson""",
            (user_id, BANK.version),
        ).fetchall()
        by_lesson = {s.pop("lesson"): s for s in stats}
        for row in rows:
            row["training"] = by_lesson.get(row["lesson"])
            if row["training"] and not row["completed"]:
                row["section"] = "exercise"
            row["evidence"] = [e for e in evidence if e["lesson"] == row["lesson"]]
            row["events"] = history(connection, user_id, row["lesson"]) if row["checked"] else []
        return rows


def save_progress(connection, user_id: UUID, draft: dict) -> tuple | None:
    row = connection.execute(
        """INSERT INTO app_private.lesson_progress AS current
               (user_id, lesson, code, checked, answer, section, caret, revision, completed)
           VALUES (%(user_id)s, %(lesson)s, %(code)s, %(checked)s, %(answer)s,
                   %(section)s, %(caret)s, %(revision)s, false)
           ON CONFLICT (user_id, lesson) DO UPDATE SET
               code = excluded.code, checked = excluded.checked, answer = excluded.answer,
               section = excluded.section, caret = excluded.caret, revision = excluded.revision,
               updated_at = clock_timestamp()
           WHERE current.revision < excluded.revision
           RETURNING exam_score IS NOT NULL""",
        {**draft, "user_id": user_id},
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
