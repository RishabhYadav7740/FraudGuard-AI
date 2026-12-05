import React from 'react'
import {Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis} from 'recharts'

export default function FraudChart({title, data, x='name', series=[['value','Count','#426ef0']], line=false, numeric=false}) {
  const Chart = line ? LineChart : BarChart
  const Mark = line ? Line : Bar
  return <article className="panel"><h2>{title}</h2>{data.length ? <div className="chart"><ResponsiveContainer width="100%" height="100%">
    <Chart data={data} margin={{left:0,right:12,top:10,bottom:2}}>
      <CartesianGrid stroke="var(--rule)" vertical={false}/><XAxis type={numeric ? 'number' : 'category'} domain={numeric ? [0,1] : undefined} dataKey={x} tick={{fill:'var(--muted)',fontSize:11}}/>
      <YAxis width={45} domain={numeric ? [0,1] : undefined} tick={{fill:'var(--muted)',fontSize:11}}/><Tooltip contentStyle={{background:'var(--panel)',borderColor:'var(--rule)'}}/>
      {series.length>1 && <Legend/>}{series.map(([key,label,color]) => <Mark key={key} dataKey={key} name={label} fill={color} stroke={color} strokeWidth={line ? 2.5 : 0} dot={false} radius={[5,5,0,0]}/>)}
    </Chart></ResponsiveContainer></div> : <p className="empty">No data for this chart yet.</p>}</article>
}
