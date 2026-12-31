import plotly.express as px
import streamlit as st
from src.core import *
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

st.set_page_config(page_title='Product analytics', layout='wide')
pages = ['Executive Overview', 'User Engagement', 'Conversion Funnel', 'Retention and Cohort Analysis', 'Feature Analytics',
         'Acquisition Analytics', 'User Segmentation', 'A/B Testing', 'Churn Analytics', 'Business Recommendations']
st.markdown(
    '<style>div[data-testid="stMetric"]{background:#eff5fd;border-top:3px solid #2760b2;border-radius:8px;padding:14px} h1{letter-spacing:-1px}</style>', unsafe_allow_html=True)


@st.cache_data
def load(name, version):
    return pd.read_csv(f'data/{name}.csv', parse_dates=['ts']), pd.read_csv(f'data/{name}_sessions.csv', parse_dates=['ts', 'day', 'end'])


with st.sidebar:
    st.subheader('Product intelligence')
    name = st.selectbox('Data source', ['Simulation', 'UCI'])
    real = name == 'UCI'
    page = pages.index(st.radio('Workspace', pages))
    ev, base = load(name, tuple(
        Path(f'data/{name}{suffix}.csv').stat().st_mtime_ns for suffix in ('', '_sessions')))
    dates = st.date_input('Session or order start', (base.day.min(), base.day.max()),
                          min_value=base.day.min(), max_value=base.day.max())
    if len(dates) != 2:
        st.stop()
    start, cut = map(pd.Timestamp, dates)
    s = base[base.day.between(start, cut)]
    for key in ['device', 'country', 'segment']:
        selected = st.multiselect(key.title(), sorted(base[key].unique()))
        if selected:
            s = s[s[key].isin(selected)]
    st.caption('Segment counts visits or orders across the full source history. Blank filters include all.')
st.caption('UCI ONLINE RETAIL   /   OBSERVED ORDERS · GBP' if real else 'SIMULATED PRODUCT   /   TRAINING DATA · FICTIONAL GBP')
st.title(pages[page])
if s.empty:
    st.warning('No activity matches this selection.')
    st.stop()
if real:
    st.info('Buyer histories only. Each invoice counts as one order. Browsing, duration, device, acquisition and experiments are unavailable.')
e = ev[ev.sid.isin(s.sid)]
n = s.uid.nunique()
r = s.uid.value_counts().gt(1).mean()
b = s.groupby('uid').buyer.max().mean()
unit = 'Orders' if real else 'Sessions'
for col, (label, value) in zip(st.columns(4), [('Buyers' if real else 'Active users', f'{n:,}'), (unit, f'{len(s):,}'), ('Repeat rate' if real else 'Conversion', f'{r if real else b:.1%}'), ('Gross sales', f'£{s.amount.sum():,.2f}')]):
    col.metric(label, value)


def chart(fig):
    fig.update_layout(template='plotly_white', margin=dict(l=10, r=10, t=45, b=15),
                      height=365, font_color='#0a2446', legend_title_text='')
    st.plotly_chart(fig, width='stretch')


def bars(df, x, y, title):
    chart(px.bar(df, x=x, y=y, title=title, color_discrete_sequence=['#1857ad']))


def table(df):
    st.dataframe(df, hide_index=True, width='stretch')


f = funnel(e)
c = cohorts(s, cut)
if real and page in [2, 4, 5, 7]:
    st.warning('Choose Simulation to study this question. Orders alone cannot measure it.')
elif page == 0:
    t = trend(s)
    chart(px.line(t, x='date', y=['DAU', 'WAU', 'MAU'], title='Unique buyers' if real else 'Rolling active users',
          color_discrete_sequence=['#0d2849', '#148272', '#427de2']))
    st.caption('Windows begin at the first matching activity and end at the last. Early windows are partial.')
    st.write(f'Gross per user £{s.amount.sum()/n:,.2f} · {unit} per user {len(s)/n:.2f} · Repeat {r:.1%}')
    with st.expander('Daily growth and stickiness'):
        chart(px.line(t, x='date', y='growth', title='Daily change in active users').update_yaxes(tickformat='.0%'))
        table(t)
    bars(breakdown(s, 'country').head(12), 'country', 'users', 'Leading countries by users')
elif page == 1:
    if not real:
        st.metric('Mean observed seconds', round(s.seconds.mean(), 1))
        chart(px.histogram(s, x='seconds', nbins=40, title='Time between first and last event'))
        bars(breakdown(s, 'device'), 'device', 'users', 'Device reach')
        table(breakdown(s, 'platform'))
    bars(s.uid.value_counts().value_counts().sort_index().rename_axis(
        'frequency').reset_index(name='users'), 'frequency', 'users', unit+' per user')
