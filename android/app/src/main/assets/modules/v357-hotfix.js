/* =====================================================================
   v357 🩹 핫픽스 (modules/v357-hotfix.js) — June bee 1.0.159 / 359
     ② 비서 홈 기본 9개 3×3 복귀 — 🌤️ 날씨를 홈에서 빼고 여행 비서 헤더
        (💎 Pro · ⚙️ 설정 오른쪽 편)의 작은 🌤️ 아이콘 버튼(#v357WxBtn)으로 이동.
        탭하면 기존과 같이 오늘 날씨 모달(#weatherModal)을 연다.
     ④ 🤖 AI 대화 엣지 탭(#swipeHintLeft) 모서리 — 오른쪽에 붙으므로 14px 0 0 14px
     ⑤ AI 대화 탭 아이콘 — 🤖 이모지 → 3D 청록 말풍선 + 반짝이 PNG(ai-chat-3d.png)
     ⑥ 엣지 탭 세로 순서 — 커뮤니티·비서 위(44%) · AI 대화 아래(66%)
     ⑦ 엣지 탭 3종 폭 28px · 아이콘 13px · 세로 라벨 8.5px
     ③ 📔 여행 일기 3D 책자 PNG 크기(구슬 안 64%) — v356-community 의 img 와 함께
     ⑩ 번역기 맨 아래 바로가기 5칸(#bottomToolsBar .v269qico) — 원형 → 둥근 사각형(25%)
     ⑬ 바텀시트 골드 「본 기능 열기」(#v347SheetTopAct)를 topAction 이 있는 모든 시트에서
        일반 카드와 같은 크기의 첫 번째 그리드 칸(고급 골드 카드)으로 옮긴다
        (레스토랑·출국 준비·공항·대중교통·여행 일기·날씨) · 다른 시트/전체 도구는 그대로
   ※ ①(라벨 깜빡임)·③(아이콘 교체)·⑨(단체방 알림창)·⑫(배지)는 각 모듈에서 처리
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 372;
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v357Css')) return;
      var st = document.createElement('style'); st.id = 'v357Css';
      st.textContent =
        /* ---------- ② 🌤️ 날씨 — 홈에서 숨김 + 여행 비서 헤더 작은 아이콘 ---------- */
        '#v214IconGrid #aiTripRow3.v210fork > #v210HubBtn.v352wxcell{display:none !important}' +
        '#v357WxBtn{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;min-width:32px;max-width:32px;padding:0;margin:0;box-sizing:border-box;border-radius:11px;border:1.5px solid #2563eb;background:rgba(37,99,235,.10);color:#1d4ed8;font-family:inherit;font-size:16px;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation}' +
        '#v357WxBtn:active{transform:scale(.94)}' +
        'html[data-theme="dark"] #v357WxBtn{border-color:rgba(96,165,250,.62);background:rgba(37,99,235,.26);color:#dbeafe}' +
        '@media (max-width:360px){#aiModal .aihead{gap:4px}#v357WxBtn{width:30px;height:30px;min-width:30px;max-width:30px;font-size:15px}}' +
        /* ---------- ④⑤⑥⑦⑮ 엣지 탭 3종 — 28px 슬림 · 한 기준 높이(300px) 위(커뮤니티·비서) / 아래(AI 대화 392px) ----------
           주황 번역 카드(#outBubble · 390px 에서 top≈463)와 겹치지 않도록 화면 위쪽 기준 px 로 잡는다 ---------- */
        '#v291TrCommTab,#swipeHintRight,#v283CommTab,#v291CommTrTab,#v344AiLeftTab,#swipeHintLeft{' +
          'width:28px !important;min-width:28px !important;max-width:28px !important;' +
          'height:86px !important;min-height:86px !important;max-height:86px !important;' +
          'top:300px !important;bottom:auto !important;padding:8px 0 !important;gap:3px !important;' +
          'border-width:1.5px !important;border-style:solid !important}' +
        '#swipeHintLeft{top:392px !important}' +
        'html.jbAsstMode #v291TrCommTab,html.jbAsstMode #v344AiLeftTab,html.jbAsstMode #swipeHintRight,html.jbAsstMode #v283CommTab{top:74% !important}' +
        /* ④ 모서리: 왼쪽에 붙는 탭은 오른쪽이 둥글게, 오른쪽에 붙는 탭은 왼쪽이 둥글게 */
        '#v291TrCommTab,#v344AiLeftTab,.v283commtab.left{border-radius:0 14px 14px 0 !important}' +
        '#swipeHintRight,#v283CommTab,#v291CommTrTab,#swipeHintLeft{border-radius:14px 0 0 14px !important}' +
        '#swipeHintLeft{border-right:0 !important;border-left:1.5px solid !important}' +
        '#swipeHintRight{border-left:0 !important;border-right:1.5px solid !important}' +
        /* ⑤ AI 대화 탭 아이콘 = 3D 청록 말풍선 + 반짝이 PNG */
        '#swipeHintLeft .shcircle::before{content:"" !important;display:block !important;width:22px !important;height:19px !important;font-size:0 !important;line-height:0 !important;background:url("ai-chat-3d.png") center/contain no-repeat !important}' +
        /* ⑦ 아이콘 15 → 13px · 세로 라벨 9.5 → 8.5px */
        '.v283commtabIco{font-size:13px !important;line-height:1 !important}' +
        '#swipeHintRight::before{font-size:13px !important}' +
        '#swipeHintLeft .shlabel,#swipeHintRight .v178alabel,.v283commtabLab{font-size:8.5px !important;letter-spacing:0 !important;line-height:1.05 !important}' +
        '.v283commtab,#swipeHintRight,#swipeHintLeft{padding-left:0 !important;padding-right:0 !important}' +
        /* ---------- ③ 📔 여행 일기 3D 책자 PNG ---------- */
        '.v356diaryIco img{width:64%;height:auto;max-height:68%;display:block;object-fit:contain;pointer-events:none;-webkit-user-drag:none}' +
        /* ---------- ⑩ 번역기 맨 아래 바로가기 5칸 — 둥근 사각형(앱 아이콘 비율 ≈ 25%) ---------- */
        '#bottomToolsBar .v269qbtn .v269qico,#bottomToolsBar .v269qico[class*="v273i-"],#v269QuickRow .v269qico{border-radius:13px !important}' +
        '.v269ptile .v269qico,.v269ptile .v269qico[class*="v273i-"]{border-radius:10px !important}' +
        '@media (max-width:330px){#bottomToolsBar .v269qbtn .v269qico,#bottomToolsBar .v269qico[class*="v273i-"]{border-radius:11px !important}}' +
        /* ---------- ⑬ 출국 준비 시트 — 골드 「여행 전 필수 등록 열기」를 첫 번째 3열 카드로 ---------- */
        '#v347SheetTopAct.v357prepCard{position:relative !important;top:auto !important;z-index:auto !important;display:flex !important;flex-direction:column !important;align-items:center !important;justify-content:center !important;gap:6px !important;width:auto !important;min-height:78px !important;margin:0 !important;padding:10px 6px !important;box-sizing:border-box !important;border-radius:16px !important;border:1.5px solid #d97706 !important;background:linear-gradient(140deg,#fffbe6 0%,#ffec99 26%,#ffd43b 54%,#f7b500 80%,#e09a00 100%) !important;color:#3a2600 !important;box-shadow:0 6px 16px rgba(217,119,6,.40),inset 0 1px 0 rgba(255,255,255,.9),inset 0 -8px 14px rgba(124,45,18,.18) !important;overflow:hidden !important;-webkit-tap-highlight-color:transparent}' +
        '#v347SheetTopAct.v357prepCard::after{content:"";position:absolute;left:-34%;top:-60%;width:80%;height:150%;transform:rotate(24deg);background:linear-gradient(100deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0));pointer-events:none}' +
        '#v347SheetTopAct.v357prepCard:active{transform:scale(.96) !important;filter:brightness(.97)}' +
        '#v347SheetTopAct.v357prepCard .v357prepIco{position:relative;z-index:1;font-size:26px;line-height:1;filter:drop-shadow(0 2px 2px rgba(120,53,15,.35))}' +
        '#v347SheetTopAct.v357prepCard .v347qlab{position:relative;z-index:1;display:block;max-width:100%;padding:0 1px;font-size:12.5px;font-weight:900;line-height:1.22;text-align:center;word-break:keep-all;overflow-wrap:anywhere;color:#3a2600;text-shadow:0 1px 0 rgba(255,255,255,.55)}' +
        /* v365 (#25): 다크도 밝은 골드 배경 + 다크 브라운(#3a2600) 글로 대비 확보 */
        'html[data-theme="dark"] #v347SheetTopAct.v357prepCard{border-color:#fcd34d !important;background:linear-gradient(140deg,#fffbe6 0%,#ffec99 26%,#ffd43b 54%,#f7b500 80%,#e09a00 100%) !important;color:#3a2600 !important;box-shadow:0 6px 16px rgba(245,158,11,.36),inset 0 1px 0 rgba(255,255,255,.7),inset 0 -8px 14px rgba(124,45,18,.16) !important}' +
        'html[data-theme="dark"] #v347SheetTopAct.v357prepCard .v347qlab{color:#3a2600;text-shadow:0 1px 0 rgba(255,255,255,.55)}' +
        'html[data-theme="dark"] #v347SheetTopAct.v357prepCard::after{background:linear-gradient(100deg,rgba(255,255,255,0),rgba(255,255,255,.30),rgba(255,255,255,0))}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- ② 헤더의 작은 🌤️ 날씨 버튼 ---------- */
  function wxLabel(){
    try{
      if(window.jb347Sheet && typeof window.jb347Sheet.t === 'function'){
        var s = window.jb347Sheet.t('wxAria');
        if(s) return String(s);
      }
    }catch(e){}
    return '🌤️ 오늘 날씨 열기';
  }
  function openWx(){
    try{
      if(window.jb347Sheet && typeof window.jb347Sheet.openWeatherMain === 'function'){
        window.jb347Sheet.openWeatherMain();
        return true;
      }
    }catch(e0){}
    try{ var hb = el('hubWeatherBtn'); if(hb && hb.click){ hb.click(); return true; } }catch(e1){}
    return false;
  }
  function ensureWxBtn(){
    try{
      var head = qs('#aiModal .aihead'); if(!head) return null;
      var b = el('v357WxBtn');
      if(!b){
        b = document.createElement('button');
        b.type = 'button'; b.id = 'v357WxBtn'; b.className = 'v357wxbtn';
        b.textContent = '🌤️';
        b.addEventListener('click', function(ev){
          try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
          try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
          openWx();
        });
        var pro = el('v240AiProLink');
        if(pro && pro.parentNode === head) head.insertBefore(b, pro); else head.appendChild(b);
      }
      var lab = wxLabel();
      if(b.title !== lab) b.title = lab;
      if(b.getAttribute('aria-label') !== lab) b.setAttribute('aria-label', lab);
      return b;
    }catch(e){ return null; }
  }

  /* ---------- ⑬ topAction이 있는 모든 바텀시트 — 골드 열기 버튼을 그리드 첫 카드로 ---------- */
  var TOP_LEAD = /^(?:[\uD83C-\uD83E][\uDC00-\uDFFF]|\u2600-\u27BF|\u2B00-\u2BFF|\uFE0F|\u200D|\s)+/;
  var TOP_ICONS = { openMenu:'🍽️', openPrep:'📋', openAirport:'🛫', openTransit:'🚇', openDiary:'📸', openWeather:'🌤️' };
  var prepMo = null;
  function watchSheet(){
    try{
      if(prepMo || typeof MutationObserver !== 'function') return;
      var body = el('v347SheetBody'); if(!body) return;
      prepMo = new MutationObserver(function(){ try{ decoratePrepSheet(); }catch(e0){} });
      prepMo.observe(body, { childList:true });
    }catch(e){}
  }
  function escHtml(x){ return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function decoratePrepSheet(){
    try{
      var top = el('v347SheetTopAct'), grid = el('v347SheetGrid');
      if(!top || !grid) return;
      var labelK = top.getAttribute('data-v347-top-label') || '';
      var lab = '';
      try{ lab = labelK && window.jb347Sheet && window.jb347Sheet.t ? String(window.jb347Sheet.t(labelK) || '') : ''; }catch(e0){}
      if(!lab) lab = (top.textContent || '').trim();
      lab = lab.replace(TOP_LEAD, '').trim();
      var ico = TOP_ICONS[labelK] || '✨';
      var sig = labelK + '|' + lab;
      if(top.getAttribute('data-v357-topcard') !== sig || !top.classList.contains('v357prepCard')){
        try{ top.classList.add('v347qcard', 'v357prepCard'); }catch(e1){}
        top.setAttribute('data-v357-topcard', sig);
        top.setAttribute('aria-label', lab);
        top.title = lab;
        top.innerHTML = '<span class="v347qico v357prepIco" aria-hidden="true">' + ico + '</span><span class="v347qlab">' + escHtml(lab) + '</span>';
      }
      if(top.parentNode !== grid || grid.firstChild !== top){
        try{ grid.insertBefore(top, grid.firstChild); }catch(e2){}
      }
      /* 카드 수(열기 카드 포함)에 맞춰 열 수 — 4장(3장 제외)이면 2열, 나머지는 3열 */
      var total = grid.querySelectorAll ? grid.querySelectorAll('.v347qcard').length : 0;
      var cols = (total && total <= 4 && total !== 3) ? 2 : 3;
      if(grid.getAttribute('data-cols') !== String(cols)) grid.setAttribute('data-cols', String(cols));
    }catch(e){}
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureWxBtn(); }catch(e1){}
    try{ watchSheet(); decoratePrepSheet(); }catch(e1b){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v357Hotfix')) return; }catch(eP){}
        try{ ensureWxBtn(); }catch(e2){}
        try{ watchSheet(); decoratePrepSheet(); }catch(e2b){}
      }, 500);
    }catch(e3){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(function(){ try{ ensureWxBtn(); }catch(e){} }, 420); }catch(e0){}
      }, true);
    }catch(e4){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb357 = {
        version: VERSION, injectCss: injectCss, ensureWxBtn: ensureWxBtn, openWx: openWx, wxLabel: wxLabel,
        decoratePrepSheet: decoratePrepSheet, decorateTopAct: decoratePrepSheet
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
