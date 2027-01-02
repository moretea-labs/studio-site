/* Moretea Lab — Lightweight zero-cookie Vercel Web Analytics + CTA click tracker */
(function () {
  window.va = window.va || function () {
    (window.vaq = window.vaq || []).push(arguments);
  };
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var path = window.location.pathname || '/';
    if (href.indexOf('apps.apple.com') !== -1) {
      window.va('event', { name: 'appstore_click', path: path, href: href });
    } else if (href.indexOf('shinkokusnap.moretea-lab.tech') !== -1) {
      window.va('event', { name: 'webapp_click', path: path, href: href });
    } else if ((path === '/' || path === '/en/' || path === '/en') && (href.indexOf('/leafspan') !== -1 || href.indexOf('/tempovela') !== -1 || href.indexOf('/avela') !== -1 || href.indexOf('/shenbaobao') !== -1 || href.indexOf('/tinymoments') !== -1 || href.indexOf('/forge') !== -1 || href.indexOf('/shinkokusnap') !== -1)) {
      window.va('event', { name: 'product_card_click', path: path, target: href });
    }
  }, { passive: true });
})();
