/* =====================================================================
   v341 🏁 번역기 최종 마감 — UI·안전 보조 (index.html 크기 한도 때문에 별도 모듈)
     ④ 🇰🇷 국기 언어 알약 안으로 — 오른쪽 따로 나온 #dialogSwitch(태극기/차례 버튼) 숨김
        · #srcBtn · #tgtBtn 알약 안(#srcLabel/#tgtLabel 앞)에 각 언어 국기 span 을 넣고
          jb318.st() 의 sl·tl 로 지금 언어 국기를 따라가게 한다 (자동 감지는 🌐)
        · paintLangs 가 라벨 글씨만 바꿔도 MutationObserver 로 바로 따라간다 (tick 백업)
     ⑤ ⇄(#swapBtn) 안내 토스트 — 원래 핸들러가 바꾼 결과를 보고 현재 상태에 맞는 짧은 알림 (7개 국어)
        · 수동(일반) 모드 → 「언어를 맞바꿨어요」
        · 자동 모드 autoTurn ON → 「차례 자동교대 켜짐 (번갈아 말하기)」
        · 자동 모드 autoTurn OFF → 「차례 자동교대 꺼짐 (한 방향으로만 말하기)」
     ⑥ 상단 헤더 — 📥 오프라인팩(#proBtn) 칩과 June bee / TRAVEL VOICE 로고가 겹치지 않게
        · #proBtn 왼쪽 여백 6px · .jbtag 넘치면 말줄임(ellipsis) · 좁은 폭에서 태그 자간 축소
     ③-보조 📺 화면 켜짐 유지(KEEP_SCREEN_ON) — 자동 대화(마주 보고 대화) 중에만 화면이 꺼지지 않게
        AndroidBridge.setKeepScreenOn(true/false) — 앱(네이티브)에 이 다리가 있으면 부르고, 웹에서는 아무 일도 않는다
        (모드 전환 직후 v337 이 window.v341KeepScreen() 을 직접 불러 즉시 재확보)
     ②-보조 🔒 켜놓기 가드 — 켜놓기 중이면 자동 대화가 되살아나거나 v177 예약이 남지 않게 tick 에서 점검
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var T = {
    swapManual: { ko:'언어를 맞바꿨어요', en:'Languages swapped', ja:'言語を入れ替えました', zh:'已切换语言', th:'สลับภาษาแล้ว', vi:'Đã đổi ngôn ngữ', es:'Idiomas intercambiados', ru:'Языки поменяны местами' },
    swapAutoOn: { ko:'차례 자동교대 켜짐 (번갈아 말하기)', en:'Auto turn-taking ON (alternate speaking)', ja:'ターン自動切替 オン（交互に話す）', zh:'自动轮换已开启（交替说话）', th:'สลับเทิร์นอัตโนมัติ เปิด (พูดสลับกัน)', vi:'Tự động đổi lượt BẬT (nói luân phiên)', es:'Cambio automático ACTIVADO (hablar por turnos)', ru:'Автоматическое изменение очереди включено (альтернативный разговор)' },
    swapAutoOff: { ko:'차례 자동교대 꺼짐 (한 방향으로만 말하기)', en:'Auto turn-taking OFF (one direction only)', ja:'ターン自動切替 オフ（一方向だけ話す）', zh:'自动轮换已关闭（只单向说话）', th:'สลับเทิร์นอัตโนมัติ ปิด (พูดทางเดียวเท่านั้น)', vi:'Tự động đổi lượt TẮT (chỉ nói một chiều)', es:'Cambio automático DESACTIVADO (solo una dirección)', ru:'Автоматический поворот выключен (только в одном направлении)' }
  };
  var KEEP_REASSERT_MS = 3000;
  var keepLast = null, keepAt = 0, tickN = 0;

  function el(id){ try{ return (typeof document !== 'undefined' && document && document.getElementById) ? document.getElementById(id) : null; }catch(e){ return null; } }
  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function lsGet(k){ try{ return window.localStorage.getItem(k); }catch(e){ return null; } }
  function langNow(){
    var l = 'ko';
    try{ l = String(lsGet('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function tr(k){
    var e = T[k] || {};
    return e[langNow()] || e.ko || e.en || '';
  }
  function toast(msg){
    try{ if(window.jb318 && typeof window.jb318.toast === 'function'){ window.jb318.toast(msg); return true; } }catch(e0){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return true; } }catch(e2){}
    try{ if(window.jb339 && typeof window.jb339.toast === 'function'){ window.jb339.toast(msg); return true; } }catch(e3){}
    return false;
  }
  function stNow(){
    try{ if(window.jb318 && typeof window.jb318.st === 'function') return window.jb318.st() || null; }catch(e){}
    return null;
  }

  /* ---------- CSS (④ ⑥) ---------- */
  function injectCss(){
    try{
      if(el('v341Style')) return true;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var st = document.createElement('style');
      st.id = 'v341Style';
      st.textContent =
        /* ④ 오른쪽 따로 나온 태극기/차례 버튼(#dialogSwitch) 숨김 — 국기는 각 언어 알약 안으로 */
        '#dialogSwitch{display:none !important}' +
        '.v341flag{display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;font-size:15px;line-height:1;margin-right:-2px}' +
        '#srcBtn .v341flag,#tgtBtn .v341flag{font-size:15px!important}' +
        /* ⑥ 상단 헤더 — 오프라인팩 칩(#proBtn)과 June bee / TRAVEL VOICE 로고 겹침 방지 */
        '.brandline > #proBtn{margin-left:6px !important}' +
        '.brandline .jblogo > .jbtag{display:inline-block !important;max-width:100% !important;box-sizing:border-box;overflow:hidden !important;text-overflow:ellipsis !important;white-space:nowrap !important}' +
        '@media (max-width:430px){.brandline .jblogo{gap:1px 5px !important}.brandline .jblogo > .jbtag{font-size:6.8px !important;letter-spacing:.3px !important;padding:1px 4px !important}}' +
        '@media (max-width:360px){.brandline .jblogo > .jbtag{font-size:6.4px !important;letter-spacing:.1px !important}.brandline > #proBtn{margin-left:4px !important}}';
      (document.head || document.documentElement || document.body).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ④ 국기 알약 안으로 ---------- */
  function flagFor(code){
    if(!code || code === 'auto') return '🌐';
    try{
      if(window.jb318 && typeof window.jb318.langInfo === 'function'){
        var info = window.jb318.langInfo(code);
        if(info && info.fl) return String(info.fl);
      }
    }catch(e){}
    return '🌐';
  }
  function ensureFlags(){
    try{
      var ids = [['srcBtn', 'srcLabel', 'v341SrcFlag'], ['tgtBtn', 'tgtLabel', 'v341TgtFlag']];
      var made = false;
      for(var i = 0; i < ids.length; i++){
        var btn = el(ids[i][0]), lab = el(ids[i][1]), fl = el(ids[i][2]);
        if(!btn || !lab) continue;
        if(!fl && document.createElement){
          fl = document.createElement('span');
          fl.id = ids[i][2]; fl.className = 'v341flag';
          fl.setAttribute('aria-hidden', 'true');
          fl.textContent = '🌐';
          if(lab.parentNode === btn) btn.insertBefore(fl, lab);
          else btn.appendChild(fl);
          made = true;
        }
        if(btn.setAttribute && btn.getAttribute('aria-hidden') !== 'true'){
          /* 국기 span 은 장식 — 스크린리더는 라벨만 읽는다 */
          try{ fl.setAttribute('aria-hidden', 'true'); }catch(eA){}
        }
      }
      return made;
    }catch(e){ return false; }
  }
  function syncFlags(){
    try{
      ensureFlags();
      var s = stNow();
      /* v353: 자동 번역 직후 방향 라벨(v310)이 글씨를 바꿔도 국기가 엇갈리지 않게
         — 국기는 sl·tl 대신 화면에 보이는 라벨 글씨에서 읽는다 (없으면 예전처럼 sl·tl) */
      var a = el('v341SrcFlag'), b = el('v341TgtFlag');
      var slL = el('srcLabel'), tlL = el('tgtLabel');
      var fs, ft;
      if(typeof window.jb353FlagForLabel === 'function'){
        fs = window.jb353FlagForLabel(slL ? slL.textContent : '', s ? s.sl : '');
        ft = window.jb353FlagForLabel(tlL ? tlL.textContent : '', s ? s.tl : '');
      } else {
        fs = flagFor(s ? s.sl : ''); ft = flagFor(s ? s.tl : '');
      }
      if(a && a.textContent !== fs) a.textContent = fs;
      if(b && b.textContent !== ft) b.textContent = ft;
      return fs + '|' + ft;
    }catch(e){ return ''; }
  }
  var flagObs = null;
  function observeLabels(){
    try{
      if(flagObs || typeof MutationObserver !== 'function') return false;
      var sl = el('srcLabel'), tl = el('tgtLabel');
      if(!sl || !tl) return false;
      flagObs = new MutationObserver(function(){ try{ syncFlags(); }catch(e){} });
      flagObs.observe(sl, { childList:true, characterData:true, subtree:true });
      flagObs.observe(tl, { childList:true, characterData:true, subtree:true });
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ⑤ ⇄ 안내 토스트 ---------- */
  function swapToast(){
    try{
      var s = stNow();
      var sb = el('swapBtn');
      var msg;
      if(s && s.dialogOn){
        var fixed = !!(sb && sb.classList && sb.classList.contains('fixed'));   /* v300: 고정 = autoTurn OFF */
        msg = tr(fixed ? 'swapAutoOff' : 'swapAutoOn');
      } else {
        msg = tr('swapManual');
      }
      return toast(msg);
    }catch(e){ return false; }
  }
  function wireSwap(){
    try{
      var sb = el('swapBtn');
      if(!sb || sb.__v341Swap) return false;
      sb.__v341Swap = true;
      /* 원래 jbWire('swapBtn','click', …) 핸들러 뒤에 실행된다 — 바뀐 뒤 상태를 보고 안내 */
      sb.addEventListener('click', function(){ swapToast(); });
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ③-보조 화면 켜짐 유지 (KEEP_SCREEN_ON) ---------- */
  function bridgeSetKeep(on){
    try{
      var B = window.AndroidBridge;
      if(B && typeof B.setKeepScreenOn === 'function'){ B.setKeepScreenOn(!!on); return true; }
    }catch(e0){}
    try{
      var A = window.AndroidNative;
      if(A && typeof A.setKeepScreenOn === 'function'){ A.setKeepScreenOn(!!on); return true; }
    }catch(e1){}
    return false;
  }
  function keepWant(){
    var s = stNow();
    var dlg = !!(s && s.dialogOn);
    var paused = false;
    try{ if(window.jb318 && typeof window.jb318.isPaused === 'function') paused = !!window.jb318.isPaused(); }catch(e0){}
    var hid = false;
    try{ hid = !!(typeof document !== 'undefined' && document && document.hidden); }catch(e1){}
    return !!(dlg && !paused && !hid);
  }
  function v341KeepScreen(force){
    try{
      var want = keepWant();
      var now = nowMs();
      if(!force && keepLast === want){
        /* 켜 둬야 할 때는 가끔 다시 한 번 확인해 준다 (다른 경로가 창 플래그를 건드렸을 때 재확보) */
        if(want && (now - keepAt) >= KEEP_REASSERT_MS){ keepAt = now; bridgeSetKeep(true); }
        return want;
      }
      keepLast = want; keepAt = now;
      bridgeSetKeep(want);
      return want;
    }catch(e){ return false; }
  }

  /* ---------- ②-보조 켜놓기 가드 ---------- */
  function lockGuard(){
    try{
      var lk = (window.jb318 && typeof window.jb318.lockState === 'function') ? window.jb318.lockState() : null;
      if(!lk || !lk.on) return false;
      var s = stNow();
      if(s && s.dialogOn && typeof window.jb318.stopDialog === 'function') window.jb318.stopDialog();
      if(window.jb177 && typeof window.jb177.state === 'function' && window.jb177.state().resume && typeof window.jb177.stopAuto === 'function') window.jb177.stopAuto('v341-lock', false);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- tick ---------- */
  function tick(){
    if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v341Tick')) return false;
    try{ injectCss(); }catch(e0){}
    try{ ensureFlags(); }catch(e1){}
    try{ syncFlags(); }catch(e2){}
    try{ wireSwap(); }catch(e3){}
    try{ observeLabels(); }catch(e4){}
    try{ lockGuard(); }catch(e5){}
    try{ v341KeepScreen(false); }catch(e6){}
    return true;
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureFlags(); }catch(e1){}
    try{ syncFlags(); }catch(e2){}
    try{ wireSwap(); }catch(e3){}
    try{ observeLabels(); }catch(e4){}
    try{ v341KeepScreen(true); }catch(e5){}
    try{ tick(); }catch(e6){}
    try{
      if(typeof document !== 'undefined' && document && document.addEventListener){
        document.addEventListener('visibilitychange', function(){ try{ v341KeepScreen(true); }catch(e){} });
      }
    }catch(e7){}
    try{ setInterval(function(){ tickN++; tick(); }, 1000); }catch(e8){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.v341KeepScreen = v341KeepScreen;
      window.v341SwapToast = swapToast;
      /* v357 ⑰: v341-qr-share.js 의 window.jb341(makeMatrix·draw 등)를 덮어쓰지 않게 합친다 — QR 그림이 글자 폴백으로 깨지던 원인 */
      window.jb341 = Object.assign(window.jb341 || {}, {
        version: 373,
        tick: tick, init: init,
        injectCss: injectCss, ensureFlags: ensureFlags, syncFlags: syncFlags, flagFor: flagFor,
        swapToast: swapToast, wireSwap: wireSwap,
        keepScreen: v341KeepScreen, keepWant: keepWant, bridgeSetKeep: bridgeSetKeep,
        lockGuard: lockGuard,
        T: T, LANGS: LANGS, KEEP_REASSERT_MS: KEEP_REASSERT_MS,
        _stateKeep: function(){ return { keepLast: keepLast, keepAt: keepAt, tickN: tickN }; }
      });
    }
  }catch(eW){}

  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
