/* Every Notes page: filter and search the list already in the page, so it reads in
   full without this script. The choice is kept in the address, so a filtered view
   can be shared (?section=stream, ?category=making, ?series=creation, ?tag=, ?q=,
   ?when=7d|30d|90d|year|YYYY-MM). */
(() => {
  const hub = document.querySelector('[data-notes-hub]');
  if (!hub) return;
  const search = hub.querySelector('[data-notes-search]');
  if (!search) return;
  const when = hub.querySelector('[data-notes-when]');
  const scope = hub.dataset.scope;
  const list = hub.querySelector('.notes-months');
  const status = hub.querySelector('[data-notes-status]');
  const tagLine = hub.querySelector('.notes-tag');
  const about = hub.querySelector('.notes-about');
  const filters = [...hub.querySelectorAll('.notes-filter')];
  const KEYS = scope ? ['category', 'series'] : ['section'];
  const rows = () => [...hub.querySelectorAll('.note-row')];
  const monthName = date => new Date(`${date}T00:00:00Z`).toLocaleDateString('en-GB', {month: 'long', year: 'numeric', timeZone: 'UTC'});
  const newest = (a, b) => b.dataset.date.localeCompare(a.dataset.date) || b.dataset.order - a.dataset.order;

  // Rows in month groups, newest first; a chosen series reads from its first part.
  const arrange = series => {
    const chosen = series && filters.find(f => f.dataset.key === 'series' && f.dataset.value === series);
    const ordered = rows().sort(chosen ? (a, b) => a.dataset.order - b.dataset.order : newest);
    const groups = new Map();
    ordered.forEach(row => {
      const name = chosen ? chosen.dataset.name : monthName(row.dataset.date);
      if (!groups.has(name)) groups.set(name, []);
      groups.get(name).push(row);
    });
    list.replaceChildren(...[...groups].map(([name, members]) => {
      const group = document.createElement('section'), heading = document.createElement('h2'), ul = document.createElement('ul');
      group.className = 'notes-month';
      heading.textContent = name;
      ul.append(...members);
      group.append(heading, ul);
      return group;
    }));
  };

  const params = new URLSearchParams(location.search);
  // ?product= and ?subject= are older addresses; #company is linked from the home
  // page. On a section page the part after # is a note being read.
  const asked = {
    section: scope ? '' : params.get('section') || params.get('product') || params.get('subject') || location.hash.slice(1),
    category: scope ? params.get('category') : '',
    series: scope ? params.get('series') : '',
  };
  const state = {key: '', value: '', tag: params.get('tag') || ''};
  const key = KEYS.find(name => asked[name]);
  if (key) Object.assign(state, {key, value: asked[key]});
  search.value = params.get('q') || '';

  // Date filter: relative periods plus one option per month that has notes.
  const today = new Date().toISOString().slice(0, 10);
  const daysAgo = n => new Date(Date.now() - n * 86400000).toISOString().slice(0, 10);
  const addMonths = () => {
    if (!when) return;
    const have = new Set([...when.options].map(o => o.value));
    const months = [...new Set(rows().map(row => row.dataset.date.slice(0, 7)))].sort().reverse();
    let group = when.querySelector('optgroup');
    if (!group) { group = document.createElement('optgroup'); group.label = 'Month'; when.append(group); }
    months.filter(m => !have.has(m)).forEach(m => {
      const option = document.createElement('option');
      option.value = m;
      option.textContent = monthName(`${m}-01`);
      group.append(option);
    });
  };
  const inPeriod = date => {
    const period = when ? when.value : '';
    if (!period) return true;
    if (/^\d{4}-\d{2}$/.test(period)) return date.startsWith(period);
    if (period === 'year') return date.slice(0, 4) === today.slice(0, 4);
    const days = parseInt(period, 10);
    return days ? date >= daysAgo(days) : true;
  };
  addMonths();
  if (when) {
    const asked = params.get('when') || '';
    if ([...when.options].some(o => o.value === asked)) when.value = asked;
  }

  const apply = () => {
    arrange(state.key === 'series' ? state.value : '');
    const words = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const tag = state.tag.toLocaleLowerCase();
    let shown = 0;
    rows().forEach(row => {
      const match = (!state.key || row.dataset[state.key] === state.value)
        && (!tag || row.dataset.tags.split('|').includes(tag))
        && words.every(word => row.dataset.search.includes(word))
        && inPeriod(row.dataset.date);
      row.hidden = !match;
      if (match) shown += 1;
    });
    list.querySelectorAll('.notes-month').forEach(month => { month.hidden = !month.querySelector('.note-row:not([hidden])'); });
    let described = '';
    filters.forEach(filter => {
      const current = filter.dataset.key === 'all' ? !state.key
        : filter.dataset.key === state.key && filter.dataset.value === state.value;
      filter.setAttribute('aria-current', String(current));
      if (current) described = filter.dataset.about || '';
    });
    about.textContent = described;
    about.hidden = !described;
    tagLine.hidden = !state.tag;
    tagLine.querySelector('strong').textContent = state.tag;
    status.textContent = !shown ? 'No notes match.'
      : (state.key || state.tag || words.length || (when && when.value)) ? `${shown} ${shown === 1 ? 'note' : 'notes'}` : '';
    hub.dispatchEvent(new CustomEvent('babb:notes', {detail: {query: words.join(' ')}}));
  };

  const remember = () => {
    const url = new URL(location.href);
    ['section', 'product', 'subject', 'category', 'series', 'tag', 'q', 'when'].forEach(name => url.searchParams.delete(name));
    if (when && when.value) url.searchParams.set('when', when.value);
    if (state.key) url.searchParams.set(state.key, state.value);
    if (state.tag) url.searchParams.set('tag', state.tag);
    if (search.value.trim()) url.searchParams.set('q', search.value.trim());
    url.hash = '';
    history.replaceState(null, '', url);
  };

  hub.querySelector('.notes-filter-bar').addEventListener('click', event => {
    const filter = event.target.closest('.notes-filter');
    if (!filter || event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    const all = filter.dataset.key === 'all';
    Object.assign(state, {key: all ? '' : filter.dataset.key, value: all ? '' : filter.dataset.value});
    if (all) { state.tag = ''; if (when) when.value = ''; }
    remember();
    apply();
  });
  tagLine.querySelector('button').addEventListener('click', () => { state.tag = ''; remember(); apply(); });
  search.addEventListener('input', () => { remember(); apply(); });
  if (when) when.addEventListener('change', () => { remember(); apply(); });

  // Notes published since this page was built. Built with text only, never markup.
  const add = notes => {
    notes.forEach(note => {
      const row = document.createElement('li'), link = document.createElement('a');
      const time = document.createElement('time'), text = document.createElement('span');
      const title = document.createElement('strong'), excerpt = document.createElement('span');
      const kind = document.createElement('span');
      row.className = 'note-row';
      Object.assign(row.dataset, {
        section: scope, category: note.category || '', series: note.series || '', order: note.order || 0,
        date: note.date, path: note.path, tags: (note.tags || []).join('|').toLocaleLowerCase(),
        search: [note.title, note.excerpt, note.kind, note.date].join(' ').toLocaleLowerCase(),
      });
      link.href = `#${encodeURIComponent(note.path)}`;
      time.dateTime = note.date;
      time.textContent = new Date(`${note.date}T00:00:00Z`).toLocaleDateString('en-GB', {day: 'numeric', month: 'short', timeZone: 'UTC'});
      text.className = 'note-text';
      title.textContent = note.title;
      excerpt.textContent = note.excerpt || '';
      kind.className = 'note-kind';
      kind.textContent = note.kind || '';
      text.append(title, excerpt);
      link.append(time, text, kind);
      row.append(link);
      list.append(row);
    });
    if (!notes.length) return;
    addMonths();
    filters.forEach(filter => {
      const name = filter.dataset.key;
      const total = rows().filter(row => name === 'all' || row.dataset[name] === filter.dataset.value).length;
      filter.querySelector('span').textContent = total;
    });
    apply();
  };

  window.BabbNotes = {add, rows};
  apply();
  hub.classList.add('is-ready');
})();
