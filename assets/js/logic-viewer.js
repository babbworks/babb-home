(() => {
  const opener = document.querySelector('.logic-open');
  if (!opener || typeof HTMLDialogElement !== 'function') return;
  const KINDS = { math: 'Maths', logic: 'Logic', grammar: 'Grammar', definition: 'Definitions', question: 'Open questions' };
  const LABELS = { adopted: 'Adopted draft', open: 'Open', proposed: 'Proposed' };
  const make = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };
  const load = (tag, attributes) => new Promise((resolve, reject) => {
    const node = Object.assign(document.createElement(tag), attributes, { onload: resolve, onerror: reject });
    document.head.append(node);
  });
  const loadMaths = async base => {
    if (typeof renderMathInElement === 'function') return;
    if (!document.querySelector('link[href$="katex.min.css"]')) await load('link', { rel: 'stylesheet', href: `${base}katex.min.css` });
    await load('script', { src: `${base}katex.min.js` });
    await load('script', { src: `${base}auto-render.min.js` });
  };

  const dialog = make('dialog', 'logic-viewer');
  dialog.setAttribute('aria-labelledby', 'logic-viewer-title');
  document.body.append(dialog);
  let building = null;

  let elements = [];
  let byId = new Map();
  let filter = 'all';
  let list, chainView, searchBox, status, listScroll = 0, listFilter = 'all', openedFrom = null;
  let matches = null;

  // The address bar always holds a link to what is on screen.
  const setAddress = (view, id) => history.replaceState(history.state, '', LogicChain.address(view, id));
  // Returns the address to the page, unless a section link has already moved it on.
  const clearAddress = () => {
    if (LogicChain.route(location.hash)) history.replaceState(history.state, '', location.pathname + location.search);
  };
  const linkTo = (view, element) => new URL(element.url.split('#')[0] + LogicChain.address(view, element.id), location.origin).href;

  const maths = node => renderMathInElement(node, { delimiters: [{ left: '\\[', right: '\\]', display: true }, { left: '\\(', right: '\\)', display: false }], throwOnError: false });
  const labels = element => [element.version, element.state].filter(Boolean).map(value => make('span', `standing standing-${/^v\d/.test(value) ? 'version' : value}`, LABELS[value] || value));
  const button = (className, text, action) => {
    const node = make('button', className, text);
    node.type = 'button';
    node.addEventListener('click', action);
    return node;
  };

  const copyButton = (text, url) => {
    const control = button('logic-copy', text, async () => {
      try {
        await navigator.clipboard.writeText(url);
        control.textContent = 'Link copied';
        setTimeout(() => { control.textContent = text; }, 2000);
      } catch {
        const field = make('input', 'logic-link-field');
        field.readOnly = true; field.value = url; field.setAttribute('aria-label', 'Link, ready to copy');
        control.replaceWith(field); field.select();
      }
    });
    return control;
  };

  // The body is written, and its maths set, the first time a row opens.
  const setOpen = (row, open) => {
    const detail = row.querySelector('.logic-detail');
    row.querySelector('.logic-toggle').setAttribute('aria-expanded', String(open));
    detail.hidden = !open;
    if (!open || detail.childElementCount) return;
    const element = byId.get(row.dataset.id);
    const body = make('div', 'logic-body design-body');
    // Markup comes from this site's own build of its section files.
    body.innerHTML = element.before + element.html + element.after;
    const foot = make('p', 'logic-links');
    if (element.from.length) {
      foot.append(element.kind === 'question' ? 'About ' : 'Builds on ');
      element.from.forEach(id => foot.append(button('logic-from', byId.get(id).name, () => reveal(id, row.closest('.logic-view')))));
    }
    const go = make('a', 'logic-go', `Go to section: ${element.section_title}`); go.href = element.url;
    go.addEventListener('click', () => dialog.close());
    const actions = make('span', 'logic-actions');
    actions.append(copyButton('Copy link', linkTo('list', element)), go);
    foot.append(actions);
    detail.append(body, foot);
    maths(body);
  };

  const makeRow = (element, prefix) => {
    const row = make('li', 'logic-entry');
    row.id = `${prefix}-${element.id}`; row.dataset.id = element.id; row.dataset.kind = element.kind;
    const detail = make('div', 'logic-detail'); detail.id = `${row.id}-detail`; detail.hidden = true;
    const toggle = button('logic-toggle', '', () => {
      const open = detail.hidden;
      setOpen(row, open);
      // Rows inside a chain leave the chain's own address in place.
      if (!list.contains(row)) return;
      setAddress('list', open ? element.id : null);
    });
    toggle.setAttribute('aria-expanded', 'false'); toggle.setAttribute('aria-controls', detail.id);
    toggle.append(make('span', 'logic-name', element.name), make('span', 'logic-kind', KINDS[element.kind]), ...labels(element));
    const chain = button('logic-chain', 'Chain', () => showChain(element.id));
    chain.setAttribute('aria-label', `Show this chain: ${element.name}`);
    const head = make('div', 'logic-row');
    head.append(toggle, chain);
    row.append(head, detail);
    return row;
  };

  const rows = items => {
    const node = make('ol', 'logic-list');
    node.append(...items);
    return node;
  };

  const apply = () => {
    dialog.querySelectorAll('.logic-entry').forEach(row => {
      const wrongKind = filter !== 'all' && row.dataset.kind !== filter && !row.classList.contains('is-focus');
      row.hidden = wrongKind || (list.contains(row) && matches !== null && !matches.has(row.dataset.id));
    });
    dialog.querySelectorAll('.logic-filters button').forEach(item => item.setAttribute('aria-pressed', String(item.dataset.filter === filter)));
    list.querySelectorAll('.logic-section').forEach(section => {
      const shown = section.querySelectorAll('.logic-entry:not([hidden])').length;
      section.hidden = !shown;
      section.querySelector('.logic-count').textContent = shown;
    });
    const total = list.querySelectorAll('.logic-entry:not([hidden])').length;
    status.textContent = matches === null || list.hidden ? '' : total ? `${total} ${total === 1 ? 'entry' : 'entries'} found` : 'No matching entries';
  };

  const find = query => {
    matches = LogicChain.search(elements, query);
    if (list.hidden) showList(false);
    apply();
  };
  const clearSearch = () => { searchBox.value = ''; matches = null; };

  const reveal = (id, view) => {
    const row = view.querySelector(`.logic-entry[data-id="${id}"]`);
    if (!row) return showChain(id);
    if (row.hidden) { filter = 'all'; if (view === list) clearSearch(); apply(); }
    setOpen(row, true);
    if (view === list) setAddress('list', id);
    row.scrollIntoView({ block: 'start' });
    row.querySelector('.logic-toggle').focus({ preventScroll: true });
  };

  const showList = (restore = true) => {
    chainView.hidden = true; chainView.replaceChildren(); list.hidden = false;
    filter = listFilter;
    apply();
    setAddress('list', null);
    if (!restore) return;
    dialog.scrollTop = listScroll;
    openedFrom?.focus({ preventScroll: true });
  };

  const showChain = id => {
    if (!list.hidden) { listScroll = dialog.scrollTop; listFilter = filter; openedFrom = list.querySelector(`.logic-entry[data-id="${id}"] .logic-chain`); }
    // A chain always opens whole.
    filter = 'all';
    const found = LogicChain.chain(elements, id);
    setAddress('chain', id);
    const title = make('h2', 'logic-chain-title', `Chain for: ${found.focus.name}`); title.tabIndex = -1;
    const part = (heading, items, empty, prefix) => {
      const section = make('section', 'logic-part');
      const direct = items.filter(item => found.direct.has(item.id)).length;
      section.append(make('h3', '', items.length ? `${heading} (${items.length}, ${direct} direct)` : heading));
      section.append(items.length ? rows(items.map(item => {
        const row = makeRow(item, prefix);
        if (found.direct.has(item.id)) {
          row.classList.add('is-direct');
          row.querySelector('.logic-name').append(' ', make('span', 'logic-direct', 'Direct'));
        }
        return row;
      })) : make('p', 'logic-empty', empty));
      return section;
    };
    const focus = makeRow(found.focus, 'chain-focus'); focus.classList.add('is-focus');
    const selected = make('section', 'logic-part'); selected.append(make('h3', '', 'Selected'), rows([focus]));
    const bar = make('div', 'logic-chain-bar');
    bar.append(button('logic-back', 'All entries', () => showList()), copyButton('Copy chain link', linkTo('chain', found.focus)));
    chainView.replaceChildren(
      bar, title,
      part('Leads to this', found.ancestors, 'Nothing: this is a primitive.', 'chain-up'),
      selected,
      part('This supports', found.supports, 'Nothing builds on this yet.', 'chain-down'),
    );
    if (found.questions.length) chainView.append(part('Open questions that follow', found.questions, '', 'chain-question'));
    list.hidden = true; chainView.hidden = false; status.textContent = '';
    setOpen(focus, true);
    apply();
    // Land on the selected entry, with what leads to it just above.
    focus.scrollIntoView({ block: 'center' });
    if (!found.ancestors.length) dialog.scrollTop = 0;
    title.focus({ preventScroll: true });
  };

  const build = async () => {
    const [data] = await Promise.all([
      fetch(opener.dataset.logic).then(response => { if (!response.ok) throw new Error(response.status); return response.json(); }),
      loadMaths(opener.dataset.katex),
    ]);
    elements = data.elements;
    byId = new Map(elements.map(element => [element.id, element]));
    const filters = make('div', 'logic-filters'); filters.setAttribute('role', 'group'); filters.setAttribute('aria-label', 'Show');
    ['all', ...Object.keys(KINDS).filter(kind => elements.some(element => element.kind === kind))].forEach(kind => {
      const item = button('', kind === 'all' ? 'Everything' : KINDS[kind], () => { filter = kind; apply(); });
      item.dataset.filter = kind;
      filters.append(item);
    });
    list = make('div', 'logic-view logic-all');
    const placed = elements.filter(element => element.placed);
    const unplaced = elements.filter(element => !element.placed);
    const groups = LogicChain.groups(placed);
    if (unplaced.length) groups.push({ title: 'Not yet placed', elements: unplaced });
    groups.forEach(group => {
      const section = make('section', 'logic-section');
      const heading = make('h2', '', group.title);
      heading.append(' ', make('span', 'logic-count'));
      section.append(heading, rows(group.elements.map(element => makeRow(element, 'logic'))));
      list.append(section);
    });
    chainView = make('div', 'logic-view logic-one'); chainView.hidden = true;
    const content = make('div', 'logic-content');
    searchBox = make('input', 'logic-search');
    searchBox.type = 'search'; searchBox.placeholder = 'Search logic and mathematics'; searchBox.autocomplete = 'off';
    searchBox.setAttribute('aria-label', 'Search logic and mathematics');
    searchBox.addEventListener('input', () => find(searchBox.value));
    // Escape clears a search first and closes the viewer second.
    searchBox.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || !searchBox.value) return;
      event.preventDefault(); clearSearch(); apply();
    });
    status = make('p', 'logic-found'); status.setAttribute('role', 'status');
    content.append(make('p', 'logic-intro', 'Grouped by section, ordered from primitives. Open an entry to read it, or follow its chain.'), searchBox, filters, status, list, chainView);
    dialog.querySelector('.logic-status').replaceWith(content);
    dialog.querySelector('h1').textContent = `${data.name}: logic and mathematics`;
    apply();
  };

  // Opens the viewer, building it on first use. Resolves to false if it could not load.
  const open = () => {
    if (!dialog.open) dialog.showModal();
    if (building) return building;
    const header = make('header', 'logic-header');
    const title = make('h1', '', 'Logic and mathematics'); title.id = 'logic-viewer-title';
    header.append(title, button('logic-close', 'Close', () => { dialog.close(); clearAddress(); }));
    dialog.replaceChildren(header, make('p', 'logic-status', 'Loading…'));
    building = build().then(() => true, () => {
      building = null;
      const message = dialog.querySelector('.logic-status');
      if (message) message.textContent = 'This could not be loaded. Close and try again.';
      return false;
    });
    return building;
  };

  const follow = async target => {
    if (!await open()) return;
    if (target.id && !byId.has(target.id)) {
      if (!list.hidden) apply(); else showList(false);
      status.textContent = 'That link names an entry that is no longer here.';
      return;
    }
    if (target.view === 'chain') return showChain(target.id);
    if (!list.hidden && !target.id) return setAddress('list', null);
    if (list.hidden) showList(false);
    if (target.id) { clearSearch(); filter = 'all'; apply(); reveal(target.id, list); }
  };

  opener.addEventListener('click', async () => {
    if (await open()) setAddress(list.hidden ? 'chain' : 'list', list.hidden ? chainView.querySelector('.is-focus').dataset.id : null);
  });
  // Escape closes through the dialog itself; the close event can lag in a background tab.
  dialog.addEventListener('cancel', clearAddress);
  dialog.addEventListener('close', () => { if (!dialog.open) clearAddress(); });
  addEventListener('hashchange', () => { const target = LogicChain.route(location.hash); if (target) follow(target); });
  const arriving = LogicChain.route(location.hash);
  if (arriving) follow(arriving);
})();
