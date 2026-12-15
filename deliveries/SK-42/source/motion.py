"""Standalone motions at display framing; numerals and gaps come from the v001 export."""
from plate import *
from scipy.spatial.transform import Rotation
import math,subprocess
names=[[],[]];assets=[fragments(D/'glb'/('AST-'+tag+'_LOD0.glb'),names[i]) for i,tag in enumerate(('07','09'))]
def pose(k,outer,inner):
 out=[]
 for label,item in zip(names[k],assets[k]):
  if not label.startswith('Turn'):out.append(item);continue
  p,n,*q=item
  deg=outer if 'Halo_Z'in label or 'Sector_Z'in label else inner
  Q=Rotation.from_euler('z',-deg,degrees=True).as_matrix();out.append((p@Q.T,n@Q.T,*q))
 return out
def movie():
 W,H=1480,832;fps=18;dest=D/'qa'/'first-measure.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-crf','16','-preset','faster','-threads','1','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE)
 def ease(t):return .5-.5*math.cos(math.pi*max(0,min(1,t)))
 for j in range(216):
  a=j/215;halo=-360*ease((a-.09)*1.70);witness=360*ease((a-.37)*1.75)
  sector=-360*ease((a-.09)*1.80);fine=360*ease((a-.42)*1.94)
  im=Image.new('RGB',(W,H),'#142f47');g=ImageDraw.Draw(im)
  title(g,41,20,'FIRST MEASURE     /     Registers in motion',32,'#f3ead7')
  title(g,W-40,28,'MOONREACH     •     M4',20,'#f7c984','ra')
  view=(0,0,1)
  for k,parts in enumerate([pose(0,halo,witness),pose(1,sector,fine)]):
   im.paste(frame(parts,view,[.414,.698][k],0,False,S=1000,size=646),(51+730*k,80))
  title(g,53,742,f'AST–07    /    Halo {halo:5.1f}°     •     Witness {witness:5.1f}°',22,'#f3ead7')
  title(g,784,742,f'AST–09    /    Sector {sector:6.1f}°     •     Fine {fine:5.1f}°',22,'#f3ead7')
  title(g,55,788,'Front elevation   /   slit detail at left   •   clockwise positive   •   independent motions, no gameplay or shared drive',19,'#eec68c')
  proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
 subprocess.run(['ffmpeg','-v','error','-threads','1','-xerror','-i',str(dest),'-f','null','-'],check=True)
if __name__=='__main__':movie()
