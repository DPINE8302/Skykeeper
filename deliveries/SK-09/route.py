"""Native SVG plan derived only from the measured route and authorised proxy segments."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
q=json.loads((D/'review/circulation.json').read_text());r=json.loads((D/'L-02.json').read_text())
def pt(x,z):return 50+x*40,680-z*40
def p(x,z):return f'{pt(x,z)[0]},{pt(x,z)[1]}'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="790" viewBox="0 0 900 790">','<rect width="900" height="790" fill="#142e37"/>','<g font-family="DejaVu Sans,sans-serif" fill="#ffe3af"><text x="46" y="48" font-size="24">L-02   /   Workbench and return path</text></g>']
for rr in r['area']:
 x,z,w,d=rr['rect'];u,v=pt(x,z+d)
 s.append(f'<rect x="{u}" y="{v}" width="{w*40}" height="{d*40}" fill="#e7dec6"/>')
 s.append(f'<text x="{u+21}" y="{v+38}" font-family="DejaVu Sans,sans-serif" font-size="18" fill="#354442">{rr["label"]}</text>')
for x,y,a,b in r['segments']:
 s.append(f'<polyline points="{p(x,y)} {p(a,b)}" fill="none" stroke-linecap="square" stroke="#496168" stroke-width="{r["wallThickness"]*40}"/>')
u,v=pt(*q['bench_center'])
s.append(f'<rect x="{u-30}" y="{v-14}" width="60" height="40" fill="#cd9c56"/><rect x="{u-30}" y="{v-14}" width="60" height="28" rx="3" fill="#8a502e"/><circle cx="{u+19.5}" cy="{v-5.2}" r="5" fill="#ffd257"/>')
for col,wd in [('#8bb9b0',q['radius_m']*80),('#225865',2.6)]:
 s.append(f'<polyline points="{" ".join(p(x,z) for x,z in q["route"])}" stroke="{col}" stroke-width="{wd}" stroke-linejoin="round" stroke-linecap="round" fill="none"/>')
for x,z in q['route']:
 u,v=pt(x,z);s.append(f'<circle cx="{u}" cy="{v}" r="4" fill="#225865"/>')
s.append(f'<text font-family="DejaVu Sans,sans-serif" x="46" y="764" font-size="17" fill="#ffe3af">Proxy only   /   {q["poses"]} samples   /   R {q["radius_m"]:.2f} m   /   {q["min_margin_m"]:.3f} m extra clearance   /   drawer reserved</text></svg>')
(D/'review/Route.svg').write_text('\n'.join(s))

