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
# Measured profile in authoring metres, x/y half-width and top line height.
# Curves are authored individually; forks start inside their parent root.
traces=[
[(-.29,.87,.203,.272),(-.24,.54,.274,.404),(-.28,.24,.235,.333),(-.08,-.06,.174,.266),(.34,-.18,.145,.193),(.65,-.41,.09,.106),(.81,-.68,.066,.071),(1.10,-.78,.037,.042),(1.41,-.86,.012,.013)],
[(-.34,.63,.205,.261),(-.54,.34,.205,.319),(-.78,.18,.162,.219),(-.9,-.11,.146,.154),(-1.18,-.32,.081,.096),(-1.28,-.64,.039,.063),(-1.47,-.85,.012,.014)],
[(-.26,.62,.142,.236),(.08,.47,.163,.247),(.49,.54,.127,.174),(.77,.42,.147,.185),(1.04,.22,.106,.161),(1.26,.19,.071,.075),(1.48,-.07,.012,.015)],
[(-.28,.37,.164,.285),(-.41,-.03,.178,.257),(-.27,-.33,.135,.177),(-.38,-.63,.085,.121),(-.65,-.84,.048,.068),(-.73,-1.05,.009,.013)],
[(.03,.46,.116,.188),(.14,.18,.132,.184),(.47,.09,.092,.125),(.72,-.09,.074,.099),(1.08,-.18,.055,.059),(1.31,-.45,.042,.054),(1.55,-.58,.009,.016)],
# Secondary buttresses.
[(-.42,.47,.139,.216),(-.79,.48,.126,.182),(-1.11,.31,.104,.123),(-1.34,.38,.062,.085),(-1.56,.22,.008,.013)],
[(-.33,-.24,.115,.144),(-.03,-.42,.076,.132),(.10,-.66,.061,.08),(.35,-.85,.042,.062),(.51,-1.02,.007,.012)],
[(.63,.49,.09,.141),(.79,.67,.084,.124),(1.01,.74,.056,.058),(1.34,.69,.009,.012)],
[(-.82,.13,.098,.142),(-.71,-.15,.092,.118),(-.77,-.45,.061,.073),(-.64,-.59,.042,.061),(-.69,-.78,.008,.011)],
[(-.31,.77,.12,.157),(-.72,.75,.093,.118),(-1.01,.64,.051,.092),(-1.36,.73,.012,.013)],
[(.54,-.29,.078,.106),(.43,-.59,.07,.098),(.61,-.83,.053,.056),(.85,-.89,.008,.013)],
[(.15,.52,.087,.134),(.32,.78,.066,.083),(.67,.85,.011,.014)],
[(.66,.403,.086,.119),(.80,.21,.053,.082),(.92,-.068,.032,.048),(.81,-.22,.013,.019)],
[(.17,-.14,.067,.093),(.22,-.36,.054,.064),(.137,-.622,.024,.041),(.26,-.83,.007,.013)],
# Feeder threads and crossing forks.
[(-1.162,-.304,.042,.065),(-1.4,-.24,.022,.028),(-1.54,-.14,.005,.009)],
[(.93,-.73,.043,.051),(1.12,-.56,.039,.04),(1.34,-.62,.009,.01)],
[(-.47,-.73,.039,.04),(-.35,-.90,.037,.052),(-.18,-1.07,.007,.012)],
[(-.81,.47,.05,.068),(-.68,.67,.042,.05),(-.83,.94,.008,.012)],
[(.83,-.14,.047,.051),(.88,-.36,.026,.063),(.79,-.49,.009,.016)],
[(.49,.536,.056,.081),(.55,.34,.043,.073),(.439,.2,.034,.044),(.55,.039,.009,.012)],
[(-1.067,.304,.051,.110),(-1.31,.139,.03,.04),(-1.51,.05,.009,.011)],
[(-.85,-.18,.062,.092),(-.99,-.46,.037,.059),(-.89,-.68,.016,.034),(-.98,-.88,.005,.009)],
[(1.2,.21,.048,.059),(1.38,.4,.024,.035),(1.53,.44,.008,.01)],
[(.82,.69,.042,.064),(.96,.91,.008,.01)],
[(.01,-.41,.046,.054),(-.15,-.64,.033,.044),(-.09,-.84,.016,.022),(-.24,-.96,.005,.01)]]
def sample(track,t):
    q=min(1,max(0,t))*(len(track)-1)
    i=min(int(q),len(track)-2);s=q-i
    a,b,c,d=[np.array(track[min(len(track)-1,max(0,j))]) for j in (i-1,i,i+1,i+2)]
    return b+.5*s*((c-a)+s*(2*a-5*b+4*c-d+s*(3*b-a-3*c+d)))
