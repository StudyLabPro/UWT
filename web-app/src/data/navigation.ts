import { loc, type Localized } from '../i18n/language'

export type Tab = 'home' | 'examples' | 'act' | 'bridge' | 'magicbrain' | 'graph' | 'donate' | 'monograph'

export type TabMeta = {
  id: Tab
  title: Localized
  description: Localized
  keywords: Localized<string[]>
}

export const tabPaths: Record<Tab, string> = {
  home: '/',
  examples: '/examples/',
  act: '/act/',
  bridge: '/bridge/',
  magicbrain: '/magicbrain/',
  graph: '/graph/',
  donate: '/donate/',
  monograph: '/monograph/',
}

export const tabMetadata: Record<Tab, TabMeta> = {
  home: {
    id: 'home',
    title: loc('Теория Единого Целого (UWT) · Интерактивный атлас', 'Unified Whole Theory (UWT) · Interactive atlas'),
    description: loc(
      'Могут ли пространство и время возникнуть из связей между частями целого? Изучи гипотезу UWT в семи симуляциях и монографии.',
      'Could space and time emerge from relations between parts of a whole? Explore the UWT hypothesis in seven simulations and a monograph.',
    ),
    keywords: loc(
      ['Unified Whole Theory', 'реляционная физика', 'пространство и время', 'теория единого целого', 'интерактивный атлас'],
      ['Unified Whole Theory', 'relational physics', 'space and time', 'unified whole theory', 'interactive atlas'],
    ),
  },
  examples: {
    id: 'examples',
    title: loc('Семь интерактивных моделей UWT', 'Seven interactive UWT models'),
    description: loc(
      'Нагрей образец, сдвинь частицу или проследи за импульсом в нейросети. Сравни, как меняются связи в семи моделях UWT.',
      'Heat a sample, move a particle or follow a pulse through a neural network. Compare how connections change in seven UWT models.',
    ),
    keywords: loc(
      ['интерактивные визуализаторы', 'мини-вселенные', 'миниатюрная модель материи', 'реляционные модели', 'интерактивная физика'],
      ['interactive visualizers', 'mini-universes', 'miniature matter model', 'relational models', 'interactive physics'],
    ),
  },
  act: {
    id: 'act',
    title: loc('Ошибки округления и компенсация в Balansis · UWT', 'Rounding errors and compensation in Balansis · UWT'),
    description: loc(
      'Что произойдёт, если к большому числу прибавить единицу и вычесть исходное число? Сравни обычное сложение и сложение с компенсацией.',
      'What happens when you add one to a large number and subtract the original number? Compare ordinary and compensated summation.',
    ),
    keywords: loc(
      ['АКТ', 'Balansis', 'компенсационная арифметика', 'устойчивые вычисления', 'методы численной проверки', 'UWT'],
      ['ACT', 'Balansis', 'compensated arithmetic', 'stable computation', 'numerical verification methods', 'UWT'],
    ),
  },
  bridge: {
    id: 'bridge',
    title: loc('Как связаны Balansis и UWT', 'How Balansis and UWT connect'),
    description: loc(
      'UWT описывает связи между частями системы. Узнай, где при расчёте этих связей возникают ошибки округления и как Balansis помогает их учитывать.',
      'UWT describes relations between parts of a system. See how rounding affects these calculations and how Balansis accounts for it.',
    ),
    keywords: loc(
      ['связь ACT и UWT', 'методологии расчета', 'компенсация ошибок', 'реляционные модели', 'физическая теория'],
      ['ACT-UWT bridge', 'computation methodology', 'error compensation', 'relational models', 'physical theory'],
    ),
  },
  magicbrain: {
    id: 'magicbrain',
    title: loc('Связи и память в модели MagicBrain · UWT', 'Connections and memory in MagicBrain · UWT'),
    description: loc(
      'Как сеть сохраняет рисунок связей? Узнай, как в модели MagicBrain связаны активность нейронов, устойчивость связей и память.',
      'How can a network retain a pattern of connections? Explore the links between neural activity, stable connections and memory in the MagicBrain model.',
    ),
    keywords: loc(
      ['MagicBrain', 'нейросетевые модели', 'когнитивный слой', 'рефлексивный интеллект', 'связь с UWT'],
      ['MagicBrain', 'neural network models', 'cognitive layer', 'reflective intelligence', 'connection to UWT'],
    ),
  },
  graph: {
    id: 'graph',
    title: loc('Карта исследований UWT, Balansis, MagicBrain и ANU', 'UWT, Balansis, MagicBrain and ANU research map'),
    description: loc(
      'Посмотри, как связаны четыре проекта. На карте можно проследить путь от численных расчётов до взаимодействия агентов.',
      'Follow four connected research projects on a map, from numerical calculations to interactions between agents.',
    ),
    keywords: loc(
      ['граф', 'UWT', 'Balansis', 'MagicBrain', 'ANU'],
      ['research graph', 'UWT', 'Balansis', 'MagicBrain', 'ANU'],
    ),
  },
  donate: {
    id: 'donate',
    title: loc('Поддержать проект UWT', 'Support the UWT project'),
    description: loc(
      'Поддержка UWT помогает развивать интерактивные модели, проводить вычислительные эксперименты и готовить монографию к публикации.',
      'Support for UWT helps develop interactive models, run numerical experiments and prepare the monograph for publication.',
    ),
    keywords: loc(
      ['поддержать UWT', 'донат', 'развитие проекта', 'научная визуализация', 'исследовательская инфраструктура'],
      ['support UWT', 'donate', 'project development', 'scientific visualization', 'research infrastructure'],
    ),
  },
  monograph: {
    id: 'monograph',
    title: loc('Теория Единого Целого · Монография UWT', 'Unified Whole Theory · UWT monograph'),
    description: loc(
      'Полный текст монографии UWT на русском языке. Выбери главу в оглавлении и открой пояснения к обозначениям в формулах.',
      'Read the full UWT monograph in Russian. Choose a chapter in the table of contents and explore the symbols used in the equations.',
    ),
    keywords: loc(
      ['монография Unified Whole Theory', 'ТЕЦ', 'теория единого целого', 'научная публикация', 'формулы и определения'],
      ['Unified Whole Theory monograph', 'UWT', 'unified whole theory', 'scientific publication', 'formulas and definitions'],
    ),
  },
}

