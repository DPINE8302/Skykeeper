import unittest,io,zipfile
import world,queue_plan,progress

class Planning(unittest.TestCase):
    def setUp(self):
        self.items=[dict(id=k,kind=v[0],name=v[1],issue=None,approved=False) for k,v in progress.CATALOG.items()]
    def test_coverage(self):
        assigned={'SHP-04','L-01-RM-01','L-03'}
        for it in self.items:
            if it['id'] in assigned:it['issue']=48
        plan=queue_plan.generate(self.items,set())
        ids=[k for x in plan for k in x['ids']]
        self.assertCountEqual(ids,set(progress.CATALOG)-assigned)
        self.assertEqual(len(plan),len({x['key'] for x in plan}))
        self.assertTrue(all(set(x['needs'])<=world.nodes.keys() for x in plan))
        self.assertEqual(len(world.roads),sum(x['stage']=='Routes' for x in plan))
        self.assertEqual(39,sum(x['stage']=='Sites' for x in plan))
        blob=io.BytesIO()
        queue_plan.archive(dict(plan=plan,items=self.items),blob)
        with zipfile.ZipFile(blob) as z:
            self.assertEqual(len(z.namelist()),len(plan)+1)
            self.assertIsNone(z.testzip())
    def test_after_assets(self):
        for it in self.items:
            if it['kind']=='Asset':it['issue']=1
        plan=queue_plan.generate(self.items,set())
        self.assertFalse(any(p['stage']=='Parts' for p in plan))
        self.assertEqual(412,sum(len(p['ids']) for p in plan))
        self.assertEqual('SUPPORT',plan[-1]['key'])
        self.assertIn('RC',next(x for x in plan if x['key']=='RELEASE')['needs'])
        self.assertEqual(['SCALE'],next(x for x in plan if x['key']=='RF-01')['needs'])
if __name__=='__main__':unittest.main()
