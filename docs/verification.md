# Local verification

## Power BI Desktop

The first project refresh showed an error on Orders during a previous session. A fresh open and full refresh loaded all three tables. The retention measures now use a variable named _observationEnd to avoid the DAX LASTDATE function name. All seven pages rendered after refresh. Desktop saved Product.pbix with its data model. A separate copy reopened on the overview with the measures populated without a refresh.

|Page|Verified result|
|---|---|
|Executive overview|4,000 simulated users, 11,447 visits and 31.1% conversion|
|Engagement|2.86 sessions per user and 1,826 single-visit users|
|Conversion funnel|9,734 views, 4,687 cart visits and 1,770 purchase visits|
|Retention|95 of 337 first-week entrants returned the next week, or 28.2%|
|Feature adoption|3,696 unique viewers and 1,244 unique buyers|
|Acquisition|337 purchasers among 1,013 email users|
|Retail orders|872 observed buyers, 3,416 invoices, £1,599,081.24 gross and £468.12 mean order|

## Other checks

- Python and SQLite passed the 11-test suite including Streamlit navigation, all 44 SQL exercises, date windows, exports and BI file checks. Run python -m pytest -q in the configured environment.
- SQLGlot translated the GoogleSQL for DuckDB. The three local result sets matched SQLite across 11,447 sessions, 30,925 journey events and 3,416 orders. The cloud engine was not used.
- Excel opened a temporary copy in Protected View. The dashboard showed the same order count, gross and mean as Power BI. XLOOKUP, VLOOKUP and INDEX/MATCH showed £139.12 for R536365. No live formula edits or recalculation were tested.
- Tableau Reader opened the final package after registration. Both dashboard tabs and their six charts rendered. The simulated funnel showed five stages with a combined 30,925 stage records. The retail trend showed 13 months and peaked in September 2011. SQLite confirmed the September gross of £213,907.65. The market comparison uses the full dashboard height for 23 markets. Tableau displays rounded totals in the status bar.

The project ZIP includes the ready-to-view PBIX snapshot. Regenerating source files does not update it. To replace it, open Product.pbip in Desktop, refresh all tables, check the numbers and save a new PBIX.
