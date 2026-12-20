BEGIN;
SET LOCAL ROLE app_owner;

ALTER TABLE app_private.lesson_progress
    DROP CONSTRAINT lesson_progress_lesson_check,
    ADD CONSTRAINT lesson_progress_lesson_check
        CHECK (lesson IN ('print', 'assignment', 'arithmetic', 'strings', 'input', 'conversion'));

UPDATE app_private.schema_version SET version = 10 WHERE singleton;
COMMIT;
