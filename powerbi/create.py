"""Generate a local Power BI project. Run from the repository root after build.py."""
import json, csv, hashlib, gzip, base64
from pathlib import Path

root=Path(__file__).resolve().parent
data=root.parent/'data'
base='https://developer.microsoft.com/json-schemas/fabric/'
project=base+'pbip/pbipProperties/1.0.0/schema.json'
report='Product.Report/'
model='Product.SemanticModel/'
definition=report+'definition/'

def save(path,obj,schema=None):
    p=root/path
    p.parent.mkdir(parents=True,exist_ok=True)
    if schema:
        obj={'$schema':base+'item/'+schema+'/schema.json',**obj}
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

save('Product.pbip',{'$schema':project,'version':'1.0','artifacts':[{'report':{'path':report[:-1]}}],
                     'settings':{'enableAutoRecovery':True}})
save(report+'definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../'+model[:-1]}}},'report/definitionProperties/2.0.0')
save(model+'definition.pbism',{'version':'1.0','settings':{}},'semanticModel/definitionProperties/1.0.0')
save(definition+'version.json',{'version':'2.0.0'},'report/definition/versionMetadata/1.0.0')
save(definition+'report.json',{'themeCollection':{'baseTheme':{'name':'CY24SU10','type':'SharedResources','reportVersionAtImport':'2.0.0'}}},'report/definition/report/2.0.0')

counts='#,0'
money='"£"#,0.00'
rate='0.0%'
measures={
'Visits':{
'Active users':('DISTINCTCOUNT(Visits[uid])',counts),
'Total sessions':('COUNTROWS(Visits)',counts),
'Purchasers':('CALCULATE([Active users],Visits[buyer]=1)+0',counts),
'Conversion rate':('DIVIDE([Purchasers],[Active users])',rate),
'Session seconds':('AVERAGE(Visits[seconds])','0.0'),
'Sessions per user':('DIVIDE([Total sessions],[Active users])','0.00'),
'Simulated sales':('SUM(Visits[amount])',money),
'Cohort users':('VAR offsetWeeks=SELECTEDVALUE(Visits[age],0) VAR _observationEnd=MAXX(ALL(Visits),Visits[day]) RETURN CALCULATE([Active users],REMOVEFILTERS(Visits[age]),KEEPFILTERS(Visits[cohort]<=_observationEnd-7*offsetWeeks-6))',counts),
'Return share':('VAR offsetWeeks=SELECTEDVALUE(Visits[age],0) VAR _observationEnd=MAXX(ALL(Visits),Visits[day]) RETURN DIVIDE(CALCULATE([Active users],KEEPFILTERS(Visits[cohort]<=_observationEnd-7*offsetWeeks-6)),[Cohort users])',rate),
'Viewed product':('DIVIDE(CALCULATE([Active users],Visits[depth]>=2)+0,[Active users])',rate),
'Added to cart':('DIVIDE(CALCULATE([Active users],Visits[depth]>=3)+0,[Active users])',rate),
'Started checkout':('DIVIDE(CALCULATE([Active users],Visits[depth]>=4)+0,[Active users])',rate),
},
'Journey':{
'Stage visits':('DISTINCTCOUNT(Journey[sid])',counts),
'Unique reach':('DISTINCTCOUNT(Journey[uid])',counts),
'Feature adoption':('DIVIDE([Unique reach],[Active users])',rate),
'Exit share':('VAR idx = SELECTEDVALUE(Journey[step]) VAR following = CALCULATE([Stage visits],REMOVEFILTERS(Journey[stage]),Journey[step]=idx+1) RETURN IF(NOT ISBLANK(idx) && idx<5,DIVIDE([Stage visits]-COALESCE(following,0),[Stage visits]))',rate)
},
'Orders':{
'Customers':('DISTINCTCOUNT(Orders[customer])',counts),
'Invoice count':('COUNTROWS(Orders)',counts),
'Gross sales':('SUM(Orders[gross])',money),
'Mean basket':('AVERAGE(Orders[gross])',money),
'Repeat buyers':('DIVIDE(COUNTROWS(FILTER(VALUES(Orders[customer]),[Invoice count]>1))+0,[Customers])',rate)
}}
tables=[]
fields={}
for name,ms in measures.items():
    file=data/(name+'_BI.csv')
    with file.open(encoding='utf8') as f:
        columns=next(csv.reader(f))
    cols=[]
    types=[]
    for col in columns:
        isdate=col in ['day','order_day','first_day','week_start','cohort']
        num=col in ['buyer','depth','seconds','age','step']
        decimal=col in ['amount','gross']
        dtype,mt=('dateTime','type date') if isdate else ('int64','Int64.Type') if num else ('decimal','Currency.Type') if decimal else ('string','type text')
        attr=dict(name=col,dataType=dtype,sourceColumn=col,summarizeBy='none')
        if isdate: attr['formatString']='yyyy-MM-dd'
        cols.append(attr)
        types.append('{"'+col+'", '+mt+'}')
        fields.setdefault(col,name)
    encoded=base64.b64encode(gzip.compress(file.read_bytes(),mtime=0)).decode('ascii')
    pieces=[encoded[i:i+20000] for i in range(0,len(encoded),20000)]
    expr=['let','    Snapshot = Text.Combine({'+','.join('"'+piece+'"' for piece in pieces)+'}),',
          '    Bytes = Binary.Decompress(Binary.FromText(Snapshot, BinaryEncoding.Base64), Compression.GZip),',
          '    Source = Csv.Document(Bytes, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
          '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
          '    Typed = Table.TransformColumnTypes(Headers, {'+', '.join(types)+'}, "en-US")','in','    Typed']
    tables.append(dict(name=name,columns=cols,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))],
        measures=[dict(name=k,expression=v[0],formatString=v[1]) for k,v in ms.items()]))
    fields.update({m:name for m in ms})
