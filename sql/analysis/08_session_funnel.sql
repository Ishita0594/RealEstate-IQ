-- Phase 3 checks ensure a search starts each session and a matching view precedes contact.
WITH funnel AS (
    SELECT COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'search') AS searches,
           COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'property_view') AS views,
           COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'contact_seller') AS contacts
    FROM activity_events
)
SELECT searches, views, contacts,
       ROUND(100.0 * views / NULLIF(searches, 0), 2) AS search_to_view_pct,
       ROUND(100.0 * contacts / NULLIF(views, 0), 2) AS view_to_contact_pct,
       ROUND(100.0 * contacts / NULLIF(searches, 0), 2) AS search_to_contact_pct
FROM funnel;
