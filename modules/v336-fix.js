/* =====================================================================
   v336 🛠 7건 수정 보조 (신규 모듈 · index.html 크기 보호)
     ① 핸즈프리 「⏹️ 번역 정지」 클릭 → 소리 정지 후 마이크 즉시 재오픈
        · stopSpeak 경로 확인 + v256EarSetBusy/발화 상태 해제(jb318.earBusyOff) → v221EarKick(0)
        · 자동모드면 dialogStart(true 아님) 즉시 · v318.touch() 로 lastActivityAt 갱신
     ②③ 대기 배너(#v327PauseBanner) 1회 탭 → 무조건 즉시 재개 (이어폰 터치 설정과 무관)
        · pointerdown/touchstart + click 이중 안전 · 시각적 CTA 「▶ 재개」 알약 추가
     ⑦ 수동 모드 두근거림 분리 — 1탭 말하기 활성 시 누르고 말하기 버튼(과 라벨) 가만히,
        누르고 말하기 활성 시 1탭 말하기 버튼 가만히 (활성 버튼만 pulse)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var TAP_NO_BEAT = 'v336noBeat';
  var lastBannerTapAt = 0;

  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function uiLang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function resumeLabel(){
    try{
      if(window.v318 && window.v318.T && window.v318.T.resumeBtn){
        return window.v318.T.resumeBtn[uiLang()] || window.v318.T.resumeBtn.ko || '▶ 재개';
      }
    }catch(e){}
    return '▶ 재개';
  }
  function injectCss(){
    try{
      if(el('v336Style')) return true;
      var st = document.createElement('style');
      st.id = 'v336Style';
      st.textContent =
        /* ②③ 대기 배너 — 1회 탭 즉시 반응 · CTA 알약으로 명확하게 */
        '#v327PauseBanner{touch-action:manipulation;-webkit-tap-highlight-color:transparent;transition:transform .08s ease,box-shadow .15s ease}' +
        '#v327PauseBanner:active{transform:translate(-50%,-50%) scale(.975)}' +
        '#v327PauseBanner .v336pbGo{margin-top:6px;display:inline-flex;align-items:center;justify-content:center;padding:11px 26px;border-radius:999px;background:var(--accent,#FF6A18);color:#fff;font-size:17px;font-weight:900;line-height:1.2;letter-spacing:.2px;box-shadow:0 6px 20px rgba(255,106,24,.45);pointer-events:none;animation:v336go 1.4s ease-in-out infinite}' +
        '@keyframes v336go{0%,100%{transform:scale(1)}50%{transform:scale(1.045)}}' +
        /* ⑦ 두근거림 분리 — 활성 버튼만 pulse */
        '.mic.v336noBeat,.mic.v336noBeat.listening,.mic.v336noBeat.holding,.mic.v336noBeat .jb-heartbeat,.mic.v334tap.v336noBeat{animation:none !important}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ②③ 대기 배너 무조건 1탭 재개 ---------- */
  function bannerTap(){
    var now = nowMs();
    if(now - lastBannerTapAt < 80) return true;   /* 같은 탭의 중복 이벤트만 거른다 */
    lastBannerTapAt = now;
    var v = window.v318;
    if(!v) return false;
    try{
      if(typeof v.isPaused === 'function' && v.isPaused()){ v.resume(); return true; }
      if(typeof v.appReturn === 'function' && v.appReturn() && typeof v.startFromAppReturn === 'function'){ v.startFromAppReturn(); return true; }
    }catch(e){}
    return false;
  }
  function ensureBannerCta(){
    try{
      var b = el('v327PauseBanner');
      if(!b) return false;
      var lab = resumeLabel();
      var go = null;
      var ch = b.children || [];
      for(var i = 0; i < ch.length; i++){ if(ch[i] && ch[i].className === 'v336pbGo'){ go = ch[i]; break; } }
      if(!go && b.appendChild && document.createElement){
        go = document.createElement('div');
        go.className = 'v336pbGo';
        go.setAttribute('aria-hidden', 'true');
        b.appendChild(go);
      }
      if(go && go.textContent !== lab) go.textContent = lab;
      if(b.__v336Bound !== true){
        b.__v336Bound = true;
        var evName = (typeof window !== 'undefined' && window.PointerEvent) ? 'pointerdown' : 'touchstart';
        try{ b.addEventListener(evName, function(ev){ bannerTap(); }, true); }catch(e0){}
        try{ b.addEventListener('click', function(ev){ bannerTap(); }, false); }catch(e1){}
      }
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ① ⏹️ 정지 클릭 → 핸즈프리 마이크 즉시 재오픈 ---------- */
  function afterStopTap(){
    try{
      var st = (window.jb318 && typeof window.jb318.st === 'function') ? window.jb318.st() : null;
      if(!st || !(st.earOn || st.dialogOn)) return false;
      var v = window.v318;
      if(v && typeof v.touch === 'function') v.touch();
      if(v && typeof v.isPaused === 'function' && v.isPaused() && typeof v.resume === 'function') v.resume();
      if(st.earOn){
        try{ if(window.jb318 && typeof window.jb318.earBusyOff === 'function') window.jb318.earBusyOff(); }catch(e0){}
        try{ if(window.jb318 && typeof window.jb318.v221EarKick === 'function') window.jb318.v221EarKick(0); }catch(e1){}
      } else if(st.dialogOn){
        try{ if(window.jb318 && typeof window.jb318.dialogStart === 'function') window.jb318.dialogStart(false); }catch(e2){}
      }
      return true;
    }catch(e){ return false; }
  }
  function bindStopTap(){
    try{
      if(typeof document === 'undefined' || !document || !document.addEventListener || document.__v336StopBound) return false;
      document.__v336StopBound = true;
      document.addEventListener('click', function(ev){
        var t = ev && ev.target;
        var btn = null;
        try{ btn = (t && t.closest) ? t.closest('#stopSpeakBtn') : null; }catch(e0){ btn = null; }
        if(btn) afterStopTap();
      }, false);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ⑦ 수동 모드 두근거림 분리 ---------- */
  function hasCls(node, name){ try{ return !!(node && node.classList && node.classList.contains(name)); }catch(e){ return false; } }
  function setNoBeat(node, on){
    try{
      if(!node || !node.classList) return;
      if(on && !node.classList.contains(TAP_NO_BEAT)) node.classList.add(TAP_NO_BEAT);
      else if(!on && node.classList.contains(TAP_NO_BEAT)) node.classList.remove(TAP_NO_BEAT);
    }catch(e){}
  }
  function syncBeat(){
    try{
      var tapNow = (typeof window.jb334TW === 'function') ? window.jb334TW() : null;
      var m1 = el('micBtn'), m2 = el('micBtn2');
      var t1 = el('v334TapSrc'), t2 = el('v334TapTgt');
      var tapOn = !!tapNow;
      var pttOn = hasCls(m1, 'holding') || hasCls(m1, 'listening') || hasCls(m2, 'holding') || hasCls(m2, 'listening');
      setNoBeat(m1, tapOn);
      setNoBeat(m2, tapOn);
      if(tapOn){
        var l1 = el('micLabel'), l2 = el('micLabel2');
        try{ if(l1 && l1.classList) l1.classList.remove('jb-heartbeat'); }catch(e0){}
        try{ if(l2 && l2.classList) l2.classList.remove('jb-heartbeat'); }catch(e1){}
      }
      var blockTap = pttOn && !tapOn;
      setNoBeat(t1, blockTap);
      setNoBeat(t2, blockTap);
      return !!(tapOn || pttOn);
    }catch(e){ return false; }
  }

  function tick(){
    if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v336Tick')) return;
    try{ injectCss(); }catch(e0){}
    try{ ensureBannerCta(); }catch(e1){}
    try{ bindStopTap(); }catch(e2){}
    try{ syncBeat(); }catch(e3){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ bindStopTap(); }catch(e1){}
    tick();
    try{ setInterval(tick, 1000); }catch(e2){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb336 = {
        version: 336,
        afterStopTap: afterStopTap,
        bannerTap: bannerTap,
        syncBeat: syncBeat,
        ensureBannerCta: ensureBannerCta,
        tick: tick,
        TAP_NO_BEAT: TAP_NO_BEAT
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
