#!/usr/bin/env node
// Reuse the React application's metadata without opening a port or emitting
// a server bundle. Only the reviewed public routes below get an HTML page.
import { createServer } from 'vite'
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const distDir = join(dirname(fileURLToPath(import.meta.url)), '..', 'dist')
const vite = await createServer({
  configFile: false,
  server: { middlewareMode: true, watch: null, hmr: false },
  optimizeDeps: { noDiscovery: true },
})
const { tabMetadata, tabPaths, navigationTabs, tabFromPath, jsonLd, siteUrl, reading } = await (async () => {
  try {
    return {
      ...await vite.ssrLoadModule('/src/data/navigation.ts'),
      ...await vite.ssrLoadModule('/src/data/reading.ts'),
      ...await vite.ssrLoadModule('/src/data/seo.ts'),
    }
  } finally {
    await vite.close()
  }
})()

const introductions = {
  '/': 'У одной частицы нет соседей. Две частицы образуют одну пару, а три уже образуют три пары. В модели UWT изменения расстояний между парами дают меру времени. Вопрос о том, описывает ли такая модель физический мир, остаётся открытым.',
  '/examples/': 'В модели вещества близкие пары частиц считаются контактами. При нагреве можно проследить, как меняется их число. В остальных шести моделях можно исследовать отношения, волны, электроны, ДНК, нейроны и память MagicBrain. Для управления моделями нужен JavaScript.',
  '/act/': 'Попробуй посчитать (10¹⁶ + 1) − 10¹⁶. Точный ответ равен единице. В обычной арифметике float64 первая сумма округляется до 10¹⁶, поэтому после вычитания остаётся ноль. Компенсированное сложение отдельно учитывает потерянную часть.',
  '/bridge/': 'В модели UWT для каждой пары частиц можно вычислить изменение расстояния. Если сложить множество таких величин, мелкие слагаемые легко потерять при округлении. Balansis помогает оценить вклад таких потерь в результат.',
  '/magicbrain/': 'В симуляции одни связи активны в данный момент, другие считаются устойчивыми по правилам модели. Сравнение двух групп помогает исследовать идею памяти в сети. Этот опыт не измеряет память человека.',
  '/graph/': 'Balansis помогает учитывать ошибки округления. UWT описывает отношения между частями системы. MagicBrain моделирует сеть нейронов, а ANU исследует, как агенты действуют вместе.',
  '/donate/': 'На странице поддержки можно выбрать сумму от 1 доллара США. Оплата проходит через Stripe Checkout. Чтобы открыть форму, включи JavaScript и обнови страницу.',
  '/monograph/': 'Монография начинается с вопросов о сознании и материи. Далее автор вводит понятия части и отношения, разбирает метрику и время, а затем исследует механические модели. Для чтения глав с формулами в атласе нужен JavaScript.',
}
const routes = Object.entries(introductions).map(([path, introduction]) => {
  const id = tabFromPath(path)
  if (tabPaths[id] !== path) throw new Error('Unknown public route: ' + path)
  const meta = tabMetadata[id]
  return { id, path, introduction, title: meta.title.ru, description: meta.description.ru, keywords: meta.keywords.ru }
})

const escapeHtml = (value) =>
  value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;')

const setMetaContent = (html, pattern, replacement) => {
  if (!pattern.test(html)) {
    throw new Error(`prerender: pattern not found: ${pattern}`)
  }
  return html.replace(pattern, replacement)
}

// Only publish the reviewed static documents and Vite assets. In particular,
// hidden source maps are still separate public files if copied into dist.
const documents = new Set([
  'ecosystem.html', 'favicon.svg', 'og-image.png', 'og-image.svg',
  'robots.txt', 'site.webmanifest', 'sitemap.xml',
  ...routes.map(route => join(route.path.slice(1), 'index.html')),
])
function checkFiles(directory, prefix = '') {
  for (const item of readdirSync(directory, {withFileTypes:true})) {
    const name = prefix + item.name
    const file = join(directory, item.name)
    if (item.isDirectory()) {
      checkFiles(file, name + '/')
      continue
    }
    if (!item.isFile() || (!documents.has(name) && !/^assets\/[\w.-]+-[\w-]{8}\.(?:js|css|ttf|woff2?)$/.test(name))) {
      throw new Error('Unexpected file in the public build: ' + name)
    }
    if (/\.(?:js|css|html)$/.test(name)) {
      const text = readFileSync(file, 'utf8')
      if (/trae-inspector-|sourceMappingURL=|react-dev-locator|\/(?:Users|root)\/|-----BEGIN [^\n]*PRIVATE KEY-----|\b(?:sk|rk)_(?:live|test)_/.test(text)) {
        throw new Error('Development metadata or sensitive data in ' + name)
      }
    }
  }
}
checkFiles(distDir)

