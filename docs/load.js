const terrain = {}
async function request(path) {
  const response = await fetch(path)
  if (!response.ok) throw new Error(path + ' returned ' + response.status)
  return response
}
async function getBinary(path) {
  return new Uint8Array(await (await request(path)).arrayBuffer())
}
async function start() {
  const status = document.getElementById('loading')
  try {
    const data = request('data/blueprint.json').then(r => r.json())
    const artwork = request('data/site-art.json').then(r => r.json()).catch(error => {
      console.warn('Site artwork index unavailable', error)
      return {}
    })
    const grids = ['Relief.raw', 'Land.u8', 'Water.raw'].map(async key => {
      terrain[key] = await getBinary('data/' + key)
    })
    ;[window.master, window.siteArtwork] = await Promise.all([data, artwork, ...grids])
    const script = document.createElement('script')
    script.src = 'app.js'
    await new Promise((resolve, reject) => {
      script.onload = resolve
      script.onerror = reject
      document.body.append(script)
    })
    status.remove()
    showWorldPlan(window.master)
    document.getElementById(location.hash.slice(1))?.scrollIntoView()
  } catch (error) {
    console.error(error)
    status.innerHTML = 'Could not load the atlas. <a href="">Try again</a>'
  }
}
start()
