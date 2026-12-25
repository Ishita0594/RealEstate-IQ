-- All attempts form the denominator. Only successful charges earn platform revenue.
SELECT plan_type, COUNT(*) AS attempts,
       COUNT(*) FILTER (WHERE payment_status = 'success') AS successes,
       ROUND(100.0 * COUNT(*) FILTER (WHERE payment_status = 'success')
             / NULLIF(COUNT(*), 0), 2) AS success_pct,
       SUM(CASE WHEN payment_status = 'success' THEN amount_inr ELSE 0 END) AS revenue_inr
FROM payments
GROUP BY plan_type
ORDER BY revenue_inr DESC, plan_type;
