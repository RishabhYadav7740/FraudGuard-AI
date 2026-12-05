import React from 'react'
export default function StatCard({title,value,detail,icon:Icon}) {
  return <article className="panel stat"><div>{title}{Icon && <Icon size={18}/>}</div><strong>{value}</strong>{detail && <small>{detail}</small>}</article>
}
