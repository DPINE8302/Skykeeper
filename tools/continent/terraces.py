"""Inhabited terraces. Front datum is the threshold and +Z points into a room."""
from arcades import *
from relief import shelf

def seat(key,model,site,title,x,y,z,a,scale=1,step=-4.3,radius=8):
    dx,dz=pos(x,z,a,0,step*scale)
    place(key,model,site,title,(x,y,z),a,(dx,y+.07,dz),scale,radius)
def edge(f,x1,x2,z,y,material):
    f.box((x1+x2)*.5,y,z,x2-x1,.134,.45,material,False)
def shutters(f,x,z,h,accent,deep,awake,flowers=False,glazed=False):
    # Local x runs along facade and the wall plane is z.
    if not glazed:
        f.box(x,h+1.18,z+.035,1.21,2.3,.21,ink,False)
        f.box(x,h+1.11,z-.119,1.08,1.96,.043,light if awake else '#233544',False)
    for side in [-1,1]:
        f.box(x+.646*side,h+1.16,z-.154,.143,2.17,.187,deep,False)
        f.box(x+.307*side,h+1.14,z-.176,.047,2.07,.125,wood,False)
        if accent:
            # Two panes, a recessed board and its three narrow battens.
            f.box(x+side*.99,h+1.07,z-.21,.47,1.942,.093,accent,False)
            for y in [h+.232,h+1,h+1.88]:f.box(x+side*.99,y,z-.266,.52,.067,.051,deep,False)
    f.box(x,h+1.18,z-.192,.069,2.132,.124,cedar,False)
    for y in [h+.72,h+1.4]:f.box(x,y,z-.175,1.12,.059,.08,oak,False)
    edge(f,x-.877,x+.877,z-.165,h,milk)
    edge(f,x-.773,x+.773,z-.085,h+2.193,deep)
    if flowers:
        f.box(x,h+.063,z-.395,1.45,.227,.33,tile,False)
        for j in range(12):
            f.box(x+f.rng.uniform(-.6,.6),h+f.rng.uniform(.25,.39),z-.42,.19,.14,.129,f.rng.choice([lichen,'#819426','#a33052','#b03852','#f4d8c5']),False)
def roof(f,W,D,H,main,material,flat=False):
    r=.232*D+.28
    if flat:
        f.box(0,H+.14,D/2,W+.81,.29,D+.76,milk)
        for s in (0,D):f.box(0,H+.68,s,W+.44,.84,.276,main)
        for s in [-1,1]:f.box(W*.5*s,H+.68,D/2,.276,.84,D+.44,main)
        return
    for side in [-1,1]:
        x=W*.5*side
        shape=[(x,H-.02,0),(x,H+r,D/2),(x,H-.02,D)]
        f.plate(shape,[(a-side*.23,b,c)for a,b,c in shape],main)
        f.box(x,H+.6,D/2,.255,1,.75,wood,False)
    for a,b,c,d in [(-.52,H+.055,D*.5,H+r+.17),(D*.5,H+r+.17,D+.52,H+.055)]:
        f.beam((0,b-.15,a),(0,d-.15,c),W+1.18,.247,wood,True)
        for j in range(8):
            start=j/8;end=(j+1.13)/8
            f.beam((0,b+start*(d-b),a+start*(c-a)),(0,d-(1-end)*(d-b),c-(1-end)*(c-a)),W+1.36,.174,tone(material,f.rng.uniform(.861,1.029)),False)
        for x in (-(W*.5+.66),W*.5+.66):f.beam((x,b+.071,a),(x,d+.071,c),.17,.142,material,False)
    f.box(0,H+r+.323,D/2,W+1.52,.213,.378,material,False)
    f.box(0,H-.073,-.54,W+1.33,.146,.124,oak,False)
    for j in range(ceil(W/.824)):
        f.box(j*.824-W*.5,H-.27,-.285,.142,.224,.632,cedar,False)
