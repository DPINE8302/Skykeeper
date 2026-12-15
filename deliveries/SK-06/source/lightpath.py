"""Check actual instance paths, not just the beam drawn in the stage."""
from pathlib import Path
exec((Path(__file__).resolve().parent/'probe.py').read_text().split('r=[run(l)')[0])
def path(l):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 dish=importmesh('01',l);fork=importmesh('02',l);lens=importmesh('04',l);bpy.context.view_layer.update()
 a=radians(26);pivot=bpy.data.objects['Tilt_X'].matrix_world.translation
 mat=X.Translation(pivot)@X.Rotation(-a,4,'X')
 C=mat @ (bpy.data.objects['Socket_Dish'].matrix_world.translation-pivot-bpy.data.objects['Socket_Coupler'].matrix_world.translation)
 N=mat.to_3x3()@b((0,0,1))
 inc=b((0,-sin(radians(42)),-cos(radians(42))))
 out=inc-2*inc.dot(N)*N;T=C+out*7
 reflect=X.Translation(C)@X.Rotation(-a,4,'X')
 offset=T-bpy.data.objects['Aim_Prism'].matrix_world.translation
 drive=bpy.data.objects['Handwheel_X'].matrix_world.translation
 frame=mesh('Arch and belt');foot=mesh('Fixed footing');guard=mesh('Guard and register');cup=mesh('Fixed ashlar');crystal=mesh('Removable crystal')
 records={
 'mirror':geo(mesh('Solar bowl'),reflect)[0],
 'foot':geo(foot,foot.matrix_world)[0],
 'frame':geo(frame,frame.matrix_world)[0],
 'drive':geo(mesh('Tuning wheel'),X.Translation(drive)@X.Rotation(-a*.458/.246,4,'X'))[0],
 'spindle':geo(mesh('Index and spindle'),mat)[0],
 'guard':geo(guard,X.Translation(offset))[0],
 'mount':geo(cup,X.Translation(offset))[0],
 'crystal':geo(crystal,X.Translation(offset)@crystal.matrix_world)[0]}
 def ray(o,d,length):
  hits={}
  for n,tree in records.items():
   p,normal,idx,t=tree.ray_cast(o,d,length)
   if p is not None:hits[n]=round(t,6)
  return hits
 rin=ray(C-4.80*inc,inc,4.805)
 rout=ray(C+.002*out,out,6.998)
 # Sweep receiver and turntable against their stationary bases at actual positions.
 rx=[];yaw=[]
 for az in range(-30,31,1):
  ry=X.Rotation(radians(az),4,'Z')
  g=geo(guard,X.Translation(offset)@ry)[0]
  c=geo(crystal,X.Translation(offset)@ry@crystal.matrix_world)[0]
  rx.append({'degrees':az,'frame_cup':len(records['mount'].overlap(g)),'crystal_guard':len(g.overlap(c)),'crystal_cup':len(c.overlap(records['mount'])),'occlusion':int(g.ray_cast(C+.002*out,out,6.998)[0]!=None)})
  yaw.append({'degrees':az,'frame_foot':len(geo(frame,ry)[0].overlap(records['foot']))})
 return dict(level=l,incident=external(inc),normal=external(N),reflected=external(out),centre=external(C),target=external(T),mount_origin=external(offset),incoming_hits_m=rin,outgoing_hits_m=rout,receiver_yaw=rx,base_yaw=yaw)
report=[path(l) for l in range(3)]
(D/'qa'/'path.json').write_text(json.dumps(report,indent=1))
for r in report:
 print('light',r['level'],r['incoming_hits_m'],r['outgoing_hits_m'],r['centre'],r['target'],r['mount_origin'],[(k,max(q[k] for q in r['receiver_yaw'])) for k in ('frame_cup','crystal_guard','crystal_cup','occlusion')],max(q['frame_foot'] for q in r['base_yaw']))
