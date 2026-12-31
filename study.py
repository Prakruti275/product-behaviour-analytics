"""Author and execute the learning notebook from the project root."""
import nbformat as nb
from nbclient import NotebookClient
cells = []


def lesson(title, note, code):
    cells.extend([nb.v4.new_markdown_cell('## '+title+'\n'+note), nb.v4.new_code_cell(code.strip())])


lesson('01 · Audit the input', 'The extract already excludes anonymous customers. Count remaining gaps before filling missing product names for display. Exact duplicate lines may be genuine repeated scans. Removing them is an assumption. Keep positive priced sales for gross demand and exclude cancellations. Invoice timestamps have no supplied timezone.', """
from pathlib import Path
import os
if Path.cwd().name=='notebooks': os.chdir('..')
from src.core import *
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from scipy import stats
import statsmodels.formula.api as smf
raw=pd.read_csv('data/retail_raw.csv')
print(raw.shape,raw.isna().sum(),raw.duplicated().sum())
raw['Description']=raw.Description.fillna('Unknown')
raw['InvoiceDate']=pd.to_datetime(raw.InvoiceDate,errors='raise')
print(raw.dtypes)
orders=retail()
print(orders.amount.describe(),orders.uid.nunique())
""")
lesson('02 · Sessions and outliers', 'A supplied session key keeps events together. First to last time measures observed duration and misses time after the last event. A one-event visit has zero observed seconds. Flag unusually large orders above Q3 plus 1.5 interquartile ranges. Wholesale orders may be legitimate so keep them.', """
e=pd.read_csv('data/Simulation.csv',parse_dates=['ts'])
s=sessions(e)
assert s.sid.is_unique and s.seconds.ge(0).all()
q1,q3=orders.amount.quantile([.25,.75])
print('High orders', (orders.amount>q3+1.5*(q3-q1)).sum())
print(s.seconds.agg(['mean','median','var','std']))
print(e.groupby('sid').action.apply(' → '.join).value_counts())
print(breakdown(s,'channel'))
""")
lesson('03 · Read the behaviour', 'Lines reveal changes over time. A histogram exposes zero and long visits. Bars compare discrete groups. A funnel compares ordered stages. Cohort heatmaps align equally aged users. A horizontal country ranking lets long labels fit. Plotly gives tooltips in the app. All charts except country are simulated.', """
sns.set_theme(style='whitegrid',palette='deep')
fig,axes=plt.subplots(3,2,figsize=(13,11),layout='constrained')
fig.suptitle('Simulated user behaviour   /   Country chart uses observed UCI buyers',fontsize=15)
a=axes.ravel()
trend(s).set_index('date')[['DAU','WAU','MAU']].plot(ax=a[0],title='Active users')
s.seconds.hist(ax=a[1],bins=40); a[1].set_title('Observed seconds')
for ax,key,y in zip(a[2:5],['device','segment','country'],['users','conversion','users']):
    breakdown(sessions(orders) if key=='country' else s,key).head(6).set_index(key)[y].plot.barh(ax=ax,title=key+' · '+y)
f=funnel(e)
f.set_index('action').adoption.plot.barh(ax=a[5],title='Feature adoption')
fig.savefig('screenshots/analysis.png',dpi=120)
plt.show()
sns.heatmap(cohorts(s,s.day.max()),cmap='Blues')
plt.show()
px.funnel(f,x='sessions',y='action',title='Simulated shopping sessions').write_html('screenshots/funnel.html',include_plotlyjs='cdn')
print(f)
""")
lesson('04 · Associations', 'Use one row per simulated user. Pearson correlation measures linear association. Colours highlight redundant predictors. The logit model estimates log odds of first-visit purchase with device adjustment. Exponentiate coefficients for odds ratios. Avoid using the final event count to predict purchase because purchase adds an event.', """
u=s.sort_values('ts').drop_duplicates('uid')
sns.heatmap(s.groupby('uid')[['events','seconds','amount','buyer']].sum().corr(),annot=True,center=0,cmap='vlag')
plt.show()
fit=smf.logit('buyer ~ C(arm)+C(device)',data=u).fit(disp=False)
print(np.exp(fit.params),fit.pvalues)
""")
lesson('05 · Simulated checkout experiment', 'Randomize once per user. A uses standard checkout and B simplified checkout. Freeze first-visit purchase as primary outcome. Under constant independent success probability each outcome is Bernoulli and the total is binomial. Test equal conversion with two-sided Fisher and chi-square as a large-sample check. Wilson bars describe arm uncertainty. Use the difference interval to judge lift. Welch tests a secondary duration outcome with unequal variance. A longer visit could mean friction.', """
from statsmodels.stats.proportion import confint_proportions_2indep
g,p=experiment(s)
a,b=g.to_dict('records')
print(g,'Fisher p',p,'risk difference',b['mean']-a['mean'])
print('95% Newcombe interval',confint_proportions_2indep(b['sum'],b['size'],a['sum'],a['size'],method='newcomb'))
print(stats.chi2_contingency(pd.crosstab(u.arm,u.buyer)))
print(stats.ttest_ind(u[u.arm=='A'].seconds,u[u.arm=='B'].seconds,equal_var=False))
print('Example probability of exactly two conversions in ten',stats.binom.pmf(2,10,.15))
plt.errorbar(g.arm,g['mean'],yerr=[g['mean']-g.low,g.high-g['mean']],fmt='o',capsize=6)
plt.title('Simulated conversion and 95% intervals')
plt.show()
""")
cells.append(nb.v4.new_markdown_cell('At a prespecified 5% level, a primary p below .05 is evidence against equal rates. Check assignment balance, economic value and guardrails such as refunds before shipping. Do not repeatedly peek or pick the best subgroup. Simulation cannot justify a production rollout.'))
book = nb.v4.new_notebook(cells=cells)
NotebookClient(book, kernel_name='python3', timeout=180).execute()
nb.write(book, 'notebooks/analysis.ipynb')


