import {useState,useRef,useEffect} from "react";
import {homeCommunications} from "./django-navigation";

function record(module:string,id:number,kind:string){
 void fetch("/communications/"+module+"/"+id+"/event/",{method:"POST",credentials:"same-origin",keepalive:true,headers:{"X-CSRFToken":homeCommunications.csrf||""},body:new URLSearchParams({kind})}).catch(()=>{});
}
export default function HomeCommunications(){
 const banners=homeCommunications.banners||[], stories=homeCommunications.stories||[];
 const [banner,setBanner]=useState(0),[story,setStory]=useState<number|null>(null);
 const dialog=useRef<HTMLDialogElement>(null);
 const trigger=useRef<HTMLButtonElement|null>(null);
 const item=banners[banner], current=story===null?null:stories[story];
 useEffect(()=>{if(item)record("banners",item.id,"view")},[item]);
 useEffect(()=>{if(current)record("stories",current.id,"view")},[current]);
 useEffect(()=>{const d=dialog.current;if(current&&d&&!d.open)d.showModal();if(!current&&d?.open)d.close()},[current]);
 function close(){setStory(null);trigger.current?.focus()}
 return <>
 {item&&<section aria-label="Объявления" className="pulse-banners" aria-roledescription="карусель">
 <article key={item.id} className={"pulse-banner pulse-banner-"+item.format+(item.presentation==="image"?" pulse-banner-image":"")}>{item.image&&<img src={item.image} alt={item.presentation==="image"?item.title:""}/>}<div>{item.presentation!=="image"||!item.image?<><h2>{item.title}</h2><p>{item.body}</p></>:null}{item.url&&<a href={item.url} onClick={()=>record("banners",item.id,"click")}>Подробнее</a>}</div></article>
 {banners.length>1&&<div className="pulse-carousel-controls"><button type="button" aria-label="Предыдущий баннер" onClick={()=>setBanner(i=>(i+banners.length-1)%banners.length)}>‹</button><span aria-live="polite">{banner+1} / {banners.length}</span><button type="button" aria-label="Следующий баннер" onClick={()=>setBanner(i=>(i+1)%banners.length)}>›</button></div>}</section>}
 {!!stories.length&&<section aria-label="Сторис" className="pulse-stories">{stories.map((s,i)=><button type="button" className="pulse-story-tile" key={s.id} onClick={e=>{trigger.current=e.currentTarget;setStory(i)}}>{s.image&&<img src={s.image} alt=""/>}<span>{s.title}</span></button>)}</section>}
 <dialog ref={dialog} className="pulse-story-dialog" aria-label="Просмотр сторис" onCancel={e=>{e.preventDefault();close()}}>{current&&<><header><span>{(story??0)+1} / {stories.length}</span><button type="button" onClick={close} aria-label="Закрыть сторис">×</button></header>{current.image&&<img src={current.image} alt=""/>}<h2>{current.title}</h2><p>{current.body}</p>{current.url&&<a href={current.url} onClick={()=>record("stories",current.id,"click")}>Подробнее</a>}<footer><button type="button" disabled={story===0} onClick={()=>setStory(i=>Math.max(0,(i??0)-1))}>Назад</button><button type="button" onClick={()=>story===stories.length-1?close():setStory(i=>(i??0)+1)}>{story===stories.length-1?"Закрыть":"Далее"}</button></footer></>}</dialog>
 </>;
}