def design(key,w,d,floors,front,accent,shop,style='sun',flat=False):
    f=Fabric(key);h=floors*3.62;main=front
    deep=tone(accent,.76);roofTile=tile if style=='sun' else slate if style=='slate' else azure
    f.box(0,-.146,d*.5,w+.41,.296,d+.52,sand)
    walls=[(-w*.5,0,w,0),(w*.5,0,d,-90),(w*.5,d,w,180),(-w*.5,d,d,90)]
    # Each wall is split on the door and the public ground room windows.
    for side,(xx,zz,length,angle) in enumerate(walls):
        f.frame(xx,0,zz,angle)
        bays=max(2,int(length/2.76))
        if side==0 and bays%2==0:bays+=1
        span=length/bays
        for i in range(bays):
            x=span*(i+.5);door=side==0 and i==bays//2
            if door:
                for s in [-1,1]:
                    f.box(x+(span+1.87)*.25*s,1.82,.13,(span-1.87)*.5,3.62,.305,main)
                    f.box(x+1.008*s,1.03,-.137,.262,2.06,.41,sand)
                    f.box(x+1.008*s,.18,-.17,.399,.36,.536,milk)
                f.box(x,3.236,.14,1.88,.778,.314,main)
                f.arc(x,1.994,-.16,.924,.316,.441,milk,13)
                f.box(x,2.888,.114,1.87,.135,.122,cedar,False)
                if not shop:
                    f.box(x,1.38,.125,1.85,2.77,.169,deep)
                    for j in range(12):
                        f.box(x+(j-5.5)*.145,1.19,.039,.137,2.38,.069,tone(accent,f.rng.uniform(.75,1.017)),False)
                    for s in (-1,1):f.box(x+s*.12,1.11,-.04,.048,.27,.097,gold,False)
                f.lamp(x-1.36,1.72,-.32,1.01)
            else:
                if not shop:
                    f.box(x,1.81,.119,span,3.62,.309,main)
                else:
                    f.box(x,.397,.132,span,.794,.31,main)
                    f.box(x,3.234,.132,span,.776,.31,main)
                    for s in [-1,1]:
                        f.box(x+(span+1.117)*.25*s,1.82,.132,(span-1.117)*.5,2.079,.31,main)
                    f.box(x,1.789,.093,1.147,2.1,.091,glass)
                if side==0 or ((i+side+floors)%3 and side!=2):shutters(f,x,0,.783,accent if i%3!=1 else 0,sand,not shop and i%2==0,glazed=shop)
            if floors>1:f.box(x,(h+3.619)*.5,.124,span,h-3.619,.316,main)
            for floorNo in range(1,floors):
                if side and (floorNo+side+i)%4==2:continue
                shutters(f,x,0,3.62*floorNo+.798,accent if side!=2 else 0,sand,(floorNo+i+side)%4==0,side==0)
            if not door:f.box(x,.18,0,span,.36,.47,sand)
        for floorNo in range(1,floors+1):
            y=3.62*floorNo
            f.box(length*.5,y-.26,.058,length+.247,.161,.511,milk)
            if floorNo==floors:f.box(length*.5,y-.423,.049,length+.121,.082,.427,accent,False)
        f.box(0,h*.5,0,.459,h,.437,milk)
        for step in range(ceil(h/.744)):
            f.box(.059,step*.736+.351,.048,.69 if step%2==0 else .476,.692,.513,sand,False)
    f.frame()
    f.box(0,3.579,d*.5,w-.32,.183,d-.4,wood)
    if shop:
        # A clear centre aisle connects the doorway to the counter.
        for j in range(1,ceil(d)):
            f.box(0,3.37,j,w-.22,.239,.178,oak,False)
        f.box(-w*.288,.483,d*.694,w*.326,.97,1.06,wood)
        f.box(-w*.288,.988,d*.694,w*.345,.116,1.19,sand,False)
        for j in range(4):
            f.box(-.14*w,.54+j*.59,d-.573,.54*w,.104,.56,cedar)
        f.lamp(-.31*w,1.061,d*.699)
    if floors>1 and style=='sun':
        f.box(-w*.218,3.58,-.646,w*.59,.23,1.38,ash)
        balcony(f,-w*.495,.042*w,3.68,-1.262,.929,False)
        for i in range(3):
            x=w*(-.46+.22*i);f.beam((x,2.77,.087),(x,3.55,-.985),.19,.24,sand,False)
    roof(f,w,d,h,main,roofTile,flat)
    if not flat:
        x=w*.299
        f.box(x,h+1.147,d*.342,.832,3.66,.769,sand)
        f.box(x,h+2.91,d*.342,1.072,.182,1.028,milk,False)
        for q in [-1,1]:f.box(x+.223*q,h+3.212,d*.342,.309,.616,.35,roofTile,False)
    f.save(baked=True,lod=True)

types={
    'Porter':(9.1,7,2,chalk,teal,True,'sun',False),
    'Baker':(11.47,8,2,ash,'#35577b',True,'sun',False),
    'Watcher':(8.7,8.4,3,milk,blue,False,'sun',False),
    'Guest':(10.66,7.4,2,milk,'#2b536d',False,'sun',False),
    'Sage':(9.2,8.4,1,chalk,teal,True,'sun',False),
    'Press':(8.83,6.71,2,milk,'#244b4c',False,'sun',True),
    'Avalanche':(12.68,8.66,3,chalk,cobalt,False,'slate',False),
    'Record':(10.8,8.74,2,chalk,teal,True,'sky',False),
}
if __name__=='__main__':
    for k,t in types.items():design(k,*t)
