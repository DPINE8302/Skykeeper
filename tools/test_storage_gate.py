import unittest
from storage_gate import fits

class Reserve(unittest.TestCase):
    def test_boundary(self):
        self.assertTrue(fits(100,95,5))
        self.assertFalse(fits(100,95,6))
        self.assertFalse(fits(100,6,0))
    def test_invalid(self):
        for values in [(0,0,0),(100,101,0),(100,90,-1)]:
            self.assertFalse(fits(*values))
