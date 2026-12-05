import React from 'react'
import {NavLink} from 'react-router-dom'
import {Activity, BarChart3, Bell, FileSpreadsheet, Gauge, House, List, ScanSearch, ShieldCheck} from 'lucide-react'

export const sections = [
  ['/', 'Overview', House], ['/dashboard', 'Analytics', Gauge], ['/predict', 'Single prediction', ScanSearch],
  ['/batch', 'Batch prediction', FileSpreadsheet], ['/transactions', 'Transactions', List],
  ['/alerts', 'Fraud alerts', Bell], ['/model', 'Model performance', BarChart3], ['/live', 'Live monitoring', Activity]
]
export default function Sidebar({open, close}) {
  return <aside className={open ? 'sidebar open' : 'sidebar'}>
    <NavLink to="/" className="brand" onClick={close}><span><ShieldCheck size={24}/></span><div>FraudGuard <b>AI</b><small>Transaction risk workspace</small></div></NavLink>
    <nav aria-label="Main navigation">{sections.map(([path, title, Icon]) =>
      <NavLink end key={path} to={path} onClick={close}><Icon size={18}/>{title}</NavLink>)}</nav>
    <footer><span className="online"/> Local workspace</footer>
  </aside>
}
