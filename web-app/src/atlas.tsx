import { lazy, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import { LanguageProvider, useLang } from './i18n/language'
import { TopNavigation } from './components/TopNavigation'
import './atlas.css'

const Home=lazy(()=>import('./components/HomeSlides').then(m=>({default:m.HomeSlides})))
const Examples=lazy(()=>import('./components/ExamplesLab').then(m=>({default:m.ExamplesLab})))

export function Atlas(){
  const ru=useLang().lang==='ru'
  const lab=location.pathname.replace(/\/$/,'').endsWith('/examples')
  return <div className="appShell">
    <TopNavigation active={lab?'examples':'home'}/>
    <main><Suspense fallback={<p role="status">{ru?'Загрузка…':'Loading…'}</p>}>{lab?<Examples/>:<Home/>}</Suspense></main>
    <footer className="atlasSource">
      <span>UWT · © 2026 Andrey Tikhonov (XTeam-Pro)</span>
      <a href={import.meta.env.BASE_URL+'uwt-atlas-source.tar.gz'} download>{ru?'Исходный код атласа':'Atlas source'} · AGPL-3.0</a>
    </footer>
  </div>
}

createRoot(document.getElementById('root')).render(<LanguageProvider><Atlas/></LanguageProvider>)
