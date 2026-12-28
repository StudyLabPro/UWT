import { useLang } from '../i18n/language'
import { tabMetadata } from '../data/navigation'

const {title: pageTitle, description: pageDescription} = tabMetadata.graph

export function GraphAtlasPage() {
  const { t } = useLang()

  return (
    <section className="page graphAtlasPage">
      <p className="graphAtlasKicker">{t(pageTitle)}</p>
      <h1 className="graphAtlasTitle">{t(pageTitle)}</h1>
      <p className="graphAtlasLead">{t(pageDescription)}</p>
      <iframe
        className="graphAtlasFrame"
        src="/ecosystem.html"
        title={t(pageTitle)}
        loading="lazy"
      />
    </section>
  )
}
