/* =====================================================================
   v343 🐝 BeeChat 네이티브 글루 — 챕터 3 (Android 앱 안에서만 동작)
   파일: modules/v342-beechat-native-bridge.js   (이름은 고정 · index.html 에서 ch3-messenger.js 뒤에 로드)
   · v342(ch3-messenger.js)의 화면·워커 호출은 건드리지 않고, 네이티브 다리만 감싼다.
   · 모든 함수는 브리지가 없으면(웹) 안전한 기본값을 돌려준다.
   · 노출:
       window.jb342 = { pinMessengerShortcut, notifMode, setNotifMode, testNotification,
                        fcmToken, drainPush, registerPush, googleSignIn, phoneStart, phoneVerify,
                        idToken, signOut, authState, openBeeChat, openFromShortcut,
                        on(evt, fn) }
       window.jb342OpenBeeChatFromShortcut(query)   ← MainActivity 가 호출 (바로가기·알림 탭)
       window.jb342OnPush(json)                     ← BeeChatMessagingService(포그라운드) 가 호출
       window.jb342AuthResult(json)                 ← BeeChatFirebaseAuth 결과
   · 다른 모듈(ch3-messenger.js)이 넘겨줄 훅(있으면 부른다 · 없으면 무해):
       window.jb342OpenBeeChatHook(queryObj)   → BeeChat 화면 열기 (없으면 #ch3Entry 등 클릭 시도)
       window.jb342OnPushHook(dataObj)          → 앱 안 말풍선/수신 화면
       window.jb342OnAuthHook(resultObj)        → 로그인 결과 처리(워커 전송 등)
   ===================================================================== */
