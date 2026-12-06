import React from 'react'
import {number,percent,riskPoints,time,useData} from '../services/api'
import StatCard from '../components/StatCard'
import RiskBands from '../components/RiskBands'
import ConfusionMatrix from '../components/ConfusionMatrix'
import FraudChart from '../components/FraudChart'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorMessage from '../components/ErrorMessage'
const fields={accuracy:'Accuracy',precision:'Precision',recall:'Recall',f1:'F1 score',roc_auc:'ROC AUC',average_precision:'Average precision',specificity:'Specificity',false_positive_rate:'False positive rate'}
export default function ModelPerformance() {
  const {data,loading,error}=useData('/model/metrics')
  return <><div className="page-title"><h1>Model performance</h1><p>Historical evaluation on a chronological PaySim holdout.</p></div>
  <ErrorMessage message={error}/>{loading && <LoadingSpinner/>}
  {data && <><section className="panel spread"><div><h2>{data.algorithm}</h2><p>Version {data.version} · Trained {time(data.trained_at)}</p></div><strong>Alert cutoff {riskPoints(data.threshold)} / 100</strong></section>
  {data.risk_policy && <section className="panel">
    <h2>Risk bands and review policy</h2>
    <RiskBands policy={data.risk_policy}/>
    <p>Only high-risk transactions create alerts. The medium band marks cases for optional review. Both cutoffs come from validation data.</p>
    <p>{number(data.risk_policy.holdout_bands.low)} low · {number(data.risk_policy.holdout_bands.medium)} medium · {number(data.risk_policy.holdout_bands.high)} high on the fresh holdout.</p>
  </section>}
  <div className="grid four">{Object.entries(fields).map(([key,title])=><StatCard key={key} title={title} value={percent(data.test[key])}/>)}</div>
  <div className="grid two"><FraudChart title="ROC curve" x="x" series={[[ 'y','True positive rate','#426ef0']]} data={data.curves[data.algorithm].roc} numeric line/>
    <FraudChart title="Precision–recall curve" x="x" series={[[ 'y','Precision','#0b9e86']]} data={data.curves[data.algorithm].pr} numeric line/>
    <ConfusionMatrix cells={data.test.confusion}/><FraudChart title="Model comparison · average precision" data={data.comparison.map(row=>({name:row.algorithm,value:row.test.average_precision}))}/>
  </div>
  <section className="panel"><h2>Candidate model comparison</h2>
    <div className="table-scroll"><table><thead><tr>
      <th>Model</th><th>Validation score levels</th><th>Holdout recall</th><th>Holdout precision</th><th>False alerts</th>
    </tr></thead><tbody>{data.comparison.map(row => <tr key={row.algorithm}>
      <th scope="row">{row.algorithm}{row.algorithm === data.algorithm ? ' (deployed)' : ''}</th>
      <td>{row.validation.distinct_scores == null ? 'Unavailable' : number(row.validation.distinct_scores)}</td>
      <td>{percent(row.test.recall)}</td><td>{percent(row.test.precision)}</td><td>{row.test.confusion[0][1]}</td>
    </tr>)}</tbody></table></div>
  </section>
  <article className="panel"><h2>Global SHAP importance</h2><ul className="contributions">{data.importance.map(row=><li key={row.feature}><span>{row.feature}</span><b>{number(row.importance*100)} points</b></li>)}</ul></article>
  <article className="panel"><h2>Dataset and interpretation</h2><p>PaySim published {number(data.dataset.raw_rows)} simulated mobile money transactions. The original working sample contained {number(data.dataset.rows)} rows. The latest evaluation uses a separate sample from later hours.</p><p>Class weighting and training-only undersampling prioritize rare events. Scores are uncalibrated. Synthetic behavior, the one-month period and a single source limit real-world generalization.</p></article></>}</>
}
