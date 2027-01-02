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
    stepMenu:{ko:'🍽️ 메뉴주문', en:'🍽️ Menu order', ja:'🍽️ メニュー注文', zh:'🍽️ 点餐', th:'🍽️ สั่งอาหาร', vi:'🍽️ Gọi món', es:'🍽️ Pedir menú', ru:'🍽️ Заказ меню'},
    stepTotal:{ko:'📋 총주문', en:'📋 All orders', ja:'📋 注文合計', zh:'📋 总订单', th:'📋 ยอดสั่งทั้งหมด', vi:'📋 Tổng đơn', es:'📋 Pedido total', ru:'📋 Все заказы'},
    stepReceipt:{ko:'🧾 영수증', en:'🧾 Receipt', ja:'🧾 レシート', zh:'🧾 小票', th:'🧾 ใบเสร็จ', vi:'🧾 Hóa đơn', es:'🧾 Recibo', ru:'🧾 Квитанция'},
    stepSpend:{ko:'🧾 지출 합산', en:'🧾 Spending', ja:'🧾 支出合計', zh:'🧾 支出合计', th:'🧾 สรุปรายจ่าย', vi:'🧾 Tổng chi', es:'🧾 Gastos', ru:'🧾 Расходы'},
    stepRipoff:{ko:'💸 안심 가격 체크', en:'💸 Fair price check', ja:'💸 安心価格チェック', zh:'💸 安心价格检查', th:'💸 ตรวจสอบราคายุติธรรม', vi:'💸 Kiểm tra giá hợp lý', es:'💸 Verificación de precio justo', ru:'💸 Проверка справедливой цены'},
    curWarn:{ko:'⚠️ 통화 확인', en:'⚠️ Check currency', ja:'⚠️ 通貨確認', zh:'⚠️ 核对货币', th:'⚠️ ตรวจสกุลเงิน', vi:'⚠️ Kiểm tra tiền tệ', es:'⚠️ Revisar moneda', ru:'⚠️ Проверить валюту'},
    toKrw:{ko:'KRW로 바꾸기', en:'Change to KRW', ja:'KRWに変更', zh:'改为KRW', th:'เปลี่ยนเป็น KRW', vi:'Đổi sang KRW', es:'Cambiar a KRW', ru:'Обменять на KRW'},
    curEdit:{ko:'통화·금액 수정', en:'Edit currency & amount', ja:'通貨・金額を修正', zh:'修改货币·金额', th:'แก้สกุลเงิน·จำนวนเงิน', vi:'Sửa tiền tệ·số tiền', es:'Editar moneda e importe', ru:'Изменить валюту и сумму'},
    save:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar', ru:'Отмена'},
    saved:{ko:'저장되었습니다', en:'Saved', ja:'保存しました', zh:'已保存', th:'บันทึกแล้ว', vi:'Đã lưu', es:'Guardado', ru:'Сохранено'},
    fixedKrw:{ko:'KRW로 바꿨어요', en:'Changed to KRW', ja:'KRWに変更しました', zh:'已改为KRW', th:'เปลี่ยนเป็น KRW แล้ว', vi:'Đã đổi sang KRW', es:'Cambiado a KRW', ru:'Изменено на KRW'},
    addToSpend:{ko:'+ 지출 합산에 넣기', en:'+ Add to spending', ja:'+ 支出合計に入れる', zh:'+ 加入支出合计', th:'+ เพิ่มในสรุปรายจ่าย', vi:'+ Thêm vào tổng chi', es:'+ Añadir a gastos', ru:'+ Добавить к расходам'},
    addedSpend:{ko:'🧾 지출 합산에 넣었어요', en:'🧾 Added to spending', ja:'🧾 支出合計に入れました', zh:'🧾 已加入支出合计', th:'🧾 เพิ่มในสรุปรายจ่ายแล้ว', vi:'🧾 Đã thêm vào tổng chi', es:'🧾 Añadido a gastos', ru:'🧾 Добавлено к расходам'},
    alreadySpend:{ko:'이미 지출 합산에 들어 있어요', en:'Already in spending', ja:'すでに支出合計にあります', zh:'已在支出合计中', th:'อยู่ในสรุปรายจ่ายแล้ว', vi:'Đã có trong tổng chi', es:'Ya está en gastos', ru:'Уже в расходах'},
    noOrder:{ko:'넣을 주문이 없어요', en:'No order to add', ja:'入れる注文がありません', zh:'没有可加入的订单', th:'ไม่มีคำสั่งซื้อที่จะเพิ่ม', vi:'Không có đơn để thêm', es:'No hay pedido para añadir', ru:'Нет заказа на добавление'},
    replacePrompt:{ko:'기존 총주문 기록을 영수증 확정 금액으로 교체할까요?\n\n확인 = 교체 · 취소 = 둘 다 유지', en:'Replace the existing total-order record with the receipt final amount?\n\nOK = replace · Cancel = keep both', ja:'既存の注文合計をレシート確定金額に置き換えますか？\n\nOK = 置換 · キャンセル = 両方残す', zh:'要用小票确认金额替换原总订单记录吗？\n\n确定 = 替换 · 取消 = 两者都保留', th:'แทนที่ยอดสั่งเดิมด้วยยอดสุดท้ายจากใบเสร็จหรือไม่?\n\nตกลง = แทนที่ · ยกเลิก = เก็บทั้งสอง', vi:'Thay bản ghi tổng đơn bằng số tiền cuối trên hóa đơn?\n\nOK = thay thế · Hủy = giữ cả hai', es:'¿Sustituir el registro de pedido total por el importe final del recibo?\n\nAceptar = sustituir · Cancelar = mantener ambos', ru:'Заменить существующую запись об общей сумме заказа окончательной суммой поступления?\n\nОК = заменить · Отмена = сохранить оба'},
    replacedToast:{ko:'🔄 총주문 기록을 영수증 금액으로 교체했어요', en:'🔄 Replaced the total-order record with the receipt amount', ja:'🔄 注文合計をレシート金額に置き換えました', zh:'🔄 已用收据金额替换总订单记录', th:'🔄 แทนที่ยอดสั่งด้วยยอดจากใบเสร็จแล้ว', vi:'🔄 Đã thay bản ghi tổng đơn bằng số tiền hóa đơn', es:'🔄 Registro de pedido total sustituido por el importe del recibo', ru:'🔄 Заменена запись об общей сумме заказа на сумму поступления.'},
    manualBtn:{ko:'+ 직접 입력', en:'+ Manual entry', ja:'+ 手入力', zh:'+ 手动输入', th:'+ กรอกเอง', vi:'+ Nhập tay', es:'+ Entrada manual', ru:'+ Ручной ввод'},
    manualTitlePh:{ko:'이름 (예: 택시비)', en:'Title (e.g. taxi)', ja:'名前（例: タクシー）', zh:'名称（例：出租车）', th:'ชื่อ (เช่น แท็กซี่)', vi:'Tên (vd: taxi)', es:'Nombre (ej. taxi)', ru:'Название (например, такси)'},
    manualAmtPh:{ko:'금액', en:'Amount', ja:'金額', zh:'金额', th:'จำนวนเงิน', vi:'Số tiền', es:'Importe', ru:'Количество'},
    manualVoice:{ko:'🎙️ 음성 간편 입력', en:'🎙️ Quick voice entry', ja:'🎙️ 音声で簡単入力', zh:'🎙️ 语音快速输入', th:'🎙️ พูดกรอกด่วน', vi:'🎙️ Nhập nhanh bằng giọng nói', es:'🎙️ Entrada rápida por voz', ru:'🎙️ Быстрый голосовой ввод'},
    voiceListening:{ko:'🎤 듣고 있어요… 말해 주세요', en:'🎤 Listening… speak now', ja:'🎤 聞いています…話してください', zh:'🎤 正在听…请说', th:'🎤 กำลังฟัง…พูดได้เลย', vi:'🎤 Đang nghe… hãy nói', es:'🎤 Escuchando… habla ahora', ru:'🎤 Слушаю… говори сейчас'},
    voiceHeard:{ko:'🎤 들은 말: {t}', en:'🎤 Heard: {t}', ja:'🎤 聞いた言葉: {t}', zh:'🎤 听到的话：{t}', th:'🎤 ได้ยิน: {t}', vi:'🎤 Nghe được: {t}', es:'🎤 Escuchado: {t}', ru:'🎤 Услышал: {t}'},
    voiceHint:{ko:'예: “택시비 200바트” · “편의점 4500원”', en:'e.g. “taxi 200 baht” · “convenience store 4500 won”', ja:'例: 「タクシー 200バーツ」「コンビニ 4500ウォン」', zh:'例：“出租车 200铢” “便利店 4500韩元”', th:'เช่น “แท็กซี่ 200 บาท” · “ร้านสะดวกซื้อ 4500 วอน”', vi:'vd: “taxi 200 baht” · “cửa hàng tiện lợi 4500 won”', es:'ej. “taxi 200 baht” · “tienda 4500 won”', ru:'например «такси 200 бат» · «магазин 4500 вон»'},
    voiceFail:{ko:'음성으로 듣지 못했어요 · 직접 입력해 주세요', en:'Could not hear the voice input · please type it', ja:'音声を聞き取れませんでした · 直接入力してください', zh:'没能听到语音 · 请手动输入', th:'ฟังเสียงไม่ได้ · กรุณาพิมพ์เอง', vi:'Không nghe được giọng nói · hãy nhập tay', es:'No se oyó la voz · escríbelo a mano', ru:'Не удалось услышать голосовой ввод · введите его'},
    manualSaved:{ko:'✏️ 직접 입력을 저장했어요', en:'✏️ Manual entry saved', ja:'✏️ 手入力を保存しました', zh:'✏️ 已保存手动输入', th:'✏️ บันทึกการกรอกเองแล้ว', vi:'✏️ Đã lưu mục nhập tay', es:'✏️ Entrada manual guardada', ru:'✏️ Ручной ввод сохранен.'},
    manualNeed:{ko:'이름과 금액을 적어 주세요', en:'Please enter a title and amount', ja:'名前と金額を入力してください', zh:'请填写名称和金额', th:'กรุณากรอกชื่อและจำนวนเงิน', vi:'Hãy nhập tên và số tiền', es:'Escribe un nombre y un importe', ru:'Пожалуйста, введите название и сумму'},
    manualCur:{ko:'통화', en:'Currency', ja:'通貨', zh:'货币', th:'สกุลเงิน', vi:'Tiền tệ', es:'Moneda', ru:'Валюта'},
    fromManual:{ko:'✏️ 직접 입력', en:'✏️ Manual', ja:'✏️ 手入力', zh:'✏️ 手动输入', th:'✏️ กรอกเอง', vi:'✏️ Nhập tay', es:'✏️ Manual', ru:'✏️ Руководство'},
    fromTotal:{ko:'📋 총주문', en:'📋 All orders', ja:'📋 注文合計', zh:'📋 总订单', th:'📋 ยอดสั่งทั้งหมด', vi:'📋 Tổng đơn', es:'📋 Pedido total', ru:'📋 Все заказы'},
    lensBtn:{ko:'구글 렌즈로 같은 제품 찾기', en:'Find the same item with Google Lens', ja:'Google レンズで同じ商品を探す', zh:'用谷歌镜头找同款商品', th:'ค้นหาสินค้าเดียวกันด้วย Google Lens', vi:'Tìm sản phẩm giống bằng Google Lens', es:'Buscar el mismo producto con Google Lens', ru:'Найдите тот же объект с помощью Google Lens'},
    lensNeed:{ko:'📷 먼저 물건·가격표 사진을 찍거나 골라 주세요', en:'📷 Take or pick a photo of the item or price tag first', ja:'📷 先に商品・値札の写真を撮るか選んでください', zh:'📷 请先拍下或选择商品·价签照片', th:'📷 ถ่ายหรือเลือกภาพสินค้า/ป้ายราคาก่อน', vi:'📷 Hãy chụp hoặc chọn ảnh món đồ/bảng giá trước', es:'📷 Primero haz o elige una foto del producto o etiqueta', ru:'📷 Сначала сфотографируйте товар или ценник.'},
    guideTitle:{ko:'💸 가격 판정 안내', en:'💸 How the verdict works', ja:'💸 価格判定の目安', zh:'💸 价格判断说明', th:'💸 คำอธิบายผลตัดสินราคา', vi:'💸 Cách đọc kết quả giá', es:'💸 Cómo leer el veredicto', ru:'💸 Как работает приговор'},
    guideOk:{ko:'🟢 적정가 — 현지 보통 가격이에요', en:'🟢 Fair price — the normal local price', ja:'🟢 適正価格 — 現地の普通の値段', zh:'🟢 合理价 — 当地正常价格', th:'🟢 ราคาเหมาะสม — ราคาปกติของท้องถิ่น', vi:'🟢 Giá hợp lý — giá bình thường tại địa phương', es:'🟢 Precio justo — el precio normal local', ru:'🟢 Справедливая цена — обычная местная цена.'},
    guideHigh:{ko:'🟡 약간 비쌈 — 조금 더 비싸요', en:'🟡 A bit high — a little above the usual', ja:'🟡 やや高い — 相場より少し高い', zh:'🟡 略贵 — 比通常稍贵', th:'🟡 แพงไปหน่อย — สูงกว่าปกติเล็กน้อย', vi:'🟡 Hơi cao — cao hơn giá thường một chút', es:'🟡 Algo caro — un poco por encima de lo habitual', ru:'🟡 Немного высоко — чуть выше обычного'},
    guideRip:{ko:'🔴 평균보다 많이 비쌈 — 보통 시세보다 꽤 비싸요', en:'🔴 Well above average — quite pricey vs. the usual rate', ja:'🔴 平均よりかなり高い — 相場よりだいぶ高い', zh:'🔴 比平均贵很多 — 明显高于通常价格', th:'🔴 แพงกว่าค่าเฉลี่ยมาก — แพงกว่าปกติอยู่มาก', vi:'🔴 Đắt hơn mức trung bình nhiều — cao hơn giá thường khá nhiều', es:'🔴 Bastante por encima de la media — mucho más caro de lo habitual', ru:'🔴 Значительно выше среднего — довольно дорого по сравнению с обычным тарифом.'},
    exLab:{ko:'👆 눌러서 바로 판정해 보기', en:'👆 Tap to try a verdict right away', ja:'👆 押してすぐ判定してみる', zh:'👆 点一下立即试试判断', th:'👆 แตะเพื่อลองตัดสินทันที', vi:'👆 Nhấn để thử phán giá ngay', es:'👆 Toca para probar un veredicto al instante', ru:'👆 Нажмите, чтобы сразу вынести вердикт'},
    ex1:{ko:'망고 120밧', en:'Mango 120 baht', ja:'マンゴー 120バーツ', zh:'芒果 120铢', th:'มะม่วง 120 บาท', vi:'Xoài 120 baht', es:'Mango 120 baht', ru:'Манго 120 бат'},
    ex2:{ko:'툭툭 10분 300밧', en:'Tuk-tuk 10 min 300 baht', ja:'トゥクトゥク 10分 300バーツ', zh:'嘟嘟车 10分钟 300铢', th:'ตุ๊กตุ๊ก 10 นาที 300 บาท', vi:'Tuk-tuk 10 phút 300 baht', es:'Tuk-tuk 10 min 300 baht', ru:'Тук-тук 10 минут 300 бат.'},
    ex3:{ko:'마사지 1시간 500밧', en:'Massage 1 hour 500 baht', ja:'マッサージ1時間 500バーツ', zh:'按摩1小时 500铢', th:'นวด 1 ชั่วโมง 500 บาท', vi:'Massage 1 giờ 500 baht', es:'Masaje 1 hora 500 baht', ru:'Массаж 1 час 500 бат.'},
    ex4:{ko:'코끼리 바지 250밧', en:'Elephant pants 250 baht', ja:'象パンツ 250バーツ', zh:'大象裤 250铢', th:'กางเกงช้าง 250 บาท', vi:'Quần voi 250 baht', es:'Pantalón de elefante 250 baht', ru:'Штаны со слоном 250 бат.'},
    sampLab:{ko:'미리 보기', en:'Preview', ja:'プレビュー', zh:'预览', th:'ตัวอย่าง', vi:'Xem trước', es:'Vista previa', ru:'Предварительный просмотр'},
    sampVerdict:{ko:'🟡 약간 비쌈', en:'🟡 A bit high', ja:'🟡 やや高い', zh:'🟡 略贵', th:'🟡 แพงไปหน่อย', vi:'🟡 Hơi cao', es:'🟡 Algo caro', ru:'🟡 Немного высоковато'},
    sampBody:{ko:'보통 60~100밧 · 흥정하거나 다른 곳을 보세요', en:'Usually 60–100 baht · bargain or try elsewhere', ja:'相場 60〜100バーツ · 交渉するか別の店へ', zh:'通常 60~100铢 · 请讲价或换一家', th:'ปกติ 60–100 บาท · ต่อราคาหรือลองที่อื่น', vi:'Thường 60–100 baht · hãy mặc cả hoặc qua chỗ khác', es:'Habitual 60–100 baht · regatea o prueba otro sitio', ru:'Обычно 60–100 бат · торгуйтесь или попробуйте в другом месте'},
    okBadge:{ko:'🟢 적정가', en:'🟢 Fair price', ja:'🟢 適正価格', zh:'🟢 合理价', th:'🟢 ราคาเหมาะสม', vi:'🟢 Giá hợp lý', es:'🟢 Precio justo', ru:'🟢 Честная цена'},
    highBadge:{ko:'🟡 약간 비쌈', en:'🟡 A bit high', ja:'🟡 やや高い', zh:'🟡 略贵', th:'🟡 แพงไปหน่อย', vi:'🟡 Hơi cao', es:'🟡 Algo caro', ru:'🟡 Немного высоковато'},
    ripBadge:{ko:'🔴 평균보다 많이 비쌈', en:'🔴 Well above average', ja:'🔴 平均よりかなり高い', zh:'🔴 比平均贵很多', th:'🔴 แพงกว่าค่าเฉลี่ยมาก', vi:'🔴 Đắt hơn mức trung bình nhiều', es:'🔴 Bastante por encima de la media', ru:'🔴Значительно выше среднего'},
    usual:{ko:'보통', en:'Usual', ja:'相場', zh:'通常', th:'ปกติ', vi:'Bình thường', es:'Habitual', ru:'Обычный'}
  };
  function v305Lang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';   /* v308: 내장 7개 국어 밖이면 영어로 */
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
      try{ var v305RB = { ko:'ko-KR', en:'en-US', ja:'ja-JP', zh:'zh-CN', th:'th-TH', vi:'vi-VN', es:'es-ES', ru:'ru-US' }; r.lang = v305RB[v305Lang()] || 'ko-KR'; }catch(e1){}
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
  /* v306 P0: DOM 을 실제로 바꿀 때만 쓰는 가드 — 같은 값을 다시 쓰면 MutationObserver 가 끝없이 재호출된다 */
  function v305SetText(el, tx){ if(!el) return false; tx = String(tx == null ? '' : tx); if(el.textContent === tx) return false; el.textContent = tx; return true; }
  function v305SetHidden(el, on){ if(!el) return false; on = !!on; if(!!el.hidden === on) return false; el.hidden = on; return true; }
  function v305SetDisabled(el, off){ if(!el) return false; off = !!off; if(!!el.disabled === off) return false; el.disabled = off; return true; }
  function v305SetVerdictCls(el, cls){
    try{
      if(!el || !el.classList) return false;
      var all = ['v305ok','v305high','v305rip'], want = cls ? ('v305' + cls) : '';
      var ch = false;
      for(var i = 0; i < all.length; i++){
        var has = el.classList.contains(all[i]);
        if(all[i] === want){ if(!has){ el.classList.add(all[i]); ch = true; } }
        else if(has){ el.classList.remove(all[i]); ch = true; }
      }
      return ch;
    }catch(e){ return false; }
  }
  function v305RipoffColors(){
    var doc = document;
    var r = null;
    try{ r = JSON.parse(localStorage.getItem('jb_last_receipt_v1') || 'null'); }catch(e0){ r = null; }
    var ent = r ? v305NormFind(r) : null, map = v305NormNameMap(ent), cur = String((ent && ent.cur) || (r && r.cur) || '').toUpperCase();
    var rows = doc.querySelectorAll ? doc.querySelectorAll('#v186RcpRows li[data-i]') : [];
    for(var i = 0; i < rows.length; i++){
      var li = rows[i], bd = li.querySelector ? li.querySelector('.v210nb') : null;
      if(!bd) continue;
      var vb = '';
      try{ vb = (String(bd.className || '').indexOf('rip') >= 0) ? 'rip' : ((String(bd.className || '').indexOf('high') >= 0) ? 'high' : ((String(bd.className || '').indexOf('ok') >= 0) ? 'ok' : '')); }catch(e1){ vb = ''; }
      var n = map[String(li.getAttribute('data-i'))];
      if(bd.hidden || !vb){ v305SetVerdictCls(li, ''); continue; }
      v305SetVerdictCls(li, vb);
      v305SetText(bd, v305BadgeLab(vb) + v305RangeTx(n, cur));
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
      v305SetVerdictCls(ql, rtot === 1 ? 'ok' : (rtot === 2 ? 'high' : (rtot === 3 ? 'rip' : '')));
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
      var mb = ml.querySelector ? ml.querySelector('.v305mb') : null;
      if(hitv && hitv !== 'na'){
        v305SetVerdictCls(ml, hitv);
        if(!mb && document.createElement){ mb = document.createElement('span'); mb.className = 'v305mb v305nb'; ml.appendChild(mb); }
        if(mb) v305SetText(mb, v305BadgeLab(hitv));
      } else { v305SetVerdictCls(ml, ''); if(mb && mb.parentNode){ mb.parentNode.removeChild(mb); } }
    }
    // 주문 합계 색 — 항목 판정 합으로
    var mtot = doc.getElementById('v186MenuTot');
    if(mtot){
      var mtgt = '';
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
          mtgt = (tv <= hS * 1.05) ? 'ok' : ((tv <= hS * 1.35) ? 'high' : 'rip');
        }
      }
      v305SetVerdictCls(mtot, mtgt);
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
    for(var id in map){ if(Object.prototype.hasOwnProperty.call(map, id)){ var e = v305El(id); if(e) v305SetText(e, v305T(map[id])); } }
    var lb = v305El('v305LensBtn'); if(lb) v305SetText(lb, v305T('lensBtn'));
    var chips = v305El('v305Chips');
    if(chips && chips.children){
      for(var i = 0; i < chips.children.length; i++){ var c = chips.children[i]; if(c && c.getAttribute && c.getAttribute('data-v305-ex')) v305SetText(c, v305T('ex' + c.getAttribute('data-v305-ex'))); }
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
      if(empty) v305SetHidden(empty, !!(vdOn || ansTx !== '' || imgOn || running));
      var sp = v305El('ripoffSpeakBtn'), st = v305El('ripoffStopBtn');
      if(sp){ v305SetHidden(sp, !hasAnswer); v305SetDisabled(sp, !hasAnswer); }
      if(st){ v305SetHidden(st, !hasAnswer); v305SetDisabled(st, !hasAnswer); }
      var lens = v305El('v305LensBtn');
      if(lens){ try{ var v305lcls = 'v305lens' + (imgOn ? ' on' : ''); if(lens.className !== v305lcls) lens.className = v305lcls; }catch(e0){} }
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
  /* v306 P0: v305Observer 무한 MutationObserver 루프 수정 —
       v305RipoffPaint() 가 DOM 을 고치면 finally 에서 v305RipoffBusy 가 먼저 풀린 뒤 콜백이 다시 불려
       첫 프레임을 그리기 전에 마이크로태스크가 끝없이 돌며 화면이 멈추던 문제.
       → 콜백에서 disconnect() 로 관찰을 먼저 끊고, setTimeout 디바운스로 paint 한 번만 돌린 뒤 finally 에서 다시 연결한다. */
  var v305ObsMo = null, v305ObsTargets = null, v305ObsOpts = null, v305ObsTimer = 0, v305ObsOn = false;
  function v305ObsConnect(){
    if(!v305ObsMo || !v305ObsTargets) return false;
    try{
      for(var i = 0; i < v305ObsTargets.length; i++) v305ObsMo.observe(v305ObsTargets[i], v305ObsOpts[i]);
      v305ObsOn = true;
      return true;
    }catch(e){ v305ObsOn = false; return false; }
  }
  function v305Observer(){
    try{
      if(typeof MutationObserver !== 'function' || typeof document === 'undefined') return false;
      if(v305ObsMo) return true;
      var root = document.getElementById('aiModal') ? document.getElementById('aiModal').parentNode : document.body;
      if(!root) return false;
      var targets = ['ripoffModal', 'v186RipoffPane', 'ripoffPanePrice', 'ripoffAns', 'ripoffVerdict', 'ripoffImg', 'v186RcpRows', 'v186MenuRows'];
      v305ObsTargets = []; v305ObsOpts = [];
      for(var i = 0; i < targets.length; i++){
        var el = document.getElementById(targets[i]);
        if(el){
          v305ObsTargets.push(el);
          v305ObsOpts.push({ attributes:true, attributeFilter:['hidden','class','style'], childList:true, subtree:(targets[i] === 'ripoffPanePrice' || targets[i] === 'v186RcpRows' || targets[i] === 'v186MenuRows') });
        }
      }
      if(!v305ObsTargets.length) return false;
      v305ObsMo = new MutationObserver(function(){
        try{ if(v305ObsMo && v305ObsOn){ v305ObsMo.disconnect(); v305ObsOn = false; } }catch(e0){}
        if(v305ObsTimer) return;
        v305ObsTimer = setTimeout(function(){
          v305ObsTimer = 0;
          try{ if(!v305RipoffBusy) v305RipoffPaint(); }catch(e1){}
          try{ v305ObsConnect(); }catch(e2){}
        }, 16);
      });
      v305ObsConnect();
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
        observer:function(){ return { on:v305ObsOn, pending:!!v305ObsTimer, targets:v305ObsTargets ? v305ObsTargets.length : 0, mo:!!v305ObsMo }; },
        observerRun:function(){ if(v305ObsTimer){ clearTimeout(v305ObsTimer); v305ObsTimer = 0; } try{ if(!v305RipoffBusy) v305RipoffPaint(); }catch(e){} try{ v305ObsConnect(); }catch(e2){} return true; },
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

  /* =====================================================================
     v306 🤝 동행·번개 실시간 채팅 · 📷 QR 안전 스캔 퀵앱 · 🗣️ AI 튜터 유니코드/음성인식
       · 🤝 동행·번개 — v286 준비 패키지(meet-chat.js + chat.html) 실시간 채팅
           · 앱: #v276IcoMeet 클릭을 가로채 실시간 채팅 패널(#v306MeetModal)을 연다 ("준비 중" 배지 숨김)
           · 방 목록 GET /meet/rooms?city=&kind= · 방 만들기/입장은 https://june-bee.pages.dev/chat
           · 도시 자동: window.v291.commFilterCity() (📍 GPS / ✈️ 호텔·항공권 도시 / 🌐 전체)
       · 📷 QR 안전 스캔 — 식당 메뉴판·전자입국·티켓 QR 검사 · 결제용 이체 QR 은 검사 대상 제외 안내
           · http(s) QR → v279 주소 판독(공식·대행·피싱·단축) 모달
           · 000201… (EMVCo) · promptpay/khqr/paynow/duitnow/qris/upi → 💸 결제·이체용 QR 주의
           · WIFI: · tel: · sms: · javascript: · 일반 글자(티켓·입국 QR) → 안내 카드
       · 🗣️ AI 튜터 — window.v306Unesc(\uXXXX 디코더) + 음성인식 칩(✨ 정밀 음성인식 / 🎤 기본 음성인식)
     tests/v306_meet_qr_drawer_photo_tutor.py 가 이 블록을 그대로 실행해 검사한다.
     ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function v306Lang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';   /* v308: 내장 7개 국어 밖이면 영어로 */
    return l;
  }
  var V306_I18N = {
    meetTitle:{ko:'🤝 동행·번개 실시간 채팅', en:'🤝 Meetups · live chat', ja:'🤝 同行・出会い リアルタイムチャット', zh:'🤝 同行·约伴 实时聊天', th:'🤝 เดินทางด้วยกัน · แชทสด', vi:'🤝 Đồng hành · trò chuyện trực tiếp', es:'🤝 Compañeros · chat en vivo', ru:'🤝 Встречи · чат'},
    meetLead:{ko:'같은 도시 여행자와 실시간으로 이야기해요 · 방은 24시간 뒤 자동 삭제', en:'Chat live with travelers in the same city · rooms are deleted automatically after 24 hours', ja:'同じ都市の旅行者とリアルタイムで話せます · 部屋は24時間後に自動削除', zh:'与同一城市的旅行者实时聊天 · 房间24小时后自动删除', th:'คุยกับนักเดินทางในเมืองเดียวกันแบบเรียลไทม์ · ห้องจะถูกลบอัตโนมัติหลัง 24 ชั่วโมง', vi:'Trò chuyện trực tiếp với du khách cùng thành phố · phòng tự động xóa sau 24 giờ', es:'Chatea en vivo con viajeros de la misma ciudad · las salas se borran solas a las 24 horas', ru:'Общайтесь в прямом эфире с путешественниками в том же городе · номера автоматически удаляются через 24 часа'},
    meetRule:{ko:'⚠️ 전화번호·카톡·계좌 금지 · 사람 많은 공공장소에서 만나세요', en:'⚠️ No phone numbers, KakaoTalk or bank accounts · meet in busy public places', ja:'⚠️ 電話番号・KakaoTalk・口座は禁止 · 人の多い公共の場所で会いましょう', zh:'⚠️ 禁止电话号码、KakaoTalk、银行账号 · 请在人多公共场所见面', th:'⚠️ ห้ามใส่เบอร์โทร · KakaoTalk · เลขบัญชี · นัดพบในที่สาธารณะที่มีคนเยอะ', vi:'⚠️ Không ghi số điện thoại, KakaoTalk hay số tài khoản · hãy gặp ở nơi công cộng đông người', es:'⚠️ Nada de teléfonos, KakaoTalk ni cuentas bancarias · queda en lugares públicos concurridos', ru:'⚠️ Никаких номеров телефонов, KakaoTalk или банковских счетов · встречайтесь в оживленных общественных местах.'},
    meetCityNow:{ko:'📍 지금 보기: {c}', en:'📍 Showing: {c}', ja:'📍 表示中: {c}', zh:'📍 当前：{c}', th:'📍 กำลังดู: {c}', vi:'📍 Đang xem: {c}', es:'📍 Viendo: {c}', ru:'📍Показано: {c}'},
    meetCityAll:{ko:'🌐 전체 도시', en:'🌐 All cities', ja:'🌐 すべての都市', zh:'🌐 全部城市', th:'🌐 ทุกเมือง', vi:'🌐 Tất cả thành phố', es:'🌐 Todas las ciudades', ru:'🌐 Все города'},
    meetCityAuto:{ko:'📍 내 도시', en:'📍 My city', ja:'📍 自分の都市', zh:'📍 我的城市', th:'📍 เมืองของฉัน', vi:'📍 Thành phố của tôi', es:'📍 Mi ciudad', ru:'📍Мой город'},
    meetRefresh:{ko:'🔄 새로고침', en:'🔄 Refresh', ja:'🔄 更新', zh:'🔄 刷新', th:'🔄 รีเฟรช', vi:'🔄 Làm mới', es:'🔄 Actualizar', ru:'🔄 Обновить'},
    meetCreate:{ko:'＋ 방 만들기', en:'＋ Create room', ja:'＋ 部屋を作る', zh:'＋ 创建房间', th:'＋ สร้างห้อง', vi:'＋ Tạo phòng', es:'＋ Crear sala', ru:'＋ Создать комнату'},
    meetKindAll:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todos', ru:'Все'},
    meetKindMeet:{ko:'🤝 동행', en:'🤝 Meetup', ja:'🤝 同行', zh:'🤝 同行', th:'🤝 เดินทางด้วยกัน', vi:'🤝 Đồng hành', es:'🤝 Compañero', ru:'🤝 Встреча'},
    meetKindFlash:{ko:'⚡ 번개', en:'⚡ Flash', ja:'⚡ 即会い', zh:'⚡ 闪约', th:'⚡ นัดด่วน', vi:'⚡ Gặp gấp', es:'⚡ Quedada rápida', ru:'⚡ Флэш'},
    meetEmpty:{ko:'아직 열린 방이 없어요 · 첫 방을 만들어 보세요', en:'No open rooms yet · create the first one', ja:'まだ開いている部屋はありません · 最初の部屋を作ってみましょう', zh:'还没有开放的房间 · 来创建第一个吧', th:'ยังไม่มีห้องที่เปิดอยู่ · ลองสร้างห้องแรกดู', vi:'Chưa có phòng nào · hãy tạo phòng đầu tiên', es:'Aún no hay salas abiertas · crea la primera', ru:'Свободных комнат пока нет · создайте первую'},
    meetLoading:{ko:'방을 불러오는 중…', en:'Loading rooms…', ja:'部屋を読み込み中…', zh:'正在加载房间…', th:'กำลังโหลดห้อง…', vi:'Đang tải phòng…', es:'Cargando salas…', ru:'Загрузка номеров…'},
    meetErr:{ko:'방 목록을 불러오지 못했어요 · 잠시 후 다시 시도해 주세요', en:'Could not load rooms · please try again shortly', ja:'部屋リストを読み込めません · しばらくしてから再試行してください', zh:'无法加载房间列表 · 请稍后重试', th:'โหลดรายการห้องไม่ได้ · โปรดลองใหม่ภายหลัง', vi:'Không tải được danh sách phòng · hãy thử lại sau', es:'No se pudieron cargar las salas · inténtalo de nuevo en un momento', ru:'Не удалось загрузить комнаты · повторите попытку позже.'},
    meetLeft:{ko:'⏳ {t} 뒤 삭제', en:'⏳ Deletes in {t}', ja:'⏳ {t}後に削除', zh:'⏳ {t}后删除', th:'⏳ ลบในอีก {t}', vi:'⏳ Xóa sau {t}', es:'⏳ Se borra en {t}', ru:'⏳ Удаляет через {t}'},
    meetLeftH:{ko:'{h}시간', en:'{h}h', ja:'{h}時間', zh:'{h}小时', th:'{h} ชม.', vi:'{h} giờ', es:'{h} h', ru:'{h}ч'},
    meetLeftM:{ko:'{m}분', en:'{m}m', ja:'{m}分', zh:'{m}分钟', th:'{m} นาที', vi:'{m} phút', es:'{m} min', ru:'{m}м'},
    meetGenderAll:{ko:'누구나', en:'Everyone', ja:'誰でも', zh:'所有人', th:'ทุกคน', vi:'Mọi người', es:'Todos', ru:'Каждый'},
    meetGenderFemale:{ko:'👩 여성만', en:'👩 Women only', ja:'👩 女性のみ', zh:'👩 仅女性', th:'👩 เฉพาะผู้หญิง', vi:'👩 Chỉ nữ', es:'👩 Solo mujeres', ru:'👩Только для женщин'},
    meetGenderMale:{ko:'👨 남성만', en:'👨 Men only', ja:'👨 男性のみ', zh:'👨 仅男性', th:'👨 เฉพาะผู้ชาย', vi:'👨 Chỉ nam', es:'👨 Solo hombres', ru:'👨Только для мужчин'},
    meetNote:{ko:'방을 만들거나 들어가면 실시간 채팅 화면이 열려요 · 닉네임·성별·사진은 그 화면에서 정해요', en:'Create or enter a room and the live chat opens · set your nickname, gender and photo there', ja:'部屋を作るか入るとリアルタイムチャットが開きます · ニックネーム・性別・写真はそこで設定', zh:'创建或进入房间后会打开实时聊天 · 昵称、性别、照片在那里设置', th:'สร้างหรือเข้าห้องแล้วหน้าจอแชทสดจะเปิดขึ้น · ตั้งชื่อเล่น เพศ และรูปภาพได้ที่นั่น', vi:'Tạo hoặc vào phòng để mở màn hình trò chuyện trực tiếp · đặt biệt danh, giới tính, ảnh tại đó', es:'Al crear o entrar en una sala se abre el chat en vivo · elige allí tu apodo, sexo y foto', ru:'Создайте или войдите в комнату и откроется чат · укажите там свой никнейм, пол и фото'},
    meetClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    meetAria:{ko:'동행·번개 실시간 채팅', en:'Meetups live chat', ja:'同行・出会い リアルタイムチャット', zh:'同行·约伴 实时聊天', th:'แชทสดเดินทางด้วยกัน', vi:'Trò chuyện trực tiếp đồng hành', es:'Chat en vivo de compañeros', ru:'Встречи в живом чате'},
    meetOpenRoom:{ko:'이 방에 들어가 채팅하기', en:'Enter this room and chat', ja:'この部屋に入ってチャットする', zh:'进入这个房间聊天', th:'เข้าห้องนี้แล้วแชท', vi:'Vào phòng này và trò chuyện', es:'Entrar en esta sala y chatear', ru:'Войдите в эту комнату и пообщайтесь'},
    qrTitle:{ko:'📷 QR 안전 스캔', en:'📷 QR safety scan', ja:'📷 QR安全スキャン', zh:'📷 QR安全扫描', th:'📷 สแกน QR อย่างปลอดภัย', vi:'📷 Quét QR an toàn', es:'📷 Escaneo QR seguro', ru:'📷 QR-сканирование безопасности'},
    qrLead:{ko:'식당 메뉴판·전자입국·티켓 QR을 검사해요 · 결제용 이체 QR은 검사 대상이 아니에요', en:'Checks restaurant menu, e-arrival and ticket QR codes · payment/transfer QR codes are excluded', ja:'レストランのメニュー・電子入国・チケットのQRを検査します · 決済用の送金QRは対象外です', zh:'检查餐厅菜单、电子入境、门票二维码 · 支付转账二维码不在检查范围', th:'ตรวจ QR เมนูร้านอาหาร · เข้าเมืองอิเล็กทรอนิกส์ · ตั๋ว · QR ชำระเงิน/โอนเงินไม่อยู่ในขอบเขตการตรวจ', vi:'Kiểm tra QR thực đơn nhà hàng, nhập cảnh điện tử, vé · QR thanh toán/chuyển khoản không thuộc phạm vi kiểm tra', es:'Revisa códigos QR de menús de restaurante, e-llegada y billetes · los QR de pago/transferencia quedan fuera', ru:'Проверяет меню ресторана, QR-коды электронного прибытия и билетов · QR-коды оплаты/перевода исключены'},
    qrCam:{ko:'📷 카메라로 QR 찍기', en:'📷 Take a QR photo', ja:'📷 カメラでQRを撮る', zh:'📷 用相机拍QR', th:'📷 ถ่ายรูป QR ด้วยกล้อง', vi:'📷 Chụp ảnh QR', es:'📷 Tomar foto del QR', ru:'📷 Сделайте QR-фото'},
    qrAlbum:{ko:'🖼️ 앨범에서 QR 사진 고르기', en:'🖼️ Pick a QR photo from album', ja:'🖼️ アルバムからQR写真を選ぶ', zh:'🖼️ 从相册选择QR照片', th:'🖼️ เลือกรูป QR จากอัลบั้ม', vi:'🖼️ Chọn ảnh QR từ thư viện', es:'🖼️ Elegir foto de QR del álbum', ru:'🖼️ Выберите QR-фото из альбома.'},
    qrPastePh:{ko:'QR 내용을 직접 붙여넣어 검사', en:'Paste QR content to check directly', ja:'QRの内容を貼り付けて検査', zh:'直接粘贴QR内容检查', th:'วางเนื้อหา QR เพื่อตรวจสอบโดยตรง', vi:'Dán nội dung QR để kiểm tra trực tiếp', es:'Pega el contenido del QR para comprobarlo', ru:'Вставьте QR-содержимое, чтобы проверить напрямую'},
    qrPasteBtn:{ko:'🔍 검사', en:'🔍 Check', ja:'🔍 検査', zh:'🔍 检测', th:'🔍 ตรวจ', vi:'🔍 Kiểm tra', es:'🔍 Revisar', ru:'🔍Проверить'},
    qrScanning:{ko:'QR을 읽는 중…', en:'Reading the QR…', ja:'QRを読み取り中…', zh:'正在读取QR…', th:'กำลังอ่าน QR…', vi:'Đang đọc QR…', es:'Leyendo el QR…', ru:'Чтение QR…'},
    qrNoQr:{ko:'QR을 찾지 못했어요 · QR이 크게 보이게 다시 찍어 주세요', en:'No QR found · take the photo again with the QR large and clear', ja:'QRが見つかりません · QRが大きく映るように撮り直してください', zh:'没有识别到QR · 请让QR更大更清楚地重拍', th:'ไม่พบ QR · ถ่ายใหม่ให้ QR ใหญ่และชัดขึ้น', vi:'Không tìm thấy QR · hãy chụp lại cho QR to và rõ hơn', es:'No se encontró ningún QR · repite la foto con el QR grande y nítido', ru:'QR-код не найден · сделайте снимок еще раз, используя большой и четкий QR-код.'},
    qrNoScan:{ko:'이 기기에서는 QR 사진 읽기를 쓸 수 없어요 · QR 내용을 직접 붙여넣어 주세요', en:'QR photo reading is unavailable on this device · paste the QR content instead', ja:'この端末ではQR写真の読み取りが使えません · QRの内容を貼り付けてください', zh:'此设备无法读取QR照片 · 请粘贴QR内容', th:'อุปกรณ์นี้ไม่สามารถอ่าน QR จากรูปได้ · กรุณาวางเนื้อหา QR', vi:'Thiết bị này không đọc được QR từ ảnh · hãy dán nội dung QR', es:'En este dispositivo no se pueden leer QR de fotos · pega el contenido del QR', ru:'Чтение QR-фотографий недоступно на этом устройстве · вместо этого вставьте QR-содержимое'},
    qrResUrl:{ko:'🔗 주소(URL) QR이에요 — 주소 판독 결과를 확인하세요', en:'🔗 This is a web address (URL) QR — check the link verdict', ja:'🔗 URLのQRです — 住所判定の結果を確認してください', zh:'🔗 这是网址(URL) QR — 请查看地址检测结果', th:'🔗 นี่คือ QR ที่อยู่ (URL) — โปรดดูผลตรวจลิงก์', vi:'🔗 Đây là QR địa chỉ (URL) — hãy xem kết quả kiểm tra liên kết', es:'🔗 Es un QR de dirección (URL) · consulta el resultado del enlace', ru:'🔗 Это веб-адрес (URL) QR — проверьте вердикт по ссылке'},
    qrResPayment:{ko:'💸 결제·이체용 QR로 보여요', en:'💸 Looks like a payment/transfer QR', ja:'💸 決済・送金用のQRのようです', zh:'💸 看起来是支付·转账用的QR', th:'💸 ดูเหมือนเป็น QR สำหรับชำระเงิน/โอนเงิน', vi:'💸 Có vẻ là QR thanh toán/chuyển khoản', es:'💸 Parece un QR de pago/transferencia', ru:'💸 Похоже на QR-код платежа/перевода.'},
    qrAdvPayment:{ko:'이 QR은 검사 대상에서 제외되는 결제·이체용 QR이에요. 돈을 보내기 전에 받는 사람과 금액을 꼭 확인하고, 모르는 사람이 보낸 QR은 절대 결제하지 마세요.', en:'This is a payment/transfer QR and is excluded from the scan check. Always confirm the recipient and amount before paying, and never pay a QR sent by a stranger.', ja:'これは検査対象外の決済・送金用QRです。送金前に受取人と金額を必ず確認し、知らない人から送られたQRでは絶対に支払わないでください。', zh:'这是不在检查范围内的支付·转账二维码。付款前务必确认收款人和金额，绝对不要给陌生人发来的二维码付款。', th:'นี่คือ QR สำหรับชำระเงิน/โอนเงินซึ่งไม่อยู่ในขอบเขตการตรวจ ตรวจสอบผู้รับและจำนวนเงินก่อนโอน และอย่าจ่ายเงินให้ QR ที่คนแปลกหน้าส่งมาเด็ดขาด', vi:'Đây là QR thanh toán/chuyển khoản, không thuộc phạm vi kiểm tra. Hãy luôn xác nhận người nhận và số tiền trước khi trả, và tuyệt đối không thanh toán QR do người lạ gửi.', es:'Es un QR de pago/transferencia y queda fuera de la comprobación. Confirma siempre el destinatario y el importe antes de pagar y nunca pagues un QR enviado por un desconocido.', ru:'Это QR-код платежа/перевода, который исключен из проверки сканирования. Всегда подтверждайте получателя и сумму перед оплатой и никогда не оплачивайте QR-код, отправленный незнакомцем.'},
    qrResWifi:{ko:'📶 Wi-Fi 연결 QR이에요', en:'📶 This is a Wi-Fi connection QR', ja:'📶 Wi-Fi接続のQRです', zh:'📶 这是Wi-Fi连接QR', th:'📶 นี่คือ QR เชื่อมต่อ Wi-Fi', vi:'📶 Đây là QR kết nối Wi-Fi', es:'📶 Es un QR de conexión Wi-Fi', ru:'📶 Это QR-соединение Wi-Fi.'},
    qrAdvWifi:{ko:'인터넷 주소가 아니라 검사할 링크가 없어요. 공식 매장·숙소의 Wi-Fi인지 먼저 확인하세요.', en:'It is not a web address, so there is no link to check. Confirm it is the Wi-Fi of the official shop or accommodation first.', ja:'ウェブ住所ではないため検査するリンクがありません。公式の店・宿のWi-Fiか先に確認してください。', zh:'不是网址，没有可检测的链接。请先确认是否为正式店铺·住宿的Wi-Fi。', th:'ไม่ใช่ที่อยู่เว็บจึงไม่มีลิงก์ให้ตรวจ ตรวจสอบก่อนว่าเป็น Wi-Fi ของร้านหรือที่พักทางการ', vi:'Đây không phải địa chỉ web nên không có liên kết để kiểm tra. Hãy xác nhận đây là Wi-Fi của cửa hàng hoặc chỗ ở chính thức.', es:'No es una dirección web, así que no hay enlace que comprobar. Confirma primero que es el Wi-Fi del comercio o alojamiento oficial.', ru:'Это не веб-адрес, поэтому нет ссылки для проверки. Сначала подтвердите, что это Wi-Fi официального магазина или места проживания.'},
    qrResScheme:{ko:'⚠️ 앱 전용 주소예요', en:'⚠️ This is an app-only address', ja:'⚠️ アプリ専用の住所です', zh:'⚠️ 这是应用专用地址', th:'⚠️ นี่คือที่อยู่สำหรับแอปโดยเฉพาะ', vi:'⚠️ Đây là địa chỉ riêng cho ứng dụng', es:'⚠️ Es una dirección solo para apps', ru:'⚠️ Это адрес только для приложения.'},
    qrAdvScheme:{ko:'http·https 웹 주소가 아니라 앱을 여는 주소예요 — 신뢰할 수 있는 곳이 아니면 열지 마세요.', en:'It is not an http/https web address but an address that opens an app — do not open it unless you trust the source.', ja:'http・httpsのウェブ住所ではなくアプリを開く住所です — 信頼できる出所でなければ開かないでください。', zh:'不是 http/https 网址，而是打开应用的地址 — 来源不可信就不要打开。', th:'ไม่ใช่ที่อยู่เว็บ http/https แต่เป็นที่อยู่ที่เปิดแอป — อย่าเปิดหากไม่ใช่แหล่งที่เชื่อถือได้', vi:'Không phải địa chỉ web http/https mà là địa chỉ mở ứng dụng — đừng mở nếu không tin nguồn.', es:'No es una dirección web http/https, sino una que abre una app: no la abras si no confías en el origen.', ru:'Это не веб-адрес http/https, а адрес, по которому открывается приложение — не открывайте его, если не доверяете источнику.'},
    qrResDanger:{ko:'🚨 위험한 QR이에요', en:'🚨 Dangerous QR', ja:'🚨 危険なQRです', zh:'🚨 危险的QR', th:'🚨 QR อันตราย', vi:'🚨 QR nguy hiểm', es:'🚨 QR peligroso', ru:'🚨 Опасный QR-код'},
    qrAdvDanger:{ko:'javascript·data 같은 위험한 주소예요 — 열지 마세요.', en:'It is a dangerous address such as javascript or data — do not open it.', ja:'javascript・data などの危険な住所です — 開かないでください。', zh:'这是 javascript、data 等危险地址 — 请勿打开。', th:'เป็นที่อยู่อันตราย seperti javascript หรือ data — อย่าเปิด', vi:'Đây là địa chỉ nguy hiểm như javascript hoặc data — đừng mở.', es:'Es una dirección peligrosa como javascript o data: no la abras.', ru:'Это опасный адрес, например, JavaScript или данные — не открывайте его.'},
    qrResText:{ko:'✅ 안내·티켓·메뉴판 QR로 보여요', en:'✅ Looks like an info, ticket or menu QR', ja:'✅ 案内・チケット・メニューのQRのようです', zh:'✅ 看起来是说明·门票·菜单QR', th:'✅ ดูเหมือนเป็น QR ข้อมูล · ตั๋ว · เมนู', vi:'✅ Có vẻ là QR thông tin, vé hoặc thực đơn', es:'✅ Parece un QR de información, billete o menú', ru:'✅ Выглядит как информация, билет или QR-меню.'},
    qrAdvText:{ko:'인터넷 주소가 아니라 검사할 링크가 없어요. 내용이 맞는지만 확인하고, 개인정보가 담겨 있으면 남에게 공유하지 마세요.', en:'It is not a web address, so there is no link to check. Just confirm the content is right, and do not share it if it contains personal data.', ja:'ウェブ住所ではないため検査するリンクがありません。内容が合っているかだけ確認し、個人情報が入っていれば他人に共有しないでください。', zh:'不是网址，没有可检测的链接。只需确认内容是否正确，若含个人信息请不要分享给他人。', th:'ไม่ใช่ที่อยู่เว็บจึงไม่มีลิงก์ให้ตรวจ เพียงตรวจสอบว่าเนื้อหาถูกต้อง และหากมีข้อมูลส่วนตัวอย่าแชร์ให้ผู้อื่น', vi:'Đây không phải địa chỉ web nên không có liên kết để kiểm tra. Chỉ cần xác nhận nội dung đúng, và đừng chia sẻ nếu chứa thông tin cá nhân.', es:'No es una dirección web, así que no hay enlace que comprobar. Solo confirma que el contenido es correcto y no lo compartas si contiene datos personales.', ru:'Это не веб-адрес, поэтому нет ссылки для проверки. Просто подтвердите, что контент верен, и не делитесь им, если он содержит личные данные.'},
    qrContent:{ko:'QR 내용', en:'QR content', ja:'QRの内容', zh:'QR内容', th:'เนื้อหา QR', vi:'Nội dung QR', es:'Contenido del QR', ru:'QR-контент'},
    qrClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    tutorPrecise:{ko:'✨ 정밀 음성인식', en:'✨ Precision voice', ja:'✨ 精密音声認識', zh:'✨ 精准语音识别', th:'✨ การรู้จำเสียงความแม่นยำสูง', vi:'✨ Nhận dạng giọng nói chính xác', es:'✨ Voz de precisión', ru:'✨ Точный голос'},
    tutorBasic:{ko:'🎤 기본 음성인식', en:'🎤 Basic voice', ja:'🎤 基本音声認識', zh:'🎤 基本语音识别', th:'🎤 การรู้จำเสียงพื้นฐาน', vi:'🎤 Nhận dạng giọng nói cơ bản', es:'🎤 Voz básica', ru:'🎤 Основной голос'},
    tutorAria:{ko:'음성인식 방식', en:'Voice recognition mode', ja:'音声認識の方式', zh:'语音识别方式', th:'โหมดการรู้จำเสียง', vi:'Chế độ nhận dạng giọng nói', es:'Modo de reconocimiento de voz', ru:'Режим распознавания голоса'}
  };
  function v306T(k, vars){
    var row = V306_I18N[k] || {}, l = v306Lang(), s = row[l];
    if(s == null || s === '') s = row.ko;
    if(s == null) s = String(k);
    if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
    return s;
  }
  function v306Esc(x){ return String(x == null ? '' : x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function v306El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v306Toast(m){
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return true; } }catch(e0){}
    try{ if(typeof toast === 'function'){ toast(m); return true; } }catch(e1){}
    return false;
  }

  /* ===== \uXXXX 유니코드 디코더 (`\ud55c\uad6d\uc5b4` → 한국어) — AI 튜터 응답·프롬프트·화면 공용 ===== */
  function v306Unesc(s){
    var t = String(s == null ? '' : s);
    for(var i = 0; i < 3 && t.indexOf('\\u') >= 0; i++){
      var n = t.replace(/\\u([0-9a-fA-F]{4})/g, function(m, h){ return String.fromCharCode(parseInt(h, 16)); });
      if(n === t) break;
      t = n;
    }
    return t;
  }
  try{ if(typeof window !== 'undefined') window.v306Unesc = v306Unesc; }catch(eUn){}

  /* ===== 🤝 동행·번개 실시간 채팅 ===== */
  var V306_MEET_API = 'https://june-bee-ai.junseongwon544.workers.dev/meet';
  var V306_WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var V306_CHAT_URL = 'https://june-bee.pages.dev/chat';
  function v306MeetCity(){
    try{ if(window.v291 && typeof window.v291.commFilterCity === 'function') return String(window.v291.commFilterCity() || '').trim(); }catch(e){}
    return '';
  }
  function v306MeetNick(){
    try{ if(window.jb276 && typeof window.jb276.nickLoad === 'function') return String(window.jb276.nickLoad() || '').trim(); }catch(e){}
    return '';
  }
  function v347OpMode(){
    /* v349 🔐 release 빌드에선 sessionStorage 한정 (개발·웹은 localStorage 유지) */
    try{
      var st = null;
      if(typeof window !== 'undefined' && typeof window.jb349TestStore === 'function') st = window.jb349TestStore();
      else {
        var b = (typeof window !== 'undefined') ? window.AndroidBridge : null;
        var n = (typeof window !== 'undefined') ? window.AndroidNative : null;
        var dev = true;
        if(b && typeof b.isDebugBuild === 'function') dev = !!b.isDebugBuild();
        else if(n && typeof n.isDebugBuild === 'function') dev = !!n.isDebugBuild();
        else if(b || (n && n.ok)) dev = false;
        st = dev ? localStorage : sessionStorage;
      }
      return String(st ? (st.getItem('jb338_test_mode') || '') : '') === 'operator';
    }catch(e0){ return false; }
  }
  function v306ChatUrl(o){
    o = o || {};
    var p = [];
    if(o.room) p.push('room=' + encodeURIComponent(String(o.room)));
    p.push('lang=' + encodeURIComponent(String(o.lang || v306Lang())));
    if(o.city) p.push('city=' + encodeURIComponent(String(o.city)));
    if(o.nickname) p.push('nickname=' + encodeURIComponent(String(o.nickname)));
    /* v347: 운영자 테스트 모드면 ?op=1 을 넘겨 chat.html 에 배지·삭제 버튼·일일 제한 UI 해제를 켠다(서버 권한은 X-JB-Admin-Key 로만) */
    if(v347OpMode()) p.push('op=1');
    return V306_CHAT_URL + '?' + p.join('&');
  }
  function v306OpenUrl(u){
    u = String(u || ''); if(!u) return false;
    /* v307: 채팅(chat · chat.html)은 인앱 브라우저 대신 외부 브라우저·앱으로 — 마이크·알림 권한이 살아 있게 */
    if(/^https?:\/\/june-bee\.pages\.dev\/chat(\.html)?(\?|#|$)/i.test(u)){
      try{ var A307 = window.AndroidNative; if(A307 && typeof A307.openExternalUrl === 'function'){ if(A307.openExternalUrl(u)) return true; } }catch(e307c){}
    }
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ if(window.jb215.openUrl(u)) return true; } }catch(e0){}
    try{ var A = window.AndroidNative; if(A && typeof A.openInAppBrowser === 'function'){ if(A.openInAppBrowser(u, '')) return true; } }catch(e1){}
    try{ var A2 = window.AndroidNative; if(A2 && typeof A2.openExternalUrl === 'function'){ if(A2.openExternalUrl(u)) return true; } }catch(e2){}
    try{ if(typeof window !== 'undefined' && window.open){ if(window.open(u, '_blank')) return true; } }catch(e3){}
    try{ location.href = u; return true; }catch(e4){}
    return false;
  }
  var meetState = { open:false, city:'', cityMode:'auto', kind:'', items:[], loading:false, err:false, seq:0 };
  function v306MeetRoomHtml(r){
    if(!r || !r.id) return '';
    var kind = (r.kind === 'flash') ? 'flash' : 'meet';
    var kindLab = kind === 'flash' ? v306T('meetKindFlash') : v306T('meetKindMeet');
    var gkey = (r.genderFilter === 'female') ? 'meetGenderFemale' : (r.genderFilter === 'male' ? 'meetGenderMale' : 'meetGenderAll');
    var ms = Math.max(0, (Number(r.expiresAt) || 0) - Date.now());
    var mins = Math.round(ms / 60000);
    var left = (mins >= 60) ? v306T('meetLeftH', { h: Math.floor(mins / 60) }) : v306T('meetLeftM', { m: Math.max(1, mins) });
    var av = String(r.avatarUrl || '');
    var avHtml = '<span class="v306av" aria-hidden="true">🐝</span>';
    if(/^https:\/\/[^\s"'<>]{8,500}$/i.test(av) || /^\/meet\/avatar\/[a-f0-9]{8}$/i.test(av)){
      var src = av.indexOf('/') === 0 ? (V306_WORKER + av) : av;
      avHtml = '<span class="v306av"><img src="' + v306Esc(src) + '" alt="" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display=\'none\'"></span>';
    }
    return '<div class="v306room" role="button" tabindex="0" data-v306-room="' + v306Esc(String(r.id)) + '" aria-label="' + v306Esc(v306T('meetOpenRoom')) + '">'
      + '<div class="v306rtop"><span class="v306tag ' + kind + '">' + v306Esc(kindLab) + '</span>'
      + '<span class="v306tag">📍 ' + v306Esc(String(r.city || '')) + '</span>'
      + '<span class="v306tag">' + v306Esc(v306T(gkey)) + '</span>'
      + '<span class="v306left">' + v306Esc(v306T('meetLeft', { t:left })) + '</span></div>'
      + '<b class="v306rtitle">' + v306Esc(String(r.title || '')) + '</b>'
      + '<div class="v306rmeta">' + avHtml + '<span class="v306rnick">' + v306Esc(String(r.nickname || '')) + '</span>'
      + (r.meetAt ? '<span class="v306dot">·</span><span>🕒 ' + v306Esc(String(r.meetAt)) + '</span>' : '')
      + (r.place ? '<span class="v306dot">·</span><span>' + v306Esc(String(r.place)) + '</span>' : '')
      + '</div></div>';
  }
  function v306MeetEnsure(){
    var m = v306El('v306MeetModal'); if(m) return m;
    if(typeof document === 'undefined' || !document.body) return null;
    m = document.createElement('div');
    m.id = 'v306MeetModal'; m.className = 'v306m'; m.hidden = true; m.setAttribute('data-lang', v306Lang());
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', v306T('meetAria'));
    m.innerHTML = '<div class="v306card" id="v306MeetCard" role="document">'
      + '<div class="v306head"><h3 class="v306title" id="v306MeetTitle">' + v306Esc(v306T('meetTitle')) + '</h3>'
      + '<button type="button" class="v306x" data-v306-act="meet-close" aria-label="' + v306Esc(v306T('meetClose')) + '">✕</button></div>'
      + '<p class="v306lead">' + v306Esc(v306T('meetLead')) + '</p>'
      + '<p class="v306rule">' + v306Esc(v306T('meetRule')) + '</p>'
      + '<div class="v306row"><span class="v306city" id="v306MeetCity"></span>'
      + '<button type="button" class="v306btn sm" data-v306-act="meet-city">' + v306Esc(v306T('meetCityAll')) + '</button>'
      + '<button type="button" class="v306btn sm" data-v306-act="meet-refresh">' + v306Esc(v306T('meetRefresh')) + '</button></div>'
      + '<div class="v306chips" id="v306MeetKinds">'
      + '<button type="button" class="v306chip on" data-v306-kind="">' + v306Esc(v306T('meetKindAll')) + '</button>'
      + '<button type="button" class="v306chip" data-v306-kind="meet">' + v306Esc(v306T('meetKindMeet')) + '</button>'
      + '<button type="button" class="v306chip" data-v306-kind="flash">' + v306Esc(v306T('meetKindFlash')) + '</button>'
      + '</div>'
      + '<button type="button" class="v306btn pri big" data-v306-act="meet-create">' + v306Esc(v306T('meetCreate')) + '</button>'
      + '<div class="v306list" id="v306MeetList"></div>'
      + '<p class="v306hint">' + v306Esc(v306T('meetNote')) + '</p>'
      + '</div>';
    try{ document.body.appendChild(m); }catch(e){ return null; }
    return m;
  }
  function v306MeetPaint(){
    var m = v306El('v306MeetModal'); if(!m) return false;
    var cityEl = v306El('v306MeetCity');
    if(cityEl){
      if(meetState.cityMode === 'all' || !meetState.city) cityEl.textContent = v306T('meetCityAll');
      else cityEl.textContent = v306T('meetCityNow', { c: meetState.city });
    }
    var cb = m.querySelector ? m.querySelector('[data-v306-act="meet-city"]') : null;
    if(cb) cb.textContent = (meetState.cityMode === 'all' && meetState.city) ? v306T('meetCityAuto') : v306T('meetCityAll');
    try{
      var chips = m.querySelectorAll ? m.querySelectorAll('[data-v306-kind]') : [];
      for(var i = 0; i < chips.length; i++){
        var k = String(chips[i].getAttribute('data-v306-kind') || '');
        if(k === meetState.kind){ if(chips[i].classList) chips[i].classList.add('on'); } else { if(chips[i].classList) chips[i].classList.remove('on'); }
      }
    }catch(e0){}
    var list = v306El('v306MeetList'); if(!list) return false;
    if(meetState.loading){ list.innerHTML = '<p class="v306state">' + v306Esc(v306T('meetLoading')) + '</p>'; return true; }
    if(meetState.err){ list.innerHTML = '<p class="v306state err">' + v306Esc(v306T('meetErr')) + '</p>'; return true; }
    if(!meetState.items || !meetState.items.length){ list.innerHTML = '<p class="v306state">' + v306Esc(v306T('meetEmpty')) + '</p>'; return true; }
    var h = '';
    for(var j = 0; j < meetState.items.length; j++) h += v306MeetRoomHtml(meetState.items[j]);
    list.innerHTML = h;
    return true;
  }
  function v306MeetFetch(cb){
    var seq = ++meetState.seq;
    var city = (meetState.cityMode === 'all') ? '' : meetState.city;
    var url = V306_MEET_API + '/rooms';
    var q = [];
    if(city) q.push('city=' + encodeURIComponent(city));
    if(meetState.kind) q.push('kind=' + encodeURIComponent(meetState.kind));
    if(q.length) url += '?' + q.join('&');
    meetState.loading = true; meetState.err = false;
    try{ v306MeetPaint(); }catch(e0){}
    if(typeof fetch !== 'function'){ meetState.loading = false; meetState.err = true; v306MeetPaint(); if(cb) cb(false); return false; }
    var hdrs = { 'Accept':'application/json' };
    try{ if(typeof window.jb283WorkerHeaders === 'function') hdrs = window.jb283WorkerHeaders(url, hdrs); }catch(e1){}
    the_fetch(url, hdrs);
    function the_fetch(u, h){
      fetch(u, { method:'GET', headers:h }).then(function(r){ return r.json(); }).then(function(j){
        if(seq !== meetState.seq) return;
        meetState.loading = false;
        if(j && j.ok && Object.prototype.toString.call(j.items) === '[object Array]'){ meetState.items = j.items; meetState.err = false; }
        else { meetState.items = []; meetState.err = true; }
        try{ v306MeetPaint(); }catch(e2){}
        if(typeof cb === 'function') cb(!meetState.err);
      }, function(){
        if(seq !== meetState.seq) return;
        meetState.loading = false; meetState.err = true; meetState.items = [];
        try{ v306MeetPaint(); }catch(e3){}
        if(typeof cb === 'function') cb(false);
      });
    }
    return true;
  }
  function v306MeetOpen(){
    try{ var ex = v306El('v306MeetModal'); if(ex && String(ex.getAttribute('data-lang') || '') !== v306Lang() && ex.parentNode){ ex.parentNode.removeChild(ex); } }catch(eL){}
    var m = v306MeetEnsure(); if(!m) return false;
    if(!meetState.open){
      meetState.open = true;
      meetState.city = v306MeetCity();
      meetState.cityMode = meetState.city ? 'auto' : 'all';
      meetState.kind = '';
      m.hidden = false;
      try{ v306MeetPaint(); }catch(e0){}
      v306MeetFetch();
    } else {
      m.hidden = false;
      v306MeetFetch();
    }
    return true;
  }
  function v306MeetClose(){
    var m = v306El('v306MeetModal'); if(m) m.hidden = true;
    meetState.open = false;
    return true;
  }
  function v306MeetGoRoom(id){
    var room = String(id || '').trim();
    if(!room) return false;
    var city = (meetState.cityMode === 'all') ? '' : meetState.city;
    var url = v306ChatUrl({ room:room, city:city, lang:v306Lang(), nickname:v306MeetNick() });
    v306MeetClose();
    return v306OpenUrl(url);
  }
  function v306MeetCreate(){
    var city = (meetState.cityMode === 'all') ? '' : meetState.city;
    var url = v306ChatUrl({ city:city, lang:v306Lang(), nickname:v306MeetNick() });
    v306MeetClose();
    return v306OpenUrl(url);
  }
  /* ===== 📷 QR 안전 스캔 ===== */
  var V306_QR_PAY_RE = /^(?:000201|promptpay:|ppay:|khqr:|aba:|paynow:|duitnow:|qris:|upi:|truemoney:|rabbitlinepay:)/i;
  var V306_QR_PAY_TXT = /(?:promptpay|khqr|paynow|duitnow|qris|upi:\/\/|bank\s*transfer|โอนเงิน|พร้อมเพย์|บัญชี|transfer\s+to|account\s*(?:no|number)|iban|acct|收款|转账|銀行口座|振込)/i;
  var V306_QR_SCHEME_RE = /^(?:tel:|sms:|smsto:|mailto:|geo:|market:|tg:|whatsapp:|line:|kakaotalk:|kakaoplus:|weixin:|wechat:)/i;
  var V306_QR_DANGER_RE = /^(?:javascript:|data:|vbscript:|file:|intent:|jar:|blob:)/i;
  function v306QrClassify(raw){
    var t = String(raw == null ? '' : raw).trim();
    if(!t) return { kind:'empty', url:'', scheme:'', raw:'' };
    if(/^https?:\/\//i.test(t)) return { kind:'url', url:t, scheme:'', raw:t };
    if(V306_QR_DANGER_RE.test(t)) return { kind:'danger', url:'', scheme:t.slice(0, t.indexOf(':')), raw:t };
    if(/^wifi:/i.test(t)) return { kind:'wifi', url:'', scheme:'wifi', raw:t };
    if(V306_QR_PAY_RE.test(t)) return { kind:'payment', url:'', scheme:'', raw:t };
    if(V306_QR_SCHEME_RE.test(t)) return { kind:'scheme', url:'', scheme:t.slice(0, t.indexOf(':')), raw:t };
    if(V306_QR_PAY_TXT.test(t)) return { kind:'payment', url:'', scheme:'', raw:t };
    return { kind:'text', url:'', scheme:'', raw:t };
  }
  function v306QrDescribe(text, lang){
    var c = v306QrClassify(text);
    var l = lang || v306Lang();
    var out = { kind:c.kind, title:'', advice:'', raw:c.raw, url:c.url, inspect:null };
    if(c.kind === 'url'){
      out.title = v306T('qrResUrl');
      try{ var jb = (typeof window !== 'undefined' && window.jb279) ? window.jb279 : null; if(jb && typeof jb.inspectUrl === 'function') out.inspect = jb.inspectUrl(c.url, l); }catch(e){}
      return out;
    }
    if(c.kind === 'payment'){ out.title = v306T('qrResPayment'); out.advice = v306T('qrAdvPayment'); return out; }
    if(c.kind === 'wifi'){ out.title = v306T('qrResWifi'); out.advice = v306T('qrAdvWifi'); return out; }
    if(c.kind === 'danger'){ out.title = v306T('qrResDanger'); out.advice = v306T('qrAdvDanger'); return out; }
    if(c.kind === 'scheme'){ out.title = v306T('qrResScheme'); out.advice = v306T('qrAdvScheme'); return out; }
    if(c.kind === 'empty'){ out.title = v306T('qrNoQr'); out.advice = ''; return out; }
    out.title = v306T('qrResText'); out.advice = v306T('qrAdvText');
    return out;
  }
  function v306QrStatus(msg){
    var st = v306El('v306QrStatus'); if(!st) return false;
    if(!msg){ st.hidden = true; st.textContent = ''; return true; }
    st.hidden = false; st.textContent = String(msg);
    return true;
  }
  function v306QrEnsure(){
    var m = v306El('v306QrModal'); if(m) return m;
    if(typeof document === 'undefined' || !document.body) return null;
    m = document.createElement('div');
    m.id = 'v306QrModal'; m.className = 'v306m'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', v306T('qrTitle'));
    m.innerHTML = '<div class="v306card" role="document">'
      + '<div class="v306head"><h3 class="v306title" id="v306QrTitle">' + v306Esc(v306T('qrTitle')) + '</h3>'
      + '<button type="button" class="v306x" data-v306-act="qr-close" aria-label="' + v306Esc(v306T('qrClose')) + '">✕</button></div>'
      + '<p class="v306lead">' + v306Esc(v306T('qrLead')) + '</p>'
      + '<div class="v306row2">'
      + '<button type="button" class="v306btn pri big" id="v306QrCam">' + v306Esc(v306T('qrCam')) + '</button>'
      + '<button type="button" class="v306btn big" id="v306QrAlbum">' + v306Esc(v306T('qrAlbum')) + '</button>'
      + '</div>'
      + '<input type="file" id="v306QrCamInput" accept="image/*" capture="environment" hidden>'
      + '<input type="file" id="v306QrAlbumInput" accept="image/*" hidden>'
      + '<div class="v306row" style="margin-top:10px">'
      + '<input type="text" id="v306QrPaste" class="v306inp" placeholder="' + v306Esc(v306T('qrPastePh')) + '" autocomplete="off" autocapitalize="off" spellcheck="false">'
      + '<button type="button" class="v306btn" data-v306-act="qr-paste">' + v306Esc(v306T('qrPasteBtn')) + '</button>'
      + '</div>'
      + '<p class="v306state" id="v306QrStatus" hidden></p>'
      + '<div id="v306QrResult"></div>'
      + '</div>';
    try{ document.body.appendChild(m); }catch(e){ return null; }
    var ci = v306El('v306QrCamInput'), ai = v306El('v306QrAlbumInput');
    function onPick(ev){ var f = ev && ev.target && ev.target.files && ev.target.files[0]; try{ ev.target.value = ''; }catch(e0){} if(f) v306QrReadFile(f); }
    if(ci && ci.addEventListener) ci.addEventListener('change', onPick);
    if(ai && ai.addEventListener) ai.addEventListener('change', onPick);
    var cb = v306El('v306QrCam'); if(cb && cb.addEventListener) cb.addEventListener('click', function(){ if(ci) try{ ci.click(); }catch(e1){} });
    var ab = v306El('v306QrAlbum'); if(ab && ab.addEventListener) ab.addEventListener('click', function(){ if(ai) try{ ai.click(); }catch(e2){} });
    return m;
  }
  function v306QrOpen(){
    var m = v306QrEnsure(); if(!m) return false;
    var res = v306El('v306QrResult'); if(res) res.innerHTML = '';
    v306QrStatus('');
    m.hidden = false;
    return true;
  }
  function v306QrClose(){
    var m = v306El('v306QrModal'); if(m) m.hidden = true;
    return true;
  }
  function v306QrReadFile(f){
    if(!f) return false;
    try{
      if(typeof FileReader !== 'function'){ v306QrStatus(v306T('qrNoScan')); return false; }
      var fr = new FileReader();
      fr.onload = function(){ v306QrScan(String(fr.result || '')); };
      fr.onerror = function(){ v306QrStatus(v306T('qrNoQr')); };
      fr.readAsDataURL(f);
      return true;
    }catch(e){ v306QrStatus(v306T('qrNoQr')); return false; }
  }
  var qrSeq = 0;
  function v306QrScan(dataUrl){
    var seq = ++qrSeq;
    v306QrStatus(v306T('qrScanning'));
    var tried = false;
    function done(v){ if(seq !== qrSeq) return; v306QrDone(String(v || '')); }
    try{
      var N = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : null;
      if(N && typeof N.scanQr === 'function'){
        tried = true;
        var p = N.scanQr(String(dataUrl));
        if(p && typeof p.then === 'function') p.then(done, function(){ done(''); }); else done('');
      }
    }catch(e0){ tried = false; }
    if(!tried){
      try{
        var jb = (typeof window !== 'undefined' && window.jb279) ? window.jb279 : null;
        if(jb && typeof jb.webQrDetect === 'function'){ tried = true; jb.webQrDetect(String(dataUrl), done); }
      }catch(e1){}
    }
    if(!tried){ v306QrStatus(v306T('qrNoScan')); return false; }
    try{
      setTimeout(function(){
        if(seq !== qrSeq) return;
        var st = v306El('v306QrStatus');
        if(st && !st.hidden && st.textContent === v306T('qrScanning')) v306QrStatus(v306T('qrNoQr'));
      }, 8000);
    }catch(e2){}
    return true;
  }
  function v306QrDone(v){
    var s = String(v == null ? '' : v).trim();
    if(!s){ v306QrStatus(v306T('qrNoQr')); return false; }
    v306QrStatus('');
    return v306QrShow(s);
  }
  function v306QrShow(text){
    var res = v306QrDescribe(text, v306Lang());
    if(res.kind === 'url'){
      try{
        var jb = (typeof window !== 'undefined' && window.jb279) ? window.jb279 : null;
        if(jb && typeof jb.showVerdict === 'function'){
          v306QrClose();
          if(jb.showVerdict(res.url, { source:'qr' })) return true;
        }
      }catch(e0){}
    }
    var box = v306El('v306QrResult'); if(!box) return false;
    var cls = (res.kind === 'payment' || res.kind === 'danger') ? 'warn' : ((res.kind === 'wifi' || res.kind === 'scheme' || res.kind === 'empty') ? 'mid' : 'ok');
    var raw = res.raw.length > 200 ? (res.raw.slice(0, 200) + '…') : res.raw;
    var h = '<div class="v306qrres ' + cls + '">'
      + '<b class="v306qrt">' + v306Esc(res.title) + '</b>'
      + (res.advice ? '<p class="v306qra">' + v306Esc(res.advice) + '</p>' : '');
    if(res.inspect){
      try{
        var jb2 = (typeof window !== 'undefined' && window.jb279) ? window.jb279 : null;
        if(jb2 && typeof jb2.resultCard === 'function') h += jb2.resultCard(res.inspect);
        else if(res.inspect.title) h += '<p class="v306qra">' + v306Esc(String(res.inspect.title)) + ' · ' + v306Esc(String(res.inspect.advice || '')) + '</p>';
      }catch(e1){}
    }
    if(res.raw && res.kind !== 'empty'){
      h += '<p class="v306qrl">' + v306Esc(v306T('qrContent')) + '</p><code class="v306qrc">' + v306Esc(raw) + '</code>';
    }
    h += '</div>';
    box.innerHTML = h;
    return true;
  }
  function v306QrPaste(){
    var inp = v306El('v306QrPaste');
    var v = inp ? String(inp.value || '').trim() : '';
    if(!v){ v306Toast(v306T('qrNoQr')); return false; }
    return v306QrShow(v);
  }

  /* ===== 🗣️ AI 튜터 — 음성인식 방식 칩 (✨ 정밀 / 🎤 기본) ===== */
  function v306TutorEngineActive(){
    try{
      if(typeof AND === 'undefined' || !AND) return 'basic';
      if(typeof AND.hasOwnDeepgramKey === 'function' && AND.hasOwnDeepgramKey()
         && typeof AND.hasDeepgramKey === 'function' && AND.hasDeepgramKey()) return 'precise';
    }catch(e){}
    return 'basic';
  }
  function v306TutorEngineLabel(mode){ return mode === 'precise' ? v306T('tutorPrecise') : v306T('tutorBasic'); }
  function v306TutorPaint(){
    var m = v306El('v265CallModal'); if(!m) return false;
    var card = v306El('v265CallCard'); if(!card) return false;
    var chip = v306El('v306TutorEngine');
    if(!chip){
      chip = document.createElement('div');
      chip.id = 'v306TutorEngine'; chip.className = 'v306tEngine';
      chip.setAttribute('role', 'status');
      var ref = v306El('v286CallLangRow') || v306El('v283TutorHint') || v306El('v265CallTimer');
      try{ if(ref && ref.parentNode) ref.parentNode.insertBefore(chip, ref.nextSibling); else card.appendChild(chip); }catch(e0){ return false; }
    }
    var mode = v306TutorEngineActive();
    var lab = v306TutorEngineLabel(mode);
    chip.textContent = lab;
    chip.setAttribute('data-mode', mode);
    chip.setAttribute('aria-label', v306T('tutorAria') + ' · ' + lab);
    return true;
  }

  /* ===== 🖼️ 파일 선택(input[type=file]) 클릭 보강 (P0 후속) =====
     v305 실기기 제보: 메뉴주문 📷 사진 추가 · 🖼️ 앨범에서 추가 · 영수증 · 앨범 번역 버튼을 눌러도
     선택 창이 열리지 않음. hidden / display:none 인 <input type=file> 은 일부 WebView 에서 .click() 이
     무시되므로, 누르기 직전에 화면 밖(1px)으로 잠깐 드러냈다가 원래대로 되돌린다 — 모든 사진·앨범 버튼 공통 경로.
     (v306FileClick 은 HTMLInputElement.prototype.click 한 곳만 감싸서 메뉴주문·영수증·앨범 번역·일기·바가지 등 전부에 적용) */
  function v306FileClickWith(el, orig){
    var wasHidden = !!el.hidden, st = el.style;
    var sd = st ? st.display : '', sp = st ? st.position : '';
    try{
      if(st){ st.position = 'fixed'; st.left = '-9999px'; st.top = '0'; st.width = '1px'; st.height = '1px'; st.opacity = '0'; st.display = 'block'; }
      if(el.hidden) el.hidden = false;
    }catch(e0){}
    var restore = function(){
      try{
        if(wasHidden) el.hidden = true;
        if(st){ st.display = sd; st.position = sp; st.left = ''; st.top = ''; st.width = ''; st.height = ''; st.opacity = ''; }
      }catch(e1){}
    };
    var out;
    try{ out = orig.apply(el, []); }catch(e2){ restore(); return false; }
    try{ setTimeout(restore, 2500); }catch(e3){ restore(); }
    return out;
  }
  function v306FileClickPatch(){
    try{
      if(typeof HTMLInputElement === 'undefined' || !HTMLInputElement.prototype) return false;
      var P = HTMLInputElement.prototype;
      if(P.__v306fileClick) return true;
      var orig = P.click;
      if(typeof orig !== 'function') return false;
      P.__v306fileClick = true;
      P.click = function(){
        try{
          if(this && String(this.type || '').toLowerCase() === 'file' && (this.hidden || (this.style && this.style.display === 'none'))){
            return v306FileClickWith(this, orig);
          }
        }catch(e0){}
        return orig.apply(this, arguments);
      };
      return true;
    }catch(e){ return false; }
  }
  try{ v306FileClickPatch(); }catch(eFP){}

  /* ===== 스타일 · 연결 ===== */
  function v306Style(){
    try{
      if(typeof document === 'undefined' || v306El('v306Style')) return false;
      var css = ''
        + '#v276SoonBadge1{display:none !important}\n'
        + '.v306m{position:fixed;inset:0;z-index:2147482000;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,12,5,.5)}\n'
        + '.v306m[hidden]{display:none !important}\n'
        + '.v306card{width:100%;max-width:540px;max-height:88vh;overflow:auto;background:#fffdf6;color:#1e1c17;border-radius:22px 22px 0 0;padding:16px 16px calc(18px + env(safe-area-inset-bottom));box-shadow:0 -10px 40px rgba(0,0,0,.25);font-family:inherit}\n'
        + '.v306head{display:flex;align-items:center;gap:8px;margin-bottom:6px}\n'
        + '.v306title{flex:1 1 auto;min-width:0;margin:0;font-size:17px;font-weight:900;line-height:1.3}\n'
        + '.v306x{flex:0 0 auto;width:34px;height:34px;border-radius:50%;border:1px solid #e6dcc4;background:#fff;color:#5b5240;font-size:16px;font-weight:900;cursor:pointer}\n'
        + '.v306lead{margin:0 0 6px;font-size:12.5px;font-weight:700;color:#6b6148;line-height:1.5}\n'
        + '.v306rule{margin:0 0 10px;font-size:12px;font-weight:800;color:#b45309;background:#fff3d6;border:1px solid #f2cf85;border-radius:10px;padding:7px 9px;line-height:1.45}\n'
        + '.v306row{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:8px 0}\n'
        + '.v306row2{display:grid;grid-template-columns:1fr 1fr;gap:8px}\n'
        + '.v306city{flex:1 1 auto;min-width:110px;font-size:12.5px;font-weight:900;color:#8a5a00}\n'
        + '.v306btn{flex:0 0 auto;border:1px solid #e6dcc4;background:#fff;color:#3c3424;font-family:inherit;font-size:13px;font-weight:900;border-radius:12px;padding:9px 12px;cursor:pointer}\n'
        + '.v306btn.sm{font-size:12px;padding:6px 9px;border-radius:999px}\n'
        + '.v306btn.big{width:100%;padding:12px 12px;font-size:14px}\n'
        + '.v306btn.pri{background:linear-gradient(135deg,#ffb300,#ffcf40);border-color:#ffb300;color:#231c00}\n'
        + '.v306chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}\n'
        + '.v306chip{flex:0 0 auto;border:1px solid #e6dcc4;background:#fff;color:#3c3424;font-family:inherit;font-size:12.5px;font-weight:900;border-radius:999px;padding:6px 11px;cursor:pointer}\n'
        + '.v306chip.on{background:#ffb300;border-color:#ffb300;color:#231c00}\n'
        + '.v306list{margin-top:8px}\n'
        + '.v306state{margin:10px 0;font-size:13px;font-weight:800;color:#7a715a;text-align:center}\n'
        + '.v306state.err{color:#b91c1c}\n'
        + '.v306hint{margin:10px 0 0;font-size:11.5px;color:#8a8068;line-height:1.5}\n'
        + '.v306room{border:1px solid #ecdfc0;background:#fff;border-radius:16px;padding:11px 12px;margin:8px 0;cursor:pointer}\n'
        + '.v306rtop{display:flex;align-items:center;gap:5px;flex-wrap:wrap}\n'
        + '.v306tag{font-size:11px;font-weight:900;padding:2px 7px;border-radius:999px;background:#fff4d6;border:1px solid #f0d595;color:#7a5600;white-space:nowrap}\n'
        + '.v306tag.flash{background:#ede9fe;border-color:#c4b5fd;color:#5b21b6}\n'
        + '.v306left{margin-left:auto;font-size:11px;font-weight:800;color:#8a8068;white-space:nowrap}\n'
        + '.v306rtitle{display:block;margin:6px 0 4px;font-size:15px;font-weight:900;line-height:1.35;overflow-wrap:anywhere}\n'
        + '.v306rmeta{display:flex;align-items:center;gap:5px;font-size:12px;color:#6b6148;flex-wrap:wrap}\n'
        + '.v306av{width:22px;height:22px;flex:0 0 22px;border-radius:50%;background:#ffd54f;display:inline-flex;align-items:center;justify-content:center;overflow:hidden;font-size:13px}\n'
        + '.v306av img{width:100%;height:100%;object-fit:cover}\n'
        + '.v306dot{opacity:.5}\n'
        + '.v306inp{flex:1 1 150px;min-width:0;border:1px solid #e6dcc4;border-radius:12px;padding:9px 10px;font-family:inherit;font-size:13px;background:#fff;color:#1e1c17}\n'
        + '.v306qrres{border-radius:14px;padding:11px 12px;margin-top:10px;border:1px solid #e6dcc4;background:#fff}\n'
        + '.v306qrres.ok{background:#f0fdf4;border-color:#86efac}\n'
        + '.v306qrres.mid{background:#fffbeb;border-color:#fcd34d}\n'
        + '.v306qrres.warn{background:#fef2f2;border-color:#fca5a5}\n'
        + '.v306qrt{display:block;font-size:14px;font-weight:900;margin-bottom:4px}\n'
        + '.v306qra{margin:4px 0;font-size:12.5px;font-weight:700;line-height:1.55;color:#3c3424}\n'
        + '.v306qrl{margin:8px 0 2px;font-size:11px;font-weight:900;color:#8a8068}\n'
        + '.v306qrc{display:block;white-space:pre-wrap;word-break:break-all;font-size:11.5px;background:#f7f2e4;border-radius:8px;padding:6px 8px;color:#3c3424}\n'
        + '.v306tEngine{display:inline-flex;align-items:center;gap:4px;margin:6px auto 0;padding:4px 10px;border-radius:999px;background:#f3e8ff;border:1px solid #d8b4fe;color:#6b21a8;font-size:11.5px;font-weight:900}\n'
        + '.v306tEngine[data-mode="basic"]{background:#e0f2fe;border-color:#7dd3fc;color:#075985}\n'
        + 'html[data-theme="dark"] .v306card{background:#1b1811;color:#f4efe2}\n'
        + 'html[data-theme="dark"] .v306lead,html[data-theme="dark"] .v306rmeta,html[data-theme="dark"] .v306left,html[data-theme="dark"] .v306hint,html[data-theme="dark"] .v306state{color:#c9bd9f}\n'
        + 'html[data-theme="dark"] .v306x,html[data-theme="dark"] .v306btn,html[data-theme="dark"] .v306chip,html[data-theme="dark"] .v306room,html[data-theme="dark"] .v306inp,html[data-theme="dark"] .v306qrres{background:#26221a;border-color:#453a24;color:#f4efe2}\n'
        + 'html[data-theme="dark"] .v306btn.pri,html[data-theme="dark"] .v306chip.on{background:linear-gradient(135deg,#ffb300,#ffcf40);color:#231c00}\n'
        + 'html[data-theme="dark"] .v306rule{background:#3a2a10;border-color:#7a5a1f;color:#fcd34d}\n'
        + 'html[data-theme="dark"] .v306qrc{background:#2c2619;color:#f4efe2}\n'
        + 'html[data-theme="dark"] .v306qrres.ok{background:#12291a;border-color:#166534}\n'
        + 'html[data-theme="dark"] .v306qrres.mid{background:#2e2410;border-color:#785a15}\n'
        + 'html[data-theme="dark"] .v306qrres.warn{background:#331414;border-color:#7f1d1d}\n';
      var st = document.createElement('style'); st.id = 'v306Style'; st.textContent = css;
      (document.head || document.documentElement || document.body).appendChild(st);
      return true;
    }catch(e){ return false; }
  }
  var v306MeetHooked = false, v306TutorHooked = false;
  function v306MeetHook(){
    try{
      var jb = window.jb276;
      if(jb && typeof jb.panelOpen === 'function' && !jb.__v306meet){
        var orig = jb.panelOpen;
        jb.panelOpen = function(name){ if(String(name) === 'meet') return (window.jb370Meet && window.jb370Meet.openChooser) ? (window.jb370Meet.openChooser(), true) : v306MeetOpen(); return orig.apply(this, arguments); };
        jb.__v306meet = true;
      }
    }catch(e0){}
    if(!v306MeetHooked && typeof document !== 'undefined' && document && document.addEventListener){
      v306MeetHooked = true;
      document.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 8){
          try{ if(n.id === 'v276IcoMeet'){ if(ev.preventDefault) ev.preventDefault(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); if(ev.stopPropagation) ev.stopPropagation(); /* v370: 🤝 동행·번개 → 선택 창(🤝 동행 게시글 보드 / ⚡ 번개 BeeChat 번개방) */ if(window.jb370Meet && window.jb370Meet.openChooser) window.jb370Meet.openChooser(); else v306MeetOpen(); return; } }catch(e1){}
          n = n.parentNode; d++;
        }
      }, true);
    }
    return true;
  }
  function v306TutorHook(){
    if(v306TutorHooked) return true;
    v306TutorHooked = true;
    try{
      var btn = v306El('v265CallBtn');
      if(btn && btn.addEventListener) btn.addEventListener('click', function(){ setTimeout(v306TutorPaint, 80); setTimeout(v306TutorPaint, 500); });
      var m = v306El('v265CallModal');
      if(m && typeof MutationObserver === 'function'){
        var mo = new MutationObserver(function(){ try{ if(!m.hidden) v306TutorPaint(); }catch(e0){} });
        mo.observe(m, { attributes:true, attributeFilter:['hidden','class','style'] });
      }
    }catch(e1){}
    return true;
  }
  function v306ApplyLang(){
    try{
      var qm = v306El('v306QrModal');
      if(qm && !qm.hidden){
        try{ qm.parentNode.removeChild(qm); }catch(e0){}
        v306QrOpen();
      }
    }catch(e1){}
    try{ v306TutorPaint(); }catch(e2){}
    return true;
  }
  function v306DocClick(ev){
    var n = ev && ev.target, d = 0, act = '', room = '', kind = null;
    while(n && d < 10){
      try{
        if(n.getAttribute){
          var a = n.getAttribute('data-v306-act'); if(a){ act = String(a); break; }
          var r = n.getAttribute('data-v306-room'); if(r){ room = String(r); break; }
          var k = n.getAttribute('data-v306-kind'); if(k !== null && n.parentNode && n.parentNode.id === 'v306MeetKinds'){ kind = String(k); break; }
        }
      }catch(e0){}
      n = n.parentNode; d++;
    }
    if(act){
      if(ev && ev.preventDefault) ev.preventDefault();
      if(act === 'meet-close'){ v306MeetClose(); return; }
      if(act === 'meet-refresh'){ v306MeetFetch(); return; }
      if(act === 'meet-create'){ v306MeetCreate(); return; }
      if(act === 'meet-city'){
        if(meetState.city && meetState.cityMode !== 'all'){ meetState.cityMode = 'all'; }
        else if(meetState.city){ meetState.cityMode = 'auto'; }
        else { meetState.cityMode = 'all'; }
        v306MeetPaint(); v306MeetFetch(); return;
      }
      if(act === 'qr-close'){ v306QrClose(); return; }
      if(act === 'qr-paste'){ v306QrPaste(); return; }
      return;
    }
    if(kind !== null){
      meetState.kind = kind;
      v306MeetPaint(); v306MeetFetch(); return;
    }
    if(room){ v306MeetGoRoom(room); return; }
    if(ev && ev.target === v306El('v306MeetModal')){ v306MeetClose(); return; }
    if(ev && ev.target === v306El('v306QrModal')){ v306QrClose(); return; }
  }
  (function v306Init(){
    try{ v306Style(); }catch(e0){}
    try{ v306MeetHook(); }catch(e1){}
    try{ v306TutorHook(); }catch(e2){}
    try{ if(typeof document !== 'undefined' && document && document.addEventListener){
      document.addEventListener('click', v306DocClick, false);
      document.addEventListener('keydown', function(e){ try{ if(e && (e.key === 'Escape' || e.keyCode === 27)){ v306MeetClose(); v306QrClose(); } }catch(e3){} }, false);
      document.addEventListener('change', function(e){ try{ if(e && e.target && e.target.id === 'uiLangSel'){ v306ApplyLang(); } }catch(e4){} }, true);
    } }catch(e5){}
    try{ setTimeout(v306MeetHook, 700); setTimeout(v306MeetHook, 2200); }catch(e6){}
  })();

  try{
    if(typeof window !== 'undefined'){
      window.jb306QrOpen = v306QrOpen;
      window.jb306QrClassify = v306QrClassify;
      window.jb306QrDescribe = v306QrDescribe;
      window.v306Unesc = v306Unesc;
      window.v306TutorPaint = v306TutorPaint;
      window.jb306 = {
        unesc:v306Unesc, chatUrl:v306ChatUrl, meetOpen:v306MeetOpen, meetClose:v306MeetClose,
        meetGoRoom:v306MeetGoRoom, meetCreate:v306MeetCreate, meetFetch:v306MeetFetch, meetRoomHtml:v306MeetRoomHtml,
        meetHook:v306MeetHook, qrOpen:v306QrOpen, qrClassify:v306QrClassify, qrDescribe:v306QrDescribe, qrShow:v306QrShow,
        qrPaste:v306QrPaste, tutorPaint:v306TutorPaint, tutorEngine:v306TutorEngineActive,
        fileClickPatch:v306FileClickPatch, applyLang:v306ApplyLang, state:function(){ return meetState; }, i18n:V306_I18N, t:v306T, lang:v306Lang,
        CHAT_URL:V306_CHAT_URL, MEET_API:V306_MEET_API
      };
    }
  }catch(eW306){}
})();

try{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("hub"); } }catch(e){}
