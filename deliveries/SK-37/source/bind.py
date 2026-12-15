"""Confirm the same exact raw triangle streams and hardware sockets are supplied both loose and assembled."""
import hashlib,json,os,struct,sys
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parents[1];os.chdir(here)
D=Path(sys.argv[1]).resolve()
def hash(b):return hashlib.sha256(b).hexdigest()
def inspect(name):
    raw=(D/name).read_bytes();N=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+N]);buf=raw[28+N:]
    def values(index):
        a=doc['accessors'][index];view=doc['bufferViews'][a['bufferView']]
        k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        offset=view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],k),dtype=dtype,buffer=buf,offset=offset,strides=(view.get('byteStride',k*dtype.itemsize),dtype.itemsize))
    n=next(n for n in doc['nodes'] if n['name']=='SHP-02_LOD0');m=doc['meshes'][n['mesh']]
    assert not any(k in n for k in ['translation','rotation','scale','matrix'])
    sockets=[n for n in doc['nodes'] if n['name'].startswith('SKT_')]
    result={'source':hash(raw),'sockets':{n['name']:n.get('translation',[0,0,0]) for n in sockets},'streams':{},'gate':{}}
    for p in m['primitives']:
        ix=p['material'];label=doc['materials'][ix]['name']
        a={'index':p['indices'],**p['attributes']}
        result['streams'][label]={k:hash(values(v).tobytes()) for k,v in sorted(a.items())}
        vertices=values(a['POSITION']);idx=values(a['index']).reshape(-1,3)
        xyz=vertices[idx].mean(1);x=xyz[:,0];Y=xyz[:,1];t=xyz[:,2]+.78
        gate=np.zeros(len(idx),dtype=bool)
        if ix==3:gate=(Y>2.756)&(np.abs(t)<1.987)
        if ix in [0,2]:gate=(Y>2.756)&(np.abs(t)<1.919)&(np.abs(x)<1.421)&(x*x+(t+1.075)**2>.244**2)
        result['gate'][label]={'triangles':len(idx),'centroids_inside_gate':int(gate.sum()),'triangles_strictly_below_gate':int((vertices[idx][:,:,1].max(1)<2.756).sum())}
        if gate.any():
            assert ix in [0,2,3]
            result['gate'][label]['centroid_Y_range']=list(map(float,[min(Y[gate]),max(Y[gate])]))
        if ix==3:assert not np.any(gate & ((t>1.993)|(Y<2.756)))
    return result
a=inspect('SK-01_LOD0.glb');b=inspect('SHP-02_LOD0.glb')
assert a['source']=='482975515f6587c4ae4993c8646e15514a6eab62f6c558333fb1e3c70a5db629'
assert b['source']=='661c61e501ca5c258b5f5863b63df1f49030b78c92fc8db829bdbe5131319e20'
for k in ['sockets','streams','gate']:assert a[k]==b[k],k
report={'assembled':a['source'],'standalone':b['source'],'sockets':a['sockets'],'identical_streams':a['streams'],'centroid_sample_only_not_face_selection':a['gate']}
print(sum(v['triangles'] for v in a['gate'].values()),'triangles,',len(a['sockets']),'matching sockets')
print({k:v['centroids_inside_gate'] for k,v in a['gate'].items()})
Path('qa/bind.json').write_text(json.dumps(report,indent=2))

