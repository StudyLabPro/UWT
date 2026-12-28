import { useState } from 'react'
import { practicalTasks } from '../data/tasks'
import { useLang } from '../i18n/language'
import { ExamplesLab } from './ExamplesLab'
import { BrowserPythonRunner } from './BrowserPythonRunner'

export function FullLab(){
  const {t,lang}=useLang()
  const [activeTask, setActiveTask] = useState(0)
  const [activeCode, setActiveCode] = useState<'python' | 'act'>('python')
  const task = practicalTasks[activeTask]
  const executableCode = activeCode === 'python' ? task.pythonSolution : task.actSolution
  return <ExamplesLab runner={BrowserPythonRunner}>
    <section className="taskTabsPanel glass">
        <div className="sectionHeader compact">
          <p className="kicker">{lang==='ru'?'Примеры на Python':'Python examples'}</p>
          <h2>{lang==='ru'?'Расчёты UWT':'UWT calculations'}</h2>
          <p>{lang==='ru'?'Выбери задачу и сравни два решения. Одно использует только Python, второе — библиотеку Balansis.':'Choose a problem. Compare a solution in plain Python with one that uses Balansis.'}</p>
        </div>

        <div className="taskTabs">
          {practicalTasks.map((item, index) => (
            <button key={item.title.ru} className={activeTask === index ? 'taskTab active' : 'taskTab'} onClick={() => setActiveTask(index)}>{t(item.title)}</button>
          ))}
        </div>

        <article className="taskWorkspace">
          <div className="taskBrief">
            <h3>{t(task.title)}</h3>
            <p><b>{lang==='ru'?'Задача':'Problem'}</b> {t(task.problem)}</p>
            <p><b>{lang==='ru'?'Решение UWT':'UWT approach'}</b> {t(task.uwtSolution)}</p>
          </div>

          <div className="codeModeTabs">
            <button className={activeCode === 'python' ? 'active' : ''} onClick={() => setActiveCode('python')}>{lang==='ru'?'Чистый Python':'Plain Python'}</button>
            <button className={activeCode === 'act' ? 'active' : ''} onClick={() => setActiveCode('act')}>Balansis UWT</button>
          </div>

          <pre className="codeBlock"><code>{executableCode}</code></pre>
          <BrowserPythonRunner code={executableCode} needsBalansis={activeCode === 'act'} />
        </article>
      </section>
  </ExamplesLab>
}
