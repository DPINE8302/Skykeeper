"""Replay project-team comments from #91. No comment grants CORE acceptance."""
import re
import world

def replay(comments):
    defects={}
    passes=[]
    ack=False
    for c in comments:
        if c['author_association'] not in ('OWNER','MEMBER','COLLABORATOR'):continue
        lines=(c['body'] or '').strip().splitlines()
        if not lines:continue
        if re.fullmatch(r'ACK · Mira · .+',lines[0]):
            ack=True
            continue
        if not ack:continue
        head=lines[0].split()
        if head[:2] in (['MIRA','OPEN'],['MIRA','RETEST'],['MIRA','CLEAN']):
            if len(head)!=4 or not re.fullmatch('[a-f0-9]{64}',head[3]) or len(lines)<2 or not lines[1].startswith('Evidence · ') or not lines[1][11:].strip():
                passes=[]
                defects['LOG-'+str(c['id'])]='invalid'
                continue
            _,action,key,sha=head
            if action=='OPEN':
                defects[key]=sha
                passes=[]
            elif action=='RETEST' and key in defects and defects[key]!=sha:
                del defects[key]
                passes=[]
            elif action=='CLEAN' and not defects:
                if key=='FULL':passes=[sha]
                elif key=='REGRESSION' and passes==[sha]:passes.append(sha)
                else:passes=[]
        if any(s.startswith('MIRA FIX ') for s in lines):passes=[]
    return ack,defects,passes

def summary(items,comments):
    ack,bugs,runs=replay(comments)
    rc=world.ledger.get('RC',{}).get('revision')
    count=len(runs) if 'RC' in world.valid and runs and runs[0]==rc else 0
    pending=sum(not i.get('render') or i.get('visualQA')!='PASS' or not i['approved'] for i in items)
    return dict(open=len(bugs),pending=pending,passes=count,ack=ack,
                ready=bool(ack and count==2 and not bugs and not pending and len(items)==904))

if __name__=='__main__':
    import json,sys,time
    from pathlib import Path
    data=json.loads(Path(sys.argv[1]).read_text())
    if any(k in world.ledger and k not in world.valid for k in ('FINALQA','RELEASE')):
        sys.exit('Invalid or stale signoff.')
    if not 0<=time.time()-data['asOf']<=900 or not data['finalQA']['ready']:
        sys.exit('Hold release. Refresh evidence and complete the review loop.')
    print('Eligible for manual review of',world.ledger['RC']['revision'])
