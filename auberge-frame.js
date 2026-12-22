(() => {
  const frame = document.getElementById('giteExperienceFrame');
  if (!frame) return;

  let cleanup = () => {};
  function attach() {
    cleanup();
    const doc = frame.contentDocument;
    const content = doc?.querySelector('main');
    if (!content) return;

    const fit = () => {
      const height = Math.ceil(content.getBoundingClientRect().bottom);
      if (height > 0) frame.style.height = height + 'px';
    };
    const jump = event => {
      const link = event.target.closest('a[href^="#"]');
      const section = link && doc.getElementById(link.getAttribute('href').slice(1));
      if (!section) return;
      event.preventDefault();
      const headerBottom = document.getElementById('siteHeader')?.getBoundingClientRect().bottom ?? 0;
      const top = frame.getBoundingClientRect().top + scrollY + section.getBoundingClientRect().top;
      window.scrollTo({top: top - Math.max(0, headerBottom) - 12, behavior: 'smooth'});
    };

    fit();
    const observer = typeof ResizeObserver === 'function' ? new ResizeObserver(fit) : null;
    observer?.observe(content);
    doc.addEventListener('load', fit, true);
    doc.addEventListener('click', jump);
    window.addEventListener('resize', fit);
    doc.fonts?.ready.then(fit);
    cleanup = () => {
      observer?.disconnect();
      doc.removeEventListener('load', fit, true);
      doc.removeEventListener('click', jump);
      window.removeEventListener('resize', fit);
    };
  }

  frame.addEventListener('load', attach);
  if (frame.contentDocument?.readyState === 'complete') attach();
})();
