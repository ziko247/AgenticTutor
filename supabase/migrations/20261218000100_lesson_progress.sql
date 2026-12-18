BEGIN;
SET LOCAL ROLE app_owner;

CREATE TABLE app_private.lesson_progress (
    user_id uuid NOT NULL REFERENCES app_private.profiles(user_id) ON DELETE CASCADE,
    lesson text NOT NULL CHECK (lesson IN ('print', 'assignment', 'arithmetic')),
    code text NOT NULL CHECK (char_length(code) <= 500),
    checked boolean NOT NULL,
    answer smallint CHECK (answer BETWEEN 0 AND 2),
    section text NOT NULL CHECK (section IN ('lesson-title', 'explanation', 'example', 'exercise', 'quiz', 'next')),
    caret smallint NOT NULL CHECK (caret BETWEEN 0 AND 500),
    revision bigint NOT NULL CHECK (revision > 0),
    completed boolean NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (user_id, lesson)
);
ALTER TABLE app_private.lesson_progress ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_lesson_progress ON app_private.lesson_progress TO app_runtime
    USING (user_id = app_private.current_user_id())
    WITH CHECK (user_id = app_private.current_user_id());
GRANT SELECT, INSERT, UPDATE ON app_private.lesson_progress TO app_runtime;

UPDATE app_private.schema_version SET version = 9 WHERE singleton;
COMMIT;
