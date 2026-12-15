"""Exactly intersect the folded, exported triangle buffers with a transverse plane. Python 3."""
import os,struct,json,hashlib,collections
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def coords(n):
    a=doc['accessors'][n];v=doc['bufferViews'][a['bufferView']]
    idx=v.get('byteOffset',0)+a.get('byteOffset',0)
    fmt=struct.Struct('<'+{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]*{'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']])
    return [fmt.unpack_from(raw,idx+i*v.get('byteStride',fmt.size)) for i in range(a['count'])]
def pairs(t):
    for p,q in zip(t,t[1:]+t[:1]):yield p,q

def loops(edges):
    graph=collections.defaultdict(list)
    for p,q in edges:
        graph[p].append(q);graph[q].append(p)
    assert all(len(x)==2 for x in graph.values())
    while graph:
        a=next(iter(graph))
        b=graph.pop(a)[0];c=[a]
        while b!=a:
            prev=c[-1]
            c.append(b)
            b=next(x for x in graph.pop(b) if x!=prev)
        yield c
plane=.3037;scale=6000
out={'source':'LOD0 mesh triangles / Motion frame 61 reimport translations','cut_z_m':plane,'units':'m'}
pose=json.loads(Path('qa/fit.json').read_bytes())
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">','<rect width="1600" height="1000" fill="#112636"/>']
def txt(x,y,v,size=20,c='#edf4ef',bold='normal',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{anchor}" font-family="DejaVu Sans" font-size="{size}" font-weight="{bold}">{v}</text>')
txt(67,61,'SKYKEEPER    /    S5    /    TRANSPORT    /    31',20,'#83cebd','bold')
txt(67,119,'Nested spar sections',42,'#f7d991','bold')
txt(67,160,'Cut at +303.7 mm from origin • folded pose, key 61 • LOD0 • 10 mm grid • XY plane, +Y up',21)
def line(x,y,w,h,color,width=1):
    svg.append(f'<path d="M{x} {y}l{w} {h}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
colors=['#f0c77a','#76c9bc','#dfeae4']
for q,(tag,stem) in enumerate([('GLD-01','Keel spar'),('GLD-02','Wing rib')]):
    u=415+770*q;v=532
    for k in range(-5,6):
        c='#4b6a76' if not k else '#b4c7cc'
        line(u-300,v+k*60,600,0,c);line(u+k*60,v-300,0,600,c)
    blob=Path('exports/'+tag+'_LOD0.glb').read_bytes();n=struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:20+n]);raw=blob[28+n:]
    assert hashlib.sha256(blob).hexdigest()==pose['dependencies'][tag+'_LOD0.glb']
    offsets=[0,*pose[tag]['Motion']['states'][-1]['translations']]
    data=out[tag]={}
    for idx,stage in enumerate(['Foot','Reach','Tongue']):
        mesh=next(m for m in doc['meshes'] if stage+'Body' in m['name'])
        z0=plane-offsets[idx]
        ls=[]
        for p in mesh['primitives']:
            xyz=coords(p['attributes']['POSITION']);ix=coords(p['indices'])
            for j in range(0,len(ix),3):
                tri=[xyz[i[0]] for i in ix[j:j+3]]
                hits=[]
                for a,b in pairs(tri):
                    if (a[2]>z0)==(b[2]>z0):continue
                    t=(z0-a[2])/(b[2]-a[2])
                    hits.append(tuple(round(a[i]+t*(b[i]-a[i]),8) for i in range(2)))
                if len(hits)==2 and hits[0]!=hits[1]:ls.append(hits)
        rings=list(loops(ls));assert rings
        extent=[]
        for ring in rings:
            extent.append([max(p[k] for p in ring)-min(p[k] for p in ring) for k in (0,1)])
        data[stage]={'segments':len(ls),'closed_contours':len(rings),'cross_section_xy_m':extent,'node_z':offsets[idx]}
        d=' '.join('M'+' L'.join('%.4f %.4f'%(u+x*scale,v-y*scale) for x,y in ring)+' Z' for ring in rings)
        svg.append(f'<path d="{d}" fill-rule="evenodd" fill="{colors[idx]}" fill-opacity=".68" stroke="{colors[idx]}" stroke-linejoin="round" stroke-width="2.8"/>')
    h=data['Foot']['cross_section_xy_m']
    outer='%.1f × %.1f mm'%(1000*max(a for a,b in h),1000*max(b for a,b in h))
    txt(u,877,tag+'    /    '+stem+'    /    '+outer,23,'#edeee9','bold','middle')
for k,label in enumerate(['Outer sleeve','Moving reach','Inner tongue']):
    line(73+k*244,943,33,0,colors[k],8);txt(123+k*244,949,label)
txt(1510,949,'Pine body dimensions only • excludes inlays and ferrules.',18,'#b4c7cc','normal','end')
svg.append('</svg>')
Path('previews/Sections.svg').write_text(''.join(svg))
Path('qa/sections.json').write_text(json.dumps(out,indent=2))

