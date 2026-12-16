"""CORE reporting regression checks for the public coordination dashboard."""
import unittest
from progress import report,summarize

class OrderReports(unittest.TestCase):
    def test_order_forms(self):
        for line,kind in [('ACK SK-233 · Kai','ACK'),('HANDOFF SK-233 · FLR-03','HANDOFF'),('Kai ACK: starting','ACK'),('SK-233 candidate stills ready: FLR-03','UPDATE'),('Kai · SK-233 acknowledged.','ACK')]:
            self.assertEqual(report(line,'SK-233','Kai'),(kind,'Kai'))
        for line in ('HANDOFF SK-232 · Kai','ACK SK-233 · Pippa','UPDATE · Kai · SK-234','SK-233 request for review','ACK','Alise · SK-233'):
            self.assertNotEqual(report(line,'SK-233','Kai')[1],'Kai')
    def test_new_queue(self):
        stamp='2026-12-16T01:27:25Z'
        rows={n:dict(labels=['building'],closed=False,tasks=[],events=[]) for n in range(1,7)}
        rows[405]=dict(title='SK-233 · Batch 39 · Kai',labels=[],closed=False,tasks=[],events=[dict(id=1,time=stamp,text='HANDOFF SK-233 · FLR-03')])
        rows[416]=dict(title='SK-239 · Batch 40 · Kai',labels=[],closed=False,tasks=[],events=[])
        result=summarize(rows,dict(assets=[],houses=[]),stamp)
        lane=next(r for r in result['lanes'] if r['agent']=='Kai')
        self.assertEqual(lane['issue'],416)
        self.assertEqual(lane['reports']['HANDOFF'],1)
        self.assertEqual(result['orders'][-2]['state'],'In review')
