import unittest
from shift_check import due,HEADER,MARK,datetime,timezone,timedelta
now=datetime.now(timezone.utc)
def event(i,body,age,role='OWNER',login='maker'):
    return dict(id=i,created_at=(now-timedelta(minutes=age)).isoformat(),body=body,
                author_association=role,user=dict(login=login),issue_url='issues/41')
class Shift(unittest.TestCase):
    def test_active(self):
        activity=[event(1,'UPDATE',1)]
        marker=event(2,MARK,70,'NONE','github-actions[bot]')
        self.assertTrue(due([],activity,now))
        self.assertFalse(due([marker],activity,now))
        self.assertTrue(due([event(2,MARK,95,'NONE','github-actions[bot]')],activity,now))
        self.assertFalse(due([marker,event(3,HEADER,5)],activity,now))
        self.assertTrue(due([marker,event(3,HEADER,31)],activity,now))
        self.assertTrue(due([event(3,HEADER,1,'NONE')],activity,now))
    def test_idle(self):
        self.assertFalse(due([],[],now))
        self.assertFalse(due([],[event(1,'UPDATE',121)],now))
        self.assertFalse(due([],[event(1,'UPDATE',1,'NONE')],now))
    def test_stop_precedence(self):
        from shift_check import reminder
        msg=reminder(dict(labels=[dict(name='production-hold')]))
        self.assertIn('HOLD',msg)
        self.assertNotIn('Refill immediately',msg)
        self.assertIn('Refill immediately',reminder(dict(labels=[])))
    def test_hold_persists_through_silence_and_partial_reports(self):
        self.assertTrue(due([],[],now,hold=True))
        self.assertTrue(due([event(1,HEADER,1)],[],now,hold=True))
        self.assertTrue(due([event(1,MARK,14,'NONE','github-actions[bot]')],[],now,hold=True))
