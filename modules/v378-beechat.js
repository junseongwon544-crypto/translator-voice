/* =====================================================================
   v378 ② BeeChat 하단 탭 · 단체방 하위 탭 · 전화 다이얼 — 비순환(끝이 닫힌) 일직선 스와이프
     일직선 순서(왼쪽 → 오른쪽, 순환 없음 · 양 끝에서 멈춤):
       전화 다이얼 ↔ 친구(홈) ↔ 채팅 ↔ 단체방: 1. 커뮤니티 ↔ 단체방: 2. 동행·번개방 ↔ 자동 예약 ↔ 요청
     · 오른쪽→왼쪽(dx < 0) = 오른쪽으로 1칸 · 왼쪽→오른쪽(dx > 0) = 왼쪽으로 1칸
     · 친구 오른쪽→왼쪽 스와이프의 BeeChat 닫기(v366-exit) 는 제거 — 닫기는 좌상단 ✕ · 하드웨어 뒤로가기만
     · 자동 예약 탭은 「업데이트 예정」 안내 뷰 (ch3-messenger.js autoReserveHtml)
     · 가로 스크롤 영역 · 입력칸 · 텍스트 선택 · 대화방/시트 안에서는 스와이프 무시
   · index.html 무증가 — v347-gems v378-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 378;
  if (window.jb378Beechat) return;

  var LS_GTAB = 'jb366_groups_tab_v1';
  var THRESH = 50, RATIO = 1.5, MAXMS = 800;
  /* 왼쪽 → 오른쪽 일직선 순서 (끝은 닫힘) */
  var SEQ = ['dial', 'friends', 'chats', 'groups:comm', 'groups:meet', 'autoreserve', 'requests'];

  var STR = {
    autoReserveSoonTitle: { ko: '업데이트 예정', en: 'Coming soon', ja: 'アップデート予定', zh: '即将更新', th: 'เร็วๆ นี้', vi: 'Sắp ra mắt', es: 'Próximamente', ru:'Вскоре' },
    autoReserveSoonDesc: { ko: '자동 예약 기능은 다음 업데이트에서 열려요', en: 'Auto booking opens in the next update', ja: '自動予約は次のアップデートで公開します', zh: '自动预订功能将在下次更新中开放', th: 'การจองอัตโนมัติจะเปิดในอัปเดตถัดไป', vi: 'Tính năng đặt tự động sẽ mở ở bản cập nhật tới', es: 'La reserva automática se abrirá en la próxima actualización', ru:'Автобронирование откроется в следующем обновлении' }
  };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(sel) { try { return document.querySelector(sel); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function ch3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = ch3(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function hap() { try { if (typeof window.jb374Haptic === 'function') window.jb374Haptic('tap'); } catch (e) { } }

  function isDialOpen() {
    try { var d = el('v374Dialer'); return !!(d && !d.hidden && d.classList.contains('v374DialOpen')); } catch (e) { return false; }
  }
  function groupSub() {
    try { return String(localStorage.getItem(LS_GTAB) || 'comm') === 'meet' ? 'meet' : 'comm'; } catch (e) { return 'comm'; }
  }
  function meetAllowed() {
    try { var m = ch3(); return !(m && m.groupsAllowed) || !!m.groupsAllowed(); } catch (e) { return true; }
  }
  /* 지금 일직선 위 어느 칸에 있는지 (전화 다이얼 · BeeChat 탭 · 단체방 하위 탭) — 아니면 '' */
  function curNode() {
    if (isDialOpen()) return 'dial';
    var st = ch3State();
    if (!st || !st.open || st.view !== 'tabs' || st.sheet) return '';
    if (st.tab === 'groups') {
      var sub = (meetAllowed() && groupSub() === 'meet') ? 'meet' : 'comm';
      return 'groups:' + sub;
    }
    if (SEQ.indexOf(st.tab) >= 0) return st.tab;
    return '';
  }
  /* dx 부호에 따른 1칸 이동 대상 — 양 끝이면 '' (멈춤 · 순환 없음) */
  function target(from, dx) {
    var i = SEQ.indexOf(from);
    if (i < 0) return '';
    var ni = i + (dx < 0 ? 1 : -1);
    if (ni < 0 || ni >= SEQ.length) return '';
    var to = SEQ[ni];
    if (to === 'groups:meet' && !meetAllowed()) return '';
    if (to === 'groups:comm' && !meetAllowed()) return '';
    return to;
  }
  function applyGroupSub(sub) {
    sub = sub === 'meet' ? 'meet' : 'comm';
    try { localStorage.setItem(LS_GTAB, sub); } catch (e0) { }
    var btn = el(sub === 'meet' ? 'v366GTabMeet' : 'v366GTabComm');
    if (btn && btn.click) { try { btn.click(); return true; } catch (e1) { } }
    try { if (window.jb366Groups && typeof window.jb366Groups.paint === 'function') { window.jb366Groups.paint(); return true; } } catch (e2) { }
    return false;
  }
  function clickTab(tab) {
    var b = qs('#ch3Tabs5 [data-act="tab"][data-tab="' + tab + '"]');
    if (!b) { try { var m = ch3(); if (m && m.render) m.render(); } catch (e0) { } b = qs('#ch3Tabs5 [data-act="tab"][data-tab="' + tab + '"]'); }
    if (b && b.click) { try { b.click(); return true; } catch (e1) { } }
    return false;
  }
  function goTo(node) {
    if (!node) return false;
    if (node === 'dial') {
      try { if (window.jb375Beep && jb375Beep.dialer && typeof jb375Beep.dialer.open === 'function') return !!jb375Beep.dialer.open(); } catch (e0) { }
      return false;
    }
    var parts = node.split(':'), tab = parts[0], sub = parts[1] || '';
    if (isDialOpen()) { try { if (window.jb375Beep && jb375Beep.dialer && jb375Beep.dialer.close) jb375Beep.dialer.close(); } catch (e1) { } }
    var st = ch3State();
    if (!st || !st.open) {
      try { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: tab }); } catch (e2) { }
      if (tab === 'groups') setTimeout(function () { applyGroupSub(sub || 'comm'); }, 90);
      return true;
    }
    if (st.view !== 'tabs') {
      try { var m0 = ch3(); if (m0 && m0.goRoomBack) m0.goRoomBack(); } catch (e3) { }
      return true;
    }
    if (st.sheet) { try { var m1 = ch3(); if (m1 && m1.closeSheet) m1.closeSheet(); } catch (e4) { } }
    if (st.tab !== tab) {
      clickTab(tab);
      if (tab === 'groups') setTimeout(function () { applyGroupSub(sub || 'comm'); }, 70);
    } else if (tab === 'groups' && sub) {
      applyGroupSub(sub);
    }
    return true;
  }

  function inHorizScroller(node) {
    try {
      var n = node, d = 0;
      while (n && n.nodeType === 1 && d < 14) {
        if (n.id === 'ch3App' || n.id === 'ch3Main' || n.id === 'v374Dialer' || n.id === 'v375DlBody' || n === document.body) break;
        var cs = window.getComputedStyle(n);
        var ox = String(cs.overflowX || '');
        var oy = String(cs.overflowY || '');
        /* 가로 전용 스크롤 상자만 — 세로 스크롤(목록·본문)은 제외 */
        if ((ox === 'auto' || ox === 'scroll') && oy !== 'auto' && oy !== 'scroll' && n.scrollWidth > n.clientWidth + 4) return true;
        n = n.parentNode; d++;
      }
    } catch (e) { }
    return false;
  }
  function blockedTarget(tg) {
    try {
      if (!tg || !tg.closest) return true;
      if (tg.closest('input,textarea,select,[contenteditable="true"]')) return true;
      if (tg.closest('.ch3-sheet,.ch3-sheet-wrap,.ch3-room,.ch3-msgs,.ch3-composer,#v366Sheet')) return true;
      if (tg.closest('.v376FreeBlk,.v376QrBox,[data-v375-blk],.v375Blk,canvas')) return true;
    } catch (e) { }
    return false;
  }

  var DBG = { start: 0, end: 0, lastFail: '', from: '', to: '' };
  var S = null, BLOCK = false;
  function onStart(ev) {
    try {
      S = null; DBG.start++;
      /* v384: 전화 다이얼로그가 맨 아래 정중앙 바텀시트로 바뀌어 좌우 탭 스와이프·아래로 닫기를 자체 처리한다 */
      if (isDialOpen() && window.__v384DialSheet) { DBG.lastFail = 'v384dial'; return; }
      /* v385 36번: 예약 탭에서 PIN 인증된 사장님의 2섹터(일반|오너) 스와이프가 우선한다 */
      if (typeof window.__v385SectorActive === 'function' && window.__v385SectorActive()) { DBG.lastFail = 'v385sector'; return; }
      if (!ev || !ev.touches || ev.touches.length !== 1) { DBG.lastFail = 'touches'; return; }
      /* v391: 상세 사진 슬라이더처럼 data-no-swipe 가 붙은 영역의 좌우 스와이프는 그쪽이 처리 —
         이벤트 전파를 끊지 않고(사진 넘김 리스너가 받도록) 여기서만 무시한다 */
      if (ev.target && ev.target.closest && ev.target.closest('[data-no-swipe]')) { S = null; BLOCK = false; DBG.lastFail = 'noSwipe'; return; }
      /* 입력칸·시트·대화방·캔버스 위 터치는 스와이프를 아예 시작하지 않는다 (뒤쪽 제스처 모듈에도 넘기지 않음)
         같은 터치의 touchend 도 막아야 한다 — 안 그러면 stale 좌표로 v374 다이얼 닫기 같은 뒤쪽 핸들러가 오작동한다 */
      if (blockedTarget(ev.target)) {
        /* v384 ②(27번): 방 목록 롱프레스(입장·삭제·나가기 메뉴)가 동작하도록 방 행 터치는 막지 않고 v366 롱프레스(v366-beechat-clean.js)에 넘긴다 */
        var rp = ev.target && ev.target.closest ? ev.target.closest('.ch3-room[data-rid]') : null;
        if (rp && !ev.target.closest('.ch3-sheet,.ch3-sheet-wrap,.ch3-msgs,.ch3-composer,#v366Sheet,button')) { DBG.lastFail = 'roomPass'; return; }
        DBG.lastFail = 'blockedStart'; BLOCK = true; try { ev.stopImmediatePropagation(); } catch (eB) { } return;
      }
      BLOCK = false;
      var d = el('v374Dialer');
      var dialOpen = isDialOpen();
      if (!dialOpen) {
        /* 다이얼이 닫혀 있을 때는 BeeChat 본문·탭바에서 시작한 터치만 */
        var st = ch3State();
        if (!st || !st.open || st.view !== 'tabs' || st.sheet) { DBG.lastFail = 'state'; return; }
        var a = el('ch3App'); if (!a || a.hidden) { DBG.lastFail = 'hidden'; return; }
        var tg0 = ev.target;
        if (tg0 && tg0.closest && !a.contains(tg0)) { DBG.lastFail = 'outside'; return; }
        if (blockedTarget(tg0)) { DBG.lastFail = 'blocked'; return; }
      }
      var from = curNode();
      if (!from) { DBG.lastFail = 'nofrom'; return; }
      var t = ev.touches[0];
      S = { x: Number(t.clientX) || 0, y: Number(t.clientY) || 0, tg: ev.target, at: Date.now(), from: from };
    } catch (e) { S = null; }
  }
  function onEnd(ev) {
    try {
      if (BLOCK) { BLOCK = false; try { ev.stopImmediatePropagation(); ev.stopPropagation(); } catch (eB2) { } return; }
      if (!S) return;
      DBG.end++;
      var s = S; S = null;
      var t = ev && ev.changedTouches && ev.changedTouches[0];
      if (!t) { DBG.lastFail = 'notouch'; return; }
      var dx = (Number(t.clientX) || 0) - s.x, dy = (Number(t.clientY) || 0) - s.y;
      DBG.from = s.from; DBG.dx = Math.round(dx); DBG.dy = Math.round(dy);
      if (Date.now() - s.at > MAXMS) { DBG.lastFail = 'slow'; return; }
      if (Math.abs(dx) < THRESH) { DBG.lastFail = 'small'; return; }
      if (Math.abs(dx) <= Math.abs(dy) * RATIO) { DBG.lastFail = 'ratio'; return; }
      if (blockedTarget(s.tg)) { DBG.lastFail = 'blockedEnd'; return; }
      if (inHorizScroller(s.tg)) { DBG.lastFail = 'hscroll'; return; }
      try { var sel = window.getSelection && window.getSelection(); if (sel && !sel.isCollapsed && String(sel).length > 0) { DBG.lastFail = 'sel'; return; } } catch (eS) { }
      var to = target(s.from, dx);
      DBG.to = to || '';
      if (!to) { DBG.lastFail = 'end'; return; }   /* 양 끝(전화 다이얼 왼쪽 · 요청 오른쪽) — 멈춤 */
      if (goTo(to)) { try { ev.stopPropagation(); ev.stopImmediatePropagation(); } catch (eP) { } hap(); }
      else DBG.lastFail = 'goto';
    } catch (e2) { DBG.lastFail = 'err:' + String(e2 && e2.message || e2); }
  }
  function wire() {
    if (window.__v378BeechatWire) return false;
    window.__v378BeechatWire = true;
    /* window 캡처 단계 = document 캡처(v375 다이얼 스와이프 등)보다 먼저 실행된다 */
    window.addEventListener('touchstart', onStart, { passive: true, capture: true });
    window.addEventListener('touchend', onEnd, { passive: true, capture: true });
    return true;
  }
  function addStrings() {
    try { var m = ch3(); if (m && typeof m.addStrings === 'function') m.addStrings(STR); } catch (e) { }
  }

  window.jb378Beechat = {
    version: VERSION, SEQ: SEQ, STR: STR, _dbg: DBG,
    curNode: curNode, target: target, goTo: goTo, applyGroupSub: applyGroupSub,
    groupSub: groupSub, isDialOpen: isDialOpen, wire: wire, addStrings: addStrings
  };
  try { addStrings(); wire(); } catch (eI) { }
})();
