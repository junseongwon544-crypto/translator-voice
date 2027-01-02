/* =====================================================================
   v370 🎤 BeeChat 음성 타이핑 — 입력창(composer)에 🎤 토글 버튼
   ---------------------------------------------------------------------
   · 대화방 입력줄(.ch3-composer)에 🎤 버튼(#v370MicBtn)을 붙인다 (v370-beechat.js · afterRender 훅).
   · 누르면 앱이 이미 쓰는 STT(window.SpeechRecognition → 앱은 AndroidBridge.startListening →
     기기 내장 SpeechRecognizer(0원) 고정(Deepgram/Soniox 미사용 · v379), 웹은 브라우저 음성인식)로 말을 받아 적어 입력창(#ch3Input)에 넣는다.
   · v372 수정(실기기 무반응):
       - 결과는 NSR.current 교체와 무관하게 window 'android:srStart/srPartial/srFinal/srError/srEnd' 를
         직접 감시해 들어온 말을 그대로 #ch3Input 에 반영한다 (NSR.current 가 다른 인식기로 바뀌어도 끊기지 않는다).
       - 정지(■)는 stopListening 만 요청(최종 결과를 받음) — abort 를 곧바로 부르지 않는다(결과 유실 방지).
       - srEnd 를 window 이벤트로도 받아 listening/버튼을 반드시 복구한다.
       - 입력줄 위 1줄 상태표시(#v370VoiceStat): 듣는 중·완료·오류 코드·무응답.
       - 2.5초 안에 srStart 가 없으면 무응답으로 보고 스스로 정리(버튼 복구).
   · 7개 국어 문구 · 다시 누르면 정지. index.html 무증가(v347-gems.js v370-loader).
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb370Voice) return;
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var d = document.documentElement && document.documentElement.lang; var b = normLang(d); if (b) return b; } catch (e1) { }
    try { var s = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (s) return s; } catch (e2) { }
    return 'ko';
  }
  var T = {
    mic: { ko: '음성 입력', en: 'Voice typing', ja: '音声入力', zh: '语音输入', th: 'ป้อนข้อความด้วยเสียง', vi: 'Nhập bằng giọng nói', es: 'Dictado por voz', ru:'Голосовой ввод' },
    micOn: { ko: '듣고 있어요… 말해 주세요', en: 'Listening… speak now', ja: '聞いています…話してください', zh: '正在听…请说', th: 'กำลังฟัง… พูดได้เลย', vi: 'Đang nghe… hãy nói', es: 'Escuchando… habla ahora', ru:'Слушаю… говори сейчас' },
    micStop: { ko: '음성 입력 정지', en: 'Stop voice typing', ja: '音声入力を停止', zh: '停止语音输入', th: 'หยุดป้อนข้อความด้วยเสียง', vi: 'Dừng nhập giọng nói', es: 'Detener dictado', ru:'Прекратите голосовой ввод' },
    denied: { ko: '마이크 권한을 허용해 주세요', en: 'Please allow microphone permission', ja: 'マイクの権限を許可してください', zh: '请允许麦克风权限', th: 'โปรดอนุญาตสิทธิ์ไมโครโฟน', vi: 'Hãy cho phép quyền micrô', es: 'Permite el permiso del micrófono', ru:'Разрешите доступ к микрофону' },
    unsupported: { ko: '이 기기에서는 음성 입력을 쓸 수 없어요', en: 'Voice typing is not available on this device', ja: 'この端末では音声入力を使えません', zh: '此设备无法使用语音输入', th: 'อุปกรณ์นี้ใช้การป้อนข้อความด้วยเสียงไม่ได้', vi: 'Thiết bị này không hỗ trợ nhập bằng giọng nói', es: 'El dictado por voz no está disponible en este dispositivo', ru:'Голосовой ввод недоступен на этом устройстве.' },
    fail: { ko: '음성 인식을 하지 못했어요 · 다시 눌러 주세요', en: 'Voice recognition failed · please tap again', ja: '音声認識できませんでした · もう一度押してください', zh: '语音识别失败 · 请再按一次', th: 'รู้จำเสียงไม่สำเร็จ · โปรดกดอีกครั้ง', vi: 'Nhận dạng giọng nói thất bại · hãy nhấn lại', es: 'No se pudo reconocer la voz · pulsa otra vez', ru:'Не удалось распознать голос · нажмите еще раз.' },
    statListen: { ko: '🎤 듣는 중…', en: '🎤 Listening…', ja: '🎤 聞いています…', zh: '🎤 正在听…', th: '🎤 กำลังฟัง…', vi: '🎤 Đang nghe…', es: '🎤 Escuchando…', ru:'🎤 Слушаю…' },
    statDone: { ko: '✅ 받아썼어요', en: '✅ Transcribed', ja: '✅ 書き取りました', zh: '✅ 已转写', th: '✅ ถอดข้อความแล้ว', vi: '✅ Đã ghi lại', es: '✅ Transcrito', ru:'✅ Транскрипция' },
    statNoStart: { ko: '⚠️ 응답 없음 (srStart 없음) · 다시 눌러 주세요', en: '⚠️ No response (no srStart) · please tap again', ja: '⚠️ 応答なし（srStart なし）· もう一度押してください', zh: '⚠️ 无响应（无 srStart）· 请再按一次', th: '⚠️ ไม่ตอบสนอง (ไม่มี srStart) · โปรดกดอีกครั้ง', vi: '⚠️ Không phản hồi (không có srStart) · hãy nhấn lại', es: '⚠️ Sin respuesta (sin srStart) · pulsa otra vez', ru:'⚠️ Нет ответа (нет srStart) · нажмите еще раз' },
    statErr: { ko: '❌ 오류: {c}', en: '❌ Error: {c}', ja: '❌ エラー: {c}', zh: '❌ 错误：{c}', th: '❌ ข้อผิดพลาด: {c}', vi: '❌ Lỗi: {c}', es: '❌ Error: {c}', ru:'❌ Ошибка: {c}' },
    statWait: { ko: '🎤 듣는 중… 말해 주세요', en: '🎤 Listening… speak now', ja: '🎤 聞いています… 話してください', zh: '🎤 正在听… 请说话', th: '🎤 กำลังฟัง… พูดเลย', vi: '🎤 Đang nghe… hãy nói', es: '🎤 Escuchando… habla', ru:'🎤 Слушаю… говори сейчас' }
  };
  function t(k, vars) {
    var row = T[k]; var s = row ? String(row[lang()] || row.en || row.ko || k) : k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function toast(msg) {
    try { var mm = window.JB_CH3_MESSENGER; if (mm && mm.toast) { mm.toast(msg); return; } } catch (e0) { }
    try { if (window.v215Toast) { window.v215Toast(msg); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') window.toast(msg); } catch (e2) { }
  }
  var LANG_TAG = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', th: 'th-TH', vi: 'vi-VN', es: 'es-ES', ru:'ru-US' };
  function SR() { try { return window.SpeechRecognition || window.webkitSpeechRecognition || null; } catch (e) { return null; } }
  /* v379 ⑤: BeeChat 음성 타이핑은 0원 기기 인식기(SpeechRecognizer) 고정 — 유료 Deepgram/Soniox 분(minute)을 절대 쓰지 않는다.
     Android 쪽 MainActivity.startListenNow 가 beechatVoiceBasic 이면 Deepgram 경로를 건너뛰고 기기 인식기로만 듣는다. */
  function setBasic(on) {
    try { var b = window.AndroidBridge; if (b && typeof b.setBeechatVoiceBasic === 'function') { b.setBeechatVoiceBasic(!!on); } } catch (e0) { }
    try { if (window.AndroidNative && typeof window.AndroidNative.setBeechatVoiceBasic === 'function') window.AndroidNative.setBeechatVoiceBasic(!!on); } catch (e1) { }
  }
  function byId(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function ch3state() { try { return window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState ? window.JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }

  var rec = null, listening = false, baseText = '', lastSig = '';
  var startedAt = 0, sawStart = false, startTimer = 0, stopTimer = 0, statT = 0, finalGot = false, lastEngine = '';

  function injectCss() {
    try {
      if (byId('v370VoiceCss')) return;
      var st = document.createElement('style'); st.id = 'v370VoiceCss';
      st.textContent =
        '#ch3App .ch3-composer .ch3-mic{flex:none;width:42px;height:42px;min-width:42px;border-radius:50%;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-surface2,#F6F7F9);color:var(--v-text,#111318);font-size:18px;line-height:1;display:inline-flex;align-items:center;justify-content:center;padding:0;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .ch3-composer .ch3-mic.on{background:#D92D20;border-color:#8F1D15;color:#fff;box-shadow:0 0 0 3px rgba(217,45,32,.25)}' +
        '#ch3App .ch3-composer .ch3-mic.busy{background:var(--v-accent,#FFD43B);border-color:var(--v-accent-ink,#171200);color:#171200}' +
        '#ch3App .ch3-composer .ch3-mic:disabled{opacity:.5}' +
        '#v370VoiceStat{position:fixed;left:12px;right:12px;bottom:calc(74px + env(safe-area-inset-bottom,0px));z-index:99995;margin:0 auto;max-width:440px;display:none;padding:4px 10px;border-radius:999px;background:rgba(17,19,24,.86);color:#F2F4F8;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:11px;font-weight:800;line-height:1.35;text-align:center;pointer-events:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v370VoiceStat.on{display:block}' +
        '#v370VoiceStat.err{background:rgba(127,29,29,.92);color:#FEE2E2}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function stat(text, isErr, holdMs) {
    try {
      var e = byId('v370VoiceStat');
      if (!e) { e = document.createElement('div'); e.id = 'v370VoiceStat'; e.setAttribute('role', 'status'); (document.body || document.documentElement).appendChild(e); }
      if (!text) { e.classList.remove('on'); e.textContent = ''; return; }
      e.textContent = String(text);
      e.classList.toggle('err', !!isErr);
      e.classList.add('on');
      try { clearTimeout(statT); } catch (e0) { }
      if (holdMs) statT = setTimeout(function () { try { var ee = byId('v370VoiceStat'); if (ee) { ee.classList.remove('on'); ee.textContent = ''; } } catch (e1) { } }, holdMs);
    } catch (e2) { }
  }
  /* v374: 기울어진 🎤 이모지 대신 깔끔한 단색 라인 SVG 마이크 아이콘 */
  var MIC_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0"/><path d="M12 18v3M8.5 21h7"/></svg>';
  function setBtn(on, busy) {
    var b = byId('v370MicBtn'); if (!b) return setBtn._wanted = { on: !!on, busy: !!busy };
    try { b.classList.toggle('on', !!on); b.classList.toggle('busy', !!busy); } catch (e0) { }
    try { b.classList.add('v374MicSvg'); } catch (e0b) { }
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('aria-label', on ? t('micStop') : t('mic'));
    b.setAttribute('title', on ? t('micStop') : t('mic'));
    if (on) { b.textContent = '■'; try { b.removeAttribute('data-v374-mic'); } catch (e0c) { } }
    else if (busy) { b.textContent = '…'; try { b.removeAttribute('data-v374-mic'); } catch (e0d) { } }
    else { b.innerHTML = MIC_SVG; b.setAttribute('data-v374-mic', '1'); }
    return true;
  }
  function clearTimers() { try { clearTimeout(startTimer); } catch (e0) { } try { clearTimeout(stopTimer); } catch (e1) { } startTimer = 0; stopTimer = 0; }
  function resetSession(keepStat) {
    clearTimers();
    rec = null; listening = false; sawStart = false; finalGot = false;
    setBasic(false);
    setBtn(false, false);
    if (!keepStat) stat('', false, 0);
  }
  function stopRec() {
    if (!rec && !listening) return;
    /* v372: stopListening 만 요청한다 — abort 를 바로 부르면 마지막 결과(srFinal)를 버리게 된다 */
    try { if (rec && typeof rec.stop === 'function') rec.stop(); } catch (e0) { }
    try { clearTimeout(stopTimer); } catch (e1) { }
    stopTimer = setTimeout(function () {
      /* 1.4초 안에 srEnd 가 안 오면 그때 강제 정리(버튼 복구 보장) */
      if (listening || rec) {
        try { if (rec && typeof rec.abort === 'function') rec.abort(); } catch (e2) { }
        resetSession(true);
        stat(t('statDone'), false, 1400);
      }
    }, 1400);
  }
  function applyText(got) {
    try {
      var g = String(got == null ? '' : got).trim();
      if (!g) return false;
      setInput((baseText ? (baseText.replace(/\s+$/, '') + ' ') : '') + g);
      return true;
    } catch (e) { return false; }
  }
  function setInput(txt) {
    var inp = byId('ch3Input'); if (!inp) return;
    inp.value = txt;
    try { inp.dispatchEvent(new Event('input', { bubbles: true })); } catch (e0) { }
  }
  function startRec() {
    var S = SR();
    if (!S) { toast(t('unsupported')); return false; }
    var inp = byId('ch3Input');
    if (!inp) return false;
    try {
      var r = new S();
      try { r.lang = LANG_TAG[lang()] || 'ko-KR'; } catch (eL) { }
      try { r.interimResults = true; } catch (eI) { }
      try { r.continuous = false; } catch (eC) { }
      try { r.maxAlternatives = 1; } catch (eM) { }
      baseText = String(inp.value || '');
      rec = r; listening = true; sawStart = false; finalGot = false; startedAt = Date.now(); lastEngine = '';
      /* v379 ⑤: 0원 기기 인식기 고정 플래그를 켜고 시작한다 */
      setBasic(true);
      r.onresult = function (ev) {
        try {
          var interim = '', finalTxt = '';
          var n = (ev && ev.results && ev.results.length) || 0;
          for (var i = (ev && ev.resultIndex) || 0; i < n; i++) {
            var res = ev.results[i]; if (!res) continue;
            var tx = (res[0] && res[0].transcript) || '';
            if (res.isFinal) finalTxt += tx; else interim += tx;
          }
          var got = String(finalTxt || interim || '').trim();
          if (got) { applyText(got); sawStart = true; stat(t('statListen') + (lastEngine ? (' · ' + lastEngine) : ''), false, 0); }
        } catch (eR) { }
      };
      r.onerror = function (ev) {
        var code = (ev && (ev.error || ev.code)) || '';
        if (code === 'not-allowed' || code === 'service-not-allowed' || code === 'permission') { toast(t('denied')); stat(t('statErr', { c: code }), true, 2600); }
        else if (code === 'no-speech' || code === 'aborted') { stat('', false, 0); }
        else { toast(t('fail')); stat(t('statErr', { c: code || 'other' }), true, 2600); }
        resetSession(true);
      };
      r.onend = function () {
        finishFromEvent('onend');
      };
      r.start();
      setBtn(true, false);
      stat(t('statWait'), false, 0);
      toast('🎤 ' + t('micOn'));
      /* 2.5초 안에 srStart 가 없으면 무응답으로 보고 스스로 정리 */
      try { clearTimeout(startTimer); } catch (eT0) { }
      startTimer = setTimeout(function () {
        if ((listening || rec) && !sawStart) {
          try { if (rec && typeof rec.abort === 'function') rec.abort(); } catch (eA) { }
          resetSession(true);
          stat(t('statNoStart'), true, 3000);
        }
      }, 2500);
      return true;
    } catch (eS) {
      resetSession(true);
      toast(t('fail'));
      stat(t('statErr', { c: 'start' }), true, 2600);
      return false;
    }
  }
  function finishFromEvent(where) {
    if (!listening && !rec && !sawStart) return;
    clearTimers();
    var had = finalGot || sawStart;
    rec = null; listening = false; sawStart = false;
    setBasic(false);
    setBtn(false, false);
    if (finalGot) stat(t('statDone'), false, 1600);
    else if (had) stat('', false, 0);
  }
  function toggle() {
    if (listening || rec) { stopRec(); return false; }
    return startRec();
  }

  /* ---------- 네이티브 STT 이벤트 직접 감시 (NSR.current 가 바뀌어도 결과를 놓치지 않는다) ---------- */
  function onNative(ev, fn) {
    try { window.addEventListener('android:' + ev, function (e) { try { fn((e && e.detail) || {}); } catch (x) { } }); } catch (e0) { }
  }
  function wireNative(){
    onNative('srEngine', function (d) { try { lastEngine = String((d && d.engine) || ''); } catch (e0) { } });
    onNative('srStart', function () {
      if (!(listening || rec)) return;
      sawStart = true;
      try { clearTimeout(startTimer); } catch (e0) { }
      stat(t('statListen') + (lastEngine ? (' · ' + lastEngine) : ''), false, 0);
    });
    onNative('srPartial', function (d) {
      if (!(listening || rec)) return;
      var tx = String((d && d.text) || '').trim(); if (!tx) return;
      sawStart = true;
      applyText(tx);
      stat(t('statListen') + (lastEngine ? (' · ' + lastEngine) : ''), false, 0);
    });
    onNative('srFinal', function (d) {
      if (!(listening || rec || sawStart)) return;
      var tx = String((d && d.text) || '').trim();
      if (tx) { finalGot = true; sawStart = true; applyText(tx); }
      stat(finalGot ? t('statDone') : '', false, 1400);
    });
    onNative('srError', function (d) {
      if (!(listening || rec)) return;
      var code = String((d && d.code) || 'other');
      if (code === 'no-speech' || code === 'aborted') { stat('', false, 0); }
      else if (code === 'not-allowed' || code === 'service-not-allowed' || code === 'permission') { toast(t('denied')); stat(t('statErr', { c: code }), true, 2600); }
      else { stat(t('statErr', { c: code }), true, 2600); }
      resetSession(true);
    });
    onNative('srEnd', function () {
      if (!(listening || rec || sawStart)) return;
      finishFromEvent('srEnd');
    });
  }

  function injectMic() {
    try { injectCss(); } catch (e0) { }
    var st = ch3state();
    if (!st || !st.open || st.view !== 'room') return false;
    var comp = document.querySelector('#ch3App .ch3-composer');
    if (!comp) return false;
    if (byId('v370MicBtn')) { if (listening || rec) setBtn(true, false); return true; }
    var b = document.createElement('button');
    b.type = 'button'; b.id = 'v370MicBtn'; b.className = 'ch3-mic';
    b.setAttribute('aria-label', t('mic')); b.setAttribute('title', t('mic')); b.setAttribute('aria-pressed', 'false');
    b.className = 'ch3-mic v374MicSvg';
    b.innerHTML = MIC_SVG; b.setAttribute('data-v374-mic', '1');
    b.addEventListener('click', function (ev) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
      toggle();
    }, false);
    var send = comp.querySelector('.ch3-send');
    if (send && send.parentNode === comp) comp.insertBefore(b, send); else comp.appendChild(b);
    if (listening || rec) setBtn(true, false);
    return true;
  }

  /* afterRender 훅 — ch3-messenger render() 끝에서 불리는 jb347Ch3.afterRender 를 감싼다 */
  function hookAfterRender() {
    try {
      var j = window.jb347Ch3;
      if (j && typeof j.afterRender === 'function' && !j.afterRender.__v370vwrap) {
        var orig = j.afterRender;
        var w = function () { var r = orig.apply(this, arguments); try { injectMic(); } catch (e) { } return r; };
        w.__v370vwrap = true;
        j.afterRender = w;
        return true;
      }
    } catch (e0) { }
    return false;
  }
  /* 음성 버튼이 없는 틈(다른 경로로 다시 그린 경우)을 채운다 */
  function tick() {
    try { if (typeof window.v338PollSkip === 'function' && window.v338PollSkip('v370Voice')) return; } catch (eP) { }
    try { hookAfterRender(); } catch (e0) { }
    var st = ch3state();
    if (!st || !st.open) { lastSig = ''; return; }
    if (st.view === 'room') {
      var sig = String(st.roomId || '');
      if (sig !== lastSig || !byId('v370MicBtn')) { lastSig = sig; try { injectMic(); } catch (e1) { } }
      if (listening || rec) { try { setBtn(true, false); } catch (e2) { } }
    } else lastSig = '';
  }
  function stopVoice() { if (listening || rec) stopRec(); }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { wireNative(); } catch (eN) { }
    try { hookAfterRender(); } catch (e1) { }
    try { setTimeout(hookAfterRender, 800); setTimeout(hookAfterRender, 2200); } catch (e2) { }
    try { setInterval(tick, 450); } catch (e3) { }
  }
  try {
    if (typeof window !== 'undefined') {
      window.jb370Voice = {
        version: VERSION, inject: injectMic, toggle: toggle, start: startRec, stop: stopRec, stopVoice: stopVoice,
        isListening: function () { return !!(listening || rec); }, status: function () { var e = byId('v370VoiceStat'); return e ? String(e.textContent || '') : ''; },
        t: t, T: T, langTag: function () { return LANG_TAG[lang()] || 'ko-KR'; }
      };
    }
  } catch (eW) { }
  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, false);
    else init();
  } catch (eI) { }
})();
