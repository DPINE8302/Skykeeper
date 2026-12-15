"""Three isolated poses for the morning transit instrument. No animation clips written to the GLBs."""
from plate import *
from scipy.spatial.transform import Rotation
import math, subprocess
A=[];layers=fragments(D/'glb'/'AST-02_LOD0.glb',A)
def rot(axis,a):return Rotation.from_euler(axis,a,degrees=True).as_matrix()
def pose(yaw,alt,dial):
 result=[];r=rot('y',yaw)
 for label,data in zip(A,layers):
  p,n,*rest=data
  if not label.startswith('Turn'):
   result.append(data);continue
  if 'transit' in label or 'vernier' in label:
   c=np.array([0.,1.86,0]) if 'transit' in label else np.array([.638,1.307,-.072])
   u=rot('x',-alt if 'transit' in label else dial)
   p=(p-c)@u.T+c;n=n@u.T
  result.append((p@r.T,n@r.T,*rest))
 return result
def movie():
 W,H=1400,828;fps=18
 proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-crf','16','-preset','faster','-threads','1','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'qa'/'transit.mp4')],stdin=subprocess.PIPE)
 def ease(z):return .5-.5*math.cos(math.pi*max(0,min(1,z)))
 for j in range(216):
  t=j/fps;yaw=360*ease((t-7)/4.3);dial=720*ease((t-1)/5.45)
  alt=-8*ease((t-1)/1.2)+44*ease((t-2.2)/2.4)-36*ease((t-5.2)/1.5)
  im=Image.new('RGB',(W,H),'#122b43');g=ImageDraw.Draw(im)
  title(g,42,20,'MOONREACH    /    Morning transit',31,'#f3ead7')
  title(g,W-36,25,'SK–24     •     AST–02     /     proposed motion',20,'#edbd77','ra')
  pieces=pose(yaw,alt,dial)
  for k in range(2):
   im.paste(frame(pieces,[(1,0,0),(.86,.38,1.1)][k],3.97 if k else 3.62,1.49,k==1,S=1060,size=660),(24+692*k,77))
  title(g,39,760,f'East    /    Elevation {alt:+05.1f}°     •     Vernier {dial%360:05.1f}°',22,'#f3ead7')
  title(g,732,760,f'Azimuth {yaw:05.1f}°     /     '+('Pan clear of station' if 7<t<11.3 else 'Park' if t<1 or t>6.7 else 'Pan locked'),22,'#f3ead7')
  title(g,W-40,798,'Exported geometry   /   independent demonstration, not native gameplay',15,'#d8b58f','ra')
  proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(D/'qa'/'transit.mp4'),'-f','null','-'],check=True)
if __name__=='__main__':movie()
