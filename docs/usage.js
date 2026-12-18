// Both the Pages export and the loopback hub supply the same cumulative ledger.
const usageView = (() => {
  const params = new URLSearchParams(location.search)
  let view = ({'six-day':'Six-day estimate',continuous:'6-agent projection',studio:'Studio sheets'})[params.get('scope')] || 'Combined'
  let currency = params.get('currency') === 'USD' ? 'USD' : 'THB', step = 3600, maker = ''
  const number = n => Math.round(n).toLocaleString('en-US')
  const duration = s => {
    const minutes = Math.round(s/60)
    return Math.floor(minutes/60)+'h '+minutes%60+'m'
  }
  const date = (s, time=false) => new Date(s*1000).toLocaleString('en-US',{
    timeZone:'Asia/Bangkok',month:'short',day:'numeric',...(time?{hour:'2-digit',minute:'2-digit',hourCycle:'h23'}:{})
  })
  const escape = value => String(value).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')

  // Count real timestamps only. A signed sheet records a start and
  // checkpoint. The cumulative continuation has only one publication time.
  function activity(entries,progress,step,first,last) {
    const lanes=[...progress.lanes,...(progress.retired||[])]
    const points=entries.flatMap(e=>{
      const times=e.checkpoint?[e.end]:e.order?[e.start,e.end]:
        lanes.find(l=>l.agent===e.agent)?.signals.filter(t=>e.start<=t&&t<=e.end)||[]
      return times.map(time=>({time,agent:e.agent||'Shared',type:e.checkpoint?'Checkpoint':e.revision?'Revision':e.order?'Sheet':'Report'}))
    })
    const unit=Math.max(step,Math.ceil((last-first)/3600/180)*3600)
    const offset=7*3600
    const start=Math.floor((first+offset)/unit)*unit-offset
    const bins=Array.from({length:1+Math.floor((last-start)/unit)},()=>[])
    for(const point of points)bins[Math.floor((point.time-start)/unit)].push(point)
    return {unit,start,bins,points}
  }

  // Allocate display rounding to the largest fractional remainders so the
  // visible maker rows add up. The export retains the underlying seconds.
  function reconcile(values){
    const rounded=values.map(Math.floor)
    const target=Math.round(values.reduce((sum,x)=>sum+x,0))
    const extra=target-rounded.reduce((sum,x)=>sum+x,0)
    values.map((x,i)=>({i,fraction:x-rounded[i]}))
      .sort((a,b)=>b.fraction-a.fraction).slice(0,extra)
      .forEach(({i})=>rounded[i]++)
    return rounded
  }


  const scenarioScope = 'Six-day estimate'
  const hash = { 'Six-day estimate':'six-day', '6-agent projection':'continuous', 'Studio sheets':'studio' }
  const select = (modes,view) => '<select id="usageScope" aria-label="Usage scope">'+
    modes.map(name=>'<option '+(name===view?'selected':'')+'>'+name+'</option>').join('')+'</select>'
  const moneyEstimate = (amount,unit) => amount.toLocaleString('en-US',{
    style:'currency',currency:unit,currencyDisplay:'narrowSymbol',maximumFractionDigits:0
  })
  function setUsageFilter(key,value) {
    const url = new URL(location.href)
    if(value) url.searchParams.set(key,value)
    else url.searchParams.delete(key)
    history.replaceState(history.state,'',url)
  }
  function scopes(model) {
    const all=model?.receipts||model?.entries||[]
    return ['Combined',
      ...(all.some(e=>e.order||e.checkpoint)?['Studio sheets']:[]),
      ...((model?.projection?.entries||(model?.slots?model.entries:null))?.length?['6-agent projection']:[]),
      ...(model?.sixDayScenario?[scenarioScope]:[])]
  }
  function wireScope(box,progress,repo) {
    box.querySelector('#usageScope').onchange=e=>{
      view=e.target.value
      maker=''
      setUsageFilter('scope',hash[view]||'')
      render(box,progress,repo)
      box.querySelector('#usageScope')?.focus({preventScroll:true})
    }
  }
  function renderScenario(box,progress,repo,model,modes) {
    const s=model.sixDayScenario, unit=currency.toLowerCase()
    const {agents,days,hoursPerDay,activeAgentHours,maxAgentHours,tokens,thbPerUsd}=s
    const uptime=Math.round(s.uptime*100)+'%'
    const specs=[[s.model,s.effort+' · '+s.speed],
      [agents+' concurrent agents',days+' days · '+hoursPerDay+'/7 schedule'],
      [uptime+' assumed uptime',maxAgentHours.toLocaleString('en-US')+' maximum agent-hours']]
    const stats=(label,value,note)=>'<div><span>'+label+'</span><b>'+value+'</b><span>'+note+'</span></div>'
    const money=n=>moneyEstimate(n,currency)
    box.innerHTML=`
      <div class="usageHead"><h2>Usage</h2>${select(modes,view)}<button id="usageExport">Export CSV</button></div>
      <div class="usageHead usagePeriod"><span>Six-day planning scenario · separate from recorded activity</span></div>
      <div class="usageSummary">
        <div class="usageMain">
          <div class="usageHead"><span>Estimated cost</span><div class="usageOptions">${['THB','USD'].map(c=>'<button type="button" data-currency="'+c+'" aria-pressed="'+(c===currency)+'">'+c+'</button>').join('')}</div></div>
          <div class="usageAmount"><span>≈</span> ${money(s[unit])}</div>
          <div class="usageFormula">${specs.map(([a,b])=>escape(a)+': '+escape(b)).join('<br>')}</div>
          <div class="usageFormula">Not a bill or provider-metered usage</div>
        </div>
        <div class="usageAside">
          ${stats('Modeled total tokens','≈ '+(tokens/1e9).toFixed(3)+'B',number(tokens)+' tokens before display rounding')}
          ${stats('Modeled active runtime',activeAgentHours.toLocaleString('en-US')+'h',maxAgentHours.toLocaleString('en-US')+'h maximum combined runtime')}
        </div>
      </div>
      <div class="usageCosts"><h3>Modeled token and cost breakdown</h3>
        ${s.breakdown.map(row=>'<div class="usageLine"><b>'+escape(row.label)+'</b><span>'+number(row.tokens)+' tokens</span><strong>'+money(row[unit])+'</strong></div>').join('')}
      </div>
      <details><summary>How the estimate is calculated</summary>
        <p>Active agent-hours = agents × days × scheduled hours per day × uptime. Each token category uses its own assumed throughput and planning price. THB uses a planning exchange rate of ฿${thbPerUsd} per US dollar, not a live FX quote.</p>
        <div class="scroll"><table><thead><tr><th>Category</th><th>Tokens per active hour</th><th>Planning USD per million tokens</th></tr></thead><tbody>
        ${s.breakdown.map(row=>'<tr><td>'+escape(row.label)+'</td><td>'+number(row.tokensPerActiveHour)+'</td><td>$'+row.usdPerMillion.toFixed(2)+'</td></tr>').join('')}</tbody></table></div>
        <p>This scenario does not modify or add to the historical ledger. Provider billing and actual token consumption are unavailable.</p>
      </details>`
    wireScope(box,progress,repo)
    box.querySelectorAll('[data-currency]').forEach(b=>b.onclick=()=>{
      currency=b.dataset.currency
      setUsageFilter('currency',currency)
      render(box,progress,repo)
      box.querySelector('[data-currency="'+currency+'"]')?.focus({preventScroll:true})
    })
    box.querySelector('#usageExport').onclick=()=>{
      const rows=[['Scope','Category','Tokens','USD','THB','Agents','Days','Uptime','Active agent-hours','Max agent-hours'],
        ...s.breakdown.map(r=>['Scenario',r.label,r.tokens,r.usd,r.thb,agents,days,s.uptime,activeAgentHours,maxAgentHours]),
        ['Scenario','Total',tokens,s.usd,s.thb,agents,days,s.uptime,activeAgentHours,maxAgentHours]]
      const a=document.createElement('a')
      a.href=URL.createObjectURL(new Blob([rows.map(r=>r.join(',')).join('\r\n')],{type:'text/csv'}))
      a.download='Skykeeper-six-day-estimate.csv'
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),30000)
    }
  }

  function render(box,progress,repo){
    const model=progress?.simulation
    const modes=scopes(model)
    if(view===scenarioScope&&model?.sixDayScenario)return renderScenario(box,progress,repo,model,modes)
    if(!model?.entries?.length){
      box.textContent=progress?'No recorded usage':'Loading usage…'
      return
    }
    // Older cached snapshots used entries for a projection and receipts for
    // the underlying records. Both versions share the same window schema.
    const all=model.receipts||model.entries
    const sheets=all.filter(e=>e.order||e.checkpoint)
    const forecast=model.projection?.entries||(model.slots?model.entries:null)
    if(!modes.includes(view))view='Combined'
    const projected=view==='6-agent projection'
    const selected=projected?forecast:view==='Studio sheets'?sheets:all
    const owner=e=>e.agent||'Shared'
    const agents=[...new Set(selected.map(owner))].sort()
    if(!agents.includes(maker))maker=''
    const entries=selected.filter(e=>!maker||owner(e)===maker)
    const first=Math.min(...entries.map(e=>e.start)),last=Math.max(...entries.map(e=>e.end))
    const {unit,start,bins,points}=activity(projected?[]:entries,progress,step,first,last)
    const seconds=entries.reduce((sum,e)=>sum+e.seconds,0)
    const inputRate=currency==='USD'?model.inputUSD:model.read
    const outputRate=currency==='USD'?model.outputUSD:model.write
    const money=n=>n.toLocaleString('en-US',{style:'currency',currency,currencyDisplay:'narrowSymbol'})
    const tokens=s=>s*(model.input+model.output)/3600
    const cost=s=>s*(model.input*inputRate+model.output*outputRate)/3600000000
    // A span's endpoints describe calendar coverage. Only its seconds enter the model.
    const span=(a,b)=>date(a,true)+' – '+date(b,true)+' ICT'
    const rate=money(cost(3600))+'/h'
    const basis=currency==='THB'?'THB planning':'USD Standard'
    const headline=view==='Combined'&&!maker?model.sixDayScenario:null
    const phases=projected?[]:[
      ['GitHub spans',entries.filter(e=>!e.order&&!e.checkpoint)],
      ['Studio sheets',entries.filter(e=>e.order&&!e.revision)],
      ['Continuations',entries.filter(e=>e.revision||e.checkpoint)]
    ].filter(([,rows])=>rows.length)
    const phaseTotals=phases.map(([,rows])=>rows.reduce((total,e)=>total+e.seconds,0))
    const phaseMinutes=reconcile(phaseTotals.map(t=>t/60))
    const phaseCosts=reconcile(phaseTotals.map(t=>cost(t)*100))
    const coverage=phases.map(([name,rows],i)=>{
      const from=Math.min(...rows.map(e=>e.start)),to=Math.max(...rows.map(e=>e.end))
      return `<div class="usagePhase"><div><b>${name}</b><small>${span(from,to)}</small></div>
        <span>${duration(phaseMinutes[i]*60)}</span><strong>${money(phaseCosts[i]/100)}</strong></div>`
    }).join('')
    const peak=Math.max(...bins.map(bin=>bin.length),1)
    const increment=peak>50?10:peak>10?5:1
    const max=Math.ceil(peak/increment)*increment
    const stamp=i=>date(start+i*unit,unit<86400)
    const bar=(bin,i)=>{
      const text=stamp(i)+' ICT · '+number(bin.length)+(bin.length===1?' event':' events')
      return '<button type="button" aria-label="'+text+'" style="--bar:'+100*bin.length/max+'%"><i></i></button>'
    }
    const stat=(title,value,sub)=>'<div><span>'+title+'</span><b>'+value+'</b><span>'+sub+'</span></div>'
    const toggle=(name,options,current)=>'<div class="usageOptions">'+options.map(o=>
      '<button type="button" data-'+name+'="'+o+'" aria-pressed="'+(current===o)+'">'+o+'</button>').join('')+'</div>'
    const labels=Array.from(new Set([0,Math.floor(bins.length/2),bins.length-1]))
    const detail=box.querySelector('details')?.open
    const sources=entries.map(e=>{
      const link=e.revision?repo+'/issues/9#issuecomment-7773684458':e.order?repo+'/issues/'+e.issue:e.checkpoint?repo+'/issues/9#issuecomment-'+e.checkpoint:repo+'/issues/10'
      const name=projected?'Projection':e.revision?e.order+' · '+date(e.start,true):e.order|| (e.checkpoint?'Continuations':'Production')
      return '<tr><td><a href="'+link+'">'+escape(name)+'</a></td><td>'+escape(e.agent||'Shared')+'</td><td>'+duration(e.seconds)+'</td><td>'+number(tokens(e.seconds))+'</td><td>'+money(cost(e.seconds))+'</td></tr>'
    }).join('')
    const names=[...new Set(entries.map(owner))]
    const groups=names.map(agent=>entries.filter(e=>owner(e)===agent))
    const totals=groups.map(list=>list.reduce((v,e)=>v+e.seconds,0))
    const minutes=reconcile(totals.map(s=>s/60))
    const counts=reconcile(totals.map(tokens))
    const cents=reconcile(totals.map(s=>cost(s)*100))
    const timeline=names.map((agent,index)=>{
      const list=groups[index]
      const pos=t=>100*(t-first)/Math.max(last-first,1)
      const windows=points.filter(p=>p.agent===agent).map(p=>
        '<i title="'+p.type+' · '+date(p.time,true)+' ICT" style="left:'+pos(p.time)+'%"></i>').join('')
      return `<button class="agentUsage" data-agent="${escape(agent)}"><b>${escape(agent)}</b><span class="agentTrack" ${projected?'style="visibility:hidden"':''}>${windows}</span><span>${duration(minutes[index]*60)}</span><span>${number(counts[index])}</span><strong>${money(cents[index]/100)}</strong></button>`
    }).join('')
    const splitCosts=reconcile([model.input*inputRate,model.output*outputRate].map(rate=>rate*seconds/36000000))
    const splitTokens=reconcile([model.input,model.output].map(count=>count*seconds/3600))
    box.innerHTML=`
      <div class="usageHead"><h2>Usage</h2>
        ${select(modes,view)}
        <select aria-label="Filter by maker" id="usageMaker"><option value="">All makers</option>${agents.map(a=>'<option '+(maker===a?'selected':'')+'>'+escape(a)+'</option>').join('')}</select>
        <button id="usageExport">Export <svg aria-hidden="true" height="15" width="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 1v9m-4-4 4 4 4-4M2 10v4h12v-4"/></svg></button>
      </div>
      <div class="usageHead usagePeriod"><span>${span(first,last)}</span><a href="${repo}/issues/9#issuecomment-7773684458">GitHub</a></div>

      <div class="usageSummary">
        <div class="usageMain">
          <div class="usageHead"><span>${headline?'Modeled cost · six-day estimate':projected?'Continuous projection':'Modeled cost'}</span>${toggle('currency',['THB','USD'],currency)}</div>
          <div class="usageAmount"><span>≈</span> ${headline?moneyEstimate(headline[currency.toLowerCase()],currency):money(cost(seconds))}</div>
          ${headline?`<div class="usageFormula">${headline.agents} agents · ${headline.days} days · ${Math.round(headline.uptime*100)}% uptime · ${headline.activeAgentHours.toLocaleString('en-US')} active agent-hours</div>
          <div class="usageFormula">${escape(headline.model)} · ${escape(headline.effort)} / ${escape(headline.speed)} · <a href="?scope=six-day&amp;currency=${currency}#usage" id="openSixDay">See estimate breakdown</a></div>
          <div class="usageFormula">Historical modeled cost: ${money(cost(seconds))} · ${duration(seconds)} combined. The chart and records below are historical.</div>`:
          `<div class="usageFormula">${projected?entries.length+' × '+duration(last-first)+' nonstop':duration(seconds)+' combined'} × ${rate}</div>
          <div class="usageFormula">Astra 6.3 Ultra · ${basis} rates</div>`}
          ${projected?'':`<div class="usageHead usageControls"><h3>Activity</h3>
            <select aria-label="Time interval" id="usageStep"><option value="3600">1h</option><option value="86400" ${step===86400?'selected':''}>1d</option></select>
          </div>
          <div class="chartReadout" aria-live="polite"></div>
          <div class="eventPlot">
            <div class="eventScale"><span>${max}</span><span>0</span></div>
            <div class="usageBars" role="group" aria-label="Recorded events by interval">${bins.map(bar).join('')}</div>
          </div>
          <div class="usageAxis">${labels.map(i=>'<span>'+stamp(i)+'</span>').join('')}</div>`}
        </div>
        <div class="usageAside">
          ${stat(headline?'Historical tokens':'Total tokens','≈ '+number(tokens(seconds)),number(splitTokens[0])+' in · '+number(splitTokens[1])+' out')}
          ${stat(projected?'Agent time':'Elapsed',duration(projected?seconds:last-first),projected?'Assumes no pauses':duration(seconds)+' agent time')}
        </div>
      </div>
      ${coverage?`<div class="usageCosts"><h3>Time included</h3>${coverage}</div>`:''}
      <div class="usageCosts"><h3>${headline?'Historical cost breakdown':'Cost breakdown'}</h3>
        <div class="usageSplit" aria-hidden="true"><i style="width:${100*model.input*inputRate/(model.input*inputRate+model.output*outputRate)}%"></i></div>
        ${['Input','Output'].map((name,i)=>
          '<div class="usageLine"><b>'+name+'</b><span>'+number(splitTokens[i])+' tokens</span><strong>'+money(splitCosts[i]/100)+'</strong></div>').join('')}
      </div>
      <div class="usagePeople"><div class="usageHead"><h3>${projected?'Projected usage':'Parallel activity'}</h3><span>${projected?'':number(points.length)+' events'}</span></div>
        <div class="agentUsage usageLabels"><span>Maker</span><span>${projected?'':'Bangkok'}</span><span>Time</span><span>Tokens</span><span>Cost</span></div>
        ${timeline}
      </div>
      <details ${detail?'open':''}><summary>Details</summary>
        <p>${number(model.input)} input and ${number(model.output)} output tokens per hour at ${money(inputRate)} and ${money(outputRate)} per million. ${currency==='USD'?'Standard API rates.':'THB planning rates.'} These models use separate rates. The currency switch does not convert at an exchange rate. Actual billing and token counts are unavailable. <a href="https://developers.openai.com/api/docs/models/gpt-6.3-astra#pricing">Pricing</a></p>
        <p>${projected?'Assumes uninterrupted use from the first signal through the snapshot, including all reporting gaps. Names identify current slots. This scenario is separate from the combined records.':(view==='Combined'?'Early GitHub spans include gaps. ':'')+'Signed sheet windows exclude reported pauses. Shared time is the unallocated balance of #9. Activity counts GitHub reports, sheet and revision starts and endpoints, and the latest continuation checkpoint. Empty bars mean no recorded events. These counts do not measure utilization. Totals use unrounded seconds.'}</p>
        <div class="scroll"><table id="usageOrderReceipts"><thead><tr><th>Work record</th><th>Maker</th><th>Runtime</th><th>Tokens</th><th>Cost</th></tr></thead><tbody>${sources}</tbody></table></div>
      </details>`
    const get=selector=>box.querySelector(selector)
    const redraw=selector=>{render(box,progress,repo);get(selector)?.focus({preventScroll:true})}
    const setFilter=(key,value)=>{
      const url=new URL(location.href)
      if(value)url.searchParams.set(key,value)
      else url.searchParams.delete(key)
      history.replaceState(history.state,'',url)
    }
    wireScope(box,progress,repo)
    const openSixDay=get('#openSixDay')
    if(openSixDay)openSixDay.onclick=e=>{
      if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return
      e.preventDefault()
      view=scenarioScope
      maker=''
      setUsageFilter('scope','six-day')
      redraw('#usageScope')
    }
    box.querySelectorAll('[data-agent]').forEach(b=>b.onclick=()=>{maker=maker?'':b.dataset.agent;redraw('#usageMaker')})
    get('#usageMaker').onchange=e=>{maker=e.target.value;redraw('#usageMaker')}
    if(!projected)get('#usageStep').onchange=e=>{step=Number(e.target.value);redraw('#usageStep')}
    box.querySelectorAll('[data-currency]').forEach(b=>b.onclick=()=>{currency=b.dataset.currency;setFilter('currency',currency);redraw('[data-currency="'+currency+'"]')})
    const readout=get('.chartReadout')
    const types=['Report','Sheet','Revision','Checkpoint'].map(type=>[type,points.filter(p=>p.type===type).length])
    const reset=()=>{if(readout)readout.textContent=types.filter(([,count])=>count).map(([type,count])=>
      number(count)+' '+(type==='Sheet'?'sheet events':type==='Revision'?'revision events':type==='Report'?'reports':'checkpoint')).join(' · ')||'No events'}
    reset()
    box.querySelectorAll('.usageBars button').forEach(b=>{
      b.onfocus=b.onmouseenter=b.onclick=()=>{readout.textContent=b.getAttribute('aria-label')}
      b.onmouseleave=b.onblur=reset
    })
    get('#usageExport').onclick=()=>{
      const csv=[['Source','Maker','Start UTC','End UTC','Seconds','Modeled input','Modeled output','Modeled '+currency],
        ...entries.map(e=>[projected?'Projection':e.revision?e.order+' revision':e.order||(e.checkpoint?'Continuations':'Production'),e.agent||'Shared',
          new Date(e.start*1000).toISOString(),new Date(e.end*1000).toISOString(),e.seconds,
          e.seconds*model.input/3600,e.seconds*model.output/3600,cost(e.seconds)])]
      const a=document.createElement('a')
      a.href=URL.createObjectURL(new Blob([csv.map(row=>row.join(',')).join('\r\n')],{type:'text/csv'}))
      a.download='Skykeeper-'+view+'-'+currency+'.csv'
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),30000)
    }
  }
  return {render}
})()
