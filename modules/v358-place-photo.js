/* =====================================================================
   v358 🏞️ GPS 기반 명소·지형 사진 카드 (modules/v358-place-photo.js)
     · 자리: 여행 비서 홈(3×3 아래 · TRAVEL VOICE 위) + 커뮤니티 홈 빈 공간 — 둥근 와이드 배너 1장씩
     · 1순위: 무료 Wikipedia GeoSearch + pageimages(Wikimedia Commons · 키 불필요 · CC)
       → 현재 위치(GPS · window.jb169.geolocate = 날씨 위치 브리지와 같은 GPS) 반경 명소 사진 + 한 줄 이름
       (한국어 우선, 없으면 원어) · 탭 → Google Maps
     · 2순위 폴백: 근처 명소 없음/오프라인/위치 권한 없음 → 기본 풍경 4종(산악·바다·도시·들판 · Wikimedia 고정 URL)
       이미지마저 실패하면 그라데이션 플레이스홀더
     · 캐시: 위치 좌표 해시 + 24h TTL localStorage (jb358_place_cache_v1)
     · 실패 시 조용히 숨김(에러 토스트 X) · timeout 2.5초 · pointer-events / 터치 방해 0 · prefers-reduced-motion 존중
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 358;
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
    kick:{ko:'📍 근처 명소', en:'📍 Nearby spot', ja:'📍 近くの名所', zh:'📍 附近景点', th:'📍 สถานที่ใกล้เคียง', vi:'📍 Điểm gần đây', es:'📍 Cerca de aquí'},
    tapMap:{ko:'탭하면 지도로 열려요', en:'Tap to open the map', ja:'タップで地図を開く', zh:'点按打开地图', th:'แตะเพื่อเปิดแผนที่', vi:'Chạm để mở bản đồ', es:'Toca para abrir el mapa'},
    nearSub:{ko:'{d} · 탭하면 지도로', en:'{d} · tap for map', ja:'{d} · タップで地図', zh:'{d} · 点按看地图', th:'{d} · แตะเพื่อดูแผนที่', vi:'{d} · chạm để xem bản đồ', es:'{d} · toca para ver el mapa'},
    fallbackName:{ko:'오늘의 풍경', en:'Scenery today', ja:'今日の風景', zh:'今日风景', th:'วิววันนี้', vi:'Phong cảnh hôm nay', es:'Paisaje de hoy'},
    aria:{ko:'근처 명소 사진', en:'Photo of a nearby spot', ja:'近くの名所の写真', zh:'附近景点照片', th:'ภาพสถานที่ใกล้เคียง', vi:'Ảnh điểm gần đây', es:'Foto de un lugar cercano'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }

  var LS_CACHE = 'jb358_place_cache_v1';
  var TTL = 24 * 3600 * 1000;
  var FETCH_MS = 2500;
  var WIKI_LANGS = { ko:'ko', en:'en', ja:'ja', zh:'zh', th:'th', vi:'vi', es:'es' };
  /* 2순위 폴백 기본 풍경 4종 — Wikimedia Commons 고정 URL (CC · 키 불필요) */
  var FALLBACK = [
    { k:'mountain', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Barn_on_Mastl%C3%A9_mountain_Gherd%C3%ABina.jpg/960px-Barn_on_Mastl%C3%A9_mountain_Gherd%C3%ABina.jpg' },
    { k:'sea', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8f/Malapascua_%28island%29%2C_Bounty_Beach_with_palms%2C_Philippines.jpg/960px-Malapascua_%28island%29%2C_Bounty_Beach_with_palms%2C_Philippines.jpg' },
    { k:'city', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f4/Qu%C3%A9bec_city_at_night%2C_view_from_L%C3%A9vis_city.jpg/960px-Qu%C3%A9bec_city_at_night%2C_view_from_L%C3%A9vis_city.jpg' },
    { k:'field', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/10/Square_plot_of_a_green_paddy_field%2C_hut_and_karst_mountains_under_colorful_clouds_at_sunset%2C_Vang_Vieng%2C_Laos.jpg/960px-Square_plot_of_a_green_paddy_field%2C_hut_and_karst_mountains_under_colorful_clouds_at_sunset%2C_Vang_Vieng%2C_Laos.jpg' }
  ];
  var STATE = { item:null, coord:'', lat:null, lon:null, src:'', loading:false, seq:0, hidden:false };

  function ensureCss(){
    try{
      if(el('v358PlaceCss')) return;
      var st = document.createElement('style'); st.id = 'v358PlaceCss';
      st.textContent =
        '.v358Place{position:relative;margin:10px 0 12px;border-radius:20px;overflow:hidden;box-shadow:0 8px 22px rgba(15,23,42,.16);isolation:isolate}' +
        'html[data-theme="dark"] .v358Place{box-shadow:0 10px 26px rgba(0,0,0,.5),inset 0 0 0 1px rgba(245,197,66,.28)}' +
        '.v358Place[hidden]{display:none !important}' +
        '.v358PlaceBtn{position:relative;display:block;width:100%;height:132px;padding:0;margin:0;border:0;border-radius:20px;overflow:hidden;background:#1b2029;color:#fff;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation}' +
        '.v358PlaceBtn:active{filter:brightness(.94)}' +
        '.v358PlaceImg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transform:scale(1.02);transition:transform .5s ease}' +
        '.v358PlaceBtn:active .v358PlaceImg{transform:scale(1.06)}' +
        '@media (prefers-reduced-motion: reduce){.v358PlaceImg{transition:none !important;transform:none !important}}' +
        '.v358PlaceShade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,10,18,.06) 0%,rgba(6,10,18,.32) 48%,rgba(6,10,18,.78) 100%);pointer-events:none}' +
        'html[data-theme="dark"] .v358PlaceShade{background:linear-gradient(180deg,rgba(4,6,12,.10) 0%,rgba(4,6,12,.42) 46%,rgba(4,6,12,.86) 100%)}' +
        '.v358PlaceTx{position:absolute;left:14px;right:14px;bottom:11px;display:flex;flex-direction:column;gap:2px;pointer-events:none;text-shadow:0 1px 6px rgba(0,0,0,.55)}' +
        '.v358PlaceKick{font-size:10.5px;font-weight:900;letter-spacing:.2px;color:#fde68a}' +
        'html[data-theme="light"] .v358PlaceKick{color:#fef3c7}' +
        '.v358PlaceName{font-size:16.5px;font-weight:900;line-height:1.22;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v358PlaceSub{font-size:11px;font-weight:800;line-height:1.3;color:rgba(255,255,255,.86);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v358Place.noimg .v358PlaceImg{display:none}' +
        '.v358Place.noimg[data-ftype="mountain"] .v358PlaceBtn{background:linear-gradient(135deg,#2b3a55 0%,#5b6f8c 55%,#c9b18a 100%)}' +
        '.v358Place.noimg[data-ftype="sea"] .v358PlaceBtn{background:linear-gradient(135deg,#0b4f6c 0%,#1a7f9e 55%,#7fd3d9 100%)}' +
        '.v358Place.noimg[data-ftype="city"] .v358PlaceBtn{background:linear-gradient(135deg,#1a1a2e 0%,#3a2e5c 55%,#e0a458 100%)}' +
        '.v358Place.noimg[data-ftype="field"] .v358PlaceBtn{background:linear-gradient(135deg,#204d2f 0%,#4f8a4f 55%,#c9d67a 100%)}' +
        '@media (max-width:360px){.v358PlaceBtn{height:118px}.v358PlaceName{font-size:15.5px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- DOM ---------- */
  function bannerHtml(id){
    return '<button type="button" class="v358PlaceBtn" aria-label="' + esc(t('aria')) + '">' +
      '<img class="v358PlaceImg" alt="" decoding="async" referrerpolicy="no-referrer">' +
      '<span class="v358PlaceShade" aria-hidden="true"></span>' +
      '<span class="v358PlaceTx"><span class="v358PlaceKick"></span><span class="v358PlaceName"></span><span class="v358PlaceSub"></span></span>' +
    '</button>';
  }
  function ensureBanner(id, anchorId, before){
    try{
      var existing = el(id); if(existing) return existing;
      if(typeof document === 'undefined' || !document.body) return null;
      ensureCss();
      var anchor = el(anchorId); if(!anchor || !anchor.parentNode) return null;
      var d = document.createElement('div'); d.id = id; d.className = 'v358Place'; d.setAttribute('data-v358-place', id);
      d.innerHTML = bannerHtml(id);
      if(before) anchor.parentNode.insertBefore(d, anchor); else anchor.parentNode.insertBefore(d, anchor.nextSibling);
      var btn = d.querySelector('.v358PlaceBtn');
      if(btn) btn.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openPlace(); });
      var img = d.querySelector('.v358PlaceImg');
      if(img) img.addEventListener('error', function(){ try{ onImgError(d); }catch(e1){} });
      return d;
    }catch(e){ return null; }
  }
  function ensureBanners(){
    /* 여행 비서 홈: #aiTripRow3 아래 · #v210AiFooter(🐝 TRAVEL VOICE) 위 */
    ensureBanner('v358PlaceTrip', 'v210AiFooter', true);
    /* 커뮤니티 홈: #v276Grid 바로 아래 빈 공간 */
    ensureBanner('v358PlaceComm', 'v276Grid', false);
  }
  function onImgError(box){
    try{
      box.classList.add('noimg');
      var it = STATE.item || {};
      box.setAttribute('data-ftype', it.ftype || 'mountain');
      var img = box.querySelector('.v358PlaceImg'); if(img) img.removeAttribute('src');
    }catch(e){}
  }
  function paint(){
    try{
      var ids = ['v358PlaceTrip', 'v358PlaceComm'];
      var it = STATE.item;
      for(var i = 0; i < ids.length; i++){
        var box = el(ids[i]); if(!box) continue;
        var btn = box.querySelector('.v358PlaceBtn');
        if(STATE.hidden || !it){ box.hidden = true; continue; }
        box.hidden = false;
        var kick = box.querySelector('.v358PlaceKick'), nm = box.querySelector('.v358PlaceName'), sub = box.querySelector('.v358PlaceSub'), img = box.querySelector('.v358PlaceImg');
        if(kick) kick.textContent = t('kick');
        if(nm) nm.textContent = it.name || '';
        if(sub) sub.textContent = it.sub || '';
        if(btn) btn.setAttribute('aria-label', (it.name || t('aria')) + ' · ' + (it.sub || ''));
        box.setAttribute('data-v358-src', it.src || '');
        if(it.ftype) box.setAttribute('data-ftype', it.ftype);
        if(it.thumb && it.src !== 'gradient'){
          if(img && img.getAttribute('src') !== it.thumb){ box.classList.remove('noimg'); img.src = it.thumb; }
        } else {
          box.classList.add('noimg');
          if(img) img.removeAttribute('src');
        }
      }
    }catch(e){}
  }

  /* ---------- 캐시 ---------- */
  function cacheRead(){
    try{ var o = JSON.parse(localStorage.getItem(LS_CACHE) || '{}'); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function cacheGet(key){
    try{ var c = cacheRead(); var row = c[key]; if(row && row.ts && (Date.now() - row.ts) < TTL && row.item) return row.item; }catch(e){}
    return null;
  }
  function cachePut(key, item){
    try{
      var c = cacheRead(); c[key] = { ts: Date.now(), item: item };
      var keys = Object.keys(c);
      if(keys.length > 16){ keys.sort(function(a, b){ return (c[a].ts || 0) - (c[b].ts || 0); }); for(var i = 0; i < keys.length - 16; i++) delete c[keys[i]]; }
      localStorage.setItem(LS_CACHE, JSON.stringify(c));
    }catch(e){}
  }
  function coordKey(lat, lon){ return Number(lat).toFixed(2) + ',' + Number(lon).toFixed(2) + ',' + lang(); }

  /* ---------- 거리 ---------- */
  function haversineM(lat1, lon1, lat2, lon2){
    var R = 6371000, toR = Math.PI / 180;
    var dLat = (lat2 - lat1) * toR, dLon = (lon2 - lon1) * toR;
    var a = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(lat1 * toR) * Math.cos(lat2 * toR) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }
  function distText(m){
    var n = Number(m) || 0; if(n <= 0) return '';
    if(n < 1000) return Math.round(n) + 'm';
    if(n >= 10000) return Math.round(n / 1000) + 'km';
    return (Math.round(n / 100) / 10) + 'km';
  }

  /* ---------- Wikipedia GeoSearch + pageimages ---------- */
  function wikiUrl(wl, lat, lon, radius){
    return 'https://' + wl + '.wikipedia.org/w/api.php?action=query&generator=geosearch' +
      '&ggscoord=' + encodeURIComponent(Number(lat).toFixed(5) + '|' + Number(lon).toFixed(5)) +
      '&ggsradius=' + radius + '&ggslimit=12&ggsnamespace=0' +
      '&prop=pageimages|coordinates|description&piprop=thumbnail&pithumbsize=960&pilimit=12&colimit=12' +
      '&format=json&origin=*';
  }
  function fetchJson(url, ms){
    if(typeof fetch !== 'function') return Promise.reject(new Error('no-fetch'));
    var ac = null, to = null, opts = { method:'GET', headers:{ 'Accept':'application/json' } };
    try{ if(typeof AbortController === 'function'){ ac = new AbortController(); opts.signal = ac.signal; to = setTimeout(function(){ try{ ac.abort(); }catch(e0){} }, ms || FETCH_MS); } }catch(eA){}
    return fetch(url, opts).then(function(r){
      if(to) clearTimeout(to);
      if(!r || !r.ok) throw new Error('http');
      return r.json();
    }, function(err){ if(to) clearTimeout(to); throw err; });
  }
  function parseWiki(json, lat, lon){
    var pages = (json && json.query && json.query.pages) || {};
    var list = [];
    for(var k in pages){ if(!Object.prototype.hasOwnProperty.call(pages, k)) continue; var p = pages[k] || {}; if(!p.title) continue;
      var th = p.thumbnail || {}; var src = th.source || ''; if(!src) continue;
      var co = (p.coordinates && p.coordinates[0]) || {};
      var pla = Number(co.lat), plo = Number(co.lon);
      var dist = (isFinite(pla) && isFinite(plo)) ? haversineM(lat, lon, pla, plo) : 999999;
      list.push({ title:String(p.title), desc:String(p.description || ''), thumb:src, w:Number(th.width)||0, lat:pla, lon:plo, dist:dist, pageid:p.pageid });
    }
    list.sort(function(a, b){ return a.dist - b.dist; });
    return list;
  }
  function pickWiki(list, radius){
    if(!list || !list.length) return null;
    var best = null;
    for(var i = 0; i < list.length; i++){ if(list[i].w >= 320){ best = list[i]; break; } }
    if(!best){
      /* 큰 사진이 없으면 — 가까운 곳에서 1장 (해상도가 낮아도 배너는 채운다) */
      for(var j = 0; j < list.length; j++){ if(list[j].w >= 200){ best = list[j]; break; } }
    }
    if(!best) best = list[0];
    best._radius = radius;
    return best;
  }
  function tryWiki(wl, lat, lon, radius){
    return fetchJson(wikiUrl(wl, lat, lon, radius), FETCH_MS).then(function(json){
      return pickWiki(parseWiki(json, lat, lon), radius);
    });
  }
  function findPlace(lat, lon){
    var lg = lang();
    var order = [];
    var first = WIKI_LANGS[lg] || 'en';
    order.push(first);
    if(first !== 'en') order.push('en');
    var radiusList = [10000, 30000];
    var idx = 0, ridx = 0;
    function next(){
      if(idx >= order.length) return Promise.resolve(null);
      var wl = order[idx], rad = radiusList[ridx];
      return tryWiki(wl, lat, lon, rad).then(function(best){
        if(best){
          var name = best.title, desc = best.desc;
          var dtx = distText(best.dist);
          var item = {
            src: 'wiki', wiki: wl, name: name, sub: dtx + (desc ? ' · ' + desc : ' · ' + t('tapMap')),
            desc: desc, thumb: best.thumb, lat: best.lat, lon: best.lon, dist: Math.round(best.dist),
            pageUrl: 'https://' + wl + '.wikipedia.org/wiki/' + encodeURIComponent(String(best.title).replace(/ /g, '_'))
          };
          return item;
        }
        ridx++;
        if(ridx >= radiusList.length){ ridx = 0; idx++; }
        return next();
      }, function(){ /* 이 위키 실패 → 다음 */ idx++; ridx = 0; return next(); });
    }
    return next();
  }
  function fallbackItem(lat, lon){
    var seed = Math.abs(Math.round((Number(lat) || 0) * 1000)) + Math.abs(Math.round((Number(lon) || 0) * 1000));
    var f = FALLBACK[seed % FALLBACK.length] || FALLBACK[0];
    return { src:'fallback', ftype:f.k, name:t('fallbackName'), sub:t('tapMap'), thumb:f.url, lat:Number(lat)||0, lon:Number(lon)||0, dist:0 };
  }

  /* ---------- 위치 ---------- */
  function getPosition(cb){
    var done = false;
    function fin(p){ if(done) return; done = true; try{ cb(p); }catch(e){} }
    try{
      if(window.__jb358GeoMock && isFinite(Number(window.__jb358GeoMock.lat))){ fin({ lat:Number(window.__jb358GeoMock.lat), lon:Number(window.__jb358GeoMock.lon) }); return; }
    }catch(eM){}
    var guard = setTimeout(function(){ fin(null); }, 3000);
    try{
      if(window.jb169 && typeof window.jb169.geolocate === 'function'){
        window.jb169.geolocate(function(p){ clearTimeout(guard); if(p && isFinite(Number(p.lat))) fin({ lat:Number(p.lat), lon:Number(p.lon) }); else fin(null); });
        return;
      }
    }catch(e0){}
    try{
      var g = (typeof navigator !== 'undefined') ? navigator.geolocation : null;
      if(g && g.getCurrentPosition){
        g.getCurrentPosition(function(pos){ clearTimeout(guard); var c = pos && pos.coords; if(c && isFinite(Number(c.latitude))) fin({ lat:Number(c.latitude), lon:Number(c.longitude) }); else fin(null); },
          function(){ clearTimeout(guard); fin(null); }, { enableHighAccuracy:false, timeout:2800, maximumAge:300000 });
        return;
      }
    }catch(e1){}
    clearTimeout(guard); fin(null);
  }

  /* ---------- 불러오기 ---------- */
  function applyItem(item, key){
    STATE.item = item; STATE.hidden = !item;
    if(item && key) cachePut(key, item);
    paint();
    return item;
  }
  function refresh(){
    ensureBanners();
    var seq = ++STATE.seq;
    if(typeof navigator !== 'undefined' && navigator && navigator.onLine === false){
      /* 오프라인: 네트워크 없이 그라데이션 폴백만 */
      var off = fallbackItem(0, 0); applyItem(off, '');
      return Promise.resolve(off);
    }
    STATE.loading = true;
    getPosition(function(pos){
      if(seq !== STATE.seq) return;
      if(!pos || !isFinite(Number(pos.lat))){
        /* 위치 권한 없음 → 기본 풍경 폴백 */
        var fb0 = fallbackItem(35.8714, 128.6014);
        STATE.loading = false; applyItem(fb0, '');
        return;
      }
      STATE.lat = pos.lat; STATE.lon = pos.lon;
      var key = coordKey(pos.lat, pos.lon); STATE.coord = key;
      var cached = cacheGet(key);
      if(cached){ STATE.loading = false; applyItem(cached, key); return; }
      findPlace(pos.lat, pos.lon).then(function(item){
        if(seq !== STATE.seq){ return; }
        STATE.loading = false;
        if(item){ applyItem(item, key); return; }
        applyItem(fallbackItem(pos.lat, pos.lon), key);
      }, function(){
        if(seq !== STATE.seq) return;
        STATE.loading = false;
        applyItem(fallbackItem(pos.lat, pos.lon), '');
      });
    });
    return true;
  }

  /* ---------- 탭 → Google Maps ---------- */
  function openPlace(){
    try{
      var it = STATE.item || {};
      var lat = isFinite(Number(it.lat)) && Number(it.lat) !== 0 ? Number(it.lat) : STATE.lat;
      var lon = isFinite(Number(it.lon)) && Number(it.lon) !== 0 ? Number(it.lon) : STATE.lon;
      if(!isFinite(Number(lat)) || lat == null) return false;
      var q = encodeURIComponent((it.src === 'wiki' && it.name ? it.name + ' ' : '') + Number(lat).toFixed(5) + ',' + Number(lon).toFixed(5));
      var url = 'https://www.google.com/maps/search/?api=1&query=' + q;
      return openUrl(url);
    }catch(e){ return false; }
  }
  function openUrl(url){
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(url); return true; } }catch(e0){}
    try{ if(window.AndroidBridge && typeof window.AndroidBridge.openUrl === 'function'){ window.AndroidBridge.openUrl(url); return true; } }catch(e1){}
    try{ window.open(url, '_blank'); return true; }catch(e2){}
    return false;
  }

  function init(){
    try{ ensureCss(); }catch(e0){}
    try{ ensureBanners(); }catch(e1){}
    try{ refresh(); }catch(e2){}
    try{
      window.addEventListener('online', function(){ try{ refresh(); }catch(e){} });
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ paint(); refresh(); }catch(e){} }, 420); } }catch(e3){}
      }, true);
    }catch(e4){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb358Place = {
        version: VERSION, T: T, t: t, state: function(){ return STATE; },
        ensureBanners: ensureBanners, refresh: refresh, paint: paint, open: openPlace,
        findPlace: findPlace, fallbackItem: fallbackItem, distText: distText, haversineM: haversineM,
        coordKey: coordKey, cacheGet: cacheGet, cachePut: cachePut, parseWiki: parseWiki,
        LS_CACHE: LS_CACHE, TTL: TTL, FETCH_MS: FETCH_MS, FALLBACK: FALLBACK, MIN_DROP: 0,
        _apply: function(item){ STATE.item = item; paint(); return STATE.item; },
        _hide: function(){ STATE.hidden = true; paint(); }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
