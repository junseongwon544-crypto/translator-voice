/* =====================================================================
   v356 ④ BeeChat (modules/v356-beechat.js)
     D2 헤더 빈 네모 버튼 → QR SVG (v347-beechat.js 직접 수정) · 여기서는 상태 점검
     D3 BeeChat → 번역기 복귀 규칙
        · ✕ · 노란 벌 로고 탭 · 폰 < 뒤로가기 → 대기 모드 전환 + 즉시 번역기 복귀
        · 폰 홈(○) · 백그라운드 전환(visibilitychange/onPause) → 대기 전환
        · 다음 일반 아이콘 실행 → 번역기 메인 시작 (BeeChat 전용 바로가기·알림 탭은 직행)
     D4 커뮤니티 설정 → 화면 모드에 3번째 💬 BeeChat 모드 (7개 국어)
        · 선택 시 BeeChat 채팅 화면이 디폴트 · 우하단 노란 플로팅 버튼이
          BeeChat → 여행자 커뮤니티 로 바뀌어 탭 시 즉시 양방향 전환
     D5 단체방 유지 기간 3분리 문구·클라이언트 상태
        · ⚡ 번개방 24시간 · 🤝 동행방 여행 날짜 지날 때까지(미입력 시 7일) · 👥 일반 친구 단체방 계속 유지
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    modeBeechat:{ko:'BeeChat', en:'BeeChat', ja:'BeeChat', zh:'BeeChat', th:'BeeChat', vi:'BeeChat', es:'BeeChat', ru:'БиЧат'},
    modeBeechatToast:{ko:'BeeChat 모드 · 채팅 화면이 첫 화면이에요', en:'BeeChat mode · chats open first', ja:'BeeChat モード · チャット画面が最初の画面です', zh:'BeeChat 模式 · 打开后直接进入聊天', th:'โหมด BeeChat · เปิดมาเป็นหน้าแชต', vi:'Chế độ BeeChat · mở là vào màn hình chat', es:'Modo BeeChat · al abrir va al chat', ru:'Режим BeeChat · чаты открываются первыми'},
    modeCommunity:{ko:'커뮤니티', en:'Community', ja:'コミュニティ', zh:'社区', th:'ชุมชน', vi:'Cộng đồng', es:'Comunidad', ru:'Сообщество'},
    modeCommunityToast:{ko:'커뮤니티 모드 · 여행자 커뮤니티가 첫 화면이에요', en:'Community mode · the Traveler community opens first', ja:'コミュニティモード · 旅行者コミュニティが最初の画面です', zh:'社区模式 · 打开后直接进入旅行者社区', th:'โหมดชุมชน · เปิดมาเป็นหน้าชุมชนนักเดินทาง', vi:'Chế độ cộng đồng · mở là vào Cộng đồng du khách', es:'Modo comunidad · al abrir va a la Comunidad viajera', ru:'Режим сообщества · сначала открывается сообщество путешественников'},
    launcherToComm:{ko:'여행자 커뮤니티', en:'Traveler community', ja:'旅行者コミュニティ', zh:'旅行者社区', th:'ชุมชนนักเดินทาง', vi:'Cộng đồng du khách', es:'Comunidad viajera', ru:'Сообщество путешественников'},
    launcherToChat:{ko:'BeeChat', en:'BeeChat', ja:'BeeChat', zh:'BeeChat', th:'BeeChat', vi:'BeeChat', es:'BeeChat', ru:'БиЧат'},
    gLegendHead:{ko:'👥 단체방 유지 기간', en:'👥 Group room lifetime', ja:'👥 グループ部屋の保持期間', zh:'👥 群聊保留期限', th:'👥 ระยะเวลาห้องกลุ่ม', vi:'👥 Thời hạn phòng nhóm', es:'👥 Duración de salas grupales', ru:'👥 Срок действия группового номера'},
    gFlash:{ko:'⚡ 번개방 — 48시간 뒤 자동 삭제', en:'⚡ Flash room — auto-deleted after 48 hours', ja:'⚡ フラッシュ部屋 — 48時間後に自動削除', zh:'⚡ 快闪房 — 48 小时后自动删除', th:'⚡ ห้องนัดด่วน — ลบอัตโนมัติหลัง 48 ชั่วโมง', vi:'⚡ Phòng nhanh — tự xóa sau 48 giờ', es:'⚡ Sala exprés — se borra a las 48 horas', ru:'⚡ Флеш-комната — автоматически удаляется через 48 часов.'},
    gMeet:{ko:'🤝 동행방 — 여행 종료 다음 날 자동 삭제', en:'🤝 Meetup room — auto-deleted the day after the trip ends', ja:'🤝 同行部屋 — 旅行終了の翌日に自動削除', zh:'🤝 同行房 — 旅行结束次日自动删除', th:'🤝 ห้องเดินทางด้วยกัน — ลบอัตโนมัติในวันถัดจากสิ้นสุดทริป', vi:'🤝 Phòng đồng hành — tự xóa vào ngày sau khi kết thúc chuyến đi', es:'🤝 Sala de compañeros — se borra el día siguiente al fin del viaje', ru:'🤝 Комната для встреч — автоматически удаляется на следующий день после окончания поездки.'},
    gFriend:{ko:'👥 일반 친구 단체방 — 계속 유지 (나가기·삭제 전까지)', en:'👥 Friend group room — kept until you leave or delete it', ja:'👥 友達グループ部屋 — 退出・削除まで保持', zh:'👥 普通好友群 — 持续保留（离开或删除前）', th:'👥 ห้องกลุ่มเพื่อนทั่วไป — เก็บต่อเนื่องจนกว่าจะออกหรือลบ', vi:'👥 Phòng nhóm bạn bè — giữ đến khi rời hoặc xóa', es:'👥 Sala de grupo de amigos — se conserva hasta salir o borrarla', ru:'👥 Комната группы друзей — сохраняется до тех пор, пока вы ее не покинете или не удалите.'},
    gClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    dayUnit:{ko:'일', en:'d', ja:'日', zh:'天', th:'วัน', vi:'ngày', es:'d', ru:'д'}
  };
  function t(k, vars){
    var row = T[k] || {};
    var s = L(row) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  var LS_SCREENMODE = 'jb356_screenmode_v1';
  var LS_BG_STANDBY = 'jb356_ch3_bg_standby_v1';

  function ch3Open(){ var a = el('ch3App'); return !!(a && !a.hidden); }
  function screenMode(){ return lsGet(LS_SCREENMODE) || 'normal'; }
  function isBeechatMode(){ return screenMode() === 'beechat'; }
  function isCommunityMode(){ return screenMode() === 'community'; }
  function isModeCycle(){ var m = screenMode(); return m === 'beechat' || m === 'community'; }

  /* ---------- D3: BeeChat → 번역기 복귀 ---------- */
  function closeCh3ByApi(){
    /* ch3-messenger 의 닫기 버튼 핸들러를 그대로 이용한다 */
    var a = el('ch3App'); if(!a || a.hidden) return false;
    var b = a.querySelector('.ch3-header [data-act="close"]');
    if(b && b.click){ b.click(); return true; }
    a.hidden = true; return true;
  }
  function goTranslatorMain(){
    /* v371: 두 선택 화면 모드 — 메인 화면(번역기 또는 비서)으로 복귀 */
    try{ if(window.jb371Modes && typeof window.jb371Modes.goMain === 'function') return window.jb371Modes.goMain(); }catch(e371){}
    try{
      /* 비서 모드여도 번역기 메인이 먼저 보이게 */
      if(document.documentElement.classList.contains('jbAsstMode')){
        try{ if(window.jb285 && window.jb285.modeToggle && window.jb285.swipeMode && window.jb285.swipeMode() === 'assistant') window.jb285.modeToggle(); }catch(e0){}
      }
      if(window.jb175 && typeof window.jb175.toTranslator === 'function'){ window.jb175.toTranslator(); }
      else {
        var ai = el('aiModal'); if(ai && !ai.hidden) ai.hidden = true;
        var cm = el('v276CommModal'); if(cm && !cm.hidden) cm.hidden = true;
      }
      /* v366 (#37): 뒤에 깔려 있던 여행자 커뮤니티 모달도 함께 닫는다 — 커뮤니티로 떨어지던 문제 */
      try{ var cmx = el('v276CommModal'); if(cmx && !cmx.hidden) cmx.hidden = true; }catch(eCx){}
      try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e1){}
      try{ document.documentElement.classList.remove('jb353aiopen'); }catch(e2){}
    }catch(e){}
    return true;
  }
  function standbyTranslator(){
    /* 대기 모드 전환 + 번역기 즉시 복귀 */
    try{ if(typeof window.v157MuteSpeech === 'function') window.v157MuteSpeech('ch3return'); }catch(e0){}
    try{ if(typeof window.stopDialog === 'function') window.stopDialog(true); }catch(e1){}
    try{ if(window.dialogOn && typeof window.stopAutoDialog === 'function') window.stopAutoDialog(true); }catch(e2){}
    closeCh3ByApi();
    setTimeout(goTranslatorMain, 30);
    return true;
  }
  /* v369: 폰 ◀ 뒤로가기 한 칸 — 열린 시트·모달을 먼저 닫고, 대화방 안이면 번역기로 나가지 않고 목록 탭으로.
     처리했으면 true (그 아래에서만 standbyTranslator 로 번역기 복귀). 헤더 ✕ 는 지금처럼 번역기로 복귀. */
  function ch3BackStep(){
    try{ if(window.jb363Add && typeof window.jb363Add.isOpen === 'function' && window.jb363Add.isOpen()){ window.jb363Add.close(); return true; } }catch(e0){}
    try{ var m347 = el('v347Modal'); if(m347 && !m347.hidden && window.jb347Ch3 && typeof window.jb347Ch3.closeModal === 'function'){ window.jb347Ch3.closeModal(); return true; } }catch(e1){}
    try{ if(window.jb364Loc && typeof window.jb364Loc.isOpen === 'function' && window.jb364Loc.isOpen()){ window.jb364Loc.closeSheet(); return true; } }catch(e2){}
    try{ var mp = el('v364Map'); if(mp && !mp.hidden && window.jb364Loc && typeof window.jb364Loc.closeMap === 'function'){ window.jb364Loc.closeMap(); return true; } }catch(e3){}
    try{ if(window.jb366UI && typeof window.jb366UI.isSheetOpen === 'function' && window.jb366UI.isSheetOpen()){ window.jb366UI.closeSheet(); return true; } }catch(e4){}
    try{ if(window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.back === 'function') return !!window.JB_CH3_MESSENGER.back(); }catch(e5){}
    return false;
  }
  function wireReturnRules(){
    if(window.__v356Ch3Wire) return; window.__v356Ch3Wire = true;
    /* ✕ · 노란 벌 로고 → 대기 + 번역기 복귀 */
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(!tg.closest('#ch3App')) return;
        if(tg.closest('.ch3-header [data-act="close"]') || tg.closest('.ch3-header .ch3-bee')){
          setTimeout(standbyTranslator, 0);
        }
      }catch(e){}
    }, true);
    /* 폰 < 뒤로가기 (history popstate) — v369: 대화방 안이면 번역기로 나가지 않고 목록 탭으로, 시트가 열렸으면 시트를 먼저 닫는다 */
    try{
      window.addEventListener('popstate', function(){
        if(ch3Open()){
          try{ history.pushState({ ch3:1 }, ''); }catch(e0){}
          if(ch3BackStep()) return;
          standbyTranslator();
        }
      });
    }catch(e1){}
    /* v372: 폰 홈(○) · 백그라운드(다른 앱·갤러리 다녀오기) → 화면을 닫지 않는다.
       복귀하면 방금 쓰던 화면(BeeChat 대화방/탭 포함)을 그대로 유지한다 (준 제보 02:08) */
    try{
      document.addEventListener('visibilitychange', function(){
        try{
          if(document.hidden){ lsSet(LS_BG_STANDBY, '0'); }
          else { lsSet(LS_BG_STANDBY, '0'); }
        }catch(e){}
      });
    }catch(e2){}
    /* 앱이 백그라운드에서 돌아올 때(네이티브 onPause/onResume 훅이 있으면 함께) — v372: 유지 */
    try{
      if(typeof window.jb342 && typeof window.jb342.on === 'function'){
        window.jb342.on('pause', function(){ /* v372: 화면 유지 */ });
        window.jb342.on('resume', function(){ /* v372: 화면 유지 */ });
      }
    }catch(e3){}
  }

  /* ---------- D4 (v357 ⑭): 화면 모드 2개 — 💬 BeeChat 모드 | 🌏 커뮤니티 모드 · 작은 아이콘으로 두 화면 순환 ---------- */
  function openCommunityFromLauncher(){
    try{
      var ai = el('aiModal');
      if(window.jb276 && typeof window.jb276.openCommunity === 'function' && ai && !ai.hidden){
        if(window.jb276.openCommunity('left')) return true;
      }
    }catch(e0){}
    try{ if(window.jb285 && typeof window.jb285.openCommunityFromTranslator === 'function'){ if(window.jb285.openCommunityFromTranslator()) return true; } }catch(e1){}
    try{ if(window.jb276 && typeof window.jb276.openCommunity === 'function'){ return !!window.jb276.openCommunity('left'); } }catch(e2){}
    return false;
  }
  function openBeechatDirect(){
    try{ if(typeof window.jbOpenMessenger === 'function'){ window.jbOpenMessenger({}); return true; } }catch(e0){}
    try{ if(window.jb342 && typeof window.jb342.openBeeChat === 'function'){ window.jb342.openBeeChat(); return true; } }catch(e1){}
    return false;
  }
  function openBeechat(){
    /* v357 ⑯: l.click() 재진입(캡처 핸들러 재귀) 대신 직접 API — 순환 모드에선 런처를 거치지 않는다 */
    if(isModeCycle()) return openBeechatDirect();
    try{
      var l = el('ch3Launcher'); if(l && l.click){ l.click(); return true; }
    }catch(e0){}
    return openBeechatDirect();
  }
  /* 두 화면 순환 모드에서는 #ch3App 이 떠 있어도 런처(작은 아이콘)를 숨기지 않는다 */
  function hookLauncherReason(){
    try{
      var j = window.jb346;
      if(!j || typeof j.launcherHiddenReason !== 'function' || j.launcherHiddenReason.__v357cyc) return;
      var prev = j.launcherHiddenReason;
      var w = function(){ var r = prev.apply(this, arguments); if(r === 'ch3App' && isModeCycle()) return ''; return r; };
      w.__v357cyc = true;
      j.launcherHiddenReason = w;
    }catch(e){}
  }
  function restoreLauncher(l){
    if(!l || !l.__v356cyc) return;
    l.__v356cyc = false;
    try{ l.removeAttribute('data-v356-mode'); l.classList.remove('v357lcm'); }catch(e0){}
    if(l.__v356orig != null) try{ l.innerHTML = l.__v356orig; }catch(e1){}
    try{ if(l.__v356origAria != null) l.setAttribute('aria-label', l.__v356origAria); }catch(e2){}
    try{ if(l.__v356origTitle != null) l.title = l.__v356origTitle; }catch(e3){}
  }
  function paintLauncher(){
    /* v371: 화면별 우하단 플로팅 버튼 1개 규칙은 jb371Modes 가 맡는다 */
    try{ if(window.jb371Modes && typeof window.jb371Modes.paintLauncher === 'function'){ window.jb371Modes.paintLauncher(); return; } }catch(e371p){}
    var l = el('ch3Launcher'); if(!l) return;
    var comm = el('v276CommModal'); var inComm = !!(comm && !comm.hidden);
    var ch3 = el('ch3App'); var inCh3 = !!(ch3 && !ch3.hidden);
    /* v362: 두 화면 전환 알약은 여행자 커뮤니티 창 ↔ BeeChat 화면 사이에서만 바뀐다.
       번역기·비서 화면(둘 다 닫힘)에서는 화면 모드와 상관없이 일반 💬 BeeChat 알약 그대로(모양·문구·클릭). */
    if(!isModeCycle() || (!inComm && !inCh3)){ restoreLauncher(l); return; }
    if(l.__v356orig == null){
      try{ l.__v356orig = l.innerHTML; l.__v356origAria = l.getAttribute('aria-label'); l.__v356origTitle = l.title; }catch(e2){}
    }
    /* 작은 아이콘 = 지금 큰 화면의 '반대쪽' — 커뮤니티 화면이면 💬 BeeChat, BeeChat 화면이면 🌏 여행자 커뮤니티 */
    var other = inComm ? 'chat' : 'comm';
    var lab = other === 'chat' ? t('launcherToChat') : t('launcherToComm');
    var ico = other === 'chat' ? '💬' : '🌏';
    var sig = other + '|' + lab;
    if(l.getAttribute('data-v356-mode') !== sig || !l.querySelector('.v357lTx')){
      l.setAttribute('data-v356-mode', sig);
      l.__v356cyc = true;
      l.innerHTML = '<span class="v357lIco" aria-hidden="true">' + ico + '</span><span class="v357lTx">' + lab.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</span>';
      l.setAttribute('aria-label', lab); l.title = lab;
    }
    try{ l.classList.add('v357lcm'); }catch(e3){}
    /* BeeChat 화면 위에서도 작은 아이콘을 유지 — 다른 모달(일기·설정 등)이 덮으면 그때만 숨긴다 */
    var reason = '';
    try{ if(window.jb346 && typeof window.jb346.launcherHiddenReason === 'function') reason = String(window.jb346.launcherHiddenReason() || ''); }catch(e4){}
    var hide = !!reason || !!window.JB_CH3_HIDE_LAUNCHER;
    try{ if(!!l.hidden !== !!hide) l.hidden = hide; }catch(e5){}
  }
  function wireLauncherHook(){
    if(window.__v356LauncherWire) return; window.__v356LauncherWire = true;
    /* 캡처 단계에서 순환 모드일 때 런처 클릭을 가로채 두 화면(커뮤니티 ↔ BeeChat)을 순환한다 */
    document.addEventListener('click', function(ev){
      try{
        if(window.jb371Modes) return;   /* v371: jb371Modes 캡처 클릭이 처리 */
        if(!isModeCycle()) return;
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(!tg.closest('#ch3Launcher')) return;
        if(window.__v356Busy) return;
        window.__v356Busy = true;
        setTimeout(function(){ window.__v356Busy = false; }, 500);
        var comm = el('v276CommModal'); var inComm = !!(comm && !comm.hidden);
        var ch3 = el('ch3App'); var inCh3 = !!(ch3 && !ch3.hidden);
        try{ ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation(); }catch(e0){}
        /* v357 ⑯: 번역기 화면(둘 다 닫힘)에서 누르면 언제나 BeeChat — 순환은 실제로 열려 있는 두 화면 사이에서만 */
        if(inComm){
          try{ comm.hidden = true; }catch(eC){}
          openBeechatDirect();
        } else if(inCh3){
          try{ if(typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); else ch3.hidden = true; }catch(eX){}
          openCommunityFromLauncher();
        } else {
          openBeechatDirect();
        }
        setTimeout(paintLauncher, 60); setTimeout(paintLauncher, 280);
      }catch(e){}
    }, true);
  }
  function ensureModeButton(){
    var box = el('v310CommSet'); if(!box) return;
    var wrap = box.querySelector('.v310csMode'); if(!wrap) return;
    try{ wrap.style.gridTemplateColumns = 'repeat(2,minmax(0,1fr))'; }catch(e0){}
    /* v357 ⑭: 이 설정 줄은 💬 BeeChat 모드 | 🌏 커뮤니티 모드 2칸만 — 번역기·비서 모드 버튼은 여기서 뺀다 */
    var tr0 = el('v310ModeTr'), as0 = el('v310ModeAs');
    /* v366: 설정 모드 2×2 4칸(번역기·비서·커뮤니티·BeeChat) — v366-settings-modes.js 가 켜지면 두 버튼을 지우지 않는다 */
    if(!window.__v366FourModes){
      if(tr0 && tr0.parentNode === wrap) try{ wrap.removeChild(tr0); }catch(eR0){}
      if(as0 && as0.parentNode === wrap) try{ wrap.removeChild(as0); }catch(eR1){}
    }
    var b = el('v310ModeCh');
    if(!b){
      b = document.createElement('button'); b.type = 'button'; b.id = 'v310ModeCh';
      wrap.appendChild(b);
      b.addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        if(window.jb371Modes){ try{ window.jb371Modes.setLeft('beechat'); }catch(e371){ } return; }
        lsSet(LS_SCREENMODE, 'beechat');
        paintModeButtons();
        toast(t('modeBeechatToast'));
        /* v362: BeeChat 모드 = 비챗이 메인 — 커뮤니티 창이 뒤에 열려 있으면 닫아 두 화면(비챗↔커뮤니티)만 남긴다 */
        try{ var cmB = el('v276CommModal'); if(cmB && !cmB.hidden) cmB.hidden = true; }catch(eH){}
        try{ openBeechat(); }catch(e1){}
        setTimeout(paintLauncher, 80); setTimeout(paintLauncher, 360);
      });
    }
    var c = el('v310ModeCm');
    if(!c){
      c = document.createElement('button'); c.type = 'button'; c.id = 'v310ModeCm';
      wrap.appendChild(c);
      c.addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        if(window.jb371Modes){ try{ window.jb371Modes.setLeft('community'); }catch(e371){ } return; }
        lsSet(LS_SCREENMODE, 'community');
        paintModeButtons();
        toast(t('modeCommunityToast'));
        /* v362: 커뮤니티 모드 = 여행자 커뮤니티가 메인 — BeeChat 이 열려 있으면 닫고, 이미 커뮤니티가 열려 있으면 그대로 두고 아니면 연다(비서 모드에서도 동일) */
        try{ var ch3c = el('ch3App'); if(ch3c && !ch3c.hidden){ if(typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); else ch3c.hidden = true; } }catch(eX){}
        try{ var cm0 = el('v276CommModal'); if(!(cm0 && !cm0.hidden)) openCommunityFromLauncher(); }catch(e1){}
        setTimeout(paintLauncher, 80); setTimeout(paintLauncher, 360);
      });
    }
    if(b.textContent !== t('modeBeechat')) b.textContent = t('modeBeechat');
    if(c.textContent !== t('modeCommunity')) c.textContent = t('modeCommunity');
  }
  function paintModeButtons(){
    try{ if(window.jb371Modes && typeof window.jb371Modes.paintSettings === 'function'){ window.jb371Modes.paintSettings(); return; } }catch(e371b){}
    var b = el('v310ModeCh'), c = el('v310ModeCm');
    var onB = isBeechatMode(), onC = isCommunityMode();
    if(b){ try{ b.classList.toggle('on', onB); b.setAttribute('aria-pressed', onB ? 'true' : 'false'); }catch(e0){} }
    if(c){ try{ c.classList.toggle('on', onC); c.setAttribute('aria-pressed', onC ? 'true' : 'false'); }catch(e1){} }
    var tr = el('v310ModeTr'), as = el('v310ModeAs');
    if(onB || onC){ try{ if(tr) tr.classList.remove('on'); if(as) as.classList.remove('on'); }catch(e2){} }
  }
  /* 커뮤니티 설정에서 번역기/비서 모드를 누르면 BeeChat/커뮤니티 모드 해제 (버튼은 이제 설정 줄에 없음) */
  function hookModeButtons(){
    if(window.__v356ModeBtnWire) return; window.__v356ModeBtnWire = true;
    document.addEventListener('click', function(ev){
      try{
        if(window.jb371Modes) return;   /* v371: 왼쪽 선택을 덮어쓰지 않는다 */
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(tg.closest('#v310ModeTr') || tg.closest('#v310ModeAs')){ lsSet(LS_SCREENMODE, 'normal'); setTimeout(paintModeButtons, 30); }
      }catch(e){}
    }, true);
  }
  function startupMode(){
    /* v371 (2선택 화면 모드): 앱 시작은 메인 화면(번역기 또는 비서)으로 연다.
       왼쪽 화면 선택(커뮤니티/BeeChat)은 시작 시 자동으로 열지 않는다 (jb175Boot 가 비서 메인을 연다) */
    return;
    var viaShortcut = /(?:^|[?&#])(invite|beechat|ch3)=/.test(String(location.search || '') + String(location.hash || ''));
    if(viaShortcut) return;
    if(isBeechatMode()){
      if(ch3Open()) return;
      setTimeout(function(){ if(!ch3Open()) openBeechatDirect(); }, 650);   /* v357: 첫 자동 오픈 0.65초 */
    } else if(isCommunityMode()){
      var cm = el('v276CommModal');
      if(ch3Open() || (cm && !cm.hidden)) return;
      setTimeout(function(){ var c2 = el('v276CommModal'); if(!ch3Open() && !(c2 && !c2.hidden)) openCommunityFromLauncher(); }, 650);
    }
  }

  /* ---------- D5: 단체방 유지 기간 3분리 ---------- */
  var DAY = 86400000;
  window.jb356GroupExpiry = function(kind, travelDate){
    var k = String(kind || '');
    if(k === 'flash') return Date.now() + 2 * DAY;             /* v379: ⚡ 번개방 = 48시간 */
    if(k === 'meet'){ /* 🤝 동행방 = 여행 날짜 지날 때까지 (미입력 시 7일) */
      var d = travelDate ? new Date(travelDate) : null;
      if(d && !isNaN(d.getTime())){ d.setHours(23, 59, 59, 999); return d.getTime(); }
      return Date.now() + 7 * DAY;
    }
    return 0;                                                  /* 👥 일반 친구 단체방 = 계속 유지 */
  };
  function roomKindOf(room){
    try{
      var k = String((room && room.kind) || '');
      if(k === 'flash') return 'flash';
      if(k === 'meet') return 'meet';
      if(room && room.isFriend) return 'friend';
    }catch(e){}
    return 'friend';
  }
  /* v357 ⑨: 친구 탭(메인)에서는 빼고 — 대화방(방이 열렸을 때) 맨 위 닫히는 알림창으로.
     닫으면 localStorage(jb357_groupNoticeClosed_v1)에 저장해 다시는 안 나타난다. */
  var LS_GROUP_NOTICE = 'jb357_groupNoticeClosed_v1';
  function ch3State(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  function inRoomView(){
    var a = el('ch3App'); if(!a || a.hidden) return false;
    var st = ch3State(); if(st && st.view) return st.view === 'room';
    return !!(a.querySelector && a.querySelector('.ch3-main.ch3-roommain'));
  }
  function groupNoticeClosed(){ return lsGet(LS_GROUP_NOTICE) === '1'; }
  function closeGroupNotice(){
    lsSet(LS_GROUP_NOTICE, '1');
    var old = el('v356GroupLegend'); if(old && old.parentNode) old.parentNode.removeChild(old);
    var d = el('v357GroupNotice'); if(d && d.parentNode) d.parentNode.removeChild(d);
  }
  function ensureGroupLegend(){
    var a = el('ch3App'); if(!a || a.hidden) return;
    var old = el('v356GroupLegend'); if(old && old.parentNode) old.parentNode.removeChild(old);
    var d = el('v357GroupNotice');
    if(!inRoomView() || groupNoticeClosed()){ if(d && d.parentNode) d.parentNode.removeChild(d); return; }
    var st = ch3State(); var room = st && st.room;
    if(room && room.type && room.type !== 'group'){ if(d && d.parentNode) d.parentNode.removeChild(d); return; }
    var main = a.querySelector('.ch3-main.ch3-roommain') || a.querySelector('.ch3-main'); if(!main) return;
    if(!d){
      d = document.createElement('div'); d.id = 'v357GroupNotice'; d.setAttribute('role', 'note');
      d.innerHTML = '<button type="button" class="v357gnX"></button><b></b><div class="v357gl1"></div><div class="v357gl2"></div><div class="v357gl3"></div>';
      d.querySelector('.v357gnX').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} closeGroupNotice(); });
    }
    var msgs = main.querySelector('.ch3-msgs');
    if(msgs && msgs.parentNode === main){ if(d.parentNode !== main || d.nextSibling !== msgs) main.insertBefore(d, msgs); }
    else if(d.parentNode !== main || main.firstChild !== d) main.insertBefore(d, main.firstChild);
    paintGroupLegend();
  }
  function paintGroupLegend(){
    var d = el('v357GroupNotice'); if(!d) return;
    var b = d.querySelector('b'); if(b) b.textContent = t('gLegendHead');
    var l1 = d.querySelector('.v357gl1'); if(l1) l1.textContent = t('gFlash');
    var l2 = d.querySelector('.v357gl2'); if(l2) l2.textContent = t('gMeet');
    var l3 = d.querySelector('.v357gl3'); if(l3) l3.textContent = t('gFriend');
    var x = d.querySelector('.v357gnX'); if(x){ if(x.textContent !== '✕') x.textContent = '✕'; var xa = t('gClose'); x.setAttribute('aria-label', xa); x.title = xa; }
    var st = ch3State(); var room = st && st.room;
    var kind = roomKindOf(room);
    try{ d.setAttribute('data-kind', kind); }catch(e0){}
    var map = { flash:l1, meet:l2, friend:l3 };
    for(var kk in map){ if(!Object.prototype.hasOwnProperty.call(map, kk) || !map[kk]) continue; var on = (kk === kind); if(map[kk].classList.contains('v357glOn') !== on) map[kk].classList.toggle('v357glOn', on); }
    d.setAttribute('data-v356-sig', lang() + '|' + kind);
  }
  /* 24시간 일괄 문구를 방 종류별 문구로 바꿔 준다 */
  function fixGroupTTL(){
    try{
      var st = null; try{ st = window.jb348Meet && window.jb348Meet.state ? window.jb348Meet.state() : null; }catch(e0){}
      var scroll = document.querySelectorAll('#ch3App .ch3-roomsub, #ch3App .ch3-rowmid small, #ch3App .v348mttl');
      for(var i = 0; i < scroll.length; i++){
        var n = scroll[i], tx = String(n.textContent || '');
        if(tx.indexOf('24시간') < 0 && tx.indexOf('24 hours') < 0 && tx.indexOf('24 小时') < 0) continue;
        var room = null;
        try{ var row = n.closest('[data-room], [data-ch3-room], .v348mroom'); if(row){ var id = row.getAttribute('data-room') || row.getAttribute('data-ch3-room') || row.getAttribute('data-id') || ''; var list = (st && st.rooms) || []; for(var j = 0; j < list.length; j++){ if(String(list[j].id) === String(id)){ room = list[j]; break; } } } }catch(e1){}
        var k = roomKindOf(room);
        var rep = k === 'flash' ? t('gFlash').replace(/^⚡\s*/, '') : (k === 'meet' ? t('gMeet').replace(/^🤝\s*/, '') : t('gFriend').replace(/^👥\s*/, ''));
        if(n.textContent !== rep) n.textContent = rep;
      }
    }catch(e){}
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v356Ch3Css')) return;
      var st = document.createElement('style'); st.id = 'v356Ch3Css';
      st.textContent =
        '#ch3App .ch3-header .ch3-bee{cursor:pointer}' +
        '#ch3App #ch3QrInviteBtn{display:inline-flex;align-items:center;justify-content:center}' +
        '#ch3App #ch3QrInviteBtn .ch3-ico{width:20px;height:20px}' +
        '#ch3App #v356GroupLegend b{color:var(--v-text,#111)}' +
        '#ch3App #v357GroupNotice{position:relative;flex:0 0 auto;margin:6px 10px 0;padding:7px 34px 7px 10px;border-radius:12px;border:1px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-text,#111);font-family:inherit;font-size:11px;font-weight:800;line-height:1.45}' +
        '#ch3App #v357GroupNotice b{display:block;font-size:11.5px;font-weight:900;margin-bottom:2px;color:var(--v-text,#111)}' +
        '#ch3App #v357GroupNotice .v357gl1,#ch3App #v357GroupNotice .v357gl2,#ch3App #v357GroupNotice .v357gl3{padding:1px 5px;border-radius:7px;opacity:.62}' +
        '#ch3App #v357GroupNotice .v357glOn{opacity:1;font-weight:900;background:rgba(245,158,11,.18);color:#7c2d12}' +
        'html[data-theme="dark"] #ch3App #v357GroupNotice .v357glOn{background:rgba(251,191,36,.22);color:#fde68a}' +
        '#ch3App #v357GroupNotice .v357gnX{position:absolute;right:6px;top:6px;width:24px;height:24px;padding:0;margin:0;border:0;border-radius:999px;background:rgba(100,116,139,.14);color:var(--v-text,#111);font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #ch3App #v357GroupNotice .v357gnX{background:rgba(255,255,255,.12);color:#f1f5f9}' +
        '#ch3Launcher.v357lcm{gap:4px;z-index:99995 !important}' +
        '#ch3Launcher .v357lIco{font-size:14px;line-height:1}' +
        '#ch3Launcher .v357lTx{font-weight:900;line-height:1}' +
        '#v310CommSet .v310csMode #v310ModeCh,#v310CommSet .v310csMode #v310ModeCm{white-space:nowrap}' +
        'html[data-theme="dark"] #v310CommSet .v310csMode button.on{border-color:#fcd34d;background:rgba(245,158,11,.24);color:#fde68a}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wireReturnRules(); wireLauncherHook(); hookModeButtons(); hookLauncherReason(); }catch(e1){}
    try{ startupMode(); }catch(e2){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v356Ch3')) return; }catch(eP){}
        try{ hookLauncherReason(); }catch(eHL){}
        try{ ensureModeButton(); paintModeButtons(); }catch(e3){}
        try{ paintLauncher(); }catch(e4){}
        if(ch3Open()){ try{ ensureGroupLegend(); fixGroupTTL(); }catch(e5){} }
      }, 800);   /* v390 ⚡ 500ms → 800ms (모드 버튼·런처·단체방 안내 주기 점검) */
    }catch(e6){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb356Ch3 = {
        version: VERSION, T: T, t: t,
        screenMode: screenMode, isBeechatMode: isBeechatMode, isCommunityMode: isCommunityMode, isModeCycle: isModeCycle, LS: { SCREENMODE: LS_SCREENMODE, BG: LS_BG_STANDBY },
        standbyTranslator: standbyTranslator, goTranslatorMain: goTranslatorMain, closeCh3ByApi: closeCh3ByApi,
        ensureModeButton: ensureModeButton, paintLauncher: paintLauncher, paintModeButtons: paintModeButtons, hookLauncherReason: hookLauncherReason,
        openCommunityFromLauncher: openCommunityFromLauncher, openBeechatDirect: openBeechatDirect,
        ensureGroupLegend: ensureGroupLegend, fixGroupTTL: fixGroupTTL, roomKindOf: roomKindOf,
        closeGroupNotice: closeGroupNotice, groupNoticeClosed: groupNoticeClosed, LS_GROUP_NOTICE: LS_GROUP_NOTICE
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
