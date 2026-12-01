(() => {
  let activeDispose = null;

  function mount(container = document, suppliedPost = null) {
    activeDispose?.();
    const body = container.querySelector('.stream-article-body');
    if (!body) return () => {};

    let post = suppliedPost;
    if (!post) {
      try { post = JSON.parse(container.querySelector('[data-note-post]')?.textContent || '{}'); }
      catch { return () => {}; }
    }
    if (post?.telegraph_path && !post.path) post = {...post, path: post.telegraph_path};
    if (!post?.path) return () => {};

    let rail = container.querySelector('[data-note-annotations]');
    let ownsRail = false;
    if (!rail) {
      rail = document.createElement('aside');
      rail.className = 'note-annotation-rail';
      rail.dataset.noteAnnotations = '';
      rail.setAttribute('aria-label', 'Article highlights and comments');
      rail.innerHTML = '<div data-note-annotation-list></div>';
      container.append(rail);
      ownsRail = true;
    }
    const list = rail.querySelector('[data-note-annotation-list]');
    if (!list) return () => {};

    const tabs = document.createElement('nav'); tabs.className = 'note-annotation-tabs'; tabs.setAttribute('role', 'tablist'); tabs.setAttribute('aria-label', 'Page annotations');
    const tabButtons = new Map();
    const routeParams = new URLSearchParams(location.search);
    const focusedHighlightId = routeParams.get('annotation') || (location.hash && routeParams.get('reader') === 'highlights' ? routeParams.get('highlight') : '');
    let activeTab = 'highlights';
    for (const [id, label] of [['highlights','Highlights'],['comments','Comments'],['discussion','Discussion']]) {
      const button = document.createElement('button'); button.type = 'button'; button.role = 'tab'; button.textContent = label; button.dataset.tab = id;
      button.setAttribute('aria-selected', String(id === activeTab)); button.addEventListener('click', () => { activeTab = id; renderTab(); });
      tabs.append(button); tabButtons.set(id, button);
    }
    const marker = container.querySelector('.note-category-kicker'); let titleLine;
    if (marker) {
      titleLine = document.createElement('div'); titleLine.className = 'note-annotation-titleline';
      marker.before(titleLine); titleLine.append(marker, tabs);
    } else body.before(tabs);

    const fab = document.createElement('button');
    fab.type = 'button'; fab.className = 'reader-article-comment note-comment-fab';
    fab.setAttribute('aria-label', 'Comment on article'); fab.title = 'Comment on article';
    fab.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 4h16v12H9l-5 4z"/></svg>';
    container.append(fab);

    const openDb = () => window.BabbReaderStorage.open();
    const all = async store => {
      const db = await openDb();
      return new Promise((resolve, reject) => {
        const tx = db.transaction(store, 'readonly'), request = tx.objectStore(store).getAll();
        request.onsuccess = () => resolve(request.result || []);
        request.onerror = () => reject(request.error);
        tx.oncomplete = () => db.close(); tx.onerror = () => { db.close(); reject(tx.error); };
      });
    };
    const put = async (store, value) => {
      const db = await openDb();
      return new Promise((resolve, reject) => {
        const tx = db.transaction(store, 'readwrite'); tx.objectStore(store).put(value);
        tx.oncomplete = () => { db.close(); resolve(); };
        tx.onerror = () => { db.close(); reject(tx.error); };
      });
    };
    const listeners = [];
    const listen = (target, name, handler, options) => { target.addEventListener(name, handler, options); listeners.push(() => target.removeEventListener(name, handler, options)); };
    let marks = [], comments = [], picked = '', selectionTimer;

    function highlightUrl(item) {
      const url = new URL(post.notes_url || location.pathname, location.origin);
      url.searchParams.delete('reader'); url.searchParams.delete('highlight');
      url.searchParams.set('annotation', item.id); url.hash = item.post.path;
      return url.href;
    }
    function textNodes(root) {
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      return nodes;
    }
    function rangeAt(root, start, length) {
      if (!Number.isInteger(start) || start < 0 || length < 1) return null;
      const nodes = textNodes(root); let cursor = 0, startNode, endNode, startOffset = 0, endOffset = 0;
      for (const node of nodes) {
        const end = cursor + node.nodeValue.length;
        if (!startNode && start >= cursor && start <= end) { startNode = node; startOffset = start - cursor; }
        if (startNode && start + length <= end) { endNode = node; endOffset = start + length - cursor; break; }
        cursor = end;
      }
      if (!startNode || !endNode) return null;
      const range = document.createRange(); range.setStart(startNode, startOffset); range.setEnd(endNode, endOffset); return range;
    }
    function textOffset(root, target, offset) {
      let total = 0;
      for (const node of textNodes(root)) { if (node === target) return total + offset; total += node.nodeValue.length; }
      return null;
    }
    function matchRange(root, quote, anchorStart) {
      if (!quote) return null;
      if (Number.isInteger(anchorStart)) {
        const exact = rangeAt(root, anchorStart, quote.length);
        if (exact?.toString() === quote) return exact;
      }
      const nodes = textNodes(root), combined = nodes.map(node => node.nodeValue).join(''), at = combined.indexOf(quote);
      return at < 0 ? null : rangeAt(root, at, quote.length);
    }
    function quoteRects(quote, anchorStart) {
      const range = matchRange(body, quote, anchorStart);
      return range ? [...range.getClientRects()] : [];
    }
    function drawLines() {
      document.querySelector('[data-note-lines]')?.remove();
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.dataset.noteLines = ''; svg.classList.add('note-annotation-lines');
      svg.setAttribute('width', innerWidth); svg.setAttribute('height', innerHeight); svg.setAttribute('viewBox', `0 0 ${innerWidth} ${innerHeight}`);
      const edge = body.getBoundingClientRect().right;
      for (const note of list.querySelectorAll('.note-annotation-comment[data-anchor]')) {
        const rects = quoteRects(note.dataset.anchor, Number(note.dataset.anchorStart)), box = note.getBoundingClientRect(); if (!rects.length) continue;
        const first = rects[0], last = rects[rects.length - 1];
        const span = document.createElementNS(svg.namespaceURI, 'path');
        span.setAttribute('d', `M ${edge} ${first.top} L ${edge} ${last.bottom}`);
        span.setAttribute('fill', 'none'); span.setAttribute('stroke', '#9aa19a'); span.setAttribute('stroke-width', '1'); span.setAttribute('stroke-dasharray', '2 4'); svg.append(span);
        const connector = document.createElementNS(svg.namespaceURI, 'path');
        connector.setAttribute('d', `M ${first.left} ${first.top + first.height / 2} C ${edge + 20} ${first.top + first.height / 2}, ${box.left - 30} ${box.top + 12}, ${box.left} ${box.top + 12}`);
        connector.setAttribute('fill', 'none'); connector.setAttribute('stroke', '#9aa19a'); connector.setAttribute('stroke-width', '1'); connector.setAttribute('stroke-dasharray', '2 4'); svg.append(connector);
      }
      document.body.append(svg);
    }
    function decorate() {
      const items = marks.filter(item => item.text).sort((a, b) => (a.anchorStart ?? Number.MAX_SAFE_INTEGER) - (b.anchorStart ?? Number.MAX_SAFE_INTEGER));
      for (const item of items) {
        const range = matchRange(body, item.text, item.anchorStart);
        if (!range || range.startContainer.parentElement?.closest('pre,code,a,mark') || range.endContainer.parentElement?.closest('pre,code,a,mark')) continue;
        const mark = document.createElement('mark'); mark.className = 'reader-saved-highlight';
        mark.dataset.highlightId = item.id;
        const link = document.createElement('a'); link.className = 'stream-saved-highlight-link'; link.href = highlightUrl(item); link.title = 'Open this saved highlight in Highlights';
        mark.append(range.extractContents()); link.append(mark); range.insertNode(link);
      }
    }
    function addCard(kind, item) {
      const note = document.createElement('article'); note.className = `note-annotation-note note-annotation-${kind}`;
      note.dataset.annotationId = item.id || '';
      if (item.id && item.id === focusedHighlightId) note.classList.add('note-annotation-focused');
      const anchor = item.text || item.quote || ''; if (anchor) note.dataset.anchor = anchor;
      if (Number.isInteger(item.anchorStart)) note.dataset.anchorStart = String(item.anchorStart);
      const text = document.createElement('p'); text.className = 'note-annotation-comment'; text.textContent = kind === 'highlight' ? item.text : item.text;
      note.append(text);
      if (kind !== 'highlight' && item.createdAt) { const date = document.createElement('time'); date.dateTime = item.createdAt; date.textContent = new Intl.DateTimeFormat(undefined, {dateStyle:'medium'}).format(new Date(item.createdAt)); note.append(date); }
      list.append(note);
    }
    function renderTab() {
      tabButtons.forEach((button, id) => button.setAttribute('aria-selected', String(id === activeTab)));
      list.replaceChildren();
      let entries = [];
      if (activeTab === 'highlights') entries = marks.map(item => ({kind:'highlight', item}));
      if (activeTab === 'comments') {
        entries = comments.filter(item => item.quote).map(item => ({kind:'comment', item}));
        marks.forEach(mark => (mark.comments || []).forEach(comment => entries.push({kind:'comment', item:{...comment, quote:mark.text, anchorStart:mark.anchorStart}})));
      }
      if (activeTab === 'discussion') entries = comments.filter(item => !item.quote).map(item => ({kind:'comment', item}));
      if (!entries.length) {
        const empty = document.createElement('p'); empty.className = 'note-annotation-empty';
        empty.textContent = ({highlights:'No highlights on this page yet.',comments:'No comments on this page yet.',discussion:'No page discussion yet.'})[activeTab];
        list.append(empty); list.style.height = 'auto'; drawLines(); return;
      }
      entries.sort((a,b) => {
        const ar = quoteRects(a.item.text || a.item.quote, a.item.anchorStart)[0], br = quoteRects(b.item.text || b.item.quote, b.item.anchorStart)[0];
        return (ar?.top ?? Number.MAX_SAFE_INTEGER) - (br?.top ?? Number.MAX_SAFE_INTEGER);
      });
      entries.forEach(entry => addCard(entry.kind, entry.item));
      layoutNotes(); drawLines();
    }
    function layoutNotes() {
      const railTop = rail.getBoundingClientRect().top;
      const viewportBottom = innerHeight;
      let packedBottom = -Infinity;
      let maxBottom = 0;
      for (const note of list.children) {
        const rects = quoteRects(note.dataset.anchor, Number(note.dataset.anchorStart)), anchorTop = rects[0]?.top;
        const hasAnchor = anchorTop !== undefined;
        const desiredTop = hasAnchor ? anchorTop - railTop : 0;
        const startsInRail = !hasAnchor || (anchorTop >= railTop && anchorTop < viewportBottom);
        const top = !hasAnchor ? Math.max(0, packedBottom + 14) : startsInRail ? Math.max(desiredTop, packedBottom + 14) : desiredTop;
        note.style.top = `${top}px`; note.style.position = 'absolute';
        const bottom = top + note.getBoundingClientRect().height;
        maxBottom = Math.max(maxBottom, bottom);
        if (startsInRail) packedBottom = bottom;
      }
      list.style.height = `${Math.max(0, maxBottom)}px`;
    }
    async function refresh() {
      marks = (await all('highlights')).filter(item => item.post?.path === post.path);
      comments = (await all('comments')).filter(item => item.post?.path === post.path);
      decorate(); renderTab();
    }
    function removePrompt() { document.querySelector('[data-note-selection]')?.remove(); }
    function showComposer(quote, highlight = null, options = {}) {
      rail.querySelector('.note-annotation-compose')?.remove();
      document.querySelector('.note-annotation-modal')?.remove();
      const box = document.createElement('section'); box.className = `note-annotation-compose${options.pageLevel ? ' note-annotation-modal' : options.floating ? ' note-annotation-popover' : ''}`;
      if (options.pageLevel) { box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Save to Page'); }
      const title = document.createElement('h3'); title.textContent = options.pageLevel ? 'Save to Page' : 'Add comment';
      const field = document.createElement('textarea'); field.placeholder = 'Write a comment…'; field.setAttribute('aria-label', 'Write a comment');
      const actions = document.createElement('div'); actions.className = 'note-annotation-compose-actions';
      const save = document.createElement('button'); save.type = 'button'; save.textContent = 'Add comment';
      const cancel = document.createElement('button'); cancel.type = 'button'; cancel.textContent = 'Cancel';
      actions.append(save, cancel); box.append(title, field, actions);
      if (options.pageLevel) document.body.append(box);
      else if (options.floating) {
        const rect = quoteRects(quote)[0]; box.style.position = 'absolute';
        box.style.top = `${Math.max(8, scrollY + (rect?.bottom || 140) + 8)}px`;
        box.style.left = `${Math.max(8, Math.min(innerWidth - 340, rect?.left || 20))}px`;
        document.body.append(box);
      } else rail.insertBefore(box, list);
      save.addEventListener('click', async () => { const text = field.value.trim(); if (!text) return; const entry = {id: crypto.randomUUID(), post, text, quote, anchorStart: options.anchorStart ?? highlight?.anchorStart, createdAt: new Date().toISOString()}; if (highlight) { highlight.comments = [...(highlight.comments || []), {id: entry.id, text, createdAt: entry.createdAt}]; await put('highlights', highlight); } else await put('comments', entry); box.remove(); await refresh(); });
      cancel.addEventListener('click', () => box.remove()); field.focus();
    }
    function showSelectionActions() {
      const selection = getSelection(), value = selection?.toString().trim();
      if (!value || !selection.rangeCount || !body.contains(selection.anchorNode) || !body.contains(selection.focusNode)) return;
      picked = value; removePrompt();
      const range = selection.getRangeAt(0), rect = range.getBoundingClientRect(), actions = document.createElement('div');
      const anchorStart = textOffset(body, range.startContainer, range.startOffset);
      actions.className = 'note-selection-actions'; actions.dataset.noteSelection = '';
      actions.style.top = `${Math.max(8, scrollY + rect.bottom + 8)}px`; actions.style.left = `${Math.max(8, Math.min(innerWidth - 250, rect.left))}px`;
      actions.addEventListener('mousedown', event => event.preventDefault());
      const save = document.createElement('button'); save.type = 'button'; save.textContent = 'Add highlight';
      save.addEventListener('click', async () => { const item = {id: crypto.randomUUID(), post, text: picked, anchorStart, anchorEnd: Number.isInteger(anchorStart) ? anchorStart + picked.length : undefined, createdAt: new Date().toISOString(), comments: []}; await put('highlights', item); removePrompt(); await refresh(); showComposer(picked, item, {floating:true}); });
      const comment = document.createElement('button'); comment.type = 'button'; comment.textContent = 'Add comment'; comment.addEventListener('click', () => { removePrompt(); showComposer(picked, null, {floating:true, anchorStart}); });
      actions.append(save, comment); document.body.append(actions);
    }
    const scheduleSelection = () => { clearTimeout(selectionTimer); selectionTimer = setTimeout(showSelectionActions, 60); };
    const onSelectionChange = () => { if (getSelection()?.toString().trim()) scheduleSelection(); };
    const onPointerDown = event => { if (!(event.target instanceof Element) || !event.target.closest('[data-note-selection],.note-annotation-popover,.note-annotation-modal')) { removePrompt(); document.querySelector('.note-annotation-popover')?.remove(); } };
    const onScroll = () => { removePrompt(); document.querySelector('.note-annotation-popover')?.remove(); layoutNotes(); drawLines(); };
    listen(document, 'mouseup', scheduleSelection, true); listen(document, 'pointerup', scheduleSelection, true); listen(document, 'touchend', scheduleSelection, true); listen(document, 'keyup', scheduleSelection, true);
    listen(document, 'selectionchange', onSelectionChange); listen(document, 'pointerdown', onPointerDown, true);
    listen(window, 'scroll', () => { removePrompt(); layoutNotes(); drawLines(); }, {passive: true}); listen(window, 'resize', () => { layoutNotes(); drawLines(); });
    listen(fab, 'click', () => showComposer('', null, {pageLevel:true}));
    refresh().catch(() => {
      list.replaceChildren();
      const error = document.createElement('p'); error.className = 'note-annotation-empty';
      error.textContent = 'Highlights and comments are unavailable in this browser.';
      list.append(error);
    });

    activeDispose = () => {
      clearTimeout(selectionTimer); listeners.forEach(remove => remove());
      rail.querySelector('.note-annotation-compose')?.remove(); document.querySelector('.note-annotation-modal,.note-annotation-popover')?.remove(); fab.remove(); tabs.remove();
      if (titleLine) { titleLine.before(marker); titleLine.remove(); }
      removePrompt();
      document.querySelector('[data-note-lines]')?.remove(); if (ownsRail) rail.remove();
    };
    return activeDispose;
  }

  window.BabbNoteAnnotations = {mount, dispose: () => { activeDispose?.(); activeDispose = null; }};
  if (document.querySelector('[data-note-annotations]')) mount(document);
})();
