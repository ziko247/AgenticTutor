from uuid import UUID

from app.core.database import Database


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
