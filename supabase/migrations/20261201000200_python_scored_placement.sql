BEGIN;
SET LOCAL ROLE app_owner;

CREATE FUNCTION app_private.python_level_from_score(points integer) RETURNS integer
LANGUAGE sql IMMUTABLE STRICT SET search_path = '' AS $$
    SELECT CASE WHEN points <= 6 THEN 1 WHEN points <= 14 THEN 2 ELSE 3 END
$$;

ALTER TABLE app_private.diagnostic_attempts DROP CONSTRAINT diagnostic_result;
UPDATE app_private.diagnostic_attempts
SET placement_level = app_private.python_level_from_score(score)
WHERE adaptive_python AND score IS NOT NULL;

ALTER TABLE app_private.diagnostic_attempts ADD CONSTRAINT diagnostic_result CHECK (
    (state='in_progress' AND completed_at IS NULL AND score IS NULL
        AND correct_count IS NULL AND placement_level IS NULL)
    OR (state='completed' AND completed_at IS NOT NULL AND (
        (score IS NULL AND correct_count IS NULL AND placement_level IS NOT DISTINCT FROM 1)
        OR (score IS NOT NULL AND correct_count IS NOT NULL AND correct_count BETWEEN 0 AND 10
            AND score=2*correct_count AND placement_level IS NOT DISTINCT FROM
                (CASE WHEN adaptive_python THEN app_private.python_level_from_score(score) END))
    ))
);

-- complete_diagnostic already validates the answers and writes the score.
CREATE FUNCTION app_private.set_python_scored_placement() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    NEW.placement_level := app_private.python_level_from_score(NEW.score);
    RETURN NEW;
END $$;
CREATE TRIGGER python_scored_placement BEFORE UPDATE OF score ON app_private.diagnostic_attempts
FOR EACH ROW WHEN (NEW.adaptive_python AND NEW.score IS NOT NULL)
EXECUTE FUNCTION app_private.set_python_scored_placement();
GRANT EXECUTE ON FUNCTION app_private.python_level_from_score(integer) TO app_runtime;
UPDATE app_private.schema_version SET version=7 WHERE singleton;
COMMIT;
