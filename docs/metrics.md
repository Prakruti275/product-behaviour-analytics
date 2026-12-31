# Measurement contract

## Sources and permissions

Daqing Chen, Online Retail (2015), UCI Machine Learning Repository, [dataset and citation](https://doi.org/10.24432/C5BW33), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse and adaptation require credit, a license link and disclosure of changes. Keep this notice with shared extracts. The shop is UK based. Original observations run from 1 December 2010 through 9 December 2011.

etl/extract.py takes original lines with a known CustomerID divisible by five across all dates. This deterministic convenience sample preserves repeat orders and can have selection bias. Do not extrapolate totals. InvoiceNo identifies a transaction, StockCode and Description describe the item, Quantity counts units, UnitPrice is GBP per unit, InvoiceDate is source local time with no timezone supplied, CustomerID identifies a buyer and Country is their market. raw refers to this uncleaned subset. build.py drops identical lines (possibly losing legitimate repeated scans), cancellations and nonpositive quantities or prices. The earliest line sets order time. Gross positive sales include charges such as shipping and exclude refunds. No profit or net revenue claim is supported.

Simulation is entirely generated with seed 42. Users enter over 84 days and may return during 112 days. A latent loyalty flag affects progression and repeat activity. Channel and country are random. B increases checkout completion probability by design. The exercise cannot reveal real feature effects. Never add amounts or users across sources. UCI stores one purchase per order with unavailable fields marked Unknown or NA_real. Zero elapsed seconds in those database rows is a structural placeholder.

## Grain and windows

Event CSVs contain uid (person), sid (order or session), ts (event time), action (ordered stage), device, platform (OS), country, channel (assigned source), arm (checkout version) and amount (GBP on purchases only). Session summaries add end, seconds, events, last_step, buyer (0/1), day and segment. SQL uses numeric dictionary keys and eid for events. Event IDs are build-local. Date bounds include both endpoints by session start and keep whole paths. All dashboard denominators use filtered records. Once, 2–4 and 5+ use full-history frequency so that filters keep stable groups. This segment leaks future behaviour and must never be a prediction input or causal filter.

|Metric|Exact calculation|
|---|---|
|DAU, WAU, MAU|Distinct users with activity on date d or in inclusive trailing 7 or 30 calendar days ending d. For UCI these count buyers. Plot spans first to last matching date and missing internal days count as zero.|
|Stickiness|DAU divided by MAU on d.|
|Growth|DAU today divided by yesterday's DAU minus one. Undefined for zero or missing baseline. This measures active growth, not signups.|
|Average duration|Sum of last minus first event seconds divided by visits, including singletons.|
|Frequency|Session or invoice count divided by distinct users.|
|Activation and feature adoption|Users with a view, or with the named action, divided by users.|
|Conversion|Unique purchasers divided by unique visitors. Orders alone lack the denominator.|
|Funnel loss|One minus next-stage sessions divided by current-stage sessions. Generator enforces ordered prefixes and the build checks them. No skips or repeated stages allowed.|
|Repeat|Users with two or more matching visits or orders divided by users.|
|Retention|Distinct members active in Monday week k divided by users first observed in cohort week 0 within selection. A return can follow a missed week. Blank means Sunday exceeds selected end. A partial starting week and late entrants can bias comparisons.|
|Inactivity proxy|Prior 28-day users absent in latest 28 days divided by prior users. Prior covers end−55 through end−28, recent end−27 through end. Return share is its complement. Purchases are irregular and absence does not prove loss.|
|Gross per user|Sum of positive purchase values divided by users, including simulated nonbuyers. Real denominator includes only buyers.|
|A/B|First matching visit purchases divided by users in each arm. Primary comparison uses full history without filters. B minus A in percentage points is absolute lift.|

Rates in detail tables are fractions. Zero denominators have no defined rate. A country or channel ranking may reflect small samples or buyer mix. Acquisition efficiency needs spend. Exit paths describe where observation ended, while error tracking and interviews can reveal why.
