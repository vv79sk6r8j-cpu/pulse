import { revisionText } from "../scales/revision-text";
import { UnitFieldFrame, UnitSuffix, numericInputStyle, unitSelectStyle, parseDecimal, validateNumeric, FieldFeedback, type FieldIssue } from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const infusionMeta={
 anthropometryValidationSource:"Soh et al., doi:10.1136/jech-2025-225333; provisional research anthropometry bounds, not ICU-specific; pending source and clinical review",validation:{weight:{required:true,min:Number.MIN_VALUE,warnMin:24.9,warnMax:453.6},mg:{required:true,min:Number.MIN_VALUE},volume:{required:true,min:Number.MIN_VALUE},dose:{required:true,min:0}},
 category: revisionText("category", "КЛИНИЧЕСКИЙ КАЛЬКУЛЯТОР"),
 title: revisionText("title", "Расчёт инфузии вазоактивных препаратов"),
 subtitle: revisionText("subtitle", "Прямой и обратный расчёт"),
 shortTitle: revisionText("shortTitle", "Инфузия"),
 cardTitle: revisionText("cardTitle", "Расчёт скорости шприцевого дозатора"),
 instruction: revisionText("instruction", "Введите фактическое количество действующего вещества, конечный объём и дозу либо скорость. Калькулятор не предлагает лечебную дозу или схему разведения."),
 catalogDescription: revisionText("catalogDescription", "Перевод дозы в мл/ч и обратно"),
 disclaimer: revisionText("disclaimer", "Высокорисковые препараты: независимо проверьте назначение, массу тела, конечную концентрацию, единицы и скорость дозатора по локальному протоколу. Учитывайте различия маркировки основания и солей. Этот инструмент не рекомендует дозировки и не проверяет совместимость растворов."),
 sourceLabel: revisionText("sourceLabel", "Скорость = количество вещества в час / концентрация; обратный расчёт — умножение скорости на концентрацию"),
 sourceUrl:""
} as const;

