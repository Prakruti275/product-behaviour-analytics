"""Build a Tableau packaged workbook from the local SQL marts."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parent
data=root.parent/'data'
book=ET.Element('workbook',{'original-version':'10.5','source-platform':'win','version':'10.5','xmlns:user':'http://www.tableausoftware.com/xml/user'})
def add(parent,tag,**attrs):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

sources=add(book,'datasources')
sheets=add(book,'worksheets')
dashboards=add(book,'dashboards')
specs={}
files=[]
for name in ['Visits','Orders','Journey']:
    f=data/(name+'_BI.csv')
    files.append(f)
    with f.open(encoding='utf8') as stream:
        cols=next(csv.reader(stream))
    src=add(sources,'datasource',inline='true',name=name,caption=name,version='10.5')
    conn=add(src,'connection',directory='Data',filename=f.name,separator=',',header='yes',locale='en_US',**{'class':'textscan','characterSet':'UTF-8'})
    rel=add(conn,'relation',name=f.name,table='['+f.name+']',type='table')
    colset=add(rel,'columns',header='yes',separator=',')
    specs[name]={}
    for i,col in enumerate(cols):
        typ='real' if col in ['amount','gross','seconds'] else 'integer' if col in ['age','step','buyer','depth'] else 'string'
        add(colset,'column',name=col,datatype=typ,ordinal=i)
        measure=col in ['amount','gross','seconds','buyer']
        specs[name][col]=dict(name='['+col+']',datatype=typ,role='measure' if measure else 'dimension',type='quantitative' if measure else 'nominal')
        add(src,'column',**specs[name][col])

def chart(title,source,group,metric,agg,mark='Bar'):
    sheet=add(sheets,'worksheet',name=title)
    table=add(sheet,'table')
    view=add(table,'view')
    add(add(view,'datasources'),'datasource',name=source,caption=source)
    deps=add(view,'datasource-dependencies',datasource=source)
    for f in [group,metric]:
        add(deps,'column',**specs[source][f])
    dim='[none:'+group+':nk]'
    val='['+{'Sum':'sum','CountD':'ctd','Avg':'avg','Count':'cnt'}[agg]+':'+metric+':qk]'
    add(deps,'column-instance',column='['+group+']',derivation='None',name=dim,pivot='key',type='nominal')
    add(deps,'column-instance',column='['+metric+']',derivation=agg,name=val,pivot='key',type='quantitative')
    add(view,'aggregation',value='true')
    add(table,'style')
    pane=add(add(table,'panes'),'pane',selection_relaxation_option='selection-relaxation-allow')
    add(add(pane,'view'),'breakdown',value='auto')
    add(pane,'mark',**{'class':mark})
    add(pane,'encodings')
    rule=add(add(pane,'style'),'style-rule',element='mark')
    add(rule,'format',attr='color',value='#164D87' if source!='Orders' else '#16776A')
    row,col=(val,dim) if mark=='Line' else (dim,val)
    add(table,'rows').text='['+source+'].'+row
    add(table,'cols').text='['+source+'].'+col

charts=[
 ('Visitors by channel','Visits','channel','uid','CountD'),
 ('Mean seconds by device','Visits','device','seconds','Avg'),
 ('Sessions by stage','Journey','stage','sid','CountD'),
 ('Buyers by market','Orders','market','customer','CountD'),
 ('Gross GBP by month','Orders','order_month','gross','Sum','Line'),
 ('Mean order GBP by frequency','Orders','frequency_band','gross','Avg')]
for spec in charts:
    chart(*spec)

for title,indices in [('Simulated shopping activity',[2,0,1]),('UCI retail sample GBP',[4,3,5])]:
    dash=add(dashboards,'dashboard',name=title)
    add(dash,'style')
    add(dash,'size',sizing_mode='automatic')
    zones=add(dash,'zones')
    outer=add(zones,'zone',id=1,type_v2='layout-basic',x=0,y=0,w=100000,h=100000)
    layout=[(0,0,100000,48000),(0,48000,50000,52000),(50000,48000,50000,52000)]
    if title.startswith('UCI'):
        layout=[(0,0,65000,58000),(65000,0,35000,100000),(0,58000,65000,42000)]
    for j,(x,y,width,height) in enumerate(layout):
        add(outer,'zone',id=j+2,name=charts[indices[j]][0],x=x,y=y,w=width,h=height)
book.set('source-build','10.5.0 (10500.18.0109.1050)')
windows=add(book,'windows',**{'source-height':900})
for dash in dashboards:
    window=add(windows,'window',name=dash.get('name'),**{'class':'dashboard'})
    views=add(window,'viewpoints')
    for zone in dash.findall('.//zone[@name]'):
        add(add(views,'viewpoint',name=zone.get('name')),'zoom',type='entire-view')
    add(window,'active',id=2)
    add(window,'device-preview')
for sheet in sheets:
    window=add(windows,'window',name=sheet.get('name'),**{'class':'worksheet'})
    add(window,'cards')
    add(add(window,'viewpoint'),'zoom',type='entire-view')
ET.indent(book)
xml=ET.tostring(book,encoding='utf-8',xml_declaration=True)
with ZipFile(root/'Product.twbx','w',ZIP_DEFLATED) as z:
    z.writestr('Product.twb',xml)
    for f in files:
        z.write(f,'Data/'+f.name)
with ZipFile(root/'Product.twbx') as z:
    assert z.testzip() is None
    doc=ET.fromstring(z.read('Product.twb'))
    for link in doc.findall('.//connection'):
        assert link.get('directory')+'/'+link.get('filename') in z.namelist()
    assert len(doc.findall('.//worksheet'))==6
    assert len(doc.findall('.//dashboard'))==2
