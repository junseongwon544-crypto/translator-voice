/* =====================================================================
   v355 ④ 🎥 라이브 전체 화면에서 💬 BeeChat 플로팅 버튼(#ch3Launcher) 자동 숨김 (modules/v355-live-hide.js)
     · #liveFullModal(z 1350) 이 열려 있는 동안 #ch3Launcher(z 99980)가 뒤쪽 라이브 버튼을 가리지 않게 숨긴다
     · 여행 일기 모달 숨김 패턴과 동일 — v346.launcherHiddenReason() 을 감싸 'liveFullModal' 을 돌려주고
       jb346.syncLauncher() 로 hidden 을 맞춘다 + CSS(html.jb355liveopen #ch3Launcher) 이중 안전장치
     · 라이브를 닫으면 클래스를 지우고 syncLauncher() → #ch3Launcher 정상 복귀 보장
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function isLiveOpen(){
    try{
      var m = el('liveFullModal'); if(!m || m.hidden) return false;
      if(m.getClientRects && m.getClientRects().length === 0) return false;
      var c = null; try{ c = getComputedStyle(m); }catch(e0){}
      if(c && (c.display === 'none' || c.visibility === 'hidden')) return false;
      return true;
    }catch(e){ return false; }
  }
  function injectCss(){
    try{
      if(el('v355LiveCss')) return;
      var st = document.createElement('style'); st.id = 'v355LiveCss';
      st.textContent = 'html.jb355liveopen #ch3Launcher{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  var last = null;
  function sync(){
    try{
      var on = isLiveOpen();
      var root = document.documentElement;
      if(root && root.classList){
        if(on){ if(!root.classList.contains('jb355liveopen')) root.classList.add('jb355liveopen'); }
        else if(root.classList.contains('jb355liveopen')) root.classList.remove('jb355liveopen');
      }
      if(last !== on){
        last = on;
        try{ if(window.jb346 && typeof window.jb346.syncLauncher === 'function') window.jb346.syncLauncher(); }catch(e1){}
      }
      if(!on){
        var l = el('ch3Launcher');
        if(l){
          var reason = '';
          try{ if(window.jb346 && typeof window.jb346.launcherHiddenReason === 'function') reason = String(window.jb346.launcherHiddenReason() || ''); }catch(e2){}
          if(!reason && !window.JB_CH3_HIDE_LAUNCHER && l.hidden){ l.hidden = false; }
        }
      }
      return on;
    }catch(e){ return false; }
  }
  function wrapReason(){
    try{
      var j = window.jb346;
      if(!j || typeof j.launcherHiddenReason !== 'function' || j.launcherHiddenReason.__v355live) return false;
      var prev = j.launcherHiddenReason;
      var w = function(){ try{ if(isLiveOpen()) return 'liveFullModal'; }catch(e0){} return prev.apply(this, arguments); };
      w.__v355live = true;
      j.launcherHiddenReason = w;
      return true;
    }catch(e){ return false; }
  }
  function observe(){
    try{
      var m = el('liveFullModal');
      if(m && typeof MutationObserver === 'function' && !window.__v355liveObs){
        window.__v355liveObs = true;
        var mo = new MutationObserver(function(){ try{ sync(); }catch(e0){} });
        mo.observe(m, { attributes:true, attributeFilter:['hidden', 'class', 'style'] });
      }
    }catch(e){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wrapReason(); }catch(e1){}
    try{ observe(); }catch(e2){}
    try{ sync(); }catch(e3){}
    try{
      document.addEventListener('click', function(ev){
        try{
          var t0 = ev && ev.target;
          if(t0 && t0.closest && t0.closest('#liveFullCloseBtn')){ setTimeout(sync, 30); setTimeout(sync, 200); }
        }catch(e0){}
      }, true);
    }catch(e4){}
    try{
      setInterval(function(){
        try{ if (document.hidden) return; }catch(eH){}
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v355Live')) return; }catch(e0){}
        sync();
      }, 800);   /* v390 ⚡ 300ms → 800ms — liveFullModal 은 자체 MutationObserver 가 즉시 감지하므로 주기는 안전망만 */
    }catch(e5){}
    try{
      var tries = 0;
      var iv = setInterval(function(){ tries++; try{ wrapReason(); }catch(e0){} try{ observe(); }catch(e1){} if(tries > 20) clearInterval(iv); }, 700);
    }catch(e6){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb355Live = { version: VERSION, isLiveOpen: isLiveOpen, sync: sync, wrapReason: wrapReason };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
