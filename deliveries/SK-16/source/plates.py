"""Measured diagrams, no substitutions for 3D views or Unity."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as M
b=Path(__file__).resolve().parent.parent
data=json.loads((b/'qa/AGR-12.json').read_text());dims=json.loads((b/'qa/Source.json').read_text());p=data['player']
ink='#142E44';sea='#167976';grey='#556C76';cream='#F9F3E6';ochre='#CAA061';line='#86501F';blue='#244788';gold='#CE973F';pine='#BD8C57';water='#A4DAD7'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink,'font.size':11})
def page(tag,title,blurb):
    fig=plt.figure(figsize=(14,8),facecolor=cream)
    fig.text(.052,.934,'L A N T E R N   /   '+tag,color=sea,weight='bold',size=10);fig.text(.945,.934,'KAI  /  SK-16    •    AGR-12',ha='right',weight='bold',size=10,color=sea)
    fig.text(.052,.85,title,size=27,family='DejaVu Serif');fig.text(.052,.79,blurb,color=grey,size=12)
    return fig
def save(fig,name,footer):
    fig.text(.052,.054,footer,color=grey,size=10)
    for ext in ('svg','png'):fig.savefig(b/f'renders/{name}.{ext}',dpi=112)
    plt.close(fig)
def tile(ax,x,y,w,h,c,stroke=line,l=1):
    ax.add_patch(M.Rectangle((x,y),w,h,color=None,ec=stroke,fc=c,lw=l))
fig=page('S L U I C E     /     0 1','Read the low mark before opening','Straight through the channel, each ray either passes or stops at the shutter. These are clear-area measurements, not simulated discharge.')
for j,(title,entry) in enumerate(zip(['01    CLOSED','02    HALF LIFT','03    OPEN'],[0,5,9])):
    t=data['LOD0']['samples'][entry]
    ax=fig.add_axes([.046+j*.307,.394,.278,.347])
    ax.set_aspect('equal');ax.set_xlim(-.734,.734);ax.set_ylim(-.005,1.496);ax.axis('off')
    tile(ax,-.5,.112,1,.50,water,'none');tile(ax,-.5,0,1,.112,line)
    tile(ax,-.64,1.253,1.28,.132,pine)
    for sign in (-1,1):
        x=.50 if sign>0 else -.67
        tile(ax,x,.0,.17,1.253,pine);tile(ax,x+.035,.25,.10,.91,blue,'none')
        tile(ax,x+.023,.306,.124,.02,gold,'none')
    z=.112+t['rise_m']
    tile(ax,-.026,.62,.052,.837,gold)
    for i in range(5):
        tile(ax,-.50,z+.1252*i,1,.1252,ochre)
    for x in (-.411,.344):tile(ax,x,z+.025,.067,.573,pine)
    tile(ax,-.066,z+.528,.132,.088,gold)
    if t['rise_m']>0:
        ax.text(0,.112+t['rise_m']/2,f"{t['rise_m']*1000:.0f} mm",ha='center',va='center',color=ink,weight='bold',size=10)
    else:ax.text(0,.031,'SEATED',ha='center',color=cream,size=8,weight='bold')
    x=.183+j*.307
    fig.text(x,.345,title,weight='bold',color=sea,ha='center',size=11)
    fig.text(x,.287,f"{abs(t['wheel_turns']):.0f} turns   /   {abs(t['aperture_m2']):.2f} m²",ha='center',size=18,family='DejaVu Serif')
    fig.text(x,.238,f"{t['pass_rays']} of 840 rays pass",ha='center',size=11,color=grey)
fig.text(.052,.134,'0 mm seated gap     /     97 mm side lap     /     2 mm guide space each face     /     15 mm headroom raised     /     8 mm to spindle tip',weight='bold',size=11)
save(fig,'AGR-12-flow','Dimensioned front cuts simplified from the edited assembly. 47,880 test rays over 19 poses per visual LOD. The dry side guides are not a liquid-tight seal.')
fig=page('S L U I C E     /     0 2','A dry place to stand','The test bank is separate from the gate. The use marker stays off the channel and clear of a passing player on the parallel path.')
ax=fig.add_axes([.055,.148,.45,.59]);ax.set_aspect('equal');ax.set_xlim(-2.6,1.37);ax.set_ylim(2.2,-2.18);ax.axis('off')
tile(ax,-2.4,-2.2,2.06,4.4,'#E0D3BA','none');tile(ax,-.50,-2.20,1,4.4,water,'none')
tile(ax,-.5,.225,.15,1.98,'#E0D3BA','none')
tile(ax,-1,-.225,2,.45,blue,ink)
ax.text(0,.063,'GATE',color=cream,weight='bold',ha='center',size=9)
ax.annotate('',(0,2.),(0,.45),arrowprops={'arrowstyle':'->','lw':2,'color':sea})
ax.text(.06,1.31,'Flow',color=sea,size=9)
x=p['route_X'];ax.plot([x,x],[-2,2],'--',lw=1,color=sea)
for cx,cz,c in [(x,-1.35,cream),(x,.60,cream),(x,1.68,cream),(-.7,.60,gold)]:
    ax.add_patch(M.Circle((cx,cz),.3,fc=c,ec=ink))
ax.annotate('',(-1.42,.60),(-1.,.60),arrowprops={'arrowstyle':'|-|','lw':1,'shrinkA':0,'shrinkB':0,'color':ink})
ax.text(-1.21,.25,'.42 m',size=9,ha='center')
ax.text(-.72,1.15,'Operator',size=10,ha='center',weight='bold')
ax.text(-1.72,-.57,'Aisle',size=10,ha='center',weight='bold')
fig.text(.52,.667,'SCALE  /  1.80 m HEIGHT   ×   0.60 m DIAMETER',weight='bold',color=sea,size=10)
for k,(value,label) in enumerate([('0.075 m','operator edge to static blocker'),('0.420 m','walker edge to operator and blocker, minimum'),('1.027 m','wheel above the local test apron'),('0.724 m','plan distance to rim; verify reach with actual rig')]):
    h=.58-k*.118
    fig.text(.52,h,value,size=20,family='DejaVu Serif');fig.text(.52,h-.038,label,size=11,color=grey)
save(fig,'AGR-12-route','Local plan, +Z down. 401 route samples at X −1.72 m. No world placement, water simulation, avatar interaction, NavMesh or engine test.')
