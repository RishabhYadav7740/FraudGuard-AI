import React from 'react'
import {number} from '../services/api'
export default function ConfusionMatrix({cells}) {
  return <article className="panel"><h2>Holdout confusion matrix</h2><table><thead><tr><th>Actual</th><th>Below alert cutoff</th><th>Alert created</th></tr></thead><tbody>
    {cells.map((row,index) => <tr key={index}><th>{index ? 'Fraud':'Legitimate'}</th>{row.map((value,i) => <td key={i}>{number(value)}</td>)}</tr>)}</tbody></table></article>
}
