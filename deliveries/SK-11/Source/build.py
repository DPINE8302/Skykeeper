"""SK-11 | Blackberry & pincushion • Original parametric authoring and mesh export.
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
palette={k:('MAT-17',.81,int(k!='cane')) for k in ('leaf','trio','panicle','bloom','berry','cane')}
palette.update({k:('MAT-19',.86,int(k=='tuft')) for k in ('mat','tuft','seta')})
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
        gl={'asset':{'version':'2.0','generator':'Fern • SK-11 / original C1 understorey'},'scene':0,'scenes':[{'nodes':[0]}],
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
            mat=dict(name=id+'_'+key,pbrMetallicRoughness=dict(baseColorTexture={'index':i},metallicFactor=0,roughnessFactor=rough),doubleSided=bool(alpha or (key in ("cane","seta") and self.lod==2)))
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
def tube(g,key,points,radii,sides,color=(1,1,1),ripple=0,wr=0,phase=.5,start_weight=0):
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
            uvs.append((phase+k/sides,1-v*3.4))
            colors.append(np.array(color))
            wt.append(mix(start_weight,wr,j/(len(points)-1)))
            if k<sides and j<len(points)-1:
                a1=j*(sides+1)+k;b1=a1+sides+1
                faces.extend([(a1,a1+1,b1+1),(a1,b1+1,b1)])
    g.block(key,pts,uvs,faces,colors,wt,phase,norm)
    # End faces as their own UV islands, unless at a tiny tapered, fully buried tip.
    for j in (0,len(points)-1):
        if radii[j]<.0025 or (j==0 and points[0][2]>.03):continue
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
def plate(g,key,org,along,span,tint,weight,tip,phase,fold=0,sag=0,up=None):
    # Petiole at v=1; bent centre yields lifted side folds. Wind is continuous at attachment.
    p=org;q=org+along;w=span*.5
    pts=[p-w,p+w,q+w,q-w];uv=[(0,1),(1,1),(1,0),(0,0)]
    wt=[weight,weight,tip,tip];fs=[(0,1,2),(2,3,0)]
    if fold or sag:
        n=unit(np.cross(w,along))
        pts.append(.5*(p+q)+n*fold+Z*sag);uv.append((.5,.5));wt.append(.5*(weight+tip))
        fs=[(j,(j+1)%4,4) for j in range(4)]
    g.block(key,pts,uv,fs,tint,wt,phase)
def cane_path(k,t):
    # crown, plan direction, reach, arc peak, tip fall, side bow
    x,y,a,w,h,d,b=[
    (-.40,-.02,3.48,.46,.54,.23,-.085),(-.41,.02,2.48,.46,.73,.24,.108),
    (-.27,-.11,-1.54,.32,.51,.22,-.092),(-.24,.01,0.58,.40,.91,.28,.122),
    (.04,-.03,-.91,.53,.60,.26,-.09),(.18,.14,2.2,.36,.76,.27,-.138),
    (.39,.08,.68,.52,.62,.31,.068),(.45,-.04,-.44,.51,.76,.34,.119),
    (.40,-.12,-1.7,.21,.38,.21,.06),(-.08,.055,3.36,.52,.68,.19,.048)][k]
    t=max(0,min(1,t))
    arc=h*sin(t*(pi*.5+acos((h-d)/h)))
    return V(x,y,.011)+Z*arc+UP(a)*w*(.22*t+.78*t*t)+UP(a+pi*.5)*b*(sin(pi*t)+.15*sin(tau*t+.7*k))
def sprig(g,p,a,s,tilt,k,j,motion,phase,light):
    L=g.lod
    f=UP(a);right=UP(a-pi*.5);u=unit(f+Z*tilt)
    tint=(V(.46,.62,.63)*(1-light)+V(.98,1,.79)*light)
    if L:
        S=s*(1.16 if L==1 else 1.68)
        if L==2:
            # Alternate upright and overhanging sprays; match clusters seen at player height.
            u=unit(f*.62+Z*(.74 if j in (1,7) else -.56))
            right=unit(right+Z*.24)
            if j==4:u=unit(f*.74+Z*(.45 if k%2==1 else -.41))
        plate(g,'trio' if L==1 else 'panicle',p,u*S,right*(S*(.93 if L==1 else .92)),tint,motion,motion+.26,phase,fold=.036 if L==1 else 0)
        return
    for h,(t,phi,length) in enumerate([(.03,-1.01,.51),(.06,1,.54),(.24,-.71,.59),(.265,.73,.61),(.335,0,.693)]):
        A=a+phi
        side=UP(A-pi*.5)
        vec=unit(UP(A)+Z*(tilt-.185+.095*sin(k*2.21+h*2.4+j)))
        d=vec*length*s
        spot=(.77+.05*h+.04*cos(j+h+k))*tint
        root=p+u*s*t
        w=motion+.14*t
        plate(g,'leaf',root,d,unit(side+Z*.24*sin(17*j+h))*length*s*.72,spot,w,w+.18,phase,fold=length*s*.114,sag=.006)
    tube(g,'cane',[p,p+u*s*.42],[.003,.0017],3,(.8,.88,.42),wr=motion+.059,phase=phase,start_weight=motion)
def cut(g,origin,d,width,weight,phase):
    j=unit(np.cross(d,Z));w=j*.007
    p=origin;r=origin+d
    g.block('cane',[p-w,p+w,r+w*.32,r-w*.32],[(0,1),(.75,1),(.75,0),(0,0)],[(0,1,2),(0,2,3)],(.8,.85,.53),[weight,weight,weight+.045,weight+.045],phase)
def bramble(lod):
    g=Build('FLR2-03',lod)
    rng=random.Random(59117)
    for k in range(10):
        p=lambda t:cane_path(k,t)
        n=[8,5,2][lod];path=[p(i/n) for i in range(n+1)]
        path[0][2]=0
        def p(t):
            j=min(n-1,int(t*n))
            return mix(path[j],path[j+1],t*n-j)
        phase=.16+.072*k
        if lod<2:
            tube(g,'cane',path,[.015-.0118*i/n for i in range(n+1)],4 if lod==0 else 3,(.73,.8,.74),.037,.32,phase)
        else:
            for i in range(n):
                d=path[i+1]-path[i]
                w=unit(np.cross(d,UP(.39*k)))*.013
                if abs(w[0])<.002:w=unit(np.cross(d,Y))*.013
                plate(g,'cane',path[i],d,w,(.61,.7,.69),i/n*.32,(i+1)/n*.32,phase)
        for j in range(12):
            # deterministic radial sequencing; no random layouts per reduction
            t=.15+j*.075+rng.uniform(-.012,.012)
            a=2.399963*j+1.15*k+rng.uniform(-.28,.28)
            l=rng.uniform(.231,.293)*(.83+.25*sin(pi*t))
            tilt=rng.uniform(-.12,.63)+.36*cos(2.493*j+3*k)-.30*max(0,t-.65)/.35
            light=min(1,.17+.83*p(t)[2]+rng.uniform(-.18,.21))
            if lod==2 and j not in (1,4,7,10):continue
            sprig(g,p(t),a,l,tilt,k,j,.32*t,phase,light)
            if lod==0 and j%3==1:
                # Maroon recurved spines; separate pointed tips.
                a+=1.55;v=UP(a);r=p(t)
                tube(g,'cane',[r,r+v*.019-Z*.004,r+v*.031-Z*.019],[.008,.005,.00048],3,(.98,.68,.71),wr=.32*t,phase=phase,start_weight=.32*t)
        # Pale stars on the sunward side; fruit nods from several older canes.
        for i in range(3):
            t=[.66,.85,1][i];b=p(t);weight=t*.32
            a=2.19*k+1.8*i+1.2;direction=UP(a)
            if lod==2 and i!=2:continue
            fruit=(i==0 and k%2==0) or (i==1 and k%3==1)
            reach=.101 if not fruit else .132
            pos=b+direction*reach+Z*(.077 if not fruit else .044)
            if lod==0:
                tube(g,'cane',[b,pos],[.004,.003],3,(.67,.88,.46),wr=weight+.042,phase=phase,start_weight=weight)
            else:
                if lod==1:cut(g,b,pos-b,.006,weight,phase)
                else:pos=b
            if not fruit:
                s=(.122+.023*sin(i+3*k))*(1.38 if lod==2 else 1)
                across=UP(a+pi/2)
                along=unit(Z*.82-direction)
                plate(g,'bloom',pos-.5*along*s,along*s,across*s,(1,.995,.98),weight+.03,weight+.07,phase,fold=-.011 if lod==0 else 0)
            else:
                s=.104
                for m in range(2 if lod==0 else 1):
                    plate(g,'berry',pos-Z*s, Z*s,UP(a+pi/2+pi/2*m)*s*.90,(.9,.84,.98),weight+.085,weight+.035,phase,fold=.014 if lod==0 else 0)
    # Ground-hugging runners break up the ten upright canes.
    for k in range(10):
        origin=cane_path(k,0);origin[2]=0;phase=.16+.072*k
        if lod==2:
            a=2.38*k
            plate(g,'panicle',origin,UP(a)*.177+Z*.40,UP(a-pi*.5)*.475,V(.55,.72,.62),0,.26,phase)
        if lod<2:
            for j in range(7 if lod==0 else 3):
                angle=k*1.1+j*2.4
                vec=UP(angle)*(.14+.16*abs(sin(k*1.3+j*1.5)))+Z*(.155+.192*abs(cos(k+j)))
                shade=.73+.26*sin(j+.22*k)**2
                tilt=UP(angle-pi*.5)
                plate(g,'trio' if lod==0 else 'panicle',origin,vec,tilt*(.235 if lod==0 else .368),V(.72,.94,.79)*shade,0,.26,phase,fold=.028 if lod==0 else 0)
    # All original roots flattened to a common rest plane before dimensional fit.
    for parts in g.meshes.values():
        for v,uv,f,n,c,w in parts:
            v[(v[:,2]<.03)&(w[:,0]==0),2]=0
            if lod==2:
                v[(v[:,2]<.024)&(w[:,0]>0),2]=.024
    g.fit(2,1,1)
    g.export(dict(site='C1',assetId=g.asset,source='SK-11',collision='none',ground='align local +Y to surface normal; rest root plane 0 m',wind='UV1.x response / UV1.y phase',material='MAT-17'))
if __name__=='__main__' and 'FLR2-03' in sys.argv:
    for i in (0,1):bramble(i)
    # The optional hand-shaped foliage reduction is retained in bramble(2) for comparison.
    # The release uses a higher-fidelity per-cane projection generated directly from LOD0.
    import cane_atlas
    cane_atlas.make()
# Pincushion • a continuous colony over damp, deeply creased hummocks.
# The downhill side is −Y in authoring space (+Z in the delivery).
def bed(t,a):
    b=1+.092*cos(4*a-.51)+.045*cos(9*a+.9)+.048*sin(7*a+3.7)+.013*sin(17*a)
    x=t*cos(a)*b;y=t*sin(a)*b
    def lobe(u,v,r):
        return exp(-((x-u)**2+(y-v)**2)/(r*r))
    mound=.061*lobe(-.32,.17,.36)+.048*lobe(.28,.42,.28)+.062*lobe(.49,-.13,.26)+.033*lobe(-.15,-.44,.34)+.026*lobe(-.74,-.22,.22)+.026*lobe(.16,-.55,.19)
    z=.044*max(0,1-t*t)**.48+mound*min(1,4*(1-t))
    z+=.0035*(sin(9*x+8*y)+.75*sin(-10*x+16*y)+sin(19*x-3*y))*min(1,6*(1-t))
    return V(x*.274,y*.23,z)
def colour(v):
    x,y,z=v
    warmth=.5+sin(x*43+y*11+cos(42*y))*.32+.14*sin(y*23)
    k=min(1,max(.13,.20+8.7*z))
    return k*mix(V(.43,.71,.71),V(.98,.91,.58),warmth)
def moss(lod):
    g=Build('FLR2-04',lod)
    rng=random.Random(1542)
    m=(40,19,14)[lod];r=(13,7,4)[lod]
    pts=[bed(0,0)]
    fs=[]
    for i in range(r):
        for j in range(m):
            a=tau*j/m
            pts.append(bed((i+1)/r,a))
            a=1+i*m+j;b=1+i*m+(j+1)%m
            if i==0:fs.append((0,a,b))
            else:fs.extend([(a-m,a,b),(b,b-m,a-m)])
    def flat(v):return tuple(v[:2]*V(2.95,2.95)+.5)
    g.block('mat',pts,[flat(v) for v in pts],fs,[colour(v) for v in pts],0,.6)
    # Close the underside at ground level as a second hard UV island.
    base=[O]+pts[-m:]
    g.block('mat',base,[flat(v) for v in base],[(0,1+(j+1)%m,1+j) for j in range(m)],(.24,.37,.25),0,.6)
    # Feather shoots spread in little fans, with the larger ones trailing downslope.
    for i in range((493,182,16)[lod]):
        a=i*2.3999632
        t=sqrt(rng.uniform(.001,.99))
        p=bed(t,a)
        slope=UP(a)*t*.49-Y*(.23+.26*t)
        h=rng.uniform(.018,.032)*(1.0 if lod==0 else 1.12 if lod==1 else 1.49)
        org=p-Z*min(.009,p[2]*.68)
        f=unit(slope+Z+UP(rng.uniform(0,tau))*.35)
        tip=(.19 if lod==0 else .13 if lod==1 else .08)
        phase=.5+.45*sin(p[0]*25+p[1]*17)
        shade=colour(p)*1.24+V(.18,.13,.029)
        shade*=rng.uniform(.72,1.04)
        for k in range(2 if lod==0 else 1):
            span=UP(a+.79+k*pi*.5)*h*(1.64 if lod==0 else 2.01 if lod==1 else 2.12)
            plate(g,'tuft',org,f*h,span,shade,0,tip,phase,fold=h*.15 if lod==0 and i<100 else 0)
    # Fertile amber sporophytes in two irregular colonies.
    for i in range((18,8,4)[lod]):
        j=i%3
        t=[.39,.6,.33][j]+rng.uniform(-.092,.092)
        a=[2.59,-.32,-1.72][j]+rng.uniform(-.49,.49)
        p=bed(t,a);d=UP(a+.25+rng.uniform(-.51,.73))
        b=p-Z*min(.011,.5*p[2]);phase=.5+.45*sin(p[0]*25+p[1]*17)
        h=rng.uniform(.036,.067)
        q=p+Z*h+d*.016
        tip=q+Z*.003+d*.010
        count=4 if lod==0 else 3
        if lod==0:
            tube(g,'seta',[b,mix(b,q,.52)-d*.007,q],[.0015,.00113,.001],count,(.84,.57,.42),wr=.19,phase=phase)
            tube(g,'seta',[q-Z*.001,q+Z*.003+d*.0028,tip,tip-Z*.002+d*.005],[.0015,.004,.0032,.00086],count,(1,.98,.87),wr=.215,phase=phase,start_weight=.19)
        elif lod==2:
            w=UP(a+pi*.5)
            plate(g,'seta',b,q-b,w*.0025,(.8,.7,.5),0,.19,phase)
            plate(g,'seta',q,tip-q+d*.004,w*.007,(1,.98,.78),.19,.215,phase)
        else:
            tube(g,'seta',[b,q,tip+d*.004],[.0013,.0029,.002],count,(.99,.77,.66),wr=.215,phase=phase)
    g.fit(.60,.50,.15)
    g.export(dict(site='C1',assetId=g.asset,source='SK-11',collision='none',ground='align local +Y to slope normal, +Z downhill',wind='UV1.x response / UV1.y phase; bed does not bend',material='MAT-19'))
if __name__=='__main__' and 'FLR2-04' in sys.argv:
    for i in range(3):moss(i)
