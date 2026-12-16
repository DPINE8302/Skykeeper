"""Read-only grouped asset staging. Never transfers or deletes files."""
import argparse, csv, io, json, re
from collections import defaultdict
import world
from storage_gate import MIN_FREE

houses = {b['id']: b for b in world.p['buildings']}
pilot = ['L-02', 'L-04', 'L-05', 'L-03']

def inputs(k):
    b = houses[k]
    return set(b['kit']) | set(b['dressing']) | set(world.extra.get(k, []))

def groups(keys, needs, sizes, limit=None):
    pending = list(keys)
    if len(set(pending)) != len(pending) or not pending:
        raise ValueError('Choose distinct building IDs')
    cost = lambda files: sum(sizes[f] for f in files)
    while pending:
        first = pending.pop(0)
        batch, used = [first], set(needs[first])
        if limit is not None and cost(used) > limit:
            raise ValueError('Insufficient staging space for '+first)
        while pending and len(batch) < 10:
            eligible = [k for k in pending if k[0]==first[0] and (k in pilot)==(first in pilot)
                        and (limit is None or cost(used | needs[k]) <= limit)]
            if not eligible: break
            k = max(eligible, key=lambda x:(cost(used & needs[x]), -cost(needs[x]-used),
                                           houses[x]['site']==houses[first]['site']))
            batch.append(k)
            used.update(needs[k])
            pending.remove(k)
        yield batch

def schedule(keys, needs, sizes, limit=None):
    for n,batch in enumerate(groups(keys, needs, sizes, limit),1):
        seen=set()
        for j,k in enumerate(batch):
            later=set().union(*(needs[x] for x in batch[j+1:]))
            yield n,k,needs[k]-seen,needs[k]-later
            seen.update(needs[k])

def register():
    keys=pilot+[k for k in houses if k not in pilot]
    needs={k:inputs(k) for k in keys}
    sizes={a:1 for ids in needs.values() for a in ids}
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(['Group','Building','Name','Site','Use','Layout','Story','Rooms','Required IDs','First use','Last use','Plan'])
    for n,k,new,last in schedule(keys,needs,sizes):
        b=houses[k]
        rooms=' | '.join(r+' '+name for r,name in world.room_ids.items() if r.startswith(k+'-RM-'))
        writer.writerow([n,k,b['name'],b['site'],b['role'],b['layout'],b['story'],rooms,
                         *[' '.join(sorted(x)) for x in (needs[k],new,last)],
                         'https://dpine8302.github.io/Skykeeper/#house-'+k])
    return out.getvalue()

def private(plan):
    keys=plan['ready']
    free,reserve=plan['free_bytes'],plan['reserve_bytes']
    if type(free)!=int or type(reserve)!=int or reserve<=0 or free<MIN_FREE:
        raise ValueError('Measure free space and reserve all concurrent writes first')
    sizes={}
    files=defaultdict(set)
    for a,asset in plan['assets'].items():
        if not asset['revision'] or asset['verified'] is not True or not asset['files']:
            raise ValueError('Unverified or empty input '+a)
        for path,entry in asset['files'].items():
            sha,size=entry['sha256'],entry['bytes']
            if not path or not re.fullmatch('[0-9a-f]{64}',sha) or type(size)!=int or size<=0 or sizes.setdefault(sha,size)!=size:
                raise ValueError('Invalid file record '+a)
            files[a].add(sha)
    needs={}
    for k in keys:
        ids=inputs(k)|set(plan['additional'][k])
        if ids-files.keys():raise ValueError('Missing pins for '+k+' '+str(sorted(ids-files.keys())))
        needs[k]=set().union(*(files[a] for a in ids))
    return [dict(group=n,building=k,first_use=sorted(new),last_use=sorted(last),
                 stage_bytes=sum(sizes[f] for f in new))
            for n,k,new,last in schedule(keys,needs,sizes,free-MIN_FREE-reserve)]

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--private',type=argparse.FileType('r'))
    args=parser.parse_args()
    if args.private:
        print(json.dumps(private(json.load(args.private)),indent=2))
    else:
        print(register(),end='')
