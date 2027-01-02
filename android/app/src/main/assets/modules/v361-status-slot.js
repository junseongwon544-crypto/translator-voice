/* =====================================================================
   v361 ⓪ 🚨 상황 알림 통합 1줄 슬롯 (modules/v361-status-slot.js)
     · 번역기 첫 화면 맨 위(#v356TopSlot 안) 한 줄 자리를 하나로 통합 — 예전 #v353EventBar(🎉 행사) +
       #v355DealsBar(🔥 땡처리) 6초 교대 슬롯을 대체한다 (v347-gems.js v361-loader 로 로드 · index.html 무변경)
     · 항목과 우선순위(준 님 확정):
         1) 🛫 공항 혼잡 예고 — 빨간색 강조 · 항상 맨 앞(최우선) · 기존 v185 동시간대 혼잡도(워커 ?congestion=) 캐시
         2) ✈️ 항공 지연·결항 — 기본색 · 등록 항공편(워커 ?flight=) 캐시 · 소리 알림은 기존 FlightAlertWorker 담당
         3) 🚧 시위·교통 통제 — 주황 포인트 · window.jb361SetAlerts(list) 훅으로만 표시(평소 가짜 알림 0)
         4) 🌧️ 날씨 특보(눈·비·미세먼지 나쁨) — 기본색 · Open-Meteo(0원 · 키 없음) 캐시
         5) 🎉 지역 행사·축제·명절 — window.jb353.events (기존 v353 연동)
         6) 🔥 오늘 땡처리 — window.jb355Deals (기존 v355 연동)
     · 순환 주기 SLOT_MS = 3000 (3초) — 준 님 확정
     · 탭 → 해당 화면 즉시 이동: 혼잡/항공편 → #airportModal(내 비행기) · 날씨 → #weatherModal ·
            행사 → v353 행사 모달 · 땡처리 → 항공권 특가 목록
     · ✕ → 그 알림만 오늘(행사는 종료일)까지 숨김 — localStorage jb361_slot_hide_v1
     · 데이터 원가 0원: 기존 캐시·기존 모듈·무료 Open-Meteo 만 사용 · 실시간 소스가 없으면 비워 둔다(가짜 라이브 0)
     · 7개 국어 · 라이트/다크 · 360/390 겹침 0 (v356 #v356TopSlot push-down 그대로 사용)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var SLOT_MS = 3000;
  var TEMP_SHOW_MS = 4500;   /* v439: 상단 1줄 알림은 4.5초 일시 배너 */
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var LS_CONG = 'jb361_slot_cong_v1';
  var LS_FLIGHT = 'jb361_slot_flight_v1';
  var LS_WX = 'jb361_slot_wx_v1';
  var LS_HIDE = 'jb361_slot_hide_v1';
  var LS_POS = 'jb361_slot_pos_v1';
  var TTL_CONG = 30 * 60 * 1000;
  var TTL_FLIGHT = 10 * 60 * 1000;
  var TTL_WX = 30 * 60 * 1000;
  var MAX_STALE = 24 * 60 * 60 * 1000;

  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    congDep:{ko:'{ap} 출국 혼잡 예고 · 3시간 전 도착', en:'{ap} departure congestion alert · arrive 3 h early', ja:'{ap} 出国混雑予告 · 3時間前に到着', zh:'{ap} 出境拥堵预警 · 请提前3小时到达', th:'{ap} แจ้งเตือนความแออัดขาออก · ถึงสนามบินก่อน 3 ชม.', vi:'{ap} cảnh báo đông ở đi · đến sớm 3 giờ', es:'{ap} aviso de congestión de salida · llegue 3 h antes', ru:'{ap} предупреждение о пробках при вылете · прибыть на 3 часа раньше'},
    congArr:{ko:'{ap} 입국 혼잡 예고 · 입국심사 50분 이상', en:'{ap} arrival congestion alert · immigration 50+ min', ja:'{ap} 入国混雑予告 · 入国審査50分以上', zh:'{ap} 入境拥堵预警 · 入境审查50分钟以上', th:'{ap} แจ้งเตือนความแออัดขาเข้า · ตรวจคนเข้าเมือง 50 นาที+', vi:'{ap} cảnh báo đông ở đến · nhập cảnh 50 phút+', es:'{ap} aviso de congestión de llegada · inmigración 50+ min', ru:'{ap} предупреждение о пробках при прибытии · иммиграционный контроль 50+ мин.'},
    fltCancel:{ko:'{code} 결항 · {from}→{to}', en:'{code} cancelled · {from}→{to}', ja:'{code} 欠航 · {from}→{to}', zh:'{code} 取消 · {from}→{to}', th:'{code} ยกเลิกเที่ยวบิน · {from}→{to}', vi:'{code} đã hủy · {from}→{to}', es:'{code} cancelado · {from}→{to}', ru:'{code} отменен · {from}→{to}'},
    fltDivert:{ko:'{code} 회항 · {from}→{to}', en:'{code} diverted · {from}→{to}', ja:'{code} 目的地変更 · {from}→{to}', zh:'{code} 备降 · {from}→{to}', th:'{code} เที่ยวบินเปลี่ยนเส้นทาง · {from}→{to}', vi:'{code} chuyển hướng · {from}→{to}', es:'{code} desviado · {from}→{to}', ru:'{code} перенаправлен · {from}→{to}'},
    fltDelay:{ko:'{code} 지연 +{n}분 · {from}→{to}', en:'{code} delayed +{n} min · {from}→{to}', ja:'{code} 遅延 +{n}分 · {from}→{to}', zh:'{code} 延误 +{n}分钟 · {from}→{to}', th:'{code} ล่าช้า +{n} นาที · {from}→{to}', vi:'{code} trễ +{n} phút · {from}→{to}', es:'{code} retrasado +{n} min · {from}→{to}', ru:'{code} с задержкой +{n} мин · {from}→{to}'},
    wxSnow:{ko:'눈 예보 · 미끄럼 주의', en:'Snow forecast · watch your step', ja:'雪予報 · 足元に注意', zh:'降雪预报 · 小心路滑', th:'พยากรณ์หิมะ · ระวังลื่น', vi:'Dự báo tuyết · cẩn thận trơn trượt', es:'Previsión de nieve · cuidado al caminar', ru:'Прогноз снега · следите за своим шагом'},
    wxRain:{ko:'비 특보 · 우산 챙기세요', en:'Rain alert · bring an umbrella', ja:'雨の注意報 · 傘をお忘れなく', zh:'降雨提醒 · 记得带伞', th:'แจ้งเตือนฝน · พกร่มด้วย', vi:'Cảnh báo mưa · nhớ mang ô', es:'Aviso de lluvia · lleva paraguas', ru:'Предупреждение о дожде · возьмите с собой зонтик'},
    wxDust:{ko:'미세먼지 나쁨 · 마스크 챙기세요', en:'Fine dust is high · wear a mask', ja:'PM2.5 悪化 · マスクを', zh:'细颗粒物较差 · 请戴口罩', th:'ฝุ่นละเอียดสูง · ใส่หน้ากาก', vi:'Bụi mịn cao · hãy đeo khẩu trang', es:'Polvo fino alto · usa mascarilla', ru:'Высокое содержание мелкой пыли · надеть маску'},
    evNow:{ko:'{name} 진행 중', en:'{name} is on now', ja:'{name} 開催中', zh:'{name} 正在进行', th:'{name} กำลังจัดอยู่', vi:'{name} đang diễn ra', es:'{name} en curso', ru:'{name} сейчас включено'},
    evSoon:{ko:'{name} · {d}일 후', en:'{name} · in {d} days', ja:'{name} · あと{d}日', zh:'{name} · {d}天后', th:'{name} · อีก {d} วัน', vi:'{name} · còn {d} ngày', es:'{name} · en {d} días', ru:'{name} · через {d} дней'},
    evFc:{ko:'{name} · {d}일 남음', en:'{name} · {d} days ahead', ja:'{name} · あと{d}日', zh:'{name} · 还有{d}天', th:'{name} · ล่วงหน้า {d} วัน', vi:'{name} · trước {d} ngày', es:'{name} · faltan {d} días', ru:'{name} · {d} дня вперед'},
    closeAria:{ko:'오늘은 이 알림 숨기기', en:'Hide this alert for today', ja:'今日はこのお知らせを隠す', zh:'今天不再显示这条通知', th:'ซ่อนแจ้งเตือนนี้ของวันนี้', vi:'Ẩn thông báo này hôm nay', es:'Ocultar este aviso por hoy', ru:'Скрыть это оповещение на сегодня'},
    hideToast:{ko:'오늘은 이 알림을 보여 드리지 않을게요', en:'This alert will be hidden today', ja:'今日はこのお知らせを表示しません', zh:'今天不再显示这条通知', th:'วันนี้จะไม่แสดงแจ้งเตือนนี้', vi:'Hôm nay sẽ ẩn thông báo này', es:'Hoy no mostraremos este aviso', ru:'Это оповещение будет скрыто сегодня.'},
    openAria:{ko:'알림 열기', en:'Open alert', ja:'お知らせを開く', zh:'打开通知', th:'เปิดแจ้งเตือน', vi:'Mở thông báo', es:'Abrir aviso', ru:'Открыть оповещение'}
  };
  function tr(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function lsDel(k){ try{ localStorage.removeItem(k); }catch(e){} }
  function jparse(s){ try{ return s ? JSON.parse(s) : null; }catch(e){ return null; } }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  function pad2(n){ return (n < 10 ? '0' : '') + n; }
  function isoDay(d){ d = d || new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function nowMs(){
    try{ if(typeof window.__jb361Now === 'number' && window.__jb361Now > 0) return window.__jb361Now; }catch(e){}
    return Date.now();
  }
  function todayIso(){ return isoDay(new Date(nowMs())); }
  function isOffline(){ try{ if(typeof navigator !== 'undefined' && navigator && navigator.onLine === false) return true; }catch(e){} return false; }
  function workerBase(){
    try{ if(window.JB347_WORKER) return String(window.JB347_WORKER).replace(/\/+$/, ''); }catch(e0){}
    return WORKER;
  }
  function workerHeaders(url){
    try{ if(typeof window.jb283WorkerHeaders === 'function') return window.jb283WorkerHeaders(url, { 'Accept':'application/json' }); }catch(e){}
    return { 'Accept':'application/json' };
  }

  /* ---------- 숨김(jb361_slot_hide_v1 = { key: 'YYYY-MM-DD' }) ---------- */
  function hideGet(){ var o = jparse(lsGet(LS_HIDE)); return (o && typeof o === 'object') ? o : {}; }
  function hideSet(key, untilIso){ try{ var o = hideGet(); o[String(key)] = String(untilIso || todayIso()); lsSet(LS_HIDE, JSON.stringify(o)); }catch(e){} }
  function hideClear(){ try{ lsDel(LS_HIDE); }catch(e){} }
  function isHidden(key){
    try{
      var o = hideGet(); var u = o[String(key)]; if(!u) return false;
      return String(u) >= todayIso();
    }catch(e){ return false; }
  }

  /* ---------- 상태 ---------- */
  var STATE = { injected:false, curKey:'', curType:'', curIdx:-1, curAlert:null, hookAlerts:[], congBusy:false, flightBusy:false, wxBusy:false, lastRefresh:0, lastErr:'', tempSig:'', tempAt:0 };
  var PRIORITY = { congestion:100, flight:80, protest:70, traffic:70, weather:60, info:50, event:40, deals:30 };
  var ICONS = { congestion:'🛫', flight:'✈️', protest:'🚧', traffic:'🚧', weather:'🌧️', info:'ℹ️', event:'🎉', deals:'🔥' };
  var DEFAULT_COLOR = { congestion:'congestion', flight:'flight', protest:'protest', traffic:'protest', weather:'weather', info:'flight', event:'event', deals:'deals' };

  /* ---------- 위치·국가 → 날씨 좌표 ---------- */
  var CAPITALS = {
    KR:{ lat:37.5665, lon:126.9780, ko:'서울', en:'Seoul' },
    TH:{ lat:13.7563, lon:100.5018, ko:'방콕', en:'Bangkok' },
    JP:{ lat:35.6762, lon:139.6503, ko:'도쿄', en:'Tokyo' },
    VN:{ lat:21.0278, lon:105.8342, ko:'하노이', en:'Hanoi' },
    TW:{ lat:25.0330, lon:121.5654, ko:'타이베이', en:'Taipei' },
    CN:{ lat:39.9042, lon:116.4074, ko:'베이징', en:'Beijing' },
    PH:{ lat:14.5995, lon:120.9842, ko:'마닐라', en:'Manila' },
    SG:{ lat:1.3521, lon:103.8198, ko:'싱가포르', en:'Singapore' },
    US:{ lat:40.7128, lon:-74.0060, ko:'뉴욕', en:'New York' },
    EU:{ lat:48.8566, lon:2.3522, ko:'파리', en:'Paris' }
  };
  var TZ_CC = {
    'Asia/Seoul':'KR', 'Asia/Tokyo':'JP', 'Asia/Bangkok':'TH', 'Asia/Ho_Chi_Minh':'VN', 'Asia/Saigon':'VN',
    'Asia/Shanghai':'CN', 'Asia/Taipei':'TW', 'Asia/Hong_Kong':'HK', 'Asia/Singapore':'SG',
    'Asia/Manila':'PH', 'Asia/Kuala_Lumpur':'MY', 'Asia/Jakarta':'ID',
    'Europe/London':'EU', 'Europe/Paris':'EU', 'Europe/Berlin':'EU', 'Europe/Madrid':'EU', 'Europe/Rome':'EU',
    'America/New_York':'US', 'America/Chicago':'US', 'America/Denver':'US', 'America/Los_Angeles':'US',
    'Australia/Sydney':'US', 'Pacific/Auckland':'US'
  };
  var LANG_CC = { ko:'KR', en:'US', ja:'JP', zh:'CN', th:'TH', vi:'VN', es:'EU', ru:'НАС' };
  function detectCc(){
    try{ var g = jparse(lsGet('transit_geo_v1')); if(g && /^[A-Za-z]{2}$/.test(String(g.cc || ''))) return String(g.cc).toUpperCase(); }catch(e0){}
    try{ var f = jparse(lsGet('fx_geo_v1')); if(f && /^[A-Za-z]{2}$/.test(String(f.cc || ''))) return String(f.cc).toUpperCase(); }catch(e1){}
    try{
      var tz = String((Intl.DateTimeFormat().resolvedOptions() || {}).timeZone || '');
      if(TZ_CC[tz]) return TZ_CC[tz];
    }catch(e2){}
    return LANG_CC[lang()] || 'KR';
  }
  function locInfo(){
    var p = jparse(lsGet(LS_POS));
    if(p && isFinite(Number(p.lat)) && isFinite(Number(p.lon))) return { lat:Number(p.lat), lon:Number(p.lon), place:String(p.place || ''), src:'pos' };
    var cc = detectCc();
    var cap = CAPITALS[cc] || CAPITALS.KR;
    var nm = lang() === 'ko' ? cap.ko : cap.en;
    if(!CAPITALS[cc]) return { lat:cap.lat, lon:cap.lon, place:nm, src:'cap', cc:'KR' };
    return { lat:cap.lat, lon:cap.lon, place:nm, src:'cap', cc:cc };
  }
  function locKey(loc){ return Number(loc.lat).toFixed(2) + ',' + Number(loc.lon).toFixed(2); }

  /* ---------- ① 공항 혼잡 예고 (기존 v185 워커 ?congestion= · 캐시) ---------- */
  function v185Specs(){
    try{ if(window.v185 && typeof window.v185.specs === 'function'){ var s = window.v185.specs(); if(s && s.length) return s; } }catch(e){}
    return [];
  }
  function congsig(specs){ var a = []; for(var i = 0; i < specs.length; i++){ var s = specs[i] || {}; a.push(String(s.kind || '') + '|' + String(s.code || '') + '|' + String(s.target || '')); } return a.join(';'); }
  function loadCongCache(){ var c = jparse(lsGet(LS_CONG)); if(c && c.items && c.items.length) return c; return null; }
  function fetchCongestion(force){
    try{
      if(STATE.congBusy) return false;
      var specs = v185Specs();
      var sig = congsig(specs);
      var c = loadCongCache();
      var fresh = !!(c && c.sig === sig && (nowMs() - Number(c.ts || 0)) < TTL_CONG);
      if(fresh && !force) return false;
      if(!specs.length || isOffline() || typeof fetch !== 'function') return false;
      STATE.congBusy = true;
      var seq = Date.now();
      STATE.congSeq = seq;
      var out = [];
      var pending = specs.length;
      function done(){
        pending--;
        if(pending > 0) return;
        STATE.congBusy = false;
        if(STATE.congSeq !== seq) return;
        if(out.length){ lsSet(LS_CONG, JSON.stringify({ sig:sig, ts:Date.now(), items:out })); try{ render(); }catch(e0){} }
      }
      for(var i = 0; i < specs.length; i++){
        (function(sp){
          var base = workerBase();
          var url = base + '/?congestion=' + encodeURIComponent(sp.code) + '&mode=' + encodeURIComponent(sp.kind) + (sp.target ? ('&target=' + encodeURIComponent(sp.target)) : '');
          var guard = setTimeout(function(){ done(); }, 12000);
          var settled = false;
          function fin(){ if(settled) return; settled = true; try{ clearTimeout(guard); }catch(e0){} done(); }
          try{
            fetch(url, { method:'GET', headers:workerHeaders(url) }).then(function(r){ return r ? r.json() : null; }).then(function(j){
              if(j && j.ok === true){
                var s = (sp.kind === 'departure' ? j.departure : j.arrival) || null;
                if(s){
                  out.push({ kind:sp.kind, code:String(sp.code || '').toUpperCase(), airportName:String(j.airportName || ''), target:String(j.targetTime || sp.target || ''), level:String(s.level || ''), window30Count:Number(s.window30Count) || 0, window60Count:Number(s.window60Count) || 0 });
                }
              }
              fin();
            }).catch(function(){ fin(); });
          }catch(e1){ fin(); }
        })(specs[i]);
      }
      return true;
    }catch(e){ STATE.congBusy = false; return false; }
  }

  /* ---------- ② 항공 지연·결항 (등록 항공편 · 워커 ?flight= · 캐시) ---------- */
  function ticketFlight(){
    var m = jparse(lsGet('jb169_vault_meta_v1')) || {};
    var t = m.ticket || {}, r = m.returnTicket || {};
    var code = String(t.flight || r.flight || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    if(!code){ try{ if(window.jbFlightData && window.jbFlightData.iata) code = String(window.jbFlightData.iata).toUpperCase(); }catch(e0){} }
    return code;
  }
  function loadFlightCache(){ var c = jparse(lsGet(LS_FLIGHT)); return (c && c.code) ? c : null; }
  function delayMinOf(gd){
    try{
      var s = gd && gd.scheduled, e = gd && (gd.estimated || gd.actual);
      if(!s || !e) return 0;
      var ms = function(v){
        if(typeof v === 'number' || /^-?\d{9,13}$/.test(String(v).trim())){ var n = Number(v); if(!isFinite(n)) return NaN; return Math.abs(n) < 1e12 ? n * 1000 : n; }
        return Date.parse(String(v));
      };
      var a = ms(s), b = ms(e); if(!isFinite(a) || !isFinite(b)) return 0;
      return Math.round((b - a) / 60000);
    }catch(e){ return 0; }
  }
  function normFlight(j, code){
    if(!j || typeof j !== 'object') return null;
    var o = j.origin || {}, d = j.destination || {};
    var dm = delayMinOf(j.gateDepartureTimes || {});
    return {
      code:String(j.iata || code || ''), cancelled:!!j.cancelled, diverted:!!j.diverted, delayMin:dm,
      from:String(o.iata || ''), to:String(d.iata || ''), originName:String(o.friendlyName || ''), destName:String(d.friendlyName || '')
    };
  }
  function fetchFlight(force){
    try{
      if(STATE.flightBusy) return false;
      var code = ticketFlight();
      if(!code) return false;
      var c = loadFlightCache();
      var fresh = !!(c && c.code === code && (nowMs() - Number(c.ts || 0)) < TTL_FLIGHT);
      if(fresh && !force) return false;
      if(isOffline() || typeof fetch !== 'function') return false;
      STATE.flightBusy = true;
      var url = workerBase() + '/?flight=' + encodeURIComponent(code);
      var guard = setTimeout(function(){ STATE.flightBusy = false; }, 12000);
      try{
        fetch(url, { method:'GET', headers:workerHeaders(url) }).then(function(r){ return r ? r.json() : null; }).then(function(j){
          try{ clearTimeout(guard); }catch(e0){}
          STATE.flightBusy = false;
          var f = normFlight(j, code);
          if(f){ f.ts = Date.now(); lsSet(LS_FLIGHT, JSON.stringify(f)); try{ render(); }catch(e1){} }
        }).catch(function(){ try{ clearTimeout(guard); }catch(e2){} STATE.flightBusy = false; });
      }catch(e3){ try{ clearTimeout(guard); }catch(e4){} STATE.flightBusy = false; }
      return true;
    }catch(e){ STATE.flightBusy = false; return false; }
  }

  /* ---------- ④ 날씨 특보 (Open-Meteo 0원 · 캐시) ---------- */
  function isSnowCode(c){ c = Number(c); return c === 71 || c === 73 || c === 75 || c === 77 || c === 85 || c === 86; }
  function isRainCode(c){ c = Number(c); return (c >= 51 && c <= 67) || (c >= 80 && c <= 82) || (c >= 95 && c <= 99); }
  function wxUrlForecast(loc){
    return 'https://api.open-meteo.com/v1/forecast?latitude=' + encodeURIComponent(loc.lat) + '&longitude=' + encodeURIComponent(loc.lon)
      + '&current=weather_code,precipitation,temperature_2m&hourly=precipitation_probability,weather_code,snowfall&daily=weather_code,precipitation_sum,snowfall_sum&timezone=auto&forecast_days=1';
  }
  function wxUrlAir(loc){
    return 'https://air-quality-api.open-meteo.com/v1/air-quality?latitude=' + encodeURIComponent(loc.lat) + '&longitude=' + encodeURIComponent(loc.lon) + '&current=pm2_5,pm10,european_aqi&timezone=auto';
  }
  function parseWx(d, air, loc){
    if(!d || !d.current) return null;
    var c = d.current, hl = d.hourly || {}, dl = d.daily || {};
    var curCode = Number(c.weather_code);
    var hcode = hl.weather_code || [], hprob = hl.precipitation_probability || [], hsnow = hl.snowfall || [];
    /* v374: 지금 시각부터 다음 24시간만 본다 (오늘 지난 시간·며칠 뒤 예보로 배너가 뜨지 않게) */
    var startIdx = 0;
    try{
      if(hl.time && hl.time.length){
        var nowH = Date.now();
        for(var t0 = 0; t0 < hl.time.length; t0++){
          var tv = Date.parse(hl.time[t0]);
          if(isFinite(tv) && tv + 3600000 > nowH){ startIdx = t0; break; }
        }
      }
    }catch(eSi){ startIdx = 0; }
    var probMax = 0, snowHour = false, rainHour = false;
    for(var i = startIdx; i < hprob.length && i < startIdx + 12; i++){
      var p = Number(hprob[i] || 0); if(p > probMax) probMax = p;
      if(isRainCode(hcode[i])) rainHour = true;
    }
    /* v374: 눈 예보는 앞으로 24시간 안에 눈 코드(71·73·75·77·85·86)이면서 강수확률 ≥ 50% 또는 시간당 적설 ≥ 1cm 일 때만 */
    for(var j = startIdx; j < hcode.length && j < startIdx + 24; j++){
      if(!isSnowCode(hcode[j])) continue;
      var pj = Number(hprob[j] || 0), sj = Number(hsnow[j] || 0);
      if(pj >= 50 || sj >= 1){ snowHour = true; break; }
    }
    var ac = (air && air.current) || {};
    return {
      place:String(loc.place || ''), code:curCode, precipNow:Number(c.precipitation) || 0,
      dailyCode:Number((dl.weather_code || [])[0]) || 0,
      dailyPrecip:Number((dl.precipitation_sum || [])[0]) || 0,
      snowfall:Number((dl.snowfall_sum || [])[0]) || 0,
      probMax:probMax, snowHour:snowHour, rainHour:rainHour,
      pm25:(ac.pm2_5 != null ? Number(ac.pm2_5) : NaN), pm10:(ac.pm10 != null ? Number(ac.pm10) : NaN), aqi:(ac.european_aqi != null ? Number(ac.european_aqi) : NaN)
    };
  }
  function loadWxCache(){ var c = jparse(lsGet(LS_WX)); return (c && isFinite(Number(c.code))) ? c : null; }
  function fetchWeather(force){
    try{
      if(STATE.wxBusy) return false;
      var loc = locInfo();
      var key = locKey(loc);
      var c = loadWxCache();
      var fresh = !!(c && c.key === key && (nowMs() - Number(c.ts || 0)) < TTL_WX);
      if(fresh && !force) return false;
      if(isOffline() || typeof fetch !== 'function') return false;
      STATE.wxBusy = true;
      var seq = Date.now(); STATE.wxSeq = seq;
      var guard = setTimeout(function(){ if(STATE.wxSeq === seq) STATE.wxBusy = false; }, 12000);
      var pAir = fetch(wxUrlAir(loc), { method:'GET', headers:{ 'Accept':'application/json' } }).then(function(r){ return r ? r.json() : null; }).catch(function(){ return null; });
      fetch(wxUrlForecast(loc), { method:'GET', headers:{ 'Accept':'application/json' } }).then(function(r){ return r ? r.json() : null; }).then(function(d){
        return pAir.then(function(air){
          if(STATE.wxSeq !== seq) return;
          try{ clearTimeout(guard); }catch(e0){}
          STATE.wxBusy = false;
          var s = parseWx(d, air, loc);
          if(s){ s.key = key; s.ts = Date.now(); lsSet(LS_WX, JSON.stringify(s)); try{ render(); }catch(e1){} }
        });
      }).catch(function(){ try{ clearTimeout(guard); }catch(e2){} STATE.wxBusy = false; });
      return true;
    }catch(e){ STATE.wxBusy = false; return false; }
  }

  /* ---------- 알림 목록 만들기 ---------- */
  function hookColorOf(type){ return DEFAULT_COLOR[type] || 'flight'; }
  function normalizeHook(a, i){
    if(!a || typeof a !== 'object') return null;
    var type = String(a.type || 'info').toLowerCase();
    if(type !== 'congestion' && type !== 'flight' && type !== 'protest' && type !== 'traffic' && type !== 'weather' && type !== 'event' && type !== 'deals' && type !== 'info') type = 'info';
    var txt = '';
    if(a.texts && typeof a.texts === 'object') txt = String(a.texts[lang()] || a.texts.en || a.texts.ko || '');
    if(!txt && a.text) txt = String(a.text);
    if(!txt) return null;
    var key = String(a.key || a.id || ('ext:' + type + ':' + txt.slice(0, 24) + ':' + i));
    return {
      key:key, type:type, icon:String(a.icon || ICONS[type] || 'ℹ️'), text:txt,
      priority:(a.priority != null ? Number(a.priority) : (PRIORITY[type] || 50)),
      color:hookColorOf(type), until:String(a.until || ''), url:String(a.url || ''), code:String(a.code || ''),
      action:String(a.action || ''), src:'hook'
    };
  }
  function eventAlert(){
    try{
      var jb = window.jb353;
      if(!jb || !jb.events || typeof jb.events.current !== 'function') return null;
      var st = jb.events.current(); if(!st || !st.ev) return null;
      var nm = st.ev.name ? String(st.ev.name[lang()] || st.ev.name.en || st.ev.name.ko || '') : '';
      var txt;
      if(st.stage === 'forecast') txt = tr('evFc', { name:nm, d:String(st.days) });
      else if(st.days <= 0){
        var t0 = new Date(nowMs()); var td = new Date(t0.getFullYear(), t0.getMonth(), t0.getDate());
        if(st.start && td.getTime() > st.start.getTime() && st.end && td.getTime() <= st.end.getTime()) txt = tr('evNow', { name:nm });
        else txt = tr('evNow', { name:nm });
      } else txt = tr('evSoon', { name:nm, d:String(st.days) });
      var until = '';
      try{ if(st.end && st.end.getFullYear){ until = st.end.getFullYear() + '-' + pad2(st.end.getMonth() + 1) + '-' + pad2(st.end.getDate()); } }catch(e0){}
      return { key:'event:' + String(st.ev.id || nm), type:'event', icon:String(st.ev.icon || '🎉'), text:txt, priority:PRIORITY.event, color:'event', until:until, src:'v353' };
    }catch(e){ return null; }
  }
  function dealsAlert(){
    try{
      var d = window.jb355Deals; if(!d) return null;
      if(typeof d.barEligible === 'function' && !d.barEligible()) return null;
      var st = (typeof d.state === 'function') ? d.state() : null;
      if(!st || !st.deals || !st.deals.length) return null;
      var bt = (typeof d.barText === 'function') ? String(d.barText() || '') : '';
      bt = bt.replace(/^🔥\s*/, '').replace(/\s*›\s*$/, '');
      if(!bt) return null;
      return { key:'deals:today', type:'deals', icon:'🔥', text:bt, priority:PRIORITY.deals, color:'deals', src:'v355' };
    }catch(e){ return null; }
  }
  function buildAlerts(){
    var out = [];
    var seen = {};
    function push(a){ if(!a || !a.key || seen[a.key]) return; if(isHidden(a.key)) return; seen[a.key] = 1; out.push(a); }
    /* ① 공항 혼잡 예고 — 빨간 강조 · 최우선 */
    try{
      var c = loadCongCache();
      if(c && c.items && c.items.length && (nowMs() - Number(c.ts || 0)) < MAX_STALE){
        for(var i = 0; i < c.items.length; i++){
          var it = c.items[i] || {};
          if(String(it.level) !== 'busy' && !(Number(it.window30Count) > 9)) continue;
          var ap = String(it.airportName || it.code || '');
          if(it.code && ap && ap !== it.code) ap = ap + ' (' + it.code + ')';
          var dep = it.kind !== 'arrival';
          push({ key:'congestion:' + String(it.kind || 'departure') + ':' + String(it.code || ''), type:'congestion', icon:'🛫',
            text:tr(dep ? 'congDep' : 'congArr', { ap:ap }), priority:PRIORITY.congestion, color:'congestion',
            code:String(it.code || ''), kind:String(it.kind || 'departure'), src:'v185' });
        }
      }
    }catch(e0){}
    /* ② 항공 지연·결항 — 기본색 */
    try{
      var f = loadFlightCache();
      if(f && (nowMs() - Number(f.ts || 0)) < MAX_STALE){
        var route = (f.from || '?') + '→' + (f.to || '?');
        if(f.cancelled) push({ key:'flight:' + f.code + ':cancel', type:'flight', icon:'✈️', text:tr('fltCancel', { code:f.code, from:f.from || '?', to:f.to || '?' }), priority:PRIORITY.flight, color:'flight', code:f.code, src:'v166' });
        else if(f.diverted) push({ key:'flight:' + f.code + ':divert', type:'flight', icon:'✈️', text:tr('fltDivert', { code:f.code, from:f.from || '?', to:f.to || '?' }), priority:PRIORITY.flight, color:'flight', code:f.code, src:'v166' });
        else if(Number(f.delayMin) > 15) push({ key:'flight:' + f.code + ':delay', type:'flight', icon:'✈️', text:tr('fltDelay', { code:f.code, n:String(Math.round(Number(f.delayMin))), from:f.from || '?', to:f.to || '?' }), priority:PRIORITY.flight, color:'flight', code:f.code, src:'v166' });
      }
    }catch(e1){}
    /* ③ 시위·교통 통제 등 외부 훅 (window.jb361SetAlerts) */
    for(var h = 0; h < STATE.hookAlerts.length; h++) push(STATE.hookAlerts[h]);
    /* ④ 날씨 특보 (눈 > 비 > 미세먼지 중 가장 급한 1개) */
    try{
      var w = loadWxCache();
      if(w && (nowMs() - Number(w.ts || 0)) < MAX_STALE){
        /* v374: 오늘/앞으로 24시간 안의 확실한 눈만 — (다음 24시간 눈 코드 + 강수확률 ≥ 50% / 적설 ≥ 1cm) · 지금 눈 코드 + 확률 ≥ 50% */
        var snow = !!w.snowHour || (isSnowCode(w.code) && (Number(w.probMax) >= 50 || Number(w.precipNow) > 0)) || ((Number(w.snowfall) >= 1) && isSnowCode(w.dailyCode));
        var rain = isRainCode(w.code) || isRainCode(w.dailyCode) || (Number(w.dailyPrecip) >= 20) || (Number(w.probMax) >= 70) || !!w.rainHour;
        var dust = (isFinite(Number(w.pm25)) && Number(w.pm25) >= 36) || (isFinite(Number(w.pm10)) && Number(w.pm10) >= 81);
        if(snow) push({ key:'weather:snow', type:'weather', icon:'🌧️', text:tr('wxSnow'), priority:PRIORITY.weather, color:'weather', src:'open-meteo' });
        else if(rain) push({ key:'weather:rain', type:'weather', icon:'🌧️', text:tr('wxRain'), priority:PRIORITY.weather, color:'weather', src:'open-meteo' });
        else if(dust) push({ key:'weather:dust', type:'weather', icon:'🌧️', text:tr('wxDust'), priority:PRIORITY.weather, color:'weather', src:'open-meteo' });
      }
    }catch(e2){}
    /* ⑤ 행사 · ⑥ 땡처리 */
    push(eventAlert());
    push(dealsAlert());
    out.sort(function(a, b){ return (Number(b.priority) || 0) - (Number(a.priority) || 0); });
    return out;
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v361SlotCss')) return;
      var st = document.createElement('style'); st.id = 'v361SlotCss';
      st.textContent =
        /* 예전 2줄 슬롯은 v361 통합 슬롯이 대신한다 */
        'html.jb361on #v353EventBar,html.jb361on #v355DealsBar{display:none !important}' +
        '#v361StatusSlot{display:flex;align-items:center;gap:4px;height:34px;max-height:34px;min-height:32px;padding:0 4px 0 10px;box-sizing:border-box;overflow:hidden;border-radius:999px;border:1px solid rgba(56,189,248,.55);background:linear-gradient(135deg,#e0f2fe 0%,#bae6fd 60%,#7dd3fc 100%);color:#0c4a6e;box-shadow:0 2px 8px rgba(15,23,42,.14);font-family:inherit;width:100%}' +
        'body > #v361StatusSlot{position:fixed !important;left:8px;right:8px;top:calc(env(safe-area-inset-top,0px) + 3px);z-index:91;width:auto}' +
        '#v356TopSlot #v361StatusSlot{position:relative !important;left:auto !important;right:auto !important;top:auto !important;width:100% !important;z-index:auto !important;box-shadow:0 2px 8px rgba(15,23,42,.12) !important}' +
        '#v361StatusSlot[hidden]{display:none !important}' +
        'html.jb353modalopen #v361StatusSlot,html.jb355popopen #v361StatusSlot,html.v360FlightOpen #v361StatusSlot{display:none !important}' +
        '#v361StatusSlot .v361ssOpen{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:5px;height:30px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;text-align:left;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v361StatusSlot .v361ssIco{flex:0 0 auto;font-size:13px;line-height:1}' +
        '#v361StatusSlot .v361ssTxt{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v361StatusSlot .v361ssClose{flex:0 0 auto;width:28px;height:28px;border-radius:999px;border:0;background:rgba(15,23,42,.12);color:inherit;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        /* ④ 날씨 · ② 항공 지연 = 기본색(하늘) · ② 는 살짝 더 푸른 톤 */
        'html[data-theme="dark"] #v361StatusSlot{background:linear-gradient(135deg,#0c4a6e 0%,#075985 60%,#0369a1 100%);color:#e0f2fe;border-color:#38bdf8}' +
        'html[data-theme="dark"] #v361StatusSlot .v361ssClose{background:rgba(255,255,255,.16)}' +
        '#v361StatusSlot[data-type="flight"]{background:linear-gradient(135deg,#dbeafe 0%,#bfdbfe 60%,#93c5fd 100%);color:#1e3a8a;border-color:rgba(59,130,246,.6)}' +
        'html[data-theme="dark"] #v361StatusSlot[data-type="flight"]{background:linear-gradient(135deg,#1e3a8a 0%,#1d4ed8 60%,#2563eb 100%);color:#eff6ff;border-color:#93c5fd}' +
        /* ③ 시위·교통 통제 — 주황 포인트 */
        '#v361StatusSlot[data-type="protest"]{background:linear-gradient(135deg,#ffedd5 0%,#fed7aa 60%,#fdba74 100%);color:#7c2d12;border-color:rgba(234,88,12,.55)}' +
        'html[data-theme="dark"] #v361StatusSlot[data-type="protest"]{background:linear-gradient(135deg,#7c2d12 0%,#9a3412 60%,#c2410c 100%);color:#ffedd5;border-color:#fdba74}' +
        /* ⑤ 행사 — 기존 노란색 그대로 */
        '#v361StatusSlot[data-type="event"]{background:linear-gradient(135deg,#fef3c7 0%,#fde68a 60%,#fcd34d 100%);color:#3b2300;border-color:rgba(180,83,9,.45);box-shadow:0 3px 12px rgba(15,23,42,.18)}' +
        'html[data-theme="dark"] #v361StatusSlot[data-type="event"]{background:linear-gradient(135deg,#78350f 0%,#92400e 60%,#b45309 100%);color:#fff7e6;border-color:#fcd34d}' +
        /* ⑥ 땡처리 — 기존 분홍빛 빨강 그대로 */
        '#v361StatusSlot[data-type="deals"]{background:linear-gradient(135deg,#fee2e2 0%,#fecaca 60%,#fca5a5 100%);color:#450a0a;border-color:rgba(220,38,38,.45);box-shadow:0 3px 12px rgba(15,23,42,.18)}' +
        'html[data-theme="dark"] #v361StatusSlot[data-type="deals"]{background:linear-gradient(135deg,#7f1d1d 0%,#991b1b 60%,#b91c1c 100%);color:#fff1f2;border-color:#fca5a5}' +
        /* ① 공항 혼잡 예고 — 진한 빨간 강조 + 최우선(살짝 두근거림 · reduced-motion 이면 정지) */
        '#v361StatusSlot[data-type="congestion"]{background:linear-gradient(135deg,#f87171 0%,#ef4444 45%,#dc2626 100%);color:#fff;border-color:#991b1b;box-shadow:0 3px 14px rgba(220,38,38,.5);animation:v361Urgent 1.8s ease-in-out infinite}' +
        'html[data-theme="dark"] #v361StatusSlot[data-type="congestion"]{background:linear-gradient(135deg,#ef4444 0%,#dc2626 50%,#b91c1c 100%);color:#fff;border-color:#fecaca;box-shadow:0 3px 14px rgba(239,68,68,.55)}' +
        'html[data-theme="dark"] #v361StatusSlot[data-type="congestion"] .v361ssClose{background:rgba(255,255,255,.22)}' +
        '@keyframes v361Urgent{0%,100%{box-shadow:0 3px 12px rgba(220,38,38,.42)}50%{box-shadow:0 3px 18px rgba(220,38,38,.78)}}' +
        '@media (prefers-reduced-motion:reduce){#v361StatusSlot[data-type="congestion"]{animation:none !important}}' +
        '@media (max-width:360px){#v361StatusSlot{padding-left:8px}#v361StatusSlot .v361ssOpen{font-size:11px;gap:4px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- DOM ---------- */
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
  function ensureDom(){
    try{
      injectCss();
      var bar = el('v361StatusSlot');
      if(!bar){
        bar = document.createElement('div');
        bar.id = 'v361StatusSlot';
        bar.hidden = true;
        bar.setAttribute('role', 'region');
        bar.setAttribute('aria-live', 'off');
        bar.innerHTML = '<button type="button" class="v361ssOpen" id="v361SlotOpen"><span class="v361ssIco" id="v361SlotIco" aria-hidden="true"></span><span class="v361ssTxt" id="v361SlotTxt"></span></button>' +
          '<button type="button" class="v361ssClose" id="v361SlotClose">✕</button>';
        var host = el('v356TopSlot') || document.body || document.documentElement;
        host.appendChild(bar);
        var ob = el('v361SlotOpen'); if(ob) ob.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openCurrent(); });
        var cb = el('v361SlotClose'); if(cb) cb.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e1){} hideCurrent(); });
      }
      var top = el('v356TopSlot');
      if(top && bar.parentNode !== top) top.appendChild(bar);
      try{ var root = document.documentElement; if(root && root.classList && !root.classList.contains('jb361on')) root.classList.add('jb361on'); }catch(e2){}
      var cl = el('v361SlotClose'); if(cl){ var ar = tr('closeAria'); if(cl.getAttribute('aria-label') !== ar) cl.setAttribute('aria-label', ar); }
      var op = el('v361SlotOpen'); if(op){ var ar2 = tr('openAria'); if(op.getAttribute('aria-label') !== ar2) op.setAttribute('aria-label', ar2); }
      STATE.injected = true;
      return bar;
    }catch(e){ return null; }
  }

  function currentList(){ return buildAlerts(); }
  function currentAlert(now){
    var items = buildAlerts(); if(!items.length) return null;
    var n = (typeof now === 'number') ? now : nowMs();
    var idx = Math.floor(n / SLOT_MS) % items.length;
    if(idx < 0) idx = 0;
    return { alert:items[idx], idx:idx, items:items };
  }

  function render(){
    try{
      if(typeof document === 'undefined') return false;
      var bar = ensureDom(); if(!bar) return false;
      var items = buildAlerts();
      if(!items.length || !splashGone()){
        if(!bar.hidden) bar.hidden = true;
        STATE.curKey = ''; STATE.curType = ''; STATE.curIdx = -1; STATE.curAlert = null;
        STATE.tempSig = ''; STATE.tempAt = 0;
        return false;
      }
      /* v439: 상단 노란 바 상시 유지 → 4~5초 일시 배너. 알림 묶음(시그니처)이 바뀔 때만 4.5초 다시 표시 */
      var sig = todayIso() + '|';
      for(var si = 0; si < items.length; si++) sig += String(items[si] && items[si].key || '') + ',';
      if(STATE.tempSig !== sig){ STATE.tempSig = sig; STATE.tempAt = Date.now(); }
      if(!STATE.tempAt) STATE.tempAt = Date.now();
      if(Date.now() - STATE.tempAt > TEMP_SHOW_MS){
        if(!bar.hidden) bar.hidden = true;
        try{ bar.setAttribute('data-v439-temp', '1'); }catch(eT1){}
        STATE.curKey = ''; STATE.curType = ''; STATE.curIdx = -1; STATE.curAlert = null;
        return false;
      }
      var n = nowMs();
      var idx = Math.floor(n / SLOT_MS) % items.length; if(idx < 0) idx = 0;
      var a = items[idx];
      STATE.curKey = a.key; STATE.curType = a.type; STATE.curIdx = idx;
      /* v380: 화면에 그려 둔 알림 객체를 그대로 고정 — 클릭 시 nowMs() 재계산으로 다른 알림이 열리던 경계 버그 수정 */
      STATE.curAlert = a;
      try{ bar.setAttribute('data-type', a.color || 'flight'); bar.setAttribute('data-key', a.key); bar.setAttribute('data-slot', String(idx)); }catch(e0){}
      var ico = el('v361SlotIco'); if(ico && ico.textContent !== a.icon) ico.textContent = a.icon;
      var tx = el('v361SlotTxt'); if(tx && tx.textContent !== a.text) tx.textContent = a.text;
      try{ bar.setAttribute('data-v439-temp', '0'); bar.setAttribute('data-v439-shown', String(STATE.tempAt || '')); }catch(eT0){}
      if(bar.hidden) bar.hidden = false;
      return true;
    }catch(e){ return false; }
  }
  function tick(){
    try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v361Slot')) return false; }catch(e0){}
    return render();
  }

  /* ---------- 동작 ---------- */
  function openAirportModal(code){
    var ok = false;
    try{ if(window.jbTravelHub && typeof window.jbTravelHub.apOpenModal === 'function') ok = !!window.jbTravelHub.apOpenModal(code || ''); }catch(e0){}
    if(!ok){ try{ var dm = el('v210DepModeBtn'); if(dm && dm.click){ dm.click(); ok = true; } }catch(e1){} }
    return ok;
  }
  function openWeather(){
    try{ if(window.jbTravelHub && typeof window.jbTravelHub.wxOpen === 'function'){ window.jbTravelHub.wxOpen(''); return true; } }catch(e0){}
    try{ var hb = el('hubWeatherBtn'); if(hb && hb.click){ hb.click(); return true; } }catch(e1){}
    return false;
  }
  function openCurrent(){
    try{
      /* v380: 클릭 순간의 nowMs() 가 아니라 지금 화면에 표시된 알림(STATE.curAlert)으로 이동한다 */
      var a = STATE.curAlert || (currentAlert() ? currentAlert().alert : null);
      if(!a) return false;
      if(a.type === 'congestion') return openAirportModal(a.code || '');
      if(a.type === 'flight'){
        var ok = openAirportModal('');
        try{
          var inp = el('airportFlightInput'), go = el('airportFlightGoBtn');
          if(a.code && inp){ inp.value = a.code; if(go && go.click) go.click(); }
        }catch(e0){}
        return ok;
      }
      if(a.type === 'weather') return openWeather();
      if(a.type === 'event'){
        try{ if(window.jb353 && window.jb353.events && typeof window.jb353.events.open === 'function'){ window.jb353.events.open(); return true; } }catch(e1){}
        return false;
      }
      if(a.type === 'deals'){
        try{ if(window.jb355Deals && typeof window.jb355Deals.openList === 'function'){ window.jb355Deals.openList(); return true; } }catch(e2){}
        try{ if(window.jb347Flights && typeof window.jb347Flights.open === 'function'){ window.jb347Flights.open(); return true; } }catch(e3){}
        return false;
      }
      if(a.url){
        try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(a.url); return true; } }catch(e4){}
        try{ window.open(a.url, '_blank'); return true; }catch(e5){}
      }
      return false;
    }catch(e){ return false; }
  }
  function hideCurrent(){
    try{
      var a0 = STATE.curAlert || (currentAlert() ? currentAlert().alert : null);
      if(!a0) return false;
      var a = a0;
      var until = todayIso();
      if(a.type === 'event' && a.until && a.until >= until) until = a.until;
      hideSet(a.key, until);
      toast(tr('hideToast'));
      try{ render(); }catch(e0){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 외부 훅 (시위·교통 통제 등 — 평소에는 비어 있음) ---------- */
  function setAlerts(list){
    try{
      var out = [];
      if(list && list.length){
        for(var i = 0; i < list.length; i++){ var n = normalizeHook(list[i], i); if(n) out.push(n); }
      }
      STATE.hookAlerts = out;
      try{ render(); }catch(e0){}
      return out.length;
    }catch(e){ return 0; }
  }
  function clearAlerts(){ return setAlerts([]); }
  function setNow(ms){ try{ window.__jb361Now = (ms == null ? 0 : Number(ms)); }catch(e){} return nowMs(); }
  function setLocation(lat, lon, place){
    try{
      if(!isFinite(Number(lat)) || !isFinite(Number(lon))){ lsDel(LS_POS); return false; }
      lsSet(LS_POS, JSON.stringify({ lat:Number(lat), lon:Number(lon), place:String(place || ''), ts:Date.now() }));
      try{ fetchWeather(true); }catch(e0){}
      return true;
    }catch(e){ return false; }
  }
  function refresh(force){
    try{
      STATE.lastRefresh = Date.now();
      try{ fetchCongestion(!!force); }catch(e0){}
      try{ fetchFlight(!!force); }catch(e1){}
      try{ fetchWeather(!!force); }catch(e2){}
      try{ render(); }catch(e3){}
      return true;
    }catch(e){ return false; }
  }
  function tryGeoOnce(){
    try{
      if(typeof navigator === 'undefined' || !navigator.geolocation) return;
      var p = jparse(lsGet(LS_POS));
      if(p && (Date.now() - Number(p.ts || 0)) < 6 * 3600 * 1000) return;
      if(!navigator.permissions || typeof navigator.permissions.query !== 'function') return;
      navigator.permissions.query({ name:'geolocation' }).then(function(st){
        if(!st || st.state !== 'granted') return;
        try{
          navigator.geolocation.getCurrentPosition(function(pos){
            var c = pos && pos.coords; if(!c) return;
            lsSet(LS_POS, JSON.stringify({ lat:Number(c.latitude), lon:Number(c.longitude), place:'', ts:Date.now() }));
            try{ fetchWeather(true); }catch(e0){}
          }, function(){}, { enableHighAccuracy:false, timeout:4000, maximumAge:1800000 });
        }catch(e1){}
      }).catch(function(){});
    }catch(e){}
  }

  /* ---------- 초기화 ---------- */
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureDom(); }catch(e1){}
    try{ render(); }catch(e2){}
    try{ setTimeout(function(){ try{ refresh(false); }catch(e){} }, 900); }catch(e3){}
    try{ tryGeoOnce(); }catch(e4){}
    try{
      setInterval(function(){ try{ tick(); }catch(e){} }, 250);
    }catch(e5){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v361Refresh')) return; }catch(eP){}
        try{ refresh(false); }catch(e){} 
      }, 10 * 60 * 1000);
    }catch(e6){}
    try{ window.addEventListener('online', function(){ try{ refresh(false); }catch(e){} }); }catch(e7){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ render(); }catch(e){} }, 420); } }catch(e0){}
      }, true);
    }catch(e8){}
    try{
      /* v356 ensureTopSlot 이 500ms 마다 옮기므로 우리 슬롯이 밖에 있으면 다시 넣는다 */
      setInterval(function(){
        try{
          if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v361Dom')) return;
          var b = el('v361StatusSlot'), top = el('v356TopSlot');
          if(b && top && b.parentNode !== top) top.appendChild(b);
          var root = document.documentElement;
          if(root && root.classList && !root.classList.contains('jb361on')) root.classList.add('jb361on');
        }catch(e){}
      }, 700);
    }catch(e9){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb361Status = {
        version: VERSION, T: T, t: tr, SLOT_MS: SLOT_MS,
        enabled: function(){ return true; },
        alerts: function(){ return buildAlerts(); },
        current: function(){ var c = currentAlert(); return c ? c.alert : null; },
        shown: function(){ return STATE.curAlert; },
        tick: tick, render: render, refresh: refresh,
        setNow: setNow, setAlerts: setAlerts, clearAlerts: clearAlerts, setLocation: setLocation,
        hideCurrent: hideCurrent, hideGet: hideGet, hideClear: hideClear, isHidden: isHidden,
        open: openCurrent, openCurrent: openCurrent, openAirportModal: openAirportModal, openWeather: openWeather,
        detectCc: detectCc, locInfo: locInfo,
        LS: { CONG: LS_CONG, FLIGHT: LS_FLIGHT, WX: LS_WX, HIDE: LS_HIDE, POS: LS_POS },
        _state: function(){ return STATE; }, _fetchCongestion: fetchCongestion, _fetchFlight: fetchFlight, _fetchWeather: fetchWeather
      };
      window.jb361SetAlerts = setAlerts;
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
