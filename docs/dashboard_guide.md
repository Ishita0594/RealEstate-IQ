# RealEstate IQ dashboard guide

**Choose the correct benchmark.** The screenshots show the fully synthetic demo in a clean checkout. The figures and examples below refer to the original local study. See the [side-by-side totals](publication.md) before comparing them.

Use the [launch commands](../README.md#run-the-dashboard) and open [the local app](http://127.0.0.1:8501/). Choose a page in the sidebar. Hover over a chart for details. Each filter accepts one value or **All**. If you clear a filter, select a value or click **Reset filters**. The reset applies to the current page.

## Understand the evidence

- **Historical** — The [Kaggle sample](property_cleaning.md) contains 7,500 ads across seven cities. Asking prices describe advertised amounts. The source cannot establish current valuations, closing prices or when the listings were active.
- **Simulated** — Users, actions, enquiries and premium listing payments were [generated for January–June 2025](synthetic_data.md). Dates use India Standard Time. The scenarios are intentional.
- **Mixed** — Seekers per listing combines synthetic preferences with historical ads. A small sample can raise the ratio even if the real city has ample supply.
- **Money** — All prices and payments are INR. One lakh (L) is ₹1,00,000 and one crore is ₹1,00,00,000. Cards round for readability. Calculations use the underlying amounts.

## 1. Market & Executive Overview

[Desktop preview](screenshots/market.jpg) · **Decision** — Where should the inventory team verify coverage before recruiting more sellers?

**City** selects a market. **BHK** selects a bedroom configuration. Unknown keeps the 456 ads without a usable whole-number BHK. The chart labels this group with a question mark. Both filters affect the four cards and the inventory and price charts. An empty combination shows zero listings and cities, with a dash for unavailable prices.

| Card | All listings | How to read it |
| --- | ---: | --- |
| Property listings | 7,500 | Count matching ads, including ads that received no views. |
| Cities | 7 | Count distinct cities in those ads to check geographic coverage. |
| Median asking price | ₹63.00 lakh | The middle asking price across individual ads gives a typical price without averaging city medians. |
| Average price per sq ft | ₹8,181 | Divide each asking price by its positive area, then average those rates. Each ad has equal weight. |

| Chart | Business use |
| --- | --- |
| Property inventory by city | Compare the number of sampled ads before interpreting price or demand differences. |
| Active seekers per listing | Divide distinct active users by all ads in their preferred city. Hover for both counts. This follows Q05 and respects city only. A BHK selection cannot shrink the denominator while leaving all seekers in the numerator. |
| Median asking price by city | Compare typical asking prices in the selected configuration. |
| Median asking price by BHK | Compare bedroom groups in lakh. A small group can have an unstable median. |
| Average asking price per sq ft | Compare price relative to reported area. Sellers may use different definitions of area. |

**Try it.** Bangalore has the most ads (2,325). Hyderabad has 440 simulated seekers and 280 ads, or 1.571 per listing. Select Hyderabad to see its ₹85 lakh median. Verify comparable active ads by locality and budget before acting on the ratio.

## 2. Customer & Product Analytics

[Desktop preview](screenshots/customers.jpg) · **Decision** — At which step and on which device should the product team investigate lost enquiries?

Choose a **Month** and **Device**. Device comes from the simulated user profile. A single month shows one observation on each trend. The returning rate keeps the full six months for the selected device. The April–May comparison always shows both months and devices.

| Card | All activity | What it measures |
| --- | ---: | --- |
| Active users | 3,463 | Count distinct users with an event. Someone visiting twice is one person. Adding monthly counts would duplicate returning users. |
| Property enquiries | 1,291 | Count accepted lead rows. Multiple enquiries from one person count separately. Each lead already corresponds to a seller contact. |
| Returning users | 69.22% | 2,397 of 3,463 active users had activity on at least two distinct local dates. Multiple visits on one day alone do not qualify. |
| Session conversion | 12.47% | 1,291 distinct sessions reached contact out of 10,350 search sessions. Count each session once per step. |

| Chart | Business use |
| --- | --- |
| Monthly active users | Track reach, including visitors who left after searching. |
| Monthly enquiries | Count lead submissions by local month and compare direction with traffic. |
| Session funnel | Follow 10,350 searches to 8,223 viewing sessions to 1,291 contacting sessions. Divide by the previous stage to measure progression. Shortlisting is optional. |
| User conversion by device | Divide distinct people who enquired by active people on that device. Across devices, 1,034 of 3,463 people enquired (29.86%). This answers a different question from the 12.47% of visits that converted. |
| Enquiries by property city | Count leads by the contacted ad’s city. This helps allocate follow-up capacity even when a seeker browses outside their preferred city. |

**Try it.** Compare April and May, then select Mobile. Overall active users rose from 1,193 to 1,564 (+31.10%) while enquiries fell from 248 to 167 (−32.66%). User conversion fell from 19.53% to 10.17%. Mobile view-to-contact fell from 17.97% to 6.30%. Desktop gained seven submissions despite a lower conversion rate. The fixed comparison separates changes in volume from changes in rates. Percentage-point differences use unrounded rates.

## 3. Revenue & Business Insights

[Desktop preview](screenshots/revenue.jpg) · **Decision** — Which promotion plans generate receipts and which may need a checkout review?

**Month** uses the payment date. **Premium plan** selects Featured or Spotlight. Both apply to all four cards and payment charts. The two [case studies](business_case_studies.md) retain their original time and population because the data does not attribute seeker outcomes to seller payments.

| Card | All payments | What it measures |
| --- | ---: | --- |
| Platform revenue | ₹8,96,318 | Sum successful promotion charges. Property values and failed charges contribute nothing. |
| Successful payments | 682 | Count paid attempts, including repeat purchases. Seller identities are unavailable. |
| Payment success rate | 90.93% | Divide 682 successful payments by all 750 attempts to measure completion. |
| Payment attempts | 750 | Include the 68 failures to show checkout volume. |

| Chart | Business use |
| --- | --- |
| Monthly platform revenue | Track successful receipts over time. Hover for exact INR amounts. |
| Monthly revenue growth | Divide the change in revenue by the previous calendar month’s revenue for the same plan selection. January, missing prior values and zero baselines have no comparable percentage. |
| Revenue by premium plan | Compare total successful charges to see the contribution of each plan. |
| Payment success by plan | Compare successful attempts with all attempts for that plan. Check the number of attempts before prioritizing a difference. |

**Try it.** Select Spotlight and May. Receipts are ₹81,959 and growth is +2.50% against April. Scroll to the recommendations. For case A, measure mobile form starts, errors and submissions before changing the flow. For case B, check fresh inventory in Hyderabad and Mumbai before targeting sellers. Neither a technical fault nor a real housing shortage is established here.

## How to explain and verify it

The [entry point](../streamlit_app.py) opens three Streamlit pages. Pandas reads five local exports and caches them until a file changes and the app reruns. The [calculation module](../src/realestate_iq/analytics/dashboard.py) maps one device per user and one city per property. Keeping events, enquiries and payments separate avoids multiplying records when a user visits repeatedly. Each selection recomputes metrics before Plotly draws the charts. PostgreSQL supplies the original analytical definitions and checks, while the dashboard can run offline.

The [KPI dictionary](kpi_dictionary.md) and [SQL guide](sql_interview_guide.md) explain Q01–05 for inventory, Q06–12 and Q15 for behavior, and Q13–14 for payments. The global median uses all individual prices. The Phase 4 reports provide comparison medians by city and BHK. All 12 default cards were also checked directly against PostgreSQL aggregates.

From the repository root, run the [dashboard tests](../tests/test_dashboard.py) in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dashboard.py -v
```

The original dashboard tests require the five exports. The [demo tests](../tests/test_demo.py) run without them. The report comparison uses the saved Phase 4 results in data/analytics when present. The dashboard itself never reads those reports. If the app identifies a missing export, restore the reviewed set using the [setup instructions](reproduction.md#set-up-a-fresh-checkout). Keep the files local.
