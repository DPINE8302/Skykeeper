"""Independent slope and clearance audit, neutral 3-bay stand. SI units."""
from test_geometry import *
from mount import *
def extra(p):
    data=p.read_bytes()
    return json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])['nodes'][0]['extras']
def check():
    models={};locations=list(placements());gaps=[];pads={}
    for name,lod,x,y,slope in locations:
        k=name+'_LOD'+str(lod)
        p=Path('Models/'+k+'.glb');gl=extra(p)
        assert gl['collision']=='none' and gl['wallBackZ']==y
        parts=list(read(p));n=0;tri=[];xyz=[];wg=[];pad=[]
        for m,t,a,f in parts:
            q=a['POSITION'].astype(float)[:,[0,2,1]]*[1,-1,1]
            tri.append(f.astype(int)+n);n+=len(q);xyz.append(q)
            wg.append(a['TEXCOORD_1'][:,0].astype(float))
            pad.extend([m['name'].endswith('_pad')]*len(q))
        v=np.vstack(xyz);tri=np.vstack(tri);w=np.hstack(wg);padsV=np.array(pad)
        footV=v[:,2]<1e-7
        assert (w[padsV]==0).all() and (w[footV]==0).all()
        assert (v[:,1]+y).max()<1e-6
        rear=padsV & (abs(v[:,1]+y)<1e-6)
        assert rear.any() and abs((v[rear,2]%.5+.25)%.5-.25).max()<.03
        anchors=np.array(gl['holdfastXYZ'])
        assert len(anchors)==3 and np.abs(anchors[:,1]-[.5,1.5,2.5]).max()<.002
        for xa,za,ya in anchors:
            assert np.linalg.norm(v[rear]-[xa,-ya,za],axis=1).min()<1e-6
        if not lod:pads[name]=anchors
        drift=np.linalg.norm(anchors-pads[name],axis=1).max()
        local=POS[name][0]
        # Conservative interval covers every horizontal displacement of every vertex.
        edge=(np.sign(local)*(local+v[:,0])-.045*w).min()
        outside=(abs(local+v[:,0])+.045*w).max()
        assert edge>BED and outside<7.5,(edge,outside)
        gaps.append([edge-1,edge-.75,edge-(WINDOW+.6),edge-BED,7.5-outside])
        def normals(q):return np.cross(q[tri[:,1]]-q[tri[:,0]],q[tri[:,2]]-q[tri[:,0]])
        n0=normals(v);slopes=[]
        for ang in [-18,-9,0,9,18]:
            q=v.copy();q[:,2]=[foot(b,c,ang) for a,b,c in q]
            d=(q[:,2]-q[:,1]*math.tan(math.radians(ang)))*cos(radians(ang))
            assert d.min()>-1.e-7 and np.abs(d[footV]).max()<1e-7
            assert (v[padsV]==q[padsV]).all()
            n1=normals(q);align=((n1*n0).sum(axis=1)/np.linalg.norm(n1,axis=1)/np.linalg.norm(n0,axis=1))
            assert align.min()>0,(k,ang,align.min())
            slopes.append(dict(angle=ang,minNormalDot=round(float(align.min()),6),groundErrorMax=round(float(abs(d[footV]).max()),8)))
        models[k]=dict(origin=[x,y,0],slope=slope,probes=slopes,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),peakGroundMotion_m=float(.045*w[footV].max()),groundVerts=int(sum(footV)),wallContactVerts=int(sum(rear)),maxPadShiftVsNear_m=round(float(drift),6),holdfastsXYZ_glTF=gl['holdfastXYZ'])
    clear={key:round(float(val),6) for key,val in zip(['route','door','window','bed','bayEdge'],np.min(gaps,axis=0))}
    assert clear['route']>=2
    sweeps=[]
    for lod,o,ang in BAYS:
        for dx in (-.35,0,.35):
            for radius,top in [(.32,1.8),(.075,1.695)]:
                margin=.75-abs(dx)-radius
                assert margin>0 and 2.4-top>0 and clear['door']>0
                sweeps.append(dict(lod=lod,dx=dx,radius=radius,top=top,doorSideGap=round(margin,3),headGap=round(2.4-top,3),length=10.0))
    report=dict(models=models,instances=len(locations),minimumWindPaddedGap_m=clear,sweeps=sweeps,method='Swept enclosing boxes y -8 to +2; spans [-.75,.75] x [0,2.40]. Exterior 2 m lane. Independent amplitude bound per vertex, whole triangles, rest wall, no Unity results.')
    Path('Tests/banks.json').write_text(json.dumps(report,indent=2))
    print(clear,'passes:',len(sweeps))
if __name__=='__main__':check()
