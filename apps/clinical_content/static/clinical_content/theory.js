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

document.querySelectorAll(".theory-algorithm").forEach((root,index)=>{
 const host=root.querySelector(".algorithm-diagram"),nodes=[...root.querySelectorAll("[data-node]")];if(!host||!nodes.length)return;
 const keys=new Map(nodes.map((n,i)=>[n.dataset.node,i]));
 const edges=nodes.flatMap((n,i)=>[...n.querySelectorAll("[data-target]")].filter(e=>keys.has(e.dataset.target)).map(e=>({from:i,to:keys.get(e.dataset.target),label:e.querySelector("span").textContent})));
 const levels=nodes.map(()=>-1);levels[0]=0;const queue=[0];while(queue.length){const i=queue.shift();edges.filter(e=>e.from===i).forEach(e=>{if(levels[e.to]<0){levels[e.to]=levels[i]+1;queue.push(e.to);}});}
 levels.forEach((l,i)=>{if(l<0)levels[i]=Math.max(...levels)+1;});
 const rows=Array.from({length:Math.max(...levels)+1},(_,l)=>nodes.map((_,i)=>i).filter(i=>levels[i]===l));
 const width=Math.max(440,...rows.map(row=>row.length*240+100)),height=rows.length*150+80;
 const pos=[];rows.forEach((row,l)=>row.forEach((i,k)=>pos[i]={x:width*(k+1)/(row.length+1),y:65+l*150}));
 const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 "+width+" "+height);svg.setAttribute("width",width);svg.setAttribute("role","img");svg.setAttribute("aria-label","Схема переходов алгоритма");
 const add=(tag,attrs,txt,parent=svg)=>{const el=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,v));if(txt!==undefined)el.textContent=txt;parent.append(el);return el;};
 const markerId="algorithm-arrow-"+index,defs=add("defs",{}),marker=add("marker",{id:markerId,markerWidth:8,markerHeight:8,refX:7,refY:4,orient:"auto"},undefined,defs);add("path",{d:"M0 0 L8 4 L0 8 Z",fill:"currentColor"},undefined,marker);
 edges.forEach((e,k)=>{const a=pos[e.from],b=pos[e.to],back=levels[e.to]<=levels[e.from],lane=width-15-(k%5)*12;
 const d=back?"M "+(a.x+90)+" "+a.y+" H "+lane+" V "+(b.y-42)+" H "+b.x+" V "+(b.y-34):"M "+a.x+" "+(a.y+34)+" V "+((a.y+b.y)/2)+" H "+b.x+" V "+(b.y-34);
 add("path",{d,fill:"none",stroke:"currentColor","stroke-width":1.5,"marker-end":"url(#"+markerId+")"});
 add("text",{x:back?lane-5:(a.x+b.x)/2,y:back?b.y-48:(a.y+b.y)/2-5,"text-anchor":back?"end":"middle",fill:"currentColor","font-size":12},e.label);
 });
 nodes.forEach((node,i)=>{const {x,y}=pos[i],decision=edges.filter(e=>e.from===i).length>1;const link=add("a",{href:"#algorithm-"+index+"-"+i,"aria-label":node.dataset.node,tabindex:0});
 if(decision)add("polygon",{points:x+","+(y-34)+" "+(x+90)+","+y+" "+x+","+(y+34)+" "+(x-90)+","+y,fill:"#20323a",stroke:"#d6a347"},undefined,link);
 else add("rect",{x:x-90,y:y-34,width:180,height:68,rx:8,fill:"#20323a",stroke:"#19a99c"},undefined,link);
 add("text",{x,y:y+4,"text-anchor":"middle",fill:"#eef6f6","font-size":13},node.dataset.node,link);
 });
 const viewport=document.createElement("div");viewport.className="algorithm-svg-scroll";viewport.append(svg);host.prepend(viewport);
 const label=document.createElement("label");label.textContent="Масштаб схемы ";const zoom=document.createElement("input");zoom.type="range";zoom.min="60";zoom.max="180";zoom.value="100";zoom.setAttribute("aria-label","Масштаб схемы");zoom.addEventListener("input",()=>svg.setAttribute("width",width*Number(zoom.value)/100));label.append(zoom);host.prepend(label);
});

document.querySelectorAll(".theory-video").forEach(root=>{
 const link=root.querySelector(".video-source"),host=root.querySelector(".video-player");let url;
 try{url=new URL(link.href);}catch{return;}
 if(url.protocol!=="https:"||url.username||url.password)return;
 let embed=null,provider="",direct=false;
 const h=url.hostname,p=url.pathname;
 if(["youtube.com","www.youtube.com","m.youtube.com","youtu.be"].includes(h)){
 const id=h==="youtu.be"?p.slice(1):p==="/watch"?url.searchParams.get("v"):p.match(/^\/(?:embed|shorts)\/([^/]+)$/)?.[1];
 if(id&&/^[\w-]{11}$/.test(id)){embed="https://www.youtube-nocookie.com/embed/"+id;provider="YouTube";}
 }else if(["rutube.ru","www.rutube.ru"].includes(h)){
 const id=p.match(/^\/video\/(?:private\/)?([a-f0-9]{32})\/?$/i)?.[1]||p.match(/^\/play\/embed\/([a-f0-9]{32})\/?$/i)?.[1];
 if(id){embed="https://rutube.ru/play/embed/"+id+"/";provider="Rutube";}
 }else if(["vk.com","www.vk.com","vkvideo.ru","www.vkvideo.ru"].includes(h)){
 const m=p.match(/^\/video(-?\d+)_(\d+)\/?$/);const oid=m?.[1]||(p==="/video_ext.php"?url.searchParams.get("oid"):null),id=m?.[2]||(p==="/video_ext.php"?url.searchParams.get("id"):null);
 if(oid&&id&&/^-?\d+$/.test(oid)&&/^\d+$/.test(id)){embed="https://vkvideo.ru/video_ext.php?oid="+oid+"&id="+id;provider="VK Видео";}
 }else if(/\.mp4$/i.test(p)){embed=url.href;direct=true;provider=url.hostname;}
 if(!embed)return;
 const button=document.createElement("button");button.type="button";button.textContent="Загрузить видео — "+provider;
 const note=document.createElement("p");note.textContent="При загрузке будет установлено соединение с внешним источником.";
 host.append(button,note);
 button.addEventListener("click",()=>{
 const player=document.createElement(direct?"video":"iframe");
 if(direct){player.controls=true;player.preload="none";player.playsInline=true;}
 else{player.title=root.querySelector("figcaption").textContent||"Видео";player.allowFullscreen=true;player.allow="fullscreen; encrypted-media; picture-in-picture";player.referrerPolicy="no-referrer";player.setAttribute("sandbox","allow-scripts allow-same-origin allow-presentation");}
 player.src=embed;host.replaceChildren(player);
 });
});
