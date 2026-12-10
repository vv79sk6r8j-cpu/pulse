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
 window.pulseAccountFavorites.refresh().catch(()=>{});
 window.addEventListener('pageshow',e=>{if(e.persisted)window.pulseAccountFavorites.refresh().catch(()=>{});});
})();
