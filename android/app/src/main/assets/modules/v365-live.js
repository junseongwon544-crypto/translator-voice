/* =====================================================================
   v365 🔌 워커 v365 실연동 (modules/v365-live.js · v347-gems v365-loader 가 불러온다)
     · ① window.JB_CH3_API_BASE = "https://june-bee-ai.junseongwon544.workers.dev/ch3" (끝 /ch3 포함)
         - 세션이 있을 때만 실제 워커(/ch3/*)로 붙고, 로그인 전에는 기존 localStorage 목(mock) 그대로 유지
     · ② BeeChat 세션 키 통일 — jb_ch3_session (v347-beechat·v342-bridge 의 jb_ch3_session_v1 를 합친다 · 예전 값 이전)
     · ③ 위치/ID/알림 등 실연동 보조 상수 · 헬퍼 (jb365Live)
     · 버전 1.0.166 / 366 · index.html 무증가 (별도 모듈)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 369;
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var CH3_BASE = WORKER + '/ch3';
  var LS_SESSION = 'jb_ch3_session';
  var LS_SESSION_OLD = 'jb_ch3_session_v1';

  function lsGet(k){ try{ return localStorage.getItem(k) || ''; }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, v); return true; }catch(e){ return false; } }

  /* ② 세션 키 이전 — 예전 키(jb_ch3_session_v1)에 값이 있고 새 키가 비어 있으면 새 키로 옮긴다 */
  try{
    var cur = lsGet(LS_SESSION), old = lsGet(LS_SESSION_OLD);
    if(!cur && old){ lsSet(LS_SESSION, old); }
  }catch(e0){}

  /* ① /ch3 API 베이스 — 이미 다른 값이 있으면 존중, 워커 루트만 있으면 /ch3 를 붙인다 */
  try{
    var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, '');
    if(!b) window.JB_CH3_API_BASE = CH3_BASE;
    else if(b === WORKER) window.JB_CH3_API_BASE = CH3_BASE;
  }catch(e1){}

  function sessionToken(){
    try{
      if(window.JB_CH3_SESSION) return String(window.JB_CH3_SESSION);
      var t = lsGet(LS_SESSION) || lsGet(LS_SESSION_OLD);
      if(!t) return '';
      if(!lsGet(LS_SESSION)) lsSet(LS_SESSION, t);
      return t;
    }catch(e){ return ''; }
  }
  function ch3Base(){
    try{ return String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); }catch(e){ return ''; }
  }
  /* 실제 워커 모드 — 베이스와 세션이 둘 다 있을 때만 (없으면 기존 목 폴백) */
  function isLive(){ return !!(ch3Base() && sessionToken()); }
  function headers(){
    var h = { 'Content-Type':'application/json', 'Accept':'application/json' };
    var tk = sessionToken(); if(tk) h['Authorization'] = 'Bearer ' + tk;
    try{ if(window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; }catch(e){}
    return h;
  }
  /* v365 워커 호출 헬퍼 — 실패해도 조용히(null) 돌려준다 */
  function ch3Fetch(path, opts){
    opts = opts || {};
    if(!isLive() || typeof fetch !== 'function') return Promise.resolve(null);
    try{
      return fetch(ch3Base() + path, {
        method: opts.method || 'GET',
        headers: headers(),
        body: opts.body === undefined ? undefined : JSON.stringify(opts.body)
      }).then(function(r){
        return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e){ j = null; } return { ok:r.ok, status:r.status, j:j }; });
      }).catch(function(){ return null; });
    }catch(e){ return Promise.resolve(null); }
  }

  /* ③ (#19) 여행 비서 홈 오른쪽 아래 — BeeChat 알약이 SOS 버튼과 8px 겹치지 않게 SOS 위로 올린다 */
  function fixPillOverSos(){
    try{
      if(typeof document === 'undefined') return false;
      if(!document.getElementById('jb365PillCss')){
        var st = document.createElement('style'); st.id = 'jb365PillCss';
        st.textContent = 'html.jb365AiOpen #ch3Launcher{bottom:calc(102px + env(safe-area-inset-bottom,0px)) !important}';
        (document.head || document.documentElement).appendChild(st);
      }
      function sync(){
        try{
          var m = document.getElementById('aiModal');
          var open = !!(m && !m.hidden);
          var de = document.documentElement;
          if(de.classList.contains('jb365AiOpen') !== open) de.classList.toggle('jb365AiOpen', open);
        }catch(e0){}
      }
      sync();
      var m0 = document.getElementById('aiModal');
      if(m0 && typeof MutationObserver === 'function' && !m0.__jb365obs){
        m0.__jb365obs = true;
        try{ new MutationObserver(sync).observe(m0, { attributes:true, attributeFilter:['hidden','style','class'] }); }catch(e1){}
      }
      setInterval(sync, 900);
      return true;
    }catch(e){ return false; }
  }
  try{ if(typeof document !== 'undefined'){ if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fixPillOverSos); else fixPillOverSos(); } }catch(e3){}
  try{
    window.jb365Live = {
      version: VERSION, WORKER: WORKER, CH3_BASE: CH3_BASE,
      LS_SESSION: LS_SESSION, LS_SESSION_OLD: LS_SESSION_OLD,
      sessionToken: sessionToken, ch3Base: ch3Base, isLive: isLive, headers: headers, ch3Fetch: ch3Fetch,
      fixPillOverSos: fixPillOverSos
    };
  }catch(e2){}
})();
