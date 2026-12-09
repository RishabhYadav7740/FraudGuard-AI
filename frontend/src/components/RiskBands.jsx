import React from 'react'
import {riskPoints} from '../services/api'

export default function RiskBands({policy, format = riskPoints}) {
  if (!policy) return null
  const {medium_starts: medium, high_starts: high} = policy
  return <ul className="risk-bands" aria-label="Risk score boundaries">
    <li className="badge low">Low &lt; {format(medium)}</li>
    <li className="badge medium">Medium {format(medium)} to &lt; {format(high)}</li>
    <li className="badge high">High ≥ {format(high)}</li>
  </ul>
}