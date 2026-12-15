"""Native SVG of measured plans and the checked walk. Static records only."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
plans={'L-16':json.loads((D/'plan.json').read_text())};qa={'L-16':json.loads((D/'review/room.json').read_text())}
s=['<svg xmlns="http://www.w3.org/2000/svg" width="680" height="860" viewBox="0 0 680 860"><rect width="640" height="860" fill="#0e3039"/><g font-family="sans-serif" fill="#ffe7bf">']
s.append('<text x="40" y="49" font-size="26">L-16   /   Hull wash house threshold</text>')
s.append('<text x="40" y="79" font-size="16">Dry in blue   •   Wet in teal   •   Active reach in red   •   Walking width in mint</text>')
for k,px in [('L-16',40)]:
 a=plans[k];t=qa[k];rec=t['stats'][0];unit=25
 def pt(x,y):return f'{px+unit*x:.2f},{760-unit*y:.2f}'
 def rect(bb,fill):
  x,y,u,v=bb
  s.append(f'<rect x="{px+x*unit}" y="{760-v*unit}" width="{unit*(u-x)}" height="{unit*(v-y)}" fill="{fill}"/>')
 name='Rinse trough to Records and Service   /   proxy'
 s.append(f'<text x="{px}" y="130" font-size="19">{k}   /   {name}</text>')
 rect([0,0,a['width'],a['depth']],'#f4e6c9')
 for reserve in t['otherReserve']+t['swingReserve']:rect(reserve,'#dcb688')
 for b in t['openLeaves']:rect(b,'#70513b')
 for x,y,u,v in a['segments']:
  s.append(f'<path d="M {pt(x,y)} L {pt(u,v)}" stroke="#556768" stroke-linecap="square" stroke-width="5"/>')
 rect(t['wet'],'#58969d')
 for x in rec['swept']:rect(x,'#bb5630')
 for x in rec['park']:rect(x,'#214b8d')
 for color,w in [('#75baad',15),('#0f4c53',2)]:
  points=' '.join(pt(x,y) for x,y in t['route'])
  s.append(f'<polyline points="{points}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
 s.append(f'<text x="{px}" y="835" font-size="16">{rec["pathSamples"]} samples per LOD  /  R 0.30 m  /  {rec["pathMargin"]:.3f} m spare</text>')
s.append('</g></svg>')
(D/'review/Routes.svg').write_text('\n'.join(s))

