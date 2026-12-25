# RealEstate IQ · Portfolio and interview notes

Developed by Ishita Jain

## Resume bullets

- Cleaned 14,528 historical property ads with Pandas and built a reproducible sample of 7,500 listings across seven cities, preserving 456 unknown BHK values.
- Modeled five PostgreSQL tables and verified 15 SQL reports against Pandas using 30,779 simulated events, 1,291 linked enquiries and 750 seller payment attempts.
- Built three-page Streamlit and Power BI dashboards and traced a simulated 32.66% enquiry decline to 88 fewer mobile contacts, partly offset by seven additional desktop contacts.

## GitHub description

Real estate marketplace analytics with PostgreSQL, Python, Streamlit and Power BI. Explore two simulated business cases, 15 SQL reports and a fully synthetic dashboard demo.

## LinkedIn announcement

What would you check first if a marketplace attracted 31% more visitors but received 33% fewer enquiries?

I built **RealEstate IQ** to practise answering that question. I cleaned a sample of 7,500 historical property ads and simulated the customer journeys and seller payments that a public listing file cannot show.

In my April–May scenario, mobile enquiries fell by 88 while desktop enquiries rose by seven. I would start by measuring mobile form starts, errors and completions before recommending a redesign. In a second case, I compared interest per listing across cities and found that the size of the inventory sample can change the ranking.

I checked 15 PostgreSQL reports against Pandas and built the same three views in Streamlit and Power BI. The standalone demo uses fictional inventory too, so its totals differ from the original study. These scenarios illustrate how I approach a decision. They do not measure a real business.

I’d welcome feedback on the metrics you would use to investigate the drop.

#DataAnalytics #ProductAnalytics #SQL #PowerBI

## 30-second introduction

I built RealEstate IQ to understand how a property marketplace could investigate falling enquiries and uneven inventory. I cleaned 7,500 historical listings and simulated six months of activity because public ads contain no customer journey. I used PostgreSQL and Pandas to verify 15 business questions, then built Streamlit and Power BI dashboards. My main takeaway was how much the answer changes when you count people, sessions or enquiries.

## Two-minute walkthrough

I started with a decision a product manager might face. Traffic is growing, yet fewer people are contacting sellers. Should the team spend more on traffic or investigate the contact process?

The property data came from a historical Kaggle file. I standardized Indian price units, checked prices against floor area and removed exact duplicates. I sampled proportionally across seven cities and kept unknown bedroom counts visible because dropping them would affect some cities more than others.

The file had no visit logs, so I simulated the journeys. A search can end without a view. A visitor can contact a seller without shortlisting. Each contact creates exactly one lead. I kept seller promotion payments separate so a popular listing with many views could never multiply revenue.

I wrote 15 PostgreSQL reports and independently checked the outputs in Pandas. For example, I count distinct users to measure reach, but I divide sessions with a contact by search sessions to measure session conversion. I use the same definitions in Streamlit and Power BI.

In the local scenario, monthly active users rose from 1,193 to 1,564. Enquiries fell from 248 to 167. Mobile lost 88 contacts and desktop gained seven. I would instrument form starts and errors, then compare completion by device and visitor type. The simulation deliberately changed contact probability, so I cannot claim a real defect.

In the second case, Hyderabad had 440 interested users and only 280 sampled ads. I would verify relevant, active inventory by budget before recruiting sellers. A small sample can produce a high ratio. The demo uses fictional properties so anyone can explore these decisions without accessing the source rows.

## Concepts to practise

| Topic | Be ready to explain |
| --- | --- |
| Grain and joins | Why joining payments directly to events can multiply seller revenue. |
| Cleaning and sampling | Lakh and crore conversion, outlier checks, duplicate policy, missing BHK and city coverage. |
| SQL | How Q05 aggregates before joining, Q11 preserves ties with DENSE_RANK and Q13 uses LAG for growth. |
| Product metrics | Distinct reach, repeated activity on separate dates, optional shortlists, session versus user conversion, percentage points versus percentage change. |
| Business diagnosis | Separate traffic mix from stage conversion. Explain what evidence is missing before claiming causality. |
| BI | Filter context, one-way relationships, a shared calendar and why monthly unique users cannot be summed. |
| Reproducibility | Fixed seeds, time zones, primary and foreign keys, SQL and Pandas reconciliation, licensing limits and why the two versions differ. |

[SQL practice](sql_interview_guide.md) · [Case evidence](business_case_studies.md) · [Version comparison](publication.md)
