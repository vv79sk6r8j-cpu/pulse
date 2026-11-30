import { revisionText } from "../scales/revision-text";
import { UnitFieldFrame, UnitSuffix, numericInputStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const ibwMeta={
 anthropometryValidationSource:"Soh et al., doi:10.1136/jech-2025-225333; provisional research anthropometry bounds, not ICU-specific; pending source and clinical review",validation:{height:{required:true,min:152.4,warnMax:228.6},childHeight:{required:true,min:Number.MIN_VALUE,max:152}},
 category: revisionText("category", "КЛИНИЧЕСКИЙ КАЛЬКУЛЯТОР"),
 title: revisionText("title", "Идеальная масса тела (IBW)"),
 subtitle: revisionText("subtitle", "Devine · Robinson · детская формула"),
 shortTitle: revisionText("shortTitle", "IBW"),
 cardTitle: revisionText("cardTitle", "Возраст, метод и рост"),
 instruction: revisionText("instruction", "Выберите возрастную группу и метод расчёта."),
 catalogDescription: revisionText("catalogDescription", "Идеальная масса тела у взрослых и детей"),
 disclaimer: revisionText("disclaimer", "IBW по Devine не равна прогнозируемой массе тела (PBW) для расчёта дыхательного объёма при ИВЛ. Формула Devine исходно предложена для взрослых; при росте ниже 152,4 см её применение ограничено. Детская формула по росту до 152 см добавлена для тестирования; источник и клиническая применимость требуют валидации. Результат не заменяет клиническую оценку."),
 sourceLabel: revisionText("sourceLabel", "Devine BJ. Gentamicin therapy. Drug Intell Clin Pharm. 1974;8:650–655."),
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
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все инструменты")}</button><div className="page-heading"><span className="overline">{ibwMeta.category}</span><h1>{ibwMeta.title}</h1><p className="muted">{ibwMeta.subtitle}</p></div>
 <section className="calculator">
 <p className="disclaimer">{ibwMeta.instruction}</p><div className="gcsgrid"><label><span>{revisionText("uiText1", "Возраст")}</span><select value={child?"child":"adult"} onChange={e=>{setChild(e.target.value==="child");setHeight("");setSex("");setAttempted(false);setCopied(false);}}><option value="adult">{revisionText("uiText2", "Взрослые")}</option><option value="child">{revisionText("uiText3", "Дети")}</option></select></label>{!child&&<label><span>{revisionText("uiText4", "Пол")}</span><select aria-invalid={attempted&&!sex} style={attempted&&!sex?{borderColor:"#dc2626"}:undefined} value={sex} onChange={e=>{setSex(e.target.value as typeof sex);setCopied(false);}}><option value="">{revisionText("placeholder", "Выберите")}</option><option value="male">{revisionText("uiText5", "Мужской")}</option><option value="female">{revisionText("uiText6", "Женский")}</option></select><FieldFeedback issue={attempted&&!sex?{kind:"error",message:revisionText("displayText1", "Выберите пол.")}:undefined}/></label>}{!child&&<label><span>{revisionText("uiText7", "Метод")}</span><select value={method} onChange={e=>{setMethod(e.target.value as typeof method);setCopied(false);}}><option>Devine</option><option>Robinson</option></select></label>}<label><span>{revisionText("uiText8", "Рост")}</span><UnitFieldFrame issue={validateNumeric(height,heightRule,attempted)}><input style={numericInputStyle} type="text" min={heightRule.min} step="0.1" inputMode="decimal" value={height} onChange={e=>{setHeight(e.target.value);setCopied(false);}} placeholder={child?"Например, 120":"Например, 175"}/><UnitSuffix>{revisionText("uiText9", "см")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={validateNumeric(height,heightRule,attempted)}/></label></div>
 {height!==""&&child&&h>152&&<p role="alert" className="copy-error">{revisionText("uiText10", "Для детской формулы рост не должен превышать 152 см.")}</p>}
 {note&&<><div className="result"><span>{revisionText("resultLabel", "Результат")}</span><strong>{note}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button></>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button>
 <button type="button" className="back reset-fields" onClick={()=>{setAttempted(false);setHeight("");setSex("");setCopied(false);setError(false);}}>{revisionText("resetLabel", "Сбросить поля")}</button>
 {error&&<p role="alert" className="copy-error">{revisionText("uiText11", "Не удалось скопировать результат.")}</p>}
 <p className="disclaimer">{ibwMeta.disclaimer}</p><p className="disclaimer">{revisionText("uiText12", "Источник:")} <a href={ibwMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{ibwMeta.sourceLabel}</a>.</p></section></>;
}
