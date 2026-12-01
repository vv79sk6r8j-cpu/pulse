document.addEventListener('DOMContentLoaded', () => {
  const raw = document.querySelector('#id_protocol');
  if (!raw) return;
  let protocol;
  try { protocol = JSON.parse(raw.value || '{"schema_version":1,"windows":[],"study":{},"act":{},"sources":[]}'); } catch { return; }
  if (!protocol || !Array.isArray(protocol.windows)) return;
  const host = document.createElement('section');
  raw.after(host);
  const fields = {id:'Идентификатор (для DOCX)',title:'Название',side:'Сторона',probe:'Датчик',position:'Положение',marker:'Маркер',plane:'Плоскость',method:'Методика',quality:'Критерии качества',findings:'Находки',limitations:'Ограничения'};
  const sync = () => { raw.value = JSON.stringify(protocol); };
  function button(label, fn) {
    const b = document.createElement('button'); b.type='button'; b.className='button button-secondary'; b.textContent=label; b.onclick=fn; return b;
  }
  function field(parent,label,value,change,multi=false) {
    const wrapper=document.createElement('label'); wrapper.style.display='block'; wrapper.textContent=label;
    const input=document.createElement(multi?'textarea':'input'); input.value=value ?? ''; input.style.width='100%';
    input.addEventListener('input',()=>{change(input.value);sync();}); wrapper.append(input); parent.append(wrapper);
  }
  function heading(label) { const h=document.createElement('h2');h.textContent=label;host.append(h); }
  function render() {
    host.replaceChildren();
    heading('Изучить');
    protocol.study ||= {};
    field(host,'Учебный текст',protocol.study.markdown,v=>protocol.study.markdown=v,true);
    heading('УЗ-окна');
    protocol.windows.forEach((w,i)=>{
      const panel=document.createElement('details'); panel.open=true;
      const title=document.createElement('summary');title.textContent=w.title || 'Новое окно';panel.append(title);
      for(const [key,label] of Object.entries(fields)) field(panel,label,w[key],v=>{w[key]=v;if(key==='title')title.textContent=v;},!['id','title','side','probe'].includes(key));
      if(i>0)panel.append(button('Выше',()=>{[protocol.windows[i-1],protocol.windows[i]]=[w,protocol.windows[i-1]];sync();render();}));
      if(i<protocol.windows.length-1)panel.append(button('Ниже',()=>{[protocol.windows[i+1],protocol.windows[i]]=[w,protocol.windows[i+1]];sync();render();}));
      panel.append(button('Удалить окно',()=>{if(confirm('Удалить окно исследования?')){protocol.windows.splice(i,1);sync();render();}}));
      host.append(panel);
    });
    host.append(button('Добавить окно',()=>{
      let n=1;while(protocol.windows.some(w=>w.id==='window_'+n))n++;
      protocol.windows.push({...Object.fromEntries(Object.keys(fields).map(k=>[k,''])),id:'window_'+n,title:'Новое окно',media:[]});sync();render();
    }));
    heading('Оформить');
    protocol.act ||= {};
    field(host,'Описание акта',protocol.act.markdown,v=>protocol.act.markdown=v,true);
    sync();
  }
  raw.hidden=true;
  render();
});
