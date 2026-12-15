"""Compact visual proof. Independent rotations about visible pivots. No gameplay logic."""
from pathlib import Path
from scipy.spatial.transform import Rotation as Rot
exec((Path(__file__).resolve().parent/'plate.py').read_text().split("im=Image.new")[0])
import math,subprocess
tags=[];src=fragments(D/'glb'/'AST-01_LOD0.glb',tags)
if len(tags)!=len(src) or not any(u.startswith('Ring 3') for u in tags):raise ValueError(tags)
def turn(a,axis):return Rot.from_euler(axis,a,degrees=True).as_matrix()
def layers(x,y,t):
 a=turn(x,'x');b=a@turn(y,'y')
 return [a,b,b@turn(t,'x')]
base=layers(63,56,-41)
def frame_data(rot,delta):
 cooked=[]
 for tag,chunk in zip(tags,src):
  if tag.startswith('Ring'):
   k=int(tag[5])-1; U=rot[k]@base[k].T; c=np.array([0,3.4,0])
  elif tag.startswith('Dial'):
   U=turn(delta,'y');c=np.array([0,1.164,2.17])
  else:cooked.append(chunk);continue
  p,n,*rest=chunk
  cooked.append(((p-c)@U.T+c,n@U.T,*rest))
 return cooked
proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1120x720','-r','18','-i','-','-an','-c:v','libx264','-crf','16','-preset','faster','-threads','1','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'qa'/'motion.mp4')],stdin=subprocess.PIPE)
fonts={i:ImageFont.truetype('DejaVuSans.ttf',i) for i in (14,17,21,25,31,36)}
for idx in range(162):
 phase=idx/162
 section=idx//54
 offset=math.sin(math.pi*(idx%54)/54)**2
 a=[63,56,-41];a[section]+=offset*([74,-87,112][section]);dial=360*phase
 data=frame_data(layers(*a),dial)
 art=frame(data,(.618,.291,1.1),8.30,2.67,True,S=960,size=720)
 card=Image.new('RGB',(1120,720),'#142e48');card.paste(art,(0,0));g=ImageDraw.Draw(card)
 def label(y,s,n=21,c='#f3ecdf'):
  g.text((750,y),s,font=fonts[n],fill=c)
 label(43,'MOONREACH     /     SK–12',17,'#eeb76b')
 label(85,'The Night Interval',36)
 label(146,'AST–01    •    LOD 0    /    17,764 tris',17)
 label(213,'Local joint angles',25)
 for j,name in enumerate(('Equator · X','Ecliptic · Y','Alidade · X')):
  y=271+j*69;c='#eeb76b' if j==section else '#b7c8cf'
  label(y,name,21,c);g.text((1085,y),f'{a[j]:+.1f}°',font=fonts[21],fill=c,anchor='ra')
  g.line((750,y+36,1085,y+36),fill='#44647b',width=2)
  x=750+335*(a[j]+180)/360;g.ellipse((x-4,y+32,x+4,y+40),fill=c)
 label(508,f'Dial · Y            {dial:5.1f}°',21,'#eeb76b')
 label(608,'From exported GLB geometry',17)
 label(639,'Isolated joint study, not Unity',17)
 g.rectangle((720,709,720+400*phase,719),fill='#eeb76b')
 proc.stdin.write(card.tobytes())
proc.stdin.close();assert proc.wait()==0
