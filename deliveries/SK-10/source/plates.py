"""Make private scale + survey diagrams from measured JSON and read-only Atlas data."""
import numpy as np,math,sys,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import matplotlib.patches as mp
from matplotlib.colors import LinearSegmentedColormap
base=Path(__file__).resolve().parent.parent
qa=base/'qa'; png=base/'renders'
w=json.loads((qa/'Walk.json').read_text());a=w['actual'];c=w['capsule']
s=json.loads((qa/'B5-survey.json').read_text())
paper='#F6F2E8';ink='#193A40';sea='#0A767A';mild='#5A7170';sand='#DBAA66';oak='#9A5A33';dark='#662F16';teal='#84C7BA';alert='#B34B32'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'font.size':11,'svg.fonttype':'none','axes.edgecolor':mild,'xtick.color':mild,'ytick.color':mild})
def page(mark,title,desc):
    f=plt.figure(figsize=(14,8),facecolor=paper)
    f.text(.055,.935,'B E L L W A K E    /    '+mark,fontsize=10,weight='bold',color=sea)
    f.text(.945,.935,'KAI     •     SK-10     /     QUA-04',fontsize=10,weight='bold',color=sea,ha='right')
    f.text(.055,.852,title,size=28,family='DejaVu Serif',weight='normal')
    f.text(.055,.797,desc,size=12,color=mild)
    return f
def save(f,label,foot):
    f.text(.055,.047,foot,color=mild,size=10)
    for ext in ['.png','.svg']:f.savefig(png/(label+ext),dpi=116)
    plt.close(f)
f=page('01     •     S H O R E    /    S E C T I O N','Four metres to the next landing','The 5% grade starts at the pier. The fixed ramp gains 200 mm; its upper socket still sits 1.10 m below the nominal B5 anchor.')
ax=f.add_axes([.055,.17,.64,.565]);ax.set_aspect('equal');ax.set_xlim(-1.58,4.38);ax.set_ylim(-.11,2.92);ax.axis('off')
ax.add_patch(mp.Rectangle((-1.58,-.08),5.96,.08,color='#ACCFCB'))
ax.axhline(0,color=sea,lw=1)
ax.text(-1.55,.064,'Lake   364.00',size=10,color=sea)
ax.add_patch(mp.Rectangle((-1.5,.4),1.5,.30,fc=oak,ec=dark))
ax.add_patch(mp.Rectangle((-1.5,.62),1.5,.08,fc=sand,ec=dark))
for x in [-1.5,-.587,-.413]:ax.plot([x,x],[.4,.62],c=dark,lw=.8)
ax.add_patch(mp.Polygon([(0,.54),(4,.74),(4,.9),(0,.70)],fc=oak,ec=dark))
for i in range(16):
    x=i/4;z=.7+.05*x
    ax.add_patch(mp.Polygon([(x,z-.06),(x+.25,z-.0475),(x+.25,z+.0125),(x,z)],fc=sand,ec=dark,lw=.6))
for x in [-.91,.45,1.85,3.48]:
    y=a['low']+max(x,0)*a['grade_percent']*.01
    ax.add_patch(mp.FancyBboxPatch((x-.30,y),.60,1.8,boxstyle='round,pad=0,rounding_size=.30',ec=sea,lw=1.4,fc='#C7E7DE' if x==1.85 else paper))
    ax.plot([x]*21,y+.3+np.arange(21)*.06,'.',c=sea,ms=3)
ax.text(-1.5,.285,'QUA-01    364.70',weight='bold',size=9)
ax.annotate('',(4,.31),(0,.31),arrowprops={'arrowstyle':'|-|','shrinkA':0,'shrinkB':0,'color':ink})
ax.text(2,.10,'4.00 m  /  2.86°',ha='center',weight='bold',size=10)
ax.text(4,.445,'364.90   HIGH',color=oak,weight='bold',size=9,ha='right')
ax.plot([4,4],[.32,.90],ls=':',lw=1,c=oak)
ax.text(-.91,2.62,'1.80 × 0.60 m',ha='center',size=10,weight='bold')
ax.text(1.85,2.72,'21 centres per sample',ha='center',size=10,weight='bold')
f.text(.72,.684,'STATIC FIT   /   IMPORTED GLB',size=10,weight='bold',color=sea)
for i,(value,label) in enumerate([(f"{a['collider_rays']:,}",'surface samples across 17 lanes'),(f"{c['distance_probes']:,}",'visual + collision distance probes'),('1.70 m','clear width between toe rails'),('0.03 m','edge reserve on outer test lanes')]):
    h=.596-i*.119
    f.text(.72,h,value,fontsize=22,family='DejaVu Serif')
    f.text(.72,h-.039,label,color=mild,size=10)
