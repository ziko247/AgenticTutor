BEGIN;
SET LOCAL ROLE app_owner;

-- F15. Each decision belongs to a verified event, with the same account boundary.
CREATE TABLE app_private.lesson_decisions (
    event_id bigint PRIMARY KEY REFERENCES app_private.lesson_events(id) ON DELETE CASCADE,
    policy_version text NOT NULL,
    mastery_version text NOT NULL,
    action text NOT NULL,
    reason text NOT NULL,
    target text NOT NULL,
    item text,
    estimate smallint CHECK (estimate BETWEEN 0 AND 100),
    observations smallint NOT NULL CHECK (observations >= 0)
);
ALTER TABLE app_private.lesson_decisions ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_lesson_decisions ON app_private.lesson_decisions TO app_runtime
    USING (EXISTS (
        SELECT 1 FROM app_private.lesson_events e
        WHERE e.id = event_id AND e.user_id = app_private.current_user_id()
    ));
GRANT SELECT, INSERT ON app_private.lesson_decisions TO app_runtime;
UPDATE app_private.schema_version SET version = 13 WHERE singleton;
COMMIT;
