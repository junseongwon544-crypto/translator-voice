/* =====================================================================
   v433 June bee (wip-v433-airport-taxi) — 170번 · 168번  (v437 정밀 개선)
   ---------------------------------------------------------------------
   170번 공항 구역 이탈·도착 감지 → 여행자 AI 비서 자동 실행
     · v437: 여객터미널 좌표 중심 반경 450m(주요 여객터미널 + 추가 터미널) · ENTER(도착) + EXIT(터미널 나옴)
     · v437: 티켓 기준 도착 공항 필터 — 등록된 항공권(jb437_flights_v1)의 도착 공항 + 도착 -30분~+6시간 창에서만 발동,
       출발 공항은 절대 차단 · 티켓이 없으면 홈 국가(기본 KR) 공항은 차단하고 해외 공항만 보조 허용
     · v437: 시트에 [택시·픽업](GetTransfer · Klook 픽업 · 현지 호출 앱) + [공항버스·공항철도](대중교통 길찾기 · Klook · 12Go)
       2갈래 버튼 동시 제공 · 12Go 여행자 보험 기본 체크 경고 · 7개 국어
     · 배터리 절약: 계속 GPS 를 읽지 않고, Android GeofencingClient ENTER/EXIT 이벤트가
       한 번 올 때만 window.jbAirportTaxi.onAirportExit(info) 가 실행된다.
     · 설정 토글(jb433_airport_taxi_on_v1, 기본 ON) · 30분 쿨다운 · 공항 17곳
     · 나라별 현지 택시 앱(카카오 T · Grab · Bolt · Xanh SM · GO · 고덕지도 · DiDi · Uber)
     · 저장된 오늘의 숙소(v291HotelBase / v169TodayHotel / jb169_vault_meta_v1) 주소
       1탭 복사 · 지도 열기 + 기존 택시 메뉴(jbTaxi) 연결
     · 7개 국어(ko/en/ja/zh/th/vi/es) UI · 탭할 때만 읽어 주기(안전 래핑)
  168번 홈 화면 하단 도크 접기(#v408DockToggle → html.v408DockMin) 시
     #bottomToolsBar(.btools 5칸 바로 가기 바)가 계속 보이고 눌리게 보장
   · ES5 · index.html 무증가 — v347-gems v433-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  if (window.jbAirportTaxi) return;

  var VERSION = 433;
  var REV = 437;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_ON = 'jb433_airport_taxi_on_v1';
  var LS_LAST = 'jb433_airport_taxi_last_v1';
  var LS_TICKETS = 'jb437_flights_v1';
  var LS_HOME = 'jb437_home_country_v1';
  var COOLDOWN_MS = 30 * 60 * 1000;

  /* v437 — 티켓 기준 필터 창 (Kotlin AirportTriggerJudge 와 같은 값) */
  var ARRIVE_BEFORE_MS = 30 * 60 * 1000;
  var ARRIVE_AFTER_MS = 6 * 60 * 60 * 1000;
  var DEPART_BEFORE_MS = 24 * 60 * 60 * 1000;
  var TICKET_TTL_AFTER_MS = 24 * 60 * 60 * 1000;
  var CODE3 = /^[A-Z]{3}$/;
  var HOME_AIRPORTS = {
    KR: ['ICN', 'GMP', 'PUS', 'CJU'],
    TH: ['BKK', 'DMK', 'HKT', 'CNX'],
    JP: ['NRT', 'HND', 'KIX'],
    VN: ['SGN', 'HAN', 'DAD'],
    CN: ['PVG', 'SZX'],
    HK: ['HKG']
  };
  var HOME_OPTS = [['KR', 'ccKR'], ['TH', 'ccTH'], ['JP', 'ccJP'], ['VN', 'ccVN'], ['CN', 'ccCN'], ['HK', 'ccHK'], ['TW', 'ccTW'], ['OTHER', 'homeOther']];

  /* v437 — 픽업·대중교통 제휴/안내 링크 */
  var URL_GETTRANSFER = 'https://gettransfer.tpo.lv/2TL8D8Ka';
  var URL_12GO = 'https://12go.asia/en';
  var KLOOK_AID = 150406;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var raw = localStorage.getItem(k); if (!raw) return d; var o = JSON.parse(raw); return o == null ? d : o; } catch (e) { return d; } }
  function lsJsonSet(k, o) { try { localStorage.setItem(k, JSON.stringify(o == null ? {} : o)); return true; } catch (e) { return false; } }
  function nowMs() { try { return Date.now(); } catch (e) { return (new Date()).getTime(); } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function fmtTime(ms) {
    try {
      var d = new Date(Number(ms));
      if (!isFinite(d.getTime())) return '';
      return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes());
    } catch (e) { return ''; }
  }

  function toast(m) {
    var msg = String(m == null ? '' : m).trim(); if (!msg) return false;
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(msg); return true; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(msg); return true; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(msg); return true; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(msg); return true; } } catch (e3) { }
    return false;
  }

  /* =====================================================================
     7개 국어 (ko / en / ja / zh / th / vi / es)
     ===================================================================== */
  function lang433() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : 'ko';
  }
  var T = {
    /* 공항 도착 안내 시트 */
    greet: { ko: '공항 나오셨네요!', en: 'You’re out of the airport!', ja: '空港を出ましたね！', zh: '您已走出机场！', th: 'ออกจากสนามบินแล้วนะ!', vi: 'Bạn đã ra khỏi sân bay!', es: '¡Ya saliste del aeropuerto!', ru:'Вы покинули аэропорт!' },
    ask: { ko: '숙소까지 택시나 공항버스 찾아 드릴까요?', en: 'Shall I find a taxi or airport bus to your hotel?', ja: 'ホテルまでのタクシーか空港バスを探しましょうか？', zh: '要帮您找去酒店的出租车或机场巴士吗？', th: 'ให้หาแท็กซี่หรือรถบัสสนามบินไปโรงแรมไหม?', vi: 'Tìm taxi hay xe buýt sân bay đến khách sạn nhé?', es: '¿Te busco un taxi o un autobús del aeropuerto hasta el hotel?', ru:'Могу ли я найти такси или автобус до вашего отеля?' },
    notifLine: { ko: '공항 나오셨네요! 숙소까지 택시나 공항버스 찾아 드릴까요?', en: 'You’re out of the airport! Shall I find a taxi or airport bus to your hotel?', ja: '空港を出ましたね！ホテルまでのタクシーか空港バスを探しましょうか？', zh: '您已走出机场！要帮您找去酒店的出租车或机场巴士吗？', th: 'ออกจากสนามบินแล้วนะ! ให้หาแท็กซี่หรือรถบัสสนามบินไปโรงแรมไหม?', vi: 'Bạn đã ra khỏi sân bay! Tìm taxi hay xe buýt sân bay đến khách sạn nhé?', es: '¡Ya saliste del aeropuerto! ¿Te busco un taxi o un autobús del aeropuerto hasta el hotel?', ru:'Вы покинули аэропорт! Могу ли я найти такси или автобус до вашего отеля?' },
    actionBags: { ko: '짐 찾았어 · 이동 수단 찾기', en: 'Got my bags · Find transport', ja: '荷物を受け取った · 交通手段を探す', zh: '拿到行李了 · 找交通方式', th: 'รับกระเป๋าแล้ว · หาวิธีเดินทาง', vi: 'Đã lấy hành lý · Tìm phương tiện', es: 'Ya tengo las maletas · Buscar transporte', ru:'Получил сумки · Найти транспорт' },
    sub: { ko: '공항 이탈 감지 · {a}', en: 'Airport exit detected · {a}', ja: '空港の退出を検知 · {a}', zh: '检测到已离开机场 · {a}', th: 'ตรวจพบว่าออกจากสนามบิน · {a}', vi: 'Đã phát hiện rời sân bay · {a}', es: 'Salida del aeropuerto detectada · {a}', ru:'Обнаружен выход из аэропорта · {a}' },
    subArrive: { ko: '공항 도착 감지 · {a}', en: 'Airport arrival detected · {a}', ja: '空港到着を検知 · {a}', zh: '检测到已到达机场 · {a}', th: 'ตรวจพบว่าถึงสนามบิน · {a}', vi: 'Đã phát hiện đến sân bay · {a}', es: 'Llegada al aeropuerto detectada · {a}', ru:'Обнаружено прибытие в аэропорт · {a}' },
    hotelHead: { ko: '저장된 숙소', en: 'Saved hotel', ja: '保存された宿泊先', zh: '已保存的酒店', th: 'โรงแรมที่บันทึกไว้', vi: 'Khách sạn đã lưu', es: 'Hotel guardado', ru:'Сохраненный отель' },
    copyAddr: { ko: '주소 복사', en: 'Copy address', ja: '住所をコピー', zh: '复制地址', th: 'คัดลอกที่อยู่', vi: 'Sao chép địa chỉ', es: 'Copiar dirección', ru:'Копировать адрес' },
    openMap: { ko: '지도 열기', en: 'Open map', ja: '地図を開く', zh: '打开地图', th: 'เปิดแผนที่', vi: 'Mở bản đồ', es: 'Abrir mapa', ru:'Открыть карту' },
    copied: { ko: '숙소 주소를 복사했어요', en: 'Hotel address copied', ja: '宿泊先の住所をコピーしました', zh: '已复制酒店地址', th: 'คัดลอกที่อยู่โรงแรมแล้ว', vi: 'Đã sao chép địa chỉ khách sạn', es: 'Dirección del hotel copiada', ru:'Адрес отеля скопирован.' },
    noHotel: { ko: '저장된 숙소가 없어요 · 여행 비서에서 숙소를 추가하면 바로 연결돼요', en: 'No saved hotel · Add a hotel in the Travel Assistant to link it here', ja: '保存された宿泊先がありません · 旅行アシスタントで宿泊先を追加するとすぐにつながります', zh: '没有保存的酒店 · 在旅行助手中添加酒店后即可直接关联', th: 'ยังไม่มีโรงแรมที่บันทึกไว้ · เพิ่มโรงแรมในผู้ช่วยเดินทางแล้วจะเชื่อมต่อทันที', vi: 'Chưa có khách sạn đã lưu · Thêm khách sạn trong Trợ lý du lịch để liên kết ngay', es: 'No hay hotel guardado · Añade un hotel en el Asistente de viaje para conectarlo', ru:'Нет сохраненного отеля · Добавьте отель в Travel Assistant, чтобы связать его здесь.' },
    appsHead: { ko: '현지 호출 앱', en: 'Local ride-hailing apps', ja: '現地の配車アプリ', zh: '当地叫车应用', th: 'แอปเรียกรถในพื้นที่', vi: 'Ứng dụng gọi xe địa phương', es: 'Apps locales de transporte', ru:'Местные приложения для заказа такси' },
    appAria: { ko: '{a} 앱으로 택시 부르기', en: 'Call a taxi with {a}', ja: '{a} アプリでタクシーを呼ぶ', zh: '用 {a} 叫车', th: 'เรียกแท็กซี่ด้วย {a}', vi: 'Gọi taxi bằng {a}', es: 'Pedir un taxi con {a}', ru:'Вызовите такси с помощью {a}' },
    top1: { ko: '현지 1순위', en: 'Top local pick', ja: '現地定番', zh: '当地首选', th: 'อันดับ 1 ในพื้นที่', vi: 'Lựa chọn số 1', es: 'Opción local n.º 1', ru:'Лучший местный выбор' },
    more: { ko: '택시 메뉴 전체 보기', en: 'See all taxi options', ja: 'タクシーメニューをすべて見る', zh: '查看全部打车选项', th: 'ดูตัวเลือกแท็กซี่ทั้งหมด', vi: 'Xem tất cả lựa chọn taxi', es: 'Ver todas las opciones de taxi', ru:'Посмотреть все варианты такси' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    speakAria: { ko: '안내 읽어 주기', en: 'Read the prompt aloud', ja: '案内を読み上げる', zh: '朗读提示', th: 'อ่านข้อความให้ฟัง', vi: 'Đọc to lời nhắc', es: 'Leer el aviso en voz alta', ru:'Прочитайте подсказку вслух' },
    speakText: { ko: '{g} {q}', en: '{g} {q}', ja: '{g} {q}', zh: '{g} {q}', th: '{g} {q}', vi: '{g} {q}', es: '{g} {q}', ru:'{g} {q}' },
    /* v437 — 두 갈래 이동 수단 */
    branchTaxi: { ko: '택시·픽업', en: 'Taxi & pickup', ja: 'タクシー・送迎', zh: '出租车·接送', th: 'แท็กซี่·รับส่ง', vi: 'Taxi & đón tiễn', es: 'Taxi y recogida', ru:'Такси и пикап' },
    branchTransit: { ko: '공항버스·공항철도', en: 'Airport bus & rail', ja: '空港バス・空港鉄道', zh: '机场巴士·机场铁路', th: 'รถบัสสนามบิน·รถไฟฟ้าสนามบิน', vi: 'Xe buýt & tàu sân bay', es: 'Autobús y tren del aeropuerto', ru:'Автобус и поезд до аэропорта' },
    destCopy: { ko: '목적지 복사', en: 'Copy destination', ja: '目的地をコピー', zh: '复制目的地', th: 'คัดลอกปลายทาง', vi: 'Sao chép điểm đến', es: 'Copiar destino', ru:'Копировать пункт назначения' },
    destCopied: { ko: '목적지를 복사했어요', en: 'Destination copied', ja: '目的地をコピーしました', zh: '已复制目的地', th: 'คัดลอกปลายทางแล้ว', vi: 'Đã sao chép điểm đến', es: 'Destino copiado', ru:'Место назначения скопировано.' },
    gtSub: { ko: '공항 픽업 예약 · 예상 가격 비교', en: 'Airport pickup booking · compare prices', ja: '空港送迎予約 · 料金比較', zh: '机场接送预订 · 价格比较', th: 'จองรถรับส่งสนามบิน · เทียบราคา', vi: 'Đặt xe đón sân bay · so sánh giá', es: 'Recogida en aeropuerto · compara precios', ru:'Бронирование трансфера из аэропорта · сравнить цены' },
    klookPickup: { ko: 'Klook 픽업', en: 'Klook pickup', ja: 'Klook 送迎', zh: 'Klook 接送', th: 'Klook รับส่ง', vi: 'Klook đón tiễn', es: 'Klook recogida', ru:'Пикап Klook' },
    kpSub: { ko: '공항 픽업·전세차 예약', en: 'Airport pickup · private transfer', ja: '空港送迎・チャーター車', zh: '机场接送·包车', th: 'รับส่งสนามบิน·รถเช่าเหมา', vi: 'Đón sân bay · xe thuê riêng', es: 'Recogida en aeropuerto · traslado privado', ru:'Встреча в аэропорту · индивидуальный трансфер' },
    transitGuide: { ko: '대중교통 길찾기', en: 'Public transit directions', ja: '公共交通の経路', zh: '公共交通路线', th: 'เส้นทางขนส่งสาธารณะ', vi: 'Chỉ đường phương tiện công cộng', es: 'Ruta en transporte público', ru:'Направления общественного транспорта' },
    tgSub: { ko: '공항버스·공항철도로 숙소까지', en: 'Airport bus or rail to your hotel', ja: '空港バス・鉄道でホテルまで', zh: '乘机场巴士·铁路去酒店', th: 'รถบัสหรือรถไฟฟ้าสนามบินไปโรงแรม', vi: 'Xe buýt hoặc tàu sân bay tới khách sạn', es: 'Autobús o tren del aeropuerto hasta el hotel', ru:'Автобус из аэропорта или поезд до вашего отеля' },
    klookTransit: { ko: 'Klook 교통권', en: 'Klook transit tickets', ja: 'Klook 交通チケット', zh: 'Klook 交通票', th: 'ตั๋วเดินทาง Klook', vi: 'Vé di chuyển Klook', es: 'Billetes de transporte Klook', ru:'Klook транзитные билеты' },
    ktSub: { ko: '공항버스·공항철도 승차권', en: 'Airport bus & rail tickets', ja: '空港バス・鉄道の乗車券', zh: '机场巴士·铁路车票', th: 'ตั๋วรถบัส·รถไฟฟ้าสนามบิน', vi: 'Vé xe buýt & tàu sân bay', es: 'Billetes de autobús y tren del aeropuerto', ru:'Билеты на автобус и поезд до аэропорта' },
    g12Sub: { ko: '버스·기차·페리 예약', en: 'Bus, train & ferry tickets', ja: 'バス・電車・フェリー予約', zh: '巴士·火车·渡轮预订', th: 'จองรถบัส·รถไฟ·เรือเฟอร์รี่', vi: 'Đặt xe khách, tàu hỏa & phà', es: 'Autobús, tren y ferry', ru:'Билеты на автобус, поезд и паром' },
    warn12go: { ko: '12Go는 결제 화면에서 여행자 보험이 기본으로 선택되어 있어요 — 원하지 않으면 결제 전에 꼭 해제하세요.', en: 'On 12Go, traveler insurance is ticked by default at checkout — untick it before you pay if you don’t want it.', ja: '12Go は決済画面で旅行保険が最初から選択されています — 不要な場合は支払う前に必ず外してください。', zh: '12Go 在结账页面默认勾选旅行保险 — 如不需要，请在付款前务必取消勾选。', th: '12Go เลือกประกันการเดินทางไว้ให้แล้วในหน้าชำระเงิน — หากไม่ต้องการให้ยกเลิกก่อนชำระเงิน', vi: 'Trên 12Go, bảo hiểm du lịch được tích sẵn ở trang thanh toán — hãy bỏ tích trước khi trả tiền nếu bạn không cần.', es: 'En 12Go el seguro de viaje viene marcado por defecto al pagar: desmárcalo antes de pagar si no lo quieres.', ru:'На 12Go страхование путешественника отмечено по умолчанию при оформлении заказа — снимите его, прежде чем платить, если оно вам не нужно.' },
    /* 설정 토글 */
    setTitle: { ko: '공항 도착 택시 도우미', en: 'Airport arrival taxi helper', ja: '空港到着タクシーアシスト', zh: '机场到达打车助手', th: 'ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน', vi: 'Trợ lý taxi khi đến sân bay', es: 'Asistente de taxi al llegar al aeropuerto', ru:'Помощник по прибытию такси в аэропорт' },
    setDesc: { ko: '공항을 빠져나오거나 도착하면 저장된 숙소까지 갈 현지 택시·공항버스를 1탭으로 띄워요 · 위치를 계속 켜 두지 않아 배터리를 아껴요', en: 'When you arrive at or leave an airport, it shows the local taxi and airport bus options to your saved hotel in one tap · It does not keep GPS running, so it saves battery', ja: '空港に到着・退出すると、保存された宿泊先までの現地タクシー・空港バスをワンタップで表示します · 位置情報を常時使わないので電池にやさしいです', zh: '到达或走出机场后，一键弹出前往已保存酒店的当地出租车·机场巴士 · 不会持续开启定位，更省电', th: 'เมื่อถึงหรือออกจากสนามบิน จะแสดงตัวเลือกแท็กซี่และรถบัสสนามบินไปยังโรงแรมที่บันทึกไว้ในแตะเดียว · ไม่เปิด GPS ตลอดเวลาจึงประหยัดแบตเตอรี่', vi: 'Khi đến hoặc rời sân bay, ứng dụng sẽ hiện taxi và xe buýt sân bay tới khách sạn đã lưu chỉ với một lần chạm · Không bật GPS liên tục nên tiết kiệm pin', es: 'Al llegar o salir de un aeropuerto muestra las opciones de taxi local y autobús del aeropuerto hasta tu hotel guardado con un toque · No mantiene el GPS encendido, así ahorra batería', ru:'Когда вы прибываете в аэропорт или покидаете его, он показывает варианты местного такси и автобуса до сохраненного отеля одним нажатием. · GPS не поддерживает работу, поэтому экономит заряд батареи.' },
    setOn: { ko: '켜짐', en: 'On', ja: 'オン', zh: '已开启', th: 'เปิด', vi: 'Bật', es: 'Activado', ru:'На' },
    setOff: { ko: '꺼짐', en: 'Off', ja: 'オフ', zh: '已关闭', th: 'ปิด', vi: 'Tắt', es: 'Desactivado', ru:'Выключенный' },
    setAria: { ko: '공항 도착 택시 도우미 켜기 끄기', en: 'Turn Airport arrival taxi helper on or off', ja: '空港到着タクシーアシストのオン・オフ', zh: '开启或关闭机场到达打车助手', th: 'เปิดหรือปิดตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน', vi: 'Bật hoặc tắt trợ lý taxi khi đến sân bay', es: 'Activar o desactivar el asistente de taxi al llegar al aeropuerto', ru:'Включить или выключить функцию «Помощник по прибытию такси в аэропорт»' },
    setNote: { ko: '같은 공항에서는 30분에 한 번만 알려요', en: 'Shown once per airport every 30 minutes', ja: '同じ空港では30分に一度だけ表示します', zh: '同一机场每 30 分钟只提示一次', th: 'แสดงครั้งเดียวต่อสนามบินทุก 30 นาที', vi: 'Chỉ hiện một lần cho mỗi sân bay mỗi 30 phút', es: 'Se muestra una vez por aeropuerto cada 30 minutos', ru:'Показывается один раз в аэропорту каждые 30 минут.' },
    setSaved: { ko: '공항 도착 택시 도우미 설정을 저장했어요', en: 'Airport taxi helper setting saved', ja: '空港到着タクシーアシストの設定を保存しました', zh: '已保存机场到达打车助手设置', th: 'บันทึกการตั้งค่าตัวช่วยแท็กซี่แล้ว', vi: 'Đã lưu cài đặt trợ lý taxi sân bay', es: 'Ajuste del asistente de taxi guardado', ru:'Настройка помощника по вызову такси в аэропорту сохранена.' },
    /* v437 — 항공권 기준 공항 알림 설정 */
    ticketHead: { ko: '항공권 기준 공항 알림', en: 'Airport alerts from your tickets', ja: '航空券基準の空港通知', zh: '按机票判断的机场提醒', th: 'แจ้งเตือนสนามบินตามตั๋วเครื่องบิน', vi: 'Thông báo sân bay theo vé máy bay', es: 'Avisos de aeropuerto según tus billetes', ru:'Оповещения аэропорта из ваших билетов' },
    ticketDesc: { ko: '등록한 항공권의 도착 공항에서만 알려요 · 출발 공항에서는 절대 알리지 않아요', en: 'Alerts only at the arrival airport on your tickets · Never at the departure airport', ja: '登録した航空券の到着空港でのみ通知します · 出発空港では絶対に通知しません', zh: '只在已登记机票的到达机场提醒 · 出发机场绝不提醒', th: 'แจ้งเตือนเฉพาะสนามบินปลายทางในตั๋วที่ลงทะเบียน · ไม่แจ้งที่สนามบินต้นทางเด็ดขาด', vi: 'Chỉ thông báo ở sân bay đến trên vé đã đăng ký · Không bao giờ ở sân bay đi', es: 'Avisa solo en el aeropuerto de llegada de tus billetes · Nunca en el de salida', ru:'Оповещения на ваших билетах только в аэропорту прибытия · Никогда в аэропорту вылета' },
    ticketNone: { ko: '등록된 항공권이 없어요 — 해외 공항만 보조로 알려요 (홈 국가 공항은 제외)', en: 'No tickets registered — only overseas airports alert as a fallback (home-country airports are excluded)', ja: '登録された航空券がありません — 海外の空港のみ補助的に通知します（ホーム国の空港は除く）', zh: '没有登记的机票 — 仅对海外机场补充提醒（本国机场除外）', th: 'ยังไม่มีตั๋วที่ลงทะเบียน — แจ้งเตือนเสริมเฉพาะสนามบินต่างประเทศ (ยกเว้นสนามบินในประเทศบ้านเกิด)', vi: 'Chưa có vé nào — chỉ thông báo bổ sung ở sân bay nước ngoài (trừ sân bay quê nhà)', es: 'No hay billetes registrados: solo avisa en aeropuertos extranjeros como respaldo (los del país de origen se excluyen)', ru:'Билеты не зарегистрированы — в качестве запасного варианта предупреждаются только зарубежные аэропорты (аэропорты страны проживания исключены)' },
    ticketArrTime: { ko: '도착 예정', en: 'Arrival', ja: '到着予定', zh: '到达时间', th: 'เวลาถึง', vi: 'Giờ đến', es: 'Llegada', ru:'Прибытие' },
    ticketDelete: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    ticketAdd: { ko: '항공권 직접 추가', en: 'Add a ticket', ja: '航空券を直接追加', zh: '手动添加机票', th: 'เพิ่มตั๋วเอง', vi: 'Thêm vé thủ công', es: 'Añadir billete', ru:'Добавить билет' },
    ticketSave: { ko: '연결', en: 'Link', ja: '登録', zh: '登记', th: 'เชื่อมต่อ', vi: 'Liên kết', es: 'Vincular', ru:'Связь' },
    ticketAdded: { ko: '항공권을 공항 도착 알림에 연결했어요', en: 'Ticket linked to airport arrival alerts', ja: '航空券を空港到着通知に登録しました', zh: '已将机票关联到机场到达提醒', th: 'เชื่อมตั๋วกับการแจ้งเตือนถึงสนามบินแล้ว', vi: 'Đã liên kết vé với thông báo đến sân bay', es: 'Billete vinculado a los avisos de llegada al aeropuerto', ru:'Билет связан с оповещениями о прибытии в аэропорт' },
    ticketDeleted: { ko: '항공권을 삭제했어요', en: 'Ticket removed', ja: '航空券を削除しました', zh: '已删除机票', th: 'ลบตั๋วแล้ว', vi: 'Đã xóa vé', es: 'Billete eliminado', ru:'Билет удален' },
    ticketInvalid: { ko: '출발·도착 공항 3자리 코드와 도착 시각을 확인해 주세요', en: 'Check the 3-letter airport codes and the arrival time', ja: '3文字の空港コードと到着時刻を確認してください', zh: '请确认3位机场代码和到达时间', th: 'กรุณาตรวจสอบรหัสสนามบิน 3 ตัวอักษรและเวลาถึง', vi: 'Hãy kiểm tra mã sân bay 3 chữ cái và giờ đến', es: 'Revisa los códigos de aeropuerto de 3 letras y la hora de llegada', ru:'Проверьте трехбуквенные коды аэропортов и время прибытия.' },
    ticketPast: { ko: '도착 시각이 이미 지났어요', en: 'That arrival time has already passed', ja: '到着時刻がすでに過ぎています', zh: '到达时间已经过去', th: 'เวลาถึงผ่านไปแล้ว', vi: 'Giờ đến đã qua rồi', es: 'Esa hora de llegada ya pasó', ru:'Время прибытия уже прошло' },
    homeCountry: { ko: '홈 국가', en: 'Home country', ja: 'ホーム国', zh: '本国', th: 'ประเทศบ้านเกิด', vi: 'Quốc gia quê nhà', es: 'País de origen', ru:'Родная страна' },
    homeNote: { ko: '티켓이 없을 때 홈 국가 공항은 알리지 않아요', en: 'With no tickets, airports in your home country stay silent', ja: '航空券がないとき、ホーム国の空港では通知しません', zh: '没有机票时，本国机场不提醒', th: 'เมื่อไม่มีตั๋ว สนามบินในประเทศบ้านเกิดจะไม่แจ้งเตือน', vi: 'Khi chưa có vé, sân bay ở quê nhà sẽ không thông báo', es: 'Sin billetes, los aeropuertos de tu país no avisan', ru:'Без билетов аэропорты вашей родной страны хранят молчание' },
    homeOther: { ko: '기타', en: 'Other', ja: 'その他', zh: '其他', th: 'อื่นๆ', vi: 'Khác', es: 'Otro', ru:'Другой' },
    depPh: { ko: '출발 공항 (예: PUS)', en: 'From airport (e.g. PUS)', ja: '出発空港（例: PUS）', zh: '出发机场（例：PUS）', th: 'สนามบินต้นทาง (เช่น PUS)', vi: 'Sân bay đi (vd: PUS)', es: 'Aeropuerto de salida (ej. PUS)', ru:'Из аэропорта (например, PUS)' },
    arrPh: { ko: '도착 공항 (예: BKK)', en: 'To airport (e.g. BKK)', ja: '到着空港（例: BKK）', zh: '到达机场（例：BKK）', th: 'สนามบินปลายทาง (เช่น BKK)', vi: 'Sân bay đến (vd: BKK)', es: 'Aeropuerto de llegada (ej. BKK)', ru:'В аэропорт (например, BKK)' },
    /* 나라 이름 */
    ccKR: { ko: '대한민국', en: 'South Korea', ja: '韓国', zh: '韩国', th: 'เกาหลีใต้', vi: 'Hàn Quốc', es: 'Corea del Sur', ru:'Южная Корея' },
    ccTH: { ko: '태국', en: 'Thailand', ja: 'タイ', zh: '泰国', th: 'ไทย', vi: 'Thái Lan', es: 'Tailandia', ru:'Таиланд' },
    ccJP: { ko: '일본', en: 'Japan', ja: '日本', zh: '日本', th: 'ญี่ปุ่น', vi: 'Nhật Bản', es: 'Japón', ru:'Япония' },
    ccVN: { ko: '베트남', en: 'Vietnam', ja: 'ベトナム', zh: '越南', th: 'เวียดนาม', vi: 'Việt Nam', es: 'Vietnam', ru:'Вьетнам' },
    ccCN: { ko: '중국', en: 'China', ja: '中国', zh: '中国', th: 'จีน', vi: 'Trung Quốc', es: 'China', ru:'Китай' },
    ccHK: { ko: '홍콩', en: 'Hong Kong', ja: '香港', zh: '香港', th: 'ฮ่องกง', vi: 'Hồng Kông', es: 'Hong Kong', ru:'Гонконг' },
    ccTW: { ko: '대만', en: 'Taiwan', ja: '台湾', zh: '台湾', th: 'ไต้หวัน', vi: 'Đài Loan', es: 'Taiwán', ru:'Тайвань' }
  };
  function tr(k, vars) {
    var row = T[k]; var s = row ? (row[lang433()] || row.ko || '') : String(k || '');
    if (vars) { for (var key in vars) { if (Object.prototype.hasOwnProperty.call(vars, key)) s = s.split('{' + key + '}').join(String(vars[key] == null ? '' : vars[key])); } }
    return s;
  }
  var CC_KEY = { KR: 'ccKR', TH: 'ccTH', JP: 'ccJP', VN: 'ccVN', CN: 'ccCN', HK: 'ccHK', TW: 'ccTW' };

  /* =====================================================================
     공항 17곳 — v437: 주요 여객터미널 좌표(WGS84 · OpenStreetMap 터미널 건물 중심) + 추가 터미널
       zones[0] 이 대표 터미널(lat·lng), zones[1..] 는 같은 공항의 다른 여객터미널(반경 450m)
     ===================================================================== */
  var AIRPORTS = [
    { code: 'ICN', cc: 'KR', lat: 37.44964, lng: 126.45086, zones: [[37.44964, 126.45086], [37.46805, 126.43423]], n: { ko: '인천국제공항', en: 'Incheon Intl Airport', ja: '仁川国際空港', zh: '仁川国际机场', th: 'สนามบินอินชอน', vi: 'Sân bay Quốc tế Incheon', es: 'Aeropuerto Int. de Incheon', ru:'Международный аэропорт Инчхон' } },
    { code: 'GMP', cc: 'KR', lat: 37.56606, lng: 126.80070, zones: [[37.56606, 126.80070], [37.55847, 126.80300]], n: { ko: '김포국제공항', en: 'Gimpo Intl Airport', ja: '金浦国際空港', zh: '金浦国际机场', th: 'สนามบินกิมโป', vi: 'Sân bay Quốc tế Gimpo', es: 'Aeropuerto Int. de Gimpo', ru:'Международный аэропорт Гимпо' } },
    { code: 'PUS', cc: 'KR', lat: 35.17239, lng: 128.94682, zones: [[35.17239, 128.94682], [35.17028, 128.94873]], n: { ko: '김해국제공항', en: 'Gimhae Intl Airport', ja: '金海国際空港', zh: '金海国际机场', th: 'สนามบินกิมแฮ', vi: 'Sân bay Quốc tế Gimhae', es: 'Aeropuerto Int. de Gimhae', ru:'Международный аэропорт Кимхэ' } },
    { code: 'CJU', cc: 'KR', lat: 33.50631, lng: 126.49263, zones: [[33.50631, 126.49263]], n: { ko: '제주국제공항', en: 'Jeju Intl Airport', ja: '済州国際空港', zh: '济州国际机场', th: 'สนามบินเชจู', vi: 'Sân bay Quốc tế Jeju', es: 'Aeropuerto Int. de Jeju', ru:'Международный аэропорт Чеджу' } },
    { code: 'BKK', cc: 'TH', lat: 13.69153, lng: 100.75054, zones: [[13.69153, 100.75054]], n: { ko: '수완나품 국제공항', en: 'Suvarnabhumi Airport', ja: 'スワンナプーム国際空港', zh: '素万那普国际机场', th: 'ท่าอากาศยานสุวรรณภูมิ', vi: 'Sân bay Suvarnabhumi', es: 'Aeropuerto Suvarnabhumi', ru:'Аэропорт Суварнабхуми' } },
    { code: 'DMK', cc: 'TH', lat: 13.92110, lng: 100.60371, zones: [[13.92110, 100.60371], [13.91747, 100.60187]], n: { ko: '돈므앙 국제공항', en: 'Don Mueang Intl Airport', ja: 'ドンムアン国際空港', zh: '廊曼国际机场', th: 'ท่าอากาศยานดอนเมือง', vi: 'Sân bay Don Mueang', es: 'Aeropuerto Don Mueang', ru:'Международный аэропорт Дон Муанг' } },
    { code: 'HKT', cc: 'TH', lat: 8.10581, lng: 98.30555, zones: [[8.10581, 98.30555], [8.10811, 98.30625]], n: { ko: '푸켓 국제공항', en: 'Phuket Intl Airport', ja: 'プーケット国際空港', zh: '普吉国际机场', th: 'ท่าอากาศยานภูเก็ต', vi: 'Sân bay Phuket', es: 'Aeropuerto de Phuket', ru:'Международный аэропорт Пхукет' } },
    { code: 'CNX', cc: 'TH', lat: 18.76900, lng: 98.96811, zones: [[18.76900, 98.96811], [18.76710, 98.96830]], n: { ko: '치앙마이 국제공항', en: 'Chiang Mai Intl Airport', ja: 'チェンマイ国際空港', zh: '清迈国际机场', th: 'ท่าอากาศยานเชียงใหม่', vi: 'Sân bay Chiang Mai', es: 'Aeropuerto de Chiang Mai', ru:'Международный аэропорт Чиангмай' } },
    { code: 'NRT', cc: 'JP', lat: 35.76309, lng: 140.38641, zones: [[35.76309, 140.38641], [35.77291, 140.38924], [35.77836, 140.38497]], n: { ko: '나리타 국제공항', en: 'Narita Intl Airport', ja: '成田国際空港', zh: '成田国际机场', th: 'ท่าอากาศยานนาริตะ', vi: 'Sân bay Narita', es: 'Aeropuerto de Narita', ru:'Международный аэропорт Нарита' } },
    { code: 'HND', cc: 'JP', lat: 35.54577, lng: 139.76902, zones: [[35.54577, 139.76902], [35.55078, 139.78266], [35.55275, 139.78847]], n: { ko: '하네다 공항', en: 'Haneda Airport', ja: '羽田空港', zh: '羽田机场', th: 'ท่าอากาศยานฮาเนดะ', vi: 'Sân bay Haneda', es: 'Aeropuerto de Haneda', ru:'Ханэда аэропорт' } },
    { code: 'KIX', cc: 'JP', lat: 34.43436, lng: 135.24495, zones: [[34.43436, 135.24495], [34.43886, 135.23225]], n: { ko: '간사이 국제공항', en: 'Kansai Intl Airport', ja: '関西国際空港', zh: '关西国际机场', th: 'ท่าอากาศยานคันไซ', vi: 'Sân bay Kansai', es: 'Aeropuerto de Kansai', ru:'Международный аэропорт Кансай' } },
    { code: 'SGN', cc: 'VN', lat: 10.81680, lng: 106.66433, zones: [[10.81680, 106.66433], [10.81390, 106.66209], [10.81207, 106.65369]], n: { ko: '떤선녓 국제공항', en: 'Tan Son Nhat Intl Airport', ja: 'タンソンニャット国際空港', zh: '新山一国际机场', th: 'ท่าอากาศยานเตินเซินเญิ้ต', vi: 'Sân bay Tân Sơn Nhất', es: 'Aeropuerto Tan Son Nhat', ru:'Международный аэропорт Таншоннят' } },
    { code: 'HAN', cc: 'VN', lat: 21.21858, lng: 105.79228, zones: [[21.21858, 105.79228], [21.21457, 105.80268]], n: { ko: '노이바이 국제공항', en: 'Noi Bai Intl Airport', ja: 'ノイバイ国際空港', zh: '内排国际机场', th: 'ท่าอากาศยานโน่ยบ่าย', vi: 'Sân bay Nội Bài', es: 'Aeropuerto Noi Bai', ru:'Международный аэропорт Нойбай' } },
    { code: 'DAD', cc: 'VN', lat: 16.05623, lng: 108.20231, zones: [[16.05623, 108.20231], [16.05311, 108.20277]], n: { ko: '다낭 국제공항', en: 'Da Nang Intl Airport', ja: 'ダナン国際空港', zh: '岘港国际机场', th: 'ท่าอากาศยานดานัง', vi: 'Sân bay Đà Nẵng', es: 'Aeropuerto de Da Nang', ru:'Международный аэропорт Дананг' } },
    { code: 'PVG', cc: 'CN', lat: 31.15127, lng: 121.79769, zones: [[31.15127, 121.79769], [31.15360, 121.80593]], n: { ko: '푸둥 국제공항', en: 'Pudong Intl Airport', ja: '浦東国際空港', zh: '浦东国际机场', th: 'ท่าอากาศยานผู่ตง', vi: 'Sân bay Phố Đông', es: 'Aeropuerto de Pudong', ru:'Международный аэропорт Пудун' } },
    { code: 'SZX', cc: 'CN', lat: 22.63102, lng: 113.80673, zones: [[22.63102, 113.80673]], n: { ko: '선전 바오안 국제공항', en: 'Shenzhen Bao’an Intl Airport', ja: '深圳宝安国際空港', zh: '深圳宝安国际机场', th: 'ท่าอากาศยานเซินเจิ้นเป่าอัน', vi: 'Sân bay Bảo An Thâm Quyến', es: 'Aeropuerto Bao’an de Shenzhen', ru:'Международный аэропорт Шэньчжэнь Баоань' } },
    { code: 'HKG', cc: 'HK', lat: 22.31386, lng: 113.92978, zones: [[22.31386, 113.92978], [22.31655, 113.93852]], n: { ko: '홍콩 국제공항', en: 'Hong Kong Intl Airport', ja: '香港国際空港', zh: '香港国际机场', th: 'ท่าอากาศยานนานาชาติฮ่องกง', vi: 'Sân bay Quốc tế Hồng Kông', es: 'Aeropuerto Int. de Hong Kong', ru:'Международный аэропорт Гонконга' } }
  ];
  var TAXI_APPS = {
    KR: [
      { name: '카카오 T', pkg: 'com.kakao.taxi', web: 'https://www.kakaocorp.com/page/service/service/KakaoT', top: 1 },
      { name: 'Uber', pkg: 'com.ubercab', web: 'https://m.uber.com/looking' }
    ],
    TH: [
      { name: 'Grab', pkg: 'com.grabtaxi.passenger', web: 'https://www.grab.com/th/en/', top: 1 },
      { name: 'Bolt', pkg: 'ee.mtakso.client', web: 'https://bolt.eu/' }
    ],
    VN: [
      { name: 'Grab', pkg: 'com.grabtaxi.passenger', web: 'https://www.grab.com/vn/en/', top: 1 },
      { name: 'Xanh SM', pkg: 'com.gsm.customer', web: 'https://www.xanhsm.com/' }
    ],
    JP: [
      { name: 'GO', pkg: 'com.dena.automotive.taxibell', web: 'https://go.mo-t.com', top: 1 },
      { name: 'Uber', pkg: 'com.ubercab', web: 'https://m.uber.com/looking' }
    ],
    CN: [
      { name: '고덕지도', pkg: 'com.autonavi.minimap', web: 'https://www.amap.com', top: 1, n: { ko: '고덕지도', en: 'Amap', ja: '高徳地図', zh: '高德地图', th: 'Amap', vi: 'Amap', es: 'Amap', ru:'Амап' } },
      { name: 'DiDi', pkg: 'com.sdu.didi.psnger', web: 'https://web.didiglobal.com', n: { ko: '디디', en: 'DiDi', ja: 'DiDi', zh: '滴滴出行', th: 'DiDi', vi: 'DiDi', es: 'DiDi', ru:'ДиДи' } }
    ],
    HK: [
      { name: 'Uber', pkg: 'com.ubercab', web: 'https://m.uber.com/looking', top: 1 }
    ],
    GLOBAL: [
      { name: 'Uber', pkg: 'com.ubercab', web: 'https://m.uber.com/looking', top: 1 }
    ]
  };
  var MORE_CC = { KR: 'KR', TH: 'TH', VN: 'VN', JP: 'JP', CN: 'CN' };

  function byCode(code) {
    var c = String(code == null ? '' : code).trim().toUpperCase();
    for (var i = 0; i < AIRPORTS.length; i++) { if (AIRPORTS[i].code === c) return AIRPORTS[i]; }
    return null;
  }
  function nameOfAirport(a) {
    if (!a) return '';
    var l = lang433();
    return (a.n && (a.n[l] || a.n.ko)) || a.name || a.code || '';
  }
  function ccName(cc) {
    var k = CC_KEY[String(cc || '').toUpperCase()];
    return k ? tr(k) : String(cc || '');
  }
  function nearestByLatLng(lat, lng) {
    var best = null, bestD = 1e18;
    for (var i = 0; i < AIRPORTS.length; i++) {
      var a = AIRPORTS[i];
      var dLat = (a.lat - lat) * 111.0;
      var dLng = (a.lng - lng) * 111.0 * Math.cos(lat * Math.PI / 180);
      var d = Math.sqrt(dLat * dLat + dLng * dLng);
      if (d < bestD) { bestD = d; best = a; }
    }
    /* 20km 안쪽만 그 공항으로 본다 */
    return (best && bestD <= 20) ? best : null;
  }
  function getAirports() {
    var out = [];
    for (var i = 0; i < AIRPORTS.length; i++) {
      var a = AIRPORTS[i];
      out.push({ code: a.code, country: a.cc, lat: a.lat, lng: a.lng, name: nameOfAirport(a), zones: (a.zones || [[a.lat, a.lng]]).length, terminals: a.zones || [[a.lat, a.lng]] });
    }
    return out;
  }
  function getCountryApps(cc) {
    var c = String(cc || '').toUpperCase();
    var arr = TAXI_APPS[c] || TAXI_APPS.GLOBAL;
    var out = [];
    for (var i = 0; i < arr.length; i++) {
      var a = arr[i], nm = (a.n && (a.n[lang433()] || a.n.ko)) || a.name;
      out.push({ name: nm, pkg: a.pkg, web: a.web, deep: a.deep || '', top: !!a.top });
    }
    return out;
  }

  /* =====================================================================
     상태 저장 — 토글(localStorage) · 쿨다운
     ===================================================================== */
  function isEnabled() { return lsGet(LS_ON) !== '0'; }
  function setEnabled(on) {
    var v = on ? '1' : '0';
    lsSet(LS_ON, v);
    if (!on) closeSheet();
    paintSettings();
    /* v435 170번 — 네이티브 공항 지오펜스 등록·해제 동기화 (켤 때만 권한 안내 · v435-shared-mail.js 가 정의) */
    try { if (typeof window.jb435GeofenceToggle === 'function') window.jb435GeofenceToggle(!!on); } catch (e435) { }
    try { toast(tr(on ? 'setOn' : 'setOff')); } catch (e0) { }
    return isEnabled();
  }
  function getLast() {
    var o = lsJson(LS_LAST, null);
    if (!o || typeof o !== 'object') return null;
    return { code: String(o.code || ''), ts: Number(o.ts) || 0, transition: String(o.transition || 'EXIT') };
  }
  function resetCooldown() { try { localStorage.removeItem(LS_LAST); } catch (e) { } return true; }
  function inCooldown(code, now) {
    var last = getLast();
    if (!last) return false;
    if (last.code && code && last.code !== code) return false;
    return (now - last.ts) < COOLDOWN_MS && (now - last.ts) >= 0;
  }

  /* =====================================================================
     v437 — 항공권(티켓) 기준 공항 필터
       · localStorage jb437_flights_v1 : [{ id, dep, arr, arrTime, src }]  (PII 없음 — 공항 코드·도착 시각만)
       · jb437_home_country_v1 : 홈 국가 (기본 'KR')
       · Kotlin AirportTriggerJudge.shouldTriggerAirport 와 같은 로직
     ===================================================================== */
  function getHomeCountry() {
    var h = String(lsGet(LS_HOME) || 'KR').trim().toUpperCase();
    return /^[A-Z]{2,5}$/.test(h) ? h : 'KR';
  }
  function normalizeTicket(t) {
    if (!t || typeof t !== 'object') return null;
    var dep = String(t.dep == null ? '' : t.dep).trim().toUpperCase();
    var arr = String(t.arr == null ? '' : t.arr).trim().toUpperCase();
    var at = Number(t.arrTime);
    if (!CODE3.test(dep) || !CODE3.test(arr) || dep === arr) return null;
    if (!isFinite(at) || at <= 0) return null;
    var src = String(t.src == null ? 'manual' : t.src).slice(0, 16);
    var id = String(t.id || ('f' + Math.round(at) + dep + arr));
    return { id: id, dep: dep, arr: arr, arrTime: Math.round(at), src: src };
  }
  function loadTicketsRaw() {
    var raw = lsJson(LS_TICKETS, []);
    var out = [];
    if (!raw || raw.length === undefined) return out;
    for (var i = 0; i < raw.length && out.length < 50; i++) {
      var n = normalizeTicket(raw[i]);
      if (n) out.push(n);
    }
    return out;
  }
  function getTickets() {
    var list = loadTicketsRaw();
    var now = nowMs(), keep = [];
    for (var i = 0; i < list.length; i++) { if (now <= list[i].arrTime + TICKET_TTL_AFTER_MS) keep.push(list[i]); }
    if (keep.length !== list.length) { lsJsonSet(LS_TICKETS, keep); syncTicketsNative(); }
    return keep;
  }
  function saveTickets(list) {
    lsJsonSet(LS_TICKETS, list || []);
    syncTicketsNative();
    try { paintSettings(); } catch (e0) { }
    return true;
  }
  function addTicket(t) {
    var n = normalizeTicket(t);
    if (!n) return { ok: false, reason: 'invalid' };
    var list = loadTicketsRaw();
    for (var i = 0; i < list.length; i++) {
      if (list[i].dep === n.dep && list[i].arr === n.arr && Math.abs(list[i].arrTime - n.arrTime) < 60000) {
        return { ok: true, duplicate: true, ticket: list[i] };
      }
    }
    list.push(n);
    list.sort(function (a, b) { return a.arrTime - b.arrTime; });
    saveTickets(list);
    return { ok: true, duplicate: false, ticket: n };
  }
  function removeTicket(id) {
    var key = String(id || '');
    var list = loadTicketsRaw(), out = [], removed = false;
    for (var i = 0; i < list.length; i++) {
      if (String(list[i].id) === key) { removed = true; } else { out.push(list[i]); }
    }
    if (removed) saveTickets(out);
    return removed;
  }
  function clearTickets() { saveTickets([]); return true; }
  function setHomeCountry(cc) {
    var v = String(cc || '').trim().toUpperCase();
    if (!/^[A-Z]{2,5}$/.test(v)) return false;
    lsSet(LS_HOME, v);
    syncTicketsNative();
    try { paintSettings(); } catch (e0) { }
    return true;
  }
  function syncTicketsNative() {
    try {
      var B = window.AndroidBridge; if (!B || typeof B.syncFlightTicketsJson !== 'function') return false;
      var list = loadTicketsRaw();
      var payload = { v: REV, home: getHomeCountry(), tickets: [] };
      for (var i = 0; i < list.length; i++) payload.tickets.push({ dep: list[i].dep, arr: list[i].arr, arrTime: list[i].arrTime });
      B.syncFlightTicketsJson(JSON.stringify(payload));
      return true;
    } catch (e) { return false; }
  }
  /**
   * v437 판단 함수 — Kotlin AirportTriggerJudge.decide 와 같은 로직
   *   1) 등록 티켓(도착 +24시간 뒤 만료)이 있으면:
   *      - 출발 공항(도착 24시간 전 ~ 도착 +6시간): 절대 차단
   *      - 도착 공항(-30분 ~ +6시간): 발동
   *      - 그 밖: 미발동
   *   2) 티켓이 없으면 홈 국가 공항은 차단, 해외 공항만 보조 허용
   */
  function explainAirportTrigger(code, nowArg, tickets, homeArg, cc) {
    var c = String(code == null ? '' : code).trim().toUpperCase();
    var h = String(homeArg == null ? getHomeCountry() : homeArg).trim().toUpperCase();
    if (!h) h = 'KR';
    var now = Number(nowArg); if (!isFinite(now) || now <= 0) now = nowMs();
    var src = (tickets == null) ? loadTicketsRaw() : tickets;
    var arr = [];
    if (src && src.length !== undefined) {
      for (var i = 0; i < src.length; i++) { var n = normalizeTicket(src[i]); if (n) arr.push(n); }
    }
    var rel = [];
    for (var j = 0; j < arr.length; j++) { if (now <= arr[j].arrTime + TICKET_TTL_AFTER_MS) rel.push(arr[j]); }
    if (rel.length > 0) {
      /* 1) 출발 공항 절대 차단 */
      for (var k = 0; k < rel.length; k++) {
        if (rel[k].dep === c && now >= rel[k].arrTime - DEPART_BEFORE_MS && now <= rel[k].arrTime + ARRIVE_AFTER_MS) {
          return { trigger: false, reason: 'departure_block', code: c, arrTime: rel[k].arrTime };
        }
      }
      /* 2) 도착 공항 도착 창(-30분 ~ +6시간) */
      for (var m = 0; m < rel.length; m++) {
        if (rel[m].arr === c && now >= rel[m].arrTime - ARRIVE_BEFORE_MS && now <= rel[m].arrTime + ARRIVE_AFTER_MS) {
          return { trigger: true, reason: 'arrival_window', code: c, arrTime: rel[m].arrTime };
        }
      }
      var isArr = false, isDep = false;
      for (var p = 0; p < rel.length; p++) { if (rel[p].arr === c) isArr = true; if (rel[p].dep === c) isDep = true; }
      return { trigger: false, reason: isArr ? 'outside_window' : (isDep ? 'departure_inactive' : 'not_ticket_airport'), code: c };
    }
    /* 3) 티켓 미등록 폴백 */
    var hl = HOME_AIRPORTS[h] || [];
    for (var q = 0; q < hl.length; q++) { if (hl[q] === c) return { trigger: false, reason: 'home_airport_block', code: c }; }
    if (cc && String(cc).toUpperCase() === h) return { trigger: false, reason: 'home_airport_block', code: c };
    return { trigger: true, reason: 'fallback_overseas', code: c };
  }
  function shouldTriggerAirport(code, nowArg, tickets, homeCountry) {
    return explainAirportTrigger(code, nowArg, tickets, homeCountry, '').trigger;
  }

  /* =====================================================================
     저장된 숙소 (오늘의 숙소) — 기존 저장소를 안전하게 읽기만 한다
     ===================================================================== */
  function hotelFrom(h, src) {
    if (!h) return null;
    var name = String(h.name || '').trim(), addr = String(h.addr || h.address || '').trim();
    if (!name && !addr) return null;
    var lat = null, lng = null;
    try { if (h.lat != null && h.lat !== '' && isFinite(Number(h.lat))) lat = Number(h.lat); } catch (e0) { }
    try { if (h.lng != null && h.lng !== '' && isFinite(Number(h.lng))) lng = Number(h.lng); else if (h.lon != null && h.lon !== '' && isFinite(Number(h.lon))) lng = Number(h.lon); } catch (e1) { }
    try { if (h.longitude != null && isFinite(Number(h.longitude)) && lng === null) lng = Number(h.longitude); } catch (e2) { }
    return { name: name, addr: addr, city: String(h.city || ''), lat: lat, lng: lng, source: src || '' };
  }
  function getHotel() {
    try {
      if (typeof window.v291HotelBase === 'function') {
        var hb = window.v291HotelBase();
        if (hb) {
          var h1 = hotelFrom({ name: hb.name || (hb.hotel && hb.hotel.name) || '', addr: hb.addr || (hb.hotel && hb.hotel.addr) || '', city: hb.city || '', lat: hb.lat, lon: hb.lon }, 'v291');
          if (h1) return h1;
        }
      }
    } catch (e0) { }
    try {
      if (typeof window.v169TodayHotel === 'function') {
        var r = window.v169TodayHotel();
        var h2 = r && r.hotel ? hotelFrom(r.hotel, 'v169') : null;
        if (h2) return h2;
      }
    } catch (e1) { }
    try {
      var m = lsJson('jb169_vault_meta_v1', null);
      if (m && m.hotels && m.hotels.length) {
        var pick = null, i;
        if (m.pin) { for (i = 0; i < m.hotels.length; i++) { if (String(m.hotels[i].id) === String(m.pin)) { pick = m.hotels[i]; break; } } }
        if (!pick) pick = m.hotels[0];
        var h3 = hotelFrom(pick, 'ls');
        if (h3) return h3;
      }
    } catch (e2) { }
    return null;
  }

  /* =====================================================================
     스타일 (라이트/다크 · 7개 국어 길이 대응 · 168 도크 보장 포함)
     ===================================================================== */
  function css433() {
    var s = '';
    s += '#v433AtWrap{position:fixed;left:0;right:0;top:0;bottom:0;z-index:2147482000;display:flex;align-items:flex-end;justify-content:center;background:rgba(8,10,16,.44);-webkit-tap-highlight-color:transparent;padding:0 0 env(safe-area-inset-bottom,0px)}' +
         '#v433AtWrap[hidden]{display:none !important}' +
         '#v433AtSheet{width:100%;max-width:460px;max-height:88dvh;overflow:auto;background:var(--card,#fff);color:var(--ink,#16181D);border-radius:24px 24px 0 0;box-shadow:0 -12px 40px rgba(8,12,22,.28);padding:10px 16px 16px;box-sizing:border-box;font-family:inherit;animation:v433AtUp .22s cubic-bezier(.22,.72,.2,1) both}' +
         'html[data-theme="dark"] #v433AtSheet{background:#171D29;border-top:1.5px solid #2B3446}' +
         '@keyframes v433AtUp{from{transform:translateY(28px);opacity:.4}to{transform:translateY(0);opacity:1}}' +
         '@media (prefers-reduced-motion: reduce){#v433AtSheet{animation:none}}' +
         '#v433AtSheet .v433AtHandle{width:38px;height:4px;border-radius:999px;background:var(--line,#E5E7EB);margin:0 auto 10px}' +
         '#v433AtSheet .v433AtHead{display:flex;align-items:center;gap:10px}' +
         '#v433AtSheet .v433AtIco{flex:0 0 auto;width:40px;height:40px;border-radius:13px;background:linear-gradient(135deg,#FFE08A,#F5B301);display:flex;align-items:center;justify-content:center}' +
         '#v433AtSheet .v433AtIco svg{width:24px;height:24px;display:block}' +
         '#v433AtSheet .v433AtHt{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
         '#v433AtSheet #v433AtTitle{margin:0;font-size:17px;font-weight:900;line-height:1.25;letter-spacing:-.3px;color:var(--ink,#16181D)}' +
         '#v433AtSheet #v433AtSub{font-size:11.5px;font-weight:800;color:var(--sub,#6F7278);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v433AtSheet .v433AtIconBtn{flex:0 0 auto;width:34px;height:34px;border-radius:999px;border:1.5px solid var(--line,#E5E7EB);background:var(--bg,#FBF6EC);color:var(--ink,#16181D);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;line-height:1;display:flex;align-items:center;justify-content:center;padding:0}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtIconBtn{background:#1E2533;border-color:#33405A;color:#F4F6FA}' +
         '#v433AtSheet #v433AtMsg{margin:12px 2px 12px;font-size:15px;font-weight:900;line-height:1.4;color:var(--ink,#16181D);word-break:keep-all}' +
         '#v433AtSheet .v433AtHeadTx{display:block;font-size:10.5px;font-weight:900;letter-spacing:.4px;color:var(--sub,#6F7278);margin:0 2px 6px}' +
         '#v433AtHotel{border:1.5px solid var(--line,#E5E7EB);background:var(--bg,#FBF6EC);border-radius:16px;padding:10px 11px;margin:0 0 12px}' +
         'html[data-theme="dark"] #v433AtHotel{background:#1E2533;border-color:#33405A}' +
         '#v433AtHotel .v433AtHName{font-size:13px;font-weight:900;line-height:1.3;color:var(--ink,#16181D);word-break:break-word}' +
         '#v433AtHotel .v433AtHAddr{font-size:12px;font-weight:700;line-height:1.4;color:var(--sub,#6F7278);margin-top:2px;word-break:break-word}' +
         '#v433AtHotel .v433AtHRow{display:flex;gap:6px;margin-top:8px}' +
         '#v433AtHotel .v433AtHBtn{flex:1 1 0;min-width:0;min-height:36px;border-radius:11px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#16181D);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;padding:0 8px;white-space:nowrap}' +
         'html[data-theme="dark"] #v433AtHotel .v433AtHBtn{background:#171D29;border-color:#33405A;color:#F4F6FA}' +
         '#v433AtHotel .v433AtHNone{margin:0;font-size:12px;font-weight:800;line-height:1.45;color:var(--sub,#6F7278);word-break:keep-all}' +
         /* v437 — 두 갈래(택시·픽업 / 공항버스·공항철도) */
         '#v433AtSheet .v433AtBranch{margin:0 0 12px;padding:10px 10px 11px;border:1.5px solid var(--line,#E5E7EB);border-radius:18px;background:var(--card,#fff);box-sizing:border-box}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtBranch{background:#151B26;border-color:#2B3446}' +
         '#v433AtSheet #v433AtTaxiBranch{border-color:#F5B301;background:#FFFDF5}' +
         'html[data-theme="dark"] #v433AtSheet #v433AtTaxiBranch{background:#221D10;border-color:#B28A12}' +
         '#v433AtSheet .v433AtBranchHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 1px 8px}' +
         '#v433AtSheet .v433AtBranchTitle{font-size:13px;font-weight:900;letter-spacing:-.1px;color:var(--ink,#16181D);line-height:1.3}' +
         '#v433AtSheet .v433AtMini{flex:0 0 auto;min-height:30px;border-radius:999px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#16181D);font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;padding:0 10px;white-space:nowrap}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtMini{background:#1E2533;border-color:#33405A;color:#F4F6FA}' +
         '#v433AtSheet .v433AtSvcList{display:flex;flex-direction:column;gap:7px}' +
         '#v433AtSheet .v433AtSvc{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;border-radius:15px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#16181D);font-family:inherit;cursor:pointer;padding:7px 12px;text-align:left;box-sizing:border-box}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtSvc{background:#1E2533;border-color:#33405A}' +
         '#v433AtSheet .v433AtSvc:active{transform:scale(.985)}' +
         '#v433AtSheet .v433AtSvc.top{border-color:#F5B301;background:#FFF8E1}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtSvc.top{background:#2A2310;border-color:#B28A12}' +
         '#v433AtSheet .v433AtSvcIco{flex:0 0 auto;width:36px;height:36px;border-radius:11px;background:var(--fill,#F1ECE1);color:var(--ink,#16181D);font-size:14px;font-weight:900;display:flex;align-items:center;justify-content:center}' +
         '#v433AtSheet .v433AtSvcTx{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
         '#v433AtSheet .v433AtSvcName{font-size:14px;font-weight:900;line-height:1.25}' +
         '#v433AtSheet .v433AtSvcSub{font-size:11px;font-weight:800;color:var(--sub,#6F7278);line-height:1.3;word-break:keep-all}' +
         '#v433AtSheet .v433AtSvcGo{flex:0 0 auto;font-size:12px;font-weight:900;color:var(--accent-ink,#B23D00)}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtSvcGo{color:#FFB48A}' +
         '#v433AtSheet .v433AtWarn{margin:7px 1px 0;padding:8px 10px;border-radius:12px;border:1.5px dashed #D97706;background:#FFF7ED;color:#92400E;font-size:11px;font-weight:800;line-height:1.45;word-break:keep-all}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtWarn{background:#2A1D0C;border-color:#B45309;color:#FCD34D}' +
         '#v433AtSheet .v433AtWarn.flash{box-shadow:0 0 0 3px rgba(217,119,6,.35)}' +
         '#v433AtSheet #v433AtAppsHead{margin-top:9px}' +
         '#v433AtApps{display:flex;flex-direction:column;gap:7px}' +
         '#v433AtApps .v433AtApp{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;border-radius:15px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#16181D);font-family:inherit;cursor:pointer;padding:7px 12px;text-align:left;box-sizing:border-box}' +
         '#v433AtApps .v433AtApp:active{transform:scale(.985)}' +
         'html[data-theme="dark"] #v433AtApps .v433AtApp{background:#1E2533;border-color:#33405A}' +
         '#v433AtApps .v433AtApp.top{border-color:#F5B301;background:#FFFDF5}' +
         'html[data-theme="dark"] #v433AtApps .v433AtApp.top{background:#241F10;border-color:#B28A12}' +
         '#v433AtApps .v433AtAppIco{flex:0 0 auto;width:36px;height:36px;border-radius:11px;background:var(--fill,#F1ECE1);color:var(--ink,#16181D);font-size:15px;font-weight:900;display:flex;align-items:center;justify-content:center}' +
         '#v433AtApps .v433AtAppTx{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
         '#v433AtApps .v433AtAppName{font-size:14px;font-weight:900;line-height:1.25}' +
         '#v433AtApps .v433AtAppSub{font-size:11px;font-weight:800;color:var(--sub,#6F7278);line-height:1.25}' +
         '#v433AtApps .v433AtAppGo{flex:0 0 auto;font-size:12px;font-weight:900;color:var(--accent-ink,#B23D00)}' +
         'html[data-theme="dark"] #v433AtApps .v433AtAppGo{color:#FFB48A}' +
         '#v433AtSheet .v433AtFoot{display:flex;gap:8px;margin-top:12px}' +
         '#v433AtSheet .v433AtMore{flex:1 1 auto;min-height:44px;border-radius:13px;border:1.5px solid var(--line,#E5E7EB);background:var(--bg,#FBF6EC);color:var(--ink,#16181D);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;padding:0 10px}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtMore{background:#1E2533;border-color:#33405A;color:#F4F6FA}' +
         '#v433AtSheet .v433AtClose{flex:0 0 92px;min-height:44px;border-radius:13px;border:1.5px solid #1F2937;background:#1F2937;color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] #v433AtSheet .v433AtClose{background:#F4F6FA;color:#111827;border-color:#F4F6FA}' +
         '#v433AtSheet .v433AtMore[hidden]{display:none !important}';
    /* ⚙️ 설정 — 공항 도착 택시 도우미 토글 + v437 항공권 기준 공항 알림 */
    s += '#v433AirportBox{margin:2px 0 10px;padding:11px 12px;border-radius:15px;border:1.5px solid var(--line,#E2E8F0);background:var(--card,#fff);box-sizing:border-box}' +
         'html[data-theme="dark"] #v433AirportBox{background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.14)}' +
         '#v433AirportBox .v433AbTop{display:flex;align-items:center;gap:8px}' +
         '#v433AirportBox .v433AbHead{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
         '#v433AirportBox .v433AbSw{flex:0 0 auto;min-width:56px;min-height:30px;border-radius:999px;border:1.5px solid #CBD5E1;background:#EEF2F6;color:#475569;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;padding:0 12px}' +
         '#v433AirportBox .v433AbSw[aria-checked="true"]{background:#F5B301;border-color:#B28A12;color:#2B1D00}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbSw{background:#232D3E;border-color:#3B4A63;color:#CBD5E1}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbSw[aria-checked="true"]{background:#F5B301;border-color:#B28A12;color:#2B1D00}' +
         '#v433AirportBox .v433AbDesc{margin:6px 1px 0;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
         '#v433AirportBox .v433AbNote{margin:4px 1px 0;font-size:10.5px;font-weight:800;line-height:1.4;color:var(--sub,#64748b);word-break:keep-all}' +
         '#v433AirportBox .v433AbSec{margin:10px 0 0;padding:9px 0 0;border-top:1.5px solid var(--line,#E5E7EB)}' +
         '#v433AirportBox .v433AbSecHead{font-size:12px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
         '#v433AirportBox .v433AbTk{display:flex;align-items:center;gap:8px;margin:6px 0 0;padding:7px 9px;border-radius:11px;border:1.5px solid var(--line,#E5E7EB);background:var(--bg,#FBF6EC)}' +
         '#v433AirportBox .v433AbTkTx{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px;font-size:11.5px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
         '#v433AirportBox .v433AbTkTx span{font-size:10.5px;font-weight:700;color:var(--sub,#64748b)}' +
         '#v433AirportBox .v433AbTkDel{flex:0 0 auto;min-height:30px;border-radius:9px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:#B42318;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;padding:0 9px}' +
         '#v433AirportBox .v433AbAddRow{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0;align-items:stretch}' +
         '#v433AirportBox .v433AbAddRow input{flex:1 1 72px;min-width:0;min-height:34px;border-radius:10px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:800;padding:0 8px;box-sizing:border-box}' +
         '#v433AirportBox .v433AbAddRow input[type="datetime-local"]{flex:1 1 100%;min-height:36px}' +
         '#v433AirportBox .v433AbAddBtn{flex:1 1 100%;min-height:36px;border-radius:10px;border:1.5px solid #B28A12;background:#F5B301;color:#2B1D00;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
         '#v433AirportBox .v433AbHomeRow{display:flex;align-items:center;gap:8px;margin:8px 0 0}' +
         '#v433AirportBox .v433AbHomeLbl{flex:0 0 auto;font-size:11.5px;font-weight:900;color:var(--ink,#0f172a)}' +
         '#v433AirportBox .v433AbHome{flex:1 1 auto;min-width:0;min-height:34px;border-radius:10px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:800;padding:0 8px}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbAddRow input,html[data-theme="dark"] #v433AirportBox .v433AbHome,html[data-theme="dark"] #v433AirportBox .v433AbTk,html[data-theme="dark"] #v433AirportBox .v433AbTkDel{background:#171D29;border-color:#33405A;color:#F4F6FA}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbSecHead,html[data-theme="dark"] #v433AirportBox .v433AbHead,html[data-theme="dark"] #v433AirportBox .v433AbHomeLbl{color:#F4F6FA}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbTkTx{color:#F4F6FA}';
    /* 168번 — 하단 도크를 접어도(#v408DockToggle → html.v408DockMin) 홈 5칸 바로 가기 바는 그대로 보이고 눌린다 */
    s += 'html.v408DockMin #bottomToolsBar.btools,body.v274barhidden #bottomToolsBar.btools{display:flex !important;visibility:visible !important;opacity:1 !important;transform:none !important;pointer-events:auto !important;bottom:var(--v402DockH,24px) !important}' +
         'html.v408DockMin #bottomToolsBar.btools #v269QuickRow{visibility:visible !important;opacity:1 !important}' +
         'html.v408DockMin #bottomToolsBar.btools .v269qbtn{pointer-events:auto !important;visibility:visible !important;opacity:1 !important}' +
         'html.v408DockMin #bottomToolsBar.btools #v274BarHideBtn{pointer-events:auto !important;font-size:0 !important}' +
         'html.v408DockMin.v402DockOn #v402Dock #v408DockToggle{pointer-events:auto !important}';
    return s;
  }
  function ensureCss() {
    try {
      if (el('v433Css')) return;
      var st = document.createElement('style'); st.id = 'v433Css'; st.textContent = css433();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     안내 시트 DOM
     ===================================================================== */
  var sheet = { open: false, code: '', cc: '', approvedAt: 0 };
  var SVG_TAXI = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="#2B1D00" d="M5.2 11.2 6.6 7.4C6.9 6.6 7.6 6 8.5 6h7c.9 0 1.6.6 1.9 1.4l1.4 3.8H19a1.5 1.5 0 0 1 1.5 1.5v3.8c0 .5-.4.9-.9.9h-1.2a2.3 2.3 0 0 1-4.5 0h-3.8a2.3 2.3 0 0 1-4.5 0H4.4c-.5 0-.9-.4-.9-.9v-3.8a1.5 1.5 0 0 1 1.5-1.5h.2Zm2.1-.2h9.4l-1-2.8a.4.4 0 0 0-.4-.2h-6.6a.4.4 0 0 0-.4.3l-1 2.7ZM7 14.9a1.1 1.1 0 1 0 0-2.2 1.1 1.1 0 0 0 0 2.2Zm10 0a1.1 1.1 0 1 0 0-2.2 1.1 1.1 0 0 0 0 2.2Z"/></svg>';

  function svcRow(id, svc, ico, top, nameId, subId) {
    return '<button type="button" class="v433AtSvc' + (top ? ' top' : '') + '" id="' + id + '" data-v433-svc="' + svc + '">' +
      '<span class="v433AtSvcIco" aria-hidden="true">' + ico + '</span>' +
      '<span class="v433AtSvcTx"><span class="v433AtSvcName" id="' + nameId + '"></span><span class="v433AtSvcSub" id="' + subId + '"></span></span>' +
      '<span class="v433AtSvcGo" aria-hidden="true">›</span></button>';
  }

  function ensureDom() {
    try {
      if (el('v433AtWrap')) return true;
      var w = document.createElement('div');
      w.id = 'v433AtWrap'; w.hidden = true;
      w.innerHTML = '<div id="v433AtSheet" role="dialog" aria-modal="true" aria-labelledby="v433AtTitle">' +
        '<div class="v433AtHandle" aria-hidden="true"></div>' +
        '<div class="v433AtHead">' +
          '<span class="v433AtIco" aria-hidden="true">' + SVG_TAXI + '</span>' +
          '<div class="v433AtHt"><b id="v433AtTitle"></b><span id="v433AtSub"></span></div>' +
          '<button type="button" class="v433AtIconBtn" id="v433AtSpeak">♪</button>' +
          '<button type="button" class="v433AtIconBtn" id="v433AtX">✕</button>' +
        '</div>' +
        '<p id="v433AtMsg"></p>' +
        '<div id="v433AtHotel"></div>' +
        /* v437 1갈래 — 택시·픽업 */
        '<div class="v433AtBranch" id="v433AtTaxiBranch" data-v433-branch="taxi">' +
          '<div class="v433AtBranchHead"><span class="v433AtBranchTitle" id="v433AtTaxiHead"></span>' +
            '<button type="button" class="v433AtMini" id="v433AtCopyDest" data-v433-copy="dest"></button></div>' +
          '<div class="v433AtSvcList" id="v433AtTaxiSvc">' +
            svcRow('v433AtGetTransfer', 'gettransfer', 'GT', true, 'v433AtGetTransferName', 'v433AtGetTransferSub') +
            svcRow('v433AtKlookPickup', 'klookpickup', 'K', false, 'v433AtKlookPickupName', 'v433AtKlookPickupSub') +
          '</div>' +
          '<div class="v433AtHeadTx" id="v433AtAppsHead"></div>' +
          '<div id="v433AtApps"></div>' +
        '</div>' +
        /* v437 2갈래 — 공항버스·공항철도 */
        '<div class="v433AtBranch" id="v433AtTransitBranch" data-v433-branch="transit">' +
          '<div class="v433AtBranchHead"><span class="v433AtBranchTitle" id="v433AtTransitHead"></span></div>' +
          '<div class="v433AtSvcList" id="v433AtTransitSvc">' +
            svcRow('v433AtTransitGuide', 'transit', '🚌', true, 'v433AtTransitGuideName', 'v433AtTransitGuideSub') +
            svcRow('v433AtKlookTransit', 'klooktransit', 'K', false, 'v433AtKlookTransitName', 'v433AtKlookTransitSub') +
            svcRow('v433At12Go', '12go', '12', false, 'v433At12GoName', 'v433At12GoSub') +
          '</div>' +
          '<p class="v433AtWarn" id="v433At12GoWarn" data-v433-warn="12go"></p>' +
        '</div>' +
        '<div class="v433AtFoot"><button type="button" class="v433AtMore" id="v433AtMore"></button><button type="button" class="v433AtClose" id="v433AtClose"></button></div>' +
      '</div>';
      (document.body || document.documentElement).appendChild(w);
      w.addEventListener('click', function (ev) { if (ev && ev.target === w) closeSheet(); });
      var x = el('v433AtX'); if (x) x.addEventListener('click', closeSheet);
      var cl = el('v433AtClose'); if (cl) cl.addEventListener('click', closeSheet);
      var sp = el('v433AtSpeak'); if (sp) sp.addEventListener('click', function () { speakPrompt(); });
      var mo = el('v433AtMore'); if (mo) mo.addEventListener('click', onMoreTaxi);
      var cd = el('v433AtCopyDest'); if (cd) cd.addEventListener('click', copyDestination);
      var sh = el('v433AtSheet');
      if (sh) sh.addEventListener('click', function (ev) {
        var n = ev && ev.target, d = 0, svc = '';
        while (n && d < 6) { try { if (n.getAttribute) { svc = String(n.getAttribute('data-v433-svc') || ''); if (svc) break; } } catch (e1) { } n = n.parentNode; d++; }
        if (svc) onService(svc);
      });
      var hotelBox = el('v433AtHotel');
      if (hotelBox) hotelBox.addEventListener('click', function (ev) {
        var n = ev && ev.target, d = 0, act = '';
        while (n && d < 6) { try { if (n.getAttribute) { act = String(n.getAttribute('data-v433-act') || ''); if (act) break; } } catch (e0) { } n = n.parentNode; d++; }
        if (act === 'copy') copyHotelAddr();
        else if (act === 'map') openHotelMap();
      });
      var appsBox = el('v433AtApps');
      if (appsBox) appsBox.addEventListener('click', function (ev) {
        var n = ev && ev.target, d = 0, idx = '';
        while (n && d < 6) { try { if (n.getAttribute) { idx = String(n.getAttribute('data-v433-app') || ''); if (idx !== '') break; } } catch (e1) { } n = n.parentNode; d++; }
        if (idx !== '') launchApp(Number(idx));
      });
      return true;
    } catch (e) { return false; }
  }

  function paintSheet(info) {
    var a = info.airport;
    var trns = (info.transition === 'ENTER') ? 'ENTER' : 'EXIT';
    var ttl = el('v433AtTitle'), sub = el('v433AtSub'), msg = el('v433AtMsg');
    var greet = tr('greet'), ask = tr('ask');
    if (ttl) ttl.textContent = greet;
    var subv = tr(trns === 'ENTER' ? 'subArrive' : 'sub', { a: (a ? nameOfAirport(a) : '') + (info.cc ? ' · ' + ccName(info.cc) : '') });
    if (sub) sub.textContent = subv;
    if (msg) msg.textContent = ask;
    var sh = el('v433AtSheet'); if (sh) sh.setAttribute('data-v433-transition', trns);
    var sp = el('v433AtSpeak'); if (sp) { sp.setAttribute('aria-label', tr('speakAria')); sp.title = tr('speakAria'); }
    var x = el('v433AtX'); if (x) { x.setAttribute('aria-label', tr('close')); x.title = tr('close'); }
    var cl = el('v433AtClose'); if (cl) cl.textContent = tr('close');
    /* 숙소 카드 */
    var hb = el('v433AtHotel');
    var h = getHotel();
    if (hb) {
      if (h) {
        var lines = '';
        if (h.name) lines += '<div class="v433AtHName">' + esc(h.name) + '</div>';
        if (h.addr) lines += '<div class="v433AtHAddr">' + esc(h.addr) + '</div>';
        hb.innerHTML = '<div class="v433AtHeadTx" style="margin:0 0 4px">' + esc(tr('hotelHead')) + '</div>' + lines +
          '<div class="v433AtHRow">' +
            '<button type="button" class="v433AtHBtn" data-v433-act="copy" aria-label="' + esc(tr('copyAddr')) + '">' + esc(tr('copyAddr')) + '</button>' +
            '<button type="button" class="v433AtHBtn" data-v433-act="map" aria-label="' + esc(tr('openMap')) + '">' + esc(tr('openMap')) + '</button>' +
          '</div>';
        hb.setAttribute('data-v433-hotel', '1');
      } else {
        hb.innerHTML = '<p class="v433AtHNone">' + esc(tr('noHotel')) + '</p>';
        hb.setAttribute('data-v433-hotel', '0');
      }
    }
    /* v437 — 두 갈래 이동 수단 (두 갈래 모두 동시에 보인다) */
    var th = el('v433AtTaxiHead'); if (th) th.textContent = tr('branchTaxi');
    var cdb = el('v433AtCopyDest'); if (cdb) { cdb.textContent = tr('destCopy'); cdb.setAttribute('aria-label', tr('destCopy')); }
    var gtN = el('v433AtGetTransferName'); if (gtN) gtN.textContent = 'GetTransfer';
    var gtS = el('v433AtGetTransferSub'); if (gtS) gtS.textContent = tr('gtSub');
    var kpN = el('v433AtKlookPickupName'); if (kpN) kpN.textContent = tr('klookPickup');
    var kpS = el('v433AtKlookPickupSub'); if (kpS) kpS.textContent = tr('kpSub');
    var tgh = el('v433AtTransitHead'); if (tgh) tgh.textContent = tr('branchTransit');
    var tgN = el('v433AtTransitGuideName'); if (tgN) tgN.textContent = tr('transitGuide');
    var tgS = el('v433AtTransitGuideSub'); if (tgS) tgS.textContent = tr('tgSub');
    var ktN = el('v433AtKlookTransitName'); if (ktN) ktN.textContent = tr('klookTransit');
    var ktS = el('v433AtKlookTransitSub'); if (ktS) ktS.textContent = tr('ktSub');
    var g12N = el('v433At12GoName'); if (g12N) g12N.textContent = '12Go';
    var g12S = el('v433At12GoSub'); if (g12S) g12S.textContent = tr('g12Sub');
    var w12 = el('v433At12GoWarn'); if (w12) { w12.textContent = tr('warn12go'); w12.className = 'v433AtWarn'; }
    /* 현지 호출 앱 목록 */
    var ah = el('v433AtAppsHead'); if (ah) ah.textContent = tr('appsHead');
    var ab = el('v433AtApps');
    var apps = getCountryApps(info.cc);
    if (ab) {
      var html = '';
      for (var i = 0; i < apps.length; i++) {
        var ap = apps[i];
        var initial = String(ap.name || '?').charAt(0).toUpperCase();
        html += '<button type="button" class="v433AtApp' + (ap.top ? ' top' : '') + '" data-v433-app="' + i + '" data-v433-pkg="' + esc(ap.pkg) + '" aria-label="' + esc(tr('appAria', { a: ap.name })) + '">' +
          '<span class="v433AtAppIco" aria-hidden="true">' + esc(initial) + '</span>' +
          '<span class="v433AtAppTx"><span class="v433AtAppName">' + esc(ap.name) + '</span>' +
          (ap.top ? '<span class="v433AtAppSub">' + esc(tr('top1')) + '</span>' : '') + '</span>' +
          '<span class="v433AtAppGo" aria-hidden="true">›</span></button>';
      }
      ab.innerHTML = html;
      ab.setAttribute('data-v433-apps', apps.length ? apps.map(function (x2) { return x2.name; }).join(',') : '');
    }
    var more = el('v433AtMore');
    if (more) {
      var mc = MORE_CC[info.cc] || '';
      more.hidden = !mc;
      more.textContent = tr('more');
      more.setAttribute('data-v433-cc', mc);
    }
    try { w_setLabels(info); } catch (e) { }
  }
  var currentInfo = null;
  function w_setLabels(info) { currentInfo = info; }

  function openSheet(info) {
    ensureCss(); ensureDom();
    paintSheet(info);
    var w = el('v433AtWrap'); if (!w) return false;
    w.hidden = false;
    sheet.open = true; sheet.code = info.code; sheet.cc = info.cc; sheet.openedAt = nowMs();
    try { document.body.classList.add('v433AtOpen'); } catch (e0) { }
    try { var x = el('v433AtX'); if (x && x.focus) x.focus(); } catch (e1) { }
    return true;
  }
  function closeSheet() {
    var w = el('v433AtWrap');
    if (w) w.hidden = true;
    var was = sheet.open; sheet.open = false;
    try { document.body.classList.remove('v433AtOpen'); } catch (e0) { }
    return was;
  }
  function isSheetOpen() { var w = el('v433AtWrap'); return !!(w && !w.hidden); }

  /* =====================================================================
     동작 — 복사 · 지도 · 앱 열기 · 픽업/대중교통 서비스 · 전체 택시 메뉴 · 읽어 주기
     ===================================================================== */
  function copyText(txt) {
    var t = String(txt == null ? '' : txt);
    if (!t) return false;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(t);
        return true;
      }
    } catch (e0) { }
    try {
      var ta = document.createElement('textarea');
      ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.left = '-9999px';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
      return true;
    } catch (e1) { return false; }
  }
  function hotelText(h) {
    if (!h) return '';
    if (h.addr && h.name) return h.name + '\n' + h.addr;
    return h.addr || h.name || '';
  }
  function copyHotelAddr() {
    var h = getHotel();
    var ok = copyText(hotelText(h));
    if (ok) toast(tr('copied'));
    return ok;
  }
  /* v437 — 현지 호출 앱에 붙여넣을 목적지(숙소) 복사 */
  function copyDestination() {
    var h = getHotel();
    var ok = copyText(hotelText(h));
    if (ok) toast(tr('destCopied'));
    return ok;
  }
  function openExternal(url) {
    var u = String(url || '');
    if (!/^https:\/\/[^\s"'<>]+$/i.test(u)) return false;
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternalUrl === 'function') { if (window.AndroidBridge.openExternalUrl(u)) return true; } } catch (e0) { }
    try { if (window.AND && window.AND.openExternalUrl) { if (window.AND.openExternalUrl(u)) return true; } } catch (e1) { }
    try { var w2 = window.open(u, '_blank'); if (w2) return true; } catch (e2) { }
    try { window.location.href = u; return true; } catch (e3) { return false; }
  }
  function openHotelMap() {
    var h = getHotel(); if (!h) return false;
    var q = (h.addr || h.name || '');
    if (!q && h.lat !== null && h.lng !== null) q = h.lat + ',' + h.lng;
    var url = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
    return openExternal(url);
  }
  function klookUrl(query) {
    var q = String(query || 'airport transfer');
    try {
      if (window.jb380 && window.jb380.klook && typeof window.jb380.klook.url === 'function') {
        var u = window.jb380.klook.url(q);
        if (u && u.indexOf('klook.com') >= 0 && u.indexOf('aid=') >= 0) return u;
      }
    } catch (e0) { }
    return 'https://www.klook.com/ko/search/result/?query=' + encodeURIComponent(q) + '&aid=' + KLOOK_AID;
  }
  function airportEnglishName() {
    var info = currentInfo || (sheet.code ? infoOfCode(sheet.code) : null);
    var a = info && info.airport;
    if (!a) return 'airport';
    return (a.n && (a.n.en || a.n.ko)) || a.code || 'airport';
  }
  /* 공항버스·공항철도 안내 — 구글 지도 대중교통 길찾기(숙소) , 숙소가 없으면 공항 대중교통 검색 */
  function openTransitDirections() {
    var h = getHotel();
    var info = currentInfo || (sheet.code ? infoOfCode(sheet.code) : null);
    var a = info && info.airport;
    var url = '';
    if (h) {
      var origin = a ? (a.lat + ',' + a.lng) : '';
      var dest = '';
      if (h.lat !== null && h.lng !== null) dest = h.lat + ',' + h.lng; else dest = h.addr || h.name || '';
      if (dest) url = 'https://www.google.com/maps/dir/?api=1&travelmode=transit&origin=' + encodeURIComponent(origin || nameOfAirport(a)) + '&destination=' + encodeURIComponent(dest);
    }
    if (!url) url = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(airportEnglishName() + ' airport bus train');
    return openExternal(url);
  }
  function onService(svc) {
    var s = String(svc || '');
    var ok = false;
    if (s === 'gettransfer') ok = openExternal(URL_GETTRANSFER);
    else if (s === 'klookpickup') ok = openExternal(klookUrl('airport transfer ' + airportEnglishName()));
    else if (s === 'transit') ok = openTransitDirections();
    else if (s === 'klooktransit') ok = openExternal(klookUrl('airport bus train ' + airportEnglishName() + ' ticket'));
    else if (s === '12go') {
      /* 12Go — 여행자 보험 기본 체크 경고를 눈에 띄게 + 토스트 */
      try { var w12 = el('v433At12GoWarn'); if (w12) w12.className = 'v433AtWarn flash'; } catch (eW) { }
      toast(tr('warn12go'));
      ok = openExternal(URL_12GO);
    }
    try { window.__v437LastService = { svc: s, ok: ok, at: nowMs() }; } catch (e0) { }
    try { window.__v437LastAction = s; } catch (e1) { }
    return ok;
  }
  function launchApp(idx) {
    var info = currentInfo || (sheet.code ? infoOfCode(sheet.code) : null);
    var cc = info ? info.cc : '';
    var apps = getCountryApps(cc);
    var ap = apps[Number(idx)]; if (!ap) return false;
    var ok = false;
    try {
      if (window.jbTaxi && typeof window.jbTaxi.launch === 'function') ok = !!window.jbTaxi.launch(ap.pkg, ap.deep || '', ap.web);
    } catch (e0) { ok = false; }
    if (!ok) ok = openExternal(ap.web);
    try { window.__v433LastLaunch = { pkg: ap.pkg, name: ap.name, cc: cc, ok: ok, at: nowMs() }; } catch (e1) { }
    closeSheet();
    return ok;
  }
  function onMoreTaxi() {
    var more = el('v433AtMore'); var cc = more ? String(more.getAttribute('data-v433-cc') || '') : '';
    closeSheet();
    try { if (cc && window.jbTaxi && typeof window.jbTaxi.open === 'function') return !!window.jbTaxi.open(cc); } catch (e0) { }
    return false;
  }
  function speakPrompt() {
    try {
      var info = currentInfo;
      var text = tr('notifLine');
      var h = getHotel();
      if (h && h.name) text += ' ' + h.name;
      var l = lang433();
      var code = l === 'zh' ? 'zh' : l;
      if (window.jb318 && typeof window.jb318.speakText === 'function') { window.jb318.speakText(text, code, null); return true; }
      if (typeof window.__jb221Speak === 'function') { window.__jb221Speak(text, code, null); return true; }
    } catch (e) { }
    return false;
  }

  /* =====================================================================
     공항 이탈/도착 핸들러 — Android GeofencingClient ENTER·EXIT → WebView 브리지
     ===================================================================== */
  function infoOfCode(code) {
    var a = byCode(code); if (!a) return null;
    return { code: a.code, airport: a, cc: a.cc };
  }
  function normalizeInfo(info) {
    var o = info && typeof info === 'object' ? info : {};
    var code = String(o.airportCode || o.code || o.iata || '').trim().toUpperCase();
    var a = byCode(code);
    if (!a) {
      var lat = Number(o.lat != null ? o.lat : o.latitude), lng = Number(o.lng != null ? o.lng : o.longitude);
      if (isFinite(lat) && isFinite(lng) && (lat !== 0 || lng !== 0)) a = nearestByLatLng(lat, lng);
    }
    var cc = String(o.country || o.cc || (a ? a.cc : '') || '').trim().toUpperCase();
    var trns = String(o.transition || '').trim().toUpperCase() === 'ENTER' ? 'ENTER' : 'EXIT';
    return {
      code: a ? a.code : (code || 'UNKNOWN'), airport: a, cc: cc || (a ? a.cc : 'GLOBAL'),
      name: o.airportName || (a ? nameOfAirport(a) : ''),
      transition: trns, force: !!o.force, action: String(o.action || ''), fromNotification: !!o.fromNotification
    };
  }
  function onAirportExit(info) {
    var i = normalizeInfo(info);
    var now = nowMs();
    if (!isEnabled()) return { shown: false, reason: 'off', code: i.code };
    if (!i.airport && !i.cc && !i.name) return { shown: false, reason: 'unknown_airport', code: i.code };
    if (!i.cc) i.cc = 'GLOBAL';
    var dec = { trigger: true, reason: 'forced' };
    if (!i.force) {
      dec = explainAirportTrigger(i.code, now, getTickets(), getHomeCountry(), i.cc);
      if (!dec.trigger) {
        try { window.__v433Suppressed = (window.__v433Suppressed || 0) + 1; } catch (eS) { }
        try { window.__v437LastBlocked = { code: i.code, reason: dec.reason, at: now, transition: i.transition }; } catch (eB) { }
        return { shown: false, reason: dec.reason, code: i.code, transition: i.transition };
      }
    }
    if (inCooldown(i.code, now)) {
      try { window.__v433Suppressed = (window.__v433Suppressed || 0) + 1; } catch (eS2) { }
      return { shown: false, reason: 'cooldown', code: i.code, transition: i.transition, remainingMs: Math.max(0, COOLDOWN_MS - (now - ((getLast() || {}).ts || 0))) };
    }
    lsJsonSet(LS_LAST, { code: i.code, cc: i.cc, ts: now, transition: i.transition });
    openSheet(i);
    try { window.__v433LastShown = { code: i.code, cc: i.cc, at: now, transition: i.transition, reason: dec.reason, action: i.action, fromNotification: i.fromNotification }; } catch (eL) { }
    return { shown: true, code: i.code, cc: i.cc, transition: i.transition, reason: dec.reason, airport: i.airport ? i.airport.code : '', apps: getCountryApps(i.cc).map(function (x) { return x.name; }) };
  }
  function onAirportEnter(info) {
    var o = {};
    if (info && typeof info === 'object') { for (var k in info) { if (Object.prototype.hasOwnProperty.call(info, k)) o[k] = info[k]; } }
    o.transition = 'ENTER';
    return onAirportExit(o);
  }
  function simulateEvent(codeOrInfo, transition) {
    if (codeOrInfo && typeof codeOrInfo === 'object') {
      var c = {};
      for (var k in codeOrInfo) { if (Object.prototype.hasOwnProperty.call(codeOrInfo, k)) c[k] = codeOrInfo[k]; }
      c.transition = transition || c.transition || 'EXIT';
      return onAirportExit(c);
    }
    var a = byCode(codeOrInfo);
    if (!a) return { shown: false, reason: 'unknown_airport', code: String(codeOrInfo || '').toUpperCase() };
    return onAirportExit({ airportCode: a.code, airportName: nameOfAirport(a), country: a.cc, lat: a.lat, lng: a.lng, transition: transition || 'EXIT' });
  }
  function simulateExit(codeOrInfo) { return simulateEvent(codeOrInfo, 'EXIT'); }
  function simulateEnter(codeOrInfo) { return simulateEvent(codeOrInfo, 'ENTER'); }

  /* =====================================================================
     ⚙️ 설정 칸 — 공항 도착 택시 도우미 ON/OFF + v437 항공권 기준 공항 알림
     ===================================================================== */
  function ensureSettingsBox() {
    try {
      ensureCss();
      var sm = el('setModal'); if (!sm) return false;
      var card = sm.querySelector ? sm.querySelector('.procard') : null; if (!card) return false;
      var box = el('v433AirportBox');
      if (!box) {
        box = document.createElement('div');
        box.id = 'v433AirportBox'; box.setAttribute('data-v433-airport', 'box');
        var dl = '';
        for (var i = 0; i < AIRPORTS.length; i++) { dl += '<option value="' + AIRPORTS[i].code + '">' + esc(nameOfAirport(AIRPORTS[i])) + '</option>'; }
        var hopt = '';
        for (var j = 0; j < HOME_OPTS.length; j++) { hopt += '<option value="' + HOME_OPTS[j][0] + '">' + esc(tr(HOME_OPTS[j][1])) + '</option>'; }
        box.innerHTML = '<div class="v433AbTop"><span class="v433AbHead" id="v433AbHead"></span>' +
          '<button type="button" class="v433AbSw" id="v433AbSw" role="switch" aria-checked="false"></button></div>' +
          '<p class="v433AbDesc" id="v433AbDesc"></p><p class="v433AbNote" id="v433AbNote"></p>' +
          '<div class="v433AbSec" id="v433AbTicketSec">' +
            '<div class="v433AbSecHead" id="v433AbTicketHead"></div>' +
            '<p class="v433AbNote" id="v433AbTicketDesc"></p>' +
            '<div id="v433AbTickets" data-v433-tickets="1"></div>' +
            '<div class="v433AbAddRow">' +
              '<input type="text" id="v433AbDep" maxlength="3" list="v433AbAirList" autocomplete="off" spellcheck="false">' +
              '<input type="text" id="v433AbArr" maxlength="3" list="v433AbAirList" autocomplete="off" spellcheck="false">' +
              '<datalist id="v433AbAirList">' + dl + '</datalist>' +
              '<input type="datetime-local" id="v433AbArrTime">' +
              '<button type="button" class="v433AbAddBtn" id="v433AbAddBtn"></button>' +
            '</div>' +
            '<div class="v433AbHomeRow"><label class="v433AbHomeLbl" id="v433AbHomeLbl" for="v433AbHome"></label>' +
              '<select class="v433AbHome" id="v433AbHome">' + hopt + '</select></div>' +
            '<p class="v433AbNote" id="v433AbHomeNote"></p>' +
          '</div>';
        var before = el('v360AlertBox') || el('v358WxBox') || el('v355SosBox') || el('v353PlanRow');
        if (before && before.parentNode === card) card.insertBefore(box, before);
        else card.appendChild(box);
        var sw = el('v433AbSw');
        if (sw) sw.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } setEnabled(!isEnabled()); });
        var tks = el('v433AbTickets');
        if (tks) tks.addEventListener('click', function (ev) {
          var n = ev && ev.target, d = 0, id = '';
          while (n && d < 6) { try { if (n.getAttribute) { id = String(n.getAttribute('data-v433-del') || ''); if (id) break; } } catch (e1) { } n = n.parentNode; d++; }
          if (id) { if (removeTicket(id)) toast(tr('ticketDeleted')); paintSettings(); }
        });
        var ab = el('v433AbAddBtn'); if (ab) ab.addEventListener('click', onAddTicketClick);
        var hs = el('v433AbHome');
        if (hs) hs.addEventListener('change', function () { setHomeCountry(hs.value); });
        var depI = el('v433AbDep'), arrI = el('v433AbArr');
        function up(ev) { try { ev.target.value = String(ev.target.value || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 3); } catch (e2) { } }
        if (depI) depI.addEventListener('input', up);
        if (arrI) arrI.addEventListener('input', up);
      }
      paintSettings();
      return true;
    } catch (e) { return false; }
  }
  function renderTicketList() {
    var box = el('v433AbTickets'); if (!box) return;
    var list = loadTicketsRaw();
    if (!list.length) {
      box.innerHTML = '<p class="v433AbNote" id="v433AbTicketEmpty" data-v433-empty="1">' + esc(tr('ticketNone')) + '</p>';
      return;
    }
    var html = '';
    for (var i = 0; i < list.length; i++) {
      var t = list[i];
      html += '<div class="v433AbTk" data-v433-tk="' + esc(t.id) + '" data-v433-dep="' + esc(t.dep) + '" data-v433-arr="' + esc(t.arr) + '">' +
        '<span class="v433AbTkTx"><b>' + esc(t.dep) + ' → ' + esc(t.arr) + '</b><span>' + esc(tr('ticketArrTime')) + ' ' + esc(fmtTime(t.arrTime)) + '</span></span>' +
        '<button type="button" class="v433AbTkDel" data-v433-del="' + esc(t.id) + '" aria-label="' + esc(tr('ticketDelete')) + '">' + esc(tr('ticketDelete')) + '</button></div>';
    }
    box.innerHTML = html;
  }
  function paintSettings() {
    try {
      var box = el('v433AirportBox'); if (!box) return false;
      var on = isEnabled();
      var h = el('v433AbHead'); if (h) h.textContent = tr('setTitle');
      var d = el('v433AbDesc'); if (d) d.textContent = tr('setDesc');
      var nt = el('v433AbNote'); if (nt) nt.textContent = tr('setNote');
      var sw = el('v433AbSw');
      if (sw) {
        sw.setAttribute('aria-checked', on ? 'true' : 'false');
        sw.setAttribute('aria-label', tr('setAria'));
        sw.title = tr('setAria');
        sw.textContent = tr(on ? 'setOn' : 'setOff');
      }
      var th = el('v433AbTicketHead'); if (th) th.textContent = tr('ticketHead');
      var td = el('v433AbTicketDesc'); if (td) td.textContent = tr('ticketDesc');
      var ab = el('v433AbAddBtn'); if (ab) ab.textContent = tr('ticketAdd') + ' · ' + tr('ticketSave');
      var depI = el('v433AbDep'); if (depI) depI.setAttribute('placeholder', tr('depPh'));
      var arrI = el('v433AbArr'); if (arrI) arrI.setAttribute('placeholder', tr('arrPh'));
      var hl = el('v433AbHomeLbl'); if (hl) hl.textContent = tr('homeCountry');
      var hn = el('v433AbHomeNote'); if (hn) hn.textContent = tr('homeNote');
      var hs = el('v433AbHome');
      if (hs) {
        var cur = getHomeCountry(), found = false;
        for (var i = 0; i < hs.options.length; i++) {
          var v = String(hs.options[i].value);
          var key = '';
          for (var j = 0; j < HOME_OPTS.length; j++) { if (HOME_OPTS[j][0] === v) key = HOME_OPTS[j][1]; }
          if (key) hs.options[i].textContent = tr(key);
          if (v === cur) found = true;
        }
        if (!found) cur = 'OTHER';
        hs.value = cur;
      }
      renderTicketList();
      return true;
    } catch (e) { return false; }
  }
  function onAddTicketClick() {
    var depEl = el('v433AbDep'), arrEl = el('v433AbArr'), tmEl = el('v433AbArrTime');
    var dep = String(depEl && depEl.value || '').trim().toUpperCase();
    var arr = String(arrEl && arrEl.value || '').trim().toUpperCase();
    var tv = String(tmEl && tmEl.value || '').trim();
    var ms = 0;
    try { ms = tv ? (new Date(tv)).getTime() : 0; } catch (e0) { ms = 0; }
    if (!CODE3.test(dep) || !CODE3.test(arr) || dep === arr || !isFinite(ms) || ms <= 0) {
      toast(tr('ticketInvalid'));
      return { ok: false, reason: 'invalid' };
    }
    if (ms < nowMs()) {
      toast(tr('ticketPast'));
      return { ok: false, reason: 'past' };
    }
    var r = addTicket({ dep: dep, arr: arr, arrTime: ms, src: 'manual' });
    if (r && r.ok) {
      toast(tr('ticketAdded'));
      if (depEl) depEl.value = '';
      if (arrEl) arrEl.value = '';
      if (tmEl) tmEl.value = '';
      paintSettings();
    }
    return r;
  }

  /* =====================================================================
     168번 — 도크 접기 상태에서 홈 5칸 바로 가기 바 보장 (CSS + 안전 보정)
     ===================================================================== */
  function syncDock168() {
    try {
      var root = document.documentElement, body = document.body;
      var bar = el('bottomToolsBar'); if (!bar) return false;
      var min = false;
      try { min = root.classList.contains('v408DockMin') || (body && body.classList.contains('v274barhidden')); } catch (e0) { }
      var root2 = root;
      try { if (root2.classList.contains('v433DockSafe') !== !!min) root2.classList.toggle('v433DockSafe', !!min); } catch (eT) { }
      if (min) {
        if (bar.hidden) bar.hidden = false;
        if (bar.style) {
          if (bar.style.display === 'none') bar.style.display = '';
          if (bar.style.opacity === '0') bar.style.opacity = '';
          if (bar.style.pointerEvents === 'none') bar.style.pointerEvents = '';
          if (bar.style.visibility === 'hidden') bar.style.visibility = '';
          /* 접힌 도크 높이를 실측해 5칸 바를 바로 위에 딱 붙인다 */
          var dock = el('v402Dock');
          if (dock && !dock.hidden) {
            var dh = Math.round(dock.getBoundingClientRect().height);
            if (dh > 0) { var want = dh + 'px'; if (bar.style.bottom !== want) bar.style.bottom = want; bar.__v433DockBottom = true; }
          }
        }
      } else if (bar.style && bar.__v433DockBottom) {
        bar.style.bottom = ''; bar.__v433DockBottom = false;
      }
      return true;
    } catch (e) { return false; }
  }
  var dockObs = null;
  function watchDock168() {
    try {
      syncDock168();
      if (dockObs || typeof MutationObserver === 'undefined') return;
      dockObs = new MutationObserver(function () { try { syncDock168(); } catch (e0) { } });
      if (document.documentElement) dockObs.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
      if (document.body) dockObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });
    } catch (e) { }
  }

  /* =====================================================================
     초기화 · 이벤트
     ===================================================================== */
  function init() {
    try { ensureCss(); } catch (e0) { }
    try { ensureDom(); } catch (e1) { }
    try { ensureSettingsBox(); } catch (e2) { }
    try { watchDock168(); } catch (e3) { }
    try { getTickets(); } catch (eT0) { }
    try { syncTicketsNative(); } catch (eT1) { }
    try {
      document.addEventListener('keydown', function (ev) {
        if (!ev || !(ev.key === 'Escape' || ev.keyCode === 27)) return;
        if (isSheetOpen()) { closeSheet(); }
      });
    } catch (e4) { }
    try {
      document.addEventListener('click', function (ev) {
        try {
          var sm = el('setModal');
          if (sm && !sm.hidden) setTimeout(function () { try { if (!el('v433AirportBox')) ensureSettingsBox(); else paintSettings(); } catch (eA) { } }, 40);
        } catch (eC) { }
      }, true);
    } catch (e5) { }
    try {
      document.addEventListener('change', function (ev) {
        try {
          if (ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(function () { try { ensureSettingsBox(); if (isSheetOpen()) paintSheet(currentInfo); } catch (eD) { } }, 420);
        } catch (eE) { }
      }, true);
    } catch (e6) { }
  }

  /* 전역 브리지 — Android GeofencingClient / BroadcastReceiver 가 WebView 에서 바로 호출 */
  window.jbAirportTaxi = {
    version: VERSION,
    rev: REV,
    onAirportExit: onAirportExit,
    onAirportEnter: onAirportEnter,
    simulateExit: simulateExit,
    simulateEnter: simulateEnter,
    isEnabled: isEnabled,
    setEnabled: setEnabled,
    getAirports: getAirports,
    getCountryApps: getCountryApps,
    getHotel: getHotel,
    resetCooldown: resetCooldown,
    setCooldownMs: function (ms) { if (typeof ms === 'number' && ms >= 0) COOLDOWN_MS = ms; return COOLDOWN_MS; },
    getCooldownMs: function () { return COOLDOWN_MS; },
    close: closeSheet,
    isOpen: isSheetOpen,
    speak: speakPrompt,
    /* v437 — 항공권 기준 공항 필터 */
    shouldTriggerAirport: shouldTriggerAirport,
    explainAirportTrigger: explainAirportTrigger,
    getTickets: getTickets,
    addTicket: addTicket,
    removeTicket: removeTicket,
    clearTickets: clearTickets,
    getHomeCountry: getHomeCountry,
    setHomeCountry: setHomeCountry,
    syncTicketsNative: syncTicketsNative,
    constants: function () { return { arriveBeforeMs: ARRIVE_BEFORE_MS, arriveAfterMs: ARRIVE_AFTER_MS, departBeforeMs: DEPART_BEFORE_MS, ticketTtlAfterMs: TICKET_TTL_AFTER_MS, homeAirports: HOME_AIRPORTS }; },
    openService: onService,
    _state: function () { return { enabled: isEnabled(), open: isSheetOpen(), last: getLast(), cooldownMs: COOLDOWN_MS, code: sheet.code, cc: sheet.cc, tickets: loadTicketsRaw(), home: getHomeCountry(), dockSafe: (function () { try { return document.documentElement.classList.contains('v433DockSafe'); } catch (e) { return false; } })() }; },
    refresh: function () { ensureCss(); ensureDom(); ensureSettingsBox(); syncDock168(); syncTicketsNative(); return true; }
  };
  window.jb433AirportTaxi = window.jbAirportTaxi;

  if (document.readyState === 'loading') { try { document.addEventListener('DOMContentLoaded', init); } catch (eR) { } }
  else { init(); }
  try { setTimeout(function () { try { ensureSettingsBox(); syncDock168(); } catch (eS0) { } }, 600); } catch (eS1) { }
})();
