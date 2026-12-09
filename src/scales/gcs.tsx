import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const gcsText = (key: keyof typeof catalog.GCS): string => revisionText(key, catalog.GCS[key]);
import {FieldFeedback} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const gcsMeta = {
 validation:{components:{required:true,allowNotTestable:true}},
 category: gcsText("category"),
 title: gcsText("title"),
 subtitle: gcsText("subtitle"),
 shortTitle: gcsText("shortTitle"),
 cardTitle: gcsText("cardTitle"),
 catalogDescription: gcsText("catalogDescription"),
 instruction: gcsText("instruction"),
 disclaimer: gcsText("disclaimer"),
 sourceLabel: gcsText("sourceLabel"),
 sourceUrl: "https://www.glasgowcomascale.org/gcs-aid/"
} as const;

const gcs=[
 {name:gcsText("displayText1"),values:[[gcsText("displayText5"),4],[gcsText("displayText6"),3],[gcsText("displayText7"),2],[gcsText("displayText8"),1]]},
 {name:gcsText("displayText2"),values:[[gcsText("displayText9"),5],[gcsText("displayText10"),4],[gcsText("displayText11"),3],[gcsText("displayText12"),2],[gcsText("displayText13"),1]]},
 {name:gcsText("displayText3"),values:[[gcsText("displayText14"),6],[gcsText("displayText15"),5],[gcsText("displayText16"),4],[gcsText("displayText17"),3],[gcsText("displayText18"),2],[gcsText("displayText19"),1]]}
] as const;
export function interpretation(total:number){return total===15?gcsText("displayText20"):total>=13?gcsText("displayText21"):total>=10?gcsText("displayText22"):total>=8?gcsText("displayText23"):total>=6?gcsText("displayText24"):total>=4?gcsText("displayText25"):gcsText("displayText26");}
export function calculateGcs(scores:string[]){return scores.length===gcs.length&&gcs.every((d,i)=>d.values.some(([,v])=>String(v)===scores[i]))?scores.reduce((a,b)=>a+Number(b),0):null;}
export default function GcsTool({onBack}:{onBack:()=>void}){
 const [attempted,setAttempted]=useState(false);
 const [scores,setScores]=useState<string[]>(["","",""]);
 const [copied,setCopied]=useState(false);
 const [copyError,setCopyError]=useState(false);
 const total=calculateGcs(scores);
 const result="По шкале комы Глазго (GCS): E"+(scores[0]||"—")+"V"+(scores[1]||"—")+"M"+(scores[2]||"—")+(total===null?"; сумма не определяется.":", "+total+" "+(total===3||total===4?"балла":"баллов")+" — "+interpretation(total));
 const copyResult=async()=>{const text=result;try{await navigator.clipboard.writeText(text);setCopied(true);setCopyError(false);}catch{setCopyError(true);setCopied(false);}};
 return      <>
      <div className="page-heading"><span className="overline">{gcsMeta.category}</span><h1>{gcsMeta.title}</h1><p className="muted">{gcsMeta.subtitle}</p></div>
      <button className="back" onClick={onBack}><ArrowLeft size={17}/> {gcsText("backLabel")}</button>
      <section className="calculator"><div className="calchead"><div><span className="overline">GLASGOW COMA SCALE</span><h2>{gcsMeta.cardTitle}</h2></div><div className="score">{total??"—"}<small>/15</small></div></div>
       <p className="disclaimer">{gcsMeta.instruction}</p><div className="gcsgrid">{gcs.map((category,i)=><label key={category.name}><span>{category.name}</span><select aria-invalid={attempted&&gcsMeta.validation.components.required&&!scores[i]} style={attempted&&gcsMeta.validation.components.required&&!scores[i]?{borderColor:"#dc2626"}:undefined} value={scores[i]} onChange={e=>{setScores(prev=>prev.map((v,j)=>i===j?e.target.value:v));setCopied(false);setCopyError(false);}}><option value="">{gcsText("placeholder")}</option>{gcsMeta.validation.components.allowNotTestable&&<option value="NT">{gcsText("uiText1")}</option>}{category.values.map(([name,value])=><option key={value} value={value}>{value} — {name}</option>)}</select><FieldFeedback issue={attempted&&gcsMeta.validation.components.required&&!scores[i]?{kind:"error",message:gcsText("displayText4")}:undefined}/></label>)}</div>
       <div className="result"><span>{gcsText("resultLabel")}</span><strong>{result}</strong></div>

       <button className="copy-button" disabled={!scores.every(Boolean)} onClick={copyResult}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?gcsText("copiedLabel"):gcsText("copyLabel")}</button>
       <button className="copy-button" onClick={()=>setAttempted(true)}>{gcsText("calculateLabel")}</button>
 <button className="back reset-fields" onClick={()=>{setAttempted(false);setScores(["","",""]);setCopied(false);setCopyError(false);}}>{gcsText("resetLabel")}</button>{copyError&&<p role="alert" className="copy-error">{gcsText("uiText2")}</p>}
       <p className="disclaimer">{gcsMeta.disclaimer}</p>
       <p className="disclaimer">{gcsText("uiText3")} <a href={gcsMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{gcsMeta.sourceLabel}</a></p>
      </section>
     </>;
}
