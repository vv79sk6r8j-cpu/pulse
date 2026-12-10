import { feedbackOptions } from "./django-navigation";
import HomeCommunications from "./HomeCommunications";
import SurveyPopup from "./SurveyPopup";
import { useFavorites, favoriteKey } from "./favorites";
import { djangoShell, routes, initialPage, enabledSections, catalog, related, calculatorTexts } from "./django-navigation";
import KdigoTool, { kdigoMeta } from "./scales/kdigo";
import EarlyScaleTool from "./scales/ScaleTool";
import QsofaTool from "./scales/QsofaTool";
import { qsofaTexts } from "./scales/qsofa-texts";
import GcsTool, { gcsMeta } from "./scales/gcs";
import { rassMeta } from "./scales/rass";
import { qsofaMeta } from "./scales/qsofa";
import AsaTool, { asaMeta } from "./scales/asa";
import FourTool, { fourMeta } from "./scales/four";
import SofaTool, { sofaMeta } from "./scales/sofa";
import IbwTool, { ibwMeta } from "./calculators/ibw";
import RenalTool, { renalMeta } from "./calculators/renal";
import InfusionTool, { infusionMeta } from "./calculators/infusion";
import DocumentViewer, { documentTemplates, type DocumentId } from "./documents/DocumentViewer";
import PeArticle from "./PeArticle";
import { useState, useEffect } from "react";
import { BookOpen, Calculator, ClipboardList, FileText, Search, House, ArrowUpRight, Menu, X, ChevronRight, ShieldCheck, Copy, Check, ArrowLeft, MessageSquareWarning, Lightbulb, Send, ExternalLink, Star } from "lucide-react";

