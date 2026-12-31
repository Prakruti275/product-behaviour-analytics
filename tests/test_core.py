from src.core import *
import sqlite3
from pathlib import Path


def test_sql():
    db = sqlite3.connect('data/product.db')
    assert not db.execute('pragma foreign_key_check').fetchall()
    for query in Path('sql/practice.sql').read_text().split(';'):
        if query.strip():
            db.execute(query).fetchall()
    for name, view in [('Simulation', 'demo'), ('UCI', 'orders_real')]:
        x = pd.read_csv(f'data/{name}_sessions.csv')
        assert np.allclose(db.execute(
            f'select count(*),sum(amount),count(distinct uid) from {view}').fetchone(), [len(x), x.amount.sum(), x.uid.nunique()])


def test_metrics():
    e = pd.read_csv('data/Simulation.csv', parse_dates=['ts'])
    s = sessions(e)
    t = trend(s)
    assert t.WAU.iloc[-1] == s[s.day > s.day.max()-pd.Timedelta(days=7)].uid.nunique()
    assert (t.MAU >= t.WAU).all()
    f = funnel(e)
    assert f.sessions.is_monotonic_decreasing and f.sessions.iloc[-1] == s.buyer.sum()
    c = cohorts(s, s.day.max())
    assert c[0].dropna().eq(1).all() and pd.isna(c.iloc[-1, -1])
    assert export(s.head()).startswith(b'PK')
    g, p = experiment(s)
    assert g['size'].sum() == s.uid.nunique() and 0 <= p <= 1


def test_pages():
    from streamlit.testing.v1 import AppTest
    a = AppTest.from_file('app/dashboard.py', default_timeout=90).run()
    for name in ['Simulation', 'UCI']:
        a.selectbox[0].select(name).run()
        for option in a.radio[0].options:
            a.radio[0].set_value(option).run()
            assert not a.exception and len(a.metric) >= 4
    a.selectbox[0].select('Simulation').run()
    for m in range(3):
        a.multiselect[m].select(a.multiselect[m].options[0]).run()
    assert not a.exception and int(a.metric[0].value.replace(',', '')) < 4000
    a.date_input[0].set_value((pd.Timestamp('2025-01-06').date(),)*2).run()
    assert not a.exception
