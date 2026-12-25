# Business requirements

**Decision** — If a property marketplace gets more traffic and fewer enquiries, where should the product team investigate first? Where might the sample lack relevant listings?

This student portfolio covers Data Analyst, Business Analyst, Product Analyst and Growth Analyst skills. Explain what each step does, why it was chosen and what decision it supports. Keep assumptions and measurement limits visible.

## Current scope

The [property sample](property_cleaning.md) contains 7,500 historical ads. [Six months of synthetic behavior](synthetic_data.md) add 5,000 users, 30,779 activities, 1,291 linked enquiries and 750 seller premium listing payment attempts. Keep these [five tables](database_schema.md) and the same five CSVs for Power BI and Streamlit. Only successful promotion charges count as revenue.

The classroom scenarios below are deliberately simulated. They do not measure real business performance. Phase 4 provides [15 SQL reports](business_questions.md), an [executed EDA notebook](../notebooks/marketplace_eda.ipynb) and [two case studies](business_case_studies.md). Phase 5 presents the same metrics in a local [Streamlit dashboard](dashboard_guide.md) with Plotly charts. It reads the five CSVs directly. PostgreSQL remains the analytical database.

Phase 7 keeps the same pages and KPI formulas. A [separate demonstration](publication.md) generates all five inputs in memory when no exports are present. Keep the historical listings and all linked records local.

## Dashboard pages

Phase 6 mirrors the three pages in [Power BI Desktop](powerbi_guide.md). The five CSV imports share a local calendar. Compare measures and filtered values with the same verified figures. Keep imported files and any machine-specific settings local.

| Page | Decision | Measures to explain |
| --- | --- | --- |
| Market and Executive Overview | Which cities deserve investigation? | Sampled inventory, cities, median ask by city and BHK, mean ask per sq ft and active seekers per listing |
| Customer and Product Analytics | Does the journey differ by device? | Monthly visitors, enquiries, returning users, session funnel, conversion by device and the April–May comparison |
| Revenue and Business Insights | How are seller plans performing and what should be checked next? | Successful receipts, payment volume and success rates, monthly growth and both case studies |

## Case studies for Phase 4

1. **Increasing traffic but declining property enquiries.** Compare complete months, active users and contacts. Examine conversion by device and the search-to-view and view-to-contact steps. Check that repeated visits or a shift in device mix do not explain the difference. No interface fault is directly recorded.
2. **High property demand but insufficient supply in certain cities.** Compare active seekers per listing, budgets, unseen inventory and city sample sizes. Use preferred city for searches. Missing search results cannot be inferred from an exit without viewing. Treat any supply gap as a scenario within this sample.

Use the [KPI dictionary](kpi_dictionary.md) and show denominators. Identify sourced, simulated and mixed measures. Keep inventory independent of date filters. Do not connect payments to seekers, infer a completed housing transaction or present simulated patterns as actual Indian marketplace findings. Keep files private until publication is explicitly requested and reviewed.
