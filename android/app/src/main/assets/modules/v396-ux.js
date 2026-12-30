/* =====================================================================
   v396 June bee (1.0.196 / 396) — P0·UX·78~80번 공통 UI 보강
   ---------------------------------------------------------------------
   · ④ HoneyWay 상단 카테고리 탭 스크롤 동기화 (scrollIntoView center · 끝 '기타' 탭까지 노출)
   · ⑥ 오너 홈 플로팅 2버튼 · [예약 현황] 지점 칩 · 대화방 지점 배지 · 4단 폼면책 · 글씨 크기 3단계 CSS
   · ⑦ 오너 3탭 번호/순서 360px 맞춤 · 운영팀 문의 시트 CSS
   · 78번 소개글 사진 썸네일 스트립 · R2 사진 진행률 · 79번 4단 직접 기입 폼 + 면책 문구
   · 80번 글자 크기 3단계 토글 (보통 md / 크게 lg / 아주 크게 xl · html[data-font-scale] + localStorage)
   · 81번 시스템 안내 배지·대화방 배지 CSS
   · 88번 유저 상세 introBlocks 사진 가운데 정렬(명시적 left/right 만 예외)
   · index.html 무증가 — v347-gems v396-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb396Ux) return;
  var VERSION = 396;
  var LS_FONT = 'jb396_font_scale_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function toast(m) { try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { } try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { } try { if (typeof window.toast === 'function') window.toast(m); } catch (e2) { } }

  /* =====================================================================
     CSS — 새 UI 요소 · 글자 크기 3단계
     ===================================================================== */
  function fontScaleCss() {
    var s = '';
    function pair(sel, md, lg, xl) {
      s += 'html[data-font-scale="lg"] ' + sel + '{font-size:' + lg + 'px!important}' +
           'html[data-font-scale="xl"] ' + sel + '{font-size:' + xl + 'px!important}';
    }
    /* ① HoneyWay 홈 */
    pair('.v392HomeTitle', 22, 24, 26);
    pair('.v392HomeHead small', 12.5, 14, 15);
    pair('.v386SearchInput', 14, 15.5, 17);
    pair('.v386TopBtn span', 12, 13.5, 15);
    pair('.v386CatTab', 14.5, 16, 17.5);
    pair('.v386SortTab', 13.5, 15, 16.5);
    pair('.v386RecentHead b', 15, 17, 19);
    pair('.v386RecentName', 12.5, 13.5, 15);
    pair('.v386CardName', 15, 17, 18.5);
    pair('.v386CardRate', 12.5, 14, 15);
    pair('.v386CardPrice b', 15, 17, 19);
    pair('.v386CardPrice small', 12, 13.5, 15);
    pair('.v393CardCat', 12, 13.5, 15);
    pair('.v386CityBadge', 12, 13, 14.5);
    pair('.v396OwnerFabBtn', 14.5, 16, 17.5);
    pair('.v396SecTab', 13.5, 15, 16.5);
    /* ② 가게 상세 · 예약 */
    pair('.v386DTitle', 21, 23.5, 25.5);
    pair('.v386RatingRow', 14, 16, 17.5);
    pair('.v386Tag', 12, 13.5, 15);
    pair('.v386LocRow', 13.5, 15.5, 17);
    pair('.v386LocRow em', 12.5, 14, 15.5);
    pair('.v386OneLine', 14.5, 16.5, 18.5);
    pair('.v386CardTxt b', 14.5, 16, 17.5);
    pair('.v386CardTxt small', 12.5, 14, 15.5);
    pair('.v386CardGo', 12.5, 14, 15.5);
    pair('.v388AdTitle', 17, 19, 21);
    pair('.v388AdDesc', 12.5, 14, 15.5);
    pair('.v388AdCta', 14, 16, 17);
    pair('.v386SegTab', 15, 16.5, 18);
    pair('.v386SecTtl b', 18, 20, 22);
    pair('.v386SecTtl span', 12, 13.5, 15);
    pair('.v386DateChip', 13.5, 15, 16.5);
    pair('.v386OptCard b', 15.5, 17, 18.5);
    pair('.v386OptCard small', 12.5, 14, 15.5);
    pair('.v386OptCard em', 12, 13.5, 15);
    pair('.v386OptSec', 12, 13, 14);
    pair('.v386OptName b', 16.5, 18, 20);
    pair('.v386OptName span', 14, 16, 17.5);
    pair('.v386OptDesc', 13.5, 15.5, 17);
    pair('.v386Incl li', 13.5, 15.5, 17);
    pair('.v386Excl li', 13.5, 15.5, 17);
    pair('.v385FairLine', 13, 14.5, 16);
    pair('.v386AccHead', 15, 17, 19);
    pair('.v386AccLine', 13.5, 15.5, 17.5);
    pair('.v386GuideRow', 13.5, 15.5, 17);
    pair('.v386GuideRow span', 12.5, 14, 15.5);
    pair('.v386RevEmpty', 14, 15.5, 17);
    pair('.v386RevItem p', 14, 15.5, 17);
    pair('.v386BlogWrap .v385BlkOut', 15.5, 17.5, 19.5);
    pair('.v386BlkQuote', 15.5, 17.5, 19.5);
    pair('.v386CtaPrice b', 18, 20, 22);
    pair('.v386CtaPrice small', 12, 13.5, 15);
    pair('.v386CtaChat', 14.5, 16, 17.5);
    pair('.v386CtaBook', 15.5, 17, 19);
    pair('.v386SheetNote', 13, 14.5, 16);
    /* ③ 오너 모드 · 공통 */
    pair('.v381Sub', 13.5, 15, 16.5);
    pair('.v381Fld span', 12.5, 14, 15.5);
    pair('.v381Fld input', 15, 16.5, 18);
    pair('.v381Fld textarea', 15, 16.5, 18);
    pair('.v381Input', 15, 16.5, 18);
    pair('.v381BtnPri', 15.5, 17, 18.5);
    pair('.v381BtnPri.sm', 14, 15.5, 17);
    pair('.v381BtnSm', 14, 15.5, 17);
    pair('.v381BtnXs', 12.5, 14, 15.5);
    pair('.v381Note', 13.5, 15, 16.5);
    pair('.v381BkNote', 13, 14.5, 16);
    pair('.v381OwnerCard small', 12.5, 14, 15.5);
    pair('.v381ShopTop b', 16, 18, 20);
    pair('.v381SecTtl', 15, 17, 18.5);
    pair('.v381SecTtl span', 12, 13.5, 15);
    pair('.v381Status', 12, 13.5, 15);
    pair('.v381Tier', 12, 13, 14);
    pair('.v392PublishNote', 13, 14.5, 16);
    pair('.v386EdSum b', 15, 16.5, 18);
    pair('.v386EdSum small', 12.5, 14, 15.5);
    pair('.v396Disclaimer', 12.5, 14, 15.5);
    pair('.v396SubTtl', 14, 16, 17.5);
    pair('.v389Ttl', 13.5, 15, 16.5);
    pair('.v389DateLab', 12, 13.5, 15);
    pair('.v389Sum', 11.5, 13.5, 15);
    pair('.v389SlotChip', 11, 12.5, 14);
    pair('.v389Fchip', 10.5, 12, 13.5);
    pair('.v389BkTop b', 13, 14.5, 16);
    pair('.v389BkLine', 11.5, 13, 14.5);
    pair('.v389Act', 11.5, 13, 14.5);
    pair('.v396ShopChip', 12, 13.5, 15);
    pair('.v396BranchChip', 11, 12.5, 14);
    pair('.v389BnTtl', 14.5, 16, 17.5);
    pair('.v389BnBody', 12.5, 14, 15.5);
    /* ④ 예약 대화방 */
    pair('.v393RoomHeadMid b', 15.5, 17, 18.5);
    pair('.v393RoomHeadMid small', 11.5, 13, 14.5);
    pair('.v393RoomBubble', 13.5, 15, 16.5);
    pair('.v393RoomSender', 11, 12.5, 14);
    pair('.v394SysNotice', 12, 13.5, 15);
    pair('.v381RoomSummary .v381BkNote', 12.5, 14, 15.5);
    /* 오너 3탭 번호·순서 — 360px 에서도 잘리지 않게 글씨·여백 조정 */
    s += '.v393OwnerTabs .v381Tab{font-size:13.5px!important;padding:0 2px!important;letter-spacing:-.3px}' +
         'html[data-font-scale="lg"] .v393OwnerTabs .v381Tab{font-size:14px!important}' +
         'html[data-font-scale="xl"] .v393OwnerTabs .v381Tab{font-size:14.5px!important;letter-spacing:-.5px}' +
         '.v393OwnerTabs{gap:4px!important}';
    return s;
  }

  function injectCss() {
    try {
      if (el('v396UxCss')) return;
      var st = document.createElement('style'); st.id = 'v396UxCss';
      st.textContent =
        /* ④ 카테고리 탭 스크롤 여백 — 마지막 '기타' 탭까지 완전히 보이게 */
        '#ch3App .v386CatTabs{padding-right:22px!important;scroll-padding-left:12px!important;scroll-padding-right:24px!important}' +
        '#ch3App .v386CatTabs:after{content:"";flex:0 0 16px;display:block}' +
        '#ch3App .v386CatTab{scroll-margin-left:12px;scroll-margin-right:24px}' +
        /* ⑥ 오너 홈 플로팅 2버튼 */
        '#ch3App .v386Home.v396HasOwnerFab{padding-bottom:84px}' +
        '#ch3App .v396OwnerFab{position:fixed;left:12px;right:12px;bottom:calc(66px + env(safe-area-inset-bottom,0px));z-index:99992;display:flex;gap:8px;max-width:436px;margin:0 auto;pointer-events:none}' +
        '#ch3App .v396OwnerFabBtn{flex:1 1 0;min-width:0;min-height:46px;padding:0 8px;border-radius:14px;border:1.5px solid #b45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:14.5px;font-weight:900;line-height:1.25;white-space:nowrap;box-shadow:0 4px 14px rgba(0,0,0,.22);cursor:pointer;pointer-events:auto;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .v396OwnerFabBtn.win{background:#fff;border-color:#D1D5DB;color:#111318}' +
        'html[data-theme="dark"] #ch3App .v396OwnerFabBtn.win{background:#1C2028;border-color:#3B4354;color:#F2F4F8}' +
        /* 글씨 크기 빠른 버튼 (HoneyWay 헤더) */
        '#ch3App .v396FontQuick{flex:none;margin-left:auto;width:34px;height:34px;border-radius:10px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:15px;font-weight:900;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}' +
        '#ch3App .v395BookUser .v392HomeHead{padding-right:56px!important}' +
        '#ch3App.v395BookUser .v396FontQuick{margin-right:0}' +
        /* 글씨 크기 설정 박스 (앱 설정) */
        '.v396FontBox{margin:0 0 12px;padding:10px 11px;border:1.5px solid var(--line,#D1D5DB);border-radius:14px;background:var(--bg,#F8FAFC)}' +
        '.v396FontBox>b{display:block;margin:0 0 7px;font-size:13px;font-weight:900;color:var(--ink,#111318)}' +
        '.v396FontSeg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}' +
        '.v396FontBtn{min-height:42px;padding:0 4px;border-radius:11px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v396FontBtn.md{font-size:13px}.v396FontBtn.lg{font-size:15px}.v396FontBtn.xl{font-size:17px}' +
        '.v396FontBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v396FontBtn.on{background:#4a3506;color:#fde68a}' +
        /* 글씨 크기 빠른 시트 */
        '.v396FontSheet{position:fixed;inset:0;z-index:100120;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.45)}' +
        '.v396FontSheet[hidden]{display:none!important}' +
        '.v396FontSheetCard{width:100%;max-width:460px;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:10px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v396FontSheetCard{background:#1C2028;color:#F2F4F8}' +
        '.v396FontSheetCard>b{font-size:16px;font-weight:900}' +
        '.v396FontSheetCard small{font-size:12.5px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v396FontSheetCard small{color:#AAB3C2}' +
        /* ⑦ 오너 3탭 · 지점 승인 대기 */
        '.v396PendTab .v396PendTag{display:inline-flex;align-items:center;margin-left:5px;padding:1px 6px;border-radius:999px;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;font-style:normal;font-size:10.5px;font-weight:900;line-height:1.4;vertical-align:middle}' +
        'html[data-theme="dark"] .v396PendTag{background:#4a3506;color:#fde68a}' +
        '.v392PubBadge.pending{background:#FEF3C7;color:#92400E;border-color:#F59E0B}' +
        'html[data-theme="dark"] .v392PubBadge.pending{background:#4a3506;color:#fde68a;border-color:#F59E0B}' +
        '.v396ContactBtn{width:100%;margin:14px 0 4px;border-color:#B45309!important;color:#92400E!important}' +
        'html[data-theme="dark"] .v396ContactBtn{color:#fde68a!important;border-color:#B8860B!important}' +
        '.v396ContactList{display:flex;flex-direction:column;gap:8px;margin:8px 0 4px}' +
        /* ⑤ 상세 섹션 탭·칩 */
        '.v396SecTabs{display:flex;gap:6px;overflow-x:auto;padding:2px 0 4px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v396SecTabs::-webkit-scrollbar{display:none}' +
        '.v396SecTab{flex:0 0 auto;min-height:38px;padding:0 13px;border-radius:999px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '.v396SecTab.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v396SecTab.on{background:#4a3506;color:#fde68a}' +
        /* 78번 소개글 사진 썸네일 스트립 */
        '.v396EdThumbs{display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:2px 1px 6px;margin:8px 0 0;scrollbar-width:none}' +
        '.v396EdThumbs::-webkit-scrollbar{display:none}' +
        '.v396EdThumb{flex:0 0 auto;width:54px;height:54px;padding:0;border:1.5px solid rgba(128,128,128,.28);border-radius:8px;overflow:hidden;background:rgba(128,128,128,.1);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v396EdThumb img{display:block;width:100%;height:100%;object-fit:cover}' +
        '.v396PhotoProg{margin:4px 0 6px;font-size:12.5px;font-weight:900;color:#B45309}' +
        'html[data-theme="dark"] .v396PhotoProg{color:#fde68a}' +
        /* 79번 4단 직접 기입 폼 + 면책 */
        '.v396Disclaimer{margin:6px 0 8px;padding:9px 11px;border-radius:12px;border:1.5px solid #F59E0B;background:rgba(255,212,59,.12);color:#7C4A03;font-size:12.5px;font-weight:800;line-height:1.55;word-break:keep-all}' +
        'html[data-theme="dark"] .v396Disclaimer{background:#3a2f06;color:#fde68a;border-color:#B8860B}' +
        '.v396DetailForm{display:flex;flex-direction:column;gap:8px;margin-bottom:8px}' +
        '.v396SubTtl{margin-top:4px;font-size:14px;font-weight:900;color:#B45309}' +
        'html[data-theme="dark"] .v396SubTtl{color:#fde68a}' +
        '.v396DetailForm textarea{width:100%;box-sizing:border-box;min-height:74px;padding:9px 11px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:15px;line-height:1.5;resize:vertical}' +
        /* ⑥ 예약 현황 창 지점 칩 · 대화방 지점 배지 */
        '.v396ShopChips{display:flex;gap:5px;overflow-x:auto;margin:0 0 7px;padding:1px 1px 3px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v396ShopChips::-webkit-scrollbar{display:none}' +
        '.v396ShopChip{flex:0 0 auto;display:inline-flex;align-items:center;gap:4px;min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:#475569;font-family:inherit;font-size:12px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '.v396ShopChip.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
        'html[data-theme="dark"] .v396ShopChip{color:#BAC2CF}' +
        'html[data-theme="dark"] .v396ShopChip.on{background:#FFD43B;color:#171200;border-color:#FFD43B}' +
        '.v396ShopChipBadge{display:inline-flex;align-items:center;justify-content:center;min-width:17px;height:17px;padding:0 4px;border-radius:999px;background:#D92D20;color:#fff;font-style:normal;font-size:10px;font-weight:900;line-height:1}' +
        '.v396BranchChip{display:inline-flex;align-items:center;flex:none;padding:1px 6px;border-radius:999px;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;font-size:11px;font-weight:900;line-height:1.4;white-space:nowrap}' +
        'html[data-theme="dark"] .v396BranchChip{background:#4a3506;color:#fde68a}' +
        /* 88번: 유저 상세 introBlocks 사진 기본 가운데 정렬 (명시적 left/right 만 예외) */
        '.v385BlogBlocks .v385BlkPhoto,.v386BlogWrap .v385BlkPhoto{display:flex!important;justify-content:center!important;width:100%;margin-left:auto!important;margin-right:auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto img,.v386BlogWrap .v385BlkPhoto img{display:block!important;margin-left:auto!important;margin-right:auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-left,.v386BlogWrap .v385BlkPhoto.v385Align-left{justify-content:flex-start!important;margin-left:0!important;margin-right:auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-left img,.v386BlogWrap .v385BlkPhoto.v385Align-left img{margin-left:0!important;margin-right:auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-right,.v386BlogWrap .v385BlkPhoto.v385Align-right{justify-content:flex-end!important;margin-left:auto!important;margin-right:0!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-right img,.v386BlogWrap .v385BlkPhoto.v385Align-right img{margin-left:auto!important;margin-right:0!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-center,.v386BlogWrap .v385BlkPhoto.v385Align-center{justify-content:center!important;margin-left:auto!important;margin-right:auto!important}' +
        fontScaleCss();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     80번 글자 크기 3단계 — 보통(md) / 크게(lg) / 아주 크게(xl)
     ===================================================================== */
  var FONT_STEPS = ['md', 'lg', 'xl'];
  var FONT_LAB = { md: '보통', lg: '크게', xl: '아주 크게' };
  function normScale(v) { v = String(v || ''); return FONT_STEPS.indexOf(v) >= 0 ? v : 'md'; }
  function currentScale() { try { return normScale(localStorage.getItem(LS_FONT) || document.documentElement.getAttribute('data-font-scale') || 'md'); } catch (e) { return 'md'; } }
  function applyScale(v, save, quiet) {
    var s = normScale(v);
    try { document.documentElement.setAttribute('data-font-scale', s); } catch (e0) { }
    try { if (save) localStorage.setItem(LS_FONT, s); } catch (e1) { }
    paintScaleBtns(s);
    if (!quiet) { try { toast('글자 크기 · ' + FONT_LAB[s]); } catch (e2) { } }
    return s;
  }
  function paintScaleBtns(s) {
    try {
      s = s || currentScale();
      var bs = qsa('[data-v396-fs]');
      for (var i = 0; i < bs.length; i++) {
        var on = String(bs[i].getAttribute('data-v396-fs')) === s;
        bs[i].classList.toggle('on', on);
        bs[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      }
    } catch (e) { }
  }
  function ensureFontSettings() {
    try {
      var card = qs('#setModal .procard');
      if (!card || el('v396FontBox')) return false;
      var box = document.createElement('div');
      box.id = 'v396FontBox'; box.className = 'v396FontBox'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', '글씨 크기');
      box.innerHTML = '<b>글씨 크기 (HoneyWay · 예약 · 오너 모드)</b>' +
        '<div class="v396FontSeg">' +
        '<button type="button" class="v396FontBtn md" data-v396-fs="md">보통</button>' +
        '<button type="button" class="v396FontBtn lg" data-v396-fs="lg">크게</button>' +
        '<button type="button" class="v396FontBtn xl" data-v396-fs="xl">아주 크게</button>' +
        '</div>';
      var ver = el('v349SetVer');
      if (ver && ver.parentNode === card) card.insertBefore(box, ver.nextSibling);
      else {
        var q = el('v273SetQuick');
        if (q && q.parentNode === card) card.insertBefore(box, q); else card.insertBefore(box, card.firstChild);
      }
      paintScaleBtns();
      return true;
    } catch (e) { return false; }
  }
  function openFontSheet() {
    try {
      var sh = el('v396FontSheet');
      if (!sh) {
        sh = document.createElement('div'); sh.id = 'v396FontSheet'; sh.className = 'v396FontSheet';
        sh.innerHTML = '<div class="v396FontSheetCard" role="dialog" aria-modal="true" aria-label="글씨 크기">' +
          '<b>글씨 크기</b><small>HoneyWay · 가게 상세 · 예약 · 오너 모드 글씨가 함께 커져요</small>' +
          '<div class="v396FontSeg">' +
          '<button type="button" class="v396FontBtn md" data-v396-fs="md">보통</button>' +
          '<button type="button" class="v396FontBtn lg" data-v396-fs="lg">크게</button>' +
          '<button type="button" class="v396FontBtn xl" data-v396-fs="xl">아주 크게</button>' +
          '</div>' +
          '<button type="button" class="v381BtnSm" id="v396FontSheetClose" style="width:100%;min-height:44px">닫기</button>' +
          '</div>';
        (document.body || document.documentElement).appendChild(sh);
        sh.addEventListener('click', function (ev) {
          try { if (ev && ev.target === sh) sh.hidden = true; } catch (e0) { }
        }, false);
      }
      paintScaleBtns();
      sh.hidden = false;
      /* v408: [가] 빠른 시트를 열 때 글씨체 34종 드롭다운(#v398SheetFontBox)을 지연 없이 즉시 표시 */
      try { if (window.jb398Ux && typeof window.jb398Ux.ensureSheetFontBox === 'function') window.jb398Ux.ensureSheetFontBox(); } catch (eF408) { }
    } catch (e) { }
  }

  /* =====================================================================
     ④ HoneyWay 카테고리 탭 스크롤 동기화
     ===================================================================== */
  var lastCatKey = '';
  function syncCatScroll(force) {
    try {
      if (document.hidden) return;
      var box = el('v385Cats'); if (!box) return;
      var on = box.querySelector('.v386CatTab.on'); if (!on) return;
      var st = null; try { st = window.jb381 && jb381.book && jb381.book.state ? jb381.book.state() : null; } catch (e0) { }
      var key = String((st && st.cat) || 'all') + '|' + String((st && st.view) || '') + '|' + (box.offsetWidth || 0);
      if (!force && key === lastCatKey) return;
      lastCatKey = key;
      if (on.scrollIntoView) {
        try { on.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' }); }
        catch (e1) { try { on.scrollIntoView(false); } catch (e2) { } }
      }
      /* 마지막 '기타' 탭까지 완전히 스크롤 가능하도록 여백 확인 */
      try { var last = box.lastElementChild; if (last && last.classList && last.classList.contains('v386CatTab')) box.setAttribute('data-v396-last', last.textContent || ''); } catch (e3) { }
    } catch (e) { }
  }
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var fsb = tg.closest('[data-v396-fs]');
      if (fsb) {
        ev.preventDefault(); ev.stopPropagation();
        var v = fsb.getAttribute('data-v396-fs');
        applyScale(v, true, false);
        if (fsb.closest('#v396FontSheet')) { try { setTimeout(function () { var sh = el('v396FontSheet'); if (sh) sh.hidden = true; }, 260); } catch (e0) { } }
        return;
      }
      if (tg.closest('#v396FontQuickBtn')) { ev.preventDefault(); ev.stopPropagation(); openFontSheet(); return; }
      if (tg.closest('#v396FontSheetClose')) { ev.preventDefault(); ev.stopPropagation(); var sh = el('v396FontSheet'); if (sh) sh.hidden = true; return; }
      if (tg.closest('#v385Cats .v386CatTab') || tg.closest('#v385Cats [data-v381-bk="cat"]')) {
        try { setTimeout(function () { syncCatScroll(true); }, 80); } catch (e1) { }
        lastCatKey = '';
      }
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { applyScale(currentScale(), false, true); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try {
      setInterval(function () {
        try { ensureFontSettings(); } catch (e3) { }
        try { syncCatScroll(false); } catch (e4) { }
      }, 450);
    } catch (e5) { }
    try { setTimeout(function () { ensureFontSettings(); syncCatScroll(true); }, 400); } catch (e6) { }
  }

  window.jb396Ux = {
    version: VERSION, LS_FONT: LS_FONT,
    injectCss: injectCss, applyScale: applyScale, currentScale: currentScale, FONT_STEPS: FONT_STEPS,
    openFontSheet: openFontSheet, syncCatScroll: syncCatScroll, ensureFontSettings: ensureFontSettings
  };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
