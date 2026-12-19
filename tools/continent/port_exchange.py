"""Shops and working rooms. Goods coming off a trader pass from shade
beneath the vaulted quay to the stores, kitchens and records rooms above."""
from port_rigging import *
from port_wards import gallery,sea,types,fronts,lots,balconies

def planted(f,x,y,z,tree=None,s=1):
    # Raised masonry troughs keep salt spray off the roots.
    f.box(x,y+.226,z,1.488*s,.472,1.336*s,sand)
    f.box(x,y+.419,z,1.573*s,.149,1.411*s,milk,False)
    f.box(x,y+.528,z,1.246*s,.092,1.079*s,tar,False)
    if tree:
        item(f,tree,x,y+.527,z,32,s*.86,446,False)
    for j in range(4):
        t=j*1.69+.13
        item(f,['RoseCushion','MoorsongLavender','LanternHydrangea','Sunberry'][j],
             x+cos(t)*.478*s,y+.513,z+sin(t)*.382*s,j*73,.748*s,137,False)

def tea(f,x,z,dining):
    item(f,'HarbourTable',x,.019,z)
    item(f,'LarkChair',x-.451,.019,z+.889,-9)
    item(f,'LarkChair',x+.287,.019,z-.89,177)
    item(f,'TeaForTwo',x+.235,.792,z-.052,18,1.2,65)
    if dining:
        item(f,'WinterLoaf',x-.464,.789,z-.064,7,.74,59)
        item(f,'GlazedEwer',x+.604,.79,z+.267,32,1,75)
    else:
        item(f,'NavigationJournal',x-.446,.79,z+.055,-11,1,58)
        item(f,'InkwellAndQuill',x-.602,.792,z-.234,9,.92,58)

