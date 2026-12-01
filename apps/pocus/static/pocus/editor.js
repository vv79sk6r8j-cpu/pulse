document.addEventListener('DOMContentLoaded', () => {
  const raw = document.querySelector('#id_protocol');
  if (!raw) return;
  let protocol;
  try { protocol = JSON.parse(raw.value || '{"schema_version":1,"windows":[],"study":{},"act":{},"sources":[]}'); } catch { return; }
  if (!protocol || !Array.isArray(protocol.windows)) return;
  const host = document.createElement('section');
  raw.after(host);
  const fields = {id:'Идентификатор (для DOCX)',title:'Название',side:'Сторона',probe:'Датчик',position:'Положение',marker:'Маркер',plane:'Плоскость',method:'Методика',quality:'Критерии качества',findings:'Находки',limitations:'Ограничения'};
  const sync = () => { if(Array.isArray(protocol.study?.blocks)) protocol.study.markdown=protocol.study.blocks.map(b=>b.title+'\n\n'+b.text).join('\n\n'); raw.value = JSON.stringify(protocol); };
  function button(label, fn) {
    const b = document.createElement('button'); b.type='button'; b.className='button button-secondary'; b.textContent=label; b.onclick=fn; return b;
  }
  function field(parent,label,value,change,multi=false) {
    const wrapper=document.createElement('label'); wrapper.style.display='block'; wrapper.textContent=label;
    const input=document.createElement(multi?'textarea':'input'); input.value=value ?? ''; input.style.width='100%';
    input.addEventListener('input',()=>{change(input.value);sync();}); wrapper.append(input); parent.append(wrapper);
  }
  function media(parent, owner) {
    owner.media ||= [];
    const box=document.createElement('fieldset');
    const legend=document.createElement('legend');legend.textContent='Иллюстрации';box.append(legend);
    owner.media.forEach((item,i)=>{
      const type=document.createElement('select');
      const types={general:'Общая иллюстрация',compact:'Клинический коллаж',position:'Положение датчика',orientation:'Ориентация датчика',anatomy:'Анатомическая реконструкция',normal:'Норма',pathology:'Патология'};
      for(const [key,label] of Object.entries(types)){const opt=document.createElement('option');opt.value=key;opt.textContent=label;type.append(opt);}
      type.value=item.kind || 'general';
      type.setAttribute('aria-label','Тип иллюстрации');
      type.onchange=()=>{item.kind=type.value;sync();};
      box.append(type);
      const origin=document.createElement('select');
      for(const [key,label] of Object.entries({unspecified:'Тип изображения не указан',schematic:'Учебная схема',clinical:'Клинический пример'})){const opt=document.createElement('option');opt.value=key;opt.textContent=label;origin.append(opt);}
      origin.value=item.origin || 'unspecified';
      origin.setAttribute('aria-label','Происхождение изображения');
      origin.onchange=()=>{item.origin=origin.value;sync();};
      box.append(origin);
      const selected=document.createElement('p');
      selected.textContent=item.image_id ? 'Изображение № '+item.image_id : 'Изображение не выбрано';
      box.append(selected);
      box.append(button('Выбрать изображение',()=>{
        window.ModalWorkflow({
          url: window.chooserUrls.imageChooser,
          onload: window.IMAGE_CHOOSER_MODAL_ONLOAD_HANDLERS,
          responses: {imageChosen: image=>{
            item.image_id=String(image.id);
            if(!item.alt) item.alt=image.title || '';
            sync();render();
          }}
        });
      }));
      field(box,'Подпись',item.caption,v=>item.caption=v);
      field(box,'Альтернативный текст',item.alt,v=>item.alt=v);
      box.append(button('Удалить иллюстрацию',()=>{owner.media.splice(i,1);render();}));
    });
    box.append(button('Добавить иллюстрацию',()=>{owner.media.push({image_id:'',caption:'',alt:'',kind:'general',origin:'unspecified'});render();}));
    parent.append(box);
  }
  function heading(label) { const h=document.createElement('h2');h.textContent=label;host.append(h); }
  function render() {
    host.replaceChildren();
    heading('Изучить');
    protocol.study ||= {};
    if (!Array.isArray(protocol.study.blocks)) {
      protocol.study.blocks = protocol.study.markdown ? [{title:'О протоколе',text:protocol.study.markdown}] : [];
    }
    protocol.study.blocks.forEach((block,i)=>{
      const panel=document.createElement('details'); panel.open=true;
      const title=document.createElement('summary'); title.textContent=block.title || 'Учебный блок'; panel.append(title);
      field(panel,'Название блока',block.title,v=>{block.title=v;title.textContent=v;});
      field(panel,'Текст',block.text,v=>block.text=v,true);
      media(panel,block);
      if(i>0)panel.append(button('Выше',()=>{[protocol.study.blocks[i-1],protocol.study.blocks[i]]=[block,protocol.study.blocks[i-1]];render();}));
      if(i<protocol.study.blocks.length-1)panel.append(button('Ниже',()=>{[protocol.study.blocks[i+1],protocol.study.blocks[i]]=[block,protocol.study.blocks[i+1]];render();}));
      panel.append(button('Удалить блок',()=>{if(confirm('Удалить учебный блок?')){protocol.study.blocks.splice(i,1);render();}}));
      host.append(panel);
    });
    host.append(button('Добавить учебный блок',()=>{protocol.study.blocks.push({title:'Новый блок',text:''});render();}));
    heading('УЗ-окна');
    protocol.windows.forEach((w,i)=>{
      const panel=document.createElement('details'); panel.open=true;
      const title=document.createElement('summary');title.textContent=w.title || 'Новое окно';panel.append(title);
      for(const [key,label] of Object.entries(fields)) field(panel,label,w[key],v=>{w[key]=v;if(key==='title')title.textContent=v;},!['id','title','side','probe'].includes(key));
      media(panel,w);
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
