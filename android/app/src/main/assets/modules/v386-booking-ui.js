/* =====================================================================
   v386 예약 홈 · 가게 상세 UI (클룩 스타일 개편) — modules/v386-booking-ui.js
   ---------------------------------------------------------------------
   ① 예약 홈(목록)
      · 상단 1줄 둥근 검색창(도시·가게 검색) + 우측 지도 / 내 예약 컴팩트 버튼
      · 아이콘 없는 글씨 카테고리 탭 (전체 · 마사지/스파 · 투어/티켓 · 맛집/카페 · 뷰티/네일 · 맞춤정장 · 액티비티 · 기타)
      · 최근 본 가게 가로 썸네일 줄 (localStorage · 0건이면 숨김)
      · 추천 | 주변 | 인기 탭 + 2열 사진 카드 그리드 (16:10 · 도시 배지 · 이름 2줄 · ★ 평점(리뷰수) · 가격 ~부터)
   ② 가게 상세
      · 풀와이드 사진 슬라이더(← · ♡ · 공유 · 갤러리 1/N)
      · 제목 · ★ 평점/후기 · 특징 태그 · 위치(탭 → 지도/길찾기 시트) · 한 줄 소개(펼치기) · PREMIUM 할인권 배너
      · 가게 디지털 명함 버튼(명함 보기 · 지갑 저장 · 공유 · BeeChat 1:1 연결)
      · 고정 섹션 탭바 (옵션 | 이용후기 | 가게 소개 | 안내)
      · 옵션: 날짜 칩(오늘 | 내일 | 날짜 선택) + 가로 옵션 카드 + 포함(✓)/불포함(✕) + 안심 가격 체크 + 아코디언
      · 이용후기 · 가게 소개(introBlocks 풀와이드) · 안내
      · 하단 고정 CTA 바 (왼쪽 금액 · 오른쪽 문의하기 + 바로 예약 / 내 가게는 내 가게 관리)
   · index.html 무증가 — v347-gems v386-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb386Booking) return;
  var VERSION = 386;

  var LS_RECENT = 'jb386_recent_shops_v1';
  var LS_FAV = 'jb386_fav_shops_v1';
  var LS_RECENT_MAX = 8;

  /* 글씨만 있는 카테고리 탭 — 클룩처럼 아이콘을 쓰지 않는다 */
  /* v397 91번: 오너 모드(v381 CATS) ↔ 유저 모드 카테고리 1:1 통일 — 9종 + 전체 */
  var CATS = [
    { k: 'all', label: '전체' },
    { k: 'massage', label: '마사지/스파' },
    { k: 'hotel', label: '호텔 · 숙박' },
    { k: 'tour', label: '투어/티켓' },
    { k: 'food', label: '맛집/카페' },
    { k: 'beauty', label: '뷰티/네일' },
    { k: 'tattoo', label: '타투' },
    { k: 'suit', label: '맞춤정장' },
    { k: 'activity', label: '액티비티' },
    { k: 'etc', label: '기타' }
  ];

  var SVG = {
    search: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>',
    pin: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s6.5-5.6 6.5-11A6.5 6.5 0 0 0 5.5 10c0 5.4 6.5 11 6.5 11z"/><circle cx="12" cy="10" r="2.3"/></svg>',
    ticket: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8.5A1.5 1.5 0 0 1 5.5 7h13A1.5 1.5 0 0 1 20 8.5v1.6a2 2 0 0 0 0 3.8v1.6a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 15.5v-1.6a2 2 0 0 0 0-3.8z"/><path d="M9 10.5h6M9 13.5h4"/></svg>',
    back: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg>',
    heart: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.3a4.3 4.3 0 0 1 7.5 2.5C19.5 15.4 12 20 12 20z"/></svg>',
    heartFill: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.3a4.3 4.3 0 0 1 7.5 2.5C19.5 15.4 12 20 12 20z"/></svg>',
    share: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V4M8 7.5L12 4l4 3.5"/><path d="M5 13v5.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V13"/></svg>',
    card: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5.5" width="18" height="13" rx="2.4"/><circle cx="8.6" cy="11" r="1.9"/><path d="M5.8 16c.5-1.6 1.6-2.4 2.8-2.4s2.3.8 2.8 2.4M13.5 10h4.5M13.5 13.5h3"/></svg>',
    chev: '<svg class="v386Ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>'
  };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function loadJson(k, def) { try { var raw = localStorage.getItem(k); if (raw == null) return def; var o = JSON.parse(raw); return o == null ? def : o; } catch (e) { return def; } }
  function saveJson(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); return true; } catch (e) { return false; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function rmu398(u) { try { if (typeof window.v398ResolveMediaUrl === 'function') return window.v398ResolveMediaUrl(u); } catch (e398r) { } return String(u == null ? '' : u); }

  /* ------------------------------------------------------------------ *
   *  카테고리 분류 — 서버 category 문자열을 8개 탭으로 묶는다
   * ------------------------------------------------------------------ */
  function catGroup(cat) {
    var c = String(cat || '').toLowerCase();
    if (/massage|spa|마사지|스파/.test(c)) return 'massage';
    if (/hotel|hostel|resort|stay|lodging|숙박|호텔|리조트/.test(c)) return 'hotel';
    if (/tour|ticket|투어|티켓/.test(c)) return 'tour';
    if (/food|restaurant|cafe|맛집|카페/.test(c)) return 'food';
    /* v397 91번: 타투는 뷰티와 분리된 독립 카테고리(오너 모드와 1:1) */
    if (/tattoo|타투/.test(c)) return 'tattoo';
    if (/beauty|nail|뷰티|네일/.test(c)) return 'beauty';
    if (/suit|tailor|custom|맞춤|정장/.test(c)) return 'suit';
    if (/activ|sport|water|show|액티비티/.test(c)) return 'activity';
    return 'etc';
  }
  function filterByCat(list, cat) {
    if (!cat || cat === 'all') return list.slice();
    var out = [];
    for (var i = 0; i < list.length; i++) if (catGroup(list[i] && list[i].category) === cat) out.push(list[i]);
    return out;
  }

  /* ------------------------------------------------------------------ *
   *  최근 본 가게 · 찜 — localStorage
   * ------------------------------------------------------------------ */
  function recentList() { var a = loadJson(LS_RECENT, []); return Array.isArray(a) ? a : []; }
  function recentRecord(s, C) {
    try {
      if (!s || !s.shopId) return false;
      var mp = C && C.minPrice ? C.minPrice(s) : null;
      var th = C && C.thumb ? C.thumb(s) : '';
      if (th && String(th).length > 6000) th = '';   /* dataURL 이 크면 저장하지 않음 */
      /* v389 후속: 최근 본 가게 저장 시 cover 도 함께 보존(용량 안전한 URL/데이터만) */
      var cov = String(s.cover || ''); if (cov && cov.length > 6000) cov = '';
      var item = {
        shopId: String(s.shopId), name: String(s.name || ''), city: String(s.region || s.city || ''),
        thumb: th || '', cover: cov, rating: Number(s.ratingAvg || s.rating || 0) || 0,
        reviews: Number(s.ratingCount || s.reviewCount || 0) || 0,
        price: mp ? Number(mp.amount) || 0 : 0, currency: mp ? String(mp.currency || '') : '', at: Date.now()
      };
      var a = recentList().filter(function (x) { return x && String(x.shopId) !== item.shopId; });
      a.unshift(item);
      if (a.length > LS_RECENT_MAX) a = a.slice(0, LS_RECENT_MAX);
      return saveJson(LS_RECENT, a);
    } catch (e) { return false; }
  }
  function favMap() { var o = loadJson(LS_FAV, {}); return (o && typeof o === 'object' && !Array.isArray(o)) ? o : {}; }
  function isFav(id) { return !!favMap()[String(id || '')]; }
  function toggleFav(id) {
    id = String(id || ''); if (!id) return false;
    var m = favMap();
    if (m[id]) { delete m[id]; saveJson(LS_FAV, m); return false; }
    m[id] = Date.now(); saveJson(LS_FAV, m); return true;
  }

  /* ------------------------------------------------------------------ *
   *  홈(목록) — 클룩 홈 스타일 (단, 카테고리는 글씨 탭만)
   * ------------------------------------------------------------------ */
  function sortShops(list, sortBy, C) {
    var a = list.slice();
    function rate(s) { return Number(s.ratingAvg || s.rating || 0) || 0; }
    function rev(s) { return Number(s.ratingCount || s.reviewCount || 0) || 0; }
    if (sortBy === 'pop') {
      a.sort(function (x, y) { return (rev(y) - rev(x)) || (rate(y) - rate(x)); });
    } else if (sortBy === 'near') {
      a.sort(function (x, y) {
        var dx = C && C.distKm ? C.distKm(x) : null, dy = C && C.distKm ? C.distKm(y) : null;
        var nx = (dx == null) ? Infinity : dx, ny = (dy == null) ? Infinity : dy;
        return (nx - ny) || (rate(y) - rate(x));
      });
    } else {
      a.sort(function (x, y) {
        var sc = function (s) { return rate(s) * 2 + Math.log(rev(s) + 1) / Math.LN10 + ((C && C.isOfficial && C.isOfficial(s)) ? 0.3 : 0); };
        return sc(y) - sc(x);
      });
    }
    return a;
  }

  /* ------------------------------------------------------------------ *
   *  v388 65번: 지그재그(메이슨리) 2열 카드 + 제휴·광고 프로모션 카드
   * ------------------------------------------------------------------ */
  var V388_ASPECTS = [0.72, 0.56, 0.84, 0.64];
  var V388_ADVANCE_MS = 3800;
  function promoSlides(city) {
    var c = String(city || '').trim();
    var cq = c || '방콕';
    function kurl(q) {
      try { if (window.jb380 && window.jb380.klook && typeof window.jb380.klook.url === 'function') { var u = window.jb380.klook.url(q); if (u) return u; } } catch (e) { }
      return 'https://www.klook.com/ko/search/result/?query=' + encodeURIComponent(q) + '&aid=150406';
    }
    return [
      { label: '제휴', brand: 'Klook', tone: 'klook', title: cq + ' 투어 · 입장권', desc: '공식 제휴 링크(AID 150406) · 클룩에서 바로 예약해요', cta: '보러가기', url: kurl(cq + ' 투어 티켓'), kind: 'klook' },
      { label: '제휴', brand: 'Klook', tone: 'klook', title: cq + ' 마사지 · 스파', desc: '여행 전 미리 예약하면 기다림 없이 입장해요', cta: '보러가기', url: kurl(cq + ' 마사지 스파'), kind: 'klook' },
      { label: '제휴', brand: 'Klook', tone: 'klook', title: cq + ' 디너크루즈 · 야경 투어', desc: '앱 안에서 바로 열리는 클룩 공식 제휴 링크', cta: '보러가기', url: kurl(cq + ' 디너크루즈'), kind: 'klook' },
      { label: '제휴', brand: 'Klook', tone: 'klook', title: cq + ' 공항 픽업 · eSIM', desc: '공항에서 바로 쓰는 픽업과 유심을 한 번에', cta: '보러가기', url: kurl(cq + ' 공항 픽업 esim'), kind: 'klook' },
      { label: '광고', brand: 'June bee', tone: 'partner', title: '초기 입점 파트너 모집', desc: '사장님이 직접 가게를 등록하면 예약 홈에 바로 보여요', cta: '보러가기', url: '', kind: 'partner' }
    ];
  }
  function adCardHtml(city, adIdx, col) {
    var slides = promoSlides(city);
    var s0 = slides[0];
    var dots = '';
    for (var i = 0; i < slides.length; i++) dots += '<button type="button" class="v388AdDot' + (i === 0 ? ' on' : '') + '" data-v388-ad-dot="' + i + '" aria-label="광고 ' + (i + 1) + '번째"></button>';
    var h = '<div class="v388Ad" data-v388-ad="1" data-ad-idx="' + adIdx + '" data-ad-col="' + col + '" data-v388-city="' + esc(city || '') + '" data-v388-slide="0" data-v388-kind="' + esc(s0.kind) + '" data-v388-url="' + esc(s0.url) + '" data-v388-tone="' + esc(s0.tone) + '">';
    h += '<div class="v388AdInner">';
    h += '<div class="v388AdTop"><span class="v388AdLabel" data-v388-ad-label="1">' + esc(s0.label) + '</span><span class="v388AdCount" data-v388-ad-count="1">1/' + slides.length + '</span></div>';
    h += '<div class="v388AdBody" data-v388-ad-next="1" role="button" tabindex="0">' +
      '<span class="v388AdBrand" data-v388-ad-brand="1">' + esc(s0.brand) + '</span>' +
      '<b class="v388AdTitle" data-v388-ad-title="1">' + esc(s0.title) + '</b>' +
      '<p class="v388AdDesc" data-v388-ad-desc="1">' + esc(s0.desc) + '</p></div>';
    h += '<div class="v388AdDots" data-v388-ad-dots="1">' + dots + '</div>';
    h += '<button type="button" class="v388AdCta" data-v388-ad-cta="1">' + esc(s0.cta) + '</button>';
    h += '</div></div>';
    return h;
  }
  function masonryHtml(list, S, C, favMode) {
    var vw = 390; try { vw = window.innerWidth || 390; } catch (e0) { }
    var colW = Math.max(120, Math.floor((vw - 24 - 9) / 2));
    var city = String((S && S.city) || '').trim();
    if (!city) { for (var ci = 0; ci < list.length; ci++) { var r = String(list[ci].region || list[ci].city || '').trim(); if (r) { city = r; break; } } }
    var c0 = [], c1 = [], h0 = 0, h1 = 0, promoN = 0;
    function pushAd() {
      var col = (promoN % 2 === 0) ? 1 : 0;   /* 첫 광고 오른쪽 → 다음 왼쪽 → 좌우 번갈아 */
      if (col === 0) { c0.push(adCardHtml(city, promoN, 0)); h0 += Math.round(colW * 1.46) + 10; }
      else { c1.push(adCardHtml(city, promoN, 1)); h1 += Math.round(colW * 1.46) + 10; }
      promoN++;
    }
    for (var i = 0; i < list.length; i++) {
      var ar = V388_ASPECTS[i % V388_ASPECTS.length];
      var est = Math.round(colW * ar) + 92;
      if (h0 <= h1) { c0.push(cardHtml(list[i], C, i, !!favMode)); h0 += est + 10; }
      else { c1.push(cardHtml(list[i], C, i, !!favMode)); h1 += est + 10; }
      /* v392: 관심(찜) 모아 보기에서는 찜한 가게 카드만 보여 준다(광고 카드 제외) */
      if (!favMode) { if (i === 0) pushAd(); else if (i % 5 === 0) pushAd(); }
    }
    return '<div class="v388Masonry" id="v381BkShops" data-v388-masonry="1">' +
      '<div class="v388Col" data-col="0">' + c0.join('') + '</div>' +
      '<div class="v388Col" data-col="1">' + c1.join('') + '</div></div>';
  }

  /* v388 64번: 홍보 영상 링크 — YouTube·Shorts(공식 IFrame Embed) / Instagram Reels(보기 버튼 카드) */
  function parsePromoLink(url) {
    var u = String(url || '').trim(); if (!u) return null;
    var m = u.match(/(?:youtube\.com\/shorts\/|youtube\.com\/watch\?[^#]*v=|youtu\.be\/|youtube\.com\/embed\/|youtube\.com\/live\/)([A-Za-z0-9_-]{6,20})/i);
    if (m) {
      var vid = m[1];
      var isShort = /youtube\.com\/shorts\//i.test(u);
      return { kind: isShort ? 'shorts' : 'youtube', id: vid, url: u, embed: 'https://www.youtube.com/embed/' + vid + '?rel=0&playsinline=1&mute=1&loop=1&playlist=' + vid };
    }
    m = u.match(/instagram\.com\/(?:reel|reels)\/([A-Za-z0-9_-]{5,30})/i);
    if (m) return { kind: 'reels', id: m[1], url: u, embed: '' };
    return null;
  }
  function normalizePromoLink(url) {
    var p = parsePromoLink(url);
    if (!p) return null;
    if (p.kind === 'youtube') return { kind: 'youtube', url: 'https://www.youtube.com/watch?v=' + p.id };
    if (p.kind === 'shorts') return { kind: 'shorts', url: 'https://www.youtube.com/shorts/' + p.id };
    return { kind: 'reels', url: 'https://www.instagram.com/reel/' + p.id + '/' };
  }
  function promoLinkHtml(s) {
    var p = parsePromoLink(s && s.promoVideoLink);
    if (!p) return '';
    var h = '<div class="v388PromoVid" id="v388PromoVid" data-v388-promo-kind="' + esc(p.kind) + '">';
    /* v397 82번: 홍보 영상 제목·보조 문구 삭제 — 플레이어만 */
    if (p.kind === 'reels') {
      h += '<a class="v388ReelsBtn" id="v388ReelsBtn" href="' + esc(p.url) + '" data-v388-reels="' + esc(p.url) + '" target="_blank" rel="noopener">릴스 영상 보기</a>';
    } else {
      h += '<div class="v388EmbedBox"><iframe id="v388PromoIframe" src="' + esc(p.embed) + '" title="홍보 영상" loading="lazy" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" style="border:0"></iframe></div>';
    }
    h += '</div>';
    return h;
  }
  function shopClosedToday(s) {
    try {
      if (!s) return false;
      if (String(s.bizStatus || s.businessStatus || '') === 'closed') return true;
      var arr = Array.isArray(s.closedDates) ? s.closedDates : [];
      var d = new Date(); var ds = d.getFullYear() + '-' + (d.getMonth() + 1 < 10 ? '0' : '') + (d.getMonth() + 1) + '-' + (d.getDate() < 10 ? '0' : '') + d.getDate();
      return arr.indexOf(ds) >= 0;
    } catch (e) { return false; }
  }
  function shopCatLabelOf(s, C) {
    s = s || {};
    var lab = String(s.categoryLabel || '').trim();
    if (String(s.category || '') === 'etc' && lab) return lab;
    if (C && typeof C.catLabel === 'function') return C.catLabel(s.category || '');
    return lab || String(s.category || '');
  }
  function cardHtml(s, C, idx, favMode) {
    var th = C.thumb(s), mp = C.minPrice(s), rate = Number(s.ratingAvg || s.rating || 0) || 0, rv = Number(s.ratingCount || s.reviewCount || 0) || 0;
    var city = String(s.region || s.city || '');
    var ar = V388_ASPECTS[(Number(idx) || 0) % V388_ASPECTS.length];
    var h = '<div class="v386Card v388Card' + (favMode ? ' v392FavCard' : '') + '" data-v381-bk="pickShop" data-shop="' + esc(s.shopId) + '" data-v388-ar="' + ar + '" role="button" tabindex="0">';
    h += '<div class="v386CardImg" style="aspect-ratio:1/' + ar + '">' + (th ? '<img src="' + esc(rmu398(th)) + '" alt="" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}">' : '<span class="v386CardPh" aria-hidden="true">' + esc(String(s.name || '가').charAt(0)) + '</span>');
    /* v399 101번: 유저 모드의 초록 [영업 중] 배지 제거 — 오늘이 휴무일 때만 휴무(회색) 배지를 보여 준다 */
    var closedNow = shopClosedToday(s);
    if (closedNow) h += '<span class="v393CardBizBadge closed" data-biz="closed">휴무</span>';
    if (city) h += '<span class="v386CityBadge">' + esc(city) + '</span>';
    /* v392: 관심(찜) 모아 보기 카드 — 하트를 누르면 바로 찜 해제 (카드 클릭은 상세 진입 유지) */
    if (favMode) h += '<button type="button" class="v392CardFav" data-v381-bk="favRemove" data-shop="' + esc(s.shopId) + '" aria-label="관심 해제" title="관심 해제">' + SVG.heartFill + '</button>';
    h += '</div>';
    h += '<div class="v386CardBody">';
    h += '<b class="v386CardName">' + esc(s.name || '') + '</b>';
    /* v393: 기타(etc) 업종 직접 입력명을 카드 메타에 표시 */
    if (String(s.category || '') === 'etc' && String(s.categoryLabel || '').trim()) h += '<div class="v393CardCat" data-cat="etc">' + esc(String(s.categoryLabel).trim()) + '</div>';
    if (rate > 0) h += '<div class="v386CardRate">★ ' + (Math.round(rate * 10) / 10) + ' <span>(' + rv + ')</span></div>';
    else h += '<div class="v386CardRate v386NoRate">아직 후기 없음</div>';
    if (mp) h += '<div class="v386CardPrice"><b>' + esc(C.money(mp.amount, mp.currency)) + '~</b><small>부터</small></div>';
    else h += '<div class="v386CardPrice"><b>가격 문의</b></div>';
    h += '</div></div>';
    return h;
  }

  var CITY_ALIAS = { '방콕': 'bangkok', '파타야': 'pattaya', '치앙마이': 'chiangmai', '푸켓': 'phuket', '다낭': 'danang', '나트랑': 'nhatrang', '하노이': 'hanoi', '호치민': 'hochiminh', '세부': 'cebu', '발리': 'bali', '싱가포르': 'singapore', '도쿄': 'tokyo', '오사카': 'osaka', '후쿠오카': 'fukuoka', '타이베이': 'taipei', '홍콩': 'hongkong', '상하이': 'shanghai', '베이징': 'beijing', '선전': 'shenzhen', '심천': 'shenzhen', '쿠알라룸푸르': 'kualalumpur' };
  /* v394 P1-5: 도시 검색 한·영 별칭 양방향 매칭 — 방콕↔Bangkok, 파타야↔Pattaya, 치앙마이↔Chiang Mai, 푸켓↔Phuket, 다낭↔Da Nang, 나트랑↔Nha Trang, 호치민↔Ho Chi Minh, 하노이↔Hanoi, 발리↔Bali, 도쿄↔Tokyo, 오사카↔Osaka, 서울↔Seoul */
  var CITY_GROUPS = [
    ['bangkok', '방콕'], ['pattaya', '파타야'], ['chiangmai', 'chiang mai', '치앙마이'], ['phuket', '푸켓'],
    ['danang', 'da nang', '다낭'], ['nhatrang', 'nha trang', '나트랑'], ['hochiminh', 'ho chi minh', '호치민'], ['hanoi', '하노이'],
    ['bali', '발리'], ['tokyo', '도쿄'], ['osaka', '오사카'], ['seoul', '서울'], ['cebu', '세부'], ['singapore', '싱가포르'],
    ['kualalumpur', 'kuala lumpur', '쿠알라룸푸르'], ['taipei', '타이베이'], ['hongkong', 'hong kong', '홍콩'], ['shanghai', '상하이'], ['beijing', '베이징'], ['shenzhen', '선전', '심천'], ['fukuoka', '후쿠오카']
  ];
  function cityAliasGroup(q) {
    var qn = String(q || '').trim().toLowerCase().replace(/\s+/g, '');
    if (!qn) return null;
    for (var i = 0; i < CITY_GROUPS.length; i++) {
      for (var j = 0; j < CITY_GROUPS[i].length; j++) {
        if (String(CITY_GROUPS[i][j]).replace(/\s+/g, '') === qn) return CITY_GROUPS[i];
      }
    }
    return null;
  }
  function filterByQuery(list, q) {
    q = String(q || '').trim().toLowerCase(); if (!q) return list;
    var qn = q.replace(/\s+/g, '');
    var grp = cityAliasGroup(q);
    var aliases = [];
    if (grp) for (var gi = 0; gi < grp.length; gi++) aliases.push(String(grp[gi]).replace(/\s+/g, ''));
    var q2 = CITY_ALIAS[q] || CITY_ALIAS[qn] || '';
    return list.filter(function (x) {
      var hay = (String(x.name || '') + ' ' + String(x.region || '') + ' ' + String(x.city || '') + ' ' + String(x.category || '') + ' ' + String(x.country || '')).toLowerCase();
      if (hay.indexOf(q) >= 0) return true;
      var hayN = hay.replace(/\s+/g, '');
      if (hayN.indexOf(qn) >= 0) return true;
      if (q2 && hayN.indexOf(q2) >= 0) return true;
      for (var ai = 0; ai < aliases.length; ai++) { if (aliases[ai] && hayN.indexOf(aliases[ai]) >= 0) return true; }
      return false;
    });
  }
  function homeHtml(S, C) {
    var escF = esc;
    /* v392 69번: 브랜드 HoneyWay · 관심(찜) 모아 보기 — 기기 저장 찜 목록(LS_FAV)과 GET /shops 를 조인 */
    var fmap = favMap();
    var shArr = Array.isArray(S.shops) ? S.shops : [];
    var favAll = [];
    for (var fq = 0; fq < shArr.length; fq++) { if (shArr[fq] && fmap[String(shArr[fq].shopId)]) favAll.push(shArr[fq]); }
    var favN = favAll.length;
    var ownHome = false; try { ownHome = !!(C && typeof C.isOwner === 'function' && C.isOwner()); } catch (eOwn) { }
    if (S && S.preview) ownHome = false;
    var h = '<div class="v386Home' + (ownHome ? ' v396HasOwnerFab' : '') + '" id="v386Home">';
    /* v392: HoneyWay 예약 홈 헤더 타이틀 */
    h += '<div class="v392HomeHead" id="v392HomeHead"><b class="v392HomeTitle" id="v392HomeTitle">HoneyWay</b><small>여행지 가게 예약 · 투어 · 스파 · 맛집</small>' +
      '<button type="button" class="v396FontQuick" id="v396FontQuickBtn" aria-label="글씨 크기 설정" title="글씨 크기">가</button></div>';
    /* 1줄: 검색창 + 지도 + 내 예약 + 관심 */
    h += '<div class="v386Top" id="v385BkTop">' +
      '<label class="v386Search"><span class="v386SearchIco" aria-hidden="true">' + SVG.search + '</span>' +
      '<input type="text" id="v381BkCity" class="v386SearchInput" placeholder="도시·가게 검색" value="' + escF(S.city || '') + '" enterkeyhint="search" aria-label="도시·가게 검색" autocomplete="off"></label>' +
      '<button type="button" class="v386TopBtn' + (S.showMap ? ' on' : '') + '" id="v381BkMapBtn" data-v381-bk="toggleMap" aria-label="지도" title="지도">' + SVG.pin + '<span>지도</span></button>' +
      '<button type="button" class="v386TopBtn" id="v381BkMineBtn" data-v381-bk="mine" aria-label="내 예약" title="내 예약">' + SVG.ticket + '<span>내 예약</span></button>' +
      '<button type="button" class="v386TopBtn v392FavBtn' + (S.favOnly ? ' on' : '') + '" id="v392FavBtn" data-v381-bk="favList" aria-label="관심" title="관심" aria-pressed="' + (S.favOnly ? 'true' : 'false') + '">' + (S.favOnly ? SVG.heartFill : SVG.heart) + '<span>관심</span><em class="v392FavBadge"' + (favN > 0 ? '' : ' hidden') + ' aria-label="관심 가게 수">' + (favN > 99 ? '99+' : String(favN)) + '</em></button>' +
      '</div>';
    /* 카테고리: 아이콘 없는 글씨 탭만 */
    h += '<div class="v386CatTabs" id="v385Cats" role="tablist">';
    for (var c = 0; c < CATS.length; c++) h += '<button type="button" class="v386CatTab' + ((S.cat || 'all') === CATS[c].k ? ' on' : '') + '" data-v381-bk="cat" data-cat="' + CATS[c].k + '" role="tab" aria-selected="' + ((S.cat || 'all') === CATS[c].k ? 'true' : 'false') + '">' + escF(CATS[c].label) + '</button>';
    h += '</div>';
    if (S.showMap) h += C.mapPanel ? C.mapPanel(S) : '';
    /* 최근 본 가게 */
    var rec = recentList();
    if (rec.length) {
      h += '<div class="v386Recent" id="v386Recent"><div class="v386RecentHead"><b>최근 본 가게</b></div><div class="v386RecentRow">';
      for (var r = 0; r < rec.length; r++) {
        var it = rec[r] || {};
        /* v389 후속: 최근 본 가게 썸네일 — S.shops 에서 shopId 로 최신 cover/thumb 을 먼저 찾아 표시, 없으면 저장된 thumb/cover, 마지막에만 첫 글자 */
        var rThumb = '';
        try {
          var shList = S.shops || [];
          for (var si = 0; si < shList.length; si++) { if (shList[si] && String(shList[si].shopId) === String(it.shopId)) { if (C && C.thumb) rThumb = C.thumb(shList[si]) || ''; break; } }
        } catch (eRS) { rThumb = ''; }
        if (!rThumb) rThumb = it.thumb || it.cover || '';
        h += '<button type="button" class="v386RecentCard" data-v381-bk="pickShop" data-shop="' + escF(it.shopId) + '">' +
          '<span class="v386RecentThumb">' + (rThumb ? '<img src="' + escF(rmu398(rThumb)) + '" alt="" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}">' : '<em>' + escF(String(it.name || '가').charAt(0)) + '</em>') + '</span>' +
          '<span class="v386RecentName">' + escF(it.name || '') + '</span>' +
          (it.rating > 0 ? '<small>★ ' + (Math.round(Number(it.rating) * 10) / 10) + '</small>' : '') +
          '</button>';
      }
      h += '</div></div>';
    }
    /* 추천 | 주변 | 인기 */
    var sorts = [['rec', '추천'], ['near', '주변'], ['pop', '인기']];
    h += '<div class="v386SortTabs" id="v386SortTabs" role="tablist">';
    for (var s = 0; s < sorts.length; s++) h += '<button type="button" class="v386SortTab' + ((S.sortBy || 'rec') === sorts[s][0] ? ' on' : '') + '" data-v381-bk="sortTab" data-sort="' + sorts[s][0] + '" role="tab" aria-selected="' + ((S.sortBy || 'rec') === sorts[s][0] ? 'true' : 'false') + '">' + sorts[s][1] + '</button>';
    /* v388 62번: 목록 자동 재조회 + 수동 새로고침 버튼(↻) */
    h += '<button type="button" class="v388RefreshBtn" id="v388RefreshBtn" data-v381-bk="refreshShops" aria-label="새로고침" title="새로고침">↻</button>';
    h += '</div>';
    if (S.shops === null) h += '<div class="v381Empty">업체를 불러오는 중…</div>';
    else {
      var baseList = S.favOnly ? favAll : (S.shops || []);
      var list = filterByCat(baseList, S.cat || 'all');
      list = filterByQuery(list, S.city);
      list = sortShops(list, S.sortBy || 'rec', C);
      if (!list.length) {
        if (S.favOnly && !favN) {
          h += '<div class="v381EmptyBox v392FavEmpty" id="v392FavEmpty"><b>아직 관심 가게가 없어요</b><br>가게 상세 위쪽의 하트를 누르면 관심 가게로 모아 볼 수 있어요' +
            '<div><button type="button" class="v381BtnSm v388RefreshEmpty" id="v392FavEmptyAll" data-v381-bk="favList">전체 가게 보기</button></div></div>';
        } else {
          h += '<div class="v381EmptyBox" id="v381BkEmpty"><b>' + (S.shops.length ? '조건에 맞는 가게가 없어요' : '아직 등록된 업체가 없어요') + '</b><br>' + (S.shops.length ? '다른 카테고리나 검색어로 찾아보세요' : '제휴가 확정된 사장님이 오너 모드에서 가게를 등록하면 여기에 바로 보여요') +
            '<div><button type="button" class="v381BtnSm v388RefreshEmpty" id="v388RefreshEmptyBtn" data-v381-bk="refreshShops">↻ 새로고침</button></div></div>';
        }
      } else {
        /* v388 65번: 지그재그(메이슨리) 2열 + 제휴·광고 카드 슬롯 · v392: 관심 모드에서는 찜 카드만 */
        h += masonryHtml(list, S, C, !!S.favOnly);
      }
    }
    /* v396 ⑥: 오너에게만 HoneyWay 홈 하단 플로팅 2버튼 — [내 가게 관리] + [예약 현황] (클룩 카드 '보러가기' 가리지 않게 하단 여백 확보) */
    if (ownHome) {
      h += '<div class="v396OwnerFab" id="v396OwnerFab" role="group" aria-label="사장님 바로가기">' +
        '<button type="button" class="v396OwnerFabBtn" id="v396HomeManageBtn" data-v381-bk="homeManageMy">내 가게 관리</button>' +
        '<button type="button" class="v396OwnerFabBtn win" id="v396HomeWinBtn" data-v381-bk="homeReserveWin">예약 현황</button></div>';
    }
    h += '</div>';
    return h;
  }

  /* ------------------------------------------------------------------ *
   *  상세 — 클룩 상세 페이지 스타일
   * ------------------------------------------------------------------ */
  function firstIntro(s, C) {
    try {
      if (Array.isArray(s.introBlocks)) {
        for (var i = 0; i < s.introBlocks.length; i++) {
          var b = s.introBlocks[i];
          if (b && (b.type === 'text' || b.type === 'quote') && String(b.text || '').trim()) return String(b.text).replace(/\s+/g, ' ').trim();
        }
        if (s.introBlocks.length && C.blockText) { var t = C.blockText(s.introBlocks); if (t) return t; }
      }
    } catch (e) { }
    return String(s.description || '').replace(/\s+/g, ' ').trim();
  }
  function optionsOf(s) {
    var out = [], secs = (s && Array.isArray(s.sections)) ? s.sections : [];
    for (var i = 0; i < secs.length; i++) {
      var sec = secs[i]; if (!sec || sec.enabled === false) continue;
      var its = sec.items || [];
      for (var j = 0; j < its.length; j++) if (its[j] && its[j].id) out.push({ sec: sec, it: its[j] });
    }
    return out;
  }
  function ymdShort(ds) { var p = String(ds || '').split('-'); if (p.length < 3) return ''; return Number(p[1]) + '/' + Number(p[2]); }
  /* v418 ④(135번): 오늘 날짜에서 이미 지나간 시간 슬롯 판별 (기기 현재 시각 기준) */
  function nowMin418() { var d = new Date(); return d.getHours() * 60 + d.getMinutes(); }
  function slotPast418(dateStr, timeStr, todayStr) {
    if (!todayStr || String(dateStr) !== String(todayStr)) return false;
    var m = String(timeStr || '').match(/^(\d{1,2}):(\d{2})/); if (!m) return false;
    return (Number(m[1]) * 60 + Number(m[2])) <= nowMin418();
  }
  function slotBookable418(sl, dateStr, todayStr, party) {
    if (!sl || sl.open === false || sl.full) return false;
    if (slotPast418(dateStr, sl.time, todayStr)) return false;
    return (Number(sl.remaining) || 0) >= (Number(party) || 1);
  }
  function bookableCount418(S, dateStr, todayStr) {
    var slots = (S.days && S.days[dateStr]) || []; var n = 0;
    for (var i = 0; i < slots.length; i++) if (slotBookable418(slots[i], dateStr, todayStr, S.party)) n++;
    return n;
  }
  function starsHtml(rate) {
    var full = Math.round(Number(rate) || 0), s = '';
    for (var i = 1; i <= 5; i++) s += (i <= full) ? '★' : '☆';
    return s;
  }
  function calendarHtml(S) {
    var closedDates = (S && S.shop && Array.isArray(S.shop.closedDates)) ? S.shop.closedDates : [];
    var today = S._today || '';
    var cm = S.calMonth || (String(today || '').slice(0, 7) + '-01');
    var p = cm.split('-'); var y = Number(p[0]) || 2026, m = (Number(p[1]) || 1) - 1;
    var firstWd = new Date(y, m, 1).getDay(), dim = new Date(y, m + 1, 0).getDate();
    var t0 = today, tMax = S._tmax || '';
    var h = '<div class="v381Cal v386Cal" id="v381BkCal"><div class="v381CalHead"><button type="button" class="v381BtnXs" data-v381-bk="uCalPrev" aria-label="이전 달">◀</button><b>' + y + '년 ' + (m + 1) + '월</b><button type="button" class="v381BtnXs" data-v381-bk="uCalNext" aria-label="다음 달">▶</button></div><div class="v381CalGrid">';
    var WD = ['일', '월', '화', '수', '목', '금', '토'];
    for (var w = 0; w < 7; w++) h += '<span class="v381CalWd">' + WD[w] + '</span>';
    for (var b = 0; b < firstWd; b++) h += '<span class="v381CalBlank"></span>';
    for (var d = 1; d <= dim; d++) {
      var ds = y + '-' + (m + 1 < 10 ? '0' : '') + (m + 1) + '-' + (d < 10 ? '0' : '') + d;
      var slots = (S.days && S.days[ds]) || []; var has = false, avail = false;
      for (var q = 0; q < slots.length; q++) { if (slots[q] && slots[q].open !== false) { if (slotPast418(ds, slots[q].time, today)) continue; has = true; if (!slots[q].full && (Number(slots[q].remaining) || 0) >= (S.party || 1)) avail = true; } }
      var off = (t0 && ds < t0) || (tMax && ds > tMax);
      var isOff = closedDates.indexOf(ds) >= 0;
      if (isOff) avail = false;
      h += '<button type="button" class="v381CalDay' + (ds === S.date ? ' on' : '') + (has && !isOff ? ' has' : '') + (avail ? ' avail' : '') + (isOff ? ' off' : '') + '" data-v381-bk="uDay" data-day="' + ds + '"' + (off ? ' disabled' : '') + '>' + d + (isOff ? '<em class="v393CalOff">휴무</em>' : '') + '</button>';
    }
    h += '</div></div>';
    return h;
  }

  function promoInfoOf(s) {
    try { if (window.jb385Booking && typeof window.jb385Booking.promoDiscountOf === 'function') return window.jb385Booking.promoDiscountOf(s || {}); } catch (e0) { }
    return { on: false, pct: 0, text: '' };
  }
  /* v396 79번: 상세 안내 4단 직접 기입 값 읽기 — 빈 값은 그대로 비워 둔다(고정 기본 문구 없음) */
  function shopCustomInfo(s) {
    s = s || {};
    function lines(v) {
      if (Array.isArray(v)) { var o = []; for (var i = 0; i < v.length; i++) { var t = String(v[i] == null ? '' : v[i]).replace(/^\s*[-•·✓✕]\s*/, '').trim(); if (t) o.push(t); } return o; }
      if (typeof v === 'string') { var a = v.split(/\r?\n/), r = []; for (var j = 0; j < a.length; j++) { var t2 = a[j].replace(/^\s*[-•·✓✕]\s*/, '').trim(); if (t2) r.push(t2); } return r; }
      return [];
    }
    function str(v) { return String(v == null ? '' : v).replace(/\s+/g, ' ').trim(); }
    /* v397(워커 v82 대조): 서버 정확 키 우선 — includedList/excludedList · preCheck{requirements,additionalInfo,restrictions,itemsToBring,accessibility}
       · termsInfo{confirmGuide,cancelRefundGuide} · howToUse{validity,hours,voucherType,meetingInfo} (기존 별칭 폴백 유지) */
    var inc = (s.includedList != null) ? s.includedList : ((s.included != null) ? s.included : ((s.includes != null) ? s.includes : ((s.includedItems != null) ? s.includedItems : [])));
    var exc = (s.excludedList != null) ? s.excludedList : ((s.excluded != null) ? s.excluded : ((s.excludes != null) ? s.excludes : ((s.excludedItems != null) ? s.excludedItems : [])));
    var pc = s.preCheck || s.precheck || s.precheckInfo || {};
    var tm = s.termsInfo || s.terms || {};
    var ht = s.howToUse || s.howto || s.howTo || s.usage || s.usageInfo || {};
    return {
      included: lines(inc), excluded: lines(exc),
      precheck: [
        ['이용요건', str(pc.requirements || pc.requirement || pc.conditions || pc.useRequirements)],
        ['추가정보', str(pc.additionalInfo || pc.extra || pc.additional || pc.extraInfo)],
        ['규정 및 제한사항', str(pc.restrictions || pc.rules || pc.limits || pc.ruleNotes)],
        ['준비물', str(pc.itemsToBring || pc.prepare || pc.preparations || pc.bring || pc.items)],
        ['편의성 · 접근성', str(pc.accessibility || pc.access || pc.accessInfo)]
      ],
      terms: { confirm: str(tm.confirmGuide || tm.confirm || tm.bookingConfirm || tm.confirmation || tm.confirmInfo), refund: str(tm.cancelRefundGuide || tm.refund || tm.refundPolicy || tm.cancelRefund || tm.refundInfo) },
      howto: { validity: str(ht.validity || ht.validPeriod || ht.validityPeriod || ht.valid), hoursExtra: str(ht.hours || ht.hoursExtra || ht.hoursNote || ht.openingHours || ht.enterDeadline), voucher: str(ht.voucherType || ht.voucher || ht.voucherInfo), meeting: str(ht.meetingInfo || ht.meeting || ht.meetingPoint) }
    };
  }
  /* v397 85번: 품목 자체 할인가(discountEnabled + 0 < salePrice < price) — 유저 상세 옵션 카드 표시용 */
  function itemDiscOf(it) {
    it = it || {};
    var on = (it.discountEnabled === true || it.discountEnabled === 'true');
    var pr = Number(it.price) || 0, sp = Number(it.salePrice) || 0;
    if (!(on && !it.quoteOnly && pr > 0 && sp > 0 && sp < pr)) return { on: false, price: pr, sale: sp, pct: Math.round(Number(it.discountPct) || 0) };
    return { on: true, price: pr, sale: Math.round(sp), pct: Math.round(Number(it.discountPct) || 0) };
  }
  function itemDiscHtml(it, C) {
    var d = itemDiscOf(it);
    if (!d.on) return '';
    return '<span class="v397DiscWrap" data-disc-applied="1"><s class="v397Orig">' + esc(C.money(d.price, it.currency)) + '</s> <b class="v397SaleAmt">' + esc(C.money(d.sale, it.currency)) + '</b>' + (d.pct > 0 ? ' <em class="v397DiscBadge">' + d.pct + '% 할인</em>' : '') + '</span>';
  }
  function discMoney(C, amount, cur, pct) {
    var n = Math.round((Number(amount) || 0) * (100 - Math.max(0, Math.min(90, Number(pct) || 0))) / 100);
    return C.money(n, cur);
  }
  function detailHtml(S, C) {
    var s = C.withLocal(S.shop || {});
    var photos = (Array.isArray(s.photos) ? s.photos : []).filter(function (x) { return !!x; });
    if (!photos.length && s.cover) photos = [s.cover];
    /* v388 60번: 대표 사진(cover)을 갤러리 첫 장으로 고정 */
    var coverUrl = String(s.cover || '');
    if (coverUrl) {
      var ci0 = -1; for (var cix = 0; cix < photos.length; cix++) if (photos[cix] === coverUrl) { ci0 = cix; break; }
      if (ci0 > 0) { photos.splice(ci0, 1); photos.unshift(coverUrl); }
    }
    /* v388 64번: 짧은 MP4(promoVideo)는 대표 사진 다음 슬라이드로 — 로고·프레임 없이 자동 반복 재생 */
    var promoVid = String(s.promoVideo || '');
    if (promoVid && promoVid.indexOf('data:video/') !== 0 && !/^https?:\/\//i.test(promoVid)) promoVid = '';
    var slides = [];
    for (var pi = 0; pi < photos.length; pi++) slides.push({ k: 'img', src: photos[pi] });
    if (promoVid) slides.splice(Math.min(1, slides.length), 0, { k: 'vid', src: promoVid });
    if (!slides.length) slides.push({ k: 'ph' });
    var today = C.today(), tomorrow = C.addDays(today, 1);
    S._today = today; S._tmax = C.addDays(today, 30);
    var closedDates = Array.isArray(s.closedDates) ? s.closedDates : [];
    var secs = (s.sections || []).filter(function (x) { return x && x.enabled !== false; });
    var opts = optionsOf(s);
    var sel = null;
    for (var oi = 0; oi < opts.length; oi++) if (opts[oi].it.id === S.itemId) { sel = opts[oi]; break; }
    /* v396 ⑤: 섹션이 2개 이상이면 상단 섹션 탭/칩으로 모든 섹션 품목을 전환해 보여 준다 */
    var dSecId = String(S.detailSecId || '');
    var dSecOk = false; for (var ds0 = 0; ds0 < secs.length; ds0++) if (String(secs[ds0].id || '') === dSecId) { dSecOk = true; break; }
    if (!dSecOk) dSecId = '';
    if (!dSecId && sel && sel.sec) dSecId = String(sel.sec.id || '');
    if (!dSecId && secs.length) dSecId = String(secs[0].id || '');
    if (secs.length > 1 && dSecId) {
      var fopts = [];
      for (var fo = 0; fo < opts.length; fo++) if (opts[fo].sec && String(opts[fo].sec.id || '') === dSecId) fopts.push(opts[fo]);
      if (fopts.length) {
        opts = fopts;
        var selIn = false; for (var si5 = 0; si5 < opts.length; si5++) if (opts[si5].it.id === S.itemId) { selIn = true; break; }
        if (!selIn) { sel = opts[0]; try { S.itemId = sel.it.id; } catch (eSel5) { } }
      }
    }
    var mine = !S.preview && C.isMyShop && C.isMyShop(s.shopId);
    var rate = Number(s.ratingAvg || s.rating || 0) || 0, rc = Number(s.ratingCount || s.reviewCount || 0) || 0;
    var fav = C.isFav(s.shopId);
    var photosN = slides.length;
    var idx = Math.max(0, Math.min(photosN - 1, Number(S.photoIdx) || 0));
    var mp = C.minPrice(s);
    /* v398 94번: 현재 섹션의 하루 종일 · 시간/인원 제한 없음 여부 + 휴무일 */
    var secNow398 = null; for (var sn398 = 0; sn398 < secs.length; sn398++) if (String(secs[sn398].id || '') === dSecId) { secNow398 = secs[sn398]; break; }
    if (!secNow398 && secs.length) secNow398 = secs[0];
    var allDay398 = false; try { if (typeof window.v398AllDayOn === 'function') allDay398 = !!window.v398AllDayOn(s, secNow398); } catch (eAD386) { }
    var allDayClosed398 = false; try { if (allDay398 && typeof window.v398IsClosedDate === 'function') allDayClosed398 = !!window.v398IsClosedDate(s, S.date); } catch (eAD386b) { }

    var h = '<div class="v386Detail" id="v386Detail">';
    /* ---- 풀와이드 사진 슬라이더 (v391: 크로스페이드 · 사진마다 줌인↔줌아웃 교대 · 5→1 순환 · 사진 위 표시 없음) ---- */
    var hfx0 = String(s.heroEffect || ''); if (['fade_zoom','fade','slide_x','slide_y','zoom_cut','pan_kb','card_stack','blur_fade','wipe','flip','random','none'].indexOf(hfx0) < 0) hfx0 = 'fade_zoom';
    var hspd0 = String(s.heroSpeed || ''); if (['slow','normal','fast'].indexOf(hspd0) < 0) hspd0 = 'normal';
    h += '<div class="v386Hero v388Hero v397Hero' + (photos.length || promoVid ? '' : ' v386HeroEmpty') + '" id="v381BkPhotos" data-v388-slides="' + photosN + '" data-v388-idx="' + idx + '" data-no-swipe="1" data-fx="' + hfx0 + '" data-fx-base="' + hfx0 + '" data-spd="' + hspd0 + '">';
    h += '<div class="v386HeroTrack v388HeroTrack v391HeroTrack" id="v386HeroTrack">';
    for (var i = 0; i < slides.length; i++) {
      var sl = slides[i];
      /* v391: index 짝수(1·3·5번째)는 줌인 1.00→1.08, index 홀수(2·4번째)는 줌아웃 1.08→1.00 */
      var zc = (i % 2 === 0) ? ' v391ZoomIn' : ' v391ZoomOut';
      var za = (i % 2 === 0) ? 'in' : 'out';
      if (sl.k === 'vid') h += '<div class="v386HeroSlide v388Slide' + (i === idx ? ' on' : '') + zc + '" data-v388-kind="video" data-v391-zoom="' + za + '"><video class="v388HeroVid" src="' + esc(sl.src) + '" autoplay loop muted playsinline webkit-playsinline preload="metadata"></video></div>';
      else if (sl.k === 'img') h += '<div class="v386HeroSlide v388Slide' + (i === idx ? ' on' : '') + zc + '" data-v388-kind="img" data-v391-zoom="' + za + '"><img class="v388Ken" src="' + esc(rmu398(sl.src)) + '" alt="' + esc((s.name || '') + ' 사진 ' + (i + 1)) + '" onerror="try{window.v398ImgErr(this)}catch(e){}"></div>';
      else h += '<div class="v386HeroSlide v388Slide' + (i === idx ? ' on' : '') + zc + '" data-v391-zoom="' + za + '"><span class="v386HeroPh" aria-hidden="true">' + esc(String(s.name || '가').charAt(0)) + '</span></div>';
    }
    h += '</div>';
    h += '<button type="button" class="v386HeroBtn v386HeroBack" id="v386BackBtn" data-v381-bk="backShops" aria-label="뒤로가기">' + SVG.back + '</button>';
    h += '<div class="v386HeroRight">' +
      '<button type="button" class="v386HeroBtn' + (fav ? ' on' : '') + '" id="v386FavBtn" data-v381-bk="favToggle" aria-label="찜" aria-pressed="' + (fav ? 'true' : 'false') + '">' + (fav ? SVG.heartFill : SVG.heart) + '</button>' +
      '<button type="button" class="v386HeroBtn" id="v386ShareBtn" data-v381-bk="shareShop" aria-label="공유">' + SVG.share + '</button>' +
      '</div>';
    /* v391: 갤러리 배지 · 점 · 진행 바는 사진 위에 표시하지 않는다(요소 제거) */
    h += '</div>';

    /* ---- 제목 · 평점 · 태그 · 위치 · 한 줄 소개 ---- */
    h += '<div class="v386DHead">';
    h += '<h2 class="v386DTitle" id="v386ShopTitle">' + esc(s.name || '') + '</h2>';
    h += '<button type="button" class="v386RatingRow" id="v386Rating" data-v381-bk="detailTab" data-tab="reviews">' +
      (rate > 0 ? '<b>★ ' + (Math.round(rate * 10) / 10) + '</b><span>(' + rc + ')</span><em>후기</em>' : '<span>아직 후기 없음</span>') + '</button>';
    h += '<div class="v386Tags" id="v386Tags">';
    if (s.category || s.categoryLabel) h += '<span class="v386Tag v393CatTag" data-cat="' + esc(String(s.category || '')) + '">' + esc(shopCatLabelOf(s, C)) + '</span>';
    if (s.region || s.city) h += '<span class="v386Tag">' + esc(s.region || s.city) + '</span>';
    if (C.isOfficial && C.isOfficial(s)) h += '<span class="v386Tag gold">공식 제휴</span>';
    /* v399 101번: 유저 상세 칩의 초록 [영업 중] 배지 제거 — 오늘 휴무일 때만 휴무 배지 */
    var closedDtl = shopClosedToday(s);
    if (closedDtl) h += '<span class="v393BizBadge closed" data-biz="closed">휴무</span>';
    if (s.hours) h += '<span class="v386Tag">' + esc(String(s.hours).slice(0, 26)) + '</span>';
    h += '</div>';
    var locLine = String(s.address || s.localAddress || s.landmark || s.region || s.city || '');
    h += '<button type="button" class="v386LocRow" id="v386LocRow" data-v381-bk="locSheet">' + SVG.pin + '<span>' + esc(locLine || '위치 정보 없음') + '</span><em>지도</em></button>';
    var intro = firstIntro(s, C);
    if (intro) {
      var longTxt = intro.length > 36;
      h += '<div class="v386OneLine' + (S.descOpen ? ' open' : '') + '" id="v386OneLine"><span>' + esc(intro) + '</span>' +
        (longTxt ? '<button type="button" class="v386MoreBtn" id="v386DescMore" data-v381-bk="toggleDesc">' + (S.descOpen ? '접기' : '펼치기') + '</button>' : '') + '</div>';
    }
    h += '</div>';

    /* ---- v388 64번: 홍보 영상 링크 (유튜브·쇼츠 공식 플레이어 · 릴스 보기 버튼) ---- */
    h += promoLinkHtml(s);

    /* ---- v394 PREMIUM 전용 할인권 배너 — ON + (문구 또는 할인율>0) 일 때만. OFF·빈 값이면 배너·배지 완전 숨김 ---- */
    var pd = promoInfoOf(s);
    var promoH = (pd.on && C.promoBanner) ? C.promoBanner(pd.text || '', pd.pct || 0) : '';
    if (promoH) h += '<div class="v386PromoWrap">' + promoH + '</div>';

    /* ---- 가게 디지털 명함 ---- */
    h += '<button type="button" class="v386CardStrip" id="v386ShopCardBtn" data-v381-bk="shopCard">' +
      '<span class="v386CardIco" aria-hidden="true">' + SVG.card + '</span>' +
      '<span class="v386CardTxt"><b>가게 디지털 명함</b><small>' + esc((s.name || '') + (s.region ? ' · ' + s.region : '')) + '</small></span>' +
      '<span class="v386CardGo">명함 보기 ›</span></button>';

    /* ---- 고정 섹션 탭바 ---- */
    var tabs = [['options', '옵션'], ['reviews', '이용후기'], ['intro', '가게 소개'], ['guide', '안내']];
    h += '<div class="v386SegTabs" id="v386SegTabs" role="tablist">';
    for (var t = 0; t < tabs.length; t++) h += '<button type="button" class="v386SegTab' + ((S.detailTab || 'options') === tabs[t][0] ? ' on' : '') + '" data-v381-bk="detailTab" data-tab="' + tabs[t][0] + '" role="tab" aria-selected="' + ((S.detailTab || 'options') === tabs[t][0] ? 'true' : 'false') + '">' + tabs[t][1] + '</button>';
    h += '</div>';

    /* ================= 옵션 섹션 ================= */
    h += '<section class="v386Sec" id="v386SecOptions" data-v386-sec="options">';
    h += '<div class="v386SecTtl"><b>날짜 · 옵션</b><span>현장 결제 · 지금 결제 없음</span></div>';
    if (!opts.length) {
      h += '<div class="v386RevEmpty">온라인 옵션이 아직 없어요 · 1:1 문의로 날짜와 금액을 안내받아 보세요</div>';
    } else {
      var isToday = S.date === today, isTom = S.date === tomorrow;
      var pickLabel = (S.date && !isToday && !isTom) ? ('날짜 선택 · ' + ymdShort(S.date)) : '날짜 선택';
      /* v418 ④: 오늘 남은 예약 가능 시간대 0개 → '오늘 예약 불가' 안내 + [내일 보기] */
      var todayClosed418 = closedDates.indexOf(today) >= 0;
      var todayLeft418 = bookableCount418(S, today, today);
      var todayNone418 = !allDay398 && !todayClosed418 && todayLeft418 === 0;
      var todayNoneShown418 = todayNone418 && (!S.date || S.date === today);
      var noDate418 = !S.date;
      /* v396 ⑤: 섹션 탭/칩 — 섹션 2개 이상일 때 상단에 표시, 탭하면 그 섹션 품목만 */
      if (secs.length > 1) {
        h += '<div class="v396SecTabs" id="v396SecTabs" role="tablist" aria-label="섹션 선택">';
        for (var st5 = 0; st5 < secs.length; st5++) {
          var onS5 = String(secs[st5].id || '') === dSecId;
          h += '<button type="button" class="v396SecTab' + (onS5 ? ' on' : '') + '" data-v381-bk="dSec" data-id="' + esc(secs[st5].id || '') + '" role="tab" aria-selected="' + (onS5 ? 'true' : 'false') + '">' + esc(secs[st5].name || '섹션') + '</button>';
        }
        h += '</div>';
      }
      /* v398 95번: 섹션 전용 사진 + 한줄 설명 쇼케이스 (사진이 없으면 기존 레이아웃 그대로) */
      var show398 = ''; try { if (typeof window.v398SecShowHtml === 'function') show398 = window.v398SecShowHtml(s, dSecId); } catch (eSH386) { }
      h += show398;
      h += '<div class="v386DateChips" id="v386DateChips">' +
        '<button type="button" class="v386DateChip' + (isToday ? ' on' : '') + (todayNone418 ? ' v418ChipOff' : '') + '" data-v381-bk="dateChip" data-d="today">오늘 ' + ymdShort(today) + '</button>' +
        '<button type="button" class="v386DateChip' + (isTom ? ' on' : '') + '" data-v381-bk="dateChip" data-d="tomorrow">내일 ' + ymdShort(tomorrow) + '</button>' +
        '<button type="button" class="v386DateChip' + (S.calOpen || (S.date && !isToday && !isTom) ? ' on' : '') + '" data-v381-bk="dateChip" data-d="pick">' + esc(pickLabel) + '</button>' +
        '</div>';
      if (todayNoneShown418) h += '<div class="v418TodayNone" id="v418TodayNone"><b>오늘 예약 불가</b><span>오늘은 남은 예약 시간이 없어요</span><button type="button" class="v381BtnSm" id="v418GoTomorrow" data-v381-bk="dateChip" data-d="tomorrow">내일 보기</button></div>';
      if (noDate418) h += '<div class="v418PickHint" id="v418PickHint">날짜를 선택하면 예약 가능한 시간과 예약 버튼이 펼쳐져요</div>';
      if (S.calOpen) h += calendarHtml(S);
      /* v398 94번: 하루 종일이면 시간 칩 없이 안내 표시 · 휴무일이면 예약 불가 안내 */
      if (allDay398) h += allDayClosed398 ? '<div class="v398ClosedNote" id="v398ClosedNote">이 날은 휴무예요 · 다른 날짜를 선택해 주세요</div>' : '<div class="v398AllDayNote" id="v398AllDayNote">하루 종일 예약 가능 · 시간/인원 제한 없음</div>';
      h += '<div class="v386OptRow" id="v381BkItems">';
      for (var k = 0; k < opts.length; k++) {
        var o = opts[k], it = o.it;
        var firstT = '';
        var dslots = (S.days && S.days[S.date]) || [];
        if (!noDate418) for (var z = 0; z < dslots.length; z++) { if (dslots[z] && slotBookable418(dslots[z], S.date, today, S.party)) { firstT = dslots[z].time; break; } }
        var optDisc = itemDiscOf(it);
        var optPriceHtml = it.quoteOnly ? '상담 후 견적' : (optDisc.on ? itemDiscHtml(it, C) : (pd.on && pd.pct > 0
          ? '<s class="v394Orig">' + esc(C.money(it.price, it.currency)) + '</s> <b class="v394Final">' + esc(discMoney(C, it.price, it.currency, pd.pct)) + '</b>'
          : esc(C.money(it.price, it.currency))));
        h += '<button type="button" class="v386OptCard' + (sel && sel.it.id === it.id ? ' on' : '') + (optDisc.on ? ' v397DiscOpt' : '') + (pd.on && pd.pct > 0 && !it.quoteOnly && !optDisc.on ? ' v394DiscOpt' : '') + '" data-v381-bk="optPick" data-id="' + esc(it.id) + '" data-sec="' + esc(o.sec.id || '') + '" data-disc-enabled="' + (optDisc.on ? '1' : '0') + '">' +
          '<span class="v386OptSec">' + esc(o.sec.name || '옵션') + '</span>' +
          '<b>' + esc(it.name || '') + '</b>' +
          '<small>' + esc(String(it.durationMin || 0)) + '분 · ' + optPriceHtml + (!optDisc.on && pd.on && pd.pct > 0 && !it.quoteOnly ? ' <em class="v394PctChip">PREMIUM -' + pd.pct + '%</em>' : '') + '</small>' +
          (noDate418 ? '<em class="v418NeedDate" id="v418NeedDate">날짜를 선택하세요</em>' : (allDay398 ? (allDayClosed398 ? '<em class="off">이 날은 휴무예요</em>' : '<em class="v398AllDayTag">하루 종일 예약 가능</em>') : (firstT ? '<em>' + esc(firstT) + '~ 가능</em>' : '<em class="off">' + (isToday && todayNone418 ? '오늘 예약 불가' : '이 날은 시간 없음') + '</em>'))) +
          '</button>';
      }
      h += '</div>';
      if (sel) {
        var it2 = sel.it;
        h += '<div class="v386OptDetail" id="v386OptDetail">';
        var it2Disc = itemDiscOf(it2);
        var it2Price = it2.quoteOnly ? '상담 후 견적' : (it2Disc.on ? itemDiscHtml(it2, C) : (pd.on && pd.pct > 0
          ? '<s class="v394Orig">' + esc(C.money(it2.price, it2.currency)) + '</s> <b class="v394Final">' + esc(discMoney(C, it2.price, it2.currency, pd.pct)) + '</b> <em class="v394PctChip">PREMIUM -' + pd.pct + '%</em>'
          : esc(C.money(it2.price, it2.currency))));
        h += '<div class="v386OptName"><b>' + esc(it2.name || '') + '</b><span>' + esc(String(it2.durationMin || 0)) + '분 · ' + it2Price + '</span></div>';
        if (it2.description) h += '<p class="v386OptDesc">' + esc(it2.description) + '</p>';
        var ci5 = shopCustomInfo(s);
        /* v396 79번: 포함/불포함 — 사장님이 기입한 항목만 노출, 비어 있으면 통째로 숨김(고정 기본 문구 없음) */
        if (ci5.included.length) {
          h += '<ul class="v386Incl" id="v386Incl">';
          for (var ic5 = 0; ic5 < ci5.included.length; ic5++) h += '<li><i>✓</i>' + esc(ci5.included[ic5]) + '</li>';
          h += '</ul>';
        }
        if (ci5.excluded.length) {
          h += '<ul class="v386Excl" id="v386Excl">';
          for (var ec5 = 0; ec5 < ci5.excluded.length; ec5++) h += '<li><i>✕</i>' + esc(ci5.excluded[ec5]) + '</li>';
          h += '</ul>';
        }
        if (!it2.quoteOnly && Number(it2.price) > 0 && C.fair) {
          var chk = C.fair({ city: s.region || s.city || '', item: it2.name || '', currency: it2.currency || 'THB', amount: Number(it2.price) || 0, selfSrc: String(s.shopId || '') + ':' + String(it2.id || '') });
          if (chk) h += '<div class="v385FairLine' + (chk.level === 'high' ? ' high' : '') + '" id="v381BkFair" data-level="' + chk.level + '" data-v385-fair="' + esc(chk.source || 'none') + '">' + esc(chk.text) + '</div>';
        }
        h += '</div>';
        /* 아코디언(v391): 예약 전 확인사항만 제자리에 — 이용약관 · 사용방법은 상세 맨 아래로 이동 */
        var crD = null; try { if (window.jb381 && jb381.util && jb381.util.cancelRuleOf) crD = jb381.util.cancelRuleOf(s); } catch (eCR) { }
        var cancelLine = crD ? ('취소 규정 · ' + crD.label + (s.cancelPolicy ? ' · ' + s.cancelPolicy : '')) : (s.cancelPolicy ? ('취소 · ' + s.cancelPolicy) : '취소 규정은 사장님과 1:1 대화방에서 확인해요');
        var accPre = ['pre', '예약 전 확인사항', [
          cancelLine,
          s.noShowNotice ? ('노쇼 · ' + s.noShowNotice) : '15분 이상 늦으면 예약이 취소될 수 있어요',
          s.hours ? ('영업시간 · ' + s.hours) : '',
          Number(s.avgReplyMinutes) > 0 ? ('평균 답장 · 보통 ' + s.avgReplyMinutes + '분 내') : ''
        ]];
        /* v396 79번: 예약 전 확인사항 5종 — 기입한 소제목만 노출, 빈 항목은 숨김 */
        for (var pc5 = 0; pc5 < ci5.precheck.length; pc5++) if (ci5.precheck[pc5][1]) accPre[2].push(ci5.precheck[pc5][0] + ' · ' + ci5.precheck[pc5][1]);
        var openPre = !!(S.acc && S.acc[accPre[0]]);
        h += '<div class="v386Acc" id="v386Acc">';
        h += '<div class="v386AccItem' + (openPre ? ' open' : '') + '" data-acc="' + accPre[0] + '">';
        h += '<button type="button" class="v386AccHead" data-v381-bk="accToggle" data-acc="' + accPre[0] + '" aria-expanded="' + (openPre ? 'true' : 'false') + '"><span>' + accPre[1] + '</span><i aria-hidden="true">' + (openPre ? '⌃' : '⌄') + '</i></button>';
        h += '<div class="v386AccBody"' + (openPre ? '' : ' hidden') + '>';
        var linesPre = accPre[2].filter(function (x) { return !!x; });
        for (var l = 0; l < linesPre.length; l++) h += '<div class="v386AccLine">' + esc(linesPre[l]) + '</div>';
        h += '</div></div>';
      }
    }
    h += '</section>';

    /* v392: 이용후기 섹션은 상세 본문에서 빼고 상단 [이용후기] 탭 → 전용 창(#v392ReviewsSheet)에서 보여 준다 */
    /* ================= 가게 소개 섹션 ================= */
    h += '<section class="v386Sec" id="v386SecIntro" data-v386-sec="intro">';
    /* v392: 상단 탭바와 중복되는 본문 섹션 헤더(가게 소개 · 안내) 제거 — 사진/글·안내 카드로 바로 시작 */
    var blocksH = '';
    if (Array.isArray(s.introBlocks) && s.introBlocks.length && C.renderBlocks) blocksH = C.renderBlocks(s.introBlocks);
    if (blocksH) h += '<div class="v386BlogWrap">' + blocksH + '</div>';
    else if (s.description) h += '<div class="v386BlogWrap" id="v381BkDesc">' + esc(s.description).replace(/\n/g, '<br>') + '</div>';
    else h += '<div class="v386RevEmpty">아직 소개글이 없어요</div>';
    h += '</section>';

    /* ================= 안내 섹션 ================= */
    h += '<section class="v386Sec" id="v386SecGuide" data-v386-sec="guide">';
    h += '<div class="v386Guide" id="v381BkLocation">';
    if (s.hours) h += '<div class="v386GuideRow"><span>영업시간</span><b id="v381BkHours">' + esc(s.hours) + '</b></div>';
    if (s.address) h += '<div class="v386GuideRow"><span>주소</span><b>' + esc(s.address) + '</b></div>';
    if (s.localAddress) h += '<div class="v386GuideRow"><span>현지어 주소</span><b>' + esc(s.localAddress) + '</b></div>';
    if (s.landmark) h += '<div class="v386GuideRow"><span>랜드마크</span><b>' + esc(s.landmark) + '</b></div>';
    if (Number(s.avgReplyMinutes) > 0) h += '<div class="v386GuideRow"><span>평균 답장</span><b>보통 ' + esc(String(s.avgReplyMinutes)) + '분 내</b></div>';
    if (!s.hours && !s.address && !s.localAddress && !s.landmark && !s.mapUrl && s.lat == null) h += '<div class="v386GuideRow"><span>위치</span><b>위치 정보가 아직 없어요</b></div>';
    h += '</div>';
    /* v426 163: 안내 버튼 3개 — 컴팩트 아이콘 버튼 한 줄(보이는 글자는 아이콘만, 라벨은 title/aria-label 유지) */
    h += '<div class="v386GuideBtns v393Guide3 v393IconRow" id="v393GuideBtns">' +
      '<button type="button" class="v381BtnSm v393IcoBtn" data-v381-bk="mapOpen" data-shop="' + esc(s.shopId) + '" title="구글 지도·길찾기" aria-label="구글 지도·길찾기">구글 지도·길찾기</button>' +
      '<button type="button" class="v381BtnSm v393IcoBtn" data-v381-bk="copyAddr" title="현지어 주소 복사" aria-label="현지어 주소 복사">현지어 주소 복사</button>' +
      '<button type="button" class="v381BtnSm v393IcoBtn" data-v381-bk="taxiSheet" title="택시 부르기" aria-label="택시 부르기">택시 부르기</button>' +
      '</div>';
    /* v393 74번-1: 맨 아래 취소/노쇼 카드 제거 — 예약 전 확인사항 아코디언과 중복 */
    h += '</section>';

    /* ================= 이용약관 · 사용방법 아코디언 (v391: 맨 아래로 이동 · v396 79번: 사장님 기입 항목만) ================= */
    if (sel) {
      var ciT = shopCustomInfo(s);
      var crT = null; try { if (window.jb381 && jb381.util && jb381.util.cancelRuleOf) crT = jb381.util.cancelRuleOf(s); } catch (eCRT) { }
      var termsLines = [];
      if (ciT.terms.confirm) termsLines.push(ciT.terms.confirm);
      termsLines.push(crT ? ('취소 규정 · ' + crT.label + (s.cancelPolicy ? ' · ' + s.cancelPolicy : '')) : (s.cancelPolicy ? ('취소 · ' + s.cancelPolicy) : '취소 규정은 사장님과 1:1 대화방에서 확인해요'));
      if (ciT.terms.refund) termsLines.push(ciT.terms.refund);
      var howLines = [];
      if (ciT.howto.validity) howLines.push('사용(교환) 유효기간 · ' + ciT.howto.validity);
      if (s.hours) howLines.push('운영시간 · ' + s.hours + (ciT.howto.hoursExtra ? ' · ' + ciT.howto.hoursExtra : ''));
      else if (ciT.howto.hoursExtra) howLines.push('운영시간 · ' + ciT.howto.hoursExtra);
      if (ciT.howto.voucher) howLines.push('바우처 종류 · ' + ciT.howto.voucher);
      if (ciT.howto.meeting) howLines.push('미팅 정보 · ' + ciT.howto.meeting);
      if (s.address || s.localAddress) howLines.push('주소 · ' + (s.address || s.localAddress));
      var accsMore = [
        ['terms', '이용약관', termsLines],
        ['how', '사용방법', howLines]
      ];
      h += '<section class="v386Sec v391TermsSec" id="v386SecTerms" data-v386-sec="terms">';
      h += '<div class="v386Acc" id="v386AccMore">';
      for (var a2 = 0; a2 < accsMore.length; a2++) {
        var open2 = !!(S.acc && S.acc[accsMore[a2][0]]);
        h += '<div class="v386AccItem' + (open2 ? ' open' : '') + '" data-acc="' + accsMore[a2][0] + '">';
        h += '<button type="button" class="v386AccHead" data-v381-bk="accToggle" data-acc="' + accsMore[a2][0] + '" aria-expanded="' + (open2 ? 'true' : 'false') + '"><span>' + accsMore[a2][1] + '</span><i aria-hidden="true">' + (open2 ? '⌃' : '⌄') + '</i></button>';
        h += '<div class="v386AccBody"' + (open2 ? '' : ' hidden') + '>';
        var lines2 = accsMore[a2][2].filter(function (x) { return !!x; });
        for (var l2 = 0; l2 < lines2.length; l2++) h += '<div class="v386AccLine">' + esc(lines2[l2]) + '</div>';
        h += '</div></div>';
      }
      h += '</div></section>';
    }

    h += '</div>'; /* /v386Detail */

    /* ---- 하단 고정 CTA 바 ---- */
    var priceMain = '가격 문의', priceSub = '최저가', priceMainHtml = '', priceSubHtml = '';
    if (sel) {
      priceSub = '선택 옵션';
      var selItemDisc = itemDiscOf(sel.it);
      var selDisc = (pd.on && pd.pct > 0 && !sel.it.quoteOnly && !selItemDisc.on);
      if (sel.it.quoteOnly) priceMainHtml = esc('상담 후 견적');
      else if (selItemDisc.on) priceMainHtml = itemDiscHtml(sel.it, C);
      else if (selDisc) priceMainHtml = '<s class="v394Orig">' + esc(C.money(sel.it.price, sel.it.currency)) + '</s> ' + esc(discMoney(C, sel.it.price, sel.it.currency, pd.pct));
      else priceMainHtml = esc(C.money(sel.it.price, sel.it.currency));
      priceSubHtml = esc(priceSub) + (selItemDisc.on ? ' <em class="v397DiscBadge">품목 할인</em>' : '') + (selDisc ? ' <em class="v394PctChip">PREMIUM -' + pd.pct + '%</em>' : '');
      priceMain = sel.it.quoteOnly ? '상담 후 견적' : (selItemDisc.on ? C.money(selItemDisc.sale, sel.it.currency) : C.money(sel.it.price, sel.it.currency));
    } else if (mp) {
      priceMain = C.money(mp.amount, mp.currency) + '~';
      var mpDisc = pd.on && pd.pct > 0;
      priceMainHtml = mpDisc ? ('<s class="v394Orig">' + esc(C.money(mp.amount, mp.currency)) + '</s> ' + esc(discMoney(C, mp.amount, mp.currency, pd.pct)) + '~') : esc(priceMain);
      priceSubHtml = esc(priceSub) + (mpDisc ? ' <em class="v394PctChip">PREMIUM -' + pd.pct + '%</em>' : '');
    } else { priceMainHtml = esc(priceMain); priceSubHtml = esc(priceSub); }
    h += '<div class="v386CtaBar' + (mine ? ' v393MineCtaBar' : '') + '" id="v386CtaBar">';
    if (mine) {
      /* v393 74번-5: 내 가게 상세 하단 — '내 가게는 예약할 수 없어요'·가게 이름 제거 → 균등 2버튼 [내 가게 관리] | [예약 현황 창] */
      h += '<div class="v393MineCta" id="v393MineCta">' +
        '<button type="button" class="v393MineBtn" id="v386CtaManage" data-v381-bk="manageMyShop">내 가게 관리</button>' +
        '<button type="button" class="v393MineBtn win" id="v386CtaWin" data-v381-bk="manageReserveWin">예약 현황 창</button>' +
        '</div>';
    } else {
      h += '<div class="v386CtaPrice' + (pd.on && pd.pct > 0 && sel && !sel.it.quoteOnly ? ' v394CtaDisc' : '') + '" id="v386CtaPrice"><small>' + priceSubHtml + '</small><b>' + priceMainHtml + '</b></div>';
      h += '<div class="v386CtaRight">' +
        '<button type="button" class="v386CtaChat" id="v386CtaChat" data-v381-bk="chatShop">문의하기</button>' +
        '<button type="button" class="v386CtaBook' + ((allDayClosed398 || noDate418) ? ' v398Disabled' : '') + '" id="v386CtaBook" data-v381-bk="startBook"' + ((allDayClosed398 || noDate418) ? ' disabled aria-disabled="true"' : '') + '>' + (noDate418 ? '날짜 선택' : '바로 예약') + '</button>' +
        '</div>';
    }
    h += '</div>';
    return h;
  }

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v386BookingCss')) return;
      var st = document.createElement('style'); st.id = 'v386BookingCss';
      st.textContent =
        /* ===== 홈 ===== */
        '.v386Home{display:flex;flex-direction:column;gap:8px}' +
        '.v386Top{display:flex;align-items:center;gap:6px;min-width:0}' +
        '.v386Search{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:6px;height:40px;padding:0 12px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:rgba(128,128,128,.07);box-sizing:border-box}' +
        'html[data-theme="dark"] .v386Search{background:#1C2028;border-color:#333A4A}' +
        '.v386SearchIco{flex:none;display:inline-flex;color:#7A828F}' +
        '.v386Ico{width:18px;height:18px;display:block}' +
        '.v386SearchInput{flex:1 1 auto;min-width:0;border:0!important;background:transparent!important;outline:none;font-family:inherit;font-size:13px;font-weight:700;color:inherit;padding:0!important;min-height:0!important}' +
        '.v386TopBtn{flex:none;display:inline-flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-width:42px;height:40px;padding:0 6px;border-radius:12px;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;font-size:9px;font-weight:800;cursor:pointer;line-height:1.1}' +
        '.v386TopBtn .v386Ico{width:17px;height:17px}' +
        '.v386TopBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386TopBtn.on{background:#4a3506;color:#fde68a}' +
        '.v386CatTabs{display:flex;gap:0;overflow-x:auto;white-space:nowrap;border-bottom:1px solid rgba(128,128,128,.18);scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v386CatTabs::-webkit-scrollbar{display:none}' +
        '.v386CatTab{flex:0 0 auto;position:relative;min-height:36px;padding:0 11px;border:0;background:transparent;color:#6B7280;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v386CatTab{color:#9AA4B5}' +
        '.v386CatTab.on{color:#111318;font-weight:900}' +
        'html[data-theme="dark"] .v386CatTab.on{color:#F2F4F8}' +
        '.v386CatTab.on:after{content:"";position:absolute;left:10px;right:10px;bottom:0;height:2.5px;border-radius:2px;background:#F59E0B}' +
        '.v386SortTabs{display:flex;align-items:center;gap:6px;margin-top:2px}' +
        '.v386SortTab{min-height:32px;padding:0 13px;border-radius:999px;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer}' +
        '.v386SortTab.on{border-color:#111318;background:#111318;color:#fff}' +
        'html[data-theme="dark"] .v386SortTab.on{border-color:#F2F4F8;background:#F2F4F8;color:#111318}' +
        '.v386Recent{display:flex;flex-direction:column;gap:6px}' +
        '.v386RecentHead b{font-size:12.5px;font-weight:900}' +
        '.v386RecentRow{display:flex;gap:8px;overflow-x:auto;padding-bottom:2px;scrollbar-width:none}' +
        '.v386RecentRow::-webkit-scrollbar{display:none}' +
        '.v386RecentCard{flex:0 0 auto;width:96px;display:flex;flex-direction:column;gap:3px;padding:0;border:0;background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
        '.v386RecentThumb{display:flex;align-items:center;justify-content:center;width:96px;height:64px;border-radius:11px;overflow:hidden;background:rgba(128,128,128,.12)}' +
        '.v386RecentThumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v386RecentThumb em{font-style:normal;font-size:20px;font-weight:900;color:#8A7B58}' +
        '.v386RecentName{font-size:11px;font-weight:800;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386RecentCard small{font-size:10px;font-weight:800;color:#B45309}' +
        '.v386Grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 9px;padding-bottom:8px}' +
        '.v386Card{display:flex;flex-direction:column;border-radius:14px;overflow:hidden;background:rgba(128,128,128,.05);border:1px solid rgba(128,128,128,.16);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v386Card{background:#1C2028;border-color:#2C3342}' +
        '.v386CardImg{position:relative;width:100%;aspect-ratio:16/10;overflow:hidden;background:rgba(128,128,128,.14)}' +
        '.v386CardImg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}' +
        '.v386CardPh{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:900;color:#8A7B58}' +
        '.v386CityBadge{position:absolute;left:6px;top:6px;max-width:80%;padding:2px 7px;border-radius:999px;background:rgba(17,19,24,.72);color:#fff;font-size:9.5px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386CardBody{display:flex;flex-direction:column;gap:2px;padding:7px 8px 9px}' +
        '.v386CardName{font-size:12.5px;font-weight:900;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.6em}' +
        '.v386CardRate{font-size:10.5px;font-weight:800;color:#B45309}' +
        'html[data-theme="dark"] .v386CardRate{color:#FBBF77}' +
        '.v386CardRate span{color:#6B7280;font-weight:700}' +
        '.v386CardRate.v386NoRate{color:#7A828F;font-weight:700}' +
        '.v386CardPrice{margin-top:1px;display:flex;align-items:baseline;gap:2px}' +
        '.v386CardPrice b{font-size:13px;font-weight:900}' +
        '.v386CardPrice small{font-size:10px;font-weight:700;color:#6B7280}' +
        /* ===== 상세 ===== */
        '.v386Detail{margin:-10px -12px 0;padding-bottom:4px;display:flex;flex-direction:column}' +
        '.v386Hero{position:relative;width:100%;background:#1B1D22}' +
        '.v386HeroTrack{display:flex;width:100%;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v386HeroTrack::-webkit-scrollbar{display:none}' +
        '.v386HeroSlide{flex:0 0 100%;width:100%;aspect-ratio:16/10;scroll-snap-align:center;display:flex;align-items:center;justify-content:center;overflow:hidden;background:#23262E}' +
        '.v386HeroSlide img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v386HeroPh{font-size:56px;font-weight:900;color:#6B5A2E}' +
        '.v386HeroBtn{width:36px;height:36px;border-radius:50%;border:0;background:rgba(17,19,24,.55);color:#fff;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v386HeroBtn .v386Ico{width:19px;height:19px}' +
        '.v386HeroBack{position:absolute;left:10px;top:10px;z-index:3}' +
        '.v386HeroRight{position:absolute;right:10px;top:10px;z-index:3;display:flex;gap:6px}' +
        '.v386HeroBtn.on{background:#fff;color:#E0245E}' +
        '.v386GalBadge{position:absolute;right:10px;bottom:10px;z-index:3;padding:3px 9px;border-radius:999px;background:rgba(17,19,24,.68);color:#fff;font-size:10.5px;font-weight:800}' +
        '.v386DHead{display:flex;flex-direction:column;gap:6px;padding:12px 14px 2px}' +
        '.v386DTitle{margin:0;font-size:19px;font-weight:900;letter-spacing:-.3px;line-height:1.28}' +
        '.v386RatingRow{display:inline-flex;align-items:center;gap:4px;align-self:flex-start;border:0;background:transparent;padding:0;color:#B45309;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer}' +
        '.v386RatingRow b{font-weight:900}' +
        '.v386RatingRow span{color:#6B7280;font-weight:700}' +
        '.v386RatingRow em{font-style:normal;color:#6B7280;font-weight:700;text-decoration:underline}' +
        'html[data-theme="dark"] .v386RatingRow{color:#FBBF77} html[data-theme="dark"] .v386RatingRow span,html[data-theme="dark"] .v386RatingRow em{color:#9AA4B5}' +
        '.v386Tags{display:flex;gap:5px;flex-wrap:wrap}' +
        '.v386Tag{padding:3px 8px;border-radius:8px;background:rgba(128,128,128,.12);color:#4B5563;font-size:10.5px;font-weight:800;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        'html[data-theme="dark"] .v386Tag{color:#BAC2CF}' +
        '.v386Tag.gold{background:#FEF3C7;color:#92400E} html[data-theme="dark"] .v386Tag.gold{background:#4a3506;color:#fde68a}' +
        '.v386LocRow{display:flex;align-items:center;gap:5px;width:100%;min-height:32px;padding:0;border:0;background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:700;text-align:left;cursor:pointer}' +
        '.v386LocRow .v386Ico{flex:none;width:15px;height:15px;color:#B45309}' +
        '.v386LocRow span{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386LocRow em{flex:none;font-style:normal;font-size:11px;font-weight:800;color:#1D4ED8;text-decoration:underline}' +
        'html[data-theme="dark"] .v386LocRow em{color:#93c5fd}' +
        '.v386OneLine{display:flex;align-items:flex-end;gap:6px;font-size:12.5px;font-weight:600;line-height:1.5;color:#374151}' +
        'html[data-theme="dark"] .v386OneLine{color:#BAC2CF}' +
        '.v386OneLine span{flex:1;min-width:0;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}' +
        '.v386OneLine.open span{-webkit-line-clamp:unset;overflow:visible;display:block}' +
        '.v386MoreBtn{flex:none;border:0;background:transparent;padding:0;color:#B45309;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v386PromoWrap{padding:8px 14px 0}' +
        '.v386CardStrip{display:flex;align-items:center;gap:9px;margin:10px 14px 0;padding:9px 11px;border-radius:14px;border:1.5px solid rgba(128,128,128,.24);background:linear-gradient(135deg,rgba(255,212,59,.16),rgba(245,158,11,.06));color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
        'html[data-theme="dark"] .v386CardStrip{background:linear-gradient(135deg,rgba(255,212,59,.1),rgba(245,158,11,.02));border-color:#3B4354}' +
        '.v386CardIco{flex:none;display:inline-flex;width:34px;height:34px;border-radius:10px;align-items:center;justify-content:center;background:#FFD43B;color:#2B1D00}' +
        '.v386CardTxt{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '.v386CardTxt b{font-size:12.5px;font-weight:900}' +
        '.v386CardTxt small{font-size:11px;font-weight:700;color:#6B7280;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v386CardTxt small{color:#9AA4B5}' +
        '.v386CardGo{flex:none;font-size:11.5px;font-weight:900;color:#B45309}' +
        'html[data-theme="dark"] .v386CardGo{color:#FBBF77}' +
        '.v386SegTabs{position:sticky;top:0;z-index:8;display:flex;margin-top:10px;background:#fff;border-bottom:1px solid rgba(128,128,128,.2);box-sizing:border-box}' +
        'html[data-theme="dark"] .v386SegTabs{background:#16191F}' +
        'html[data-theme="light"] .v386SegTabs{background:#fff}' +
        '.v386SegTab{flex:1 1 0;position:relative;min-height:44px;border:0;background:transparent;color:#6B7280;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v386SegTab{color:#9AA4B5}' +
        '.v386SegTab.on{color:#111318;font-weight:900}' +
        'html[data-theme="dark"] .v386SegTab.on{color:#F2F4F8}' +
        '.v386SegTab.on:after{content:"";position:absolute;left:16px;right:16px;bottom:0;height:3px;border-radius:3px 3px 0 0;background:#F59E0B}' +
        '.v386Sec{padding:14px 14px 4px;display:flex;flex-direction:column;gap:8px;scroll-margin-top:46px}' +
        '.v386SecTtl{display:flex;align-items:baseline;gap:8px}' +
        '.v386SecTtl b{font-size:15.5px;font-weight:900;letter-spacing:-.2px}' +
        '.v386SecTtl span{margin-left:auto;font-size:11px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v386SecTtl span{color:#9AA4B5}' +
        /* 날짜 칩 */
        '.v386DateChips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}' +
        '.v386DateChips::-webkit-scrollbar{display:none}' +
        '.v386DateChip{flex:0 0 auto;min-height:36px;padding:0 13px;border-radius:10px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer}' +
        '.v386DateChip.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386DateChip.on{background:#4a3506;color:#fde68a}' +
        '.v386Cal{margin:0}' +
        /* 가로 옵션 카드 */
        '.v386OptRow{display:flex;gap:8px;overflow-x:auto;padding-bottom:3px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v386OptRow::-webkit-scrollbar{display:none}' +
        '.v386OptCard{flex:0 0 auto;width:154px;display:flex;flex-direction:column;gap:3px;padding:9px 10px;border-radius:13px;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
        '.v386OptCard.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03;box-shadow:0 0 0 1px #F59E0B}' +
        'html[data-theme="dark"] .v386OptCard.on{background:#4a3506;color:#fde68a}' +
        '.v386OptSec{font-size:9.5px;font-weight:800;color:#7A828F;text-transform:uppercase;letter-spacing:.2px}' +
        '.v386OptCard b{font-size:12.5px;font-weight:900;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386OptCard small{font-size:11px;font-weight:800;color:#4B5563}' +
        '.v386OptCard em{font-style:normal;font-size:10px;font-weight:800;color:#166534}' +
        '.v386OptCard em.off{color:#9AA1AB}' +
        'html[data-theme="dark"] .v386OptCard small{color:#BAC2CF}' +
        'html[data-theme="dark"] .v386OptCard em{color:#86efac}' +
        '.v386OptDetail{display:flex;flex-direction:column;gap:5px;padding:10px 11px;border-radius:13px;border:1px solid rgba(128,128,128,.22);background:rgba(128,128,128,.05)}' +
        'html[data-theme="dark"] .v386OptDetail{background:#1C2028;border-color:#2C3342}' +
        '.v386OptName{display:flex;align-items:baseline;gap:6px;flex-wrap:wrap}' +
        '.v386OptName b{font-size:13px;font-weight:900}' +
        '.v386OptName span{margin-left:auto;font-size:12px;font-weight:900;color:#B45309}' +
        'html[data-theme="dark"] .v386OptName span{color:#FBBF77}' +
        '.v386OptDesc{margin:0;font-size:11.5px;font-weight:600;line-height:1.5;color:#4B5563}' +
        'html[data-theme="dark"] .v386OptDesc{color:#BAC2CF}' +
        '.v386Incl,.v386Excl{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:3px}' +
        '.v386Incl li,.v386Excl li{display:flex;align-items:flex-start;gap:6px;font-size:11.5px;font-weight:700;line-height:1.4}' +
        '.v386Incl i{flex:none;font-style:normal;width:16px;height:16px;border-radius:50%;background:#16A34A;color:#fff;font-size:10px;font-weight:900;display:inline-flex;align-items:center;justify-content:center}' +
        '.v386Excl i{flex:none;font-style:normal;width:16px;height:16px;border-radius:50%;background:#D1D5DB;color:#fff;font-size:9px;font-weight:900;display:inline-flex;align-items:center;justify-content:center}' +
        'html[data-theme="dark"] .v386Excl i{background:#4B5563}' +
        /* 아코디언 */
        '.v386Acc{display:flex;flex-direction:column;margin-top:2px;border-top:1px solid rgba(128,128,128,.18)}' +
        '.v386AccItem{border-bottom:1px solid rgba(128,128,128,.18)}' +
        '.v386AccHead{display:flex;align-items:center;width:100%;min-height:42px;padding:0 2px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer;text-align:left}' +
        '.v386AccHead span{flex:1}' +
        '.v386AccHead i{font-style:normal;font-size:14px;color:#7A828F}' +
        '.v386AccBody{padding:0 2px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v386AccBody[hidden]{display:none!important}' +
        '.v386AccLine{font-size:11.5px;font-weight:600;line-height:1.5;color:#4B5563}' +
        'html[data-theme="dark"] .v386AccLine{color:#BAC2CF}' +
        /* 후기 */
        '.v386RevSum{display:flex;align-items:center;gap:10px;padding:10px 11px;border-radius:13px;background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.3)}' +
        '.v386RevScore{font-size:28px;font-weight:900;color:#B45309;line-height:1}' +
        '.v386RevStars{font-size:14px;color:#F59E0B;letter-spacing:1px}' +
        '.v386RevSum small{font-size:10.5px;font-weight:700;color:#6B7280}' +
        '.v386RevEmpty{padding:14px 10px;text-align:center;font-size:12px;font-weight:700;color:#6B7280;border:1.5px dashed rgba(128,128,128,.32);border-radius:13px;line-height:1.5}' +
        'html[data-theme="dark"] .v386RevEmpty{color:#9AA4B5}' +
        '.v386RevList{display:flex;flex-direction:column;gap:8px}' +
        '.v386RevItem{padding:9px 10px;border-radius:12px;border:1px solid rgba(128,128,128,.2)}' +
        '.v386RevItem b{font-size:12px;font-weight:900}.v386RevItem b span{color:#B45309}' +
        '.v386RevItem p{margin:3px 0 0;font-size:11.5px;font-weight:600;line-height:1.5}' +
        /* 가게 소개(블로그) */
        '.v386BlogWrap{width:100%;margin:0 -14px;padding:0 14px;box-sizing:border-box}' +
        '.v386BlogWrap .v385BlogBlocks{gap:14px}' +
        '.v386BlogWrap .v385BlkOut{font-size:14px;line-height:1.75}' +
        '.v386BlogWrap .v385BlkPhoto img{width:100%;height:auto;max-height:420px;object-fit:cover;border-radius:4px;display:block}' +
        '.v386BlogWrap .v385BlkPhoto.v385Photo-sm{max-width:62%}' +
        '.v386BlogWrap .v385BlkPhoto.v385Photo-md{max-width:88%}' +
        '.v386BlogWrap .v385BlkPhoto.v385Photo-lg{max-width:100%}' +
        '.v386BlkQuote{margin:0;padding:6px 0 6px 14px;border-left:3px solid #F59E0B;color:#374151;font-style:italic;line-height:1.65}' +
        'html[data-theme="dark"] .v386BlkQuote{color:#D7DEE8}' +
        '.v386BlkHr{display:flex;align-items:center;height:20px;margin:2px 0}' +
        '.v386BlkHr span{display:block;width:100%;height:1px;background:rgba(128,128,128,.35)}' +
        '.v386EdEntry{display:flex;flex-direction:column;gap:8px;padding:10px 11px;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.04)}' +
        '.v386EdSum{display:flex;flex-direction:column;gap:2px}' +
        '.v386EdSum b{font-size:12.5px;font-weight:800;line-height:1.4;word-break:keep-all}' +
        '.v386EdSum small{font-size:11px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v386EdSum small{color:#9AA4B5}' +
        /* 안내 */
        '.v386Guide{display:flex;flex-direction:column;gap:5px;padding:10px 11px;border-radius:13px;border:1px solid rgba(128,128,128,.22)}' +
        '.v386GuideRow{display:flex;gap:8px;font-size:11.5px;line-height:1.45}' +
        '.v386GuideRow span{flex:0 0 68px;font-weight:800;color:#6B7280}' +
        '.v386GuideRow b{flex:1;min-width:0;font-weight:700;word-break:break-word}' +
        'html[data-theme="dark"] .v386GuideRow span{color:#9AA4B5}' +
        '.v386GuideBtns{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v386GuideBtns .v381BtnSm{flex:1 1 auto}' +
        /* 하단 고정 CTA 바 */
        '.v386CtaBar{position:sticky;bottom:0;z-index:9;display:flex;align-items:center;gap:8px;margin-top:12px;padding:9px 14px calc(9px + env(safe-area-inset-bottom,0px));background:#fff;border-top:1px solid rgba(128,128,128,.22);box-shadow:0 -4px 14px rgba(0,0,0,.08);box-sizing:border-box}' +
        'html[data-theme="dark"] .v386CtaBar{background:#16191F;border-top-color:#2C3342;box-shadow:0 -4px 14px rgba(0,0,0,.4)}' +
        'html[data-theme="light"] .v386CtaBar{background:#fff}' +
        '.v386CtaPrice{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '.v386CtaPrice small{font-size:10px;font-weight:800;color:#6B7280;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386CtaPrice b{font-size:16px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v386CtaPrice small{color:#9AA4B5}' +
        '.v386CtaRight{flex:none;display:flex;gap:6px}' +
        '.v386CtaChat{min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid #D1D5DB;background:#fff;color:#111318;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v386CtaChat{background:#1C2028;border-color:#3B4354;color:#F2F4F8}' +
        '.v386CtaBook{min-height:44px;padding:0 18px;border-radius:12px;border:1.5px solid #b45309;background:linear-gradient(135deg,#FFB547,#F97316);color:#fff;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;white-space:nowrap;box-shadow:0 2px 8px rgba(249,115,22,.35)}' +
        '.v386CtaManage{border-color:#b45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00}' +
        /* 위치 시트 · 가게 명함 시트 */
        '.v386SheetRow{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}' +
        '.v386SheetRow .v381BtnSm{flex:1 1 40%}' +
        '.v386ShopCardHost{margin:6px 0 10px}' +
        '.v386ShopCardHost .v373Card{width:100%}' +
        '.v386ShopCardFallback{display:flex;flex-direction:column;gap:4px;padding:16px;border-radius:16px;background:linear-gradient(135deg,#2B2110,#4A3506);color:#FFE08A}' +
        '.v386ShopCardFallback b{font-size:18px;font-weight:900}' +
        '.v386ShopCardFallback span{font-size:12px;font-weight:700;opacity:.9}' +
        '.v386SheetNote{margin:2px 2px 8px;font-size:11.5px;font-weight:700;color:#6B7280;line-height:1.45}' +
        'html[data-theme="dark"] .v386SheetNote{color:#AAB3C2}' +
        /* 대화방 잘림 수정 */
        '.v385RoomHint{display:block;flex:1 1 100%;width:100%;margin:2px 0 2px;white-space:normal;word-break:keep-all;overflow-wrap:anywhere}' +
        /* FAB 숨김 */
        '#v385AutoFab[hidden]{display:none!important}' +
        /* ===== v388 63·65번: 카드 둥근 모서리(16px) · 좌하단 반투명 지역 배지 · 메이슨리 2열 · 새로고침 ===== */
        '.v388Card{border-radius:16px}' +
        '.v388Card .v386CardImg{border-radius:16px 16px 0 0;overflow:hidden}' +
        '.v386CityBadge{left:8px;top:auto;bottom:8px;background:rgba(0,0,0,.58);border-radius:999px;padding:3px 9px}' +
        '.v388Masonry{display:flex;gap:9px;align-items:flex-start;padding-bottom:8px}' +
        '.v388Col{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:10px}' +
        '.v388RefreshBtn{margin-left:auto;width:34px;height:34px;border-radius:50%;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;font-size:17px;font-weight:800;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v388RefreshBtn:active{transform:scale(.94)}' +
        '.v388RefreshEmpty{margin-top:10px}' +
        /* 제휴·광고 프로모션 카드 */
        '.v388Ad{border-radius:16px;overflow:hidden;position:relative;background:linear-gradient(160deg,#111827,#1F2937);color:#fff;border:1px solid rgba(128,128,128,.2);display:flex;min-height:270px}' +
        'html[data-theme="dark"] .v388Ad{background:linear-gradient(160deg,#1C2028,#111318);border-color:#2C3342}' +
        '.v388Ad[data-v388-tone="partner"]{background:linear-gradient(160deg,#FFD43B,#F59E0B);color:#2B1D00;border-color:#E6B422}' +
        '.v388AdInner{flex:1;display:flex;flex-direction:column;gap:8px;padding:12px 11px 11px;min-height:270px;box-sizing:border-box}' +
        '.v388AdTop{display:flex;align-items:center;gap:6px}' +
        '.v388AdLabel{padding:2px 7px;border-radius:999px;background:rgba(255,255,255,.2);color:#fff;font-size:9.5px;font-weight:900;letter-spacing:.3px}' +
        '.v388Ad[data-v388-tone="partner"] .v388AdLabel{background:rgba(43,29,0,.14);color:#2B1D00}' +
        '.v388AdCount{margin-left:auto;font-size:9.5px;font-weight:800;opacity:.85}' +
        '.v388AdBody{flex:1;display:flex;flex-direction:column;gap:5px;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v388AdBrand{font-size:10.5px;font-weight:900;letter-spacing:.5px;text-transform:uppercase;opacity:.85}' +
        '.v388AdTitle{font-size:16px;font-weight:900;line-height:1.28;word-break:keep-all}' +
        '.v388AdDesc{margin:0;font-size:11px;font-weight:700;line-height:1.45;opacity:.85;word-break:keep-all}' +
        '.v388AdDots{display:flex;gap:4px;align-items:center}' +
        '.v388AdDot{width:6px;height:6px;padding:0;border:0;border-radius:50%;background:rgba(255,255,255,.35);cursor:pointer}' +
        '.v388AdDot.on{background:#FFD43B;width:14px;border-radius:999px}' +
        '.v388Ad[data-v388-tone="partner"] .v388AdDot{background:rgba(43,29,0,.25)}' +
        '.v388Ad[data-v388-tone="partner"] .v388AdDot.on{background:#2B1D00}' +
        '.v388AdCta{min-height:40px;border-radius:12px;border:0;background:#fff;color:#111318;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;letter-spacing:.1px}' +
        '.v388Ad[data-v388-tone="partner"] .v388AdCta{background:#2B1D00;color:#FFD43B}' +
        /* v388 60번: 상세 슬라이더 자동 넘김 · Ken Burns · 점 · 진행 바 */
        '.v388HeroTrack{position:relative}' +
        '.v388Ken{transform-origin:50% 50%;will-change:transform}' +
        /* v391: 사진 크로스페이드(1.05초) · 슬라이드마다 줌인/줌아웃 교대(4.2초 linear) */
        '.v391HeroTrack{display:block;position:relative;width:100%;aspect-ratio:16/10;overflow:hidden;scroll-snap-type:none}' +
        '.v391HeroTrack .v386HeroSlide{position:absolute;inset:0;flex:none;width:100%;height:100%;aspect-ratio:auto;opacity:0;z-index:1;transition:opacity 1.05s ease;pointer-events:none}' +
        '.v391HeroTrack .v386HeroSlide.on{opacity:1;z-index:2}' +
        '.v391HeroTrack .v391ZoomIn .v388Ken{animation:v391KenIn 4.2s linear both}' +
        '.v391HeroTrack .v391ZoomOut .v388Ken{animation:v391KenOut 4.2s linear both}' +
        '@keyframes v391KenIn{0%{transform:scale(1)}100%{transform:scale(1.08)}}' +
        '@keyframes v391KenOut{0%{transform:scale(1.08)}100%{transform:scale(1)}}' +
        '.v386GalBadge,.v388HeroDots,.v388HeroProg{display:none!important}' +
        '.v388HeroVid{width:100%;height:100%;object-fit:cover;display:block;background:#000}' +
        '.v388HeroDots{position:absolute;left:50%;bottom:16px;transform:translateX(-50%);z-index:4;display:flex;gap:5px;padding:4px 7px;border-radius:999px;background:rgba(17,19,24,.36);align-items:center}' +
        '.v388HeroDot{width:6px;height:6px;padding:0;border:0;border-radius:50%;background:rgba(255,255,255,.5);cursor:pointer}' +
        '.v388HeroDot.on{width:16px;border-radius:999px;background:#FFD43B}' +
        '.v388HeroProg{position:absolute;left:0;right:0;bottom:0;height:3px;z-index:4;background:rgba(255,255,255,.18);pointer-events:none}' +
        '.v388HeroProgFill{display:block;height:100%;width:0;background:#FFD43B;border-radius:0 3px 3px 0}' +
        '.v388Hero.playing .v388HeroProgFill{animation:v388Prog 3.8s linear forwards}' +
        '.v388Hero.paused .v388HeroProgFill{animation-play-state:paused}' +
        '@keyframes v388Prog{0%{width:0}100%{width:100%}}' +
        /* v388 64번: 홍보 영상 링크 */
        '.v388PromoVid{margin:10px 14px 0;display:flex;flex-direction:column;gap:6px}' +
        '.v388PromoVidHead{display:flex;align-items:baseline;gap:8px}' +
        '.v388PromoVidHead b{font-size:13.5px;font-weight:900}' +
        '.v388PromoVidHead span{margin-left:auto;font-size:10.5px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v388PromoVidHead span{color:#9AA4B5}' +
        '.v388EmbedBox{position:relative;width:100%;aspect-ratio:16/9;border-radius:14px;overflow:hidden;background:#000}' +
        '.v388EmbedBox iframe{position:absolute;inset:0;width:100%;height:100%;border:0;display:block}' +
        '.v388ReelsBtn{display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:14px;border:1.5px solid #C13584;background:linear-gradient(135deg,#833AB4,#C13584,#FD1D1D);color:#fff;font-size:13px;font-weight:900;text-decoration:none;cursor:pointer}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  가게 디지털 명함
   * ------------------------------------------------------------------ */
  function shopCardData(shop, C) {
    var s = shop || {};
    var intro = firstIntro(s, C);
    var title = shopCatLabelOf(s, C) || (C && C.catLabel ? C.catLabel(s.category) : String(s.category || ''));
    var tag = String(s.promoBenefitText || s.couponText || '').trim() || intro;
    tag = tag.length > 70 ? tag.slice(0, 70) + '…' : tag;
    var addr = [s.address || s.localAddress || '', s.region || s.city || ''].filter(function (x) { return !!x; }).join(', ');
    var th = null;
    try { if (window.jb373Card && typeof window.jb373Card.myTheme === 'function') th = window.jb373Card.myTheme(); } catch (e0) { }
    return {
      name: s.name || '', company: s.name || '', title: title, tagline: tag,
      address: addr, city: s.region || s.city || '', handle: '', country: '',
      userId: s.ownerUid || '', hours: s.hours || '', theme: th, shopId: s.shopId || ''
    };
  }
  function shopCardText(d) {
    var lines = [];
    lines.push('[가게 명함] ' + (d.name || ''));
    if (d.title) lines.push('업종 · ' + d.title);
    if (d.tagline) lines.push(d.tagline);
    if (d.address) lines.push('주소 · ' + d.address);
    if (d.hours) lines.push('영업시간 · ' + d.hours);
    lines.push('June bee BeeChat 1:1 문의 · 예약');
    return lines.join('\n');
  }
  function shopCardHtml(d) {
    var C = window.jb373Card;
    if (C && typeof C.cardHtml === 'function') {
      try {
        var data = { name: d.name, company: d.company, title: d.title, tagline: d.tagline, address: d.address, theme: d.theme };
        return C.cardHtml(data);
      } catch (e0) { }
    }
    return '<div class="v386ShopCardFallback"><b>' + esc(d.name || '') + '</b><span>' + esc(d.title || '') + '</span><span>' + esc(d.tagline || '') + '</span><span>' + esc(d.address || '') + '</span></div>';
  }

  window.jb386Booking = {
    version: VERSION, LS_RECENT: LS_RECENT, LS_FAV: LS_FAV, CATS: CATS, V388_ADVANCE_MS: V388_ADVANCE_MS,
    injectCss: injectCss, catGroup: catGroup, filterByCat: filterByCat, filterByQuery: filterByQuery,
    recentList: recentList, recentRecord: recentRecord, favMap: favMap, isFav: isFav, toggleFav: toggleFav,
    homeHtml: homeHtml, detailHtml: detailHtml, sortShops: sortShops, optionsOf: optionsOf,
    shopCardData: shopCardData, shopCardText: shopCardText, shopCardHtml: shopCardHtml,
    promoSlides: promoSlides, adCardHtml: adCardHtml, masonryHtml: masonryHtml,
    parsePromoLink: parsePromoLink, normalizePromoLink: normalizePromoLink, promoLinkHtml: promoLinkHtml,
    cityAliasGroup: cityAliasGroup
  };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { try { injectCss(); } catch (e) { } });
      else injectCss();
      setTimeout(function () { try { injectCss(); } catch (e2) { } }, 300);
    }
  } catch (eI) { }
})();
