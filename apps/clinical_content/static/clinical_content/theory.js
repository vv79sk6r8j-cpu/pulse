document.querySelectorAll(".theory-tabs").forEach((root,i)=>{
 const panels=Array.from(root.children).filter(el=>el.tagName==="DETAILS");
 if(!panels.length)return;
 const list=document.createElement("div");list.setAttribute("role","tablist");
 const buttons=panels.map((panel,j)=>{
  const summary=panel.querySelector(":scope > summary");const button=document.createElement("button");
  button.type="button";button.textContent=summary.textContent;button.setAttribute("role","tab");button.id="theory-tab-"+i+"-"+j;
  panel.id="theory-panel-"+i+"-"+j;panel.setAttribute("role","tabpanel");panel.setAttribute("aria-labelledby",button.id);button.setAttribute("aria-controls",panel.id);
  panel.open=true;summary.hidden=true;list.append(button);return button;
 });
 function select(index,focus=false){buttons.forEach((button,j)=>{button.setAttribute("aria-selected",String(index===j));button.tabIndex=index===j?0:-1;panels[j].hidden=index!==j;});if(focus)buttons[index].focus();}
 buttons.forEach((button,j)=>{button.addEventListener("click",()=>select(j));button.addEventListener("keydown",event=>{const n=buttons.length;let k=event.key==="ArrowRight"?(j+1)%n:event.key==="ArrowLeft"?(j+n-1)%n:event.key==="Home"?0:event.key==="End"?n-1:null;if(k!==null){event.preventDefault();select(k,true);}});});
 root.prepend(list);select(0);
});