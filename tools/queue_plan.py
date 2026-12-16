"""Read-only work preparation. Never issue assignments or claim branches."""
import world
import assembly_plan
from asset_reference import ASSETS,refs,register
from collections import defaultdict

ROLES={
 'Finn':'SHP GLD TRV RIG CHR',
 'Theo':'WAL PIE TRM ROF TRS FLR STR DOR WIN BAL DOM',
 'Aster':'FUR KIT HOM FAB LMP PAP AGR BOT ARC SIG',
 'Kai':'QUA RDW BRG HYD WAT RFT',
 'Fern':'GEO CAV TRE FLR2 FX RUI',
 'Sol':'OPT GEA AST IMP'}
# Move a dependent asset into a first-fit packet only if it is still unclaimed.
FIRST={
'Finn':('SHP-04 SHP-05','Cutter mast and sail','Check the mast foot against the approved deck reference, sail clearance over the helm and folded silhouette. Report the socket coordinates for RF-02.'),
'Theo':('TRM-01 TRS-01','Orchard cottage support section','Fit one plinth and one truss section to the SK-14 gable study. Prove a load path, dry ridge and player headroom at L-02. Return unsupported spans to CORE.'),
'Aster':('FUR-01 FUR-07 FUR-09 LMP-03','Cider press furniture','Fit the L-03 supply and receiving rooms. Preserve the barrel route, press sweep, readable seal and hanging lamp clearance.'),
'Kai':('RDW-01 RDW-05','Apple lane transition','Fit the cobble to dirt transition at L1. Test the threshold lip, drainage and walking line without modifying the terrain.'),
'Fern':('TRE-07 TRE-08','Orchard edge','Compare mature tree and shrub sightlines at human height. Keep the cottage approach and fruit ladder route clear. Inspect wind and LOD changes.'),
'Sol':('OPT-05 OPT-07 OPT-10','Sunspire receiver','Bench-test the shutter, prism and receiver against the existing mirror centreline. Document occlusion and required clearance. No S2 placement.')}
PROOF={
'Finn':'Demonstrate pivot or rig travel, reference orientation and gameplay-camera clearance. Review character, cloth and flight interfaces with CORE before replication.',
'Theo':'Join three repeats and an end condition. Show interior and exterior faces, collision seams, headroom and a section at a player opening.',
'Aster':'Show function, handling or reading distance, physical support, collision and clear circulation in the named consumer space.',
'Kai':'Test both directions through a joined module. State support, slope, datum, clearance and moving interfaces. Confirm the terrain owner before placement.',
'Fern':'Test placement at two slopes, silhouette at three distances, alpha or surface seams and traversal visibility. Budget overdraw on target hardware.',
'Sol':'Document the mechanism’s purpose, sockets, service access, moving bounds and reset state. Demonstrate the optical or mechanical path.'}
ZONES={'L':'Follow harvest cargo from Apple lane to the western mooring. Relight the Lantern and verify the river detour.',
'B':'Trace customs marks through the shipyards. Ring the tower, restore the pass and keep the berth clear.',
'C':'Follow the watershed from nursery to Heart Tree. Confirm water state survives the return from Sunspire.',
'S':'Align working mirrors, read the tower response, unlock local flight and return to Cloudwood.',
'M':'Connect library clues to the night instruments. Protect quiet garden views and the open bridge.',
'R':'Descend into the continental scar, inspect the ruins, aim the buried mirror and recover via the lift.',
'K':'Restore balance at Everlight, allow darkness and depart at sunrise. Retain the rift.'}

