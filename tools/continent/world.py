"""Fit the two local production collections to the published survey, in metres."""
from pack import ROOT,CACHE,DT,write,np,Path,json,struct
from math import radians,sin,cos,sqrt,atan2,degrees,hypot
from collections import defaultdict
from nursery import NURSERY,canopy
import csv,random

data=json.load(open('docs/data/blueprint.json'))
sites=data['world']['sites']
plans={b['id']:b for b in data['production']['buildings']}
art=json.load(open('tools/continent/library.json'))
profiles={row['Name']:row for row in csv.DictReader(open('../../Assets/3D/Production/First Light/Library/profiles.csv'))}
ground,stage=[np.fromfile('terrain/'+f+'.raw',dtype='<u2').reshape(2049,2049)*(1600/65535) for f in ['Relief','Water']]
def height(x,z,a=ground):
    u,t=(x+4096)/4,(z+2304)/2.25
    i=min(2047,max(0,int(u)));j=min(2047,max(0,int(t)))
    l,r=u-i,t-j
    return float((1-l)*((1-r)*a[j,i]+r*a[j+1,i])+l*((1-r)*a[j,i+1]+r*a[j+1,i+1]))
def vec(x,y,z):return dict(x=round(float(x),4),y=round(float(y),4),z=round(float(z),4))
def rot(x,z,yaw):
    a=radians(yaw)
    return x*cos(a)+z*sin(a),z*cos(a)-x*sin(a)
def pos(x,z,yaw,u,v):
    a,b=rot(u,v,yaw);return x+a,z+b
def pt(id):
    p=sites[id];return p['x'],p['y'],p['z']
def point(x,z,dy=0):return x,height(x,z)+dy,z
def anchor(p):return list(p.values())
def real(id):
    b=plans[id]
    return b['doorXZ'][0],b['y'],b['doorXZ'][1],b['yawIn']
places=[];props=[];entries={};clear=[]
def place(id,model,site,title,p,yaw=0,entrance=None,scale=1,radius=15,solid=True,static=False):
    entry=p if entrance is None else entrance
    places.append(dict(id=id,model=model,site=site,title=title,p=vec(*p),scale=vec(*(scale if isinstance(scale,tuple) else (scale,)*3)),yaw=yaw,entrance=vec(*entry),radius=radius,solid=solid,staticMesh=static))
    entries[id]=places[-1]
def prop(name,x,y,z,yaw=0,s=1,dist=150,motion='',roll=0,pitch=0):
    assert name in profiles or name in NURSERY,name
    props.append(dict(model=name,p=vec(x,y,z),scale=vec(*(s if type(s)==tuple else [s]*3)),angles=vec(pitch,yaw,roll),radius=dist,motion=motion))
def plant(name,x,z,yaw=0,s=1,dist=220):
    prop(name,x,height(x,z)-.02,z,yaw,s,dist)
# Local coordinates of first accessible step. Front is -Z after the glTF conversion.
marks={'L-01':('ST01',3.18,-8.75,-2.4,1.27),'B-01':('ST02',-7.5,0,0,1.5),
       'C-09':('ST03',0,-10.35,0,1.38),'S-01':('ST04',0,-26.4,-3.84,1.28),
       'M-01':('ST05',0,-16.7,0,1.6),'K-01':('ST06',0,-37,0,1.46),
       'R-01':('ST07',0,-14.51,-1.5,1.24)}
def fit():
    for id,b in plans.items():
        x,y,z,yaw=real(id);site=b['site'];title=b['name']
        if id in marks:
            model,u,v,h,s=marks[id]
            a,c=pos(x,z,yaw,-u*s,-v*s)
            place(id,model,site,title,(a,y+.08-h*s,c),yaw,(x,y+.08,z),s,55 if id=='K-01' else 32)
        elif id in art:
            info=json.loads((CACHE/(id+'.json')).read_text())
            lo,hi=np.array(info['lo']),np.array(info['hi'])
            u,v=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2
            if id in ['L-02','L-04','L-05','L-08','L-10','L-11','L-12','L-13','M-03']:
                u,v=b['width']/2-b['doorX'],b['depth']/2
            cx,cz=pos(*b['centre'],yaw,-u,-v)
            place(id,id,site,title,(cx,y+.085,cz),yaw,(x,y+.08,z),1,max(hi[0]-lo[0],hi[2]-lo[2])*.67)
    for model,site,p,yaw in [
        ('Pier','B5',(-2864,366,568),95),('Crane','B1',(-3034,366.8,303),-75),('Gate','B6',(-2073,399,738),-5),
        ('Mooring','L6',(-3316,321,-848),165),('Landing','L5',(-1692,164,-1155),100),
        ('Flume','C3',(-1136,432,96),-25),('Lily','M2',(1304,409,-1152),0),
        ('Refuge','R3',(925,442,107),170)]:
        place(model,model,site,sites[site]['name'],p,yaw)
def firstlight():
    for model in set(q['model'] for q in props):
        if model in NURSERY:
            canopy(model)
            continue
        path=Path('../../Assets/3D/Production/First Light/Library/Models')/(model+'.bin')
        dt=np.dtype([('p','3f'),('n','3f'),('t','4u1')])
        with open(path,'rb') as f:
            n,m=struct.unpack('ii',f.read(8));a=np.fromfile(f,dt,n);ix=np.fromfile(f,'<u4',m)
        v=np.zeros(n,DT);v['p']=a['p'];v['n'][:,:3]=np.round(a['n']*127);v['n'][:,3]=127
        v['color'][:,:3]=a['t'][:,:3]
        v['color'][:,3]=np.clip(150+100*(a['p'][:,1]-a['p'][:,1].min())/max(.05,np.ptp(a['p'][:,1])),0,255)
        v['pbr'][:,2]=178
        for tag,pbr in {1:(0,202,81,0),2:(0,81,48,66),3:(0,40,60,170),4:(255,0,146,0),9:(0,171,108,0)}.items():
            v['pbr'][a['t'][:,3]==tag]=pbr
        write('FL-'+model,v,ix,np.array([],'u4'))
def save():
    firstlight()
    spec=dict(buildings=places,clear=clear,sites=[dict(id=k,title=p['name'],p=vec(*pt(k))) for k,p in sites.items()],props=props,
              berths=[vec(*pt(i)) for i in ['L6','B5','B6','C1','C6','S5','M5','R1','R6','K5']])
    (ROOT/'world.json').write_text(json.dumps(spec,indent=1))
    print(len(places),'assemblies',len(props),'instances')
if __name__=='__main__':
    fit();save()
