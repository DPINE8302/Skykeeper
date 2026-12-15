"""Review rigs, not delivered gameplay. Use the fresh-imported moving nodes and actual mesh collisions."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
def prep():
 clean();press=import_model(1);basket=import_model(2)
 bpy.context.view_layer.update()
 return press,basket
def get(r,n):return next(k for k in r.children_recursive if k.name==n)
def pose(basket,frame):
 # 0–20 fold bail; 20–44 guide basket to raised opening; 44–76 tip by sixty degrees; 76–110 one visible lead apple drops.
 t=lambda a,b:min(max((frame-a)/(b-a),0),1)
 hinge=get(basket,'Bail');apple=get(basket,'Apple_01')
 hinge.rotation_mode='XYZ';hinge.rotation_euler.x=radians(76*t(0,20))
 a=-radians(60)*t(44,76);basket.rotation_euler.x=a
 lip=V((0,.187,.195));P=V((0,-.423-.18*(1-t(20,44)),1.09))
 basket.location=P-Mat.Rotation(a,3,'X')@lip
 apple.location=V((0,.103,.214))
 if frame>76:
  e=t(76,110)
  orig=P+Mat.Rotation(a,3,'X')@(V((0,.103,.214))-lip)
  move=V((0,.524*e,-.591*e*e))
  apple.location=Mat.Rotation(-a,3,'X')@(orig+move-basket.location)
 bpy.context.view_layer.update()
def simulate():
 press,basket=prep()
 collide={o.name:bvh(*extract(o)) for o in press.children_recursive if o.type=='MESH'}
 defects=[];lead=[];bail_issues=[];apple_issues=[]
 for frame in range(111):
  pose(basket,frame)
  basketMeshes={o.name:bvh(*extract(o)) for o in basket.children_recursive if o.type=='MESH'}
  if frame<=20:
   for k in basketMeshes:
    if k.startswith('Apple') and basketMeshes['Bail'].overlap(basketMeshes[k]):bail_issues.append([frame,k])
  if frame>=76:
   if basketMeshes['Apple_01'].overlap(basketMeshes['Basket']):apple_issues.append(frame)
  for n,m in basketMeshes.items():
   for p,q in collide.items():
    if m.overlap(q):defects.append([frame,n,p])
  pos=get(basket,'Apple_01').matrix_world.translation
  lead.append([frame,*rounded((pos.x,pos.z,-pos.y))])
 print('LOAD TEST', defects[:6],bail_issues[:6],apple_issues[:6],lead[76],lead[-1],flush=True)
 assert not (defects or bail_issues or apple_issues)
 j=dict(test='Mesh intersection by BVHTree, Blender 4.3.2; kinematic release of lead apple only, not rigid body simulation.',frames=111,tipDegrees=60,foldDegrees=76,pressVsLoadHits=defects,bailVsFruitHits=bail_issues,leadAppleVsLiningHitsOnExit=apple_issues,leadApplePathFrameXYZ=lead)
 (ROOT/'review/feed-proof.json').write_text(json.dumps(j,indent=2))
 # Stash actual editable pose sequence for independent review.
 for frame in range(111):
  pose(basket,frame);bpy.context.scene.frame_set(frame+1)
  pose(basket,frame)
  for obj in [basket,get(basket,'Bail'),get(basket,'Apple_01')]:
   obj.keyframe_insert('location',frame=frame+1);obj.keyframe_insert('rotation_euler',frame=frame+1)
 sc=bpy.context.scene;sc.frame_end=111;sc.frame_start=1;sc.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'out/Proof-Transfer.blend'),compress=True)
def renders():
 press,basket=prep();stage_lights()
 for f in [0,73,87]:
  pose(basket,f);render('transfer-'+str(f),(0,-.26,1.128),1.48,61,11,680,520)
 clean();import_model(1);stage_lights()
 for i in range(3):
  screw=bpy.data.objects['Screw'];plate=bpy.data.objects['Platen']
  step=[0,1.75,4][i]
  screw.rotation_mode='XYZ';screw.rotation_euler.z=-tau*step;screw.location.z=2.3-.089*step;plate.location.z=1.35-.089*step
  render('turn-'+str(i),(0,.17,1.62),2.56,14,9,600,480)
if __name__=='__main__':
 simulate()
 if '--render' in sys.argv[sys.argv.index('--')+1:]: renders()

