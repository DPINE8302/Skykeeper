"""Regenerate public work packets from the 1.2 catalogue. Run from repo root."""
import json
from pathlib import Path
src=Path('coordination/batch-01')
out=Path('docs/briefs')
data=json.loads(Path('docs/data/blueprint.json').read_text())['production']
assets={a['id']:a for a in data['assets']}
mats={a['id']:a for a in data['materials']}
site='https://dpine8302.github.io/Skykeeper/'
crew=json.loads((src/'crew.json').read_text())
assert len(crew)==len({c['agent'] for c in crew})==6
jobs=[]
seen=set()
for i,(name,ids,pic,task) in enumerate(json.loads((src/'orders.json').read_text()),1):
    key=f'SK-{i:02}'
    person=crew[i-1]
    assert len(person['steps'])==len(ids.split())==3
    steps=[f'{part} · {step}' for part,step in zip(ids.split(),person['steps'])]
    checklist='\n'.join('- [ ] '+s for s in steps)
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
You are {person['agent']}, the cloud team's {person['role'].lower()}. Use this call sign and your actual session ID in reports. Read coordination/TEAM.md and your private GitHub issue before claiming. Follow the latest authorized order in that issue. Check off work there only after posting evidence. Report blockers to the cloud lead and hand completed work to CORE for review. Do not start another order on your own.
You own {ids} in this priority order. {task}

Branch work/{key} · directory deliveries/{key}/ · issue {thread}
Brief {site}#{key}

## Your checklist for {person['target']}
{checklist}
- [ ] {person['peer']}

Use the named GitHub issue for interface notes. If a peer has not started, post your measurements and continue with a clearly marked proxy. Record unresolved dependencies for review.

""" + (src/'instructions.md').read_text()+'\n## References in docs/art/\n'
    text+='\n'.join('- '+site+'art/'+r for r in refs)+'\n\n'+'\n\n'.join(body)+'\n'
    (out/(key+'.md')).write_text(text)
    jobs.append(dict(key=key,name=name,task=task,ids=ids.split(),refs=refs,thread=thread,**person))
assert len(jobs)==6 and len(seen)==18
(out/'index.json').write_text(json.dumps(jobs,indent=2,ensure_ascii=False)+'\n')
