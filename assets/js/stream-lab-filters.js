/* Filters for the Lab cards, built from what the cards say about themselves.
   A group is offered only when Labs differ on it (sorting from six Labs). Within
   a group any chosen value matches; every group must match. The choice is kept in
   the address. Without this script every Lab is listed. */
(() => {
  const holder = document.querySelector('[data-lab-filters]');
  const list = document.querySelector('.lab-card-list');
  if (!holder || !list) return;
  const cards = [...list.querySelectorAll('.lab-card')];
  const SORT_FROM = 6;
  const element = (tag, className, text) => {
    const made = document.createElement(tag);
    if (className) made.className = className;
    if (text !== undefined) made.textContent = text;
    return made;
  };
  const touched = card => [...card.querySelectorAll('.lab-cell[data-relation]:not([data-relation=""])')].map(cell => cell.dataset.section);
  const capital = word => word.charAt(0).toUpperCase() + word.slice(1);

  // Each group: what a card has, and the values worth offering.
  const GROUPS = [
    {key: 'status', label: 'Status', of: card => [card.dataset.status], name: capital},
    {key: 'has', label: 'Has', of: card => [+card.dataset.pages ? 'pages' : '', +card.dataset.runs ? 'runs' : ''].filter(Boolean),
      name: value => ({pages: 'Interactive pages', runs: 'Recorded runs'})[value]},
    {key: 'by', label: 'By', of: card => card.dataset.author ? [card.dataset.author] : [], name: value => value},
  ].map(group => {
    const counts = new Map();
    cards.forEach(card => group.of(card).forEach(value => counts.set(value, (counts.get(value) || 0) + 1)));
    // Worth offering when choosing a value would leave some Lab out.
    const differs = [...counts.values()].some(count => count < cards.length);
    return {...group, counts, differs};
  }).filter(group => group.differs);

  const params = new URLSearchParams(location.search);
  const chosen = {section: new Set(), status: new Set(), has: new Set(), by: new Set()};
  let order = params.get('sort') || 'newest';

  const group = (key, label) => {
    const made = element('div', 'lab-filter-group');
    made.dataset.filterGroup = key;
    made.setAttribute('role', 'group');
    made.setAttribute('aria-label', label);
    made.append(element('span', 'lab-filter-label', label));
    holder.append(made);
    return made;
  };
  const choice = (key, value, content) => {
    const button = element('button');
    button.type = 'button';
    button.dataset.value = value;
    button.append(...content);
    button.addEventListener('click', () => {
      chosen[key].has(value) ? chosen[key].delete(value) : chosen[key].add(value);
      remember();
      apply();
    });
    return button;
  };

  // The card strip, enlarged: each section's cell rises with the Labs that touch it.
  const cells = [...(cards[0]?.querySelectorAll('.lab-cell') || [])];
  if (cells.length) {
    const sections = cells.map(cell => ({
      id: cell.dataset.section, title: cell.dataset.title,
      count: cards.filter(card => touched(card).includes(cell.dataset.section)).length,
    }));
    const most = Math.max(...sections.map(section => section.count));
    if (sections.some(section => section.count && section.count <= cards.length)) {
      const row = group('section', 'Design section');
      const strip = element('div', 'lab-section-filter'), named = element('p', 'lab-section-name');
      sections.forEach(section => {
        const description = `${section.title}: ${section.count} ${section.count === 1 ? 'Lab' : 'Labs'}`;
        const bar = element('i');
        bar.style.height = most ? `${Math.round(section.count / most * 100)}%` : '0';
        const button = choice('section', section.id, [bar]);
        button.setAttribute('aria-label', description);
        button.title = description;
        button.dataset.title = section.title;
        button.disabled = !section.count;
        ['pointerenter', 'focus'].forEach(name => button.addEventListener(name, () => { named.textContent = description; }));
        ['pointerleave', 'blur'].forEach(name => button.addEventListener(name, () => { named.textContent = selected(); }));
        strip.append(button);
      });
      row.append(strip, named);
    }
  }
  GROUPS.forEach(({key, label, counts, name}) => {
    const row = group(key, label);
    [...counts].forEach(([value, count]) => row.append(choice(key, value, [`${name(value)} `, element('span', '', String(count))])));
  });
  if (cards.length >= SORT_FROM) {
    const row = group('sort', 'Sort'), select = element('select');
    select.setAttribute('aria-label', 'Sort Labs');
    [['newest', 'Newest'], ['updated', 'Latest status change'], ['sections', 'Most sections'], ['title', 'Title']]
      .forEach(([value, label]) => select.add(new Option(label, value)));
    select.value = order;
    if (!select.value) select.value = order = 'newest';
    select.addEventListener('change', () => { order = select.value; remember(); apply(); });
    row.append(select);
  }
  const summary = element('p', 'lab-filter-summary');
  const count = element('span', 'lab-filter-count');
  count.setAttribute('aria-live', 'polite');
  const clear = element('button', 'lab-filter-clear', 'Clear');
  clear.type = 'button';
  clear.addEventListener('click', () => { Object.values(chosen).forEach(set => set.clear()); remember(); apply(); });
  summary.append(count, clear);
  holder.append(summary);

  // Restore what the address asks for, if it is on offer.
  Object.keys(chosen).forEach(key => (params.get(key) || '').split(',').filter(Boolean).forEach(value => {
    if (holder.querySelector(`[data-filter-group="${key}"] button[data-value="${CSS.escape(value)}"]:not(:disabled)`)) chosen[key].add(value);
  }));

  function selected() {
    return [...holder.querySelectorAll('.lab-section-filter button[aria-pressed="true"]')].map(button => button.dataset.title).join(', ');
  }
  function remember() {
    const url = new URL(location.href);
    Object.entries(chosen).forEach(([key, set]) => set.size ? url.searchParams.set(key, [...set].join(',')) : url.searchParams.delete(key));
    order === 'newest' ? url.searchParams.delete('sort') : url.searchParams.set('sort', order);
    history.replaceState(null, '', url);
  }
  function apply() {
    const matches = card => Object.entries(chosen).every(([key, set]) => {
      if (!set.size) return true;
      const has = key === 'section' ? touched(card) : GROUPS.find(item => item.key === key)?.of(card) || [];
      return has.some(value => set.has(value));
    });
    const by = {
      newest: (a, b) => b.dataset.opened.localeCompare(a.dataset.opened),
      updated: (a, b) => b.dataset.updated.localeCompare(a.dataset.updated),
      sections: (a, b) => b.dataset.touched - a.dataset.touched,
      title: (a, b) => a.querySelector('h3').textContent.localeCompare(b.querySelector('h3').textContent),
    }[order];
    list.append(...[...cards].sort(by));
    let visible = 0;
    cards.forEach(card => { card.hidden = !matches(card); if (!card.hidden) visible += 1; });
    holder.querySelectorAll('button[data-value]').forEach(button => {
      const key = button.closest('[data-filter-group]').dataset.filterGroup;
      button.setAttribute('aria-pressed', String(chosen[key].has(button.dataset.value)));
    });
    const filtering = Object.values(chosen).some(set => set.size);
    count.textContent = filtering ? `Showing ${visible} of ${cards.length}${visible ? '' : '. No Lab matches.'}` : '';
    clear.hidden = !filtering;
    const named = holder.querySelector('.lab-section-name');
    if (named) named.textContent = selected();
  }

  if (!holder.querySelector('[data-filter-group]')) return;
  holder.hidden = false;
  apply();
  holder.classList.add('is-ready');
})();