def generate(items,valid):
    assets={a['id']:a for a in world.p['assets']}
    free={i['id'] for i in items if (not i['issue'] or i.get('state')=='Rejected') and not i['approved']}
    packets=[]
    def push(stage,key,title,lead,ids,needs,test,site='',notes=''):
        missing=[d for d in dict.fromkeys(needs) if d not in valid]
        packets.append(dict(stage=stage,key=key,title=title,owner=lead,ids=ids,needs=missing,
            test=test,site=site,notes=notes,passed=key in valid))
    def asset_packet(agent,keys,title,proof):
        ids=[k for k in keys if k in free]
        if not ids:return
        free.difference_update(ids)
        refs=' · '.join(k+' / '+assets[k]['material']+' / '+' × '.join(map(str,assets[k]['dims']))+' m / '+assets[k]['familyPlate'] for k in ids)
        push('Parts','KIT-'+ids[0],title,agent,ids,['SCALE'],proof,notes='Start with a single isolated sample. Review the consumer, previous handoff, ID availability and fit before approving repeats. '+refs)
    for agent,(keys,title,proof) in FIRST.items():
        asset_packet(agent,keys.split(),title,proof)
    family={prefix:name for name,prefixes in ROLES.items() for prefix in prefixes.split()}
    groups=defaultdict(list)
    for k in assets:
        if k in free:groups[k.split('-')[0]].append(k)
    for prefix,keys in groups.items():
        owner=family[prefix]
        for start in range(0,len(keys),6):
            asset_packet(owner,keys[start:start+6],assets[keys[0]]['group'],PROOF[owner])
    def gate(stage,key,owner,test,site='',notes='',requires=()):
        label,deps=world.nodes[key]
        push(stage,key,label,owner,[],[*deps,*requires],test,site,notes)
    gate('Pilot','SCALE','CORE','Reimport the six first samples into an isolated Unity URP scene. Compare a 1 m gauge, +Z orientation, 1.5 × 2.4 m opening, pivots, LODs and material swatches. Resolve B5 ground and lake offsets separately. Record each accepted asset revision.')
    for i,test in enumerate(['Test steering, input recovery, camera and the storm reveal in Play Mode.','Sail, lift off and return to the same waterline. Verify boarding and controller continuity.','Check walking times, sightlines and door widths at L1–L4 and fall recovery at R2–R5.','Play from the storm to B5, validating the first crossing, sound, art and performance.'],1):
        gate('Pilot','RF-0'+str(i),'CORE',test)
    gate('Pilot','PILOT','CORE','Walk L-02, L-04 and L-05 at Apple lane and compare L-03 at Orchard square. Reuse the module kit without repeating floor plans. Retest terrain scale.')
    priority=['L-02','L-04','L-05','L-03','L-01']
    def rank(b):return priority.index(b['id']) if b['id'] in priority else 10+'LBCSMRK'.index(b['id'][0])
    for b in sorted(world.p['buildings'],key=rank):
        k=b['id']
        fit='FIT-'+k
        prep=[] if k=='L-02' else (['L-02'] if k in priority[:4] else ['PILOT'] if k.startswith('L') else ['SLICE'])
        desc=f"{b['width']} × {b['depth']} m · {b['foundation']} · {b['roof']} · door X/Z {b['doorXZ']} · Y {b['y']} · inward yaw {b['yawIn']}°. {b['story']}"
        kit=', '.join(f'{a} × {qty}' for a,qty in b['kit'].items())
        gate('Shell fit',fit,'CORE','Theo supplies the support section. CORE checks approach, slope, partition openings, roof load path, threshold and camera. Resolve missing roof and foundation IDs before repeating.',b['site'],desc+' Kit: '+kit,prep)
        rooms=world.nodes[k][1][1:]
        todo=[r for r in rooms if r in free]
        if todo:
            needs=world.nodes[rooms[0]][1]
            push('Interiors','ROOMS-'+k,b['name'],'Aster',todo,[*prep,*needs],'Fit each room separately, with light, purpose, furniture, player clearance and story evidence. Supply door-to-room and return routes for CORE to reproduce after reload. Never check a room from a shell.',b['site'],desc+' Dressing: '+', '.join(b['dressing']))
        push('Buildings',k,b['name'],'CORE',[k] if k in free else [],[*prep,*world.nodes[k][1]],'Integrate the supported exterior and all approved rooms. Verify normal approach, entry, interaction, exit and streaming reload. Record a separate native review for this placement.',b['site'],desc)
    for z in 'LBCSMRK':
        for k,s in world.p['sites'].items():
            if not k.startswith(z):continue
            gate('Sites',k,'CORE','Kai checks access, Fern checks vegetation and sightlines. CORE owns scene placement. Test audio, collision, navigation and memory on unload. '+world.p['openSites'].get(k,'Inspect adjoining façades and walk every entrance.'),k,ZONES[z],[] if k in ('L1','B5') else ['PILOT'] if z=='L' else ['SLICE'])
        gate('Regions','ZONE-'+z,'CORE',ZONES[z]+' Reconcile all parcels, local routes, regional motif, landmark views, checkpoints and timings.',requires=[] if z=='L' else ['SLICE'])
    for r in world.roads:
        a,b=r['start'],r['end']
        text=r.get('note',f"Plan {r.get('metres')} m · {r.get('seconds')} s. Compare actual traversal time and rise.")
        gate('Routes',a+'-'+b,'CORE',text+' Test transition, interruption and resume. '+{'ship':'Board, launch, stream and dock the same ship.','glide':'Verify unlock, missed landing recovery and onward ship access.'}.get(r['mode'],'Walk both ways. Check camera, audio seams and backtracking.'),a,world.p['sites'][a]['name']+' → '+world.p['sites'][b]['name'])
    for owner,site,gate_id,title,test in [
        ('Finn','L6','RF-02','Vessel continuity','Compare hull, deck, helm, rig and ramp across the waterline, takeoff and docking poses. Hand CORE a socket map and repeatable transition test.'),
        ('Theo','L1','L-02','Construction audit','Check seam repeats, full sections and roof bearing at the cottage, mill and port buildings. Return an annotated defect list by ID.'),
        ('Aster','L3','PILOT','Interior continuity','Audit every room against its profession, clue and furniture route. Trace the cider seal from the press to Bellwake. Record obstructed doors by room ID.'),
        ('Kai','B5','RF-04','Access and infrastructure','Reconcile shore, fenders and ramp in section. Produce a route-by-route collision and recovery checklist for CORE, including the three open sites.'),
        ('Fern','C5','ZONE-C','Ecology and scenery','Compare tree scale, wind anchors, water contact, alpha edges and LOD transitions along the forest route. Return collision and occlusion risks by viewpoint.'),
        ('Sol','S2','LIGHT','Puzzle continuity','Map each control, beam, receiver and reset state from the first mirror to Everlight. Supply interrupted and restored state tests for CORE.')]:
        push('Maker checks','QA-'+owner.upper(),title,owner,[],[gate_id],test,site,'After your last assigned kit, audit its consumers. Submit findings and isolated fixes only. CORE owns the native run.')
    gate('Campaign','WORLD','CORE','Connect all sites and route transitions. Compare first playthrough and optional exploration, re-entry and saved state across the complete continent.',requires=['SLICE'])
    for key,title,deps,owner,proof in world.finish:
        gate('Gameplay' if key in ('CONTROL','TRAVEL','LIGHT','STATE','SLICE') else 'Release',key,owner,proof)
    return packets

