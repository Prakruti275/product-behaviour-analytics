"""Offline GoogleSQL checks with optional dependencies sqlglot and duckdb."""
from pathlib import Path
import duckdb
import sqlglot
import pandas as pd
from pandas.testing import assert_frame_equal

db=duckdb.connect()
db.execute('CREATE SCHEMA lab')
for name in ['users','sessions','events','devices','channels','conversions']:
    db.execute(f"CREATE TABLE lab.{name} AS SELECT * FROM read_csv_auto('data/{name}.csv',header=true)")
sql=Path('cloud/bigquery_reporting.sql').read_text()
queries=sqlglot.parse(sql,read='bigquery')
for i,statement in enumerate(queries):
    translated=statement.sql(dialect='duckdb')
    result=db.execute(translated)
    if i>=4:
        report=result.df()
        print(report.head().to_string(index=False))
for name,key in [('Visits',['sid']),('Journey',['sid','step']),('Orders',['invoice'])]:
    actual=db.execute(f'SELECT * FROM lab.{name}_BI').df()
    expected=pd.read_csv(f'data/{name}_BI.csv')
    for c in ['day','first_day','cohort','week_start','order_day']:
        if c in actual:
            actual[c]=pd.to_datetime(actual[c]).dt.strftime('%Y-%m-%d')
    assert_frame_equal(actual.sort_values(key).reset_index(drop=True),
                       expected.sort_values(key).reset_index(drop=True),check_dtype=False)
    print(name,len(actual),'rows matched')
