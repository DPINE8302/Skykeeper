"""Compare preserved corner signatures of linear colour, base and wind UVs between each GLB and reopened master."""
from pathlib import Path
from collections import Counter
import bpy,sys,struct,json,numpy as np
def signatures(p):
    data=p.read_bytes();N=struct.unpack_from('<I',data,12)[0]
    j=json.loads(data[20:20+N]);b=data[28+N:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
        return np.frombuffer(b[v['byteOffset']:v['byteOffset']+v['byteLength']],dtype='<u2' if a['componentType']==5123 else '<f4').reshape(a['count'],-1)
    cnt=[]
    for group in j['meshes'][0]['primitives']:
        attrs=group['attributes']
        pos=acc(attrs['POSITION'])[:,[0,2,1]].copy();pos[:,1]*=-1
        uv0=acc(attrs['TEXCOORD_0']).copy();uv1=acc(attrs['TEXCOORD_1']).copy()
        uv0[:,1]=1-uv0[:,1];uv1[:,1]=1-uv1[:,1]
        a=np.column_stack([pos,uv0,uv1,acc(attrs['COLOR_0'])])[acc(group['indices']).ravel()]
        cnt.append(a)
    return np.vstack(cnt)
output={}
for p in sorted(Path('Source').glob('FLR2-*.blend')):
    bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False)
    for obj in bpy.data.objects:
        me=obj.data;tag=obj.name
        i0=me.uv_layers[0].data;i1=me.uv_layers[1].data
        colour=me.color_attributes[0];print(colour.data_type,colour.domain)
        gen=[(*me.vertices[loop.vertex_index].co,*i0[i].uv,*i1[i].uv,*colour.data[loop.vertex_index if colour.domain=='POINT' else i].color) for i,loop in enumerate(me.loops)]
        src=signatures(Path('Models')/(tag+'.glb'))
        dst=np.array(gen,dtype='float32')
        def key(a):return [tuple(v) for v in np.round(a[:,:7]*1e5).astype('int64')]
        sk=key(src);dk=key(dst)
        assert Counter(sk)==Counter(dk)
        by_key={}
        for v,c in zip(sk,src[:,7:]):by_key.setdefault(v,[]).append(c)
        peak=0
        for v,c in zip(dk,dst[:,7:]):
            pool=by_key[v]
            dist=np.max(np.abs(pool-c),axis=1)
            n=int(np.argmin(dist))
            peak=max(peak,float(dist[n]))
            pool.pop(n)
        print(tag,len(gen),peak)
        # Blender glTF importer uses 8-bit sRGB by default. Keep original float glTF as master for colour.
        assert peak<=.0046
        output[tag]=dict(comparedCornerCount=len(gen),positionUV0UV1CornerSignaturesEqual=True,quantum=.00001,maximumLinearColourError=peak,colourStorage=colour.data_type)
Path('Tests/corners.json').write_text(json.dumps(output,indent=2))
