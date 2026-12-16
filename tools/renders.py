"""Read only stills from maker branches. Never execute delivery code."""
import io,json,re,subprocess,sys,warnings
from pathlib import Path
from PIL import Image,ImageOps
import hub
Image.MAX_IMAGE_PIXELS=20000000
warnings.simplefilter('error',Image.DecompressionBombWarning)
def git(*args):
    return subprocess.check_output(['git',*args])
def decisions(comments):
    result={}
    for c in comments:
        if c['author_association'] not in ('OWNER','MEMBER','COLLABORATOR'):continue
        for line in c['body'].splitlines():
            m=re.fullmatch(r'MIRA (PASS|FIX) ([A-Z0-9-]+) ([a-f0-9]{40})',line.strip())
            if m:result[m[2],m[3]]=m[1]
    return result
def export(d,out,comments):
    out.mkdir(parents=True,exist_ok=True)
    reviews=decisions(comments)
    refs=set(git('branch','-r','--format=%(refname:short)').decode().split())
    images={}
    for order in d['orders']:
        key=order['key']
        if not re.fullmatch('SK-[0-9]+',key):continue
        ref='origin/work/'+key
        if ref not in refs:ref='HEAD'
        for line in git('ls-tree','-rl',ref,'deliveries/'+key+'/').decode().splitlines():
            info,path=line.split('\t',1)
            mode,kind,sha,size=info.split()
            if mode!='100644' or int(size)>6000000:continue
            m=re.fullmatch(r'deliveries/SK-\d+/(renders|proof|review|previews?)/([A-Z0-9-]+?)(-hero|-front|-views)?\.(jpg|jpeg|png|webp)',path)
            if not m or m[2] not in order['ids']:continue
            rank=(m[1]=='renders',m[3] is None,m[3]=='-hero')
            k=(order['issue'],m[2])
            if k not in images or images[k][0]<rank:images[k]=(rank,sha)
    for item in d['items']:
        item.update(render='',visualQA='')
        if item.get('state')=='Rejected':continue
        k=(item.get('issue'),item['id'])
        if k not in images:continue
        sha=images[k][1]
        try:
            with Image.open(io.BytesIO(git('cat-file','blob',sha)),formats=['JPEG','PNG','WEBP']) as im:
                if getattr(im,'is_animated',False) or max(im.size)<640:continue
                pic=ImageOps.exif_transpose(im).convert('RGBA')
                pic.info.clear()
                for suffix,width in [('',1920),('-sm',540)]:
                    pic.thumbnail((width,width),Image.Resampling.LANCZOS)
                    pic.save(out/(sha+suffix+'.webp'),quality=88)
        except (OSError,ValueError,Image.DecompressionBombError,Image.DecompressionBombWarning):
            print('Skipped invalid still',item['id'])
            continue
        item.update(render=sha,visualQA=reviews.get((item['id'],sha),'Pending'))
    import finalqa
    d['finalQA']=finalqa.summary(d['items'],comments)
    d['miraAck']=d['finalQA']['ack']
if __name__=='__main__':
    p=Path(sys.argv[1])
    d=json.loads(p.read_text())
    export(d,p.parent/'renders',hub.gh('issues/91/comments?per_page=100',all_pages=True))
    p.write_text(json.dumps(d,ensure_ascii=False))
    print(sum(bool(i['render']) for i in d['items']),'stills')
