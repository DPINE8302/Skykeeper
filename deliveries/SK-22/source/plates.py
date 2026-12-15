"""Measured diagrams, no substitutions for 3D views or Unity."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as M
b=Path(__file__).resolve().parent.parent
data=json.loads((b/"qa/AGR-10.json").read_text());fit=json.loads((b/"qa/Fit.json").read_text())
ink='#142E44';sea='#167976';grey='#556C76';cream='#F9F3E6';ochre='#CAA061';line='#86501F';blue='#244788';gold='#CE973F';pine='#BD8C57';water='#A4DAD7'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink,'font.size':11})
def page(tag,title,blurb):
    fig=plt.figure(figsize=(14,8),facecolor=cream)
    fig.text(.052,.934,'L A N T E R N   /   '+tag,color=sea,weight='bold',size=10);fig.text(.945,.934,'KAI  /  SK-22    •    L1',ha='right',weight='bold',size=10,color=sea)
    fig.text(.052,.85,title,size=27,family='DejaVu Serif');fig.text(.052,.79,blurb,color=grey,size=12)
    return fig
def save(fig,name,footer):
    fig.text(.052,.054,footer,color=grey,size=10)
    for ext in ('svg','png'):fig.savefig(b/f'renders/{name}.{ext}',dpi=112)
    plt.close(fig)
def tile(ax,x,y,w,h,c,stroke=line,l=1):
    ax.add_patch(M.Rectangle((x,y),w,h,color=None,ec=stroke,fc=c,lw=l))
fig=page('O R C H A R D     /     0 1','A clear line through the orchard','Four linked hurdles frame a 2.40 m opening. The trough runs parallel to the lower lane, leaving the narrow service path behind it open.')
ax=fig.add_axes([.048,.346,.892,.391]);ax.set_aspect('equal');ax.set_xlim(-7.6,7.6);ax.set_ylim(3.84,-1.63);ax.axis('off')
tile(ax,-7.6,-1.69,15.2,5.55,'#EAEDDA','none')
tile(ax,-1.065,-1.69,2.13,5.55,'#E9D7B2','none')
for i in (-1,1):
    for y,h in [(.71,.56),(3.,1.2)]:tile(ax,1.05 if i>0 else -7.6,y-h/2,6.55,h,'#E9D7B2','none')
for i,(a,bounds) in enumerate(fit['colliders']):
    x,y=a[0],a[2];w,h=bounds[0]-x,bounds[2]-y
    tile(ax,x,y,w,h,ochre,line,1.25)
    if i<4:
        for dx in [.093,w-.093]:tile(ax,x+dx-.082,y-.054,.164,.208,blue,ink,.6)
        ax.text(x+w/2,-.35,'BAY    0'+str(i+1),ha='center',color=grey,size=9,weight='bold')
    else:
        ax.text(x+w*.45,y+.455,'AGR-10',ha='center',color=ink,size=9,weight='bold')
        tile(ax,x+1.8,y+.28,.2,.14,sea,'none')
        ax.text(x+2.3,y+.43,'DRY OUTFALL',ha='left',size=8,color=sea)
for x in [-.6,.0,.6]:ax.annotate('',(x,-1.373),(x,3.4),arrowprops={'arrowstyle':'->','lw':1.5,'color':sea})
for y in [.71,3.]:
    ax.annotate('',(4.98,y),(0,y),arrowprops={'arrowstyle':'->','lw':1.5,'color':sea})
    ax.add_patch(M.Circle((1.74,y),.3,fc='#A1CEB1',ec=sea,lw=1.6))
    ax.text(5.17,y+.09,'SERVICE' if y<1 else 'FRONT',size=8,color=sea,weight='bold')
ax.add_patch(M.Circle((-.60,0),.3,fc='#A1CEB1',ec=sea,lw=1.6))
for j,(kind,label) in enumerate([('through','Threshold'),('service','Service path'),('front','Front path')]):
    x=.068+j*.307;q=fit['walks'][kind]
    fig.text(x,.306,label,size=14,color=sea,weight='bold')
    fig.text(x,.233,str(int(q['continuous_lower_bound_m']*1e3))+' mm clear',size=21,family='DejaVu Serif')
    fig.text(x,.18,f"{q['samples']:,} samples    •    {q['maximum_step_m']*1000:.1f} mm steps",size=10,color=grey)
fig.text(.052,.114,'Upright 0.60 × 1.80 m visitor. Minimum gaps above include half-step deductions; boxes conservatively block full height.',size=11,weight='bold')
save(fig,'Lane-plan','Fitted to a dry +2% planar jig, not a Unity test. Projected opening after conservative box rotation: 2.3795 m. Dimensions use glTF X, Z metres.')
fig=page('O R C H A R D     /     0 2','The last drop leaves the trough','The V bed leads into a narrow brass outlet. Even when +X climbs by 2%, the measured run from the inlet mark still drops 115 mm.')
ax=fig.add_axes([.05,.362,.58,.338]);ax.set_xlim(-1.09,1.10);ax.set_ylim(-.054,.70);ax.set_aspect('equal');ax.axis('off')
tile(ax,-1,.245,.072,.355,pine)
tile(ax,.728,.273,.066,.327,pine)
for l,r,t,c in [(-.956,.794,.054,pine),(.794,1.,.035,gold)]:
    z=lambda a:.24-.08*a
    ax.fill([l,r,r,l],[z(l),z(r),z(r)-t,z(l)-t],facecolor=c,edgecolor=line)
for x in [-.619,.523]:
    tile(ax,x-.073,0,.146,.091,line)
    tile(ax,x-.061,.091,.122,z(x)-.145,pine)
ax.plot([-.923,.722],[.58,.58],lw=2,color=grey,ls='dotted')
for h in [.008,.027,.052]:
    ax.plot([.653,1.033],[z(.653)+h,z(1.033)+h],lw=1,color=sea)
ax.annotate('',(.624,z(.624)+.033),(-.90,z(-.9)+.033),arrowprops={'arrowstyle':'->','color':sea,'lw':2})
ax.text(-.895,.458,'80 mm / m     +X',size=11,color=sea,weight='bold')
ax.text(.674,.376,'SLOT',size=8,rotation=90,color=ink,ha='right')
ax.plot([-1.03,1.04],[0,0],color=grey,lw=1)
ax.text(-1,.654,'LONG SECTION   /   LEVEL DATUM',color=grey,weight='bold',size=9)
ax=fig.add_axes([.662,.344,.283,.383]);ax.axis('off');ax.set_aspect('equal');ax.set_xlim(-.4,.4);ax.set_ylim(-.01,.694)
for side in [-1,1]:
    a=.267*side
    ax.fill([0,a,a,0],[.24,.24+.19*.267,.24+.19*.267-.054,.186],color=pine,ec=line)
    tile(ax,.25 if side>0 else -.315,.247,.065,.328,pine)
    tile(ax,.248 if side>0 else -.35,.564,.102,.036,ochre)
    ax.annotate('',(.018*side,.278),(.226*side,.318),arrowprops={'arrowstyle':'->','color':sea,'lw':1.5})
ax.text(0,.651,'V SECTION   /   X = 0',color=grey,weight='bold',size=9,ha='center')
ax.text(0,.413,'19% to centre',color=sea,weight='bold',size=10,ha='center')
fig.text(.052,.277,'5,308 floor readings    /    2,998 bank contacts    /    119 clear lines per LOD',family='DejaVu Serif',size=19)
fig.text(.052,.199,'128 mm clear slot     •     273 mm lintel above foot     •     160 mm outfall lip     •     three tiers tested',size=11,weight='bold',color=sea)
fig.text(.052,.134,'The overlays show measured passage lines. No stopping plug, fill state or water volume is included.',size=11)
save(fig,'Lane-drain','Simplified sections from AGR-10. Crosswise bed: 190 mm/m. Centreline fall on the +2% jig: 0.60 mm per 10 mm local run. This is not a hydraulic seal test.')
# Scale only, using the actual untransformed production primitive, not hand-drawn prop proxies.
import struct
from matplotlib.collections import PolyCollection
def profile(id):
    d=(b/'models'/(id+'.glb')).read_bytes();size=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+size]);raw=d[28+size:]
    assert all('rotation' not in node and 'matrix' not in node and 'scale' not in node for node in g['nodes'])
    def accessor(i,n):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];assert 'byteStride' not in v
        return np.frombuffer(raw,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,n))
    prim=g['meshes'][0]['primitives'][0]
    points=accessor(prim['attributes']['POSITION'],3)
    return points[accessor(prim['indices'],1).reshape(-1,3),:2]
fig=page('O R C H A R D     /     0 3','Shoulder, waist and knee','An upright 1.80 m visitor beside each imported mesh. Silhouettes use the actual near-tier triangles on the same level datum.')
ax=fig.add_axes([.049,.244,.9,.507]);ax.set_aspect('equal');ax.set_xlim(-.6,6.95);ax.set_ylim(-.21,2.1);ax.axis('off')
for y in [0,.6,1.,1.6,1.8]:
    ax.plot([-.09,6.78],[y,y],color='#AEC5BD' if y else grey,ls=':' if y else '-',lw=1.1)
    ax.text(-.17,y,f'{y:.1f} m',size=9,va='center',ha='right',color=grey)
for id,x in [('AGR-09',1.66),('AGR-10',5.645)]:
    p=profile(id);p[:,:,0]+=x
    ax.add_collection(PolyCollection(p,facecolors=ink,edgecolors=ink,lw=.11,antialiaseds=False))
    ax.text(x,-.147,id,ha='center',size=10,weight='bold',color=sea)
# Technical silhouette, exactly 1.8 m with a 600 mm movement envelope.
px=3.863
def path(points):ax.add_patch(M.Polygon(np.asarray(points)+[px,0],closed=True,fc=sea,ec='none'))
half=[(0,1.63),(.063,1.63),(.071,1.56),(.199,1.506),(.235,1.399),(.272,1.18),(.293,.947),(.256,.894),(.227,.919),(.211,1.076),(.15,1.301),(.136,1.125),(.17,.965),(.145,.61),(.162,.486),(.168,.236),(.139,.088),(.19,.058),(.19,0),(.064,0),(.058,.243),(.05,.46),(.016,.765),(0,.844)]
path(half+[(-x,z)for x,z in reversed(half)])
ax.add_patch(M.Ellipse((px,1.68),.192,.24,fc=sea,ec='none'))
ax.add_patch(M.Rectangle((px-.3,0),.60,1.8,fill=False,lw=.85,ec=sea,ls='--'))
ax.text(px,-.147,'SCALE',size=10,ha='center',weight='bold',color=sea)
ax.text(5.624,1.657,'VISITOR CAMERA   /   1.60 m',ha='center',color=grey,size=9)
fig.text(.052,.175,'Fence hurdle      3.00 × 1.00 × 0.10 m',size=16,family='DejaVu Serif')
fig.text(.566,.175,'Field trough      2.00 × 0.60 × 0.70 m',size=16,family='DejaVu Serif')
save(fig,'Lane-scale','Static reference only. Dimensions X × Y × Z. The central figure and 600 mm envelope are measuring guides, not exported assets.')
