import pandas as pd
import numpy as np
from io import BytesIO

steps = ['visit', 'view', 'cart', 'checkout', 'purchase']


def simulate():
    rng = np.random.default_rng(42)
    rows = []
    for i in range(4000):
        day = int(rng.integers(0, 84))
        device, os = [('Mobile', 'Android'), ('Mobile', 'iOS'), ('Desktop', 'Windows')][rng.integers(3)]
        country = rng.choice(['India', 'Japan', 'UK', 'Canada', 'France'])
        channel = rng.choice(['Search', 'Email', 'Social', 'Direct'])
        arm = rng.choice(['A', 'B'])
        loyal = rng.random() < .4
        for j in range(12):
            if day >= 112:
                break
            t = pd.Timestamp('2025-01-06')+pd.Timedelta(days=day, minutes=int(rng.integers(0, 1300)))
            for k, (name, p) in enumerate(zip(steps, [1, .85, .38+.17*loyal, .71, .48+.11*(arm == 'B')+.08*(device == 'Desktop')])):
                if rng.random() > p:
                    break
                t += pd.Timedelta(seconds=1+int(rng.exponential(70)))
                rows.append([f'S{i}', f'S{i}-{j}', t, name, device, os, country,
                            channel, arm, int(rng.integers(10, 120)) if k == 4 else 0])
            if rng.random() > (.86 if loyal else .35):
                break
            day += int(rng.integers(1, 17))
    return pd.DataFrame(rows, columns='uid sid ts action device platform country channel arm amount'.split())


def retail():
    raw = pd.read_csv('data/retail_raw.csv', parse_dates=['InvoiceDate'])
    x = raw.drop_duplicates().query('Quantity>0 and UnitPrice>0').copy()
    x = x[~x.InvoiceNo.astype(str).str.startswith('C')]
    x['amount'] = x.Quantity*x.UnitPrice
    x = x.groupby(['CustomerID', 'InvoiceNo', 'Country'], as_index=False).agg(
        ts=('InvoiceDate', 'min'), amount=('amount', 'sum'))
    x.columns = ['uid', 'sid', 'country', 'ts', 'amount']
    x['amount'] = x.amount.round(2)
    return x.assign(uid='R'+x.uid.astype(str), sid='R'+x.sid.astype(str), action='purchase', device='Unknown', platform='Unknown', channel='Unknown', arm='NA_real')


def sessions(e):
    s = e.sort_values('ts').groupby('sid', as_index=False).agg(**{c: (c, 'first') for c in 'uid ts device platform country channel arm'.split(
    )}, end=('ts', 'max'), amount=('amount', 'sum'), events=('action', 'size'), last_step=('action', 'last'))
    s['seconds'] = (s.end-s.ts).dt.total_seconds().astype(int)
    s['buyer'] = s.amount.gt(0).astype(int)
    s['day'] = s.ts.dt.normalize()
    s['segment'] = pd.cut(s.groupby('uid').sid.transform('size'), [0, 1, 4, np.inf],
                          labels=['Once', '2–4', '5+']).astype(str)
    return s


def trend(s):
    dates = pd.date_range(s.day.min(), s.day.max())
    a = pd.crosstab(s.day, s.uid).reindex(dates, fill_value=0).gt(0)
    t = pd.DataFrame({str(n): a.rolling(n, min_periods=1).max().sum(axis=1) for n in [1, 7, 30]})
    t.columns = ['DAU', 'WAU', 'MAU']
    t['stickiness'] = t.DAU/t.MAU.replace(0, np.nan)
    t['growth'] = t.DAU.pct_change(fill_method=None).replace(np.inf, np.nan)
    return t.rename_axis('date').reset_index()


def cohorts(s, cut):
    x = s[['uid', 'day']].copy()
    x['week'] = x.day-pd.to_timedelta(x.day.dt.weekday, unit='D')
    x['first'] = x.groupby('uid').week.transform('min')
    x['age'] = (x.week-x['first']).dt.days//7
    c = x.groupby(['first', 'age']).uid.nunique().unstack(fill_value=0)
    c = c.reindex(columns=range((cut-c.index.min()).days//7+1), fill_value=0)
    c = c.div(c[0], axis=0)
    for n in c:
        c.loc[c.index+pd.Timedelta(days=7*n+6) > cut, n] = np.nan
    return c


def breakdown(s, key):
    g = s.groupby(key)
    out = g.agg(users=('uid', 'nunique'), visits=('sid', 'size'),
                gross=('amount', 'sum'), mean_seconds=('seconds', 'mean'))
    out['conversion'] = s[s.buyer == 1].groupby(
        key).uid.nunique().reindex(out.index, fill_value=0)/out.users
    out['frequency'] = out.visits/out.users
    return out.reset_index().sort_values('users', ascending=False)


def funnel(e):
    n = e.groupby('action').sid.nunique().reindex(steps, fill_value=0)
    return pd.DataFrame({'sessions': n, 'lost': n-n.shift(-1), 'drop': 1-n.shift(-1)/n.replace(0, np.nan), 'adoption': e.groupby('action').uid.nunique().reindex(steps, fill_value=0)/e.uid.nunique()}).reset_index()


def experiment(s):
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import fisher_exact
    u = s.sort_values('ts').drop_duplicates('uid')
    g = u.groupby('arm').buyer.agg(['size', 'sum', 'mean'])
    g['low'], g['high'] = proportion_confint(g['sum'], g['size'], method='wilson')
    p = fisher_exact(np.column_stack([g['sum'], g['size']-g['sum']]))[1] if len(g) == 2 else np.nan
    return g.reset_index(), p


def export(df):
    buf = BytesIO()
    df.to_excel(buf, index=False, engine='xlsxwriter')
    return buf.getvalue()
