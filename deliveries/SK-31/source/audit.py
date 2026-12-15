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
    assert rec['embedded_images']==(0 if is_collision else 2 if file=='GLD-02_LOD2.glb' else 3)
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
    animation=root['animations'][0];assert len(animation['channels'])==2
    tracks={}
    tag=file.split('_')[0];start=(.626,1.258) if tag=='GLD-01' else (.469,.936)
    for channel in animation['channels']:
        target=channel['target'];assert target['path']=='translation'
        sampler=animation['samplers'][channel['sampler']];name=root['nodes'][target['node']]['name']
        times=[v[0] for v in sample('f',sampler['input'])]
        vectors=sample('fff',sampler['output']);errors=[]
        slot=[tag+'_Reach',tag+'_Tongue'].index(name)
        for f,(x,y,z) in enumerate(vectors):
            assert abs(times[f]-(f+1)/30)<1.e-5 and abs(x)+abs(y)<1.e-6
            t=f/60;t=t*t*(3-2*t)
            errors.append(abs(z-(start[slot]*(1-t)+(.030,.057)[slot]*t)))
        assert max(errors)<1e-6,(name,max(errors))
        tracks[name]={'keys':len(vectors),'max_slide_error_m':max(errors)}
    assert len(tracks)==2
    a[file]['clip']={'name':animation['name'],'start_s':times[0],'end_s':times[-1],'tracks':tracks}
for tag,target,closed in [('GLD-01',[.08,.08,2],.799),('GLD-02',[.08,.10,1.5],.621)]:
    for k,budget in enumerate([24000,10000,3000]):
        assert a[f'{tag}_LOD{k}.glb']['triangles']<=budget
    for mode in ['LOD0','LOD1','LOD2','Motion','Collision']:
        m=d[tag][mode]
        assert m['poses']==61 and m['max_slide_error_m']<1e-6
        if mode!='Collision':
            assert not any(m['intersections_by_pair']) and not m['interfering_poses']
            assert math.dist(m['states'][0]['size'],target)<1e-5
            assert math.dist(m['states'][-1]['size'],[*target[:2],closed])<1e-5
            sockets=r[tag+'_'+mode+'.glb']['sockets']
            for role in ['Heel','Mid','Tip']:assert 'SKT_'+tag+'_'+role in sockets,sockets
    rings=qa('sections')[tag]
    assert all(rings[s]['closed_contours']>=2 for s in ['Foot','Reach']) and rings['Tongue']['closed_contours']==1
for tier,data in d['pack_study'].items():
    assert data['poses']==61 and not data['failed_separation_poses']
    assert data['largest_axis_error_m']<1e-6
    assert not data['direct_pin_fits'] and all(data['direct_pin_triangle_contacts'])
    assert data['minimum_pack_Z_clearance_m']>.0119 and data['minimum_sibling_X_clearance_m']>.0117
    assert math.dist(data['samples'][0]['pack_and_three_rails']['size'],[.4,.85,.412])<1e-5
for k,v in qa('travel').items():
    if k=='method':continue
    assert len(v)==3 and set(v)=={'Foot_Reach','Reach_Tongue','Foot_Tongue'}
    for info in v.values():assert info['unresolved']==0 and info['AABB_culled']+sum(info['axis_culled'].values())==info['pairs']
for k,rec in qa('uv').items():assert not rec['UV1_positive_area_overlap_pairs']
print(json.dumps(a,indent=2))
