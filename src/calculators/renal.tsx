import { revisionText } from "../scales/revision-text";
import { UnitFieldFrame, UnitSuffix, numericInputStyle, unitSelectStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const renalMeta={
 anthropometryValidationSource:"Soh et al., doi:10.1136/jech-2025-225333; provisional research anthropometry bounds, not ICU-specific; pending source and clinical review",validation:{age:{required:true,min:18,integer:true},creatinine:{required:true,min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},weight:{min:Number.MIN_VALUE,warnMin:24.9,warnMax:453.6}},
 validationSource:"SOFA-2 JAMA 2025 supplementary eTable 2 (joi250090supp2); research plausibility ranges, provisional nonblocking warnings",
 category: revisionText("category", "КЛИНИЧЕСКИЙ КАЛЬКУЛЯТОР"),
 title: revisionText("title", "СКФ (CKD-EPI, Кокрофт-Голт)"),
 subtitle: revisionText("subtitle", "CKD-EPI 2021 · Cockcroft–Gault"),
 shortTitle: revisionText("shortTitle", "СКФ и КК"),keywords:"скорость клубочковой фильтрации клиренс креатинина функция почек СКФ КК eGFR CrCl Cockcroft Gault Кокрофт Голт",
 cardTitle: revisionText("cardTitle", "Креатинин, возраст и масса тела"),
 instruction: revisionText("instruction", "Введите возраст, сывороточный креатинин и пол в формуле; масса тела необходима только для Cockcroft–Gault. CKD-EPI 2021 рассчитывает eGFR, индексированную на 1,73 м²; Cockcroft–Gault оценивает клиренс креатинина в мл/мин."),
 catalogDescription: revisionText("catalogDescription", "eGFR CKD-EPI 2021 и клиренс креатинина Cockcroft–Gault"),
 disclaimer: revisionText("disclaimer", "Формулы предполагают относительно стабильный креатинин; при остром повреждении почек и быстро меняющемся креатинине оценки ненадёжны. CKD-EPI выражается в мл/мин/1,73 м², Cockcroft–Gault — в мл/мин; показатели не взаимозаменяемы. Cockcroft–Gault в данном калькуляторе использует фактическую массу тела; при ожирении, выраженном дефиците массы или отёках выбор расчётной массы требует отдельной клинической оценки. При выраженных изменениях мышечной массы оценки по креатинину могут быть неточными. Для дозирования лекарств руководствуйтесь инструкцией конкретного препарата; если требуется неиндексированная СКФ в мл/мин, учитывайте площадь поверхности тела (СКФ × ППТ / 1,73). Калькулятор не выполняет этот пересчёт автоматически."),
 sourceLabel: revisionText("sourceLabel", "NKF CKD-EPI 2021 creatinine equation; Cockcroft DW, Gault MH. Nephron. 1976."),
 sourceUrl:"https://www.kidney.org/ckd-epi-creatinine-equation-2021"
} as const;
export function egfr2021(age:number,creatinineMgDl:number,sex:"male"|"female"):number{
 const k=sex==="female"?0.7:0.9,a=sex==="female"?-0.241:-0.302,x=creatinineMgDl/k;
 return 142*Math.pow(Math.min(x,1),a)*Math.pow(Math.max(x,1),-1.2)*Math.pow(0.9938,age)*(sex==="female"?1.012:1);
}
export function cockcroftGault(age:number,creatinineMgDl:number,weightKg:number,sex:"male"|"female"):number{
 return (140-age)*weightKg/(72*creatinineMgDl)*(sex==="female"?0.85:1);
}
export function egfrCategory(v:number){return v>=90?revisionText("egfr.category.1","С1 — Высокая и оптимальная функция почек"):v>=60?revisionText("egfr.category.2","С2 — Незначительно сниженная функция почек"):v>=45?revisionText("egfr.category.3","С3а — Умеренно сниженная функция почек"):v>=30?revisionText("egfr.category.4","С3б — Существенно сниженная функция почек"):v>=15?revisionText("egfr.category.5","С4 — Резко сниженная функция почек"):revisionText("egfr.category.6","С5 — Терминальная почечная недостаточность (категория СКФ)");}
export default function RenalTool({onBack}:{onBack:()=>void}){
 const [age,setAge]=useState(""),[creatinine,setCreatinine]=useState(""),[unit,setUnit]=useState<"umol"|"mgdl">("umol"),[weight,setWeight]=useState(""),[sex,setSex]=useState<"male"|"female"|"">(""),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const [attempted,setAttempted]=useState(false);
 const a=parseDecimal(age),c=parseDecimal(creatinine),w=parseDecimal(weight),scr=unit==="umol"?c/88.4:c;
 const base=sex!==""&&validateNumeric(age,renalMeta.validation.age,true)?.kind!=="error"&&validateNumeric(creatinine,renalMeta.validation.creatinine,true)?.kind!=="error"&&Number.isFinite(scr)&&scr>0;
 const ageIssue=validateNumeric(age,renalMeta.validation.age,attempted)??(attempted&&age.trim()&&!Number.isInteger(a)?{kind:"error" as const,message:revisionText("displayText1", "Введите возраст в полных годах.")}:undefined);
 const creatIssue=validateNumeric(creatinine,{...renalMeta.validation.creatinine,factor:unit==='mgdl'?88.4:1},attempted);
 const weightIssue=validateNumeric(weight,renalMeta.validation.weight,attempted);
 const validWeight=weight!==""&&validateNumeric(weight,renalMeta.validation.weight,true)?.kind!=="error";
 const egfr=base?egfr2021(a,scr,sex as "male"|"female"):null;
 const crcl=base&&validWeight&&a<140?cockcroftGault(a,scr,w,sex as "male"|"female"):null;
 const note=egfr===null?"":`CKD-EPI 2021: ${egfr.toFixed(1)} мл/мин/1,73 м² (${egfrCategory(egfr)})${crcl===null?"":`; Cockcroft–Gault: ${crcl.toFixed(1)} мл/мин (масса ${w} кг)`}. Креатинин ${c} ${unit==="umol"?"мкмоль/л":"мг/дл"}, возраст ${a} лет; пол по формуле: ${sex==="male"?"мужской":"женский"}.`;
 const copy=async()=>{try{await navigator.clipboard.writeText(note);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все инструменты")}</button><div className="page-heading"><span className="overline">{renalMeta.category}</span><h1>{renalMeta.title}</h1><p className="muted">{renalMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{renalMeta.shortTitle}</span><h2>{renalMeta.cardTitle}</h2></div><div className="score">{egfr===null?"—":egfr.toFixed(1)}</div></div><p className="disclaimer">{renalMeta.instruction}</p>
 <div className="gcsgrid">
 <label><span>{revisionText("uiText1", "Пол")}</span><select aria-invalid={attempted&&!sex} style={attempted&&!sex?{borderColor:"#dc2626"}:undefined} value={sex} onChange={e=>{setSex(e.target.value as typeof sex);setCopied(false);}}><option value="">{revisionText("placeholder", "Выберите")}</option><option value="male">{revisionText("uiText2", "Мужской")}</option><option value="female">{revisionText("uiText3", "Женский")}</option></select><FieldFeedback issue={attempted&&!sex?{kind:"error",message:revisionText("displayText2", "Выберите пол.")}:undefined}/></label>
 <label><span>{revisionText("uiText4", "Возраст")}</span><UnitFieldFrame issue={ageIssue}><input style={numericInputStyle} type="text" inputMode="decimal" min="18" step="1" value={age} onChange={e=>{setAge(e.target.value);setCopied(false);}} placeholder="Например, 65"/><UnitSuffix>{revisionText("uiText5", "лет")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={ageIssue}/></label>
 <label><span>{revisionText("uiText6", "Креатинин")}</span><UnitFieldFrame issue={creatIssue}><input style={numericInputStyle} type="text" inputMode="decimal" min="0" step="any" value={creatinine} onChange={e=>{setCreatinine(e.target.value);setCopied(false);}} placeholder={unit==="umol"?"Например, 100":"Например, 1.1"}/><select aria-label="Единицы креатинина" style={unitSelectStyle} value={unit} onChange={e=>{setUnit(e.target.value as typeof unit);setCreatinine("");setCopied(false);}}><option value="umol">{revisionText("uiText7", "мкмоль/л")}</option><option value="mgdl">{revisionText("uiText8", "мг/дл")}</option></select></UnitFieldFrame><FieldFeedback issue={creatIssue}/></label>
 <label><span>{revisionText("uiText9", "Фактическая масса тела (для Cockcroft–Gault)")}</span><UnitFieldFrame issue={weightIssue}><input style={numericInputStyle} type="text" inputMode="decimal" min="0" step="any" value={weight} onChange={e=>{setWeight(e.target.value);setCopied(false);}} placeholder="Например, 75"/><UnitSuffix>{revisionText("uiText10", "кг")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={weightIssue}/></label>
 </div>
 {egfr!==null&&<><div className="result"><span>CKD-EPI 2021</span><strong>{egfr.toFixed(1)} мл/мин/1,73 м²</strong></div><div className="result"><span>Cockcroft–Gault</span><strong>{crcl===null?(a>=140?"Вне математической области Cockcroft–Gault":weight.trim()?"Проверьте массу тела":"Введите массу тела"):crcl.toFixed(1)+" мл/мин"}</strong></div><div className="interpretation"><span className="overline">{revisionText("uiText11", "ИНТЕРПРЕТАЦИЯ СКФ")}</span><p>{egfrCategory(egfr)}</p><p>Категория СКФ сама по себе не устанавливает диагноз ХБП; необходима оценка хронического характера изменений.</p></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button></>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button>
 <button type="button" className="back reset-fields" onClick={()=>{setAttempted(false);setAge("");setCreatinine("");setWeight("");setSex("");setCopied(false);setError(false);}}>{revisionText("resetLabel", "Сбросить поля")}</button>
 {error&&<p role="alert" className="copy-error">{revisionText("uiText12", "Не удалось скопировать результат.")}</p>}
 <p className="disclaimer">{renalMeta.disclaimer}</p><p className="disclaimer">{revisionText("uiText13", "Источник:")} <a href={renalMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{renalMeta.sourceLabel}</a>.</p></section></>;
}
