"""Fitted, physical joinery and masonry for the inhabited continent.

Geometry is in metres, UV axes are in the part's frame. One material key per
triangle, sharing the game renderer's 32 byte mesh stream. Level zero owns the
separate, author-selected collision shell. A set of bevels never becomes a
collection of capsule obstacles.
"""
from fabric import *
from functools import lru_cache

# Key, repeat distance in metres, metallic, perceptual roughness.
surfaces = {
    'footway':(226,1.,0,.84),
    'wet':    (244,1.63,0,.29), 'ashlar':(243,1.52,0,.66),
    'oak':    (242,1.10,0,.64), 'rubble':(241,2.38,0,.74),
    'plaster':(240,2.64,0,.78), 'pine':(239,1.16,0,.58),
    'iron':   (238,.48,.84,.49),'brass':(237,.54,.91,.32),
    'tile':   (236,.69,0,.69),  'paint':(235,1.10,0,.52),
    'mortar': (234,1.32,0,.88), 'gravel':(233,1.91,0,.85),
    'loam':   (232,2.8,0,.83),  'moss':(231,1.25,0,.86),
    'rock':   (230,4.15,0,.76), 'linen':(229,.44,0,.78),
    'bark':   (228,.94,0,.86),  'enamel':(227,.73,.09,.30)
}

class Ink(str):
    def __new__(cls,hexcode,material,grain=None,scale=1,offset=(0.,0.),rough=None):
        k,repeat,metal,r=surfaces[material]
        obj=super().__new__(cls,hexcode)
        obj.material=material
        obj.repeat=repeat*scale
        obj.grain=tuple(grain) if grain is not None else None
        obj.scale=scale
        obj.offset=tuple(offset)
        obj.rough=rough
        obj.response=k,round(255*metal),round(255*(r if rough is None else rough)),0
        return obj

def ink(c,material,grain=None,scale=1,offset=(0.,0.),rough=None):
    """Use an albedo target, lengthwise grain, relative repeat and UV origin."""
    return Ink(c,material,grain,scale,offset,rough)

def tone(c,t):
    dye='#%02x%02x%02x'%tuple(max(0,min(255,round(v*t))) for v in pigment(c))
    if isinstance(c,Ink):return ink(dye,c.material,c.grain,c.scale,c.offset,c.rough)
    if c in finish:finish.setdefault(dye,finish[c])
    return dye

@lru_cache(None)
def automatic(c):
    if c in (light,glass,water):return c
    k=finish.get(c)
    kind={253:'ashlar',249:'ashlar',251:'enamel',248:'tile',250:'oak'}.get(k)
    if c in (gold,polish):kind='brass'
    if c==mortar:kind='mortar'
    return ink(c,kind) if kind else c

