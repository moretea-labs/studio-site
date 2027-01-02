/* TempoVela Flagship Interactive Studio Console & Device Stage */
(function () {
  var audioCtx = null;
  function getCtx() {
    if (!audioCtx) {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      audioCtx = new Ctx();
    }
    if (audioCtx.state === 'suspended') audioCtx.resume();
    return audioCtx;
  }

  /* 1. Console Mode Tabs (Metronome vs Pitch Pipe) */
  var modeTabs = Array.prototype.slice.call(document.querySelectorAll('.tv-mode-tab'));
  var panes = Array.prototype.slice.call(document.querySelectorAll('.tv-pane'));
  modeTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var target = tab.getAttribute('data-mode');
      modeTabs.forEach(function (t) { t.classList.toggle('is-active', t === tab); });
      panes.forEach(function (p) { p.hidden = p.getAttribute('data-pane') !== target; });
      if (target !== 'pitch') stopTone();
    });
  });

  /* 2. Metronome Engine */
  var bpmEl = document.getElementById('tv-bpm');
  var sigLabel = document.getElementById('tv-sig-label');
  var rangeEl = document.getElementById('tv-range');
  var toggleBtn = document.getElementById('tv-toggle');
  var tapBtn = document.getElementById('tv-tap');
  var minusBtn = document.getElementById('tv-minus');
  var plusBtn = document.getElementById('tv-plus');
  var ledsWrap = document.getElementById('tv-leds');
  var presets = Array.prototype.slice.call(document.querySelectorAll('.tv-preset'));
  var sigBtns = Array.prototype.slice.call(document.querySelectorAll('.tv-sig-btn'));
  var voiceBtns = Array.prototype.slice.call(document.querySelectorAll('.tv-voice-btn'));

  var bpm = 120, beatsPerBar = 4, voice = 'wood', playing = false, timer = null, step = 0, taps = [];
  var labelPlay = toggleBtn ? (toggleBtn.getAttribute('data-play') || 'Play') : 'Play';
  var labelStop = toggleBtn ? (toggleBtn.getAttribute('data-stop') || 'Stop') : 'Stop';

  function renderLeds() {
    if (!ledsWrap) return;
    ledsWrap.innerHTML = '';
    for (var i = 0; i < beatsPerBar; i++) {
      var span = document.createElement('span');
      span.className = 'tv-led' + (i === 0 ? ' is-accent' : '');
      ledsWrap.appendChild(span);
    }
  }
  renderLeds();

  function playClick(accent) {
    var ctx = getCtx();
    if (!ctx) return;
    var now = ctx.currentTime;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    if (voice === 'wood') {
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(accent ? 1320 : 880, now);
      osc.frequency.exponentialRampToValueAtTime(accent ? 640 : 440, now + 0.035);
    } else if (voice === 'rim') {
      osc.type = 'square';
      osc.frequency.setValueAtTime(accent ? 1850 : 1220, now);
    } else {
      osc.type = 'sine';
      osc.frequency.setValueAtTime(accent ? 1046.5 : 784, now);
    }
    gain.gain.setValueAtTime(accent ? 0.17 : 0.09, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.045);
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start(now); osc.stop(now + 0.05);
  }

  function tick() {
    var leds = ledsWrap ? ledsWrap.querySelectorAll('.tv-led') : [];
    for (var i = 0; i < leds.length; i++) {
      leds[i].classList.toggle('is-on', i === step);
    }
    playClick(step === 0);
    step = (step + 1) % beatsPerBar;
  }

  function setBpm(next) {
    bpm = Math.max(40, Math.min(240, Math.round(next)));
    if (bpmEl) bpmEl.textContent = String(bpm);
    if (rangeEl) rangeEl.value = String(bpm);
    presets.forEach(function (b) { b.classList.toggle('is-active', Number(b.getAttribute('data-bpm')) === bpm); });
    if (playing) { clearInterval(timer); timer = setInterval(tick, Math.round(60000 / bpm)); }
  }

  if (toggleBtn) {
    toggleBtn.addEventListener('click', function () {
      playing = !playing;
      if (playing) {
        stopTone();
        step = 0; tick();
        timer = setInterval(tick, Math.round(60000 / bpm));
        toggleBtn.textContent = labelStop;
        toggleBtn.classList.add('is-playing');
      } else {
        clearInterval(timer); timer = null;
        if (ledsWrap) ledsWrap.querySelectorAll('.tv-led').forEach(function (el) { el.classList.remove('is-on'); });
        toggleBtn.textContent = labelPlay;
        toggleBtn.classList.remove('is-playing');
      }
    });
  }

  if (rangeEl) rangeEl.addEventListener('input', function () { setBpm(Number(rangeEl.value)); });
  if (minusBtn) minusBtn.addEventListener('click', function () { setBpm(bpm - 1); });
  if (plusBtn) plusBtn.addEventListener('click', function () { setBpm(bpm + 1); });
  presets.forEach(function (b) { b.addEventListener('click', function () { setBpm(Number(b.getAttribute('data-bpm'))); }); });

  sigBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      beatsPerBar = Number(b.getAttribute('data-beats')) || 4;
      sigBtns.forEach(function (x) { x.classList.toggle('is-active', x === b); });
      if (sigLabel) sigLabel.textContent = b.textContent;
      step = 0;
      renderLeds();
    });
  });

  voiceBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      voice = b.getAttribute('data-voice') || 'wood';
      voiceBtns.forEach(function (x) { x.classList.toggle('is-active', x === b); });
      playClick(true);
    });
  });

  if (tapBtn) {
    tapBtn.addEventListener('click', function () {
      var now = performance.now();
      if (taps.length && now - taps[taps.length - 1] > 2000) taps = [];
      taps.push(now);
      if (taps.length > 5) taps.shift();
      if (taps.length >= 2) {
        var avg = (taps[taps.length - 1] - taps[0]) / (taps.length - 1);
        if (avg > 200) setBpm(60000 / avg);
      }
      playClick(false);
    });
  }

  /* 3. Reference Pitch Pipe Engine */
  var activeOsc = null, activeGain = null, activeNoteBtn = null;
  var pitchNoteEl = document.getElementById('tv-pitch-note');
  var pitchHzEl = document.getElementById('tv-pitch-hz');
  var noteBtns = Array.prototype.slice.call(document.querySelectorAll('.tv-note-btn'));

  function stopTone() {
    if (activeOsc) {
      try { activeGain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.06); activeOsc.stop(audioCtx.currentTime + 0.07); } catch (e) {}
      activeOsc = null; activeGain = null;
    }
    if (activeNoteBtn) { activeNoteBtn.classList.remove('is-active'); activeNoteBtn = null; }
  }

  noteBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (activeNoteBtn === btn) { stopTone(); return; }
      stopTone();
      var freq = Number(btn.getAttribute('data-hz'));
      var name = btn.getAttribute('data-note');
      if (pitchNoteEl) pitchNoteEl.textContent = name;
      if (pitchHzEl) pitchHzEl.textContent = freq.toFixed(1) + ' Hz · Pure Reference';
      var ctx = getCtx();
      if (!ctx) return;
      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, ctx.currentTime);
      gain.gain.setValueAtTime(0.001, ctx.currentTime);
      gain.gain.linearRampToValueAtTime(0.11, ctx.currentTime + 0.05);
      osc.connect(gain); gain.connect(ctx.destination);
      osc.start();
      activeOsc = osc; activeGain = gain; activeNoteBtn = btn;
      btn.classList.add('is-active');
    });
  });

  /* 4. Hero Interactive Device Channel Switcher */
  var heroImg = document.getElementById('tv-hero-img');
  var stageBtns = Array.prototype.slice.call(document.querySelectorAll('.tv-stage-btn'));
  stageBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var src = btn.getAttribute('data-src');
      var alt = btn.getAttribute('data-alt');
      if (heroImg && src) {
        heroImg.style.opacity = '0.25';
        setTimeout(function () {
          heroImg.src = src;
          if (alt) heroImg.alt = alt;
          heroImg.style.opacity = '1';
        }, 120);
      }
      stageBtns.forEach(function (b) { b.classList.toggle('is-active', b === btn); });
    });
  });

  /* 5. Scenario Tabs */
  var scTabs = Array.prototype.slice.call(document.querySelectorAll('.tv-sc-tab'));
  var scCards = Array.prototype.slice.call(document.querySelectorAll('.tv-scenario-card'));
  scTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var id = tab.getAttribute('data-sc');
      scTabs.forEach(function (t) { t.classList.toggle('is-active', t === tab); });
      scCards.forEach(function (c) { c.hidden = c.getAttribute('data-sc-card') !== id; });
    });
  });
})();

/* QR Code Enlarge Modal */
(function () {
  var modal = document.getElementById('tv-qr-modal');
  if (!modal) return;
  var openers = Array.prototype.slice.call(document.querySelectorAll('[data-open-qr]'));
  var closeBtn = modal.querySelector('[data-close-qr]');
  function openModal() { modal.hidden = false; }
  function closeModal() { modal.hidden = true; }
  openers.forEach(function (el) { el.addEventListener('click', openModal); });
  if (closeBtn) closeBtn.addEventListener('click', closeModal);
  modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !modal.hidden) closeModal(); });
})();
