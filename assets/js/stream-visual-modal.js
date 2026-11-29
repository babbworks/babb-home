(() => {
  const dialog = document.querySelector('[data-visual-modal]');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const title = dialog.querySelector('[data-visual-modal-title]');
  const page = dialog.querySelector('[data-visual-modal-page]');
  const content = dialog.querySelector('[data-visual-modal-content]');
  let lastTrigger = null, request = 0, rendererPromise;
  function renderer() {
    if (window.mermaid) return Promise.resolve(window.mermaid);
    if (!rendererPromise) rendererPromise = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = dialog.dataset.mermaidUrl;
      script.onload = () => window.mermaid ? resolve(window.mermaid) : reject(Error('Renderer unavailable'));
      script.onerror = () => reject(Error('Renderer unavailable'));
      document.head.append(script);
    }).catch(error => { rendererPromise = null; throw error; });
    return rendererPromise;
  }
  function fitStaticMockup(frame) {
    const adjust = () => {
      try {
        const doc = frame.contentDocument;
        if (!doc?.body) return;
        doc.body.style.zoom = '1';
        const width = Math.max(doc.documentElement.scrollWidth, doc.body.scrollWidth);
        const height = Math.max(doc.documentElement.scrollHeight, doc.body.scrollHeight);
        const scale = Math.min(1, frame.clientWidth / width, frame.clientHeight / height);
        if (Number.isFinite(scale) && scale > 0) doc.body.style.zoom = String(scale);
      } catch { /* The frame remains scrollable if its document is unavailable. */ }
    };
    frame.addEventListener('load', adjust);
    return adjust;
  }
  async function open(button) {
    lastTrigger = button;
    const current = ++request;
    title.textContent = button.dataset.title;
    page.href = button.dataset.page;
    content.replaceChildren();
    dialog.showModal();
    if (button.dataset.kind === 'diagram') {
      const status = document.createElement('p'); status.setAttribute('role', 'status'); status.textContent = 'Loading diagram…'; content.append(status);
      try {
        const [mermaid, response] = await Promise.all([renderer(), fetch(button.dataset.asset)]);
        if (!response.ok) throw Error('Diagram unavailable');
        const source = await response.text();
        mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'default',flowchart:{useMaxWidth:false},sequence:{useMaxWidth:false}});
        const result = await mermaid.render('stream-visual-preview-' + current, source);
        if (request !== current || !dialog.open) return;
        const wrap = document.createElement('div'); wrap.dataset.previewDiagram = ''; wrap.innerHTML = result.svg;
        const svg = wrap.querySelector('svg');
        if (svg) { svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', button.dataset.title); }
        content.replaceChildren(wrap);
      } catch {
        if (request === current && dialog.open) status.textContent = 'The preview could not be loaded. Open the standalone page to try again.';
      }
    } else {
      const frame = document.createElement('iframe'); frame.title = button.dataset.title; frame.src = button.dataset.asset;
      frame.setAttribute('sandbox', 'allow-scripts allow-same-origin');
      if (['now-agent-operator', 'the-64-acts'].includes(button.dataset.id)) {
        const resize = fitStaticMockup(frame);
        frame._visualResize = resize;
      }
      content.append(frame);
    }
  }
  document.querySelectorAll('[data-visual-preview]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => open(button));
  });
  dialog.querySelector('[data-visual-modal-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { request++; content.replaceChildren(); lastTrigger?.focus(); });
  window.addEventListener('resize', () => content.querySelector('iframe')?._visualResize?.());
})();
