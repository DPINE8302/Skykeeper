"""Two instruments, independent rigid parts. Pose visualization, not a solver."""
from plate import *
from scipy.spatial.transform import Rotation
import math, subprocess
A=[];B=[]
layers=[fragments(D/'glb'/n,tags)for n,tags in [('AST-05_LOD0.glb',A),('AST-10_LOD0.glb',B)]]
def rz(a):return Rotation.from_euler('z',a,degrees=True).as_matrix()
def cooked(k,phase):
 result=[]
 d=360*phase
 hand=22.5-360*phase
 reading=40+40*math.sin(phase*2*math.pi)
 ax=reading-40
 for label,data in zip((A,B)[k],layers[k]):
  p,n,*rest=data
  if not label.startswith('Turn'):
   result.append(data);continue
  if k==0:
   U=rz(d if 'eight' in label else hand-22.5);result.append((p@U.T,n@U.T,*rest))
  else:
   c=np.array([0.,.086,0]);Q=rz(ax-10)
   if 'adjust' in label:
    w=c+rz(10)@np.array([0.,-.169,.026]);S=rz(d*2)
    p=(p-w)@S.T+w;n=n@S.T
   result.append(((p-c)@Q.T+c,n@Q.T,*rest))
 return result,(d,hand,reading)
W,H=1400,828
proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','18','-i','-','-an','-c:v','libx264','-crf','16','-preset','faster','-threads','1','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'qa'/'readings.mp4')],stdin=subprocess.PIPE)
for j in range(144):
 im=Image.new('RGB',(W,H),'#122b43');g=ImageDraw.Draw(im)
 title(g,42,20,'MOONREACH    /    Register study',31,'#f3ead7')
 title(g,W-36,25,'SK–18     •     independently fitted views',20,'#edbd77','ra')
 for k in range(2):
  pieces,(angle,hand,val)=cooked(k,j/144)
  im.paste(frame(pieces,(0,0,1),[.751,.354][k],0,False,S=990,size=660),(24+692*k,77))
 title(g,39,760,f'AST–05   /   Phase {angle:5.1f}°     •     Hand {(-hand*56/360)%56:4.1f} of 56',22,'#f3ead7')
 title(g,732,760,f'AST–10   /   Arc reading {val:4.1f}     •     Wheel {(2*angle)%360:5.1f}°',22,'#f3ead7')
 title(g,W-40,798,'Exported GLB geometry   /   Diagnostic motion, not native gameplay',15,'#d8b58f','ra')
 proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
