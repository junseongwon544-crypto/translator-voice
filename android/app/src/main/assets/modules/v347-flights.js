/* =====================================================================
   v347 ⑱ 🔥 뚝 떨어진 항공권 — 특가 피드 UI (GET /flights/deals)
   v358 업데이트:
     · 기간 표기 `3.2(화) - 3.9(화)` + `8일` (연도 X · 월.일 + 요일 · 7개 국어 요일)
     · returnDate 없으면 편도 표기(왕복 문구 제거)
     · dropPct/avgPrice 가 오면 20% 이상만 렌더 + `-24%` 배지 · 0건이면 빈 상태 문구
       (필드가 없을 때(워커 v359 이전)는 기존처럼 방어 코드로 동작)
     · 정렬 토글 `↑↓ 할인율순` / `가격순` (기본 할인율순)
     · 하단 안내문 교체 + `최근 업데이트: 12월 25일 18시 53분` 표시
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
    empty:{ko:'지금은 뚝 떨어진 특가가 없어요', en:'No big flight drops right now', ja:'今は大きく下がった特価がありません', zh:'目前没有大降价的机票', th:'ตอนนี้ยังไม่มีดีลลดแรง', vi:'Hiện chưa có vé giảm sâu', es:'Ahora no hay grandes bajadas'},
    lowest:{ko:'최저가', en:'Lowest', ja:'最安', zh:'最低价', th:'ราคาต่ำสุด', vi:'Rẻ nhất', es:'Mínimo'},
    drop:{ko:'-{p}%', en:'-{p}%', ja:'-{p}%', zh:'-{p}%', th:'-{p}%', vi:'-{p}%', es:'-{p}%'},
    direct:{ko:'직항', en:'Direct', ja:'直行', zh:'直飞', th:'ตรง', vi:'Bay thẳng', es:'Directo'},
    stops:{ko:'경유 {n}회', en:'{n} stop(s)', ja:'乗り継ぎ{n}回', zh:'经停{n}次', th:'ต่อเครื่อง {n} ครั้ง', vi:'Quá cảnh {n}', es:'{n} escala(s)'},
    book:{ko:'예약 페이지 열기 →', en:'Open booking page →', ja:'予約ページを開く →', zh:'打开预订页面 →', th:'เปิดหน้าจอง →', vi:'Mở trang đặt vé →', es:'Abrir página de reserva →'},
    notice:{ko:'이 화면의 항공권 정보는 여러 예약처의 가격을 모아 비교해 보여 드리는 안내예요. 예약·결제·변경·환불은 각 항공사·예약처에서 진행해요. 가격은 수시로 변할 수 있어요.',
      en:'Flight information here compares prices gathered from multiple booking sites. Booking, payment, changes and refunds are handled by each airline or booking site. Prices can change at any time.',
      ja:'この画面の航空券情報は、複数の予約サイトの価格を集めて比較して表示しています。予約・決済・変更・払い戻しは各航空会社・予約サイトで行われます。価格は随時変わることがあります。',
      zh:'本页面的机票信息汇总比较了多个预订网站的价格。预订、支付、改签和退款由各航空公司或预订网站办理。价格可能会随时变动。',
      th:'ข้อมูลตั๋วเครื่องบินในหน้านี้รวบรวมและเปรียบเทียบราคาจากหลายเว็บไซต์จอง การจอง ชำระเงิน เปลี่ยนแปลง หรือคืนเงิน ดำเนินการโดยสายการบินหรือเว็บไซต์จองแต่ละแห่ง ราคาอาจเปลี่ยนแปลงได้ตลอดเวลา',
      vi:'Thông tin vé máy bay trên màn hình này tổng hợp và so sánh giá từ nhiều trang đặt vé. Việc đặt, thanh toán, thay đổi và hoàn vé do từng hãng bay hoặc trang đặt vé thực hiện. Giá có thể thay đổi bất cứ lúc nào.',
      es:'La información de vuelos de esta pantalla reúne y compara precios de varias webs de reserva. La reserva, el pago, los cambios y los reembolsos los gestiona cada aerolínea o web de reserva. Los precios pueden cambiar en cualquier momento.'},
    updatedFull:{ko:'최근 업데이트: {m}월 {d}일 {h}시 {mi}분', en:'Last updated: {mon} {d}, {h}:{mi}', ja:'最終更新: {m}月{d}日 {h}時{mi}分', zh:'最近更新: {m}月{d}日 {h}时{mi}分', th:'อัปเดตล่าสุด: {d}/{m} {h}:{mi}', vi:'Cập nhật lúc: {h}:{mi} {d}/{m}', es:'Actualizado: {d}/{m} {h}:{mi}'},
    sortDrop:{ko:'↑↓ 할인율순', en:'↑↓ Best discount', ja:'↑↓ 割引率順', zh:'↑↓ 折扣率', th:'↑↓ ตามส่วนลด', vi:'↑↓ Theo giảm giá', es:'↑↓ Descuento'},
    sortPrice:{ko:'가격순', en:'Price', ja:'価格順', zh:'价格', th:'ตามราคา', vi:'Theo giá', es:'Precio'},
    roundTrip:{ko:'왕복', en:'Round trip', ja:'往復', zh:'往返', th:'ไป-กลับ', vi:'Khứ hồi', es:'Ida y vuelta'},
    oneWay:{ko:'편도', en:'One way', ja:'片道', zh:'单程', th:'เที่ยวเดียว', vi:'Một chiều', es:'Solo ida'},
    days:{ko:'{n}일', en:'{n} days', ja:'{n}日', zh:'{n}天', th:'{n} วัน', vi:'{n} ngày', es:'{n} días'},
    via:{ko:'출발', en:'From', ja:'出発', zh:'出发', th:'ออกจาก', vi:'Từ', es:'Desde'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  var ORIGINS = [
    { code:'PUS', flag:'🇰🇷', ko:'부산·김해', name:{ko:'김해', en:'Gimhae', ja:'金海', zh:'金海', th:'กิมแฮ', vi:'Gimhae', es:'Gimhae'} },
    { code:'ICN', flag:'🇰🇷', ko:'인천', name:{ko:'인천', en:'Incheon', ja:'仁川', zh:'仁川', th:'อินชอน', vi:'Incheon', es:'Incheon'} },
    { code:'TAE', flag:'🇰🇷', ko:'대구', name:{ko:'대구', en:'Daegu', ja:'大邱', zh:'大邱', th:'แทกู', vi:'Daegu', es:'Daegu'} }
  ];
  var IATA = { BKK:'방콕', HKT:'푸켓', CNX:'치앙마이', NRT:'도쿄 나리타', HND:'도쿄 하네다', KIX:'오사카', FUK:'후쿠오카', CTS:'삿포로', OKA:'오키나와', TPE:'타이베이', HKG:'홍콩', SIN:'싱가포르', SGN:'호치민', DAD:'다낭', HAN:'하노이', KUL:'쿠알라룸푸르', MNL:'마닐라', CEB:'세부', DPS:'발리', DEL:'델리', SYD:'시드니', GUM:'괌', SAW:'이스탄불', CDG:'파리', FRA:'프랑크푸르트', LAX:'로스앤젤레스', JFK:'뉴욕', KMG:'쿤밍', PEK:'베이징', PVG:'상하이', UBN:'울란바토르', VVO:'블라디보스토크', TAK:'다카마쓰' };
  var EN_CITY = { BKK:'Bangkok', HKT:'Phuket', CNX:'Chiang Mai', NRT:'Tokyo Narita', HND:'Tokyo Haneda', KIX:'Osaka', FUK:'Fukuoka', CTS:'Sapporo', OKA:'Okinawa', TPE:'Taipei', HKG:'Hong Kong', SIN:'Singapore', SGN:'Ho Chi Minh', DAD:'Da Nang', HAN:'Hanoi', KUL:'Kuala Lumpur', MNL:'Manila', CEB:'Cebu', DPS:'Bali', DEL:'Delhi', SYD:'Sydney', GUM:'Guam', SAW:'Istanbul', CDG:'Paris', FRA:'Frankfurt', LAX:'Los Angeles', JFK:'New York', KMG:'Kunming', PEK:'Beijing', PVG:'Shanghai', UBN:'Ulaanbaatar', VVO:'Vladivostok', TAK:'Takamatsu' };
  var DEST_CC = { BKK:'TH', HKT:'TH', CNX:'TH', NRT:'JP', HND:'JP', KIX:'JP', FUK:'JP', CTS:'JP', OKA:'JP', TAK:'JP', TPE:'TW', HKG:'HK', SIN:'SG', SGN:'VN', DAD:'VN', HAN:'VN', KUL:'MY', MNL:'PH', CEB:'PH', DPS:'ID', DEL:'IN', SYD:'AU', GUM:'GU', SAW:'TR', CDG:'FR', FRA:'DE', LAX:'US', JFK:'US', KMG:'CN', PEK:'CN', PVG:'CN', UBN:'MN', VVO:'RU' };
  var WEEK = {
    ko:['일','월','화','수','목','금','토'],
    en:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],
    ja:['日','月','火','水','木','金','土'],
    zh:['周日','周一','周二','周三','周四','周五','周六'],
    th:['อา','จ','อ','พ','พฤ','ศ','ส'],
    vi:['CN','T2','T3','T4','T5','T6','T7'],
    es:['dom','lun','mar','mié','jue','vie','sáb']
  };
  var MON_EN = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  var MIN_DROP = 20;   /* v358: 평균 대비 20% 이상 저렴한 카드만 (확정 2026-12-25 19:24) */
  var LS_SORT = 'jb358_flight_sort_v1';
  var STATE = { origin: 'PUS', loading: false, err: '', deals: [], cachedAt: 0, notice: '', seq: 0, drops: {}, sort: 'drop', fieldMode: false };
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
      '#v347DealsChips{display:flex;gap:6px;padding:0 14px 6px;flex-wrap:wrap;align-items:center}' +
      '.v347dchip{display:inline-flex;align-items:center;gap:4px;padding:7px 11px;border-radius:999px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:800;cursor:pointer}' +
      '.v347dchip.on{background:var(--accent,#f59e0b);border-color:var(--accent,#f59e0b);color:#111827}' +
      '#v347DealsSort{display:flex;gap:6px;padding:0 14px 8px}' +
      '.v347dsort{flex:1 1 0;min-width:0;display:inline-flex;align-items:center;justify-content:center;gap:4px;min-height:32px;padding:5px 8px;border-radius:10px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--sub,#64748b);font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
      '.v347dsort.on{background:var(--soft,#fffbeb);border-color:var(--accent,#f59e0b);color:var(--accent-ink,#b45309)}' +
      '#v347DealsBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:0 14px 10px}' +
      '.v347dnote{margin:8px 0;padding:14px 12px;border-radius:14px;border:1.5px dashed var(--line,#cbd5e1);background:var(--soft,#f8fafc);font-size:12.5px;font-weight:800;line-height:1.5;text-align:center;color:var(--ink,#0f172a);word-break:keep-all}' +
      '.v347ddeal{display:flex;flex-direction:column;gap:5px;width:100%;box-sizing:border-box;text-align:left;margin:0 0 8px;padding:11px 12px;border-radius:15px;border:1px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;cursor:pointer}' +
      '.v347dtop{display:flex;align-items:center;gap:6px;min-width:0}' +
      '.v347dflag{flex:0 0 auto;font-size:16px;line-height:1}' +
      '.v347droute{flex:1 1 auto;min-width:0;font-size:14.5px;font-weight:900;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
      '.v347droute small{font-size:11.5px;font-weight:900;color:var(--accent-ink,#b45309)}' +
      '.v347ddrop{flex:0 0 auto;padding:2px 8px;border-radius:999px;background:#fee2e2;color:#b91c1c;font-size:13px;font-weight:900;line-height:1.25;white-space:nowrap}' +
      'html[data-theme="dark"] .v347ddrop{background:#4c1d1d;color:#fecaca}' +
      '.v347dlow{flex:0 0 auto;padding:2px 7px;border-radius:999px;background:#dcfce7;color:#166534;font-size:10.5px;font-weight:900;white-space:nowrap}' +
      'html[data-theme="dark"] .v347dlow{background:#14351f;color:#86efac}' +
      '.v347dprice{flex:0 0 auto;font-size:18px;font-weight:900;letter-spacing:-.3px;white-space:nowrap;margin-left:auto}' +
      '.v347dmeta{font-size:11.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.4}' +
      '.v347dbottom{display:flex;align-items:center;gap:6px;min-width:0}' +
      '.v347dbook{flex:0 0 auto;font-size:11.5px;font-weight:900;color:var(--accent-ink,#b45309);white-space:nowrap}' +
      '#v347DealsFoot{flex:0 0 auto;display:flex;flex-direction:column;gap:4px;padding:8px 14px calc(10px + env(safe-area-inset-bottom,0px));border-top:1px solid var(--line,#e2e8f0)}' +
      '#v347DealsNote{margin:0;font-size:10.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.4;word-break:keep-all}' +
      '#v347DealsUpd{margin:0;font-size:10.5px;font-weight:800;color:var(--sub,#64748b);line-height:1.35}' +
      '#v347DealsRefresh{flex:0 0 auto;align-self:flex-end;margin-top:4px;padding:8px 11px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}';
    (document.head || document.documentElement).appendChild(st);
  }
  function fmtWon(n){
    var v = Math.round(Number(n) || 0);
    if(lang() !== 'ko'){
      try{ return '₩' + v.toLocaleString('en-US'); }catch(e0){ return '₩' + v; }
    }
    try{ return v.toLocaleString('ko-KR') + '원'; }catch(e){ return String(v) + '원'; }
  }
  function pad2(n){ return (n < 10 ? '0' : '') + n; }
  function parseYmd(s){
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(s || ''));
    if(!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3];
    var dt = new Date(y, mo - 1, d);
    if(dt.getFullYear() !== y || dt.getMonth() !== mo - 1 || dt.getDate() !== d) return null;
    return { y:y, m:mo, d:d, wd:dt.getDay(), t:dt.getTime() };
  }
  function fmtDay(s){
    var p = parseYmd(s); if(!p) return String(s || '');
    var lg = lang(); var w = (WEEK[lg] || WEEK.en)[p.wd];
    if(lg === 'ko') return p.m + '.' + p.d + '(' + w + ')';
    return p.m + '/' + p.d + ' (' + w + ')';
  }
  function daysOf(d){
    var a = parseYmd(d && d.departDate), b = parseYmd(d && d.returnDate);
    if(!a || !b) return 0;
    var n = Math.round((b.t - a.t) / 86400000) + 1;
    return n > 0 ? n : 0;
  }
  function daysText(n){
    n = Number(n) || 0; if(n <= 0) return '';
    if(lang() === 'en' && n === 1) return '1 day';
    return t('days', { n:n });
  }
  function tripLabel(d){ return parseYmd(d && d.returnDate) ? t('roundTrip') : t('oneWay'); }
  function periodText(d){
    var a = parseYmd(d && d.departDate), b = parseYmd(d && d.returnDate);
    if(!a) return '';
    if(b) return fmtDay(d.departDate) + ' - ' + fmtDay(d.returnDate);
    return fmtDay(d.departDate);
  }
  function updatedFull(ms){
    var n = Number(ms) || 0; if(!n) return '';
    var d; try{ d = new Date(n); }catch(e0){ return ''; }
    if(isNaN(d.getTime())) return '';
    var m = d.getMonth() + 1, day = d.getDate(), h = d.getHours(), mi = pad2(d.getMinutes());
    var s = L(T.updatedFull);
    var vars = { m:m, d:day, h:h, mi:mi, mon:MON_EN[d.getMonth()] };
    for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); }
    return s;
  }
  function originName(code){
    var c = String(code || STATE.origin || '').toUpperCase();
    for(var i = 0; i < ORIGINS.length; i++){ if(ORIGINS[i].code === c) return L(ORIGINS[i].name) || ORIGINS[i].ko; }
    return c;
  }
  function cityName(code){
    var c = String(code || '').toUpperCase();
    if(lang() === 'ko') return IATA[c] || c;
    return EN_CITY[c] || IATA[c] || c;
  }
  function flagOf(code){
    var cc = DEST_CC[String(code || '').toUpperCase()];
    if(!cc) return '🌏';
    try{
      var out = '';
      for(var i = 0; i < cc.length; i++) out += String.fromCodePoint(0x1F1E6 + cc.charCodeAt(i) - 65);
      return out;
    }catch(e){ return '🌏'; }
  }
  function fmtTime(ms){
    var n = Number(ms) || 0; if(!n) return '';
    try{ var d = new Date(n); var hh = pad2(d.getHours()), mm = pad2(d.getMinutes()); return hh + ':' + mm; }catch(e){ return ''; }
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
  /* ---- v358: dropPct/avgPrice 필드 처리 ---- */
  function hasOwn(o, k){ try{ return Object.prototype.hasOwnProperty.call(o, k); }catch(e){ return false; } }
  function dropOf(d){
    if(!d) return null;
    if(hasOwn(d, 'dropPct')){
      var v = d.dropPct;
      if(v === null || v === undefined || v === '') return null;
      var n = Number(v);
      return isFinite(n) ? n : null;
    }
    return null;
  }
  function fieldModeOf(list){
    for(var i = 0; i < list.length; i++){
      var d = list[i];
      if(d && (hasOwn(d, 'dropPct') || hasOwn(d, 'avgPrice'))) return true;
    }
    return false;
  }
  function filterDeals(list){
    var arr = list || [];
    var fm = fieldModeOf(arr);
    STATE.fieldMode = fm;
    if(!fm) return arr.slice(0);          /* 워커 v359 이전: 기존처럼 전부 표시 */
    var out = [];
    for(var i = 0; i < arr.length; i++){
      var p = dropOf(arr[i]);
      if(p !== null && p >= MIN_DROP) out.push(arr[i]);
    }
    return out;
  }
  function sortDeals(list){
    var a = (list || []).slice(0);
    var fm = STATE.fieldMode;
    if(STATE.sort === 'price' || !fm){
      a.sort(function(x, y){ return (Number(x.price) || 0) - (Number(y.price) || 0); });
    } else {
      a.sort(function(x, y){
        var dx = dropOf(x), dy = dropOf(y);
        dx = (dx === null) ? -1 : dx; dy = (dy === null) ? -1 : dy;
        if(dy !== dx) return dy - dx;
        return (Number(x.price) || 0) - (Number(y.price) || 0);
      });
    }
    return a;
  }
  function visibleDeals(){
    var out = filterDeals(STATE.deals);
    return sortDeals(out);
  }
  function pctText(p){
    var n = Number(p) || 0;
    var r = (Math.abs(n) >= 100) ? Math.round(n) : Math.round(n * 10) / 10;
    return String(r);
  }
  function setSort(s){
    STATE.sort = (s === 'price') ? 'price' : 'drop';
    try{ localStorage.setItem(LS_SORT, STATE.sort); }catch(e){}
    paint();
    return STATE.sort;
  }
  function sortTravel(){
    try{ var v = localStorage.getItem(LS_SORT); if(v === 'price' || v === 'drop') STATE.sort = v; }catch(e){}
  }
  sortTravel();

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
        '<div id="v347DealsSort" role="group"></div>' +
        '<div id="v347DealsBody"></div>' +
        '<div id="v347DealsFoot"><p id="v347DealsNote"></p><p id="v347DealsUpd"></p><button type="button" id="v347DealsRefresh"></button></div>' +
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
    var sortBox = document.getElementById('v347DealsSort');
    sortBox.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 5){ try{ if(n.getAttribute){ var s = n.getAttribute('data-v347-sort'); if(s){ setSort(s); return; } } }catch(e0){} n = n.parentNode; d++; }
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
    var sortHtml = '<button type="button" class="v347dsort' + (STATE.sort === 'drop' ? ' on' : '') + '" data-v347-sort="drop" aria-pressed="' + (STATE.sort === 'drop') + '">' + esc(t('sortDrop')) + '</button>' +
      '<button type="button" class="v347dsort' + (STATE.sort === 'price' ? ' on' : '') + '" data-v347-sort="price" aria-pressed="' + (STATE.sort === 'price') + '">' + esc(t('sortPrice')) + '</button>';
    q('v347DealsSort').innerHTML = sortHtml;
    var body = q('v347DealsBody');
    var vis = visibleDeals();
    STATE.fieldMode = fieldModeOf(STATE.deals);
    if(STATE.loading){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus">' + esc(t('loading')) + '</div>'; }
    else if(STATE.err){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus" data-v347-err="' + esc(STATE.err) + '">' + esc(STATE.err) + '</div>'; }
    else if(!vis.length){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus" data-v347-err="empty">' + esc(t('empty')) + '</div>'; }
    else {
      var hist = histGet();
      var cheapest = null, cheapestPrice = Infinity;
      for(var c0 = 0; c0 < vis.length; c0++){ var pr = Number(vis[c0].price) || 0; if(pr > 0 && pr < cheapestPrice){ cheapestPrice = pr; cheapest = vis[c0]; } }
      var h = '';
      for(var j = 0; j < vis.length; j++){
        var d = vis[j] || {};
        var dest = String(d.destination || '').toUpperCase();
        var pct = (STATE.fieldMode && dropOf(d) !== null) ? dropOf(d) : dropPct(d, hist);
        var nm = cityName(dest);
        var stops = Number(d.changes) || 0;
        var days = daysOf(d);
        var meta = periodText(d) + (periodText(d) ? ' · ' : '') + tripLabel(d) + ' · ' + (stops ? t('stops', { n: stops }) : t('direct'));
        var isLow = (cheapest && d === cheapest && Number(d.price) > 0);
        h += '<button type="button" class="v347ddeal" data-v347-deal="' + esc(dest) + '" data-v347-link="' + esc(d.link || '') + '" data-v347-drop="' + (pct != null && pct > 0 ? esc(pctText(pct)) : '') + '">' +
          '<div class="v347dtop">' +
            '<span class="v347dflag" aria-hidden="true">' + flagOf(dest) + '</span>' +
            '<span class="v347droute">' + esc(originName(d.origin || STATE.origin)) + ' ↔ ' + esc(nm) + (days ? ' <small class="v347ddays">' + esc(daysText(days)) + '</small>' : '') + '</span>' +
            (pct != null && pct > 0 ? '<span class="v347ddrop">' + esc(t('drop', { p: pctText(pct) })) + '</span>' : '') +
          '</div>' +
          '<div class="v347dmeta">' + esc(meta) + '</div>' +
          '<div class="v347dbottom">' +
            (isLow ? '<span class="v347dlow">' + esc(t('lowest')) + '</span>' : '') +
            '<span class="v347dprice">' + esc(fmtWon(d.price)) + '</span>' +
            '<span class="v347dbook">' + esc(t('book')) + '</span>' +
          '</div>' +
        '</button>';
      }
      body.innerHTML = h;
    }
    q('v347DealsNote').textContent = t('notice');
    var upd = updatedFull(STATE.cachedAt);
    q('v347DealsUpd').textContent = upd;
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
      window.jb347Flights = {
        version: 358, open: open, close: close, load: load, paint: paint, state: function(){ return STATE; }, origins: ORIGINS, iata: IATA, t: t, T: T, workerBase: workerBase,
        fmtDay: fmtDay, daysOf: daysOf, daysText: daysText, tripLabel: tripLabel, periodText: periodText, updatedFull: updatedFull,
        originName: originName, cityName: cityName, flagOf: flagOf, dropOf: dropOf, fieldModeOf: fieldModeOf, filterDeals: filterDeals,
        sortDeals: sortDeals, visibleDeals: visibleDeals, pctText: pctText, setSort: setSort, MIN_DROP: MIN_DROP, LS_SORT: LS_SORT
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
