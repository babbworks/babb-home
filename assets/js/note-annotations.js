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
      rail.innerHTML = '<h2>Highlights &amp; comments</h2><p class="note-annotation-hint">Select text to save a highlight or add a comment beside it.</p><div data-note-annotation-list></div>';
      container.append(rail);
      ownsRail = true;
    }
    const list = rail.querySelector('[data-note-annotation-list]');
    if (!list) return () => {};

    const fab = document.createElement('button');
    fab.type = 'button'; fab.className = 'reader-article-comment note-comment-fab';
    fab.setAttribute('aria-label', 'Comment on article'); fab.title = 'Comment on article';
    fab.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 4h16v12H9l-5 4z"/></svg>';
    container.append(fab);

    const openDb = () => new Promise((resolve, reject) => {
      const request = indexedDB.open('babb-reader', 5);
      request.onupgradeneeded = () => {
        const db = request.result;
        for (const [name, keyPath] of [['articles','path'],['highlights','id'],['comments','id'],['history','path'],['navigation','id']])
          if (!db.objectStoreNames.contains(name)) db.createObjectStore(name, {keyPath});
      };
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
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
      url.searchParams.set('reader', 'highlights'); url.searchParams.set('highlight', item.id); url.hash = item.post.path;
      return url.href;
    }
    function quoteRect(quote) {
      if (!quote) return null;
      const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (node.parentElement?.closest('pre,code,script,style')) continue;
        const at = node.nodeValue.indexOf(quote); if (at < 0) continue;
        const range = document.createRange(); range.setStart(node, at); range.setEnd(node, at + quote.length);
        return range.getBoundingClientRect();
      }
      return null;
    }
    function drawLines() {
      document.querySelector('[data-note-lines]')?.remove();
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.dataset.noteLines = ''; svg.classList.add('note-annotation-lines');
      svg.setAttribute('width', innerWidth); svg.setAttribute('height', innerHeight); svg.setAttribute('viewBox', `0 0 ${innerWidth} ${innerHeight}`);
      for (const card of list.querySelectorAll('[data-anchor]')) {
        const target = quoteRect(card.dataset.anchor), box = card.getBoundingClientRect(); if (!target) continue;
        const path = document.createElementNS(svg.namespaceURI, 'path');
        path.setAttribute('d', `M ${target.right} ${target.top + target.height / 2} C ${target.right + 45} ${target.top + target.height / 2}, ${box.left - 40} ${box.top + 18}, ${box.left} ${box.top + 18}`);
        path.setAttribute('fill', 'none'); path.setAttribute('stroke', '#9aa19a'); path.setAttribute('stroke-width', '1'); path.setAttribute('stroke-dasharray', '2 4'); svg.append(path);
      }
      document.body.append(svg);
    }
    function decorate() {
      const items = marks.filter(item => item.text).sort((a, b) => b.text.length - a.text.length);
      if (!items.length) return;
      const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT), nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(node => {
        if (node.parentElement?.closest('pre,code,a,mark')) return;
        for (const item of items) {
          const at = node.nodeValue.indexOf(item.text); if (at < 0) continue;
          const range = document.createRange(); range.setStart(node, at); range.setEnd(node, at + item.text.length);
          const mark = document.createElement('mark'); mark.className = 'reader-saved-highlight'; mark.textContent = item.text;
          const link = document.createElement('a'); link.className = 'stream-saved-highlight-link'; link.href = highlightUrl(item); link.title = 'Open this saved highlight in Highlights';
          link.append(mark); range.deleteContents(); range.insertNode(link); break;
        }
      });
    }
    function addCard(kind, item) {
      const card = document.createElement('article'); card.className = 'note-annotation-card'; card.dataset.anchor = item.text || item.quote || '';
      const label = document.createElement('small'); label.textContent = kind === 'highlight' ? 'HIGHLIGHT' : 'COMMENT'; card.append(label);
      if (kind === 'highlight') {
        const quote = document.createElement('blockquote'); quote.textContent = item.text; card.append(quote);
        (item.comments || []).forEach(comment => { const p = document.createElement('p'); p.className = 'note-annotation-comment'; p.textContent = comment.text; card.append(p); });
        const composer = document.createElement('div'); composer.className = 'note-annotation-composer';
        const input = document.createElement('textarea'); input.placeholder = 'Write a comment…'; input.setAttribute('aria-label', 'Comment on this highlight');
        const save = document.createElement('button'); save.type = 'button'; save.textContent = 'Add comment';
        save.addEventListener('click', async () => { const text = input.value.trim(); if (!text) return; item.comments = [...(item.comments || []), {id: crypto.randomUUID(), text, createdAt: new Date().toISOString()}]; await put('highlights', item); await refresh(); });
        composer.append(input, save); card.append(composer);
      } else {
        const p = document.createElement('p'); p.className = 'note-annotation-comment'; p.textContent = item.text; card.append(p);
        if (item.quote) { const link = document.createElement('a'); link.href = '#' + encodeURIComponent(post.path); link.textContent = item.quote; link.className = 'note-annotation-quote'; card.append(link); }
      }
      list.append(card);
    }
    async function refresh() {
      marks = (await all('highlights')).filter(item => item.post?.path === post.path);
      comments = (await all('comments')).filter(item => item.post?.path === post.path);
      list.replaceChildren(); marks.forEach(item => addCard('highlight', item)); comments.forEach(item => addCard('comment', item));
      decorate(); drawLines();
    }
    function removePrompt() { document.querySelector('[data-note-selection]')?.remove(); }
    function showComposer(quote, highlight = null) {
      rail.querySelector('.note-annotation-compose')?.remove();
      const box = document.createElement('section'); box.className = 'note-annotation-compose';
      const title = document.createElement('h3'); title.textContent = highlight ? 'Save highlight' : 'Add comment';
      const field = document.createElement('textarea'); field.placeholder = 'Write a comment…'; field.setAttribute('aria-label', 'Write a comment');
      const actions = document.createElement('div'); actions.className = 'note-annotation-compose-actions';
      const save = document.createElement('button'); save.type = 'button'; save.textContent = 'Add comment';
      const cancel = document.createElement('button'); cancel.type = 'button'; cancel.textContent = 'Cancel';
      actions.append(save, cancel); box.append(title, field, actions); rail.insertBefore(box, list);
      save.addEventListener('click', async () => { const text = field.value.trim(); if (!text) return; const entry = {id: crypto.randomUUID(), post, text, quote, createdAt: new Date().toISOString()}; if (highlight) { highlight.comments = [...(highlight.comments || []), {id: entry.id, text, createdAt: entry.createdAt}]; await put('highlights', highlight); } else await put('comments', entry); box.remove(); await refresh(); });
      cancel.addEventListener('click', () => box.remove()); field.focus();
    }
    function showSelectionActions() {
      const selection = getSelection(), value = selection?.toString().trim();
      if (!value || !selection.rangeCount || !body.contains(selection.anchorNode) || !body.contains(selection.focusNode)) return;
      picked = value; removePrompt();
      const range = selection.getRangeAt(0), rect = range.getBoundingClientRect(), actions = document.createElement('div');
      actions.className = 'note-selection-actions'; actions.dataset.noteSelection = '';
      actions.style.top = `${Math.max(8, scrollY + rect.bottom + 8)}px`; actions.style.left = `${Math.max(8, Math.min(innerWidth - 250, rect.left))}px`;
      actions.addEventListener('mousedown', event => event.preventDefault());
      const save = document.createElement('button'); save.type = 'button'; save.textContent = 'Save highlight';
      save.addEventListener('click', async () => { const item = {id: crypto.randomUUID(), post, text: picked, createdAt: new Date().toISOString(), comments: []}; await put('highlights', item); removePrompt(); await refresh(); showComposer(picked, item); });
      const comment = document.createElement('button'); comment.type = 'button'; comment.textContent = 'Add comment'; comment.addEventListener('click', () => { removePrompt(); showComposer(picked); });
      actions.append(save, comment); document.body.append(actions);
    }
    const scheduleSelection = () => { clearTimeout(selectionTimer); selectionTimer = setTimeout(showSelectionActions, 60); };
    const onSelectionChange = () => { if (getSelection()?.toString().trim()) scheduleSelection(); };
    const onPointerDown = event => { if (!(event.target instanceof Element) || !event.target.closest('[data-note-selection]')) removePrompt(); };
    const onScroll = () => { removePrompt(); drawLines(); };
    listen(document, 'mouseup', scheduleSelection, true); listen(document, 'pointerup', scheduleSelection, true); listen(document, 'touchend', scheduleSelection, true); listen(document, 'keyup', scheduleSelection, true);
    listen(document, 'selectionchange', onSelectionChange); listen(document, 'pointerdown', onPointerDown, true);
    listen(window, 'scroll', onScroll, {passive: true}); listen(window, 'resize', drawLines);
    listen(fab, 'click', () => showComposer(''));
    refresh().catch(() => { rail.querySelector('.note-annotation-hint').textContent = 'Highlights and comments are unavailable in this browser.'; });

    activeDispose = () => {
      clearTimeout(selectionTimer); listeners.forEach(remove => remove());
      rail.querySelector('.note-annotation-compose')?.remove(); fab.remove(); removePrompt();
      document.querySelector('[data-note-lines]')?.remove(); if (ownsRail) rail.remove();
    };
    return activeDispose;
  }

  window.BabbNoteAnnotations = {mount, dispose: () => { activeDispose?.(); activeDispose = null; }};
  if (document.querySelector('[data-note-annotations]')) mount(document);
})();
