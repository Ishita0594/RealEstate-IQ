-- One preferred city per active seeker. Aggregate both sides before joining.
WITH demand AS (
    SELECT u.preferred_city AS city, COUNT(DISTINCT e.user_id) AS active_seekers
    FROM activity_events AS e
    JOIN users AS u ON u.user_id = e.user_id
    GROUP BY u.preferred_city
), supply AS (
    SELECT city, COUNT(*) AS listings
    FROM properties
    GROUP BY city
)
SELECT city, COALESCE(active_seekers, 0) AS active_seekers,
       COALESCE(listings, 0) AS listings,
       ROUND(COALESCE(active_seekers, 0)::numeric / NULLIF(listings, 0), 3) AS seekers_per_listing
FROM demand FULL JOIN supply USING (city)
ORDER BY seekers_per_listing DESC NULLS LAST, city;
