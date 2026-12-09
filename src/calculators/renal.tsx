import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const renalText = (key: keyof typeof catalog.Renal): string => revisionText(key, catalog.Renal[key]);
import { UnitFieldFrame, UnitSuffix, numericInputStyle, unitSelectStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const renalMeta={
 anthropometryValidationSource:"Soh et al., doi:10.1136/jech-2025-225333; provisional research anthropometry bounds, not ICU-specific; pending source and clinical review",validation:{age:{required:true,min:18,integer:true},creatinine:{required:true,min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},weight:{min:Number.MIN_VALUE,warnMin:24.9,warnMax:453.6}},
 validationSource:"SOFA-2 JAMA 2025 supplementary eTable 2 (joi250090supp2); research plausibility ranges, provisional nonblocking warnings",
 category: renalText("category"),
 title: renalText("title"),
 subtitle: renalText("subtitle"),
 shortTitle: renalText("shortTitle"),keywords:"скорость клубочковой фильтрации клиренс креатинина функция почек СКФ КК eGFR CrCl Cockcroft Gault Кокрофт Голт",
 cardTitle: renalText("cardTitle"),
 instruction: renalText("instruction"),
 catalogDescription: renalText("catalogDescription"),
 disclaimer: renalText("disclaimer"),
 sourceLabel: renalText("sourceLabel"),
 sourceUrl:"https://www.kidney.org/ckd-epi-creatinine-equation-2021"
} as const;
export function egfr2021(age:number,creatinineMgDl:number,sex:"male"|"female"):number{
 const k=sex==="female"?0.7:0.9,a=sex==="female"?-0.241:-0.302,x=creatinineMgDl/k;
 return 142*Math.pow(Math.min(x,1),a)*Math.pow(Math.max(x,1),-1.2)*Math.pow(0.9938,age)*(sex==="female"?1.012:1);
}
export function cockcroftGault(age:number,creatinineMgDl:number,weightKg:number,sex:"male"|"female"):number{
 return (140-age)*weightKg/(72*creatinineMgDl)*(sex==="female"?0.85:1);
}
export function egfrCategory(v:number){return v>=90?renalText("egfr.category.1"):v>=60?renalText("egfr.category.2"):v>=45?renalText("egfr.category.3"):v>=30?renalText("egfr.category.4"):v>=15?renalText("egfr.category.5"):renalText("egfr.category.6");}
export default function RenalTool({onBack}:{onBack:()=>void}){
 const [age,setAge]=useState(""),[creatinine,setCreatinine]=useState(""),[unit,setUnit]=useState<"umol"|"mgdl">("umol"),[weight,setWeight]=useState(""),[sex,setSex]=useState<"male"|"female"|"">(""),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const [attempted,setAttempted]=useState(false);
 const a=parseDecimal(age),c=parseDecimal(creatinine),w=parseDecimal(weight),scr=unit==="umol"?c/88.4:c;
 const base=sex!==""&&validateNumeric(age,renalMeta.validation.age,true)?.kind!=="error"&&validateNumeric(creatinine,renalMeta.validation.creatinine,true)?.kind!=="error"&&Number.isFinite(scr)&&scr>0;
 const ageIssue=validateNumeric(age,renalMeta.validation.age,attempted)??(attempted&&age.trim()&&!Number.isInteger(a)?{kind:"error" as const,message:renalText("displayText1")}:undefined);
 const creatIssue=validateNumeric(creatinine,{...renalMeta.validation.creatinine,factor:unit==='mgdl'?88.4:1},attempted);
 const weightIssue=validateNumeric(weight,renalMeta.validation.weight,attempted);
 const validWeight=weight!==""&&validateNumeric(weight,renalMeta.validation.weight,true)?.kind!=="error";
 const egfr=base?egfr2021(a,scr,sex as "male"|"female"):null;
 const crcl=base&&validWeight&&a<140?cockcroftGault(a,scr,w,sex as "male"|"female"):null;
 const note=egfr===null?"":`CKD-EPI 2021: ${egfr.toFixed(1)} мл/мин/1,73 м² (${egfrCategory(egfr)})${crcl===null?"":`; Cockcroft–Gault: ${crcl.toFixed(1)} мл/мин (масса ${w} кг)`}. Креатинин ${c} ${unit==="umol"?"мкмоль/л":"мг/дл"}, возраст ${a} лет; пол по формуле: ${sex==="male"?"мужской":"женский"}.`;
 const copy=async()=>{try{await navigator.clipboard.writeText(note);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {renalText("backLabel")}</button><div className="page-heading"><span className="overline">{renalMeta.category}</span><h1>{renalMeta.title}</h1><p className="muted">{renalMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{renalMeta.shortTitle}</span><h2>{renalMeta.cardTitle}</h2></div><div className="score">{egfr===null?"—":egfr.toFixed(1)}</div></div><p className="disclaimer">{renalMeta.instruction}</p>
 <div className="gcsgrid">
 <label><span>{renalText("uiText1")}</span><select aria-invalid={attempted&&!sex} style={attempted&&!sex?{borderColor:"#dc2626"}:undefined} value={sex} onChange={e=>{setSex(e.target.value as typeof sex);setCopied(false);}}><option value="">{renalText("placeholder")}</option><option value="male">{renalText("uiText2")}</option><option value="female">{renalText("uiText3")}</option></select><FieldFeedback issue={attempted&&!sex?{kind:"error",message:renalText("displayText2")}:undefined}/></label>
 <label><span>{renalText("uiText4")}</span><UnitFieldFrame issue={ageIssue}><input style={numericInputStyle} type="text" inputMode="decimal" min="18" step="1" value={age} onChange={e=>{setAge(e.target.value);setCopied(false);}} placeholder="Например, 65"/><UnitSuffix>{renalText("uiText5")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={ageIssue}/></label>
 <label><span>{renalText("uiText6")}</span><UnitFieldFrame issue={creatIssue}><input style={numericInputStyle} type="text" inputMode="decimal" min="0" step="any" value={creatinine} onChange={e=>{setCreatinine(e.target.value);setCopied(false);}} placeholder={unit==="umol"?"Например, 100":"Например, 1.1"}/><select aria-label="Единицы креатинина" style={unitSelectStyle} value={unit} onChange={e=>{setUnit(e.target.value as typeof unit);setCreatinine("");setCopied(false);}}><option value="umol">{renalText("uiText7")}</option><option value="mgdl">{renalText("uiText8")}</option></select></UnitFieldFrame><FieldFeedback issue={creatIssue}/></label>
 <label><span>{renalText("uiText9")}</span><UnitFieldFrame issue={weightIssue}><input style={numericInputStyle} type="text" inputMode="decimal" min="0" step="any" value={weight} onChange={e=>{setWeight(e.target.value);setCopied(false);}} placeholder="Например, 75"/><UnitSuffix>{renalText("uiText10")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={weightIssue}/></label>
 </div>
 {egfr!==null&&<><div className="result"><span>CKD-EPI 2021</span><strong>{egfr.toFixed(1)} мл/мин/1,73 м²</strong></div><div className="result"><span>Cockcroft–Gault</span><strong>{crcl===null?(a>=140?"Вне математической области Cockcroft–Gault":weight.trim()?"Проверьте массу тела":"Введите массу тела"):crcl.toFixed(1)+" мл/мин"}</strong></div><div className="interpretation"><span className="overline">{renalText("uiText11")}</span><p>{egfrCategory(egfr)}</p><p>Категория СКФ сама по себе не устанавливает диагноз ХБП; необходима оценка хронического характера изменений.</p></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?renalText("copiedLabel"):renalText("copyLabel")}</button></>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{renalText("calculateLabel")}</button>
 <button type="button" className="back reset-fields" onClick={()=>{setAttempted(false);setAge("");setCreatinine("");setWeight("");setSex("");setCopied(false);setError(false);}}>{renalText("resetLabel")}</button>
 {error&&<p role="alert" className="copy-error">{renalText("uiText12")}</p>}
 <p className="disclaimer">{renalMeta.disclaimer}</p><p className="disclaimer">{renalText("uiText13")} <a href={renalMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{renalMeta.sourceLabel}</a>.</p></section></>;
}
