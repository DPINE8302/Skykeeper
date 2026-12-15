"""Bound the entire rigid movement, not just the discrete triangle tests. glTF Y up, metre."""
from plate import *
from math import radians,cos,sin,hypot,tan
lo,hi=radians(-8),radians(36)
def extremum(a,b):
 # Maximum of a*cos(theta)+b*sin(theta) for theta in a closed interval shorter than pi.
 phi=np.arctan2(b,a)
 return np.where((lo<=phi)&(phi<=hi),np.hypot(a,b),np.maximum(a*cos(lo)+b*sin(lo),a*cos(hi)+b*sin(hi)))
def envelope(f):
 names=[];chunks=fragments(f,names,geometry=True)
 proxy='_COL' in f.name
 labels=('Fixed','cradle','transit','vernier')
 def classify(name):
  if not proxy:return next(s for s in labels if s in name)
  if name.startswith('USE_'):return 'Trigger'
  k=name.split('_')[1]
  if k in ('Base','Stone'):return 'Fixed'
  if k in ('Axle','Ocular','Tube','Shroud','Hood'):return 'transit'
  if k in ('Dial','Handle'):return 'vernier'
  return 'cradle'
 def triangles(label):
  return np.concatenate([ps[idx] for tag,(ps,n,uv,idx,_) in zip(names,chunks) if classify(tag)==label])
 floor,fork,tube,hand=map(triangles,labels)
 x,y,z=(tube.reshape(-1,3)-[0,1.86,0]).T
 ymax=1.86+max(extremum(y,z));ymin=1.86-max(extremum(-y,-z))
 zcost=np.maximum(extremum(z,-y),extremum(-z,y))
 span=max(np.hypot(x,zcost))
 reach=max(np.abs(x));r=max(np.abs(y))
 # For every triangle, either all vertices lie wholly to one side of the barrel,
 # or compare against the lower line y' >= y0 - r/cos(hi) - |z'|*tan(hi).
 ax=np.maximum(fork[:,:,0].min(axis=1),-fork[:,:,0].max(axis=1))-reach
 vertical=1.86-r/cos(hi)-np.abs(fork[:,:,2]).max(axis=1)*tan(hi)-fork[:,:,1].max(axis=1)
 separation=np.maximum(vertical,ax)
 k=separation.argmin()
 assert min(separation)>0,(f.name,min(separation),fork[k],vertical[k],ax[k])
 # The leading hood is defined as the clipping plane local z >= 1.18.
 hood=1.18*cos(hi)-r*sin(hi)-np.max(fork[:,:,2])
 hub=hand[:,:,0].min()-fork[:,:,0].max()
 drum=floor[:,:,1].max();pan=fork[:,:,1].min()-drum
 wheel_r=max(np.hypot(*(hand.reshape(-1,3)[:,1:]-[1.307,-.072]).T))
 wheel_min=1.307-wheel_r
 fork_r=max(np.hypot(*fork.reshape(-1,3)[:,[0,2]].T))
 hand_r=hypot(hand[:,:,0].max(),.072+wheel_r)
 lower=min(ymin,wheel_min,fork[:,:,1].min())
 upper=max(ymax,1.307+wheel_r,fork[:,:,1].max())
 foot_r=max(np.hypot(*floor.reshape(-1,3)[:,[0,2]].T))
 full_r=max(span,hand_r,fork_r,foot_r)
 station_x=1.28-.32
 side_gap=station_x-max(reach,hand[:,:,0].max(),fork[:,:,0].max(),floor[:,:,0].max())
 assert min(ymin-drum,wheel_min-drum,pan,hub,hood,hand[:,:,0].min()-reach,side_gap)>0
 assert full_r<1.539 and upper<3.017
 return dict(file=f.name,negative_degrees=-8,positive_degrees=36,max_y=upper,barrel_min_y=ymin,full_yaw_radius=full_r,foot_max_y=drum,lowest_moving_y=lower,barrel_half_x=reach,barrel_half_y=r,cradle_max_z=fork[:,:,2].max(),hood_min_projected_z_gap=hood,cradle_tris_checked=len(fork),cradle_to_transit_min_axis_margin=min(separation),cradle_to_wheel_x_gap=hub,stone_to_cradle_y_gap=pan,wheel_max_r=wheel_r,wheel_min_y=wheel_min,player_station_min_x_gap=side_gap)
rows=[envelope(f)for f in sorted((D/'glb').glob('*.glb'))+list((D/'collision').glob('*.glb'))]
assert len(rows)==4
(D/'qa'/'envelope.json').write_text(json.dumps(rows,indent=2))
print(rows[0],rows[-1])
