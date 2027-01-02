/* =====================================================================
   v355 ① 🔥 오늘 땡처리 — 번역기 화면 국가별 노출 (modules/v355-deals-banner.js)
     · 기존 GET /flights/deals 실데이터 · modules/v347-flights.js 상세 목록을 그대로 재사용 (원가 0원 · 커미션 0원)
     · 국가 판별: 기존 앱 위치 캐시(transit_geo_v1 · fx_geo_v1) → 타임존 → 앱 언어(ui_lang_v1) 순서
         (위치 권한 OFF: 타임존·앱 언어 폴백. 예: 앱 언어 ko + Asia/Seoul → 국내 KR)
     · 국내(KR) · 콜드 런 첫 실행(하루 1회): 번역기 화면 위에 특가 항공권 카드/시트를 자동 오픈
         [✕ 바로 번역기] · [오늘 그만 보기] 큰 버튼 · localStorage 날짜 키(jb355_deals_pop_v1)로 당일 재실행 시 다시 안 띄움
     · 해외(외국) · 앱 실행: 전체 화면/팝업 차단 금지 → 번역기 직행 + 상단 얇은 1줄 알림만 (높이 ≤ 34px)
         예: "🔥 오사카 왕복 11만 원 ›" + ✕ 당일 숨김(jb355_deals_bar_v1) · 탭 → v347-flights 특가 목록
     · 오프라인 또는 특가 0건: 자동 숨김
     · v353 행사 1줄 알림(🎉 · #v353EventBar)과 단일 슬롯: 둘 다 있으면 6초마다 번갈아 한 줄만 (두 줄로 쌓이지 않음)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V355D_T = {
    title:{ko:'오늘 땡처리', en:'Last-minute deals today', ja:'今日の激安航空券', zh:'今日特价机票', th:'ดีลตั๋วเครื่องบินวันนี้', vi:'Deal vé máy bay hôm nay', es:'Ofertas de vuelo de hoy', ru:'Горящие предложения сегодня'},
    lead:{ko:'오늘 가장 싸게 떨어진 항공권만 모았어요 · 가격·경유·수하물은 예약 전에 꼭 확인하세요', en:'Only the biggest flight price drops of today · check price, stops and baggage before booking', ja:'今日いちばん安くなった航空券だけ · 価格・乗り継ぎ・荷物は予約前に確認してください', zh:'只收集今天降价最多的机票 · 预订前请确认价格、经停和行李', th:'รวมเฉพาะตั๋วเครื่องบินที่ราคาลดมากที่สุดของวันนี้ · ตรวจสอบราคา จุดต่อเครื่อง และสัมภาระก่อนจอง', vi:'Chỉ gồm vé máy bay giảm giá mạnh nhất hôm nay · kiểm tra giá, quá cảnh và hành lý trước khi đặt', es:'Solo los billetes que más bajaron hoy · comprueba precio, escalas y equipaje antes de reservar', ru:'Только самые большие снижения цен на авиабилеты за сегодняшний день · проверьте стоимость, остановки и багаж перед бронированием'},
    closeTrans:{ko:'✕ 바로 번역기', en:'✕ Straight to translator', ja:'✕ 翻訳に戻る', zh:'✕ 直接去翻译', th:'✕ ไปที่ตัวแปลเลย', vi:'✕ Vào dịch ngay', es:'✕ Ir al traductor', ru:'✕ Прямо к переводчику'},
    closeOnly:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    airOnly:{ko:'✈️ 항공만', en:'✈️ Flights only', ja:'✈️ 航空券のみ', zh:'✈️ 仅机票', th:'✈️ เฉพาะตั๋วเครื่องบิน', vi:'✈️ Chỉ vé máy bay', es:'✈️ Solo vuelos', ru:'✈️ Только авиабилеты'},
    muteToday:{ko:'오늘 그만 보기', en:'Do not show today', ja:'今日はもう見ない', zh:'今天不再显示', th:'วันนี้ไม่ต้องแสดงอีก', vi:'Không hiện nữa hôm nay', es:'No mostrar hoy', ru:'Не показывать сегодня'},
    more:{ko:'전체 특가 보기 →', en:'See all deals →', ja:'特価をすべて見る →', zh:'查看全部特价 →', th:'ดูดีลทั้งหมด →', vi:'Xem tất cả deal →', es:'Ver todas las ofertas →', ru:'Посмотреть все предложения →'},
    book:{ko:'예약 페이지 열기 →', en:'Open booking page →', ja:'予約ページを開く →', zh:'打开预订页面 →', th:'เปิดหน้าจอง →', vi:'Mở trang đặt vé →', es:'Abrir página de reserva →', ru:'Открыть страницу бронирования →'},
    direct:{ko:'직항', en:'Direct', ja:'直行', zh:'直飞', th:'บินตรง', vi:'Bay thẳng', es:'Directo', ru:'Прямой'},
    stops:{ko:'경유 {n}회', en:'{n} stop(s)', ja:'乗り継ぎ{n}回', zh:'经停 {n} 次', th:'ต่อเครื่อง {n} ครั้ง', vi:'Quá cảnh {n} lần', es:'{n} escala(s)', ru:'{n} остановки(и)'},
    barFmt:{ko:'{city} 왕복 {price}', en:'{city} round trip {price}', ja:'{city} 往復 {price}', zh:'{city} 往返 {price}', th:'{city} ไป-กลับ {price}', vi:'{city} khứ hồi {price}', es:'{city} ida y vuelta {price}', ru:'{city} туда и обратно {price}'},
    barMuteAria:{ko:'오늘은 특가 알림 숨기기', en:'Hide flight deal alerts for today', ja:'今日の特価お知らせを隠す', zh:'今天不再显示特价通知', th:'ซ่อนแจ้งเตือนดีลของวันนี้', vi:'Ẩn thông báo deal hôm nay', es:'Ocultar avisos de ofertas por hoy', ru:'Скрыть оповещения о скидках на авиабилеты на сегодня'},
    mutedToast:{ko:'오늘은 특가 알림을 보여 드리지 않을게요', en:'No more flight deal alerts today', ja:'今日は特価お知らせを表示しません', zh:'今天不再显示特价通知', th:'วันนี้จะไม่แสดงแจ้งเตือนดีลอีก', vi:'Hôm nay sẽ không hiện thông báo deal nữa', es:'Hoy no mostraremos más avisos de ofertas', ru:'Сегодня больше не будет оповещений о скидках на авиабилеты'}
  };
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function t(k, vars){
    var row = V355D_T[k] || {};
    var s = String(row[lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel){ try{ return document.querySelector(sel); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  var LS_POP = 'jb355_deals_pop_v1';
  var LS_BAR = 'jb355_deals_bar_v1';
  var LS_ORIGIN = 'jb355_deals_origin_v1';
  var SLOT_MS = 6000;
  var STATE = { deals:[], loading:false, err:'', origin:'', seq:0, fetchedAt:0, cc:'', src:'', popupOpen:false, popupDone:false, barShown:false, slotYield:false, blockedByManual:false, currency:'krw', locale:'ko' };

  /* ---------- 국가 판별 (위치 캐시 → 타임존 → 앱 언어) ---------- */
  var TZ_CC = {
    'Asia/Seoul':'KR', 'Asia/Tokyo':'JP', 'Asia/Bangkok':'TH', 'Asia/Ho_Chi_Minh':'VN', 'Asia/Saigon':'VN',
    'Asia/Shanghai':'CN', 'Asia/Chongqing':'CN', 'Asia/Harbin':'CN', 'Asia/Urumqi':'CN', 'Asia/Taipei':'TW',
    'Asia/Hong_Kong':'HK', 'Asia/Singapore':'SG', 'Asia/Kuala_Lumpur':'MY', 'Asia/Manila':'PH',
    'Asia/Jakarta':'ID', 'Asia/Makassar':'ID', 'Asia/Jayapura':'ID', 'Asia/Pontianak':'ID',
    'Asia/Kolkata':'IN', 'Asia/Calcutta':'IN', 'Asia/Dubai':'AE', 'Asia/Kathmandu':'NP',
    'Europe/London':'GB', 'Europe/Paris':'FR', 'Europe/Berlin':'DE', 'Europe/Madrid':'ES', 'Europe/Rome':'IT',
    'America/New_York':'US', 'America/Chicago':'US', 'America/Denver':'US', 'America/Los_Angeles':'US',
    'America/Toronto':'CA', 'America/Mexico_City':'MX', 'America/Sao_Paulo':'BR', 'Australia/Sydney':'AU', 'Pacific/Auckland':'NZ'
  };
  var LANG_CC = { ko:'KR', en:'US', ja:'JP', zh:'CN', th:'TH', vi:'VN', es:'ES', ru:'НАС' };
  function ccFromTz(){
    try{
      var tz = '';
      try{ tz = String((Intl.DateTimeFormat().resolvedOptions() || {}).timeZone || ''); }catch(e0){ tz = ''; }
      if(!tz) return '';
      if(TZ_CC[tz]) return TZ_CC[tz];
      if(tz.indexOf('Asia/') === 0) return '';
      if(tz.indexOf('Europe/') === 0) return 'EU';
      if(tz.indexOf('America/') === 0) return 'US';
      if(tz.indexOf('Africa/') === 0) return 'AF';
      if(tz.indexOf('Australia/') === 0) return 'AU';
      return '';
    }catch(e){ return ''; }
  }
  function geoCc(){
    try{ var g = JSON.parse(lsGet('transit_geo_v1') || '{}'); if(g && /^[A-Za-z]{2}$/.test(String(g.cc || ''))) return String(g.cc).toUpperCase(); }catch(e0){}
    try{ var f = JSON.parse(lsGet('fx_geo_v1') || '{}'); if(f && /^[A-Za-z]{2}$/.test(String(f.cc || ''))) return String(f.cc).toUpperCase(); }catch(e1){}
    return '';
  }
  function detectCc(){
    var g = geoCc(); if(g) return { cc:g, src:'geo' };
    var z = ccFromTz(); if(z) return { cc:z, src:'tz' };
    return { cc:(LANG_CC[lang()] || 'KR'), src:'lang' };
  }
  function isDomestic(){ return detectCc().cc === 'KR'; }

  function pad2(n){ return (n < 10 ? '0' : '') + n; }
  function todayStr(now){
    var d = new Date(now == null ? Date.now() : now);
    return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
  }
  function fmtDate(s){
    var x = String(s || '');
    if(/^\d{4}-\d{2}-\d{2}/.test(x)) return x.slice(5, 10).replace(/-/g, '.');
    return x;
  }
  function isOffline(){ try{ if(typeof navigator !== 'undefined' && navigator && navigator.onLine === false) return true; }catch(e){} return false; }

  /* ---------- 특가 표시 ---------- */
  var EN_CITY = { BKK:'Bangkok', HKT:'Phuket', CNX:'Chiang Mai', NRT:'Tokyo Narita', HND:'Tokyo Haneda', KIX:'Osaka', FUK:'Fukuoka', CTS:'Sapporo', OKA:'Okinawa', TPE:'Taipei', HKG:'Hong Kong', SIN:'Singapore', SGN:'Ho Chi Minh', DAD:'Da Nang', HAN:'Hanoi', KUL:'Kuala Lumpur', MNL:'Manila', CEB:'Cebu', DPS:'Bali', DEL:'Delhi', SYD:'Sydney', GUM:'Guam', SAW:'Istanbul', CDG:'Paris', FRA:'Frankfurt', LAX:'Los Angeles', JFK:'New York', KMG:'Kunming', PEK:'Beijing', PVG:'Shanghai', UBN:'Ulaanbaatar', VVO:'Vladivostok' };
  function cityName(code){
    var c = String(code || '').toUpperCase();
    /* v359: v347-flights 의 7개 국어 도시명 표를 그대로 쓴다 (SEL·YNJ·HPH·TAO·TYO …) */
    try{ var f = fl(); if(f && typeof f.cityName === 'function'){ var v = f.cityName(c); if(v && v !== c) return String(v); } }catch(e0){}
    try{ if(window.jb347Flights && window.jb347Flights.iata && window.jb347Flights.iata[c]) return String(window.jb347Flights.iata[c]); }catch(e1){}
    return EN_CITY[c] || c;
  }
  function linkOf(u){ try{ var f = fl(); if(f && typeof f.linkedUrl === 'function') return f.linkedUrl(u); }catch(e){} return String(u || ''); }
  function fmtPrice(n){
    var v = Math.round(Number(n) || 0);
    if(lang() === 'ko'){
      if(v >= 10000) return Math.round(v / 10000) + '만 원';
      try{ return v.toLocaleString('ko-KR') + '원'; }catch(e0){ return String(v) + '원'; }
    }
    /* v360: 응답 currency(ko=krw · en=usd · ja=jpy …)에 맞춰 표기 */
    try{ var f0 = fl(); if(f0 && f0.fmtMoney) return f0.fmtMoney(v, STATE.currency || 'krw'); }catch(eM){}
    try{ return '₩' + v.toLocaleString('en-US'); }catch(e1){ return '₩' + v; }
  }
  /* ---------- v358: v347-flights 공통 표기 도우미 (없으면 로컬 폴백) ---------- */
  function fl(){ try{ return window.jb347Flights || null; }catch(e){ return null; } }
  function dropOf(d){
    var f = fl(); if(f && f.dropOf) return f.dropOf(d);
    try{ if(d && Object.prototype.hasOwnProperty.call(d, 'dropPct')){ if(d.dropPct == null || d.dropPct === '') return null; var n = Number(d.dropPct); return isFinite(n) ? n : null; } }catch(e){}
    return null;
  }
  function fieldModeOf(list){
    var f = fl(); if(f && f.fieldModeOf) return f.fieldModeOf(list);
    for(var i = 0; i < (list || []).length; i++){ var d = list[i]; if(d && (Object.prototype.hasOwnProperty.call(d, 'dropPct') || Object.prototype.hasOwnProperty.call(d, 'avgPrice'))) return true; }
    return false;
  }
  function periodText(d){ var f = fl(); return (f && f.periodText) ? f.periodText(d) : ''; }
  function daysOf(d){ var f = fl(); return (f && f.daysOf) ? f.daysOf(d) : 0; }
  function daysText(n){ var f = fl(); return (f && f.daysText) ? f.daysText(n) : (n ? n + '일' : ''); }
  function tripLabel(d){ var f = fl(); return (f && f.tripLabel) ? f.tripLabel(d) : (d && d.returnDate ? '왕복' : '편도'); }
  function flagOf(code){ var f = fl(); return (f && f.flagOf) ? f.flagOf(code) : '🌏'; }
  function pctText(p){ var f = fl(); return (f && f.pctText) ? f.pctText(p) : String(Math.round(Number(p) || 0)); }
  function updatedFull(ms){
    var f = fl(); if(f && f.updatedFull) return f.updatedFull(ms);
    return '';
  }
  function dropPctTxt(p){ return '-{p}%'.split('{p}').join(pctText(p)); }
  function sortedDeals(){
    var a = STATE.deals.slice(0);
    var fm = fieldModeOf(a);
    if(fm){
      a.sort(function(x, y){
        var dx = dropOf(x), dy = dropOf(y);
        dx = (dx === null) ? -1 : dx; dy = (dy === null) ? -1 : dy;
        if(dy !== dx) return dy - dx;
        return (Number(x.price) || 0) - (Number(y.price) || 0);
      });
    } else {
      a.sort(function(x, y){ return (Number(x.price) || 0) - (Number(y.price) || 0); });
    }
    return a;
  }
  function topDeal(){ var a = sortedDeals(); return a.length ? a[0] : null; }
  function barText(){
    var d = topDeal(); if(!d) return '';
    var per = periodText(d);
    if(!per) return '🔥 ' + t('barFmt', { city:cityName(d.destination), price:fmtPrice(d.price) }) + ' ›';
    var dy = daysText(daysOf(d));
    return '🔥 ' + cityName(d.destination) + ' ' + tripLabel(d) + ' ' + fmtPrice(d.price) + ' · ' + per + (dy ? ' ' + dy : '') + ' ›';
  }

  /* ---------- 데이터 ---------- */
  function workerBase(){
    try{ if(window.jb347Flights && typeof window.jb347Flights.workerBase === 'function') return String(window.jb347Flights.workerBase()); }catch(e0){}
    try{ if(window.JB347_WORKER) return String(window.JB347_WORKER).replace(/\/+$/, ''); }catch(e1){}
    return 'https://june-bee-ai.junseongwon544.workers.dev';
  }
  function currentOrigin(){
    try{ if(STATE.origin) return STATE.origin; var o = lsGet(LS_ORIGIN); if(/^[A-Z]{3}$/.test(o)) return o; }catch(e0){}
    try{ var st = window.jb347Flights && window.jb347Flights.state && window.jb347Flights.state(); if(st && st.origin) return String(st.origin).toUpperCase(); }catch(e1){}
    return 'PUS';
  }
  function loadDeals(){
    STATE.origin = currentOrigin();
    if(isOffline()){ STATE.deals = []; STATE.err = 'offline'; afterDeals(); return Promise.resolve(false); }
    if(typeof fetch !== 'function'){ STATE.deals = []; STATE.err = 'offline'; afterDeals(); return Promise.resolve(false); }
    var seq = ++STATE.seq;
    STATE.loading = true;
    /* v360: locale=<앱 언어> — 워커가 통화 자동 매핑 · 캐시도 locale 별 분리 */
    var url = workerBase() + '/flights/deals?origin=' + encodeURIComponent(STATE.origin) + '&locale=' + encodeURIComponent(lang()) + '&limit=12&intlOnly=1';
    var opts = { method:'GET', headers:{ 'Accept':'application/json' } };
    var to = null;
    try{ if(typeof AbortController === 'function'){ var ac = new AbortController(); opts.signal = ac.signal; to = setTimeout(function(){ try{ ac.abort(); }catch(e0){} }, 9000); } }catch(eA){}
    return fetch(url, opts).then(function(r){
      return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e1){} return { status:r.status, ok:r.ok, json:j }; });
    }).then(function(res){
      if(to) clearTimeout(to);
      if(seq !== STATE.seq) return false;
      STATE.loading = false;
      if(res && res.status === 200 && res.json && res.json.ok && res.json.deals && res.json.deals.length){
        var arr = [];
        for(var i = 0; i < res.json.deals.length; i++){
          var d = res.json.deals[i] || {};
          if(!d.destination || !(Number(d.price) > 0)) continue;
          arr.push(d);
        }
        /* v358: dropPct/avgPrice 가 오면 20% 이상만 (워커 v359 이전: 필드 없음 → 기존처럼 전부) */
        try{ var f3 = fl(); if(f3 && f3.filterDeals) arr = f3.filterDeals(arr); }catch(eF0){}
        STATE.deals = arr.slice(0, 12);
        STATE.fetchedAt = Number(res.json.cachedAt) || Date.now();
        STATE.currency = String(res.json.currency || 'krw').toLowerCase();
        STATE.locale = lang();
        STATE.err = STATE.deals.length ? '' : 'empty';
      } else {
        STATE.deals = []; STATE.err = 'empty';
      }
      afterDeals();
      return STATE.deals.length > 0;
    }, function(){
      if(to) clearTimeout(to);
      if(seq !== STATE.seq) return false;
      STATE.loading = false; STATE.deals = []; STATE.err = 'offline';
      afterDeals();
      return false;
    });
  }
  function afterDeals(){
    var c = detectCc(); STATE.cc = c.cc; STATE.src = c.src;
    if(STATE.deals.length && !isOffline()){
      tryShowPopup();
      renderAll();
    } else {
      closePopup(true);
      setBarVisible(false);
    }
    slotTick();
  }

  /* ---------- CSS ---------- */
  function ensureCss(){
    try{
      if(el('v355DealsCss')) return;
      var st = document.createElement('style'); st.id = 'v355DealsCss';
      st.textContent =
        /* 상단 얇은 1줄 알림 — v353 행사 바와 같은 자리(단일 슬롯) · 높이 32px(최대 34px) */
        '#v355DealsBar{position:fixed;left:8px;right:8px;top:calc(env(safe-area-inset-top,0px) + 3px);z-index:91;display:flex;align-items:center;gap:4px;height:32px;max-height:34px;padding:0 4px 0 10px;box-sizing:border-box;overflow:hidden;border-radius:999px;border:1px solid rgba(220,38,38,.45);background:linear-gradient(135deg,#fee2e2 0%,#fecaca 60%,#fca5a5 100%);color:#450a0a;box-shadow:0 3px 12px rgba(15,23,42,.18);font-family:inherit}' +
        'html[data-theme="dark"] #v355DealsBar{background:linear-gradient(135deg,#7f1d1d 0%,#991b1b 60%,#b91c1c 100%);color:#fff1f2;border-color:#fca5a5}' +
        '#v355DealsBar[hidden]{display:none !important}' +
        'html.jb353modalopen #v355DealsBar{display:none !important}' +
        'html.jb355popopen #v355DealsBar{display:none !important}' +
        'html.jb355popopen #v353EventBar{display:none !important}' +
        'html.jb355popopen #ch3Launcher{display:none !important}' +
        'html.jb355dealon body > .wrap{margin-top:38px}' +
        '#v355DealsBar .v355dbOpen{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:5px;height:30px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;text-align:left;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v355DealsBar .v355dbTxt{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v355DealsBar .v355dbClose{flex:0 0 auto;width:28px;height:28px;border-radius:999px;border:0;background:rgba(127,29,29,.14);color:inherit;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        /* 국내 첫 실행 특가 카드/시트 */
        '#v355DealsPop{position:fixed;inset:0;z-index:2600;display:flex;align-items:flex-end;justify-content:center;padding:0;box-sizing:border-box;background:rgba(8,12,22,.48);font-family:inherit}' +
        '#v355DealsPop[hidden]{display:none !important}' +
        '#v355DealsPop .v355dpCard{width:min(460px,100%);max-height:86vh;max-height:86dvh;overflow-y:auto;box-sizing:border-box;border-radius:22px 22px 0 0;padding:16px 14px calc(14px + env(safe-area-inset-bottom,0px));background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);border-bottom:0;box-shadow:0 -12px 40px rgba(8,12,22,.32)}' +
        'html[data-theme="dark"] #v355DealsPop .v355dpCard{background:#1b2029;border-color:rgba(255,255,255,.14)}' +
        '#v355DealsPop .v355dpHead{display:flex;align-items:center;gap:8px}' +
        '#v355DealsPop .v355dpIco{flex:0 0 auto;width:38px;height:38px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:20px;background:linear-gradient(150deg,#fee2e2,#fecaca);border:1px solid rgba(220,38,38,.35)}' +
        'html[data-theme="dark"] #v355DealsPop .v355dpIco{background:linear-gradient(150deg,#7f1d1d,#991b1b)}' +
        '#v355DealsPop #v355DealsTitle{margin:0;font-size:17px;font-weight:900;line-height:1.25;letter-spacing:-.2px}' +
        '#v355DealsPop .v355dpOnly{flex:0 0 auto;margin-left:auto;display:inline-flex;align-items:center;padding:3px 8px;border-radius:999px;border:1px solid rgba(220,38,38,.45);background:rgba(254,226,226,.85);color:#991b1b;font-size:10.5px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] #v355DealsPop .v355dpOnly{background:rgba(127,29,29,.65);color:#fecaca;border-color:#fca5a5}' +
        '#v355DealsPop .v355dpLead{margin:7px 2px 10px;font-size:11.5px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
        '#v355DealsPop .v355dpList{display:flex;flex-direction:column;gap:7px}' +
        '#v355DealsPop .v355dpDeal{display:grid;grid-template-columns:1fr auto;grid-template-areas:"city price" "meta book";gap:2px 8px;width:100%;box-sizing:border-box;text-align:left;padding:10px 12px;border-radius:15px;border:1px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v355DealsPop .v355dpDeal:active{transform:scale(.985)}' +
        '#v355DealsPop .v355dpCity{grid-area:city;font-size:14px;font-weight:900;line-height:1.25}' +
        '#v355DealsPop .v355dpPrice{grid-area:price;font-size:16px;font-weight:900;white-space:nowrap;color:#b91c1c}' +
        'html[data-theme="dark"] #v355DealsPop .v355dpPrice{color:#fca5a5}' +
        '#v355DealsPop .v355dpDrop{display:inline-block;margin-right:4px;padding:1px 6px;border-radius:999px;background:#fee2e2;color:#b91c1c;font-size:11px;font-weight:900;vertical-align:middle}' +
        'html[data-theme="dark"] #v355DealsPop .v355dpDrop{background:#4c1d1d;color:#fecaca}' +
        '#v355DealsPop .v355dpUpd{margin:7px 2px 0;font-size:10.5px;font-weight:800;color:var(--sub,#64748b);line-height:1.35}' +
        '#v355DealsPop .v355dpCity small{font-size:11px;font-weight:900;color:var(--accent-ink,#b45309)}' +
        '#v355DealsPop .v355dpMeta{grid-area:meta;font-size:11px;font-weight:700;color:var(--sub,#64748b);line-height:1.35}' +
        '#v355DealsPop .v355dpBook{grid-area:book;align-self:end;justify-self:end;font-size:11px;font-weight:900;color:var(--accent-ink,#b45309);white-space:nowrap}' +
        '#v355DealsPop .v355dpMore{width:100%;margin:10px 0 0;min-height:40px;border-radius:12px;border:1.5px dashed var(--line,#cbd5e1);background:transparent;color:var(--sub,#64748b);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '#v355DealsPop .v355dpBtns{display:flex;flex-direction:column;gap:8px;margin-top:12px}' +
        '#v355DealsPop .v355dpBtn{width:100%;min-height:48px;border-radius:14px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v355DealsPop .v355dpBtn.primary{border-color:#dc2626;background:linear-gradient(135deg,#ef4444 0%,#dc2626 60%,#b91c1c 100%);color:#fff}' +
        '#v355DealsPop .v355dpBtn:active{transform:scale(.985)}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- DOM ---------- */
  var wired = false;
  function ensureDom(){
    try{
      if(el('v355DealsBar') && el('v355DealsPop')) return true;
      ensureCss();
      if(typeof document === 'undefined' || !document.body) return false;
      if(!el('v355DealsBar')){
        var bar = document.createElement('div'); bar.id = 'v355DealsBar'; bar.hidden = true;
        bar.setAttribute('role', 'region'); bar.setAttribute('data-v355-deals', 'bar');
        bar.innerHTML = '<button type="button" class="v355dbOpen" id="v355DealsBarOpen"><span class="v355dbTxt" id="v355DealsBarTxt"></span></button>' +
          '<button type="button" class="v355dbClose" id="v355DealsBarClose" aria-label="' + esc(t('barMuteAria')) + '">✕</button>';
        document.body.appendChild(bar);
      }
      if(!el('v355DealsPop')){
        var pop = document.createElement('div'); pop.id = 'v355DealsPop'; pop.hidden = true;
        pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-modal', 'true'); pop.setAttribute('aria-labelledby', 'v355DealsTitle');
        pop.setAttribute('data-v355-deals', 'pop');
        pop.innerHTML = '<div class="v355dpCard" id="v355DealsCard">' +
            '<div class="v355dpHead"><span class="v355dpIco" aria-hidden="true">🔥</span><h3 id="v355DealsTitle"></h3><span class="v355dpOnly" id="v355DealsOnly"></span></div>' +
            '<p class="v355dpLead" id="v355DealsLead"></p>' +
            '<p class="v355dpUpd" id="v355DealsUpd"></p>' +
            '<div class="v355dpList" id="v355DealsList"></div>' +
            '<button type="button" class="v355dpMore" id="v355DealsMore"></button>' +
            '<div class="v355dpBtns">' +
              '<button type="button" class="v355dpBtn primary" id="v355DealsClose"></button>' +
              '<button type="button" class="v355dpBtn" id="v355DealsMute"></button>' +
            '</div>' +
          '</div>';
        document.body.appendChild(pop);
      }
      wire();
      return true;
    }catch(e){ return false; }
  }
  function wire(){
    if(wired) return true; wired = true;
    var o = el('v355DealsBarOpen'); if(o) o.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openList(); });
    var c = el('v355DealsBarClose'); if(c) c.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} hideBarToday(); });
    var x = el('v355DealsClose'); if(x) x.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} closePopup(); });
    var m = el('v355DealsMute'); if(m) m.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} muteToday(); });
    var more = el('v355DealsMore'); if(more) more.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openList(); });
    var list = el('v355DealsList');
    if(list) list.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 6){
        try{ if(n.getAttribute){ var u = n.getAttribute('data-v355-link'); if(u){ openLink(u); closePopup(); return; } } }catch(e0){}
        n = n.parentNode; d++;
      }
    });
    return true;
  }
  function openLink(u){
    try{ if(!u) return false; }catch(e0){}
    /* v359: 예약 링크에 앱 언어 locale·currency 붙이기 (v347-flights.linkedUrl) */
    try{ var fL = fl(); if(fL && typeof fL.linkedUrl === 'function') u = fL.linkedUrl(u); }catch(eL){}
    /* v366 (#38): 항공권 특가 예약 링크는 인앱 브라우저(자동 번역 ON)로 먼저 */
    try{ if(window.jb366Links && typeof window.jb366Links.openInApp === 'function' && window.jb366Links.openInApp(u, '')) return true; }catch(eL){}
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(u); return true; } }catch(e1){}
    try{ window.open(u, '_blank'); return true; }catch(e2){}
    return false;
  }
  function openList(){
    closePopup(true);
    try{ if(window.jb347Flights && typeof window.jb347Flights.open === 'function'){ window.jb347Flights.open(STATE.origin || undefined); return true; } }catch(e0){}
    toast(t('more'));
    return false;
  }
  function dealHtml(d){
    var dest = String(d.destination || '').toUpperCase();
    var stops = Number(d.changes) || 0;
    var days = daysOf(d);
    var per = periodText(d);
    var meta = (per ? per + ' · ' : '') + tripLabel(d) + ' · ' + (stops ? t('stops', { n:stops }) : t('direct'));
    var pct = dropOf(d);
    var badge = (pct !== null && pct >= 20) ? '<i class="v355dpDrop">' + esc(dropPctTxt(pct)) + '</i>' : '';
    return '<button type="button" class="v355dpDeal" data-v355-link="' + esc(linkOf(d.link)) + '">' +
      '<span class="v355dpCity">' + flagOf(dest) + ' ' + esc(cityName(dest)) + (days ? ' <small>' + esc(daysText(days)) + '</small>' : '') + '</span>' +
      '<span class="v355dpPrice">' + badge + esc(fmtPrice(d.price)) + '</span>' +
      '<span class="v355dpMeta">' + esc(meta) + '</span>' +
      '<span class="v355dpBook">' + esc(t('book')) + '</span>' +
    '</button>';
  }
  function renderPopup(){
    try{
      var ttl = el('v355DealsTitle'); if(ttl) ttl.textContent = t('title');
      var lead = el('v355DealsLead'); if(lead) lead.textContent = t('lead');
      var list = el('v355DealsList');
      if(list){
        var arr = sortedDeals().slice(0, 4);
        var h = '';
        for(var i = 0; i < arr.length; i++) h += dealHtml(arr[i]);
        list.innerHTML = h;
      }
      var updEl = el('v355DealsUpd'); if(updEl){ var ut = updatedFull(STATE.fetchedAt); updEl.textContent = ut; }
      var more = el('v355DealsMore'); if(more) more.textContent = t('more');
      var cl = el('v355DealsClose'); if(cl) cl.textContent = t('closeOnly');
      var mu = el('v355DealsMute'); if(mu) mu.textContent = t('muteToday');
      var only = el('v355DealsOnly'); if(only) only.textContent = t('airOnly');
      var bc = el('v355DealsBarClose'); if(bc) bc.setAttribute('aria-label', t('barMuteAria'));
      return true;
    }catch(e){ return false; }
  }
  function renderAll(){ renderPopup(); try{ if(STATE.barShown) setBarVisible(true); }catch(e){} }

  /* ---------- 팝업 (국내 · 콜드 런 하루 1회) ---------- */
  function splashGone(){
    try{
      var s = el('jbSplash'); if(!s) return true;
      if(s.hidden) return true;
      var c = getComputedStyle(s);
      if(c && (c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05)) return true;
      if(s.classList && s.classList.contains('jb-splash-out')) return true;
      return false;
    }catch(e){ return true; }
  }
  function translatorReady(){
    try{
      if(!splashGone()) return false;
      var root = document.documentElement;
      if(root && root.classList && root.classList.contains('jb353modalopen')) return false;
      var ids = ['v271TrManual', 'v271AsstManual'];
      for(var mi = 0; mi < ids.length; mi++){
        var man = el(ids[mi]);
        if(man && !man.hidden && man.getClientRects && man.getClientRects().length){ STATE.blockedByManual = true; return false; }
      }
      ids = ['aiModal', 'v276CommModal', 'aiConnectModal', 'v265First', 'helpModal', 'noticeModal', 'v275Coach'];
      for(var i = 0; i < ids.length; i++){
        var m = el(ids[i]);
        if(m && !m.hidden && m.getClientRects && m.getClientRects().length) return false;
      }
      var fan = el('v215Fan'); if(fan && fan.classList && fan.classList.contains('show')) return false;
      var w = qs('body > .wrap');
      if(!w) return false;
      var b = w.getBoundingClientRect();
      if(!(b.width > 0 && b.height > 0)) return false;
      return true;
    }catch(e){ return true; }
  }
  var popTries = 0;
  function tryShowPopup(){
    if(STATE.popupOpen || STATE.popupDone) return false;
    if(STATE.blockedByManual){ STATE.popupDone = true; return false; }
    if(!isDomestic() || isOffline() || !STATE.deals.length){ STATE.popupDone = true; return false; }
    var today = todayStr();
    if(lsGet(LS_POP) === today || lsGet(LS_BAR) === today){ STATE.popupDone = true; return false; }
    if(!translatorReady()){ popTries++; if(popTries <= 12) setTimeout(function(){ try{ tryShowPopup(); }catch(e){} }, 600); return false; }
    return openPopup();
  }
  function openPopup(){
    if(!ensureDom()) return false;
    if(isOffline() || !STATE.deals.length) return false;
    renderPopup();
    var pop = el('v355DealsPop'); if(!pop) return false;
    pop.hidden = false;
    STATE.popupOpen = true; STATE.popupDone = true;
    /* v356: 닫기 = 이번 실행만 닫기 — 열 때는 jb355_deals_pop_v1 을 저장하지 않는다 (오늘 그만 보기에서만 저장) */
    try{ document.documentElement.classList.add('jb355popopen'); }catch(e0){}
    setBarVisible(false);
    return true;
  }
  function closePopup(silent){
    var pop = el('v355DealsPop'); if(pop) pop.hidden = true;
    var was = STATE.popupOpen;
    STATE.popupOpen = false;
    try{ document.documentElement.classList.remove('jb355popopen'); }catch(e0){}
    if(!silent && was) slotTick();
    return true;
  }
  function muteToday(){
    lsSet(LS_BAR, todayStr());
    lsSet(LS_POP, todayStr());
    closePopup(true);
    setBarVisible(false);
    toast(t('mutedToast'));
    return true;
  }
  function hideBarToday(){
    lsSet(LS_BAR, todayStr());
    setBarVisible(false);
    toast(t('mutedToast'));
    return true;
  }

  /* ---------- 상단 1줄 바 · v353 행사 바와 단일 슬롯 ---------- */
  function barEligible(){
    if(!STATE.deals.length) return false;
    if(isOffline()) return false;
    if(STATE.popupOpen) return false;
    if(lsGet(LS_BAR) === todayStr()) return false;
    try{ var root = document.documentElement; if(root && root.classList && root.classList.contains('jb353modalopen')) return false; }catch(e0){}
    if(!translatorReady()) return false;
    return true;
  }
  function eventWants(){
    try{ if(window.jb353 && window.jb353.events && typeof window.jb353.events.current === 'function') return !!window.jb353.events.current(); }catch(e){}
    return false;
  }
  function setBarVisible(on){
    var bar = el('v355DealsBar'); if(!bar) return false;
    var root = document.documentElement;
    if(on){
      var tx = barText();
      var txt = el('v355DealsBarTxt'); if(txt && txt.textContent !== tx) txt.textContent = tx;
      if(bar.hidden) bar.hidden = false;
      try{ if(root && root.classList && !root.classList.contains('jb355dealon')) root.classList.add('jb355dealon'); }catch(e0){}
    } else {
      if(!bar.hidden) bar.hidden = true;
      try{ if(root && root.classList && root.classList.contains('jb355dealon')) root.classList.remove('jb355dealon'); }catch(e1){}
    }
    STATE.barShown = !!on;
    return true;
  }
  function slotTick(now){
    try{
      if(!ensureDom()) return false;
      if(typeof now === 'number'){ STATE.slotNow = now; }
      else if(typeof STATE.slotNow === 'number'){ now = STATE.slotNow; }
      else { now = Date.now(); }
      var root = document.documentElement;
      var evOn = eventWants();
      var ok = barEligible();
      var showDeals = false, yieldEv = false;
      if(ok){
        if(!evOn) showDeals = true;
        else {
          var phase = Math.floor(now / SLOT_MS) % 2;   /* 0 = 행사(🎉) · 1 = 땡처리(🔥) */
          if(phase === 1){ showDeals = true; yieldEv = true; }
        }
      }
      var eb = el('v353EventBar');
      if(evOn && eb){
        var modalOpen = !!(root && root.classList && root.classList.contains('jb353modalopen'));
        if(yieldEv){ if(!eb.hidden) eb.hidden = true; }
        else if(!showDeals && eb.hidden && !modalOpen){ eb.hidden = false; }
      }
      setBarVisible(showDeals);
      STATE.slotYield = yieldEv;
      return showDeals;
    }catch(e){ return false; }
  }

  /* ---------- 초기화 ---------- */
  function init(){
    try{ ensureCss(); }catch(e0){}
    try{ ensureDom(); }catch(e1){}
    var c = detectCc(); STATE.cc = c.cc; STATE.src = c.src;
    try{ loadDeals(); }catch(e2){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v355Deals')) return; }catch(e0){}
        slotTick();
      }, 400);
    }catch(e3){}
    try{
      window.addEventListener('online', function(){ try{ loadDeals(); }catch(e){} });
      window.addEventListener('offline', function(){ STATE.deals = []; STATE.err = 'offline'; setBarVisible(false); closePopup(true); });
    }catch(e4){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ if(STATE.locale !== lang()) loadDeals(); }catch(eR){} renderAll(); slotTick(); }, 420); } }catch(e0){}
      }, true);
    }catch(e5){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb355Deals = {
        version: VERSION, T: V355D_T, t: t, state: function(){ return STATE; },
        detectCc: detectCc, ccFromTz: ccFromTz, geoCc: geoCc, isDomestic: isDomestic,
        open: openPopup, close: closePopup, muteToday: muteToday, hideBarToday: hideBarToday, openList: openList,
        barEligible: barEligible, slotTick: slotTick, refresh: loadDeals, render: renderAll,
        barText: barText, fmtPrice: fmtPrice, cityName: cityName, todayStr: todayStr,
        LS: { POP: LS_POP, BAR: LS_BAR, ORIGIN: LS_ORIGIN }, SLOT_MS: SLOT_MS,
        _setDeals: function(list){ var arr = (list || []).slice(0); try{ var f4 = fl(); if(f4 && f4.filterDeals) arr = f4.filterDeals(arr); }catch(eF1){} STATE.deals = arr.slice(0, 12); STATE.fetchedAt = Date.now(); STATE.err = STATE.deals.length ? '' : 'empty'; afterDeals(); return STATE.deals.length; }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
