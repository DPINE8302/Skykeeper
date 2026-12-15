"""Sky and brass: standalone motion evidence. No synchronized solution implied."""
from plate import *
from scipy.spatial.transform import Rotation
import math,subprocess
names=[[],[]];assets=[fragments(D/'glb'/('AST-'+tag+'_LOD0.glb'),names[i]) for i,tag in enumerate(('04','06'))]
def pose(k,disk,hand):
 out=[]
 for label,item in zip(names[k],assets[k]):
  if not label.startswith('Turn'):out.append(item);continue
  p,n,*q=item
  deg=disk if ('Sky_Z'in label or 'Scale_Y'in label)else hand
  Q=Rotation.from_euler('y'if k else'z',deg if k else -deg,degrees=True).as_matrix()
  out.append((p@Q.T,n@Q.T,*q))
 return out
def movie():
 W,H=1400,844;fps=18;dest=D/'qa'/'meridian.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-crf','16','-preset','faster','-threads','1','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE)
 def ease(f):return .5-.5*math.cos(math.pi*max(0,min(1,f)))
 for j in range(216):
  a=j/(fps*12-1);sky=360*ease((a-.1)*1.5);read=-360*ease((a-.38)*1.72)
  scale=-360*ease((a-.1)*2);bridge=360*ease((a-.41)*1.76)
  im=Image.new('RGB',(W,H),'#122b43');g=ImageDraw.Draw(im)
  title(g,39,20,'MERIDIAN HOUSE    /    Observatory instruments',29,'#f3ead7')
  title(g,W-40,25,'M4     •     AST–04   +   AST–06',20,'#edbd77','ra')
  for k,parts in enumerate([pose(0,sky,read),pose(1,scale,bridge)]):
   view=(0,0,1)if not k else (.36,.73+3.6*ease((a-.27)*3.1)*(1-ease((a-.74)*7)),1.01)
   im.paste(frame(parts,view,[1.645,.727][k],.146 if k else 0,False,S=996,size=660),(24+692*k,77))
  title(g,36,756,f'AST–04    /    Sky {sky:5.1f}°     •     Cursor {read:6.1f}°',21,'#f3ead7')
  title(g,726,756,f'AST–06    /    Scale {scale:6.1f}°     •     Bridge {bridge:5.1f}°',21,'#f3ead7')
  title(g,W-40,803,'GLB pose study    /    individually fitted views    /    no coupling or native gameplay',16,'#d8b58f','ra')
  proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
 subprocess.run(['ffmpeg','-v','error','-threads','1','-xerror','-i',str(dest),'-f','null','-'],check=True)
if __name__=='__main__':movie()
