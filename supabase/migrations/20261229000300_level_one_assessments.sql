BEGIN;
SET LOCAL ROLE app_owner;

-- Keep every existing print attempt and every draft. Historical free practice
-- remains stored, but only the independently scored assessment opens the next lesson.
ALTER TABLE app_private.lesson_progress DROP CONSTRAINT lesson_progress_check,
    ADD CHECK (exam_score BETWEEN 4 AND 5);

ALTER TABLE app_private.print_assessments RENAME TO lesson_assessments;
ALTER TABLE app_private.lesson_assessments
    ADD COLUMN lesson text NOT NULL DEFAULT 'print'
        CHECK (lesson IN ('print','assignment','arithmetic','strings','input','conversion')),
    DROP CONSTRAINT print_assessments_pkey,
    ADD PRIMARY KEY (user_id, lesson, bank_version, series);
ALTER TABLE app_private.lesson_assessments ALTER COLUMN lesson DROP DEFAULT;

ALTER TABLE app_private.training_attempts
    DROP CONSTRAINT training_attempts_lesson_check,
    DROP CONSTRAINT training_attempts_item_check,
    ADD CHECK (lesson IN ('print','assignment','arithmetic','strings','input','conversion')),
    ADD CHECK (item ~ ('^' || lesson || '-([0-9]{3}|review-[a-z]+-[0-9]+)$'));
UPDATE app_private.schema_version SET version = 16 WHERE singleton;
COMMIT;
