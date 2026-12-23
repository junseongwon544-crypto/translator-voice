/* =====================================================================
   v335 🎙 자동모드 JS 타이머 OFF(Deepgram 연결 시) · 비상 8000ms 안전망 · 진단 v335
     ① Deepgram 연결 중(온라인 자동모드)에는 JS 확정 타이머(gatherTimer/armDialogSilence)가
        아예 걸리지 않는다 — 말 끝은 Deepgram 서버 endpointing(1.0~1.4초)의 speech_final 이 100% 판정.
        index.html dialogSilenceMs 가 window.v335Ms() → 8000 을 돌려주고,
        armDialogSilence 가 window.v335Off() 가 true 면 타이머를 걸지 않는다.
     ② 오프라인 Whisper · 네트워크 비상 · 구글 인식기 · 웹(브라우저)에서는
        8000ms JS 안전망이 그대로 걸려 영원히 멈추지 않는다.
     ③ 네이티브 setSilenceMs(8000) 보호 — 8000 은 Deepgram endpointing 으로 넘기지 않는다.
        자동모드 폰 마이크 1000ms · 이어폰(A2DP) 연결 시 1400ms 로 바꿔 넘긴다
        (v333 2500→1000 · v334 3600→1400 래퍼 위에 한 겹 더 · 다른 값은 그대로 통과).
     ④ 네이티브 엔진 알림 srEngine(deepgram|whisper|google) 을 듣고, 없으면
        isDeepgramFirst · hasDeepgramKey · isOnline 로 추정한다.
   ===================================================================== */
(function(){
  'use strict';
  var SAFETY_MS = 8000;
  var DG_PHONE_MS = 1000;
  var DG_EAR_MS = 1400;
  var engine = '';          /* 마지막 네이티브 인식 엔진 (srEngine 이벤트) */
  var hooked = false;

  function heurDeepgram(){
    try{
      var A = window.AndroidNative;
      if(!A || !A.ok) return false;
      if(typeof A.isDeepgramFirst === 'function' && !A.isDeepgramFirst()) return false;
      if(typeof A.hasDeepgramKey === 'function' && !A.hasDeepgramKey()) return false;
      var B = window.AndroidBridge;
      if(B && typeof B.isOnline === 'function'){
        try{ if(!B.isOnline()) return false; }catch(e0){}
      }
      return true;
    }catch(e){ return false; }
  }
  function isDeepgram(){
    try{
      if(engine) return engine === 'deepgram';
      return heurDeepgram();
    }catch(e){ return false; }
  }
  function earbud(){
    try{ return !!(window.v318 && typeof window.v318.earbudConnected === 'function' && window.v318.earbudConnected()); }catch(e){ return false; }
  }
  function hook(){
    try{
      if(hooked) return true;
      if(typeof window.__jbOn !== 'function') return false;
      window.__jbOn('srEngine', function(d){
        try{ engine = String((d && d.engine) || ''); }catch(e){}
      });
      hooked = true;
      return true;
    }catch(e){ return false; }
  }
  function wrapSilence(){
    try{
      var n = window.AndroidNative;
      if(!n || typeof n.setSilenceMs !== 'function' || n.__v335SilenceWrap) return false;
      var orig = n.setSilenceMs;
      n.setSilenceMs = function(ms){
        var v = parseInt(ms, 10);
        if(!isFinite(v)) v = 700;
        if(v === SAFETY_MS) v = earbud() ? DG_EAR_MS : DG_PHONE_MS;   /* 8000 은 네이티브 endpointing 으로 보내지 않는다 */
        try{ return orig.call(n, v); }catch(e){}
      };
      n.__v335SilenceWrap = true;
      return true;
    }catch(e){ return false; }
  }

  try{
    if(typeof window !== 'undefined'){
      window.v335Ms = function(){ return SAFETY_MS; };
      window.v335Off = function(){ return isDeepgram(); };
      window.jb335 = {
        version: 335, SAFETY_MS: SAFETY_MS, DG_PHONE_MS: DG_PHONE_MS, DG_EAR_MS: DG_EAR_MS,
        ms: function(){ return SAFETY_MS; }, off: function(){ return isDeepgram(); },
        isDeepgram: isDeepgram, heurDeepgram: heurDeepgram, earbud: earbud,
        engine: function(){ return engine; },
        hook: hook, wrapSilence: wrapSilence
      };
    }
  }catch(eW){}

  try{
    hook();
    wrapSilence();
    if(typeof document !== 'undefined' && document.addEventListener){
      document.addEventListener('DOMContentLoaded', function(){ try{ hook(); wrapSilence(); }catch(e){} });
    }
    try{ setInterval(function(){ if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v335Poll')) return; wrapSilence(); hook(); }, 1500); }catch(eI){}
  }catch(eInit){}
})();
