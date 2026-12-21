(function(){
  /* ================================================================
     v313 ⚡ 성능 대청소 — 공용 유틸
       · v313Hidden(name)   — document.hidden 이면 true + 스킵 횟수 기록(진단·테스트용)
       · v313Skip(name)     — 스킵 기록만
       · v313Idle(fn, ms)   — requestIdleCallback(없으면 setTimeout 60ms) 로 첫 화면 뒤로 분산
       · v313Debounce(fn,ms)— 연속 변경을 한 번만 실행 (MutationObserver 폭주 방지)
       · window.v313Perf    — 진단 API (skips · skipTotal · reset · hidden · idle · debounce)
     modules/*.js 가 런타임에 전역 v313Hidden / v313Idle / v313Debounce 를 호출한다.
     (단독 실행 검사에서는 정의가 없어도 기존 동작 그대로 진행된다)
     ================================================================ */
  var skips = {}, skipTotal = 0, lastSkip = '';
  function v313DocHidden(){
    try{ return !!(typeof document !== 'undefined' && document && document.hidden); }catch(e){ return false; }
  }
  function v313Skip(name){
    var k = String(name || '');
    skips[k] = (skips[k] || 0) + 1;
    skipTotal++;
    lastSkip = k;
    try{
      if(typeof window !== 'undefined'){
        window.__v313Skips = skipTotal;
        window.__v313SkipLast = lastSkip;
      }
    }catch(e){}
    return true;
  }
  function v313Hidden(name){
    if(!v313DocHidden()) return false;
    v313Skip(name);
    return true;
  }
  function v313Idle(fn, timeout){
    try{
      if(typeof requestIdleCallback === 'function'){
        return requestIdleCallback(function(){ try{ fn(); }catch(e){} }, { timeout: Math.max(100, Number(timeout) || 1200) });
      }
    }catch(e0){}
    try{ return setTimeout(function(){ try{ fn(); }catch(e){} }, 60); }catch(e1){ return 0; }
  }
  function v313Debounce(fn, ms){
    var t = 0;
    var wait = Math.max(16, Number(ms) || 100);
    function wrapped(){
      try{ if(t){ clearTimeout(t); } }catch(e0){}
      t = setTimeout(function(){ t = 0; try{ fn(); }catch(e1){} }, wait);
      return t;
    }
    wrapped.cancel = function(){ if(t){ try{ clearTimeout(t); }catch(e0){} t = 0; } };
    return wrapped;
  }
  var api = {
    version: 313,
    hidden: v313DocHidden,
    skip: v313Skip,
    skips: function(){ var o = {}, k; for(k in skips){ if(Object.prototype.hasOwnProperty.call(skips, k)) o[k] = skips[k]; } return o; },
    skipTotal: function(){ return skipTotal; },
    lastSkip: function(){ return lastSkip; },
    reset: function(){ skips = {}; skipTotal = 0; lastSkip = ''; try{ if(typeof window !== 'undefined'){ window.__v313Skips = 0; window.__v313SkipLast = ''; } }catch(e){} },
    idle: v313Idle,
    debounce: v313Debounce
  };
  try{
    if(typeof window !== 'undefined'){
      window.v313Perf = api;
      window.v313Hidden = v313Hidden;
      window.v313Idle = v313Idle;
      window.v313Debounce = v313Debounce;
    }
  }catch(eW){}
})();
