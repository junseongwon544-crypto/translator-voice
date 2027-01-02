/* =====================================================================
   v374 🗺️ 지도 길찾기 3-way 0원 딥링크 — modules/v374-maps.js
     · 한국 좌표   → 네이버 지도 / 카카오맵 (선택 시트 · nmap:// · kakaomap:// + 웹 폴백)
     · 중국 본토   → 고덕지도(Amap) (amapuri:// · WGS84 → GCJ-02 보정 + 바이두 선택)
     · 그 외 해외  → 구글 지도 (기존 google.com/maps/dir 링크 그대로)
   · API 키 0원 · 무료 웹 링크 폴백만 쓴다.
   · window.jb374Map = { version, regionOf, toGcj02, parseDest, routeUrls, open, choose }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb374Map) return;
  var VERSION = 374;
  var APPNAME = 'com.junseongwon.translatorvoice';

  function lang() { try { return String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { return 'ko'; } }
  var T = {
    chooseTitle: { ko: '길찾기 앱 선택', en: 'Choose a maps app', ja: '経路アプリを選択', zh: '选择地图应用', th: 'เลือกแอปนำทาง', vi: 'Chọn ứng dụng bản đồ', es: 'Elegir app de mapas', ru:'Выберите приложение «Карты»' },
    naver: { ko: '네이버 지도', en: 'Naver Map', ja: 'Naver 地図', zh: 'Naver 地图', th: 'Naver Map', vi: 'Naver Map', es: 'Naver Map', ru:'Карта Навера' },
    kakao: { ko: '카카오맵', en: 'KakaoMap', ja: 'KakaoMap', zh: 'KakaoMap', th: 'KakaoMap', vi: 'KakaoMap', es: 'KakaoMap', ru:'КакаоКарта' },
    amap: { ko: '고덕지도 (Amap)', en: 'Amap (Gaode)', ja: '高徳地図 (Amap)', zh: '高德地图', th: 'Amap (Gaode)', vi: 'Amap (Gaode)', es: 'Amap (Gaode)', ru:'Амап (Гаоде)' },
    baidu: { ko: '바이두 지도', en: 'Baidu Maps', ja: '百度地図', zh: '百度地图', th: 'Baidu Maps', vi: 'Baidu Maps', es: 'Baidu Maps', ru:'Карты Байду' },
    google: { ko: '구글 지도', en: 'Google Maps', ja: 'Google マップ', zh: 'Google 地图', th: 'Google Maps', vi: 'Google Maps', es: 'Google Maps', ru:'Карты Google' },
    cnNote: { ko: '중국 지도는 좌표 보정(WGS84→GCJ-02)해서 고덕지도로 열어요', en: 'China maps open in Amap with WGS84→GCJ-02 correction', ja: '中国の地図は座標補正(WGS84→GCJ-02)してAmapで開きます', zh: '中国地图经坐标校正(WGS84→GCJ-02)后在高德地图打开', th: 'แผนที่จีนเปิดใน Amap พร้อมแก้พิกัด WGS84→GCJ-02', vi: 'Bản đồ Trung Quốc mở bằng Amap với hiệu chỉnh WGS84→GCJ-02', es: 'Los mapas de China se abren en Amap con corrección WGS84→GCJ-02', ru:'Карты Китая открываются в Amap с коррекцией WGS84 → GCJ-02.' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' }
  };
  function tr(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }
  function toast(m) {
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e1) { }
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }

  /* ---------- 좌표 → 지역 ---------- */
  function inBox(lat, lng, n, s, w, e) { return lat <= n && lat >= s && lng >= w && lng <= e; }
  function regionOf(lat, lng) {
    var la = Number(lat), lo = Number(lng);
    if (!isFinite(la) || !isFinite(lo)) return 'world';
    /* 한국 (제주·울릉·독도 포함) */
    if (la >= 32.8 && la <= 38.9 && lo >= 124.3 && lo <= 131.2) return 'kr';
    /* 중국 본토 — 홍콩·마카오·대만은 구글 지도 유지 */
    if (inBox(la, lo, 22.66, 22.10, 113.83, 114.51)) return 'world';   /* 홍콩 */
    if (inBox(la, lo, 22.23, 22.09, 113.52, 113.61)) return 'world';   /* 마카오 */
    if (inBox(la, lo, 25.4, 21.8, 119.3, 122.1)) return 'world';       /* 대만 */
    if (la >= 18.0 && la <= 53.7 && lo >= 73.4 && lo <= 135.2) return 'cn';
    return 'world';
  }

  /* ---------- WGS84 → GCJ-02 (중국 본토 보정 · 0원 수식) ---------- */
  var A = 6378245.0, EE = 0.00669342162296594323;
  function tLat(x, y) {
    var r = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * Math.sqrt(Math.abs(x));
    r += (20.0 * Math.sin(6.0 * x * Math.PI) + 20.0 * Math.sin(2.0 * x * Math.PI)) * 2.0 / 3.0;
    r += (20.0 * Math.sin(y * Math.PI) + 40.0 * Math.sin(y / 3.0 * Math.PI)) * 2.0 / 3.0;
    r += (160.0 * Math.sin(y / 12.0 * Math.PI) + 320 * Math.sin(y * Math.PI / 30.0)) * 2.0 / 3.0;
    return r;
  }
  function tLng(x, y) {
    var r = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * Math.sqrt(Math.abs(x));
    r += (20.0 * Math.sin(6.0 * x * Math.PI) + 20.0 * Math.sin(2.0 * x * Math.PI)) * 2.0 / 3.0;
    r += (20.0 * Math.sin(x * Math.PI) + 40.0 * Math.sin(x / 3.0 * Math.PI)) * 2.0 / 3.0;
    r += (150.0 * Math.sin(x / 12.0 * Math.PI) + 300.0 * Math.sin(x / 30.0 * Math.PI)) * 2.0 / 3.0;
    return r;
  }
  function outOfChina(lat, lng) { return (lng < 72.004 || lng > 137.8347 || lat < 0.8293 || lat > 55.8271); }
  function toGcj02(lat, lng) {
    var la = Number(lat), lo = Number(lng);
    if (!isFinite(la) || !isFinite(lo) || outOfChina(la, lo)) return { lat: la, lng: lo };
    var dLat = tLat(lo - 105.0, la - 35.0), dLng = tLng(lo - 105.0, la - 35.0);
    var radLat = la / 180.0 * Math.PI;
    var magic = Math.sin(radLat); magic = 1 - EE * magic * magic;
    var sq = Math.sqrt(magic);
    dLat = (dLat * 180.0) / ((A * (1 - EE)) / (magic * sq) * Math.PI);
    dLng = (dLng * 180.0) / (A / sq * Math.cos(radLat) * Math.PI);
    return { lat: la + dLat, lng: lo + dLng };
  }

  /* ---------- google maps 길찾기 URL → {lat,lng,q,origin,travelmode} ---------- */
  function parseDest(url) {
    var s = String(url || '');
    var out = { lat: NaN, lng: NaN, q: '', origin: '', travelmode: '' };
    try {
      var u = new URL(s, 'https://www.google.com');
      var d = u.searchParams.get('destination') || '';
      out.origin = u.searchParams.get('origin') || '';
      out.travelmode = (u.searchParams.get('travelmode') || '').toLowerCase();
      var m = String(d).match(/^(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)$/);
      if (m) { out.lat = Number(m[1]); out.lng = Number(m[2]); }
      else out.q = d;
      /* /maps/dir/A/B/data=… 경로 형식이면 마지막 장소명을 목적지로 */
      if (!d && /\/maps\/dir\//.test(s)) {
        var p = s.split('/maps/dir/')[1] || '';
        p = p.split(/[/?]/)[0];
        try { out.q = decodeURIComponent(p.split('/').pop() || ''); } catch (eD) { out.q = p; }
      }
    } catch (e) { out.q = s; }
    return out;
  }
  function modeOf(tm) {
    tm = String(tm || '').toLowerCase();
    if (tm === 'walking' || tm === 'walk') return 'walk';
    if (tm === 'transit' || tm === 'public') return 'public';
    if (tm === 'bicycling' || tm === 'bike') return 'bike';
    return 'car';
  }
  function num(v, d) { var n = Number(v); return isFinite(n) ? Number(n.toFixed(6)) : d; }

  /* ---------- 3-way 딥링크 + 웹 폴백 URL ---------- */
  function routeUrls(p) {
    var d = p || {};
    var region = (d.region === 'kr' || d.region === 'cn') ? d.region : (isFinite(Number(d.lat)) && isFinite(Number(d.lng)) ? regionOf(d.lat, d.lng) : 'world');
    var q = String(d.q || '').trim();
    var lat = Number(d.lat), lng = Number(d.lng);
    var hasLL = isFinite(lat) && isFinite(lng);
    var mode = modeOf(d.travelmode);
    var res = { region: region, mode: mode };
    if (region === 'kr') {
      var naverMode = (mode === 'walk') ? 'walk' : (mode === 'public' ? 'public' : 'car');
      var nv = 'nmap://route/' + naverMode + '?';
      if (hasLL) nv += 'dlat=' + num(lat) + '&dlng=' + num(lng) + '&dname=' + encodeURIComponent(q || (num(lat) + ',' + num(lng)));
      else nv += 'dname=' + encodeURIComponent(q);
      nv += '&appname=' + APPNAME;
      res.naver = nv;
      res.naverWeb = hasLL
        ? ('https://map.naver.com/index.nhn?menu=route&elng=' + num(lng) + '&elat=' + num(lat) + '&ename=' + encodeURIComponent(q || '') + '&pathType=' + (naverMode === 'walk' ? 1 : (naverMode === 'public' ? 2 : 0)) + '&showMap=1')
        : ('https://map.naver.com/p/search/' + encodeURIComponent(q));
      var by = (mode === 'walk') ? 'WALK' : (mode === 'public' ? 'PUBLICTRANSIT' : 'CAR');
      var ka = 'kakaomap://route?sp=&ep=' + (hasLL ? (num(lat) + ',' + num(lng)) : encodeURIComponent(q)) + '&by=' + by + (q ? ('&ep_name=' + encodeURIComponent(q)) : '');
      res.kakao = ka;
      res.kakaoWeb = hasLL
        ? ('https://map.kakao.com/link/to/' + encodeURIComponent(q || (num(lat) + ',' + num(lng))) + ',' + num(lat) + ',' + num(lng))
        : ('https://map.kakao.com/?q=' + encodeURIComponent(q));
    } else if (region === 'cn') {
      var g = hasLL ? toGcj02(lat, lng) : { lat: NaN, lng: NaN };
      var glat = num(g.lat), glng = num(g.lng);
      var amT = (mode === 'walk' || mode === 'bike') ? '1' : (mode === 'public' ? '2' : '0');
      res.gcj = { lat: glat, lng: glng };
      res.amap = hasLL
        ? ('amapuri://route/plan/?dlat=' + glat + '&dlon=' + glng + '&dname=' + encodeURIComponent(q || '') + '&dev=0&t=' + amT)
        : ('amapuri://route/plan/?dname=' + encodeURIComponent(q) + '&dev=0&t=' + amT);
      res.amapWeb = hasLL
        ? ('https://uri.amap.com/navigation?to=' + glng + ',' + glat + ',' + encodeURIComponent(q || '目的地') + '&mode=' + (amT === '1' ? 'walk' : (amT === '2' ? 'bus' : 'car')) + '&coordinate=gaode&callnative=1')
        : ('https://uri.amap.com/search?query=' + encodeURIComponent(q));
      res.baidu = hasLL
        ? ('baidumap://map/direction?destination=latlng:' + glat + ',' + glng + '|name:' + encodeURIComponent(q || '') + '&coord_type=gcj02&mode=driving&src=webapp.' + APPNAME)
        : ('baidumap://map/geocoder?address=' + encodeURIComponent(q));
      res.baiduWeb = hasLL
        ? ('https://api.map.baidu.com/direction?destination=' + encodeURIComponent(glat + ',' + glng) + '&mode=driving&region=' + encodeURIComponent(q || '中国') + '&output=html&src=webapp.' + APPNAME)
        : ('https://map.baidu.com/search/' + encodeURIComponent(q));
    }
    /* 구글 지도 (해외 · 기본) */
    if (hasLL) res.google = 'https://www.google.com/maps/dir/?api=1&destination=' + num(lat) + ',' + num(lng) + (d.travelmode ? ('&travelmode=' + encodeURIComponent(d.travelmode)) : '') + '&dir_action=navigate';
    else if (q) res.google = 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(q) + '&dir_action=navigate';
    else res.google = 'https://www.google.com/maps/dir/?api=1&dir_action=navigate';
    res.url = res.google;
    return res;
  }

  function openExternal(u) {
    var s = String(u || ''); if (!s) return false;
    try { if (window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function' && window.AndroidNative.openExternalUrl(s)) return true; } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function' && window.AndroidBridge.openExternal(s)) return true; } catch (e1) { }
    try { if (window.AndroidNative && typeof window.AndroidNative.openInAppBrowser === 'function') { /* 지도는 외부 앱 · 브라우저 */ } } catch (e2) { }
    try { window.open(s, '_blank'); return true; } catch (e3) { }
    try { location.href = s; return true; } catch (e4) { }
    return false;
  }

  function injectCss() {
    try {
      if (el('v374MapCss')) return;
      var st = document.createElement('style'); st.id = 'v374MapCss';
      st.textContent =
        '#v374MapChooser{position:fixed;inset:0;z-index:140000;display:flex;align-items:flex-end;justify-content:center;background:rgba(8,10,16,.55)}' +
        '#v374MapChooser[hidden]{display:none !important}' +
        '#v374MapChooser .v374mcCard{width:min(460px,100%);box-sizing:border-box;border-radius:22px 22px 0 0;padding:16px 14px calc(16px + env(safe-area-inset-bottom,0px));background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);border-bottom:0;font-family:inherit}' +
        'html[data-theme="dark"] #v374MapChooser .v374mcCard{background:#1b2029;border-color:rgba(255,255,255,.14);color:#f1f5f9}' +
        '#v374MapChooser .v374mcHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 2px 12px}' +
        '#v374MapChooser .v374mcHead b{font-size:16px;font-weight:900}' +
        '#v374MapChooser .v374mcX{flex:none;width:34px;height:34px;border-radius:999px;border:1px solid var(--line,#cbd5e1);background:transparent;color:inherit;font-size:15px;font-weight:900;cursor:pointer}' +
        '#v374MapChooser .v374mcBtn{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;margin:0 0 8px;padding:0 14px;border-radius:15px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:15px;font-weight:900;text-align:left;cursor:pointer}' +
        '#v374MapChooser .v374mcBtn:active{transform:scale(.985)}' +
        '#v374MapChooser .v374mcBtn .v374mcIco{flex:none;font-size:19px}' +
        '#v374MapChooser .v374mcBtn.naver{border-color:#03c75a}' +
        '#v374MapChooser .v374mcBtn.kakao{border-color:#fee500}' +
        '#v374MapChooser .v374mcBtn.amap{border-color:#00a0e9}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ---------- 선택 시트 (한국: 네이버 / 카카오 · 중국: 고덕 / 바이두) ---------- */
  var PENDING = null;
  function ensureSheet() {
    var m = el('v374MapChooser'); if (m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v374MapChooser'; m.hidden = true;
    m.innerHTML = '<div class="v374mcCard" role="dialog" aria-modal="true" aria-label="map">' +
      '<div class="v374mcHead"><b id="v374McTitle"></b><button type="button" class="v374mcX" id="v374McX">✕</button></div>' +
      '<div id="v374McList"></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev.target === m) closeSheet(); } catch (e0) { } });
    el('v374McX').addEventListener('click', closeSheet);
    el('v374McList').addEventListener('click', function (ev) {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v374-mc]') : null;
      if (!b || !PENDING) return;
      var k = b.getAttribute('data-v374-mc');
      var p = PENDING; closeSheet();
      try { choose(k, p); } catch (e1) { }
    });
    return m;
  }
  function closeSheet() { var m = el('v374MapChooser'); if (m) m.hidden = true; PENDING = null; }
  function choose(kind, p) {
    var u = routeUrls(p);
    var deep = '', web = '';
    if (kind === 'naver') { deep = u.naver; web = u.naverWeb; }
    else if (kind === 'kakao') { deep = u.kakao; web = u.kakaoWeb; }
    else if (kind === 'amap') { deep = u.amap; web = u.amapWeb; }
    else if (kind === 'baidu') { deep = u.baidu; web = u.baiduWeb; }
    else { deep = u.google; web = ''; }
    window.__v374MapLast = { kind: kind, deep: deep, web: web, region: u.region };
    /* 앱 딥링크 먼저 → 1.2초 안에 앱이 열리지 않으면 웹 맵으로 폴백 */
    openExternal(deep);
    if (web) {
      try {
        setTimeout(function () {
          try { if (!document.hidden) openExternal(web); } catch (e0) { }
        }, 1200);
      } catch (e1) { }
    }
    return { kind: kind, deep: deep, web: web };
  }
  function showSheet(p, title) {
    var m = ensureSheet(); PENDING = p;
    var r = routeUrls(p);
    el('v374McTitle').textContent = title || tr('chooseTitle');
    var h = '';
    if (r.region === 'kr') {
      h += '<button type="button" class="v374mcBtn naver" data-v374-mc="naver"><span class="v374mcIco">🟢</span>' + tr('naver') + '</button>';
      h += '<button type="button" class="v374mcBtn kakao" data-v374-mc="kakao"><span class="v374mcIco">🟡</span>' + tr('kakao') + '</button>';
    } else if (r.region === 'cn') {
      h += '<button type="button" class="v374mcBtn amap" data-v374-mc="amap"><span class="v374mcIco">🗺️</span>' + tr('amap') + '</button>';
      h += '<button type="button" class="v374mcBtn" data-v374-mc="baidu"><span class="v374mcIco">🐾</span>' + tr('baidu') + '</button>';
    } else {
      h += '<button type="button" class="v374mcBtn" data-v374-mc="google"><span class="v374mcIco">🌍</span>' + tr('google') + '</button>';
    }
    el('v374McList').innerHTML = h;
    m.hidden = false;
    return r;
  }

  /* ---------- 공개 열기: 구글 지도 URL(또는 {lat,lng,q}) → 3-way ---------- */
  function open(input) {
    var p = typeof input === 'string' ? parseDest(input) : (input || {});
    if (p.lat == null && p.q == null) return false;
    var region = (p.region === 'kr' || p.region === 'cn' || p.region === 'world') ? p.region
      : (isFinite(Number(p.lat)) && isFinite(Number(p.lng)) ? regionOf(p.lat, p.lng) : 'world');
    p.region = region;
    if (region === 'kr') { showSheet(p); return true; }
    if (region === 'cn') {
      showSheet(p);
      try { toast(tr('cnNote')); } catch (e0) { }
      return true;
    }
    /* 해외 → 구글 지도 바로 */
    var u = routeUrls(p);
    window.__v374MapLast = { kind: 'google', deep: u.google, web: '', region: 'world' };
    openExternal(u.google);
    return true;
  }

  /* ---------- 훅: 앵커 클릭 · window.open ---------- */
  function hook() {
    try {
      if (!window.__v374MapHooked) {
        window.__v374MapHooked = true;
        document.addEventListener('click', function (ev) {
          try {
            var tg = ev && ev.target;
            var a = tg && tg.closest ? tg.closest('a[href*="google.com/maps/dir"],a[href*="maps.google.com/maps/dir"],a[href*="maps.google.com/maps?"]') : null;
            if (!a) return;
            var href = String(a.getAttribute('href') || '');
            if (!/google\.com\/maps\/dir/.test(href)) return;
            try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
            open(href);
          } catch (e1) { }
        }, true);
      }
    } catch (e) { }
    try {
      if (typeof window.open === 'function' && !window.open.__v374wrap) {
        var origOpen = window.open;
        var wOpen = function (u) {
          var s = String(u || '');
          if (/^https?:\/\/(www\.)?google\.[a-z.]+\/maps\/dir/.test(s)) {
            open(s);
            return null;
          }
          return origOpen.apply(window, arguments);
        };
        wOpen.__v374wrap = true; wOpen.__v374orig = origOpen;
        window.open = wOpen;
      }
    } catch (e2) { }
  }

  window.jb374Map = {
    version: VERSION, T: T, tr: tr,
    regionOf: regionOf, toGcj02: toGcj02, parseDest: parseDest, routeUrls: routeUrls,
    open: open, choose: choose, showSheet: showSheet, closeSheet: closeSheet
  };
  try { hook(); } catch (eI) { }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', hook);
  } catch (eD) { }
})();
