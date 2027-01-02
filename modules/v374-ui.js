/* =====================================================================
   v374 🎨 UI 폴리시 · 햅틱 · 스와이프 탭 · QR 구분 · 커뮤니티 계정 통합
     · 기본 라이트 모드(index.html 부트) · 오늘 땡처리 팝업 다크 고정
     · 여행 비서/커뮤니티 하단 배너·푸터 바닥 정렬 · 번역기 상단 sticky
     · 번역기 하단 5아이콘 A안(다크 미니멀) 통일 · PRO 배지 통일 · 겹침 CSS
     · 비서 ↔ 번역기 부드러운 슬라이드+페이드(transform+opacity cubic-bezier)
     · 2·3탭 화면 좌우 스와이프 전환(|dx|>|dy|*1.5 · |dx|>=50 + 진동)
     · QR 2종 구분(👤 내 친구 QR 꿀벌노랑 / 📲 앱 설치 QR 블루·민트 + 플로팅 숨김)
     · 커뮤니티 ↔ BeeChat 단일 Google 계정(연동 시 ‘연동되었습니다’ 토스트 + 1줄 배지)
     · 화면 모드 하이라이트 수정(jb285.swipeMode → jb371Modes)
     · 앱 전역 햅틱(jb374Haptic) + 꾹 누름 LONG_PRESS 햅틱
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb374UI) return;
  var VERSION = 374;
  var LS_SOUND = 'jb_beechat_notif_sound_v1';
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function toast(m) {
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e2) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e3) { }
  }

  /* =====================================================================
     A. 햅틱 — 네이티브 performHapticFeedback 우선 · navigator.vibrate 폴백
     ===================================================================== */
  function haptic(kind) {
    var k = String(kind || 'tap').toLowerCase();
    var isLong = (k === 'long' || k === 'longpress' || k === 'long_press');
    var ms = isLong ? 28 : 15;
    try {
      var B = window.AndroidBridge || null;
      if (B && typeof B.hapticFeedback === 'function') { if (B.hapticFeedback(isLong ? 'long' : 'tap')) return true; }
      if (B && typeof B.haptic === 'function') { if (B.haptic(ms)) return true; }
    } catch (e0) { }
    try { var N = window.AndroidNative || null; if (N && typeof N.haptic === 'function') { if (N.haptic(ms)) return true; } } catch (e1) { }
    try { if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') { navigator.vibrate(ms); return true; } } catch (e2) { }
    return false;
  }
  window.jb374Haptic = haptic;

  /* 앱 전역 꾹 누름(Long-press) 햅틱 — 말풍선·사진·메뉴·카드·버튼 등 어디서든 480ms 누르면 LONG_PRESS 진동 */
  function wireLongPress() {
    if (window.__v374HapticLP) return; window.__v374HapticLP = true;
    var tmr = 0, sx = 0, sy = 0, fired = false;
    function cancel() { try { if (tmr) clearTimeout(tmr); tmr = 0; } catch (e) { } }
    function isTarget(tg) {
      if (!tg || !tg.closest) return false;
      try {
        return !!tg.closest('.ch3-bubble,.ch3-msg,.ch3-imgbubble,.v276post,.v373wItem,.v347qcard,.v215card,.v215acc,.v372tile,.v276item,.v373Card,.v215btn,button,a,[role="button"],img,.v265cell,.v214cell,.v234tile,.v347q4,.v329Fab,.v363-qrcard,.v374SmAir'); }
      catch (e) { return false; }
    }
    document.addEventListener('pointerdown', function (ev) {
      try {
        if (ev.button != null && ev.button !== 0) return;
        if (!ev.isPrimary && ev.pointerType !== 'touch') return;
        if (!isTarget(ev.target)) return;
        sx = Number(ev.clientX) || 0; sy = Number(ev.clientY) || 0; fired = false;
        cancel();
        tmr = setTimeout(function () { tmr = 0; fired = true; haptic('long'); }, 480);
      } catch (e0) { }
    }, true);
    document.addEventListener('pointermove', function (ev) {
      if (!tmr) return;
      try { var dx = (Number(ev.clientX) || 0) - sx, dy = (Number(ev.clientY) || 0) - sy; if (dx * dx + dy * dy > 12 * 12) cancel(); } catch (e1) { }
    }, true);
    document.addEventListener('pointerup', cancel, true);
    document.addEventListener('pointercancel', cancel, true);
    document.addEventListener('contextmenu', function (ev) {
      /* 안드로이드 길게 누르기 메뉴가 떠도 햅틱이 없을 때의 보조 */
      try { if (!fired && isTarget(ev.target)) haptic('long'); } catch (e2) { }
    }, true);
  }

  /* =====================================================================
     B. CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v374UiCss')) return;
      var st = document.createElement('style'); st.id = 'v374UiCss';
      st.textContent =
        /* ① 오늘 땡처리 팝업 — 라이트 모드에서도 다크 고정 */
        '#v355DealsPop .v355dpCard{background:#151a23 !important;color:#f1f5f9 !important;border-color:rgba(255,255,255,.16) !important}' +
        '#v355DealsPop .v355dpIco{background:linear-gradient(150deg,#7f1d1d,#991b1b) !important}' +
        '#v355DealsPop #v355DealsTitle{color:#fef2f2 !important}' +
        '#v355DealsPop .v355dpOnly{background:rgba(127,29,29,.65) !important;color:#fecaca !important;border-color:#fca5a5 !important}' +
        '#v355DealsPop .v355dpLead,#v355DealsPop .v355dpUpd,#v355DealsPop .v355dpMeta{color:#94a3b8 !important}' +
        '#v355DealsPop .v355dpDeal{background:#1e2532 !important;border-color:rgba(255,255,255,.12) !important;color:#f1f5f9 !important}' +
        '#v355DealsPop .v355dpPrice{color:#fca5a5 !important}' +
        '#v355DealsPop .v355dpDrop{background:#4c1d1d !important;color:#fecaca !important}' +
        '#v355DealsPop .v355dpCity small,#v355DealsPop .v355dpBook{color:#fdba74 !important}' +
        '#v355DealsPop .v355dpMore{border-color:rgba(255,255,255,.18) !important;color:#94a3b8 !important}' +
        '#v355DealsPop .v355dpBtn{background:#1e2532 !important;border-color:rgba(255,255,255,.16) !important;color:#f1f5f9 !important}' +

        /* ② 여행 비서 · 커뮤니티 하단 배너·푸터 바닥 정렬 */
        '#aiModal > .procard{display:flex !important;flex-direction:column !important}' +
        '#aiModal > .procard > #aiMainBox{display:flex !important;flex-direction:column !important;flex:1 1 auto !important}' +
        '#aiMainBox > #v358PlaceTrip{margin-top:auto !important}' +
        '#aiMainBox > #v210AiFooter{margin-top:auto !important}' +
        '#aiMainBox > #v358PlaceTrip:not([hidden]) ~ #v210AiFooter{margin-top:0 !important}' +
        '#v276CommCard{display:flex !important;flex-direction:column !important}' +
        '#v276CommCard > #v358PlaceComm{margin-top:auto !important}' +
        '#v276CommCard > #v287CommFoot{margin-top:auto !important}' +
        '#v276CommCard > #v358PlaceComm:not([hidden]) ~ #v287CommFoot{margin-top:0 !important}' +

        /* 03 번역기 상단 — 스크롤해도 상태바/윗여백 아래로 내려가지 않게 sticky */
        'body:not(.v374NoSticky) .wrap > header > .brand{position:sticky;top:0;z-index:40;background:var(--bg,#FFF8EC)}' +
        'body:not(.v374NoSticky) .wrap > header > .langbar{position:sticky;top:var(--v374bh,44px);z-index:39;background:var(--bg,#FFF8EC)}' +
        '.wrap > header > .langbar{padding-top:4px;padding-bottom:4px}' +
        '#swapBtn{min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center}' +

        /* 04 번역기 하단 5아이콘 — 여행 비서 A안 스타일 */
        '#bottomToolsBar .v269qbtn .v269qico{background:transparent !important;box-shadow:none !important;font-size:0 !important;border-radius:22px !important;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center}' +
        '#bottomToolsBar .v269qbtn .v269qico .v372tile{width:42px;height:42px;border-radius:13px;background:#1E293B;border:1.5px solid #334155}' +
        '#bottomToolsBar .v269qbtn .v269qico .v372tile svg{width:72%;height:72%}' +
        '#bottomToolsBar .v269qbtn .v269qico > span:not(.v372tile):not(.v311dockLock){display:none !important}' +
        '#bottomToolsBar .v269qbtn .v269qico .v311dockLock{position:absolute;right:-2px;bottom:-2px;font-size:11px;line-height:1}' +
        '#bottomToolsBar .v269qbtn{position:relative;-webkit-tap-highlight-color:transparent}' +
        '#bottomToolsBar .v269qbtn:active{transform:scale(.94)}' +

        /* 05 PRO 배지 통일(파랑 우상단) — AI 튜터 · 커뮤니티 자동 예약 */
        '#v265CallPro.v265pro{background:linear-gradient(135deg,#3B82F6,#2563EB) !important;color:#fff !important;border:0 !important;top:6px !important;right:calc(50% - 38px) !important;padding:1px 6px !important;font-size:9px !important;line-height:1.35 !important;box-shadow:0 1px 4px rgba(37,99,235,.45)}' +
        '#v276Grid #v276IcoAutoReserve .v366commPrem{background:linear-gradient(135deg,#3B82F6,#2563EB) !important;color:#fff !important;border:0 !important;right:2px !important;top:2px !important;box-shadow:0 1px 4px rgba(37,99,235,.45)}' +

        /* 06 겹침 정리 */
        '#v229CourseIn{padding-right:92px !important}' +
        '#v215ToolScroll{padding-bottom:96px !important}' +
        '#v276BoardPanel .v329Fab,#v276QaPanel .v329Fab,#v276SharePanel .v329Fab{display:none !important}' +
        '#v276BoardList,#v276QaList,#v276SharePanel .v276feed{padding-top:10px !important;scroll-margin-top:8px}' +
        '#v276CommCard{scroll-padding-top:110px}' +
        '#v276BoardList > article:first-child,#v276QaList > article:first-child{margin-top:2px}' +
        '#v276BoardPanel .v307panelHead,#v276QaPanel .v307panelHead,#v276SharePanel .v307panelHead{background:var(--bg,#FFF8EC)}' +
        /* 커뮤니티 자유게시판은 상단 [내 글][글쓰기] 헤더가 이미 있어 + 플로팅과 중복 */

        /* 07 비서 ↔ 번역기 부드러운 전환 (커뮤니티 ↔ 비서와 같은 transform+opacity cubic-bezier) */
        '@keyframes v374InR{0%{transform:translate3d(100%,0,0);opacity:.55}100%{transform:translate3d(0,0,0);opacity:1}}' +
        '@keyframes v374OutR{0%{transform:translate3d(0,0,0);opacity:1}100%{transform:translate3d(100%,0,0);opacity:.55}}' +
        '@keyframes v374TrIn{0%{transform:translate3d(-26px,0,0);opacity:.55}100%{transform:translate3d(0,0,0);opacity:1}}' +
        '.v374inR{animation:v374InR 300ms cubic-bezier(.22,.72,.2,1) both !important;will-change:transform,opacity}' +
        '.v374outR{animation:v374OutR 260ms cubic-bezier(.22,.72,.2,1) both !important;will-change:transform,opacity}' +
        '.v374trIn{animation:v374TrIn 280ms cubic-bezier(.22,.72,.2,1) both !important;will-change:transform,opacity}' +
        '@media (prefers-reduced-motion:reduce){.v374inR,.v374outR,.v374trIn{animation:none !important}}' +

        /* 08 QR 2종 구분 */
        '#v341QrModal.v374InstallQr .v341qrCard,#v341QrModal.v374InstallQr .v341qrM{background:linear-gradient(170deg,#E8F7FF 0%,#E6FFF6 100%) !important;border-color:#7DD3FC !important;color:#0C4A6E !important}' +
        '#v341QrModal.v374InstallQr .v341qrTtl{color:#0C4A6E !important}' +
        '#v341QrModal.v374InstallQr .v341qrGuide{color:#0E7490 !important}' +
        '#v341QrModal.v374InstallQr .v341qrFrame{background:#FFFFFF !important;border-color:#7DD3FC !important;box-shadow:0 6px 18px rgba(14,116,144,.14) !important}' +
        '#v341QrModal.v374InstallQr .v341qrAct.v341qrShare{background:linear-gradient(135deg,#0EA5E9,#06B6D4) !important;border-color:#0369A1 !important;color:#fff !important}' +
        '#v341QrModal.v374InstallQr .v341qrAct.v341qrCopy{background:#F0FDFA !important;border-color:#5EEAD4 !important;color:#0F766E !important}' +
        '#v341QrModal.v374InstallQr .v341qrClose{background:linear-gradient(135deg,#0284C7,#0891B2) !important;border-color:#075985 !important;color:#fff !important}' +
        '#v341QrModal.v374InstallQr .v341qrLink{color:#0369A1 !important}' +
        '#v341QrModal.v374InstallQr .v341qrX{background:#FFFFFF !important;border-color:#7DD3FC !important;color:#0C4A6E !important}' +
        '.v374QrBadge{display:flex;align-items:center;justify-content:center;gap:6px;align-self:center;margin:0 auto 10px;padding:6px 14px;border-radius:999px;font-size:13.5px;font-weight:900;letter-spacing:-.2px;width:fit-content}' +
        '.v374QrBadge.friend{background:linear-gradient(135deg,#FFE066,#FFD43B);color:#171200;border:1.5px solid #2B2110;box-shadow:0 2px 0 #2B2110}' +
        '.v374QrBadge.install{background:linear-gradient(135deg,#0EA5E9,#06B6D4);color:#fff;border:1.5px solid #0369A1;box-shadow:0 2px 6px rgba(2,132,199,.35)}' +
        'body.v374QrOpen #ch3Launcher,body.v374QrOpen #v291TrCommTab,body.v374QrOpen #swipeHintRight,body.v374QrOpen #v366CommBtn{display:none !important}' +

        /* 09 커뮤니티 계정 1줄 배지 */
        '.v374AcctBadge{display:flex;align-items:center;gap:8px;padding:10px 12px;border-radius:12px;background:rgba(22,163,74,.10);border:1.5px solid rgba(22,163,74,.40);color:#166534;font-size:13px;font-weight:900;line-height:1.3;word-break:keep-all}' +
        'html[data-theme="dark"] .v374AcctBadge{background:rgba(22,163,74,.18);color:#bbf7d0;border-color:rgba(74,222,128,.45)}' +
        '.v374AcctBadge small{font-weight:800;color:#15803d;opacity:.85}' +
        '.v374AcctLink{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:46px;border-radius:13px;border:1.5px solid #2563EB;background:linear-gradient(135deg,#3B82F6,#2563EB);color:#fff;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v374AcctLink:active{transform:scale(.985)}' +
        '.v374AcctNote{font-size:11.5px;font-weight:700;color:var(--sub,#64748b);margin:6px 2px 0;line-height:1.45}' +
        '.v374commAv{display:inline-block;width:22px;height:22px;border-radius:50%;object-fit:cover;vertical-align:-5px;margin-right:5px;border:1px solid var(--line,#e2e8f0);background:#e2e8f0}' +

        /* 10 번역기 다시 번역 버튼 */
        '#v374RetryRow{display:flex;justify-content:flex-end;margin:6px 2px 0}' +
        '#v374RetryBtn{min-height:34px;padding:4px 12px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '#v374RetryBtn:active{transform:scale(.95)}' +
        '#v374ConsentModal{position:fixed;inset:0;z-index:150000;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(8,10,16,.6)}' +
        '#v374ConsentModal[hidden]{display:none !important}' +
        '#v374ConsentModal .v374cmCard{width:min(420px,100%);border-radius:18px;padding:18px 16px;background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);font-family:inherit}' +
        '#v374ConsentModal b{display:block;font-size:15.5px;font-weight:900;line-height:1.35;margin:0 0 6px}' +
        '#v374ConsentModal p{font-size:12.5px;font-weight:700;line-height:1.5;color:var(--sub,#64748b);margin:0 0 12px}' +
        '#v374ConsentModal .v374cmBtns{display:flex;gap:8px}' +
        '#v374ConsentModal button{flex:1 1 0;min-height:44px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '#v374ConsentModal button.pri{background:linear-gradient(135deg,#FF7A1A,#F97316);border-color:#C2410C;color:#fff}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     C. 번역기 하단 5아이콘 A안 타일
     ===================================================================== */
  function decorateBottomIcons() {
    try {
      var icons = window.jb372Icons; if (!icons || typeof icons.svg !== 'function') return false;
      var map = { cam: 'camera', map: 'map', taxi: 'taxi', alltools: 'toolbox', airport: 'airplane', prep: 'checklist', all: 'toolbox', flight: 'airplane', tools: 'toolbox' };
      var bar = el('bottomToolsBar'); if (!bar) return false;
      var btns = qsa('.v269qbtn', bar);
      for (var i = 0; i < btns.length; i++) {
        var btn = btns[i], qico = btn.querySelector('.v269qico'); if (!qico) continue;
        if (qico.getAttribute('data-v374-tile') === '1') continue;
        var key = '';
        try { key = String(btn.getAttribute('data-v311-dock') || btn.getAttribute('data-tool') || btn.getAttribute('data-q') || btn.getAttribute('data-run') || btn.getAttribute('data-id') || ''); } catch (e0) { }
        var qcls = String(qico.className || '');
        var m = qcls.match(/v273i-([a-z]+)/i); var clsKey = m ? m[1].toLowerCase() : '';
        if (!key) key = clsKey || (btn.id === 'v269CamBtn' ? 'cam' : (btn.id === 'v287MapBtn' ? 'map' : ''));
        var glyph = map[clsKey] || map[key] || (/taxi|택시/.test(btn.textContent || '') ? 'taxi' : (/airport|공항|비행/.test(btn.textContent || '') ? 'airplane' : 'toolbox'));
        qico.innerHTML = '<span class="v372tile">' + icons.svg(glyph) + '</span>' + (/v311dockLock/.test(qico.innerHTML) ? '' : '');
        qico.setAttribute('data-v374-tile', '1');
      }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     D. 스와이프 탭 — 2·3+ 탭 화면 좌우 스와이프 전환
     ===================================================================== */
  function swipeTabsHandler(tg, dx) {
    /* 1) 공항 흡연실 지역 탭 */
    try {
      var air = tg && tg.closest ? tg.closest('#v374SmWrap') : null;
      if (air && window.jb374Airports && typeof window.jb374Airports.swipeRegion === 'function') {
        var ok = window.jb374Airports.swipeRegion(dx < 0 ? 'left' : 'right');
        if (ok) haptic('tap');
        return ok;
      }
    } catch (eA) { }
    /* 2) 일반 탭 목록 */
    var list = null;
    try { list = tg && tg.closest ? tg.closest('.v363-tabs,[role="tablist"],.v374SwipeTabs') : null; } catch (e0) { }
    if (!list) return false;
    /* v388 61번: [일반 모드 | 오너 모드] 탭바(.v385SectorBar)와 data-no-swipe 탭바는 스와이프로 바꾸지 않는다 */
    try {
      if (list.getAttribute && list.getAttribute('data-no-swipe') != null) return false;
      if (list.id === 'v385SectorBar' || (list.classList && list.classList.contains('v385SectorBar'))) return false;
      if (tg && tg.closest && tg.closest('[data-no-swipe]')) return false;
    } catch (eNS) { }
    var tabs = qsa('button[role="tab"],.v363-tab,[data-v374-tab]', list).filter(function (b) { try { return getComputedStyle(b).display !== 'none'; } catch (e1) { return true; } });
    if (tabs.length < 2) return false;
    var cur = 0;
    for (var i = 0; i < tabs.length; i++) {
      var on = tabs[i].classList.contains('on') || tabs[i].getAttribute('aria-selected') === 'true';
      if (on) { cur = i; break; }
    }
    var next = cur + (dx < 0 ? 1 : -1);
    if (next < 0 || next >= tabs.length) return false;
    var H377 = window.jb377Haptic;
    var n377 = (H377 && typeof H377.last === 'function') ? H377.last().seq : -1;
    try { tabs[next].click(); } catch (e2) { return false; }
    var n377b = (H377 && typeof H377.last === 'function') ? H377.last().seq : -1;
    if (n377b === n377) haptic('tap');
    return true;
  }
  function wireSwipe() {
    if (window.__v374Swipe) return; window.__v374Swipe = true;
    var st = null;
    document.addEventListener('touchstart', function (ev) {
      try {
        if (!ev || !ev.touches || ev.touches.length !== 1) { st = null; return; }
        var t = ev.touches[0];
        st = { x: Number(t.clientX) || 0, y: Number(t.clientY) || 0, tg: ev.target, at: Date.now() };
      } catch (e0) { st = null; }
    }, { passive: true, capture: true });
    document.addEventListener('touchend', function (ev) {
      try {
        if (!st) return;
        var t = ev && ev.changedTouches && ev.changedTouches[0]; if (!t) { st = null; return; }
        var dx = (Number(t.clientX) || 0) - st.x, dy = (Number(t.clientY) || 0) - st.y;
        var s = st; st = null;
        if (Date.now() - s.at > 800) return;
        if (Math.abs(dx) < 50) return;
        if (Math.abs(dx) <= Math.abs(dy) * 1.5) return;
        /* 세로 스크롤 중이거나 입력칸·모달 내부 컨트롤은 건드리지 않는다 */
        var tg = s.tg;
        try { if (tg && tg.closest && tg.closest('input,textarea,select,[contenteditable="true"]')) return; } catch (eI) { }
        var v377handled = swipeTabsHandler(tg, dx);
        /* v377: 커뮤니티 안 탭바 스와이프로 탭을 바꿨으면 v178 전역 스와이프(커뮤니티 닫기)까지 가지 않게 끊는다 */
        if (v377handled) { try { if (tg && tg.closest && tg.closest('#v276CommModal')) ev.stopPropagation(); } catch (eP) { } }
      } catch (e2) { }
    }, { passive: true, capture: true });
  }

  /* =====================================================================
     E. QR 2종 구분
     ===================================================================== */
  function decorateFriendQr() {
    try {
      var pane = el('v363PaneQr'); if (!pane) return false;
      /* v376 ⑥: 「내 친구 QR」 배지 완전 삭제 — 큰 QR 만 깔끔하게 (앱 설치 QR 배지는 그대로) */
      var olds = pane.querySelectorAll('.v374QrBadge.friend,#v374FriendQrBadge');
      for (var i = 0; i < olds.length; i++) { try { if (olds[i].parentNode) olds[i].parentNode.removeChild(olds[i]); } catch (e0) { } }
      return true;
    } catch (e) { return false; }
  }
  function decorateInstallQr() {
    try {
      var m = el('v341QrModal'); var open = !!(m && !m.hidden);
      try { document.body.classList.toggle('v374QrOpen', open); } catch (eB) { }
      if (!open) return false;
      if (!m.classList.contains('v374InstallQr')) m.classList.add('v374InstallQr');
      var card = m.querySelector('.v341qrCard') || m.firstElementChild;
      if (card && !card.querySelector('.v374QrBadge.install')) {
        var b = document.createElement('div'); b.className = 'v374QrBadge install'; b.id = 'v374InstallQrBadge';
        b.textContent = '📲 앱 설치 QR';
        var x = card.querySelector('.v341qrX');
        card.insertBefore(b, card.firstChild);
        void x;
      }
      var ti = el('v341QrTitle');
      if (ti && ti.textContent !== 'June bee 앱 설치하기') ti.textContent = 'June bee 앱 설치하기';
      var g = el('v341QrGuide');
      if (g && g.textContent && g.textContent.indexOf('설치') < 0) g.textContent = '카메라로 찍으면 June bee 앱 설치 페이지가 열려요';
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     F. 커뮤니티 ↔ BeeChat 단일 Google 계정
     ===================================================================== */
  function ch3Session() {
    try { var a = String(window.JB_CH3_SESSION || ''); if (a) return a; } catch (e0) { }
    try { return String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function ch3Profile() {
    try {
      var st = (window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.getState === 'function') ? window.JB_CH3_MESSENGER.getState() : null;
      var p = (st && st.profile) || {};
      return { name: String(p.nickname || p.name || ''), handle: String(p.handle || p.beeId || p.userId || '').replace(/^@/, '') };
    } catch (e) { return { name: '', handle: '' }; }
  }
  function accountLabel() {
    var p = ch3Profile();
    var email = '';
    try { if (window.jb367Auth && typeof jb367Auth.sessionEmail === 'function') email = String(jb367Auth.sessionEmail() || ''); } catch (e0) { }
    var name = p.name || (email ? email.split('@')[0] : 'Google');
    var handle = p.handle || '';
    return { name: name, handle: handle, email: email };
  }
  function decorateCommAccount() {
    try {
      var box = el('v310CommSet'); if (!box) return false;
      var btn = el('v310AccountBtn');
      var card = btn ? (btn.closest ? btn.closest('.v310csCard') : btn.parentNode) : null;
      if (!card) card = box.querySelector('.v310csCard[data-v374-acct]');
      if (!card) card = el('v374AcctBadge') ? (el('v374AcctBadge').closest ? el('v374AcctBadge').closest('.v310csCard') : null) : null;
      if (!card) card = el('v374AcctLink') ? (el('v374AcctLink').closest ? el('v374AcctLink').closest('.v310csCard') : null) : null;
      if (!card) return false;
      var logged = !!ch3Session();
      if (logged) {
        var info = accountLabel();
        var sig = 'on|' + info.name + '|' + info.handle;
        if (card.getAttribute('data-v374-acct') !== sig) {
          card.setAttribute('data-v374-acct', sig);
          card.innerHTML = '<div class="v374AcctBadge" id="v374AcctBadge">✅ <span>' + escHtml(info.name) + (info.handle ? ' (@' + escHtml(info.handle) + ')' : '') + ' 연동됨</span></div>' +
            '<p class="v374AcctNote">BeeChat·커뮤니티가 같은 Google 계정으로 연결돼 있어요.</p>';
        }
      } else {
        if (card.getAttribute('data-v374-acct') === 'off') return true;
        card.setAttribute('data-v374-acct', 'off');
        card.innerHTML = '<h5>계정 연동</h5>' +
          '<p class="v310csNote">Google 계정 하나로 BeeChat과 커뮤니티가 함께 연동돼요.</p>' +
          '<button type="button" class="v374AcctLink" id="v374AcctLink">🔗 Google로 연동하기</button>' +
          '<p class="v374AcctNote" id="v374AcctNote">로그인 전에는 이 기기의 익명 ID로도 글을 쓸 수 있어요.</p>';
        var lb = el('v374AcctLink');
        if (lb) lb.addEventListener('click', commGoogleLink);
      }
      return true;
    } catch (e) { return false; }
  }
  function escHtml(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function commGoogleLink() {
    try {
      if (!window.jb367Auth || typeof window.jb367Auth.login !== 'function') { toast('로그인 설정을 불러오는 중이에요'); return; }
      window.jb367Auth.login();
      /* 로그인 완료(세션 저장)를 기다렸다가 '연동되었습니다' + 1줄 배지 */
      var tries = 0;
      var t = setInterval(function () {
        tries++;
        if (ch3Session()) {
          clearInterval(t);
          decorateCommAccount();
          toast('연동되었습니다');
        } else if (tries > 120) { clearInterval(t); }
      }, 500);
    } catch (e) { toast('연동하지 못했어요'); }
  }
  /* 커뮤니티 요청: 로그인 상태면 body.uid / ?uid 제거, 응답에서 작성자 아바타 기억 */
  var AV_BY_POST = {};
  function avUrlOf(it) {
    var fid = '';
    var av = it && (it.authorAvatar || it.avatar || it.profileAvatar);
    if (av && typeof av === 'object') fid = String(av.fileId || av.avatarId || av.id || '');
    else if (typeof av === 'string') fid = av;
    if (!fid && it) fid = String(it.authorAvatarFileId || it.avatarFileId || it.avFileId || '');
    if (!fid) return '';
    if (!/^av_/i.test(fid)) return '';
    var base = 'https://june-bee-ai.junseongwon544.workers.dev';
    try { if (window.jb367Auth && typeof jb367Auth.ch3Base === 'function' && jb367Auth.ch3Base()) base = String(jb367Auth.ch3Base()).replace(/\/$/, ''); } catch (e0) { }
    return base + '/ch3/avatars/' + encodeURIComponent(fid) + '?raw=1';
  }
  function authHeaderOf(init) {
    try {
      var h = (init && init.headers) || {};
      if (typeof h.get === 'function') return String(h.get('Authorization') || h.get('authorization') || '');
      for (var k in h) if (Object.prototype.hasOwnProperty.call(h, k) && k.toLowerCase() === 'authorization') return String(h[k] || '');
    } catch (e) { }
    return '';
  }
  function wrapFetch() {
    if (window.__v374FetchWrap) return; window.__v374FetchWrap = true;
    if (typeof window.fetch !== 'function') return;
    var orig = window.fetch;
    window.fetch = function (input, init) {
      try {
        var url = (typeof input === 'string') ? input : (input && input.url) || '';
        var isComm = url.indexOf('/community') >= 0 && url.indexOf('june-bee-ai.') >= 0;
        if (isComm) {
          var auth = authHeaderOf(init);
          var loggedIn = /^Bearer\s+sess_/i.test(auth) || !!ch3Session();
          if (loggedIn && init) {
            /* ① body.uid 제거 (워커 v376 — 로그인 글은 Bearer 계정에 자동 연결) */
            if (typeof init.body === 'string' && /^\s*\{/.test(init.body)) {
              try {
                var o = JSON.parse(init.body);
                if (o && typeof o === 'object' && 'uid' in o) {
                  delete o.uid;
                  if ('authorToken' in o) delete o.authorToken;
                  init = Object.assign({}, init, { body: JSON.stringify(o) });
                }
              } catch (eP) { }
            }
            /* ② DELETE /posts/:id?uid=… 의 uid 쿼리 제거 */
            if (url.indexOf('/posts/') >= 0 && url.indexOf('uid=') >= 0) {
              var nu = url.replace(/([?&])uid=[^&]*&?/, function (m, p1) { return p1 === '?' ? '?' : p1; }).replace(/[?&]$/, '');
              try { input = nu; } catch (eU) { }
            }
          }
        }
        var pr = orig.apply(window, arguments.length > 1 ? [input, init] : [input]);
        if (isComm && pr && typeof pr.then === 'function') {
          return pr.then(function (res) {
            try {
              var ct = res && res.headers ? String(res.headers.get('content-type') || '') : '';
              if (res && res.ok && ct.indexOf('json') >= 0 && url.indexOf('/community/posts') >= 0 && (!init || !init.method || /get/i.test(String(init.method)))) {
                res.clone().json().then(function (j) {
                  var arr = (j && (j.posts || (j.data && j.data.posts) || j.items)) || [];
                  for (var i = 0; i < arr.length; i++) {
                    var it = arr[i] || {}; var u = avUrlOf(it);
                    if (u && it.id != null) AV_BY_POST[String(it.id)] = u;
                  }
                  decoratePostAvatars();
                }).catch(function () { });
              }
            } catch (eR) { }
            return res;
          });
        }
        return pr;
      } catch (e) { return orig.apply(window, arguments); }
    };
  }
  function decoratePostAvatars() {
    try {
      var arts = qsa('article.v276post[data-v276-post]');
      for (var i = 0; i < arts.length; i++) {
        var a = arts[i], id = a.getAttribute('data-v276-post');
        var u = AV_BY_POST[String(id)]; if (!u) continue;
        if (a.querySelector('.v374commAv')) continue;
        var me = a.querySelector('.v276postMe') || a.querySelector('.v276postTop');
        if (!me) continue;
        var img = document.createElement('img'); img.className = 'v374commAv'; img.src = u; img.alt = ''; img.loading = 'lazy';
        img.onerror = function () { try { if (this.parentNode) this.parentNode.removeChild(this); } catch (e0) { } };
        me.insertBefore(img, me.firstChild);
      }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     G. 비서 ↔ 번역기 부드러운 전환
     ===================================================================== */
  function stripAnim(x) { try { x.classList.remove('v374inR', 'v374outR', 'v346inR', 'v346outR', 'v346inL', 'v346outL', 'aiSlideIn', 'v276slidein'); } catch (e) { } }
  function wrapTransitions() {
    try {
      var j = window.jb175; if (!j || j.__v374wrap) return;
      j.__v374wrap = true;
      var oOpen = j.openAssistant, oToTr = j.toTranslator, oSwitch = j.switchMode, oClose = j.closeAssistant;
      j.openAssistant = function () {
        var ai = el('aiModal'); var was = !ai || ai.hidden;
        var r = typeof oOpen === 'function' ? oOpen.apply(j, arguments) : undefined;
        try { if (ai && was && !ai.hidden) { stripAnim(ai); void ai.offsetWidth; ai.classList.add('v374inR'); setTimeout(function () { try { ai.classList.remove('v374inR'); } catch (e0) { } }, 360); } } catch (e1) { }
        return r;
      };
      j.closeAssistant = function () {
        var ai = el('aiModal'); if (!ai || ai.hidden) return typeof oClose === 'function' ? oClose.apply(j, arguments) : undefined;
        stripAnim(ai); void ai.offsetWidth; ai.classList.add('v374outR');
        var done = false;
        function fin() { if (done) return; done = true; try { ai.classList.remove('v374outR'); } catch (e0) { } var r = typeof oClose === 'function' ? oClose.apply(j, arguments) : undefined; trIn(); return r; }
        ai.addEventListener('animationend', fin, { once: true });
        setTimeout(fin, 300);
        return true;
      };
      j.toTranslator = function () {
        var ai = el('aiModal'); if (!ai || ai.hidden) { return typeof oToTr === 'function' ? oToTr.apply(j, arguments) : undefined; }
        stripAnim(ai); void ai.offsetWidth; ai.classList.add('v374outR');
        var done = false; var args = arguments;
        function fin() { if (done) return; done = true; try { ai.classList.remove('v374outR'); } catch (e0) { } var r = typeof oToTr === 'function' ? oToTr.apply(j, args) : undefined; trIn(); return r; }
        ai.addEventListener('animationend', fin, { once: true });
        setTimeout(fin, 300);
        return true;
      };
      j.switchMode = function (mode) {
        if (mode === 'assistant') { try { if (el('aiModal') && el('aiModal').hidden) return j.openAssistant(); } catch (e0) { } }
        if (mode === 'translator') { try { if (el('aiModal') && !el('aiModal').hidden) return j.toTranslator(); } catch (e1) { } }
        return typeof oSwitch === 'function' ? oSwitch.apply(j, arguments) : undefined;
      };
      function trIn() {
        var w = document.querySelector('.wrap'); if (!w) return;
        try { w.classList.remove('v374trIn'); void w.offsetWidth; w.classList.add('v374trIn'); setTimeout(function () { try { w.classList.remove('v374trIn'); } catch (e0) { } }, 340); } catch (e1) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     H. 화면 모드 하이라이트 · 여행 비서 카피 · sticky 높이
     ===================================================================== */
  function fixSwipeMode() {
    try {
      if (window.jb285 && !window.jb285.__v374wrap) {
        window.jb285.__v374wrap = true;
        window.jb285.swipeMode = function () {
          try { if (window.jb371Modes && typeof window.jb371Modes.state === 'function') { var st = window.jb371Modes.state(); return st.main === 'assistant' ? 'assistant' : 'translator'; } } catch (e0) { }
          try { if (window.jb175 && typeof window.jb175.safeMode === 'function') return window.jb175.safeMode() === 'assistant' ? 'assistant' : 'translator'; } catch (e1) { }
          return 'translator';
        };
      }
    } catch (e) { }
  }
  function paintSticky() {
    try {
      var br = document.querySelector('.wrap > header > .brand');
      if (!br) return;
      var h = Math.round(br.getBoundingClientRect().height || 44);
      if (h > 0 && document.documentElement.style.getPropertyValue('--v374bh') !== (h + 'px')) document.documentElement.style.setProperty('--v374bh', h + 'px');
    } catch (e) { }
  }
  function fixAiContext() {
    try {
      var c = el('aiContext'); if (!c) return;
      var want = { ko: '필요한 여행 도구를 골라 바로 열어 보세요', en: 'Pick the travel tool you need and open it right away', ja: '必要な旅行ツールを選んですぐ開けます', zh: '选择需要的旅行工具，马上打开', th: 'เลือกเครื่องมือเดินทางที่ต้องการแล้วเปิดได้ทันที', vi: 'Chọn công cụ du lịch bạn cần và mở ngay', es: 'Elige la herramienta de viaje que necesitas y ábrela al momento', ru:'Выберите нужный вам инструмент для путешествий и сразу откройте его.' };
      var l = lsGet('ui_lang_v1') || 'ko'; var t = want[l] || want.en;
      if (String(c.textContent || '').indexOf('One by One') >= 0 || String(c.textContent || '') !== t) {
        if (/One by One|2선택|화면 모드/.test(String(c.textContent || ''))) c.textContent = t;
      }
    } catch (e) { }
  }

  /* =====================================================================
     I. 주기 tick
     ===================================================================== */
  var lastTick = 0;
  function tick() {
    try { if (document.hidden) return; } catch (eH374) { }   /* v418 ⑥ 유휴 가드 */
    var now = Date.now();
    if (now - lastTick < 700) return; lastTick = now;
    try { decorateBottomIcons(); } catch (e0) { }
    try { decorateFriendQr(); } catch (e1) { }
    try { decorateInstallQr(); } catch (e2) { }
    try {
      var box = el('v310CommSet');
      if (box && !box.hidden) decorateCommAccount();
      else { try { document.body.classList.remove('v374QrOpen'); } catch (eB0) { } }
    } catch (e3) { }
    try { paintSticky(); } catch (e4) { }
    try { fixAiContext(); } catch (e5) { }
    try { decoratePostAvatars(); } catch (e6) { }
    try { if (window.jb374Airports && typeof window.jb374Airports.decorate === 'function') window.jb374Airports.decorate(); } catch (e7) { }
  }
  function wrapToolOpen() {
    try {
      var j = window.jb215; if (!j || j.__v374wrapTool) return; j.__v374wrapTool = true;
      var o = j.toolOpen;
      if (typeof o === 'function') {
        j.toolOpen = function () {
          var r = o.apply(j, arguments);
          try { setTimeout(function () { if (window.jb374Airports) window.jb374Airports.decorate(); }, 30); setTimeout(function () { if (window.jb374Airports) window.jb374Airports.decorate(); }, 300); } catch (e0) { }
          return r;
        };
      }
    } catch (e) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { wireLongPress(); } catch (e1) { }
    try { wireSwipe(); } catch (e2) { }
    try { wrapFetch(); } catch (e3) { }
    try { wrapTransitions(); } catch (e4) { }
    try { fixSwipeMode(); } catch (e5) { }
    try { wrapToolOpen(); } catch (e5b) { }
    try { tick(); } catch (e6) { }
    try { setInterval(tick, 600); } catch (e7) { }
    try { document.addEventListener('visibilitychange', function () { if (!document.hidden) { lastTick = 0; try { tick(); } catch (e8) { } } }); } catch (e9) { }
    try { window.addEventListener('resize', paintSticky); } catch (e10) { }
  }
  window.jb374UI = { version: VERSION, haptic: haptic, tick: tick, decorateBottomIcons: decorateBottomIcons, decorateFriendQr: decorateFriendQr, decorateInstallQr: decorateInstallQr, decorateCommAccount: decorateCommAccount, accountLabel: accountLabel, wrapTransitions: wrapTransitions, swipeTabsHandler: swipeTabsHandler, avUrlOf: avUrlOf, wrapToolOpen: wrapToolOpen };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
