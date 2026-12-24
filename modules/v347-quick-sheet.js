/* =====================================================================
   v347 ① 여행 비서 퀵앱 UX 개편 — 반투명 바텀시트 + 2~3열 카드 그리드
     · 상위 폴더/아이콘을 누르면 위쪽 메인 메뉴는 그대로 두고, 아래에서 반투명 바텀시트가
       translate3d 로 쓱 올라와 하위 퀵앱을 2~3열 카드 그리드로 종횡 정렬해 보여 준다.
     · 🧰 전체 도구 · 🔥 항공권 특가 · ✨ 숨은 꿀기능 → 같은 바텀시트에 카테고리별
       (번역 · 이동 · 서류 · 생활 · 안전 · 커뮤니티) 그리드로 표시한다 (화면 이동 없음).
     · 바깥(어두운 반투명 배경) 탭 · 아래로 스와이프 · ✕ 닫기 버튼으로 닫힌다.
     · 60fps: transform: translate3d + opacity 만 애니메이션(reduced-motion 존중).
   index.html 여유가 없어 이 모듈에 모두 담는다 (v344-freeboard.js 로더가 v347-* 를 불러온다).
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    sheetAria:{ko:'하위 퀵앱 바텀시트', en:'Quick app bottom sheet', ja:'クイックアプリのボトムシート', zh:'快捷应用底部面板', th:'แผงแอปด่วนด้านล่าง', vi:'Bảng ứng dụng nhanh dưới màn hình', es:'Panel inferior de accesos rápidos'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar'},
    allTitle:{ko:'🧰 전체 도구', en:'🧰 All tools', ja:'🧰 すべてのツール', zh:'🧰 全部工具', th:'🧰 เครื่องมือทั้งหมด', vi:'🧰 Tất cả công cụ', es:'🧰 Todas las herramientas'},
    allSub:{ko:'카테고리에서 골라 한 번에 · 화면 이동 없이', en:'Pick from categories · without leaving this screen', ja:'カテゴリから選んですぐ · 画面移動なし', zh:'按分类选择 · 不离开当前画面', th:'เลือกตามหมวดหมู่ · ไม่ต้องเปลี่ยนหน้าจอ', vi:'Chọn theo danh mục · không đổi màn hình', es:'Elige por categoría · sin cambiar de pantalla'},
    catTrans:{ko:'🗣️ 번역', en:'🗣️ Translate', ja:'🗣️ 翻訳', zh:'🗣️ 翻译', th:'🗣️ แปลภาษา', vi:'🗣️ Dịch', es:'🗣️ Traducir'},
    catMove:{ko:'🚕 이동', en:'🚕 Transport', ja:'🚕 移動', zh:'🚕 出行', th:'🚕 เดินทาง', vi:'🚕 Di chuyển', es:'🚕 Transporte'},
    catDocs:{ko:'📄 서류', en:'📄 Documents', ja:'📄 書類', zh:'📄 证件资料', th:'📄 เอกสาร', vi:'📄 Giấy tờ', es:'📄 Documentos'},
    catLife:{ko:'🌤️ 생활', en:'🌤️ Daily life', ja:'🌤️ くらし', zh:'🌤️ 生活', th:'🌤️ ชีวิตประจำวัน', vi:'🌤️ Đời sống', es:'🌤️ Día a día'},
    catSafe:{ko:'🛡️ 안전', en:'🛡️ Safety', ja:'🛡️ 安全', zh:'🛡️ 安全', th:'🛡️ ปลอดภัย', vi:'🛡️ An toàn', es:'🛡️ Seguridad'},
    catComm:{ko:'🌏 커뮤니티', en:'🌏 Community', ja:'🌏 コミュニティ', zh:'🌏 社区', th:'🌏 ชุมชน', vi:'🌏 Cộng đồng', es:'🌏 Comunidad'},
    openViewer:{ko:'🪪 한꺼번에 보기 전체 화면', en:'🪪 Open all-in-one viewer', ja:'🪪 まとめて表示を全画面で開く', zh:'🪪 全屏打开集中查看', th:'🪪 เปิดจอดูทั้งหมดแบบเต็มจอ', vi:'🪪 Mở chế độ xem tất cả toàn màn hình', es:'🪪 Abrir visor conjunto a pantalla completa'},
    openDiary:{ko:'📸 여행 일기 열기', en:'📸 Open travel diary', ja:'📸 旅行日記を開く', zh:'📸 打开旅行日记', th:'📸 เปิดไดอารี่ท่องเที่ยว', vi:'📸 Mở nhật ký du lịch', es:'📸 Abrir diario de viaje'},
    openWeather:{ko:'🌤️ 오늘 날씨 열기', en:'🌤️ Open today’s weather', ja:'🌤️ 今日の天気を開く', zh:'🌤️ 打开今日天气', th:'🌤️ เปิดอากาศวันนี้', vi:'🌤️ Mở thời tiết hôm nay', es:'🌤️ Abrir el tiempo de hoy'},
    deals:{ko:'🔥 뚝 떨어진 항공권', en:'🔥 Flight price drops', ja:'🔥 急落した航空券', zh:'🔥 大降价机票', th:'🔥 ตั๋วเครื่องบินราคาตก', vi:'🔥 Vé máy bay giảm sâu', es:'🔥 Billetes que caen'},
    gems:{ko:'✨ 숨은 꿀기능', en:'✨ Hidden gems', ja:'✨ 隠れた便利機能', zh:'✨ 隐藏宝藏功能', th:'✨ ฟีเจอร์ลับสุดคุ้ม', vi:'✨ Tính năng ẩn hay ho', es:'✨ Funciones ocultas'},
    cols3:{ko:'3열 카드 그리드', en:'3-column grid', ja:'3列カード', zh:'3列卡片', th:'การ์ด 3 คอลัมน์', vi:'Lưới 3 cột', es:'Cuadrícula de 3 columnas'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s, r){ try{ return (r || document).querySelector(s); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function t215(k){ try{ if(window.jb215 && typeof window.jb215.t === 'function') return String(window.jb215.t(k) || k); }catch(e){} return String(k || ''); }
  function haptic(ms){ try{ if(navigator && navigator.vibrate) navigator.vibrate(ms || 10); }catch(e){} }

  /* ---- 상위 아이콘 → 부채꼴 정의(V215_FANS 등)를 바텀시트 데이터로 ---- */
  var SHEET_DEFS = {
    v205RestToggle: { id:'v205RestFolder', key:'rest', icon:'🍽️', labId:'v205RestLab', fan:'v205RestFolder' },
    v205PrepToggle: { id:'v205PrepFolder', key:'prep', icon:'🧳', labId:'v205PrepLab', fan:'v205PrepFolder' },
    v210AirToggle:  { id:'v210AirFolder', key:'air', icon:'🛫', labId:'v210AirLab', fan:'v210AirFolder' },
    aiLiveBtn:      { id:'aiLiveBtn', key:'live', icon:'🎥', labSel:'#aiLiveBtn .aiglab', fan:'aiLiveBtn' },
    hubViewerBtn:   { id:'hubViewerBtn', key:'imm', icon:'🪪', labId:'hubViewerLab', fan:'hubViewerBtn', topAction:{ id:'hubViewerBtn', labelK:'openViewer' } },
    v210TransitBtn: { id:'v210TransitBtn', key:'transit', icon:'🚇', labId:'v210TransitLab', fan:'v210TransitBtn' },
    v210HubBtn:     { id:'v210HubBtn', key:'weather', icon:'🌤️', labSel:'#v210HubBtn', fan:'v210HubBtn', topAction:{ id:'v210HubBtn', labelK:'openWeather' } },
    v265DiaryBtn:   { id:'v265DiaryCell', key:'diary', icon:'📸', labId:'v265DiaryLab', fan:'v265DiaryCell', topAction:{ id:'v265DiaryBtn', labelK:'openDiary' } }
  };
  var TAP_IDS = ['v205RestToggle','v205PrepToggle','v210AirToggle','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsBtn','v265DiaryBtn','v210HubBtn'];
  var FAN_TO_TAP = {
    v205RestFolder:'v205RestToggle', v205PrepFolder:'v205PrepToggle', v210AirFolder:'v210AirToggle',
    aiLiveBtn:'aiLiveBtn', hubViewerBtn:'hubViewerBtn', v210TransitBtn:'v210TransitBtn',
    v210HubBtn:'v210HubBtn', v210HubBtnWx:'v210HubBtn', v265DiaryCell:'v265DiaryBtn', v265DiaryBtn:'v265DiaryBtn'
  };

  /* ---- 전체 도구 카테고리 (번역·이동·서류·생활·안전·커뮤니티) ---- */
  var CAT_ORDER = ['trans','move','docs','life','safe','comm'];
  var CAT_TITLE = { trans:'catTrans', move:'catMove', docs:'catDocs', life:'catLife', safe:'catSafe', comm:'catComm' };
  var CAT_OF = {
    live:'trans', cam:'trans', album:'trans', webTr:'trans',
    taxi:'move', lastTrain:'move', kick:'move', hotelTop5:'move', taxiHotel:'move', parcel:'move', map:'move', airport:'move', transfer:'move', lounge:'move', cheapFlight:'move',
    prepDocs:'docs', pack:'docs', plug:'docs', offline:'docs', card:'docs', rent:'docs', course:'docs', immStrict:'docs', visa:'docs', immQA:'docs', customs:'docs', lostbag:'docs', vault:'docs',
    wxClothes:'life', wxUv:'life', wxRain:'life', fx:'life', atm:'life', delivery:'life', restNearby:'life', michelin:'life', aiShop:'life', aiPrice:'life', aiPharm:'life', ledger:'life', docent:'life', mySpots:'life', ytStudy:'life',
    qrSafe:'safe', scamHub:'safe', sos:'safe', allergyScan:'safe', pharmNum:'safe',
    cShare:'comm', cBoard:'comm', cQa:'comm', cMeet:'comm', cBest:'comm', cDeals:'comm', cFood:'comm'
  };

  function fanDefById(fid){
    try{
      var jb = window.jb215 || {};
      var arr = jb.fans || [];
      for(var i = 0; i < arr.length; i++){ if(arr[i] && arr[i].id === fid) return arr[i]; }
      if(jb.wxFan && jb.wxFan.id === fid) return jb.wxFan;
      if(jb.diaryFan && jb.diaryFan.id === fid) return jb.diaryFan;
      if(jb.allToolsFan && jb.allToolsFan.id === fid) return jb.allToolsFan;
      if(fid === 'v210HubBtn' && jb.wxFan) return jb.wxFan;
    }catch(e){}
    return null;
  }
  function fanItems(def){
    if(!def || !def.items) return [];
    var out = [];
    for(var i = 0; i < def.items.length; i++){
      var it = def.items[i]; if(!it) continue;
      try{ if(typeof window.jbYtStudyHidden === 'function' && window.jbYtStudyHidden(it.id)) continue; }catch(e){}
      out.push({ id: it.id, ico: it.ico || '•', lab: t215(it.k), run: (function(id){ return function(){ try{ if(window.jb215 && typeof window.jb215.run === 'function') window.jb215.run(id); }catch(e){} }; })(it.id) });
    }
    return out;
  }
  function allToolsGroups(){
    var groups = {}; var i;
    for(i = 0; i < CAT_ORDER.length; i++) groups[CAT_ORDER[i]] = [];
    groups.move.push({ id:'v347Deals', ico:'🔥', lab: t('deals'), run: function(){ try{ if(window.jb347Flights && typeof window.jb347Flights.open === 'function') window.jb347Flights.open(); }catch(e){} } });
    groups.life.push({ id:'v347Gems', ico:'✨', lab: t('gems'), run: function(){ try{ if(window.jb347Gems && typeof window.jb347Gems.open === 'function') window.jb347Gems.open(); else { var hb = el('helpBtn'); if(hb) hb.click(); } }catch(e){} } });
    try{
      var tools = (window.v234DrawerTools && typeof window.v234DrawerTools === 'function') ? window.v234DrawerTools() : [];
      for(i = 0; i < tools.length; i++){
        var tl = tools[i]; if(!tl) continue;
        var cat = CAT_OF[tl.id] || 'life';
        groups[cat].push({ id: tl.id, ico: tl.ico || '•', lab: t215(tl.k), run: (function(id){ return function(){ try{ if(typeof window.v234RunTool === 'function') window.v234RunTool(id); }catch(e){} }; })(tl.id) });
      }
    }catch(e){}
    return groups;
  }

  /* ---- DOM & CSS ---- */
  function injectCss(){
    try{
      if(el('v347SheetCss')) return;
      var st = document.createElement('style'); st.id = 'v347SheetCss';
      st.textContent =
        /* ② 설정창(#setModal) 뒷배경 좌우 밀림 차단 — 세로(pan-y)만 허용 · 가로 스크롤/오버스크롤 금지 */
        'html.jbBgLock,body.jbBgLock{overflow-x:hidden !important;overscroll-behavior-x:none !important}' +
        'html.jbBgLock #setModal .procard,body.jbBgLock #setModal .procard{touch-action:pan-y !important;overflow-x:hidden !important;overscroll-behavior-x:none !important;overflow-y:auto !important}' +
        '#v347SheetRoot{position:fixed;inset:0;z-index:1495;display:none;pointer-events:none}' +
        '#v347SheetRoot.on{display:block}' +
        '#v347SheetBackdrop{position:absolute;inset:0;background:rgba(8,12,22,.30);opacity:0;transition:opacity .22s ease;pointer-events:auto;-webkit-tap-highlight-color:transparent}' +
        '#v347SheetRoot.show #v347SheetBackdrop{opacity:1}' +
        '#v347Sheet{position:absolute;left:0;right:0;bottom:0;max-height:76vh;max-height:76dvh;box-sizing:border-box;border-radius:22px 22px 0 0;' +
          'background:rgba(255,255,255,.88);-webkit-backdrop-filter:blur(18px) saturate(1.25);backdrop-filter:blur(18px) saturate(1.25);' +
          'border-top:1px solid rgba(255,255,255,.75);box-shadow:0 -12px 40px rgba(15,23,42,.22);' +
          'transform:translate3d(0,100%,0);transition:transform .26s cubic-bezier(.22,.72,.2,1);will-change:transform;' +
          'display:flex;flex-direction:column;pointer-events:auto;touch-action:pan-y;padding:0 0 calc(12px + env(safe-area-inset-bottom,0px))}' +
        '#v347SheetRoot.show #v347Sheet{transform:translate3d(0,0,0)}' +
        /* v348: 손가락 스와이프로 닫기 — 잡는 손잡이(#v347SheetGrab)·머리(#v347SheetHead)는 touch-action:none 이라야 pointercancel 없이 pointermove 가 온다 (본문은 pan-y 스크롤 유지) */
        '#v347SheetGrab,#v347SheetHead{touch-action:none}' +
        '#v347Sheet.dragging{transition:none}' +
        'html[data-theme="dark"] #v347Sheet{background:rgba(24,28,36,.90);border-top-color:rgba(255,255,255,.12);box-shadow:0 -12px 40px rgba(0,0,0,.55)}' +
        '#v347SheetGrab{flex:0 0 auto;display:flex;align-items:center;justify-content:center;padding:8px 0 2px;cursor:grab}' +
        '#v347SheetGrab i{display:block;width:42px;height:4px;border-radius:999px;background:rgba(100,116,139,.55)}' +
        '#v347SheetHead{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:4px 14px 8px}' +
        '#v347SheetIcon{flex:0 0 auto;width:34px;height:34px;border-radius:11px;display:inline-flex;align-items:center;justify-content:center;font-size:19px;background:var(--soft,#f1f5f9)}' +
        '#v347SheetTtlWrap{flex:1 1 auto;min-width:0}' +
        '#v347SheetTitle{margin:0;font-size:15.5px;font-weight:900;line-height:1.2;color:var(--ink,#0f172a);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v347SheetSub{margin:2px 0 0;font-size:11px;font-weight:700;color:var(--sub,#64748b);line-height:1.3}' +
        '#v347SheetClose{flex:0 0 auto;width:34px;height:34px;border-radius:999px;border:1px solid rgba(100,116,139,.3);background:rgba(255,255,255,.7);color:var(--ink,#0f172a);font-family:inherit;font-size:15px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #v347SheetClose{background:rgba(255,255,255,.08)}' +
        '#v347SheetBody{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:2px 12px 4px}' +
        '#v347SheetTopAct{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;box-sizing:border-box;margin:0 0 8px;padding:10px 12px;min-height:42px;border-radius:13px;border:1.5px solid var(--accent,#f59e0b);background:var(--soft,#fff7e0);color:var(--ink,#0f172a);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v347SheetGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;align-items:stretch}' +
        '#v347SheetGrid[data-cols="2"]{grid-template-columns:repeat(2,minmax(0,1fr))}' +
        '.v347catgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;align-items:stretch;margin:0 0 4px}' +
        '.v347qcard{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;min-height:78px;padding:10px 6px;box-sizing:border-box;border-radius:16px;border:1px solid rgba(148,163,184,.30);background:rgba(255,255,255,.86);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:800;line-height:1.25;text-align:center;word-break:keep-all;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .12s ease}' +
        '.v347qcard:active{transform:scale(.96)}' +
        'html[data-theme="dark"] .v347qcard{background:rgba(255,255,255,.07);color:#f1f5f9;border-color:rgba(255,255,255,.12)}' +
        '.v347qcard .v347qico{font-size:26px;line-height:1}' +
        '.v347qcard .v347qlab{display:block;max-width:100%;overflow-wrap:anywhere}' +
        '.v347cat{margin:10px 2px 6px;font-size:12.5px;font-weight:900;color:var(--ink,#0f172a);display:flex;align-items:center;gap:6px}' +
        '.v347cat:first-child{margin-top:2px}' +
        '.v347cat span{font-size:10.5px;font-weight:800;color:var(--sub,#64748b)}' +
        '@media (max-width:340px){#v347SheetGrid,.v347catgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.v347qcard{min-height:72px;font-size:11px}}' +
        '@media (prefers-reduced-motion:reduce){#v347SheetBackdrop,#v347Sheet{transition-duration:.01s !important}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  var rootEl = null, panelEl = null, bodyEl = null, titleEl = null, subEl = null, iconEl = null, gridEl = null, closeEl = null;
  var opened = false, closingT = 0, cur = null, bypassClick = false;
  function ensureDom(){
    if(rootEl && rootEl.parentNode) return true;
    try{
      rootEl = document.createElement('div'); rootEl.id = 'v347SheetRoot'; rootEl.setAttribute('aria-hidden', 'true');
      rootEl.innerHTML =
        '<div id="v347SheetBackdrop" data-v347-close="1"></div>' +
        '<section id="v347Sheet" role="dialog" aria-modal="true" aria-labelledby="v347SheetTitle">' +
          '<div id="v347SheetGrab" aria-hidden="true"><i></i></div>' +
          '<div id="v347SheetHead">' +
            '<span id="v347SheetIcon" aria-hidden="true">🧰</span>' +
            '<span id="v347SheetTtlWrap"><h3 id="v347SheetTitle"></h3><p id="v347SheetSub"></p></span>' +
            '<button type="button" id="v347SheetClose" aria-label="' + esc(t('close')) + '">✕</button>' +
          '</div>' +
          '<div id="v347SheetBody"></div>' +
        '</section>';
      document.body.appendChild(rootEl);
      panelEl = el('v347Sheet'); bodyEl = el('v347SheetBody'); titleEl = el('v347SheetTitle'); subEl = el('v347SheetSub'); iconEl = el('v347SheetIcon'); closeEl = el('v347SheetClose');
      el('v347SheetBackdrop').addEventListener('click', function(){ close(); });
      closeEl.addEventListener('click', function(){ close(); });
      /* 아래로 스와이프해서 닫기 */
      var drag = null;
      panelEl.addEventListener('pointerdown', function(ev){
        if(ev.target && ev.target.closest && ev.target.closest('#v347SheetClose')) return;
        /* v348: 본문 스크롤과 충돌하지 않게 손잡이·머리에서 시작한 터치/드래그만 닫기 제스처로 쓴다 (touch-action:none 인 영역) */
        if(!(ev.target && ev.target.closest && ev.target.closest('#v347SheetGrab,#v347SheetHead'))) return;
        drag = { y: Number(ev.clientY) || 0, x: Number(ev.clientX) || 0, dy: 0, t: Date.now(), moved: false };
        try{ if(ev.pointerId !== undefined && panelEl.setPointerCapture){ panelEl.setPointerCapture(ev.pointerId); } }catch(eP){}
      });
      panelEl.addEventListener('pointermove', function(ev){
        if(!drag) return;
        var dy = (Number(ev.clientY) || 0) - drag.y, dx = (Number(ev.clientX) || 0) - drag.x;
        if(Math.abs(dy) < 6) return;
        if(Math.abs(dx) > Math.abs(dy)) return;
        drag.dy = dy; drag.moved = true;
        if(dy > 0){
          try{
            if(panelEl.classList) panelEl.classList.add('dragging');
            panelEl.style.transform = 'translate3d(0,' + Math.round(dy) + 'px,0)';
          }catch(e0){}
        }
      });
      function endDrag(){
        if(!drag) return;
        var dy = drag.dy, moved = drag.moved;
        drag = null;
        try{ if(panelEl.classList) panelEl.classList.remove('dragging'); panelEl.style.transform = ''; }catch(e1){}
        if(moved && dy > 70){ close(); }
      }
      panelEl.addEventListener('pointerup', endDrag);
      panelEl.addEventListener('pointercancel', endDrag);
      try{
        document.addEventListener('keydown', function(ev){
          if(opened && ev && (ev.key === 'Escape' || ev.keyCode === 27) && !ev.__v347Esc){ try{ close(); }catch(e0){} }
        });
      }catch(eK){}
      return true;
    }catch(e){ return false; }
  }
  function itemHtml(it, idx){
    return '<button type="button" class="v347qcard" data-v347-item="' + esc(it.id) + '" data-v347-idx="' + idx + '" aria-label="' + esc(it.lab) + '" title="' + esc(it.lab) + '">' +
      '<span class="v347qico" aria-hidden="true">' + esc(it.ico) + '</span><span class="v347qlab">' + esc(it.lab) + '</span></button>';
  }
  var curItems = [];
  function paint(title, sub, icon, topAct, items, groups){
    if(!ensureDom()) return;
    if(titleEl) titleEl.textContent = title;
    if(subEl) subEl.textContent = sub || '';
    if(iconEl) iconEl.textContent = icon || '🧰';
    if(closeEl && closeEl.setAttribute) closeEl.setAttribute('aria-label', t('close'));
    var h = '';
    if(topAct) h += '<button type="button" id="v347SheetTopAct" data-v347-top="' + esc(topAct.id) + '" data-v347-top-label="' + esc(topAct.labelK) + '">' + esc(t(topAct.labelK)) + '</button>';
    curItems = [];
    if(groups){
      for(var c = 0; c < CAT_ORDER.length; c++){
        var cat = CAT_ORDER[c], list = groups[cat] || [];
        if(!list.length) continue;
        h += '<h4 class="v347cat" data-v347-cat="' + cat + '">' + esc(t(CAT_TITLE[cat])) + ' <span>' + list.length + '</span></h4>';
        h += '<div class="v347catgrid" data-v347-catgrid="' + cat + '">';
        for(var j = 0; j < list.length; j++){ curItems.push(list[j]); h += itemHtml(list[j], curItems.length - 1); }
        h += '</div>';
      }
    } else {
      for(var i = 0; i < items.length; i++) curItems.push(items[i]);
      var cols = (items.length <= 4 && items.length !== 3) ? 2 : 3;
      h += '<div id="v347SheetGrid" data-cols="' + cols + '">';
      for(var k = 0; k < items.length; k++) h += itemHtml(items[k], k);
      h += '</div>';
    }
    if(bodyEl) bodyEl.innerHTML = h;
  }
  function show(){
    if(!ensureDom()) return false;
    clearTimeout(closingT);
    opened = true;
    rootEl.classList.add('on');
    rootEl.setAttribute('aria-hidden', 'false');
    try{ void rootEl.offsetWidth; }catch(e0){}
    rootEl.classList.add('show');
    try{ if(document.body && document.body.classList) document.body.classList.add('v348SheetOpen'); }catch(eB0){}
    haptic(8);
    return true;
  }
  function close(){
    if(!opened || !rootEl) return false;
    opened = false; cur = null;
    try{ if(document.body && document.body.classList) document.body.classList.remove('v348SheetOpen'); }catch(eB1){}
    try{ rootEl.classList.remove('show'); rootEl.setAttribute('aria-hidden', 'true'); }catch(e0){}
    clearTimeout(closingT);
    closingT = setTimeout(function(){
      try{ if(!opened && rootEl){ rootEl.classList.remove('on'); var p = el('v347Sheet'); if(p) p.style.transform = ''; } }catch(e1){}
    }, 300);
    return true;
  }
  function openFolderDef(def){
    cur = def; curItems = [];
    var fan = fanDefById(def.fan || def.id);
    var items = fanItems(fan);
    var lab = '';
    /* v349: 앞 이모지만 떼고 일본어·중국어·태국어 등 언어 글자는 살린다 (v347: 비ASCII 통째로 삭제 → ja/zh/th 제목이 이모지만 남던 버그) */
    try{ var le = def.labId ? el(def.labId) : (def.labSel ? qs(def.labSel) : null); if(le) lab = String(le.textContent || le.getAttribute('aria-label') || '').replace(/^[^0-9A-Za-z\u00C0-\u024F\u1E00-\u1EFF\u0370-\u03FF\u0400-\u04FF\u0E00-\u0E7F\u1100-\u11FF\u3040-\u30FF\u3130-\u318F\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF\uF900-\uFAFF\uFF10-\uFF19\uFF21-\uFF3A\uFF41-\uFF5A\uFF66-\uFF9D]+/, '').trim(); }catch(eL){}
    var title = lab ? (def.icon + ' ' + lab) : def.icon;
    var sub = t('cols3') + ' · ' + items.length;
    paint(title, sub, def.icon, def.topAction || null, items, null);
    return show();
  }
  function openFolder(id){
    if(id === 'v240AllToolsBtn') return openAll();
    var def = SHEET_DEFS[id];
    if(!def) return false;
    return openFolderDef(def);
  }
  function openAll(){
    cur = { id:'alltools' }; curItems = [];
    var groups = allToolsGroups();
    paint(t('allTitle'), t('allSub'), '🧰', null, null, groups);
    return show();
  }
  function openById(id){
    if(FAN_TO_TAP[id]) return openFolder(FAN_TO_TAP[id]);
    return false;
  }
  function runItem(it){
    if(!it) return;
    close();
    try{ if(typeof it.run === 'function') setTimeout(function(){ try{ it.run(); }catch(e0){} }, 30); }catch(e){}
  }
  function wireDelegation(){
    if(!document || !document.addEventListener || window.__v347SheetWire) return;
    window.__v347SheetWire = true;
    /* 상위 아이콘 탭 가로채기 — 원래 인라인 패널/별도 화면 대신 바텀시트 */
    document.addEventListener('click', function(ev){
      if(bypassClick) return;
      var n = ev && ev.target, d = 0, id = '';
      while(n && d < 8){
        try{ if(n.id){ id = n.id; break; } }catch(e0){}
        n = n.parentNode; d++;
      }
      if(!id) return;
      if(id === 'v347SheetClose' || id === 'v347SheetBackdrop') return;
      /* 바텀시트 내부(터치)는 아래 핸들러에서 처리 */
      try{ if(ev.target && ev.target.closest && ev.target.closest('#v347Sheet')) return; }catch(eC){}
      if(TAP_IDS.indexOf(id) < 0) return;
      /* 여행 비서 화면 안에서만 동작 */
      try{ var aiM = el('aiModal'); if(!aiM || aiM.hidden) return; }catch(eA){}
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e2){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e3){}
      openFolder(id);
    }, true);
    /* 바텀시트 안 클릭 처리 */
    document.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, itId = '', topId = '';
      while(n && d < 8){
        try{
          if(n.getAttribute){ itId = String(n.getAttribute('data-v347-item') || ''); topId = String(n.getAttribute('data-v347-top') || ''); if(itId || topId) break; }
        }catch(e0){}
        n = n.parentNode; d++;
      }
      if(!itId && !topId) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e2){}
      if(topId){
        close();
        setTimeout(function(){
          bypassClick = true;
          try{ var b = el(topId); if(b) b.click(); }catch(e3){}
          setTimeout(function(){ bypassClick = false; }, 80);
        }, 20);
        return;
      }
      for(var i = 0; i < curItems.length; i++){ if(curItems[i] && String(curItems[i].id) === itId){ runItem(curItems[i]); return; } }
    });
  }
  function hookFans(){
    try{
      var orig = window.__v215FanOpen;
      if(typeof orig === 'function' && !orig.__v347wrap){
        var wrapped = function(el, id){
          if(FAN_TO_TAP[id]){
            try{ var wasOpen = false; try{ wasOpen = !!(window.jb215 && typeof window.jb215.fanIsOpen === 'function' && window.jb215.fanIsOpen()); }catch(eW){}
              if(window.jb215 && typeof window.jb215.fanClose === 'function'){ try{ window.jb215.fanClose(); }catch(eC){} }
              if(openById(id)) return true;
            }catch(e0){}
          }
          return orig.apply(this, arguments);
        };
        wrapped.__v347wrap = true;
        window.__v215FanOpen = wrapped;
      }
      if(window.jb215 && typeof window.jb215.fanOpen === 'function' && !window.jb215.fanOpen.__v347wrap){
        var of = window.jb215.fanOpen;
        var wf = function(el, id){ if(FAN_TO_TAP[id] && openById(id)) return true; return of.apply(this, arguments); };
        wf.__v347wrap = true;
        window.jb215.fanOpen = wf;
      }
    }catch(e){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureDom(); }catch(e1){}
    try{ wireDelegation(); }catch(e2){}
    try{ hookFans(); }catch(e3){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb347Sheet = {
        version: 347,
        init: init, open: openFolder, openAll: openAll, openById: openById, close: close,
        isOpen: function(){ return opened; },
        current: function(){ return cur ? cur.id : ''; },
        items: function(){ return curItems.slice(); },
        categories: function(){ return CAT_ORDER.slice(); },
        allToolsGroups: allToolsGroups,
        t: t, T: T
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
