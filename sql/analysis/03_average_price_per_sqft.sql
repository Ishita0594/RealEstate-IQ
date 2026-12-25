-- Each ad gets one vote, regardless of its area.
SELECT city, COUNT(*) AS priced_listings,
       ROUND(AVG(asking_price_inr / NULLIF(area_sqft, 0)), 2) AS avg_inr_per_sqft
FROM properties
WHERE area_sqft > 0
GROUP BY city
ORDER BY avg_inr_per_sqft DESC, city;
