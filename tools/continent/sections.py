"""Read the live post-Fracture data. Survey sections, ground clearance and camera fit."""
import sys,json,math,csv,argparse
from pathlib import Path
from itertools import accumulate
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
from matplotlib import patheffects
sys.path.insert(0,'terrain')
from courses import trunk,mill,falls

root=Path('Unity/Assets/StreamingAssets/Continent')
base=Path('terrain')
data=json.load(open(root/'world.json'))
places={e['id']:e for e in data['buildings']}
sites={e['id']:list(e['p'].values())for e in data['sites']}
land=np.fromfile(base/'Land.u8','u1').reshape(2049,-1)>0
survey=np.fromfile(base/'Relief.raw','<u2').reshape(2049,-1)*(1600/65535)
surface=np.fromfile(root/'relief.f32','<f4').reshape(2049,-1)*1600
stage=np.fromfile(base/'Water.raw','<u2').reshape(2049,-1)*(1600/65535)
paths=json.load(open(root/'links.json'))['paths']
ranges={'main':trunk,'mill':mill,'rift':falls}
def read(points,h=surface):
    x,z=np.array(points).T
    return map_coordinates(h,[(z+2304)/2.25,(x+4096)/4],order=1)
def cut(points):
    a=np.array(points);s=np.cumsum(np.r_[0,np.linalg.norm(np.diff(a,axis=0),axis=1)])
    along=np.linspace(0,s[-1],round(s[-1]/2)+1)
    p=np.column_stack([np.interp(along,s,v)for v in a.T])
    return along,p
def sight(source,destination,label):
    d,p=cut([source[::2],destination[::2]])
    clear=source[1]+(destination[1]-source[1])*d/d[-1]-read(p)
    print(f'{label:20s} sight {d[-1]:.0f}m, min {clear.min():.1f}m at {p[clear.argmin()].round()}, blocked {(clear<0).sum()*2}m')
    return d,p,clear
def contour(out):
    fig,ax=plt.subplots(figsize=(15,9),facecolor='#f5f1e8')
    fig.subplots_adjust(top=.89,bottom=.085,right=.976,left=.055)
    fig.text(.055,.93,'Skykeeper    /    The Divide',fontfamily='serif',fontsize=24,color='#152c35')
    fig.text(.978,.93,'POST-FRACTURE   •   SURFACE RELIEF AND WATERWORKS',fontsize=10,color='#386363',ha='right')
    ramp=LinearSegmentedColormap.from_list('divide',['#8c8964','#beba75','#aeb564','#688f57','#33604c','#998659','#978b65','#998171','#999dae','#adbccc','#e4edf5','#fffdf4'])
    h=gaussian_filter(surface,.95)
    dz,dx=np.gradient(h,2.25,4)
    shade=(.59-.51*dz+.61*dx)/np.sqrt(1+dx**2+dz**2)
    rgb=ramp(np.clip(h/1350,0,1))[:,:,:3]
    rgb*=.762+.433*shade[:,:,None]
    rgb[~land]=[.837,.88,.889]
    rgb[(stage>h)&land]=[.052,.395,.47]
    ax.imshow(np.clip(rgb[::-1],0,1),extent=(-4096,4096,-2304,2304))
    x=np.arange(2049)*4-4096;z=np.arange(2049)*2.25-2304
    ax.contour(x[::3],z[::3],np.where(land,surface,np.nan)[::3,::3],levels=np.arange(200,1560,100),colors=['#264342'],alpha=.32,linewidths=.4)
    for path in paths:
        a=np.array([list(p.values())for p in path['points']])
        if len(a):ax.plot(a[:,0],a[:,2],lw=.88,c='#fff3b1',alpha=.79)
    for ident,points in ranges.items():
        a=np.array(points);ax.plot(a[:,0],a[:,1],lw=1.17,c='#99f3fa')
    for name in ['Sill','Breath']:
        p=np.fromfile(root/(name+'.rill'),'<f4',offset=4).reshape(-1,4);ax.plot(p[:,0],p[:,2],lw=1.2,c='#65e7ff')
    for k in ['L1','L2','L3','L4','L5','B3','C4','C5','S2','S4','M3','M5','R3','R4','R6','K1','K4']:
        a,b,c=sites[k];ax.scatter([a],[c],s=23,fc='#fff5e7',ec='#87603c',lw=.95,zorder=5)
    for k,name,off in [('L4','Lantern   355 m',(-10,-18)),('L1','Apple Lane   321 m',(-84,13)),('L5','Outflow   164 m',(-13,-20)),('B3','Bellwake   373 m',(-68,19)),('C5','Cloudwood   477 m',(10,9)),('S4','Sunspire   727 m',(8,13)),('M3','Moonreach   432 m',(-54,-21)),('R4','Rift floor   191 m',(10,-6)),('K4','The Crown   663 m',(-42,22)),('K1','Forum   575 m',(-70,8))]:
        a,_,c=sites[k]
        text=ax.annotate(name,(a,c),xytext=off,textcoords='offset points',fontsize=9,weight=600,color='#fff6df')
        text.set_path_effects([patheffects.withStroke(foreground='#243538',linewidth=2.65)])
    ax.annotate('Ice outlet   1,008 m',(2490,1630),xytext=(19,-15),textcoords='offset points',fontsize=9,weight='bold',color='#17395a')
    ax.set_xlabel('West–east distance (metres)');ax.set_ylabel('South–north distance (metres)')
    ax.text(-3730,-2060,'100 m contours     /     Pale tracks show walking routes     /     Blue lines mark watercourses',fontsize=9,color='#254348')
    for spine in ax.spines.values():spine.set_visible(False)
    ax.tick_params(colors='#3f5658',labelsize=8)
    fig.savefig(out/'Relief.png',dpi=152);plt.close(fig)
