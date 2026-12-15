"""Compare preserved corner signatures of base and wind UVs between each GLB and reopened master."""
from pathlib import Path
from collections import Counter
import bpy,sys,struct,json,numpy as np
def signatures(p):
    data=p.read_bytes();N=struct.unpack_from('<I',data,12)[0]
    j=json.loads(data[20:20+N]);b=data[28+N:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
        return np.frombuffer(b[v['byteOffset']:v['byteOffset']+v['byteLength']],dtype='<u2' if a['componentType']==5123 else '<f4').reshape(a['count'],-1)
    cnt=Counter()
    for group in j['meshes'][0]['primitives']:
        attrs=group['attributes']
        pos=acc(attrs['POSITION'])[:,[0,2,1]].copy();pos[:,1]*=-1
        uv0=acc(attrs['TEXCOORD_0']).copy();uv1=acc(attrs['TEXCOORD_1']).copy()
        uv0[:,1]=1-uv0[:,1];uv1[:,1]=1-uv1[:,1]
        a=np.column_stack([pos,uv0,uv1])[acc(group['indices']).ravel()]
        cnt.update(map(tuple,np.round(a*1e5).astype('int64')))
    return cnt
output={}
for p in sorted(Path('Source').glob('FLR2-*.blend')):
    bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False)
    for obj in bpy.data.objects:
        me=obj.data;tag=obj.name
        i0=me.uv_layers[0].data;i1=me.uv_layers[1].data
        gen=[(*me.vertices[loop.vertex_index].co,*i0[i].uv,*i1[i].uv) for i,loop in enumerate(me.loops)]
        src=signatures(Path('Models')/(tag+'.glb'))
        dst=Counter(map(tuple,np.round(np.array(gen,dtype='float32')*1e5).astype('int64')))
        print(tag,len(gen),sum((src-dst).values()),sum((dst-src).values()))
        assert src==dst
        output[tag]=dict(comparedCornerCount=len(gen),positionUV0UV1CornerSignaturesEqual=True,quantum=.00001)
Path('Tests/corners.json').write_text(json.dumps(output,indent=2))
