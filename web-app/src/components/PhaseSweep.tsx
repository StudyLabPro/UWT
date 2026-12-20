import { useEffect, useRef, useState } from 'react'
import { Pause, Play } from 'lucide-react'
import { useLang } from '../i18n/language'

type SweepProps = {
  labels:[string,string]
  value:number
  change:(next:number)=>void
  min?:number
  max?:number
  step?:number
}

// Advance the very same parameter as the manual control. There is no
// simulated playback clock separate from the state shown in the model.
export function PhaseSweep({labels,value,change,min=0,max=100,step=1}:SweepProps){
  const ru=useLang().lang==='ru'
  const [running,run]=useState(false)
  const direction=useRef(1)
  const root=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    if(!running)return
    const grid=root.current.closest('.visualizerGrid')
    function stop(){run(false)}
    grid.addEventListener('input',stop)
    const observer=new IntersectionObserver(([entry])=>{if(!entry.isIntersecting)stop()})
    observer.observe(grid)
    return ()=>{grid.removeEventListener('input',stop);observer.disconnect()}
  },[running])
  useEffect(()=>{
    if(!running)return
    let frame=0
    const start=performance.now()
    function advance(now:number){
      if(now-start<70){frame=requestAnimationFrame(advance);return}
      if(value>=max)direction.current=-1
      if(value<=min)direction.current=1
      change(Math.min(max,Math.max(min,value+direction.current*step)))
    }
    frame=requestAnimationFrame(advance)
    return ()=>cancelAnimationFrame(frame)
  },[running,value,min,max,step,change])
  return <div className="sweep" ref={root}>
    <button type="button" aria-pressed={running} onClick={()=>run(v=>!v)}>
      {running?<Pause/>:<Play/>}{running?(ru?'Пауза':'Pause'):(ru?'Пуск':'Play')}
    </button>
    <label>{labels[ru?0:1]} <output>{value}</output>
      <input type="range" min={min} max={max} value={value} onChange={e=>change(e.target.valueAsNumber)}/>
    </label>
  </div>
}
