(() => {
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
