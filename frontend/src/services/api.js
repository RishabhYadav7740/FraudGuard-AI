import axios from 'axios'
import {useCallback, useEffect, useState} from 'react'

export const api = axios.create({baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000', timeout: 120000})
export const number = value => new Intl.NumberFormat('en', {maximumFractionDigits: 2}).format(value)
export const percent = value => number(value * 100) + '%'
export const riskPoints = value => {
  const points = value * 100
  return points > 0 && points < 0.1
    ? new Intl.NumberFormat('en', {maximumSignificantDigits: 3}).format(points)
    : new Intl.NumberFormat('en', {maximumFractionDigits: 3}).format(points)
}
export const time = value => new Date(value).toLocaleString()

export function errorText(error) {
  const detail = error.response?.data?.detail
  return typeof detail === 'string' ? detail : Array.isArray(detail) ? detail.map(item => item.msg).join('. ') : error.message
}

export function useData(path, params = {}) {
  const serialized = JSON.stringify(params)
  const [state, setState] = useState({loading: true})
  const [revision, setRevision] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    setState(previous => ({data: previous.data, updated: previous.updated, loading: true}))
    api.get(path, {params: JSON.parse(serialized), signal: controller.signal})
      .then(({data}) => setState({data, updated: new Date(), loading: false}))
      .catch(error => {
        if (!controller.signal.aborted) setState({loading: false, error: errorText(error)})
      })
    return () => controller.abort()
  }, [path, serialized, revision])
  return {...state, refresh: useCallback(() => setRevision(previous => previous + 1), [])}
}

export function download(rows, filename) {
  const fields = ['id','timestamp','type','amount','source','score','risk','flagged','model_version']
  const csv = [fields.join(','), ...rows.map(row => fields.map(field => '"' + String(row[field] ?? '').replaceAll('"','""') + '"').join(','))]
  const url = URL.createObjectURL(new Blob([csv.join('\r\n')], {type:'text/csv'}))
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export async function exportTransactions(filters) {
  const rows = []
  let offset = 0
  for (;;) {
    const {data} = await api.get('/transactions', {params:{...filters, offset, limit:250}})
    rows.push(...data.rows)
    offset += data.rows.length
    if (!data.rows.length || offset >= data.total) break
  }
  download(rows, 'fraudguard-transactions.csv')
}
