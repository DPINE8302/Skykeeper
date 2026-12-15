"""Regenerate public work packets from the 1.2 catalogue. Run from repo root."""
import json
from pathlib import Path
src=Path('coordination/batch-01')
out=Path('docs/briefs')
data=json.loads(Path('docs/data/blueprint.json').read_text())['production']
assets={a['id']:a for a in data['assets']}
mats={a['id']:a for a in data['materials']}
site='https://dpine8302.github.io/Skykeeper/'
jobs=[]
seen=set()
for i,(name,ids,pic,task) in enumerate(json.loads((src/'orders.json').read_text()),1):
    key=f'SK-{i:02}'
    parts=[assets[x] for x in ids.split()]
    refs=[pic]
    body=[]
    for a in parts:
        assert a['id'] not in seen
        seen.add(a['id'])
        refs.extend([a['familyPlate'],f"Sheet-{a['sheet']+1:02}.png"])
        m=mats[a['material']]
        body.append(f"""### {a['id']} · {a['name']}
- X × Y × Z in metres — {' × '.join(map(str,a['dims']))} ({a['basis']})
- {a['pivot']}. {a['collision']}
- {a['triangles']} triangles · {a['texture']}
- {m['id']} {m['name']} {m['color']} · metallic {m['metal']} · smoothness {m['smooth']} · tile {m['tile']} m. {m['recipe']}
- {site}#item-{a['id']}""")
    refs=list(dict.fromkeys(refs))
    for pic in refs:
        assert (Path('docs/art')/pic).is_file()
        assert (Path('docs/preview')/(pic+'.jpg')).is_file()
    thread=f'https://github.com/DPINE8302/Skykeeper/issues/{i}'
    text=f"""# Skykeeper Refresh 1.2 · {key} · {name}
You own {ids} in this priority order. {task}

Branch work/{key} · directory deliveries/{key}/ · issue {thread}
Brief {site}#{key}

""" + (src/'instructions.md').read_text()+'\n## References in docs/art/\n'
    text+='\n'.join('- '+site+'art/'+r for r in refs)+'\n\n'+'\n\n'.join(body)+'\n'
    (out/(key+'.md')).write_text(text)
    jobs.append(dict(key=key,name=name,task=task,ids=ids.split(),refs=refs,thread=thread))
assert len(jobs)==6 and len(seen)==18
(out/'index.json').write_text(json.dumps(jobs,indent=2,ensure_ascii=False)+'\n')
