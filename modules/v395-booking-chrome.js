/* =====================================================================
   v395 June bee (1.0.195 / 395) — 77번 예약(HoneyWay) 창 상단 정리
   ---------------------------------------------------------------------
   · 일반 유저: 예약 탭(tab === 'autoreserve')에서만 #ch3App .ch3-header 와
     .v385SectorBar 를 숨기고, 화면 맨 위에 투명 배경의 [← 뒤로] · [✕ 닫기]
     플로팅 버튼만 띄운다. (친구 · 채팅 · 단체방 탭은 그대로)
   · 뒤로: 가게 상세→홈 · 예약 신청→가게 상세 · 내 예약→홈 · 예약 상세→내 예약
     (홈에서는 숨김) — 상세 hero 의 #v386BackBtn · 각 화면의 중복 뒤로 버튼은
     숨기고 이 플로팅 뒤로 버튼 하나로 통일한다.
   · 닫기 ✕: 예약 창을 닫고 예약에 오기 전 탭(친구 · 채팅 · 단체방)으로 돌아간다.
   · 가게 상세: hero 사진이 화면 맨 위까지 올라오고, 찜 · 공유 버튼은 닫기 ✕ 옆으로
     옮겨 겹치지 않게 한다. (상태 표시줄 여백 env(safe-area-inset-top) 확보)
   · 오너(사업자) 계정: [일반 모드 | 오너 모드] 토글 바(.v385SectorBar)와 프로필 헤더,
     설정 시트 [오너 모드 (사업자)], 내 가게 상세 [내 가게 관리] 를 그대로 유지한다.
   · 내 가게 상세(v395MineShop): 하단 [내 가게 관리] | [예약 현황 창] 한 줄만 남기고
     중복으로 떠 있던 최소화 알약 #v389Pill 을 숨긴다 · CTA 바 여백을 8px 로 줄여
     한 줄(약 63px)로 붙이고 아래 빈 흰 여백을 없앤다 · 오너 hero 위 모드 바가
     scrollTop 0 에서 4px 겹치던 margin-top(-10px)을 0 으로 맞춘다.
   · index.html 무증가 — v347-gems v395-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb395Chrome) return;
  var VERSION = 395;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function ch3State() { try { var m = window.JB_CH3_MESSENGER; return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function JB() { try { return window.jb381 || null; } catch (e) { return null; } }
  function currentR() {
    try { var j = JB(); if (j && j.book && j.book.state) return j.book.state(); } catch (e0) { }
    return null;
  }
  function paintR() {
    try { var j = JB(); if (j && j.book && j.book.paintState) return j.book.paintState(); } catch (e0) { }
    try { var j2 = JB(); if (j2 && j2.book && j2.book.paint) return j2.book.paint(); } catch (e1) { }
    return false;
  }
  function isOwner() {
    /* v422 ②③: 오너 모드 OFF 면 사장님 계정이어도 BeeChat 은 일반 유저 화면과 똑같이(프로필 줄 숨김 · 플로팅 뒤로/닫기) */
    try { if (window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function' && !window.jb410OwnerMode.isOn()) return false; } catch (eOff) { }
    try { var j = JB(); if (j && j.sector && j.sector.isAuthed) return !!j.sector.isAuthed(); } catch (e0) { }
    return false;
  }
  function groupsAllowed() {
    try {
      var m = window.JB_CH3_MESSENGER;
      if (m && typeof m.groupsAllowed === 'function') return !!m.groupsAllowed();
    } catch (e0) { }
    return true;
  }
  function isTabOk(t) {
    t = String(t || '');
    if (t === 'friends' || t === 'chats') return true;
    if (t === 'groups') return groupsAllowed();
    return false;
  }
  function haptic() { try { if (window.jb385Booking && window.jb385Booking.haptic) window.jb385Booking.haptic(12); } catch (e0) { } }

  var SVG_BACK = '<svg class="v395Ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg>';
  var SVG_X = '<svg class="v395Ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 6l12 12M18 6L6 18"/></svg>';

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v395ChromeCss')) return;
      var st = document.createElement('style'); st.id = 'v395ChromeCss';
      st.textContent =
        /* 일반 유저 예약 탭 — 프로필 헤더 · 모드 토글 바 숨김 */
        '#ch3App.v395BookUser .ch3-header{display:none!important}' +
        '#ch3App.v395BookUser .v385SectorBar{display:none!important}' +
        /* v398 97번: HoneyWay 홈 — 여행자 커뮤니티 플로팅 버튼 숨김 · 모드 토글 줄은 별도 행 */
        '#ch3App.v395BookHome #v366CommBtn{display:none!important}' +
        '#ch3App.v395BookOwner .v385SectorBar{position:relative!important;top:auto!important;margin:0 0 6px!important;width:100%!important;flex:none!important}' +
        '#ch3App.v395BookOwner .v385SectorBar+.v381BookRoot .v392HomeHead{margin-top:0!important}' +
        '#ch3App.v395BookOwner .v385SectorBar+.v381BookRoot .v386Top{position:relative;z-index:1}' +
        /* 홈: HoneyWay 타이틀 줄 오른쪽에 닫기 ✕ 자리 확보 */
        '#ch3App.v395BookUser .v392HomeHead{padding-right:56px!important}' +
        /* 예약 신청 · 내 예약 · 예약 상세: 위쪽 50px 투명 밴드에 플로팅 버튼 */
        '#ch3App.v395BookUser.v395PadTop .ch3-main{padding-top:calc(env(safe-area-inset-top,0px) + 50px)!important}' +
        /* 가게 상세: hero 사진이 화면 맨 위까지 (main 기본 위쪽 여백·-10px 마진 제거) */
        '#ch3App.v395BookUser.v395Flat .ch3-main{padding-top:0!important}' +
        '#ch3App.v395BookUser.v395Flat .v386Detail{margin-top:0!important}' +
        /* 중복 뒤로 버튼 숨김 — 플로팅 [← 뒤로] 하나로 통일 */
        '#ch3App.v395BookUser #v386BackBtn{display:none!important}' +
        '#ch3App.v395BookUser [data-v381-bk="backDetail"]{display:none!important}' +
        '#ch3App.v395BookUser .v394MineHead [data-v381-bk="backShops"]{display:none!important}' +
        '#ch3App.v395BookUser #v394BackMine{display:none!important}' +
        '#ch3App.v395BookUser .v381MineHead [data-v381-bk="backShops"]{display:none!important}' +
        '#ch3App.v395BookUser .v394MineHead:before{content:"";flex:none;width:40px;height:40px}' +
        /* 오너 내 가게 상세 — 중복 [예약 현황] 알약 숨김 · CTA 바 한 줄(63px) · 아래 빈 여백 제거 */
        '#ch3App.v395MineShop .ch3-main{padding-bottom:0!important}' +
        '#ch3App.v395MineShop .v393MineCtaBar{padding:8px 14px 8px!important;min-height:0}' +
        '#v389Pill.v395PillHide{display:none!important}' +
        /* 오너 모드 토글 바가 있는 상세 — scrollTop 0 에서 hero 가 모드 바 밑 4px 를 침범하지 않게(-10px 마진 보정) */
        '#ch3App.v395BookOwner #v381BookRoot.v385HasSector .v386Detail{margin-top:0!important}' +
        '#ch3App.v395BookUser .v394DTop:before{content:"";flex:none;width:40px;height:40px}' +
        '#ch3App.v395BookUser .v381MineHead:before{content:"";flex:none;width:40px;height:40px}' +
        /* 가게 상세 hero 위 찜 · 공유 버튼 — 닫기 ✕ 왼쪽으로 나란히 */
        '#ch3App.v395BookUser #v386Detail .v386HeroRight{right:56px!important;top:calc(env(safe-area-inset-top,0px) + 7px)!important}' +
        /* 플로팅 크롬 (투명 배경 · 아이콘만 · 44px 터치 영역) */
        '#ch3App .v395Chrome{position:fixed;inset:0;z-index:99996;pointer-events:none;display:block}' +
        '#ch3App .v395Chrome[hidden]{display:none!important}' +
        '#ch3App .v395Float{position:absolute;top:calc(env(safe-area-inset-top,0px) + 3px);width:44px;height:44px;min-width:44px;min-height:44px;padding:0;margin:0;border:0;border-radius:0;background:transparent;background-color:transparent;box-shadow:none;outline:none;display:inline-flex;align-items:center;justify-content:center;color:#111318;cursor:pointer;pointer-events:auto;-webkit-tap-highlight-color:transparent;font:inherit;-webkit-appearance:none;appearance:none;filter:drop-shadow(0 1px 0 rgba(255,255,255,.95)) drop-shadow(0 0 2px rgba(255,255,255,.85))}' +
        '#ch3App .v395Float:active{transform:scale(.92);opacity:.85}' +
        '#ch3App .v395Float[hidden]{display:none!important}' +
        '#ch3App .v395Float .v395Ico{width:26px;height:26px;display:block;pointer-events:none}' +
        '#ch3App #v395BackBtn{left:8px}' +
        '#ch3App #v395CloseBtn{right:8px}' +
        'html[data-theme="dark"] #ch3App .v395Float{color:#F2F4F8;filter:drop-shadow(0 1px 2px rgba(0,0,0,.9)) drop-shadow(0 0 2px rgba(0,0,0,.7))}' +
        '#ch3App .v395Chrome.v395OnHero .v395Float,html[data-theme="dark"] #ch3App .v395Chrome.v395OnHero .v395Float{color:#FFFFFF;filter:drop-shadow(0 1px 2px rgba(0,0,0,.85)) drop-shadow(0 0 4px rgba(0,0,0,.5))}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     이전 탭 기억 — 예약 탭에 오기 전에 보던 BeeChat 탭
     ===================================================================== */
  var prevTab = 'friends';
  function rememberPrev(tab) {
    tab = String(tab || '');
    if (isTabOk(tab) && tab !== 'autoreserve') prevTab = tab;
  }
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var tb = tg.closest('[data-act="tab"]');
      if (tb) {
        var to = String(tb.getAttribute('data-tab') || '');
        var s = ch3State(); var cur = s ? String(s.tab || '') : '';
        if (to === 'autoreserve') { if (cur && cur !== 'autoreserve') rememberPrev(cur); }
        else if (to && cur === 'autoreserve') rememberPrev(to);
      }
    } catch (e0) { }
    scheduleSync();
  }
  function installOpenWrap() {
    try {
      if (typeof window.jbOpenMessenger === 'function' && !window.jbOpenMessenger.__v395wrap) {
        var orig = window.jbOpenMessenger;
        var w = function (opts) {
          try {
            opts = (typeof opts === 'object' && opts) ? opts : {};
            var s = ch3State();
            if (opts.tab === 'autoreserve') { if (s && s.tab && s.tab !== 'autoreserve') rememberPrev(s.tab); }
            else if (opts.tab && s && s.open && s.tab === 'autoreserve') rememberPrev(opts.tab);
          } catch (e0) { }
          var r = orig.apply(this, arguments);
          scheduleSync();
          return r;
        };
        w.__v395wrap = true;
        window.jbOpenMessenger = w;
        try { if (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.open === orig) window.JB_CH3_MESSENGER.open = w; } catch (e1) { }
      }
    } catch (e2) { }
  }

  /* =====================================================================
     플로팅 버튼 동작
     ===================================================================== */
  function directBack(view) {
    var r = currentR(); if (!r) return false;
    r.msg = ''; r.err = ''; r.msgKind = 'ok';
    if (view === 'shop') r.view = 'shops';
    else if (view === 'book') r.view = 'shop';
    else if (view === 'mine') r.view = 'shops';
    else if (view === 'mineDetail') { r.view = 'mine'; r.detailBk = null; r.v394Acc = {}; }
    else return false;
    paintR();
    return true;
  }
  function onBackClick(ev) {
    try { if (ev) { ev.preventDefault(); ev.stopPropagation(); } } catch (e0) { }
    haptic();
    var r = currentR(); var view = r ? String(r.view || 'shops') : 'shops';
    var tgt = null;
    try {
      if (view === 'shop') tgt = el('v386BackBtn') || qs('#ch3Main [data-v381-bk="backShops"]');
      else if (view === 'book') tgt = qs('#ch3Main [data-v381-bk="backDetail"]');
      else if (view === 'mine') tgt = qs('#ch3Main .v394MineHead [data-v381-bk="backShops"]') || qs('#ch3Main .v381MineHead [data-v381-bk="backShops"]') || qs('#ch3Main [data-v381-bk="backShops"]');
      else if (view === 'mineDetail') tgt = el('v394BackMine');
    } catch (e1) { tgt = null; }
    if (tgt && tgt.click) { try { tgt.click(); } catch (e2) { directBack(view); } }
    else directBack(view);
    scheduleSync();
  }
  function goTab(tab) {
    tab = String(tab || '');
    if (!isTabOk(tab)) tab = 'friends';
    var b = qs('#ch3Tabs5 [data-act="tab"][data-tab="' + tab + '"]');
    if (b && b.click) { try { b.click(); return true; } catch (e0) { } }
    try { if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ tab: tab }); return true; } } catch (e1) { }
    return false;
  }
  function onCloseClick(ev) {
    try { if (ev) { ev.preventDefault(); ev.stopPropagation(); } } catch (e0) { }
    haptic();
    var tab = prevTab;
    if (!isTabOk(tab)) tab = 'friends';
    goTab(tab);
    scheduleSync();
  }

  /* =====================================================================
     플로팅 크롬 DOM · 상태 동기화
     ===================================================================== */
  function buildChrome() {
    var c = document.createElement('div');
    c.id = 'v395Chrome'; c.className = 'v395Chrome';
    c.innerHTML = '<button type="button" id="v395BackBtn" class="v395Float v395Back" aria-label="뒤로 가기" title="뒤로 가기">' + SVG_BACK + '</button>' +
      '<button type="button" id="v395CloseBtn" class="v395Float v395Close" aria-label="닫기" title="닫기">' + SVG_X + '</button>';
    var b = qs('#v395BackBtn', c); var x = qs('#v395CloseBtn', c);
    if (b) b.addEventListener('click', onBackClick, false);
    if (x) x.addEventListener('click', onCloseClick, false);
    return c;
  }
  function setCls(node, cls, on) {
    try { if (on) node.classList.add(cls); else node.classList.remove(cls); } catch (e) { }
  }

  var lastSig = '';
  function sync() {
    var app = el('ch3App'); if (!app) return;
    var s = ch3State();
    var active = !!(s && s.open && s.view === 'tabs' && s.tab === 'autoreserve' && !s.sheet);
    var owner = !!isOwner();
    var user = !!(active && !owner);
    var r = currentR();
    var view = String((r && r.view) || 'shops');
    var flat = user && view === 'shop';
    var padTop = user && (view === 'book' || view === 'mine' || view === 'mineDetail');
    var showBack = user && view !== 'shops' && view !== '';
    var mineShop = false;
    try {
      if (active && view === 'shop' && r && r.shop && r.shop.shopId) {
        var jj = JB(); mineShop = !!(jj && jj.isMyShop && jj.isMyShop(r.shop.shopId));
      }
    } catch (eMS) { }
    var c = el('v395Chrome');
    var bookHome = !!(active && view === 'shops');
    var sig = (active ? 1 : 0) + '|' + (owner ? 1 : 0) + '|' + (user ? 1 : 0) + '|' + view + '|' + (flat ? 1 : 0) + '|' + (padTop ? 1 : 0) + '|' + (showBack ? 1 : 0) + '|' + (mineShop ? 1 : 0) + '|' + (bookHome ? 1 : 0);
    var domOk = user ? !!(c && c.parentNode === app) : !c;
    if (sig === lastSig && domOk) return;
    lastSig = sig;
    setCls(app, 'v395BookUser', user);
    setCls(app, 'v395BookOwner', !!(active && owner));
    setCls(app, 'v395Flat', flat);
    setCls(app, 'v395PadTop', padTop);
    setCls(app, 'v395MineShop', mineShop);
    /* v398 97번: HoneyWay 홈 — 여행자 커뮤니티 플로팅 버튼 숨김 + 모드 토글 줄 분리 */
    setCls(app, 'v395BookHome', bookHome);
    /* 내 가게 상세에선 [예약 현황 창] 이 이미 있으니 최소화 알약 #v389Pill 숨김 · 벗어나면 복원 */
    try { if (window.jb389OwnerWin && typeof window.jb389OwnerWin.refreshPill === 'function') window.jb389OwnerWin.refreshPill(); } catch (ePill) { }
    if (!user) {
      if (c && c.parentNode) c.parentNode.removeChild(c);
      return;
    }
    if (!c || c.parentNode !== app) {
      if (c && c.parentNode) c.parentNode.removeChild(c);
      c = buildChrome();
      app.appendChild(c);
    }
    var b = el('v395BackBtn'); if (b) b.hidden = !showBack;
    var x = el('v395CloseBtn'); if (x) x.hidden = false;
    if (flat) c.classList.add('v395OnHero'); else c.classList.remove('v395OnHero');
    try { c.setAttribute('data-v395-view', view); } catch (e0) { }
  }

  var sched = false;
  function scheduleSync() {
    if (sched) return; sched = true;
    setTimeout(function () { sched = false; try { sync(); } catch (e) { } }, 0);
  }

  /* =====================================================================
     관찰자 — #ch3App 이 생기면 전체 관찰, DOM 이 바뀔 때마다 가볍게 동기화
     ===================================================================== */
  var appObs = null, appAttrObs = null, bodyObs = null;
  function attachAppObs() {
    var app = el('ch3App'); if (!app || appObs) return;
    try {
      appObs = new MutationObserver(function () { scheduleSync(); });
      appObs.observe(app, { childList: true, subtree: true });
      appAttrObs = new MutationObserver(function () { scheduleSync(); });
      appAttrObs.observe(app, { attributes: true, attributeFilter: ['hidden', 'class'] });
      scheduleSync();
    } catch (e) { }
  }
  function startObserve() {
    try {
      if (!document.body) return;
      if (!bodyObs) {
        bodyObs = new MutationObserver(function () { try { if (!appObs && el('ch3App')) attachAppObs(); } catch (e0) { } });
        bodyObs.observe(document.body, { childList: true });
      }
      if (el('ch3App')) attachAppObs();
    } catch (e) { }
  }

  function init() {
    try {
      injectCss();
      installOpenWrap();
      try { document.addEventListener('click', onDocClickCapture, true); } catch (e0) { }
      startObserve();
      scheduleSync();
      try { setTimeout(scheduleSync, 250); } catch (e1) { }
      try { setTimeout(scheduleSync, 1000); } catch (e2) { }
      try { setTimeout(scheduleSync, 2000); } catch (e3) { }
    } catch (e) { }
  }

  window.jb395Chrome = {
    version: VERSION,
    sync: sync,
    prevTab: function () { return prevTab; },
    isOwner: isOwner,
    onBack: onBackClick,
    onClose: onCloseClick
  };

  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
