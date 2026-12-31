# Pipeline labs

The local workflow is extract.py (optional original download), build.py (transform, validate and load), then python -m pytest. Run from the root. Keep retail_raw.csv to rebuild without network. Logs appear in etl.log on failure. CSVs refresh during the build and the SQLite file is replaced only after validation. Stop the app and close database viewers before rebuilding. Failed runs may leave partial CSVs. Fix the source and rerun before serving. The following tools are independent exercises. Use separate environments.

## dbt

dbt compiles SQL models into warehouse objects and resolves dependencies. With dbt-core and dbt-duckdb in a separate environment, run dbt init behaviour and choose DuckDB with a writable local database. Copy data/events.csv into seeds and daily.sql into models. Copy daily_test.sql into tests. From the generated project run dbt seed then dbt build. The ref call resolves the seed relation. The test returns failing dates and must return zero rows. Add a second model joining users through sessions. Avoid grouping only by month number across years.

## Airflow

Airflow schedules directed acyclic graphs of tasks. In an existing Linux or WSL Airflow 2.10 lab with the project dependencies in an isolated Linux venv, set PRODUCT_ROOT to an absolute Linux project path. Copy airflow_lab.py into the configured DAG folder. Run airflow dags list and airflow dags test product_demo 2025-05-01 on a disposable project copy. Inspect task logs. Trigger a bad input to see retries. One active run prevents overlapping writes. Keep network work out of DAG parsing and do not point a Linux worker at a Windows venv.

## PySpark

Spark partitions a DataFrame and defers work until an action. On a local installation with compatible Java run spark-submit --master local[2] etl/spark_lab.py. Filtering and selecting columns before grouping reduces shuffle volume. Inspect explain output for Exchange. Compare results with SQL query 33. Experiment with repartition(4) and explain why more partitions may slow a tiny job.

## Databricks

A managed workspace combines Spark notebooks and catalogued storage. In an already authorized environment upload events.csv to a private volume, then use these Python notebook cells with the existing Spark session.

    path = "/Volumes/catalog/schema/volume/events.csv"
    events = spark.read.option("header",True).csv(path)
    events.createOrReplaceTempView("local_events")
    display(spark.sql("SELECT action, count(distinct sid) AS visits FROM local_events WHERE sid LIKE 'S%' GROUP BY action"))

Change a cell to compare visits per day and inspect the execution plan. Temp views disappear with the session. Delta tables add transactional history for persisted datasets. Avoid overwriting shared tables. Reproduce the same grouping locally with spark_lab.py.
