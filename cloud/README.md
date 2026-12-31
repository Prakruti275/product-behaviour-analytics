# Primary cloud module

Start with [BigQuery reporting](BigQuery.md) and [GoogleSQL](bigquery_reporting.sql). Local verification used SQLGlot 30.41.0 and DuckDB 1.5.6. All three extracts matched SQLite. The separate warehouse exercises below are optional.

# Warehouse practice

No cloud accounts are necessary. These are independent SQL exercises for an approved sandbox. Nothing provisions storage or compute. Do not run cloud commands without reviewing costs and permissions. Use only simulated or permitted data. For every lab the local version is available in Python.

    import sqlite3
    db=sqlite3.connect("data/product.db")
    print(db.execute("SELECT action,COUNT(DISTINCT sid) FROM events WHERE sid LIKE 'S%' AND ts >= '2025-02-01' AND ts < '2025-03-01' GROUP BY action").fetchall())

The source file data/events.csv has four columns in order, eid, sid, ts and action. A fact records an event and sid connects to session attributes. For the next exercise load data/sessions.csv and data/devices.csv into matching staging tables. Join fact.sid to sessions.sid and sessions.did to devices.did. Group by device. Count distinct sessions and compare with summing individual actions. Select only necessary columns and filter before expensive joins. Use half-open timestamp bounds so midnight enters exactly one interval.

## BigQuery

Serverless workers run SQL against columnar storage. A daily partition restricts candidate dates and clustering groups related rows within a partition. In an existing dataset named lab, load the CSV using Create table from upload, skip one header row and specify eid INT64, sid STRING, ts DATETIME, action STRING. Name the table stage_events. Review the estimated bytes for the query in bigquery.sql before execution. Practice comparing a day and a month. Using SELECT * or ignoring date filters can greatly increase scans.

## Snowflake

A virtual warehouse supplies compute separately from stored tables. Files first land in a stage. In an existing authorized database and schema, replace the path and use a client supporting PUT. Automatic micro-partitions store range metadata. The sorted load illustrates date locality. Examine partitions scanned in the query profile with and without the timestamp restriction. Avoid adding a costly clustering key to a tiny lab. Check load history before a retry to avoid double counting.

## Amazon Redshift

A distributed warehouse splits work between slices. COPY ingests files in parallel from authorized object storage. Replace the S3 URI and use an existing role that can read that object. A sort key helps skip date blocks. A distribution key on sid can colocate large session joins if the matching table uses it too. Check EXPLAIN for redistribution. Sort keys are different from daily table partitions. For external partitioning, organize lake objects under day directories and register partitions in a catalog. Avoid a single overloaded key and millions of tiny files.
