# Reproduce the original local study

Use these steps only to rebuild the historical analysis. The [synthetic demo](../README.md#run-the-dashboard) works without a download, PostgreSQL or credentials. Review the [source and release notes](publication.md) before acquiring the historical file.

## Set up a fresh checkout

Reference setup is Windows, Python 3.14.5 and PostgreSQL 18.4. Run PowerShell from the repository root. Use these setup commands only on a fresh checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-win-py314.txt
.\.venv\Scripts\python.exe -m pip check
```

For a fresh checkout, follow the [property cleaning instructions](property_cleaning.md) first. If the reviewed data/processed/properties.csv already exists, leave it in place. The [generator](../src/realestate_iq/simulation/generate.py) checks its fingerprint. The [validator](../src/realestate_iq/simulation/validate.py) checks the five tables before writing files.

```powershell
.\.venv\Scripts\python.exe -m src.realestate_iq.simulation.generate
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

This writes five UTF-8 CSVs in data/exports for Streamlit and Power BI. They use the [database column names and types](database_schema.md). The test suite compares newly generated data with the exports. The source, exports, credentials and database storage are local only.

### PostgreSQL

Supply your own local PostgreSQL login and port in an ignored .env based on [.env.example](../.env.example). Use a fresh realestate_iq database owned by the project login, or allow that login to create it. Never share the .env, data/private or data/local_pg folders. Never copy over an existing .env.

```powershell
.\.venv\Scripts\python.exe -m src.realestate_iq.ingestion.load_postgres
```

The [loader](../src/realestate_iq/ingestion/load_postgres.py) validates exported data, creates missing tables and loads empty tables in dependency order. It compares every CSV field to stored rows before committing. Already populated tables are checked without replacing them. A mismatch rolls back table changes. Use a separate fresh database for incompatible older schemas.


## Reproduce Phase 4 with the existing database

From the repository root, with the project database running and the five Phase 3 CSVs in data/exports, use these commands. No regeneration or reload is needed.

```powershell
.\.venv\Scripts\python.exe -m src.realestate_iq.analytics.run_queries
.\.venv\Scripts\python.exe -m src.realestate_iq.analytics.check_results
```

The [exporter](../src/realestate_iq/analytics/run_queries.py) reads the 15 numbered files in [sql/analysis](../sql/analysis) in one read-only transaction. Each output is saved as a matching CSV in data/analytics. These summaries are ignored by Git. The [Pandas check](../src/realestate_iq/analytics/check_results.py) recomputes all 15 results from the Phase 3 CSVs and checks each row, including ties and null baselines. Counts must agree, with rounding tolerance for displayed rates and prices.

To run the notebook again, install the [optional notebook dependencies](../requirements-notebook.txt) inside the project environment using `.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt`. Open the notebook in a Jupyter-compatible editor, choose the project environment and run all cells. It reads only the five local CSVs. No database login is required for the notebook.


## Power BI Desktop

Use the [Power BI walkthrough](powerbi_guide.md) to open the private report, present the three pages and practise interview questions. The [project definition](../powerbi/RealEstate_IQ.pbip) uses a [single-direction model](../powerbi/data_model.md), [Power Query](../powerbi/power_query.md), [19 DAX measures](../powerbi/dax_measures.md) and a [navy and teal theme](../powerbi/RealEstate_IQ.Report/StaticResources/RegisteredResources/RealEstate_IQ.json).

With the five local exports present, run the following once from the repository root to create a working copy. The script sets the input path only in that ignored copy.

```powershell
.\.venv\Scripts\python.exe powerbi\prepare_local.py
```

Open **powerbi/local/RealEstate_IQ.pbip** in Power BI Desktop, choose **Home → Refresh** and check the cards against the [validation queries](../powerbi/validation.dax). Keep the working folder and imported PBIX private. The tracked definitions contain no imported data. The Power BI report and Streamlit app share the same five exports and metric definitions.


## Run the local dashboard

Run the [same entry point](../README.md#run-the-dashboard) with all five exports available. Confirm the sidebar identifies the local study. The default market median should be ₹63 lakh. A partial export set stops the app to prevent accidental mixing.
