"""Joints between different generations of the same buildings."""
from roads import *
def lantern():
    b=entries['L-01']
    b['model']='LM01-Cape'
    x,y,z=anchor(b['p']);s=b['scale']['y'];a=b['yaw']
    def here(u,h,v):
        xx,zz=pos(x,z,a,u*s,v*s)
        return xx,y+s*h,zz
    r=1.735
    place('Light-Optics','ST01-Drum','L4','The meridian lamp',here(-7.4*r,40.36-15.39*r,-4.34*r),a,here(0,40.36,-3.7),r*s,38)
    # At the top landing the helical flight comes up through the centre.
    f=Fabric('Lantern-Gallery')
    for i in range(44):
        t=2*pi*i/44;u=2*pi*(i+1)/44
        def point(r,h,a):return r*sin(a),h,r*cos(a)
        def ledge(r1,r2,h):return [point(r1,h,t),point(r2,h,t),point(r2,h,u),point(r1,h,u)]
        f.plate(ledge(2.17,5.58,40.36),ledge(2.17,5.58,40.10),tone(milk,f.rng.uniform(.89,1.0)))
        f.plate(ledge(5.34,5.59,40.14),ledge(5.19,5.39,39.82),gold,False)
        if i%2==0:
            X,_,Z=point(5.39,0,t)
            f.lathe(X,Z,[(40.32,.17),(40.49,.18),(40.64,.1),(41.21,.085),(41.36,.16)],gold)
        f.beam(point(5.39,41.36,t),point(5.39,41.36,u),.16,.13,polish,True)
    district(f,x,y,z,64,'L4');places[-1].update(yaw=a,scale=vec(s,s,s))
def great_bell():
    b=entries['B-01'];b['model']='LM02-Quay';s=b['scale']['x']
    x,y,z=anchor(b['p']);a=b['yaw']
    r=1.96*s
    # The four arch piers bear on the old belfry's sill, 18 m above the quay.
    place('Great-Belfry','ST02-Tower','B3','Watch of the sounding wheel',(x,y+18*s-5.04*r,z-12.6*r),a,(x,y+18*s,z-8.9*s),r,55)
    f=Fabric('Belfry-Sill')
    for side in (1,-1):
        f.box(side*7.74,17.84,0,5.8,.4,17.2,ash)
        f.box(side*7.74,17.6,0,6.29,.16,17.86,milk)
        for side2 in (1,-1):
            f.box(side*7.74,18.05,side2*5.62,5.6,.33,5.12,milk)
            f.box(side*7.74,18.25,side2*5.62,5.34,.13,4.89,gold)
    district(f,x,y,z,32,'B3');places[-1]['scale']=vec(s,s,s)
def heart():
    # The seed archive occupies the older set of roots on the western bank.
    x,y,z=-1057,469,426
    a=-19
    u,v=pos(x,z,a,0,-12.4)
    place('Sward','ST03','C5','The chamber of dormant seed',(x,y+.12,z),a,(u,y+.12,v),1.2,22)
    raised('C5-Seed',[(u,469.2,v),(-1046,468,406),(-1038,470,410),(-1017,474,423)],3.2,stairs=True,rail=False)
    f=Fabric('Seed-Column')
    # A live shoot grafted over the original cut root vault.
    prop('OldListener',x+1.23,y+16.1,z+1,86,1.58,522)
    for i in range(9):
        t=2*pi*i/9
        f.beam((.5+cos(t)*6,11,1+sin(t)*6),(1+cos(t)*2.3,20.8,1+sin(t)*2.3),2.8,2.48,oak)
    district(f,x,y,z,28,'C5')
def assembly():
    lantern();great_bell();heart()
