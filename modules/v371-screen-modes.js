/* =====================================================================
   v371 🧭 화면 모드 2선택 재설계 + 겹침·중복 4종 수정 — modules/v371-screen-modes.js
     준 확정 스펙(work/screen-mode-spec.md) — 절대 변경/혼선 금지
       · 윗줄(메인 화면) : 번역기 / 비서  중 1개
       · 아랫줄(왼쪽 화면): 커뮤니티 / BeeChat 중 1개
       · 4가지 조합 (괄호 안 = 그 화면의 우하단 플로팅 버튼 · 양쪽 끝은 닫힘, 순환 없음)
         1. 번역기 · 커뮤니티 : 닫힘 | 커뮤니티(비챗) ↔ 번역기(비챗) ↔ 비서(비챗) | 닫힘
         2. 번역기 · 비챗     : 닫힘 | 비챗(커뮤니티)  ↔ 번역기(비챗) ↔ 비서(비챗) | 닫힘
         3. 비서 · 커뮤니티   : 닫힘 | 커뮤니티(비챗) ↔ 비서(비챗)   ↔ 번역기(비챗) | 닫힘
         4. 비서 · 비챗       : 닫힘 | 비챗(커뮤니티)  ↔ 비서(비챗)   ↔ 번역기(비챗) | 닫힘
     · 저장: jb371_screen_main_v1('translator'|'assistant') · jb371_screen_left_v1('community'|'beechat')
       — 옛 1선택 저장값(jb356_screenmode_v1 · jb175_home_mode_v1)은 자동 마이그레이션하고 계속 미러링한다
     · 이 모듈이 엣지 탭(화면당 좌/우 각 1개 · 끝은 닫힘)과 우하단 플로팅 버튼(항상 1개)의 최종 권한자다
     · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var KEY_MAIN = 'jb371_screen_main_v1';   /* translator | assistant */
  var KEY_LEFT = 'jb371_screen_left_v1';   /* community  | beechat   */
  var OLD_SM = 'jb356_screenmode_v1';      /* 옛 왼쪽 선택: community|beechat|normal */
  var OLD_HOME = 'jb175_home_mode_v1';     /* 옛 메인 선택: translator|assistant */
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var TAB = {
    translator:{ico:'🎙️', label:{ko:'번역기', en:'Translator', ja:'翻訳', zh:'翻译器', th:'นักแปล', vi:'Trình dịch', es:'Traductor', ru:'Переводчик'}},
    assistant:{ico:'🧳', label:{ko:'비서', en:'Assistant', ja:'アシスタント', zh:'助手', th:'ผู้ช่วย', vi:'Trợ lý', es:'Asistente', ru:'Ассистент'}},
    community:{ico:'🌏', label:{ko:'커뮤니티', en:'Community', ja:'コミュニティ', zh:'社区', th:'ชุมชน', vi:'Cộng đồng', es:'Comunidad', ru:'Сообщество'}},
    beechat:{ico:'💬', label:{ko:'BeeChat', en:'BeeChat', ja:'BeeChat', zh:'BeeChat', th:'BeeChat', vi:'BeeChat', es:'BeeChat', ru:'БиЧат'}}
  };
  var MIRROR = { main:'', left:'' };
  var _syncing = false, _syncT = 0, _inited = false, _lastPractice = 0;

  function lang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function escHtml(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function tabMeta(s){
    var r = TAB[s] || TAB.translator;
    var lb = (r.label[lang()] || r.label.en || r.label.ko || '');
    return { ico:r.ico, label:lb };
  }

  /* ---------- 상태 · 마이그레이션 · 미러링 ---------- */
  function mirror(m, l){
    if(lsGet(OLD_HOME) !== m) lsSet(OLD_HOME, m);
    if(lsGet(OLD_SM) !== l) lsSet(OLD_SM, l);
    MIRROR.main = m; MIRROR.left = l;
  }
  function state(){
    var m = lsGet(KEY_MAIN), l = lsGet(KEY_LEFT);
    if(m !== 'assistant' && m !== 'translator'){
      /* 첫 마이그레이션: 옛 1선택 값에서 메인 화면 */
      m = (lsGet(OLD_HOME) === 'assistant') ? 'assistant' : 'translator';
      lsSet(KEY_MAIN, m);
    } else {
      /* v374: 옛 경로가 jb175_home_mode_v1 을 바꿔도 화면 모드 선택(KEY_MAIN)을 뒤집지 않는다.
         (커뮤니티를 열 때 jb175 가 번역기로 바뀌며 커뮤니티 설정 하이라이트가 '번역기'로 잘못 켜지던 문제) */
    }
    if(l !== 'community' && l !== 'beechat'){
      /* 첫 마이그레이션: 옛 1선택 값에서 왼쪽 화면(옛 normal → 커뮤니티) */
      l = (lsGet(OLD_SM) === 'beechat') ? 'beechat' : 'community';
      lsSet(KEY_LEFT, l);
    } else {
      /* v374: 왼쪽 선택도 KEY_LEFT 를 우선한다 (옛 경로 값으로 뒤집지 않음) */
    }
    mirror(m, l);
    return { main:m, left:l };
  }
  function main(){ return state().main; }
  function left(){ return state().left; }
  function otherMain(){ return main() === 'assistant' ? 'translator' : 'assistant'; }
  /* 왼쪽 → 메인 → 반대쪽 메인 (일직선 · 양 끝 닫힘) */
  function order(){ var s = state(); return [s.left, s.main, otherMainOf(s.main)]; }
  function otherMainOf(m){ return m === 'assistant' ? 'translator' : 'assistant'; }

  function ch3Open(){ var a = el('ch3App'); return !!(a && !a.hidden); }
  function commOpen(){ var c = el('v276CommModal'); return !!(c && !c.hidden); }
  function aiOpen(){ var a = el('aiModal'); return !!(a && !a.hidden); }
  function currentScreen(){
    if(ch3Open()) return 'beechat';
    if(commOpen()) return 'community';
    if(aiOpen()) return 'assistant';
    return 'translator';
  }
  /* 화면별 인접 화면 — 양 끝은 '', 보조 화면(체인 밖 커뮤니티/BeeChat)은 왼쪽 닫힘 · 오른쪽 메인 */
  function neighbors(screen){
    var o = order(), i = o.indexOf(screen);
    var prev = '', next = '';
    if(i >= 0){
      prev = i > 0 ? o[i-1] : '';
      next = i < o.length - 1 ? o[i+1] : '';
    } else if(screen === 'community' || screen === 'beechat'){
      prev = ''; next = state().main;
    }
    return { prev:prev, next:next };
  }
  function swipeTarget(from, dir){
    var o = order(), i = o.indexOf(from);
    if(i < 0){
      if(from === 'community' || from === 'beechat') return (String(dir) === 'left') ? state().main : '';
      return '';
    }
    var ni = i + (String(dir) === 'right' ? -1 : 1);
    if(ni < 0 || ni >= o.length) return '';
    return o[ni];
  }

  /* ---------- 화면 전환 도우미 ---------- */
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
  }
  function openBeechatDirect(){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.openBeechatDirect === 'function'){ window.jb356Ch3.openBeechatDirect(); return true; } }catch(e0){}
    try{ if(typeof window.jbOpenMessenger === 'function'){ window.jbOpenMessenger({}); return true; } }catch(e1){}
    return false;
  }
  function closeCommunityHard(){
    try{
      var cm = el('v276CommModal');
      if(cm && !cm.hidden){
        cm.hidden = true;
        try{ cm.classList.remove('v276slidein'); }catch(e0){}
        try{ cm.style.transform = ''; cm.style.transition = ''; cm.style.willChange = ''; cm.style.visibility = ''; }catch(e1){}
      }
    }catch(e){}
  }
  function closeCh3Hard(){
    try{
      var a = el('ch3App');
      if(a && !a.hidden){
        if(typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger();
        else a.hidden = true;
      }
    }catch(e){}
  }
  function openCommunityLeft(){
    var cm = el('v276CommModal'); if(cm && !cm.hidden) return true;
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.openCommunityFromLauncher === 'function' && window.jb356Ch3.openCommunityFromLauncher()) return true; }catch(e0){}
    try{ if(window.jb276 && typeof window.jb276.openCommunity === 'function' && window.jb276.openCommunity('left')) return true; }catch(e1){}
    return false;
  }

  /* ---------- 선택 변경 (설정 2×2 버튼) ---------- */
  function setMain(v){
    var m = (v === 'assistant') ? 'assistant' : 'translator';
    lsSet(KEY_MAIN, m);
    mirror(m, state().left);
    /* 메인 화면을 고르면 그 화면으로 바로 이동 (위에 열려 있던 커뮤니티/BeeChat 은 닫는다) */
    closeCh3Hard();
    closeCommunityHard();
    try{
      if(window.jb175 && typeof window.jb175.switchMode === 'function') window.jb175.switchMode(m, true);
      else if(m === 'assistant' && window.jb175 && typeof window.jb175.openAssistant === 'function') window.jb175.openAssistant();
      else if(window.jb175 && typeof window.jb175.toTranslator === 'function') window.jb175.toTranslator();
    }catch(e){}
    if(m === 'assistant'){
      var ai0 = el('aiModal');
      if((!ai0 || ai0.hidden) && window.jb175 && typeof window.jb175.openAssistant === 'function'){ try{ window.jb175.openAssistant(); }catch(eA){} }
    }
    try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e2){}
    syncSoon();
    return m;
  }
  function setLeft(v){
    var l = (v === 'beechat') ? 'beechat' : 'community';
    lsSet(KEY_LEFT, l);
    mirror(state().main, l);
    if(l === 'beechat'){
      closeCommunityHard();
      if(!ch3Open()) openBeechatDirect();
    } else {
      closeCh3Hard();
      openCommunityLeft();
    }
    try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e2){}
    syncSoon();
    return l;
  }

  /* ---------- 메인 화면으로 복귀 (BeeChat ✕·◀·스와이프 · 커뮤니티 닫기 등) ---------- */
  function goMain(){
    try{ if(window.jb366UI && typeof window.jb366UI.closeSheet === 'function') window.jb366UI.closeSheet(); }catch(e0){}
    closeCh3Hard();
    closeCommunityHard();
    var m = state().main;
    if(m === 'assistant'){
      var ai = el('aiModal');
      if((!ai || ai.hidden) && window.jb175 && typeof window.jb175.openAssistant === 'function'){
        try{ window.jb175.openAssistant(); }catch(e1){}
      }
    } else {
      try{ if(window.jb175 && typeof window.jb175.toTranslator === 'function') window.jb175.toTranslator(); }catch(e2){}
    }
    try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e3){}
    syncSoon();
    return true;
  }

  /* ---------- 겹침·중복 검사 도우미 ---------- */
  function visibleRect(e){
    try{
      if(!e) return null;
      if(e.hidden) return null;
      var cs = window.getComputedStyle ? window.getComputedStyle(e) : null;
      if(cs && (cs.display === 'none' || cs.visibility === 'hidden')) return null;
      var r = e.getBoundingClientRect();
      if(!r || r.width < 2 || r.height < 2) return null;
      return r;
    }catch(e2){ return null; }
  }
  /* BeeChat 내부: 대화방(room) · 바텀시트(+ 무엇을 보낼까요? 등) · 내부 모달이 열려 있으면 플로팅 버튼 숨김 */
  function beechatOverlayBlocked(){
    try{
      /* v386: 예약 상세·예약·내 예약·대화방·오너 에디터에서는 플로팅 FAB 숨김 */
      try{ if(typeof window.__v386BlockFlanks === 'function' && window.__v386BlockFlanks()) return true; }catch(eVF){}
      var st = null;
      try{ st = (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e0){}
      if(st){
        if(st.view === 'room') return true;
        if(st.sheet) return true;
      }
      /* DOM 보강 — 상태 객체가 없거나 늦게 바뀐 경우에도 확실히 */
      if(qs('#ch3App .ch3-main.ch3-roommain') || qs('#ch3App .ch3-composer')) return true;
      if(qs('#ch3App .ch3-sheet-wrap')) return true;
      if(visibleRect(el('v366Sheet'))) return true;
      if(visibleRect(el('v347Modal'))) return true;
      if(visibleRect(el('v364Map'))) return true;
      if(visibleRect(el('v358CardModal'))) return true;
      if(window.jb363Add && typeof window.jb363Add.isOpen === 'function' && window.jb363Add.isOpen()) return true;
      if(window.jb364Loc && typeof window.jb364Loc.isOpen === 'function' && window.jb364Loc.isOpen()) return true;
      if(window.jb366UI && typeof window.jb366UI.isSheetOpen === 'function' && window.jb366UI.isSheetOpen()) return true;
    }catch(e){}
    return false;
  }
  /* v398 97번: HoneyWay 홈 화면에서는 여행자 커뮤니티 플로팅 버튼 숨김 — 오너 홈 하단 [내 가게 관리]·[예약 현황] 바 가림 해소 */
  function honeywayHome398(){
    try{
      var st = null; try { st = (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) ? JB_CH3_MESSENGER.getState() : null; } catch(e0){}
      if(!(st && st.open && st.view === 'tabs' && st.tab === 'autoreserve' && !st.sheet)) return false;
      var j = window.jb381; var r = (j && j.book && j.book.state) ? j.book.state() : null;
      return !!(r && r.view === 'shops' && !r.preview);
    }catch(e){ return false; }
  }
  /* 🌏 여행자 커뮤니티 플로팅 버튼 표시 조건 = BeeChat 메인 탭 화면 + 모달·시트·대화방 없음 */
  function floatingAllowed(hideAll){
    /* v390 ⚡ sync() 가 구한 overlayOpen() 결과를 그대로 쓴다 (같은 동기화 안에서 3~4번 다시 스캔하던 것 제거) */
    var hide = (typeof hideAll === 'boolean') ? hideAll : overlayOpen();
    if (honeywayHome398()) return false;
    return currentScreen() === 'beechat' && !hide && !beechatOverlayBlocked();
  }
  function overlayOpen(){
    try{
      var ids = ['v234DrawerModal','aiVoiceModal','v285FoodModal','transitModal','setModal','helpModal','noticeModal','langPanel','mapDrawer','mapModal','onboardModal','proModal','v228ProModal','packModal','aiConnectModal','aiGuideZoom','photoBox','taxiModal','sosModal','weatherModal','tipModal','airportModal','ledgerModal','ripoffModal','bigShowModal','liveFullModal','photoFullModal','v265DiaryModal','v346WorldModal','v288CourseShareModal','v238PreTripModal','v306MeetModal','v283Lightbox','v346ShortsAsk','v347Modal','v360FlightDetail','v353EventModal'];
      for(var i = 0; i < ids.length; i++){ if(visibleRect(el(ids[i]))) return true; }
      if(document.getElementsByClassName){
        /* v390 ⚡ querySelectorAll('.promodal') 전체 탐색 → 라이브 컬렉션 조회로 (매 동기화마다 ~5000 노드 스캔 제거) */
        var ps = document.getElementsByClassName('promodal');
        for(var j = 0; j < ps.length; j++){
          var p = ps[j];
          if(!p || p.id === 'aiModal' || p.id === 'v276CommModal' || p.id === 'v307PostDetail') continue;
          if(visibleRect(p)) return true;
        }
      }
    }catch(e){}
    return false;
  }

  /* ---------- 엣지 탭 ---------- */
  function setHidden(e, hide){
    try{
      if(!e) return;
      if(!!e.hidden !== !!hide) e.hidden = !!hide;
      if(e.style){
        var dv = hide ? 'none' : '';
        if(e.style.display !== dv) e.style.display = dv;
      }
    }catch(e0){}
  }
  function setText(e, tx){ try{ if(e && e.textContent !== tx) e.textContent = tx; }catch(e0){} }
  /* v413 ⚡ 같은 값을 다시 쓰지 않는다 — aria-label·title 도 setAttribute 로 쓰면 값이 같아도 변이를 일으켜 body 전역 MutationObserver 들을 깨운다 */
  function setAriaTitle(e, lab){ try{ if(e.getAttribute('aria-label') !== lab) e.setAttribute('aria-label', lab); if(e.title !== lab) e.title = lab; }catch(e0){} }
  function showPillTab(e, target, labFallbackId){
    var meta = tabMeta(target);
    if(e.hidden) e.hidden = false;
    if(e.style && e.style.display !== '') e.style.display = '';
    var ico = e.querySelector ? e.querySelector('.v283commtabIco') : null;
    if(ico) setText(ico, meta.ico);
    var lab = (e.querySelector ? e.querySelector('.v283commtabLab') : null) || (labFallbackId ? el(labFallbackId) : null);
    if(lab) setText(lab, meta.label);
    setAriaTitle(e, meta.label);
  }
  function showSwipeHintRight(e, target){
    var meta = tabMeta(target);
    if(e.hidden) e.hidden = false;
    if(e.style && e.style.display !== '') e.style.display = '';
    var lab = e.querySelector ? e.querySelector('.v178alabel') : null;
    if(lab) setText(lab, meta.label);
    setAriaTitle(e, meta.label);
  }
  function showTrEdge(e, target){
    var meta = tabMeta(target);
    var sig = target + '|' + meta.label;
    if(e.getAttribute('data-v371-edge') !== sig){
      e.setAttribute('data-v371-edge', sig);
      e.innerHTML = '<span class="v366TrEdgeIco" aria-hidden="true">' + meta.ico + '</span>' + escHtml(meta.label);
    }
    if(e.hidden) e.hidden = false;
    if(e.style && e.style.display !== '') e.style.display = '';
    setAriaTitle(e, meta.label);
  }
  function syncEdges(hideAllArg){
    try{
      var st = state();
      var screen = currentScreen();
      var nb = neighbors(screen);
      var hideAll = (typeof hideAllArg === 'boolean') ? hideAllArg : overlayOpen();
      var prev = hideAll ? '' : nb.prev;
      var next = hideAll ? '' : nb.next;

      /* 번역기 왼쪽 탭 (본문 밖) */
      var tL = el('v291TrCommTab');
      if(tL){
        if(screen === 'translator' && prev) showPillTab(tL, prev, 'v291TrCommTabLab');
        else setHidden(tL, true);
      }
      /* 번역기 오른쪽 비서 탭 (본문 밖) */
      var sR = el('swipeHintRight');
      if(sR){
        if(screen === 'translator' && next === 'assistant') showSwipeHintRight(sR, 'assistant');
        else setHidden(sR, true);
      }
      /* 비서 화면 왼쪽 탭 */
      var aL = el('v344AiLeftTab');
      if(aL){
        if(screen === 'assistant' && prev){
          showPillTab(aL, prev, 'v344AiLeftLab');
          try{ if(aL.classList){ if(prev === 'assistant') aL.classList.add('triptab'); else aL.classList.remove('triptab'); } }catch(eC0){}
        } else setHidden(aL, true);
      }
      /* 비서 화면 오른쪽 탭 (메인=비서일 때만 = 오른쪽 끝이 번역기) */
      var aR = el('v283CommTab');
      if(aR){
        if(screen === 'assistant' && next) showPillTab(aR, next, 'v283CommTabLab');
        else setHidden(aR, true);
      }
      /* 커뮤니티 화면 오른쪽 탭 → 바로 오른쪽(메인 화면) */
      var cR = el('v291CommTrTab');
      if(cR){
        if(screen === 'community' && next){
          showPillTab(cR, next, 'v291CommTrTabLab');
          try{ if(cR.classList){ if(next === 'assistant') cR.classList.add('triptab'); else cR.classList.remove('triptab'); } }catch(eC1){}
        } else setHidden(cR, true);
      }
      /* 커뮤니티 왼쪽 탭 = 항상 닫힘(왼쪽 끝) */
      setHidden(el('v291CommTripTab'), true);
      /* BeeChat 화면 오른쪽 엣지 탭 → 오른쪽(메인 화면) */
      var bR = el('v366TrEdge');
      if(bR){
        if(screen === 'beechat' && next) showTrEdge(bR, next);
        else setHidden(bR, true);
      }
    }catch(e){}
  }

  /* ---------- 우하단 플로팅 버튼 (화면마다 정확히 1개) ---------- */
  function dedupe(id){
    try{
      var all = document.querySelectorAll('#' + id);
      for(var i = 1; i < all.length; i++){
        var n = all[i];
        if(n && n.parentNode) n.parentNode.removeChild(n);
      }
    }catch(e){}
  }
  function ensureFlankEls(){
    try{ if(window.jb366Exit && typeof window.jb366Exit.ensureFlanks === 'function') window.jb366Exit.ensureFlanks(); }catch(e){}
  }
  function t356(k, fb){
    try{ if(window.jb356Ch3 && typeof window.jb356Ch3.t === 'function'){ var v = window.jb356Ch3.t(k); if(v) return String(v); } }catch(e){}
    return fb;
  }
  function captureLauncherOrig(l){
    if(!l || l.__v371orig != null) return;
    if(l.getAttribute('data-v356-mode') || (l.querySelector && l.querySelector('.v357lTx'))) return;   /* 이미 바뀐 모양이면 원본으로 저장하지 않는다 */
    l.__v371orig = l.innerHTML;
    l.__v371origAria = l.getAttribute('aria-label');
    l.__v371origTitle = l.title;
  }
  function restoreLauncher(l){
    if(!l) return;
    if(l.__v356orig != null && l.__v371orig == null){ l.__v371orig = l.__v356orig; l.__v371origAria = l.__v356origAria; l.__v371origTitle = l.__v356origTitle; }
    captureLauncherOrig(l);
    var morphed = !!(l.getAttribute('data-v356-mode') || (l.classList && l.classList.contains('v357lcm')));
    if(morphed && l.__v371orig != null){
      try{ l.removeAttribute('data-v356-mode'); l.classList.remove('v357lcm'); }catch(e0){}
      try{ l.innerHTML = l.__v371orig; }catch(e1){}
      try{ if(l.__v371origAria != null) l.setAttribute('aria-label', l.__v371origAria); if(l.__v371origTitle != null) l.title = l.__v371origTitle; }catch(e2){}
    }
  }
  /* 번역기 화면의 BeeChat 알약이 「원터치 말하기」 버튼(#v334TapSrc·#v334TapTgt)을 가리지 않게 위로 올린다
     v413 ⚡ 매번 style.bottom="" 로 지우고 다시 쓰면(같은 값이어도) 속성 변이가 생겨 body 전역 MutationObserver 들이 300ms 마다 깨어났다 →
     bottom 이 없는 기본 위치 사각형을 한 번만 재어 캐시(l.__v371def)해 두고, 그 사각형이 버튼과 겹칠 때만 · 값이 다를 때만 쓴다.
     캐시는 화면 폭·높이나 알약 크기가 바뀌면(회전 등) 다시 잰다 */
  function adjustLauncher(l, screen){
    try{
      if(!l) return;
      var cur = l.style ? String(l.style.bottom || '') : '';
      var vw = window.innerWidth || (document.documentElement && document.documentElement.clientWidth) || 0;
      var vh = window.innerHeight || (document.documentElement && document.documentElement.clientHeight) || 0;
      if(screen !== 'translator'){
        if(cur !== '' && l.style) l.style.bottom = '';
        if(l.getAttribute('data-v371-avoid')) l.removeAttribute('data-v371-avoid');
        return;
      }
      var c = l.__v371def;
      if(!c || c.vw !== vw || c.vh !== vh || c.w !== l.offsetWidth || c.h !== l.offsetHeight){
        if(cur !== '' && l.style) l.style.bottom = '';
        var r0 = l.getBoundingClientRect();
        if(!r0 || r0.width < 2 || r0.height < 2){ if(cur !== '' && l.style) l.style.bottom = cur; return; }
        c = l.__v371def = { vw:vw, vh:vh, w:l.offsetWidth, h:l.offsetHeight, left:r0.left, top:r0.top, right:r0.right, bottom:r0.bottom };
        if(cur !== '' && l.style && l.style.bottom !== cur) l.style.bottom = cur;
      }
      var minTop = 0;
      var ids = ['v334TapSrc', 'v334TapTgt'];
      for(var i = 0; i < ids.length; i++){
        var r = visibleRect(el(ids[i]));
        if(!r) continue;
        var ix = Math.min(c.right, r.right) - Math.max(c.left, r.left);
        var iy = Math.min(c.bottom, r.bottom) - Math.max(c.top, r.top);
        if(ix > 0 && iy > 0){ if(!minTop || r.top < minTop) minTop = r.top; }
      }
      var want = '';
      if(minTop && vh){
        var b = Math.round(vh - (minTop - 8));
        if(b > 40 && b < vh) want = b + 'px';
      }
      if(want){
        if(l.style && l.style.bottom !== want) l.style.bottom = want;
        if(l.getAttribute('data-v371-avoid') !== '1') l.setAttribute('data-v371-avoid', '1');
      } else {
        if(cur !== '' && l.style) l.style.bottom = '';
        if(l.getAttribute('data-v371-avoid')) l.removeAttribute('data-v371-avoid');
      }
    }catch(e){}
  }
  function syncFloating(hideAllArg){
    try{
      var screen = currentScreen();
      var hideAll = (typeof hideAllArg === 'boolean') ? hideAllArg : overlayOpen();
      dedupe('v366CommBtn'); dedupe('v366TrEdge');
      var l = el('ch3Launcher');
      var cb = el('v366CommBtn');
      if(l) captureLauncherOrig(l);

      /* 🌏 여행자 커뮤니티 플로팅 버튼 — BeeChat 메인 탭 화면(친구/채팅/단체방/자동 예약/요청)이고
         대화방·바텀시트·모달이 열려 있지 않을 때만 1개 */
      if(cb){
        var showCb = floatingAllowed(hideAll);
        setHidden(cb, !showCb);
        if(showCb){
          var lab = t356('launcherToComm', '여행자 커뮤니티').replace(/^🌏\s*/, '');
          var sig = 'comm|' + lab;
          if(cb.getAttribute('data-v371-fl') !== sig || !cb.querySelector('span span')){
            cb.setAttribute('data-v371-fl', sig);
            cb.innerHTML = '<span aria-hidden="true">🌏</span><span>' + escHtml(lab) + '</span>';
            try{ cb.setAttribute('aria-label', t356('launcherToComm', '🌏 여행자 커뮤니티')); }catch(e0){}
          }
        }
      }

      /* 💬 BeeChat 알약 — 번역기/비서/커뮤니티 화면에서만 1개 (BeeChat 화면에서는 숨김) */
      if(l){
        if(screen === 'beechat'){
          setHidden(l, true);
          if(l.getAttribute('data-v371-avoid')){ l.removeAttribute('data-v371-avoid'); if(l.style) l.style.bottom = ''; }
        } else {
          restoreLauncher(l);
          var reason = '';
          try{ if(window.jb346 && typeof window.jb346.launcherHiddenReason === 'function') reason = String(window.jb346.launcherHiddenReason() || ''); }catch(e1){}
          var hide = hideAll || !!reason || !!window.JB_CH3_HIDE_LAUNCHER;
          setHidden(l, hide);
          if(!hide) adjustLauncher(l, screen);
        }
      }
    }catch(e){}
  }

  /* ---------- 설정 2×2 하이라이트 (2개 동시에 on) ---------- */
  function paintSettings(){
    try{
      var st = state();
      var map = { v310ModeTr:(st.main === 'translator'), v310ModeAs:(st.main === 'assistant'), v310ModeCm:(st.left === 'community'), v310ModeCh:(st.left === 'beechat') };
      for(var id in map){
        if(!Object.prototype.hasOwnProperty.call(map, id)) continue;
        var b = el(id); if(!b) continue;
        try{ b.classList.toggle('on', !!map[id]); b.setAttribute('aria-pressed', map[id] ? 'true' : 'false'); }catch(e0){}
      }
    }catch(e){}
  }

  /* ---------- 전체 동기화 ---------- */
  function sync(){
    if(_syncing) return;
    _syncing = true;
    try{
      state();
      paintSettings();
      if(ch3Open()) ensureFlankEls();
      /* v390 ⚡ 모달 열림 스캔(overlayOpen)은 sync 한 번에 1회만 — syncEdges·syncFloating 와 공유 */
      var hideAll = overlayOpen();
      syncEdges(hideAll);
      syncFloating(hideAll);
    }catch(e){} finally { _syncing = false; }
  }
  function syncSoon(){
    try{ if(_syncT) return; _syncT = setTimeout(function(){ _syncT = 0; try{ sync(); }catch(e){} }, 40); }catch(e){}
  }

  /* ---------- #ch3Launcher 클릭 가로채기 (화면 모드 규칙) ---------- */
  function openBeechatFromLauncher(){
    var screen = currentScreen();
    if(screen === 'beechat') return false;
    if(screen === 'community') closeCommunityHard();
    openBeechatDirect();
    syncSoon();
    return true;
  }
  function wireClicks(){
    if(window.__v371Click) return; window.__v371Click = true;
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        /* 왼쪽 엣지 탭 스와이프 직후 따라오는 click 은 무시 */
        if(tg.closest('#v291TrCommTab') && (Date.now() - (window.__v371EdgeSwAt || 0) < 500)){
          try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(eSW){}
          return;
        }
        /* 설정 2×2 모드 버튼 */
        var mb = tg.closest('#v310ModeTr,#v310ModeAs,#v310ModeCm,#v310ModeCh');
        if(mb && mb.id){
          try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e0){}
          if(mb.id === 'v310ModeTr') setMain('translator');
          else if(mb.id === 'v310ModeAs') setMain('assistant');
          else if(mb.id === 'v310ModeCm') setLeft('community');
          else if(mb.id === 'v310ModeCh') setLeft('beechat');
          return;
        }
        /* BeeChat 알약 */
        if(tg.closest('#ch3Launcher')){
          if(currentScreen() === 'beechat') return;
          try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
          openBeechatFromLauncher();
          return;
        }
      }catch(e){}
    }, true);
  }

  /* ---------- 왼쪽 엣지 탭(#v291TrCommTab)을 왼쪽 선택=BeeChat 일 때 오른쪽으로 밀면 BeeChat ---------- */
  function wireEdgeSwipeFix(){
    try{
      var tab = el('v291TrCommTab'); if(!tab || tab.__v371sw) return; tab.__v371sw = true;
      var drag = null;
      tab.addEventListener('touchstart', function(ev){ try{ var t = ev && ev.touches && ev.touches[0]; if(t) drag = { x:Number(t.clientX) || 0 }; }catch(e0){} }, { passive:true });
      tab.addEventListener('touchmove', function(ev){
        try{
          if(!drag) return;
          var t = ev && ev.touches && ev.touches[0]; if(!t) return;
          var dx = (Number(t.clientX) || 0) - drag.x;
          if(dx >= 22){
            drag = null;
            var st = state();
            if(st.main === 'translator' && st.left === 'beechat'){
              try{ ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); if(ev.cancelable) ev.preventDefault(); }catch(e1){}
              window.__v371EdgeSwAt = Date.now();
              openBeechatDirect();
              syncSoon();
            }
          }
        }catch(e2){}
      }, true);
      tab.addEventListener('touchend', function(){ drag = null; }, { passive:true });
      tab.addEventListener('touchcancel', function(){ drag = null; }, { passive:true });
    }catch(e){}
  }

  /* ---------- v291SyncEdgeTabs 래핑 (모듈 호출 → 원래 처리 뒤 우리 규칙 적용) ---------- */
  function wrapEdgeSync(){
    try{
      var prev = window.v291SyncEdgeTabs;
      if(typeof prev !== 'function' || prev.__v371wrap) return;
      var w = function(hideOverride){
        var r = false;
        try{ r = prev.apply(this, arguments); }catch(e0){}
        try{ sync(); }catch(e1){}
        return r;
      };
      w.__v371wrap = true;
      window.v291SyncEdgeTabs = w;
    }catch(e){}
  }
  /* ---------- jb285 스와이프 ring/target = 4조합 일직선 순서 ---------- */
  function overrideSwipe(){
    try{
      if(window.jb285){
        window.jb285.swipeRing = function(){ return order(); };
        window.jb285.swipeTarget = function(from, dir){ return swipeTarget(from, dir); };
      }
    }catch(e){}
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v371Css')) return;
      var st = document.createElement('style'); st.id = 'v371Css';
      st.textContent =
        /* 레거시 › 대화(#swipeHintLeft) 는 새 2선택 화면 모드에서는 쓰지 않는다 */
        '#swipeHintLeft{display:none !important}' +
        '#v291CommTripTab{display:none !important}' +
        '#v366CommBtn[hidden],#v366TrEdge[hidden],#ch3Launcher[hidden]{display:none !important}' +
        /* 설정 2×2 — 두 줄(메인/왼쪽) 라벨 없이 버튼만으로 구분되게 행간을 살짝 띄운다 */
        '#v310CommSet .v310csMode{gap:7px 7px !important}' +
        '#v310CommSet .v310csMode button.on{font-weight:900 !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* v390 ⚡ BeeChat 내부(#ch3App 자손)의 hidden·class 변화는 ch3App 전용 관찰자(childList)와 300ms 점검이 처리한다.
     body 전체를 감시하는 이 관찰자는 #ch3App 바깥의 변화(모달·시트·화면 전환)에만 반응하게 걸러 낸다. */
  function onlyCh3Muts(muts){
    try{
      var app = el('ch3App'); if(!app) return false;
      for(var i = 0; i < muts.length; i++){
        var t = muts[i] && muts[i].target;
        if(!t || t === app) return false;
        if(!app.contains(t)) return false;
      }
      return true;
    }catch(eCM){ return false; }
  }
  /* ---------- 초기화 ---------- */
  function init(){
    if(_inited) return; _inited = true;
    try{ injectCss(); }catch(e0){}
    try{ state(); }catch(e1){}
    try{ wrapEdgeSync(); }catch(e2){}
    try{ overrideSwipe(); }catch(e3){}
    try{ wireClicks(); }catch(e4){}
    try{ wireEdgeSwipeFix(); }catch(e5){}
    try{ if(window.jb285) { window.jb285.swipeRing = function(){ return order(); }; window.jb285.swipeTarget = function(f, d){ return swipeTarget(f, d); }; } }catch(e6){}
    /* DOM 변화 감지(모달·화면 열림/닫힘) — 40ms 디바운스 */
    try{
      if(typeof MutationObserver !== 'undefined' && document.body){
        var mo = new MutationObserver(function(muts){ try{ if(muts && muts.length && onlyCh3Muts(muts)) return; }catch(eMF){} syncSoon(); });
        mo.observe(document.body, { attributes:true, attributeFilter:['hidden','class'], subtree:true, childList:false });
      }
    }catch(e7){}
    /* BeeChat 내부 화면 전환(대화방 ↔ 탭, 시트 열림/닫힘)은 #ch3App 자식이 통째로 바뀐다 */
    try{ attachCh3Obs(); }catch(e7b){}
    try{ window.addEventListener('resize', function(){ syncSoon(); }, { passive:true }); }catch(e8){}
    try{ window.addEventListener('orientationchange', function(){ syncSoon(); }, { passive:true }); }catch(e9){}
    try{ window.addEventListener('scroll', function(){ syncSoon(); }, { passive:true, capture:true }); }catch(e10){}
    /* 주기 점검 */
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v371Mode')) return; }catch(eP){}
        try{ hookEdgeTabWire(); }catch(eH){}
        try{ sync(); }catch(eS){}
      }, 300);
    }catch(e11){}
    try{ setTimeout(function(){ sync(); wireEdgeSwipeFix(); }, 0); }catch(e12){}
    try{ setTimeout(function(){ sync(); }, 250); }catch(e13){}
    try{ setTimeout(function(){ sync(); }, 700); }catch(e14){}
    try{ setTimeout(function(){ sync(); }, 1500); }catch(e15){}
  }
  /* index.html 안 wireTab 은 #v291TrCommTab 에 touchmove 처리기를 직접 건다 → 우리 눈금(22px)과 같으므로 제거하지 않고 위에서 막는다 */
  function hookEdgeTabWire(){ try{ wireEdgeSwipeFix(); attachCh3Obs(); }catch(e){} }
  function attachCh3Obs(){
    try{
      if(typeof MutationObserver === 'undefined') return;
      var a = el('ch3App'); if(!a || a.__v371Obs) return; a.__v371Obs = true;
      var mo2 = new MutationObserver(function(){ syncSoon(); });
      mo2.observe(a, { childList:true, attributes:true, attributeFilter:['hidden','class'], subtree:false });
    }catch(e){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb371Modes = {
        version: VERSION,
        keys: { main:KEY_MAIN, left:KEY_LEFT },
        state: state, main: main, left: left, otherMain: otherMain, order: order,
        neighbors: neighbors, swipeRing: order, swipeTarget: swipeTarget,
        currentScreen: currentScreen, setMain: setMain, setLeft: setLeft, goMain: goMain,
        sync: sync, syncSoon: syncSoon, syncEdges: syncEdges, syncFloating: syncFloating, paintLauncher: syncFloating,
        paintSettings: paintSettings, isBeechatScreen: function(){ return currentScreen() === 'beechat'; },
        beechatOverlayBlocked: beechatOverlayBlocked, floatingAllowed: floatingAllowed,
        tabMeta: tabMeta, adjustLauncher: function(){ try{ var l = el('ch3Launcher'); if(l) adjustLauncher(l, currentScreen()); }catch(e){} }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
