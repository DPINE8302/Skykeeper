"""Authoring samples of 2 m swissALTI3D bare earth from swisstopo, LV95.
Never shipped with the player. Run from the project root. Only named, hashed
tiles used in a study are read. See https://www.swisstopo.admin.ch/en/conditions-geodata
"""
from pathlib import Path
import json,os,hashlib,sys,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
import numpy as np
import rasterio
from pyproj import Transformer

C=Path(os.environ.get('SKY_CACHE','Library/Continent'))/'relief'
C.mkdir(parents=True,exist_ok=True)
samples={'finsteraar':(2648,1156,2658,1166),'eiger':(2639,1155,2647,1163)}
url='https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissalti3d/items'
def request(u):
    assert urlparse(u).hostname=='data.geo.admin.ch' and u.startswith('https://')
    return subprocess.check_output(['curl','--fail','--silent','--show-error','--connect-timeout','12','--max-time','45','--retry','3',u])
def index(rect):
    west,south,east,north=rect
    t=Transformer.from_crs(2056,4326,always_xy=True)
    p,q=t.transform(west*1000+220,south*1000+220)
    r,s=t.transform(east*1000-220,north*1000-220)
    page=f'{url}?bbox={p:.6f},{q:.6f},{r:.6f},{s:.6f}&limit=100'
    found={}
    while page:
        response=json.loads(request(page))
        for item in response['features']:
            for name,asset in item['assets'].items():
                if not name.endswith('_2_2056_5728.tif'):continue
                _,year,cell,*_=name.split('_')
                x,z=map(int,cell.split('-'))
                if not west<=x<east or not south<=z<north:continue
                if cell in found and found[cell][0]>=year:continue
                digest=asset['checksum:multihash']
                assert digest.startswith('1220')
                found[cell]=(year,asset['href'],digest[4:].lower())
        page=next((a['href']for a in response['links']if a['rel']=='next'),None)
    assert len(found)==(east-west)*(north-south),len(found)
    return found
def get(entry):
    cell,(_,u,key)=entry
    path=C/u.split('/')[-1]
    ok=lambda: path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==key
    if not ok():
        b=request(u)
        assert hashlib.sha256(b).hexdigest()==key,cell
        path.write_bytes(b)
    return cell,path
def survey(name):
    bounds=samples[name]
    record=C/(name+'-source.json')
    if not record.exists():record.write_text(json.dumps(index(bounds),sort_keys=True,indent=1))
    files=json.loads(record.read_text())
    w,s,e,n=bounds
    print(name,len(files),'tiles • Source swisstopo',flush=True)
    with ThreadPoolExecutor(5) as pool:
        a=np.empty(((n-s)*500,(e-w)*500),'<f4')
        for cell,path in pool.map(get,files.items()):
            x,y=map(int,cell.split('-'))
            u,v=(x-w)*500,(n-1-y)*500
            with rasterio.open(path) as f:
                assert f.width==500 and f.height==500
                a[v:v+500,u:u+500]=f.read(1)
    assert a.min()>0 and a.max()<4800
    print(name,a.min(),a.max(),np.unravel_index(a.argmax(),a.shape),flush=True)
    np.save(C/(name+'.npy'),a)
if __name__=='__main__':
    for name in sys.argv[1:] or samples:survey(name)
