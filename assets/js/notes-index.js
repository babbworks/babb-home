(() => {
  const filter = document.querySelector("#notes-product-filter");
  if (!filter) return;

  const items = [...document.querySelectorAll("[data-note-product]")];
  const blocks = [...document.querySelectorAll("[data-notes-type]")];
  const status = document.querySelector("[data-notes-filter-status]");
  const params = new URLSearchParams(location.search);
  const requested = params.get("product") || params.get("subject") || "";
  if ([...filter.options].some((option) => option.value === requested)) filter.value = requested;

  const apply = () => {
    const active = filter.value;
    let visible = 0;
    for (const item of items) {
      const show = !active || item.dataset.noteProduct === active;
      item.hidden = !show;
      if (show) visible += 1;
    }
    for (const block of blocks) {
      block.hidden = !block.querySelector("[data-note-product]:not([hidden])");
    }
    const label = filter.selectedOptions[0]?.textContent || "All subjects";
    status.textContent = active ? `${visible} notes for ${label}` : `${visible} notes`;
    const url = new URL(location.href);
    if (active) url.searchParams.set("product", active);
    else { url.searchParams.delete("product"); url.searchParams.delete("subject"); }
    history.replaceState(null, "", url);
  };

  filter.addEventListener("change", apply);
  apply();
})();
