const D=master.world,F={"01-Golden-Age.png": "art/01-Golden-Age.png", "01-Lantern-Isle-Overview.png": "art/01-Lantern-Isle-Overview.png", "01-Lantern-Isle-Player.png": "art/01-Lantern-Isle-Player.png", "02-Bellwake-Haven-Overview.png": "art/02-Bellwake-Haven-Overview.png", "02-Bellwake-Haven-Player.png": "art/02-Bellwake-Haven-Player.png", "03-Cloudwood-Overview.png": "art/03-Cloudwood-Overview.png", "03-Cloudwood-Player.png": "art/03-Cloudwood-Player.png", "04-Sunspire-Overview.png": "art/04-Sunspire-Overview.png", "04-Sunspire-Player.png": "art/04-Sunspire-Player.png", "05-Moonreach-Overview.png": "art/05-Moonreach-Overview.png", "05-Moonreach-Player.png": "art/05-Moonreach-Player.png", "06-The-Crown-Overview.png": "art/06-The-Crown-Overview.png", "06-The-Crown-Player.png": "art/06-The-Crown-Player.png", "Arrival.png": "art/Arrival.png", "Continent.png": "art/Continent.png", "Descent.png": "art/Descent.png", "Family-01.png": "art/Family-01.png", "Family-02.png": "art/Family-02.png", "Family-03.png": "art/Family-03.png", "Family-04.png": "art/Family-04.png", "Family-05.png": "art/Family-05.png", "Family-06.png": "art/Family-06.png", "Family-07.png": "art/Family-07.png", "Family-08.png": "art/Family-08.png", "Family-09.png": "art/Family-09.png", "Family-10.png": "art/Family-10.png", "Family-11.png": "art/Family-11.png", "Family-12.png": "art/Family-12.png", "Family-13.png": "art/Family-13.png", "Family-14.png": "art/Family-14.png", "Journey.png": "art/Journey.png", "Regions.png": "art/Regions.png", "Ruins.png": "art/Ruins.png", "Sheet-01.png": "art/Sheet-01.png", "Sheet-02.png": "art/Sheet-02.png", "Sheet-03.png": "art/Sheet-03.png", "Sheet-04.png": "art/Sheet-04.png", "Sheet-05.png": "art/Sheet-05.png", "Sheet-06.png": "art/Sheet-06.png", "Sheet-07.png": "art/Sheet-07.png", "Sheet-08.png": "art/Sheet-08.png", "Sheet-09.png": "art/Sheet-09.png", "Sheet-10.png": "art/Sheet-10.png", "Sheet-11.png": "art/Sheet-11.png"},el=id=>document.getElementById(id),P=D.sites,R=D.regions,files=terrain
function bytes(k){return files[k]}
function url(k){return 'preview/'+encodeURIComponent(k)+'.jpg'}
function save(k,content){
 let a=document.createElement('a');a.download=k
 if(content==null&&F[k]){a.href=F[k];a.click();return}
 let link=URL.createObjectURL(new Blob([content??bytes(k)]));a.href=link;a.click();setTimeout(()=>URL.revokeObjectURL(link),30000)
}
function enlarge(k, title=k, alt=title){
 el('large').src=F[k];el('large').alt=alt;el('imgtitle').textContent=title;el('savepic').onclick=()=>save(k);el('viewer').showModal()
}
function pic(k){return `<img loading="lazy" src="${url(k)}" alt="${k}" tabindex="0" onclick="enlarge('${k}')" onkeydown="if(event.key==='Enter')this.click()">`}
function siteFigure(id, name, description){
 const file='Site-'+id+'.webp'
 F[file]='art/sites/'+file
 const figure=document.createElement('figure')
 const button=document.createElement('button')
 button.className='site-image'
 button.type='button'
 button.setAttribute('aria-haspopup','dialog')
 button.setAttribute('aria-label','Enlarge concept art for '+name)
 button.onclick=()=>enlarge(file,id+' · '+name,description)
 const image=document.createElement('img')
 image.src='preview/sites/'+file
 image.alt=description
 image.width=720
 image.height=405
 button.append(image)
 const caption=document.createElement('figcaption')
 caption.textContent='Site concept art'
 figure.append(button,caption)
 return figure
}
const story=[
['Turn the lighthouse lens until the split sun falls across the channel. Its sweep reveals the western berth.','A pruning ledger ends mid-season. The irrigation gate still opens at dawn.','Solo woodwind over water and orchard insects.','Beacon aligned · ship released'],
['Align the bell gear with the slipway marks. Sound the departure sequence to raise the cradle.','An unfinished hull sits beneath the last departure manifest. The same seal appears at the forest intake.','A single bell, timber strain and answering echoes.','Bell indexed · forest bearing'],
['Divert a sluice to turn the wheel without drying the Heart Tree. Follow the overflow to the rim.','A keeper’s gauge shows water was diverted uphill to the optical works.','Low strings beneath falling water. The wheel adds rhythm.','Flow balanced · plateau access'],
['Rotate the lower reflector and align the prism. Interrupt the beam before the brass stop overheats. Find the glider at the shelf.','The final work order asks for light after sunset. A chart points to Moonreach.','Bright brass and wind. Cut the harmony when the prism overheats.','Prism secured · glider unlocked'],
['Use the armillary to align the reflected stars with the library dial. Read the predicted night interval.','An astronomer left the missing dark interval marked in blue. The maintenance entrance lies below the falls.','Sparse piano, soft insects and long rests.','Night interval known · rift descent'],
['Use the recovered regulator to let the outer rings slow in sequence. Leave the central aperture open to the sky.','The capital sought uninterrupted daylight. Restoring darkness leaves the land scarred and the people gone.','Bring the six themes together, then let wind replace the orchestra.','Equilibrium restored · departure'],
['Descend via the broken aqueduct, follow the switchback, then redirect the mirror onto the mosaic latch. Ride the inclined lift back to daylight.','The notebook beside the pool identifies the emergency regulator and explains the last shutdown attempt.','Water muffles the surface motif. A single reflected note confirms alignment.','Regulator recovered · included in Crown time']]
const table=(heads,rows)=>'<table><thead><tr>'+heads.map(s=>'<th>'+s+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+t+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
const xyz=p=>[p.x,p.y,p.z].join(', '), anchors=['L2','B3','C5','S4','M3','K4','R4']
el('pick').innerHTML=Object.entries(P).map(([id,p])=>`<option value="${id}">${id} · ${p.name}</option>`).join('')
el('pick').onchange=e=>choose(e.target.value)
el('pairs').innerHTML=R.map(r=>`<a href="#${r.key}">${r.name}</a>`).join(' &nbsp; ')
el('regions').innerHTML=R.map((r,i)=>`<article id="${r.key}"><small>0${i+1} &nbsp; / &nbsp; ${r.place} &nbsp; · &nbsp; ${r.minutes?r.minutes+' min':'within the Crown chapter'}</small><h2>${r.name}</h2><div class=grid>${D.cameras.slice(2*i,2*i+2).map((c,j)=>`<figure>${pic(c.source)}<figcaption><b>${c.id} · ${(i===6?['Rim','Interior']:['Overview','Player'])[j]} · ${c.anchor}</b><br>XYZ (${c.lens.join(', ')}) → (${c.aim.join(', ')}) · ${c.verticalFov}° vertical</figcaption></figure>`).join('')}</div><div class=three>${['Player action','Discovery','Sound'].map((a,j)=>`<div class=box><small>${a}</small><p>${story[i][j]}</p></div>`).join('')}</div><div class=scroll>${table(['Map','Location','X, Y, Z · m','Surface Y','Placement'],r.ids.map(k=>[site(k),P[k].name,xyz(P[k]),P[k].surface,P[k].layer]))}</div><p class=thin><b>${story[i][3]}</b> &nbsp; · &nbsp; Select any site ID to return to its map position.</p></article>`).join('')
function site(id){return `<a href="#atlas" onclick="choose('${id}',true)">${id}</a>`}
el('early').innerHTML=['01-Golden-Age.png','Regions.png','Arrival.png','Journey.png'].map((k,i)=>`<figure>${pic(k)}<figcaption>${['Pre-Fracture geography · historical context','Original six-region board · visual language','Storm reveal · approach to L4','Story beats · skyship, glide, light and departure'][i]}</figcaption></figure>`).join('')
const order=[['Storm',10],...R.slice(0,5).map(r=>[r.name,r.minutes]),['Rift + Crown',35],['Departure',10]]
el('budget').innerHTML='<div style="display:flex;height:10px;margin:24px 0">'+order.map(([a,n],i)=>`<div style="flex:${n};background:${['#6a889a','#e3ae68','#63acb9','#72a47d','#e9ca80','#9294c4','#bb887d','#eee0bb'][i]}"></div>`).join('')+'</div><p>'+order.map(([a,n])=>a+' '+n).join(' &nbsp; · &nbsp; ')+' &nbsp; <b>180 min total</b></p>'
const total=D.legs.reduce((s,r)=>s+r.seconds,0)/60
el('timing').textContent=total.toFixed(1)+' min of direct movement within the 160 regional minutes. The remaining '+(160-total).toFixed(1)+' min cover detours, interaction, reveals and transitions. Each segment uses straight 3D distance divided by proposed speed. Lines show sequence only. Terrain clearance, takeoff, switchbacks and loading are untested. The S5 glide back to C6 needs about 8 m forward per metre lost. Test a 9:1 glide and keep ship recall available.'
el('legs').innerHTML=table(['From','To','Mode','Distance m','Rise m','m/s','Seconds'],D.legs.map(t=>[site(t.start),site(t.end),t.mode,t.metres,t.rise,t.speed,t.seconds]))
const codes=['Relief.raw','Land.u8','Water.raw']
for(let k of ['World.json','Sites.csv',...codes,'Continent.png']){let b=document.createElement('button');b.textContent='↓ '+k;b.onclick=()=>save(k,k==='World.json'?JSON.stringify({...D,story,order},null,2):k==='Sites.csv'?['id,name,x,y,z,surface,layer,u,v',...Object.entries(P).map(([id,p])=>[id,p.name,p.x,p.y,p.z,p.surface,p.layer,p.u,p.v].join(','))].join('\n'):null);el('downloads').append(b)}
el('hashes').textContent=Object.entries(D.sha256).map(([k,v])=>k+'   '+v).join('\n')
const paper=el('paper'),ctx=paper.getContext('2d'),art=new Image(),H=new Uint16Array(bytes(codes[0]).buffer),W=new Uint16Array(bytes(codes[2]).buffer),land=bytes(codes[1]),unit=1600/65535,hh=1000*941/1672
let layer=0,chosen='L2'
const idx=(u,v)=>Math.round(1024-v*1024/576)*1025+Math.round(u)
const colors=[[0,14,39,60],[160,35,102,108],[310,97,142,100],[460,172,169,108],[625,184,134,85],[850,140,127,133],[1100,215,227,236],[1600,255,255,255]]
let layers={}
function render(l){
 if(layers[l])return layers[l]
 let c=document.createElement('canvas');c.width=1001;c.height=1001;let g=c.getContext('2d'),im=g.createImageData(c.width,c.height)
 for(let j=0;j<c.height;j++)for(let i=0;i<c.width;i++){
 let q=(1024-j)*1025+i,t=(j*c.width+i)*4,h=H[q]*unit,rgb=[10,28,41]
 if(land[q]){
 let a=colors.findIndex(s=>s[0]>h),b=colors[a-1],f=(h-b[0])/(colors[a][0]-b[0])
 let shade=Math.max(.48,Math.min(1.36,1+((H[q+1]-H[q-1])+(H[q-1025]-H[q+1025]))*unit*.012))
 rgb=[1,2,3].map(z=>(b[z]+f*(colors[a][z]-b[z]))*shade)
 if(l===2){let step=Math.floor(h/50);if([q-1,q+1025].some(n=>Math.floor(H[n]*unit/50)!==step))rgb=step%4?[52,62,54]:[245,224,175]}
 if(l===3)rgb=[29,50,56].map(v=>v*shade+h*.043)
 if(W[q])rgb=[53,194,223]
 }
 im.data.set([...rgb,255],t)}
 g.putImageData(im,0,0);return layers[l]=c
}
function mode(n){layer=n;draw()}
function draw(){
 for(let j=0;j<4;j++)el('m'+j).classList.toggle('on',layer===j)
 ctx.fillStyle='#091b29';ctx.fillRect(0,0,1800,1013)
 if(layer||art.naturalWidth)ctx.drawImage(layer?render(layer):art,0,0,1800,1013)
 ctx.save();ctx.scale(1.8,1013/hh)
 if(el('route').checked)for(let r of D.legs){
 let a=P[r.start],b=P[r.end];ctx.setLineDash(r.mode==='ship'?[7,4]:[]);ctx.beginPath();ctx.moveTo(a.u,a.v);ctx.lineTo(b.u,b.v);ctx.strokeStyle='#132330';ctx.lineWidth=4;ctx.stroke();ctx.strokeStyle=r.mode==='ship'?'#7ef0ff':'#ffdc8b';ctx.lineWidth=2;ctx.stroke()}
 ctx.restore()
 let all=el('all').checked
 el('pins').innerHTML=el('hide').checked?'':[...new Set([...(all?Object.keys(P):anchors).filter(k=>k!==chosen),chosen])].map(k=>{let p=P[k],i=anchors.indexOf(k);return `<button title="${p.name}" aria-label="${k} ${p.name}" class="pin ${k===chosen?'on':''}" style="left:${p.u/10}%;top:${p.v*100/hh}%;${all?'font:11px monospace;padding:2px 3px;':''}" onclick="choose('${k}')">${all||i<0?k:'0'+(i+1)+'<span> · '+R[i].name+'</span>'}</button>`}).join('')
 el('legend').innerHTML=['Regional markers · local approaches are approximate.','<span style="display:inline-block;background:linear-gradient(90deg,#23666c,#618e64,#b88655,#d7e3ec);width:32%;height:10px"></span> &nbsp; 160 / 310 / 625 / 1100 m','50 m contour interval · pale index lines at 200 m steps · steep faces merge at this scale.','Cyan · proposed lake and river surfaces. Local channels require separate meshes.'][layer]+(el('route').checked?' &nbsp; • &nbsp; Dashed cyan = ship · gold = other travel.':'')
}
function choose(id,reset=false){
 chosen=id;if(reset)el('all').checked=false;el('hide').checked=false;el('pick').value=id;let i=R.findIndex(r=>r.ids.includes(id)),r=R[i],p=P[id],c=D.cameras[2*i+(i===6&&id!=='R5'?0:1)]
 const description=window.siteArtwork[id]
 const detail=el('detail')
 detail.innerHTML=`<small>${id} &nbsp; / &nbsp; ${r.name}</small><h3>${p.name}</h3>${description?'':`<figure>${pic(c.source)}<figcaption>Regional view · ${c.id} at ${c.anchor}</figcaption></figure>`}<b class=key>X ${p.x} &nbsp; Y ${p.y} &nbsp; Z ${p.z}</b><p class=thin>${p.layer} · surface ${p.surface} m</p><p>${story[i][0]}</p><a href="#${r.key}">Compare views →</a><a href="#district-${r.key}-${id}">Site plan →</a>`
 if(description)detail.querySelector('h3').after(siteFigure(id,p.name,description))
 draw()
}
for(let id of ['route','all','hide'])el(id).onchange=draw
paper.onpointermove=e=>{let b=paper.getBoundingClientRect(),u=(e.clientX-b.left)/b.width*1000,v=(e.clientY-b.top)/b.height*hh,q=idx(u,v);el('read').textContent='X '+Math.round(u*8-4096)+'   Z '+Math.round(2304-v*8)+(land[q]?'   ·   terrain '+(H[q]*unit).toFixed(1)+' m'+(W[q]?'   ·   water '+(W[q]*unit).toFixed(1)+' m':''):'   ·   outside proposed land')}
function profile(){
 let [a,b]=[['K4','R4'],['R2','R5'],['S4','L4'],['B3','M3']][el('sectionPick').selectedIndex],s=P[a],t=P[b],c=el('profile').getContext('2d'),d=Math.hypot(t.x-s.x,t.z-s.z),ys=Array.from({length:601},(_,j)=>H[idx(s.u+(t.u-s.u)*j/600,s.v+(t.v-s.v)*j/600)]*unit),max=Math.ceil((Math.max(...ys,s.y,t.y)+30)/200)*200,Y=h=>218-190*h/max
 c.fillStyle='#102936';c.fillRect(0,0,1300,250);c.fillStyle='#bbd5d9';c.font='16px monospace'
 for(let i=0;i<=4;i++){let y=Y(i*max/4);c.fillText(i*max/4+'m',8,y+5);c.fillRect(80,y,1170,.5)}
 c.beginPath();c.moveTo(80,218);ys.forEach((h,i)=>c.lineTo(80+i*1.95,Y(h)));c.lineTo(1250,218);c.fillStyle='#447773';c.fill()
 for(let [id,x] of [[a,80],[b,1250]]){c.fillStyle='#ffd487';c.beginPath();c.arc(x,Y(P[id].y),6,0,7);c.fill();c.fillText(id,x-10,240)}
 el('profileText').textContent=s.name+' ('+s.y+' m) → '+t.name+' ('+t.y+' m) · '+Math.round(d)+' m horizontal · '+(t.y-s.y)+' m change · straight section, independent of the travel route.'
}
el('sectionPick').onchange=profile;profile();art.onload=draw;art.src=url('Continent.png');choose('L2')
function diagram(r,i){
 const shots=D.cameras.slice(i*2,i*2+2),xy=a=>[(a[0]+4096)/8,(2304-a[2])/8],dots=r.ids.map(k=>[P[k].u,P[k].v]),pts=dots.concat(shots.flatMap(s=>[xy(s.lens),xy(s.aim)])),us=pts.map(p=>p[0]),vs=pts.map(p=>p[1]),w=Math.max(130,Math.max(...us)-Math.min(...us)+50,(Math.max(...vs)-Math.min(...vs)+45)*2.4),x=(Math.max(...us)+Math.min(...us)-w)/2,y=(Math.max(...vs)+Math.min(...vs)-w/2.4)/2
 let c=document.createElement('canvas');c.width=1200;c.height=500
 let g=c.getContext('2d'),s=1200/w
 g.fillStyle='#112737';g.fillRect(0,0,1200,500);g.drawImage(render(1),-x*s,-y*s,1000*s,hh*s);g.fillStyle='#07162355';g.fillRect(0,0,1200,500)
 function proj(p){return [(p[0]-x)*s,(p[1]-y)*s]}
 g.lineWidth=2;g.strokeStyle='#ffffff22'
 for(let a=0;a<1000;a+=31.25){g.beginPath();g.moveTo((a-x)*s,0);g.lineTo((a-x)*s,500);g.moveTo(0,(a-y)*s);g.lineTo(1200,(a-y)*s);g.stroke()}
 for(let [j,o] of shots.entries()){
 let [a,b]=proj(xy(o.lens)),[d,e]=proj(xy(o.aim)),theta=Math.atan2(e-b,d-a),length=Math.max(57,Math.hypot(e-b,d-a))
 g.save();g.translate(a,b);g.rotate(theta);g.strokeStyle=j?'#ffda7d':'#8befff';g.fillStyle=j?'#ffda7d44':'#8befff44'
 g.beginPath();g.moveTo(0,0);g.lineTo(length,-length*.22);g.lineTo(length,length*.22);g.closePath();g.fill();g.lineWidth=3;g.stroke()
 g.beginPath();g.moveTo(0,0);g.lineTo(length,0);g.stroke();g.fillStyle=g.strokeStyle;g.beginPath();g.arc(0,0,10,0,7);g.fill();g.restore()
 }
 g.textAlign='center';g.font='bold 21px monospace'
 for(let [j,p] of dots.entries()){let [a,b]=proj(p);g.fillStyle='#091b26';g.beginPath();g.arc(a,b,5,0,7);g.fill();g.fillRect(a-19,b-34,38,26);g.fillStyle='#fff2d6';g.fillText(r.ids[j],a,b-14)}
 g.fillStyle='#0a1828';g.fillRect(0,457,1200,43);g.fillStyle='#8befff';g.fillText(r.key+'-A',55,485);g.fillStyle='#ffda7d';g.fillText(r.key+'-B',135,485);g.fillStyle='#ecf0e5';g.fillText('NORTH ↑     /     GRID 250 m',975,485);return c
}
R.forEach((r,i)=>{let wrap=document.createElement('div');wrap.className='grid';let note=document.createElement('div');note.innerHTML='<small>Local plan · '+r.place+'</small><h3>Camera directions</h3><p>Cyan marks the first view and gold the second. The narrow wedges show facing direction only. Use the coordinates above to place a test camera. Check for blocked sightlines and adjust after building the paths.</p><p class=thin>'+['Keep the two bridge openings readable from L1. Preserve the western lighthouse position even if its apparent size changes.','Keep the unfinished hull between the crane and the bell. Preserve the open inland lake on the right.','The bridge deck sits above the stream. Add local flow and a wheel channel when sculpting the ravine.','Keep the prism visible above intervening mirrors. Test the beam against the ridge in the player camera.','Keep the observatory connected to the mainland. Place a garden inlet beneath M2 and keep the sphere right of the dome.','Test the approach along the full stair run. Maintain the dark centre of the rings before the finale.','The second direction is inside the rock. R4 needs a built ledge above the plunge pool and R5 needs a separate room.'][i]+'</p>';wrap.append(diagram(r,i),note);el(r.key).querySelector('.scroll').before(wrap)})

;(()=>{const T=master.production;
const B=T.buildings,A=T.assets.filter(a=>!a.id.startsWith('CHR-')),M=T.materials,reg='LBCSMKR',get=id=>A.find(a=>a.id===id),sheet=i=>'Sheet-'+String(i+1).padStart(2,'0')+'.png',btn=(id,f)=>el(id).onclick=f,download=(n,o)=>save(n,JSON.stringify(o,null,2)),csv=(name,list)=>{const k=Object.keys(list[0]);save(name,[k,...list.map(r=>k.map(c=>r[c]))].map(r=>r.map(v=>'"'+String(typeof v=='object'?JSON.stringify(v):v).replaceAll('"','""')+'"').join(',')).join('\r\n'))}
btn('fulljson',()=>download('Production.json',T));btn('partsCSV',()=>csv('Assets.csv',A));btn('buildCSV',()=>csv('Buildings.csv',B));btn('matCSV',()=>csv('Materials.csv',M))
function familyArt(pl){
 el('familypic').innerHTML=pic(pl.file)
 el('familyName').textContent=pl.families.join(' · ')
 el('familynav').innerHTML=pl.families.map(n=>'<button>'+n+'</button>').join('')
 Array.from(el('familynav').children).forEach((o,i)=>o.onclick=()=>{filterBy(pl.families[i]);location.hash='catalog'})
 btn('savefamily',()=>save(pl.file));el('platePick').value=pl.file
}
el('platePick').innerHTML=T.familyPlates.map((p,i)=>'<option value="'+p.file+'">'+(i+1)+' · '+p.families.join(' / ')+'</option>').join('')
el('platePick').onchange=e=>familyArt(T.familyPlates.find(p=>p.file===e.target.value));familyArt(T.familyPlates[0])

const captions=[
'Orchard lane · keeper wing, cottages and press above the canal. Repeat cut stone on the bridge. Reserve brass for the lamp and controls.',
'Shipyard · keep the crane, bare hull and actual cutter distinct. Let the metal bell dominate the arcade silhouette.',
'Heart Tree intake · use light greenhouse ribs and a heavier wheel support. Keep flume joints visible from the trail.',
'Plateau · separate fixed mirror bases from the fork and moving dish. The folded glider belongs at the wind school.',
'Lake · pair the blue library dome with an exposed measuring instrument. The pergola is a foreground frame.',
'Capital · preserve the monumental pylons and dark ring centre. The ring is a separate exterior assembly above the sanctuary.',
'Below the falls · relate the arch, lift and mirror through matching brass bearings. Size the lift for the Wanderer and camera.',
'Fit the door, window and arcade to the same wall datum. Use the 3 m bay plan for dimensions. Keep a return on the rear faces.',
'Use the poses for equipment placement. Keep the dark trousers and short curls from the player views. Verify the tube and glider do not occupy the same back socket.',
'Start with a daily task. Keep a clear path across each furnished room. Set a single clue within reach and leave the exit readable.',
'Preserve layered cliffs, rounded stream rock and alpine snow. Keep trees out of critical silhouettes. Vary undergrowth by moisture.']
function board(i){el('boardhero').innerHTML=pic(sheet(i));el('boardcode').textContent='Studio plate / '+(i+1)+' of 11';el('boardtitle').textContent=T.sheets[i];el('boardtxt').textContent=captions[i];btn('saveboard',()=>save(sheet(i)));el('linked').textContent=i<7?'Open district':'Open related parts';btn('linked',()=>{if(i<7){town(i);location.hash='towns'}else{filterBy(['Wall panels','Cutter','Furniture','Rock formations'][i-7]);location.hash='catalog'}})}
el('folio').innerHTML=T.sheets.map((n,i)=>`<button><img loading=lazy src="${url(sheet(i))}" alt="${n}"><span>${i+1} · ${n}</span></button>`).join('')
Array.from(el('folio').children).forEach((b,i)=>b.onclick=()=>{board(i);el('production').scrollIntoView()});board(0)
const svg=(w,h,s)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" style="background:#102b37;font-family:Arial,sans-serif"><rect width="100%" height="100%" fill="#102b37"/>${s}</svg>`
const path=(p,c='#a7c1be',w=1,fill='none')=>`<path d="M${p.map(x=>x.join(',')).join(' L')}" stroke="${c}" stroke-width="${w}" fill="${fill}"/>`,txt=(x,y,t,s=14,c='#f7deb2')=>`<text x="${x}" y="${y}" text-anchor="middle" font-size="${s}" fill="${c}">${t}</text>`,dot=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`
function svgOut(id,name){save(name+'.svg',el(id).querySelector('svg').outerHTML.replaceAll('tabindex="0"',''))}
function local(b,x,z){let a=b.yawIn*Math.PI/180;return [b.doorXZ[0]+Math.cos(a)*(x-b.doorX)+Math.sin(a)*z,b.doorXZ[1]-Math.sin(a)*(x-b.doorX)+Math.cos(a)*z]}
function shell(b,world){
 let cubes=[[b.width/2,-.1,b.depth/2,b.width,.2,b.depth]]
 for(let [x,z,X,Z] of b.segments)cubes.push([(x+X)/2,1.8,(z+Z)/2,X-x||.2,3.6,Z-z||.2])
 for(let [,,x,z] of [...b.openings,[0,0,b.doorX,0]])cubes.push([x,3,z,x%3===0?.2:1.5,1.2,x%3===0?1.5:.2])
 let lines=['o '+b.id]
 for(let [x,y,z,w,h,d] of cubes){
  for(let j of [0,1,3,2,4,5,7,6]){let X=x+((j&1)-.5)*w,Z=z+(((j>>1)&1)-.5)*d,Y=y+((j>>2)-.5)*h;if(world){[X,Z]=local(b,X,Z);Y+=b.y}
  lines.push('v '+[X,Y,Z].map(q=>q.toFixed(4)).join(' '))}
  for(let f of [[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])lines.push('f '+f.map(v=>v-8).join(' '))
 }return lines.join('\n')+'\n'
}
btn('allobj',()=>save('Skykeeper-Shells.obj',B.map(b=>shell(b,true)).join('')))
function districtMap(i,list,active,lot,outputOnly=false){
 const sites=lot?[active.site]:R[i].ids,at=id=>[P[id].x,P[id].z],pts=[...sites.map(at),...list.map(b=>b.centre)]
 let xx=pts.map(p=>p[0]),zz=pts.map(p=>p[1]),X=Math.min(...xx),Z=Math.max(...zz),dx=Math.max(...xx)-X,dz=Z-Math.min(...zz),scale=Math.min(735/(dx+60),445/(dz+60))
 const pr=([x,z])=>[400+scale*(x-X-dx/2),255+scale*(Z-z-dz/2)]
 let out='',gs=lot?10:100
 for(let v=-4600;v<=4600;v+=gs){let [x,y]=pr([v,v]);if(x>0&&x<800)out+=path([[x,0],[x,510]],'#274553');if(y>0&&y<510)out+=path([[0,y],[800,y]],'#274553')}
 if(!lot){
 let bounds=el('paper'),c=document.createElement('canvas');c.width=800;c.height=510;let g=c.getContext('2d');let [x,y]=pr([-4096,2304]);g.drawImage(render(1),x,y,8000*scale,hh*8*scale)
 out='<image width="800" height="510" opacity=".47" href="'+c.toDataURL()+'"/>'+out
 for(let r of [...D.legs,...T.optionalLinks])if(sites.includes(r.start)&&sites.includes(r.end))out+=path([pr(at(r.start)),pr(at(r.end))],['ship','lift','glide','cave'].includes(r.mode)?'#85ddfc':'#f9d58b',3)
 }
 for(let b of list){
  let p=[[0,0],[b.width,0],[b.width,b.depth],[0,b.depth],[0,0]].map(([x,z])=>pr(local(b,x,z))),[x,y]=pr(b.centre),q=pr(b.doorXZ)
  out+=path([pr(at(b.site)),q],'#ffd48a',lot?2:1)
  out+='<g class="plot" data-key="'+b.id+'" tabindex="0"><title>'+b.id+' '+b.name+'</title>'+path(p,'#f9dda9',1.3,b.id===active.id?'#cd8848':'#366273')+(lot?txt(x,y,b.id,14,'#fff')+dot(...q,4,'#fff0ae'):'')+'</g>'
 }
 for(let id of sites){let [x,y]=pr(at(id));out+=lot?dot(x,y,5,'white'):'<g class="plot" data-key="'+(list.find(b=>b.site===id)?.id||id)+'" tabindex="0">'+dot(x,y,17,id===active.site?'#a76b39':'#092131')+txt(x,y+5,id,14)+'</g>'}
 out+=txt(760,29,'N ↑',16)
 if(outputOnly)return svg(800,510,out);let node=el(lot?'lotmap':'townmap');node.innerHTML=svg(800,510,out);node.querySelectorAll('[data-key]').forEach(o=>{o.onclick=()=>{let b=B.find(b=>b.id===o.dataset.key);if(b){building(b);el('parcel').scrollIntoView()}else{choose(o.dataset.key,true);location.hash='atlas'}};o.onkeydown=e=>{if(e.key==='Enter')o.onclick()}})
}
function elevation(b){
 let w=b.width,H=b.height,sc=Math.min(640/w,330/(H+1)),x0=400-w*sc/2,yy=394,X=x=>x0+x*sc,Y=h=>yy-sc*h
 let out='',ivory='#e7ce9f',ink='#574636',blue='#234678',gold='#dbab56',wood='#995c35',roof=b.roof==='Lapis dome'?blue:b.roof==='Glass barrel'?'#7ab7bd':b.roof==='Snow vault'?'#cfdeea':b.roof==='Rock vault'?'#586571':b.roof==='Vented terrace'?'#bf8b49':'#ad5837'
 function rect(x,z,W,h,c){return '<rect x="'+X(x)+'" y="'+Y(z+h)+'" width="'+W*sc+'" height="'+h*sc+'" fill="'+c+'" stroke="'+ink+'" stroke-width="1"/>'}
 function dome(x,y,r,h,c){return '<path d="M'+X(x-r)+' '+Y(y)+' A '+r*sc+' '+h*sc+' 0 0 1 '+X(x+r)+' '+Y(y)+' Z" fill="'+c+'" stroke="'+ink+'"/>'}
 function poly(a,c){return path(a.map(([x,y])=>[X(x),Y(y)]),ink,1,c)}
 function arch(x,y,r,h,c){return rect(x-r,y,2*r,h-r,c)+dome(x,y+h-r,r,r,c)}
 function ring(x,y,r,c){return '<circle cx="'+X(x)+'" cy="'+Y(y)+'" r="'+r*sc+'" fill="none" stroke="'+c+'" stroke-width="'+Math.max(2,sc*.18)+'"/>'}
 for(let z=0;z<H;z+=3.6)out+=path([[28,Y(z)],[762,Y(z)]],'#274452')+txt(32,Y(z)-4,z.toFixed(1),11)
 let half=w/2,main=b.id.endsWith('01'),k=b.id[0]
 out+=rect(0,0,w,3.6,ivory)
 for(let [j,t] of b.frontBays.entries()){let x=j*3+1.5;out+=rect(j*3,0,.13,3.6,'#b8a47e')
 if(t==='WAL-02'){out+=rect(x-.75,0,1.5,2.4,blue)+dome(x,2.4,.75,.55,blue)+ring(x,1.3,.18,gold)}
 if(t==='WAL-03'){out+=arch(x,.85,.75,1.8,'#3f6477')+rect(x-.05,.85,.1,1.8,gold)+rect(x-.94,.72,1.88,.14,'#fff0cd')}
 }
 out+=rect(-.15,3.43,w+.3,.2,'#ffe6b8')
 if(main&&'LBS'.includes(k)){
 let h=H-3.6,r=k==='B'?3.6:2.6
 out+=poly([[0,3.6],[w,3.6],[w-2,5],[2,5],[0,3.6]],roof)
 out+=poly([[half-r-1,3.6],[half+r+1,3.6],[half+r,h-1],[half-r,h-1],[half-r-1,3.6]],ivory)
 for(let y=6;y<h-6;y+=4)out+=arch(half,y,.34,1.5,ink)
 out+=rect(half-r-.3,h-1,2*r+.6,.5,gold)
 if(k==='B'){out+=arch(half,h-6,2,4.7,ink)+poly([[half-1.5,h-5],[half-.7,h-2.5],[half+.7,h-2.5],[half+1.5,h-5]],gold)+ring(half,h-8,1.65,gold)+dome(half,h-.5,r,4.1,blue)}
 if(k==='L')out+=ring(half,H-2,1.95,gold)+dot(X(half),Y(H-2),sc*.68,'#fff5bd')
 if(k==='S')out+=poly([[half-r,h-.5],[half,H],[half+r,h-.5]],'#b6ecf1')
 }else if(main&&k==='K'){
 out+=rect(w*.12,3.6,w*.76,2.4,ivory);for(let a of [4.5,12,18])out+=ring(half,24,a,gold);out+=rect(half-.1,6,.2,36,gold)
 }else if(/dome|vault|barrel/i.test(b.roof)){
 out+=dome(half,3.6,half,H-3.6,roof)
 for(let q of [.28,.62])out+='<path d="M'+X(half-half*q)+' '+Y(3.6)+' A '+half*q*sc+' '+(H-3.6)*sc+' 0 0 1 '+X(half+half*q)+' '+Y(3.6)+'" stroke="'+gold+'" stroke-width="2" fill="none"/>'
 }else if(b.roof==='Shed roof'){out+=poly([[-.2,3.6],[w+.2,3.6],[w+.2,H],[-.2,3.6]],roof)}
 else if(b.roof==='Vented terrace'){out+=rect(0,3.6,w,H-3.6,ivory);for(let j=0;j<w/3;j++)out+=rect(3*j+.6,H-1.4,1.8,.8,ink)}
 else {out+=poly([[-.25,3.6],[half,H],[w+.25,3.6],[-.25,3.6]],roof);out+=path([[X(.1),Y(3.6)],[X(half),Y(H-.2)],[X(w-.1),Y(3.6)]],wood,3)}
 let dx=b.doorX
 if(/loggia|porch|threshold/.test(b.front))for(let offset of [-1.25,1.25])out+=rect(dx+offset-.12,0,.24,2.95,ivory)
 out+=rect(dx-1.48,2.95,2.96,.18,gold)+txt(X(dx),420,'↑',21)+txt(400,452,b.id+'    /    '+w+' m frontage    /    '+H+' m envelope',16)
 return svg(800,475,out)
}

function floor(b,outputOnly=false){
 let s=Math.min(680/b.width,399/b.depth),p=(x,z)=>[400+(x-b.width/2)*s,451-z*s],out=''
 for(let i=0;i<b.width;i+=3)out+=path([p(i,0),p(i,b.depth)],'#33505c')
 for(let i=0;i<b.depth;i+=3)out+=path([p(0,i),p(b.width,i)],'#33505c')
 for(let [j,r] of b.rooms.entries()){
  let [x,z,w,d]=r.rect,[X,Y]=p(x+w/2,z+d/2)
  if(r.label===b.main)out+=path([p(x,z),p(x+w,z),p(x+w,z+d),p(x,z+d)],'none',0,'#624933')
  out+=txt(X,Y-4,r.label,Math.min(18,w*s*1.6/r.label.length),r.label===b.main?'#ffda8d':'#d7eced')+txt(X,Y+19,w+' × '+d+' m',14)
 }
 for(let [x,z,X,Z] of b.segments)out+=path([p(x,z),p(X,Z)],'#e8e0ca',4)
 for(let [,,x,z] of b.openings)out+=dot(...p(x,z),4,'#76e0d8')
 let [x,y]=p(b.doorX,0);out+=txt(x,y+32,'↑ ENTRY',16)+txt(400,29,b.width+' m  ×  '+b.depth+' m     /     '+b.id,17)
 if(outputOnly)return svg(800,510,out);el('floor').innerHTML=svg(800,510,out)
 el('facade').innerHTML=elevation(b);btn('frontSVG',()=>svgOut('facade',b.id+'-front'))
 el('shellline').innerHTML='<small>Frontage schedule · left to right</small><h3>'+b.frontBays.map(k=>get(k).name).join(' · ')+'</h3><p>Start the entry bay at '+(b.doorX-1.5)+' m. Keep 1.5 m of clear width centred at '+b.doorX+' m. The elevation tests the silhouette. Use the artist plate for finishes and the plan for door geometry.</p><p>Fit tall moving parts above the occupied room. The OBJ includes the open shell and lintels only.</p>'
}
const townText=['Follow the orchard canal to the market. Keep the western lighthouse and mooring apart from the village. River stores occupy the lower landing.','A working shore runs from crane to slipway and through the market arcade to the bell. Keep the curve of the lake open. The pass is a separate outpost.','The glasshouses sit upstream from the wheel. Cross on the footbridge and climb to the tree. The canopy should hide the rim until the last bend.','Place workshops below the optics. Keep the mirror axis free of roofs. The glider shelf opens south toward Cloudwood.','The jetty and gardens frame the dome across a sheltered inlet. Maintain the landward connection and keep the armillary on its own terrace.','Build terraces from petitioners at the outer forum to private controls above the stairs. Place the departure court behind the ring axis.','Use three elevations. The rim, the exposed gate and the underground gallery share a plan projection. Use the inclined lift for the return.']
let current=0,block=[]
function town(i){
 current=i;block=B.filter(b=>b.site[0]===reg[i]);el('townName').textContent=R[i].name+' · '+block.length+' buildings';el('townWhy').textContent=townText[i];el('townref').href='#'+reg[i]
 el('houselist').innerHTML=block.map(b=>'<button>'+b.id+' · '+b.name+'   /   '+b.site+'</button>').join('')
 Array.from(el('houselist').children).forEach((o,j)=>o.onclick=()=>{building(block[j]);el('parcel').scrollIntoView()})
 Array.from(el('townnav').children).forEach((o,j)=>o.classList.toggle('on',i===j))
 btn('districtobj',()=>save(reg[i]+'-district.obj',block.map(b=>shell(b,true)).join('')));btn('townsvg',()=>svgOut('townmap',reg[i]+'-plan'));building(block[0])
}
function building(b){
 let group=block.filter(x=>x.site===b.site)
 districtMap(current,block,b,false);districtMap(current,group,b,true);floor(b)
 Array.from(el('houselist').children).forEach((o,j)=>o.classList.toggle('on',block[j]===b))
 el('buildingname').textContent=b.id+' · '+b.name;el('buildingnote').textContent=b.main+' — '+b.story+'.'
 el('hubname').textContent=b.site+' · '+P[b.site].name+' / '+group.length+' parcels'
 el('rooms').textContent='Gold marks the main room. Cyan dots mark 1.5 m openings. Entry faces the street. The plan rotates with the building.'
 el('buildingdetails').innerHTML=`<div class=three><div class=box><small>Street door · XYZ</small><h3>${b.doorXZ[0]}, ${b.y}, ${b.doorXZ[1]}</h3><p>Inward yaw ${b.yawIn}° · ${b.foundation}. Terrain Y ${b.terrain} m · ${b.gradeReview}. ${b.maxRelief===null?'Model a dedicated underground or cliff floor.':'Maximum sampled grade difference '+b.maxRelief+' m.'}</p></div><div class=box><small>Silhouette</small><h3>${b.roof}</h3><p>${b.layout} · ${b.front} · ${b.height} m target height. ${b.exteriorBays} exterior bays. ${b.width*b.depth} m² gross ground floor.</p></div><div class=box><small>Story feature · ${b.feature}</small><h3>${get(b.feature).name}</h3><p>${b.status}. Test prop placement, step height, moving parts and line of sight in Unity.</p></div></div><details><summary>Shell takeoff and feature allowance</summary>${table(['Part','Module','Quantity'],Object.entries(b.kit).map(([k,n])=>[k,get(k).name,n]).concat(b.dressing.map(k=>[k,get(k).name,'Optional dressing'])))}</details>`
 el('buildingdetails').insertAdjacentHTML('beforeend','<div class=crumbs>'+[...Object.keys(b.kit),...b.dressing].map(k=>'<a href="#item-'+k+'">'+k+' · '+get(k).name+'</a>').join('')+'</div>');btn('oneobj',()=>save(b.id+'.obj',shell(b,false)));btn('recipe',()=>download(b.id+'.json',b));btn('planSVG',()=>svgOut('floor',b.id));btn('plotSVG',()=>svgOut('lotmap',b.site));btn('focuspart',()=>{filterBy('',b.feature);location.hash='catalog'});el('mapback').href='#site-'+b.site
}
el('townnav').innerHTML=R.map(r=>'<button>'+r.name+'</button>').join('')
Array.from(el('townnav').children).forEach((o,i)=>o.onclick=()=>town(i));town(0)
const mat=a=>M.find(m=>m.id===a.material)
function drawing(a,mini=false){
 let [w,h,d]=a.dims,s=Math.min(305/w,183/h,158/d),x=225-w*s/2,y=235-h*s,z=515-d*s/2,c=mat(a).color
 let out=txt(225,28,'FRONT    /    '+w+' m',17)+txt(515,28,'SIDE    /    '+d+' m',17)
 function box(x,y,w,h,col=c){
 return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+col+'" stroke="#f3dfb9" stroke-width="1.6"/>'}
 for(let i=0;i<=600;i+=25)out+=path([[i,43],[i,245]],'#21414f')
 for(let i=45;i<=245;i+=25)out+=path([[50,i],[610,i]],'#21414f')
 out+=box(x,y,w*s,h*s)+box(z,y,d*s,h*s)+path([[33,y],[33,235]],'#fce2a8')+txt(37,260,h+' m',15)
 let g=a.id.split('-')[0],q=Number(a.id.slice(-2)),X=w*s,Y=h*s
 let shape=''
 if(g==='WAL'&&[2,3,4,5,11].includes(q)||g==='WIN'||g==='DOR'){
 let i=q===3?.24:.18,t=q===3?.74:1
 shape='<path d="M'+i+' '+t+' V.45 Q.5 -.08 '+(1-i)+' .45 V'+t+'Z" fill="#142c38" stroke="#ffe3b1" stroke-width=".012"/>'
 if(g!=='WAL')shape+=path([[.5,.2],[.5,t]],'#d5b987',.018)
 }else if(['PIE','TRM','BAL','BRG'].includes(g)){
 for(let i of [.07,.16,.83,.93])shape+=path([[0,i],[1,i]],'#fce7be',.014)
 }else if(['GEA','AST','HYD','IMP','RIG','RFT','OPT'].includes(g)&&/wheel|ring|gear|orb|dial|disc|drum|sphere|pulley|mirror|bearing|iris|rotor|governor|valve/i.test(a.name)){
 shape='<circle cx=".5" cy=".5" r=".46" fill="#182f38" stroke="#efc47b" stroke-width=".055"/><circle cx=".5" cy=".5" r=".09" fill="#ffe4aa"/>'
 for(let q=0;q<8;q++)shape+=path([[.5,.5],[.5+.46*Math.cos(Math.PI*q/4),.5+.46*Math.sin(Math.PI*q/4)]],'#f4c888',.02)
 }else if(g==='STR'&&[1,2,3,6,7,8,9,10].includes(q)){for(let i=1;i<12;i++)shape+=path([[0,i/12],[1,i/12]],'#e0c899',.012)}
 if(shape)out+='<g transform="translate('+x+' '+y+') scale('+X+' '+Y+')">'+shape+'</g>'
 out+=txt(325,272,a.id+'    /    '+a.name,17)
 if(mini)return svg(650,292,out)
 return svg(650,352,out+txt(325,307,a.basis.toUpperCase()+'    ·    '+a.material+'    ·    '+a.primaryMaterial,15)+txt(325,334,'Nominal bounds in metres   /   size diagram only',14,'#afccca'))
}
let results=A,pageNo=0
function part(a){
 const styleFile=sheet(a.sheet)

 el('partDetail').innerHTML=`<div class=studio><div><div id=diagramPart>${drawing(a)}</div><div class=row><button id=saveDraw>↓ Sizing SVG</button><button id=showKit>Style sheet</button><button id=showFamily>Family study</button><button id=showMat>Material</button></div></div><div class=artbox><small>${a.id} · ${a.owner}</small><h3>${a.name}</h3><p>${a.group} · ${a.site==='A'?'Shared':a.site+' / '+P[a.site].name}</p><b>${a.dims.join(' × ')} m · W × H × D</b><p>${a.pivot}. ${a.collision}</p><div class=ax>LOD 0 / 1 / 2 · ${a.triangles}<br>${a.texture}</div><div class=crumbs><a target="_blank" rel="noopener" href="art/${styleFile}">Open ${styleFile.slice(0,-4)} ↗</a><a target="_blank" rel="noopener" href="art/${a.familyPlate}">Open ${a.familyPlate.slice(0,-4)} ↗</a><a href="asset-references.csv" download>Reference register ↓</a></div><p class=thin>${mat(a).recipe}. ${a.uses.length?('Scheduled in '+a.uses.length+' shell recipes. '+a.uses.slice(0,6).join(', ')+(a.uses.length>6?' …':'')):'Place during the dedicated system or dressing pass.'}</p></div></div>`
 btn('showFamily',()=>{familyArt(T.familyPlates.find(p=>p.file===a.familyPlate));location.hash='families'});el('partDetail').insertAdjacentHTML('beforeend','<div class=crumbs>'+[...new Set([...a.uses,...a.dressingIn])].slice(0,10).map(k=>'<a href="#house-'+k+'">'+k+'</a>').join('')+'</div>');btn('saveDraw',()=>svgOut('diagramPart',a.id));btn('showKit',()=>{board(a.sheet);location.hash='production'});btn('showMat',()=>{location.hash='mat'+a.material})
}
function cards(){
 let batch=results.slice(pageNo*12,pageNo*12+12)
 el('cards').innerHTML=batch.map(a=>`<button><small>${a.id}</small>${drawing(a,true)}<strong>${a.name}</strong>${a.dims.join(' × ')} m</button>`).join('')
 Array.from(el('cards').children).forEach((o,i)=>o.onclick=()=>{part(batch[i]);el('partDetail').scrollIntoView()})
 el('pager').textContent=results.length?'Page '+(pageNo+1)+' / '+Math.ceil(results.length/12):'No matching parts'
 el('backpage').disabled=!pageNo;el('nextpage').disabled=(pageNo+1)*12>=results.length
 el('count').textContent=results.length+' / 492'
}
function filter(){
 let q=el('search').value.trim().toLowerCase()
 results=A.filter(a=>(!el('family').value||a.group===el('family').value)&&(!el('kind').value||a.kind===el('kind').value)&&[a.name,a.group,a.material,a.site,a.id,a.owner,a.primaryMaterial,...a.uses].join(' ').toLowerCase().includes(q))
 pageNo=0;cards();if(results.length)part(results[0]);else el('partDetail').textContent='Try another family or clear filters.'
}
function filterBy(f='',q=''){el('family').value=f;el('search').value=q;el('kind').value='';filter()}
for(let [id,k,label] of [['family','group','All families'],['kind','kind','All types']]){el(id).innerHTML='<option value="">'+label+'</option>'+[...new Set(A.map(a=>a[k]))].sort().map(x=>'<option>'+x+'</option>').join('');el(id).onchange=filter}
btn('clear',()=>filterBy());el('search').oninput=filter;btn('backpage',()=>{pageNo--;cards();el('cards').scrollIntoView({block:'center'})});btn('nextpage',()=>{pageNo++;cards();el('cards').scrollIntoView({block:'center'})})
el('swatches').innerHTML=M.map(m=>`<button id="mat${m.id}"><div class=sw style="background:${m.color}"></div><small>${m.id} · ${m.color}</small><strong>${m.name}</strong>M ${m.metal} · S ${m.smooth} · ${m.tile} m<br><br>${m.recipe}.</button>`).join('')
M.forEach(m=>btn('mat'+m.id,()=>{filterBy('',m.id);location.hash='catalog'}));filter()

const masterIndex=[]
const jobs=[
['Flight & ship','FORGE','Keep player control through the storm. Test sail, wing deployment, berthing and recall on one cutter.','play','Adventure'],
['World & geography','ATLAS','Check ridge continuity, grades, water levels and sightlines. Review cliff entrances separately from the surface mesh.','terrain','Terrain'],
['Art & materials','IRIS + AETHER','Match the player silhouette, stone, brass and sky. Verify doors at player height and optics in daylight.','production','Artist sheets'],
['Story & direction','MUSE','Stage the opening handoff and the last sunrise. Attach memories to working objects along the path.','places','Scene register'],
['Audio & atmosphere','MUSE + AETHER','Carry wind, sail and water through the reveal. Use authorized audio. Give every essential sound a visible counterpart.','play','Story and sound'],
['Integration & Mac QA','CORE','Integrate accepted source. Reproduce saves, crossings and frame times on the target Mac. Independent review is optional.','tech','Unity data']]
el('roleGrid').innerHTML=jobs.map(([n,who,t,id,title])=>`<div class=box><small>${who}</small><h3>${n}</h3><p>${t}</p><a href="#${id}">${title} →</a></div>`).join('')
el('districtIndex').innerHTML=table(['Region','Sites','Buildings','Rooms','Reference','Authoring'],R.map((r,i)=>{
 const g=B.filter(b=>b.site[0]===r.key)
 return [r.name,r.ids.map(k=>`<a href="#site-${k}">${k}</a>`).join(' · '),g.length,g.reduce((s,b)=>s+b.rooms.length,0),`<a href="#${r.key}">Shots</a> · <a href="#plate-${i}">Art</a>`,`<a href="#district-${r.key}">Town plan →</a>`]
}))
function addRecord(k,t,s,link){masterIndex.push({k,t,s,link,text:(k+' '+t+' '+s).toLowerCase()})}
for(const link of document.querySelectorAll('#sections a')){
 const key=link.hash.slice(1)
 if(!['atlas','desk','play','tech','handoff','assembly','roles'].includes(key))addRecord('§',link.textContent,link.parentNode.querySelector('strong').textContent,key)
}
for(let [id,title] of Object.entries({atlas:'World map',desk:'Team guide and work areas',play:'Story, music and gameplay',tech:'Unity terrain import',handoff:'Developer downloads',assembly:'Procedural assembly',roles:'Studio review'}))addRecord('§',title,'Guide',id)
R.forEach((r,i)=>{addRecord(r.key,r.name,'District','district-'+r.key);for(const k of r.ids)addRecord(k,P[k].name,r.name+' · Site','site-'+k)})
D.cameras.forEach(c=>addRecord(c.id,c.source.split('.')[0],'Camera · '+c.anchor,c.anchor[0]))
B.forEach(b=>addRecord(b.id,b.name,b.site+' · '+b.main,'house-'+b.id))
A.forEach(a=>addRecord(a.id,a.name,a.group+' · '+a.primaryMaterial,'item-'+a.id))
M.forEach(m=>addRecord(m.id,m.name,'Material','mat'+m.id))
T.sheets.forEach((s,i)=>addRecord('Art '+(i+1),s,'Studio plate','plate-'+i))
T.familyPlates.forEach((f,i)=>addRecord('Kit '+(i+1),f.families.join(' / '),'Family study','kit-'+i))
function moveTo(id){el(id)?.scrollIntoView({block:'start'})}
function visit(){
 let hash=location.hash.slice(1),[type,k,siteId]=hash.split('-'),key=hash.slice(type.length+1)
 if(type==='site'&&P[k]){choose(k,true);moveTo('atlas')}
 else if(type==='district'&&reg.includes(k)&&k){town(reg.indexOf(k));let b=B.find(x=>x.site===siteId);if(b){building(b);moveTo('parcel')}else moveTo('towns')}
 else if(type==='house'){let b=B.find(x=>x.id===key);if(b){town(reg.indexOf(key[0]));building(b);moveTo('parcel')}}
 else if(type==='item'&&get(key)){filterBy('',key);moveTo('catalog')}
 else if(type==='plate'&&T.sheets[+k]){board(+k);moveTo('production')}
 else if(type==='kit'&&T.familyPlates[+k]){familyArt(T.familyPlates[+k]);moveTo('families')}
}
window.addEventListener('hashchange',visit);if(location.hash)requestAnimationFrame(visit)
function searchMaster(){
 const q=el('needle').value.trim().toLowerCase(),list=masterIndex.filter(a=>q.split(/\s+/).every(t=>a.text.includes(t))).sort((a,b)=>Number(b.k.toLowerCase()===q)-Number(a.k.toLowerCase()===q))
 el('tally').textContent=list.length>40?('Showing first 40 of '+list.length):list.length+' matches'
 el('matches').innerHTML=list.slice(0,40).map(x=>`<button><b>${x.k} &nbsp; ${x.t}</b><span>${x.s} →</span></button>`).join('')
 Array.from(el('matches').children).forEach((o,i)=>o.onclick=()=>{el('findBox').close();let h=list[i].link;if(location.hash==='#'+h){moveTo(h);visit()}else location.hash=h})
}
btn('openFind',()=>{el('findBox').showModal();el('needle').value='';searchMaster();el('needle').focus()})
btn('closeFind',()=>el('findBox').close());el('needle').oninput=searchMaster
el('needle').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();el('matches').firstChild?.click()};if(e.key==='ArrowDown')el('matches').firstChild?.focus()}
window.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(!el('viewer').open)el('openFind').click()}})
const bundle={edition:'Skykeeper Refresh 1.2',stage:'Planning / untested Unity blockout',world:{...D,story,order},production:T,workAreas:jobs,links:masterIndex.map(({text,...v})=>v)}
btn('masterjson',()=>download('Skykeeper-1.2.json',bundle))
const utf=new TextEncoder(),crcTable=Uint32Array.from({length:256},(_,i)=>{for(let j=0;j<8;j++)i=(i>>>1)^((i&1)?0xedb88320:0);return i>>>0})
function crc32(arr){let x=-1;for(let j=0;j<arr.length;j++)x=crcTable[(x^arr[j])&255]^(x>>>8);return (x^-1)>>>0}
function archive(){
 let blocks=[],dir=[],offset=0,ds=0,count=0
 function header(size,v16,v32){let a=new Uint8Array(size),v=new DataView(a.buffer);for(let [k,n] of Object.entries(v16))v.setUint16(+k,n,true);for(let [k,n] of Object.entries(v32))v.setUint32(+k,n,true);return a}
 const date=(46<<9)+(12<<5)+15
 return {put(name,data){
 const p=utf.encode(name),b=typeof data==='string'?utf.encode(data):data,crc=crc32(b),sz=b.length
 let h=header(30,{4:20,6:2048,12:date,26:p.length},{0:0x04034b50,14:crc,18:sz,22:sz})
 let c=header(46,{4:20,6:20,8:2048,14:date,28:p.length},{0:0x02014b50,16:crc,20:sz,24:sz,42:offset})
 blocks.push(h,p,b);dir.push(c,p);ds+=46+p.length;offset+=30+p.length+sz;count++
 },finish(){return new Blob([...blocks,...dir,header(22,{8:count,10:count},{0:0x06054b50,12:ds,16:offset})],{type:'application/zip'})},count:()=>count}
}
function rows(list){let cols=Object.keys(list[0]);return [cols,...list.map(r=>cols.map(k=>r[k]))].map(r=>r.map(v=>'"'+String(typeof v==='object'?JSON.stringify(v):v).replaceAll('"','""')+'"').join(',')).join('\r\n')}
async function pack(full){
 const label=el('progress'),z=archive(),pause=()=>new Promise(r=>setTimeout(r,10))
 el('allkit').disabled=el('compact').disabled=true
 try{
 label.textContent='Preparing registers and terrain…';await pause()
 z.put('README.txt',`SKYKEEPER REFRESH   /   MASTER 1.2
This export is a planning snapshot. Review the atlas at https://dpine8302.github.io/Skykeeper/.
Start with Skykeeper.json for the complete ID system. Work areas are proposals.
Schedules link site IDs to rooms, resources and shots. Use the district plans for orientation.
OBJ files in Shells use local metres from front left. World.obj uses project coordinates, +Y up.
All shells have empty interiors. They need fitting, materials, collision and Play Mode testing.
SVG drawings are diagrams. Design references show families, not a one-to-one item index.
Terrain starts at (-4096,0,-2304). Size 8192 x 1600 x 4608. 1025 samples per axis.
Relief and water are little-endian uint16 from southwest, row order south to north.
Y = sample * 1600 / 65535. Land.u8 has one byte per vertex. Water zero means dry.
Use separate cave geometry. First test storm controls, then sailing and flight with one ship.
${full?'Original PNGs are in Art.':'This lightweight package omits PNG files. The master HTML retains the images.'}`)
 z.put('Skykeeper.json',JSON.stringify(bundle,null,2))
 for(let [n,l] of Object.entries({Assets:A,Buildings:B,Materials:M,Sites:Object.entries(P).map(([id,p])=>({id,...p})),Shots:D.cameras,Route:D.legs,Rooms:B.flatMap(b=>b.rooms.map((r,i)=>({building:b.id,room:i,site:b.site,...r}))) }))z.put('Schedules/'+n+'.csv',rows(l))
 for(let k of codes)z.put('Terrain/'+k,bytes(k))
 z.put('World.obj',B.map(b=>shell(b,true)).join(''))
 for(let b of B){z.put('Shells/'+b.id+'.obj',shell(b,false));z.put('Plans/'+b.id+'.svg',floor(b,true));z.put('Elevations/'+b.id+'.svg',elevation(b))}
 for(let a of A)z.put('Dimensions/'+a.id+'.svg',drawing(a))
 label.textContent='Drawing the districts and parcels…';await pause()
 for(let [i,r] of R.entries()){let g=B.filter(b=>b.site[0]===r.key);z.put('Districts/'+r.key+'.svg',districtMap(i,g,g[0],false,true));for(let id of r.ids){let h=g.filter(b=>b.site===id);if(h.length)z.put('Parcels/'+id+'.svg',districtMap(i,h,h[0],true,true))}}
 if(full){let arts=Object.keys(F).filter(k=>k.endsWith('.png'));for(let [i,k] of arts.entries()){label.textContent='Including original '+(i+1)+' of '+arts.length+'…';if(i%3===0)await pause();z.put('Art/'+k,await getBinary(F[k]))}}
 let blob=z.finish();save('Skykeeper-'+(full?'Full':'Technical')+'-1.2.zip',blob);label.textContent=z.count()+' files · '+(blob.size/1048576).toFixed(1)+' MiB · download requested'
 }catch(e){label.textContent='Export stopped. '+e.message;console.error(e)}
 finally{el('allkit').disabled=el('compact').disabled=false}
}
btn('allkit',()=>pack(true));btn('compact',()=>pack(false))

})();
