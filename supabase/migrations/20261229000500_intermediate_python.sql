BEGIN;
SET LOCAL ROLE app_owner;

-- F08/F13. Distinct lesson slugs keep all existing scores and attempts intact.
ALTER TABLE app_private.lesson_progress DROP CONSTRAINT lesson_progress_lesson_check,
    ADD CHECK (lesson IN ('print','assignment','arithmetic','strings','input','conversion','parameters','returns','scope','classes','objects','inheritance','exceptions','files','modules','compare','branches','logic','forloop','whileloop','accumulate','lists','dicts','comprehension'));
ALTER TABLE app_private.lesson_assessments DROP CONSTRAINT lesson_assessments_lesson_check,
    ADD CHECK (lesson IN ('print','assignment','arithmetic','strings','input','conversion','parameters','returns','scope','classes','objects','inheritance','exceptions','files','modules','compare','branches','logic','forloop','whileloop','accumulate','lists','dicts','comprehension'));
ALTER TABLE app_private.training_attempts DROP CONSTRAINT training_attempts_lesson_check,
    ADD CHECK (lesson IN ('print','assignment','arithmetic','strings','input','conversion','parameters','returns','scope','classes','objects','inheritance','exceptions','files','modules','compare','branches','logic','forloop','whileloop','accumulate','lists','dicts','comprehension'));

UPDATE app_private.schema_version SET version = 18 WHERE singleton;
COMMIT;
