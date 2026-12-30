/* =====================================================================
   v405 UX — 오너 모드 사진 전환 효과(heroEffect 12종 · heroSpeed 3종) 실시간 미리 보기
   ---------------------------------------------------------------------
   · 오너 모드 [기본 정보] 탭의 사진 전환 효과 선택칸(#v397HeroSel) 바로 아래에
     인라인 미니 미리 보기 박스(#v405Hp)를 붙인다 (별도 창 아님 · 저장 전에도 즉시 반영)
   · 선택을 바꿀 때마다 그 자리에서 전환 애니메이션을 바로 재생한다
       - 등록된 사진 2장 이상: 실제 업로드된 사진이 순환(대표 사진 먼저)
       - 1장 이하: 안내 문구 + 현재 사진(없으면 대표 플레이스홀더)
   · [닫기] 로 숨기고, 효과·속도를 다시 바꾸면 자동으로 다시 열려 재생된다
   · 유저 상세(v386-booking-ui / v397-ux)의 효과 CSS·속도 배율(slow 1.5x · fast 0.62x)을 그대로 따른다
   · ES5 · index.html 무증가 — v347-gems v402-loader 가 v402-tablet-desktop.js 다음에 불러온다.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb405Ux) return;

  var VERSION = 405;
  var BASE_MS = 3800;
  var FX_RAND = ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip'];
  var FX_LAB = { fade_zoom: '페이드 + 줌', fade: '페이드', slide_x: '가로 슬라이드', slide_y: '세로 슬라이드', zoom_cut: '줌 컷', pan_kb: '패닝', card_stack: '카드 스택', blur_fade: '블러 페이드', wipe: '와이프', flip: '플립', random: '랜덤', none: '효과 없음' };
  var SPD_LAB = { slow: '느리게', normal: '보통', fast: '빠르게' };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function normFx(v) { v = String(v == null ? '' : v); if (v === 'random' || v === 'none') return v; return FX_LAB[v] && v !== 'random' ? v : 'fade_zoom'; }
  function normSpd(v) { v = String(v == null ? '' : v); return SPD_LAB[v] ? v : 'normal'; }
  function speedMul(spd) { return spd === 'slow' ? 1.5 : (spd === 'fast' ? 0.62 : 1); }
  function ownerForm() {
    try { var j = window.jb381; var st = j && j.owner && j.owner.state ? j.owner.state() : null; return (st && st.form) ? st.form : null; } catch (e) { return null; }
  }
  function ownerOpen() {
    try { var om = el('v381OwnerModal'); return !!(om && !om.hidden && el('v397HeroSel')); } catch (e) { return false; }
  }

  var S = { box: null, sel: null, stage: null, note: null, tag: null, slides: [], n: 0, idx: 0, timer: 0, fx: '', fxBase: '', spd: '', closed: false, playing: false, sig: '', mounted: false };

  /* ------------------------------------------------------------------ *
   *  CSS — v397 hero 효과 CSS 를 미리 보기 박스용 선택자(.v405HpStage)로 복제
   * ------------------------------------------------------------------ */
  function cssText() {
    var P = '.v405HpStage';
    return [
      '#v405Hp{margin:8px 0 4px;padding:9px 9px 8px;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.06);display:flex;flex-direction:column;gap:6px;box-sizing:border-box}',
      '#v405Hp[hidden]{display:none !important}',
      '.v405HpHead{display:flex;align-items:center;gap:6px;min-height:28px}',
      '.v405HpHead b{font-size:12.5px;font-weight:900;letter-spacing:-.2px}',
      '.v405HpTag{margin-left:auto;font-size:11px;font-weight:900;color:#B45309;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:56%}',
      'html[data-theme="dark"] .v405HpTag{color:#FDE68A}',
      '.v405HpClose{flex:none;min-height:30px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(128,128,128,.38);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}',
      '.v405HpClose:active{transform:scale(.96)}',
      P + '{position:relative;width:100%;aspect-ratio:16/10;border-radius:12px;overflow:hidden;background:#111318;box-sizing:border-box}',
      P + ' .v405HpTrack{position:absolute;inset:0;overflow:hidden}',
      P + ' .v405HpSl{position:absolute;inset:0;width:100%;height:100%;opacity:0;z-index:1;pointer-events:none}',
      P + ' .v405HpSl.on{opacity:1;z-index:2}',
      P + ' .v405HpImg{display:block;width:100%;height:100%;object-fit:cover;transform-origin:50% 50%;will-change:transform}',
      P + ' .v405HpSl.v405In .v405HpImg{animation:v391KenIn 4.2s linear both}',
      P + ' .v405HpSl.v405Out .v405HpImg{animation:v391KenOut 4.2s linear both}',
      P + ' .v405HpPh{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:900;color:#FFD43B;background:linear-gradient(135deg,#2B2110,#4A3506)}',
      /* --- v397 효과 12종 (유저 상세와 같은 전환) --- */
      P + '[data-fx="fade"] .v405HpTrack .v405HpSl{opacity:0;transform:none;transition:opacity .85s ease}',
      P + '[data-fx="fade"] .v405HpTrack .v405HpSl.on{opacity:1;z-index:2}',
      P + '[data-fx="fade"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="slide_x"] .v405HpTrack .v405HpSl{opacity:1;transform:translateX(100%);transition:transform .62s cubic-bezier(.22,.75,.25,1),opacity .35s ease;z-index:1}',
      P + '[data-fx="slide_x"] .v405HpTrack .v405HpSl.on{transform:translateX(0);z-index:2;opacity:1}',
      P + '[data-fx="slide_x"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="slide_y"] .v405HpTrack .v405HpSl{opacity:1;transform:translateY(100%);transition:transform .62s cubic-bezier(.22,.75,.25,1),opacity .35s ease;z-index:1}',
      P + '[data-fx="slide_y"] .v405HpTrack .v405HpSl.on{transform:translateY(0);z-index:2;opacity:1}',
      P + '[data-fx="slide_y"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="zoom_cut"] .v405HpTrack .v405HpSl{opacity:0;transform:scale(1.28);transition:opacity .26s ease,transform .55s cubic-bezier(.2,.7,.2,1);z-index:1}',
      P + '[data-fx="zoom_cut"] .v405HpTrack .v405HpSl.on{opacity:1;transform:scale(1);z-index:2}',
      P + '[data-fx="zoom_cut"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="pan_kb"] .v405HpSl.v405In .v405HpImg{animation:v397PanA 4.2s linear both}',
      P + '[data-fx="pan_kb"] .v405HpSl.v405Out .v405HpImg{animation:v397PanB 4.2s linear both}',
      P + '[data-fx="card_stack"] .v405HpTrack .v405HpSl{opacity:0;transform:translateY(28px) scale(.9) rotate(-1.5deg);transition:transform .6s cubic-bezier(.2,.75,.2,1),opacity .5s ease;z-index:1}',
      P + '[data-fx="card_stack"] .v405HpTrack .v405HpSl.on{opacity:1;transform:translateY(0) scale(1) rotate(0deg);z-index:2}',
      P + '[data-fx="card_stack"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="blur_fade"] .v405HpTrack .v405HpSl{opacity:0;filter:blur(16px);transform:none;transition:opacity .8s ease,filter .8s ease}',
      P + '[data-fx="blur_fade"] .v405HpTrack .v405HpSl.on{opacity:1;filter:blur(0);z-index:2}',
      P + '[data-fx="blur_fade"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="wipe"] .v405HpTrack .v405HpSl{opacity:1;clip-path:inset(0 100% 0 0);transition:clip-path .75s cubic-bezier(.3,.7,.2,1);z-index:1}',
      P + '[data-fx="wipe"] .v405HpTrack .v405HpSl.on{clip-path:inset(0 0 0 0);z-index:2}',
      P + '[data-fx="wipe"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="flip"] .v405HpTrack{perspective:1200px}',
      P + '[data-fx="flip"] .v405HpTrack .v405HpSl{opacity:0;transform:rotateY(82deg);backface-visibility:hidden;transition:transform .7s cubic-bezier(.25,.8,.25,1),opacity .35s ease;z-index:1}',
      P + '[data-fx="flip"] .v405HpTrack .v405HpSl.on{opacity:1;transform:rotateY(0deg);z-index:2}',
      P + '[data-fx="flip"] .v405HpSl .v405HpImg{animation:none !important}',
      P + '[data-fx="none"] .v405HpTrack .v405HpSl{transition:none !important;transform:none}',
      P + '[data-fx="none"] .v405HpSl .v405HpImg{animation:none !important}',
      '.v405HpNote{margin:0;font-size:11.5px;font-weight:800;line-height:1.45;color:#6B7280;word-break:keep-all}',
      'html[data-theme="dark"] .v405HpNote{color:#AAB3C2}',
      '.v405HpNote[hidden]{display:none !important}',
      '.v405HpEmpty{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;padding:10px;text-align:center;box-sizing:border-box;color:#FDE68A;font-size:12.5px;font-weight:900;line-height:1.4;word-break:keep-all}',
      '.v405HpEmpty small{font-size:11px;font-weight:700;color:#CBD5E1}'
    ].join('\n');
  }
  function injectCss() {
    try {
      if (el('v405Css')) return;
      var st = document.createElement('style'); st.id = 'v405Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  사진 목록 — 오너 편집 폼의 photos (대표 사진 먼저)
   * ------------------------------------------------------------------ */
  function photoList() {
    var f = ownerForm(); var out = [];
    try {
      var ph = (f && Array.isArray(f.photos)) ? f.photos : [];
      for (var i = 0; i < ph.length; i++) { var u = String(ph[i] == null ? '' : ph[i]).replace(/^\s+|\s+$/g, ''); if (u) out.push(u); }
      var cov = String((f && f.cover) || '').replace(/^\s+|\s+$/g, '');
      if (cov) { var ci = out.indexOf(cov); if (ci > 0) { out.splice(ci, 1); out.unshift(cov); } }
      if (out.length > 5) out = out.slice(0, 5);
    } catch (e) { }
    return out;
  }
  function resolveSrc(u) {
    try { if (typeof window.v398ResolveMediaUrl === 'function') return window.v398ResolveMediaUrl(u); } catch (e) { }
    return String(u || '');
  }

  /* ------------------------------------------------------------------ *
   *  DOM
   * ------------------------------------------------------------------ */
  function buildBox(selNode) {
    var box = document.createElement('div');
    box.id = 'v405Hp'; box.className = 'v405Hp'; box.setAttribute('role', 'region'); box.setAttribute('aria-label', '사진 전환 효과 미리 보기');
    box.innerHTML =
      '<div class="v405HpHead"><b>미리 보기</b><span class="v405HpTag" id="v405HpTag"></span>' +
      '<button type="button" class="v405HpClose" id="v405HpClose" aria-label="미리 보기 닫기">닫기</button></div>' +
      '<div class="v405HpStage" id="v405HpStage" data-fx="fade_zoom" data-spd="normal"><div class="v405HpTrack" id="v405HpTrack"></div></div>' +
      '<p class="v405HpNote" id="v405HpNote" hidden></p>';
    try { selNode.parentNode.insertBefore(box, selNode.nextSibling); } catch (e) { return null; }
    S.box = box; S.stage = el('v405HpStage'); S.note = el('v405HpNote'); S.tag = el('v405HpTag');
    var cb = el('v405HpClose');
    if (cb) cb.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } close(); }, false);
    bindSelects();
    return box;
  }
  function bindSelects() {
    try {
      var fx = el('v397HeroEffect'), sp = el('v397HeroSpeed');
      if (fx && !fx.__v405b) { fx.__v405b = true; fx.addEventListener('change', onChange, false); }
      if (sp && !sp.__v405b) { sp.__v405b = true; sp.addEventListener('change', onChange, false); }
    } catch (e) { }
  }
  function readSel() {
    var fx = '', sp = '';
    try { var a = el('v397HeroEffect'); if (a) fx = a.value; } catch (e0) { }
    try { var b = el('v397HeroSpeed'); if (b) sp = b.value; } catch (e1) { }
    if (!fx) { try { var f = ownerForm(); if (f) fx = f.heroEffect || ''; } catch (e2) { } }
    if (!sp) { try { var f2 = ownerForm(); if (f2) sp = f2.heroSpeed || ''; } catch (e3) { } }
    return { fx: normFx(fx), spd: normSpd(sp) };
  }
  function onChange() {
    /* 효과·속도를 바꾸면 닫혀 있어도 다시 열어 그 자리에서 바로 재생 */
    S.closed = false;
    if (S.box) S.box.hidden = false;
    try { var f = ownerForm(); var r = readSel(); if (f) { f.heroEffect = r.fx; f.heroSpeed = r.spd; } } catch (e0) { }
    S.sig = '';
    mount(true);
  }

  function tagText(fxNow, spd) {
    var fb = FX_LAB[fxNow] || '페이드 + 줌';
    var fl = (fxNow === 'random') ? ('랜덤 → ' + (FX_LAB[S.fx] || '페이드 + 줌')) : fb;
    return fl + ' · ' + (SPD_LAB[spd] || '보통');
  }
  function clearTimer() { if (S.timer) { try { clearTimeout(S.timer); } catch (e) { } S.timer = 0; } }
  function intervalMs() { return Math.round(BASE_MS * speedMul(S.spd)); }

  function renderSlides(force) {
    var photos = photoList();
    var sig = photos.join('|');
    if (!force && sig === S._photoSig) return false;
    S._photoSig = sig;
    var track = el('v405HpTrack'); if (!track) return false;
    S.slides = []; S.n = photos.length;
    if (!photos.length) {
      track.innerHTML = '<div class="v405HpEmpty" id="v405HpEmpty">사진을 올리면 여기에서 전환 효과를 바로 볼 수 있어요<small>사진 2장 이상이면 바꾼 효과가 실시간으로 재생돼요</small></div>';
      if (S.note) { S.note.textContent = '아직 등록된 사진이 없어요 · 사진을 올리면 그 사진으로 미리 보여 드려요'; S.note.hidden = false; }
      S.idx = 0;
      return true;
    }
    var h = '';
    for (var i = 0; i < photos.length; i++) {
      var zc = (i % 2 === 0) ? ' v405In' : ' v405Out';
      h += '<div class="v405HpSl' + zc + '" data-i="' + i + '"><img class="v405HpImg" src="' + esc(resolveSrc(photos[i])) + '" alt="미리 보기 사진 ' + (i + 1) + '" onerror="this.style.display=\'none\'"></div>';
    }
    track.innerHTML = h;
    S.slides = Array.prototype.slice.call(track.querySelectorAll('.v405HpSl'));
    if (photos.length < 2) {
      if (S.note) { S.note.textContent = '사진이 1장뿐이라 전환이 재생되지 않아요 · 사진을 2장 이상 올리면 바꾼 효과가 바로 재생돼요'; S.note.hidden = false; }
    } else if (S.note) { S.note.hidden = true; S.note.textContent = ''; }
    return true;
  }
  function applyActive() {
    var fxBase = S.fxBase || 'fade_zoom';
    var fxNow = (fxBase === 'random') ? FX_RAND[Math.floor(Math.random() * FX_RAND.length)] : fxBase;
    S.fx = fxNow;
    try { if (S.stage) { S.stage.setAttribute('data-fx', fxNow); S.stage.setAttribute('data-spd', S.spd); S.stage.setAttribute('data-fx-base', fxBase); } } catch (e0) { }
    for (var k = 0; k < S.slides.length; k++) {
      var sl = S.slides[k]; var on = (k === S.idx);
      try { sl.classList.toggle('on', on); } catch (e1) { }
      if (on) {
        /* 줌(켄 번즈)은 fade_zoom · pan_kb 에서만 — 처음부터 다시 시작 */
        try { sl.classList.remove('v405In'); sl.classList.remove('v405Out'); void sl.offsetWidth; sl.classList.add((k % 2 === 0) ? 'v405In' : 'v405Out'); } catch (e2) { }
      }
    }
    if (S.tag) S.tag.textContent = tagText(fxBase, S.spd);
    try { if (S.stage) S.stage.setAttribute('data-idx', String(S.idx)); } catch (e3) { }
  }
  function arm() {
    clearTimer();
    if (!S.playing || S.n < 2) return;
    S.timer = setTimeout(function () { S.timer = 0; try { if (document.hidden) return; advance(); } catch (e) { } }, intervalMs());
  }
  function advance() {
    if (!S.playing || S.n < 2) return;
    S.idx = (S.idx + 1) % S.n;
    applyActive();
    arm();
  }
  /* 다음 사진으로 넘겨 전환을 바로 보여 주고 다시 재생 (효과·속도 변경 직후) */
  function replay(step) {
    if (S.n < 2) { S.idx = 0; applyActive(); return; }
    if (S.idx >= S.n) S.idx = 0;
    if (step) S.idx = (S.idx + 1) % S.n;
    applyActive();
    arm();
  }

  /* ------------------------------------------------------------------ *
   *  mount · tick
   * ------------------------------------------------------------------ */
  function mount(force) {
    try {
      injectCss();
      if (!ownerOpen()) { S.playing = false; clearTimer(); if (S.box) { try { if (S.box.parentNode) S.box.parentNode.removeChild(S.box); } catch (eR) { } } S.box = null; S.stage = null; S.sel = null; S._photoSig = ''; return false; }
      var sel = el('v397HeroSel');
      if (!S.box || S.sel !== sel || !S.box.parentNode) {
        if (S.box && S.box.parentNode) { try { S.box.parentNode.removeChild(S.box); } catch (eO) { } }
        S.box = null; S.sel = null;
        if (!buildBox(sel)) return false;
        S.sel = sel; S._photoSig = ''; S.idx = 0; S.sig = ''; S.closed = false;
      }
      bindSelects();
      if (S.closed) { if (S.box) S.box.hidden = true; S.playing = false; clearTimer(); return true; }
      if (S.box) S.box.hidden = false;
      var r = readSel();
      var sig = r.fx + '|' + r.spd;
      var changed = (sig !== S.sig);
      S.fxBase = r.fx; S.spd = r.spd; S.sig = sig;
      var slidesChanged = renderSlides(changed || force);
      if (changed || force) {
        S.playing = true;
        replay(!!S._mounted);   /* 처음 붙을 땐 첫 장, 이후 변경 땐 다음 장으로 넘겨 전환을 바로 보여 준다 */
        S._mounted = true;
      } else {
        S.playing = true;
        if (!S.timer) arm();
      }
      return true;
    } catch (e) { return false; }
  }
  function tick() { try { mount(false); } catch (e) { } }
  function close() {
    S.closed = true; S.playing = false; clearTimer();
    if (S.box) S.box.hidden = true;
    return true;
  }
  function open() { S.closed = false; S.sig = ''; return mount(true); }

  /* 테스트·외부에서 바로 상태를 읽을 수 있게 */
  window.jb405Ux = {
    version: VERSION,
    state: function () { return S; },
    refresh: function () { return mount(true); },
    tick: tick,
    close: close, open: open,
    photoList: photoList
  };

  try { setInterval(tick, 350); } catch (e0) { }
  try { setTimeout(tick, 500); } catch (e1) { }
  try { document.addEventListener('DOMContentLoaded', tick, false); } catch (e2) { }
})();
