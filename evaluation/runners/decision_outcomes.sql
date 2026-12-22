-- F15. Under one account's RLS context. Did the next distinct program pass?
WITH checks AS (
    SELECT id, user_id, lesson, reason, fingerprint,
           lag(fingerprint) OVER (PARTITION BY user_id, lesson ORDER BY id) AS prior
    FROM app_private.lesson_events
    WHERE kind = 'check' AND fingerprint IS NOT NULL
), retries AS (
    SELECT id, lead(reason) OVER (PARTITION BY user_id, lesson ORDER BY id) AS next_reason
    FROM checks WHERE fingerprint IS DISTINCT FROM prior
)
SELECT d.policy_version, d.action, count(*) AS suggestions,
       count(r.next_reason) AS retries,
       count(*) FILTER (WHERE r.next_reason = 'correct') AS accepted
FROM retries r JOIN app_private.lesson_decisions d ON d.event_id = r.id
GROUP BY d.policy_version, d.action ORDER BY d.policy_version, d.action;
