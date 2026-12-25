# Two marketplace decisions

**Intentionally simulated scenarios · January–June 2025 · Asia/Kolkata.** The property ads are historical observations. The users, visits, enquiries, plan charges and scenario changes were generated for this project. The results illustrate a diagnostic process. They cannot establish real market conditions.

## A · More visitors, fewer enquiries

**Decision.** Investigate the mobile journey between viewing an ad and contacting its seller first. May brought 371 more distinct visitors than April, yet the marketplace logged 81 fewer enquiries. Mobile lost 88, partly offset by seven more on desktop.

### What changed?

[Monthly growth](../sql/analysis/07_active_user_growth.sql) and [device and session counts](../sql/analysis/15_april_may_conversion.sql) use two complete local months. Contact events equal accepted enquiries because each has one matching lead. Each session can contain only one contact. An enquirer can make more than one visit.

| Measure | April | May | Change |
| --- | ---: | ---: | ---: |
| Events | 5,289 | 7,108 | +34.39% |
| Active users | 1,193 | 1,564 | +31.10% |
| Search sessions | 1,750 | 2,450 | +40.00% |
| Viewing sessions | 1,417 | 1,937 | +36.70% |
| Distinct enquirers | 233 | 159 | −31.76% |
| Enquiries | 248 | 167 | −32.66% |
| Enquirers / active users | 19.53% | 10.17% | −9.36 pp |
| Search → view | 80.97% | 79.06% | −1.91 pp |
| View → contact | 17.50% | 8.62% | −8.88 pp |
| Search → contact | 14.17% | 6.82% | −7.36 pp |

Relative change divides the count difference by April's count. A percentage-point (pp) change subtracts the April rate from the May rate. Differences use unrounded fractions. For example, 100 × (167 / 2,450 − 248 / 1,750) = −7.36 pp.

### Where was the loss?

| Device | Enquiries, April → May | User conversion | Search → view | View → contact |
| --- | --- | --- | --- | --- |
| Mobile | 175 → 87 (−50.29%) | 19.83% → 7.64% (−12.19 pp) | 80.43% → 79.19% (−1.24 pp) | 17.97% → 6.30% (−11.67 pp) |
| Desktop | 73 → 80 (+9.59%) | 18.87% → 16.13% (−2.74 pp) | 82.19% → 78.75% (−3.44 pp) | 16.48% → 14.39% (−2.09 pp) |

Search sessions ending without a view rose from 333 to 513. More importantly, viewing sessions ending without a contact rose from 1,169 to 1,770. Their share rose from 82.50% to 91.38%. Mobile viewing sessions increased from 974 to 1,381 while their contacts halved. Shortlisting was optional throughout.

**Check the alternative explanations.** Applying April's device-specific user rates to May's visitor counts gives (465 × 70/371 + 1,099 × 163/822) / 1,564 = 19.54%. That is close to April's overall 19.53%. A shift in device mix alone cannot explain the fall to 10.17%. The number of repeat submissions beyond the first fell from 15 to 8. Losing 74 distinct enquirers accounts for the other 74 of the 81 lost submissions.

**Limits.** The generator deliberately reduced May contact probabilities, especially on mobile. A live business might investigate technical friction, low-intent traffic or listing relevance. This dataset records no rendering errors, traffic source or failed contact attempts. It cannot establish a UI fault.

### Product follow-up for a live marketplace

1. **Product and engineering** could trace mobile contact taps, form starts, errors and completions. Compare successful submissions per form start by device over two full weeks before changing the form.
2. **Growth** could split the mobile review by new versus returning visitors and city. Compare view-to-contact rates within those groups to check whether changes in seeker mix explain part of the gap.
3. **Marketplace operations** could inspect the most-viewed ads without contacts for stale information or a budget mismatch. Track contact conversion and qualified leads together to avoid rewarding low-quality submissions.

## B · More seekers per sampled ad

**Decision.** Start a supply review in Hyderabad and Mumbai. Hyderabad has the highest ratio even though Bangalore has more active seekers. This changes the priority compared with sorting on audience size alone.

[Q05](../sql/analysis/05_seekers_per_listing.sql) counts each active seeker once in their preferred city over all six months and divides by the fixed number of ads in that city. Its two separate summaries prevent each listing from repeating for every activity event.

| Preferred city | Active seekers | Sampled listings | Seekers per listing |
| --- | ---: | ---: | ---: |
| Hyderabad | 440 | 280 | 1.571 |
| Mumbai | 604 | 700 | 0.863 |
| Kolkata | 304 | 719 | 0.423 |
| New Delhi | 451 | 1,114 | 0.405 |
| Chennai | 328 | 828 | 0.396 |
| Pune | 568 | 1,534 | 0.370 |
| Bangalore | 768 | 2,325 | 0.330 |

Mumbai has more than twice the ratio of Kolkata, the next city. Hyderabad's small denominator makes its ratio sensitive to sampling. The simulation deliberately gave both cities relatively high user weights. A user preference is a proxy for interest, and an ad may represent a repeat listing. This measure cannot establish unmet demand, actual housing availability or a citywide shortage.

### Marketplace follow-up for a live marketplace

1. **City operations** should check active, unique and contactable listings by locality before spending on acquisition. Recalculate the ratio against verified inventory and check whether the ranking persists.
2. **Seller growth** could recruit advertisers in the budget and BHK combinations with the largest gaps. Monitor new verified ads and enquiries per active seeker over the next month. Keep unknown BHK separate.
3. **Search product** could measure result counts and ad exposure before expanding inventory. Where matching ads already exist but are rarely seen, improve filters or ranking and monitor search-to-view conversion. A search without a view does not establish zero results.
