BEGIN;
SET LOCAL ROLE app_owner;

-- F08–F10, F13. A stale tab cannot overwrite or count a submission twice.
CREATE TABLE app_private.training_attempts (
    user_id uuid NOT NULL REFERENCES app_private.profiles(user_id) ON DELETE CASCADE,
    lesson text NOT NULL CHECK (lesson = 'print'),
    bank_version integer NOT NULL CHECK (bank_version > 0),
    sequence integer NOT NULL CHECK (sequence > 0),
    item text NOT NULL CHECK (item ~ '^print-[0-9]{3}$'),
    attempt smallint NOT NULL CHECK (attempt BETWEEN 1 AND 3),
    answer jsonb NOT NULL CHECK (jsonb_typeof(answer) IN ('string', 'number')),
    correct boolean NOT NULL,
    assistance text NOT NULL CHECK (assistance IN ('none','hint_1','hint_2','solution')),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (user_id, lesson, bank_version, sequence),
    UNIQUE (user_id, lesson, bank_version, item, attempt),
    CHECK (assistance = CASE WHEN correct THEN 'none' WHEN attempt = 1 THEN 'hint_1'
                           WHEN attempt = 2 THEN 'hint_2' ELSE 'solution' END)
);
ALTER TABLE app_private.training_attempts ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_training_attempts ON app_private.training_attempts TO app_runtime
    USING (user_id = app_private.current_user_id())
    WITH CHECK (user_id = app_private.current_user_id());
GRANT SELECT, INSERT ON app_private.training_attempts TO app_runtime;

UPDATE app_private.schema_version SET version = 14 WHERE singleton;
COMMIT;
