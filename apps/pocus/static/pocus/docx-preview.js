document.addEventListener('DOMContentLoaded', () => {
  const button = document.querySelector('#pocus-preview-download');
  if (!button) return;
  button.addEventListener('click', () => {
    const status = document.querySelector('#pocus-preview-status');
    try {
      const preview = JSON.parse(document.querySelector('#pocus-preview-data').textContent);
      window.pulseDocxDownload(preview.parts, preview.values, 'POCUS-test-preview.docx');
      status.textContent = 'Тестовый документ сформирован.';
    } catch {
      status.textContent = 'Не удалось сформировать тестовый документ.';
    }
  });
});
