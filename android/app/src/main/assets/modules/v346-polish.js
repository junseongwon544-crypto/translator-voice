/* =====================================================================
   v346 ✨ 일괄 개선 ①~④ + 추가 피드백 — 커뮤니티 왼→오른쪽 슬라이드 ·
     좌우 엣지 탭 대칭 · 핸드폰처럼 부드러운 60fps 슬라이딩 전환(translate3d · 280ms
     cubic-bezier(.22,.72,.2,1) · will-change 는 애니메이션 중에만 · prefers-reduced-motion 존중) ·
     #v275Coach 모달 위 차단 · 커뮤니티 상세 [📤 내보내기] · (여행 일기 모달에서만) 💬 BeeChat 숨김
   index.html 안쪽 함수는 IIFE 안에 있어 window.__jb346h 훅으로만 부른다.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V346_T = {
    slideReady:{ko:'준비됐어요', en:'Ready', ja:'準備完了', zh:'准备好了', th:'พร้อมแล้ว', vi:'Sẵn sàng', es:'Listo', ru:'Готовый'},
    exportBtn:{ko:'📤 내보내기', en:'📤 Export', ja:'📤 エクスポート', zh:'📤 导出', th:'📤 ส่งออก', vi:'📤 Xuất', es:'📤 Exportar', ru:'📤 Экспорт'},
    exportCopied:{ko:'📋 클립보드에 복사했어요', en:'📋 Copied to clipboard', ja:'📋 クリップボードにコピーしました', zh:'📋 已复制到剪贴板', th:'📋 คัดลอกไปยังคลิปบอร์ดแล้ว', vi:'📋 Đã sao chép vào bộ nhớ tạm', es:'📋 Copiado al portapapeles', ru:'📋 Скопировано в буфер обмена.'},
    exportShared:{ko:'📤 내보냈어요', en:'📤 Exported', ja:'📤 エクスポートしました', zh:'📤 已导出', th:'📤 ส่งออกแล้ว', vi:'📤 Đã xuất', es:'📤 Exportado', ru:'📤 Экспортировано'},
    exportFailed:{ko:'복사하지 못했어요 · 길게 눌러 직접 복사해 주세요', en:'Could not copy · press and hold to copy manually', ja:'コピーできませんでした · 長押しでコピーしてください', zh:'复制失败 · 请长按手动复制', th:'คัดลอกไม่สำเร็จ · กดค้างเพื่อคัดลอกเอง', vi:'Không sao chép được · nhấn giữ để sao chép thủ công', es:'No se pudo copiar · mantén pulsado para copiar manualmente', ru:'Не удалось скопировать · нажмите и удерживайте, чтобы скопировать вручную'},
    exportCodeLabel:{ko:'공유 코드', en:'Share code', ja:'共有コード', zh:'分享码', th:'รหัสแชร์', vi:'Mã chia sẻ', es:'Código para compartir', ru:'Поделиться кодом'}
  };
  function v346Lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function pick(row){ if(!row) return ''; return String(row[v346Lang()] || row.en || row.ko || ''); }
  function t(k, vars){
    var row = V346_T[k] || {};
    var s = pick(row) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function q(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function toast(m){ try{ var h=window.__jb346h; if(h && typeof h.ts === 'function'){ h.ts(m); return; } }catch(eH){} try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){} try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e1){} }
  function reduced(){
    try{ if(typeof window.matchMedia === 'function') return !!window.matchMedia('(prefers-reduced-motion: reduce)').matches; }catch(e){}
    return false;
  }
  function H(){ try{ return window.__jb346h || null; }catch(e){ return null; } }
  function callH(name, arg){
    try{ var h = H(); if(h && typeof h[name] === 'function') return h[name](arg); }catch(e){}
    return null;
  }
  function swipeMode(){
    try{ if(window.jb285 && typeof window.jb285.swipeMode === 'function') return window.jb285.swipeMode(); }catch(e){}
    try{ if(typeof window.v285SwipeMode === 'function') return window.v285SwipeMode(); }catch(e2){}
    return (document.documentElement.classList.contains('jbAsstMode') ? 'assistant' : 'translator');
  }
  function isAsstMode(){ return swipeMode() === 'assistant'; }
  /* v366 (#37 최종): BeeChat 모드의 왼쪽 메인 = BeeChat — 번역기↔비서 3화면 대칭.
     왼쪽-메인으로 가는 스와이프·엣지 탭은 커뮤니티 대신 BeeChat(v366 모듈)로 보낸다 */
  function isLeftBeechat(){ try{ return !!(window.jb356Ch3 && typeof window.jb356Ch3.isBeechatMode === 'function' && window.jb356Ch3.isBeechatMode()); }catch(e){} return false; }
  function openBeechatLeft(side){
    try{ if(window.jb366Mode && typeof window.jb366Mode.openBeechat === 'function') return window.jb366Mode.openBeechat(side || 'v346inL'); }catch(e){}
    try{ if(typeof window.jbOpenMessenger === 'function'){ window.jbOpenMessenger({}); return true; } }catch(e2){}
    return false;
  }
  function syncTabs(){ try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e){} }
  var dicts = { ui: V346_T };

  /* ---------- ② 좌우 엣지 탭 완전 대칭 CSS + ①③ 애니메이션 keyframes ---------- */
  function injectCss(){
    try{
      if(q('v346Css')) return;
      var st = document.createElement('style'); st.id = 'v346Css';
      st.textContent =
        '.v283commtab,#swipeHintRight,#v291TrCommTab,#v283CommTab,#v291CommTripTab,#v291CommTrTab,#v344AiLeftTab{' +
          'position:fixed !important;top:58% !important;bottom:auto !important;transform:translateY(-50%) !important;' +
          'height:88px !important;min-height:88px !important;max-height:88px !important;box-sizing:border-box !important;' +
          'padding:12px 2px 12px 4px !important;gap:5px !important;min-width:26px !important;' +
          'align-items:center !important;justify-content:center !important}' +
        '.v283commtab.left,#v291TrCommTab,#v291CommTripTab,#v344AiLeftTab{' +
          'left:0 !important;right:auto !important;padding:12px 4px 12px 2px !important;' +
          'border-radius:0 14px 14px 0 !important}' +
        '#swipeHintRight,#v283CommTab,#v291CommTrTab{' +
          'right:0 !important;left:auto !important;padding:12px 2px 12px 4px !important;' +
          'border-radius:14px 0 0 14px !important}' +
        '#swipeHintRight .v178aarrow{display:block !important;font-size:15px !important;line-height:1 !important}' +
        '#swipeHintRight .v178alabel{writing-mode:vertical-rl !important;text-orientation:upright !important;font-family:inherit !important;font-size:9.5px !important;font-weight:900 !important;letter-spacing:.2px !important;line-height:1.05 !important;white-space:nowrap !important}' +
        '.v283commtabIco{font-size:15px !important;line-height:1 !important}' +
        '.v283commtabLab{writing-mode:vertical-rl;text-orientation:upright;font-family:inherit;font-size:9.5px;font-weight:900;letter-spacing:.2px;line-height:1.05;white-space:nowrap}' +
        /* ③ translate3d GPU 가속 · 280ms 탄성 스냅 · will-change 는 클래스가 있는 동안만 */
        '@keyframes v346InL{0%{transform:translate3d(-100%,0,0)}100%{transform:translate3d(0,0,0)}}' +
        '@keyframes v346OutL{0%{transform:translate3d(0,0,0)}100%{transform:translate3d(-100%,0,0)}}' +
        '@keyframes v346InR{0%{transform:translate3d(100%,0,0)}100%{transform:translate3d(0,0,0)}}' +
        '@keyframes v346OutR{0%{transform:translate3d(0,0,0)}100%{transform:translate3d(100%,0,0)}}' +
        '.v346inL{animation:v346InL 280ms cubic-bezier(.22,.72,.2,1) both;will-change:transform}' +
        '.v346outL{animation:v346OutL 280ms cubic-bezier(.22,.72,.2,1) both;will-change:transform}' +
        '.v346inR{animation:v346InR 280ms cubic-bezier(.22,.72,.2,1) both;will-change:transform}' +
        '.v346outR{animation:v346OutR 280ms cubic-bezier(.22,.72,.2,1) both;will-change:transform}' +
        '.v346anim{will-change:transform !important;backface-visibility:hidden}' +
        '.v346ghost{visibility:hidden !important}' +
        '#v276CommModal.v346commOut{animation:v346OutL 280ms cubic-bezier(.22,.72,.2,1) both;will-change:transform}' +
        '@media (prefers-reduced-motion:reduce){' +
          '.v346inL,.v346outL,.v346inR,.v346outR,#v276CommModal.v346commOut{animation:none !important}' +
          '.v346anim{will-change:auto !important}' +
        '}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- ④ #v275Coach 차단 — 커뮤니티·모달·서랍·시트·BeeChat 위에 뜨지 않는다 ---------- */
  function visibleEl(m){
    try{
      if(!m || m.hidden) return false;
      if(m.getClientRects && m.getClientRects().length === 0) return false;
      var c = window.getComputedStyle ? window.getComputedStyle(m) : null;
      if(c && (c.display === 'none' || c.visibility === 'hidden')) return false;
      return true;
    }catch(e){ return false; }
  }
  var COACH_BLOCK_IDS = ['v276CommModal', 'ch3App', 'v234DrawerModal', 'v265DiaryModal', 'v346WorldModal', 'v285FoodModal', 'v288CourseShareModal', 'v238PreTripModal', 'v306MeetModal', 'v283Lightbox', 'v215Tool', 'v271TrManual', 'v271AsstManual', 'setModal', 'proModal', 'v228ProModal', 'helpModal', 'noticeModal', 'aiConnectModal'];
  function coachOverlayOpen(mode){
    try{
      for(var i = 0; i < COACH_BLOCK_IDS.length; i++){
        var m = q(COACH_BLOCK_IDS[i]);
        if(visibleEl(m)) return COACH_BLOCK_IDS[i];
      }
      if(document.querySelectorAll){
        var ps = document.querySelectorAll('.promodal');
        for(var j = 0; j < ps.length; j++){
          var p = ps[j];
          if(!p || p.id === 'aiModal' || COACH_BLOCK_IDS.indexOf(p.id) >= 0) continue;
          if(visibleEl(p)) return p.id || 'promodal';
        }
      }
      var fan = q('v215Fan'); if(fan && String(fan.className || '').indexOf('on') >= 0) return 'v215Fan';
      var menu = q('v274BgCtxMenu'); if(menu && String(menu.className || '').indexOf('v274open') >= 0) return 'v274BgCtxMenu';
      if(mode === 'set'){ if(visibleEl(q('aiModal'))) return 'aiModal'; }
    }catch(e){}
    return '';
  }
  function hideCoachNow(){
    var o = q('v275Coach'); if(!o || o.hidden) return false;
    try{ if(callH('ch') !== null) return true; }catch(e){}
    try{ if(window.jb275 && typeof window.jb275.hide === 'function'){ window.jb275.hide(); return true; } }catch(e2){}
    try{ o.classList.remove('on'); o.hidden = true; }catch(e3){}
    return true;
  }
  function hookCoach(){
    try{
      var j = window.jb275;
      if(j){
        var origShow = j.show, origTry = j.tryShow, origBlocked = j.blocked;
        j.show = function(mode){
          if(coachOverlayOpen(mode)) return false;
          return typeof origShow === 'function' ? origShow.apply(j, arguments) : false;
        };
        j.tryShow = function(mode){
          if(coachOverlayOpen(mode)) return false;
          return typeof origTry === 'function' ? origTry.apply(j, arguments) : false;
        };
        j.blocked = function(mode){ if(coachOverlayOpen(mode)) return true; return typeof origBlocked === 'function' ? origBlocked.apply(j, arguments) : false; };
      }
      if(typeof MutationObserver === 'function' && !window.__jb346hCoachObs){
        window.__jb346hCoachObs = true;
        var wasHidden = true, aiAtShow = false;
        var obs = new MutationObserver(function(muts){
          try{ if(document.hidden) return; }catch(eHid0){}   /* v413 ⚡ 화면이 꺼져 있으면 쉼 */
          /* v390 ⚡ BeeChat 내부(#ch3App 자손) 변화는 이 안내와 무관 — body 전체 관찰자 호출을 줄인다 */
          try{ var app0 = q('ch3App'); if(app0 && muts && muts.length){ var allIn = true; for(var mi=0;mi<muts.length;mi++){ var mt = muts[mi] && muts[mi].target; if(!mt || mt === app0 || !app0.contains(mt)){ allIn = false; break; } } if(allIn) return; } }catch(eCm){}
          var o = q('v275Coach'); if(!o) return;
          var nowHidden = !!o.hidden;
          if(wasHidden && !nowHidden){ aiAtShow = visibleEl(q('aiModal')); }
          wasHidden = nowHidden;
          if(nowHidden) return;
          /* 즉시 숨김 — 모달·커뮤니티·BeeChat 등이 위에 뜨면 손가락 안내를 바로 내린다 */
          var aiNow = visibleEl(q('aiModal'));
          if(coachOverlayOpen('as') || (aiNow && !aiAtShow)) hideCoachNow();
        });
        obs.observe(document.body, { attributes:true, attributeFilter:['hidden', 'class'], subtree:true });
      }
    }catch(e){}
  }

  /* ---------- ①③ 애니메이션 헬퍼 ---------- */
  var ANIM_CLASSES = ['v346inL', 'v346outL', 'v346inR', 'v346outR'];
  function dropAnimClasses(el){
    try{ if(!el || !el.classList) return; for(var i = 0; i < ANIM_CLASSES.length; i++){ if(el.classList.contains(ANIM_CLASSES[i])) el.classList.remove(ANIM_CLASSES[i]); } }catch(e){}
  }
  function clearInline(el){
    try{ if(!el || !el.style) return; el.style.transform = ''; el.style.transition = ''; el.style.willChange = ''; el.style.visibility = ''; }catch(e){}
    try{ if(el && el.classList) el.classList.remove('v346anim'); }catch(e2){}
  }
  function stripBuiltInAnim(el){
    try{ if(!el || !el.classList) return; el.classList.remove('v276slidein'); el.classList.remove('aiSlideIn'); }catch(e){}
  }
  function animIn(el, cls, ms){
    if(!el) return;
    dropAnimClasses(el); clearInline(el); stripBuiltInAnim(el);
    if(reduced()) return;
    try{ void el.offsetWidth; el.classList.add(cls); }catch(e){}
    var done = false;
    function fin(){
      if(done) return; done = true;
      try{ el.removeEventListener('animationend', onEnd); }catch(e){}
      try{ el.classList.remove(cls); }catch(e2){}
    }
    function onEnd(ev){ if(ev && ev.target !== el) return; fin(); }
    try{ el.addEventListener('animationend', onEnd); }catch(e3){}
    setTimeout(fin, ms || 320);
  }
  function animOutThen(el, cls, cb){
    if(!el){ if(cb) cb(); return; }
    dropAnimClasses(el); stripBuiltInAnim(el);
    if(reduced()){ if(cb) cb(); return; }
    try{ void el.offsetWidth; el.classList.add(cls); }catch(e0){}
    var done = false;
    function fin(){
      if(done) return; done = true;
      try{ el.removeEventListener('animationend', onEnd); }catch(e){}
      try{ el.classList.remove(cls); }catch(e2){}
      if(cb) cb();
    }
    function onEnd(ev){ if(ev && ev.target !== el) return; fin(); }
    try{ el.addEventListener('animationend', onEnd); }catch(e3){}
    setTimeout(fin, 285);
  }

  /* ---------- 화면 전환 (탭·버튼 클릭용 — 부드러운 슬라이드 인/아웃) ---------- */
  var busy = false;
  function afterOpenSync(){ syncTabs(); try{ if(typeof window.jb344 && window.jb344.syncTabs) window.jb344.syncTabs(); }catch(e){} }
  function openAssistantAnimated(side){
    var ai = q('aiModal'); if(!ai) return;
    var wasHidden = ai.hidden;
    callH('oa');
    if(ai.hidden) return;
    if(wasHidden){ stripBuiltInAnim(ai); if(!reduced()) animIn(ai, side || 'v346inR'); else clearInline(ai); }
    afterOpenSync();
  }
  function closeAssistantAnimated(side){
    var ai = q('aiModal'); if(!ai || ai.hidden){ callH('ca'); return; }
    if(busy) return; busy = true;
    stripBuiltInAnim(ai);
    animOutThen(ai, side || 'v346outR', function(){ busy = false; callH('ca'); clearInline(ai); afterOpenSync(); });
  }
  function openCommunityFromTranslatorAnimated(){
    var ai = q('aiModal'), cm = q('v276CommModal');
    var aiWasHidden = !ai || ai.hidden;
    callH('cf');
    if(cm && !cm.hidden){
      stripBuiltInAnim(cm); dropAnimClasses(cm); clearInline(cm);
      if(!reduced()){
        animIn(cm, 'v346inL');
        if(ai && aiWasHidden && !ai.hidden){
          try{ ai.classList.add('v346ghost'); }catch(e0){}
          setTimeout(function(){ try{ ai.classList.remove('v346ghost'); }catch(e1){} }, 330);
        }
      }
    }
    afterOpenSync();
  }
  function openCommunityFromAssistantAnimated(){
    var cm = q('v276CommModal');
    var wasHidden = !cm || cm.hidden;
    callH('oc', 'left');
    if(cm && wasHidden && !cm.hidden){
      stripBuiltInAnim(cm); if(!reduced()) animIn(cm, 'v346inL'); else clearInline(cm);
    }
    afterOpenSync();
  }
  function commBackAnimated(toTranslator){
    var cm = q('v276CommModal'); if(!cm || cm.hidden) return;
    if(busy) return; busy = true;
    var ai = q('aiModal');
    var ghosted = false;
    if(toTranslator && ai && !ai.hidden && !isAsstMode()){
      try{ ai.classList.add('v346ghost'); ghosted = true; }catch(e0){}
    }
    stripBuiltInAnim(cm);
    animOutThen(cm, 'v346outL', function(){
      busy = false;
      if(ghosted && ai){ try{ ai.classList.remove('v346ghost'); }catch(e1){} }
      if(toTranslator) callH('ct'); else callH('cb');
      clearInline(cm); if(ai) clearInline(ai);
      afterOpenSync();
    });
  }

  /* 탭·닫기 버튼 클릭을 캡처해서 애니메이션 흐름으로 바꾼다 */
  function closestId(ev, ids){
    var n = ev && ev.target, d = 0;
    while(n && d < 8){
      try{ var id = String(n.id || ''); if(id && ids.indexOf(id) >= 0) return id; }catch(e0){}
      n = n.parentNode; d++;
    }
    return '';
  }
  var CLICK_IDS = ['v291TrCommTab', 'swipeHintRight', 'v344AiLeftTab', 'v283CommTab', 'v291CommTrTab', 'v291CommTripTab', 'v276CommClose', 'v276TabTrip'];
  function onCaptureClick(ev){
    var id = closestId(ev, CLICK_IDS);
    if(!id) return;
    var el = q(id);
    if(el && el.hidden) return;
    if(busy) { try{ ev.preventDefault(); ev.stopImmediatePropagation(); ev.stopPropagation(); }catch(eB){} return; }
    if(reduced()) return;   /* 움직임 줄이기: 기존 즉시 전환에 맡긴다 */
    var stop = function(){ try{ ev.preventDefault(); }catch(e0){} try{ ev.stopPropagation(); }catch(e1){} try{ ev.stopImmediatePropagation(); }catch(e2){} };
    var panelOpen = '';
    try{ var st = window.jb276 && window.jb276.state; panelOpen = String((st && st.panel) || ''); }catch(e3){}
    if(id === 'v291TrCommTab'){
      stop();
      if(isAsstMode()) openAssistantAnimated('v346inL');   /* 비서 모드: 번역기(오른쪽 끝) → 🧳 비서(왼쪽에서 들어옴) */
      else if(isLeftBeechat()) openBeechatLeft('v346inL'); /* v366: BeeChat 모드 → 💬 BeeChat */
      else openCommunityFromTranslatorAnimated();           /* 번역기 모드: → 🌏 커뮤니티 */
      return;
    }
    if(id === 'swipeHintRight'){ stop(); openAssistantAnimated('v346inR'); return; }
    if(id === 'v344AiLeftTab'){
      stop();
      if(isAsstMode()){
        /* v371: 비서 메인 모드의 왼쪽 화면 = 커뮤니티 또는 BeeChat */
        if(isLeftBeechat()) openBeechatLeft('v346inL');
        else openCommunityFromAssistantAnimated();
      } else closeAssistantAnimated('v346outR');
      return;
    }
    if(id === 'v283CommTab'){
      stop();
      /* 비서 기본 모드에서 비서(가운데) 오른쪽 탭 = 🎙️ 번역기(오른쪽 끝) / 번역기 기본 모드에서는 숨겨져 있다 */
      if(targetOf('assistant', 'left') === 'translator') closeAssistantAnimated('v346outL');
      else if(isLeftBeechat()) openBeechatLeft('v346inR');   /* v366: BeeChat 모드 → 💬 BeeChat */
      else openCommunityFromAssistantAnimated();
      return;
    }
    if(id === 'v291CommTrTab'){
      stop();
      if(isAsstMode()) commBackAnimated(false);   /* 비서 모드: 커뮤니티 → 🧳 비서 */
      else commBackAnimated(true);                 /* 번역기 모드: 커뮤니티 → 🎙️ 번역기 */
      return;
    }
    if(id === 'v291CommTripTab'){
      if(panelOpen){ return; }   /* 패널만 닫는 기존 동작에 맡긴다 */
      stop(); commBackAnimated(false); return;
    }
    if(id === 'v276CommClose'){
      if(panelOpen){ return; }
      stop(); commBackAnimated(!isAsstMode()); return;
    }
    if(id === 'v276TabTrip'){ if(panelOpen) return; stop(); commBackAnimated(false); return; }
  }

  /* ---------- ③ 손가락 따라오는 60fps 스와이프 엔진 ---------- */
  var G = null;
  var TAB_SEL = '#v283CommTab,#v291TrCommTab,#v291CommTripTab,#v291CommTrTab,#v344AiLeftTab,#swipeHintRight,#swipeHintLeft,#v224EdgeRail';
  function curScreen(){
    var cm = q('v276CommModal'), ai = q('aiModal');
    if(cm && !cm.hidden) return 'community';
    if(ai && !ai.hidden) return 'assistant';
    return 'translator';
  }
  function otherOverlayOpen(){
    try{
      if(typeof window.v178TopLayer === 'function'){
        var L = window.v178TopLayer();
        if(L && L.id !== 'aiModal' && L.id !== 'v276CommModal') return true;
      }
    }catch(e){}
    try{
      if(document.querySelectorAll){
        var ps = document.querySelectorAll('.promodal');
        for(var i = 0; i < ps.length; i++){
          var p = ps[i];
          if(!p || p.id === 'aiModal' || p.id === 'v276CommModal') continue;
          if(visibleEl(p)) return true;
        }
      }
      if(visibleEl(q('ch3App'))) return true;
      var sp = q('jbSplash'); if(sp && visibleEl(sp)) return true;
    }catch(e2){}
    return false;
  }
  function swipeBlockedTarget(node){
    var n = node, depth = 0;
    while(n && depth < 24){
      try{
        if(n.closest && n.closest(TAB_SEL)) return true;
        var tag = String(n.nodeName || '').toUpperCase();
        if(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'VIDEO' || tag === 'IFRAME') return true;
        if(n.isContentEditable) return true;
        var id = String(n.id || '');
        if(id === 'v224EdgeRail') return true;
      }catch(e){}
      n = n.parentNode; depth++;
    }
    return false;
  }
  function targetOf(from, dir){
    var r = '';
    try{ if(window.jb285 && typeof window.jb285.swipeTarget === 'function') r = String(window.jb285.swipeTarget(from, dir) || ''); }catch(e){}
    if(!r){ try{ if(typeof window.v285SwipeTarget === 'function') r = String(window.v285SwipeTarget(from, dir) || ''); }catch(e2){} }
    /* v366 (#37 최종): BeeChat 모드에서는 왼쪽 메인으로 가는 목표(community)를 v366 스와이프 핸들러가 맡는다 */
    if(r === 'community' && isLeftBeechat()) return '';
    return r;
  }
  function incEl(g){ return g.target === 'community' ? q('v276CommModal') : (g.target === 'assistant' ? q('aiModal') : null); }
  function outEl(g){ return g.from === 'community' ? q('v276CommModal') : (g.from === 'assistant' ? q('aiModal') : null); }
  function prepDragEl(el){
    if(!el) return;
    try{ el.classList.add('v346anim'); el.style.transition = 'none'; el.style.willChange = 'transform'; }catch(e){}
  }
  function beginDrag(g){
    var inc = incEl(g); if(!inc){ g.locked = false; return false; }
    g.inc = inc; g.out = outEl(g);
    g.incWasHidden = !!inc.hidden;
    try{ inc.classList.remove('v276slidein'); inc.classList.remove('aiSlideIn'); }catch(e){}
    try{ inc.hidden = false; }catch(e2){}
    prepDragEl(inc);
    if(g.out && g.out !== inc) prepDragEl(g.out);
    g.aiGhosted = false;
    if(g.from === 'community' && g.target === 'translator'){
      var ai = q('aiModal');
      if(!isAsstMode() && ai && !ai.hidden){
        try{ ai.classList.add('v346ghost'); g.aiGhosted = true; }catch(e3){}
      }
    }
    return true;
  }
  function applyDrag(g, dx){
    var vw = (window.innerWidth || 390);
    var adx = Math.min(vw, Math.abs(dx));
    var p = adx / vw;
    var sign = (g.dir === 'left') ? 1 : -1;
    var incX = sign * vw * (1 - p);
    if(g.inc) g.inc.style.transform = 'translate3d(' + incX.toFixed(1) + 'px,0,0)';
    if(g.out && g.out !== g.inc) g.out.style.transform = 'translate3d(' + dx.toFixed(1) + 'px,0,0)';
  }
  function snapTo(g, done){
    var vw = (window.innerWidth || 390);
    var sign = (g.dir === 'left') ? 1 : -1;
    var incTo = done ? 'translate3d(0px,0,0)' : 'translate3d(' + (sign * vw) + 'px,0,0)';
    var outTo = done ? 'translate3d(' + (-sign * vw) + 'px,0,0)' : 'translate3d(0px,0,0)';
    var tr = 'transform 280ms cubic-bezier(.22,.72,.2,1)';
    try{
      if(g.inc){ g.inc.style.transition = tr; g.inc.style.transform = incTo; }
      if(g.out && g.out !== g.inc){ g.out.style.transition = tr; g.out.style.transform = outTo; }
    }catch(e){}
  }
  function cleanupDrag(g){
    try{ if(g.inc) clearInline(g.inc); }catch(e){}
    try{ if(g.out && g.out !== g.inc) clearInline(g.out); }catch(e2){}
    try{ var ai2 = q('aiModal'); if(ai2) ai2.classList.remove('v346ghost'); }catch(e4){}
  }
  function finishCommit(g){
    try{
      if(g.target === 'community'){
        if(g.from === 'translator') callH('cf'); else callH('oc', g.dir === 'left' ? 'left' : 'right');
        var cm = q('v276CommModal'); stripBuiltInAnim(cm); dropAnimClasses(cm);
        var ai = q('aiModal'); if(ai){ stripBuiltInAnim(ai); dropAnimClasses(ai); }
      } else if(g.target === 'assistant'){
        callH('oa');
        var ai2 = q('aiModal'); if(ai2){ stripBuiltInAnim(ai2); dropAnimClasses(ai2); }
      } else if(g.target === 'translator'){
        if(g.from === 'community') callH('ct'); else if(g.from === 'assistant') callH('ca');
        var cm2 = q('v276CommModal'); if(cm2){ dropAnimClasses(cm2); }
        var ai3 = q('aiModal'); if(ai3){ dropAnimClasses(ai3); }
      }
    }catch(e){}
    cleanupDrag(g);
    afterOpenSync();
  }
  function finishCancel(g){
    try{ if(g.inc && g.incWasHidden){ g.inc.hidden = true; stripBuiltInAnim(g.inc); } }catch(e2){}
    cleanupDrag(g);
  }
  var v371SwallowUntil = 0;
  function onTouchStart(ev){
    if(v371SwallowUntil && (new Date()).getTime() < v371SwallowUntil) return;
    if(G || busy) return;
    if(reduced()) return;
    if(!ev || !ev.touches || ev.touches.length !== 1) return;
    if(otherOverlayOpen()) return;
    var t = ev.touches[0]; if(!t) return;
    var from = curScreen();
    var tR = targetOf(from, 'right'), tL = targetOf(from, 'left');
    if(!tR && !tL) return;
    if(swipeBlockedTarget(ev.target)) return;
    G = { x:Number(t.clientX) || 0, y:Number(t.clientY) || 0, from:from, tR:tR, tL:tL, dir:'', locked:false, target:'', t0:(new Date()).getTime(), lastX:Number(t.clientX) || 0, aiGhosted:false };
  }
  function onTouchMove(ev){
    if(!G) return;
    var t = ev.touches && ev.touches[0]; if(!t) return;
    var dx = (Number(t.clientX) || 0) - G.x, dy = (Number(t.clientY) || 0) - G.y;
    if(!G.locked){
      if(Math.abs(dy) > 14 && Math.abs(dy) > Math.abs(dx)){ G = null; return; }
      if(Math.abs(dx) < 10 || Math.abs(dx) <= Math.abs(dy) * 1.25) return;
      var dir = dx > 0 ? 'right' : 'left';
      var target = dir === 'right' ? G.tR : G.tL;
      if(!target){ G = null; return; }
      /* v371: 왼쪽 화면이 BeeChat 이면 끌기 애니메이션 없이 바로 BeeChat 열기 */
      if(target === 'beechat'){
        G = null;
        v371SwallowUntil = (new Date()).getTime() + 900;
        try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(eB0){}
        try{ if(ev.cancelable) ev.preventDefault(); }catch(eB1){}
        try{ openBeechatLeft(dir === 'right' ? 'v346inL' : 'v346inR'); }catch(eB2){}
        return;
      }
      G.dir = dir; G.target = target;
      if(!beginDrag(G)){ G = null; return; }
      G.locked = true;
    }
    try{ ev.stopPropagation(); }catch(e0){}
    try{ if(ev.cancelable) ev.preventDefault(); }catch(e1){}
    G.lastX = Number(t.clientX) || 0;
    applyDrag(G, dx);
  }
  function onTouchEnd(ev){
    if(v371SwallowUntil && (new Date()).getTime() < v371SwallowUntil){
      try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(eB3){}
      try{ if(ev && ev.cancelable) ev.preventDefault(); }catch(eB4){}
      return;
    }
    if(!G) return;
    var g = G; G = null;
    if(!g.locked) return;
    try{ ev.stopPropagation(); }catch(e0){}
    try{ if(ev.cancelable) ev.preventDefault(); }catch(e1){}
    var t = ev.changedTouches && ev.changedTouches[0];
    var endX = t ? (Number(t.clientX) || 0) : g.lastX;
    var dx = endX - g.x;
    var dt = Math.max(1, (new Date()).getTime() - g.t0);
    var speed = Math.abs(dx) / dt;
    var vw = (window.innerWidth || 390);
    var p = Math.min(1, Math.abs(dx) / vw);
    var cancelled = (ev && ev.type === 'touchcancel');
    var commit = !cancelled && (p >= 0.28 || (speed >= 0.45 && Math.abs(dx) >= 24));
    if(g.dir === 'left' && dx > 0 && p < 0.05) commit = false;
    if(g.dir === 'right' && dx < 0 && p < 0.05) commit = false;
    try{ if(typeof window.v291MarkSwipeFire === 'function') window.v291MarkSwipeFire(); }catch(eM){}
    snapTo(g, commit);
    setTimeout(function(){ if(commit) finishCommit(g); else finishCancel(g); }, 292);
  }
  function hookSwipe(){
    try{
      window.addEventListener('touchstart', onTouchStart, { capture:true, passive:true });
      window.addEventListener('touchmove', onTouchMove, { capture:true, passive:false });
      window.addEventListener('touchend', onTouchEnd, { capture:true, passive:false });
      window.addEventListener('touchcancel', onTouchEnd, { capture:true, passive:false });
    }catch(e){}
  }

  /* ---------- 🧩 추가 피드백 ① 커뮤니티 상세 모달 [📤 내보내기] 버튼 ---------- */
  function detailArticle(){ try{ var b = q('v307DetailBody'); return b ? b.querySelector('article.v276post') : null; }catch(e){ return null; } }
  function exportTextOf(art){
    try{
      if(!art) return { title:'', text:'' };
      var ttl = art.querySelector('.v276postTtl'), bd = art.querySelector('.v276postBody');
      var title = ttl ? String(ttl.textContent || '').trim() : '';
      var body = bd ? String(bd.textContent || '').trim() : '';
      var code = '';
      var sc = art.querySelector('[data-v288-save-course]');
      if(sc) code = String(sc.getAttribute('data-v288-save-course') || '').trim();
      var out = (title ? title + '\n\n' : '') + body;
      if(code) out += '\n\n' + t('exportCodeLabel') + ': ' + code;
      return { title:title, text:out };
    }catch(e){ return { title:'', text:'' }; }
  }
  function legacyCopy(text){
    try{
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      (document.body || document.documentElement).appendChild(ta);
      try{ ta.focus(); ta.select(); }catch(e0){}
      var ok = false;
      try{ ok = document.execCommand && document.execCommand('copy'); }catch(e1){ ok = false; }
      try{ ta.parentNode.removeChild(ta); }catch(e2){}
      toast(ok ? t('exportCopied') : t('exportFailed'));
      return !!ok;
    }catch(e3){ toast(t('exportFailed')); return false; }
  }
  function copyFallback(text){
    try{
      if(typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(function(){ toast(t('exportCopied')); }, function(){ legacyCopy(text); });
        return true;
      }
    }catch(e){}
    return legacyCopy(text);
  }
  function exportCommunity(art){
    var o = exportTextOf(art || detailArticle());
    if(!o.text) return false;
    try{
      if(typeof navigator !== 'undefined' && typeof navigator.share === 'function'){
        var pr = navigator.share({ title:o.title || t('exportBtn'), text:o.text });
        if(pr && pr.then){
          pr.then(function(){ toast(t('exportShared')); }, function(err){
            if(err && String(err.name || '') === 'AbortError') return;
            copyFallback(o.text);
          });
          return true;
        }
      }
    }catch(e){}
    return copyFallback(o.text);
  }
  function decorateDetailExport(){
    try{
      var body = q('v307DetailBody'); if(!body) return false;
      var art = body.querySelector ? body.querySelector('article.v276post') : null;
      if(!art) return false;
      var acts = art.querySelector ? art.querySelector('.v276postActs') : null;
      if(!acts){
        acts = document.createElement('div'); acts.className = 'v276postActs';
        art.appendChild(acts);
      }
      if(acts.querySelector('[data-v346-export]')) return true;
      var btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'v276act v346export'; btn.setAttribute('data-v346-export', '1');
      btn.textContent = t('exportBtn');
      var save = acts.querySelector('[data-v288-save-course]');
      if(save && save.parentNode === acts) acts.insertBefore(btn, save.nextSibling);
      else acts.appendChild(btn);
      return true;
    }catch(e){ return false; }
  }
  function hookExport(){
    try{
      if(window.__jb346hExportBound) return;
      window.__jb346hExportBound = true;
      document.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 8){
          try{
            if(n.getAttribute && n.getAttribute('data-v346-export') === '1'){
              try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
              try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
              try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
              exportCommunity();
              return;
            }
          }catch(e3){}
          n = n.parentNode; d++;
        }
      }, true);
    }catch(e){}
  }

  /* ---------- 🧩 추가 피드백 ② #ch3Launcher — 여행 일기·세계 지도 등 모달에서만 숨김 ---------- */
  function activeInputFocused(){
    try{
      var a = document.activeElement; if(!a) return false;
      var tag = String(a.nodeName || '').toUpperCase();
      if(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true;
      return !!a.isContentEditable;
    }catch(e){ return false; }
  }
  function launcherHiddenReason(){
    try{
      /* 2026-12-24 정정: 커뮤니티 목록(#v276CommModal)과 상세(#v307DetailBody)에서는 💬 BeeChat 런처를 그대로 노출한다.
         여행 일기·세계 지도 등 다른 모달에서만 숨긴다. */
      var ids = ['v265DiaryModal', 'v346WorldModal', 'v285FoodModal', 'v288CourseShareModal', 'v238PreTripModal', 'v306MeetModal', 'setModal', 'proModal', 'v228ProModal', 'helpModal', 'noticeModal', 'v283Lightbox', 'v234DrawerModal', 'v346ShortsAsk'];
      for(var i = 0; i < ids.length; i++){ if(visibleEl(q(ids[i]))) return ids[i]; }
      if(document.getElementsByClassName){
        /* v390 ⚡ querySelectorAll('.promodal') 전체 탐색 → 라이브 컬렉션 (타이머가 300~500ms 마다 부름) */
        var ps = document.getElementsByClassName('promodal');
        for(var j = 0; j < ps.length; j++){
          var p = ps[j]; if(!p || p.id === 'aiModal' || p.id === 'v276CommModal' || p.id === 'v307PostDetail' || ids.indexOf(p.id) >= 0) continue;
          if(visibleEl(p)) return p.id || 'promodal';
        }
      }
      /* v371: BeeChat 화면에서는 BeeChat 알약을 숨긴다(그 화면의 플로팅 버튼은 🌏 여행자 커뮤니티 1개) */
      try{ if(window.jb371Modes && typeof window.jb371Modes.isBeechatScreen === 'function' && window.jb371Modes.isBeechatScreen()) return 'ch3App'; }catch(e371l){}
      /* v357 ⑭: 화면 순환 모드(BeeChat/커뮤니티)에서는 BeeChat 화면 위에서도 작은 전환 아이콘을 숨기지 않는다 */
      var __v357cyc = false; try{ __v357cyc = !!(window.jb356Ch3 && typeof window.jb356Ch3.isModeCycle === 'function' && window.jb356Ch3.isModeCycle()); }catch(eCyc346){}
      if(!__v357cyc && visibleEl(q('ch3App'))) return 'ch3App';
      if(activeInputFocused() && !visibleEl(q('v276CommModal'))) return 'input';
    }catch(e){}
    return '';
  }
  function syncLauncher(){
    try{
      var l = q('ch3Launcher'); if(!l) return false;
      var hide = !!launcherHiddenReason() || !!window.JB_CH3_HIDE_LAUNCHER;
      try{ if(!!l.hidden !== !!hide) l.hidden = hide; }catch(e0){}
      return hide;
    }catch(e){ return false; }
  }
  var obsPend = 0;
  function bodyTick(){
    obsPend = 0;
    try{ decorateDetailExport(); }catch(e0){}
    try{ syncLauncher(); }catch(e1){}
  }
  function scheduleBodyTick(){
    if(obsPend) return;
    obsPend = setTimeout(bodyTick, 0);
  }
  function hookBodyObs(){
    try{
      if(typeof MutationObserver === 'function' && !window.__jb346hBodyObs){
        window.__jb346hBodyObs = true;
        var obs = new MutationObserver(function(muts){
          try{ if(document.hidden) return; }catch(eHid1){}   /* v413 ⚡ 화면이 꺼져 있으면 쉼 */
          /* v390 ⚡ #ch3App 내부 DOM 재조립(탭 전환·render)은 launcher·커뮤니티 상세와 무관 — body 전체 관찰자 패스 */
          try{ var app0 = document.getElementById('ch3App'); if(app0 && muts && muts.length){ var allIn = true; for(var mi=0;mi<muts.length;mi++){ var mt = muts[mi] && muts[mi].target; if(!mt || mt === app0 || !app0.contains(mt)){ allIn = false; break; } } if(allIn) return; } }catch(eBf){}
          scheduleBodyTick();
        });
        obs.observe(document.body, { attributes:true, attributeFilter:['hidden', 'class'], subtree:true, childList:true });
      }
      document.addEventListener('focusin', function(){ scheduleBodyTick(); }, true);
      document.addEventListener('focusout', function(){ scheduleBodyTick(); }, true);
    }catch(e){}
  }

  /* ---------- 초기화 ---------- */
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ hookCoach(); }catch(e1){}
    try{ hookSwipe(); }catch(e3){}
    try{ hookExport(); }catch(e4){}
    try{ hookBodyObs(); }catch(e5){}
    try{
      window.addEventListener('click', onCaptureClick, true);
    }catch(e6){}
    try{ bodyTick(); }catch(e7){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb346 = {
        version: 346,
        i18n: V346_T, dicts: dicts, lang: v346Lang, t: t,
        addDict: function(name, dict){ if(name && dict){ dicts[name] = dict; } },
        reducedMotion: reduced,
        coachBlockedBy: coachOverlayOpen,
        screen: curScreen,
        decorateDetailExport: decorateDetailExport,
        exportCommunity: exportCommunity,
        exportTextOf: exportTextOf,
        launcherHiddenReason: launcherHiddenReason,
        syncLauncher: syncLauncher,
        anim: { animIn: animIn, animOutThen: animOutThen }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
