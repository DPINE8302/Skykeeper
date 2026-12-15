"""SK-41 | Moss trail wall plants • Original parametric authoring and mesh export.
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
palette={k:('MAT-17',.81,True) for k in ('ivy','ladder','leaf','ivyfar')}
palette.update({k:('MAT-18',.78,True) for k in ('bells','bloom','wisfar')})
palette.update({k:('MAT-20',.82,False) for k in ('cane','pad')})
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
                wind[v[:,2]<z*.03,0]=0
        return rat
    def export(self,extras):
        name=f'{self.asset}_LOD{self.lod}'
        gl={'asset':{'version':'2.0','generator':'Fern • SK-41 / original C1 vertical greenery'},'scene':0,'scenes':[{'nodes':[0]}],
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
def leaf(g,key,p,edge,span,fold,slot,n,tone,phase=.5,weight=0.,tip=.21,steps=3,crease=True):
    # Elongated leaf with a flexible central rib and a curled edge.
    pts=[];faces=[];uv=[];ws=[];cols=[];width=3 if crease else 2
    for j in range(steps+1):
        t=j/steps
        for i in range(width):
            u=i/(width-1);s=2*u-1
            q=p+t*edge+span*s+fold*(.54*sin(t*pi)+.66*abs(s)*t)
            pts.append(q)
            uv.append(((slot+.012+.976*u)/n,.997-.994*t));ws.append(min(1.,weight+tip*t*t))
            cols.append(tone*(.68+.31*t+.055*s))
            if j<steps and i<width-1:
                a=j*width+i;faces.extend([(a,a+width,a+1),(a+1,a+width,a+width+1)])
    g.block(key,pts,uv,faces,cols,ws,phase)
def backbone(g):
    # The positive Y face meets the masonry (negative Z in the exported file).
    ivy=g.asset=='FLR2-07';ywall=.083 if ivy else .156
    q=[O,V(-.046,-.019,.235),V(-.083,-.03,.50),V(.027,-.02,.784),V(.165,-.038,1.13),V(.137,-.022,1.5),V(.087,-.017,1.73),V(-.123,-.044,2.03),V(-.161,-.03,2.24),V(-.115,-.031,2.5),V(-.083,-.03,2.61)]
    if not ivy:q=[O,V(.03,-.054,.192),V(.104,-.04,.5),V(.081,-.064,.816),V(-.082,-.082,1.172),V(-.14,-.07,1.5),V(-.047,-.146,1.862),V(.14,-.102,2.12),V(.155,-.115,2.296),V(.077,-.127,2.5),V(.188,-.144,2.635)]
    rad=np.array([.069,.054,.041,.036,.033,.031,.027,.025,.023,.021,.019])*(1 if ivy else 1.62)
    take=[list(range(len(q))),[0,2,4,5,7,9,10],[0,1,2,4,5,7,9,10]][g.lod]
    pipe(g,'cane',[q[i] for i in take],rad[take],[9,4,3][g.lod],120,(.94,.88,.76))
    # Three short holdfasts land flat against mortar bands. Their centres retain the same elevation on all LODs.
    for i in [2,5,9]:
        p=q[i];anchor=V(p[0],ywall,p[2])
        pipe(g,'pad',[p,anchor],[.017,.024],[6,3,3][g.lod],83+i,style='twig')
    return q
def finish(g):
    ivy=g.asset=='FLR2-07';width,depth,ywall=(2.,.35,.083) if ivy else (3.,1.,.156)
    lo,hi=g.bounds()
    assert abs(lo[2])<1e-6 and abs(hi[1]-ywall)<1e-6,(lo,hi)
    # Planar rear pads and the root datum are fixed. Scale depth on the outward side only.
    sx=width/(hi[0]-lo[0]);sy=(depth-ywall)/-lo[1]
    cut=2.61 if ivy else 2.635;sz=(3.-cut)/(hi[2]-cut)
    assert .55<sz<1.86,(hi,sz)
    for key,parts in g.meshes.items():
        for p,uv,f,n,c,ws in parts:
            A=p[:,1]<0;B=p[:,2]>cut
            p[:,0]*=sx;n[:,0]/=sx
            p[A,1]*=sy;n[A,1]/=sy
            p[B,2]=cut+(p[B,2]-cut)*sz;n[B,2]/=sz
            n[:]/=np.linalg.norm(n,axis=1)[:,None]
            ws[p[:,2]<.09,0]=0.
    anchors=[list(map(float,axis(p[-1:])[0])) for p,u,f,n,c,w in g.meshes['pad'] if (p[:,1]>ywall-.0001).all()]
    assert len(anchors)==3,anchors
    g.export(dict(assetId=g.asset,site='C1',source='SK-41',collision='none',material='MAT-17' if ivy else 'MAT-18',
        wallBackZ=-ywall,holdfastXYZ=anchors,wind='TEXCOORD_1 x response, y phase; translate horizontally along facade',
        mount='Ground-level stem pivot at zero. +Z is outward in glTF; three rigid rear pads. Slope fit at foot only.'))
def ivy(g):
    q=backbone(g);lod=g.lod
    if lod==2:
        import projection;projection.make(g);return
    # Dense runner over the wall; one returning shoot, with a fork beyond the top node.
    W=[V(-.874,-.108,2.502),V(-.744,-.074,2.587),V(-.61,-.119,2.65),V(-.466,-.067,2.715),
       V(-.309,-.072,2.684),q[-1],V(.087,-.118,2.641),V(.244,-.139,2.7),V(.413,-.083,2.625),V(.557,-.086,2.534),V(.71,-.089,2.603),V(.849,-.124,2.602)]
    pipe(g,'cane',W,[.008,.012,.014,.019,.023,.026,.021,.015,.014,.012,.01,.006],5 if not lod else 3,753,style='twig')
    r=random.Random(7143)
    if not lod:
        for j in (1,2,3):
            a=2.399*j
            path=[p+V(cos(i*1.29+a)*.051,-.027+sin(i*1.29+a)*.036,.0) for i,p in enumerate(q)]
            pipe(g,'cane',path,np.linspace(.0145,.006,len(q)),4,j,style='bole')
    def tilt(p,t):
        return p*np.cos(t)+np.cross(Y,p)*np.sin(t)+Y*p[1]*(1-np.cos(t))
    def blade(at,a,length,phase,kind,light,w=0.,angle=0,small=False):
        out=tilt(Z,a);span=tilt(X,a)*(.46*length)
        span[1]=.046*sin(a+angle)
        delta=out*length-Y*(.061+.041*cos(angle))
        turn=-Y*(.045+.032*sin(a+angle))
        leaf(g,'ivy',at,delta,span,turn,kind,4,V(.85,.99,.88)*light,phase,w,.173,steps=1 if lod else 3,crease=not lod)
    # Freely hanging tips: motion is continuous across each stem and leaf socket.
    for i,p in enumerate(W):
        length=[1.68,1.09,2.15,.914,1.45,.60,.961,1.86,1.40,2.204,1.00,1.66][i]
        steps=([8,6,10,6,8,4,6,9,7,11,5,8][i] if not lod else [6,4,7,4,5,3,4,6,5,7,4,6][i])
        phase=.043+.074*i
        nodes=[]
        for j in range(steps+1):
            t=j/steps;dy=-.055*sin(t*pi)+.009*sin(i*1.2+t*7)*t
            nodes.append(p+X*(.053*sin(t*8+i*2)*t+.043*t*cos(i*.81))+Y*dy-Z*length*t)
        pipe(g,'cane',nodes,np.linspace(.011,.0036,steps+1),4 if not lod else 3,72+i,tint=(.79,.97,.64),style='twig',wave=.777,phase=phase)
        if lod:
            for sign in ([-1,1] if length>1.4 else [(-1)**i]):
                base=mix(nodes[0],nodes[1],.42)
                blade(base,2.21*sign,.228,phase,(i+1)%3,.9,.777*(1/steps)**1.4*.42,i)
        for j,base in enumerate(nodes[1:],1):
            t=j/steps;w=.777*t**1.4
            for sign in [-1,1]:

                a=(2.26+.29*sin(i*5.7+j*1.4)+sign*.23)*sign
                L=(.212+.028*sin(2.1*j+i))*(1.19-.37*t)
                blade(base,a,L*(1.+.208*lod),phase,[0,1,2,0,2,1,3][(i+2*j+sign)%7],.97-.195*t,w,i+j*2.6)
    # Brighter upper shoots, and smaller juvenile leaves following the main stem.
    for j,base in enumerate(W):
        for m in range(5 if not lod else 4):
            a=[-1.05,-.45,.037,.74,1.83][m]+.26*sin(j*4.+m)
            blade(base,a,.262+.068*cos(j*2.72+m),.19+.06*j,[3,1,0,1,2][m],1.-.074*m,angle=m*.79+j)
    for j in ([1,2,3,4,5,6,7,8] if not lod else [2,4,5,7]):
        for m in range(4 if not lod else 2):
            blade(q[j],(-1)**m*(.9+.56*m),.166+.032*sin(m+j),.10+.067*j,(m+j)%3,.78,angle=.36*m)
if __name__=='__main__' and 'FLR2-07' in sys.argv:
    for i in ([0,1] if 'PAIR' in sys.argv else [0,1,2]):
        g=Build('FLR2-07',i);ivy(g);finish(g)

def wisteria(g):
    q=backbone(g);lod=g.lod
    if lod==2:
        import projection;projection.make(g);return
    # Twining young canes follow the older stem, then part into two unruly shelves.
    def along(u,points=q):
        i=min(int(u),len(points)-2);return mix(points[i],points[i+1],u-i)
    for v in range(3):
        N=22 if not lod else 14
        points=[]
        for k in range(N+1):
            t=k/N;w=2*pi*v/3+t*15.8
            anchor=along(t*10); radius=.136-.071*t
            points.append(anchor+UP(w)*radius-Y*.035)
        pipe(g,'cane',points,np.linspace(.038,.013,N+1),[5,3][lod],902+v,(.89+.049*v,.8+.09*v,.68),style='bole')
    # A lateral trellis leader, long and light to the viewer's right.
    rail=[V(-.344,-.27,2.498),V(-.224,-.19,2.553),q[9],q[-1],V(.396,-.228,2.656),V(.624,-.27,2.525),V(.853,-.314,2.537),
          V(1.14,-.246,2.611),V(1.376,-.28,2.555),V(1.579,-.337,2.451),V(1.752,-.39,2.535),V(1.931,-.335,2.526),V(2.113,-.369,2.38)]
    pipe(g,'cane',rail,[.019,.027,.039,.044,.042,.039,.035,.032,.031,.031,.026,.021,.016],6 if not lod else 3,825,style='twig')
    sub=[V(-.408,-.133,2.202),V(-.235,-.145,2.19),q[8],V(.391,-.293,2.41),V(.556,-.443,2.483),V(.738,-.529,2.394),
         V(.947,-.576,2.407),V(1.138,-.605,2.478),V(1.431,-.477,2.52),V(1.699,-.432,2.319),V(1.94,-.534,2.265)]
    pipe(g,'cane',sub,[.007,.016,.017,.022,.019,.019,.016,.015,.014,.01,.006],4 if not lod else 3,454,style='twig')
    # Raceme centre lines with two crossed luminous sprays. Individual bells emerge down the near sides.
    blooms=[(rail[j],L) for j,L in enumerate([.71,.96,.58,.61,1.016,1.40,1.074,.78,.71,1.259,.70,.63,1.16])]
    blooms+=[(sub[i],L) for i,L in zip([0,4,5,7,9,10],[1.03,.595,.875,.734,1.452,.728])]
    for i,(at,L) in enumerate(blooms):
        phase=.029+.049*i
        delta=V(.129*sin(4.71*i),-.109-.053*cos(1.38*i),-L)
        radius=.107+.034*L
        A=.37*sin(2.455*i)
        tint=V(.96,.855+.117*sin(1.52*i),1.)
        for j in range(2):
            if lod and j and i%5==1:continue
            cross=UP(A+j*pi*.5)*radius
            # Broad, darker at attachment, thinner and warmer toward the pendant.
            leaf(g,'bells',at,delta,cross,O,(3*i+j)%4,4,tint*(1.-.107*j),phase,0.,.86,steps=3 if lod else 5,crease=not lod)
        if not lod:
            for k in range(1,5):
                t=k/5;center=at+delta*t
                for side in (-1,1):
                    aim=UP(A+side*(.64+.44*sin(i+2*k))-1.571)
                    D=aim*(.153-.124*t)-Z*(.11-.032*t)
                    N=np.cross(Z,aim)*(.084-.061*t)
                    leaf(g,'bloom',center,D,N,aim*.035,(i+k)%4,4,tint,phase,.86*t*t,.02,steps=2)
    # Alternating pinnate foliage above the flowers. A few short shoots under the crown.
    for i,p in enumerate(rail+sub):
        count=(5 if i<13 else 3) if not lod else (4 if i<13 else 2)
        for j in range(count):
            a=2.39*j+.325*i;d=UP(a);s=UP(a+pi*.5)
            z=.346-.175*j+.054*cos(3.89*i+j)
            D=d*V(.346,.10,.0)-Y*.084+Z*z
            if i<3 and j==0:D=-X*.183-Y*.116+Z*.273
            if j==0 and i%4==3:D=D*.68
            N=unit(np.cross(unit(D),Y+X*.329))*(.157+.026*cos(j+i))
            N[1]=.056*sin(a)
            light=V(.98,.984,.85)*(.86+.128*cos(a))
            leaf(g,'leaf',p,D,N,-Y*.083,(i+4*j)%3,3,light,.19+.023*i,0.,.435,steps=2 if not lod else 1,crease=not lod)
    for i in [1,3,5,7]:
        
        for k in range(4):
            D=V(.288*(-1)**k,-.134,.251-.103*k)
            leaf(g,'leaf',q[i],D,V(.088,.03,-.107*(-1)**k),-Y*.064,(k+i)%3,3,V(.7,.835,.78),.06*i,0.,.23,steps=2 if not lod else 1,crease=not lod)
if __name__=='__main__' and 'FLR2-08' in sys.argv:
    for i in ([0,1] if 'PAIR' in sys.argv else [0,1,2]):
        g=Build('FLR2-08',i);wisteria(g);finish(g)

