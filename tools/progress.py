"""Allowlisted production statistics. Never serialize private issue text or user fields."""
from datetime import datetime
import json, re
import world
from queue_plan import generate
from pathlib import Path

JOBS=json.loads((Path(__file__).resolve().parents[1]/'docs/briefs/index.json').read_text())
REJECTED={k:int(n) for n,ids in json.loads((Path(__file__).resolve().parents[1]/'coordination/world/rejected.json').read_text()).items() for k in ids}

RESET={int(n):ids for n,ids in json.loads((Path(__file__).resolve().parents[1]/'coordination/world/reset508.json').read_text()).items()}
REJECTED.update({k:n for n,ids in RESET.items() for k in ids})

def minute(value):
    return int(datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()//60)*60

def report(text,key=None,agent=None):
    line=text.strip().split('\n',1)[0].lstrip('*# >')
    flags=re.I
    tag=r'(ACK|BLOCKED|HANDOFF|UPDATE|HOLD|ORDER)\b'
    lead=re.match(tag,line,flags)
    if lead and lead[1].upper() in ('HOLD','ORDER'):return lead[1].upper(),None
    if key and agent:
        sep=r'[\s·:—–*|,-]+'
        who=re.escape(agent)
        order=re.escape(key)+r'\b'
        if re.match(r'SK-\d+\s+candidate stills ready\b',line,flags):
            return ('UPDATE',agent) if re.match(order,line,flags) else ('',None)
        named=re.match(who+sep+tag,line,flags)
        if named:lead=named
        if re.match(who+sep+order+sep+r'acknowledged\b',line,flags):return 'ACK',agent
        if not lead:return '',None
        rest=line[lead.end():].lstrip(' ·:—–*|,-')
        if re.match(r'SK-\d+\b',rest,flags):
            if not re.match(order,rest,flags):return '',None
            rest=rest[len(key):].lstrip(' ·:—–*|,-')
            if any(a!=agent and re.match(a+r'\b',rest,flags) for a in AGENTS):return '',None
            return lead[1].upper(),agent
        if named:return lead[1].upper(),agent
        if re.match(who+sep+r'SK-\d+\b',rest,flags) and not re.match(who+sep+order,rest,flags):return '',None
    if not lead:return '',None
    name=re.sub(r'^[^A-Za-z]+','',line[lead.end():])
    owner=next((a for a in AGENTS if re.match(a+r'\b',name,flags)),None)
    return lead[1].upper(),owner

AGENTS=[j['agent'] for j in JOBS]+['Aster']
CATALOG={a['id']:('Asset',a['name'],a['site']) for a in world.p['assets']}
for b in world.p['buildings']:
    CATALOG[b['id']]=('Building',b['name'],b['site'])
    for rid,label in world.room_ids.items():
        if rid.startswith(b['id']+'-R'):
            CATALOG[rid]=('Room',b['name']+' / '+label,b['site'])

def header(n,r):
    if 1<=n<=6:
        j=JOBS[n-1]
        return 1,j['agent'],j['key']
    if n<=9 or 'pull_request' in r:return None
    title=r.get('title','')
    key=re.search(r'\bSK-([0-9]{2,6})\b',title,re.I)
    batch=re.search(r'\bbatch[- #]+(\d{1,5})\b',' '.join([*r.get('labels',[]),title,r.get('body','')[:600]]),re.I)
    agents=[a for a in AGENTS if re.search(r'\b'+a+r'\b',title,re.I)]
    if key and batch and len(agents)==1 and int(batch[1])>0:
        return int(batch[1]),agents[0],key[0].upper()

def task_id(t):
    m=re.match(r'[`* ]*([A-Z0-9]+-\d+(?:-RM-\d+)?)\b',t['text'],re.I)
    return m[1].upper() if m else None

def summarize(rows,reviews,time):
    orders=[]
    signals={agent:[] for agent in AGENTS}
    approved=set(reviews['assets']+reviews['houses']+reviews.get('rooms',[]))
    for n,r in sorted(rows.items()):
        info=header(n,r)
        if not info:continue
        batch,agent,key=info
        if n in {541,542,543,544,545,546,557}:continue
        flags={}
        unknown=0
        for task in r['tasks']:
            item=task_id(task)
            if item in CATALOG:flags[item]=flags.get(item,True) and task['done']
            elif item:unknown+=1
        for bullet in re.findall(r'(?m)^[-*] (?!\[)(.+)$',r.get('body','')):
            item=task_id(dict(text=bullet))
            if item in CATALOG:flags.setdefault(item,False)
        ids=JOBS[n-1]['ids'] if n<=6 else list(flags)
        if not ids and re.search(r'\bCHR-\d+',r.get('title','')+' '+r.get('body',''),re.I):continue
        done=[flags.get(item,False) for item in ids]
        ack=False
        signal=0
        last=0
        reports={'UPDATE':0,'HANDOFF':0,'BLOCKED':0}
        latest=''
        received=False
        for event in sorted(r['events'],key=lambda e:e['id']):
            kind,owner=report(event['text'],key,agent)
            if kind in ('ORDER','HOLD'):
                ack=False
                latest=kind
                continue
            if owner!=agent:continue
            if kind=='ACK' or kind in reports:
                signal=minute(event['time'])
                signals[agent].append(signal)
            if kind=='ACK':ack=True
            elif kind in reports:
                reports[kind]+=1
                last=minute(event['time'])
            if 'tracking received' in event['text'].lower():received=True
            latest=kind
        labels=r['labels']
        state=('Closed' if r['closed'] else 'On hold' if latest=='HOLD' else
               'Blocked' if 'blocked' in labels or latest=='BLOCKED' else
               'Reviewed' if 'accepted' in labels else 'Awaiting ACK' if latest=='ORDER' else
               'In review' if 'review' in labels or latest=='HANDOFF' else
               'Building' if 'building' in labels or latest=='UPDATE' else
               'Acknowledged' if ack else 'Queued' if batch>1 else 'Awaiting ACK')
        if n in RESET or (agent=='Pippa' and n>=317):
            state='Rejected'
            done=[False]*len(ids)
        orders.append(dict(issue=n,agent=agent,key=key,batch=batch,ids=ids,unknown=unknown,
                           updated=minute(r.get('updated',time)),ack=ack,currentSignal=signal,currentReport=last,state=state,parts=done,checks=0 if state=='Rejected' else sum(bool(t['done']) for t in r['tasks']),
                          tasks=len(r['tasks']),reports=reports,last=last,received=received,
                          approved=0 if state=="Rejected" else sum(k in approved for k in ids)))
    orders.sort(key=lambda x:(x['batch'],x['issue']))
    # A later batch supersedes the earlier production state for repeated work.
    current={}
    for order in orders:
        for k,done in zip(order['ids'],order['parts']):
            if k in REJECTED and order['issue']<=REJECTED[k]:continue
            current[k]=(order,done)
    for k,n in REJECTED.items():
        if k not in CATALOG:continue
        current.setdefault(k,(dict(issue=n,agent=next((o['agent'] for o in orders if o['issue']==n),'Withdrawn' if n in RESET else 'Pippa'),state='Rejected',batch=next((o['batch'] for o in orders if o['issue']==n),None)),False))
    approved.difference_update({k for k,(o,_) in current.items() if o['state']=='Rejected'})
    items=[]
    for k,(kind,name,site) in CATALOG.items():
        o,done=current.get(k,({},False))
        state='Unassigned' if not o else 'Built' if done else o['state']
        if not done and state in ('Closed','Reviewed'):state='Incomplete'
        items.append(dict(id=k,kind=kind,name=name,site=site,issue=o.get('issue'),batch=o.get('batch'),
                          agent=o.get('agent'),built=done,approved=k in approved,state=state))
    lanes=[]
    for agent in AGENTS:
        group=[o for o in orders if o['agent']==agent]
        if not group:continue
        active=[o for o in group if o['state'] not in ('Closed','Reviewed','Rejected')]
        focus=(active or group)[-1]
        own=[dict(id=k,built=done,approved=k in approved) for k,(o,done) in current.items() if o['agent']==agent]
        events=signals[agent]
        lanes.append(dict(focus,signals=sorted(events),firstSignal=min(events,default=0),lastSignal=max(events,default=0),parts=[it['built'] for it in own],ids=[it['id'] for it in own],
                          approved=sum(it['approved'] for it in own),
                          reports={k:sum(o['reports'][k] for o in group) for k in focus['reports']},
                          last=max(o['last'] for o in group),
                          **{k:sum(o[k] for o in group) for k in ('checks','tasks')}))
    hours=sum(x['lastSignal']-x['firstSignal'] for x in lanes)/3600
    retired=[]
    if any(l['agent']=='Aster' for l in lanes):
        retired=[lanes[2]]
        lanes[2]=lanes.pop()
    sim=dict(input=120000,output=30000,read=500,write=2500)
    sim.update(hours=hours,tokens=round(hours*(sim['input']+sim['output'])),
               thb=hours*(sim['input']*sim['read']+sim['output']*sim['write'])/1e6)
    desk=rows.get(9,{})
    checkpoint=max((minute(e['time']) for e in desk.get('events',[])
                    if e['text'].strip().split('\n',1)[0].strip()=='CHECKPOINT · Alise'),default=0)
    return dict(held='production-hold' in desk.get('labels',[]),checkpoint=checkpoint,simulation=sim,plan=generate(items,approved|set(reviews.get("gates",[]))),asOf=minute(time),retired=retired,lanes=lanes,orders=orders,items=items,assets=len(approved.intersection(reviews.get('assets',[]))),
                buildings=len(approved.intersection(reviews.get('houses',[]))),rooms=len(approved.intersection(reviews.get('rooms',[]))))

if __name__=='__main__':
    from hub import snapshot
    print(json.dumps(snapshot()['progress'],separators=(',',':')))
