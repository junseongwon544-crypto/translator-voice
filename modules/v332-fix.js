/* =====================================================================
   v332 🔧 양쪽터치·속도·에코·시뮬버그 마무리 (CSS + 작은 동작 보조)
     ① CSS — 숨긴 `› 대화` 알약(#swipeHintLeft[hidden]) 이 ID 규칙에 밀려 보이던 문제 · 핸즈프리 「듣는 중」 글씨 세로 잘림 ·
        「방금 한 말」 하단 ∨ 탭 가림 · 하단 진단 바(#v322Diag) 가 「자주 쓰는 말」을 가리는 문제
     ② 핸즈프리 자체 에코 — 재생 직후 최소 꼬리 가드(jb332EarHold) · TTS 와 비슷한 소리면 버리기(jb332EarDrop) · 상단 배지 언어 동기(jb332Badge)
     ③ 커뮤니티/동행 헤더 버튼 순서 [📝 내 글][✏️ 글쓰기] 안전망 (v329 보완)
     ④ 진단 칩 표시 중에는 본문 아래 여백을 더 줘서 「자주 쓰는 말」이 가리지 않게 (html.jb332diagon)
   ===================================================================== */
(function(){
  'use strict';
  var TTS_TAIL_MS = 350;        /* 재생 직후 마이크를 열지 않는 최소 에코 꼬리 가드 */
  var TTS_DROP_MS = 1200;       /* 재생 직후 이 안에 비슷한 소리가 들리면 자기 TTS 로 보고 버린다 */
  var tailUntil = 0;
  var lastTts = '';
  var lastTtsEndAt = 0;

  function nowMs(){ return Date.now(); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel, root){ try{ return (root || document).querySelector(sel); }catch(e){ return null; } }
  function norm(s){
    return String(s == null ? '' : s).toLowerCase()
      .replace(/[\s\u00A0.,!?~…·'"“”‘’()\[\]{}:;_\-–—]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function tokens(s){ var n = norm(s); return n ? n.split(' ') : []; }
  function overlap(a, b){
    var A = tokens(a), B = tokens(b);
    if(!A.length || !B.length) return 0;
    var counts = {}, i, w, common = 0;
    for(i = 0; i < A.length; i++) counts[A[i]] = (counts[A[i]] || 0) + 1;
    for(i = 0; i < B.length; i++){ w = B[i]; if(counts[w] > 0){ common++; counts[w]--; } }
    return common / Math.max(A.length, B.length);
  }
  function injectCss(){
    try{
      if(el('v332Style')) return true;
      var st = document.createElement('style'); st.id = 'v332Style';
      st.textContent =
        /* ① 숨긴 › 대화 알약 — #swipeHintLeft{display:flex} (ID) 가 .swipehint[hidden]{display:none} 을 이기던 문제 */
        '.swipehint[hidden],#swipeHintLeft[hidden],#swipeHintRight[hidden]{display:none !important}' +
        /* ① 핸즈프리 「듣는 중」 알약 — 글씨 위·아래가 잘리지 않게 줄높이·최소높이·여백 보정 */
        '#v221EarBtn.on .v256EarIn{line-height:1.32 !important;min-height:18px !important}' +
        '#v221EarBtn.on .v256EarLive{line-height:1.5 !important;min-height:17px !important;padding:2px 6px 2px 5px !important;align-items:center !important;overflow:visible !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on{padding-top:5px !important;padding-bottom:5px !important;min-height:42px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on .v256EarLive{font-size:8.5px !important;line-height:1.45 !important;min-height:15px !important;padding:1px 4px !important;gap:2px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on .v256EarDot{width:5px !important;height:5px !important}' +
        /* ① 「방금 한 말」 첫 줄이 하단 ∨ 탭(바 위로 15px 솟음)에 가리지 않게 아래 여백 확보 */
        'body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 26px) !important}' +
        'body.v274barhidden .pad{height:calc(10px + var(--jb-sab,0px)) !important}' +
        '#recentWrap{padding-bottom:16px !important;scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 46px) !important}' +
        /* ① 하단 진단 칩(#v322Diag · 약 20px) 표시 중 — 「자주 쓰는 말」 텍스트가 가리지 않게 본문 아래 여백 추가 */
        'html.jb332diagon body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 54px) !important}' +
        'html.jb332diagon #recentWrap{scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 74px) !important}' +
        'html.jb332diagon .v178phrasetoggle{margin-bottom:8px !important}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ② 핸즈프리 자체 에코 보조 ---------- */
  window.jb332EarTts = function(on, text){
    try{
      if(on){ tailUntil = 0; if(text) lastTts = String(text); }
      else { lastTtsEndAt = nowMs(); tailUntil = lastTtsEndAt + TTS_TAIL_MS; }
    }catch(e){}
    return true;
  };
  /* TTS 재생 직후 꼬리 구간 — true 면 마이크를 열지 않고 잠시 뒤 다시 연다 */
  window.jb332EarHold = function(){ return nowMs() < tailUntil; };
  /* TTS 재생이 끝난 뒤 마이크를 다시 열기까지 기다릴 시간(ms) — 최소 꼬리 가드 */
  window.jb332EarTailMs = function(){ return 320; };
  /* 핸즈프리 인식 문장이 방금 읽은 내 TTS 의 꼬리인가 — 꼬리 구간 안이거나 낱말 35% 이상 겹치면 버린다 */
  window.jb332EarDrop = function(t){
    try{
      var now = nowMs();
      if(now < tailUntil) return true;
      if(!lastTts || !lastTtsEndAt || (now - lastTtsEndAt) > TTS_DROP_MS) return false;
      var s = norm(t); if(!s) return false;
      if(s.length >= 4 && norm(lastTts).indexOf(s) >= 0) return true;
      return overlap(t, lastTts) >= 0.35;
    }catch(e){ return false; }
  };
  /* 상단 카드 배지(#inTurnLang) — 실제로 인식된 원문 언어로 맞춘다 (🇺🇸 영어 / 🇰🇷 한국어) */
  window.jb332Badge = function(code){
    try{
      var badge = el('inTurnLang'); if(!badge) return false;
      var c = String(code || '').toLowerCase().split(/[-_]/)[0];
      var h = (typeof window !== 'undefined' && window.jb318) ? window.jb318 : null;
      if(!c || !h || typeof h.langInfo !== 'function') return false;
      var info = h.langInfo(c) || {};
      var name = (typeof h.langLabel === 'function') ? h.langLabel(c) : (info.name || c);
      var fl = info.fl ? (info.fl + ' ') : '';
      var tx = fl + name;
      if(badge.textContent !== tx) badge.textContent = tx;
      return true;
    }catch(e){ return false; }
  };

  /* ---------- ③ 헤더 버튼 순서 안전망 ---------- */
  function fixOrder(){
    try{
      var panels = ['v276SharePanel', 'v276BoardPanel', 'v276QaPanel'];
      for(var i = 0; i < panels.length; i++){
        var p = el(panels[i]); if(!p) continue;
        var ph = qs('.v276ph', p); if(!ph) continue;
        var my = qs('.v328MyBtn', ph), wb = qs('.v307writeBtn', ph);
        if(my && wb && my.nextElementSibling !== wb){ ph.insertBefore(wb, my.nextSibling); }
      }
      var bar = el('v328MeetBar');
      if(bar){
        var mm = el('v328MeetMine'), mw = el('v328MeetWrite');
        if(mm && mw && mm.nextElementSibling !== mw){ bar.insertBefore(mw, mm.nextSibling); }
      }
    }catch(e){}
  }
  /* ---------- ④ 진단 칩 표시 여부 → 본문 아래 여백 클래스 ---------- */
  function syncDiagClass(){
    try{
      var chip = el('v322Diag');
      var on = !!(chip && chip.style && chip.style.display && chip.style.display !== 'none');
      var root = document.documentElement;
      if(!root || !root.classList) return false;
      if(on && !root.classList.contains('jb332diagon')) root.classList.add('jb332diagon');
      else if(!on && root.classList.contains('jb332diagon')) root.classList.remove('jb332diagon');
      return on;
    }catch(e){ return false; }
  }
  function tick(){
    if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v332Tick')) return;
    try{ fixOrder(); }catch(e0){}
    try{ syncDiagClass(); }catch(e1){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    tick();
    try{ setInterval(tick, 1500); }catch(e1){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb332 = { version: 332, injectCss: injectCss, tick: tick, fixOrder: fixOrder,
        TTS_TAIL_MS: TTS_TAIL_MS, TTS_DROP_MS: TTS_DROP_MS };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
