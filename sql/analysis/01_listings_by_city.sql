-- One row per city. The inventory is a fixed sample of ads.
SELECT city, COUNT(*) AS listings
FROM properties
GROUP BY city
ORDER BY listings DESC, city;
