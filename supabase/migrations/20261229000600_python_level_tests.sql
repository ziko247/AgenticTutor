BEGIN;
SET LOCAL ROLE app_owner;

CREATE TABLE app_private.level_tests (
    user_id uuid NOT NULL REFERENCES app_private.profiles(user_id) ON DELETE CASCADE,
    level smallint NOT NULL CHECK (level BETWEEN 1 AND 3),
    series integer NOT NULL CHECK (series > 0),
    version integer NOT NULL DEFAULT 1 CHECK (version = 1),
    answers jsonb NOT NULL DEFAULT '[]' CHECK (jsonb_array_length(answers) <= 10),
    score smallint CHECK (score BETWEEN 0 AND 10),
    submitted_at timestamptz,
    PRIMARY KEY (user_id, level, series),
    CHECK ((score IS NOT NULL) = (jsonb_array_length(answers) = 10)),
    CHECK ((score IS NOT NULL) = (submitted_at IS NOT NULL))
);
CREATE UNIQUE INDEX one_open_level_test ON app_private.level_tests(user_id,level)
    WHERE submitted_at IS NULL;
ALTER TABLE app_private.level_tests ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_level_tests ON app_private.level_tests TO app_runtime
    USING (user_id = app_private.current_user_id())
    WITH CHECK (user_id = app_private.current_user_id());
GRANT SELECT, INSERT, UPDATE (answers, score, submitted_at)
    ON app_private.level_tests TO app_runtime;

-- The diagnostic stays immutable. Retaking it cannot erase earned promotions.
CREATE VIEW app_private.python_levels WITH (security_invoker=true) AS
SELECT a.user_id, a.id AS diagnostic_id,
       greatest(a.placement_level, least(3, coalesce(t.highest,0)+1)) AS current_level,
       coalesce(t.highest=3,false) AS graduated
FROM app_private.diagnostic_attempts a
JOIN app_private.questionnaires q ON q.id=a.questionnaire_id
JOIN app_private.profiles p ON p.user_id=a.user_id
LEFT JOIN (
    SELECT user_id,max(level) AS highest FROM app_private.level_tests
    WHERE score >= 8 GROUP BY user_id
) t ON t.user_id=a.user_id
WHERE a.is_current AND a.state='completed' AND a.placement_level IN (1,2,3)
  AND q.language_code='python' AND coalesce(p.preferred_language,'python')='python';
GRANT SELECT ON app_private.python_levels TO app_runtime;

UPDATE app_private.schema_version SET version = 19 WHERE singleton;
COMMIT;
