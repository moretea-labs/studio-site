(function () {
  var hdr = document.querySelector('.fg-header');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 12); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  // Hero install command tabs
  var cliTabs = document.querySelectorAll('[data-cli-tab]');
  var cliCode = document.querySelector('[data-cli-code]');
  var cliCopyBtn = document.querySelector('[data-cli-copy]');
  if (cliTabs.length && cliCode && cliCopyBtn) {
    cliTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        cliTabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); });
        tab.setAttribute('aria-selected', 'true');
        var cmd = tab.getAttribute('data-cli-cmd') || '';
        cliCode.textContent = cmd;
        cliCopyBtn.setAttribute('data-copy', cmd);
      });
    });
  }

  // Copy buttons
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var val = btn.getAttribute('data-copy') || '';
      var done = btn.getAttribute('data-copied-label') || 'Copied';
      var orig = btn.getAttribute('data-orig-label') || btn.textContent;
      btn.setAttribute('data-orig-label', orig);
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(val).then(function () {
          btn.textContent = done;
          setTimeout(function () { btn.textContent = orig; }, 1800);
        });
      }
    });
  });

  // Interactive Boundary Simulator
  var simBtns = document.querySelectorAll('[data-sim-btn]');
  var simPrompt = document.querySelector('[data-sim-prompt]');
  var simCap = document.querySelector('[data-sim-cap]');
  var simScope = document.querySelector('[data-sim-scope]');
  var simVerdict = document.querySelector('[data-sim-verdict]');
  var simTrace = document.querySelector('[data-sim-trace]');
  if (simBtns.length && simPrompt && simTrace) {
    var renderSim = function (btn) {
      simBtns.forEach(function (b) { b.setAttribute('aria-selected', 'false'); });
      btn.setAttribute('aria-selected', 'true');
      simPrompt.textContent = btn.getAttribute('data-sim-prompt-val') || '';
      if (simCap) simCap.textContent = btn.getAttribute('data-sim-cap-val') || '';
      if (simScope) simScope.textContent = btn.getAttribute('data-sim-scope-val') || '';
      if (simVerdict) {
        simVerdict.textContent = btn.getAttribute('data-sim-verdict-val') || '';
        simVerdict.className = 'fg-sim-badge ' + (btn.getAttribute('data-sim-verdict-cls') || '');
      }
      try {
        var rows = JSON.parse(btn.getAttribute('data-sim-trace-val') || '[]');
        simTrace.innerHTML = '';
        rows.forEach(function (r) {
          var li = document.createElement('li');
          var ts = document.createElement('span');
          ts.className = 't-ts';
          ts.textContent = r[0];
          var msg = document.createElement('span');
          msg.className = r[2] || '';
          msg.textContent = r[1];
          li.appendChild(ts);
          li.appendChild(msg);
          simTrace.appendChild(li);
        });
      } catch (e) {}
    };
    simBtns.forEach(function (btn) {
      btn.addEventListener('click', function () { renderSim(btn); });
    });
  }

  // Real screens switcher
  var screenTabs = document.querySelectorAll('[data-screen-tab]');
  var screenImg = document.querySelector('[data-screen-img]');
  var screenTitle = document.querySelector('[data-screen-title]');
  var screenZoomTrigger = document.querySelector('[data-screen-zoom]');
  if (screenTabs.length && screenImg) {
    screenTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        if (tab.getAttribute('aria-selected') === 'true') return;
        screenTabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); });
        tab.setAttribute('aria-selected', 'true');
        var src = tab.getAttribute('data-src');
        var alt = tab.getAttribute('data-alt') || '';
        var barTitle = tab.getAttribute('data-bar') || '';
        screenImg.classList.add('is-switching');
        setTimeout(function () {
          screenImg.src = src;
          screenImg.alt = alt;
          if (screenTitle) screenTitle.textContent = barTitle;
          if (screenZoomTrigger) {
            screenZoomTrigger.setAttribute('data-zoom-src', src);
            screenZoomTrigger.setAttribute('data-zoom-alt', alt);
          }
          screenImg.classList.remove('is-switching');
        }, 140);
      });
    });
  }

  // Lightbox
  var lb = document.getElementById('fg-lightbox');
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
    var closeBtn = document.querySelector('[data-lb-close]');
    if (closeBtn) closeBtn.addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
  }
})();
