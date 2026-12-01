(() => {
 const root=document.getElementById('icd10'); if(!root)return;
 const el=id=>document.getElementById(id), results=el('icd-results'), detail=el('icd-detail'), status=el('icd-status'), more=el('icd-more'), query=el('icd-query');
 let parent='', q='', offset=0, stack=[], generation=0;
 const make=(tag,txt)=>{const n=document.createElement(tag);n.textContent=txt;return n;};
 async function get(url,params){const r=await fetch(url+'?'+new URLSearchParams(params));if(!r.ok)throw Error();return r.json();}
 function copyButton(text,label){const b=make('button',label);b.type='button';b.onclick=async()=>{try{await navigator.clipboard.writeText(text);status.textContent='Скопировано';}catch{status.textContent='Не удалось скопировать';}};return b;}
 async function show(node){const token=++generation;try{const n=await get(root.dataset.detail,{key:node.key});if(token!==generation)return;detail.replaceChildren(make('h2',n.code+' — '+n.title));if(n.is_codable)detail.append(copyButton(n.code,'Копировать код'),copyButton(n.code+' — '+n.title,'Копировать код и название'));if(n.notes)detail.append(make('p',n.notes));for(const [key,label] of [['inclusions','Включения'],['exclusions','Исключения'],['cross_references','См. также']]){if(n[key].length){detail.append(make('h3',label));const ul=make('ul','');n[key].forEach(x=>ul.append(make('li',x)));detail.append(ul);}}}catch{if(token===generation)status.textContent='Не удалось загрузить диагноз';}}
 async function load(append=false){const token=++generation;more.hidden=true;if(!append){results.replaceChildren();detail.replaceChildren();offset=0;}status.textContent='Загрузка…';try{const data=await get(root.dataset.nodes,{parent,q,offset});if(token!==generation)return;for(const n of data.results){const card=make('div','');card.className='sectioncard';const b=make('button',n.code+' — '+n.title);b.type='button';b.onclick=()=>{if(!n.is_leaf){stack.push({parent,q});parent=n.key;q='';query.value='';load();}else show(n);};card.append(b);if(!n.is_leaf&&n.is_codable){const info=make('button','Карточка');info.type='button';info.onclick=()=>show(n);card.append(info);}if(n.is_codable)card.append(copyButton(n.code,'Копировать код'));results.append(card);}status.textContent=results.childElementCount?'':'Ничего не найдено';offset=data.next_offset;more.hidden=offset===null;}catch{if(token===generation)status.textContent='Не удалось загрузить справочник';}el('icd-back').hidden=!stack.length;}
 el('icd-search').onsubmit=e=>{e.preventDefault();stack=[];parent='';q=query.value.trim();load();};
 el('icd-root').onclick=()=>{stack=[];parent=q=query.value='';load();};
 el('icd-back').onclick=()=>{const prev=stack.pop();if(prev){parent=prev.parent;q=prev.q;query.value=q;load();}};
 more.onclick=()=>load(true);load();
})();
