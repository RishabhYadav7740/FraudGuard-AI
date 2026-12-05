import React from 'react'
import {Download, RefreshCw} from 'lucide-react'
export default function Filters({value,change,refresh,exportRows,history=false}) {
  const field = (key) => ({value:value[key] || '', onChange:event => change({...value,[key]:event.target.value})})
  return <div className="panel filters">
    {history && <label>Search<input placeholder="ID or transaction type" {...field('search')}/></label>}
    <label>From (UTC)<input type="date" {...field('start')}/></label><label>Through (UTC)<input type="date" {...field('end')}/></label>
    <label>Type<select aria-label="Type" {...field('type')}><option value="">All types</option>{['CASH_IN','CASH_OUT','DEBIT','PAYMENT','TRANSFER'].map(type => <option key={type}>{type}</option>)}</select></label>
    <label>Risk<select aria-label="Risk" {...field('risk')}><option value="">All levels</option>{['low','medium','high'].map(risk => <option key={risk}>{risk}</option>)}</select></label>
    {history && <label>Sort<select aria-label="Sort" {...field('sort')}><option value="">Newest</option><option value="oldest">Oldest</option><option value="amount">Largest amount</option><option value="risk">Highest score</option></select></label>}
    <div className="actions"><button aria-label="Refresh results" onClick={refresh}><RefreshCw size={16}/></button><button onClick={exportRows}><Download size={16}/> Export CSV</button></div>
  </div>
}

