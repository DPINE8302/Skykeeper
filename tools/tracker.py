"""Build the public current inventory and the private GitHub tracking issue."""
import csv, json, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

def ratio(done,total):
    return f'{done}/{total} ({done/total:.1%})' if total else '—'

def usage_value(value, dollars=False):
    if value is None:
        return '—'
    return f'${value}' if dollars else f'{value:,}'

def tracker(d):
    stamp=datetime.fromtimestamp(d['asOf'],timezone(timedelta(hours=7)))
    output=[f"**{stamp:%d %b %Y · %H:%M} Bangkok** · [Dashboard](https://dpine8302.github.io/Skykeeper/#alise) · [All 904 records CSV](https://dpine8302.github.io/Skykeeper/progress.csv) · [How to add orders](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/HUB.md)",
            '', 'Scope | Assigned | Reported built | CORE approved','---|---|---|---']
    for kind in ['Asset','Building','Room']:
        items=[it for it in d['items'] if it['kind']==kind]
        output.append(kind+'s | '+' | '.join(ratio(sum(bool(it[k]) for it in items),len(items)) for k in ('agent','built','approved')))
    output.extend(['','Agent | Focus | State | Current IDs built | Tasks | All reports | Current order report','---|---|---|---|---|---|---'])
    if studio := d.get('studio'):
        usage=studio['usage']
        rows=['', '### [Studio runtime & cost](https://dpine8302.github.io/Skykeeper/#usage)',
              f"{usage['ordersReported']} sheet orders · {usage['handedOff']} handed off · {usage['renders']} renders delivered.",
              'Dash means unreported. Time is in seconds. Check each linked order for API outcomes.',
              '', 'Sheet | Elapsed (s) | Agent (s) | Calls / responses / errors | Tokens in / out | Estimated USD | Reported USD',
              '---|---:|---:|---|---|---:|---:']
        for key, order in sorted(studio['orders'].items()):
            if 'telemetry' not in order:
                continue
            t=order['telemetry']
            columns=[usage_value(t['elapsedSeconds']),usage_value(t['agentSeconds']),
                     ' / '.join(usage_value(t[k]) for k in ('apiCalls','apiResponses','apiErrors')),
                     ' / '.join(usage_value(t[k]) for k in ('inputTokens','outputTokens')),
                     usage_value(t['estimatedUSD'],True),usage_value(t['costUSD'],True)]
            rows.append(f"[{key}](https://github.com/DPINE8302/Skykeeper/issues/{order['issue']}) | "+' | '.join(columns))
        output[1:1]=rows
    cp=d.get("checkpoint")
    when=datetime.fromtimestamp(cp,stamp.tzinfo).strftime('%d %b %H:%M') if cp else 'No checkpoint'
    state='Production on hold' if d.get('held') else 'No hold label'
    output[1:1]=['',f"**{state}** · [Desk #9](https://github.com/DPINE8302/Skykeeper/issues/9) · {when} · {sum(bool(r.get('currentReport')) for r in d['lanes'])}/6 current orders with reports",'']
    for r in d['lanes']:
        latest=datetime.fromtimestamp(r.get('currentReport'),stamp.tzinfo).strftime('%d %b %H:%M') if r.get('currentReport') else '—'
        output.append(f"{r['agent']} | #{r['issue']} | {r['state']} | {ratio(sum(r['parts']),len(r['parts']))} | {ratio(r['checks'],r['tasks'])} | {sum(r['reports'].values())} | {latest}")
    output.extend(['','Batch | Work threads | Unique IDs built | Tasks | Reports | Blocked or held','---|---|---|---|---|---'])
    for batch in sorted({r['batch'] for r in d['orders']},reverse=True):
        rows=[r for r in d['orders'] if r['batch']==batch]
        ids={k:v for r in rows for k,v in zip(r['ids'],r['parts'])}
        links=' '.join('#'+str(r['issue']) for r in rows)
        output.append(f"{batch:02} | {links} | {ratio(sum(ids.values()),len(ids))} | {ratio(sum(r['checks'] for r in rows),sum(r['tasks'] for r in rows))} | {sum(sum(r['reports'].values()) for r in rows)} | {sum(r['state'] in ('Blocked','On hold') for r in rows)}")
    pics=[i for i in d['items'] if i.get('render')]
    gaps=[i['id'] for i in d['items'] if i['built'] and not i.get('render')]
    output+=['','### [Render gallery](https://dpine8302.github.io/Skykeeper/#renders) · Mira #91',
             f"{len(pics)} images · {sum(i['visualQA']=='PASS' for i in pics)} visual passes · {sum(i['visualQA']=='FIX' for i in pics)} fixes · {len(gaps)} built without images",
             'Backfill · '+(', '.join(gaps) or 'None')]
    if 'finalQA' in d:
        f=d['finalQA']
        output+=['', '### Final review · Mira #91',f"{f['pending']} awaiting visual or native approval · {f['open']} open findings · {f['passes']}/2 clean candidate runs", '[Fix and retest protocol](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/FINAL-QA.md)']
    queue=d['plan']
    output+=['','### Next work · proposed only','[Live queue](https://dpine8302.github.io/Skykeeper/#alise-next) · [Download briefs](https://dpine8302.github.io/Skykeeper/next-work.zip)','','Lead | Next unassigned study | IDs','---|---|---']
    for lane in d['lanes']:
        if lane['agent']=='Pippa':
            output.append('Replacement maker | Clean rebuild under new orders | See #9')
            continue
        x=next((x for x in queue if x['owner']==lane['agent'] and x['stage']=='Parts'),None)
        if not x:x=next(x for x in queue if x['key']=='QA-'+lane['agent'].upper())
        output.append(f"{x['owner']} | {x['title']} | {', '.join(x['ids']) or x['key']}")
    output+=['','Checked ID rows count as reported builds. Only independent ledger records count as approved. The newest batch and then highest issue number wins for a repeated ID. Each batch keeps its own history. Agent focus shows the most recent open order.','',
             'This issue body is regenerated automatically. Put updates on the work threads. Use #9 for direction and #8 for review.']
    return '\n'.join(output)

if __name__=='__main__':
    d=json.loads(Path(sys.argv[1]).read_text())
    with open(sys.argv[2],'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(d['items'][0]))
        w.writeheader()
        w.writerows(d['items'])
    print(tracker(d))
