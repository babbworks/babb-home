(() => {
  if (typeof renderMathInElement === 'function') {
    document.querySelectorAll('.design-body').forEach(body => renderMathInElement(body, {
      delimiters: [{ left: '\\[', right: '\\]', display: true }, { left: '\\(', right: '\\)', display: false }],
      throwOnError: false,
    }));
    // Maths changes section heights, so return to a linked anchor afterwards.
    if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  }
  const contents = document.querySelector('[data-design-contents]');
  if (!contents) return;
  const narrow = matchMedia('(max-width: 900px)');
  const apply = () => { contents.open = !narrow.matches; };
  narrow.addEventListener('change', apply);
  contents.addEventListener('click', event => { if (narrow.matches && event.target.closest('a')) contents.open = false; });
  apply();
})();
