/* =====================================================================
   v366 🔄 #37 최종 스펙 — 두 모드 3화면 대칭(왼쪽 메인 ↔ 번역기 ↔ 비서) — modules/v366-mode-screens.js
     [BeeChat 모드]  BeeChat (아래: 🌏 여행자 커뮤니티)  ↔  번역기 (💬 BeeChat 버튼)  ↔  비서 (💬 BeeChat 버튼)
     [커뮤니티 모드] 커뮤니티 (💬 BeeChat 버튼)            ↔  번역기 (💬 BeeChat 버튼)  ↔  비서 (💬 BeeChat 버튼)
     [비서 모드]     커뮤니티 또는 BeeChat                 ↔  비서   ↔  번역기  (기존 v328 순서 유지)
     · BeeChat 모드: 번역기 화면 왼쪽 엣지 탭·오른쪽으로 미는 스와이프 → BeeChat (커뮤니티 아님)
     · 커뮤니티 모드: 기존 그대로 (왼쪽 메인 = 커뮤니티)
     · BeeChat 화면 안 오른쪽 엣지 「번역기」탭·스와이프·✕·◀ 는 v366-exit.js 가 맡는다
     · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 372;
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function isBeechatMode(){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.isBeechatMode === 'function') return !!window.jb356Ch3.isBeechatMode(); }catch(e){}
    try{ return String(localStorage.getItem('jb356_screenmode_v1') || '') === 'beechat'; }catch(e2){ return false; }
  }
  function isAsstMode(){
    try{ return document.documentElement.classList.contains('jbAsstMode'); }catch(e){ return false; }
  }
  function ch3Open(){ var a = el('ch3App'); return !!(a && !a.hidden); }

  /* BeeChat 화면 열기(+슬라이드 인) — v346 엣지 탭·스와이프에서 부른다 */
  function openBeechat(side){
    try{
      if(typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({});
      else if(window.jb356Ch3 && typeof window.jb356Ch3.openBeechatDirect === 'function') window.jb356Ch3.openBeechatDirect();
    }catch(e0){}
    var a = el('ch3App');
    if(a){
      try{
        a.classList.remove('v346inL','v346outL','v346inR','v346outR');
        void a.offsetWidth;
        if(side) a.classList.add(side);
        setTimeout(function(){ try{ a.classList.remove(side || 'v346inL'); }catch(e1){} }, 360);
      }catch(e2){}
    }
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.paintLauncher === 'function'){ setTimeout(window.jb356Ch3.paintLauncher, 60); setTimeout(window.jb356Ch3.paintLauncher, 320); } }catch(e3){}
    return true;
  }

  /* 번역기 화면에서 BeeChat 모드일 때: 오른쪽으로 미는 스와이프(이전 화면 = 왼쪽 메인) → BeeChat */
  var SW = null, fired = false;
  function translatorScreenShowing(){
    try{
      if(isAsstMode()) return false;
      if(ch3Open()) return false;
      var cm = el('v276CommModal'); if(cm && !cm.hidden) return false;
      var ai = el('aiModal'); if(ai && !ai.hidden) return false;
      var layers = ['setModal','proModal','v228ProModal','helpModal','noticeModal','v347DealsModal','v360FlightDetail','airportModal','weatherModal','v353EventModal','v285FoodModal'];
      for(var i = 0; i < layers.length; i++){ var l = el(layers[i]); if(l && !l.hidden) return false; }
      return true;
    }catch(e){ return false; }
  }
  function blockedTarget(node){
    try{
      var n = node, d = 0;
      while(n && d < 24){
        if(n.closest && n.closest('#v283CommTab,#v291TrCommTab,#v291CommTripTab,#v291CommTrTab,#v344AiLeftTab,#swipeHintRight,#swipeHintLeft,#v224EdgeRail,#v366TrEdge,#v366CommBtn,#ch3Launcher')) return true;
        var tag = String(n.nodeName || '').toUpperCase();
        if(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'VIDEO' || tag === 'IFRAME') return true;
        if(n.isContentEditable) return true;
        n = n.parentNode; d++;
      }
    }catch(e){}
    return false;
  }
  function swStart(x, y, target){
    SW = null; fired = false;
    try{
      if(window.jb371Modes) return;   /* v371: jb371Modes·v346 스와이프 엔진이 맡는다 */
      if(!isBeechatMode() || !translatorScreenShowing()) return;
      if(blockedTarget(target)) return;
      SW = { x: x, y: y };
    }catch(e){ SW = null; }
  }
  function swMove(x, y){
    if(!SW || fired) return;
    try{
      var dx = x - SW.x, dy = y - SW.y;
      /* 오른쪽으로 밀기(왼쪽→오른쪽) = 이전 화면 = 왼쪽 메인(BeeChat) */
      if(dx >= 64 && Math.abs(dx) > Math.abs(dy) * 1.35){
        fired = true; SW = null;
        openBeechat('v346inL');
      } else if(Math.abs(dy) > 24 && Math.abs(dy) > Math.abs(dx)){ SW = null; }
    }catch(e){ SW = null; }
  }
  function wireSwipe(){
    if(window.__v366ModeSwipe) return; window.__v366ModeSwipe = true;
    try{
      document.addEventListener('touchstart', function(ev){ try{ if(ev && ev.touches && ev.touches.length === 1){ var t0 = ev.touches[0]; swStart(t0.clientX, t0.clientY, ev.target); } }catch(e){} }, true);
      document.addEventListener('touchmove', function(ev){ try{ if(ev && ev.touches && ev.touches.length === 1){ var t0 = ev.touches[0]; swMove(t0.clientX, t0.clientY); } }catch(e){} }, true);
      document.addEventListener('touchend', function(){ SW = null; }, true);
      document.addEventListener('touchcancel', function(){ SW = null; }, true);
      document.addEventListener('mousedown', function(ev){ try{ if(ev && ev.button === 0) swStart(ev.clientX, ev.clientY, ev.target); }catch(e){} }, true);
      document.addEventListener('mousemove', function(ev){ try{ if(SW) swMove(ev.clientX, ev.clientY); }catch(e){} }, true);
      document.addEventListener('mouseup', function(){ SW = null; }, true);
    }catch(e){}
  }

  /* 왼쪽 엣지 탭(번역기 화면 왼쪽 알약) = BeeChat 모드에서 BeeChat 라벨/아이콘 */
  function patchEdgeLabels(){
    try{
      if(window.jb371Modes) return;   /* v371: 엣지 탭 라벨은 jb371Modes 가 독점 관리 */
      if(!isBeechatMode() || isAsstMode()) return;
      var l1 = el('v291TrCommTabLab'); if(l1 && l1.textContent !== 'BeeChat') l1.textContent = 'BeeChat';
      var ic1 = qs('#v291TrCommTab .v283commtabIco'); if(ic1 && ic1.textContent !== '💬') ic1.textContent = '💬';
      var a1 = el('v291TrCommTab'); if(a1){ try{ a1.setAttribute('aria-label', 'BeeChat'); a1.title = 'BeeChat'; }catch(ea){} }
      var l3 = el('v283CommTabLab'); if(l3 && l3.textContent !== 'BeeChat') l3.textContent = 'BeeChat';
      var ic3 = qs('#v283CommTab .v283commtabIco'); if(ic3 && ic3.textContent !== '💬') ic3.textContent = '💬';
    }catch(e){}
  }
  function hookSync(){
    try{
      if(window.__v366SyncHook) return; window.__v366SyncHook = true;
      var prev = window.v291SyncEdgeTabs;
      if(typeof prev === 'function' && !prev.__v366wrap){
        var w = function(hideOverride){
          var r = prev.apply(this, arguments);
          try{ patchEdgeLabels(); }catch(e){} return r;
        };
        w.__v366wrap = true;
        window.v291SyncEdgeTabs = w;
      }
    }catch(e){}
  }
  function tick(){
    try{ hookSync(); }catch(e0){}
    try{ patchEdgeLabels(); }catch(e1){}
  }
  function init(){
    try{ wireSwipe(); }catch(e0){}
    try{ hookSync(); }catch(e1){}
    try{ setTimeout(tick, 500); }catch(e2){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Mode')) return; }catch(eP){} tick(); }, 700); }catch(e3){}
    try{ document.addEventListener('change', function(ev){ try{ if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(tick, 400); }catch(e){} }, true); }catch(e4){}
  }
  try{ if(typeof window !== 'undefined') window.jb366Mode = { version: VERSION, openBeechat: openBeechat, isBeechatMode: isBeechatMode, isAsstMode: isAsstMode }; }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
