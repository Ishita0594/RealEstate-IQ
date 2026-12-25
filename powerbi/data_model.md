# Import model and relationship guide

The [Power BI model](RealEstate_IQ.SemanticModel/model.bim) reads the five existing CSVs in Import mode. PostgreSQL remains the source of the analytical benchmarks. The report never queries the server. A local calendar helps all three fact tables use the same definition of a month.

## What one row means

| Table | Role | Rows | Key and business meaning |
| --- | --- | ---: | --- |
| properties | Dimension | 7,500 | property_id identifies a sampled historical advertisement |
| users | Dimension | 5,000 | user_id identifies a simulated seeker with one device and preferred city |
| activity_events | Fact | 30,779 | event_id identifies a simulated action, with session_id grouping visits |
| leads | Fact | 1,291 | lead_id identifies one submitted seller enquiry |
| payments | Fact | 750 | payment_id identifies one attempted premium purchase |
| Calendar | Local date dimension | 181 | Date identifies one day in January–June 2025 |

## Filter paths

Every relationship is active, one to many and single direction from the left column to the right. The model file lists the foreign key first. The arrow below represents how a filter travels.

| One | Many | Why it matters |
| --- | --- | --- |
| properties.property_id | activity_events.property_id | Identify actions on an ad. Search has no property yet. |
| properties.property_id | leads.property_id | Attribute enquiries to the advertised city. |
| properties.property_id | payments.property_id | Identify seller promotion charges for a listing. |
| users.user_id | activity_events.user_id | Slice sessions and active people by device. |
| users.user_id | leads.user_id | Apply the same device to submissions and distinct enquirers. |
| Calendar.Date | activity_events.event_date | Group actions by local day. |
| Calendar.Date | leads.lead_date | Attribute enquiries to the month of contact. |
| Calendar.Date | payments.payment_date | Compare receipts by payment month. |

There are no fact-to-fact joins. Joining each lead to all events by user would count it more than once. A seeker is also not the purchasing seller. The month filter cannot flow back through a fact table and change the count of historical ads. Signup date is unrelated to the active-month slicer.

The city comparison uses the preferred city of each active user. The [DAX measure](dax_measures.md) transfers the city selection with TREATAS and clears property filters on events to retain searches. The BHK slicer has its interaction with this chart disabled. A small historical denominator can increase the ratio. It cannot prove a shortage.

## Source checks and transformations

- Whole numbers cover IDs, budget, price, area, BHK and payment amount. City, device, event type, status and plan are text. The [Power Query queries](power_query.md) promote the UTF-8 headers exactly once and set types explicitly.
- All 456 missing BHK values remain null. BHK group presents Unknown with a separate numeric sort key after 10. The sort key never enters a price calculation.
- The 10,350 missing event property IDs are searches. Keep these for session conversion. Power BI can add a blank relationship member for unmatched keys. It represents no linked property and is separate from the Unknown BHK label.
- Timestamps include an offset. Convert to UTC+05:30 before extracting each date, so a local visit stays on its source day. Signup and payment dates are already calendar dates. Month is the date of the first day of the month formatted as a short month and year.
- Stage labels represent search, viewing and contacting. Shortlists stay in the event table. Funnel sessions excludes saves and counts each session once at each required step.
- The calendar is fixed to the approved simulation. A future expansion needs updated dates, repeat-window wording and case checks. No source CSV or SQL schema changes are required for the current report.

**Quick check** — Hyderabad should have 280 ads and 440 active seekers, giving 1.571 per ad. Compare the city ratio after selecting a BHK. The ratio should remain unchanged. For more checks see the [walkthrough](../docs/powerbi_guide.md).
