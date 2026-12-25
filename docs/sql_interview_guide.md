# SQL interview guide · RealEstate IQ

The 15 reports use the [five Phase 3 tables](database_schema.md). Each section includes its runnable PostgreSQL statement, actual output and a follow-up question. Start with the unit of analysis, name the denominator and explain one limitation before drawing a conclusion.

**Scope** — Q01–Q04 use historical asking prices from the Kaggle sample. The marketplace behavior and seller charges in Q05–Q15 are simulated. All activity covers January–June 2025 in Asia/Kolkata unless the question specifies April and May. The database holds just these six months. Counts are exact, percentages use 0–100 units, and a dash represents SQL NULL. Results were checked against Pandas using the unchanged source exports.

[Question index](business_questions.md) · [Measurement rules](kpi_dictionary.md) · [Case studies](business_case_studies.md)

## Q01 · How many sampled listings does each city have?

**Tables**  `properties` · [Open Q01](../sql/analysis/01_listings_by_city.sql)

```sql
-- One row per city. The inventory is a fixed sample of ads.
SELECT city, COUNT(*) AS listings
FROM properties
GROUP BY city
ORDER BY listings DESC, city;
```

**How to explain it**

1. Start with one row per retained advertisement. The primary key is unique.
2. Group by city and count all rows, including those with missing BHK.
3. Order largest first. Break equal counts alphabetically.

**PostgreSQL output**

| city | listings |
| --- | --- |
| Bangalore | 2325 |
| Pune | 1534 |
| New Delhi | 1114 |
| Chennai | 828 |
| Kolkata | 719 |
| Mumbai | 700 |
| Hyderabad | 280 |

**Interpretation**  Bangalore contributes 2,325 of 7,500 ads, exactly 31%. Hyderabad contributes 280. Compare sample coverage before discussing demand.

**Follow-up**  Why count rows instead of distinct homes?

The source identifies ads. Two ads may describe the same home. There is no reliable dwelling identifier.

## Q02 · What is the typical asking price in each city?

**Tables**  `properties` · [Open Q02](../sql/analysis/02_median_ask_by_city.sql)

```sql
-- Median advertised price in INR, including ads with unknown BHK.
SELECT city, COUNT(*) AS listings,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY asking_price_inr) AS median_ask_inr
FROM properties
GROUP BY city
ORDER BY median_ask_inr DESC, city;
```

**How to explain it**

1. Keep the original INR amounts and group by city.
2. Sort the prices within each city. The 50th percentile picks the middle price, interpolating between two middle values when needed.
3. Display sample size beside the median to show how much evidence supports it.

**PostgreSQL output**

| city | listings | median ask inr |
| --- | --- | --- |
| Mumbai | 700 | 9000000.0 |
| Hyderabad | 280 | 8500000.0 |
| Bangalore | 2325 | 7700000.0 |
| New Delhi | 1114 | 6000000.0 |
| Chennai | 828 | 5825000.0 |
| Pune | 1534 | 4300000.0 |
| Kolkata | 719 | 4200000.0 |

**Interpretation**  The median ranges from ₹42 lakh in Kolkata to ₹90 lakh in Mumbai. These are advertised amounts. City and home-size mix may differ.

**Follow-up**  Why use a median instead of a mean?

A few extremely expensive listings can pull a mean up. The median still describes the midpoint. Neither measures the eventual sale price.

## Q03 · How much does one square foot cost on average in each city’s ads?

**Tables**  `properties` · [Open Q03](../sql/analysis/03_average_price_per_sqft.sql)

```sql
-- Each ad gets one vote, regardless of its area.
SELECT city, COUNT(*) AS priced_listings,
       ROUND(AVG(asking_price_inr / NULLIF(area_sqft, 0)), 2) AS avg_inr_per_sqft
FROM properties
WHERE area_sqft > 0
GROUP BY city
ORDER BY avg_inr_per_sqft DESC, city;
```

**How to explain it**

