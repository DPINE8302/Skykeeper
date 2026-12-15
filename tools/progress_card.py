"""Render a README card from the same allowlisted data as the atlas."""
import json,sys
from datetime import datetime,timezone,timedelta
from pathlib import Path

def card(snapshot,jobs):
    rows=snapshot['lanes']
    assert len(rows)==len(jobs)==6
    stamp=datetime.fromtimestamp(snapshot['asOf'], timezone(timedelta(hours=7)))
    parts=sum(sum(r['parts']) for r in rows)
    tasks=sum(r['checks'] for r in rows)
    total=sum(r['tasks'] for r in rows)
    reports=sum(sum(r['reports'].values()) for r in rows)
    approved=sum(r['approved'] for r in rows)
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="426" viewBox="0 0 920 426">',
         '<rect width="920" height="426" rx="20" fill="#141922"/>',
         '<g font-family="system-ui, sans-serif" font-size="17" fill="#f0f5ff">']
    def label(x,y,text,color='#eff4ff',size=17):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{text}</text>')
    blue='#8ac5ff'
    grey='#b2bfd1'
    label(30,42,'ALISE   /   BATCH 01',blue)
    label(596,42,stamp.strftime('%d %b %Y   %H:%M   Bangkok'),grey,16)
    label(30,88,f'{parts}/18 built  ·  {parts/18:.1%}',blue,25)
    label(310,88,f'{tasks}/{total} tasks')
    label(490,88,f'{reports} reports')
    label(665,88,f'{approved}/18 Unity approved')
    for x,t in [(30,'Agent'),(152,'Parts built'),(480,'Tasks'),(590,'Reports'),(710,'Status')]:
        label(x,142,t,grey,15)
    for i,(r,j) in enumerate(zip(rows,jobs)):
        y=183+42*i
        done=sum(r['parts'])
        label(30,y,j['agent'])
        label(152,y,f'{done}/3   {done/3:.0%}')
        for k in range(3):
            color=blue if k<done else '#364355'
            out.append(f'<rect x="{266+k*57}" y="{y-12}" width="50" height="9" rx="4" fill="{color}"/>')
        label(480,y,str(r['checks'])+'/'+str(r['tasks']))
        label(590,y,sum(r['reports'].values()))
        label(710,y,r['state'],blue)
    return ''.join(out+['</g></svg>'])

if __name__=='__main__':
    print(card(json.loads(Path(sys.argv[1]).read_text()),json.loads(Path('docs/briefs/index.json').read_text())))
