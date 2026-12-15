"""Review SVG showing the full removal sweep and path reserve."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
plans=json.loads((D/'plan.json').read_text());qa=json.loads((D/'review/room.json').read_text())
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1340" height="812" viewBox="0 0 1340 812"><rect width="1340" height="812" fill="#0e3039"/><g font-family="sans-serif" fill="#ffe7bf">']
s.append('<text x="40" y="49" font-size="27">Seed dispatch   /   Both consumer routes</text>')
s.append('<text x="40" y="81" font-size="17">Cabinet in blue  •  Full withdrawal in red  •  Walking width in mint  •  Held reservations in tan  •  Unassigned screen on loan to L-10</text>')
for k,px in [('L-10',40),('K-06',716)]:
 a=plans[k];t=qa['config'][k];rec=next(row for row in qa['stats'] if row['plan']==k);unit=25
 def pt(x,y):return f'{px+unit*x:.2f},{689-unit*y:.2f}'
 def rect(bb,fill):
  x,y,u,v=bb
  s.append(f'<rect x="{px+x*unit}" y="{689-v*unit}" width="{unit*(u-x)}" height="{unit*(v-y)}" fill="{fill}"/>')
 name=a['name']
 s.append(f'<text x="{px}" y="136" font-size="21">{k}   /   {name}</text>')
 rect([0,0,a['width'],a['depth']],'#f4e6c9')
 for reserve in t['reserve']:rect(reserve,'#dcb688')
 for b in t['leaves']:rect(b,'#70513b')
 for x,y,u,v in a['segments']:
  s.append(f'<path d="M {pt(x,y)} L {pt(u,v)}" stroke="#556768" stroke-linecap="square" stroke-width="5"/>')
 for bb in rec['emptySweep']:rect(bb,'#bb5630')
 for bb in rec['park']:rect(bb,'#214b8d')
 for color,w in [('#75baad',15),('#0f4c53',2)]:
  points=' '.join(pt(x,y) for x,y in t['route'])
  s.append(f'<polyline points="{points}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
 s.append(f'<text x="{px}" y="768" font-size="17">{rec["pathLengthM"]:.1f} m walk   /   {rec["pathSamples"]} samples per LOD   /   {rec["pathMargin"]:.3f} m spare</text>')
s.append('</g></svg>')
(D/'review/Routes.svg').write_text(''.join(s))
