"""Generate a technical materials plate from the actual embedded GLB swatches and PBR values."""
import sys,base64,json,struct,os,math
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
item=sys.argv[1];hero='Rudder' if item=='SHP-08' else 'Pack'
f=Path('exports/'+item+'_LOD0.glb').open('rb');f.seek(12);n=struct.unpack('<II',f.read(8))[0];j=json.loads(f.read(n)); f.read(8);payload=f.read()
svg=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1480" height="922" viewBox="0 0 1480 922">','<rect width="1480" height="922" fill="#112636"/>']
def txt(x,y,v,size=20,c='#edf4ef',bold='normal'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="DejaVu Sans" font-size="{size}" font-weight="{bold}">{v}</text>')
txt(60,60,'SKYKEEPER    /    '+item+'   /   '+('BELLWAKE' if item=='SHP-08' else 'SUNSPIRE'),19,'#83cebd','bold')
txt(60,122,'Oak blade and bronze cheeks' if item=='SHP-08' else 'The folded travel harness',42,'#f7d991','bold')
txt(60,159,'Fresh LOD0 binary • embedded Base Color maps or sRGB color factors   /   M = metallic   /   S = 1 − roughness',20)
def srgb(v):return round(255*min(1,max(0,1.055*v**(1/2.4)-.055)))
for i,k in enumerate(range(len(j['materials']))):
    m=j['materials'][k];p=m['pbrMetallicRoughness']
    x=60+345*(i%4);y=205+304*(i//4)
    if 'baseColorTexture' in p:
        src=j['textures'][p['baseColorTexture']['index']]['source'];img=j['images'][src];buf=j['bufferViews'][img['bufferView']]
        off=buf.get('byteOffset',0);data=payload[off:off+buf['byteLength']]
        label={'oak':'1024 px / 2.0 m','leather':'256 px / 0.5 m','canvas':'256 px / 0.5 m','teal':'512 px / 1.0 m','brass':'205 px / 0.4 m','slate':'256 px / 0.5 m'}[img['name']]
        assert data==Path('maps/'+img['name']+'.jpg').read_bytes()
        content=base64.b64encode(data).decode('ascii')
        svg.append(f'<image x="{x}" y="{y}" width="316" height="159" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,{content}"/>')
    else:
        label='#'+''.join('%02x'%srgb(t) for t in p['baseColorFactor'][:3])
        svg.append(f'<rect x="{x}" y="{y}" width="316" height="159" fill="{label}"/>')
    txt(x,y+197,m['name'],20,'#fbefd8','bold')
    txt(x,y+230,'M %.2f     S %.2f'%(p.get('metallicFactor',1),1-p.get('roughnessFactor',1)),19)
    txt(x,y+258,label,18,'#82d4c4')
txt(60,863,'UV0: tiling grain   /   UV1: separate unique bake charts   /   Metal and roughness from glTF; URP mapping subject to CORE review.',18,'#b5cbd3')
svg.append('</svg>')
Path('previews/'+hero+'Materials.svg').write_text(''.join(svg))


