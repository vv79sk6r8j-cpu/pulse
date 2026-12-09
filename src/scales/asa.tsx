import { revisionText } from "../scales/revision-text";
import {FieldFeedback} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const asaMeta={
 validation:{physicalStatus:{required:true},emergency:{excludedClasses:["VI"] as readonly string[]}},
 category: revisionText("category", "КЛИНИЧЕСКАЯ КЛАССИФИКАЦИЯ"),
 title: revisionText("title", "ASA"),
 subtitle: revisionText("subtitle", "American Society of Anesthesiologists Physical Status Classification System"),
 shortTitle: revisionText("shortTitle", "ASA"),
 cardTitle: revisionText("cardTitle", "Выберите класс физического состояния"),
 instruction: revisionText("instruction", "Оцените состояние пациента до анестезии. Суффикс E обозначает экстренное вмешательство, при котором задержка лечения существенно увеличивает угрозу жизни или части тела."),
 catalogDescription: revisionText("catalogDescription", "Классы ASA I–VI; E применяется только к ASA I–V"),
 disclaimer: revisionText("disclaimer", "ASA PS описывает физическое состояние пациента до анестезии, но сама по себе не является расчётом индивидуального периоперационного риска. Класс определяется клинически; примеры ориентировочные, окончательный класс определяет анестезиолог с учётом тяжести и функциональных ограничений. Примеры адаптированы из классификации ASA 2020; требуют клинической валидации перед релизом."),
 sourceLabel: revisionText("sourceLabel", "ASA — Statement on ASA Physical Status Classification System"),
 sourceUrl:"https://www.asahq.org/standards-and-practice-parameters/statement-on-asa-physical-status-classification-system"
} as const;

