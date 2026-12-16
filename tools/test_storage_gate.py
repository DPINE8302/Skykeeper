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

    def test_shared_plan(self):
        from storage_gate import plan_peak
        lane=dict(maker='Finn',work_bytes=8_000_000_000,readback_bytes=1_000_000_000,pending_bytes=0)
        plan=dict(reserved_bytes=100,lanes=[lane,dict(lane,maker='Kai')])
        peak,blocked=plan_peak(plan)
        self.assertEqual(peak,18_000_000_100)
        self.assertFalse(fits(20_000_000_000,16_000_000_000,peak))
        lane['pending_bytes']=100
        self.assertEqual(plan_peak(plan),(10_000_000_100,['finn']))
        lane['maker']='KAI'
        with self.assertRaises(ValueError):plan_peak(plan)
