"""Offline camera fixture. No controller, animation, vegetation or world scene."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import ctypes as C,json,struct,subprocess,math,sys,numpy as np
base=Path(__file__).resolve().parent.parent
temp=Path(sys.argv[1]).resolve()
fit=json.loads((base/'qa/Fit.json').read_text())
def primitive(key):
    d=(base/'models'/(key+'.glb')).read_bytes();size=struct.unpack_from('<I',d,12)[0]
    g=json.loads(d[20:20+size]);raw=d[28+size:]
    def attr(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']];assert 'byteStride' not in v
        r=np.frombuffer(raw,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,n))
        if a.get('normalized'):r=r.astype('f')/np.iinfo(r.dtype).max
        return r
    prim=g['meshes'][0]['primitives'][0];attrs=prim['attributes'];ix=attr(prim['indices']).reshape(-1,3)
    assert not any('rotation' in se or 'scale' in se or 'matrix' in se for se in g['nodes'])
    return [attr(attrs[k])[ix] for k in ['POSITION','TEXCOORD_0','COLOR_0','NORMAL']]
def tostage(q):return q[..., [0,2,1]]*[1.,-1.,1.]
poses=fit['centres']
layers=[primitive('BRG-04'),primitive('BRG-07')];points=[];uv=[];shade=[]
for i,t in enumerate(poses):
    p,v,col,n=layers[int(i==2)];points.append(tostage(p+t));uv.append(v)
    light=.58+.47*np.maximum(n@[-.56,.72,.41],0)+.18*np.maximum(n@[.88,.34,.24],0)+.11*np.maximum(n@[0.,-.8,-.6],0)
    shade.append(np.sqrt(col[:,:,:3])*light[:,:,None])
vs=np.asarray(np.concatenate(points),'f');attr=np.asarray(np.concatenate([np.concatenate(uv),np.concatenate(shade)],axis=2),'f')
lib=C.CDLL(str(temp/'walk.so'));P=C.c_void_p;I=C.c_int
lib.paint.argtypes=[P,P,I,I,I,P,P];lib.ground.argtypes=[P,I,I,C.c_float,P]
lib.paint.restype=None;lib.ground.restype=None
atlas=np.array(Image.open(base/'maps/Span_base.png').convert('RGB'))
w,h=1600,900;f=1012.
vid=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-r','24','-s','800x450','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-threads','1','-crf','16','-movflags','+faststart',str(temp/'Bench-path.mp4')],stdin=subprocess.PIPE)
font=ImageFont.truetype('DejaVuSans-Bold.ttf',12);mono=ImageFont.truetype('DejaVuSans.ttf',12)
def ease(q):
    t=min(1,max(0,q));return .5-.5*math.cos(math.pi*t)
for k in range(216):
    if k<72:
        t=ease(k/71)
        origin=np.array([6.5*math.sin(.2+1.17*t),-1.3-6.5*math.cos(.2+1.17*t),4.10+1.6*t])
        aim=np.array([.65,-1.27,.49]);label='01    /    TWO TROUGHS + TERMINAL';meta='4.50 m dry fixture'
        f=1320.
    elif k<168:
        z=-1.4+(k-72)*5.5/95.;origin=np.array([3.06,-z,1.6])
        aim=np.array([1.1,-(.70*z+.29),.54])
        label='02    /    SERVICE SIDE   •   EYE 1.60 m';meta=f'Z  {z:+.2f} m'
        f=1030.
    else:
        t=ease((k-168)/47)
        origin=np.array([2.035,0,1.6])
        aim=np.array([1.494,0,.74-.14*t]);f=915.+560*t
        label='03    /    DRY SIDE GAUGE';meta='50 mm graduations'
    n=aim-origin;n/=np.linalg.norm(n);side=np.cross(n,[0,0,1]);side/=np.linalg.norm(side);down=np.cross(n,side)
    camera=np.array([origin,side,down,n],dtype='f');p=(vs-camera[0])@camera[1:].T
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
    depth=np.zeros((h,w),'f');buf=np.empty((h,w,3),dtype='u1')
    lib.ground(buf.ctypes.data,w,h,f,camera.ctypes.data)
    lib.paint(buf.ctypes.data,depth.ctypes.data,w,h,len(q),data.ctypes.data,atlas.ctypes.data)
    frame=Image.fromarray(buf).resize((800,450),Image.Resampling.LANCZOS);pen=ImageDraw.Draw(frame)
    pen.rectangle((0,414,800,450),'#11293C');pen.text((19,424),'SK-34    /    OFFLINE FIT',font=font,fill='#F3D285')
    pen.text((230,424),label,font=mono,fill='white')
    pen.text((637,424),meta,font=mono,fill='#9DDAD3')
    vid.stdin.write(frame.tobytes())
    if k%24==0:frame.save(temp/f'step-{k//24}.jpg')
vid.stdin.close();assert vid.wait()==0
