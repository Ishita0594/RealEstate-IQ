-- payment_date is already an IST calendar date. Keep months with failed attempts only.
WITH monthly AS (
    SELECT DATE_TRUNC('month', payment_date::timestamp)::date AS month_start,
           SUM(CASE WHEN payment_status = 'success' THEN amount_inr ELSE 0 END) AS revenue_inr
    FROM payments
    GROUP BY month_start
), comparison AS (
    SELECT month_start, revenue_inr,
           CASE WHEN LAG(month_start) OVER w = month_start - INTERVAL '1 month'
                THEN LAG(revenue_inr) OVER w END AS previous_inr
    FROM monthly
    WINDOW w AS (ORDER BY month_start)
)
SELECT month_start, revenue_inr, previous_inr,
       ROUND(100 * (revenue_inr - previous_inr) / NULLIF(previous_inr, 0), 2) AS growth_pct
FROM comparison
ORDER BY month_start;
