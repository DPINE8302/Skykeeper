const get = id => document.getElementById('sq-'+id);
const assetRoot = 'building-queue/';
const sheetLink = key => base+'?sheet='+key+'#alise';
const base = 'https://dpine8302.github.io/Skykeeper/';
const repo = 'https://github.com/DPINE8302/Skykeeper';
const viewKinds = {signature:'Master landmark', local:'Smaller landmarks', building:'Buildings'};
let queue, progress, selected;
const el = (tag, text = '', attributes = {}) => {
  const node = document.createElement(tag);
  node.textContent = text;
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  return node;
};
const anchor = (label, url, attributes = {}) => el('a', label, {href:url, ...attributes});
const issueLink = issue => repo + '/issues/' + issue;

function brief(order) {
  const owner = progress?.orders[order.key]?.owner || order.preferred || 'Assigned maker';
  const sheet = base + assetRoot + order.art;
  const task = order.items.map((i, index) => {
    const dimensions = i.dimensions ? ` Envelope W/H/D ${i.dimensions.join(' / ')} m. Door X/Y/Z ${i.door.join(' / ')} m. Inward yaw ${i.yaw}°. Rooms ${i.rooms.join(', ')}.` : '';
    const flags = i.reuse ? ` Reuse the verified ${i.reuse} master geometry and exact dependency revisions. Fit it to the building parcel without rebuilding the landmark.`
      : i.variantOf ? ` Proposed variant of ${i.variantOf}. Match this sheet and obtain a placement decision before integration.`
      : i.pair ? ` Reconcile with related building ${i.pair}; share checked foundations, interfaces and dependencies where applicable.` : '';
    return `${index+1}. ${i.id} · ${i.name} · ${i.site}.${dimensions}${flags}\nReference ${base}art/sites/Site-${i.site}.webp · ${base}#site-${i.site}${i.blueprint ? ' · '+base+'#house-'+i.id : ''}${i.design ? '\n'+i.design+' '+i.interior+' '+i.test : ''}${i.test && !i.design ? '\n'+i.test : ''}`;
  }).join('\n\n');
  return `ORDER ${order.key} · ${order.title}\nWorker ${owner} · Astra 6.3 Ultra · Environment production\nSheet ${sheet}\nReference SHA-256 ${order.sha256}\nQueue ${sheetLink(order.key)}\n\nRead the current director order in #9 and the owning issue. ACK with call sign, real session ID, model and reasoning mode, branch work/${order.key}, Blender and OneDrive access, free disk, and first review plan. Confirm exclusive ownership of the sheet and each subject. Keep one active sheet.\n\nExecute every row in order\n${task}\n\nMatch the approved neutral studio render: silhouette, wall thickness, roof assembly, material seams and relevant interior furnishings. Work in metres. Compare the exterior elevations, roof and cutaway with the original site painting, plan and player-scale view. Check the local mount or foundation, pivot, collision, doorway clearance, moving-part sweep and sightlines. Record gaps requiring art direction or CORE review. Pin reusable dependency revisions for all consumers. No character work.\n\nSave editable source and loose exports, textures, materials, previews and QA with immutable revisions. Upload individually to private OneDrive; record files and checksums, download each required file independently and reopen it. Get the receipt and verify native usability before clearing only verified redundant sheet scratch. Keep canonical files, current shared dependencies and unverified work. Record the render count, model/API calls, actual reported USD cost or Unknown, latest shared free GB, and current UTC storage check. Send HANDOFF with item IDs, revision, receipt confirmation, remaining checks and CORE reviewer. Keep private links out of public GitHub. Ask Alise for the next ready image after handoff. CORE records Unity decisions separately.\n\n${repo}/blob/main/coordination/STUDIO-SHEETS.md`;
}

function issueTemplate(order) {
  return `Sheet: ${order.key}\nWorker: ${order.preferred || 'Unassigned'}\n\n${sheetLink(order.key)}\n\n- [ ] Worker acknowledged this sheet\n${order.items.map(i=>'- [ ] '+i.id+' '+i.name).join('\n')}\n- [ ] Sheet QA reviewed\n- [ ] Cloud receipt verified\n- [ ] Scratch cleared after readback\n\nRenders delivered: Pending\nAPI calls: Unknown\nReported cost USD: Unknown\nCloud free GB: Pending\nStorage check UTC: Pending\n\nOpen the execution prompt on the sheet desk. Record only public-safe evidence here.`;
}

