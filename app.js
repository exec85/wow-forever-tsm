const imports = document.querySelector('[data-copy-success]');
const clipboard = navigator.clipboard;

if (imports && clipboard?.writeText && location.protocol !== 'file:') {
  for (const group of imports.querySelectorAll('[data-copy-import]')) {
    const copyButton = group.querySelector('button');
    const importFile = group.querySelector('a[download]');
    const copyStatus = group.querySelector('output');
    copyButton.hidden = false;

    copyButton.addEventListener('click', async () => {
      copyButton.disabled = true;
      copyStatus.textContent = '';

      try {
        const importText = fetch(importFile.href).then(async response => {
          if (!response.ok) throw new Error('Import file is unavailable');
          return (await response.text()).trim();
        });

        if (typeof ClipboardItem === 'function' && clipboard.write) {
          const blob = importText.then(value => new Blob([value], {type: 'text/plain'}));
          // Start the clipboard write within the click gesture while the download finishes.
          const write = clipboard.write([new ClipboardItem({'text/plain': blob})]);
          await Promise.all([blob, write]);
        } else {
          await clipboard.writeText(await importText);
        }
        copyStatus.textContent = imports.dataset.copySuccess;
      } catch {
        copyStatus.textContent = imports.dataset.copyError;
      } finally {
        copyButton.disabled = false;
      }
    });
  }
}
