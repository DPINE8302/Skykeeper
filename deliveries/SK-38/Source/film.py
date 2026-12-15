"""Diagnostic film from the measured per-frame rig transforms and GLB triangles, not a runtime or final look-dev pass."""
from verify import *
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from subprocess import Popen,PIPE,run,check_output
import math,tempfile
P=Path(__file__).resolve().parents[1]
T=P/'Tests';E=P/'Evidence';S=P/'Source'
W=Path(sys.argv[1]).resolve()
materials=['01','03','04','07','08']

def meshes(out,name):
    for id in materials:
        root=W.parent if id=='01' else P
        out.write(Image.open(root/'Maps'/('MAT-'+id+'_BaseColor.png')).convert('RGB').resize((768,768),Image.Resampling.LANCZOS).tobytes())
    groups={}
    def add(file,start):
        j,a=read(file)
        def visit(n,slot):
            tag=n['name'];slot={'Hinge_L_Y':3,'Hinge_R_Y':4,'Slide_X':3,'Latch_X':5,'Wheel_A_Z':6,'Wheel_B_Z':7}.get(tag,slot)
            if 'mesh' in n:
                assert not any(k in n for k in ('rotation','translation','scale'))
                m=j['meshes'][n['mesh']]
                for p in m['primitives']:
                    attrs=p['attributes'];f=lambda key:a(attrs[key])
                    idx=a(p['indices']).reshape(-1,3)
                    pos=f('POSITION');normal=f('NORMAL')
                    v=f('COLOR_0')[:,:3];v=v/np.iinfo(v.dtype).max if v.dtype.kind=='u' else v
                    dye=np.sqrt(v);uv=f('TEXCOORD_0')
                    mat=materials.index(j['materials'][p['material']]['name'][4:6])
                    day=np.maximum(0,normal@[-.37,.78,.51])[:,None]
                    sky=(normal[:,1:2]+1)/2.
                    light=np.array([.68,.66,.68])+sky*[.18,.19,.21]+day*[.48,.40,.28]
                    if mat==0:light*=.86
                    if mat in (2,4):light+=.41*np.maximum(0,normal@[.45,.83,.33])[:,None]**8
                    groups.setdefault((mat,slot),[]).append(np.column_stack([pos,dye*light,uv])[idx])
            for child in n.get('children',[]):visit(j['nodes'][child],slot)
        for n in j['scenes'][0]['nodes']:visit(j['nodes'][n],start)
    add(W/'WAL-02_LOD0.glb',0)
    if name=='DOR-03':add(W/'WAL-01_LOD0.glb',1)
    add(P/'Models'/(name+'_LOD0.glb'),2)
    out.write(struct.pack('<i',len(groups)))
    for key,rows in groups.items():
        tris=np.vstack(rows).astype('<f4')
        out.write(struct.pack('<iii',*key,len(tris)));out.write(tris.tobytes())
def frame(buf,name,row):
    i,bolt,A,B=row
    t=name=='DOR-02';m=np.eye(3);h=np.array([.667,0,.248])
    if i<=22 or i>=146:
        eye=np.array([1.41,1.016,1.046] if t else [1.038,1.048,1.042])
        aim=np.array([1.405,.878,.263] if t else [.856,.921,.263])
    elif i<=102:
        eye=np.array([1.02,1.87,5.568] if t else [3.084,1.88,5.356])
        aim=np.array([1.5,1.407,.18] if t else [2.228,1.46,.18])
    else:
        eye=np.array([1.724,1.710,-5.328] if t else [2.871,1.614,-5.57])
        aim=np.array([1.5,1.65,0] if t else [2.206,1.58,0])
    d=aim-eye;d=d/np.linalg.norm(d)
    buf.write(struct.pack('<6f',*eye,*d))
    def tr(x,r=m):buf.write(np.concatenate((r.ravel(),x)).astype('<f4').tobytes())
    def rot(a):
        r=math.radians(a);s=math.sin(r);c=math.cos(r);return np.array([[c,0,-s],[0,1,0],[s,0,c]])
    tr([0,0,0]);tr([3,0,0]);tr(h)
    if t:
        tr(h,rot(A));tr(h+[1.666,0,0],rot(-B));tr(h+rot(A)@[bolt,0,0],rot(A));tr(h);tr(h)
    else:
        u=h+[A,0,0];tr(u);tr(h);tr(u+[bolt,0,0])
        r=math.radians(B);c,s=math.cos(r),math.sin(r)
        for x in [.240,1.426]:tr(u+[x,2.5075,-.008],np.array([[c,s,0],[-s,c,0],[0,0,1]]))
def font(n,b=True):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
F1,F2=font(16),font(15,False)
def overlay(im,row,k):
    i,bolt,a,b=row;t=k=='DOR-02'
    d=ImageDraw.Draw(im,'RGBA');dark=(15,30,44,240);paper=(253,244,225);gold=(251,195,99);sea=(166,214,221)
    d.rectangle((0,0,960,36),fill=dark);d.rectangle((0,494,960,540),fill=dark)
    d.text((20,8),'SK-38    /    '+k+'    /    '+('BELLWAKE' if t else 'GRANARY'),font=F1,fill=gold)
    d.text((941,9),'Imported geometry    ·    offline motion    ·    %03d / 168'%i,font=F2,fill=sea,anchor='ra')
    phase='UNLATCH' if i<=22 else 'OPEN' if i<=67 else 'HOLD' if i<=102 else 'CLOSE' if i<=145 else 'RELATCH'
    d.text((20,505),phase,font=F1,fill=gold)
    readout=('left   %05.1f°       /       right   %05.1f°'%(abs(a),abs(b))) if t else ('slide   %.3f m       /       wheels   %.3f turns'%(a,b/360))
    d.text((210,505),'bolt   %+.0f mm      /      '%(bolt*1000)+readout,font=F1,fill=paper)
    d.line((0,538,960*i/168,538),fill=gold,width=4)
with tempfile.TemporaryDirectory() as tdir:
    exe=Path(tdir)/'projection'
    run(['g++','-O3','-std=c++17',str(S/'projection.cpp'),'-o',exe],check=True)
    vid=E/'Mechanisms.mp4'
    with Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','960x540','-pix_fmt','rgb24','-r','24','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(vid)],stdin=PIPE) as encode:
        for name in ['DOR-02','DOR-03']:
            with tempfile.TemporaryFile() as buf:
                meshes(buf,name)
                seq=json.loads((T/(name+'_motion.json')).read_text())['frames']
                for row in seq:frame(buf,name,row)
                buf.seek(0)
                with Popen([exe],stdin=buf,stdout=PIPE) as render:
                    for n,row in enumerate(seq):
                        im=Image.frombytes('RGB',(960,540),render.stdout.read(960*540*3))
                        overlay(im,row,name)
                        if row[0] in (1,22,46,84,124,145):im.save(E/(name+'-Frame%03d.png'%row[0]))
                        encode.stdin.write(im.tobytes())
                    assert render.wait()==0
        encode.stdin.close();assert encode.wait()==0
    meta=json.loads(check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames,width,height,duration,avg_frame_rate','-of','json',str(vid)]))
    assert int(meta['streams'][0]['nb_read_frames'])==336
    print(meta)
    (T/'film.json').write_text(json.dumps(dict(probe=meta,method='Per-frame transforms from reopened Blender rig at 24 fps, projected LOD0 GLB triangles including frozen reference bay(s), texture and static local diffuse approximation. Not native playback.'),indent=2))

