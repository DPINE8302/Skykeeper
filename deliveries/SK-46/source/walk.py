"""Offline camera fixture. No controller, animation, vegetation or world scene."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import ctypes as C,json,struct,subprocess,math,sys,numpy as np
base=Path(__file__).resolve().parent.parent
temp=Path(sys.argv[1]).resolve()
fit=json.loads((base/'qa/Fit.json').read_text())
def primitive(key,source=base/"models"):
    d=(source/(key+'.glb')).read_bytes();size=struct.unpack_from('<I',d,12)[0]
    g=json.loads(d[20:20+size]);raw=d[28+size:]
    def attr(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']];assert 'byteStride' not in v
        r=np.frombuffer(raw,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,n))
        if a.get('normalized'):r=r.astype('f')/np.iinfo(r.dtype).max
        return r
    for e in g['nodes']:
        if 'mesh'not in e:continue
        for q in g['meshes'][e['mesh']]['primitives']:
            a=q['attributes'];ix=attr(q['indices']).reshape((-1,3))
            item=[attr(a[k])[ix].astype('f') for k in ['POSITION','TEXCOORD_0','COLOR_0','NORMAL']]
            yield e['name'].startswith('Slew'),q['material'],item
def layer(p0,k,bright):
    t=np.asarray(p0,dtype="f")
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
    layers.append((True,k,[t,np.zeros((len(t),3,2),'f'),np.ones((len(t),3,4),'f')*bright,np.repeat(n[:,None,:],3,axis=1)]))
def fixture():
    for x1,x2,y1,y2,z1,z2,k in [(-.51,.51,2.58,3.08,2.081,2.731,5),(-.391,-.325,2.576,3.085,2.079,2.733,4),(.325,.391,2.576,3.085,2.079,2.733,4)]:
        p=np.array([(x,h,z)for h in (y1,y2)for x,z in [(x1,z1),(x2,z1),(x2,z2),(x1,z2)]])
        f=[]
        for a,b,c,d in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(0,3,7,4),(1,5,6,2)]:
            f.extend([p[[a,b,c]],p[[a,c,d]]])
        layer(f,k,1.)
    for x in [-.355,.355]:
        for z in [2.088,2.725]:
            points=np.array([(x-.016,3.027,z),(x+.016,3.027,z),(.014,3.86,2.406),(-.014,3.86,2.406)])
            layer(points[[[0,1,2],[0,2,3]]],3,.936)
layers=list(primitive('QUA-05'))
for motion,i,(p,v,c,n) in primitive('QUA-10'):
    layers.append((False,i,[p+np.array(fit['mast'],'f'),v,c,n]))
fixture()
lib=C.CDLL(str(temp/'walk.so'));P=C.c_void_p;I=C.c_int
lib.paint.argtypes=[P,P,I,I,I,P,P];lib.ground.argtypes=[P,I,I,C.c_float,P]
lib.paint.restype=None;lib.ground.restype=None
atlas=[np.array(Image.open(base/'maps'/f'MAT-05_{part}_color.png').convert('RGB').resize((2048,2048),Image.Resampling.BICUBIC))for part in ['Long','End']]
for c in [(222,163,87),(212,179,124),(70,96,98),(192,143,78)]:atlas.append(np.full((2048,2048,3),c,'u1'))
w,h=960,540
vid=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-r','24','-s','800x450','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-threads','1','-crf','16','-movflags','+faststart',str(temp/'Cargo-path.mp4')],stdin=subprocess.PIPE)
font=ImageFont.truetype('DejaVuSans-Bold.ttf',12);mono=ImageFont.truetype('DejaVuSans.ttf',12)
def ease(q):
    t=min(1,max(0,q));return .5-.5*math.cos(math.pi*t)
def draw(p,attr,tex,camera,f,depth,buf):
    p=(p-camera[0])@camera[1:].T
    # Clip faces crossing the eye plane (notably the walls and the returns), preserving vertex attributes.
    ok=p[:,:,2].min(1)>.045
    data=np.ascontiguousarray(np.concatenate([p[ok],attr[ok]],axis=2),dtype='f')
    extra=[]
    for j in np.nonzero((~ok)&(p[:,:,2].max(1)>.045))[0]:
        v=np.concatenate([p[j],attr[j]],1);poly=[]
        for l0,l1 in [(2,0),(0,1),(1,2)]:
            a,b=v[l0],v[l1]
            if (a[2]>.045)!=(b[2]>.045):poly.append(a+(b-a)*((.045-a[2])/(b[2]-a[2])))
            if b[2]>.045:poly.append(b)
        for i in range(1,len(poly)-1):extra.append([poly[0],poly[i],poly[i+1]])
    if extra:data=np.ascontiguousarray(np.concatenate([data,np.asarray(extra,'f')]),dtype='f')
    q=data[:,:,:3]
    q[:,:,2]=1/q[:,:,2]
    q[:,:,:2]=q[:,:,:2]*f*q[:,:,2:]+[w/2,h/2]
    lib.paint(buf.ctypes.data,depth.ctypes.data,w,h,len(q),data.ctypes.data,tex.ctypes.data)
for k in range(312):
    if k<192:
        origin=np.array([12.90,8.72,12.35]);aim=np.array([.46,3.657,0]);f=805.
        frame=k
        label='01    /    CARGO SWEEP   •   TEST LOAD'
        meta='YAW  %+.1f°'%fit['motion'][k]['yaw_deg']
    else:
        x=-4.90+9.80*ease((k-192)/119)
        origin=np.array([x,2.30,-2.30]);aim=np.array([.57*x,3.15,.618]);f=467.
        frame=192
        label='02    /    SHORE LANE    •    EYE 1.60 m';meta='X  %+.2f m'%x
    n=aim-origin;n/=np.linalg.norm(n);side=np.cross(n,[0,1,0]);side/=np.linalg.norm(side);down=np.cross(n,side)
    camera=np.array([origin,side,down,n],dtype='f')
    depth=np.zeros((h,w),'f');buf=np.empty((h,w,3),dtype='u1')
    lib.ground(buf.ctypes.data,w,h,f,camera.ctypes.data)
    a=math.radians(fit['motion'][frame]['yaw_deg']);s=math.sin(a);c=math.cos(a)
    rot=np.asarray([[c,0,s],[0,1,0],[-s,0,c]],dtype='f')
    for active,i,(p,v,col,normals) in layers:
        if active:
            p=p@rot.T;normals=normals@rot.T
        light=.70+.48*np.maximum(normals@[-.44,.78,.33],0)+.24*np.maximum(normals@[.69,.38,-.54],0)
        shade=np.sqrt(col[:,:,:3])*light[:,:,None]
        attr=np.concatenate([v,shade],axis=2).astype('f')
        draw(p,attr,atlas[i],camera,f,depth,buf)
    frame=Image.fromarray(buf).resize((800,450),Image.Resampling.LANCZOS);pen=ImageDraw.Draw(frame)
    pen.rectangle((0,414,800,450),'#11293C');pen.text((19,424),'SK-46    /    OFFLINE FIT',font=font,fill='#F3D285')
    pen.text((230,424),label,font=mono,fill='white')
    pen.text((637,424),meta,font=mono,fill='#9DDAD3')
    vid.stdin.write(frame.tobytes())
    if k%24==0:frame.save(temp/f'step-{k//24}.jpg')
vid.stdin.close();assert vid.wait()==0
