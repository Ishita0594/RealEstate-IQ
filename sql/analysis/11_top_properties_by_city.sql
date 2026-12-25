-- Top three enquiry levels within each city. Keep all ties and exclude uncontacted ads.
WITH totals AS (
    SELECT p.city, p.property_id, COUNT(*) AS enquiries
    FROM leads AS l
    JOIN properties AS p ON p.property_id = l.property_id
    GROUP BY p.city, p.property_id
), ranked AS (
    SELECT city, property_id, enquiries,
           DENSE_RANK() OVER (PARTITION BY city ORDER BY enquiries DESC) AS city_rank
    FROM totals
)
SELECT city, property_id, enquiries, city_rank
FROM ranked
WHERE city_rank <= 3
ORDER BY city, city_rank, property_id;
