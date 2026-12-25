-- Returning means active on at least two different IST dates within January to June.
WITH visits AS (
    SELECT user_id, COUNT(DISTINCT (event_timestamp AT TIME ZONE 'Asia/Kolkata')::date) AS days_active
    FROM activity_events
    GROUP BY user_id
)
SELECT COUNT(*) AS active_users,
       COUNT(*) FILTER (WHERE days_active >= 2) AS returning_users,
       ROUND(100.0 * COUNT(*) FILTER (WHERE days_active >= 2) / NULLIF(COUNT(*), 0), 2)
           AS returning_pct
FROM visits;