save(model+'model.bim',{'name':'Product','compatibilityLevel':1567,'model':{
    'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':tables,
    'relationships':[dict(name='VisitJourney',fromTable='Journey',fromColumn='sid',toTable='Visits',toColumn='sid',crossFilteringBehavior='oneDirection')]}})
(root/'report-measures.dax').write_text('\n'.join('// '+t+'\n'+'\n'.join(k+' = '+v[0] for k,v in ms.items()) for t,ms in measures.items()),encoding='utf8')

def uid(s):
    return hashlib.sha1(s.encode()).hexdigest()[:20]

def ref(f):
    t=fields[f]
    kind='Measure' if f in measures[t] else 'Column'
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':t}},'Property':f}},'queryRef':t+'.'+f,'nativeQueryRef':f}

def literal(v):
    return {'expr':{'Literal':{'Value':v}}}

names=[]
def page(title,source,kpis,charts,filters):
    pid=uid(title)
    names.append(pid)
    folder=definition+'pages/'+pid+'/'
    save(folder+'page.json',dict(name=pid,displayName=title,displayOption='FitToPage',width=1280,height=720),'report/definition/page/2.0.0')
    def visual(kind,label,pos,roles):
        vid=uid(title+label+str(pos))
        config={'visualType':kind,'query':{'queryState':{key:{'projections':[ref(f) for f in fs]} for key,fs in roles.items()}},
            'visualContainerObjects':{'title':[{'properties':{'show':literal('true'),'text':literal("'"+label+"'"),'fontSize':literal('12D'),'fontColor':{'solid':{'color':literal("'#102B4E'")}}}}]}}
        if kind=='slicer':
            config['objects']={'data':[{'properties':{'mode':literal("'Dropdown'")}}]}
        if kind in ('card','slicer'):
            config['visualContainerObjects']['title'][0]['properties']['show']=literal('false')
        if kind=='card':
            config['objects']={'labels':[{'properties':{'labelDisplayUnits':literal('1D'),'fontSize':literal('29D')}}]}
        x,y,w,h=pos
        save(folder+'visuals/'+vid+'/visual.json',dict(name=vid,position=dict(x=x,y=y,width=w,height=h,z=y*1280+x,tabOrder=y*1280+x),visual=config),'report/definition/visualContainer/2.1.0')
    visual('textbox',source,(20,10,1240,62),{})
    p=root/(folder+'visuals/'+uid(title+source+str((20,10,1240,62)))+'/visual.json')
    header=json.loads(p.read_text())
    v=header['visual']
    del v['query'],v['visualContainerObjects']
    v['objects']={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':title+'    /    '+source,'textStyle':{'fontSize':'21pt','fontWeight':'bold','color':'#12335B'}}]}]}}]}
    save(p,header)
    for i,k in enumerate(kpis):
        visual('card',k,(20+i*313,78,300,118),{'Values':[k]})
    for i,(kind,label,category,ms) in enumerate(charts):
        roles={'Values':[category]+ms} if kind=='tableEx' else {'Category':[category],'Y':ms}
        visual(kind,label,(20+628*i,216,612,470),roles)
    for i,fil in enumerate(filters):
        visual('slicer',fil.title(),(960+i*150,5,145,66),{'Values':[fil]})
    if filters:
        header['position']['width']=930
        save(p,header)

sim='SIMULATED'
main=['Active users','Total sessions','Conversion rate','Simulated sales']
features=['Viewed product','Added to cart','Started checkout','Conversion rate']
filters=['device','channel']
page('01 Executive overview',sim,main,[
('lineChart','Daily visitors','day',['Active users']),('clusteredBarChart','Visitors by market','country',['Active users'])],filters)
page('02 Engagement',sim,['Active users','Total sessions','Sessions per user','Session seconds'],[
('clusteredColumnChart','Mean observed seconds','platform',['Session seconds']),('tableEx','Frequency segments','segment',['Active users','Sessions per user','Conversion rate'])],filters)
page('03 Conversion funnel',sim,features,[
('funnel','Sessions reaching each step','stage',['Stage visits']),('tableEx','Loss before the next step','stage',['Stage visits','Exit share'])],filters)
page('04 Retention',sim,['Active users','Total sessions','Sessions per user','Purchasers'],[
('lineChart','Share returning by week since entry','age',['Return share']),('tableEx','Cohort detail by observed week','cohort',['age','Active users','Cohort users','Return share'])],['cohort','device'])
page('05 Feature adoption',sim,features,[
('clusteredBarChart','Unique user reach','stage',['Unique reach']),('tableEx','Share of visitors reaching each action','stage',['Unique reach','Feature adoption'])],filters)
page('06 Acquisition',sim,main,[
('clusteredColumnChart','Buyer share by channel','channel',['Conversion rate']),('tableEx','Channel performance','channel',['Active users','Purchasers','Simulated sales'])],['device','country'])
page('07 Retail orders','UCI SAMPLE  /  GBP',['Customers','Invoice count','Gross sales','Repeat buyers'],[
('lineChart','Monthly gross sales (Dec 2011 partial)','order_month',['Gross sales']),('tableEx','Market comparison','market',['Customers','Invoice count','Gross sales','Mean basket'])],['market','frequency_band'])
save(definition+'pages/pages.json',dict(pageOrder=names,activePageName=names[0]),'report/definition/pagesMetadata/1.0.0')


