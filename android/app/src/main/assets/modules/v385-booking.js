/* =====================================================================
   v385 ② 예약 · 오너 모드 도우미 — 31번 · 35~40번
   ---------------------------------------------------------------------
   31번 안심 가격 체크 — 같은 도시·품목의 지역 평균가(로컬 집계 · 0원)와 비교 문구
         · 평균 이하/비슷함: 「이 지역 평균보다 약 N% 저렴해요」 / 「평균 수준이에요」
         · 평균보다 30% 이상 높음: 「이 지역 평균보다 조금 높아요」
         · 표본 부족: 「비교 데이터 수집 중」
   37번 블로그형 소개글 블록 — 글/사진 블록 정리 · 렌더링 · 글씨체·크기·사진 크기
   38번 PREMIUM 전용 할인권 배너 틀 렌더링
   39번 구글 지도 공유 링크(@lat,lng · ?q=lat,lng · ll=lat,lng · !3d!4d) / 주소에서 좌표 자동 추출
   40번 저장 알림 · 진동(햅틱) 피드백
   · index.html 무증가 — v347-gems v385-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 385;
  if (window.jb385Booking) return;

  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  function enc(x) { return encodeURIComponent(String(x == null ? '' : x)); }

  var LS_STATS = 'jb385_price_stats_v1';
  var LS_LOCAL_SHOP = 'jb385_shop_local_v1:';

  /* =====================================================================
     40번 저장 알림 + 진동(햅틱)
     ===================================================================== */
  function haptic(ms) {
    ms = Number(ms) || 25;
    try {
      var B = window.AndroidBridge;
      if (B && typeof B.hapticFeedback === 'function') {
        try { if (B.hapticFeedback('tap')) { haptic._last = 'native'; return true; } } catch (e0) { }
      }
    } catch (e1) { }
    try {
      if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') {
        var ok = navigator.vibrate(ms);
        haptic._last = 'vibrate:' + ms;
        return ok !== false;
      }
    } catch (e2) { }
    return false;
  }
  function savedFeedback(ms) { return haptic(ms || 25); }

  /* =====================================================================
     39번 위치 자동 추출 — 구글 지도 링크 · 좌표 문자열 · (온라인) 주소 검색
     ===================================================================== */
  function validCoord(lat, lng) {
    lat = Number(lat); lng = Number(lng);
    if (!isFinite(lat) || !isFinite(lng)) return false;
    if (Math.abs(lat) > 90 || Math.abs(lng) > 180) return false;
    if (lat === 0 && lng === 0) return false;
    return true;
  }
  function parseCoordsFromText(text) {
    var s = String(text == null ? '' : text).trim();
    if (!s) return null;
    try { s = s.replace(/%2C/gi, ',').replace(/%40/g, '@').replace(/＋/g, '+'); } catch (e0) { }
    var pats = [
      /* @13.7373,100.5600 · @13.7373,100.5600,17z */
      /@\s*(-?\d{1,2}\.\d{2,})\s*,\s*(-?\d{1,3}\.\d{2,})/,
      /* !3d13.7373!4d100.5600 (place 핀) */
      /!3d\s*(-?\d{1,2}\.\d{2,})[^!]*!4d\s*(-?\d{1,3}\.\d{2,})/,
      /* ?q=13.7373,100.5600 · &query= · &ll= · &sll= · &center= · &destination= */
      /[?&](?:q|query|ll|sll|center|destination|daddr|saddr|cp)\s*=\s*(-?\d{1,2}\.\d{2,})\s*[,%\s]+\s*(-?\d{1,3}\.\d{2,})/i,
      /* /@ 없이 maps/13.7373,100.5600 */
      /maps\/\s*(-?\d{1,2}\.\d{2,})\s*,\s*(-?\d{1,3}\.\d{2,})/i,
      /* 좌표만: 13.7373, 100.5600 · 13.7373 100.5600 */
      /^\s*(-?\d{1,2}\.\d{2,})\s*[, ]\s*(-?\d{1,3}\.\d{2,})\s*$/
    ];
    for (var i = 0; i < pats.length; i++) {
      var m = pats[i].exec(s);
      if (m && validCoord(m[1], m[2])) return { lat: Number(m[1]), lng: Number(m[2]), source: 'text' };
    }
    return null;
  }
  /* 구글 지도 링크인데 좌표가 없으면(단축 링크 등) 안내용으로 구분 */
  function looksLikeMapLink(text) {
    var s = String(text || '');
    return /(google\.[a-z.]+\/maps|maps\.app\.goo\.gl|goo\.gl\/maps|maps\.google)/i.test(s);
  }
  /* 주소 → 좌표 (무료 OpenStreetMap Nominatim · 실패/오프라인 시 null, 저장된 좌표는 유지) */
  function geocodeAddress(address, cb) {
    var q = String(address || '').trim();
    if (!q || typeof fetch !== 'function') { try { cb(null); } catch (e0) { } return; }
    var done = false;
    function fin(v) { if (done) return; done = true; try { cb(v); } catch (e) { } }
    var tm = setTimeout(function () { fin(null); }, 4500);
    try {
      fetch('https://nominatim.openstreetmap.org/search?format=json&limit=1&q=' + enc(q), { method: 'GET', headers: { 'Accept': 'application/json' } })
        .then(function (res) { return res && res.json ? res.json() : null; })
        .then(function (j) {
          clearTimeout(tm);
          if (j && j.length && validCoord(j[0].lat, j[0].lon)) fin({ lat: Number(j[0].lat), lng: Number(j[0].lon), source: 'geocode' });
          else fin(null);
        }, function () { clearTimeout(tm); fin(null); });
    } catch (e1) { clearTimeout(tm); fin(null); }
  }
  /* v393 74번-3: maps.app.goo.gl 같은 단축 링크 — 브라우저 fetch 리다이렉트 가능 범위에서 최종 URL 의 좌표를 읽는다. CORS 등으로 막히면 null */
  function isShortMapLink(text) {
    return /(maps\.app\.goo\.gl|goo\.gl\/maps|goo\.gl\/[A-Za-z0-9_-]+\/maps|g\.co\/kgs)/i.test(String(text || ''));
  }
  function expandShortMapLink(url, cb) {
    var s = String(url || '').trim();
    var done = false;
    function fin(v) { if (done) return; done = true; try { cb(v || null); } catch (e0) { } }
    if (!s || !isShortMapLink(s) || typeof fetch !== 'function') { fin(null); return null; }
    var tm = setTimeout(function () { fin(null); }, 2500);
    try {
      fetch(s, { method: 'GET', redirect: 'follow' }).then(function (res) {
        var finalUrl = (res && res.url) ? String(res.url) : '';
        if (finalUrl) {
          var c1 = parseCoordsFromText(finalUrl);
          if (c1) { clearTimeout(tm); fin(c1); return; }
          /* 최종 URL 에 좌표가 없으면 HTML 본문에서라도 @lat,lng / !3d!4d 를 찾아 본다 */
          if (res && typeof res.text === 'function') {
            return res.text().then(function (tx) {
              clearTimeout(tm);
              var c2 = parseCoordsFromText(String(tx || '').slice(0, 200000));
              fin(c2);
            }, function () { clearTimeout(tm); fin(null); });
          }
        }
        clearTimeout(tm); fin(null);
      }, function () { clearTimeout(tm); fin(null); });
    } catch (e1) { clearTimeout(tm); fin(null); }
    return null;
  }
  /* 링크/주소에서 우선 텍스트로 좌표를 뽑고, 단축 링크는 fetch 확장을 시도한 뒤, 없으면 주소만 있을 때 온라인 검색을 시도한다 */
  function extractLocation(text, address, cb) {
    var c = parseCoordsFromText(text);
    if (c) { try { cb(c, true); } catch (e0) { } return c; }
    var tryAddr = function () {
      if (address) {
        geocodeAddress(address, function (g) {
          try { cb(g ? { lat: g.lat, lng: g.lng, source: 'geocode' } : null, false); } catch (e1) { }
        });
      } else { try { cb(null, true); } catch (e2) { } }
    };
    if (isShortMapLink(text)) {
      expandShortMapLink(text, function (sc) {
        if (sc) { try { cb({ lat: sc.lat, lng: sc.lng, source: 'shortlink' }, true); } catch (e3) { } }
        else tryAddr();
      });
      return null;
    }
    tryAddr();
    return null;
  }

  /* =====================================================================
     31번 안심 가격 체크 — 같은 도시·품목 지역 평균가(중앙값) 비교
     ===================================================================== */
  function norm(s) {
    return String(s == null ? '' : s).toLowerCase().replace(/\s+/g, ' ').replace(/[()\[\]{}·・,.\-_/]/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function tokens(s) { return norm(s).split(' ').filter(function (x) { return x.length >= 2; }); }
  function statsAll() { var o = lsJson(LS_STATS, {}); return (o && typeof o === 'object') ? o : {}; }
  function saveStats(o) { try { lsSet(LS_STATS, JSON.stringify(o)); } catch (e) { } }
  function statKey(city, item) { return norm(city) + '|' + norm(item); }
  function recordPrice(city, item, currency, amount, src) {
    try {
      city = String(city || '').trim(); item = String(item || '').trim();
      currency = String(currency || 'THB').toUpperCase();
      amount = Number(amount);
      if (!city || !item || !(amount > 0) || !isFinite(amount)) return false;
      if (src == null || src === '') src = 'anon_' + Math.round(amount);
      var o = statsAll(); var k = statKey(city, item);
      var cur = o[k];
      if (!cur || typeof cur !== 'object') cur = { city: city, item: item, currency: currency, bySrc: {} };
      if (String(cur.currency || '').toUpperCase() !== currency) return false;
      cur.bySrc = cur.bySrc || {};
      cur.bySrc[String(src)] = Math.round(amount * 100) / 100;
      var keys = Object.keys(cur.bySrc); if (keys.length > 80) { delete cur.bySrc[keys[0]]; }
      o[k] = cur; saveStats(o);
      return true;
    } catch (e) { return false; }
  }
  /* 상점 상세(sections/items)에서 가격 표본을 조용히 모은다 (원가 0원 · 로컬 집계) */
  function seedFromShop(shop) {
    try {
      if (!shop || !Array.isArray(shop.sections)) return 0;
      var city = String(shop.region || shop.city || '').trim();
      if (!city) return 0;
      var n = 0;
      for (var i = 0; i < shop.sections.length; i++) {
        var sec = shop.sections[i]; if (!sec || sec.enabled === false) continue;
        var its = sec.items || [];
        for (var j = 0; j < its.length; j++) {
          var it = its[j]; if (!it || it.quoteOnly) continue;
          var amt = Number(it.price) || 0; if (!(amt > 0)) continue;
          var src = String(shop.shopId || shop.name || '') + ':' + String(it.id || it.name || j);
          if (recordPrice(city, it.name || '', it.currency || 'THB', amt, src)) n++;
        }
      }
      return n;
    } catch (e) { return 0; }
  }
  function medianOf(arr) {
    var a = arr.slice().sort(function (x, y) { return x - y; });
    if (!a.length) return 0;
    var m = Math.floor(a.length / 2);
    return (a.length % 2) ? a[m] : (a[m - 1] + a[m]) / 2;
  }
  function valuesFor(city, item, currency, selfSrc) {
    var o = statsAll(); var ck = norm(city), ccy = String(currency || 'THB').toUpperCase();
    var k = statKey(city, item); var out = [];
    function pushFrom(rec) {
      if (!rec || String(rec.currency || '').toUpperCase() !== ccy) return;
      var by = rec.bySrc || {};
      for (var s in by) {
        if (!Object.prototype.hasOwnProperty.call(by, s)) continue;
        if (selfSrc && String(s) === String(selfSrc)) continue;
        var v = Number(by[s]); if (isFinite(v) && v > 0) out.push(v);
      }
    }
    if (o[k]) pushFrom(o[k]);
    if (out.length < 3) {
      /* 같은 도시·통화에서 품목 이름이 겹치는 표본까지 보탠다 (예: 「타이 마사지 60분」 ↔ 「타이 마사지」) */
      var tk = tokens(item);
      for (var key in o) {
        if (!Object.prototype.hasOwnProperty.call(o, key)) continue;
        if (key === k) continue;
        var rec = o[key]; if (!rec || norm(rec.city) !== ck) continue;
        var rt = tokens(rec.item); var ov = false;
        for (var a = 0; a < tk.length && !ov; a++) if (rt.indexOf(tk[a]) >= 0) ov = true;
        if (ov) pushFrom(rec);
      }
    }
    return out;
  }
  var MIN_SAMPLE = 5;
  /* =====================================================================
     v392 (안심 가격 체크 기준 정정) — 0원 내장 주요 여행지 × 대표 품목 평균 시세표
       · 입점 표본이 5곳 미만이어도 해당 가게 city/region 기준으로 매칭되는 현지 평균 시세(근사값)와 바로 비교
       · 실입점 표본이 5곳 이상 모이면 실측 중앙값으로 전환
       · 기준표에 없는 도시·품목만 「비교 데이터 수집 중」 (탭 → AI 안심 가격 체크)
     ===================================================================== */
  var REF_CITY = {
    '방콕': { key: 'bangkok', label: '방콕', cur: 'THB', mul: 1.00 }, 'bangkok': { key: 'bangkok', label: '방콕', cur: 'THB', mul: 1.00 },
    '파타야': { key: 'pattaya', label: '파타야', cur: 'THB', mul: 0.92 }, 'pattaya': { key: 'pattaya', label: '파타야', cur: 'THB', mul: 0.92 },
    '치앙마이': { key: 'chiangmai', label: '치앙마이', cur: 'THB', mul: 0.82 }, 'chiangmai': { key: 'chiangmai', label: '치앙마이', cur: 'THB', mul: 0.82 }, 'chiang mai': { key: 'chiangmai', label: '치앙마이', cur: 'THB', mul: 0.82 },
    '푸켓': { key: 'phuket', label: '푸켓', cur: 'THB', mul: 1.10 }, 'phuket': { key: 'phuket', label: '푸켓', cur: 'THB', mul: 1.10 },
    '다낭': { key: 'danang', label: '다낭', cur: 'VND', mul: 0.88 }, 'danang': { key: 'danang', label: '다낭', cur: 'VND', mul: 0.88 }, 'da nang': { key: 'danang', label: '다낭', cur: 'VND', mul: 0.88 },
    '나트랑': { key: 'nhatrang', label: '나트랑', cur: 'VND', mul: 0.92 }, 'nhatrang': { key: 'nhatrang', label: '나트랑', cur: 'VND', mul: 0.92 }, 'nha trang': { key: 'nhatrang', label: '나트랑', cur: 'VND', mul: 0.92 },
    '호치민': { key: 'hochiminh', label: '호치민', cur: 'VND', mul: 0.95 }, 'hochiminh': { key: 'hochiminh', label: '호치민', cur: 'VND', mul: 0.95 }, 'ho chi minh': { key: 'hochiminh', label: '호치민', cur: 'VND', mul: 0.95 },
    '하노이': { key: 'hanoi', label: '하노이', cur: 'VND', mul: 0.85 }, 'hanoi': { key: 'hanoi', label: '하노이', cur: 'VND', mul: 0.85 },
    '발리': { key: 'bali', label: '발리', cur: 'IDR', mul: 0.95 }, 'bali': { key: 'bali', label: '발리', cur: 'IDR', mul: 0.95 },
    '오사카': { key: 'osaka', label: '오사카', cur: 'JPY', mul: 1.50 }, 'osaka': { key: 'osaka', label: '오사카', cur: 'JPY', mul: 1.50 },
    '도쿄': { key: 'tokyo', label: '도쿄', cur: 'JPY', mul: 1.65 }, 'tokyo': { key: 'tokyo', label: '도쿄', cur: 'JPY', mul: 1.65 }
  };
  /* 1 USD 대비 통화 근사 환율 (2026-12 기준 근사값) */
  var REF_USD = { THB: 35, VND: 25000, IDR: 15700, JPY: 150, KRW: 1400, USD: 1, MYR: 4.4, SGD: 1.35, CNY: 7.2, PHP: 57, TWD: 32, HKD: 7.8, EUR: 0.92 };
  /* 방콕 기준 시간당 평균 시세(THB) — 타이 60분 450 · 아로마 60분 600 · 발 60분 420 · 스파/패키지 60분 750 */
  var REF_HOUR = { thai: 450, aroma: 600, foot: 420, spa: 750 };
  function refCityOf(city) {
    var c = String(city || '').trim(); if (!c) return null;
    if (REF_CITY[c]) return REF_CITY[c];
    var l = c.toLowerCase();
    for (var k in REF_CITY) { if (Object.prototype.hasOwnProperty.call(REF_CITY, k)) { if (k.toLowerCase() === l) return REF_CITY[k]; } }
    try {
      var q = c.replace(/\s*(시|도|특별시|특별자치시|카운티)$/g, '').trim().toLowerCase();
      if (!q || q.length < 2) return null;
      for (var k2 in REF_CITY) { if (Object.prototype.hasOwnProperty.call(REF_CITY, k2)) { var kk = String(k2).toLowerCase(); if (kk.indexOf(q) === 0 || q.indexOf(kk) === 0) return REF_CITY[k2]; } }
    } catch (e0) { }
    return null;
  }
  function refClassOf(item) {
    var s = norm(item); if (!s) return null;
    var hours = 1;
    var dm = s.match(/(\d{2,3})\s*(분|min|mins|minute|minutes)?/);
    if (dm) { var d = Number(dm[1]); if (d >= 15 && d <= 600) hours = d / 60; }
    var k = '';
    if (/타이|thai/.test(s)) k = 'thai';
    else if (/아로마|aroma|오일|oil/.test(s)) k = 'aroma';
    else if (/발|foot/.test(s)) k = 'foot';
    else if (/스파|spa|패키지|package|코스|course/.test(s)) k = 'spa';
    if (!k) return null;
    if (hours < 0.5) hours = 1;
    return { k: k, hours: hours };
  }
  function roundRefPrice(v) {
    v = Number(v) || 0;
    if (v >= 100000) return Math.round(v / 10000) * 10000;
    if (v >= 10000) return Math.round(v / 1000) * 1000;
    if (v >= 1000) return Math.round(v / 100) * 100;
    return Math.round(v / 50) * 50;
  }
  /* 해당 가게의 도시(shop.city || shop.region) 기준으로 동적 매칭한 내장 평균 시세 */
  function refPriceFor(city, item, currency) {
    var rc = refCityOf(city); if (!rc) return null;
    var cls = refClassOf(item); if (!cls) return null;
    var thb = REF_HOUR[cls.k] * cls.hours * rc.mul;
    var target = String(currency || rc.cur || 'THB').toUpperCase();
    var amount;
    if (target === rc.cur) amount = thb;
    else if (REF_USD[target] && REF_USD[rc.cur]) amount = (thb / REF_USD[rc.cur]) * REF_USD[target];
    else amount = thb;
    amount = roundRefPrice(amount);
    if (!(amount > 0)) return null;
    return { city: rc.key, label: rc.label, amount: amount, currency: target, hours: cls.hours, classKey: cls.k };
  }
  function fmtRefAmt(amount, currency) { return comma(amount) + ' ' + String(currency || 'THB').toUpperCase(); }
  function checkPrice(input) {
    input = input || {};
    var city = String(input.city || '').trim();
    var item = String(input.item || '').trim();
    var currency = String(input.currency || 'THB').toUpperCase();
    var amount = Number(input.amount) || 0;
    var ref = refPriceFor(city, item, currency);
    if (!city || !item || !(amount > 0)) {
      if (ref) return { level: 'none', pct: 0, median: ref.amount, sample: 0, source: 'ref', ref: ref, text: '비교 데이터 수집 중' };
      return { level: 'none', pct: 0, median: 0, sample: 0, source: 'none', text: '비교 데이터 수집 중' };
    }
    var vals = valuesFor(city, item, currency, input.selfSrc);
    if (vals.length >= MIN_SAMPLE) {
      /* v392: 실입점 표본이 5곳 이상 충분히 모이면 실측 중앙값으로 전환 */
      var med = medianOf(vals);
      if (med > 0) {
        var ratio = amount / med;
        if (ratio <= 0.95) { var pct = Math.max(1, Math.round((1 - ratio) * 100)); return { level: 'low', pct: pct, median: med, sample: vals.length, source: 'data', text: '이 지역 평균보다 약 ' + pct + '% 저렴해요' }; }
        if (ratio >= 1.3) return { level: 'high', pct: Math.round((ratio - 1) * 100), median: med, sample: vals.length, source: 'data', text: '이 지역 평균보다 조금 높아요' };
        return { level: 'avg', pct: 0, median: med, sample: vals.length, source: 'data', text: '평균 수준이에요' };
      }
    }
    if (ref) {
      /* v392: 0원 내장 평균 시세표(근사값)와 비교 — 도시명은 항상 해당 가게의 city/region 에서 동적으로 */
      var base = ref.amount, r2 = amount / base, label = ref.label + ' 평균 시세(약 ' + fmtRefAmt(base, ref.currency) + ')';
      if (r2 <= 0.95) { var p2 = Math.max(1, Math.round((1 - r2) * 100)); return { level: 'low', pct: p2, median: base, sample: vals.length, source: 'ref', ref: ref, text: label + '보다 약 ' + p2 + '% 저렴해요' }; }
      if (r2 >= 1.3) return { level: 'high', pct: Math.round((r2 - 1) * 100), median: base, sample: vals.length, source: 'ref', ref: ref, text: label + '보다 조금 높아요' };
      return { level: 'avg', pct: 0, median: base, sample: vals.length, source: 'ref', ref: ref, text: label + '와 비슷한 평균 수준이에요' };
    }
    return { level: 'none', pct: 0, median: 0, sample: vals.length, source: 'none', text: '비교 데이터 수집 중' };
  }
  function fairText(res) {
    res = res || checkPrice({});
    return '안심 가격 체크 · ' + String(res.text || '비교 데이터 수집 중');
  }

  /* =====================================================================
     37번 블로그형 소개글 블록
     ===================================================================== */
  var FONTS = ['gothic', 'serif', 'round'];
  var SIZES = ['sm', 'md', 'lg'];
  var PHOTO_SIZES = ['sm', 'md', 'lg', 'full'];
  var ALIGNS = ['left', 'center', 'right'];
  function pick(v, arr, def) { v = String(v || ''); return arr.indexOf(v) >= 0 ? v : def; }
  function safeUrl(u) {
    u = String(u == null ? '' : u).trim();
    if (/["'<>]/.test(u)) return '';   /* v394 P2-1: URL 에 따옴표·꺾쇠가 들어가면 버린다 */
    if (/^data:image\//i.test(u) || /^https?:\/\//i.test(u)) return u;
    /* v398 99번: 워커가 /media/shops/... 상대 경로를 돌려줘도 소개글 사진 블록이 버려지지 않게 허용(렌더 시 API_BASE 프리펜드) */
    if (/^\/?media\/shops\//i.test(u)) return u;
    if (/^\/\//.test(u)) return u;
    return '';
  }
  function normalizeBlocks(arr) {
    var out = [];
    if (!Array.isArray(arr)) return out;
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i]; if (!b || typeof b !== 'object') continue;
      if (b.type === 'photo') {
        var url = safeUrl(b.url); if (!url) continue;
        /* v392 73번: 사진 정렬(왼쪽/가운데/오른쪽) · 크기(작게/중간/크게/가로 가득) 유지 */
        out.push({ type: 'photo', url: url, size: pick(b.size, PHOTO_SIZES, 'md'), align: pick(b.align, ALIGNS, 'center') });
      } else if (b.type === 'quote') {
        /* v386: 인용구 블록 — 기존 text/photo 형식은 그대로, quote/divider 만 추가 */
        var qt = String(b.text == null ? '' : b.text);
        if (!qt.trim()) continue;
        out.push({ type: 'quote', text: qt, font: pick(b.font, FONTS, 'serif'), size: pick(b.size, SIZES, 'lg') });
      } else if (b.type === 'divider') {
        out.push({ type: 'divider' });
      } else {
        var tx = String(b.text == null ? '' : b.text);
        if (!tx.trim()) continue;
        out.push({ type: 'text', text: tx, font: pick(b.font, FONTS, 'gothic'), size: pick(b.size, SIZES, 'md') });
      }
    }
    return out;
  }
  function blocksFromLegacy(desc) {
    var tx = String(desc == null ? '' : desc);
    return tx.trim() ? [{ type: 'text', text: tx, font: 'gothic', size: 'md' }] : [];
  }
  function blockTextJoin(blocks, maxLen) {
    var a = normalizeBlocks(blocks), out = [];
    for (var i = 0; i < a.length; i++) { if (a[i].type === 'text') out.push(a[i].text); else if (a[i].type === 'quote') out.push(a[i].text); }
    var s = out.join('\n').trim();
    var max = Number(maxLen) || 2000;
    return s.length > max ? s.slice(0, max) : s;
  }
  function renderBlocks(blocks) {
    var a = normalizeBlocks(blocks); if (!a.length) return '';
    var h = '<div class="v385BlogBlocks" id="v381BkBlocks">';
    for (var i = 0; i < a.length; i++) {
      var b = a[i];
      if (b.type === 'photo') {
        var rmuUrl385 = b.url; try { if (typeof window.v398ResolveMediaUrl === 'function') rmuUrl385 = window.v398ResolveMediaUrl(b.url); } catch (eRM385) { }
        h += '<div class="v385Blk v385BlkPhoto v385Photo-' + b.size + ' v385Align-' + (b.align || 'center') + '" data-btype="photo" data-align="' + esc(b.align || 'center') + '"><img src="' + esc(rmuUrl385) + '" alt="" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}"></div>';
      } else if (b.type === 'quote') {
        h += '<blockquote class="v386BlkQuote v385Font-' + b.font + ' v385Size-' + b.size + '" data-btype="quote">' + esc(b.text).replace(/\n/g, '<br>') + '</blockquote>';
      } else if (b.type === 'divider') {
        h += '<div class="v386BlkHr" data-btype="divider"><span></span></div>';
      } else {
        h += '<div class="v385BlkOut v385Font-' + b.font + ' v385Size-' + b.size + '" data-btype="text">' + esc(b.text).replace(/\n/g, '<br>') + '</div>';
      }
    }
    h += '</div>';
    return h;
  }
  function promoBannerHtml(text, pct) {
    var tx = String(text == null ? '' : text).trim();
    var p = Number(pct) || 0; if (!isFinite(p) || p < 0) p = 0; if (p > 90) p = 90;
    if (!tx && !p) return '';
    var badge = p > 0 ? ('PREMIUM -' + Math.round(p) + '%') : 'PREMIUM';
    var sub = tx ? esc(tx) : ('프리미엄 회원 ' + Math.round(p) + '% 할인');
    return '<div class="v385PromoBanner" id="v381BkPromoBanner" data-pct="' + Math.round(p) + '">' +
      '<span class="v385PromoBadge">' + esc(badge) + '</span>' +
      '<div class="v385PromoBody"><b>프리미엄 회원 전용 할인권</b><small>' + sub + '</small></div>' +
      '</div>';
  }

  /* =====================================================================
     35~38번 공통 — 상점 표시 보완 (로컬 캐시 폴백 · 영업시간 · 평점 · 금액)
     ===================================================================== */
  function readLocalShop(shopId) {
    if (!shopId) return {};
    var o = lsJson(LS_LOCAL_SHOP + String(shopId), {});
    return (o && typeof o === 'object') ? o : {};
  }
  function writeLocalShop(shopId, o) {
    if (!shopId) return false;
    try { lsSet(LS_LOCAL_SHOP + String(shopId), JSON.stringify(o || {})); return true; } catch (e) { return false; }
  }
  function withLocalShop(shop) {
    if (!shop || typeof shop !== 'object') return shop;
    var lc = readLocalShop(shop.shopId);
    var out = {};
    for (var k in shop) if (Object.prototype.hasOwnProperty.call(shop, k)) out[k] = shop[k];
    if (!out.hours && lc.hours) out.hours = lc.hours;
    if (!out.promoBenefitText && lc.promoBenefitText) out.promoBenefitText = lc.promoBenefitText;
    if ((!Array.isArray(out.introBlocks) || !out.introBlocks.length) && Array.isArray(lc.introBlocks) && lc.introBlocks.length) out.introBlocks = lc.introBlocks;
    if (!out.couponText && (out.promoBenefitText || lc.promoBenefitText)) out.couponText = out.promoBenefitText || lc.promoBenefitText;
    /* v388 60·64번: 대표 사진(cover) · 짧은 영상(promoVideo) · 홍보 영상 링크(promoVideoLink/Kind) — 서버가 비워 보내도 로컬 캐시로 이어서 보여 준다 */
    if (!out.cover && lc.cover) out.cover = lc.cover;
    if (!out.promoVideo && lc.promoVideo) out.promoVideo = lc.promoVideo;
    if (!out.promoVideoLink && lc.promoVideoLink) out.promoVideoLink = lc.promoVideoLink;
    if (!out.promoVideoKind && lc.promoVideoKind) out.promoVideoKind = lc.promoVideoKind;
    if (!out.bizStatus && lc.bizStatus) out.bizStatus = lc.bizStatus;
    if (!out.categoryLabel && lc.categoryLabel) out.categoryLabel = lc.categoryLabel;
    /* v394: 취소 규정 · 할인권 ON/OFF·할인율 · 현지 시간대(tz) 로컬 캐시 폴백 */
    if (out.cancelCutoffHours == null && lc.cancelCutoffHours != null) out.cancelCutoffHours = lc.cancelCutoffHours;
    if (out.cancelNoRefund == null && lc.cancelNoRefund != null) out.cancelNoRefund = lc.cancelNoRefund;
    if (out.promoBenefitEnabled == null && lc.promoBenefitEnabled != null) out.promoBenefitEnabled = lc.promoBenefitEnabled;
    if (out.promoDiscountPct == null && lc.promoDiscountPct != null) out.promoDiscountPct = lc.promoDiscountPct;
    if (!out.tz && lc.tz) out.tz = lc.tz;
    if (!out.breakStart && lc.breakStart) out.breakStart = lc.breakStart;
    if (!out.breakEnd && lc.breakEnd) out.breakEnd = lc.breakEnd;
    if ((!Array.isArray(out.closedDates) || !out.closedDates.length) && Array.isArray(lc.closedDates) && lc.closedDates.length) out.closedDates = lc.closedDates;
    out._localFallback = !!(lc && lc.at);
    return out;
  }
  /* 영업시간 · 평점 · 금액 한 줄 */
  function minPriceOf(shop) {
    try {
      if (shop && shop.priceFrom != null && isFinite(Number(shop.priceFrom)) && Number(shop.priceFrom) > 0) {
        return { amount: Number(shop.priceFrom), currency: shop.currency || 'THB' };
      }
      var min = 0, cur = '';
      var secs = (shop && Array.isArray(shop.sections)) ? shop.sections : [];
      for (var i = 0; i < secs.length; i++) {
        if (!secs[i] || secs[i].enabled === false) continue;
        var its = secs[i].items || [];
        for (var j = 0; j < its.length; j++) {
          var it = its[j]; if (!it || it.quoteOnly) continue;
          var p = Number(it.price) || 0;
          if (p > 0 && (!min || p < min)) { min = p; cur = it.currency || shop.currency || 'THB'; }
        }
      }
      return min ? { amount: min, currency: cur || 'THB' } : null;
    } catch (e) { return null; }
  }
  function comma(n) { var x = Math.round(Number(n) || 0); return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function metaLine(shop) {
    var parts = [];
    if (shop && shop.hours) parts.push(String(shop.hours));
    var rt = shop && (shop.rating != null ? shop.rating : (shop.ratingAvg != null ? shop.ratingAvg : shop.rating_avg));
    if (rt != null && rt !== '' && isFinite(Number(rt)) && Number(rt) > 0) {
      var rc = shop.reviewCount != null ? shop.reviewCount : (shop.reviews != null ? shop.reviews : shop.review_count);
      parts.push('★ ' + (Math.round(Number(rt) * 10) / 10) + (rc ? ' (' + rc + ')' : ''));
    }
    var mp = minPriceOf(shop);
    if (mp) parts.push(comma(mp.amount) + ' ' + String(mp.currency || 'THB').toUpperCase() + '~');
    return parts.join(' · ');
  }
  function thumbOf(shop) {
    try {
      var ph = (shop && Array.isArray(shop.photos)) ? shop.photos : [];
      /* v388 60번: 대표 사진(cover)을 카드 썸네일로 먼저 쓰고, 없으면 첫 사진 */
      if (shop && shop.cover && safeUrl(shop.cover)) return safeUrl(shop.cover);
      if (ph.length && safeUrl(ph[0])) return safeUrl(ph[0]);
      if (shop && shop.thumb && safeUrl(shop.thumb)) return safeUrl(shop.thumb);
    } catch (e) { }
    return '';
  }

  window.jb385Booking = {
    version: VERSION, LS_STATS: LS_STATS, LS_LOCAL_SHOP: LS_LOCAL_SHOP, MIN_SAMPLE: MIN_SAMPLE,
    FONTS: FONTS, SIZES: SIZES, PHOTO_SIZES: PHOTO_SIZES,
    haptic: haptic, savedFeedback: savedFeedback,
    parseCoordsFromText: parseCoordsFromText, looksLikeMapLink: looksLikeMapLink,
    isShortMapLink: isShortMapLink, expandShortMapLink: expandShortMapLink,
    extractLocation: extractLocation, geocodeAddress: geocodeAddress, validCoord: validCoord,
    recordPrice: recordPrice, seedFromShop: seedFromShop, statsAll: statsAll, statKey: statKey,
    medianOf: medianOf, valuesFor: valuesFor, checkPrice: checkPrice, fairText: fairText,
    normalizeBlocks: normalizeBlocks, blocksFromLegacy: blocksFromLegacy, blockTextJoin: blockTextJoin,
    ALIGNS: ALIGNS, REF_CITY: REF_CITY, REF_HOUR: REF_HOUR, refCityOf: refCityOf, refClassOf: refClassOf, refPriceFor: refPriceFor,
    renderBlocks: renderBlocks, promoBannerHtml: promoBannerHtml,
    readLocalShop: readLocalShop, writeLocalShop: writeLocalShop, withLocalShop: withLocalShop,
    minPriceOf: minPriceOf, metaLine: metaLine, thumbOf: thumbOf,
    safeUrl: safeUrl, esc: esc,
    promoDiscountOf: function (shop) {
      shop = shop || {};
      var en = shop.promoBenefitEnabled;
      if (en === false || en === 'false' || en === 0 || en === '0') return { on: false, pct: 0, text: '' };
      var txt = String(shop.promoBenefitText || shop.couponText || '').trim();
      var pct = Number(shop.promoDiscountPct); if (!isFinite(pct)) pct = 0; pct = Math.max(0, Math.min(90, Math.round(pct)));
      if (!pct && txt) { var m = txt.match(/(\d+)\s*%/); if (m) pct = Math.max(0, Math.min(90, Number(m[1]) || 0)); }
      if (pct > 0) return { on: true, pct: pct, text: txt };
      if (txt) return { on: true, pct: 0, text: txt };
      return { on: false, pct: 0, text: '' };
    }
  };
})();
