/* =====================================================================
   v343 🐞 오류 보내기 1탭 — 챕터 3 BeeChat (초안 · v342 위에 추가)
   파일: modules/v342-beechat-error-report.js
   · 설정(#setModal) 맨 아래 「🐛 최근 오류 로그 복사」·「✉️ 오류 로그 보내기」 아래에
     <button id="v343ErrSendBtn">🐞 오류 보내기</button> 한 줄을 두고, 이 스크립트가 연결한다.
   · 누르면: 앱에서는 AndroidBridge.beechatSendErrorReport(note, jsTrace) → Kotlin 이 기기·버전·last_crash·jb_trace·JS 진단을
     합쳐 마스킹 후 POST /errlog (code=MANUAL_<versionCode>). 웹에서는 같은 워커로 fetch.
   · 사용자 메모는 #v343ErrNote 입력칸(선택)에서 읽는다 — 없으면 기본 문구.
   · 1탭이라 confirm 창 없이 바로 보내고, 결과를 토스트로 알린다:
       "접수됐어요 · 감사해요!"  /  "지금은 못 보냈어요 · 나중에 다시 해 주세요"
   · 개인정보: 보내기 전 note·trace 에서 AIza…·Bearer·sess_·JWT·전화번호·이메일·32자 이상 토큰을 *** 로 지운다.
   ===================================================================== */
