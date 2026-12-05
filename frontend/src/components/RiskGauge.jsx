import React from 'react'
import {number} from '../services/api'
export default function RiskGauge({score,risk}) {
  return <div className={'gauge '+risk} tabIndex="0" title={'Model risk score: '+number(score*100)+' out of 100'}>
    <svg viewBox="0 0 180 105" aria-hidden="true"><path d="M16 90a74 74 0 0 1 148 0" pathLength="100" className="track"/><path d="M16 90a74 74 0 0 1 148 0" pathLength="100" strokeDasharray={Math.max(0,score*100)+' 100'} className="arc"/></svg>
    <strong>{number(score*100)}<small> / 100</small></strong>
  </div>
}
