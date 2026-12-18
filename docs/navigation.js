;(()=>{
 const groups=[
  ['World',{atlas:'Atlas',terrain:'Unity views',slopes:'Slopes',river:'River',tiles:'Tiles',survey:'Surveys',places:'Scenes',play:'Story'}],
  ['Library',{production:'Art sheets','first-light':'First Light',towns:'Buildings',catalog:'Parts',materials:'Materials',assembly:'Assembly'}],
  ['Roadmap',{pipeline:'World plan',orders:'Gameplay',studio:'3D Studio',desk:'Team guide',roles:'Roles',tech:'Unity',handoff:'Downloads'}],
  ['Production',{alise:'Board',activity:'Activity',renders:'Renders & QA',usage:'Runtime & cost','alise-next':'Work queue',inventory:'Inventory',batches:'Batches'}]
 ]
 const galleryLink='<a href="skykeeper-renders.html#first-light-homes">First Light Homes</a><a href="skykeeper-renders.html#studio-landmarks">3D Gallery</a>'
 const byId=id=>document.getElementById(id)
 const links=pages=>Object.entries(pages).map(([id,name])=>`<a href="#${id}">${name}</a>`).join('')
 byId('primary').innerHTML=links({overview:'Overview',alise:'Production',atlas:'World',production:'Library'})
 byId('sections').innerHTML=groups.map(([name,pages])=>`<div><strong>${name}</strong>${links(pages)}${name==='Library'?galleryLink:''}</div>`).join('')
 const main=byId('localLinks')
 function navigate(){
   const hash=location.hash.slice(1)||'overview'
   const target=byId(hash)
   const route={__proto__:null,site:'atlas',terrain:'terrain',tiles:'tiles',slopes:'slopes',river:'river',district:'towns',house:'towns',item:'catalog',plate:'production',kit:'production',SK:'studio',thread:'alise'}[hash.split('-')[0]]
   const key=hash==='overview'?hash:groups.some(([,pages])=>Object.hasOwn(pages,hash))?hash:
     route||(/^[LBCSMKR]$/.test(hash)?'places':hash.startsWith('matMAT')?'materials':target?.closest('main>section')?.id||'atlas')
   const i=groups.findIndex(([,pages])=>Object.hasOwn(pages,key))
   const [title,pages]=groups[i]||['Skykeeper',{overview:'Overview'}]
   document.title=i<0?'Skykeeper':pages[key]+' · '+title+' · Skykeeper'
   const active=['World','Library','Production','Production'][i]||'Overview'
   byId('primary').querySelectorAll('a').forEach(a=>a.textContent===active?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'))
   const page=key==='handoff'?'desk':key
   for(const el of document.querySelectorAll('main>section'))el.hidden=el.id!==page
   byId('regions').hidden=page!=='places'
   main.hidden=i<0||key==='activity'
   main.innerHTML=links(pages)+(title==='Library'?galleryLink:'')
   main.querySelector(`[href="#${key}"]`).setAttribute('aria-current','page')
   const current=main.querySelector('[aria-current]')
   main.scrollLeft=current.offsetLeft-main.offsetLeft-(main.clientWidth-current.offsetWidth)/2
   if(!target||target.matches('main>section'))window.scrollTo(0,0)
   else if(i!==3)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}))
 }
 window.addEventListener('hashchange',navigate)
 navigate()
})()
