/* =====================================================================
   v402 June bee — 태블릿 · PC 데스크톱 창 UX (작업 표시줄 · 3버튼 헤더 · 드래그 리사이즈 · 맨 앞으로)
   ---------------------------------------------------------------------
   · ① 하단 고정 작업 표시줄(#v402Dock) — 화면 폭 ≥ 600px 이고 오너/직원 세션(인증)일 때만 표시
        [← 홈] | [HoneyWay] [예약 현황] [예약 대화] [오너 모드] (+ 열린 예약 대화방 알약)
        · 모든 창을 ✕ 로 닫아도 작업 표시줄은 그대로 → 버튼 탭으로 다시 열기/복원/맨 앞으로
        · 알림 배지: jb389OwnerWin.badges (pending · unseen · total) 와 동기화
        · 기존 하단 막대·시트와 0px 겹침 (html.v402DockOn + --v402DockH 로 그 막대들을 작업 표시줄 위로 비운다)
            - 번역기 홈 5칸 도크 .btools · .pad · #ch3Launcher
            - BeeChat #ch3App(탭 #ch3Tabs5 포함) · #v366CommBtn · #v396OwnerFab
            - 번역 전화 다이얼 시트 #v374Dialer (열려 있을 때 작업 표시줄 z 160001 로 맨 위 · 닫고 창 열기)
            - .v381Overlay · #toast · #liveFullModal · 중복 알약(#v400HwPill/#v400ChatPill/#v389Pill)은 숨김
   · ② 모든 분리/오너 창 상단 — / □·❐ / ✕ 3버튼 통일
        · HoneyWay(#v400HwWin) · 예약 대화방(#v400ChatWin) : □(최대화) ↔ ❐(이전 크기·위치로)
        · 예약 현황(#v389Win) : 기존 — / □·❐ / × 그대로 + 작업 표시줄 위까지만 최대화
        · 오너 모드(#v381OwnerModal) : 머리글에 — · □ 추가 (≥600px) · □ → 작업 표시줄 위 전체 화면
        · 하단 [작게 / 중간 / 전체화면] 막대(.v400SizeBar)는 CSS 로 숨김 (기존 setSize API·단위 검사 호환 유지)
   · ③ 모서리 드래그 리사이즈(터치+마우스 pointer · 최소 280×240 · 뷰포트/작업 표시줄 밖 탈출 방지)
        · .v402Resize 핸들 → HoneyWay · 예약 대화방 · 예약 현황
   · ④ bringToFront — pointerdown(capture · non-blocking) + hidden 변화 감시로 겹친 창 중
        탭한 창을 z-index(Z_BASE 100061~)로 맨 앞에 올린다 (HoneyWay · 예약 현황 · 예약 대화방 ·
        BeeChat 설정 시트(.ch3-sheet-wrap → #ch3App) · 오너 모드)
   · ⑤ v400 실기기 겹침 보정
        · AI 렌즈 #v382ErrBanner 가 상단 #aiGlassBanner(무료 AI 체험 D-3) 아래로 비켜 표시
        · HoneyWay 홈 하단 [내 가게 관리]|[예약 현황] 막대와 최소화 알약 #v389Pill 겹침 해소(위로 이동)
        · 예약 현황 가게 칩(#v389ShopChips): 태블릿에서 줄바꿈 · 폰에서는 가로 스크롤 여백 확보
        · HoneyWay 최대화 시 넓은 화면에서 가운데 정렬된 읽기 좋은 레이아웃
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems v402-loader 가 불러온다.
   · 신규 API: window.jb402TabletDesktop
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb402TabletDesktop) return;

  var VERSION = 402;
  var Z_BASE = 100061;          /* 맨 앞으로 올린 창들: 100061 ~ 100065 (작업 표시줄 100068 아래) */
  var Z_DOCK = 100068;          /* 기본 창 z(100050~100060)보다 위 · 100070+ 전체 모달보다 아래 */
  var MIN_W = 280, MIN_H = 240;
  var WIDE_PX = 600;
  var LAYER_KINDS = ['hw', 'chat', 'v389', 'owner'];
  var LAYER_IDS = { hw: 'v400HwWin', chat: 'v400ChatWin', v389: 'v389Win', owner: 'v381OwnerModal', ch3: 'ch3App' };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function hasClass(n, c) { try { return !!(n && n.classList && n.classList.contains(c)); } catch (e) { return false; } }
  function addClass(n, c) { try { if (n && n.classList && !n.classList.contains(c)) n.classList.add(c); } catch (e) { } }
  function removeClass(n, c) { try { if (n && n.classList && n.classList.contains(c)) n.classList.remove(c); } catch (e) { } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function P400() { try { return window.jb400OwnerPip || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function isAuthed() {
    try { var j = J381(); if (j && j.sector && typeof j.sector.isAuthed === 'function' && j.sector.isAuthed()) return true; } catch (e0) { }
    try { var p = P400(); if (p && typeof p.isAuthed === 'function' && p.isAuthed()) return true; } catch (e1) { }
    return false;
  }
  function isWide() {
    try { return (window.innerWidth || (document.documentElement && document.documentElement.clientWidth) || 0) >= WIDE_PX; } catch (e) { return false; }
  }
  function isShown(n) {
    try {
      if (!n || n.hidden) return false;
      var cs = window.getComputedStyle ? window.getComputedStyle(n) : null;
      if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) return false;
      return true;
    } catch (e) { return false; }
  }

  var S = {
    started: false,
    dockVisible: false, dockH: 0,
    layers: [], vis: {},
    resize: null,
    ownerMax: false,
    dockSig: '', badgeSig: '',
    glassAttached: {}, obsOwner: false
  };

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    return [
      /* ---------- ① 하단 작업 표시줄 ---------- */
      '#v402Dock{position:fixed;left:0;right:0;bottom:0;z-index:' + Z_DOCK + ';display:flex;align-items:center;gap:6px;min-height:56px;padding:6px 10px calc(6px + env(safe-area-inset-bottom,0px));background:rgba(255,255,255,.97);border-top:1.5px solid #E3CF92;box-shadow:0 -6px 20px rgba(15,23,42,.14);box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;overflow-x:auto;overflow-y:hidden;white-space:nowrap;scrollbar-width:none;-webkit-tap-highlight-color:transparent}',
      '#v402Dock::-webkit-scrollbar{display:none}',
      '#v402Dock[hidden]{display:none !important}',
      'html[data-theme="dark"] #v402Dock{background:rgba(22,26,34,.97);border-top-color:#C9A300}',
      '.v402DockBtn{flex:0 0 auto;display:inline-flex;align-items:center;gap:5px;min-height:42px;padding:0 13px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);background:rgba(128,128,128,.07);color:#1F2937;font-family:inherit;font-size:13px;font-weight:900;line-height:1;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}',
      'html[data-theme="dark"] .v402DockBtn{color:#F2F4F8;border-color:rgba(148,163,184,.35)}',
      '.v402DockBtn:active{transform:scale(.97)}',
      '.v402DockBtn.on{background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;border-color:#2B2110}',
      '.v402DockBtn.v402DockHome{background:#2B2110;color:#FFD43B;border-color:#2B2110}',
      'html[data-theme="dark"] .v402DockBtn.v402DockHome{background:#FFD43B;color:#171200}',
      '.v402DockSep{flex:none;width:1px;height:26px;background:rgba(128,128,128,.32);margin:0 2px}',
      '.v402DockSp{flex:1 1 auto;min-width:4px}',
      '.v402DockBadge{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#D92D20;color:#fff;font-style:normal;font-size:10.5px;font-weight:900;line-height:1}',
      '.v402DockBadge[hidden]{display:none !important}',
      '.v402DockBadge.amber{background:#D97706}',
      '.v402DockRoom{max-width:190px;overflow:hidden;text-overflow:ellipsis}',
      '.v402DockRoom[hidden]{display:none !important}',
      /* 작업 표시줄이 켜지면 화면 맨 아래 요소들이 가리지 않게 위로 비운다 */
      'html.v402DockOn #ch3App{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .v381Overlay{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .btools{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .pad{height:calc(var(--jb-barh) + var(--jb-sab) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v374Dialer{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .ch3-launcher{bottom:calc(86px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #toast{bottom:calc(30px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #liveFullModal{height:calc(100dvh - var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v389Pill,html.v402DockOn #v400HwPill,html.v402DockOn #v400ChatPill{display:none !important}',
      'html.v402DockOn #v366CommBtn{bottom:calc(80px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v396OwnerFab{bottom:calc(66px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      /* ---------- ② 3버튼 헤더 통일 · 최대화는 작업 표시줄 위까지 ---------- */
      '.v400SizeBar{display:none !important}',
      '#v389Win .v389Wb{width:30px;height:30px;border:0;border-radius:9px;background:rgba(43,29,0,.12);color:#2B1D00;font-size:14px;font-weight:900}',
      'html[data-theme="dark"] #v389Win .v389Wb{background:rgba(255,224,102,.2);color:#FDE68A}',
      'html.v402DockOn .v400Win.v400Full{height:calc(100dvh - var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v389Win.v389Max{height:calc(100dvh - var(--v402DockH,0px)) !important}',
      /* 오너 모드 머리글 — · □ 버튼 (≥600px 에서만) */
      '.v402Wb{flex:none;width:30px;height:30px;border:0;border-radius:50%;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:14px;font-weight:900;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0}',
      '.v402Wb:active{transform:scale(.94)}',
      '@media (max-width:599px){#v381OwnerModal .v402Wb{display:none !important}}',
      '@media (min-width:600px){#v381OwnerModal.v402OwnerMax{align-items:stretch !important;justify-content:stretch !important;padding:0 !important}}',
      '@media (min-width:600px){#v381OwnerModal.v402OwnerMax .v381Sheet{max-width:none !important;width:100% !important;max-height:none !important;height:100% !important;border-radius:0 !important;padding:16px 20px calc(20px + env(safe-area-inset-bottom,0px)) !important}}',
      '@media (min-width:600px){#v381OwnerModal.v402OwnerMax .v381Sheet > *{max-width:920px;margin-left:auto;margin-right:auto}}',
      /* ---------- ③ 드래그 리사이즈 핸들 ---------- */
      '.v402Resize{position:absolute;right:0;bottom:0;width:32px;height:32px;z-index:8;cursor:nwse-resize;touch-action:none;display:block}',
      '.v402Resize::after{content:"";position:absolute;right:7px;bottom:7px;width:12px;height:12px;border-right:2.5px solid rgba(43,33,16,.42);border-bottom:2.5px solid rgba(43,33,16,.42);border-radius:0 0 3px 0;pointer-events:none}',
      'html[data-theme="dark"] .v402Resize::after{border-color:rgba(253,224,71,.55)}',
      '.v402Resize:active{background:rgba(245,179,1,.2)}',
      '.v400Win.v400Full .v402Resize,#v389Win.v389Max .v402Resize{display:none !important}',
      /* ---------- ④ HoneyWay 최대화 — 넓은 화면에서 가운데 정렬 · 읽기 좋은 크기 ---------- */
      '@media (min-width:600px){.v400Win.v400Full .v400Tbar{height:44px;padding:0 12px 0 22px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400Ttl{font-size:15px;max-width:220px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400SubT{font-size:13px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400Wb{width:34px;height:34px;font-size:16px}}',
      '@media (min-width:600px){#v400HwWin.v400Full #v400HwBody{width:100%;max-width:680px;margin:0 auto;padding:20px 22px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwShop b{font-size:19px;max-width:420px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwSt{font-size:12px;padding:3px 10px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwSum{font-size:14px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwBtns{gap:8px;margin:10px 0}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwBtns button{min-height:48px;font-size:14px;border-radius:13px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwRow{font-size:14px;padding:10px 12px;gap:8px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwRow b{font-size:14.5px;max-width:160px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwRow button{min-height:36px;padding:0 14px;font-size:12.5px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwEmpty{padding:26px 4px;font-size:14px}}',
      /* ---------- ⑤ 실기기 겹침 보정 ---------- */
      '.v382Banner.v402UnderGlass{top:calc(var(--v402GlassBottom,64px) + 6px) !important}',
      '#v389ShopChips{padding-right:16px;scroll-padding-right:16px}',
      '@media (min-width:600px){#v389ShopChips{flex-wrap:wrap;overflow-x:visible;padding-right:0}}',
      '#v389Pill.v402PillUp{bottom:calc(124px + env(safe-area-inset-bottom,0px)) !important}'
    ].join('\n');
  }
  function injectCss() {
    try {
      if (el('v402Css')) return;
      var st = document.createElement('style'); st.id = 'v402Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ④ bringToFront (z-index 관리)
     ===================================================================== */
  function layerEl(kind) {
    var id = LAYER_IDS[kind];
    return id ? el(id) : null;
  }
  function bringToFront(kind) {
    if (!kind) return false;
    var n = layerEl(kind); if (!n) return false;
    var i = S.layers.indexOf(kind); if (i >= 0) S.layers.splice(i, 1);
    S.layers.push(kind);
    for (var k = 0; k < S.layers.length; k++) {
      var m = layerEl(S.layers[k]); if (!m) continue;
      var z = String(Z_BASE + k);
      try { if (m.style.zIndex !== z) m.style.zIndex = z; } catch (e0) { }
    }
    return true;
  }
  function topLayer() { return S.layers.length ? S.layers[S.layers.length - 1] : ''; }
  function layerZ(kind) { try { var n = layerEl(kind); return n ? Number(n.style.zIndex || 0) : 0; } catch (e) { return 0; } }

  function attachLayerObs(n) {
    if (!n || n.__v402lobs) return;
    n.__v402lobs = true;
    try {
      var mo = new MutationObserver(function () { checkVis(); });
      mo.observe(n, { attributes: true, attributeFilter: ['hidden'] });
    } catch (e) { }
  }
  /* 새로 보이게 된 창(열림) → 자동으로 맨 앞으로 */
  function checkVis() {
    for (var i = 0; i < LAYER_KINDS.length; i++) {
      var k = LAYER_KINDS[i]; var n = layerEl(k);
      if (n) attachLayerObs(n);
      var v = !!(n && isShown(n));
      if (v && !S.vis[k]) bringToFront(k);
      S.vis[k] = v;
    }
    var sw = qs('.ch3-sheet-wrap');
    S.vis.ch3 = !!(sw && isShown(sw));
  }
  function onPointerDown(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v402Dock')) return;
      var k = '';
      if (tg.closest('#v400HwWin')) k = 'hw';
      else if (tg.closest('#v400ChatWin')) k = 'chat';
      else if (tg.closest('#v389Win')) k = 'v389';
      else if (tg.closest('#v381OwnerModal')) k = 'owner';
      else if (tg.closest('.ch3-sheet-wrap')) k = 'ch3';
      if (!k) return;
      bringToFront(k);
    } catch (e) { }
  }

  /* =====================================================================
     ① 하단 작업 표시줄
     ===================================================================== */
  function ensureDock() {
    var d = el('v402Dock');
    if (d) return d;
    injectCss();
    d = document.createElement('div');
    d.id = 'v402Dock'; d.className = 'v402Dock'; d.hidden = true;
    d.setAttribute('role', 'toolbar'); d.setAttribute('aria-label', '작업 표시줄');
    d.innerHTML =
      '<button type="button" class="v402DockBtn v402DockHome" id="v402DockHome" data-v402-dock="home" aria-label="홈으로"><span aria-hidden="true">←</span> 홈</button>' +
      '<span class="v402DockSep" aria-hidden="true"></span>' +
      '<button type="button" class="v402DockBtn" id="v402DockHw" data-v402-dock="hw">HoneyWay<em class="v402DockBadge" id="v402DockHwBadge" hidden>0</em></button>' +
      '<button type="button" class="v402DockBtn" id="v402DockV389" data-v402-dock="v389">예약 현황<em class="v402DockBadge amber" id="v402DockV389Badge" hidden>0</em></button>' +
      '<button type="button" class="v402DockBtn" id="v402DockChat" data-v402-dock="chat">예약 대화<em class="v402DockBadge" id="v402DockChatBadge" hidden>0</em></button>' +
      '<button type="button" class="v402DockBtn" id="v402DockOwner" data-v402-dock="owner">오너 모드</button>' +
      '<button type="button" class="v402DockBtn v402DockRoom" id="v402DockRoom" data-v402-dock="chatRoom" hidden></button>' +
      '<span class="v402DockSp" aria-hidden="true"></span>';
    (document.body || document.documentElement).appendChild(d);
    d.addEventListener('click', onDockClick, false);
    return d;
  }
  function onDockClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b = tg.closest('[data-v402-dock]'); if (!b) return;
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      dockAction(String(b.getAttribute('data-v402-dock') || ''));
    } catch (e) { }
  }
  function closeDialerIfOpen() {
    try {
      var dl = el('v374Dialer');
      if (dl && !dl.hidden && hasClass(dl, 'v374DialOpen')) {
        if (window.jb374Beep && jb374Beep.dialer && typeof jb374Beep.dialer.close === 'function') jb374Beep.dialer.close();
      }
    } catch (e) { }
  }
  function syncDockZ() {
    var d = el('v402Dock'); if (!d) return;
    var open = false;
    try { var dl = el('v374Dialer'); open = !!(dl && !dl.hidden && hasClass(dl, 'v374DialOpen')); } catch (e0) { }
    var z = open ? '160001' : String(Z_DOCK);
    try { if (d.style.zIndex !== z) d.style.zIndex = z; } catch (e1) { }
  }
  function reapplyLayouts() {
    try { var p = P400(); if (p && p.isAuthed && p.isAuthed() && p.applyLayout) p.applyLayout(); } catch (e0) { }
    try { var w = W389(); if (w && w.state && w.state().owner && w.applyWinLayout) w.applyWinLayout(); } catch (e1) { }
  }
  function setDockVisible(show) {
    var d = el('v402Dock');
    var root = document.documentElement;
    if (!show) {
      if (d) d.hidden = true;
      removeClass(root, 'v402DockOn');
      try { root.style.setProperty('--v402DockH', '0px'); } catch (e0) { }
      if (S.dockVisible) { S.dockVisible = false; S.dockH = 0; try { reapplyLayouts(); } catch (e1) { } }
      S.dockVisible = false; S.dockH = 0;
      return false;
    }
    if (!d) d = ensureDock();
    if (d.hidden) d.hidden = false;
    if (!hasClass(root, 'v402DockOn')) addClass(root, 'v402DockOn');
    var h = d.offsetHeight || 56;
    if (h !== S.dockH) { S.dockH = h; try { root.style.setProperty('--v402DockH', h + 'px'); } catch (e2) { } }
    if (!S.dockVisible) { S.dockVisible = true; try { reapplyLayouts(); } catch (e3) { } }
    return true;
  }
  function syncDock() {
    var show = isWide() && isAuthed();
    return setDockVisible(show);
  }
  function badgeNum(which) {
    try {
      var w = W389();
      if (w && w.badges && typeof w.badges[which] === 'function') return Number(w.badges[which]()) || 0;
    } catch (e) { }
    return 0;
  }
  function setDockBadge(id, n) {
    var b = el(id); if (!b) return;
    var v = Number(n) || 0;
    if (v > 0) { var t = v > 99 ? '99+' : String(v); if (b.textContent !== t) b.textContent = t; if (b.hidden) b.hidden = false; }
    else { if (!b.hidden) b.hidden = true; }
  }
  function setOn(id, on) { var b = el(id); if (!b) return; if (on) addClass(b, 'on'); else removeClass(b, 'on'); }
  function renderDock() {
    if (!S.dockVisible) return;
    var p = P400(); var w = W389(); var j = J381();
    var hwOpen = false, chatOpen = false, chatMin = false, chatName = '';
    try { var ps = p && p.state ? p.state() : null; hwOpen = !!(ps && ps.hw && ps.hw.state === 'open'); chatOpen = !!(ps && ps.chat && ps.chat.state === 'open'); chatMin = !!(ps && ps.chat && ps.chat.state === 'min'); } catch (e0) { }
    try { var sub = el('v400ChatSub'); if (sub) chatName = String(sub.textContent || '').trim(); } catch (e1) { }
    var v389State = ''; try { v389State = String((w && w.state ? w.state().win : '') || ''); } catch (e2) { }
    var ownerOpen = false; try { var om = el('v381OwnerModal'); ownerOpen = !!(om && !om.hidden); } catch (e3) { }
    var pending = badgeNum('pending'), unseen = badgeNum('unseen'), total = badgeNum('total');
    if (!total && (pending || unseen)) total = pending + unseen;
    var roomOn = (chatOpen || chatMin) && !!chatName;
    var sig = [hwOpen ? 1 : 0, v389State, chatOpen ? 1 : 0, chatMin ? 1 : 0, chatName, ownerOpen ? 1 : 0, pending, unseen, total].join('|');
    setOn('v402DockHw', hwOpen);
    setOn('v402DockV389', v389State === 'open' || v389State === 'max');
    setOn('v402DockChat', chatOpen);
    setOn('v402DockOwner', ownerOpen);
    setDockBadge('v402DockHwBadge', total);
    setDockBadge('v402DockV389Badge', pending);
    setDockBadge('v402DockChatBadge', unseen);
    var room = el('v402DockRoom');
    if (room) {
      if (roomOn) {
        var rt = '대화 · ' + chatName;
        if (room.textContent !== rt) room.textContent = rt;
        if (room.hidden) room.hidden = false;
        if (chatOpen) addClass(room, 'on'); else removeClass(room, 'on');
      } else if (!room.hidden) room.hidden = true;
    }
    S.dockSig = sig;
  }
  function openOwnerFromDock() {
    var om = el('v381OwnerModal');
    if (om && !om.hidden) { bringToFront('owner'); return; }
    try { var p = P400(); if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(false); } catch (e0) { }
    try { var j = J381(); if (j && j.owner && typeof j.owner.open === 'function') j.owner.open(); } catch (e1) { }
    try { ensureOwnerChrome(); } catch (e2) { }
  }
  function goHome() {
    var did = false;
    closeDialerIfOpen();
    try {
      var rm = el('v381RoomModal');
      if (rm && !rm.hidden) { var j = J381(); if (j && j.room && typeof j.room.close === 'function') j.room.close(); else rm.hidden = true; did = true; }
    } catch (e0) { }
    try {
      var om = el('v381OwnerModal');
      if (om && !om.hidden) {
        var j2 = J381();
        if (j2 && j2.sector && typeof j2.sector.switchTo === 'function') j2.sector.switchTo('user'); else om.hidden = true;
        did = true;
      }
    } catch (e1) { }
    try { var ovs = qsa('.v381Overlay'); for (var i = 0; i < ovs.length; i++) { if (ovs[i] && !ovs[i].hidden) { ovs[i].hidden = true; did = true; } } } catch (e2) { }
    try {
      var m = window.JB_CH3_MESSENGER;
      if (m && typeof m.getState === 'function' && m.getState().open && typeof window.jbCloseMessenger === 'function') { window.jbCloseMessenger(); did = true; }
    } catch (e3) { }
    try { window.scrollTo(0, 0); } catch (e4) { }
    return did;
  }
  function dockAction(act) {
    if (act === 'home') { goHome(); return; }
    closeDialerIfOpen();
    if (act === 'owner') { openOwnerFromDock(); return; }
    if (act === 'hw') {
      var p = P400(); if (!p) return;
      try {
        var st = p.state();
        if (st && st.hw && st.hw.state === 'open') bringToFront('hw');
        else if (typeof p.restore === 'function') { p.restore('hw'); bringToFront('hw'); }
      } catch (e0) { }
      return;
    }
    if (act === 'v389') {
      var w = W389(); if (!w) return;
      try {
        var s = w.state();
        if (s.win === 'open' || s.win === 'max') bringToFront('v389');
        else if (s.win === 'min') { w.restore(); bringToFront('v389'); }
        else { w.openMini(); bringToFront('v389'); }
      } catch (e1) { }
      return;
    }
    if (act === 'chat' || act === 'chatRoom') {
      var p2 = P400(); if (!p2) return;
      try {
        var s2 = p2.state();
        var st2 = (s2 && s2.chat) ? s2.chat.state : 'closed';
        if (st2 === 'open') { bringToFront('chat'); return; }
        if (st2 === 'min') {
          var ok = false; try { ok = p2.restore('chat'); } catch (e2) { }
          if (ok) { bringToFront('chat'); return; }
        }
        try { if (typeof p2.openLatestChat === 'function') p2.openLatestChat(); } catch (e3) { }
        bringToFront('chat');
      } catch (e4) { }
      return;
    }
  }

  /* =====================================================================
     ② 오너 모드 머리글 — / □·❐ / ✕
     ===================================================================== */
  function ensureOwnerChrome() {
    var om = el('v381OwnerModal'); if (!om) return;
    var head = qs('.v381Head', om); if (!head) return;
    if (!S.obsOwner) { S.obsOwner = true; try { var mo = new MutationObserver(function () { ensureOwnerChrome(); checkVis(); }); mo.observe(om, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] }); } catch (eO) { } }
    var hasBtn = !!qs('.v402OwnerMinBtn', head);
    if (!hasBtn) {
      var x = qs('.v381X', head);
      var host = (x && x.parentNode) ? x.parentNode : head;
      var mk = document.createElement('button');
      mk.type = 'button'; mk.className = 'v402Wb v402OwnerMinBtn'; mk.id = 'v402OwnerMinBtn'; mk.textContent = '—';
      mk.setAttribute('data-v402-act', 'ownerMin'); mk.setAttribute('aria-label', '최소화'); mk.title = '최소화';
      var mx = document.createElement('button');
      mx.type = 'button'; mx.className = 'v402Wb v402OwnerMaxBtn'; mx.id = 'v402OwnerMaxBtn'; mx.textContent = '□';
      mx.setAttribute('data-v402-act', 'ownerMax'); mx.setAttribute('aria-label', '최대화'); mx.title = '최대화';
      if (x && x.parentNode === host) { host.insertBefore(mk, x); host.insertBefore(mx, x); }
      else { host.appendChild(mk); host.appendChild(mx); }
    }
    if (S.ownerMax) addClass(om, 'v402OwnerMax'); else removeClass(om, 'v402OwnerMax');
    var mxb = el('v402OwnerMaxBtn');
    if (mxb) {
      var t = S.ownerMax ? '❐' : '□';
      if (mxb.textContent !== t) mxb.textContent = t;
      var lab = S.ownerMax ? '이전 크기로' : '최대화';
      if (mxb.getAttribute('aria-label') !== lab) { mxb.setAttribute('aria-label', lab); mxb.title = lab; }
    }
  }
  function toggleOwnerMax() {
    S.ownerMax = !S.ownerMax;
    try { ensureOwnerChrome(); } catch (e) { }
    return S.ownerMax;
  }
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b = tg.closest('[data-v402-act]'); if (!b) return;
      var act = String(b.getAttribute('data-v402-act') || '');
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
      if (act === 'ownerMin') {
        var om = el('v381OwnerModal'); if (om) om.hidden = true;
        return;
      }
      if (act === 'ownerMax') { toggleOwnerMax(); return; }
    } catch (e) { }
  }

  /* =====================================================================
     ③ 드래그 리사이즈 (모서리 핸들)
     ===================================================================== */
  function winEl(kind) {
    if (kind === 'hw') return el('v400HwWin');
    if (kind === 'chat') return el('v400ChatWin');
    if (kind === 'v389') return el('v389Win');
    return null;
  }
  function isMaxed(kind) {
    var w = winEl(kind); if (!w) return false;
    if (kind === 'v389') return hasClass(w, 'v389Max');
    return hasClass(w, 'v400Full');
  }
  function ensureResizeHandles() {
    for (var i = 0; i < 3; i++) {
      var k = ['hw', 'chat', 'v389'][i];
      var w = winEl(k); if (!w) continue;
      if (qs('.v402Resize', w)) continue;
      var h = document.createElement('div');
      h.className = 'v402Resize'; h.setAttribute('data-v402-resize', k); h.setAttribute('aria-hidden', 'true');
      h.addEventListener('pointerdown', onResizeDown, false);
      h.addEventListener('pointermove', onResizeMove, false);
      h.addEventListener('pointerup', onResizeUp, false);
      h.addEventListener('pointercancel', onResizeUp, false);
      w.appendChild(h);
    }
  }
  function onResizeDown(ev) {
    try {
      var h = ev.currentTarget;
      var kind = String(h.getAttribute('data-v402-resize') || '');
      var w = winEl(kind); if (!w) return;
      if (isMaxed(kind)) return;
      var r = w.getBoundingClientRect();
      S.resize = { kind: kind, id: ev.pointerId, x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, w: r.width, h: r.height, left: r.left, top: r.top };
      /* 현재 위치를 상태에 기록 — 이후 최대화 ↔ 복원에서도 같은 자리 */
      try {
        if (kind === 'v389') { var ww0 = W389(); var W0 = (ww0 && ww0.state) ? ww0.state() : null; if (W0) W0.pos = { left: Math.round(r.left), top: Math.round(r.top) }; }
        else { var p0 = P400(); var st0 = (p0 && p0.state) ? p0.state() : null; if (st0 && st0[kind]) { st0[kind].left = Math.round(r.left); st0[kind].top = Math.round(r.top); } }
      } catch (ePos) { }
      try { h.setPointerCapture(ev.pointerId); } catch (e0) { }
      try { ev.preventDefault(); } catch (e1) { }
      try { ev.stopPropagation(); } catch (e2) { }
    } catch (e) { }
  }
  function onResizeMove(ev) {
    var rs = S.resize; if (!rs) return;
    try {
      var dx = (Number(ev.clientX) || 0) - rs.x, dy = (Number(ev.clientY) || 0) - rs.y;
      var vw = window.innerWidth || 0, vh = window.innerHeight || 0;
      var dh = S.dockVisible ? S.dockH : 0;
      var maxW = Math.max(MIN_W, vw - rs.left - 4);
      var maxH = Math.max(MIN_H, vh - dh - rs.top - 4);
      var nw = Math.round(clamp(rs.w + dx, MIN_W, maxW));
      var nh = Math.round(clamp(rs.h + dy, MIN_H, maxH));
      var w = winEl(rs.kind); if (!w) return;
      w.style.width = nw + 'px'; w.style.height = nh + 'px';
      if (rs.kind === 'v389') {
        var ww = W389(); var W = (ww && ww.state) ? ww.state() : null;
        if (W && W.size) { W.size.w = nw; W.size.h = nh; }
      } else {
        var p = P400(); var st = (p && p.state) ? p.state() : null;
        if (st && st[rs.kind]) { st[rs.kind].w = nw; st[rs.kind].h = nh; }
      }
      try { ev.preventDefault(); } catch (e1) { }
    } catch (e) { }
  }
  function onResizeUp(ev) {
    var rs = S.resize; if (!rs) return;
    S.resize = null;
    try {
      if (rs.kind === 'v389') {
        var ww = W389();
        if (ww && ww.applyWinLayout) ww.applyWinLayout();
        if (ww && ww.savePref) ww.savePref();
      } else {
        var p = P400();
        if (p && p.savePref) p.savePref();
      }
    } catch (e) { }
  }

  /* =====================================================================
     ⑤ 실기기 겹침 보정 — AI 렌즈 체험 배너 · 예약 현황 알약
     ===================================================================== */
  function syncGlass() {
    var b = el('v382ErrBanner'); if (!b) return;
    var g = el('aiGlassBanner');
    var gv = false, bottom = 0;
    if (g && isShown(g)) {
      try { var r = g.getBoundingClientRect(); if (r.height > 0) { gv = true; bottom = r.bottom; } } catch (e0) { }
    }
    if (gv) {
      addClass(b, 'v402UnderGlass');
      try { b.style.setProperty('--v402GlassBottom', Math.round(bottom) + 'px'); } catch (e1) { }
    } else {
      removeClass(b, 'v402UnderGlass');
      try { b.style.removeProperty('--v402GlassBottom'); } catch (e2) { }
    }
    var ebs = [b, g];
    for (var i = 0; i < ebs.length; i++) {
      var n = ebs[i]; if (!n || n.__v402gobs) continue;
      n.__v402gobs = true;
      try { var mo = new MutationObserver(function () { syncGlass(); }); mo.observe(n, { attributes: true, attributeFilter: ['hidden', 'class', 'style'] }); } catch (e3) { }
    }
  }
  function syncPillUp() {
    var p = el('v389Pill'); if (!p) return;
    var up = false;
    try {
      var fab = el('v396OwnerFab');
      if (fab && isShown(fab)) { var r = fab.getBoundingClientRect(); if (r.height > 0) up = true; }
    } catch (e0) { }
    if (up) addClass(p, 'v402PillUp'); else removeClass(p, 'v402PillUp');
  }

  /* =====================================================================
     tick · init
     ===================================================================== */
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { syncDock(); } catch (e0) { }
    if (S.dockVisible) { try { renderDock(); } catch (e1) { } try { syncDockZ(); } catch (e1z) { } }
    try { ensureResizeHandles(); } catch (e2) { }
    try { ensureOwnerChrome(); } catch (e3) { }
    try { checkVis(); } catch (e4) { }
    try { syncGlass(); } catch (e5) { }
    try { syncPillUp(); } catch (e6) { }
  }
  function onWinResize() { try { tick(); } catch (e) { } }

  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('pointerdown', onPointerDown, true); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { window.addEventListener('resize', onWinResize, false); } catch (e3) { }
    try { window.addEventListener('orientationchange', onWinResize, false); } catch (e4) { }
    try { document.addEventListener('visibilitychange', function () { try { if (!document.hidden) tick(); } catch (e5) { } }); } catch (e6) { }
    try { setInterval(tick, 500); } catch (e7) { }
    try { setTimeout(tick, 350); } catch (e8) { }
    try { setTimeout(tick, 1200); } catch (e9) { }
  }

  window.jb402TabletDesktop = {
    version: VERSION,
    Z_BASE: Z_BASE, Z_DOCK: Z_DOCK, WIDE_PX: WIDE_PX, MIN_W: MIN_W, MIN_H: MIN_H,
    state: function () { return S; },
    dockHeight: function () { return S.dockVisible ? S.dockH : 0; },
    isDockVisible: function () { return !!S.dockVisible; },
    isWide: isWide,
    isAuthed: isAuthed,
    bringToFront: bringToFront,
    topLayer: topLayer, layerZ: layerZ,
    dockAction: dockAction, goHome: goHome,
    toggleOwnerMax: toggleOwnerMax,
    sync: tick, _tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
