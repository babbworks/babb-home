// How logic and mathematics entries relate. `elements` arrive in chain order.
(root => {
  const groups = elements => {
    const found = new Map();
    elements.forEach(element => {
      if (!found.has(element.section)) found.set(element.section, { section: element.section, title: element.section_title, elements: [] });
      found.get(element.section).elements.push(element);
    });
    return [...found.values()];
  };

  const chain = (elements, id) => {
    const byId = new Map(elements.map(element => [element.id, element]));
    const focus = byId.get(id);
    if (!focus) return null;
    const above = new Set();
    const climb = element => element.from.forEach(parent => {
      if (above.has(parent) || !byId.has(parent)) return;
      above.add(parent);
      climb(byId.get(parent));
    });
    climb(focus);
    // Chain order means one pass finds everything below the focus.
    const below = new Set([id]);
    elements.forEach(element => { if (element.from.some(parent => below.has(parent))) below.add(element.id); });
    below.delete(id);
    const supported = elements.filter(element => below.has(element.id));
    return {
      focus,
      ancestors: elements.filter(element => above.has(element.id)),
      direct: new Set([...focus.from, ...elements.filter(element => element.from.includes(id)).map(element => element.id)]),
      supports: supported.filter(element => element.kind !== 'question'),
      questions: supported.filter(element => element.kind === 'question'),
    };
  };

  const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", lsquo: "'", rsquo: "'", ldquo: '"', rdquo: '"', hellip: '...', nbsp: ' ' };
  const plain = value => String(value)
    .replace(/&([a-z]+|#\d+);/g, (whole, name) => ENTITIES[name] ?? whole)
    .replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"')
    .toLocaleLowerCase();
  // Tags go before entities are read, so an escaped "<" stays searchable.
  const words = element => plain([element.name, element.section_title, element.kind,
    ...[element.before, element.html, element.after].map(markup => String(markup || '').replace(/<[^>]*>/g, ' '))].join(' '));
  const index = new WeakMap();

  // Ids of entries containing every word of the query, or null when there is no query.
  const search = (elements, query) => {
    const wanted = plain(query).split(/\s+/).filter(Boolean);
    if (!wanted.length) return null;
    return new Set(elements.filter(element => {
      if (!index.has(element)) index.set(element, words(element));
      return wanted.every(word => index.get(element).includes(word));
    }).map(element => element.id));
  };

  // Shareable addresses: #logic, #logic=<id> and #chain=<id>.
  const route = hash => {
    const found = /^#(?:(logic)(?:=([\w-]+))?|(chain)=([\w-]+))$/.exec(hash);
    if (!found) return null;
    return found[3] ? { view: 'chain', id: found[4] } : { view: 'list', id: found[2] || null };
  };
  const address = (view, id) => view === 'chain' ? `#chain=${id}` : id ? `#logic=${id}` : '#logic';

  const api = { groups, chain, search, route, address };
  if (typeof module === 'object') module.exports = api;
  else root.LogicChain = api;
})(this);
