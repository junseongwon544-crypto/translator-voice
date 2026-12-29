/* June bee v348 — 마무리 수정 (노라 v347 라이브 실측 신고 반영 · index.html 무증가 모듈)
   1) [P1] #ch3Launcher(z 99980)가 바텀시트 위를 덮는 문제 → 시트 열림 동안 런처 숨김 (body.v348SheetOpen)
   2) [P1] 뒤로가기(jbHandleBack)가 시트 대신 #aiModal 을 닫던 문제 → v347 시트 → v348 시트/대화방 → ch3 순으로 먼저 닫는다
   3) [P2] #setModal 위 가로 스와이프로 v178 전역 닫힘이 걸리던 문제 → v305SwipeIgnore 래핑(setModal 열림이면 스와이프 무시)
*/
(function(){
  'use strict';
  function byId(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function isShown(el){ try{ return !!(el && !el.hidden && el.offsetParent !== null); }catch(e){ return false; } }

  function injectCss(){
    try{
      if(byId('v348FixesCss')) return;
      var st = document.createElement('style'); st.id = 'v348FixesCss';
      st.textContent =
        /* 1) 바텀시트(v347 · v348)가 열려 있는 동안 BeeChat 런처(🐝 플로팅 버튼)가 타일을 가리지 않게 숨긴다 */
        'body.v348SheetOpen #ch3Launcher{display:none !important}' +
        /* v347 시트는 z 1495 로 다른 창보다 낮다 — 런처가 위에 뜨지 않게 위 규칙으로 처리하고, 시트 자체 z 는 그대로 둔다 */
        '';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  function v347Open(){ var r = byId('v347SheetRoot'); return !!(r && r.classList && r.classList.contains('on')); }
  function v348Open(){ var s = byId('v348Sheet'); var r = byId('v348MeetRoom'); return !!(isShown(s) || isShown(r)); }

  function syncBodyClass(){
    try{
      var on = v347Open() || v348Open();
      if(document.body && document.body.classList){
        if(on) document.body.classList.add('v348SheetOpen');
        else document.body.classList.remove('v348SheetOpen');
      }
    }catch(e){}
  }

  function closeV347Sheet(){
    if(!v347Open()) return false;
    var b = byId('v347SheetClose');
    if(b && typeof b.click === 'function'){ try{ b.click(); return true; }catch(e){} }
    try{ var r = byId('v347SheetRoot'); if(r) r.classList.remove('show'); }catch(e2){}
    setTimeout(function(){ try{ var r = byId('v347SheetRoot'); if(r) r.classList.remove('on'); }catch(e3){} }, 0);
    return true;
  }

  function installBack(){
    try{
      if(typeof window === 'undefined') return;
      var prev = window.jbHandleBack;
      if(typeof prev !== 'function' || prev.__v348Back) return;
      var wrapped = function(){
        try{
          /* 2a) v347 바텀시트가 열려 있으면 시트부터 닫는다 */
          if(v347Open()){ closeV347Sheet(); return true; }
          /* 2b) v348 동행·번개 시트/대화방 */
          if(window.jb348Meet && typeof window.jb348Meet.handleBack === 'function'){
            if(window.jb348Meet.handleBack()) return true;
          }
          /* 2c) BeeChat(#ch3App) 이 열려 있으면 닫는다 */
          var app = byId('ch3App');
          if(app && !app.hidden){ if(typeof window.jbCloseMessenger === 'function'){ window.jbCloseMessenger(); return true; } }
        }catch(e0){}
        return prev.apply(this, arguments);
      };
      wrapped.__v348Back = true;
      window.jbHandleBack = wrapped;
    }catch(e){}
  }

  function installSwipeGuard(){
    try{
      if(typeof window === 'undefined') return;
      var prev = window.v305SwipeIgnore;
      if(prev && prev.__v348Swipe) return;
      var guard = function(node){
        try{
          /* 3) #setModal(설정 창)이 열려 있으면 좌우 스와이프로 닫지 않는다 (세로 스크롤·✕·뒤로가기로 닫는다) */
          var sm = byId('setModal');
          if(sm && !sm.hidden) return true;
        }catch(e0){}
        try{ return (typeof prev === 'function') ? !!prev(node) : false; }catch(e1){ return false; }
      };
      guard.__v348Swipe = true;
      window.v305SwipeIgnore = guard;
    }catch(e){}
  }

  function watch(){
    try{
      var mo = typeof MutationObserver !== 'undefined' ? new MutationObserver(function(){ syncBodyClass(); }) : null;
      if(mo){
        var r = byId('v347SheetRoot'); if(r) mo.observe(r, { attributes: true, attributeFilter: ['class'] });
        var s = byId('v348Sheet'); if(s) mo.observe(s, { attributes: true, attributeFilter: ['hidden', 'style', 'class'] });
        var o = byId('v348MeetRoom'); if(o) mo.observe(o, { attributes: true, attributeFilter: ['hidden', 'style', 'class'] });
      }
      /* v348 요소는 나중에 생기므로 가끔 다시 확인 (시트가 열릴 때 DOM 이 새로 만들어질 수 있다)
         v390 ⚡ watch() 가 boot 와 700ms 뒤 두 번 불려 400ms 타이머가 2개씩 살아 있던 것 — 싱글톤 가드 */
      if(!watch.__iv){
        watch.__iv = setInterval(function(){ try{ if(document.hidden) return; }catch(eH){} try{ syncBodyClass(); }catch(e0){} }, 400);
      }
      syncBodyClass();
    }catch(e){}
  }

  function boot(){
    injectCss();
    installBack();
    installSwipeGuard();
    watch();
    /* 뒤로가기·스와이프 설치가 먼저 뜨는 경우를 위해 잠깐 뒤 한 번 더 */
    setTimeout(function(){ installBack(); installSwipeGuard(); watch(); }, 700);
    setTimeout(function(){ installBack(); installSwipeGuard(); }, 2500);
  }
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, false);
    else boot();
  }catch(e){}
})();
