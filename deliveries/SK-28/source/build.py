"""SK-28 • Waterworks • Blender 4.3.2 • metres.
Blender +X along span, +Z vertical. glTF +Y vertical, front +Z.
"""
import sys
from pathlib import Path
from mathutils import Vector as V
import bpy,bmesh,math,random,json
from math import tau,sin,cos
from hashlib import sha1
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('BRG-02','BRG-06')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.frame_start=1;sc.frame_end=241;sc.render.fps=24
def prop_atlas():
    m=bpy.data.materials.new('MAT-01.Span');m.use_nodes=True;m.use_backface_culling=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    s=nodes.get('Principled BSDF')
    def img(kind,y):
        t=nodes.new('ShaderNodeTexImage');t.location=(-1060,y);t.image=bpy.data.images.load(str(base/'maps'/f'Span_{kind}.png'))
        if kind!='base':t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        return t.outputs[0]
    v=nodes.new('ShaderNodeVertexColor');v.layer_name='Tints';v.location=(-740,250)
    mul=nodes.new('ShaderNodeMixRGB');mul.location=(-350,470);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
    link(img('base',555),mul.inputs[1]);link(v.outputs[0],mul.inputs[2]);link(mul.outputs[0],s.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-596,46);link(img('orm',119),sep.inputs[0]);link(sep.outputs[1],s.inputs['Roughness']);link(sep.outputs[2],s.inputs['Metallic'])
    nr=nodes.new('ShaderNodeNormalMap');nr.location=(-594,-271);nr.inputs['Strength'].default_value=.77;link(img('normal',-293),nr.inputs[1]);link(nr.outputs[0],s.inputs['Normal'])
    m['primary']='MAT-01';m['accent']='MAT-04 + MAT-03 small fittings';m['texelsPerMetre']=512
    return m
mat=prop_atlas()
def empty(name,par=None,loc=(0,0,0)):
    q=bpy.data.objects.new(name,None);sc.collection.objects.link(q);q.parent=par;q.location=loc;q.empty_display_size=.055
    return q
root=empty(key);root['catalogue']='R1';root['grade_m']=0.
sockets=[]
def socket(k,p):sockets.append(empty("SOCKET_"+k,root,p))
from math import pi
arch=key=='BRG-02'
BANDS={'ash':(.344,.990),'lapis':(.134,.273),'brass':(.009,.116)}
def orient(ps,kind):
    # Pick an in-plane grain basis that fits and preserves the true polygon area.
    cap=BANDS[kind][1]-BANDS[kind][0];n=ps[0]*0.
    for a,b in zip(ps,ps[1:]+ps[:1]):n+=a.cross(b)
    n.normalize()
    for i in sorted(range(len(ps)),key=lambda i:-(ps[i]-ps[i-1]).length):
        u=(ps[i]-ps[i-1]).normalized();v=n.cross(u).normalized()
        coord=[((p-ps[0]).dot(u),(p-ps[0]).dot(v))for p in ps]
        lo=min(x for x,y in coord);w=max(x for x,y in coord)-lo;bt=min(y for x,y in coord);h=max(y for x,y in coord)-bt
        if h<cap*4 and w<3.90:return [(x-lo,y-bt)for x,y in coord],w,h
    raise ValueError((kind,ps))
def create(name,vs,faces,kind='ash',tint=.92,collision=False):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update()
    assert not me.validate(),name
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>1.e-11,name
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.parent=root if collision else part
    if collision:return o
    me.materials.append(mat);me.uv_layers.new(name='Trim512');me.color_attributes.new(name='Tints',type='FLOAT_COLOR',domain='CORNER')
    uv=me.uv_layers.get('Trim512');color=me.color_attributes.get('Tints')
    rng=random.Random(int(sha1(name.encode()).hexdigest()[:12],16))
    lo,hi=BANDS[kind]
    for face in me.polygons:
        points=[me.vertices[v].co for v in face.vertices]
        ab,w,h=orient(points,kind)
        x0=rng.uniform(.012,.988-w/4);y0=rng.uniform(lo,hi-h/4)
        if kind=='ash' and abs(h-.12)<.00008:y0=.3010546875
        for i,(a,b)in zip(face.loop_indices,ab):
            uv.data[i].uv=(x0+a*.25,y0+b*.25)
            x,y,z=me.vertices[me.loops[i].vertex_index].co
            damp=max(0,min(1,(.74-z)*1.53)) if arch and kind=='ash' else 0
            stain=1-.06*max(0,-face.normal.z) if kind=='ash' else 1
            t=tint*stain
            color.data[i].color=(min(1,t*(1-.47*damp)),min(1,t*(1-.39*damp)),min(1,t*(1-.53*damp)),1)
    return o
