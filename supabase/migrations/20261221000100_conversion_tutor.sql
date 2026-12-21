BEGIN;
SET LOCAL ROLE app_owner;

-- F09/F15. Only the conversion pilot. No code, messages or generated answers.
CREATE TABLE app_private.conversion_events (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id uuid NOT NULL REFERENCES app_private.profiles(user_id) ON DELETE CASCADE,
    revision bigint NOT NULL CHECK (revision > 0),
    kind text NOT NULL CHECK (kind IN ('check', 'help')),
    reason text NOT NULL,
    fingerprint text,
    action text,
    sources text[],
    outcome text,
    model text,
    elapsed_ms integer,
    tokens integer,
    version text NOT NULL DEFAULT 'conversion-v1-prompt-v3',
    created_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX conversion_recent ON app_private.conversion_events (user_id, kind, id DESC);
CREATE UNIQUE INDEX conversion_attempt ON app_private.conversion_events (user_id, revision)
    WHERE kind = 'check';
ALTER TABLE app_private.conversion_events ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_conversion_events ON app_private.conversion_events TO app_runtime
    USING (user_id = app_private.current_user_id())
    WITH CHECK (user_id = app_private.current_user_id());
GRANT SELECT, INSERT ON app_private.conversion_events TO app_runtime;
UPDATE app_private.schema_version SET version = 11 WHERE singleton;
COMMIT;
