"""Diagnostic film from the 6 measured GLB instances, not a runtime or final look-dev pass."""
from verify import *
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from subprocess import Popen,PIPE,run,check_output
import math,tempfile
P=Path(__file__).resolve().parents[1]
T=P/'Tests';E=P/'Evidence';S=P/'Source'
q=json.loads((T/'motion.json').read_text())['levels'][0]
t=json.loads((T/'trace.json').read_text())
def meshes(out):
    for id in ['01','03','04']:
        out.write(Image.open(P/'Maps'/('MAT-'+id+'_BaseColor.png')).convert('RGB').resize((768,768),Image.Resampling.LANCZOS).tobytes())
    out.write(Image.new('RGB',(768,768),(85,126,138)).tobytes())
    groups=[[],[],[],[]]
    for part,r in q['placements'].items():
        j,a=read(P/'Models'/(r['id']+'_LOD0.glb'))
        assert all(not any(z in n for z in ('translation','rotation','scale','matrix')) for n in j['nodes'] if 'mesh' in n)
        sign=np.array([1,1,1]) if r['yaw']==0 else np.array([-1,1,-1])
        for m in j['meshes']:
            for p in m['primitives']:
                attrs=p['attributes'];f=lambda key:a(attrs[key])
                idx=a(p['indices']).reshape(-1,3)
                pos=f('POSITION')*sign+r['at'];normal=f('NORMAL')*sign
                v=f('COLOR_0')[:,:3]
                if v.dtype.kind=='u':v=v/np.iinfo(v.dtype).max
                dye=np.sqrt(v)
                uv=f('TEXCOORD_0')
                slot=['MAT-01','MAT-03','MAT-04'].index(j['materials'][p['material']]['name'][:6])
                day=np.maximum(0,normal@[-.52,.72,-.46])[:,None]
                skylight=(normal[:,1:2]+1)/2.
                light=np.array([.54,.59,.68])+skylight*[.137,.14,.13]+day*[.57,.445,.27]
                if slot==2:light+=.29*np.maximum(0,normal@[.45,.83,-.33])[:,None]**8
                if part.startswith("guard."):light*=np.clip(.66+2.25*(pos[:,1:2]-1.8),.68,1.)
                groups[slot].append(np.column_stack([pos,dye*light,uv])[idx])
    for box in q['simulated_pad_boxes'].values():
        (x,h,z),(x1,y,z1)=box
        pts=np.array([[x,y,z],[x1,y,z],[x1,y,z1],[x,y,z1],[x,h,z],[x1,h,z],[x1,h,z1],[x,h,z1]])
        for i,quad in enumerate([[0,1,2,3],[0,4,7,3],[0,1,5,4],[2,3,7,6],[1,5,6,2]]):
            c=1. if i==0 else .59
            faces=np.array(quad)[np.array([[0,1,2],[0,2,3]])]
            groups[3].append(np.column_stack([pts,np.full((8,3),c),pts[:,[0,2]]])[faces])
    for data in groups:
        triangles=np.vstack(data).astype('<f4');assert triangles.shape[1:]==(3,8)
        out.write(struct.pack('<I',len(triangles)));out.write(triangles.tobytes())
    assert sum(len(i) for g in groups[:3] for i in g)==38224
def buildframes():
    seq=[]
    def pose(idx,note,down,heading=None):
        x,z,dx,dz=t['xz_dir'][idx]
        if heading!=None:dx,dz=math.sin(heading),math.cos(heading)
        h=t['foot_m'][idx]
        d=np.array([dx,down,dz]);d/=np.linalg.norm(d)
        seq.append((idx,note,[x,1.6+h,z,*d]))
    for i in range(0,540,2):
        k=max(0.,min(1.,(zval(i)-1.84)/1.62))
        late=max(0.,min(1.,(.90-zval(i))/1.6)) if i>360 else 0.
        pose(i,'ASCENT' if i<175 else 'TURN' if i<366 else 'RETURN FLIGHT',-.24-.40*k-.59*late)
    for i in range(44):
        a=.5-.5*math.cos(i*math.pi/43)
        pose(539,'TOP PAD',-.83-.20*a,math.pi*(1+a))
    for i in range(540,1080,2):
        k=max(0.,min(1.,(zval(i)-1.84)/1.62))
        pose(i,'DESCENT' if i<715 else 'TURN' if i<906 else 'LOWER FLIGHT',-1.03+.40*k)
    return seq
