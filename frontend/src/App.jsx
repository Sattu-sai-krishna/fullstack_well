import React, { useState } from "react";
import "./App.css";

const api = import.meta.env.DEV ? (import.meta.env.VITE_API_URL || "http://localhost:8000") : "https://fullstack-well-1.onrender.com";
const fields = [
  ["hours_worked","Work","h / day",0,16,0.5],
  ["sleep_hours","Sleep","h / night",0,12,0.5],
  ["stress_level","Stress","/ 10",1,10,1],
  ["exercise_freq","Exercise","sessions / week",0,10,1],
  ["tasks_completed","Tasks","/ day",0,40,1]
];
const presets = [[8,7,5,3,12],[10,6,7,1,18],[7,8,4,4,10]];
const payload = values => Object.fromEntries(fields.map(([key],i)=>[key,values[i]]));
const signed = n => (n>0?"+":"")+n.toFixed(1);

export default function App(){
  const [pair,setPair]=useState(presets.slice(0,2));
  const [side,setSide]=useState(1);
  const [runs,setRuns]=useState([]);
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  const result=runs.find(r=>JSON.stringify(r.pair)===JSON.stringify(pair));
  function change(values){
    setError("");
    setPair(pair.map((v,i)=>i===side?values:v));
  }
  async function run(){
    if(pair.some(v=>v[0]+v[1]>24)) return setError("Work and sleep together must fit in 24 hours. Check both routines.");
    setBusy(true);
    setError("");
    try{
      const res=await fetch(api+"/api/compare",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({baseline:payload(pair[0]),scenario:payload(pair[1])}),signal:AbortSignal.timeout(100000)});
      if(!res.ok) throw Error();
      const data=await res.json();
      setRuns(old=>[{...data,pair},...old].slice(0,10));
    }catch{setError("The model is unavailable. Your inputs are still here. Try again shortly.")}
    finally{setBusy(false)}
  }
  function download(){
    const rows=[["run","routine",...fields.map(f=>f[0]),"score","cluster"]];
    runs.forEach((r,i)=>["baseline","scenario"].forEach((k,j)=>rows.push([i+1,k,...r.pair[j],r[k].score,r[k].group])));
    const link=document.createElement("a");
    link.href=URL.createObjectURL(new Blob([rows.map(r=>r.join(",")).join("\n")],{type:"text/csv"}));
    link.download="routine-comparisons.csv";link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  }
  return <main>
    <header><strong><span className="mark">◒</span> Routine Lab</strong><a href="https://github.com/Sattu-sai-krishna/fullstack_well">View source ↗</a></header>
    <div className="intro"><small>WORKLOAD SIMULATOR / ML DEMO</small>
    <h1>Compare two routines.</h1>
    <p>Change one habit at a time and see how the model responds. Use fictional examples only.</p></div>
    <div className="grid">
      <fieldset disabled={busy}>
        <div className="tabs">{["A · Baseline","B · Alternative"].map((t,i)=><button key={t} aria-pressed={side===i} onClick={()=>setSide(i)}>{t}</button>)}</div>
        <div className="presets">{["Typical","Busy","Lighter"].map((t,i)=><button key={t} onClick={()=>change(presets[i])}>{t}</button>)}</div>
        {fields.map(([key,name,unit,min,max,step],i)=><label key={key}>{name}<b>{pair[side][i]} <span>{unit}</span></b>
          <input aria-label={name} type="range" {...{min,max,step}} value={pair[side][i]} onChange={e=>change(pair[side].map((v,j)=>i===j?Number(e.target.value):v))}/>
        </label>)}
        <button className="run" onClick={run}>{busy?"Running model…":"Compare routines  →"}</button>
        {busy&&<p role="status">The first run can take a minute.</p>}{error&&<p role="alert">{error}</p>}
      </fieldset>
      <div className="results">
        <section className="output" aria-live="polite"><small>MODEL SCORE / 100</small>
        <h2>{result?signed(result.delta)+" points":"Ready to compare"}</h2>
        <p>{result?"Change from A to B":"Run both routines to see the predicted difference."}</p>
        {["baseline","scenario"].map((key,i)=><div className="bar" key={key}>
          {i?"B · Alternative":"A · Baseline"} {result&&<span> · Group {result[key].group}</span>}
          <b>{result?result[key].score.toFixed(1):"—"}</b><div><i style={{width:(result?.[key].score||0)+"%"}}/></div></div>)}
        </section>
        <section><h3>What changed?</h3>
        <table><thead><tr><th>Input</th><th>A</th><th>B</th><th>Change</th></tr></thead>
        <tbody>{fields.map(([key,name],i)=><tr key={key}><td>{name}</td><td>{pair[0][i]}</td><td>{pair[1][i]}</td><td>{signed(pair[1][i]-pair[0][i])}</td></tr>)}</tbody></table></section>
      </div>
    </div>
    {runs.length>0&&<section><h3>Recent comparisons</h3><p>Last ten runs in this tab. Refresh to clear. Select a run to restore both routines.</p>
    <div className="presets">{runs.map((r,i)=><button key={i} disabled={busy} onClick={()=>{setPair(r.pair);setError("")}}>#{i+1} · {signed(r.delta)} pts</button>)}<button onClick={download}>Export CSV ↓</button><button onClick={()=>setRuns([])}>Clear</button></div></section>}
    <details><summary>How the model works</summary><p>A random forest learns a simulated score from 4,000 synthetic examples. K-means groups similar input patterns into three clusters. Group numbers are labels, not rankings.</p>
    {result&&<><h3>Global feature importance</h3><p>Share of the forest’s total reduction in training impurity. These weights describe the model as a whole.</p>
    {fields.map(([key,name])=><div className="weight" key={key}>{name}<b>{(result.baseline.importance[key]*100).toFixed(1)}%</b></div>)}</>}</details>
    <footer>Educational simulation only. Scores do not measure real burnout or diagnose any condition. Compare sends both routines to the API without saving them in the database.</footer>
  </main>
}
