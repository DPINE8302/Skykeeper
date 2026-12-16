import unittest,tempfile
from pathlib import Path
from library_verify import verify
class Library(unittest.TestCase):
    def test_readback(self):
        with tempfile.TemporaryDirectory() as t:
            a,b=Path(t)/'a',Path(t)/'b'
            for d in [a,b]:
                d.mkdir()
                (d/'model').write_bytes(b'abc')
            self.assertEqual(verify(a,b)['model'][0],3)
            with self.assertRaises(ValueError):verify(a,a)
            (b/'model').write_bytes(b'bad')
            with self.assertRaises(ValueError):verify(a,b)
            (b/'model').rename(b/'other')
            with self.assertRaises(ValueError):verify(a,b)
