"""Read-only payload comparison for two independent cloud staging directories."""
import csv,hashlib,sys
from pathlib import Path

def digest(p):
    before=p.stat()
    if not p.is_file() or not before.st_size:
        raise ValueError('Invalid file '+p.name)
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    after=p.stat()
    if (before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns):
        raise ValueError('File changed during verification')
    return after.st_size,h.hexdigest()

def inventory(root):
    result={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink():raise ValueError('Link in payload')
        if p.is_dir():continue
        result[p.relative_to(root).as_posix()]=digest(p)
    if not result:raise ValueError('Empty payload')
    return result

def verify(a,b):
    if Path(a).is_symlink() or Path(b).is_symlink():raise ValueError('Link in payload')
    a,b=Path(a).resolve(strict=True),Path(b).resolve(strict=True)
    if a==b or a in b.parents or b in a.parents:raise ValueError('Separate folders required')
    if a.is_file() or b.is_file():
        if a.samefile(b):raise ValueError('Independent download required')
        source=digest(a)
        if source!=digest(b):raise ValueError('Readback mismatch')
        return {a.name:source}
    x,y=inventory(a),inventory(b)
    failed=[k for k in sorted(x.keys()|y.keys()) if x.get(k)!=y.get(k) or (a/k).samefile(b/k)]
    if failed:raise ValueError('Check '+repr(failed))
    return x

if __name__=='__main__':
    verified=verify(*sys.argv[1:])
    writer=csv.writer(sys.stdout)
    writer.writerow(['RelativePath','Bytes','SHA256'])
    for k,v in verified.items():writer.writerow([k,*v])