1. Keep rows with positive known area. NULLIF also protects the division from zero.
2. Divide each ad’s asking price by its own square feet, then average the rates by city.
3. Round after averaging. Each advertisement contributes one rate.

**PostgreSQL output**

| city | priced listings | avg inr per sqft |
| --- | --- | --- |
| Mumbai | 700 | 17408.37 |
| New Delhi | 1114 | 10659.53 |
| Bangalore | 2325 | 7067.68 |
| Hyderabad | 280 | 6801.53 |
| Chennai | 828 | 6796.68 |
| Pune | 1534 | 6327.25 |
| Kolkata | 719 | 5044.25 |

**Interpretation**  Mumbai has the highest sample average at ₹17,408.37 per sq ft. New Delhi is next at ₹10,659.53. Area definitions may differ by listing.

**Follow-up**  Would dividing total price by total area give the same result?

Only in special cases. That calculation weights large homes more heavily. Here every ad has equal weight.

## Q04 · How does the median asking price vary by BHK?

**Tables**  `properties` · [Open Q04](../sql/analysis/04_median_ask_by_bhk.sql)

```sql
-- Show unclassified configurations separately and sort known counts numerically.
SELECT COALESCE(bhk::text, 'Unknown') AS bhk_group, COUNT(*) AS listings,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY asking_price_inr) AS median_ask_inr
FROM properties
GROUP BY bhk
ORDER BY bhk NULLS LAST;
```

**How to explain it**

1. Group by the original numeric BHK so that 10 sorts after 9.
2. Label missing BHK as Unknown for display. Keep the 456 ads visible without inventing a room count.
3. Count ads and find the middle price in each group, pooling cities.

**PostgreSQL output**

| bhk group | listings | median ask inr |
| --- | --- | --- |
| 1 | 1328 | 3200000.0 |
| 2 | 2994 | 5500000.0 |
| 3 | 1586 | 9000000.0 |
| 4 | 509 | 15500000.0 |
| 5 | 214 | 15500000.0 |
| 6 | 141 | 16000000.0 |
| 7 | 80 | 15550000.0 |
| 8 | 64 | 16500000.0 |
| 9 | 42 | 16850000.0 |
| 10 | 86 | 24750000.0 |
| Unknown | 456 | 3200000.0 |

**Interpretation**  The 2 BHK median is ₹55 lakh across 2,994 ads. The 3 BHK median is ₹90 lakh across 1,586. Differences in city and area mix can also affect the gap.

**Follow-up**  Why not replace unknown values with the most common configuration?

The missing labels include studios and fractional configurations. Assigning them to 2 BHK would change both the count and median without evidence.

## Q05 · Where is simulated demand high relative to sampled inventory?

**Tables**  `activity_events`, `users`, `properties` · [Open Q05](../sql/analysis/05_seekers_per_listing.sql)

```sql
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
```

**How to explain it**

1. Join events to the registered user and count each active user once in their preferred city. Every validated session begins with a search.
2. Independently count ads in each city. Both intermediate tables now have one row per city.
3. Join the summaries and divide seekers by ads. Preserve unmatched cities and leave the ratio null for absent supply.

**PostgreSQL output**

| city | active seekers | listings | seekers per listing |
| --- | --- | --- | --- |
| Hyderabad | 440 | 280 | 1.571 |
| Mumbai | 604 | 700 | 0.863 |
| Kolkata | 304 | 719 | 0.423 |
| New Delhi | 451 | 1114 | 0.405 |
| Chennai | 328 | 828 | 0.396 |
| Pune | 568 | 1534 | 0.370 |
| Bangalore | 768 | 2325 | 0.330 |

**Interpretation**  Hyderabad leads at 1.571 and Mumbai follows at 0.863. Bangalore has the most seekers but only 0.330 per listing. This is a designed scenario over a historical sample.

**Follow-up**  What goes wrong if I join individual events to listings by city?

Each event would pair with every ad in that city. Counting those rows would inflate both totals. Aggregating each side first prevents that.

