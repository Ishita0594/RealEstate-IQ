# Presenting RealEstate IQ in Power BI Desktop

This independent portfolio report combines [historical Kaggle advertisements](property_cleaning.md) with [synthetic activity](synthetic_data.md). The ads have no verified activity window. January–June 2025 applies to the simulation only. All prices and receipts are INR. Developed by Ishita Jain.

## Verified Desktop report

[Market preview](../powerbi/screenshots/market.jpg) · [Customer preview](../powerbi/screenshots/customers.jpg) · [Revenue preview](../powerbi/screenshots/revenue.jpg)

The previews are rendered from the branded Desktop PDF export. Market and Customer show all values. Revenue shows May 2025 with all plans, including ₹175,865 from 135 successful attempts out of 144. The original standalone PBIX is preserved separately with its earlier footer. The tracked project includes the updated author credit. The standalone report opens on Market with all six slicers cleared. Use **powerbi/RealEstate_IQ.pbix** as the main local report. Its contents matched the saved v1 PBIX byte for byte at handoff. Edits to one copy do not update the other.

All 12 cards matched the SQL and Streamlit benchmarks. Seven read-only DAX queries returned 481 checked values across totals, the funnel, cities, months, 74 populated city/BHK pairs, 12 month/device pairs and 12 month/plan pairs. The raw DAX city results can also contain a blank relationship member, which the city visuals exclude. The [model guide](../powerbi/data_model.md) explains why.

In Desktop, Hyderabad plus 3 BHK returned 101 listings and a ₹125 lakh median. The city ratio stayed at 1.571. May plus mobile returned 1,099 users, 87 enquiries and 4.99% session conversion. April plus Spotlight returned ₹79,960 from 40 successful purchases out of 42 attempts. All six slicers were reset before saving.

## Open, refresh and save locally

1. For an existing private copy open **powerbi/RealEstate_IQ.pbix** with Power BI Desktop. Use the three page tabs along the bottom. The import travels with the private report. Review the local source path before refreshing on another machine.
2. For a new build, check that data/exports contains properties.csv, users.csv, activity_events.csv, leads.csv and payments.csv. Leave those files untouched. From the repository root run the following PowerShell command once.

```powershell
.\.venv\Scripts\python.exe powerbi\prepare_local.py
```

3. Double-click **powerbi/local/RealEstate_IQ.pbip**. The [preparation script](../powerbi/prepare_local.py) copies only project definitions into an ignored folder and sets the ExportFolder parameter to this checkout. It refuses to replace a working folder. Reopen an existing copy or rename the closed working folder to preserve any edits before preparing again.
4. Choose **Home → Refresh**. The source project has no imported rows until this step. Wait for all queries to finish. If Desktop shows pending queries, select **Apply changes**. For a moved folder use **Home → Transform data → Edit parameters**, change ExportFolder to the absolute data/exports folder without a trailing slash, apply and refresh. No PostgreSQL login or online service is needed.
5. Check the default figures below. Use **File → Save as → Browse this device**. Choose **Power BI files (*.pbix)** and the powerbi folder. Save as **RealEstate_IQ.pbix**. Choose a new filename if another version needs to be kept. Open the saved report to confirm the imported totals persist. Leave the PBIX, Desktop caches and local project out of Git.

Microsoft documents the [report definition](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report) and [semantic model folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset). The editable project includes both. Keep their relative locations intact.

## Rebuild manually for practice

1. In a blank report follow [Power Query steps](../powerbi/power_query.md) for the five files and the short calendar. In Model view create the eight [relationships](../powerbi/data_model.md). Mark Calendar as the date table using Date. Sort BHK group by BHK order.
2. Add the [DAX measures](../powerbi/dax_measures.md) in order. Use the indicated home tables. Use **View → Themes → Browse for themes** and choose the [RealEstate IQ JSON](../powerbi/RealEstate_IQ.Report/StaticResources/RegisteredResources/RealEstate_IQ.json).
3. Set the page size to 1,440 × 900. Place two dropdown slicers on the navy header, four cards below, two large charts in the middle and the remaining charts below. Keep the case note and data sources visible. Use **Format → Edit interactions** to let slicers control the page and disable cross-filtering from charts. On the market page turn off BHK interaction with the seekers-per-ad visual.
4. Build the three pages below. Use **Calendar[Month]** as a plain field on the two month slicers and trend axes, sorted ascending. Leave slicers unsynced across pages. Filter out the blank city on the market page and on the customer city chart only. A full customer-page filter would remove searches with no property ID.

