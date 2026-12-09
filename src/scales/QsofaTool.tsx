import {UnitFieldFrame,UnitSuffix,numericInputStyle,parseDecimal,validateNumeric,FieldFeedback,type FieldIssue} from "../components/NumericInputWithUnit";
import { useState } from "react";
import { ArrowLeft, Check, Copy } from "lucide-react";
import { calculateQsofa, qsofaSource, qsofaMeta } from "./qsofa";
import catalog from "./qsofa.texts.json";
import { revisionText } from "./revision-text";

export default function QsofaTool({onBack,texts={}}:{onBack:()=>void,texts?:Partial<typeof catalog>}){
  const text = (key: keyof typeof catalog): string => revisionText(key, texts[key] || catalog[key]);
  const [resp,setResp]=useState("");
  const [sbp,setSbp]=useState("");
  const [mental,setMental]=useState<"normal"|"altered"|null>(null);
  const [copied,setCopied]=useState(false);
  const [copyError,setCopyError]=useState(false);
  const [attempted,setAttempted]=useState(false);
  const meta=qsofaMeta;
  const rr=resp.trim()===""?null:parseDecimal(resp);
  const bp=sbp.trim()===""?null:parseDecimal(sbp);
  const validRR=validateNumeric(resp,qsofaMeta.validation.resp,true)?.kind!=="error";
  const validBP=validateNumeric(sbp,qsofaMeta.validation.sbp,true)?.kind!=="error";
  const issue=(raw:string,key:'resp'|'sbp'):FieldIssue|undefined=>validateNumeric(raw,qsofaMeta.validation[key],attempted);
  const missing:FieldIssue|undefined=attempted?{kind:"error",message:text("missingOption")}:undefined;
  const complete=validRR&&validBP&&mental!==null;
  const total=complete?calculateQsofa(rr!,bp!,mental==="altered"):null;
  const result=total===null?"":`qSOFA: ${total}/3 ${text(total===1?"pointOne":total===0?"pointMany":"pointFew")} (${text("copyResp")} ${rr}/мин — ${rr!>=22?1:0}; ${text("copySbp")} ${bp} ${text("sbpUnit")} — ${bp!<=100?1:0}; ${text("copyMental")} — ${mental==="altered"?1:0}).`;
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
  return <><button className="back" onClick={onBack}><ArrowLeft size={17}/> {text("backLabel")}</button>
    <div className="page-heading"><span className="overline">{meta.category}</span><h1>{meta.title}</h1><p className="muted">{meta.subtitle}</p></div>
    <section className="calculator">
<div className="calchead"><div><span className="overline">{meta.shortTitle}</span><h2>{meta.cardTitle}</h2></div><div className="score">{total===null?"—":total}<small>/3</small></div></div>
        <div className="gcsgrid"><label><span>{text("respLabel")}</span><UnitFieldFrame issue={issue(resp,'resp')}><input type="text" inputMode="numeric" style={numericInputStyle} value={resp} onChange={e=>{setResp(e.target.value);setCopied(false);}}/><UnitSuffix>{text("respUnit")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={issue(resp,'resp')}/></label><label><span>{text("sbpLabel")}</span><UnitFieldFrame issue={issue(sbp,'sbp')}><input type="text" inputMode="numeric" style={numericInputStyle} value={sbp} onChange={e=>{setSbp(e.target.value);setCopied(false);}}/><UnitSuffix>{text("sbpUnit")}</UnitSuffix></UnitFieldFrame><FieldFeedback issue={issue(sbp,'sbp')}/></label><label><span>{text("mentalLabel")}</span><select aria-invalid={attempted&&mental===null} style={attempted&&mental===null?{borderColor:"#dc2626"}:undefined} value={mental??""} onChange={e=>{setMental(e.target.value===""?null:e.target.value as "normal"|"altered");setCopied(false);}}><option value="">{text("placeholder")}</option><option value="normal">{text("normalLabel")}</option><option value="altered">{text("alteredLabel")}</option></select><FieldFeedback issue={qsofaMeta.validation.mental.required&&mental===null?missing:undefined}/></label></div>
        {(!validRR&&resp!==""||!validBP&&sbp!=="")&&<p role="alert" className="copy-error">{text("invalidInput")}</p>}
      {result&&<><div className="result"><span>{text("resultLabel")}</span><strong>{result}</strong></div>{complete&&<div className="interpretation"><span className="overline">{text("interpretationLabel")}</span><p>{total!>=2?text("highRisk"):text("lowRisk")}</p></div>}<button className="copy-button" onClick={copy}>{copied?<Check size={18}/>:<Copy size={18}/>} {copied?(text("copiedLabel")):(text("copyLabel"))}</button></>}
      {<button className="copy-button" onClick={()=>setAttempted(true)}>{text("calculateLabel")}</button>}
      <button className="back reset-fields" onClick={()=>{setAttempted(false);setResp("");setSbp("");setMental(null);setCopied(false);setCopyError(false);}}>{text("resetLabel")}</button>{copyError&&<p role="alert" className="copy-error">{text("copyError")} {text("manualCopy")}</p>}
      <p className="disclaimer">{meta.disclaimer}</p>
      <p className="disclaimer">{text("sourcePrefix")} <a href={qsofaSource} target="_blank" rel="noopener noreferrer">{qsofaMeta.sourceLabel}</a>.</p>
    </section></>;
}
