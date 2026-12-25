# Working on RealEstate IQ

Read [the scope](docs/business_requirements.md) and [the metric rules](docs/kpi_dictionary.md) before changes. Check Git status and preserve unrelated work. The user approved rakkesharv's Kaggle v2 file. Follow the [cleaning report](docs/property_cleaning.md) for reproducible inputs and review any source change before use. Keep publication separate from local analysis.

## Keep the analysis explainable

- Use five tables, 15 numbered business queries, three pages and two case studies. Keep a single Python project. Skip extra services, predictive models and experiment infrastructure.
- Explain each major change in everyday language. Describe what it does, why that method fits and which business decision it supports. Include one limitation and a simple check. Keep the roadmap, definitions and code consistent.
- Use short snake_case functions with clear inputs, outputs and docstrings. Prefer straightforward Pandas steps and named intermediate results. Avoid work at import time. Use a fixed seed, date bounds and stable input order for reproducible simulation.
- Write readable PostgreSQL with explicit columns and join keys. Keep the [15 reports](docs/business_questions.md) aligned with their Pandas checks and interview examples. State the unit being counted and why the result matters. Use CTEs to separate steps and windows for comparisons. Bind dynamic values with Psycopg.
- Keep helpers in src/realestate_iq, SQL in sql/ and presentation in app/. Reuse calculations across Streamlit and CSV outputs. Show denominators, date ranges, INR and source labels.

## Protect the evidence

Keep Kaggle listings separate from simulated activity. Never invent property facts or attribute simulated metrics to any real company. Record source version, allowed uses, exclusions and sampling rules. Keep raw files, credentials, addresses, contact details and exports out of Git and logs. Use an ignored .env locally, with read-only credentials for reporting.

Check keys, event order, optional shortlists, lead links and seller payment statuses. Compare SQL results with Pandas. During dashboard work, reconcile displayed figures with the same reports. Validate queries in an isolated database. Report what was actually tested and what remains uncertain. Never invent findings to fit a case study.
