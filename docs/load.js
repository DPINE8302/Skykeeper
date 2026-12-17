async function request(path) {
  const response = await fetch(path)
  if (!response.ok) throw new Error(path + ' returned ' + response.status)
  return response
}
async function getBinary(path) {
  return new Uint8Array(await (await request(path)).arrayBuffer())
}
function gridURL(name) {
  return 'data/'+name+'?v='+window.master.world.sha256[name].slice(0,12)
}
async function gridBytes(name) {
  const bytes=await getBinary(gridURL(name))
  if(window.crypto?.subtle){
    const hash=await crypto.subtle.digest('SHA-256',bytes)
    const hex=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('')
    if(hex!==window.master.world.sha256[name])throw Error('Data changed. Reload the atlas for '+name)
  }
  return bytes
}
async function start() {
  const status = document.getElementById('loading')
  try {
    const data = request('data/blueprint.json?v=w9').then(r => r.json())
    const artwork = request('data/site-art.json').then(r => r.json()).catch(error => {
      console.warn('Site artwork index unavailable', error)
      return {}
    })
    ;[window.master, window.siteArtwork] = await Promise.all([data, artwork, Relief.load()])
    if(window.master.world.version!=='Refresh · Watershed 9'||window.master.world.grid.join()!=='2049,2049'){
      throw Error('Mismatched terrain revision')
    }
    const script = document.createElement('script')
    script.src = 'app.js?v=overview'
    await new Promise((resolve, reject) => {
      script.onload = resolve
      script.onerror = reject
      document.body.append(script)
    })
    status.remove()
    if(document.getElementById('findBox').open)document.getElementById('needle').dispatchEvent(new Event('input'))
    showWorldPlan(window.master)
    const target = document.getElementById(location.hash.slice(1))
    if(target && !target.matches('main>section')) target.scrollIntoView()
    if(target?.matches('main>section'))window.scrollTo(0,0)
  } catch (error) {
    console.error(error)
    document.getElementById('tally').textContent='Search unavailable. Reload to retry.'
    status.innerHTML = 'Could not load the atlas. <a href="">Try again</a>'
  }
}

// Keep terrain downloads and canvas work off the dashboard's critical path.
let atlasReady
function loadAtlas() {
  return atlasReady ||= start()
}
function enterAtlas() {
  if (!['', '#overview', '#activity', '#first-light'].includes(location.hash)) loadAtlas()
}
window.addEventListener('hashchange', enterAtlas)
enterAtlas()
const find = document.getElementById('openFind')
find.onclick = () => {
  document.getElementById('findBox').showModal()
  document.getElementById('needle').focus()
  document.getElementById('tally').textContent='Loading search…'
  loadAtlas()
}
document.getElementById('closeFind').onclick = () => document.getElementById('findBox').close()
window.addEventListener('keydown', e => {
  if ((e.ctrlKey||e.metaKey) && e.key.toLowerCase()==='k') {
    e.preventDefault()
    if (!document.getElementById('viewer').open) find.click()
  }
})
