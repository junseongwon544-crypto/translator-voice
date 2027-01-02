/* =====================================================================
   v379 ⑦ AI 튜터 — 아이콘 항상 표시 + 개인 API 키 접근 규칙 + 고정 팝업 (modules/v379-tutor.js)
     · 아이콘(#v265CallBtn / #v265CallCell · 하단 빠른 실행 · 도구 서랍)은 항상 보인다 (숨기지 않는다).
     · 실행 규칙
         - 개인 API 키(ai_key_gemini | gemini_key_v1) 저장됨 → 누구나 허용
         - 무료(free) + 키 없음 → 바로 차단 + 고정 팝업
         - PRO / 프리미엄 + 키 없음 → 가입·처음 본 날부터 3일(3*86400*1000 ms)까지 허용, 그 뒤엔 차단
           (처음 본 시각은 localStorage jb379_tutor_first_v1 에 저장 — 서버 구독 시작 시각 연동은 추후)
     · 차단 팝업: "개인 API 설정이 필요해요" · [닫기] · [API 연결 바로가기](AI 연결 화면) · 자동 닫힘 없음
     · 사전 경고 배너 없음 · index.html 무증가 · v347-gems v379-loader · 7개 국어
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb379Tutor) return;
  var VERSION = 379;
  var LS_FIRST = 'jb379_tutor_first_v1';
  var TRIAL_MS = 3 * 86400 * 1000;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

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
    needTitle: { ko: '개인 API 설정이 필요해요', en: 'A personal API key is needed', ja: '個人APIの設定が必要です', zh: '需要设置个人 API', th: 'ต้องตั้งค่า API ส่วนตัว', vi: 'Cần cài đặt API cá nhân', es: 'Se necesita configurar tu API personal', ru:'Требуется личный API-ключ.' },
    needDesc: { ko: 'AI 튜터를 쓰려면 개인 Gemini API 키를 연결해 주세요.', en: 'Connect your personal Gemini API key to use the AI tutor.', ja: 'AIチューターを使うには個人のGemini APIキーを接続してください。', zh: '要使用 AI 导师，请连接个人 Gemini API 密钥。', th: 'เชื่อมต่อคีย์ Gemini API ส่วนตัวเพื่อใช้ AI ติวเตอร์', vi: 'Kết nối khóa Gemini API cá nhân để dùng AI gia sư.', es: 'Conecta tu clave de Gemini API personal para usar el tutor de IA.', ru:'Подключите свой личный ключ API Gemini, чтобы использовать наставника по искусственному интеллекту.' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    openApi: { ko: '무료 키 연결하기', en: 'Connect a free key', ja: '無料キーをつなぐ', zh: '连接免费密钥', th: 'เชื่อมคีย์ฟรี', vi: 'Kết nối khóa miễn phí', es: 'Conectar clave gratis', ru:'Подключить бесплатный ключ' }
  };
  function t(k) { var row = T[k] || {}; return String(row[lang()] || row.en || row.ko || k); }
  function byId(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function tier() { try { return String(window.jbGetTier ? window.jbGetTier() : 'free'); } catch (e) { return 'free'; } }
  function hasKey() {
    try {
      if (String(localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1') || '').trim()) return true;
      /* v382: Cloudflare 개인 키(토큰 + Account ID)도 개인 API 키로 본다 */
      if (String(localStorage.getItem('ai_key_cloudflare') || '').trim() && String(localStorage.getItem('ai_cf_account_v1') || '').trim()) return true;
      return false;
    } catch (e) { return false; }
  }
  function firstAt() {
    try { var v = Number(localStorage.getItem(LS_FIRST) || '0'); return isFinite(v) && v > 0 ? v : 0; } catch (e) { return 0; }
  }
  function ensureFirst() {
    var a = firstAt();
    if (!a) { a = Date.now(); try { localStorage.setItem(LS_FIRST, String(a)); } catch (e) { } }
    return a;
  }
  function resetFirst(ms) { try { if (ms) localStorage.setItem(LS_FIRST, String(Number(ms))); else localStorage.removeItem(LS_FIRST); } catch (e) { } return firstAt(); }
  function isProOrPrem() { var tr = tier(); return tr === 'pro' || tr === 'premium'; }
  /* 접근 판정 — allowed() 가 참이면 실행, 거짓이면 고정 팝업 */
  function allowed(nowMs) {
    try {
      if (hasKey()) return true;
      var tr = tier();
      if (tr === 'pro' || tr === 'premium') {
        var a = ensureFirst();
        var n = Number(nowMs) || Date.now();
        return (n - a) < TRIAL_MS;   /* 3일째 되는 순간(>= 3*86400*1000)부터는 개인 API 키 필요 */
      }
      return false;
    } catch (e) { return false; }
  }
  function injectCss() {
    try {
      if (byId('v379TutorCss')) return;
      var st = document.createElement('style'); st.id = 'v379TutorCss';
      st.textContent =
        '#v379TutorModal{position:fixed;inset:0;z-index:100135;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif}' +
        '#v379TutorModal[hidden]{display:none}' +
        '#v379TutorModal .v379ttCard{width:100%;max-width:340px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;color:#111318;padding:20px 18px 16px;box-shadow:0 20px 50px rgba(0,0,0,.28);border:1px solid rgba(17,24,39,.08)}' +
        'html[data-theme="dark"] #v379TutorModal .v379ttCard{background:#20242C;color:#F2F4F8;border-color:rgba(255,255,255,.12)}' +
        '#v379TutorModal .v379ttIco{width:44px;height:44px;border-radius:50%;margin:0 auto 10px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#FFD43B,#F0A500);color:#2B2110}' +
        '#v379TutorModal .v379ttIco svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}' +
        '#v379TutorModal .v379ttTitle{margin:0 0 6px;text-align:center;font-size:17px;font-weight:900;line-height:1.3;letter-spacing:-.2px}' +
        '#v379TutorModal .v379ttDesc{margin:0 0 16px;text-align:center;font-size:13px;font-weight:700;line-height:1.45;color:#5A6272}' +
        'html[data-theme="dark"] #v379TutorModal .v379ttDesc{color:#B9C0CC}' +
        '#v379TutorModal .v379ttBtns{display:flex;gap:8px}' +
        '#v379TutorModal button{flex:1 1 0;min-height:46px;border-radius:14px;border:1px solid rgba(17,24,39,.12);background:#F6F7F9;color:#111318;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #v379TutorModal button{background:#2B313C;color:#F2F4F8;border-color:rgba(255,255,255,.14)}' +
        '#v379TutorModal button.pri{background:linear-gradient(135deg,#FFD43B,#F0A500);border-color:#E09600;color:#2B2110}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  var ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><path d="M12 3a4 4 0 0 1 4 4v1a4 4 0 0 1 0 8v1a4 4 0 0 1-8 0v-1a4 4 0 0 1 0-8V7a4 4 0 0 1 4-4z"/><path d="M12 8v8"/></svg>';
  function showModal() {
    try {
      injectCss();
      var m = byId('v379TutorModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v379TutorModal'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
        m.innerHTML = '<div class="v379ttCard"><div class="v379ttIco">' + ICON + '</div><b class="v379ttTitle"></b><p class="v379ttDesc"></p>' +
          '<div class="v379ttBtns"><button type="button" class="v379ttClose"></button><button type="button" class="pri v379ttApi"></button></div></div>';
        document.body.appendChild(m);
        m.querySelector('.v379ttClose').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeModal(); });
        m.querySelector('.v379ttApi').addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          closeModal();
          try { if (typeof window.aiConnectOpen === 'function') { window.aiConnectOpen(false); return; } } catch (e1) { }
          try { var r = byId('aiConnectRow'); if (r && r.click) { r.click(); return; } } catch (e2) { }
          try { if (typeof window.ai238SetMode === 'function') window.ai238SetMode('key'); } catch (e3) { }
          try { var btn = byId('aiConnectBtn'); if (btn && btn.click) btn.click(); } catch (e4) { }
        });
      }
      m.querySelector('.v379ttTitle').textContent = t('needTitle');
      m.querySelector('.v379ttDesc').textContent = t('needDesc');
      m.querySelector('.v379ttClose').textContent = t('close');
      m.querySelector('.v379ttApi').textContent = t('openApi');
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeModal() { try { var m = byId('v379TutorModal'); if (m) m.hidden = true; } catch (e) { } return true; }
  function modalOpen() { var m = byId('v379TutorModal'); return !!(m && !m.hidden); }

  function blockAndPopup() {
    showModal();
    try { if (window.jb379Haptic) window.jb379Haptic('tap'); } catch (e0) { }
    return false;
  }
  /* 어느 경로로 들어와도(버튼 · 빠른 실행 · 도구 서랍 · 직접 호출) 접근 규칙을 먼저 본다 */
  function guard() {
    if (allowed()) return true;
    blockAndPopup();
    return false;
  }
  function sync() {
    try {
      var ok = allowed();
      window.JB_TUTOR_ENABLED = ok;
      var ids = ['v265CallCell', 'v265CallBtn'];
      for (var i = 0; i < ids.length; i++) { var n = byId(ids[i]); if (n && n.style && n.style.display === 'none') n.style.display = ''; }
      if (!ok && modalOpen()) { /* 팝업은 사용자가 닫을 때까지 그대로 */ }
      return ok;
    } catch (e) { return false; }
  }
  function wrapCallOpen() {
    try {
      var J = window.jb265;
      if (!J || typeof J.callOpen !== 'function' || J.callOpen.__v379) return false;
      var orig = J.callOpen;
      var w = function () {
        if (!guard()) return false;
        sync();
        return orig.apply(this, arguments);
      };
      w.__v379 = true; w.__orig = orig;
      J.callOpen = w;
      return true;
    } catch (e) { return false; }
  }
  function closestId(tg, sel) {
    try { return tg && tg.closest ? tg.closest(sel) : null; } catch (e) { return null; }
  }
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target;
      var hit = closestId(tg, '#v265CallBtn, #v265CallCell, [data-v269-run="call"], [data-v234-run="call"]');
      if (!hit) return;
      if (allowed()) { sync(); return; }
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      try { ev.stopImmediatePropagation(); } catch (e2) { }
      blockAndPopup();
    } catch (e) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { if (typeof document !== 'undefined' && document.addEventListener) document.addEventListener('click', onDocClickCapture, true); } catch (e1) { }
    try { wrapCallOpen(); } catch (e2) { }
    try { sync(); } catch (e3) { }
    try { setInterval(function () { try { wrapCallOpen(); sync(); } catch (e) { } }, 500); } catch (e4) { }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb379Tutor = {
        version: VERSION, T: T, t: t, LS_FIRST: LS_FIRST, TRIAL_MS: TRIAL_MS,
        hasKey: hasKey, allowed: allowed, guard: guard, sync: sync, firstAt: firstAt, ensureFirst: ensureFirst, resetFirst: resetFirst,
        showModal: showModal, closeModal: closeModal, modalOpen: modalOpen,
        trialRemainMs: function (nowMs) { var a = ensureFirst(); return Math.max(0, TRIAL_MS - ((Number(nowMs) || Date.now()) - a)); }
      };
    }
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eW) { }
})();
