# Digital Product and User Behaviour Analytics Platform

## The portfolio story

A retailer wants to understand repeat orders. Start with the observed buyers, then switch to a separate simulated product to demonstrate what event instrumentation would add. Never combine the revenue or audience counts of these two populations.

| Tool | What to show in an interview | Where to open it |
|---|---|---|
| Python | Removing duplicates, building sessions and validating order totals | [Notebook](notebooks/analysis.ipynb) and [pipeline](build.py) |
| SQL | Primary keys, joins, running totals, cohorts and aggregate grain | [44 queries](sql/practice.sql) and [report extracts](sql/reporting.sql) |
| BigQuery | GoogleSQL views that reconstruct the same three reporting tables from normalized inputs | [Queries](cloud/bigquery_reporting.sql) and [lab](cloud/BigQuery.md) |
| Power BI | Main seven-page report with DAX, slicers and Power Query | [Open dashboard](powerbi/Product.pbix) |
| Tableau | Two dashboards comparing market activity, engagement and order values | [Packaged workbook](tableau/Product.twbx) |
| Excel | Formula-driven monthly sales, invoice lookups and pivot practice | [Workbook](excel/Retail.xlsx) |

### First walkthrough

1. Double-click Open Power BI.cmd or open powerbi/Product.pbix directly in Power BI Desktop. It includes the data. The following setup applies only if you want to work with the editable Product.pbip source instead. Keep Product.Report and Product.SemanticModel beside the shortcut. If Desktop requests project features, enable the Power BI project and enhanced report format options under File > Options and settings > Options > Preview features where available. Restart Desktop. On first open, use Home > Refresh. This loads embedded, compressed CSV snapshots without cloud credentials. Use File > Save As to save a separate PBIX if desired.
2. Start on page 07. Check 872 buyers, 3,416 invoices and £1,599,081.24 before filtering. December 2011 is partial. Show how the market filter changes average order size. Look up the same sales in Excel Dashboard D8.
3. On pages 01–06 use the simulated product only. Compare 4,000 users with 11,447 sessions. The funnel goes from 9,734 views to 4,687 cart additions. Discuss why the observed exit alone cannot explain motivation.
4. In Tableau Reader open Product.twbx. Complete Reader registration yourself if required. Review the simulated dashboard and the separate UCI dashboard. The packaged CSVs are included. Inspect exact values by hovering. Do not publish data to Tableau Public automatically.
5. Demonstrate how SQL reconstructs each metric. In BigQuery use only an approved project. The offline alternative is in cloud/BigQuery.md.

### What refresh means

Run these commands from the repository root with desktop reports closed. Regeneration rewrites generated definitions, so keep any manual design changes in a separate copy. The optional Streamlit explorer remains available through run.cmd.

~~~powershell
.venv\Scripts\python build.py
.venv\Scripts\python powerbi/create.py
.venv\Scripts\python tableau/create.py
.venv\Scripts\python -m pytest -q
~~~

Power BI Refresh reads the current embedded snapshot. Python does not overwrite the PBIX. To update that file, open the regenerated PBIP in Desktop, refresh and save a new PBIX. After rebuilding, reopen the project and refresh. Tableau embeds separate copies. Excel uses a fixed extract and can be refreshed manually using [the Power Query exercise](excel/README.md).

### Honest scope for a resume

“Prepared 3,416 retail orders and 30,925 simulated events with Python and SQL. Created reporting datasets for Power BI, Tableau and Excel, authored equivalent BigQuery SQL and reconciled real sales to the workbook.”

Describe BigQuery as SQL development until the queries have run in BigQuery. The Power BI pages were verified in Desktop. Review your own filtered examples before presenting them.
