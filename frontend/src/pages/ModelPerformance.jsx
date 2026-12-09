import React from 'react'
import {api,number,useData} from '../services/api'
import StatCard from '../components/StatCard'
import RiskBands from '../components/RiskBands'
import ConfusionMatrix from '../components/ConfusionMatrix'
import FraudChart from '../components/FraudChart'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorMessage from '../components/ErrorMessage'

const decimalPercent = new Intl.NumberFormat('en', {style:'percent', maximumFractionDigits:2})
const modelPoints = value => number(value * 100)
const splitNames = {train:'Training', validation:'Validation', test:'Holdout'}

function detailedPercent(value) {
  const formatted = decimalPercent.format(value)
  if (formatted === '100%' && value < 1) return '>99.99%'
  if (formatted === '0%' && value > 0) return '<0.01%'
  return formatted
}

function evaluationCards(test) {
  const [[tn, fp], [fn, tp]] = test.confusion
  const ratio = (numerator, denominator, label) => denominator
    ? number(numerator) + ' / ' + number(denominator) + ' ' + label
    : 'No ' + label
  return [
    ['Accuracy', test.accuracy, ratio(tn + tp, tn + fp + fn + tp, 'transactions classified correctly')],
    ['Precision', test.precision, ratio(tp, tp + fp, 'alerts were true fraud')],
    ['Recall', test.recall, ratio(tp, tp + fn, 'fraud cases flagged')],
    ['F1 score', test.f1, ratio(2 * tp, 2 * tp + fp + fn, 'in the F1 calculation')],
    ['ROC AUC', test.roc_auc, 'Ranking across score thresholds'],
    ['Average precision', test.average_precision, 'Precision across recall levels'],
    ['Specificity', test.specificity, ratio(tn, tn + fp, 'legitimate transactions below cutoff')],
    ['False positive rate', test.false_positive_rate, ratio(fp, tn + fp, 'legitimate transactions flagged')],
  ]
}

export default function ModelPerformance() {
  const {data, loading, error} = useData('/model/metrics')
  return <><div className="page-title"><h1>Model performance</h1><p>Test results on later transactions from the PaySim simulator.</p></div>
  <ErrorMessage message={error}/>{loading && <LoadingSpinner/>}
  {data && <>
    <section className="panel spread"><div><h2>{data.algorithm}</h2><p>Version {data.version}</p></div><strong>Alert cutoff {modelPoints(data.threshold)} / 100</strong></section>

    <section className="panel"><h2>Data used in this evaluation</h2>
      <p>PaySim contains {number(data.dataset.raw_rows)} synthetic mobile money transactions.</p>
      <div className="table-scroll"><table><thead><tr><th>Split</th><th>Transactions</th><th>Labeled frauds</th></tr></thead>
        <tbody>{data.dataset.splits.map(split => <tr key={split.partition}>
          <th scope="row">{splitNames[split.partition]}</th><td>{number(split.rows)}</td><td>{number(split.fraud)}</td>
        </tr>)}</tbody>
      </table></div>
      <p>The model learns from training data. Validation sets the cutoffs, and later holdout rows measure performance.</p>
    </section>

    <section aria-label="Holdout metrics">
      <div className="page-title spread">
        <div><h2>Holdout metrics</h2><p>Percentages are shown to up to two decimal places. Counts give the exact ratios for alert metrics.</p></div>
        <a className="button" href={api.defaults.baseURL + '/model/metrics'}>View raw metrics</a>
      </div>
      <div className="grid four">{evaluationCards(data.test).map(([title,value,detail]) =>
        <StatCard key={title} title={title} value={detailedPercent(value)} detail={detail}/>)}</div>
    </section>

    {data.risk_policy && <section className="panel">
      <h2>When the system raises an alert</h2>
      <RiskBands policy={data.risk_policy} format={modelPoints}/>
      <p>High risk creates an alert. Medium risk goes to optional manual review.</p>
      <p>{number(data.risk_policy.holdout_bands.low)} low · {number(data.risk_policy.holdout_bands.medium)} medium · {number(data.risk_policy.holdout_bands.high)} high on the holdout.</p>
    </section>}

    <div className="grid two">
      <ConfusionMatrix cells={data.test.confusion}/>
      <FraudChart title="Model comparison · average precision" data={data.comparison.map(row=>({name:row.algorithm,value:row.test.average_precision}))}/>
      <FraudChart title="ROC curve" x="x" series={[[ 'y','True positive rate','#426ef0']]} data={data.curves[data.algorithm].roc} numeric line/>
      <FraudChart title="Precision–recall curve" x="x" series={[[ 'y','Precision','#0b9e86']]} data={data.curves[data.algorithm].pr} numeric line/>
    </div>

    {data.baselines && <section className="panel"><h2>How simple rules compare</h2>
      <p>Each row uses the same holdout. The full-balance rule flags transfers and cash-outs that empty the sender’s balance.</p>
      <div className="table-scroll"><table><thead><tr><th>Method</th><th>Fraud caught</th><th>Fraud missed</th><th>False alerts</th></tr></thead>
        <tbody>{[...data.baselines,{name:data.algorithm,test:data.test}].map(({name,test}) => {
          const [[, fp],[fn,tp]] = test.confusion
          return <tr key={name}><th scope="row">{name}</th><td>{number(tp)} / {number(tp + fn)}</td>
            <td>{number(fn)}</td><td>{number(fp)}</td></tr>
        })}</tbody></table></div>
    </section>}

    <section className="panel"><h2>Candidate model comparison</h2>
      <div className="table-scroll"><table><thead><tr>
        <th>Model</th><th>Validation score levels</th><th>Holdout recall</th><th>Holdout precision</th><th>False alerts</th>
      </tr></thead><tbody>{data.comparison.map(row => <tr key={row.algorithm}>
        <th scope="row">{row.algorithm}{row.algorithm === data.algorithm ? ' (deployed)' : ''}</th>
        <td>{row.validation.distinct_scores == null ? 'Unavailable' : number(row.validation.distinct_scores)}</td>
        <td>{detailedPercent(row.test.recall)}</td><td>{detailedPercent(row.test.precision)}</td><td>{number(row.test.confusion[0][1])}</td>
      </tr>)}</tbody></table></div>
    </section>

    <article className="panel"><h2>Global SHAP importance</h2><p>Average absolute effect on the score across 32 sampled holdout transactions.</p>
      <ul className="contributions">{data.importance.map(row=><li key={row.feature}><span>{row.feature}</span><b>{number(row.importance*100)} points</b></li>)}</ul>
    </article>
    <article className="panel"><h2>What these results measure</h2><p>PaySim simulates account takeover and cash-out patterns. The full-balance rule below the charts shows how well a simple check can pick up those patterns. The results are for synthetic transactions. Performance on real payments remains unevaluated.</p></article>
  </>}</>
}
