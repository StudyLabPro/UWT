import { Observatory } from './Observatory'
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { slides } from '../data/slides'
import { useLang } from '../i18n/language'

const total = slides.length

export function HomeSlides() {
  const { t, lang } = useLang()
  const ru = lang === 'ru'
  const [index, setIndex] = useState(0)
  const [trackHeight, setTrackHeight] = useState<number>()
  const cardRefs = useRef<Array<HTMLElement | null>>([])
  const touchX = useRef<number | null>(null)

  const goTo = (next: number) => setIndex(((next % total) + total) % total)
  const prev = () => goTo(index - 1)
  const next = () => goTo(index + 1)

  useLayoutEffect(() => {
    const node = cardRefs.current[index]
    if (node) setTrackHeight(node.offsetHeight)
  }, [index, lang])

  useEffect(() => {
    const onResize = () => {
      const node = cardRefs.current[index]
      if (node) setTrackHeight(node.offsetHeight)
    }
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [index, lang])

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if(event.defaultPrevented || (event.target as HTMLElement)?.closest('button, input, canvas, a'))return
      if (event.key === 'ArrowRight') setIndex((i) => (i + 1) % total)
      if (event.key === 'ArrowLeft') setIndex((i) => (i - 1 + total) % total)
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])

  const handleTouchStart = (event: React.TouchEvent) => {
    touchX.current = event.touches[0].clientX
  }
  const handleTouchEnd = (event: React.TouchEvent) => {
    if (touchX.current === null) return
    const delta = event.changedTouches[0].clientX - touchX.current
    if (Math.abs(delta) > 44) {
      if (delta < 0) next()
      else prev()
    }
    touchX.current = null
  }

  const progress = ((index + 1) / total) * 100

  return (
    <section className="page homePage">
      <Observatory />
      <div id="theory" className="slideCarousel">
        <div className="carouselHead">
          <div>
            <p className="kicker">{ru?'Путешествие по теории':'Explore the theory'}</p>
            <h2>{ru?'От частей к целому':'From parts to the whole'}</h2>
          </div>
          <p className="carouselHint">{ru?'Листай стрелками или смахни вбок':'Swipe or use the arrow keys'}</p>
        </div>

        <div className="carouselStage">
          <button className="carouselArrow prev" onClick={prev} aria-label={ru?'Предыдущий слайд':'Previous slide'}>‹</button>

          <div
            className="carouselViewport"
            style={{ height: trackHeight ? `${trackHeight}px` : undefined }}
            onTouchStart={handleTouchStart}
            onTouchEnd={handleTouchEnd}
          >
            <div className="carouselTrack" style={{ transform: `translateX(-${index * 100}%)` }}>
              {slides.map((item, i) => (
                <article
                  key={item.id}
                  className="slideCard"
                  ref={(node) => { cardRefs.current[i] = node }}
                  aria-hidden={i !== index}
                >
                  <div className="slideCardHead">
                    <span className="slideIndex">{String(item.id).padStart(2, '0')}</span>
                    <p className="kicker">{t(item.eyebrow)}</p>
                  </div>
                  <h2>{t(item.title)}</h2>
                  {t(item.body).map((paragraph, pi) => <p key={pi}>{paragraph}</p>)}
                  <blockquote className="slideInsight">{t(item.insight)}</blockquote>
                  {item.formula && <code>{item.formula}</code>}
                </article>
              ))}
            </div>
          </div>

          <button className="carouselArrow next" onClick={next} aria-label={ru?'Следующий слайд':'Next slide'}>›</button>
        </div>

        <div className="carouselFoot">
          <div className="progressLine"><span style={{ width: `${progress}%` }} /></div>
          <div className="carouselDots">
            {slides.map((item, i) => (
              <button
                key={item.id}
                className={i === index ? 'dot active' : 'dot'}
                onClick={() => goTo(i)}
                aria-label={ru?`Слайд ${i + 1} из ${total}. ${t(item.eyebrow)}`:`Slide ${i + 1} of ${total}. ${t(item.eyebrow)}`}
                title={t(item.title)}
              />
            ))}
          </div>
          <span className="carouselCount">{String(index + 1).padStart(2, '0')} / {String(total).padStart(2, '0')}</span>
        </div>
      </div>
    </section>
  )
}
