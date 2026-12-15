/* Moretea Lab — interactive product previews, Web Audio metronome & quick switcher */
(() => {
  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 1. Spotlight cursor glow on cards
  if (!prefersReduced && window.matchMedia('(hover: hover)').matches) {
    document.querySelectorAll('.bento-card, .sub-card').forEach((card) => {
      card.addEventListener('pointermove', (e) => {
        const rect = card.getBoundingClientRect();
        card.style.setProperty('--mx', `${e.clientX - rect.left}px`);
        card.style.setProperty('--my', `${e.clientY - rect.top}px`);
      });
    });
  }

  // 2. Scroll-triggered reveal
  const revealEls = document.querySelectorAll('[data-reveal]');
  if (!prefersReduced && 'IntersectionObserver' in window && revealEls.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.06, rootMargin: '0px 0px -24px 0px' }
    );
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  // 3. One-click copy buttons
  document.querySelectorAll('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const text = btn.getAttribute('data-copy');
      if (!text) return;
      const original = btn.innerHTML;
      try {
        await navigator.clipboard.writeText(text);
        btn.classList.add('is-copied');
        btn.textContent = btn.getAttribute('data-copied-label') || 'Copied';
        setTimeout(() => {
          btn.classList.remove('is-copied');
          btn.innerHTML = original;
        }, 1600);
      } catch {
        // Clipboard unavailable
      }
    });
  });

  // 4. Tabbed interactive previews
  document.querySelectorAll('[data-tabs]').forEach((group) => {
    const triggers = group.querySelectorAll('[data-tab-target]');
    const panels = group.querySelectorAll('[data-tab-panel]');
    triggers.forEach((trigger) => {
      trigger.addEventListener('click', () => {
        const target = trigger.getAttribute('data-tab-target');
        triggers.forEach((t) => {
          const active = t === trigger;
          t.classList.toggle('is-active', active);
          t.setAttribute('aria-selected', String(active));
        });
        panels.forEach((p) => {
          const match = p.getAttribute('data-tab-panel') === target;
          p.hidden = !match;
          p.classList.toggle('is-active', match);
        });
      });
    });
  });

  // 5. Interactive clickable check-off items inside mockups (Avela / Shenbaobao)
  document.querySelectorAll('[data-check-item]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const checked = btn.classList.toggle('is-checked');
      btn.setAttribute('aria-pressed', String(checked));
    });
  });

  // 6. Interactive widget theme swatches (Tiny Moments)
  document.querySelectorAll('[data-swatch-group]').forEach((group) => {
    const targetCard = group.closest('.mockup-phone')?.querySelector('[data-theme-card]');
    if (!targetCard) return;
    const swatches = group.querySelectorAll('[data-swatch]');
    swatches.forEach((btn) => {
      btn.addEventListener('click', () => {
        const theme = btn.getAttribute('data-swatch');
        targetCard.setAttribute('data-theme', theme || 'apricot');
        swatches.forEach((s) => s.classList.toggle('is-active', s === btn));
      });
    });
  });

  // 7. Interactive TempoVela BPM widget with gentle Web Audio woodblock click
  let audioCtx = null;
  const playClick = (accent) => {
    try {
      if (!audioCtx) {
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return;
        audioCtx = new Ctx();
      }
      if (audioCtx.state === 'suspended') audioCtx.resume();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(accent ? 1180 : 820, audioCtx.currentTime);
      gain.gain.setValueAtTime(accent ? 0.14 : 0.08, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.045);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 0.05);
    } catch {
      // Audio blocked
    }
  };

  document.querySelectorAll('[data-bpm-widget]').forEach((widget) => {
    let bpm = Number(widget.getAttribute('data-initial-bpm')) || 96;
    let playing = false;
    let beat = 0;
    let timer = null;
    let taps = [];

    const valueEl = widget.querySelector('[data-bpm-value]');
    const rangeEl = widget.querySelector('[data-bpm-range]');
    const dots = widget.querySelectorAll('[data-beat-dot]');
    const toggleBtn = widget.querySelector('[data-bpm-toggle]');
    const tapBtn = widget.querySelector('[data-bpm-tap]');
    const presetBtns = widget.querySelectorAll('[data-bpm-preset]');

    const renderBpm = () => {
      if (valueEl) valueEl.textContent = String(bpm);
      if (rangeEl) rangeEl.value = String(bpm);
      presetBtns.forEach((b) => {
        b.classList.toggle('is-active', Number(b.getAttribute('data-bpm-preset')) === bpm);
      });
    };

    const tick = () => {
      dots.forEach((d, idx) => d.classList.toggle('is-lit', idx === beat));
      playClick(beat === 0);
      beat = (beat + 1) % (dots.length || 4);
    };

    const restart = () => {
      if (timer) clearInterval(timer);
      if (!playing) {
        dots.forEach((d) => d.classList.remove('is-lit'));
        return;
      }
      tick();
      timer = setInterval(tick, Math.round(60000 / bpm));
    };

    if (rangeEl) {
      rangeEl.addEventListener('input', () => {
        bpm = Number(rangeEl.value) || 96;
        renderBpm();
        if (playing) restart();
      });
    }

    if (toggleBtn) {
      toggleBtn.addEventListener('click', () => {
        playing = !playing;
        beat = 0;
        toggleBtn.classList.toggle('is-playing', playing);
        toggleBtn.textContent = playing
          ? (toggleBtn.getAttribute('data-stop-label') || 'Stop')
          : (toggleBtn.getAttribute('data-play-label') || 'Play');
        restart();
      });
    }

    if (tapBtn) {
      tapBtn.addEventListener('click', () => {
        const now = performance.now();
        taps = taps.filter((t) => now - t < 2400);
        taps.push(now);
        if (taps.length >= 2) {
          const diffs = [];
          for (let i = 1; i < taps.length; i++) diffs.push(taps[i] - taps[i - 1]);
          const avg = diffs.reduce((a, b) => a + b, 0) / diffs.length;
          bpm = Math.max(40, Math.min(208, Math.round(60000 / avg)));
          renderBpm();
          if (playing) restart();
        }
      });
    }

    presetBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        bpm = Number(btn.getAttribute('data-bpm-preset')) || 96;
        renderBpm();
        if (playing) restart();
      });
    });

    renderBpm();
  });

  // 8. Quick Product Switcher (Cmd/Ctrl + K)
  const palette = document.getElementById('product-palette');
  if (palette) {
    const openers = document.querySelectorAll('[data-open-palette]');
    const closers = palette.querySelectorAll('[data-close-palette]');
    const searchInput = palette.querySelector('input[type="search"]');
    const items = palette.querySelectorAll('[data-palette-item]');

    const openPalette = () => {
      palette.hidden = false;
      document.body.style.overflow = 'hidden';
      if (searchInput) {
        searchInput.value = '';
        items.forEach((i) => (i.hidden = false));
        setTimeout(() => searchInput.focus(), 20);
      }
    };

    const closePalette = () => {
      palette.hidden = true;
      document.body.style.overflow = '';
    };

    openers.forEach((el) => el.addEventListener('click', openPalette));
    closers.forEach((el) => el.addEventListener('click', closePalette));

    if (searchInput) {
      searchInput.addEventListener('input', () => {
        const q = searchInput.value.trim().toLowerCase();
        items.forEach((item) => {
          const hay = (item.getAttribute('data-keywords') || item.textContent || '').toLowerCase();
          item.hidden = Boolean(q && !hay.includes(q));
        });
      });
    }

    document.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        palette.hidden ? openPalette() : closePalette();
      } else if (e.key === 'Escape' && !palette.hidden) {
        closePalette();
      }
    });
  }
})();
