"""SK-29 | River edge • Original parametric authoring and mesh export.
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
palette={k:('MAT-17',.81,k in ['drape','flag','iris','bundle']) for k in ('drape','frill','flag','iris','bundle','seed','stem')}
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
        gl={'asset':{'version':'2.0','generator':'Fern • SK-29 / original riparian foliage'},'scene':0,'scenes':[{'nodes':[0]}],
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
            if (style=='bole' or (key=='stem' and abs(p[0,2])<.00001)) and not j:pt[2]=0
            if style=='bough':
                hue=np.array([.105,.35,.77])*(1-t)+t*t*np.array([1.47,1.24,.62])
                col=hue*np.array(tint)*(.92+.08*sin(q*3+phase))
                uv.append((i/k*(2 if g.lod==2 else 1),(1-l[j]/l[-1])*(3.9 if g.lod==2 else .94)+.03))
            else:
                col=np.array(tint)*(.87+.105*sin(q*4+1.55*t))*(.61+.48*min(1,pt[2]*1.25))
                uv.append((.02+.96*i/k,.02+.96*(1-l[j]/l[-1])) if key in ['stem','seed'] else (off+i/k*max(.13,w/2),off-l[j]/4))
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
def ribbon(g,key,rows,color,phase,fold=True,reverse=False):
    # Each cross-section is (centre, half-width vector, fold offset, response, pigment-v).
    v=[];u=[];w=[];f=[];cols=[]
    k=3 if fold else 2
    if key=='flag':
        revised=[];last=rows[0][1]
        for j,(center,span,ridge,weight,y) in enumerate(rows):
            tangent=unit(rows[min(j+1,len(rows)-1)][0]-rows[max(0,j-1)][0])
            axis=unit(last-tangent*(tangent@last))
            if j:axis=unit(.87*axis+.13*unit(span-tangent*(span@tangent)))
            revised.append((center,axis*np.linalg.norm(span),unit(np.cross(tangent,axis))*np.linalg.norm(ridge),weight,y))
            last=axis
        rows=revised
    for j,(center,span,ridge,weight,y) in enumerate(rows):
        for i in range(k):
            x=i/(k-1);t=1-abs(2*x-1)
            v.append(center+span*(2*x-1)+ridge*t)
            if key=='flag' and not j:v[-1][2]=0
            u.append((x,y));w.append(weight);cols.append(np.array(color)*(.89+.11*t))
            if j<len(rows)-1 and i<k-1:
                q=j*k+i;f.extend([(q,q+1,q+k),(q+1,q+k+1,q+k)])
    if reverse:f=np.array(f)[:,::-1]
    v=np.array(v);tri=np.array(f);n=np.zeros_like(v)
    fn=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])
    fn/=np.linalg.norm(fn,axis=1)[:,None]
    for ix in range(3):np.add.at(n,tri[:,ix],fn)
    g.block(key,v,u,f,cols,w,phase,normal=n)
def reed(lod):
    g=Build('FLR2-05',lod)
    r=random.Random(6290)
    # Amber-spiked catkins, slightly staggered around a visible shallow gap.
    stems=[(-.176,.126,1.51,-.116,.012),(-.09,-.016,1.285,.032,-.054),(.02,.196,1.547,.13,.066),(.083,.007,1.112,-.037,-.067),(.112,.12,1.32,.149,.01),(-.291,-.081,1.177,-.124,.012),(-.22,-.105,1.36,-.019,-.065),(-.22,.267,1.24,-.091,.13),(.203,.219,1.156,.115,.106),(-.035,.13,1.053,.016,-.018)]
    for j,(x,y,h,bx,by) in enumerate(stems):
        phase=.031+j*.084;lean=V(bx,by,0)
        def at(t):return V(x,y,h*t)+lean*(.15*t+.85*t**1.8)
        length=(.135+.048*(.5+.5*sin(4.33*j)))/h
        tl=1-length
        if lod==2:continue
        if lod==1 and j in [3,7,9]:continue
        heights=[0,.19,.50,.71,tl,1.,1.036] if not lod else [0,.58,tl,1.026]
        pipe(g,'stem',[at(u) for u in heights],np.interp(heights,[0,.6,tl,1,1.036],[.0105,.009,.0074,.0042,.001]),6 if not lod else 3,j+115,style='twig',phase=phase)
        v=[0,.05,.22,.77,.956,1.] if not lod else [0,.11,.897,1.]
        radius=(.0218+.0041*cos(j*1.55))*(1+.09*lod)
        pipe(g,'seed',[at(tl+u*length) for u in v],np.interp(v,[0,.075,.32,.8,.95,1],[.48,.98,1,.93,.79,.29])*radius,9 if not lod else 5,100+j,(.92+.079*sin(j*1.5),.83+.13*cos(j),.79),style='twig',phase=phase)
    # An inner skirt, long folding swords and the occasional creased tip.
    for i in range(85):
        t=i/85;angle=i*2.399+r.uniform(-.31,.31);out=UP(angle)
        start=out*(.21*sqrt(t)+r.uniform(-.067,.103))+V(-.034,.012,0)
        reach=r.uniform(.18,.331) if t>.45 else r.uniform(.046,.274)
        apex=(1.215-.54*t)*r.uniform(.72,1.147);lean=r.uniform(-.128,.123)
        drop=r.uniform(.0,.28)+(t**1.7)*.24
        if i%5==0:drop*=.15
        if i%12==0:drop+=.13
        if lod==1:drop*=.76
        width=r.uniform(.017,.033)*(1+.42*lod)
        a=angle+pi*.5+r.uniform(-.5,.53)
        twist=r.uniform(-.98,1.02);phase=.031+.084*(i%10)
        tint=V(.71+r.random()*.31,.675+r.random()*.35,.73+r.random()*.27)
        if i%13==0:tint=V(.97,.60,.29)
        if lod==1 and (i%2 or i>74):continue
        if lod==2:continue
        steps=([.0,.171,.32,.47,.65,.80,.91,1.] if not lod else [0,.38,.73,1.])
        rows=[]
        if lod==1 and i==16:steps.insert(-1,.88)
        for u in steps:
            v=u*1.02
            center=start+out*reach*v**1.81+UP(angle+pi*.5)*lean*u*u+Z*(apex*sin(pi*.5*u)-drop*u**5.1)
            span=UP(a+twist*u)*width*(1-.82*u**4)
            ridge=UP(a+twist*u+.5*pi)*(.33*width)
            rows.append((center,span,ridge,.13*u+.75*u*u,1-u))
        ribbon(g,'flag',rows,tint,phase,fold=True)
    if lod<2:
        for i in range(12 if not lod else 4):
            a=i*2.4+.13;d=UP(a);side=UP(a+pi*.5)
            base=d*(.196+.024*sin(3*a))
            height=.445+.145*sin(4.7*i);reach=.252+.025*sin(1.1*i)
            rows=[]
            for t in ([0,.125,.25,.375,.5,.625,.75,.875,1] if not lod else [0,.35,.62,1.]):
                mid=base+Z*(height*sin(2.78*t))+d*reach*t**1.34+side*sin(pi*t)*.071
                rows.append((mid,side*.024*(1-.59*t**3),d*.005,t*.46,1-t))
            ribbon(g,'flag',rows,V(1.,.78,.42) if i%3==0 else V(.85,1,.75),.031+.084*(i%10),fold=True)
    # One yellow flag iris, grown from a separate stem rather than a floating decal.
    phase=.941;top=V(.332,-.186,.982)
    if lod<2:
        pipe(g,'stem',[V(.178,-.097,0),V(.202,-.121,.63),top],[.009,.007,.006],5 if not lod else 3,912,style='twig',phase=phase)
        for i in range(6):
            q=i*pi/3+.48;a=UP(q);b=UP(q+pi*.5);rows=[]
            for z in ([0,.25,.56,.82,1.] if not lod else [0,.5,1.]):
                if i%2:mid=top+a*(.094*z)+Z*(.041*sin(z*pi)-.053*z**3)
                else:mid=top+a*(.047*z**1.2)+Z*(.101*z)
                rows.append((mid,b*.033,Z*.009,.77,1-z))
            ribbon(g,'iris',rows,V(1.,.98,.94),phase,fold=not lod)
        if not lod:
            for j in range(3):
                q=j*2*pi/3+.4;d=UP(q)
                pipe(g,'stem',[top,top+Z*.044+d*.012,top+Z*.056+d*.021],[.005,.003,.004],3,21+j,style="twig",phase=phase)
    if lod==2:
        import bank_atlas
        bank_atlas.make(g)
    g.fit(1,1,1.6)
    for key,parts in g.meshes.items():
        for p,uv,f,n,c,w in parts:
            if key in ['stem','seed','iris']:
                w[:,0]=.76*np.minimum(1,np.maximum(0,(p[:,2]-.08)/.735))**1.75
            w[p[:,2]<.0001,0]=0
    g.export(dict(site='C1',assetId=g.asset,source='SK-29',collision='none',ground='root at origin; bank fit to local normal',wind='TEXCOORD_1 weight and phase; rigid terminal zone',material='MAT-17'))
if __name__=='__main__' and 'FLR2-05' in sys.argv:
    for lod in (0,1,2):reed(lod)
