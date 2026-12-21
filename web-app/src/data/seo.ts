import { loc, type Lang, type Localized } from '../i18n/language'
import { navigationTabs, tabMetadata, tabPaths, type Tab } from './navigation'

export const siteUrl = 'https://uwt.xteam.pro'
export const ogImage = `${siteUrl}/og-image.png`

export function jsonLd(tab: Tab, lang: Lang) {
  const pickLang = <T,>(value: Localized<T>): T => value[lang]
  const meta = tabMetadata[tab]
  const title = pickLang(meta.title)
  const description = pickLang(meta.description)
  const inLanguage = lang === 'ru' ? 'ru-RU' : 'en-US'
  const canonical = `${siteUrl}${tabPaths[tab]}`
  const navTab = navigationTabs.find((item) => item.id === tab)
  const navLabel = navTab ? pickLang(navTab.label) : pickLang(loc('Главная', 'Home'))
  const isMonograph = tab === 'monograph'
  const breadcrumbItems = [
    {
      '@type': 'ListItem',
      position: 1,
      name: pickLang(loc('Главная', 'Home')),
      item: siteUrl,
    },
  ]
  if (tab !== 'home') {
    breadcrumbItems.push({
      '@type': 'ListItem',
      position: 2,
      name: navLabel,
      item: canonical,
    })
  }

  const pageSchema: Record<string, unknown> = {
    '@type': 'WebPage',
    '@id': `${canonical}#webpage`,
    name: title,
    headline: title,
    description,
    url: canonical,
    inLanguage,
    isPartOf: {
      '@id': `${siteUrl}/#website`,
    },
    primaryImageOfPage: ogImage,
    breadcrumb: {
      '@id': `${canonical}#breadcrumb`,
    },
  }

  if (isMonograph) {
    pageSchema.mainEntity = {
      '@type': 'Book',
      '@id': `${canonical}#book`,
      name: 'Теория Единого Целого',
      inLanguage: 'ru-RU',
      url: canonical,
    }
  }

  const webSite = {
    '@type': 'WebSite',
    '@id': `${siteUrl}/#website`,
    name: 'Unified Whole Theory',
    alternateName: ['UWT', 'Теория Единого Целого', 'ТЕЦ'],
    url: siteUrl,
    inLanguage,
    description: pickLang(tabMetadata.home.description),
    publisher: {
      '@id': `${siteUrl}/#organization`,
    },
  }

  const organization = {
    '@type': 'Organization',
    '@id': `${siteUrl}/#organization`,
    name: 'UWT Project',
    url: siteUrl,
    logo: `${siteUrl}/favicon.svg`,
    sameAs: ['https://github.com/AndrewHakmi/UWT'],
  }

  const breadcrumbList = {
    '@type': 'BreadcrumbList',
    '@id': `${canonical}#breadcrumb`,
    itemListElement: breadcrumbItems,
  }

  return JSON.stringify(
    {
      '@context': 'https://schema.org',
      '@graph': [
        organization,
        webSite,
        pageSchema,
        {
          '@type': 'WebApplication',
          '@id': `${siteUrl}/#webapp`,
          name: 'Unified Whole Theory Explorer',
          url: siteUrl,
          applicationCategory: 'EducationalApplication',
          operatingSystem: 'Any',
          inLanguage,
          isAccessibleForFree: true,
          description: pickLang(tabMetadata.examples.description),
          image: ogImage,
          license: 'https://github.com/AndrewHakmi/UWT/blob/main/LICENSE',
          creator: {
            '@id': `${siteUrl}/#organization`,
          },
        },
        breadcrumbList,
        {
          '@type': 'ItemList',
          '@id': `${siteUrl}/#uwt-content-index`,
          name: pickLang(loc('Разделы UWT', 'UWT sections')),
          itemListElement: navigationTabs.map((navItem, index) => ({
            '@type': 'ListItem',
            position: index + 1,
            name: pickLang(navItem.label),
            item: tabPaths[navItem.id] === '/' ? siteUrl : `${siteUrl}${tabPaths[navItem.id]}`,
          })),
        },
      ],
    },
    null,
    2,
  )
}
