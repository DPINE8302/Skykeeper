def radial(a):return (X*cos(a)+Y*sin(a),-X*sin(a)+Y*cos(a),Z)
def cut_arc(m,center,r,R,bot,top,k,angles,recess=0,loop=False):
 # Variable-depth rim, cut directly into the mesh. Marks are not decals.
 rows=[]; segs=[]; start=0
 for theta,amount in angles:
  u,v,_=radial(theta);z=top-amount*recess
  shape=[(r,bot),(R,bot),(R,z),(r,z)]
  pts=[m.vert(center+u*s+t*Z)for s,t in shape]
  segs.append((theta,amount,shape));rows.append(pts)
 for i in range(len(angles)-1+int(loop)):
  j=(i+1)%len(rows)
  a=rows[i];b=rows[j];ang1,k1,s1=segs[i];ang2,k2,s2=segs[j];angle=(ang2-ang1)%TAU
  for l in range(4):
   f=(l+1)%4
   ids=[a[l],b[l],b[f],a[f]]
   dx=(r+R)*.5*angle if l%2==0 else s1[l][0]*angle
   if l==2: dx=hypot(dx,recess*(k2-k1))
   uv=[(0.,0.),(dx,0.),(dx,hypot(s2[f][0]-s2[l][0],s2[f][1]-s2[l][1])),(0,hypot(s1[f][0]-s1[l][0],s1[f][1]-s1[l][1]))]
   mat=J if l==2 and min(k1,k2)>.9 else G if l==2 and max(k1,k2)>.01 else k
   m.face(ids,uv,mat,False)
 if not loop:
  m.face(rows[0],segs[0][-1],k);m.face(rows[-1][::-1],segs[-1][-1][::-1],k)
def arc(m,o,r,R,bot,top,k,low,hi,n):
 cut_arc(m,o,r,R,bot,top,k,[(low+i*(hi-low)/n,0)for i in range(n+1)])
def notch(a,halfwidth):
 return [(a+halfwidth*q,w)for q,w in [(-1.44,0),(-1,1),(1,1),(1.44,0)]]
def star(m,p,ax,rad,num=4,d=.002,mat=G):
 pts=[((rad if i%2==0 else rad*.267)*cos(i*pi/num),(rad if i%2==0 else rad*.267)*sin(i*pi/num)) for i in range(2*num)]
 m.panel(p,ax,pts,d,mat)
def letter(m,text,centre,dim,axis,k,d):
 # Hand-built raised register. Seven tapered strokes, deliberately separated at junctions.
 u,v,w=axes(axis);full=dim*.61
 font=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
 for j,ch in enumerate(text):
  x=centre+(j-(len(text)-1)/2)*full*u
  for index in font[int(ch)]:
   ox,oy,rot={'a':(0,.5,0),'b':(.222,.25,1),'c':(.222,-.25,1),'d':(0,-.5,0),'e':(-.222,-.25,1),'f':(-.222,.25,1),'g':(0,0,0)}[index]
   m.box(x+dim*(ox*u+oy*v),(dim*(.40 if rot else .348),.090*dim,d),k,(v,-u,w) if rot else (u,v,w))
def pin(m,p,r,d,n,mat=G):
 m.cyl(p,'z',r,d,n,mat,level(d*.10,0,0))
 if not L:
  m.box(p+Z*(.49*d),(1.18*r,.202*r,.26*d),B)
