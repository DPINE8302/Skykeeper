const gallery=document.getElementById('asset-catalog');
if(gallery) init(gallery);
function init(root){
  const find=s=>root.querySelector(s), field=find('[data-search]'), edition=find('[data-edition]'), grid=find('[data-results]');
  const status=find('[data-status]'), retry=find('[data-retry]'), nav=find('[data-pages]'), prev=find('[data-prev]'), next=find('[data-next]'), pageLabel=find('[data-page]');
  const chips=[...root.querySelectorAll('[data-group]')], number=new Intl.NumberFormat('en-US');
  const format=n=>number.format(n), norm=s=>String(s??'').normalize('NFKD').replace(/\p{M}+/gu,'').toLowerCase().trim();
  const limit=36, unlisted=':edition-not-listed'; let records=[], page=0, category='', ticket=0;
  const payload=JSON.parse(document.getElementById('data').textContent);
  const images=new Map(payload.cards.map(card=>[card.id,card]));
  const originImage=value=>typeof value==='string'&&(value==='art/first-light/hearth-lounge.webp'||/^(?:art\/(?:first-light\/models|landmark-stills|verified-archive)|building-queue\/evidence|renders)\/[A-Za-z0-9_.-]+\.webp$/.test(value));
  const approved=card=>card&&originImage(card.image)&&(!card.thumb||originImage(card.thumb));
  const element=(name,cls,text)=>{const e=document.createElement(name);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
  function group(entry,card){
    if(approved(card)&&['landmarks','buildings','assets','vegetation'].includes(card.browseCategory))return card.browseCategory;
    if(entry.kind==='Landmarks')return 'landmarks';
    if(/building|interior/i.test(entry.kind))return 'buildings';
    if(/plant|vegetation/i.test(entry.kind))return 'vegetation';
    return 'assets';
  }
  function tile(row,renderIds){
    const card=row.render;

    const btn=element('button','card photo-entry');btn.type='button';btn.dataset.assetId=row.id;
    btn.setAttribute('aria-label','Open '+row.name);
    const canvas=element('span','card-media');
    const image=document.createElement('img');image.alt=row.name;image.loading='lazy';image.decoding='async';image.src=card.thumb||card.image;
    image.onerror=()=>{if(card.thumb&&image.getAttribute('src')===card.thumb){image.src=card.image;return;}btn.hidden=true;};
    canvas.append(image);
    btn.append(canvas,element('strong','card-title',row.name),element('span','card-id',row.edition||row.collection));
    btn.onclick=()=>root.dispatchEvent(new CustomEvent('skykeeper:open-verified-render',{bubbles:true,detail:{id:row.id,ids:renderIds}}));
    if(!Array.isArray(card.views)||!card.views.length)return btn;
    const entry=element('article','photo-tile');
    const angles=element('div','photo-angle-strip');angles.setAttribute('role','group');angles.setAttribute('aria-label',row.name+' image angles');
    for(const [i,v] of card.views.entries()){
      if(!originImage(v.image))continue;
      const open=element('button','photo-angle');open.type='button';open.setAttribute('aria-label','Open '+row.name+' · '+v.label);
      const frame=element('img');frame.alt='';frame.loading='lazy';frame.decoding='async';frame.src=v.image;
      frame.onerror=()=>{open.hidden=true;};
      open.append(frame);
      open.onclick=()=>root.dispatchEvent(new CustomEvent('skykeeper:open-verified-render',{bubbles:true,detail:{id:row.id,ids:renderIds,angleIndex:i+1}}));
      angles.append(open);
    }
    entry.append(btn,angles);return entry;
  }
  function paint(scroll=false){
    const q=norm(field.value).split(/\s+/).filter(Boolean);
    const searched=records.filter(r=>q.every(x=>r.words.includes(x)));
    const editionCounts=new Map();
    let editionTotal=0;
    for(const r of searched){
      if(category&&r.group!==category)continue;
      const key=r.edition||unlisted;
      editionCounts.set(key,(editionCounts.get(key)||0)+1);
      editionTotal++;
    }
    for(const opt of edition.options){
      const count=opt.value?editionCounts.get(opt.value)||0:editionTotal;
      opt.textContent=opt.dataset.label+' ('+format(count)+')';
    }
    const matching=searched.filter(r=>!edition.value||edition.value===(r.edition||unlisted));
    const counts=new Map();
    for(const r of matching){const n=counts.get(r.group)||{all:0,withImage:0};n.all++;if(r.render)n.withImage++;counts.set(r.group,n);}
    for(const b of chips){b.setAttribute('aria-pressed',String(category===b.dataset.group));b.querySelector('[data-total]').textContent=format(counts.get(b.dataset.group)?.all||0);}
    const rows=category?matching.filter(r=>r.group===category):matching;
    const renderIds=rows.filter(r=>r.render).map(r=>r.id);
    const total=rows.length,pages=Math.max(1,Math.ceil(total/limit));page=Math.max(0,Math.min(page,pages-1));
    const lo=page*limit,hi=Math.min(total,lo+limit),fragment=document.createDocumentFragment();
    for(const r of rows.slice(lo,hi))fragment.append(tile(r,renderIds));
    grid.replaceChildren(fragment);
    status.textContent=total?format(lo+1)+'–'+format(hi)+' of '+format(total):'No matching assets.';
    nav.hidden=pages<=1;prev.disabled=page===0;next.disabled=page>=pages-1;
    pageLabel.textContent='Page '+format(page+1)+' of '+format(pages);
    if(scroll)root.scrollIntoView({block:'start'});
  }
  const reset=()=>{page=0;paint();};
  for(const b of chips)b.onclick=()=>{category=category===b.dataset.group?'':b.dataset.group;reset();};
  field.addEventListener('input',reset);edition.addEventListener('change',reset);
  prev.onclick=()=>{if(!prev.disabled){page--;paint(true);if(prev.disabled&&!next.disabled)next.focus({preventScroll:true});}};
  next.onclick=()=>{if(!next.disabled){page++;paint(true);if(next.disabled&&!prev.disabled)prev.focus({preventScroll:true});}};
  async function load(){
    const request=++ticket;retry.hidden=true;status.textContent='Loading gallery…';
    try{
      const file=await fetch(new URL('skykeeper-catalog.json?v=hearth-lounge',import.meta.url),{cache:'no-cache'});
      if(!file.ok)throw Error('catalog unavailable');
      const data=await file.json();
      if(data.schema!==1||!Array.isArray(data.entries)||data.summary?.count!==data.entries.length)throw Error('catalog invalid');
      if(request!==ticket)return;
      const seen=new Set();
      records=data.entries.map((r,i)=>{
        if(typeof r.id!=='string'||typeof r.name!=='string'||seen.has(r.id))throw Error('invalid record');
        seen.add(r.id);
        const c=images.get(r.id),render=approved(c)?c:null;
        return {...r,i,render,group:group(r,c),words:norm([r.id,r.name,r.edition,r.collection,r.kind,r.category].join(' '))};
      }).filter(r=>r.render);
      const ranks={landmarks:0,buildings:1,assets:2,vegetation:3};
      records.sort((a,b)=>ranks[a.group]-ranks[b.group]||
        (a.group==='buildings'?Number(b.id.startsWith('FL-MODEL-'))-Number(a.id.startsWith('FL-MODEL-')):0)||a.i-b.i);
      if(records.length!==[...images.values()].filter(approved).length)throw Error('render catalog mismatch');
      const names=[...new Set(records.map(r=>r.edition).filter(Boolean))].sort();
      const options=[new Option('All editions',''),...names.map(n=>new Option(n,n))];
      if(records.some(r=>!r.edition)) options.push(new Option('Edition not listed',unlisted));
      for(const opt of options) opt.dataset.label=opt.textContent;
      edition.replaceChildren(...options);
      paint();
    }catch(e){
      if(request!==ticket)return;
      grid.replaceChildren();nav.hidden=true;status.textContent='The gallery couldn’t load.';retry.hidden=false;
    }
  }
  retry.onclick=load;load();
}
