BEGIN;
SET LOCAL ROLE app_owner;

-- F06/F07/F15. Keep pilot observations, ownership, RLS and append-only grants.
ALTER TABLE app_private.conversion_events RENAME TO lesson_events;
ALTER TABLE app_private.lesson_events
    ADD COLUMN lesson text NOT NULL DEFAULT 'conversion'
        CHECK (lesson IN ('print','assignment','arithmetic','strings','input','conversion')),
    ADD COLUMN item text,
    ADD COLUMN response_ms integer CHECK (response_ms BETWEEN 0 AND 3600000),
    DROP CONSTRAINT conversion_events_kind_check,
    ADD CHECK (kind IN ('check','help','practice','solution','quiz')),
    ALTER COLUMN version SET DEFAULT 'python-v2-prompt-v4';
ALTER TABLE app_private.lesson_events ALTER COLUMN lesson DROP DEFAULT;
DROP INDEX app_private.conversion_attempt;
DROP INDEX app_private.conversion_recent;
CREATE INDEX lesson_recent ON app_private.lesson_events (user_id, lesson, id DESC);
CREATE UNIQUE INDEX lesson_attempt ON app_private.lesson_events (user_id, lesson, revision, kind)
    WHERE kind IN ('check','quiz','solution');
CREATE UNIQUE INDEX lesson_practice ON app_private.lesson_events (user_id, lesson, item)
    WHERE kind = 'practice';
UPDATE app_private.schema_version SET version = 12 WHERE singleton;
COMMIT;
