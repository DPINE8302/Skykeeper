"""Remind an active team once per overdue checkpoint. No access to production files."""
from datetime import datetime, timedelta, timezone
import json, subprocess

HEADER='CHECKPOINT · Alise'
MARK='<!-- skykeeper-shift-check -->'
REPO='repos/DPINE8302/Skykeeper/issues/'
MESSAGE=MARK+"""
**Alise · Cloud checkpoint due** · [Shift checklist](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md)

Check each lane now, before every batch and every 30 minutes. Measure free space and peak write needs. Pause unsafe writes. Verify private OneDrive download, SHA-256, manifest and reopen before clearing only regenerable local temporary copies. Preserve originals and OneDrive. Resume missing work only. Keep independent work moving, queue Unity dependencies in #8 and check Mira’s actual session before releasing a finished producer slot.

Reply here with **CHECKPOINT · Alise** alone on the first line, then batch, free GiB per lane, last verified IDs, missing work, blockers and next actions. No private paths or links."""
def due(desk,recent,now):
    latest=None
    for c in sorted(desk,key=lambda x:x['id'],reverse=True):
        body=(c['body'] or '').strip()
        if c['user']['login']=='github-actions[bot]' and body.startswith(MARK):
            return False
        if c['author_association'] in ('OWNER','MEMBER','COLLABORATOR') and body and body.splitlines()[0].strip()==HEADER:
            latest=datetime.fromisoformat(c['created_at'].replace('Z','+00:00'))
            break
    if latest and now-latest<timedelta(minutes=30):return False
    return any(c['author_association'] in ('OWNER','MEMBER','COLLABORATOR')
               and c['issue_url'].split('/')[-1] not in ('9','10')
               and now-datetime.fromisoformat(c['created_at'].replace('Z','+00:00'))<=timedelta(hours=2)
               for c in recent)

def get(path):
    return json.loads(subprocess.check_output(['gh','api',REPO+path]))
if __name__=='__main__':
    now=datetime.now(timezone.utc)
    if get('9')['state']=='open':
        pages=json.loads(subprocess.check_output(['gh','api',REPO+'9/comments?per_page=100','--paginate','--slurp']))
        if due([c for page in pages for c in page],get('comments?sort=created&direction=desc&per_page=100'),now):
            subprocess.run(['gh','api',REPO+'9/comments','-f','body='+MESSAGE,'--silent'],check=True)
            print('Posted checkpoint reminder to #9')
        else:print('No new reminder due')
