/* =====================================================================
   v398 June bee (1.0.198 / 398) — 93~99번 UX · 사진 URL · 레이아웃 P0
   ---------------------------------------------------------------------
   · 93번 글씨체 5종 (기본 · 고운돋움 · IBM Plex Sans KR · Noto Sans KR · 나눔고딕)
        html[data-font-family] + localStorage · 선택한 웹폰트만 지연 로드(<link> 1회)
   · 94번 하루 종일 · 시간/인원 제한 없음 (shop.allDayUnlimited · sections[].allDayUnlimited override)
        오너 토글/섹션 override UI · 유저 안내 · time 'ALL_DAY' · 휴무일 차단
   · 95번 섹션 전용 사진(최대 10장 · R2 재사용) + 한줄 설명 + 유저 상세 독립 스크롤/글 접힘
        [새로 올리기] POST /owner/media(1600px) · [이미 올린 사진에서 고르기] 모달 · 썸네일 정렬/삭제
   · 97번 HoneyWay 홈 겹침 P0 CSS 보조 (모드 토글 줄 분리 · 여행자 커뮤니티 버튼 숨김)
   · 98번 [+ 가게 추가] 텍스트 버튼 스타일
   · 99번 resolveMediaUrl(/media/... → API_BASE) · onerror 플레이스홀더 · 사진 리사이즈 원인 안내
   · index.html 무증가 — v347-gems v398-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb398Ux) return;
  var VERSION = 398;
  var WORKER_ROOT = 'https://june-bee-ai.junseongwon544.workers.dev';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e2) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function apiBase() {
    try { var j = J381(); if (j && j.API_BASE) return String(j.API_BASE).replace(/\/+$/, ''); } catch (e0) { }
    return WORKER_ROOT;
  }

  /* =====================================================================
     99번 — resolveMediaUrl · 이미지 로드 실패 플레이스홀더
     ===================================================================== */
  function resolveMediaUrl(u) {
    var s = String(u == null ? '' : u).replace(/^\s+|\s+$/g, '');
    if (!s) return '';
    if (s.charAt(0) === '/') {
      if (s.indexOf('/media/') === 0) return apiBase() + s;
      return s;
    }
    if (s.indexOf('media/shops/') === 0) return apiBase() + '/' + s;
    return s;
  }
  window.v398ResolveMediaUrl = resolveMediaUrl;
  window.resolveMediaUrl = resolveMediaUrl;
  function imgErr(img) {
    try {
      if (!img || !img.getAttribute) return;
      if (img.getAttribute('data-v398-err') === '1') return;
      img.setAttribute('data-v398-err', '1');
      try { img.style.display = 'none'; } catch (e0) { }
      var ph = document.createElement('span');
      ph.className = 'v398ImgPh'; ph.setAttribute('role', 'img');
      ph.setAttribute('aria-label', '사진을 불러오지 못했어요');
      ph.textContent = '사진을 불러오지 못했어요 · 탭해서 다시 시도';
      if (img.parentNode) img.parentNode.insertBefore(ph, img.nextSibling);
      ph.addEventListener('click', function (ev) {
        try { if (ev && ev.stopPropagation) ev.stopPropagation(); } catch (e1) { }
        try {
          if (ph.parentNode) ph.parentNode.removeChild(ph);
          img.style.display = ''; img.removeAttribute('data-v398-err');
          var src = String(img.getAttribute('src') || '');
          img.setAttribute('src', src + (src.indexOf('?') >= 0 ? '&' : '?') + 'r=' + (new Date()).getTime());
        } catch (e2) { }
      }, false);
    } catch (e) { }
  }
  window.v398ImgErr = imgErr;

  /* =====================================================================
     93번 — 글씨체 5종
     ===================================================================== */
  var LS_FONT_FAMILY = 'jb398_font_family_v1';
  var GG = 'https://fonts.googleapis.com/css2?family=';
  /* 93번 — 무료 글씨체 전체(Google Fonts 무료 33종 + 기본 Pretendard). 고른 것만 링크를 불러온다 */
  var FF = [
    { k: 'default', label: '기본 (Pretendard)', css: 'Pretendard,system-ui,-apple-system,"Apple SD Gothic Neo",sans-serif', link: '' },
    { k: 'gowun', label: '고운돋움', css: "'Gowun Dodum',Pretendard,system-ui,sans-serif", link: GG + 'Gowun+Dodum&display=swap' },
    { k: 'gowunbatang', label: '고운바탕', css: "'Gowun Batang',Pretendard,serif", link: GG + 'Gowun+Batang:wght@400;700&display=swap' },
    { k: 'ibm', label: 'IBM Plex Sans KR', css: "'IBM Plex Sans KR',Pretendard,system-ui,sans-serif", link: GG + 'IBM+Plex+Sans+KR:wght@400;500;700&display=swap' },
    { k: 'noto', label: 'Noto Sans KR', css: "'Noto Sans KR',Pretendard,system-ui,sans-serif", link: GG + 'Noto+Sans+KR:wght@400;500;700&display=swap' },
    { k: 'notoserif', label: 'Noto Serif KR', css: "'Noto Serif KR',Pretendard,serif", link: GG + 'Noto+Serif+KR:wght@400;700&display=swap' },
    { k: 'nanum', label: '나눔고딕', css: "'Nanum Gothic',Pretendard,system-ui,sans-serif", link: GG + 'Nanum+Gothic:wght@400;700&display=swap' },
    { k: 'nanummyeongjo', label: '나눔명조', css: "'Nanum Myeongjo',Pretendard,serif", link: GG + 'Nanum+Myeongjo&display=swap' },
    { k: 'nanumpen', label: '나눔손글씨', css: "'Nanum Pen Script',Pretendard,cursive", link: GG + 'Nanum+Pen+Script&display=swap' },
    { k: 'nanumbrush', label: '나눔붓글씨', css: "'Nanum Brush Script',Pretendard,cursive", link: GG + 'Nanum+Brush+Script&display=swap' },
    { k: 'blackhan', label: '검은고딕', css: "'Black Han Sans',Pretendard,sans-serif", link: GG + 'Black+Han+Sans&display=swap' },
    { k: 'dohyeon', label: '도현', css: "'Do Hyeon',Pretendard,sans-serif", link: GG + 'Do+Hyeon&display=swap' },
    { k: 'jua', label: '주아', css: "'Jua',Pretendard,sans-serif", link: GG + 'Jua&display=swap' },
    { k: 'gaegu', label: '개구', css: "'Gaegu',Pretendard,cursive", link: GG + 'Gaegu&display=swap' },
    { k: 'gothica1', label: '고딕 A1', css: "'Gothic A1',Pretendard,sans-serif", link: GG + 'Gothic+A1&display=swap' },
    { k: 'songmyung', label: '송명', css: "'Song Myung',Pretendard,serif", link: GG + 'Song+Myung&display=swap' },
    { k: 'yeonsung', label: '연성', css: "'Yeon Sung',Pretendard,serif", link: GG + 'Yeon+Sung&display=swap' },
    { k: 'sunflower', label: '해바라기', css: "'Sunflower',Pretendard,sans-serif", link: GG + 'Sunflower:wght@300;500;700&display=swap' },
    { k: 'dongle', label: '동글', css: "'Dongle',Pretendard,sans-serif", link: GG + 'Dongle:wght@300;400;700&display=swap' },
    { k: 'gamja', label: '감자꽃', css: "'Gamja Flower',Pretendard,cursive", link: GG + 'Gamja+Flower&display=swap' },
    { k: 'cutefont', label: '귀여운 글씨', css: "'Cute Font',Pretendard,cursive", link: GG + 'Cute+Font&display=swap' },
    { k: 'dokdo', label: '독도', css: "'Dokdo',Pretendard,cursive", link: GG + 'Dokdo&display=swap' },
    { k: 'esdokdo', label: '동해독도', css: "'East Sea Dokdo',Pretendard,cursive", link: GG + 'East+Sea+Dokdo&display=swap' },
    { k: 'hahmlet', label: '햄릿', css: "'Hahmlet',Pretendard,serif", link: GG + 'Hahmlet&display=swap' },
    { k: 'bagelfat', label: '베이글 팻 원', css: "'Bagel Fat One',Pretendard,sans-serif", link: GG + 'Bagel+Fat+One&display=swap' },
    { k: 'moirai', label: '모이라이 원', css: "'Moirai One',Pretendard,sans-serif", link: GG + 'Moirai+One&display=swap' },
    { k: 'diphylleia', label: '디필리아', css: "'Diphylleia',Pretendard,serif", link: GG + 'Diphylleia&display=swap' },
    { k: 'gasoek', label: '가쇄원', css: "'Gasoek One',Pretendard,sans-serif", link: GG + 'Gasoek+One&display=swap' },
    { k: 'poorstory', label: '푸어 스토리', css: "'Poor Story',Pretendard,sans-serif", link: GG + 'Poor+Story&display=swap' },
    { k: 'stylish', label: '스타일리시', css: "'Stylish',Pretendard,sans-serif", link: GG + 'Stylish&display=swap' },
    { k: 'himelody', label: '하이 멜로디', css: "'Hi Melody',Pretendard,cursive", link: GG + 'Hi+Melody&display=swap' },
    { k: 'singleday', label: '싱글 데이', css: "'Single Day',Pretendard,sans-serif", link: GG + 'Single+Day&display=swap' },
    { k: 'kirang', label: '기랑해랑', css: "'Kirang Haerang',Pretendard,sans-serif", link: GG + 'Kirang+Haerang&display=swap' },
    { k: 'gugi', label: '구기', css: "'Gugi',Pretendard,sans-serif", link: GG + 'Gugi&display=swap' }
  ];
  function ffByKey(k) { k = String(k || ''); for (var i = 0; i < FF.length; i++) if (FF[i].k === k) return FF[i]; return FF[0]; }
  function ffCss() {
    var s = '';
    for (var i = 0; i < FF.length; i++) {
      var f = FF[i]; if (f.k === 'default') continue;
      s += 'html[data-font-family="' + f.k + '"] body,html[data-font-family="' + f.k + '"] #ch3App{font-family:' + f.css + ' !important}' +
           'html[data-font-family="' + f.k + '"] button,html[data-font-family="' + f.k + '"] input,html[data-font-family="' + f.k + '"] textarea,html[data-font-family="' + f.k + '"] select{font-family:inherit}';
    }
    return s;
  }
  function ensureFontLink(k) {
    try {
      var f = ffByKey(k); if (!f.link) return false;
      var id = 'v398FontLink-' + f.k;
      if (el(id)) return true;
      var lk = document.createElement('link');
      lk.id = id; lk.rel = 'stylesheet'; lk.href = f.link;
      lk.setAttribute('data-v398-font-link', f.k);
      (document.head || document.documentElement).appendChild(lk);
      return true;
    } catch (e) { return false; }
  }
  function currentFontFamily() { try { return ffByKey(localStorage.getItem(LS_FONT_FAMILY) || document.documentElement.getAttribute('data-font-family') || 'default').k; } catch (e) { return 'default'; } }
  function applyFontFamily(k, save, quiet) {
    var f = ffByKey(k);
    try { document.documentElement.setAttribute('data-font-family', f.k); } catch (e0) { }
    try { if (save) localStorage.setItem(LS_FONT_FAMILY, f.k); } catch (e1) { }
    ensureFontLink(f.k);
    paintFontFamilyBtns(f.k);
    if (!quiet) { try { toast('글씨체 · ' + f.label); } catch (e2) { } }
    return f.k;
  }
  function paintFontFamilyBtns(k) {
    try {
      k = k || currentFontFamily();
      var bs = qsa('[data-v398-ff]');
      for (var i = 0; i < bs.length; i++) {
        var on = String(bs[i].getAttribute('data-v398-ff')) === k;
        bs[i].classList.toggle('on', on);
        bs[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      }
      var f = ffByKey(k);
      var pvs = qsa('[data-v398-ffpick]');
      for (var j = 0; j < pvs.length; j++) {
        var vv = pvs[j].querySelector ? pvs[j].querySelector('.v398FontPickV') : null;
        if (vv) { vv.textContent = f.label; try { vv.style.fontFamily = f.css; } catch (eF) { } }
      }
    } catch (e) { }
  }
  function fontBoxHtml() {
    var cur = ffByKey(currentFontFamily());
    var h = '<b>글씨체 <small class="v398FontCount">무료 ' + (FF.length - 1) + '종</small></b>' +
      '<button type="button" class="v398FontPick" data-v398-ffpick="1" aria-expanded="false"><span class="v398FontPickV" style="font-family:' + cur.css.replace(/"/g, '&quot;') + '">' + esc(cur.label) + '</span><i aria-hidden="true">▾</i></button>' +
      '<div class="v398FontList" hidden>';
    for (var i = 0; i < FF.length; i++) h += '<button type="button" class="v398FontOpt" data-v398-ff="' + FF[i].k + '">' + esc(FF[i].label) + '<span class="v398FontOptOn" aria-hidden="true">✓</span></button>';
    h += '</div>';
    return h;
  }
  function closeFontLists() {
    try {
      var ls = qsa('.v398FontList'); for (var i = 0; i < ls.length; i++) ls[i].hidden = true;
      var ps = qsa('[data-v398-ffpick]'); for (var j = 0; j < ps.length; j++) ps[j].setAttribute('aria-expanded', 'false');
    } catch (e) { }
  }
  function ensureSheetFontBox() {
    try {
      var card = qs('#v396FontSheet .v396FontSheetCard'); if (!card) return false;
      if (el('v398SheetFontBox')) { paintFontFamilyBtns(); return true; }
      var box = document.createElement('div');
      box.id = 'v398SheetFontBox'; box.className = 'v398FontBox v398SheetFontBox'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', '글씨체');
      box.innerHTML = fontBoxHtml();
      var seg = qs('#v396FontSheet .v396FontSeg');
      if (seg && seg.parentNode === card) card.insertBefore(box, seg.nextSibling); else card.appendChild(box);
      paintFontFamilyBtns();
      return true;
    } catch (eS) { return false; }
  }
  function ensureFontBox() {
    try { ensureSheetFontBox(); } catch (eS0) { }
    try {
      var card = qs('#setModal .procard'); if (!card) return false;
      if (el('v398FontBox')) { paintFontFamilyBtns(); return true; }
      var box = document.createElement('div');
      box.id = 'v398FontBox'; box.className = 'v398FontBox'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', '글씨체');
      box.innerHTML = fontBoxHtml();
      var fs = el('v396FontBox');
      if (fs && fs.parentNode === card) card.insertBefore(box, fs.nextSibling);
      else {
        var ver = el('v349SetVer');
        if (ver && ver.parentNode === card) card.insertBefore(box, ver);
        else card.insertBefore(box, card.firstChild);
      }
      paintFontFamilyBtns();
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     94번 — 하루 종일 · 시간/인원 제한 없음
     ===================================================================== */
  function allDayOn(shop, sec) {
    if (sec) {
      if (sec.allDayUnlimited === true || sec.allDayUnlimited === 'true') return true;
      if (sec.allDayUnlimited === false || sec.allDayUnlimited === 'false') return false;
    }
    return !!(shop && (shop.allDayUnlimited === true || shop.allDayUnlimited === 'true'));
  }
  function isClosedDate(shop, date) {
    try {
      if (!shop || !date) return false;
      var cd = shop.closedDates;
      if (Array.isArray(cd)) for (var i = 0; i < cd.length; i++) if (String(cd[i]) === String(date)) return true;
      return false;
    } catch (e) { return false; }
  }
  function timeText(t) { return String(t == null ? '' : t) === 'ALL_DAY' ? '하루 종일' : String(t == null ? '' : t); }
  window.v398AllDayOn = allDayOn;
  window.v398IsClosedDate = isClosedDate;
  window.v398TimeText = timeText;

  window.v398OwnerAllDayHtml = function (form) {
    var on = !!(form && form.allDayUnlimited === true);
    return '<div class="v398AllDayOwner" id="v398AllDayOwner">' +
      '<label class="v398AllDaySw"><input type="checkbox" id="v398AllDayToggle" data-v398-act="allDayShop"' + (on ? ' checked' : '') + '>' +
      '<span class="v398AllDayTrack" aria-hidden="true"></span>' +
      '<span class="v398AllDayTxt"><b>하루 종일 · 시간/인원 제한 없음</b><small>켜면 손님이 날짜만 고르고 시간 제한 없이 예약해요 · 정원·인원 제한도 두지 않아요</small></span></label></div>';
  };
  function onAllDayShopChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg || tg.id !== 'v398AllDayToggle') return;
      var O = OState(); if (!O || !O.form) return;
      var on = !!tg.checked;
      O.form.allDayUnlimited = on;
      try { if (window.jb381 && jb381.owner && typeof jb381.owner.saveAll === 'function') jb381.owner.saveAll(on ? '하루 종일 · 시간/인원 제한 없음 설정을 저장했어요' : '시간 예약 설정으로 저장했어요'); } catch (e1) { }
    } catch (e) { }
  }

  /* =====================================================================
     95번 — 오너: 섹션 사진(최대 10장) · 한줄 설명 · 예약 방식 override
     ===================================================================== */
  function curOwnerSec() {
    var O = OState(); if (!O || !O.form) return null;
    var ss = O.form.sections || []; if (!ss.length) return null;
    var i = Number(O.secIdx);
    if (i >= 0 && i < ss.length && ss[i]) return ss[i];
    /* v407 (실기기 04:29): secIdx 가 비었거나 범위를 벗어나면 — 화면에 열린 섹션(data-idx) → 첫 섹션 순으로 보정 */
    try { var box = el('v398SecExtra'); if (box) { var di = Number(box.getAttribute('data-idx')); if (di >= 0 && di < ss.length && ss[di]) { O.secIdx = di; return ss[di]; } } } catch (e0) { }
    O.secIdx = 0; return ss[0] || null;
  }
  /* v407 (실기기 04:29): 섹션 사진 [새로 올리기] — 실제 오너 상태 필드에서 shopId 폴백 체인으로 찾는다
       O.form.shopId → 편집 중인 O.shop.shopId → O.shopId → O.activeShopId → (새 지점 초안이 아닐 때만)
       O.shops[].shopId · window.__jb406ShopId · jb406Ux.currentShop() · jb406Ux.state().lastShopId
       새 지점 초안(shopId 없음 · _draftId 있음)은 빈 값을 돌려주고 호출부가 가게를 먼저 자동 저장(createNew)한다 */
  function ownerShopIdNow() {
    var O = OState() || {}; var f = O.form || {};
    function clean(v) { v = String(v == null ? '' : v).replace(/^\s+|\s+$/g, ''); return (v && v.indexOf('draft_') !== 0) ? v : ''; }
    var v = '';
    v = clean(f.shopId); if (v) return v;
    try { v = clean(O.shop && O.shop.shopId); if (v) return v; } catch (e0) { }
    v = clean(O.shopId); if (v) return v;
    v = clean(O.activeShopId); if (v) return v;
    var isDraft = !!(f._draftId || (O.shop && O.shop._draftId));
    if (!isDraft) {
      try { if (Array.isArray(O.shops)) { for (var i = 0; i < O.shops.length; i++) { v = clean(O.shops[i] && O.shops[i].shopId); if (v) return v; } } } catch (e1) { }
      try { v = clean(window.__jb406ShopId); if (v) return v; } catch (e2) { }
      try { var u = window.jb406Ux; if (u && typeof u.currentShop === 'function') { var cs = u.currentShop(); v = clean(cs && cs.shopId); if (v) return v; } } catch (e3) { }
      try { var u2 = window.jb406Ux; if (u2 && typeof u2.state === 'function') { var st = u2.state(); v = clean(st && st.lastShopId); if (v) return v; } } catch (e4) { }
    }
    return '';
  }
  function secPhotos(sec) {
    if (!sec) return [];
    if (!Array.isArray(sec.photos)) sec.photos = [];
    var out = [];
    for (var i = 0; i < sec.photos.length && out.length < 10; i++) { var u = String(sec.photos[i] == null ? '' : sec.photos[i]).replace(/^\s+|\s+$/g, ''); if (u) out.push(u); }
    sec.photos = out;
    return out;
  }
  function thumbHtml(u, i, n) {
    return '<div class="v398Thumb" data-i="' + i + '">' +
      '<img src="' + esc(resolveMediaUrl(u)) + '" alt="섹션 사진 ' + (i + 1) + '" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}">' +
      '<div class="v398ThumbOps">' +
      '<button type="button" class="v398ThumbBtn" data-v398-ph="left" data-i="' + i + '" aria-label="앞으로"' + (i === 0 ? ' disabled' : '') + '>◀</button>' +
      '<button type="button" class="v398ThumbBtn" data-v398-ph="right" data-i="' + i + '" aria-label="뒤로"' + (i === n - 1 ? ' disabled' : '') + '>▶</button>' +
      '<button type="button" class="v398ThumbBtn del" data-v398-ph="del" data-i="' + i + '" aria-label="섹션 사진 삭제">✕</button>' +
      '</div></div>';
  }
  function secThumbsInner(sec) {
    var ps = secPhotos(sec);
    if (!ps.length) return '<div class="v398ThumbEmpty">아직 섹션 사진이 없어요 · [새로 올리기] 또는 [이미 올린 사진에서 고르기]</div>';
    var h = ''; for (var i = 0; i < ps.length; i++) h += thumbHtml(ps[i], i, ps.length);
    return h;
  }
  window.v398OwnerSecHtml = function (sec, idx) {
    sec = sec || {};
    secPhotos(sec);
    var desc = String(sec.description || '').slice(0, 500);
    var ad = (sec.allDayUnlimited === true || sec.allDayUnlimited === 'true') ? 'on' : ((sec.allDayUnlimited === false || sec.allDayUnlimited === 'false') ? 'off' : '');
    var h = '<div class="v398SecExtra" id="v398SecExtra" data-idx="' + esc(String(idx)) + '">';
    h += '<div class="v398SecPhotosBox"><div class="v398SecPhotosHead"><b>섹션 사진</b><span id="v398SecPhotoCnt">' + secPhotos(sec).length + '/10</span></div>';
    h += '<div class="v398SecThumbs" id="v398SecThumbs">' + secThumbsInner(sec) + '</div>';
    h += '<div class="v398SecPhotoBtns">' +
      '<button type="button" class="v381BtnSm v398SecPhotoBtn" id="v398SecPhotoUpload" data-v398-act="secUpload">새로 올리기</button>' +
      '<button type="button" class="v381BtnSm v398SecPhotoBtn" id="v398SecPhotoPick" data-v398-act="secPick">이미 올린 사진에서 고르기</button>' +
      '</div>' +
      '<input type="file" id="v398SecPhotoFile" accept="image/*" multiple hidden>' +
      '<div class="v398SecProg" id="v398SecPhotoProg" hidden></div>';
    h += '</div>';
    h += '<label class="v381Fld"><span>섹션 한줄 설명 (선택 · 최대 500자)</span><textarea id="v398SecDesc" maxlength="500" rows="2" placeholder="예: 타이 전통 마사지 · 아로마 오일 선택 가능">' + esc(desc) + '</textarea></label>';
    h += '<label class="v381Fld"><span>예약 방식 (이 섹션만 따로 지정)</span><select id="v398SecAllDay" class="v381Input">' +
      '<option value=""' + (ad === '' ? ' selected' : '') + '>기본 (가게 설정 따름)</option>' +
      '<option value="on"' + (ad === 'on' ? ' selected' : '') + '>하루 종일 무제한</option>' +
      '<option value="off"' + (ad === 'off' ? ' selected' : '') + '>시간 예약 (시간표 사용)</option>' +
      '</select></label>';
    h += '</div>';
    return h;
  };
  function paintSecThumbs() {
    try {
      var sec = curOwnerSec(); if (!sec) return;
      var box = el('v398SecThumbs'); if (box) box.innerHTML = secThumbsInner(sec);
      var cnt = el('v398SecPhotoCnt'); if (cnt) cnt.textContent = secPhotos(sec).length + '/10';
    } catch (e) { }
  }
  function setSecProg(t) {
    try { var p = el('v398SecPhotoProg'); if (!p) return; if (t) { p.textContent = String(t); p.hidden = false; } else { p.textContent = ''; p.hidden = true; } } catch (e) { }
  }
  function fileSizeKb(file) { try { return Math.round((Number(file && file.size) || 0) / 1024); } catch (e) { return 0; } }
  function photoErrDetail(file, err) {
    var type = (file && file.type) || '알 수 없는 형식';
    var name = String((file && file.name) || '');
    var kb = fileSizeKb(file);
    var stage = (err && err.stage) || 'decode';
    var why = '';
    if (/heic|heif/i.test(type + ' ' + name)) why = 'HEIC/HEIF 형식은 읽지 못해요 · JPG나 PNG로 바꿔 주세요';
    else if (kb > 12288) why = '파일이 너무 커요(' + Math.round(kb / 1024) + 'MB) · 12MB 이하 사진을 골라 주세요';
    else if (stage === 'decode') why = '사진 형식을 읽지 못했어요(' + type + ')';
    else if (stage === 'read') why = '파일을 읽지 못했어요(' + type + ')';
    else if (stage === 'canvas') why = '사진을 줄이지 못했어요(캔버스 변환 실패)';
    else why = '사진을 처리하지 못했어요(' + stage + ')';
    return why + ' · ' + type + ' · ' + kb + 'KB';
  }
  function webpOk() {
    try { var cv = document.createElement('canvas'); cv.width = 2; cv.height = 2; return cv.toDataURL('image/webp', 0.8).indexOf('data:image/webp') === 0; } catch (e) { return false; }
  }
  /* 99번: 1600px 리사이즈 — createImageBitmap 우선(안드로이드 WebView 대용량 안전) → Image 폴백 · 실패 단계 반환 */
  function encodePhoto1600(file, cb) {
    var done = false;
    function finish(enc, err) { if (done) return; done = true; cb(enc, err); }
    function draw(src) {
      try {
        var w0 = Number(src && (src.width || src.naturalWidth)) || 0, h0 = Number(src && (src.height || src.naturalHeight)) || 0;
        if (!(w0 > 0 && h0 > 0)) { finish(null, { stage: 'canvas' }); return; }
        var useW = webpOk(); var mime = useW ? 'image/webp' : 'image/jpeg';
        var tries = [[1600, 0.88], [1600, 0.85], [1440, 0.84], [1280, 0.82], [1080, 0.8]];
        var last = '';
        for (var i = 0; i < tries.length; i++) {
          var md = tries[i][0], q = tries[i][1];
          var sc = Math.min(1, md / Math.max(w0, h0));
          var w = Math.max(1, Math.round(w0 * sc)), hh = Math.max(1, Math.round(h0 * sc));
          try {
            var cv = document.createElement('canvas'); cv.width = w; cv.height = hh;
            var cx = cv.getContext('2d');
            try { cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; } catch (eQ) { }
            cx.drawImage(src, 0, 0, w, hh);
            last = cv.toDataURL(mime, q);
            if (last && last.length * 0.75 <= 2500000) { finish({ dataUrl: last, mime: mime, w: w, h: hh }, null); return; }
          } catch (e0) { }
        }
        if (last) finish({ dataUrl: last, mime: last.indexOf('data:image/webp') === 0 ? 'image/webp' : 'image/jpeg', w: 0, h: 0 }, null);
        else finish(null, { stage: 'canvas' });
      } catch (e1) { finish(null, { stage: 'canvas' }); }
    }
    function viaImg() {
      try {
        var fr = new FileReader();
        fr.onload = function () {
          try {
            var img = new Image();
            img.onload = function () { try { if (img.decode) { img.decode().then(function () { draw(img); }, function () { draw(img); }); } else draw(img); } catch (eD) { draw(img); } };
            img.onerror = function () { finish(null, { stage: 'decode' }); };
            img.src = fr.result;
          } catch (eI) { finish(null, { stage: 'decode' }); }
        };
        fr.onerror = function () { finish(null, { stage: 'read' }); };
        fr.readAsDataURL(file);
      } catch (e2) { finish(null, { stage: 'read' }); }
    }
    try {
      if (typeof window.createImageBitmap === 'function') {
        var p = window.createImageBitmap(file);
        if (p && typeof p.then === 'function') {
          p.then(function (bmp) { try { draw(bmp); } catch (eB) { finish(null, { stage: 'decode' }); } try { if (bmp && bmp.close) bmp.close(); } catch (eC) { } }, function () { viaImg(); });
          return;
        }
      }
    } catch (e3) { }
    viaImg();
  }
  function uploadSectionFiles(files, _afterSave) {
    try {
      var list = Array.prototype.slice.call(files || []); if (!list.length) return;
      var sec = curOwnerSec(); if (!sec) { setSecProg(''); toast('섹션을 먼저 추가해 주세요'); return; }
      var shopId = ownerShopIdNow();
      if (!shopId) {
        /* v407 (실기기 04:29 수정): 새 지점 초안(shopId 없음) — 가게를 먼저 자동 저장(createNew)해 shopId 를 받은 뒤 이어서 올린다 */
        if (!_afterSave) {
          var j0 = J381();
          if (j0 && j0.owner && typeof j0.owner.saveAll === 'function') {
            setSecProg('가게를 먼저 저장하는 중…');
            var doneSV = false, t0SV = Date.now();
            try {
              j0.owner.saveAll('저장되었습니다.', function () {
                if (doneSV) return; doneSV = true;
                var sid2 = ownerShopIdNow();
                if (!sid2) { setSecProg(''); toast('가게를 저장하지 못해 사진을 올릴 수 없어요'); return; }
                setSecProg('');
                uploadSectionFiles(list, true);
              });
            } catch (eSV) { setSecProg(''); toast('가게를 먼저 저장하지 못했어요'); return; }
            /* 저장 실패(서버 오류·권한)로 shopId 가 생기지 않으면 진행 문구를 정리한다 */
            try {
              var ivSV = setInterval(function () {
                if (doneSV) { try { clearInterval(ivSV); } catch (eCV0) { } return; }
                var O2 = OState(); var el2 = Date.now() - t0SV;
                if (el2 > 15000) { try { clearInterval(ivSV); } catch (eCV1) { } if (!ownerShopIdNow()) setSecProg(''); return; }
                if (O2 && !O2.busy && el2 > 400 && !ownerShopIdNow()) { try { clearInterval(ivSV); } catch (eCV2) { } setSecProg(''); toast('가게를 먼저 저장하지 못했어요'); }
              }, 200);
            } catch (eIV) { }
            return;
          }
        }
        setSecProg(''); toast('가게를 먼저 저장한 뒤 사진을 올려 주세요'); return;
      }
      var ps = secPhotos(sec);
      var room = 10 - ps.length;
      if (room <= 0) { toast('섹션 사진은 최대 10장까지예요'); return; }
      if (list.length > room) { toast('섹션 사진은 최대 10장까지예요 · ' + room + '장만 더 올라가요'); list = list.slice(0, room); }
      var idx = 0, total = list.length;
      function next() {
        if (idx >= list.length) { setSecProg(''); paintSecThumbs(); return; }
        var file = list[idx++]; var n = idx;
        setSecProg('섹션 사진 올리는 중 ' + n + '/' + total + '…');
        encodePhoto1600(file, function (enc, err) {
          if (!enc || !enc.dataUrl) {
            setSecProg('');
            toast('섹션 사진을 올리지 못했어요 · ' + photoErrDetail(file, err));
            next(); return;
          }
          var api = (J381() && jb381.api) ? jb381.api : null;
          if (!api || typeof api.ownerMediaUpload !== 'function') { setSecProg(''); toast('사진 업로드 기능을 지금 쓸 수 없어요'); next(); return; }
          api.ownerMediaUpload(shopId, enc.dataUrl, { mime: enc.mime, kind: 'photo', name: file.name || '' }).then(function (r) {
            if (r && r.ok && r.url) {
              var secNow = curOwnerSec(); var arr = secPhotos(secNow);
              if (arr.length < 10) arr.push(String(r.url));
              secNow.photos = arr;
              paintSecThumbs();
              next();
            } else {
              setSecProg('');
              toast('섹션 사진을 올리지 못했어요 · ' + ((r && (r.message || r.error)) ? String(r.message || r.error) : '업로드에 실패했어요'));
              next();
            }
          }, function () { setSecProg(''); toast('섹션 사진을 올리지 못했어요 · 인터넷 연결을 확인해 주세요'); next(); });
        });
      }
      next();
    } catch (e) { setSecProg(''); toast('섹션 사진을 올리지 못했어요'); }
  }
  /* [이미 올린 사진에서 고르기] 후보 — 현재 가게의 대표/갤러리/소개글/다른 섹션 사진 고유 URL */
  function collectShopMedia() {
    var O = OState(); var f = (O && O.form) || {}; var s = (O && O.shop) || {};
    var out = [], seen = {};
    function add(u) {
      u = String(u == null ? '' : u).replace(/^\s+|\s+$/g, ''); if (!u) return;
      if (u.length > 500000) return;
      if (!/^(https?:\/\/|\/media\/|\/\/|data:image\/)/i.test(u)) return;
      if (seen[u]) return; seen[u] = 1; out.push(u);
    }
    add(f.cover); add(s.cover);
    var ph = Array.isArray(f.photos) ? f.photos : (Array.isArray(s.photos) ? s.photos : []); for (var i = 0; i < ph.length; i++) add(ph[i]);
    function addBlocks(bl) { if (!Array.isArray(bl)) return; for (var j = 0; j < bl.length; j++) { var b = bl[j] || {}; if (b.type === 'photo') add(b.url); else if (b.url && /photo|image/i.test(String(b.type || ''))) add(b.url); } }
    addBlocks(f.introBlocks); addBlocks(s.introBlocks);
    var secs = Array.isArray(f.sections) ? f.sections : []; 
    for (var k = 0; k < secs.length; k++) { var sp = (secs[k] && secs[k].photos) || []; for (var z = 0; z < sp.length; z++) add(sp[z]); }
    return out;
  }
  function paintPickModal() {
    try {
      var sec = curOwnerSec(); var ps = secPhotos(sec);
      var box = el('v398PickGrid'); if (!box) return;
      var cands = collectShopMedia();
      if (!cands.length) { box.innerHTML = '<div class="v398PickEmpty">아직 올린 사진이 없어요 · [새로 올리기]로 먼저 사진을 올려 주세요</div>'; return; }
      var h = '';
      for (var i = 0; i < cands.length; i++) {
        var u = cands[i]; var on = ps.indexOf(u) >= 0;
        h += '<button type="button" class="v398PickItem' + (on ? ' on' : '') + '" data-v398-pick="1" data-url="' + esc(u) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
          '<img src="' + esc(resolveMediaUrl(u)) + '" alt="올린 사진 ' + (i + 1) + '" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}">' +
          '<span class="v398PickCheck" aria-hidden="true">' + (on ? '✓' : '') + '</span></button>';
      }
      box.innerHTML = h;
      var cnt = el('v398PickCnt'); if (cnt) cnt.textContent = ps.length + '/10 선택됨';
    } catch (e) { }
  }
  function openPickModal() {
    try {
      var m = el('v398PickModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v398PickModal'; m.className = 'v398PickWrap'; m.hidden = true;
        m.innerHTML = '<div class="v398PickCard" role="dialog" aria-modal="true" aria-label="이미 올린 사진에서 고르기">' +
          '<div class="v398PickHead"><b>이미 올린 사진에서 고르기</b><span id="v398PickCnt">0/10 선택됨</span><button type="button" class="v398PickX" id="v398PickClose" aria-label="닫기">✕</button></div>' +
          '<div class="v398PickNote">가게 대표·갤러리·소개글·다른 섹션에 이미 올라간 사진을 그대로 써서 용량을 아껴요 · 탭해서 고르거나 빼요 (최대 10장)</div>' +
          '<div class="v398PickGrid" id="v398PickGrid"></div>' +
          '<button type="button" class="v381BtnPri" id="v398PickDone" style="width:100%;min-height:44px">완료</button></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) m.hidden = true; } catch (e0) { } }, false);
      }
      paintPickModal();
      m.hidden = false;
    } catch (e) { }
  }

  /* =====================================================================
     95번 — 유저: 섹션 사진 쇼케이스 + 독립 스크롤 + 글 접힘 애니메이션
     ===================================================================== */
  var SH = { lastShop: '', lastSec: '', lastIdx: -1, collapsed: false, dir: '', dirSec: '', dirAt: 0 };
  function sectionById(shop, id) {
    var secs = (shop && Array.isArray(shop.sections)) ? shop.sections : [];
    for (var i = 0; i < secs.length; i++) if (secs[i] && secs[i].enabled !== false && String(secs[i].id || '') === String(id || '')) return { sec: secs[i], idx: i };
    for (var j = 0; j < secs.length; j++) if (secs[j] && secs[j].enabled !== false) return { sec: secs[j], idx: j };
    return null;
  }
  window.v398SecShowHtml = function (shop, dSecId) {
    try {
      var f = sectionById(shop, dSecId); if (!f) return '';
      var sec = f.sec;
      var rawPhotos = Array.isArray(sec.photos) ? sec.photos : [];
      var photos = [];
      for (var i = 0; i < rawPhotos.length && photos.length < 10; i++) { var u = String(rawPhotos[i] == null ? '' : rawPhotos[i]).replace(/^\s+|\s+$/g, ''); if (u) photos.push(u); }
      if (!photos.length) { return ''; }
      var desc = String(sec.description == null ? '' : sec.description).slice(0, 500);
      var key = String(shop.shopId || ''); var sid = String(sec.id || '');
      var cls = 'v398SecShow'; var dir = 'none';
      if (SH.lastSec && SH.lastSec !== sid && SH.lastShop === key) {
        dir = (f.idx >= SH.lastIdx) ? 'left' : 'right';
        cls += (dir === 'left') ? ' v398SlideLeft' : ' v398SlideRight';
        SH.collapsed = false;
        SH.dir = dir; SH.dirSec = sid; SH.dirAt = (new Date()).getTime();
      } else if (SH.lastSec !== sid) {
        SH.collapsed = false; SH.dir = ''; SH.dirSec = ''; SH.dirAt = 0;
      } else if (SH.dirSec === sid && SH.dir && ((new Date()).getTime() - SH.dirAt) < 1600) {
        /* 같은 섹션으로 다시 그려질 때(시간표 로딩 등) 방금 바꾼 슬라이드 방향 유지 */
        dir = SH.dir;
        cls += (dir === 'left') ? ' v398SlideLeft' : ' v398SlideRight';
      }
      SH.lastShop = key; SH.lastSec = sid; SH.lastIdx = f.idx;
      var h = '<div class="' + cls + '" id="v398SecShow" data-sec="' + esc(sid) + '" data-idx="' + f.idx + '" data-dir="' + dir + '" data-collapsed="' + (SH.collapsed ? '1' : '0') + '">';
      h += '<div class="v398SecStage">';
      h += '<div class="v398SecPhotos" id="v398SecPhotos" tabindex="0" aria-label="' + esc(sec.name || '섹션') + ' 사진">';
      for (var k = 0; k < photos.length; k++) h += '<img class="v398SecPhoto" src="' + esc(resolveMediaUrl(photos[k])) + '" alt="' + esc((sec.name || '섹션') + ' 사진 ' + (k + 1)) + '" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}">';
      h += '</div>';
      h += '<div class="v398SecHint" id="v398SecHint">사진을 위로 올리면 섹션 글이 접혀요</div>';
      h += '</div>';
      if (desc) {
        h += '<div class="v398SecDescWrap" id="v398SecDescWrap"><div class="v398SecDescTtl"><b>' + esc(sec.name || '섹션') + '</b><span>섹션 안내</span></div>' +
          '<div class="v398SecDesc" id="v398SecDesc">' + esc(desc).replace(/\n/g, '<br>') + '</div></div>';
      }
      h += '</div>';
      return h;
    } catch (e) { return ''; }
  };
  function setShowCollapsed(on) {
    try {
      var show = el('v398SecShow'); if (!show) return false;
      SH.collapsed = !!on;
      show.classList.toggle('v398Collapsed', !!on);
      show.setAttribute('data-collapsed', on ? '1' : '0');
      var hint = el('v398SecHint');
      if (hint) hint.textContent = on ? '글이 접혔어요 · 사진을 내리거나 섹션 탭을 누르면 펼쳐져요' : '사진을 위로 올리면 섹션 글이 접혀요';
      return true;
    } catch (e) { return false; }
  }
  function bindShow(show) {
    try {
      if (!show || show.getAttribute('data-v398-bound') === '1') return;
      show.setAttribute('data-v398-bound', '1');
      var photos = el('v398SecPhotos');
      if (photos) {
        var sy = 0;
        photos.addEventListener('scroll', function () { try { if (photos.scrollTop > 8) setShowCollapsed(true); } catch (e0) { } }, false);
        photos.addEventListener('touchstart', function (ev) { try { sy = ev.touches[0].clientY; } catch (e0) { } }, false);
        photos.addEventListener('touchmove', function (ev) { try { var dy = sy - ev.touches[0].clientY; if (dy > 24) setShowCollapsed(true); else if (dy < -24) setShowCollapsed(false); } catch (e0) { } }, false);
        photos.addEventListener('wheel', function (ev) { try { if (ev.deltaY > 6) setShowCollapsed(true); else if (ev.deltaY < -6) setShowCollapsed(false); } catch (e0) { } }, false);
      }
      show.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target;
          if (tg && tg.closest && tg.closest('[data-v381-bk="dSec"]')) { setShowCollapsed(false); return; }
          if (tg && tg.closest && tg.closest('#v398SecPhotos') && SH.collapsed) setShowCollapsed(false);
        } catch (e0) { }
      }, false);
    } catch (e) { }
  }
  window.v398EnhanceDetail = function () {
    try {
      var d = el('v386Detail'); if (!d) return;
      var show = el('v398SecShow');
      if (show) {
        d.classList.add('v398HasShow');
        var tabs = el('v396SecTabs'); if (tabs) tabs.classList.add('v398SecTabsDock');
        if (SH.collapsed) show.classList.add('v398Collapsed'); else show.classList.remove('v398Collapsed');
        bindShow(show);
      } else { d.classList.remove('v398HasShow'); }
    } catch (e) { }
  };

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v398UxCss')) return;
      var st = document.createElement('style'); st.id = 'v398UxCss';
      st.textContent =
        /* 93번 글씨체 */
        '.v398FontBox{margin:0 0 12px;padding:10px 11px;border:1.5px solid var(--line,#D1D5DB);border-radius:14px;background:var(--bg,#F8FAFC)}' +
        '.v398FontBox>b{display:block;margin:0 0 7px;font-size:13px;font-weight:900;color:var(--ink,#111318)}' +
        '.v398FontSeg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}' +
        '.v398SheetFontBox{margin:0}' +
        '.v398FontCount{margin-left:6px;font-size:11px;font-weight:800;color:#B45309}' +
        '.v398FontPick{display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;min-height:46px;padding:0 14px;border-radius:12px;border:1.5px solid var(--line,#D1D5DB);background:var(--bg,#fff);color:inherit;font-size:15px;font-weight:800;cursor:pointer;box-sizing:border-box}' +
        '.v398FontPick i{font-style:normal;font-size:13px;opacity:.7}' +
        '.v398FontPick[aria-expanded="true"]{border-color:#F59E0B}' +
        '.v398FontList{margin-top:8px;max-height:288px;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;display:flex;flex-direction:column;gap:4px;padding:6px;border-radius:12px;border:1.5px solid var(--line,#D1D5DB);background:var(--bg,#fff)}' +
        '.v398FontList[hidden]{display:none!important}' +
        '.v398FontOpt{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:42px;padding:0 12px;border-radius:9px;border:1.5px solid transparent;background:transparent;color:inherit;font-size:14px;font-weight:700;text-align:left;cursor:pointer}' +
        '.v398FontOpt.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03;font-weight:900}' +
        'html[data-theme="dark"] .v398FontOpt.on{background:#4a3506;color:#fde68a}' +
        '.v398FontOptOn{opacity:0;font-size:13px}' +
        '.v398FontOpt.on .v398FontOptOn{opacity:1}' +
        '.v398FontBtn{min-height:42px;padding:0 4px;border-radius:11px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-size:13px;font-weight:800;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v398FontBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03;font-weight:900}' +
        'html[data-theme="dark"] .v398FontBtn.on{background:#4a3506;color:#fde68a}' +
        /* 94번 하루 종일 */
        '.v398AllDayOwner{margin:0 0 10px;padding:10px 12px;border-radius:14px;border:1.5px solid #F59E0B;background:rgba(255,212,59,.14)}' +
        'html[data-theme="dark"] .v398AllDayOwner{background:#3a2f06;border-color:#B8860B}' +
        '.v398AllDaySw{display:flex;align-items:flex-start;gap:10px;cursor:pointer}' +
        '.v398AllDaySw input{position:absolute;opacity:0;width:1px;height:1px;pointer-events:none}' +
        '.v398AllDayTrack{flex:none;position:relative;width:46px;height:26px;margin-top:1px;border-radius:999px;background:rgba(128,128,128,.35);transition:background .2s}' +
        '.v398AllDayTrack:after{content:"";position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.25);transition:transform .2s}' +
        '.v398AllDaySw input:checked+.v398AllDayTrack{background:#F59E0B}' +
        '.v398AllDaySw input:checked+.v398AllDayTrack:after{transform:translateX(20px)}' +
        '.v398AllDayTxt{display:flex;flex-direction:column;gap:2px;min-width:0}' +
        '.v398AllDayTxt b{font-size:14px;font-weight:900;line-height:1.35;word-break:keep-all}' +
        '.v398AllDayTxt small{font-size:11.5px;font-weight:700;color:#6B7280;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v398AllDayTxt small{color:#AAB3C2}' +
        '.v398AllDayNote{margin:8px 0 6px;padding:10px 12px;border-radius:12px;border:1.5px solid #10B981;background:rgba(16,185,129,.12);color:#065F46;font-size:13px;font-weight:900;line-height:1.5;word-break:keep-all;text-align:center}' +
        'html[data-theme="dark"] .v398AllDayNote{background:#063a2b;color:#a7f3d0;border-color:#059669}' +
        '.v398ClosedNote{margin:8px 0 6px;padding:10px 12px;border-radius:12px;border:1.5px solid #DC2626;background:#FEF2F2;color:#991B1B;font-size:13px;font-weight:900;line-height:1.5;text-align:center}' +
        'html[data-theme="dark"] .v398ClosedNote{background:#3a1414;color:#fecaca;border-color:#B91C1C}' +
        '.v398AllDayTag{font-style:normal;color:#047857;font-weight:900}' +
        'html[data-theme="dark"] .v398AllDayTag{color:#6ee7b7}' +
        '.v386CtaBook.v398Disabled,.v386CtaBook:disabled{opacity:.45;filter:grayscale(.5);pointer-events:none}' +
        /* 95번 섹션 사진 (오너) */
        '.v398SecExtra{margin:8px 0 4px;padding:10px 10px 8px;border-radius:14px;border:1.5px solid rgba(128,128,128,.25);background:rgba(128,128,128,.05);display:flex;flex-direction:column;gap:8px}' +
        '.v398SecPhotosHead{display:flex;align-items:center;justify-content:space-between;margin-bottom:5px}' +
        '.v398SecPhotosHead b{font-size:13.5px;font-weight:900}' +
        '.v398SecPhotosHead span{font-size:12px;font-weight:900;color:#B45309}' +
        '.v398SecThumbs{display:flex;gap:8px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:2px 1px 6px;scrollbar-width:none}' +
        '.v398SecThumbs::-webkit-scrollbar{display:none}' +
        '.v398Thumb{flex:0 0 auto;position:relative;width:88px;display:flex;flex-direction:column;gap:3px}' +
        '.v398Thumb img{display:block;width:88px;height:88px;object-fit:cover;border-radius:10px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.1)}' +
        '.v398ThumbOps{display:flex;gap:3px;justify-content:center}' +
        '.v398ThumbBtn{flex:1 1 0;min-height:26px;padding:0;border-radius:7px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
        '.v398ThumbBtn.del{color:#B91C1C;border-color:rgba(185,28,28,.4)}' +
        '.v398ThumbBtn:disabled{opacity:.3}' +
        '.v398ThumbEmpty{width:100%;padding:14px 8px;border-radius:10px;border:1.5px dashed rgba(128,128,128,.35);font-size:12px;font-weight:700;color:#6B7280;text-align:center;line-height:1.5}' +
        '.v398SecPhotoBtns{display:flex;gap:6px;margin-top:2px}' +
        '.v398SecPhotoBtn{flex:1 1 0;min-height:40px;padding:0 6px;font-size:12.5px}' +
        '.v398SecProg{margin-top:4px;font-size:12.5px;font-weight:900;color:#B45309}' +
        'html[data-theme="dark"] .v398SecProg{color:#fde68a}' +
        '.v398SecExtra textarea{width:100%;box-sizing:border-box;min-height:60px;padding:8px 10px;border-radius:11px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14.5px;line-height:1.5;resize:vertical}' +
        /* 95번 고르기 모달 */
        '.v398PickWrap{position:fixed;inset:0;z-index:100200;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.5)}' +
        '.v398PickWrap[hidden]{display:none!important}' +
        '.v398PickCard{width:100%;max-width:480px;max-height:82vh;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:10px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v398PickCard{background:#1C2028;color:#F2F4F8}' +
        '.v398PickHead{display:flex;align-items:center;gap:8px}' +
        '.v398PickHead b{flex:1;min-width:0;font-size:16px;font-weight:900}' +
        '.v398PickHead span{font-size:12px;font-weight:900;color:#B45309;white-space:nowrap}' +
        '.v398PickX{flex:none;width:34px;height:34px;border-radius:50%;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v398PickNote{font-size:12px;font-weight:700;color:#6B7280;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v398PickNote{color:#AAB3C2}' +
        '.v398PickGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;overflow-y:auto;-webkit-overflow-scrolling:touch;max-height:46vh;padding:2px}' +
        '.v398PickEmpty{grid-column:1/-1;padding:22px 8px;text-align:center;font-size:13px;font-weight:700;color:#6B7280;border:1.5px dashed rgba(128,128,128,.35);border-radius:12px}' +
        '.v398PickItem{position:relative;aspect-ratio:1/1;padding:0;border-radius:11px;border:2.5px solid transparent;overflow:hidden;background:rgba(128,128,128,.12);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v398PickItem img{display:block;width:100%;height:100%;object-fit:cover}' +
        '.v398PickItem.on{border-color:#F59E0B}' +
        '.v398PickCheck{position:absolute;right:5px;top:5px;min-width:22px;height:22px;border-radius:999px;background:rgba(0,0,0,.5);color:#fff;font-size:13px;font-weight:900;line-height:22px;text-align:center}' +
        '.v398PickItem.on .v398PickCheck{background:#F59E0B;color:#2B1D00}' +
        /* 95번 유저 상세 쇼케이스 */
        '#v386Detail.v398HasShow .v386SegTabs{position:static}' +
        '#v386Detail.v398HasShow #v396SecTabs{position:sticky;top:0;z-index:12;background:#fff;padding:8px 2px;margin:0;border-bottom:1px solid rgba(128,128,128,.18)}' +
        'html[data-theme="dark"] #v386Detail.v398HasShow #v396SecTabs{background:#16191F}' +
        '.v398SecShow{margin:8px 0 4px;border-radius:16px;overflow:hidden;border:1.5px solid rgba(128,128,128,.2);background:rgba(128,128,128,.05);animation:v398ShowIn .34s cubic-bezier(.22,.8,.3,1) both}' +
        '.v398SecShow.v398SlideLeft{animation-name:v398SlideInRight}' +
        '.v398SecShow.v398SlideRight{animation-name:v398SlideInLeft}' +
        '@keyframes v398ShowIn{0%{opacity:.4}100%{opacity:1}}' +
        '@keyframes v398SlideInRight{0%{opacity:0;transform:translateX(26px)}100%{opacity:1;transform:translateX(0)}}' +
        '@keyframes v398SlideInLeft{0%{opacity:0;transform:translateX(-26px)}100%{opacity:1;transform:translateX(0)}}' +
        '.v398SecStage{position:relative}' +
        '.v398SecPhotos{height:230px;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;display:flex;flex-direction:column;align-items:center;gap:6px;padding:6px 6px 0;box-sizing:border-box;scroll-snap-type:y proximity;transition:height .38s cubic-bezier(.22,.8,.3,1);background:rgba(0,0,0,.04)}' +
        '.v398SecShow.v398Collapsed .v398SecPhotos{height:340px}' +
        /* v405: 섹션 사진 좌우 대칭 정가운데 정렬 + 원본 비율과 관계없이 4:3 액자로 높이 통일(object-fit cover · object-position center) */
        '.v398SecPhoto,.v398SecPhotos .v398SecPhoto{display:block;flex:0 0 auto;width:100%!important;max-width:100%!important;margin:0 auto!important;box-sizing:border-box;aspect-ratio:4/3;height:auto!important;max-height:none!important;object-fit:cover!important;object-position:center!important;border-radius:12px;scroll-snap-align:start}' +
        '.v398SecHint{padding:6px 10px 8px;text-align:center;font-size:11.5px;font-weight:800;color:#6B7280;line-height:1.4}' +
        'html[data-theme="dark"] .v398SecHint{color:#AAB3C2}' +
        '.v398SecDescWrap{overflow:hidden;max-height:170px;opacity:1;margin-top:0;transition:max-height .4s cubic-bezier(.22,.8,.3,1),opacity .3s ease,margin-top .35s ease,padding .35s ease}' +
        '.v398SecDescTtl{display:flex;align-items:baseline;gap:6px;padding:2px 12px 4px}' +
        '.v398SecDescTtl b{font-size:14.5px;font-weight:900}' +
        '.v398SecDescTtl span{font-size:11.5px;font-weight:800;color:#B45309}' +
        '.v398SecDesc{max-height:112px;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:0 12px 12px;font-size:14px;line-height:1.65;font-weight:600;word-break:keep-all;white-space:normal}' +
        '.v398SecShow.v398Collapsed .v398SecDescWrap{max-height:0;opacity:0;margin-top:-6px;pointer-events:none}' +
        /* 99번 이미지 실패 플레이스홀더 */
        '.v398ImgPh{display:flex;align-items:center;justify-content:center;min-height:64px;width:100%;padding:8px;box-sizing:border-box;border-radius:10px;border:1.5px dashed rgba(128,128,128,.4);background:rgba(128,128,128,.08);color:#6B7280;font-size:11.5px;font-weight:800;text-align:center;line-height:1.4;cursor:pointer}' +
        /* 98번 [+ 가게 추가] */
        '#v393BranchAdd.v397HeadAdd{width:auto!important;min-width:0!important;height:30px!important;padding:0 8px!important;border-radius:999px!important;font-size:11px!important;font-weight:900!important;line-height:1!important;letter-spacing:-.2px;white-space:nowrap!important;display:inline-flex!important;align-items:center;justify-content:center!important}' +
        '@media(max-width:380px){#v393BranchAdd.v397HeadAdd{padding:0 6px!important;font-size:10.5px!important}.v397RoleBtn{padding:0 6px!important;font-size:11px!important}.v397LockBtn,.v381Head .v381X{width:30px!important;height:30px!important}}' +
        /* 97번 HoneyWay 홈 여행자 커뮤니티 숨김 */
        '#ch3App.v395BookHome #v366CommBtn{display:none!important}' +
        ffCss();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var fpk = tg.closest('[data-v398-ffpick]');
      if (fpk) {
        ev.preventDefault(); ev.stopPropagation();
        var flst = fpk.parentNode ? fpk.parentNode.querySelector('.v398FontList') : null;
        if (flst) { var wasOpen = !flst.hidden; closeFontLists(); if (wasOpen) return; flst.hidden = false; fpk.setAttribute('aria-expanded', 'true'); }
        return;
      }
      var ff = tg.closest('[data-v398-ff]');
      if (ff) { ev.preventDefault(); ev.stopPropagation(); applyFontFamily(ff.getAttribute('data-v398-ff'), true, false); closeFontLists(); return; }
      if (tg.closest('#v398SecPhotoUpload')) { ev.preventDefault(); ev.stopPropagation(); var fi = el('v398SecPhotoFile'); if (fi) { try { fi.value = ''; } catch (e0) { } fi.click(); } return; }
      if (tg.closest('#v398SecPhotoPick')) { ev.preventDefault(); ev.stopPropagation(); openPickModal(); return; }
      if (tg.closest('#v398PickClose') || tg.closest('#v398PickDone')) { ev.preventDefault(); ev.stopPropagation(); var pm = el('v398PickModal'); if (pm) pm.hidden = true; return; }
      var pk = tg.closest('[data-v398-pick]');
      if (pk) {
        ev.preventDefault(); ev.stopPropagation();
        var url = String(pk.getAttribute('data-url') || ''); var sec = curOwnerSec(); if (!sec || !url) return;
        var ps = secPhotos(sec); var at = ps.indexOf(url);
        if (at >= 0) ps.splice(at, 1);
        else if (ps.length >= 10) { toast('섹션 사진은 최대 10장까지예요'); return; }
        else ps.push(url);
        sec.photos = ps;
        /* v398: 목록 전체를 다시 그리지 않고 탭한 항목만 갱신(스크롤·탭 위치 유지 · 연속 선택) */
        try {
          var nowOn = ps.indexOf(url) >= 0;
          pk.classList.toggle('on', nowOn);
          pk.setAttribute('aria-pressed', nowOn ? 'true' : 'false');
          var ck = pk.querySelector('.v398PickCheck'); if (ck) ck.textContent = nowOn ? '✓' : '';
          var cnt2 = el('v398PickCnt'); if (cnt2) cnt2.textContent = ps.length + '/10 선택됨';
        } catch (ePK) { }
        paintSecThumbs();
        return;
      }
      var phb = tg.closest('[data-v398-ph]');
      if (phb) {
        ev.preventDefault(); ev.stopPropagation();
        if (phb.disabled) return;
        var sec2 = curOwnerSec(); if (!sec2) return;
        var ps2 = secPhotos(sec2); var i = Number(phb.getAttribute('data-i')) || 0;
        var act = String(phb.getAttribute('data-v398-ph') || '');
        if (act === 'del') { if (i >= 0 && i < ps2.length) ps2.splice(i, 1); }
        else if (act === 'left' && i > 0) { var t = ps2[i - 1]; ps2[i - 1] = ps2[i]; ps2[i] = t; }
        else if (act === 'right' && i < ps2.length - 1) { var t2 = ps2[i + 1]; ps2[i + 1] = ps2[i]; ps2[i] = t2; }
        sec2.photos = ps2; paintSecThumbs();
        return;
      }
      /* 섹션 탭 클릭 → 접힘 해제 */
      if (tg.closest('[data-v381-bk="dSec"]')) { SH.collapsed = false; try { setTimeout(function () { if (window.v398EnhanceDetail) window.v398EnhanceDetail(); }, 30); } catch (e2) { } }
      try { if (tg.closest('[data-open-set], #settingsBtn, #v385SetBtn, #ch3SetBtn')) ensureFontBox(); } catch (e3) { }
    } catch (e) { }
  }
  function onDocInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.id) return;
      if (tg.id === 'v398SecDesc') { var sec = curOwnerSec(); if (sec) sec.description = String(tg.value || '').slice(0, 500); return; }
    } catch (e) { }
  }
  function onDocChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.id) return;
      if (tg.id === 'v398SecPhotoFile') { var fl = tg.files; uploadSectionFiles(fl); return; }
      if (tg.id === 'v398SecAllDay') { var sec = curOwnerSec(); if (!sec) return; var v = String(tg.value || ''); if (v === 'on') sec.allDayUnlimited = true; else if (v === 'off') sec.allDayUnlimited = false; else { try { delete sec.allDayUnlimited; } catch (e0) { sec.allDayUnlimited = undefined; } } return; }
      if (tg.id === 'v398AllDayToggle') { onAllDayShopChange(ev); return; }
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { applyFontFamily(currentFontFamily(), false, true); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { document.addEventListener('input', onDocInput, true); } catch (e3) { }
    try { document.addEventListener('change', onDocChange, true); } catch (e4) { }
    try {
      setInterval(function () {
        try { ensureFontBox(); } catch (e5) { }
        try { var d = el('v386Detail'); if (d && d.getAttribute('data-v398-det') !== '1') { d.setAttribute('data-v398-det', '1'); window.v398EnhanceDetail(); } } catch (e6) { }
      }, 500);
    } catch (e7) { }
    try { setTimeout(function () { ensureFontBox(); window.v398EnhanceDetail(); }, 500); } catch (e8) { }
  }

  window.jb398Ux = {
    version: VERSION, LS_FONT_FAMILY: LS_FONT_FAMILY,
    applyFontFamily: applyFontFamily, currentFontFamily: currentFontFamily, ensureFontBox: ensureFontBox, ensureSheetFontBox: ensureSheetFontBox, ensureFontLink: ensureFontLink,
    resolveMediaUrl: resolveMediaUrl, imgErr: imgErr,
    allDayOn: allDayOn, isClosedDate: isClosedDate, timeText: timeText,
    openPickModal: openPickModal, paintPickModal: paintPickModal, collectShopMedia: collectShopMedia, paintSecThumbs: paintSecThumbs,
    setShowCollapsed: setShowCollapsed, enhanceDetail: window.v398EnhanceDetail,
    /* v407 (실기기 04:29): 섹션 사진 업로드 — shopId 폴백 체인·섹션 보정·초안 자동 저장 경로 */
    curOwnerSec: curOwnerSec, ownerShopIdNow: ownerShopIdNow, uploadSectionFiles: uploadSectionFiles,
    state: function () { return SH; }
  };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