def profiles(out):
    fig,axes=plt.subplots(4,1,figsize=(14,12),facecolor='#f7f4ec')
    fig.subplots_adjust(hspace=.54,left=.076,right=.969,top=.884,bottom=.07)
    fig.text(.076,.946,'Skykeeper    /    Elevation and visibility',fontfamily='serif',fontsize=23,color='#182c35')
    fig.text(.076,.916,'The current Divide    •    Ground sampled every two horizontal metres    •    Vertical scale varies by section',color='#3a5b61')
    tracks=[('The view from the last house to the Crown',[(-2668,-674),(1456,1030)],'sight'),
            ('From the glacier to the agricultural plain and the outflow',[(a,b)for a,b,c,d in trunk],'main'),
            ('The diverted channel and the drop at the Rift',[(a,b)for a,b,c,d in falls],'rift'),
            ('The ceremonial ascent and the high ridge',[(704,536),(912,624),(1224,752),(1456,827),(1456,944),(1456,1030),(1456,1182),(1456,1925)],'crown')]
    with (out/'Profiles.csv').open('w')as f:
        writer=csv.writer(f);writer.writerow(['section','distance_m','X','Z','surface_m','survey_m','stage_m','sightline_m'])
        for ax,(title,line,key) in zip(axes,tracks):
            d,p=cut(line);q=read(p);old=read(p,survey);h=read(p,stage);view=np.zeros_like(q)
            if key=='sight':view=322.68+(729-322.68)*d/d[-1]
            if key in ranges:
                control=np.array(ranges[key]);s=np.cumsum(np.r_[0,np.linalg.norm(np.diff(control[:,:2],axis=0),axis=1)])
                p=np.stack([PchipInterpolator(s,a)(d) for a in control.T[:2]],axis=1)
                h=PchipInterpolator(s,control[:,2])(d);q=read(p);old=read(p,survey)
            ax.set_title(title,loc='left',fontsize=13,color='#173846')
            ax.set_facecolor('#efede5')
            ax.fill_between(d,q,np.floor(min(q.min(),h[h>0].min() if h.max()>0 else q.min())*.91),facecolor='#b4c69b')
            ax.plot(d,old,color='#7f857f',ls='--',lw=1.05,label='Survey')
            ax.plot(d,q,color='#295e49',lw=1.39,label='Current ground')
            if key in ranges:ax.plot(d,h,color='#1379b3',lw=1.76,label='Water guide')
            if key=='sight':
                ax.plot(d,view,color='#b17524',lw=1.66,label='View to the ring')
                ax.fill_between(d,view,q,where=q>view,facecolor='#b04f3e')
            ax.set_xlim(0,d[-1]);ax.set_ylabel('Elevation (m)',fontsize=9)
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x/1000:g} km'))
            ax.grid(axis='y',lw=.57,c='#adb9ae',alpha=.51)
            ax.tick_params(length=0,colors='#526963',labelsize=8,pad=6)
            ax.spines[:].set_visible(False)
            ax.legend(loc='upper left' if key in ['crown','sight'] else 'upper right',fontsize=8,ncol=3,frameon=False)
            for k,(x,z) in enumerate(p):
                writer.writerow([key,*[round(float(num),2) for num in [d[k],x,z,q[k],old[k]]],round(h[k],2) if key in ranges else '',round(view[k],2) if key=='sight' else ''])
    fig.savefig(out/'Sections.png',dpi=145);plt.close(fig)