elif page == 2:
    chart(px.funnel(f, x='sessions', y='action', title='Ordered session paths'))
    table(f)
    st.caption('Lost counts sessions ending here before the next stage. Rates are fractions.')
elif page == 3:
    st.caption('First matching Monday week × weeks since entry. Blank cells are incomplete. The first week may start midweek.')
    if c.isna().all().all():
        st.info('This window has no completed cohort week. Include a Sunday after the first visit.')
    else:
        chart(px.imshow(c.to_numpy(), x=list(c.columns), y=c.index.strftime('%Y-%m-%d'), aspect='auto',
              color_continuous_scale='Blues', zmin=0, zmax=1, labels={'x': 'Week offset', 'y': 'Cohort', 'color': 'Share'}))
        table(c.rename(columns=str).reset_index())
elif page == 4:
    bars(f, 'action', 'adoption', 'Share of users reaching each feature')
    st.metric('Activation · viewed a product', f'{f.adoption.iloc[1]:.1%}')
    bars(s.last_step.value_counts().rename_axis('exit').reset_index(
        name='sessions'), 'exit', 'sessions', 'Last observed action')
elif page in [5, 6]:
    key = 'channel' if page == 5 else 'segment'
    g = breakdown(s, key)
    if real:
        g = g.drop(columns=['mean_seconds', 'conversion']).rename(columns={'visits': 'orders'})
    bars(g, key, 'frequency' if real else 'conversion', 'Orders per buyer' if real else 'Buyer share')
    table(g)
elif page == 7:
    g, p = experiment(s)
    st.write('A · standard checkout / B · simplified checkout. First matching visit per user. Filtered comparisons are exploratory.')
    chart(px.bar(g, x='arm', y='mean', error_y=g.high -
          g['mean'], error_y_minus=g['mean']-g.low, title='Conversion with 95% Wilson intervals'))
    table(g)
    if len(g) == 2:
        st.write(
            f'B − A {100*g["mean"].diff().iloc[-1]:+.2f} percentage points · two-sided Fisher p = {p:.4g}')
        st.caption('At 5%, this comparison shows evidence of a difference.' if p <
                   .05 else 'At 5%, this comparison is inconclusive. A small observed gain alone does not justify a rollout.')
    else:
        st.info('Both arms are required for a comparison.')
elif page == 8:
    prior = set(s.loc[s.day.between(cut-pd.Timedelta(days=55), cut-pd.Timedelta(days=28)), 'uid'])
    current = set(s.loc[s.day > cut-pd.Timedelta(days=28), 'uid'])
    if (cut-start).days < 55 or not prior:
        st.warning('Select at least 56 days with prior activity.')
    else:
        st.metric('28-day inactivity proxy', f'{len(prior-current)/len(prior):.1%}')
        st.write('Of users active in the prior 28 days, how many did not return in the latest 28?')
        bars(pd.DataFrame({'status': ['Returned', 'Inactive'], 'users': [
             len(prior & current), len(prior-current)]}), 'status', 'users', 'Previous window users')
else:
    st.write(f'{n-s.uid.value_counts().gt(1).sum():,} users appear once ({1-r:.1%}). Test a reminder against a holdout and compare 28-day returns with equal follow-up.')
    if not real:
        row = f.loc[f.lost.idxmax()]
        st.write(f'{int(row.lost):,} sessions ended at {row.action}, the largest absolute loss among intermediate steps. Inspect errors and test a clearer next action.' if row.lost else 'All observed sessions completed.')
        top = breakdown(s, 'channel').sort_values('conversion').iloc[-1]
        st.write(f'{top.channel} leads or ties at {top.conversion:.1%} conversion across {top.users} users. Check acquisition cost and sample size before reallocating budget.')
    else:
        share = s.groupby('uid').amount.sum().nlargest(10).sum()/s.amount.sum()
        st.write(
            f'The top {min(n,10)} buyers account for {share:.1%} of gross sales. Monitor reorder intervals for large accounts separately.')
    st.caption('Observed associations cannot identify causes of exit.')
st.divider()
@st.cache_data(max_entries=8, show_spinner=False)
def downloads(frame):
    return frame.to_csv(index=False), export(frame)


out = s[['uid', 'sid', 'ts', 'country', 'segment', 'amount']] if real else s
csv_data, excel_data = downloads(out)
a, d = st.columns(2)
a.download_button('Download filtered CSV', csv_data, f'{name}.csv', 'text/csv')
d.download_button('Download filtered Excel', excel_data, f'{name}.xlsx',
                  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
