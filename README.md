# RealEstate IQ
### Marketplace Business & Product Analytics

**Developed by Ishita Jain** · **[Open live dashboard](https://realestate-iq.streamlit.app/)** · [Run locally](#run-the-dashboard) · [SQL questions](docs/business_questions.md) · [Case studies](docs/business_case_studies.md) · [Power BI](#power-bi)

RealEstate IQ is an independent analytics portfolio project combining historical property listings with simulated marketplace activity to demonstrate business intelligence and product analytics.

**Why did enquiries fall when traffic grew?** In the original simulation, May attracted 371 additional active visitors but produced 81 fewer enquiries. The project follows that change from the headline KPI to the mobile contact step, then asks where an inventory team should look for gaps in supply.

| 7 cities | 5 relational tables | 15 SQL reports | 2 business cases |
| --- | --- | --- | --- |
| 7,500 sampled ads | 30,779 simulated events | Checked against Pandas | Conversion and inventory |

**Two versions.** The figures above, SQL analysis and Power BI use historical ads and simulated activity. The standalone Streamlit demo generates **all** records, including fictional properties. Its totals differ. [Compare both versions](docs/publication.md).

## Streamlit dashboard

The three pages use Python, Pandas and Plotly. Filter inventory by city and BHK, inspect the funnel by month and device, then compare seller plans. The screenshots below show the fully simulated demo.

![Market overview with synthetic listings and active seekers per listing](docs/screenshots/market.jpg)

<details>
<summary>Customer and product analytics</summary>

![Six-month visitor and enquiry trends in the synthetic demo](docs/screenshots/customers.jpg)

</details>

<details>
<summary>Revenue and business insights</summary>

![Synthetic seller receipts and monthly growth](docs/screenshots/revenue.jpg)

</details>

## Decisions from the original study

| Business question | Evidence from the simulation | Recommended next check |
| --- | --- | --- |
| Why did enquiries decline? | April to May active users grew 31.10% while enquiries fell 32.66%. Mobile lost 88 contacts and desktop gained seven. | Measure form starts, errors and completions by device. Compare new and returning users before changing the form. |
| Where might relevant inventory be scarce? | Bangalore led on total seekers. Hyderabad had 440 seekers for 280 ads, or 1.571 per listing. Mumbai followed at 0.863. | Check live, deduplicated supply by locality, budget and BHK before recruiting sellers. A small sample can raise the ratio. |
| What counts as platform revenue? | 682 of 750 promotion attempts succeeded, yielding ₹896,318. | Track checkout failures separately by plan. Property prices never enter receipts. |

Both [case studies](docs/business_case_studies.md) are intentional scenarios. Neither demonstrates a real defect, market shortage or measured business impact.

## Data and methods

Rakkesh Aravind G (rakkesharv) published [Housing Real Estate Data from Indian Cities, version 2](https://www.kaggle.com/datasets/rakkesharv/real-estate-data-from-7-indian-cities/versions/2). Kaggle lists CC0. The original scraped site's permissions are unclear, so the repository excludes listing files, linked data and the imported PBIX. [Source and release notes](docs/publication.md)

- **Cleaning** — Standardized rupees and area, removed duplicates and excluded conflicting price records. Of 14,528 ads, 14,398 were eligible. Proportional sampling retained 7,500 ads, including 456 with unknown BHK. Asking prices cannot establish sale values. [Cleaning report](docs/property_cleaning.md)
- **Simulation** — NumPy generated 5,000 accounts and six months of journeys. Each contact produced one lead. The January–June 2025 window applies only to simulated behavior. [Rules and tests](docs/synthetic_data.md)
- **SQL** — The [15 PostgreSQL queries](sql/analysis) use joins, CTEs, subqueries and windows. Q05 counts seekers and ads separately before joining. Q11 keeps ties with DENSE_RANK. Q13 uses LAG to compare consecutive months. [Notebook](notebooks/marketplace_eda.ipynb) · [KPI definitions](docs/kpi_dictionary.md)

## Architecture

```mermaid
flowchart LR
  K[Kaggle v2 locally] --> C[Pandas cleaning]
  C --> S[Seeded activity simulation]
  S --> F[Five local CSVs]
  F --> DB[(PostgreSQL)]
  DB --> Q[15 SQL reports]
  F --> V[Pandas reconciliation]
  Q --> V
  F --> P[Power BI and DAX]
  F --> A[Streamlit and Plotly]
  D[Fully simulated in-memory demo] --> A
```

### Database relationships

```mermaid
erDiagram
  users ||--o{ activity_events : performs
  properties o|--o{ activity_events : concerns
  users ||--o{ leads : submits
  properties ||--o{ leads : receives
  properties ||--o{ payments : promotes
```

Search events can omit a property. A lead matches a contact on user, property and time. Payments belong to listings, so joining them to every view would inflate revenue. [Schema and grain](docs/database_schema.md) · [PostgreSQL DDL](sql/schema/01_tables.sql)

## Power BI

The [Power BI project](powerbi/RealEstate_IQ.pbip) includes Power Query, a reporting calendar, six slicers and [19 DAX measures](powerbi/dax_measures.md). These previews come from a Desktop PDF export of the original local study. [Open and validate locally](docs/powerbi_guide.md)

![Power BI market page with Hyderabad at 1.571 seekers per ad](powerbi/screenshots/market.jpg)

<details>
<summary>Customer and product analytics · all months</summary>

![Power BI customer funnel with 1,291 contacts](powerbi/screenshots/customers.jpg)

</details>

<details>
<summary>Revenue and business insights · May 2025 filter applied</summary>

![Power BI May example with 135 successful charges totaling ₹175,865](powerbi/screenshots/revenue.jpg)

</details>

## Run the dashboard

From a clean checkout, use Python 3.14. Create an environment and activate it with the appropriate command for your shell.

```sh
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS or Linux instead
# source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Open [localhost](http://127.0.0.1:8501/). The first load builds the demo in memory. No database, downloads of listing data or credentials are needed. Tests requiring private files skip on a clean checkout. [Dashboard guide](docs/dashboard_guide.md) · [Rebuild the historical study and PostgreSQL analysis](docs/reproduction.md)

[Business requirements](docs/business_requirements.md) · [SQL walkthrough](docs/sql_interview_guide.md) · [Portfolio and interview notes](docs/portfolio.md) · [Roadmap](docs/project_roadmap.md)
