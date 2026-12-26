/* =====================================================================
   v359 🏞️ GPS 기반 명소·지형 사진 카드 (modules/v358-place-photo.js)
     · 자리: 여행 비서 홈(3×3 아래 · TRAVEL VOICE 위) + 커뮤니티 홈 빈 공간 — 둥근 와이드 배너 1장씩
     · 1순위(v359): Wikimedia Commons 파일 지오서치 (generator=geosearch · ggsnamespace=6 · ggsradius=10000 · ggslimit=30)
       → 파일 좌표가 찍힌 근처 사진 후보 중 학교·역·관공서·병원·교회·주유소·가게·도로표지 같은 것 제외
       → 가장 가까운 1장(앱 언어 이름이 있으면 우선) · 960px 썸네일 · extmetadata ImageDescription/ObjectName 으로 한 줄 이름
     · 2순위: Wikipedia GeoSearch 중 pageimage 있는 문서만 + 문서 설명 키워드(공원·호수·산·사찰·박물관·해변…) 통과분
     · 3순위: 기본 풍경 4종(산악·바다·도시·들판 · Wikimedia 고정 URL) · 이미지마저 실패하면 그라데이션
     · 캐시: 위치 좌표 해시 + 언어 + 소스 버전(':c1') · 24h TTL localStorage (jb358_place_cache_v1) — v358 캐시 자동 무효화
     · 실패 시 조용히 숨김(에러 토스트 X) · timeout 2.5초 · pointer-events / 터치 방해 0 · prefers-reduced-motion 존중
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 366;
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
  var CACHE_VER = ':c1';   /* v359: 소스 버전 — 예전 v358 캐시('35.87,128.60,ko')는 자동으로 안 쓰이게 된다 */
  var TTL = 24 * 3600 * 1000;
  var FETCH_MS = 2500;
  var WIKI_LANGS = { ko:'ko', en:'en', ja:'ja', zh:'zh', th:'th', vi:'vi', es:'es' };
  var COMMONS_API = 'https://commons.wikimedia.org/w/api.php';
  var COMMONS_RADIUS = 10000;
  var COMMONS_LIMIT = 30;
  /* 3순위 폴백 기본 풍경 4종 — Wikimedia Commons 고정 URL (CC · 키 불필요) */
  var FALLBACK = [
    { k:'mountain', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Barn_on_Mastl%C3%A9_mountain_Gherd%C3%ABina.jpg/960px-Barn_on_Mastl%C3%A9_mountain_Gherd%C3%ABina.jpg' },
    { k:'sea', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8f/Malapascua_%28island%29%2C_Bounty_Beach_with_palms%2C_Philippines.jpg/960px-Malapascua_%28island%29%2C_Bounty_Beach_with_palms%2C_Philippines.jpg' },
    { k:'city', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f4/Qu%C3%A9bec_city_at_night%2C_view_from_L%C3%A9vis_city.jpg/960px-Qu%C3%A9bec_city_at_night%2C_view_from_L%C3%A9vis_city.jpg' },
    { k:'field', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/10/Square_plot_of_a_green_paddy_field%2C_hut_and_karst_mountains_under_colorful_clouds_at_sunset%2C_Vang_Vieng%2C_Laos.jpg/960px-Square_plot_of_a_green_paddy_field%2C_hut_and_karst_mountains_under_colorful_clouds_at_sunset%2C_Vang_Vieng%2C_Laos.jpg' }
  ];
  var STATE = { item:null, coord:'', lat:null, lon:null, src:'', loading:false, seq:0, hidden:false, photos:[], idx:0, front:'a', rotTimer:0, rotBusy:false, failed:{} };
  var ROTATE_MS = 6000;   /* v365 (#19): 여러 장 사진 자동 크로스페이드 주기(6초) */
  function prefersReduced(){ try{ return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }catch(e){ return false; } }
  function photosOf(item){
    var out = [];
    var ps = (item && item.photos && item.photos.length) ? item.photos : null;
    if(ps){
      for(var i = 0; i < ps.length; i++){ if(ps[i] && ps[i].thumb) out.push(ps[i]); }
    }
    if(!out.length && item && item.thumb && item.src !== 'gradient') out.push({ thumb:item.thumb, name:item.name || '', lat:item.lat, lon:item.lon });
    return out;
  }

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
        '.v358PlaceImg,.v358PlaceImgB{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;opacity:0;transition:opacity .9s ease,transform .5s ease;transform:scale(1.02)}' +
        '.v358PlaceImg.on,.v358PlaceImgB.on{opacity:1}' +
        '.v358PlaceBtn:active .v358PlaceImg.on,.v358PlaceBtn:active .v358PlaceImgB.on{transform:scale(1.06)}' +
        '@media (prefers-reduced-motion: reduce){.v358PlaceImg,.v358PlaceImgB{transition:none !important;transform:none !important}}' +
        '.v358PlaceShade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,10,18,.02) 0%,rgba(6,10,18,.10) 60%,rgba(6,10,18,.30) 100%);pointer-events:none}' +
        'html[data-theme="dark"] .v358PlaceShade{background:linear-gradient(180deg,rgba(4,6,12,.04) 0%,rgba(4,6,12,.14) 62%,rgba(4,6,12,.36) 100%)}' +
        /* v365 (#19): 사진 위 글씨 전면 제거 — 요소는 호환용으로 남기고 보이지만 않는다 */
        '.v358PlaceTx{display:none !important}' +
        '.v358PlaceKick{font-size:10.5px;font-weight:900;letter-spacing:.2px;color:#fde68a}' +
        'html[data-theme="light"] .v358PlaceKick{color:#fef3c7}' +
        '.v358PlaceName{font-size:16.5px;font-weight:900;line-height:1.22;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v358PlaceSub{font-size:11px;font-weight:800;line-height:1.3;color:rgba(255,255,255,.86);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v358Place.noimg .v358PlaceImg,.v358Place.noimg .v358PlaceImgB{display:none}' +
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
      '<img class="v358PlaceImg v358PlaceImgA" alt="" decoding="async" referrerpolicy="no-referrer">' +
      '<img class="v358PlaceImgB" alt="" decoding="async" referrerpolicy="no-referrer" aria-hidden="true">' +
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
      var imgB = d.querySelector('.v358PlaceImgB');
      if(imgB) imgB.addEventListener('error', function(){ try{ STATE.rotBusy = false; try{ imgB.removeAttribute('src'); imgB.classList.remove('on'); }catch(e2){} }catch(e1){} });
      return d;
    }catch(e){ return null; }
  }
  function ensureBanners(){
    /* 여행 비서 홈: #aiTripRow3 아래 · #v210AiFooter(🐝 TRAVEL VOICE) 위 */
    ensureBanner('v358PlaceTrip', 'v210AiFooter', true);
    /* 커뮤니티 홈: #v276Grid 바로 아래 빈 공간 */
    ensureBanner('v358PlaceComm', 'v276Grid', false);
  }
  function imgA(box){ return box ? box.querySelector('.v358PlaceImgA') : null; }
  function imgB(box){ return box ? box.querySelector('.v358PlaceImgB') : null; }
  function onImgError(box){
    try{
      if(!box) return;
      /* v365 (#19): 깨진 사진 — 같은 사진을 다시 걸지 않고(실패 목록) 다음 후보로만 넘긴다 · 남은 후보가 없으면 그라데이션 폴백 */
      var ph = STATE.photos || [];
      var curUrl = (ph[STATE.idx] && ph[STATE.idx].thumb) || '';
      if(curUrl) STATE.failed[curUrl] = 1;
      var tried = 0;
      if(ph.length > 1){
        for(var k = 1; k <= ph.length; k++){
          var next = (STATE.idx + k) % ph.length;
          var u = ph[next] && ph[next].thumb;
          if(!u || STATE.failed[u]){ tried++; continue; }
          STATE.idx = next;
          if(showPhoto(box, next, true)) return;
          tried++; break;
        }
      }
      stopRotate();
      box.classList.add('noimg');
      var it = STATE.item || {};
      box.setAttribute('data-ftype', it.ftype || 'mountain');
      var a = imgA(box); if(a){ a.classList.remove('on'); a.removeAttribute('src'); }
      var b = imgB(box); if(b){ b.classList.remove('on'); b.removeAttribute('src'); }
    }catch(e){}
  }
  /* v365 (#19): 지정 사진을 앞판에 바로(instant) 또는 뒤판에서 크로스페이드로 바꾼다 */
  function showPhoto(box, idx, instant){
    try{
      var ph = STATE.photos || []; if(!ph.length) return false;
      idx = ((idx % ph.length) + ph.length) % ph.length;
      var url = ph[idx] && ph[idx].thumb; if(!url) return false;
      var a = imgA(box), b = imgB(box); if(!a || !b) return false;
      if(instant){
        if(a.getAttribute('src') !== url) a.src = url;
        a.classList.add('on'); b.classList.remove('on');
        try{ b.removeAttribute('src'); }catch(e0){}
        STATE.front = 'a'; STATE.idx = idx; STATE.rotBusy = false;
        return true;
      }
      var frontEl = (STATE.front === 'b') ? b : a;
      var backEl = (STATE.front === 'b') ? a : b;
      var backKey = (STATE.front === 'b') ? 'a' : 'b';
      STATE.rotBusy = true;
      backEl.onload = function(){
        try{
          backEl.onload = null; backEl.onerror = null;
          backEl.classList.add('on'); frontEl.classList.remove('on');
          STATE.front = backKey; STATE.rotBusy = false;
          try{ window.setTimeout(function(){ try{ if((STATE.front === 'b' ? b : a) !== frontEl) frontEl.removeAttribute('src'); }catch(eP){} }, 1100); }catch(eT){}
        }catch(e1){ STATE.rotBusy = false; }
      };
      backEl.onerror = function(){
        try{ backEl.onerror = null; backEl.onload = null; backEl.removeAttribute('src'); backEl.classList.remove('on'); }catch(e0){}
        STATE.rotBusy = false;
        STATE.failed[url] = 1;
        /* 깨진 사진은 건너뛰고 아직 안 깨진 다음 사진만 시도 */
        for(var k = 1; k < ph.length; k++){
          var nx = (idx + k) % ph.length;
          var nu = ph[nx] && ph[nx].thumb;
          if(nu && !STATE.failed[nu]){ STATE.idx = nx; showPhoto(box, nx, false); return; }
        }
        /* 남은 사진이 없으면 그라데이션 폴백 */
        stopRotate();
        box.classList.add('noimg');
        var a2 = imgA(box); if(a2){ a2.classList.remove('on'); a2.removeAttribute('src'); }
        var b2 = imgB(box); if(b2){ b2.classList.remove('on'); b2.removeAttribute('src'); }
      };
      backEl.src = url;
      return true;
    }catch(e){ STATE.rotBusy = false; return false; }
  }
  function stopRotate(){ try{ if(STATE.rotTimer){ clearInterval(STATE.rotTimer); STATE.rotTimer = 0; } }catch(e){} }
  function startRotate(){
    stopRotate();
    if(prefersReduced()) return false;
    if(!STATE.photos || STATE.photos.length < 2) return false;
    STATE.rotTimer = setInterval(function(){
      try{
        if(STATE.hidden || !STATE.item) return;
        if(typeof document !== 'undefined' && document.hidden) return;
        if(STATE.rotBusy) return;
        var ids = ['v358PlaceTrip', 'v358PlaceComm'];
        for(var i = 0; i < ids.length; i++){
          var box = el(ids[i]); if(!box || box.hidden) continue;
          if(box.classList.contains('noimg')) continue;
          /* 깨졌던 사진은 건너뛰고 다음에 보여 줄 사진을 고른다 */
          var pick = -1;
          for(var k = 1; k <= STATE.photos.length; k++){
            var nx2 = (STATE.idx + k) % STATE.photos.length;
            var u2 = STATE.photos[nx2] && STATE.photos[nx2].thumb;
            if(u2 && !STATE.failed[u2]){ pick = nx2; break; }
          }
          if(pick < 0) continue;
          STATE.idx = pick;
          showPhoto(box, pick, false);
          break;
        }
      }catch(e){}
    }, ROTATE_MS);
    return true;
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
        var kick = box.querySelector('.v358PlaceKick'), nm = box.querySelector('.v358PlaceName'), sub = box.querySelector('.v358PlaceSub'), a = imgA(box), b = imgB(box);
        if(kick) kick.textContent = t('kick');
        if(nm) nm.textContent = it.name || '';
        if(sub) sub.textContent = it.sub || '';
        if(btn) btn.setAttribute('aria-label', (it.name || t('aria')) + ' · ' + (it.sub || ''));
        box.setAttribute('data-v358-src', it.src || '');
        if(it.ftype) box.setAttribute('data-ftype', it.ftype);
        box.setAttribute('data-v358-n', String((it.photos && it.photos.length) || (it.thumb ? 1 : 0)));
        var first = STATE.photos[0];
        if(first && it.src !== 'gradient'){
          if(!STATE.failed[first.thumb]){
            box.classList.remove('noimg');
            if(a && a.getAttribute('src') !== first.thumb){ a.src = first.thumb; }
            if(a) a.classList.add('on');
            if(b){ b.classList.remove('on'); try{ b.removeAttribute('src'); }catch(eB){} }
            STATE.front = 'a';
          } else {
            box.classList.add('noimg');
          }
        } else {
          box.classList.add('noimg');
          if(a){ a.classList.remove('on'); a.removeAttribute('src'); }
          if(b){ b.classList.remove('on'); b.removeAttribute('src'); }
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

  /* ---------- Wikimedia Commons 파일 지오서치 (v359 1순위) ---------- */
  /* 주의: generator=geosearch 는 목록형(list=geosearch)과 달리 파라미터 앞에 g 를 하나 더 붙인다(ggscoord/ggsradius/ggsnamespace/ggslimit) */
  function commonsUrl(lat, lon){
    return COMMONS_API + '?action=query&generator=geosearch' +
      '&ggscoord=' + encodeURIComponent(Number(lat).toFixed(5) + '|' + Number(lon).toFixed(5)) +
      '&ggsradius=' + COMMONS_RADIUS + '&ggsnamespace=6&ggslimit=' + COMMONS_LIMIT +
      '&prop=imageinfo|coordinates&iiprop=url|extmetadata' +
      '&iiextmetadatafilter=ImageDescription|ObjectName|Categories|GPSLatitude|GPSLongitude' +
      '&iiurlwidth=960&format=json&origin=*';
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
  function metaVal(em, key){
    try{ var o = em && em[key]; if(!o) return ''; return (typeof o === 'object') ? String(o.value || '') : String(o); }catch(e){ return ''; }
  }
  function cleanMeta(s){
    try{
      var x = String(s == null ? '' : s);
      x = x.replace(/<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]*>/g, ' ');
      x = x.replace(/&nbsp;/gi, ' ').replace(/&quot;/g, '"').replace(/&#0*39;|&apos;|&#x27;/gi, "'")
           .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      x = x.replace(/&#(\d+);/g, function(m, d){ var n = Number(d); return (n > 31 && n < 65536) ? String.fromCharCode(n) : ' '; });
      x = x.replace(/\s+/g, ' ').trim();
      return x;
    }catch(e){ return ''; }
  }
  function cleanName(s, lg){
    var x = cleanMeta(s);
    if(!x) return '';
    x = x.replace(/^File:/i, '');
    x = x.replace(/\s*[-–—]\s*panoramio(\s*\(\d+\))?\s*$/i, '').trim();
    if(/\.(jpe?g|png|gif|webp|tiff?|svg)$/i.test(x)) x = x.replace(/\.[a-z0-9]+$/i, '').replace(/_/g, ' ');
    if(lg === 'ko' && /[가-힣]/.test(x)){
      /* 한글 이름 뒤에 붙은 영문 지명 꼬리("수성못 오리떼 Taegu Korea") 정리 */
      var trimmed = x.replace(/\s+(?:[A-Za-z][A-Za-z.'’(),-]*\s*)+$/, '').trim();
      if(trimmed) x = trimmed;
    }
    if(x.length > 48) x = x.slice(0, 46).replace(/\s+\S*$/, '') + '…';
    return x;
  }
  /* 제외 키워드 — 학교·역·관공서·아파트·병원·교회·주유소·가게·도로표지·집회 등 (영/한/일/중) */
  var EXCLUDE_RE = /\b(school|elementary|middle school|high school|university|college|campus|academy|station|subway|metro|stn|railway|railroad|platform|turnstile|ticket gate|office|city hall|apartment|apt|villa|officetel|condo|hospital|clinic|pharmacy|church|cathedral|chapel|gas station|gasoline|petrol|lpg|store|mart|shop|mall|market|hotel|motel|inn|resort|restaurant|cafe|coffee|bakery|convenience|road sign|traffic sign|street sign|signage|signpost|parking|toilet|restroom|bank|post office|police|fire station|protest|rally|demonstration|billboard|banner|bus stop|bus|taxi|construction|map|diagram|logo|flag|poster|screenshot|chart|document|manuscript|specimen|outcrop|geology|geological|fossil|stratum|stratigraphy|micrograph|thin section)\b/i;
  var EXCLUDE_WORDS = [
    '초등학교','중학교','고등학교','대학교','학교','병원','의원','약국','교회','성당','대성당','아파트','빌라','주유소','편의점','마트','상점','가게','호텔','여관','모텔','식당','카페','커피','베이커리','주차장','표지판','안내판','이정표','안내도','현수막','집회','시위','시청','구청','주민센터','우체국','은행','경찰서','소방서','정류장','역명판','승강장','개찰구','지하철','전철','기차역','산후조리원','공사','리조트',
    '学校','小学校','中学校','高等学校','大学','駅','病院','教会','コンビニ','ホテル','ガソリンスタンド','駐車場','標識',
    '學校','中學','大學','車站','醫院','教堂','酒店','便利店','加油站','商店','路牌','停車'
  ];
  function isExcluded(c){
    var hay = ((c && c.title || '') + ' ' + (c && c.desc || '') + ' ' + (c && c.obj || '') + ' ' + (c && c.cats || '')).toLowerCase();
    if(EXCLUDE_RE.test(hay)) return true;
    for(var i = 0; i < EXCLUDE_WORDS.length; i++){
      if(hay.indexOf(EXCLUDE_WORDS[i]) >= 0) return true;
    }
    return false;
  }
  function parseCommons(json, lat, lon){
    var pages = (json && json.query && json.query.pages) || {};
    var list = [];
    for(var k in pages){
      if(!Object.prototype.hasOwnProperty.call(pages, k)) continue;
      var p = pages[k] || {}; if(!p.title) continue;
      var ii = (p.imageinfo && p.imageinfo[0]) || {};
      var em = ii.extmetadata || {};
      var thumb = ii.thumburl || ii.url || '';
      if(!thumb) continue;
      var co = (p.coordinates && p.coordinates[0]) || {};
      var gla = Number(metaVal(em, 'GPSLatitude')), glo = Number(metaVal(em, 'GPSLongitude'));
      if(!isFinite(gla) || !isFinite(glo) || (gla === 0 && glo === 0)){ gla = Number(co.lat); glo = Number(co.lon); }
      var hasGeo = isFinite(gla) && isFinite(glo) && (gla !== 0 || glo !== 0);
      var dist = hasGeo ? haversineM(lat, lon, gla, glo) : 999999;
      var idx = (typeof p.index === 'number') ? p.index : 999;
      list.push({
        title: String(p.title), file: String(p.title).replace(/^File:/i, ''),
        desc: cleanMeta(metaVal(em, 'ImageDescription')),
        obj: cleanMeta(metaVal(em, 'ObjectName')),
        cats: cleanMeta(metaVal(em, 'Categories')),
        thumb: thumb, w: Number(ii.thumbwidth) || 0,
        lat: hasGeo ? gla : Number(lat), lon: hasGeo ? glo : Number(lon),
        hasGeo: hasGeo, dist: dist, idx: idx, pageUrl: ii.descriptionurl || ''
      });
    }
    /* 가까운 순 — 좌표가 있으면 실제 거리, 없으면 API 색인 순서(index) */
    list.sort(function(a, b){
      if(a.hasGeo && b.hasGeo) return a.dist - b.dist;
      if(a.hasGeo !== b.hasGeo) return a.hasGeo ? -1 : 1;
      return a.idx - b.idx;
    });
    return list;
  }
  /* 현재 언어 글자 판별 — 한국어면 한글 이름 후보를 우선 */
  var SCRIPT = { ko:/[가-힣]/, ja:/[\u3040-\u30ff\u4e00-\u9fff]/, zh:/[\u4e00-\u9fff]/, th:/[\u0e00-\u0e7f]/ };
  function nameOf(c, lg){
    lg = lg || lang();
    var nativeFirst = !!SCRIPT[lg];
    var vals = nativeFirst ? [c.desc, c.obj, c.file] : [c.obj, c.desc, c.file];
    var re = SCRIPT[lg];
    if(re){
      for(var i = 0; i < vals.length; i++){ var v = cleanName(vals[i], lg); if(v && re.test(v)) return v; }
    }
    for(var j = 0; j < vals.length; j++){ var w = cleanName(vals[j], lg); if(w) return w; }
    return '';
  }
  function pickCommons(list, lg){
    if(!list || !list.length) return null;
    lg = lg || lang();
    var ok = [];
    for(var i = 0; i < list.length; i++){ if(!isExcluded(list[i])) ok.push(list[i]); }
    if(!ok.length) return null;
    var re = SCRIPT[lg] || null;
    for(var ti = 0; ti < 4; ti++){
      for(var j = 0; j < ok.length; j++){
        var c = ok[j], nm = nameOf(c, lg); if(!nm) continue;
        var big = c.w >= 320;
        var mine = re ? re.test(nm) : true;
        if(ti === 0 && big && mine) return c;
        if(ti === 1 && big) return c;
        if(ti === 2 && mine) return c;
        if(ti === 3) return c;
      }
    }
    return ok[0];
  }
  /* v365 (#19): 크로스페이드용 후보 여러 장 — 고른 1장 + 나머지 안 뺈 명소 후보(가까운 순 · 썸네일 큰 것, 최대 4장) */
  function pickCommonsList(list, lg, first){
    var out = [], seen = {};
    function add(c){
      if(!c || !c.thumb) return;
      var key = String(c.thumb).split('/').pop() || String(c.thumb);
      if(seen[key]) return; seen[key] = 1;
      out.push({ thumb:c.thumb, name:nameOf(c, lg) || cleanName(c.file, lg) || '', lat:c.lat, lon:c.lon, dist:Math.round(c.dist), pageUrl:c.pageUrl || '' });
    }
    add(first);
    if(!list) return out;
    for(var i = 0; i < list.length && out.length < 4; i++){
      if(isExcluded(list[i])) continue;
      if(list[i].w < 320) continue;
      add(list[i]);
    }
    return out;
  }
  function tryCommons(lat, lon){
    return fetchJson(commonsUrl(lat, lon), FETCH_MS).then(function(json){
      var parsed = parseCommons(json, lat, lon);
      var c = pickCommons(parsed, lang());
      if(!c) return null;
      var nm = nameOf(c, lang()) || cleanName(c.file, lang());
      var dtx = c.hasGeo ? distText(c.dist) : '';
      var photos = pickCommonsList(parsed, lang(), c);
      return {
        src: 'commons', name: nm,
        sub: dtx ? t('nearSub', { d: dtx }) : t('tapMap'),
        desc: c.desc || '', thumb: c.thumb, lat: c.lat, lon: c.lon, dist:Math.round(c.dist),
        w: c.w, pageUrl: c.pageUrl, photos: photos
      };
    });
  }

  /* ---------- 2순위: Wikipedia GeoSearch + pageimages (명소 문서만) ---------- */
  function wikiUrl(wl, lat, lon, radius){
    return 'https://' + wl + '.wikipedia.org/w/api.php?action=query&generator=geosearch' +
      '&ggscoord=' + encodeURIComponent(Number(lat).toFixed(5) + '|' + Number(lon).toFixed(5)) +
      '&ggsradius=' + radius + '&ggslimit=12&ggsnamespace=0' +
      '&prop=pageimages|coordinates|description&piprop=thumbnail&pithumbsize=960&pilimit=12&colimit=12' +
      '&format=json&origin=*';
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
  /* 문서 설명/제목이 명소 키워드에 걸리는 문서만 (학교·회사·아파트 같은 문서 거르기) */
  var GOOD_RE = /\b(park|mountain|peak|beach|lake|pond|palace|temple|shrine|museum|gallery|landmark|garden|waterfall|valley|island|tower|observatory|plaza|square|bridge|fortress|ruins|monument|memorial|zoo|aquarium|forest|harbor|harbour|river|bay|coast|seaside|hot spring|viewpoint|lookout)\b/i;
  var GOOD_WORDS = [
    '공원','호수','저수지','해변','해수욕장','바다','궁궐','사찰','박물관','미술관','유적','문화재','기념관','폭포','계곡','섬','정원','타워','전망대','광장','유원지','동물원','수족관','온천','휴양림','수목원','성지','서원','향교','성곽','산성','왕릉','고분','한옥마을','관광','명소','기념공원','못',
    '公園','名所','滝','渓谷','島','庭園','温泉',
    '公园','景点','名胜','瀑布','园林'
  ];
  function isGoodDoc(p){
    var hay = (String(p && p.title || '') + ' ' + String(p && p.desc || '')).toLowerCase();
    if(GOOD_RE.test(hay)) return true;
    for(var i = 0; i < GOOD_WORDS.length; i++){ if(hay.indexOf(GOOD_WORDS[i].toLowerCase()) >= 0) return true; }
    if(/(?:^|[\s(,])산(?=$|[\s),.은는이가의을를에])/.test(hay)) return true;   /* '산' 한 글자는 낱말일 때만(부산·울산·산업 오인 방지) */
    return false;
  }
  function pickWiki(list, radius){
    if(!list || !list.length) return null;
    var good = [];
    for(var i = 0; i < list.length; i++){ if(isGoodDoc(list[i])) good.push(list[i]); }
    if(!good.length) return null;
    var best = null;
    for(var a = 0; a < good.length; a++){ if(good[a].w >= 320){ best = good[a]; break; } }
    if(!best){ for(var b = 0; b < good.length; b++){ if(good[b].w >= 200){ best = good[b]; break; } } }
    if(!best) best = good[0];
    best._radius = radius;
    return best;
  }
  function tryWiki(wl, lat, lon, radius){
    return fetchJson(wikiUrl(wl, lat, lon, radius), FETCH_MS).then(function(json){
      var list = parseWiki(json, lat, lon);
      var best = pickWiki(list, radius);
      if(best && !best._photos){
        /* v365 (#19): 명소 문서 중 썸네일 있는 것들을 최대 4장까지 후보로 */
        var ps = [{ thumb:best.thumb, name:best.title, lat:best.lat, lon:best.lon }], seen = {}; seen[best.thumb] = 1;
        for(var i = 0; i < list.length && ps.length < 4; i++){
          var g = list[i];
          if(!g || !g.thumb || !isGoodDoc(g) || g.w < 320 || seen[g.thumb]) continue;
          seen[g.thumb] = 1;
          ps.push({ thumb:g.thumb, name:g.title, lat:g.lat, lon:g.lon });
        }
        best._photos = ps;
      }
      return best;
    });
  }
  function findWiki(lat, lon){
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
            photos: best._photos || [{ thumb:best.thumb, name:best.title, lat:best.lat, lon:best.lon }],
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
  /* 1순위 Commons → 2순위 Wikipedia(명소 문서) → null(→ 기본 풍경) */
  function findPlace(lat, lon){
    return tryCommons(lat, lon).then(function(item){
      if(item) return item;
      return findWiki(lat, lon);
    }, function(){ return findWiki(lat, lon); });
  }
  function fallbackItem(lat, lon){
    var seed = Math.abs(Math.round((Number(lat) || 0) * 1000)) + Math.abs(Math.round((Number(lon) || 0) * 1000));
    var f = FALLBACK[seed % FALLBACK.length] || FALLBACK[0];
    /* v365 (#19): 기본 풍경도 4종을 골고루 크로스페이드로 돌린다 */
    var photos = [];
    for(var i = 0; i < FALLBACK.length; i++){ var fx = FALLBACK[(seed + i) % FALLBACK.length]; if(fx && fx.url) photos.push({ thumb:fx.url, name:t('fallbackName') }); }
    return { src:'fallback', ftype:f.k, name:t('fallbackName'), sub:t('tapMap'), thumb:f.url, lat:Number(lat)||0, lon:Number(lon)||0, dist:0, photos:photos };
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
    STATE.photos = photosOf(item); STATE.idx = 0; STATE.front = 'a'; STATE.rotBusy = false; STATE.failed = {};
    if(item && key) cachePut(key, item);
    paint();
    try{ startRotate(); }catch(eR){}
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
      /* v359: 캐시 키에 소스 버전을 붙여 v358 캐시(좌표,언어)를 자동 무효화 */
      var key = coordKey(pos.lat, pos.lon) + CACHE_VER; STATE.coord = key;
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
      var q = encodeURIComponent(((it.src === 'wiki' || it.src === 'commons') && it.name ? it.name + ' ' : '') + Number(lat).toFixed(5) + ',' + Number(lon).toFixed(5));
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
        findPlace: findPlace, findWiki: findWiki, fallbackItem: fallbackItem, distText: distText, haversineM: haversineM,
        coordKey: coordKey, cacheGet: cacheGet, cachePut: cachePut, parseWiki: parseWiki,
        commonsUrl: commonsUrl, parseCommons: parseCommons, pickCommons: pickCommons, pickCommonsList: pickCommonsList, nameOf: nameOf, isExcluded: isExcluded,
        photosOf: photosOf, showPhoto: showPhoto, startRotate: startRotate, stopRotate: stopRotate, ROTATE_MS: ROTATE_MS,
        LS_CACHE: LS_CACHE, CACHE_VER: CACHE_VER, TTL: TTL, FETCH_MS: FETCH_MS, FALLBACK: FALLBACK, MIN_DROP: 0,
        _apply: function(item){ STATE.item = item; STATE.photos = photosOf(item); STATE.idx = 0; STATE.front = 'a'; paint(); try{ startRotate(); }catch(eR){} return STATE.item; },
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
