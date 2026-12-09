import { revisionText } from "../scales/revision-text";
import { UnitFieldFrame, UnitSuffix, numericInputStyle, unitSelectStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const sofaMeta={
 validation:{pf:{required:true,min:Number.MIN_VALUE},platelets:{required:true,min:0,warnMin:1,warnMax:999},bilirubin:{required:true,min:0,warnMin:1.7,warnMax:800},map:{required:false,min:0,warnMin:15,warnMax:199},gcs:{required:true,min:3,max:15,integer:true},creatinine:{required:false,min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},urine:{required:false,min:0}},
 validationSource:"SOFA-2 JAMA 2025 supplementary eTable 2 (joi250090supp2); research plausibility ranges, provisional nonblocking warnings",
 category: revisionText("category", "КЛИНИЧЕСКАЯ ШКАЛА"),
 title: revisionText("title", "SOFA — оценка органной дисфункции"),
 subtitle: revisionText("subtitle", "Sequential Organ Failure Assessment · оригинальная SOFA"),
 shortTitle: revisionText("shortTitle", "SOFA"),
 cardTitle: revisionText("cardTitle", "Шесть органных систем"),
 instruction: revisionText("instruction", "Для суточной оценки используйте наихудший балл каждой органной системы за один и тот же 24-часовой период. Не смешивайте показатели разных периодов. Для респираторного компонента используйте PaO₂/FiO₂ (мм рт. ст.) и отметьте респираторную поддержку. Для вазопрессоров учитывается максимальный уровень поддержки; дозы в мкг/кг/мин, препараты введены не менее часа. Для билирубина и креатинина применяются опубликованные пороги выбранных единиц; пограничные результаты могут различаться из-за округления исходных таблиц. Для непрерывных диапазонов в мг/дл приняты границы ≥12 и ≥5 соответственно."),
 catalogDescription: revisionText("catalogDescription", "Шесть органных систем, суммарная оценка 0–24 балла"),
 disclaimer: revisionText("disclaimer", "SOFA — динамическая шкала органной дисфункции, не самостоятельный диагноз сепсиса. При отсутствии данных нельзя автоматически считать компонент нормальным. При седации или миорелаксации не подставляйте автоматически GCS 3; используйте достоверную оценку сознания согласно принятому протоколу либо отметьте невозможность расчёта. При ЗПТ интерпретируйте почечный компонент с учётом времени измерения и локального протокола; автоматическое начисление баллов за ЗПТ не предусмотрено. Используется оригинальная версия SOFA, не SOFA-2."),
 sourceLabel: revisionText("sourceLabel", "Vincent JL et al. The SOFA score to describe organ dysfunction/failure. Intensive Care Med. 1996."),
 sourceUrl:"https://pubmed.ncbi.nlm.nih.gov/8844239/"
} as const;
type Values=Record<string,string>;
const inputs=[
 {id:"pf",label:revisionText("field.pf.label","PaO₂/FiO₂, мм рт. ст."),type:"number"},
 {id:"respSupport",label:revisionText("field.respSupport.label","Респираторная поддержка"),type:"select",options:[["no",revisionText("option.no","Нет")],["yes",revisionText("option.yes","Да")]]},
 {id:"platelets",label:revisionText("field.platelets.label","Тромбоциты, ×10⁹/л"),type:"number"},
 {id:"bilirubin",label:revisionText("field.bilirubin.label","Билирубин общий, мкмоль/л"),type:"number"},
 {id:"map",label:revisionText("field.map.label","Среднее АД, мм рт. ст."),type:"number"},
 {id:"pressor",label:revisionText("field.pressor.label","Вазоактивная поддержка"),type:"select",options:[["none",revisionText("option.none","Нет")],["dobutamine",revisionText("option.dobutamine","Добутамин (любая доза)")],["dopamine_low",revisionText("option.dopamine_low","Допамин ≤5 мкг/кг/мин")],["dopamine_mid",revisionText("option.dopamine_mid","Допамин 5–15 мкг/кг/мин")],["dopamine_high",revisionText("option.dopamine_high","Допамин >15 мкг/кг/мин")],["ne_low",revisionText("option.ne_low","Норадреналин или адреналин ≤0,1 мкг/кг/мин")],["ne_high",revisionText("option.ne_high","Норадреналин или адреналин >0,1 мкг/кг/мин")]]},
 {id:"gcs",label:revisionText("field.gcs.label","GCS, баллы"),type:"number"},
 {id:"creatinine",label:revisionText("field.creatinine.label","Креатинин, мкмоль/л"),type:"number"},
 {id:"urine",label:revisionText("field.urine.label","Диурез за 24 часа, мл"),type:"number"}
] as const;
const requiredFor=(id:string,v:Values)=>id==="map"?v.pressor==="none":id==="creatinine"?!v.urine?.trim():id==="urine"?!v.creatinine?.trim():true;
const numeric=(v:string)=>v.trim()===""?null:parseDecimal(v);
export function calculateSofa(v:Values,units:Values={}):number[]|null{
 const pf=numeric(v.pf??""),pl=numeric(v.platelets??""),bil=numeric(v.bilirubin??""),map=numeric(v.map??""),gcs=numeric(v.gcs??""),cr=numeric(v.creatinine??""),ur=numeric(v.urine??"");
 if(Object.entries(sofaMeta.validation).some(([id,rule])=>validateNumeric(v[id]??'',{...rule,required:requiredFor(id,v)},true)?.kind==='error')||!inputs.find(f=>f.id==='respSupport')?.options?.some(o=>o[0]===v.respSupport)||!inputs.find(f=>f.id==='pressor')?.options?.some(o=>o[0]===v.pressor))return null;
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
 const issueFor=(id:string,type:string):FieldIssue|undefined=>{const raw=values[id]??'';if(type==='select')return attempted&&!raw?{kind:'error',message:revisionText("requiredSelection","Выберите значение.")}:undefined;const issue=validateNumeric(raw,{...sofaMeta.validation[id as keyof typeof sofaMeta.validation],required:requiredFor(id,values),factor:units[id]==='alt'?(id==='map'||id==='pf'?7.50062:id==='bilirubin'?17.1:88.4):1},attempted);return issue;};
 const [units,setUnits]=useState<Values>({});
 const normalized={...values};
 for(const [id,factor] of Object.entries({pf:7.50062,map:7.50062})){if(units[id]==="alt"&&values[id]?.trim())normalized[id]=String(parseDecimal(values[id])*factor);}
 const scores=calculateSofa(normalized,units),total=scores?.reduce((a,b)=>a+b,0)??null;
 const note=total===null?"":`SOFA: ${total}/24 ${total%100>=11&&total%100<=14?"баллов":total%10===1?"балл":total%10>=2&&total%10<=4?"балла":"баллов"} (дыхание ${scores![0]}, коагуляция ${scores![1]}, печень ${scores![2]}, ССС ${scores![3]}, ЦНС ${scores![4]}, почки ${scores![5]}).${!values.creatinine?.trim()||!values.urine?.trim()?" Почечный компонент по одному показателю; возможна недооценка.":""}`;
 const copy=async()=>{try{await navigator.clipboard.writeText(note);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все шкалы")}</button><div className="page-heading"><span className="overline">{sofaMeta.category}</span><h1>{sofaMeta.title}</h1><p className="muted">{sofaMeta.subtitle}</p></div><section className="calculator">
 <div className="calchead"><div><span className="overline">{sofaMeta.shortTitle}</span><h2>{sofaMeta.cardTitle}</h2></div><div className="score">{total??"—"}<small>/24</small></div></div><p className="disclaimer">{sofaMeta.instruction}</p>
 <div className="gcsgrid">{inputs.map(field=><label key={field.id}><span>{field.type==="number"?field.label.split(",")[0]:field.label}</span>{field.type==="select"?<select aria-invalid={issueFor(field.id,field.type)?.kind==="error"} style={issueFor(field.id,field.type)?{borderColor:"#dc2626"}:undefined} value={values[field.id]??""} onChange={e=>{setValues(prev=>({...prev,[field.id]:e.target.value}));setCopied(false);}}><option value="">{revisionText("placeholder", "Выберите")}</option>{field.options?.map(([id,label])=><option key={id} value={id}>{label}</option>)}</select>:<UnitFieldFrame issue={issueFor(field.id,field.type)}><input aria-invalid={issueFor(field.id,field.type)?.kind==="error"} type="text" style={numericInputStyle} min="0" step="any" inputMode="decimal" value={values[field.id]??""} onChange={e=>{setValues(prev=>({...prev,[field.id]:e.target.value}));setCopied(false);}} placeholder={revisionText("numericPlaceholder","Введите значение")}/>{["pf","map","bilirubin","creatinine"].includes(field.id)?<select aria-label={field.label+" — единицы"} style={unitSelectStyle} value={units[field.id]??"base"} onChange={e=>{setUnits(p=>({...p,[field.id]:e.target.value}));setValues(p=>({...p,[field.id]:""}));setCopied(false);}}><option value="base">{field.id==="pf"||field.id==="map"?"мм рт. ст.":"мкмоль/л"}</option><option value="alt">{field.id==="pf"||field.id==="map"?"кПа":"мг/дл"}</option></select>:<UnitSuffix>{field.id==="platelets"?"×10⁹/л":field.id==="gcs"?"баллы":"мл"}</UnitSuffix>}</UnitFieldFrame>}<FieldFeedback issue={issueFor(field.id,field.type)}/></label>)}</div>
 <p className="muted">{revisionText("renalInstruction","Укажите креатинин и/или диурез за 24 часа.")}</p>
 {scores&&(!values.creatinine?.trim()||!values.urine?.trim())&&<p role="status" className="disclaimer">{revisionText("renalWarning","Почечный компонент рассчитан по одному доступному показателю; возможна недооценка SOFA.")}</p>}
 {scores&&<><div className="result"><span>{revisionText("resultLabel", "Результат")}</span><strong>{note}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button></>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button><button type="button" className="back reset-fields" onClick={()=>{setAttempted(false);setValues({});setUnits({});setCopied(false);setError(false);}}>{revisionText("resetLabel", "Сбросить поля")}</button>
 {error&&<p role="alert" className="copy-error">{revisionText("uiText1", "Не удалось скопировать результат.")}</p>}
 <p className="disclaimer">{sofaMeta.disclaimer}</p><p className="disclaimer">{revisionText("uiText2", "Источник:")} <a href={sofaMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{sofaMeta.sourceLabel}</a>.</p></section></>;
}
