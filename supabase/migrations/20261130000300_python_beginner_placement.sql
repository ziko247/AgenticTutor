BEGIN;
SET ROLE app_owner;

ALTER TABLE app_private.diagnostic_attempts
    ADD COLUMN placement_level integer,
    DROP CONSTRAINT diagnostic_attempts_check,
    ADD CONSTRAINT diagnostic_result CHECK (
        (state = 'in_progress' AND completed_at IS NULL AND score IS NULL
            AND correct_count IS NULL AND placement_level IS NULL)
        OR (state = 'completed' AND completed_at IS NOT NULL AND (
            (placement_level IS NULL AND correct_count IS NOT NULL AND score IS NOT NULL
                AND correct_count BETWEEN 0 AND 10 AND score = 2 * correct_count)
            OR (placement_level IS NOT DISTINCT FROM 1 AND score IS NULL AND correct_count IS NULL)
        ))
    );

CREATE FUNCTION app_private.complete_python_beginner(target uuid, expected_revision integer)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
BEGIN
    UPDATE app_private.diagnostic_attempts a
    SET state='completed', placement_level=1, completed_at=now(), updated_at=now(),
        revision=a.revision+1, review=false
    FROM app_private.questionnaires bank
    WHERE a.id=target AND a.user_id=app_private.current_user_id()
      AND a.is_current AND a.state='in_progress' AND a.revision=expected_revision
      AND bank.id=a.questionnaire_id AND bank.language_code='python' AND bank.version=1
      AND (SELECT count(*)=6 AND bool_and(q.kind='profile')
               AND bool_or(q.source_key='experience' AND o.ordinal=0)
           FROM app_private.diagnostic_answers ans
           JOIN app_private.questions q ON q.id=ans.question_id
           JOIN app_private.answer_options o ON o.id=ans.option_id
           WHERE ans.attempt_id=a.id);
    IF NOT FOUND THEN RAISE EXCEPTION 'Ineligible beginner attempt'; END IF;
END $$;
REVOKE ALL ON FUNCTION app_private.complete_python_beginner(uuid, integer) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION app_private.complete_python_beginner(uuid, integer) TO app_runtime;
UPDATE app_private.schema_version SET version=5 WHERE singleton;
RESET ROLE;
COMMIT;
