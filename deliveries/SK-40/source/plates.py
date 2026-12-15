"""Measured diagrams, no substitutions for 3D views or Unity."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as M
b=Path(__file__).resolve().parent.parent
data=json.loads((b/"qa/BRG-11.json").read_text());fit=json.loads((b/"qa/Fit.json").read_text())
ink='#142E44';sea='#167976';grey='#556C76';cream='#F9F3E6';ochre='#CAA061';line='#86501F';blue='#244788';gold='#CE973F';pine='#BD8C57';water='#A4DAD7'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink,'font.size':11})
def page(tag,title,blurb):
    fig=plt.figure(figsize=(14,8),facecolor=cream)
    fig.text(.052,.934,'W A T E R W O R K S   /   '+tag,color=sea,weight='bold',size=10);fig.text(.945,.934,'KAI  /  SK-40    •    R1',ha='right',weight='bold',size=10,color=sea)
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
A,B=fit['service']['paths']
report=fit['levels']['LOD0']
fig=page('S P I L L    /    0 1','The crest rises 80 mm above the approach','Long section at X 0.00 m from 121 reimported LOD0 upper-surface samples. The shoulder bears at either side, out of this section.')
ax=fig.add_axes([.056,.176,.620,.537]);ax.set_aspect('equal');ax.set_xlim(-.524,.516);ax.set_ylim(.014,.657);ax.axis('off')
profile=np.array(data['LOD0']['lip_probe']['median_line'])+.12
z=np.linspace(-.2999,.2999,len(profile))
ax.fill([-.30,.30,.30,*z[::-1]],[.12,.12,.31,*profile[::-1]],color='#E1CBA1',ec=line,lw=.8)
# Collision volume below the visual surface, not a solid fill or calculated foundation.
ax.plot(z,profile,color=sea,lw=2.8)
ax.plot([-.078,-.016],[.48,.48],color=gold,lw=5)
tile(ax,-.50,.12,.20,.28,'#CECEBC',grey)
ax.text(-.398,.214,'SILL',ha='center',color=grey,weight='bold')
ax.text(-.016,.213,'COLLISION',ha='center',color=line,weight='bold')
for x,y,name in [(-.39,.4,'0.400 m'),(-.045,.480,'0.480 m'),(.30,.310,'0.310 m')]:
    ax.plot([x,x],[y,y+.048],color=grey,lw=.8)
    ax.text(x,y+.059,name,ha='center',weight='bold',size=10)
ax.plot([-.31,.07],[.40,.40],ls='--',color=grey,lw=.85)
ax.annotate('',(-.205,.48),(-.205,.40),arrowprops=dict(arrowstyle='<->',color=line,shrinkA=0,shrinkB=0))
ax.text(-.230,.507,'80 mm',color=line,ha='center',size=10)
ax.annotate('',(.352,.133),(.352,.302),arrowprops=dict(arrowstyle='->',color=sea,lw=1.6))
ax.text(.374,.215,'OPEN',va='center',color=sea,weight='bold',size=10)
ax.annotate('',(.30,.042),(-.30,.042),arrowprops=dict(arrowstyle='<->',color=grey,shrinkA=0,shrinkB=0,lw=1))
ax.text(0,.063,'0.60 m',ha='center',size=10,color=grey)
note(fig,.67,'01     INLET','A 120 mm dry seat raises the lip.\n178 probes across BRG-07 and the\nlip differ by at most 0.95 mm.')
note(fig,.444,'02     CROWN','1,001 straight lines below the crest\ncontact stone or metal. 728 above\npass over it, in a 1.77 m band.')
note(fig,.217,'03     RELEASE','819 lines immediately beyond the\nnose fall clear. No flow simulation.')
save(fig,'Reach-section','Long section, +Z right, +Y up. Tan fill indicates the centre collision envelope. Teal and brass show the visual surface. No water elevation is specified.')
fig=page('M A I N T E N A N C E    /    0 2','The repair strap stays on the dry side','Cross section through the second pair of liners at Z +1.00 m. The assembly is symmetric across X 0; only the east bank has a test path.')
ax=fig.add_axes([.053,.189,.626,.536]);ax.set_aspect('equal');ax.set_xlim(-2.14,4.27);ax.set_ylim(-.52,2.44);ax.axis('off')
tile(ax,1.83,-.094,2.20,.094,'#A6B6BD',grey)
for x in [-1.80,1.5]:
    tile(ax,x,0,.30,1.50,'#E1CBA1')
    tile(ax,x,1.373,.30,.127,'#E9DFCA')
    tile(ax,x,.0,.30,.53,'#C7BC9A')
for p in (A,B):visitor(ax,p['x'],0)
dim(ax,-1.50,1.50,.695,'3.00 m clear at base')
dim(ax,1.83,4.03,-.34,'2.20 m')
ax.plot([2.335,1.799],[1.60,.84],lw=1.5,color=gold)
ax.scatter([2.335,1.799],[1.60,.84],s=16,color=line)
ax.text(2.84,2.018,'1.80 × Ø 0.60 m',color=sea,ha='center',size=11)
ax.text(0,1.855,'BRG-12  /  +Z faces inward on each side',color=line,ha='center',size=10)
ax.plot([-1.96,4.03],[0,0],color=grey,lw=.85)
note(fig,.67,'01     LINER SEAM','3 m pitch. 251 paired wet-face\nmeasurements agree, including the\nrecut ends of the coping.')
note(fig,.444,'02     SERVICE STRIP','651 samples per path, with 235 mm\nminimum assembly clearance. Allow\n425 mm between body envelopes.')
note(fig,.217,'03     REPAIR POINT','The ray from a 1.60 m eye finds\nthe bronze stay at Y 0.84 m.')
save(fig,'Reach-service','Section at Z 1.00  /  X to the right, Y up. Diagram shows the wall envelope and a separate dry test strip. No terrain, path or runtime controller supplied.')
