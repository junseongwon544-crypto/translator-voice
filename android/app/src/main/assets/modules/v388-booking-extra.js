/* =====================================================================
   v388 예약 홈 · 상세 — 동작 엔진 (modules/v388-booking-extra.js)
   ---------------------------------------------------------------------
   ① 60번 가게 상세 사진 슬라이더 — 쇼츠·클룩식 자동 넘김(3.8초) · Ken Burns 확대(.v388Slide.on)
      · 하단 점/진행 바 · 손으로 좌우 스와이프(터치)하면 잠시 멈춤 후 다시 재생 · 점 탭으로 바로 이동
      · 짧은 MP4 슬라이드가 보일 때만 재생, 넘어가면 일시정지 (로고·프레임 없이 autoplay loop muted playsinline)
   ② 65번 예약 홈 메이슨리 2열의 제휴·광고 카드 — 4초마다 자동 1/N 넘김 · 카드(본문)·점 탭으로 수동 넘김
      · [보러가기] → 제휴 링크(클룩 AID 150406 → window.jb215.openUrl) · 자체 입점 모집 카드는 오너 모드 안내
   ③ 64번 인스타그램 릴스 [릴스 영상 보기] 버튼 → 외부 앱으로 열기
   · index.html 무증가 — v347-gems v388-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb388Extra) return;
  var VERSION = 388;
  var HERO_MS = 3800;
  var AD_MS = 4000;
  var RESUME_MS = 2200;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function toast(m) {
    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.toast === 'function') { JB_CH3_MESSENGER.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e2) { }
  }
  function openUrl(u) {
    u = String(u || '').trim(); if (!u) return false;
    try { if (window.jb215 && typeof window.jb215.openUrl === 'function') { window.jb215.openUrl(u); return true; } } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function') { window.AndroidBridge.openExternal(u); return true; } } catch (e1) { }
    try { window.open(u, '_blank'); return true; } catch (e2) { }
    try { location.href = u; return true; } catch (e3) { }
    return false;
  }

  /* =====================================================================
     ① 상세 사진 슬라이더 — v391: 크로스페이드(1.05초) · 사진마다 줌인↔줌아웃 교대(4.2초)
        · 자동 넘김은 항상 i → (i+1) % n 순환(5 다음은 1번이 바로 페이드 · 역주행 없음)
        · 손으로 좌우 스와이프(touchstart/touchend deltaX 40px 이상) → 이전/다음
        · 만지면 일시정지, 떼면 잠시 뒤 다시 자동 · 사진 위 배지/점/진행 바 없음
        · 짧은 MP4 슬라이드가 보일 때만 재생, 넘어가면 일시정지
     ===================================================================== */
  var SWIPE_MIN = 40;
  var HS = { hero: null, track: null, slides: [], n: 0, idx: 0, timer: 0, resumeT: 0, paused: false, bound: false, touch: null, editPaused: false };
  /* v392 73번(오너 모드 누적 렉): 오너 모드·가게 소개글 편집기가 열려 있는 동안 사진 슬라이더(크로스페이드+줌)와 광고 넘김을 멈춘다 */
  function editingPausedNow() {
    try {
      var om = el('v381OwnerModal'); if (om && !om.hidden) return true;
      var em = el('v386EditorModal'); if (em && !em.hidden) return true;
      var cm = el('v386EdCropModal'); if (cm && !cm.hidden) return true;
    } catch (e0) { }
    return false;
  }
  /* v397 82번: hero 전환 효과 12종 · 속도 3종(slow 1.5x · normal 1x · fast 0.62x) */
  var FX_RAND = ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip'];
  function heroMs() {
    var base = HERO_MS;
    try { if (window.jb386Booking && Number(window.jb386Booking.V388_ADVANCE_MS) > 0) base = Number(window.jb386Booking.V388_ADVANCE_MS); } catch (e) { }
    var spd = ''; try { spd = HS.hero ? String(HS.hero.getAttribute('data-spd') || '') : ''; } catch (eS) { }
    var mul = (spd === 'slow') ? 1.5 : (spd === 'fast' ? 0.62 : 1);
    return Math.round(base * mul);
  }
  function fxBaseOf(hero) {
    var fx = ''; try { fx = String(hero.getAttribute('data-fx-base') || hero.getAttribute('data-fx') || 'fade_zoom'); } catch (e0) { }
    return fx || 'fade_zoom';
  }
  function clearHeroTimer() { if (HS.timer) { try { clearTimeout(HS.timer); } catch (e) { } HS.timer = 0; } }
  function armHero() {
    clearHeroTimer();
    if (!HS.hero || HS.n < 2 || HS.paused) return;
    HS.timer = setTimeout(function () { HS.timer = 0; try { if (document.hidden || HS.paused || editingPausedNow()) return; advanceHero(); } catch (e) { } }, heroMs());
  }
  function zoomClassOf(k) { return (k % 2 === 0) ? 'v391ZoomIn' : 'v391ZoomOut'; }
  /* 활성 슬라이드의 Ken Burns(줌) 애니메이션을 처음부터 다시 시작 — 이전 슬라이드는 멈춘 자리를 유지한 채 위로 페이드아웃 */
  function applyZoom(sl, k, restart) {
    try {
      var img = sl.querySelector ? sl.querySelector('.v388Ken') : null;
      if (!img) return;
      var cls = zoomClassOf(k);
      if (restart) {
        sl.classList.remove('v391ZoomIn'); sl.classList.remove('v391ZoomOut');
        void sl.offsetWidth;
        sl.classList.add(cls);
      } else if (!sl.classList.contains(cls)) {
        sl.classList.add(cls);
      }
    } catch (e) { }
  }
  function setHeroActive(i) {
    if (!HS.slides || !HS.slides.length) return;
    i = ((i % HS.n) + HS.n) % HS.n;
    HS.idx = i;
    /* v397 82번: data-fx 효과 적용 — random 이면 전환마다 10종 중 무작위 · zoom 은 fade_zoom/pan_kb 에서만 */
    var fxNow = ''; try { if (HS.hero) { var fxb = fxBaseOf(HS.hero); fxNow = (fxb === 'random') ? FX_RAND[Math.floor(Math.random() * FX_RAND.length)] : fxb; HS.hero.setAttribute('data-fx', fxNow); HS.hero.setAttribute('data-fx-active', fxNow); } } catch (eFx) { }
    var zoomOk = (fxNow === 'fade_zoom' || fxNow === 'pan_kb' || fxNow === '');
    for (var k = 0; k < HS.slides.length; k++) {
      var sl = HS.slides[k]; var on = (k === i);
      try { sl.classList.toggle('on', on); } catch (e0) { }
      if (on) { if (zoomOk) applyZoom(sl, k, true); else { try { sl.classList.remove('v391ZoomIn'); sl.classList.remove('v391ZoomOut'); } catch (eZ0) { } } }
      var v = sl.querySelector('video');
      if (v) { try { if (on) { v.muted = true; v.play(); } else { v.pause(); } } catch (e1) { } }
    }
    /* v391: 점 · 배지 · 진행 바는 사진 위에 표시하지 않는다(요소가 없어도 조용히 넘어감 — null-safe) */
    for (var d = 0; d < HS.slides.length; d++) {
      var dot = HS.hero ? HS.hero.querySelector('[data-v388-dot="' + d + '"]') : null;
      if (dot) { try { dot.classList.toggle('on', d === i); } catch (e2) { } }
    }
    try { HS.hero.setAttribute('data-v388-idx', String(i)); } catch (e3) { }
    var badge = el('v386GalBadge'); if (badge) badge.textContent = '갤러리 ' + (i + 1) + '/' + HS.n;
    /* 상세 화면을 다시 그려도 보던 사진이 유지되도록 예약 상태의 photoIdx 도 맞춘다 */
    try { var B = window.jb381; if (B && B.book && typeof B.book.state === 'function') { var S = B.book.state(); if (S) S.photoIdx = i; } } catch (e5) { }
    /* 진행 바 애니메이션용 클래스(진행 바는 숨김 — 남아 있을 때만 동작) */
    try {
      if (HS.hero) {
        HS.hero.classList.remove('playing');
        void HS.hero.offsetWidth;
        HS.hero.classList.add('playing');
        if (HS.paused) HS.hero.classList.add('paused'); else HS.hero.classList.remove('paused');
      }
    } catch (e4) { }
  }
  function goHero(i) {
    if (!HS.hero || !HS.track || HS.n < 2) return;
    i = ((i % HS.n) + HS.n) % HS.n;
    /* v391: 가로 스크롤 없이 다음 슬라이드를 .on 으로 올려 크로스페이드 — 5 다음은 1번이 바로 페이드된다 */
    setHeroActive(i);
    armHero();
  }
  function advanceHero() {
    if (!HS.hero || !HS.track) return;
    if (HS.hero.isConnected === false) { HS.hero = null; HS.track = null; return; }
    goHero(HS.idx + 1);
  }
  function heroPause() {
    if (!HS.hero) return;
    HS.paused = true; clearHeroTimer();
    if (HS.resumeT) { try { clearTimeout(HS.resumeT); } catch (e) { } HS.resumeT = 0; }
    try { HS.hero.classList.add('paused'); } catch (e0) { }
  }
  function heroResumeSoon() {
    if (!HS.hero) return;
    if (HS.resumeT) { try { clearTimeout(HS.resumeT); } catch (e) { } }
    HS.resumeT = setTimeout(function () {
      HS.resumeT = 0; HS.paused = false;
      try { HS.hero && HS.hero.classList.remove('paused'); } catch (e0) { }
      try { HS.hero && HS.hero.classList.remove('playing'); if (HS.hero) void HS.hero.offsetWidth; if (HS.hero) HS.hero.classList.add('playing'); } catch (e1) { }
      armHero();
    }, RESUME_MS);
  }
  function bindHero(hero, track, slides) {
    clearHeroTimer();
    if (HS.resumeT) { try { clearTimeout(HS.resumeT); } catch (eR) { } HS.resumeT = 0; }
    HS.hero = hero; HS.track = track; HS.slides = slides; HS.n = slides.length;
    HS.paused = false; HS.touch = null;
    var idx = 0;
    for (var si = 0; si < slides.length; si++) { if (slides[si].classList && slides[si].classList.contains('on')) { idx = si; break; } }
    idx = Math.max(0, Math.min(slides.length - 1, idx));
    setHeroActive(idx);
    /* 포인터(마우스·펜) → 일시정지/재개. 터치는 아래 touchstart/touchend 에서 스와이프까지 함께 처리 */
    var down = function (ev) { if (ev && ev.pointerType === 'touch') return; heroPause(); };
    var up = function (ev) { if (ev && ev.pointerType === 'touch') return; heroResumeSoon(); };
    try {
      hero.addEventListener('pointerdown', down, { passive: true });
      hero.addEventListener('pointerup', up, { passive: true });
      hero.addEventListener('pointercancel', up, { passive: true });
    } catch (eL) { }
    var tStart = function (ev) {
      try {
        var t = (ev.touches && ev.touches[0]) || (ev.changedTouches && ev.changedTouches[0]); if (!t) return;
        HS.touch = { x: t.clientX, y: t.clientY, active: true, horiz: false };
        heroPause();
      } catch (eT0) { }
    };
    var tMove = function (ev) {
      try {
        var st = HS.touch; if (!st || !st.active) return;
        var t = ev.touches && ev.touches[0]; if (!t) return;
        var dx = t.clientX - st.x, dy = t.clientY - st.y;
        /* 가로로 확실히 미는 손짓일 때만 기본 세로 스크롤을 막는다 */
        if (Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy) * 1.2) {
          st.horiz = true;
          if (ev.cancelable) ev.preventDefault();
        }
      } catch (eT1) { }
    };
    var tEnd = function (ev) {
      try {
        var st = HS.touch; HS.touch = null;
        var t = (ev.changedTouches && ev.changedTouches[0]) || (ev.touches && ev.touches[0]);
        var dx = 0, dy = 0;
        if (st && t) { dx = t.clientX - st.x; dy = t.clientY - st.y; }
        heroResumeSoon();
        if (st && Math.abs(dx) >= SWIPE_MIN && Math.abs(dx) > Math.abs(dy) * 0.8) {
          if (dx < 0) goHero(HS.idx + 1); else goHero(HS.idx - 1);
        }
      } catch (eT2) { heroResumeSoon(); }
    };
    var tCancel = function () { HS.touch = null; heroResumeSoon(); };
    try {
      hero.addEventListener('touchstart', tStart, { passive: true });
      hero.addEventListener('touchmove', tMove, { passive: false });
      hero.addEventListener('touchend', tEnd, { passive: true });
      hero.addEventListener('touchcancel', tCancel, { passive: true });
    } catch (eT) { }
    armHero();
  }
  function syncHero() {
    var hero = el('v381BkPhotos'); var track = el('v386HeroTrack');
    if (!hero || !track) { if (HS.hero) { clearHeroTimer(); HS.hero = null; HS.track = null; HS.slides = []; HS.n = 0; } return; }
    var slides = qsa('.v388Slide', track);
    if (hero !== HS.hero || track !== HS.track || slides.length !== HS.n || HS.slides.length !== slides.length) bindHero(hero, track, slides);
    else if (!HS.paused && !HS.timer && HS.n > 1) armHero();
  }

  /* =====================================================================
     ② 제휴·광고 카드 (메이슨리 2열) 1/N 자동·수동 넘김 + 보러가기
     ===================================================================== */
  function adSlidesFor(adEl) {
    var u = window.jb386Booking;
    if (!u || typeof u.promoSlides !== 'function') return [];
    try { return u.promoSlides(adEl.getAttribute('data-v388-city') || '') || []; } catch (e) { return []; }
  }
  function paintAd(adEl, i) {
    var slides = adSlidesFor(adEl); if (!slides.length) return -1;
    var n = slides.length; i = ((i % n) + n) % n;
    var s = slides[i];
    adEl.setAttribute('data-v388-slide', String(i));
    adEl.setAttribute('data-v388-kind', s.kind || '');
    adEl.setAttribute('data-v388-url', s.url || '');
    adEl.setAttribute('data-v388-tone', s.tone || 'klook');
    var q = function (sel) { return adEl.querySelector(sel); };
    if (q('[data-v388-ad-label]')) q('[data-v388-ad-label]').textContent = s.label || '제휴';
    if (q('[data-v388-ad-count]')) q('[data-v388-ad-count]').textContent = (i + 1) + '/' + n;
    if (q('[data-v388-ad-brand]')) q('[data-v388-ad-brand]').textContent = s.brand || '';
    if (q('[data-v388-ad-title]')) q('[data-v388-ad-title]').textContent = s.title || '';
    if (q('[data-v388-ad-desc]')) q('[data-v388-ad-desc]').textContent = s.desc || '';
    if (q('[data-v388-ad-cta]')) q('[data-v388-ad-cta]').textContent = s.cta || '보러가기';
    var dots = qsa('[data-v388-ad-dot]', adEl);
    for (var d = 0; d < dots.length; d++) { try { dots[d].classList.toggle('on', d === i); } catch (e0) { } }
    adEl._v388Idx = i;
    return i;
  }
  function syncAds() {
    var ads = qsa('.v388Ad');
    var now = Date.now();
    for (var i = 0; i < ads.length; i++) {
      var a = ads[i];
      if (!a._v388NextAt) { a._v388Idx = Number(a.getAttribute('data-v388-slide')) || 0; a._v388NextAt = now + AD_MS; }
      else if (now >= a._v388NextAt) {
        paintAd(a, (Number(a._v388Idx) || 0) + 1);
        a._v388NextAt = now + AD_MS;
      }
    }
  }
  function adNext(adEl) {
    if (!adEl) return false;
    var i = paintAd(adEl, (Number(adEl._v388Idx) || 0) + 1);
    adEl._v388NextAt = Date.now() + AD_MS;
    return i >= 0;
  }
  function adOpenCta(adEl) {
    if (!adEl) return false;
    var kind = String(adEl.getAttribute('data-v388-kind') || '');
    var url = String(adEl.getAttribute('data-v388-url') || '');
    if (kind === 'partner' || !url) {
      toast('오너 모드에서 가게를 등록해 보세요');
      try { if (window.jb381 && window.jb381.owner && typeof window.jb381.owner.open === 'function') { window.jb381.owner.open(); return true; } } catch (e0) { }
      return false;
    }
    return openUrl(url);
  }

  /* =====================================================================
     클릭 (캡처) — 광고 CTA / 광고 넘김 / 점 / 릴스 보기 / 슬라이더 점
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var dot = tg.closest('[data-v388-dot]');
      if (dot) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        var di = Number(dot.getAttribute('data-v388-dot')) || 0;
        if (HS.hero) { goHero(di); } return;
      }
      var cta = tg.closest('[data-v388-ad-cta]');
      if (cta) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
        adOpenCta(cta.closest('.v388Ad')); return;
      }
      var dotA = tg.closest('[data-v388-ad-dot]');
      if (dotA) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { }
        var ad0 = dotA.closest('.v388Ad');
        if (ad0) { paintAd(ad0, Number(dotA.getAttribute('data-v388-ad-dot')) || 0); ad0._v388NextAt = Date.now() + AD_MS; }
        return;
      }
      var nxt = tg.closest('[data-v388-ad-next]');
      if (nxt) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { }
        adNext(nxt.closest('.v388Ad')); return;
      }
      var reels = tg.closest('[data-v388-reels]');
      if (reels) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { }
        openUrl(reels.getAttribute('data-v388-reels') || reels.getAttribute('href') || ''); return;
      }
    } catch (e) { }
  }

  var started = false;
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    /* v392: 편집 화면(오너 모드·소개글 편집기)이 열려 있으면 슬라이더·광고 타이머를 멈춘다 */
    try {
      if (editingPausedNow()) {
        if (!HS.editPaused) { HS.editPaused = true; heroPause(); }
        return;
      }
      if (HS.editPaused) {
        HS.editPaused = false;
        if (HS.hero) { HS.paused = false; try { HS.hero.classList.remove('paused'); } catch (eEp0) { } armHero(); }
      }
    } catch (eEp) { }
    try { syncHero(); } catch (e1) { }
    try { syncAds(); } catch (e2) { }
  }
  function init() {
    if (started) return; started = true;
    try { document.addEventListener('click', onDocClick, true); } catch (e0) { }
    try { tick(); } catch (e1) { }
    try { setInterval(tick, 500); } catch (e2) { }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb388Extra = {
        version: VERSION, HERO_MS: HERO_MS, AD_MS: AD_MS,
        advanceHero: advanceHero, goHero: goHero, adNext: adNext, adOpenCta: adOpenCta, openUrl: openUrl,
        heroState: function () { return HS; }, paintAd: paintAd, tick: tick, fxBaseOf: fxBaseOf, FX_RAND: FX_RAND,
        heroPause: heroPause, heroResumeSoon: heroResumeSoon, editingPausedNow: editingPausedNow
      };
    }
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
