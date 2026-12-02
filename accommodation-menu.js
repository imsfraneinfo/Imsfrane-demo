(function () {
  function init() {
    const button = document.getElementById('atnavAccommodation');
    const list = document.getElementById('atnavAccommodationList');
    if (!button || !list) return;
    const language = document.documentElement.lang.slice(0, 2);
    const offer = list.querySelector('a[href]');
    const selector = new URL(offer.href);
    selector.pathname = selector.pathname.replace(/\/(?:fr|en|es|ar)\/[^/]+\/?$/, '/' + language + '/hebergements/');
    selector.search = '';
    selector.hash = '';
    const link = document.createElement('a');
    link.className = 'atnav-item';
    link.href = selector.href;
    for (const child of button.children) {
      if (!child.classList.contains('atnav-chevron')) link.append(child.cloneNode(true));
    }
    button.parentElement.replaceWith(link);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
