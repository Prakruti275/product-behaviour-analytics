import pandas as pd
import numpy as np
from src.core import cohorts, trend, sessions, retail, export


def test_zero_days():
    frame = pd.DataFrame({'uid': ['a', 'b', 'a', 'a'], 'day': pd.to_datetime(
        ['2025-01-06', '2025-01-06', '2025-01-13', '2025-02-06'])})
    t = trend(frame)
    assert t.iloc[0].DAU == 2 and t.iloc[1].growth == -1
    assert np.isnan(t.iloc[7].growth)
    assert t.iloc[7].WAU == 1 and t.iloc[7].MAU == 2
    assert t.iloc[30].MAU == 1
    c = cohorts(frame, frame.day.max())
    assert c.iloc[0, 1] == .5 and c.iloc[0, 2] == 0 and pd.isna(c.iloc[0, 4])


def test_real_grain():
    real = retail()
    assert real.sid.is_unique and real.amount.gt(0).all()
    assert real.uid.nunique() == 872 and len(real) == 3416
    assert np.isclose(real.amount.sum(), 1599081.24, rtol=0, atol=.005)
    s = sessions(real)
    assert s.seconds.eq(0).all()
    assert s.uid.value_counts().gt(1).sum() == 579


def test_excel():
    from io import BytesIO
    inp = pd.read_csv('data/Simulation_sessions.csv').head(40)
    result = pd.read_excel(BytesIO(export(inp)))
    assert result.sid.tolist() == inp.sid.tolist()
    assert result.amount.sum() == inp.amount.sum()


def test_paths():
    e = pd.read_csv('data/Simulation.csv', parse_dates=['ts'])
    s = sessions(e)
    assert s.groupby('uid').arm.nunique().max() == 1
    assert (s[s.events == 1].seconds == 0).all()
    assert (s[s.events > 1].seconds > 0).all()
    assert (s.last_step.eq('purchase') == s.buyer.eq(1)).all()
