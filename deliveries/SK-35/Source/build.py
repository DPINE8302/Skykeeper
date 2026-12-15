"""SK-35 | Cloudwood upper and lower strata • Original parametric authoring and mesh export.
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
palette={k:('MAT-17',.81,k in ['herring','fan','farleaf']) for k in ('herring','fan','farleaf')}
palette.update({k:('MAT-20',.82,0) for k in ('trunk','cone','nut','coppice')})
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
        gl={'asset':{'version':'2.0','generator':'Fern • SK-35 / original C5 timber'},'scene':0,'scenes':[{'nodes':[0]}],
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
            if style=='pod':
                hue=np.array([.59,.36,.20])*(1-t)+t*np.array([1.18,1.11,.92])
                col=hue*np.array(tint)*(.92+.08*sin(q*3+phase))
                uv.append((i/k,1.-l[j]/l[-1]))
            else:
                col=np.array(tint)*(.87+.105*sin(q*4+1.55*t))*(.61+.48*min(1,pt[2]*1.25))
                uv.append((off+i/k*max(.13,w/1.58),off-l[j]/3.25))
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
def deliver(g,r,h):
    g.export(dict(assetId=g.asset,site='C5',material='MAT-17',source='SK-35',collision='trunk capsule',
        capsule=dict(radius=r,height=h,center=[0,h*.5,0],axis='+Y'),
        wind='weights TEXCOORD_1.x, phase in y, fixed trunk',foot='root plane, fit only basal vertices to local tangent'))
def fan(g,key,at,forward,span,fold,slot,slots,tint,phase,steps=3,bent=True,wind=.92):
    # A swept fan, with optional center ridge. Coordinates from root to tip.
    pts=[];faces=[];col=[];uv=[];weight=[]
    width=2 if not bent else 3
    for j in range(steps+1):
        t=j/steps
        p=at+forward*t
        for k in range(width):
            u=k/(width-1);limb=(u*2-1)
            q=p+span*limb*(1-.13*t)+fold*(.29*sin(pi*t)+abs(limb)*.64)
            if j==0:q-=fold*.24
            pts.append(q);uv.append(((slot+.008+u*.984)/slots,.995-.99*t))
            col.append(tint*V(.51+.69*t,.66+.45*t,.89+.14*t)*(1-.14*abs(limb)))
            weight.append(wind*t*t)
            if j<steps and k<width-1:
                i=j*width+k;faces.extend([(i,i+width,i+1),(i+width,i+width+1,i+1)])
    g.block(key,pts,uv,faces,col,weight,phase)
def fir(lod):
    g=Build('TRE-04',lod)
    def spine(z):return Z*z+V(.069*sin(z*.85)+.085*z/14,.047*sin(z*.53),0)
    z=[0,.18,.51,1.21,2.5,4.2,6.5,8.9,10.7,12.3,13.34] if lod==0 else ([0,.31,1.25,4.66,8.36,11.8,13.34] if lod==1 else [0,.53,6.79,13.34])
    pipe(g,'trunk',[spine(h) for h in z],np.interp(z,[0,.18,.51,1.21,2.5,7.,10.7,13.34],[.6,.46,.348,.31,.282,.205,.102,.047]),[12,8,5][lod],435)
    if lod<2:roots(g,'trunk',.29,1.14,[7,4][lod],367)
    # Spiral offset, in unequal whorls. The under-sides retain a cool shadow.
    layers=[(2.86,2.37,7),(3.99,2.47,7),(5.27,2.17,7),(6.31,2.13,7),(7.64,1.78,6),(8.66,1.45,6),(9.54,1.39,6),(10.62,1.04,5),(11.63,.79,5),(12.57,.53,4)]
    cones={(0,5),(0,1),(0,3),(1,3),(1,0),(2,1),(2,5),(3,0),(3,3),(4,4),(4,1),(5,5)}
    for j,(z,radius,count) in enumerate(layers):
        for i in range(count):
            a=(2*pi*i/count+1.43*j+.071*sin(i*5.3+j*7.8)-.1)
            d=UP(a);side=UP(a+pi*.5)
            size=radius*(1+.081*sin(2.34*i+5.1*j))
            p=spine(z+(.129+.078*size)*sin(2.45*i+3.48*j))
            phase=(.061*i+.191*j)%1;lean=sin(5.13*i+4.33*j)
            delta=d*size+side*lean*.23*size*.5+Z*(.05-.235*size+.195*sin(2.77*i+j))
            def pos(t):return p+t*delta-Z*.108*size*sin(t*pi)
            shade=V(.84+.21*j*.1,.94+.13*j*.1,.94)*(.87+.14*cos(i*1.45+j*1.77))
            if lod==0:
                # Lower and mid arms have a woody taper, with a crown of hanging tips.
                pipe(g,'trunk',[pos(t) for t in (0,.4,.86)],np.array([.081,.057,.012])*min(1,.33+size*.28),3,i+40*j,tint=(.87,.82,.81),style='twig')
                fan(g,'herring',p,delta,side*(size*.236+.32),-Z*(.21*size+.12),[0,0,2,1][(i+j)%4],3,shade,phase,wind=.43)
                for s in (-1,1):
                    at=pos(.32)
                    fan(g,'herring',at,.62*delta+d*.07+side*s*(.18*size+.042)-Z*(.155*size+.269),side*.196*size-Z*s*.154*size,-Z*.22,(j+i+s)%3,3,shade*.88,phase,steps=2,wind=.71)
                fan(g,'herring',pos(.08),.86*delta-Z*(.236*size+.293),side*size*.098+Z*(.396+.124*size),-side*.074,(i+j+1)%3,3,shade*.81,phase,steps=2,wind=.52)
                if (j,i) in cones:
                    at=pos(.773);L=.51+.044*sin(i+2*j)
                    pipe(g,'cone',[at-Z*L*u+u*side*.069 for u in (0,.153,.36,.69,.884,1.)],[.018,.094,.122,.097,.065,.014],5,i+j,style='pod')
            elif lod==1:
                fan(g,'herring',p,delta,side*(.26*size+.42),-Z*(.38*size+.13),[0,0,2,1][(i+j)%4],3,shade,phase,steps=2,wind=.55)
                fan(g,'herring',p,delta-Z*(.242+.17*size),Z*(.383+.163*size)+side*lean*.23,-side*.13,(j+i-1)%3,3,shade*.96,phase,steps=2,bent=False,wind=.7)
                if (j,i) in [(0,5),(0,1)]:
                    at=p+delta*.654
                    pipe(g,'cone',[at,at-Z*.23,at-Z*.5],[.046,.154,.023],3,i+j,style='pod')
            else:
                if j==9 and i in (1,3):continue
                fan(g,'herring',p,delta-Z*(.235+.145*size),side*(.26*size+.30)+Z*(-1)**i*(.489+.183*size),V(0,0,0),(j+i)%3,3,shade,phase,steps=1,bent=False,wind=.55)
    # Short, sheltered shoots in the trunk hollows; no repeated conical inner volume.
    for k in range([27,22,0][lod]):
        frac=k/[27.,22.,1.][lod];a=2.49*k;at=spine(3.26+frac*9.82);d=UP(a);left=UP(a+pi*.5)
        fan(g,'herring',at,Z*(1.26-.211*cos(k*5))+d*(1.18-.79*frac),left*(.94-.628*frac),d*.21,(k+1)%3,3,V(.56,.86,.92),k*.036,steps=2 if not lod else 1,bent=not lod,wind=.31)
    for k in range([5,3,2][lod]):
        a=k*pi/[5,3,2][lod]
        fan(g,'herring',spine(12.66),Z*1.34,UP(a)*(.44-.16*cos(a*3)),UP(a+pi*.5)*.128,k%3,3,V(.93,1,.72),.73,steps=[3,2,1][lod],bent=lod==0)
    g.fit(5,5,14)
    deliver(g,.35,3.96)
if __name__=='__main__' and 'TRE-04' in sys.argv:
    for i in range(3):fir(i)
def quickrod(g,a,b,r,c):
    d=unit(b-a);u=unit(np.cross(d,Y));v=np.cross(d,u)
    pts=[];uv=[];faces=[]
    for j,(p,w) in enumerate(((a,r),(b,c))):
        for i in range(4):
            q=i*2*pi/3
            pts.append(p+w*(u*cos(q)+v*sin(q)));uv.append((i/9,j*.85))
        k=4*j
        sides=(0,2,1) if j==0 else (4,5,6)
        # Caps are separate UV islands; weld only in the topology audit.
        g.block('coppice',[pts[i] for i in sides],[(.21,.21),(.32,.41),(.26,.37)],[(0,1,2)])
    for i in range(3):faces.extend([(i,i+1,i+4),(i+1,i+5,i+4)])
    g.block('coppice',pts,uv,faces)
def hazel(lod):
    g=Build('TRE-08',lod)
    trunk=[O,V(-.028,.022,.27),V(.068,.068,.69),V(.021,.055,1.19),V(-.071,-.022,1.69),V(.04,.04,2.12),V(.155,.13,2.505),V(.109,.17,2.82),V(.249,.079,3.11)]
    radii=[.384,.311,.258,.203,.172,.143,.109,.079,.021]
    order=[[0,1,2,3,4,5,6,7,8],[0,1,3,5,8],[0,1,3,8]][lod]
    pipe(g,'coppice',[trunk[i] for i in order],[radii[i] for i in order],[11,6,4][lod],345)
    if lod<2:roots(g,'coppice',.217,.914,[6,3][lod],811)
    # The lower stems lean into gaps between two high sun leaders.
    arms=[(-1.12,1.54,2.40,1),(.71,1.437,2.816,2),(2.54,1.497,2.23,1),(-2.37,1.35,3.182,3),
          (-.145,1.427,3.39,3),(1.768,.98,3.564,4),(-1.02,.647,4.298,5),(2.872,.716,3.862,5)]
    for j,(angle,rad,z,start) in enumerate(arms):
        p=trunk[start];d=UP(angle);s=UP(angle+pi*.5)
        high=V(0,0,z)+d*rad
        elbow=mix(p,high,.395)+d*.224+s*(.275*cos(j*1.92))
        curve=mix(p,high,.686)+d*.198-s*.209
        if lod<2:
            route=[p,mix(p,elbow,.528)-d*.158,elbow,curve,high] if not lod else [p,elbow,high]
            pipe(g,'coppice',route,[.117,.109,.093,.068,.036] if not lod else [.117,.096,.031],5 if not lod else 3,804+j,style='twig')
        else:
            quickrod(g,p,high,.119,.058)
            for i in range(4):
                direction=UP(angle+.5*pi*i-0.708+0.081*j)
                transverse=UP(angle+.5*pi*i-0.644+0.098*j+pi*.5)
                phase=(.47*j+.244*i)%1
                fan(g,'farleaf',high-Z*.081,direction*1.415+Z*(0.685+0.32*sin(i*.96)),transverse*0.977-Z*(0.6*(-1)**i),O,i%3,3,V(.91,.92,.88),phase,steps=1,bent=False,wind=.45)
            continue
        for i in range(3):
            sign=i-1;side=angle+1.38*sign+.12*sin(1.77*j)
            direction=UP(side);transverse=UP(side+pi*.5)
            at=high if not sign else curve if not lod else mix(elbow,high,.51)
            crown=high+direction*(.167+.29*abs(sign))+Z*(.213-.349*abs(sign)+.077*sin(j+4*i))
            bar=mix(at,crown,.43)+transverse*.089+direction*.021
            stem=3*j+i;phase=(.015+stem*.041)%1
            if not lod:
                pipe(g,'coppice',[at,bar,crown],[.049,.033,.014],4,781+stem,style='twig')
            else:pipe(g,'coppice',[at,crown],[.052,.024],3,734+stem,style='twig')
            # One open rosette around each twig joint. Warm tips on upper leaders.
            for k in range(8):
                q=side+2.39*k+stem*.7
                ray=UP(q);tan=UP(q+pi*.5)
                sky=1 if k<3 else (.594 if k<6 else .122)
                radius=.912+.147*sin(4.75*k+stem*.325)
                forward=unit(ray*(.62+.088*k)+Z*(sky-.21))*radius
                span=tan*(.492+.068*cos(stem+2.7*k))+Z*(.264*(-1)**k)
                fold=ray*(.108 if k<3 else .046)-Z*.183
                tone=V(.9,.96,.83)*(.798+.23*sky+.19*cos(j+2.5*k))
                if lod:
                    forward*=1.153
                    span*=1.134
                    fold*=.47
                slot=(k+stem*7)%3 if k!=0 else 1
                fan(g,'fan',crown-forward*.091,forward,span,fold,slot,3,tone,phase,steps=1 if lod else 3,bent=not lod,wind=.652)
            if stem in (0,2,4,7,9,14,20) and (not lod or stem in (0,4,7)):
                for l in [-1,1]:
                    at=bar if not lod else mix(at,crown,.43)
                    up=at+transverse*.058*l-Z*.155
                    if not lod:
                        pipe(g,'nut',[at,mix(at,up,.53),up,up-Z*.067,up-Z*.111],[.01,.059,.071,.055,.01],6,stem+100*l,(1.,1.,1.),style='pod')
                    elif l==-1:
                        pipe(g,'nut',[at,up,up-Z*.113],[.019,.118,.018],3,stem,style='pod')
    g.fit(4,4,5)
    deliver(g,.35,2.29)
if __name__=='__main__' and 'TRE-08' in sys.argv:
    for i in range(3):hazel(i)
