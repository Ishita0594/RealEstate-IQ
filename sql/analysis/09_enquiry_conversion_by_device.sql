-- Count each active seeker once per device. A contact creates exactly one lead.
WITH people AS (
    SELECT u.device_type, COUNT(DISTINCT e.user_id) AS active_users,
           COUNT(DISTINCT e.user_id) FILTER (WHERE e.event_type = 'contact_seller') AS enquirers
    FROM activity_events AS e
    JOIN users AS u ON u.user_id = e.user_id
    GROUP BY u.device_type
)
SELECT device_type, active_users, enquirers,
       ROUND(100.0 * enquirers / NULLIF(active_users, 0), 2) AS conversion_pct
FROM people
ORDER BY device_type;
