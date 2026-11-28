(() => {
  const opener = document.querySelector('.logic-open');
  if (!opener || typeof HTMLDialogElement !== 'function') return;
  const KINDS = { math: 'Maths', logic: 'Logic', grammar: 'Grammar', definition: 'Definitions', question: 'Open questions' };
  const LABELS = { v1: 'In v1', adopted: 'Adopted draft', open: 'Open', proposed: 'Proposed' };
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
  let built = false;

  const entry = (element, number, byId) => {
    const item = make('li', 'logic-entry');
    item.id = `logic-${element.id}`; item.dataset.kind = element.kind; item.tabIndex = -1;
    const head = make('div', 'logic-entry-head');
    head.append(make('span', 'logic-number', String(number)), make('h3', '', element.name), make('span', 'logic-kind', KINDS[element.kind]));
    [element.version, element.state].filter(Boolean).forEach(value => head.append(make('span', `standing standing-${value}`, LABELS[value] || value)));
    item.append(head);
    const body = make('div', 'logic-body design-body');
    // Markup comes from this site's own build of its section files.
    body.innerHTML = element.before + element.html + element.after;
    item.append(body);
    const foot = make('p', 'logic-links');
    if (element.from.length) {
      foot.append(element.kind === 'question' ? 'About ' : 'Builds on ');
      element.from.forEach(id => {
        const link = make('button', 'logic-from', byId.get(id).name); link.type = 'button';
        link.addEventListener('click', () => {
          show('all');
          const target = document.getElementById(`logic-${id}`);
          target.scrollIntoView({ block: 'start' }); target.focus({ preventScroll: true });
        });
        foot.append(link);
      });
    }
    const go = make('a', 'logic-go', `Go to section: ${element.section_title}`); go.href = element.url;
    go.addEventListener('click', () => dialog.close());
    foot.append(go);
    item.append(foot);
    return item;
  };

  const show = kind => {
    dialog.querySelectorAll('.logic-entry').forEach(item => { item.hidden = kind !== 'all' && item.dataset.kind !== kind; });
    dialog.querySelectorAll('.logic-filters button').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === kind)));
    dialog.querySelectorAll('.logic-group').forEach(group => { group.hidden = !group.nextElementSibling.querySelector('.logic-entry:not([hidden])'); });
  };

  const build = async () => {
    const [data] = await Promise.all([
      fetch(opener.dataset.logic).then(response => { if (!response.ok) throw new Error(response.status); return response.json(); }),
      loadMaths(opener.dataset.katex),
    ]);
    const byId = new Map(data.elements.map(element => [element.id, element]));
    const filters = make('div', 'logic-filters'); filters.setAttribute('role', 'group'); filters.setAttribute('aria-label', 'Show');
    ['all', ...Object.keys(KINDS).filter(kind => data.elements.some(element => element.kind === kind))].forEach(kind => {
      const button = make('button', '', kind === 'all' ? 'Everything' : KINDS[kind]); button.type = 'button'; button.dataset.filter = kind;
      button.addEventListener('click', () => show(kind));
      filters.append(button);
    });
    const content = make('div', 'logic-content');
    content.append(make('p', 'logic-intro', 'From primitives onward: each entry appears after everything it builds on.'), filters);
    const placed = data.elements.filter(element => element.placed);
    const unplaced = data.elements.filter(element => !element.placed);
    [[placed, ''], [unplaced, 'Not yet placed']].forEach(([elements, heading], group) => {
      if (!elements.length) return;
      if (heading) content.append(make('h2', 'logic-group', heading));
      const list = make('ol', 'logic-list');
      elements.forEach((element, index) => list.append(entry(element, (group ? placed.length : 0) + index + 1, byId)));
      content.append(list);
    });
    dialog.querySelector('.logic-status').replaceWith(content);
    dialog.querySelector('h1').textContent = `${data.name}: logic and mathematics`;
    renderMathInElement(content, { delimiters: [{ left: '\\[', right: '\\]', display: true }, { left: '\\(', right: '\\)', display: false }], throwOnError: false });
    show('all');
  };

  opener.addEventListener('click', async () => {
    dialog.showModal();
    if (built) return;
    built = true;
    const header = make('header', 'logic-header');
    const close = make('button', 'logic-close', 'Close'); close.type = 'button';
    close.addEventListener('click', () => dialog.close());
    const title = make('h1', '', 'Logic and mathematics'); title.id = 'logic-viewer-title';
    header.append(title, close);
    dialog.replaceChildren(header, make('p', 'logic-status', 'Loading…'));
    try { await build(); } catch {
      built = false;
      const status = dialog.querySelector('.logic-status');
      if (status) status.textContent = 'This could not be loaded. Close and try again.';
    }
  });
})();
