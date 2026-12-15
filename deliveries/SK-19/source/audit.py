"""Portable checks for delivered source and measured data. Python 3.12, no external packages."""
import json,struct,hashlib,math,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
qa=lambda name:json.loads(Path('qa/'+name+'.json').read_text())
e=qa('editable');r=qa('reimport');d=qa('fit');a={}
assert len(e['packed_textures'])==3 and all(m['packed'] for m in e['packed_textures'].values())
for component,m in e['meshes'].items():
    assert not any(m[k] for k in ['boundary_or_nonmanifold','inconsistent_edges','unreferenced','inverted_components','zero_volume_components']),component
assert len(r)==len(e['geometry_hashes'])==10
for file,rec in r.items():
    raw=(Path('exports')/file).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==e['geometry_hashes'][file]==d['dependencies'][file]
    assert raw[:4]==b'glTF' and struct.unpack('<II',raw[4:12])==(2,len(raw))
    N=struct.unpack('<I',raw[12:16])[0];root=json.loads(raw[20:N+20]);buf=raw[N+28:]
    assert len(rec['root'])==1 and rec['root'][0][1]==[0,0,0]
    assert not rec['external_uris'] and rec['tangents']
    is_collision='Collision' in file
    assert rec['embedded_images']==(0 if is_collision else 2 if file.startswith('SHP-04') else 3)
    for chart in root.get('images',[]):
        blob=root['bufferViews'][chart['bufferView']];base=blob.get('byteOffset',0)
        assert buf[base:base+blob['byteLength']]==Path('maps/'+chart['name']+'.jpg').read_bytes()
    for key,part in rec['parts'].items():
        assert part['finite_positions'] and part['zero_area']==part['bad_normals']==0,key
        assert len(part['UV'])==2 and all(p['finite'] and not p['zero'] for p in part['UV'])
        assert 0<=part['UV'][1]['range'][0]<part['UV'][1]['range'][1]<=1
    a[file]=dict(triangles=sum(p['tri'] for p in rec['parts'].values()),primitives=rec['primitives'],material_count=len(root['materials']),embedded_images=rec['embedded_images'])
    mast=file.startswith('SHP-04')
    if mast:assert 'SKT_Sail' in rec['sockets']
    if not is_collision and not mast:
        assert all(len(p.get("targets",[]))==4 for m in root['meshes'] if 'Silk' in m['name'] for p in m['primitives'])
    if 'Motion' not in file:continue
    assert len(root['animations'])==1
    def sample(code,n):
        acc=root['accessors'][n];view=root['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126
        base=acc.get('byteOffset',0)+view.get('byteOffset',0)
        size=view.get('byteStride',struct.calcsize(code))
        return [struct.unpack_from('<'+code,buf,base+i*size) for i in range(acc['count'])]
    animation=root['animations'][0]
    assert len(animation['channels'])==(1 if mast else 3)
    tracks={}
    for channel in animation['channels']:
        target=channel['target'];kind=target['path']
        sampler=animation['samplers'][channel['sampler']];name=root['nodes'][target['node']]['name']
        times=[v[0] for v in sample('f',sampler['input'])]
        assert len(times)==61 and all(abs(t-(i+1)/30)<1.e-5 for i,t in enumerate(times))
        data=sample({'weights':'f','rotation':'ffff','translation':'fff'}[kind],sampler['output'])
        errors=[];angles=[];S=7.29-2.32371
        for i in range(61):
            t=i/60;t=t*t*(3-2*t)
            if kind=='weights':
                assert name=='SHP-05_Silk_L0' and len(data)==244
                errors.extend(abs(data[i*4+j-1][0]-max(0,1-abs(4*t-j))) for j in range(1,5))
            elif kind=='rotation':
                assert name=='SHP-05_Yard' and len(data)==61
                x,y,z,w=data[i]
                assert abs(x)+abs(y)<1.e-6 and abs(z*z+w*w-1)<1.e-5
                q=math.atan2(2.625,3.72)*(1-t)+math.atan(.218)*t
                errors.append(abs(2*math.atan2(z,w)-q))
            else:
                assert name==('SKT_TravellingRing' if mast else 'SHP-05_Yard')
                assert len(data)==61
                gap=S+(.60-S)*t
                errors.append(math.dist((0,gap+(2.32371 if mast else 0),0),data[i]))
        assert max(errors)<.00001,(name,max(errors))
        tracks[name+'/'+kind]={'keys':len(times),'max_error_m_rad_or_weight':max(errors)}
    a[file]['clip']={'name':animation['name'],'start_s':times[0],'end_s':times[-1],'tracks':tracks}
assert d['pose']['single_root']=='Cutter_WL'
assert all(m['UV1_positive_area_overlap_pairs']==0 for m in qa('uv').values())
for tag,target in [('SHP-04',[.28,10,.28]),('SHP-05',[.20,8,6])]:
    for k,budget in enumerate([24000,10000,3000]):
        assert a[f'{tag}_LOD{k}.glb']['triangles']<=budget
        assert math.dist(d['static'][f'LOD{k}'][tag]['size'],target)<.0002
for mode,rec in d['static'].items():
    assert rec['mast_vs_wheel']==rec['sail_vs_ship']==0
    assert all(abs(h-.70)<.001 for h in rec['foot_surface_y_m'])
    for route in ['existing','foredeck']:
        m=rec[route]
        assert m['route_min_m']>.038 and m['unsupported']==m['obstructions']==0
assert d['roll_envelope']['tested_pairs']==1891 and len(d['pose']['samples'])==61
for el in d['pose']['samples']:
    assert el['traveller_error_m']<.00001
    assert not any(el[k] for k in ['sleeve_vs_mast','yard_vs_boom','sail_vs_ship','yard_vs_pine','canvas_projection_inversions'])
    assert el['forward_clear'] and el['shoulder_clear'] and el['camera_min_m']>.10
print(json.dumps(a,indent=2))