(function () {
  'use strict';
  if (window.jb342) return;

  var LS_NOTIF = 'jb_beechat_notif_mode_v1';
  var LS_SESSION = 'jb_ch3_session';            /* v365 (#18): jb_ch3_session_v1 → jb_ch3_session 통일 */
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var VALID_MODES = { sound: 1, vibrate: 1, silent: 1 };

  function B() { try { return window.AndroidBridge || null; } catch (e) { return null; } }
  function N() { try { return window.AndroidNative || null; } catch (e) { return null; } }
  function has(name) { var b = B(); return !!(b && typeof b[name] === 'function'); }
  function callStr(name, def) {
    try { if (has(name)) return String(B()[name].apply(B(), Array.prototype.slice.call(arguments, 2)) || ''); } catch (e) { }
    return def == null ? '' : def;
  }
  function emit(evt, detail) {
    try { window.dispatchEvent(new CustomEvent('jb342:' + evt, { detail: detail })); } catch (e) { }
  }
  function safeJson(s, def) { try { return JSON.parse(s); } catch (e) { return def; } }

  // ─────────────────────────────────────────────────────────────
  //  1) 홈 화면 바로가기 (AndroidNative.pinMessengerShortcut)
  // ─────────────────────────────────────────────────────────────
  function pinMessengerShortcut() {
    if (!has('pinMessengerShortcut')) return 'web';
    return callStr('pinMessengerShortcut', 'failed');
  }
  var N0 = N();
  if (N0 && N0.ok && typeof N0.pinMessengerShortcut !== 'function') {
    // index.html 의 AndroidNative 래퍼에 별칭이 없어도 jb342 로 부를 수 있게만 해 둔다 (전역 덮어쓰기 X)
  }

  // ─────────────────────────────────────────────────────────────
  //  2) 알림 채널 모드 (sound | vibrate | silent) + 테스트 알림
  // ─────────────────────────────────────────────────────────────
  function notifMode() {
    var m = callStr('beechatNotifMode', '');
    if (VALID_MODES[m]) { try { localStorage.setItem(LS_NOTIF, m); } catch (e) { } return m; }
    try { m = localStorage.getItem(LS_NOTIF) || 'sound'; } catch (e) { m = 'sound'; }
    return VALID_MODES[m] ? m : 'sound';
  }
  function setNotifMode(mode) {
    var m = VALID_MODES[mode] ? mode : 'sound';
    try { localStorage.setItem(LS_NOTIF, m); } catch (e) { }
    var r = callStr('beechatSetNotifMode', m, m);
    emit('notifmode', { mode: r || m });
    return r || m;
  }
  /* v366 (#29): 전체 알림 ON/OFF — AndroidNative.beechatAllNotify / beechatSetAllNotify */
  function allNotify() {
    try{ if(has('beechatAllNotify')) return !!B().beechatAllNotify(); }catch(e){}
    return true;
  }
  function setAllNotify(on) {
    try{ if(has('beechatSetAllNotify')) return !!B().beechatSetAllNotify(!!on); }catch(e){}
    return !!on;
  }
  function testNotification(mode) {
    try { if (has('beechatTestNotification')) return !!B().beechatTestNotification(mode == null ? '' : String(mode)); } catch (e) { }
    return false;
  }
  /* v369: 앱이 앞에 있을 때(폴링·포그라운드 푸시로 새 쪽지 감지) 알림음·진동 — AndroidBridge.beechatNotifyInApp(mode, title, body, msgId) */
  function notifyInApp(mode, title, body, msgId) {
    var m = VALID_MODES[mode] ? mode : notifMode();
    var args = [m, String(title == null ? 'BeeChat' : title), String(body == null ? '' : body), String(msgId == null ? '' : msgId)];
    try { if (has('beechatNotifyInApp')) return !!B().beechatNotifyInApp.apply(B(), args); } catch (e) { }
    try { var n = N(); if (n && typeof n.beechatNotifyInApp === 'function') return !!n.beechatNotifyInApp.apply(n, args); } catch (e2) { }
    return false;
  }
  function canFullScreen() {
    try { if (has('beechatCanFullScreen')) return !!B().beechatCanFullScreen(); } catch (e) { }
    return true;
  }

  // ─────────────────────────────────────────────────────────────
  //  3) FCM 토큰 · 푸시
  // ─────────────────────────────────────────────────────────────
  function fcmToken() { return callStr('beechatFcmToken', ''); }
  function drainPush() { return safeJson(callStr('beechatPushDrain', '[]'), []); }

  function workerHeaders(session, extra) {
    var h = { 'Content-Type': 'application/json' };
    try {
      if (typeof window.jb283WorkerHeaders === 'function') {
        var hh = window.jb283WorkerHeaders(WORKER + '/ch3/push/register', h);
        if (hh) h = hh;
      }
    } catch (e) { }
    if (!h['X-JB-App-Token']) {
      try {
        var n = N();
        var t = (n && typeof n.appToken === 'function') ? n.appToken() : (has('appToken') ? B().appToken() : '');
        if (t) h['X-JB-App-Token'] = String(t);
      } catch (e) { }
    }
    if (session) h['Authorization'] = 'Bearer ' + session;
    if (extra) for (var k in extra) h[k] = extra[k];
    return h;
  }

  /** 세션(sess_…)으로 FCM 토큰을 워커에 등록: POST /ch3/push/register { token } */
  function registerPush(session) {
    var token = fcmToken();
    if (!token) return Promise.resolve({ ok: false, error: 'no_fcm_token' });
    var body = JSON.stringify({ token: token });
    return fetch(WORKER + '/ch3/push/register', { method: 'POST', headers: workerHeaders(session), body: body })
      .then(function (r) { return r.json().catch(function () { return { ok: r.ok }; }); })
      .catch(function (e) { return { ok: false, error: 'network' }; });
  }

  /** MainActivity deliverBeeChatPush → BeeChatMessagingService(포그라운드)
   *  v369: 워커 FCM data.type — ch3_message · ch3_friend_request · ch3_friend_accept · ch3_request_accepted · ch3_call — 을
   *  기존 타입(ch3_msg · ch3_note · ch3_accept · ch3_call)으로 맞춘다. 원래 타입은 data.workerType 에 남긴다. */
  var PUSH_TYPE_MAP = {
    ch3_message: 'ch3_msg', ch3_msg: 'ch3_msg',
    ch3_friend_request: 'ch3_note', ch3_note: 'ch3_note',
    ch3_friend_accept: 'ch3_accept', ch3_request_accepted: 'ch3_accept',
    ch3_call: 'ch3_call', ch3_test: 'ch3_test'
  };
  function normPushType(t) { var s = String(t || ''); return PUSH_TYPE_MAP[s] || s; }
  window.jb342OnPush = function (json) {
    var data = (typeof json === 'string') ? safeJson(json, null) : json;
    if (!data) return false;
    try {
      if (data.type === 'token') { emit('token', { token: data.token || '' }); return true; }
      if (data.workerType == null) data.workerType = data.type || '';
      var nt = normPushType(data.type);
      if (nt) data.type = nt;
      emit('push', data);
      if (typeof window.jb342OnPushHook === 'function') { try { window.jb342OnPushHook(data); } catch (e) { } }
      else if (data.type === 'ch3_msg' || data.type === 'ch3_note') {
        // 훅이 없을 때 임시 토스트 (화면 모듈 붙기 전 확인용)
        if (typeof window.jbToast === 'function') window.jbToast('🐝 ' + (data.fromName || 'BeeChat') + ': ' + (data.body || '새 메시지'));
      }
    } catch (e) { }
    return true;
  };

  // ─────────────────────────────────────────────────────────────
  //  4) 로그인 (Firebase Auth — Google · Phone) + ID 토큰
  // ─────────────────────────────────────────────────────────────
  var lastAuth = null;
  function googleClientId() {
    try {
      return window.JB_CH3_GOOGLE_CLIENT_ID || localStorage.getItem('jb_ch3_google_client_id') || '';
    } catch (e) { return window.JB_CH3_GOOGLE_CLIENT_ID || ''; }
  }
  function googleSignIn(clientId) {
    if (!has('beechatGoogleSignIn')) { emit('auth', { kind: 'google', ok: false, error: 'web' }); return false; }
    callStr('beechatGoogleSignIn', '', clientId || googleClientId());
    return true;
  }
  function phoneStart(phone) {
    if (!has('beechatPhoneStart')) { emit('auth', { kind: 'phone_start', ok: false, error: 'web' }); return false; }
    callStr('beechatPhoneStart', '', String(phone || ''));
    return true;
  }
  function phoneVerify(code) {
    if (!has('beechatPhoneVerify')) { emit('auth', { kind: 'phone_verify', ok: false, error: 'web' }); return false; }
    callStr('beechatPhoneVerify', '', String(code || ''));
    return true;
  }
  function idToken(force) {
    if (!has('beechatIdToken')) { emit('auth', { kind: 'token', ok: false, error: 'web' }); return false; }
    try { B().beechatIdToken(!!force); } catch (e) { }
    return true;
  }
  function signOut() {
    try { if (has('beechatSignOut')) B().beechatSignOut(); } catch (e) { }
    lastAuth = null;
    emit('auth', { kind: 'signout', ok: true });
    return true;
  }
  function authState() { return lastAuth; }

  window.jb342AuthResult = function (json) {
    var res = (typeof json === 'string') ? safeJson(json, null) : json;
    if (!res) return false;
    lastAuth = res;
    emit('auth', res);
    try { if (typeof window.jb342OnAuthHook === 'function') window.jb342OnAuthHook(res); } catch (e) { }
    return true;
  };

  // ─────────────────────────────────────────────────────────────
  //  5) 바로가기·알림으로 열기 — MainActivity 가 부른다
  // ─────────────────────────────────────────────────────────────
  function parseQuery(q) {
    var o = {};
    String(q || '').replace(/^\?/, '').split('&').forEach(function (kv) {
      if (!kv) return;
      var i = kv.indexOf('=');
      var k = i < 0 ? kv : kv.slice(0, i), v = i < 0 ? '' : kv.slice(i + 1);
      try { o[decodeURIComponent(k)] = decodeURIComponent(v.replace(/\+/g, ' ')); } catch (e) { o[k] = v; }
    });
    return o;
  }

  function openBeeChat(queryObj) {
    var q = queryObj || {};
    try {
      if (typeof window.jb342OpenBeeChatHook === 'function') {
        var r = window.jb342OpenBeeChatHook(q);
        if (r !== false) return true;
      }
    } catch (e) { }
    // 훅이 없을 때: 알려진 진입 버튼을 찾아 클릭
    var sels = ['#ch3Entry', '#beechatEntry', '[data-ch3-open]', '[data-beechat-open]', '#ch3Fab'];
    for (var i = 0; i < sels.length; i++) {
      try {
        var el = document.querySelector(sels[i]);
        if (el && el.offsetParent !== null) { el.click(); return true; }
      } catch (e) { }
    }
    try { if (location.hash.indexOf('beechat') < 0) location.hash = '#beechat'; } catch (e) { }
    emit('open', q);
    return true;
  }

  window.jb342OpenBeeChatFromShortcut = function (query) {
    var q = parseQuery(query);
    try {
      if (q.open === 'chat') emit('open_chat', q);
      if (q.open === 'call') emit('open_call', q);
    } catch (e) { }
    return openBeeChat(q);
  };

  // ─────────────────────────────────────────────────────────────
  //  6) 공개 API
  // ─────────────────────────────────────────────────────────────
  function on(evt, fn) {
    try { window.addEventListener('jb342:' + evt, function (e) { try { fn(e.detail); } catch (x) { } }); } catch (e) { }
  }

  window.jb342 = {
    version: '343.1',
    hasBridge: function () { return !!B(); },
    pinMessengerShortcut: pinMessengerShortcut,
    notifMode: notifMode,
    setNotifMode: setNotifMode,
    allNotify: allNotify, setAllNotify: setAllNotify,
    testNotification: testNotification,
    notifyInApp: notifyInApp,
    pushTypeMap: PUSH_TYPE_MAP,
    canFullScreen: canFullScreen,
    fcmToken: fcmToken,
    drainPush: drainPush,
    registerPush: registerPush,
    googleClientId: googleClientId,
    googleSignIn: googleSignIn,
    phoneStart: phoneStart,
    phoneVerify: phoneVerify,
    idToken: idToken,
    signOut: signOut,
    authState: authState,
    openBeeChat: openBeeChat,
    openFromShortcut: window.jb342OpenBeeChatFromShortcut,
    on: on
  };
})();
