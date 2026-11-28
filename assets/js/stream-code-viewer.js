(() => {
  const button = document.querySelector('[data-stream-code-expand]');
  const viewer = document.getElementById('stream-code-viewer');
  const nav = document.querySelector('.stream-product-links');
  const bar = document.querySelector('.sysbar');
  if (!button || !viewer || !nav || !bar) return;

  const expandIcon = '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>';
  const restoreIcon = '<path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/>';
  const setExpanded = expanded => {
    if (expanded) {
      document.documentElement.style.setProperty('--code-view-sysbar-height', `${bar.getBoundingClientRect().height}px`);
      document.documentElement.style.setProperty('--code-view-nav-height', `${nav.getBoundingClientRect().height}px`);
    }
    document.body.classList.toggle('stream-code-expanded', expanded);
    button.setAttribute('aria-pressed', String(expanded));
    button.setAttribute('aria-label', expanded ? 'Restore repository viewer' : 'Expand repository viewer');
    button.title = expanded ? 'Restore repository viewer' : 'Expand repository viewer';
    button.innerHTML = `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">${expanded ? restoreIcon : expandIcon}</svg>`;
  };

  button.addEventListener('click', () => setExpanded(button.getAttribute('aria-pressed') !== 'true'));
  window.addEventListener('resize', () => {
    if (button.getAttribute('aria-pressed') === 'true') setExpanded(true);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && button.getAttribute('aria-pressed') === 'true') setExpanded(false);
  });
})();
