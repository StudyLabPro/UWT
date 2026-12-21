import { useEffect, useRef, useState } from 'react'
import { ArrowDown, ArrowUpRight, Move, Pause, Play, RotateCcw, Waves } from 'lucide-react'
import { useLang } from '../i18n/language'
import { galaxy } from '../lib/galaxy'

export function Observatory() {
  const ru=useLang().lang==='ru'
  const canvas=useRef<HTMLCanvasElement>(null)
  const [animated,setAnimated]=useState(()=>!matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [zoom,magnify]=useState(100)
  const [count,record]=useState(0)
  const [failed,failure]=useState(false)
  const pose=useRef({x:0,y:.59,t:0,ripple:3})
  const drag=useRef<{x:number;y:number;dx:number;dy:number}|null>(null)
  const update=useRef<()=>void>(()=>{})
  const running=useRef(animated)
  const scale=useRef(zoom)
  useEffect(()=>{
    const target=canvas.current
    let device=galaxy(target)
    if(!device){failure(true);return}
    record(device.count)
    let last=0,frame=0,onScreen=true
    function draw(now:number){
      frame=0
      if(!onScreen||!device)return
      const v=pose.current
      const dt=last?Math.min(.08,(now-last)*.001):0
      last=now
      if(running.current){
        v.t+=dt
        v.ripple+=dt*.66
      }
      device.draw(v.t,v.x,v.y,v.ripple,scale.current/100)
      if(running.current)refresh()
    }
    function refresh(){if(!frame)frame=requestAnimationFrame(draw)}
    update.current=refresh
    const size=new ResizeObserver(refresh)
    const view=new IntersectionObserver(([entry])=>{onScreen=entry.isIntersecting;last=0;refresh()})
    function lost(e:Event){e.preventDefault();cancelAnimationFrame(frame);frame=0;device=null}
    function restored(){device=galaxy(target);refresh()}
    target.addEventListener('webglcontextlost',lost)
    target.addEventListener('webglcontextrestored',restored)
    size.observe(target)
    view.observe(target)
    refresh()
    return ()=>{
      cancelAnimationFrame(frame)
      target.removeEventListener('webglcontextlost',lost)
      target.removeEventListener('webglcontextrestored',restored)
      size.disconnect()
      view.disconnect()
      device?.dispose()
    }
  },[])
  useEffect(()=>{running.current=animated;scale.current=zoom;update.current()},[animated,zoom])
  function pulse(){
    pose.current.ripple=animated?0:.59
    update.current()
  }
  const lab=import.meta.env.BASE_URL+'examples/'
  return <div className="observatory">
    <div className="stellarField">
      <canvas ref={canvas} tabIndex={failed?-1:0} aria-label={ru?'Галактика. Стрелки вращают диск, пробел создаёт волну.':'Galaxy. Arrow keys rotate the disc. Space creates a wave.'}
        onPointerDown={e=>{
          drag.current={x:e.clientX,y:e.clientY,dx:pose.current.x,dy:pose.current.y}
          e.currentTarget.setPointerCapture(e.pointerId)
        }}
        onPointerMove={e=>{
          const d=drag.current
          if(!d)return
          pose.current.x=d.dx+(e.clientX-d.x)*.008
          pose.current.y=d.dy+(e.clientY-d.y)*.007
          update.current()
        }}
        onPointerUp={e=>{
          const d=drag.current
          if(d&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<5)pulse()
          drag.current=null
        }}
        onPointerCancel={()=>{drag.current=null}}
        onKeyDown={e=>{
          if(e.key===' ')pulse()
          else if(e.key==='ArrowUp'||e.key==='ArrowDown')pose.current.y+=e.key==='ArrowUp'?.1:-.1
          else if(e.key==='ArrowRight'||e.key==='ArrowLeft')pose.current.x+=e.key==='ArrowRight'?.12:-.12
          else return
          e.preventDefault()
          update.current()
        }}/>
      {failed?<p>{ru?'Для объёмной галактики нужен WebGL 2. Остальные модели доступны в атласе.':'The galaxy needs WebGL 2. Explore the other models in the atlas.'}</p>:
        <>
          <span className="axisScale"><i/>X₀ ∙ {count.toLocaleString(ru?'ru':'en')} {ru?'точек':'points'}</span>
          <span className="gesture"><Move/>{ru?'Поверни диск':'Drag to orbit'}</span>
        </>}
    </div>
    <div className="manifest">
      <span className="eyeline"><i/> Unified Whole Theory</span>
      <h1>{ru?<>Теория <br/>Единого <br/><em>Целого</em></>:<>Unified <br/>Whole <br/><em>Theory</em></>}</h1>
      <p>{ru?'Что изменится, если сдвинуть одну частицу? Исследуй гипотезу UWT о том, как из отношений между частями целого возникают пространство и время.':'What changes when one particle moves? Explore the UWT hypothesis that space and time arise from relations between parts of a whole.'}</p>
      <div className="entryLinks">
        <a href={lab+'?model=matter'+(ru?'':'&lang=en')}>{ru?'Исследовать вещество':'Explore matter'}<ArrowUpRight/></a>
        <a href="#theory">{ru?'К теории':'The theory'}<ArrowDown/></a>
      </div>
    </div>
    {!failed&&<div className="galaxyControls">
      <button onClick={()=>setAnimated(v=>!v)} aria-label={ru?(animated?'Пауза':'Продолжить'):(animated?'Pause':'Resume')}>{animated?<Pause/>:<Play/>}</button>
      <button onClick={pulse}><Waves/>{ru?'Волна':'Wave'}</button>
      <label>{zoom}%<input aria-label={ru?'Масштаб':'Zoom'} type="range" min="60" max="160" value={zoom} onChange={e=>magnify(e.target.valueAsNumber)}/></label>
      <button aria-label={ru?'Начальный вид':'Reset view'} onClick={()=>{pose.current={x:0,y:.59,t:0,ripple:3};magnify(100);update.current()}}><RotateCcw/></button>
    </div>}
  </div>
}
