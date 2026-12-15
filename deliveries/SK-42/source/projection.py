"""Measure the meridian shaft and read both rings through the actual LOD0 GLB."""
from motion import *
with tempfile.TemporaryDirectory() as temp:
 so=Path(temp)/'ray.so'
 subprocess.run(['g++','-O3','-fPIC','-shared',str(D/'source'/'projection.cpp'),'-o',str(so)],check=True)
 ray=C.CDLL(str(so))
V=C.c_void_p;I=C.c_int;F=C.c_double
ray.line_screen.argtypes=[V,I,F,F,V,I,I,F,F];ray.first_hit.argtypes=[V,I,V,I,F,V]
ray.line_screen.restype=None;ray.first_hit.restype=None
def triangles(parts):return np.ascontiguousarray(np.concatenate([p[i]for p,n,uv,i,im in parts]),dtype='float64')
def mask(parts,dx,fall):
 w,h=136,2600;m=np.ones((h,w),np.uint8);tri=triangles(parts)
 ray.line_screen(tri.ctypes.data,len(tri),dx,fall,m.ctypes.data,w,h,.0005,.001)
 return m
def rays():
 out=[];results=[]
 poses=[('Open path',0.,0.,0.,0.),('First light',0.,1.38,34.,-28.),('Off axis',.38,1.38,34.,-28.),('Low light',0.,.44,34.,-28.)]
 for desc,dx,fall,halo,witness in poses:
  m=mask(pose(0,halo,witness),dx,fall);out.append(m);idx=np.flatnonzero(np.any(m,axis=1))
  bins=m.sum(axis=1)*.5
  row=dict(case=desc,dx=dx,fall=fall,halo=halo,witness=witness,screen=[m.shape[1],m.shape[0]],through_samples=int(m.sum()),maximum_width_mm=float(np.max(bins)),width_at_y0p500_mm=float(bins[799]),clear_area_m2=round(m.sum()*.0005*.001,8),clear_span_y=[(1299-idx[-1])*.001,(1300-idx[0])*.001] if len(idx)else None)
  if fall and row['clear_span_y']:row['floor_Z_extremes']=[round((1.612+y)/fall,5)for y in row['clear_span_y']]
  results.append(row)
 assert results[0]['maximum_width_mm']==28 and results[1]['width_at_y0p500_mm']==28 and results[1]['through_samples']>75000
 print(results,flush=True)
 im=Image.new('RGB',(1690,1250),'#f9f5ec');g=ImageDraw.Draw(im)
 def txt(*args):title(g,*args)
 txt(54,42,'MERIDIAN SLIT    /    Transmission study',43)
 txt(54,124,'Computed light masks from the LOD0 geometry. Gold cells are open; dark cells meet at least one triangle.',23,'#296e75')
 txt(1623,65,'AST–07     /     LIGHT THROUGH Z',21,'#9e6429','ra')
 for i,((desc,dx,dy,a,b),m,v) in enumerate(zip(poses,out,results)):
  y=197+i*214
  txt(54,y,desc,27,'#183346')
  txt(54,y+47,f'D = ({dx:g}, −{dy:g}, +1)',19,'#82501f')
  txt(54,y+80,f'Widest   {v["maximum_width_mm"]:.1f} mm',20)
  txt(54,y+113,f'Area   {v["clear_area_m2"]:.4f} m²',20)
  arr=np.where(m.T[::-1,:,None]>0,np.array([255,193,80]),np.array([24,49,72]))
  im.paste(Image.fromarray(arr.astype(np.uint8)).resize((1300,149),Image.Resampling.LANCZOS),(315,y))
  txt(315,y+154,'+1.300 m',17);txt(1615,y+154,'−1.300 m',17,'#223f56','ra')
  txt(965,y+154,'Centre',17,'#223f56','ma')
 txt(54,1061,'A 28 mm throat projects a narrow line, interrupted locally by the two movable rings. Horizontal extent shows height, not time.',22)
 txt(54,1118,'Median-plane grid: 0.5 mm across × 1 mm up. Cross-axis expanded for legibility. Direction ratios are illustrative, not sky calibration.',21,'#236065')
 txt(54,1174,'Bare component only; no wall, floor trim, penumbra, clouds or runtime effects. Gallery pose: 34° and −28°, clockwise as viewed.',20,'#8b582b')
 im.save(D/'qa'/'sunlight.png')
 return results
