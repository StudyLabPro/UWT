import { useMemo, useState } from 'react'
import { magicBrainDemos, magicBrainModules, magicBrainRoadmap, type MagicBrainDemoId } from '../data/magicbrainDemos'
import { useLang } from '../i18n/language'
import { BrowserPythonRunner } from './BrowserPythonRunner'
import { MagicBrainSimulation } from './MagicBrainSimulation'

export function MagicBrainPage() {
  const { t, lang } = useLang()
  const [activeDemo, setActiveDemo] = useState<MagicBrainDemoId>('textbrain')
  const demo = useMemo(() => magicBrainDemos.find((item) => item.id === activeDemo) || magicBrainDemos[0], [activeDemo])

  return (
    <section className="page magicBrainPage">
      <div className="magicHero glass">
        <div>
          <p className="kicker">MagicBrain Platform</p>
          <h1>Machine Artificial General Intelligence Core Neurointerface</h1>
          <p>{lang==='ru'?'Нейронный интерфейс ядра искусственного общего интеллекта. В проекте MagicBrain мы исследуем, как сети импульсных нейронов могут сохранять информацию. Меняй активность нейронов и наблюдай за связями в модели.':'MagicBrain explores how networks of spiking neurons might retain information. Change the neural activity and follow the connections in the model.'}</p>
        </div>
        <div className="magicStack">
          {magicBrainRoadmap.map((item, index) => <span key={item} style={{ '--i': index } as React.CSSProperties}>{item}</span>)}
        </div>
      </div>

      <div className="magicModuleGrid">
        {magicBrainModules.map(([title, text]) => <article key={title} className="magicModuleCard glass"><h3>{title}</h3><p>{t(text)}</p></article>)}
      </div>

      <MagicBrainSimulation runner={BrowserPythonRunner} />

      <section className="magicDemoLab glass">
        <div className="sectionHeader compact">
          <p className="kicker">{lang==='ru'?'Примеры на Python':'Python examples'}</p>
          <h2>{lang==='ru'?'Как работает MagicBrain':'How MagicBrain works'}</h2>
          <p>{lang==='ru'?'Примеры выполняются в браузере. Для некоторых модулей нужны пакеты, которые могут быть недоступны в браузере.':'The examples run in your browser. Some modules require packages that may be unavailable here.'}</p>
        </div>

        <div className="taskTabs magicDemoTabs">
          {magicBrainDemos.map((item) => <button key={item.id} className={activeDemo === item.id ? 'taskTab active' : 'taskTab'} onClick={() => setActiveDemo(item.id)}>{item.title}</button>)}
        </div>

        <article className="taskWorkspace">
          <div className="taskBrief">
            <h3>{demo.title}</h3>
            <p>{t(demo.caption)}</p>
          </div>
          <pre className="codeBlock"><code>{demo.code}</code></pre>
          <BrowserPythonRunner code={demo.code} needsMagicBrain={demo.needsMagicBrain} needsBalansis={demo.needsBalansis} />
        </article>
      </section>
    </section>
  )
}
