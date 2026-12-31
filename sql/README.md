# Relational lab

SQLite is bundled with Python. Open data/product.db in a SQLite client or use the following in Python from the repository root.

    import sqlite3, pandas as pd
    db = sqlite3.connect('data/product.db')
    print(pd.read_sql_query('SELECT * FROM orders_real LIMIT 5', db))

Read sql/practice.sql in order. Predict the row grain before each query. Check counts before joining events because a visit amount repeated on every event inflates sales. demo restricts to simulated visits and orders_real to observed invoices.

## PostgreSQL alternative

Create an empty database with createdb product. In psql product run the following from the root. Foreign keys require parent tables first.

    \i sql/schema.sql
    \copy users FROM 'data/users.csv' CSV HEADER
    \copy devices FROM 'data/devices.csv' CSV HEADER
    \copy channels FROM 'data/channels.csv' CSV HEADER
    \copy sessions FROM 'data/sessions.csv' CSV HEADER
    \copy events FROM 'data/events.csv' CSV HEADER
    \copy conversions FROM 'data/conversions.csv' CSV HEADER
    SELECT date_trunc('week',ts),count(distinct uid) FROM demo GROUP BY 1;

## MySQL 8 alternative

In an empty schema with utf8mb4 run SOURCE sql/schema.sql in mysql. Use Workbench Table Data Import Wizard with existing tables in the same sequence as above. Map columns by header, especially channels and devices where IDs appear last in the CSV. Or use a trusted local CSV with local import already enabled on a development connection.

    LOAD DATA LOCAL INFILE 'data/users.csv' INTO TABLE users
    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
    LINES TERMINATED BY '\r\n' IGNORE 1 LINES (uid,source_name);
    SELECT YEARWEEK(ts,3),COUNT(DISTINCT uid) FROM demo GROUP BY 1;

Use '\n' for LF files. Repeat with matching CSV header column lists. Validate with SELECT source_name,COUNT(*),SUM(amount) FROM activity GROUP BY source_name. Compare to build output. Use EXPLAIN on a uid lookup to inspect history_idx. SQLite strftime, julianday and date modifiers in practice.sql are dialect specific. In PostgreSQL use to_char, date subtraction and INTERVAL '6 days'. MySQL equivalents are DATE_FORMAT, DATEDIFF and DATE_SUB(ts, INTERVAL 6 DAY). Server setups are optional tutorials.