## Q06 · How many distinct seekers were active each month?

**Tables**  `activity_events` · [Open Q06](../sql/analysis/06_monthly_active_users.sql)

```sql
-- One visitor per local month, regardless of visits or number of actions.
SELECT DATE_TRUNC('month', event_timestamp AT TIME ZONE 'Asia/Kolkata')::date AS month_start,
       COUNT(DISTINCT user_id) AS active_users
FROM activity_events
GROUP BY month_start
ORDER BY month_start;
```

**How to explain it**

1. Convert each timestamp to Asia/Kolkata before assigning its month.
2. Use the first local date of the month as a sortable label.
3. Count unique users in each month, regardless of how many events they triggered.

**PostgreSQL output**

| month start | active users |
| --- | --- |
| 2025-01-01 | 632 |
| 2025-02-01 | 914 |
| 2025-03-01 | 1070 |
| 2025-04-01 | 1193 |
| 2025-05-01 | 1564 |
| 2025-06-01 | 1335 |

**Interpretation**  May had the largest active audience with 1,564 users. June fell to 1,335. People who only searched still count as active.

**Follow-up**  Can I sum these six rows to find the six-month audience?

No. Someone active in two months contributes twice. Recount unique IDs across all six months to get 3,463.

## Q07 · How fast did monthly active users grow or decline?

**Tables**  `activity_events` · [Open Q07](../sql/analysis/07_active_user_growth.sql)

```sql
-- All six calendar months have activity. Do not treat gaps as consecutive months.
WITH monthly AS (
    SELECT DATE_TRUNC('month', event_timestamp AT TIME ZONE 'Asia/Kolkata')::date AS month_start,
           COUNT(DISTINCT user_id) AS active_users
    FROM activity_events
    GROUP BY month_start
), comparison AS (
    SELECT month_start, active_users,
           CASE WHEN LAG(month_start) OVER w = month_start - INTERVAL '1 month'
                THEN LAG(active_users) OVER w END AS previous_users
    FROM monthly
    WINDOW w AS (ORDER BY month_start)
)
SELECT month_start, active_users, previous_users,
       ROUND(100.0 * (active_users - previous_users) / NULLIF(previous_users, 0), 2) AS growth_pct
FROM comparison
ORDER BY month_start;
```

**How to explain it**

1. Build a monthly series of unique users in local time.
2. LAG reads the previous row in month order. The CASE checks that it is exactly one calendar month earlier.
3. Divide the difference by the earlier count and multiply by 100. A missing or zero baseline gives null.

**PostgreSQL output**

| month start | active users | previous users | growth pct |
| --- | --- | --- | --- |
| 2025-01-01 | 632 | — | — |
| 2025-02-01 | 914 | 632 | 44.62 |
| 2025-03-01 | 1070 | 914 | 17.07 |
| 2025-04-01 | 1193 | 1070 | 11.50 |
| 2025-05-01 | 1564 | 1193 | 31.10 |
| 2025-06-01 | 1335 | 1564 | -14.64 |

**Interpretation**  May grew 31.10% over April. June declined 14.64% from May. January has no observed prior month.

**Follow-up**  Why apply LAG after counting users?

Before aggregation, a row represents an event. LAG would read a previous event, not the prior monthly total.

## Q08 · How many sessions progress from search to viewing and then contact?

**Tables**  `activity_events` · [Open Q08](../sql/analysis/08_session_funnel.sql)

```sql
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
```

**How to explain it**

1. Count unique session IDs separately for search, property_view and contact_seller. Multiple views still count once.
2. Divide viewing sessions by searches, then contacting sessions by viewing sessions.
3. Divide contacts by searches to measure end-to-end conversion. No shortlist is required.

**PostgreSQL output**

| searches | views | contacts | search to view pct | view to contact pct | search to contact pct |
| --- | --- | --- | --- | --- | --- |
| 10350 | 8223 | 1291 | 79.45 | 15.70 | 12.47 |

