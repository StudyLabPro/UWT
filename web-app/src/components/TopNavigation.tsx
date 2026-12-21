import { useEffect, useState } from 'react'
import { ArrowUpRight, Globe2, Menu, X } from 'lucide-react'
import { navigationTabs, tabPaths, type Tab } from '../data/navigation'
import { useLang } from '../i18n/language'

export function TopNavigation({ active, onChange }: { active: Tab; onChange?: (tab: Tab) => void }) {
  const { lang, t, toggleLang } = useLang()
  const [open,setOpen]=useState(false)
  const portal=import.meta.env.MODE==='atlas'
  const primary=portal?navigationTabs.slice(0,2):navigationTabs.filter(tab=>['home','examples','monograph','donate'].includes(tab.id))
  const others=navigationTabs.filter(tab=>!primary.includes(tab))
  useEffect(()=>{
    if(!open)return
    const close=(e:KeyboardEvent)=>{if(e.key==='Escape')setOpen(false)}
    window.addEventListener('keydown',close)
    return ()=>window.removeEventListener('keydown',close)
  },[open])
  const handleTabClick = (event: React.MouseEvent<HTMLAnchorElement>, tab: Tab) => {
    setOpen(false)
    if (!onChange || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return
    event.preventDefault()
    onChange(tab)
  }
  function href(tab:Tab) {
    return portal?import.meta.env.BASE_URL+(tab==='examples'?'examples/':'')+(lang==='en'?'?lang=en':''):tabPaths[tab]
  }
  const renderLink=(item:typeof navigationTabs[number])=><a key={item.id}
    href={href(item.id)}
    onClick={e=>handleTabClick(e,item.id)}
    aria-current={active===item.id?'page':undefined}>
      {t(item.label)}
    </a>
  const returnPath=(portal?'':'https://science.xteam.pro')+(lang==='ru'?'/uwt/':'/en/uwt/')
  return <header className={'atlasBar'+(portal?' portalBar':'')}>
    <a className="atlasWordmark" href={href('home')} onClick={e=>handleTabClick(e,'home')}>
      <svg viewBox="0 0 44 44" fill="none" stroke="currentColor" strokeWidth="1.35" aria-hidden="true">
        <ellipse cx="22" cy="22" rx="21" ry="10" transform="rotate(-31 22 22)"/>
        <ellipse cx="22" cy="22" rx="13" ry="18" transform="rotate(43 22 22)"/>
        <circle cx="22" cy="22" r="3.2" fill="currentColor"/><circle cx="36" cy="9" r="2.2" fill="#ff9144" stroke="none"/>
      </svg>UWT
    </a>
    <nav className="orbitLinks" aria-label={lang==='ru'?'Разделы':'Sections'}>{primary.map(renderLink)}</nav>
    <div className="atlasTools">
      {!portal&&<a className="mobileDonate" href={href('donate')} onClick={e=>handleTabClick(e,'donate')}>{lang==='ru'?'Поддержать':'Support'}</a>}
      <a className="backScience" href={returnPath}>{lang==='ru'?'Новая Реальность':'New Reality'} <ArrowUpRight/></a>
      <button aria-label={lang==='ru'?'Switch to English':'Переключить на русский'} onClick={toggleLang}><Globe2/>{lang==='ru'?'EN':'RU'}</button>
      <button className="moreAtlas" aria-label={lang==='ru'?'Меню':'Menu'} aria-expanded={open} onClick={()=>setOpen(v=>!v)}>{open?<X/>:<Menu/>}</button>
    </div>
    {open&&<nav className="orbitDrawer">
      {primary.map(renderLink)}
      {!portal&&others.map(renderLink)}
      {portal&&<a href={href('home')+'#theory'} onClick={()=>setOpen(false)}>{lang==='ru'?'Теория':'Theory'}</a>}
      <a href={returnPath}>{lang==='ru'?'Новая Реальность':'New Reality'} <ArrowUpRight/></a>
    </nav>}
  </header>
}
