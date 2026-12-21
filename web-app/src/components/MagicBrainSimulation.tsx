import { useLang } from '../i18n/language'
import { PhaseSweep } from './PhaseSweep'
import { useMemo, useState } from 'react'
import type { ComponentType } from 'react'
import { RangeControl } from './RangeControl'

const defaultGenome = '30121033102301230112332100123'

function genomeValue(genome: string, index: number) {
  const digit = Number(genome[index % genome.length] || 0)
  return Number.isFinite(digit) ? digit : 0
}

function buildMagicBrainCode(genome: string, vocabSize: number, steps: number) {
  return `from magicbrain import TextBrain

try:
    from magicbrain.tasks.text_task import train_loop
except Exception:
    train_loop = None

try:
    from magicbrain.sampling import sample_text
except Exception:
    sample_text = None

genome = "${genome}"
text = "uwt memory uwt memory uwt stable memory "
chars = sorted(set(text + "uwt"))
stoi = {char: index for index, char in enumerate(chars)}
vocab_size = max(${vocabSize}, len(chars))
brain = TextBrain(genome, vocab_size=vocab_size)

if train_loop is not None:
    try:
        train_loop(brain, text=text, stoi=stoi, steps=${steps})
    except TypeError:
        train_loop(brain, text, stoi, ${steps})

print("MagicBrain TextBrain ready")
print("genome:", genome)
print("vocab_size:", vocab_size)
print("class:", type(brain).__name__)

if sample_text is not None:
    try:
        print("sample:", sample_text(brain, seed="UWT", n_tokens=24, temperature=0.8))
    except Exception as error:
        print("sample unavailable:", error)
`
}