**Interpretation**  Of 10,350 sessions, 8,223 reached a view and 1,291 led to contact. The largest relative loss is after viewing. Only 15.70% of viewing sessions converted.

**Follow-up**  Do filtered counts prove that the events occurred in order?

No. The separate Phase 3 validation ensures each session starts with search and contact follows a view of the same ad. Without those checks, compare the timestamps explicitly.

## Q09 · Which device has the higher six-month visitor conversion rate?

**Tables**  `activity_events`, `users` · [Open Q09](../sql/analysis/09_enquiry_conversion_by_device.sql)

```sql
-- Count each active seeker once per device. A contact creates exactly one lead.
WITH people AS (
    SELECT u.device_type, COUNT(DISTINCT e.user_id) AS active_users,
           COUNT(DISTINCT e.user_id) FILTER (WHERE e.event_type = 'contact_seller') AS enquirers
    FROM activity_events AS e
    JOIN users AS u ON u.user_id = e.user_id
    GROUP BY u.device_type
)
SELECT device_type, active_users, enquirers,
       ROUND(100.0 * enquirers / NULLIF(active_users, 0), 2) AS conversion_pct
FROM people
ORDER BY device_type;
```

**How to explain it**

1. Attach the user's single device to each event using user_id.
2. For each device count distinct active users and distinct people with at least one contact. Repeated enquiries still count once per person.
3. Divide enquirers by active users for that same device over all six months.

**PostgreSQL output**

| device type | active users | enquirers | conversion pct |
| --- | --- | --- | --- |
| desktop | 1088 | 342 | 31.43 |
| mobile | 2375 | 692 | 29.14 |

**Interpretation**  Desktop converted 342 of 1,088 visitors (31.43%). Mobile converted 692 of 2,375 (29.14%). Mobile produced more people enquiring because it had a larger audience.

**Follow-up**  Why is this rate higher than session conversion?

A person can return several times. One successful contact makes that person a converter for the entire period, even after several unsuccessful visits.

## Q10 · Which property cities received the most enquiries?

**Tables**  `properties`, `leads` · [Open Q10](../sql/analysis/10_enquiries_by_city.sql)

```sql
-- Attribute submissions to the advertised property. Preserve cities with no leads.
SELECT p.city, COUNT(l.lead_id) AS enquiries
FROM properties AS p
LEFT JOIN leads AS l ON l.property_id = p.property_id
GROUP BY p.city
ORDER BY enquiries DESC, p.city;
```

**How to explain it**

1. Begin with all sampled ads. Left join their leads on property_id.
2. Group by the listing's city and count non-null lead IDs. An ad with no leads contributes zero.
3. Order cities by total enquiries. This counts submissions, including repeated seekers.

**PostgreSQL output**

| city | enquiries |
| --- | --- |
| Bangalore | 272 |
| Mumbai | 221 |
| Pune | 221 |
| New Delhi | 175 |
| Hyderabad | 165 |
| Kolkata | 121 |
| Chennai | 116 |

**Interpretation**  Bangalore received 272 submissions. Mumbai and Pune each received 221. Across all cities the counts reconcile to 1,291 leads.

**Follow-up**  Why not count every joined row?

A left join leaves one placeholder row for a property with no enquiry. COUNT(*) would count that placeholder. COUNT(lead_id) ignores it.

## Q11 · Which ads occupy the top three enquiry ranks in each city?

**Tables**  `leads`, `properties` · [Open Q11](../sql/analysis/11_top_properties_by_city.sql)

```sql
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
```

**How to explain it**

1. Join each lead to its ad. Count enquiries per city and property. Only contacted properties enter the ranking.
2. DENSE_RANK restarts within each city. Order only by descending enquiry count inside the window so ties keep the same rank.
3. Keep ranks 1–3. Order tied rows by ID only after ranking.

**Number of listings at each rank, including ties**

