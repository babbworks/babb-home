(() => {
  const dialog = document.querySelector('[data-reader]'), open = document.querySelector('[data-reader-open]'); if (!dialog || !open) return;
  const catalog=JSON.parse(dialog.dataset.catalog||'[]');
  const close = dialog.querySelector('[data-reader-close]'), content = dialog.querySelector('[data-reader-content]'), status = dialog.querySelector('[data-reader-status]'), select = dialog.querySelector('[data-reader-category]'), picker = dialog.querySelector('[data-reader-note]'), search = dialog.querySelector('[data-reader-search]'), sort = dialog.querySelector('[data-reader-sort]'), section = dialog.querySelector('[data-reader-section]');
  let posts = [], requestId = 0, matchIndex = -1, listView = false, savedView = false, highlightView = false, commentView = false, historyView = false, expandedHighlightComments = false, commentOnlyView = false, activePost = null, activeBody = null;
  let highlights = [], comments = [], history = [], navigationBackStack = [];
  let saved = new Map();
  const toggle = dialog.querySelector('[data-reader-view]');
  const controls = dialog.querySelector('[data-reader-controls]');
  const savedButton = dialog.querySelector('[data-reader-saved]');
  const historyButton = dialog.querySelector('[data-reader-history]');
  const fullscreenButton = dialog.querySelector('[data-reader-fullscreen]');
  fullscreenButton.addEventListener('click', () => { const expanded=dialog.classList.toggle('reader-fullscreen'); fullscreenButton.setAttribute('aria-pressed',String(expanded)); fullscreenButton.setAttribute('aria-label',expanded?'Restore Reader size':'Expand Reader'); fullscreenButton.title=expanded?'Restore Reader size':'Expand Reader'; });
  function database() { return new Promise((resolve,reject) => { const req = indexedDB.open('babb-reader',5); req.onupgradeneeded = () => { if (!req.result.objectStoreNames.contains('articles')) req.result.createObjectStore('articles',{keyPath:'path'}); if (!req.result.objectStoreNames.contains('highlights')) req.result.createObjectStore('highlights',{keyPath:'id'}); if (!req.result.objectStoreNames.contains('comments')) req.result.createObjectStore('comments',{keyPath:'id'}); if (!req.result.objectStoreNames.contains('history')) req.result.createObjectStore('history',{keyPath:'path'}); if (!req.result.objectStoreNames.contains('navigation')) req.result.createObjectStore('navigation',{keyPath:'id'}); }; req.onsuccess = () => resolve(req.result); req.onerror = () => reject(req.error); }); }
  async function allSaved() { const db=await database(); return new Promise((resolve,reject)=>{ const tx=db.transaction('articles','readonly'), req=tx.objectStore('articles').getAll(); req.onsuccess=()=>resolve(req.result); req.onerror=()=>reject(req.error); tx.oncomplete=()=>db.close(); }); }
  async function saveArticle(post) { const page=await getPage(post.path); const db=await database(); await new Promise((resolve,reject)=>{const tx=db.transaction('articles','readwrite');tx.objectStore('articles').put({...post,page,savedAt:new Date().toISOString()});tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close();saved.set(post.path,{...post,page}); }
  async function readHistory() { const db=await database();return new Promise((resolve,reject)=>{const tx=db.transaction('history','readonly'),req=tx.objectStore('history').getAll();req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error);tx.oncomplete=()=>db.close();}); }
  async function readHistoryEntry(path) { const db=await database();return new Promise((resolve,reject)=>{const tx=db.transaction('history','readonly'),req=tx.objectStore('history').get(path);req.onsuccess=()=>resolve(req.result||null);req.onerror=()=>reject(req.error);tx.oncomplete=()=>db.close();}); }
  async function readNavigationState() { const db=await database();return new Promise((resolve,reject)=>{const tx=db.transaction('navigation','readonly'),req=tx.objectStore('navigation').get('reader');req.onsuccess=()=>resolve(req.result||{id:'reader',currentPath:'',backStack:[]});req.onerror=()=>reject(req.error);tx.oncomplete=()=>db.close();}); }
  async function writeNavigationState(state) { const db=await database();await new Promise((resolve,reject)=>{const tx=db.transaction('navigation','readwrite');tx.objectStore('navigation').put(state);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close(); }
  async function saveHistoryPosition(path,position) { const db=await database();await new Promise((resolve,reject)=>{const tx=db.transaction('history','readwrite'),store=tx.objectStore('history'),req=store.get(path);req.onsuccess=()=>{if(req.result)store.put({...req.result,scrollTop:Math.max(0,Math.round(position))});};tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close(); }
  async function recordHistory(post,{historyTraversal=false}={}) { const state=await readNavigationState();const stack=Array.isArray(state.backStack)?state.backStack.slice():[];if(!historyTraversal&&state.currentPath&&state.currentPath!==post.path){stack.push(state.currentPath);if(stack.length>500)stack.splice(0,stack.length-500);}navigationBackStack=stack;await writeNavigationState({id:'reader',currentPath:post.path,backStack:stack});const db=await database();await new Promise((resolve,reject)=>{const tx=db.transaction('history','readwrite'),store=tx.objectStore('history'),req=store.get(post.path);req.onsuccess=()=>{const old=req.result;store.put({...old,...post,visitedAt:new Date().toISOString(),visitCount:(old?.visitCount||0)+1});};tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close(); }
  async function readHighlights() { const db=await database();return new Promise((resolve,reject)=>{const tx=db.transaction('highlights','readonly'),req=tx.objectStore('highlights').getAll();req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error);tx.oncomplete=()=>db.close();}); }
  async function putHighlight(item) {const db=await database();await new Promise((resolve,reject)=>{const tx=db.transaction('highlights','readwrite');tx.objectStore('highlights').put(item);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close();}
  async function readComments() {const db=await database();return new Promise((resolve,reject)=>{const tx=db.transaction('comments','readonly'),req=tx.objectStore('comments').getAll();req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error);tx.oncomplete=()=>db.close();});}
  async function putComment(item) {const db=await database();await new Promise((resolve,reject)=>{const tx=db.transaction('comments','readwrite');tx.objectStore('comments').put(item);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);});db.close();}
  function scopedPosts() { if(historyView)return history; if(commentView) {const map=new Map();comments.forEach(c=>map.set(c.post.path,c.post));highlights.filter(h=>highlightComments(h).length).forEach(h=>map.set(h.post.path,h.post));return [...map.values()];} if(highlightView) { const map=new Map(); highlights.forEach(h=>map.set(h.post.path,h.post));return [...map.values()]; } return savedView ? [...saved.values()] : posts; }
  function shortTitle(post) { return post.title.replace(/^\d+\s*[·.\-]\s*/, ''); }
  function highlightComments(item) { const entries=Array.isArray(item.comments)?item.comments.filter(c=>c && typeof c.text==='string' && c.text.trim()):[]; if(!entries.length && item.comment?.trim()) entries.push({text:item.comment,createdAt:item.commentCreatedAt||item.updatedAt||item.createdAt}); return entries; }
  function formatCommentDate(value) { const date=new Date(value); return Number.isNaN(date.getTime())?String(value||''):new Intl.DateTimeFormat(undefined,{dateStyle:'medium',timeStyle:'short'}).format(date); }
  function highlightEntryUrl(item) { const url=new URL(sectionUrl(item.post),location.origin);url.searchParams.set('reader','highlights');url.searchParams.set('highlight',item.id);url.hash=item.post.path;return url.href; }
  function sectionUrl(post) { const entry=catalog.find(item=>item.id===post.section);if(entry?.notes_path)return entry.notes_path;const root=entry?.path?.match(/^\/(products|standards)\//)?entry.path:`/${entry?.family==='standard'?'standards':'products'}/${entry?.id||post.section}/`;return `${root.replace(/\/$/,'')}/notes/`; }
  function catalogRoot(post) { return sectionUrl(post).replace(/notes\/$/,''); }
  function articleTextNodes(root){const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);return nodes;}
  function articleRangeAt(root,start,length){if(!Number.isInteger(start)||start<0)return null;let cursor=0,startNode,endNode,startOffset=0,endOffset=0;for(const node of articleTextNodes(root)){const end=cursor+node.nodeValue.length;if(!startNode&&start>=cursor&&start<=end){startNode=node;startOffset=start-cursor;}if(startNode&&start+length<=end){endNode=node;endOffset=start+length-cursor;break;}cursor=end;}if(!startNode||!endNode)return null;const range=document.createRange();range.setStart(startNode,startOffset);range.setEnd(endNode,endOffset);return range;}
  function articleTextOffset(root,target,offset){let total=0;for(const node of articleTextNodes(root)){if(node===target)return total+offset;total+=node.nodeValue.length;}return null;}
  function highlightRange(root,item){if(Number.isInteger(item.anchorStart)){const exact=articleRangeAt(root,item.anchorStart,item.text.length);if(exact?.toString()===item.text)return exact;}const nodes=articleTextNodes(root),joined=nodes.map(node=>node.nodeValue).join(''),at=joined.indexOf(item.text);return at<0?null:articleRangeAt(root,at,item.text.length);}
  function decorateSavedHighlights(body,post) {
    const records=highlights.filter(item=>item.post?.path===post.path&&item.text).sort((a,b)=>(a.anchorStart??Number.MAX_SAFE_INTEGER)-(b.anchorStart??Number.MAX_SAFE_INTEGER));
    for(const item of records){const range=highlightRange(body,item);if(!range||range.startContainer.parentElement?.closest('pre,code,script,style,a,mark')||range.endContainer.parentElement?.closest('pre,code,script,style,a,mark'))continue;const mark=document.createElement('mark');mark.className='reader-saved-highlight';mark.append(range.extractContents());const link=document.createElement('a');link.className='reader-saved-highlight-link';link.href=highlightEntryUrl(item);link.title='Open this saved highlight in Highlights';link.append(mark);range.insertNode(link);}
  }
  function articleMeta(post) {
    const meta=document.createElement('div'); meta.className='reader-card-meta';
    const entry=catalog.find(item=>item.id===post.section);const sectionLink=document.createElement('a');sectionLink.href=catalogRoot(post);sectionLink.textContent=entry?.name?.toUpperCase()||post.section.toUpperCase();sectionLink.className=entry?.family==='standard'||entry?.path?.startsWith('/standards/')?'reader-standard-link':'reader-product-link';meta.append(sectionLink);
    post.tags.forEach((tag,i)=>{meta.append(document.createTextNode(i===0?' · ':' '));const button=document.createElement('button');button.type='button';button.className=i===0?'reader-section-tag':'reader-topic-tag';button.textContent=tag.toUpperCase();button.addEventListener('click',()=>{select.value=tag;syncCategory();showLatest();});meta.append(button);if(i===0&&post.order)meta.append(document.createTextNode(' ('+post.order+')'));});return meta;
  }
  function shareButton(post) {
    const b=document.createElement('button');b.type='button';b.className='reader-share-button';b.setAttribute('aria-label','Share article');b.title='Share article';b.textContent='𝕏';
    b.addEventListener('click',()=>{const url=new URL(post.localUrl||sectionUrl(post),location.origin);if(!post.localUrl)url.hash=post.path;const share=dialog.querySelector('[data-reader-share]');share.querySelector('[data-share-x]').href='https://twitter.com/intent/tweet?'+new URLSearchParams({text:shortTitle(post),url:url.href});share.querySelector('[data-share-email]').href='mailto:?'+new URLSearchParams({subject:shortTitle(post),body:url.href});share.hidden=false;share.querySelector('[data-share-close]').focus();});return b;
  }

  function refreshFilters() { const pool=scopedPosts(); const current=select.value; categoryTags=[...new Set(pool.flatMap(p=>p.tags || []))].sort((a,b)=>a.localeCompare(b)); select.replaceChildren(new Option('Categories',''));categoryTags.forEach(tag=>select.add(new Option(tag,tag)));select.value=categoryTags.includes(current)?current:'';syncCategory(); [...section.options].forEach(option=>{if(!option.value)return;const has=pool.some(p=>p.section===option.value);option.disabled=!has;});if(section.selectedOptions[0]?.disabled)section.value=''; }
  function saveButton(post) { const b=document.createElement('button');b.type='button';b.className='reader-save-button';const sync=()=>{const isSaved=saved.has(post.path);b.innerHTML = isSaved ? '<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><path fill="currentColor" d="M6 3h12v18l-6-4-6 4z"/></svg>' : '<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 3h12v18l-6-4-6 4z"/></svg>';b.setAttribute('aria-label',isSaved?'Article saved':'Save article');b.title=isSaved?'Saved':'Save article';};sync();b.addEventListener('click',async()=>{if(saved.has(post.path))return;try{await saveArticle(post);sync();}catch{status.textContent='Could not save this article in this browser.';}});return b; }

  const categoryControl = dialog.querySelector('[data-category-control]'), categoryOpen = dialog.querySelector('[data-category-open]'), categoryClear = dialog.querySelector('[data-category-clear]'), categoryPanel = dialog.querySelector('[data-category-panel]'), categorySearch = dialog.querySelector('[data-category-search]'), categoryOptions = dialog.querySelector('[data-category-options]'), categoryLabel = dialog.querySelector('[data-category-label]'), categoryArrow = dialog.querySelector('[data-category-arrow]');
  let categoryTags = [];
  function syncCategory() { categoryLabel.textContent = select.value || 'Categories'; categoryClear.hidden = !select.value; categoryArrow.hidden = Boolean(select.value); }
  function drawCategories() {
    const query = categorySearch.value.trim().toLocaleLowerCase(); categoryOptions.replaceChildren();
    const found = categoryTags.filter(tag => tag.toLocaleLowerCase().includes(query));
    found.forEach(tag => { const button = document.createElement('button'); button.type = 'button'; button.textContent = tag; button.setAttribute('aria-pressed', String(tag === select.value)); button.addEventListener('click', () => { select.value = tag; syncCategory(); closeCategories(); showLatest(); categoryOpen.focus(); }); categoryOptions.append(button); });
    if (!found.length) { const empty = document.createElement('span'); empty.textContent = 'No matching categories'; categoryOptions.append(empty); }
  }
  function closeCategories() { categoryPanel.hidden = true; categoryOpen.setAttribute('aria-expanded','false'); }
  categoryOpen.addEventListener('click', () => { if (!categoryPanel.hidden) { closeCategories(); return; } categorySearch.value = ''; drawCategories(); categoryPanel.hidden = false; categoryOpen.setAttribute('aria-expanded','true'); categoryOptions.scrollTop = 0; categorySearch.focus(); });
  categorySearch.addEventListener('input', drawCategories);
  categoryClear.addEventListener('click', () => { select.value = ''; syncCategory(); closeCategories(); showLatest(); categoryOpen.focus(); });
  dialog.addEventListener('click', e => { if (!categoryControl.contains(e.target)) closeCategories(); });
  categoryPanel.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeCategories(); categoryOpen.focus(); } });
  const text = n => typeof n === 'string' ? n : (n?.children || []).map(text).join('');
  const pathOk = path => /^[A-Za-z0-9_-]+$/.test(path || '');
  async function getPage(path) { if (!pathOk(path)) throw Error('Invalid page address'); const r = await fetch(`https://api.telegra.ph/getPage/${encodeURIComponent(path)}?return_content=true`); if (!r.ok) throw Error('Telegraph is unavailable'); const data = await r.json(); if (!data.ok) throw Error('Telegraph is unavailable'); return data.result; }
  function parse(page) {
    const list = (page.content || []).find(n => n.tag === 'ul'); if (!list) throw Error('Notes index unavailable');
    return (list.children || []).map(item => { const parts = item.children || [], a = parts.find(x => x?.tag === 'a'); let url; try { url = new URL(a?.attrs?.href, 'https://telegra.ph'); } catch { return null; } if (url.hostname !== 'telegra.ph') return null; const path = url.pathname.replace(/^\/+|\/+$/g, ''); if (!pathOk(path)) return null; const stop = parts.findIndex(x => x?.tag === 'br'), meta = parts.slice(0,stop < 0 ? undefined : stop).filter(x => typeof x === 'string').join(' '), match = meta.match(/(\d{4}-\d{2}-\d{2})(?:\s*·\s*\d+\s*min)?(?:\s*·\s*(.*))?/), tags = (match?.[2] || '').split(',').map(x => x.trim()).filter(Boolean); if (tags.some(x => ['site','web','nav'].includes(x.toLowerCase()))) return null; return {path,title:text(a),excerpt:stop < 0 ? '' : parts.slice(stop+1).map(text).join(' ').trim(),section:'stream',date:match?.[1] || '', tags:tags.filter(x => !x.startsWith('series-') && !x.startsWith('part-')),series:tags.find(x => x.startsWith('series-'))?.slice(7) || '', order:Number(tags.find(x => /^part-\d+$/.test(x))?.slice(5) || 0)}; }).filter(Boolean);
  }
  function render(nodes,parent) {
    const allowed = new Set(['p','h2','h3','h4','strong','em','b','i','u','s','blockquote','pre','code','ul','ol','li','br','hr','a']);
    for (const n of nodes || []) { if (typeof n === 'string') { parent.append(document.createTextNode(n)); continue; } if (!n || !allowed.has(n.tag)) continue;
      if (n.tag === 'pre' && typeof n.children?.[0] === 'string' && n.children[0].startsWith('babb-table/1\n')) { try { const rows = JSON.parse(n.children[0].split('\n')[1]); if (!Array.isArray(rows) || rows.length > 200 || rows.some(r => !Array.isArray(r) || r.length > 30)) throw Error(); const t = document.createElement('table'); rows.forEach((r,i) => { const tr = document.createElement('tr'); r.forEach(v => { const cell = document.createElement(i ? 'td' : 'th'); cell.textContent=String(v); tr.append(cell); }); t.append(tr); }); parent.append(t); continue; } catch {} }
      const e = document.createElement(n.tag); if (n.tag === 'a') { try { const u = new URL(n.attrs?.href,'https://telegra.ph'); if (['http:','https:'].includes(u.protocol)) {e.href=u.href;e.rel='noopener noreferrer';} } catch {} } render(n.children,e); parent.append(e);
    }
  }
  function openArticleFromCard(post) {
    if(highlightView||commentView){highlightView=false;commentView=false;expandedHighlightComments=false;commentOnlyView=false;savedButton.setAttribute('aria-pressed','false');historyButton.setAttribute('aria-pressed',String(historyView));dialog.querySelector('[data-reader-highlights]').setAttribute('aria-pressed','false');dialog.querySelector('[data-reader-comments]').setAttribute('aria-pressed','false');refreshFilters();}
    setView(false);showLatest(post.path);
  }
  function navigateBack(target) { const stack=navigationBackStack.slice();stack.pop();navigationBackStack=stack;const currentPath=activePost?.path||'';writeNavigationState({id:'reader',currentPath,backStack:stack}).then(()=>showLatest(target.path,'',{historyTraversal:true})).catch(()=>{status.textContent='Reading history is unavailable in this browser.';}); }
  function navigationControls(pool,index) {
    const nav=document.createElement('div');nav.className='reader-article-navigation';
    const make=(direction,target)=>{const button=document.createElement('button');button.type='button';button.className='reader-article-nav-button';button.setAttribute('aria-label',`${direction==='previous'?'Back to last visited':'Next'} article: ${shortTitle(target)}`);button.title=button.getAttribute('aria-label');button.innerHTML=direction==='previous'?'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg>':'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>';button.addEventListener('click',()=>direction==='previous'?navigateBack(target):openArticleFromCard(target));return button;};
    const backPath=navigationBackStack.at(-1),backTarget=posts.find(post=>post.path===backPath)||history.find(post=>post.path===backPath);
    if(backTarget)nav.append(make('previous',backTarget));
    if(index>=0&&index<pool.length-1)nav.append(make('next',pool[index+1]));
    return nav;
  }
  async function showLatest(chosenPath = '', focusHighlightId = '', {historyTraversal=false} = {}) {
    activeBody=null;
    if(activePost&&!listView&&!highlightView&&!commentView)saveHistoryPosition(activePost.path,dialog.scrollTop).catch(()=>{});
    syncViewButton();
    const id = ++requestId, category = select.value;
    const query = (listView||historyView) ? search.value.trim().toLocaleLowerCase() : '';
    const matches = scopedPosts().filter(p => (!section.value || p.section === section.value) && (!category || p.tags.some(t => t.toLowerCase() === category.toLowerCase())) && (!query || [p.title,p.excerpt,p.date,...p.tags].join(' ').toLocaleLowerCase().includes(query)));
    matches.sort((a,b) => {
      if(historyView)return (b.visitedAt||'').localeCompare(a.visitedAt||'');
      const title = a.title.localeCompare(b.title);
      if (sort.value === 'oldest') return a.date.localeCompare(b.date) || a.order-b.order || title;
      if (sort.value === 'series') return (!a.series - !b.series) || a.series.localeCompare(b.series) || a.order-b.order || title;
      if (sort.value === 'az') return title;
      if (sort.value === 'za') return -title;
      return b.date.localeCompare(a.date) || b.order-a.order || title;
    });
    dialog.querySelector('[data-article-comment]').hidden = true;
    content.replaceChildren(); if (!matches.length) { picker.replaceChildren(); picker.disabled = true; status.textContent='No matching notes.'; return; } picker.disabled = false;
    picker.replaceChildren(...(highlightView ? [new Option('All highlighted articles','')] : []), ...matches.map(p => new Option(p.title, p.path)));
    if(historyView&&listView){
      picker.replaceChildren(...matches.map(post=>new Option(post.title,post.path)));
      picker.disabled=!matches.length;status.textContent=`${matches.length} ${matches.length===1?'visited article':'visited articles'}`;
      const list=document.createElement('ul');list.className='reader-cards';
      matches.forEach((post,index)=>{const li=document.createElement('li');li.className='reader-card';const top=document.createElement('div');top.className='reader-card-top';const date=document.createElement('time');date.dateTime=post.visitedAt;date.textContent='Visited '+formatCommentDate(post.visitedAt);top.append(date,navigationControls(matches,index),saveButton(post));const title=document.createElement('button');title.type='button';title.className='reader-card-title';title.textContent=shortTitle(post);title.addEventListener('click',()=>openArticleFromCard(post));const meta=articleMeta(post);const visits=document.createElement('small');visits.className='reader-history-visits';visits.textContent=`${post.visitCount||1} ${post.visitCount===1?'visit':'visits'}`;li.append(top,title,meta,visits);list.append(li);});
      content.append(list);return;
    }
    if (commentView) {
      activePost=null;
      picker.replaceChildren(new Option('All commented articles',''),...matches.map(p=>new Option(p.title,p.path)));
      picker.value=chosenPath && matches.some(p=>p.path===chosenPath)?chosenPath:'';
      const paths=new Set(matches.filter(p=>!picker.value || p.path===picker.value).map(p=>p.path));
      const highlightEntries=highlights.flatMap(highlight=>highlightComments(highlight).map(comment=>({
        post:highlight.post,text:comment.text,date:comment.createdAt||highlight.createdAt,quote:highlight.text,
        kind:'Highlight comment',highlightId:highlight.id
      })));
      const entries=[...comments.map(comment=>({post:comment.post,text:comment.text,date:comment.createdAt,kind:'Article comment'})),...highlightEntries]
        .filter(item=>paths.has(item.post.path)).sort((a,b)=>b.date.localeCompare(a.date));
      status.textContent=`${entries.length} ${entries.length===1?'comment':'comments'}`;
      const list=document.createElement('ul');list.className='reader-cards';
      entries.forEach(item=>{
        const li=document.createElement('li');li.className='reader-card reader-comment-card';
        const cardTop=document.createElement('div');cardTop.className='reader-comment-card-top';
        const label=document.createElement('time');label.className='reader-comment-date';label.dateTime=item.date;label.textContent=formatCommentDate(item.date);
        const type=document.createElement('span');type.className='reader-card-kind';type.textContent=item.quote?'HIGHLIGHT':'ARTICLE';const itemIndex=matches.findIndex(post=>post.path===item.post.path);const cardActions=document.createElement('div');cardActions.className='reader-card-actions';cardActions.append(navigationControls(matches,itemIndex),type);cardTop.append(label,cardActions);
        const message=document.createElement('p');message.className='reader-comment-primary';message.textContent=item.text;
        if(commentOnlyView){li.classList.add('reader-comment-only');li.append(cardTop,message);list.append(li);return;}
        const context=document.createElement('div');context.className='reader-comment-context';
        const title=document.createElement('strong');title.textContent=shortTitle(item.post);context.append(title,articleMeta(item.post));
        if(item.quote){
          const quote=document.createElement('a');quote.className='reader-comment-highlight-link';quote.href=highlightEntryUrl(item);quote.title='Open this saved highlight in Highlights';quote.textContent=item.quote;
          li.append(cardTop,message,quote,context);
        } else li.append(cardTop,message,context);
        list.append(li);
      });
      content.append(list);return;
    }
    if (highlightView) {
      picker.value = chosenPath && matches.some(p=>p.path===chosenPath) ? chosenPath : '';
      activePost=null;
      const paths=new Set(matches.filter(p=>!picker.value || p.path===picker.value).map(p=>p.path));
      const entries=highlights.filter(h=>paths.has(h.post.path)).sort((a,b)=>b.createdAt.localeCompare(a.createdAt));
      status.textContent=`${entries.length} ${entries.length===1?'highlight':'highlights'}`;
      const list=document.createElement('ul');list.className='reader-cards';
      entries.forEach(item=>{
        const li=document.createElement('li');li.className='reader-card reader-highlight-card';
        const top=document.createElement('div');top.className='reader-card-top';
        const info=document.createElement('div');
        const date=document.createElement('time');date.dateTime=item.createdAt;date.textContent=item.createdAt.slice(0,10);info.append(date);
        const type=document.createElement('span');type.className='reader-card-kind';type.textContent='HIGHLIGHT';
        const comment=document.createElement('button');comment.type='button';comment.className='reader-comment-button';
        comment.setAttribute('aria-label','Open highlight comments');comment.title='Comments';
        const hasComments=highlightComments(item).length>0;comment.classList.toggle('has-comments',hasComments);
        comment.setAttribute('aria-expanded',String(expandedHighlightComments));
        comment.innerHTML='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 4h16v12H9l-5 4z"/></svg>';
        const actions=document.createElement('div');actions.className='reader-card-actions';const itemIndex=matches.findIndex(post=>post.path===item.post.path);actions.append(navigationControls(matches,itemIndex),type,comment);top.append(info,actions);
        const quote=document.createElement('blockquote');quote.textContent=item.text;
        const panel=document.createElement('section');panel.className='reader-highlight-comment-panel';let individualOpen=false;panel.hidden=!expandedHighlightComments;
        const composer=document.createElement('div');composer.className='reader-highlight-comment-composer';
        const input=document.createElement('textarea');input.setAttribute('aria-label','Write a comment on this highlight');input.placeholder='Write a comment…';
        const save=document.createElement('button');save.type='button';save.textContent='Add comment';composer.hidden=true;
        const previous=document.createElement('ol');previous.className='reader-highlight-comments';
        const drawComments=()=>{
          const existing=highlightComments(item);previous.replaceChildren();
          existing.forEach((entry,index)=>{
            const row=document.createElement('li');row.className='reader-highlight-comment-entry';
            const message=document.createElement('p');message.textContent=entry.text;
            const stamp=document.createElement('time');const stampDate=entry.updatedAt||entry.createdAt||item.createdAt;stamp.dateTime=stampDate;
            stamp.textContent=entry.updatedAt?'Edited '+formatCommentDate(stampDate):formatCommentDate(stampDate);
            const edit=document.createElement('button');edit.type='button';edit.className='reader-highlight-comment-edit';edit.textContent='Edit';edit.hidden=!individualOpen;
            const editor=document.createElement('div');editor.className='reader-highlight-comment-editor';editor.hidden=true;
            const field=document.createElement('textarea');field.value=entry.text;field.setAttribute('aria-label','Edit comment');
            const controlsRow=document.createElement('div');controlsRow.className='reader-highlight-edit-actions';
            const saveEdit=document.createElement('button');saveEdit.type='button';saveEdit.textContent='Save';
            const cancel=document.createElement('button');cancel.type='button';cancel.textContent='Cancel';
            edit.addEventListener('click',()=>{field.value=entry.text;editor.hidden=false;edit.hidden=true;message.hidden=true;field.focus();});
            cancel.addEventListener('click',()=>{editor.hidden=true;edit.hidden=false;message.hidden=false;});
            saveEdit.addEventListener('click',async()=>{
              const value=field.value.trim();if(!value)return;
              try{
                const next=highlightComments(item).map(comment=>({...comment,id:comment.id||crypto.randomUUID()}));
                const target=next[index];if(!target)return;target.text=value;target.updatedAt=new Date().toISOString();
                item.comments=next;delete item.comment;await putHighlight(item);drawComments();
              }catch{status.textContent='Could not update this highlight comment.';}
            });
            controlsRow.append(saveEdit,cancel);editor.append(field,controlsRow);
            row.append(message,stamp,edit,editor);previous.append(row);
          });
          previous.hidden=!existing.length;previous.classList.toggle('reader-comments-expanded',expandedHighlightComments&&!individualOpen);comment.classList.toggle('has-comments',existing.length>0);
          comment.setAttribute('aria-label',existing.length?`${existing.length} highlight comments`:'Comment on highlight');
        };
        drawComments();
        save.addEventListener('click',async()=>{
          const text=input.value.trim();if(!text)return;
          try{const next=highlightComments(item);next.push({id:crypto.randomUUID(),text,createdAt:new Date().toISOString()});item.comments=next;delete item.comment;await putHighlight(item);input.value='';drawComments();}
          catch{status.textContent='Could not save the highlight comment in this browser.';}
        });
        comment.addEventListener('click',()=>{individualOpen=!individualOpen;panel.hidden=!individualOpen;composer.hidden=!individualOpen;comment.setAttribute('aria-expanded',String(!panel.hidden));drawComments();if(individualOpen)input.focus();});
        composer.append(input,save);panel.append(composer,previous);li.append(top,quote,articleMeta(item.post),panel);li.dataset.highlightId=item.id;list.append(li);
      });
      content.append(list);
      if(focusHighlightId){const target=[...list.children].find(card=>card.dataset.highlightId===focusHighlightId);if(target)requestAnimationFrame(()=>target.scrollIntoView({block:'center',behavior:'smooth'}));}
      return;
    }
    if (listView) {
      status.textContent = `${matches.length} ${matches.length === 1 ? 'note' : 'notes'}`;
      const list = document.createElement('ul'); list.className = 'reader-cards';
      matches.forEach((post,index) => {
        const li=document.createElement('li');li.className='reader-card';
        const top=document.createElement('div');top.className='reader-card-top';const date=document.createElement('time');date.textContent=historyView?'Visited '+formatCommentDate(post.visitedAt):post.date;top.append(date,navigationControls(matches,index),saveButton(post));
        const title=document.createElement('button');title.type='button';title.className='reader-card-title';title.textContent=shortTitle(post);title.addEventListener('click',()=>openArticleFromCard(post));
        const meta=articleMeta(post);
        li.append(top,title,meta);list.append(li);
      });
      content.append(list); return;
    }
    const selected = matches.find(p => p.path === chosenPath) || matches[0]; picker.value = selected.path; activePost = selected;
    status.textContent='Loading note…';
    try { const page = savedView && saved.has(selected.path) ? saved.get(selected.path).page : await getPage(selected.path); if (id !== requestId) return; const historyEntry=await readHistoryEntry(selected.path).catch(()=>null); const resumeAt=historyEntry?.scrollTop||0; await recordHistory(selected,{historyTraversal}).catch(()=>{}); const toolbar=document.createElement('div');toolbar.className='reader-article-toolbar';const date=document.createElement('time');date.textContent=selected.date;const email=document.createElement('a');email.className='reader-share-button';email.setAttribute('aria-label','Email article');const direct=new URL(selected.localUrl||sectionUrl(selected),location.origin);if(!selected.localUrl)direct.hash=selected.path;email.href='mailto:?'+new URLSearchParams({subject:shortTitle(selected),body:direct.href});email.innerHTML='<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg>';const selectedIndex=matches.findIndex(post=>post.path===selected.path);toolbar.append(date,saveButton(selected),shareButton(selected),email,navigationControls(matches,selectedIndex));const marker=document.createElement('p');marker.className='note-category-kicker';marker.textContent=selected.category==='editorial'?'Story':selected.category?selected.category[0].toUpperCase()+selected.category.slice(1):'';const seriesMarker=selected.series==='creation'?document.createElement('div'):null;if(seriesMarker){seriesMarker.className='kicker stream-series-kicker';const label=document.createElement('span');label.className='k1';label.textContent='Series';const name=document.createElement('span');name.textContent='How Stream Was Created';seriesMarker.append(label,name);}const h=document.createElement('h1');h.textContent=shortTitle(selected);const meta=articleMeta(selected);const body=document.createElement('div');render(page.content,body);activeBody=body;try{highlights=await readHighlights();decorateSavedHighlights(body,selected);}catch{}content.append(toolbar);if(marker.textContent)content.append(marker);if(seriesMarker)content.append(seriesMarker);content.append(h,meta,body); dialog.querySelector('[data-article-comment]').hidden=false; status.textContent=''; dialog.scrollTop=resumeAt; findInArticle(false); } catch { if (id === requestId) status.textContent='Unable to load the article right now.'; }
  }
  function findInArticle(scroll) {
    content.querySelectorAll('mark[data-reader-match]').forEach(mark => mark.replaceWith(document.createTextNode(mark.textContent)));
    content.normalize();
    matchIndex = -1;
    const query = search.value.trim().toLocaleLowerCase();
    const count = dialog.querySelector('[data-reader-search-count]');
    if (!query) { count.textContent = ''; return; }
    const walker = document.createTreeWalker(content, NodeFilter.SHOW_TEXT), nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let total = 0, first = null;
    for (const node of nodes) {
      const text = node.nodeValue, lower = text.toLocaleLowerCase(); let offset = 0, pos;
      const fragment = document.createDocumentFragment();
      while ((pos = lower.indexOf(query, offset)) !== -1) {
        fragment.append(document.createTextNode(text.slice(offset, pos)));
        const mark = document.createElement('mark'); mark.dataset.readerMatch = ''; mark.textContent = text.slice(pos, pos + query.length); fragment.append(mark); first ||= mark; total++; offset = pos + query.length;
      }
      if (offset) { fragment.append(document.createTextNode(text.slice(offset))); node.replaceWith(fragment); }
    }
    count.textContent = `${total} ${total === 1 ? 'match' : 'matches'} in this article`;
    if (scroll && first) first.classList.add('reader-match-first');
  }
  function syncViewButton() {
    const card=toggle.querySelector('[data-card-icon]'), list=toggle.querySelector('[data-list-icon]'), comment=toggle.querySelector('[data-comment-icon]');
    let active=false,label='Switch to list view',icon=card;
    if(highlightView){active=expandedHighlightComments;label=active?'Collapse all highlight comments':'Expand all highlight comments';icon=active?card:comment;}
    else if(commentView){active=commentOnlyView;label=active?'Show full comment cards':'Show comments only';icon=active?card:comment;}
    else {active=listView;icon=listView?list:card;label=listView?'Switch to article view':'Switch to list view';}
    card.hidden=icon!==card;list.hidden=icon!==list;comment.hidden=icon!==comment;
    toggle.classList.toggle('is-active',active);toggle.setAttribute('aria-pressed',String(active));
    toggle.setAttribute('aria-label',label);toggle.title=label;
  }
  function setView(isList) {
    listView = isList;
    search.value = ''; search.placeholder = isList ? 'Search articles' : 'Search article'; search.setAttribute('aria-label', search.placeholder); dialog.querySelector('[data-reader-search-count]').textContent = '';
    syncViewButton();
  }
  toggle.addEventListener('click', () => {
    if(highlightView){expandedHighlightComments=!expandedHighlightComments;syncViewButton();showLatest(picker.value);return;}
    if(commentView){commentOnlyView=!commentOnlyView;syncViewButton();showLatest(picker.value);return;}
    setView(!listView);showLatest(picker.value);
  });
  function populateBar(page) {
    if (document.querySelector('[data-stream-notes]')) return; // Notes owns its scoped controls.
    const menu = document.querySelector('[data-category-menu]');
    if (menu) { menu.replaceChildren(); const all = document.createElement('a'); all.href='/standards/stream/notes/'; all.textContent='All posts'; menu.append(all); const counts = new Map(); posts.forEach(p => p.tags.forEach(t => counts.set(t,(counts.get(t)||0)+1))); [...counts].sort((a,b)=>b[1]-a[1] || a[0].localeCompare(b[0])).forEach(([tag,count]) => { const a=document.createElement('a');a.href='/standards/stream/notes/?tag='+encodeURIComponent(tag);a.textContent=`${tag} (${count})`;menu.append(a); }); }
  }
  async function loadIndex() { const bundled=JSON.parse(dialog.dataset.posts||'[]'); if(bundled.length){ posts=bundled.filter(p=>p.status==='live').map(p=>({...p,path:p.telegraph_path||p.path,section:p.section||'stream',tags:p.tags||[],localUrl:`${sectionUrl(p)}${p.id||''}/`})); } else { const page=await getPage(dialog.dataset.index); posts=parse(page); } const tags=[...new Set(posts.flatMap(p=>p.tags||[]))].sort((a,b)=>a.localeCompare(b)); const selected=section.value; [...section.options].forEach(option=>{if(option.value)option.disabled=!posts.some(p=>p.section===option.value)});section.value=posts.some(p=>p.section===selected)?selected:'';select.replaceChildren(new Option('Categories','')); tags.forEach(tag=>select.add(new Option(tag,tag))); select.value=''; categoryTags=tags; syncCategory(); }
  async function openReader() {
    dialog.showModal();status.textContent='Loading notes…';
    try{
      saved=new Map((await allSaved()).map(p=>[p.path,p]));await loadIndex();navigationBackStack=(await readNavigationState()).backStack||[];
      const params=new URLSearchParams(location.search),focusId=params.get('reader')==='highlights'?params.get('highlight'):'';
      if(focusId){highlights=await readHighlights();highlightView=true;commentView=false;historyView=false;historyButton.setAttribute('aria-pressed','false');savedView=false;expandedHighlightComments=false;commentOnlyView=false;dialog.querySelector('[data-reader-highlights]').setAttribute('aria-pressed','true');dialog.querySelector('[data-reader-comments]').setAttribute('aria-pressed','false');savedButton.setAttribute('aria-pressed','false');refreshFilters();await showLatest('',focusId);}
      else{refreshFilters();await showLatest();}
    }catch{status.textContent='Unable to load notes right now.';}
  }
  historyButton.addEventListener('click',async()=>{try{history=await readHistory();historyView=!historyView;highlightView=false;commentView=false;expandedHighlightComments=false;commentOnlyView=false;savedView=false;historyButton.setAttribute('aria-pressed',String(historyView));savedButton.setAttribute('aria-pressed','false');dialog.querySelector('[data-reader-highlights]').setAttribute('aria-pressed','false');dialog.querySelector('[data-reader-comments]').setAttribute('aria-pressed','false');if(historyView)setView(true);refreshFilters();showLatest();}catch{status.textContent='Reading history is unavailable in this browser.';}});
  open.addEventListener('click',openReader);
  if(new URLSearchParams(location.search).get('reader')==='highlights')openReader();
  savedButton.addEventListener('click',async()=>{try{saved=new Map((await allSaved()).map(p=>[p.path,p]));highlightView=false;expandedHighlightComments=false;commentOnlyView=false;dialog.querySelector('[data-reader-highlights]').setAttribute('aria-pressed','false');commentView=false;dialog.querySelector('[data-reader-comments]').setAttribute('aria-pressed','false');historyView=false;historyButton.setAttribute('aria-pressed','false');savedView=!savedView;savedButton.setAttribute('aria-pressed',String(savedView));savedButton.setAttribute('aria-label',savedView?'Show all articles':'Show saved articles');refreshFilters();showLatest();}catch{status.textContent='Saved articles are unavailable in this browser.';}});
  dialog.querySelector('[data-share-close]').addEventListener('click',()=>{dialog.querySelector('[data-reader-share]').hidden=true;});
  const settings=dialog.querySelector('[data-reader-settings-panel]');dialog.querySelector('[data-reader-settings]').addEventListener('click',()=>{settings.hidden=false;});dialog.querySelector('[data-reader-settings-close]').addEventListener('click',()=>{settings.hidden=true;});dialog.querySelector('[data-reader-export]').addEventListener('click',async()=>{try{
    const kind=dialog.querySelector('[data-export-content]').value,format=dialog.querySelector('[data-export-format]').value;
    const articles=(kind==='articles'||kind==='all')?await allSaved():[];let marks=(kind==='articles')?[]:await readHighlights();if(kind==='highlights')marks=marks.map(({comment,...rest})=>rest);
    const articleComments=kind==='all'?await readComments():[];
    const rows=[...articleComments.map(c=>({type:'article comment',title:c.post.title,date:c.createdAt,text:c.text,comment:''})),...articles.map(a=>({type:'article',title:a.title,date:a.date,text:JSON.stringify(a.page),comment:''})),...marks.map(h=>({type:'highlight',title:h.post.title,date:h.createdAt,text:h.text,comment:h.comment||''}))];
    let result, mime;if(format==='json'){result=JSON.stringify({version:1,articles,highlights:marks,comments:articleComments},null,2);mime='application/json';}else if(format==='csv'){const esc=v=>'"'+String(v??'').replace(/"/g,'""')+'"';result=[['type','title','date','text','comment'],...rows.map(r=>[r.type,r.title,r.date,r.text,r.comment])].map(r=>r.map(esc).join(',')).join('\r\n');mime='text/csv';}else{result=rows.map(r=>[r.type.toUpperCase(),r.title,r.date,r.text,r.comment?'Comment: '+r.comment:''].filter(Boolean).join('\n')).join('\n\n---\n\n');mime='text/plain';}
    const url=URL.createObjectURL(new Blob([result],{type:mime+';charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='babb-reader.'+format;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }catch{status.textContent='Unable to export saved content.';}});
  dialog.querySelector('[data-reader-highlights]').addEventListener('click',async event=>{const button=event.currentTarget;try{highlights=await readHighlights();highlightView=!highlightView;savedView=false;historyView=false;historyButton.setAttribute('aria-pressed','false');commentView=false;expandedHighlightComments=false;commentOnlyView=false;dialog.querySelector('[data-reader-comments]').setAttribute('aria-pressed','false');savedButton.setAttribute('aria-pressed','false');button.setAttribute('aria-pressed',String(highlightView));refreshFilters();showLatest();}catch{status.textContent='Highlights are unavailable in this browser.';}});
  const commentPanel=dialog.querySelector('[data-article-comment-panel]'), commentText=dialog.querySelector('[data-article-comment-text]');
  dialog.querySelector('[data-article-comment]').addEventListener('click',()=>{if(!activePost)return;commentText.value='';commentText.dataset.quote='';commentText.dataset.highlightId='';dialog.querySelector('[data-article-comment-title]').textContent='Save to Page';commentPanel.hidden=false;commentText.focus();});
  dialog.querySelector('[data-article-comment-close]').addEventListener('click',()=>{commentText.dataset.quote='';commentText.dataset.highlightId='';commentPanel.hidden=true;});
  dialog.querySelector('[data-article-comment-save]').addEventListener('click',async()=>{const value=commentText.value.trim();if(!value||!activePost)return;try{const createdAt=new Date().toISOString(),highlightId=commentText.dataset.highlightId;if(highlightId){const item=(await readHighlights()).find(entry=>entry.id===highlightId);if(!item)throw Error('Highlight missing');item.comments=[...(item.comments||[]),{id:crypto.randomUUID(),text:value,createdAt}];await putHighlight(item);commentText.dataset.highlightId='';}else await putComment({id:crypto.randomUUID(),post:activePost,text:value,quote:commentText.dataset.quote||'',createdAt});commentText.dataset.quote='';commentPanel.hidden=true;status.textContent='Comment saved.';}catch{status.textContent='Could not save comment in this browser.';}});
  dialog.querySelector('[data-reader-comments]').addEventListener('click',async event=>{const button=event.currentTarget;try{comments=await readComments();highlights=await readHighlights();commentView=!commentView;highlightView=false;savedView=false;historyView=false;historyButton.setAttribute('aria-pressed','false');expandedHighlightComments=false;commentOnlyView=false;savedButton.setAttribute('aria-pressed','false');dialog.querySelector('[data-reader-highlights]').setAttribute('aria-pressed','false');button.setAttribute('aria-pressed',String(commentView));refreshFilters();showLatest();}catch{status.textContent='Comments are unavailable in this browser.';}});
  const removeHighlightAction = () => dialog.querySelector('[data-highlight-action]')?.remove();
  const removeSelectionComment = () => dialog.querySelector('[data-reader-selection-comment]')?.remove();
  function showSelectionComment(quote, highlightId, rect) {
    removeSelectionComment();
    const box=document.createElement('section');box.className='reader-selection-comment';box.dataset.readerSelectionComment='';
    const title=document.createElement('strong');title.textContent='Add comment';
    const input=document.createElement('textarea');input.placeholder='Write a comment…';input.setAttribute('aria-label','Add a comment to this selection');
    const actions=document.createElement('div');actions.className='reader-selection-comment-actions';
    const save=document.createElement('button');save.type='button';save.textContent='Add comment';
    const cancel=document.createElement('button');cancel.type='button';cancel.textContent='Cancel';actions.append(save,cancel);box.append(title,input,actions);
    box.style.top=Math.max(5,rect.bottom-dialog.getBoundingClientRect().top+dialog.scrollTop+8)+'px';
    box.style.left=Math.max(8,Math.min(dialog.clientWidth-340,rect.left-dialog.getBoundingClientRect().left))+'px';
    box.addEventListener('mousedown',event=>event.preventDefault());dialog.append(box);
    save.addEventListener('click',async()=>{const text=input.value.trim();if(!text||!activePost)return;try{const createdAt=new Date().toISOString();if(highlightId){const item=(await readHighlights()).find(entry=>entry.id===highlightId);if(!item)throw Error('Highlight missing');item.comments=[...(item.comments||[]),{id:crypto.randomUUID(),text,createdAt}];await putHighlight(item);}else await putComment({id:crypto.randomUUID(),post:activePost,text,quote,createdAt});box.remove();status.textContent='Comment added.';}catch{status.textContent='Could not add comment in this browser.';}});
    cancel.addEventListener('click',()=>box.remove());input.focus();
  }
  document.addEventListener('pointerdown',event=>{if(!event.target.closest?.('[data-highlight-action],[data-reader-selection-comment]'))removeSelectionComment()},true);
  let selectionTimer;
  content.addEventListener('mouseup',()=>{
    clearTimeout(selectionTimer);
    selectionTimer=setTimeout(()=>{
      const selection=window.getSelection(),value=selection.toString().trim();
      const isArticleSelection=activePost&&!listView&&!highlightView&&!commentView&&value&&selection.rangeCount&&content.contains(selection.anchorNode)&&content.contains(selection.focusNode);
      if(!isArticleSelection){removeHighlightAction();return;}
      removeHighlightAction();
      const selectedRange=selection.getRangeAt(0),rect=selectedRange.getBoundingClientRect(),anchorStart=activeBody?articleTextOffset(activeBody,selectedRange.startContainer,selectedRange.startOffset):null;
      const action=document.createElement('div');action.dataset.highlightAction='';action.className='reader-highlight-action';
      const save=document.createElement('button');save.type='button';save.textContent='Add highlight';
      const comment=document.createElement('button');comment.type='button';comment.textContent='Add comment';
      action.style.top=Math.max(5,rect.bottom-dialog.getBoundingClientRect().top+dialog.scrollTop+5)+'px';
      action.style.left=Math.max(8,Math.min(dialog.clientWidth-205,rect.left-dialog.getBoundingClientRect().left))+'px';
      [save,comment].forEach(button=>button.addEventListener('mousedown',event=>event.preventDefault()));
      save.addEventListener('click',async()=>{
        try{const item={id:crypto.randomUUID(),post:activePost,text:value,anchorStart,anchorEnd:Number.isInteger(anchorStart)?anchorStart+value.length:undefined,createdAt:new Date().toISOString(),comments:[]};await putHighlight(item);action.remove();showSelectionComment(value,item.id,rect);}
        catch{save.textContent='Could not save highlight';}
      });
      comment.addEventListener('click',()=>{action.remove();showSelectionComment(value,'',rect);});
      action.append(save,comment);
      dialog.append(action);
      setTimeout(()=>action.remove(),5000);
    },50);
  });
  document.addEventListener('selectionchange',()=>{
    clearTimeout(selectionTimer);
    selectionTimer=setTimeout(()=>{
      const selection=window.getSelection();
      if(!selection||selection.isCollapsed||!selection.toString().trim()||!selection.rangeCount||!content.contains(selection.anchorNode)||!content.contains(selection.focusNode))removeHighlightAction();
    },80);
  });


  let positionSaveTimer;dialog.addEventListener('scroll',()=>{dialog.classList.toggle('reader-scrolled',dialog.scrollTop>45);removeHighlightAction();removeSelectionComment();clearTimeout(positionSaveTimer);if(activePost&&!listView&&!highlightView&&!commentView)positionSaveTimer=setTimeout(()=>saveHistoryPosition(activePost.path,dialog.scrollTop).catch(()=>{}),250);},{passive:true});
  const persistPosition=()=>{if(activePost&&!listView&&!highlightView&&!commentView)saveHistoryPosition(activePost.path,dialog.scrollTop).catch(()=>{});};
  close.addEventListener('click',()=>{persistPosition();dialog.close();});dialog.addEventListener('close',persistPosition); dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();}); select.addEventListener('change',()=>showLatest()); picker.addEventListener('change',()=>showLatest(picker.value)); sort.addEventListener('change',()=>showLatest()); search.addEventListener('input',()=>listView ? showLatest() : findInArticle(false)); section.addEventListener('change',()=>showLatest());
  search.addEventListener('keydown', event => {
    if (event.key !== 'Enter' || listView) return;
    event.preventDefault();
    const matches = [...content.querySelectorAll('mark[data-reader-match]')];
    if (!matches.length) return;
    matchIndex = (matchIndex + (event.shiftKey ? -1 : 1) + matches.length) % matches.length;
    controls.classList.add('reader-controls-searching');
    const target = matches[matchIndex];
    dialog.scrollTo({top: dialog.scrollTop + target.getBoundingClientRect().top - dialog.getBoundingClientRect().top - controls.getBoundingClientRect().height - dialog.querySelector('.reader-head').getBoundingClientRect().height - 14, behavior:'smooth'});
    dialog.querySelector('[data-reader-search-count]').textContent = `${matchIndex + 1} of ${matches.length} matches`;
  });
  const releaseControls = () => controls.classList.remove('reader-controls-searching');
  dialog.addEventListener('wheel', releaseControls, {passive:true});
  dialog.addEventListener('touchmove', releaseControls, {passive:true});
  dialog.addEventListener('pointerdown', event => { if (event.target === dialog) releaseControls(); });
  if (!document.querySelector('[data-stream-notes]')) loadIndex().catch(()=>{const menu=document.querySelector('[data-category-menu]');if(menu)menu.textContent='Categories unavailable.';});
})();
