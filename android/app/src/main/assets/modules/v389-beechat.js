/* =====================================================================
   v389 66번 — BeeChat · 친구 · 명함 · QR 보강 (modules/v389-beechat.js)
   ---------------------------------------------------------------------
   66-15  친구 탭 상단 ↻ 수동 새로고침 버튼 + 이름 변경/명함 요청 직후 자동 동기화 보조
   66-16  명함 지갑 [친구 추가] 즉시 노출 — paintWallet 래핑 + #v373WalletList MutationObserver
   66-17  내 명함 탭에도 [↑ 밀어 보내기] 버튼 (기존 jb347Ch3.airPush('card') 공유)
   66-18  QR 탭 ? 도움말 동작 보강 — #v376AirHelp 없는 경우 직접 안내 모달
   추가확정4  QR 탭 밀어 보내기 수신 → 「OOO님의 친구 QR이 도착했어요 — 친구 추가할까요?」 [취소]/[친구 추가]
   66-14  주변 친구 찾기 — 상태·재시도 보강은 v370-profile.js 에서, 여기서는 안내만 보조
   · index.html 무증가 — v347-gems v389-loader 가 불러온다.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb389Beechat) return;
  var VERSION = 389;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function M() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = M(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function toast(msg) {
    try { var m = M(); if (m && m.toast) { m.toast(msg); return; } } catch (e0) { }
    try { if (window.v215Toast) { window.v215Toast(msg); return; } } catch (e1) { }
    try { var te = el('ch3Toast'); if (te) { te.textContent = String(msg); te.classList.add('show'); } } catch (e2) { }
  }
  function hap(k) { try { if (window.jb374Haptic) window.jb374Haptic(k || 'tap'); } catch (e) { } }

  function injectCss() {
    try {
      if (el('v389BeeCss')) return;
      var st = document.createElement('style'); st.id = 'v389BeeCss';
      st.textContent =
        '.v389FrBar{display:flex;justify-content:flex-end;margin:0 0 6px}' +
        '#v389FriendsRefresh{min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-surface,#fff);color:var(--v-sub,#474E5C);font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #v389FriendsRefresh{background:#242933;color:#BAC2CF;border-color:#3B4354}' +
        '#v389FriendsRefresh:active{transform:scale(.96)}' +
        /* 내 명함 탭 밀어 보내기 */
        '#v389CardPushWrap{display:flex;gap:6px;align-items:center;margin:6px 0 2px}' +
        '#v389CardPushBtn{flex:1 1 auto;min-height:40px;border-radius:12px;border:1.5px solid #B58A00;background:#FFD43B;color:#2B1D00;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v389CardPushBtn:active{transform:scale(.97)}' +
        '#v363PaneCard[data-v373-sub="wallet"] #v389CardPushWrap{display:none !important}' +
        /* QR 도착 팝업 */
        '#v389QrArrive{position:fixed;inset:0;z-index:195000;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(8,10,16,.62);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v389QrArrive[hidden]{display:none !important}' +
        '.v389QaCard{width:min(360px,100%);border-radius:20px;background:#fff;color:#111318;padding:18px 16px 14px;box-shadow:0 22px 60px rgba(0,0,0,.45);box-sizing:border-box;text-align:center}' +
        'html[data-theme="dark"] .v389QaCard{background:#1B1F28;color:#F2F4F8}' +
        '.v389QaBadge{display:inline-flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:18px;background:linear-gradient(135deg,#FFD43B,#F5B301);color:#2B1D00;font-size:26px;font-weight:900;margin:0 0 10px}' +
        '.v389QaCard b{display:block;font-size:16px;font-weight:900;line-height:1.35;margin:0 0 6px;word-break:keep-all}' +
        '.v389QaCard p{margin:0 0 14px;font-size:13px;font-weight:800;color:#475569;line-height:1.4;word-break:keep-all}' +
        'html[data-theme="dark"] .v389QaCard p{color:#BAC2CF}' +
        '.v389QaBtns{display:flex;gap:8px}' +
        '.v389QaBtns button{flex:1 1 0;min-height:46px;border-radius:13px;border:1.5px solid rgba(128,128,128,.45);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v389QaBtns button.add{background:linear-gradient(135deg,#FFD43B,#F59E0B);border-color:#171200;color:#2B1D00}' +
        '.v389QaNote{margin:10px 0 0;font-size:10.5px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v389QaNote{color:#8C95A6}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     66-15 친구 탭 수동 새로고침 버튼
     ===================================================================== */
  function ensureFriendsRefresh() {
    try {
      var st = ch3State();
      if (!st || !st.open || st.view !== 'tabs' || st.tab !== 'friends' || st.sheet) return;
      var main = el('ch3Main'); if (!main) return;
      if (el('v389FriendsRefresh')) return;
      var bar = document.createElement('div'); bar.className = 'v389FrBar'; bar.id = 'v389FrBar';
      bar.innerHTML = '<button type="button" id="v389FriendsRefresh" aria-label="친구 목록 새로고침">↻ 친구 새로고침</button>';
      main.insertBefore(bar, main.firstChild);
    } catch (e) { }
  }
  function friendsRefreshClick(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('#v389FriendsRefresh') : null;
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      hap('tap');
      var m = M();
      if (m && m.v389 && typeof m.v389.syncFriendsNow === 'function') {
        Promise.resolve(m.v389.syncFriendsNow({ force: true })).then(function () {
          try { toast('친구 목록을 새로고침했어요'); } catch (e0) { }
        }, function () { try { toast('친구 목록을 새로고침하지 못했어요'); } catch (e1) { } });
      }
    } catch (e) { }
  }

  /* =====================================================================
     66-16 명함 지갑 [친구 추가] 즉시 노출
     ===================================================================== */
  var walBusy = false;
  function fastEnsureWallet() {
    if (walBusy) return;
    walBusy = true;
    try { if (window.jb387Fixes && typeof window.jb387Fixes.ensureWalletAdd === 'function') window.jb387Fixes.ensureWalletAdd(); } catch (e) { }
    walBusy = false;
  }
  function hookWallet() {
    try {
      var c = window.jb373Card;
      if (c && typeof c.paintWallet === 'function' && !c.paintWallet.__v389) {
        var orig = c.paintWallet;
        var w = function () {
          var r = orig.apply(this, arguments);
          try { fastEnsureWallet(); setTimeout(fastEnsureWallet, 0); } catch (e0) { }
          return r;
        };
        w.__v389 = true; c.paintWallet = w;
      }
      var list = el('v373WalletList');
      if (list && !list.__v389mo) {
        list.__v389mo = true;
        try {
          var mo = new MutationObserver(function () { try { setTimeout(fastEnsureWallet, 0); } catch (e1) { } });
          mo.observe(list, { childList: true, subtree: true });
        } catch (e2) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     66-17 내 명함 탭 [↑ 밀어 보내기]
     ===================================================================== */
  function ensureCardPush() {
    try {
      var pane = el('v363PaneCard'); if (!pane) return;
      if (el('v389CardPushWrap')) return;
      var wrap = document.createElement('div'); wrap.id = 'v389CardPushWrap';
      wrap.innerHTML = '<button type="button" id="v389CardPushBtn" data-v389b="cardpush">↑ 밀어 보내기</button>';
      var edit = el('v363CardEdit');
      if (edit && edit.parentNode === pane) pane.insertBefore(wrap, edit);
      else pane.appendChild(wrap);
    } catch (e) { }
  }
  function cardPushClick(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('#v389CardPushBtn') : null;
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      hap('tap');
      if (window.jb347Ch3 && typeof window.jb347Ch3.airPush === 'function') window.jb347Ch3.airPush('card');
    } catch (e) { }
  }

  /* =====================================================================
     66-18 QR 탭 ? 도움말 — 버튼이 있는데 모달이 안 열리면 직접 안내
     ===================================================================== */
  function airHelpClick(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v376-airhelp]') : null;
      if (!b) return;
      var kind = b.getAttribute('data-v376-airhelp') || 'push';
      /* v376 기본 핸들러가 먼저 열면 그대로 둔다 */
      if (window.jb376Qr && typeof window.jb376Qr.openHelp === 'function') {
        window.jb376Qr.openHelp(kind);
        ev.preventDefault(); ev.stopPropagation();
      }
    } catch (e) { }
  }

  /* =====================================================================
     추가확정4 — QR 탭 밀어 보내기 수신 팝업
     ===================================================================== */
  var QR = { card: null, top: null };
  function ensureQrArrive() {
    var m = el('v389QrArrive');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v389QrArrive'; m.hidden = true; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v389QaCard"><span class="v389QaBadge" aria-hidden="true">▦</span><b id="v389QaTtl"></b><p id="v389QaSub"></p>' +
      '<div class="v389QaBtns"><button type="button" id="v389QaCancel" data-v389b="qrcancel">취소</button>' +
      '<button type="button" class="add" id="v389QaAdd" data-v389b="qradd">친구 추가</button></div>' +
      '<p class="v389QaNote" id="v389QaNote">받은 명함은 명함 지갑에도 저장돼요</p></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeQrArrive(); } catch (e0) { } }, false);
    return m;
  }
  function qrArriveSaveWallet(card) {
    try {
      var c = window.jb373Card;
      if (!c || typeof c.walletAdd !== 'function') return false;
      var contacts = card.contacts || [];
      var phone = card.phone || (contacts.filter(function (x) { return x && x.type === 'phone'; }).map(function (x) { return x.value; })[0]) || '';
      var email = card.email || (contacts.filter(function (x) { return x && x.type === 'email'; }).map(function (x) { return x.value; })[0]) || '';
      c.walletAdd({ name: card.name || card.nickname || '', company: card.company || '', title: card.title || '', tagline: card.tagline || '', phone: phone, email: email, handle: card.handle || '', userId: card.userId || '', country: card.country || '', theme: card.theme || null, source: 'airdrop' });
      if (typeof c.paintWallet === 'function') { try { c.paintWallet(); } catch (e0) { } }
      fastEnsureWallet();
      return true;
    } catch (e) { return false; }
  }
  function qrArriveShow(card, top) {
    try {
      if (!card) return false;
      var m = ensureQrArrive();
      QR.card = card; QR.top = top || {};
      var nm = card.name || card.nickname || '상대';
      var ttl = el('v389QaTtl'), sub = el('v389QaSub');
      if (ttl) ttl.textContent = nm + '님의 친구 QR이 도착했어요';
      if (sub) sub.textContent = '친구 추가할까요?';
      var note = el('v389QaNote'); var uid = String(card.userId || (top && top.userId) || '');
      if (note) note.textContent = uid ? '친구 추가를 누르면 바로 친구 요청을 보내요 · 명함 지갑에도 저장돼요' : '명함 지갑에 저장했어요 · 친구 추가는 상대 BeeChat ID로 할 수 있어요';
      m.hidden = false;
      hap('long');
      qrArriveSaveWallet(card);
      return true;
    } catch (e) { return false; }
  }
  function closeQrArrive() {
    var m = el('v389QrArrive'); if (m) m.hidden = true; QR.card = null; QR.top = null;
    try { if (window.jb373Card && typeof window.jb373Card._slide === 'function') window.jb373Card._slide().shown = false; } catch (e0) { }
    try { window.__v373LastPull = null; var stt = el('v347AirStatus'); if (stt && stt.getAttribute('data-v347-air-state') === 'got') stt.setAttribute('data-v347-air-state', 'done'); } catch (e1) { }
    return true;
  }
  function qrArriveAdd(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('#v389QaAdd') : null;
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      var card = QR.card || {}; var top = QR.top || {};
      var uid = String(card.userId || top.userId || '');
      var handle = String(card.handle || top.handle || '').replace(/^@/, '');
      if (!uid && !handle) { toast('이 명함에는 BeeChat ID가 없어요'); closeQrArrive(); return; }
      function sent(ok, reason) {
        if (ok) toast('친구 요청을 보냈어요');
        else if (reason === 'already_friends') toast('이미 친구예요');
        else if (reason === 'already_requested') toast('이미 친구 요청을 보냈어요');
        else toast('친구 요청을 보내지 못했어요');
        try { fastEnsureWallet(); } catch (e0) { }
        closeQrArrive();
      }
      if (window.jb361Ch3 && typeof window.jb361Ch3.requestFriend === 'function' && (uid || handle)) {
        var doReq = function (u) { window.jb361Ch3.requestFriend(u, sent); };
        if (uid) { doReq(uid); return; }
        /* handle 만 있을 때: 서버 검색으로 uid 찾기 */
        if (window.jb361Ch3.doSearch) {
          window.jb361Ch3.doSearch(handle);
          var n = 0;
          var tm = setInterval(function () {
            n++;
            var S = null; try { S = window.jb361Ch3._search ? window.jb361Ch3._search() : null; } catch (eS) { }
            if (S && S.done) {
              clearInterval(tm);
              var arr = S.items || [], hit = null;
              for (var i = 0; i < arr.length; i++) if (String(arr[i].handle || '').toLowerCase() === handle.toLowerCase()) { hit = arr[i]; break; }
              if (!hit && arr.length) hit = arr[0];
              if (hit && hit.userId) doReq(String(hit.userId)); else { toast('이 명함의 BeeChat ID를 찾지 못했어요'); closeQrArrive(); }
            } else if (n > 30) { clearInterval(tm); toast('이 명함의 BeeChat ID를 찾지 못했어요'); closeQrArrive(); }
          }, 200);
          return;
        }
      }
      toast('친구 요청을 보내지 못했어요'); closeQrArrive();
    } catch (e) { }
  }
  function qrArriveCancel(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('#v389QaCancel') : null;
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      closeQrArrive();
    } catch (e) { }
  }

  /* =====================================================================
     이벤트 · tick
     ===================================================================== */
  function inject() {
    try { ensureCardPush(); } catch (e0) { }
    try { ensureFriendsRefresh(); } catch (e1) { }
    try { hookWallet(); } catch (e2) { }
  }
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    /* v390 ⚡ BeeChat 이 닫혀 있으면 주입할 대상이 없다 — 열려 있을 때만 점검 (320ms → 600ms) */
    var st0 = ch3State();
    if (!st0 || !st0.open) return;
    try { inject(); } catch (e0) { }
    try {
      /* 지갑이 보이는 순간에도 즉시 [친구 추가] 주입 */
      var wal = el('v373WalletSec');
      if (wal && !wal.hidden) fastEnsureWallet();
    } catch (e1) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', friendsRefreshClick, true); } catch (e1) { }
    try { document.addEventListener('click', cardPushClick, true); } catch (e2) { }
    try { document.addEventListener('click', qrArriveAdd, true); } catch (e3) { }
    try { document.addEventListener('click', qrArriveCancel, true); } catch (e4) { }
    try { document.addEventListener('click', airHelpClick, false); } catch (e5) { }
    try { inject(); } catch (e6) { }
    try { setTimeout(inject, 300); setTimeout(inject, 1000); setTimeout(inject, 2500); } catch (e7) { }
    try { if (!tick.__iv) tick.__iv = setInterval(tick, 600); } catch (e8) { }
  }

  window.jb389QrArrive = { version: VERSION, show: qrArriveShow, close: closeQrArrive, state: function () { return QR; } };
  window.jb389Beechat = {
    version: VERSION, ensureFriendsRefresh: ensureFriendsRefresh, ensureCardPush: ensureCardPush,
    fastEnsureWallet: fastEnsureWallet, hookWallet: hookWallet, tick: tick
  };
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