def burrow(g,k,N,S):
    track=traces[k];pts=[];uv=[];faces=[];colors=[];normals=[];rings=[]
    p=np.array([sample(track,j/N) for j in range(N+1)])
    centers=np.column_stack([p[:,:2],np.zeros(N+1)])
    s=0;phase=.02+k*.037
    for i,(x,y,width,h) in enumerate(p):
        t=i/N;base=centers[i]
        d=unit(centers[min(i+1,N)]-centers[max(0,i-1)])
        cross=np.cross(Z,d)
        # Keep the inside bend from folding through itself.
        if i>0 and i<N:
            a=unit(base-centers[i-1]);b=unit(centers[i+1]-base)
            bend=np.linalg.norm(a-b)
            turn=.76*min(np.linalg.norm(base-centers[i-1]),np.linalg.norm(centers[i+1]-base))/max(.0001,bend)
            width=min(width,turn)
        if i:s+=np.linalg.norm(base-centers[i-1])
        width*=1 if g.lod==0 else 1.095 if g.lod==1 else 1.38
        if g.lod==2:h*=1.10
        ring=[]
        for j in range(S+1):
            a=tau*j/S-pi*.5
            fin=.102*sin(5*a+s*1.13+k)+.062*cos(3*a-s*2)+.049*sin(7*a+s*.46)
            lateral=(1+fin)*cos(a)*width
            height=pow(max(0,.5+.5*sin(a)),1.19)*h*(1+fin*.84)
            if S==3:
                lateral=[-width,0,width,-width][j]
                height=[0,h,0,0][j]
                # Reverse profile order to match the other rings.
                lateral=-lateral
            shift=(height/max(.002,h))**1.2*width*.32*sin(k*1.7+s*2.9)
            # Roots bridge small depressions where the old feeder has been exposed.
            # Keep heel and toe in the ground rather than floating at the tips.
            lift=0
            if k in (2,5,6,8,10,13,16,21) and .18<t<.82:
                lift=min(.061,h*.54)*sin(pi*(t-.18)/.64)**2
            point=base+cross*(lateral+shift)+Z*(height+lift)
            pts.append(point);ring.append(point)
            side=cos(a) if S!=3 else [1,0,-1,1][j];nz=sin(a) if S!=3 else [-.05,1,-.05,-.05][j]
            normals.append(unit(cross*side+Z*nz+d*.084))
            value=.275+.716*min(1,height/max(.02,h)*1.34)+.093*cos(a*4+s*5.2)+.049*sin(6*a+1.8*s-k)
            colors.append(V(.93,.88,.832)*(value*(.87+.123*cos(k*1.18))))
            uv.append((phase+j/S,1-s*.615-.04*cos(3*a+phase)+k*.155))
            if j<S and i<N:
                a0=i*(S+1)+j;b0=a0+S+1
                faces.extend([(a0,a0+1,b0+1),(a0,b0+1,b0)])
        rings.append(ring[:-1])
    g.block('ridge',pts,uv,faces,colors,0,phase,normals)
    for j in (0,N):
        final=rings[j] if j else rings[j][::-1]
        uv=[(.5+.46*cos(tau*z/S),.5+.46*sin(tau*z/S)) for z in range(S)]
        if g.lod==0:
            cap=np.mean(final,axis=0)
            g.block('cork',final+[cap],uv+[(.5,.5)],[(j,(j+1)%S,S) for j in range(S)],(.59,.51,.46),0,phase)
        else:
            g.block('cork',final,uv,[(0,z,z+1) for z in range(1,S-1)],(.59,.51,.46),0,phase)

