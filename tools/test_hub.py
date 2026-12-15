"""Test only against local fixtures. Never post to an actual GitHub issue."""
import unittest
from unittest.mock import patch
import hub

class Writes(unittest.TestCase):
    @patch('hub.gh')
    def test_check(self,api):
        body='Keep this\n- [x] One\n- [ ] Two\n'
        api.return_value={'body':body}
        hub.write(dict(number=1,action='check',body=body,index=1))
        api.assert_called_with('issues/1','PATCH',dict(body='Keep this\n- [x] One\n- [x] Two\n'))
    @patch('hub.gh')
    def test_conflict(self,api):
        api.return_value={'body':'- [ ] Changed'}
        with self.assertRaises(ValueError):
            hub.write(dict(number=1,action='check',body='- [ ] Old',index=0))
        api.assert_called_once_with('issues/1')
    @patch('hub.gh')
    def test_thread(self,api):
        hub.write(dict(action='comment',number=9,text='ORDER · example'))
        api.assert_called_once_with('issues/9/comments','POST',{'body':'ORDER · example'})
    @patch('hub.gh')
    def test_scope(self,api):
        for key in [0,10,'1',True]:
            with self.assertRaises(ValueError):hub.write(dict(number=key,action='comment',text='Test'))
        api.assert_called_once_with('issues/10')

if __name__=='__main__':unittest.main()