save(f,'B5-scale','Measured grade; construction diagram simplified. Static nominal capsules, not a controller. No surveyed landing, live approach or engine test.')
# Relief - local area only, colours refer to estimated elevations rather than definitive shoreline.
r=Path(sys.argv[1]);H=np.fromfile(r/'Relief.raw','<u2').reshape(1025,1025)*(1600./65535)
xs=np.arange(1025)*8.-4096+2864;zs=np.arange(1025)*4.5-2304-568
keepX=np.abs(xs)<70;keepZ=np.abs(zs)<70
X,Z=xs[keepX],zs[keepZ];T=H[keepZ,:][:,keepX]
f=page('02     •     B 5    /    G R I D','The shore lies beyond the ramp','The orange line is only a test direction. The blue point holds the pier at B5; the nearest grid estimate at ramp height lies to the northwest.')
ax=f.add_axes([.035,.146,.448,.592]);ax.set_aspect('equal')
cm=LinearSegmentedColormap.from_list('B5',[(0,'#124858'),(.44,'#216D7E'),(.70,'#71B7B7'),(.71,'#E7CC93'),(.96,'#98AD7E'),(1,'#74885F')])
ax.contourf(X,Z,T,levels=np.linspace(342,373,82),cmap=cm,extend='both')
ax.scatter(*np.meshgrid(X,Z),s=2,c='white',alpha=.28)
cs=ax.contour(X,Z,T,levels=[350,355,360.4,364,366,370],colors=[paper],linewidths=[.6,.65,1,1.6,1,.6],alpha=.89)
ax.clabel(cs,fmt='%g',fontsize=8,inline=True)
ax.set_xlim(-43,43);ax.set_ylim(-34,42);ax.set_xticks([-40,-20,0,20,40]);ax.set_yticks([-30,-15,0,15,30])
ax.tick_params(labelsize=9);ax.set_xlabel('East of B5  /  m',fontsize=9,color=mild);ax.set_ylabel('North of B5  /  m',fontsize=9,color=mild)
best=s['lines'][-1];b=math.radians(best['bearing_deg']);d=best['first_at_or_above_m']['364.9']
def ray(b,d,color,width,style='-'):
    x,z=math.sin(b)*d,math.cos(b)*d
    ax.plot([0,x],[0,z],c=color,ls=style,lw=width)
    return x,z
bx,bz=ray(math.radians(s['lines'][0]['bearing_deg']),31,paper,1.75,'--')
ax.text(bx+1,bz-3.4,'B1 direct',color=paper,weight='bold',size=9)
x,z=ray(b,d,'#A7391F',3);ray(b,5.5,ink,5)
ax.scatter(x,z,s=70,c=alert,edgecolors=paper,zorder=8)
ax.text(x+2,z+2,f'{d:.2f} m',color=ink,weight='bold',size=10,bbox={'fc':paper,'ec':'none','pad':3})
ax.scatter(0,0,s=74,c=ink,edgecolors=paper,zorder=8);ax.text(2,-3,'B5',size=10,weight='bold',color='white')
ax.text(36,34,'N ↑',size=12,color=ink,weight='bold')
f.text(.51,.673,'TEST HEADING     /     TO RELIEF Y364.90',size=10,weight='bold',color=sea)
for i,(name,q) in enumerate(zip(['B1 direct','B3 direct','Due north','NW scan minimum'],s['lines'])):
    y=.610-.055*i;dist=q['first_at_or_above_m']['364.9']
    f.text(.51,y,name,fontsize=12)
    f.text(.745,y,f"{q['bearing_deg']:.1f}°",size=12,ha='right',color=mild)
    f.text(.926,y,'No hit ≤80 m' if dist is None else f'{dist:.2f} m',ha='right',size=12,weight='bold')
f.text(.51,.345,'28.25 m horizontal shortfall',family='DejaVu Serif',size=19,color=alert)
f.text(.51,.290,'A 1.50 m half-bay plus a 4.00 m ramp reaches only 5.50 m.',size=11,color=ink)
f.text(.51,.235,'At 322°, the 32 post centres are still 4.32–5.42 m above',size=11)
f.text(.51,.199,'the estimated bed. Re-survey the approach before siting.',size=11)
save(f,'B5-survey','Atlas Relief.raw · 8 × 4.5 m grid · 360 bearings sampled at 0.25 m; bilinear estimates only. No terrain, landing or foundation changes.')