export type Runner = ComponentType<{code:string;needsMagicBrain?:boolean;needsBalansis?:boolean}>
export function MagicBrainSimulation({ embedded = false, runner: Run }: { embedded?: boolean; runner?:Runner }) {
  const ru=useLang().lang==='ru'
  const [genome, setGenome] = useState(defaultGenome)
  const [neurons, setNeurons] = useState(72)
  const [activity, setActivity] = useState(42)
  const [plasticity, setPlasticity] = useState(58)
  const [viewCenter, setViewCenter] = useState(0)
  const [steps, setSteps] = useState(200)
  const safeGenome = genome.replace(/[^0-3]/g, '').slice(0, 96) || defaultGenome
  const activeCenter = Math.min(viewCenter, neurons - 1)

  const graph = useMemo(() => {
    const nodes = Array.from({ length: neurons }).map((_, i) => {
      const g = genomeValue(safeGenome, i)
      const ring = 11 + ((i * 17 + g * 13) % 35)
      const angle = i * 2.399 + g * 0.38 + activity * 0.01
      const layer = genomeValue(safeGenome, i + 5)
      const x = 50 + Math.cos(angle) * ring * (0.65 + layer * 0.08)
      const y = 50 + Math.sin(angle * 1.07) * ring * (0.62 + g * 0.06)
      const charge = (Math.sin(i * 1.31 + activity * 0.06 + g) + 1) / 2
      return { id: i, x, y, charge, active: charge * 100 > 100 - activity, module: (g + layer) % 6 }
    })

    const links: { a: number; b: number; stable: boolean; active: boolean; weight: number }[] = []
    for (let i = 0; i < nodes.length; i += 1) {
      for (let j = i + 1; j < nodes.length; j += 1) {
        const a = nodes[i]
        const b = nodes[j]
        const d = Math.hypot(a.x - b.x, a.y - b.y)
        const sameModule = a.module === b.module
        const centered = i === activeCenter || j === activeCenter
        const geneAffinity = genomeValue(safeGenome, i + j) / 3
        if (d < 16 + plasticity * 0.08 || sameModule || centered) {
          const weight = Math.max(0.05, Math.min(1, (sameModule ? 0.5 : 0.2) + geneAffinity * 0.28 + plasticity / 220 - d / 120))
          links.push({ a: i, b: j, weight, stable: weight > 0.55 && sameModule, active: (a.active || b.active) && weight > 0.32 })
        }
      }
    }
    return { nodes, links }
  }, [safeGenome, neurons, activity, plasticity, activeCenter])

  const stableLinks = graph.links.filter((link) => link.stable).length
  const activeLinks = graph.links.filter((link) => link.active).length
  const activeNeurons = graph.nodes.filter((node) => node.active).length
  const relationEnergy = graph.links.reduce((sum, link) => sum + link.weight, 0)
  const memoryStability = Math.round((stableLinks / Math.max(1, graph.links.length)) * 100)
  const sparsity = Math.round((activeNeurons / Math.max(1, neurons)) * 100)
  const code = buildMagicBrainCode(safeGenome, Math.max(8, Math.min(128, neurons)), steps)

  return (
    <section className={embedded ? 'magicBrainLab embeddedVisualizer visualizerShell' : 'magicBrainLab visualizerShell'}>
      <div className="sectionHeader compact visualizerHeader">
        <p className="kicker">MagicBrain · MetaBrain</p>
        <h2>{ru?'Память MagicBrain':'MagicBrain memory'}</h2>
        <p>{ru?'Выбери узел и нажми «Пуск». Меняй пластичность и сравнивай число активных и устойчивых связей.':'Select a node, press Play and compare active and stable links as plasticity changes.'}</p>
      </div>

      <div className="visualizerGrid magicBrainGrid">
        <div className="magicBrainControls glass visualizerControls">
          <label>{ru?'Код сети':'Genome'} <span>{ru?'Последовательность цифр от 0 до 3 задаёт структуру сети.':'A sequence of digits from 0 to 3 sets the network structure.'}</span><input value={genome} onChange={(e) => setGenome(e.target.value)} /></label>
          <label>{ru?'Нейроны':'Neurons'} <strong>{neurons}</strong><span>{ru?'Число нейронов в импульсной сети.':'Size of the spiking network.'}</span><RangeControl min={16} max={128} value={neurons} onChange={setNeurons} /></label>
          <label>{ru?'Активность':'Activity'} <strong>{activity}%</strong><span>{ru?'Уровень возбуждения нейронов.':'Excitation in the spiking network.'}</span><RangeControl min={0} max={100} value={activity} onChange={setActivity} /></label>
          <label>{ru?'Пластичность':'Plasticity'} <strong>{plasticity}%</strong><span>{ru?'Меняет силу связей.':'Changes link strength.'}</span><RangeControl min={0} max={100} value={plasticity} onChange={setPlasticity} /></label>
          <label>{ru?'Центр':'Centre'} <strong>N{activeCenter + 1}</strong><span>{ru?'Выбери нейрон, чтобы изучить его связи.':'Select a neuron to inspect its connections.'}</span><RangeControl min={0} max={Math.max(0, neurons - 1)} value={activeCenter} onChange={setViewCenter} /></label>
          <label>{ru?'Шаги обучения':'Training steps'} <strong>{steps}</strong><span>{ru?'Меняет число шагов в примере кода Python.':'Sets the number of steps in the Python example.'}</span><RangeControl min={10} max={1000} value={steps} onChange={setSteps} /></label>
          <div className="formulaBox">{ru?'Код сети → нейроны → устойчивые связи':'Network code → neurons → stable links'}</div>
        </div>

        <div className="magicBrainStage visualizerStage">
          <PhaseSweep labels={['Активность', 'Activity']} value={activity} change={setActivity} />
          <svg viewBox="0 0 100 100" className="magicBrainSvg" role="img" aria-label={ru?'Импульсная сеть MagicBrain':'MagicBrain spiking network'}>
            <defs>
              <radialGradient id="magicNeuronGlow"><stop offset="0" stopColor="#f4f1e8" /><stop offset="0.48" stopColor="#7ee0b8" /><stop offset="1" stopColor="#2f80ed" /></radialGradient>
            </defs>
            <circle cx="50" cy="50" r="42" className="magicBrainShell" />
            {graph.links.map((link, index) => {
              const a = graph.nodes[link.a]
              const b = graph.nodes[link.b]
              return <line key={index} x1={a.x} y1={a.y} x2={b.x} y2={b.y} data-center={a.id===activeCenter||b.id===activeCenter} className={link.active ? 'magicSynapse active' : link.stable ? 'magicSynapse stable' : 'magicSynapse'} opacity={link.active ? 0.9 : link.stable ? 0.62 : Math.max(0.08, link.weight * 0.28)} />
            })}
            {graph.nodes.map((node) => <g key={node.id} onClick={() => setViewCenter(node.id)} className="magicNeuronGroup"><circle cx={node.x} cy={node.y} r={node.id === activeCenter ? 3.9 : node.active ? 2.7 : 1.75} className={node.id === activeCenter ? 'magicNeuron center' : node.active ? 'magicNeuron active' : 'magicNeuron'} /><text x={node.x + 2.1} y={node.y - 1.4} className="magicNeuronLabel">{node.id + 1}</text></g>)}
          </svg>

          <div className="metricsGrid matterMetrics">
            <div><small>{ru?'Код сети':'Genome'}</small><strong>{safeGenome.length}</strong><span>{ru?'цифры от 0 до 3':'Base-4 digits'}</span></div>
            <div><small>{ru?'Нейроны':'Neurons'}</small><strong>{neurons}</strong><span>{ru?'части Aᵢ':'Parts Aᵢ'}</span></div>
            <div><small>{ru?'Синапсы':'Synapses'}</small><strong>{graph.links.length}</strong><span>{ru?'отношения R':'Relations R'}</span></div>
            <div><small>{ru?'Активные':'Active'}</small><strong>{activeLinks}</strong><span>{ru?'спайковые связи':'Active links'}</span></div>
            <div><small>{ru?'Память':'Memory'}</small><strong>{stableLinks}</strong><span>{ru?'устойчивые связи':'Stable links'}</span></div>
            <div><small>{ru?'Доля устойчивых связей':'Stable links (%)'}</small><strong>{memoryStability}%</strong><span>{ru?'устойчивость':'Stability'}</span></div>
            <div><small>{ru?'Активные нейроны':'Active neurons'}</small><strong>{sparsity}%</strong><span>{ru?'активация':'Activation'}</span></div>
            <div><small>{ru?'Сумма весов':'Weight sum'}</small><strong>{relationEnergy.toFixed(1)}</strong><span>{ru?'всех связей':'All links'}</span></div>
          </div>
        </div>
      </div>

      <details className="magicBrainCode glass"><summary>MagicBrain · Python</summary>
        <pre className="codeBlock"><code>{code}</code></pre>
        {Run&&<Run code={code} needsMagicBrain />}
      </details>
    </section>
  )
}