const template = readFileSync(join(distDir, 'index.html'), 'utf8')
const sitemap = readFileSync(join(distDir, 'sitemap.xml'), 'utf8')
const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1])
const expected = [...routes.map(route => siteUrl + route.path), siteUrl + '/ecosystem.html']
if (urls.length !== expected.length || expected.some(url => !urls.includes(url))) {
  throw new Error('The sitemap must list each public canonical URL exactly once')
}

for (const route of routes) {
  const canonical = `${siteUrl}${route.path}`
  const title = escapeHtml(route.title)
  const description = escapeHtml(route.description)
  let html = template

  html = setMetaContent(html, /<title>[^<]*<\/title>/, `<title>${title}</title>`)
  html = setMetaContent(
    html,
    /(<meta\s+name="description"\s+content=")[^"]*(")/,
    `$1${description}$2`,
  )
  html = setMetaContent(html, /(<meta\s+name="keywords"\s+content=")[^"]*(")/, `$1${escapeHtml(route.keywords.join(', '))}$2`)
  html = setMetaContent(html, /(<meta\s+property="og:title"\s+content=")[^"]*(")/, `$1${title}$2`)
  html = setMetaContent(html, /(<meta\s+property="og:description"\s+content=")[^"]*(")/, `$1${description}$2`)
  html = setMetaContent(html, /(<meta\s+property="og:url"\s+content=")[^"]*(")/, `$1${canonical}$2`)
  html = setMetaContent(html, /(<meta\s+name="twitter:title"\s+content=")[^"]*(")/, `$1${title}$2`)
  html = setMetaContent(html, /(<meta\s+name="twitter:description"\s+content=")[^"]*(")/, `$1${description}$2`)
  html = setMetaContent(html, /(<link rel="canonical" href=")[^"]*(")/, `$1${canonical}$2`)
  html = setMetaContent(html, /(<link rel="alternate" hreflang="ru" href=")[^"]*(")/, `$1${canonical}$2`)

  html = setMetaContent(html, /(<link rel="alternate" hreflang="x-default" href=")[^"]*(")/, `$1${canonical}$2`)
  const data = jsonLd(route.id, 'ru').replaceAll('<', '\\u003c')
  html = setMetaContent(html, /(<script id="seo-jsonld" type="application\/ld\+json">)\{\}(<\/script>)/, `$1${data}$2`)

  const links = routes.map(item => {
    const current = item.id === route.id ? ' aria-current="page"' : ''
    const label = navigationTabs.find(tab => tab.id === item.id).label.ru
    return `<a href="${siteUrl}${item.path}"${current}>${escapeHtml(label)}</a>`
  }).join(' ')
  const theory = route.id === 'monograph'
    ? '<p><a href="https://github.com/AndrewHakmi/UWT/tree/main/theory">Материалы монографии на GitHub</a></p>'
    : ''
  const guide = reading[route.id]
  const sections = guide.sections.map(({ heading, paragraphs }) =>
    `<section><h3>${escapeHtml(heading)}</h3>${paragraphs.map(text => `<p>${escapeHtml(text)}</p>`).join('')}</section>`,
  ).join('')
  const intro = `<main class="atlasIntro">
    <h1>${title}</h1>
    <p>${description}</p>
    <p>${escapeHtml(route.introduction)}</p>
    <h2>${escapeHtml(guide.title)}</h2>
    ${sections}
    ${theory}
    <nav aria-label="Разделы UWT">${links}</nav>
    <a href="https://science.xteam.pro/uwt/">Новая Реальность</a>
  </main>`
  html = setMetaContent(html, /<div id="root"><\/div>/, `<div id="root">${intro}</div>`)

  const outDir = join(distDir, route.path.slice(1))
  mkdirSync(outDir, { recursive: true })
  writeFileSync(join(outDir, 'index.html'), html)
  console.log(`prerendered ${route.path} -> dist${route.path}index.html`)
}

checkFiles(distDir)
console.log(`prerender: ${routes.length} routes done`)
