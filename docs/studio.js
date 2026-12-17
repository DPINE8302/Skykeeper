async function openStudio(){
 const list=document.querySelector('#jobs')
 try {
  const response=await fetch('briefs/index.json')
  if(!response.ok)throw Error('Missing orders')
  const jobs=await response.json()
  list.innerHTML=jobs.map(({key,name,task,ids,refs,thread,agent,role,target,steps,peer})=>`
   <article id="${key}">
    <a href="art/${refs[0]}" target="_blank" rel="noopener"><img loading="lazy" alt="${name} scene reference" src="preview/${refs[0]}.jpg"></a>
    <div class="brief">
    <small><a href="#${key}">${key}</a> · ${agent} / ${role}</small><h3>${name}</h3>
    <div class=ids>${ids.map(id=>`<a href="#item-${id}">${id}</a>`).join('')}</div>
    <p>${task}</p>
    <details class=duties><summary>${agent}’s checklist</summary>
    <ol>${steps.map((step,i)=>`<li><b>${ids[i]}</b> · ${step}</li>`).join('')}</ol>
    <b>${target}</b><p>${peer}</p><a href="${thread}">Update checklist on GitHub ↗</a></details>
    <div class=refs>${refs.map((r,i)=>`<a href="art/${r}" target="_blank" rel="noopener" title="${r}"><img loading="lazy" src="preview/${r}.jpg" alt="">${i?r.slice(0,-4):'Scene'}</a>`).join('')}</div>
    <div class=row><button data-copy="${key}">Copy prompt</button><a href="${thread}">Work thread ↗</a></div>
    <details><summary>Read prompt</summary><a href="briefs/${key}.md" download>Download Markdown</a><pre tabindex="0">Loading…</pre></details>
    <div role=status></div></div></article>`).join('')
  for(const button of list.querySelectorAll('button')){
   const panel=button.closest('article'), details=panel.querySelector('details'), pre=panel.querySelector('pre'), status=panel.querySelector('[role=status]')
   const ready=fetch('briefs/'+button.dataset.copy+'.md').then(r=>{if(!r.ok)throw Error();return r.text()}).then(t=>pre.textContent=t).catch(()=>{pre.textContent='Brief unavailable. Reload the page.';button.disabled=true})
   button.onclick=async()=>{
    await ready
    if(button.disabled)return
    try{await navigator.clipboard.writeText(pre.textContent);status.textContent=button.dataset.copy+' prompt copied.'}
    catch{details.open=true;pre.focus();getSelection().selectAllChildren(pre);status.textContent='Press ⌘C or Ctrl+C to copy.'}
   }
  }
  if(/^#SK-0[1-6]$/.test(location.hash))document.querySelector(location.hash)?.scrollIntoView()
 } catch {list.innerHTML='Could not load briefs. <a href="https://github.com/DPINE8302/Skykeeper/tree/main/docs/briefs">Open GitHub copies</a>'}
}
openStudio()
const menu=document.getElementById('more')
function menuState(expanded){menu.setAttribute('aria-expanded',String(expanded))}
menu.onclick=()=>menuState(menu.getAttribute('aria-expanded')!=='true')
document.addEventListener('click',event=>{if(!menu.contains(event.target))menuState(false)})
document.addEventListener('keydown',event=>{
 if(event.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){menuState(false);menu.focus()}
})
