# Project roadmap

**Phase 7 · Portfolio preparation** — The [Power BI project](powerbi_guide.md) and [Streamlit dashboard](dashboard_guide.md) share the existing exports and definitions from the [15 PostgreSQL reports](business_questions.md). See the [EDA notebook](../notebooks/marketplace_eda.ipynb) and [case studies](business_case_studies.md) for supporting analysis. Publication and deployment await separate approval.

| Step | What to do | Why this approach | Business value and verification |
| --- | --- | --- | --- |
| 1. Define the problem and select a source | Specify two cases, five tables and 15 questions. Compare Kaggle sources. | Keep the scope small enough to explain end to end | Confirm that the proposed source can support city comparisons. Obtain dataset approval. |
| 2. Clean the approved listings | Inspect the raw file with Pandas. Standardize cities, sale prices and areas. Review duplicates and sample 5,000–10,000 eligible ads. | Real cleaning choices are more instructive than an oversized dataset | Report retained rows, city coverage, missing values and exclusion reasons. Check a few conversions manually. |
| 3. Simulate and load | Use a fixed seed to generate about 5,000 seekers and 30,000 ordered events. Derive leads and simulate seller plan attempts. Load five PostgreSQL tables. | User behavior is unavailable in the listing file | Verify event order, links, payment statuses and CSV counts. Repeat the run to check reproducibility. |
| 4. Analyze and export | Update the earlier 15 SQL drafts for Phase 3 fields before running them. Explore distributions with Pandas and check the existing five CSV exports. | Shared definitions make SQL and Power BI results comparable | Reconcile one city, one month and full payment totals. Document both case studies, including contrary evidence. |
| 5. Present the decisions | Build exactly three Streamlit pages using Plotly. Add short explanations, limitations and conditional actions. | A reviewer should follow the reasoning from chart to action | Test filters and empty states. Prepare a short GitHub walkthrough. Review source rights and secrets before any public release. |
| 6. Power BI reporting | Import the five CSVs into Desktop. Build three pages with six slicers, a reporting calendar and DAX measures. | Practise dimensional modelling and reusable measures | Reconcile all default cards and compare slicer combinations with Pandas. Keep the PBIX and working folder private. |
| 7. Prepare for release | Check the source license and Git history. Run the [fully synthetic demo](publication.md) in a clean environment. | Keep linked data private while demonstrating the analysis | Compare filters and KPIs with each version's own benchmarks. Obtain separate approvals for repository publication and public hosting. |

## Interview checklist for every major implementation

1. **What** did I build, and what does one row or mark represent?
2. **Why** did I choose this method or denominator?
3. **Business use** — who could act on it and what metric would they check next?
4. **Evidence** — how did I verify it, and what can it not establish?

For example, Q05 counts searchers and listings separately before joining by city. This avoids multiplying each search by every ad. Operations can prioritize cities for investigation, but the ratio alone cannot prove a housing shortage.
