"""Check that the exported flower and seed volumes share the moving terminal zone with each stem."""
from test_geometry import *
result={}
for lod in [0,1]:
    code='FLR2-05_LOD'+str(lod)
    parts={m['name'].split('_')[-1]:a for m,tex,a,f in read(Path('Models',code+'.glb'))}
    def movement(k):
        a=parts[k];w=a['TEXCOORD_1'];p=a['POSITION']
        values=w[p[:,1]>.84]
        return {round(float(t),4):v for t,v in zip(values[:,1],values[:,0])}
    stem=movement('stem');seed=movement('seed');iris=movement('iris')
    assert len(seed)==[10,7][lod] and len(iris)==1
    delta=0
    for t in range(24):
        for phase,value in {**seed,**iris}.items():
            assert phase in stem and abs(stem[phase]-.76)<1e-6
            delta=max(delta,float(abs(stem[phase]-value)*.065*abs(sin(2*np.pi*(t/24+phase)))))
    assert delta<1e-6
    result[code]=dict(catkinPhases=len(seed),irisPhases=len(iris),cycleSamples=24,maximumTerminalMotionMismatch_m=delta)
Path('Tests/spikes.json').write_text(json.dumps(result,indent=2))
print(result)
