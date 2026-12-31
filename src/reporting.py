"""Publish linked Power BI and Tableau extracts from validated SQLite views."""
from pathlib import Path
import sqlite3
import pandas as pd

def publish():
    queries = Path('sql/reporting.sql').read_text().split(';')
    with sqlite3.connect('data/product.db') as db:
        visits, orders = [pd.read_sql_query(q, db) for q in queries if q.strip()]
    assert visits.sid.is_unique and orders.invoice.is_unique
    assert visits.depth.eq(5).equals(visits.buyer.eq(1))
    assert visits.age.ge(0).all()
    assert visits.cohort.le(visits.week_start).all()
    stages = ['Visit', 'View', 'Cart', 'Checkout', 'Purchase']
    journey = pd.concat([visits.loc[visits.depth >= i, ['sid','uid']].assign(
        stage=f'{i}  {name}', step=i) for i,name in enumerate(stages,1)])
    assert len(journey) == visits.depth.sum()
    for table, frame in [('Visits',visits),('Orders',orders),('Journey',journey)]:
        frame.to_csv(f'data/{table}_BI.csv', index=False, lineterminator="\r\n")
        print(table, len(frame))

if __name__ == '__main__':
    publish()