| City | Rank 1 | Rank 2 | Rank 3 |
| --- | ---: | ---: | ---: |
| Bangalore | 5 | 28 | 201 |
| Chennai | 2 | 11 | 88 |
| Hyderabad | 1 | 1 | 1 |
| Kolkata | 1 | 11 | 96 |
| Mumbai | 2 | 2 | 3 |
| New Delhi | 20 | 135 | 0 |
| Pune | 1 | 1 | 3 |

The local output contains one row per ranked listing. Grouping by city and rank shows why a top-three query can return hundreds of rows. New Delhi had only two distinct positive enquiry counts.

**Interpretation**  The query returns 613 ads, including five Bangalore ads tied at rank one with three contacts each. The highest Hyderabad count was nine. Low counts create many ties, so rankings alone are weak evidence of listing quality.

**Follow-up**  How would you return exactly three ads per city?

Use ROW_NUMBER ordered by enquiries descending and property_id ascending, then keep the first three if available. The ID breaks ties arbitrarily. DENSE_RANK preserves them.

## Q12 · What share of active seekers returned on another day?

**Tables**  `activity_events` · [Open Q12](../sql/analysis/12_returning_user_rate.sql)

```sql
-- Returning means active on at least two different IST dates within January to June.
WITH visits AS (
    SELECT user_id, COUNT(DISTINCT (event_timestamp AT TIME ZONE 'Asia/Kolkata')::date) AS days_active
    FROM activity_events
    GROUP BY user_id
)
SELECT COUNT(*) AS active_users,
       COUNT(*) FILTER (WHERE days_active >= 2) AS returning_users,
       ROUND(100.0 * COUNT(*) FILTER (WHERE days_active >= 2) / NULLIF(COUNT(*), 0), 2)
           AS returning_pct
FROM visits;
```

**How to explain it**

1. Convert timestamps to IST dates and count distinct dates per user.
2. A user returns if active on at least two different dates anywhere in the six-month window. Same-day actions count as one day.
3. Divide returning users by all users with at least one event. Inactive accounts are outside this denominator.

**PostgreSQL output**

| active users | returning users | returning pct |
| --- | --- | --- |
| 3463 | 2397 | 69.22 |

**Interpretation**  2,397 of 3,463 active users returned on another day, or 69.22%. A late signup has fewer chances to return.

**Follow-up**  Is this a monthly retention measure?

No. A second visit within the same month qualifies. Monthly retention would define a starting cohort and measure who returned in a specific later month.

## Q13 · How much promotion revenue did the platform collect each month and how did it change?

**Tables**  `payments` · [Open Q13](../sql/analysis/13_monthly_revenue_growth.sql)

```sql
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
```

**How to explain it**

1. Group by payment_date, which already represents the local calendar day.
2. Sum successful charges only. Failed attempts add zero so an observed month with only failures still appears.
3. Use LAG on monthly totals. Report the change relative to the previous consecutive month if its receipts were positive.

**PostgreSQL output**

| month start | revenue inr | previous inr | growth pct |
| --- | --- | --- | --- |
| 2025-01-01 | 154890.00 | — | — |
| 2025-02-01 | 140893.00 | 154890.00 | -9.04 |
| 2025-03-01 | 146882.00 | 140893.00 | 4.25 |
| 2025-04-01 | 159880.00 | 146882.00 | 8.85 |
| 2025-05-01 | 175865.00 | 159880.00 | 10.00 |
| 2025-06-01 | 117908.00 | 175865.00 | -32.96 |

**Interpretation**  Revenue peaked at ₹175,865 in May before falling 32.96% to ₹117,908 in June. Across six months it was ₹896,318. These are simulated seller payments, unrelated to home sale amounts.

**Follow-up**  What if there are no payment records for a whole month?

That month has no row. The consecutive-month check leaves the following growth rate blank. Check data coverage before interpreting the gap as zero.

## Q14 · Which premium plan earned more revenue and which had the higher payment success rate?

**Tables**  `payments` · [Open Q14](../sql/analysis/14_plan_performance.sql)

