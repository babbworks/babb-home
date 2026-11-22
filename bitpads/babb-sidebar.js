(() => {
  const globalNav = document.querySelector('.babb-global-nav nav');
  if (globalNav && !globalNav.querySelector('a[href="/documentation/"]')) {
    const documentationLink = document.createElement('a');
    documentationLink.href = '/documentation/';
    documentationLink.textContent = 'Documentation';
    globalNav.insertBefore(documentationLink, globalNav.querySelector('a[href="/#work"]'));
  }

  const sidebar = document.querySelector('.sidebar');
  const advance = sidebar?.querySelector('.babb-next-section');
  const links = [...(sidebar?.querySelectorAll('.toc a[href^="#"]') ?? [])];
  const heading = sidebar?.querySelector('.babb-sidebar-heading');
  if (!advance || links.length === 0 || !heading) return;

  const nextPage = heading.dataset.nextPage;
  const pageNames = {
    'index.html': 'BitPads overview',
    'overview.html': 'Protocol architecture',
    'bitpads-v2.html': 'BitPads v2.0',
    'bitledger.html': 'BitLedger v3.0',
    'universal-domain.html': 'Universal Domain',
    'compound-mode.html': 'Compound Mode',
    'enhancement-grammar.html': 'Enhancement grammar',
    'enhancement-commands.html': 'Commands and context',
    'enhancement-telegraph-1.html': 'Telegraph emulation I',
    'enhancement-telegraph-2.html': 'Telegraph emulation II',
    'enhancement-nesting.html': 'Nesting and overhead',
    'engineering.html': 'Engineering applications',
    'guide.html': 'Implementation guide',
    'cli.html': 'CLI tools',
    'reference.html': 'Reference'
  };

  function currentSectionIndex() {
    let activeIndex = 0;
    links.forEach((link, index) => {
      const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
      if (target && target.getBoundingClientRect().top <= 140) activeIndex = index;
    });
    return activeIndex;
  }

  function updateAdvanceTarget() {
    const nextIndex = currentSectionIndex() + 1;
    if (nextIndex < links.length) {
      advance.href = links[nextIndex].getAttribute('href');
      advance.setAttribute('aria-label', `Next section: ${links[nextIndex].textContent.trim()}`);
      advance.title = `Next section: ${links[nextIndex].textContent.trim()}`;
      return;
    }
    advance.href = nextPage;
    const nextLabel = heading.dataset.nextLabel ?? pageNames[nextPage] ?? nextPage;
    advance.setAttribute('aria-label', `Next page: ${nextLabel}`);
    advance.title = `Next page: ${nextLabel}`;
  }

  updateAdvanceTarget();
  window.addEventListener('scroll', updateAdvanceTarget, { passive: true });
  window.addEventListener('resize', updateAdvanceTarget);
})();
