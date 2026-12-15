"""Measured diagrams, no substitutions for 3D views or Unity."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as M
b=Path(__file__).resolve().parent.parent
data=json.loads((b/"qa/BRG-06.json").read_text());fit=json.loads((b/"qa/Fit.json").read_text())
ink='#142E44';sea='#167976';grey='#556C76';cream='#F9F3E6';ochre='#CAA061';line='#86501F';blue='#244788';gold='#CE973F';pine='#BD8C57';water='#A4DAD7'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink,'font.size':11})
def page(tag,title,blurb):
    fig=plt.figure(figsize=(14,8),facecolor=cream)
    fig.text(.052,.934,'W A T E R W O R K S   /   '+tag,color=sea,weight='bold',size=10);fig.text(.945,.934,'KAI  /  SK-28    •    R1',ha='right',weight='bold',size=10,color=sea)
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
fig=page('S P A N    /    0 1','Nineteen segments form the arch','The inner curve comes from rays cast into the reimported barrel. Three deck panels sit at Y 3.00 m, with an unbroken walk plane at Y 3.40 m.')
ax=fig.add_axes([.039,.197,.68,.54]);ax.set_aspect('equal');ax.set_xlim(-5.8,5.8);ax.set_ylim(-.57,5.55);ax.axis('off')
section=np.asarray(fit['arc_x_visual_collider'])
tile(ax,-5.65,.017,11.3,.113,'#AED5CC','none')
for s in (-1,1):
    tile(ax,-5.65 if s<0 else 4.5,0,1.15,3.4,'#DFD5C2',grey,.7)
    tile(ax,-4.5 if s<0 else 2.96,0,1.54,.35,ochre)
    ax.plot([s*4.50,s*4.5],[3.4,4.1],ls='--',color=grey,lw=.9)
    ax.text(s*4.5,4.23,'W' if s<0 else 'E',color=sea,ha='center',size=10,weight='bold')
ax.fill([-4.5,-4.5,-2.96,*section[:,0],2.96,4.5,4.5],[3.,.35,.35,*section[:,1],.35,.35,3.],color='#E3CFAC',ec=line,lw=.8)
for i in range(19):
    def r(j,t):
        a=np.pi*j/19;return ((2.96+t)*np.cos(a),.35+(2.19+t)*np.sin(a))
    ax.add_patch(M.Polygon([r(i,0),r(i+1,0),r(i+1,.34),r(i,.34)],closed=True,fc=blue if i!=9 else gold,ec=cream,lw=.67))
for x,y,z in fit['deck_origins']:
    tile(ax,x-1.5,y+.093,3,.307,ochre)
    for dx in (-1.365,0,1.365):
        tile(ax,x+dx-.135,3,.27,.093,sea,sea,.7)
    for dx in (-1.09,1.09):
        ax.annotate('',(x+dx,3.427),(x+dx,3.786),arrowprops=dict(arrowstyle='-|>',color=grey,lw=1))
    ax.text(x,3.631,f'{x:+.0f} m',ha='center',weight='bold',size=9)
visitor(ax,-1.72,3.4)
ax.text(-1.16,4.8,'1.80 m',color=sea,weight='bold',size=9)
ax.annotate('',(0,.014),(0,2.51),arrowprops=dict(arrowstyle='<->',color=grey,lw=.9))
ax.text(.135,1.21,'2.533 m',color=grey,size=9,weight='bold')
ax.annotate('',(-2.96,-.19),(2.96,-.19),arrowprops=dict(arrowstyle='<->',color=grey,lw=.9))
ax.text(0,-.398,'5.92 m   /   clear at springing',color=grey,size=8,ha='center')
for j,(label,value,blurb)in enumerate([('BEARING STRIPS','9 seats','1,449 contact probes'),('OPENING','5,980 clear','540 positive pier stops'),('CROWN','2.533 m','Above the foot datum')]):
    y=.675-.175*j;fig.text(.724,y,label,weight='bold',size=9,color=sea);fig.text(.724,y-.06,value,family='DejaVu Serif',size=19);fig.text(.724,y-.101,blurb,size=10,color=grey)
fig.text(.052,.128,'Use the simplified static opening mesh. Convex conversion would close the arch.',size=11,weight='bold')
save(fig,'Span-load','The blue plane in the local render is a 0.13 m visual datum only. This measured fit is neither a structural certification nor a survey of the real R1 site.')
fig=page('S P A N    /    0 2','A continuous three-panel walk','Three test lines run from X −6 to +6 m on level temporary banks. Each checks the centre and eight points on a 0.60 m footprint.')
ax=fig.add_axes([.057,.377,.886,.382]);ax.axis('off');ax.set_aspect('equal');ax.set_xlim(-6.35,6.35);ax.set_ylim(1.94,-1.94)
tile(ax,-6.18,-1.8,12.36,3.6,'#DCDACF',grey,.75)
for i in range(3):
    x=-4.5+3*i;tile(ax,x,-1.5,3,3,'#EFE3C7',ink,1.)
    for s in [-1,1]:tile(ax,x,s*1.162-.085,3,.17,blue,'none')
    ax.add_patch(M.Polygon([(x+1.5-d,z)for d,z in [(.5,0),(0,.5),(-.5,0),(0,-.5)]],closed=True,ec=gold,fc='#CEB37B',lw=.75))
for t in fit['path']:
    z=t['z'];ax.annotate('',(6.,z),(-6.,z),arrowprops=dict(arrowstyle='->',color=sea,lw=1.55))
    for x in [-4.50,-1.50,1.50,4.50]:ax.add_patch(M.Circle((x,z),.30,ec=sea,fc='#A4D4BD',lw=1.4))
for s in [-1,1]:ax.text(s*5.35,-1.34,'BANK',color=grey,weight='bold',size=8,ha='center')
for i,(title,value,caption)in enumerate([('LIGHT STEP','0.000 m','Measured walk-box height mismatch'),('THREE LINES','10,827 points','1,203 stations including test banks'),('OUTER PASS','0.34 m','Minimum lateral edge reserve')]):
    x=.052+.308*i;fig.text(x,.319,title,size=9,color=sea,weight='bold');fig.text(x,.251,value,size=19,family='DejaVu Serif');fig.text(x,.2,caption,size=10,color=grey)
fig.text(.052,.129,'3.6 m/s reference  /  120 Hz samples  /  3.33 s crossing  /  no edge guards supplied',size=11,weight='bold')
save(fig,'Span-walk','The visitor clip follows the centre line; the side lines are geometry probes only. CORE must validate edge handling and the Unity controller before placement.')
