import json
import unittest
from sheet_context import DOCS, inspect_context


class SheetContext(unittest.TestCase):
    def test_all_references(self):
        orders = json.loads((DOCS / 'data/studio-sheet-register.json').read_text())['orders']
        for sheet in orders:
            with self.subTest(key=sheet['key']):
                result = inspect_context(dict(schema=1, sheet=sheet, asOf=1, held=True))
                self.assertTrue(result['held'])
                self.assertTrue(result['ids'])

    def test_reject_untrusted_or_old_sheet(self):
        for sheet in [dict(key='ST-01', art='../private'), dict(key='ST-99')]:
            with self.assertRaises(ValueError):
                inspect_context(dict(schema=1, sheet=sheet, asOf=1))
