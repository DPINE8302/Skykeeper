"""Private integration ledger. No automatic approval or publication."""
import argparse, json, hashlib
from pathlib import Path
root = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((root / path).read_text())
data = read('docs/data/blueprint.json')
p = dict(data['production'])
p['assets'] = [a for a in p['assets'] if not a['id'].startswith('CHR-')]
batch = read('docs/briefs/index.json')
ledger = read('coordination/world/accepted.json')
extra = read('docs/data/assembly.json')
room_ids=read('docs/data/rooms.json')
nodes = {}
def add(k, label, needs=()):
    if k in nodes:
        raise ValueError('Duplicate '+k)
    nodes[k] = (label, list(dict.fromkeys(needs)))
add('SCALE','Unity import, URP material and traversal calibration')
for part in p['assets']:
    add(part['id'], part['name'], ['SCALE'])
for building in p['buildings']:
    k = building['id']
    add('FIT-'+k, building['foundation']+' / '+building['roof']+' / partitions and approach',
        ['SCALE', *extra.get(k, [])])
    rooms={rid:label for rid,label in room_ids.items() if rid.startswith(k+'-R')}
    if sorted(rooms.values())!=sorted(r['label'] for r in building['rooms']):
        raise ValueError('Update stable room registry for '+k)
    for rid,label in rooms.items():
        add(rid,label,['FIT-'+k,*building['kit'],*building['dressing']])
    add(k, building['name'], ['FIT-'+k,*rooms])
for k,site in p['sites'].items():
    houses = [b['id'] for b in p['buildings'] if b['site']==k]
    if bool(houses)==(k in p['openSites']):
        raise ValueError('Site register mismatch '+k)
    add(k,site['name'],['SCALE',*houses,*extra.get(k,[])])
add('RF-01','Storm steering and camera recovery',['SCALE'])
add('RF-02','Water to air and back',['RF-01',*batch[0]['ids']])
add('RF-03','Orchard and rift scale traversal',['SCALE','L-02'])
add('PILOT','Cottage, lane and second assembly',['L1','L-03','RF-03'])
regions={r['key']:r for r in data['world']['regions']}
roads = p['roads'] + p['optionalLinks']
for i,r in enumerate(roads):
    a,b=r['start'],r['end']
    if i and i<len(p['roads']) and a!=roads[i-1]['end']:
        raise ValueError('Disconnected main route '+a)
    add(a+'-'+b,r['mode'],[a,b]+(['RF-02'] if r['mode']=='ship' else []))
if set(p['sites'])!={r[end] for r in roads for end in ('start','end')}:
    raise ValueError('Unrouted site')
for k in 'LBCSMRK':
    r=regions[k]
    local=[e['start']+'-'+e['end'] for e in roads if e['start'][0]==e['end'][0]==k]
    add('ZONE-'+k,r['name'],['PILOT',*r['ids'],*local])
add('RF-04','Storm through Lantern and onward crossing',['ZONE-L','RF-02','L6-B5'])
add('WORLD','Continuous campaign',['RF-04',*['ZONE-'+k for k in regions],
    *[r['start']+'-'+r['end'] for r in roads]])
finish=read('coordination/world/finish.json')
for key,label,requires,owner,proof in finish:
    needs=requires.split()
    if key=='AUDIT':
        needs.extend([a['id'] for a in p['assets']]+list(room_ids)+[b['id'] for b in p['buildings']])
    add(key,label,needs)
if set(extra)-set(p['sites'])-{b['id'] for b in p['buildings']}:
    raise ValueError('Unknown extra scope')
if set(ledger)-set(nodes):
    raise ValueError('Unknown signoff')
source={a['id']:a for a in p['assets']}
materials={m['id']:m for m in p['materials']}
source={k:[a,materials[a['material']]] for k,a in source.items()}
for b in p['buildings']:
    source[b['id']]=source['FIT-'+b['id']]=b
source.update({k:proof for k,_,_,_,proof in finish})
source.update(p['sites'])
source.update({e['start']+'-'+e['end']:e for e in roads})
valid={}
stale=[]
def signature(k,valid=None):
    if valid is None: valid=globals()["valid"]
    label,deps=nodes[k]
    body=[k,label,source.get(k),[(d,valid.get(d)) for d in deps]]
    return hashlib.sha256(json.dumps(body).encode()).hexdigest()
def evaluate(ledger):
    valid,stale={},[]
    if set(ledger)-set(nodes):
        raise ValueError('Unknown signoff')
    for k,(label,deps) in nodes.items():
        if any(d not in nodes for d in deps):
            raise ValueError('Unknown prerequisite '+k)
        if k not in ledger:
            continue
        entry=ledger[k]
        if ((k in ('FINALQA','RELEASE') and entry.get('revision')!=ledger.get('RC',{}).get('revision'))
            or not all(d in valid for d in deps) or entry.get('basis')!=signature(k,valid)
            or not all(str(entry.get(f,'')).strip() for f in ('reviewer','revision','evidence','date'))):
            stale.append(k)
        else:
            valid[k]=entry['revision']+'@'+signature(k,valid)
    return valid,stale
valid,stale=evaluate(ledger)
def report(k):
    if k not in nodes:
        raise SystemExit('Unknown ID '+k)
    label,deps=nodes[k]
    missing=[d for d in deps if d not in valid]
    print(k,label)
    if missing:
        print('Awaiting review:',', '.join(missing))
    elif k in valid:
        print('Recorded',ledger[k]['revision'])
    else:
        print('Eligible for manual review. Basis:',signature(k))
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('ids',nargs='*')
    opts=args.parse_args()
    print(len(valid),'current signoffs,',len(stale),'incomplete or stale')
    for k in opts.ids or ['SCALE','L-02','PILOT','RF-04','WORLD','RELEASE']:
        report(k)
    if stale:
        raise SystemExit('Re-review required: '+', '.join(stale))
