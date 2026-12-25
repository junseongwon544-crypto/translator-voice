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
  var VERSION = 356;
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
    modeBeechat:{ko:'💬 BeeChat 모드', en:'💬 BeeChat mode', ja:'💬 BeeChat モード', zh:'💬 BeeChat 模式', th:'💬 โหมด BeeChat', vi:'💬 Chế độ BeeChat', es:'💬 Modo BeeChat'},
    modeBeechatToast:{ko:'💬 BeeChat 모드 · 채팅 화면이 첫 화면이에요', en:'💬 BeeChat mode · chats open first', ja:'💬 BeeChat モード · チャット画面が最初の画面です', zh:'💬 BeeChat 模式 · 打开后直接进入聊天', th:'💬 โหมด BeeChat · เปิดมาเป็นหน้าแชต', vi:'💬 Chế độ BeeChat · mở là vào màn hình chat', es:'💬 Modo BeeChat · al abrir va al chat'},
    launcherToComm:{ko:'여행자 커뮤니티', en:'Traveler community', ja:'旅行者コミュニティ', zh:'旅行者社区', th:'ชุมชนนักเดินทาง', vi:'Cộng đồng du khách', es:'Comunidad viajera'},
    launcherToChat:{ko:'BeeChat', en:'BeeChat', ja:'BeeChat', zh:'BeeChat', th:'BeeChat', vi:'BeeChat', es:'BeeChat'},
    gLegendHead:{ko:'👥 단체방 유지 기간', en:'👥 Group room lifetime', ja:'👥 グループ部屋の保持期間', zh:'👥 群聊保留期限', th:'👥 ระยะเวลาห้องกลุ่ม', vi:'👥 Thời hạn phòng nhóm', es:'👥 Duración de salas grupales'},
    gFlash:{ko:'⚡ 번개방 — 24시간 뒤 자동 삭제', en:'⚡ Flash room — auto-deleted after 24 hours', ja:'⚡ フラッシュ部屋 — 24時間後に自動削除', zh:'⚡ 快闪房 — 24 小时后自动删除', th:'⚡ ห้องนัดด่วน — ลบอัตโนมัติหลัง 24 ชั่วโมง', vi:'⚡ Phòng nhanh — tự xóa sau 24 giờ', es:'⚡ Sala exprés — se borra a las 24 horas'},
    gMeet:{ko:'🤝 동행방 — 여행 날짜 지날 때까지 (미입력 시 7일)', en:'🤝 Meetup room — until your travel date ends (7 days if not set)', ja:'🤝 同行部屋 — 旅行の日付が過ぎるまで（未入力なら7日）', zh:'🤝 同行房 — 保留到旅行日期结束（未填时 7 天）', th:'🤝 ห้องเดินทางด้วยกัน — จนเลยวันเดินทาง (ไม่ระบุ = 7 วัน)', vi:'🤝 Phòng đồng hành — đến hết ngày đi (không nhập = 7 ngày)', es:'🤝 Sala de compañeros — hasta pasar la fecha del viaje (si no se indica, 7 días)'},
    gFriend:{ko:'👥 일반 친구 단체방 — 계속 유지 (나가기·삭제 전까지)', en:'👥 Friend group room — kept until you leave or delete it', ja:'👥 友達グループ部屋 — 退出・削除まで保持', zh:'👥 普通好友群 — 持续保留（离开或删除前）', th:'👥 ห้องกลุ่มเพื่อนทั่วไป — เก็บต่อเนื่องจนกว่าจะออกหรือลบ', vi:'👥 Phòng nhóm bạn bè — giữ đến khi rời hoặc xóa', es:'👥 Sala de grupo de amigos — se conserva hasta salir o borrarla'},
    dayUnit:{ko:'일', en:'d', ja:'日', zh:'天', th:'วัน', vi:'ngày', es:'d'}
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

  /* ---------- D3: BeeChat → 번역기 복귀 ---------- */
  function closeCh3ByApi(){
    /* ch3-messenger 의 닫기 버튼 핸들러를 그대로 이용한다 */
    var a = el('ch3App'); if(!a || a.hidden) return false;
    var b = a.querySelector('.ch3-header [data-act="close"]');
    if(b && b.click){ b.click(); return true; }
    a.hidden = true; return true;
  }
  function goTranslatorMain(){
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
    /* 폰 < 뒤로가기 (history popstate) */
    try{
      window.addEventListener('popstate', function(){
        if(ch3Open()){
          try{ history.pushState({ ch3:1 }, ''); }catch(e0){}
          standbyTranslator();
        }
      });
    }catch(e1){}
    /* 폰 홈(○) · 백그라운드 → 대기 전환, 복귀 시 일반 아이콘이면 번역기 메인 */
    try{
      document.addEventListener('visibilitychange', function(){
        try{
          if(document.hidden){
            if(ch3Open()){ lsSet(LS_BG_STANDBY, '1'); closeCh3ByApi(); }
          } else {
            if(lsGet(LS_BG_STANDBY) === '1'){
              lsSet(LS_BG_STANDBY, '');
              var viaShortcut = /(?:^|[?&#])(invite|beechat|ch3)=/.test(String(location.search || '') + String(location.hash || ''));
              if(!viaShortcut && !ch3Open()) goTranslatorMain();
            }
          }
        }catch(e){}
      });
    }catch(e2){}
    /* 앱이 백그라운드에서 돌아올 때(네이티브 onPause/onResume 훅이 있으면 함께) */
    try{
      if(typeof window.jb342 && typeof window.jb342.on === 'function'){
        window.jb342.on('pause', function(){ if(ch3Open()){ lsSet(LS_BG_STANDBY, '1'); closeCh3ByApi(); } });
        window.jb342.on('resume', function(){ if(lsGet(LS_BG_STANDBY) === '1'){ lsSet(LS_BG_STANDBY, ''); if(!ch3Open()) goTranslatorMain(); } });
      }
    }catch(e3){}
  }

  /* ---------- D4: 화면 모드 3번째 BeeChat + 플로팅 버튼 양방향 전환 ---------- */
  function openCommunityFromLauncher(){
    try{
      if(window.jb276 && typeof window.jb276.openCommunity === 'function'){ window.jb276.openCommunity('left'); return true; }
    }catch(e0){}
    try{ if(window.jb285 && typeof window.jb285.openCommunityFromTranslator === 'function'){ window.jb285.openCommunityFromTranslator(); return true; } }catch(e1){}
    return false;
  }
  function openBeechat(){
    try{
      var l = el('ch3Launcher'); if(l && l.click){ l.click(); return true; }
    }catch(e0){}
    try{ if(window.jb342 && typeof window.jb342.openBeeChat === 'function'){ window.jb342.openBeeChat(); return true; } }catch(e1){}
    return false;
  }
  function paintLauncher(){
    var l = el('ch3Launcher'); if(!l) return;
    if(!isBeechatMode()) return;
    var comm = el('v276CommModal');
    var inComm = !!(comm && !comm.hidden);
    var lab = inComm ? t('launcherToChat') : t('launcherToComm');
    if(l.getAttribute('data-v356-mode') !== lab){
      l.setAttribute('data-v356-mode', lab);
      l.setAttribute('aria-label', lab); l.title = lab;
      var svg = l.querySelector('svg');
      /* 아이콘은 💬(커뮤니티로) ↔ 벌(채팅으로) */
      if(svg){ try{ svg.style.display = inComm ? '' : 'none'; }catch(e0){} }
      var tx = l.querySelector('.ch3-ltxt, span');
      if(tx && tx.tagName !== 'SVG') tx.textContent = inComm ? 'BeeChat' : '🌏';
    }
  }
  function wireLauncherHook(){
    if(window.__v356LauncherWire) return; window.__v356LauncherWire = true;
    /* 캡처 단계에서 BeeChat 모드일 때 런처의 기본(BeeChat 열기)을 가로채 커뮤니티로 보낸다 */
    document.addEventListener('click', function(ev){
      try{
        if(!isBeechatMode()) return;
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(!tg.closest('#ch3Launcher')) return;
        var comm = el('v276CommModal'); var inComm = !!(comm && !comm.hidden);
        try{ ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation(); }catch(e0){}
        if(inComm){ openBeechat(); }
        else { openCommunityFromLauncher(); }
      }catch(e){}
    }, true);
  }
  function ensureModeButton(){
    var box = el('v310CommSet'); if(!box) return;
    var wrap = box.querySelector('.v310csMode'); if(!wrap) return;
    try{ wrap.style.gridTemplateColumns = 'repeat(3,minmax(0,1fr))'; }catch(e0){}
    var b = el('v310ModeCh');
    if(!b){
      b = document.createElement('button'); b.type = 'button'; b.id = 'v310ModeCh';
      wrap.appendChild(b);
      b.addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        lsSet(LS_SCREENMODE, 'beechat');
        paintModeButtons();
        toast(t('modeBeechatToast'));
        try{ openBeechat(); }catch(e1){}
      });
    }
    if(b.textContent !== t('modeBeechat')) b.textContent = t('modeBeechat');
  }
  function paintModeButtons(){
    var b = el('v310ModeCh'); if(!b) return;
    var on = isBeechatMode();
    try{ b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }catch(e0){}
    var tr = el('v310ModeTr'), as = el('v310ModeAs');
    if(on){ try{ if(tr) tr.classList.remove('on'); if(as) as.classList.remove('on'); }catch(e1){} }
  }
  /* 커뮤니티 설정에서 번역기/비서 모드를 누르면 BeeChat 모드 해제 */
  function hookModeButtons(){
    if(window.__v356ModeBtnWire) return; window.__v356ModeBtnWire = true;
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(tg.closest('#v310ModeTr') || tg.closest('#v310ModeAs')){ lsSet(LS_SCREENMODE, 'normal'); setTimeout(paintModeButtons, 30); }
      }catch(e){}
    }, true);
  }
  function startupMode(){
    if(!isBeechatMode()) return;
    if(ch3Open()) return;
    var viaShortcut = /(?:^|[?&#])(invite|beechat|ch3)=/.test(String(location.search || '') + String(location.hash || ''));
    if(viaShortcut) return;
    setTimeout(function(){ if(!ch3Open()) openBeechat(); }, 1800);
  }

  /* ---------- D5: 단체방 유지 기간 3분리 ---------- */
  var DAY = 86400000;
  window.jb356GroupExpiry = function(kind, travelDate){
    var k = String(kind || '');
    if(k === 'flash') return Date.now() + DAY;                 /* ⚡ 번개방 = 24시간 */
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
  function ensureGroupLegend(){
    var a = el('ch3App'); if(!a || a.hidden) return;
    if(el('v356GroupLegend')) {
      if(el('v356GroupLegend').getAttribute('data-v356-sig') !== lang()) paintGroupLegend();
      return;
    }
    var main = a.querySelector('.ch3-main'); if(!main) return;
    var d = document.createElement('div'); d.id = 'v356GroupLegend';
    d.style.cssText = 'margin:6px 0 8px;padding:8px 10px;border-radius:12px;border:1px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-text,#111);font-family:inherit;font-size:11px;font-weight:800;line-height:1.5';
    d.innerHTML = '<b style="display:block;font-size:11.5px;margin-bottom:3px"></b><div class="v356gl1"></div><div class="v356gl2"></div><div class="v356gl3"></div>';
    var tabs = main.querySelector('.ch3-tabs');
    main.insertBefore(d, main.firstChild);
    paintGroupLegend();
  }
  function paintGroupLegend(){
    var d = el('v356GroupLegend'); if(!d) return;
    var b = d.querySelector('b'); if(b) b.textContent = t('gLegendHead');
    var l1 = d.querySelector('.v356gl1'); if(l1) l1.textContent = t('gFlash');
    var l2 = d.querySelector('.v356gl2'); if(l2) l2.textContent = t('gMeet');
    var l3 = d.querySelector('.v356gl3'); if(l3) l3.textContent = t('gFriend');
    d.setAttribute('data-v356-sig', lang());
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
        '#ch3App #v356GroupLegend b{color:var(--v-text,#111)}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wireReturnRules(); wireLauncherHook(); hookModeButtons(); }catch(e1){}
    try{ startupMode(); }catch(e2){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v356Ch3')) return; }catch(eP){}
        try{ ensureModeButton(); paintModeButtons(); }catch(e3){}
        try{ paintLauncher(); }catch(e4){}
        if(ch3Open()){ try{ ensureGroupLegend(); fixGroupTTL(); }catch(e5){} }
      }, 500);
    }catch(e6){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb356Ch3 = {
        version: VERSION, T: T, t: t,
        screenMode: screenMode, isBeechatMode: isBeechatMode, LS: { SCREENMODE: LS_SCREENMODE, BG: LS_BG_STANDBY },
        standbyTranslator: standbyTranslator, goTranslatorMain: goTranslatorMain, closeCh3ByApi: closeCh3ByApi,
        ensureModeButton: ensureModeButton, paintLauncher: paintLauncher, paintModeButtons: paintModeButtons,
        ensureGroupLegend: ensureGroupLegend, fixGroupTTL: fixGroupTTL, roomKindOf: roomKindOf
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
