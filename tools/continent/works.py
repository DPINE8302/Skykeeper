from fabric import *
def works():
    f=Fabric('Reader')
    f.box(0,.15,0,1.29,.42,1.29,ash)
    f.lathe(0,0,[(.29,.66),(.46,.6),(.54,.42),(.83,.39),(.95,.54),(1.05,.55)],milk,12)
    for i in range(12):
        t=pi*i/6;f.box(.427*sin(t),.675,.427*cos(t),.106,.4,.06,blue,False,i*30)
    f.lathe(0,0,[(.41,.651),(.47,.63)],gold)
    f.box(0,1.12,.13,.35,.54,.22,wood,False)
    f.save()
    def ring(f,r,w,c,x=0,y=0,z=0):
        for i in range(48):
            def point(t):return (x+sin(t)*r,y+cos(t)*r,z)
            f.beam(point(i*pi/24),point((i+1)*pi/24),w,w,c)
    f=Fabric('Wheel')
    ring(f,.416,.046,polish);ring(f,.33,.055,gold)
    for i in range(8):
        t=i*pi/4;f.beam((0,0,0),(.445*sin(t),.445*cos(t),0),.053,.067,cedar)
    f.box(0,.32,0,.067,.53,.078,polish,False)
    f.box(0,.55,0,.15,.06,.18,gold,False);f.save()
    f=Fabric('Reply');ring(f,.27,.04,light);f.box(0,0,0,.086,.4,.063,light);f.save()
    f=Fabric('Carriage')
    f.box(0,-.5,0,7.6,.91,7.6,oak)
    for i in range(19):f.box(0,-.065,(i-9)*.4,7.65,.12,.393,tone(cedar,1+sin(i)*.117))
    for side in [-1,1]:
        for t in [-1,1]:
            f.box(side*3.5,2.85,t*3.5,.36,6.18,.36,wood)
            f.lamp(side*3.5,1.61,t*3.14)
        f.box(side*3.51,1,0,.19,.16,7.12,gold)
        f.box(0,5.83,side*3.48,7.25,.24,.31,wood)
    f.save()
    f=Fabric('Shaft')
    for h in range(0,343,12):
        size=min(12,344-h)
        for side in [-1,1]:
            f.box(side*4.54,h+size/2,0,.55,size,9.44,basalt)
            f.box(side*4.19,h+size/2,0,.25,size,.3,gold,False)
            bottom=7 if h==0 and side==-1 else 0
            f.box(0,h+(size+bottom)/2,side*4.51,9.21,size-bottom,.54,basalt)
            f.lamp(4.22*side,h+4,-2.5,.95)
            f.box(side*4.26,h,0,.22,.26,8.9,sand)
    f.save()
    f=Fabric('Crest');ring(f,3.09,.275,gold);ring(f,3.8,.16,polish,0,0,.14)
    for j in range(4):
        t=pi*j/2;f.beam((cos(t)*2.71,sin(t)*2.71,0),(cos(t)*4.26,sin(t)*4.26,0),.37,.37,gold)
    f.box(0,0,0,.19,6.18,.17,gold);f.save()
    f=Fabric('Fireglass');f.lathe(0,0,[(-1.39,.051),(0,1.11),(.62,.79),(1.39,.05)],light,12);f.save()
if __name__=='__main__':works()
