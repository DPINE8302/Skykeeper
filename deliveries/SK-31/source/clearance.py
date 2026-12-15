"""Project the measured folded assembly onto Y / -Z for a reproducible comparison. No generated geometry."""
import struct,json,sys,hashlib,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def coords(n):
    a=doc['accessors'][n];v=doc['bufferViews'][a['bufferView']]
    idx=v.get('byteOffset',0)+a.get('byteOffset',0)
    fmt=struct.Struct('<'+{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]*{'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']])
    return [fmt.unpack_from(raw,idx+i*v.get('byteStride',fmt.size)) for i in range(a['count'])]

qa=json.loads(Path('qa/fit.json').read_bytes());fixture=qa['pack_study']['LOD0']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1630" height="1150" viewBox="0 0 1630 1150">','<rect width="1630" height="1150" fill="#112636"/>']
def txt(x,y,v,size=20,c='#edf4ef',bold='normal',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{anchor}" font-family="DejaVu Sans" font-size="{size}" font-weight="{bold}">{v}</text>')

def line(x,y,w,h,color,width=1):
    svg.append(f'<path d="M{x} {y}l{w} {h}" stroke="{color}" stroke-width="{width}"/>')
def read(path):
    global doc,raw
    b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+n]);raw=b[28+n:]
    assert hashlib.sha256(b).hexdigest()==qa['dependencies'][path.name]
    return doc
def source(ispack,tag):
    j=read((Path(sys.argv[1])/'GLD-10_Motion.glb') if ispack else Path('exports')/(tag+'_LOD0.glb'))
    out=[]
    for mesh in j['meshes']:
        if ispack:
            node=next(n for n in j['nodes'] if n['name']==mesh['name'])
            parent=next(n for n in j['nodes'] if j['nodes'].index(node) in n.get('children',[]))
            assert not any(k in node or k in parent for k in ['rotation','scale'])
            _,oy,oz=parent.get('translation',[0,0,0])
            y=lambda q:q[1]+oy
            depth=lambda q:-q[2]-oz
        else:
            oz=next(a for a,s in zip([0,*qa[tag]['Motion']['states'][-1]['translations']],['Foot','Reach','Tongue']) if s+'Body' in mesh['name'])
            y=lambda q:q[2]+oz-.396
            depth=lambda q:q[1]
        paths=[]
        for p in mesh['primitives']:
            xyz=coords(p['attributes']['POSITION']);ix=coords(p['indices'])
            for j0 in range(0,len(ix),3):
                tri=[xyz[i[0]] for i in ix[j0:j0+3]]
                paths.append("M"+" L".join("%.3f %.3f"%(1000*depth(q),-1000*y(q)) for q in tri)+" Z")
        out.append(" ".join(paths))
    return out
pack=source(True,'GLD-10');keel=source(False,'GLD-01');rib=source(False,'GLD-02')
txt(64,60,'SKYKEEPER    /    S5    /    PACK REGISTRATION    /    31',20,'#83cebd','bold')
txt(64,117,'The case does not clear the original pin depth',41,'#f7d991','bold')
txt(64,157,'Folded GLD-10 and three nested rails • projected LOD0 triangles, shoulder on the left • travel position • 100 mm grid',20)
for i,(label,field,color) in enumerate([('A    /    Intersects the case','direct_pin_depth_m','#fb887d'),('B    /    External clearance only','candidate_external_depth_m','#8de5be')]):
    u=170+765*i;v=628;scale=.805;depth=fixture[field]*1000;D=max(300,depth+50)
    txt(u-74,214,label,27,color,'bold')
    for k in range(-4,5):line(u,v+k*100*scale,500*scale,0,'#345366')
    for k in range(6):line(u+k*100*scale,v-440*scale,0,880*scale,'#345366')
    def draw(contours,delta,tint,opacity):
        svg.append(f'<g transform="translate({u+delta*scale},{v}) scale({scale})" opacity="{opacity}">')
        for shape in contours:
            # Independent triangular subpaths; avoid cancelling the far side of the closed mesh.
            for tri in shape.split(' Z'):
                if tri.strip():svg.append(f'<path d="{tri} Z" fill="{tint}" stroke="{tint}" stroke-width="1.45" stroke-linejoin="round"/>')
        svg.append('</g>')
    draw(pack,0,'#a4b7ce',.69)
    draw(keel,depth,'#f9db9f',.7)
    draw(rib,depth,color,.83)
    line(u+depth*scale,v-404*scale,0,801*scale,'#152735',2)
    line(u,v+378,D*scale,0,color,2)
    for x in [0,D*scale]:line(u+x,v+371,0,14,color,2)
    txt(u+D*scale+15,v+385,'%d mm'%D,20,color,'bold')
    txt(u-74,1052,'Axes at %.0f mm behind the harness' % depth,20,'#edf4ef')
    txt(u-74,1084,'Do not bind here.' if i==0 else 'No bracket. Reserves 112 mm more depth.',20,color)
txt(1531,1129,'Projection shows silhouettes, not a section or contact area. Triangle tests: qa/fit.json.',17,'#b5cbd3','normal','end')
svg.append('</svg>')
Path('previews/Clearance.svg').write_text(''.join(svg))

