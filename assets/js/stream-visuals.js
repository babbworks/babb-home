(() => {
  const surface = document.querySelector('[data-visual-surface]');
  const fullscreen = document.querySelector('[data-visual-fullscreen]');
  if (surface && fullscreen) {
    const enterIcon = fullscreen.querySelector('[data-fullscreen-enter]');
    const exitIcon = fullscreen.querySelector('[data-fullscreen-exit]');
    let fallback = false, previousOverflow = '';
    const expanded = () => document.fullscreenElement === surface || fallback;
    const update = () => {
      const active = expanded(), label = active ? 'Exit fullscreen' : 'Enter fullscreen';
      fullscreen.setAttribute('aria-label', label); fullscreen.title = label;
      fullscreen.setAttribute('aria-pressed', String(active));
      enterIcon.hidden = active; exitIcon.hidden = !active;
    };
    const closeFallback = () => {
      if (!fallback) return;
      fallback = false; surface.classList.remove('is-window-fullscreen');
      document.body.style.overflow = previousOverflow; update();
    };
    fullscreen.hidden = false;
    fullscreen.addEventListener('click', async () => {
      if (fallback) { closeFallback(); return; }
      if (document.fullscreenElement === surface) {
        try { await document.exitFullscreen(); } catch { /* Keep the existing fullscreen state. */ }
        update(); return;
      }
      try {
        if (!surface.requestFullscreen) throw Error('Fullscreen unavailable');
        await surface.requestFullscreen();
      } catch {
        previousOverflow = document.body.style.overflow; fallback = true;
        document.body.style.overflow = 'hidden'; surface.classList.add('is-window-fullscreen');
      }
      update();
    });
    document.addEventListener('fullscreenchange', update);
    document.addEventListener('keydown', event => { if (event.key === 'Escape' && fallback) closeFallback(); });
    update();
  }
  const stage = document.querySelector('[data-diagram-url]');
  if (stage) {
    const target = stage.querySelector('[data-diagram]'), status = stage.querySelector('[data-diagram-status]');
    const load = async () => {
      try {
        if (!window.mermaid) throw Error('Renderer unavailable');
        const response = await fetch(stage.dataset.diagramUrl);
        if (!response.ok) throw Error('Diagram unavailable');
        const source = await response.text();
        window.mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'default',flowchart:{useMaxWidth:false},sequence:{useMaxWidth:false}});
        const result = await window.mermaid.render('stream-visual-diagram', source);
        target.innerHTML = result.svg;
        const svg = target.querySelector('svg');
        if (svg) { svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', document.querySelector('.stream-visual-heading h1')?.textContent || 'Stream diagram'); }
        status.remove();
      } catch { status.textContent = 'This diagram could not be rendered. The source link above is available.'; }
    };
    load();
  }
  const frame = document.querySelector('.stream-visual-embed');
  if (frame) frame.addEventListener('load', () => {
    try {
      const doc = frame.contentDocument;
      const resize = () => { frame.style.height = Math.max(600, doc.documentElement.scrollHeight, doc.body.scrollHeight) + 'px'; };
      resize();
      if (window.ResizeObserver) new ResizeObserver(resize).observe(doc.body);
      frame.contentWindow.addEventListener('resize', resize);
    } catch { /* The iframe remains independently scrollable. */ }
  });
})();
