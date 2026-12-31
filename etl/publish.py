"""Build an offline HTML dashboard with aggregate data only."""
from pathlib import Path
import pandas as pd
import json

v = pd.read_csv('data/Visits_BI.csv')
o = pd.read_csv('data/Orders_BI.csv')
def summary(x):
    return [x.uid.nunique(), x.loc[x.buyer.eq(1),'uid'].nunique(),
            *[int(x.depth.ge(i).sum()) for i in range(1,6)]]
stats = {'All channels':summary(v), **{k:summary(x) for k,x in v.groupby('channel')}}
assert stats['All channels'] == [4000,1244,11447,9734,4687,3287,1770]
sales = o.groupby('order_month').gross.sum().round(2).to_dict()
assert round(sum(sales.values()),2)==1599081.24
html = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Product analytics | Purchase journeys</title>
<style>
body{background:#f2f5f8;color:#102944;font:16px/1.55 system-ui;margin:5% auto;padding:0 5%;max-width:980px}
small{letter-spacing:2px;color:#057362;font-weight:700}
h1{font-size:clamp(32px,5vw,54px);letter-spacing:-.04em;margin:8px 0}
h2{margin:0}section{background:white;border-radius:18px;padding:4%;margin:24px 0}
select{padding:10px;font:inherit;border:1px solid #b0c4ce;border-radius:8px;background:white}
.row{display:grid;grid-template-columns:5em 1fr 5em;align-items:center;margin:12px 0;text-align:right;gap:12px}
.row span{text-align:left}i{display:block;background:#1760bc;height:22px;border-radius:4px}
#sales i{background:#098571}a{color:#1256a6}strong{font-size:24px}p{max-width:68ch}
</style>
<small>PRODUCT ANALYTICS &nbsp; / &nbsp; 01</small>
<h1>Where do shoppers leave?</h1>
Simulated app activity · 6 January to 27 April 2025
<section><label>Acquisition channel &nbsp;<select id=filter></select></label>
<p id=summary aria-live=polite></p><h2>Sessions reaching each step</h2>
<div id=funnel></div><p id=loss></p>
User conversion counts each buyer once. The funnel counts every qualifying visit.</section>
<small>ONLINE RETAIL &nbsp; / &nbsp; 02</small><h2>Monthly gross sales</h2>
Separate UCI sample · GBP · December 2011 is a partial month
<section><strong>£1,599,081.24</strong> across 3,416 invoices from 872 buyers<div id=sales></div></section>
<p>Adapted from <a href="https://doi.org/10.24432/C5BW33">Daqing Chen, Online Retail, UCI</a>
under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
Customer IDs divisible by five, positive lines only, duplicates and cancellations removed. Sales exclude refunds.</p>
<a href="https://github.com/Prakruti275/product-behaviour-analytics">Explore the code and BI reports →</a>
<script>
const stats=STATS_DATA, monthly=MONTH_DATA;
const el=id=>document.getElementById(id), fmt=n=>n.toLocaleString('en-GB');
function bars(id,names,nums,prefix=''){
el(id).innerHTML=nums.map((n,i)=>'<div class=row><span>'+names[i]+'</span><div><i style="width:'+100*n/Math.max(...nums)+'%"></i></div>'+prefix+fmt(Math.round(n))+'</div>').join('')
}
const selector=el('filter'), labels=['Visit','View','Cart','Checkout','Purchase'];
for(const k of Object.keys(stats))selector.add(new Option(k,k));
selector.onchange=()=>{
const [users,buyers,...counts]=stats[selector.value];
el('summary').innerHTML='<strong>'+(100*buyers/users).toFixed(1)+'% conversion</strong> · '+fmt(buyers)+' buyers among '+fmt(users)+' users';
bars('funnel',labels,counts);
const drops=counts.slice(1).map((n,i)=>1-n/counts[i]), j=drops.indexOf(Math.max(...drops));
el('loss').textContent='Largest percentage drop from '+labels[j]+' to '+labels[j+1]+' · '+(100*drops[j]).toFixed(1)+'% of sessions left at this step.';
};
selector.onchange();bars('sales',Object.keys(monthly),Object.values(monthly),'£');
</script></html>"""
Path('docs/index.html').write_text(html.replace('STATS_DATA',json.dumps(stats)).replace('MONTH_DATA',json.dumps(sales)),encoding='utf8')