```sql
-- All attempts form the denominator. Only successful charges earn platform revenue.
SELECT plan_type, COUNT(*) AS attempts,
       COUNT(*) FILTER (WHERE payment_status = 'success') AS successes,
       ROUND(100.0 * COUNT(*) FILTER (WHERE payment_status = 'success')
             / NULLIF(COUNT(*), 0), 2) AS success_pct,
       SUM(CASE WHEN payment_status = 'success' THEN amount_inr ELSE 0 END) AS revenue_inr
FROM payments
GROUP BY plan_type
ORDER BY revenue_inr DESC, plan_type;
```

**How to explain it**

1. Group all payment attempts by plan, including failed rows.
2. Count successful attempts and divide by all attempts within each plan.
3. Sum only successful amounts. Compare totals alongside the number of attempts.

**PostgreSQL output**

| plan type | attempts | successes | success pct | revenue inr |
| --- | --- | --- | --- | --- |
| featured | 519 | 467 | 89.98 | 466533.00 |
| spotlight | 231 | 215 | 93.07 | 429785.00 |

**Interpretation**  Featured earned ₹466,533 from 467 successful attempts. Spotlight earned ₹429,785 from 215 successes. Spotlight had the higher success rate, but the more frequently attempted Featured plan earned more.

**Follow-up**  Why not filter out failed payments in WHERE?

Then all remaining attempts would be successful, so the computed success rate would always be 100% for plans with sales.

## Q15 · Where did conversion change between April and May, by device and stage?

**Tables**  `activity_events`, `users` · [Open Q15](../sql/analysis/15_april_may_conversion.sql)

```sql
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
```

**How to explain it**

1. Use an inclusive April 1 and exclusive June 1 boundary in IST. Attach each event to one device via user_id.
2. GROUPING SETS produces month-by-device rows and overall month rows in one pass. Read the all rows separately from the device rows.
3. Count events, distinct people and distinct sessions independently. Compare unique enquirers with visitors and each funnel stage with its previous stage.
4. Subtract April's rate from May's rate in percentage points. Compare counts separately to explain the net loss.

**PostgreSQL output, split into counts and percentages for readability**

| month start | device type | events | active users | enquirers | searches | views | contacts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-04-01 | all | 5289 | 1193 | 233 | 1750 | 1417 | 248 |
| 2025-04-01 | desktop | 1631 | 371 | 70 | 539 | 443 | 73 |
| 2025-04-01 | mobile | 3658 | 822 | 163 | 1211 | 974 | 175 |
| 2025-05-01 | all | 7108 | 1564 | 159 | 2450 | 1937 | 167 |
| 2025-05-01 | desktop | 2045 | 465 | 75 | 706 | 556 | 80 |
| 2025-05-01 | mobile | 5063 | 1099 | 84 | 1744 | 1381 | 87 |

| month start | device type | user conversion pct | search to view pct | view to contact pct | session conversion pct |
| --- | --- | --- | --- | --- | --- |
| 2025-04-01 | all | 19.53 | 80.97 | 17.50 | 14.17 |
| 2025-04-01 | desktop | 18.87 | 82.19 | 16.48 | 13.54 |
| 2025-04-01 | mobile | 19.83 | 80.43 | 17.97 | 14.45 |
| 2025-05-01 | all | 10.17 | 79.06 | 8.62 | 6.82 |
| 2025-05-01 | desktop | 16.13 | 78.75 | 14.39 | 11.33 |
| 2025-05-01 | mobile | 7.64 | 79.19 | 6.30 | 4.99 |

**Interpretation**  Mobile contacts fell from 175 to 87. Desktop rose from 73 to 80. The net change was −81. The largest mobile stage decline was view to contact, down 11.67 percentage points. The simulation does not establish a UI problem.

**Follow-up**  Why can't I average the two device conversion percentages?

The audiences differ in size. Use the all row or divide the combined distinct enquirers by combined distinct visitors. Here each person has one fixed device.