export function tabFromPath(pathname: string): Tab {
  const normalizedPath = pathname.replace(/\/+$/, '') + '/'
  const matchedEntry = Object.entries(tabPaths).find(([, path]) => path === normalizedPath)

  return matchedEntry ? (matchedEntry[0] as Tab) : 'home'
}

export const navigationTabs: { id: Tab; label: Localized; caption: Localized }[] = [
  { id: 'home', label: loc('Главная', 'Home'), caption: loc('17 слайдов', '17 slides') },
  { id: 'examples', label: loc('Симуляции', 'Simulations'), caption: loc('задачи и модели', 'tasks and models') },
  { id: 'act', label: loc('АКТ / Balansis', 'ACT / Balansis'), caption: loc('компенсация', 'compensation') },
  { id: 'bridge', label: loc('АКТ + UWT', 'ACT + UWT'), caption: loc('связь теорий', 'the bridge') },
  { id: 'magicbrain', label: loc('MagicBrain', 'MagicBrain'), caption: loc('MetaBrain', 'MetaBrain') },
  { id: 'graph', label: loc('Граф', 'Graph'), caption: loc('связи проектов', 'research projects') },
  { id: 'donate', label: loc('Поддержать', 'Support'), caption: loc('донат UWT', 'donate to UWT') },
  { id: 'monograph', label: loc('Монография', 'Monograph'), caption: loc('полный LaTeX', 'full LaTeX text') },
]

/** Client-side SPA navigation: push a new path and let App's popstate listener re-render + re-apply SEO. */
export function navigateToTab(tab: Tab) {
  const nextPath = tabPaths[tab]
  const { pathname, search } = window.location
  if (pathname !== nextPath) {
    const lang = new URLSearchParams(search).get('lang')
    // Normalising a legacy URL keeps its entire query. On another page,
    // model and donation status belong to the previous route.
    const query = tabFromPath(pathname) === tab
      ? search
      : lang === 'en' || lang === 'ru' ? '?lang=' + lang : ''
    window.history.pushState({}, '', nextPath + query)
    window.dispatchEvent(new PopStateEvent('popstate'))
  }
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
