(() => {
  const input = document.querySelector('[data-labs-search]');
  const cards = [...document.querySelectorAll('[data-lab-card]')];
  const groups = [...document.querySelectorAll('[data-labs-collection]')];
  const count = document.querySelector('[data-labs-count]');
  const empty = document.querySelector('[data-labs-empty]');
  if (!input) return;
  const update = () => {
    const query = input.value.trim().toLocaleLowerCase();
    let visible = 0;
    for (const card of cards) {
      const show = card.dataset.search.toLocaleLowerCase().includes(query);
      card.hidden = !show;
      if (show) visible += 1;
    }
    for (const group of groups) {
      group.hidden = !group.querySelector('[data-lab-card]:not([hidden])');
    }
    if (count) count.textContent = `${visible} Lab${visible === 1 ? '' : 's'}`;
    if (empty) empty.hidden = visible !== 0;
  };
  input.addEventListener('input', update);
  update();
})();
