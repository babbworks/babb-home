(() => {
  const page = document.querySelector('.spec-page');
  if (!page) return;
  const panels = [...page.querySelectorAll('.spec-panel')];
  const tabs = [...page.querySelectorAll('[data-spec-tab]')];
  const fallback = page.dataset.specDefault || panels[0]?.id;
  const panelFor = (id) => {
    const el = id && document.getElementById(id);
    return el ? el.closest('.spec-panel') : null;
  };
  function show() {
    const id = decodeURIComponent(location.hash.slice(1));
    const panel = panelFor(id) || panelFor(fallback);
    panels.forEach((p) => { p.hidden = p !== panel; });
    tabs.forEach((t) => {
      if (t.dataset.specTab === panel.id) t.setAttribute('aria-current', 'true');
      else t.removeAttribute('aria-current');
    });
    const target = id && id !== panel.id ? document.getElementById(id) : null;
    (target || page.querySelector('.spec-versions')).scrollIntoView({ block: 'start' });
  }
  window.addEventListener('hashchange', show);
  show();
})();
