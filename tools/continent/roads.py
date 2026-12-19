"""Survey-aligned walking network. Road surfaces live in the terrain shader.
Raised walks have their own continuous deck and a load path to the valley floor."""
from houses import *
import cv2
from scipy.ndimage import gaussian_filter1d
mask=np.zeros((4608,8192),dtype='u1')
links={}
def pixel(x,z):return int(round(x+4095.5)),int(round(z+2303.5))
def road(points,width=4,amount=225):
    p=np.array([pixel(x,z)for x,z in points],np.int32)
    cv2.polylines(mask,[p],False,amount,width,cv2.LINE_AA)
    for i,(x,z) in enumerate(points):
        if not i:continue
        a,b=points[i-1];n=max(1,round(hypot(x-a,z-b)/3))
        for j in range(n):clear.append(vec(a+(x-a)*j/n,0,b+(z-b)*j/n))
def plaza(x,z,r):
    cv2.circle(mask,pixel(x,z),r,255,-1,cv2.LINE_AA)
    for u in range(-r,r+1,4):
        for v in range(-r,r+1,4):
            if u*u+v*v<=r*r:clear.append(vec(x+u,0,z+v))
def district(f,x,y,z,radius=120,site=''):
    solid=f.save()
    if f.polys:place(f.name,f.name,site,f.name,(x,y,z),radius=radius,solid=solid,static=True)
def trail_pass():
    for path in json.load(open('terrain/trails.json'))['trails']:
        a=path['id'];p=[(q['x'],q['z'])for q in path['points']]
        road(p,7 if a.startswith('K') else 3,240 if a.startswith(('K','B')) else 177)
        links[a]=[point(x,z) for x,z in p]
    for id,p in sites.items():
        x,y,z=pt(id)
        plaza(x,z,{'L':10,'B':13,'M':12,'C':8,'S':11,'K':18,'R':7}[id[0]])
    for b in plans.values():
        x,y,z,yaw=real(b['id']);a,_,c=pt(b['site'])
        if b['id']=='M-11':a,c=1285,-1048
        xx,zz=pos(x,z,yaw,0,-5)
        road([(x,z),(xx,zz),(a,c)],8 if b['id'] in marks else 3)
    for key in ['L4','B3','S4','M3','K4','L3','B4','C5','R4','K1','K2','K3']:
        x,_,z=pt(key);plaza(x,z,21 if key[0]=='K' else 16 if key!='C5' else 10)
    for key in ['B-01','S-01','M-01','K-01','R-01','C-09','L-01']:
        p=entries[key];x,y,z=anchor(p['p'])
        w,h={'B-01':(18,23),'K-01':(49,49),'M-01':(23,23),'S-01':(29,29),'L-01':(19,14)}.get(key,(19,19))
        plaza(x,z,w)
    for a,b in [('L1','L3'),('B3','B5'),('M1','M5'),('S2','S5'),('C1','C3')]:
        x,y,z=pt(a);u,v,w=pt(b);road([(x,z),(u,w)],3,189)
def finish():
    cv2.GaussianBlur(mask,(3,3),.49).tofile(ROOT/'stones.r8')
    (ROOT/'links.json').write_text(json.dumps(dict(paths=[dict(id=k,points=[vec(*p)for p in path]) for k,path in links.items()])))
def resample(points,span=2.25):
    p=[points[0]]
    for a,b in zip(points[:-1],points[1:]):
        a,b=np.array(a),np.array(b)
        n=max(1,ceil(np.linalg.norm((b-a)[[0,2]])/span))
        p.extend(a+(b-a)*i/n for i in range(1,n+1))
    return np.array(p,float)
