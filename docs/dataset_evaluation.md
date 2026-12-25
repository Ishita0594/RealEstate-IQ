# Choosing the property data

**Approved and processed** — version 2 of [Housing Real Estate Data from Indian Cities](https://www.kaggle.com/datasets/rakkesharv/real-estate-data-from-7-indian-cities) by rakkesharv. The [verified cleaning report](property_cleaning.md) records 14,528 raw ads, 14,398 eligible rows and 7,500 sampled listings. The comparison below preserves the evidence available when selecting the source.

## How the candidates compare

The evidence below comes from Kaggle's public catalog, dataset descriptions and file metadata. Sizes are uploader estimates or catalog file sizes, not verified counts of usable listings. License labels are those displayed by Kaggle. They do not independently verify the original website's permissions. Treat scraped ads as reported asking prices, never completed transactions.

| Kaggle dataset | Evidence of origin and size | Listed license | Relevant fields described by uploader | Decision |
| --- | --- | --- | --- | --- |
| [Housing Real Estate Data from Indian Cities](https://www.kaggle.com/datasets/rakkesharv/real-estate-data-from-7-indian-cities) | Uploader reports scraping a property website, roughly 14,000+ rows covering seven cities. [File metadata](https://www.kaggle.com/api/v1/datasets/list/rakkesharv/real-estate-data-from-7-indian-cities) lists one 10,897,712-byte CSV, uploaded in 2022. | CC0 | Ad title, price, location, total area, price per sq ft, baths and balcony | **First choice.** One file, multiple cities and a manageable cleaning task. Original website unnamed in the description. City and BHK extraction checks are documented in the report. |
| [Indian Housing Real Estate Cleaned Data](https://www.kaggle.com/datasets/subhranilmondal12/indian-housing-real-estate-cleaned-data) | Uploader explicitly credits the first dataset. Description reports roughly 14,000+ rows. [Catalog](https://www.kaggle.com/api/v1/datasets/view/subhranilmondal12/indian-housing-real-estate-cleaned-data) lists 11,188,908 bytes. | CC0 | City, BHK, property type, price in rupees, area in sq ft, locality and title | Easiest fallback if parsing is too costly. Prior cleaning decisions would need review. Never combine these two copies as independent listings. |
| [House Prices in India 2023](https://www.kaggle.com/datasets/rajarshiroy0123/house-prices-in-india-2023) | The [author's collection project](https://github.com/Rajarshi12321/House_prices_scraped#results) reports 27,900 scraped records. [Kaggle metadata](https://www.kaggle.com/api/v1/datasets/view/rajarshiroy0123/house-prices-in-india-2023) lists 11,531,585 bytes. Eligible sale count unknown. | CC0 | exactPrice, sale and rental observations, amenities. The card describes 91 explanatory variables. | Stronger source trail, more complex preparation. Verify the city, area and transaction fields before separating sales from rents. |
| [House Rent Prediction Dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/house-rent-prediction-dataset) | Card cites approximately 4,700+ rental listings. | Other, terms unclear from the card | Monthly rent, city, size, BHK, area basis, furnishing | Skip. Described size falls short of the target and the measure is monthly rent. |
| [Indian Real Estate Market Dataset 2023–25](https://www.kaggle.com/datasets/shambhurajejagadale/indian-real-estate-market-dataset-2023-25) | Uploader describes 1,000 simulated properties in six metros. | CC0 | Prices, rent estimates, amenities and simulated demand | Reject. It cannot supply authentic listing observations. |

## Why start with the original seven-city file?

The [uploader's description](https://www.kaggle.com/api/v1/datasets/view/rakkesharv/real-estate-data-from-7-indian-cities) names Chennai, Mumbai, Bangalore, Delhi, Pune, Kolkata and Hyderabad. An [independent walkthrough](https://deepak2056.github.io/Indianhousingmarket/) describes extracting city from location and BHK from ad titles. This gives a student a clear cleaning decision to explain. The sample uses city labels checked against titles and only explicit whole BHK counts. The upload date does not establish when the properties were available.

## Selection and cleaning rules

1. Record the approved URL, uploader, version, filename, access date and terms. Confirm permitted use and keep raw rows out of Git. Avoid republishing source files or descriptions.
2. Profile the file locally. Check what a row represents, whether sale prices are identifiable, city coverage, missing values and suspicious duplicates. Manually inspect ambiguous city labels. Keep documented labels separate unless a mapping is justified.
3. Convert unambiguous lakh and crore amounts to INR. Confirm area units. Keep optional attributes missing when uncertain. Drop contacts, exact addresses and ad text from outputs. Report exclusions by city.
4. Remove confirmed duplicates before sampling. Do not merge different ads just because their city, price and area match. If 5,000–7,500 valid rows remain, keep them all. Above 7,500, sample proportionally within each city using seed 42, distributing rounding leftovers by largest remainder. Compare city shares before and after sampling.
5. Stop if fewer than 5,000 usable rows remain, sale prices cannot be distinguished, city coverage is inadequate or usage rights are unclear. Present the evidence before switching sources. Never fill the gap with invented properties.

**Interpretation limit** — these are historical advertisements from a particular sample. City coverage can reflect collection choices. Searches, leads and payments are simulated. Neither the sample nor the two case studies can establish present-day housing shortages. The [standalone demo](publication.md) uses separate fictional inventory.
