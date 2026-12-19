"""First Light • the authoring streams retain the original colour and part boundaries."""
from pack import *
FL=Path('../../Assets/3D/Production/First Light')
FDT=np.dtype([('p','<3f'),('n','<3f'),('t','4u1')])
def read_part(f):
    with open(f,'rb') as h:
        n,m=struct.unpack('<ii',h.read(8))
        assert f.stat().st_size==8+28*n+4*m,f
        a=np.fromfile(h,FDT,n);ix=np.fromfile(h,'<u4',m)
    return a,ix
def decode(a):
    v=np.zeros(len(a),DT);v['p']=a['p']
    v['n'][:,:3]=np.clip(np.round(a['n']*127),-127,127);v['n'][:,3]=127
    v['color'][:,:3]=a['t'][:,:3];v['color'][:,3]=201
    v['pbr'][:,2]=180
    for tag,pbr in {1:(0,203,77,0),2:(0,69,39,51),3:(0,44,59,183),4:(255,0,168,0),5:(0,4,199,0),6:(0,6,170,0),7:(0,3,209,0),8:(0,84,61,81),9:(0,151,113,0)}.items():
        v['pbr'][a['t'][:,3]==tag]=pbr
    return v
def convert(d):
    name=d.name
    print(name,flush=True)
    hero=name.startswith('LM')
    for level,asset in enumerate(('near','far')):
        a,ix=read_part(d/(asset+'.bin'));v=decode(a)
        glass=np.array([],dtype='u4')
        if name in ('LM01','LM03','LM05'):
            sel=a['t'][ix[::3],3]==2
            glass=ix.reshape(-1,3)[sel].ravel()
            ix=ix.reshape(-1,3)[~sel].ravel()
        if not level:
            bake(v,ix,22 if hero else 11)
        if name in ('FarmHome','LanternHome','Workshop'):
            col=v['color'][:,:3].astype('f');pick=(col[:,2]>col[:,0]*1.4)&(col[:,2]>col[:,1]*1.15)&(a['p'][:,1]>3.9)
            col[pick]=np.maximum(0,np.minimum(255,col[pick][:,[2,1,0]]*[1.22,1.06,.9]+[47,14,0]))
            v['color'][:,:3]=col
        write(name+'-'+str(level),v,ix,glass)
        if level==1:
            xyz=np.ascontiguousarray(v['p'])
            write(name+'-2',v,reduced(ix,xyz,15400 if hero else 3500),glass)
    a,ix=read_part(d/'collision.bin')
    collider(name,a['p'],ix)
if __name__=='__main__':
    dirs=sorted((FL/'Landmarks').glob('LM0?'))+[FL/'Compiled'/'Kits'/k for k in 'Orchard FarmHome FarmStall Apothecary Workshop LakeInn LanternHome SunCourt CrownLookout Quay VillageMarket MoonCamp CloudSanctuary BellwakeCourt WashCourt'.split()]
    for d in dirs:
        if len(sys.argv)==1 or d.name in sys.argv:convert(d)
