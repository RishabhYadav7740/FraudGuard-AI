import React from 'react'
import {Route,Routes} from 'react-router-dom'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import Home from './pages/Home'
import Dashboard from './pages/Dashboard'
import Predict from './pages/Predict'
import BatchPredict from './pages/BatchPredict'
import Transactions from './pages/Transactions'
import Alerts from './pages/Alerts'
import ModelPerformance from './pages/ModelPerformance'
import LiveMonitoring from './pages/LiveMonitoring'

export default function App() {
  const [open,setOpen] = React.useState(false)
  const [dark,setDark] = React.useState(() => localStorage.getItem('fraudguard-theme') === 'dark')
  React.useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    localStorage.setItem('fraudguard-theme', dark ? 'dark' : 'light')
  },[dark])
  return <div className="shell"><Sidebar open={open} close={() => setOpen(false)}/>
    {open && <button className="scrim" aria-label="Close navigation" onClick={() => setOpen(false)}/>}
    <div className="workspace"><Navbar toggle={() => setOpen(!open)} dark={dark} theme={() => setDark(!dark)}/>
            {import.meta.env.VITE_PUBLIC_DEMO === '1' && <div className="demo-notice" role="status">Public demo. Use synthetic transactions only. Demo records may reset. <a href="https://www.kaggle.com/datasets/ealaxi/paysim1">PaySim dataset</a> (CC BY-SA 4.0).</div>}
      <main id="main"><Routes>
        <Route path="/" element={<Home/>}/><Route path="/dashboard" element={<Dashboard/>}/><Route path="/predict" element={<Predict/>}/>
        <Route path="/batch" element={<BatchPredict/>}/><Route path="/transactions" element={<Transactions/>}/><Route path="/alerts" element={<Alerts/>}/>
        <Route path="/model" element={<ModelPerformance/>}/><Route path="/live" element={<LiveMonitoring/>}/><Route path="*" element={<Home/>}/>
      </Routes></main></div></div>
}
