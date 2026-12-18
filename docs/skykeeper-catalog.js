const catalog=document.getElementById('asset-catalog');
if(catalog) install(catalog);

function install(root){
 const find=q=>root.querySelector(q);
 const collections=find('[data-collections]'),toolbar=find('[data-toolbar]'),search=find('[data-search]');
 const status=find('[data-status]'),retry=find('[data-retry]'),list=find('[data-results]'),nav=find('[data-pages]');
 const previous=find('[data-prev]'),next=find('[data-next]'),pageLabel=find('[data-page]'),reset=find('[data-reset]');
 const keys=['collection','edition','kind','category'];
 const selects=Object.fromEntries(keys.map(k=>[k,find('[data-filter="'+k+'"]')]));
 const blanks={collection:'All collections',edition:'All editions',kind:'All asset types',category:'All categories'};
 const unknown='Not recorded',limit=36,numbers=new Intl.NumberFormat('en-US');
 const normalize=s=>s.normalize('NFKD').replace(/\p{M}+/gu,'').toLowerCase().trim();
 const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
 const dataUrl=new URL('skykeeper-catalog.json',import.meta.url);
 let rows=[],page=0,epoch=0;
 const val=(r,k)=>r[k]===null?unknown:r[k];
 function option(v,title){const o=el('option',title);o.value=v;return o;}
 function initControls(){
  for(const k of keys){
   const vals=[...new Set(rows.map(r=>val(r,k)))].sort((a,b)=>a.localeCompare(b,'en'));
   selects[k].replaceChildren(option('',blanks[k]),...vals.map(v=>option(v,v)));
  }
  const preferred=['First Light','Refresh','Buildings','Landmarks'];
  const actual=new Map();
  for(const r of rows)actual.set(r.collection,(actual.get(r.collection)||0)+1);
  collections.replaceChildren();
  const pill=(name,v,count)=>{
   const li=el('li'),b=el('button',name+' · '+numbers.format(count));b.type='button';b.dataset.collection=v;
   b.addEventListener('click',()=>{selects.collection.value=v;page=0;paint();});
   li.append(b);collections.append(li);
  };
  pill('All assets','',rows.length);
  for(const name of [...preferred,...[...actual.keys()].filter(v=>!preferred.includes(v))])if(actual.has(name))pill(name,name,actual.get(name));
 }
 function card(r){
  const li=el('li',undefined,'skc-row');
  li.append(el('h3',r.name),el('span',r.id,'skc-id'),
   el('span',r.collection===r.kind?r.kind:r.collection+' · '+r.kind,'skc-details'),
   el('span',r.category,'skc-details'));
  if(r.edition===null||r.edition!==r.collection)li.append(el('span',r.edition===null?'Edition not recorded':r.edition,'skc-details'));
  if(r.verifiedRender===true&&root.hasAttribute('data-enable-verified-render-action')){
   const action=el('button','View render','skc-render');
   action.type='button';action.setAttribute('aria-label','View verified render of '+r.name);
   action.onclick=()=>root.dispatchEvent(new CustomEvent('skykeeper:open-verified-render',{bubbles:true,detail:{id:r.id}}));
   li.append(action);
  }
  return li;
 }
 function paint(){
  const terms=normalize(search.value).split(/\s+/).filter(Boolean);
  const filtered=rows.filter(r=>keys.every(k=>!selects[k].value||selects[k].value===val(r,k))&&terms.every(t=>r.keywords.includes(t)));
  const pages=Math.ceil(filtered.length/limit);
  page=Math.max(0,Math.min(page,pages-1));
  const first=page*limit,last=Math.min(first+limit,filtered.length);
  const partial=document.createDocumentFragment();
  for(const r of filtered.slice(first,last))partial.append(card(r));
  list.replaceChildren(partial);
  const n=v=>numbers.format(v);
  status.textContent=filtered.length?'Showing '+n(first+1)+'–'+n(last)+' of '+n(filtered.length)+(filtered.length===rows.length?' entries.':' matching entries ('+n(rows.length)+' total).'):'No matching entries. Clear a filter or try a different search.';
  const current=selects.collection.value;
  for(const button of collections.querySelectorAll('button'))button.setAttribute('aria-pressed',String(button.dataset.collection===current));
  nav.hidden=pages<2;previous.disabled=page<=0;next.disabled=page>=pages-1;
  pageLabel.textContent='Page '+n(page+1)+' of '+n(pages||1);
 }
 function changed(){page=0;paint();}
 search.addEventListener('input',changed);
 for(const k of keys)selects[k].addEventListener('change',changed);
 reset.addEventListener('click',()=>{for(const k of keys)selects[k].value='';search.value='';changed();search.focus();});
 previous.addEventListener('click',()=>{if(previous.disabled)return;page--;paint();if(previous.disabled)next.focus({preventScroll:true});});
 next.addEventListener('click',()=>{if(next.disabled)return;page++;paint();if(next.disabled)previous.focus({preventScroll:true});});
 async function load(){
  const ticket=++epoch;
  retry.hidden=true;status.textContent='Loading catalog…';
  try{
   const response=await fetch(dataUrl,{cache:'no-cache',credentials:'same-origin'});
   if(!response.ok)throw new Error('HTTP '+response.status);
   const data=await response.json();
   if(data.schema!==1||!Array.isArray(data.entries)||data.summary?.count!==data.entries.length)throw new Error('Unexpected data');
   const index=new Set();const fields=['id','name','category','collection','kind'];
   rows=data.entries.map(r=>{
    if(!r||fields.some(k=>typeof r[k]!=='string'||!r[k]||r[k].length>190)||r.edition!==null&&typeof r.edition!=='string'||index.has(r.id))throw new Error('Invalid record');
    index.add(r.id);return {...r,keywords:normalize(fields.map(k=>r[k]).concat(r.edition??unknown).join(' '))};
   });
   if(ticket!==epoch)return;
   initControls();toolbar.hidden=false;collections.hidden=false;paint();
  }catch(e){
   if(ticket!==epoch)return;
   toolbar.hidden=true;collections.hidden=true;nav.hidden=true;list.replaceChildren();
   status.textContent='The asset catalog couldn’t load. The verified renders above are still available.';
   retry.hidden=false;
  }
 }
 retry.addEventListener('click',load);
 load();
}
