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

/* =====================================================================
   v305 🍽️ 비서 하단 5개 메뉴 좌우 슬라이딩 · 지출 통화 보호 · 총주문↔영수증↔지출 연동 ·
        음성 간편 입력 · 💸 바가지 판독기 리뉴얼(색 배지·빈 화면·구글 렌즈)
     · 1 메뉴주문 ↔ 2 총주문 ↔ 3 영수증 ↔ 4 지출 합산 ↔ 5 바가지 판독기 (양 끝 HARD STOP)
     · tests/v305_sliding_spend_ripoff_pretrip_v279.py 가 이 블록을 검사한다.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var V305_I18N = {
    stepMenu:{ko:'🍽️ 메뉴주문', en:'🍽️ Menu order', ja:'🍽️ メニュー注文', zh:'🍽️ 点餐', th:'🍽️ สั่งอาหาร', vi:'🍽️ Gọi món', es:'🍽️ Pedir menú'},
    stepTotal:{ko:'📋 총주문', en:'📋 All orders', ja:'📋 注文合計', zh:'📋 总订单', th:'📋 ยอดสั่งทั้งหมด', vi:'📋 Tổng đơn', es:'📋 Pedido total'},
    stepReceipt:{ko:'🧾 영수증', en:'🧾 Receipt', ja:'🧾 レシート', zh:'🧾 小票', th:'🧾 ใบเสร็จ', vi:'🧾 Hóa đơn', es:'🧾 Recibo'},
    stepSpend:{ko:'🧾 지출 합산', en:'🧾 Spending', ja:'🧾 支出合計', zh:'🧾 支出合计', th:'🧾 สรุปรายจ่าย', vi:'🧾 Tổng chi', es:'🧾 Gastos'},
    stepRipoff:{ko:'💸 바가지 판독기', en:'💸 Rip-off checker', ja:'💸 ぼったくり判定', zh:'💸 宰客检测', th:'💸 ตรวจราคาโดนโก่ง', vi:'💸 Kiểm tra giá hớ', es:'💸 Detector de abusos'},
    curWarn:{ko:'⚠️ 통화 확인', en:'⚠️ Check currency', ja:'⚠️ 通貨確認', zh:'⚠️ 核对货币', th:'⚠️ ตรวจสกุลเงิน', vi:'⚠️ Kiểm tra tiền tệ', es:'⚠️ Revisar moneda'},
    toKrw:{ko:'KRW로 바꾸기', en:'Change to KRW', ja:'KRWに変更', zh:'改为KRW', th:'เปลี่ยนเป็น KRW', vi:'Đổi sang KRW', es:'Cambiar a KRW'},
    curEdit:{ko:'통화·금액 수정', en:'Edit currency & amount', ja:'通貨・金額を修正', zh:'修改货币·金额', th:'แก้สกุลเงิน·จำนวนเงิน', vi:'Sửa tiền tệ·số tiền', es:'Editar moneda e importe'},
    save:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar'},
    cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar'},
    saved:{ko:'저장되었습니다', en:'Saved', ja:'保存しました', zh:'已保存', th:'บันทึกแล้ว', vi:'Đã lưu', es:'Guardado'},
    fixedKrw:{ko:'KRW로 바꿨어요', en:'Changed to KRW', ja:'KRWに変更しました', zh:'已改为KRW', th:'เปลี่ยนเป็น KRW แล้ว', vi:'Đã đổi sang KRW', es:'Cambiado a KRW'},
    addToSpend:{ko:'+ 지출 합산에 넣기', en:'+ Add to spending', ja:'+ 支出合計に入れる', zh:'+ 加入支出合计', th:'+ เพิ่มในสรุปรายจ่าย', vi:'+ Thêm vào tổng chi', es:'+ Añadir a gastos'},
    addedSpend:{ko:'🧾 지출 합산에 넣었어요', en:'🧾 Added to spending', ja:'🧾 支出合計に入れました', zh:'🧾 已加入支出合计', th:'🧾 เพิ่มในสรุปรายจ่ายแล้ว', vi:'🧾 Đã thêm vào tổng chi', es:'🧾 Añadido a gastos'},
    alreadySpend:{ko:'이미 지출 합산에 들어 있어요', en:'Already in spending', ja:'すでに支出合計にあります', zh:'已在支出合计中', th:'อยู่ในสรุปรายจ่ายแล้ว', vi:'Đã có trong tổng chi', es:'Ya está en gastos'},
    noOrder:{ko:'넣을 주문이 없어요', en:'No order to add', ja:'入れる注文がありません', zh:'没有可加入的订单', th:'ไม่มีคำสั่งซื้อที่จะเพิ่ม', vi:'Không có đơn để thêm', es:'No hay pedido para añadir'},
    replacePrompt:{ko:'기존 총주문 기록을 영수증 확정 금액으로 교체할까요?\n\n확인 = 교체 · 취소 = 둘 다 유지', en:'Replace the existing total-order record with the receipt final amount?\n\nOK = replace · Cancel = keep both', ja:'既存の注文合計をレシート確定金額に置き換えますか？\n\nOK = 置換 · キャンセル = 両方残す', zh:'要用小票确认金额替换原总订单记录吗？\n\n确定 = 替换 · 取消 = 两者都保留', th:'แทนที่ยอดสั่งเดิมด้วยยอดสุดท้ายจากใบเสร็จหรือไม่?\n\nตกลง = แทนที่ · ยกเลิก = เก็บทั้งสอง', vi:'Thay bản ghi tổng đơn bằng số tiền cuối trên hóa đơn?\n\nOK = thay thế · Hủy = giữ cả hai', es:'¿Sustituir el registro de pedido total por el importe final del recibo?\n\nAceptar = sustituir · Cancelar = mantener ambos'},
    replacedToast:{ko:'🔄 총주문 기록을 영수증 금액으로 교체했어요', en:'🔄 Replaced the total-order record with the receipt amount', ja:'🔄 注文合計をレシート金額に置き換えました', zh:'🔄 已用收据金额替换总订单记录', th:'🔄 แทนที่ยอดสั่งด้วยยอดจากใบเสร็จแล้ว', vi:'🔄 Đã thay bản ghi tổng đơn bằng số tiền hóa đơn', es:'🔄 Registro de pedido total sustituido por el importe del recibo'},
    manualBtn:{ko:'+ 직접 입력', en:'+ Manual entry', ja:'+ 手入力', zh:'+ 手动输入', th:'+ กรอกเอง', vi:'+ Nhập tay', es:'+ Entrada manual'},
    manualTitlePh:{ko:'이름 (예: 택시비)', en:'Title (e.g. taxi)', ja:'名前（例: タクシー）', zh:'名称（例：出租车）', th:'ชื่อ (เช่น แท็กซี่)', vi:'Tên (vd: taxi)', es:'Nombre (ej. taxi)'},
    manualAmtPh:{ko:'금액', en:'Amount', ja:'金額', zh:'金额', th:'จำนวนเงิน', vi:'Số tiền', es:'Importe'},
    manualVoice:{ko:'🎙️ 음성 간편 입력', en:'🎙️ Quick voice entry', ja:'🎙️ 音声で簡単入力', zh:'🎙️ 语音快速输入', th:'🎙️ พูดกรอกด่วน', vi:'🎙️ Nhập nhanh bằng giọng nói', es:'🎙️ Entrada rápida por voz'},
    voiceListening:{ko:'🎤 듣고 있어요… 말해 주세요', en:'🎤 Listening… speak now', ja:'🎤 聞いています…話してください', zh:'🎤 正在听…请说', th:'🎤 กำลังฟัง…พูดได้เลย', vi:'🎤 Đang nghe… hãy nói', es:'🎤 Escuchando… habla ahora'},
    voiceHeard:{ko:'🎤 들은 말: {t}', en:'🎤 Heard: {t}', ja:'🎤 聞いた言葉: {t}', zh:'🎤 听到的话：{t}', th:'🎤 ได้ยิน: {t}', vi:'🎤 Nghe được: {t}', es:'🎤 Escuchado: {t}'},
    voiceHint:{ko:'예: “택시비 200바트” · “편의점 4500원”', en:'e.g. “taxi 200 baht” · “convenience store 4500 won”', ja:'例: 「タクシー 200バーツ」「コンビニ 4500ウォン」', zh:'例：“出租车 200铢” “便利店 4500韩元”', th:'เช่น “แท็กซี่ 200 บาท” · “ร้านสะดวกซื้อ 4500 วอน”', vi:'vd: “taxi 200 baht” · “cửa hàng tiện lợi 4500 won”', es:'ej. “taxi 200 baht” · “tienda 4500 won”'},
    voiceFail:{ko:'음성으로 듣지 못했어요 · 직접 입력해 주세요', en:'Could not hear the voice input · please type it', ja:'音声を聞き取れませんでした · 直接入力してください', zh:'没能听到语音 · 请手动输入', th:'ฟังเสียงไม่ได้ · กรุณาพิมพ์เอง', vi:'Không nghe được giọng nói · hãy nhập tay', es:'No se oyó la voz · escríbelo a mano'},
    manualSaved:{ko:'✏️ 직접 입력을 저장했어요', en:'✏️ Manual entry saved', ja:'✏️ 手入力を保存しました', zh:'✏️ 已保存手动输入', th:'✏️ บันทึกการกรอกเองแล้ว', vi:'✏️ Đã lưu mục nhập tay', es:'✏️ Entrada manual guardada'},
    manualNeed:{ko:'이름과 금액을 적어 주세요', en:'Please enter a title and amount', ja:'名前と金額を入力してください', zh:'请填写名称和金额', th:'กรุณากรอกชื่อและจำนวนเงิน', vi:'Hãy nhập tên và số tiền', es:'Escribe un nombre y un importe'},
    manualCur:{ko:'통화', en:'Currency', ja:'通貨', zh:'货币', th:'สกุลเงิน', vi:'Tiền tệ', es:'Moneda'},
    fromManual:{ko:'✏️ 직접 입력', en:'✏️ Manual', ja:'✏️ 手入力', zh:'✏️ 手动输入', th:'✏️ กรอกเอง', vi:'✏️ Nhập tay', es:'✏️ Manual'},
    fromTotal:{ko:'📋 총주문', en:'📋 All orders', ja:'📋 注文合計', zh:'📋 总订单', th:'📋 ยอดสั่งทั้งหมด', vi:'📋 Tổng đơn', es:'📋 Pedido total'},
    lensBtn:{ko:'🔎 구글 렌즈로 같은 제품 찾기', en:'🔎 Find the same item with Google Lens', ja:'🔎 Google レンズで同じ商品を探す', zh:'🔎 用谷歌镜头找同款商品', th:'🔎 ค้นหาสินค้าเดียวกันด้วย Google Lens', vi:'🔎 Tìm sản phẩm giống bằng Google Lens', es:'🔎 Buscar el mismo producto con Google Lens'},
    lensNeed:{ko:'📷 먼저 물건·가격표 사진을 찍거나 골라 주세요', en:'📷 Take or pick a photo of the item or price tag first', ja:'📷 先に商品・値札の写真を撮るか選んでください', zh:'📷 请先拍下或选择商品·价签照片', th:'📷 ถ่ายหรือเลือกภาพสินค้า/ป้ายราคาก่อน', vi:'📷 Hãy chụp hoặc chọn ảnh món đồ/bảng giá trước', es:'📷 Primero haz o elige una foto del producto o etiqueta'},
    guideTitle:{ko:'💸 가격 판정 안내', en:'💸 How the verdict works', ja:'💸 価格判定の目安', zh:'💸 价格判断说明', th:'💸 คำอธิบายผลตัดสินราคา', vi:'💸 Cách đọc kết quả giá', es:'💸 Cómo leer el veredicto'},
    guideOk:{ko:'🟢 적정가 — 현지 보통 가격이에요', en:'🟢 Fair price — the normal local price', ja:'🟢 適正価格 — 現地の普通の値段', zh:'🟢 合理价 — 当地正常价格', th:'🟢 ราคาเหมาะสม — ราคาปกติของท้องถิ่น', vi:'🟢 Giá hợp lý — giá bình thường tại địa phương', es:'🟢 Precio justo — el precio normal local'},
    guideHigh:{ko:'🟡 약간 비쌈 — 조금 더 비싸요', en:'🟡 A bit high — a little above the usual', ja:'🟡 やや高い — 相場より少し高い', zh:'🟡 略贵 — 比通常稍贵', th:'🟡 แพงไปหน่อย — สูงกว่าปกติเล็กน้อย', vi:'🟡 Hơi cao — cao hơn giá thường một chút', es:'🟡 Algo caro — un poco por encima de lo habitual'},
    guideRip:{ko:'🔴 바가지 주의 — 관광객 가격이에요', en:'🔴 Rip-off warning — tourist price', ja:'🔴 ぼったくり注意 — 観光客価格', zh:'🔴 宰客警告 — 游客价', th:'🔴 ระวังโดนโก่ง — ราคาสำหรับนักท่องเที่ยว', vi:'🔴 Cảnh báo giá hớ — giá dành cho khách du lịch', es:'🔴 Cuidado, abuso — precio para turistas'},
    exLab:{ko:'👆 눌러서 바로 판정해 보기', en:'👆 Tap to try a verdict right away', ja:'👆 押してすぐ判定してみる', zh:'👆 点一下立即试试判断', th:'👆 แตะเพื่อลองตัดสินทันที', vi:'👆 Nhấn để thử phán giá ngay', es:'👆 Toca para probar un veredicto al instante'},
    ex1:{ko:'망고 120밧', en:'Mango 120 baht', ja:'マンゴー 120バーツ', zh:'芒果 120铢', th:'มะม่วง 120 บาท', vi:'Xoài 120 baht', es:'Mango 120 baht'},
    ex2:{ko:'툭툭 10분 300밧', en:'Tuk-tuk 10 min 300 baht', ja:'トゥクトゥク 10分 300バーツ', zh:'嘟嘟车 10分钟 300铢', th:'ตุ๊กตุ๊ก 10 นาที 300 บาท', vi:'Tuk-tuk 10 phút 300 baht', es:'Tuk-tuk 10 min 300 baht'},
    ex3:{ko:'마사지 1시간 500밧', en:'Massage 1 hour 500 baht', ja:'マッサージ1時間 500バーツ', zh:'按摩1小时 500铢', th:'นวด 1 ชั่วโมง 500 บาท', vi:'Massage 1 giờ 500 baht', es:'Masaje 1 hora 500 baht'},
    ex4:{ko:'코끼리 바지 250밧', en:'Elephant pants 250 baht', ja:'象パンツ 250バーツ', zh:'大象裤 250铢', th:'กางเกงช้าง 250 บาท', vi:'Quần voi 250 baht', es:'Pantalón de elefante 250 baht'},
    sampLab:{ko:'미리 보기', en:'Preview', ja:'プレビュー', zh:'预览', th:'ตัวอย่าง', vi:'Xem trước', es:'Vista previa'},
    sampVerdict:{ko:'🟡 약간 비쌈', en:'🟡 A bit high', ja:'🟡 やや高い', zh:'🟡 略贵', th:'🟡 แพงไปหน่อย', vi:'🟡 Hơi cao', es:'🟡 Algo caro'},
    sampBody:{ko:'보통 60~100밧 · 흥정하거나 다른 곳을 보세요', en:'Usually 60–100 baht · bargain or try elsewhere', ja:'相場 60〜100バーツ · 交渉するか別の店へ', zh:'通常 60~100铢 · 请讲价或换一家', th:'ปกติ 60–100 บาท · ต่อราคาหรือลองที่อื่น', vi:'Thường 60–100 baht · hãy mặc cả hoặc qua chỗ khác', es:'Habitual 60–100 baht · regatea o prueba otro sitio'},
    okBadge:{ko:'🟢 적정가', en:'🟢 Fair price', ja:'🟢 適正価格', zh:'🟢 合理价', th:'🟢 ราคาเหมาะสม', vi:'🟢 Giá hợp lý', es:'🟢 Precio justo'},
    highBadge:{ko:'🟡 약간 비쌈', en:'🟡 A bit high', ja:'🟡 やや高い', zh:'🟡 略贵', th:'🟡 แพงไปหน่อย', vi:'🟡 Hơi cao', es:'🟡 Algo caro'},
    ripBadge:{ko:'🔴 바가지 주의', en:'🔴 Rip-off warning', ja:'🔴 ぼったくり注意', zh:'🔴 宰客警告', th:'🔴 ระวังโดนโก่ง', vi:'🔴 Cảnh báo giá hớ', es:'🔴 Cuidado, abuso'},
    usual:{ko:'보통', en:'Usual', ja:'相場', zh:'通常', th:'ปกติ', vi:'Bình thường', es:'Habitual'}
  };
  function v305Lang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function v305T(k, vars){
    var row = V305_I18N[k] || {}, l = v305Lang(), s = row[l];
    if(s == null || s === '') s = row.ko;
    if(s == null) s = String(k);
    if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
    return s;
  }
  function v305Esc(x){ return String(x == null ? '' : x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function v305Toast(m){
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return true; } }catch(e0){}
    try{ if(typeof toast === 'function'){ toast(m); return true; } }catch(e1){}
    return false;
  }
  function v305Num(v){
    var n = Number(String(v == null ? '' : v).replace(/[^0-9.\-]/g, ''));
    return (isFinite(n) && n > 0) ? n : 0;
  }
  function v305El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v305HomeCur(){
    try{ if(window.jbFx && typeof window.jbFx.home === 'function') return String(window.jbFx.home() || 'KRW').toUpperCase(); }catch(e){}
    return 'KRW';
  }
  function v305LocalCur(){
    try{ if(window.jbFx && typeof window.jbFx.local === 'function') return String(window.jbFx.local() || '').toUpperCase(); }catch(e){}
    return '';
  }
  function v305Money(a, cur){
    try{ if(window.JB136 && typeof window.JB136.fxAmtLabel === 'function') return window.JB136.fxAmtLabel(v305Num(a), String(cur || '').toUpperCase()); }catch(e){}
    return String(cur || '') + ' ' + Math.round(v305Num(a));
  }

  /* ---- ① 5개 화면 좌우 슬라이딩 ---- */
  var V305_SCREENS = [
    { id:'menuFullModal', head:'menuFullHead', k:'stepMenu',
      open:function(){ try{ if(window.jb197Menu && typeof window.jb197Menu.open === 'function') window.jb197Menu.open(); }catch(e){} },
      close:function(){ try{ if(window.jb197Menu && typeof window.jb197Menu.close === 'function') window.jb197Menu.close(); }catch(e){} } },
    { id:'totalOrderModal', head:'v205TotalHead', k:'stepTotal',
      open:function(){ try{ if(typeof window.v205TotalOpen === 'function') window.v205TotalOpen(); }catch(e){} },
      close:function(){ try{ if(typeof window.v205TotalClose === 'function') window.v205TotalClose(); }catch(e){} } },
    { id:'receiptModal', head:'v205RcpHead', k:'stepReceipt',
      open:function(){ try{ if(typeof window.v205ReceiptOpen === 'function') window.v205ReceiptOpen(); }catch(e){} },
      close:function(){ try{ if(typeof window.v205ReceiptClose === 'function') window.v205ReceiptClose(); }catch(e){} } },
    { id:'ledgerModal', head:'jbLedgerHead', k:'stepSpend',
      open:function(){ try{ if(window.jbTripLedger && typeof window.jbTripLedger.open === 'function') window.jbTripLedger.open(); }catch(e){} },
      close:function(){ try{ if(window.jbTripLedger && typeof window.jbTripLedger.close === 'function') window.jbTripLedger.close(); }catch(e){} } },
    { id:'ripoffModal', head:'ripoffHead', k:'stepRipoff',
      open:function(){ try{ if(window.jbRipoff && typeof window.jbRipoff.open === 'function') window.jbRipoff.open(); }catch(e){} },
      close:function(){ try{ if(window.jbRipoff && typeof window.jbRipoff.close === 'function') window.jbRipoff.close(); }catch(e){} } }
  ];
  var V305_N = V305_SCREENS.length;
  function v305StepOf(id){
    for(var i = 0; i < V305_N; i++){ if(V305_SCREENS[i].id === id) return i; }
    return -1;
  }
  function v305OpenIndex(){
    for(var i = 0; i < V305_N; i++){
      var el = v305El(V305_SCREENS[i].id);
      if(el && !el.hidden) return i;
    }
    return -1;
  }
  function v305PaintSteps(active){
    if(active == null || active < 0) active = v305OpenIndex();
    for(var i = 0; i < V305_N; i++){
      var box = v305El('v305Steps-' + V305_SCREENS[i].id);
      if(!box) continue;
      var dots = box.querySelectorAll ? box.querySelectorAll('.v305dot') : [];
      for(var j = 0; j < dots.length; j++){
        var on = (j === active);
        try{ dots[j].className = 'v305dot' + (on ? ' on' : ''); dots[j].setAttribute('aria-current', on ? 'step' : 'false'); }catch(e0){}
      }
      var lab = box.querySelector ? box.querySelector('.v305stepnum') : null;
      if(lab && active >= 0) lab.textContent = (active + 1) + '/' + V305_N + ' · ' + v305T(V305_SCREENS[active].k);
    }
    return active;
  }
  function v305Anim(el, cls){
    if(!el || !el.classList) return;
    try{
      el.classList.remove('v305inL','v305inR','v305bR','v305bL');
      void el.offsetWidth;
      el.classList.add(cls);
      setTimeout(function(){ try{ el.classList.remove(cls); }catch(e){} }, 340);
    }catch(e){}
  }
  function v305Bounce(idx, dir){
    var s = V305_SCREENS[idx]; if(!s) return false;
    v305Anim(v305El(s.id), dir === 'L' ? 'v305bL' : 'v305bR');
    return true;
  }
  function v305Activate(idx, dir){
    idx = parseInt(idx, 10);
    if(!(idx >= 0) || idx >= V305_N) return false;
    for(var i = 0; i < V305_N; i++){
      if(i === idx) continue;
      var el = v305El(V305_SCREENS[i].id);
      if(el && !el.hidden){
        try{ V305_SCREENS[i].close(); }catch(e0){}
        try{ if(!el.hidden) el.hidden = true; }catch(e1){}
      }
    }
    var t = V305_SCREENS[idx], tel = v305El(t.id);
    if(!tel){ try{ t.open(); }catch(e2){} tel = v305El(t.id); }
    if(tel && tel.hidden){ try{ t.open(); }catch(e3){} }
    if(tel){
      try{ tel.setAttribute('data-v305-step', String(idx + 1)); }catch(e4){}
      v305Anim(tel, dir === 'R' ? 'v305inR' : 'v305inL');
    }
    v305PaintSteps(idx);
    try{ if(idx === 3) v305InjectManual(); }catch(e5){}
    try{ if(idx === 1) v305InjectTotal(); }catch(e6){}
    return true;
  }
  function v305SlideFrom(idx, dx){
    if(!(idx >= 0)) return '';
    if(idx === 0){
      var st = v305El('v209Stage');
      if(st && !st.hidden) return '';          // 메뉴 전체화면 페이지 넘김은 기존 동작 유지
    }
    if(dx < 0 && idx >= V305_N - 1){ v305Bounce(idx, 'L'); return 'block'; }   // HARD BOUNDARY STOP at 5
    if(dx > 0 && idx <= 0){ v305Bounce(idx, 'R'); return 'block'; }             // HARD BOUNDARY STOP at 1
    var next = dx < 0 ? idx + 1 : idx - 1;
    v305Activate(next, dx < 0 ? 'L' : 'R');
    return 'handled';
  }
  function v305SlideGate(id, dx){
    var idx = v305StepOf(String(id || ''));
    if(idx < 0) return '';
    return v305SlideFrom(idx, Number(dx) || 0);
  }
  function v305SlideTo(idx, dir){ return v305Activate(idx, dir || 'L'); }
  function v305MenuGuard(){ return true; }
  function v305InScreen(node){
    var n = node, d = 0;
    while(n && d < 24){
      try{
        var tag = String(n.nodeName || '').toUpperCase();
        if(tag === 'BODY' || tag === 'HTML') return false;
        if(n.id && v305StepOf(String(n.id)) >= 0) return true;
      }catch(e){}
      n = n.parentNode; d++;
    }
    return false;
  }
  function v305SwipeIgnore(node){ return v305InScreen(node); }
  function v305StartIgnored(node){
    var n = node, d = 0;
    while(n && d < 18){
      try{
        var tag = String(n.nodeName || '').toUpperCase();
        if(tag === 'BODY' || tag === 'HTML') return false;
        if(tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'BUTTON' || tag === 'A' || tag === 'OPTION') return true;
        if(n.isContentEditable) return true;
        var role = (n.getAttribute && String(n.getAttribute('role') || '')) || '';
        if(role === 'slider' || role === 'tablist') return true;
        var id = String(n.id || '');
        if(id === 'v209Stage' || id === 'v209StageSlide' || id === 'menuFullList' || id === 'v205MenuPages') return true;
        var cs = (typeof window !== 'undefined' && window.getComputedStyle) ? window.getComputedStyle(n) : null;
        if(cs){
          var ox = String(cs.overflowX || cs.overflow || '');
          if(ox.indexOf('auto') >= 0 || ox.indexOf('scroll') >= 0){
            var scW = Number(n.scrollWidth) || 0, clW = Number(n.clientWidth) || 0;
            var scH = Number(n.scrollHeight) || 0, clH = Number(n.clientHeight) || 0;
            var vScroll = (scH > clH + 4) && (String(cs.overflowY || '').indexOf('auto') >= 0 || String(cs.overflowY || '').indexOf('scroll') >= 0);
            if(scW > clW + 4 && !vScroll) return true;
          }
        }
      }catch(e){}
      n = n.parentNode; d++;
    }
    return false;
  }
  function v305WireSwipe(el, idx){
    if(!el || !el.addEventListener || el.__v305sw) return false;
    el.__v305sw = true;
    var sx = 0, sy = 0, st = false;
    el.addEventListener('touchstart', function(e){
      if(!e || !e.touches || e.touches.length !== 1){ st = false; return; }
      if(v305StartIgnored(e.target)){ st = false; return; }
      var t = e.touches[0]; sx = Number(t.clientX) || 0; sy = Number(t.clientY) || 0; st = true;
    }, false);
    el.addEventListener('touchmove', function(e){
      if(!st) return;
      if(e && e.touches && e.touches.length >= 2){ st = false; return; }
      var t = e && e.touches && e.touches[0]; if(!t) return;
      var dx = (Number(t.clientX) || 0) - sx, dy = (Number(t.clientY) || 0) - sy;
      if(Math.abs(dx) >= 24 && Math.abs(dx) > Math.abs(dy) * 1.2){
        try{ if(e.stopPropagation) e.stopPropagation(); }catch(e0){}
      }
    }, false);
    el.addEventListener('touchend', function(e){
      if(!st) return; st = false;
      var t = e && e.changedTouches && e.changedTouches[0]; if(!t) return;
      var dx = (Number(t.clientX) || 0) - sx, dy = (Number(t.clientY) || 0) - sy;
      if(Math.abs(dx) < 56 || Math.abs(dx) <= Math.abs(dy) * 1.4) return;
      try{ if(e.stopPropagation) e.stopPropagation(); }catch(e0){}
      v305SlideFrom(idx, dx);
    }, false);
    el.addEventListener('touchcancel', function(){ st = false; }, false);
    return true;
  }
  function v305BuildSteps(){
    for(var i = 0; i < V305_N; i++){
      var s = V305_SCREENS[i], m = v305El(s.id); if(!m) continue;
      if(v305El('v305Steps-' + s.id)) continue;
      var d = document.createElement('div');
      d.className = 'v305steps'; d.id = 'v305Steps-' + s.id;
      d.setAttribute('role', 'navigation'); d.setAttribute('aria-label', (i + 1) + '/' + V305_N);
      var dots = document.createElement('div'); dots.className = 'v305dots';
      for(var j = 0; j < V305_N; j++){
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'v305dot' + (j === i ? ' on' : '');
        b.setAttribute('data-v305-goto', String(j));
        b.setAttribute('aria-label', (j + 1) + '/' + V305_N + ' ' + v305T(V305_SCREENS[j].k));
        dots.appendChild(b);
      }
      var lab = document.createElement('span'); lab.className = 'v305stepnum';
      lab.textContent = (i + 1) + '/' + V305_N + ' · ' + v305T(s.k);
      d.appendChild(dots); d.appendChild(lab);
      var head = v305El(s.head);
      if(head && head.parentNode === m) m.insertBefore(d, head.nextSibling);
      else m.insertBefore(d, m.firstChild);
      try{ m.setAttribute('data-v305-step', String(i + 1)); }catch(e0){}
      v305WireSwipe(m, i);
    }
    return true;
  }
  function v305OnGoto(ev){
    var n = ev && ev.target, d = 0;
    while(n && d < 8){
      try{
        if(n.getAttribute){
          var g = n.getAttribute('data-v305-goto');
          if(g != null && g !== ''){ if(ev.preventDefault) ev.preventDefault(); v305Activate(parseInt(g, 10), 'L'); return true; }
        }
      }catch(e){}
      n = n.parentNode; d++;
    }
    return false;
  }

  /* ---- ② 통화 보호 — 경고 배지 · KRW로 바꾸기 · 통화/금액 인라인 수정 ---- */
  function v305CurWarn(e){
    if(!e) return false;
    var cur = String(e.cur || '').toUpperCase(), a = v305Num(e.amount);
    if(!(a > 0) || !cur) return false;
    var hc = v305HomeCur();
    if(cur === hc) return false;
    var hv = v305Num(e.home);
    if(!(hv > 0)){
      try{ if(window.jbTripLedger && typeof window.jbTripLedger.home === 'function') hv = v305Num(window.jbTripLedger.home(a, cur)); }catch(e0){}
    }
    if(!(hv > 0)) hv = v305Num(v305Convert(a, cur, hc));
    if(!(hv > 0)) return false;
    if(hv > 3000000) return true;                        // 300만 원 초과 외화 지출 → 오인식 의심
    if(a >= 5000 && hv >= a * 30) return true;           // 원/엔/동 같은 큰 숫자를 외화로 잘못 태그 (30배 이상)
    return false;
  }
  function v305Convert(a, from, to){
    try{
      if(window.JB136 && typeof window.JB136.fxConvert === 'function'){
        var rates = (window.jbFx && typeof window.jbFx.rates === 'function') ? window.jbFx.rates() : window.JB136.FX_FALLBACK;
        var man = (window.jbFx && typeof window.jbFx.manual === 'function') ? window.jbFx.manual() : null;
        var cv = window.JB136.fxConvert(a, from, to, rates, man);
        if(cv && cv.amount > 0) return cv.amount;
      }
    }catch(e){}
    return 0;
  }
  function v305LedgerList(){ try{ return (window.jbTripLedger && typeof window.jbTripLedger.load === 'function') ? (window.jbTripLedger.load() || []) : []; }catch(e){ return []; } }
  function v305LedgerSave(list){ try{ return window.jbTripLedger && typeof window.jbTripLedger.save === 'function' ? !!window.jbTripLedger.save(list || []) : false; }catch(e){ return false; } }
  function v305LedgerPaint(){ try{ if(window.jbTripLedger && typeof window.jbTripLedger.paint === 'function') window.jbTripLedger.paint(); }catch(e){} }
  function v305FindEntry(id){
    var list = v305LedgerList();
    for(var i = 0; i < list.length; i++){ if(String((list[i] && list[i].id) || '') === String(id)) return { list:list, idx:i, e:list[i] }; }
    return null;
  }
  function v305FixKrw(id){
    var f = v305FindEntry(id);
    if(!f) return false;
    var e = f.e, a = v305Num(e.amount);
    if(!(a > 0)) return false;
    e.cur = 'KRW'; e.home = a; e.homeCur = 'KRW';
    if(!v305LedgerSave(f.list)) return false;
    v305LedgerPaint();
    v305Toast(v305T('fixedKrw'));
    return true;
  }
  function v305SaveEdit(id, cur, amount){
    var f = v305FindEntry(id);
    if(!f) return false;
    var e = f.e, a = v305Num(amount);
    if(!(a > 0)) return false;
    cur = String(cur || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 3);
    if(!cur) return false;
    var hc = v305HomeCur();
    e.cur = cur; e.amount = a;
    e.home = (cur === hc) ? a : v305Num(v305Convert(a, cur, hc));
    e.homeCur = hc;
    if(!v305LedgerSave(f.list)) return false;
    v305LedgerPaint();
    v305Toast(v305T('saved'));
    return true;
  }
  function v305LedgerRow(row, am, e){
    if(!row || !am || !e) return false;
    var id = String(e.id || '');
    if(!id) return false;
    try{ row.setAttribute('data-v305-id', id); }catch(e0){}
    var doc = document;
    var ed = doc.createElement('button');
    ed.type = 'button'; ed.className = 'jbledgerdel v305edit';
    ed.textContent = '✏️'; ed.title = v305T('curEdit'); ed.setAttribute('aria-label', v305T('curEdit'));
    ed.setAttribute('data-v305-edit', id);
    var del = row.querySelector ? row.querySelector('.jbledgerdel') : null;
    if(del && del.parentNode === row) row.insertBefore(ed, del); else row.appendChild(ed);
    if(v305CurWarn(e)){
      var wb = doc.createElement('div'); wb.className = 'v305warnrow';
      var w1 = doc.createElement('span'); w1.className = 'v305warn'; w1.textContent = v305T('curWarn');
      var w2 = doc.createElement('button'); w2.type = 'button'; w2.className = 'v305fixkrw';
      w2.textContent = v305T('toKrw'); w2.setAttribute('data-v305-fixkrw', id);
      wb.appendChild(w1); wb.appendChild(w2); am.appendChild(wb);
    }
    return true;
  }
  var V305_CURS = ['KRW','THB','JPY','USD','VND','CNY','EUR','GBP','TWD','SGD','PHP','MYR','IDR','AUD','HKD'];
  function v305EditOpen(id, row){
    var doc = document;
    var old = doc.getElementById('v305EditBox');
    if(old && old.parentNode) old.parentNode.removeChild(old);
    var f = v305FindEntry(id); if(!f) return false;
    var e = f.e;
    var box = doc.createElement('div'); box.id = 'v305EditBox'; box.className = 'v305editbox';
    box.setAttribute('data-v305-id', id);
    var sel = doc.createElement('select'); sel.className = 'v305edcur'; sel.setAttribute('aria-label', v305T('manualCur'));
    var cur = String(e.cur || '').toUpperCase();
    var list = V305_CURS.slice(0);
    if(cur && list.indexOf(cur) < 0) list.unshift(cur);
    for(var i = 0; i < list.length; i++){
      var o = doc.createElement('option'); o.value = list[i]; o.textContent = list[i];
      if(list[i] === cur) o.selected = true;
      sel.appendChild(o);
    }
    var inp = doc.createElement('input'); inp.type = 'number'; inp.className = 'v305edamt';
    inp.setAttribute('inputmode', 'decimal'); inp.step = 'any'; inp.value = String(v305Num(e.amount) || '');
    inp.setAttribute('aria-label', v305T('manualAmtPh'));
    var sv = doc.createElement('button'); sv.type = 'button'; sv.className = 'v305edsave'; sv.textContent = v305T('save');
    sv.setAttribute('data-v305-saveedit', id);
    var cc = doc.createElement('button'); cc.type = 'button'; cc.className = 'v305edcancel'; cc.textContent = v305T('cancel');
    box.appendChild(sel); box.appendChild(inp); box.appendChild(sv); box.appendChild(cc);
    var target = row && row.parentNode ? row : null;
    if(target && target.nextSibling) target.parentNode.insertBefore(box, target.nextSibling);
    else if(target) target.parentNode.appendChild(box);
    else (doc.getElementById('jbLedgerScroll') || doc.body).appendChild(box);
    inp.value = String(v305Num(e.amount) || '');
    return true;
  }

  /* ---- ③ 총주문 → 지출 합산 · 음성 간편 입력 · 영수증 교체 확인 ---- */
  function v305InjectTotal(){
    var bar = v305El('v205TotalBar');
    if(!bar || v305El('v305TotalToSpend')) return false;
    var b = document.createElement('button');
    b.type = 'button'; b.id = 'v305TotalToSpend'; b.className = 'v305totalspend';
    b.textContent = v305T('addToSpend');
    bar.insertBefore(b, bar.firstChild);
    return true;
  }
  function v305AddToSpend(){
    var o = null;
    try{ o = (typeof window.v205TotalLoad === 'function') ? window.v205TotalLoad() : null; }catch(e){}
    if(!o || !o.items || !o.items.length || !(v305Num(o.total) > 0)){ v305Toast(v305T('noOrder')); return false; }
    var L = window.jbTripLedger;
    if(!L || typeof L.add !== 'function') return false;
    var list = v305LedgerList(), i;
    var today = (typeof L.today === 'function') ? L.today() : '';
    var cur = String(o.cur || '').toUpperCase(), amt = v305Num(o.total);
    for(i = 0; i < list.length; i++){
      var e = list[i] || {};
      if(String(e.from || '') !== 'total') continue;
      if(String(e.date || '').slice(0, 10) !== String(today).slice(0, 10)) continue;
      if(String(e.cur || '').toUpperCase() !== cur) continue;
      if(Math.abs(v305Num(e.amount) - amt) < 0.01){ v305Toast(v305T('alreadySpend')); return false; }
    }
    var names = [];
    for(i = 0; i < o.items.length && names.length < 8; i++){
      var it = o.items[i] || {}, nm = String(it.ko || it.native || '').trim();
      if(nm) names.push(nm + ((it.qty > 1) ? (' ×' + it.qty) : ''));
    }
    var entry = { from:'total', shop:v305T('fromTotal'), cur:cur, amount:amt, items:names.join(', '), date:today };
    if(o.home > 0){ entry.home = o.home; entry.homeCur = String(o.homeCur || v305HomeCur()).toUpperCase(); }
    var ok = false;
    try{ ok = !!L.add(entry); }catch(e2){ ok = false; }
    if(ok) v305Toast(v305T('addedSpent'));
    return ok;
  }
  function v305InjectManual(){
    var m = v305El('ledgerModal');
    if(!m || v305El('v305ManualBtn')) return false;
    var tabs = v305El('v212LedgerTabs');
    var bar = document.createElement('div'); bar.id = 'v305ManualBar'; bar.className = 'v305manbar';
    var b = document.createElement('button');
    b.type = 'button'; b.id = 'v305ManualBtn'; b.textContent = v305T('manualBtn');
    bar.appendChild(b);
    var form = document.createElement('div'); form.id = 'v305ManualForm'; form.className = 'v305manform'; form.hidden = true;
    var h = '<div class="v305manrow"><input id="v305ManTitle" type="text" autocomplete="off" placeholder="' + v305Esc(v305T('manualTitlePh')) + '">'
      + '<input id="v305ManAmt" type="number" inputmode="decimal" step="any" placeholder="' + v305Esc(v305T('manualAmtPh')) + '"></div>'
      + '<div class="v305manrow"><select id="v305ManCur" aria-label="' + v305Esc(v305T('manualCur')) + '"></select><input id="v305ManDate" type="date">'
      + '<button type="button" id="v305ManVoice">' + v305Esc(v305T('manualVoice')) + '</button></div>'
      + '<div class="v305manrow v305manacts"><button type="button" id="v305ManSave">' + v305Esc(v305T('save')) + '</button>'
      + '<button type="button" id="v305ManCancel">' + v305Esc(v305T('cancel')) + '</button></div>'
      + '<p class="v305manhint" id="v305ManHint">' + v305Esc(v305T('voiceHint')) + '</p>';
    form.innerHTML = h;
    if(tabs && tabs.parentNode === m){
      m.insertBefore(bar, tabs.nextSibling);
      m.insertBefore(form, bar.nextSibling);
    } else {
      m.insertBefore(form, m.firstChild);
      m.insertBefore(bar, m.firstChild);
    }
    var sel = form.querySelector('#v305ManCur');
    if(sel){
      var def = v305LocalCur() || 'THB';
      for(var i = 0; i < V305_CURS.length; i++){
        var o = document.createElement('option'); o.value = V305_CURS[i]; o.textContent = V305_CURS[i];
        if(V305_CURS[i] === def) o.selected = true;
        sel.appendChild(o);
      }
    }
    var dt = form.querySelector('#v305ManDate');
    if(dt){ try{ var L = window.jbTripLedger; dt.value = (L && typeof L.today === 'function') ? L.today() : ''; }catch(e0){} }
    return true;
  }
  function v305ManualToggle(force){
    var form = v305El('v305ManualForm'); if(!form) return false;
    var open = (force == null) ? !!form.hidden : !!force;
    form.hidden = !open;
    if(open){
      var t = v305El('v305ManTitle'); if(t && t.focus) try{ t.focus(); }catch(e){}
    }
    return open;
  }
  function v305ParseVoice(text){
    var s = String(text == null ? '' : text).trim();
    var out = { title:'', amount:0, cur:'', raw:s };
    if(!s) return out;
    var curMap = [
      ['KRW', /(원|₩|krw|won)/i], ['THB', /(바트|밧|บาท|฿|baht|thb)/i],
      ['JPY', /(엔|円|yen|jpy|¥)/i], ['USD', /(달러|달라|dollar|dollars|usd|\$)/i],
      ['EUR', /(유로|euro|eur|€)/i], ['CNY', /(위안|元|yuan|rmb|cny)/i],
      ['VND', /(동|đồng|dong|vnd|₫)/i], ['TWD', /(대만|taiwan|twd|NT\$)/i], ['SGD', /(싱가포르|singapore|sgd|S\$)/i]
    ];
    var m = s.match(/(\d[\d,.]*)\s*(만|천|백)?\s*(원|바트|밧|บาท|엔|円|달러|달라|유로|위안|元|동|baht|won|yen|dollar|dollars|euro|yuan|krw|thb|jpy|usd|eur|cny|vnd)/i);
    if(!m) m = s.match(/(\d[\d,.]*)\s*(만|천|백)?/);
    if(m){
      var base = Number(String(m[1]).replace(/,/g, '')) || 0;
      var mult = (m[2] === '만') ? 10000 : ((m[2] === '천') ? 1000 : ((m[2] === '백') ? 100 : 1));
      out.amount = base * mult;
    }
    for(var i = 0; i < curMap.length; i++){ if(curMap[i][1].test(s)){ out.cur = curMap[i][0]; break; } }
    var title = s;
    if(m && m[0]) title = title.replace(m[0], ' ');
    title = title.replace(/^[\s,.:\-~]+|[\s,.:\-~]+$/g, '').replace(/\s+/g, ' ');
    out.title = title;
    return out;
  }
  var v305Recog = null;
  function v305VoiceStart(){
    var SR = (typeof window !== 'undefined') ? (window.SpeechRecognition || window.webkitSpeechRecognition) : null;
    var hint = v305El('v305ManHint');
    if(!SR){ if(hint) hint.textContent = v305T('voiceFail'); return false; }
    if(v305Recog){ try{ v305Recog.stop(); }catch(e){} v305Recog = null; return false; }
    try{
      var r = new SR();
      try{ var v305RB = { ko:'ko-KR', en:'en-US', ja:'ja-JP', zh:'zh-CN', th:'th-TH', vi:'vi-VN', es:'es-ES' }; r.lang = v305RB[v305Lang()] || 'ko-KR'; }catch(e1){}
      r.interimResults = false; r.continuous = false;
      v305Recog = r;
      var vb = v305El('v305ManVoice'); if(vb) vb.textContent = v305T('voiceListening');
      if(hint) hint.textContent = v305T('voiceListening');
      r.onresult = function(ev){
        var txt = '';
        for(var i = 0; i < ev.results.length; i++) txt += ev.results[i][0].transcript;
        txt = String(txt || '').trim();
        if(txt) v305VoiceApply(txt);
      };
      r.onend = function(){
        v305Recog = null;
        var sb = v305El('v305ManVoice'); if(sb) sb.textContent = v305T('manualVoice');
      };
      r.onerror = function(){
        v305Recog = null;
        var sb2 = v305El('v305ManVoice'); if(sb2) sb2.textContent = v305T('manualVoice');
        if(hint) hint.textContent = v305T('voiceFail');
      };
      r.start();
      return true;
    }catch(e2){
      v305Recog = null;
      var sb3 = v305El('v305ManVoice'); if(sb3) sb3.textContent = v305T('manualVoice');
      if(hint) hint.textContent = v305T('voiceFail');
      return false;
    }
  }
  function v305VoiceApply(text){
    var p = v305ParseVoice(text);
    var t = v305El('v305ManTitle'), a = v305El('v305ManAmt'), c = v305El('v305ManCur'), hint = v305El('v305ManHint');
    if(t && p.title) t.value = p.title;
    if(a && p.amount > 0) a.value = String(Math.round(p.amount * 100) / 100);
    if(c && p.cur){ try{ c.value = p.cur; }catch(e){} if(c.value !== p.cur){ var o = document.createElement('option'); o.value = p.cur; o.textContent = p.cur; c.appendChild(o); c.value = p.cur; } }
    if(hint) hint.textContent = v305T('voiceHeard', { t:String(text || '') });
    return p;
  }
  function v305ManualSave(){
    var t = v305El('v305ManTitle'), a = v305El('v305ManAmt'), c = v305El('v305ManCur'), d = v305El('v305ManDate'), hint = v305El('v305ManHint');
    var title = t ? String(t.value || '').trim() : '';
    var amt = v305Num(a ? a.value : 0);
    var cur = String((c && c.value) || '').toUpperCase();
    var date = d ? String(d.value || '').trim() : '';
    if(!(amt > 0) || !cur){ if(hint) hint.textContent = v305T('manualNeed'); v305Toast(v305T('manualNeed')); return false; }
    if(!title) title = v305T('fromManual');
    var L = window.jbTripLedger;
    if(!L || typeof L.add !== 'function') return false;
    var ok = false;
    try{ ok = !!L.add({ from:'manual', shop:title, cur:cur, amount:amt, items:'', date:date }); }catch(e){ ok = false; }
    if(!ok){ v305Toast(v305T('manualNeed')); return false; }
    v305Toast(v305T('manualSaved'));
    if(t) t.value = ''; if(a) a.value = ''; if(hint) hint.textContent = v305T('voiceHint');
    v305ManualToggle(false);
    return true;
  }
  function v305InstallLedgerHook(){
    var L = null;
    try{ L = window.jbTripLedger; }catch(e){ L = null; }
    if(!L || typeof L.add !== 'function' || L.__v305wrapped) return false;
    var orig = L.add;
    L.add = function(entry){
      try{
        var e = entry || {};
        if(String(e.from || '') === 'receipt'){
          var list = v305LedgerList();
          var amt = v305Num(e.amount), cur = String(e.cur || '').toUpperCase();
          var date = String(e.date || '').slice(0, 10) || ((typeof L.today === 'function') ? L.today() : '');
          for(var i = 0; i < list.length; i++){
            var old = list[i] || {};
            if(String(old.from || '') !== 'total') continue;
            if(date && String(old.date || '').slice(0, 10) !== date) continue;
            var oa = v305Num(old.amount), oc = String(old.cur || '').toUpperCase();
            var similar = false;
            if(oc === cur || !oc || !cur){
              similar = oa > 0 && Math.abs(oa - amt) <= Math.max(oa, amt) * 0.20;
            } else {
              var oh = v305Num(old.home), nh = v305Num(e.home);
              if(!(nh > 0)) nh = v305Num(v305Convert(amt, cur, v305HomeCur()));
              if(oh > 0 && nh > 0) similar = Math.abs(oh - nh) <= Math.max(oh, nh) * 0.20;
            }
            if(!similar) continue;
            var rep = false;
            try{ rep = (typeof window.confirm === 'function') ? !!window.confirm(v305T('replacePrompt')) : false; }catch(e2){ rep = false; }
            if(rep){
              var out = [];
              for(var k = 0; k < list.length; k++){ if(k !== i) out.push(list[k]); }
              v305LedgerSave(out);
              v305Toast(v305T('replacedToast'));
            }
            break;
          }
        }
      }catch(eX){}
      return orig.apply(L, arguments);
    };
    L.__v305wrapped = true;
    return true;
  }

  /* ---- ④ 💸 바가지 판독기 — 색 배지 · 빈 화면 · 구글 렌즈 기본 ---- */
  function v305NormCache(){
    try{ var o = JSON.parse(localStorage.getItem('jb210_price_norm_v1') || '{}'); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function v305RcptSig(r){
    var items = (r && r.items) || [], a = [], i, it;
    for(i = 0; i < items.length; i++){
      it = items[i] || {};
      a.push(String(it.ko || it.native || '').trim() + '=' + String(it.price == null ? '' : it.price));
    }
    return String((r && r.cur) || '') + '#' + a.join('|');
  }
  function v305NormFind(r){
    var cache = v305NormCache(), sig = v305RcptSig(r);
    if(cache[sig]) return cache[sig];
    // 같은 통화·비슷한 항목 구성의 최근 캐시도 찾아본다
    var cur = String((r && r.cur) || '').toUpperCase(), best = null, bk = '';
    for(var k in cache){
      if(!Object.prototype.hasOwnProperty.call(cache, k)) continue;
      if(String(k).indexOf(cur + '#') !== 0) continue;
      var ts = Number(cache[k] && cache[k].ts) || 0;
      if(ts > (Number(best && best.ts) || 0)){ best = cache[k]; bk = k; }
    }
    return best;
  }
  function v305NormNameMap(ent){
    var map = {}, sigNames = {};
    if(!ent) return map;
    // ent.sig 또는 캐시 키에서 이름을 되살린다
    var items = ent.items || [], i;
    for(i = 0; i < items.length; i++){
      var n = items[i] || {};
      var key = String(n.i);
      map[key] = n;
    }
    return map;
  }
  function v305NormAllNames(){
    // sig(cur#name=price|name=price) → {nameLower: {v,lo,hi,cur}} — 메뉴 줄 색 배지용
    var out = {}, cache = v305NormCache(), k;
    for(k in cache){
      if(!Object.prototype.hasOwnProperty.call(cache, k)) continue;
      var ent = cache[k] || {}, parts = String(k).split('#'), cur = parts[0] || '', toks = (parts[1] || '').split('|'), items = ent.items || [];
      for(var j = 0; j < toks.length; j++){
        var eq = toks[j].lastIndexOf('=');
        if(eq <= 0) continue;
        var nm = toks[j].slice(0, eq).trim().toLowerCase();
        var n = null;
        for(var q = 0; q < items.length; q++){ if(Number(items[q] && items[q].i) === j){ n = items[q]; break; } }
        if(n && nm && n.v && n.v !== 'na') out[nm] = { v:n.v, lo:n.lo, hi:n.hi, cur:cur };
      }
    }
    return out;
  }
  function v305BadgeLab(v){
    return v === 'rip' ? v305T('ripBadge') : (v === 'high' ? v305T('highBadge') : (v === 'ok' ? v305T('okBadge') : ''));
  }
  function v305RangeTx(n, cur){
    if(!n) return '';
    if(isFinite(n.lo) && isFinite(n.hi) && n.hi > 0 && n.lo >= 0 && n.hi >= n.lo){
      return ' · ' + v305T('usual') + ' ' + v305Money(Math.round(n.lo), cur) + '~' + Math.round(n.hi);
    }
    return '';
  }
  function v305DropCls(el, cls){ try{ if(el && el.classList){ for(var i = 0; i < cls.length; i++) el.classList.remove(cls[i]); } }catch(e){} }
  function v305RipoffColors(){
    var doc = document;
    var r = null;
    try{ r = JSON.parse(localStorage.getItem('jb_last_receipt_v1') || 'null'); }catch(e0){ r = null; }
    var ent = r ? v305NormFind(r) : null, map = v305NormNameMap(ent), cur = String((ent && ent.cur) || (r && r.cur) || '').toUpperCase();
    var rows = doc.querySelectorAll ? doc.querySelectorAll('#v186RcpRows li[data-i]') : [];
    for(var i = 0; i < rows.length; i++){
      var li = rows[i], bd = li.querySelector ? li.querySelector('.v210nb') : null;
      if(!bd) continue;
      v305DropCls(li, ['v305ok','v305high','v305rip']);
      var vb = '';
      try{ vb = (String(bd.className || '').indexOf('rip') >= 0) ? 'rip' : ((String(bd.className || '').indexOf('high') >= 0) ? 'high' : ((String(bd.className || '').indexOf('ok') >= 0) ? 'ok' : '')); }catch(e1){ vb = ''; }
      var n = map[String(li.getAttribute('data-i'))];
      if(bd.hidden || !vb){ continue; }
      li.classList.add('v305' + vb);
      bd.textContent = v305BadgeLab(vb) + v305RangeTx(n, cur);
    }
    // 영수증 합계 줄 색
    var rtot = 0;
    if(ent && ent.items){
      var loS = 0, hiS = 0, cnt = 0;
      for(var j = 0; j < ent.items.length; j++){
        var it = ent.items[j] || {};
        if(it.v && it.v !== 'na' && isFinite(it.hi) && it.hi > 0){ loS += Number(it.lo) || 0; hiS += Number(it.hi) || 0; cnt++; }
      }
      if(cnt && r && v305Num(r.total) > 0){
        rtot = (r.total <= hiS * 1.05) ? 1 : ((r.total <= hiS * 1.35) ? 2 : 3);
      }
    }
    var rlis = doc.querySelectorAll ? doc.querySelectorAll('#v186RcpRows li') : [];
    for(var q = 0; q < rlis.length; q++){
      var ql = rlis[q];
      if(ql.getAttribute && ql.getAttribute('data-i') != null) continue;
      v305DropCls(ql, ['v305ok','v305high','v305rip']);
      if(rtot === 1) ql.classList.add('v305ok'); else if(rtot === 2) ql.classList.add('v305high'); else if(rtot === 3) ql.classList.add('v305rip');
    }
    // 주문 메뉴 줄 색 — 캐시에서 이름으로 맞춘다
    var nmMap = v305NormAllNames();
    var mrows = doc.querySelectorAll ? doc.querySelectorAll('#v186MenuRows li') : [];
    for(var m = 0; m < mrows.length; m++){
      var ml = mrows[m], nmEl = ml.querySelector ? ml.querySelector('.v186nm') : null;
      if(!nmEl) continue;
      var nmTx = String(nmEl.textContent || '').split('\n')[0].trim().toLowerCase();
      var hitv = '';
      if(nmTx && nmMap[nmTx]) hitv = nmMap[nmTx].v;
      if(!hitv && nmTx){ for(var key in nmMap){ if(Object.prototype.hasOwnProperty.call(nmMap, key) && (key.indexOf(nmTx) >= 0 || nmTx.indexOf(key) >= 0)){ hitv = nmMap[key].v; break; } } }
      v305DropCls(ml, ['v305ok','v305high','v305rip']);
      var mb = ml.querySelector ? ml.querySelector('.v305mb') : null;
      if(hitv && hitv !== 'na'){
        ml.classList.add('v305' + hitv);
        if(!mb && document.createElement){ mb = document.createElement('span'); mb.className = 'v305mb v305nb'; ml.appendChild(mb); }
        if(mb) mb.textContent = v305BadgeLab(hitv);
      } else if(mb && mb.parentNode){ mb.parentNode.removeChild(mb); }
    }
    // 주문 합계 색 — 항목 판정 합으로
    var mtot = doc.getElementById('v186MenuTot');
    if(mtot){
      v305DropCls(mtot, ['v305ok','v305high','v305rip']);
      var m = null; try{ m = JSON.parse(localStorage.getItem('jb_last_menu_order_v1') || 'null'); }catch(e2){ m = null; }
      if(m && nmMap && v305Num(m.total) > 0){
        var lS = 0, hS = 0, cN = 0;
        var its = m.items || [];
        for(var z = 0; z < its.length; z++){
          var itm = its[z] || {}, key2 = String(itm.ko || itm.native || '').trim().toLowerCase(), h2 = nmMap[key2];
          if(h2 && isFinite(h2.hi) && h2.hi > 0){ lS += (Number(h2.lo) || 0) * (Number(itm.qty) || 1); hS += Number(h2.hi) * (Number(itm.qty) || 1); cN++; }
        }
        if(cN){
          var tv = v305Num(m.total);
          mtot.classList.add((tv <= hS * 1.05) ? 'v305ok' : ((tv <= hS * 1.35) ? 'v305high' : 'v305rip'));
        }
      }
    }
    return true;
  }
  function v305RipoffInitOnce(){
    if(v305El('v305LensBtn')) return true;
    var pane = v305El('ripoffPanePrice'); if(!pane) return false;
    var doc = document;
    var shot = v305El('ripoffShot');
    var lens = doc.createElement('button');
    lens.type = 'button'; lens.id = 'v305LensBtn'; lens.className = 'v305lens';
    lens.textContent = v305T('lensBtn');
    if(shot && shot.parentNode === pane) pane.insertBefore(lens, shot.nextSibling); else pane.insertBefore(lens, pane.firstChild);
    var hint = v305El('ripoffAskRow');
    var box = doc.createElement('div'); box.id = 'v305Empty'; box.className = 'v305empty';
    var h = '<div class="v305guide"><b id="v305GuideT">' + v305Esc(v305T('guideTitle')) + '</b>'
      + '<div class="v305grow"><i class="v305gi ok"></i><span id="v305GuideOk">' + v305Esc(v305T('guideOk')) + '</span></div>'
      + '<div class="v305grow"><i class="v305gi high"></i><span id="v305GuideHigh">' + v305Esc(v305T('guideHigh')) + '</span></div>'
      + '<div class="v305grow"><i class="v305gi rip"></i><span id="v305GuideRip">' + v305Esc(v305T('guideRip')) + '</span></div></div>'
      + '<p class="v305exlab" id="v305ExLab">' + v305Esc(v305T('exLab')) + '</p><div class="v305chips" id="v305Chips"></div>'
      + '<div class="v305sample"><span class="v305sampLab" id="v305SampLab">' + v305Esc(v305T('sampLab')) + '</span>'
      + '<span class="v305sampV">' + v305Esc(v305T('sampVerdict')) + '</span>'
      + '<span class="v305sampBody" id="v305SampBody">' + v305Esc(v305T('sampBody')) + '</span></div>';
    box.innerHTML = h;
    var chips = box.querySelector('#v305Chips');
    if(chips){
      for(var i = 1; i <= 4; i++){
        var cb = doc.createElement('button'); cb.type = 'button'; cb.className = 'v305chip';
        cb.setAttribute('data-v305-ex', String(i)); cb.textContent = v305T('ex' + i);
        chips.appendChild(cb);
      }
    }
    if(hint && hint.parentNode === pane) pane.insertBefore(box, hint.nextSibling); else pane.appendChild(box);
    return true;
  }
  function v305RipoffLabels(){
    var map = { v305GuideT:'guideTitle', v305GuideOk:'guideOk', v305GuideHigh:'guideHigh', v305GuideRip:'guideRip', v305ExLab:'exLab', v305SampLab:'sampLab', v305SampBody:'sampBody' };
    for(var id in map){ if(Object.prototype.hasOwnProperty.call(map, id)){ var e = v305El(id); if(e) e.textContent = v305T(map[id]); } }
    var lb = v305El('v305LensBtn'); if(lb) lb.textContent = v305T('lensBtn');
    var chips = v305El('v305Chips');
    if(chips && chips.children){
      for(var i = 0; i < chips.children.length; i++){ var c = chips.children[i]; if(c && c.getAttribute && c.getAttribute('data-v305-ex')) c.textContent = v305T('ex' + c.getAttribute('data-v305-ex')); }
    }
  }
  var v305RipoffBusy = false;
  function v305RipoffPaint(){
    if(typeof document === 'undefined') return false;
    if(v305RipoffBusy) return false;
    v305RipoffBusy = true;
    try{
      v305RipoffInitOnce();
      v305RipoffLabels();
      var vd = v305El('ripoffVerdict'), ans = v305El('ripoffAns'), img = v305El('ripoffImg'), ring = v305El('ripoffRing');
      var running = !!(ring && !ring.hidden);
      var vdOn = !!(vd && !vd.hidden);
      var ansTx = (ans && !ans.hidden) ? String(ans.textContent || '').trim() : '';
      var imgOn = !!(img && !img.hidden && img.src);
      var hasAnswer = vdOn || (ansTx !== '' && !running);
      var empty = v305El('v305Empty');
      if(empty) empty.hidden = !!(vdOn || ansTx !== '' || imgOn || running);
      var sp = v305El('ripoffSpeakBtn'), st = v305El('ripoffStopBtn');
      if(sp){ sp.hidden = !hasAnswer; sp.disabled = !hasAnswer; }
      if(st){ st.hidden = !hasAnswer; st.disabled = !hasAnswer; }
      var lens = v305El('v305LensBtn');
      if(lens){ try{ lens.className = 'v305lens' + (imgOn ? ' on' : ''); }catch(e0){} }
      v305RipoffColors();
      return true;
    } finally { v305RipoffBusy = false; }
  }
  function v305LensFind(){
    var img = v305El('ripoffImg');
    var u = (img && !img.hidden && img.src && /^data:image\//i.test(img.src)) ? img.src : '';
    if(!u){ try{ if(typeof window.v299LensImage === 'function') u = window.v299LensImage(); }catch(e){} }
    if(!u || !/^data:image\//i.test(u)){ v305Toast(v305T('lensNeed')); return false; }
    try{ window.__jb299LastImg = u; }catch(e0){}
    try{ if(typeof window.v299LensFind === 'function') return !!window.v299LensFind(); }catch(e1){}
    var n = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : null;
    if(n && typeof n.openLensImage === 'function'){
      try{ var r = String(n.openLensImage(u) || ''); if(r === 'lens' || r === 'google' || r === 'send' || r === 'ok') return true; }catch(e2){}
    }
    v305Toast(v305T('lensNeed'));
    return false;
  }
  function v305RipoffClick(ev){
    var n = ev && ev.target, d = 0;
    while(n && d < 8){
      try{
        if(n.getAttribute){
          var ex = n.getAttribute('data-v305-ex');
          if(ex){
            if(ev.preventDefault) ev.preventDefault();
            var tx = v305T('ex' + ex), inp = v305El('ripoffText');
            if(inp) inp.value = tx;
            try{ if(window.jbRipoff && typeof window.jbRipoff.run === 'function') window.jbRipoff.run(tx); }catch(e0){}
            return true;
          }
          if(n.id === 'v305LensBtn'){ if(ev.preventDefault) ev.preventDefault(); v305LensFind(); return true; }
        }
      }catch(e1){}
      n = n.parentNode; d++;
    }
    return false;
  }

  /* ---- 문서 클릭 위임 ---- */
  function v305OnDocClick(ev){
    try{
      if(v305RipoffClick(ev)) return;
      if(v305OnGoto(ev)) return;
      var n = ev && ev.target, d = 0;
      while(n && d < 8){
        if(n.getAttribute){
          var fix = n.getAttribute('data-v305-fixkrw');
          if(fix != null && fix !== ''){ if(ev.preventDefault) ev.preventDefault(); v305FixKrw(fix); return; }
          var ed = n.getAttribute('data-v305-edit');
          if(ed != null && ed !== ''){ if(ev.preventDefault) ev.preventDefault(); v305EditOpen(ed, n.closest ? n.closest('.jbledgerrow') : null); return; }
          var sv = n.getAttribute('data-v305-saveedit');
          if(sv != null && sv !== ''){
            if(ev.preventDefault) ev.preventDefault();
            var box = v305El('v305EditBox');
            if(box){ var sel = box.querySelector('.v305edcur'), inp = box.querySelector('.v305edamt');
              if(v305SaveEdit(sv, sel ? sel.value : '', inp ? inp.value : '')){ if(box.parentNode) box.parentNode.removeChild(box); }
            }
            return;
          }
          if(n.id === 'v305TotalToSpend'){ if(ev.preventDefault) ev.preventDefault(); v305AddToSpend(); return; }
          if(n.id === 'v305ManualBtn'){ if(ev.preventDefault) ev.preventDefault(); v305ManualToggle(); return; }
          if(n.id === 'v305ManSave'){ if(ev.preventDefault) ev.preventDefault(); v305ManualSave(); return; }
          if(n.id === 'v305ManCancel'){ if(ev.preventDefault) ev.preventDefault(); v305ManualToggle(false); return; }
          if(n.id === 'v305ManVoice'){ if(ev.preventDefault) ev.preventDefault(); v305VoiceStart(); return; }
          if(n.className && String(n.className).indexOf('v305edcancel') >= 0){ var b2 = v305El('v305EditBox'); if(b2 && b2.parentNode) b2.parentNode.removeChild(b2); return; }
        }
        n = n.parentNode; d++;
      }
    }catch(e){}
  }

  /* ---- 초기화 ---- */
  function v305InjectAll(){
    try{ v305BuildSteps(); }catch(e0){}
    try{ v305InjectTotal(); }catch(e1){}
    try{ v305InjectManual(); }catch(e2){}
    try{ v305InstallLedgerHook(); }catch(e3){}
    try{ v305RipoffInitOnce(); v305RipoffPaint(); }catch(e4){}
  }
  function v305Style(){
    if(typeof document === 'undefined' || v305El('v305Style')) return false;
    var css = ''
      + '.v305steps{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:5px 12px;background:var(--card);border-bottom:1px solid var(--line)}'
      + '.v305dots{display:flex;align-items:center;gap:5px}'
      + '.v305dot{width:8px;height:8px;padding:0;border:0;border-radius:50%;background:var(--line);cursor:pointer}'
      + '.v305dot.on{width:20px;border-radius:999px;background:var(--accent)}'
      + '.v305stepnum{margin-left:auto;font-size:11.5px;font-weight:900;color:var(--accent-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
      + '@keyframes v305inL{from{transform:translateX(30px);opacity:.5}to{transform:none;opacity:1}}'
      + '@keyframes v305inR{from{transform:translateX(-30px);opacity:.5}to{transform:none;opacity:1}}'
      + '@keyframes v305bL{0%,100%{transform:none}40%{transform:translateX(-10px)}}'
      + '@keyframes v305bR{0%,100%{transform:none}40%{transform:translateX(10px)}}'
      + '.v305inL{animation:v305inL .24s ease both}.v305inR{animation:v305inR .24s ease both}.v305bL{animation:v305bL .22s ease}.v305bR{animation:v305bR .22s ease}'
      + '.v305edit{width:34px;height:34px;border:1px solid var(--line);border-radius:11px;background:var(--fill);color:var(--ink);font-size:14px}'
      + '.v305warnrow{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:4px;margin-top:4px}'
      + '.v305warn{font-size:11px;font-weight:900;color:#b91c1c;background:rgba(220,38,38,.12);border:1px solid rgba(220,38,38,.4);border-radius:999px;padding:2px 7px}'
      + '.v305fixkrw{font-family:inherit;font-size:11px;font-weight:900;color:#fff;background:#dc2626;border:0;border-radius:999px;padding:3px 8px;cursor:pointer}'
      + '.v305editbox{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:2px 0 8px;padding:8px;border:1.5px solid var(--accent);border-radius:12px;background:var(--soft)}'
      + '.v305editbox select,.v305editbox input{min-height:38px;padding:5px 8px;border:1px solid var(--line);border-radius:9px;background:var(--card);color:var(--ink);font-family:inherit;font-size:13px;font-weight:800}'
      + '.v305editbox .v305edamt{flex:1 1 90px;min-width:0}.v305edcur{flex:0 0 84px}'
      + '.v305editbox button{min-height:38px;padding:0 10px;border-radius:9px;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}'
      + '.v305edsave{border:0;background:var(--accent);color:#fff}.v305edcancel{border:1px solid var(--line);background:var(--card);color:var(--ink)}'
      + '.v305manbar{flex:0 0 auto;padding:0 12px 8px;background:var(--bg)}'
      + '#v305ManualBtn{width:100%;min-height:42px;border:1.5px dashed var(--accent);border-radius:12px;background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
      + '.v305manform{flex:0 0 auto;margin:0 12px 8px;padding:9px;border:1.5px solid var(--accent);border-radius:14px;background:var(--card)}'
      + '.v305manform[hidden]{display:none}'
      + '.v305manrow{display:flex;gap:6px;margin:0 0 6px;flex-wrap:wrap}'
      + '.v305manrow input,.v305manrow select{flex:1 1 110px;min-width:0;min-height:40px;padding:6px 9px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:13px;font-weight:800}'
      + '#v305ManVoice{flex:1 1 100%;min-height:42px;border:1.5px solid #f59e0b;border-radius:11px;background:rgba(245,158,11,.14);color:#92400e;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
      + '#v305ManSave,#v305ManCancel{flex:1 1 80px;min-height:42px;border-radius:11px;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
      + '#v305ManSave{border:0;background:var(--accent);color:#fff}#v305ManCancel{border:1px solid var(--line);background:var(--bg);color:var(--ink)}'
      + '.v305manhint{margin:2px 2px 0;font-size:11.5px;font-weight:800;color:var(--sub);line-height:1.4}'
      + '#v305TotalToSpend{border:0 !important;background:linear-gradient(135deg,#FF7A1A,#FF9A3D) !important;color:#fff !important}'
      /* ripoff polish — June bee orange/cream */
      + '#ripoffModal{background:linear-gradient(180deg,#FFFBF2 0%,#FFF3DC 100%);color:#241305}'
      + '#ripoffHead{background:linear-gradient(135deg,#FF7A1A,#FF9A3D);border-bottom:0;color:#fff}'
      + '#ripoffTitle{color:#fff;font-size:19px;letter-spacing:-.3px}'
      + '#ripoffHead button{border-color:rgba(255,255,255,.5);background:rgba(255,255,255,.18);color:#fff}'
      + '#ripoffTabs{background:#FFF7E8;border-bottom:0;padding:8px 12px 4px}'
      + '#ripoffTabs button{border:1.5px solid #F1D9B5;border-radius:999px;background:#fff;color:#8a5a2b;min-height:42px}'
      + '#ripoffTabs button.on{background:linear-gradient(135deg,#FF7A1A,#FF9A3D);border-color:#FF7A1A;color:#fff;box-shadow:0 4px 12px rgba(255,122,26,.28)}'
      + '#ripoffScroll{padding:12px 12px 18px}#ripoffHint{color:#8a5a2b}'
      + '#ripoffCamBtn{background:linear-gradient(135deg,#FF7A1A,#FF9A3D);border-color:#FF7A1A}'
      + '#ripoffAlbumBtn{background:#fff;border-color:#F1D9B5;color:#8a5a2b}'
      + '#ripoffAskBtn{background:linear-gradient(135deg,#FF7A1A,#FF9A3D)}'
      + '.v305lens{display:block;width:100%;min-height:50px;margin:0 0 10px;border:0;border-radius:15px;background:linear-gradient(135deg,#FF7A1A,#FF9A3D);color:#fff;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;box-shadow:0 6px 16px rgba(255,122,26,.28)}'
      + '.v305lens.on{background:linear-gradient(135deg,#E8590C,#FF7A1A);box-shadow:0 8px 20px rgba(232,89,12,.36)}'
      + '.v305lens:active{filter:brightness(.95)}'
      + '.v305empty{margin:4px 0 2px}'
      + '.v305empty[hidden]{display:none}'
      + '.v305guide{padding:11px 12px;border:1.5px solid #F1D9B5;border-radius:16px;background:#fff;box-shadow:0 4px 14px rgba(160,100,30,.08)}'
      + '.v305guide b{display:block;margin:0 0 7px;font-size:13.5px;font-weight:900;color:#8a3d00}'
      + '.v305grow{display:flex;align-items:center;gap:7px;font-size:12.5px;font-weight:800;line-height:1.5;color:#3a2410}'
      + '.v305gi{flex:0 0 auto;width:10px;height:10px;border-radius:50%}'
      + '.v305gi.ok{background:#22c55e}.v305gi.high{background:#f59e0b}.v305gi.rip{background:#dc2626}'
      + '.v305exlab{margin:10px 2px 6px;font-size:12px;font-weight:900;color:#8a5a2b}'
      + '.v305chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}'
      + '.v305chip{padding:7px 11px;border:1.5px solid #F1D9B5;border-radius:999px;background:#fff;color:#7a410f;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}'
      + '.v305chip:active{filter:brightness(.95)}'
      + '.v305sample{display:flex;flex-direction:column;gap:5px;padding:11px 12px;border:1.5px dashed #F1C58A;border-radius:16px;background:linear-gradient(135deg,#FFF7E8,#FFF1DA)}'
      + '.v305sampLab{font-size:10.5px;font-weight:900;letter-spacing:.4px;color:#b06a1f;text-transform:uppercase}'
      + '.v305sampV{font-size:17px;font-weight:900;color:#b45309}'
      + '.v305sampBody{font-size:12.5px;font-weight:800;color:#5b3a17;line-height:1.45}'
      + '.v186card{border:1px solid #F3E2C7;border-radius:18px;background:#fff;box-shadow:0 4px 14px rgba(160,100,30,.08);padding:12px 13px}'
      + '.v186rows li{padding:8px 0;font-size:14px}'
      + '.v186rows .v186pr{font-size:15px;font-weight:900;letter-spacing:-.2px;color:#9a3d00}'
      + '.v186rows li.v305ok .v186pr{color:#15803d}'
      + '.v186rows li.v305high .v186pr{color:#b45309}'
      + '.v186rows li.v305rip .v186pr{color:#dc2626}'
      + '.v186rows li.v305ok{box-shadow:inset 3px 0 0 #22c55e;padding-left:8px}'
      + '.v186rows li.v305high{box-shadow:inset 3px 0 0 #f59e0b;padding-left:8px}'
      + '.v186rows li.v305rip{box-shadow:inset 3px 0 0 #dc2626;padding-left:8px}'
      + '.v210nb{padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:900}'
      + '.v210nb.ok{background:#dcfce7;border:1px solid rgba(22,163,74,.45);color:#15803d}'
      + '.v210nb.high{background:#fef3c7;border:1px solid rgba(245,158,11,.5);color:#b45309}'
      + '.v210nb.rip{background:#fee2e2;border:1px solid rgba(220,38,38,.5);color:#b91c1c}'
      + '.v186tot.v305ok span,.v186rows li.v305ok .v305rt{color:#15803d}'
      + '.v186tot.v305high span{color:#b45309}.v186tot.v305rip span{color:#dc2626}'
      + '.v305mb{flex:0 0 auto;margin-left:4px;padding:1px 6px;border-radius:999px;font-size:10.5px;font-weight:900;white-space:nowrap}'
      + '.v305mb.v305ok,.v186tot.v305ok .v305mb{background:#dcfce7;color:#15803d}'
      + '.v305mb.v305high,.v186tot.v305high .v305mb{background:#fef3c7;color:#b45309}'
      + '.v305mb.v305rip,.v186tot.v305rip .v305mb{background:#fee2e2;color:#dc2626}'
      + '#ripoffBar{background:#FFF7E8;border-top:1px solid #F1D9B5}'
      + '#ripoffSpeakBtn{background:linear-gradient(135deg,#FF7A1A,#FF9A3D);border-color:#FF7A1A;color:#fff}'
      + '#ripoffSpeakBtn[hidden],#ripoffStopBtn[hidden]{display:none !important}'
      + '#ripoffSpeakBtn:disabled,#ripoffStopBtn:disabled{opacity:.38}'
      + 'html[data-theme="dark"] #ripoffModal{background:linear-gradient(180deg,#16110b,#221709);color:#f6ece0}'
      + 'html[data-theme="dark"] #ripoffTabs,html[data-theme="dark"] #ripoffBar{background:#1d150c;border-color:rgba(255,255,255,.12)}'
      + 'html[data-theme="dark"] #ripoffTabs button{background:#2a1d10;border-color:#4a331c;color:#f4c58e}'
      + 'html[data-theme="dark"] #ripoffTabs button.on{background:linear-gradient(135deg,#FF7A1A,#FF9A3D);color:#fff}'
      + 'html[data-theme="dark"] .v305guide,html[data-theme="dark"] .v305chip{background:#241a0f;border-color:#4a331c;color:#f6d9b5}'
      + 'html[data-theme="dark"] .v305guide b{color:#ffc27a}'
      + 'html[data-theme="dark"] .v305grow{color:#f6e7d4}'
      + 'html[data-theme="dark"] .v305sample{background:linear-gradient(135deg,#2a1c0e,#20160b);border-color:#5a3d1e}'
      + 'html[data-theme="dark"] .v305sampBody{color:#eacba6}'
      + 'html[data-theme="dark"] .v305exlab,html[data-theme="dark"] #ripoffHint{color:#e2b27c}'
      + 'html[data-theme="dark"] .v186card{background:#1f160d;border-color:#4a331c;box-shadow:none}'
      + 'html[data-theme="dark"] .v186rows .v186pr{color:#ffc27a}'
      + 'html[data-theme="dark"] .v186rows li.v305ok .v186pr{color:#86efac}'
      + 'html[data-theme="dark"] .v186rows li.v305high .v186pr{color:#fcd34d}'
      + 'html[data-theme="dark"] .v186rows li.v305rip .v186pr{color:#fca5a5}'
      + 'html[data-theme="dark"] .v210nb.ok{background:rgba(74,222,128,.16);color:#86efac}'
      + 'html[data-theme="dark"] .v210nb.high{background:rgba(251,191,36,.16);color:#fcd34d}'
      + 'html[data-theme="dark"] .v210nb.rip{background:rgba(248,113,113,.18);color:#fca5a5}';
    var st = document.createElement('style'); st.id = 'v305Style'; st.textContent = css;
    try{ (document.head || document.documentElement).appendChild(st); }catch(e){ return false; }
    return true;
  }
  function v305Observer(){
    try{
      if(typeof MutationObserver !== 'function' || typeof document === 'undefined') return false;
      var root = document.getElementById('aiModal') ? document.getElementById('aiModal').parentNode : document.body;
      if(!root) return false;
      var mo = new MutationObserver(function(){
        if(v305RipoffBusy) return;
        try{ v305RipoffPaint(); }catch(e){}
      });
      var targets = ['ripoffModal', 'v186RipoffPane', 'ripoffPanePrice', 'ripoffAns', 'ripoffVerdict', 'ripoffImg', 'v186RcpRows', 'v186MenuRows'];
      for(var i = 0; i < targets.length; i++){
        var el = document.getElementById(targets[i]);
        if(el) mo.observe(el, { attributes:true, attributeFilter:['hidden','class','style'], childList:true, subtree:(targets[i] === 'ripoffPanePrice' || targets[i] === 'v186RcpRows' || targets[i] === 'v186MenuRows') });
      }
      return true;
    }catch(e){ return false; }
  }
  function v305Init(){
    try{ v305Style(); }catch(e0){}
    try{ v305InjectAll(); }catch(e1){}
    try{ v305Observer(); }catch(e2){}
    try{ if(typeof document !== 'undefined' && document.addEventListener){ document.addEventListener('click', v305OnDocClick, false); } }catch(e3){}
    try{ if(typeof document !== 'undefined' && document.addEventListener){ document.addEventListener('DOMContentLoaded', v305InjectAll, false); } }catch(e4){}
  }
  v305Init();

  try{
    if(typeof window !== 'undefined'){
      window.v305T = v305T;
      window.v305Label = function(from){ return (from === 'manual') ? v305T('fromManual') : (from === 'total' ? v305T('fromTotal') : ''); };
      window.v305LedgerRow = v305LedgerRow;
      window.v305SlideGate = v305SlideGate;
      window.v305SlideFrom = v305SlideFrom;
      window.v305SwipeIgnore = v305SwipeIgnore;
      window.v305MenuGuard = v305MenuGuard;
      window.v305RipoffPaint = v305RipoffPaint;
      window.v305CurWarn = v305CurWarn;
      window.v305ParseVoice = v305ParseVoice;
      window.v305AddToSpend = v305AddToSpend;
      window.v305LensFind = v305LensFind;
      window.v305Toast = v305Toast;
      window.v305ApplyLang = function(){ try{ v305RipoffPaint(); }catch(e){} try{ v305BuildSteps(); }catch(e2){} try{ v305RipoffLabels(); }catch(e3){} return true; };
      window.v305 = {
        screens:V305_SCREENS, stepOf:v305StepOf, activate:v305Activate, slideTo:v305SlideTo, slideFrom:v305SlideFrom, slideGate:v305SlideGate,
        swipeIgnore:v305SwipeIgnore, startIgnored:v305StartIgnored, paintSteps:v305PaintSteps, menuGuard:v305MenuGuard,
        curWarn:v305CurWarn, fixKrw:v305FixKrw, saveEdit:v305SaveEdit, ledgerRow:v305LedgerRow, convert:v305Convert,
        parseVoice:v305ParseVoice, voiceApply:v305VoiceApply, addToSpend:v305AddToSpend, manualToggle:v305ManualToggle, manualSave:v305ManualSave,
        ripoffPaint:v305RipoffPaint, ripoffColors:v305RipoffColors, lensFind:v305LensFind, normAllNames:v305NormAllNames,
        i18n:V305_I18N, t:v305T, lang:v305Lang
      };
    }
  }catch(eW){}
})();

try{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("hub"); } }catch(e){}
