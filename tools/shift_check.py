"""Remind an active team once per overdue checkpoint. No access to production files."""
from datetime import datetime, timedelta, timezone
import json, subprocess

HEADER='CHECKPOINT · Alise'
MARK='<!-- skykeeper-shift-check -->'
REPO='repos/DPINE8302/Skykeeper/issues/'
MESSAGE=MARK+"""
**Alise · Cloud checkpoint due** · [Shift checklist](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md)

Check each lane now, before every batch and every 30 minutes. Keep ≥90% free including concurrent writes. Run the [storage check](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STORAGE.md) inside each cloud workspace. Hold heavy writes below target. Upload each production file to private OneDrive immediately. Verify fresh readback SHA-256, access, reopen and private receipt before immediately removing closed unchanged agent copies outside synced paths. Preserve OneDrive and unverified files. Resume missing work only. Keep six makers supplied with current, next and fallback IDs. Refill immediately. Assets first, then buildings and rooms. Queue Unity dependencies in #8. Dedicated Mira review follows production.

Reply here with **CHECKPOINT · Alise** alone on the first line, then batch, each active maker, current/next/fallback, empty slots and recovery actions, volume alias, free/total GiB before and after, percent free, reclaimed bytes and unverified count per lane, last verified IDs, missing work, blockers and next actions. No private paths or links."""
def reminder(issue):
    if any(label['name']=='production-hold' for label in issue['labels']):
        return MARK + """
**HOLD · No production or refill.** Alise, report stopped sessions and recovery every 30 minutes in #9. Follow the [stop order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758392079). Confirm private OneDrive verification before clearing agent copies. Report measured free/total bytes, projected writes, remaining unverified files and blockers per volume. Stay stopped pending CORE RELEASE and label removal."""
    return MESSAGE

def due(desk,recent,now):
    latest=None
    for c in sorted(desk,key=lambda x:x['id'],reverse=True):
        body=(c['body'] or '').strip()
        if c['user']['login']=='github-actions[bot]' and body.startswith(MARK):
            if now-datetime.fromisoformat(c['created_at'].replace('Z','+00:00'))<timedelta(minutes=90):
                return False
            break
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
    issue=get('9')
    if issue['state']=='open':
        pages=json.loads(subprocess.check_output(['gh','api',REPO+'9/comments?per_page=100','--paginate','--slurp']))
        if due([c for page in pages for c in page],get('comments?sort=created&direction=desc&per_page=100'),now):
            subprocess.run(['gh','api',REPO+'9/comments','-f','body='+reminder(get('9')),'--silent'],check=True)
            print('Posted checkpoint reminder to #9')
        else:print('No new reminder due')
