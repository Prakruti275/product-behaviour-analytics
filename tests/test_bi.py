"""Check extracts, report wiring, packaged data and Excel totals without desktop software."""
from pathlib import Path
import base64, gzip, json, re
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import pandas as pd
from openpyxl import load_workbook

def test_bi_totals():
    v=pd.read_csv('data/Visits_BI.csv')
    j=pd.read_csv('data/Journey_BI.csv')
    o=pd.read_csv('data/Orders_BI.csv')
    assert v.sid.is_unique and len(v)==11447 and v.uid.nunique()==4000
    assert v.loc[v.buyer==1,'uid'].nunique()==1244
    assert v.amount.sum()==112667
    assert j.groupby('step').sid.nunique().tolist()==[11447,9734,4687,3287,1770]
    assert j.merge(v[['uid','sid']],on=['uid','sid'],validate='many_to_one').shape[0]==len(j)
    assert v.groupby('uid').age.min().eq(0).all()
    assert (pd.to_datetime(v.week_start)-pd.to_datetime(v.cohort)).dt.days.eq(v.age*7).all()
    assert not set(o.customer)&set(v.uid)
    wb=load_workbook('excel/Retail.xlsx',data_only=True,read_only=True)
    assert len(o)==wb['Dashboard']['C8'].value==3416
    assert round(o.gross.sum(),2)==wb['Dashboard']['D8'].value
    wb.close()

def test_report():
    m=json.loads(Path('powerbi/Product.SemanticModel/model.bim').read_text(encoding='utf8'))['model']
    items={}
    for t in m['tables']:
        name=t['name']
        items[name]={f['name'] for f in t['columns']+t['measures']}
        code=t['partitions'][0]['source']['expression'][1]
        encoded=''.join(re.findall('"([A-Za-z0-9+/=]+)"',code))
        assert gzip.decompress(base64.b64decode(encoded))==Path(f'data/{name}_BI.csv').read_bytes()
    root=Path('powerbi/Product.Report/definition/pages')
    pages=json.loads((root/'pages.json').read_text())['pageOrder']
    assert len(pages)==7
    for i,pid in enumerate(pages):
        visuals=list((root/pid).glob('visuals/*/visual.json'))
        assert len(visuals)==9
        for path in visuals:
            visual=json.loads(path.read_text(encoding='utf8'))['visual']
            for group in visual.get('query',{}).get('queryState',{}).values():
                for projection in group['projections']:
                    table,field=projection['queryRef'].split('.',1)
                    assert field in items[table] and (table=='Orders')==(i==6)

def test_tableau():
    with ZipFile('tableau/Product.twbx') as z:
        doc=ET.fromstring(z.read('Product.twb'))
        assert doc.get('source-build')
        for window in doc.findall('./windows/window'):
            if window.get('class') == 'worksheet':
                assert window.find('cards') is not None
                assert window.find('viewpoint/zoom') is not None
            else:
                assert window.find('viewpoints') is not None
                assert window.find('device-preview') is not None
        names={w.get('name') for w in doc.findall('.//worksheet')}
        assert len(names)==6
        assert {zone.get('name') for zone in doc.findall('.//zone[@name]')}==names
        for file in Path('data').glob('*_BI.csv'):
            assert z.read('Data/'+file.name)==file.read_bytes()


def test_powerbi_desktop_snapshot():
    """A native file is optional in a source checkout, required for the release ZIP."""
    pbix=Path('powerbi/Product.pbix')
    if not pbix.exists():
        import pytest
        pytest.skip('Desktop snapshot not distributed with this checkout')
    with ZipFile(pbix) as z:
        assert z.testzip() is None
        assert z.getinfo('DataModel').file_size > 0
        pages=[n for n in z.namelist() if n.endswith('/page.json')]
        assert len(pages)==7
        assert len([n for n in z.namelist() if n.endswith('/visual.json')])==63
