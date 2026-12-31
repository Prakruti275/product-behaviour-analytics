from src.core import *
import logging
import sqlite3
import os
from pathlib import Path


def build():
    tables = {}
    for source, e in [('UCI', retail()), ('Simulation', simulate())]:
        e = e.drop_duplicates().sort_values('ts')
        assert not e.isna().any().any() and e.amount.ge(0).all()
        assert e.groupby('sid').uid.nunique().max() == 1
        if source == 'Simulation':
            assert all(list(g) == steps[:len(g)] for _, g in e.groupby('sid').action)
        e.to_csv(f'data/{source}.csv', index=False)
        s = sessions(e)
        assert np.isclose(s.amount.sum(), e.amount.sum())
        s.to_csv(f'data/{source}_sessions.csv', index=False)
        print(source, len(e), len(s), s.uid.nunique(), s.amount.sum(),
              s.buyer.sum(), s.uid.value_counts().gt(1).mean())
        tables[source] = e.assign(source_name=source)
    e = pd.concat(tables.values(), ignore_index=True)
    e['eid'] = e.index+1
    s = pd.concat([sessions(x) for x in tables.values()])
    frames = {'users': e[['uid', 'source_name']].drop_duplicates()}
    for name, cols, key in [('channels', ['channel'], 'cid'), ('devices', ['device', 'platform'], 'did')]:
        d = s[cols].drop_duplicates().reset_index(drop=True)
        d[key] = d.index+1
        frames[name] = d
        s = s.merge(d, on=cols, validate='many_to_one')
    frames['sessions'] = s['sid uid did cid country arm ts seconds segment'.split()]
    frames['events'] = e[['eid', 'sid', 'ts', 'action']]
    frames['conversions'] = e.loc[e.action == 'purchase', ['eid', 'amount']]
    Path('data/build.tmp').unlink(missing_ok=True)
    db = sqlite3.connect('data/build.tmp')
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript(Path('sql/schema.sql').read_text())
    for name, df in frames.items():
        df.to_csv(f'data/{name}.csv', index=False)
        df.to_sql(name, db, index=False, if_exists='append')
    assert not db.execute('pragma foreign_key_check').fetchall()
    assert db.execute('select count(*) from activity').fetchone()[0] == len(s)
    db.close()
    os.replace('data/build.tmp', 'data/product.db')
    from src.reporting import publish
    publish()


if __name__ == '__main__':
    try:
        build()
    except Exception:
        logging.basicConfig(filename='etl.log', level=logging.ERROR)
        logging.exception('Build failed')
        raise
