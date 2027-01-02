/* =====================================================================
   v347 ⑱ 🔥 뚝 떨어진 항공권 — 특가 피드 UI (GET /flights/deals)
   v360 업데이트:
     · 카드에 항공사·편명(BX 655 → 에어부산 BX 655) · 출발/도착 시각(+1) · 소요 시간(duration_to) · 평균가(`평균 421,133원`) 표시
       (departure_at/return_at/duration_to/airline/flight_number/avgPrice 필드가 있을 때만 · 없으면 기존 카드 그대로)
     · 요청에 locale=<앱 언어> 포함 → 워커가 통화 자동 매핑(ko=krw · en=usd · ja=jpy …) · 응답 currency 로 가격 표기
     · 통화·언어별로 가격 기록(hist) 키 분리 · 언어 바뀌면 목록 다시 불러오기 · 0건 빈 상태에 새로고침 버튼
     · 카드 탭 → 노선 상세 시트(modules/v360-flights-detail.js) · 🔔 가격 알림 버튼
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
    title:{ko:'🔥 뚝 떨어진 항공권', en:'🔥 Flight price drops', ja:'🔥 急落した航空券', zh:'🔥 大降价机票', th:'🔥 ตั๋วเครื่องบินราคาตก', vi:'🔥 Vé máy bay giảm sâu', es:'🔥 Billetes que caen', ru:'🔥Снижение цен на авиабилеты'},
    lead:{ko:'평소보다 확 떨어진 특가만 골라 보여 줘요 · 가격·경유·수하물 조건은 예약 화면에서 꼭 확인하세요', en:'Only genuinely big drops · always check price, stops and baggage on the booking page', ja:'本当に大きく下がった特価だけ · 価格・乗り継ぎ・荷物条件は予約画面で必ず確認してください', zh:'只选确实大幅降价的机票 · 价格、经停和行李条件请在预订页面确认', th:'เลือกเฉพาะราคาที่ลดลงจริง · โปรดตรวจสอบราคา จุดต่อเครื่อง และสัมภาระในหน้า reserva', vi:'Chỉ những vé giảm thật sâu · luôn kiểm tra giá, quá cảnh và hành lý ở trang đặt vé', es:'Solo bajadas reales · revisa precio, escalas y equipaje en la página de reserva', ru:'Только по-настоящему большие скидки · всегда проверяйте цену, остановки и багаж на странице бронирования.'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    refresh:{ko:'🔄 새로고침', en:'🔄 Refresh', ja:'🔄 更新', zh:'🔄 刷新', th:'🔄 รีเฟรช', vi:'🔄 Làm mới', es:'🔄 Actualizar', ru:'🔄 Обновить'},
    loading:{ko:'특가를 찾는 중이에요…', en:'Looking for price drops…', ja:'特価を探しています…', zh:'正在找特价…', th:'กำลังค้นหาดีลราคาพิเศษ…', vi:'Đang tìm vé giảm giá…', es:'Buscando bajadas…', ru:'Ждем снижения цен…'},
    offline:{ko:'📶 인터넷에 연결되면 항공권 특가를 불러와요', en:'📶 Connect to the internet to load flight price drops', ja:'📶 インターネットに接続すると航空券の特価を読み込みます', zh:'📶 连接网络后即可加载机票特价', th:'📶 เชื่อมต่ออินเทอร์เน็ตเพื่อโหลดตั๋วราคาพิเศษ', vi:'📶 Kết nối mạng để tải vé giảm giá', es:'📶 Conéctate a internet para cargar las bajadas de vuelos', ru:'📶 Подключитесь к Интернету, чтобы загрузить информацию о снижении цен на авиабилеты.'},
    pending:{ko:'🧩 특가 피드를 준비 중이에요 · 서버가 연결되면 평소보다 싸게 떨어진 항공권만 여기에 보여요', en:'🧩 The deals feed is being prepared · once the server is live, only big flight drops will appear here', ja:'🧩 特価フィードを準備中です · サーバーがつながると普段より大きく下がった航空券だけがここに表示されます', zh:'🧩 特价推送正在准备中 · 服务器连接后将只显示大幅降价的机票', th:'🧩 กำลังเตรียมฟีดดีลพิเศษ · เมื่อเซิร์ฟเวอร์พร้อมจะแสดงเฉพาะตั๋วที่ลดมากกว่าปกติ', vi:'🧩 Đang chuẩn bị bảng vé giảm giá · khi máy chủ sẵn sàng sẽ hiển thị vé giảm sâu', es:'🧩 Preparando el tablón de ofertas · cuando el servidor esté listo verás aquí solo bajadas reales', ru:'🧩 Лента предложений находится в стадии подготовки · как только сервер заработает, здесь будут появляться только крупные скидки'},
    unavailable:{ko:'⏳ 지금은 항공권 정보를 불러올 수 없어요 · 잠시 후 다시 시도해 주세요', en:'⏳ Could not load flight information now · please try again shortly', ja:'⏳ 今は航空券情報を読み込めません · しばらくしてから再試行してください', zh:'⏳ 暂时无法加载机票信息 · 请稍后重试', th:'⏳ ตอนนี้โหลดข้อมูลตั๋วไม่ได้ · โปรดลองใหม่ภายหลัง', vi:'⏳ Hiện chưa tải được thông tin vé · hãy thử lại sau', es:'⏳ No se pudo cargar la información de vuelos · inténtalo en un momento', ru:'⏳ Не удалось загрузить информацию о рейсе · повторите попытку позже.'},
    empty:{ko:'지금은 뚝 떨어진 특가가 없어요', en:'No big flight drops right now', ja:'今は大きく下がった特価がありません', zh:'目前没有大降价的机票', th:'ตอนนี้ยังไม่มีดีลลดแรง', vi:'Hiện chưa có vé giảm sâu', es:'Ahora no hay grandes bajadas', ru:'Сейчас больших рейсов не будет'},
    lowest:{ko:'최저가', en:'Lowest', ja:'最安', zh:'最低价', th:'ราคาต่ำสุด', vi:'Rẻ nhất', es:'Mínimo', ru:'Самый низкий'},
    drop:{ko:'-{p}%', en:'-{p}%', ja:'-{p}%', zh:'-{p}%', th:'-{p}%', vi:'-{p}%', es:'-{p}%', ru:'-{p}%'},
    direct:{ko:'직항', en:'Direct', ja:'直行', zh:'直飞', th:'ตรง', vi:'Bay thẳng', es:'Directo', ru:'Прямой'},
    stops:{ko:'경유 {n}회', en:'{n} stop(s)', ja:'乗り継ぎ{n}回', zh:'经停{n}次', th:'ต่อเครื่อง {n} ครั้ง', vi:'Quá cảnh {n}', es:'{n} escala(s)', ru:'{n} остановки(и)'},
    book:{ko:'예약 페이지 열기 →', en:'Open booking page →', ja:'予約ページを開く →', zh:'打开预订页面 →', th:'เปิดหน้าจอง →', vi:'Mở trang đặt vé →', es:'Abrir página de reserva →', ru:'Открыть страницу бронирования →'},
    notice:{ko:'이 화면의 항공권 정보는 여러 예약처의 가격을 모아 비교해 보여 드리는 안내예요. 예약·결제·변경·환불은 각 항공사·예약처에서 진행해요. 가격은 수시로 변할 수 있어요.',
      en:'Flight information here compares prices gathered from multiple booking sites. Booking, payment, changes and refunds are handled by each airline or booking site. Prices can change at any time.',
      ja:'この画面の航空券情報は、複数の予約サイトの価格を集めて比較して表示しています。予約・決済・変更・払い戻しは各航空会社・予約サイトで行われます。価格は随時変わることがあります。',
      zh:'本页面的机票信息汇总比较了多个预订网站的价格。预订、支付、改签和退款由各航空公司或预订网站办理。价格可能会随时变动。',
      th:'ข้อมูลตั๋วเครื่องบินในหน้านี้รวบรวมและเปรียบเทียบราคาจากหลายเว็บไซต์จอง การจอง ชำระเงิน เปลี่ยนแปลง หรือคืนเงิน ดำเนินการโดยสายการบินหรือเว็บไซต์จองแต่ละแห่ง ราคาอาจเปลี่ยนแปลงได้ตลอดเวลา',
      vi:'Thông tin vé máy bay trên màn hình này tổng hợp và so sánh giá từ nhiều trang đặt vé. Việc đặt, thanh toán, thay đổi và hoàn vé do từng hãng bay hoặc trang đặt vé thực hiện. Giá có thể thay đổi bất cứ lúc nào.',
      es:'La información de vuelos de esta pantalla reúne y compara precios de varias webs de reserva. La reserva, el pago, los cambios y los reembolsos los gestiona cada aerolínea o web de reserva. Los precios pueden cambiar en cualquier momento.', ru:'В информации о рейсах здесь сравниваются цены, собранные с нескольких сайтов бронирования. Бронирование, оплата, изменения и возврат средств осуществляются каждой авиакомпанией или сайтом бронирования. Цены могут измениться в любой момент.'},
    updatedFull:{ko:'최근 업데이트: {m}월 {d}일 {h}시 {mi}분', en:'Last updated: {mon} {d}, {h}:{mi}', ja:'最終更新: {m}月{d}日 {h}時{mi}分', zh:'最近更新: {m}月{d}日 {h}时{mi}分', th:'อัปเดตล่าสุด: {d}/{m} {h}:{mi}', vi:'Cập nhật lúc: {h}:{mi} {d}/{m}', es:'Actualizado: {d}/{m} {h}:{mi}', ru:'Последнее обновление: {mon} {d}, {h}:{mi}'},
    sortDrop:{ko:'↑↓ 할인율순', en:'↑↓ Best discount', ja:'↑↓ 割引率順', zh:'↑↓ 折扣率', th:'↑↓ ตามส่วนลด', vi:'↑↓ Theo giảm giá', es:'↑↓ Descuento', ru:'↑↓ Лучшая скидка'},
    sortPrice:{ko:'가격순', en:'Price', ja:'価格順', zh:'价格', th:'ตามราคา', vi:'Theo giá', es:'Precio', ru:'Цена'},
    roundTrip:{ko:'왕복', en:'Round trip', ja:'往復', zh:'往返', th:'ไป-กลับ', vi:'Khứ hồi', es:'Ida y vuelta', ru:'Поездка туда и обратно'},
    oneWay:{ko:'편도', en:'One way', ja:'片道', zh:'单程', th:'เที่ยวเดียว', vi:'Một chiều', es:'Solo ida', ru:'В одну сторону'},
    days:{ko:'{n}일', en:'{n} days', ja:'{n}日', zh:'{n}天', th:'{n} วัน', vi:'{n} ngày', es:'{n} días', ru:'{n} дней'},
    via:{ko:'출발', en:'From', ja:'出発', zh:'出发', th:'ออกจาก', vi:'Từ', es:'Desde', ru:'От'},
    dep:{ko:'출발 {t}', en:'Departs {t}', ja:'出発 {t}', zh:'出发 {t}', th:'ออก {t}', vi:'Khởi hành {t}', es:'Sale {t}', ru:'Отправляется {t}'},
    arr:{ko:'도착 {t}', en:'Arrives {t}', ja:'到着 {t}', zh:'到达 {t}', th:'ถึง {t}', vi:'Đến {t}', es:'Llega {t}', ru:'Прибывает {t}'},
    durHM:{ko:'{h}시간 {m}분', en:'{h}h {m}m', ja:'{h}時間{m}分', zh:'{h}小时{m}分', th:'{h} ชม. {m} น.', vi:'{h} giờ {m} phút', es:'{h} h {m} min', ru:'{h}ч {m}м'},
    durH:{ko:'{h}시간', en:'{h}h', ja:'{h}時間', zh:'{h}小时', th:'{h} ชม.', vi:'{h} giờ', es:'{h} h', ru:'{h}ч'},
    durM:{ko:'{m}분', en:'{m}m', ja:'{m}分', zh:'{m}分', th:'{m} น.', vi:'{m} phút', es:'{m} min', ru:'{m}м'},
    avg:{ko:'평균 {p}', en:'Avg {p}', ja:'平均 {p}', zh:'均价 {p}', th:'เฉลี่ย {p}', vi:'TB {p}', es:'Media {p}', ru:'Среднее {p}'},
    alertBtn:{ko:'🔔 가격 알림', en:'🔔 Price alert', ja:'🔔 価格アラート', zh:'🔔 价格提醒', th:'🔔 แจ้งเตือนราคา', vi:'🔔 Báo giá', es:'🔔 Alerta de precio', ru:'🔔 Оповещение о цене'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  /* v359: 예약 링크 언어·통화 자동 매칭 — 앱 언어에 맞춰 locale·currency 파라미터 (기존 값은 덮어쓰기) */
  var LOC_CUR = { ko:['ko','krw'], en:['en','usd'], ja:['ja','jpy'], zh:['zh','cny'], th:['th','thb'], vi:['vi','vnd'], es:['es','eur'] };
  function linkedUrl(u){
    try{
      var s = String(u || ''); if(!s) return '';
      var lc = LOC_CUR[lang()] || LOC_CUR.en;
      var loc = lc[0], cur = lc[1];
      var out = s, hash = '';
      var hi = out.indexOf('#');
      if(hi >= 0){ hash = out.slice(hi); out = out.slice(0, hi); }
      var hadLoc = /([?&])locale=/i.test(out), hadCur = /([?&])currency=/i.test(out);
      if(hadLoc) out = out.replace(/([?&])locale=[^&#]*/i, '$1locale=' + loc);
      if(hadCur) out = out.replace(/([?&])currency=[^&#]*/i, '$1currency=' + cur);
      var add = '';
      if(!hadLoc) add += 'locale=' + loc;
      if(!hadCur) add += (add ? '&' : '') + 'currency=' + cur;
      if(add) out += (out.indexOf('?') >= 0 ? '&' : '?') + add;
      return out + hash;
    }catch(e){ return String(u || ''); }
  }
  var ORIGINS = [
    { code:'PUS', flag:'🇰🇷', ko:'부산·김해', name:{ko:'김해', en:'Gimhae', ja:'金海', zh:'金海', th:'กิมแฮ', vi:'Gimhae', es:'Gimhae', ru:'Кимхэ'} },
    { code:'ICN', flag:'🇰🇷', ko:'인천', name:{ko:'인천', en:'Incheon', ja:'仁川', zh:'仁川', th:'อินชอน', vi:'Incheon', es:'Incheon', ru:'Инчхон'} },
    { code:'TAE', flag:'🇰🇷', ko:'대구', name:{ko:'대구', en:'Daegu', ja:'大邱', zh:'大邱', th:'แทกู', vi:'Daegu', es:'Daegu', ru:'Тэгу'} }
  ];
  /* v359: 도시/공항 코드 → 7개 국어 도시명 [ko, en, ja, zh, th, vi, es, 국가코드] (Travelpayouts IATA 코드 · 모르면 코드 그대로) */
  var CITY_R = {
    /* 🇰🇷 한국 */
    SEL:['서울','Seoul','ソウル','首尔','โซล','Seoul','Seúl','KR'],
    ICN:['인천','Incheon','仁川','仁川','อินชอน','Incheon','Incheon','KR'],
    GMP:['김포','Gimpo','金浦','金浦','กิมโป','Gimpo','Gimpo','KR'],
    PUS:['부산','Busan','釜山','釜山','ปูซาน','Busan','Busan','KR'],
    TAE:['대구','Daegu','大邱','大邱','แทกู','Daegu','Daegu','KR'],
    CJU:['제주','Jeju','済州','济州','เชจู','Jeju','Jeju','KR'],
    CJJ:['청주','Cheongju','清州','清州','ชองจู','Cheongju','Cheongju','KR'],
    KWJ:['광주','Gwangju','光州','光州','กวางจู','Gwangju','Gwangju','KR'],
    YNY:['양양','Yangyang','襄陽','襄阳','ยังยัง','Yangyang','Yangyang','KR'],
    USN:['울산','Ulsan','蔚山','蔚山','อัลซาน','Ulsan','Ulsan','KR'],
    WJU:['원주','Wonju','原州','原州','วอนจู','Wonju','Wonju','KR'],
    KPO:['포항','Pohang','浦項','浦项','โพฮัง','Pohang','Pohang','KR'],
    RSU:['여수','Yeosu','麗水','丽水','ยอซู','Yeosu','Yeosu','KR'],
    /* 🇯🇵 일본 */
    TYO:['도쿄','Tokyo','東京','东京','โตเกียว','Tokyo','Tokio','JP'],
    NRT:['도쿄 나리타','Tokyo Narita','東京 成田','东京 成田','โตเกียว นาริตะ','Tokyo Narita','Tokio Narita','JP'],
    HND:['도쿄 하네다','Tokyo Haneda','東京 羽田','东京 羽田','โตเกียว ฮาเนดะ','Tokyo Haneda','Tokio Haneda','JP'],
    OSA:['오사카','Osaka','大阪','大阪','โอซาก้า','Osaka','Osaka','JP'],
    KIX:['오사카','Osaka','大阪','大阪','โอซาก้า','Osaka','Osaka','JP'],
    ITM:['오사카 이타미','Osaka Itami','大阪 伊丹','大阪 伊丹','โอซาก้า อิตามิ','Osaka Itami','Osaka Itami','JP'],
    FUK:['후쿠오카','Fukuoka','福岡','福冈','ฟุกุโอกะ','Fukuoka','Fukuoka','JP'],
    CTS:['삿포로','Sapporo','札幌','札幌','ซัปโปโร','Sapporo','Sapporo','JP'],
    OKA:['오키나와','Okinawa','沖縄','冲绳','โอกินาวา','Okinawa','Okinawa','JP'],
    TAK:['다카마쓰','Takamatsu','高松','高松','ทากามัตสึ','Takamatsu','Takamatsu','JP'],
    KOJ:['가고시마','Kagoshima','鹿児島','鹿儿岛','คาโกชิมา','Kagoshima','Kagoshima','JP'],
    KMJ:['구마모토','Kumamoto','熊本','熊本','คุมาโมโตะ','Kumamoto','Kumamoto','JP'],
    NGS:['나가사키','Nagasaki','長崎','长崎','นางาซากิ','Nagasaki','Nagasaki','JP'],
    MYJ:['마쓰야마','Matsuyama','松山','松山','มัตสึยามะ','Matsuyama','Matsuyama','JP'],
    HIJ:['히로시마','Hiroshima','広島','广岛','ฮิโรชิมา','Hiroshima','Hiroshima','JP'],
    OKJ:['오카야마','Okayama','岡山','冈山','โอกายามะ','Okayama','Okayama','JP'],
    SDJ:['센다이','Sendai','仙台','仙台','เซ็นได','Sendai','Sendai','JP'],
    HKD:['하코다테','Hakodate','函館','函馆','ฮาโกดาเตะ','Hakodate','Hakodate','JP'],
    AOJ:['아오모리','Aomori','青森','青森','อาโอโมริ','Aomori','Aomori','JP'],
    ISG:['이시가키','Ishigaki','石垣','石垣','อิชิกากิ','Ishigaki','Ishigaki','JP'],
    MMY:['미야코지마','Miyakojima','宮古島','宫古岛','มิยาโกจิมะ','Miyakojima','Miyakojima','JP'],
    ASJ:['아마미','Amami','奄美','奄美','อามามิ','Amami','Amami','JP'],
    /* 🇨🇳 중국 */
    PEK:['베이징','Beijing','北京','北京','ปักกิ่ง','Bắc Kinh','Pekín','CN'],
    BJS:['베이징','Beijing','北京','北京','ปักกิ่ง','Bắc Kinh','Pekín','CN'],
    PKX:['베이징 다싱','Beijing Daxing','北京大興','北京大兴','ปักกิ่งต้าซิง','Bắc Kinh Đại Hưng','Pekín Daxing','CN'],
    PVG:['상하이','Shanghai','上海','上海','เซี่ยงไฮ้','Thượng Hải','Shanghái','CN'],
    SHA:['상하이 훙차오','Shanghai Hongqiao','上海虹橋','上海虹桥','เซี่ยงไฮ้หงเฉียว','Thượng Hải Hồng Kiều','Shanghái Hongqiao','CN'],
    TAO:['칭다오','Qingdao','青島','青岛','ชิงเต่า','Thanh Đảo','Qingdao','CN'],
    YNJ:['옌지','Yanji','延吉','延吉','หยานจี๋','Diên Cát','Yanji','CN'],
    CAN:['광저우','Guangzhou','広州','广州','กว่างโจว','Quảng Châu','Cantón','CN'],
    SZX:['선전','Shenzhen','深セン','深圳','เซินเจิ้น','Thâm Quyến','Shenzhen','CN'],
    CTU:['청두','Chengdu','成都','成都','เฉิงตู','Thành Đô','Chengdu','CN'],
    CKG:['충칭','Chongqing','重慶','重庆','ฉงชิ่ง','Trùng Khánh','Chongqing','CN'],
    XIY:['시안','Xi\'an','西安','西安','ซีอาน','Tây An','Xi\'an','CN'],
    HGH:['항저우','Hangzhou','杭州','杭州','หางโจว','Hàng Châu','Hangzhou','CN'],
    NKG:['난징','Nanjing','南京','南京','หนานจิง','Nam Kinh','Nankín','CN'],
    WUH:['우한','Wuhan','武漢','武汉','อู่ฮั่น','Vũ Hán','Wuhan','CN'],
    CSX:['창사','Changsha','長沙','长沙','ฉางซา','Trường Sa','Changsha','CN'],
    KMG:['쿤밍','Kunming','昆明','昆明','คุนหมิง','Côn Minh','Kunming','CN'],
    HAK:['하이커우','Haikou','海口','海口','ไหโข่ว','Hải Khẩu','Haikou','CN'],
    SYX:['싼야','Sanya','三亜','三亚','ซานย่า','Tam Á','Sanya','CN'],
    HRB:['하얼빈','Harbin','ハルビン','哈尔滨','ฮาร์บิน','Cáp Nhĩ Tân','Harbin','CN'],
    SHE:['선양','Shenyang','瀋陽','沈阳','เฉินหยาง','Thẩm Dương','Shenyang','CN'],
    DLC:['다롄','Dalian','大連','大连','ต้าเหลียน','Đại Liên','Dalian','CN'],
    TSN:['톈진','Tianjin','天津','天津','เทียนจิน','Thiên Tân','Tianjin','CN'],
    TYN:['타이위안','Taiyuan','太原','太原','ไท่หยวน','Thái Nguyên','Taiyuan','CN'],
    LHW:['란저우','Lanzhou','蘭州','兰州','หลานโจว','Lan Châu','Lanzhou','CN'],
    URC:['우루무치','Urumqi','ウルムチ','乌鲁木齐','อุรุมชี','Ürümqi','Urumqi','CN'],
    /* 🇭🇰 홍콩 · 🇲🇴 마카오 · 🇹🇼 대만 */
    HKG:['홍콩','Hong Kong','香港','香港','ฮ่องกง','Hồng Kông','Hong Kong','HK'],
    MFM:['마카오','Macau','マカオ','澳门','มาเก๊า','Ma Cao','Macao','MO'],
    TPE:['타이베이','Taipei','台北','台北','ไทเป','Đài Bắc','Taipéi','TW'],
    TSA:['타이베이 쑹산','Taipei Songshan','台北松山','台北松山','ไทเปซงซาน','Đài Bắc Tùng Sơn','Taipéi Songshan','TW'],
    KHH:['가오슝','Kaohsiung','高雄','高雄','เกาสง','Cao Hùng','Kaohsiung','TW'],
    TNN:['타이난','Tainan','台南','台南','ไถหนาน','Đài Nam','Tainan','TW'],
    RMQ:['타이중','Taichung','台中','台中','ไถจง','Đài Trung','Taichung','TW'],
    /* 🇹🇭 태국 */
    BKK:['방콕','Bangkok','バンコク','曼谷','กรุงเทพฯ','Bangkok','Bangkok','TH'],
    DMK:['방콕 돈므앙','Bangkok Don Mueang','ドンムアン','廊曼','ดอนเมือง','Bangkok Don Mueang','Bangkok Don Mueang','TH'],
    CNX:['치앙마이','Chiang Mai','チェンマイ','清迈','เชียงใหม่','Chiang Mai','Chiang Mai','TH'],
    CEI:['치앙라이','Chiang Rai','チェンライ','清莱','เชียงราย','Chiang Rai','Chiang Rai','TH'],
    HKT:['푸켓','Phuket','プーケット','普吉岛','ภูเก็ต','Phuket','Phuket','TH'],
    USM:['꼬사무이','Koh Samui','サムイ島','苏梅岛','เกาะสมุย','Koh Samui','Koh Samui','TH'],
    KBV:['끄라비','Krabi','クラビ','甲米','กระบี่','Krabi','Krabi','TH'],
    HDY:['핫야이','Hat Yai','ハートヤイ','合艾','หาดใหญ่','Hat Yai','Hat Yai','TH'],
    UTP:['파타야','Pattaya','パタヤ','芭堤雅','พัทยา','Pattaya','Pattaya','TH'],
    /* 🇻🇳 베트남 */
    SGN:['호치민','Ho Chi Minh','ホーチミン','胡志明市','โฮจิมินห์','TP. Hồ Chí Minh','Ciudad Ho Chi Minh','VN'],
    HAN:['하노이','Hanoi','ハノイ','河内','ฮานอย','Hà Nội','Hanói','VN'],
    DAD:['다낭','Da Nang','ダナン','岘港','ดานัง','Đà Nẵng','Da Nang','VN'],
    HPH:['하이퐁','Hai Phong','ハイフォン','海防','ไฮฟอง','Hải Phòng','Haiphong','VN'],
    CXR:['냐짱','Nha Trang','ニャチャン','芽庄','ญาจาง','Nha Trang','Nha Trang','VN'],
    PQC:['푸꾸옥','Phu Quoc','フーコック','富国岛','ฟูก๊วก','Phú Quốc','Phu Quoc','VN'],
    DLI:['달랏','Da Lat','ダラット','大叻','ดาลัด','Đà Lạt','Da Lat','VN'],
    HUI:['후에','Hue','フエ','顺化','เว้','Huế','Hue','VN'],
    /* 🇰🇭 캄보디아 · 🇱🇦 라오스 · 🇲🇲 미얀마 */
    PNH:['프놈펜','Phnom Penh','プノンペン','金边','พนมเปญ','Phnom Penh','Nom Pen','KH'],
    REP:['씨엠립','Siem Reap','シェムリアップ','暹粒','เสียมเรียบ','Siem Reap','Siem Reap','KH'],
    SAI:['씨엠립','Siem Reap','シェムリアップ','暹粒','เสียมเรียบ','Siem Reap','Siem Reap','KH'],
    VTE:['비엔티안','Vientiane','ビエンチャン','万象','เวียงจันทน์','Viêng Chăn','Vientián','LA'],
    LPQ:['루앙프라방','Luang Prabang','ルアンパバーン','琅勃拉邦','หลวงพระบาง','Luang Prabang','Luang Prabang','LA'],
    RGN:['양곤','Yangon','ヤンゴン','仰光','ย่างกุ้ง','Yangon','Yangón','MM'],
    MDL:['만달레이','Mandalay','マンダレー','曼德勒','มัณฑะเลย์','Mandalay','Mandalay','MM'],
    /* 🇲🇾 말레이시아 · 🇸🇬 싱가포르 · 🇧🇳 브루나이 */
    KUL:['쿠알라룸푸르','Kuala Lumpur','クアラルンプール','吉隆坡','กัวลาลัมเปอร์','Kuala Lumpur','Kuala Lumpur','MY'],
    PEN:['페낭','Penang','ペナン','槟城','ปีนัง','Penang','Penang','MY'],
    BKI:['코타키나발루','Kota Kinabalu','コタキナバル','亚庇','โคตากินาบาลู','Kota Kinabalu','Kota Kinabalu','MY'],
    KCH:['쿠칭','Kuching','クチン','古晋','กูชิง','Kuching','Kuching','MY'],
    JHB:['조호르바루','Johor Bahru','ジョホールバル','新山','ยอโฮร์บาห์รู','Johor Bahru','Johor Bahru','MY'],
    SIN:['싱가포르','Singapore','シンガポール','新加坡','สิงคโปร์','Singapore','Singapur','SG'],
    BWN:['반다르스리브가완','Bandar Seri Begawan','バンダルスリブガワン','斯里巴加湾','บันดาร์เสรีเบกาวัน','Bandar Seri Begawan','Bandar Seri Begawan','BN'],
    /* 🇵🇭 필리핀 */
    MNL:['마닐라','Manila','マニラ','马尼拉','มะนิลา','Manila','Manila','PH'],
    CEB:['세부','Cebu','セブ','宿务','เซบู','Cebu','Cebú','PH'],
    DVO:['다바오','Davao','ダバオ','达沃','ดาเวา','Davao','Davao','PH'],
    ILO:['일로일로','Iloilo','イロイロ','伊洛伊洛','อิโลอิโล','Iloilo','Iloilo','PH'],
    KLO:['칼리보','Kalibo','カリボ','卡利博','กาลิโบ','Kalibo','Kalibo','PH'],
    /* 🇮🇩 인도네시아 */
    CGK:['자카르타','Jakarta','ジャカルタ','雅加达','จาการ์ตา','Jakarta','Yakarta','ID'],
    DPS:['발리','Bali','バリ島','巴厘岛','บาหลี','Bali','Bali','ID'],
    SUB:['수라바야','Surabaya','スラバヤ','泗水','ซูราบายา','Surabaya','Surabaya','ID'],
    /* 🇮🇳 인도 · 🇲🇻 몰디브 · 🇳🇵 네팔 · 🇱🇰 스리랑카 */
    DEL:['델리','Delhi','デリー','德里','เดลี','Delhi','Delhi','IN'],
    BOM:['뭄바이','Mumbai','ムンバイ','孟买','มุมไบ','Mumbai','Bombay','IN'],
    BLR:['벵갈루루','Bengaluru','ベンガルール','班加罗尔','เบงกาลูรู','Bengaluru','Bangalore','IN'],
    MLE:['말레','Malé','マレ','马累','มาเล','Malé','Malé','MV'],
    KTM:['카트만두','Kathmandu','カトマンズ','加德满都','กาฐมาณฑุ','Kathmandu','Katmandú','NP'],
    CMB:['콜롬보','Colombo','コロンボ','科伦坡','โคลัมโบ','Colombo','Colombo','LK'],
    /* 🇦🇪 중동 · 🇹🇷 튀르키예 · 🇷🇺 러시아 · 🇲🇳 몽골 */
    DXB:['두바이','Dubai','ドバイ','迪拜','ดูไบ','Dubai','Dubái','AE'],
    AUH:['아부다비','Abu Dhabi','アブダビ','阿布扎比','อาบูดาบี','Abu Dhabi','Abu Dabi','AE'],
    DOH:['도하','Doha','ドーハ','多哈','โดฮา','Doha','Doha','QA'],
    IST:['이스탄불','Istanbul','イスタンブール','伊斯坦布尔','อิสตันบูล','Istanbul','Estambul','TR'],
    SAW:['이스탄불','Istanbul','イスタンブール','伊斯坦布尔','อิสตันบูล','Istanbul','Estambul','TR'],
    SVO:['모스크바','Moscow','モスクワ','莫斯科','มอสโก','Moskva','Moscú','RU'],
    VVO:['블라디보스토크','Vladivostok','ウラジオストク','符拉迪沃斯托克','วลาดิวอสต็อก','Vladivostok','Vladivostok','RU'],
    UBN:['울란바토르','Ulaanbaatar','ウランバートル','乌兰巴托','อูลานบาตอร์','Ulaanbaatar','Ulán Bator','MN'],
    ULN:['울란바토르','Ulaanbaatar','ウランバートル','乌兰巴托','อูลานบาตอร์','Ulaanbaatar','Ulán Bator','MN'],
    /* 🇬🇺 괌 · 🇲🇵 사이판 · 🇺🇸 미국 · 🇨🇦 캐나다 · 🇲🇽 멕시코 */
    GUM:['괌','Guam','グアム','关岛','กวม','Guam','Guam','GU'],
    SPN:['사이판','Saipan','サイパン','塞班岛','ไซปัน','Saipan','Saipán','MP'],
    HNL:['호놀룰루','Honolulu','ホノルル','檀香山','โฮโนลูลู','Honolulu','Honolulu','US'],
    LAX:['로스앤젤레스','Los Angeles','ロサンゼルス','洛杉矶','ลอสแอนเจลิส','Los Angeles','Los Ángeles','US'],
    JFK:['뉴욕','New York','ニューヨーク','纽约','นิวยอร์ก','New York','Nueva York','US'],
    EWR:['뉴어크','Newark','ニューアーク','纽瓦克','นูอาร์ก','Newark','Newark','US'],
    ORD:['시카고','Chicago','シカゴ','芝加哥','ชิคาโก','Chicago','Chicago','US'],
    SFO:['샌프란시스코','San Francisco','サンフランシスコ','旧金山','ซานฟรานซิสโก','San Francisco','San Francisco','US'],
    SEA:['시애틀','Seattle','シアトル','西雅图','ซีแอตเทิล','Seattle','Seattle','US'],
    DFW:['댈러스','Dallas','ダラス','达拉斯','ดัลลัส','Dallas','Dallas','US'],
    ATL:['애틀랜타','Atlanta','アトランタ','亚特兰大','แอตแลนตา','Atlanta','Atlanta','US'],
    IAD:['워싱턴','Washington','ワシントン','华盛顿','วอชิงตัน','Washington','Washington','US'],
    BOS:['보스턴','Boston','ボストン','波士顿','บอสตัน','Boston','Boston','US'],
    LAS:['라스베이거스','Las Vegas','ラスベガス','拉斯维加斯','ลาสเวกัส','Las Vegas','Las Vegas','US'],
    MIA:['마이애미','Miami','マイアミ','迈阿密','ไมอามี','Miami','Miami','US'],
    YVR:['밴쿠버','Vancouver','バンクーバー','温哥华','แวนคูเวอร์','Vancouver','Vancouver','CA'],
    YYZ:['토론토','Toronto','トロント','多伦多','โทรอนโต','Toronto','Toronto','CA'],
    MEX:['멕시코시티','Mexico City','メキシコシティ','墨西哥城','เม็กซิโกซิตี้','Mexico City','Ciudad de México','MX'],
    /* 🇦🇺 호주 · 🇳🇿 뉴질랜드 */
    SYD:['시드니','Sydney','シドニー','悉尼','ซิดนีย์','Sydney','Sídney','AU'],
    MEL:['멜버른','Melbourne','メルボルン','墨尔本','เมลเบิร์น','Melbourne','Melbourne','AU'],
    BNE:['브리즈번','Brisbane','ブリスベン','布里斯班','บริสเบน','Brisbane','Brisbane','AU'],
    PER:['퍼스','Perth','パース','珀斯','เพิร์ธ','Perth','Perth','AU'],
    AKL:['오클랜드','Auckland','オークランド','奥克兰','โอ๊คแลนด์','Auckland','Auckland','NZ'],
    /* 🇪🇺 유럽 · 🇪🇬 이집트 */
    CDG:['파리','Paris','パリ','巴黎','ปารีส','Paris','París','FR'],
    FRA:['프랑크푸르트','Frankfurt','フランクフルト','法兰克福','แฟรงก์เฟิร์ต','Frankfurt','Fráncfort','DE'],
    MUC:['뮌헨','Munich','ミュンヘン','慕尼黑','มิวนิก','Munich','Múnich','DE'],
    LHR:['런던','London','ロンドン','伦敦','ลอนดอน','London','Londres','GB'],
    AMS:['암스테르담','Amsterdam','アムステルダム','阿姆斯特丹','อัมสเตอร์ดัม','Amsterdam','Ámsterdam','NL'],
    FCO:['로마','Rome','ローマ','罗马','โรม','Rome','Roma','IT'],
    MAD:['마드리드','Madrid','マドリード','马德里','มาดริด','Madrid','Madrid','ES'],
    BCN:['바르셀로나','Barcelona','バルセロナ','巴塞罗那','บาร์เซโลนา','Barcelona','Barcelona','ES'],
    VIE:['빈','Vienna','ウィーン','维也纳','เวียนนา','Vienna','Viena','AT'],
    PRG:['프라하','Prague','プラハ','布拉格','ปราก','Prague','Praga','CZ'],
    ZRH:['취리히','Zurich','チューリッヒ','苏黎世','ซูริก','Zurich','Zúrich','CH'],
    CPH:['코펜하겐','Copenhagen','コペンハーゲン','哥本哈根','โคเปนเฮเกน','Copenhagen','Copenhague','DK'],
    HEL:['헬싱키','Helsinki','ヘルシンキ','赫尔辛基','เฮลซิงกิ','Helsinki','Helsinki','FI'],
    ARN:['스톡홀름','Stockholm','ストックホルム','斯德哥尔摩','สตอกโฮล์ม','Stockholm','Estocolmo','SE'],
    LIS:['리스본','Lisbon','リスボン','里斯本','ลิสบอน','Lisbon','Lisboa','PT'],
    CAI:['카이로','Cairo','カイロ','开罗','ไคโร','Cairo','El Cairo','EG']
  };
  var LANG_I = { ko:0, en:1, ja:2, zh:3, th:4, vi:5, es:6 };
  var IATA = {}, EN_CITY = {}, DEST_CC = {};
  (function(){
    for(var c in CITY_R){
      if(!Object.prototype.hasOwnProperty.call(CITY_R, c)) continue;
      var r = CITY_R[c];
      IATA[c] = r[0]; EN_CITY[c] = r[1]; DEST_CC[c] = r[7];
    }
  })();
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
  var STATE = { origin: 'PUS', loading: false, err: '', deals: [], cachedAt: 0, notice: '', seq: 0, drops: {}, sort: 'drop', fieldMode: false, currency: 'krw', locale: 'ko' };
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
      'body.v360DealsOpen #ch3Launcher{display:none !important}' +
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
      '#v347DealsFootRow{display:flex;align-items:center;gap:6px}' +
      '#v347DealsBell{flex:1 1 auto;min-width:0;padding:8px 11px;border-radius:11px;border:1.5px solid #bfdbfe;background:#eff6ff;color:#1d4ed8;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
      'html[data-theme="dark"] #v347DealsBell{background:#172554;border-color:#3b82f6;color:#dbeafe}' +
      '#v347DealsRefresh{flex:0 0 auto;align-self:flex-end;margin-top:4px;padding:8px 11px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
      '.v347dtimes{font-size:12px;font-weight:900;color:var(--ink,#0f172a);line-height:1.35;word-break:keep-all}' +
      '.v347dplus{font-size:10.5px;font-weight:900;color:#dc2626}' +
      'html[data-theme="dark"] .v347dplus{color:#fca5a5}' +
      '.v347ddur{font-size:11.5px;font-weight:800;color:var(--sub,#64748b)}' +
      '.v347davg{font-size:11px;font-weight:800;color:var(--sub,#64748b);line-height:1.35}' +
      '.v347demptyRef{display:block;margin:-2px auto 10px;padding:9px 14px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}';
    (document.head || document.documentElement).appendChild(st);
  }
  /* v360: 응답 currency(ko=krw · en=usd · ja=jpy · zh=cny · th=thb · vi=vnd · es=eur)에 맞춰 표기 */
  var CUR_SYM = { usd:'$', jpy:'¥', cny:'¥', thb:'฿', vnd:'₫', eur:'€' };
  function currencyOf(){ return String(STATE.currency || 'krw').toLowerCase(); }
  function fmtMoney(n, cur){
    cur = String(cur || currencyOf()).toLowerCase();
    var v = Math.round(Number(n) || 0);
    var num; try{ num = v.toLocaleString('en-US'); }catch(e0){ num = String(v); }
    if(cur === 'krw'){
      if(lang() === 'ko'){ try{ return v.toLocaleString('ko-KR') + '원'; }catch(e){ return num + '원'; } }
      return '₩' + num;
    }
    if(cur === 'vnd') return num + '₫';
    if(cur === 'usd') return '$' + num;
    if(cur === 'jpy') return '¥' + num;
    if(cur === 'cny') return 'CN¥' + num;
    if(cur === 'thb') return '฿' + num;
    if(cur === 'eur') return '€' + num;
    return (CUR_SYM[cur] || '') + num;
  }
  function fmtWon(n){ return fmtMoney(n, 'krw'); }
  function pad2(n){ return (n < 10 ? '0' : '') + n; }

  /* ---- v360: 항공사 코드 → 이름 (모르는 코드는 코드 그대로 · 비한국어는 영문명) ---- */
  var AIRLINE_R = {
    BX:{ko:'에어부산', en:'Air Busan'}, '7C':{ko:'제주항공', en:'Jeju Air'}, LJ:{ko:'진에어', en:'Jin Air'}, TW:{ko:'티웨이항공', en:"T'way Air"},
    ZE:{ko:'이스타항공', en:'Eastar Jet'}, RS:{ko:'에어서울', en:'Air Seoul'}, KE:{ko:'대한항공', en:'Korean Air'}, OZ:{ko:'아시아나항공', en:'Asiana Airlines'},
    YP:{ko:'에어프레미아', en:'Air Premia'}, RF:{ko:'에어로케이', en:'Aero K'}, KJ:{ko:'에어인천', en:'Air Incheon'}, '4V':{ko:'플라이강원', en:'Fly Gangwon'},
    VJ:{ko:'비엣젯항공', en:'VietJet Air'}, VZ:{ko:'타이비엣젯', en:'Thai Vietjet'}, VU:{ko:'비엣트래블', en:'Vietravel Airlines'}, QH:{ko:'뱀부항공', en:'Bamboo Airways'},
    VN:{ko:'베트남항공', en:'Vietnam Airlines'}, TG:{ko:'타이항공', en:'Thai Airways'}, FD:{ko:'타이 에어아시아', en:'Thai AirAsia'}, DD:{ko:'녹에어', en:'Nok Air'},
    SL:{ko:'타이 라이온 에어', en:'Thai Lion Air'}, AK:{ko:'에어아시아', en:'AirAsia'}, D7:{ko:'에어아시아 X', en:'AirAsia X'}, MH:{ko:'말레이시아항공', en:'Malaysia Airlines'},
    SQ:{ko:'싱가포르항공', en:'Singapore Airlines'}, TR:{ko:'스쿠트', en:'Scoot'}, PR:{ko:'필리핀항공', en:'Philippine Airlines'}, '5J':{ko:'세부퍼시픽', en:'Cebu Pacific'},
    Z2:{ko:'에어아시아 필리핀', en:'AirAsia Philippines'}, CX:{ko:'캐세이퍼시픽', en:'Cathay Pacific'}, HX:{ko:'홍콩항공', en:'Hong Kong Airlines'}, UO:{ko:'홍콩 익스프레스', en:'HK Express'},
    CI:{ko:'중화항공', en:'China Airlines'}, BR:{ko:'에바항공', en:'EVA Air'}, IT:{ko:'타이거에어 타이완', en:'Tigerair Taiwan'}, MM:{ko:'피치항공', en:'Peach Aviation'},
    GK:{ko:'젯스타 재팬', en:'Jetstar Japan'}, NH:{ko:'ANA', en:'ANA'}, JL:{ko:'일본항공', en:'Japan Airlines'}, '6J':{ko:'솔라시드', en:'Solaseed Air'},
    '9C':{ko:'춘추항공', en:'Spring Airlines'}, MU:{ko:'중국동방항공', en:'China Eastern'}, CZ:{ko:'중국남방항공', en:'China Southern'},
    CA:{ko:'중국국제항공', en:'Air China'}, HU:{ko:'하이난항공', en:'Hainan Airlines'}, '3U':{ko:'쓰촨항공', en:'Sichuan Airlines'}, MF:{ko:'샤먼항공', en:'XiamenAir'},
    SC:{ko:'산둥항공', en:'Shandong Airlines'}, HO:{ko:'준야오항공', en:'Juneyao Air'}, ZH:{ko:'선전항공', en:'Shenzhen Airlines'}, QW:{ko:'칭다오항공', en:'Qingdao Airlines'},
    GS:{ko:'톈진항공', en:'Tianjin Airlines'}, '8L':{ko:'럭키 에어', en:'Lucky Air'}, TV:{ko:'티베트항공', en:'Tibet Airlines'},
    UA:{ko:'유나이티드', en:'United'}, AA:{ko:'아메리칸항공', en:'American Airlines'}, DL:{ko:'델타항공', en:'Delta Air Lines'}, AC:{ko:'에어캐나다', en:'Air Canada'},
    JQ:{ko:'젯스타', en:'Jetstar'}, VA:{ko:'버진 오스트레일리아', en:'Virgin Australia'}, QF:{ko:'콴타스', en:'Qantas'},
    AF:{ko:'에어프랑스', en:'Air France'}, KL:{ko:'KLM', en:'KLM'}, LH:{ko:'루프트한자', en:'Lufthansa'}, BA:{ko:'영국항공', en:'British Airways'},
    TK:{ko:'터키항공', en:'Turkish Airlines'}, EK:{ko:'에미레이트', en:'Emirates'}, QR:{ko:'카타르항공', en:'Qatar Airways'}, EY:{ko:'에티하드', en:'Etihad Airways'},
    AI:{ko:'에어인디아', en:'Air India'}
  };
  function airlineName(code){
    var c = String(code || '').trim().toUpperCase();
    if(!c) return '';
    var r = AIRLINE_R[c];
    if(!r) return c;
    return lang() === 'ko' ? (r.ko || r.en || c) : (r.en || r.ko || c);
  }
  /* '에어부산 BX 655' — 코드만 있으면 'BX 655' · 둘 다 없으면 '' */
  function airlineText(d){
    if(!d) return '';
    var ac = String(d.airline || '').trim().toUpperCase();
    var fn = String(d.flight_number == null ? '' : d.flight_number).trim();
    if(!ac && !fn) return '';
    var nm = airlineName(ac);
    var parts = [];
    if(nm) parts.push(nm);
    if(ac && fn) parts.push(ac + ' ' + fn);
    else if(ac) parts.push(ac);
    else parts.push(fn);
    return parts.join(' ');
  }
  /* ---- v360: ISO 시각(오프셋 포함) → 출도착 로컬 시각 · 소요 시간 · (+1) ---- */
  function isoInfo(v){
    var m = /^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?(Z|([+-])(\d{2}):?(\d{2}))?/.exec(String(v || ''));
    if(!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3], hh = +m[4], mi = +m[5];
    var offMin = 0;
    var sg = m[7]; if(sg === '+' || sg === '-') offMin = (sg === '-' ? -1 : 1) * ((+m[8]) * 60 + (+m[9]));
    var epoch = Date.UTC(y, mo - 1, d, hh, mi) - offMin * 60000;
    return { y:y, m:mo, d:d, hh:hh, mi:mi, offMin:offMin, epoch:epoch, dayNum: Math.round(Date.UTC(y, mo - 1, d) / 86400000) };
  }
  var TZ_BY_CC = { KR:540, JP:540, CN:480, HK:480, MO:480, TW:480, TH:420, VN:420, KH:420, LA:420, MM:390, MY:480, SG:480, BN:480, PH:480, ID:480,
    IN:330, MV:300, NP:345, LK:330, AE:240, QA:180, TR:180, RU:180, MN:480, GU:600, MP:600, AU:600, NZ:720, GB:0, FR:60, DE:60, ES:60, IT:60, NL:60, CH:60, AT:60, CZ:60, PT:0, SE:60, NO:60, DK:60, FI:120, GR:120, EG:120, CA:-300, US:-300, MX:-360 };
  function destOffsetMin(dest, fallback){
    var cc = DEST_CC[String(dest || '').toUpperCase()];
    if(cc && TZ_BY_CC[cc] != null) return TZ_BY_CC[cc];
    return fallback;
  }
  function dayNumOfUTC(dt){ return Math.round(Date.UTC(dt.getUTCFullYear(), dt.getUTCMonth(), dt.getUTCDate()) / 86400000); }
  function flightTimes(d){
    if(!d) return null;
    var dep = isoInfo(d.departure_at || d.departureAt);
    var to = Number(d.duration_to != null ? d.duration_to : d.durationTo);
    if(!dep || !(to > 0)) return null;
    var ret = isoInfo(d.return_at || d.returnAt);
    var destOff = ret ? ret.offMin : destOffsetMin(d.destination, dep.offMin);
    var arrD = new Date(dep.epoch + to * 60000 + destOff * 60000);
    var plus = dayNumOfUTC(arrD) - dep.dayNum;
    var back = null;
    var db = Number(d.duration_back != null ? d.duration_back : d.durationBack);
    if(ret && db > 0){
      var bd = new Date(ret.epoch + db * 60000 + dep.offMin * 60000);
      var bp = dayNumOfUTC(bd) - ret.dayNum;
      back = { dep: pad2(ret.hh) + ':' + pad2(ret.mi), arr: pad2(bd.getUTCHours()) + ':' + pad2(bd.getUTCMinutes()), plus: bp > 0 ? bp : 0, dur: db };
    }
    return { dep: pad2(dep.hh) + ':' + pad2(dep.mi), arr: pad2(arrD.getUTCHours()) + ':' + pad2(arrD.getUTCMinutes()), plus: plus > 0 ? plus : 0, dur: to, back: back };
  }
  function fmtDuration(min){
    var n = Math.max(0, Math.round(Number(min) || 0));
    if(!n) return '';
    var h = Math.floor(n / 60), m = n % 60;
    if(h > 0 && m > 0) return t('durHM', { h:h, m:m });
    if(h > 0) return t('durH', { h:h });
    return t('durM', { m:m });
  }
  /* v360: 가격 기록(hist)은 통화가 섞이지 않게 언어별 키 분리 (ko 는 기존 키 그대로) */
  function histKey(origin, dest){
    var lg = lang();
    var o = String(origin || STATE.origin || '').toUpperCase();
    var dd = String(dest || '').toUpperCase();
    return (lg === 'ko' ? '' : lg + ':') + o + ':' + dd;
  }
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
    return cityName(c);   /* 표에 없던 출발지 코드(SEL 등)도 도시명으로 */
  }
  function cityName(code){
    var c = String(code || '').toUpperCase();
    var r = CITY_R[c];
    if(!r) return c;   /* 모르는 코드는 기존처럼 코드 그대로 */
    var i = LANG_I[lang()];
    if(i == null) i = 1;
    return r[i] || r[1] || r[0] || c;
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
    var key = histKey(d.origin || STATE.origin, d.destination);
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
        '<div id="v347DealsFoot"><p id="v347DealsNote"></p><p id="v347DealsUpd"></p><div id="v347DealsFootRow"><button type="button" id="v347DealsBell"></button><button type="button" id="v347DealsRefresh"></button></div></div>' +
      '</div>';
    document.body.appendChild(modal);
    document.getElementById('v347DealsX').addEventListener('click', function(){ close(); });
    modal.addEventListener('click', function(ev){ if(ev && ev.target === modal) close(); });
    document.getElementById('v347DealsRefresh').addEventListener('click', function(){ load(STATE.origin, true); });
    document.getElementById('v347DealsBell').addEventListener('click', function(){
      try{
        var arr = visibleDeals(); if(!arr.length) return;
        var best = null, bp = Infinity;
        for(var bi = 0; bi < arr.length; bi++){ var pv = Number(arr[bi].price) || 0; if(pv > 0 && pv < bp){ bp = pv; best = arr[bi]; } }
        if(best && window.jb360FlightsDetail && typeof window.jb360FlightsDetail.openAlert === 'function'){ window.jb360FlightsDetail.openAlert(best); }
      }catch(eB){}
    });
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
      while(n && d < 8){
        try{
          if(n.getAttribute){
            if(n.getAttribute('data-v347-refresh')){ load(STATE.origin, true); return; }
            var ix = n.getAttribute('data-v347-idx');
            if(ix !== null && ix !== ''){
              var dd = STATE.deals[Number(ix)];
              /* v360: 카드 탭 → 노선 상세 시트 (모듈이 없으면 예약 링크로 폴백) */
              if(dd && window.jb360FlightsDetail && typeof window.jb360FlightsDetail.open === 'function' && window.jb360FlightsDetail.open(dd)) return;
            }
            var u = n.getAttribute('data-v347-link');
            if(u){ try{ if(window.jb366Links && typeof window.jb366Links.openInApp === 'function' && window.jb366Links.openInApp(u)) { /* v366 (#38): 인앱 브라우저 */ } else if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(u); } else { window.open(u, '_blank'); } }catch(e1){ try{ window.open(u, '_blank'); }catch(e2){} } return; }
          }
        }catch(e0){}
        n = n.parentNode; d++;
      }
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
    else if(!vis.length){ body.innerHTML = '<div class="v347dnote" id="v347DealsStatus" data-v347-err="empty">' + esc(t('empty')) + '</div><button type="button" class="v347demptyRef" id="v347DealsEmptyRefresh" data-v347-refresh="1">' + esc(t('refresh')) + '</button>'; }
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
        var ft = flightTimes(d);
        var airTxt = airlineText(d);
        var meta = periodText(d) + (periodText(d) ? ' · ' : '') + tripLabel(d) + ' · ' + (stops ? t('stops', { n: stops }) : t('direct')) + (airTxt ? ' · ' + airTxt : '');
        var avgN = Number(d.avgPrice);
        var hasAvg = hasOwn(d, 'avgPrice') && d.avgPrice != null && isFinite(avgN) && avgN > 0;
        var isLow = (cheapest && d === cheapest && Number(d.price) > 0);
        var timesRow = '';
        if(ft){
          timesRow = '<div class="v347dtimes">' + esc(t('dep', { t: ft.dep })) + ' → ' + esc(t('arr', { t: ft.arr })) +
            (ft.plus > 0 ? '<small class="v347dplus">(+' + ft.plus + ')</small>' : '') +
            ' <span class="v347ddur">· ' + esc(fmtDuration(ft.dur)) + '</span></div>';
        }
        var avgRow = hasAvg ? '<div class="v347davg">' + esc(t('avg', { p: fmtMoney(avgN) })) + '</div>' : '';
        h += '<button type="button" class="v347ddeal" data-v347-deal="' + esc(dest) + '" data-v347-idx="' + STATE.deals.indexOf(d) + '" data-v347-link="' + esc(linkedUrl(d.link)) + '" data-v347-drop="' + (pct != null && pct > 0 ? esc(pctText(pct)) : '') + '">' +
          '<div class="v347dtop">' +
            '<span class="v347dflag" aria-hidden="true">' + flagOf(dest) + '</span>' +
            '<span class="v347droute">' + esc(originName(d.origin || STATE.origin)) + ' ↔ ' + esc(nm) + (days ? ' <small class="v347ddays">' + esc(daysText(days)) + '</small>' : '') + '</span>' +
            (pct != null && pct > 0 ? '<span class="v347ddrop">' + esc(t('drop', { p: pctText(pct) })) + '</span>' : '') +
          '</div>' +
          timesRow +
          '<div class="v347dmeta">' + esc(meta) + '</div>' +
          avgRow +
          '<div class="v347dbottom">' +
            (isLow ? '<span class="v347dlow">' + esc(t('lowest')) + '</span>' : '') +
            '<span class="v347dprice">' + esc(fmtMoney(d.price)) + '</span>' +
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
    var bell = q('v347DealsBell');
    if(bell){ bell.textContent = t('alertBtn'); bell.style.display = vis.length ? '' : 'none'; }
  }
  function load(origin, force){
    if(origin) STATE.origin = String(origin).toUpperCase();
    var seq = ++STATE.seq;
    STATE.loading = true; STATE.err = ''; STATE.deals = []; STATE.notice = ''; STATE.cachedAt = 0; STATE.drops = {};
    paint();
    if(typeof fetch !== 'function'){ STATE.loading = false; STATE.err = t('pending'); if(seq === STATE.seq) paint(); return Promise.resolve(false); }
    /* v360: locale=<앱 언어> + 워커가 통화 자동 매핑(ko=krw · en=usd · ja=jpy …) — 서버 KV 캐시도 locale 별로 분리된다 */
    var url = workerBase() + '/flights/deals?origin=' + encodeURIComponent(STATE.origin) + '&locale=' + encodeURIComponent(lang()) + '&limit=12&intlOnly=1' + (force ? '&_=' + Date.now() : '');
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
        STATE.currency = String(res.json.currency || 'krw').toLowerCase();
        STATE.locale = lang();
        STATE.drops = {};
        if(STATE.deals.length){
          var hist = histGet(); var now = Date.now();
          for(var i = 0; i < STATE.deals.length; i++){ var d = STATE.deals[i]; if(!d || !d.destination) continue; var dk = String(d.destination).toUpperCase(); STATE.drops[dk] = dropPctOf(d, hist); if(Number(d.price) > 0){ hist[histKey(STATE.origin, dk)] = { price: Number(d.price), at: now }; } }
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
    try{ if(document.body && document.body.classList) document.body.classList.add('v360DealsOpen'); }catch(eO){}
    var lgNow = lang();
    if(STATE.locale !== lgNow){ STATE.deals = []; STATE.err = ''; STATE.cachedAt = 0; }
    paint();
    load(origin || STATE.origin, false);
    return true;
  }
  function close(){
    if(modal) modal.hidden = true;
    try{ if(document.body && document.body.classList) document.body.classList.remove('v360DealsOpen'); }catch(eC){}
    return true;
  }
  function init(){
    try{ ensureCss(); }catch(e0){}
    try{
      document.addEventListener('keydown', function(ev){ if(modal && !modal.hidden && ev && (ev.key === 'Escape' || ev.keyCode === 27)) close(); });
    }catch(e1){}
    try{
      /* v360: 앱 언어가 바뀌면 목록을 비우고 새 locale·통화로 다시 불러온다 */
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel' && modal && !modal.hidden){ STATE.deals = []; STATE.err = ''; STATE.cachedAt = 0; STATE.locale = lang(); load(STATE.origin, true); } }catch(eL){}
      }, true);
    }catch(e2){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb347Flights = {
        version: 373, open: open, close: close, load: load, paint: paint, state: function(){ return STATE; }, origins: ORIGINS, iata: IATA, t: t, T: T, workerBase: workerBase,
        fmtMoney: fmtMoney, currencyOf: currencyOf, airlineName: airlineName, airlineText: airlineText, flightTimes: flightTimes, fmtDuration: fmtDuration, histKey: histKey,
        fmtDay: fmtDay, daysOf: daysOf, daysText: daysText, tripLabel: tripLabel, periodText: periodText, updatedFull: updatedFull,
        originName: originName, cityName: cityName, cityMap: CITY_R, linkedUrl: linkedUrl, flagOf: flagOf, dropOf: dropOf, fieldModeOf: fieldModeOf, filterDeals: filterDeals,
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
