import React from 'react'
import {number,time} from '../services/api'
import RiskGauge from './RiskGauge'
import RiskBands from './RiskBands'
import {Badge} from './TransactionTable'
export default function PredictionResult({row, policy}) {
  if (!row) return <article className="panel"><h2>Prediction result</h2><p className="empty">Analyse a transaction to see its score and explanation.</p></article>
  return <article className="panel result">
    <div className="spread"><h2>{row.flagged ? 'Alert created' : row.risk === 'medium' ? 'Review recommended' : 'Low risk'}</h2><Badge risk={row.risk}/></div>
    <RiskGauge score={row.score} risk={row.risk}/>
    <RiskBands policy={policy}/>
    <p className="muted">Model risk score on a 0–100 scale.</p>
    <p>{row.flagged ? 'Review the transaction before taking action.' : row.risk === 'medium' ? 'Consider a manual review if additional concerns arise.' : 'Continue routine monitoring.'}</p>
    <small>Transaction #{row.id} · {time(row.timestamp)} · {row.source} · Model {row.model_version}</small>
    <h3>SHAP contributions</h3><p className="muted">Changes in score points relative to the model baseline.</p>
    <ul className="contributions">{row.explanation.map(item => <li key={item.feature}><span>{item.feature}</span><b className={item.contribution>0 ? 'positive':'negative'}>{item.contribution>=0 ? '+' : ''}{number(100*item.contribution)}</b></li>)}</ul>
  </article>
}
