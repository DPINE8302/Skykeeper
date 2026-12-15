import json, unittest
from progress import summarize
class Counts(unittest.TestCase):
    def test_summary(self):
        stamp='2026-12-15T16:45:00Z'
        texts=['ACK · Finn · private','UPDATE · Kai · private','**CORE · reminder**','UPDATE · Finn · tracking received','HANDOFF · Finn · private','BLOCKED · Finn · private']
        rows={n:dict(labels=['building'],closed=False,tasks=[],events=[]) for n in range(1,7)}
        rows[1]['events']=[dict(id=i,text=t,time=stamp) for i,t in enumerate(texts)]
        rows[1]['tasks']=[dict(text='Claim private',done=True),dict(text='SHP-03 · private',done=True),dict(text='SHP-01 · private',done=False)]
        clean=summarize(rows,dict(assets=['SHP-03'],houses=[]),stamp)
        lane=clean['lanes'][0]
        self.assertEqual(lane['reports'],{'HANDOFF':1,'BLOCKED':1,'UPDATE':1})
        self.assertEqual(lane['checks'],2)
        self.assertEqual(lane['parts'],[False,True,False])
        self.assertEqual(lane['approved'],1)
        self.assertTrue(lane['ack'] and lane['received'])
        self.assertEqual(lane['state'],'Blocked')
        self.assertNotIn('private',json.dumps(clean))
        self.assertFalse(clean['lanes'][1]['ack'])
if __name__=='__main__':unittest.main()
