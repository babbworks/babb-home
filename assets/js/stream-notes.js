(() => {
  const root = document.querySelector('[data-stream-notes]');
  if (!root) return;
  const section = root.dataset.section || 'stream';
  const sectionName = root.dataset.sectionName || 'Stream';
  // Groupings come from the common taxonomy, not from lists hardcoded here.
  // Source of truth: docs/publishing/taxonomy.yml, synced to
  // _data/telegraph/taxonomy.json and embedded in the Notes page as
  // #stream-notes-taxonomy. The fallback below is used only when that block
  // is absent or unparseable (e.g. a stale deploy); keep it in sync by
  // re-running scripts/publishing/sync-taxonomy.py, not by editing it here.
  const FALLBACK_TAXONOMY = {
    categories: [
      {id: 'research', name: 'Research', singular: 'Research'},
      {id: 'making', name: 'Making', singular: 'Making'},
      {id: 'editorial', name: 'Stories', singular: 'Story'}
    ],
    series: [
      {id: 'creation', name: 'How Stream Was Created'},
      {id: 'review', name: 'Foundational Review Notes'}
    ],
    sections: {stream: {categories: ['research', 'making', 'editorial']}}
  };
  let taxonomy = FALLBACK_TAXONOMY;
  try { const embedded = JSON.parse(document.getElementById('stream-notes-taxonomy')?.textContent || 'null'); if (embedded?.categories?.length) taxonomy = embedded; } catch {}
  const categoryIds = taxonomy.sections?.[section]?.categories || taxonomy.categories.map(c => c.id);
  const categoryById = new Map(taxonomy.categories.map(c => [c.id, c]));
  const seriesById = new Map((taxonomy.series || []).map(s => [s.id, s]));
  const seriesName = id => seriesById.get(id)?.name || id;
  const indexView = root.querySelector('[data-stream-index]');
  const article = root.querySelector('[data-stream-article]');
  const loader = root.querySelector('[data-stream-loading]');
  const loading = loader.parentElement;
  const pathOk = path => /^[A-Za-z0-9_-]+$/.test(path || '');
  const say = text => { const line = document.createElement('span'); line.textContent = text; loader.append(line, document.createTextNode('\n')); };
  const getPage = async path => {
    if (!pathOk(path)) throw new Error('Invalid Telegraph path');
    const response = await fetch(`https://api.telegra.ph/getPage/${encodeURIComponent(path)}?return_content=true`);
    if (!response.ok) throw new Error('Telegraph unavailable');
    const data = await response.json(); if (!data.ok) throw new Error('Telegraph unavailable'); return data.result;
  };
  const nodeText = node => typeof node === 'string' ? node : (node?.children || []).map(nodeText).join('');
  const categoryLabel = (category, plural = false) => { const record = categoryById.get(category); if (!record) return ''; return plural ? record.name : (record.singular || record.name); };
  function savedHighlightUrl(item) { const url=new URL('/standards/stream/notes/',location.origin);url.searchParams.set('reader','highlights');url.searchParams.set('highlight',item.id);url.hash=item.post.path;return url.href; }
  function readHighlights() {
    return new Promise((resolve,reject)=>{
      const request=indexedDB.open('babb-reader',4);
      request.onupgradeneeded=()=>{for(const name of ['articles','highlights','comments','history'])if(!request.result.objectStoreNames.contains(name))request.result.createObjectStore(name,{keyPath:name==='articles'||name==='history'?'path':'id'});};
      request.onerror=()=>reject(request.error);
      request.onsuccess=()=>{const db=request.result;if(!db.objectStoreNames.contains('highlights')){db.close();resolve([]);return;}const tx=db.transaction('highlights','readonly'),get=tx.objectStore('highlights').getAll();get.onsuccess=()=>resolve(get.result||[]);get.onerror=()=>reject(get.error);tx.oncomplete=()=>db.close();};
    });
  }
  async function decorateSavedHighlights(body,path) {
    let records=[];try{records=(await readHighlights()).filter(item=>item.post?.path===path&&item.text).sort((a,b)=>b.text.length-a.text.length);}catch{return;}
    if(!records.length)return;
    const nodes=()=>{const walker=document.createTreeWalker(body,NodeFilter.SHOW_TEXT),result=[];while(walker.nextNode())result.push(walker.currentNode);return result;};
    const rangeAt=(start,length)=>{if(!Number.isInteger(start)||start<0)return null;let cursor=0,startNode,endNode,startOffset=0,endOffset=0;for(const node of nodes()){const end=cursor+node.nodeValue.length;if(!startNode&&start>=cursor&&start<=end){startNode=node;startOffset=start-cursor;}if(startNode&&start+length<=end){endNode=node;endOffset=start+length-cursor;break;}cursor=end;}if(!startNode||!endNode)return null;const range=document.createRange();range.setStart(startNode,startOffset);range.setEnd(endNode,endOffset);return range;};
    const findRange=item=>{if(Number.isInteger(item.anchorStart)){const exact=rangeAt(item.anchorStart,item.text.length);if(exact?.toString()===item.text)return exact;}const all=nodes(),joined=all.map(node=>node.nodeValue).join(''),at=joined.indexOf(item.text);return at<0?null:rangeAt(at,item.text.length);};
    for(const item of records){const range=findRange(item);if(!range||range.startContainer.parentElement?.closest('pre,code,script,style,a,mark')||range.endContainer.parentElement?.closest('pre,code,script,style,a,mark'))continue;const mark=document.createElement('mark');mark.className='stream-saved-highlight';const parentLink=range.startContainer.parentElement?.closest('a');if(parentLink){mark.title='Open this saved highlight';mark.addEventListener('click',event=>{event.preventDefault();event.stopPropagation();location.href=savedHighlightUrl(item);});}const contents=range.extractContents();mark.append(contents);if(parentLink)range.insertNode(mark);else{const link=document.createElement('a');link.className='stream-saved-highlight-link';link.href=savedHighlightUrl(item);link.title='Open this saved highlight in Highlights';link.append(mark);range.insertNode(link);}}
  }
  async function recordArticleVisit(post,path,title) {
    try {
      const db=await new Promise((resolve,reject)=>{const request=indexedDB.open('babb-reader',4);request.onupgradeneeded=()=>{for(const name of ['articles','highlights','comments','history'])if(!request.result.objectStoreNames.contains(name))request.result.createObjectStore(name,{keyPath:name==='articles'||name==='history'?'path':'id'});};request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(request.error);});
      let resumeAt=0;await new Promise((resolve,reject)=>{const tx=db.transaction('history','readwrite'),store=tx.objectStore('history'),request=store.get(path);request.onsuccess=()=>{const old=request.result;resumeAt=old?.scrollTop||0;store.put({...old,path,title:title||post?.title||'',section,date:post?.date||'',tags:post?.tags||[],series:post?.series||'',order:post?.series_order||0,excerpt:post?.excerpt||'',visitedAt:new Date().toISOString(),visitCount:(old?.visitCount||0)+1});};tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close();return resumeAt;
    } catch { return 0; }
  }
  function parseIndex(page) {
    const legacy = (page.content || []).find(n => n.tag === 'pre' && nodeText(n).startsWith('babb-notes-index/1\n'));
    if (legacy) return JSON.parse(nodeText(legacy).split('\n').slice(1).join('\n'));
    const list = (page.content || []).find(n => n.tag === 'ul');
    if (!list || !(page.content || []).some(n => nodeText(n).includes('Index generated by Telepatch.'))) throw Error('Index unavailable');
    return (list.children || []).map(li => {
      const children = li.children || [], anchor = children.find(n => n?.tag === 'a');
      let url; try { url = new URL(anchor?.attrs?.href, 'https://telegra.ph'); } catch { return null; }
      if (!['http:', 'https:'].includes(url.protocol)) return null;
      const path = url.hostname === 'telegra.ph' ? url.pathname.replace(/^\/+|\/+$/g, '') : ''; if (path && !pathOk(path)) return null;
      const br = children.findIndex(n => n?.tag === 'br');
      const meta = children.slice(0, br < 0 ? undefined : br).filter(n => typeof n === 'string').join(' ');
      const match = meta.match(/(\d{4}-\d{2}-\d{2})(?:\s*·\s*(\d+)\s*min)?(?:\s*·\s*(.*))?/);
      const cats = (match?.[3] || '').split(',').map(x => x.trim()).filter(Boolean);
      const category = cats.find(c => categoryById.has(c)) || '';
      const series = cats.find(c => c.startsWith('series-'))?.slice(7);
      const part = cats.find(c => /^part-\d+$/.test(c));
      return {title:nodeText(anchor),reserved:cats.some(c => ['site','web','nav'].includes(c.toLowerCase())),link_kind:cats.find(c => ['site','web'].includes(c.toLowerCase())),telegraph_path:path,telegraph_url:url.href,section,date:match?.[1] || '',category,tags:cats.filter(c => c !== category && !c.startsWith('series-') && !c.startsWith('part-')),series,series_order:part ? Number(part.slice(5)) : 0,excerpt:br < 0 ? '' : children.slice(br + 1).map(nodeText).join('').trim()};
    }).filter(Boolean);
  }
  const tags = new Set(['p','h3','h4','strong','em','b','i','u','s','blockquote','pre','code','ul','ol','li','br','hr','a','img']);
  function render(nodes, parent) {
    for (const node of nodes || []) {
      if (typeof node === 'string') { parent.append(document.createTextNode(node)); continue; }
      if (!node || !tags.has(node.tag)) continue;
      if (node.tag === 'pre' && typeof node.children?.[0] === 'string' && node.children[0].startsWith('babb-table/1\n')) {
        try { const rows = JSON.parse(node.children[0].split('\n')[1]); if (!Array.isArray(rows) || rows.length > 200 || rows.some(r => !Array.isArray(r) || r.length > 30)) throw Error(); const table = document.createElement('table'); rows.forEach((row, index) => { const tr = document.createElement('tr'); row.forEach(value => { const cell = document.createElement(index === 0 ? 'th' : 'td'); cell.textContent = String(value); tr.append(cell); }); table.append(tr); }); parent.append(table); continue; } catch {}
      }
      const el = document.createElement(node.tag);
      if (node.tag === 'a') { try { const url = new URL(node.attrs?.href, 'https://telegra.ph'); if (['http:', 'https:'].includes(url.protocol)) { el.href = url.href; el.rel = 'noopener noreferrer'; } } catch {} }
      if (node.tag === 'img') { try { const url = new URL(node.attrs?.src, 'https://telegra.ph'); if (url.protocol === 'https:') { el.src = url.href; el.loading = 'lazy'; el.alt = ''; parent.append(el); } } catch {} continue; }
      render(node.children, el); parent.append(el);
    }
  }
  function card(post) {
    const li = document.createElement('li'), a = document.createElement('a'), meta = document.createElement('span'), title = document.createElement('strong'), excerpt = document.createElement('span');
    if (post.telegraph_path) li.dataset.telegraphPath = post.telegraph_path;
    if (post.id) li.dataset.localUrl = `${location.pathname}${encodeURIComponent(post.id)}/`;
    a.href = post.telegraph_path ? `#${encodeURIComponent(post.telegraph_path)}` : '#'; meta.textContent = `${post.date || ''} · ${categoryLabel(post.category, true)}`; title.textContent = post.title || ''; excerpt.textContent = post.excerpt || ''; a.append(meta, title, excerpt); if (post.tags?.length) { const tags = document.createElement('div'); tags.className = 'tp-tags'; post.tags.forEach(tag => { const label = document.createElement('span'); label.className = 'tp-tag'; label.textContent = tag; tags.append(label); }); a.append(tags); } li.append(a); return li;
  }
  const articlePreviewCache = new Map();
  async function firstParagraph(path) {
    if (articlePreviewCache.has(path)) return articlePreviewCache.get(path);
    const page = await getPage(path);
    let heading = null, paragraph = null;
    const find = nodes => {
      for (const node of nodes || []) {
        if (!node || typeof node === 'string') continue;
        if (node.tag === 'h3' || node.tag === 'h4') heading = node;
        if (node.tag === 'p') { paragraph = node; return true; }
        if (find(node.children)) return true;
      }
      return false;
    };
    find(page.content);
    const preview = [heading, paragraph].filter(Boolean);
    articlePreviewCache.set(path, preview);
    return preview;
  }
  function searchResult(post) {
    const li = document.createElement('li'), meta = document.createElement('span'), title = document.createElement('a'), preview = document.createElement('div');
    li.className = 'stream-search-result';
    meta.className = 'stream-search-result-meta'; meta.textContent = [post.date, categoryLabel(post.category, true)].filter(Boolean).join(' · ');
    title.className = 'stream-search-result-title'; title.href = post.telegraph_path ? `#${encodeURIComponent(post.telegraph_path)}` : (post.telegraph_url || '#'); title.textContent = post.title || '';
    preview.className = 'stream-search-preview'; preview.textContent = post.excerpt || 'Loading article preview…';
    li.append(meta, title, preview);
    return { li, preview, post };
  }
  function attachSearch(input, results, posts, onActive = () => {}) {
    const list = results.querySelector('ul');
    const count = results.querySelector('[data-search-count]');
    input.placeholder = 'Search notes';
    let searchId = 0, observer;
    const loadPreview = async (entry, id) => {
      const path = entry.post.telegraph_path;
      if (!pathOk(path)) return;
      try {
        const nodes = await firstParagraph(path);
        if (id !== searchId || !entry.li.isConnected) return;
        entry.preview.replaceChildren();
        if (nodes.length) render(nodes, entry.preview);
        else entry.preview.textContent = entry.post.excerpt || 'No preview available.';
      } catch {
        if (id === searchId && entry.li.isConnected) entry.preview.textContent = entry.post.excerpt || 'Preview unavailable.';
      }
    };
    const observePreview = (entry, id) => {
      if (observer) observer.observe(entry.li);
      else loadPreview(entry, id);
      entry.li.dataset.searchId = String(id);
    };
    if ('IntersectionObserver' in window) observer = new IntersectionObserver(entries => {
      entries.filter(item => item.isIntersecting).forEach(item => {
        observer.unobserve(item.target);
        const id = Number(item.target.dataset.searchId);
        const entry = item.target._streamSearchEntry;
        if (entry) loadPreview(entry, id);
      });
    }, { rootMargin: '300px 0px' });
    input.addEventListener('input', () => {
      const query = input.value.trim().toLocaleLowerCase();
      results.hidden = !query; onActive(Boolean(query));
      const id = ++searchId;
      observer?.disconnect();
      if (!query) { list.replaceChildren(); count.textContent = ''; return; }
      const matches = posts.filter(post => [post.title, post.excerpt, post.category, post.date, ...(Array.isArray(post.tags) ? post.tags : [])].join(' ').toLocaleLowerCase().includes(query));
      const rows = matches.map(searchResult);
      rows.forEach(entry => { entry.li._streamSearchEntry = entry; observePreview(entry, id); });
      list.replaceChildren(...rows.map(entry => entry.li));
      count.textContent = `${matches.length} ${matches.length === 1 ? 'result' : 'results'}`;
    });
  }
  function addViewSearch(container, posts, list) {
    const input = document.createElement('input'); input.className = 'stream-search'; input.type = 'search'; input.placeholder = 'Search notes'; input.setAttribute('aria-label', 'Search notes');
    const results = document.createElement('div'); results.className = 'stream-search-results'; results.hidden = true; const count = document.createElement('p'); count.dataset.searchCount = ''; count.setAttribute('aria-live', 'polite'); const grid = document.createElement('ul'); grid.className = 'stream-search-results-list'; results.append(count, grid);
    list.before(input, results); attachSearch(input, results, posts, active => { list.hidden = active; });
  }
  function populateTools(posts) {
    const params = new URLSearchParams(location.search);
    let scoped = posts;
    if (params.get('series')) scoped = posts.filter(p => p.series === params.get('series'));
    if (categoryById.has(params.get('category'))) scoped = posts.filter(p => p.category === params.get('category'));
    const counts = new Map(); scoped.forEach(post => (post.tags || []).forEach(tag => counts.set(tag, (counts.get(tag) || 0) + 1)));
    const menu = document.querySelector('[data-category-menu]');
    if (menu) {
      menu.replaceChildren(); const all = document.createElement('a'); const reset = new URLSearchParams(location.search); reset.delete('tag'); all.href = location.pathname + (reset.toString() ? '?' + reset : ''); all.textContent = 'All posts'; menu.append(all);
      [...counts].sort((a,b) => b[1]-a[1] || a[0].localeCompare(b[0])).forEach(([tag,count]) => { const link = document.createElement('a'); const query = new URLSearchParams(location.search); query.set('tag',tag); link.href = location.pathname + '?' + query; link.textContent = `${tag} (${count})`; menu.append(link); });
    }
  }
  let activeArticlePath='',positionSaveTimer;
  function appendProvenance(article, path) {
    let posts, relations;
    try {
      posts = JSON.parse(document.getElementById('stream-notes-fallback')?.textContent || '[]');
      relations = JSON.parse(document.getElementById('stream-notes-relations')?.textContent || '[]') || [];
    } catch { return; }
    const current = posts.find(post => post.telegraph_path === path);
    if (!current) return;
    const credits = current.contribution_evidence || [];
    const edges = relations.filter(edge => edge.from === current.id || edge.to === current.id);
    if (!credits.length && !edges.length) return;
    const section = document.createElement('section'), heading = document.createElement('h2');
    heading.textContent = 'Provenance and related notes'; section.append(heading);
    credits.forEach(credit => {
      const p = document.createElement('p'), a = document.createElement('a');
      p.textContent = `${credit.name}: ${credit.role}. `;
      try { const url = new URL(credit.url); if (url.protocol === 'https:') { a.href = url.href; a.textContent = 'Evidence'; p.append(a); } } catch {}
      section.append(p);
    });
    edges.forEach(edge => {
      const other = posts.find(post => post.id === (edge.from === current.id ? edge.to : edge.from));
      if (!other || !pathOk(other.telegraph_path)) return;
      const p = document.createElement('p'), a = document.createElement('a'), evidence = document.createElement('a');
      p.textContent = edge.from === current.id ? `${edge.type.replaceAll('-', ' ')}: ` : `Referenced by (${edge.type.replaceAll('-', ' ')}): `;
      a.href = '#' + encodeURIComponent(other.telegraph_path); a.textContent = other.title; p.append(a);
      try { const url = new URL(edge.evidence.url); if (url.protocol === 'https:') { evidence.href = url.href; evidence.textContent = 'Evidence'; p.append(' · ', evidence, ' — ', edge.evidence.note); } } catch {}
      section.append(p);
    });
    article.append(section);
  }
  addEventListener('scroll',()=>{clearTimeout(positionSaveTimer);if(!activeArticlePath||article.hidden)return;positionSaveTimer=setTimeout(async()=>{try{const db=await new Promise((resolve,reject)=>{const request=indexedDB.open('babb-reader',4);request.onupgradeneeded=()=>{for(const name of ['articles','highlights','comments','history'])if(!request.result.objectStoreNames.contains(name))request.result.createObjectStore(name,{keyPath:name==='articles'||name==='history'?'path':'id'});};request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(request.error);});await new Promise((resolve,reject)=>{const tx=db.transaction('history','readwrite'),store=tx.objectStore('history'),request=store.get(activeArticlePath);request.onsuccess=()=>{if(request.result)store.put({...request.result,scrollTop:Math.max(0,Math.round(window.scrollY))});};tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close();}catch{}},250);},{passive:true});
  async function load() {
    window.BabbNoteAnnotations?.dispose?.();
    activeArticlePath='';loading.hidden = false; loader.replaceChildren(); say(`${section}   connecting to Telegraph`);
    try {
      if (location.hash) {
        const path = decodeURIComponent(location.hash.slice(1)); say('post     loading article');
        const page = await getPage(path); article.replaceChildren();
        let seriesLabel = '', currentPost = null;
        try { const index = await getPage(root.dataset.index); const entries = parseIndex(index); const posts = entries.filter(p => !p.reserved && p.section === section && pathOk(p.telegraph_path)); populateTools(posts); currentPost = posts.find(p => p.telegraph_path === path); if (currentPost?.series) seriesLabel = seriesName(currentPost.series); } catch {}
        if(currentPost?.category){const marker=document.createElement('p');marker.className='note-category-kicker';marker.textContent=categoryLabel(currentPost.category);article.append(marker);}
        if (seriesLabel) { const kicker = document.createElement('div'); kicker.className = 'kicker stream-series-kicker'; const label = document.createElement('span'); label.className = 'k1'; label.textContent = 'Series'; const name = document.createElement('span'); name.textContent = seriesLabel; kicker.append(label, name); article.append(kicker); }
        const title = document.createElement('h1'); title.textContent = page.title; article.append(title);
        if (currentPost) { const byline = document.createElement('p'); byline.className = 'tp-byline'; byline.textContent = `Babb · ${currentPost.date || ''}`; article.append(byline); const tagBox = document.createElement('div'); tagBox.className = 'tp-article-tags'; (currentPost.tags || []).forEach(tag => { const a = document.createElement('a'); a.className = 'tp-tag'; a.href = '?tag=' + encodeURIComponent(tag); a.textContent = tag; tagBox.append(a); }); article.append(tagBox); }
        const body = document.createElement('div'); body.className = 'stream-article-body'; render(page.content, body); await decorateSavedHighlights(body,path); article.append(body);const resumeAt=new URLSearchParams(location.search).get('reader')==='highlights'?0:await recordArticleVisit(currentPost,path,page.title);activeArticlePath=path;
        appendProvenance(article, path); const back = document.createElement('a'); back.href = location.pathname; back.textContent = `All ${sectionName} notes`; article.append(back); indexView.hidden = true; article.hidden = false; window.BabbNoteAnnotations?.mount(article, currentPost); window.scrollTo({ top: resumeAt, behavior: 'instant' }); say('ready    article assembled');
      } else {
        activeArticlePath='';article.hidden = true; indexView.hidden = false; say('index    loading latest notes');
        let page;
        try { page = await getPage(root.dataset.index); } catch { const fallback = JSON.parse(document.getElementById('stream-notes-fallback')?.textContent || '[]'); page = {content:[{tag:'pre', children:['babb-notes-index/1\n' + JSON.stringify(fallback)]}]}; say('offline  using saved local index'); }
        const entries = parseIndex(page);
        const posts = entries.filter(p => !p.reserved && p.section === section && pathOk(p.telegraph_path));
        populateTools(posts);
        if (new URLSearchParams(location.search).get('series') && !new URLSearchParams(location.search).has('tag')) { const seriesId = new URLSearchParams(location.search).get('series'); const series = posts.filter(p => p.series === seriesId).sort((a, b) => (a.series_order || 0) - (b.series_order || 0)); indexView.replaceChildren(); const kicker = document.createElement('div'); kicker.className = 'kicker stream-series-kicker'; const label = document.createElement('span'); label.className = 'k1'; label.textContent = 'Series'; kicker.append(label); const h = document.createElement('h1'); h.textContent = seriesName(seriesId); const list = document.createElement('ul'); list.className = 'stream-notes-grid'; list.append(...series.map(card)); if (!series.length) { const empty = document.createElement('li'); empty.textContent = 'The series has not been published yet.'; list.append(empty); } const back = document.createElement('a'); back.href = location.pathname; back.textContent = `All ${sectionName} notes`; indexView.append(kicker, h, list, back); addViewSearch(indexView, series, list); say(`ready    ${series.length} notes`); setTimeout(() => { loading.hidden = true; }, 2200); return; }
        const tag = new URLSearchParams(location.search).get('tag');
        if (tag) { const query = new URLSearchParams(location.search); const group = posts.filter(p => (!query.get('series') || p.series === query.get('series')) && (!query.get('category') || p.category === query.get('category')) && p.tags?.some(t => t.toLowerCase() === tag.toLowerCase())); indexView.replaceChildren(); const h = document.createElement('h1'); h.textContent = tag; const list = document.createElement('ul'); list.className = 'stream-notes-grid'; list.append(...group.map(card)); const back = document.createElement('a'); back.href = location.pathname; back.textContent = `All ${sectionName} notes`; indexView.append(h, list, back); addViewSearch(indexView, group, list); say(`ready    ${group.length} notes`); setTimeout(() => { loading.hidden = true; }, 2200); return; }
        const category = new URLSearchParams(location.search).get('category');
        if (categoryById.has(category)) {
          const group = posts.filter(p => p.category === category);
          indexView.replaceChildren();
          const h = document.createElement('h1'); h.textContent = categoryLabel(category, true);
          const list = document.createElement('ul'); list.className = 'stream-notes-grid'; list.append(...group.map(card));
          if (!group.length) { const empty = document.createElement('li'); empty.textContent = `No ${categoryLabel(category, true).toLowerCase()} notes yet.`; list.append(empty); }
          const back = document.createElement('a'); back.href = location.pathname; back.textContent = `All ${sectionName} notes`;
          indexView.append(h, list, back); addViewSearch(indexView, group, list); say(`ready    ${group.length} notes`);
          setTimeout(() => { loading.hidden = true; }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 2200); return;
        }
        const results = indexView.querySelector('[data-search-results]');
        const input = indexView.querySelector('#stream-notes-search');
        const sections = [...indexView.querySelectorAll(':scope > section')].slice(1);
        attachSearch(input, results, posts, active => sections.forEach(section => { section.hidden = active; }));
        const lists = [...indexView.querySelectorAll('.stream-notes-grid')].filter(list => !results.contains(list));
        [posts.slice(0,6), ...categoryIds.map(c => posts.filter(p => p.category === c).slice(0,6))].forEach((items, i) => { const list = lists[i]; list.replaceChildren(...items.map(card)); if (!items.length) { const li = document.createElement('li'); li.textContent = 'No notes published yet.'; list.append(li); } });
        say(`ready    ${posts.length} notes`);
      }
    } catch { say('offline  showing local copies where available'); if (location.hash) { article.hidden = false; indexView.hidden = true; window.scrollTo({ top: 0, behavior: 'instant' }); article.replaceChildren(); const saved = [...indexView.querySelectorAll('[data-telegraph-path]')].find(el => el.dataset.telegraphPath === decodeURIComponent(location.hash.slice(1))); if (saved) { const link = document.createElement('a'); link.href = saved.dataset.localUrl || saved.querySelector('a').href; link.textContent = saved.dataset.localUrl ? 'Open saved local copy' : 'Retry article on Telegraph'; article.append(link); } else { article.textContent = 'This article is unavailable and has no saved local copy.'; } } }
    setTimeout(() => { loading.hidden = true; }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 2200);
  }
  addEventListener('hashchange', load); load();
})();
