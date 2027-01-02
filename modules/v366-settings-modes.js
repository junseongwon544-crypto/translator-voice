/* =====================================================================
   v371 ⚙️ 설정 화면 모드 2×2 — 두 줄에서 하나씩(동시에 2개 선택) — modules/v366-settings-modes.js
     [ 번역기 ] [ 비서 ]       ← 윗줄: 메인 화면 (1개 선택)
     [ 커뮤니티 ] [ BeeChat ]  ← 아랫줄: 왼쪽 화면 (1개 선택)
     · 실제 저장·전환·하이라이트는 v371-screen-modes.js(jb371Modes)가 맡는다
       (jb371Modes 가 없으면 옛 1선택 동작으로 안전하게 폴백)
     · 버튼 순서·id(v310ModeTr · v310ModeAs · v310ModeCm · v310ModeCh) 유지
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    modeTranslatorBtn:{ko:'번역기', en:'Translator', ja:'翻訳', zh:'翻译器', th:'นักแปล', vi:'Trình dịch', es:'Traductor', ru:'Переводчик'},
    modeAssistantBtn:{ko:'비서', en:'Assistant', ja:'アシスタント', zh:'助手', th:'ผู้ช่วย', vi:'Trợ lý', es:'Asistente', ru:'Ассистент'},
    modeCommunityBtn:{ko:'커뮤니티', en:'Community', ja:'コミュニティ', zh:'社区', th:'ชุมชน', vi:'Cộng đồng', es:'Comunidad', ru:'Сообщество'},
    modeBeechatBtn:{ko:'BeeChat', en:'BeeChat', ja:'BeeChat', zh:'BeeChat', th:'BeeChat', vi:'BeeChat', es:'BeeChat', ru:'БиЧат'},
    modeTranslatorToast:{ko:'번역기 모드 · 번역기 화면이 첫 화면이에요', en:'Translator mode · the translator opens first', ja:'翻訳モード · 翻訳画面が最初の画面です', zh:'翻译模式 · 打开后直接进入翻译', th:'โหมดนักแปล · เปิดมาเป็นหน้าตัวแปล', vi:'Chế độ dịch · mở là vào màn hình dịch', es:'Modo traductor · al abrir va al traductor', ru:'Режим переводчика · сначала открывается переводчик'},
    modeAssistantToast:{ko:'비서 모드 · 여행 비서 화면이 첫 화면이에요', en:'Assistant mode · the travel assistant opens first', ja:'アシスタントモード · 旅行アシスタントが最初の画面です', zh:'助手模式 · 打开后直接进入旅行助手', th:'โหมดผู้ช่วย · เปิดมาเป็นหน้าผู้ช่วยเดินทาง', vi:'Chế độ trợ lý · mở là vào trợ lý du lịch', es:'Modo asistente · al abrir va al asistente de viaje', ru:'Режим помощника · сначала открывается помощник по путешествиям'},
    modeCommunityToast:{ko:'커뮤니티 모드 · 여행자 커뮤니티가 첫 화면이에요', en:'Community mode · the Traveler community opens first', ja:'コミュニティモード · 旅行者コミュニティが最初の画面です', zh:'社区模式 · 打开后直接进入旅行者社区', th:'โหมดชุมชน · เปิดมาเป็นหน้าชุมชนนักเดินทาง', vi:'Chế độ cộng đồng · mở là vào Cộng đồng du khách', es:'Modo comunidad · al abrir va a la Comunidad viajera', ru:'Режим сообщества · сначала открывается сообщество путешественников'},
    modeBeechatToast:{ko:'BeeChat 모드 · 채팅 화면이 첫 화면이에요', en:'BeeChat mode · chats open first', ja:'BeeChat モード · チャット画面が最初の画面です', zh:'BeeChat 模式 · 打开后直接进入聊天', th:'โหมด BeeChat · เปิดมาเป็นหน้าแชต', vi:'Chế độ BeeChat · mở là vào màn hình chat', es:'Modo BeeChat · al abrir va al chat', ru:'Режим BeeChat · чаты открываются первыми'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  var LS_SM = 'jb356_screenmode_v1';
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast){ JB_CH3_MESSENGER.toast(m); return; } }catch(e2){}
  }
  function asstModeOn(){
    try{ if(document.documentElement.classList.contains('jbAsstMode')) return true; }catch(e){}
    try{ if(window.jb175 && typeof window.jb175.safeMode === 'function') return window.jb175.safeMode() === 'assistant'; }catch(e2){}
    return lsGet('jb175_home_mode_v1') === 'assistant';
  }
  function curMode(){
    /* v371: 두 선택을 한 줄로 표현 (translator|assistant + community|beechat) */
    try{
      if(window.jb371Modes && typeof window.jb371Modes.state === 'function'){
        var st = window.jb371Modes.state();
        return st.main === 'assistant' ? 'assistant' : (st.left === 'beechat' ? 'beechat' : 'community');
      }
    }catch(e0){}
    var m = lsGet(LS_SM) || 'normal';
    if(m === 'beechat') return 'beechat';
    if(m === 'community') return 'community';
    return asstModeOn() ? 'assistant' : 'translator';
  }
  function closeOverlays(){
    try{ if(typeof window.jbCloseMessenger === 'function'){ var a = el('ch3App'); if(a && !a.hidden) window.jbCloseMessenger(); } }catch(e0){}
    try{ var c = el('v276CommModal'); if(c && !c.hidden) c.hidden = true; }catch(e1){}
    try{ if(window.jb366UI && typeof window.jb366UI.closeSheet === 'function') window.jb366UI.closeSheet(); }catch(e2){}
  }
  function openBeechat(){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.openBeechatDirect === 'function') return window.jb356Ch3.openBeechatDirect(); }catch(e0){}
    try{ if(typeof window.jbOpenMessenger === 'function'){ window.jbOpenMessenger({}); return true; } }catch(e1){}
    return false;
  }
  function openCommunity(){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.openCommunityFromLauncher === 'function') return window.jb356Ch3.openCommunityFromLauncher(); }catch(e0){}
    try{ if(window.jb285 && typeof window.jb285.openCommunityFromTranslator === 'function' && window.jb285.openCommunityFromTranslator()) return true; }catch(e1){}
    try{ if(window.jb276 && typeof window.jb276.openCommunity === 'function') return !!window.jb276.openCommunity('left'); }catch(e2){}
    return false;
  }
  function syncTabs(){ try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e){} }
  function paintLauncher(){ try{ if(window.jb356Ch3 && typeof window.jb356Ch3.paintLauncher === 'function'){ window.jb356Ch3.paintLauncher(); } }catch(e){} }

  /* 옛 1선택 모드 (jb371Modes 가 없을 때만) */
  function setMode(mode){
    var m = (mode === 'beechat' || mode === 'community' || mode === 'assistant') ? mode : 'translator';
    if(m === 'translator'){
      lsSet(LS_SM, 'normal');
      closeOverlays();
      try{ if(asstModeOn() && window.jb175 && typeof window.jb175.switchMode === 'function') window.jb175.switchMode('translator', true); }catch(e0){}
      try{ if(window.jb175 && typeof window.jb175.toTranslator === 'function') window.jb175.toTranslator(); }catch(e1){}
      toast(t('modeTranslatorToast'));
    } else if(m === 'assistant'){
      lsSet(LS_SM, 'normal');
      try{ if(typeof window.jbCloseMessenger === 'function'){ var a = el('ch3App'); if(a && !a.hidden) window.jbCloseMessenger(); } }catch(e2){}
      try{ var c = el('v276CommModal'); if(c && !c.hidden) c.hidden = true; }catch(e3){}
      try{ if(window.jb175 && typeof window.jb175.switchMode === 'function') window.jb175.switchMode('assistant', true); }catch(e4){}
      toast(t('modeAssistantToast'));
    } else if(m === 'community'){
      lsSet(LS_SM, 'community');
      try{ if(typeof window.jbCloseMessenger === 'function'){ var a2 = el('ch3App'); if(a2 && !a2.hidden) window.jbCloseMessenger(); } }catch(e5){}
      try{ var cm = el('v276CommModal'); if(!(cm && !cm.hidden)) openCommunity(); }catch(e6){}
      toast(t('modeCommunityToast'));
    } else if(m === 'beechat'){
      lsSet(LS_SM, 'beechat');
      try{ if(asstModeOn() && window.jb175 && typeof window.jb175.switchMode === 'function') window.jb175.switchMode('translator', true); }catch(e7){}
      try{ var cm2 = el('v276CommModal'); if(cm2 && !cm2.hidden) cm2.hidden = true; }catch(e8){}
      openBeechat();
      toast(t('modeBeechatToast'));
    }
    syncTabs();
    paintAll();
    paintLauncher();
    return m;
  }

  function ensureButtons(){
    var box = el('v310CommSet'); if(!box) return;
    var wrap = box.querySelector('.v310csMode'); if(!wrap) return;
    try{ wrap.style.gridTemplateColumns = 'repeat(2,minmax(0,1fr))'; }catch(e0){}
    var mk = function(id, label, handler){
      var b = el(id);
      if(!b || b.parentNode !== wrap){
        b = document.createElement('button'); b.type = 'button'; b.id = id;
        b.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e){} handler(); });
      }
      if(b.textContent !== label) b.textContent = label;
      return b;
    };
    var modeClick = function(){
      if(window.jb371Modes) return;   /* v371: 캡처 클릭 핸들러가 처리 */
      setMode.apply(null, arguments);
    };
    var bTr = mk('v310ModeTr', t('modeTranslatorBtn'), function(){ modeClick('translator'); });
    var bAs = mk('v310ModeAs', t('modeAssistantBtn'), function(){ modeClick('assistant'); });
    var bCm = el('v310ModeCm'); var bCh = el('v310ModeCh');
    /* 2×2 순서: 번역기 | 비서 / 커뮤니티 | BeeChat */
    try{
      if(bCm && bCm.parentNode === wrap) wrap.appendChild(bCm);
      if(bCh && bCh.parentNode === wrap) wrap.appendChild(bCh);
      wrap.appendChild(bTr); wrap.appendChild(bAs); wrap.appendChild(bCm || document.createTextNode('')); wrap.appendChild(bCh || document.createTextNode(''));
    }catch(e1){}
  }
  function paintAll(){
    var box = el('v310CommSet'); if(!box) return;
    var wrap = box.querySelector('.v310csMode'); if(!wrap) return;
    try{ window.__v366FourModes = true; }catch(e0){}
    ensureButtons();
    /* v371: 두 줄에서 각각 1개씩 — 동시에 2개 on */
    try{
      if(window.jb371Modes && typeof window.jb371Modes.state === 'function'){
        var st = window.jb371Modes.state();
        var onMap = { v310ModeTr:(st.main === 'translator'), v310ModeAs:(st.main === 'assistant'), v310ModeCm:(st.left === 'community'), v310ModeCh:(st.left === 'beechat') };
        for(var id in onMap){
          if(!Object.prototype.hasOwnProperty.call(onMap, id)) continue;
          var b = el(id); if(!b) continue;
          try{ b.classList.toggle('on', !!onMap[id]); b.setAttribute('aria-pressed', onMap[id] ? 'true' : 'false'); }catch(e2){}
        }
        return;
      }
    }catch(e3){}
    var cur = curMode();
    var bs = { v310ModeTr: 'translator', v310ModeAs: 'assistant', v310ModeCm: 'community', v310ModeCh: 'beechat' };
    for(var id2 in bs){
      if(!Object.prototype.hasOwnProperty.call(bs, id2)) continue;
      var b2 = el(id2); if(!b2) continue;
      try{ b2.classList.toggle('on', bs[id2] === cur); b2.setAttribute('aria-pressed', bs[id2] === cur ? 'true' : 'false'); }catch(e1){}
    }
  }
  function hookOpens(){
    if(window.__v366SetModeWire) return; window.__v366SetModeWire = true;
    var open = function(){
      try{ window.__v366FourModes = true; }catch(e0){}
      paintAll();
      setTimeout(paintAll, 120); setTimeout(paintAll, 400);
      setTimeout(paintAll, 750); setTimeout(paintAll, 1200);
    };
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(tg.closest('#v276CommSetBtn') || tg.closest('#v310CommSetBack') || tg.closest('#v310CommSet')) open();
      }catch(e){}
    }, true);
  }
  function tick(){
    try{
      window.__v366FourModes = true;
      var box = el('v310CommSet');
      if(box && !box.hidden) paintAll();
    }catch(e){}
  }
  function init(){
    try{ window.__v366FourModes = true; }catch(e0){}
    try{ hookOpens(); }catch(e1){}
    try{ setTimeout(tick, 800); }catch(e2){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Modes')) return; }catch(eP){} tick(); }, 700); }catch(e3){}
    try{ document.addEventListener('change', function(ev){ try{ if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(tick, 400); }catch(e){} }, true); }catch(e4){}
  }
  try{ if(typeof window !== 'undefined') window.jb366Modes = { version: VERSION, T: T, t: t, curMode: curMode, setMode: setMode, paint: paintAll, ensureButtons: ensureButtons }; }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
