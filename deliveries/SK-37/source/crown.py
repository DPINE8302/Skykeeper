"""SK-37 • object-local crown study. Execute only inside a copied Blender review scene.
Existing normals, UVs and material indices stay fixed. All bitmaps computed from zero.
"""
import bpy,hashlib,numpy as np
from math import pi
PALETTE={
'Smoke':dict(glass='4c595e',glow='8d9891',edge='23292b',metal='5f5244',deck='4f4941',oxide='6c7770',rub='c39a61',width=1.093,rise=.77),
'Glass':dict(glass='376861',glow='8fafa0',edge='162f2f',metal='66513b',deck='574a3c',oxide='547b70',rub='c89f62',width=.942,rise=.89)}
def linear(s):
    x=np.array([int(s[i:i+2],16) for i in (0,2,4)],'f')/255
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def sat(x):return np.clip(x,0,1)
def ramp(a,b,x):
    z=sat((x-a)/(b-a));return z*z*(3-2*z)
def tint(a,b,k):return a+(b-a)*sat(k)[:,:,None]
def fields(x,t,v):
    # Local metres. The two stepped end arches tie the canopy to the arched side windows.
    c=PALETTE[v];p={k:linear(s) for k,s in c.items() if isinstance(s,str)}
    wave=np.sin(17*x+2*t)+np.sin(25*t-5*x)+np.cos(26*x-7*t)
    air=.33*np.sin(7*x-1.5*t)+.22*np.sin(9*t-3*x)+.16*wave
    tool=.50*np.sin(55*x+1.47*np.sin(6*t))+.27*np.sin(136*x+2.3*t)+.19*np.sin(317*x+7*t)
    pit=.35*np.sin(119*t+89*x)+.51*np.cos(75*t-156*x)+.17*np.sin(328*t+631*x)
    fine=np.sin(1178*x+183*t)*np.cos(669*t-193*x)
    # Asymmetric rounded ends, narrower at the aft ventilator.
    r=c['rise'];center=.102
    chord=1.77-r
    distance=(1-np.sqrt((x/c['width'])**2+(np.maximum(0,np.abs(t-center)-chord)/r)**2))*r
    pane=ramp(.032,.043,distance)
    # A worn recess with a dark stop, not glass transparency or self-illumination.
    depth=ramp(.034,.133,distance)
    line=ramp(.012,.006,np.abs(distance-.008))
    lip=ramp(.018,.006,np.abs(distance+.020))
    glint=ramp(.033,.004,np.abs(distance-.068))*ramp(.02,.18,x*.64+t*.25+.2)
    brush=ramp(.015,.003,np.abs(distance+.071))
    horizon=np.sin(2.1*x-.91*t+.108*np.sin(t*3.4))
    drift=np.cos(4*x+1.3*t+.04*wave)
    chroma=.135+.088*horizon+.025*drift+.018*air
    # A few broad imperfections rather than a repeated matrix of bright rectangles.
    crown=tint(p['glass'],p['glow'],chroma)
    crown=tint(crown,p['edge'],(1-depth)*.82+.075*air+.035)
    crown=tint(crown,p['glow'],.32*glint)
    groove=np.minimum(abs(abs(x)-1.260),abs(abs(x)-1.409))
    border=ramp(.10,.0,groove)
    shoulder=tint(p['deck'],p['oxide'],.09+.15*air+.14*tool+.26*border)
    shoulder=tint(shoulder,p['metal'],.35+.12*pit)
    shoulder=tint(shoulder,linear('302d2c'),ramp(-.060,-.006,distance)*.81)
    shoulder=tint(shoulder,p['rub'],.85*line+.46*lip+.32*brush)
    copper=ramp(.011,.006,np.abs(distance-.092))*ramp(.07,.50,-t)
    slot=ramp(.021,.008,abs(distance-.037))
    crown=tint(crown,p['edge']*.23,slot*.96)
    crown=tint(crown,p['rub'],.46*copper)
    # Cast-edge wash on the glass side of each retained bow, fading with age.
    ribs=np.abs(np.mod(t+.5*(2.92/6),2.92/6)-(2.92/12))
    wick=ramp(.069,.017,ribs)*(.52+.13*air)
    crown=tint(crown,p['edge'],wick)
    field=ramp(.038,.019,ribs)*ramp(.125,.021,np.abs(distance))
    shoulder=tint(shoulder,p['oxide'],.32*field)
    paint=tint(shoulder,crown,pane)
    # Surface fields in linear RGB: height, roughness, metallic.
    height=.76-.40*pane-.13*glint+.088*line+.062*lip+.045*brush-.19*slot+.011*wave+(.014*pit+.012*fine+.018*tool)*(1-pane)
    rough=.492-.275*pane+.033*air+.044*pit*(1-pane)-.08*glint
    metal=.70-.665*pane
    # Retain all seven existing ribs and three runners; only their finish / apparent hierarchy changes.
    main=np.maximum(ramp(.046,.005,np.abs(np.abs(t)-1.46)),ramp(.056,.003,np.abs(t)))
    main=np.maximum(main,ramp(.046,.008,np.abs(np.abs(x)-1.27))*.89)
    oxidation=.38+.15*wave+.14*tool-.24*pit+.14*fine
    frame=tint(p['metal'],p['oxide'],oxidation)
    frame=tint(frame,p['rub'],sat(.30+.095*tool+.14*wave)*main)
    frame=tint(frame,p['glass'],pane*(.64-.48*main))
    frame*=1+.061*pit[:,:,None]+.08*fine[:,:,None]
    return paint,np.stack((height,rough,metal),axis=-1),frame
