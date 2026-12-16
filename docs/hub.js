;(async function skykeeperHub(){
 const $=id=>document.getElementById(id), local=location.origin==='http://127.0.0.1:8769'
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
 const repo='https://github.com/DPINE8302/Skykeeper'
 const names={[-5]:'Runtime & cost',[-4]:'Renders & QA',[-3]:'Next work',0:'Overview',[-1]:'Inventory',[-2]:'Batches',9:'Director’s desk',7:'Discussion',8:'CORE review'}
 const hints={ORDER:'Priority, deliverable, constraints, completion test and replaced order',ACK:'Call sign, session ID, branch, first proof and access gaps',UPDATE:'Part ID, measured result, evidence and next step',BLOCKED:'Impact, attempted fix and decision needed',HOLD:'Affected scope and conditions for resuming',HANDOFF:'Revision, PR, manifest, upload verification and defects',REVIEW:'Revision, independent test, decision and next owner'}
 const fmt=s=>new Date(s).toLocaleString([], {month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})
 let jobs=[],data=null,selected=0,busy=false,stale=false,writing=false,tab='Tasks',pending=null
 let progress=null
 const lane=n=>progress?.lanes[n-1]
 const order=n=>progress?.orders?.find(o=>o.issue===n)
 const agent=n=>names[n]||order(n)?.agent||jobs[n-1]?.agent||'Order #'+n
 const crew=i=>lane(i+1)?.agent||jobs[i].agent
 const issue=i=>lane(i+1)?.issue||i+1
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
 function summary(){
   if(!progress)return ''
   const rows=progress.lanes
   const sum=f=>rows.reduce((a,r)=>a+f(r),0)
   const metrics=[[sum(r=>count(r.parts)),sum(r=>r.parts.length),'Assigned IDs built'],[sum(r=>r.checks),sum(r=>r.tasks),'Tasks checked'],[sum(r=>+r.ack),6,'Acknowledged'],[sum(reports),0,'Progress reports'],[sum(r=>r.approved),sum(r=>r.parts.length),'Unity approved']]
   return metrics.map(([a,b,k])=>`<div><span>${k}</span><b>${a}${b?'/'+b:''}</b><span>${b?pct(a,b):sum(r=>+(reports(r)>0))+' of 6 reporting'}</span>${b?bar(a,b):''}</div>`).join('')
 }
 function reviewSummary(){
   if(!progress)return ''
   const lanes=progress.lanes
   const n=k=>lanes.reduce((a,r)=>a+r.reports[k],0)
   return `<div class="hubReview"><h3>Reporting log</h3>
    <p>${n('UPDATE')} updates · ${n('BLOCKED')} blocker reports · ${n('HANDOFF')} handoffs · ${count(lanes.map(r=>r.received))}/6 reporting reminders confirmed</p>
    <div class="scroll"><table><thead><tr><th>Agent</th><th>Updates</th><th>Blockers</th><th>Handoffs</th><th>Latest report</th></tr></thead><tbody>
    ${lanes.map((r,i)=>`<tr><td>${r.agent}</td><td>${r.reports.UPDATE}</td><td>${r.reports.BLOCKED}</td><td>${r.reports.HANDOFF}</td><td>${reportTime(r)}</td></tr>`).join('')}
    </tbody></table></div>
    <h3>World approvals</h3>
    <div class="hubLine"><b>Catalogue assets</b><span>${progress.assets}/504 · ${pct(progress.assets,504)}</span></div>${bar(progress.assets,504)}
    <div class="hubLine"><b>Buildings</b><span>${progress.buildings}/96 · ${pct(progress.buildings,96)}</span></div>${bar(progress.buildings,96)}
    <p class="hubFine">Rooms approved · ${progress.rooms}/316 · ${pct(progress.rooms,316)}</p>
    <details><summary>How progress is counted</summary><p>Built parts count checked asset IDs. Tasks include setup, tests and delivery. Each part and each task has equal weight within its own measure. Reports count named UPDATE, BLOCKED and HANDOFF comments in the agent’s own issue. ACK is separate. Independent approvals come from CORE’s ledger. These percentages measure quantities, not time remaining.</p></details></div>`
 }
 const filters={kind:'',state:'',agent:'',batch:'',search:'',page:0}
 const kinds=['Asset','Building','Room']
 const itemLink=id=>{
   const item=progress.items.find(x=>x.id===id)
   return `<a href="#${item?.kind==='Asset'?'item-'+id:'house-'+id.split('-R')[0]}">${id}</a>`
 }
 function worldCards(){
   if(!progress?.items)return ''
   return `<div class=hubLine><h2>World production</h2>${go(-1,'Browse inventory →')}</div>
    <div class=worldTotals>${kinds.map(k=>{
     const all=progress.items.filter(it=>it.kind===k), built=all.filter(it=>it.built).length, ok=all.filter(it=>it.approved).length
     return `<button data-kind="${k}"><small>${k}s</small><strong>${built} / ${all.length}</strong>${bar(built,all.length)}<span>${pct(built,all.length)} built · ${ok} approved</span></button>`
    }).join('')}</div>`
 }
 const queueFilter={stage:'Pilot',owner:'',search:'',key:'SCALE'}
 function nextWork(){
   if(!progress?.plan)return '<p>Loading the work plan…</p>'
   const choose=(field,title,values)=>`<select data-queue="${field}" aria-label="${title}"><option value="">${title}</option>${[...new Set(values)].map(v=>`<option ${v===queueFilter[field]?'selected':''}>${esc(v)}</option>`).join('')}</select>`
   return `<div class=hubLine><h2>Next work</h2><a href="https://dpine8302.github.io/Skykeeper/next-work.zip">Download all briefs ↓</a></div><p><a href="assembly.csv" download>Building and room schedule ↓</a> · <a href="${repo}/blob/main/coordination/ASSEMBLY.md">Shared asset workflow ↗</a></p>
    <p>Proposals only. Finish the current handoff and recheck claims with Alise before assigning a new order. CORE reviews shared interfaces before rollout.</p>
    <div class=hubFilters>${choose('stage','All stages',progress.plan.map(x=>x.stage))}${choose('owner','All leads',progress.plan.map(x=>x.owner))}
    <input id=queueQuery type=search placeholder="Find L-02, a site or a test" aria-label="Search work plan" value="${esc(queueFilter.search)}"><button id=clearQueue>Reset</button></div>
    <div id=nextChoices></div><div id=nextBrief></div>`
 }
 function bindQueue(){
   if(!$('nextChoices'))return
   function render(){
     const matches=progress.plan.filter(x=>(!queueFilter.stage||x.stage===queueFilter.stage)&&(!queueFilter.owner||x.owner===queueFilter.owner)&&
       [x.key,x.title,x.site,x.test,x.notes,...x.ids].join(' ').toLowerCase().includes(queueFilter.search.toLowerCase().trim()))
     const current=matches.find(x=>x.key===queueFilter.key)||matches[0]
     $('nextChoices').innerHTML=matches.length?`<label>${matches.length} briefs<select id=nextPick>${matches.map(x=>`<option value="${esc(x.key)}" ${current===x?'selected':''}>${esc(x.key+' · '+x.title+' · '+x.owner)}</option>`).join('')}</select></label>`:'<p>No matching proposals. Reset filters or check existing batches.</p>'
     const box=$('nextBrief')
     if(!current){box.innerHTML='';return}
     $('nextPick').onchange=e=>{queueFilter.key=e.target.value;render()}
     const x=current
     const pending=x.passed?'Reviewed':x.needs.length?'Outstanding reviews · '+x.needs.join(', '):'No listed prerequisites. Check authorization and ownership.'
     const scope=x.ids.map(id=>id+' · '+progress.items.find(it=>it.id===id).name)
     const text=[x.stage+' · '+x.key+' · '+x.owner+' · '+x.title,'Proposed work only. Check #9 and existing claims before dispatch.','Before each batch, every 30 minutes and after interruptions, follow https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md · Confirm current, next and fallback IDs with Alise. Measure free space, checkpoint IDs and verify private OneDrive download, SHA-256 and reopen. Preserve originals. Resume missing work only. Report blockers and next action to Alise.',pending,x.notes,x.test,...scope.map(s=>'- [ ] '+s),'Record revision, measurements, renders or test recording, blockers and the next owner. CORE reviews in #8.'].join('\n')
     box.innerHTML=`<small>${esc(x.stage)} · ${esc(x.owner)} · ${esc(x.key)}</small><h3>${esc(x.title)}</h3>
       ${x.site?`<a href="#site-${x.site}"><img src="preview/sites/Site-${x.site}.webp" alt="Open site ${x.site}">View ${x.site} in the atlas →</a>`:''}
       <p>${esc(x.notes)}</p><p><b>Proof to collect</b><br>${esc(x.test)}</p>
       ${scope.map((s,i)=>`<div>${itemLink(x.ids[i])} · ${esc(s.split(' · ').slice(1).join(' · '))}</div>`).join('')}
       <p class=hubFine>${esc(pending)}</p><button class=hubPrimary id=copyProposal>Copy proposal</button> <a href="https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md">Shift checklist ↗</a> · <a href="#pipeline">Production guide →</a><pre hidden></pre>`
     $('copyProposal').onclick=async e=>{
       const b=e.currentTarget
       try{await navigator.clipboard.writeText(text);b.textContent='Copied'}
       catch{const pre=box.querySelector('pre');pre.hidden=false;pre.textContent=text;getSelection().selectAllChildren(pre)}
     }
   }
   $('queueQuery').oninput=e=>{queueFilter.search=e.target.value;render()}
   for(const el of document.querySelectorAll('[data-queue]'))el.onchange=()=>{queueFilter[el.dataset.queue]=el.value;queueFilter.key='';render()}
   $('clearQueue').onclick=()=>{Object.assign(queueFilter,{search:'',owner:'',stage:'',key:''});paint()}
   render()
 }

 function register(n){
   if(!progress?.items)return '<p>Waiting for production records…</p>'
   const options=(field,label,choices)=>`<select aria-label="${label}" data-filter="${field}"><option value="">${label}</option>${choices.map(x=>`<option value="${x}" ${String(x)===filters[field]?'selected':''}>${field==='batch'?'Batch ':''}${x}</option>`).join('')}</select>`
   const batches=[...new Set(progress.orders.map(o=>o.batch))].reverse()
   return `<div class=hubLine><h2>${n===-1?'Production inventory':'Batch history'}</h2><a href="https://dpine8302.github.io/Skykeeper/progress.csv" download>Published CSV ↓</a></div>
     <p>${n===-1?'Select an ID to open its blueprint.':'Each batch keeps its own checklist history. Choose an order for its report and signoffs.'}</p>
     <div class=hubFilters>${n===-1?options('kind','All types',kinds)+options('state','All states',['Unassigned','Assigned','Built','Not built','Approved','Pending approval','Blocked','Rejected']):''}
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
       (!filters.state||({'Assigned':!!it.issue,'Unassigned':!it.issue,'Built':it.built,'Not built':!it.built,'Approved':it.approved,'Pending approval':it.built&&!it.approved,'Rejected':it.state==='Rejected','Blocked':it.state==='Blocked'})[filters.state])&&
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
   const all=d.items.filter(i=>i.kind==='Asset'||i.agent), pics=all.filter(i=>i.render)
   const missing=i=>i.built&&!i.render
   const n=state=>pics.filter(i=>i.visualQA===state).length
   const assets=all.filter(i=>i.kind==='Asset')
   const have=assets.filter(i=>i.render).length
   box.innerHTML=`<div class=hubLine><h2>Render review</h2><a href="${repo}/issues/91">Mira · QA ↗</a></div>
   <p><strong>${have} / ${assets.length} assets pictured · ${pct(have,assets.length)}</strong> · ${all.filter(missing).length} built without images</p>
   <div class=hubMeter><i style="width:${pct(have,assets.length)}"></i></div>
   <p>${n('Pending')} awaiting review · ${n('FIX')} need changes · ${n('PASS')} passed visual QA<br>CORE checks Unity separately. Published ${fmt(d.asOf*1000)}.</p>
   ${d.finalQA?`<details class="finalReview"><summary>Final QA · ${d.finalQA.ready?'Ready for CORE review':'On hold'} · ${d.finalQA.passes}/2 clean runs</summary>
   <p>Mira · ${d.finalQA.ack?'Checked in':'Awaiting check-in'} · ${d.finalQA.open} open findings<br>${d.finalQA.pending} of ${d.items.length} records still need visual or Unity approval.</p>
   <p>Maker fixes → Mira retests → CORE verifies the candidate. Any changed build requires both runs again.</p>
   <a href="${repo}/blob/main/coordination/FINAL-QA.md">Review instructions ↗</a></details>`:''}
   <div class=renderTools><input id=renderSearch aria-label="Search renders" placeholder="Name or ID" value="${esc(gallery.q)}">
   <select id=renderView aria-label="Review state">${['Renders','Pending','FIX','PASS','Built without image','All records'].map(v=>`<option ${v===gallery.view?'selected':''}>${v}</option>`).join('')}</select>
   <select id=renderOwner aria-label="Maker"><option value="">All makers</option>${[...jobs,{agent:'Aster'}].map(j=>`<option ${gallery.owner===j.agent?'selected':''}>${esc(j.agent)}</option>`).join('')}</select></div>
   <p id=renderCount aria-live=polite></p><div id=renderGrid></div><button id=renderMore>Show more</button>
   <dialog id=renderZoom><div class=hubLine><strong></strong><button>Close</button></div><img><p></p></dialog>`
   const zoom=$('renderZoom')
   zoom.querySelector('button').onclick=()=>zoom.close()
   function draw(){
     const items=all.filter(i=>(!gallery.owner||gallery.owner===i.agent)&&[i.id,i.name].join(' ').toLowerCase().includes(gallery.q.toLowerCase().trim())&&(gallery.view==='All records'||(gallery.view==='Renders'?i.render:gallery.view==='Built without image'?missing(i):i.visualQA===gallery.view))).sort((a,b)=>b.batch-a.batch)
     $('renderCount').textContent=items.length?items.length+' matches · latest batches first':'No matches. Try another filter.'
     $('renderGrid').innerHTML=items.slice(0,gallery.limit).map((i,k)=>`<article>${i.render?`<button data-pic="${k}" aria-label="Inspect ${esc(i.name)}"><img loading=lazy alt="${esc(i.name)}" src="${root}renders/${i.render}-sm.webp"></button>`:''}
      <small>${esc(i.id)} · ${esc(i.agent||'Unassigned')}</small><strong>${esc(i.name)}</strong>
      <div>${esc(i.visualQA||'No render')} ${i.issue?` · <a href="${repo}/issues/${i.issue}">Order #${i.issue} ↗</a>`:''}</div></article>`).join('')
     $('renderMore').hidden=items.length<=gallery.limit
     $('renderGrid').onclick=e=>{
       const b=e.target.closest('[data-pic]')
       if(!b)return
       const i=items[b.dataset.pic],img=zoom.querySelector('img')
       img.src=root+'renders/'+i.render+'.webp';img.alt=i.name
       zoom.querySelector('strong').textContent=i.id+' · '+i.name
       zoom.querySelector('p').innerHTML=`<a href="${img.src}" target="_blank" rel="noopener">Full size ↗</a> · <a href="${repo}/issues/91" target="_blank" rel="noopener">Mira’s log ↗</a><br>${['PASS','FIX'].map(v=>`<button data-verdict="${v}">Copy ${v}</button>`).join(' ')}<br>Review key · ${i.render}`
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
 function simulate(){
   const box=$('usageDesk'),s=progress?.simulation
   if(!s){box.textContent='Waiting for a GitHub runtime snapshot…';return}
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
   box.innerHTML=`<div class=hubLine><h2>Runtime & cost</h2><span class=simPill>Estimated · THB</span></div>
   <div class=runSub>Astra 6.3 Ultra · Six agents · ${stamp(progress.asOf)} Bangkok</div>
   <div id=runTotals></div>
   <section class=runPanel><div class=hubLine><h3>Parallel activity</h3><small>Bangkok · ${starts.length?clock(start)+' – '+clock(end):'—'}</small></div>
   <div id=runLines></div></section>
   <section class=runPanel><div class=hubLine><h3>Shift forecast</h3><div class=runToggle>${[1,8,12,24].map(h=>`<button data-hours="${h}">${h} h</button>`).join('')}</div></div>
   <div id=runForecast aria-live=polite></div></section>
   <details class=runPanel id=pricing><summary>Rates & calculation</summary>
   <p>Time spans the first and latest GitHub signals for each maker, including gaps. Estimated tokens equal combined agent hours × tokens per hour. Prices are fictional.</p>
   <div class=runFields>${Object.entries(fields).map(([k,label])=>`<label>${label}<input type=number min=0 max="${k==='hours'?8760:1e9}" step=any data-rate="${k}" value="${val(k)}" required></label>`).join('')}</div>
   <button id=runReset>Reset rates & shift</button></details>`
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
 const destinations={alise:0,usage:-5,renders:-4,'alise-next':-3,inventory:-1,batches:-2}
 function channelHash(n){
   return '#'+(Object.keys(destinations).find(k=>destinations[k]===n)||'thread-'+n)
 }
 function route(){
   const hash=location.hash.slice(1)
   const n=/^thread-[1-9][0-9]{0,7}$/.test(hash)?Number(hash.slice(7)):Object.hasOwn(destinations,hash)?destinations[hash]:null
   $('alise').hidden=n===null
   document.querySelector('main').hidden=n!==null
   if(n===null)return
   if(!jobs.length){selected=n;return}
   if(selected!==n)select(n)
   window.scrollTo(0,0)
   if(!progress||!progress.asOf||Date.now()-progress.asOf*1000>60000)sync()
 }
 window.addEventListener('hashchange',route)
 route()
 const row=n=>data?.rows[n], who=agent
 const total=r=>r?.tasks.filter(t=>t.done).length||0
 function status(n){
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
 function overview(){
   const feed=data?Object.entries(data.rows).flatMap(([n,r])=>r.events.map(e=>({...e,n}))):[]
   return `${worldCards()}<div class=hubLine><h2>Shift overview</h2><a href="#studio">All briefs →</a></div>
    <p class=hubFine>Current roster · Each card opens that agent’s active order. <a href="https://github.com/DPINE8302/Skykeeper/issues/10">GitHub tracker ↗</a></p>
    <div class=hubCards>${jobs.map((j,i)=>{
      const n=issue(i),r=row(n),s=status(n)
      return go(n,`<img src="preview/${j.refs[0]}.jpg" alt=""><div><small>${lane(i+1)?.key||j.key} · ${crew(i)}</small><strong>${n<=6?j.name:'Batch '+order(n).batch+' · '+j.role}</strong>
      <div class="hubLine"><span class="${['Blocked','On hold'].includes(s)?'caution':''}">${s}</span><span>${lane(i+1)?.ack?'ACK ✓':''}</span></div><small>${lane(i+1)?.currentReport?'Report · '+fmt(lane(i+1).currentReport*1000):lane(i+1)?.ack?'Acknowledged · Awaiting report':'Awaiting acknowledgment'}</small>${breakdown(i)}</div>`)
    }).join('')}</div>
    ${reviewSummary()}
    ${data?`<h3>Team activity</h3>${events(feed.slice(0,15))}
    <details><summary>Independent review · GitHub main</summary>
    <p>Accepted assets　${esc(data.reviews.assets.join(', ')||'None')}</p>
    <p>Buildings　${esc(data.reviews.houses.join(', ')||'None')}</p>
    <p>Other signoffs　${esc(data.reviews.gates.join(', ')||'None')}</p>
    <p>Recheck　${esc(data.reviews.stale.join(', ')||'None')}</p>
    <p>Rooms　${esc(data.reviews.rooms?.join(', ')||'None')}</p></details>`:
    '<h3>Working together</h3><p>Choose an agent to read their brief and inspect their parts. Open the local hub for live checklists and messages.</p>'}
    <div class=hubLinks><a href="#pipeline">World plan</a><a href="#handoff">Downloads</a><a href="${repo}/blob/main/coordination/TEAM.md">Team guide ↗</a></div>`
 }
 function detail(n){
   if(n===-5)return '<div id=usageDesk></div>'
   if(n===-4)return '<div id=renderDesk>Reading renders…</div>'
   if(n===-3)return nextWork()
   if(n<0)return register(n)
   const j=jobs[n-1],r=row(n),o=order(n)
   const buttons=['Tasks','Thread','Brief']
   const header=`<div class="hubLine"><h2>${who(n)}</h2><a href="${repo}/issues/${n}">GitHub #${n} ↗</a></div>
    ${j?`<p>${j.role}　·　${j.key}　·　${j.name}</p>`:''}
    ${o?`<p>Batch ${o.batch} · ${o.key} · ${status(n)}</p>${breakdown(n-1,o)}<p>${o.ids.map((id,i)=>`<span class="hubPart">${o.parts[i]?'✓':'○'} ${itemLink(id)}</span>`).join(' ')} · ${o.approved}/${o.ids.length} approved</p>${go(-2,'All orders →')}`:''}
    ${r&&!o?`<div class="hubLine"><b>${j?status(n)+' · ':''}${total(r)} of ${r.tasks.length} checked</b><span>${fmt(r.updated)}</span></div>${meter(n)}`:''}
    ${r&&o?`<p class=hubFine>${o?.ack?'ACK reported':'Awaiting explicit ACK'} · ${data.branches['work/'+o.key]?'Branch '+esc(data.branches['work/'+o.key]):'No matching remote branch'}</p>`:''}`
   const brief=j?`<div class=hubLinks>${j.ids.map(id=>`<a href="#item-${id}">${id}</a>`).join('')}<a href="#${j.key}">Open studio card →</a></div>
     <p>${esc(j.task)}</p><div class="hubPics">${j.refs.map(f=>`<button data-art="${f}"><img src="preview/${f}.jpg" alt="${f}"></button>`).join('')}</div>
     <ol>${j.steps.map(s=>`<li>${esc(s)}</li>`).join('')}</ol><b>${esc(j.target)}</b><p>${esc(j.peer)}</p>
     <button type="button" id="copyHubPrompt">Copy prompt</button><details><summary>Full agent prompt</summary><pre id=hubPrompt>Loading…</pre></details>`:''
   if(!r)return header+(brief||(o?'Open the public work thread for the full brief.':'')||'<p>Read team instructions and reports in the signed-in hub.</p>')
   const menu=`<div class=hubTabs>${buttons.map(t=>`<button data-tab="${t}" aria-pressed="${t===tab}">${t==='Thread'?t+' ('+r.events.length+')':t}</button>`).join('')}</div>`
   const tasks=r.tasks.map((t,i)=>`<button class=hubTask data-check="${i}" aria-pressed="${t.done}" ${stale?'disabled':''}><span>${t.done?'✓':' '}</span>${esc(t.text)}</button>`).join('')
   return header+menu+(tab==='Tasks'?(tasks||'<p>Use the thread for design questions.</p>'):tab==='Thread'?events(r.events.map(e=>({...e,n}))):brief+`<details ${j?'':'open'}><summary>Original GitHub order</summary><pre>${esc(r.body)}</pre></details>`)
 }
 function paint(){
   $('alise').classList.toggle('usageMode',selected===-5)
   const desk=$('shiftEvidence')
   if(desk && progress){
     desk.hidden=false
     const cp=progress.checkpoint,rows=progress.lanes
     const due=cp && Date.now()/1000-cp>=1800
     const state=progress.held?'Production on hold':progress.held===false?'No hold label':'Awaiting desk status'
     desk.innerHTML=`<div class="hubLine"><strong>${state}</strong><a href="${repo}/issues/9">Director’s desk ↗</a></div>
       <div>${rows.filter(r=>r.ack).length}/6 acknowledged · ${rows.filter(r=>r.currentReport).length}/6 current orders with reports</div>
       <small>Alise · ${cp?fmt(cp*1000)+(due?' · Checkpoint overdue':''):'Awaiting checkpoint'}</small>`
   }
   $('hubCounts').innerHTML=selected===0?summary():''
   $('hubNote').hidden=selected!==0
   const opts=(n,name)=>`<option value="${n}" ${selected===n?'selected':''}>${esc(name)}</option>`
   $('workspacePick').innerHTML='<optgroup label="Workspace">'+[0,-4,-5,-3,-1,-2,9,7,8].map(n=>opts(n,who(n))).join('')+'</optgroup><optgroup label="Agents">'+jobs.map((j,i)=>opts(issue(i),crew(i)+' · '+status(issue(i)))).join('')+'<option value="-4">Mira · QA</option>'+'</optgroup>'
   if(!$('workspacePick').querySelector('[selected]'))$('workspacePick').add(new Option('Order #'+selected,selected,true,true))
   $('workspacePick').onchange=e=>{if(!writing)location.hash=channelHash(+e.target.value)}

   $('hubChannels').innerHTML=[0,-4,-5,-3,-1,-2,9,7,8].map(n=>go(n,who(n))).join('')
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
   $('hubForm').hidden=!data||selected<=0||!row(selected)
   $('hubForm').querySelector('button').disabled=stale||writing
   $('hubRecipient').textContent=who(selected)+' · #'+selected
 }
 function select(n){
   drafts[selected]={kind:$('hubKind').value,text:$('hubText').value}
   selected=n;tab=n===7?'Thread':'Tasks'
   $('hubText').value=drafts[n]?.text||''
   $('hubKind').value=drafts[n]?.kind||(n===7?'UPDATE':n===8?'REVIEW':'ORDER')
   $('hubKind').onchange()
   $('hubFeedback').textContent=''
   paint()
   window.scrollTo(0,0)
 }
 async function sync(){
   if($('hubDetail').querySelector('select:focus,input:focus')||$('renderZoom')?.open||$('renderSearch')?.matches(':focus')||busy||writing||$('hubConfirm').open)return
   busy=true;$('syncTeam').disabled=true
   $('syncInfo').textContent='Reading GitHub…'
   try{
     if(!local){
       const response=await fetch('progress.json?m='+Math.floor(Date.now()/60000),{cache:'no-store'})
       if(!response.ok)throw Error()
       const next=await response.json()
       if(next.lanes?.length!==6||!next.items||!next.asOf)throw Error()
       progress=next;stale=false
       $('syncInfo').textContent='GitHub snapshot · '+fmt(progress.asOf*1000)
       return
     }
     const response=await fetch('/api/team',{headers:{'X-Skykeeper':'team'}})
     if(!response.ok)throw Error()
     data=await response.json();progress=data.progress;stale=false
     $('syncInfo').textContent='GitHub · '+fmt(data.time)
     $('hubNote').textContent='Updates every minute · Posts are public on GitHub.'
   }catch{
     if(!local){$('syncInfo').textContent=progress?'Refresh failed · '+fmt(progress.asOf*1000):'Progress unavailable';return}
     stale=true;$('syncInfo').textContent='Offline'
     $('hubNote').textContent=(data?'Last sync '+fmt(data.time)+'. ':'')+'GitHub unavailable. Check gh authentication and refresh. Editing paused.'
   }finally{busy=false;$('syncTeam').disabled=false;if(!$('hubConfirm').open)paint()}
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
   const text=$('hubKind').value+' · '+(order(selected)&&['UPDATE','ACK','BLOCKED','HANDOFF'].includes($('hubKind').value)?who(selected)+' · ':'')+(order(selected)?.key||who(selected))+' · '+new Date().toISOString()+'\n'+msg
   confirmAction('Post to '+who(selected)+' · #'+selected+'?',text,{action:'comment',number:selected,text})
 }
 $('alise').onclick=e=>{
   const b=e.target.closest('button')
   if(!b||writing)return
   const {channel,tab:t,check,art}=b.dataset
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
 try{jobs=await (await fetch('briefs/index.json')).json();paint();route()}
 catch{$('hubNote').textContent='Unable to load work orders. Reload the page.'}
 setInterval(()=>{if(!$('alise').hidden&&!document.hidden&&!$('hubText').matches(':focus')&&!$('registerSearch')?.matches(':focus')&&!$('queueQuery')?.matches(':focus')&&!$('hubDetail').querySelector('details[open]'))sync()},60000)
})()
