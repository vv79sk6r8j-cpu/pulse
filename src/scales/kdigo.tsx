import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const kdigoText = (key: keyof typeof catalog.KDIGO): string => revisionText(key, catalog.KDIGO[key]);
import {useState} from "react";
import {ArrowLeft} from "lucide-react";
import {UnitFieldFrame,UnitSuffix,numericInputStyle,unitSelectStyle,parseDecimal,validateNumeric,FieldFeedback} from "../components/NumericInputWithUnit";
export const kdigoMeta={shortTitle: kdigoText("shortTitle"),anthropometryValidationSource:"Soh et al., doi:10.1136/jech-2025-225333; provisional research anthropometry bounds, not ICU-specific; pending source and clinical review",validation:{c:{min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},b48:{min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},b7:{min:Number.MIN_VALUE,warnMin:8.8,warnMax:999},w:{min:Number.MIN_VALUE,warnMin:24.9,warnMax:453.6},vol:{min:0},h:{min:Number.MIN_VALUE}},validationSource:"SOFA-2 JAMA 2025 supplementary eTable 2 (joi250090supp2); research plausibility ranges, provisional nonblocking warnings",catalogDescription: kdigoText("catalogDescription")};
export function stageAKI(c:number,b48:number,b7:number,rate:number,h:number,rrt:boolean){
 const ratios=[b48,b7].filter(b=>Number.isFinite(b)&&b>0).map(b=>c/b);
 const ratio=ratios.length?Math.max(...ratios):NaN;
 const rise=b48>0&&c-b48>=26.5-1e-8;
 const acute=rise||ratio>=1.5;
 const cr=acute?(ratio>=3||c>=353.6?3:ratio>=2?2:1):0;
 const urine=rate>=0&&h>=6?(rate===0&&h>=12||rate<0.3&&h>=24?3:rate<0.5&&h>=12?2:rate<0.5?1:0):0;
 return {cr,urine,ratio,rise,stage:Math.max(cr,urine,rrt?3:0)};
}
export default function KdigoTool({onBack}:{onBack:()=>void}){
 const [v,setV]=useState<Record<string,string>>({}),[unit,setUnit]=useState("мкмоль/л"),[rrt,setRrt]=useState(""),[status,setStatus]=useState("");
 const n=(k:string)=>parseDecimal(v[k]??"");
 const factor=unit==="мг/дл"?88.4:1;
 const c=n("c")*factor,b48=n("b48")*factor,b7=n("b7")*factor,w=n("w"),vol=n("vol"),h=n("h");
 const rate=w>0&&vol>=0&&h>0?vol/w/h:NaN;
 const invalid=Object.entries(kdigoMeta.validation).some(([k,rule])=>validateNumeric(v[k]??'',rule,true)?.kind==='error');
 const r=stageAKI(c,b48,b7,rate,h,rrt==="yes");
 const complete=c>0&&b48>0&&b7>0&&Number.isFinite(rate)&&h>=24&&rrt!=="";
 const triggers=[r.rise?"Прирост креатинина ≥26,5 мкмоль/л за 48 ч":null,r.ratio>=1.5?"Креатинин ≥"+(r.ratio>=3?"3":r.ratio>=2?"2":"1,5")+" исходного уровня за 7 суток":null,r.cr===3&&c>=353.6?"Креатинин ≥353,6 мкмоль/л при остром повышении":null,r.urine?(rate===0&&h>=12?"Анурия ≥12 ч":r.urine===3?"Диурез <0,3 мл/кг/ч ≥24 ч":r.urine===2?"Диурез <0,5 мл/кг/ч ≥12 ч":"Диурез <0,5 мл/кг/ч ≥6 ч"):null,rrt==="yes"?"Начата ЗПТ по поводу ОПП":null].filter(Boolean).join("; ");
 const codes=[c>0&&(r.cr>0||b48>0&&b7>0)?"C"+r.cr:null,Number.isFinite(rate)&&(r.urine>0||h>=24)?"U"+r.urine:null].filter(Boolean).join(", ");
 const note="KDIGO: "+(r.stage?"ОПП, стадия "+(codes||String(r.stage))+(rrt==="yes"?"; ЗПТ — стадия 3":""):codes?codes+"; "+(complete?"критерии ОПП не выявлены":"недостаточно данных для исключения ОПП"):"недостаточно данных для оценки ОПП")+".";
 const [attempted,setAttempted]=useState(false);
 const field=(k:string,label:string,u:string,creat=false)=>{const issue=validateNumeric(v[k]??"",{...kdigoMeta.validation[k as keyof typeof kdigoMeta.validation],factor:creat?factor:1},attempted);return <label key={k}><span>{label}</span><UnitFieldFrame issue={issue}><input aria-invalid={issue?.kind==="error"} aria-label={label} inputMode="decimal" style={numericInputStyle} value={v[k]??""} onChange={e=>{setV(p=>({...p,[k]:e.target.value}));setStatus("");}}/>{creat?<select aria-label="Единицы креатинина" style={unitSelectStyle} value={unit} onChange={e=>{setUnit(e.target.value);setV(p=>({...p,c:"",b48:"",b7:""}));setStatus("");}}><option>мкмоль/л</option><option>мг/дл</option></select>:<UnitSuffix>{u}</UnitSuffix>}</UnitFieldFrame><FieldFeedback issue={issue}/></label>;};
 return <><button className="back reset-fields" onClick={onBack}><ArrowLeft size={17}/> Все инструменты</button><div className="page-heading"><h1>{kdigoText("title")}</h1><p>{kdigoText("subtitle")}</p></div><section className="calculator"><p className="disclaimer">{kdigoText("instruction")}</p><div className="gcsgrid">{field("c",kdigoText("currentCreatinine"),unit,true)}{field("b48",kdigoText("previousCreatinine"),unit,true)}{field("b7",kdigoText("baselineCreatinine"),unit,true)}{field("w",kdigoText("weight"),"кг")}{field("vol",kdigoText("urineVolume"),"мл")}{field("h",kdigoText("urineInterval"),"ч")}<label><span>Начата ЗПТ по поводу ОПП</span><select value={rrt} onChange={e=>{setRrt(e.target.value);setStatus("");}}><option value="">Неизвестно</option><option value="yes">Да</option><option value="no">Нет</option></select></label></div>{invalid?<p role="alert">{kdigoText("invalidInput")}</p>:<><div className="result"><strong>{note}</strong></div>{triggers&&<p>{triggers}</p>}<p>{Number.isFinite(rate)?"Диурез: "+rate.toFixed(3)+" мл/кг/ч. ":""}{r.cr?"Креатинин: стадия "+r.cr+". ":""}{r.urine?"Диурез: стадия "+r.urine+". ":""}{rrt==="yes"?"ЗПТ: стадия 3.":""}</p><button className="copy-button" onClick={async()=>{try{await navigator.clipboard.writeText(note);setStatus("Скопировано");}catch{setStatus("Ошибка копирования");}}}>{kdigoText("copyLabel")}</button></>}<button className="copy-button" onClick={()=>setAttempted(true)}>{kdigoText("calculateLabel")}</button><button className="back reset-fields" onClick={()=>{setAttempted(false);setV({});setRrt("");setStatus("");}}>{kdigoText("resetLabel")}</button><p role="status">{status}</p><p className="disclaimer">{kdigoText("disclaimer")} <a href="https://kdigo.org/guidelines/acute-kidney-injury/" target="_blank" rel="noreferrer">{kdigoText("sourceLabel")}</a></p></section></>;
}