(function () {
  'use strict';
  if (window.jb342Report) return;

  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var VERSION = '1.0.182', VERSION_CODE = 382;   // index.html 의 V265_VERSION / V265_VERSION_CODE 와 맞춰 둔다(릴리스마다 갱신)

  function B() { try { return window.AndroidBridge || null; } catch (e) { return null; } }
  function toastSafe(msg) {
    try { if (typeof window.toast === 'function') { window.toast(msg); return; } } catch (e) { }
    try { if (typeof window.jbToast === 'function') { window.jbToast(msg); return; } } catch (e) { }
  }
  function mask(s) {
    s = String(s == null ? '' : s);
    s = s.replace(/AIza[0-9A-Za-z_\-]{8,}/g, '***');
    s = s.replace(/AQ\.[0-9A-Za-z_\-\.]{8,}/g, '***');
    s = s.replace(/([?&]key=)[^&\s]+/gi, '$1***');
    s = s.replace(/(Bearer\s+)[A-Za-z0-9._\-]{8,}/gi, '$1***');
    s = s.replace(/sess_[0-9a-fA-F]{8,}/g, 'sess_***');
    s = s.replace(/eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{6,}/g, '***jwt***');
    s = s.replace(/\+?\d[\d\s\-]{8,}\d/g, function (m) { return m.replace(/\d/g, '*'); });
    s = s.replace(/[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}/g, '***@***');
    s = s.replace(/[A-Za-z0-9_\-]{32,}/g, '***');
    return s;
  }
  function cut(s, n) { s = String(s == null ? '' : s); return s.length > n ? s.slice(0, n) : s; }

  /** JS 쪽 진단 — 버전·화면·최근 오류·iOS/웹 구분·앱 다리 상태 등 (≤2500자로 넘김) */
  function collectJsTrace() {
    var lines = [];
    try {
      lines.push('version=' + (window.V265_VERSION || VERSION) + ' (' + (window.V265_VERSION_CODE || VERSION_CODE) + ')');
      lines.push('href=' + String(location.href || '').replace(/[?#].*$/, ''));
      lines.push('lang=' + String(document.documentElement.lang || '') + ' ua=' + String(navigator.userAgent || '').slice(0, 120));
      lines.push('native=' + (window.AndroidNative && window.AndroidNative.ok ? 'android' : 'web') + ' jb342=' + (window.jb342 ? window.jb342.version : '-'));
      try { lines.push('notifMode=' + (window.jb342 ? window.jb342.notifMode() : '-')); } catch (e) { }
      try { lines.push('vis=' + (document.visibilityState || '') + ' on=' + (document.hidden ? 'hidden' : 'shown')); } catch (e) { }
      try { lines.push('screen=' + screen.width + 'x' + screen.height + ' dpr=' + (window.devicePixelRatio || 1)); } catch (e) { }
      try {
        var pre = window.jb342 && window.jb342.authState ? window.jb342.authState() : null;
        if (pre) lines.push('auth=' + String(pre.kind || '') + (pre.ok ? ':ok' : ':' + String(pre.error || 'fail')));
      } catch (e) { }
      try {
        var errs = window.__jbErrors || [];
        if (errs.length) {
          lines.push('--- __jbErrors (last ' + Math.min(8, errs.length) + ') ---');
          for (var i = Math.max(0, errs.length - 8); i < errs.length; i++) lines.push(String(errs[i]).slice(0, 300));
        }
      } catch (e) { }
      // 남아 있는 오류 표시 DOM (앱의 진단 바: route= · sco · cut= 등)
      try {
        var dh = document.getElementById('v327Diag') || document.getElementById('jbDiagBar') || null;
        if (dh && dh.textContent) lines.push('diag=' + String(dh.textContent).slice(0, 300));
      } catch (e) { }
    } catch (e0) { }
    return cut(mask(lines.join('\n')), 2500);
  }

  function workerHeaders() {
    var h = { 'Content-Type': 'application/json' };
    try {
      if (typeof window.jb283WorkerHeaders === 'function') {
        var hh = window.jb283WorkerHeaders(WORKER + '/errlog', h);
        if (hh) h = hh;
      }
    } catch (e) { }
    if (!h['X-JB-App-Token']) {
      try {
        var n = window.AndroidNative;
        var t = (n && typeof n.appToken === 'function') ? n.appToken() : '';
        if (t) h['X-JB-App-Token'] = String(t);
      } catch (e) { }
    }
    return h;
  }

  /** 1탭 전송 — note(선택). Promise<{ok, id?, error?}> */
  function report(note) {
    note = cut(mask(note || ''), 500);
    if (!note) note = '사용자가 🐞 오류 보내기를 눌렀어요';
    var jsTrace = collectJsTrace();
    var b = B();
    if (b && typeof b.beechatSendErrorReport === 'function') {
      try {
        var r = String(b.beechatSendErrorReport(note, jsTrace) || '');
        if (r.indexOf('ok:') === 0) return Promise.resolve({ ok: true, id: r.slice(3) });
        return Promise.resolve({ ok: false, error: r || 'native_fail' });
      } catch (e) { return Promise.resolve({ ok: false, error: 'native_exception' }); }
    }
    // 웹 폴백 — 같은 워커 /errlog 로
    var body = JSON.stringify({
      code: 'MANUAL_' + String(VERSION_CODE).slice(0, 28),
      message: note,
      version: String(VERSION).slice(0, 32),
      versionCode: VERSION_CODE,
      device: cut((navigator.userAgent || 'web').slice(0, 120), 120),
      trace: cut('web report\n' + jsTrace, 8000),
      ts: Date.now()
    });
    return fetch(WORKER + '/errlog', { method: 'POST', headers: workerHeaders(), body: body })
      .then(function (res) { return res.json().catch(function () { return {}; }).then(function (j) { return { ok: !!j.ok, id: j.id || '', error: j.error || '' }; }); })
      .catch(function () { return { ok: false, error: 'network' }; });
  }

  var busy = false;
  function reportFromButton() {
    if (busy) return false;
    busy = true;
    var note = '';
    try { var i = document.getElementById('v343ErrNote'); if (i) note = String(i.value || ''); } catch (e) { }
    toastSafe('🐞 오류를 보내는 중…');
    report(note).then(function (r) {
      busy = false;
      if (r && r.ok) toastSafe('✅ 접수됐어요 · 감사해요!' + (r.id ? ' (' + String(r.id).slice(0, 8) + ')' : ''));
      else toastSafe('지금은 못 보냈어요 · 잠시 뒤 다시 눌러 주세요');
    }, function () { busy = false; toastSafe('지금은 못 보냈어요 · 잠시 뒤 다시 눌러 주세요'); });
    return true;
  }

  function wire() {
    var btn = null;
    try { btn = document.getElementById('v343ErrSendBtn'); } catch (e) { btn = null; }
    if (btn && btn.addEventListener && !btn.__jb342Wired) {
      btn.__jb342Wired = true;
      btn.addEventListener('click', reportFromButton);
    }
  }
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire); else wire(); } catch (e) { }

  window.jb342Report = {
    version: '343.1',
    report: report,
    reportFromButton: reportFromButton,
    collectJsTrace: collectJsTrace,
    mask: mask
  };
  window.jb342ErrorReportFromButton = reportFromButton;
})();
