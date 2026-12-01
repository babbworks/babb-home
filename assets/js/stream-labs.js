/* STREAM Lab pages: exhibit tabs, and side lists that start closed on phones.
   An exhibit's page is only loaded when its tab is first shown, and stays
   loaded, so edits typed into it survive switching tabs. */
(() => {
  // On narrow screens the Lab tabs scroll sideways: keep the current one in view.
  const current = document.querySelector('.lab-tabs [aria-current="page"]');
  if (current) {
    const bar = current.parentElement;
    const past = current.getBoundingClientRect().right - bar.getBoundingClientRect().right;
    if (past > 0) bar.scrollLeft += past + 16;
  }
  if (matchMedia('(max-width: 860px)').matches) {
    document.querySelectorAll('details.lab-side').forEach(side => { side.open = false; });
  }
  const root = document.querySelector('[data-lab-exhibits]');
  if (!root) return;

  const lists = Array.from(root.querySelectorAll('[role="tablist"]'));
  const buttons = list => Array.from(list.querySelectorAll('[role="tab"]'));
  const target = button => document.getElementById(button.getAttribute('aria-controls'));
  const find = id => root.querySelector(`[role="tab"][data-tab="${CSS.escape(id)}"]`);

  const loadVisible = () => {
    root.querySelectorAll('iframe[data-src]:not([src])').forEach(frame => {
      if (!frame.closest('[hidden]')) frame.src = frame.dataset.src;
    });
  };

  const select = button => {
    buttons(button.closest('[role="tablist"]')).forEach(other => {
      const chosen = other === button;
      other.setAttribute('aria-selected', String(chosen));
      other.tabIndex = chosen ? 0 : -1;
      target(other).hidden = !chosen;
    });
  };

  // "#exhibit" shows an exhibit; "#exhibit--2" shows its second file.
  const showHash = () => {
    const button = find(decodeURIComponent(location.hash.slice(1)));
    if (!button) return;
    const panel = button.closest('.lab-panel');
    if (panel) select(find(panel.id.replace(/^panel-/, '')));
    select(button);
    loadVisible();
  };

  const choose = button => {
    select(button);
    loadVisible();
    history.replaceState(null, '', '#' + button.dataset.tab);
  };

  lists.forEach(list => {
    select(buttons(list)[0]);
    list.addEventListener('click', event => {
      const button = event.target.closest('[role="tab"]');
      if (button) choose(button);
    });
    list.addEventListener('keydown', event => {
      const all = buttons(list);
      const at = all.indexOf(event.target);
      const to = { ArrowDown: at + 1, ArrowRight: at + 1, ArrowUp: at - 1, ArrowLeft: at - 1,
        Home: 0, End: all.length - 1 }[event.key];
      if (at < 0 || to === undefined) return;
      event.preventDefault();
      const next = all[(to + all.length) % all.length];
      next.focus();
      next.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      choose(next);
    });
  });
  root.querySelectorAll('.lab-files [role="tab"]').forEach(button => {
    target(button).setAttribute('role', 'tabpanel');
  });
  root.classList.add('is-ready');
  window.addEventListener('hashchange', showHash);
  showHash();
  loadVisible();
})();
