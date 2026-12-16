import csv, io, unittest
from assembly_plan import register, inputs, private, houses, world, MIN_FREE

class Assembly(unittest.TestCase):
    def test_coverage_and_reuse(self):
        rows=list(csv.DictReader(io.StringIO(register())))
        self.assertEqual(register(),(world.root/'docs/assembly.csv').read_text())
        self.assertCountEqual([r['Building'] for r in rows],houses.keys())
        self.assertCountEqual([x.split()[0] for r in rows for x in r['Rooms'].split(' | ')],world.room_ids.keys())
        for g in {r['Group'] for r in rows}:
            group=[r for r in rows if r['Group']==g]
            self.assertLessEqual(len(group),10)
            required=set().union(*(inputs(r['Building']) for r in group))
            for field in ['First use','Last use']:
                self.assertCountEqual([k for r in group for k in r[field].split()],required)
    def test_private(self):
        keys=['L-04','L-05']
        ids=inputs(keys[0]) | inputs(keys[1])
        plan=dict(ready=keys,free_bytes=MIN_FREE+300,reserve_bytes=100,additional={k:[] for k in keys},
                  assets={a:dict(revision='v002',verified=True,files={'x':dict(sha256='a'*64,bytes=200)}) for a in ids})
        rows=private(plan)
        self.assertEqual([r['stage_bytes'] for r in rows],[200,0])
        self.assertFalse(rows[0]['last_use'])
        plan['reserve_bytes']+=1
        with self.assertRaises(ValueError):private(plan)
        plan['reserve_bytes']=100
        plan['additional']['L-05']=['UNPINNED']
        with self.assertRaises(ValueError):private(plan)
