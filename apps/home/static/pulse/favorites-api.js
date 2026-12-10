(()=> {
 const root=document.querySelector('[data-favorites-api]');
 if(!root)return;
 const token=root.querySelector('[name=csrfmiddlewaretoken]')?.value;
 let items=[], queue=Promise.resolve();
 const publish=data=>{items=data.results;window.dispatchEvent(new CustomEvent('pulse:account-favorites',{detail:items}));return items;};
 async function request(body){
  const response=await fetch(root.dataset.favoritesApi,{credentials:'same-origin',cache:'no-store',...(body?{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':token},body:JSON.stringify(body)}:{})});
  if(!response.ok)throw Error('Избранное недоступно');
  const data=await response.json();publish(data);return body?.action==="merge"?data:items;
 }
 const run=body=>{const task=queue.then(()=>request(body));queue=task.catch(()=>{});return task;};
 window.pulseAccountFavorites={list:()=>items.slice(),refresh:()=>run(),add:(kind,key)=>run({action:'add',kind,key}),remove:(kind,key)=>run({action:'remove',kind,key}),merge:targets=>run({action:'merge',targets})};
 async function importGuests(){
  const sources=[];
  const read=name=>{try{const v=JSON.parse(localStorage.getItem(name)||'[]');return Array.isArray(v)?v:[];}catch{return [];}};
  const add=(name,raw,kind,key)=>{if(typeof key==='string'&&key.length&&key.length<=250)sources.push({name,raw,kind,key});};
  for(const raw of read('pulse.favorites.v1')){
   if(typeof raw!=='string')continue;
   const m=/^(clinical_content|calculators|documents|pocus):(\d+)$/.exec(raw);
   if(m)add('pulse.favorites.v1',raw,m[1],m[2]);
  }
  for(const raw of read('pulse.icd10.favorites'))if(raw&&typeof raw.key==='string')add('pulse.icd10.favorites',raw,'icd10',raw.key);
  try{
   for(let i=0;i<localStorage.length;i++){
    const name=localStorage.key(i), match=/^pulse\.kes\.([^.]+)\.favorites$/.exec(name||'');
    if(!match)continue;
    for(const raw of read(name)){
     if(typeof raw!=='string')continue;
     const split=raw.indexOf(':');
     if(split>0&&raw.length<=250)sources.push({name,raw,kind:'kes_legacy',region:match[1],group:raw.slice(0,split),key:raw.slice(split+1)});
    }
   }
  }catch{}
  for(let i=0;i<sources.length;i+=500){
   const batch=sources.slice(i,i+500);
   const saved=await run({action:'merge',targets:batch.map(({name,raw,...target})=>target)});
   const confirmed=new Set(saved.accepted||[]);
   for(const name of new Set(batch.map(x=>x.name))){
    const accepted=new Set(batch.filter((x,index)=>x.name===name&&confirmed.has(index)).map(x=>JSON.stringify(x.raw)));
    try{localStorage.setItem(name,JSON.stringify(read(name).filter(x=>!accepted.has(JSON.stringify(x)))));}catch{}
   }
  }
 }
 window.pulseAccountFavorites.refresh().then(importGuests).catch(()=>{});
 window.addEventListener('pageshow',e=>{if(e.persisted)window.pulseAccountFavorites.refresh().catch(()=>{});});
})();
