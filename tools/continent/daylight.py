"""Bake real secondary lighting on the orchard threshold and its surroundings.

No camera, albedo atlas or fixed painting of shadow is used. All of these
volumes are in the local frame of the placed foundation. The renderer handles
the direct sun, lamp colour, attenuation on the surface and changing climate.
"""
from world import *
from functools import lru_cache
import ctypes,time,subprocess,os

@lru_cache(None)
def piece(name):
    with (ROOT/(name+'.meshdata')).open('rb') as stream:
        nv,ni,_,_,_=struct.unpack('<5i',stream.read(20))
        v=np.fromfile(stream,DT,nv)
        f=np.fromfile(stream,'<u4',ni).reshape((-1,3))
    pigment=v['color'][:,:3]/255.
    pigment=np.where(pigment<=.04045,pigment/12.92,((pigment+.055)/1.055)**2.4)
    pigment=pigment[f].mean(axis=1).astype('f')
    return v['p'][f],pigment

def spin(p,angle):
    a=p.copy()
    a[...,0],a[...,2]=rot(p[...,0],p[...,2],angle)
    return a

def mapped(lot,instance,home,kind):
    p,pigment=piece(kind)
    q=spin(p*np.array(anchor(instance['scale']),'f'),instance['yaw']-home)
    q+=lot
    keep=np.any((q[:,:,0]>-18)&(q[:,:,0]<29)&(q[:,:,2]>-28)&(q[:,:,2]<27),axis=1)
    return np.c_[q[keep].reshape((-1,9)),pigment[keep]]

def lightgrid(district,start,extent,density=4,samples=48):
    x,y,z,angle=real('L-02')
    faces=[]
    def local(item):
        a,b,c=anchor(item['p'])
        u,v=rot(a-x,c-z,-angle);return u,b-y,v
    wanted=['Croft','OrchardLane','L-02']
    for b in district['buildings']:
        if b['id'] in wanted or b['model']=='Picker':
            faces.append(mapped(local(b),b,angle,b['model']+'-1'))
    for tree in district['props']:
        lot=local(tree)
        if not (-19<lot[0]<29 and -28<lot[2]<26):continue
        if tree.get('bole',0)<=0 and tree['model']!='Wisteria':continue
        faces.append(mapped(lot,dict(tree,yaw=tree['angles']['y']),angle,'FL-'+tree['model']))
    # Terrace soil samples in the same frame as the surveyed ground.
    pad=np.array([[-40,-.022,-40],[-40,-.022,42],[42,-.022,42],[42,-.022,-40]],'f')
    faces.append(np.c_[pad[[[0,1,2],[0,2,3]]].reshape(2,9),[[.196,.276,.041]]*2])
    tri=np.ascontiguousarray(np.vstack(faces),'f')
    # Per-source diameter and flux preserve the mixed colour of candlelight
    # at the bench, reflected firelight on the plaster and a cool open stair.
    spots=[(3.785,2.485,-10.076,4.8,.372)]
    spots+= [(a,h+.12,c,flux,size) for a,h,c,flux,size in [
        (-1.224,2.20,-.623,2.51,.28),(4.573,2.19,-.635,2.5,.28),(10.923,1.915,-.536,2.88,.24),
        (-1.72,2.34,4.861,2.96,.295),(-2.72,.611,11.89,4.7,.37),
        (10.47,2.49,5.89,3.61,.24),(-.45,2.145,14.27,2.51,.29),
        (9.482,1.887,14.27,1.75,.22),(12.056,1.887,14.27,1.75,.22)]]
    for i in range(8):
        a=2*np.pi*i/8
        spots.append((3.17+.598*cos(a),2.861,8.87+.598*sin(a),.83,.182))
    lamps=np.array(spots,'f')
    key=spin(np.array([-.420799,1.10,.941063],'f'),-angle)
    key/=np.linalg.norm(key)
    lo=np.array(start,'f')
    size=np.array(extent,'i')*density
    data=np.zeros((3,*size[::-1],4),'u1')
    def ptr(a):return ctypes.c_void_p(a.ctypes.data)
    lib=CACHE/'bounce.dylib'
    source=Path(__file__).with_name('irradiance.cpp')
    if not lib.exists() or lib.stat().st_mtime<source.stat().st_mtime:
        subprocess.run(['clang++','-O3','-fno-math-errno','-std=c++17','-dynamiclib',str(source),'-o',str(lib)],check=True)
    run=ctypes.CDLL(str(lib)).integrate
    run.restype=None
    run.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,
        ctypes.c_float]+[ctypes.c_int]*5+[ctypes.c_void_p]
    print('Tracing',len(tri),'facets,',int(size.prod()),'probes',samples,'directions',flush=True)
    t=time.monotonic()
    run(ptr(tri),len(tri),ptr(key),ptr(lamps),len(lamps),ptr(lo),1/density,*map(int,size),
        samples,min(10,max(1,os.cpu_count()-3)),ptr(data))
    print('Integrated in %.1fs'%(time.monotonic()-t),flush=True)
    # Compact regular lattice with explicit origin. Unity's order is X first.
    file=ROOT/'Orchard.light'
    with file.with_suffix('.work').open('wb') as out:
        out.write(struct.pack('<3i7f',*size,*start,*extent,angle))
        data.tofile(out)
    file.with_suffix('.work').replace(file)
    for q in [[0,1,-8],[1,1,2.2],[-1.7,1.28,4.9],[3.15,1.345,8.89],[.2,1,3.4]]:
        index=np.floor((q-lo)*density).astype(int)
        print(q,data[(slice(None),)+tuple(index[::-1])].ravel())

def bounce(density=4,samples=48):
    lightgrid(json.loads((ROOT/'world.json').read_text()),(-11,-1,-18),(32,10,36),density,samples)

if __name__=='__main__':bounce()
