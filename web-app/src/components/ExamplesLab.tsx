import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { useLang } from '../i18n/language'
import { MiniUniverseCanvas } from './MiniUniverseCanvas'
import { MatterAtomsSimulation } from './MatterAtomsSimulation'
import { NeuromorphicBrainSimulation } from './NeuromorphicBrainSimulation'
import { ElectronInteractionSimulation } from './ElectronInteractionSimulation'
import { DnaModelSimulation } from './DnaModelSimulation'
import { MagicBrainSimulation } from './MagicBrainSimulation'
import { WaveFunctionSimulation } from './WaveFunctionSimulation'
import type { Runner } from './MagicBrainSimulation'
import { RangeControl } from './RangeControl'

type Visualizer = 'uwt' | 'wave' | 'matter' | 'brain' | 'electrons' | 'dna' | 'magicbrain'

const visualizers: {id:Visualizer; label:string; en:string; short:string}[] = [
  {id:'matter',label:'Вещество', en:'Matter', short:'MAT'},
  {id:'uwt',label:'Отношения', en:'Relations', short:'REL'},
  {id:'wave',label:'Волны', en:'Waves', short:'PSI'},
  {id:'electrons',label:'Электроны', en:'Electrons', short:'ELC'},
  {id:'dna',label:'ДНК', en:'DNA', short:'DNA'},
  {id:'brain',label:'Нейроны', en:'Neurons', short:'SNN'},
  {id:'magicbrain',label:'MagicBrain', en:'MagicBrain', short:'MBR'},
]

function routeMode(){
  const id=new URLSearchParams(location.search).get('model')
  return visualizers.find(v=>v.id===id)?.id ?? 'matter'
}

