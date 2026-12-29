"""F13. Serialize training, exam starts and answers for the same student."""

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


def latest(conn, user_id, version, lesson="print"):
    conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 9))", (str(user_id),))
    with conn.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(
            """SELECT series, training_sequence, answers, score FROM app_private.lesson_assessments
               WHERE user_id=%s AND lesson=%s AND bank_version=%s ORDER BY series DESC LIMIT 1""",
            (user_id, lesson, version),
        ).fetchone()


def start(conn, user_id, version, series, sequence, lesson="print"):
    conn.execute(
        """INSERT INTO app_private.lesson_assessments
           (user_id,lesson,bank_version,series,training_sequence) VALUES (%s,%s,%s,%s,%s)""",
        (user_id, lesson, version, series, sequence),
    )
    return {"series": series, "training_sequence": sequence, "answers": [], "score": None}


def record(conn, user_id, version, row, passed, lesson="print"):
    conn.execute(
        """UPDATE app_private.lesson_assessments SET answers=%s, score=%s
           WHERE user_id=%s AND lesson=%s AND bank_version=%s AND series=%s AND score IS NULL""",
        (Jsonb(row["answers"]), row["score"], user_id, lesson, version, row["series"]),
    )
    if passed:
        conn.execute(
            """INSERT INTO app_private.lesson_progress
               (user_id,lesson,code,checked,section,caret,revision,completed,exam_score)
               VALUES (%s,%s,'',false,'next',0,1,true,%s)
               ON CONFLICT (user_id,lesson) DO UPDATE SET
                 completed=true, exam_score=excluded.exam_score, updated_at=clock_timestamp()""",
            (user_id, lesson, row["score"]),
        )
