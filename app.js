const copyButton = document.querySelector('#copy-import');
const importFile = document.querySelector('#full-import');
const copyStatus = document.querySelector('#copy-status');

if (copyButton && importFile && copyStatus && navigator.clipboard && location.protocol !== 'file:') {
  copyButton.hidden = false;

  copyButton.addEventListener('click', async () => {
    copyButton.disabled = true;
    copyStatus.textContent = '';

    try {
      const response = await fetch(importFile.href);
      if (!response.ok) throw new Error('Import file is unavailable');
      await navigator.clipboard.writeText((await response.text()).trim());
      copyStatus.textContent = copyStatus.dataset.success;
    } catch {
      copyStatus.textContent = copyStatus.dataset.error;
    } finally {
      copyButton.disabled = false;
    }
  });
}
