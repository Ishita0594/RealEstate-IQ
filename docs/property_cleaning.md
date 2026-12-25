# From 14,528 advertisements to 7,500 sampled listings

**Source** — Rakkesh Aravind G (rakkesharv), [Housing Real Estate Data from Indian Cities](https://www.kaggle.com/datasets/rakkesharv/real-estate-data-from-7-indian-cities/versions/2), version 2. The [file catalog](https://www.kaggle.com/api/v1/datasets/list/rakkesharv/real-estate-data-from-7-indian-cities) dates the upload to 8 December 2022. Retrieved 24 December 2026, local workstation date. Kaggle lists CC0. The uploader describes scraped ads without identifying the source website. Use for local portfolio analysis, credit the contributor and keep raw files and row-level outputs out of Git. Check underlying permissions before publishing data.

**What the sample represents** — asking prices on historical residential sale ads, with one row per retained advertisement. There are no observed sales, publication dates, customer actions or current availability records. We cannot verify each advertisement or identify every repeat posting.

## Reproduce locally

Download version 2 from the link above and extract the original `Real Estate Data V21.csv` into `data/raw/` without resaving it. From the repository root, after [environment setup](reproduction.md), run in PowerShell:

```powershell
.\.venv\Scripts\python.exe src/realestate_iq/transforms/clean_properties.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [cleaner](../src/realestate_iq/transforms/clean_properties.py) checks the raw file fingerprint before writing two local outputs. The file is 10,897,712 bytes with SHA-256 `23138706c385830ab2861aea37bc7cdabd673f653a668e6ba9e5ba8001534f32`.

- `data/processed/properties.csv` matches the five fields of the PostgreSQL properties table. For Power BI, import as UTF-8 CSV, use whole numbers for IDs, INR, area and BHK, text for city, and retain blank BHK values.
- `data/processed/property_audit.csv` gives raw, excluded, eligible and sampled counts by city. It is a quality check, separate from the five business tables.

## Cleaning decisions

The raw file has nine columns and no empty cells detected by Pandas. Nonempty values can still be ambiguous. Each exclusion is assigned to the first failing check.

| Step | What changed | Why it helps the business |
| --- | --- | --- |
| Exact duplicates | Removed 8 repeated rows across all nine fields | Avoid inflating listing supply. Another 187 rows repeat the other eight fields when description is ignored. These are possible repeats, so we retained them unless another check failed. |
| City | Used the last comma-separated part of Location. All titles end with the same city as their location. Excluded 6 Thane ads. Kept the source label New Delhi. | Preserve the seven-city scope without misclassifying Thane as Mumbai. |
| Residential sale | All 14,528 titles mention sale. Excluded 1 Chennai ad with the ambiguous label Shop Flat. | Keep the price comparison focused on homes. |
| Price conversion | Converted L and Lacs to 100,000 INR, Cr to 10,000,000 INR and k to 1,000 INR. For example, ₹95.45 Lacs becomes ₹9,545,000. | Comparable numeric prices allow budget filters and medians. |
| Cross-check | Excluded 115 ads where area × reported price per sq ft differed from the converted price by over 5% of that price. Three had zero unit price. | Avoid guessing which field is wrong. The tolerance allows for rounding. Both 1% and 10% give the same 115 exceptions. |
| Optional BHK | Parsed only explicit whole-number BHK labels from the start of the title. Kept studios, RK, fractional BHK and ambiguous labels with blank BHK. | Preserve inventory while avoiding invented bedroom counts. 7,044 sampled ads have known BHK. Q04 includes a separate Unknown group. |
| Privacy | Used the one-based CSV record number as property_id. Retained only city, asking price, total area in sq ft and optional BHK alongside it. | Trace rows locally without exposing names, detailed locations or descriptions. ID gaps are expected. |

**Reconciliation** — 14,528 − 8 − 6 − 1 − 115 = 14,398 eligible listings. The other 6,898 eligible ads were outside the sample. They passed the checks.

## Sample and price check

Each city receives its share of 7,500 in proportion to eligible ads. Round down first, then assign remaining places to the largest fractional remainders, breaking ties alphabetically. Shuffle by a fixed seed of 42 and take each city's allocation without replacement. Every city share changed by less than 0.01 percentage point relative to eligible ads.

| City | Raw | Eligible | Sampled | Blank BHK in sample | Median sample ask (₹ lakh) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bangalore | 4,513 | 4,463 | 2,325 | 77 | 77.00 |
| Chennai | 1,595 | 1,590 | 828 | 27 | 58.25 |
| Hyderabad | 540 | 538 | 280 | 1 | 85.00 |
| Kolkata | 1,392 | 1,381 | 719 | 12 | 42.00 |
| Mumbai | 1,353 | 1,343 | 700 | 116 | 90.00 |
| New Delhi | 2,165 | 2,139 | 1,114 | 51 | 60.00 |
| Pune | 2,964 | 2,944 | 1,534 | 172 | 43.00 |
| Thane | 6 | 0 | 0 | — | — |
| **Total** | **14,528** | **14,398** | **7,500** | **456** | **63.00** |

The total median uses all sampled asking prices. The middle half ranges from ₹38 lakh to ₹1.10 crore. Mumbai has 116 blank BHK values out of 700, compared with one out of 280 in Hyderabad. Show coverage with BHK comparisons because the missingness differs by city. The area basis may vary between ads, so avoid interpreting the unit-price check as a valuation.

## Verification and interview takeaway

[Tests](../tests/test_properties.py) cover price units, exclusions, missing BHK, sampling and source totals. In an isolated PostgreSQL database, the original Phase 2 city and BHK checks matched Pandas counts and prices across seven cities and 67 city/BHK groups. No customer or payment data was used. The [Phase 4 reports](business_questions.md) have new numbering and use the median by BHK across cities.

**Why sample proportionally?** Equal numbers per city would increase the apparent share of smaller markets and change future searches-per-listing ratios. Preserving the source mix keeps that choice transparent. The original listing mix may itself be biased, so the sample cannot establish a real supply shortage.
