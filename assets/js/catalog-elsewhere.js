(() => {
  const safeUrl = value => {
    try {
      const url = new URL(value);
      return url.protocol === 'https:' ? url.href : '';
    } catch { return ''; }
  };
  const appendLink = (panel, label, href, className = '') => {
    const url = safeUrl(href);
    if (!url || !label) return false;
    const link = document.createElement('a');
    if (className) link.className = className;
    link.href = url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = label;
    panel.append(link);
    return true;
  };
  const social = (panel, platform, rawHandle) => {
    const handle = (rawHandle || '').trim().replace(/^@+/, '').replace(/^https:\/\/(?:www\.)?(?:x\.com|twitter\.com|instagram\.com)\//i, '').replace(/\/+$/, '');
    if (!handle || /[^A-Za-z0-9._]/.test(handle)) return false;
    const host = platform === 'x' ? 'https://x.com/' : 'https://www.instagram.com/';
    const link = document.createElement('a');
    link.className = 'stream-nav-social'; link.href = host + encodeURIComponent(handle);
    link.target = '_blank'; link.rel = 'noopener noreferrer'; link.setAttribute('aria-label', `${platform === 'x' ? 'X' : 'Instagram'}: ${handle}`);
    const icon = document.createElement('span'); icon.className = `stream-nav-social-icon stream-nav-social-icon-${platform}`; icon.setAttribute('aria-hidden', 'true');
    icon.innerHTML = platform === 'x'
      ? '<svg viewBox="0 0 24 24"><path d="M18.9 2h3.3L15 10.2 23.5 22H17l-5.1-6.7L6.1 22H2.8l7.7-8.8L2.3 2H9l4.6 6.1L18.9 2Zm-1.1 18h1.8L8.1 3.9H6.2L17.8 20Z"/></svg>'
      : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.6" cy="6.8" r=".9" fill="currentColor" stroke="none"/></svg>';
    const text = document.createElement('span'); text.textContent = handle;
    link.append(icon, text); panel.append(link); return true;
  };

  document.querySelectorAll('[data-elsewhere]').forEach(menu => {
    const panel = menu.querySelector('[data-elsewhere-menu]');
    if (!panel) return;
    const closeMenu = () => { menu.open = false; };
    document.addEventListener('click', event => { if (!menu.contains(event.target)) closeMenu(); });
    document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });
    window.addEventListener('scroll', closeMenu, { passive: true });
    panel.replaceChildren();
    const links = [];
    const repo = safeUrl(menu.dataset.repo);
    if (repo && /(^|\.)github\.com$/.test(new URL(repo).hostname)) links.push(appendLink(panel, 'README', repo));
    if (menu.dataset.website && menu.dataset.website !== menu.dataset.repo) links.push(appendLink(panel, 'Website', menu.dataset.website));
    links.push(social(panel, 'x', menu.dataset.x));
    links.push(social(panel, 'instagram', menu.dataset.instagram));

    const parseExtras = value => {
      try { const parsed = JSON.parse(value || '[]'); return Array.isArray(parsed) ? parsed : []; }
      catch { return []; }
    };
    const extras = [...parseExtras(menu.dataset.commonExtras), ...parseExtras(menu.dataset.extras)];
    const validExtras = extras.filter(item => item && typeof item === 'object' && safeUrl(item.url));
    if (validExtras.length) {
      const divider = document.createElement('hr'); divider.className = 'stream-nav-panel-divider'; panel.append(divider);
      validExtras.forEach(item => appendLink(panel, typeof item.label === 'string' && item.label.trim() ? item.label.trim() : 'Link', item.url, `stream-nav-extra${item.kind ? ` stream-nav-extra-${item.kind}` : ''}`));
    }
    menu.classList.toggle('is-empty', !links.some(Boolean) && !validExtras.length);
    if (menu.classList.contains('is-empty')) {
      const empty = document.createElement('span'); empty.textContent = 'No external links configured.'; panel.append(empty);
    }
    try {
      if (!localStorage.getItem('babb-elsewhere-intro-seen')) {
        menu.open = true;
        localStorage.setItem('babb-elsewhere-intro-seen', '1');
      }
    } catch {}
  });
})();