def strokes(i,k,angle):
 dim=.020 if k else .025;rad=.062 if k else .210;z=.0652 if k else .0165
 s=str(i);a=math.radians(angle);sn,cs=math.sin(a),math.cos(a)
 font=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
 for j,ch in enumerate(s):
  for f in font[int(ch)]:
   x,y=dict(a=(0,.5),b=(.222,.25),c=(.222,-.25),d=(0,-.5),e=(-.222,-.25),f=(-.222,.25),g=(0,0))[f]
   x=dim*(x+.61*(j+.5-.5*len(s)));y=rad+dim*y
   yield (cs*x+sn*y,cs*y-sn*x,z)
def registers():
 counts=[0,0];passed=[0,0];failed=[];zeye=.72
 for i in range(16):
  sec=-i*22.5
  for j in range(10):
   tri=triangles(pose(1,sec,sec-j*36));p=list(strokes(i,0,0));q=list(strokes(j,1,sec))
   targets=np.ascontiguousarray(p+q,dtype='float64');ts=np.zeros(len(targets),np.float64)
   ray.first_hit(tri.ctypes.data,len(tri),targets.ctypes.data,len(targets),zeye,ts.ctypes.data)
   for k,t in enumerate([ts[:len(p)],ts[len(p):]]):
    ok=abs(t-1)<1e-5
    passed[k]+=int(ok.sum());counts[k]+=len(t)
    if not ok.all():failed.append([i,j,k,min(t),max(t)])
 f=1080/(2*math.tan(math.radians(55)*.5))
 stats=dict(number_pairs=160,eye=[0,0,zeye],height_px=1080,vertical_FOV=55,requested_stroke_centres=counts,first_hit_matches=passed,first_misses=failed[:6],outer_cap_spacing_px=round(f*.025/(zeye-.0165),2),inner_cap_spacing_px=round(f*.020/(zeye-.0652),2),note='Each outer sector zeroed under the stationary tooth; adjust inner ring relative to that sector. Sample the centre of every extruded stroke. Not a font or player acceptance test.')
 print(stats,flush=True)
 im=Image.new('RGB',(1850,1350),'#fbf8ef');g=ImageDraw.Draw(im)
 def txt(*args):title(g,*args)
 txt(54,38,'INDEX WHEEL    /    Reading the two registers',44)
 txt(54,118,'Bring the main sector up to the fixed brass tooth. The small white point travels with that sector, not with the frame.',23,'#166669')
 txt(54,189,'OUTER    /    16 sectors, 22.5° apart',25,'#925821')
 for i in range(16):
  pic=frame(pose(1,-i*22.5,0),(0,0,1),.125,.220,False,475,232)
  x=54+(i%8)*219;y=252+(i//8)*250
  im.paste(pic.crop((14,15,218,216)),(x,y))
  txt(x+3,y+206,f'{i:02d}     /     {i*22.5:g}°',16)
 txt(54,783,'INNER    /    10 steps, 36° apart     •     outer sector parked on 0',25,'#925821')
 for j in range(10):
  pic=frame(pose(1,0,-36*j),(0,0,1),.094,.065,False,440,202)
  x=54+j*174;y=855;im.paste(pic.crop((20,3,181,193)),(x,y))
  txt(x+3,y+196,f'{j}    /    {36*j}°',17)
 txt(54,1115,'Shown: direct orthographic crops from the actual LOD0. Labels give counterclockwise turn from rest.',23)
 txt(54,1178,f'Independent visibility check from Z +0.720 m. Across 160 combinations, {sum(passed):,} / {sum(counts):,} sampled numeral stroke centres have clear paths.',22,'#215960')
 txt(54,1243,'The inner numeral can be sideways or inverted when the outer sector turns. For upright inspection rotate a separate detail view with the outer sector.',21,'#915323')
 im.save(D/'qa'/'register.png')
 return stats
if __name__=='__main__':
 data=dict(light=rays(),index=registers())
 (D/'qa'/'projection.json').write_text(json.dumps(data,indent=2))