export function ExamplesLab({children,runner}:{children?:ReactNode;runner?:Runner}) {
  const ru=useLang().lang==='ru'
  const [activeVisualizer, setActiveVisualizer] = useState<Visualizer>(routeMode)
  useEffect(()=>{
    const follow=()=>setActiveVisualizer(routeMode())
    window.addEventListener('popstate',follow)
    return ()=>window.removeEventListener('popstate',follow)
  },[])
  function choose(id:Visualizer){
    if(id===activeVisualizer)return
    const url=new URL(location.href)
    url.searchParams.set('model',id)
    history.pushState({},'',url)
    setActiveVisualizer(id)
  }
  const [parts, setParts] = useState(64)
  const [motion, setMotion] = useState(250)
  const [center, setCenter] = useState(0)
  const [randomizer, setRandomizer] = useState(0)
  const [rotation, setRotation] = useState({ x: 24, y: -34, z: 18 })
  const [centerOffset, setCenterOffset] = useState({ x: 0, y: 0, z: 0 })

  useEffect(() => {
    if (parts === 0) {
      setCenter(0)
    } else if (center >= parts) {
      setCenter(parts - 1)
    }
  }, [center, parts])

  function randomizeAll(value: number) {
    setRandomizer(value)
    const seed = Math.sin(value * 999.91) * 10000
    const nextParts = Math.max(0, Math.min(128, Math.floor(Math.abs(seed % 129))))
    const nextMotion = Math.max(0, Math.min(1000, Math.floor(Math.abs(Math.sin(seed) * 1000))))
    const nextCenter = nextParts > 0 ? Math.floor(Math.abs(Math.cos(seed * 0.73) * nextParts)) : 0
    setParts(nextParts)
    setMotion(nextMotion)
    setCenter(nextCenter)
    setRotation({
      x: Math.round(Math.sin(seed) * 180),
      y: Math.round(Math.cos(seed * 0.7) * 180),
      z: Math.round(Math.sin(seed * 0.37) * 180),
    })
    setCenterOffset({
      x: Math.round(Math.sin(seed * 0.21) * 5),
      y: Math.round(Math.cos(seed * 0.33) * 5),
      z: Math.round(Math.sin(seed * 0.49) * 5),
    })
  }

  return (
    <section className="page labPage">
      <div className="visualizerDeck">
        <h1>{ru?'Симуляции':'Simulations'}</h1>
        <div className="visualizerTabs" role="group" aria-label={ru?'Тип визуализации':'Simulation type'}>
          {visualizers.map((item, index) => (
            <button
              key={item.id}
              type="button"
              className={activeVisualizer === item.id ? 'visualizerTab active' : 'visualizerTab'}
              aria-pressed={activeVisualizer === item.id}
              onClick={() => choose(item.id)} data-model={item.id}
            >
              <span>{String(index + 1).padStart(2, '0')}</span>
              <b>{item.short}</b>
              <small>{ru?item.label:item.en}</small>
            </button>
          ))}
        </div>
      </div>
      <div className="visualizerPanelMount">
        {activeVisualizer === 'uwt' && (
          <div className="visualizerGrid labGrid unifiedVisualizer">
            <div className="controlPanel glass visualizerControls">
            <label>{ru?'Количество частей':'Parts'} <strong>{parts}</strong><span>{ru?'Сколько элементов существует в модели; при 0–1 части нет отношений, пространства, времени и скорости.':'Single particles have no pairwise relations.'}</span><RangeControl min={0} max={128} value={parts} onChange={setParts} /></label>
            <label>{ru?'Изменение отношений':'Relation state'} <strong>{motion}</strong><span>{ru?'Параметр состояния S: меняет конфигурацию отношений и порождает реляционное время ΔS.':'State S changes separations and relational time ΔS.'}</span><RangeControl min={0} max={1000} value={motion} onChange={setMotion} /></label>
            <label>{ru?'Центр описания':'Reference part'} <strong>{parts > 0 ? `A${center + 1}` : (ru?'нет частей':'no parts')}</strong><span>{ru?'Выбранная часть становится локальным началом координат (0,0,0); все величины считаются относительно неё.':'All coordinates refer to this particle.'}</span><RangeControl min={0} max={Math.max(0, parts - 1)} value={parts > 0 ? center : 0} onChange={setCenter} /></label>
            <label>{ru?'Сдвиг X':'Offset X'} <strong>{centerOffset.x}</strong><span>{ru?'Двигает выбранную часть по оси X относительно остальных.':'Move the reference particle along X.'}</span><RangeControl min={-10} max={10} value={centerOffset.x} onChange={(x) => setCenterOffset((o) => ({ ...o, x }))} /></label>
            <label>{ru?'Сдвиг Y':'Offset Y'} <strong>{centerOffset.y}</strong><span>{ru?'Двигает центр по оси Y; отношения и энергия пересчитываются.':'Change distances along Y.'}</span><RangeControl min={-10} max={10} value={centerOffset.y} onChange={(y) => setCenterOffset((o) => ({ ...o, y }))} /></label>
            <label>{ru?'Сдвиг Z':'Offset Z'} <strong>{centerOffset.z}</strong><span>{ru?'Двигает центр по глубине Z и меняет 3D-расстояния.':'Move the selected particle in depth.'}</span><RangeControl min={-10} max={10} value={centerOffset.z} onChange={(z) => setCenterOffset((o) => ({ ...o, z }))} /></label>
            <label>{ru?'Вращение X':'Rotate X'} <strong>{rotation.x}°</strong><span>{ru?'Меняет только вид вокруг оси X.':'Rotate the view around X.'}</span><RangeControl min={-180} max={180} value={rotation.x} onChange={(x) => setRotation((r) => ({ ...r, x }))} /></label>
            <label>{ru?'Вращение Y':'Rotate Y'} <strong>{rotation.y}°</strong><span>{ru?'Меняет только визуальную проекцию вокруг Y.':'Rotate the view around Y.'}</span><RangeControl min={-180} max={180} value={rotation.y} onChange={(y) => setRotation((r) => ({ ...r, y }))} /></label>
            <label>{ru?'Вращение Z':'Rotate Z'} <strong>{rotation.z}°</strong><span>{ru?'Поворачивает вид вокруг Z без изменения физики.':'Rotate the view around Z.'}</span><RangeControl min={-180} max={180} value={rotation.z} onChange={(z) => setRotation((r) => ({ ...r, z }))} /></label>
            <label>{ru?'Рандом':'Scenario seed'} <strong>{randomizer}</strong><span>{ru?'Создаёт новый сценарий параметров.':'Set a repeatable initial state.'}</span><RangeControl min={0} max={1000} value={randomizer} onChange={randomizeAll} /></label>
            </div>
            <MiniUniverseCanvas parts={parts} motion={motion} onMotionChange={setMotion} center={center} centerOffset={centerOffset} rotation={rotation} onCenterOffsetChange={setCenterOffset} onRotationChange={setRotation} onCenterChange={setCenter} />
          </div>
        )}

        {activeVisualizer === 'wave' && <WaveFunctionSimulation embedded />}
        {activeVisualizer === 'matter' && <MatterAtomsSimulation />}
        {activeVisualizer === 'brain' && <NeuromorphicBrainSimulation embedded />}
        {activeVisualizer === 'electrons' && <ElectronInteractionSimulation embedded />}
        {activeVisualizer === 'dna' && <DnaModelSimulation embedded />}
        {activeVisualizer === 'magicbrain' && <MagicBrainSimulation embedded runner={runner} />}
      </div>

      {children}
    </section>
  )
}