def generated(v):
    # 512 px/m of physical 3 x 4 m roof extent. Keep only in-memory review data.
    W,H=1536,2048;x=((np.arange(W,dtype='f')+.5)/512-1.5)[None,:]
    fields_np=np.ones((3,H,W,4),dtype='f')
    for k in range(0,H,96):
        t=((np.arange(k,min(k+96,H),dtype='f')+.5)/512-2.)[:,None]
        for j,z in enumerate(fields(x,t,v)):fields_np[j,k:k+96,:,:3]=sat(z)
    out={};hs={}
    for name,pix in zip(('Pane','Relief','Patina'),fields_np):
        img=bpy.data.images.new(v+' roof / '+name,W,H,alpha=False,float_buffer=True)
        img.colorspace_settings.name='Non-Color'
        img.pixels.foreach_set(pix.ravel());img.update()
        out[name]=img
        hs[name]=hashlib.sha256(pix.tobytes()).hexdigest()
    return out,hs
def apply(cabin,v):
    assert cabin.name=='SHP-02_LOD0' and v in PALETTE
    textures,hashes=generated(v)
    backups=[]
    for i,slot in enumerate(cabin.material_slots):
        original=slot.material;name=original.name
        if not name.startswith(('MAT-03','MAT-04','MAT-08')):continue
        assert slot.link=='DATA'
        backups.append((i,slot.link,original))
        local=original.copy();local.name='SK37 '+v+' / '+name
        slot.link='OBJECT';slot.material=local
        pane=name.startswith('MAT-03')
        n=local.node_tree.nodes;l=local.node_tree.links
        def new(kind,label,x,y):
            z=n.new('ShaderNode'+kind);z.label=label;z.location=(x,y);return z
        def join(origin,dest):
            if isinstance(origin,(int,float)):dest.default_value=origin
            else:l.new(origin,dest)
        def op(mode,a,b,x,y):
            z=new('Math',mode,x,y);z.operation=mode
            join(a,z.inputs[0]);join(b,z.inputs[1]);return z.outputs[0]
        output=next(z for z in n if z.type=='OUTPUT_MATERIAL' and z.is_active_output)
        prior=output.inputs[0].links[0].from_socket
        t=new('TexCoord','SHP-02 object metres',-1950,-700)
        axes=new('SeparateXYZ','Blender X / −Z / Y',-1740,-700);join(t.outputs['Object'],axes.inputs[0])
        x,y,h=[axes.outputs[j] for j in range(3)]
        q=op('SUBTRACT',.78,y,-1490,-840)
        coord=new('CombineXYZ','Local crown plane',-820,-820)
        join(op('ADD',op('MULTIPLY',x,1/3,-1490,-660),.5,-1260,-660),coord.inputs[0])
        join(op('ADD',op('MULTIPLY',q,.25,-1260,-840),.5,-1040,-840),coord.inputs[1])
        def image(key,x0,y0):
            f=new('TexImage',key,x0,y0);f.image=textures[key];f.extension='EXTEND'
            join(coord.outputs[0],f.inputs['Vector']);return f.outputs[0]
        shade=new('BsdfPrincipled','Opaque enamel • no alpha or refraction',10,-650)
        join(image('Pane' if pane else 'Patina',-590,-550),shade.inputs['Base Color'])
        shade.inputs['Alpha'].default_value=1
        if pane:
            control=new('SeparateXYZ','Height • roughness • metallic',-345,-973)
            join(image('Relief',-605,-941),control.inputs[0]);join(control.outputs[1],shade.inputs['Roughness']);join(control.outputs[2],shade.inputs['Metallic'])
            normal=new('Bump','Shaded reveal; no displacement',-159,-1140)
            normal.inputs['Distance'].default_value=.018;normal.inputs['Strength'].default_value=.52
            join(control.outputs[0],normal.inputs['Height']);join(normal.outputs[0],shade.inputs['Normal'])
        else:
            shade.inputs['Roughness'].default_value=.47;shade.inputs['Metallic'].default_value=.68
        # Cabin-local gate. Keep the lower-wall enamel, entry rondel, edge trim and roof vent intact.
        rise=op('GREATER_THAN',h,2.756,-1280,-1410)
        ax=op('ABSOLUTE',x,0,-1300,-1660);at=op('ABSOLUTE',q,0,-1300,-1880)
        mask=op('MULTIPLY',rise,op('LESS_THAN',at,1.987 if pane else 1.919,-1090,-1880),-864,-1450)
        if not pane:
            mask=op('MULTIPLY',mask,op('LESS_THAN',ax,1.421,-1090,-1660),-658,-1530)
            aft=op('ADD',q,1.075,-1070,-2110);r2=op('ADD',op('MULTIPLY',aft,aft,-830,-2100),op('MULTIPLY',x,x,-810,-1920),-603,-1950)
            mask=op('MULTIPLY',mask,op('GREATER_THAN',r2,.244**2,-390,-1950),-177,-1700)
        mix=new('MixShader','Confined to canopy',410,-490)
        join(mask,mix.inputs[0]);join(prior,mix.inputs[1]);join(shade.outputs[0],mix.inputs[2]);join(mix.outputs[0],output.inputs[0]);output.location=(630,-490)
    assert len(backups)==3
    return backups,{'textures_linear_float32_sha':hashes,'palette':PALETTE[v],'projection_px_per_m':512,'local_data_only':True,'opacity':1,'transmission':0}
def restore(cabin,backups):
    for i,link,material in backups:
        s=cabin.material_slots[i];s.material=material;s.link=link
        assert s.material==material

