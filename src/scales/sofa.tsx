import { revisionText } from "../scales/revision-text";
import catalog from "./sofa.texts.json";
const sofaText = (key: keyof typeof catalog): string => revisionText(key, catalog[key]);
import { UnitFieldFrame, UnitSuffix, numericInputStyle, unitSelectStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const sofaMeta={
 validation:{pao2:{required:true,min:Number.MIN_VALUE},fio2:{required:true,min:21,max:100},platelets:{required:true,min:0,warnMin:1,warnMax:999},bilirubin:{required:true,min:0,warnMin:1.7,warnMax:800},map:{required:false,min:0,warnMin:15,warnMax:199},gcs:{required:true,min:3,max:15,integer:true},creatinine:{required:false,min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},urine:{required:false,min:0}},
 validationSource:"SOFA-2 JAMA 2025 supplementary eTable 2 (joi250090supp2); research plausibility ranges, provisional nonblocking warnings",
 category: sofaText("category"),
 title: sofaText("title"),
 subtitle: sofaText("subtitle"),
 shortTitle: sofaText("shortTitle"),
 cardTitle: sofaText("cardTitle"),
 instruction: sofaText("instruction"),
 catalogDescription: sofaText("catalogDescription"),
 disclaimer: sofaText("disclaimer"),
 sourceLabel: sofaText("sourceLabel"),
 sourceUrl:"https://pubmed.ncbi.nlm.nih.gov/8844239/"
} as const;
type Values=Record<string,string>;
const inputs=[
 {id:"pao2",label:sofaText("field.pao2.label"),type:"number"},
 {id:"fio2",label:sofaText("field.fio2.label"),type:"number"},
 {id:"respSupport",label:sofaText("field.respSupport.label"),type:"select",options:[["no",sofaText("option.no")],["yes",sofaText("option.yes")]]},
 {id:"platelets",label:sofaText("field.platelets.label"),type:"number"},
 {id:"bilirubin",label:sofaText("field.bilirubin.label"),type:"number"},
 {id:"map",label:sofaText("field.map.label"),type:"number"},
 {id:"pressor",label:sofaText("field.pressor.label"),type:"select",options:[["none",sofaText("option.none")],["dobutamine",sofaText("option.dobutamine")],["dopamine_low",sofaText("option.dopamine_low")],["dopamine_mid",sofaText("option.dopamine_mid")],["dopamine_high",sofaText("option.dopamine_high")],["ne_low",sofaText("option.ne_low")],["ne_high",sofaText("option.ne_high")]]},
 {id:"gcs",label:sofaText("field.gcs.label"),type:"number"},
 {id:"creatinine",label:sofaText("field.creatinine.label"),type:"number"},
 {id:"urine",label:sofaText("field.urine.label"),type:"number"}
] as const;
const requiredFor=(id:string,v:Values)=>id==="map"?v.pressor==="none":id==="creatinine"?!v.urine?.trim():id==="urine"?!v.creatinine?.trim():true;
const numeric=(v:string)=>v.trim()===""?null:parseDecimal(v);
export function oxygenationIndex(v:Values,units:Values={}):number|null{
 if(validateNumeric(v.pao2??"",sofaMeta.validation.pao2,true)?.kind==="error"||validateNumeric(v.fio2??"",sofaMeta.validation.fio2,true)?.kind==="error")return null;
 const pa=numeric(v.pao2??"")!,fi=numeric(v.fio2??"")!;
 const pf=pa*(units.pao2==="alt"?7.50062:1)*100/fi;
 return Number.isFinite(pf)?pf:null;
}
export function calculateSofa(v:Values,units:Values={}):number[]|null{
 const pf=oxygenationIndex(v,units),pl=numeric(v.platelets??""),bil=numeric(v.bilirubin??""),map=numeric(v.map??""),gcs=numeric(v.gcs??""),cr=numeric(v.creatinine??""),ur=numeric(v.urine??"");
 if(pf===null||Object.entries(sofaMeta.validation).some(([id,rule])=>validateNumeric(v[id]??'',{...rule,required:requiredFor(id,v)},true)?.kind==='error')||!inputs.find(f=>f.id==='respSupport')?.options?.some(o=>o[0]===v.respSupport)||!inputs.find(f=>f.id==='pressor')?.options?.some(o=>o[0]===v.pressor))return null;
 const respiratory=pf!<100&&v.respSupport==="yes"?4:pf!<200&&v.respSupport==="yes"?3:pf!<300?2:pf!<400?1:0;
 const coag=pl!<20?4:pl!<50?3:pl!<100?2:pl!<150?1:0;
 const liver=units.bilirubin==='alt'?(bil!>=12?4:bil!>=6?3:bil!>=2?2:bil!>=1.2?1:0):(bil!>204?4:bil!>=102?3:bil!>=33?2:bil!>=20?1:0);
 const cv=v.pressor==="ne_high"||v.pressor==="dopamine_high"?4:v.pressor==="ne_low"||v.pressor==="dopamine_mid"?3:v.pressor==="dobutamine"||v.pressor==="dopamine_low"?2:map!<70?1:0;
 const neuro=gcs!<6?4:gcs!<10?3:gcs!<13?2:gcs!<15?1:0;
 const renalCr=cr===null?null:units.creatinine==='alt'?(cr!>=5?4:cr!>=3.5?3:cr!>=2?2:cr!>=1.2?1:0):(cr!>440?4:cr!>=300?3:cr!>=171?2:cr!>=110?1:0);
 const renalUr=ur===null?null:ur<200?4:ur<500?3:0;
 if(renalCr===null&&renalUr===null)return null;
 const renal=Math.max(renalCr??-1,renalUr??-1);
 return [respiratory,coag,liver,cv,neuro,renal];
}
export default function SofaTool({onBack}:{onBack:()=>void}){
 const [values,setValues]=useState<Values>({}),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const [attempted,setAttempted]=useState(false);
 const issueFor=(id:string,type:string):FieldIssue|undefined=>{const raw=values[id]??'';if(type==='select')return attempted&&!raw?{kind:'error',message:sofaText("requiredSelection")}:undefined;const issue=validateNumeric(raw,{...sofaMeta.validation[id as keyof typeof sofaMeta.validation],required:requiredFor(id,values),factor:units[id]==='alt'?(id==='map'||id==='pao2'?7.50062:id==='bilirubin'?17.1:88.4):1},attempted);return issue;};
 const [units,setUnits]=useState<Values>({});
 const normalized={...values};
 for(const [id,factor] of Object.entries({map:7.50062})){if(units[id]==="alt"&&values[id]?.trim())normalized[id]=String(parseDecimal(values[id])*factor);}
 const pf=oxygenationIndex(values,units);
 const scores=calculateSofa(normalized,units),total=scores?.reduce((a,b)=>a+b,0)??null;
 const note=total===null?"":`SOFA: ${total}/24 ${total%100>=11&&total%100<=14?"баллов":total%10===1?"балл":total%10>=2&&total%10<=4?"балла":"баллов"} (PaO₂/FiO₂ ${pf?.toFixed(1)} мм рт. ст.; дыхание ${scores![0]}, коагуляция ${scores![1]}, печень ${scores![2]}, ССС ${scores![3]}, ЦНС ${scores![4]}, почки ${scores![5]}).${!values.creatinine?.trim()||!values.urine?.trim()?" Почечный компонент по одному показателю; возможна недооценка.":""}`;
 const copy=async()=>{try{await navigator.clipboard.writeText(note);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {sofaText("backLabel")}</button><div className="page-heading"><span className="overline">{sofaMeta.category}</span><h1>{sofaMeta.title}</h1><p className="muted">{sofaMeta.subtitle}</p></div><section className="calculator">
 <div className="calchead"><div><span className="overline">{sofaMeta.shortTitle}</span><h2>{sofaMeta.cardTitle}</h2></div><div className="score">{total??"—"}<small>/24</small></div></div><p className="disclaimer">{sofaMeta.instruction}</p>
 <div className="gcsgrid">{inputs.map(field=><label key={field.id}><span>{field.type==="number"?field.label.split(",")[0]:field.label}</span>{field.type==="select"?<select aria-invalid={issueFor(field.id,field.type)?.kind==="error"} style={issueFor(field.id,field.type)?{borderColor:"#dc2626"}:undefined} value={values[field.id]??""} onChange={e=>{setValues(prev=>({...prev,[field.id]:e.target.value}));setCopied(false);}}><option value="">{sofaText("placeholder")}</option>{field.options?.map(([id,label])=><option key={id} value={id}>{label}</option>)}</select>:<UnitFieldFrame issue={issueFor(field.id,field.type)}><input aria-invalid={issueFor(field.id,field.type)?.kind==="error"} type="text" style={numericInputStyle} min="0" step="any" inputMode="decimal" value={values[field.id]??""} onChange={e=>{setValues(prev=>({...prev,[field.id]:e.target.value}));setCopied(false);}} placeholder={sofaText("numericPlaceholder")}/>{["pao2","map","bilirubin","creatinine"].includes(field.id)?<select aria-label={field.label+" — единицы"} style={unitSelectStyle} value={units[field.id]??"base"} onChange={e=>{setUnits(p=>({...p,[field.id]:e.target.value}));setValues(p=>({...p,[field.id]:""}));setCopied(false);}}><option value="base">{field.id==="pao2"||field.id==="map"?"мм рт. ст.":"мкмоль/л"}</option><option value="alt">{field.id==="pao2"||field.id==="map"?"кПа":"мг/дл"}</option></select>:<UnitSuffix>{field.id==="fio2"?"%":field.id==="platelets"?"×10⁹/л":field.id==="gcs"?"баллы":"мл"}</UnitSuffix>}</UnitFieldFrame>}<FieldFeedback issue={issueFor(field.id,field.type)}/></label>)}</div>
 {pf!==null&&<p className="muted">{sofaText("field.pf.label")}: {pf.toFixed(1)}</p>}
 <p className="muted">{sofaText("renalInstruction")}</p>
 {scores&&(!values.creatinine?.trim()||!values.urine?.trim())&&<p role="status" className="disclaimer">{sofaText("renalWarning")}</p>}
 {scores&&<><div className="result"><span>{sofaText("resultLabel")}</span><strong>{note}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?sofaText("copiedLabel"):sofaText("copyLabel")}</button></>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{sofaText("calculateLabel")}</button><button type="button" className="back reset-fields" onClick={()=>{setAttempted(false);setValues({});setUnits({});setCopied(false);setError(false);}}>{sofaText("resetLabel")}</button>
 {error&&<p role="alert" className="copy-error">{sofaText("uiText1")}</p>}
 <p className="disclaimer">{sofaMeta.disclaimer}</p><p className="disclaimer">{sofaText("uiText2")} <a href={sofaMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{sofaMeta.sourceLabel}</a>.</p></section></>;
}