def raised(name,control,width=4,wooden=False,stairs=False,buried=False,covered=False,rail=True):
    p=resample(control,2.45)
    if not buried:
        # Allow a gentle approach even where the surveyed land rises or bends.
        for i,(x,y,z) in enumerate(p):
            p[i,1]=max(y,height(x,z)+.145)
        for r in (range(1,len(p)),range(len(p)-2,-1,-1)):
            for i in r:
                j=i-r.step
                p[i,1]=max(p[i,1],p[j,1]-np.linalg.norm((p[i]-p[j])[[0,2]])*(.53 if stairs else .29))
        if not stairs:p[:,1]=gaussian_filter1d(p[:,1],1)
    links[name]=p.tolist()
    road(p[:,[0,2]],max(3,int(width)))
    for offset in np.arange(2.0,width/2+.1,2.):
        for sign in (-1,1):
            for i in range(0,len(p)-1):
                x,y,z=p[i];dx,_,dz=p[i+1]-p[i];d=hypot(dx,dz)
                clear.append(vec(x+dz/d*offset*sign,0,z-dx/d*offset*sign))
    x0,y0,z0=p[len(p)//2];p-=p[len(p)//2].copy()
    f=Fabric(name)
    d=np.diff(p[:,[0,2]],axis=0);d/=np.linalg.norm(d,axis=1)[:,None]
    side=np.vstack([d[0],d[1:]+d[:-1],d[-1]])[:,::-1]*[1,-1]
    side/=np.linalg.norm(side,axis=1)[:,None]
    def along(i,u,h=0):
        x,y,z=p[i];r,t=side[i]
        return x+u*r,y+h,z+u*t
    s=width/2;material=cedar if wooden else ash
    for i in range(len(p)-1):
        a,b=p[i],p[i+1]
        x,y,z=a;dy=b[1]-y;dx=b[0]-x;dz=b[2]-z;angle=degrees(atan2(dx,dz))
        thickness=.24 if wooden else .54
        top=[along(i,-s),along(i+1,-s),along(i+1,s),along(i,s)]
        bottom=[(u,v-thickness,w)for u,v,w in top]
        f.plate(top,bottom,tone(material,f.rng.uniform(.89,1.02)),True)
        if stairs and abs(dy)>.22:
            n=ceil(abs(dy)/.194)
            for j in range(n):
                t=(j+.5)/n
                f.box(x+dx*t,y+dy*t-.019,z+dz*t,width-.24,.178,hypot(dx,dz)/n+.05,milk,False,angle)
        elif wooden:
            for j in range(6):
                f.beam((x+dx*j/6,y+dy*j/6+.018,z+dz*j/6),(x+dx*(j+.96)/6,y+dy*(j+.96)/6+.018,z+dz*(j+.96)/6),width,.042,tone(wood,f.rng.uniform(.89,1.42)))
        if covered:
            # Hollow barrel vault. Individual ribs stand in front of a continuous shell.
            def arc(k,t):
                return along(k,(s+.3)*cos(t),2.68+(s+.3)*sin(t))
            for t in [-1,1]:
                f.face([along(i,s*t,-1),along(i+1,s*t,-1),arc(i+1,pi if t<0 else 0),arc(i,pi if t<0 else 0)],basalt,True)
            for j in range(12):
                r=j*pi/12;a1=(j+1)*pi/12
                f.face([arc(i,r),arc(i,a1),arc(i+1,a1),arc(i+1,r)],tone(basalt,.8+.12*sin(j)),True)
            if i%5==0:
                f.frame(x,y,z,angle)
                f.arc(0,2.66,0,s-.18,.52,.6,sand,17)
                for j in [1,-1]:f.pillar(j*(s-.03),-.16,0,3.04,.27)
                f.lamp((s-.56)*(1 if i%10 else -1),1.63,0,1.08)
                f.frame()
        if not buried:
            level=height(x+x0,z+z0)-y0
            if y-level>.41 and i%5==0:
                length=y-level+1.5
                for t in [-1,1]:
                    u,_,v=along(i,t*(s-.56))
                    w=1.18 if not wooden else .52
                    foot=height(u+x0,v+z0)-y0-1.8
                    f.box(u,(y+foot)/2,v,w,y-foot,w,sand if not wooden else oak,True,angle)
                    f.box(u,y-.69,v,w+.38,.43,w+.38,milk if not wooden else wood,False,angle)
                f.box(x,y-1,z,width,.56,1.23,material,True,angle)
            if i%5==0 and i+5<len(p) and not wooden and y-level>4:
                u,v,w=p[i+5];l=hypot(x-u,z-w);turn=degrees(atan2(dx,dz))
                f.frame((u+x)/2,(y+v)/2,(w+z)/2,turn+90)
                for t in [-1,1]:f.arc(0,-l*.45-.79,t*(s-.52),l*.45,.68,1.18,ash,15)
                f.frame()
        if rail and i>0 and i<len(p)-2:
            for t in [-1,1]:
                u=s*t
                f.beam(along(i,u,.9),along(i+1,u,.9),.16,.17,wood if wooden else milk,True)
                f.beam(along(i,u,.15),along(i+1,u,.15),.24,.29,oak if wooden else sand,True)
                xa,ya,za=along(i,u)
                f.box(xa,ya+.5,za,.29,1.06,.29,oak if wooden else milk,True,angle)
                if i%11==2 and t==1:f.lamp(xa,ya+1.04,za,.86)
    district(f,x0,y0,z0,max(np.linalg.norm(p,axis=1))+4,name.split('-')[0])
def foundation(id):
    # The cliff-facing architectural datum is independent of ground altitude.
    q=entries[id];x,y,z=anchor(q['p']);yaw=q['yaw']
    if id in plans:
        b=plans[id];x,z=b['centre'];y=b['y'];w=b['width']+.36;d=b['depth']+.36
    else:w,d=24,14
    if id in ('C-09','L-01'):return
    if id in marks:
        x,y,z=anchor(q['p']);s=q['scale']['x']
        w,d,h,v={'L-01':(34,46,.18,-8),'B-01':(55,61,.09,-19.5),'S-01':(36.6,36.6,3.86,0),
                 'K-01':(61,56,.09,2),'M-01':(22,21,.09,-1.7),'C-09':(19,16,.16,1.9),'R-01':(26,30,1.6,7)}[id]
        w*=s;d*=s;x,z=pos(x,z,yaw,0,v*s);y-=h*s
    low=min(height(*pos(x,z,yaw,k*w,j*d)) for k in [-.5,0,.5] for j in [-.5,0,.5])
    if low>=y-.36 and id not in marks:return
    f=Fabric('Base-'+id);delta=max(1.3,y-low+1)
    f.box(0,-delta*.5-.02,0,w,delta,d,basalt)
    for i in range(min(7,ceil(delta/.54))):
        f.box(0,-.30-i*.54,0,w+.07,.516,d+.07,tone(sand,.93-.04*i))
    for u in [-1,1]:
        for t in [-1,1]:f.box(u*(w*.5-.22),-delta/2,t*(d*.5-.22),1,delta,.94,sand)
    district(f,x,y,z,max(w,d),q['site'])
    places[-1]['yaw']=yaw
def build_roads():
    trail_pass()
    for q in places.copy():
        if q['id'] not in ('R-04','R-08'):foundation(q['id'])
    raised('B5-B1',[pt('B5'),(-2894,366,554),(-2934,366,527),(-2987,366,479),(-3018,366,408),(-3024,366,330),(-3056,367,288)],6.3,True)
    raised('B3-B5',[pt('B3'),(-2915,373,619),(-2888,370,598),pt('B5')],4.3)
    raised('C2-C3',[pt('C2'),(-1389,453,157),(-1272,442,121),(-1208,440,108),pt('C3')],3.6)
    raised('C3-C4',[pt('C3'),(-1090,436,124),(-1018,444,173),pt('C4')],4.1)
    raised('C3-Intake',[pt('C3'),(-1165,432,47)],3.7,True)
    raised('M1-M2',[pt('M1'),(850,414,-1066),(1080,418,-1125),(1201,410,-1122),pt('M2')],4.8)
    raised('M2-M3',[pt('M2'),(1261,409,-1065),(1220,412,-925),(1187,427,-823),pt('M3')],5.2)
    raised('M4-M5',[pt('M4'),(1368,422,-920),(1370,410,-997),pt('M5')],3.9,True)
    raised('M5-M1',[pt('M5'),(1304,404,-1048),(1251,404,-1051),(1150,414,-1024),(962,414,-1000),pt('M1')],4.25)
    raised('L3-L5',[pt('L3'),(-2360,320,-674),(-2128,299,-780),(-1950,269,-997),(-1778,209,-1014),pt('L5')],3.9,stairs=True)
    raised('R2-R3',[pt('R2'),(757,488,211),(824,460,198),(863,449,134),pt('R3')],4.4,stairs=True)
    raised('R3-R4',[pt('R3'),(928,428,9),(992,388,-61),(1104,337,-91),(1200,282,-112),(1288,243,-139),(1389,212,-215),(1485,191,-238),pt('R4')],4.7,stairs=True)
    raised('R4-Court',[pt('R4'),(1568,191.42,-227)],6)
    raised('R4-R5',[(1568,191.42,-227),(1568,190,-198),(1586,186,-113),(1616,180,-45),pt('R5')],7,buried=True,covered=True,rail=False)
    raised('R5-R6',[pt('R5'),(1611,180,123),(1625,180,213),(1656,180,275)],6,buried=True,covered=True,rail=False)
    finish()
if __name__=='__main__':
    fit();construct(False);build_roads();save()
