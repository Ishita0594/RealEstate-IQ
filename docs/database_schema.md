# Phase 3 · Five PostgreSQL tables

[Schema SQL](../sql/schema/01_tables.sql) · [Simulation rules](synthetic_data.md) · [KPI dictionary](kpi_dictionary.md)

A primary key (PK) uniquely identifies one record. A foreign key (FK) ensures its parent exists. The column lists below are also the exact CSV headers, in order. Only property attributes are sourced from Kaggle. All other tables are synthetic.

| Table | One row represents | Rows | Columns in file order |
| --- | --- | ---: | --- |
| properties | One historical advertisement | 7,500 | property_id, city, asking_price_inr, area_sqft, bhk |
| users | One registered seeker | 5,000 | user_id, signup_date, preferred_city, device_type, budget_inr, preferred_bhk |
| activity_events | One action within a visit | 30,779 | event_id, user_id, property_id, session_id, event_type, event_timestamp |
| leads | One seller contact | 1,291 | lead_id, user_id, property_id, lead_timestamp, lead_status |
| payments | One seller-side premium listing attempt | 750 | payment_id, property_id, plan_type, amount_inr, payment_date, payment_status |

## Relationships

- The first column of each table is its integer PK. User and property IDs can repeat in the child tables.
- **users → activity_events and leads** via user_id. The preference and device belong to the user. A registered seeker may have no visits.
- **properties → activity_events, leads and payments** via property_id. A search has no ad ID. Views, shortlists, contacts, leads and payments require one. Retain all 456 null BHK values in properties.
- **activity_events → leads** also uses a composite FK. The combination of user_id, property_id and lead_timestamp must match the event's user_id, property_id and event_timestamp. Both combinations are unique. Python checks that the linked event is contact_seller and that every contact has one lead. This keeps the requested columns without another table.
- A session_id groups actions by one user. One opening search, increasing times, an earlier matching view and at most one final contact are checked before loading.

Store event and lead times as TIMESTAMPTZ. Use Asia/Kolkata when grouping them. Signup and payment dates have day precision. Prices and amounts are numeric INR. The database checks action names, status codes, plan amounts and positive values. See the [loader](../src/realestate_iq/ingestion/load_postgres.py) for transactional loading.

## Why payments stand alone

A seller pays to promote an ad. The buyer's user_id is unrelated. Joining one payment to every property view would count the same payment many times. Total successful amounts directly from payments. The data has neither seller IDs nor property sale amounts.

## CSV use

Import the five UTF-8 files in data/exports. Use whole-number identifiers, numeric INR, date fields for signup and payment and offset-aware timestamps for events and leads. Retain blank values. Use one-way relationships from users and properties to their corresponding child tables. Avoid a second active path between events and leads in Power BI. Count searches using the user's preferred city because the property key is blank on those rows. Keep row-level data and local database files outside Git.