def boxloop(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def prism(name,poly,a,b,axis='Y',kind='ash',tint=.92,bev=0,collision=False):
    # Straight prism, optional two deliberately cut arrises. All profile faces remain planar.
    points=[V((x,z))for x,z in poly]
    if sum(p.cross(q) for p,q in zip(points,points[1:]+points[:1]))<0:points.reverse()
    n=len(points);rings=[(a,points),(b,points)]
    if bev>0 and tier==0:
        bevel=min(abs(b-a)*.30,bev)
        inset=[]
        for i,p in enumerate(points):
            rev=(points[i-1]-p).normalized();fwd=(points[(i+1)%n]-p).normalized()
            if abs(rev.cross(fwd))<1e-6:bis=V((-fwd.y,fwd.x))
            else:bis=(rev+fwd)/abs(rev.cross(fwd))
            inset.append(bis)
        for i,p in enumerate(points):
            d=(p-points[i-1]);loss=(inset[i-1]-inset[i]).dot(d.normalized())
            if loss>0:bevel=min(bevel,d.length*.48/loss)
        if bevel>.00007:
            thin=[p+bevel*off for p,off in zip(points,inset)];dc=math.copysign(bevel,b-a)
            rings=[(a,thin),(a+dc,points),(b-dc,points),(b,thin)]
    verts=[(p.x,t,p.y) if axis=='Y' else (p.x,p.y,t) if axis=='Z' else (t,p.x,p.y) for t,g in rings for p in g]
    faces=[list(range(n)),list(range(len(verts)-n,len(verts)))]
    for u in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n;faces.append([u*n+i,u*n+j,(u+1)*n+j,(u+1)*n+i])
    return create(name,verts,faces,kind,tint,collision)
def block(name,x0,x1,y0,y1,z0,z1,tint=.91,b=.0,k='ash',axis='Y'):
    if axis=='Y':return prism(name,boxloop(x0,x1,z0,z1),y0,y1,axis,k,tint,b)
    if axis=='Z':return prism(name,boxloop(x0,x1,y0,y1),z0,z1,axis,k,tint,b)
    return prism(name,boxloop(y0,y1,z0,z1),x0,x1,axis,k,tint,b)
def disk(name,x,y,r,a,b,axis,kind='brass',sides=16,tint=.97,bevel=0):
    prism(name,[(x+r*math.cos(tau*i/sides),y+r*math.sin(tau*i/sides))for i in range(sides)],a,b,axis,kind,tint,bevel)
def star(name,x,z,r,y0,y1,axis='Y',rays=8):
    def p(t,u):return (x+r*u*math.sin(t),z+r*u*math.cos(t))
    for i in range(rays):
        a=tau*i/rays;ll=1 if i%2==0 else .72
        if axis=="Z":ll/=abs(math.sin(a))+abs(math.cos(a))
        prism(name+str(i),[p(a,.20),p(a+.25,.42),p(a,ll),p(a-.25,.42)],y0,y1,axis,'brass',.99)
    disk(name+' sun',x,z,r*.31,y0,y1,axis,'brass',12)
N=19
def arc(i,t=0.):
    a=pi*i/N
    return ((2.96+t)*math.cos(a),.35+(2.19+t)*math.sin(a))
def ringseg(i,u,v):
    return [arc(i,u),arc(i+1,u),arc(i+1,v),arc(i,v)]
def barrel():
    # The intrados is a shared 19-segment silhouette, including the simplified collider.
    for i in range(N):
        p,q=arc(i),arc(i+1);a,b=arc(i,.34),arc(i+1,.34)
        if tier==2:
            prism('Arch web.%02d'%i,[p,q,(q[0],3.),(p[0],3.)],-1.289,1.289,tint=.873)
            continue
        field=[ringseg(i,0,.34)]
        for j,(y0,y1) in enumerate([(-1.289,-.48),(-.48,.48),(.48,1.289)] if not tier else [(-1.289,1.289)]):
            prism('Vault.%02d.%d'%(i,j),field[0],y0,y1,tint=.73+.17*((i*13+j*3)%11)/11,bev=.012)
        # Full-height backing panel at each station. The two visible spandrels step outward.
        prism('Haunch.%02d'%i,[a,b,(b[0],3.),(a[0],3.)],-1.277,1.277,tint=.78)
        for s,n in [(-1,'Front'),(1,'Rear')]:
            label=n+'%02d'%i
            raised=.069 if i==N//2 else 0
            prism(label+' voussoir',ringseg(i,0,.34),s*1.285,s*(1.378+raised),tint=.868+.105*((i*7+1)%11)/11,bev=.011)
            if i!=N//2:
                prism(label+' enamel',ringseg(i,.083,.266),s*1.374,s*1.393,kind='lapis',tint=.77+.19*((i*7)%11)/10,bev=.003)
                if not tier:
                    for j,k in enumerate([.064,.268]):
                        prism(label+' binding.'+str(j),ringseg(i,k,k+.019),s*1.375,s*1.401,kind='brass',tint=.90)
                    # Golden radial index at the masonry junction.
                    p=arc(i,.078);q=arc(i,.269);u=arc(i+.031,.269);v=arc(i+.031,.078)
                    prism(label+' index',[p,q,u,v],s*1.392,s*1.403,kind='brass')
                    if i%2:
                        def pt(j,h):
                            a,b=arc(i,h),arc(i+1,h);return (a[0]*(1-j)+b[0]*j,a[1]*(1-j)+b[1]*j)
                        prism(label+' lozenge',[pt(.5,.115),pt(.35,.175),pt(.5,.235),pt(.65,.175)],s*1.392,s*1.397,kind='brass')
            else:
                disk(n+' boss',0,2.72,.144,s*1.445,s*1.468,'Y','brass',16 if not tier else 8,.99,.004)
                disk(n+' crown lapis',0,2.72,.125,s*1.462,s*1.476,'Y','lapis',16 if not tier else 8)
                if not tier:star(n+' axial ray',0,2.72,.106,s*1.474,s*1.487)
    # LOD2 web at each spring includes adjoining abutment, not a separate pier SKU.
    for sign,side in ((-1,'West'),(1,'East')):
        if tier==2:
            block(side+' abutment',2.96*sign,4.5*sign,-1.284,1.284,0,3.,.85)
            block(side+' shoe',2.96*sign,4.5*sign,-1.50,1.50,0,.35,.68)
            continue
        block(side+' plinth',2.96*sign,4.5*sign,-1.50,1.50,0,.35,.86,.014)
        block(side+' spandrel base',3.30*sign,4.5*sign,-1.277,1.277,.35,3,.82)
def clip(poly,A,B):
    # Upper/right halfplane of the outer ring. Clip masonry courses to the actual extrados.
    x,z=A;dx=B[0]-x;dz=B[1]-z
    dist=lambda q:(q[0]-x)*dz-(q[1]-z)*dx
    res=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        u,v=dist(a),dist(b)
        if u>=-1.e-10:res.append(a)
        if u*v<-1.e-13:
            h=u/(u-v);res.append((a[0]+(b[0]-a[0])*h,a[1]+(b[1]-a[1])*h))
    return res
def stonework():
    # Horizontal courses: offset along X from the calculated stone-to-arch intersections.
    if tier==2:
        for s in (-1,1):
            for i in range(N):prism('Blue arc',ringseg(i,.055,.275),1.288*s,1.302*s,kind='lapis')
        return
    for side in (-1,1):
        for s in (-1,1):
            for j in range(6):
                z=.35+.415*j;h=z+.415
                xstarts=[0,.89,1.71,2.57,3.42,4.5] if j%2 else [0,.49,1.24,2.04,2.98,3.87,4.5]
                for k,(a,b) in enumerate(zip(xstarts,xstarts[1:])):
                    strips=[]
                    # In each rectangular cell walk up the boundary at each change in the ellipse segment.
                    bounds=sorted(set([z,h]+[arc(i,.34)[1]for i in range(10)if z<arc(i,.34)[1]<h]))
                    for u,v in zip(bounds,bounds[1:]):
                        poly=boxloop(a,b,u,v)
                        i=next((i for i in range(9)if arc(i,.34)[1]-.00001<.5*(u+v)<arc(i+1,.34)[1]+.00001),None)
                        if i is not None:poly=clip(poly,arc(i,.34),arc(i+1,.34))
                        if len(poly)>2:strips.append(poly)
                    if not strips:continue
                    # Chain left edge bottom to top; right edge stays vertical. Adjacent slices in one block.
                    pts=sorted(set((round(x,7),round(zp,7))for p in strips for x,zp in p),key=lambda p:(p[1],p[0]))
                    lo=pts[0][1];hi=pts[-1][1]
                    if hi-lo<.003:continue
                    left=[]
                    for y in sorted(set(p[1]for p in pts)):
                        pt=(min(px for px,hz in pts if hz==y),y)
                        if len(left)>1 and abs(left[-1][0]-pt[0])<.00001 and abs(left[-2][0]-pt[0])<.00001:left.pop()
                        left.append(pt)
                    poly=[(b,lo),(b,hi)]+[q for q in reversed(left)if abs(q[0]-b)>.00001]
                    if len(poly)<3:continue
                    lab=('E'if side>0 else 'W')+('N'if s>0 else 'S')+'.%d.%d'%(j,k)
                    value=.765+.194*((k*7+j*5)%13)/12
                    prism(lab,[(side*x,y)for x,y in poly],1.275*s,1.326*s,tint=value,bev=.01)
            # Spring cap, ornamental pendant and sealed lapis public-works plaque.
            x=3.91*side
            block('Quoin',x-.294,x+.294,1.30*s,1.428*s,.35,2.85,.88,.017)
            for y,h,w,d in [(.35,.137,.826,1.473),(.487,.153,.683,1.453),(2.577,.119,.693,1.464),(2.696,.144,.78,1.489)]:
                block('Quoin trim',x-w*.5,x+w*.5,1.31*s,d*s,y,y+h,.93,.012)
            if not tier:
                for y in [1.02,1.44,1.86]:
                    block('Quoin course',x-.308,x+.308,1.41*s,1.433*s,y,y+.024,.70,.002)
                block('Cornice gold',x-.343,x+.343,s*1.45,s*1.48,2.66,2.69,.83,.004,'brass')
            for i,(w,a,b,lo,k) in enumerate([(.203,1.429,1.445,1.09,'brass'),(.181,1.444,1.457,1.135,'lapis')]):
                prism('Pendant '+str(i),[(x-w,lo),(x,lo+.149),(x+w,lo),(x+w,2.574-i*.022),(x-w,2.574-i*.022)],s*(a-.003),s*b,kind=k,tint=.95)
            disk('Finder',x,2.055,.123,s*1.45,s*1.469,'Y','brass',16 if not tier else 8)
            if not tier:
                disk('Finder iris',x,2.055,.108,s*1.466,s*1.478,'Y','lapis',16)
                star('Finder ray',x,2.055,.101,s*1.475,s*1.487)
                for i in [-1,1]:
                    disk('Cotter',x+i*.143,2.47,.02,s*1.453,s*1.483,'Y','brass',6)
                    block('Fold',x+i*.09-.008,x+i*.09+.008,s*1.454,s*1.46,1.38,1.78,.84,0,'brass')
    # Crown band is the continuous raised edge of the structural receiver.
    for s in (-1,1):
        for j in range(9):
            x=j-4.5
            block('Receiver',x,x+1,1.275*s,1.41*s,2.84,3.,.87+(.066 if j%2 else 0),.01)
            if not tier:block('Gilding',x,x+1,1.407*s,1.427*s,2.857,2.879,.9,.003,'brass')
def deck():
    # A load-spreading slab above three integral bearing ribs. Flat walking plane 0.400 m.
    for x in (-.75,.75):
        for y in (-.685,.685):
            block('Soffit',x-.75,x+.75,y-.685,y+.685,.093,.33,.845,.008,axis='Z')
    for x in (-1.365,0.,1.365):
        block('Full bearing',x-.135,x+.135,-1.5,1.5,0.,.12,.783,.006,axis='Y')
    if tier==2:
        block('Walk',-1.5,1.5,-1.081,1.081,.329,.4,.931,0,axis='Z')
        for s in (-1,1):
            block('Rim',-1.5,1.5,s*1.367,s*1.5,.074,.329,.82)
            block('Inlay',-1.5,1.5,s*1.081,s*1.243,.326,.397,.91,0,'lapis')
            block('Coping',-1.5,1.5,s*1.243,s*1.50,.329,.40,.89)
        return
    tones=[.828,.871,.952,.819,.906,.994]
    # Four paving courses. Two central rows contain an uninterrupted sun-map square.
    for s in (-1,1):
        for row in range(2):
            lo=.5*row;hi=lo+.50
            for l in (-1,1):
                xs=[.501,.973,1.5] if not row else [0,.346,.968,1.5]
                for j,(a,b) in enumerate(zip(xs,xs[1:])):
                    block('Flag',l*a,l*b,s*lo,s*hi,.322,.40,tones[(j+row*2+s+l)%6],.005,'ash','Z')
        # Fitted lapis bands use individually registered, weathered border stones.
        for tile in range(6):
            x=-1.5+tile*.5
            block('Cheek',x,x+.50,s*1.,s*1.081,.320,.40,.751,.004,'ash','Z')
            block('Mosaic',x,x+.50,s*1.081,s*1.243,.32,.397,.87+.08*(tile%2),.004,'lapis','Z')
            block('Coping',x,x+.50,s*1.243,s*1.50,.286,.40,tones[(tile+3)%6],.007,'ash','Z')
            if not tier:
                for v in (1.09,1.219):
                    block('Gilt line',x,x+.50,s*v,s*(v+.016),.395,.40,.98,.001,'brass','Z')
                for j in range(2):
                    u=x+.125+.25*j
                    prism('Guide',[(u-.086,s*1.161),(u,s*1.209),(u+.086,s*1.161),(u,s*1.114)],.395,.4,'Z','brass',.953,.001)
        # Four distinctly darker lapis facing blocks between projecting limestone corbels.
        for i in range(4):
            x=i*.75-1.5
            block('Apron',x,x+.75,s*1.36,s*1.457,.106,.303,.90,.006)
            block('Fillet',x,x+.75,s*1.451,s*1.478,.132,.26,.89,.003,'lapis')
            if not tier:
                for h in [.13,.245]:
                    block('Ledger',x,x+.75,s*1.47,s*1.483,h,h+.017,.91,.002,'brass')
                for j in range(2):
                    u=x+.21+j*.33
                    prism('Eye',[(u-.081,.197),(u,.234),(u+.081,.197),(u,.16)],s*1.475,s*1.485,'Y','brass',.85)
        for x in (-1.39,-.75,0,.75,1.39):
            prism('Corbel',[(x-.058,.066),(x+.058,.066),(x+.089,.248),(x+.099,.30),(x-.099,.30),(x-.089,.248)],s*1.364,s*1.493,bev=.008)
            if not tier:
                disk('Crampon',x,.201,.036,s*1.492,s*1.50,'Y','brass',8)
        for x in (-.680,.680):
            # Inset below the load plane; underside has a recessed diamond cutter mark.
            block('Dripstone',x-.55,x+.55,s*1.207,s*1.315,.043,.107,.822,.006,'ash','Z')
            if not tier:
                for y in (.117,.998):
                    block('Coffer apron',x-.456,x+.456,s*y,s*(y+.086),.047,.11,.86,.006,'ash','Z')
                for u in (-.446,.446):
                    block('Return',x+u-.036,x+u+.036,s*.197,s*.998,.047,.105,.804,.005,'ash','Z')
                prism('Mason stone',[(x-.247,s*.596),(x,s*.827),(x+.247,s*.596),(x,s*.365)],.066,.102,'Z','ash',.719,.009)
                prism('Mason mark',[(x-.094,s*.596),(x,s*.713),(x+.094,s*.596),(x,s*.479)],.057,.069,'Z','lapis',.72)
    # Recessed compass. Slight 2–8 mm inset below the true deck datum to prevent z-fighting.
    block('Compass bed',-.501,.501,-.501,.501,.32,.392,.897,0,'ash','Z')
    def diamond(d):return [(0.,-d),(d,0.),(0.,d),(-d,0.)]
    for s in (-1,1):
        for j in (-1,1):
            prism('Gnomon field',[(s*.494,0),(s*.494,j*.494),(0,j*.494)],.383,.399,'Z','ash',.941,.003)
    for i in range(4):
        a,b=[diamond(d)[i]for d in (.495,.456)]
        c,d=[diamond(d)[(i+1)%4]for d in (.456,.495)]
        prism('Outer gilding',[a,b,c,d],.384,.4,'Z','brass',.89,.002)
        prism('Glazed quarter',[(0,0),b,c],.384,.394,'Z','lapis',.886+.03*(i%2),.002)
    if not tier:
        star('Compass rose',0,0,.42,.391,.4,'Z',16)
        # Outer ray through each point; tiny diamond knots at field corners.
        for a in (-1,1):
            for b in (-1,1):
                x=a*.352;y=b*.352
                prism('Corner pip',[(x+u,y+v)for u,v in diamond(.084)],.395,.40,'Z','lapis',.88)
    else:star('Compass rose',0,0,.419,.39,.40,'Z',8)
def static():
    if arch:
        poly=[(-4.5,0.),(-2.96,0.)]+[arc(i)for i in reversed(range(N+1))]+[(2.96,0.),(4.5,0.),(4.5,3.),(-4.5,3.)]
        return prism('Static_'+key+'_Opening',poly,-1.30,1.30,collision=True)
    else:return prism('UCX_'+key+'_Walk',boxloop(-1.5,1.5,0.,.4),-1.5,1.5,collision=True)
if arch:
    for side,x in [('W',-3.73),('E',3.73)]:socket('PLINTH_'+side,(x,0,0))
    for id,x in [('W',-3.),('C',0),('E',3.)]:socket('DECK_'+id,(x,0,3.))
else:
    for side,x in [('W',-1.5),('E',1.5)]:socket('SNAP_'+side,(x,0,0));socket('PATH_'+side,(x,0,.4))
tiers=[]
for tier in range(3):
    parent=empty(key+'_LOD'+str(tier),root);tiers.append(parent)
    part=empty('Assembly_'+str(tier),parent)
    if arch:barrel();stonework()
    else:deck()
    print('COUNT',key,tier,len(part.children),sum(len(f.vertices)-2 for o in part.children for f in o.data.polygons),flush=True)
col=static();col.hide_render=True;col.display_type='WIRE'
for t in tiers[1:]:
    for m in t.children_recursive:m.hide_set(True);m.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(base/'source'/(key+'.blend')),compress=True)
def emit(suffix,targets,motion):
    sc.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
    for t in [root]+targets:t.hide_set(False);t.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(base/'models'/(key+suffix+'.glb')),export_format='GLB',use_selection=True,
        export_texcoords=True,export_normals=True,export_tangents=True,export_image_format='AUTO',export_vertex_color='ACTIVE',export_extras=True,
        export_yup=True,export_animations=motion,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_force_sampling=True,export_frame_range=True,
        export_copyright='Skykeeper Refresh | Kai | SK-28')
for i,t in enumerate(tiers):
    for part in t.children:
        bpy.ops.object.select_all(action='DESELECT')
        for o in [part]+list(part.children):o.hide_set(False);o.hide_render=False
        for o in part.children:o.select_set(True)
        bpy.context.view_layer.objects.active=part.children[0]
        bpy.ops.object.join()
        o=bpy.context.object;o.name=part.name+'_mesh'
        tmod=o.modifiers.new('Triangulate exports','TRIANGULATE')
        bpy.ops.object.modifier_apply(modifier=tmod.name)
    emit('' if not i else '_LOD'+str(i),[t]+list(t.children_recursive)+(sockets if not i else []),False)
emit('_Collision',[col],False)
