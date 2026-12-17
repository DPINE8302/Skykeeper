;(async function skykeeperHub(){
 const $=id=>document.getElementById(id), local=location.origin==='http://127.0.0.1:8769'
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
 const repo='https://github.com/DPINE8302/Skykeeper'
 const names={[-5]:'Runtime & cost',[-4]:'Renders & QA',[-3]:'Work queue',0:'Overview',[-1]:'Inventory',[-2]:'Batches',9:'Director’s desk',7:'Discussion',8:'CORE review'}
 const hints={ORDER:'Priority, deliverable, constraints, completion test and replaced order',ACK:'Call sign, session ID, branch, first proof and access gaps',UPDATE:'Part ID, measured result, evidence and next step',BLOCKED:'Impact, attempted fix and decision needed',HOLD:'Affected scope and conditions for resuming',HANDOFF:'Revision, PR, manifest, upload verification and defects',REVIEW:'Revision, independent test, decision and next owner'}
 const fmt=s=>new Date(s).toLocaleString([], {month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})
 let jobs=[],data=null,selected=0,busy=false,stale=false,writing=false,tab='Tasks',pending=null
 let progress=null,lastSync=0
 const lane=n=>progress?.lanes[n-1]
 const order=n=>progress?.orders?.find(o=>o.issue===n)
 const sheetForIssue=n=>n>9?Object.keys(studio()?.orders||{}).find(k=>sheetReport(k)?.issue===n):undefined
 const agent=n=>names[n]||sheetReport(sheetForIssue(n))?.owner||order(n)?.agent||jobs[n-1]?.agent||'Order #'+n
 const crew=i=>lane(i+1)?.agent||jobs[i].agent
 const issue=i=>activeSheet(crew(i))?.report.issue||lane(i+1)?.issue||i+1
 const pct=(a,b)=>b?Math.round(1000*a/b)/10+'%':'—'
 const count=a=>a.filter(Boolean).length
 const reports=r=>Object.values(r.reports).reduce((a,b)=>a+b,0)
 const bar=(a,b)=>`<div class="hubMeter"><i style="width:${b?100*a/b:0}%"></i></div>`
 const reportTime=r=>r.last?fmt(r.last*1000):'No progress report'
 function breakdown(i,r=lane(i+1)){
   if(!r)return ''
   return `<div class="hubBreakdown"><div class="hubLine"><strong>${pct(count(r.parts),r.parts.length)} built</strong><span>${count(r.parts)}/${r.parts.length} IDs</span></div>
    ${bar(count(r.parts),r.parts.length)}
    <div class="hubLine"><span>${r.checks}/${r.tasks} tasks · ${pct(r.checks,r.tasks)}</span><span>${reports(r)} report${reports(r)===1?'':'s'}</span></div>
    <span class="hubWhen">${reportTime(r)}</span></div>`
 }
 const studio=()=>progress?.studio
 const sheetOrder=key=>studio()?.register?.orders.find(o=>o.key===key)
 const sheetReport=key=>studio()?.orders?.[key]
 const sheetKind={signature:'Master landmark',local:'Smaller landmarks',building:'Buildings'}
 function summary(){
   if(!progress)return ''
   const current=studio(), orders=current?.register?.orders||[]
   const handed=orders.filter(o=>sheetReport(o.key)?.state==='Handed off')
   const built=progress.items.filter(i=>i.kind==='Asset'&&i.built).length
   const total=(kind)=>orders.filter(o=>o.kind===kind).length
   const metrics=[
     [handed.length,orders.length,'Sheets handed off'],
     [handed.filter(o=>o.kind==='signature').length,total('signature'),'Masters handed off'],
     [current?.active,current?.register?.maxParallel||6,'Active makers'],
     [built,progress.items.filter(i=>i.kind==='Asset').length,'Environment assets built'],
     [progress.buildings,progress.items.filter(i=>i.kind==='Building').length,'Buildings approved in Unity']
   ]
   return metrics.map(([value,total,label])=>`<div><span>${label}</span><b>${value==null||!total?'—':value+'/'+total}</b>${value==null||!total?'':bar(value,total)}</div>`).join('')
 }
 const filters={kind:'',state:'',agent:'',batch:'',search:'',page:0}
 const stages=['Built','In progress','In review','Remaining']
 $('totals').addEventListener('click',event=>{
   const link=event.target.closest('[data-stage]')
   if(link)Object.assign(filters,{state:stages[link.dataset.stage],page:0,search:'',agent:'',kind:'',batch:''})
 })
 const kinds=['Asset','Building','Room']
 const itemLink=id=>{
   const item=progress.items.find(x=>x.id===id)
   return `<a href="#${item?.kind==='Asset'?'item-'+id:'house-'+id.split('-R')[0]}">${id}</a>`
 }
 const incoming=new URLSearchParams(location.search)
 const queueFilter={mode:'sheets',stage:'',owner:'',search:'',key:incoming.get('sheet')||'',proposal:'SCALE'}
 const jumpToDownloads=incoming.get('studio')==='references'
 if(location.hash==='#alise'&&(queueFilter.key||jumpToDownloads)){
   history.replaceState(null,'','#alise-next')
   dispatchEvent(new HashChangeEvent('hashchange'))
 }
 function sheetURL(key){
   const url=new URL(location.href)
   if(key)url.searchParams.set('sheet',key)
   else url.searchParams.delete('sheet')
   url.searchParams.delete('studio')
   url.hash='alise-next'
   return url.pathname+url.search+url.hash
 }
 function sheetDeskState(){
   const c=studio(), storage=c?.storage
   if(!c)return 'Sheet progress unavailable.'
   if(c.held)return 'Studio on hold · Awaiting private workspace verification.'
   if(c.overlap||c.active>(c.register?.maxParallel||6))return 'Resolve overlapping claims with Alise before refilling.'
   if(storage?.freeGB<15)return 'Cloud space below 15 GB · Refill paused.'
   const stalled=Object.entries(c.orders).filter(([,o])=>o.state==='In progress'&&
     (o.closed||Date.now()-Date.parse(o.updated)>75*60*1000)).map(([key])=>key)
   if(stalled.length)return 'Needs check-in · '+stalled.join(', ')
   return c.mastersDone?'Landmark & building production':'Master landmark phase'
 }
 function priorArtRevision(state,key,issue,id){
   const rows=state?.artRework?.rows||[]
   return rows.some(r=>{
     if(issue&&r.originalIssue===issue)return true
     if(!issue&&key&&r.sheet===key)return true
     return !issue&&id&&r.id===id
   })
 }
 function sheetDownloads(){
   const files=studio()?.register?.portfolio||[]
   return files.length?`<details id=sheetDownloads><summary>Reference downloads</summary><div class=hubLinks>${files.map(f=>`<a href="${root}building-queue/${esc(f.path)}" download>${esc(f.label)}</a>`).join('')}</div></details>`:''
 }
 function sheetPrompt(x,r){
   const base='https://dpine8302.github.io/Skykeeper/', site=i=>base+'#site-'+i.site
   const scopes=x.items.map((i,n)=>[
     `${n+1}. ${i.id} · ${i.name} · ${i.site}`,
     i.dimensions?`Dimensions W/H/D ${i.dimensions.join(' / ')} m. Door X/Y/Z ${i.door.join(' / ')} m. Inward yaw ${i.yaw}°. Rooms ${i.rooms.join(', ')}.`:'',
     i.reuse?`Reuse verified master ${i.reuse} and pin its delivered files.`:i.variantOf?`Proposed variant of ${i.variantOf}. Confirm fit with CORE.`:i.pair?`Coordinate with ${i.pair} and share verified geometry where applicable.`:'',
     `Original art ${base}art/sites/Site-${i.site}.webp · Site ${site(i)}`,
     i.blueprint?base+'#house-'+i.id:'',
     i.design||'',i.interior||'',i.test||''
   ].filter(Boolean).join('\n')).join('\n\n')
   const moonreach=x.items.some(i=>i.id==='M3'||i.id==='M-01'||i.reuse==='ST-05')
   return `ORDER ${x.key} · ${x.title} · ${r?.owner||x.preferred||'Unassigned'} · Astra 6.3 Ultra
Approved sheet ${base}building-queue/${x.art}
Reference SHA-256 ${x.sha256}
${base}?sheet=${x.key}#alise-next

Snapshot only. Confirm current release at ${repo}/issues/9 and assignment at ${r?.issue?repo+'/issues/'+r.issue:'the owning issue before starting'}. ${studio()?.held||progress.held?'HOLD. No production until release.':''} Verify the release, shared disk, current session, model, tools, immutable reference and private workspace at claim. ACK on work/${x.key}. Keep this one sheet until handoff.

${scopes}

Art gate ${repo}/blob/main/coordination/STUDIO-ART-GATE.md
Use mineral masonry with stone grain, matte roughness variation, real joints and selectively chipped or dressed edges. Show plausible age from weather, drainage and foot traffic. Give the building readable human scale, a specific function and a furnished player-height route. For landmarks, show the grand silhouette, how it is supported and how its mechanism or rooms tell its story. Compare matched exterior, stone close-up and furnished interior for the exact candidate revision. Fit to Watershed 9 and check clearance, moving parts and collision.${moonreach?'\nMoonreach: model actual glass panes and frame. Daylight tint may be subtle; at night show visible stars through the functioning roof from a player-eye view inside. Give CORE the glass material intent and the night-view check.':''}

If the current source is still local, revise it in a new revision. If the verified copy is already delivered and scratch has been retired, flag an art revisit and continue the next eligible sheet.

Stage the immutable revision with loose editable sources, exports, dependencies, materials, textures, renders and QA. Pass the manifest to Alise for private OneDrive upload via the authorized browser. Alise verifies fresh downloaded SHA-256 and native reopen. Record a durable receipt, renders and fresh shared free GB. Update the owning issue's cumulative API calls, API responses/errors, input/output tokens, active agent seconds, start and checkpoint UTC, estimated API USD and provider-reported USD. Use Unknown if unavailable. Summarize public-safe response outcomes in the issue thread and retain raw logs privately. Clear only verified redundant scratch, keeping shared assets in use and canonical sources. Handoff the complete sheet before taking the next. CORE records Unity approval.

${repo}/blob/main/coordination/STUDIO-SHEETS.md`
 }
 function sheetDetail(x){
   const r=sheetReport(x.key), owner=r?.owner||(x.preferred?'Proposed · '+x.preferred:'Unassigned')
   const warning=studio()?.held&&r?.state!=='Handed off'?'On hold':r?.state||'Queued'
   const intro=`<small>${esc(x.key)} · ${esc(x.region)} · ${esc(owner)}</small><h3>${esc(x.title)}</h3>
   <div class=hubLine><b>${esc(warning)}</b><span>${r?.complete?.length||0}/${x.items.length} checked</span></div>
   ${bar(r?.complete?.length||0,x.items.length)}
   <a class=sheetReference href="${root}building-queue/${esc(x.art)}" target="_blank" rel="noopener"><img src="${root}building-queue/${esc(x.art)}" alt="${esc(x.title)} studio views"></a>
   <ol class=sheetSubjects>${x.items.map(i=>`<li><a href="${esc(i.blueprint?.replace('../','')||'#site-'+i.site)}">${esc(i.id)} · ${esc(i.name)}</a>${i.reuse?' · Reuse '+esc(i.reuse):i.variantOf?' · Proposed variant':''}</li>`).join('')}</ol>
   <div class=hubLinks><button type=button class=hubPrimary id=copyProposal>Copy prompt</button><button type=button id=sheetContext>Context JSON ↓</button>${r?.issue?`<a href="#thread-${r.issue}">Reports</a>`:''}${r?.issue?`<a href="${repo}/issues/${r.issue}">GitHub #${r.issue} ↗</a>`:''}${priorArtRevision(studio(),x.key,r?.issue)?'<small>Art · Prior revision · art rework</small>':r?.art?`<small>Art · ${esc(r.art)}</small>`:''}</div>
   <details><summary>Execution prompt</summary><pre id=sheetPrompt>${esc(sheetPrompt(x,r))}</pre></details>`
   return intro
 }
 function nextWork(){
   if(!progress?.plan)return '<p>Loading the work queue…</p>'
   const proposals=queueFilter.mode==='planning'
   const choices=(field,title,values)=>`<select data-queue="${field}" aria-label="${title}"><option value="">${title}</option>${values.map(([key,name])=>`<option value="${esc(key)}" ${queueFilter[field]===key?'selected':''}>${esc(name)}</option>`).join('')}</select>`
   const scope=proposals?choices('stage','All stages',[...new Set(progress.plan.map(x=>x.stage))].map(v=>[v,v])):choices('stage','All sheet types',Object.entries(sheetKind))
   return `<div class=hubLine><h2>Work queue</h2></div>
    <div class=hubFilters>
    <select data-queue="mode" aria-label="Work source"><option value="sheets" ${proposals?'':'selected'}>Production sheets</option><option value="planning" ${proposals?'selected':''}>Planning briefs</option></select>
    ${scope}
    <input id=queueQuery type=search placeholder="Search IDs, names or regions" aria-label="Search work queue" value="${esc(queueFilter.search)}"></div>
    <div id=nextChoices></div><div id=nextBrief></div>
    ${proposals?`<p><a href="https://dpine8302.github.io/Skykeeper/next-work.zip" download>Download planning briefs ↓</a></p>`:sheetDownloads()}`
 }
 function bindQueue(){
   if(!$('nextChoices'))return
   const proposals=queueFilter.mode==='planning'
   function render(){
     const query=queueFilter.search.toLowerCase().trim()
     const matches=proposals?progress.plan.filter(x=>(!queueFilter.stage||x.stage===queueFilter.stage)&&
       [x.key,x.title,x.site,x.owner,...x.ids].join(' ').toLowerCase().includes(query)):
       (studio()?.register?.orders||[]).filter(x=>(!queueFilter.stage||x.kind===queueFilter.stage)&&
       [x.key,x.title,x.region,sheetReport(x.key)?.owner,...x.items.map(i=>i.id+' '+i.name+' '+i.site)].join(' ').toLowerCase().includes(query))
     const key=proposals?'proposal':'key'
     const current=matches.find(x=>x.key===queueFilter[key])||matches[0]
     $('nextChoices').innerHTML=matches.length?`<label>${matches.length} ${proposals?'briefs':'sheets'}<select id=nextPick>${matches.map(x=>`<option value="${esc(x.key)}" ${current===x?'selected':''}>${esc(x.key+' · '+x.title)}</option>`).join('')}</select></label>`:'<p>No matching work.</p>'
     const box=$('nextBrief')
     if(!current){box.innerHTML='';return}
     $('nextPick').onchange=e=>{
       queueFilter[key]=e.target.value
       if(!proposals)history.replaceState(null,'',sheetURL(e.target.value))
       render()
     }
     const x=current
     if(!proposals){
       box.innerHTML=sheetDetail(x)
       $('sheetContext').onclick=()=>{
         const report=sheetReport(x.key)
         const context={
           schema:1, asOf:progress.asOf, held:progress.held||studio().held,
           sheet:x, status:report||null, instructions:$('sheetPrompt').textContent,
           reference:'https://dpine8302.github.io/Skykeeper/building-queue/'+x.art,
           desk:repo+'/issues/9', thread:report?.issue?repo+'/issues/'+report.issue:null,
           delivery:repo+'/blob/main/coordination/ONEDRIVE.md',
           reporting:repo+'/blob/main/coordination/STUDIO-SHEETS.md',
           verification:'python3 tools/sheet_context.py '+x.key+'-context.json --compare STAGED READBACK',
           checks:['Verify #9 and the current assignment before work','Record the revision and dependency manifest','Verify individual uploads, readback hashes and native reopen']
         }
         const link=document.createElement('a')
         link.href=URL.createObjectURL(new Blob([JSON.stringify(context,null,2)],{type:'application/json'}))
         link.download=x.key+'-context.json'
         link.click()
         setTimeout(()=>URL.revokeObjectURL(link.href),30000)
       }
       $('copyProposal').onclick=async()=>{
         try{await navigator.clipboard.writeText($('sheetPrompt').textContent);$('copyProposal').textContent='Copied'}
         catch{$('sheetPrompt').parentElement.open=true;getSelection().selectAllChildren($('sheetPrompt'))}
       }
       return
     }
     const scope=x.ids.map(id=>id+' · '+(progress.items.find(it=>it.id===id)?.name||id))
     const pending=x.passed?'Reviewed':x.needs.length?'Outstanding reviews · '+x.needs.join(', '):'Check ownership and authorization.'
     const text=[x.stage+' · '+x.key+' · '+x.owner+' · '+x.title,'Planning brief. Check #9 and current claims before dispatch.',pending,x.notes,x.test,...scope.map(item=>'- [ ] '+item)].join('\n')
     box.innerHTML=`<small>${esc(x.stage)} · ${esc(x.owner)} · ${esc(x.key)}</small><h3>${esc(x.title)}</h3>
       <p>${esc(x.notes)}</p><p><b>Proof to collect</b><br>${esc(x.test)}</p>
       ${scope.map((item,i)=>`<div>${itemLink(x.ids[i])} · ${esc(item.split(' · ').slice(1).join(' · '))}</div>`).join('')}
       <p class=hubFine>${esc(pending)}</p><button class=hubPrimary id=copyProposal>Copy prompt</button><pre hidden></pre>`
     $('copyProposal').onclick=async e=>{
       try{await navigator.clipboard.writeText(text);e.target.textContent='Copied'}
       catch{const pre=box.querySelector('pre');pre.hidden=false;pre.textContent=text;getSelection().selectAllChildren(pre)}
     }
   }
   $('queueQuery').oninput=e=>{queueFilter.search=e.target.value;render()}
   for(const el of document.querySelectorAll('[data-queue]'))el.onchange=()=>{
     queueFilter[el.dataset.queue]=el.value
     if(el.dataset.queue==='mode'){
       queueFilter.stage=''
       history.replaceState(null,'',sheetURL())
       paint()
     }else render()
   }
   render()
   if(jumpToDownloads&&$('sheetDownloads')&&!downloadOpened){
     downloadOpened=true
     $('sheetDownloads').open=true
     requestAnimationFrame(()=>$('sheetDownloads')?.scrollIntoView())
   }
 }
 let downloadOpened=false

 function register(n){
   if(!progress?.items)return '<p>Waiting for production records…</p>'
   const options=(field,label,choices)=>`<select aria-label="${label}" data-filter="${field}"><option value="">${label}</option>${choices.map(x=>`<option value="${x}" ${String(x)===filters[field]?'selected':''}>${field==='batch'?'Batch ':''}${x}</option>`).join('')}</select>`
   const batches=[...new Set(progress.orders.map(o=>o.batch))].reverse()
   return `<div class=hubLine><h2>${n===-1?'Production inventory':'Batch history'}</h2><a href="https://dpine8302.github.io/Skykeeper/progress.csv" download>Published CSV ↓</a></div>
     <p>${n===-1?'Select an ID to open its blueprint.':'Each batch keeps its own checklist history. Choose an order for its report and signoffs.'}</p>
     <div class=hubFilters>${n===-1?options('kind','All types',kinds)+options('state','All states',[...stages,'Unassigned','Assigned','Not built','Approved','Pending approval','Blocked','Rejected']):''}
       ${options('agent','All agents',[...jobs.map(j=>j.agent),'Aster'])}${options('batch','All batches',batches)}
       <input id=registerSearch type=search aria-label="Search records" placeholder="Search ID, name or site" value="${esc(filters.search)}"><button id=resetRegister>Reset</button></div>
     <div id=regResults></div>`
 }
 function bindRegister(){
   if(!$('regResults'))return
   const refresh=()=>{
     const query=filters.search.toLowerCase().trim()
     const match=(o)=>!filters.agent||o.agent===filters.agent
     const batches=progress.orders.filter(o=>match(o)&&(!filters.batch||String(o.batch)===filters.batch))
     if(selected===-2){
       const results=batches.filter(o=>[o.agent,o.key,...o.ids].join(' ').toLowerCase().includes(query))
       $('regResults').innerHTML=results.length?[...new Set(results.map(o=>o.batch))].reverse().map(b=>{
         const group=results.filter(o=>o.batch===b)
         const ids=new Map(group.flatMap(o=>o.ids.map((id,i)=>[id,o.parts[i]])))
         const done=count([...ids.values()])
         return `<h3>Batch ${b}</h3><p>${done}/${ids.size} IDs built · ${pct(done,ids.size)} · ${group.reduce((a,o)=>a+reports(o),0)} reports</p>
           <div class=scroll><table><thead><tr><th>Order</th><th>Agent</th><th>State</th><th>Built</th><th>Tasks</th><th>Reports</th></tr></thead><tbody>${group.map(o=>`<tr class=batchRow><td>${go(o.issue,o.key)}</td><td>${o.agent}</td><td>${o.state}${o.unknown?' · Check IDs':''}</td><td>${count(o.parts)}/${o.ids.length}</td><td>${o.checks}/${o.tasks}</td><td>${reports(o)}</td></tr>`).join('')}</tbody></table></div>`
       }).join(''):'<p>No matching orders.</p>'
       return
     }
     const list=progress.items.filter(it=>match(it)&&(!filters.kind||filters.kind===it.kind)&&(!filters.batch||String(it.batch)===filters.batch)&&
       (!filters.state||window.inventoryStage(it)===stages.indexOf(filters.state)||({'Assigned':!!it.issue,'Unassigned':!it.issue,'Built':it.built,'Not built':!it.built,'Approved':it.approved,'Pending approval':it.built&&!it.approved,'Rejected':it.state==='Rejected','Blocked':it.state==='Blocked'})[filters.state])&&
       [it.id,it.name,it.site,it.agent].join(' ').toLowerCase().includes(query))
     const pages=Math.max(1,Math.ceil(list.length/20))
     filters.page=Math.min(filters.page,pages-1)
     const page=filters.page
     $('regResults').innerHTML=`<p>${list.length} records · ${list.filter(it=>it.built).length} built · ${list.filter(it=>it.approved).length} approved</p>
       <div class=hubLine><button id=prevReg ${page?'':'disabled'}>Previous</button>Page ${page+1} / ${pages}<button id=nextReg ${page+1<pages?'':'disabled'}>Next</button></div>
       <div class=scroll><table><thead><tr><th>ID</th><th>Name</th><th>Site</th><th>Agent / Batch</th><th>Production</th><th>Review</th></tr></thead><tbody>
       ${list.slice(page*20,page*20+20).map(it=>`<tr class=inventoryRow><td>${itemLink(it.id)}</td><td>${esc(it.name)}</td><td>${esc(it.site)}</td><td>${it.issue?go(it.issue,it.agent+' / '+(it.batch??'Rooms')):'—'}</td><td>${it.state}</td><td>${it.approved?'Approved':'Pending'}</td></tr>`).join('')}</tbody></table></div>`
     $('prevReg').onclick=()=>{filters.page--;refresh()}
     $('nextReg').onclick=()=>{filters.page++;refresh()}
   }
   $('registerSearch').oninput=e=>{filters.search=e.target.value;filters.page=0;refresh()}
   $('resetRegister').onclick=()=>{for(const k in filters)filters[k]=k==='page'?0:'';paint()}
   for(const el of document.querySelectorAll('[data-filter]'))el.onchange=()=>{filters[el.dataset.filter]=el.value;filters.page=0;refresh()}
   refresh()
 }

 const drafts={}
 const gallery={q:'',owner:'',view:'Renders',limit:18}
 const root=local?'https://dpine8302.github.io/Skykeeper/':''
 async function bindGallery(){
   const box=$('renderDesk')
   let d=progress
   if(local)try{d=await (await fetch(root+'progress.json',{cache:'no-store'})).json()}catch{d=null}
   if(!box?.isConnected || box!==$("renderDesk"))return
   if(local&&d&&$('hubCrew').lastElementChild)$('hubCrew').lastElementChild.querySelector('span span').textContent=d.miraAck?'Checked in':'Awaiting ACK'
   if(!d?.items?.some(i=>'render' in i)){box.textContent='Render snapshot unavailable. Try Refresh.';return}
   const plates=Object.entries(d.studio?.orders||{}).flatMap(([key,report])=>{
     const sheet=d.studio.register?.orders.find(o=>o.key===key)
     const prior=priorArtRevision(d.studio,key,report.issue)
     return (report.previews||[]).filter(path=>/^(?:building-queue\/evidence|renders)\/[A-Za-z0-9_-]{1,96}\.(png|webp|jpg)$/.test(path)).map(path=>({
       id:key,name:sheet?.title||key,agent:report.owner,issue:report.issue,render:path,
       sheetRender:true,visualQA:prior?'Prior revision':report.art==='Accepted'?'PASS':report.art?'FIX':'Pending',
       art:prior?'Prior revision · art rework':report.art,built:true,batch:Number.MAX_SAFE_INTEGER
     }))
   })
   const items=d.items.filter(i=>i.kind==='Asset'||i.agent).map(i=>priorArtRevision(d.studio,null,i.issue,i.kind==='Asset'?null:i.id)?{...i,visualQA:'Prior revision',art:'Prior revision · art rework'}:i)
   const all=[...plates,...items], pics=all.filter(i=>i.render)
   const renderRoot=d.previewSnapshot?'https://dpine8302.github.io/Skykeeper/':root
   const preview=(i,thumb)=>renderRoot+(i.sheetRender?i.render:'renders/'+i.render+(thumb?'-sm':'')+'.webp')
   const missing=i=>i.built&&!i.render
   const n=state=>pics.filter(i=>i.visualQA===state).length
   const assets=all.filter(i=>i.kind==='Asset')
   const have=assets.filter(i=>i.render).length
   box.innerHTML=`<div class=hubLine><h2>Render review</h2><a href="${repo}/issues/91">Mira · QA ↗</a></div>
   <p><strong>${have} / ${assets.length} assets pictured · ${pct(have,assets.length)}</strong> · ${all.filter(missing).length} built without images</p>
   <div class=hubMeter><i style="width:${pct(have,assets.length)}"></i></div>
   <p>${n('Pending')} awaiting review · ${n('FIX')} need changes · ${n('PASS')} passed visual QA · ${n('Prior revision')} historical previews need art rework<br>CORE checks Unity separately. Published ${fmt(d.asOf*1000)}.</p>
   ${d.finalQA?`<details class="finalReview"><summary>Final QA · ${d.finalQA.ready?'Ready for CORE review':'On hold'} · ${d.finalQA.passes}/2 clean runs</summary>
   <p>Mira · ${d.finalQA.ack?'Checked in':'Awaiting check-in'} · ${d.finalQA.open} open findings<br>${d.finalQA.pending} of ${d.items.length} records still need visual or Unity approval.</p>
   <p>Maker fixes → Mira retests → CORE verifies the candidate. Any changed build requires both runs again.</p>
   <a href="${repo}/blob/main/coordination/FINAL-QA.md">Review instructions ↗</a></details>`:''}
   <div class=renderTools><input id=renderSearch aria-label="Search renders" placeholder="Name or ID" value="${esc(gallery.q)}">
   <select id=renderView aria-label="Review state">${['Renders','Pending','FIX','PASS','Prior revision','Built without image','All records'].map(v=>`<option ${v===gallery.view?'selected':''}>${v}</option>`).join('')}</select>
   <select id=renderOwner aria-label="Maker"><option value="">All makers</option>${[...jobs,{agent:'Aster'}].map(j=>`<option ${gallery.owner===j.agent?'selected':''}>${esc(j.agent)}</option>`).join('')}</select></div>
   <p id=renderCount aria-live=polite></p><div id=renderGrid></div><button id=renderMore>Show more</button>
   <dialog id=renderZoom><div class=hubLine><strong></strong><button>Close</button></div><img><p></p></dialog>`
   const zoom=$('renderZoom')
   zoom.querySelector('button').onclick=()=>zoom.close()
   const escapedPreview=i=>esc(preview(i,true))
   function draw(){
     const items=all.filter(i=>(!gallery.owner||gallery.owner===i.agent)&&[i.id,i.name].join(' ').toLowerCase().includes(gallery.q.toLowerCase().trim())&&(gallery.view==='All records'||(gallery.view==='Renders'?(i.render&&i.visualQA!=='Prior revision'):gallery.view==='Built without image'?missing(i):i.visualQA===gallery.view))).sort((a,b)=>b.batch-a.batch)
     $('renderCount').textContent=items.length?items.length+' matches · latest batches first':'No matches. Try another filter.'
     $('renderGrid').innerHTML=items.slice(0,gallery.limit).map((i,k)=>`<article>${i.render?`<button data-pic="${k}" aria-label="Inspect ${esc(i.name)}"><img loading=lazy alt="${esc(i.name)}" src="${escapedPreview(i)}"></button>`:''}
      <small>${esc(i.id)} · ${esc(i.agent||'Unassigned')}</small><strong>${esc(i.name)}</strong>
      <div>${esc(i.art||i.visualQA||'No render')} ${i.issue?` · <a href="${repo}/issues/${i.issue}">Order #${i.issue} ↗</a>`:''}</div></article>`).join('')
     $('renderMore').hidden=items.length<=gallery.limit
     $('renderGrid').onclick=e=>{
       const b=e.target.closest('[data-pic]')
       if(!b)return
       const i=items[b.dataset.pic],img=zoom.querySelector('img')
       img.src=preview(i,false);img.alt=i.name
       zoom.querySelector('strong').textContent=i.id+' · '+i.name
       zoom.querySelector('p').innerHTML=i.sheetRender?`<a href="${esc(img.src)}" target="_blank" rel="noopener">Full size ↗</a> · <a href="${repo}/issues/${i.issue}">Order #${i.issue} ↗</a>`:`<a href="${img.src}" target="_blank" rel="noopener">Full size ↗</a> · <a href="${repo}/issues/91" target="_blank" rel="noopener">Mira’s log ↗</a><br>${['PASS','FIX'].map(v=>`<button data-verdict="${v}">Copy ${v}</button>`).join(' ')}<br>Review key · ${i.render}`
       zoom.querySelectorAll('[data-verdict]').forEach(btn=>btn.onclick=async()=>{
         const text='MIRA '+btn.dataset.verdict+' '+i.id+' '+i.render
         try{await navigator.clipboard.writeText(text);btn.textContent='Copied'}catch{btn.textContent=text}
       })
       zoom.showModal()
     }
   }
   for(const [id,key] of [['renderSearch','q'],['renderView','view'],['renderOwner','owner']])$(id).oninput=e=>{gallery[key]=e.target.value;gallery.limit=18;draw()}
   $('renderMore').onclick=()=>{gallery.limit+=18;draw()}
   draw()
 }
 let scenario={}
 try{scenario=JSON.parse(localStorage.getItem('skyRunV1'))||{}}catch{}
 const whole=value=>value==null?'—':Number(value).toLocaleString('en-US')
 const usd=value=>value==null?'—':'$'+Number(value).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:6})
 function durationSeconds(value){
   if(value==null)return '—'
   const seconds=Math.floor(value)
   return seconds>=3600?Math.floor(seconds/3600)+'h '+Math.floor(seconds%3600/60)+'m':
     seconds>=60?Math.floor(seconds/60)+'m '+seconds%60+'s':seconds+'s'
 }
 const runtimeNote=repo+'/issues/9#issuecomment-7773684458'

 let checkpointRecord=null,checkpointRequestedAt=0,checkpointRequest=null
 const checkpointEndpoint='https://api.github.com/repos/DPINE8302/Skykeeper/issues/comments/7773684458'
 function parseStudioCheckpoint(payload){
   if(payload?.id!==7773684458||typeof payload.body!=='string')return null
   const stamp=payload.body.match(/^\*\*(\d{4}-\d{2}-\d{2} \d{2}:\d{2} ICT) \(\d{2}:\d{2} UTC\)\*\*/m)?.[1]
   const elapsed=payload.body.match(/\*\*(\d{1,5}\.\d{2}) hours combined\*\*/)?.[1]
   const cost=payload.body.match(/\*\*\$(\d{1,7}\.\d{2})–\$(\d{1,7}\.\d{2})\*\*/)?.slice(1)
   if(!stamp||!elapsed||!cost||Number(cost[0])>Number(cost[1]))return null
   const time=Date.parse(stamp.slice(0,16).replace(' ','T')+':00+07:00')
   if(!Number.isFinite(time)||time>Date.now()+600000)return null
   if(Math.abs(Number(elapsed)*2.16-Number(cost[0]))>.03||Math.abs(Number(elapsed)*3.72-Number(cost[1]))>.03)return null
   return {stamp,elapsed,cost,time}
 }
 function showStudioCheckpoint(){
   if(!$('usageCurrentCheckpoint'))return
   const update=()=>{
     const card=$('usageCurrentCheckpoint')
     if(!card)return
     const record=checkpointRecord
     const stale=record&&Date.now()-record.time>2700000?'Last verified (older than 45 min) · ':''
     card.textContent=record
       ? stale+record.stamp+' · '+record.elapsed+' recorded sheet-hours · $'+record.cost[0]+'–$'+record.cost[1]+' modeled API-equivalent (not billed).'
       : 'Open the GitHub record for the latest verified checkpoint; the published per-order snapshot is below.'
   }
   update()
   if(checkpointRequest||Date.now()-checkpointRequestedAt<(checkpointRecord?300000:60000))return
   checkpointRequestedAt=Date.now()
   checkpointRequest=fetch(checkpointEndpoint,{credentials:'omit',cache:'no-store'})
     .then(r=>r.ok?r.json():null)
     .then(payload=>{const record=parseStudioCheckpoint(payload);if(record&&(!checkpointRecord||record.time>=checkpointRecord.time))checkpointRecord=record})
     .catch(()=>{})
     .finally(()=>{checkpointRequest=null;update()})
 }
 function currentCheckpointPanel(){
   return '<section class="runPanel" aria-label="Latest verified production checkpoint"><div class="hubLine"><h3>Latest verified production checkpoint</h3><a href="'+runtimeNote+'">GitHub record ↗</a></div>'+
     '<p class="hubFine" id="usageCurrentCheckpoint">Open the GitHub record for the latest verified checkpoint.</p>'+
     '<p class="hubFine">Includes verified continuation windows. The per-order rows below show the published historical snapshot. Estimates are not actual API usage or a bill.</p></section>'
 }
 const standardRateSource='https://developers.openai.com/api/docs/models/gpt-6.3-astra#pricing'
 const receiptNumber=(value,decimal=false)=>{
   if(decimal&&typeof value==='string'&&/^\d+(?:\.\d+)?$/.test(value))value=Number(value)
   return typeof value==='number'&&Number.isFinite(value)&&value>=0&&(decimal||Number.isSafeInteger(value))?value:null
 }
 function officialRuntimeRows(state){
   const official=new Set((state?.register?.orders||[]).map(o=>o.key).filter(key=>/^ST-\d{2}$/.test(key)))
   const started=new Set(['In progress','Cloud verified','Handed off'])
   const rows=Object.entries(state?.orders||{}).filter(([key,r])=>
     official.has(key)&&started.has(r?.state)&&Number.isSafeInteger(r.issue)&&r.issue>0&&r.telemetry)
   const shares=new Map()
   for(const [,r] of rows)shares.set(r.issue,(shares.get(r.issue)||0)+1)
   return rows.filter(([,r])=>shares.get(r.issue)===1).sort(([a],[b])=>a.localeCompare(b))
 }
 function runtimeStamp(state){
   const iso=state?.updated||(progress?.asOf?new Date(progress.asOf*1000):null)
   if(!iso)return 'Snapshot timestamp unknown'
   const date=new Date(iso)
   return Number.isFinite(date.valueOf())?'Updated '+date.toLocaleString('en-GB',{
     timeZone:'Asia/Bangkok',year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit',hourCycle:'h23'
   })+' Bangkok':'Snapshot timestamp unknown'
 }
 function reportedUsage(){
   const state=studio(),rows=officialRuntimeRows(state)
   const get=(t,k)=>receiptNumber(t[k],k.endsWith('USD'))
   const coverage=k=>{
     const values=rows.map(([,r])=>get(r.telemetry,k)).filter(v=>v!==null)
     return {count:values.length,value:values.length?values.reduce((a,v)=>a+v,0):null}
   }
   const elapsed=coverage('elapsedSeconds'),timed=elapsed.count
   const hours=timed?elapsed.value/3600:null
   const hr=x=>x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})
   const dollars=x=>'$'+hr(x)
   const assumedInput=120000,assumedOutput=30000
   const rate=(read,write)=>(assumedInput*read+assumedOutput*write)/1000000
   const short=rate(8,40),long=rate(16,60)
   const metrics=[
     ['Sheet-window elapsed','elapsedSeconds',v=>hr(v/3600)+' h'],
     ['API calls','apiCalls',whole],['API responses','apiResponses',whole],['API errors','apiErrors',whole],
     ['Input tokens','inputTokens',whole],['Output tokens','outputTokens',whole],
     ['Reported agent working time','agentSeconds',durationSeconds],['Reported bill (USD)','costUSD',usd]
   ]
   return '<section id="usageObserved" class="runPanel" aria-label="Observed runtime and API usage">'+
   '<div class="hubLine"><h3>Observed · official studio sheets</h3><small>'+runtimeStamp(state)+'</small></div>'+
   '<div class=runStats>'+metrics.map(([label,key,format])=>{
     const x=coverage(key)
     return '<div data-usage-field="'+key+'"><small>'+label+'</small><b>'+(x.value===null?'Unknown':format(x.value))+
     '</b><small>'+x.count+'/'+rows.length+' started sheets reporting</small></div>'
   }).join('')+'</div>'+
   '<p class=hubFine>Confirmed, non-duplicate sheet windows only. Their elapsed time includes waits and can overlap; it is not wall-clock time, provider-active compute or a bill. GitHub reports are not provider API calls.</p></section>'+
   '<section id="usageUSDModel" class="runPanel" aria-label="Modeled Standard API cost in USD">'+
   '<div class=hubLine><h3>Modeled Standard API cost · USD</h3><span class=simPill>Not billed</span></div>'+
   '<p><strong data-usage-usd-range>'+(hours===null?'Unknown · no confirmed timed windows':dollars(hours*short)+'–'+dollars(hours*long))+
   '</strong> · '+timed+' timed window'+(timed===1?'':'s')+' · '+dollars(short)+'–'+dollars(long)+'/sheet-hour</p>'+
   '<p class=hubFine>Assumes 120,000 uncached input and 30,000 output tokens per sheet-hour. Standard rates checked 16 Dec 2026: short $8/$40 per million; modeled all-long $16/$60 for requests over 272,000 input tokens. This is a scenario, not usage or billing. Excludes cache, tools, storage, image APIs, Fast, taxes and discounts.</p>'+
   '<p class=hubFine><a href="'+runtimeNote+'">Runtime method and verified checkpoint ↗</a> · <a href="'+standardRateSource+'">Standard pricing ↗</a></p></section>'+
   (rows.length?'<section class=runPanel><h3>Per-order receipts</h3><div class=scroll><table id=usageOrderReceipts><thead><tr>'+
   '<th>Order</th><th>Maker</th><th>Elapsed</th><th>Agent time</th><th>Calls / responses / errors</th><th>Tokens in / out</th><th>API estimate</th><th>Reported cost</th>'+
   '</tr></thead><tbody>'+rows.map(([key,r])=>{
     const t=r.telemetry
     return '<tr><td><a href="'+repo+'/issues/'+r.issue+'">'+esc(key)+' ↗</a></td><td>'+esc(r.owner||'Unknown')+
     '</td><td>'+durationSeconds(get(t,'elapsedSeconds'))+'</td><td>'+durationSeconds(get(t,'agentSeconds'))+
     '</td><td>'+['apiCalls','apiResponses','apiErrors'].map(k=>whole(get(t,k))).join(' / ')+
     '</td><td>'+['inputTokens','outputTokens'].map(k=>whole(get(t,k))).join(' / ')+
     '</td><td>'+usd(get(t,'estimatedUSD'))+'</td><td>'+usd(get(t,'costUSD'))+'</td></tr>'
   }).join('')+'</tbody></table></div><p class=hubFine>Dash means unreported. A reported zero is shown as zero. '+
   '<a href="'+repo+'/blob/main/coordination/STUDIO-SHEETS.md#art-gate-and-metering">Reporting fields ↗</a></p></section>':'<p class=hubFine>No confirmed per-order receipts in this snapshot.</p>')
 }
 function simulate(){
   const box=$('usageDesk'),s=progress?.simulation
   const opened=$('usageTHBSimulator')?.open||false
   const overview='<div class="hubLine"><h2>Runtime &amp; cost</h2></div>'+currentCheckpointPanel()+reportedUsage()
   if(!s){box.innerHTML=overview+'<p class="hubFine">The separate THB simulator is unavailable in this snapshot.</p>';showStudioCheckpoint();return}
   const fields={input:'Input tokens / agent-hour',output:'Output tokens / agent-hour',read:'฿ / million input tokens',write:'฿ / million output tokens',hours:'Projected wall hours'}
   const defaults={...s,hours:8}
   const rows=[...progress.lanes,...(progress.retired||[]).map(l=>({...l,agent:l.agent+" (past)"}))].map(l=>({...l,h:(l.lastSignal-l.firstSignal)/3600}))
   const starts=rows.map(r=>r.firstSignal).filter(Boolean),start=Math.min(...starts),end=Math.max(...rows.map(r=>r.lastSignal))
   const span=starts.length?(end-start)/3600:0
   const val=k=>Number.isFinite(scenario[k])?scenario[k]:defaults[k]
   const num=x=>Math.round(x).toLocaleString('en-US'),money=x=>'฿'+x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})
   const stamp=t=>new Date(t*1000).toLocaleString('en-GB',{timeZone:'Asia/Bangkok',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})
   const duration=h=>Math.floor(Math.round(h*60)/60)+'h '+Math.round(h*60)%60+'m'
   const signals=rows.flatMap(r=>r.signals||[])
   const bins=Array(16).fill(0)
   const pos=t=>span?100*(t-start)/(span*3600):0
   signals.forEach(t=>bins[Math.min(15,Math.floor(pos(t)*.16))]++)
   const clock=t=>stamp(t).slice(-5)
   box.innerHTML=overview+`<details class=runPanel id=usageTHBSimulator ${opened?'open':''}><summary>Hypothetical THB simulator</summary>
   <div class=runSub>Astra 6.3 Ultra · Six agents · ${stamp(progress.asOf)} Bangkok</div>
   <div id=runTotals></div>
   <section class=runPanel><div class=hubLine><h3>Parallel activity</h3><small>Bangkok · ${starts.length?clock(start)+' – '+clock(end):'—'}</small></div>
   <div id=runLines></div></section>
   <section class=runPanel><div class=hubLine><h3>Shift forecast</h3><div class=runToggle>${[1,8,12,24].map(h=>`<button data-hours="${h}">${h} h</button>`).join('')}</div></div>
   <div id=runForecast aria-live=polite></div></section>
   <details class=runPanel id=pricing><summary>Rates & calculation</summary>
   <p>Time spans the first and latest GitHub signals for each maker, including gaps. Estimated tokens equal combined agent hours × tokens per hour. Prices are fictional.</p>
   <div class=runFields>${Object.entries(fields).map(([k,label])=>`<label>${label}<input type=number min=0 max="${k==='hours'?8760:1e9}" step=any data-rate="${k}" value="${val(k)}" required></label>`).join('')}</div>
   <button id=runReset>Reset rates & shift</button></details></details>`
   showStudioCheckpoint()
   function draw(){
     const input=val('input'),output=val('output'),rate=(input*val('read')+output*val('write'))/1e6
     const h=s.hours,f=6*val('hours'),cost=h*rate,share=cost?100*h*input*val('read')/1e6/cost:0
     const split=(label,tokens,price)=>`<div class=splitLine><div><b>${label}</b><small>${num(tokens*h)} tokens</small></div><strong>${money(tokens*h*price/1e6)}</strong></div>`
     $('runTotals').innerHTML=`<div class=runStats>${[[money(cost),'Estimated cost'],[num(h*(input+output)),'Tokens'],[duration(span),'Elapsed'],[duration(h),'Agent time']].map(([v,l])=>`<div><small>${l}</small><b>${v}</b></div>`).join('')}</div>
     <div class=runPair><section class=runPanel><div class=hubLine><h3>GitHub activity</h3><small id=barLabel>${signals.length} signals</small></div>
     <div class=runBars>${bins.map((n,i)=>`<button style="--height:${100*n/Math.max(...bins,1)}%" aria-label="${starts.length?clock(start+i*span*3600/bins.length)+'–'+clock(start+(i+1)*span*3600/bins.length):'—'} · ${n} signals"><i></i></button>`).join('')}</div>
     <div class=hubLine><small>${starts.length?clock(start):'—'}</small><small>${starts.length?clock(end):'—'}</small></div></section>
     <section class=runPanel><h3>Cost breakdown</h3><div class=runSplit><svg class="runRing" width="100" height="100" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Input cost share ${cost?Math.round(share)+'%':'unavailable'}">
       <circle cx="50" cy="50" r="44.5" fill="none" stroke="${cost?'var(--mint)':'var(--edge)'}" stroke-width="11"/>
       <circle cx="50" cy="50" r="44.5" fill="none" stroke="var(--blue)" stroke-width="11" stroke-dasharray="${Math.PI*89*share/100} ${Math.PI*89}" transform="rotate(-90 50 50)"/>
       <text x="50" y="49" text-anchor="middle" fill="currentColor" font-size="17" font-weight="700">${cost?Math.round(share)+'%':'—'}</text>
       <text x="50" y="66" text-anchor="middle" fill="var(--dim)" font-size="13">Input</text>
     </svg>
     <div>${split('Input',input,val('read'))}${split('Output',output,val('write'))}</div></div></section></div>`
     box.querySelectorAll('.runBars button').forEach(el=>{
       el.onfocus=el.onmouseenter=el.onclick=()=>$('barLabel').textContent=el.getAttribute('aria-label')
       el.onblur=el.onmouseleave=()=>$('barLabel').textContent=signals.length+' signals'
     })
     $('runLines').innerHTML=rows.map(r=>`<div class=runRow><strong>${esc(r.agent)}</strong><div class=runTrack><i style="left:${pos(r.firstSignal||start)}%;width:${span?100*r.h/span:0}%"></i>${(r.signals||[]).map(t=>`<em title="${stamp(t)}" style="left:${pos(t)}%"></em>`).join('')}</div><span>${duration(r.h)}</span><span>${num(r.h*(input+output))} tokens</span><strong>${money(r.h*rate)}</strong></div>`).join('')
     box.querySelectorAll('[data-hours]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.hours===val('hours')))
     $('runForecast').innerHTML=`<b>${money(f*rate)}</b><span>${val('hours')} h × 6 agents · ${num(f*(input+output))} tokens · ${money(rate*6)}/h</span>`
     try{localStorage.setItem('skyRunV1',JSON.stringify(scenario))}catch{}
   }
   box.querySelectorAll('[data-rate]').forEach(el=>el.oninput=()=>{if(el.validity.valid){scenario[el.dataset.rate]=el.valueAsNumber;draw()}})
   box.querySelectorAll('[data-hours]').forEach(el=>el.onclick=()=>{scenario.hours=+el.dataset.hours;box.querySelector('[data-rate=hours]').value=scenario.hours;draw()})
   $('runReset').onclick=()=>{scenario={};simulate();$('pricing').open=true}
   draw()
 }
 const onOverview=()=>['','#overview','#activity'].includes(location.hash)
 const destinations={alise:0,usage:-5,renders:-4,'alise-next':-3,inventory:-1,batches:-2}
 function channelHash(n){
   return '#'+(Object.keys(destinations).find(k=>destinations[k]===n)||'thread-'+n)
 }
 function route(){
   const hash=location.hash.slice(1)
   const n=/^thread-[1-9][0-9]{0,7}$/.test(hash)?Number(hash.slice(7)):Object.hasOwn(destinations,hash)?destinations[hash]:null
   if(n===-3){
     const key=new URLSearchParams(location.search).get('sheet')
     if(key&&key!==queueFilter.key)Object.assign(queueFilter,{mode:'sheets',key,search:'',stage:''})
   }
   if(n!==-3&&new URLSearchParams(location.search).has('sheet')){
     const url=new URL(location.href)
     url.searchParams.delete('sheet')
     history.replaceState(null,'',url.pathname+url.search+url.hash)
   }
   $('alise').hidden=n===null
   document.querySelector('main').hidden=n!==null
   if(n===null){if(onOverview()&&jobs.length&&Date.now()-lastSync>60000)sync();return}
   if(!jobs.length){selected=n;return}
   if(selected!==n)select(n)
   else paint()
   window.scrollTo(0,0)
   if(!progress||Date.now()-lastSync>60000)sync()
 }
 window.addEventListener('hashchange',route)
 route()
 const row=n=>data?.rows[n], who=agent
 const total=r=>r?.tasks.filter(t=>t.done).length||0
 function status(n){
   const key=sheetForIssue(n)
   if(key)return sheetReport(key).state
   if(order(n))return order(n).state
   const r=row(n)
   if(!r)return 'Brief'
   const latest=[...r.events].reverse().find(e=>/^(ORDER|ACK|UPDATE|HOLD|BLOCKED|HANDOFF|REVIEW)\b/i.test(e.text))
   if(r.closed)return 'Closed'
   if(/^HOLD\b/i.test(latest?.text))return 'On hold'
   if(r.labels.includes('blocked')||/^BLOCKED\b/i.test(latest?.text))return 'Blocked'
   if(r.labels.includes('accepted'))return 'Reviewed'
   if(/^ORDER\b/i.test(latest?.text))return 'Awaiting ACK'
   if(r.labels.includes('review')||/^HANDOFF\b/i.test(latest?.text))return 'In review'
   if(r.labels.includes('building')||/^UPDATE\b/i.test(latest?.text))return 'Building'
   if(/^ACK\b/i.test(latest?.text))return 'Acknowledged'
   return 'Awaiting ACK'
 }
 function acknowledged(n){
   let ack=false
   for(const e of row(n)?.events||[]){
     if(/^(ORDER|HOLD)\b/i.test(e.text))ack=false
     if(/^ACK\b/i.test(e.text))ack=true
   }
   return ack
 }
 function meter(n){
   const max=row(n)?.tasks.length||0
   return max?`<div class="hubMeter"><i style="width:${100*total(row(n))/max}%"></i></div>`:''
 }
 const go=(n,body)=>`<button data-channel="${n}" aria-pressed="${selected===n}">${body}</button>`
 function events(list){
   return list.length?list.sort((a,b)=>b.id-a.id).map(e=>`<article><small>${esc(e.author)} · ${fmt(e.time)} · <a href="${repo}/issues/${e.n}#issuecomment-${e.id}">#${e.n}</a></small><div class=hubMessage>${esc(e.text)}</div></article>`).join(''):'<p>No reports yet. The first acknowledgment should start with ACK and include the session ID.</p>'
 }
 function activeSheet(owner){
   const reports=studio()?.orders||{}
   const entry=Object.entries(reports).find(([,r])=>r.owner===owner&&r.state!=='Handed off')
   return entry&&sheetOrder(entry[0])?{order:sheetOrder(entry[0]),report:entry[1]}:null
 }
 function overview(){
   const feed=data?Object.entries(data.rows).flatMap(([n,r])=>r.events.map(e=>({...e,n}))):[]
   return `<div class=hubLine><h2>Shift overview</h2></div>
    <div class=hubCards>${jobs.map((j,i)=>{
      const n=issue(i),s=status(n),owner=crew(i),slot=activeSheet(owner)
      if(slot){
        const x=slot.order,r=slot.report
        return `<button data-sheet="${esc(x.key)}"><img src="${root}building-queue/${esc(x.art)}" alt=""><div><small>${esc(owner)} · ${esc(x.key)}</small><strong>${esc(x.title)}</strong>
        <div class=hubLine><span>${studio()?.held?'Reserved · On hold':esc(r.state)}</span><span>${r.complete.length}/${x.items.length}</span></div>${bar(r.complete.length,x.items.length)}</div></button>`
      }
      return go(n,`<img src="preview/${j.refs[0]}.jpg" alt=""><div><small>${esc(lane(i+1)?.key||j.key)} · ${esc(owner)}</small><strong>${esc(n<=6?j.name:j.role)}</strong>
      <div class=hubLine><span class="${['Blocked','On hold'].includes(s)?'caution':''}">${esc(s)}</span><span>${lane(i+1)?.ack?'ACK ✓':''}</span></div>${breakdown(i)}</div>`)
    }).join('')}</div>
    ${data?`<details><summary>Team activity</summary>${events(feed.slice(0,15))}</details>`:''}`
 }
 function detail(n){
   if(n===-5)return '<div id=usageDesk></div>'
   if(n===-4)return '<div id=renderDesk>Reading renders…</div>'
   if(n===-3)return nextWork()
   if(n<0)return register(n)
   const j=jobs[n-1],r=row(n),o=order(n),sheet=sheetForIssue(n)
   const buttons=['Tasks','Thread','Brief']
   const header=`<div class="hubLine"><h2>${who(n)}</h2><a href="${repo}/issues/${n}">GitHub #${n} ↗</a></div>
    ${sheet?`<p><a href="${esc(sheetURL(sheet))}">${sheet} · ${esc(sheetOrder(sheet).title)} →</a></p>`:''}
    ${sheet?`<p>${status(n)} · ${sheetReport(sheet).complete.length}/${sheetOrder(sheet).items.length} items checked · ${fmt(sheetReport(sheet).updated)}</p>`:''}
    ${j?`<p>${j.role}　·　${j.key}　·　${j.name}</p>`:''}
    ${o?`<p>Batch ${o.batch} · ${o.key} · ${status(n)}</p>${breakdown(n-1,o)}<p>${o.ids.map((id,i)=>`<span class="hubPart">${o.parts[i]?'✓':'○'} ${itemLink(id)}</span>`).join(' ')} · ${o.approved}/${o.ids.length} approved</p>${go(-2,'All orders →')}`:''}
    ${r&&!o?`<div class="hubLine"><b>${j?status(n)+' · ':''}${total(r)} of ${r.tasks.length} checked</b><span>${fmt(r.updated)}</span></div>${meter(n)}`:''}
    ${r&&o?`<p class=hubFine>${o?.ack?'ACK reported':'Awaiting explicit ACK'} · ${data.branches['work/'+o.key]?'Branch '+esc(data.branches['work/'+o.key]):'No matching remote branch'}</p>`:''}`
   const brief=j?`<div class=hubLinks>${j.ids.map(id=>`<a href="#item-${id}">${id}</a>`).join('')}<a href="#${j.key}">Open studio card →</a></div>
     <p>${esc(j.task)}</p><div class="hubPics">${j.refs.map(f=>`<button data-art="${f}"><img src="preview/${f}.jpg" alt="${f}"></button>`).join('')}</div>
     <ol>${j.steps.map(s=>`<li>${esc(s)}</li>`).join('')}</ol><b>${esc(j.target)}</b><p>${esc(j.peer)}</p>
     <button type="button" id="copyHubPrompt">Copy prompt</button><details><summary>Full agent prompt</summary><pre id=hubPrompt>Loading…</pre></details>`:''
   if(!r&&sheet)return header+'<a href="'+repo+'/issues/'+n+'">Read or post a report on GitHub ↗</a>'
   if(!r)return header+(brief||(o?'Open the public work thread for the full brief.':'')||'<p>Read team instructions and reports in the signed-in hub.</p>')
   const menu=`<div class=hubTabs>${buttons.map(t=>`<button data-tab="${t}" aria-pressed="${t===tab}">${t==='Thread'?t+' ('+r.events.length+')':t}</button>`).join('')}</div>`
   const tasks=r.tasks.map((t,i)=>`<button class=hubTask data-check="${i}" aria-pressed="${t.done}" ${stale?'disabled':''}><span>${t.done?'✓':' '}</span>${esc(t.text)}</button>`).join('')
   return header+menu+(tab==='Tasks'?(tasks||'<p>Use the thread for design questions.</p>'):tab==='Thread'?events(r.events.map(e=>({...e,n}))):brief+`<details ${j?'':'open'}><summary>Original GitHub order</summary><pre>${esc(r.body)}</pre></details>`)
 }
 function paint(){
   $('alise').classList.toggle('usageMode',selected===-5)
   const desk=$('shiftEvidence')
   const pendingArt=studio()?.artRework?.pending
   const artLink=Number.isSafeInteger(pendingArt)&&pendingArt>0?`<p class=hubFine>${pendingArt} previously delivered entries need art revision · <a href="${repo}/blob/main/docs/data/building-art-rework.json">Revision register ↗</a></p>`:''
   if(desk){
     desk.hidden=selected!==0&&selected!==-3
     if(!desk.hidden)desk.innerHTML=`<div class=hubLine><span>${esc(sheetDeskState())}</span><a href="${repo}/issues/9">Director’s desk ↗</a></div>${artLink}`
   }
   $('hubCounts').innerHTML=selected===0?summary():''
   $('hubNote').hidden=selected!==0||!local
   const opts=(n,name)=>`<option value="${n}" ${selected===n?'selected':''}>${esc(name)}</option>`
   $('workspacePick').innerHTML='<optgroup label="Workspace">'+[0,-4,-5,-3,-1,-2,9,7,8].map(n=>opts(n,who(n))).join('')+'</optgroup><optgroup label="Agents">'+jobs.map((j,i)=>opts(issue(i),crew(i)+' · '+status(issue(i)))).join('')+'<option value="-4">Mira · QA</option>'+'</optgroup>'
   if(!$('workspacePick').querySelector('[selected]'))$('workspacePick').add(new Option('Order #'+selected,selected,true,true))
   $('workspacePick').onchange=e=>{if(!writing)location.hash=channelHash(+e.target.value)}

   $('hubChannels').innerHTML=[0,-3,-1,-4,-5,-2].map(n=>go(n,who(n))).join('')+`<details><summary>Team threads</summary>${[9,7,8].map(n=>go(n,who(n))).join('')}</details>`
   $('hubCrew').parentElement.classList.toggle('hubOverviewNav',selected===0)
   $('hubCrew').innerHTML=jobs.map((j,i)=>go(issue(i),`<span class=hubInitial>${crew(i)[0]}</span><span><strong>${crew(i)}</strong><span>${status(issue(i))}</span></span>`)).join('')
   $('hubCrew').innerHTML+=go(-4,`<span class=hubInitial>M</span><span><strong>Mira · QA</strong><span>${progress?.miraAck?'Checked in':local?'Review desk':'Awaiting ACK'}</span></span>`)
   $('hubDetail').innerHTML=selected?detail(selected):overview()
   if(selected===-5)simulate();else if(selected===-4)bindGallery();else if(selected===-3)bindQueue();else if(selected<0)bindRegister()
   const pre=$('hubPrompt')
   if(pre){
     const copy=$('copyHubPrompt')
     copy.disabled=true
     fetch('briefs/'+jobs[selected-1].key+'.md').then(r=>{if(!r.ok)throw Error();return r.text()}).then(t=>{
       pre.textContent=t;copy.disabled=false
       copy.onclick=async()=>{
         try{await navigator.clipboard.writeText(t);copy.textContent='Copied'}
         catch{pre.parentNode.open=true;getSelection().selectAllChildren(pre);copy.textContent='Press ⌘C or Ctrl+C'}
       }
     }).catch(()=>pre.textContent='Unavailable')
   }
   if(sheetForIssue(selected)&&!drafts[selected]&&!$('hubText').value&&$('hubKind').value==='ORDER'&&$('hubForm').hidden){
     $('hubKind').value='UPDATE'
     $('hubKind').onchange()
   }
   $('hubForm').hidden=!data||selected<=0||!row(selected)
   $('hubForm').querySelector('button').disabled=stale||writing
   $('hubRecipient').textContent=who(selected)+' · #'+selected
 }
 function select(n){
   drafts[selected]={kind:$('hubKind').value,text:$('hubText').value}
   selected=n;tab=n===7?'Thread':'Tasks'
   $('hubText').value=drafts[n]?.text||''
   $('hubKind').value=drafts[n]?.kind||(n===7?'UPDATE':n===8?'REVIEW':sheetForIssue(n)?'UPDATE':'ORDER')
   $('hubKind').onchange()
   $('hubFeedback').textContent=''
   paint()
   window.scrollTo(0,0)
 }
 async function sync(){
   if((!onOverview()&&$('hubDetail').querySelector('select:focus,input:focus'))||$('renderZoom')?.open||$('renderSearch')?.matches(':focus')||busy||writing||$('hubConfirm').open)return
   busy=true;$('syncTeam').disabled=true
   $('syncInfo').textContent='Reading GitHub…'
   try{
     if(!local){
       const response=await fetch('progress.json?m='+Math.floor(Date.now()/60000),{cache:'no-store'})
       if(!response.ok)throw Error()
       const next=await response.json()
       if(next.lanes?.length!==6||!next.items||!next.asOf)throw Error()
       progress=next;stale=false;lastSync=Date.now()
       window.dispatchEvent(new CustomEvent('skykeeper-progress',{detail:progress}))
       $('syncInfo').textContent=(progress.previewSnapshot?'Preview snapshot · ':'GitHub snapshot · ')+fmt(progress.asOf*1000)
       return
     }
     const response=await fetch('/api/team',{headers:{'X-Skykeeper':'team'}})
     if(!response.ok)throw Error()
     data=await response.json();progress=data.progress;stale=false;lastSync=Date.now()
     window.dispatchEvent(new CustomEvent('skykeeper-progress',{detail:progress}))
     $('syncInfo').textContent='GitHub · '+fmt(data.time)
     $('hubNote').textContent='Updates every minute · Posts are public on GitHub.'
   }catch{
     window.dispatchEvent(new Event('skykeeper-offline'))
     if(!local){$('syncInfo').textContent=progress?'Refresh failed · '+fmt(progress.asOf*1000):'Progress unavailable';return}
     stale=true;$('syncInfo').textContent='Offline'
     $('hubNote').textContent=(data?'Last sync '+fmt(data.time)+'. ':'')+'GitHub unavailable. Check gh authentication and refresh. Editing paused.'
   }finally{busy=false;$('syncTeam').disabled=false;if(!$('hubConfirm').open&&!$('alise').hidden)paint()}
 }
 function confirmAction(title,body,action){
   pending=action;$('confirmTitle').textContent=title;$('confirmBody').textContent=body
   $('hubConfirm').showModal()
 }
 $('hubKind').onchange=()=>{$('hubText').placeholder=hints[$('hubKind').value]}
 $('hubForm').onsubmit=e=>{
   e.preventDefault()
   const msg=$('hubText').value.trim()
   if(!msg||stale||writing||!selected||!data)return
   const key=sheetForIssue(selected)||order(selected)?.key
   const text=$('hubKind').value+' · '+(key&&['UPDATE','ACK','BLOCKED','HANDOFF'].includes($('hubKind').value)?who(selected)+' · ':'')+(key||who(selected))+' · '+new Date().toISOString()+'\n'+msg
   confirmAction('Post to '+who(selected)+' · #'+selected+'?',text,{action:'comment',number:selected,text})
 }
 $('alise').onclick=e=>{
   const b=e.target.closest('button')
   if(!b||writing)return
   const {channel,tab:t,check,art,sheet}=b.dataset
   if(sheet&&sheetOrder(sheet)){
     Object.assign(queueFilter,{mode:'sheets',stage:'',search:'',key:sheet})
     history.pushState(null,'',sheetURL(sheet))
     dispatchEvent(new HashChangeEvent('hashchange'))
     return
   }
   if(channel==='-2'||channel==='-1'){filters.search='';filters.agent=filters.batch=filters.state=filters.kind='';filters.page=0}
   if(b.dataset.kind){filters.kind=b.dataset.kind;filters.page=0;filters.search='';filters.agent=filters.state=filters.batch='';location.hash='inventory';return}
   if(channel!==undefined){if(selected===+channel)select(+channel);else location.hash=channelHash(+channel)}
   if(t){tab=t;paint()}
   if(art&&typeof enlarge==='function')enlarge(art)
   if(check!==undefined&&!stale){
     const r=row(selected),task=r.tasks[check]
     confirmAction((task.done?'Reopen':'Check off')+' task in #'+selected+'?',task.text,{number:selected,action:'check',index:+check,body:r.body})
   }
 }
 $('cancelHub').onclick=()=>$('hubConfirm').close()
 $('sendHub').onclick=async()=>{
   if(writing||!pending)return
   const change=pending;pending=null;writing=true;$('hubConfirm').close()
   $('hubFeedback').textContent='Saving…'
   try{
     const r=await fetch('/api/team',{method:'POST',headers:{'Content-Type':'application/json','X-Skykeeper':'team'},body:JSON.stringify(change)})
     if(!r.ok)throw Error()
     if(change.action==='comment'){$('hubText').value='';tab='Thread'}
     $('hubFeedback').textContent='Saved to GitHub #'+change.number
   }catch{$('hubFeedback').textContent='Save unconfirmed. Check the thread before retrying.'}
   finally{writing=false;while(busy)await new Promise(r=>setTimeout(r,100));await sync()}
 }
 $('syncTeam').hidden=false
 $('syncTeam').onclick=sync
 if(!local){
   $('syncInfo').textContent='Public briefs'
   $('hubNote').innerHTML='Build counts come from team reports. CORE verifies Unity separately. <a href="http://127.0.0.1:8769/#alise">Open local hub ↗</a> · <a href="'+repo+'/blob/main/coordination/HUB.md">Setup</a>'
 }
 try{jobs=await (await fetch('briefs/index.json')).json();route()}
 catch{$('hubNote').textContent='Unable to load work orders. Reload the page.'}
 setInterval(()=>{if((onOverview()||!$('alise').hidden)&&!document.hidden&&!$('hubText').matches(':focus')&&!$('registerSearch')?.matches(':focus')&&!$('queueQuery')?.matches(':focus')&&!$('hubDetail').querySelector('details[open]'))sync()},60000)
})()
