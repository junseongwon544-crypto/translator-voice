/* =====================================================================
   v373 🔧 통합 수정 모듈 (modules/v373-fixes.js)
     ① 🗣️ AI 튜터 — 무료 Gemini 키 연결 시 자동 오픈 (isUserGeminiKeyConnected) · 기기 기본 STT(0원) 우선 보장
     ② 비밀리에 피드백 8종
        1. 사용설명서 모달 배경 스크롤 잠금
        2. 번역기 하단 카메라 아이콘 탭 사각 배경 반전 제거 (-webkit-tap-highlight-color · 둥근 :active)
        3. 택시 화면 ← 뒤로가기 버튼 추가
        4. 앱 전역 ← 뒤로가기 버튼 위치·모양 통일
        5. 번역기 하단 5아이콘(고정 📷·🗺️ + 바로가기 3) 구조 확인 · 일관 하단 네비
        6. 커뮤니티 0/3 카운터 즉시 갱신 + 게시판·Q&A·일기(코스공유) 분리
        7. 공항·혼잡도 시트 순서 — 출국장/보안검색 혼잡도 먼저 · 공항 흡연실 맨 뒤
        8. 레스토랑 시트에 「공항 레스토랑」 안내 섹션
     ③ 공항 흡연실 카드 UI — 기준일 2026-12 · 공식 안내 / 여행자 제보(변동 가능) 배지
     ④ (공항 흡연실 데이터 30곳 · 눈 예보 문턱은 modules/jb215-data.js · modules/v361-status-slot.js 직접 수정)
     · index.html 무증가 (v347-gems 의 v373Loader 가 v373-cardthemes.js 다음으로 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  if (typeof window !== 'undefined' && window.jb373) return;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function normLang(v){
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function lang(){
    var l = 'ko';
    try{ l = String((typeof window !== 'undefined' && window.JB_LANG) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    return normLang(l);
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    backAria:{ko:'뒤로', en:'Back', ja:'戻る', zh:'返回', th:'ย้อนกลับ', vi:'Quay lại', es:'Atrás'},
    airRestHead:{ko:'🛫 공항 레스토랑 안내', en:'🛫 Airport restaurants', ja:'🛫 空港レストラン案内', zh:'🛫 机场餐厅指南', th:'🛫 ร้านอาหารในสนามบิน', vi:'🛫 Nhà hàng sân bay', es:'🛫 Restaurantes del aeropuerto'},
    airRestSub:{ko:'출국 전 공항 식당가에서 마지막 한 끼 챙기세요 · 공항마다 운영 시간이 달라요', en:'Grab your last meal at the airport before departure · hours vary by airport', ja:'出発前に空港の飲食店で最後の食事を · 営業時間は空港ごとに異なります', zh:'出发前在机场餐饮区吃最后一餐 · 各机场营业时间不同', th:'กินมื้อสุดท้ายที่ร้านอาหารในสนามบินก่อนออกเดินทาง · เวลาเปิดต่างกันในแต่ละแห่ง', vi:'Dùng bữa cuối tại khu nhà hàng sân bay trước khi bay · giờ mở cửa khác nhau', es:'Aprovecha tu última comida en el aeropuerto antes de salir · los horarios varían'},
    airRestSearch:{ko:'🍽️ 이 공항 식당 지도에서 찾기', en:'🍽️ Find restaurants at this airport on the map', ja:'🍽️ この空港の飲食店を地図で探す', zh:'🍽️ 在地图上查找该机场餐厅', th:'🍽️ ค้นหาร้านอาหารของสนามบินนี้บนแผนที่', vi:'🍽️ Tìm nhà hàng sân bay này trên bản đồ', es:'🍽️ Buscar restaurantes de este aeropuerto en el mapa'},
    asOf:{ko:'기준일 2026-12', en:'As of 2026-12', ja:'基準日 2026-12', zh:'截至 2026-12', th:'ข้อมูล ณ 2026-12', vi:'Cập nhật 2026-12', es:'Actualizado 2026-12'},
    srcOfficial:{ko:'공식 안내', en:'Official', ja:'公式案内', zh:'官方指南', th:'ข้อมูลทางการ', vi:'Chính thức', es:'Oficial'},
    srcUser:{ko:'여행자 제보(변동 가능)', en:'Traveler report (may change)', ja:'旅行者報告（変更の可能性）', zh:'旅行者反馈（可能变动）', th:'รายงานนักเดินทาง (อาจเปลี่ยนแปลง)', vi:'Du khách báo (có thể thay đổi)', es:'Reporte de viajero (puede cambiar)'},
    postToday:{ko:'오늘 {n}/3개 작성 · 하루 3개까지', en:'{n}/3 posted today · up to 3 a day', ja:'今日 {n}/3件投稿 · 1日3件まで', zh:'今日已发 {n}/3 条 · 每天最多 3 条', th:'วันนี้โพสต์แล้ว {n}/3 · วันละไม่เกิน 3', vi:'Hôm nay đã đăng {n}/3 · tối đa 3 bài một ngày', es:'{n}/3 publicadas hoy · hasta 3 al día'}
  };
  function t(k, vars){
    var row = T[k]; var s = row ? L(row) : String(k || '');
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function lsGet(k, d){ try{ var v = localStorage.getItem(k); return v == null ? d : v; }catch(e){ return d; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); return true; }catch(e){ return false; } }
  function toast(msg){
    try{ if(window.jb372 && typeof window.jb372.queueToast === 'function'){ window.jb372.queueToast(msg); return; } }catch(e0){}
    try{ var te = el('toast'); if(te){ te.textContent = String(msg); te.classList.add('on'); return; } }catch(e1){}
  }
  function bridge(){ try{ return window.AndroidBridge || null; }catch(e){ return null; } }

  /* =====================================================================
     ① AI 튜터 — 무료 Gemini 키 연결 시 자동 오픈
     ===================================================================== */
  function isUserGeminiKeyConnected(){
    try{ return !!(String(localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1') || '').trim()); }catch(e){ return false; }
  }
  try{ window.isUserGeminiKeyConnected = isUserGeminiKeyConnected; }catch(eG){}
  function tutorVisible(on){
    var ids = ['v265CallCell', 'v265CallBtn'];
    for(var i = 0; i < ids.length; i++){ var n = el(ids[i]); if(n && n.style) n.style.display = on ? '' : 'none'; }
  }
  var _tutorLast = null;
  function syncTutor(){
    try{
      var on = isUserGeminiKeyConnected();
      if(_tutorLast === on) return on;
      _tutorLast = on;
      try{ window.JB_TUTOR_ENABLED = !!on; }catch(e0){}
      tutorVisible(on);
      return on;
    }catch(e){ return false; }
  }
  /* 기기 기본 STT(0원) 우선 보장 — 본인 Deepgram 키가 없으면 Deepgram 튜터 듣기를 켜지 않는다 */
  function guardTutorStt(){
    try{
      var A = window.AndroidNative || window.AND; if(!A || A.__v373SttGuard) return false;
      A.__v373SttGuard = true;
      if(typeof A.setTutorListen === 'function'){
        var oL = A.setTutorListen;
        A.setTutorListen = function(on, silenceMs){
          try{ if(!(typeof A.hasOwnDeepgramKey === 'function' && A.hasOwnDeepgramKey())) return oL.call(A, false, silenceMs); }catch(e){}
          return oL.apply(A, arguments);
        };
      }
      if(typeof A.setTutorBasic === 'function'){
        var oB = A.setTutorBasic;
        A.setTutorBasic = function(basic){
          try{ if(!(typeof A.hasOwnDeepgramKey === 'function' && A.hasOwnDeepgramKey())) return oB.call(A, true); }catch(e){}
          return oB.apply(A, arguments);
        };
      }
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     ②-1·2·4 CSS — 사용설명서 스크롤 잠금 · 하단 탭 하이라이트 제거 · ← 버튼 통일
     ===================================================================== */
  function injectCss(){
    try{
      if(el('v373FixCss')) return;
      var st = document.createElement('style'); st.id = 'v373FixCss';
      st.textContent =
        /* 1. 사용설명서 모달 열림 중 배경 스크롤 잠금 */
        'html.v373-noscroll,html.v373-noscroll body{overflow:hidden !important;overscroll-behavior:none !important;touch-action:none}' +
        'html.v373-noscroll body{position:relative}' +
        /* 2. 하단 카메라·지도·바로가기 아이콘 탭 사각 반전 제거 + 둥근 :active */
        '#bottomToolsBar .v269qbtn,#bottomToolsBar .v269qico,#v269CamBar .v273camfixed,#v287MapSlot .v287mapfixed,#v269QuickRow .v269qbtn{-webkit-tap-highlight-color:transparent !important;outline:none;-webkit-appearance:none;appearance:none}' +
        '#bottomToolsBar .v269qbtn:focus,#bottomToolsBar .v269qbtn:focus-visible{outline:none;box-shadow:none}' +
        '#bottomToolsBar .v269qbtn .v269qico{border-radius:13px !important;transition:transform .12s ease,background-color .12s ease,filter .12s ease}' +
        '#bottomToolsBar .v269qbtn:active .v269qico{transform:scale(.92);filter:brightness(.92)}' +
        '#bottomToolsBar .v269qbtn:active{background:transparent !important;box-shadow:none !important}' +
        'html[data-theme="dark"] #bottomToolsBar .v269qbtn:active .v269qico{filter:brightness(1.18)}' +
        /* 4. 앱 전역 ← 뒤로가기 버튼 위치·모양 통일 (36px 원형 · 좌측 12px 여백 · 같은 아이콘) */
        '.v373-back,.v363-hbtn#v363AddBack,.v373Back,.v310dBack,#v348MrBack,#v307DetailBack,.v373BackBtn,.v347mheadback{width:36px !important;height:36px !important;min-width:36px !important;min-height:36px !important;padding:0 !important;border-radius:50% !important;display:inline-flex !important;align-items:center !important;justify-content:center !important;font-size:16px !important;font-weight:900 !important;line-height:1 !important;flex:0 0 auto !important;box-sizing:border-box !important}' +
        '.v363-hbtn#v363AddBack{margin-right:2px}' +
        '#taxiHeadBack{margin-right:2px}' +
        '#taxiHead,#v373TaxiHead{position:relative}' +
        '#v373TaxiBack{flex:0 0 auto;width:36px;height:36px;padding:0;border-radius:50%;border:1.5px solid var(--accent);background:var(--bg);color:var(--ink);font-family:inherit;font-size:16px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        /* 7. 공항 흡연실 배지 */
        '.v373smAsOf{display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;border:1px solid rgba(128,128,128,.45);font-size:10px;font-weight:900;opacity:.9;white-space:nowrap}' +
        '.v373smSrc{display:inline-block;margin:2px 0 0;padding:1px 7px;border-radius:999px;font-size:10px;font-weight:900;white-space:nowrap}' +
        '.v373smSrc.off{background:#DCFCE7;color:#166534;border:1px solid #86EFAC}' +
        '.v373smSrc.usr{background:#FEF3C7;color:#92400E;border:1px solid #FCD34D}' +
        'html[data-theme="dark"] .v373smSrc.off{background:#123A22;color:#4ADE80;border-color:#166534}' +
        'html[data-theme="dark"] .v373smSrc.usr{background:#3A2A10;color:#FBBF77;border-color:#92400E}' +
        /* 8. 공항 레스토랑 섹션 */
        '#v373AirRest{margin:12px 0 4px;padding:11px 12px 12px;border-radius:16px;border:1.5px solid rgba(255,212,59,.55);background:rgba(255,212,59,.10)}' +
        'html[data-theme="dark"] #v373AirRest{background:rgba(255,212,59,.08)}' +
        '#v373AirRest b.v373arH{display:block;font-size:12.5px;font-weight:900;margin:0 0 4px}' +
        '#v373AirRest p{margin:0 0 8px;font-size:10.5px;font-weight:700;line-height:1.45;opacity:.82;word-break:keep-all}' +
        '#v373AirRest .v373arChips{display:flex;flex-wrap:wrap;gap:5px}' +
        '#v373AirRest .v373arChips a{display:inline-flex;align-items:center;min-height:32px;padding:4px 10px;border-radius:999px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:11px;font-weight:900;text-decoration:none;white-space:nowrap}' +
        '#v373AirRest .v373arAll{display:block;width:100%;min-height:38px;margin:8px 0 0;border-radius:12px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* 1. 사용설명서 모달 열림 감지 → 배경 스크롤 잠금 */
  var LOCK_IDS = ['helpModal', 'v271TrManual', 'v271AsstManual'];
  function isVisible(n){
    try{ if(!n || n.hidden) return false; var cs = getComputedStyle(n); return !(cs.display === 'none' || cs.visibility === 'hidden'); }catch(e){ return false; }
  }
  function anyHelpOpen(){
    for(var i = 0; i < LOCK_IDS.length; i++){ if(isVisible(el(LOCK_IDS[i]))) return true; }
    return false;
  }
  function syncScrollLock(){
    try{
      var open = anyHelpOpen();
      var root = document.documentElement;
      if(!root) return;
      var has = root.classList.contains('v373-noscroll');
      if(open && !has) root.classList.add('v373-noscroll');
      else if(!open && has) root.classList.remove('v373-noscroll');
    }catch(e){}
  }
  function guardTouch(){
    try{
      if(document.__v373TouchGuard) return;
      document.__v373TouchGuard = true;
      document.addEventListener('touchmove', function(ev){
        try{
          if(!anyHelpOpen()) return;
          var tgt = ev && ev.target;
          /* 모달 안쪽(.mbox·v271Card) 스크롤은 허용, 바깥 배경 드래그는 차단 */
          var inside = tgt && tgt.closest ? tgt.closest('#helpModal .mbox, #v271TrCard, #v271AsstCard') : null;
          if(!inside && ev.cancelable) ev.preventDefault();
        }catch(e0){}
      }, { passive:false, capture:true });
      document.addEventListener('wheel', function(ev){
        try{
          if(!anyHelpOpen()) return;
          var tgt = ev && ev.target;
          var inside = tgt && tgt.closest ? tgt.closest('#helpModal .mbox, #v271TrCard, #v271AsstCard') : null;
          if(!inside && ev.cancelable) ev.preventDefault();
        }catch(e1){}
      }, { passive:false, capture:true });
    }catch(e){}
  }

  /* 3. 택시 화면 ← 뒤로가기 버튼 */
  function ensureTaxiBack(){
    try{
      var head = el('taxiHead'); if(!head) return false;
      if(el('v373TaxiBack')) return true;
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v373TaxiBack';
      b.setAttribute('aria-label', t('backAria')); b.title = t('backAria');
      b.textContent = '←';
      b.addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        try{ var cb = el('taxiCloseTop') || el('taxiCloseBtn'); if(cb){ cb.click(); return; } }catch(e1){}
        try{ if(typeof window.taxiClose === 'function') window.taxiClose(); }catch(e2){}
      }, false);
      head.insertBefore(b, head.firstChild);
      return true;
    }catch(e){ return false; }
  }

  /* 4. 전역 ← 버튼 통일 — 알려진 뒤로가기 버튼에 공통 클래스 부착 + 모양 보정 */
  var BACK_SELECTORS = ['#v363AddBack', '#v307DetailBack', '#v310DealsBack', '#v310CommSetBack', '#v348MrBack', '#v373TaxiBack', '#v373TmBack', '#v373OcrBack', '#v373WdBack', '#v373PickBack', '#v373ThemeModal .v373Back', '#v373OcrModal .v373Back'];
  function unifyBackButtons(){
    try{
      for(var i = 0; i < BACK_SELECTORS.length; i++){
        var bs = document.querySelectorAll(BACK_SELECTORS[i]);
        for(var j = 0; j < bs.length; j++){ try{ bs[j].classList.add('v373-back'); if(!bs[j].getAttribute('aria-label')) bs[j].setAttribute('aria-label', t('backAria')); }catch(e0){} }
      }
    }catch(e){}
  }

  /* 8. 레스토랑 시트 — 공항 레스토랑 안내 섹션 */
  var AIR_REST = [['ICN', 'Incheon Airport'], ['BKK', 'Suvarnabhumi Airport'], ['NRT', 'Narita Airport'], ['KIX', 'Kansai Airport'], ['SIN', 'Changi Airport'], ['HKG', 'Hong Kong Airport'], ['TPE', 'Taoyuan Airport'], ['DPS', 'Ngurah Rai Airport']];
  function ensureAirRestSection(){
    try{
      if(!window.jb347Sheet || typeof window.jb347Sheet.current !== 'function' || typeof window.jb347Sheet.isOpen !== 'function') return false;
      if(!window.jb347Sheet.isOpen()) return false;
      if(window.jb347Sheet.current() !== 'v205RestFolder') { var old = el('v373AirRest'); if(old && old.parentNode) old.parentNode.removeChild(old); return false; }
      var body = el('v347SheetBody'); if(!body) return false;
      if(el('v373AirRest')) return true;
      var d = document.createElement('section'); d.id = 'v373AirRest'; d.setAttribute('data-v373-airrest', '1');
      var chips = '';
      for(var i = 0; i < AIR_REST.length; i++){
        var u = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(AIR_REST[i][1] + ' restaurants');
        chips += '<a href="' + esc(u) + '" target="_blank" rel="noopener" data-v373-airrest-link="' + esc(AIR_REST[i][0]) + '">🍽️ ' + esc(AIR_REST[i][0]) + '</a>';
      }
      d.innerHTML = '<b class="v373arH">' + esc(t('airRestHead')) + '</b><p>' + esc(t('airRestSub')) + '</p><div class="v373arChips">' + chips + '</div>' +
        '<button type="button" class="v373arAll" id="v373AirRestAll">' + esc(t('airRestSearch')) + '</button>';
      body.appendChild(d);
      var all = el('v373AirRestAll');
      if(all) all.addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        var u2 = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent('airport restaurants');
        try{ if(window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function' && window.AndroidNative.openExternalUrl(u2)) return; }catch(e1){}
        try{ window.open(u2, '_blank'); }catch(e2){}
      }, false);
      return true;
    }catch(e){ return false; }
  }

  /* 7. 공항·혼잡도 시트 순서 — 출국장/보안검색 혼잡도 먼저 · 흡연실 맨 뒤 */
  function openAirportCongestion(){
    try{ if(window.jb347Sheet && window.jb347Sheet.close) window.jb347Sheet.close(); }catch(e1){}
    try{ if(window.jbTravelHub && typeof window.jbTravelHub.apOpenModal === 'function'){ window.jbTravelHub.apOpenModal(''); return true; } }catch(e2){}
    try{ if(typeof window.v234RunTool === 'function'){ window.v234RunTool('airport'); return true; } }catch(e3){}
    try{ var t0 = el('v210DepModeBtn'); if(t0){ t0.click(); return true; } }catch(e4){}
    return false;
  }
  function patchAirSheetOrder(){
    try{
      if(window.__v373SheetOrder || typeof window.jb356SheetItems !== 'function') return false;
      window.__v373SheetOrder = true;
      try{
        if(window.jb215 && typeof window.jb215.run === 'function' && !window.jb215.run.__v373){
          var orun = window.jb215.run;
          var wrun = function(id){ if(String(id) === 'airport') return openAirportCongestion(); return orun.apply(this, arguments); };
          wrun.__v373 = true;
          window.jb215.run = wrun;
        }
      }catch(eR){}
      var orig = window.jb356SheetItems;
      window.jb356SheetItems = function(defId){
        var out = orig.apply(this, arguments);
        if(defId === 'v210AirFolder' && out && out.length){
          try{
            var airportItem = null;
            for(var i = 0; i < out.length; i++){ if(out[i] && out[i].id === 'airport') airportItem = out[i]; }
            if(!airportItem){
              var lab = ''; try{ if(window.jb215 && typeof window.jb215.t === 'function') lab = String(window.jb215.t('q_airport') || '공항 혼잡도'); }catch(e0){}
              lab = String(lab || '공항 혼잡도').replace(/^[^\w가-힣]+/, '').trim() || '공항 혼잡도';
              airportItem = {
                id: 'airport', ico: '🛫', lab: lab,
                run: function(){ return openAirportCongestion(); }
              };
            }
            var rest = [];
            for(var j = 0; j < out.length; j++){ if(out[j] && out[j].id === 'airport') continue; if(out[j] && out[j].id === 'smoke') continue; rest.push(out[j]); }
            var smoke = null;
            for(var k = 0; k < out.length; k++){ if(out[k] && out[k].id === 'smoke') smoke = out[k]; }
            var res = [airportItem].concat(rest);
            if(smoke) res.push(smoke);
            return res;
          }catch(e){ return out; }
        }
        return out;
      };
      /* 부채꼴 정의(V215_FANS) 순서도 동일하게 정리 */
      try{
        var fans = (window.jb215 && window.jb215.fans) || null;
        if(fans && fans.length){
          for(var f = 0; f < fans.length; f++){
            if(fans[f] && fans[f].id === 'v210AirFolder' && fans[f].items){
              var it = fans[f].items; var sm = null; var rest2 = [];
              for(var q = 0; q < it.length; q++){ if(it[q] && it[q].id === 'smoke'){ sm = it[q]; continue; } rest2.push(it[q]); }
              if(sm) rest2.push(sm);
              fans[f].items = rest2;
            }
          }
        }
      }catch(e5){}
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     ②-6 커뮤니티 0/3 카운터 — 즉시 갱신 + 게시판·Q&A·일기 분리
     ===================================================================== */
  var LS_POSTLOG = 'jb373_postlog_v1';
  function todayKey(){ try{ var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }catch(e){ return ''; } }
  function postlogLoad(){
    try{ var o = JSON.parse(lsGet(LS_POSTLOG, 'null')); if(o && o.date === todayKey() && o.counts && typeof o.counts === 'object') return o; }catch(e){}
    return { date: todayKey(), counts: { board:0, qa:0, diary:0 } };
  }
  function notePost(kind, at){
    try{
      if(kind !== 'board' && kind !== 'qa' && kind !== 'diary') return;
      var dk = todayKey();
      var when = Number(at) || Date.now();
      try{ var dd = new Date(when); var wk = dd.getFullYear() + '-' + ('0' + (dd.getMonth() + 1)).slice(-2) + '-' + ('0' + dd.getDate()).slice(-2); if(wk !== dk) return; }catch(e0){}
      var o = postlogLoad();
      o.counts[kind] = Math.min(3, (Number(o.counts[kind]) || 0) + 1);
      lsSet(LS_POSTLOG, JSON.stringify(o));
      paintDailyCounters(true);
    }catch(e){}
  }
  try{ window.jb373NotePost = notePost; }catch(eN){}
  var LS_COMM_LOCAL = 'jb276_comm_local_v1';
  function localTodayCount(kind){
    try{
      var o = JSON.parse(lsGet(LS_COMM_LOCAL, 'null')); if(!o || !Array.isArray(o[kind])) return 0;
      var dk = todayKey(); var n = 0;
      for(var i = 0; i < o[kind].length; i++){
        var it = o[kind][i]; if(!it) continue;
        /* v276SeedAdd 시드 글은 'at' 이 없거나 아주 오래 전 — 오늘 날짜인 것만 센다 */
        var at = Number(it.at) || 0; if(!at) continue;
        var d = new Date(at); var k = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
        if(k === dk) n++;
      }
      return Math.min(3, n);
    }catch(e){ return 0; }
  }
  function countFor(kind){
    var o = postlogLoad();
    var a = localTodayCount(kind), b = Math.min(3, Number(o.counts[kind]) || 0);
    return Math.min(3, Math.max(a, b));
  }
  var DAILY_EL = { board:'v276BoardDaily', qa:'v276QaDaily', diary:'v276DiaryDaily' };
  function paintDailyCounters(force){
    try{
      for(var kind in DAILY_EL){
        if(!Object.prototype.hasOwnProperty.call(DAILY_EL, kind)) continue;
        var n = el(DAILY_EL[kind]); if(!n) continue;
        var want = t('postToday', { n: countFor(kind) });
        if(force || n.textContent !== want){ n.textContent = want; }
        n.setAttribute('data-v373-kind', kind);
        n.setAttribute('data-v373-n', String(countFor(kind)));
      }
    }catch(e){}
  }
  function hookDailyObserver(){
    try{
      if(typeof MutationObserver === 'undefined' || document.__v373DailyObs) return;
      document.__v373DailyObs = true;
      var obs = new MutationObserver(function(){ paintDailyCounters(false); });
      for(var kind in DAILY_EL){
        if(!Object.prototype.hasOwnProperty.call(DAILY_EL, kind)) continue;
        var n = el(DAILY_EL[kind]); if(n) obs.observe(n, { childList:true, characterData:true, subtree:true });
      }
    }catch(e){}
  }
  /* 로컬 글 목록이 바뀌면(작성 직후) 바로 갱신 — localStorage setItem 감시 */
  function hookLocalPostStore(){
    try{
      if(document.__v373LocalHook) return;
      document.__v373LocalHook = true;
      var orig = Storage.prototype.setItem;
      if(orig.__v373wrap) return;
      Storage.prototype.setItem = function(k, v){
        var r = orig.apply(this, arguments);
        try{ if(k === LS_COMM_LOCAL) setTimeout(function(){ paintDailyCounters(true); }, 0); }catch(e0){}
        return r;
      };
      orig.__v373wrap = true;
    }catch(e){}
  }

  /* =====================================================================
     ③ 공항 흡연실 카드 UI — 기준일 2026-12 · 공식 안내 / 여행자 제보 배지
     ===================================================================== */
  var lastSmokeSig = '';
  function decorateSmoke(){
    try{
      var cur = ''; try{ cur = (window.jb215 && typeof window.jb215.toolCur === 'function') ? String(window.jb215.toolCur() || '') : ''; }catch(e0){}
      if(cur !== 'smoke') return false;
      var sc = el('v215ToolScroll'); if(!sc) return false;
      var accs = sc.querySelectorAll('details.v215acc'); if(!accs || !accs.length) return false;
      var arr = window.V215_AIRPORTS || [];
      if(lastSmokeSig === String(arr.length) + ':' + accs.length) return true;
      lastSmokeSig = String(arr.length) + ':' + accs.length;
      var asOfLab = t('asOf'), offLab = t('srcOfficial'), usrLab = t('srcUser');
      for(var i = 0; i < accs.length; i++){
        var acc = accs[i];
        var a = arr[i] || null;
        if(!a) continue;
        var sum = acc.querySelector('summary');
        if(sum && !sum.querySelector('.v373smAsOf')){
          var sp = document.createElement('span'); sp.className = 'v373smAsOf'; sp.textContent = asOfLab;
          var arrow = sum.querySelector('.v215accarrow');
          if(arrow && arrow.parentNode === sum) sum.insertBefore(sp, arrow); else sum.appendChild(sp);
        }
        var body = acc.querySelector('.v215accbody'); if(!body) continue;
        var rows = body.querySelectorAll('.v215row');
        var spots = a.spots || [];
        for(var j = 0; j < rows.length && j < spots.length; j++){
          var row = rows[j]; if(row.querySelector('.v373smSrc')) continue;
          var s = spots[j] || {};
          var isUser = (s.src === 'user');
          var bd = document.createElement('span');
          bd.className = 'v373smSrc ' + (isUser ? 'usr' : 'off');
          bd.setAttribute('data-v373-src', isUser ? 'user' : 'official');
          bd.textContent = isUser ? usrLab : offLab;
          row.appendChild(bd);
        }
      }
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     ②-5 하단 5아이콘 상태 점검 (변경 근거용)
     ===================================================================== */
  function bottomBarInfo(){
    try{
      var bar = el('bottomToolsBar'); if(!bar) return null;
      var btns = bar.querySelectorAll('.v269qbtn');
      var vis = 0;
      for(var i = 0; i < btns.length; i++){ var r = btns[i].getBoundingClientRect(); if(r.width > 0 && r.height > 0) vis++; }
      var cs = getComputedStyle(bar);
      return { total: btns.length, visible: vis, display: cs.display, hidden: bar.classList.contains('v274barhidden') };
    }catch(e){ return null; }
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function tick(){
    try{ syncTutor(); }catch(e0){}
    try{ guardTutorStt(); }catch(e1){}
    try{ syncScrollLock(); }catch(e2){}
    try{ ensureTaxiBack(); }catch(e3){}
    try{ unifyBackButtons(); }catch(e4){}
    try{ ensureAirRestSection(); }catch(e5){}
    try{ paintDailyCounters(false); }catch(e6){}
    try{ decorateSmoke(); }catch(e7){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ patchAirSheetOrder(); }catch(e1){}
    try{ guardTouch(); }catch(e2){}
    try{ hookDailyObserver(); }catch(e3){}
    try{ hookLocalPostStore(); }catch(e4){}
    try{ syncTutor(); }catch(e5){}
    try{ guardTutorStt(); }catch(e6){}
    try{ setTimeout(tick, 80); setTimeout(tick, 400); setTimeout(tick, 1200); setTimeout(tick, 2400); }catch(e7){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v373')) return; }catch(eP){} tick(); }, 600); }catch(e8){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb373 = {
        version: VERSION, T: T, t: t,
        isUserGeminiKeyConnected: isUserGeminiKeyConnected, syncTutor: syncTutor,
        syncScrollLock: syncScrollLock, anyHelpOpen: anyHelpOpen,
        ensureTaxiBack: ensureTaxiBack, unifyBackButtons: unifyBackButtons,
        paintDailyCounters: paintDailyCounters, notePost: notePost, countFor: countFor,
        ensureAirRestSection: ensureAirRestSection, patchAirSheetOrder: patchAirSheetOrder,
        decorateSmoke: decorateSmoke, bottomBarInfo: bottomBarInfo,
        keys: { postlog: LS_POSTLOG, commLocal: LS_COMM_LOCAL }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
