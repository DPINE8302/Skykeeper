"""Measured diagrams, no substitutions for 3D views or Unity."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as M
b=Path(__file__).resolve().parent.parent
data=json.loads((b/"qa/BRG-04.json").read_text());fit=json.loads((b/"qa/Fit.json").read_text())
ink='#142E44';sea='#167976';grey='#556C76';cream='#F9F3E6';ochre='#CAA061';line='#86501F';blue='#244788';gold='#CE973F';pine='#BD8C57';water='#A4DAD7'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink,'font.size':11})
def page(tag,title,blurb):
    fig=plt.figure(figsize=(14,8),facecolor=cream)
    fig.text(.052,.934,'W A T E R W O R K S   /   '+tag,color=sea,weight='bold',size=10);fig.text(.945,.934,'KAI  /  SK-34    •    R1',ha='right',weight='bold',size=10,color=sea)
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
A,B=fit['movement']['paths']
fig=page('M A I N T E N A N C E    /    0 1','Two readers can pass outside the channel','Section through the first depth scale. Grey = dry service strip on the fixture. Only the flume profile represents a shipped collider.')
ax=fig.add_axes([.051,.185,.626,.538]);ax.set_aspect('equal');ax.set_xlim(-1.9,4.05);ax.set_ylim(-.45,2.33);ax.axis('off')
collider=[(-1.5,0),(1.5,0),(1.5,1),(1.076,1),(1.076,.53),(.90,.40),(-.90,.40),(-1.076,.53),(-1.076,1),(-1.5,1)]
ax.add_patch(M.Polygon(collider,closed=True,ec=line,fc='#E5CCA3',lw=1.2))
tile(ax,1.53,-.094,2.2,.094,'#A6B6BD',grey,1)
tile(ax,-.884,.402,1.768,.448,'none',sea,1)
ax.text(0,.596,'OPEN',ha='center',color=sea,size=10,weight='bold')
ax.text(0,.16,'Y 0.40 m',ha='center',color=line)
for p in (A,B):visitor(ax,p['x'],0)
dim(ax,-1.5,1.5,1.58,'3.00 m')
dim(ax,-.90,.90,1.14,'1.80 m flat bed')
dim(ax,1.53,3.73,-.32,'2.20 m')
ax.plot([2.035,1.495],[1.60,.601848],lw=1.3,color=gold)
ax.scatter([2.035,1.495],[1.60,.601848],s=18,color=line)
ax.text(2.58,2.01,'1.80 × Ø 0.60 m',color=sea,ha='center',size=11)
note(fig,.674,'01     DEPTH SCALE','At eye Y 1.60 m, the view ray hits\nthe scale at X 1.495, Y 0.602 m.')
note(fig,.457,'02     DRY CLEARANCE',f"{A['min_body_gap']:.3f} m from the nearest body to\nthe assembly envelope. {B['to_reader_min_m']:.3f} m\nminimum between bodies.")
note(fig,.242,'03     TEST SECTION','Green box: a dry 1.768 × 0.448 m\nray grid, not a nominated water level.')
save(fig,'Bench-section','Section at Z 0.00  /  X to the right, Y up   •   Side-wall limits sampled on reimport; full profile shown from authored collision section. No controller or reach test.')
fig=page('J O I N T S    /    0 2','A four-metre run, then a flush sill','Local dry fixture. The two flumes are instances of one asset. Equal bearing elevations and unscaled transforms throughout.')
ax=fig.add_axes([.046,.145,.64,.583]);ax.set_aspect('equal');ax.set_xlim(-1.92,4.43);ax.set_ylim(-1.95,4.19);ax.axis('off')
tile(ax,-1.4,1.53,5.5,2.2,'#DEDFD9',grey)
for p in (A,B):
    z0,z1=p['z']
    ax.annotate("",xy=(z1,p['x']),xytext=(z0,p['x']),arrowprops=dict(arrowstyle='->',color=sea,shrinkA=1,shrinkB=1,lw=1.2))
    ax.add_patch(M.Circle((0,p['x']),.3,fc=sea,ec='none'))
    ax.text(.47,p['x']+.083,'X %.3f'%p['x'],size=10,color=sea)
for k,(_,_,z) in enumerate(fit['centres']):
    r=(1 if k<2 else .25)
    tile(ax,z-r,-1.5,2*r,3,'#E9D7B5')
    if k<2:
        tile(ax,z-r,-.90,2*r,1.8,cream,line,.5)
        ax.text(z,-.06,'BRG-04',ha='center',weight='bold',size=11,color=line)
    else:
        tile(ax,z+.074,-.90,.077,1.8,ochre,line,.65)
        ax.text(z-.085,0,'BRG-07',ha='center',va='center',rotation=90,weight='bold',size=10,color=line)
    ax.text(z,-1.82,'%.2f'% (r*2),size=10,color=line,ha='center')
for seam in fit['joints']:
    for socket in seam:
        x,y,z=socket['position'];ax.add_patch(M.Circle((z,x),.076,fc=sea,ec=cream,lw=1))
note(fig,.672,'01     MODULE PITCH','2.00 + 2.00 + 0.50 m. Green dots:\nrail and invert sockets coincide at\nZ 1.00 m and Z 3.00 m.')
note(fig,.441,'02     SURFACE CHECK','179 comparisons at each joint.\n1.1 mm max LOD0 delta at terminal;\nunder 0.001 mm on collision.')
note(fig,.214,'03     SERVICE STRIP','551 samples per line. Body centres\ntravel 5.5 m at two offsets.')
save(fig,'Bench-plan','Z increases to the right. X increases upwards. Independent service path extends beyond the framing as a dry reference only. No terrain or flow changes.')