def brief(packet,index):
    x=packet
    key=x['key']
    url='https://dpine8302.github.io/Skykeeper/'
    lines=[f"# {key} · {x['title']}",'',f"Proposed lead · {x['owner']}  |  {x['stage']}",
           'Planning copy only. Recheck live assignments and prerequisites before work. Alise assigns the next free batch and SK number for cloud orders. CORE owns shared scenes and integration.',
           '','Before each batch, every 30 minutes and after interruptions, follow https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md · Confirm current, next and fallback IDs with Alise. Measure free space, checkpoint IDs and verify private OneDrive download, SHA-256 and reopen. Preserve originals. Resume missing work only. Report blockers and next action to Alise.','',x['notes'],x['test'],'',
           '## Outstanding reviews',', '.join(x['needs']) or ('Already signed off' if x['passed'] else 'None listed. Verify the live ledger and current handoff.')]
    if x['stage'] in ('Buildings','Interiors','Shell fit'):
        lines+=['','Use [assembly.csv]('+url+'assembly.csv) and the [shared input procedure](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ASSEMBLY.md). Pin verified shared files once per group. Submit distinct overrides, room evidence and dependency versions.']
    if x['site']:
        lines+=['',f"[Site {x['site']}]({url}#site-{x['site']}) · [Camera study]({url}art/sites/Site-{x['site']}.webp)"]
    house=key.split('-')[-2:]
    bid='-'.join(house)
    if bid in index and index[bid]['kind']=='Building':
        lines+=['',f"[Building plan]({url}#house-{bid})"]
    if x['ids']:
        lines+=['','## Deliverables']
        for i in x['ids']:
            record=index[i]
            route='item-'+i if record['kind']=='Asset' else 'house-'+i.split('-RM-')[0]
            lines.append(f"- [ ] {i} · [{record['name']}]({url}#{route})")
            if i in ASSETS:
                a=ASSETS[i]
                sheet,family,test=refs(a)
                lines.append(f"  - [Style]({url}art/{sheet}) · [Family]({url}art/{family}) · {a['group']} / {a['site']} · {test}")
    lines+=['','## Proof and handoff',
       '- [ ] Open both references for each asset. Identify the matching view or document a family-only reference. Compare actual renders, correct and retest. Follow [review instructions](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/REFERENCE.md).',
       '- [ ] Confirm scope, owner, dependencies, actual source revision and recovery location. Preserve existing branches.',
       '- [ ] Review relevant art and measurements. Report missing interfaces before making shared changes.',
       '- [ ] Reproduce the test above. Record the version, environment, evidence, failures and next exact action.',
       '- [ ] Post public-safe progress on the assigned issue and PR. Keep production files and private links off GitHub. Verify the downloaded SHA-256 or mark pending. Never mark native work complete using a render.',
       '- [ ] Mira alone owns final QA. See coordination/FINAL-QA.md. CORE records native results and any rework in #8. No automatic approval or release.']
    return '\n'.join(lines)+'\n'

def archive(data,dest):
    import zipfile
    index={i['id']:i for i in data['items']}
    lines=['# Skykeeper · Next work','', 'Planning snapshot only. Consult the [live hub](https://dpine8302.github.io/Skykeeper/#alise) for current scope. Existing orders remain in their own threads. The queue may change between snapshots. Start with Pilot/SCALE and the shared fit reviews.','','| Stage | ID | Lead | Work | Outstanding reviews |','|---|---|---|---|---|']
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for x in data['plan']:
            path=x['stage'].replace(' ','-')+'/'+x['key']+'.md'
            z.writestr(path,brief(x,index))
            lines.append(f"| {x['stage']} | [{x['key']}]({path}) | {x['owner']} | {x['title']} | {len(x['needs'])} |")
        z.writestr('assembly.csv',assembly_plan.register().encode('utf-8-sig'))
        z.writestr('asset-references.csv',register().encode('utf-8-sig'))
        z.writestr('START-HERE.md','\n'.join(lines)+'\n')
if __name__=='__main__':
    import json,sys
    with open(sys.argv[1]) as f:archive(json.load(f),sys.argv[2])
