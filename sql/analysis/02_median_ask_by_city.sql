-- Median advertised price in INR, including ads with unknown BHK.
SELECT city, COUNT(*) AS listings,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY asking_price_inr) AS median_ask_inr
FROM properties
GROUP BY city
ORDER BY median_ask_inr DESC, city;
