import { revisionText } from "../scales/revision-text";
import {FieldFeedback} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";

export const gcsMeta = {
 validation:{components:{required:true,allowNotTestable:true}},
 category: revisionText("category", "КЛИНИЧЕСКАЯ ШКАЛА"),
 title: revisionText("title", "Шкала комы Глазго"),
 subtitle: revisionText("subtitle", "Glasgow Coma Scale · оценка уровня сознания"),
 shortTitle: revisionText("shortTitle", "ШКГ"),
 cardTitle: revisionText("cardTitle", "Оценка по трём компонентам"),
 catalogDescription: revisionText("catalogDescription", "Оценка реакции открывания глаз, речевого и двигательного ответа"),
 instruction: revisionText("instruction", "Сначала исключите препятствия оценке, затем наблюдайте спонтанные реакции. При необходимости примените звуковую, затем физическую стимуляцию (дозированное давление по методике GCS). При M4 наблюдается быстрое нормальное сгибание, при M3 — патологическое сгибание. Фиксируйте лучший ответ каждого компонента; при невозможности оценки выберите NT."),
 disclaimer: revisionText("disclaimer", "Интерпретация по сумме GCS ориентировочная и не является самостоятельным диагнозом или точной классификацией глубины комы. При интубации, седации и других препятствиях оценке документируйте неоцениваемые компоненты отдельно; не подставляйте за них минимальные баллы."),
 sourceLabel: revisionText("sourceLabel", "Teasdale G, Jennett B. Lancet. 1974; Glasgow Coma Scale — structured assessment aid."),
 sourceUrl: "https://www.glasgowcomascale.org/gcs-aid/"
} as const;

const gcs=[
 {name:revisionText("displayText1", "Открывание глаз (E)"),values:[[revisionText("displayText5", "Спонтанное"),4],[revisionText("displayText6", "На обращение"),3],[revisionText("displayText7", "На болевой стимул"),2],[revisionText("displayText8", "Отсутствует"),1]]},
 {name:revisionText("displayText2", "Речевая реакция (V)"),values:[[revisionText("displayText9", "Ориентирован"),5],[revisionText("displayText10", "Спутанная речь"),4],[revisionText("displayText11", "Отдельные слова"),3],[revisionText("displayText12", "Нечленораздельные звуки"),2],[revisionText("displayText13", "Отсутствует"),1]]},
 {name:revisionText("displayText3", "Двигательная реакция (M)"),values:[[revisionText("displayText14", "Выполняет команды"),6],[revisionText("displayText15", "Локализует боль"),5],[revisionText("displayText16", "Отдёргивает конечность на боль"),4],[revisionText("displayText17", "Патологическое сгибание"),3],[revisionText("displayText18", "Патологическое разгибание"),2],[revisionText("displayText19", "Отсутствует"),1]]}
] as const;
export function interpretation(total:number){return total===15?revisionText("displayText20", "ясное сознание"):total>=13?revisionText("displayText21", "умеренное оглушение"):total>=10?revisionText("displayText22", "глубокое оглушение"):total>=8?revisionText("displayText23", "сопор"):total>=6?revisionText("displayText24", "умеренная кома"):total>=4?revisionText("displayText25", "глубокая кома"):revisionText("displayText26", "запредельная кома");}
export function calculateGcs(scores:string[]){return scores.length===gcs.length&&gcs.every((d,i)=>d.values.some(([,v])=>String(v)===scores[i]))?scores.reduce((a,b)=>a+Number(b),0):null;}
export default function GcsTool({onBack}:{onBack:()=>void}){
 const [attempted,setAttempted]=useState(false);
 const [scores,setScores]=useState<string[]>(["","",""]);
 const [copied,setCopied]=useState(false);
 const [copyError,setCopyError]=useState(false);
 const total=calculateGcs(scores);
 const result="По шкале комы Глазго (GCS): E"+(scores[0]||"—")+"V"+(scores[1]||"—")+"M"+(scores[2]||"—")+(total===null?"; сумма не определяется.":", "+total+" "+(total===3||total===4?"балла":"баллов")+" — "+interpretation(total));
 const copyResult=async()=>{const text=result;try{await navigator.clipboard.writeText(text);setCopied(true);setCopyError(false);}catch{setCopyError(true);setCopied(false);}};
 return      <>
      <div className="page-heading"><span className="overline">{gcsMeta.category}</span><h1>{gcsMeta.title}</h1><p className="muted">{gcsMeta.subtitle}</p></div>
      <button className="back" onClick={onBack}><ArrowLeft size={17}/> {revisionText("backLabel", "Все шкалы")}</button>
      <section className="calculator"><div className="calchead"><div><span className="overline">GLASGOW COMA SCALE</span><h2>{gcsMeta.cardTitle}</h2></div><div className="score">{total??"—"}<small>/15</small></div></div>
       <p className="disclaimer">{gcsMeta.instruction}</p><div className="gcsgrid">{gcs.map((category,i)=><label key={category.name}><span>{category.name}</span><select aria-invalid={attempted&&gcsMeta.validation.components.required&&!scores[i]} style={attempted&&gcsMeta.validation.components.required&&!scores[i]?{borderColor:"#dc2626"}:undefined} value={scores[i]} onChange={e=>{setScores(prev=>prev.map((v,j)=>i===j?e.target.value:v));setCopied(false);setCopyError(false);}}><option value="">{revisionText("placeholder", "Выберите")}</option>{gcsMeta.validation.components.allowNotTestable&&<option value="NT">{revisionText("uiText1", "Не оценивается (NT)")}</option>}{category.values.map(([name,value])=><option key={value} value={value}>{value} — {name}</option>)}</select><FieldFeedback issue={attempted&&gcsMeta.validation.components.required&&!scores[i]?{kind:"error",message:revisionText("displayText4", "Выберите ответ или NT.")}:undefined}/></label>)}</div>
       <div className="result"><span>{revisionText("resultLabel", "Результат")}</span><strong>{result}</strong></div>

       <button className="copy-button" disabled={!scores.every(Boolean)} onClick={copyResult}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?revisionText("copiedLabel", "Скопировано"):revisionText("copyLabel", "Копировать результат")}</button>
       <button className="copy-button" onClick={()=>setAttempted(true)}>{revisionText("calculateLabel", "Рассчитать")}</button>
 <button className="back reset-fields" onClick={()=>{setAttempted(false);setScores(["","",""]);setCopied(false);setCopyError(false);}}>{revisionText("resetLabel", "Сбросить поля")}</button>{copyError&&<p role="alert" className="copy-error">{revisionText("uiText2", "Не удалось скопировать текст. Проверьте разрешение доступа к буферу обмена.")}</p>}
       <p className="disclaimer">{gcsMeta.disclaimer}</p>
       <p className="disclaimer">{revisionText("uiText3", "Источник:")} <a href={gcsMeta.sourceUrl} target="_blank" rel="noopener noreferrer">{gcsMeta.sourceLabel}</a></p>
      </section>
     </>;
}
