import { useEffect, useRef, useState } from 'react'
import { Pause, Play, RotateCcw, Zap, StepForward } from 'lucide-react'
import { count, createMatter, phases, presets, step, type Phase } from '../lib/matter'
import { projectMatter } from '../lib/viewport'
import { useLang } from '../i18n/language'
import { RangeControl } from './RangeControl'

type Matter = ReturnType<typeof createMatter>
function measure(m:Matter) {
  return {
    contacts:m.contacts.length/2,
    energy:m.energy.toFixed(3),
    average:m.averageContacts.toFixed(2),
    time:m.time.toFixed(2),
    series:m.history.map((n,i)=>[i*3.1,68-Math.min(65,n*.116)].join(',')).join(' '),
  }
}

export function MatterAtomsSimulation() {
  const ru=useLang().lang==='ru'
  const [phase,setPhase]=useState<Phase>('solid')
  const [running,run]=useState(()=>!matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [temperature,heat]=useState(presets.solid.temperature)
  const [initial]=useState(()=>createMatter('solid'))
  const [metrics,read]=useState(()=>measure(initial))
  const [selected,select]=useState(112)
  const model=useRef(initial)
  const angle=useRef({x:-.53,y:.36})
  const start=useRef<{x:number;y:number;dx:number;dy:number}|null>(null)
  const canvas=useRef<HTMLCanvasElement>(null)
  const points=useRef<ReturnType<typeof projectMatter>>([])
  const draw=useRef<()=>void>(()=>{})
  const labels=ru?['Кристалл','Жидкость','Газ']:['Crystal','Liquid','Gas']
  const excite=(atom:number)=>{
    select(atom)
    model.current.excite(atom)
    // Even in a paused experiment show the first response to the pulse.
    for(let i=0;i<11;i++)model.current.tick(temperature)
    draw.current()
  }
  const reset=(type:Phase)=>{
    setPhase(type)
    select(112)
    heat(presets[type].temperature)
    model.current=createMatter(type)
    angle.current={x:-.53,y:.36}
    draw.current()
  }
  useEffect(()=>{
    const target=canvas.current
    let id=0,last=0,lag=0,lastRead=0,visible=false
    const paint=()=>{
      points.current=projectMatter(target,model.current,angle.current.x,angle.current.y,selected)
    }
    draw.current=()=>{paint();read(measure(model.current))}
    function frame(now:number){
      const dt=last?Math.min(.06,(now-last)/1000):0
      last=now
      lag+=dt
      while(lag>=step){model.current.tick(temperature);lag-=step}
      if(!start.current)angle.current.x+=.065*dt
      paint()
      if(now-lastRead>108){read(measure(model.current));lastRead=now}
      id=requestAnimationFrame(frame)
    }
    const view=new IntersectionObserver(([entry])=>{
      visible=entry.isIntersecting
      if(visible&&running){last=0;id=requestAnimationFrame(frame)}
      else cancelAnimationFrame(id)
    })
    const resize=new ResizeObserver(draw.current)
    resize.observe(target)
    view.observe(target)
    draw.current()
    return ()=>{resize.disconnect();view.disconnect();cancelAnimationFrame(id)}
  },[running,selected,temperature])
  return <section className="atomLab" aria-label={ru?'Симуляция вещества':'Matter simulation'}>
    <div className="chamber">
      <canvas ref={canvas} className="matterView" tabIndex={0}
        aria-label={ru?'Поверни образец стрелками. Нажми пробел, чтобы дать частице импульс.':'Rotate the sample with the arrow keys. Press Space to give a particle a pulse.'}
        onPointerDown={e=>{
          start.current={x:e.clientX,y:e.clientY,dx:angle.current.x,dy:angle.current.y}
          e.currentTarget.setPointerCapture(e.pointerId)
        }}
        onPointerMove={e=>{
          const a=start.current
          if(!a)return
          angle.current={x:a.dx+(e.clientX-a.x)*.009,y:a.dy+(e.clientY-a.y)*.009}
          draw.current()
        }}
        onPointerCancel={()=>{start.current=null}}
        onPointerUp={e=>{
          const a=start.current
          start.current=null
          if(!a||Math.hypot(a.x-e.clientX,a.y-e.clientY)>5)return
          const rect=e.currentTarget.getBoundingClientRect()
          const particle=[...points.current].reverse().find(p=>Math.hypot(p.x+rect.left-e.clientX,p.y+rect.top-e.clientY)<Math.max(11,p.r+5))
          if(particle)excite(particle.atom)
        }}
        onKeyDown={e=>{
          if(e.key===' ')excite(selected)
          else if(e.key==='ArrowLeft'||e.key==='ArrowRight')angle.current.x+=e.key==='ArrowLeft'?-.2:.2
          else if(e.key==='ArrowUp'||e.key==='ArrowDown')angle.current.y+=e.key==='ArrowUp'?-.2:.2
          else return
          e.preventDefault()
          draw.current()
        }}/>
      <span className="telemetry">{count} {ru?'частиц':'particles'} · t = {metrics.time}</span>
      <span className="viewportHelp">{ru?'Потяни, чтобы повернуть · Нажми на частицу для импульса':'Drag to orbit · Tap a particle to pulse'}</span>
    </div>
    <aside className="materialPanel">
      <h2>{ru?'Вещество':'Matter'}</h2>
      <p>{ru?'Нагрей образец. Как изменится среднее число соседей у каждой частицы?':'Heat the sample. How does the average number of neighbours per particle change?'}</p>
      <div className="phaseSwitch">
        {phases.map((item,i)=><button key={item} aria-pressed={phase===item} onClick={()=>reset(item)}>{labels[i]}</button>)}
      </div>
      <label className="thermal">{ru?'Нагрев':'Heat'} <output>{temperature} / 100</output>
        <RangeControl min={0} max={100} value={temperature} onChange={heat}/>
      </label>
      <div className="operator">
        <button onClick={()=>run(v=>!v)}>{running?<Pause/>:<Play/>}{running?(ru?'Пауза':'Pause'):(ru?'Пуск':'Play')}</button>
        <button onClick={()=>excite(selected)}><Zap/>{ru?'Импульс':'Pulse'}</button>
        <button aria-label={ru?'Один шаг':'One step'} onClick={()=>{run(false);model.current.tick(temperature);draw.current()}}><StepForward/></button>
        <button aria-label={ru?'Сбросить образец':'Reset sample'} onClick={()=>reset(phase)}><RotateCcw/></button>
      </div>
      <div className="contactHeading">{ru?'Контакты':'Contacts'} <strong>{metrics.contacts}</strong></div>
      <svg className="contactTrace" role="img" aria-label={ru?'Число пар с расстоянием меньше 1,32':'Pairs closer than 1.32'} viewBox="0 0 300 72" preserveAspectRatio="none">
        <path d="M0 6H300 M0 36H300 M0 66H300" stroke="#6be5ff36" fill="none"/>
        <polyline points={metrics.series} fill="none" stroke="currentColor" strokeWidth="2"/>
      </svg>
      <dl className="gauges">
        <div><dt>{ru?'Соседей в среднем':'Mean neighbours'}</dt><dd>{metrics.average}</dd></div>
        <div><dt>{ru?'Кинетическая энергия на частицу':'Kinetic energy per particle'}</dt><dd>{metrics.energy}</dd></div>
      </dl>
      <details><summary>{ru?'Как устроена модель':'About this model'}</summary>
        <p>{ru?'В каждом режиме свои начальная плотность и нагрев. Нагрев задаёт скорость, к которой стремятся частицы. Расстояние r измеряется в условных единицах. При r < 1 частицы отталкиваются, от 1 до 1,5 притягиваются. Модель считает пару контактом при r < 1,32. Этот учебный опыт не доказывает гипотезу UWT.':'Each mode sets an initial density and heat level. Heat sets a target speed. Distances use model units. Particles repel at r < 1 and attract between 1 and 1.5. A pair counts as a contact when r < 1.32. This teaching model cannot verify the UWT hypothesis.'}</p>
      </details>
    </aside>
  </section>
}
