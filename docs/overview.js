;(() => {
  window.inventoryStage = item => item.built ? 0 : item.state === 'Building' ? 1 : item.state === 'In review' ? 2 : 3
  const byId = id => document.getElementById(id)
  const hero = document.querySelector('.panorama')
  const original = hero.querySelector('.scene')
  const scene = original.querySelector('img')
  const link = hero.querySelector('.scene-title a')
  // Match the atlas camera plates, including the rim view of the Fracture.
  const destinations = [
    ['Skykeeper', '#atlas', 'Arrival', scene.alt],
    ['Lantern Isle', '#district-L', '01-Lantern-Isle-Overview'],
    ['Bellwake Haven', '#district-B', '02-Bellwake-Haven-Overview'],
    ['Cloudwood', '#district-C', '03-Cloudwood-Overview'],
    ['Sunspire', '#district-S', '04-Sunspire-Overview'],
    ['Moonreach', '#district-M', '05-Moonreach-Overview'],
    ['The Crown', '#district-K', '06-The-Crown-Overview'],
    ['The Fracture', '#district-R', 'Descent']
  ]
  let index = 0
  hero.querySelectorAll('button').forEach((button, i) => {
    button.onclick = () => {
      index = (index + (i ? 1 : -1) + destinations.length) % destinations.length
      const [title, url, art, alt] = destinations[index]
      const file = 'art/' + art + '.png'
      const preview = 'preview/' + art + '.png.jpg'
      original.href = file
      original.setAttribute('aria-label', 'Open original artwork · ' + title)
      scene.alt = alt || title + ' concept art'
      scene.srcset = preview + ' 960w, ' + file + ' 1672w'
      scene.src = preview
      hero.querySelector('h1').textContent = title
      link.textContent = index ? 'Explore region' : 'World atlas'
      link.href = url
    }
  })

  const icons = [
    '<path d="M12 2 22 7v10l-10 5-10-5V7zM2 7l10 5 10-5M12 12v10M7 4.5l10 5"/>',
    '<path d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
    '<circle cx="12" cy="12" r="10"/><path d="m16 8-2 6-6 2 2-6z"/>'
  ]
  const date = ms => new Date(ms).toLocaleString([], {month:'short', day:'numeric', hour:'numeric', minute:'2-digit'})
  function timestamp(ms) {
    const minutes = Math.floor((Date.now() - ms) / 60000)
    if (minutes < 0 || minutes >= 1440) return new Date(ms).toLocaleDateString([], {month:'short',day:'numeric'})
    if (minutes < 1) return 'Just now'
    return minutes < 60 ? minutes + ' min ago' : Math.floor(minutes / 60) + ' hr ago'
  }
  function activityRow(record, i) {
    const {title, key, state, agent, time, link} = record
    const row = document.createElement('a')
    row.href = link
    row.className = 'event'
    row.innerHTML = '<span><svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">' +
      icons[i % icons.length] + '</svg></span><div><b></b><div></div></div><time></time>'
    row.querySelector('b').textContent = title
    row.querySelector('div div').textContent = [agent, key, state].filter(Boolean).join(' · ')
    const clock = row.querySelector('time')
    clock.dateTime = new Date(time).toISOString()
    clock.title = date(time)
    clock.textContent = timestamp(time)
    return row
  }

  let feed = []
  const query = byId('filterActivity')
  function filter() {
    if (byId('activity').hidden) return
    const q = query.value.trim().toLowerCase()
    const rows = feed.filter(r => [r.title,r.agent,r.state,r.key].join(' ').toLowerCase().includes(q))
    byId('timeline').replaceChildren(...(rows.length ? rows.map(activityRow) : ['No matching updates']))
  }
  query.oninput = filter
  window.addEventListener('hashchange', filter)

  function update(progress) {
    const counts = [0,0,0,0]
    for (const item of progress.items) {
      const stage = window.inventoryStage(item)
      counts[stage]++
    }
    const total = progress.items.length
    const labels = ['Built', 'In progress', 'In review', 'Remaining']
    byId('totals').innerHTML = '<div class="percentage"><strong>' + (total ? Math.round(100*counts[0]/total)+'%' : '—') +
      '</strong> of ' + total + ' items built</div><div class="track" aria-hidden="true">' +
      counts.map(n => '<i style="flex:'+n+'"></i>').join('') + '</div><div class="legend">' +
      labels.map((name,i) => '<a href="#inventory" data-stage="'+i+'"><span>'+name+'</span><b>'+counts[i]+'</b></a>').join('') + '</div>'
    const sheets = progress.studio?.register?.orders || []
    feed = sheets.map(x => {
      const r = progress.studio.orders[x.key]
      return {key:x.key, title:x.title, agent:r?.owner, state:r?.state, time:Date.parse(r?.updated), link:'?sheet='+x.key+'#alise-next'}
    }).concat(progress.orders.map(o => ({
      key:o.key, title:'Batch '+o.batch+' · '+o.checks+' of '+o.tasks+' tasks', agent:o.agent,
      state:o.state, time:o.updated*1000, link:'#thread-'+o.issue
    }))).filter(r => r.time).sort((a,b) => b.time-a.time)
    byId('recent').replaceChildren(...feed.slice(0,3).map(activityRow))
    byId('snapshot').textContent = (progress.held || progress.studio?.held ? 'Production on hold · ' : '') +
      (progress.previewSnapshot?'Preview snapshot ':'Snapshot ') + date(progress.asOf*1000) + ' · ' + progress.items.filter(x=>x.approved).length + ' approved in Unity'
    filter()
  }
  window.addEventListener('skykeeper-progress', e => update(e.detail))
  window.addEventListener('skykeeper-offline', () => {
    if (!feed.length) {
      byId('totals').textContent = 'Progress unavailable'
      byId('recent').innerHTML = '<a href="https://github.com/DPINE8302/Skykeeper/issues/10">Open GitHub tracker ↗</a>'
    }
    byId('snapshot').innerHTML = 'Refresh failed · <button>Retry</button>'
    byId('snapshot').querySelector('button').onclick = () => byId('syncTeam').click()
  })
})()
