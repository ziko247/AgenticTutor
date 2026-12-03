BEGIN;
SET LOCAL ROLE app_owner;
UPDATE app_private.schema_version SET project_id='agentictutor-main'
WHERE singleton AND project_id='agentictutor-local';
COMMIT;
