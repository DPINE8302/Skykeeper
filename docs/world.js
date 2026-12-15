async function showWorldPlan({world,production:p}){
 const root=document.getElementById('assemblyPlanner')
 try{
  const [extras,jobs]=await Promise.all(['data/assembly.json','briefs/index.json'].map(async path=>(await request(path)).json()))
  const assets=new Map(p.assets.map(a=>[a.id,a]))
  const areas='LBCSMRK'.split('').map(k=>world.regions.find(r=>r.key===k))
  const routes=[...p.roads,...p.optionalLinks]
  const option=(id,text)=>`<option value="${id}">${text}</option>`
  const siteLink=k=>`<a href="#site-${k}">${k} · ${p.sites[k].name}</a>`
  const chip=(id,count)=>{
   const order=jobs.find(j=>j.ids.includes(id))
   return `<li><a href="#item-${id}">${id} · ${assets.get(id).name}</a>${count?' × '+count:''} ${order?`<a href="#${order.key}">${order.key}</a>`:''}</li>`
  }
  const list=(ids,counts)=>`<ul>${ids.map(id=>chip(id,counts?.[id])).join('')}</ul>`
  root.innerHTML=`<div class=row><label>Area<select id=areaPick>${areas.map(r=>option(r.key,r.name)).join('')}</select></label>
   <label>Site<select id=sitePick></select></label><label>Building<select id=housePick></select></label></div>
   <div id=assemblyView aria-live=polite></div>`
  const area=root.querySelector('#areaPick'),site=root.querySelector('#sitePick'),house=root.querySelector('#housePick')
  const tests=document.getElementById('journeyTests')
  tests.innerHTML=`<table><thead><tr><th>From</th><th>To</th><th>Travel</th><th>Review</th></tr></thead><tbody>${routes.map(r=>`<tr><td>${siteLink(r.start)}</td><td>${siteLink(r.end)}</td><td>${r.mode}</td><td>${r.note||({ship:'Board, load, dock and reload',glide:'Launch, clear terrain and recover'}[r.mode]||'Walk, turn back and check camera')}</td></tr>`).join('')}</tbody></table>`
  function render(){
   const k=site.value,b=p.buildings.find(b=>b.id===house.value)
   const neighbours=routes.filter(r=>r.start===k||r.end===k)
   const region=areas.find(r=>r.key===area.value)
   const total=p.buildings.filter(x=>region.ids.includes(x.site)).length
   root.querySelector('#assemblyView').innerHTML=`<div class=grid><div>
   <small>${region.name} · ${region.ids.length} sites · ${total} buildings</small>
   <h3>${siteLink(k)}</h3>
   ${b?`<h3>${b.id} · ${b.name}</h3><p>${b.story}</p>
   <p>${b.width} × ${b.depth} m · ${b.foundation} · ${b.roof}<br>Door X ${b.doorXZ[0]} / Y ${b.y} / Z ${b.doorXZ[1]} · inward yaw ${b.yawIn}°</p>
   <p><b>Walk every room</b><br>${b.rooms.map(x=>x.label).join(' · ')}</p>
   <a href="#house-${b.id}">Open floor plan and shell →</a>
   <p class=thin>Review the foundation, partitions, roof, entrance and terrain fit separately. Resolve missing structural parts before signoff.</p>`:`<p>${p.openSites[k]}</p>`}
   <b>Connecting routes</b>${neighbours.map(r=>`<p class=thin>${r.start} → ${r.end} · ${r.mode}${r.note?' · '+r.note:''}</p>`).join('')}
   ${extras[k]?`<b>Proposed site parts</b>${list(extras[k])}`:''}</div>
   <div>${b?`<b>Building kit</b>${list(Object.keys(b.kit),b.kit)}<b>Interior dressing</b>${list(b.dressing)}
   ${extras[b.id]?`<b>Proposed structural additions</b>${list(extras[b.id])}`:''}
   <p class=thin>SK links show commissioned scope. Unlinked parts need a reuse check or a later order. Quantities cover the listed kit only.</p>`:'<b>Open space</b><p>Keep this site free of building shells. Test sightlines, movement and recovery at the site boundary.</p>'}</div></div>`
  }
  function chooseSite(){
   const houses=p.buildings.filter(b=>b.site===site.value)
   house.disabled=!houses.length
   house.innerHTML=houses.map(b=>option(b.id,b.id+' · '+b.name)).join('')||option('','Open space')
   render()
  }
  function chooseArea(){
   site.innerHTML=areas.find(r=>r.key===area.value).ids.map(k=>option(k,k+' · '+p.sites[k].name)).join('')
   chooseSite()
  }
  area.onchange=chooseArea;site.onchange=chooseSite;house.onchange=render
  chooseArea()
 }catch(error){
  console.error(error)
  root.innerHTML='Production records unavailable. <a href="#towns">Open building plans</a>'
 }
}
