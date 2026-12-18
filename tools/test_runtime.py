import unittest
from runtime import combined, estimate_scenario, NOTE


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

    def test_continuous_six_slots_for_two_days(self):
        self.studio['register']['maxParallel'] = 6
        start = self.progress['asOf'] - 48*3600
        self.progress['retired'][0]['signals'] = [start, start+600]
        self.progress['lanes'] = [dict(agent=name, signals=[start+60, start+120])
                                  for name in ['Finn','Theo','Kai','Sol','Aster','Fern']]
        result = combined(self.progress,self.rows)
        self.assertEqual(result['entries'][-1]['seconds'], 1800)
        self.assertNotEqual(result['hours'], result['projection']['hours'])
        result = result['projection']
        self.assertEqual(len(result['entries']), 6)
        self.assertEqual(result['hours'], 288)
        self.assertEqual(result['tokens'], 43200000)
        self.assertEqual(result['usd'], 622.08)
        self.assertEqual(result['thb'], 38880)
        self.progress['asOf'] += 3600
        self.assertEqual(combined(self.progress,self.rows)['projection']['hours'],294)

    def test_december_17_continuous_snapshot(self):
        from datetime import datetime
        start = int(datetime.fromisoformat("2026-12-15T23:42:00+07:00").timestamp())
        end = int(datetime.fromisoformat("2026-12-17T20:11:00+07:00").timestamp())
        self.studio['register']['maxParallel'] = 6
        self.progress.update(asOf=end, retired=[], lanes=[
            dict(agent=name, signals=[start, start+16*3600+7*60])
            for name in ['Finn', 'Theo', 'Kai', 'Sol', 'Aster', 'Fern']])
        result = combined(self.progress, self.rows)
        projection = result['projection']
        self.assertEqual(projection['seconds'], 6 * (44*3600 + 29*60))
        self.assertEqual(projection['tokens'], 40035000)
        self.assertEqual(projection['thb'], 36031.50)
        self.assertEqual(result['seconds'], 6 * (16*3600 + 7*60) + 5400)

    def test_current_checkpoint_math(self):
        from runtime import estimate
        history = estimate([dict(seconds=s) for s in (91*3600+23*60, 297504, 23256)])
        self.assertEqual(history['seconds'], 649740)
        self.assertEqual(history['tokens'], 27072500)
        self.assertEqual(history['usd'], 389.84)
        self.assertEqual(history['thb'], 24365.25)

    def test_six_day_scenario_is_separate_and_driven_by_assumptions(self):
        from decimal import Decimal
        history = combined(self.progress, self.rows)
        estimate = history['sixDayScenario']
        self.assertEqual((history['hours'], history['tokens']), (3.5, 525000))
        self.assertEqual((estimate['maxAgentHours'], estimate['activeAgentHours']), (864, 820.8))
        self.assertEqual([r['tokens'] for r in estimate['breakdown']],
                         [2626560000, 492480000, 164160000])
        self.assertEqual((estimate['tokens'], estimate['usd'], estimate['thb']),
                         (3283200000, 11556.86, 369819.65))
        changed = estimate_scenario(agents=2, days=3, uptime=Decimal('0.50'))
        self.assertEqual((changed['maxAgentHours'], changed['activeAgentHours'], changed['tokens']),
                         (144, 72, 288000000))
        with self.assertRaises(ValueError):
            estimate_scenario(uptime=1.01)

    def test_revision_balance(self):
        from runtime import revisions
        frozen = [dict(order='ST-01',issue=593,end=1797480318)]
        windows = list(revisions(frozen,1797512700,23256))
        self.assertTrue(windows)
        self.assertTrue(all(w['revision'] and w['issue']==593 for w in windows))
        self.assertTrue(all(x['end']<=y['start'] for x,y in zip(windows,windows[1:])))
        self.assertEqual(list(revisions(frozen,1797512700,1)),[])
        self.assertEqual(list(revisions(frozen,1797480318,23256)),[])
