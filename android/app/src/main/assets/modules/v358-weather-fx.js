/* =====================================================================
   v358 ❄️ 눈·비 배경 애니메이션 (modules/v358-weather-fx.js)
     · 기존 날씨 데이터(window.jb178.rainCheck → open-meteo 현재 weather_code)가
       눈(snow)이면 여행 비서·커뮤니티 배경에 눈송이, 비(rain)면 빗줄기
     · 경량 Canvas (#v358WxCanvas) · pointer-events:none (터치 방해 0)
     · 모달/번역기 열리면 자동 정지 · prefers-reduced-motion 이면 끔 · 오프라인/날씨 없음 → 표시 안 함
     · ⚙️ 설정(#setModal)에 ON/OFF 토글 (v439: 기본 OFF · 사용자가 설정에서 켜기 · localStorage jb358_wxfx_on_v1)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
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
    head:{ko:'🌨️ 날씨 배경 애니메이션', en:'🌨️ Weather background', ja:'🌨️ 天気の背景アニメーション', zh:'🌨️ 天气背景动画', th:'🌨️ แอนิเมชันพื้นหลังตามอากาศ', vi:'🌨️ Hiệu ứng nền theo thời tiết', es:'🌨️ Animación de fondo según el tiempo', ru:'🌨️ Погодный фон'},
    desc:{ko:'눈·비가 오는 날 여행 비서·커뮤니티 배경에 눈송이·빗줄기를 보여 줘요 (기본 꺼짐 · 설정에서 켜기)', en:'Show snowflakes or rain streaks behind the Assistant and Community when it snows or rains (off by default, turn on in settings)', ja:'雪・雨の日に旅行アシスタントとコミュニティの背景へ雪や雨を表示します（既定オフ・設定でオン）', zh:'下雪或下雨时在旅行助手和社区背景显示雪花或雨线（默认关闭，可在设置中开启）', th:'แสดงเกล็ดหิมะหรือสายฝนด้านหลังผู้ช่วยเดินทางและชุมชนในวันที่มีหิมะหรือฝน (ค่าเริ่มต้นปิด · เปิดได้ในการตั้งค่า)', vi:'Hiển thị bông tuyết hoặc mưa sau Trợ lý du lịch và Cộng đồng khi có tuyết hoặc mưa (mặc định tắt · bật trong Cài đặt)', es:'Muestra copos de nieve o lluvia de fondo en el Asistente y la Comunidad cuando nieva o llueve (desactivado por defecto · actívalo en ajustes)', ru:'Показывать снежинки или полосы дождя позади Ассистента и сообщества, когда идет снег или дождь (по умолчанию отключено, включается в настройках).'}, 
    on:{ko:'켜짐', en:'ON', ja:'オン', zh:'开', th:'เปิด', vi:'Bật', es:'Sí', ru:'НА'},
    off:{ko:'꺼짐', en:'OFF', ja:'オフ', zh:'关', th:'ปิด', vi:'Tắt', es:'No', ru:'ВЫКЛЮЧЕННЫЙ'},
    snow:{ko:'❄️ 눈', en:'❄️ Snow', ja:'❄️ 雪', zh:'❄️ 雪', th:'❄️ หิมะ', vi:'❄️ Tuyết', es:'❄️ Nieve', ru:'❄️Снег'},
    rain:{ko:'🌧️ 비', en:'🌧️ Rain', ja:'🌧️ 雨', zh:'🌧️ 雨', th:'🌧️ ฝน', vi:'🌧️ Mưa', es:'🌧️ Lluvia', ru:'🌧️ Дождь'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }

  var LS_ON = 'jb358_wxfx_on_v1';
  var LS_CACHE = 'jb358_wxfx_cache_v1';
  var TTL = 20 * 60 * 1000;
  var STATE = { mode:'', screen:'', on:false, running:false, raf:0, cv:null, ctx:null, W:0, H:0, parts:[], last:0, hidden:false, reduced:false };
  var BLOCK_IDS = ['setModal','proModal','v228ProModal','helpModal','noticeModal','v234DrawerModal','ch3App','v285FoodModal','v288CourseShareModal','v238PreTripModal','v265DiaryModal','v346WorldModal','v306MeetModal','v283Lightbox','v215Tool','v171Viewer','liveFullModal','weatherModal','v271TrManual','v271AsstManual','v265First','v353EventModal','packModal','v347DealsModal','v355DealsPop'];

  function lsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, v); }catch(e){} }
  function isOn(){ try{ return lsGet(LS_ON) === '1'; }catch(e){ return false; } }
  function setOn(v){
    lsSet(LS_ON, v ? '1' : '0');
    STATE.on = !!v;
    paintToggle(); tick();
    return STATE.on;
  }
  function reducedMotion(){
    try{ return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }catch(e){ return false; }
  }
  function isOffline(){ try{ return !!(typeof navigator !== 'undefined' && navigator && navigator.onLine === false); }catch(e){ return false; } }

  /* ---------- CSS ---------- */
  function ensureCss(){
    try{
      if(el('v358WxCss')) return;
      var st = document.createElement('style'); st.id = 'v358WxCss';
      st.textContent =
        '#v358WxCanvas{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:96;display:none}' +
        '#v358WxCanvas.on{display:block}' +
        '@media (prefers-reduced-motion: reduce){#v358WxCanvas{display:none !important}}' +
        '#v358WxBox{margin:2px 0 10px;padding:10px 11px;border-radius:15px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);box-sizing:border-box}' +
        'html[data-theme="dark"] #v358WxBox{background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.14)}' +
        '#v358WxBox .v358wxRow{display:flex;align-items:center;gap:8px}' +
        '#v358WxBox .v358wxHead{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
        '#v358WxBox .v358wxBtn{flex:0 0 auto;min-width:64px;min-height:34px;padding:6px 12px;border-radius:999px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--sub,#64748b);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v358WxBox .v358wxBtn.on{border-color:#3b82f6;background:rgba(59,130,246,.14);color:#1d4ed8}' +
        'html[data-theme="dark"] #v358WxBox .v358wxBtn.on{border-color:#93c5fd;background:rgba(59,130,246,.26);color:#dbeafe}' +
        '#v358WxBox .v358wxDesc{margin:6px 1px 0;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- ⚙️ 설정 토글 ---------- */
  function ensureBox(){
    try{
      injectCss();
      var sm = el('setModal'); if(!sm || typeof document === 'undefined' || !document.body) return false;
      var card = sm.querySelector ? sm.querySelector('.procard') : null; if(!card) return false;
      var box = el('v358WxBox');
      if(!box){
        box = document.createElement('div'); box.id = 'v358WxBox';
        box.setAttribute('data-v358-wxfx', '1');
        box.innerHTML = '<div class="v358wxRow"><span class="v358wxHead" id="v358WxHead"></span><button type="button" class="v358wxBtn" id="v358WxToggle" role="switch" aria-checked="false"></button></div><p class="v358wxDesc" id="v358WxDesc"></p>';
        var sos = el('v355SosBox'), plan = el('v353PlanRow');
        if(sos && sos.parentNode === card) card.insertBefore(box, sos);
        else if(plan && plan.parentNode === card) card.insertBefore(box, plan.nextSibling);
        else card.appendChild(box);
        var tg = el('v358WxToggle');
        if(tg) tg.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} setOn(!isOn()); });
      }
      var hd = el('v358WxHead'); if(hd) hd.textContent = t('head');
      var ds = el('v358WxDesc'); if(ds) ds.textContent = t('desc');
      paintToggle();
      return true;
    }catch(e){ return false; }
  }
  function paintToggle(){
    try{
      var tg = el('v358WxToggle'); if(!tg) return;
      var on = isOn();
      tg.textContent = on ? t('on') : t('off');
      tg.setAttribute('aria-checked', on ? 'true' : 'false');
      tg.setAttribute('aria-label', t('head') + ' ' + (on ? t('on') : t('off')));
      if(on) tg.classList.add('on'); else tg.classList.remove('on');
    }catch(e){}
  }
  function injectCss(){ ensureCss(); }

  /* ---------- 화면 상태 ---------- */
  function screenNow(){
    try{
      var ai = el('aiModal'); if(ai && !ai.hidden) return 'trip';
      var cm = el('v276CommModal'); if(cm && !cm.hidden) return 'comm';
    }catch(e){}
    return '';
  }
  function blockerOpen(){
    try{
      for(var i = 0; i < BLOCK_IDS.length; i++){
        var m = el(BLOCK_IDS[i]); if(!m || m.hidden) continue;
        try{ if(m.getClientRects && m.getClientRects().length === 0) continue; }catch(eR){}
        return true;
      }
      try{ if(window.jb347Sheet && typeof window.jb347Sheet.isOpen === 'function' && window.jb347Sheet.isOpen()) return true; }catch(eS){}
    }catch(e){}
    return false;
  }
  function activeWanted(){
    if(!isOn() || STATE.reduced || !STATE.mode) return false;
    if(isOffline()) return false;
    if(typeof document !== 'undefined' && document.hidden) return false;
    if(!screenNow()) return false;          /* 번역기(메인) 화면 → 정지 */
    if(blockerOpen()) return false;         /* 모달 열림 → 정지 */
    return true;
  }

  /* ---------- Canvas ---------- */
  function ensureCanvas(){
    if(STATE.cv && STATE.cv.parentNode) return STATE.cv;
    var cv = el('v358WxCanvas');
    if(!cv){
      cv = document.createElement('canvas'); cv.id = 'v358WxCanvas'; cv.setAttribute('aria-hidden', 'true');
      cv.style.pointerEvents = 'none';
      (document.body || document.documentElement).appendChild(cv);
    }
    STATE.cv = cv; STATE.ctx = cv.getContext ? cv.getContext('2d') : null;
    resize();
    return cv;
  }
  function resize(){
    try{
      var cv = STATE.cv; if(!cv) return;
      var w = Math.max(1, window.innerWidth || document.documentElement.clientWidth || 390);
      var h = Math.max(1, window.innerHeight || document.documentElement.clientHeight || 800);
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      if(STATE.W === w && STATE.H === h && cv._dpr === dpr) return;
      STATE.W = w; STATE.H = h; cv._dpr = dpr;
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
      cv.style.width = w + 'px'; cv.style.height = h + 'px';
      if(STATE.ctx){ try{ STATE.ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }catch(e0){} }
      seedParts();
    }catch(e){}
  }
  function seedParts(){
    var w = STATE.W, h = STATE.H, arr = [], i, n;
    if(STATE.mode === 'snow'){
      n = Math.max(24, Math.min(70, Math.round(w * h / 13000)));
      for(i = 0; i < n; i++) arr.push({
        x: Math.random() * w, y: Math.random() * h, r: 1.1 + Math.random() * 2.6,
        vy: 16 + Math.random() * 34, vx: -8 + Math.random() * 16, a: 0.5 + Math.random() * 0.45, ph: Math.random() * 6.28
      });
    } else if(STATE.mode === 'rain'){
      n = Math.max(40, Math.min(120, Math.round(w * h / 8000)));
      for(i = 0; i < n; i++) arr.push({
        x: Math.random() * (w + 80), y: Math.random() * h, len: 9 + Math.random() * 13,
        vy: 520 + Math.random() * 360, vx: -70 - Math.random() * 40, a: 0.20 + Math.random() * 0.30
      });
    }
    STATE.parts = arr;
  }
  function drawFrame(now){
    try{
      var ctx = STATE.ctx, w = STATE.W, h = STATE.H;
      if(!ctx) return;
      ctx.clearRect(0, 0, w, h);
      var dt = STATE.last ? Math.min(0.05, (now - STATE.last) / 1000) : 0.016;
      STATE.last = now;
      var arr = STATE.parts, i;
      if(STATE.mode === 'snow'){
        for(i = 0; i < arr.length; i++){
          var f = arr[i];
          f.y += f.vy * dt; f.x += (f.vx + Math.sin((now / 1000) + f.ph) * 14) * dt;
          if(f.y > h + 6){ f.y = -6; f.x = Math.random() * w; }
          if(f.x < -6) f.x = w + 6; else if(f.x > w + 6) f.x = -6;
          ctx.beginPath();
          ctx.fillStyle = 'rgba(255,255,255,' + f.a.toFixed(3) + ')';
          ctx.arc(f.x, f.y, f.r, 0, 6.2832); ctx.fill();
        }
      } else if(STATE.mode === 'rain'){
        ctx.lineCap = 'round';
        for(i = 0; i < arr.length; i++){
          var r = arr[i];
          r.y += r.vy * dt; r.x += r.vx * dt;
          if(r.y > h + 14){ r.y = -14; r.x = Math.random() * (w + 80); }
          if(r.x < -20) r.x = w + 20;
          ctx.beginPath();
          ctx.strokeStyle = 'rgba(190,220,255,' + r.a.toFixed(3) + ')';
          ctx.lineWidth = 1.15;
          ctx.moveTo(r.x, r.y); ctx.lineTo(r.x + r.vx * (r.len / r.vy), r.y + r.len); ctx.stroke();
        }
      }
    }catch(e){}
  }
  function loop(now){
    if(!STATE.running) return;
    drawFrame(now || (typeof performance !== 'undefined' ? performance.now() : Date.now()));
    STATE.raf = (typeof requestAnimationFrame === 'function') ? requestAnimationFrame(loop) : setTimeout(function(){ loop(); }, 40);
  }
  function start(){
    if(STATE.running) return true;
    var cv = ensureCanvas(); if(!cv) return false;
    resize();
    if(!STATE.parts.length) seedParts();
    STATE.running = true; STATE.last = 0;
    try{ cv.classList.add('on'); }catch(e){}
    STATE.raf = (typeof requestAnimationFrame === 'function') ? requestAnimationFrame(loop) : setTimeout(function(){ loop(); }, 40);
    return true;
  }
  function stop(){
    STATE.running = false;
    try{ if(STATE.raf){ if(typeof cancelAnimationFrame === 'function') cancelAnimationFrame(STATE.raf); else clearTimeout(STATE.raf); } }catch(e0){}
    STATE.raf = 0;
    try{ if(STATE.cv){ STATE.cv.classList.remove('on'); var c = STATE.ctx; if(c) c.clearRect(0, 0, STATE.W, STATE.H); } }catch(e1){}
    try{ if(STATE.cv && STATE.cv.getBoundingClientRect){ /* keep canvas node but hidden via class */ } }catch(e2){}
    return true;
  }
  function tick(){
    STATE.reduced = reducedMotion();
    STATE.screen = screenNow();
    STATE.on = isOn();
    var want = activeWanted();
    STATE.hidden = !want;
    if(want){
      if(STATE._paintedMode !== STATE.mode){ STATE._paintedMode = STATE.mode; seedParts(); }
      if(!STATE.running) start();
    } else {
      if(STATE.running) stop();
    }
    return want;
  }

  /* ---------- 날씨 ---------- */
  function cacheRead(){ try{ return JSON.parse(localStorage.getItem(LS_CACHE) || 'null'); }catch(e){ return null; } }
  function cachePut(mode){
    try{ localStorage.setItem(LS_CACHE, JSON.stringify({ ts: Date.now(), mode: mode || '' })); }catch(e){}
  }
  var loadingWx = false;
  function useResult(r){
    loadingWx = false;
    var m = '';
    if(r && r.ok !== false && r.raining) m = r.snow ? 'snow' : 'rain';
    cachePut(m);
    setMode(m);
  }
  function refreshWeather(force){
    if(isOffline()){ setMode(''); return false; }
    var c = cacheRead();
    if(!force && c && c.ts && (Date.now() - c.ts) < TTL){
      setMode(c.mode || '');
      return true;
    }
    if(loadingWx) return false;
    loadingWx = true;
    if(window.jb178 && typeof window.jb178.rainCheck === 'function'){
      try{ window.jb178.rainCheck(function(r){ useResult(r); }); return true; }catch(e0){ loadingWx = false; }
    }
    /* 폴백: 직접 open-meteo (jb178 이 없을 때) */
    try{
      if(typeof fetch !== 'function'){ loadingWx = false; return false; }
      var go = function(pos){
        if(!pos){ useResult(null); return; }
        var url = 'https://api.open-meteo.com/v1/forecast?latitude=' + encodeURIComponent(pos.lat) + '&longitude=' + encodeURIComponent(pos.lon) + '&current=weather_code,precipitation,rain,showers&timezone=auto';
        fetch(url).then(function(r){ return r.json(); }).then(function(d){
          var cur = (d && d.current) || {}; var code = Number(cur.weather_code);
          var wet = (code >= 51 && code <= 82) || Number(cur.precipitation || 0) >= 0.1;
          var snow = (code >= 71 && code <= 77) || code === 85 || code === 86;
          useResult({ ok:true, raining:wet, snow:snow });
        }).catch(function(){ useResult(null); });
      };
      if(window.jb169 && typeof window.jb169.geolocate === 'function'){ window.jb169.geolocate(go); }
      else useResult(null);
      return true;
    }catch(e1){ loadingWx = false; return false; }
  }
  function setMode(m){
    STATE.mode = (m === 'snow' || m === 'rain') ? m : '';
    tick();
    return STATE.mode;
  }

  /* ---------- 초기화 ---------- */
  function init(){
    try{ ensureCss(); }catch(e0){}
    STATE.on = isOn();
    STATE.reduced = reducedMotion();
    try{
      var c = cacheRead();
      if(c && c.ts && (Date.now() - c.ts) < TTL && (c.mode === 'snow' || c.mode === 'rain')) STATE.mode = c.mode;
    }catch(e1){}
    try{ refreshWeather(false); }catch(e2){}
    try{
      window.addEventListener('resize', function(){ try{ if(STATE.cv){ STATE.W = 0; resize(); } }catch(e){} });
      window.addEventListener('online', function(){ try{ refreshWeather(true); }catch(e){} });
      window.addEventListener('offline', function(){ try{ setMode(''); }catch(e){} });
      try{
        var mq = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
        if(mq && mq.addEventListener) mq.addEventListener('change', function(){ STATE.reduced = reducedMotion(); tick(); });
      }catch(eM){}
      document.addEventListener('visibilitychange', function(){ tick(); });
      document.addEventListener('change', function(ev){ try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ paintToggle(); }catch(e){} }, 420); } }catch(eL){} }, true);
      document.addEventListener('click', function(ev){
        try{ var t0 = ev && ev.target; if(t0 && t0.closest && t0.closest('#v358WxToggle')) return; if(el('setModal') && !el('setModal').hidden) setTimeout(function(){ try{ ensureBox(); }catch(e){} }, 40); }catch(eC){}
      }, true);
    }catch(e3){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v358Wx')) return; }catch(eP){}
        try{ if(el('setModal') && !el('setModal').hidden && !el('v358WxBox')) ensureBox(); }catch(eB){}
        tick();
      }, 500);
    }catch(e4){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v358Wx')) return; }catch(eP){}
        if(!document.hidden && screenNow()) refreshWeather(false);
      }, 20 * 60 * 1000);
    }catch(e5){}
    try{ tick(); }catch(e6){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb358Wx = {
        version: VERSION, T: T, t: t, state: function(){ return STATE; }, mode: function(){ return STATE.mode; },
        isOn: isOn, setOn: setOn, tick: tick, refreshWeather: refreshWeather, setMode: setMode,
        ensureBox: ensureBox, paintToggle: paintToggle, activeWanted: activeWanted, screenNow: screenNow, blockerOpen: blockerOpen,
        reducedMotion: reducedMotion, LS_ON: LS_ON, LS_CACHE: LS_CACHE, TTL: TTL, _start: start, _stop: stop
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
