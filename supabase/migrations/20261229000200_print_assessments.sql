BEGIN;
SET LOCAL ROLE app_owner;

-- F08, F10, F13. Keep historical completions and drafts. The print gate uses exam_score.
ALTER TABLE app_private.lesson_progress ADD COLUMN exam_score smallint
    CHECK (exam_score IS NULL OR (lesson = 'print' AND exam_score BETWEEN 4 AND 5));

CREATE TABLE app_private.print_assessments (
    user_id uuid NOT NULL REFERENCES app_private.profiles(user_id) ON DELETE CASCADE,
    bank_version integer NOT NULL CHECK (bank_version > 0),
    series integer NOT NULL CHECK (series > 0),
    training_sequence integer NOT NULL CHECK (training_sequence >= 8),
    answers jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_array_length(answers) <= 5),
    score smallint CHECK (score BETWEEN 0 AND 5),
    started_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (user_id, bank_version, series),
    CHECK ((score IS NOT NULL) = (jsonb_array_length(answers) = 5))
);
ALTER TABLE app_private.print_assessments ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_print_assessments ON app_private.print_assessments TO app_runtime
    USING (user_id = app_private.current_user_id())
    WITH CHECK (user_id = app_private.current_user_id());
GRANT SELECT, INSERT, UPDATE (answers, score) ON app_private.print_assessments TO app_runtime;

-- Numbered review prompts remain distinct after the original 50 exercises run out.
ALTER TABLE app_private.training_attempts DROP CONSTRAINT training_attempts_item_check,
    ADD CHECK (item ~ '^print-([0-9]{3}|review-[a-z]+-[0-9]+)$');
UPDATE app_private.schema_version SET version = 15 WHERE singleton;
COMMIT;
