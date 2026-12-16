import json, unittest
from progress import summarize
class Counts(unittest.TestCase):
    def test_parallel_estimate(self):
        start='2026-12-15T16:00:00Z'
        end='2026-12-15T17:00:00Z'
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        for n,name in enumerate(['Finn','Theo','Pippa','Kai','Fern','Sol'],1):
            rows[n]['events']=[dict(id=1,time=start,text='ACK · '+name+' · test'),
                               dict(id=2,time=end,text='UPDATE · '+name+' · test')]
        s=summarize(rows,dict(assets=[],houses=[]),end)['simulation']
        self.assertEqual((s['hours'],s['tokens'],s['thb']),(6,900000,810))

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
    def test_future_batches(self):
        stamp='2026-12-15T16:45:00Z'
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        rows[1]['tasks']=[dict(text='SHP-01',done=True)]
        rows[35]=dict(title='SK-07 · Theo · private',body='Dispatch. Batch 02 / SK-07 / Theo',labels=['building'],closed=False,
                      tasks=[dict(text=k+' private',done=True) for k in ['L-02','L-02-RM-01','SHP-01','XYZ-02']],events=[])
        rows[51]=dict(title='SK-08 · Sol',labels=['batch-03'],closed=False,tasks=[dict(text='SHP-01',done=False)],events=[])
        rows[65]=dict(title='private',labels=[])
        result=summarize(rows,dict(assets=[],houses=[],rooms=['L-02-RM-01']),stamp)
        index={r['id']:r for r in result['items']}
        self.assertEqual(len(index),904)
        self.assertEqual(len(result['orders']),8)
        self.assertEqual(result['orders'][6]['unknown'],1)
        self.assertEqual(index['SHP-01']['agent'],'Sol')
        self.assertFalse(index['SHP-01']['built'])
        self.assertTrue(index['L-02-RM-01']['approved'])
        self.assertFalse(index['L-02']['approved'])
        self.assertFalse(index['L-02-RM-02']['built'])
        self.assertNotIn('private',json.dumps(result))
if __name__=='__main__':unittest.main()

class DirectorHold(unittest.TestCase):
    def test_clean_replacement(self):
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        def add(n,agent,batch):
            rows[n]=dict(title=f'SK-{n} {agent} Batch {batch}',labels=[],closed=True,
                         tasks=[dict(text='AGR-11',done=True)],events=[])
        def item(key):
            data=summarize(rows,dict(assets=[],houses=[]),'2026-12-16T01:00:00Z')
            return next(i for i in data['items'] if i['id']==key)
        add(317,'Pippa',30)
        self.assertEqual(item('AGR-11')['state'],'Rejected')
        self.assertFalse(item('AGR-11')['built'])
        self.assertNotEqual(item('B-04')['state'],'Rejected')
        self.assertEqual(item('B-04-RM-01')['state'],'Rejected')
        add(601,'Theo',20)
        self.assertEqual(item('AGR-11')['state'],'Built')

    def test_aster(self):
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        rows[483]=dict(title='SK-286 · Batch 48 · Aster · Replacement art',labels=[],closed=False,
            tasks=[dict(text='AGR-11 Apple crate',done=False)],events=[])
        d=summarize(rows,dict(assets=[],houses=[]),'2026-12-16T01:00:00Z')
        self.assertEqual(len(d['lanes']),6)
        self.assertEqual(d['lanes'][2]['agent'],'Aster')
        self.assertEqual(d['retired'][0]['agent'],'Pippa')
        self.assertFalse(d['lanes'][2]['ack'])
        from progress import RESET
        self.assertEqual(next(i for i in d['items'] if i['id']=='AGR-11')['issue'],max(n for n,ids in RESET.items() if 'AGR-11' in ids))

    def test_reset_all_makers(self):
        from progress import RESET
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        for n,ids in RESET.items():
            if n==546:continue
            rows[n]=dict(title=f'SK-{n} Batch 54 Sol',labels=[],closed=True,
                         tasks=[dict(text=k,done=True) for k in ids],events=[])
        def items():
            return {i['id']:i for i in summarize(rows,dict(assets=[],houses=[]),'2026-12-16T01:00:00Z')['items']}
        current=items()
        for n,ids in RESET.items():
            if n==546:continue
            for k in ids:
                self.assertEqual((current[k]['issue'],current[k]['state'],current[k]['built']),(max(m for m,parts in RESET.items() if k in parts),'Rejected',False))
        rows[600]=dict(title='SK-600 Batch 55 Kai',labels=[],closed=False,tasks=[dict(text='ARC-02',done=False)],events=[])
        self.assertEqual(items()['ARC-02']['issue'],600)

class DeskEvidence(unittest.TestCase):
    def test_current_order_only(self):
        stamp='2026-12-16T03:00:00Z'
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        rows[1]['events']=[dict(id=1,time=stamp,text='UPDATE · Finn · old')]
        rows[9]=dict(labels=['production-hold'],events=[dict(id=2,time=stamp,text='CHECKPOINT · Alise\nprivate')])
        rows[561]=dict(title='SK-372 Batch 64 Finn',labels=[],closed=False,tasks=[],events=[dict(id=3,time=stamp,text='ACK SK-372 · Finn')])
        d=summarize(rows,dict(assets=[],houses=[]),stamp)
        self.assertTrue(d['held'] and d['checkpoint'])
        self.assertNotIn('private',json.dumps(d))
        self.assertTrue(d['lanes'][0]['ack'])
        self.assertFalse(d['lanes'][0]['currentReport'])

class EnvironmentOnly(unittest.TestCase):
    def test_new_character_order_cannot_displace_environment(self):
        rows={n:dict(labels=[],closed=False,tasks=[],events=[]) for n in range(1,7)}
        rows[900]=dict(title='SK-900 Batch 90 Kai CHR-08',labels=[],closed=False,
                       tasks=[dict(text='CHR-08',done=True)],events=[])
        d=summarize(rows,dict(assets=[],houses=[]),'2026-12-16T05:00:00Z')
        self.assertEqual(sum(i['kind']=='Asset' for i in d['items']),492)
        self.assertNotIn('CHR-',json.dumps(d))
        self.assertNotIn(900,[o['issue'] for o in d['orders']])
