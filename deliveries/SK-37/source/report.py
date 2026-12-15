"""Compare raw renders. PIL reads lossless pixels only; ImageMagick exports WebP review sizes."""
import os,sys,subprocess as sp,json,hashlib,struct
from pathlib import Path
import numpy as np
from PIL import Image
os.chdir(Path(__file__).resolve().parents[1])
variants=['Cobalt','Smoke','Glass']
views=['Whole','Crown','Deck']
def digest(b):return hashlib.sha256(b).hexdigest()
def data(key):return json.loads(Path('qa/'+key+'.json').read_bytes())
def rgb(path):return np.array(Image.open(path).convert('RGB'))
def image(v,k):return Path('previews/'+v+k+'.png')
def metrics(a,b):
    d=np.abs(a.astype(int)-b.astype(int))
    return dict(n=len(a),mean_abs_channel_8bit=round(float(np.mean(d)),5),median_abs_channel_8bit=float(np.median(d)),p95_abs_channel_8bit=float(np.percentile(d,95)),mean_RGB=[round(float(z),2) for z in a.mean(axis=0)],blue_minus_red_mean=round(float((a[:,2].astype(int)-a[:,0].astype(int)).mean()),2))
base=data('Cobalt');probes=data('probes')
assert digest(json.dumps(data('geometry'),sort_keys=True).encode('utf8'))==base['mesh_and_socket_hash_before']
out={'method':'Pixel-center rays against original visible mesh triangles; material masks in object metres. RGB summaries are from corresponding 8-bit, lossless, pre-WebP pixels. Relative to unmodified Cobalt. Not a subjective quality score.','base_geometry_hash':base['mesh_and_socket_hash_before'],'data':{}}
if len(sys.argv)>1:
    old=rgb(sys.argv[1]);current=rgb(image('Cobalt','Whole'))
    assert current.shape==old.shape==(1105,1258,3)
    delta=int(np.count_nonzero(current!=old))
    out['SK19_frame_1_RGB']={'prior_sha256':digest(old.tobytes()),'current_sha256':digest(current.tobytes()),'differing_channels':delta,'total_comparisons':int(current.size)}
for v in variants:
    q=data(v)
    assert set(q['camera'])==set(views) and q['camera']==base['camera']
    assert q['mesh_and_socket_hash_before']==q['mesh_and_socket_hash_during']==base['mesh_and_socket_hash_before']
    assert q['restored'] and q['verified_sources']==base['verified_sources']
    assert len(q['object_slot_changes'])==(0 if v=='Cobalt' else 3)
    if v!='Cobalt':
        assert {x[1] for x in q['object_slot_changes']}=={0,2,3}
        assert {x[0] for x in q['object_slot_changes']}=={'SHP-02_LOD0'}
        assert q['recipe']['opacity']==1 and not q['recipe']['transmission']
    rv=out['data'][v]={}
    for k in views:
        p=image(v,k);arr=rgb(p);ref=rgb(image('Cobalt',k));spec=q['camera'][k]
        assert arr.shape==ref.shape and list(reversed(arr.shape[:2]))==probes[k]['resolution']
        assert spec['samples']==18 and spec['seed']==0 and spec['pct']==96
        assert arr.shape[1]>1200
        dest=p.with_suffix('.webp')
        sp.run(['convert',str(p),'-quality','83',str(dest)],check=True)
        assert list(Image.open(dest).size)==probes[k]['resolution']
        entry=rv[k]={'raw_RGB_SHA256':digest(arr.tobytes()),'proof_WebP_SHA256':digest(dest.read_bytes()),'resolution':probes[k]['resolution']}
        for label in ['crown_pane','aged_frame','lower_cabin']:
            if not probes[k][label]:continue
            xx,yy=np.asarray(probes[k][label]).T
            entry[label]=metrics(arr[yy,xx],ref[yy,xx])
        if k=='Whole':
            small=Path('previews/'+v+'Thumb.webp')
            sp.run(['convert',str(p),'-resize','240x','-quality','92',str(small)],check=True)
            assert Image.open(small).size==(240,211)
            entry['thumbnail_WebP_SHA256']=digest(small.read_bytes())
            assert entry['crown_pane']['n']>400
        if k=='Deck':assert entry['lower_cabin']['n']>500
        if k=='Crown':assert entry['crown_pane']['n']>500
        print(v,k,entry['resolution'],entry.get('crown_pane',{}).get('blue_minus_red_mean'),entry.get('lower_cabin',{}).get('mean_abs_channel_8bit'))
Path('qa/report.json').write_text(json.dumps(out,indent=2))

