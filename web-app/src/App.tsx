import { lazy, Suspense, useEffect, useState } from 'react'
import { AppFooter } from './components/AppFooter'
import { TopNavigation } from './components/TopNavigation'
import { navigateToTab, tabFromPath, tabMetadata, tabPaths, type Tab } from './data/navigation'
import { useLang } from './i18n/language'
import { siteUrl, ogImage, jsonLd } from './data/seo'
import { ui } from './i18n/strings'
import { reading } from './data/reading'

const HomeSlides = lazy(() => import('./components/HomeSlides').then((module) => ({ default: module.HomeSlides })))
const ExamplesLab = lazy(() => import('./components/FullLab').then((module) => ({ default: module.FullLab })))
const GraphAtlasPage = lazy(() => import('./components/GraphAtlasPage').then((module) => ({ default: module.GraphAtlasPage })))
const ActBalansisPage = lazy(() => import('./components/ActBalansisPage').then((module) => ({ default: module.ActBalansisPage })))
const ActUwtBridgePage = lazy(() => import('./components/ActUwtBridgePage').then((module) => ({ default: module.ActUwtBridgePage })))
const MagicBrainPage = lazy(() => import('./components/MagicBrainPage').then((module) => ({ default: module.MagicBrainPage })))
const DonationPage = lazy(() => import('./components/DonationPage').then((module) => ({ default: module.DonationPage })))
const MonographPage = lazy(() => import('./components/MonographPage').then((module) => ({ default: module.MonographPage })))

function getCurrentTab() {
  return tabFromPath(window.location.pathname)
}

function setMetaName(name: string, content: string) {
  let meta = document.querySelector<HTMLMetaElement>(`meta[name="${name}"]`)
  if (!meta) {
    meta = document.createElement('meta')
    meta.setAttribute('name', name)
    document.head.appendChild(meta)
  }
  meta.setAttribute('content', content)
}

function setMetaProperty(property: string, content: string) {
  let meta = document.querySelector<HTMLMetaElement>(`meta[property="${property}"]`)
  if (!meta) {
    meta = document.createElement('meta')
    meta.setAttribute('property', property)
    document.head.appendChild(meta)
  }
  meta.setAttribute('content', content)
}

function setLinkHref(selector: string, href: string, rel: string, hreflang?: string) {
  let link = document.querySelector<HTMLLinkElement>(selector)
  if (!link) {
    link = document.createElement('link')
    link.setAttribute('rel', rel)
    if (hreflang) {
      link.setAttribute('hreflang', hreflang)
    }
    document.head.appendChild(link)
  }
  link.setAttribute('rel', rel)
  if (hreflang) {
    link.setAttribute('hreflang', hreflang)
  } else {
    link.removeAttribute('hreflang')
  }
  link.setAttribute('href', href)
}

export default function App() {
  const { lang, t } = useLang()
  const [active, setActive] = useState<Tab>(() => getCurrentTab())

  useEffect(() => {
    const applySeo = () => {
      const tab = getCurrentTab()
      setActive(tab)

      const meta = tabMetadata[tab]
      const canonical = `${siteUrl}${tabPaths[tab]}`
      const title = t(meta.title)
      const description = t(meta.description)

      document.title = title
      setMetaName('description', description)
      setMetaName('keywords', t(meta.keywords).join(', '))
      setMetaProperty('og:title', title)
      setMetaProperty('og:description', description)
      setMetaProperty('og:url', canonical)
      setMetaProperty('og:image', ogImage)
      setMetaProperty('og:image:alt', title)
      setMetaProperty('og:locale', lang === 'ru' ? 'ru_RU' : 'en_US')
      setMetaName('twitter:title', title)
      setMetaName('twitter:description', description)
      setMetaName('twitter:image', ogImage)
      setMetaName('twitter:image:alt', title)
      setMetaName('twitter:card', 'summary_large_image')
      setLinkHref('link[rel="canonical"]', canonical, 'canonical')
      setLinkHref('link[rel="alternate"][hreflang="ru"]', canonical, 'alternate', 'ru')
      setLinkHref('link[rel="alternate"][hreflang="x-default"]', canonical, 'alternate', 'x-default')
      const schema = document.getElementById('seo-jsonld')
      if (schema) schema.textContent = jsonLd(tab, lang)
    }

    applySeo()
    window.addEventListener('popstate', applySeo)

    return () => window.removeEventListener('popstate', applySeo)
  }, [lang, t])

  return (
    <div className="appShell">
      <div className="cosmicNoise" />
      <TopNavigation active={active} onChange={navigateToTab} />
      <main>
        <Suspense fallback={<div className="page pageLoader glass">{t(ui.loader)}</div>}>
          {active === 'home' && <HomeSlides />}
          {active === 'examples' && <ExamplesLab />}
          {active === 'act' && <ActBalansisPage />}
          {active === 'bridge' && <ActUwtBridgePage />}
          {active === 'magicbrain' && <MagicBrainPage />}
          {active === 'graph' && <GraphAtlasPage />}
          {active === 'donate' && <DonationPage />}
          {active === 'monograph' && <MonographPage />}
        </Suspense>
        {lang === 'ru' && (
          <details key={active} className="atlasIntro">
            <summary>{reading[active].title}</summary>
            {reading[active].sections.map(({ heading, paragraphs }) => (
              <section key={heading}>
                <h2>{heading}</h2>
                {paragraphs.map(text => <p key={text}>{text}</p>)}
              </section>
            ))}
          </details>
        )}
      </main>
      <AppFooter />
    </div>
  )
}
