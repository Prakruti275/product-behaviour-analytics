# BigQuery reporting workflow

The project includes a GoogleSQL implementation in bigquery_reporting.sql plus local checks. No data has been uploaded. Use only an approved sandbox, check estimated bytes and avoid overwriting existing lab views. The CREATE OR REPLACE statements target lab.order_amounts, lab.Orders_BI, lab.Visits_BI and lab.Journey_BI.

## Local practice

From the project root, optionally install the two validation tools into a separate environment with Pandas. Run python cloud/check_local.py. SQLGlot parses the GoogleSQL and translates statements for DuckDB. The checker compares the local result sets against all rows in the SQLite reporting exports. Translation cannot verify native billing, access controls, resource limits or engine semantics.

## Optional native execution

1. Use a new, empty dataset named lab in an approved project. Select a location compatible with your policy. Keep all tables in that location.
2. Upload the following files from data using Create table > Upload > CSV. Name each table after its filename without the extension. Skip one header row. Set the schema in the listed order. Use UTF-8.
3. Run the four view definitions in file order. Check query costs before executing each analytical SELECT. The views read underlying tables each time.
4. Compare unfiltered totals with BI-START.md. Use a read-only connection for downstream reporting if authorized. In a copy of Power BI use Get Data > Google BigQuery and import the three views. Preserve column types and the Visits.sid to Journey.sid relationship. Do not join raw events to invoice lines before summing sales.
5. For a much larger history consider partitioning the event table on DATE(ts) and clustering by sid. Filter event timestamps early in daily processing. Recompute lifetime first visit dates from full history before filtering a cohort report.

|File stem|Schema in file order|
|---|---|
|users|uid STRING, source_name STRING|
|devices|device STRING, platform STRING, did INT64|
|channels|channel STRING, cid INT64|
|sessions|sid STRING, uid STRING, did INT64, cid INT64, country STRING, arm STRING, ts DATETIME, seconds INT64, segment STRING|
|events|eid INT64, sid STRING, ts DATETIME, action STRING|
|conversions|eid INT64, amount NUMERIC|

The cohort query spans 16 weeks of simulated history. Expand its offset array for longer datasets. Use DATETIME for timestamps without supplied timezone information.
