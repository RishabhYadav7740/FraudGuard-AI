import React from 'react'
import {riskPoints} from '../services/api'

export default function RiskBands({policy}) {
  if (!policy) return null
  const {medium_starts: medium, high_starts: high} = policy
  return <ul className="risk-bands" aria-label="Risk score boundaries">
    <li className="badge low">Low &lt; {riskPoints(medium)}</li>
    <li className="badge medium">Medium {riskPoints(medium)} to &lt; {riskPoints(high)}</li>
    <li className="badge high">High ≥ {riskPoints(high)}</li>
  </ul>
}