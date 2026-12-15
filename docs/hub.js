;(async function skykeeperHub(){
 const $=id=>document.getElementById(id), local=location.origin==='http://127.0.0.1:8769'
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
 const repo='https://github.com/DPINE8302/Skykeeper'
 const names={0:'Overview',9:'Director’s desk',7:'Discussion',8:'CORE review'}
 const hints={ORDER:'Priority, deliverable, constraints, completion test and replaced order',ACK:'Call sign, session ID, branch, first proof and access gaps',UPDATE:'Part ID, measured result, evidence and next step',BLOCKED:'Impact, attempted fix and decision needed',HOLD:'Affected scope and conditions for resuming',HANDOFF:'Revision, PR, manifest, upload verification and defects',REVIEW:'Revision, independent test, decision and next owner'}
 const fmt=s=>new Date(s).toLocaleString([], {month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})
 let jobs=[],data=null,selected=0,busy=false,stale=false,writing=false,tab='Tasks',pending=null
 const drafts={}
 function route(){
   const active=location.hash==='#alise'
   $('alise').hidden=!active
   document.querySelector('main').hidden=active
   if(active){window.scrollTo(0,0);if(jobs.length)sync()}
 }
 window.addEventListener('hashchange',route)
 route()
 const row=n=>data?.rows[n], who=n=>names[n]||jobs[n-1]?.agent
 const total=r=>r?.tasks.filter(t=>t.done).length||0
 function status(n){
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
   return `<div class=hubLine><h2>Shift overview</h2><a href="#studio">All briefs →</a></div>
    <div class=hubCards>${jobs.map((j,i)=>{
      const n=i+1,r=row(n),s=status(n)
      return go(n,`<img src="preview/${j.refs[0]}.jpg" alt=""><div><small>${j.key} · ${j.agent}</small><strong>${j.name}</strong>
      <div class="hubLine"><span class="${['Blocked','On hold'].includes(s)?'caution':''}">${s}</span>${r?total(r)+' / '+r.tasks.length:j.ids.length+' parts'}</div>${meter(n)}</div>`)
    }).join('')}</div>
    ${data?`<h3>Team activity</h3>${events(feed.slice(0,15))}
    <details><summary>Independent review · GitHub main</summary>
    <p>Accepted assets　${esc(data.reviews.assets.join(', ')||'None')}</p>
    <p>Buildings　${esc(data.reviews.houses.join(', ')||'None')}</p>
    <p>Other signoffs　${esc(data.reviews.gates.join(', ')||'None')}</p>
    <p>Recheck　${esc(data.reviews.stale.join(', ')||'None')}</p>
    <p>Room-level approval is untracked. The 316 planned rooms require individual walkthroughs.</p></details>`:
    '<h3>Working together</h3><p>Choose an agent to read their brief and inspect their parts. Open the private hub for live checklists and messages.</p>'}
    <div class=hubLinks><a href="#pipeline">World plan</a><a href="#handoff">Downloads</a><a href="${repo}/blob/main/coordination/TEAM.md">Team guide ↗</a></div>`
 }
 function detail(n){
   const j=jobs[n-1],r=row(n)
   const buttons=['Tasks','Thread','Brief']
   const header=`<div class="hubLine"><h2>${who(n)}</h2><a href="${repo}/issues/${n}">GitHub #${n} ↗</a></div>
    ${j?`<p>${j.role}　·　${j.key}　·　${j.name}</p>`:''}
    ${r?`<div class="hubLine"><b>${j?status(n)+' · ':''}${total(r)} of ${r.tasks.length} checked</b><span>${fmt(r.updated)}</span></div>${meter(n)}`:''}
    ${r&&j?`<p class=hubFine>${acknowledged(n)?'ACK reported':'Awaiting explicit ACK'} · ${data.branches['work/'+j.key]?'Branch '+esc(data.branches['work/'+j.key]):'No matching remote branch'} · ${j.ids.filter(id=>data.reviews.assets.includes(id)).length}/3 approved</p>`:''}`
   const brief=j?`<div class=hubLinks>${j.ids.map(id=>`<a href="#item-${id}">${id}</a>`).join('')}<a href="#${j.key}">Open studio card →</a></div>
     <p>${esc(j.task)}</p><div class="hubPics">${j.refs.map(f=>`<button data-art="${f}"><img src="preview/${f}.jpg" alt="${f}"></button>`).join('')}</div>
     <ol>${j.steps.map(s=>`<li>${esc(s)}</li>`).join('')}</ol><b>${esc(j.target)}</b><p>${esc(j.peer)}</p>
     <button type="button" id="copyHubPrompt">Copy prompt</button><details><summary>Full agent prompt</summary><pre id=hubPrompt>Loading…</pre></details>`:''
   if(!r)return header+(brief||'<p>Read private instructions and reports in the signed-in hub.</p>')
   const menu=`<div class=hubTabs>${buttons.map(t=>`<button data-tab="${t}" aria-pressed="${t===tab}">${t==='Thread'?t+' ('+r.events.length+')':t}</button>`).join('')}</div>`
   const tasks=r.tasks.map((t,i)=>`<button class=hubTask data-check="${i}" aria-pressed="${t.done}" ${stale?'disabled':''}><span>${t.done?'✓':' '}</span>${esc(t.text)}</button>`).join('')
   return header+menu+(tab==='Tasks'?(tasks||'<p>Use the thread for design questions.</p>'):tab==='Thread'?events(r.events.map(e=>({...e,n}))):brief+`<details ${j?'':'open'}><summary>Original GitHub order</summary><pre>${esc(r.body)}</pre></details>`)
 }
 function paint(){
   const group=jobs.map((j,i)=>row(i+1)).filter(Boolean)
   const metrics=data?[
      [jobs.filter((_,i)=>acknowledged(i+1)).length+'/6','Acknowledged'],
      [group.reduce((s,r)=>s+total(r),0)+'/'+group.reduce((s,r)=>s+r.tasks.length,0),'Tasks checked'],
      [jobs.filter((_,i)=>['Blocked','On hold'].includes(status(i+1))).length,'Blocked or held'],
      [data.reviews.assets.length+'/504','Catalogue approved'],
      [data.reviews.houses.length+'/96','Buildings approved']
   ]:[[6,'Specialists'],[18,'Assigned parts'],[504,'Catalogue parts'],[96,'Building plans'],[316,'Planned rooms']]
   $('hubCounts').innerHTML=metrics.map(([v,k])=>`<div><b>${v}</b><span>${k}</span></div>`).join('')
   $('hubChannels').innerHTML=[0,9,7,8].map(n=>go(n,who(n))).join('')
   $('hubCrew').innerHTML=jobs.map((j,i)=>go(i+1,`<span class=hubInitial>${j.agent[0]}</span><span><strong>${j.agent}</strong><span>${status(i+1)}</span></span>`)).join('')
   $('hubDetail').innerHTML=selected?detail(selected):overview()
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
   $('hubForm').hidden=!data||!selected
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
   if(innerWidth<800)document.querySelector('.hubWork').scrollIntoView()
 }
 async function sync(){
   if(!local||busy||writing||$('hubConfirm').open)return
   busy=true;$('syncTeam').disabled=true
   $('syncInfo').textContent='Reading GitHub…'
   try{
     const response=await fetch('/api/team',{headers:{'X-Skykeeper':'team'}})
     if(!response.ok)throw Error()
     data=await response.json();stale=false
     $('syncInfo').textContent='GitHub · '+fmt(data.time)
     $('hubNote').textContent='Private · Updates every 60 seconds while open. ACK means a worker reported reading the order. Confirm launch permission at the director’s desk.'
   }catch{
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
   const text=$('hubKind').value+' · '+(jobs[selected-1]?.key||who(selected))+' · '+new Date().toISOString()+'\n'+msg
   confirmAction('Post to '+who(selected)+' · #'+selected+'?',text,{action:'comment',number:selected,text})
 }
 $('alise').onclick=e=>{
   const b=e.target.closest('button')
   if(!b||writing)return
   const {channel,tab:t,check,art}=b.dataset
   if(channel!==undefined)select(+channel)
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
 $('syncTeam').hidden=!local
 $('syncTeam').onclick=sync
 if(!local){
   $('syncInfo').textContent='Public briefs'
   $('hubNote').innerHTML='Private progress and posting are available in the same hub on your Mac. <a href="http://127.0.0.1:8769/#alise">Open local hub ↗</a> · <a href="'+repo+'/blob/main/coordination/HUB.md">Setup</a>'
 }
 try{jobs=await (await fetch('briefs/index.json')).json();paint();route()}
 catch{$('hubNote').textContent='Unable to load work orders. Reload the page.'}
 setInterval(()=>{if(!$('alise').hidden&&!document.hidden&&!$('hubText').matches(':focus')&&!$('hubDetail').querySelector('details[open]'))sync()},60000)
})()