def camera(out):
    # The artwork compresses depth. Fit one perspective lens to existing places.
    targets=[([-3500,422,-984],[.081,.703]),([-2424,315,-600],[.32,.76]),([-2370,364,280],[.195,.42]),([-1109,755,1558],[.412,.097]),([1334,431,-1030],[.659,.68]),([1456,729,1030],[.692,.272]),([2490,1023,1630],[.771,.224]),([2520,1278,1800],[.784,.023])]
    points=np.array([q[0] for q in targets]);goal=np.array([q[1]for q in targets])
    def project(param):
        u,h,z,a,tilt,fov=param
        a,tilt,fov=np.radians([a,tilt,fov])
        look=np.array([np.sin(a)*np.cos(tilt),-np.sin(tilt),np.cos(a)*np.cos(tilt)])
        r=np.array([np.cos(a),0,-np.sin(a)])
        up=np.cross(look,r)
        to=points-[u,h,z]
        xy=(to@np.array([r,-up]).T)/np.maximum(.01,(to@look)[:,None])
        return xy*np.array([9/16,1])*.5/np.tan(fov*.5)+.5,look
    def objective(param):return ((project(param)[0]-goal)*[1.78,1]).ravel()
    fit=least_squares(objective,[-612,3450,-6820,6,25,30],bounds=([-4500,2270,-12800,-34,12,16],[4500,9100,-3940,34,59,51]))
    print('Reference fit',np.round(fit.x,2),'errors',np.round((project(fit.x)[0]-goal)*[1672,940]).astype('i').tolist())
    with (out/'Aerial.csv').open('w')as f:
        w=csv.writer(f)
        for tag,args in [('Divide',fit.x),('Air',[-420,4240,-8000,2,24.8,30.6]),('Whole',[0,6620,-8040,0,37,28.63]),('Rift',[1584,778,-910,-12,25,55])]:
            p=np.array(args[:3]);target=p+500*project(args)[1];w.writerow([tag,*np.round(p,3),*np.round(target,3),round(args[-1],3)])
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('out',type=Path);out=parser.parse_args().out
    out.mkdir(exist_ok=True,parents=True)
    for key in ['L1','L2','L3','L4','B3','C3','R2','S4','M5']:
        x,y,z=sites[key];sight([x,y+1.65,z],[1456,729,1030],key)
    camera(out);contour(out);profiles(out)
