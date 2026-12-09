import {UnitFieldFrame,UnitSuffix,numericInputStyle,parseDecimal,validateNumeric,FieldFeedback,type FieldIssue} from "../components/NumericInputWithUnit";
import QsofaTool from "./QsofaTool";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";
import { rass, rassSource, rassMeta } from "./rass";
import { calculateQsofa, qsofaSource, qsofaMeta } from "./qsofa";
import { qsofaTexts, type QsofaTexts } from "./qsofa-texts";

export type EarlyScale = "RASS" | "qSOFA";


function LegacyRassTool({kind,onBack,texts=qsofaTexts}:{kind:EarlyScale,onBack:()=>void,texts?:QsofaTexts}){
  const [rassScore,setRassScore]=useState<number|null>(null);
  const [resp,setResp]=useState("");
  const [sbp,setSbp]=useState("");
  const [mental,setMental]=useState<"normal"|"altered"|null>(null);
  const [copied,setCopied]=useState(false);
  const [copyError,setCopyError]=useState(false);
  const [attempted,setAttempted]=useState(false);
  const isRass=kind==="RASS";
  const meta=isRass?rassMeta:qsofaMeta;
  const rr=resp.trim()===""?null:parseDecimal(resp);
  const bp=sbp.trim()===""?null:parseDecimal(sbp);
  const validRR=validateNumeric(resp,qsofaMeta.validation.resp,true)?.kind!=="error";
  const validBP=validateNumeric(sbp,qsofaMeta.validation.sbp,true)?.kind!=="error";
  const issue=(raw:string,key:'resp'|'sbp'):FieldIssue|undefined=>validateNumeric(raw,qsofaMeta.validation[key],attempted);
  const missing:FieldIssue|undefined=attempted?{kind:"error",message:isRass?"Выберите вариант.":texts.missingOption}:undefined;
  const complete=validRR&&validBP&&mental!==null;
  const total=complete?calculateQsofa(rr!,bp!,mental==="altered"):null;
  const selected=rass.find(item=>item.score===rassScore);
  const result=isRass?(selected?`RASS: ${selected.score>0?"+":""}${selected.score} — ${selected.name.toLowerCase()}.`:""):(total===null?"":`qSOFA: ${total}/3 ${total===1?"балл":total===0?"баллов":"балла"} (ЧДД ${rr}/мин — ${rr!>=22?1:0}; САД ${bp} мм рт. ст. — ${bp!<=100?1:0}; изменение сознания — ${mental==="altered"?1:0}).`);
  const copy=async()=>{
    if(!result)return;
    try {
      await navigator.clipboard.writeText(result);
      setCopied(true);setCopyError(false);return;
    } catch {
      // The isolated revision frame may deny the asynchronous Clipboard API.
      const field=document.createElement("textarea");
      field.value=result;
      field.setAttribute("readonly","");
      field.style.position="fixed";
      field.style.left="0";
      field.style.top="0";
      field.style.opacity="0";
      document.body.appendChild(field);
      const previous=document.activeElement;
      let success=false;
      try {
        field.focus();field.select();field.setSelectionRange(0,result.length);
        success=document.execCommand("copy");
      } catch {} finally {
        field.remove();
        if(previous instanceof HTMLElement)previous.focus();
      }
      setCopied(success);setCopyError(!success);
    }
  };
  return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> Все шкалы</button>
    <div className="page-heading"><span className="overline">{meta.category}</span><h1>{meta.title}</h1><p className="muted">{meta.subtitle}</p></div>
    <section className="calculator">
      {isRass?<><div className="calchead"><div><span className="overline">{meta.shortTitle}</span><h2>{meta.cardTitle}</h2></div><div className="score">{rassScore===null?"—":rassScore>0?`+${rassScore}`:rassScore}</div></div>
        <p className="disclaimer">{meta.instruction}</p>
        <div className="scale-options" style={attempted&&rassScore===null?{outline:"1px solid #dc2626",borderRadius:8}:undefined}>{rass.map(item=><button key={item.score} type="button" aria-pressed={rassScore===item.score} className={"scale-option "+(rassScore===item.score?"active":"")} onClick={()=>{setRassScore(item.score);setCopied(false);setCopyError(false);}}><strong>{item.score>0?"+":""}{item.score}</strong><span><b>{item.name}</b><small>{item.detail}</small></span></button>)}</div>
        <FieldFeedback issue={rassMeta.validation.score.required&&rassScore===null?missing:undefined}/>
      </>:<><div className="calchead"><div><span className="overline">{meta.shortTitle}</span><h2>{meta.cardTitle}</h2></div><div className="score">{total===null?"—":total}<small>/3</small></div></div>
        <div className="gcsgrid"><label><span>{texts.respLabel}</span><UnitFieldFrame issue={issue(resp,'resp')}><input type="text" inputMode="numeric" style={numericInputStyle} value={resp} onChange={e=>{setResp(e.target.value);setCopied(false);}}/><UnitSuffix>1/мин</UnitSuffix></UnitFieldFrame><FieldFeedback issue={issue(resp,'resp')}/></label><label><span>{texts.sbpLabel}</span><UnitFieldFrame issue={issue(sbp,'sbp')}><input type="text" inputMode="numeric" style={numericInputStyle} value={sbp} onChange={e=>{setSbp(e.target.value);setCopied(false);}}/><UnitSuffix>мм рт. ст.</UnitSuffix></UnitFieldFrame><FieldFeedback issue={issue(sbp,'sbp')}/></label><label><span>{texts.mentalLabel}</span><select aria-invalid={attempted&&mental===null} style={attempted&&mental===null?{borderColor:"#dc2626"}:undefined} value={mental??""} onChange={e=>{setMental(e.target.value===""?null:e.target.value as "normal"|"altered");setCopied(false);}}><option value="">{texts.placeholder}</option><option value="normal">{texts.normalLabel}</option><option value="altered">{texts.alteredLabel}</option></select><FieldFeedback issue={qsofaMeta.validation.mental.required&&mental===null?missing:undefined}/></label></div>
        {(!validRR&&resp!==""||!validBP&&sbp!=="")&&<p role="alert" className="copy-error">{texts.invalidInput}</p>}
      </>}
      {result&&<><div className="result"><span>{isRass?"Результат":texts.resultLabel}</span><strong>{result}</strong></div>{!isRass&&complete&&<div className="interpretation"><span className="overline">{texts.interpretationLabel}</span><p>{total!>=2?texts.highRisk:texts.lowRisk}</p></div>}<button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?(isRass?"Скопировано":texts.copiedLabel):(isRass?"Копировать результат":texts.copyLabel)}</button></>}
      {!isRass&&<button className="copy-button" onClick={()=>setAttempted(true)}>{texts.calculateLabel}</button>}
      <button className="back reset-fields" onClick={()=>{setAttempted(false);setRassScore(null);setResp("");setSbp("");setMental(null);setCopied(false);setCopyError(false);}}>{isRass?"Сбросить поля":texts.resetLabel}</button>{copyError&&<p role="alert" className="copy-error">{isRass?"Не удалось скопировать результат.":texts.copyError} Выделите и скопируйте текст результата вручную.</p>}
      <p className="disclaimer">{meta.disclaimer}</p>
      <p className="disclaimer">Источник: {isRass?<a href={rassSource} target="_blank" rel="noopener noreferrer">{rassMeta.sourceLabel}</a>:<a href={qsofaSource} target="_blank" rel="noopener noreferrer">{qsofaMeta.sourceLabel}</a>}.</p>
    </section></>;
}

export default function EarlyScaleTool(props:{kind:EarlyScale,onBack:()=>void,texts?:QsofaTexts}) {
  return props.kind === "qSOFA" ? <QsofaTool onBack={props.onBack} texts={props.texts}/> : <LegacyRassTool {...props}/>;
}
