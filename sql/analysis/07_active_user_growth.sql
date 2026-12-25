-- All six calendar months have activity. Do not treat gaps as consecutive months.
WITH monthly AS (
    SELECT DATE_TRUNC('month', event_timestamp AT TIME ZONE 'Asia/Kolkata')::date AS month_start,
           COUNT(DISTINCT user_id) AS active_users
    FROM activity_events
    GROUP BY month_start
), comparison AS (
    SELECT month_start, active_users,
           CASE WHEN LAG(month_start) OVER w = month_start - INTERVAL '1 month'
                THEN LAG(active_users) OVER w END AS previous_users
    FROM monthly
    WINDOW w AS (ORDER BY month_start)
)
SELECT month_start, active_users, previous_users,
       ROUND(100.0 * (active_users - previous_users) / NULLIF(previous_users, 0), 2) AS growth_pct
FROM comparison
ORDER BY month_start;
