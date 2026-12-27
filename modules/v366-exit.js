/* =====================================================================
   v366 🚪 #37 BeeChat 모드 탈출구 보장 — modules/v366-exit.js
     · ✕ 닫기 · 폰 ◀ 뒤로 가기 · 좌우 스와이프 → 모두 번역기/비서 기본 화면으로 복귀
     · 뒤에 열려 있던 #v276CommModal(커뮤니티)을 함께 닫는다 (커뮤니티로 떨어지는 문제 수정)
     · #ch3App 위 스와이프는 아래 깔린 창(aiModal·v276CommModal)을 닫지 않고(=v178 스와이프 차단),
       ch3App 자체를 닫아 기본 화면으로 나가는 출구로 쓴다 (전체 화면 모달에 갇히던 문제)
     · BeeChat 이 열려 있는 동안 커뮤니티 모달이 뒤에 남아 있지 않게 한다
     · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function ch3state(){ try{ return window.JB_CH3_MESSENGER.getState(); }catch(e){ return null; } }
  function ch3Open(){ var a = el('ch3App'); return !!(a && !a.hidden); }
  function hideCommunity(){
    try{
      var cm = el('v276CommModal');
      if(cm && !cm.hidden){
        cm.hidden = true;
        try{ cm.style.transform = ''; cm.style.transition = ''; cm.style.willChange = ''; }catch(e0){}
        try{ cm.classList.remove('v276slidein'); }catch(e1){}
      }
    }catch(e){}
  }
  function closeOurSheet(){
    try{ if(window.jb366UI && typeof window.jb366UI.closeSheet === 'function') window.jb366UI.closeSheet(); }catch(e){}
  }
  /* 기본 화면(번역기/비서 모드 기준) 복귀 — v356 의 기존 규칙(goTranslatorMain)을 그대로 쓰고 커뮤니티를 함께 닫는다 */
  function exitToBase(){
    try{ closeOurSheet(); }catch(e0){}
    try{
      var st = ch3state();
      if(st && st.open){ try{ st.sheet = null; }catch(eS){} }
      if(typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger();
      else { var a = el('ch3App'); if(a) a.hidden = true; }
    }catch(e1){}
    hideCommunity();
    try{
      if(window.jb356Ch3 && typeof window.jb356Ch3.goTranslatorMain === 'function') window.jb356Ch3.goTranslatorMain();
      else if(window.jb175 && typeof window.jb175.toTranslator === 'function') window.jb175.toTranslator();
    }catch(e2){}
    hideCommunity();
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.paintLauncher === 'function'){ setTimeout(window.jb356Ch3.paintLauncher, 60); setTimeout(window.jb356Ch3.paintLauncher, 300); } }catch(e3){}
    return true;
  }
  /* ch3 안의 시트가 열려 있으면 시트만 먼저 닫는다 */
  function closeCh3Sheet(){
    try{
      var st = ch3state();
      if(st && st.sheet){
        var wasPE = !!(st.sheet && st.sheet.type === 'profileEdit');
        st.sheet = null;
        /* v377 ⑦: 친구 추가에서 연 프로필 편집이면 하드웨어 뒤로가기로 닫아도 친구 추가 창으로 복귀 */
        try{ if(wasPE && window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.returnToAdd === 'function') window.JB_CH3_MESSENGER.returnToAdd(); }catch(eR1){}
        try{ window.JB_CH3_MESSENGER.render(); }catch(e0){}
        return true;
      }
    }catch(e1){}
    return false;
  }

  /* ---------- ① ✕ · 노란 벌 로고 → 기본 화면 복귀 (커뮤니티 숨김 보강) ---------- */
  function wireClose(){
    if(window.__v366ExitClose) return; window.__v366ExitClose = true;
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(!tg.closest('#ch3App')) return;
        if(tg.closest('.ch3-header [data-act="close"]') || tg.closest('.ch3-header .ch3-bee')){
          setTimeout(function(){
            hideCommunity();
            /* v356 standbyTranslator → goTranslatorMain(30ms) 뒤에도 커뮤니티가 남아 있으면 정리 */
            setTimeout(function(){ if(!ch3Open()){ hideCommunity(); } }, 90);
          }, 0);
        }
      }catch(e){}
    }, true);
  }

  /* ---------- ② 폰 ◀ 뒤로 가기 — v369: 뒤로가기는 화면 스택 순서(모달·시트 닫기 → 하위 화면 → 직전 화면 → 비었을 때만 번역기) ---------- */
  function assistantInnerOpen(){
    try{
      var ids = ['aiSettingsBox', 'aiMenuBox', 'aiLiveBox', 'aiResultBox'];
      for(var i = 0; i < ids.length; i++){ var b = el(ids[i]); if(b && !b.hidden) return true; }
      var mods = ['setModal', 'proModal', 'v228ProModal', 'helpModal', 'noticeModal', 'menuFullModal', 'totalOrderModal', 'receiptModal', 'ledgerModal', 'v215RipModal', 'v285FoodModal', 'v238PreTripModal', 'v348Sheet', 'v347SheetRoot', 'v271TrManual', 'v271AsstManual', 'v276CommModal'];
      for(var j = 0; j < mods.length; j++){
        var m = el(mods[j]); if(!m || m.hidden) continue;
        if(mods[j] === 'v347SheetRoot'){ if(m.classList && m.classList.contains('on')) return true; continue; }
        return true;
      }
    }catch(e){}
    return false;
  }
  function screenMode369(){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.screenMode === 'function') return String(window.jb356Ch3.screenMode() || ''); }catch(e){}
    try{ return String(localStorage.getItem('jb356_screenmode_v1') || ''); }catch(e2){ return ''; }
  }
  /* 비서 화면(#aiModal · 비서 모드)에서 ◀ — 내부 창이 열렸으면 v178 체인이 먼저 닫고(전 단계),
     비서 메인이면 v366 4모드 규칙의 직전 모드 화면(BeeChat 모드 → BeeChat · 커뮤니티 모드 → 커뮤니티)으로.
     일반 모드(번역기 기준)면 false → 기존 closeAiModal(번역기 복귀). */
  function assistantPrevScreen(){
    try{
      var ai = el('aiModal'); if(!ai || ai.hidden) return false;
      if(!document.documentElement.classList.contains('jbAsstMode')) return false;
      if(assistantInnerOpen()) return false;
      var mode = screenMode369();
      if(mode === 'beechat'){
        try{ if(window.jb175 && typeof window.jb175.closeAssistant === 'function') window.jb175.closeAssistant(); }catch(e0){}
        try{ if(typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({}); }catch(e1){}
        return true;
      }
      if(mode === 'community'){
        try{ if(window.jb285 && typeof window.jb285.openCommunityFromTranslator === 'function'){ if(window.jb285.openCommunityFromTranslator()) return true; } }catch(e2){}
      }
    }catch(e){}
    return false;
  }
  function installBack(){
    try{
      var prev = window.jbHandleBack;
      if(typeof prev !== 'function' || prev.__v366back) return;
      var w = function(){
        try{
          var sh = el('v366Sheet'); if(sh && !sh.hidden){ closeOurSheet(); return true; }
          /* v348 동행·번개 시트/대화방이 열려 있으면 먼저 닫는다 */
          if(window.jb348Meet && typeof window.jb348Meet.handleBack === 'function'){ if(window.jb348Meet.handleBack()) return true; }
          /* v347 바텀시트는 기존 래퍼가 처리하도록 넘긴다 */
          var r347 = el('v347SheetRoot');
          if(r347 && r347.classList && r347.classList.contains('on')) return prev.apply(this, arguments);
          if(ch3Open()){
            if(closeCh3Sheet()) return true;
            /* v369: 대화방이면 번역기가 아니라 목록 탭으로 (JB_CH3_MESSENGER.back = 시트 닫기 · 방→목록) */
            if(window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.back === 'function' && window.JB_CH3_MESSENGER.back()) return true;
            exitToBase();
            return true;
          }
          /* v369: 비서 화면이 스택 맨 위면 직전 모드 화면으로 (스택이 비었을 때만 번역기) */
          if(assistantPrevScreen()) return true;
        }catch(e){}
        return prev.apply(this, arguments);
      };
      w.__v366back = true;
      window.jbHandleBack = w;
    }catch(e){}
  }

  /* ---------- ③ 스와이프: 아래 깔린 창이 닫히지 않게 막고, ch3App 스와이프 = 탈출 ---------- */
  function installSwipeGuards(){
    try{
      var prev = window.v305SwipeIgnore;
      if(!(prev && prev.__v366ch3)){
        var g = function(node){
          try{ var a = el('ch3App'); if(a && !a.hidden) return true; }catch(e0){}
          try{ return (typeof prev === 'function') ? !!prev(node) : false; }catch(e1){ return false; }
        };
        g.__v366ch3 = true;
        window.v305SwipeIgnore = g;
      }
    }catch(e){}
  }
  var SW = null, swFired = false;
  function swStart(x, y, target){
    SW = null; swFired = false;
    try{
      if(!ch3Open()) return;
      var a = el('ch3App'); if(!a || !target || !a.contains(target)) return;
      if(target.closest && target.closest('.ch3-sheet')) return;   /* 바텀시트 안 손가락은 시트가 쓴다 */
      if(target.closest && target.closest('#v366Sheet')) return;
      SW = { x: x, y: y, t: Date.now() };
    }catch(e){ SW = null; }
  }
  function swMove(x, y){
    if(!SW || swFired) return;
    try{
      var dx = x - SW.x, dy = y - SW.y;
      /* v371: BeeChat 은 왼쪽 끝 화면 — 오른쪽으로 미는 스와이프(이전 화면)는 닫힘(무시),
         오른쪽→왼쪽(dx <= -60)만 바로 오른쪽 화면(메인 화면)으로 간다 */
      if(dx <= -60 && Math.abs(dx) > Math.abs(dy) * 1.35){
        swFired = true; SW = null;
        if(closeCh3Sheet()) return;
        exitToBase();
      } else if(Math.abs(dy) > 24 && Math.abs(dy) > Math.abs(dx)){ SW = null; }
    }catch(e){ SW = null; }
  }
  function wireSwipe(){
    if(window.__v366ExitSwipe) return; window.__v366ExitSwipe = true;
    try{
      document.addEventListener('touchstart', function(ev){ try{ if(ev && ev.touches && ev.touches.length === 1){ var t0 = ev.touches[0]; swStart(t0.clientX, t0.clientY, ev.target); } }catch(e){} }, true);
      document.addEventListener('touchmove', function(ev){ try{ if(ev && ev.touches && ev.touches.length === 1){ var t0 = ev.touches[0]; swMove(t0.clientX, t0.clientY); } }catch(e){} }, true);
      document.addEventListener('touchend', function(){ SW = null; }, true);
      document.addEventListener('touchcancel', function(){ SW = null; }, true);
      /* 마우스 드래그(데스크톱·테스트) */
      document.addEventListener('mousedown', function(ev){ try{ if(ev && ev.button === 0 && !(ev.target && ev.target.closest && ev.target.closest('.ch3-sheet'))) swStart(ev.clientX, ev.clientY, ev.target); }catch(e){} }, true);
      document.addEventListener('mousemove', function(ev){ try{ if(SW){ swMove(ev.clientX, ev.clientY); } }catch(e){} }, true);
      document.addEventListener('mouseup', function(){ SW = null; }, true);
    }catch(e){}
  }

  /* ---------- ④ BeeChat 이 열려 있는 동안 커뮤니티 모달이 뒤에 남지 않게 ---------- */
  function watchBehind(){
    try{
      if(window.__v366ExitWatch) return; window.__v366ExitWatch = true;
      var a = el('ch3App');
      var check = function(){ try{ if(ch3Open()) hideCommunity(); }catch(e){} };
      if(a && typeof MutationObserver !== 'undefined'){
        var mo = new MutationObserver(function(){ check(); });
        try{ mo.observe(a, { attributes: true, attributeFilter: ['hidden'] }); }catch(e0){}
      }
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Exit')) return; }catch(eP){}
        var aa = el('ch3App'); if(aa && !aa.hidden){ var cm = el('v276CommModal'); if(cm && !cm.hidden) hideCommunity(); }
      }, 500);
    }catch(e){}
  }

  /* ---------- ⑤ #37 최종 스펙: BeeChat 모드 화면 하단 「🌏 여행자 커뮤니티」 버튼 + 오른쪽 엣지 「번역기」 슬라이딩 탭 ---------- */
  function isBeechatMode(){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.isBeechatMode === 'function') return !!window.jb356Ch3.isBeechatMode(); }catch(e){}
    try{ return String(localStorage.getItem('jb356_screenmode_v1') || '') === 'beechat'; }catch(e2){ return false; }
  }
  function t356(k, fb){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.t === 'function'){ var v = window.jb356Ch3.t(k); if(v) return String(v); } }catch(e){}
    return fb;
  }
  function injectFlanksCss(){
    try{
      if(el('v366FlankCss')) return;
      var st = document.createElement('style'); st.id = 'v366FlankCss';
      st.textContent =
        /* 🌏 여행자 커뮤니티 버튼 — BeeChat 모드 화면 하단 오른쪽(탭바 위) */
        '#v366CommBtn{position:fixed;right:12px;bottom:calc(80px + env(safe-area-inset-bottom,0px));z-index:99993;display:inline-flex;align-items:center;gap:5px;height:42px;padding:0 15px;border-radius:999px;border:1.5px solid #171200;background:#FFD43B;color:#171200;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:12.5px;font-weight:900;white-space:nowrap;box-shadow:0 3px 10px rgba(0,0,0,.32);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v366CommBtn[hidden]{display:none !important}' +
        '#v366CommBtn:active{transform:scale(.96)}' +
        /* 오른쪽 엣지 번역기 슬라이딩 탭 (v283commtab 스타일 준용) */
        '#v366TrEdge{position:fixed;right:0;top:48%;transform:translateY(-50%);z-index:99993;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;width:30px;min-height:82px;padding:10px 2px 10px 3px;box-sizing:border-box;border:1.5px solid rgba(23,18,0,.55);border-right:0;border-radius:14px 0 0 14px;background:linear-gradient(180deg,#FFE36E,#FFC62E);color:#171200;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:10px;font-weight:900;letter-spacing:0;line-height:1.05;writing-mode:vertical-rl;text-orientation:upright;box-shadow:-3px 3px 8px rgba(0,0,0,.3);cursor:pointer;-webkit-tap-highlight-color:transparent;user-select:none;-webkit-user-select:none;touch-action:none}' +
        '#v366TrEdge[hidden]{display:none !important}' +
        '#v366TrEdge:active{filter:brightness(.95)}' +
        '#v366TrEdge .v366TrEdgeIco{font-size:12px;line-height:1;writing-mode:horizontal-tb}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function goCommunityFromBeechat(){
    try{ closeOurSheet(); }catch(e0){}
    try{ if(typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); else { var a = el('ch3App'); if(a) a.hidden = true; } }catch(e1){}
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.openCommunityFromLauncher === 'function') window.jb356Ch3.openCommunityFromLauncher(); }catch(e2){}
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.paintLauncher === 'function'){ setTimeout(window.jb356Ch3.paintLauncher, 60); setTimeout(window.jb356Ch3.paintLauncher, 320); } }catch(e3){}
  }
  function ensureFlanks(){
    try{
      /* v371: BeeChat 화면이면 왼쪽 선택과 상관없이 🌏 여행자 커뮤니티 버튼 1개 · 오른쪽 엣지 탭 1개
         — 단, 대화방·바텀시트·모달이 열려 있으면 플로팅 버튼은 숨긴다(jb371Modes.floatingAllowed) */
      var need = ch3Open();
      var showCb = need;
      try{ if(window.jb371Modes && typeof window.jb371Modes.floatingAllowed === 'function') showCb = !!window.jb371Modes.floatingAllowed(); }catch(eFA){}
      var cb = el('v366CommBtn');
      if(need && !cb){
        injectFlanksCss();
        cb = document.createElement('button'); cb.type = 'button'; cb.id = 'v366CommBtn';
        cb.innerHTML = '<span aria-hidden="true">🌏</span><span>' + escHtml(t356('launcherToComm', '여행자 커뮤니티')).replace(/^🌏\s*/, '') + '</span>';
        cb.setAttribute('aria-label', t356('launcherToComm', '🌏 여행자 커뮤니티'));
        cb.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e0){} goCommunityFromBeechat(); });
        (document.body || document.documentElement).appendChild(cb);
      }
      if(cb && cb.hidden !== !showCb) cb.hidden = !showCb;
      var ed = el('v366TrEdge');
      if(need && !ed){
        injectFlanksCss();
        ed = document.createElement('button'); ed.type = 'button'; ed.id = 'v366TrEdge';
        var _eMeta = null; try{ if(window.jb371Modes && typeof window.jb371Modes.tabMeta === 'function'){ var _st = window.jb371Modes.state(); _eMeta = window.jb371Modes.tabMeta(_st.main); } }catch(eM0){}
        if(!_eMeta) _eMeta = { ico:'🌐', label:'번역기' };
        ed.setAttribute('role', 'button'); ed.setAttribute('aria-label', _eMeta.label + ' · ' + '왼쪽으로 밀거나 눌러서 이동');
        ed.innerHTML = '<span class="v366TrEdgeIco" aria-hidden="true">' + _eMeta.ico + '</span>' + escHtml(_eMeta.label);
        ed.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e0){} exitToBase(); });
        /* 슬라이딩: 탭에서 왼쪽으로 밀어도 번역기 */
        var ex0 = null;
        var st = function(x){ ex0 = { x: x }; };
        var mv = function(x){ if(!ex0) return; if(ex0.x - x >= 36){ ex0 = null; exitToBase(); } };
        ed.addEventListener('touchstart', function(ev){ try{ if(ev.touches && ev.touches.length === 1) st(ev.touches[0].clientX); }catch(e1){} }, { passive: true });
        ed.addEventListener('touchmove', function(ev){ try{ if(ev.touches && ev.touches.length === 1) mv(ev.touches[0].clientX); }catch(e2){} }, { passive: true });
        ed.addEventListener('touchend', function(){ ex0 = null; }, { passive: true });
        ed.addEventListener('mousedown', function(ev){ try{ st(ev.clientX); }catch(e3){} });
        (document.body || document.documentElement).appendChild(ed);
      }
      if(ed && ed.hidden !== !need) ed.hidden = !need;
      /* v371: 라벨(인접 화면 1개)은 jb371Modes 가 맞춘다 */
      try{ if(window.jb371Modes && typeof window.jb371Modes.syncEdges === 'function') window.jb371Modes.syncEdges(); }catch(eSE){}
      /* 커뮤니티 모달·BeeChat 이 닫히면 플랭크도 숨김 */
    }catch(e){}
  }
  function escHtml(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  /* ---------- ⑥ #40 AI 렌즈(liveFullModal)를 닫으면 여행 비서 홈의 결과·추가 질문 영역을 숨김 · 초기화 ---------- */
  function resetAiHomeResult(){
    try{
      var rb = el('aiResultBox'); if(rb && !rb.hidden) rb.hidden = true;
      var inp = el('aiInput'); if(inp) inp.value = '';
      var th = el('aiThumb'); if(th){ th.hidden = true; th.src = ''; }
      var mapRow = el('aiMapRow'); if(mapRow) mapRow.hidden = true;
      if(typeof window.aiRingHide === 'function'){ try{ window.aiRingHide('aiRing'); }catch(e0){} }
    }catch(e){}
  }
  function watchLiveClose(){
    try{
      var m = el('liveFullModal'); if(!m || window.__v366LiveObs) return; window.__v366LiveObs = true;
      window.__v366LiveWasOpen = !m.hidden;
      if(typeof MutationObserver !== 'undefined'){
        var mo = new MutationObserver(function(){
          try{
            if(!m.hidden){ window.__v366LiveWasOpen = true; return; }
            if(window.__v366LiveWasOpen){ window.__v366LiveWasOpen = false; resetAiHomeResult(); setTimeout(resetAiHomeResult, 60); setTimeout(resetAiHomeResult, 420); }
          }catch(e0){}
        });
        try{ mo.observe(m, { attributes: true, attributeFilter: ['hidden'] }); }catch(e1){}
      }
      /* 보조: liveFullClose() 가 불렸는지(__v366LastLiveClose) 확인 */
      setInterval(function(){
        try{
          if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Exit')) return;
          var mm = el('liveFullModal'); if(mm && mm.hidden && window.__v366LiveWasOpen){ window.__v366LiveWasOpen = false; resetAiHomeResult(); }
        }catch(e2){}
      }, 400);
    }catch(e){}
  }

  function init(){
    try{ wireClose(); }catch(e0){}
    try{ installBack(); }catch(e1){}
    try{ installSwipeGuards(); }catch(e2){}
    try{ wireSwipe(); }catch(e3){}
    try{ watchBehind(); }catch(e4){}
    try{ watchLiveClose(); }catch(e8){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Exit')) return; }catch(eP){} ensureFlanks(); }, 450); }catch(e7){}
    try{ setTimeout(function(){ try{ installBack(); installSwipeGuards(); ensureFlanks(); }catch(e){} }, 700); }catch(e5){}
    try{ setTimeout(function(){ try{ installBack(); installSwipeGuards(); }catch(e){} }, 2500); }catch(e6){}
  }
  try{ if(typeof window !== 'undefined') window.jb366Exit = { version: VERSION, exitToBase: exitToBase, hideCommunity: hideCommunity, installBack: installBack, goCommunity: goCommunityFromBeechat, ensureFlanks: ensureFlanks }; }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
