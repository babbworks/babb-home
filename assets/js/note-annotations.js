/* The side column of a note: Highlights, Comments and Discussion.
   Highlights and comments float level with their passages; the one being read
   (or clicked) lines up exactly and its neighbours move out of the way.
   Discussion is a stacked list of comments on the note as a whole. */
(() => {
  const TABS = [['highlights', 'Highlights'], ['comments', 'Comments'], ['discussion', 'Discussion']];
  const EMPTY = {
    highlights: 'Select text in the note to highlight it.',
    comments: 'Select text in the note to comment on it.',
    discussion: 'No comments on this note yet.',
  };
  const GAP = 12;
  const READING_LINE = 0.35; // of the window's height: the passage being read
  let activeDispose = null;

  const element = (tag, className, text) => {
    const made = document.createElement(tag);
    if (className) made.className = className;
    if (text !== undefined) made.textContent = text;
    return made;
  };
  const button = (className, text, act) => {
    const made = element('button', className, text);
    made.type = 'button';
    made.addEventListener('click', act);
    return made;
  };
  const day = value => new Intl.DateTimeFormat(undefined, {dateStyle: 'medium'}).format(new Date(value));
  const saveKeys = (field, save) => field.addEventListener('keydown', event => {
    if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) { event.preventDefault(); save(); }
  });

  function mount(container = document, suppliedPost = null) {
    activeDispose?.();
    const text = window.BabbNoteText;
    const body = container.querySelector('.stream-article-body');
    const article = body?.closest('.stream-article');
    if (!text || !article) return () => {};
    let post = suppliedPost;
    if (!post) {
      try { post = JSON.parse(container.querySelector('[data-note-post]')?.textContent || '{}'); }
      catch { return () => {}; }
    }
    if (post.telegraph_path && !post.path) post = {...post, path: post.telegraph_path};
    if (!post.path) return () => {};

    // The article becomes two columns: what is read, and the notes beside it.
    let reading = article.querySelector(':scope > .stream-article-reading');
    if (!reading) {
      reading = element('div', 'stream-article-reading');
      reading.append(...article.childNodes);
      article.append(reading);
    }
    const rail = container.querySelector('[data-note-annotations]') || element('aside', 'note-annotation-rail');
    rail.dataset.noteAnnotations = '';
    rail.setAttribute('aria-label', 'Highlights and comments');
    const tabs = element('nav', 'note-annotation-tabs');
    tabs.setAttribute('role', 'tablist');
    const list = element('div', 'note-annotation-list');
    list.dataset.noteAnnotationList = '';
    rail.replaceChildren(tabs, list);
    article.append(rail);
    article.classList.add('is-annotated');

    const narrow = matchMedia('(max-width: 979px)');
    const params = new URLSearchParams(location.search);
    const linked = params.get('annotation') || (params.get('reader') === 'highlights' ? params.get('highlight') : '');
    let tab = 'highlights', highlights = [], comments = [], shown = [], latest = Promise.resolve();
    let focus = linked || '', pinnedAt = linked ? Infinity : null, turn = 0, frame = 0;
    const cleanups = [];
    const listen = (target, name, handler, options) => {
      target.addEventListener(name, handler, options);
      cleanups.push(() => target.removeEventListener(name, handler, options));
    };

    TABS.forEach(([id, label]) => {
      const made = button('', label, () => { tab = id; render(); });
      made.role = 'tab';
      made.dataset.tab = id;
      tabs.append(made);
    });

    const read = async store => {
      const db = await window.BabbReaderStorage.open();
      return new Promise((resolve, reject) => {
        const tx = db.transaction(store, 'readonly'), request = tx.objectStore(store).getAll();
        tx.oncomplete = () => { db.close(); resolve(request.result || []); };
        tx.onerror = () => { db.close(); reject(tx.error); };
      });
    };
    const put = async (store, value) => {
      const db = await window.BabbReaderStorage.open();
      await new Promise((resolve, reject) => {
        const tx = db.transaction(store, 'readwrite');
        tx.objectStore(store).put(value);
        tx.oncomplete = () => { db.close(); resolve(); };
        tx.onerror = () => { db.close(); reject(tx.error); };
      });
      text.changed();
      await latest; // so that what was just written is listed
    };

    // What the current tab lists, in the order it is listed.
    function entries() {
      // Early highlights kept a single comment in `comment`.
      const written = mark => mark.comments?.length ? mark.comments
        : mark.comment ? [{text: mark.comment, createdAt: mark.createdAt}] : [];
      const onHighlights = highlights.flatMap(mark => written(mark).map(comment => ({
        id: comment.id || `${mark.id}-${comment.createdAt}`, passage: mark.id, quote: mark.text,
        anchorStart: mark.anchorStart, body: comment.text, date: comment.createdAt,
      })));
      if (tab === 'highlights') {
        return highlights.map(mark => ({id: mark.id, passage: mark.id, quote: mark.text, anchorStart: mark.anchorStart,
          body: mark.text, count: written(mark).length}));
      }
      if (tab === 'comments') {
        return [...onHighlights, ...comments.filter(item => item.quote).map(item => ({
          id: item.id, passage: item.id, quote: item.quote, anchorStart: item.anchorStart,
          body: item.text, date: item.createdAt,
        }))];
      }
      return comments.filter(item => !item.quote)
        .map(item => ({id: item.id, body: item.text, date: item.createdAt}))
        .sort((a, b) => String(b.date).localeCompare(String(a.date)));
    }

    function card(entry) {
      const note = element('article', `note-annotation-note is-${tab}`);
      note.dataset.annotationId = entry.id;
      if (entry.passage) {
        note.dataset.highlightId = entry.passage;
        note.tabIndex = 0;
      }
      if (tab === 'comments') note.append(element('p', 'note-annotation-quote', entry.quote));
      note.append(element('p', 'note-annotation-comment', entry.body));
      if (entry.date) {
        const time = element('time', '', day(entry.date));
        time.dateTime = entry.date;
        note.append(time);
      }
      if (entry.count) note.append(element('span', 'note-annotation-count', `${entry.count} ${entry.count === 1 ? 'comment' : 'comments'}`));
      return note;
    }

    const anchorTop = entry => {
      const mark = text.markOf(body, entry.passage);
      if (mark) return mark.getClientRects()[0]?.top;
      return text.rangeFor(body, entry.quote, entry.anchorStart)?.getClientRects()[0]?.top;
    };

    function render() {
      tabs.querySelectorAll('button').forEach(made => {
        made.setAttribute('aria-selected', String(made.dataset.tab === tab));
      });
      rail.classList.toggle('is-discussion', tab === 'discussion');
      shown = entries();
      if (tab !== 'discussion') {
        shown.forEach(entry => { entry.at = text.locate(body.textContent, entry.quote, entry.anchorStart)?.[0] ?? Infinity; });
        shown.sort((a, b) => a.at - b.at || String(a.date).localeCompare(String(b.date)));
      }
      list.replaceChildren(...shown.map(card));
      if (tab === 'discussion') {
        list.prepend(button('note-annotation-add', 'Add a comment', openDialog));
        list.scrollTop = 0;
      }
      if (!shown.length) list.append(element('p', 'note-annotation-empty', EMPTY[tab]));
      chooseFocus();
      layout();
    }

    // The clicked passage stays focused until the reader scrolls on.
    function chooseFocus() {
      if (tab === 'discussion') return;
      if (pinnedAt === Infinity) pinnedAt = scrollY;
      if (pinnedAt !== null && Math.abs(scrollY - pinnedAt) < 40) return;
      pinnedAt = null;
      let best = null, distance = Infinity;
      shown.forEach(entry => {
        const top = anchorTop(entry);
        if (top === undefined || top < 0 || top > innerHeight) return;
        const away = Math.abs(top - innerHeight * READING_LINE);
        if (away < distance - 1) { best = entry; distance = away; }
      });
      if (best) focus = best.passage;
    }

    function layout() {
      const cards = [...list.querySelectorAll('.note-annotation-note')];
      const focusAt = shown.findIndex(entry => entry.passage && entry.passage === focus);
      cards.forEach((note, i) => note.classList.toggle('is-focused', i === focusAt));
      body.querySelectorAll('mark[data-highlight-id]').forEach(mark => {
        mark.classList.toggle('is-focused', tab !== 'discussion' && mark.dataset.highlightId === focus);
      });
      const floating = tab !== 'discussion' && !narrow.matches;
      list.classList.toggle('is-floating', floating);
      if (!floating) {
        cards.forEach(note => { note.style.top = ''; });
        list.style.height = '';
        return;
      }
      const origin = list.getBoundingClientRect().top;
      let last = 0;
      const items = cards.map((note, i) => {
        const top = anchorTop(shown[i]);
        if (top !== undefined) last = top - origin;
        return {want: last, height: note.offsetHeight};
      });
      const tops = text.pack(items, GAP, focusAt);
      cards.forEach((note, i) => { note.style.top = `${tops[i]}px`; });
      list.style.height = cards.length ? `${tops.at(-1) + items.at(-1).height}px` : '';
    }

    function show(passage) {
      focus = passage;
      pinnedAt = scrollY;
      if (tab === 'discussion' || !shown.some(entry => entry.passage === passage)) {
        tab = highlights.some(mark => mark.id === passage) ? 'highlights' : 'comments';
        render();
        focus = passage;
      }
      layout();
      if (narrow.matches) list.querySelector('.is-focused')?.scrollIntoView({block: 'nearest'});
    }

    async function refresh() {
      const mine = ++turn;
      const [marks, notes] = await Promise.all([read('highlights'), read('comments')]);
      if (mine !== turn) return;
      highlights = marks.filter(item => item.post?.path === post.path);
      comments = notes.filter(item => item.post?.path === post.path);
      text.decorate(body, highlights, 'reader-saved-highlight');
      text.decorate(body, comments.filter(item => item.quote).map(item => ({id: item.id, text: item.quote, anchorStart: item.anchorStart})), 'note-comment-mark');
      body.querySelectorAll('mark[data-highlight-id]').forEach(mark => { mark.tabIndex = 0; });
      render();
    }

    // ---------------------------------------------------------- writing
    const closeComposer = () => document.querySelector('.note-composer')?.remove();
    const closeSelection = () => document.querySelector('[data-note-selection]')?.remove();

    // A comment on the whole note.
    function openDialog() {
      document.querySelector('dialog.note-dialog')?.remove();
      const dialog = element('dialog', 'note-dialog');
      dialog.setAttribute('aria-labelledby', 'note-dialog-title');
      const title = element('h2', '', 'Comment on this note');
      title.id = 'note-dialog-title';
      const field = element('textarea');
      field.placeholder = 'What do you want to say about it?';
      field.setAttribute('aria-label', 'Your comment');
      let saving = false;
      const save = async () => {
        const value = field.value.trim();
        if (!value) { field.focus(); return; }
        if (saving) return;
        saving = true;
        tab = 'discussion';
        await put('comments', {id: crypto.randomUUID(), post, text: value, quote: '', createdAt: new Date().toISOString()});
        dialog.close();
      };
      saveKeys(field, save);
      const actions = element('div', 'note-dialog-actions');
      actions.append(element('small', '', 'Saved in this browser only'),
        button('is-quiet', 'Cancel', () => dialog.close()), button('', 'Save comment', save));
      dialog.append(title, element('p', 'note-dialog-subject', post.title || ''), field, actions);
      dialog.addEventListener('close', () => dialog.remove());
      document.body.append(dialog);
      dialog.showModal();
      field.focus();
    }

    // A comment on a passage, written beside the selection.
    function openComposer(passage, rect) {
      closeComposer();
      const box = element('section', 'note-composer');
      const field = element('textarea');
      field.placeholder = 'Comment on this passage';
      field.setAttribute('aria-label', 'Comment on this passage');
      const save = async () => {
        const value = field.value.trim();
        if (!value) { field.focus(); return; }
        const createdAt = new Date().toISOString(), id = crypto.randomUUID();
        if (passage.highlight) {
          const current = (await read('highlights')).find(item => item.id === passage.highlight) || {};
          closeComposer();
          await put('highlights', {...current, comments: [...(current.comments || []), {id, text: value, createdAt}]});
        } else {
          closeComposer();
          await put('comments', {id, post, text: value, quote: passage.text, anchorStart: passage.anchorStart, createdAt});
        }
        tab = 'comments';
        show(passage.highlight || id);
      };
      saveKeys(field, save);
      field.addEventListener('keydown', event => { if (event.key === 'Escape') closeComposer(); });
      const actions = element('div', 'note-dialog-actions');
      actions.append(button('is-quiet', 'Cancel', closeComposer), button('', 'Save comment', save));
      box.append(field, actions);
      box.style.top = `${Math.max(8, scrollY + rect.bottom + 8)}px`;
      box.style.left = `${Math.max(8, Math.min(innerWidth - 348, rect.left))}px`;
      document.body.append(box);
      field.focus({preventScroll: true});
    }

    function offerSelection() {
      const selection = getSelection();
      if (!selection?.rangeCount || selection.isCollapsed) return;
      const range = selection.getRangeAt(0), passage = text.capture(body, range);
      if (!passage) return;
      closeSelection();
      const rect = range.getBoundingClientRect(), actions = element('div', 'note-selection-actions');
      actions.dataset.noteSelection = '';
      actions.style.top = `${Math.max(8, scrollY + rect.bottom + 8)}px`;
      actions.style.left = `${Math.max(8, Math.min(innerWidth - 270, rect.left))}px`;
      actions.addEventListener('mousedown', event => event.preventDefault());
      const done = () => { closeSelection(); getSelection().removeAllRanges(); };
      actions.append(
        button('', 'Add highlight', async () => {
          const item = {id: crypto.randomUUID(), post, ...passage, createdAt: new Date().toISOString(), comments: []};
          done();
          tab = 'highlights';
          await put('highlights', item);
          openComposer({highlight: item.id}, rect);
        }),
        button('is-quiet', 'Add comment', () => { done(); openComposer(passage, rect); }));
      document.body.append(actions);
    }

    const fab = button('reader-article-comment note-comment-fab', '', openDialog);
    fab.setAttribute('aria-label', 'Comment on this note');
    fab.title = 'Comment on this note';
    fab.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 4h16v12H9l-5 4z"/></svg>';
    article.append(fab);

    // ---------------------------------------------------------- events
    let selectionTimer;
    const later = () => { clearTimeout(selectionTimer); selectionTimer = setTimeout(offerSelection, 60); };
    ['mouseup', 'touchend', 'keyup', 'selectionchange'].forEach(name => listen(document, name, later, true));
    listen(document, 'pointerdown', event => {
      if (event.target.closest?.('[data-note-selection], .note-composer')) return;
      closeSelection();
      // Unsent writing is not thrown away by a stray click.
      if (!document.querySelector('.note-composer textarea')?.value.trim()) closeComposer();
    }, true);
    const follow = target => {
      const mark = target.closest?.('mark[data-highlight-id]');
      if (!mark || target.closest('a') || !getSelection().isCollapsed) return false;
      show(mark.dataset.highlightId);
      return true;
    };
    listen(body, 'click', event => follow(event.target));
    listen(body, 'keydown', event => { if (event.key === 'Enter' && follow(event.target)) event.preventDefault(); });
    listen(list, 'click', event => {
      const note = event.target.closest('.note-annotation-note[data-highlight-id]');
      if (note && !event.target.closest('button')) show(note.dataset.highlightId);
    });
    listen(window, 'scroll', () => {
      closeSelection();
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const before = focus;
        chooseFocus();
        if (focus !== before) layout();
      });
    }, {passive: true});
    listen(window, 'resize', () => layout());
    listen(window, text.CHANGED, () => { latest = refresh().catch(() => {}); });
    const watcher = new ResizeObserver(() => layout());
    watcher.observe(reading);
    document.fonts?.ready.then(() => layout());

    refresh().then(() => {
      const mark = linked && text.markOf(body, linked);
      if (mark) { mark.scrollIntoView({block: 'center'}); show(linked); }
    }).catch(() => {
      list.replaceChildren(element('p', 'note-annotation-empty', 'Highlights and comments are unavailable in this browser.'));
    });

    activeDispose = () => {
      turn += 1;
      clearTimeout(selectionTimer);
      cancelAnimationFrame(frame);
      watcher.disconnect();
      cleanups.forEach(remove => remove());
      closeSelection();
      closeComposer();
      document.querySelector('dialog.note-dialog')?.remove();
      fab.remove();
      rail.remove();
      article.classList.remove('is-annotated');
      activeDispose = null;
    };
    return activeDispose;
  }

  window.BabbNoteAnnotations = {mount, dispose: () => activeDispose?.()};
  if (document.querySelector('[data-note-annotations]')) mount(document);
})();
