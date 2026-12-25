-- Compare people and sessions separately. Shortlisting is optional.
WITH activity AS (
    SELECT DATE_TRUNC('month', e.event_timestamp AT TIME ZONE 'Asia/Kolkata')::date AS month_start,
           u.device_type, e.user_id, e.session_id, e.event_type
    FROM activity_events AS e
    JOIN users AS u ON u.user_id = e.user_id
    WHERE e.event_timestamp >= TIMESTAMPTZ '2025-04-01 00:00:00 Asia/Kolkata'
      AND e.event_timestamp <  TIMESTAMPTZ '2025-06-01 00:00:00 Asia/Kolkata'
), stages AS (
    SELECT month_start, COALESCE(device_type, 'all') AS device_type,
           COUNT(*) AS events, COUNT(DISTINCT user_id) AS active_users,
           COUNT(DISTINCT user_id) FILTER (WHERE event_type = 'contact_seller') AS enquirers,
           COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'search') AS searches,
           COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'property_view') AS views,
           COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'contact_seller') AS contacts
    FROM activity
    GROUP BY GROUPING SETS ((month_start, device_type), (month_start))
)
SELECT month_start, device_type, events, active_users, enquirers, searches, views, contacts,
       ROUND(100.0 * enquirers / NULLIF(active_users, 0), 2) AS user_conversion_pct,
       ROUND(100.0 * views / NULLIF(searches, 0), 2) AS search_to_view_pct,
       ROUND(100.0 * contacts / NULLIF(views, 0), 2) AS view_to_contact_pct,
       ROUND(100.0 * contacts / NULLIF(searches, 0), 2) AS session_conversion_pct
FROM stages
ORDER BY month_start, device_type;
