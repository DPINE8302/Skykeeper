"""Native SVG plan derived only from the measured route and authorised proxy segments."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
q=json.loads((D/'review/room.json').read_text());r=json.loads((D/'L-02.json').read_text())
def pt(x,z):return 50+x*40,680-z*40
def p(x,z):return f'{pt(x,z)[0]},{pt(x,z)[1]}'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="790" viewBox="0 0 900 790">','<rect width="900" height="790" fill="#142e37"/>','<g font-family="DejaVu Sans,sans-serif" fill="#ffe3af"><text x="46" y="48" font-size="24">L-02   /   Pantry, trunk and bed approach</text></g>']
for rr in r['area']:
 x,z,w,d=rr['rect'];u,v=pt(x,z+d)
 s.append(f'<rect x="{u}" y="{v}" width="{w*40}" height="{d*40}" fill="#e7dec6"/>')
 s.append(f'<text x="{u+21}" y="{v+38}" font-family="DejaVu Sans,sans-serif" font-size="18" fill="#354442">{rr["label"]}</text>')
for x,y,a,b in r['segments']:
 s.append(f'<polyline points="{p(x,y)} {p(a,b)}" fill="none" stroke-linecap="square" stroke="#496168" stroke-width="{r["wallThickness"]*40}"/>')
def rect(r,fill):
 a,c,b,d=r;u,v=pt(a,d)
 s.append(f'<rect x="{u}" y="{v}" width="{(b-a)*40}" height="{(d-c)*40}" fill="{fill}"/>')
for box in q['doorSweeps']:rect(box,'#e4be93')
for box in q['doorOpen']:rect(box,'#614d41')
rect(q['benchReserve'],'#b0a48b')
for idx,box in q['stats'][0]['footprintsIncludingOpenLid'].items():rect(box,{'FUR-04':'#31457e','FUR-06':'#8a4f3b','HOM-03':'#8a4f3b','KIT-05':'#1b7792'}[idx])
for col,wd in [('#8bb9b0',q['stats'][0]['radius']*80),('#225865',2.6)]:
 s.append(f'<polyline points="{" ".join(p(x,z) for x,z in q["route"])}" stroke="{col}" stroke-width="{wd}" stroke-linejoin="round" stroke-linecap="round" fill="none"/>')
for x,z in q['route']:
 u,v=pt(x,z);s.append(f'<circle cx="{u}" cy="{v}" r="4" fill="#225865"/>')
s.append(f'<text font-family="DejaVu Sans,sans-serif" x="46" y="764" font-size="17" fill="#ffe3af">Proxy only   /   {q["stats"][0]["samples"]} samples / LOD   /   R {q["stats"][0]["radius"]:.2f} m   /   {q["stats"][0]["minExtraMargin"]:.3f} m extra clearance   /   lid reserved</text></svg>')
(D/'review/Route.svg').write_text('\n'.join(s))

