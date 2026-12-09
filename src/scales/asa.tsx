import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const asaText = (key: keyof typeof catalog.ASA): string => revisionText(key, catalog.ASA[key]);
import {FieldFeedback} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const asaMeta={
 validation:{physicalStatus:{required:true},emergency:{excludedClasses:["VI"] as readonly string[]}},
 category: asaText("category"),
 title: asaText("title"),
 subtitle: asaText("subtitle"),
 shortTitle: asaText("shortTitle"),
 cardTitle: asaText("cardTitle"),
 instruction: asaText("instruction"),
 catalogDescription: asaText("catalogDescription"),
 disclaimer: asaText("disclaimer"),
 sourceLabel: asaText("sourceLabel"),
 sourceUrl:"https://www.asahq.org/standards-and-practice-parameters/statement-on-asa-physical-status-classification-system"
} as const;

type Population="adult"|"child"|"pregnant";
const populations=[["adult",asaText("population.adult")],["child",asaText("population.child")],["pregnant",asaText("population.pregnant")]] as const;
const classes=[
 {value:"I",title:asaText("class.I.title"),detail:asaText("class.I.detail"),examples:{"adult":asaText("class.I.example.adult"),"child":asaText("class.I.example.child"),"pregnant":asaText("class.I.example.pregnant")}},
 {value:"II",title:asaText("class.II.title"),detail:asaText("class.II.detail"),examples:{"adult":asaText("class.II.example.adult"),"child":asaText("class.II.example.child"),"pregnant":asaText("class.II.example.pregnant")}},
 {value:"III",title:asaText("class.III.title"),detail:asaText("class.III.detail"),examples:{"adult":asaText("class.III.example.adult"),"child":asaText("class.III.example.child"),"pregnant":asaText("class.III.example.pregnant")}},
 {value:"IV",title:asaText("class.IV.title"),detail:asaText("class.IV.detail"),examples:{"adult":asaText("class.IV.example.adult"),"child":asaText("class.IV.example.child"),"pregnant":asaText("class.IV.example.pregnant")}},
 {value:"V",title:asaText("class.V.title"),detail:asaText("class.V.detail"),examples:{"adult":asaText("class.V.example.adult"),"child":asaText("class.V.example.child"),"pregnant":asaText("class.V.example.pregnant")}},
 {value:"VI",title:asaText("class.VI.title"),detail:asaText("class.VI.detail"),examples:{adult:"",child:"",pregnant:""}}
] as const;
export function formatAsa(value:string|null,emergency:boolean){const selected=classes.find(x=>x.value===value);return selected?`Класс ASA: ${value}${emergency&&!asaMeta.validation.emergency.excludedClasses.includes(value??'')?'E':''}`:'';}
export default function AsaTool({onBack}:{onBack:()=>void}){
 const [population,setPopulation]=useState<Population>("adult");
 const [attempted,setAttempted]=useState(false);
 const [value,setValue]=useState<string|null>(null),[emergency,setEmergency]=useState(false),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const result=formatAsa(value,emergency);
 const copy=async()=>{try{await navigator.clipboard.writeText(result);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {asaText("backLabel")}</button>
 <div className="page-heading"><span className="overline">{asaMeta.category}</span><h1>{asaMeta.title}</h1><p className="muted">{asaMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{asaMeta.shortTitle}</span><h2>{asaMeta.cardTitle}</h2></div><div className="score">{value??"—"}{emergency&&value?"E":""}</div></div>
 <p className="disclaimer">{asaMeta.instruction}</p>
 <div role="group" aria-label={asaText("populationLabel")} style={{display:"flex",flexWrap:"wrap",gap:8,marginTop:16}}>{populations.map(([id,label])=><button type="button" key={id} className={"scale-option "+(population===id?"active":"")} style={{flex:"1 1 120px",width:"auto",justifyContent:"center",textAlign:"center",padding:"10px 12px"}} aria-pressed={population===id} onClick={()=>{setPopulation(id);setValue(null);setEmergency(false);setAttempted(false);setCopied(false);setError(false);}}>{label}</button>)}</div>
 <div className="scale-options" style={attempted&&asaMeta.validation.physicalStatus.required&&!value?{outline:"1px solid #dc2626",borderRadius:8}:undefined}>{classes.filter(item=>population!=="pregnant"||(item.value!=="I"&&item.value!=="VI")).map(item=><button key={item.value} className={"scale-option "+(value===item.value?"active":"")} aria-pressed={value===item.value} onClick={()=>{setValue(item.value);if(asaMeta.validation.emergency.excludedClasses.includes(item.value))setEmergency(false);setCopied(false);}}><strong>{item.value}</strong><span><b>{item.title}</b><small>{item.detail}</small>{item.examples[population]&&<small><b>{asaText("uiText1")} </b>{item.examples[population]}</small>}</span></button>)}</div><FieldFeedback issue={attempted&&asaMeta.validation.physicalStatus.required&&!value?{kind:"error",message:asaText("displayText1")}:undefined}/>
 <label className="tool-check"><input type="checkbox" checked={emergency} disabled={asaMeta.validation.emergency.excludedClasses.includes(value??"")} onChange={e=>{setEmergency(asaMeta.validation.emergency.excludedClasses.includes(value??"")?false:e.target.checked);setCopied(false);}}/> <span><b>{asaText("uiText2")}</b> — задержка лечения существенно увеличивает угрозу жизни или части тела. {population!=="pregnant"&&"Для ASA VI суффикс E не применяется."}</span></label>
 {result&&<><div className="result"><span>{asaText("resultLabel")}</span><strong>{result}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?asaText("copiedLabel"):asaText("copyLabel")}</button></>}
 <button className="copy-button" onClick={()=>setAttempted(true)}>{asaText("calculateLabel")}</button>
 <button className="back reset-fields" onClick={()=>{setAttempted(false);setValue(null);setEmergency(false);setCopied(false);setError(false);}}>{asaText("resetLabel")}</button>{error&&<p role="alert" className="copy-error">{asaText("uiText3")}</p>}
 <p className="disclaimer">{asaMeta.disclaimer}</p><p className="disclaimer">{asaText("uiText4")} <a href={asaMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{asaMeta.sourceLabel}</a>.</p>
 </section></>;
}
