-- One visitor per local month, regardless of visits or number of actions.
SELECT DATE_TRUNC('month', event_timestamp AT TIME ZONE 'Asia/Kolkata')::date AS month_start,
       COUNT(DISTINCT user_id) AS active_users
FROM activity_events
GROUP BY month_start
ORDER BY month_start;
