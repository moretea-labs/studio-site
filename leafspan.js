(function () {
  var hdr = document.querySelector('.ls-header');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 12); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  var reveals = document.querySelectorAll('.ls-reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('is-visible');
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -24px 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  // Interactive Mac Workbench Mode Switcher
  var wbImg = document.querySelector('[data-wb-img]');
  var wbStage = document.querySelector('[data-wb-stage]');
  var wbTitle = document.querySelector('[data-wb-title]');
  var wbDesc = document.querySelector('[data-wb-desc]');
  var wbTabs = Array.prototype.slice.call(document.querySelectorAll('.ls-wb-tab'));
  if (wbImg && wbTabs.length) {
    wbTabs.forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (btn.getAttribute('aria-selected') === 'true') return;
        wbTabs.forEach(function (b) { b.setAttribute('aria-selected', 'false'); });
        btn.setAttribute('aria-selected', 'true');
        var nextSrc = btn.getAttribute('data-src');
        var nextAlt = btn.getAttribute('data-alt') || '';
        var nextW = btn.getAttribute('data-w');
        var nextH = btn.getAttribute('data-h');
        var nextTitle = btn.getAttribute('data-title') || '';
        var nextDesc = btn.getAttribute('data-desc') || '';
        wbImg.classList.add('is-switching');
        setTimeout(function () {
          wbImg.src = nextSrc;
          wbImg.alt = nextAlt;
          if (nextW) wbImg.width = Number(nextW);
          if (nextH) wbImg.height = Number(nextH);
          if (wbStage) {
            wbStage.setAttribute('data-zoom-src', nextSrc);
            wbStage.setAttribute('data-zoom-alt', nextAlt);
          }
          if (wbTitle) wbTitle.textContent = nextTitle;
          if (wbDesc) wbDesc.textContent = nextDesc;
          wbImg.classList.remove('is-switching');
        }, 140);
      });
      btn.addEventListener('keydown', function (ev) {
        var idx = wbTabs.indexOf(btn);
        var next = -1;
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') next = (idx + 1) % wbTabs.length;
        if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') next = (idx - 1 + wbTabs.length) % wbTabs.length;
        if (next >= 0) {
          ev.preventDefault();
          wbTabs[next].focus();
          wbTabs[next].click();
        }
      });
    });
  }

  // Interactive 3-Pane Live Citation Desk (PDF Highlight <-> Markdown Cite <-> Mind Map)
  var citeBtns = Array.prototype.slice.call(document.querySelectorAll('[data-cite-id]'));
  if (citeBtns.length) {
    var setCite = function (id) {
      document.querySelectorAll('[data-cite-id]').forEach(function (el) {
        var active = el.getAttribute('data-cite-id') === id;
        el.classList.toggle('is-active', active);
        if (el.tagName === 'BUTTON') el.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      document.querySelectorAll('[data-cite-target]').forEach(function (el) {
        el.classList.toggle('is-active', el.getAttribute('data-cite-target') === id);
      });
    };
    citeBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        setCite(btn.getAttribute('data-cite-id'));
      });
    });
  }

  // Screenshot Lightbox Modal
  var lb = document.getElementById('ls-lightbox');
  var lbImg = document.querySelector('[data-lb-img]');
  var lbCap = document.querySelector('[data-lb-cap]');
  if (lb && lbImg) {
    document.addEventListener('click', function (e) {
      var trigger = e.target.closest('[data-zoom-src]');
      if (!trigger) return;
      var src = trigger.getAttribute('data-zoom-src');
      var alt = trigger.getAttribute('data-zoom-alt') || '';
      if (!src) return;
      lbImg.src = src;
      lbImg.alt = alt;
      if (lbCap) lbCap.textContent = alt;
      if (lb.showModal) lb.showModal();
    });
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.closest('[data-dialog-close]')) lb.close();
    });
  }

  // QR Enlarge Modal
  var qrDialog = document.getElementById('ls-qr-dialog');
  if (qrDialog) {
    document.addEventListener('click', function (e) {
      if (e.target.closest('[data-qr-open]')) {
        if (qrDialog.showModal) qrDialog.showModal();
      }
    });
    qrDialog.addEventListener('click', function (e) {
      if (e.target === qrDialog || e.target.closest('[data-dialog-close]')) qrDialog.close();
    });
  }
})();
