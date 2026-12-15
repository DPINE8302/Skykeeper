"""Render a README card from the same allowlisted data as the atlas."""
import json,sys
from datetime import datetime,timezone,timedelta
from pathlib import Path

def card(snapshot,jobs):
    rows=snapshot['lanes']
    assert len(rows)==len(jobs)==6
    stamp=datetime.fromtimestamp(snapshot['asOf'], timezone(timedelta(hours=7)))
    parts=sum(sum(r['parts']) for r in rows)
    size=sum(len(r['parts']) for r in rows) or 1
    tasks=sum(r['checks'] for r in rows)
    total=sum(r['tasks'] for r in rows)
    reports=sum(sum(r['reports'].values()) for r in rows)
    approved=sum(r['approved'] for r in rows)
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="515" viewBox="0 0 920 515">',
         '<rect width="920" height="515" rx="20" fill="#141922"/>',
         '<g font-family="system-ui, sans-serif" font-size="17" fill="#f0f5ff">']
    def label(x,y,text,color='#eff4ff',size=17):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{text}</text>')
    blue='#8ac5ff'
    grey='#b2bfd1'
    label(30,42,'ALISE   /   ALL BATCHES',blue)
    label(596,42,stamp.strftime('%d %b %Y   %H:%M   Bangkok'),grey,16)
    label(30,88,f'{parts}/{size} built  ·  {parts/size:.1%}',blue,25)
    label(310,88,f'{tasks}/{total} tasks')
    label(490,88,f'{reports} reports')
    label(665,88,f'{approved}/{size} approved')
    for x,t in [(30,'Agent'),(152,'IDs built'),(480,'Tasks'),(590,'Reports'),(710,'Status')]:
        label(x,142,t,grey,15)
    for i,(r,j) in enumerate(zip(rows,jobs)):
        y=183+42*i
        done=sum(r['parts'])
        label(30,y,j['agent'])
        total=len(r['parts'])
        label(152,y,f'{done}/{total}   {done/total:.0%}' if total else '—')
        out.append(f'<rect x="286" y="{y-12}" width="146" height="9" rx="4" fill="#364355"/>')
        if total:
            out.append(f'<rect x="286" y="{y-12}" width="{146*done/total}" height="9" rx="4" fill="{blue}"/>')
        label(480,y,str(r['checks'])+'/'+str(r['tasks']))
        label(590,y,sum(r['reports'].values()))
        label(710,y,r['state'],blue)
    for i,kind in enumerate(['Asset','Building','Room']):
        group=[item for item in snapshot['items'] if item['kind']==kind]
        x=30+295*i
        built=sum(item['built'] for item in group)
        label(x,447,kind+'s',grey)
        label(x,480,f"{built}/{len(group)}  ·  {built/len(group):.1%}  ·  {sum(item['approved'] for item in group)} approved",blue,16)
    return ''.join(out+['</g></svg>'])

if __name__=='__main__':
    print(card(json.loads(Path(sys.argv[1]).read_text()),json.loads(Path('docs/briefs/index.json').read_text())))
