"""Fit new working lantern and belfry assemblies to the old foundations.

Read the two master streams independently. Keep their source coordinates and use
the same object selection for visibility and collision. No changes to the sources.
"""
from first_light import *
from pack import build

def plinth(name,ceiling,target):
    source=FL/'Landmarks'/name
    for level,lod in enumerate(('near','far','collision')):
        a,ix=read_part(source/(lod+'.bin'))
        tri=ix.reshape(-1,3)
        cut=a['p'][tri,1].max(axis=1)<ceiling
        if lod!='far':
            sel=3 if lod=='near' else 4
            for part in json.load(open(source/'parts.json'))['objects']:
                r=part[sel]
                if not r or not r[3]:continue
                sl=slice(r[2]//3,(r[2]+r[3])//3)
                if (name=='LM02' and any(k in part[0] for k in ['BellwakeFrame','Bell cage','Brass foot rail','Pinions','continuous turning line'])):
                    cut[sl]=False
                if name=='LM01' and ('PitchedHelix' in part[0] or 'FallingStarTread' in part[0]):cut[sl]=True
        tri=tri[cut]
        if lod=='collision':
            collider(target,a['p'],tri.ravel())
            continue
        v=decode(a)
        glazed=a['t'][tri[:,0],3]==2
        ix=tri[~glazed].ravel();glass=tri[glazed].ravel()
        if not level:bake(v,ix,22)
        write(target+'-'+str(level),v,ix,glass)
        if level:
            xyz=np.ascontiguousarray(a['p'])
            write(target+'-2',v,reduced(ix,xyz,16800),glass)
    print('Fitted',target,flush=True)

def optics():
    plinth('LM01',40.83,'LM01-Cape')
    build('ST01-Drum',CACHE/'ST-01.glb',lambda s:s.startswith(('armillary','glazed drum','lantern • enclosed','observatory cupola','split sun • articulated','split sun • focus')))
def belfry():
    plinth('LM02',19.38,'LM02-Quay')
    build('ST02-Tower',CACHE/'ST-02.glb',lambda s:bool(re.match(r'^(11|12|13|14|15|22|25|26|27|34|47)\s',s)))
    build('ST02-Bronze',CACHE/'ST-02.glb',lambda s:bool(re.match(r'^(23|24)\s',s)))
def clock():
    src=CACHE/'ST-06.glb'
    build('ST06-City',src,lambda label:not label.startswith('imp •'))
    alloy={'k4 • gold wire':[255,186,66],'k4 • burnished edges':[255,222,136],
           'k4 • sun bronze':[205,115,35],'k4 • fire gilding':[246,157,46]}
    for i in (1,2,3):
        build('ST06-Orbit'+str(i),src,lambda label:label.startswith('imp • 0'+str(i)),(0,33.28,19.2),alloy)
if __name__=='__main__':
    if len(sys.argv)==1 or 'optics' in sys.argv:optics()
    if len(sys.argv)==1 or 'belfry' in sys.argv:belfry()
    if len(sys.argv)==1 or 'clock' in sys.argv:clock()
