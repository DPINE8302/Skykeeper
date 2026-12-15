"""Exercise the review graph with an isolated in-memory ledger."""
import runpy, unittest
from pathlib import Path
from unittest.mock import patch
script=Path(__file__).with_name('world.py')
class Review(unittest.TestCase):
    def test_revisions(self):
        first=runpy.run_path(str(script))
        receipts={}
        for k,(_,deps) in first['nodes'].items():
            self.assertTrue(all(d in receipts for d in deps))
            basis=first['signature'](k)
            receipts[k]=dict(reviewer='test',revision='a',date='fixture',evidence='fixture',basis=basis)
            first['valid'][k]='a@'+basis
        import json
        real=Path.read_text
        def read(path,*a,**kw):
            if path.name=='accepted.json':
                return json.dumps(receipts)
            return real(path,*a,**kw)
        with patch.object(Path,'read_text',read):
            full=runpy.run_path(str(script))
            self.assertIn('RELEASE',full['valid'])
            receipts['AGR-04']['revision']='b'
            revised=runpy.run_path(str(script))
            for k in ('L-02','L1','PILOT','WORLD','RELEASE'):
                self.assertIn(k,revised['stale'])
            self.assertIn('SHP-01',revised['valid'])
if __name__=='__main__':
    unittest.main()
