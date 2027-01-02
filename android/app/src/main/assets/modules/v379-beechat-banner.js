/* =====================================================================
   v379 ② BeeChat 포그라운드 상단 드롭다운 배너 (modules/v379-beechat-banner.js)
     · BeeChatMessagingService.kt 는 앱이 화면 앞(foregroundSink)이면 시스템 배너를 건너뛰고
       window.jb342OnPush(json) → jb342OnPushHook 으로 JS 에 넘긴다.
     · v366 installPushHook 이 window.jb379Banner.onPush(data) 를 먼저 부른다.
       - 지금 보고 있는 대화방이 그 방이면 배너를 띄우지 않는다 (inSameRoom → 토스트도 생략).
       - 전체 알림 OFF · 방 알림 끄기/무음/요청함 이면 띄우지 않는다.
     · 카톡처럼 화면 위에서 스르륵 내려오는 앱 안 배너 — 보낸 사람 이름 + 미리보기(한 줄),
       이모지 없는 깔끔한 단색 UI · 4초 뒤 자동 닫힘 · 위로 스와이프 닫기 · 탭하면 그 대화방/요청함으로 이동.
     · index.html 무증가 — v347-gems v379-loader 가 불러온다. 7개 국어.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb379Banner) return;
  var VERSION = 379;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var AUTO_MS = 4000;

  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  var T = {
    newMsg: { ko: '새 메시지가 왔어요', en: 'New message', ja: '新しいメッセージが届きました', zh: '收到新消息', th: 'มีข้อความใหม่', vi: 'Có tin nhắn mới', es: 'Tienes un mensaje nuevo', ru:'Новое сообщение' },
    friendReq: { ko: '새 친구 요청', en: 'New friend request', ja: '新しい友だち申請', zh: '新的好友请求', th: 'คำขอเป็นเพื่อนใหม่', vi: 'Lời mời kết bạn mới', es: 'Nueva solicitud de amistad', ru:'Новый запрос на добавление в друзья' },
    friendAccept: { ko: '친구 요청 수락', en: 'Friend request accepted', ja: '友だち申請が承認されました', zh: '好友请求已接受', th: 'ตอบรับคำขอเป็นเพื่อนแล้ว', vi: 'Đã chấp nhận lời mời kết bạn', es: 'Solicitud de amistad aceptada', ru:'Запрос на добавление в друзья принят' },
    aria: { ko: '새 알림', en: 'New notification', ja: '新しい通知', zh: '新通知', th: 'การแจ้งเตือนใหม่', vi: 'Thông báo mới', es: 'Notificación nueva', ru:'Новое уведомление' },
    close: { ko: '알림 닫기', en: 'Dismiss notification', ja: '通知を閉じる', zh: '关闭通知', th: 'ปิดการแจ้งเตือน', vi: 'Đóng thông báo', es: 'Cerrar notificación', ru:'Закрыть уведомление' }
  };
  function t(k) {
    var row = T[k] || {}; return String(row[lang()] || row.en || row.ko || k);
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function ch3state() { try { return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }

  var cur = null, timer = 0, shownAt = 0, touchY = 0, swiped = false, elRef = null;

  function injectCss() {
    try {
      if (el('v379BannerCss')) return;
      var st = document.createElement('style'); st.id = 'v379BannerCss';
      st.textContent =
        '#v379PushBanner{position:fixed;left:10px;right:10px;top:calc(8px + env(safe-area-inset-top,0px));z-index:100120;max-width:460px;margin:0 auto;display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:16px;border:1px solid rgba(17,24,39,.10);background:#FFFFFF;color:#111318;box-shadow:0 10px 30px rgba(15,23,42,.18),0 2px 6px rgba(15,23,42,.08);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif;transform:translateY(-140%);opacity:0;pointer-events:none;transition:transform .26s cubic-bezier(.2,.8,.25,1),opacity .18s ease;touch-action:none;cursor:pointer;-webkit-tap-highlight-color:transparent;box-sizing:border-box}' +
        'html[data-theme="dark"] #v379PushBanner{background:#20242C;color:#F2F4F8;border-color:rgba(255,255,255,.12);box-shadow:0 12px 34px rgba(0,0,0,.5)}' +
        '#v379PushBanner.on{transform:translateY(0);opacity:1;pointer-events:auto}' +
        '#v379PushBanner .v379pbAv{flex:0 0 auto;width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#FFD43B 0%,#F0A500 100%);color:#2B2110;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:900;line-height:1}' +
        '#v379PushBanner .v379pbMid{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '#v379PushBanner .v379pbName{font-size:13px;font-weight:900;line-height:1.25;letter-spacing:-.1px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v379PushBanner .v379pbBody{font-size:12px;font-weight:700;line-height:1.35;color:#5A6272;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        'html[data-theme="dark"] #v379PushBanner .v379pbBody{color:#B9C0CC}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function ensureEl() {
    if (elRef && elRef.parentNode) return elRef;
    injectCss();
    var b = el('v379PushBanner');
    if (!b) {
      b = document.createElement('div'); b.id = 'v379PushBanner'; b.hidden = true;
      b.setAttribute('role', 'button'); b.setAttribute('tabindex', '0');
      b.innerHTML = '<span class="v379pbAv" aria-hidden="true"></span><span class="v379pbMid"><b class="v379pbName"></b><span class="v379pbBody"></span></span>';
      (document.body || document.documentElement).appendChild(b);
      try {
        b.addEventListener('touchstart', function (ev) { try { var y = ev.touches && ev.touches[0] ? ev.touches[0].clientY : 0; touchY = y; swiped = false; } catch (e0) { } }, { passive: true });
        b.addEventListener('touchmove', function (ev) {
          try {
            var y = ev.touches && ev.touches[0] ? ev.touches[0].clientY : touchY;
            if (y - touchY < -24) { swiped = true; hide(); }
          } catch (e1) { }
        }, { passive: true });
        b.addEventListener('touchend', function () { try { if (swiped) { setTimeout(function () { swiped = false; }, 60); } } catch (e2) { } }, { passive: true });
      } catch (eT) { }
      b.addEventListener('click', function (ev) {
        try { if (ev && ev.preventDefault) ev.preventDefault(); if (ev && ev.stopPropagation) ev.stopPropagation(); } catch (e3) { }
        if (swiped) { swiped = false; return; }
        var c = cur; hide();
        if (!c) return;
        try { if (window.jb379Haptic) window.jb379Haptic('tap'); } catch (eH) { }
        try { if (c.rid) { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ roomId: c.rid }); } else if (c.kind === 'req') { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'requests' }); } else { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'friends' }); } } catch (eA) { }
      }, false);
    }
    elRef = b;
    return b;
  }
  function hide() {
    try { if (timer) { clearTimeout(timer); timer = 0; } } catch (e0) { }
    var b = elRef || el('v379PushBanner');
    if (b) { try { b.classList.remove('on'); } catch (e1) { } try { b.hidden = true; } catch (e2) { } }
    cur = null;
    return true;
  }
  function show(title, body, initial, ctx) {
    var b = ensureEl(); if (!b) return false;
    var av = b.querySelector('.v379pbAv'), nm = b.querySelector('.v379pbName'), bd = b.querySelector('.v379pbBody');
    var ini = String(initial || title || 'B').trim().slice(0, 1).toUpperCase() || 'B';
    if (av && av.textContent !== ini) av.textContent = ini;
    if (nm && nm.textContent !== String(title || '')) nm.textContent = String(title || '');
    if (bd && bd.textContent !== String(body || '')) bd.textContent = String(body || '');
    b.setAttribute('aria-label', t('aria') + ' · ' + String(title || ''));
    b.setAttribute('title', t('close'));
    cur = ctx || {};
    try { b.hidden = false; } catch (e0) { }
    /* 다음 프레임에 .on 을 더해 위에서 내려오는 전환이 보이게 */
    try { void b.offsetHeight; } catch (e1) { }
    try { b.classList.add('on'); } catch (e2) { }
    shownAt = Date.now();
    try { if (timer) clearTimeout(timer); timer = setTimeout(hide, AUTO_MS); } catch (e3) { }
    return true;
  }

  function classify(d) {
    d = d || {};
    var ty = String(d.type || ''), wty = String(d.workerType || '');
    var isMsg = (ty === 'ch3_msg' || ty === 'ch3_message' || wty === 'ch3_message' || wty === 'ch3_msg');
    var isReq = (ty === 'ch3_note' || ty === 'ch3_friend_request' || wty === 'ch3_friend_request' || wty === 'ch3_note');
    var isAcc = (ty === 'ch3_accept' || ty === 'ch3_friend_accept' || ty === 'ch3_request_accepted' || wty === 'ch3_friend_accept' || wty === 'ch3_request_accepted');
    if (!isMsg && !isReq && !isAcc) return null;
    return { kind: isMsg ? 'msg' : (isReq ? 'req' : 'accept'), rid: String(d.roomId || d.rid || d.chatId || '') };
  }
  function inSameRoom(d) {
    try {
      var c = classify(d); if (!c || !c.rid) return false;
      /* v426 166: 예약 대화방(#v381RoomModal)을 같은 방으로 열어 보고 있으면 푸시 배너를 띄우지 않는다 */
      try { var rmb = el('v381RoomModal'); if (rmb && !rmb.hidden && window.jb381 && jb381.room && typeof jb381.room.state === 'function') { var rsb = jb381.room.state(); if (rsb && String(rsb.roomId || '') === c.rid) return true; } } catch (eRb) { }
      var st = ch3state(); if (!st || !st.open || st.view !== 'room') return false;
      if (String(st.roomId || '') !== c.rid) return false;
      try { var root = el('ch3App'); if (root && root.hidden) return false; } catch (eR) { }
      try { if (typeof document !== 'undefined' && document && document.hidden) return false; } catch (eD) { }
      return true;
    } catch (e) { return false; }
  }
  function roomMuted(st, rid) {
    try {
      if (!rid || !st) return false;
      var list = st.rooms || [];
      for (var i = 0; i < list.length; i++) {
        var r = list[i];
        if (r && r.roomId === rid && (r.muted || r.notify === false || r.state === 'request')) return true;
      }
      if (st.room && st.room.roomId === rid && (st.room.muted || st.room.notify === false)) return true;
    } catch (e) { }
    return false;
  }
  /* 배너를 띄울지 판단 — 띄웠으면 true */
  function onPush(d) {
    try {
      var c = classify(d); if (!c) return false;
      var st = ch3state();
      if (st && st.allNotify === false) return false;
      if (c.rid && roomMuted(st, c.rid)) return false;
      if (inSameRoom(d)) return false;
      var name = String(d.fromName || d.from || d.title || 'BeeChat');
      var body = String(d.body || d.preview || d.title || '');
      if (c.kind === 'msg') {
        if (!body) body = t('newMsg');
      } else if (c.kind === 'req') {
        if (!body) body = t('friendReq');
      } else {
        if (!body) body = t('friendAccept');
      }
      return show(name, body, name, { kind: c.kind, rid: c.rid, msgId: String(d.msgId || '') });
    } catch (e) { return false; }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb379Banner = {
        version: VERSION, T: T, t: t, onPush: onPush, inSameRoom: inSameRoom, classify: classify,
        show: show, hide: hide, isOpen: function () { var b = elRef || el('v379PushBanner'); return !!(b && !b.hidden && b.classList && b.classList.contains('on')); },
        shownAt: function () { return shownAt; }, AUTO_MS: AUTO_MS,
        title: function () { var b = elRef || el('v379PushBanner'); var n = b && b.querySelector ? b.querySelector('.v379pbName') : null; return n ? String(n.textContent || '') : ''; },
        body: function () { var b = elRef || el('v379PushBanner'); var n = b && b.querySelector ? b.querySelector('.v379pbBody') : null; return n ? String(n.textContent || '') : ''; }
      };
    }
  } catch (eW) { }
})();
