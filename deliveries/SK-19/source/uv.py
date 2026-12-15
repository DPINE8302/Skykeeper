"""No third-party modules. Check actual glTF secondary charts per mesh and texture sampling density."""
import os,struct,json,math,statistics
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
audit={}
def coords(n):
    a=doc['accessors'][n];v=doc['bufferViews'][a['bufferView']]
    idx=v.get('byteOffset',0)+a.get('byteOffset',0)
    fmt=struct.Struct('<'+{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]*{'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']])
    return [fmt.unpack_from(raw,idx+i*v.get('byteStride',fmt.size)) for i in range(a['count'])]
def pairs(t):
    for p,q in zip(t,t[1:]+t[:1]):yield p,q
def inside(a,b):
    for tri in [a,b]:
        for p,q in pairs(tri):
            d,e=p[1]-q[1],q[0]-p[0]
            aa=[x*d+y*e for x,y in a];bb=[x*d+y*e for x,y in b]
            if min(max(aa),max(bb))-max(min(aa),min(bb))<=1.e-13:return False
    return True
def area(pts):
    a,b,c=pts
    if len(a)==2:return abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    u=[x-y for x,y in zip(b,a)];v=[x-y for x,y in zip(c,a)]
    return sum((u[i]*v[(i+1)%3]-u[(i+1)%3]*v[i])**2 for i in range(3))**.5
for file in sorted(Path('exports').glob('*_LOD*.glb')):
    d=file.read_bytes();n=struct.unpack_from('<I',d,12)[0];doc=json.loads(d[20:20+n]);raw=d[28+n:]
    for mesh in doc['meshes']:
        t=[];density={}
        for p in mesh['primitives']:
            uv=coords(p['attributes']['TEXCOORD_1']);grain=coords(p['attributes']['TEXCOORD_0']);xyz=coords(p['attributes']['POSITION']);ix=coords(p['indices'])
            k=doc['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorTexture')
            if k:
                image=doc['images'][doc['textures'][k['index']]['source']]['name']
                scale={'brass':205,'pine':768,'sailprint':3072,'oak':1024,'teal':512,'slate':256}[image]
            for j in range(0,len(ix),3):
                ids=[z[0] for z in ix[j:j+3]];tri=[uv[v] for v in ids]
                if k:
                    if image=='sailprint':grain2=[(grain[v][0],grain[v][1]*4/3) for v in ids]
                    else:grain2=[grain[v] for v in ids]
                    dst=scale*math.sqrt(area(grain2)/area([xyz[v] for v in ids]))
                    density.setdefault(image,[]).append(dst)
                xs,ys=zip(*tri);t.append((min(xs),max(xs),min(ys),max(ys),tri))
        count=0;active=[]
        for l,r,b,w,h in sorted(t):
            active=[i for i in active if i[0]>l]
            for _,lo,hi,other in active:
                if b<hi and w>lo and inside(h,other):count+=1
            active.append((r,b,w,h))
        audit[mesh['name']]={'triangles':len(t),'UV1_positive_area_overlap_pairs':count,'UV0_median_area_equivalent_px_per_m':{k:round(statistics.median(v),2) for k,v in density.items()}}
        print(mesh['name'],count,audit[mesh['name']]['UV0_median_area_equivalent_px_per_m'])
Path('qa/uv.json').write_text(json.dumps(audit,indent=2))

