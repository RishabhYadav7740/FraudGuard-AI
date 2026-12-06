import React from 'react'
import {Link} from 'react-router-dom'
import {ArrowRight, ScanSearch, Workflow, ShieldCheck, BarChart3} from 'lucide-react'
export default function Home() {
  return <><section className="hero"><div className="hero-visual"><ShieldCheck size={156} strokeWidth={1}/></div><div className="hero-copy">
    <p className="eyebrow">FINANCIAL TRANSACTION RISK</p><h1>Mobile money fraud detection</h1>
    <p>Score a transaction, see what drove the result, and review flagged activity.</p>
    <div className="actions"><Link className="button primary" to="/dashboard">Open analytics <ArrowRight size={17}/></Link><Link className="button" to="/predict">Analyse a transaction</Link></div>
  </div></section>
  <div className="grid three">{[[ScanSearch,'Score transactions','Analyse one transaction or upload a CSV. The model evaluates information available before processing.'],[Workflow,'Review decisions','See which features raised or lowered the score and manage flagged transactions.'],[BarChart3,'Track operations','Explore stored activity, run a labeled simulation and inspect holdout model results.']].map(([Icon,title,description])=><article className="panel feature" key={title}><Icon size={24}/><h2>{title}</h2><p>{description}</p></article>)}</div>
  <article className="panel"><h2>Project data and results</h2><p>The dashboard uses simulated PaySim transactions. Model Performance shows how the Random Forest compares with three other models and two simple rules.</p><Link to="/model">Explore model performance <ArrowRight size={15}/></Link></article></>
}