function selectOrder(key) {
  selected = key;
  const order = queue.orders.find(o=>o.key===key);
  if (!order) return;
  const report = progress?.orders[key];
  const owner = report?.owner || (order.preferred ? 'Suggested · '+order.preferred : 'Unassigned');
  const summary = el('div','',{class:'detail-head'});
  const detailTitle = el('div');
  detailTitle.append(el('p',`${key} · ${order.region} · ${viewKinds[order.kind]}`),el('h3',order.title),el('p',owner));
  summary.append(detailTitle,el('span',report?.state || 'Queued',{class:'state'}));
  const details = get('detail');
  details.replaceChildren(summary);
  const art = anchor('',assetRoot+order.art,{class:'art',target:'_blank',rel:'noopener'});
  art.append(el('img','',{src:assetRoot+order.art,alt:order.title+' studio reference with exterior and interior views',loading:'lazy'}));
  details.append(art);
  const actions = el('div','',{class:'actions'});
  const copy = el('button','Copy execution prompt',{type:'button'});
  const live = el('span','',{role:'status'});
  copy.addEventListener('click',async()=>{
    try { await navigator.clipboard.writeText(brief(order)); live.textContent='Prompt copied'; }
    catch { get('prompt').parentElement.open=true; live.textContent='Select the execution prompt below to copy it.'; }
  });
  actions.append(copy,anchor('Download sheet ↓',assetRoot+order.art,{download:''}));
  if (report?.issue) actions.append(anchor('GitHub order #'+report.issue+' ↗',issueLink(report.issue)));
  else if (report?.issues) for (const issue of report.issues) actions.append(anchor('GitHub order #'+issue+' ↗',issueLink(issue)));
  else actions.append(anchor('Prepare GitHub order ↗',repo+'/issues/new?'+new URLSearchParams({
    title:`${key} · ${order.title}`,labels:'studio-sheet',body:issueTemplate(order)
  })));
  actions.append(live);
  details.append(actions,el('p',order.items.length===1?'One subject on this sheet.':`Finish all ${order.items.length} subjects on this sheet before handoff.`));
  const rows=el('ol','',{class:'items'});
  for (const i of order.items) {
    const row=el('li');
    const reference=i.blueprint?.replace('../','') || `#site-${i.site}`;
    row.append(anchor(`${i.id}   ${i.name}`,reference),el('small',i.site+(i.reuse?' · Reuse verified '+i.reuse:i.variantOf?' · Proposed variant of '+i.variantOf:'')+(report?.complete?.includes(i.id)?' · Completion reported':'')));
    rows.append(row);
  }
  const prompt=el('details');
  prompt.append(el('summary','Execution prompt'),el('pre',brief(order),{id:'sq-prompt'}));
  details.append(rows);
  if (report?.telemetry) {
    const r=report.telemetry;
    details.append(el('p',`Reported for this sheet: ${r.renders ?? '—'} renders · ${r.apiCalls ?? 'Unknown'} API calls · ${r.costUSD===null?'Cost unknown':'$'+r.costUSD+' USD'}.`));
  }
  if (report?.previews?.length) {
    const previews=el('div','',{class:'actions'});
    for (const [i,path] of report.previews.entries()) {
      if (/^(?:(?:building-queue\/evidence)|renders)\/[A-Za-z0-9_-]{1,96}\.(png|webp|jpg)$/.test(path)) {
        previews.append(anchor('Verified render '+(i+1)+' ↗', path));
      }
    }
    details.append(previews);
  }
  details.append(prompt);
  for (const button of get('list').querySelectorAll('button')) button.setAttribute('aria-current',String(button.dataset.key===key));
}

