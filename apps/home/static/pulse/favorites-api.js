(()=> {
 const root=document.querySelector('[data-favorites-api]');
 if(!root)return;
 const token=root.querySelector('[name=csrfmiddlewaretoken]')?.value;
 let items=[], queue=Promise.resolve();
 const publish=data=>{items=data.results;window.dispatchEvent(new CustomEvent('pulse:account-favorites',{detail:items}));return items;};
 async function request(body){
  const response=await fetch(root.dataset.favoritesApi,{credentials:'same-origin',cache:'no-store',...(body?{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':token},body:JSON.stringify(body)}:{})});
  if(!response.ok)throw Error('Избранное недоступно');
  return publish(await response.json());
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
  // Legacy KES keys use display codes; only migrate when a rendered row confirms the stable identity.
  const region=document.querySelector('#kes-query')?.dataset.region;
  if(region){
   const name='pulse.kes.'+region+'.favorites';
   const rows=[...document.querySelectorAll('[data-kes-favorite][data-normalized-code]')];
   for(const raw of read(name)){
    const row=rows.find(b=>b.dataset.kesFavorite===raw);
    if(row)add(name,raw,'kes',JSON.stringify([region,row.dataset.group,row.dataset.normalizedCode]));
   }
  }
  for(let i=0;i<sources.length;i+=500){
   const batch=sources.slice(i,i+500);
   const saved=await run({action:'merge',targets:batch.map(({kind,key})=>({kind,key}))});
   const confirmed=new Set(saved.map(x=>JSON.stringify([x.kind,x.key])));
   for(const name of new Set(batch.map(x=>x.name))){
    const accepted=new Set(batch.filter(x=>x.name===name&&confirmed.has(JSON.stringify([x.kind,x.key]))).map(x=>JSON.stringify(x.raw)));
    try{localStorage.setItem(name,JSON.stringify(read(name).filter(x=>!accepted.has(JSON.stringify(x)))));}catch{}
   }
  }
 }
 window.pulseAccountFavorites.refresh().then(importGuests).catch(()=>{});
 window.addEventListener('pageshow',e=>{if(e.persisted)window.pulseAccountFavorites.refresh().catch(()=>{});});
})();
