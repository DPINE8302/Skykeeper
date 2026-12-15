"""Native SVG of measured plans and the checked walk. Static records only."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
plans=json.loads((D/'plans.json').read_text());qa=json.loads((D/'review/room.json').read_text())
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="720" viewBox="0 0 1240 720"><rect width="1240" height="720" fill="#0e3039"/><g font-family="sans-serif" fill="#ffe7bf">']
s.append('<text x="40" y="49" font-size="26">Hearth approaches   /   isolated proxies</text>')
s.append('<text x="40" y="79" font-size="16">Blue: stove   •   Terra: withdrawal   •   Mint: checked walking width   •   Sand: swing and work reserves</text>')
for k,px in [('L-03',40),('L-04',720)]:
 a=plans[k];t=qa[k];rec=t['stats'][0];unit=25
 def pt(x,y):return f'{px+unit*x:.2f},{605-unit*y:.2f}'
 def rect(bb,fill):
  x,y,u,v=bb
  s.append(f'<rect x="{px+x*unit}" y="{605-v*unit}" width="{unit*(u-x)}" height="{unit*(v-y)}" fill="{fill}"/>')
 name='Cider press • work-order trial' if k=='L-03' else 'Picker kitchen • Atlas consumer'
 s.append(f'<text x="{px}" y="130" font-size="19">{k}   /   {name}</text>')
 rect([0,0,a['width'],a['depth']],'#f4e6c9')
 for reserve in t['otherReserve']+t['swingReserve']:rect(reserve,'#dcb688')
 for b in t['openLeaves']:rect(b,'#70513b')
 for x,y,u,v in a['segments']:
  s.append(f'<path d="M {pt(x,y)} L {pt(u,v)}" stroke="#556768" stroke-linecap="square" stroke-width="5"/>')
 rect(rec['stove'],'#214b8d');rect(rec['sweptPot'],'#bb5630')
 for color,w in [('#75baad',15),('#0f4c53',2)]:
  points=' '.join(pt(x,y) for x,y in t['route'])
  s.append(f'<polyline points="{points}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
 s.append(f'<text x="{px}" y="679" font-size="16">{rec["pathSamples"]} samples per LOD  /  R 0.30 m  /  {rec["pathMargin"]:.3f} m spare</text>')
s.append('</g></svg>')
(D/'review/Routes.svg').write_text('\n'.join(s))
