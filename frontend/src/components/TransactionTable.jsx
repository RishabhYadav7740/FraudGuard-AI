import React from 'react'
import {number,riskPoints,time} from '../services/api'

export function Badge({risk}) {return <span className={'badge '+risk}>{risk}</span>}
export default function TransactionTable({rows=[], onSelect}) {
  if (!rows.length) return <p className="empty">No transactions match this view.</p>
  return <div className="table-scroll"><table><thead><tr>{['Transaction','Timestamp','Type','Amount','Source','Score','Risk'].map(label => <th key={label}>{label}</th>)}</tr></thead>
    <tbody>{rows.map(row => <tr key={row.id + ':' + row.timestamp}><td>{onSelect ? <button className="text-button" onClick={() => onSelect(row.id)}>#{row.id}</button> : '#'+row.id}</td><td>{time(row.timestamp)}</td><td>{row.type.replaceAll('_',' ')}</td><td>{number(row.amount)}</td><td>{row.source}</td><td>{riskPoints(row.score)}</td><td><Badge risk={row.risk}/></td></tr>)}</tbody></table></div>
}