def zval(i):return t['xz_dir'][i][1]
def font(n,b=True):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
f1,f2,f3=font(16),font(15,False),font(13)
def overlay(im,num,n,idx,note):
    d=ImageDraw.Draw(im,'RGBA')
    dark=(12,26,40,225);lit=(249,239,218);gold=(250,188,97);blue=(121,208,222)
    d.rectangle((0,0,960,33),fill=dark)
    d.text((18,7),'SK-32     /     SWITCHBACK',fill=lit,font=f1)
    d.text((303,8),'LOD 0     ·     offline geometry     ·     simulated pads in teal',font=f2,fill=blue)
    d.text((938,8),'THEO',fill=gold,font=f1,anchor='ra')
    d.rectangle((0,496,960,540),fill=dark)
    d.text((18,506),note,font=f1,fill=gold)
    d.text((288,506),'eye  +1.60 m       /       foot  %+.3f m       /       tread centre  %+.2f m'%(t['foot_m'][idx],t['box_top_m'][idx]),font=f2,fill=lit)
    d.line((0,537,960*(num+1)/n,537),fill=gold,width=4)
    d.rounded_rectangle((788,53,938,210),radius=7,fill=dark)
    def pt(x,z):return 803+x*20,166-z*20
    for x in [0,3]:
        d.rectangle((*pt(x,5.1),*pt(x+3,0)),outline=lit)
        d.rectangle((*pt(x,0),*pt(x+3,-1.7)),outline=blue)
        for i in range(1,13):d.line((*pt(x,.275*i),*pt(x+3,.275*i)),fill=(77,102,113))
    d.line([pt(x,z) for x,z,dx,dz in t['xz_dir'][:540:3]],fill=gold,width=2)
    x,z,_,_=t['xz_dir'][idx]
    u,v=pt(x,z)
    d.ellipse((u-5,v-5,u+5,v+5),fill=(250,227,192),outline=(11,33,40),width=1)
with tempfile.TemporaryDirectory() as tdir:
    exe=Path(tdir)/'projection'
    run(['g++','-O3','-std=c++17',str(S/'projection.cpp'),'-o',exe],check=True)
    seq=buildframes()
    with tempfile.TemporaryFile() as buf:
        meshes(buf)
        for i,title,pose in seq:buf.write(struct.pack('<6f',*pose))
        buf.seek(0)
        vid=E/'Walk.mp4'
        with Popen([exe],stdin=buf,stdout=PIPE) as render,Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','960x540','-pix_fmt','rgb24','-r','24','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(vid)],stdin=PIPE) as encode:
            for n,(i,title,pose) in enumerate(seq):
                im=Image.frombytes('RGB',(960,540),render.stdout.read(960*540*3))
                overlay(im,n,len(seq),i,title)
                if n in (0,93,150,330,405,568):im.save(E/('Frame%03d.png'%n))
                encode.stdin.write(im.tobytes())
            encode.stdin.close()
            assert encode.wait()==0 and render.wait()==0
    meta=json.loads(check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames,width,height,duration,avg_frame_rate','-of','json',str(vid)]))
    assert int(meta['streams'][0]['nb_read_frames'])==len(seq)
    print(meta)
    (T/'film.json').write_text(json.dumps(dict(probe=meta,method='Unsmoothed foot trace sampled every 2nd station. Extra 44 frames yaw at top pad; 1.60 m eye. Projection of real LOD0 triangles, base textures, tint and diffuse approximation, not native output. Synthetic continuation pads are teal.'),indent=2))
