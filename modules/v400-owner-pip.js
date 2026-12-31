/* =====================================================================
   v400 → v417 June bee (1.0.217 / 417) — 오너 분리 창 폐지 · BeeChat 단일 통합
   ---------------------------------------------------------------------
   · v417 원준성 님 확정: 별도 「예약 대화방」 플로팅 창(#v400ChatWin) · 중복 「HoneyWay」
     요약 창(#v400HwWin) 둘 다 폐지.
       - 예약 대화는 BeeChat [가게] 탭에서 방을 누르면 BeeChat 칸 안에서 바로 연다
         (window.jb417OpenBookingRoom · modules/v417-ux.js)
       - HoneyWay 요약은 예약 현황 + BeeChat + 간편 POS 로 흡수
   · 이 파일은 다른 모듈이 호출하는 window.jb400OwnerPip 공개 API(호환)만 유지한다.
     오너 인증 판정(isAuthed) · 오너 모드 기본 ON(defaultOn) · openChat 라우팅 · optOut.
   · index.html 무증가 — v347-gems v400-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb400OwnerPip) return;
  var VERSION = 417;
  var LS_PREF = 'jb400_owner_pip_v1';
  var SS_OPTOUT = 'jb400_owner_optout_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function W389() { try { return (window.jb389OwnerWin && window.jb389OwnerWin.state) ? window.jb389OwnerWin.state() : null; } catch (e) { return null; } }

  var S = {
    authed: false, seenAuthed: false,
    hw: { state: 'closed', size: 'small', left: null, top: 64, w: 0, h: 0, prevSize: 'small' },
    chat: { state: 'closed', size: 'mid', left: null, top: 84, roomId: '', w: 0, h: 0, prevSize: 'mid' },
    hwSig: '', chatSub: '', drag: null, started: false, badgeSig: ''
  };
  function optOut() { try { return sessionStorage.getItem(SS_OPTOUT) === '1'; } catch (e) { return false; } }
  function setOptOut(on) { try { if (on) sessionStorage.setItem(SS_OPTOUT, '1'); else sessionStorage.removeItem(SS_OPTOUT); } catch (e) { } }
  function ownerModeOff410() { try { return !!(window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function' && !window.jb410OwnerMode.isOn()); } catch (e) { return false; } }
  function ownerModalOpen() { var m = el('v381OwnerModal'); return !!(m && !m.hidden); }
  function authedNow() {
    try { var j = J381(); return !!(j && j.sector && j.sector.isAuthed && j.sector.isAuthed()); } catch (e) { return false; }
  }

  /* 예약 대화방 열기 — v417부터 BeeChat 통합 호스팅(jb417OpenBookingRoom)으로 라우팅 */
  function openChat(roomId) {
    if (!roomId) return false;
    try {
      if (typeof window.jb417OpenBookingRoom === 'function') return !!window.jb417OpenBookingRoom(String(roomId));
    } catch (e0) { }
    try { var j = J381(); if (j && j.room && j.room.open) { j.room.open(String(roomId)); return true; } } catch (e1) { }
    return false;
  }
  function openLatestChat() {
    var rid = '';
    try {
      if (window.jb389OwnerWin && jb389OwnerWin.chatRooms && jb389OwnerWin.chatRooms.items) {
        var arr = jb389OwnerWin.chatRooms.items() || [];
        if (arr.length) rid = String(arr[0].roomId || '');
      }
      if (!rid) {
        var W = W389(); var bk = (W && W.bookings) || [];
        for (var i = 0; i < bk.length && !rid; i++) if (bk[i] && bk[i].roomId) rid = String(bk[i].roomId);
      }
    } catch (e0) { }
    if (!rid) return false;
    return openChat(rid);
  }
  /* 오너 기본 모드 ON — PIN 통과/첫 실행 때 sector 를 owner 로 (v402 분할·작업 표시줄의 기반) */
  function defaultOwnerOn() {
    if (!S.authed) return false;
    if (ownerModeOff410()) return false;
    if (ownerModalOpen()) return false;
    try {
      var j = J381();
      if (j && j.sector && typeof j.sector.switchTo === 'function') {
        j.sector.switchTo('owner');
        try {
          var W = W389();
          if (W && W.shopFilter) { W.shopFilter = ''; if (window.jb389OwnerWin && window.jb389OwnerWin.refreshBookings) window.jb389OwnerWin.refreshBookings(); }
        } catch (eF) { }
        return true;
      }
    } catch (e) { }
    return false;
  }
  function onAuthedFirst() {
    if (ownerModeOff410()) return;
    if (optOut()) return;
    /* v417: 분할이 이미 켜진 뒤(로그인 직후 자동 오너 모드)면 switchTo('owner') 가 여는 내 가게 관리 모달은 바로 접는다 —
       포스 분할 화면이 기본이고, 사용자가 하단 [오너 모드] 를 눌러야 모달이 열린다 */
    var wasOpen = ownerModalOpen();
    var t = null; try { t = window.jb402TabletDesktop || null; } catch (eT) { }
    var alreadySplit = !!(t && typeof t.isSplit === 'function' && t.isSplit());
    var did = defaultOwnerOn();
    if (did && !wasOpen && alreadySplit) {
      try { var om = el('v381OwnerModal'); if (om && !om.hidden) om.hidden = true; } catch (eH) { }
    }
  }
  function tick() {
    try { if (typeof document !== 'undefined' && document.hidden) return; } catch (eH) { }
    var a = authedNow();
    if (a !== S.authed) {
      S.authed = a;
      if (a) { setOptOut(false); onAuthedFirst(); } else { S.hw.state = 'closed'; S.chat.state = 'closed'; }
      S.seenAuthed = true;
    } else if (a) {
      if (!S.seenAuthed) { S.seenAuthed = true; onAuthedFirst(); }
      /* v417: HoneyWay 창 폐지로 사라진 '내가 손님으로 예약한 방' 로딩을 여기서 한 번 당긴다 (채팅/가게 탭 예약 대화에 필요) */
      try {
        var w = window.jb389OwnerWin;
        if (w && w.chatRooms && typeof w.chatRooms.reload === 'function' && w.state) {
          var stw = w.state();
          if (stw && !stw.mineAt) w.chatRooms.reload();
        }
      } catch (eMine) { }
    }
  }
  function init() {
    if (S.started) return; S.started = true;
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
    openHoney: function () { return false; },
    openChat: openChat, openLatestChat: openLatestChat,
    minimize: function () { return false; }, restore: function () { return false; },
    setSize: function () { return false; }, applyLayout: function () { }, render: function () { },
    toggleMax: function () { return ''; }, savePref: function () { },
    ownerMode: { isOn: ownerModalOpen, defaultOn: defaultOwnerOn, optOut: optOut, setOptOut: setOptOut },
    _tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
