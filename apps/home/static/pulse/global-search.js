document.querySelectorAll("[data-global-search]").forEach(root => {
 const input=root.querySelector("input"), panel=root.querySelector("[data-results]"), results=root.querySelector("[data-search-items]"), filter=root.querySelector("select"), toggle=root.querySelector("button");
 let timer, controller;
 function clear(){clearTimeout(timer);controller?.abort();results.replaceChildren();panel.hidden=true;}
 function close(){clear();input.value="";root.classList.remove("expanded");toggle?.setAttribute("aria-expanded","false");}
 toggle?.addEventListener("click",()=>{if(root.classList.contains("expanded"))close();else{root.classList.add("expanded");toggle.setAttribute("aria-expanded","true");input.focus();}});
 root.addEventListener("keydown",event=>{if(event.key==="Escape"){close();if(toggle?.offsetWidth)toggle.focus();else input.focus();}});
 function search(){
  clear();const q=input.value.trim();if(!q)return;
  panel.hidden=false;results.textContent="Поиск…";
  timer=setTimeout(async()=>{
   const current=new AbortController();controller=current;
   try{
    const response=await fetch(root.dataset.globalSearch+"?"+new URLSearchParams({q,section:filter.value}),{signal:current.signal});
    if(!response.ok)throw Error("Search unavailable");
    const data=await response.json();if(current.signal.aborted)return;
    results.replaceChildren();
    const status=document.createElement("p");status.setAttribute("role","status");status.textContent=data.results.length?"Найдено: "+data.results.length:"Ничего не найдено";results.append(status);
    for(const item of data.results){
     const link=document.createElement("a");link.href=item.url;
     const title=document.createElement("strong");title.textContent=item.title;
     const detail=document.createElement("small");detail.textContent=item.section+" · "+item.description;
     link.append(title,detail);results.append(link);
    }
   }catch{if(!current.signal.aborted)results.textContent="Поиск временно недоступен";}
  },300);
 }
 document.addEventListener("click",event=>{if(!root.contains(event.target)&&(root.classList.contains("expanded")||!panel.hidden))close();});
 window.addEventListener("pageshow",event=>{if(event.persisted)close();});
 input.addEventListener("input",search);
 filter.addEventListener("change",search);
});
