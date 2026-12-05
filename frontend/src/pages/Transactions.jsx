import React,{useState} from 'react'
import {api,errorText,exportTransactions,useData} from '../services/api'
import Filters from '../components/Filters'
import TransactionTable from '../components/TransactionTable'
import PredictionResult from '../components/PredictionResult'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorMessage from '../components/ErrorMessage'
export default function Transactions() {
  const [filters,setFilters]=useState({}), [offset,setOffset]=useState(0), [detail,setDetail]=useState(null), [failure,setFailure]=useState('')
  const query=Object.fromEntries(Object.entries(filters).filter(([,value])=>value))
  const {data,error,loading,refresh}=useData('/transactions',{...query,offset})
  async function open(id) {
    try {setFailure('');setDetail((await api.get('/transactions/'+id)).data)}
    catch(error){setFailure(errorText(error))}
  }
  return <><div className="page-title"><h1>Transaction history</h1><p>Inspect stored predictions and their transaction-level explanations.</p></div>
  <Filters history value={filters} change={value=>{setFilters(value);setOffset(0)}} refresh={refresh} exportRows={async()=>{try{setFailure('');await exportTransactions(query)}catch(error){setFailure(errorText(error))}}}/>
  <ErrorMessage message={error || failure}/>{loading && <LoadingSpinner/>}
  {data && <section className="panel"><TransactionTable rows={data.rows} onSelect={open}/>
    <div className="spread pagination"><span>{data.total ? offset+1 : 0}–{Math.min(offset+data.limit,data.total)} of {data.total}</span><div className="actions"><button disabled={!offset} onClick={()=>setOffset(offset-data.limit)}>Previous</button><button disabled={offset+data.limit>=data.total} onClick={()=>setOffset(offset+data.limit)}>Next</button></div></div></section>}
  {detail && <section><button onClick={()=>setDetail(null)}>Close details</button><PredictionResult row={detail}/><article className="panel"><h2>Original inputs</h2><ul className="contributions">{Object.entries(detail.inputs).map(([key,value])=><li key={key}><span>{key}</span><b>{value}</b></li>)}</ul></article></section>}</>
}
