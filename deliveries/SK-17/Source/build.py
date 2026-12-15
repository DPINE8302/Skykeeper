"""SK-17 | Golden grass & roots • Original parametric authoring and mesh export.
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
palette={k:('MAT-16',.87,1) for k in ('culm','ear','blade','sheaf')}
palette.update({k:('MAT-20',.82,0) for k in ('ridge','cork')})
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
        shift=(lo+hi)*.5;shift[2]=lo[2]
        for m in self.meshes.values():
            for v,uv,f,n,c,wind in m:
                v-=shift;v*=rat;n/=rat;n/=np.linalg.norm(n,axis=1)[:,None]
                wind[v[:,2]<z*.033,0]=0
        return rat
    def export(self,extras):
        name=f'{self.asset}_LOD{self.lod}'
        gl={'asset':{'version':'2.0','generator':'Fern • SK-17 / original C1 understorey'},'scene':0,'scenes':[{'nodes':[0]}],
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
def blade(g,mat,at,across,width,rows,light,weight,phase):
    """Ruled ribbon following an authored bend, not a flat billboard."""
    P=[];C=[];F=[];W=[];T=[]
    for j in range(rows+1):
        t=j/rows;p=at(t);span=unit(across(t))*width(t)*.5
        P.extend((p-span,p+span))
        T.extend(((0,1-t),(1,1-t)))
        C.extend((light*.936,light));W.extend((weight(t),weight(t)))
        if j<rows:
            a=2*j;F.extend([(a,a+1,a+3),(a,a+3,a+2)])
    g.block(mat,P,T,F,C,W,phase)
def cluster(lod):
    g=Build('FLR2-09',lod);rng=random.Random(127)
    # A common breeze from the glen, plus a local radial falloff.
    breeze=UP(.37)
    for k in range(10):
        a=k*2.39996323;r=sqrt((k+.5)/10)
        centre=UP(a)*r*.277
        phase=.16+.072*k
        hue=V(.92,.93,.85) if k%3 else V(.86,.98,.83)
        for j in range(6):
            q=a+j*2.39996
            b=centre+UP(q)*rng.uniform(.013,.094)
            h=.468+.236*(1-r*.55)+rng.uniform(-.136,.042)
            direction=unit(UP(a+rng.uniform(-1.06,1.06))*(.53+r*.23)+breeze*.762)
            dr=unit(direction+UP(q)*.51)
            reach=rng.uniform(.065,.167)*(.62+.57*r)
            curl=.034+rng.uniform(0,.029)
            span=V(-dr[1],dr[0],0)
            def tip(t):
                return b+Z*h*t+dr*(reach*t**2)+span*(sin(t*pi)*curl)
            def head(t):
                return tip(1)+dr*(.098*t+.089*t*t)*(.91+.12*cos(q))+Z*(.155*t-.157*t*t*(.76+.48*r))
            if lod and j in (1,5):continue
            tilt=UP(q*.15+.3)
            glow=hue*(.87+.125*cos(3*q))
            blade(g,'culm',tip,lambda t:unit(span*.61+tilt*.53),lambda t:.011*(1-.42*t)*(1.45 if lod else 1),2 if lod else 5,glow,lambda t:.51*t*t,phase)
            for f in range(1 if lod else 2):
                def wide(t):
                    d=unit(head(t+.01)-head(t-.01))
                    side=unit(np.cross(span,d));theta=.21+f*1.51+.61*sin(q)+t*.31
                    if lod:theta=.98+.17*cos(q)
                    return span*cos(theta)+side*sin(theta)
                blade(g,'ear',head,wide,lambda t:(.095 if lod else .076)*(1-.13*t),3 if lod else 5,V(1,.978,.87)*(.94+.057*cos(3*q)),lambda t:.51+.27*t,phase)
        for j in range(29):
            q=a+2.399963*j+rng.uniform(-.12,.1)
            b=centre+UP(q)*rng.uniform(.01,.158)
            rim=(j%4==3)
            if rim:b=UP(q)*rng.uniform(.317,.395)
            d=unit(UP(q)+breeze*.46)
            w=V(-d[1],d[0],0)
            edge=min(1,np.linalg.norm(b)*2.43)
            spread=rng.uniform(.138,.292)
            h=(.31+.29*(1-edge))*rng.uniform(.74,1.17)
            if rim: spread*=.43;h*=.53
            fall=rng.uniform(.019,.151)
            fall=min(fall,h*.82)
            twist=rng.uniform(-.93,1.39);width=rng.uniform(.018,.041)
            c=V(1,.91,.67) if j%7==0 else V(.84,1,.81) if j%3==0 else V(.97,.92,.82)
            tint=c*rng.uniform(.79,1.)
            if lod and j>=9:continue
            def path(t):
                return b+d*spread*t**1.32+Z*(h*(1-(1-t)**1.92)-fall*t**3)+w*(.043*sin(pi*t)*cos(q))
            def turn(t):
                deriv=unit(path(min(1,t+.01))-path(max(0,t-.01)))
                s=unit(w-deriv*np.dot(deriv,w))
                return s*cos(t*twist)+np.cross(s,deriv)*sin(t*twist)
            blade(g,'blade',path,turn,lambda t:width*(2.04 if lod else 1)*(.97+.18*sin(t*pi)-.83*t**3),3 if lod else (4 if rim else 6),tint,lambda t:.48*t**1.64,phase)
    # A narrow blade can pitch through the soil on the first sample. Fully seat its base.
    for m in g.meshes.values():
        for v,uv,f,n,c,w in m:v[w[:,0]==0,2]=0
    g.fit(1,1,.85)
    g.export(dict(site='C1',assetId=g.asset,source='SK-17',collision='none',ground='align +Y to slope',wind='UV1.x weight, UV1.y phase; culm/head attachment at .51',material='MAT-16'))
if __name__=='__main__' and 'FLR2-09' in sys.argv:
    for lod in (0,1):cluster(lod)
    import cane_atlas
    cane_atlas.make()