type Population="adult"|"child"|"pregnant";
const populations=[["adult",revisionText("population.adult","Взрослые")],["child",revisionText("population.child","Дети")],["pregnant",revisionText("population.pregnant","Беременные")]] as const;
const classes=[
 {value:"I",title:revisionText("class.I.title","Здоровый пациент"),detail:revisionText("class.I.detail","Пациент без системных заболеваний."),examples:{"adult":revisionText("class.I.example.adult","здоровый некурящий пациент, без злоупотребления алкоголем."),"child":revisionText("class.I.example.child","здоровый ребёнок с нормальным ИМТ."),"pregnant":revisionText("class.I.example.pregnant","Неосложнённая беременность относится к ASA II.")}},
 {value:"II",title:revisionText("class.II.title","Лёгкое системное заболевание"),detail:revisionText("class.II.detail","Системное заболевание лёгкой степени, без существенных функциональных ограничений."),examples:{"adult":revisionText("class.II.example.adult","курение, ИМТ 30–39,9, контролируемые АГ или СД, лёгкое заболевание лёгких."),"child":revisionText("class.II.example.child","контролируемая эпилепсия, астма вне обострения, бессимптомный врождённый порок сердца."),"pregnant":revisionText("class.II.example.pregnant","неосложнённая беременность, контролируемая гестационная АГ, гестационный СД на диете.")}},
 {value:"III",title:revisionText("class.III.title","Тяжёлое системное заболевание"),detail:revisionText("class.III.detail","Системное заболевание тяжёлой степени."),examples:{"adult":revisionText("class.III.example.adult","значимые функциональные ограничения, плохо контролируемые АГ или СД, ХОБЛ, ИМТ ≥40, умеренное снижение ФВ, регулярный диализ, ИМ или инсульт более 3 месяцев назад."),"child":revisionText("class.III.example.child","тяжёлое апноэ сна, обострение астмы, муковисцидоз, некорригированный порок сердца."),"pregnant":revisionText("class.III.example.pregnant","преэклампсия с тяжёлыми признаками, осложнённый гестационный СД.")}},
 {value:"IV",title:revisionText("class.IV.title","Тяжёлое системное заболевание с постоянной угрозой жизни"),detail:revisionText("class.IV.detail","Системное заболевание тяжёлой степени, представляющее постоянную угрозу жизни."),examples:{"adult":revisionText("class.IV.example.adult","шок, сепсис, ДВС, ОРДС, продолжающаяся ишемия миокарда, выраженное снижение ФВ, ИМ или инсульт менее 3 месяцев назад."),"child":revisionText("class.IV.example.child","зависимость от ИВЛ, декомпенсированная сердечная недостаточность, шок."),"pregnant":revisionText("class.IV.example.pregnant","HELLP-синдром, перипартальная кардиомиопатия с ФВ менее 40%.")}},
 {value:"V",title:revisionText("class.V.title","Умирающий пациент"),detail:revisionText("class.V.detail","Пациент, который, как ожидается, не выживет без операции."),examples:{"adult":revisionText("class.V.example.adult","разрыв аневризмы аорты, тяжёлая политравма, внутричерепное кровоизлияние с дислокацией, ишемия кишечника с полиорганной дисфункцией."),"child":revisionText("class.V.example.child","критическая политравма, тяжёлая полиорганная дисфункция."),"pregnant":revisionText("class.V.example.pregnant","разрыв матки. Во всех случаях без операции выживание не ожидается.")}},
 {value:"VI",title:revisionText("class.VI.title","Констатированная смерть мозга"),detail:revisionText("class.VI.detail","Пациент с констатированной смертью мозга, органы которого изымаются для донорства. Донор органов после установленной в предусмотренном порядке смерти мозга."),examples:{adult:"",child:"",pregnant:""}}
] as const;
export function formatAsa(value:string|null,emergency:boolean){const selected=classes.find(x=>x.value===value);return selected?`Класс ASA: ${value}${emergency&&!asaMeta.validation.emergency.excludedClasses.includes(value??'')?'E':''}`:'';}
export default function AsaTool({onBack}:{onBack:()=>void}){
 const [population,setPopulation]=useState<Population>("adult");
 const [attempted,setAttempted]=useState(false);
 const [value,setValue]=useState<string|null>(null),[emergency,setEmergency]=useState(false),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const result=formatAsa(value,emergency);
 const copy=async()=>{try{await navigator.clipboard.writeText(result);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все шкалы")}</button>
 <div className="page-heading"><span className="overline">{asaMeta.category}</span><h1>{asaMeta.title}</h1><p className="muted">{asaMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{asaMeta.shortTitle}</span><h2>{asaMeta.cardTitle}</h2></div><div className="score">{value??"—"}{emergency&&value?"E":""}</div></div>
 <p className="disclaimer">{asaMeta.instruction}</p>
 <div role="group" aria-label={revisionText("populationLabel","Категория пациентов")} style={{display:"flex",flexWrap:"wrap",gap:8,marginTop:16}}>{populations.map(([id,label])=><button type="button" key={id} className={"scale-option "+(population===id?"active":"")} style={{flex:"1 1 120px",width:"auto",justifyContent:"center",textAlign:"center",padding:"10px 12px"}} aria-pressed={population===id} onClick={()=>{setPopulation(id);setValue(null);setEmergency(false);setAttempted(false);setCopied(false);setError(false);}}>{label}</button>)}</div>
 <div className="scale-options" style={attempted&&asaMeta.validation.physicalStatus.required&&!value?{outline:"1px solid #dc2626",borderRadius:8}:undefined}>{classes.filter(item=>population!=="pregnant"||(item.value!=="I"&&item.value!=="VI")).map(item=><button key={item.value} className={"scale-option "+(value===item.value?"active":"")} aria-pressed={value===item.value} onClick={()=>{setValue(item.value);if(asaMeta.validation.emergency.excludedClasses.includes(item.value))setEmergency(false);setCopied(false);}}><strong>{item.value}</strong><span><b>{item.title}</b><small>{item.detail}</small>{item.examples[population]&&<small><b>{revisionText("uiText1", "Примеры:")} </b>{item.examples[population]}</small>}</span></button>)}</div><FieldFeedback issue={attempted&&asaMeta.validation.physicalStatus.required&&!value?{kind:"error",message:revisionText("displayText1", "Выберите класс ASA.")}:undefined}/>
 <label className="tool-check"><input type="checkbox" checked={emergency} disabled={asaMeta.validation.emergency.excludedClasses.includes(value??"")} onChange={e=>{setEmergency(asaMeta.validation.emergency.excludedClasses.includes(value??"")?false:e.target.checked);setCopied(false);}}/> <span><b>{revisionText("uiText2", "Экстренность (E)")}</b> — задержка лечения существенно увеличивает угрозу жизни или части тела. {population!=="pregnant"&&"Для ASA VI суффикс E не применяется."}</span></label>
 {result&&<><div className="result"><span>{revisionText("resultLabel", "Результат")}</span><strong>{result}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button></>}
 <button className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button>
 <button className="back reset-fields" onClick={()=>{setAttempted(false);setValue(null);setEmergency(false);setCopied(false);setError(false);}}>{revisionText("resetLabel", "Сбросить поля")}</button>{error&&<p role="alert" className="copy-error">{revisionText("uiText3", "Не удалось скопировать результат.")}</p>}
 <p className="disclaimer">{asaMeta.disclaimer}</p><p className="disclaimer">{revisionText("uiText4", "Источник:")} <a href={asaMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{asaMeta.sourceLabel}</a>.</p>
 </section></>;
}
