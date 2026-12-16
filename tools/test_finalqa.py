import unittest
from unittest.mock import patch
import finalqa,world
A='a'*64
B='b'*64
def msg(line,role='OWNER'):
    return dict(id=1,body=line+'\nEvidence · #8 proof',author_association=role)
ack=msg('ACK · Mira · fixture')
def clean(sha):
    return [msg('MIRA CLEAN '+stage+' '+sha) for stage in ('FULL','REGRESSION')]
class Final(unittest.TestCase):
    def test_loop(self):
        items=[dict(render='hash',approved=True,visualQA='PASS') for _ in range(904)]
        log=[ack,*clean(A),msg('MIRA OPEN D1 '+A)]
        with patch.dict(world.valid,RC='b'),patch.dict(world.ledger,RC={'revision':B}):
            def ready(extra):
                return finalqa.summary(items,log+extra)['ready']
            self.assertFalse(ready(clean(B)))
            self.assertFalse(ready([msg('MIRA RETEST D1 '+A),*clean(B)]))
            self.assertFalse(ready([msg('MIRA RETEST D1 '+B,'NONE'),*clean(B)]))
            log.append(msg('MIRA RETEST D1 '+B))
            self.assertFalse(ready(clean(A)))
            self.assertFalse(ready([clean(A)[0],clean(B)[1]]))
            self.assertTrue(ready(clean(B)))
            self.assertFalse(ready([*clean(B),msg('MIRA OPEN D1 '+B)]))
            items[0]['visualQA']='FIX'
            self.assertFalse(ready(clean(B)))
    def test_missing_reviewer(self):
        self.assertFalse(finalqa.replay(clean(A))[2])
        self.assertIn('FINALQA',world.nodes['RELEASE'][1])
        self.assertIn('SHP-01',world.nodes['AUDIT'][1])
