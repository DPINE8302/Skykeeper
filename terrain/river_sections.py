"""Cross sections of the exported grid, with distances in metres, looking downstream."""
import csv
from pathlib import Path
import sys

import numpy as np
from river import line, trunk, mill, falls, inlet_arm

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
h,w = [np.fromfile(root/(n+'.raw'),'<u2').reshape(2049,2049)*(1600/65535)
       for n in ('Relief','Water')]


def sample(grid,x,z):
    # Same diagonal as the triangles in Surface.CreateWater. Never interpolate
    # over a missing water quad when looking for a neighbouring channel.
    ix,iz = x/4+1024,z/2.25+1024
    i,j = ix.astype(int), iz.astype(int)
    u,v = ix-i,iz-j
    a,b,c,d = grid[j,i],grid[j+1,i],grid[j,i+1],grid[j+1,i+1]
    y = np.where(u>v, a+(c-a)*u+(d-c)*v, a+(b-a)*v+(d-b)*u)
    return np.where((a*b*c*d)==0,0,y)


def measure(name, guide):
    s, path, _ = line(guide)
    u = np.arange(0,s[-1],10.)
    points = path(u)
    x,z = points.T
    tangent = path(u,1)
    norm = np.linalg.norm(tangent,axis=1)
    tx,tz = (tangent/norm[:,None]).T
    curvature = (tx*path(u,2)[:,1]-tz*path(u,2)[:,0])/norm**2
    stage = sample(w,x,z)
    ground = sample(h,x,z)
    probes = path(np.arange(0,s[-1],2.)).T
    levels = sample(w,*probes)
    clearance = levels-sample(h,*probes)
    print(name, 'minimum centre depth',round(clearance.min(),3), 'max uphill step',round(np.diff(levels).max(),3))
    if len(sys.argv)==1:
        assert clearance.min()>.45 and np.diff(levels).max()<.001
    mid = 400
    across = np.arange(-mid,mid+1)*.5
    px,pz = x[:,None]-tz[:,None]*across,z[:,None]+tx[:,None]*across
    depths = sample(w,px,pz)-sample(h,px,pz)
    # Stop at the first shoreline even if a second channel lies beyond.
    def bank(sign):
        d = depths[:,mid::sign]
        assert (d<=0).any(axis=1).all() and (d[:,0]>0).all()
        j = np.argmax(d<=0,axis=1)
        # A half-metre interval may cross the diagonal at the lip of the
        # falls. Refine the zero on the actual pair of triangulated surfaces.
        low,high=.5*(j-1),.5*j
        for _ in range(13):
            r=(low+high)*.5
            bx,bz=x-tz*r*sign,z+tx*r*sign
            wet=sample(w,bx,bz)>sample(h,bx,bz)
            low,high=np.where(wet,r,low),np.where(wet,high,r)
        radius=(low+high)*.5
        run = sign*(radius+10)
        rise = sample(h,x-tz*run,z+tx*run)-sample(w,x-tz*radius*sign,z+tx*radius*sign)
        return radius,rise
    left,lr = bank(1)
    right,rr = bank(-1)
    clip = (across<=left[:,None])&(across>=-right[:,None])
    deep = np.where(clip,depths,0)
    widths = left+right
    peak = deep.max(axis=1)
    offsets = across[deep.argmax(axis=1)]
    slope = -100*np.diff(stage)/np.linalg.norm(np.diff(points,axis=0),axis=1)
    result = []
    for j,(a,b) in enumerate(points):
        tile = chr(65+int((a+4096)//512))+str(9-int((b+2304)//512))
        reach = name
        if name=='main':
            y=stage[j]
            reach = ('source' if y>=1007 else 'ice' if y>545 else 'valley' if y>318 else
                     'orchard' if y>291 else 'rapids' if y>163 else 'lower' if y>146 else 'inlet')
        values = [a,b,stage[j],ground[j],stage[j]-ground[j],left[j],right[j],
                  widths[j],peak[j],offsets[j],lr[j],rr[j],curvature[j]*1000]
        result.append([name,reach,tile,int(u[j])]+[round(float(v),3) for v in values]+
                      ([round(float(slope[j]),3)] if j<len(slope) else [''])+[round(tx[j],7),round(tz[j],7)])
    return result


rows = measure('main',trunk)+measure('mill',mill)+measure('falls',falls)
header = ['river','reach','tile','guide_m','x','z','stage_m','bed_m','centre_depth_m',
          'left_m','right_m','width_m','max_depth_m','deepest_left_m','left_rise10_m',
          'right_rise10_m','curvature_per_km','next_drop_pct','unit_x','unit_z']
for name in dict.fromkeys(row[1] for row in rows):
    subset = [r for r in rows if r[1]==name]
    width,depth = np.array([[r[11],r[12]] for r in subset]).T
    print(name,len(subset),'width and depth P05 / median / P95',
          np.round(np.percentile([width,depth],[5,50,95],axis=1).T,2).tolist())
    if len(sys.argv)==1 and name in ('valley','orchard','mill'):
        assert np.ptp(np.percentile(width,[5,95]))>10 and np.ptp(np.percentile(depth,[5,95]))>1.5
bends = [r for r in rows if r[1] in ('valley','orchard','lower','mill') and abs(r[16])>4]
outside = np.mean([r[13]*r[16]<0 for r in bends])
print('Deepest side outside bend',round(outside*100,2),'percent of',len(bends))
if len(sys.argv)==1:
    assert outside>.7
    a = np.arange(-86,90,2)
    b = inlet_arm(a)
    x,z = -2041-.833*a-.553*b,-1480-.553*a+.833*b
    water = sample(w,x,z)
    pocket = water-sample(h,x,z)
    assert np.diff(water).max()<.001 and pocket.min()>1
    print('Side arm minimum depth',round(pocket.min(),3),'largest rise',round(np.diff(water).max(),3))
    # Both arms must clear the connected gravel bar at the inlet.
    for a in range(-12,13,2):
        b = np.array([-36.,-13.,6.])
        x,z = -2041-.833*a-.553*b,-1480-.553*a+.833*b
        side,bar,main = sample(w,x,z)-sample(h,x,z)
        assert side>.6 and bar<0 and main>.6, (a,side,bar,main)
    with open(root/'river_sections.csv','w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)
