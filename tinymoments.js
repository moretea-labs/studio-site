/* Tiny Moments — Interactive Keepsake Countdown Desk, 4-Screen Switcher & Lightbox */
(function () {
  var hdr = document.querySelector('.tm-header');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 12); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-visible'); io.unobserve(e.target); }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -24px 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  /* 4-screen iPhone switcher */
  var stageImg = document.querySelector('[data-tm-stage-img]');
  var tabBtns = document.querySelectorAll('[data-tm-tab]');
  if (stageImg && tabBtns.length) {
    tabBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (btn.getAttribute('aria-selected') === 'true') return;
        tabBtns.forEach(function (b) { b.setAttribute('aria-selected', 'false'); });
        btn.setAttribute('aria-selected', 'true');
        var nextSrc = btn.getAttribute('data-src');
        var nextAlt = btn.getAttribute('data-alt') || '';
        stageImg.classList.add('is-switching');
        setTimeout(function () {
          stageImg.src = nextSrc;
          stageImg.alt = nextAlt;
          stageImg.setAttribute('data-zoom-src', nextSrc);
          stageImg.setAttribute('data-zoom-alt', nextAlt);
          stageImg.classList.remove('is-switching');
        }, 150);
      });
    });
  }

  /* Interactive Keepsake Countdown & Reminder Preview Desk */
  var desk = document.getElementById('tm-desk');
  if (desk) {
    var lang = desk.getAttribute('data-lang') || 'zh';
    var isZh = lang === 'zh';
    var presets = isZh ? {
      mom: { title: '妈妈农历生日', lunar: '农历腊月廿二', daysOffset: 18, mode: 'lunar', past: false },
      anniv: { title: '结婚纪念日', lunar: '公历 5 月 20 日', daysOffset: 138, mode: 'solar', past: false },
      met: { title: '在一起的天数', lunar: '已同行', daysOffset: 642, mode: 'solar', past: true },
      dragon: { title: '端午节回家', lunar: '农历五月初五', daysOffset: 158, mode: 'lunar', past: false }
    } : {
      mom: { title: "Mom's Lunar Birthday", lunar: 'Lunar 12th mo, 22nd', daysOffset: 18, mode: 'lunar', past: false },
      anniv: { title: 'Wedding Anniversary', lunar: 'May 20 (Solar)', daysOffset: 138, mode: 'solar', past: false },
      met: { title: 'Days Together', lunar: 'Elapsed milestone', daysOffset: 642, mode: 'solar', past: true },
      dragon: { title: 'Dragon Boat Festival', lunar: 'Lunar 5th mo, 5th', daysOffset: 158, mode: 'lunar', past: false }
    };

    var state = { key: 'mom', mode: 'lunar', lead: 7, customTitle: '' };
    var wBadge = desk.querySelector('[data-tm-w-badge]');
    var wDate = desk.querySelector('[data-tm-w-date]');
    var wTitle = desk.querySelector('[data-tm-w-title]');
    var wNum = desk.querySelector('[data-tm-w-num]');
    var wUnit = desk.querySelector('[data-tm-w-unit]');
    var wSub = desk.querySelector('[data-tm-w-sub]');
    var wRem = desk.querySelector('[data-tm-w-rem]');
    var titleInput = desk.querySelector('[data-tm-title-input]');

    function formatDate(d) {
      var y = d.getFullYear();
      var m = String(d.getMonth() + 1).padStart(2, '0');
      var day = String(d.getDate()).padStart(2, '0');
      return y + '-' + m + '-' + day;
    }

    function render() {
      var p = presets[state.key] || presets.mom;
      var target = new Date();
      target.setHours(0, 0, 0, 0);
      if (p.past) {
        target.setDate(target.getDate() - p.daysOffset);
      } else {
        target.setDate(target.getDate() + p.daysOffset);
      }

      var displayTitle = state.customTitle.trim() || p.title;
      if (wTitle) wTitle.textContent = displayTitle;
      if (wNum) wNum.textContent = String(p.daysOffset);

      if (isZh) {
        if (wBadge) {
          wBadge.textContent = p.past ? '已过去' : (state.mode === 'lunar' ? '农历自动换算' : '公历倒数');
          wBadge.classList.toggle('is-sage', p.past || state.mode === 'solar');
        }
        if (wUnit) wUnit.textContent = p.past ? '天' : '天后';
        if (wDate) wDate.textContent = formatDate(target);
        if (wSub) {
          wSub.textContent = p.past
            ? '起始于 ' + formatDate(target) + ' · 桌面小组件实时显示累计天数'
            : (state.mode === 'lunar'
              ? p.lunar + ' → 今年对应公历 ' + formatDate(target) + '，无需手动查万年历'
              : '目标公历 ' + formatDate(target) + ' · 支持按年循环与闰月规则');
        }
        if (wRem) {
          if (p.past) {
            wRem.innerHTML = '<strong>纪念日提醒</strong><span>将于整 700 天 / 周年节点轻声提醒</span>';
          } else {
            var remText = state.lead === 0 ? '当天 09:00 提醒' : ('提前 ' + state.lead + ' 天 09:00 提醒');
            wRem.innerHTML = '<strong>已开启本地提醒</strong><span>' + remText + '</span>';
          }
        }
      } else {
        if (wBadge) {
          wBadge.textContent = p.past ? 'Elapsed' : (state.mode === 'lunar' ? 'Lunar Auto-Convert' : 'Solar Countdown');
          wBadge.classList.toggle('is-sage', p.past || state.mode === 'solar');
        }
        if (wUnit) wUnit.textContent = p.past ? 'days ago' : 'days left';
        if (wDate) wDate.textContent = formatDate(target);
        if (wSub) {
          wSub.textContent = p.past
            ? 'Since ' + formatDate(target) + ' · live elapsed count on your Home Screen widget'
            : (state.mode === 'lunar'
              ? p.lunar + ' → falls on ' + formatDate(target) + ' this year (auto-updated yearly)'
              : 'Solar date ' + formatDate(target) + ' · supports yearly repeat & leap-month rules');
        }
        if (wRem) {
          if (p.past) {
            wRem.innerHTML = '<strong>Milestone nudge</strong><span>Gentle alert on next 100-day / anniversary mark</span>';
          } else {
            var rEn = state.lead === 0 ? 'On the day at 09:00' : (state.lead + ' day(s) early at 09:00');
            wRem.innerHTML = '<strong>Local reminder armed</strong><span>' + rEn + '</span>';
          }
        }
      }
    }

    desk.querySelectorAll('[data-tm-preset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var key = btn.getAttribute('data-tm-preset');
        state.key = key;
        state.customTitle = '';
        if (titleInput) titleInput.value = '';
        if (presets[key]) state.mode = presets[key].mode;
        desk.querySelectorAll('[data-tm-preset]').forEach(function (b) {
          b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
        });
        desk.querySelectorAll('[data-tm-mode]').forEach(function (b) {
          b.setAttribute('aria-pressed', b.getAttribute('data-tm-mode') === state.mode ? 'true' : 'false');
        });
        render();
      });
    });

    desk.querySelectorAll('[data-tm-mode]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.mode = btn.getAttribute('data-tm-mode');
        desk.querySelectorAll('[data-tm-mode]').forEach(function (b) {
          b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
        });
        render();
      });
    });

    desk.querySelectorAll('[data-tm-lead]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.lead = parseInt(btn.getAttribute('data-tm-lead'), 10) || 0;
        desk.querySelectorAll('[data-tm-lead]').forEach(function (b) {
          b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
        });
        render();
      });
    });

    if (titleInput) {
      titleInput.addEventListener('input', function () {
        state.customTitle = titleInput.value;
        render();
      });
    }

    render();
  }

  /* Lightbox */
  var lb = document.getElementById('tm-lightbox');
  var lbImg = document.querySelector('[data-tm-lb-img]');
  var lbCap = document.querySelector('[data-tm-lb-cap]');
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
    var closeBtn = document.querySelector('[data-tm-lb-close]');
    if (closeBtn) closeBtn.addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
  }
})();
