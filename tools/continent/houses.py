"""Room-by-room construction for the plan IDs without a local model."""
from fabric import *
from fnmatch import fnmatch
# Main-room equipment, distinct to the work done in each building.
focus={
 'B-14':'NavigationJournal TideChronometer HarbourTable', 'B-15':'HoopFormer CoopersTub QuartermastersCask','B-17':'HarborBalance MerchantsCase AccordBoard',
 'B-18':'LampwrightCabinet AirLetter AnswerFlag','B-19':'WindGauge TideEnsign BearingReader',
 'C-02':'SeedGable LastSeedCage PlantingTag','C-04':'HerbariumTable StoneMortar DriedHeather','C-06':'DryingRack DriedSage WillowHod',
 'C-07':'ButlerSink SwanMixer BrassDipper','C-08':'StitchHorse JoinersBrace FixingBench',
 'S-03':'MeridianQuadrant SunspireOrrery DraftingLamp','S-04':'KeeperLathe JoinersPlane StellarCell','S-06':'RiggersVise CornerCramp RegulatorGate',
 'S-08':'SunDialCrossing StoneBench GlazedEwer','S-09':'NavigatorsStrongbox RelayCabinet SignalPrism','S-10':'BirchDesk FoldingRule FieldNotes',
 'S-12':'IndigoSailBolt CaptureShoe StrainDial','M-04':'LampwrightCabinet WallLibrary FolioComb','M-05':'HerbLadder GardenSideboard PlantingTag',
 'M-06':'DryMoonFont RoseCushion PondStar','M-07':'ListeningDesk StarbackChair InkwellAndQuill','M-08':'SolsticeArmillary MeridianLamp SevenMoonBand',
 'M-09':'StitchHorse Tapestry PocketStarCompass','M-11':'HarbourRecords HarborBalance NavigationJournal','M-12':'ReedChorus ValePipes ChapterCandles',
 'K-05':'AccordBoard CorrespondenceCase LedgerStack','K-06':'HessianSack SizeTable RussetBushel','K-07':'HeartRoundel TestimonyLectern FiveLightsPennon',
 'K-08':'BeaconReductionWheel RopeBoundary ServiceOiler','K-09':'FixingBench FoldingRule LayoutRail','K-10':'RaiseGate FlumeShoe BrassDipper',
 'K-11':'RelayCabinet StellarCell CorrespondenceCase','K-12':'FlyballGovernor RegulatorGate SixWaySelector','K-13':'WallLibrary AvensLedger NightGardenMat',
 'K-14':'ApertureDial MeridianQuadrant AzureAgave','K-16':'BellwakeSkiff KeelPattern AshOar','K-17':'ListeningDesk WindGauge AirLetter',
 'R-06':'SailLockers HawserCoil WaitingLamp','R-07':'WeirLip PluvialGrate StoneBench','R-08':'BirchDesk MaerasInstructions InkwellAndQuill'
}
support={
'Records':'WallLibrary LedgerStack NavigationJournal','Service':'RelayCabinet StoneBench ServiceOiler','Reading':'ListeningDesk LarkChair LedgerStack',
'Vestibule':'StudyCarpet MorningstarLantern StoneBench','Supply':'MerchantsCase HessianSack QuartermastersCask','Receiving':'HarbourTable FactorsBalance MerchantsCase',
'Repair':'FixingBench RiggersVise JoinersPlane','Pantry':'ChinaDresser NestedPlates HoneyJar','Hearth':'FiresideChair CopperStool WinterLoaf',
'Sleeping':'KeepersBed TideNightstand WinterRoll'}
def fit_room(f,b,room,index):
    x,z,w,d=room['rect'];label=room['label']
    options=focus[b['id']] if label==b['main'] or label not in support else support[label]
    # Reserve a clear strip on the centre cross and at every actual opening.
    portals=[(u,v) for i,j,u,v in b['openings'] if index in (i,j)]
    if index==b['entry']:portals.append((b['doorX'],0))
    corners=[(x+.22*w,z+.22*d,0),(x+.77*w,z+.23*d,0),(x+.77*w,z+.78*d,180),(x+.23*w,z+.78*d,180)]
    f.rng.shuffle(corners)
    corners.sort(key=lambda c:-min([hypot(c[0]-u,c[1]-v) for u,v in portals]+[22]))
    bx,bz=b['centre'];yaw=b['yawIn']
    def setpiece(m,u,v,ang,limit,lift=0):
        p=profiles[m];sx,sy,sz,ox,oy,oz=map(float,list(p.values())[3:9])
        s=min(1.14,limit/max(sx,sz),2.9/sy)
        a,c=pos(u,v,ang,-(ox+sx*.5)*s,-(oz+sz*.5)*s)
        a,c=pos(bx,bz,yaw,a-b['width']/2,c-b['depth']/2)
        prop(m,a,b['y']+.11+lift-oy*s,c,yaw+ang,s,58)
        return sx*s,sy*s,sz*s
    for k,m in enumerate(options.split()):
        u,v,ang=corners[k];limit=min(w*.37,d*.37,3.9)
        if m not in profiles:raise ValueError(m)
        p=profiles[m];h=float(p['Height Y'])
        if h<.66 and not any(a in m for a in ['Rug','Carpet','Mat','Grate']):
            span=min(limit,1.45)
            f.box(u,.76,v,span,.085,span*.79,cedar,True)
            for a in [-.4,.4]:
                for c in [-.29,.29]:f.box(u+a*span,.38,v+c*span,.09,.76,.09,oak,False)
            setpiece(m,u,v,ang,span*.77,.813)
        else:
            sx,sy,sz=setpiece(m,u,v,ang,limit)
            if h>.62 and sx>.36 and sz>.36:
                # A low wooden foot frame carries the real footprint.
                f.box(u,.055,v,sx*.84,.10,sz*.84,wood,False)
    if label in ('Hearth','Casting floor','Cold mounts','Still pool','Settling trough'):
        a,c,_=corners[-1]
        if label in ('Still pool','Settling trough'):
            f.box(a,.21,c,w*.34,.42,d*.32,sand)
            f.box(a,.425,c,w*.32,.02,d*.29,water,False)
        else:
            f.box(a,1.32,c,1.6,2.64,.98,basalt)
            f.box(a,.61,c-.5,1.2,1.04,.08,ink,False)
            f.box(a,.32,c-.62,.76,.12,.24,light,False)
            f.box(a,1.28,c,1.8,.19,1.36,wood)
    f.lamp(x+w*.5,2.69,z+d*.5,.91)
    f.box(x+w*.5,(b['wallHeight']+3.43)/2,z+d*.5,.036,max(.1,b['wallHeight']-3.4),.036,gold,False)
