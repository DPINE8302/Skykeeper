"""Allowlisted production statistics. Never serialize private issue text or user fields."""
from datetime import datetime
import json, re
from pathlib import Path

JOBS=json.loads((Path(__file__).resolve().parents[1]/'docs/briefs/index.json').read_text())
def minute(value):
    return int(datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()//60)*60

def report(text):
    line=text.strip().split('\n',1)[0].lstrip('*# >')
    tag=re.match(r'(ACK|BLOCKED|HANDOFF|UPDATE|HOLD|ORDER)\b',line,re.I)
    if not tag:return '',None
    name=re.sub(r'^[^A-Za-z]+','',line[tag.end():])
    owner=next((j['agent'] for j in JOBS if re.match(j['agent']+r'\b',name,re.I)),None)
    return tag[1].upper(),owner

def summarize(rows,reviews,time):
    lanes=[]
    for n,job in enumerate(JOBS,1):
        r=rows[n]
        checked={task['text'].split()[0] for task in r['tasks'] if task['done'] and task['text'].strip()}
        done=[part in checked for part in job['ids']]
        ack=False
        last=0
        reports={'UPDATE':0,'HANDOFF':0,'BLOCKED':0}
        latest=''
        received=False
        for event in sorted(r['events'],key=lambda e:e['id']):
            kind,owner=report(event['text'])
            if kind in ('ORDER','HOLD'):
                ack=False
                latest=kind
                continue
            if owner!=job['agent']:continue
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
               'Acknowledged' if ack else 'Awaiting ACK')
        lanes.append(dict(ack=ack,state=state,parts=done,checks=sum(bool(t['done']) for t in r['tasks']),
                          tasks=len(r['tasks']),reports=reports,last=last,received=received,
                          approved=sum(k in reviews['assets'] for k in job['ids'])))
    return dict(asOf=minute(time),lanes=lanes,assets=len(reviews['assets']),buildings=len(reviews['houses']))

if __name__=='__main__':
    from hub import snapshot
    print(json.dumps(snapshot()['progress'],separators=(',',':')))
