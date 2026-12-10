import {useEffect,useState,useRef} from "react";
import {homeCommunications} from "./django-navigation";
export default function SurveyPopup(){
 const [index,setIndex]=useState(0),[shown,setShown]=useState(false),[answer,setAnswer]=useState(""),[busy,setBusy]=useState(false),[error,setError]=useState("");
 const survey=homeCommunications.surveys?.[index];
 const dialog=useRef<HTMLDialogElement>(null);
 useEffect(()=>{setShown(false);setAnswer("");setError("");if(!survey)return;try{if(Number(localStorage.getItem("pulse-survey-dismiss-"+survey.id)||0)>Date.now()){setIndex(i=>i+1);return}}catch{}const timer=window.setTimeout(()=>setShown(true),survey.delay*1000);return()=>window.clearTimeout(timer)},[survey]);
 useEffect(()=>{const d=dialog.current;if(shown&&survey?.placement==="center"&&d&&!d.open)d.showModal();return()=>{if(d?.open)d.close()}},[shown,survey]);
 function dismiss(){if(survey)try{localStorage.setItem("pulse-survey-dismiss-"+survey.id,String(survey.repeatHours===0?Number.MAX_SAFE_INTEGER:Date.now()+(survey.repeatHours??24)*3600000))}catch{}setShown(false);setIndex(i=>i+1)}
 async function submit(){if(!survey||!answer||busy)return;setBusy(true);setError("");try{const r=await fetch("/surveys/"+survey.id+"/vote/",{method:"POST",credentials:"same-origin",headers:{"X-CSRFToken":homeCommunications.csrf||""},body:new URLSearchParams({answer})});if(!r.ok)throw Error();dismiss()}catch{setError("Не удалось отправить ответ. Попробуйте ещё раз.")}finally{setBusy(false)}}
 if(!survey||!shown)return null;
 const content=<><button type="button" className="survey-close" aria-label="Закрыть опрос" onClick={dismiss}>×</button><h2 id="survey-title">{survey.title}</h2><fieldset><legend>{survey.question}</legend>{survey.options.map(option=><label key={option}><input type="radio" name="survey-answer" checked={answer===option} onChange={()=>setAnswer(option)}/>{option}</label>)}</fieldset>{error&&<p role="alert">{error}</p>}<button type="button" disabled={!answer||busy} onClick={submit}>Ответить</button></>;
 return survey.placement==="center"?<dialog ref={dialog} className="pulse-survey" aria-labelledby="survey-title" onCancel={e=>{e.preventDefault();dismiss()}}>{content}</dialog>:<aside className="pulse-survey pulse-survey-corner" aria-labelledby="survey-title">{content}</aside>;
}