type Section = "Главная" | "Теория" | "Шкалы и расчёты" | "POCUS" | "Документы" | "Справочники";
type Page = Section | "GCS" | "RASS" | "qSOFA" | "ASA" | "FOUR" | "SOFA" | "IBW" | "Renal" | "Infusion" | "KDIGO" | DocumentId | "Feedback" | "Idea" | "PE";
function PocusIcon({size=24}:{size?:number|string}){return <svg width={size} height={size} viewBox="0 0 64 64" fill="none" stroke="currentColor" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M21 25Q32 17 43 25L42 33Q41 38 37 42L36 54Q32 59 28 54L27 42Q23 38 22 33Z"/><path d="M21.5 29Q32 22 42.5 29"/><path d="M32 44V49"/><path d="M32 56C32 65 15 61 15 52V46"/><path d="M18 18L11 7Q32 -2 53 7L46 18"/><path d="M24 11Q32 6 40 11"/><path d="M28 16Q32 13 36 16"/></svg>}

const sections = [
 {title:"Теория" as Exclude<Section,"Главная">,description:"Конспекты, клинические алгоритмы и рекомендации",icon:BookOpen},
 {title:"Шкалы и расчёты" as Exclude<Section,"Главная">,description:"Оценка состояния и клинические калькуляторы",icon:Calculator},
 {title:"POCUS" as Exclude<Section,"Главная">,description:"Протоколы ультразвукового обследования",icon:PocusIcon},
 {title:"Документы" as Exclude<Section,"Главная">,description:"Дневники, консультации и шаблоны",icon:FileText},
 {title:"Справочники" as Exclude<Section,"Главная">,description:"Краткие справочные материалы",icon:ClipboardList}
];
const navigation=[{title:"Главная" as Section,icon:House},...sections.map(s=>({title:s.title,icon:s.icon}))];

function Mark({size=36}:{size?:number}){return <svg width={size} height={size} viewBox="0 0 64 64" fill="none" aria-hidden="true"><rect width="64" height="64" rx="18" fill="#17485A"/><path d="M5 33h10c3 0 3-6 7-6s4 6 8 6h3l3 5 5-24 6 37 5-18h7" stroke="#71DED1" strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round"/></svg>}

function countLabel(count:number, forms:readonly [string,string,string]){
 const lastTwo=count%100, last=count%10;
 return `${count} ${forms[lastTwo>=11&&lastTwo<=14?2:last===1?0:last>=2&&last<=4?1:2]}`;
}

type SearchResult = {title:string;description:string;section:string;url:string};
function GlobalSearch({compact=false}:{compact?:boolean}){
 const [query,setQuery]=useState("");
 const [namespace,setNamespace]=useState("");
 const [results,setResults]=useState<SearchResult[]>([]);
 const [status,setStatus]=useState("idle");
 const [expanded,setExpanded]=useState(false);
 useEffect(()=>{
  if(!query.trim()){setResults([]);setStatus("idle");return;}
  const controller=new AbortController();
  setStatus("loading");setResults([]);
  const timer=window.setTimeout(async()=>{
   try{
    const response=await fetch("/search/?"+new URLSearchParams({q:query.trim(),section:namespace}),{signal:controller.signal});
    if(!response.ok)throw Error("Search unavailable");
    const data=await response.json();
    if(!controller.signal.aborted){setResults(data.results);setStatus("ready");}
   }catch{if(!controller.signal.aborted)setStatus("error");}
  },300);
  return ()=>{window.clearTimeout(timer);controller.abort();};
 },[query,namespace]);
 return <div className={compact?"global-search-header"+(expanded?" expanded":""):"global-search-home"} onKeyDown={e=>{if(e.key==="Escape"){setExpanded(false);setQuery("");}}}>
  {compact&&<button type="button" className="global-search-toggle" aria-label={expanded?"Закрыть глобальный поиск":"Открыть глобальный поиск"} aria-expanded={expanded} onClick={()=>{setExpanded(!expanded);if(expanded)setQuery("");}}>{expanded?<X size={20}/>:<Search size={20}/>}</button>}
  <div className="global-search-panel">
  <label className="search" style={{margin:0}}><Search size={19}/><input maxLength={200} value={query} onChange={e=>setQuery(e.target.value)} placeholder="Поиск по PULSE" aria-label={compact?"Глобальный поиск в шапке":"Глобальный поиск"}/>{query&&<button type="button" aria-label="Очистить поиск" onClick={()=>setQuery("")}><X size={17}/></button>}</label>
  {query.trim()&&<div className="tool-list" style={compact?{position:"absolute",right:0,top:"100%",width:"min(360px,85vw)",maxHeight:"60vh",overflowY:"auto",zIndex:30,background:"#102c38",padding:8,borderRadius:12}:{marginTop:12}}>
   <select className="global-search-filter" aria-label="Раздел поиска" value={namespace} onChange={e=>setNamespace(e.target.value)}><option value="">Все разделы</option>{[["clinical_content","Теория"],["calculators","Шкалы и расчёты"],["pocus","POCUS"],["documents","Документы"],["references","Справочники"]].filter(([,label])=>enabledSections.has(label)).map(([key,label])=><option key={key} value={key}>{label}</option>)}</select>
   <div role="status">{status==="loading"?"Поиск…":status==="error"?"Поиск временно недоступен":status==="ready"?results.length?"Найдено: "+results.length:"Ничего не найдено":""}</div>
   {results.map(item=><a className="tool-row" href={item.url} key={item.url}><span className="tool-copy"><strong>{item.title}</strong><small>{item.section} · {item.description}</small></span><ChevronRight size={20}/></a>)}
  </div>}
 </div></div>;
}

export default function App(){
 const favorites=useFavorites();
 const materials=Object.values(catalog).flat();
 const currentMaterial=materials.find(m=>m.url===window.location.pathname);
 const savedMaterials=materials.filter(m=>favorites.keys.includes(favoriteKey(m)));
 const catalogRows=(namespace:string,search:string="")=>(catalog[namespace]||[]).filter(m=>(m.title+" "+m.description).toLocaleLowerCase("ru").includes(search.trim().toLocaleLowerCase("ru"))).map(m=>{
  const active=favorites.keys.includes(favoriteKey(m));
  return <div className="favorite-row" key={favoriteKey(m)}><a className="tool-row" href={m.url}><span className="tool-copy"><strong>{m.title}</strong><small>{m.description}</small></span></a><button type="button" className="favorite-toggle" aria-label={(active?"Удалить из избранного: ":"Добавить в избранное: ")+m.title} aria-pressed={active} onClick={()=>favorites.toggle(m)}><Star size={20} fill={active?"currentColor":"none"}/></button><a className="favorite-open" href={m.url} aria-label={"Открыть "+m.title}><ChevronRight size={20}/></a></div>;
 });

 const [page,setPage]=useState<Page>(djangoShell ? initialPage as Page : "Главная");
 const [query,setQuery]=useState("");
 const [menuOpen,setMenuOpen]=useState(false);
 useEffect(()=>{if(!menuOpen)return;const close=(event:KeyboardEvent)=>{if(event.key==="Escape")setMenuOpen(false);};window.addEventListener("keydown",close);return ()=>window.removeEventListener("keydown",close);},[menuOpen]);
 const categories=["Новый функционал","Калькуляторы и шкалы","Клинические материалы","Документы","Дизайн и удобство использования","Другое"];
 const [category,setCategory]=useState("");
 const [categoryOpen,setCategoryOpen]=useState(false);
 const idea=page==="Idea";
 const [feedbackAttempted,setFeedbackAttempted]=useState(false);
 const [feedbackTitle,setFeedbackTitle]=useState("");
 const [feedbackDescription,setFeedbackDescription]=useState("");
 const [feedbackContact,setFeedbackContact]=useState("");
 const [feedbackState,setFeedbackState]=useState<"idle"|"sending"|"success"|"error">("idle");
 const section:Section=(page==="GCS"||page==="RASS"||page==="qSOFA"||page==="ASA"||page==="FOUR"||page==="SOFA"||page==="IBW"||page==="Renal"||page==="Infusion"||page==="KDIGO")?"Шкалы и расчёты":page==="PE"?"Теория":(page==="Feedback"||idea)?"Главная":(page==="preoperative-questionnaire"||page==="preoperative-examination"||page==="anesthesia-preparation")?"Документы":page;
 const filtered=sections.filter(s=>!djangoShell||enabledSections.has(s.title)).filter(s=>(s.title+" "+s.description).toLocaleLowerCase("ru").includes(query.toLocaleLowerCase("ru")));
 const legacyArticles=[{title:"Тромбоэмболия лёгочной артерии (ТЭЛА)",description:"Диагностика, оценка риска, антикоагуляция и реперфузионная терапия",keywords:"ТЭЛА тромбоэмболия легочной артерии PE PESI Wells Geneva"}];
 const articles=djangoShell?(catalog.clinical_content||[]).map(m=>({title:m.title==="PE"?legacyArticles[0].title:m.title,description:m.description||legacyArticles[0].description,keywords:legacyArticles[0].keywords})):legacyArticles;
 const filteredArticles=articles.filter(a=>(a.title+" "+a.description+" "+a.keywords).toLocaleLowerCase("ru").includes(query.toLocaleLowerCase("ru")));
 const legacyScales=[{title:"Шкала комы Глазго (GCS)",description:gcsMeta.catalogDescription,status:"Доступно",page:"GCS" as Page},{title:"RASS",description:rassMeta.catalogDescription,status:"Доступно",page:"RASS" as Page},{title:"qSOFA",description:qsofaMeta.catalogDescription,status:"Доступно",page:"qSOFA" as Page},{title:"ASA",description:asaMeta.catalogDescription,status:"Доступно",page:"ASA" as Page},{title:"FOUR",description:fourMeta.catalogDescription,status:"Доступно",page:"FOUR" as Page},{title:"SOFA",description:sofaMeta.catalogDescription,status:"Доступно",page:"SOFA" as Page},{title:"Идеальная масса тела (IBW)",description:ibwMeta.catalogDescription,status:"Доступно",page:"IBW" as Page},{title:renalMeta.title,description:renalMeta.catalogDescription,keywords:renalMeta.keywords,status:"Доступно",page:"Renal" as Page},{title:"Скорость инфузии",description:infusionMeta.catalogDescription,status:"Доступно",page:"Infusion" as Page},{title:"Критерии острого повреждения почек (KDIGO)",description:kdigoMeta.catalogDescription,status:"Доступно",page:"KDIGO" as Page}];
 const scales=djangoShell?(catalog.calculators||[]).flatMap(m=>{const s=legacyScales.find(s=>s.page===m.key);return s?[{...s,title:m.title===m.key?s.title:m.title,description:m.description||s.description}]:[]}):legacyScales;
 const visibleDocuments=djangoShell?(catalog.documents||[]).flatMap(m=>{const d=documentTemplates.find(d=>d.id===m.key);return d?[{...d,title:m.title===m.key?d.title:m.title}]:[]}):documentTemplates;
 const filteredScales=scales.filter(s=>(s.title+" "+s.description+" "+("keywords" in s?s.keywords:"")).toLocaleLowerCase("ru").includes(query.toLocaleLowerCase("ru")));
 const catalogs:Record<Exclude<Section,"Главная">,{items:readonly unknown[];forms:readonly [string,string,string]}>={
  "Теория":{items:djangoShell?(catalog.clinical_content||[]):articles,forms:["статья","статьи","статей"]},
  "Шкалы и расчёты":{items:djangoShell?(catalog.calculators||[]):scales.filter(s=>s.status==="Доступно"),forms:["инструмент","инструмента","инструментов"]},
  "Документы":{items:djangoShell?(catalog.documents||[]):visibleDocuments,forms:["шаблон","шаблона","шаблонов"]},
  "POCUS":{items:djangoShell?(catalog.pocus||[]):[],forms:["протокол","протокола","протоколов"]},
  "Справочники":{items:djangoShell?(catalog.references||[]):[],forms:["справочник","справочника","справочников"]}
 };
 const go=(next:Page)=>{if(feedbackState==="sending")return;if(djangoShell&&routes[next]){window.location.assign(routes[next]);return;}if(next!==page&&(next==="Feedback"||next==="Idea")){setFeedbackTitle("");setFeedbackDescription("");setFeedbackContact("");setCategory("");setCategoryOpen(false);setFeedbackAttempted(false);setFeedbackState("idle");}setPage(next);setMenuOpen(false);setQuery("");window.scrollTo({top:0,behavior:"smooth"});};
 const submitFeedback=async(e:React.FormEvent<HTMLFormElement>)=>{e.preventDefault();if(feedbackState==="sending")return;setFeedbackAttempted(true);if(idea&&!category){setCategoryOpen(true);document.getElementById("idea-category-trigger")?.focus();return;}if(!feedbackTitle.trim()||!feedbackDescription.trim())return;const endpoint="https://pulse-feedback.s78cj9knjj.workers.dev";if(!endpoint){setFeedbackState("error");return;}setFeedbackState("sending");const controller=new AbortController();const timeout=window.setTimeout(()=>controller.abort(),15000);try{const response=await fetch(endpoint,{signal:controller.signal,method:"POST",headers:{"Content-Type":"text/plain;charset=UTF-8"},body:JSON.stringify({type:idea?"idea":"error",category:idea?category:undefined,title:feedbackTitle.trim(),description:feedbackDescription.trim(),contact:feedbackContact.trim(),page:window.location.href})});if(!response.ok)throw Error("Feedback unavailable");setFeedbackState("success");setFeedbackAttempted(false);setFeedbackTitle("");setFeedbackDescription("");setFeedbackContact("");setCategory("");setCategoryOpen(false);}catch{setFeedbackState("error");}finally{window.clearTimeout(timeout);}};

 const embeddedShell=djangoShell;
 return <div className={embeddedShell?"pulse-content":"app"}>
  {!embeddedShell&&<>
  <a className="skip" href="#content">К содержанию</a>
  {menuOpen&&<button className="scrim" aria-label="Закрыть меню" onClick={()=>setMenuOpen(false)}/>}
  <aside id="pulse-sidebar" className={"sidebar "+(menuOpen?"open":"")}>
   <div className="brand"><svg className="sidebar-wordmark" viewBox="0 0 238 55" role="img" aria-label="PULSE — ANAESTHESIA & INTENSIVE CARE"><path d="M2 29 H12 Q16 29 18 25 Q22 18 26 29 H32 L37 35 L43 8 L50 47 L56 29 H66 Q70 29 74 24 Q78 20 82 29 H88" fill="none" stroke="#71DED1" strokeWidth="2.7" strokeLinecap="round" strokeLinejoin="round"/><text x="98" y="31" fill="#FFFFFF" fontSize="28" fontWeight="750" letterSpacing="2.3">PULSE</text><text x="99" y="45" fill="#91B7C2" fontSize="7.1" letterSpacing=".62">ANAESTHESIA &amp; INTENSIVE CARE</text></svg><button className="close-menu" aria-label="Закрыть меню" onClick={()=>setMenuOpen(false)}><X size={20}/></button></div>
   <div className="nav-label">РАЗДЕЛЫ</div>
   <nav aria-label="Основная навигация">{navigation.filter(item=>!djangoShell||enabledSections.has(item.title)).map(item=><button key={item.title} className={"nav-link "+((page!=="Feedback"&&!idea&&section===item.title)?"selected":"")} onClick={()=>go(item.title)}><item.icon size={19}/><span>{item.title}</span>{(page!=="Feedback"&&!idea&&section===item.title)&&<span className="nav-dot"/>}</button>)}</nav>
   <div className="sidebar-bottom">{djangoShell&&<>{feedbackOptions.errors&&<a className="nav-link" href="/feedback/error/"><MessageSquareWarning size={18}/> Сообщить об ошибке</a>}{feedbackOptions.ideas&&<a className="nav-link" href="/feedback/idea/"><Lightbulb size={18}/> Предложить идею</a>}</>}{!djangoShell&&<><button className={"nav-link "+(page==="Feedback"?"selected":"")} onClick={()=>go("Feedback")}><MessageSquareWarning size={18}/> Сообщить об ошибке</button><button className={"nav-link "+(idea?"selected":"")} onClick={()=>go("Idea")}><Lightbulb size={18}/> Предложить идею</button></>}<a href="https://t.me/a_alenchyk" target="_blank" rel="noopener noreferrer" className="sidebar-contact"><Send size={17}/> Контакты · Telegram <ExternalLink size={14}/></a><div className="sidebar-note"><ShieldCheck size={16}/> Для медицинских специалистов</div></div>
  </aside>
  </>}
  <div className={embeddedShell?"pulse-content-workspace":"workspace"}>
   {!embeddedShell&&<>
   <div className="topbar"><button className="menu-toggle" aria-controls="pulse-sidebar" aria-expanded={menuOpen} aria-label="Открыть меню" onClick={()=>setMenuOpen(true)}><Menu size={22}/></button><button className="top-mark" aria-label="На главную" onClick={()=>go("Главная")}><Mark size={30}/></button><div className="breadcrumbs">{page==="Главная"?<span aria-current="page">Главная</span>:<button onClick={()=>go("Главная")}>Главная</button>}{page!=="Главная"&&<><ChevronRight size={14}/>{page==="Feedback"||idea?<span aria-current="page">{idea?"Предложить идею":"Сообщить об ошибке"}</span>:page===section?<span aria-current="page">{section}</span>:<button onClick={()=>go(section)}>{section}</button>}</>}{(page==="GCS"||page==="RASS"||page==="qSOFA"||page==="ASA"||page==="FOUR"||page==="SOFA"||page==="IBW"||page==="Renal"||page==="Infusion"||page==="KDIGO")&&<><ChevronRight size={14}/><span>{{GCS:gcsMeta,RASS:rassMeta,qSOFA:qsofaMeta,ASA:asaMeta,FOUR:fourMeta,SOFA:sofaMeta,IBW:ibwMeta,Renal:renalMeta,Infusion:infusionMeta,KDIGO:kdigoMeta}[page].shortTitle}</span></>}{page==="PE"&&<><ChevronRight size={14}/><span>ТЭЛА</span></>}{(page==="preoperative-questionnaire"||page==="preoperative-examination"||page==="anesthesia-preparation")&&<><ChevronRight size={14}/><span>{documentTemplates.find(d=>d.id===page)?.title}</span></>}</div>{djangoShell&&currentMaterial&&<button type="button" className="favorite-toggle" aria-label={favorites.keys.includes(favoriteKey(currentMaterial))?"Удалить из избранного":"Добавить в избранное"} aria-pressed={favorites.keys.includes(favoriteKey(currentMaterial))} onClick={()=>favorites.toggle(currentMaterial)}><Star size={20} fill={favorites.keys.includes(favoriteKey(currentMaterial))?"currentColor":"none"}/></button>}{djangoShell&&page!=="Главная"&&<GlobalSearch compact/>}<span className="version">{djangoShell?"v0.5 · dev":"v0.4"}</span></div>
   </>}
   <div className={embeddedShell?"pulse-content-body":"legacy-main"} id={embeddedShell?undefined:"content"}>
    {page==="Главная"&&<>
     <SurveyPopup/>
     <section className="hero"><div><div className="hero-kicker"><span className="status-dot"/> КЛИНИЧЕСКАЯ ПЛАТФОРМА</div><h1>PULSE — знания и инструменты под рукой</h1><p>Рабочее пространство для анестезиологии и интенсивной терапии.</p></div><div className="hero-visual"><Mark size={72}/><span>PULSE</span></div></section>
     <HomeCommunications/>


     {djangoShell&&<GlobalSearch/>}
     {djangoShell&&savedMaterials.length>0&&<section className="favorites-list"><h2>Избранное</h2>{savedMaterials.map(m=><div className="favorite-row" key={favoriteKey(m)}><a className="tool-row" href={m.url}><span className="tool-copy"><strong>{m.title}</strong><small>{m.description}</small></span></a><button type="button" className="favorite-toggle" aria-label={"Удалить из избранного: "+m.title} aria-pressed={true} onClick={()=>favorites.toggle(m)}><Star size={20} fill="currentColor"/></button><a className="favorite-open" href={m.url} aria-label={"Открыть "+m.title}><ChevronRight size={20}/></a></div>)}</section>}
     <div className="section-heading"><div><span className="overline">НАВИГАЦИЯ</span><h2>Разделы платформы</h2></div><span className="muted-label">{countLabel(filtered.length,["направление","направления","направлений"])}</span></div>
     {!djangoShell&&<label className="search"><Search size={19}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Поиск по разделам..." aria-label="Поиск по разделам"/>{query&&<button aria-label="Очистить поиск" onClick={()=>setQuery("")}><X size={17}/></button>}</label>}
     <div className="cards">{filtered.map(s=>{const catalog=catalogs[s.title];const ready=catalog.items.length>0;return <button key={s.title} className={"sectioncard "+(ready?"sectioncard-ready":"sectioncard-soon")} onClick={()=>go(s.title)}><div className="card-top"><span className="card-icon"><s.icon size={23}/></span><ArrowUpRight size={19}/></div><strong>{s.title}</strong><p>{s.description}</p><span className={"card-status "+(ready?"card-status-ready":"card-status-soon")}><span className="status-indicator"/>{ready?`Доступно · ${countLabel(catalog.items.length,catalog.forms)}`:"Скоро"}</span></button>})}</div>
     {filtered.length===0&&<div className="empty">По запросу ничего не найдено.</div>}
    </>}
    {(page==="Feedback"||idea)&&<><div className="page-heading"><span className="overline">ОБРАТНАЯ СВЯЗЬ</span><h1>{idea?"Предложить идею":"Сообщить об ошибке"}</h1><p className="muted">{idea?"Помогите сделать PULSE лучше! Расскажите, какой функционал или материал вы хотели бы видеть на платформе.":"Опишите неточность в расчёте, тексте или работе сайта. Не отправляйте персональные данные пациентов."}</p></div><form className="feedback-form" onSubmit={submitFeedback} noValidate aria-busy={feedbackState==="sending"}><fieldset disabled={feedbackState==="sending"} style={{display:"contents",border:0,padding:0,margin:0}}> {idea&&<div className="feedback-category" onBlur={e=>{if(!e.currentTarget.contains(e.relatedTarget))setCategoryOpen(false)}} onKeyDown={e=>{if(e.key==="Escape"){setCategoryOpen(false);document.getElementById("idea-category-trigger")?.focus();}}}><span id="idea-category-label">Категория предложения *</span><button id="idea-category-trigger" type="button" className="feedback-category-trigger" aria-labelledby="idea-category-label idea-category-value" aria-invalid={feedbackAttempted&&!category} style={feedbackAttempted&&!category?{borderColor:"#ff8585"}:undefined} aria-expanded={categoryOpen} aria-controls={categoryOpen?"idea-category-options":undefined} onClick={()=>setCategoryOpen(v=>!v)}><span id="idea-category-value" style={{color:category?undefined:"#7e9ca7"}}>{category||"Выберите категорию"}</span><ChevronRight size={18} className={categoryOpen?"category-chevron open":"category-chevron"}/></button>{feedbackAttempted&&!category&&<span role="alert" style={{color:"#ff8585"}}>Выберите категорию предложения</span>}{categoryOpen&&<div id="idea-category-options" className="feedback-category-options" role="group" aria-labelledby="idea-category-label">{categories.map(item=><button type="button" key={item} aria-pressed={category===item} onClick={()=>{setCategory(item);setCategoryOpen(false);setFeedbackState("idle");document.getElementById("idea-category-trigger")?.focus();}}><span>{item}</span>{category===item&&<Check size={17}/>}</button>)}</div>}</div>}<label>{idea?"Название идеи *":"Краткий заголовок"}<input required aria-invalid={feedbackAttempted&&!feedbackTitle.trim()} style={feedbackAttempted&&!feedbackTitle.trim()?{borderColor:"#ff8585"}:undefined} maxLength={120} value={feedbackTitle} onChange={e=>{setFeedbackTitle(e.target.value);setFeedbackState("idle")}} placeholder={idea?"Кратко опишите предложение":"Например: Ошибка в шкале GCS"}/>{feedbackAttempted&&!feedbackTitle.trim()&&<span role="alert" style={{color:"#ff8585"}}>Введите заголовок</span>}</label><label>{idea?"Описание идеи *":"Описание"}<textarea required aria-invalid={feedbackAttempted&&!feedbackDescription.trim()} style={feedbackAttempted&&!feedbackDescription.trim()?{borderColor:"#ff8585"}:undefined} rows={6} maxLength={4000} value={feedbackDescription} onChange={e=>{setFeedbackDescription(e.target.value);setFeedbackState("idle")}} placeholder={idea?"Расскажите подробнее о вашей идее":"Что произошло и как воспроизвести ошибку?"}/>{feedbackAttempted&&!feedbackDescription.trim()&&<span role="alert" style={{color:"#ff8585"}}>Введите описание</span>}</label><label>Контакты (необязательно)<input maxLength={200} value={feedbackContact} onChange={e=>{setFeedbackContact(e.target.value);setFeedbackState("idle")}} placeholder="Telegram или email"/></label><p className="disclaimer">Заголовок и описание могут быть опубликованы в открытом репозитории PULSE. Контакты передаются только для уведомления владельца через Telegram и не сохраняются в GitHub. Не указывайте персональные или медицинские данные третьих лиц.</p><button className="copy-button" disabled={feedbackState==="sending"} type="submit"><Send size={18}/>{feedbackState==="sending"?"Отправка…":idea?"Отправить предложение":"Отправить"}</button>{feedbackState==="sending"&&<p role="status">Отправляем сообщение…</p>}{feedbackState==="success"&&<p role="status" className="feedback-success">Сообщение отправлено. Спасибо!</p>}{feedbackState==="error"&&<p role="alert" className="copy-error">Не удалось подтвердить отправку за отведённое время или сервис недоступен. Данные сохранены в форме. Перед повторной отправкой уточните получение через Telegram, чтобы избежать дублей.</p>}</fieldset></form></>}
    {page!=="Главная"&&page!=="Feedback"&&page!=="Idea"&&page!=="PE"&&<>{page!=="GCS"&&page!=="RASS"&&page!=="qSOFA"&&page!=="ASA"&&page!=="FOUR"&&page!=="SOFA"&&page!=="IBW"&&page!=="Renal"&&page!=="Infusion"&&page!=="KDIGO"&&page!=="preoperative-questionnaire"&&page!=="preoperative-examination"&&page!=="anesthesia-preparation"&&<div className="page-heading"><span className="overline">РАЗДЕЛ PULSE</span><h1>{page}</h1><p className="muted">{page==="Шкалы и расчёты"?"Клинические шкалы и калькуляторы":page==="Теория"?"Статьи и учебно-справочные материалы с обязательным указанием источника.":"Материалы раздела будут появляться по мере проверки и публикации."}</p></div>}
     {page==="Теория"&&<><label className="search"><Search size={19}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Поиск по статьям..." aria-label="Поиск по статьям"/>{query&&<button aria-label="Очистить поиск" onClick={()=>setQuery("")}><X size={17}/></button>}</label><div className="tool-list">{djangoShell?catalogRows("clinical_content",query):filteredArticles.map(a=><button className="tool-row" key={a.title} onClick={()=>go("PE")}><span className="card-icon"><BookOpen size={22}/></span><span className="tool-copy"><strong>{a.title}</strong><small>{a.description}</small></span><ChevronRight size={20}/></button>)}</div>{(djangoShell?catalogRows("clinical_content",query).length===0:filteredArticles.length===0)&&<div className="empty">Статьи по запросу не найдены.</div>}</>}
     {page==="Документы"&&<><label className="search"><Search size={19}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Поиск по документам..." aria-label="Поиск по документам"/>{query&&<button aria-label="Очистить поиск" onClick={()=>setQuery("")}><X size={17}/></button>}</label><div className="tool-list">{djangoShell?catalogRows("documents",query):visibleDocuments.filter(d=>d.title.toLocaleLowerCase("ru").includes(query.trim().toLocaleLowerCase("ru"))).map(d=><button className="tool-row" key={d.id} onClick={()=>go(d.id)}><span className="card-icon"><FileText size={22}/></span><span className="tool-copy"><strong>{d.title}</strong><small>PDF · скачать документ</small></span><ChevronRight size={20}/></button>)}</div>{(djangoShell?catalogRows("documents",query).length===0:!visibleDocuments.some(d=>d.title.toLocaleLowerCase("ru").includes(query.trim().toLocaleLowerCase("ru"))))&&<div className="empty">Документы не найдены.</div>}</>}
     {(page==="preoperative-questionnaire"||page==="preoperative-examination"||page==="anesthesia-preparation")&&<DocumentViewer id={page} onBack={()=>go("Документы")}/>}
     {page==="Шкалы и расчёты"&&<>
      <label className="search"><Search size={19}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Поиск по шкалам..." aria-label="Поиск по шкалам"/>{query&&<button aria-label="Очистить поиск" onClick={()=>setQuery("")}><X size={17}/></button>}</label>
      <div className="tool-list">{djangoShell?catalogRows("calculators",query):filteredScales.map(s=><button className="tool-row" key={s.title} onClick={()=>go(s.page)}><span className="card-icon"><Calculator size={22}/></span><span className="tool-copy"><strong>{s.title}</strong><small>{s.description}</small></span><span className="available">{s.status}</span><ChevronRight size={20}/></button>)}</div>
      {(djangoShell?catalogRows("calculators",query).length===0:filteredScales.length===0)&&<div className="empty">Шкалы по запросу не найдены.</div>}
     </>}
     {page==="RASS"&&<EarlyScaleTool key={page} kind={page} texts={qsofaTexts} onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="qSOFA"&&<QsofaTool texts={calculatorTexts} onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="ASA"&&<AsaTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="FOUR"&&<FourTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="SOFA"&&<SofaTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="IBW"&&<IbwTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="Renal"&&<RenalTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="Infusion"&&<InfusionTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="KDIGO"&&<KdigoTool onBack={()=>go("Шкалы и расчёты")}/>}
     {page==="GCS"&&<GcsTool onBack={()=>go("Шкалы и расчёты")}/>}
     {djangoShell&&(page==="POCUS"||page==="Справочники")&&<><label className="search"><Search size={19}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Поиск по разделу..." aria-label="Поиск по разделу"/>{query&&<button aria-label="Очистить поиск" onClick={()=>setQuery("")}><X size={17}/></button>}</label><div className="tool-list">{catalogRows(page==="POCUS"?"pocus":"references",query)}</div>{query.trim()&&catalogRows(page==="POCUS"?"pocus":"references",query).length===0&&<div className="empty">Материалы по запросу не найдены.</div>}</>}
     {!(djangoShell&&(page==="POCUS"||page==="Справочники")&&(catalog[page==="POCUS"?"pocus":"references"]||[]).length>0)&&page!=="Шкалы и расчёты"&&page!=="GCS"&&page!=="RASS"&&page!=="qSOFA"&&page!=="ASA"&&page!=="FOUR"&&page!=="SOFA"&&page!=="IBW"&&page!=="Renal"&&page!=="Infusion"&&page!=="KDIGO"&&page!=="preoperative-questionnaire"&&page!=="preoperative-examination"&&page!=="anesthesia-preparation"&&page!=="Документы"&&page!=="Теория"&&<div className="coming"><div className="card-icon"><BookOpen size={20}/></div><div><strong>Материалы готовятся</strong><p>В этом разделе появятся проверенные материалы с источниками и датой актуализации.</p></div></div>}
    </>}
    {page==="PE"&&<><button className="back" onClick={()=>go("Теория")}><ArrowLeft size={17}/> Все статьи</button><PeArticle/></>}
    {djangoShell&&related.length>0&&<section className="tool-list"><h2>{page==="PE"?"Клинические инструменты":"Связанные материалы"}</h2>{related.map(m=><a className="tool-row" key={m.url} href={m.url}><span>{m.title}{m.description&&<small style={{display:"block"}}>{m.description}</small>}</span></a>)}</section>}
    {!embeddedShell&&<footer><div>© PULSE · Справочный инструмент для медицинских специалистов. Не заменяет клиническое решение.</div><div className="footer-links">{djangoShell&&<>{feedbackOptions.errors&&<a href="/feedback/error/">Сообщить об ошибке</a>}{feedbackOptions.ideas&&<a href="/feedback/idea/">Предложить идею</a>}</>}{!djangoShell&&<button onClick={()=>go("Feedback")}>Сообщить об ошибке</button>}<a href="https://t.me/a_alenchyk" target="_blank" rel="noopener noreferrer">Контакты · Telegram</a></div></footer>}
   </div>
  </div>
  {!embeddedShell&&<nav className="mobile-nav" aria-label="Быстрая навигация">{[navigation[0],navigation[2],navigation[3],navigation[4]].filter(item=>!djangoShell||enabledSections.has(item.title)).map(item=><button key={item.title} className={(page!=="Feedback"&&!idea&&section===item.title)?"selected":""} onClick={()=>go(item.title)}><item.icon size={21}/><span>{item.title==="Шкалы и расчёты"?"Шкалы":item.title}</span></button>)}<button className={menuOpen?"selected":""} aria-controls="pulse-sidebar" aria-expanded={menuOpen} onClick={()=>setMenuOpen(true)}><Menu size={21}/><span>Ещё</span></button></nav>}
 </div>;
}