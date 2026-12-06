import React,{useState} from 'react'
import {Link} from 'react-router-dom'
import {Activity, Bell, CircleCheck, Coins, Flag, Gauge, Percent, Wallet} from 'lucide-react'
import {exportTransactions,errorText,number,percent,useData} from '../services/api'
import Filters from '../components/Filters'
import StatCard from '../components/StatCard'
import FraudChart from '../components/FraudChart'
import TransactionTable from '../components/TransactionTable'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorMessage from '../components/ErrorMessage'

const series = [['total','Analysed','#426ef0'],['flagged','Flagged','#e45b72']]
const pairs = values => Object.entries(values).map(([name,value]) => ({name,value}))
export default function Dashboard() {
  const [filters,setFilters] = useState({})
  const [failure,setFailure] = useState('')
  const {data,loading,error,refresh,updated}=useData('/analytics',Object.fromEntries(Object.entries(filters).filter(([,value])=>value)))
  const cards=data ? [['Analysed',number(data.total),Activity],['Predicted legitimate',number(data.legitimate),CircleCheck],['Flagged',number(data.flagged),Flag],['Flagged rate',percent(data.flagged_rate),Percent],['Transaction value',number(data.value),Wallet],['Flagged value',number(data.flagged_value),Coins],['Pending alerts',number(data.pending),Bell],['Average risk score',number(data.average_score*100)+' / 100',Gauge]] : []
  return <><div className="page-title spread"><div><h1>Transaction analytics</h1><p>Stored transaction activity and predicted risk. Values are in PaySim units.</p></div><Link className="button primary" to="/live"><Activity size={16}/> Open live simulation</Link></div>
    <Filters value={filters} change={setFilters} refresh={refresh} exportRows={async()=>{try{setFailure('');await exportTransactions(Object.fromEntries(Object.entries(filters).filter(([,value])=>value)))}catch(error){setFailure(errorText(error))}}}/>
    <ErrorMessage message={error || failure}/>{loading && <LoadingSpinner/>}
    {data && <><div className="last-updated">Updated {updated?.toLocaleTimeString()}</div>
      <div className="grid four">{cards.map(([title,value,icon])=><StatCard key={title} {...{title,value,icon}}/>)}</div>
      <div className="grid two"><FraudChart title="Daily transaction trends" data={data.daily} x="day" series={series} line/>
      <FraudChart title="Flagged and predicted legitimate" data={pairs({Flagged:data.flagged,Legitimate:data.legitimate})}/>
      <FraudChart title="Risk distribution" data={pairs(data.risks)}/><FraudChart title="Flagged by transaction type" data={pairs(data.flagged_types)}/>
      <FraudChart title="Amount distribution" data={pairs(data.bands)}/></div>
      <section className="panel"><h2>Recent high-risk transactions</h2><TransactionTable rows={data.high_risk}/></section>
      <section className="panel"><h2>Recent fraud alerts</h2>{data.alerts.length ? <ul className="contributions">{data.alerts.map(row=><li key={row.alert_id}><span>Alert #{row.alert_id} · Transaction #{row.id}</span><b>{row.status}</b></li>)}</ul> : <p className="empty">No alerts in this view.</p>}</section>
    </>}</>
}
