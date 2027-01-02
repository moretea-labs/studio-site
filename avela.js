(function () {
  var hdr = document.querySelector('.av-header');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 12); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  // Scroll reveal
  var reveals = document.querySelectorAll('.av-reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('is-visible');
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -20px 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  // 7-Screen Interactive iPhone Showcase
  var stageImg = document.querySelector('[data-av-stage-img]');
  var stageBox = document.querySelector('[data-av-stage-zoom]');
  var stageTitle = document.querySelector('[data-av-stage-title]');
  var stageDesc = document.querySelector('[data-av-stage-desc]');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.av-screen-tab'));
  if (stageImg && tabs.length) {
    tabs.forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (btn.getAttribute('aria-selected') === 'true') return;
        tabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); });
        btn.setAttribute('aria-selected', 'true');
        var src = btn.getAttribute('data-src');
        var alt = btn.getAttribute('data-alt') || '';
        var title = btn.getAttribute('data-title') || '';
        var desc = btn.getAttribute('data-desc') || '';
        stageImg.classList.add('is-switching');
        setTimeout(function () {
          stageImg.src = src;
          stageImg.alt = alt;
          if (stageBox) {
            stageBox.setAttribute('data-zoom-src', src);
            stageBox.setAttribute('data-zoom-alt', alt);
          }
          if (stageTitle) stageTitle.textContent = title;
          if (stageDesc) stageDesc.textContent = desc;
          stageImg.classList.remove('is-switching');
        }, 120);
      });
      btn.addEventListener('keydown', function (ev) {
        var i = tabs.indexOf(btn);
        var next = -1;
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') next = (i + 1) % tabs.length;
        if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') next = (i - 1 + tabs.length) % tabs.length;
        if (next >= 0) {
          ev.preventDefault();
          tabs[next].focus();
          tabs[next].click();
        }
      });
    });
  }

  // Interactive Daily Pill Box & Stock Deduction Desk
  var desk = document.querySelector('[data-av-desk]');
  if (desk) {
    var isZh = (document.documentElement.lang || '').toLowerCase().indexOf('zh') === 0;
    var initialMeds = isZh ? [
      { id: 'levothyroxine', time: '07:30', slot: '早餐前', name: '优甲乐（左甲状腺素钠）', doseLabel: '0.5 片', doseQty: 0.5, freq: '每日一次', stock: 8.5, warnAt: 8, day0: true, day1: true },
      { id: 'warfarin', time: '19:00', slot: '晚间固定', name: '华法林（隔日交替）', doseLabel: '1 片', doseQty: 1, freq: '隔天服药（单日）', stock: 12, warnAt: 7, day0: true, day1: false },
      { id: 'vitd3', time: '21:30', slot: '睡前', name: '维生素 D3 胶囊', doseLabel: '1 粒', doseQty: 1, freq: '每周一 / 周四', stock: 4, warnAt: 4, day0: true, day1: false }
    ] : [
      { id: 'levothyroxine', time: '07:30', slot: 'Before breakfast', name: 'Levothyroxine', doseLabel: '0.5 tab', doseQty: 0.5, freq: 'Daily', stock: 8.5, warnAt: 8, day0: true, day1: true },
      { id: 'warfarin', time: '19:00', slot: 'Evening', name: 'Warfarin (QOD)', doseLabel: '1 tab', doseQty: 1, freq: 'Every other day', stock: 12, warnAt: 7, day0: true, day1: false },
      { id: 'vitd3', time: '21:30', slot: 'Bedtime', name: 'Vitamin D3', doseLabel: '1 cap', doseQty: 1, freq: 'Mon / Thu', stock: 4, warnAt: 4, day0: true, day1: false }
    ];

    var state = {
      day: 0,
      meds: initialMeds.map(function (m) {
        return Object.assign({}, m, { status: { 0: 'pending', 1: 'pending' } });
      })
    };

    var listEl = desk.querySelector('[data-av-dose-list]');
    var progressEl = desk.querySelector('[data-av-progress]');
    var alertEl = desk.querySelector('[data-av-alert]');
    var logEl = desk.querySelector('[data-av-log]');
    var dayBtns = Array.prototype.slice.call(desk.querySelectorAll('[data-av-day]'));
    var resetBtn = desk.querySelector('[data-av-reset]');

    var fmtNum = function (n) {
      return Number.isInteger(n) ? String(n) : n.toFixed(1);
    };

    var render = function () {
      var d = state.day;
      var dueCount = 0;
      var takenCount = 0;
      var lowItems = [];
      var logLines = [isZh ? '# 复诊用药记录预览' : '# Visit Export Preview'];

      listEl.innerHTML = '';
      state.meds.forEach(function (m) {
        var scheduled = d === 0 ? m.day0 : m.day1;
        var st = m.status[d];
        if (scheduled) {
          dueCount += 1;
          if (st === 'taken') takenCount += 1;
        }
        if (m.stock <= m.warnAt) lowItems.push(m);

        var card = document.createElement('div');
        card.className = 'av-dose-card' +
          (!scheduled ? ' is-offday' : st === 'taken' ? ' is-taken' : st === 'snoozed' ? ' is-snoozed' : '');

        var lowClass = m.stock <= m.warnAt ? ' is-low' : '';
        var stockText = isZh
          ? ('余量 ' + fmtNum(m.stock) + (m.stock <= m.warnAt ? ' · 建议补药' : ''))
          : ('Stock ' + fmtNum(m.stock) + (m.stock <= m.warnAt ? ' · Refill soon' : ''));

        var takeLabel = st === 'taken'
          ? (isZh ? '已服 ✓' : 'Taken ✓')
          : (isZh ? '打卡已服' : 'Mark taken');
        var snoozeLabel = st === 'snoozed'
          ? (isZh ? '已顺延 15m' : 'Snoozed 15m')
          : (isZh ? '顺延 15m' : 'Snooze 15m');

        card.innerHTML =
          '<div class="av-dose-time">' + m.time + '<small>' + m.slot + '</small></div>' +
          '<div class="av-dose-info"><strong>' + m.name + '</strong>' +
          '<div class="av-dose-meta"><span>' + m.doseLabel + '</span><span>·</span><span>' + m.freq + '</span>' +
          '<span class="av-stock-badge' + lowClass + '">' + stockText + '</span></div></div>' +
          '<div class="av-dose-actions">' +
            (scheduled
              ? '<button type="button" class="av-act-btn ' + (st === 'taken' ? 'is-done' : 'is-primary') + '" data-act="take" data-id="' + m.id + '">' + takeLabel + '</button>' +
                '<button type="button" class="av-act-btn" data-act="snooze" data-id="' + m.id + '"' + (st === 'taken' ? ' disabled' : '') + '>' + snoozeLabel + '</button>'
              : '<span class="av-stock-badge">' + (isZh ? '本日无需服药' : 'Off-day (QOD)') + '</span>') +
          '</div>';
        listEl.appendChild(card);

        if (scheduled) {
          var mark = st === 'taken' ? '[TAKEN]  ' : st === 'snoozed' ? '[SNOOZE] ' : '[DUE]    ';
          logLines.push(mark + m.time + ' ' + m.name + ' (' + m.doseLabel + ') | stock=' + fmtNum(m.stock));
        } else {
          logLines.push('[SKIP]   ' + m.time + ' ' + m.name + ' (' + (isZh ? '隔日停药日' : 'QOD off-day') + ')');
        }
      });

      if (progressEl) {
        progressEl.textContent = takenCount + ' / ' + dueCount;
      }
      if (alertEl) {
        if (lowItems.length) {
          alertEl.className = 'av-alert-box is-warning';
          var names = lowItems.map(function (x) { return x.name + ' (' + fmtNum(x.stock) + ')'; }).join('、');
          alertEl.textContent = isZh
            ? ('低余量补药预警：' + names + ' 已达警戒阈值，可一键加入补药清单。')
            : ('Low-stock alert: ' + names + ' reached refill threshold — ready for your refill list.');
        } else {
          alertEl.className = 'av-alert-box';
          alertEl.textContent = isZh
            ? '所有药盒余量充足，点击左侧“打卡已服”观察库存自动扣减与低余量触发。'
            : 'All bottles above threshold. Tap "Mark taken" to see auto stock deduction and refill alerts.';
        }
      }
      if (logEl) {
        logEl.textContent = logLines.join('\n');
      }
    };

    listEl.addEventListener('click', function (ev) {
      var btn = ev.target.closest('button[data-act]');
      if (!btn) return;
      var id = btn.getAttribute('data-id');
      var act = btn.getAttribute('data-act');
      var med = state.meds.find(function (x) { return x.id === id; });
      if (!med) return;
      var d = state.day;
      var prev = med.status[d];
      if (act === 'take') {
        if (prev === 'taken') {
          med.status[d] = 'pending';
          med.stock = Math.round((med.stock + med.doseQty) * 10) / 10;
        } else {
          med.status[d] = 'taken';
          med.stock = Math.max(0, Math.round((med.stock - med.doseQty) * 10) / 10);
        }
      } else if (act === 'snooze' && prev !== 'taken') {
        med.status[d] = prev === 'snoozed' ? 'pending' : 'snoozed';
      }
      render();
    });

    dayBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        state.day = Number(b.getAttribute('data-av-day')) || 0;
        dayBtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        render();
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        state.day = 0;
        state.meds = initialMeds.map(function (m) {
          return Object.assign({}, m, { status: { 0: 'pending', 1: 'pending' } });
        });
        dayBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-av-day') === '0' ? 'true' : 'false'); });
        render();
      });
    }

    render();
  }

  // Unified Lightbox Modal (QR + Screenshots)
  var modal = document.querySelector('[data-av-modal]');
  var modalImg = document.querySelector('[data-av-modal-img]');
  var modalTitle = document.querySelector('[data-av-modal-title]');
  var modalSub = document.querySelector('[data-av-modal-sub]');
  var modalClose = document.querySelector('[data-av-modal-close]');

  var closeModal = function () {
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
  };

  if (modal && modalImg) {
    document.querySelectorAll('[data-zoom-src]').forEach(function (trigger) {
      trigger.addEventListener('click', function () {
        modalImg.src = trigger.getAttribute('data-zoom-src');
        modalImg.alt = trigger.getAttribute('data-zoom-alt') || '';
        if (modalTitle) modalTitle.textContent = trigger.getAttribute('data-zoom-title') || '';
        if (modalSub) modalSub.textContent = trigger.getAttribute('data-zoom-sub') || '';
        modal.classList.add('is-open');
        modal.setAttribute('aria-hidden', 'false');
      });
    });
    if (modalClose) modalClose.addEventListener('click', closeModal);
    modal.addEventListener('click', function (ev) {
      if (ev.target === modal) closeModal();
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && modal.classList.contains('is-open')) closeModal();
    });
  }
})();
