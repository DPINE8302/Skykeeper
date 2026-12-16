// Coordinates are in Unity metres. The painted plate covers only the northwest
// 8 km of the 8192 m terrain. Only the plate and the town diagrams use its crop.
const Relief = (() => {
  const N=2049, length=N*N, scale=1600/65535
  let ground, water
  const layers = new Map()
  async function unpack(name, count) {
    const response = await request('watershed/'+name+'.bin')
    const stream = response.body.pipeThrough(new DecompressionStream('gzip'))
    const words = new Uint16Array(await new Response(stream).arrayBuffer())
    if (words.length !== count) throw Error('Incomplete '+name+' terrain')
    return words
  }
  async function load() {
    const grids = await unpack('w9', length*2)
    ground = grids.subarray(0,length)
    water = grids.subarray(length)
  }
  async function previous() {
    const delta = await unpack('w8-xor',length)
    for (let k=0;k<length;k++) delta[k] ^= ground[k]
    return delta
  }
  function tile(x,z) {
    return String.fromCharCode(65+Math.min(15, Math.floor((x+4096)/512)))+
      (9-Math.min(8, Math.floor((z+2304)/512)))
  }
  function sample(x,z,stage=false) {
    const t=stage?water:ground, a=x/4+1024, b=z/2.25+1024
    if(a<0||b<0||a>=2048||b>=2048) return 0
    const i=Math.floor(a), j=Math.floor(b), k=j*N+i, u=a-i, v=b-j
    const sw=t[k], se=t[k+1], nw=t[k+N], ne=t[k+N+1]
    if(!sw||!se||!nw||!ne) return 0
    // Same SW–NE diagonal as the collider and the wet mesh.
    return scale*(u>v ? sw+(se-sw)*u+(ne-se)*v : sw+(nw-sw)*v+(ne-nw)*u)
  }
  function slope(h,i,j) {
    const k=j*N+i, a=h[k], b=h[k+N], c=h[k+1], d=h[k+N+1]
    if(!a||!b||!c||!d) return -1
    const se=((c-a)/4)**2+((d-c)/2.25)**2
    const nw=((d-b)/4)**2+((b-a)/2.25)**2
    return Math.atan(Math.sqrt(Math.max(nw,se))*scale)*180/Math.PI
  }
  const colors=[[0,20,67,80],[160,43,106,97],[310,96,145,89],[460,178,174,105],
    [625,192,147,96],[830,147,139,141],[1050,212,229,244],[1260,253,254,255],[1600,255,255,255]]
  function render(mode) {
    if(layers.has(mode)) return layers.get(mode)
    const canvas=document.createElement('canvas')
    canvas.width=canvas.height=2048
    const ctx=canvas.getContext('2d'), im=ctx.createImageData(2048,2048)
    const buf=im.data
    for(let j=0;j<2048;j++)for(let i=0;i<2048;i++) {
      const k=j*N+i, t=((2047-j)*2048+i)*4
      const a=ground[k], b=ground[k+N], c=ground[k+1], d=ground[k+N+1]
      buf[t]=10;buf[t+1]=28;buf[t+2]=41;buf[t+3]=255
      if(!a||!b||!c||!d)continue
      const h=(a+d)*scale/2
      const dx=(c-a+d-b)*scale/8, dz=(b-a+d-c)*scale/4.5
      const light=Math.max(.36,Math.min(1.38,.36+(.66+.58*dx-.48*dz)/Math.sqrt(1+dx*dx+dz*dz)))
      let n=1
      while(colors[n][0]<h)n++
      const low=colors[n-1], high=colors[n], f=(h-low[0])/(high[0]-low[0])
      const step=Math.floor(h/50)
      const contour=mode===2 && Math.floor(Math.min(a,b,c,d)*scale/50)!==Math.floor(Math.max(a,b,c,d)*scale/50)
      const depth=water[k]&&water[k+1]&&water[k+N]&&water[k+N+1] ? (water[k]+water[k+N+1])*scale/2-h : 0
      if(depth>0){
        const deep=Math.min(1,Math.sqrt(depth/30))
        buf[t]=79-60*deep;buf[t+1]=221-118*deep;buf[t+2]=232-65*deep
      }else if(mode===3){
        buf[t]=36*light+h*.04;buf[t+1]=57*light+h*.04;buf[t+2]=65*light+h*.04
      }else if(contour){
        buf[t]=step%4?53:255;buf[t+1]=step%4?55:230;buf[t+2]=step%4?51:178
      }else for(let m=0;m<3;m++)buf[t+m]=light*(low[m+1]+f*(high[m+1]-low[m+1]))
    }
    ctx.putImageData(im,0,0)
    layers.set(mode,canvas)
    return canvas
  }
  function plate(ctx,mode,x,y,w,h) {
    ctx.drawImage(render(mode),0,0,8000/4,8000*941/1672/2.25,x,y,w,h)
  }
  return {load, previous, tile, sample, slope, render, plate, get ground(){return ground}}
})()
