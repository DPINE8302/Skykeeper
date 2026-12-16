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
    ;[window.master, window.siteArtwork] = await Promise.all([data, artwork, Relief.load()])
    const script = document.createElement('script')
    script.src = 'app.js?v=w9'
    await new Promise((resolve, reject) => {
      script.onload = resolve
      script.onerror = reject
      document.body.append(script)
    })
    status.remove()
    showWorldPlan(window.master)
    const target = document.getElementById(location.hash.slice(1))
    if(target && !target.matches('main>section')) target.scrollIntoView()
    if(target?.matches('main>section'))window.scrollTo(0,0)
  } catch (error) {
    console.error(error)
    status.innerHTML = 'Could not load the atlas. <a href="">Try again</a>'
  }
}
start()
