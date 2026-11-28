(() => {
  const links = document.querySelectorAll('a[data-zoom]');
  if (!links.length || typeof HTMLDialogElement !== 'function') return;
  const dialog = document.createElement('dialog');
  dialog.className = 'zoom-dialog';
  const close = document.createElement('button');
  close.type = 'button'; close.className = 'zoom-close'; close.textContent = 'Close';
  const image = document.createElement('img');
  dialog.append(close, image);
  document.body.append(dialog);
  links.forEach(link => link.addEventListener('click', event => {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const source = link.querySelector('img');
    image.src = link.href;
    image.alt = source ? source.alt : '';
    dialog.setAttribute('aria-label', link.getAttribute('aria-label') || image.alt);
    dialog.showModal();
  }));
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
})();
