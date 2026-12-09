import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const fourText = (key: keyof typeof catalog.FOUR): string => revisionText(key, catalog.FOUR[key]);
import {FieldFeedback} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const fourMeta={
 validation:{components:{required:true,allowNotTestable:true}},
 category: fourText("category"),
 title: fourText("title"),
 subtitle: fourText("subtitle"),
 shortTitle: fourText("shortTitle"),
 cardTitle: fourText("cardTitle"),
 instruction: fourText("instruction"),
 catalogDescription: fourText("catalogDescription"),
 disclaimer: fourText("disclaimer"),
 sourceLabel: fourText("sourceLabel"),
 sourceUrl:"https://pubmed.ncbi.nlm.nih.gov/16178024/"
} as const;

const domains=[
 {id:"E",title:fourText("domain.E.title"),options:[
  [4,fourText("domain.E.score4")],
  [3,fourText("domain.E.score3")],
  [2,fourText("domain.E.score2")],
  [1,fourText("domain.E.score1")],
  [0,fourText("domain.E.score0")]
 ]},
 {id:"M",title:fourText("domain.M.title"),options:[
  [4,fourText("domain.M.score4")],
  [3,fourText("domain.M.score3")],
  [2,fourText("domain.M.score2")],
  [1,fourText("domain.M.score1")],
  [0,fourText("domain.M.score0")]
 ]},
 {id:"B",title:fourText("domain.B.title"),options:[
  [4,fourText("domain.B.score4")],
  [3,fourText("domain.B.score3")],
  [2,fourText("domain.B.score2")],
  [1,fourText("domain.B.score1")],
  [0,fourText("domain.B.score0")]
 ]},
 {id:"R",title:fourText("domain.R.title"),options:[
  [4,fourText("domain.R.score4")],
  [3,fourText("domain.R.score3")],
  [2,fourText("domain.R.score2")],
  [1,fourText("domain.R.score1")],
  [0,fourText("domain.R.score0")]
 ]}
] as const;
export function calculateFour(scores:Record<string,number|"NT">){return domains.every(d=>d.options.some(([score])=>score===scores[d.id]))?domains.reduce((n,d)=>n+Number(scores[d.id]),0):null;}
export default function FourTool({onBack}:{onBack:()=>void}){
 const [attempted,setAttempted]=useState(false);
 const [scores,setScores]=useState<Record<string,number|"NT">>({}),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const total=calculateFour(scores);
 const result=domains.every(d=>scores[d.id]!==undefined)?`FOUR: E${scores.E} M${scores.M} B${scores.B} R${scores.R}${total===null?"; сумма не определяется.":` = ${total}/16 баллов.`}`:"";
 const copy=async()=>{try{await navigator.clipboard.writeText(result);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {fourText("backLabel")}</button>
 <div className="page-heading"><span className="overline">{fourMeta.category}</span><h1>{fourMeta.title}</h1><p className="muted">{fourMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{fourMeta.shortTitle}</span><h2>{fourMeta.cardTitle}</h2></div><div className="score">{total??"—"}<small>/16</small></div></div>
 <p className="disclaimer">{fourMeta.instruction}</p>
 <div className="gcsgrid four-fields">{domains.map(d=><label key={d.id}><span>{d.title}</span><select value={scores[d.id]??""} aria-invalid={attempted&&scores[d.id]===undefined} style={attempted&&scores[d.id]===undefined?{borderColor:"#dc2626"}:undefined} onChange={e=>{const raw=e.target.value;setScores(prev=>{const next={...prev};if(raw==="")delete next[d.id];else next[d.id]=raw==="NT"?"NT":Number(raw);return next;});setCopied(false);setError(false);}}><option value="">{fourText("placeholder")}</option>{d.options.map(([score,label])=><option key={score} value={score}>{score} — {label}</option>)}<option value="NT">{fourText("notTestableLabel")}</option></select><FieldFeedback issue={attempted&&scores[d.id]===undefined?{kind:"error",message:fourText("displayText1")}:undefined}/></label>)}</div>
 {result&&<><div className="result"><span>{fourText("resultLabel")}</span><strong>{result}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?fourText("copiedLabel"):fourText("copyLabel")}</button></>}
 <button className="copy-button" onClick={()=>setAttempted(true)}>{fourText("calculateLabel")}</button>
 <button className="back reset-fields" onClick={()=>{setAttempted(false);setScores({});setCopied(false);setError(false);}}>{fourText("resetLabel")}</button>{error&&<p role="alert" className="copy-error">{fourText("uiText1")}</p>}
 <p className="disclaimer">{fourMeta.disclaimer}</p><p className="disclaimer">{fourText("uiText2")} <a href={fourMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{fourMeta.sourceLabel}</a>.</p>
 </section></>;
}
