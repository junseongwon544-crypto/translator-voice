/* =====================================================================
   v400 June bee (1.0.200 / 400) — 105번
   오너·직원 전용 「HoneyWay」 + 「채팅창(예약 대화방)」 분리 윈도우 창 (PiP/미니 창)
   ---------------------------------------------------------------------
   · 대상: PIN 등록(또는 승인 계정)으로 오너 인증된 사장님·직원만. 일반 여행자 계정은 기존 흐름 그대로(아무것도 만들지 않음)
   · 앱 실행(오너 인증 확인) 시 분리된 HoneyWay 미니 창(#v400HwWin) 바로 오픈
   · 예약 대화방을 열면(#v381RoomModal) 전체 화면 대신 분리된 채팅 창(#v400ChatWin) 안에 띄운다
   · 최소화/닫기(— / ✕) → 작은 플로팅 알약(#v400HwPill · #v400ChatPill)으로 접힘 · 알약 탭 → 복귀
   · 크기: [작게 / 중간 / 전체화면] 3단계 토글 · 타이틀바 드래그 이동(뷰포트 밖 탈출 방지)
   · 오너 기본 모드: PIN 인증을 통과하면 오너 모드가 기본 ON · [일반 모드]로 언제든 OFF(세션 동안 유지)
   · 390px 모바일에서 필수 버튼(하단 탭·오너 FAB·자동예약 FAB)을 가리지 않게 알약은 좌측 하단 여백 위에 작게
   · index.html 무증가 — v347-gems v400-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb400OwnerPip) return;
  var VERSION = 400;
  var LS_PREF = 'jb400_owner_pip_v1';
  var SS_OPTOUT = 'jb400_owner_optout_v1';
  var LAB = { requested: '요청', counter_proposed: '제안', approved: '승인', completed: '완료', rejected: '거절', cancelled: '취소' };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function W389() { try { return (window.jb389OwnerWin && window.jb389OwnerWin.state) ? window.jb389OwnerWin.state() : null; } catch (e) { return null; } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }

  var S = {
    authed: false, seenAuthed: false,
    hw: { state: 'closed', size: 'small', left: null, top: 64, w: 0, h: 0, prevSize: 'small' },
    chat: { state: 'closed', size: 'mid', left: null, top: 84, roomId: '', w: 0, h: 0, prevSize: 'mid' },
    hwSig: '', chatSub: '', drag: null, started: false, badgeSig: ''
  };
  function dockH() { try { if (window.jb402TabletDesktop && typeof window.jb402TabletDesktop.dockHeight === 'function') return Number(window.jb402TabletDesktop.dockHeight()) || 0; } catch (e) { } return 0; }

  function loadPref() {
    try {
      var raw = localStorage.getItem(LS_PREF); if (!raw) return;
      var o = JSON.parse(raw); if (!o || typeof o !== 'object') return;
      if (o.hw && typeof o.hw === 'object') {
        if (o.hw.size === 'small' || o.hw.size === 'mid' || o.hw.size === 'full') S.hw.size = o.hw.size;
        if (typeof o.hw.left === 'number') S.hw.left = o.hw.left;
        if (typeof o.hw.top === 'number') S.hw.top = o.hw.top;
        if (typeof o.hw.w === 'number' && o.hw.w >= 200) S.hw.w = o.hw.w;
        if (typeof o.hw.h === 'number' && o.hw.h >= 200) S.hw.h = o.hw.h;
        if (o.hw.prevSize === 'small' || o.hw.prevSize === 'mid' || o.hw.prevSize === 'full') S.hw.prevSize = o.hw.prevSize;
      }
      if (o.chat && typeof o.chat === 'object') {
        if (o.chat.size === 'small' || o.chat.size === 'mid' || o.chat.size === 'full') S.chat.size = o.chat.size;
        if (typeof o.chat.left === 'number') S.chat.left = o.chat.left;
        if (typeof o.chat.top === 'number') S.chat.top = o.chat.top;
        if (typeof o.chat.w === 'number' && o.chat.w >= 200) S.chat.w = o.chat.w;
        if (typeof o.chat.h === 'number' && o.chat.h >= 200) S.chat.h = o.chat.h;
        if (o.chat.prevSize === 'small' || o.chat.prevSize === 'mid' || o.chat.prevSize === 'full') S.chat.prevSize = o.chat.prevSize;
      }
    } catch (e) { }
  }
  function savePref() {
    try {
      localStorage.setItem(LS_PREF, JSON.stringify({
        hw: { size: S.hw.size, left: S.hw.left, top: S.hw.top, w: S.hw.w || 0, h: S.hw.h || 0, prevSize: S.hw.prevSize },
        chat: { size: S.chat.size, left: S.chat.left, top: S.chat.top, w: S.chat.w || 0, h: S.chat.h || 0, prevSize: S.chat.prevSize }
      }));
    } catch (e) { }
  }
  function optOut() { try { return sessionStorage.getItem(SS_OPTOUT) === '1'; } catch (e) { return false; } }
  function setOptOut(on) { try { if (on) sessionStorage.setItem(SS_OPTOUT, '1'); else sessionStorage.removeItem(SS_OPTOUT); } catch (e) { } }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v400PipCss')) return;
      var st = document.createElement('style'); st.id = 'v400PipCss';
      st.textContent =
        '.v400Win{position:fixed;z-index:100055;display:flex;flex-direction:column;background:#FFFFFF;color:#111318;border:1.5px solid #2B2110;border-radius:16px;box-shadow:0 14px 40px rgba(15,23,42,.34);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;overflow:hidden;box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v400Win[hidden]{display:none !important}' +
        '.v400Win.v400Full{left:0 !important;top:0 !important;width:100vw !important;height:100vh !important;height:100dvh !important;border-radius:0;border:0}' +
        'html[data-theme="dark"] .v400Win{background:#161A22;color:#F2F4F8;border-color:#C9A300}' +
        '.v400Win *{box-sizing:border-box}' +
        '.v400Tbar{flex:none;display:flex;align-items:center;gap:5px;height:38px;padding:0 4px 0 10px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none}' +
        '.v400Tbar:active{cursor:grabbing}' +
        '.v400Ttl{font-size:12.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:110px}' +
        '.v400SubT{font-size:10.5px;font-weight:800;opacity:.78;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1;min-width:0}' +
        '.v400Tsp{flex:1;min-width:2px}' +
        '.v400Tbadge{flex:none;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#D92D20;color:#fff;font-size:10.5px;font-weight:900;display:inline-flex;align-items:center;justify-content:center;line-height:1}' +
        '.v400Tbadge[hidden]{display:none}' +
        '.v400Wb{flex:none;width:30px;height:30px;border:0;border-radius:9px;background:rgba(43,29,0,.12);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0}' +
        '.v400Wb.v400WbX{font-size:13px}' +
        '.v400Body{flex:1;min-height:0;overflow-y:auto;padding:9px 10px;-webkit-overflow-scrolling:touch}' +
        '.v400HwTop{display:flex;flex-direction:column;gap:3px;margin-bottom:7px}' +
        '.v400HwShop{display:flex;align-items:center;gap:6px}' +
        '.v400HwShop b{font-size:13.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:170px}' +
        '.v400HwSt{flex:none;font-size:10px;font-weight:900;padding:2px 7px;border-radius:999px;background:rgba(16,185,129,.16);color:#059669}' +
        'html[data-theme="dark"] .v400HwSt{color:#34d399}' +
        '.v400HwSum{font-size:11.5px;font-weight:800;color:#475569;line-height:1.35}' +
        'html[data-theme="dark"] .v400HwSum{color:#B9C0CC}' +
        '.v400HwBtns{display:flex;gap:5px;margin-bottom:7px}' +
        '.v400HwBtns button{flex:1 1 0;min-height:34px;border-radius:10px;border:1px solid rgba(43,33,16,.2);background:#FFF6D6;color:#3B2A00;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;padding:2px 4px}' +
        'html[data-theme="dark"] .v400HwBtns button{background:#2B313C;color:#FDE68A;border-color:rgba(253,224,71,.3)}' +
        '.v400HwBtns button.pri{background:linear-gradient(135deg,#FFD43B,#F5B301);color:#2B1D00;border-color:#E09600}' +
        '.v400HwList{display:flex;flex-direction:column;gap:5px}' +
        '.v400HwRow{display:flex;align-items:center;gap:5px;padding:6px 7px;border-radius:10px;border:1px solid rgba(128,128,128,.25);background:rgba(128,128,128,.07);font-size:11.5px;font-weight:800}' +
        '.v400HwRow b{flex:none;max-width:74px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12px;font-weight:900}' +
        '.v400HwRow span{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#64748b}' +
        'html[data-theme="dark"] .v400HwRow span{color:#B9C0CC}' +
        '.v400HwRow em{flex:none;font-style:normal;font-size:10px;font-weight:900;padding:1px 6px;border-radius:999px;background:rgba(245,158,11,.18);color:#B45309}' +
        'html[data-theme="dark"] .v400HwRow em{color:#FCD34D}' +
        '.v400HwRow button{flex:none;min-height:28px;padding:0 9px;border-radius:999px;border:1px solid rgba(43,33,16,.25);background:#fff;color:#2B1D00;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v400HwRow button{background:#1C2028;color:#FDE68A;border-color:rgba(253,224,71,.35)}' +
        '.v400HwEmpty{font-size:11.5px;font-weight:800;color:#64748b;text-align:center;padding:12px 4px}' +
        'html[data-theme="dark"] .v400HwEmpty{color:#94a3b8}' +
        '.v400SizeBar{flex:none;display:flex;gap:4px;padding:5px 6px;border-top:1px solid rgba(128,128,128,.22);background:rgba(128,128,128,.06)}' +
        '.v400SizeBar button{flex:1 1 0;min-height:28px;border-radius:8px;border:1px solid transparent;background:transparent;color:#475569;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer;padding:0 2px}' +
        'html[data-theme="dark"] .v400SizeBar button{color:#B9C0CC}' +
        '.v400SizeBar button.on{background:#2B2110;color:#FDE68A}' +
        'html[data-theme="dark"] .v400SizeBar button.on{background:#F5B301;color:#2B1D00}' +
        '.v400Pill{position:fixed;left:10px;z-index:100056;display:inline-flex;align-items:center;gap:5px;max-width:150px;min-height:36px;padding:0 12px;border-radius:999px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:11.5px;font-weight:900;box-shadow:0 6px 16px rgba(180,120,0,.35);cursor:pointer;-webkit-tap-highlight-color:transparent;white-space:nowrap}' +
        '.v400Pill[hidden]{display:none !important}' +
        '.v400Pill .v400Pbadge{flex:none;min-width:17px;height:17px;padding:0 4px;border-radius:999px;background:#D92D20;color:#fff;font-size:10px;font-weight:900;display:inline-flex;align-items:center;justify-content:center}' +
        '.v400Pill .v400Pbadge[hidden]{display:none}' +
        /* 채팅 창 안에 들어간 예약 대화방 모달 — 전체 화면 오버레이 스타일 해제 */
        '#v381RoomModal.v400InHost{position:relative !important;inset:auto !important;z-index:auto !important;display:flex !important;width:100%;height:100%;padding:0 !important;background:transparent !important;align-items:stretch;justify-content:flex-start;overflow:hidden}' +
        '#v381RoomModal.v400InHost .v381Sheet{max-width:none !important;max-height:none !important;width:100% !important;height:100% !important;border-radius:0 !important;box-shadow:none !important}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     DOM
     ===================================================================== */
  function sizeFor(kind, size) {
    var vw = window.innerWidth || 390, vh = window.innerHeight || 844;
    if (size === 'full') return { w: vw, h: vh, full: true };
    var st = S[kind] || {};
    var cw = (typeof st.w === 'number' && st.w >= 200) ? st.w : 0;
    var ch = (typeof st.h === 'number' && st.h >= 200) ? st.h : 0;
    if (size === 'small') return { w: cw ? Math.min(cw, Math.max(200, vw - 8)) : Math.min(272, vw - 16), h: ch || (kind === 'chat' ? 300 : 244) };
    return { w: cw ? Math.min(cw, Math.max(200, vw - 8)) : Math.min(350, vw - 16), h: ch || (kind === 'chat' ? 470 : 440) };
  }
  function ensureDom() {
    injectCss();
    if (!el('v400HwWin')) {
      var hw = document.createElement('div');
      hw.id = 'v400HwWin'; hw.className = 'v400Win'; hw.hidden = true; hw.setAttribute('role', 'dialog'); hw.setAttribute('aria-label', 'HoneyWay 창');
      hw.innerHTML =
        '<div class="v400Tbar" data-v400-drag="hw" id="v400HwBar">' +
          '<span class="v400Ttl">HoneyWay</span>' +
          '<span class="v400Tbadge" id="v400HwBadge" hidden>0</span>' +
          '<span class="v400Tsp"></span>' +
          '<button type="button" class="v400Wb" id="v400HwMinBtn" data-v400-act="hwMin" aria-label="최소화" title="최소화">—</button>' +
          '<button type="button" class="v400Wb" id="v400HwMaxBtn" data-v400-act="hwMax" aria-label="최대화" title="최대화">□</button>' +
          '<button type="button" class="v400Wb v400WbX" id="v400HwCloseBtn" data-v400-act="hwClose" aria-label="접기" title="접기">✕</button>' +
        '</div>' +
        '<div class="v400Body" id="v400HwBody"></div>' +
        '<div class="v400SizeBar" id="v400HwSizes" role="group" aria-label="HoneyWay 창 크기">' +
          '<button type="button" data-v400-act="hwSize" data-v400-size="small">작게</button>' +
          '<button type="button" data-v400-act="hwSize" data-v400-size="mid">중간</button>' +
          '<button type="button" data-v400-act="hwSize" data-v400-size="full">전체화면</button>' +
        '</div>';
      (document.body || document.documentElement).appendChild(hw);
    }
    if (!el('v400ChatWin')) {
      var cw = document.createElement('div');
      cw.id = 'v400ChatWin'; cw.className = 'v400Win v400ChatWin'; cw.hidden = true; cw.setAttribute('role', 'dialog'); cw.setAttribute('aria-label', '예약 대화방 창');
      cw.innerHTML =
        '<div class="v400Tbar" data-v400-drag="chat" id="v400ChatBar">' +
          '<span class="v400Ttl">예약 대화방</span>' +
          '<span class="v400SubT" id="v400ChatSub"></span>' +
          '<span class="v400Tsp"></span>' +
          '<button type="button" class="v400Wb" id="v400ChatMinBtn" data-v400-act="chatMin" aria-label="최소화" title="최소화">—</button>' +
          '<button type="button" class="v400Wb" id="v400ChatMaxBtn" data-v400-act="chatMax" aria-label="최대화" title="최대화">□</button>' +
          '<button type="button" class="v400Wb v400WbX" id="v400ChatCloseBtn" data-v400-act="chatClose" aria-label="접기" title="접기">✕</button>' +
        '</div>' +
        '<div class="v400Body v400ChatHost" id="v400ChatBody" style="padding:0;overflow:hidden;display:flex"></div>' +
        '<div class="v400SizeBar" id="v400ChatSizes" role="group" aria-label="예약 대화방 창 크기">' +
          '<button type="button" data-v400-act="chatSize" data-v400-size="small">작게</button>' +
          '<button type="button" data-v400-act="chatSize" data-v400-size="mid">중간</button>' +
          '<button type="button" data-v400-act="chatSize" data-v400-size="full">전체화면</button>' +
        '</div>';
      (document.body || document.documentElement).appendChild(cw);
    }
    if (!el('v400HwPill')) {
      var p1 = document.createElement('div');
      p1.id = 'v400HwPill'; p1.className = 'v400Pill'; p1.hidden = true; p1.setAttribute('role', 'button'); p1.setAttribute('tabindex', '0'); p1.setAttribute('data-v400-act', 'hwPill'); p1.setAttribute('aria-label', 'HoneyWay 창 펼치기');
      p1.innerHTML = '<span>HoneyWay</span><span class="v400Pbadge" id="v400HwPillBadge" hidden>0</span>';
      (document.body || document.documentElement).appendChild(p1);
    }
    if (!el('v400ChatPill')) {
      var p2 = document.createElement('div');
      p2.id = 'v400ChatPill'; p2.className = 'v400Pill'; p2.hidden = true; p2.setAttribute('role', 'button'); p2.setAttribute('tabindex', '0'); p2.setAttribute('data-v400-act', 'chatPill'); p2.setAttribute('aria-label', '예약 대화방 창 펼치기');
      p2.innerHTML = '<span>예약 대화</span><span class="v400Pbadge" id="v400ChatPillBadge" hidden></span>';
      (document.body || document.documentElement).appendChild(p2);
    }
    /* 타이틀바 드래그 */
    try { wireDrag(el('v400HwBar'), 'hw'); wireDrag(el('v400ChatBar'), 'chat'); } catch (eD) { }
  }
  function wireDrag(bar, kind) {
    if (!bar || bar.__v400drag) return; bar.__v400drag = true;
    bar.addEventListener('pointerdown', function (ev) {
      try {
        var tg = ev.target; if (tg && tg.closest && tg.closest('button')) return;
        if (S[kind].size === 'full') return;
        if (ev.button != null && ev.button !== 0) return;
        var win = el(kind === 'hw' ? 'v400HwWin' : 'v400ChatWin'); if (!win) return;
        var r = win.getBoundingClientRect();
        S.drag = { kind: kind, x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, l: r.left, t: r.top };
        try { bar.setPointerCapture(ev.pointerId); } catch (e0) { }
        try { ev.preventDefault(); } catch (e1) { }
      } catch (e) { }
    }, false);
    bar.addEventListener('pointermove', function (ev) {
      if (!S.drag || S.drag.kind !== kind) return;
      try {
        var win = el(kind === 'hw' ? 'v400HwWin' : 'v400ChatWin'); if (!win) return;
        var vw = window.innerWidth || 390, vh = window.innerHeight || 844;
        var ww = win.offsetWidth || 0, wh = win.offsetHeight || 0;
        var nl = S.drag.l + ((Number(ev.clientX) || 0) - S.drag.x);
        var nt = S.drag.t + ((Number(ev.clientY) || 0) - S.drag.y);
        nl = Math.max(0, Math.min(Math.max(0, vw - ww), nl));
        nt = Math.max(0, Math.min(Math.max(0, vh - 48 - dockH()), nt));
        S[kind].left = Math.round(nl); S[kind].top = Math.round(nt);
        win.style.left = S[kind].left + 'px'; win.style.top = S[kind].top + 'px';
        try { ev.preventDefault(); } catch (e2) { }
      } catch (e3) { }
    }, false);
    var up = function () {
      if (!S.drag || S.drag.kind !== kind) return;
      S.drag = null; savePref();
    };
    bar.addEventListener('pointerup', up, false);
    bar.addEventListener('pointercancel', up, false);
  }
  function placeWin(win, kind) {
    if (!win) return;
    var vw = window.innerWidth || 390, vh = window.innerHeight || 844;
    var dh = dockH();
    var st = S[kind]; var sz = sizeFor(kind, st.size);
    try { if (st.size === 'full') win.classList.add('v400Full'); else win.classList.remove('v400Full'); } catch (e0) { }
    if (st.size === 'full') { win.style.left = ''; win.style.top = ''; win.style.width = ''; win.style.height = ''; }
    else {
      var w = Math.min(sz.w, Math.max(200, vw - 8));
      var h = Math.min(sz.h, Math.max(200, vh - 60 - dh));
      var left = st.left;
      if (left == null) left = (st.size === 'small') ? (kind === 'chat' ? 10 : Math.max(8, vw - w - 10)) : Math.round((vw - w) / 2);
      var top = (st.top == null) ? (kind === 'chat' ? 90 : 64) : st.top;
      left = Math.max(2, Math.min(Math.max(2, vw - w - 2), left));
      top = Math.max(2, Math.min(Math.max(2, vh - 50 - dh), top));
      win.style.left = left + 'px'; win.style.top = top + 'px';
      win.style.width = w + 'px'; win.style.height = h + 'px';
    }
    try {
      var mxb = el(kind === 'hw' ? 'v400HwMaxBtn' : 'v400ChatMaxBtn');
      if (mxb) {
        var isF = (st.size === 'full'); var mt = isF ? '❐' : '□'; var ml = isF ? '이전 크기로' : '최대화';
        if (mxb.textContent !== mt) mxb.textContent = mt;
        if (mxb.getAttribute('aria-label') !== ml) { mxb.setAttribute('aria-label', ml); mxb.title = ml; }
      }
    } catch (eMx) { }
    try {
      var bar = el(kind === 'hw' ? 'v400HwSizes' : 'v400ChatSizes');
      if (bar) {
        var bs = qsa('button[data-v400-size]', bar);
        for (var i = 0; i < bs.length; i++) {
          var on = bs[i].getAttribute('data-v400-size') === st.size;
          if (on) bs[i].classList.add('on'); else bs[i].classList.remove('on');
          bs[i].setAttribute('aria-pressed', on ? 'true' : 'false');
        }
      }
    } catch (e1) { }
  }
  /* v410: 오너 모드 토글 (기본 OFF) — OFF 면 사장님 계정이어도 HoneyWay 창·오너 기본 모드를 띄우지 않는다 */
  function ownerModeOff410() { try { return !!(window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function' && !window.jb410OwnerMode.isOn()); } catch (e) { return false; } }
  function applyLayout() {
    if (!S.authed || ownerModeOff410()) { hideAll(); return; }
    ensureDom();
    var hwWin = el('v400HwWin'), chatWin = el('v400ChatWin');
    var hwPill = el('v400HwPill'), chatPill = el('v400ChatPill');
    var hwOpen = S.hw.state === 'open', chatOpen = S.chat.state === 'open';
    if (hwWin) hwWin.hidden = !hwOpen;
    if (hwPill) { hwPill.hidden = S.hw.state !== 'min'; hwPill.style.bottom = 'calc(146px + env(safe-area-inset-bottom,0px))'; }
    if (chatPill) { chatPill.hidden = S.chat.state !== 'min'; chatPill.style.bottom = (S.hw.state === 'min') ? 'calc(190px + env(safe-area-inset-bottom,0px))' : 'calc(146px + env(safe-area-inset-bottom,0px))'; }
    if (chatWin) chatWin.hidden = !chatOpen;
    if (hwOpen) placeWin(hwWin, 'hw');
    if (chatOpen) placeWin(chatWin, 'chat');
  }
  function hideAll() {
    var ids = ['v400HwWin', 'v400ChatWin', 'v400HwPill', 'v400ChatPill'];
    for (var i = 0; i < ids.length; i++) { var n = el(ids[i]); if (n) n.hidden = true; }
  }

  /* =====================================================================
     HoneyWay 창 내용 (jb389OwnerWin 상태에서 읽는다 · 새 네트워크 호출 없음)
     ===================================================================== */
  function statusOf(shop) {
    var st = String((shop && shop.status) || '');
    if (st === 'paused') return '비공개';
    if (st === 'pending') return '승인 대기';
    if (st === 'rejected') return '반려됨';
    var bs = String((shop && shop.bizStatus) || 'open');
    return bs === 'closed' ? '휴무' : '게재 중';
  }
  function bookingName(b) { return (b && b.userCard && (b.userCard.name || b.userCard.nickname)) || (b && b.userName) || '손님'; }
  function renderHw(force) {
    var body = el('v400HwBody'); if (!body) return;
    var O = OState(); var W = W389();
    var shop = (O && (O.shop || (O.shops && O.shops[0]))) || (W && W.shop) || {};
    var today = ymd(new Date());
    var sumLine = '';
    try { if (window.jb389OwnerWin && jb389OwnerWin.summaryLine) sumLine = jb389OwnerWin.summaryLine(today); } catch (e0) { }
    var bk = (W && Array.isArray(W.bookings)) ? W.bookings : [];
    var list = [];
    var wf415 = ''; try { var wst415 = W389(); wf415 = wst415 ? String(wst415.shopFilter || '') : ''; } catch (eWf) { }
    for (var i = 0; i < bk.length; i++) {
      var b = bk[i]; if (!b) continue;
      /* v415: 지점별 정확 귀속 — 선택한 가게의 예약만 보여 준다(전체 지점이면 모두) */
      var bs415 = ''; try { bs415 = (window.jb389OwnerWin && jb389OwnerWin.shopIdOfBooking) ? String(jb389OwnerWin.shopIdOfBooking(b) || '') : String(b.shopId || ''); } catch (eBs) { bs415 = String(b.shopId || ''); }
      if (wf415 && bs415 !== wf415) continue;
      var st = String(b.status || '');
      if (st === 'requested' || st === 'counter_proposed' || String(b.date || '') === today) list.push(b);
    }
    list.sort(function (a, b) {
      function rank(x) { var s = String(x.status || ''); return (s === 'requested' || s === 'counter_proposed') ? 0 : 1; }
      var ra = rank(a), rb = rank(b); if (ra !== rb) return ra - rb;
      return String(a.time || '') < String(b.time || '') ? -1 : 1;
    });
    var shown = list.slice(0, 4);
    var sig = JSON.stringify([shop.shopId || '', shop.name || '', statusOf(shop), sumLine, shown.map(function (x) { return [x.bookingId || '', x.status || '', x.date || '', x.time || '', bookingName(x), x.roomId || '']; })]);
    if (!force && sig === S.hwSig) return;
    S.hwSig = sig;
    var h = '<div class="v400HwTop"><div class="v400HwShop"><b>' + esc(shop.name || '내 가게') + '</b><span class="v400HwSt" id="v400HwShopSt">' + esc(statusOf(shop)) + '</span></div>';
    h += '<div class="v400HwSum" id="v400HwSum">' + esc(sumLine || '오늘 예약을 불러오는 중') + '</div></div>';
    h += '<div class="v400HwBtns">' +
      '<button type="button" class="pri" data-v400-act="hwOwner" id="v400HwOwnerBtn">오너 모드</button>' +
      '<button type="button" data-v400-act="hwReserve" id="v400HwReserveBtn">예약 현황</button>' +
      '<button type="button" data-v400-act="hwChatLatest" id="v400HwChatBtn">예약 대화</button>' +
      '</div>';
    if (!shown.length) h += '<div class="v400HwEmpty">' + (W ? '오늘 예약이 없어요' : '예약 현황을 불러오는 중') + '</div>';
    else {
      h += '<div class="v400HwList" id="v400HwList">';
      for (var j = 0; j < shown.length; j++) {
        var x = shown[j]; var rs = String(x.roomId || '');
        h += '<div class="v400HwRow" data-bk="' + esc(x.bookingId || '') + '">' +
          '<b>' + esc(bookingName(x)) + '</b>' +
          '<span>' + esc(String(x.time || '')) + ' · ' + esc(String(x.partySize || 1)) + '명</span>' +
          '<em>' + esc(LAB[String(x.status || '')] || String(x.status || '')) + '</em>' +
          (rs ? '<button type="button" data-v400-act="hwChat" data-room="' + esc(rs) + '" aria-label="' + esc(bookingName(x)) + ' 예약 대화 열기">대화</button>' : '') +
          '</div>';
      }
      h += '</div>';
    }
    body.innerHTML = h;
  }
  function updateBadges() {
    var total = 0;
    try { if (window.jb389OwnerWin && jb389OwnerWin.badges && jb389OwnerWin.badges.total) total = Number(jb389OwnerWin.badges.total()) || 0; } catch (e0) { }
    var sig = String(total);
    if (sig === S.badgeSig) return;
    S.badgeSig = sig;
    var ids = ['v400HwBadge', 'v400HwPillBadge'];
    for (var i = 0; i < ids.length; i++) {
      var b = el(ids[i]); if (!b) continue;
      if (total > 0) { b.textContent = total > 99 ? '99+' : String(total); b.hidden = false; } else { b.textContent = '0'; b.hidden = true; }
    }
  }

  /* =====================================================================
     채팅 창 — 예약 대화방(#v381RoomModal)을 창 안으로 옮겨 담는다
     ===================================================================== */
  function setChatSub(txt) {
    txt = String(txt || '');
    if (txt === S.chatSub) return; S.chatSub = txt;
    var n = el('v400ChatSub'); if (n) n.textContent = txt;
    var pb = el('v400ChatPillBadge'); if (pb) { pb.textContent = txt ? txt.slice(0, 6) : ''; pb.hidden = !txt; }
  }
  function splitOn415() { try { var t = window.jb402TabletDesktop; return !!(t && t.isSplit && t.isSplit()); } catch (e) { return false; } }
  function chatTop415() { try { var t = window.jb402TabletDesktop; if (t && t.chatTop) t.chatTop(); } catch (e) { } }
  function attachRoom(rm) {
    if (!rm || rm.__v400Hosted) return;
    ensureDom();
    var host = el('v400ChatBody'); if (!host) return;
    host.appendChild(rm);
    rm.__v400Hosted = true;
    try { rm.classList.add('v400InHost'); } catch (e0) { }
    rm.hidden = false;
    S.chat.roomId = '';
    try { var st = J381() && J381().room && J381().room.state ? J381().room.state() : null; if (st) S.chat.roomId = String(st.roomId || ''); } catch (e1) { }
    var title = ''; try { var tt = qs('#v393RoomTitle', rm); if (tt) title = String(tt.textContent || '').trim(); } catch (e2) { }
    setChatSub(title || '대화 중');
    if (S.chat.state !== 'open') { S.chat.state = 'open'; }
    /* 390px 폰에서 두 창이 서로 가리지 않게 — 대화방을 열면 HoneyWay 창은 알약으로 접어 둔다
       v415 ③ 139번: 3분할(고정 슬롯)에서는 HoneyWay 칸을 접지 않고 대화방 창만 분할 위 최상단으로 연다 */
    if (S.hw.state === 'open' && !splitOn415()) S.hw.state = 'min';
    applyLayout();
    chatTop415();
  }
  function detachRoom(rm) {
    if (!rm) return;
    try { rm.classList.remove('v400InHost'); } catch (e0) { }
    rm.__v400Hosted = false;
    try { if (rm.parentNode !== (document.body || document.documentElement)) (document.body || document.documentElement).appendChild(rm); } catch (e1) { }
    S.chat.roomId = ''; setChatSub('');
  }
  function checkRoomAttach() {
    if (!S.authed) return;
    var rm = el('v381RoomModal'); if (!rm) return;
    if (!rm.hidden && !rm.__v400Hosted) attachRoom(rm);
    else if (rm.hidden && rm.__v400Hosted) {
      detachRoom(rm);
      if (S.chat.state !== 'closed') { S.chat.state = 'closed'; applyLayout(); }
    } else if (rm.__v400Hosted && !rm.hidden) {
      var tt = ''; try { var t = qs('#v393RoomTitle', rm); if (t) tt = String(t.textContent || '').trim(); } catch (e0) { }
      if (tt) setChatSub(tt);
      var st = ''; try { var s = J381() && J381().room && J381().room.state ? J381().room.state() : null; if (s) st = String(s.roomId || ''); } catch (e1) { }
      if (st) S.chat.roomId = st;
      /* v416 ③: 최소화 상태에서도 방을 열면 항상 최상위로 (복원은 openChat 에서) */
      chatTop415();
    }
  }
  function openChat(roomId) {
    if (!S.authed) return false;
    if (roomId) {
      try { var j = J381(); if (j && j.room && j.room.open) j.room.open(String(roomId)); else return false; } catch (e0) { return false; }
      /* v416 ③: [가게] 탭에서 방을 누를 때 대화 창이 최소화(알약)·닫힘 상태면 즉시 복원 */
      if (S.chat.state === 'min' || S.chat.state === 'closed') { S.chat.state = 'open'; applyLayout(); }
      checkRoomAttach();
      chatTop415();
      if (splitOn415()) { try { var t2 = window.jb402TabletDesktop; if (t2 && t2.bringToFront) t2.bringToFront('chat'); } catch (e2) { } }
      return true;
    }
    return false;
  }
  function openLatestChat() {
    var rid = '';
    try {
      var j = J381();
      if (window.jb389OwnerWin && jb389OwnerWin.chatRooms && jb389OwnerWin.chatRooms.items) {
        var arr = jb389OwnerWin.chatRooms.items() || [];
        if (arr.length) rid = String(arr[0].roomId || '');
      }
      if (!rid) {
        var W = W389(); var bk = (W && W.bookings) || [];
        for (var i = 0; i < bk.length && !rid; i++) if (bk[i] && bk[i].roomId) rid = String(bk[i].roomId);
      }
    } catch (e0) { }
    if (!rid) { toast('예약 대화방이 없어요'); return false; }
    return openChat(rid);
  }

  /* =====================================================================
     최소화 · 복원 · 크기 · 열기
     ===================================================================== */
  function minimize(kind) {
    if (!S.authed) return false;
    if (kind === 'chat') S.chat.state = 'min'; else S.hw.state = 'min';
    applyLayout();
    return true;
  }
  function restore(kind) {
    if (!S.authed) return false;
    if (kind === 'chat') {
      if (!el('v381RoomModal') || !el('v381RoomModal').__v400Hosted) return false;
      S.chat.state = 'open'; applyLayout(); return true;
    }
    S.hw.state = 'open'; applyLayout(); renderHw(true); return true;
  }
  function setSize(kind, size) {
    if (size !== 'small' && size !== 'mid' && size !== 'full') return false;
    var st = S[kind];
    if (size === 'full') { if (st.size !== 'full') st.prevSize = st.size; }
    else { st.w = 0; st.h = 0; }
    if (kind === 'chat') S.chat.size = size; else S.hw.size = size;
    savePref(); applyLayout();
    return true;
  }
  /* v402: □ 최대화 ↔ ❐ 이전 크기·위치로 */
  function toggleMax(kind) {
    var st = S[kind]; if (!st) return '';
    if (st.size === 'full') { st.size = st.prevSize || (kind === 'chat' ? 'mid' : 'small'); }
    else {
      /* 지금 실제 위치·크기를 기억해 두었다가 ❐ 로 돌아오면 그 자리 그대로 복원한다 */
      try { var win = el(kind === 'hw' ? 'v400HwWin' : 'v400ChatWin'); if (win) { var r = win.getBoundingClientRect(); if (r.width > 0) { st.left = Math.round(r.left); st.top = Math.round(r.top); } } } catch (eTM) { }
      st.prevSize = st.size; st.size = 'full';
    }
    savePref(); applyLayout();
    return st.size;
  }
  function openHw() {
    if (!S.authed || ownerModeOff410()) return false;
    ensureDom();
    if (S.hw.state === 'closed') S.hw.state = 'open';
    applyLayout(); renderHw(true);
    return true;
  }
  function closeHw() { S.hw.state = 'closed'; applyLayout(); return true; }

  /* =====================================================================
     오너 기본 모드 ON (PIN 통과 즉시) · 일반 모드 OFF
     ===================================================================== */
  function ownerModalOpen() { var m = el('v381OwnerModal'); return !!(m && !m.hidden); }
  function defaultOwnerOn() {
    if (!S.authed) return false;
    if (ownerModeOff410()) return false;
    if (ownerModalOpen()) return false;
    try {
      var j = J381();
      if (j && j.sector && typeof j.sector.switchTo === 'function') {
        j.sector.switchTo('owner');
        /* 자동으로 켠 기본 오너 모드가 예약 현황 창의 지점 필터를 한 곳으로 좁혀 다른 지점 알림이 빠지지 않게 — 전체 지점 유지 */
        try {
          var W = W389();
          if (W && W.shopFilter) { W.shopFilter = ''; if (window.jb389OwnerWin && window.jb389OwnerWin.refreshBookings) window.jb389OwnerWin.refreshBookings(); }
        } catch (eF) { }
        return true;
      }
    } catch (e) { }
    return false;
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* 오너 모드 ↔ 일반 모드 선택 기록 (기본 ON은 PIN 통과/첫 실행 때만, 사용자가 끄면 세션 동안 유지) */
      if (tg.closest('#v381OwnerModal [data-v385-sector="user"]') || tg.closest('#v385SectorUser')) { setOptOut(true); return; }
      if (tg.closest('#v381OwnerModal [data-v385-sector="owner"]') || tg.closest('#v385SectorOwner') || tg.closest('#v381OwnerEntry')) { setOptOut(false); return; }
      if (tg.closest('#v381OwnerModal [data-v381-act="closeOwner"]')) { setOptOut(true); return; }
      var n = null; try { n = tg.closest('[data-v400-act]'); } catch (e0) { }
      if (!n) return;
      var act = String(n.getAttribute('data-v400-act') || '');
      try { ev.preventDefault(); } catch (e1) { }
      try { ev.stopPropagation(); } catch (e2) { }
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e3) { }
      if (act === 'hwMin' || act === 'hwClose') { minimize('hw'); return; }
      if (act === 'chatMin' || act === 'chatClose') { minimize('chat'); return; }
      if (act === 'hwPill') { restore('hw'); return; }
      if (act === 'chatPill') { restore('chat'); return; }
      if (act === 'hwSize') { setSize('hw', String(n.getAttribute('data-v400-size') || '')); return; }
      if (act === 'chatSize') { setSize('chat', String(n.getAttribute('data-v400-size') || '')); return; }
      if (act === 'hwMax') { toggleMax('hw'); return; }
      if (act === 'chatMax') { toggleMax('chat'); return; }
      if (act === 'hwOwner') { setOptOut(false); try { var j1 = J381(); if (j1 && j1.sector && j1.sector.switchTo) j1.sector.switchTo('owner'); } catch (e4) { } return; }
      if (act === 'hwReserve') { try { if (window.jb389OwnerWin && jb389OwnerWin.openMini) jb389OwnerWin.openMini(); } catch (e5) { } return; }
      if (act === 'hwChatLatest') { openLatestChat(); return; }
      if (act === 'hwChat') { openChat(String(n.getAttribute('data-room') || '')); return; }
    } catch (e) { }
  }
  function onDocKey(ev) {
    try {
      if (!ev || (ev.key !== 'Enter' && ev.keyCode !== 13)) return;
      var tg = ev.target;
      if (tg && tg.id === 'v400HwPill') { ev.preventDefault(); restore('hw'); }
      else if (tg && tg.id === 'v400ChatPill') { ev.preventDefault(); restore('chat'); }
    } catch (e) { }
  }

  /* =====================================================================
     오너 인증 감시 · 초기화
     ===================================================================== */
  function authedNow() {
    try { var j = J381(); return !!(j && j.sector && j.sector.isAuthed && j.sector.isAuthed()); } catch (e) { return false; }
  }
  function onAuthedFirst() {
    /* v410: 오너 모드 토글 OFF 면 자동으로 아무 창도 띄우지 않는다 (일반 여행자 화면) */
    if (ownerModeOff410()) { hideAll(); return; }
    /* 앱 실행 / PIN 통과 첫 감지 — 분리된 HoneyWay 창을 바로 연다 */
    if (S.hw.state === 'closed') { S.hw.state = 'open'; }
    applyLayout(); renderHw(true);
    /* 오너 기본 모드 ON — 사용자가 이번 세션에 일반 모드로 꺼 두지 않았을 때 */
    if (!optOut()) defaultOwnerOn();
  }
  function onAuthLost() {
    try { var rm = el('v381RoomModal'); if (rm && rm.__v400Hosted) detachRoom(rm); } catch (e0) { }
    S.hw.state = 'closed'; S.chat.state = 'closed'; S.hwSig = ''; S.chatSub = ''; S.badgeSig = '';
    hideAll();
  }
  function tick() {
    try { if (typeof document !== 'undefined' && document.hidden) return; } catch (eH) { }
    var a = authedNow();
    if (a !== S.authed) {
      S.authed = a;
      if (a) {
        /* PIN 통과(오너 인증 새로 성립) → 기본 ON을 위해 세션 OFF 기록 해제 */
        setOptOut(false);
        onAuthedFirst();
      } else onAuthLost();
      S.seenAuthed = true;
    } else if (a) {
      if (!S.seenAuthed) { S.seenAuthed = true; onAuthedFirst(); }
      if (S.hw.state === 'open') renderHw(false);
      updateBadges();
      checkRoomAttach();
    }
  }
  function init() {
    if (S.started) return; S.started = true;
    loadPref();
    try { document.addEventListener('click', onDocClick, true); } catch (e0) { }
    try { document.addEventListener('keydown', onDocKey, false); } catch (e1) { }
    try { window.addEventListener('resize', function () { try { applyLayout(); } catch (e2) { } }); } catch (e3) { }
    try {
      document.addEventListener('visibilitychange', function () { try { if (!document.hidden) tick(); } catch (e4) { } });
    } catch (e5) { }
    try { setInterval(tick, 500); } catch (e6) { }
    try { setTimeout(tick, 400); } catch (e7) { }
    try { setTimeout(tick, 1500); } catch (e8) { }
  }

  window.jb400OwnerPip = {
    version: VERSION,
    LS_PREF: LS_PREF, SS_OPTOUT: SS_OPTOUT,
    state: function () { return S; },
    isAuthed: function () { return !!S.authed; },
    openHoney: openHw, openChat: openChat, openLatestChat: openLatestChat,
    minimize: minimize, restore: restore, setSize: setSize, applyLayout: applyLayout, render: renderHw,
    toggleMax: toggleMax, savePref: savePref,
    ownerMode: { isOn: ownerModalOpen, defaultOn: defaultOwnerOn, optOut: optOut, setOptOut: setOptOut },
    _tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
