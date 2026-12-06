import React,{useState} from 'react'
import {api,errorText,useData} from '../services/api'
import ErrorMessage from '../components/ErrorMessage'
import LoadingSpinner from '../components/LoadingSpinner'
import PredictionForm from '../components/PredictionForm'
import PredictionResult from '../components/PredictionResult'
export default function Predict() {
  const schema=useData('/model/features')
  const [row,setRow]=useState(null)
  const [busy,setBusy]=useState(false)
  const [failure,setFailure]=useState('')
  async function submit(values) {
    setBusy(true)
    setFailure('')
    setRow(null)
    try {setRow((await api.post('/predict',values)).data)}
    catch(error) {setFailure(errorText(error))}
    finally {setBusy(false)}
  }
  return <><div className="page-title"><h1>Single transaction prediction</h1><p>Score a mobile money transaction using balances before processing.</p></div>
  <ErrorMessage message={schema.error || failure}/>{schema.loading && <LoadingSpinner/>}
  {schema.data && <div className="grid two"><PredictionForm schema={schema.data} onSubmit={submit} busy={busy}/><PredictionResult row={row} policy={row?.model_version === schema.data.model_version ? schema.data.risk_policy : null}/></div>}</>
}
