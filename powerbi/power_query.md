# Power Query steps

The [model](RealEstate_IQ.SemanticModel/model.bim) contains these queries already. For manual setup in Desktop create a text parameter called **ExportFolder** containing the full path to data/exports without a trailing slash. Then use **Transform data → New source → Blank query → Advanced Editor** once per query below. Name each query exactly as shown. Select **Close & Apply** once all six are present.

The first five queries read existing UTF-8 files. The last generates the local calendar only. Check the column profiles over the **entire dataset**. Do not promote a second header, fill a missing BHK with zero or remove searches with no property ID.

## properties

```powerquery
let
    Source = Csv.Document(File.Contents(ExportFolder & "\properties.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"property_id", Int64.Type}, {"city", type text}, {"asking_price_inr", Int64.Type}, {"area_sqft", Int64.Type}, {"bhk", Int64.Type}}, "en-US"),
    Sorted = Table.AddColumn(Typed, "BHK order", each if [bhk] = null then 99 else [bhk], Int64.Type),
    Labelled = Table.AddColumn(Sorted, "BHK group", each if [bhk] = null then "Unknown" else Text.From([bhk]), type text)
in
    Labelled
```

## users

```powerquery
let
    Source = Csv.Document(File.Contents(ExportFolder & "\users.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"user_id", Int64.Type}, {"signup_date", type date}, {"preferred_city", type text}, {"device_type", type text}, {"budget_inr", Int64.Type}, {"preferred_bhk", Int64.Type}}, "en-US")
in
    Typed
```

## activity_events

```powerquery
let
    Source = Csv.Document(File.Contents(ExportFolder & "\activity_events.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"event_id", Int64.Type}, {"user_id", Int64.Type}, {"property_id", Int64.Type}, {"session_id", Int64.Type}, {"event_type", type text}, {"event_timestamp", type text}}, "en-US"),
    LocalTime = Table.TransformColumns(Typed, {{"event_timestamp", each DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.FromText(_), 5, 30)), type datetime}}),
    Dated = Table.AddColumn(LocalTime, "event_date", each Date.From([event_timestamp]), type date),
    Stages = Table.AddColumn(Dated, "Stage", each if [event_type] = "search" then "Search" else if [event_type] = "property_view" then "Property view" else if [event_type] = "contact_seller" then "Contact seller" else null, type text)
in
    Stages
```

## leads

```powerquery
let
    Source = Csv.Document(File.Contents(ExportFolder & "\leads.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"lead_id", Int64.Type}, {"user_id", Int64.Type}, {"property_id", Int64.Type}, {"lead_timestamp", type text}, {"lead_status", type text}}, "en-US"),
    LocalTime = Table.TransformColumns(Typed, {{"lead_timestamp", each DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.FromText(_), 5, 30)), type datetime}}),
    Dated = Table.AddColumn(LocalTime, "lead_date", each Date.From([lead_timestamp]), type date)
in
    Dated
```

## payments

```powerquery
let
    Source = Csv.Document(File.Contents(ExportFolder & "\payments.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"payment_id", Int64.Type}, {"property_id", Int64.Type}, {"plan_type", type text}, {"amount_inr", Int64.Type}, {"payment_date", type date}, {"payment_status", type text}}, "en-US")
in
    Typed
```

## Calendar

```powerquery
let
    Start = #date(2025, 1, 1),
    Stop = #date(2025, 7, 1),
    Days = List.Dates(Start, Duration.Days(Stop - Start), #duration(1, 0, 0, 0)),
    Dates = Table.FromColumns({Days}, type table [Date=date]),
    Months = Table.AddColumn(Dates, "Month", each Date.StartOfMonth([Date]), type date)
in
    Months
```
