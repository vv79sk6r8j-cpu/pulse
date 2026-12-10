(() => {
 const input=document.querySelector('[data-catalog-search]');
 if(!input)return;
 const rows=[...document.querySelectorAll('[data-catalog-row]')];
 const empty=document.querySelector('[data-catalog-empty]');
 function filter(){
  const q=input.value.trim().toLocaleLowerCase('ru');
  let count=0;
  for(const row of rows){row.hidden=!row.querySelector('a').textContent.toLocaleLowerCase('ru').includes(q);if(!row.hidden)count++;}
  empty.hidden=count!==0;
 }
 input.addEventListener('input',filter);
 window.addEventListener('pageshow',filter);
 filter();
})();
