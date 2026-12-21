/* =====================================================================
   v281 🛡️ 스캠 · 바가지 통합 판독기 — 🧳 준비 · 안전
     · 🧰 전체 여행 도구(앱 서랍) 의 🧳 준비·안전 폴더 맨 위 「🛡️ 스캠 · 바가지 판독기」 → #v281HubModal
     · 탭 3개 — 🧾 가격·영수증 바가지(#ripoffModal) | 🔗 사이트·QR 판독(v279InspectUrl) | 📍 주변 스캠 주의보(V279_SPOTS)
     · 판독 모달(#v279VerdictModal) · 비자 판독 바(#v279VisaBar) 에서 data-v281-go 로 관련 탭에 바로 이동
     tests/v281_scam_url_qr_and_location_alerts.py 가 이 블록을 그대로 실행해 검사한다.
   ===================================================================== */
(function(){
  'use strict';
  var V281_LANGS = ['ko','en','ja','zh','th','vi','es'];
  var TAB_IDS = { price:'Price', url:'Url', spot:'Spot' };
  var curTab = 'price';
  var lastResult = null;

  function v281Lang(){
    try{
      if(typeof v215UiLang === 'function'){ var l0 = v215UiLang(); if(V281_LANGS.indexOf(l0) >= 0) return l0; }
    }catch(e0){}
    try{
      var l = String(localStorage.getItem('ui_lang_v1') || 'ko');
      if(l === 'zh-TW' || l === 'zh-CN') l = 'zh';
      if(V281_LANGS.indexOf(l) >= 0) return l;
    }catch(e1){}
    return 'ko';
  }
  function v281Dict(){
    try{ if(window.jb215 && window.jb215.i18n) return window.jb215.i18n; }catch(e){}
    try{ if(typeof V215_I18N !== 'undefined' && V215_I18N) return V215_I18N; }catch(e2){}
    return null;
  }
  function v281T(k, vars){
    var I = v281Dict(); var row = I ? I[k] : null; var l = v281Lang();
    var s = row ? (row[l] || row.ko || row.en || '') : '';
    if(!s) s = String(k);
    if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
    return s;
  }
  function v281El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v281Esc(x){ return String(x == null ? '' : x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function v281Toast(m){
    try{ if(typeof v215Toast === 'function'){ v215Toast(m); return true; } }catch(e0){}
    try{ if(typeof toast === 'function'){ toast(m); return true; } }catch(e1){}
    try{ if(window.v234Toast){ return !!window.v234Toast(m); } }catch(e2){}
    return false;
  }
  function v279Api(){ try{ return window.jb279 || null; }catch(e){ return null; } }

  /* ---- 7개 국어 문구 칠하기 ---- */
  function v281PaintStatic(){
    var map = {
      v281HubTitle:'v281HubTitle', v281HubSub:'v281HubSub',
      v281TabPrice:'v281TabPrice', v281TabUrl:'v281TabUrl', v281TabSpot:'v281TabSpot',
      v281PriceLead:'v281PriceLead', v281OpenRipoffPrice:'v281PriceOpenPrice', v281OpenRipoffCheck:'v281PriceOpenCheck', v281PriceHint:'v281PriceHint',
      v281UrlLead:'v281UrlLead', v281UrlBtn:'v281UrlInspect', v281ClipBtn:'v281UrlClip', v281QrBtn:'v281UrlQr',
      v281UrlShareHint:'v281UrlShareHint', v281SpotLead:'v281SpotLead', v281SpotTitle:'v279ScamTitle', v281SpotMore:'v281SpotMore',
      v281UrlVisaLab:'v281UrlVisa', v281SpotBoardLab:'v281SpotBoard', v281VerdictNavLab:'v281HubTitle'
    };
    for(var id in map){ if(Object.prototype.hasOwnProperty.call(map, id)){ var e = v281El(id); if(e) e.textContent = v281T(map[id]); } }
    var ph = v281El('v281Url'); if(ph) ph.setAttribute('placeholder', v281T('v281UrlPh'));
    var cl = v281El('v281HubClose'); if(cl){ cl.setAttribute('aria-label', v281T('v281Close')); cl.title = v281T('v281Close'); }
    try{
      var nodes = document.querySelectorAll ? document.querySelectorAll('[data-v281-label]') : [];
      for(var i = 0; i < nodes.length; i++){
        var k = nodes[i].getAttribute('data-v281-label'); var nk = k ? v281T(k) : '';
        if(nk) nodes[i].textContent = nk;
      }
    }catch(e1){}
    return true;
  }

  /* ---- 탭 전환 ---- */
  function v281SetTab(tab){
    var t = String(tab || 'price');
    if(t === 'hub' || t === '') t = curTab || 'price';
    if(!TAB_IDS[t]) t = 'price';
    curTab = t;
    for(var k in TAB_IDS){
      if(!Object.prototype.hasOwnProperty.call(TAB_IDS, k)) continue;
      var tb = v281El('v281Tab' + TAB_IDS[k]), pn = v281El('v281Pane' + TAB_IDS[k]);
      var on = (k === t);
      if(tb){
        try{ if(tb.classList){ tb.classList.toggle('on', on); } else { tb.className = 'v281tab' + (on ? ' on' : ''); } }catch(e0){}
        tb.setAttribute('aria-selected', on ? 'true' : 'false');
      }
      if(pn) pn.hidden = !on;
    }
    if(t === 'spot') v281PaintSpot();
    return true;
  }
  function v281Open(tab, prefill){
    var m = v281El('v281HubModal'); if(!m) return false;
    if(prefill != null){ var inp0 = v281El('v281Url'); if(inp0) inp0.value = String(prefill); }
    v281PaintStatic();
    v281SetTab(tab || curTab || 'price');
    m.hidden = false;
    return true;
  }
  function v281Close(){
    var m = v281El('v281HubModal'); if(m) m.hidden = true;
    return true;
  }

  /* ---- 탭 2: 사이트 · QR 판독 ---- */
  function v281InspectFromInput(){
    var inp = v281El('v281Url'); var v = inp ? String(inp.value || '').trim() : '';
    if(!v){ v281Toast(v281T('v279NeedUrl')); return false; }
    var jb = v279Api(); if(!jb || typeof jb.inspectUrl !== 'function') return false;
    lastResult = jb.inspectUrl(v, v281Lang());
    var box = v281El('v281UrlResult');
    if(box) box.innerHTML = (typeof jb.resultCard === 'function') ? jb.resultCard(lastResult) : '';
    return true;
  }
  function v281InspectClipboard(){
    var use = function(t){
      var inp = v281El('v281Url'); if(inp && t != null && String(t).trim()) inp.value = String(t).trim();
      return v281InspectFromInput();
    };
    try{
      var AND_REF = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : ((typeof AND !== 'undefined') ? AND : null);
      if(AND_REF && typeof AND_REF.readClipboard === 'function'){
        var t0 = AND_REF.readClipboard(); if(t0 && String(t0).trim()) return use(t0);
      }
    }catch(eC){}
    try{
      if(typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.readText){
        navigator.clipboard.readText().then(use, function(){ v281InspectFromInput(); }); return true;
      }
    }catch(eW){}
    return v281InspectFromInput();
  }
  function v281QrOpen(){
    v281Close();
    try{ var b = v281El('v178CamBtn'); if(b && b.click){ b.click(); return true; } }catch(e0){}
    return false;
  }

  /* ---- 탭 1: 가격 · 영수증 바가지 (#ripoffModal 로 이동) ---- */
  function v281OpenRipoff(which){
    var w = (which === 'check') ? 'check' : 'price';
    v281Close();
    try{ if(window.jbRipoff && typeof window.jbRipoff.open === 'function') window.jbRipoff.open(); }catch(e0){}
    var tabbed = false;
    try{ if(typeof v186Tab === 'function'){ v186Tab(w); tabbed = true; } }catch(e1){}
    if(!tabbed){ try{ var b = v281El(w === 'check' ? 'ripoffTabCheck' : 'ripoffTabPrice'); if(b && b.click) b.click(); }catch(e2){} }
    return true;
  }

  /* ---- 탭 3: 주변 스캠 주의보 ---- */
  function v281Pick(row, l){ if(!row) return ''; if(typeof row === 'string') return row; return String(row[l] || row.en || row.ko || ''); }
  function v281PaintSpot(){
    var jb = v279Api(); if(!jb) return false;
    var l = v281Lang(); var spots = jb.spots || [];
    function byId(id){ for(var i = 0; i < spots.length; i++) if(spots[i].id === id) return spots[i]; return null; }
    var cityKey = jb.cityKey || 'jb279_scam_city_v1';
    var cur = 'auto'; try{ cur = String(localStorage.getItem(cityKey) || 'auto'); }catch(e0){}
    if(!byId(cur)) cur = 'auto';
    var sel = v281El('v281SpotCity');
    if(sel){
      var o = '<option value="auto">' + v281Esc(v281T('v279ScamAuto')) + '</option>';
      for(var i = 0; i < spots.length; i++){
        var sp = spots[i];
        o += '<option value="' + v281Esc(sp.id) + '"' + (cur === sp.id ? ' selected' : '') + '>' + v281Esc(v281Pick(sp.n, l)) + '</option>';
      }
      sel.innerHTML = o; sel.value = cur;
      try{ sel.setAttribute('aria-label', v281T('v279ScamPick')); }catch(eA){}
    }
    var body = v281El('v281SpotBody'); if(!body) return false;
    var f = null; try{ f = jb.findSpot(); }catch(eF){}
    if(!f){ body.innerHTML = '<p class="v279saNone">' + v281Esc(v281T('v279ScamNone')) + '</p>'; return true; }
    var s = f.spot, rep = {};
    try{ rep = jb.reportsLoad ? jb.reportsLoad() : {}; }catch(eR){}
    var u = Number(rep && rep[s.id]) || 0;
    var total = (typeof jb.reportCount === 'function') ? jb.reportCount(s, rep) : ((Number(s.base) || 0) + u);
    var srcLab = v281T('v279ScamCountrySrc');
    if(f.src === 'gps' || f.src === 'gps_far') srcLab = v281T('v279ScamNear') + (f.km != null ? ' · ' + f.km + 'km' : '');
    else if(f.src === 'place') srcLab = v281T('v279ScamPlaceSrc');
    else if(f.src === 'city') srcLab = v281T('v279ScamCitySrc');
    var h = '<div class="v279saCard">'
      + '<div class="v279saTop"><b class="v279saName">' + v281Esc(v281Pick(s.n, l)) + '</b><span class="v279saCount">' + v281Esc(v281T('v279ScamReports', { n:total })) + '</span></div>'
      + '<p class="v279saSrc">' + v281Esc(srcLab) + ' · ' + v281Esc(v281T('v279ScamBreak', { b:(Number(s.base) || 0), u:u })) + '</p>'
      + '<p class="v279saScam"><span class="v279saTag">⚠️</span> ' + v281Esc(v281Pick(s.scam, l)) + '</p>'
      + '<p class="v279saFix"><span class="v279saTag">' + v281Esc(v281T('v279ScamTip')) + '</span> ' + v281Esc(v281Pick(s.fix, l)) + '</p>'
      + '<button type="button" class="v279saBtn" id="v281SpotReportBtn" data-v281-report="' + v281Esc(s.id) + '">' + v281Esc(v281T('v279SosBtn')) + '</button>'
      + '</div>';
    body.innerHTML = h;
    return true;
  }
  function v281Report(spotId){
    var jb = v279Api(); if(!jb || typeof jb.reportScam !== 'function') return false;
    var ok = jb.reportScam(spotId || '');
    try{ v281PaintSpot(); }catch(e){}
    return !!ok;
  }

  /* ---- 관련 탭 · 도구로 이동 (판독 모달 · 비자 판독 바 · 통합 판독기 공용) ---- */
  function v281OpenBoard(){
    var opened = false;
    try{
      if(window.jb175 && typeof window.jb175.openAssistant === 'function') window.jb175.openAssistant();
    }catch(e0){}
    try{
      if(window.jb276 && typeof window.jb276.openCommunity === 'function'){
        opened = !!window.jb276.openCommunity('left');
        if(opened && typeof window.jb276.showPanel === 'function'){ try{ window.jb276.showPanel('board'); }catch(e2){} }
      }
    }catch(e1){}
    return opened;
  }
  function v281Go(go){
    var g = String(go || '');
    if(g === 'hub' || g.indexOf('hub:') === 0){
      var tab = g.indexOf('hub:') === 0 ? g.slice(4) : (curTab || 'price');
      var pre = '';
      if(tab === 'url'){
        try{ var c = (window.jb279 && typeof window.jb279.current === 'function') ? window.jb279.current() : null; if(c && c.result) pre = c.result.url || c.result.raw || ''; }catch(e0){}
      }
      try{ if(window.jb279 && typeof window.jb279.closeVerdict === 'function') window.jb279.closeVerdict(); }catch(e1){}
      return v281Open(tab, pre || null);
    }
    if(g === 'visa'){
      v281Close();
      try{ if(window.jb215 && typeof window.jb215.run === 'function') return !!window.jb215.run('visa'); }catch(e2){}
      return false;
    }
    if(g === 'board'){ v281Close(); return v281OpenBoard(); }
    return false;
  }

  /* ---- 7개 국어 다시 칠하기 (언어 변경 · 다른 블록의 applyLang 에서 호출) ---- */
  function v281ApplyLang(){
    try{ v281PaintStatic(); }catch(e0){}
    try{ if(curTab === 'spot') v281PaintSpot(); }catch(e1){}
    try{ var inp = v281El('v281Url'); if(inp && String(inp.value || '').trim()) v281InspectFromInput(); }catch(e2){}
    try{ if(window.jb279 && typeof window.jb279.applyLang === 'function') window.jb279.applyLang(); }catch(e3){}
    return true;
  }

  /* ---- 와이어 ---- */
  function v281Wire(){
    if(typeof document === 'undefined') return;
    function on(id, ev, fn){ var e = v281El(id); if(e && e.addEventListener) e.addEventListener(ev, fn); return e; }
    on('v281HubClose', 'click', function(){ v281Close(); });
    var hm = v281El('v281HubModal');
    if(hm && hm.addEventListener) hm.addEventListener('click', function(ev){ if(ev && ev.target === hm) v281Close(); });
    var tb = v281El('v281HubTabs');
    if(tb && tb.addEventListener) tb.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, t = '';
      while(n && d < 6){ try{ if(n.getAttribute){ t = String(n.getAttribute('data-v281-tab') || ''); if(t) break; } }catch(e){} n = n.parentNode; d++; }
      if(t) v281SetTab(t);
    });
    on('v281OpenRipoffPrice', 'click', function(){ v281OpenRipoff('price'); });
    on('v281OpenRipoffCheck', 'click', function(){ v281OpenRipoff('check'); });
    on('v281UrlBtn', 'click', function(){ v281InspectFromInput(); });
    on('v281ClipBtn', 'click', function(){ v281InspectClipboard(); });
    on('v281QrBtn', 'click', function(){ v281QrOpen(); });
    on('v281Url', 'keydown', function(ev){ if(ev && (ev.key === 'Enter' || ev.keyCode === 13)){ try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){} v281InspectFromInput(); } });
    var sbm = v281El('v281SpotBody');
    if(sbm && sbm.addEventListener) sbm.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 8){ try{ if(n.getAttribute){ var rid = n.getAttribute('data-v281-report'); if(rid){ v281Report(rid); return; } } }catch(e0){} n = n.parentNode; d++; }
    });
    var sc = v281El('v281SpotCity');
    if(sc && sc.addEventListener) sc.addEventListener('change', function(){
      var v = String(sc.value || 'auto'); var jb = v279Api(); var cityKey = (jb && jb.cityKey) || 'jb279_scam_city_v1';
      try{ if(v === 'auto') localStorage.removeItem(cityKey); else localStorage.setItem(cityKey, v); }catch(e0){}
      try{ v281PaintSpot(); }catch(e1){}
      try{ if(jb && typeof jb.paintAlert === 'function') jb.paintAlert(); }catch(e2){}
      try{ if(jb && typeof jb.sosPaint === 'function') jb.sosPaint(); }catch(e3){}
    });
    /* 허브 결과 카드의 공식 사이트 버튼(data-v215-act=url / v279Open) — 허브 안에서 직접 연다 */
    if(hm && hm.addEventListener) hm.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, act = '', val = '';
      while(n && d < 10){
        try{ if(n.getAttribute){ act = String(n.getAttribute('data-v215-act') || ''); val = String(n.getAttribute('data-v215-val') || ''); if(act) break; } }catch(e0){}
        n = n.parentNode; d++;
      }
      if(!act) return;
      if(act === 'url' || act === 'v279Open'){
        if(ev && ev.preventDefault) ev.preventDefault();
        if(act === 'url' && lastResult && lastResult.level === 'phishing') return;
        try{ if(window.jb215 && typeof window.jb215.openUrl === 'function') window.jb215.openUrl(val); }catch(e1){}
      }
    });
    /* data-v281-go — 판독 모달 · 비자 판독 바 · 허브 안의 이동 버튼 (문서 위임) */
    document.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, go = '';
      while(n && d < 12){
        try{ if(n.getAttribute){ go = String(n.getAttribute('data-v281-go') || ''); if(go) break; } }catch(e0){}
        n = n.parentNode; d++;
      }
      if(!go) return;
      if(ev && ev.preventDefault) ev.preventDefault();
      v281Go(go);
    });
  }
  v281Wire();
  try{ window.v281ApplyLang = v281ApplyLang; }catch(eW0){}
  try{ if(window.jb279 && window.v281ApplyLang){ window.v281ApplyLang(); } else { setTimeout(function(){ try{ if(window.v281ApplyLang) window.v281ApplyLang(); }catch(eW2){} }, 0); } }catch(eW1){}
  try{
    if(typeof window !== 'undefined'){
      window.jb281Open = function(tab){ return v281Open(tab || curTab || 'price'); };
      window.jb281 = {
        open:v281Open, close:v281Close, setTab:v281SetTab, currentTab:function(){ return curTab; },
        paintStatic:v281PaintStatic, inspect:v281InspectFromInput, inspectClipboard:v281InspectClipboard,
        qrOpen:v281QrOpen, openRipoff:v281OpenRipoff, paintSpot:v281PaintSpot, report:v281Report,
        go:v281Go, openBoard:v281OpenBoard, applyLang:v281ApplyLang, t:v281T, lang:v281Lang
      };
    }
  }catch(eJW281){}
})();

try{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("hub"); } }catch(e){}
