(() => {
  const modes = document.querySelector('#pocus-modes');
  if (!modes) return;
  const windows = [...document.querySelectorAll('[data-window]')];
  const summary = document.querySelector('#pocus-summary');
  const warning = document.querySelector('#pocus-warning');
  const progress = document.querySelector('#pocus-progress');
  let active = 0, attempted = false;
  for (const field of document.querySelectorAll("textarea[maxlength]")) {
    const counter = field.nextElementSibling;
    const update = () => { if (counter?.hasAttribute("data-counter")) counter.textContent = field.value.length + " / " + field.maxLength; };
    field.addEventListener("input", update);
    update();
  }
  function show(mode) {
    for (const id of ['study', 'perform', 'act']) document.getElementById(id).hidden = id !== mode;
    for (const link of modes.querySelectorAll('a')) link.setAttribute('aria-current', link.hash === '#' + mode ? 'true' : 'false');
    refresh();
  }
  function focusWindow(i) {
    active = i; show('perform');
    windows[i].querySelector('[data-result]').focus();
  }
  function refresh() {
    const missing = windows.filter(w => !w.querySelector('[data-result]').value);
    progress.textContent = 'Заполнено: ' + (windows.length - missing.length) + ' / ' + windows.length;
    summary.replaceChildren();
    warning.replaceChildren();
    warning.hidden = !attempted || !missing.length;
    if (!warning.hidden) warning.append(document.createTextNode('Укажите результат для следующих окон: '));
    windows.forEach((w,i) => {
      const field = w.querySelector('[data-result]');
      const absent = attempted && !field.value;
      w.hidden = i !== active;
      w.classList.toggle('pocus-missing', absent);
      field.setAttribute('aria-invalid', String(absent));
      w.querySelector('[data-error]').hidden = !absent;
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = w.querySelector('h3').textContent + ': ' + field.selectedOptions[0].textContent;
      button.classList.toggle('pocus-missing', absent);
      button.addEventListener('click', () => focusWindow(i));
      summary.append(button);
      if (absent) {
        const link = document.createElement('button');
        link.type = 'button'; link.textContent = w.querySelector('h3').textContent;
        link.addEventListener('click', () => focusWindow(i)); warning.append(link);
      }
    });
    document.querySelector('#pocus-prev').disabled = active === 0;
    document.querySelector('#pocus-next').textContent = active === windows.length-1 ? 'Оформить акт' : 'Следующее окно';
  }
  modes.addEventListener('click', e => {
    const link = e.target.closest('a');
    if (link) { e.preventDefault(); show(link.hash.slice(1)); }
  });
  windows.forEach(w => w.querySelector('[data-result]').addEventListener('change', refresh));
  document.querySelector('#pocus-prev').addEventListener('click', () => { if(active>0) focusWindow(active-1); });
  document.querySelector('#pocus-next').addEventListener('click', () => active===windows.length-1 ? show('act') : focusWindow(active+1));
  document.querySelector('#pocus-copy').addEventListener('click', async () => {
    attempted = true; refresh();
    if (windows.some(w => !w.querySelector('[data-result]').value)) { warning.focus(); return; }
    const lines = windows.map(w => w.querySelector('h3').textContent + ': ' + w.querySelector('[data-result]').selectedOptions[0].textContent + '\n' + w.querySelector('[data-notes]').value);
    const status = document.querySelector('#pocus-copy-status');
    try {
      await navigator.clipboard.writeText(document.querySelector('h1').textContent + '\n' + lines.join('\n') + '\nЗаключение: ' + document.querySelector('#pocus-conclusion').value);
      status.textContent = 'Скопировано';
    } catch { status.textContent = 'Не удалось скопировать текст.'; }
  });
  const templates = JSON.parse(document.querySelector('#pocus-docx-templates').textContent);
  const status = document.querySelector('#pocus-copy-status');
  document.querySelector('#pocus-docx')?.addEventListener('click', () => {
    attempted = true; refresh();
    if (windows.some(w => !w.querySelector('[data-result]').value)) { warning.focus(); return; }
    const values = {
      patient_name: document.querySelector('#pocus-patient').value,
      study_date: document.querySelector('#pocus-date').value.split('-').reverse().join('.'),
      doctor_name: document.querySelector('#pocus-doctor').value,
      conclusion: document.querySelector('#pocus-conclusion').value
    };
    for (const w of windows) {
      values[w.dataset.window+'_result'] = w.querySelector('[data-result]').selectedOptions[0].textContent;
      values[w.dataset.window+'_notes'] = w.querySelector('[data-notes]').value;
    }
    try { window.pulseDocxDownload(templates.filled_docx, values, 'POCUS-act.docx'); status.textContent = 'Документ сформирован.'; }
    catch { status.textContent = 'Не удалось сформировать DOCX.'; }
  });
  document.querySelector('#pocus-blank')?.addEventListener('click', () => {
    try { window.pulseDocxDownload(templates.blank_docx, null, 'POCUS-blank.docx'); }
    catch { status.textContent = 'Не удалось сформировать бланк.'; }
  });
  show('study');
})();
