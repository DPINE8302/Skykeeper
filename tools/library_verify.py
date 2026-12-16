"""Read-only payload comparison for two independent cloud staging directories."""
import csv,hashlib,sys
from pathlib import Path

def inventory(root):
    result={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink():raise ValueError('Link in payload')
        if p.is_dir():continue
        if not p.is_file() or not p.stat().st_size:raise ValueError('Invalid file '+p.name)
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1048576),b''):h.update(block)
        result[p.relative_to(root).as_posix()]=(p.stat().st_size,h.hexdigest())
    if not result:raise ValueError('Empty payload')
    return result

def verify(a,b):
    a,b=Path(a).resolve(strict=True),Path(b).resolve(strict=True)
    if a==b or a in b.parents or b in a.parents:raise ValueError('Separate folders required')
    x,y=inventory(a),inventory(b)
    failed=[k for k in sorted(x.keys()|y.keys()) if x.get(k)!=y.get(k) or (a/k).samefile(b/k)]
    if failed:raise ValueError('Check '+repr(failed))
    return x

if __name__=='__main__':
    verified=verify(*sys.argv[1:])
    writer=csv.writer(sys.stdout)
    writer.writerow(['RelativePath','Bytes','SHA256'])
    for k,v in verified.items():writer.writerow([k,*v])
