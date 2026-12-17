import contextlib
import io
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import storage_gate
from storage_gate import fits

class Reserve(unittest.TestCase):
    def test_boundary(self):
        self.assertTrue(fits(20_000_000_000, 15_000_000_000, 0))
        self.assertTrue(fits(20_000_000_000, 15_500_000_000, 500_000_000))
        self.assertFalse(fits(20_000_000_000, 15_500_000_000, 500_000_001))
        self.assertFalse(fits(20_000_000_000, 15_906_000_000, 1_000_000_000))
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

    def test_cli_cumulative_plan_preserves_post_write_floor(self):
        # Work alone fits; independent readback and reserve push below the floor.
        plan = {"reserved_bytes": 50_000_000, "lanes": [
            {"maker": "Theo", "work_bytes": 800_000_000,
             "readback_bytes": 150_000_000, "pending_bytes": 0},
        ]}
        total, free = 20_000_000_000, 15_906_000_000
        cli = storage_gate.__file__
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            path.write_text(json.dumps(plan))
            output = io.StringIO()
            with patch("shutil.disk_usage", return_value=(total, total - free, free)), \
                 patch.object(sys, "argv", [cli, folder, "--plan", str(path)]), \
                 contextlib.redirect_stdout(output):
                with self.assertRaises(SystemExit) as result:
                    runpy.run_path(cli, run_name="__main__")
            self.assertEqual(result.exception.code, 2)
            self.assertIn("projected 14906000000 bytes", output.getvalue())
            self.assertIn("HOLD new writes", output.getvalue())
