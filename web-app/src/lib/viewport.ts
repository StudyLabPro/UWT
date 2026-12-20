import { count, type createMatter } from './matter'

type Sample = ReturnType<typeof createMatter>
type Point = {x:number,y:number,z:number,r:number,atom:number}

// Perspective projection and depth-sorted analytic spheres. The same
// projected centres serve as targets for local impulses on the 3D lattice.
export function projectMatter(canvas:HTMLCanvasElement, model:Sample, yaw:number, pitch:number, selected:number) {
  const ctx=canvas.getContext('2d')
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!ctx||!w||!h)return []
  const dpr=Math.min(devicePixelRatio,1.7)
  if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){
    canvas.width=Math.round(w*dpr)
    canvas.height=Math.round(h*dpr)
  }
  ctx.setTransform(dpr,0,0,dpr,0,0)
  ctx.clearRect(0,0,w,h)
  const sx=Math.sin(pitch),cx=Math.cos(pitch),sy=Math.sin(yaw),cy=Math.cos(yaw)
  const scale=Math.min(h*.313,w*.332)/model.wall
  function point(x:number,y:number,z:number,atom=-1):Point {
    const xf=x*cy-z*sy, zf=x*sy+z*cy
    const depth=y*sx+zf*cx
    const s=scale*6.5/(6.5-depth/model.wall)
    return {x:w*.5+xf*s,y:h*.48+(y*cx-zf*sx)*s,z:depth,r:s*.213,atom}
  }
  const points=Array.from({length:count},(_,i)=>point(model.p[i*3],model.p[i*3+1],model.p[i*3+2],i))
  function segment(a:Point,b:Point){
    ctx.moveTo(a.x,a.y)
    ctx.lineTo(b.x,b.y)
  }
  // Orientation grid lies on the lower wall of the experiment.
  ctx.strokeStyle='#6be5ff20'
  ctx.lineWidth=.8
  ctx.beginPath()
  const wall=model.wall
  for(let i=-6;i<=6;i++){
    const d=wall*i/6
    segment(point(-wall,wall,d),point(wall,wall,d))
    segment(point(d,wall,-wall),point(d,wall,wall))
  }
  ctx.stroke()
  for(let i=0;i<model.contacts.length;i+=2){
    const a=points[model.contacts[i]],b=points[model.contacts[i+1]]
    const active=a.atom===selected||b.atom===selected
    ctx.strokeStyle=active?'#ffbf76e0':'#6be5ff66'
    ctx.lineWidth=active?1.8:1
    ctx.beginPath()
    segment(a,b)
    ctx.stroke()
  }
  points.sort((a,b)=>a.z-b.z)
  for(const {x,y,z,r,atom} of points){
    const v=model.v, speed=Math.hypot(v[atom*3],v[atom*3+1],v[atom*3+2])
    const hot=atom===selected||speed>1.3
    const color=hot?'#ff8b36':'#56daff'
    ctx.globalAlpha=.75+.25*z/(1.55*wall)
    const glow=ctx.createRadialGradient(x,y,r*.3,x,y,r*3.4)
    glow.addColorStop(0,color+'b5')
    glow.addColorStop(.38,color+'30')
    glow.addColorStop(1,color+'00')
    ctx.fillStyle=glow
    ctx.fillRect(x-r*3.4,y-r*3.4,r*6.8,r*6.8)
    const light=ctx.createRadialGradient(x-r*.34,y-r*.44,r*.01,x,y,r)
    light.addColorStop(0,'#ffffff')
    light.addColorStop(.16,hot?'#ffe6cb':'#cefbff')
    light.addColorStop(.38,color)
    light.addColorStop(.83,hot?'#491405':'#042138')
    light.addColorStop(1,hot?'#ffbc65':'#9ce6ff')
    ctx.fillStyle=light
    ctx.beginPath()
    ctx.arc(x,y,r,0,Math.PI*2)
    ctx.fill()
    if(atom===selected){
      ctx.strokeStyle=color
      ctx.lineWidth=1.4
      ctx.beginPath()
      ctx.arc(x,y,r+5,0,Math.PI*2)
      ctx.stroke()
    }
  }
  ctx.globalAlpha=1
  return points
}
