# Digital Product and User Behaviour Analytics Platform

[Interactive dashboard](https://prakruti275.github.io/product-behaviour-analytics/) · **[Start with the six-tool walkthrough](BI-START.md)**

Python → SQL → BigQuery SQL → Power BI, Tableau and Excel. The desktop reports use SQLite snapshots. The BigQuery SQL runs independently and has been tested through local translation.

[Open the Power BI dashboard](powerbi/Product.pbix) · [Power BI source](powerbi/Product.pbip) · [Tableau package](tableau/Product.twbx) · [Excel report](excel/Retail.xlsx)

A local portfolio project for investigating repeat purchases, product journeys and checkout experiments. Start with [the guided session](docs/start.md), [decision brief](docs/findings.md) and [metric definitions](docs/metrics.md).

|Source|Scale|Questions supported|
|---|---|---|
|UCI Online Retail customer sample|872 buyers and 3,416 orders|Repeat orders, geographic mix, concentration and purchase cadence|
|Simulated shopping app, seed 42|4,000 users, 11,447 visits and 30,925 events|Acquisition, feature reach, conversion, retention and A/B practice|

The source selector defaults to **Simulation**. Choose **UCI** for observed sales. No GA4 data is used. Simulated user attributes are never attached to observed buyers.

## Run the optional Streamlit explorer locally

On the prepared Windows computer, double-click **run.cmd** or use the final command below. On a fresh Windows checkout, use PowerShell from this folder with Python 3.10 or 3.11.

~~~powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app/dashboard.py
~~~

On macOS or Linux use python3 and .venv/bin/python instead. The app binds to localhost. Use Ctrl+C to stop it. No keys or cloud services are needed. If port 8501 is busy, append --server.port 8502. The files in data are ready to use. Rebuilding is optional.

~~~powershell
.venv\Scripts\python build.py
.venv\Scripts\python -m pytest -q
.venv\Scripts\python study.py
.venv\Scripts\python ml/train.py
~~~

The notebook runner needs a Python kernel in the selected environment. If your editor uses another interpreter, select .venv. The interactive HTML funnel loads Plotly from a CDN when opened. Streamlit serves its own charts locally.

## Project map

|Area|Start here|
|---|---|
|Data and ETL|[Extraction](etl/extract.py) → data/retail_raw.csv and seeded simulation → [build](build.py) → session and event CSVs plus data/product.db|
|Application|[Streamlit](app/dashboard.py) reads the prepared CSVs. [Shared functions](src/core.py) define the metrics. The date and category filters precede chart calculations and downloads.|
|SQL|[Schema](sql/schema.sql), [44 worked questions](sql/practice.sql) and [PostgreSQL and MySQL import lab](sql/README.md)|
|Statistics|[Executed notebook](notebooks/analysis.ipynb) and [plots](screenshots/analysis.png)|
|Machine learning|[Method](ml/README.md), [results](ml/results.txt) and ml/buyer_clusters.csv|
|Reporting|[Excel workbook](excel/Retail.xlsx), [Excel and Google Sheets exercises](excel/README.md), [Power BI and DAX](powerbi/README.md), [Tableau](tableau/README.md)|
|Engineering extensions|[Warehouses](cloud/README.md), [dbt, Airflow, Spark and Databricks](etl/README.md)|
|Interview prep|[Tool guide, project script and resume bullet](docs/toolkit.md), [80 questions and answers](docs/interview.md)|

## Scope

The local pipeline, database, dashboard, statistics, models and workbook are supplied. The workbook is a static extract with live Excel formulas. Rebuilding the CSVs does not automatically update that extract. Dashboard exports follow current filters. Tests check SQL, order totals, rolling windows, event paths, workbook export and navigation. Use the included Python modules for the application. Power BI Desktop refreshed the project and rendered all seven pages. The release ZIP contains the populated PBIX and editable PBIP. Tableau Reader displayed both dashboards and all six charts. No hosted dashboard or live cloud warehouse is included. No impact on a real business was measured.

## Attribution

Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extract retains identified customers with numeric ID divisible by five. Clean files remove exact duplicate lines and cancellations, keep positive quantities and prices, prefix identifiers and aggregate to invoice level. See [data notes](docs/metrics.md) before sharing derivatives. The simulated dataset is generated independently.

## Verification

The local test suite passed on Windows with Python 3.10.11. The exact installed versions are in requirements-win-py310.lock. For the same platform substitute that file for requirements.txt in the installation command. All five notebook code cells executed. The saved Excel workbook passed formula and style checks and reconciled to SQLite. Excel displayed the expected totals and three lookup results in Protected View. Live Excel recalculation and native BigQuery execution remain untested.

[Desktop checks and verified figures](docs/verification.md)