const drugs=[["norepi",revisionText("drug.norepi","Норадреналин")],["epi",revisionText("drug.epi","Адреналин")],["dobutamine",revisionText("drug.dobutamine","Добутамин")],["dopamine",revisionText("drug.dopamine","Допамин")],["phenylephrine",revisionText("drug.phenylephrine","Фенилэфрин (Мезатон)")],["vasopressin",revisionText("drug.vasopressin","Вазопрессин")],["other",revisionText("drug.other","Другой препарат")]] as const;
const units=[["мкг/кг/мин",60,true],["мкг/кг/ч",1,true],["мг/кг/ч",1000,true],["мкг/мин",60,false],["мкг/ч",1,false],["мг/ч",1000,false]] as const;
const activityUnits=[["ЕД/мин",60,false],["ЕД/ч",1,false]] as const;
export function infusionRate(doseMcgKgMin:number,weightKg:number,drugMg:number,volumeMl:number):number{
 return doseMcgKgMin*weightKg*60*volumeMl/(drugMg*1000);
}
export function convertInfusion(value:number,concentration:number,factor:number,reverse:boolean):number{
 return reverse?value*concentration/factor:value*factor/concentration;
}
const numeric=parseDecimal;
function Field({label,value,onChange,unit,choices,onUnit,issue}:{label:string,value:string,onChange:(v:string)=>void,unit:string,choices?:readonly string[],onUnit?:(v:string)=>void;issue?:FieldIssue}){
 return <label><span>{label}</span><UnitFieldFrame issue={issue}><input aria-invalid={issue?.kind==='error'} aria-label={label} inputMode="decimal" value={value} onChange={e=>onChange(e.target.value)} style={numericInputStyle}/>{choices?<select aria-label={label+" — единицы"} value={unit} onChange={e=>onUnit?.(e.target.value)} style={unitSelectStyle}>{choices.map(u=><option key={u}>{u}</option>)}</select>:<UnitSuffix>{unit}</UnitSuffix>}</UnitFieldFrame><FieldFeedback issue={issue}/></label>;
}
export default function InfusionTool({onBack}:{onBack:()=>void}){
 const [drug,setDrug]=useState("norepi"),[weight,setWeight]=useState(""),[mg,setMg]=useState(""),[volume,setVolume]=useState(""),[dose,setDose]=useState(""),[copied,setCopied]=useState(false),[error,setError]=useState(false),[reverse,setReverse]=useState(false),[unit,setUnit]=useState("мкг/кг/мин"),[other,setOther]=useState("");
 const [attempted,setAttempted]=useState(false);
 const activity=drug==="vasopressin", available=activity?activityUnits:units;
 const selected=available.find(x=>x[0]===unit)??available[0];
 const w=numeric(weight),m=numeric(mg),v=numeric(volume),d=numeric(dose);
 const factor=selected[1]*(selected[2]?w:1);
 const concentration=m*(activity?1:1000)/v;
 const valid=[m,v,d,factor,concentration].every(Number.isFinite)&&[["mg",mg],["volume",volume],["dose",dose]].every(([key,raw])=>validateNumeric(raw,infusionMeta.validation[key as keyof typeof infusionMeta.validation],true)?.kind!=="error")&&factor>0&&concentration>0&&(!selected[2]||validateNumeric(weight,infusionMeta.validation.weight,true)?.kind!=="error");
 const computed=valid?convertInfusion(d,concentration,factor,reverse):NaN;
 const result=Number.isFinite(computed)?computed:null;
 const fmt=(n:number)=>n>0&&n<0.001?"<0.001":String(Math.round((n+Number.EPSILON)*1000)/1000);
 const name=drug==="other"?(other.trim()||"Другой препарат"):(drugs.find(x=>x[0]===drug)?.[1]??"Препарат");
 const amountUnit=activity?"ЕД":"мг",concUnit=activity?"ЕД/мл":"мкг/мл";
 const note=result===null?"":name+": "+fmt(reverse?result:d)+" "+selected[0]+(selected[2]&&Number.isFinite(w)&&w>0?"; масса "+w+" кг":"")+"; раствор "+m+" "+amountUnit+"/"+v+" мл ("+fmt(concentration)+" "+concUnit+"); скорость "+fmt(reverse?d:result)+" мл/ч.";
 const update=(fn:(v:string)=>void)=>(value:string)=>{fn(value);setCopied(false);setError(false);};
 const reset=()=>{setAttempted(false);setWeight("");setMg("");setVolume("");setDose("");setOther("");setCopied(false);setError(false);};
 const copy=async()=>{try{await navigator.clipboard.writeText(note);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все инструменты")}</button><div className="page-heading"><span className="overline">{infusionMeta.category}</span><h1>{infusionMeta.title}</h1><p className="muted">{infusionMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{infusionMeta.shortTitle}</span><h2>{reverse?revisionText("mode.dose","Расчёт дозы"):revisionText("mode.rate","Расчёт скорости")}</h2></div><div className="score">{result===null?"—":fmt(result)}<small>{reverse?selected[0]:"мл/ч"}</small></div></div>
 <div role="group" aria-label="Режим расчёта" className="calculator-mode">{[false,true].map(mode=><button key={String(mode)} type="button" aria-pressed={reverse===mode} className={reverse===mode?"copy-button":"back"} onClick={()=>{setReverse(mode);setDose("");setCopied(false);setError(false);}}>{mode?revisionText("mode.dose","Расчёт дозы"):revisionText("mode.rate","Расчёт скорости")}</button>)}</div>
 <p className="disclaimer">{infusionMeta.instruction}</p><div className="gcsgrid">
 <label><span>{revisionText("uiText1", "Препарат")}</span><select value={drug} onChange={e=>{setDrug(e.target.value);setUnit(e.target.value==="vasopressin"?"ЕД/мин":"мкг/кг/мин");setMg("");setDose("");setCopied(false);setError(false);}}>{drugs.map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></label>
 {drug==="other"&&<label><span>{revisionText("uiText2", "Название препарата")}</span><input value={other} onChange={e=>update(setOther)(e.target.value)}/></label>}
 {selected[2]&&<Field label={revisionText("field.weight","Масса тела")} issue={validateNumeric(weight,infusionMeta.validation.weight,attempted)} value={weight} onChange={update(setWeight)} unit="кг"/>}
 <Field label={revisionText("field.amount","Количество препарата в готовом растворе")} issue={validateNumeric(mg,infusionMeta.validation.mg,attempted)} value={mg} onChange={update(setMg)} unit={amountUnit}/>
 <Field label={revisionText("field.volume","Конечный объём раствора")} issue={validateNumeric(volume,infusionMeta.validation.volume,attempted)} value={volume} onChange={update(setVolume)} unit="мл"/>
 {reverse?<><Field label="Скорость дозатора" issue={validateNumeric(dose,infusionMeta.validation.dose,attempted)} value={dose} onChange={update(setDose)} unit="мл/ч"/><label><span>{revisionText("uiText3", "Единицы результата")}</span><select value={selected[0]} onChange={e=>update(setUnit)(e.target.value)}>{available.map(x=><option key={x[0]}>{x[0]}</option>)}</select></label></>:<Field label="Назначенная доза" issue={validateNumeric(dose,infusionMeta.validation.dose,attempted)} value={dose} onChange={update(setDose)} unit={selected[0]} choices={available.map(x=>x[0])} onUnit={u=>{setUnit(u);setDose("");setCopied(false);setError(false);}}/>}</div>
 {result!==null&&<><div className="result"><span>{revisionText("resultLabel", "Результат")}</span><strong>{fmt(result)} {reverse?selected[0]:"мл/ч"} · {fmt(concentration)} {concUnit}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button></>}
 {result===null&&<p className="muted">{revisionText("uiText4", "Заполните необходимые поля: масса, количество и объём должны быть положительными, доза или скорость — неотрицательной.")}</p>}
 <button type="button" className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button>
 <button type="button" className="back reset-fields" onClick={reset}>{revisionText("resetLabel", "Сбросить поля")}</button>
 {error&&<p role="alert" className="copy-error">{revisionText("uiText5", "Не удалось скопировать результат.")}</p>}
 <p className="disclaimer">{infusionMeta.disclaimer}</p><p className="disclaimer">Формула: {infusionMeta.sourceLabel}.</p></section></>;
}
