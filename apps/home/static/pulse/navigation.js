(()=>{const button=document.querySelector('.pulse-native-menu'),sidebar=document.getElementById('pulse-sidebar');if(!button||!sidebar)return;
const setOpen=open=>{sidebar.classList.toggle('pulse-menu-open',open);button.setAttribute('aria-expanded',String(open));button.setAttribute('aria-label',open?'Закрыть меню':'Открыть меню');};
button.addEventListener('click',()=>setOpen(button.getAttribute('aria-expanded')!=='true'));
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&button.getAttribute('aria-expanded')==='true'){setOpen(false);button.focus();}});
document.addEventListener('click',event=>{if(!sidebar.contains(event.target)&&!button.contains(event.target))setOpen(false);});
})();
