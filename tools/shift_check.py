"""Remind an active team once per overdue checkpoint. No access to production files."""
from datetime import datetime, timedelta, timezone
import json, subprocess

HEADER='CHECKPOINT · Alise'
MARK='<!-- skykeeper-shift-check -->'
REPO='repos/DPINE8302/Skykeeper/issues/'
MESSAGE=MARK+"""
**Alise · Cloud checkpoint due** · [Shift checklist](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md)

Check each lane now, before every batch and every 30 minutes. Keep ≥15 GB free before dispatch and ensure concurrent writes fit safely. Run the [storage check](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STORAGE.md) inside each cloud workspace. Hold heavy writes below target. Upload each production file to private OneDrive immediately. Verify fresh readback SHA-256, access, reopen and private receipt before immediately removing closed unchanged agent copies outside synced paths. Preserve OneDrive and unverified files. Clear pending transfers before the next export. Reserve combined work and readback space per volume. Resume missing work only. Keep six makers supplied with current, next and fallback IDs. Refill immediately. Assets first, then buildings and rooms. Queue Unity dependencies in #8. Dedicated Mira review follows production.

Reply here with **CHECKPOINT · Alise** alone on the first line, then batch, each active maker, current/next/fallback, empty slots and recovery actions, volume alias, free/total GiB before and after, percent free, reclaimed bytes, pending bytes, oldest upload age, failures and unverified count per lane, last verified IDs, missing work, blockers and next actions. No private paths or links."""
def held(issue):
    return any(label['name']=='production-hold' for label in issue['labels'])

def reminder(issue):
    if held(issue):
        return MARK + """
**HOLD · No production or refill.** Alise, report stopped sessions and recovery every 30 minutes in #9. Follow the [stop order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758392079). Confirm private OneDrive verification before clearing agent copies. Report measured free/total bytes, projected writes, reclaimed bytes, remaining working files, unverified files and blockers per volume. Both file counts must be zero and free space at dispatch ≥15 GB (15,000,000,000 bytes) on each volume. Account for all six makers and Alise. Stay stopped pending CORE RELEASE and label removal."""
    return MESSAGE

def due(desk,recent,now,hold=False):
    if hold:
        return True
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
        hold=held(issue)
        desk,recent=[],[]
        if not hold:
            pages=json.loads(subprocess.check_output(['gh','api',REPO+'9/comments?per_page=100','--paginate','--slurp']))
            desk=[c for page in pages for c in page]
            recent=get('comments?sort=created&direction=desc&per_page=100')
        if due(desk,recent,now,hold):
            current=get('9')
            if current['state']=='open' and (held(current) or not hold):
                subprocess.run(['gh','api',REPO+'9/comments','-f','body='+reminder(current),'--silent'],check=True)
                print('Posted checkpoint reminder to #9')
        else:print('No new reminder due')
