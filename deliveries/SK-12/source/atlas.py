"""A second, unique UV chart per mobile component. UV0 remains the runtime tile.
The second atlas carries material IDs for local paint and weathering, not lighting.
"""
def chart_motion(o,num):
 me=o.data; metric=me.uv_layers[0]
 if not (o.name.startswith('Ring ') or o.name.startswith('Dial')):return
 # Preserve metric UV0. Layout in a deterministic order with four texels of gutter per patch.
 patches=[];border=4
 for p in me.polygons:
  name=me.materials[p.material_index].name.split(' | ')[1]; res=round(scales[name]*512)
  pts=[metric.data[i].uv.copy()*res for i in p.loop_indices]
  # Orient longest chord of an edge along X to avoid wasting space on angled strips.
  e=max((a-b for a,b in zip(pts,pts[1:]+pts[:1])),key=lambda v:v.length_squared).normalized()
  rows=[(p.x*e.x+p.y*e.y,p.y*e.x-p.x*e.y) for p in pts]
  u=min(x for x,y in rows);v=min(y for x,y in rows)
  rows=[(x-u,y-v) for x,y in rows]
  w=math.ceil(max(x for x,y in rows))+border*2;h=math.ceil(max(y for x,y in rows))+border*2
  if h>w:w,h=h,w;rows=[(y,h-border*2-x) for x,y in rows]
  patches.append((w,h,p.index,name,rows))
 patches.sort(key=lambda t:(-t[1],-t[0],t[2]))
 def pack(width):
  shelves=[];placed=[]
  for w,h,index,name,pts in patches:
   if w>width:return None
   for box in shelves:
    if w+box[0]<=width:break
   else:
    y=shelves[-1][1]+shelves[-1][2] if shelves else 0
    if y+h>width:return None
    box=[0,y,h];shelves.append(box)
   placed.append((index,name,box[0],box[1],w,h,pts));box[0]+=w
  return placed
 for width in (512,1024,2048,4096,8192):
  placed=pack(width)
  if placed is not None:break
 assert placed
 label='LOD'+str(num)+'_'+o.parent.name
 charts=me.uv_layers.new(name='PaintUV')
 for idx,name,x,y,w,h,pts in placed:
  for k,(u,v) in zip(me.polygons[idx].loop_indices,pts):
   charts.data[k].uv=((x+u+border)/width,1-(y+v+border)/width)
 me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
 o['paintAtlas']=label+'.png';o['paintPixels']=width
 print('ATLAS',label,width,len(placed),flush=True)
