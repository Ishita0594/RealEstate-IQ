# Phase 3 · Synthetic marketplace data

**Period** — 1 January through 30 June 2025, India time (Asia/Kolkata). July 1 is excluded. These dates are a fictional reporting window. The 7,500 [historical property ads](property_cleaning.md) are a fixed reference sample. Their appearance here says nothing about availability in 2025.

**Boundary** — only the property attributes came from the approved Kaggle file. All people, preferences, actions, leads, plan prices and payments are simulated. The two scenarios below were built in deliberately. They are checks on the generator, not discovered market trends.

## How the generator works

[Python code](../src/realestate_iq/simulation/generate.py) uses Pandas and a NumPy random generator with seed 42. Stable input order, the same package versions and the same sequence of random draws reproduce the CSVs. It checks the Phase 2 file fingerprint first and copies it byte for byte. The original and all 456 blank BHK fields remain unchanged.

### 1. Give each synthetic seeker a shopping preference

Create 5,000 IDs without names or contact details. The first 400 register on January 1 so visits can start on January 2. Other signup dates are drawn uniformly from January 1 through June 29. A signup has one device, around 70% mobile and 30% desktop. Preferred BHK is 1, 2, 3 or 4 with probabilities 19%, 46%, 28% and 7%.

Set the budget from the city's median asking price times a positive random factor. The factor follows a lognormal distribution with log mean 0 and log standard deviation 0.5. This allows a few larger budgets. Round to whole lakhs and limit the range to ₹10 lakh–₹5 crore. These are illustrative choices, not a profile of actual buyers.

### 2. Schedule visits and match ads

| Month in 2025 | Jan | Feb | Mar | Apr | May | Jun |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scheduled sessions | 1,250 | 1,500 | 1,650 | 1,750 | 2,450 | 1,750 |

Each visit belongs to one user, starts between 07:00 and 22:59 and happens at least one calendar day after signup. Each user can visit at most once per day. Choose a relative activity weight of 0, 1 or 3 with probabilities 8%, 66% or 26%. Triple the weight during the first 45 days after signup. This creates inactive accounts and repeat visitors without forcing everyone to enquire.

Each session starts with a search with no property ID. The candidate set contains only ads in the preferred city priced between 45% and 100% of budget. With no match, the session ends. Otherwise, a 79% draw determines whether to view. For 75% of viewing sessions where a matching BHK exists, restrict to that BHK. Other sessions can include ads with any or unknown BHK. Select one to four ads without replacement, capped by availability. The intended probabilities are 38%, 35%, 20% and 7% respectively.

Space views 30–180 seconds apart. After each view allow a 20% chance of shortlisting that ad 10–60 seconds later. The seeker can contact one viewed seller after another 30–180 seconds, even without saving anything. The contact ends the visit. Shortlisting is optional, so it cannot be a mandatory step in the enquiry funnel.

### 3. Derive enquiries and model seller purchases

Create exactly one lead from each contact, preserving the user, ad and timestamp. Contacts in the final three calendar days stay pending. Otherwise assign qualified or unqualified with probabilities 65% and 35%. This is a fictional end-of-period classification. A lead does not mean a property was sold.

Choose 750 different ads for one seller payment attempt each. Pick featured at ₹999 with 70% probability or spotlight at ₹1,999 with 30%. Draw dates uniformly across the period. Each attempt has a 92% success probability. Only successful charges count as platform receipts. There are no buyer payments, commissions, renewals or refunds. The model does not simulate a boost in views caused by a paid plan.

## Scenario checks

### A. More activity, fewer enquiries

The May session target is higher. Normally a viewing session has an 18% chance of contact. In May the probability drops to 6.5% on mobile and 13.5% on desktop. June returns to baseline. These input probabilities use **viewing sessions**. The validation below uses **distinct visitors**, so the numbers differ.

| Simulated check | April | May |
| --- | ---: | ---: |
| Events | 5,289 | 7,108 |
| Distinct visitors | 1,193 | 1,564 |
| Contacts | 248 | 167 |
| Enquirers / visitors | 19.53% | 10.17% |
| Mobile enquirers / mobile visitors | 19.83% | 7.64% |
| Desktop enquirers / desktop visitors | 18.87% | 16.13% |

The decline is larger on mobile as designed. No interface fault or real customer behavior was observed.

### B. High interest relative to sampled inventory

Preferred-city draw weights are Bangalore 22%, Chennai 9%, Hyderabad 13%, Kolkata 8%, Mumbai 18%, New Delhi 13% and Pune 17%. Hyderabad and Mumbai intentionally receive more seekers relative to their share of sampled ads. Count distinct seekers who searched across the full six months using their fixed preferred city.

| City | Active seekers | Sampled listings | Seekers per listing |
| --- | ---: | ---: | ---: |
| Hyderabad | 440 | 280 | 1.57 |
| Mumbai | 604 | 700 | 0.86 |

These ratios combine simulated interest with historical inventory. The denominator reflects the Kaggle sample, not a city's actual available housing.

## Validation and examples

[Validation rules](../src/realestate_iq/simulation/validate.py) check IDs, relationships, dates, ordered visits, eligibility, contact-to-lead equality and allowed plans. [Automated tests](../tests/test_marketplace.py) also compare a new run with all exports byte for byte and reject intentionally broken records. The range checks are design assumptions, not industry conversion benchmarks.

- 3,463 seekers visited and 1,034 distinct seekers enquired. Of 10,350 searches, 8,223 sessions reached a view and 1,291 reached contact. Of these contacts, 844 occurred in visits without any shortlist.
- 682 of 750 attempts succeeded. The other 68 are excluded from revenue. All five CSVs matched PostgreSQL field by field, including after a server restart and repeat load.

A visitor can search, view an affordable ad and contact the seller directly. The lead keeps the same user, listing and timestamp as that contact. A separate promotion payment references the listing only. Joining that charge to every view would inflate revenue.

These counts describe the local study. The [demo](publication.md) also simulates the inventory and runs the same journey rules against it.

## Interview preparation

**Why synthetic data?** The listing file describes ads. It contains no traffic logs, enquiries or premium purchase history. Simulating them makes it possible to practice marketplace measurement without private customer records.

**How did you keep it consistent?** I generated each visit in time order, limited views by city and budget, and made each contact produce one lead. I then checked the CSVs against PostgreSQL and reran the generator with the same seed.

**What are the limits?** The city weights, conversion changes and payment probabilities were chosen for teaching. A realistic sequence helps test the metrics. It cannot establish that a real platform lost conversions, that a city lacks housing or that premium plans work.
