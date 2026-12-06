import React,{useEffect,useRef,useState} from 'react'
import {api,errorText,useData} from '../services/api'
import TransactionTable from '../components/TransactionTable'
import FraudChart from '../components/FraudChart'
import StatCard from '../components/StatCard'
import ErrorMessage from '../components/ErrorMessage'
export default function LiveMonitoring() {
  const [mode,setMode]=useState('stopped'),[frequency,setFrequency]=useState(2),[rows,setRows]=useState([]),[stats,setStats]=useState({total:0,flagged:0}),[error,setError]=useState(''),[pending,setPending]=useState(false)
  const inFlight=useRef(false)
  const history=useData('/transactions',{source:'simulation',limit:20})
  const recordKey=row=>row.id+':'+row.timestamp
  const recent=new Set(rows.map(recordKey))
  const feed=[...rows,...(history.data?.rows || []).filter(row=>!recent.has(recordKey(row)))].slice(0,30)
  useEffect(()=>{
    if(mode!=='running')return
    let active=true,timer
    async function tick(){
      if(inFlight.current){if(active)timer=setTimeout(tick,100);return}
      inFlight.current=true;setPending(true)
      try{
        const {data}=await api.post('/simulate')
        setRows(previous=>[data,...previous].slice(0,30))
        setStats(previous=>({total:previous.total+1,flagged:previous.flagged+Number(data.flagged)}))
      }catch(failure){if(active){setError(errorText(failure));setMode('paused')}}
      finally{inFlight.current=false;setPending(false)}
      if(active)timer=setTimeout(tick,frequency*1000)
    }
    timer=setTimeout(tick,100)
    return ()=>{active=false;clearTimeout(timer)}
  },[mode,frequency])
  return <><div className="page-title"><h1>Simulated live monitoring</h1><p>Replays held-out PaySim examples through the scoring API. The demo pool intentionally includes extra fraud examples.</p></div>
    <section className="panel spread"><div className="actions">
      <button className="primary" disabled={mode==='running' || pending} onClick={()=>{setError('');setMode('running')}}>{mode==='paused' ? 'Resume simulation':'Start simulation'}</button>
      <button disabled={mode!=='running'} onClick={()=>setMode('paused')}>Pause</button><button disabled={mode==='stopped'} onClick={()=>setMode('stopped')}>Stop</button>
    </div><label>Seconds between transactions<input type="range" min="1" max="10" value={frequency} onChange={event=>setFrequency(Number(event.target.value))}/>{frequency} s</label><span role="status">{mode}{pending ? ' · finishing current request':''}</span></section>
    <ErrorMessage message={error || history.error}/><div className="grid two"><StatCard title="Session transactions" value={stats.total}/><StatCard title="Session alerts" value={stats.flagged}/></div>
    <FraudChart title="Recent scores" data={[...feed].reverse().map(row=>({name:'#'+row.id,value:row.score*100}))} line series={[[ 'value','Risk score','#426ef0']]}/>
    <section className="panel"><h2>Simulated transaction feed</h2><p>Recent synthetic activity appears here. Select Start simulation to score new transactions.</p><TransactionTable rows={feed}/></section></>
}
