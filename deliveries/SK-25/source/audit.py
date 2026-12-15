"""Portable checks for delivered source and measured data. Python 3.12, no external packages."""
import json,struct,hashlib,math,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
qa=lambda name:json.loads(Path('qa/'+name+'.json').read_text())
e=qa('editable');r=qa('reimport');d=qa('fit');a={}
assert len(e['packed_textures'])==4 and all(m['packed'] for m in e['packed_textures'].values())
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
    assert rec['embedded_images']==(0 if is_collision else 4 if file.startswith('GLD-10') else 2)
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
    animation=root['animations'][0];assert len(animation['channels'])==(1 if file.startswith('SHP-08') else 2)
    tracks={}
    for channel in animation['channels']:
        target=channel['target'];assert target['path']=='rotation'
        sampler=animation['samplers'][channel['sampler']];name=root['nodes'][target['node']]['name']
        times=[v[0] for v in sample('f',sampler['input'])]
        rots=sample('ffff',sampler['output']);errors=[]
        for f,(x,y,z,w) in enumerate(rots):
            assert abs(times[f]-(f+1)/30)<1.e-5
            assert abs(x)<1.e-5 and abs(x*x+y*y+z*z+w*w-1)<1e-5
            if name=='Rudder_Bearing':
                assert abs(z)<1.e-5;v=y
                theta=math.radians(37)*math.sin(math.tau*f/60)
            else:
                assert name in ['Fan_L','Fan_R'] and abs(y)<1e-5;v=z
                theta=(1 if name=='Fan_L' else -1)*math.radians(24)*math.sin(math.pi*f/60)**2
            diff=2*math.atan2(v,w)-theta
            errors.append(abs(math.degrees(math.atan2(math.sin(diff),math.cos(diff)))))
        assert max(errors)<.0001,(name,max(errors))
        tracks[name]={'keys':len(rots),'max_angle_error_deg':max(errors)}
    a[file]['clip']={'name':animation['name'],'start_s':times[0],'end_s':times[-1],'tracks':tracks}
for tag,target in [('SHP-08',[.20,2,1]),('GLD-10',[.40,.85,.30])]:
    for k,budget in enumerate([24000,10000,3000]):
        assert a[f'{tag}_LOD{k}.glb']['triangles']<=budget
    for mode in ['LOD0','LOD1','LOD2','Motion','Collision']:
        m=d[tag][mode]
        if tag=='SHP-08':
            assert m['max_yaw_error_rad']<1e-5 and m['frames']==61
            assert not any(m['moving_triangle_contacts_hull_lamp_carrier'])
            if mode!='Collision':
                assert math.dist(m['neutral_world']['size'],target)<1e-5
                assert len(m['upper_shoe_gaps_m'])==12 and max(m['upper_shoe_gaps_m'])<1e-5
        else:
            assert math.dist(m['neutral']['size'],target)<1e-5
            assert abs(m['wearer_size']['size'][1]-1.80)<1e-5
            if mode=='Collision':
                assert not m['folded_guard_vs_wearer']
                continue
            assert m['max_angle_error_rad']<1e-5 and m['frames']==61
            assert not m['saddle_vs_wearer'] and not any(m['contacts_leftRight_saddle_wearer'])
            assert m['min_center_gap_m']>.0049
for k,rec in qa('uv').items():assert not rec['UV1_positive_area_overlap_pairs']
print(json.dumps(a,indent=2))