## Walkthrough

Use the dropdowns to select a value. Hover over the slicer and use the eraser to clear it. Ctrl-click supports multiple selections where enabled. Hover over chart marks for values. Collapse the editing panes or use Fit to page if the text is small. Fixed case notes refer to the full scenario even after filtering.

### Market & Executive Overview

Use properties.city and BHK group for the slicers. The cards count matching listings and cities, show the middle asking price in lakh and average the individual INR per sq ft rates. The inventory, median price and unit price charts compare cities. A separate chart compares median asks by bedroom count, including Unknown.

The seekers-per-ad chart divides distinct active users by sampled inventory in their preferred city, across all configurations. Ask why Bangalore has 2,325 ads while Hyderabad has only 280 and a much higher ratio. The next step would be to verify current inventory by locality and budget before committing to seller outreach.

### Customer & Product Analytics

Use Calendar.Month and users.device_type. Compare the active-user and enquiry lines. The funnel counts search, property-view and contact sessions. It skips optional shortlisting. The device bars count distinct enquirers divided by active people. Use properties.city with Total enquiries for the city chart. Returning users cover the full six months for the selected device.

From April to May there were 371 additional active users and 81 fewer enquiries. User conversion fell from 19.53% to 10.17%. Mobile lost 88 submissions while desktop gained seven. Check the contact form by device. Form errors were never recorded, so the simulation cannot identify a technical cause.

### Revenue & Business Insights

Use Calendar.Month and payments.plan_type. Read total collected INR, successful attempts, completion rate and total attempts together. Successful charges alone enter the trend and plan totals. Growth divides the change by the same plan’s previous calendar month. January has no baseline. Compare plan completion rates alongside volumes. Seller charges do not establish home sales or explain seeker behavior.

## Check the results

In **DAX query view**, create a new query, paste [validation.dax](../powerbi/validation.dax) and run it. The result tabs cover default totals, city and BHK, device by month, plan by month, funnel stages, city demand and monthly totals. Each query supplies its own context independently of the visible page. Compare to [SQL results](sql_interview_guide.md) and [Streamlit](dashboard_guide.md).

| Check | Expected result |
| --- | --- |
| Default market | 7,500 listings, 7 cities, ₹63 lakh median, ₹8,181.05 per sq ft before card rounding |
| Default customer | 3,463 active, 1,291 enquiries, 69.22% returning and 12.47% session conversion |
| Default revenue | ₹8,96,318, 682 successes, 90.93% success and 750 attempts |
| Hyderabad and Unknown BHK | Test separately. Hyderabad has 280 ads and 1.571 seekers per listing. Unknown has 456 ads across cities. Mumbai plus Unknown has 116. |
| April → May on mobile | 822 → 1,099 active users, 175 → 87 enquiries and 14.45% → 4.99% session conversion |
| Spotlight in May | ₹81,959 received, +2.50% growth. Select January for a blank growth comparison. |
| Default funnel | 10,350 search sessions, 8,223 viewing sessions and 1,291 contacting sessions |

## Interview questions

**Why use Import mode?** The report runs on a compact snapshot and works without the local database. Refresh it when the approved exports change.

**What did Power Query do?** It typed the columns, preserved missing values, converted timestamps to Indian local dates and prepared labels. This keeps data preparation consistent across visuals.

**Why single-direction relationships?** A device selection reaches both events and leads. Payments remain independent of seekers. Fact-to-fact joins would duplicate actions and charges.

**How does a measure differ from a calculated column?** A column stores one value per row at refresh. A measure is evaluated for the current filters. BHK group is a row label prepared in Power Query. Median price is a DAX measure because it changes with the selection.

**What is filter context?** A visual for Mobile in May sees only the matching records. CALCULATE changes that context. Returning user rate clears the calendar while keeping the device.

**Why use DIVIDE and DISTINCTCOUNT?** DIVIDE safely returns blank for an undefined rate. DISTINCTCOUNT counts a visitor once even across several visits. The 29.86% user rate and 12.47% session rate answer different questions.

**Why use TREATAS?** It maps the city on the chart to user preferences for that calculation only. It avoids an ambiguous physical link between the two dimensions.

**What would you investigate next?** Check the mobile submission step and confirm fresh, relevant inventory in Hyderabad and Mumbai. These are hypotheses from [simulated cases](business_case_studies.md).
