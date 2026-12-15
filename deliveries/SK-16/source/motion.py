"""Build a 24 fps unretimed kinematic viewport from the imported glTF matrices."""
import ctypes as C, numpy as np,subprocess,sys
from PIL import Image
from pathlib import Path
base=Path(__file__).resolve().parent.parent
temp=Path(sys.argv[1]).resolve()
a=np.load(temp/'motion.npz')
vs=a['geometry'];uv=a['uv'];rgb=a['rgb'];ids=a['ids']
mats=[np.array(Image.open(base/f'maps/AGR-12_{k}.png').convert('RGB'))for k in ['base','orm']]
assert all(m.shape==(1024,1024,3) for m in mats)
cam=np.array([1.68,-4.5,2.10]);cam/=np.linalg.norm(cam);side=np.cross([0,0,1.],cam);side/=np.linalg.norm(side);up=np.cross(cam,side)
basis=np.stack([side,-up,cam]).T
w,h=1600,1200
lib=C.CDLL(str(temp/'project.so'));fn=lib.paint
fn.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p];fn.restype=None
out=base/'renders/AGR-12-motion.mp4'
vid=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-r','24','-s','800x600','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-threads','1','-crf','16','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for j,pose in enumerate(a['motion'][:240]):
    p=(vs@pose[ids].swapaxes(1,2))[:,:,:3]
    q=(p-[0,0,.80])@basis*584+[w/2,h/2,0]
    d=np.ascontiguousarray(np.concatenate([q,uv,rgb],axis=2),dtype='<f4')
    assert d.shape==(len(ids),3,8) and np.isfinite(d).all() and q[:,:,0].min()>0 and q[:,:,0].max()<w and q[:,:,1].min()>0 and q[:,:,1].max()<h
    buf=np.full((h,w,3),[243,239,230],dtype='u1');depth=np.full((h,w),-1.e6,dtype='f')
    fn(buf.ctypes.data,depth.ctypes.data,w,h,len(ids),d.ctypes.data,mats[0].ctypes.data,mats[1].ctypes.data)
    frame=Image.fromarray(buf).resize((800,600),Image.Resampling.LANCZOS)
    vid.stdin.write(frame.tobytes())
    if j in (0,65,120):frame.save(temp/f'kin-{j}.jpg',quality=94)
vid.stdin.close()
assert vid.wait()==0
