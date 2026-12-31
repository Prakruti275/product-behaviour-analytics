"""Prepare one CSV upload and GoogleSQL script for a new BigQuery sandbox dataset."""
import csv
from pathlib import Path

out = Path('.work/upload')
out.mkdir(parents=True,exist_ok=True)
dataset = 'product_lab_275'
sql = []
with (out/'staging.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['source_table','payload'])
    for name in ['users','devices','channels','sessions','events','conversions']:
        with open(f'data/{name}.csv',encoding='utf-8-sig') as src:
            reader=csv.reader(src)
            cols=next(reader)
            for row in reader:
                assert len(row)==len(cols) and all('|' not in s for s in row)
                writer.writerow([name,'|'.join(row)])
        fields=[]
        for i,col in enumerate(cols):
            typ={'ts':'DATETIME','amount':'NUMERIC','eid':'INT64','cid':'INT64','did':'INT64','seconds':'INT64'}.get(col,'STRING')
            fields.append(f"CAST(SPLIT(payload,'|')[OFFSET({i})] AS {typ}) AS {col}")
        sql.append(f"CREATE TABLE lab.{name} AS SELECT "+', '.join(fields)+f" FROM lab.staging WHERE source_table='{name}';")
sql.append(Path('cloud/bigquery_reporting.sql').read_text(encoding='utf8').replace('CREATE OR REPLACE','CREATE'))
sql.append("""SELECT (SELECT COUNT(*) FROM lab.Visits_BI) visits,
(SELECT COUNT(DISTINCT uid) FROM lab.Visits_BI WHERE buyer=1) buyers,
(SELECT COUNT(*) FROM lab.Journey_BI) stages,
(SELECT COUNT(*) FROM lab.Orders_BI) invoices,
(SELECT SUM(gross) FROM lab.Orders_BI) gross;""")
(out/'run.txt').write_text('\n'.join(sql).replace('lab.',dataset+'.'),encoding='utf8')

