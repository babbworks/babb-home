(() => {
  const dialog = document.querySelector('[data-visual-modal]');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const group = dialog.querySelector('[data-visual-modal-group]');
  const item = dialog.querySelector('[data-visual-modal-item]');
  const previous = dialog.querySelector('[data-visual-modal-prev]');
  const next = dialog.querySelector('[data-visual-modal-next]');
  let visuals;
  try { visuals = JSON.parse(document.getElementById('stream-visual-modal-data').textContent); } catch { return; }
  if (!Array.isArray(visuals) || !visuals.length) return;
  [...new Set(visuals.map(visual => visual.group))].forEach(name => { const option = document.createElement('option'); option.value = name; option.textContent = name; group.append(option); });
  const page = dialog.querySelector('[data-visual-modal-page]');
  const content = dialog.querySelector('[data-visual-modal-content]');
  let lastTrigger = null, request = 0, rendererPromise, selectedIndex = -1;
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
  async function selectVisual(index) {
    if (index < 0 || index >= visuals.length) return;
    selectedIndex = index;
    const visual = visuals[index], current = ++request;
    const asset = dialog.dataset.assetsBase + visual.file;
    group.value = visual.group;
    item.replaceChildren();
    visuals.filter(entry => entry.group === visual.group).forEach(entry => { const option = document.createElement('option'); option.value = entry.id; option.textContent = entry.title; item.append(option); });
    item.value = visual.id;
    previous.disabled = index === 0; next.disabled = index === visuals.length - 1;
    dialog.setAttribute('aria-label', 'Visual preview: ' + visual.title);
    page.href = dialog.dataset.pagesBase + visual.section + '/' + visual.id + '/';
    content.replaceChildren();
    if (visual.type === 'diagram') {
      const status = document.createElement('p'); status.setAttribute('role', 'status'); status.textContent = 'Loading diagram…'; content.append(status);
      try {
        const [mermaid, response] = await Promise.all([renderer(), fetch(asset)]);
        if (!response.ok) throw Error('Diagram unavailable');
        const source = await response.text();
        mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'default',flowchart:{useMaxWidth:false},sequence:{useMaxWidth:false}});
        const result = await mermaid.render('stream-visual-preview-' + current, source);
        if (request !== current || !dialog.open) return;
        const wrap = document.createElement('div'); wrap.dataset.previewDiagram = ''; wrap.innerHTML = result.svg;
        const svg = wrap.querySelector('svg');
        if (svg) { svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', visual.title); }
        content.replaceChildren(wrap);
      } catch {
        if (request === current && dialog.open) status.textContent = 'The preview could not be loaded. Open the standalone page to try again.';
      }
    } else if (visual.type === 'image') {
      const img = document.createElement('img'); img.className = 'stream-visual-modal-image';
      img.src = visual.full_url; img.alt = visual.title; content.append(img);
    } else if (visual.type === 'video') {
      const video = document.createElement('video'); video.controls = true; video.preload = 'metadata';
      video.poster = dialog.dataset.assetsBase + visual.thumb; video.src = visual.full_url; content.append(video);
    } else if (visual.type === 'document') {
      const p = document.createElement('p'); p.setAttribute('role', 'status');
      const a = document.createElement('a'); a.href = visual.source; a.textContent = 'Open the document at its canonical source ↗';
      p.append(a); content.append(p);
    } else if ((visual.canonical_path || '').includes('design/visual-reference')) {
      const p = document.createElement('p'); p.setAttribute('role', 'status');
      const a = document.createElement('a'); a.href = visual.source; a.textContent = 'Open this visual at its canonical source ↗';
      p.append(a); content.append(p);
    } else {
      const frame = document.createElement('iframe'); frame.title = visual.title; frame.src = asset;
      frame.setAttribute('sandbox', 'allow-scripts allow-same-origin');
      if (['now-agent-operator', 'the-64-acts'].includes(visual.id)) {
        const resize = fitStaticMockup(frame);
        frame._visualResize = resize;
      }
      content.append(frame);
    }
  }
  document.querySelectorAll('[data-visual-preview]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => {
      const index = visuals.findIndex(visual => visual.id === button.dataset.id);
      if (index < 0) return;
      lastTrigger = button;
      dialog.showModal();
      selectVisual(index);
    });
  });
  group.addEventListener('change', () => selectVisual(visuals.findIndex(visual => visual.group === group.value)));
  item.addEventListener('change', () => selectVisual(visuals.findIndex(visual => visual.id === item.value)));
  previous.addEventListener('click', () => selectVisual(selectedIndex - 1));
  next.addEventListener('click', () => selectVisual(selectedIndex + 1));
  dialog.querySelector('[data-visual-modal-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { request++; content.replaceChildren(); lastTrigger?.focus(); });
  window.addEventListener('resize', () => content.querySelector('iframe')?._visualResize?.());
})();
