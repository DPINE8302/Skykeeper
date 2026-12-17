"""Local Skykeeper hub. Serve only docs and a fixed set of GitHub operations."""
import base64, concurrent.futures, datetime, json, re, subprocess, sys, threading, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import world
from progress import summarize, header
from studio_queue import hub_snapshot

ROOT=Path(__file__).resolve().parents[1]
HOST='127.0.0.1:8769'
URL='http://'+HOST
REPO='repos/DPINE8302/Skykeeper/'
LOCK=threading.Lock()
TASK=re.compile(r'(?m)^- \[([ xX])\] (.+)$')
def gh(path,method='GET',body=None,all_pages=False):
    args=['gh','api',REPO+path,'--method',method]
    if all_pages: args+=['--paginate','--slurp']
    if body is not None: args+=['--input','-']
    raw=subprocess.run(args,input=json.dumps(body) if body is not None else '',
                       text=True,capture_output=True,timeout=35,check=True)
    value=json.loads(raw.stdout)
    return [row for page in value for row in page] if all_pages else value

def reviews():
    # Evaluate the private main ledger against the same local catalogue as the page.
    blob=gh('contents/coordination/world/accepted.json?ref=main')
    ledger=json.loads(base64.b64decode(blob['content']))
    valid,stale=world.evaluate(ledger)
    assets=[a['id'] for a in world.p['assets'] if a['id'] in valid]
    houses=[b['id'] for b in world.p['buildings'] if b['id'] in valid]
    rooms=[k for k in world.room_ids if k in valid]
    return dict(assets=assets,houses=houses,rooms=rooms,stale=stale,
                gates=[k for k in valid if k not in assets+houses+rooms])
def sheet_threads(studio):
    """Use the publisher's trusted issue, label, sheet ID and duplicate checks."""
    return {r['issue'] for r in studio['orders'].values() if 'issue' in r}

def snapshot():
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        issues=pool.submit(gh,'issues?state=all&per_page=100',all_pages=True)
        comments=pool.submit(gh,'issues/comments?per_page=100',all_pages=True)
        metrics=pool.submit(reviews)
        branches=pool.submit(gh,'branches?per_page=100',all_pages=True)
        rows={}
        records=issues.result()
        studio=hub_snapshot(records)
        sheets=sheet_threads(studio)
        for x in records:
            n=x['number']
            if n not in sheets and ('pull_request' in x or x.get('author_association') not in ('OWNER','MEMBER','COLLABORATOR')): continue
            if n>9 and n not in sheets and not header(n,dict(title=x['title'],body=x.get('body') or '',labels=[a['name'] for a in x['labels']])):continue
            body=x['body'] or ''
            rows[n]=dict(title=x['title'],body=body,updated=x['updated_at'],closed=x['state']=='closed',
                         labels=[a['name'] for a in x['labels']],events=[],
                         tasks=[dict(done=m[1]!=' ',text=m[2].strip()) for m in TASK.finditer(body)])
        if not set(range(1,10))<=rows.keys(): raise ValueError('Missing issue')
        for c in comments.result():
            n=int(c['issue_url'].split('/')[-1])
            if n in rows and c.get('author_association') in ('OWNER','MEMBER','COLLABORATOR'):
                rows[n]['events'].append(dict(author=c['user']['login'],time=c['created_at'],
                                         text=c['body'] or '',id=c['id']))
        stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        progress=summarize(rows,metrics.result(),stamp)
        progress['studio']=studio
        return dict(rows=rows,reviews=metrics.result(),progress=progress,
                    branches={b['name']:b['commit']['sha'][:8] for b in branches.result() if b['name'].startswith('work/SK-')},
                    time=stamp)
def write(data):
    n=data.get('number')
    if type(n)!=int or n<1:raise ValueError('Unknown issue')
    if n>9:
        x=gh('issues/'+str(n))
        if not isinstance(x,dict) or 'pull_request' in x:
            raise ValueError('Not a team issue')
        labels=[a['name'] for a in x['labels']]
        if 'studio-sheet' in labels:
            records=gh('issues?state=all&labels=studio-sheet&per_page=100',all_pages=True)
            if n not in sheet_threads(hub_snapshot(records)):
                raise ValueError('Unrecognized or duplicate studio order')
        elif not header(n,dict(title=x['title'],body=x.get('body') or '',labels=labels)):
            raise ValueError('Not a team issue')
    path='issues/'+str(n)
    if data.get('action')=='comment':
        text=data['text'].strip()
        if not text or len(text)>8000: raise ValueError('Invalid length')
        gh(path+'/comments','POST',dict(body=text))
    elif data.get('action')=='check':
        index=data['index']
        current=gh(path)['body']
        if current!=data['body']: raise ValueError('Issue changed. Refresh and retry.')
        found=list(TASK.finditer(current))
        if type(index)!=int or not 0<=index<len(found): raise ValueError('Unknown task')
        m=found[index]
        updated=current[:m.start(1)]+('x' if m[1]==' ' else ' ')+current[m.end(1):]
        gh(path,'PATCH',dict(body=updated))
    else: raise ValueError('Invalid operation')
    return dict(saved=True)
class Hub(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT/'docs'),**kwargs)
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()
    def api(self,fn):
        try:
            data=json.dumps(fn()).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except (ValueError,KeyError,TypeError,AttributeError,IndexError):
            self.send_error(409)
        except subprocess.SubprocessError:
            self.send_error(502)
    def do_GET(self):
        if self.headers.get('Host')!=HOST: return self.send_error(403)
        if self.path=='/api/team':
            if self.headers.get('X-Skykeeper')!='team':return self.send_error(403)
            return self.api(snapshot)
        return super().do_GET()
    def do_POST(self):
        if (self.path!='/api/team' or self.headers.get('Host')!=HOST or
            self.headers.get('Origin')!=URL or self.headers.get('X-Skykeeper')!='team' or
            self.headers.get_content_type()!='application/json'):
            return self.send_error(403)
        length=self.headers.get('Content-Length','')
        if not length.isdigit() or not 0<int(length)<100000:return self.send_error(400)
        with LOCK:
            self.api(lambda:write(json.loads(self.rfile.read(int(length)))))
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8769),Hub)
    print(URL+'/#alise',flush=True)
    if '--open' in sys.argv:webbrowser.open(URL+'/#alise')
    server.serve_forever()