def building(b):
    id=b['id'];W,D,H=b['width'],b['depth'],b['wallHeight'];x,y,z,yaw=real(id)
    f=Fabric(id);rng=f.rng
    region=id[0];main={'B':ash,'C':sand,'K':chalk,'R':basalt,'S':milk,'M':chalk}[region]
    accent={'B':blue,'C':teal,'K':cobalt,'R':teal,'S':gold,'M':blue}[region]
    f.box(W/2,-.68,D/2,W+.26,1.34,D+.26,sand)
    f.box(W/2,-.065,D/2,W,.13,D,ash)
    # Plans include the gaps in internal partitions. Bridge them only above lintel height.
    for x0,z0,x1,z1 in b['segments']:
        if (x0==x1 and x0 in (0,W))or(z0==z1 and z0 in (0,D)):continue
        f.box((x0+x1)/2,H*.5,(z0+z1)/2,max(.19,abs(x1-x0)),H,max(.19,abs(z1-z0)),tone(ash,.91))
    for i,j,u,v in b['openings']:
        q=b['rooms'][i]['rect'];vertical=u==q[0] or u==q[0]+q[2]
        f.box(u,(H+2.5)/2,v,.21 if vertical else 1.52,H-2.5,1.52 if vertical else .21,cedar)
        f.box(u,2.47,v,.29 if vertical else 1.65,.13,1.65 if vertical else .29,oak)
    for j,room in enumerate(b['rooms']):fit_room(f,b,room,j)
    for side,(a,c,angle) in enumerate([(0,0,0),(W,0,-90),(W,D,180),(0,D,90)]):
        f.frame(a,0,c,angle)
        for j,kind in enumerate(b['walls'][side]):
            u=j*3+1.5;door=kind=='WAL-02';window=kind=='WAL-03'
            def wall(left,right,base,top):
                if top<=base:return
                f.box((left+right)/2,(top+base)/2,0,right-left,top-base,.32,main)
                if base==0:
                    f.box((left+right)/2,.20,-.05,right-left,.40,.39,tone(sand,rng.uniform(.83,1.01)))
                    f.box((left+right)/2,.46,-.04,right-left,.12,.4,milk)
                if not(window or door):
                    for k in range(4):
                        f.box(left+.21,.695+.405*k,-.159,.413,.38,.064,tone(main,rng.uniform(.83,1.04)),False)
            if door or window:
                half=.86 if door else .66;bottom=0 if door else .94
                wall(u-1.5,u-half,0,H);wall(u+half,u+1.5,0,H)
                wall(u-half,u+half,0,bottom);wall(u-half,u+half,2.99,H)
                f.arc(u,2.32,-.19,half,.195,.29,milk,11)
                for sign in [-1,1]:
                    f.box(u+sign*(half+.09),(2.32+bottom)/2,-.196,.18,2.32-bottom,.29,milk)
                    f.box(u+sign*(half+.09),2.3,-.22,.29,.12,.37,ash)
                if window:
                    f.box(u,1.95,0,1.32,2,.024,glass)
                    f.box(u,.935,-.16,1.92,.135,.44,milk)
                    for t in [-1,0,1]: f.box(u+.48*t,1.94,-.052,.048,2,.09,oak,False)
                    f.box(u,2.31,-.05,1.35,.067,.09,wood,False)
                    for t in [-1,1]:f.box(u+t*1.134,1.66,-.24,.43,1.34,.075,accent,False)
                else:
                    for t in [-1,1]:f.lamp(u+t*1.21,1.47,-.38,.74)
            else:wall(u-1.5,u+1.5,0,H)
        length=len(b['walls'][side])*3
        f.box(length/2,H-.18,0,length+.31,.21,.61,milk)
        f.box(length/2,H-.4,0,length+.17,.11,.45,accent,False)
        f.box(0,H/2,0,.55,H,.55,sand)
    f.frame()
    # Timber soffits, exposed joists, individual interlocking pantile courses.
    f.box(W/2,H+.045,D/2,W+.42,.17,D+.46,wood)
    for i in range(1,W,3):f.box(i,H-.105,D/2,.17,.23,D,cedar,False)
    ridge=b['roof'];roof=slate if region in 'RM' else tile
    if ridge in ('Terracotta gable','Shed roof','Snow vault','Rock vault'):
        rise=min(4,D*.217) if ridge!='Shed roof' else D*.105
        planes=[(-.55,H+.15,D*.5,H+rise),(D*.5,H+rise,D+.55,H+.15)] if ridge!='Shed roof' else [(-.55,H+.15,D+.55,H+rise)]
        for a,ha,c,hc in planes:
            f.beam((W/2,ha,a),(W/2,hc,c),W+1.1,.19,roof,True)
            for u in [0,W]:
                f.face([(u,H,a),(u,ha,a),(u,hc,c),(u,H,c)],main,True)
                f.beam((u,ha,a),(u,hc,c),.29,.3,milk)
            for i in range(ceil(W*2.15)+2):
                u=i*.465-.43;f.beam((u,ha+.11,a),(u,hc+.11,c),.152,.086,tone(roof,rng.uniform(.88,1.18)))
        if len(planes)==2:f.box(W/2,H+rise+.135,D*.5,W+1.16,.19,.38,roof)
        if region in 'BC':
            f.box(W*.18,H+rise-.4,D*.37,1.1,4,1,ash)
            f.box(W*.18,H+rise+1.55,D*.37,1.43,.31,1.33,tile)
    else:
        for a in [0,D]:f.box(W/2,H+.4,a,W+.32,.68,.34,main)
        for a in [0,W]:f.box(a,H+.4,D/2,.34,.68,D+.32,main)
        w,d=W*.53,D*.48
        f.box(W/2,H+.97,D*.5,w,1.75,d,main)
        f.box(W/2,H+1.92,D*.5,w+.58,.23,d+.58,milk)
        for i in range(max(2,int(w/2))):
            f.box(W/2-w/2+1+i*2,H+1.05,D*.5-d*.5-.02,.84,1.23,.11,accent,False)
        if region in 'MK' or id=='C-02':
            f.dome(W/2,H+2,D*.5,min(w,d)*.492,min(w,d)*(.32 if region=='M' else .19))
        else:
            f.box(W/2,H+2.09,D*.5,w+.36,.19,d+.36,roof)
    u=b['doorX'];front=b['front'];extent=min(4.7,W*.26)
    if front!='open stoop':
        for v in [u-extent,u+extent]:f.pillar(v,0,-2.27,3.23,.206)
        f.box(u,3.36,-1.34,extent*2+.72,.29,2.94,accent if 'canopy'in front else milk)
        f.box(u,3.55,-1.34,extent*2+.92,.15,3.16,roof)
        if 'loggia' in front:
            for t in [-1,1]:
                f.pillar(u+t*1.58,0,-2.27,3.23,.16)
                f.arc(u+t*(extent+1.58)/2,1.93,-2.27,(extent-1.58)*.45,.148,.27)
        if 'walled' in front:
            for t in [-1,1]:f.box(u+t*extent,.42,-3.7,.34,.84,6,milk)
    f.box(u,-.066,-1.59,extent*2+.87,.18,3.48,ash)
    f.save(id,baked=True,lod=True)
def construct(rebuild):
    for id,b in plans.items():
        if id in entries:continue
        if rebuild or not (ROOT/(id+'-0.meshdata')).exists():building(b)
        else:
            frames=Fabric(id)
            for j,r in enumerate(b['rooms']):fit_room(frames,b,r,j)
        x,y,z,angle=real(id);a,c=pos(x,z,angle,-b['doorX'],0)
        place(id,id,b['site'],b['name'],(a,y+.11,c),angle,(x,y+.11,z),1,hypot(b['width'],b['depth'])*.74)
if __name__=='__main__':
    fit();construct(True);save()
