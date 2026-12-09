import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const ibwText = (key: keyof typeof catalog.IBW): string => revisionText(key, catalog.IBW[key]);
import { UnitFieldFrame, UnitSuffix, numericInputStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const ibwMeta={
 anthropometryValidationSource:"Soh et al., doi:10.1136/jech-2025-225333; provisional research anthropometry bounds, not ICU-specific; pending source and clinical review",validation:{height:{required:true,min:152.4,warnMax:228.6},childHeight:{required:true,min:Number.MIN_VALUE,max:152}},
 category: ibwText("category"),
 title: ibwText("title"),
 subtitle: ibwText("subtitle"),
 shortTitle: ibwText("shortTitle"),
 cardTitle: ibwText("cardTitle"),
 instruction: ibwText("instruction"),
 catalogDescription: ibwText("catalogDescription"),
 disclaimer: ibwText("disclaimer"),
 sourceLabel: ibwText("sourceLabel"),
 sourceUrl:"https://pubmed.ncbi.nlm.nih.gov/?term=Devine+1974+gentamicin+therapy+ideal+body+weight"
} as const;

export function devineIBW(heightCm:number,sex:"male"|"female"):number{
 return (sex==="male"?50:45.5)+2.3*((heightCm-152.4)/2.54);
}
export function robinsonIBW(heightCm:number,sex:"male"|"female"){return (sex==="male"?52:49)+(sex==="male"?1.9:1.7)*(heightCm-152.4)/2.54;}
export function childIBW(heightCm:number){return heightCm*heightCm*1.65/1000;}
export default function IbwTool({onBack}:{onBack:()=>void}){
 const [height,setHeight]=useState(""),[sex,setSex]=useState<"male"|"female"| "">(""),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const [attempted,setAttempted]=useState(false);
 const [child,setChild]=useState(false),[method,setMethod]=useState<"Devine"|"Robinson">("Devine");
 const heightRule=child?ibwMeta.validation.childHeight:ibwMeta.validation.height;
 const h=parseDecimal(height),valid=validateNumeric(height,heightRule,true)?.kind!=="error"&&(child?h<=152&&h>0:sex!=="");
 const result=valid?(child?childIBW(h):method==="Devine"?devineIBW(h,sex as "male"|"female"):robinsonIBW(h,sex as "male"|"female")):null;
 const note=result===null?"":`Идеальная масса тела (${child?"детская формула":method}): ${result.toFixed(1)} кг.`;
 const copy=async()=>{try{await navigator.clipboard.writeText(note);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {ibwText("backLabel")}</button><div className="page-heading"><span className="overline">{ibwMeta.category}</span><h1>{ibwMeta.title}</h1><p className="muted">{ibwMeta.subtitle}</p></div>
 <section className="calculator">
 <p className="disclaimer">{ibwMeta.instruction}</p><div className="gcsgrid"><label><span>{ibwText("uiText1")}</span><select value={child?"child":"adult"} onChange={e=>{setChild(e.target.value==="child");setHeight("");setSex("");setAttempted(false);setCopied(false);}}><option value="adult">{ibwText("uiText2")}</option><option value="child">{ibwText("uiText3")}</option></select></label>{!child&&<label><span>{ibwText("uiText4")}</span><select aria-invalid={attempted&&!sex} style={attempted&&!sex?{borderColor:"#dc2626"}:undefined} value={sex} onChange={e=>{setSex(e.target.value as typeof sex);setCopied(false);}}><option value="">{ibwText("placeholder")}</option><option value="male">{ibwText("uiText5")}</option><option value="female">{ibwText("uiText6")}</option></select><FieldFeedback issue={attempted&&!sex?{kind:"error",message:ibwText("displayText1")}:undefined}/></label>}{!child&&<label><span>{ibwText("uiText7")}</span><select value={method} onChange={e=>{setMethod(e.target.value as typeof method);setCopied(false);}}><option>Devine</option><option>Robinson</option></select></label>}<label><span>{ibwText("uiText8")}</span><UnitFieldFrame issue={validateNumeric(height,heightRule,attempted)}><input style={numericInputStyle} type="text" min={heightRule.min} step="0.1" inputMode="decimal" value={height} onChange={e=>{setHeight(e.target.value);setCopied(false);}} placeholder={child?"Например, 120":"Например, 175"}/><UnitSuffix>{ibwText("uiText9")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={validateNumeric(height,heightRule,attempted)}/></label></div>
 {height!==""&&child&&h>152&&<p role="alert" className="copy-error">{ibwText("uiText10")}</p>}
 {note&&<><div className="result"><span>{ibwText("resultLabel")}</span><strong>{note}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?ibwText("copiedLabel"):ibwText("copyLabel")}</button></>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{ibwText("calculateLabel")}</button>
 <button type="button" className="back reset-fields" onClick={()=>{setAttempted(false);setHeight("");setSex("");setCopied(false);setError(false);}}>{ibwText("resetLabel")}</button>
 {error&&<p role="alert" className="copy-error">{ibwText("uiText11")}</p>}
 <p className="disclaimer">{ibwMeta.disclaimer}</p><p className="disclaimer">{ibwText("uiText12")} <a href={ibwMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{ibwMeta.sourceLabel}</a>.</p></section></>;
}
