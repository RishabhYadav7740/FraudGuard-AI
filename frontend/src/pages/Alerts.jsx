import React,{useState} from 'react'
import {api,errorText,number,time,useData} from '../services/api'
import {Badge} from '../components/TransactionTable'
import PredictionResult from '../components/PredictionResult'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorMessage from '../components/ErrorMessage'
const statuses=['pending','under review','resolved']
export default function Alerts() {
  const [status,setStatus]=useState(''), [offset,setOffset]=useState(0), [detail,setDetail]=useState(null), [failure,setFailure]=useState(''), [busy,setBusy]=useState(false)
  const {data,error,loading,refresh}=useData('/alerts',status ? {status,offset} : {offset})
  async function update(id,status) {
    setBusy(true);setFailure('')
    try {await api.patch('/alerts/'+id,{status});refresh()}
    catch(error){setFailure(errorText(error))}
    finally {setBusy(false)}
  }
  return <><div className="page-title"><h1>Fraud alerts</h1><p>Review transactions whose score crossed the model threshold.</p></div>
  <section className="panel"><label className="short-field">Investigation status<select value={status} onChange={event=>{setStatus(event.target.value);setOffset(0)}}><option value="">All statuses</option>{statuses.map(item=><option key={item}>{item}</option>)}</select></label>
  <ErrorMessage message={error || failure}/>{loading && <LoadingSpinner/>}
  {data?.rows.length ? <div className="table-scroll"><table><thead><tr>{['Alert','Transaction','Amount','Score','Severity','Created','Status'].map(title=><th key={title}>{title}</th>)}</tr></thead><tbody>{data.rows.map(row=>
    <tr key={row.alert_id}><td>#{row.alert_id}</td><td><button className="text-button" onClick={()=>setDetail(row)}>#{row.id}</button></td><td>{number(row.amount)}</td><td>{number(row.score*100)}</td><td><Badge risk={row.risk}/></td><td>{time(row.created)}</td><td><select disabled={busy} aria-label={'Status for alert '+row.alert_id} value={row.status} onChange={event=>update(row.alert_id,event.target.value)}>{statuses.map(item=><option key={item}>{item}</option>)}</select></td></tr>)}</tbody></table></div> : !loading && !error && <p className="empty">No alerts match this view.</p>}
  {data && <div className="pagination actions"><button disabled={!offset} onClick={()=>setOffset(offset-25)}>Previous</button><button disabled={offset+25>=data.total} onClick={()=>setOffset(offset+25)}>Next</button></div>}</section>
  {detail && <section><button onClick={()=>setDetail(null)}>Close details</button><PredictionResult row={detail}/></section>}</>
}
