/* =====================================================================
   v370 🎤 BeeChat 음성 타이핑 — 입력창(composer)에 🎤 토글 버튼
   ---------------------------------------------------------------------
   · 대화방 입력줄(.ch3-composer)에 🎤 버튼(#v370MicBtn)을 붙인다 (v370-beechat.js · afterRender 훅).
   · 누르면 앱이 이미 쓰는 STT(window.SpeechRecognition → 앱은 AndroidBridge.startListening →
     Deepgram/기기 인식기, 웹은 브라우저 음성인식)로 말을 받아 적어 입력창(#ch3Input)에 넣는다.
     · 받아쓰는 동안은 중간 글이 입력창에 바로 올라가고, 말이 끝나면 최종 글이 남아 전송할 수 있다.
     · 첫 탭에서 마이크 권한이 없으면 네이티브가 권한 창을 띄운다(srError not-allowed → 안내 토스트).
   · 7개 국어 문구 · 다시 누르면 정지. index.html 무증가(v347-gems.js v370-loader).
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb370Voice) return;
  var VERSION = 371;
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
    mic: { ko: '음성 입력', en: 'Voice typing', ja: '音声入力', zh: '语音输入', th: 'ป้อนข้อความด้วยเสียง', vi: 'Nhập bằng giọng nói', es: 'Dictado por voz' },
    micOn: { ko: '듣고 있어요… 말해 주세요', en: 'Listening… speak now', ja: '聞いています…話してください', zh: '正在听…请说', th: 'กำลังฟัง… พูดได้เลย', vi: 'Đang nghe… hãy nói', es: 'Escuchando… habla ahora' },
    micStop: { ko: '음성 입력 정지', en: 'Stop voice typing', ja: '音声入力を停止', zh: '停止语音输入', th: 'หยุดป้อนข้อความด้วยเสียง', vi: 'Dừng nhập giọng nói', es: 'Detener dictado' },
    denied: { ko: '마이크 권한을 허용해 주세요', en: 'Please allow microphone permission', ja: 'マイクの権限を許可してください', zh: '请允许麦克风权限', th: 'โปรดอนุญาตสิทธิ์ไมโครโฟน', vi: 'Hãy cho phép quyền micrô', es: 'Permite el permiso del micrófono' },
    unsupported: { ko: '이 기기에서는 음성 입력을 쓸 수 없어요', en: 'Voice typing is not available on this device', ja: 'この端末では音声入力を使えません', zh: '此设备无法使用语音输入', th: 'อุปกรณ์นี้ใช้การป้อนข้อความด้วยเสียงไม่ได้', vi: 'Thiết bị này không hỗ trợ nhập bằng giọng nói', es: 'El dictado por voz no está disponible en este dispositivo' },
    fail: { ko: '음성 인식을 하지 못했어요 · 다시 눌러 주세요', en: 'Voice recognition failed · please tap again', ja: '音声認識できませんでした · もう一度押してください', zh: '语音识别失败 · 请再按一次', th: 'รู้จำเสียงไม่สำเร็จ · โปรดกดอีกครั้ง', vi: 'Nhận dạng giọng nói thất bại · hãy nhấn lại', es: 'No se pudo reconocer la voz · pulsa otra vez' }
  };
  function t(k) { var row = T[k]; return row ? String(row[lang()] || row.en || row.ko || k) : k; }
  function toast(msg) {
    try { var mm = window.JB_CH3_MESSENGER; if (mm && mm.toast) { mm.toast(msg); return; } } catch (e0) { }
    try { if (window.v215Toast) { window.v215Toast(msg); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') window.toast(msg); } catch (e2) { }
  }
  var LANG_TAG = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', th: 'th-TH', vi: 'vi-VN', es: 'es-ES' };
  function SR() { try { return window.SpeechRecognition || window.webkitSpeechRecognition || null; } catch (e) { return null; } }
  function byId(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function ch3state() { try { return window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState ? window.JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }

  var rec = null, listening = false, baseText = '', lastSig = '';

  function injectCss() {
    try {
      if (byId('v370VoiceCss')) return;
      var st = document.createElement('style'); st.id = 'v370VoiceCss';
      st.textContent =
        '#ch3App .ch3-composer .ch3-mic{flex:none;width:42px;height:42px;min-width:42px;border-radius:50%;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-surface2,#F6F7F9);color:var(--v-text,#111318);font-size:18px;line-height:1;display:inline-flex;align-items:center;justify-content:center;padding:0;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .ch3-composer .ch3-mic.on{background:#D92D20;border-color:#8F1D15;color:#fff;box-shadow:0 0 0 3px rgba(217,45,32,.25)}' +
        '#ch3App .ch3-composer .ch3-mic.busy{background:var(--v-accent,#FFD43B);border-color:var(--v-accent-ink,#171200);color:#171200}' +
        '#ch3App .ch3-composer .ch3-mic:disabled{opacity:.5}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function setBtn(on, busy) {
    var b = byId('v370MicBtn'); if (!b) return;
    try { b.classList.toggle('on', !!on); b.classList.toggle('busy', !!busy); } catch (e0) { }
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('aria-label', on ? t('micStop') : t('mic'));
    b.setAttribute('title', on ? t('micStop') : t('mic'));
    b.textContent = on ? '■' : (busy ? '…' : '🎤');
  }
  function stopRec() {
    try { if (rec && typeof rec.stop === 'function') rec.stop(); } catch (e0) { }
    try { if (rec && typeof rec.abort === 'function') rec.abort(); } catch (e1) { }
  }
  function setInput(txt) {
    var inp = byId('ch3Input'); if (!inp) return;
    inp.value = txt;
    try { inp.dispatchEvent(new Event('input', { bubbles: true })); } catch (e0) { }
    try { if (typeof inp.focus === 'function') inp.focus(); } catch (e1) { }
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
      rec = r; listening = true;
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
          if (got) setInput((baseText ? (baseText.replace(/\s+$/, '') + ' ') : '') + got);
        } catch (eR) { }
      };
      r.onerror = function (ev) {
        var code = (ev && (ev.error || ev.code)) || '';
        if (code === 'not-allowed' || code === 'service-not-allowed' || code === 'permission') toast(t('denied'));
        else if (code === 'no-speech' || code === 'aborted') { /* 조용히 */ }
        else toast(t('fail'));
      };
      r.onend = function () {
        rec = null; listening = false; setBtn(false, false);
      };
      r.start();
      setBtn(true, false);
      toast('🎤 ' + t('micOn'));
      return true;
    } catch (eS) {
      rec = null; listening = false; setBtn(false, false);
      toast(t('fail'));
      return false;
    }
  }
  function toggle() {
    if (listening || rec) { stopRec(); return false; }
    return startRec();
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
    b.textContent = '🎤';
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
    try { hookAfterRender(); } catch (e1) { }
    try { setTimeout(hookAfterRender, 800); setTimeout(hookAfterRender, 2200); } catch (e2) { }
    try { setInterval(tick, 450); } catch (e3) { }
  }
  try {
    if (typeof window !== 'undefined') {
      window.jb370Voice = {
        version: VERSION, inject: injectMic, toggle: toggle, start: startRec, stop: stopRec, stopVoice: stopVoice,
        isListening: function () { return !!(listening || rec); }, t: t, T: T, langTag: function () { return LANG_TAG[lang()] || 'ko-KR'; }
      };
    }
  } catch (eW) { }
  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, false);
    else init();
  } catch (eI) { }
})();
