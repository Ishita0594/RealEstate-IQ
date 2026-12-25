# 15 PostgreSQL business questions

[Interview guide with full SQL and results](sql_interview_guide.md) · [KPI dictionary](kpi_dictionary.md) · [Scenario interpretations](business_case_studies.md)

Each file is an independent read-only report. Run [the exporter](../src/realestate_iq/analytics/run_queries.py) to write local CSVs in `data/analytics/` with the same filenames and a .csv extension. The queries use the January–June 2025 simulation and historical listing sample.

## Market analytics

1. [How many sampled listings does each city have?](../sql/analysis/01_listings_by_city.sql)
2. [What is the typical asking price in each city?](../sql/analysis/02_median_ask_by_city.sql)
3. [How much does one square foot cost on average in each city’s ads?](../sql/analysis/03_average_price_per_sqft.sql)
4. [How does the median asking price vary by BHK?](../sql/analysis/04_median_ask_by_bhk.sql)
5. [Where is simulated demand high relative to sampled inventory?](../sql/analysis/05_seekers_per_listing.sql)

## Customer and product analytics

6. [How many distinct seekers were active each month?](../sql/analysis/06_monthly_active_users.sql)
7. [How fast did monthly active users grow or decline?](../sql/analysis/07_active_user_growth.sql)
8. [How many sessions progress from search to viewing and then contact?](../sql/analysis/08_session_funnel.sql)
9. [Which device has the higher six-month visitor conversion rate?](../sql/analysis/09_enquiry_conversion_by_device.sql)
10. [Which property cities received the most enquiries?](../sql/analysis/10_enquiries_by_city.sql)
11. [Which ads occupy the top three enquiry ranks in each city?](../sql/analysis/11_top_properties_by_city.sql)
12. [What share of active seekers returned on another day?](../sql/analysis/12_returning_user_rate.sql)

## Revenue and business analytics

13. [How much promotion revenue did the platform collect each month and how did it change?](../sql/analysis/13_monthly_revenue_growth.sql)
14. [Which premium plan earned more revenue and which had the higher payment success rate?](../sql/analysis/14_plan_performance.sql)
15. [Where did conversion change between April and May, by device and stage?](../sql/analysis/15_april_may_conversion.sql)
