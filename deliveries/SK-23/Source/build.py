"""SK-23 | Standing timber • Original parametric authoring and mesh export.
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
palette={k:('MAT-17',.81,k in ['spray','spire']) for k in ('spray','leaf','spire')}
palette.update({k:('MAT-20',.82,0) for k in ('trunk','heart','worn','slot')})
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
    def fit(self,x,y,z):
        # Scale to the same catalogue envelope; root plane and wind anchors stay pinned.
        lo,hi=self.bounds();rat=np.array([x,y,z])/(hi-lo)
        shift=V(0,0,0);shift[2]=lo[2]
        for m in self.meshes.values():
            for v,uv,f,n,c,wind in m:
                v-=shift;v*=rat;n/=rat;n/=np.linalg.norm(n,axis=1)[:,None]
                wind[v[:,2]<z*.033,0]=0
        return rat
    def export(self,extras):
        name=f'{self.asset}_LOD{self.lod}'
        gl={'asset':{'version':'2.0','generator':'Fern • SK-23 / original C5 timber'},'scene':0,'scenes':[{'nodes':[0]}],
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
            mat=dict(name=id+'_'+key,pbrMetallicRoughness=dict(baseColorTexture={'index':i},metallicFactor=0,roughnessFactor=rough),doubleSided=bool(alpha))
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
def frame(points,j,last=None):
    d=unit(points[min(len(points)-1,j+1)]-points[max(0,j-1)])
    if last is None:last=X if abs(d[0])<.95 else Y
    a=unit(last-d*(last@d));b=np.cross(d,a)
    return a,b,d
def pipe(g,key,route,R,k,seed,tint=(1,1,1),style='bole',wave=.0,phase=.5,dead=False):
    # Parallel transported sections, with partly split flutes and actual capped ends.
    r=random.Random(seed)
    p=np.array(route);n=len(route);a=None
    vertices=[];color=[];wind=[];uv=[];faces=[]
    l=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    w=2*pi*np.mean(R);off=r.random()
    for j,c in enumerate(p):
        t=j/(n-1)
        a,b,d=frame(p,j,a)
        if style=='root':
            a=unit(np.cross(Z,p[-1]-p[0]));b=Z
            if b[2]<0:a,b=-a,-b
        if j==0 and style=='bole':a,b=X,Y
        for i in range(k+1):
            q=2*pi*(i%k)/k;phi=q+(.26 if style=='bough' else .12)*t+off
            rr=R[j]*(1+.084*sin(3*q+off)+.041*sin(5*q+3*t+phase))
            if style=='bole':rr*=1+(.115+.13*(1-t)**8)*sin(q*4+1.55*t)
            pt=c+(a*cos(phi)+b*sin(phi))*rr
            if style=='root':
                pt[2]=(pt[2]-.02)*.74
            if style=='bole' and not j:pt[2]=0
            if style=='bough':
                hue=np.array([.105,.35,.77])*(1-t)+t*t*np.array([1.47,1.24,.62])
                col=hue*np.array(tint)*(.92+.08*sin(q*3+phase))
                uv.append((i/k*(2 if g.lod==2 else 1),(1-l[j]/l[-1])*(3.9 if g.lod==2 else .94)+.03))
            else:
                col=np.array(tint)*(.87+.105*sin(q*4+1.55*t))*(.61+.48*min(1,pt[2]*1.25))
                uv.append((off+i/k*max(.13,w/2),off-l[j]/4))
            wind.append(wave*t**1.4);vertices.append(pt);color.append(col)
            z=j*(k+1)+i
            if i<k and j<n-1:
                faces.extend([(z,z+1,z+k+1),(z+1,z+k+2,z+k+1)])
    if style=='root':
        for j in range(n):
            row=np.array(vertices[j*(k+1):(j+1)*(k+1)])
            h=float(row[:,2].min())
            for i in range(k+1):vertices[j*(k+1)+i][2]-=h
    # Smooth UV seam normals only, without joining different growth parts.
    v=np.array(vertices);f=np.array(faces);ns=np.zeros_like(v)
    cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for j in range(3):np.add.at(ns,f[:,j],cross/np.linalg.norm(cross,axis=1)[:,None])
    for j in range(n):
        z=j*(k+1);ns[z]=ns[z+k]=ns[z]+ns[z+k]
    g.block(key,v,uv,faces,color,wind,phase,normal=ns)
    for j in (0,n-1):
        idx=j*(k+1);pts=vertices[idx:idx+k];c=np.mean(pts,axis=0)
        uv=[(.5+.48*cos(2*pi*i/k),.5+.48*sin(2*pi*i/k)) for i in range(k)]+[(.5,.5)]
        faces=[(k,i,(i+1)%k) if j else (k,(i+1)%k,i) for i in range(k)]
        g.block('heart' if dead and j else key,pts+[c],uv,faces,np.mean(color[idx:idx+k],axis=0),wind[idx],phase)
def roots(g,mat,rad,reach,count,seed):
    r=random.Random(seed)
    for i in range(count):
        a=2*pi*(i+r.uniform(-.29,.29))/count
        d=UP(a);side=UP(a+1.571)
        out=r.uniform(.72,1)*reach;curl=r.uniform(-.19,.21)
        pos=[d*(rad*.41)+Z*(rad*.63),d*(rad*.85)+Z*rad*.58,d*(out*.61)+side*curl*.3+Z*.091,d*out*.86+side*curl+Z*.04,d*out+side*curl*.78+Z*.005]
        rs=np.array([rad*.77,rad*.78,.086,.035,.009])
        take=([0,1,2,3,4],[0,2,4],[0,4])[g.lod]
        pipe(g,mat,[pos[k] for k in take],rs[take],(7,3,3)[g.lod],seed+i,style='root')
def spray(g,base,top,width,across,phase,tint,wind):
    pts=[];uv=[];c=[];w=[];f=[]
    for j,t in enumerate([0,.48,1]):
        mid=mix(base,top,t)+Z*.045*sin(pi*t)
        for i in range(2):
            pts.append(mid+across*(i-.5)*width)
            uv.append((i,1-t));c.append(tint*np.array([.53+.47*t,.72+.30*t,.88-.14*t]));w.append(wind*(.33+.67*t))
        if j<2:
            z=2*j;f.extend([(z,z+1,z+2),(z+1,z+3,z+2)])
    g.block('spray',pts,uv,f,c,w,phase)
def cypress(lod):
    g=Build('TRE-03',lod)
    path=[(0,0,0,.315),(.001,.01,.19,.265),(-.012,.012,.51,.185),(-.005,-.019,.89,.163),(.026,.014,1.32,.15),(.035,.035,2.26,.137),(-.045,.045,3.48,.127),(-.045,-.035,4.93,.105),(.025,-.024,6.81,.073),(.055,.03,8.50,.051),(.03,-.03,9.98,.012)]
    ids=([*range(len(path))],[0,1,3,5,7,9,10],[0,2,5,9])[lod]
    pipe(g,'trunk',[V(*path[i][:3]) for i in ids],[path[i][3] for i in ids],(12,7,4)[lod],340)
    roots(g,'trunk',.255,.885,(9,5,0)[lod],269)
    # Offset terraces are not horizontal hoops: each plume has its own heel and leader.
    tiers=[(.73,3.62,.64,7), (1.14,4.88,.715,8),(2.3,6.25,.715,8),(3.69,7.04,.665,7),(4.93,8.29,.569,7),(6.23,9.05,.45,6),(7.64,9.99,.319,5),(8.64,10.43,.215,4),(8.86,11,.037,1)]
    r=random.Random(672);boughs=[]
    for j,(a,b,reach,count) in enumerate(tiers):
        for i in range(count):
            q=2*pi*((i+r.uniform(-.17,.17))/count+j*.387);h=a+r.uniform(-.19,.65);top=min(b+r.uniform(-.55,.45),10.04) if count>1 else b
            d=UP(q);across=UP(q+pi*.5);sway=across*r.uniform(-.165,.165)
            side=reach*r.uniform(.71,1.135)
            heel=d*float(np.interp(j,[0,8],[.08,.025]))+Z*h
            head=d*(side+r.uniform(-.12,.072))+sway+Z*top
            m1=mix(heel,head,.34)+d*side*.53;m2=mix(heel,head,.69)+d*side*.375
            scale=r.uniform(.90,1.13)*(.315-.117*(j/8)**1.6)
            tint=V(r.uniform(.50,1.27),r.uniform(.66,1.06),r.uniform(.70,1.1));phase=r.random()
            boughs.append((j,i,q,heel,m1,m2,head,scale,tint,phase))
    for index,(j,i,q,heel,m1,m2,head,s,tint,phase) in enumerate(boughs):
        d=UP(q);across=UP(q+pi*.5)
        if lod==1 and i%2:continue
        if lod==2:continue
        height=head[2]-heel[2];shade=1 if j%2==0 else .94
        wave=.53+.32*phase
        if (not lod and j<3) or (lod==1 and j==0):
            pipe(g,'trunk',[heel-Z*.22-d*.06,mix(heel,m1,.53)-Z*.07,m1+Z*.17],[.077,.047,.023],5 if not lod else 3,index*81,style='twig')
        pts=[mix(heel,m1,.71 if j==0 else .49 if j==1 else .28),m1,m2,head];radii=[.26*s,1.07*s,.69*s,.032*s]
        if not lod and j<2:
            pts.insert(2,mix(m1,m2,.3)+d*.073);radii[1]=s*.74;radii.insert(2,s*1.08)
        if lod:
            pts=[mix(heel,m1,.54 if j==0 else .31),m1,head];radii=[.17*s,1.79*s,.059*s]
        pipe(g,'leaf',pts,radii,6 if not lod else 4,987+index,tint*shade,style='bough',wave=wave,phase=phase)
        if not lod or i==0:
            for k in range(3 if not lod else 1):
                sid=across*(1 if k==0 else -1 if k==1 else 0)
                start=mix(m1,m2,.11 if k<2 else .65)+(d*.36+sid*.31)*s
                tp=mix(m2,head,r.uniform(.46,.98) if k<2 else 1.04)+(d*1.04+sid*.78)*s
                spray(g,start,tp,s*1.53,UP(q+1.35+.37*(k-1)),phase,tint*(1.08 if k==2 else 1.),wave)
    if lod==2:
        shape=[(.0,.0,1.305,.21),(-.01,-.08,2.22,.86),(.041,.019,4.36,.89),(-.062,.006,7.45,.684),(.03,.05,9.45,.433),(0,.03,11,.044)]
        pipe(g,'leaf',[V(*row[:3]) for row in shape],[v[3] for v in shape],7,106,V(.97,.97,.96),style='bough',wave=.36,phase=.48)
        for j in range(11):
            q=j*2.399;d=UP(q);across=UP(q+.98)
            a=1.63+j*.58;length=3.65-.076*j
            start=d*(.47-j*.019)+Z*a
            tip=d*(.926-j**1.4*.021)+Z*(a+length)
            spray(g,start,tip,.54-.013*j,across,j/12,V(.93,.92,.78),.52)
    g.fit(2,2,11);finish(g)
def finish(g):
    cyp=g.asset=='TRE-03'
    cap=dict(radius=.24 if cyp else .36,height=4.35 if cyp else 4.85,axis='+Y',center=[0,2.175 if cyp else 2.425,0])
    g.export(dict(site='C5',assetId=g.asset,source='SK-23',collision='trunk capsule',capsule=cap,ground='root at origin; keep upright; only adapt the foot to terrain',wind='UV1.x weight, UV1.y phase',material='MAT-17' if cyp else 'MAT-20'))
if __name__=='__main__' and 'TRE-03' in sys.argv:
    for lod in (0,1,2):cypress(lod)

# Interrupted windward stem: furrowed bole, lightning hollow and a torn open rim.
SPINE=[
(0.,0.,0.,.501),(.004,.013,.18,.449),(-.026,.015,.425,.372),
(-.048,.038,.747,.314),(-.053,.042,.999,.303),(-.016,.056,1.22,.287),
(.022,.053,1.44,.285),(.063,.018,1.69,.279),(.062,.013,1.96,.26),
(.029,.013,2.22,.253),(-.046,.016,2.47,.242),(-.151,-.023,2.87,.235),
(-.226,-.037,3.26,.222),(-.179,-.065,3.77,.207),(-.085,-.024,4.12,.224),
(.143,.034,4.54,.194),(.165,.061,5.05,.171),(.107,.088,5.48,.151),
(.014,.167,5.94,.137),(-.021,.214,6.41,.128),(-.086,.202,6.7,.118)]
def snag_bole(g):
    ids=[list(range(21)),[0,2,4,6,9,12,14,15,17,18,20],[0,3,6,12,14,15,17,20]][g.lod]
    k=[20,9,5][g.lod]
    rows=[];cs=[];u=[];f=[]
    # Slight spiral, counter-curved at the split. Individual teeth keep a saw-cut out of silhouette.
    teeth=[.041,.202,.073,.387,.173,.234,.054,.09,.42,.197,.062,.355,.182,.07,.205,.092,.031,.344,.115,.285]
    for j in ids:
        x,y,z,rad=SPINE[j];pts=[];tints=[]
        for i in range(k+1):
            a=(i%k)*2*pi/k;phi=a-pi/2+.16*sin(z*2.4)+.075*z
            rr=rad*(1+.095*sin(a*3+.61*z)+.07*cos(a*5+z*.71)+.115*(1-z/7)**6*cos(7*a+.44))
            raised=.88+.15*cos(5*a+z*.71)+.09*sin(a*7-.83*z)
            tone=V(.89,.85,.78)*raised*(.60+.42*min(1,z*1.59))
            if g.lod<2 and 3<=j<=10:
                d=min(i,k-i)
                width=[0,0,0,.48,1.29,2.08,2.45,2.07,1.37,.78,.33][j]*(1 if not g.lod else .64)
                if d<width:
                    step=min(1,(width-d)*1.23)
                    rr*=1-(.82 if g.lod==0 else .35)*step
                    tone*=np.array([.185,.123,.112])**step
                elif d-width<.8:
                    rr*=1.08;tone=V(1,.92,.66)
            if j>15 and a>2.8 and a<5.6:tone*=V(1.19,1.26,1.28)
            e=teeth[(i%k)*20//k] if j==20 else 0
            pts.append(V(x+cos(phi)*rr,y+sin(phi)*rr,z+e))
            tints.append(tone)
        rows.append(pts);cs.extend(tints);u.extend([(i/k*(1.26 if j<5 else .95),-z*.31) for i in range(k+1)])
    for j in range(len(rows)-1):
        for i in range(k):
            a=j*(k+1)+i;f.extend([(a,a+1,a+k+1),(a+1,a+k+2,a+k+1)])
    v=np.vstack(rows);ff=np.array(f);N=np.zeros_like(v)
    cross=np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]])
    for j in range(3):np.add.at(N,ff[:,j],cross/np.linalg.norm(cross,axis=1)[:,None])
    for row in range(len(rows)):
        i=row*(k+1);N[i]=N[i+k]=N[i]+N[i+k]
    # Fractured end facets have their own normals, not smoothly averaged across a saw edge.
    g.block('worn',v[:-(k+1)],u[:-(k+1)],f[:-2*k],cs[:-(k+1)],normal=N[:-(k+1)])
    for ix in ff[-2*k:]:g.block('worn',v[ix],np.array(u)[ix],[(0,1,2)],np.array(cs)[ix])
    def cap(key,pts,fc,rgb):
        uv=[(.5+.466*cos(i*2*pi/k),.5+.466*sin(i*2*pi/k)) for i in range(k)]+[(.5,.5)]
        g.block(key,pts[:k]+[np.mean(pts[:k],axis=0)],uv,fc,rgb)
    cap('worn',rows[0],[(k,(i+1)%k,i) for i in range(k)],(.54,.50,.43))
    if g.lod==2:
        cap('heart',rows[-1],[(k,i,(i+1)%k) for i in range(k)],(.72,.65,.55));return
    middle=V(*SPINE[-1][:3]);rim=rows[-1][:-1];inner=[middle+(r-middle)*V(.64,.64,.93) for r in rim]
    foot=[middle+(r-middle)*V(.17,.17,.02)-Z*.47 for r in rim]
    # Closed annulus folds inside the trunk into dark exposed wood.
    for n,(high,low) in enumerate([(rim,inner),(inner,foot)]):
        uv=[];v=[];t=[];fc=[]
        for j,row in enumerate([high,low]):
            for i in range(k+1):
                v.append(row[i%k]);uv.append((.04+.91*i/k,.02+.96*j))
                t.append((1.,.94,.84) if not n else (.57,.46,.39) if not j else (.06,.04,.03))
        for i in range(k):fc.extend([(i,i+1,i+k+1),(i+1,i+k+2,i+k+1)])
        for idx in np.array(fc):g.block('heart' if not n else 'worn',np.array(v)[idx],np.array(uv)[idx],[(0,1,2)],np.array(t)[idx])
    cap('worn',foot,[(k,i,(i+1)%k) for i in range(k)],(.05,.03,.02))
# Primary forks and the site of each independent break, in authoring XYZ.
FORKS=[
 [(-.155,-.042,3.65,.136),(-.451,-.096,3.91,.133),(-.628,-.064,4.34,.092),(-.625,-.121,4.81,.078),(-.765,-.214,5.18,.052),(-.957,-.264,5.34,.023)],
 [(.118,.049,4.64,.15),(.405,.034,4.91,.128),(.565,-.043,5.38,.103),(.522,-.097,6.05,.074),(.68,-.217,6.38,.063),(.884,-.31,6.64,.037)],
 [(.099,.088,5.49,.118),(.012,.028,5.91,.125),(-.196,-.054,6.26,.095),(-.314,-.104,6.94,.072),(-.281,-.21,7.56,.043),(-.412,-.34,8.,.022)],
 [(-.144,-.018,2.89,.116),(-.032,-.292,3.21,.101),(.295,-.557,3.32,.087),(.419,-.767,3.57,.061),(.36,-.91,3.96,.04)],
 [(.141,.022,4.63,.107),(.316,.263,4.88,.092),(.315,.556,5.49,.077),(.503,.721,5.85,.047),(.525,.858,6.11,.026)],
 [(.056,.019,1.87,.096),(-.155,.303,2.08,.079),(-.243,.563,2.31,.069),(-.477,.793,2.355,.053)],
 [(-.028,.206,6.389,.084),(-.226,.398,6.63,.073),(-.361,.58,6.799,.054),(-.596,.756,7.056,.041),(-.578,.837,7.326,.021)],
 [(.062,.015,1.70,.096),(.285,.044,1.81,.092),(.41,-.003,1.88,.075),(.47,-.042,2.025,.064)],
 [(-.207,-.023,3.172,.143),(-.404,.261,3.353,.11),(-.516,.525,3.733,.086),(-.783,.722,3.907,.066),(-.865,.703,4.116,.037)],
 [(-.042,.013,.865,.112),(-.257,-.162,1.086,.099),(-.37,-.181,1.173,.089)]
]
SPLITS=[
 [(-.63,-.10,4.654),(-.812,-.033,4.84),(-.816,.249,5.10),(-.799,.318,5.26)],
 [(-.61,-.05,4.31),(-.718,-.319,4.529),(-.733,-.495,4.73)],
 [(-.46,-.09,3.95),(-.686,-.146,4.075),(-.887,-.366,4.284),(-.987,-.46,4.59)],
 [(.567,-.06,5.371),(.756,-.128,5.517),(.865,-.13,5.86),(.996,-.19,5.974)],
 [(.537,-.093,5.948),(.392,-.309,6.362),(.43,-.495,6.767),(.355,-.62,7.125)],
 [(.694,-.21,6.358),(.727,-.195,6.8),(.789,-.282,7.017)],
 [(-.306,-.12,6.978),(-.542,-.129,7.164),(-.684,-.222,7.464),(-.791,-.25,7.553)],
 [(-.27,-.20,7.50),(-.208,-.16,7.75),(-.11,-.17,7.83)],
 [(.306,-.562,3.36),(.428,-.746,3.48),(.682,-.891,3.675),(.808,-.926,3.94)],
 [(.31,.534,5.449),(.241,.701,5.76),(.035,.79,5.93),(-.055,.824,6.21)],
 [(-.382,.588,6.807),(-.279,.679,7.127),(-.363,.796,7.36)],
 [(-.521,.521,3.736),(-.526,.716,4.07),(-.578,.866,4.288)],
 [(.018,.028,5.954),(-.157,-.156,6.295),(-.171,-.31,6.508),(-.35,-.41,6.77)],
 [(-.56,.74,7.025),(-.777,.82,7.23),(-.812,.796,7.446)],
 [(.43,-.495,6.767),(.359,-.702,6.835),(.257,-.777,6.968)],
 [(-.639,-.201,7.35),(-.648,-.104,7.524),(-.691,-.086,7.634)]
]
def shelf(g,at,rad,ang,k):
    # A dark ochre upper cuticle, layered lip and pale pore surface.
    a=UP(ang);b=UP(ang+.5*pi)
    rows=[(.29,-.165,(.48,.26,.16)),(.84,-.089,(.89,.69,.5)),(1.,-.01,(1.,.99,.78)),(.897,.102,(1.,.58,.24)),(.45,.21,(.62,.334,.19))]
    if g.lod:rows=rows[::2]
    pts=[];uv=[];faces=[];tint=[]
    for j,(s,z,c) in enumerate(rows):
        for i in range(k+1):
            t=2*pi*(i%k)/k;u=cos(t);v=sin(t)
            r=rad*s*(.94+.043*sin(5*t)+.021*sin(7*t))
            pts.append(at+a*(u*r*.74)+b*v*r+Z*rad*(z-.083*u+.045*sin(3*t)))
            uv.append((i/k,.14+j/(len(rows)-1)*.72));tint.append(c)
            q=j*(k+1)+i
            if i<k and j<len(rows)-1:faces.extend([(q,q+1,q+k+1),(q+1,q+k+2,q+k+1)])
    g.block("heart",pts,uv,faces,tint)
    for j in [0,len(rows)-1]:
        first=j*(k+1);fc=[(k,i,(i+1)%k) if j else (k,(i+1)%k,i) for i in range(k)]
        u=[(.5+.478*cos(2*pi*i/k),.5+.478*sin(2*pi*i/k)) for i in range(k)]+[(.5,.5)]
        g.block("heart",pts[first:first+k]+[np.mean(pts[first:first+k],axis=0)],u,fc,tint[first])
def cavity(g,centre,rad,ang,lift,k):
    # Subtly raised collar surrounding a woodpecker excavation.
    outward=UP(ang);side=UP(ang+pi*.5)
    pts=[];col=[];uv=[];faces=[]
    profile=[(.84,-1.22,(.51,.48,.43)),(1.18,.20,(.70,.64,.50)),(.92,.53,(1.,.95,.80)),(.65,.52,(.41,.30,.19)),(.52,.11,(.06,.04,.025))]
    for j,(r,depth,c) in enumerate(profile):
        for i in range(k+1):
            phi=2*pi*(i%k)/k
            shape=sin(3*phi+ang)*.084+1
            pts.append(centre+outward*rad*depth+side*rad*r*cos(phi)*shape+Z*rad*r*sin(phi)*lift)
            uv.append((i/k,.064+.214*j));col.append(c)
            x=j*(k+1)+i
            if j<len(profile)-1 and i<k:
                faces.extend([(x,x+1,x+k+1),(x+1,x+k+2,x+k+1)])
    g.block('worn',pts,uv,faces,col)
    for j in [0,len(profile)-1]:
        first=j*(k+1);f=[(k,i,(i+1)%k) if j else (k,(i+1)%k,i) for i in range(k)]
        u=[(.5+.45*cos(2*pi*i/k),.5+.45*sin(2*pi*i/k)) for i in range(k)]+[(.5,.5)]
        g.block('worn',pts[first:first+k]+[np.mean(pts[first:first+k],axis=0)],u,f,col[first])
def fracture(g,stick,i):
    r=random.Random(963+i)
    end=V(*stick[-1][:3]);base=V(*stick[-2][:3]);R=stick[-1][-1]
    d=unit(end-base);x=unit(np.cross(d,Y));y=np.cross(d,x)
    for j in range(3):
        a=j*pi*.668+r.uniform(-.35,.35);side=x*cos(a)+y*sin(a)
        root=end+R*(side*.52-d*.84)
        tip=end+R*(side*.98+d*r.uniform(.71,2.89))
        pipe(g,'heart',[root,mix(root,tip,.43),tip],[.46*R,.27*R,.045*R],3,82+i*19+j,(.91,.84,.78),style='twig')


def snag(lod):
    g=Build('TRE-12',lod)
    snag_bole(g);roots(g,'worn',.331,1.14,(10,5,0)[lod],872)
    for j,row in enumerate(FORKS):
        if lod==2 and j not in [0,1,2,3,4,6]:continue
        take=([*range(len(row))],sorted(set([0,len(row)//2,len(row)-1]+([1,len(row)-2] if j<3 else []))),[0,len(row)-1])[lod]
        verts=[V(*row[k][:3]) for k in take];rs=[row[k][-1] for k in take]
        if lod==2:rs[-1]=.053
        pipe(g,'worn',verts,rs,(8,5,3)[lod],104+j,(.98,.93,.89),style="twig",dead=True)
    if not lod:
        for j in [0,1,2,3,4,5,6,7,8,9]:fracture(g,FORKS[j],j)
    for j,row in enumerate(SPLITS):
        if lod==2 or (lod==1 and j not in [0,4,6,8,9]):continue
        take=[*range(len(row))] if not lod else [0,1,len(row)-1]
        pipe(g,'worn',[V(*row[i]) for i in take],np.linspace(.057 if j<11 else .038,.012,len(take)),(5,3)[lod],720+j,(.88,.90,.79),style="twig",dead=True)
    shelves=[((-.22,-.212,.72),.199,-2.16),((-.249,-.187,.562),.139,-2.48),((-.20,-.308,.441),.117,-1.85),((.279,-.115,1.356),.159,-.649),((.279,-.176,1.495),.094,-.75),((-.367,.061,2.969),.112,2.91),((.091,.34,1.33),.146,1.57)]
    for j,(at,r,a) in enumerate(shelves):
        if lod==2 or (lod and j not in [0,3]):continue
        shelf(g,V(*at),r,a,(14,6)[lod])
    pits=[((-.096,-.213,2.49),.096,-1.79,1.52),((-.146,-.23,2.731),.044,-1.70,1.39),((-.413,.024,3.465),.102,2.97,1.76),((.182,.304,1.779),.081,1.12,1.42),((.298,-.035,4.858),.076,-.65,1.69)]
    for j,(pos,rad,angle,lift) in enumerate(pits):
        if lod==2 or (lod and j not in [0,2]):continue
        cavity(g,V(*pos),rad,angle,lift,10 if lod==0 else 5)
    g.fit(2,2,8);finish(g)
if __name__=='__main__' and 'TRE-12' in sys.argv:
    for lod in (0,1,2):snag(lod)
