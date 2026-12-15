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
poses=fit['feet_mapped'];R=np.array(fit['R'])
layers=[primitive('AGR-09'),primitive('AGR-10')];points=[];uv=[];shade=[]
for i,t in enumerate(poses):
    p,v,col,n=layers[int(i==4)];points.append(tostage(p@R.T+t));uv.append(v)
    light=.68+.51*np.maximum((n@R.T)@[-.56,.72,.41],0)+.14*np.maximum((n@R.T)@[.88,.34,.24],0)
    shade.append(np.sqrt(col[:,:,:3])*light[:,:,None])
vs=np.asarray(np.concatenate(points),'f');attr=np.asarray(np.concatenate([np.concatenate(uv),np.concatenate(shade)],axis=2),'f')
lib=C.CDLL(str(temp/'walk.so'));P=C.c_void_p;I=C.c_int
lib.paint.argtypes=[P,P,I,I,I,P,P];lib.ground.argtypes=[P,I,I,C.c_float,P]
lib.paint.restype=None;lib.ground.restype=None
atlas=np.array(Image.open(base/'maps/Orchard_base.png').convert('RGB'))
w,h=1600,900;f=1012.
vid=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-r','24','-s','800x450','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-threads','1','-crf','16','-movflags','+faststart',str(temp/'Lane-path.mp4')],stdin=subprocess.PIPE)
font=ImageFont.truetype('DejaVuSans-Bold.ttf',12);mono=ImageFont.truetype('DejaVuSans.ttf',12)
def ease(q):
    t=min(1,max(0,q));return .5-.5*math.cos(math.pi*t)
for k in range(216):
    sec=k/24;x=4.98*(1-ease(sec/4.65));lane=3.-5.1*ease((sec-4.65)/4.35)
    # Eye on two of the measured straight paths. Natural yaw follows the still dry trough, then the gap.
    origin=tostage(R@[x,0,lane])+[0,0,1.6]
    yaw=-.86+1.69*ease((sec-.4)/3.04)-.58*ease((sec-3.86)/1.05)+1.20*ease((sec-5.55)/2.28)+.87*ease((sec-7.8)/1.2)
    pitch=.41+.27*ease(sec/1.64)-.33*ease((sec-2.3)/2.6)+.27*ease((sec-5.4)/1.7)-.27*ease((sec-7.6)/1.4)
    pivot=ease((sec-4.02)/1.26)
    yaw=(1-pivot)*yaw+pivot*math.atan2(1.88,lane)
    pitch=(1-pivot)*pitch+pivot*math.atan2(1.12,math.hypot(1.88,lane))
    si,co=np.sin(yaw),np.cos(yaw);n=np.array([si*np.cos(pitch),co*np.cos(pitch),-np.sin(pitch)])
    side=np.array([co,-si,0]);down=np.cross(n,side)
    camera=np.array([origin,side,down,n],dtype='f');p=(vs-camera[0])@camera[1:].T
    ok=p[:,:,2].min(1)>.045;p=p[ok];q=p.copy();q[:,:,2]=1/p[:,:,2];q[:,:,:2]=q[:,:,:2]*f*q[:,:,2:]+[w/2,h/2]
    data=np.ascontiguousarray(np.concatenate([q,attr[ok]],axis=2),dtype='f')
    depth=np.zeros((h,w),'f');buf=np.empty((h,w,3),dtype='u1')
    lib.ground(buf.ctypes.data,w,h,f,camera.ctypes.data)
    lib.paint(buf.ctypes.data,depth.ctypes.data,w,h,len(q),data.ctypes.data,atlas.ctypes.data)
    frame=Image.fromarray(buf).resize((800,450),Image.Resampling.LANCZOS);pen=ImageDraw.Draw(frame)
    pen.rectangle((0,414,800,450),'#11293C');pen.text((19,424),'SK-22    /    OFFLINE FIT',font=font,fill='#F3D285')
    pen.text((230,424),'1.60 m eye on a +2% grade     •     dry route',font=mono,fill='white')
    pen.text((637,424),f'X   {x:.2f}     Z   {lane:+.2f}',font=mono,fill='#9DDAD3')
    vid.stdin.write(frame.tobytes())
    if k%24==0:frame.save(temp/f'step-{k//24}.jpg')
vid.stdin.close();assert vid.wait()==0
