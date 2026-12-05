import React,{useState} from 'react'
import {UploadCloud,Download} from 'lucide-react'
import {api,download,errorText,percent} from '../services/api'
import TransactionTable from '../components/TransactionTable'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorMessage from '../components/ErrorMessage'
export default function BatchPredict() {
  const [file,setFile]=useState(null), [result,setResult]=useState(null), [busy,setBusy]=useState(false), [error,setError]=useState('')
  function pick(selected) {
    setResult(null)
    if (!selected || !selected.name.toLowerCase().endsWith('.csv') || selected.size > 2097152) {
      setError('Choose a CSV file up to 2 MiB.');setFile(null);return
    }
    setError('');setFile(selected)
  }
  async function upload() {
    setBusy(true);setError('')
    const form=new FormData()
    form.append('file',file)
    try {setResult((await api.post('/predict/batch',form)).data)}
    catch(failure) {setError(errorText(failure))}
    finally {setBusy(false)}
  }
  return <><div className="page-title"><h1>Batch prediction</h1><p>Analyse up to 100 transactions in one CSV.</p></div>
    <section className="panel"><h2>Upload transactions</h2><label className="drop" onDragOver={event=>event.preventDefault()} onDrop={event=>{event.preventDefault();if(!busy)pick(event.dataTransfer.files[0])}}>
      <UploadCloud size={32}/><span>{file?.name || 'Drop a CSV here or choose a file'}</span><input type="file" accept=".csv,text/csv" disabled={busy} onChange={event=>pick(event.target.files[0])}/></label>
      <div className="actions"><button className="primary" disabled={!file || busy} onClick={upload}>Analyse batch</button><a className="button" href={api.defaults.baseURL+'/samples/transactions.csv'}><Download size={16}/> Sample CSV</a></div>
      {busy && <LoadingSpinner label="Scoring transactions…"/>}<ErrorMessage message={error}/></section>
    {result && <section className="panel"><div className="spread"><h2>{result.flagged} flagged of {result.total} · {percent(result.rate)}</h2><button onClick={()=>download(result.rows,'fraudguard-predictions.csv')}>Download results</button></div><TransactionTable rows={result.rows}/></section>}</>
}
