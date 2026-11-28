/* Repository browsing adapted from Telepatch, copyright 2026 Babb Works, MIT. */
(() => {
  const root = document.querySelector('[data-repository]'); if (!root) return;
  const repo = root.dataset.repository, status = root.querySelector('.repo-status'), form = root.querySelector('.repo-auth'), input = root.querySelector('#repo-token'), browser = root.querySelector('.repo-browser'), list = root.querySelector('[data-repo-list]'), file = root.querySelector('[data-repo-file]'), pathEl = root.querySelector('[data-repo-path]'), back = root.querySelector('[data-repo-back]');
  const key = 'babb:stream-repo-token'; let token = ''; try { token = sessionStorage.getItem(key) || ''; } catch {}
  let tree = [], branch = '', current = '';
  async function request(url) {
    const headers = { Accept:'application/vnd.github+json' }; if (token) headers.Authorization = `Bearer ${token}`;
    const response = await fetch(url, {headers});
    if (!response.ok) { if (response.status === 401 || response.status === 404) throw Error('This repository is private or the token cannot access it.'); if (response.status === 403 || response.status === 429) throw Error('GitHub denied the request or its rate limit was reached.'); throw Error(`GitHub returned ${response.status}.`); }
    return response.json();
  }
  function directory(path) {
    current = path; file.hidden = true; list.hidden = false; list.replaceChildren(); pathEl.textContent = path || repo; back.hidden = !path;
    const prefix = path ? path + '/' : '';
    tree.filter(item => item.path.startsWith(prefix) && !item.path.slice(prefix.length).includes('/')).sort((a,b) => (a.type === b.type ? a.path.localeCompare(b.path) : a.type === 'tree' ? -1 : 1)).forEach(item => {
      const li = document.createElement('li'), button = document.createElement('button'); button.type = 'button'; button.textContent = (item.type === 'tree' ? '▸ ' : '') + item.path.slice(prefix.length); button.onclick = () => item.type === 'tree' ? directory(item.path) : openFile(item); li.append(button); list.append(li);
    });
    if (!list.children.length) { const li = document.createElement('li'); li.textContent = 'This folder is empty.'; list.append(li); }
  }
  async function openFile(item) {
    if (item.size > 400 * 1024) { status.textContent = 'This file is too large to display here. Open it on GitHub.'; return; }
    status.textContent = 'Loading file…';
    try {
      const response = await request(`https://api.github.com/repos/${repo}/contents/${item.path.split('/').map(encodeURIComponent).join('/')}?ref=${encodeURIComponent(branch)}`);
      if (response.encoding !== 'base64' || !response.content) throw Error('This file cannot be displayed as text.');
      const bytes = Uint8Array.from(atob(response.content.replace(/\s/g,'')), c => c.charCodeAt(0));
      const text = new TextDecoder('utf-8',{fatal:true}).decode(bytes); if (text.includes('\0')) throw Error('This file is binary. Open it on GitHub.');
      current = item.path; pathEl.textContent = item.path; back.hidden = false; list.hidden = true; file.hidden = false; file.replaceChildren();
      const pre = document.createElement('pre'); pre.textContent = text; file.append(pre); status.textContent = '';
    } catch (error) { status.textContent = error.message; }
  }
  async function load() {
    status.textContent = 'Connecting to GitHub…';
    try {
      const meta = await request(`https://api.github.com/repos/${repo}`); branch = meta.default_branch;
      const result = await request(`https://api.github.com/repos/${repo}/git/trees/${encodeURIComponent(branch)}?recursive=1`);
      if (result.truncated) throw Error('This repository is too large for this viewer. Open it on GitHub.');
      tree = result.tree; status.textContent = ''; form.hidden = true; browser.hidden = false; directory('');
    } catch (error) { status.textContent = error.message; form.hidden = false; browser.hidden = true; }
  }
  form.addEventListener('submit', event => { event.preventDefault(); token = input.value.trim(); input.value = ''; try { sessionStorage.setItem(key, token); } catch {} load(); });
  back.addEventListener('click', () => directory(current.split('/').slice(0,-1).join('/')));
  root.querySelector('[data-repo-forget]').addEventListener('click', () => { token = ''; try { sessionStorage.removeItem(key); } catch {} tree = []; browser.hidden = true; form.hidden = false; status.textContent = 'Token removed from this tab.'; });
  load();
})();
