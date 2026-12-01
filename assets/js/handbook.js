(() => {
  if (!navigator.clipboard?.writeText) return;
  document.querySelectorAll('[data-handbook-copy]').forEach(button => {
    const code = button.closest('.handbook-code')?.querySelector('code');
    if (!code) return;
    button.hidden = false;
    button.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = 'Copied';
      } catch { button.textContent = 'Unable to copy'; }
      setTimeout(() => { button.textContent = 'Copy'; }, 1800);
    });
  });
})();
