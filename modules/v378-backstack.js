/* =====================================================================
   v378 ③ 앱 전역 뒤로가기(◁) 히스토리 스택 — modules/v378-backstack.js
     "홈 화면 뒤로 가기 버튼 누르면 무조건 전에 쓰던 화면이 나와야 돼. 모든 앱 안에서 모든 창들은."
     · 화면 모드(번역기 · 비서 · 커뮤니티 · BeeChat) · 모달/시트(친구 추가 · 프로필 편집 · 전화 다이얼 ·
       커뮤니티 패널(일기·코스 공유 · 추천 여행지 …) · AI 일기 · 설정 · AI 쇼핑 · 인앱 브라우저 · 제휴 특가 ·
       전체 도구 …) · 대화방 진입 · BeeChat 탭 전환을 매 순간 스냅샷으로 기록한다.
     · 하드웨어 뒤로가기(window.jbHandleBack) 와 앱 안 ← 버튼은 항상 직전에 보던 화면으로 정확히 1칸 복귀.
     · 사용자가 ✕ 로 닫아 이미 지나온 화면으로 돌아가면(스택에 있는 상태와 같아지면) 스택을 그 지점까지만 남긴다.
     · 스택이 완전히 비었을 때(최상위 루트)만 기존 체인(v366-exit → v178 → MainActivity 종료 확인)에 넘긴다.
     · v377 친구 추가 → 프로필 편집 복귀 플래그(takeReturnTab)와 충돌 없이 소비한다.
     · index.html 무증가 — v347-gems v378-loader 가 마지막에 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 378;
  if (window.jbBackStack) return;

  var TICK_MS = 200;   /* v390 ⚡ 70ms → 200ms — 클릭·키 입력 직후에는 30ms 뒤 즉시 tick 이 돌아 체감 0 (초당 14회 전체 스냅샷 스캔 제거) */
  var MAX = 60;
  var BDBG = [];
  var stack = [];             /* 이전 화면 스냅샷들 (top = 바로 직전 화면) */
  var lastSnap = null;
  var lastSig = '';
  var restoringUntil = 0;
  var restoring = false;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function commPanel() { try { var st = window.jb276 && jb276.state; if (typeof st === 'function') st = st(); return (st && st.panel) ? String(st.panel) : ''; } catch (e) { return ''; } }
  function ch3state() { try { var m = window.JB_CH3_MESSENGER; return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }

  function vis(id) {
    var e = el(id); if (!e) return false;
    if (id === 'v347SheetRoot') return !!e.classList.contains('on');
    if (id === 'v374Dialer') return !!e.classList.contains('v374DialOpen') && !e.hidden;
    return !e.hidden;
  }
  function commSettingsOpen() {
    var s = el('v310CommSet');
    if (s && !s.hidden) return true;
    var cm = el('v276CommModal');
    return !!(cm && cm.classList.contains('v356commset'));
  }
  function bestTabNow() {
    try { if (window.jb378Community && jb378Community.state) return String(jb378Community.state().bestTab || 'places'); } catch (e) { }
    return 'places';
  }
  function shareSubNow() {
    try { if (window.jb378Community && jb378Community.state) return String(jb378Community.state().shareSub || 'diary'); } catch (e) { }
    return 'diary';
  }
  function groupSubNow() {
    try { if (window.jb378Beechat && jb378Beechat.groupSub) return jb378Beechat.groupSub(); } catch (e) { }
    return lsGet('jb366_groups_tab_v1') === 'meet' ? 'meet' : 'comm';
  }

  /* ---------- 현재 화면 스냅샷 ---------- */
  function snapshot() {
    var layers = [];
    /* 1) .promodal 오버레이 (문서 순서 = 아래 → 위) — v390 ⚡ 라이브 컬렉션 조회 (전체 선택자 탐색 제거) */
    var pms = document.getElementsByClassName ? document.getElementsByClassName('promodal') : qsa('.promodal');
    for (var i = 0; i < pms.length; i++) {
      var p = pms[i];
      if (!p || !p.id || p.hidden) continue;
      layers.push(p.id);
    }
    /* 2) 특수 전체화면/시트 */
    if (vis('ch3App') && layers.indexOf('ch3App') < 0) layers.push('ch3App');
    if (vis('v363Add') && layers.indexOf('v363Add') < 0) layers.push('v363Add');
    if (vis('v366Sheet') && layers.indexOf('v366Sheet') < 0) layers.push('v366Sheet');
    if (vis('v374Dialer') && layers.indexOf('v374Dialer') < 0) layers.push('v374Dialer');
    if (vis('v347SheetRoot') && layers.indexOf('v347SheetRoot') < 0) layers.push('v347SheetRoot');
    /* v366-exit 규칙: BeeChat 이 떠 있으면 커뮤니티는 뒤에 남지 않는다 — 여는 중간 단계의 유령 상태 제거 */
    var ch3Visible = vis('ch3App');
    if (ch3Visible) layers = layers.filter(function (x) { return x !== 'v276CommModal'; });

    var st = ch3state();
    var ch3 = null;
    /* BeeChat 창이 DOM 에 실제로 떠 있을 때만 상태를 기록한다 (여는 중간 단계의 유령 상태가 스택에 쌓이지 않게) */
    if (st && st.open && ch3Visible) {
      ch3 = {
        tab: String(st.tab || 'friends'),
        view: String(st.view || 'tabs'),
        roomId: (st.view === 'room') ? String(st.roomId || '') : '',
        sheet: st.sheet ? String(st.sheet.type || 'sheet') : '',
        gsub: String(st.tab === 'groups' ? groupSubNow() : '')
      };
    }
    var comm = null;
    var cm = el('v276CommModal');
    if (cm && !cm.hidden && !ch3Visible) {
      var panel = '';
      try { panel = commPanel(); } catch (e0) { }
      var ds = { top: 'diary', dsub: 'ai', asub: 'gen' };
      try { if (window.jb375 && typeof jb375.diarySubNow === 'function') ds = jb375.diarySubNow(); } catch (e1) { }
      comm = {
        panel: panel, dtab: String(ds.top || 'diary'), dsub: String(ds.dsub || 'ai'), asub: String(ds.asub || 'gen'),
        shareSub: shareSubNow(), bestTab: bestTabNow(), settings: commSettingsOpen()
      };
    }
    var addTab = '';
    if (vis('v363Add')) {
      try { addTab = String((window.jb363Add && jb363Add.tab) ? jb363Add.tab() : 'qr'); } catch (e2) { }
    }
    /* 전화 다이얼 안쪽 4탭(최근기록·키패드·연락처·명함) 전환은 히스토리 칸으로 세지 않는다 —
       다이얼 창 자체가 한 칸 (← · 뒤로가기 = 다이얼 닫고 직전 화면) */
    return { v: 1, layers: layers, ch3: ch3, comm: comm, addTab: addTab };
  }
  function sig(s) { try { return JSON.stringify(s); } catch (e) { return ''; } }

  /* ---------- 레이어 닫기/열기 어댑터 ---------- */
  function closeLayer(id) {
    try {
      if (id === 'v374Dialer') { if (window.jb375Beep && jb375Beep.dialer && jb375Beep.dialer.close) { jb375Beep.dialer.close(); return; } }
      else if (id === 'v363Add') { if (window.jb363Add && jb363Add.close) { jb363Add.close(); return; } }
      else if (id === 'v265DiaryModal') { if (typeof window.v265DiaryClose === 'function') { window.v265DiaryClose(); return; } }
      else if (id === 'v283Lightbox') { if (window.jb265 && jb265.lightboxClose) { jb265.lightboxClose(); return; } }
      else if (id === 'v285FoodModal') { if (window.jb285 && jb285.close) { jb285.close(); return; } }
      else if (id === 'v366Sheet') { if (window.jb366UI && jb366UI.closeSheet) { jb366UI.closeSheet(); return; } }
      else if (id === 'v347SheetRoot') { if (window.jb347Sheet && jb347Sheet.close) { jb347Sheet.close(); return; } }
      else if (id === 'v265BgModal') { if (window.jb265 && jb265.bgClose) { jb265.bgClose(); return; } }
      else if (id === 'v265CallModal') { if (window.jb265 && jb265.callClose) { jb265.callClose(); return; } }
      else if (id === 'v238PreTripModal') { if (typeof window.v238PreTripClose === 'function') { window.v238PreTripClose(); return; } }
    } catch (e0) { }
    try {
      var e = el(id); if (!e) return;
      /* v178 레지스트리에 닫기 함수가 있으면 그대로 쓴다 (body 클래스 정리 포함) */
      if (window.jb178 && jb178.closeLayer && jb178.layers) {
        for (var i = 0; i < jb178.layers.length; i++) {
          if (jb178.layers[i] && jb178.layers[i].id === id) { jb178.closeLayer(jb178.layers[i]); }
        }
      }
      e.hidden = true;
    } catch (e1) { }
  }
  function openLayer(id, target) {
    try {
      if (id === 'v374Dialer') { if (window.jb375Beep && jb375Beep.dialer && jb375Beep.dialer.open) { jb375Beep.dialer.open(); return; } }
      else if (id === 'v363Add') {
        if (window.jb363Add && jb363Add.open) {
          var rt = ''; try { if (jb363Add.takeReturnTab) rt = jb363Add.takeReturnTab(); } catch (eR) { }
          jb363Add.open(rt || (target && target.addTab) || 'qr'); return;
        }
      }
      else if (id === 'v265DiaryModal') { if (window.jb265 && jb265.diaryOpen) { jb265.diaryOpen(); return; } if (typeof window.v265DiaryOpen === 'function') { window.v265DiaryOpen(); return; } }
      else if (id === 'v285FoodModal') { if (window.jb285 && jb285.open) { jb285.open(); return; } }
      else if (id === 'v366Sheet') { var s = el('v366Sheet'); if (s) s.hidden = false; return; }
      else if (id === 'v347SheetRoot') { if (window.jb347Sheet && jb347Sheet.open) { jb347Sheet.open(); return; } }
    } catch (e0) { }
    try { var e = el(id); if (e) e.hidden = false; } catch (e1) { }
  }

  function mainOf(snap) {
    var L = (snap && snap.layers) ? snap.layers : [];
    if (L.indexOf('ch3App') >= 0) return 'beechat';
    if (L.indexOf('v276CommModal') >= 0) return 'community';
    if (L.indexOf('aiModal') >= 0) return 'assistant';
    return 'translator';
  }
  function setMain(name, target) {
    var cur = mainOf(snapshot());
    if (cur === name) return;
    if (name === 'beechat') {
      try {
        var tab = (target && target.ch3 && target.ch3.tab) ? target.ch3.tab : 'friends';
        if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: tab });
      } catch (e0) { }
      try { if (window.jb378Beechat && target && target.ch3 && target.ch3.tab === 'groups' && target.ch3.gsub) setTimeout(function () { jb378Beechat.applyGroupSub(target.ch3.gsub); }, 90); } catch (e1) { }
      return;
    }
    /* BeeChat 을 닫는다 */
    try { if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); } catch (e2) { }
    if (name === 'community') {
      try {
        if (window.jb356Ch3 && jb356Ch3.openCommunityFromLauncher && jb356Ch3.openCommunityFromLauncher()) return;
      } catch (e3) { }
      try { if (window.jb285 && jb285.openCommunityFromTranslator) { jb285.openCommunityFromTranslator(); return; } } catch (e4) { }
      try { if (window.jb276 && jb276.openCommunity) jb276.openCommunity('left'); } catch (e5) { }
      var cm0 = el('v276CommModal'); if (cm0 && cm0.hidden) cm0.hidden = false;
      return;
    }
    try { if (typeof window.v276CommBack === 'function') window.v276CommBack(); else if (window.jb276 && jb276.commBack) jb276.commBack(); } catch (e6) { }
    if (name === 'assistant') {
      try { if (window.jb175 && jb175.openAssistant) jb175.openAssistant(); } catch (e7) { }
      var ai = el('aiModal'); if (ai && ai.hidden) ai.hidden = false;
      try { document.documentElement.classList.add('jbAsstMode'); } catch (e8) { }
      return;
    }
    /* translator */
    try { if (window.jb175 && jb175.closeAssistant) jb175.closeAssistant(); else if (typeof window.closeAiModal === 'function') window.closeAiModal(); } catch (e9) { }
    var ai2 = el('aiModal'); if (ai2) ai2.hidden = true;
    try { if (window.jb356Ch3 && jb356Ch3.goTranslatorMain) jb356Ch3.goTranslatorMain(); } catch (e10) { }
  }

  function restoreComm(target) {
    var tc = target && target.comm; if (!tc) return;
    try {
      var curPanel = ''; try { curPanel = commPanel(); } catch (eP) { }
      if (curPanel !== tc.panel) {
        if (tc.panel) { if (window.jb276 && jb276.panelOpen) jb276.panelOpen(tc.panel); }
        else { if (window.jb276 && jb276.panelBack) jb276.panelBack(); }
      }
    } catch (e0) { }
    /* 설정 화면 */
    try {
      var wantSet = !!tc.settings, isSet = commSettingsOpen();
      if (wantSet && !isSet) { var sb = el('v276CommSetBtn') || el('v310CommSetBtn'); if (sb && sb.click) sb.click(); }
      else if (!wantSet && isSet) { var bb = el('v356CommBack') || el('v310CommSetBack'); if (bb && bb.click) bb.click(); }
    } catch (e1) { }
    if (tc.panel === 'share') {
      try {
        if (window.jb375 && jb375.diaryTab) {
          jb375.diaryTab(tc.dtab || 'diary');
          if (tc.dtab === 'diary' && jb375.diarySub) jb375.diarySub(tc.dsub || 'ai');
          if (tc.dtab === 'aicourse' && jb375.aiSub) jb375.aiSub(tc.asub || 'gen');
          if (tc.dtab === 'share' && window.jb378Community && jb378Community.setShareSub) jb378Community.setShareSub(tc.shareSub || 'diary');
        }
      } catch (e2) { }
      if (tc.dtab === 'share' && window.jb378Community && jb378Community.setShareSub) {
        try { jb378Community.setShareSub(tc.shareSub || 'diary'); } catch (e3) { }
      }
    }
    if (tc.panel === 'best' && window.jb378Community && jb378Community.setBestTab) {
      try { jb378Community.setBestTab(tc.bestTab || 'places'); } catch (e4) { }
    }
  }
  function restoreCh3(target) {
    var tc = target && target.ch3; if (!tc) return;
    var st = ch3state(); if (!st || !st.open) return;
    try {
      if (tc.view === 'room' && tc.roomId) {
        if (st.view !== 'room' || String(st.roomId || '') !== tc.roomId) {
          if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.openRoomById) JB_CH3_MESSENGER.openRoomById(tc.roomId);
        }
        return;
      }
      if (st.sheet) { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.closeSheet) JB_CH3_MESSENGER.closeSheet(); }
      if (st.view === 'room') { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.goRoomBack) JB_CH3_MESSENGER.goRoomBack(); }
      if (tc.tab && tc.tab !== st.tab) {
        var b = null;
        try { b = document.querySelector('#ch3Tabs5 [data-act="tab"][data-tab="' + tc.tab + '"]'); } catch (e0) { }
        if (b && b.click) b.click();
        else if (window.jb378Beechat && jb378Beechat.goTo) jb378Beechat.goTo(tc.tab);
      }
      if (tc.tab === 'groups' && tc.gsub && window.jb378Beechat && jb378Beechat.applyGroupSub) {
        var wantMeet = tc.gsub === 'meet';
        var curSub = groupSubNow();
        if ((wantMeet && curSub !== 'meet') || (!wantMeet && curSub !== 'comm')) jb378Beechat.applyGroupSub(tc.gsub);
      }
    } catch (e1) { }
    try {
      if (target.dialTab && window.jb375Beep && jb375Beep.dialer && jb375Beep.dialer.tab) {
        var dd = el('v374Dialer');
        if (dd && !dd.hidden) jb375Beep.dialer.tab(target.dialTab);
      }
    } catch (e2) { }
  }

  function sameSet(a, b) {
    a = a || []; b = b || [];
    if (a.length !== b.length) return false;
    for (var i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    return true;
  }

  function restore(target) {
    if (!target) return false;
    restoring = true;
    restoringUntil = Date.now() + 1200;
    BDBG.push('restore:' + JSON.stringify(target.layers) + '|main=' + mainOf(target));
    try {
      var cur = snapshot();
      BDBG.push('cur:' + JSON.stringify(cur.layers));
      /* 1) 대상에 없는 보조 레이어를 위에서 아래로 닫는다 */
      for (var i = cur.layers.length - 1; i >= 0; i--) {
        var idC = cur.layers[i];
        if (target.layers.indexOf(idC) >= 0) continue;
        if (idC === 'ch3App' || idC === 'v276CommModal' || idC === 'aiModal') continue;
        BDBG.push('close:' + idC);
        closeLayer(idC);
      }
      /* 2) 메인 화면 모드 맞추기 */
      var curMain = mainOf(cur), tgtMain = mainOf(target);
      BDBG.push('mains:' + curMain + '->' + tgtMain);
      setMain(tgtMain, target);
      /* 3) 대상에만 있는 보조 레이어를 연다 */
      for (var j = 0; j < target.layers.length; j++) {
        var idT = target.layers[j];
        if (cur.layers.indexOf(idT) >= 0) continue;
        if (idT === 'ch3App' || idT === 'v276CommModal' || idT === 'aiModal') continue;
        BDBG.push('open:' + idT);
        openLayer(idT, target);
      }
      /* 4) 내부 상태(탭·패널·대화방) 복원 */
      if (target.ch3) restoreCh3(target);
      if (target.comm) restoreComm(target);
    } catch (e0) { }
    /* 복원이 화면에 반영될 때까지 잠깐 기다린 뒤 스냅샷을 다시 잡는다 */
    var start = Date.now();
    (function settle() {
      try {
        var now = snapshot();
        var matched = sameSet(now.layers, target.layers) && (function () {
          if (target.comm && now.comm) return now.comm.panel === target.comm.panel;
          return true;
        })();
        if (!matched && (Date.now() - start) < 900) { setTimeout(settle, 60); return; }
        BDBG.push('settled:' + matched + ':' + JSON.stringify(now.layers));
        lastSnap = now; lastSig = sig(now);
        restoring = false;
        restoringUntil = Date.now() + 120;
      } catch (e1) { restoring = false; restoringUntil = Date.now() + 120; }
    })();
    return true;
  }

  /* ---------- 스택 연산 ---------- */
  function push(s) {
    if (!s) return false;
    var g = sig(s);
    if (!g) return false;
    if (stack.length && sig(stack[stack.length - 1]) === g) return false;
    stack.push(s);
    if (stack.length > MAX) stack.shift();
    return true;
  }
  function pop() { return stack.length ? stack.pop() : null; }
  function clear() { stack.length = 0; lastSnap = snapshot(); lastSig = sig(lastSnap); return true; }
  function size() { return stack.length; }
  function peek() { return stack.length ? stack[stack.length - 1] : null; }
  function goBack() {
    if (!lastSnap) { lastSnap = snapshot(); lastSig = sig(lastSnap); }
    var curG = lastSig || sig(snapshot());
    var target = null;
    while (stack.length) {
      var t = stack.pop();
      if (sig(t) !== curG) { target = t; break; }
    }
    if (!target) { lastSnap = snapshot(); lastSig = sig(lastSnap); return false; }
    restore(target);
    return true;
  }

  /* ---------- 변화 감지 (tick) ---------- */
  function tick() {
    try {
      /* 다른 모듈(v366-exit 등)이 나중에 jbHandleBack 을 다시 감싸면 우리 래퍼를 다시 바깥에 둔다 */
      if (window.jbHandleBack && !window.jbHandleBack.__v378bs) installBack();
      if (restoring || Date.now() < restoringUntil) return;
      var now = snapshot();
      var g = sig(now);
      if (!lastSnap) { lastSnap = now; lastSig = g; return; }
      if (g === lastSig) return;
      /* ⓐ 이미 지나온 상태(스택 안)로 돌아갔으면 → 그 지점까지 스택을 줄인다 (✕ 닫기 · 뒤로가기 공통) */
      var found = -1;
      for (var i = stack.length - 1; i >= 0; i--) {
        if (sig(stack[i]) === g) { found = i; break; }
      }
      if (found >= 0) {
        stack.length = found;   /* found 바로 앞 상태들이 남는다 */
      } else {
        push(lastSnap);
      }
      lastSnap = now; lastSig = g;
    } catch (e) { }
  }

  /* ---------- 하드웨어 뒤로가기 래퍼 ---------- */
  function installBack() {
    try {
      var prev = window.jbHandleBack;
      if (prev && prev.__v378bs) return;
      var w = function () {
        try { if (restoring && Date.now() < restoringUntil) return true; } catch (eR) { }
        if (stack.length > 0) { return goBack(); }
        return (typeof prev === 'function') ? prev.apply(this, arguments) : false;
      };
      w.__v378bs = true; w.__v378prev = prev;
      window.jbHandleBack = w;
      return true;
    } catch (e) { return false; }
  }

  /* ---------- 앱 안 ← 버튼 — 스택이 있으면 1칸 복귀 ---------- */
  var BACK_SEL = '.v276back,#v375DlBack,#v356CommBack,#v310CommSetBack,#ch3App [data-act="roomBack"],.v373Back';
  function wireBackButtons() {
    if (window.__v378bbWire) return false;
    window.__v378bbWire = true;
    document.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target;
        if (!tg || !tg.closest) return;
        var b = tg.closest(BACK_SEL);
        if (!b) return;
        if (stack.length <= 0) return;
        if (restoring || Date.now() < restoringUntil) return;
        if (ev.__v378bb) return;
        ev.__v378bb = true;
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e1) { }
        tick();   /* 현재 화면 스냅샷을 최신으로 맞춘 뒤 */
        if (goBack()) { try { if (typeof window.jb374Haptic === 'function') window.jb374Haptic('tap'); } catch (eH) { } }
      } catch (e2) { }
    }, true);
    return true;
  }

  function init() {
    try { lastSnap = snapshot(); lastSig = sig(lastSnap); } catch (e0) { }
    /* 부팅 직후의 스플래시·첫 안내 변화는 기록하지 않는다 — 안정된 뒤부터 스택 시작 */
    setTimeout(function () { try { stack.length = 0; lastSnap = snapshot(); lastSig = sig(lastSnap); } catch (e1) { } }, 1200);
    try { setInterval(tick, TICK_MS); } catch (e2) { }
    try { installBack(); } catch (e3) { }
    try { wireBackButtons(); } catch (e4) { }
    /* 다른 모듈이 나중에 jbHandleBack 을 감싸더라도 최종 진입점이 우리 래퍼가 되게 재확인 */
    try { setTimeout(installBack, 300); setTimeout(installBack, 1500); } catch (e5) { }
    /* 클릭·키 입력 직후에는 즉시 스냅샷 비교 */
    try {
      document.addEventListener('click', function () { setTimeout(tick, 30); }, true);
      document.addEventListener('touchend', function () { setTimeout(tick, 30); }, true);
      document.addEventListener('keydown', function () { setTimeout(tick, 30); }, true);
    } catch (e6) { }
  }

  window.jbBackStack = {
    version: VERSION,
    push: push, pop: pop, clear: clear, size: size, peek: peek,
    goBack: goBack, tick: tick, snapshot: snapshot, sig: sig, restore: restore,
    installBack: installBack, _stack: function () { return stack.slice(); }, _dbg: BDBG
  };
  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