class Craft(Fabric):
    def __init__(self,name):
        super().__init__(name)
        self.uvs={}
        self.normals={}
    def face(self,points,color=ash,solid=True,uv=None,normals=None):
        """Supply explicit UVs or corner normals for sweeps and organic surfaces."""
        f=len(self.polys)
        if uv is not None:self.uvs[f]=uv
        if normals is not None:
            if self.base[3]:
                normals=[(a,y,b) for x,y,z in normals for a,b in [rot(x,z,self.base[3])]]
            self.normals[f]=normals
        if isinstance(color,Ink) and color.grain is not None and self.base[3]:
            x,y,z=color.grain
            u,v=rot(x,z,self.base[3])
            color=ink(color,color.material,(u,y,v),color.scale,color.offset,color.rough)
        super().face(points,color,solid)
    def block(self,x,y,z,w,h,d,c,solid=False,yaw=0,bevel=.014,chip=.1):
        """Chamfer all twelve edges. Cut stone loses extra material at a
        vulnerable arris. Individual ends differ while bearing faces stay level.
        """
        if min(w,h,d)<.0005:return
        b=min(bevel,.215*min(w,h,d))
        if not b or c is None:return self.box(x,y,z,w,h,d,c,solid,yaw)
        if not isinstance(c,Ink):c=automatic(c)
        turn=radians(yaw)
        ca,sa=cos(turn),sin(turn)
        sx,sy,sz=w*.5,h*.5,d*.5
        rng=self.rng
        if isinstance(c,Ink):
            grain=c.grain
            if grain is None:
                grain=(ca,0,-sa) if w>=max(h,d) else ((0,1,0) if h>=d else (sa,0,ca))
            c=ink(c,c.material,grain,c.scale,(rng.random(),rng.random()),c.rough)
        if solid:self.box(x,y,z,w,h,d,None,True,yaw)
        # Paired, clockwise XZ rings. End bevels can lose a larger corner
        # without leaving an open gap under the broken arris.
        near=[];far=[]
        for dx,dz in ((-1,-1),(-1,1),(1,1),(1,-1)):
            def cut():
                v=b
                if chip:
                    v+=min(min(w,d)*.18,chip*min(w,d))*(rng.random()**3)
                return min(v,min(sx,sz)*.76)
            a,r=cut(),cut()
            def pair(amount):
                return [(dx*(sx-amount),dz*sz),(dx*sx,dz*(sz-amount))][::dx*dz]
            near.extend(pair(a));far.extend(pair(r))
        def ring(outline,dy,inset=0):
            pts=[]
            for u,v in outline:
                if inset:u*=1-inset/sx;v*=1-inset/sz
                pts.append((x+u*ca+v*sa,y+dy,z+v*ca-u*sa))
            return pts
        low=ring(near,-sy,b);foot=ring(near,-sy+b)
        cap=ring(far,sy,b);head=ring(far,sy-b)
        self.face(low[::-1],c,False);self.face(cap,c,False)
        for top,bot in ((foot,low),(head,foot),(cap,head)):
            self.plate(top,bot,c,False,False)

    def save(self,name=None,baked=True,lod=False,level=0):
        """Save this hand-modelled level, with explicit topology and a collision shell."""
        if not self.polys:return False
        name=name or self.name
        assert level in (0,1,2)
        sizes=np.fromiter((len(p)for p,c,s in self.polys),np.int32)
        assert sizes.min()>=3
        starts=np.cumsum(sizes,dtype=np.int32)-sizes
        v=np.zeros(int(sizes.sum()),DT)
        pts=v['p']
        pts[:]=[p for poly,_,_ in self.polys for p in poly]
        # Newell weights avoid unstable shading when the first few vertices
        # describe a minute corner chip or are collinear.
        nxt=np.arange(len(v),dtype=np.int32)+1
        nxt[starts+sizes-1]=starts
        vectors=pts-np.repeat(pts[starts],sizes,axis=0)
        cross=np.add.reduceat(np.cross(vectors,vectors[nxt]),starts,axis=0)
        normal=cross/np.maximum(1e-12,np.linalg.norm(cross,axis=1)[:,None])
        bad=np.linalg.norm(normal,axis=1)<.5
        normal[bad]=[0,1,0]
        v['n'][:,:3]=np.repeat(np.round(normal*127),sizes,axis=0);v['n'][:,3]=127
        colors=[c if isinstance(c,Ink) or not c else automatic(c) for _,c,_ in self.polys]
        v['color'][:,:3]=np.repeat(np.array([pigment(c or ash) for c in colors],'u1'),sizes,axis=0)
        v['color'][:,3]=232
        def surface(c):
            if isinstance(c,Ink):return c.response
            if c==light:return (0,29,93,224)
            if c==water:return (0,55,61,12)
            return (0,0,192,0)
        v['pbr'][:]=np.repeat(np.array([surface(c)for c in colors],'u1'),sizes,axis=0)
        # Project at constant texel density. Keep wood fibres along the
        # member, even through a mitre and the side of a chamfer.
        grain=np.array([(c.grain if isinstance(c,Ink) else None)or(1,0,0)for c in colors],'f')
        u=grain-normal*(grain*normal).sum(1)[:,None]
        pole=np.linalg.norm(u,axis=1)<.08
        u[pole]=np.cross(normal[pole],np.eye(3)[np.argmin(abs(normal[pole]),axis=1)])
        u/=np.maximum(1e-12,np.linalg.norm(u,axis=1)[:,None])
        t=np.cross(normal,u)
        axes=np.stack([u,t],axis=1)/np.array([c.repeat if isinstance(c,Ink) else 1 for c in colors],'f')[:,None,None]
        offsets=np.array([c.offset if isinstance(c,Ink) else (0,0) for c in colors],'f')
        v['uv'][:]=np.einsum('ij,ikj->ik',pts,np.repeat(axes,sizes,axis=0))+np.repeat(offsets,sizes,axis=0)
        for i,uv in self.uvs.items():v['uv'][starts[i]:starts[i]+sizes[i]]=uv
        for i,n in self.normals.items():v['n'][starts[i]:starts[i]+sizes[i],:3]=np.round(np.clip(n,-1,1)*127)
        end=starts+sizes-1
        which=np.repeat(np.arange(len(sizes)),sizes-2)
        a=starts[which]
        d=np.arange(len(a),dtype=np.int32)+2*(which+1)
        ix=np.stack([a,d-1,d],axis=1).astype('u4')
        aa,bb,cc=pts[ix].transpose(1,0,2)
        valid=np.linalg.norm(np.cross(bb-aa,cc-aa),axis=1)>2e-9
        def select(values):
            return ix[valid & np.array(values,bool)[which]].reshape(-1)
        op=select([c is not None and c!=glass for c in colors]);gl=select([c==glass for c in colors])
        if baked and len(op):bake(v,op,20 if level==0 else 12)
        write(name+'-'+str(level),v,op,gl)
        if lod:
            xyz=np.ascontiguousarray(pts)
            for i,n in ((1,26000),(2,3800)):
                write(name+'-'+str(i),v,reduced(op,xyz,n),reduced(gl,xyz,n//10))
        if level!=0:return False
        hit=select([s for _,_,s in self.polys])
        if not len(hit):return False
        xyz,reverse=np.unique(pts[hit],axis=0,return_inverse=True)
        tris=reverse.astype('<u4').reshape(-1,3)
        a,b,d=xyz[tris].transpose(1,0,2)
        tris=tris[np.linalg.norm(np.cross(b-a,d-a),axis=1)>1e-7]
        with open(ROOT/(name+'.hull'),'wb')as f:
            f.write(struct.pack('ii',len(xyz),tris.size))
            xyz.astype('<f4').tofile(f);tris.tofile(f)
        return True
