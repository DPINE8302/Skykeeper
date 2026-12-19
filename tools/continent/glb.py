import numpy as np,os,json,glob,struct,collections
from scipy.spatial.transform import Rotation
def load(f):
 h=open(f,'rb');h.seek(12);n=struct.unpack('<I',h.read(4))[0];h.read(4);g=json.loads(h.read(n));return g,h.tell()+8
def instances(g):
 def node(i,m):
  n=g['nodes'][i];t=np.eye(4)
  if 'matrix' in n:t=np.array(n['matrix']).reshape(4,4).T
  else:
   if 'rotation'in n:t[:3,:3]=Rotation.from_quat(n['rotation']).as_matrix()
   t[:3,:3]*=n.get('scale',1);t[:3,3]=n.get('translation',0)
  t=m@t
  if 'mesh'in n:yield n,t,g['meshes'][n['mesh']]['primitives']
  for child in n.get('children',[]):yield from node(child,t)
 for i in g['scenes'][g.get('scene',0)]['nodes']:yield from node(i,np.eye(4))
