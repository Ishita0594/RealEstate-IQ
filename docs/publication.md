# Data sources and release notes

Developed by Ishita Jain

RealEstate IQ is an independent analytics portfolio project combining historical property listings with simulated marketplace activity to demonstrate business intelligence and product analytics.

## What can be shared?

Rakkesh Aravind G (rakkesharv) uploaded [Housing Real Estate Data from Indian Cities, version 2](https://www.kaggle.com/datasets/rakkesharv/real-estate-data-from-7-indian-cities/versions/2). The [Kaggle metadata](https://www.kaggle.com/api/v1/datasets/view/rakkesharv/real-estate-data-from-7-indian-cities) lists **CC0: Public Domain** and describes scraping an unnamed site. The [CC0 1.0 deed](https://creativecommons.org/publicdomain/zero/1.0/) allows copying, modification and redistribution, including commercial use, to the extent the contributor can waive those rights. Attribution here documents provenance. CC0 gives no guarantee over third-party rights, privacy or the underlying site's terms.

The original ads' rights could not be independently established. The project therefore takes the following conservative approach. This assessment applies to this release only.

| Material | Release decision | Reason |
| --- | --- | --- |
| Kaggle download, cleaned sample and row-level query outputs | Local only | Cleaning and dropping free text do not resolve underlying rights. |
| Five local exports, including generated activity | Local only | Budgets, visits and payments can depend on real listing attributes or reference source IDs. |
| Imported PBIX, model cache, working PBIP and report PDF | Local only | An import may contain the underlying rows. Working files can contain machine paths and metadata. |
| Source PBIP, report definitions, DAX, SQL and Python | Include | The shared definitions contain logic and a relative input placeholder. They omit imported rows and credentials. |
| Report previews, case studies and notebook | Include aggregate views only | Original charts show summary counts, rates and prices. No ad text, addresses, listing-level extracts or personal identifiers are needed. |
| Streamlit demo | Include the generator | Fictional listings are created in memory from explicit assumptions. Nothing is downloaded or written to the export directory. |

## Compare the two versions

Both use the [same definitions](kpi_dictionary.md) for January through June 2025 in India time. The dates apply to simulated activity alone. Power BI and the SQL discussion use the original study. Streamlit chooses the demo when none of the five named CSVs exist. A partial set stops the app.

| Measure | Local study | Standalone demo |
| --- | ---: | ---: |
| Listings across seven cities | 7,500 historical | 7,500 fictional |
| Unknown BHK | 456 | 456 |
| Median asking price | ₹63,00,000 | ₹85,32,500 |
| Registered / active users | 5,000 / 3,463 | 5,000 / 3,463 |
| Events | 30,779 | 30,812 |
| Search sessions | 10,350 | 10,350 |
| Enquiries | 1,291 | 1,280 |
| Session conversion | 12.47% | 12.37% |
| April → May enquiries | 248 → 167 | 255 → 171 |
| May mobile session conversion | 4.99% | 5.16% |
| Hyderabad seekers per ad | 1.571 | 0.978 |
| Successful charges / attempts | 682 / 750 | 682 / 750 |
| Seller plan receipts | ₹896,318 | ₹895,318 |

The [demo generator](../src/realestate_iq/simulation/demo.py) uses seed 7, invented city counts and illustrative per-square-foot rates. It draws one to five bedrooms, varies floor area and price, then masks 456 configurations at random to exercise the Unknown filter. These inputs have no valuation purpose. Both versions use [seed 42 for behavior](synthetic_data.md). Different inventory changes the affordable options. This changes the sequence of random draws, including later plan purchases. The same formulas can therefore give different results.

## Release checks

1. Check the authenticated GitHub account and the intended owner **Ishita0594**. Keep the private development history local. Use only the reviewed release tree and GitHub no-reply commit identity. Obtain approval before creating a public repository or pushing.
2. In a clean checkout follow the [quick start](../README.md#run-the-dashboard). Confirm there are no CSVs, local settings, secrets or imported models. Tests that require private data skip automatically.
3. After separate deployment approval follow the [Community Cloud guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy). Select **Ishita0594/RealEstate-IQ**, branch **main**, file **streamlit_app.py** and **Python 3.14** in Advanced settings. Leave secrets empty. Complete sign-in in the browser only.
4. Test the hosted URL in a fresh browser session. Confirm the demo label, five market charts, five customer charts and four revenue charts. Check Hyderabad and Unknown BHK, May on Mobile, and a single promotion plan. Clear and reset the filters. Compare against the demo column before adding the live link to the README. Keep Power BI private.
