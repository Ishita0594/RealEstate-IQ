# KPI dictionary for SQL, Streamlit and Power BI

The [DAX reference](../powerbi/dax_measures.md) implements these definitions as numeric measures. DAX rates return fractions and the percentage format applies the factor of 100 once. In both reports the returning rate keeps the full window for the selected device. The [Power BI model](../powerbi/data_model.md) uses a shared date dimension for the three facts.

These definitions describe how to count the [simulated activity](synthetic_data.md). They are not claims about any real platform. Report complete calendar months in Asia/Kolkata. Use intervals including the start and excluding the next month. Recalculate unique counts for the selected period. Never add monthly unique counts to estimate six-month reach.

All percentage metrics are 100 × numerator / denominator. Show unavailable for zero denominators. Keep observed zero counts. Round only the displayed result.

The [demo](publication.md) uses these formulas with fictional inventory. All specific study counts below refer to the original local inputs.

## Inventory and demand

| Metric | How to count | Reason |
| --- | --- | --- |
| Sample supply | Count property IDs by city in the fixed 7,500-row sample | Provide a stable reference, including unseen ads |
| Cities | Distinct city names among matching ads | Check how many markets remain after filtering |
| Typical asking price | Median asking_price_inr across sampled ads in the city | Limit sensitivity to expensive ads |
| Average ask per sq ft | Mean of each ad's INR asking price divided by its positive area in sq ft, grouped by city | Compare equal-weight listing rates. Area basis can vary |
| Median ask by BHK | Middle asking price in each configuration across cities, with a separate Unknown group for 456 ads | Show sample sizes and avoid imputing room counts |
| Searchers per listing | Distinct users with any event in the period by preferred_city (every session starts with a search) / sampled ad count in that city | Compare simulated interest against the historical sample. Flag missing supply separately |
| Unseen inventory share | Percentage of sample ads in a city with no property_view during the period | Check inventory visibility |

The [dashboard](dashboard_guide.md) calculates the overall median and mean directly from selected ads. Cities with no matching ads do not contribute to the city count. The city demand ratio always uses the full BHK mix.

Supply and asking prices use historical Kaggle ads. Demand and visibility combine simulated behavior and those ads. Search preferences are fixed per user. Search results are not logged. A search without a view does not establish that there were no matching ads.

## Journey and enquiries

| Metric | How to count | Reason |
| --- | --- | --- |
| Activity | Count event IDs, including search, property_view, shortlist and contact_seller | Measure action volume |
| Monthly active users | Distinct users with any event in a local calendar month, including search only | Measure people reached |
| Monthly growth | 100 × (current − prior) / prior for active users or successful revenue in consecutive calendar months | Leave January, missing comparisons and zero baselines unavailable |
| Returning user rate | Percentage of the 3,463 distinct six-month active users seen on at least two different IST dates over the entire window | Measure repeat use. This is not cohort retention |
| Top property ranks | Count accepted leads per contacted ad, then rank within property city using DENSE_RANK descending | Preserve all ties in the first three distinct enquiry levels |
| Sessions | Distinct session IDs with a search | Count visits, including immediate exits |
| Search-to-view rate | Percentage of sessions with at least one property_view | Check discovery |
| Shortlist rate | Percentage of viewing sessions with a shortlist | Track optional saving behavior |
| View-to-contact rate | Percentage of viewing sessions with a contact_seller event | Check the step after viewing |
| Session conversion | Percentage of all search sessions ending in a contact | Include visits that never reach a view |
| Enquiries | Count lead IDs by lead_timestamp | Count accepted contacts once. Never add contacts and leads |
| Enquirers | Distinct user IDs with a lead in the period | Separate people from repeat enquiries |
| Visitor conversion | Percentage of distinct visitors who enquired in the period | Primary scenario A measure. Filter both counts to the same device for device comparisons |

In Q08 and Q15 searches, views and contacts count distinct sessions reaching each step. Here each contact also represents one enquiry. In Q09 and Q15 the visitor denominator is distinct active seekers, including search-only visitors. Q10 and Q11 attribute enquiries to the property city. Shortlisting is optional. Count each session once per step even with repeated views. Conversion change is the later percentage minus the earlier percentage in percentage points. Lead status is a simulated snapshot at the end of June. A qualified lead does not confirm a sale.

## Seller monetization

| Metric | How to count | Reason |
| --- | --- | --- |
| Payment attempts | Count payment IDs across both successful and failed charges in the selection | Size the denominator and measure checkout volume |
| Platform revenue | Sum amount_inr where payment_status = success, by payment_date. Zero if none succeeded | Count successful premium listing payments only |
| Premium purchases | Count successful payment IDs | Measure purchase volume |
| Promoted listings | Distinct property IDs with a successful payment | Measure advertising reach without assuming seller identity |
| Average successful purchase | Platform revenue / premium purchases | Compare paid plan value |
| Payment success rate | Percentage of all plan attempts with payment_status = success | Compare payment completion by plan |
| Payment failure rate | Percentage of payment attempts with failed status | Monitor checkout failures using all attempts as denominator |

Use the same plan and time filters for numerator and denominator. Property asking prices never contribute to revenue. No seller identity, profit, refunds, attribution to buyers or completed housing transactions can be inferred.
