import { revisionText } from "../scales/revision-text";
import {FieldFeedback} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const fourMeta={
 validation:{components:{required:true,allowNotTestable:true}},
 category: revisionText("category", "КЛИНИЧЕСКАЯ ШКАЛА"),
 title: revisionText("title", "FOUR — оценка уровня сознания"),
 subtitle: revisionText("subtitle", "Full Outline of UnResponsiveness"),
 shortTitle: revisionText("shortTitle", "FOUR"),
 cardTitle: revisionText("cardTitle", "Оцените четыре компонента"),
 instruction: revisionText("instruction", "Для каждого компонента выберите один вариант, соответствующий наблюдаемому ответу. Если компонент невозможно оценить, выберите NT; общая сумма в таком случае не рассчитывается. NT — отметка приложения, а не балл оригинальной шкалы."),
 catalogDescription: revisionText("catalogDescription", "Глаза, двигательная реакция, стволовые рефлексы и дыхание; 0–16 баллов"),
 disclaimer: revisionText("disclaimer", "FOUR не заменяет неврологическое обследование или формальную диагностику смерти мозга. Стволовые рефлексы и дыхательный паттерн оцениваются с учётом седации, интубации и иных клинических ограничений."),
 sourceLabel: revisionText("sourceLabel", "Wijdicks et al. Validation of a new coma scale: The FOUR score. Ann Neurol. 2005."),
 sourceUrl:"https://pubmed.ncbi.nlm.nih.gov/16178024/"
} as const;

const domains=[
 {id:"E",title:revisionText("domain.E.title","Глаза (E)"),options:[
  [4,revisionText("domain.E.score4","Глаза открыты; следит за объектом или моргает по команде")],
  [3,revisionText("domain.E.score3","Глаза открыты, но не следит")],
  [2,revisionText("domain.E.score2","Глаза закрыты; открывает на громкий голос")],
  [1,revisionText("domain.E.score1","Глаза закрыты; открывает на болевой стимул")],
  [0,revisionText("domain.E.score0","Глаза остаются закрытыми при болевом стимуле")]
 ]},
 {id:"M",title:revisionText("domain.M.title","Двигательная реакция (M)"),options:[
  [4,revisionText("domain.M.score4","Выполняет команды (показывает большой палец, кулак или знак V)")],
  [3,revisionText("domain.M.score3","Локализует болевой стимул")],
  [2,revisionText("domain.M.score2","Сгибательный ответ на боль")],
  [1,revisionText("domain.M.score1","Разгибательный ответ на боль")],
  [0,revisionText("domain.M.score0","Нет ответа на боль или генерализованный миоклонический статус")]
 ]},
 {id:"B",title:revisionText("domain.B.title","Стволовые рефлексы (B)"),options:[
  [4,revisionText("domain.B.score4","Зрачковые и корнеальные рефлексы сохранены")],
  [3,revisionText("domain.B.score3","Один зрачок широкий и не реагирует на свет")],
  [2,revisionText("domain.B.score2","Зрачковые ИЛИ корнеальные рефлексы отсутствуют")],
  [1,revisionText("domain.B.score1","Зрачковые И корнеальные рефлексы отсутствуют")],
  [0,revisionText("domain.B.score0","Зрачковые, корнеальные и кашлевой рефлексы отсутствуют")]
 ]},
 {id:"R",title:revisionText("domain.R.title","Дыхание (R)"),options:[
  [4,revisionText("domain.R.score4","Не интубирован, регулярное дыхание")],
  [3,revisionText("domain.R.score3","Не интубирован, дыхание Чейна–Стокса")],
  [2,revisionText("domain.R.score2","Не интубирован, нерегулярное дыхание")],
  [1,revisionText("domain.R.score1","Интубирован, дышит чаще установленной частоты аппарата ИВЛ")],
  [0,revisionText("domain.R.score0","Интубирован, дыхание в ритме аппарата ИВЛ или апноэ")]
 ]}
] as const;
export function calculateFour(scores:Record<string,number|"NT">){return domains.every(d=>d.options.some(([score])=>score===scores[d.id]))?domains.reduce((n,d)=>n+Number(scores[d.id]),0):null;}
export default function FourTool({onBack}:{onBack:()=>void}){
 const [attempted,setAttempted]=useState(false);
 const [scores,setScores]=useState<Record<string,number|"NT">>({}),[copied,setCopied]=useState(false),[error,setError]=useState(false);
 const total=calculateFour(scores);
 const result=domains.every(d=>scores[d.id]!==undefined)?`FOUR: E${scores.E} M${scores.M} B${scores.B} R${scores.R}${total===null?"; сумма не определяется.":` = ${total}/16 баллов.`}`:"";
 const copy=async()=>{try{await navigator.clipboard.writeText(result);setCopied(true);setError(false);}catch{setError(true);}};
 return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все шкалы")}</button>
 <div className="page-heading"><span className="overline">{fourMeta.category}</span><h1>{fourMeta.title}</h1><p className="muted">{fourMeta.subtitle}</p></div>
 <section className="calculator"><div className="calchead"><div><span className="overline">{fourMeta.shortTitle}</span><h2>{fourMeta.cardTitle}</h2></div><div className="score">{total??"—"}<small>/16</small></div></div>
 <p className="disclaimer">{fourMeta.instruction}</p>
 <div className="gcsgrid four-fields">{domains.map(d=><label key={d.id}><span>{d.title}</span><select value={scores[d.id]??""} aria-invalid={attempted&&scores[d.id]===undefined} style={attempted&&scores[d.id]===undefined?{borderColor:"#dc2626"}:undefined} onChange={e=>{const raw=e.target.value;setScores(prev=>{const next={...prev};if(raw==="")delete next[d.id];else next[d.id]=raw==="NT"?"NT":Number(raw);return next;});setCopied(false);setError(false);}}><option value="">{revisionText("placeholder", "Выберите")}</option>{d.options.map(([score,label])=><option key={score} value={score}>{score} — {label}</option>)}<option value="NT">{revisionText("notTestableLabel", "NT — Не оценивается")}</option></select><FieldFeedback issue={attempted&&scores[d.id]===undefined?{kind:"error",message:revisionText("displayText1", "Выберите ответ.")}:undefined}/></label>)}</div>
 {result&&<><div className="result"><span>{revisionText("resultLabel", "Результат")}</span><strong>{result}</strong></div><button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button></>}
 <button className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button>
 <button className="back reset-fields" onClick={()=>{setAttempted(false);setScores({});setCopied(false);setError(false);}}>{revisionText("resetLabel", "Сбросить поля")}</button>{error&&<p role="alert" className="copy-error">{revisionText("uiText1", "Не удалось скопировать результат.")}</p>}
 <p className="disclaimer">{fourMeta.disclaimer}</p><p className="disclaimer">{revisionText("uiText2", "Источник:")} <a href={fourMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{fourMeta.sourceLabel}</a>.</p>
 </section></>;
}
