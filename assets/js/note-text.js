/* Where a saved passage is in a note, shared by the note pages and the Reader.
   Positions are counted in the note's plain text, so marking it never moves them. */
(() => {
  const CHANGED = 'babb:annotations';

  const textNodes = root => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    return nodes;
  };

  const offsetOf = (root, node, offset) => {
    const range = document.createRange();
    range.setStart(root, 0);
    range.setEnd(node, offset);
    return range.toString().length;
  };

  // A selection inside the note as {text, anchorStart, anchorEnd}, or null.
  function capture(root, range) {
    if (!root.contains(range.startContainer) || !root.contains(range.endContainer)) return null;
    const raw = range.toString(), text = raw.trim();
    if (!text) return null;
    const anchorStart = offsetOf(root, range.startContainer, range.startOffset) + raw.length - raw.trimStart().length;
    return {text, anchorStart, anchorEnd: anchorStart + text.length};
  }

  const nearest = (content, quote, wanted) => {
    let best = -1;
    for (let at = content.indexOf(quote); at >= 0; at = content.indexOf(quote, at + 1)) {
      if (best < 0 || Math.abs(at - wanted) < Math.abs(best - wanted)) best = at;
    }
    return best;
  };

  // [start, end] of a saved quote: at its saved position, else the nearest match.
  function locate(content, quote, anchorStart) {
    if (!quote) return null;
    const wanted = Number.isInteger(anchorStart) ? anchorStart : 0;
    const exact = content.startsWith(quote, wanted) ? wanted : nearest(content, quote, wanted);
    if (exact >= 0) return [exact, exact + quote.length];
    // Passages saved over several paragraphs hold line breaks the text does not have.
    const places = [];
    let bare = '';
    for (let i = 0; i < content.length; i++) {
      if (!/\s/.test(content[i])) { places.push(i); bare += content[i]; }
    }
    const looked = quote.replace(/\s/g, '');
    const before = places.findIndex(place => place >= wanted);
    const at = looked ? nearest(bare, looked, Math.max(0, before)) : -1;
    return at < 0 ? null : [places[at], places[at + looked.length - 1] + 1];
  }

  function rangeFor(root, quote, anchorStart) {
    const found = locate(root.textContent, quote, anchorStart);
    if (!found) return null;
    const [start, end] = found;
    const range = document.createRange();
    let cursor = 0, started = false;
    for (const node of textNodes(root)) {
      const next = cursor + node.nodeValue.length;
      if (!started && start < next) { range.setStart(node, start - cursor); started = true; }
      if (started && end <= next) { range.setEnd(node, end - cursor); return range; }
      cursor = next;
    }
    return null;
  }

  // Mark a range one text node at a time, so paragraphs and lists keep their shape.
  function wrap(root, range, make) {
    const pieces = textNodes(root).filter(node => range.intersectsNode(node)).map(node => ({
      node,
      from: node === range.startContainer ? range.startOffset : 0,
      to: node === range.endContainer ? range.endOffset : node.nodeValue.length,
    })).filter(({node, from, to}) => node.nodeValue.slice(from, to).trim());
    return pieces.map(({node, from, to}) => {
      const chosen = from ? node.splitText(from) : node;
      if (to - from < chosen.nodeValue.length) chosen.splitText(to - from);
      const mark = make();
      chosen.replaceWith(mark);
      mark.append(chosen);
      return mark;
    });
  }

  const markOf = (root, id) => root.querySelector(`mark[data-highlight-id="${CSS.escape(String(id))}"]`);

  // Mark each saved item ({id, text, anchorStart}) that is not marked yet.
  function decorate(root, items, className) {
    [...items].sort((a, b) => (a.anchorStart ?? Infinity) - (b.anchorStart ?? Infinity)).forEach(item => {
      if (!item.text || markOf(root, item.id)) return;
      const range = rangeFor(root, item.text, item.anchorStart);
      if (!range) return;
      wrap(root, range, () => {
        const mark = document.createElement('mark');
        mark.className = className;
        mark.dataset.highlightId = item.id;
        return mark;
      });
    });
  }

  /* Tops for side notes listed in text order. The focused note sits level with
     its passage (`want`); those above move up and those below move down just
     enough not to overlap, and none starts above the column. */
  function pack(items, gap, focus) {
    if (!items.length) return [];
    const at = focus >= 0 ? focus : 0;
    const tops = new Array(items.length);
    tops[at] = Math.max(0, items[at].want);
    for (let i = at - 1; i >= 0; i--) tops[i] = Math.min(items[i].want, tops[i + 1] - gap - items[i].height);
    for (let i = 0; i < items.length; i++) {
      const floor = i ? tops[i - 1] + items[i - 1].height + gap : 0;
      tops[i] = Math.max(i > at ? items[i].want : tops[i], floor);
    }
    return tops;
  }

  // Tell every open view that saved highlights or comments changed.
  const changed = () => window.dispatchEvent(new CustomEvent(CHANGED));

  window.BabbNoteText = {CHANGED, capture, locate, rangeFor, wrap, markOf, decorate, pack, changed};
})();
