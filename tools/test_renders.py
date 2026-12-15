import unittest
from renders import decisions

class RenderReview(unittest.TestCase):
    def test_revision_and_access(self):
        key='a'*40
        def entry(v,role='OWNER'):
            return dict(author_association=role,body=f'MIRA {v} WAL-01 {key}\nNotes')
        result=decisions([entry('FIX'),entry('PASS','COLLABORATOR'),entry('FIX','NONE')])
        self.assertEqual(result,{('WAL-01',key):'PASS'})
        self.assertNotIn(('WAL-01','b'*40),result)