function listOrders() {
  const query=get('query').value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const found=queue.orders.filter(order=>{
    const haystack=[order.key,order.title,order.region,...order.items.map(i=>i.id+' '+i.name+' '+i.site)].join(' ').toLowerCase();
    return (!get('kind').value||order.kind===get('kind').value)
      && (!get('region').value||order.region===get('region').value)
      && query.every(q=>haystack.includes(q));
  });
  get('results').textContent=found.length===1?'1 sheet':found.length+' sheets';
  get('list').replaceChildren(...found.map(order=>{
    const button=el('button',order.key+' · '+order.title,{type:'button','data-key':order.key});
    button.append(el('span',order.items.length+' subject'+(order.items.length===1?'':'s')+' · '+(progress?.orders[order.key]?.state||'Queued')));
    button.onclick=()=>{ history.replaceState(null,'','?sheet='+order.key+'#alise'); selectOrder(order.key); };
    return button;
  }));
  if (!found.length) get('detail').replaceChildren(el('p','Try a different ID, region or scope.'));
  else selectOrder(found.some(o=>o.key===selected)?selected:found[0].key);
}

async function readStatus() {
  try {
    const response=await fetch('data/studio-sheet-live.json',{cache:'no-store'});
    if(!response.ok)throw Error();
    progress=await response.json();
    if(!progress.orders)throw Error();
    get('active').textContent=`${progress.active} / ${queue.maxParallel}`;
    const storage = progress.storage;
    const usage = progress.usage;
    if (storage) get('storage').textContent = storage.freeGB+' GB · '+new Date(storage.storageCheck).toLocaleString();
    if (usage) {
      get('renders').textContent=usage.renders;
      get('calls').textContent=usage.callsReported?usage.apiCalls+' · '+usage.callsReported+'/'+usage.handedOff+' receipts':'Awaiting reports';
      get('cost').textContent=usage.costReported?'$'+usage.costUSD+' USD · '+usage.costReported+'/'+usage.handedOff+' receipts':'Awaiting reports';
    }
    const recovery=get('recovery');
    const stale=Object.entries(progress.orders).filter(([,o])=>o.state==='In progress' &&
      (o.closed||Date.now()-Date.parse(o.updated)>75*60*1000)).map(([id])=>id);
    const warning=storage&&storage.freeGB<15?'Shared cloud space is below 15 GB. Refill pauses until a fresh storage check clears it.':
      stale.length?'Needs a check-in: '+stale.join(', ')+'. Recover the last checkpoint in its owning issue before moving the claim.':'';
    recovery.textContent=warning;
    recovery.hidden=!warning;
    get('phase').textContent=progress.held?'Production on hold. Check the director’s desk and confirm the private workspace before claiming a sheet.':
      progress.overlap||progress.active>queue.maxParallel?'Resolve overlapping claims with Alise before refilling a slot.':
      progress.mastersDone?'Master landmark handoffs are recorded. Refill with the next ready sheet.':
      'Master landmark phase. Start with ST-01 through ST-06, then ST-07 as a slot opens.';
  } catch {
    get('phase').textContent='Live GitHub status is unavailable. Confirm claims and holds on the director’s desk.';
  }
  listOrders();
}

async function start() {
  const response=await fetch('data/studio-sheet-register.json');
  if(!response.ok)throw Error();
  queue=await response.json();
  for(const region of new Set(queue.orders.map(o=>o.region)))get('region').append(el('option',region));
  for(const {path,label} of queue.portfolio)get('downloads').append(anchor(label+' ↓',assetRoot+path,{download:''}));
  for(const id of ['query','kind','region'])get(id).addEventListener(id==='query'?'input':'change',listOrders);
  const params=new URLSearchParams(location.search);
  const requested=params.get('sheet');
  selected=queue.orders.some(o=>o.key===requested)?requested:queue.orders[0].key;
  if (params.get('studio')==='references') requestAnimationFrame(()=>get('references').scrollIntoView());
  get('refresh').addEventListener('click',readStatus);
  await readStatus();
}
let started=false;
function route(){
  const active=location.hash==='#alise';
  document.getElementById('bq-overview').hidden=!active;
  if(active&&!started){
    started=true;
    start().catch(()=>{started=false;get('phase').textContent='The sheet register could not be loaded. Reload this page.';});
  }
}
get('refresh')?.addEventListener('click',()=>{if(!started)route();});
document.getElementById('syncTeam')?.addEventListener('click',()=>{if(queue&&location.hash==='#alise')readStatus();});
addEventListener('hashchange',route);
setInterval(()=>{if(queue&&!document.hidden&&location.hash==='#alise'&&!get('detail').querySelector('details[open]'))readStatus();},60000);
route();
