(() => {
 document.querySelectorAll("[data-confirm-replace]").forEach(button=>button.addEventListener("click",event=>{if(!window.confirm("Полностью заменить содержимое другого режима?"))event.preventDefault();}));
 function scan(){
  for(const mode of document.querySelectorAll("[data-pulse-mode]")){
   const source=mode.dataset.pulseMode;
   const target=source==="clinical"?"Изучение":"Клинический";
   const root=mode.querySelector('[data-streamfield-stream-container], [data-streamfield-list-container], .w-panel__content .sequence-container, .sequence-container');
   const members=root ? Array.from(root.children).filter(el=>el.matches('[data-streamfield-stream-member], [data-streamfield-list-member], .sequence-member')) : [];
   if(!members.length){
    const count=mode.querySelector('input[name="'+source+'-count"]');
    if(count) for(let i=0;i<Number(count.value);i++){
     const field=mode.querySelector('input[name="'+source+'-'+i+'-type"]');
     const member=field?.closest('[data-contentpath], .w-panel, .sequence-member') || field?.parentElement;
     if(member && !members.includes(member))members.push(member);
    }
   }
   members.forEach((member,index)=>{
    let menu=member.querySelector(':scope > [data-pulse-transfer]');
    if(!menu){
     menu=document.createElement("details");menu.dataset.pulseTransfer="1";menu.style.textAlign="right";
     const summary=document.createElement("summary");summary.textContent="⋯";summary.setAttribute("aria-label","Действия с блоком");menu.append(summary);
     for(const [kind,label] of [["copy","Копировать"],["move","Перенести"]]){
      const button=document.createElement("button");button.type="submit";button.name="action";button.dataset.kind=kind;button.className="button button-secondary";button.textContent=label+" в «"+target+"»";menu.append(button);
     }
     member.prepend(menu);
    }
    for(const button of menu.querySelectorAll("button"))button.value="transfer:"+source+":"+button.dataset.kind+":"+index;
   });
  }
 }
 scan();new MutationObserver(scan).observe(document.body,{childList:true,subtree:true});
})();