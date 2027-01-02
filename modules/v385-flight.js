/* =====================================================================
   v385 ③ 28번 후속 — 도착 40분 전 진동 전용 오프라인 알람 (v384 기내 모니터 보강)
   ---------------------------------------------------------------------
   · 예상 도착 시각(자동 이륙 감지 또는 [이륙했어요] 기준 · v384Flight.positionNow().etaAt) 40분 전
   · 진동 전용 오프라인 로컬 알람 — 비행기 모드·화면 꺼짐에서도 동작 (서버·인터넷 불필요)
   · 기본 ON · 끄기 토글(기내 모니터 설정 안) 제공 — 끄면 미동작
   · 자동 화면 이동/링크 없이 심플하게 「도착 시간 40분 전입니다.」 진동 알림만 표시
   · index.html 무증가 — v347-gems v385-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 385;
  if (window.jb385Flight) return;

  var LS_ON = 'jb385_arrival_alarm_v1';
  var LS_DONE = 'jb385_arrival_alarm_done_v1';
  var LEAD_MS = 40 * 60000;

  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    if (l.indexOf('zh') === 0) l = 'zh';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    lbl: { ko: '도착 40분 전 진동 알람', en: 'Vibrate alarm 40 min before arrival', ja: '到着40分前に振動アラーム', zh: '到达前40分钟震动提醒', th: 'แจ้งเตือนสั่นก่อนถึง 40 นาที', vi: 'Báo rung trước khi đến 40 phút', es: 'Alarma con vibración 40 min antes de llegar', ru:'Вибробудильник за 40 минут до прибытия' },
    descOn: { ko: '기본 켜짐 · 도착 40분 전에 진동으로 알려 줘요 (오프라인)', en: 'On by default · vibrates 40 minutes before arrival (offline)', ja: '既定オン · 到着40分前に振動でお知らせします（オフライン）', zh: '默认开启 · 到达前40分钟震动提醒（离线）', th: 'เปิดไว้เป็นค่าเริ่มต้น · สั่นก่อนถึง 40 นาที (ออฟไลน์)', vi: 'Bật mặc định · rung trước khi đến 40 phút (ngoại tuyến)', es: 'Activada por defecto · vibra 40 minutos antes de llegar (sin conexión)', ru:'Включено по умолчанию · вибрирует за 40 минут до прибытия (офлайн)' },
    descOff: { ko: '꺼짐 · 도착 40분 전 진동 알람이 울리지 않아요', en: 'Off · the 40-minute arrival vibration alarm will not sound', ja: 'オフ · 到着40分前の振動アラームは鳴りません', zh: '关闭 · 到达前40分钟的震动提醒不会响', th: 'ปิด · ไม่มีการสั่นเตือนก่อนถึง 40 นาที', vi: 'Tắt · không rung báo trước khi đến 40 phút', es: 'Desactivada · la alarma de vibración no sonará', ru:'Выкл. · Вибрационный сигнал прибытия через 40 минут не будет звучать.' },
    msg: { ko: '도착 시간 40분 전입니다.', en: 'Arrival is in 40 minutes.', ja: '到着時間の40分前です。', zh: '距离到达时间还有40分钟。', th: 'อีก 40 นาทีจะถึงเวลาเดินทางถึง', vi: 'Còn 40 phút nữa là đến giờ hạ cánh.', es: 'Faltan 40 minutos para la llegada.', ru:'Прибытие через 40 минут.' },
    onToast: { ko: '도착 40분 전 진동 알람을 켰어요', en: 'Arrival alarm is on', ja: '到着40分前の振動アラームをオンにしました', zh: '已开启到达前40分钟震动提醒', th: 'เปิดแจ้งเตือนสั่นก่อนถึง 40 นาทีแล้ว', vi: 'Đã bật báo rung trước khi đến 40 phút', es: 'Alarma de llegada activada', ru:'Сигнал прибытия включен.' },
    offToast: { ko: '도착 40분 전 진동 알람을 껐어요', en: 'Arrival alarm is off', ja: '到着40分前の振動アラームをオフにしました', zh: '已关闭到达前40分钟震动提醒', th: 'ปิดแจ้งเตือนสั่นก่อนถึง 40 นาทีแล้ว', vi: 'Đã tắt báo rung trước khi đến 40 phút', es: 'Alarma de llegada desactivada', ru:'Сигнал прибытия выключен.' }
  };
  function t(k) { return L(T[k] || {}) || k; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(sel) { try { return document.querySelector(sel); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\"/g, '&quot;'); }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function F() { try { return window.jb384Flight || null; } catch (e) { return null; } }

  function alarmEnabled() { return lsGet(LS_ON, '1') !== '0'; }
  function setAlarm(on) {
    lsSet(LS_ON, on ? '1' : '0');
    syncSw();
    try { if (on) { /* 새로 켜면 오늘 이미 울린 기록은 그대로 둔다 */ } } catch (e) { }
    return !!on;
  }
  function toggleAlarm() { var next = !alarmEnabled(); setAlarm(next); showToast(next ? t('onToast') : t('offToast'), 2600); return next; }

  function injectCss() {
    try {
      if (el('v385FlightCss')) return;
      var st = document.createElement('style'); st.id = 'v385FlightCss';
      st.textContent =
        '#v385AlarmRow{display:flex;align-items:center;gap:8px;padding:6px 0}' +
        '#v385AlarmRow .v384FlChk{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:900}' +
        '#v385AlarmRow input{width:18px;height:18px;accent-color:#F59E0B}' +
        '#v385AlarmDesc{font-size:10.5px;font-weight:700;opacity:.8;line-height:1.35;margin-top:2px}' +
        '#v385AlarmToast{position:fixed;left:50%;bottom:calc(96px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:100095;max-width:88vw;padding:13px 18px;border-radius:16px;background:#111318;color:#FFF3C4;border:1.5px solid #F59E0B;box-shadow:0 10px 30px rgba(0,0,0,.45);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:14px;font-weight:900;text-align:center;line-height:1.35;pointer-events:none}' +
        '#v385AlarmToast[hidden]{display:none!important}' +
        'html[data-theme="dark"] #v385AlarmToast{background:#1D212A;color:#FDE68A}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function syncSw() {
    var sw = el('v385AlarmSw'); if (!sw) return;
    var on = alarmEnabled();
    if (sw.checked !== on) sw.checked = on;
    var d = el('v385AlarmDesc'); if (d) d.textContent = on ? t('descOn') : t('descOff');
    var l = el('v385AlarmLbl'); if (l) l.textContent = t('lbl');
  }
  function injectCfgRow() {
    try {
      var cfg = el('v384FlightCfg'); if (!cfg) return false;
      if (!el('v385AlarmRow')) {
        var row = document.createElement('div');
        row.id = 'v385AlarmRow'; row.className = 'v384FlCfgRow v385AlarmRow';
        row.innerHTML = '<label class="v384FlChk" style="flex:1"><input type="checkbox" id="v385AlarmSw"><span><b id="v385AlarmLbl"></b><small id="v385AlarmDesc" style="display:block;font-weight:700"></small></span></label>';
        var btns = qs('.v384FlCfgBtns', cfg);
        if (btns && btns.parentNode === cfg) cfg.insertBefore(row, btns); else cfg.appendChild(row);
        var sw = el('v385AlarmSw');
        if (sw && sw.addEventListener) sw.addEventListener('change', function () { setAlarm(!!sw.checked); showToast(sw.checked ? t('onToast') : t('offToast'), 2400); });
      }
      syncSw();
      return true;
    } catch (e) { return false; }
  }
  function showToast(msg, ms) {
    try {
      var d = el('v385AlarmToast');
      if (!d) {
        d = document.createElement('div'); d.id = 'v385AlarmToast'; d.setAttribute('role', 'status');
        (document.body || document.documentElement).appendChild(d);
      }
      d.textContent = String(msg || '');
      d.hidden = false;
      clearTimeout(showToast._t);
      showToast._t = setTimeout(function () { try { var x = el('v385AlarmToast'); if (x) x.hidden = true; } catch (e) { } }, Number(ms) || 6000);
    } catch (e) { }
  }
  /* 진동 전용 — 화면 이동·링크 없음 */
  function vibrateAlarm() {
    var ok = false;
    try { if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') { ok = navigator.vibrate([450, 180, 450]) !== false; } } catch (e0) { }
    try {
      var B = window.AndroidBridge;
      if (!ok && B && typeof B.vibrate === 'function') { try { ok = !!B.vibrate(450); } catch (e1) { } }
      if (!ok && B && typeof B.hapticFeedback === 'function') { try { ok = !!B.hapticFeedback('long'); } catch (e2) { } }
    } catch (e3) { }
    return ok;
  }
  function fire() {
    vibrateAlarm();
    showToast(t('msg'), 6500);
    return true;
  }
  /* 예상 도착 40분 전 판정 — now 를 주면 그 시각 기준(테스트용) */
  function evaluateAlarm(now) {
    try {
      now = Number(now) || Date.now();
      var f = F(); if (!f || typeof f.loadState !== 'function' || typeof f.positionNow !== 'function') return { fired: false, reason: 'no_flight_module' };
      var st = f.loadState();
      if (!st || !st.takeoffAt || !st.from || !st.to) return { fired: false, reason: 'no_takeoff' };
      var pos = f.positionNow(now);
      if (!pos || pos.phase === 'landed') return { fired: false, reason: 'landed' };
      var eta = Number(pos.etaAt) || 0;
      if (!(eta > 0)) return { fired: false, reason: 'no_eta' };
      var left = eta - now;
      if (left > LEAD_MS) return { fired: false, reason: 'early', left: left, etaAt: eta };
      if (left < -5 * 60000) return { fired: false, reason: 'missed', left: left, etaAt: eta };
      if (!alarmEnabled()) return { fired: false, reason: 'off', left: left, etaAt: eta };
      var key = String(st.takeoffAt) + '|' + String(st.from) + '|' + String(st.to);
      if (lsGet(LS_DONE, '') === key) return { fired: false, reason: 'already', left: left, etaAt: eta };
      lsSet(LS_DONE, key);
      fire();
      return { fired: true, reason: 'fired', key: key, left: left, etaAt: eta, msg: t('msg') };
    } catch (e) { return { fired: false, reason: 'err:' + String(e && e.message || e) }; }
  }

  var inited = false, timer = 0;
  function tick() {
    try { injectCss(); } catch (e0) { }
    try { if (el('v384FlightModal') && !el('v384FlightModal').hidden) injectCfgRow(); } catch (e1) { }
    try { if (!document.hidden) evaluateAlarm(Date.now()); } catch (e2) { }
  }
  function init() {
    if (inited) return; inited = true;
    try { injectCss(); } catch (e0) { }
    try { timer = setInterval(tick, 1000); } catch (e1) { }
  }

  window.jb385Flight = {
    version: VERSION, T: T, t: t, LS_ON: LS_ON, LS_DONE: LS_DONE, LEAD_MS: LEAD_MS,
    alarmEnabled: alarmEnabled, setAlarm: setAlarm, toggleAlarm: toggleAlarm,
    evaluateAlarm: evaluateAlarm, evaluateNow: function () { return evaluateAlarm(Date.now()); },
    fire: fire, vibrateAlarm: vibrateAlarm, showToast: showToast,
    injectCfgRow: injectCfgRow, syncSw: syncSw, tick: tick
  };
  try {
    if (typeof document === 'undefined') { /* 단독 실행 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
