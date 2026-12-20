import { useState } from 'react'
import { practicalTasks } from '../data/tasks'
import { useLang } from '../i18n/language'
import { ExamplesLab } from './ExamplesLab'
import { BrowserPythonRunner } from './BrowserPythonRunner'

export function FullLab(){
  const {t}=useLang()
  const [activeTask, setActiveTask] = useState(0)
  const [activeCode, setActiveCode] = useState<'python' | 'act'>('python')
  const task = practicalTasks[activeTask]
  const executableCode = activeCode === 'python' ? task.pythonSolution : task.actSolution
  return <ExamplesLab runner={BrowserPythonRunner}>
    <section className="taskTabsPanel glass">
        <div className="sectionHeader compact">
          <p className="kicker">Исполнимые примеры</p>
          <h2>Задачи UWT как код</h2>
          <p>Выберите задачу: внутри есть описание, решение на чистом Python и исполнимый вариант на библиотеке Balansis для конкретной UWT-задачи.</p>
        </div>

        <div className="taskTabs">
          {practicalTasks.map((item, index) => (
            <button key={item.title.ru} className={activeTask === index ? 'taskTab active' : 'taskTab'} onClick={() => setActiveTask(index)}>{t(item.title)}</button>
          ))}
        </div>

        <article className="taskWorkspace">
          <div className="taskBrief">
            <h3>{t(task.title)}</h3>
            <p><b>Задача:</b> {t(task.problem)}</p>
            <p><b>Решение UWT:</b> {t(task.uwtSolution)}</p>
          </div>

          <div className="codeModeTabs">
            <button className={activeCode === 'python' ? 'active' : ''} onClick={() => setActiveCode('python')}>Чистый Python</button>
            <button className={activeCode === 'act' ? 'active' : ''} onClick={() => setActiveCode('act')}>Balansis UWT</button>
          </div>

          <pre className="codeBlock"><code>{executableCode}</code></pre>
          <BrowserPythonRunner code={executableCode} needsBalansis={activeCode === 'act'} />
        </article>
      </section>
  </ExamplesLab>
}
