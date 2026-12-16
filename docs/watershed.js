async function openWatershed(addRecord) {
  const $=id=>document.getElementById(id)
  const selection=(hash)=>history.replaceState(null,'','#'+hash)
  const format=value=>Number(value).toLocaleString('en-US')
  const metres=value=>Number(value).toFixed(2)+' m'
  const option=(id,label,value)=>$(id).add(new Option(label,value))
  const stats=(id,data)=>$(id).innerHTML=data.map(([v,label])=>'<div><b>'+v+'</b>'+label+'</div>').join('')
  const toggle=(button,value)=>{
    button.setAttribute('aria-pressed',String(value))
    button.classList.toggle('on',value)
  }
  function button(id,text,active,act) {
    const b=document.createElement('button')
    b.textContent=text
    toggle(b,active)
    b.onclick=act
    $(id).append(b)
  }
  const file=async name=>(await request('watershed/'+name+'.json')).json()
  let views, record, data
  try {
    ;[views,record,data]=await Promise.all(['views','record','survey'].map(file))
  } catch(e) {
    document.querySelectorAll('section.ws').forEach(s=>s.innerHTML='<p>Terrain survey unavailable. <a href="">Reload the atlas</a></p>')
    console.error(e)
    return
  }
  const {tiles,river,walks}=data
  const versions=Object.keys(record.commits).reverse()
  const framePath=(v,id)=>'w'+v+'/'+id+'.webp'
  let index=0, selectedFrame=52, version='9'
  views.forEach((v,i)=>{
    option('framePick',v.name,i)
    addRecord('W9',v.name,'Unity view','terrain-'+v.id)
  })
  for(const n of [52,59,41,45,67,68]) {
    const view=views.find(v=>v.id===n)
    const a=document.createElement('a')
    a.href='#terrain-'+n
    a.innerHTML='<img loading="lazy" src="watershed/w9/'+n+'.webp" alt="">'+view.name
    $('frameChoices').append(a)
  }
  function show(i,frame,v,save=true) {
    index=(i+views.length)%views.length
    const view=views[index]
    selectedFrame=Object.hasOwn(view.layers,frame)?Number(frame):view.id
    version=versions.includes(v)&&record.frames[framePath(v,selectedFrame)]?v:'9'
    if(save)selection('terrain-'+selectedFrame+'-'+version)
    const path='watershed/'+framePath(version,selectedFrame)
    $('framePick').value=index
    $('frameName').textContent=view.name
    $('frameTag').textContent='W'+version+' · '+view.layers[selectedFrame]
    $('frameNumber').textContent='View '+(index+1)+' of '+views.length+' · Unity Play Mode'
    $('frameImage').alt=view.name+' · '+$('frameTag').textContent
    $('frameImage').src=$('frameSave').href=$('frameLink').href=path
    $('frameSave').download='Skykeeper-W'+version+'-'+selectedFrame+'.webp'
    $('frameNote').textContent=version==='9'?view.note:'Earlier Unity study. Switch back to Watershed 9 to see the latest measurements.'
    $('frameCut').hidden=view.cut===undefined
    if(view.cut!==undefined)$('frameCut').href='#river-'+view.cut
    for(const id of ['frameVersions','frameModes'])$(id).replaceChildren()
    for(const rev of versions)if(record.frames[framePath(rev,selectedFrame)]){
      button('frameVersions','W'+rev,rev===version,()=>show(index,selectedFrame,rev))
    }
    for(const [id,label] of Object.entries(view.layers)) {
      if(record.frames[framePath(version,id)])button('frameModes',label,+id===selectedFrame,()=>show(index,id,version))
    }
    for(const choice of $('frameChoices').children)choice.classList.toggle('ws-selected',choice.hash==='#terrain-'+view.id)
  }
  $('framePrev').onclick=()=>show(index-1,undefined,version)
  $('frameNext').onclick=()=>show(index+1,undefined,version)
  $('framePick').onchange=e=>show(+e.target.value,undefined,version)

  const legend=['0–10°','10–20°','20–30°','30–45°','45–60°','Over 60°']
  const palette=['#20666b','#5ca18e','#bad2a2','#e7b665','#e07247','#d94352']
  $('slopeKey').innerHTML=legend.map((t,i)=>'<span><i style="background:'+palette[i]+'"></i>'+t+'</span>').join('')
  const map=$('slopeMap'), pen=map.getContext('2d')
  const rasters={}
  let old, loading, mode='9', grid=true
  let point=[1938,-511.875], pinned=false, zoom=1, left=0, top=0
  function magnify(factor) {
    zoom=factor
    const clamp=n=>Math.min(1-1/zoom,Math.max(0,n-.5/zoom))
    left=clamp((point[0]+4096)/8192)
    top=clamp((2304-point[1])/4608)
    toggle($('slopeZoom'),zoom>1)
    $('slopeZoom').textContent=zoom===1?'8× detail':'Whole map'
  }
  function heatmap(words) {
    const c=document.createElement('canvas')
    c.width=c.height=2048
    const ctx=c.getContext('2d'), img=ctx.createImageData(2048,2048)
    const rgb=palette.map(s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)))
    for(let j=0;j<2048;j++)for(let i=0;i<2048;i++) {
      const a=Relief.slope(words,i,j)
      if(a<0)continue
      const color=rgb[a<10?0:a<20?1:a<30?2:a<45?3:a<=60?4:5]
      const k=((2047-j)*2048+i)*4
      img.data[k]=color[0]; img.data[k+1]=color[1]; img.data[k+2]=color[2]; img.data[k+3]=255
    }
    ctx.putImageData(img,0,0)
    return c
  }
  function drawSlopes() {
    if(!old)return
    pen.fillStyle='#102431'
    pen.fillRect(0,0,2048,1152)
    pen.imageSmoothingEnabled=zoom===1
    const paint=n=>pen.drawImage(rasters[n],left*2048,top*2048,2048/zoom,2048/zoom,0,0,2048,1152)
    paint(mode==='8'?8:9)
    const split=mode==='split'
    if(split) {
      const x=Math.round(2048*$('slopeSplit').value/100)
      pen.save()
      pen.beginPath();pen.rect(0,0,x,1152);pen.clip()
      paint(8)
      pen.restore()
      pen.fillStyle='white';pen.fillRect(x-2,0,4,1152)
    }
    if(grid){
      pen.strokeStyle='#fff6';pen.lineWidth=1.35;pen.fillStyle='#fff';pen.font='bold 26px system-ui'
      for(let r=0;r<9;r++)for(let c=0;c<16;c++){
        const x=(c*128-left*2048)*zoom, y=(r*128-top*1152)*zoom
        pen.strokeRect(x,y,128*zoom,128*zoom)
        if(zoom>1)pen.fillText(String.fromCharCode(65+c)+(r+1),x+10,y+32)
        else if(!r||!c)pen.fillText(!r?String.fromCharCode(65+c):r+1,x+10,y+32)
      }
    }
    $('slopeLabel').textContent=split?'W8  /  W9':'W'+mode
    $('slopeSplit').hidden=!split
    toggle($('slopeGrid'),grid)
    for(const b of $('slopeModes').children) toggle(b,b.dataset.mode===mode)
    $('slopeVersion').textContent=split?'Watershed 8 → 9':'Watershed '+mode
    const pair=(before,after)=>split?before+' → '+after:mode==='9'?after:before
    stats('slopeNumbers',[[pair('79.45°','57.06°'),'Peak outside the gorge'],[pair('988','0'),'Cells above 60° outside it'],
      [pair('479','0'),'Edge turns over 90°'],[pair('38.67°','38.24°'),'Peak along the rim']])
  }
  function locate(dot,x,z) {
    dot.style.left=(x+4096)/8192*100+'%'
    dot.style.top=(2304-z)/4608*100+'%'
  }
  function inspect(x,z) {
    if(!old)return
    const i=Math.min(2047,Math.max(0,Math.floor((x+4096)/4)))
    const j=Math.min(2047,Math.max(0,Math.floor((z+2304)/2.25)))
    x=i*4-4094; z=j*2.25-2302.875
    point=[x,z]
    const tile=Relief.tile(x,z)
    const a=Relief.slope(old,i,j), b=Relief.slope(Relief.ground,i,j)
    $('slopeRead').textContent='X '+x+' · Z '+z+' · '+(b<0?'Cloud sea':'W8 '+a.toFixed(2)+'° → W9 '+b.toFixed(2)+'°')
    $('slopeTile').textContent='Tile '+tile+' →'
    $('slopeTile').href='#tiles-'+tile
    $('slopeDot').style.left=((x+4096)/8192-left)*zoom*100+'%'
    $('slopeDot').style.top=((2304-z)/4608-top)*zoom*100+'%'
  }
  function move(e){
    const r=map.getBoundingClientRect()
    inspect((left+(e.clientX-r.left)/r.width/zoom)*8192-4096,2304-(top+(e.clientY-r.top)/r.height/zoom)*4608)
  }
  map.onpointermove=e=>{if(!pinned)move(e)}
  map.onclick=e=>{pinned=true;move(e)}
  $('slopeZoom').onclick=()=>{
    pinned=true
    magnify(zoom===1?8:1)
    drawSlopes()
    inspect(...point)
  }
  for(const b of $('slopeModes').children)b.onclick=()=>{
    mode=b.dataset.mode;selection('slopes-'+mode);drawSlopes()
  }
  $('slopeGrid').onclick=()=>{grid=!grid;drawSlopes()}
  $('slopeSplit').oninput=drawSlopes
  async function compare(requested) {
    mode=['8','split','9'].includes(requested)?requested:'9'
    if(!old){
      $('slopeLabel').textContent='Loading both surveys…'
      try {
        loading ||= Relief.previous()
        const prior=await loading
        if(!old){
          rasters[9]=heatmap(Relief.ground)
          rasters[8]=heatmap(prior)
          old=prior
        }
      } catch(e){
        loading=null
        $('slopeLabel').textContent='Comparison unavailable. Reload to retry.'
        console.error(e)
        return
      }
    }
    drawSlopes()
    inspect(...point)
  }

  const reaches={source:'Source tarn',ice:'Ice channel',valley:'Crown valley',orchard:'Orchards',rapids:'Lower rapids',lower:'Lower valley',inlet:'Inlet',mill:'Mill tributary',falls:'Falls branch'}
  const riverViews={source:39,ice:42,valley:55,orchard:59,rapids:60,lower:58,inlet:58,mill:61,falls:18}
  for(const [id,name] of Object.entries(reaches))option('cutPick',name,id)
  let cutIndex=653
  function profileCut(index,save=true){
    cutIndex=Math.max(0,Math.min(river.length-1,index))
    if(save)selection('river-'+cutIndex)
    const q=river[cutIndex]
    $('cutPick').value=q.reach
    $('cutRange').value=cutIndex
    $('cutPrev').disabled=cutIndex===0
    $('cutNext').disabled=cutIndex===river.length-1
    $('cutWhere').textContent='Section '+(cutIndex+1)+' of '+river.length+' · '+format(q.guide_m)+' m along '+({main:'main stem',mill:'mill stream',falls:'falls branch'})[q.river]
    $('cutTile').textContent='Tile '+q.tile+' →'
    $('cutTile').href='#tiles-'+q.tile
    $('cutView').href='#terrain-'+riverViews[q.reach]
    $('cutView').textContent='Unity view · '+reaches[q.reach]+' →'
    locate($('cutDot'),+q.x,+q.z)
    $('cutXZ').textContent='X '+(+q.x).toFixed(1)+' · Z '+(+q.z).toFixed(1)
    const d=+q.deepest_left_m
    $('cutDeep').textContent='Deepest point '+(d===0?'on centreline':Math.abs(d)+' m '+(d>0?'left':'right')+' of centre')
    stats('cutStats',[[metres(q.width_m),'Width'],[metres(q.max_depth_m),'Max depth'],[metres(q.stage_m),'Water at centre'],[metres(q.bed_m),'Bed at centre']])
    const land=[], water=[]
    const span=+q.width_m+28, left=+q.left_m+14
    // Positive offset is to the left of the direction of flow.
    for(let k=0;k<=320;k++){
      const t=left-span*k/320, x=+q.x-q.unit_z*t, z=+q.z+q.unit_x*t
      const h=Relief.sample(x,z)
      land.push(h)
      water.push(Math.max(h,Relief.sample(x,z,true)))
    }
    const min=Math.min(...land)-.5, max=Math.max(...water)+.7
    const y=h=>16+213*(max-h)/(max-min)
    const x=t=>84+861*t
    const points=list=>list.map((v,i)=>x(i/320)+','+y(v)).join(' ')
    let svg='<polygon fill="#23a8be" points="'+points(water)+' 945,230 84,230"/><polygon fill="#63513e" points="'+points(land)+' 945,230 84,230"/>'
    for(let i=0;i<4;i++){
      const level=max-(max-min)*i/3
      svg+='<path d="M84 '+y(level)+'h861" stroke="#fff4"/><text x="0" y="'+(y(level)+7)+'">'+level.toFixed(1)+'</text>'
    }
    svg+='<polyline points="'+points(land)+'" stroke="#ffd48c" fill="none" stroke-width="3"/>'
    svg+='<path d="M'+x(left/span)+' 10V230" stroke="white" stroke-width="2" stroke-dasharray="5 6"/><text x="84" y="266">Left bank</text><text x="945" y="266" text-anchor="end">Right bank</text>'
    $('cutChart').innerHTML=svg
  }
  $('cutRange').max=river.length-1
  $('cutRange').oninput=e=>profileCut(+e.target.value)
  $('cutPick').onchange=e=>profileCut(river.findIndex(q=>q.reach===e.target.value))
  $('cutPrev').onclick=()=>profileCut(cutIndex-1)
  $('cutNext').onclick=()=>profileCut(cutIndex+1)
  function drawPlan(id) {
    const c=$(id)
    if(c.dataset.ready)return
    c.getContext('2d').drawImage(Relief.render(1),0,0,c.width,c.height)
    c.dataset.ready='1'
  }
  $('cutPlan').onclick=e=>{
    const r=e.currentTarget.getBoundingClientRect()
    const x=8192*(e.clientX-r.left)/r.width-4096, z=2304-4608*(e.clientY-r.top)/r.height
    const dist=q=>(x-q.x)**2+(z-q.z)**2
    profileCut(river.reduce((best,q,i)=>dist(q)<dist(river[best])?i:best,0))
  }

  const ids=text=>text?text.split(' | '):[]
  for(const q of tiles) {
    const b=document.createElement('button')
    b.textContent=q.tile
    b.setAttribute('aria-label','Tile '+q.tile)
    b.onclick=()=>showTile(q.tile)
    $('tileGrid').append(b)
    option('tilePick','Tile '+q.tile,q.tile)
    addRecord(q.tile,'Terrain tile '+q.tile,'Watershed 9','tiles-'+q.tile)
  }
  function showTile(id,save=true) {
    const t=tiles.find(t=>t.tile===id)||tiles.find(t=>t.tile==='D6')
    if(save)selection('tiles-'+t.tile)
    $('tilePick').value=t.tile
    for(const b of $('tileGrid').children)toggle(b,b.textContent===t.tile)
    const links=(list,prefix)=>ids(list).map(k=>'<a href="#'+prefix+'-'+k+'">'+k+'</a>').join(' ')
    const line=(title,text)=>text?'<p><strong>'+title+'</strong> &nbsp; '+text+'</p>':''
    const first=river.findIndex(q=>q.tile===t.tile)
    const walksHere=ids(t.walks).map(k=>{
      const walk=walks.find(w=>w.leg===k)
      return k+(walk?' ('+walk.peak_degrees+'°)':'')
    })
    $('tileData').innerHTML='<h3>'+t.tile+' · '+(+t.triangles?Math.round(t.min_m)+'–'+Math.round(t.max_m)+' m':'Cloud sea')+'</h3>'+
      '<p>X '+t.west_x+' to '+t.east_x+' · Z '+t.south_z+' to '+t.north_z+'</p>'+
      line('Sites',links(t.site_ids,'site'))+line('Doors',links(t.door_ids,'house'))+
      line('Walks',walksHere.join(' · '))+
      (+t.triangles?line('Ground',format(t.triangles)+' faces · peak '+t.max_slope_deg+'°')+
        line('Steepest cell','X '+t.steepest_x+' · Z '+t.steepest_z)+
        line('Unity',format(t.solid_metre_centres)+' metre centres · ≤ '+(+t.max_height_error_m_including_borders*1000).toFixed(2)+' mm error')+
        '<a id="seePeak" href="#slopes">Locate peak slope →</a>':'No solid ground in this tile.')+
      (first<0?'':'<br><a href="#river-'+first+'">See river sections →</a>')
    if($('seePeak'))$('seePeak').onclick=()=>{
      point=[+t.steepest_x,+t.steepest_z]
      pinned=true
      magnify(8)
    }
  }
  $('tilePick').onchange=e=>showTile(e.target.value)

  const files={GroundSurvey:'Unity ground checks',faces:'Terrain faces',tiles:'Tile register',sections:'Regional slopes',river_sections:'River sections',parcels:'Building sites',perimeters:'Building perimeters',WalkSurvey:'Tested walks',AccessSurvey:'Doorway approaches',RouteSurvey:'Sightlines',walking:'Route planning'}
  $('wsFiles').innerHTML=Object.entries(files).map(([key,label])=>'<a download href="watershed/'+key+'.csv">'+label+' <span>CSV ↓</span></a>').join('')+
    '<a href="watershed/record.json" download>Capture record <span>JSON ↓</span></a>'
  $('wsWalks').innerHTML=table(['Leg','Distance','Peak grade','Time at 1.5 m/s'],walks.map(w=>[w.leg,w.metres+' m',w.peak_degrees+'°',(+w.seconds_at_1_5mps/60).toFixed(1)+' min']))
  const repo='https://github.com/DPINE8302/Skykeeper'
  const source=repo+'/tree/'+record.commits[9]
  $('wsSources').innerHTML='<a href="'+source+'/Unity">Unity project ↗</a><a href="'+source+'/terrain">Grids and generation ↗</a><a href="'+source+'/worklanes/02-world-geography">Survey notes ↗</a><a href="'+repo+'/pull/577">Integration review ↗</a><a href="watershed/revision.json" download>Grid checksums ↓</a>'
  for(const key of ['Relief.raw','Water.raw']){
    button('wsGrids','Download '+key,false,()=>{
      const size=2049*2049*2, offset=key==='Water.raw'?size:0
      save('W9-'+key,new Uint8Array(Relief.ground.buffer,offset,size))
    })
  }
  $('wsHistory').innerHTML=versions.map(v=>'<a href="'+repo+'/commit/'+record.commits[v]+'">W'+v+' · '+record.commits[v].slice(0,7)+'</a>').join('')
  function route(){
    const [page,key,v]=location.hash.slice(1).split('-')
    if(page==='terrain'){
      const i=views.findIndex(view=>Object.hasOwn(view.layers,key))
      show(i<0?0:i,key,v,false)
    }
    if(page==='slopes')compare(key)
    if(page==='river'){
      drawPlan('cutPlan')
      profileCut(/^\d+$/.test(key)?+key:653,false)
    }
    if(page==='tiles'){
      drawPlan('tilePlan')
      showTile(key,false)
    }
  }
  window.addEventListener('hashchange',route)
  route()
}
