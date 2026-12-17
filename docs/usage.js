// Both the Pages export and the loopback hub supply the same cumulative ledger.
const usageView = (() => {
  let currency = 'USD', step = 3600, metric = 'Cost', maker = ''
  const number = n => Math.round(n).toLocaleString('en-US')
  const duration = s => {
    const minutes = Math.round(s/60)
    return Math.floor(minutes/60)+'h '+minutes%60+'m'
  }
  const date = (s, time=false) => new Date(s*1000).toLocaleString('en-US',{
    timeZone:'UTC',month:'short',day:'numeric',...(time?{hour:'2-digit',minute:'2-digit',hourCycle:'h23'}:{})
  })
  const escape = value => String(value).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')

  // Allocate only the recorded duration, spreading pauses and aggregate
  // continuation time evenly within the known bounds. Totals use raw seconds.
  function series(entries, start, step) {
    const end = Math.max(...entries.map(e=>e.end))
    const bins = Array(Math.max(1,Math.ceil((end-start)/step))).fill(0)
    for(const e of entries){
      if(e.end===e.start){
        bins[Math.min(bins.length-1,Math.floor((e.start-start)/step))]+=e.seconds
        continue
      }
      for(let t=e.start;t<e.end;){
        const i=Math.floor((t-start)/step)
        const through=Math.min(e.end,start+(i+1)*step)
        bins[i]+=e.seconds*(through-t)/(e.end-e.start)
        t=through
      }
    }
    return bins
  }

  function render(box,progress,repo){
    const model=progress?.simulation
    if(!model?.entries?.length){
      box.textContent=progress?'No recorded usage':'Loading usage…'
      return
    }
    const agents=[...new Set(model.entries.map(e=>e.agent||'Shared'))].sort()
    // Allow a fresh, fully staffed snapshot to advance between publications.
    // Never project beyond one reporting cycle or across a known hold.
    const now=Math.floor(Date.now()/60000)*60
    const live=model.slots && !progress.previewSnapshot && !progress.held &&
      !progress.studio.held && progress.studio.active===model.slots
    const through=live?Math.max(progress.asOf,Math.min(now,progress.asOf+3600)):progress.asOf
    if(!agents.includes(maker))maker=''
    const entries=model.entries.filter(e=>!maker||(e.agent||'Shared')===maker)
      .map(e=>model.slots?{...e,end:through,seconds:through-e.start}:e)
    const first=Math.min(...entries.map(e=>e.start)),last=Math.max(...entries.map(e=>e.end))
    const unit=Math.max(step,Math.ceil((last-first)/3600/180)*3600)
    const start=Math.floor(first/unit)*unit
    const bins=series(entries,start,unit)
    const seconds=entries.reduce((sum,e)=>sum+e.seconds,0)
    const inputRate=currency==='USD'?model.inputUSD:model.read
    const outputRate=currency==='USD'?model.outputUSD:model.write
    const money=n=>n.toLocaleString('en-US',{style:'currency',currency,currencyDisplay:'narrowSymbol'})
    const tokens=s=>s*(model.input+model.output)/3600
    const cost=s=>s*(model.input*inputRate+model.output*outputRate)/3600000000
    const format=s=>metric==='Cost'?money(cost(s)):metric==='Tokens'?number(tokens(s)):duration(s)
    const max=Math.max(...bins,1)
    const stamp=i=>date(start+i*unit,unit<86400)
    const bar=(s,i)=>'<button type="button" aria-label="'+stamp(i)+' UTC · '+format(s)+'" style="--bar:'+100*s/max+'%"><i></i></button>'
    const spark=(title,value)=>'<div><span>'+title+'</span><b>'+value+'</b><div class="microBars" aria-hidden="true">'+
      bins.map(s=>'<i style="height:'+100*s/max+'%"></i>').join('')+'</div></div>'
    const toggle=(name,options,current)=>'<div class="usageOptions">'+options.map(o=>
      '<button type="button" data-'+name+'="'+o+'" aria-pressed="'+(current===o)+'">'+o+'</button>').join('')+'</div>'
    const labels=Array.from(new Set([0,Math.floor(bins.length/2),bins.length-1]))
    const detail=box.querySelector('details')?.open
    const sources=(model.receipts||entries).filter(e=>!maker||e.agent===maker).map(e=>{
      const link=e.order?repo+'/issues/'+e.issue:e.checkpoint?repo+'/issues/9#issuecomment-'+e.checkpoint:repo+'/issues/10'
      const name=e.order|| (e.checkpoint?'Continuations':'Production')
      return '<tr><td><a href="'+link+'">'+escape(name)+'</a></td><td>'+escape(e.agent||'Shared')+'</td><td>'+duration(e.seconds)+'</td><td>'+number(tokens(e.seconds))+'</td><td>'+money(cost(e.seconds))+'</td></tr>'
    }).join('')
    box.innerHTML=`
      <div class="usageHead"><h2>Usage</h2>
        <select aria-label="Filter by maker" id="usageMaker"><option value="">All makers</option>${agents.map(a=>'<option '+(maker===a?'selected':'')+'>'+escape(a)+'</option>').join('')}</select>
        <button id="usageExport">Export <svg aria-hidden="true" height="15" width="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 1v9m-4-4 4 4 4-4M2 10v4h12v-4"/></svg></button>
      </div>
      <div class="usageSummary">
        <div class="usageMain">
          <div class="usageHead"><span>Total spend</span>${toggle('currency',['USD','THB'],currency)}</div>
          <div class="usageAmount"><span>≈</span> ${money(cost(seconds))}</div>
          ${model.slots?`<div class="usageFormula">Astra 6.3 Ultra · ${entries.length} ${maker?'agent':'agents'} × ${duration(last-first)}</div>`:''}
          <div class="usageHead usageControls">${toggle('metric',['Cost','Tokens','Runtime'],metric)}
            <select aria-label="Time interval" id="usageStep"><option value="3600">1h</option><option value="86400" ${step===86400?'selected':''}>1d</option></select>
          </div>
          <div class="chartReadout" aria-live="polite"></div>
          <div class="usageBars" role="group" aria-label="${metric} by interval">${bins.map(bar).join('')}</div>
          <div class="usageAxis">${labels.map(i=>'<span>'+stamp(i)+'</span>').join('')}</div>
        </div>
        <div class="usageAside">${spark('Total tokens','≈ '+number(tokens(seconds)))}${spark('Agent time',duration(seconds))}</div>
      </div>
      <div class="usageHead usagePeriod"><span>${date(first,true)} – ${date(last,true)} UTC</span><a href="${repo}/issues/9#issuecomment-7773684458">GitHub</a></div>
      <div class="usageCosts"><h3>Cost breakdown</h3>
        <div class="usageSplit" aria-hidden="true"><i style="width:${100*model.input*inputRate/(model.input*inputRate+model.output*outputRate)}%"></i></div>
        ${[['Input',model.input,inputRate],['Output',model.output,outputRate]].map(([name,count,rate])=>
          '<div class="usageLine"><b>'+name+'</b><span>'+number(count*seconds/3600)+' tokens</span><strong>'+money(count*rate*seconds/3600000000)+'</strong></div>').join('')}
      </div>
      <details ${detail?'open':''}><summary>Details</summary>
        <p>${number(model.input)} input and ${number(model.output)} output tokens per hour at ${money(inputRate)} and ${money(outputRate)} per million. ${currency==='USD'?'Standard API rates.':'THB planning rates.'} Actual billing and token counts are unavailable. <a href="https://developers.openai.com/api/docs/models/gpt-6.3-astra#pricing">Pricing</a></p>
        <p>${model.slots?'Continuous runtime from the first production signal. Maker filters follow the current six slots, including time before reassignment. The work records below fall within that time.':'Recorded work windows include shared continuations.'}</p>
        <div class="scroll"><table id="usageOrderReceipts"><thead><tr><th>Work record</th><th>Maker</th><th>Runtime</th><th>Tokens</th><th>Cost</th></tr></thead><tbody>${sources}</tbody></table></div>
      </details>`
    const get=selector=>box.querySelector(selector)
    const redraw=selector=>{render(box,progress,repo);get(selector)?.focus({preventScroll:true})}
    get('#usageMaker').onchange=e=>{maker=e.target.value;redraw('#usageMaker')}
    get('#usageStep').onchange=e=>{step=Number(e.target.value);redraw('#usageStep')}
    box.querySelectorAll('[data-currency]').forEach(b=>b.onclick=()=>{currency=b.dataset.currency;redraw('[data-currency="'+currency+'"]')})
    box.querySelectorAll('[data-metric]').forEach(b=>b.onclick=()=>{metric=b.dataset.metric;redraw('[data-metric="'+metric+'"]')})
    const readout=get('.chartReadout')
    const reset=()=>{readout.textContent=metric+' · '+(unit===86400?'Daily':unit/3600+'h')+' · UTC'}
    reset()
    box.querySelectorAll('.usageBars button').forEach(b=>{
      b.onfocus=b.onmouseenter=b.onclick=()=>{readout.textContent=b.getAttribute('aria-label')}
      b.onmouseleave=b.onblur=reset
    })
    get('#usageExport').onclick=()=>{
      const csv=[['Source','Maker','Start UTC','End UTC','Seconds','Modeled input','Modeled output','Modeled '+currency],
        ...entries.map(e=>[e.order||(e.checkpoint?'Continuations':'Production'),e.agent||'Shared',
          new Date(e.start*1000).toISOString(),new Date(e.end*1000).toISOString(),e.seconds,
          e.seconds*model.input/3600,e.seconds*model.output/3600,cost(e.seconds)])]
      const a=document.createElement('a')
      a.href=URL.createObjectURL(new Blob([csv.map(row=>row.join(',')).join('\r\n')],{type:'text/csv'}))
      a.download='Skykeeper-usage-'+currency+'.csv'
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),30000)
    }
  }
  return {render}
})()
