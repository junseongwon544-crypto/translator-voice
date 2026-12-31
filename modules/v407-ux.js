/* =====================================================================
   v407 UX — ① 오너 모드 시작 PIN 화면 [PIN 발급 · 오너 시작] (제휴 화이트리스트 자동 개통)
               ② 즉시 회원 탈퇴 API 연결 (DELETE /ch3/auth/account → 로컬 세션 정리 → 로그아웃 완료)
               ③ 포스 작업 표시줄 표시 중 HoneyWay 창의 중복 [내 가게 관리] · [예약 현황] 숨김
   ---------------------------------------------------------------------
   · ① 오너 모드 PIN 화면(#v381OwnerPinGo 옆)에 [PIN 발급 · 오너 시작] 버튼 추가
        POST /owner/request-pin {Authorization: Bearer sess_…}
        · 화이트리스트 계정 → { ok:true, approved:true, auto:true, owner:true, isOwner:true, ownerFlag:true }
             → 서버 owner:flag:<acctId> 영구 기록 완료 → jb381.owner.open() 이 /owner/me 로 오너 홈(또는 [+ 가게 추가])을 바로 연다
        · 미등록 계정 → { ok:true, approved:false, pending:true } → "승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요"
        · 요청 본문 이메일 없음(세션 계정으로만 서버가 판정)
   · ② window.jb397WithdrawApi(cb) — v397 회원 탈퇴 2단계 확인의 [탈퇴 요청 보내기] 가 이 훅을 호출한다
        DELETE <worker>/ch3/auth/account → { ok:true, deleted:true }
        → 로컬 세션(localStorage.jb_ch3_session* · window.JB_CH3_SESSION · jb342 signOut) 정리 → cb(true) → v397 이 "탈퇴가 완료됐어요" 안내
        → 실패/세션 없음 → cb(false) → v397 이 기존 메일 안내 폴백을 보여 준다
   · ③ html.v402DockOn #v396OwnerFab{display:none} — 하단 작업 표시줄(오너/포스 모드)이 떠 있을 때만
        HoneyWay 홈의 중복 [내 가게 관리] · [예약 현황] 2버튼을 숨긴다(도크 없는 일반 화면은 기존 그대로)
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems v402-loader 가 v406-ux.js 다음에 불러온다.
   · 신규 API: window.jb407Ux
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb407Ux) return;

  var VERSION = 407;
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var S = { busy: false, lastResult: null, lastAt: 0, pinBtnShown: 0, withdrawBusy: false };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function apiBase() {
    try { if (window.jb381 && window.jb381.API_BASE) return String(window.jb381.API_BASE).replace(/\/+$/, ''); } catch (e0) { }
    try { if (window.jb381 && window.jb381.WORKER_ROOT) return String(window.jb381.WORKER_ROOT).replace(/\/+$/, ''); } catch (e1) { }
    return WORKER;
  }
  function sessionToken() {
    var t = '';
    try { if (window.jb367Auth && typeof window.jb367Auth.session === 'function') t = String(window.jb367Auth.session() || ''); } catch (e0) { }
    if (!t) { try { t = String(window.JB_CH3_SESSION || ''); } catch (e1) { } }
    if (!t) { try { t = String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e2) { } }
    return t;
  }
  function appToken() {
    try { if (window.JB_APP_TOKEN) return String(window.JB_APP_TOKEN); } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.appToken === 'function') return String(window.AndroidBridge.appToken() || ''); } catch (e1) { }
    return '';
  }
  function authHeaders() {
    var h = { 'Accept': 'application/json', 'Content-Type': 'application/json' };
    var tk = sessionToken(); if (tk) h['Authorization'] = 'Bearer ' + tk;
    var at = appToken(); if (at) h['X-JB-App-Token'] = at;
    return h;
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }

  /* =====================================================================
     CSS — ③ 중복 버튼 숨김 · ① PIN 자동 개통 버튼
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v407Css')) return;
      var st = document.createElement('style'); st.id = 'v407Css';
      st.textContent =
        /* ③ 하단 작업 표시줄(오너/포스 모드)이 떠 있을 때만 HoneyWay 홈의 중복 2버튼 숨김 */
        'html.v402DockOn #v396OwnerFab{display:none !important}' +
        /* ① PIN 화면 [PIN 발급 · 오너 시작] — 한 줄 라벨 · 깔끔한 보조 버튼 */
        '.v407PinAutoBtn{display:block;width:100%;min-height:48px;margin-top:9px;padding:0 14px;border-radius:14px;border:1.5px solid #F59E0B;background:#fff;color:#7C2D12;font-family:inherit;font-size:15px;font-weight:900;letter-spacing:-.2px;line-height:1.15;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v407PinAutoBtn{background:#1C2028;border-color:#FBBF24;color:#FDE68A}' +
        '.v407PinAutoBtn:disabled{opacity:.6;cursor:default}' +
        '.v407PinAutoHint{margin-top:8px;min-height:18px;font-size:13px;font-weight:800;line-height:1.4;text-align:center;color:#0F766E}' +
        '.v407PinAutoHint.err{color:#B91C1C}' +
        'html[data-theme="dark"] .v407PinAutoHint{color:#5EEAD4}' +
        'html[data-theme="dark"] .v407PinAutoHint.err{color:#FCA5A5}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① 오너 모드 시작 PIN 화면 — [PIN 발급 · 오너 시작]
     ===================================================================== */
  function setHint(text, isErr) {
    var h = el('v407PinAutoHint'); if (!h) return;
    h.textContent = String(text || '');
    h.className = 'v407PinAutoHint' + (isErr ? ' err' : '');
  }
  function ensurePinAutoBtn() {
    try {
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      var go = el('v381OwnerPinGo'); if (!go || !go.parentNode) return;   /* PIN 화면이 아닐 때 */
      if (el('v407PinAutoBtn')) return;
      var btn = document.createElement('button');
      btn.type = 'button'; btn.id = 'v407PinAutoBtn'; btn.className = 'v381BtnPri v407PinAutoBtn';
      btn.textContent = 'PIN 발급 · 오너 시작';
      btn.setAttribute('aria-label', 'PIN 발급 · 오너 시작 (제휴 화이트리스트 자동 개통)');
      if (go.nextSibling) go.parentNode.insertBefore(btn, go.nextSibling); else go.parentNode.appendChild(btn);
      var hint = document.createElement('div');
      hint.id = 'v407PinAutoHint'; hint.className = 'v407PinAutoHint'; hint.setAttribute('role', 'status');
      if (btn.nextSibling) btn.parentNode.insertBefore(hint, btn.nextSibling); else btn.parentNode.appendChild(hint);
      S.pinBtnShown = Date.now();
    } catch (e) { }
  }
  function pinAutoRequest() {
    if (S.busy) return;
    var btn = el('v407PinAutoBtn');
    var tok = sessionToken();
    if (!tok || typeof fetch !== 'function') { setHint('BeeChat 로그인이 필요해요', true); try { toast('BeeChat 로그인이 필요해요'); } catch (e0) { } return; }
    S.busy = true;
    if (btn) { btn.disabled = true; btn.textContent = '오너 자격 확인 중…'; }
    setHint('', false);
    fetch(apiBase() + '/owner/request-pin', { method: 'POST', headers: authHeaders(), body: '{}' }).then(function (res) {
      return res.text().then(function (tx) {
        var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e1) { j = null; }
        return { status: (res && res.status) || 0, ok: !!(res && res.status >= 200 && res.status < 300), json: j || {} };
      }, function () { return { status: (res && res.status) || 0, ok: false, json: {} }; });
    }).then(function (r) {
      S.busy = false;
      var j = r.json || {};
      if (r.ok && j.ok && (j.approved === true || j.auto === true || j.owner === true || j.isOwner === true)) {
        S.lastResult = { approved: true, auto: j.auto === true, isOwner: j.isOwner === true, pending: false, at: Date.now() };
        setHint('화이트리스트 확인됐어요 · 오너 모드로 여는 중…', false);
        if (btn) { btn.textContent = '오너 모드로 여는 중…'; }
        /* 서버에 owner:flag:<acctId> 기록 완료 → jb381.owner.open() 이 /owner/me 로 바로 오너 홈(또는 [+ 가게 추가])을 연다 */
        try { var j381 = J381(); if (j381 && j381.owner && typeof j381.owner.open === 'function') j381.owner.open(); } catch (eO) { }
        try { setTimeout(function () { try { if (window.jb406Ux && typeof jb406Ux.decorate === 'function') jb406Ux.decorate(); } catch (eD) { } }, 350); } catch (eD0) { }
        return;
      }
      if (r.ok && j.ok && j.pending === true) {
        if (btn) { btn.disabled = false; btn.textContent = 'PIN 발급 · 오너 시작'; }
        S.lastResult = { approved: false, auto: false, pending: true, at: Date.now() };
        setHint('승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요', false);
        try { toast('승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요'); } catch (eT) { }
        return;
      }
      if (btn) { btn.disabled = false; btn.textContent = 'PIN 발급 · 오너 시작'; }
      var msg = '지금은 요청을 보낼 수 없어요 · 잠시 후 다시 시도해 주세요';
      if (r.status === 401) msg = 'BeeChat 로그인이 필요해요';
      else if (r.status === 429) msg = '잠시 후 다시 시도해 주세요';
      else if (r.status === 403) msg = '이 계정은 사용할 수 없어요';
      else if (j.message) msg = String(j.message);
      S.lastResult = { approved: false, pending: false, error: String(j.error || ('http_' + r.status)), at: Date.now() };
      setHint(msg, true);
      try { toast(msg); } catch (eT2) { }
    }, function () {
      S.busy = false;
      if (btn) { btn.disabled = false; btn.textContent = 'PIN 발급 · 오너 시작'; }
      S.lastResult = { approved: false, pending: false, error: 'network', at: Date.now() };
      setHint('인터넷 연결을 확인해 주세요', true);
    });
  }

  /* =====================================================================
     ② 즉시 회원 탈퇴 — window.jb397WithdrawApi(cb)
     ===================================================================== */
  function clearLocalSession() {
    try { if (window.jb367Auth && typeof window.jb367Auth.clearSession === 'function') jb367Auth.clearSession('logout'); } catch (e0) { }
    try { window.JB_CH3_SESSION = ''; } catch (e1) { }
    try {
      localStorage.removeItem('jb_ch3_session'); localStorage.removeItem('jb_ch3_session_v1');
      localStorage.removeItem('jb_ch3_session_at'); localStorage.removeItem('jb_ch3_session_email');
      localStorage.removeItem('jb367_auth_expired');
    } catch (e2) { }
    try { if (window.jb342 && typeof jb342.signOut === 'function') jb342.signOut(); } catch (e3) { }
    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.reload === 'function') JB_CH3_MESSENGER.reload(); } catch (e4) { }
  }
  function withdrawApi(cb) {
    var call = cb; if (typeof call !== 'function') call = function () { };
    var tok = sessionToken();
    if (!tok || typeof fetch !== 'function') { try { call(false); } catch (e0) { } return; }
    if (S.withdrawBusy) { try { call(false); } catch (e0b) { } return; }
    S.withdrawBusy = true;
    var done = false;
    function fin(ok) { if (done) return; done = true; S.withdrawBusy = false; try { call(!!ok); } catch (e1) { } }
    try {
      fetch(apiBase() + '/ch3/auth/account', { method: 'DELETE', headers: authHeaders() }).then(function (res) {
        return res.text().then(function (tx) {
          var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e2) { j = null; }
          var ok = !!(res && res.status >= 200 && res.status < 300 && j && j.ok === true && j.deleted === true);
          S.lastWithdraw = { ok: ok, status: (res && res.status) || 0, at: Date.now() };
          if (ok) clearLocalSession();
          fin(ok);
        }, function () { S.lastWithdraw = { ok: false, status: (res && res.status) || 0, error: 'read', at: Date.now() }; fin(false); });
      }, function () { S.lastWithdraw = { ok: false, status: 0, error: 'network', at: Date.now() }; fin(false); });
    } catch (e3) { S.withdrawBusy = false; try { call(false); } catch (e4) { } }
  }
  try { window.jb397WithdrawApi = withdrawApi; } catch (eW) { }

  /* =====================================================================
     클릭 · 주기 점검
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b = tg.closest('#v407PinAutoBtn');
      if (b) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } pinAutoRequest(); return; }
    } catch (e) { }
  }
  function tick() { try { if (document.hidden) return; } catch (eH407) { } try { ensurePinAutoBtn(); } catch (e) { } }   /* v418 ⑥ 유휴 가드 */

  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e1) { }
    try { setInterval(tick, 320); } catch (e2) { }
    try { setTimeout(tick, 600); } catch (e3) { }
  }

  window.jb407Ux = {
    version: VERSION, WORKER: WORKER,
    state: function () { return S; },
    injectCss: injectCss, ensurePinAutoBtn: ensurePinAutoBtn, pinAutoRequest: pinAutoRequest,
    withdrawApi: withdrawApi, clearLocalSession: clearLocalSession,
    apiBase: apiBase
  };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
