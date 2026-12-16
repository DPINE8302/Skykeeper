;(()=>{
 const groups=[
  ['World',{atlas:'Atlas',terrain:'Unity views',slopes:'Slopes',river:'River',tiles:'Tiles',survey:'Surveys',places:'Scenes',play:'Story'}],
  ['Library',{towns:'Buildings',production:'Art sheets',catalog:'Parts',materials:'Materials',assembly:'Assembly'}],
  ['Production',{pipeline:'World plan',orders:'Gameplay',studio:'3D Studio',desk:'Team guide',roles:'Roles',tech:'Unity',handoff:'Downloads'}],
  ['Alise',{alise:'Overview',renders:'Renders & QA',usage:'Runtime & cost','alise-next':'Work queue',inventory:'Inventory',batches:'Batches'}]
 ]
 const byId=id=>document.getElementById(id)
 const links=pages=>Object.entries(pages).map(([id,name])=>`<a href="#${id}">${name}</a>`).join('')
 byId('primary').innerHTML=groups.map(([name,pages])=>links({[Object.keys(pages)[0]]:name})).join('')
 byId('sections').innerHTML=groups.map(([name,pages])=>`<div><strong>${name}</strong>${links(pages)}</div>`).join('')
 const main=byId('localLinks')
 function navigate(){
   const hash=location.hash.slice(1)||'atlas'
   const target=byId(hash)
   const route={__proto__:null,site:'atlas',terrain:'terrain',tiles:'tiles',slopes:'slopes',river:'river',district:'towns',house:'towns',item:'catalog',plate:'production',kit:'production',SK:'studio',thread:'alise'}[hash.split('-')[0]]
   const key=groups.some(([,pages])=>Object.hasOwn(pages,hash))?hash:
     route||(/^[LBCSMKR]$/.test(hash)?'places':hash.startsWith('matMAT')?'materials':target?.closest('main>section')?.id||'atlas')
   const i=groups.findIndex(([,pages])=>Object.hasOwn(pages,key))
   const [title,pages]=groups[i]
   document.title=pages[key]+' · '+title+' · Skykeeper'
   byId('primary').querySelectorAll('a').forEach((a,j)=>j===i?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'))
   const page=key==='handoff'?'desk':key
   for(const el of document.querySelectorAll('main>section'))el.hidden=el.id!==page
   byId('regions').hidden=page!=='places'
   main.innerHTML=links(pages)
   main.querySelector(`[href="#${key}"]`).setAttribute('aria-current','page')
   const current=main.querySelector('[aria-current]')
   main.scrollLeft=current.offsetLeft-main.offsetLeft-(main.clientWidth-current.offsetWidth)/2
   if(!target||target.matches('main>section'))window.scrollTo(0,0)
   else if(i!==3)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}))
 }
 window.addEventListener('hashchange',navigate)
 navigate()
})()
