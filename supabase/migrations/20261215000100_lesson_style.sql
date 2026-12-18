BEGIN;
SET LOCAL ROLE app_owner;

-- NULL follows the current diagnostic, including for existing accounts.
ALTER TABLE app_private.profiles
    ADD COLUMN lesson_style text CHECK (lesson_style IN ('guided', 'standard', 'concise'));

UPDATE app_private.schema_version SET version=8 WHERE singleton;
COMMIT;
