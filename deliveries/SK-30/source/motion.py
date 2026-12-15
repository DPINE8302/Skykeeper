"""Direct diagnostic animation from independent exported GLB nodes. No puzzle state or coupled ratios."""
from plate import *
from scipy.spatial.transform import Rotation
import math,subprocess
exec((D/'source'/'orbits.py').read_text());names=[]
parts=fragments(D/'glb'/'AST-03_LOD0.glb',names)
def pose(degrees):
 result=[]
 for group,data in zip(names,parts):
  p,n,*rest=data
  if group.startswith('Turn'):
   name=group.split(' | ')[1];Q=Rotation.from_euler('y',degrees[name],degrees=True).as_matrix()
   result.append((p@Q.T,n@Q.T,*rest))
  else:result.append(data)
 return result
def state(j):
 f=j/215
 a=.5*(1-math.cos(math.pi*f))
 return dict(Ember_Y=3*360*a,Tide_Y=2*360*a,Ivory_Y=360*a,Index_Y=360*f)
def movie():
 W,H=1400,842;fps=18
 out=D/'qa'/'procession.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-crf','16','-preset','faster','-threads','1','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
 for j in range(216):
  a=state(j)
  im=Image.new('RGB',(W,H),'#0c233a');g=ImageDraw.Draw(im)
  title(g,37,19,'MOONREACH    /    The procession',30,'#f5edda')
  title(g,W-40,26,'SK–30    /    AST–03      •      isolated orbit study',20,'#c6dcdf','ra')
  pieces=pose(a)
  for k in range(2):
   im.paste(frame(pieces,[(.38,.42,1.4),(0,1,.0001)][k],1.937 if not k else 1.507,.80,k==0,S=1010,size=660),(24+692*k,77))
  for k,(n,r,h,y,R,aa) in enumerate(paths):
   c=['#eda284','#72ccbc','#fff5d2'][k]
   title(g,34+k*222,760,n[:-2]+'   %3.0f°'%((a[n]+aa)%360),21,c)
  title(g,725,760,'Index   %05.2f / 24      •     %.1f° from front'%(a[reader]/15,a[reader]),21,'#f6bc64')
  title(g,W-37,806,'Exported geometry    /    illustrative rates only    /    not an engine or puzzle recording',16,'#c6dcdf','ra')
  proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
if __name__=='__main__':movie()
