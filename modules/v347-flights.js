/* =====================================================================
   v347 ⑱ 🔥 뚝 떨어진 항공권 — 특가 피드 UI (GET /flights/deals)
     · 평소 평균가 대비 확 떨어진 확실한 특가 소수만 보여 준다 (신뢰 우선).
     · 가격·경유·수하물 조건은 예약 화면에서 확인하라는 안내를 함께 표시한다.
     · 워커 미배포 / 토큰 미설정 / 오프라인 / 응답 오류는 깔끔한 안내 카드로 처리.
   ===================================================================== */
(function(){
  'use strict';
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
    title:{ko:'🔥 뚝 떨어진 항공권', en:'🔥 Flight price drops', ja:'🔥 急落した航空券', zh:'🔥 大降价机票', th:'🔥 ตั๋วเครื่องบินราคาตก', vi:'🔥 Vé máy bay giảm sâu', es:'🔥 Billetes que caen'},
    lead:{ko:'평소보다 확 떨어진 특가만 골라 보여 줘요 · 가격·경유·수하물 조건은 예약 화면에서 꼭 확인하세요', en:'Only genuinely big drops · always check price, stops and baggage on the booking page', ja:'本当に大きく下がった特価だけ · 価格・乗り継ぎ・荷物条件は予約画面で必ず確認してください', zh:'只选确实大幅降价的机票 · 价格、经停和行李条件请在预订页面确认', th:'เลือกเฉพาะราคาที่ลดลงจริง · โปรดตรวจสอบราคา จุดต่อเครื่อง และสัมภาระในหน้า reserva', vi:'Chỉ những vé giảm thật sâu · luôn kiểm tra giá, quá cảnh và hành lý ở trang đặt vé', es:'Solo bajadas reales · revisa precio, escalas y equipaje en la página de reserva'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar'},
    refresh:{ko:'🔄 새로고침', en:'🔄 Refresh', ja:'🔄 更新', zh:'🔄 刷新', th:'🔄 รีเฟรช', vi:'🔄 Làm mới', es:'🔄 Actualizar'},
    loading:{ko:'특가를 찾는 중이에요…', en:'Looking for price drops…', ja:'特価を探しています…', zh:'正在找特价…', th:'กำลังค้นหาดีลราคาพิเศษ…', vi:'Đang tìm vé giảm giá…', es:'Buscando bajadas…'},
    offline:{ko:'📶 인터넷에 연결되면 항공권 특가를 불러와요', en:'📶 Connect to the internet to load flight price drops', ja:'📶 インターネットに接続すると航空券の特価を読み込みます', zh:'📶 连接网络后即可加载机票特价', th:'📶 เชื่อมต่ออินเทอร์เน็ตเพื่อโหลดตั๋วราคาพิเศษ', vi:'📶 Kết nối mạng để tải vé giảm giá', es:'📶 Conéctate a internet para cargar las bajadas de vuelos'},
    pending:{ko:'🧩 특가 피드를 준비 중이에요 · 서버가 연결되면 평소보다 싸게 떨어진 항공권만 여기에 보여요', en:'🧩 The deals feed is being prepared · once the server is live, only big flight drops will appear here', ja:'🧩 特価フィードを準備中です · サーバーがつながると普段より大きく下がった航空券だけがここに表示されます', zh:'🧩 特价推送正在准备中 · 服务器连接后将只显示大幅降价的机票', th:'🧩 กำลังเตรียมฟีดดีลพิเศษ · เมื่อเซิร์ฟเวอร์พร้อมจะแสดงเฉพาะตั๋วที่ลดมากกว่าปกติ', vi:'🧩 Đang chuẩn bị bảng vé giảm giá · khi máy chủ sẵn sàng sẽ hiển thị vé giảm sâu', es:'🧩 Preparando el tablón de ofertas · cuando el servidor esté listo verás aquí solo bajadas reales'},
    unavailable:{ko:'⏳ 지금은 항공권 정보를 불러올 수 없어요 · 잠시 후 다시 시도해 주세요', en:'⏳ Could not load flight information now · please try again shortly', ja:'⏳ 今は航空券情報を読み込めません · しばらくしてから再試行してください', zh:'⏳ 暂时无法加载机票信息 · 请稍后重试', th:'⏳ ตอนนี้โหลดข้อมูลตั๋วไม่ได้ · โปรดลองใหม่ภายหลัง', vi:'⏳ Hiện chưa tải được thông tin vé · hãy thử lại sau', es:'⏳ No se pudo cargar la información de vuelos · inténtalo en un momento'},
    empty:{ko:'지금은 뚝 떨어진 특가가 없어요 · 하루 2~3번 새로 찾아봐요', en:'No big drops right now · we check 2–3 times a day', ja:'今は大きく下がった特価がありません · 1日2〜3回チェックします', zh:'目前没有大幅降价的机票 · 每天会查看2~3次', th:'ตอนนี้ยังไม่มีดีลลดแรง · ตรวจสอบวันละ 2–3 ครั้ง', vi:'Hiện chưa có vé giảm sâu · chúng tôi kiểm tra 2–3 lần/ngày', es:'Ahora no hay grandes bajadas · revisamos 2–3 veces al día'},
    lowest:{ko:'최저가', en:'Lowest', ja:'最安', zh:'最低价', th:'ราคาต่ำสุด', vi:'Rẻ nhất', es:'Mínimo'},
    drop:{ko:'-{p}%', en:'-{p}%', ja:'-{p}%', zh:'-{p}%', th:'-{p}%', vi:'-{p}%', es:'-{p}%'},
    direct:{ko:'직항', en:'Direct', ja:'直行', zh:'直飞', th:'ตรง', vi:'Bay thẳng', es:'Directo'},
    stops:{ko:'경유 {n}회', en:'{n} stop(s)', ja:'乗り継ぎ{n}回', zh:'经停{n}次', th:'ต่อเครื่อง {n} ครั้ง', vi:'Quá cảnh {n}', es:'{n} escala(s)'},
    book:{ko:'예약 페이지 열기 →', en:'Open booking page →', ja:'予約ページを開く →', zh:'打开预订页面 →', th:'เปิดหน้าจอง →', vi:'Mở trang đặt vé →', es:'Abrir página de reserva →'},
    notes:{ko:'※ 항공권 가격은 수시로 변해요 · 수하물·환불 조건을 꼭 확인하세요', en:'※ Fares change often · check baggage and refund rules', ja:'※ 航空券の価格は頻繁に変わります · 荷物・払い戻し条件を確認してください', zh:'※ 机票价格经常变动 · 请务必确认行李和退改条件', th:'※ ราคาตั๋วเปลี่ยนบ่อย · โปรดตรวจสอบเงื่อนไขสัมภาระและการคืนเงิน', vi:'※ Giá vé thay đổi thường xuyên · hãy kiểm tra hành lý và điều kiện hoàn', es:'※ Los Precios cambian a menudo · revisa equipaje y condiciones de reembolso'},
    updated:{ko:'업데이트 {t}', en:'Updated {t}', ja:'更新 {t}', zh:'更新 {t}', th:'อัปเดต {t}', vi:'Cập nhật {t}', es:'Actualizado {t}'},
    via:{ko:'출발', en:'From', ja:'出発', zh:'出发', th:'ออกจาก', vi:'Từ', es:'Desde'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  var ORIGINS = [
    { code:'PUS', flag:'🇰🇷', ko:'부산·김해' },
    { code:'ICN', flag:'🇰🇷', ko:'인천' },
    { code:'TAE', flag:'🇰🇷', ko:'대구' }
  ];
  var IATA = { BKK:'방콕', HKT:'푸켓', CNX:'치앙마이', NRT:'도쿄 나리타', HND:'도쿄 하네다', KIX:'오사카', FUK:'후쿠오카', CTS:'삿포로', OKA:'오키나와', TPE:'타이베이', HKG:'홍콩', SIN:'싱가포르', SGN:'호치민', DAD:'다낭', HAN:'하노이', KUL:'쿠알라룸푸르', MNL:'마닐라', CEB:'세부', DPS:'발리', DEL:'델리', SYD:'시드니', GUM:'괌', SAW:'이스탄불', CDG:'파리', FRA:'프랑크푸르트', LAX:'로스앤젤레스', JFK:'뉴욕', KMG:'쿤밍', PEK:'베이징', PVG:'상하이', UBN:'울란바토르', VVO:'블라디보스토크', TAK:'다카마쓰' };
  var STATE = { origin: 'PUS', loading: false, err: '', deals: [], cachedAt: 0, notice: '', seq: 0, drops: {} };
  var modal = null, inited = false;

  function workerBase(){
    try{ if(window.JB347_WORKER) return String(window.JB347_WORKER).replace(/\/+$/, ''); }catch(e){}
    try{ if(window.JB_MEET_WORKER) return String(window.JB_MEET_WORKER).replace(/\/+$/, ''); }catch(e){}
    return 'https://june-bee-ai.junseongwon544.workers.dev';
  }
  function ensureCss(){
    if(document.getElementById('v347DealsCss')) return;
    var st = document.createElement('style'); st.id = 'v347DealsCss';
    st.textContent =
      '#v347DealsModal{position:fixed;inset:0;z-index:2610;display:flex;align-items:center;justify-content:center;padding:12px 12px;box-sizing:border-box;background:rgba(8,12,22,.52)}' +
      '#v347DealsModal[hidden]{display:none !important}' +
      '#v347DealsCard{width:100%;max-width:440px;max-height:88vh;max-height:88dvh;display:flex;flex-direction:column;background:var(--card,#fff);color:var(--ink,#0f172a);border-radius:20px;box-shadow:0 18px 60px rgba(0,0,0,.35);overflow:hidden;font-family:inherit}' +
      '#v347DealsHead{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:14px 14px 8px}' +
      '#v347DealsHead h3{margin:0;flex:1 1 auto;min-width:0;font-size:16px;font-weight:900;line-height:1.25}' +
      '#v347DealsX{flex:0 0 auto;width:32px;height:32px;border-radius:999px;border:1px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
      '#v347DealsLead{margin:0;padding:0 14px 8px;font-size:11.5px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
      '#v347DealsChips{display:flex;gap:6px;padding:0 14px 8px;flex-wrap:wrap}' +
      '.v347dchip{display:inline-flex;align-items:center;gap:4px;padding:7px 11px;border-radius:999px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:800;cursor:pointer}' +
      '.v347dchip.on{background:var(--accent,#f59e0b);border-color:var(--accent,#f59e0b);color:#111827}' +
      '#v347DealsBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:0 14px 10px}' +
      '.v347dnote{margin:8px 0;padding:14px 12px;border-radius:14px;border:1.5px dashed var(--line,#cbd5e1);background:var(--soft,#f8fafc);font-size:12.5px;font-weight:800;line-height:1.5;text-align:center;color:var(--ink,#0f172a);word-break:keep-all}' +
      '.v347ddeal{display:flex;flex-direction:column;gap:5px;width:100%;box-sizing:border-box;text-align:left;margin:0 0 8px;padding:11px 12px;border-radius:15px;border:1px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;cursor:pointer}' +
      '.v347dtop{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
      '.v347ddrop{padding:2px 8px;border-radius:999px;background:#fee2e2;color:#b91c1c;font-size:11.5px;font-weight:900}' +
      'html[data-theme="dark"] .v347ddrop{background:#4c1d1d;color:#fecaca}' +
      '.v347dlow{padding:2px 8px;border-radius:999px;background:#dcfce7;color:#166534;font-size:11.5px;font-weight:900}' +
      'html[data-theme="dark"] .v347dlow{background:#14351f;color:#86efac}' +
      '.v347droute{font-size:14.5px;font-weight:900;line-height:1.25}' +
      '.v347droute small{font-size:11px;font-weight:800;color:var(--sub,#64748b)}' +
      '.v347dprice{font-size:19px;font-weight:900;letter-spacing:-.3px;margin-left:auto;white-space:nowrap}' +
      '.v347dmeta{font-size:11.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.4}' +
      '.v347dbook{align-self:flex-end;font-size:11.5px;font-weight:900;color:var(--accent-ink,#b45309)}' +
      '#v347DealsFoot{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:8px 14px calc(12px + env(safe-area-inset-bottom,0px));border-top:1px solid var(--line,#e2e8f0)}' +
      '#v347DealsFoot small{flex:1 1 auto;min-width:0;font-size:10.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.35}' +
      '#v347DealsRefresh{flex:0 0 auto;padding:8px 11px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}';
    (document.head || document.documentElement).appendChild(st);
  }
  function fmtWon(n){
    var v = Math.round(Number(n) || 0);
    try{ return v.toLocaleString('ko-KR') + '원'; }catch(e){ return String(v) + '원'; }
  }
  function fmtDate(s){
    var x = String(s || '');
    if(/^\d{4}-\d{2}-\d{2}/.test(x)) return x.slice(2, 10).replace(/-/g, '.');
    return x;
  }
  function fmtTime(ms){
    var n = Number(ms) || 0; if(!n) return '';
    try{ var d = new Date(n); var hh = ('0' + d.getHours()).slice(-2), mm = ('0' + d.getMinutes()).slice(-2); return hh + ':' + mm; }catch(e){ return ''; }
  }
  function histGet(){ try{ return JSON.parse(localStorage.getItem('jb347_flight_hist_v1') || '{}') || {}; }catch(e){ return {}; } }
  function histSet(o){ try{ localStorage.setItem('jb347_flight_hist_v1', JSON.stringify(o)); }catch(e){} }
  function dropPctOf(d, hist){
    var key = STATE.origin + ':' + String(d.destination || '').toUpperCase();
    var prev = hist[key] ? Number(hist[key].price) : 0;
    if(prev > 0 && Number(d.price) > 0 && prev > Number(d.price)){
      var p = Math.round((prev - Number(d.price)) / prev * 100);
      if(p > 0) return p;
    }
    return 0;
  }
  function dropPct(d, hist){
    var dest = String(d.destination || '').toUpperCase();
    if(STATE.drops && STATE.drops[dest] != null) return Number(STATE.drops[dest]) || 0;
    return dropPctOf(d, hist);
  }

  function ensureDom(){
    if(modal && modal.parentNode) return modal;
    ensureCss();
    modal = document.createElement('div');
    modal.id = 'v347DealsModal'; modal.hidden = true; modal.setAttribute('role', 'dialog'); modal.setAttribute('aria-modal', 'true'); modal.setAttribute('aria-labelledby', 'v347DealsTtl');
    modal.innerHTML =
      '<div id="v347DealsCard">' +
        '<div id="v347DealsHead"><h3 id="v347DealsTtl"></h3><button type="button" id="v347DealsX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
        '<p id="v347DealsLead"></p>' +
        '<div id="v347DealsChips"></div>' +
        '<div id="v347DealsBody"></div>' +
        '<div id="v347DealsFoot"><small id="v347DealsNote"></small><button type="button" id="v347DealsRefresh"></button></div>' +
      '</div>';
    document.body.appendChild(modal);
    document.getElementById('v347DealsX').addEventListener('click', function(){ close(); });
    modal.addEventListener('click', function(ev){ if(ev && ev.target === modal) close(); });
    document.getElementById('v347DealsRefresh').addEventListener('click', function(){ load(STATE.origin, true); });
    var chips = document.getElementById('v347DealsChips');
    chips.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 5){ try{ if(n.getAttribute){ var c = n.getAttribute('data-v347-origin'); if(c){ load(c, false); return; } } }catch(e0){} n = n.parentNode; d++; }
    });
    var body = document.getElementById('v347DealsBody');
    body.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 6){ try{ if(n.getAttribute){ var u = n.getAttribute('data-v347-link'); if(u){ try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(u); } else { window.open(u, '_blank'); } }catch(e1){ try{ window.open(u, '_blank'); }catch(e2){} } return; } } }catch(e0){} n = n.parentNode; d++; }
    });
    return modal;
  }
  function paint(){
    var m = ensureDom();
    var q = function(id){ return document.getElementById(id); };
    q('v347DealsTtl').textContent = t('title');
    q('v347DealsLead').textContent = t('lead');
    q('v347DealsX').setAttribute('aria-label', t('close'));
    var chips = '';
    for(var i = 0; i < ORIGINS.length; i++){
      var o = ORIGINS[i];
      chips += '<button type="button" class="v347dchip' + (o.code === STATE.origin ? ' on' : '') + '" data-v347-origin="' + o.code + '">' + o.flag + ' ' + esc(o.ko) + ' <small>' + o.code + '</small></button>';
    }
    q('v347DealsChips').innerHTML = chips;
    var body = q('v347DealsBody');
    if(STATE.loading){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus">' + esc(t('loading')) + '</div>'; }
    else if(STATE.err){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus" data-v347-err="' + esc(STATE.err) + '">' + esc(STATE.err) + '</div>'; }
    else if(!STATE.deals.length){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus" data-v347-err="empty">' + esc(t('empty')) + '</div>'; }
    else {
      var hist = histGet();
      var h = '';
      for(var j = 0; j < STATE.deals.length; j++){
        var d = STATE.deals[j] || {};
        var dest = String(d.destination || '').toUpperCase();
        var pct = dropPct(d, hist);
        var nm = IATA[dest] || dest;
        var stops = Number(d.changes) || 0;
        var meta = fmtDate(d.departDate) + (d.returnDate ? ' ~ ' + fmtDate(d.returnDate) : '') + ' · ' + t('via') + ' ' + esc(d.origin || STATE.origin);
        h += '<button type="button" class="v347ddeal" data-v347-deal="' + esc(dest) + '" data-v347-link="' + esc(d.link || '') + '">' +
          '<div class="v347dtop">' +
            (pct > 0 ? '<span class="v347ddrop">' + esc(t('drop', { p: pct })) + '</span>' : '<span class="v347dlow">' + esc(t('lowest')) + '</span>') +
            '<span class="v347droute">' + esc(nm) + ' <small>' + esc(dest) + '</small></span>' +
            '<span class="v347dprice">' + esc(fmtWon(d.price)) + '</span>' +
          '</div>' +
          '<div class="v347dmeta">' + esc(meta) + ' · ' + esc(stops ? t('stops', { n: stops }) : t('direct')) + '</div>' +
          '<span class="v347dbook">' + esc(t('book')) + '</span>' +
        '</button>';
      }
      body.innerHTML = h;
    }
    var upd = fmtTime(STATE.cachedAt);
    q('v347DealsNote').textContent = t('notes') + (upd ? ' · ' + t('updated', { t: upd }) : '');
    q('v347DealsRefresh').textContent = t('refresh');
  }
  function load(origin, force){
    if(origin) STATE.origin = String(origin).toUpperCase();
    var seq = ++STATE.seq;
    STATE.loading = true; STATE.err = ''; STATE.deals = []; STATE.notice = ''; STATE.cachedAt = 0; STATE.drops = {};
    paint();
    if(typeof fetch !== 'function'){ STATE.loading = false; STATE.err = t('pending'); if(seq === STATE.seq) paint(); return Promise.resolve(false); }
    var url = workerBase() + '/flights/deals?origin=' + encodeURIComponent(STATE.origin) + '&currency=krw&limit=12&intlOnly=1' + (force ? '&_=' + Date.now() : '');
    var to = null;
    var opts = { method: 'GET', headers: { 'Accept': 'application/json' } };
    try{ if(typeof AbortController === 'function'){ var ac = new AbortController(); opts.signal = ac.signal; to = setTimeout(function(){ try{ ac.abort(); }catch(e0){} }, 9000); } }catch(eA){}
    return fetch(url, opts).then(function(r){
      return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e1){} return { status: r.status, ok: r.ok, json: j }; });
    }).then(function(res){
      if(to) clearTimeout(to);
      if(seq !== STATE.seq) return false;
      STATE.loading = false;
      if(res && res.status === 200 && res.json && res.json.ok && res.json.deals){
        STATE.deals = res.json.deals || [];
        STATE.cachedAt = Number(res.json.cachedAt) || Date.now();
        STATE.notice = String(res.json.notice || '');
        STATE.drops = {};
        if(STATE.deals.length){
          var hist = histGet(); var now = Date.now();
          for(var i = 0; i < STATE.deals.length; i++){ var d = STATE.deals[i]; if(!d || !d.destination) continue; var dk = String(d.destination).toUpperCase(); STATE.drops[dk] = dropPctOf(d, hist); if(Number(d.price) > 0){ hist[STATE.origin + ':' + dk] = { price: Number(d.price), at: now }; } }
          histSet(hist);
        }
        paint();
        return true;
      }
      var code = (res && res.json && res.json.error) || '';
      if(res && res.status === 0) STATE.err = t('offline');
      else if(code === 'flights_token_missing' || code === 'not_found' || code === 'not_implemented' || res.status === 404 || res.status === 405 || res.status === 501) STATE.err = t('pending');
      else STATE.err = t('unavailable');
      paint();
      return false;
    }, function(){
      if(to) clearTimeout(to);
      if(seq !== STATE.seq) return false;
      STATE.loading = false;
      STATE.err = t('offline');
      paint();
      return false;
    });
  }
  function open(origin){
    var m = ensureDom();
    modal.hidden = false;
    paint();
    load(origin || STATE.origin, false);
    return true;
  }
  function close(){
    if(modal) modal.hidden = true;
    return true;
  }
  function init(){
    try{ ensureCss(); }catch(e0){}
    try{
      document.addEventListener('keydown', function(ev){ if(modal && !modal.hidden && ev && (ev.key === 'Escape' || ev.keyCode === 27)) close(); });
    }catch(e1){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb347Flights = { version: 347, open: open, close: close, load: load, paint: paint, state: function(){ return STATE; }, origins: ORIGINS, iata: IATA, t: t, T: T, workerBase: workerBase };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
