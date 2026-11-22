(() => {
  const home = '/';
  const pages = [
    ['Product', [['Overview','index.html'],['How it works','how-it-works.html'],['Record philosophy','philosophy.html'],['Privacy model','privacy.html'],['Web app','webapp/index.html']]],
    ['Standard', [['Normative standard','standard.html'],['Architecture','architecture.html'],['Codec and transport','codec.html'],['Profiles and extensions','extensions.html']]],
    ['Ecosystem', [['Implementations','implementations.html'],['Ecosystem map','ecosystem.html'],['Contribute','contribute.html'],['Technical library','library.html']]]
  ];
  const linkGroups = pages.map(([group, items]) => `<div class="babb-sidebar-group"><p>${group}</p>${items.map(([label, href]) => `<a href="${href}">${label}</a>`).join('')}</div>`).join('');
  const nav = document.querySelector('[data-babb-nav]');
  if (nav) nav.innerHTML = `<div class="babb-global-nav"><a class="babb-wordmark" href="${home}#top" aria-label="Babb home">babb<span>.</span></a><span class="babb-tagline">Tools for the frontier.</span><nav aria-label="Babb site navigation"><a href="${home}#heavymap">HeavyMap</a><a href="${home}#assemble">Assemble</a><a href="/documentation/">Documentation</a><a href="${home}#work">Our work</a></nav></div>`;

  const sidebar = document.querySelector('[data-wp-sidebar]');
  const main = document.querySelector('.wp-main');
  if (sidebar && main) {
    const toc = [...main.querySelectorAll(':scope > section[id]')].map(section => {
      const title = section.dataset.nav || section.querySelector('h2,h1')?.textContent.trim() || section.id;
      return `<li><a href="#${section.id}">${title}</a></li>`;
    }).join('');
    sidebar.innerHTML = `<div class="babb-sidebar-heading" data-next-page="${document.body.dataset.nextPage || 'index.html'}" data-next-label="${document.body.dataset.nextLabel || 'Workpads overview'}"><details class="babb-sidebar-menu"><summary><span class="babb-sidebar-title">Workpads</span><span class="babb-sidebar-version">Product &amp; open standard</span></summary><div class="babb-sidebar-panel">${linkGroups}</div></details><a class="babb-next-section" href="#${main.querySelector('section[id]')?.id || 'top'}" aria-label="Next section">→</a></div><p class="toc-label">Page contents</p><ul class="toc">${toc}</ul>`;
  }

  const footer = document.querySelector('[data-babb-footer]');
  if (footer) footer.innerHTML = `<footer class="babb-photo-footer" aria-label="Babb footer with Hamilton steel mill landscape"><img src="assets/mktgspace-steel-mill-hamilton.webp" alt="Hamilton steel mill beneath a wide open sky"><div class="babb-footer-content"><div class="babb-footer-main"><div><a class="babb-footer-mark" href="${home}#top">babb<span>.</span></a><p>Tools for the frontier.<br>Business tools, protocols, and standards for industrial economies.</p></div><div class="babb-footer-links"><section><h2>Company</h2><a href="${home}#heavymap">HeavyMap</a><a href="${home}#assemble">Assemble</a><a href="/documentation/">Documentation</a></section><section><h2>Workpads</h2><a href="index.html">Overview</a><a href="standard.html">Standard</a><a href="implementations.html">Implementations</a></section><section><h2>Foundations</h2><a href="/basics/">BASICS</a><a href="${home}#work">Babb catalogue</a></section></div></div><div class="babb-footer-bottom"><span>© Babb Works · Tools for the frontier.</span><span>Hamilton, Ontario · Working everywhere</span></div></div></footer>`;
})();
