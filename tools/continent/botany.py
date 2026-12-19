"""Fine branching for the First Light trees, derived from each individual crown."""
import cv2,hashlib
from first_light import read_part,FL
from pack import np,DT,write,ROOT

def print_leaf():
    # Optical density, tint, vein depth and midrib slope. The atlas repeats
    # no world positions, and only the shoot profiles are shared.
    im=np.zeros((1024,1024,4),np.uint8)
    for tile in range(4):
        a=im[(tile//2)*512:(tile//2+1)*512,(tile%2)*512:(tile%2+1)*512]
        rng=np.random.default_rng(1468+tile)
        def line(p,q,w,c):cv2.line(a,tuple(np.rint(p).astype(int)),tuple(np.rint(q).astype(int)),c,w,cv2.LINE_AA)
        def shape(x,y,l,rad,theta,dye):
            axis=np.array([np.sin(theta),np.cos(theta)])
            side=np.array([axis[1],-axis[0]])
            start=np.array([x,y]);tip=start+l*axis
            half=start+.41*l*axis
            for k in (-1,1):
                outline=[start]
                bend=rng.uniform(-.5,.5)
                for t in np.linspace(.06,.96,17):
                    size=rad*np.sin(t*np.pi)**(.67 if tile!=1 else .95)*(1.26-.5*t)
                    outline.append(start+axis*l*t+side*size*(k+bend*(t-.5)))
                outline.append(tip)
                c=int(np.clip(dye+k*15,40,255))
                cv2.fillPoly(a,[np.rint(outline).astype('i')],(c,162 if k==1 else 96,int(106+43*k),255),cv2.LINE_AA)
                if tile!=1:
                    for j in (.2,.4,.55):
                        line(start+j*l*axis,start+(j+.21)*l*axis+.68*k*rad*side,1,(min(255,c+28),126,132,255))
            line(start,tip-axis*.17*l,2 if rad>10 else 1,(min(254,c+30),126,123,255))
        line([252,8],[258,361],5,(98,128,127,255))
        if tile==1:
            for j in range(11):
                for k in [-1,1]:
                    v=j*29+26;dx=(158-10*j)*k;dy=112
                    u=256+dx
                    line([256,v],[u,v+dy],3,(98,128,127,255))
                    for i in range(12):
                        h=i/12
                        for g in [-1,1]:
                            shape(256+dx*h,v+dy*h,rng.uniform(40,85),rng.uniform(3,8),k*np.arctan(abs(dx)/dy)+.52*g,rng.integers(113,228))
            shape(256,345,137,12,-.16,235)
        else:
            for i,(k,v,w,t) in enumerate([(-1,58,153,1.23),(1,85,155,1.32),(-1,167,154,1.14),(1,203,133,.93),(-1,266,90,.84),(1,325,73,.68)]):
                tip=256+k*w,v+96
                line([256,v],tip,4,(104,128,127,255))
                for n,h in enumerate((.29,.63,.94)):
                    theta=t*k+(-.74 if n==0 else .58 if n==1 else -.19)*k+rng.uniform(-.27,.27)
                    length=rng.uniform(72,124) if n!=2 else rng.uniform(78,103)
                    rad=length*(.16 if tile==2 else rng.uniform(.26,.414))
                    shape(256+h*k*w,v+h*96,length,rad,theta,rng.integers(115,220))
            shape(258,315,156,37 if tile!=2 else 24,-.28,232)
    im.tofile(ROOT/'shoots.rgba')

def shoots(name):
    src,ix=read_part(FL/'Library'/'Models'/(name+'.bin'))
    tri=ix.reshape(-1,3);tri=tri[src['t'][tri[:,0],3]==4]
    p=src['p'][tri]
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    area=np.linalg.norm(cross,axis=1)*.5
    if not area.sum():return
    rng=np.random.default_rng(int(hashlib.sha1(name.encode()).hexdigest()[:8],16))
    # Follow the outer volume of the authored leaf masses. Large horizontal
    # blades receive several sprays along their edges. Keep the interior dark.
    size={'OrchardGold':.41,'SunOlive':.54,'RibbonFig':.52,'OldListener':.88,'RainWillow':.54,'SunCypress':.48,'CrownFir':.61,'PineDrift':.39}.get(name,.74)
    n=int(np.clip(7*area.sum()/size**2,370,7500))
    idx=rng.choice(len(area),n,p=area/area.sum())
    group=tri[idx];abc=rng.dirichlet([.66]*3,n)
    roots=(src['p'][group]*abc[:,:,None]).sum(axis=1)
    def unit(v):return v/np.maximum(1e-6,np.linalg.norm(v,axis=1)[:,None])
    normal=unit(np.mean(src['n'][group],axis=1))
    vertical=np.clip(roots[:,1]/p[:,:,1].max(),0,1)
    radial=unit(roots-np.array([0,.61*p[:,:,1].max(),0]))
    normal*=np.sign(np.einsum('ij,ij->i',normal,radial)+.045)[:,None]
    arc=rng.normal(0,.5,size=(n,3))
    direction=unit(normal*.69+radial*.55+arc+[0,-.41 if name=='RainWillow' else .21,0])
    span=unit(np.cross(direction,unit(rng.normal(0,1,(n,3))+[0,1,0])))
    face=unit(np.cross(span,direction))
    face[face[:,1]<0]*=-1
    w=size*rng.uniform(.71,1.24,(n,1))
    green=src['t'][group[:,0],:3].astype('f')
    green=np.minimum(green,[168,180,112]) if name not in ['CrownFir','PineDrift','PetalCrown'] else green
    if name=='OrchardGold':green[:]=[101,132,39]
    tint=np.clip(green*rng.uniform(.84,1.17,(n,1))+[1,5,1],15,251)
    tile=rng.choice([0,3],n)
    if name in ['CrownFir','PineDrift','Cloudpine','SunCypress','ValleyPine','GalePine']:tile[:]=1
    if name in ['SunOlive','RainWillow','RibbonFig','KneeCypress']:tile[:]=2
    v=np.zeros((n,4),DT)
    for j,(x,y) in enumerate([(0,0),(1,0),(1,1),(0,1)]):
        v['p'][:,j]=roots+((x-.5)*span+(y-.42)*direction)*w
        v['n'][:,j,:3]=np.round(unit(face*.49+normal*.5+radial*.32+[0,.51,0])*127)
        v['n'][:,j,3]=127
        v['uv'][:,j,0]=.5*((tile%2)+.005+.99*x)
        v['uv'][:,j,1]=.5*((tile//2)+.005+.99*y)
        v['color'][:,j,:3]=np.clip(tint*(.76+.28*y),0,255)
        v['color'][:,j,3]=np.clip(115+vertical*123+20*y,0,255)
        v['pbr'][:,j]=[254,0,174,0]
    ix=(np.arange(n,dtype='u4')[:,None]*4+np.array([0,1,2,2,3,0],dtype='u4')).ravel()
    write('Twig-'+name,v.ravel(),ix,np.empty(0,'u4'))

if __name__=='__main__':
    from world import profiles
    print_leaf()
    for name,info in profiles.items():
        if info['Category']=='Tree':shoots(name)
