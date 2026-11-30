(() => {
 const endpoint = document.currentScript.dataset.searchUrl;
 function attach(id) {
   if (id.dataset.pulseChooser) return;
   const prefix = id.name.slice(0,-"material_id".length);
   const namespace = document.getElementsByName(prefix+"namespace")[0];
   if (!namespace) return;
   id.dataset.pulseChooser = "1";
   const wrapper = document.createElement("div");
   const input = document.createElement("input");
   input.type="search"; input.placeholder="Название, URL или ID";
   input.setAttribute("aria-label","Поиск материала");
   const results=document.createElement("div");
   results.setAttribute("aria-live","polite");
   const clear=document.createElement("button");
   clear.type="button"; clear.textContent="Очистить выбор";
   clear.onclick=()=>{id.value="";id.dispatchEvent(new Event("change",{bubbles:true}));input.value="";results.replaceChildren();};
   wrapper.append(input,clear,results);id.before(wrapper);
   let timer, controller;
   async function search(){
     controller?.abort();controller=new AbortController();
     const current=controller;
     const params=new URLSearchParams({q:input.value,namespace:namespace.value});
     try {
       const response=await fetch(endpoint+"?"+params,{signal:current.signal,credentials:"same-origin"});
       if(!response.ok) throw Error();
       const data=await response.json();
       if(current!==controller)return;
       results.replaceChildren();
       for(const item of data.results){
         const button=document.createElement("button");
         button.type="button";button.className="button button-secondary";
         button.style.display="block";button.style.whiteSpace="normal";
         button.textContent=item.title+" · "+item.url+" · ID "+item.id+" · "+item.status;
         button.onclick=()=>{
           namespace.value=item.namespace;id.value=item.id;
           namespace.dispatchEvent(new Event("change",{bubbles:true}));
           id.dispatchEvent(new Event("change",{bubbles:true}));
           input.value=item.title;results.replaceChildren();
         };
         results.append(button);
       }
       if(!data.results.length)results.textContent="Материалы не найдены";
     }catch(e){if(e.name!=="AbortError")results.textContent="Не удалось выполнить поиск";}
   }
   input.addEventListener("input",()=>{clearTimeout(timer);controller?.abort();timer=setTimeout(search,250);});
   input.addEventListener("focus",search);
   namespace.addEventListener("change",()=>{if(input===document.activeElement)search();});
 }
 function scan(){document.querySelectorAll('input[name$="-material_id"]').forEach(attach);}
 scan();new MutationObserver(scan).observe(document.body,{childList:true,subtree:true});
})();
