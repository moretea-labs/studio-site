(function () {
  var hdr = document.querySelector('.sbb-header');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 12); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  var reveals = document.querySelectorAll('.sbb-reveal');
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

  var stageImg = document.querySelector('[data-sbb-stage-img]');
  var stageBox = document.querySelector('[data-sbb-stage-zoom]');
  var stageTitle = document.querySelector('[data-sbb-stage-title]');
  var stageDesc = document.querySelector('[data-sbb-stage-desc]');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.sbb-screen-tab'));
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
            stageBox.setAttribute('data-zoom-title', title);
            stageBox.setAttribute('data-zoom-sub', desc);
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

  var desk = document.querySelector('[data-sbb-desk]');
  if (desk) {
    var isZh = (document.documentElement.lang || '').toLowerCase().indexOf('zh') === 0;
    var presets = {
      pd: { intake: 850, urine: 450, exchanges: [{ fill: 2000, drain: 2350 }, { fill: 2000, drain: 2400 }], limit: 1500 },
      ckd: { intake: 1100, urine: 1250, exchanges: [], limit: 1600 }
    };
    var state = {
      mode: 'pd',
      intake: presets.pd.intake,
      urine: presets.pd.urine,
      exchanges: presets.pd.exchanges.map(function (x) { return { fill: x.fill, drain: x.drain }; }),
      limit: presets.pd.limit
    };

    var intakeEl = desk.querySelector('[data-sbb-intake]');
    var ufEl = desk.querySelector('[data-sbb-uf]');
    var ufLabelEl = desk.querySelector('[data-sbb-uf-label]');
    var netEl = desk.querySelector('[data-sbb-net]');
    var netBox = desk.querySelector('[data-sbb-net-box]');
    var budgetText = desk.querySelector('[data-sbb-budget-text]');
    var barFill = desk.querySelector('[data-sbb-bar]');
    var summaryEl = desk.querySelector('[data-sbb-summary]');
    var pdGroup = desk.querySelector('[data-sbb-pd-group]');
    var modeBtns = Array.prototype.slice.call(desk.querySelectorAll('[data-sbb-mode]'));

    var fmtSigned = function (v) { return (v > 0 ? '+' : '') + v + ' mL'; };

    var render = function () {
      var pdUf = state.exchanges.reduce(function (acc, ex) { return acc + (ex.drain - ex.fill); }, 0);
      var totalOut = state.urine + pdUf;
      var netBalance = state.intake - totalOut;
      var pct = Math.min(100, Math.round((state.intake / state.limit) * 100));

      if (intakeEl) intakeEl.textContent = state.intake + ' mL';
      if (ufEl) ufEl.textContent = state.mode === 'pd' ? fmtSigned(pdUf) : state.urine + ' mL';
      if (ufLabelEl) {
        ufLabelEl.textContent = state.mode === 'pd'
          ? (isZh ? '腹透累计净超滤' : 'Cumulative PD Net UF')
          : (isZh ? '今日尿量排出' : 'Daily Urine Output');
      }
      if (netEl) netEl.textContent = fmtSigned(netBalance);
      if (netBox) {
        netBox.classList.toggle('is-amber', netBalance > 300);
        netBox.classList.toggle('is-teal', netBalance <= 300);
      }
      if (budgetText) budgetText.textContent = state.intake + ' / ' + state.limit + ' mL (' + pct + '%)';
      if (barFill) {
        barFill.style.width = pct + '%';
        barFill.classList.toggle('is-warn', pct >= 90);
      }
      if (pdGroup) pdGroup.style.display = state.mode === 'pd' ? '' : 'none';

      if (summaryEl) {
        var lines = isZh ? [
          '=== 肾宝保 · 一页复诊摘要预览 ===',
          '模式: ' + (state.mode === 'pd' ? '腹膜透析 (CAPD/APD)' : '慢性肾病日常控水 (CKD)'),
          '今日总饮水/入量: ' + state.intake + ' mL (目标上限 ' + state.limit + ' mL)',
          '今日尿量: ' + state.urine + ' mL'
        ] : [
          '=== Renavela · One-Page Visit Summary ===',
          'Care Mode: ' + (state.mode === 'pd' ? 'Peritoneal Dialysis (CAPD/APD)' : 'CKD Daily Fluid Tracking'),
          'Total Fluid Intake: ' + state.intake + ' mL (Daily cap ' + state.limit + ' mL)',
          'Daily Urine Output: ' + state.urine + ' mL'
        ];
        if (state.mode === 'pd') {
          lines.push(isZh
            ? ('腹透换液: ' + state.exchanges.length + ' 袋 · 累计净超滤 ' + fmtSigned(pdUf))
            : ('PD Exchanges: ' + state.exchanges.length + ' bags · Total Net UF ' + fmtSigned(pdUf)));
        }
        lines.push(isZh ? ('水入出净差值: ' + fmtSigned(netBalance)) : ('Net Fluid Balance: ' + fmtSigned(netBalance)));
        lines.push(isZh ? '晨起体重 / 血压: 62.4 kg · 126/78 mmHg' : 'Morning Weight / BP: 62.4 kg · 126/78 mmHg');
        lines.push(isZh
          ? '近期化验趋势: 血肌酐 312 µmol/L · 血钾 4.4 mmol/L · 血磷 1.48 mmol/L'
          : 'Recent Labs: Creatinine 3.5 mg/dL · Potassium 4.4 mEq/L · Phosphorus 4.6 mg/dL');
        summaryEl.textContent = lines.join('\n');
      }
    };

    modeBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var nextMode = btn.getAttribute('data-sbb-mode');
        if (!presets[nextMode]) return;
        modeBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        var p = presets[nextMode];
        state.mode = nextMode;
        state.intake = p.intake;
        state.urine = p.urine;
        state.limit = p.limit;
        state.exchanges = p.exchanges.map(function (x) { return { fill: x.fill, drain: x.drain }; });
        render();
      });
    });

    desk.addEventListener('click', function (ev) {
      var addIntake = ev.target.closest('[data-add-intake]');
      if (addIntake) {
        state.intake += parseInt(addIntake.getAttribute('data-add-intake'), 10) || 0;
        render();
        return;
      }
      var addUrine = ev.target.closest('[data-add-urine]');
      if (addUrine) {
        state.urine += parseInt(addUrine.getAttribute('data-add-urine'), 10) || 0;
        render();
        return;
      }
      var addEx = ev.target.closest('[data-add-exchange]');
      if (addEx) {
        var fill = parseInt(addEx.getAttribute('data-fill'), 10) || 2000;
        var drain = parseInt(addEx.getAttribute('data-drain'), 10) || 2350;
        state.exchanges.push({ fill: fill, drain: drain });
        render();
        return;
      }
      var resetBtn = ev.target.closest('[data-sbb-reset]');
      if (resetBtn) {
        var p = presets[state.mode];
        state.intake = p.intake;
        state.urine = p.urine;
        state.limit = p.limit;
        state.exchanges = p.exchanges.map(function (x) { return { fill: x.fill, drain: x.drain }; });
        render();
      }
    });

    render();
  }

  var modal = document.querySelector('[data-sbb-modal]');
  var modalImg = document.querySelector('[data-sbb-modal-img]');
  var modalTitle = document.querySelector('[data-sbb-modal-title]');
  var modalSub = document.querySelector('[data-sbb-modal-sub]');
  var closeModal = function () {
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
  };
  if (modal && modalImg) {
    document.addEventListener('click', function (ev) {
      var trigger = ev.target.closest('[data-zoom-src]');
      if (!trigger) return;
      var src = trigger.getAttribute('data-zoom-src');
      if (!src) return;
      modalImg.src = src;
      modalImg.alt = trigger.getAttribute('data-zoom-alt') || '';
      if (modalTitle) modalTitle.textContent = trigger.getAttribute('data-zoom-title') || trigger.getAttribute('data-zoom-alt') || '';
      if (modalSub) modalSub.textContent = trigger.getAttribute('data-zoom-sub') || '';
      modal.classList.add('is-open');
      modal.setAttribute('aria-hidden', 'false');
    });
    var closeBtn = modal.querySelector('[data-sbb-modal-close]');
    if (closeBtn) closeBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', function (ev) {
      if (ev.target === modal) closeModal();
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && modal.classList.contains('is-open')) closeModal();
    });
  }
})();
