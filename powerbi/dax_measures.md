# RealEstate IQ measures

These measures are already in the [Import model](RealEstate_IQ.SemanticModel/model.bim). Each block can also be pasted into **Modeling → New measure** in the named home table. Choose percentage with two decimal places for rates and growth. DAX returns fractions, so multiplying by 100 again would overstate them. Use INR for amounts, whole numbers for counts and three decimals for seekers per listing.

The [KPI dictionary](../docs/kpi_dictionary.md) sets the business rules. Cards and charts use the current filters except for the documented scope of repeat usage, city coverage and comparisons with the prior month. Use Calendar for all month selections. Use the report slicers to filter, with interactions from chart marks disabled so a view or contact cannot accidentally redefine the search denominator.

## properties

### Total property listings

Count matching historical ads, including ads with no events.

```dax
Total property listings =
COALESCE(COUNTROWS('properties'), 0)
```

### Number of cities

Count represented cities. Ignore the blank key created by property-free searches.

```dax
Number of cities =
COALESCE(DISTINCTCOUNTNOBLANK('properties'[city]), 0)
```

### Median asking price

Find the middle individual asking price in INR.

```dax
Median asking price =
MEDIAN('properties'[asking_price_inr])
```

### Median ask in lakh

Convert INR to lakh for a compact display. Retain the INR measure for validation.

```dax
Median ask in lakh =
DIVIDE([Median asking price], 100000)
```

### Average price per sq ft

Give each listing equal weight. The source has positive areas. Zero divisors return blank.

```dax
Average price per sq ft =
AVERAGEX(
    'properties',
    DIVIDE('properties'[asking_price_inr], 'properties'[area_sqft])
)
```

### Active seekers per sampled listing

Match city to seeker preference, remove the property filter so searches survive, and use all BHK types in that city. The BHK slicer also has no interaction with this chart.

```dax
Active seekers per sampled listing =
VAR SelectedCities =
    CALCULATETABLE(VALUES('properties'[city]), ALLEXCEPT('properties', 'properties'[city]))
VAR Seekers =
    CALCULATE(
        [Distinct active users],
        REMOVEFILTERS('properties'),
        TREATAS(SelectedCities, users[preferred_city])
    )
VAR Supply =
    CALCULATE([Total property listings], ALLEXCEPT('properties', 'properties'[city]))
RETURN DIVIDE(Seekers + 0, Supply)
```

## activity_events

### Distinct active users

Count each person once within the selected dates and devices.

```dax
Distinct active users =
DISTINCTCOUNT(activity_events[user_id])
```

### Returning user rate

Count users on two or more IST dates over the full six months. Clear the month for both counts and retain device.

```dax
Returning user rate =
VAR ActivePeople =
    CALCULATETABLE(VALUES(activity_events[user_id]), REMOVEFILTERS('Calendar'))
VAR ReturningPeople =
    FILTER(
        ActivePeople,
        CALCULATE(
            DISTINCTCOUNT(activity_events[event_date]),
            REMOVEFILTERS('Calendar')
        ) >= 2
    )
RETURN DIVIDE(COUNTROWS(ReturningPeople) + 0, COUNTROWS(ActivePeople))
```

### Search sessions

Count distinct visits starting with search.

```dax
Search sessions =
CALCULATE(DISTINCTCOUNT(activity_events[session_id]), activity_events[event_type] = "search")
```

### Contact sessions

Count distinct visits reaching contact. Shortlisting is optional.

```dax
Contact sessions =
CALCULATE(DISTINCTCOUNT(activity_events[session_id]), activity_events[event_type] = "contact_seller") + 0
```

### Session conversion rate

Divide contacting visits by search visits. Each visit counts once per stage.

```dax
Session conversion rate =
DIVIDE([Contact sessions], [Search sessions])
```

### Funnel sessions

Count distinct sessions within each stage. Exclude optional saves from this visual.

```dax
Funnel sessions =
CALCULATE(
    DISTINCTCOUNT(activity_events[session_id]),
    KEEPFILTERS(activity_events[event_type] <> "shortlist")
)
```

## leads

### Total enquiries

Count linked submissions once, including repeat enquiries.

```dax
Total enquiries =
COALESCE(COUNTROWS(leads), 0)
```

### User conversion rate

Share of active people who enquired at least once. Device and calendar filter both facts.

```dax
User conversion rate =
DIVIDE(DISTINCTCOUNT(leads[user_id]) + 0, [Distinct active users])
```

## payments

### Total successful revenue

Sum only successful seller promotion charges in INR.

```dax
Total successful revenue =
COALESCE(
    CALCULATE(SUM(payments[amount_inr]), KEEPFILTERS(payments[payment_status] = "success")),
    0
)
```

### Total payment attempts

Count all payment attempts in the selected month and plan.

```dax
Total payment attempts =
COALESCE(COUNTROWS(payments), 0)
```

### Successful payments

Count successful attempts without dropping the plan or month filter.

```dax
Successful payments =
CALCULATE([Total payment attempts], KEEPFILTERS(payments[payment_status] = "success"))
```

### Payment success rate

Divide successful attempts by all attempts, including failures.

```dax
Payment success rate =
DIVIDE([Successful payments], [Total payment attempts])
```

### Monthly revenue growth

Compare a single month with the preceding calendar month for the same plan. Return blank for a missing or zero baseline, missing current month or multi-month total.

```dax
Monthly revenue growth =
VAR CurrentMonth = SELECTEDVALUE('Calendar'[Month])
VAR PreviousMonthStart = EDATE(CurrentMonth, -1)
VAR PreviousRevenue =
    CALCULATE(
        [Total successful revenue],
        REMOVEFILTERS('Calendar'),
        'Calendar'[Month] = PreviousMonthStart
    )
RETURN
    IF(
        NOT ISBLANK(CurrentMonth) && [Total payment attempts] > 0,
        DIVIDE([Total successful revenue] - PreviousRevenue, PreviousRevenue)
    )
```
