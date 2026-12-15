"""Native SVG plan derived only from the measured route and authorised proxy segments."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
q=json.loads((D/'review/room.json').read_text());r=json.loads((D/'L-03.json').read_text())
def pt(x,z):return 50+x*40,830-z*40
def p(x,z):return f'{pt(x,z)[0]},{pt(x,z)[1]}'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="930" viewBox="0 0 1060 930">','<rect width="1060" height="930" fill="#142e37"/>','<g font-family="DejaVu Sans,sans-serif" fill="#ffe3af"><text x="46" y="48" font-size="24">L-03   /   Serving study • pulled chair</text></g>']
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
rect(q['pressReserve'],'#b0a48b')
s.append('<text font-family="DejaVu Sans,sans-serif" x="444" y="399" font-size="15" fill="#4c534f">Press reserve</text>')
for idx,box in q['stats'][0]['footprintsFullSweep'].items():rect(box,{'FUR-01':'#8a4f3b','FUR-02':'#31457e','KIT-04':'#ebdeb9'}[idx])
for col,wd in [('#8bb9b0',q['stats'][0]['radius']*80),('#225865',2.6)]:
 s.append(f'<polyline points="{" ".join(p(x,z) for x,z in q["route"])}" stroke="{col}" stroke-width="{wd}" stroke-linejoin="round" stroke-linecap="round" fill="none"/>')
for x,z in q['route']:
 u,v=pt(x,z);s.append(f'<circle cx="{u}" cy="{v}" r="4" fill="#225865"/>')
s.append(f'<text font-family="DejaVu Sans,sans-serif" x="46" y="900" font-size="17" fill="#ffe3af">Proxy only   /   {q["stats"][0]["samples"]} samples / LOD   /   R {q["stats"][0]["radius"]:.2f} m   /   {q["stats"][0]["minExtraMargin"]:.3f} m extra clearance   /   chair travel reserved</text></svg>')
(D/'review/Route.svg').write_text('\n'.join(s))