def hall(f,kind,pitch,depth):
    # Local origin at the centre of the bay, +Z into the gallery.
    if kind in ('Tea','Produce','Linen','Joinery'):
        sail=redpaint if kind in ('Tea','Produce') else greenpaint
        apron(f,pitch*.765,3.597,canvas if kind!='Linen' else pearl,sail)
        for sign in (-1,1):
            u=sign*pitch*.368
            f.beam((u,3.883,-.031),(u,4.261,.418),.127,.155,oak)
            f.box(u,3.776,-.371,.164,.16,.933,cedar,False)
            item(f,'MorningstarLantern',u,2.895,-3.634,0,.741,139,False)
    if kind=='Tea':
        tea(f,-1.323,1.79,True)
        tea(f,1.598,-1.201,False)
        tea(f,1.38,4.276,False)
        item(f,'FestivalCounter',-1.38,.025,5.338,-9)
        item(f,'ChinaDresser',-2.41,.025,depth-1.01)
        item(f,'CoopersTub',-2.413,.023,-1.716)
    elif kind=='Produce':
        item(f,'FestivalCounter',-.171,.021,-1.422,3)
        for x,z in [(-.99,-1.66),(-.281,-1.321),(.508,-1.601)]:
            item(f,'RussetBushel',x,1.078,z,22*x,1.21,91)
        item(f,'GardenSideboard',-2.211,.024,3.922,-90)
        for x,z in [(1.987,-.771),(2.18,.013),(-1.949,-1.04)]:
            item(f,'HessianSack',x,.02,z,x*8,1.25)
        item(f,'QuartermastersCask',2.17,.024,4.57)
        item(f,'QuartermastersCask',1.329,.024,4.933)
    elif kind=='Joinery':
        item(f,'FixingBench',-.31,.019,-.732)
        item(f,'RiggersVise',-1.05,.94,-.714)
        item(f,'JoinersPlane',.222,.94,-.917,-9)
        item(f,'FoldingRule',.598,.94,-.557,4,.89)
        item(f,'SailLockers',-2.519,.025,3.94,-90)
        item(f,'ShipwrightCaddy',1.923,.02,-.153,10,1.19)
        item(f,'KeelPattern',-.552,.94,-.527,24,.76)
    elif kind=='Linen':
        item(f,'HarbourTable',-.859,.014,-1.853)
        for j in range(3):item(f,'IndigoSailBolt',-1.034,.789+(j//2)*.32,-2.049+(j%2)*.398+.146*(j//2),0)
        item(f,'SailLockers',2.56,.016,2.872,90)
        item(f,'FlaxWheel',-2.078,.032,1.778,-63)
    elif kind=='Salvage':
        item(f,'MerchantsCase',-1.218,.021,3.593,-8,1.137)
        item(f,'MerchantsCase',-.114,.021,3.679,5,1.134)
        item(f,'MerchantsCase',-.739,.827,3.639,0,1.093)
        item(f,'HawserCoil',-.738,1.61,3.64,3,1.03)
        item(f,'QuartermastersCask',1.411,.021,2.768,-8)
        item(f,'QuartermastersCask',1.213,.021,3.726,3)
    elif kind=='Stamp':
        item(f,'HarbourRecords',2.246,.02,depth-1.331)
        item(f,'BirchDesk',1.163,.02,3.16)
        item(f,'LarkChair',1.325,.02,4.079,-16)
        item(f,'HarborBalance',1.319,.786,3.16,11,.87)
        item(f,'LedgerStack',.676,.786,3.019,-17)
        item(f,'CorrespondenceCase',-2.471,.02,4.99,-90)
    elif kind=='Winch':capstan(f,-6)
    if kind in ('Tea','Stamp','Joinery'):
        planted(f,-pitch*.307,0,-2.688,None,.784)
    if kind in ('Produce','Joinery','Linen'):
        f.box(1.8,2.641,-.641,.122,.157,2.19,oak,False)
        for u in (1.616,1.984):
            chain(f,u,2.646,-1.5,.44)
        sundisk(f,1.8,1.976,-1.5,.323)

def shops(mark,f,x,z,a,n,pitch,depth):
    stalls={
        'Rope':['Linen','Stall','Tea','Stamp','Walk','Salvage','Joinery','Walk','Stall','Winch'],
        'Sail':['Tea','Salvage'],
        'Pitch':['Winch','Stall','Linen','Walk'],
        'Keel':['Walk','Joinery','Salvage','Winch'],
        'Fish':['Stall','Produce','Walk','Tea','Stamp'],
        'Custom':['Stamp','Walk','Linen','Stall','Produce','Salvage','Walk','Stamp','Stall']
    }
    assert len(stalls[mark])==n
    f.box(n*pitch*.5,-1.881,depth*.5,pitch*n+1.86,3.74,depth+1.62,sand)
    f.box(n*pitch*.5,-1.272,-2.612,pitch*n+1.55,2.491,4.059,ash)
    for j,kind in enumerate(stalls[mark]):
        u=pitch*(j+.5)
        if kind=='Stall':
            xx,zz=pos(x,z,a,u,3.137)
            place(f'Chandler-{mark}-{j}','FarmStall','B4','Chandlery',(xx,sea+.017,zz),a,scale=1.121,radius=4.5)
        else:
            f.frame(u,-.012,0)
            start=len(props)
            hall(f,kind,pitch,depth)
            for q in props[start:]:
                px,py,pz=anchor(q['p'])
                xx,zz=pos(x,z,a,px,pz)
                q['p']=vec(xx,py+sea,zz)
                q['angles']['y']+=a
            f.frame()
        f.lamp(j*pitch+.75,2.39,-.43,1.35)
        f.box(j*pitch+.376,2.69,-.43,.723,.126,.134,oak,False)

def receiving(f,model,title):
    w,d,_,_,_,shop,_,_=types[model]
    if not shop:return
    # Templates share the actual back shelving and stone-topped counter.
    # The aisle and view through the doorway stay free of furniture.
    if model=='Baker':
        stock=('HoneyJar','NestedPlates','GlazedEwer','WinterLoaf')
        tea(f,w*.253,d*.391,'pot' in title)
        item(f,'ChinaDresser',w*.295,.021,d-.73)
        item(f,'RussetBushel',-w*.143,1.052,d*.701)
        item(f,'CoopersTub',-w*.338,.024,d*.296)
    elif model=='Record':
        stock=('LedgerStack','CorrespondenceCase','FieldNotes','InkwellAndQuill')
        item(f,'WayfinderRug',w*.178,.019,d*.479,0,.974,55)
        item(f,'HarbourRecords',w*.302,.018,d-.652)
        item(f,'ListeningDesk',w*.239,.033,d*.573)
        item(f,'SkylarkChair',w*.233,.035,d*.573+.919,-13)
        item(f,'NavigationJournal',w*.246,.876,d*.571,-9)
        item(f,'InkwellAndQuill',w*.283,.876,d*.575)
        item(f,'DraftingLamp',w*.154,.881,d*.582)
        item(f,'HarborBalance',-w*.198,1.051,d*.714)
    elif model=='Porter':
        stock=('IndigoSailBolt','LedgerStack','KeelPattern','HawserCoil')
        item(f,'FixingBench',w*.275,.024,d*.657,0,.96)
        item(f,'RiggersVise',w*.193,.907,d*.671,-12)
        item(f,'FoldingRule',w*.304,.911,d*.645,54)
        item(f,'LarkChair',w*.271,.023,d*.401,182)
        item(f,'SailLockers',w*.3,.021,d-.914,0,.825)
        item(f,'ShipwrightCaddy',-w*.191,1.052,d*.692)
    else:
        stock=('JuniperJar','HoneyJar','GlazedEwer','DriedSage')
        item(f,'GardenSideboard',w*.298,.018,d-.843)
        item(f,'HarbourTable',w*.25,.019,d*.501)
        item(f,'FieldNotes',w*.259,.789,d*.481)
        item(f,'JuniperJar',w*.187,.791,d*.525)
        item(f,'CopperStool',w*.28,.029,d*.501+.959)
        item(f,'TeaForTwo',-w*.174,1.054,d*.709)
    for j in range(4):
        for col in range(3):
            m=stock[(j+col)%4]
            if m=='CorrespondenceCase':m='NavigationJournal'
            if m=='DriedSage':m='NestedPlates'
            s=min(1.116,.499/float(profiles[m]['Height Y']),.499/float(profiles[m]['Depth Z']))
            item(f,m,w*(-.326+.179*col),.597+.59*j,d-.633,(col-1)*5,s,46,False)
    item(f,'WaitingLamp',0,3.268,d*.458,0,1.248,72,False)
    item(f,'BootScraper',w*.236,.012,-.669,0,.92,54,False)

def shopfronts():
    # Room poses are authored at 1:1. Copy the matching scale into every
    # instance and the hull so the vice and the journal still meet the bench.
    for model in ('Baker','Sage','Porter','Record'):
        f=Fabric('Counters-'+model)
        f.box(0,3.302,types[model][1]*.458,.284,.092,.133,oak,False)
        base=len(props)
        receiving(f,model,'')
        fittings=props[base:];del props[base:]
        f.save(lod=True)
        for house in places.copy():
            if house['model']!=model or not house['id'].startswith('Haven-'):continue
            x,y,z=anchor(house['p']);a=house['yaw'];s=house['scale']['x']
            for q in fittings:
                px,py,pz=anchor(q['p'])
                u,v=pos(x,z,a,px*s,pz*s)
                prop(q['model'],u,y+py*s,v,a+q['angles']['y'],s*q['scale']['x'],q['radius'])
            place('Trade-'+house['id'],f.name,house['site'],house['title'],(x,y,z),a,scale=s,radius=8)
