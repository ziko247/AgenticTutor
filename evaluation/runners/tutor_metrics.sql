-- F15. Persisted requests only. Busy, disabled and abstained outcomes have no model.
SELECT version, model, outcome, count(*) AS requests,
       percentile_disc(0.5) WITHIN GROUP (ORDER BY elapsed_ms) AS median_ms,
       percentile_disc(0.95) WITHIN GROUP (ORDER BY elapsed_ms) AS p95_ms,
       sum(tokens) AS output_tokens
FROM app_private.lesson_events WHERE kind = 'help'
GROUP BY version, model, outcome ORDER BY version, model, outcome;
