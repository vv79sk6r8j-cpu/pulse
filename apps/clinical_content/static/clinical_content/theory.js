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
document.querySelectorAll(".theory-chart").forEach(root=>{
 const tables=[...root.querySelectorAll("table")];
 const series=tables.map(t=>({name:t.caption.textContent,points:[...t.tBodies[0].rows].map(row=>[Number(row.cells[0].textContent.replace(",",".")),Number(row.cells[1].textContent.replace(",","."))]).filter(p=>p.every(Number.isFinite))}));
 const points=series.flatMap(s=>s.points);if(!points.length)return;
 const kind=root.dataset.kind, bar=kind==="bar", W=640,H=360,L=90,R=25,T=20,B=65;
 let xmin=Math.min(...points.map(p=>p[0])),xmax=Math.max(...points.map(p=>p[0])),ymin=Math.min(...points.map(p=>p[1])),ymax=Math.max(...points.map(p=>p[1]));
 if(bar){ymin=Math.min(0,ymin);ymax=Math.max(0,ymax);}
 if(xmin===xmax){xmin-=1;xmax+=1;}if(ymin===ymax){ymin-=1;ymax+=1;}
 if(bar){const pad=(xmax-xmin)*.08;xmin-=pad;xmax+=pad;}
 const X=x=>L+(x-xmin)/(xmax-xmin)*(W-L-R),Y=y=>H-B-(y-ymin)/(ymax-ymin)*(H-T-B);
 const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 "+W+" "+H);svg.setAttribute("role","img");svg.setAttribute("aria-label",root.querySelector("h3").textContent);
 const add=(tag,attrs,text,parent=svg)=>{const e=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));if(text!==undefined)e.textContent=text;parent.append(e);return e;};
 const fmt=n=>Number(n.toPrecision(5)).toString();
 for(let i=0;i<=4;i++){const y=ymin+(ymax-ymin)*i/4,x=xmin+(xmax-xmin)*i/4;add("line",{x1:L,x2:W-R,y1:Y(y),y2:Y(y),stroke:"currentColor",opacity:.18});add("text",{x:L-8,y:Y(y)+4,"text-anchor":"end",fill:"currentColor","font-size":12},fmt(y));add("text",{x:X(x),y:H-B+18,"text-anchor":"middle",fill:"currentColor","font-size":12},fmt(x));}
 add("path",{d:"M "+L+" "+T+" V "+(H-B)+" H "+(W-R),fill:"none",stroke:"currentColor"});
 add("text",{x:(L+W-R)/2,y:H-10,"text-anchor":"middle",fill:"currentColor","font-size":13},tables[0].tHead.rows[0].cells[0].textContent);
 add("text",{transform:"translate(15 "+((T+H-B)/2)+") rotate(-90)","text-anchor":"middle",fill:"currentColor","font-size":13},tables[0].tHead.rows[0].cells[1].textContent);
 const colors=["#19a99c","#e5a84b","#6699ee","#d77cb9","#8cae62"];const legend=document.createElement("ul");legend.className="chart-legend";
 const unique=[...new Set(points.map(p=>p[0]))].sort((a,b)=>a-b);const spacing=unique.length>1?Math.min(...unique.slice(1).map((x,i)=>X(x)-X(unique[i]))):80;const bw=Math.min(32,spacing*.7/series.length);
 series.forEach((s,i)=>{const color=colors[i%colors.length];const li=document.createElement("li");li.textContent=s.name;li.style.borderLeft="5px solid "+color;legend.append(li);
 if(kind==="line")add("polyline",{points:s.points.map(p=>X(p[0])+","+Y(p[1])).join(" "),fill:"none",stroke:color,"stroke-width":2});
 s.points.forEach(([x,y])=>{const el=bar?add("rect",{x:X(x)+(i-series.length/2)*bw,y:Math.min(Y(0),Y(y)),width:bw,height:Math.abs(Y(y)-Y(0)),fill:color}):add("circle",{cx:X(x),cy:Y(y),r:4,fill:color});el.setAttribute("tabindex","0");const label=s.name+": "+x+", "+y;el.setAttribute("aria-label",label);add("title",{},label,el);el.addEventListener("focus",()=>status.textContent=label);el.addEventListener("click",()=>status.textContent=label);});});
 const status=document.createElement("p");status.setAttribute("aria-live","polite");root.querySelector(".chart-plot").append(svg,legend,status);
});

document.querySelectorAll(".theory-algorithm").forEach((root,index)=>{
 const nodes=[...root.querySelectorAll("[data-node]")], host=root.querySelector(".algorithm-diagram");
 if(!nodes.length)return;
 const ids=new Map(nodes.map((n,i)=>[n.dataset.node,"algorithm-"+index+"-"+i]));
 const diagram=document.createElement("div");diagram.className="algorithm-flow";
 nodes.forEach((node,i)=>{
  const card=document.createElement("article");card.className="algorithm-node";card.id=ids.get(node.dataset.node);
  const title=document.createElement("strong");title.textContent=node.dataset.node;card.append(title,node.querySelector(".algorithm-body").cloneNode(true));
  const branches=[...node.querySelectorAll("[data-target]")];
  if(branches.length){const links=document.createElement("div");links.className="algorithm-branches";
   branches.forEach(branch=>{const link=document.createElement("a");const target=ids.get(branch.dataset.target);link.textContent=(branch.querySelector("span").textContent||"Далее")+" → "+branch.dataset.target;if(target)link.href="#"+target;links.append(link);});card.append(links);}
  diagram.append(card);
 });
 host.append(diagram);
 const toggle=document.createElement("button");toggle.type="button";toggle.textContent="Показать текстовый вариант";toggle.setAttribute("aria-expanded","true");
 const fallback=root.querySelector(".algorithm-text");fallback.open=false;
 toggle.setAttribute("aria-expanded","false");
 toggle.addEventListener("click",()=>{const show=!host.hidden;host.hidden=show;fallback.open=show;toggle.textContent=show?"Показать схему":"Показать текстовый вариант";toggle.setAttribute("aria-expanded",String(show));});
 root.insertBefore(toggle,host);
});
