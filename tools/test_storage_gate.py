import unittest
from storage_gate import fits

class Reserve(unittest.TestCase):
    def test_boundary(self):
        self.assertTrue(fits(20_000_000_000,15_000_000_000,500_000_000))
        self.assertFalse(fits(20_000_000_000,14_999_999_999,0))
        self.assertFalse(fits(20_000_000_000,15_000_000_000,15_000_000_000))
    def test_invalid(self):
        for values in [(0,0,0),(100,101,0),(100,90,-1)]:
            self.assertFalse(fits(*values))