def scar(g,center,normal,longaxis,radii,sides,seed):
    # An irregular callus lip with a recessed heartwood break.
    z=unit(np.array(normal));x=unit(np.array(longaxis)-z*np.dot(longaxis,z));y=np.cross(z,x)
    c=V(*center);r,s,h=radii
    profiles=[(.89,-1.22),(1,-.34),(.83,.17),(.61,.37),(.49,.235),(.423,.14)]
    if g.lod==1:profiles=[profiles[0],profiles[2],profiles[-1]]
    pts=[];uv=[];colors=[];faces=[]
    for j,(w,t) in enumerate(profiles):
        for k in range(sides+1):
            a=k*tau/sides
            drift=(1+.13*sin(3*a+seed)+.093*sin(5*a-.86*seed))
            P=c+x*(r*w*drift*cos(a)+r*.08*t)+y*(s*w*drift*sin(a)+s*.11*t)+z*(t+.12*cos(a+seed)+.08*sin(2*a-seed))*h
            pts.append(P);uv.append((k/sides,.8-.3*t))
            colors.append(V(.92,.82,.72)*(.53+.47*sin(pi*j/(len(profiles)-1))))
            if k<sides and j+1<len(profiles):
                A=j*(sides+1)+k;B=A+sides+1
                faces.extend([(A,A+1,B+1),(A,B+1,B)])
    g.block('ridge',pts,uv,faces,colors,0,.6)
    # Recess and radial UVs. The buried base closes separately.
    for side in [0,1]:
        p=pts[-sides-1:-1] if side else list(reversed(pts[:sides]))
        uv=[(.5+.483*cos(i*tau/sides),.5+.483*sin(i*tau/sides)) for i in range(sides)]+[(.5,.5)]
        center=np.mean(p,axis=0)-z*.13*h
        g.block('cork',p+[center],uv,[(i,(i+1)%sides,sides) for i in range(sides)],(.84,.72,.55) if side else (.4,.39,.3),0,.6)

def mat(lod):
    g=Build('FLR2-12',lod)
    if lod==0:
        for i in range(len(traces)):
            if i<5:burrow(g,i,18,10)
            elif i<14:burrow(g,i,11,7)
            else:burrow(g,i,7,5)
    elif lod==1:
        for i in range(11):
            if i<5:burrow(g,i,10,6)
            else:burrow(g,i,6,4)
    else:
        for i in range(5):burrow(g,i,5,3)
    if lod<2:
        scar(g,(-.255,.568,.336),(.22,-.37,1),(-.19,-1,.12),(.175,.121,.117),13 if lod==0 else 6,32)
    if lod==0:
        scar(g,(-.765,.146,.179),(-.32,-.51,1),(-.66,-1,.07),(.101,.065,.081),11,41)
        scar(g,(.42,-.233,.151),(.51,-.36,1),(1,-.52,-.21),(.094,.072,.075),10,62)
        scar(g,(.827,.359,.167),(.42,-.51,1),(.88,-.53,-.16),(.126,.079,.066),12,75)
        scar(g,(-.302,-.287,.16),(.27,-.55,1),(-.02,-1,-.21),(.117,.084,.074),10,78)
    g.fit(3,2,.4)
    g.export(dict(site='C1',assetId=g.asset,source='SK-17',collision='none',ground='align +Y to slope normal, tips downslope +Z; path exclusion',wind='rigid, UV1.x = 0',material='MAT-20'))
if __name__=='__main__' and 'FLR2-12' in sys.argv:
    for lod in range(3):mat(lod)
