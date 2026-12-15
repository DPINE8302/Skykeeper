import json,numpy as np,struct,sys
def read(path):
 f=open(path,"rb");f.seek(12);n=struct.unpack("<I",f.read(4))[0];f.read(4);j=json.loads(f.read(n));f.read(8);buf=f.read()
 def attr(i):
  a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']];sz={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']];t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];return np.frombuffer(buf,dtype=t,offset=a.get('byteOffset',0)+v.get('byteOffset',0),count=sz*a['count']).reshape(-1,sz)
 return j,attr
def check(path):
    j,attr=read(path);count=0;lo=[];hi=[]
    for m in j['meshes']:
        p=m['primitives'][0];a={k:attr(i) for k,i in p['attributes'].items()}
        assert set(['POSITION','NORMAL','TEXCOORD_0','TANGENT','COLOR_0']).issubset(set(a))
        for k,v in a.items():assert np.all(np.isfinite(v)),k
        pos=a['POSITION'];rgb=a['COLOR_0'];nrm=a['NORMAL'];T=a['TANGENT'];idx=attr(p['indices']).reshape(-1,3)
        if rgb.dtype.kind=="u":
            assert rgb[:,:3].min()>=np.iinfo(rgb.dtype).max*.28,(path,m['name'],'COLOR_0 outside clay envelope')
        else:
            assert .28<=rgb[:,:3].min() and rgb.max()<=1.00001
        ctr=pos[idx].mean(axis=1);nr=nrm[idx[:,0]];tri=pos[idx]
        N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);d=(N*nr).sum(-1)
        uv=a['TEXCOORD_0'][idx];ar=np.abs(np.linalg.det(uv[:,1:,:]-uv[:,:1,:]))
        assert (d>1e-10).all(),(path,m['name'],'degenerate geometry/winding')
        assert (ar>1e-11).all(),(path,m['name'],'degenerate UV')
        count+=len(idx);lo.append(pos.min(0));hi.append(pos.max(0))
    assert all('bufferView' in i and 'uri' not in i for i in j["images"])
    lower=np.min(lo,axis=0);upper=np.max(hi,axis=0)
    bounds={'ROF-01':(3,1.50,3),'ROF-02':(3,.25,.4),'ROF-06':(3,1.50,.30),'ROF-07':(3,.25,.25)}
    print(path,count,'tris',lower,upper)
    assert np.allclose(upper-lower,bounds[path.split('/')[-1][:6]],atol=1e-5)
    print(path,count,'triangles; geometry, tangent, UV, map embedding and part bounds passed')
    return count
if __name__=='__main__':
    for path in sys.argv[1:]:check(path)

