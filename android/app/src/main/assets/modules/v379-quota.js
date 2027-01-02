/* =====================================================================
   v379 ⑥ 핸즈프리 · 이어폰 연간 시간 한도 + 충전 티켓 (modules/v379-quota.js)
     · PRO 19,900원/년 → 연간 36시간 기본 포함
     · 프리미엄 28,000원/년 → 연간 60시간 기본 포함 (+ AI 통화 2시간 티켓 별도)
     · 충전 티켓 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원
     · 연간 시간을 다 쓰면 핸즈프리(핸즈프리·이어폰)를 잠그고 '충전 티켓' 팝업을 띄운다 —
       조용히 0원 내장 STT 로 바꾸지 않는다.
     · 사용 시간은 핸즈프리/자동대화(대기 paused 제외) 동안 흐른 밀리초로 이 기기에서 집계(localStorage jb379_usage_v1).
       실제 과금·잔여 시간의 기준은 서버(워커) — 이 파일은 잠금·안내·로컬 한도 표시용.
     · index.html 무증가 · v347-gems v379-loader · 7개 국어 · 이모지 최소.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb379Quota) return;
  var VERSION = 379;
  var LS_USAGE = 'jb379_usage_v1';
  var PRO_HOURS = 36, PREM_HOURS = 60;
  var PRO_ANNUAL_MS = PRO_HOURS * 3600 * 1000;
  var PREM_ANNUAL_MS = PREM_HOURS * 3600 * 1000;
  var TICKET_MIN = 30, TICKET_PRICE = 1000, TICKET_MIN2 = 60, TICKET_PRICE2 = 1900;
  var TICKET_SALE_PRICE = 500, TICKET_SALE_PRICE2 = 950;   /* v379 최종: 오픈 50% 행사가 */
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
    quotaTitle: { ko: '연간 사용 시간을 다 썼어요', en: 'You have used up your yearly hours', ja: '年間の利用時間を使い切りました', zh: '已用完今年的使用时间', th: 'ใช้เวลาในปีนี้ครบแล้ว', vi: 'Bạn đã dùng hết số giờ trong năm', es: 'Has agotado las horas del año', ru:'Вы израсходовали свои годовые часы' },
    quotaDesc: { ko: '충전 티켓으로 이어서 사용하세요 · 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원', en: 'Continue with a recharge ticket · 30 min reg. ₩1,000 → 50% off ₩500 / 60 min reg. ₩1,900 → 50% off ₩950', ja: 'チャージ券で続けて使えます · 30分 定価1,000ウォン → オープン50%オフ 500ウォン / 60分 定価1,900ウォン → オープン50%オフ 950ウォン', zh: '用充值券继续使用 · 30 分钟 原价 1,000 韩元 → 开业 5 折 500 韩元 / 60 分钟 原价 1,900 韩元 → 开业 5 折 950 韩元', th: 'ใช้ตั๋วเติมเวลาใช้ต่อได้ · 30 นาที ราคาปกติ 1,000 วอน → โปรเปิดตัว 50% 500 วอน / 60 นาที ราคาปกติ 1,900 วอน → โปรเปิดตัว 50% 950 วอน', vi: 'Dùng vé nạp thêm để tiếp tục · 30 phút giá gốc 1.000 won → giảm 50% khai trương 500 won / 60 phút giá gốc 1.900 won → giảm 50% khai trương 950 won', es: 'Continúa con un bono de recarga · 30 min precio normal 1.000 wones → 50 % dscto. apertura 500 wones / 60 min precio normal 1.900 wones → 50 % dscto. apertura 950 wones', ru:'Продолжить с билетом пополнения счета · 30 мин. 1000 ₩ → скидка 50% 500 ₩ / 60 мин зарег. 1900 ₩ → скидка 50% 950 ₩' },
    quotaEvent: { ko: '오픈 50% 행사가 적용 중', en: '50% off opening event applies', ja: 'オープン50%オフ実施中', zh: '开业 5 折活动中', th: 'โปรเปิดตัวลด 50% กำลังดำเนินอยู่', vi: 'Đang áp dụng giảm 50% khai trương', es: 'Descuento 50 % por apertura vigente', ru:'Действует скидка 50% на открытие мероприятия' },
    recharge: { ko: '충전하기', en: 'Recharge', ja: 'チャージする', zh: '充值', th: 'เติมเวลา', vi: 'Nạp thêm', es: 'Recargar', ru:'Перезарядка' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    quotaLeft: { ko: '남은 시간 {h}시간 {m}분', en: '{h}h {m}m left', ja: '残り {h}時間 {m}分', zh: '剩余 {h} 小时 {m} 分', th: 'เหลือ {h} ชม. {m} น.', vi: 'Còn {h} giờ {m} phút', es: 'Quedan {h} h {m} min', ru:'{h}ч {m}м осталось' }
  };
  function t(k, vars) {
    var row = T[k]; var s = row ? String(row[lang()] || row.en || row.ko || k) : k;
    if (vars) for (var x in vars) if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x]));
    return s;
  }
  function nowMs() { return Date.now(); }
  function yearNow() { return new Date().getFullYear(); }
  function tierNow() { try { return String(window.jbGetTier ? window.jbGetTier() : 'free'); } catch (e) { return 'free'; } }
  function lread(k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  function lwrite(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); } catch (e) { } }
  function defUsage() { return { year: yearNow(), usedMs: 0, ticketsMs: 0, tickets: [] }; }
  var U = lread(LS_USAGE, null);
  if (!U || typeof U !== 'object' || Number(U.year) !== yearNow()) U = defUsage();

  function allowanceFor(tier) {
    if (tier === 'premium') return PREM_ANNUAL_MS;
    if (tier === 'pro') return PRO_ANNUAL_MS;
    return 0;
  }
  function status() {
    var tier = tierNow();
    var allow = allowanceFor(tier);
    var used = Math.max(0, Number(U.usedMs) || 0);
    var tk = Math.max(0, Number(U.ticketsMs) || 0);
    var total = allow + tk;
    var remain = Math.max(0, total - used);
    return {
      tier: tier, allowanceMs: allow, ticketsMs: tk, usedMs: used, remainMs: remain,
      hours: allow / 3600000,
      exhausted: (tier === 'pro' || tier === 'premium') ? (total > 0 ? used >= total : true) : false
    };
  }
  function addUsed(ms) {
    ms = Math.max(0, Number(ms) || 0); if (!ms) return status();
    if (Number(U.year) !== yearNow()) U = defUsage();
    U.usedMs = (Number(U.usedMs) || 0) + ms;
    lwrite(LS_USAGE, U);
    return status();
  }
  function addTicket(minutes, price) {
    var m = Math.max(1, Number(minutes) || 0);
    if (Number(U.year) !== yearNow()) U = defUsage();
    U.ticketsMs = (Number(U.ticketsMs) || 0) + m * 60000;
    if (!U.tickets) U.tickets = [];
    U.tickets.push({ min: m, price: Number(price) || 0, at: nowMs() });
    lwrite(LS_USAGE, U);
    try { if (typeof window !== 'undefined') window.dispatchEvent(new CustomEvent('jb379:quota', { detail: status() })); } catch (e0) { }
    return status();
  }
  function reset() { U = defUsage(); lwrite(LS_USAGE, U); return status(); }

  /* ---------- 잠금 + 충전 팝업 ---------- */
  function injectCss() {
    try {
      if (document.getElementById('v379QuotaCss')) return;
      var st = document.createElement('style'); st.id = 'v379QuotaCss';
      st.textContent =
        '#v379QuotaModal{position:fixed;inset:0;z-index:100130;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif}' +
        '#v379QuotaModal[hidden]{display:none}' +
        '#v379QuotaModal .v379qmCard{width:100%;max-width:340px;border-radius:20px;background:#FFFFFF;color:#111318;padding:20px 18px 16px;box-shadow:0 20px 50px rgba(0,0,0,.28);border:1px solid rgba(17,24,39,.08)}' +
        'html[data-theme="dark"] #v379QuotaModal .v379qmCard{background:#20242C;color:#F2F4F8;border-color:rgba(255,255,255,.12)}' +
        '#v379QuotaModal .v379qmIco{width:42px;height:42px;border-radius:50%;background:linear-gradient(135deg,#FFD43B,#F0A500);display:flex;align-items:center;justify-content:center;margin:0 auto 10px;color:#2B2110;font-weight:900;font-size:18px}' +
        '#v379QuotaModal .v379qmTitle{margin:0 0 6px;text-align:center;font-size:17px;font-weight:900;line-height:1.3;letter-spacing:-.2px}' +
        '#v379QuotaModal .v379qmDesc{margin:0 0 8px;text-align:center;font-size:13px;font-weight:700;line-height:1.45;color:#5A6272}' +
        'html[data-theme="dark"] #v379QuotaModal .v379qmDesc{color:#B9C0CC}' +
        '#v379QuotaModal .v379qmEv{margin:0 auto 14px;display:block;width:max-content;padding:3px 10px;border-radius:999px;background:rgba(240,165,0,.14);color:#B45309;font-size:11px;font-weight:900}' +
        '#v379QuotaModal .v379qmBtns{display:flex;gap:8px}' +
        '#v379QuotaModal button{flex:1 1 0;min-height:46px;border-radius:14px;border:1px solid rgba(17,24,39,.12);background:#F6F7F9;color:#111318;font-size:14px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #v379QuotaModal button{background:#2B313C;color:#F2F4F8;border-color:rgba(255,255,255,.14)}' +
        '#v379QuotaModal button.pri{background:linear-gradient(135deg,#FFD43B,#F0A500);border-color:#E09600;color:#2B2110}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function openQuotaModal() {
    try {
      injectCss();
      var m = document.getElementById('v379QuotaModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v379QuotaModal'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
        m.innerHTML = '<div class="v379qmCard"><div class="v379qmIco">PRO</div><b class="v379qmTitle"></b><p class="v379qmDesc"></p><span class="v379qmEv"></span><div class="v379qmBtns"><button type="button" class="v379qmClose"></button><button type="button" class="pri v379qmRecharge"></button></div></div>';
        document.body.appendChild(m);
        m.querySelector('.v379qmClose').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeQuotaModal(); });
        m.querySelector('.v379qmRecharge').addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          closeQuotaModal();
          /* 충전하기 → 요금제·충전 안내 창(proModal)을 연다 */
          try { if (window.jb318 && typeof window.jb318.proModal === 'function') { window.jb318.proModal(); return; } } catch (e1) { }
          try { if (typeof window.proSubOpen === 'function') { window.proSubOpen('pro'); return; } } catch (e2) { }
          try { var pm = document.getElementById('proModal'); if (pm) pm.hidden = false; } catch (e3) { }
        });
        m.addEventListener('click', function (ev) { if (ev && ev.target === m) closeQuotaModal(); });
      }
      m.querySelector('.v379qmTitle').textContent = t('quotaTitle');
      m.querySelector('.v379qmDesc').textContent = t('quotaDesc');
      m.querySelector('.v379qmEv').textContent = t('quotaEvent');
      m.querySelector('.v379qmClose').textContent = t('close');
      m.querySelector('.v379qmRecharge').textContent = t('recharge');
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeQuotaModal() { try { var m = document.getElementById('v379QuotaModal'); if (m) m.hidden = true; } catch (e) { } return true; }
  /* 핸즈프리(핸즈프리·이어폰) 시작 가드 — 연간 시간 소진 시 잠그고 충전 팝업 */
  function canStart() {
    if (status().exhausted) { openQuotaModal(); return false; }
    return true;
  }

  /* ---------- 사용 시간 집계 (1초 tick, 대기 paused 제외) ---------- */
  var lastTick = nowMs(), accSave = 0, tmr = 0;
  function activeNow() {
    try {
      if (window.__jb379Active) return true;
      try { if (window.jb318 && typeof window.jb318.isPaused === 'function' && window.jb318.isPaused()) return false; } catch (eP) { }
      try { if (window.v221EarActive && window.v221EarActive()) return true; } catch (e0) { }
      try { if (window.jb221 && typeof window.jb221.earActive === 'function' && window.jb221.earActive()) return true; } catch (e1) { }
      try { var b = document.getElementById('v221EarBtn'); if (b && b.classList && b.classList.contains('on')) return true; } catch (e2) { }
      try { var db = document.getElementById('dialogBtn'); if (db && db.classList && db.classList.contains('on')) return true; } catch (e3) { }
      return false;
    } catch (e) { return false; }
  }
  function tick() {
    var n = nowMs(); var dt = n - lastTick; lastTick = n;
    if (dt < 0 || dt > 5000) dt = 0;
    var tier = tierNow();
    if ((tier === 'pro' || tier === 'premium') && activeNow()) {
      addUsed(dt); accSave += dt;
      if (accSave >= 5000) { accSave = 0; try { window.dispatchEvent(new CustomEvent('jb379:quota', { detail: status() })); } catch (e0) { } }
    }
  }

  try {
    if (typeof window !== 'undefined') {
      /* v379 공통 탭 햅틱 — v377 jb374Haptic 이 있으면 그걸 쓰고, 없으면 가벼운 진동 */
      if (!window.jb379Haptic) {
        window.jb379Haptic = function (kind) {
          try { if (typeof window.jb374Haptic === 'function') { window.jb374Haptic(kind || 'tap'); return true; } } catch (e0) { }
          try { if (navigator.vibrate) { navigator.vibrate(kind === 'tap' ? 8 : 10); return true; } } catch (e1) { }
          try { if (window.AndroidBridge && typeof window.AndroidBridge.haptic === 'function') { window.AndroidBridge.haptic(kind === 'tap' ? 8 : 10); return true; } } catch (e2) { }
          return false;
        };
      }
      window.jb379Quota = {
        version: VERSION, T: T, t: t,
        PRO_HOURS: PRO_HOURS, PREM_HOURS: PREM_HOURS, PRO_ANNUAL_MS: PRO_ANNUAL_MS, PREM_ANNUAL_MS: PREM_ANNUAL_MS,
        TICKET_MIN: TICKET_MIN, TICKET_PRICE: TICKET_PRICE, TICKET_MIN2: TICKET_MIN2, TICKET_PRICE2: TICKET_PRICE2,
        LS_USAGE: LS_USAGE, status: status, addUsed: addUsed, addTicket: addTicket, reset: reset,
        openQuotaModal: openQuotaModal, closeQuotaModal: closeQuotaModal, canStart: canStart,
        isOpen: function () { var m = document.getElementById('v379QuotaModal'); return !!(m && !m.hidden); }
      };
    }
    if (typeof document !== 'undefined') {
      tmr = setInterval(function () { try { tick(); } catch (e) { } }, 1000);
    }
  } catch (eW) { }
})();
