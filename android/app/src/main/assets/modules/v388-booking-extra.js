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
     ① 상세 사진 슬라이더 자동 넘김 (Ken Burns + 진행 바 + 점 + 터치 일시정지)
     ===================================================================== */
  var HS = { hero: null, track: null, slides: [], n: 0, idx: 0, timer: 0, resumeT: 0, paused: false, animUntil: 0, bound: false };
  function heroMs() {
    try { if (window.jb386Booking && Number(window.jb386Booking.V388_ADVANCE_MS) > 0) return Number(window.jb386Booking.V388_ADVANCE_MS); } catch (e) { }
    return HERO_MS;
  }
  function clearHeroTimer() { if (HS.timer) { try { clearTimeout(HS.timer); } catch (e) { } HS.timer = 0; } }
  function armHero() {
    clearHeroTimer();
    if (!HS.hero || HS.n < 2 || HS.paused) return;
    HS.timer = setTimeout(function () { HS.timer = 0; try { if (document.hidden || HS.paused) return; advanceHero(); } catch (e) { } }, heroMs());
  }
  function setHeroActive(i) {
    if (!HS.slides || !HS.slides.length) return;
    i = ((i % HS.n) + HS.n) % HS.n;
    HS.idx = i;
    for (var k = 0; k < HS.slides.length; k++) {
      var sl = HS.slides[k]; var on = (k === i);
      try { sl.classList.toggle('on', on); } catch (e0) { }
      var v = sl.querySelector('video');
      if (v) { try { if (on) { v.muted = true; v.play(); } else { v.pause(); } } catch (e1) { } }
    }
    for (var d = 0; d < HS.slides.length; d++) {
      var dot = HS.hero ? HS.hero.querySelector('[data-v388-dot="' + d + '"]') : null;
      if (dot) { try { dot.classList.toggle('on', d === i); } catch (e2) { } }
    }
    try { HS.hero.setAttribute('data-v388-idx', String(i)); } catch (e3) { }
    var badge = el('v386GalBadge'); if (badge) badge.textContent = '갤러리 ' + (i + 1) + '/' + HS.n;
    /* 진행 바 애니메이션을 처음부터 다시 */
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
    var w = HS.track.clientWidth || HS.hero.clientWidth || 1;
    HS.animUntil = Date.now() + 700;
    setHeroActive(i);
    try { if (typeof HS.track.scrollTo === 'function') HS.track.scrollTo({ left: i * w, behavior: 'smooth' }); else HS.track.scrollLeft = i * w; } catch (e0) { try { HS.track.scrollLeft = i * w; } catch (e1) { } }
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
    HS.paused = false; HS.idx = 0; HS.animUntil = 0;
    var w = track.clientWidth || hero.clientWidth || 1;
    var idx = Math.round((track.scrollLeft || 0) / (w || 1));
    idx = Math.max(0, Math.min(slides.length - 1, idx));
    setHeroActive(idx);
    /* 터치·포인터 → 일시정지, 손을 떼면 잠시 뒤 다시 재생 / 수동 스크롤 → 타이머 리셋 */
    var down = function () { heroPause(); };
    var up = function () { heroResumeSoon(); };
    try {
      hero.addEventListener('touchstart', down, { passive: true });
      hero.addEventListener('touchend', up, { passive: true });
      hero.addEventListener('touchcancel', up, { passive: true });
      hero.addEventListener('pointerdown', down, { passive: true });
      hero.addEventListener('pointerup', up, { passive: true });
      hero.addEventListener('pointercancel', up, { passive: true });
    } catch (eL) { }
    try {
      track.addEventListener('scroll', function () {
        if (!HS.track) return;
        if (Date.now() < HS.animUntil) return;   /* 자동 넘김 중간 스크롤은 무시 */
        var ww = HS.track.clientWidth || 1;
        var ci = Math.round((HS.track.scrollLeft || 0) / (ww || 1));
        ci = Math.max(0, Math.min(HS.n - 1, ci));
        if (ci !== HS.idx) setHeroActive(ci);
        armHero();
      }, { passive: true });
    } catch (eS) { }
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
        heroState: function () { return HS; }, paintAd: paintAd, tick: tick
      };
    }
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
