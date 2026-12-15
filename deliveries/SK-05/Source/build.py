"""SK-05 | Rowan & quince • Original parametric authoring and mesh export.
Python 3.12 / numpy. Work in metres Z-up. Bake (X,Z,-Y) to glTF.
UV 0 = pigment, UV 1 = (wind response, phase). All render vertices at rest.
"""
import json,struct,random,sys,os
from pathlib import Path
from math import *
import numpy as np
V=lambda *a:np.array(a,float)
O=V(0,0,0); Z=V(0,0,1); X=V(1,0,0); Y=V(0,1,0)
def unit(v):return v/max(1e-10,np.linalg.norm(v))
def UP(a):return V(cos(a),sin(a),0)
def axis(a):return a[:,[0,2,1]]*[1.,1.,-1.]
def mix(a,b,t):return a*(1-t)+b*t
palette={
'pinna':('MAT-17',.81,1),
'bark':('MAT-20',.82,0),'wax':('MAT-37',.55,0),
'canopy':('MAT-17',.81,1),'spray':('MAT-17',.81,1),'frond':('MAT-17',.81,1),
'violet':('MAT-18',.78,1),'lance':('MAT-17',.81,1),'meadow':('MAT-18',.78,1),
'stem':('MAT-17',.81,0),'silk':('MAT-18',.78,1),'far':('MAT-37',.81,1)}
class Build:
    def __init__(self,asset,lod):
        self.asset=asset;self.lod=lod;self.meshes={};self.err=[]
    def block(self,key,pts,uvs,faces,cols=(1,1,1),weights=0.,phase=.5,normal=None):
        v=np.array(pts);uv=np.array(uvs);f=np.array(faces)
        cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if np.min(np.linalg.norm(cross,axis=1))<1e-10:raise ValueError('Degenerate '+key)
        if normal is None:
            normal=np.zeros_like(v,dtype=float)
            for j in range(3):np.add.at(normal,f[:,j],cross)
        n=np.array(normal); n/=np.linalg.norm(n,axis=1)[:,None]
        rgba=np.ones((len(v),4));rgba[:,:3]*=cols
        wind=np.zeros((len(v),2));wind[:,0]=weights;wind[:,1]=phase
        self.meshes.setdefault(key,[]).append((v,uv,f,n,np.clip(rgba,0,1),wind))
    def bounds(self):
        pts=np.vstack([b[0] for m in self.meshes.values() for b in m])
        return pts.min(0),pts.max(0)
    def normalise(self,w,h):
        lo,hi=self.bounds();rat=np.array([w,w,h])/(hi-lo)
        for m in self.meshes.values():
            for v,uv,f,n,c,wind in m:
                v*=rat;n/=rat;n/=np.linalg.norm(n,axis=1)[:,None];v[:,2]-=lo[2]*rat[2]
        return rat
    def export(self,extras):
        name=f'{self.asset}_LOD{self.lod}'
        gl={'asset':{'version':'2.0','generator':'Fern • SK-05 / original procedural orchard'},'scene':0,'scenes':[{'nodes':[0]}],
        'nodes':[{'name':name,'mesh':0,'extras':extras}],'meshes':[{'name':name,'primitives':[]}],
        'materials':[],'images':[],'textures':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],
        'buffers':[{}],'bufferViews':[],'accessors':[]}
        blob=bytearray()
        def view(data,target=0):
            blob.extend(bytes(-len(blob)%4))
            rec=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
            if target:rec.update(target=target)
            gl['bufferViews'].append(rec);blob.extend(data);return len(gl['bufferViews'])-1
        def accessor(a,indices=False,position=False):
            assert np.isfinite(a).all()
            aa=a.astype('<u2' if indices else '<f4')
            rec=dict(bufferView=view(aa.tobytes(),34963 if indices else 34962),componentType=5123 if indices else 5126,count=len(a),type='SCALAR' if indices else 'VEC'+str(a.shape[1]))
            if position:rec.update(min=aa.min(0).tolist(),max=aa.max(0).tolist())
            gl['accessors'].append(rec);return len(gl['accessors'])-1
        stats={}
        for i,(key,pieces) in enumerate(self.meshes.items()):
            id,rough,alpha=palette[key]
            img=id+'_'+key+'.png'; tex=Path('Maps',img).read_bytes()
            gl['images'].append(dict(name=img[:-4],bufferView=view(tex),mimeType='image/png'))
            gl['textures'].append(dict(source=i,sampler=0))
            mat=dict(name=id+'_'+key,pbrMetallicRoughness=dict(baseColorTexture={'index':i},metallicFactor=0,roughnessFactor=rough),doubleSided=bool(alpha or (key=="stem" and self.lod==2)))
            if alpha:mat.update(alphaMode='MASK',alphaCutoff=.43)
            gl['materials'].append(mat)
            sums=np.cumsum([0]+[len(p[0]) for p in pieces])
            v,uv,n,c,w=[np.vstack([p[k] for p in pieces]) for k in (0,1,3,4,5)]
            f=np.vstack([p[2]+sums[j] for j,p in enumerate(pieces)])
            assert len(v)<65536
            # Tangents per UV island before exporting; all primitives explicitly indexed.
            va=v[f[:,1]]-v[f[:,0]];vb=v[f[:,2]]-v[f[:,0]]
            ua=uv[f[:,1]]-uv[f[:,0]];ub=uv[f[:,2]]-uv[f[:,0]]
            det=ua[:,0]*ub[:,1]-ua[:,1]*ub[:,0]
            assert np.min(np.abs(det))>1e-10, key
            t=(va*ub[:,1,None]-vb*ua[:,1,None])/det[:,None]
            b=(vb*ua[:,0,None]-va*ub[:,0,None])/det[:,None]
            ta=np.zeros_like(v);ba=np.zeros_like(v)
            for j in range(3):np.add.at(ta,f[:,j],t);np.add.at(ba,f[:,j],b)
            ta-=n*(ta*n).sum(1)[:,None]
            ta/=np.linalg.norm(ta,axis=1)[:,None]
            sign=np.where((np.cross(n,ta)*ba).sum(1)<0,-1,1)
            attrs={'POSITION':accessor(axis(v),position=True),'NORMAL':accessor(axis(n)),'TANGENT':accessor(np.column_stack([axis(ta),sign])),'TEXCOORD_0':accessor(uv),'TEXCOORD_1':accessor(w),'COLOR_0':accessor(c)}
            gl['meshes'][0]['primitives'].append(dict(attributes=attrs,indices=accessor(f.flatten(),True),material=i,mode=4))
            stats[key]=len(f)
        blob.extend(bytes(-len(blob)%4));gl['buffers'][0]['byteLength']=len(blob)
        js=json.dumps(gl,ensure_ascii=False,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
        data=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
        path=Path('Models');path.mkdir(exist_ok=True)
        (path/(name+'.glb')).write_bytes(data)
        lo,hi=self.bounds()
        print(name,stats,sum(stats.values()),'tris',np.round(lo,3),np.round(hi,3))
        assert sum(stats.values())<=[5000,1000,160][self.lod]
def tube(g,key,points,radii,sides,color=(1,1,1),ripple=0,wr=0,phase=.5):
    points=list(map(lambda p:np.array(p,dtype=float),points))
    pts=[];uvs=[];faces=[];norm=[];colors=[];wt=[]
    v=0;uaxis=None
    for j,(p,r) in enumerate(zip(points,radii)):
        d=unit(points[min(len(points)-1,j+1)]-points[max(0,j-1)])
        if uaxis is None:uaxis=X if abs(d[0])<.8 else Y
        uaxis=unit(uaxis-d*np.dot(uaxis,d));vaxis=np.cross(d,uaxis)
        if j:v+=np.linalg.norm(p-points[j-1])
        for k in range(sides+1):
            a=tau*k/sides+phase*3+.22*j*ripple*4
            radial=uaxis*cos(a)+vaxis*sin(a)
            rr=r*(1+ripple*(sin(3*a+.54*j)+.75*sin(5*a-.38*j)))
            pts.append(p+rr*radial)
            dz=radii[max(0,j-1)]-radii[min(len(points)-1,j+1)]
            norm.append(unit(radial+d*dz/max(.0001,np.linalg.norm(points[min(len(points)-1,j+1)]-points[max(0,j-1)]))))
            uvs.append((phase+k/sides*(max(radii)*pi if key=='bark' else 1),1-v*(.5 if key=='bark' else 2)))
            colors.append(np.array(color)*(.7+.28*min(1,v/.68) if key=='bark' else 1))
            wt.append(wr*j/(len(points)-1))
            if k<sides and j<len(points)-1:
                a1=j*(sides+1)+k;b1=a1+sides+1
                faces.extend([(a1,a1+1,b1+1),(a1,b1+1,b1)])
    g.block(key,pts,uvs,faces,colors,wt,phase,norm)
    # End faces as their own UV islands, unless at a tiny tapered, fully buried tip.
    for j in (0,len(points)-1):
        if (radii[j]<.032 and not (key=='stem' and j and radii[j]>.008)) or (j==0 and points[0][2]>.15):continue
        start=j*(sides+1); poly=pts[start:start+sides]
        if not j:poly=poly[::-1]
        g.block(key,poly,[(.4+.06*cos(tau*k/sides),.4+.06*sin(tau*k/sides)) for k in range(sides)],[(0,k,k+1) for k in range(1,sides-1)],color,wr if j else 0,phase)
def fan(g,key,center,h,v,tint,wind,phase,bend=0.0,up=None):
    h=np.array(h)*.5;v=np.array(v)*.5
    n=unit(np.cross(h,v))
    q=[center-h-v,center+h-v,center+h+v,center-h+v]
    fs=[(0,1,2),(0,2,3)];uv=[(0,1),(1,1),(1,0),(0,0)]
    wt=[wind*.16,wind*.16,wind,wind]
    if bend:
        q.append(center+n*bend);uv.append((.5,.5));fs=[(j,(j+1)%4,4) for j in range(4)]
        wt.append(wind*.32)
    normals=None if up is None else [unit(up+(p-center)*.44) for p in q]
    if up is not None:
        if np.dot(n,up)<0:
            fs=[(a,c,b) for a,b,c in fs];n=-n
        normals=[unit(n*.6+v*.4) for v in normals]
    g.block(key,q,uv,fs,tint,wt,phase,normals)
def fruit(g,p,r,c,n=8):
    # Hand-cut lobes, recessed stalk dimple and calyx.
    pts=[];uv=[];fs=[];norm=[]
    prof=[(.16,-.79),(.62,-.74),(.92,-.18),(1,.45),(.68,.87),(.18,.72)]
    for j,(rad,z) in enumerate(prof):
        for k in range(n+1):
            a=tau*k/n+c
            vec=UP(a); ring=rad*(1+.038*cos(a*5))
            pts.append(p+r*(vec*ring+Z*z))
            norm.append(unit(vec*([.12,.6,.93,1,.6,.08][j])+Z*[-1,-.8,-.32,.23,.82,1][j]))
            uv.append((k/n,1-j/5))
            if j<5 and k<n:
                a1=j*(n+1)+k;b1=a1+n+1
                fs.extend([(a1,a1+1,b1+1),(a1,b1+1,b1)])
    g.block('wax',pts,uv,fs,(1,.75+.23*c,.68+.26*c),.075,c,norm)
    for j in [0,5]:
        row=pts[j*(n+1):j*(n+1)+n]
        g.block('wax',row if j else row[::-1],[(.5+.04*cos(tau*k/n),.93+.04*sin(tau*k/n)) for k in range(n)],[(0,k,k+1) for k in range(1,n-1)],(.43,.4,.2),.075,c)
    tube(g,'bark',[p+Z*r*.59,p+Z*r*1.87+X*.024],[.007,.004],3,phase=c)

def tree(level):
    g=Build('TRE-02',level)
    rng=random.Random(1729)
    # Centre wind-swept split, high pinwheel and a low, inward-curving spur.
    trunk=[(0,0,.0),(-.04,-.02,.16),(-.13,.03,.46),(-.12,.055,.74),(.04,.045,1.08),(.077,.0,1.34),(-.03,-.017,1.64),(-.12,.02,1.92),(-.04,.12,2.26),(.10,.09,2.59),(.02,.14,2.97),(.22,.13,3.42)]
    rs=[.34,.261,.216,.193,.174,.166,.142,.123,.095,.079,.058,.012]
    def limb(path,rads,sides,step,phase,wr=.026):
        idx=list(range(0,len(path)-1,step))+[len(path)-1]
        tube(g,'bark',[path[i] for i in idx],[rads[i] for i in idx],sides,ripple=.135 if not level else .09,phase=phase,wr=wr)
    limb(trunk,rs,[11,7,4][level],[1,2,3][level],.4)
    if level<2:
        for i in range(6 if level==0 else 4):
            a=i*2.399+.26; d=UP(a);t=UP(a+pi/2);s=rng.uniform(.79,1.16)
            limb([(-.08,0,.48),d*.16+Z*.23-t*.04,d*.295+Z*.105,d*.44*s+t*.047+Z*.044,d*.65*s+t*.015+Z*.012],[.106,.124,.092,.047,.009],[5,3][level],level+1,.17*i,0)
    # 5 main scaffolds, deliberately different angles and branch heights.
    limbs=[
    [(-.06,.05,1.11),(-.27,.05,1.38),(-.56,-.02,1.61),(-.87,-.11,1.72),(-1.1,-.22,1.88),(-1.27,-.21,2.10),(-1.52,-.32,2.39)],
    [(.04,.02,1.4),(.32,-.08,1.76),(.60,-.15,1.98),(.94,-.15,2.08),(1.18,-.26,2.21),(1.29,-.48,2.50),(1.49,-.55,2.77)],
    [(-.04,.04,1.67),(-.02,.27,1.85),(.23,.55,2.02),(.42,.93,2.1),(.52,1.26,2.22),(.46,1.4,2.5),(.39,1.52,2.7)],
    [(-.10,.03,1.89),(-.29,-.18,2.16),(-.27,-.49,2.34),(-.21,-.74,2.64),(-.13,-.96,2.84),(.03,-1.08,2.9),(.25,-1.12,3.17)],
    [(-.05,.09,2.15),(-.29,.19,2.4),(-.49,.35,2.54),(-.71,.53,2.59),(-.78,.71,2.79),(-.91,.85,2.96),(-1.14,1.04,3.1)]]
    for i,p in enumerate(limbs):
        if level==2 and i>=3:continue
        limb(p,[.137,.122,.095,.068,.046,.036,.009],[6,4,3][level],[1,2,3][level],.12+i*.19,.04)
    # Canopy lobes: scaffold, node, xyz, radius. Reuse true crown centres across LODs.
    groups=[(0,5,-1.35,-.34,2.50,.58),(0,3,-1.17,.52,2.34,.63),(0,4,-.89,-.98,2.47,.61),
    (1,4,1.36,-.55,2.76,.60),(1,3,1.22,.43,2.45,.62),(1,4,.92,-1.07,2.72,.55),
    (2,4,.49,1.38,2.63,.58),(2,4,-.36,1.31,2.54,.63),(2,3,1.01,.99,2.89,.54),
    (3,5,.01,-1.28,3.19,.62),(3,3,-.63,-.55,3.02,.66),(3,4,.57,-.45,3.22,.64),
    (4,4,-.84,.89,3.11,.64),(4,3,-.83,.08,3.18,.59),(2,2,.46,.63,3.29,.68),(-1,10,-.11,.10,3.55,.52)]
    for i,(k,j,x,y,z,r) in enumerate(groups):
        if level==2:break
        p=V(*(trunk[j] if k<0 else limbs[k][j])); e=V(x,y,z)
        v=e-p;side=unit(np.cross(v,Z))*.12
        limb([p,p+v*.35+side-Z*.073,p+v*.68+side*.55,e],[.055,.043,.026,.008],[5,3][level],level+1,i*.058,.085)
        if not level:limb([p+v*.57+side*.75-Z*.046,e+side*1.89-Z*.17,e+side*2.43-Z*.02],[.022,.013,.005],3,1,i*.059,.1)
    # Dense, tilted shell of bent pigment cards facing predominantly outwards.
    # Deterministic offsets maintain the same canopy lobes at every distance.
    for i,(k,j,x,y,z,r) in enumerate(groups):
        C=V(x,y,z); rng=random.Random(401+i)
        phase=rng.random()
        for index in range([17,14,2][level]):
            if level<2:
                a=index*2.39996+.725*i
                zz=[.98,.64,.23,-.44,.55,.04,-.39,.38,.82,-.54,.05,.52,-.16,.05,.66,-.22,.19][index]
                N=UP(a)*sqrt(1-zz**2)+Z*zz
                tangent=UP(a+pi/2)
                U=unit(np.cross(N,tangent))
                zscale=.76
                center=C+N*V(1.,1.,zscale)*r*(.50 if index<13 else .2)
                angle=rng.uniform(-1.08,1.08); H=tangent*cos(angle)+U*sin(angle);Vt=U*cos(angle)-tangent*sin(angle)
                side=r*(1.05+rng.random()*.21)
                light=min(1.,max(.36,.67+.33*zz+(z-2.40)*.19+rng.uniform(-.105,.085)))
                col=(light,light*(.9+rng.random()*.1),min(1,light*1.15))
                fan(g,'canopy',center,H*side,Vt*side*.92,col,.31,phase,.066 if not level else 0,up=unit(N*.75+Z*.35))
            else:
                a=index*pi/2+i*.78
                fan(g,'canopy',C,UP(a)*r*2.17,Z*r*1.67,(.86,.82,.95),.31,phase)
        if level==0:
            for j in range(5):
                a=j*2.4+i*.61;d=UP(a); h=UP(a+pi/2)
                center=C+d*r*.64+Z*r*rng.uniform(-.28,.34)
                B=unit(d*.50+Z*rng.uniform(-.64,.4))
                fan(g,'spray',center,unit(h+Z*rng.uniform(-.55,.55))*.42,B*.46,(.96,.94,1),.44,phase,bend=-.04,up=unit(d+Z*.65))
    fruitloc=[(0,-1.3,2.65,.12),(-1.51,-.59,2.12,.108),(-1.32,-.75,2.04,.093),(-.91,-1.32,2.08,.109),
    (-.633,-1.23,2.02,.10),(-.52,-1.47,2.81,.093),(1.15,-1.14,2.26,.11),(1.51,-.82,2.32,.099),
    (1.69,-.55,2.39,.104),(1.57,.55,2.06,.102),(1.38,.69,1.99,.097),(.80,1.45,2.19,.111),
    (.51,1.62,2.23,.099),(-.45,1.58,2.11,.107),(-1.09,1.02,2.61,.101),(-1.42,.71,1.95,.115),(-.65,-.37,2.61,.093)]
    for i,(x,y,z,r) in enumerate(fruitloc):
        if level==2 and i in [2,5,8,10]:continue
        if level==0:
            P=V(x,y,z)
            fruit(g,P,r,(i*.386+.3)%1,7)
            # A tapered spur runs from the nearest scaffold to each fruit pedicel.
            base=V(*min(groups,key=lambda a:np.linalg.norm(P-V(*a[2:5])))[2:5])
            top=P+Z*r*1.87+X*.024
            mid=mix(base,top,.56)+Z*.055
            if i in (0,5):base=V(.03,-1.08,2.9);mid=V(.044,-1.14,3.005)
            if i==5:mid=V(-.46,-1.12,3.08)
            tube(g,'bark',[base,mid,top],[.021,.015,.005],4,phase=.04*i,wr=.075)
            radial=unit(V(x,y,0))
            tangent=unit(np.cross(Z,radial))
            h=unit(tangent+Z*.33)
            fan(g,'spray',top+radial*.086+Z*.042,h*.27,unit(radial+Z*.34)*.251,(1,.97,.78),.36,i*.051,bend=.042,up=unit(Z+radial*.38))
        else:
            # Sun-coloured impostor facing out from crown.
            d=unit(V(x,y,0)); h=unit(np.cross(Z,d))
            fan(g,'far',V(x,y,z)+Z*1.17*r,h*2.2*r,Z*4.68*r,(.93,.86,.84),.075,(i*.386+.3)%1)
    lo,hi=g.bounds()
    # Keep the orchard pivot and authoritative fruit target exactly fixed;
    # shrink the outer fringe without shearing the ladder interface.
    for m in g.meshes.values():
        for v,uv,f,n,c,wind in m:
            v[:,2]=np.maximum(v[:,2],0)
            for axis_,mn,mx in [(0,-2,2),(1,-2,2),(2,0,4)]:
                for sign,edge,old in [(1,mx,hi[axis_]),(-1,-mn,-lo[axis_])]:
                    start=3.10 if axis_==2 else 1.53
                    if old<=start:continue
                    mask=v[:,axis_]*sign>start
                    v[mask,axis_]=sign*(start+(sign*v[mask,axis_]-start)*(edge-start)/(old-start))
                    n[mask,axis_]*=(old-start)/(edge-start)
            n/=np.linalg.norm(n,axis=1)[:,None]
    g.export(dict(catalogueSite='C5',consumer='L1',wind='TEXCOORD_1.x, phase .y',pickCentreXYZ=[0,2.65,1.30],capsuleVertical=[0,.72,0,.26,1.44],visualLOD=level))
if __name__=='__main__':
    for level in range(3):tree(level)

def stem_curve(az,reach,mid,top,bow,t):
    d=UP(az);u=UP(az+pi/2)
    return d*reach*(.077+.923*t**1.41)+Z*(top*t+4*(mid-.5*top)*t*(1-t))+u*bow*sin(t*pi*.83)
def fern(level):
    g=Build('FLR2-01',level)
    # Outer descending fronds, an intermediate ruff and emerging central spears.
    for k in range((20,20,16)[level]):
        rng=random.Random(1550+k);var=rng.uniform
        j=(k*7)%20
        az=j*2.39996+var(-.14,.14)
        if j<8:reach=var(.38,.46);mid=var(.222,.31);top=var(.095,.22)
        elif j<15:reach=var(.301,.384);mid=var(.267,.36);top=var(.287,.477)
        else:reach=var(.13,.279);mid=var(.27,.371);top=var(.487,.615)
        bend=var(-.07,.07);phase=var(0,1);tilt=var(-.32,.32);size=var(.94,1.065)
        def P(t):return stem_curve(az,reach,mid,top,bend,t)
        def frame(t):
            T=unit(P(t+.001)-P(max(0,t-.001)))
            H=UP(az+pi/2)
            H=unit(H-T*np.dot(H,T))
            N=unit(np.cross(T,H))
            tilt_=tilt*sin(pi*t)+.19*cos(t*2*pi+phase*tau)
            return T,unit(H*cos(tilt_)+N*sin(tilt_)),unit(N*cos(tilt_)-H*sin(tilt_))
        colour=np.array((.63+.017*j,.69+.013*j,.72+.013*j))
        if level==0:
            tube(g,'stem',[P(t) for t in np.linspace(0,.985,12)],np.linspace(.006,.0012,12),4,(1,1,1),wr=.65,phase=phase)
            for i in range(13):
                v=i/13
                for sign in (-1,1):
                    t=.14+.774*v+(.014 if sign==1 else 0)
                    T,H,N=frame(t)
                    w=.094*(.56+.42*sin(pi*v)**.58)*(1-.41*v)*size
                    O=P(t)
                    length=H*w*sign+T*(.045-.01*v)+N*(.013-.021*v)
                    broad=unit(np.cross(length,N))
                    half=(.017-.006*v)*size
                    Q=[O-broad*half,O+broad*half,O+length*.48+broad*half+N*.012,O+length+broad*half,O+length-broad*half,O+length*.48-broad*half+N*.012]
                    F=[(0,1,2),(0,2,5),(5,2,3),(5,3,4)]
                    uv=[(0,1),(1,1),(1,.5),(1,0),(0,0),(0,.5)]
                    g.block('pinna',Q,uv,F,colour*(.78+.27*t),[.65*t,.65*t,.67*t,.71*t,.71*t,.67*t],phase)
            T,H,N=frame(.97)
            fan(g,'pinna',P(.957),-H*.036,T*.074,colour,.7,phase,.005)
        else:
            sections=11 if level==1 else 5
            Q=[];UV=[];WT=[];C=[];F=[]
            cols=3 if level==1 else 2
            for i,t in enumerate(np.linspace(0,1,sections+1)):
                T,H,N=frame(t)
                for j1,x in enumerate(np.linspace(-1,1,cols)):
                    Q.append(P(t)+H*x*.094*size+N*(abs(x)*.017*sin(t*pi) if level==1 else 0))
                    UV.append(((1+x)*.5,1-t));WT.append(t*.67);C.append(colour)
                    if i<sections and j1<cols-1:
                        a=i*cols+j1;b=a+cols;F.extend([(a,b,b+1),(a,b+1,a+1)])
            g.block('frond',Q,UV,F,C,WT,phase)
    # Fiddleheads: tender tips unrolling in opposing directions.
    if level==0:
        for i in range(3):
            p=UP(i*2.1+.70);q=UP(i*2.1+.70+pi/2)
            top=.50+i*.046
            path=[p*(.017+.11*t)+Z*t*top+q*sin(t*pi)*.04 for t in np.linspace(0,1,9)]
            for j in range(1,19):
                a=j*pi*1.72/18;r=.046*(1-j/23)
                path.append(p*(.127-.046+r*cos(a))+Z*(top+r*sin(a)))
            tube(g,'stem',path,np.linspace(.005,.009,len(path)),5,(1,1,.53),wr=.51,phase=i*.25)
            for j in range(5,16):
                apex=path[j];advance=unit(path[j+1]-apex)
                for sign in [-1,1]:
                    sprout=unit(advance*.84+q*sign*.6+Z*.2)
                    span=unit(np.cross(advance,sprout))
                    fan(g,'pinna',apex+sprout*.013,span*.013,sprout*.035,(1,.91,.68),.51*j/26,i*.25)
    g.normalise(.95,.64)
    g.export(dict(catalogueSite='C1',consumer='L1',wind='TEXCOORD_1.x, phase .y',collision='none',visualLOD=level))
if __name__=='__main__':
    for level in range(3):fern(level)
def tile(coords,off):
    return [((u+off%2)*.5,(v+off//2)*.5) for u,v in coords]
def meadow(level):
    g=Build('FLR2-02',level); rng=random.Random(733);var=rng.uniform
    flowerheads=[]
    for k in range(24):
        # Sculpt the perimeter, reserving gaps in the warm-white edge flowers.
        a=2.39996*k+.09
        radius=((k+.30)/24)**.5*.423
        P=UP(a)*radius
        h=(.475-.165*(k/24)+var(-.108,.086))
        idx=0 if k<10 or k in (13,15,17,21) else 1 if k%3==0 else 2
        r=(.070 if idx==0 else .055)*var(.85,1.16)
        side=UP(a+pi/2)
        skew=var(-.025,.025);bend=var(-.038,.032)
        shift=V(0,0,0)
        orig=P+UP(a)*(bend*sin(4.3))+Z*h
        for n in range(28):
            for other,pr in flowerheads:
                delta=orig+shift-other
                wanted=1.055*(r+pr)
                if np.linalg.norm(delta)<wanted:
                    shift+=unit(delta)*(wanted-np.linalg.norm(delta))*.99
        def stem(t):
            return P*(.83+t*.17)+side*(skew*sin(pi*t))+UP(a)*(bend*sin(t*4.3))+Z*h*t+shift*t*t
        center=stem(1.)
        az=a+var(-.81,.85)
        normal=unit(UP(az)*var(.52,1.19)+Z*.79-Y*.18)
        e1=UP(az+pi/2)
        e1=unit(e1-normal*np.dot(e1,normal));e2=unit(np.cross(normal,e1))
        phase=var(0,1);phases=var(0,tau)
        if level<2:
            segs=5 if level==0 else 2
            tube(g,'stem',[stem(t) for t in np.linspace(0,1,segs+1)],np.linspace(.0045,.0023,segs+1),5 if level==0 else 3,(.84,.94,.79),wr=.83,phase=phase)
        else:
            # Two-sided narrow ribbon using the leaf material, no collision.
            u=np.array([.005,0,0]);v=stem(0)
            g.block('stem',[v-u,v+u,center+u,center-u],[(0,1),(1,1),(1,0),(0,0)],[(0,1,2),(0,2,3)],(.87,1,.75),[0,0,.83,.83],phase)
        if level==0:
            petals=(5,8,10)[idx]
            for j in range(petals):
                angle=j*tau/petals+phases
                d=e1*cos(angle)+e2*sin(angle);u=-e1*sin(angle)+e2*cos(angle)
                p=center+d*.002
                w=(.755 if idx==0 else .46 if idx==1 else .406)*r
                cr=(.29 if idx==0 else .22)*r*(1+.31*sin(6*j+phase*23))
                pts=[];uv=[];fs=[]
                for row in range(4):
                    t=row/3
                    for col in range(3):
                        s=col-1
                        pts.append(p+d*(r*t)+u*(s*w*(.44+.6*t))+normal*(cr*(t**1.5)+.104*r*abs(s)*(.15+t)))
                        uv.append((.018+.482*col,.98-.96*t))
                        if row<3 and col<2:
                            e=row*3+col;fs.extend([(e,e+3,e+4),(e,e+4,e+1)])
                g.block('silk',pts,tile(uv,idx),fs,(.86 if idx==0 else 1,.66+.14*sin(k)**2 if idx==0 else .96,1),.83,phase)
            ps=[center+normal*r*.26];uv=[(.5,.5)]
            for j in range(9):
                a1=tau*j/9;ps.append(center+normal*r*.052+(cos(a1)*e1+sin(a1)*e2)*r*.226)
                uv.append((.5+.454*cos(a1),.5+.454*sin(a1)))
            g.block('silk',ps,tile(uv,3),[(0,j+1,1+(j+1)%9) for j in range(9)],(1,.96,.99),.83,phase)
        else:
            pts=[center+e1*x*r*1.07+e2*y*r*1.07+normal*r*.19 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            g.block('violet',pts,tile([(.02,.98),(.98,.98),(.98,.02),(.02,.02)],idx),[(0,1,2),(0,2,3)],(.66,.49,.82) if idx==0 else (.95,.9,.82),.83,phase)
        count=(5,2,0)[level]
        for j in range(count):
            t=.17+.128*j
            p=stem(t);d=UP(a+j*2.399)
            H=UP(a+j*2.399+pi/2)
            size=(.162-j*.013)
            Vt=unit(d+Z*.56)*size
            fan(g,'pinna',p+Vt*.43,-H*size*.39,Vt,(.43,.64,.83),t*.86,phase,bend=.013)
        flowerheads.append((center,r))
    # Rosette silhouettes at ground level. These are rooted inside the patch.
    for k in range((49,36,26)[level]):
        rng=random.Random(410+k);ang=k*2.39996+.259;u=UP(ang);t=UP(ang+pi/2)
        R=rng.uniform(.05,.33);width=rng.uniform(.163,.28);h=rng.uniform(.132,.294)
        O=u*R
        base=u*.024
        top=u*rng.uniform(.048,.162)+Z*h
        col=rng.uniform(.65,1.0)
        Q=[O+base-width*t*.5,O+base+width*t*.5,O+top+width*t*.5,O+top-width*t*.5]
        fs=[(0,1,2),(0,2,3)]
        uv=[(0,1),(1,1),(1,0),(0,0)];w=[0,0,.66,.66]
        if level!=2:
            Q.append(O+mix(base,top,.5)-u*.046);fs=[(i,(i+1)%4,4) for i in range(4)]
            uv.append((.5,.5));w.append(.29)
        g.block('lance',Q,uv,fs,(col,col,.82),w,rng.random())
    g.normalise(1.0,.60)
    g.export(dict(catalogueSite='C1',consumer='L1',wind='TEXCOORD_1.x, phase .y',collision='none',visualLOD=level))
if __name__=='__main__':
    for level in range(3):meadow(level)
