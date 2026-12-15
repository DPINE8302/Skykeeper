"""Measured diagrams, no substitutions for 3D views or Unity."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as M
b=Path(__file__).resolve().parent.parent
data=json.loads((b/"qa/QUA-05.json").read_text());fit=json.loads((b/"qa/Fit.json").read_text())
ink='#142E44';sea='#167976';grey='#556C76';cream='#F9F3E6';ochre='#CAA061';line='#86501F';blue='#244788';gold='#CE973F';pine='#BD8C57';water='#A4DAD7'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink,'font.size':11})
def page(tag,title,blurb):
    fig=plt.figure(figsize=(14,8),facecolor=cream)
    fig.text(.052,.934,'H A R B O U R   /   '+tag,color=sea,weight='bold',size=10);fig.text(.945,.934,'KAI  /  SK-46    •    B1',ha='right',weight='bold',size=10,color=sea)
    fig.text(.052,.85,title,size=27,family='DejaVu Serif');fig.text(.052,.79,blurb,color=grey,size=12)
    return fig
def save(fig,name,footer):
    fig.text(.052,.054,footer,color=grey,size=10)
    for ext in ('svg','png'):fig.savefig(b/f'renders/{name}.{ext}',dpi=112)
    plt.close(fig)
def tile(ax,x,y,w,h,c,stroke=line,l=1):
    ax.add_patch(M.Rectangle((x,y),w,h,color=None,ec=stroke,fc=c,lw=l))
def visitor(ax,x,y):
    half=[(0,1.63),(.063,1.63),(.071,1.56),(.199,1.506),(.235,1.399),(.272,1.18),(.293,.947),(.256,.894),(.227,.919),(.211,1.076),(.15,1.301),(.136,1.125),(.17,.965),(.145,.61),(.162,.486),(.168,.236),(.139,.088),(.19,.058),(.19,0),(.064,0),(.058,.243),(.05,.46),(.016,.765),(0,.844)]
    ax.add_patch(M.Polygon(np.asarray(half+[(-a,b) for a,b in reversed(half)])+[x,y],closed=True,fc=sea,ec='none'))
    ax.add_patch(M.Ellipse((x,y+1.68),.192,.24,fc=sea,ec='none'))
    ax.add_patch(M.Rectangle((x-.3,y),.60,1.8,fill=False,lw=.85,ec=sea,ls='--'))
def note(fig,y,name,desc):
    fig.text(.714,y,name,weight='bold',size=11,color=sea)
    fig.text(.714,y-.042,desc,size=11,linespacing=1.5,va='top')
def dim(ax,l,r,y,title,col=grey):
    ax.annotate("",xy=(l,y),xytext=(r,y),arrowprops=dict(arrowstyle='<->',color=col,shrinkA=0,shrinkB=0,lw=.97))
    ax.text((l+r)/2,y+.055,title,ha='center',color=col,size=10)
import struct
from matplotlib.collections import PolyCollection
from scipy.spatial import ConvexHull
def project(name,plane,move):
    d=(b/'models'/(name+'.glb')).read_bytes()
    n=struct.unpack_from('<I',d,12)[0]
    meta=json.loads(d[20:20+n]);raw=d[28+n:]
    def array(id,N):
        a=meta['accessors'][id];v=meta['bufferViews'][a['bufferView']]
        assert 'byteStride'not in v
        return np.frombuffer(raw,{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*N,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,N)
    for node in meta['nodes']:
        if 'mesh'not in node:continue
        col=ochre if node['name'].startswith('Slew') else ink
        for p in meta['meshes'][node['mesh']]['primitives']:
            q=array(p['attributes']['POSITION'],3)[:,plane]+move
            idx=array(p['indices'],1).reshape(-1,3)
            yield q[idx],col
def shape(ax,key,plane,m):
    for q,c in project(key,plane,m):
        ax.add_collection(PolyCollection(q,edgecolors=c,linewidth=.11,facecolors=c,closed=True,rasterized=True))
fig=page('C L E A R A N C E   /    0 1','A separate way around the feet','Measured on the imported bounds of both guard boxes. A 1.80 m visitor uses a 0.60 m wide body envelope; the box under the crane is closed.')
ax=fig.add_axes([.045,.16,.638,.574]);ax.set_aspect('equal');ax.set_xlim(-5.84,5.84);ax.set_ylim(-5.08,3.75);ax.axis('off')
tile(ax,-5.40,-4.70,10.8,6.20,'#DEDCCA',grey,.93)
for a,c in fit['pedestrian']['boxes']:
    tile(ax,a[0],a[2],c[0]-a[0],c[2]-a[2],'#BCC1B4',grey,.85)
for p in fit['pedestrian']['paths']:
    a,c=p['start'],p['end']
    ax.plot([a[0],c[0]],[a[1],c[1]],color=sea,alpha=.29,lw=14,solid_capstyle='round')
    ax.annotate('',c,a,arrowprops=dict(arrowstyle='->',color=sea,lw=1.46,shrinkA=0,shrinkB=0))
for x,y in [(-2.21,-2.30),(-2.21,-3.40),(3.05,.50)]:ax.add_patch(M.Circle((x,y),.30,color=sea))
shape(ax,'QUA-05',[0,2],np.zeros(2));shape(ax,'QUA-10',[0,2],[4.1,.78])
# Parcel bounds are sampled, not an extrapolation beyond the animation.
for k in list(range(0,49,3))+list(range(97,146,3)):
    pose=fit['motion'][k]
    u=np.deg2rad(pose['yaw_deg']);co=np.cos(u);si=np.sin(u)
    box=np.array([[-.51,-.325],[-.51,.325],[.51,.325],[.51,-.325]])+[0,2.406]
    q=box@np.array([[co,-si],[si,co]])
    ax.add_patch(M.Polygon(q,ec=line,fc=gold,lw=.4,alpha=.16))
ax.plot([-5.4,5.4],[1.5,1.5],color=line,lw=1.3)
ax.text(-5.33,1.8,'+Z    OUTBOARD',weight='bold',color=line,size=10)
ax.text(-5.24,-4.52,'+X     ALONG THE RAIL',weight='bold',color=grey,size=10)
note(fig,.666,'01     CARGO','±26° slew. The test envelope stays\n147 mm outboard of the deck edge\nat its closest sampled pose.')
note(fig,.444,'02     SHORE SIDE','Two parallel routes leave 500 mm\nbetween passing bodies. The 1.10 m\nside gap leaves 250 mm per side.')
note(fig,.219,'03     MAST','Centre X 4.10, Z 0.78. No shared\nfooting or connecting rope assumed.')
save(fig,'Cargo-route','Plan at rest, +Z up. The amber fan shows sampled test parcel footprints, not a lifting zone or proof of operational safety. No B5 site layout is proposed.')
fig=page('P R O F I L E   /   0 2','The timber frame and its companion mast','Direct projection from both LOD0 exports in the initial pose. A loaded box appears here only as a grey inspection envelope.')
ax=fig.add_axes([.035,.134,.634,.64]);ax.set_aspect('equal');ax.set_xlim(-2.70,9.28);ax.set_ylim(-.55,9.6);ax.axis('off')
shape(ax,'QUA-05',[2,1],[0,0]);shape(ax,'QUA-10',[2,1],[7.,0])
tile(ax,-2.15,.59,3.65,.11,grey,grey,.5)
tile(ax,6.39,.59,1.22,.11,grey,grey,.5)
tile(ax,2.081,2.58,.65,.50,'#ABBDC2',grey,.83)
ax.plot([2.081,2.406,2.731],[3.08,3.86,3.08],color=grey,lw=1)
visitor(ax,-1.81,.70);visitor(ax,5.96,.70)
ax.plot([-2.32,8.40],[0,0],color=sea,ls='--',lw=.75)
ax.text(3.25,-.35,'DATUM    0',size=9,color=sea,ha='center')
ax.text(.60,8.29,'7.00 m',ha='center',color=ink,weight='bold')
ax.text(7.,9.08,'8.00 m',ha='center',color=ink,weight='bold')
note(fig,.672,'01     DECK DATUM','The common origin is local Y 0.00.\nBoth sets of feet land on +0.70 m.\nNo live elevations are modified.')
note(fig,.449,'02     SUSPENSION','The ring centre is at Y 3.983 m.\nThe box bottom is 1.88 m above\nthe deck, always off its edge.')
note(fig,.228,'03     SCALE ONLY','Side elevations at the same scale.\nThe mast is offset for comparison.')
save(fig,'Cargo-scale','Local Y up, Z runs to the right. Visitors are 1.80 m references. No actual water, loading rating, Unity movement or permanent construction is shown.')
