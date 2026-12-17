import unittest
from runtime import combined, NOTE


class Usage(unittest.TestCase):
    def setUp(self):
        self.studio = {
            'register': {'orders': [{'key': 'ST-01'}, {'key': 'ST-02'}]},
            'orders': {'ST-01': dict(state='In progress', issue=500, owner='Finn',
                                     telemetry={'elapsedSeconds': 3600})}}
        self.progress = dict(asOf=1797510960, studio=self.studio,
                             lanes=[dict(agent='Theo', signals=[60, 3660, 1797510000])],
                             retired=[dict(agent='Finn', signals=[60, 3660])])
        self.note = dict(id=NOTE, text='**2026-12-17 19:35 ICT (12:35 UTC)**\n'
                         '**1.00 elapsed sheet-hours pre-reset**. **1.50 hours combined**')
        self.rows = {9: dict(events=[self.note]),
                     500: dict(body='Work started UTC: 2026-12-16T12:05:00Z\n'
                                    'Reported through UTC: 2026-12-16T13:05:00Z')}

    def test_roll_forward_only_once(self):
        self.rows[9]['events'].append(self.note)
        result = combined(self.progress, self.rows)
        self.assertEqual(result['hours'], 3.5)
        self.assertEqual(result['entries'][-1]['seconds'], 1800)
        self.assertEqual(result['tokens'], 525000)
        self.assertEqual((result['usd'],result['thb']), (7.56,472.50))

    def test_fallback(self):
        for note in [dict(self.note, id=1), dict(self.note, text='private'),
                     dict(self.note, text=self.note['text'].replace('2026-', '2030-')),
                     dict(self.note, text=self.note['text'].replace('1.50', '0.50'))]:
            self.rows[9]['events'] = [note]
            self.assertEqual(combined(self.progress,self.rows)['hours'], 3)

    def test_duplicate_and_missing(self):
        self.studio['orders']['ST-02'] = self.studio['orders']['ST-01']
        self.assertEqual(combined(self.progress,self.rows)['hours'], 2)
        self.studio['orders'].pop('ST-02')
        self.studio['orders']['ST-01']['telemetry']['elapsedSeconds'] = None
        self.assertEqual(combined(self.progress,self.rows)['hours'], 2)
