-- F15. Descriptive counts only. Run under the test student's RLS context.
-- Reformatting or resubmitting the same program does not add another opportunity.
WITH checks AS (
    SELECT *, lag(fingerprint) OVER (PARTITION BY user_id,lesson ORDER BY id) AS prior
    FROM app_private.lesson_events
    WHERE kind='check' AND version='python-v2-prompt-v4'
), distinct_checks AS (
    SELECT *, lead(id) OVER w AS next_id, lead(reason) OVER w AS next_reason
    FROM checks WHERE prior IS DISTINCT FROM fingerprint
    WINDOW w AS (PARTITION BY user_id,lesson ORDER BY id)
), attempts AS (
    SELECT c.lesson, CASE WHEN EXISTS (
        SELECT 1 FROM app_private.lesson_events h
        WHERE h.user_id=c.user_id AND h.lesson=c.lesson AND h.id BETWEEN c.id AND c.next_id
        AND (h.kind='solution' OR (h.kind='help' AND h.outcome <> 'abstained')
             OR (h.kind='practice' AND h.action='review'))
    ) THEN 'retry_with_support' ELSE 'retry_without_support' END AS stage,
    c.next_reason='correct' AS correct
    FROM distinct_checks c
    WHERE c.reason NOT IN ('unsupported','incorrect','partial','correct')
      AND c.next_reason NOT IN ('unsupported','incorrect','partial')
    UNION ALL
    SELECT lesson, action || '_' || reason, outcome='correct'
    FROM app_private.lesson_events WHERE kind='practice' AND version='python-v2-prompt-v4'
)
SELECT lesson, stage, count(*) AS attempts, count(*) FILTER (WHERE correct) AS successes
FROM attempts GROUP BY lesson,stage ORDER BY lesson,stage;
