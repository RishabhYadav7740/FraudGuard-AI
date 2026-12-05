import React from 'react'
import {Menu, Moon, Sun} from 'lucide-react'
import {useLocation} from 'react-router-dom'
import {sections} from './Sidebar'
export default function Navbar({toggle, dark, theme}) {
  const {pathname} = useLocation()
  return <header className="topbar"><button className="icon mobile" aria-label="Toggle navigation" onClick={toggle}><Menu size={20}/></button>
    <span>{sections.find(([path]) => path === pathname)?.[1] || 'Workspace'}</span>
    <button className="icon theme" aria-label={dark ? 'Use light mode' : 'Use dark mode'} onClick={theme}>{dark ? <Sun size={19}/> : <Moon size={19}/>}</button>
  </header>
}
