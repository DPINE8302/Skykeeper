"""Portable checks for delivered source and measured data. Python 3.12, no external packages."""
import json,struct,hashlib,math,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
qa=lambda name:json.loads(Path('qa/'+name+'.json').read_text())
e=qa('editable');r=qa('reimport');d=qa('docking');a={}
assert len(e['packed_textures'])==4 and all(m['packed'] for m in e['packed_textures'].values())
for component,m in e['meshes'].items():
    assert not any(m[k] for k in ['boundary_or_nonmanifold','inconsistent_edges','unreferenced','inverted_components','zero_volume_components']),component
assert len(r)==len(e['geometry_hashes'])==7
for file,rec in r.items():
    raw=(Path('exports')/file).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==e['geometry_hashes'][file]==d['SHA256'][file]
    assert raw[:4]==b'glTF' and struct.unpack('<II',raw[4:12])==(2,len(raw))
    N=struct.unpack('<I',raw[12:16])[0];root=json.loads(raw[20:N+20]);buf=raw[N+28:]
    assert len(rec['root'])==1 and rec['root'][0][1]==[0,0,0]
    assert not rec['external_uris'] and rec['tangents']
    is_collision='Collision' in file
    assert rec['embedded_images']==(0 if is_collision else 4)
    for chart in root.get('images',[]):
        blob=root['bufferViews'][chart['bufferView']];base=blob.get('byteOffset',0)
        assert buf[base:base+blob['byteLength']]==Path('maps/'+chart['name']+'.jpg').read_bytes()
    for key,part in rec['parts'].items():
        assert part['finite_positions'] and part['zero_area']==part['bad_normals']==0,key
        assert len(part['UV'])==2 and all(p['finite'] and not p['zero'] for p in part['UV'])
        assert 0<=part['UV'][1]['range'][0]<part['UV'][1]['range'][1]<=1
    a[file]=dict(triangles=sum(p['tri'] for p in rec['parts'].values()),primitives=rec['primitives'],material_count=len(root['materials']),embedded_images=rec['embedded_images'])
    if 'Motion' not in file:continue
    assert len(root['animations'])==1
    def sample(code,n):
        acc=root['accessors'][n];view=root['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126 and acc['count']==61
        base=acc.get('byteOffset',0)+view.get('byteOffset',0)
        size=view.get('byteStride',struct.calcsize(code))
        return [struct.unpack_from('<'+code,buf,base+i*size) for i in range(acc['count'])]
    animation=root['animations'][0];assert len(animation['channels'])==3
    tracks={}
    for channel in animation['channels']:
        target=channel['target'];assert target['path']=='rotation'
        sampler=animation['samplers'][channel['sampler']];name=root['nodes'][target['node']]['name']
        times=[v[0] for v in sample('f',sampler['input'])]
        rots=sample('ffff',sampler['output']);errors=[]
        for f,(x,y,z,w) in enumerate(rots):
            assert abs(times[f]-(f+1)/30)<1.e-5
            assert abs(y)+abs(z)<.00001 and abs(x*x+w*w-1)<.00001
            t=f/60;theta=math.radians(89.3)*(1-t*t*(3-2*t))*dict(A_Seat=-1,B_Lower=2,C_Upper=-2)[name]
            diff=2*math.atan2(x,w)-theta
            errors.append(abs(math.degrees(math.atan2(math.sin(diff),math.cos(diff)))))
        assert max(errors)<.0001,(name,max(errors))
        tracks[name]={'keys':len(rots),'max_angle_error_deg':max(errors)}
    a[file]['clip']={'name':animation['name'],'start_s':times[0],'end_s':times[-1],'tracks':tracks}
for k,budget in enumerate([24000,10000,3000]):
    assert a[f'SHP-10_LOD{k}.glb']['triangles']<=budget
m=d['motion'];assert len(m['world_hits'])==len(m['internal_hits'])==0 and m['minY']>=.69999
assert d['floor']['unexpected']==0 and d['floor']['edge_max_error']<.002
assert all(p['contacts']==0 for p in d['clearance']['environment'])
assert not any(d['stow_guard']['outside_hits']) and d['stow_guard']['blocked_rays']==d['stow_guard']['tested']==48
assert all(abs(p['lowest']-.70)<.0001 and abs(p['highest']-.805)<.0001 and p['step_max']<.003 for p in d['support']['lanes'])
print(json.dumps(a,indent=2))
