import React from 'react'
const initial = {step:'',type:'TRANSFER',amount:'',oldbalanceOrg:'',oldbalanceDest:''}
export default function PredictionForm({schema,onSubmit,busy}) {
  const [values,setValues] = React.useState(initial)
  function fill(label) {
    const row = schema.examples.find(item => item.isFraud === label)
    setValues(Object.fromEntries(schema.fields.map(field => [field,row[field]])))
  }
  return <form className="panel form" onSubmit={event => {
    event.preventDefault()
    onSubmit(Object.fromEntries(Object.entries(values).map(([key,value]) => [key,key==='type' ? value : Number(value)])))
  }}>
    <h2>Transaction inputs</h2>
    <div className="actions"><button type="button" onClick={() => fill(0)}>Sample legitimate</button><button type="button" onClick={() => fill(1)}>Sample fraud</button></div>
    {schema.fields.map(field => <label key={field}>{schema.labels[field]}{field === 'type'
      ? <select value={values[field]} onChange={event => setValues({...values,[field]:event.target.value})}>{schema.types.map(type => <option key={type}>{type}</option>)}</select>
      : <input type="number" required step={field==='step' ? '1' : 'any'} min={field==='step' ? 1 : field==='amount' ? 0.000001 : 0} max={field==='step' ? 10000000 : 1e12} value={values[field]} onChange={event => setValues({...values,[field]:event.target.value})}/>}</label>)}
    <div className="actions"><button className="primary" disabled={busy}>{busy ? 'Analysing…' : 'Analyse transaction'}</button><button type="button" onClick={() => setValues(initial)}>Reset</button></div>
  </form>
}
