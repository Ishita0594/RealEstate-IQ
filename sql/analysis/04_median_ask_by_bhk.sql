-- Show unclassified configurations separately and sort known counts numerically.
SELECT COALESCE(bhk::text, 'Unknown') AS bhk_group, COUNT(*) AS listings,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY asking_price_inr) AS median_ask_inr
FROM properties
GROUP BY bhk
ORDER BY bhk NULLS LAST;
