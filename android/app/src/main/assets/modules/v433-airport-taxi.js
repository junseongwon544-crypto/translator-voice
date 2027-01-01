/* =====================================================================
   v433 June bee (wip-v433-airport-taxi) — 170번 · 168번
   ---------------------------------------------------------------------
   170번 공항 구역 이탈 감지 → 여행자 AI 비서 자동 실행("택시 호출할까요?")
     · 배터리 절약: 계속 GPS 를 읽지 않고, Android GeofencingClient EXIT 이벤트가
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
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_ON = 'jb433_airport_taxi_on_v1';
  var LS_LAST = 'jb433_airport_taxi_last_v1';
  var COOLDOWN_MS = 30 * 60 * 1000;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var raw = localStorage.getItem(k); if (!raw) return d; var o = JSON.parse(raw); return o == null ? d : o; } catch (e) { return d; } }
  function lsJsonSet(k, o) { try { localStorage.setItem(k, JSON.stringify(o == null ? {} : o)); return true; } catch (e) { return false; } }
  function nowMs() { try { return Date.now(); } catch (e) { return (new Date()).getTime(); } }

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
    greet: { ko: '공항 나오셨네요!', en: 'You’re out of the airport!', ja: '空港を出ましたね！', zh: '您已走出机场！', th: 'ออกจากสนามบินแล้วนะ!', vi: 'Bạn đã ra khỏi sân bay!', es: '¡Ya saliste del aeropuerto!' },
    ask: { ko: '숙소까지 택시 불러 드릴까요?', en: 'Shall I call a taxi to your hotel?', ja: 'ホテルまでタクシーを呼びましょうか？', zh: '要帮您叫车去酒店吗？', th: 'ให้เรียกแท็กซี่ไปโรงแรมไหม?', vi: 'Gọi taxi đến khách sạn nhé?', es: '¿Te pido un taxi hasta el hotel?' },
    sub: { ko: '공항 이탈 감지 · {a}', en: 'Airport exit detected · {a}', ja: '空港の退出を検知 · {a}', zh: '检测到已离开机场 · {a}', th: 'ตรวจพบว่าออกจากสนามบิน · {a}', vi: 'Đã phát hiện rời sân bay · {a}', es: 'Salida del aeropuerto detectada · {a}' },
    hotelHead: { ko: '저장된 숙소', en: 'Saved hotel', ja: '保存された宿泊先', zh: '已保存的酒店', th: 'โรงแรมที่บันทึกไว้', vi: 'Khách sạn đã lưu', es: 'Hotel guardado' },
    copyAddr: { ko: '주소 복사', en: 'Copy address', ja: '住所をコピー', zh: '复制地址', th: 'คัดลอกที่อยู่', vi: 'Sao chép địa chỉ', es: 'Copiar dirección' },
    openMap: { ko: '지도 열기', en: 'Open map', ja: '地図を開く', zh: '打开地图', th: 'เปิดแผนที่', vi: 'Mở bản đồ', es: 'Abrir mapa' },
    copied: { ko: '숙소 주소를 복사했어요', en: 'Hotel address copied', ja: '宿泊先の住所をコピーしました', zh: '已复制酒店地址', th: 'คัดลอกที่อยู่โรงแรมแล้ว', vi: 'Đã sao chép địa chỉ khách sạn', es: 'Dirección del hotel copiada' },
    noHotel: { ko: '저장된 숙소가 없어요 · 여행 비서에서 숙소를 추가하면 바로 연결돼요', en: 'No saved hotel · Add a hotel in the Travel Assistant to link it here', ja: '保存された宿泊先がありません · 旅行アシスタントで宿泊先を追加するとすぐにつながります', zh: '没有保存的酒店 · 在旅行助手中添加酒店后即可直接关联', th: 'ยังไม่มีโรงแรมที่บันทึกไว้ · เพิ่มโรงแรมในผู้ช่วยเดินทางแล้วจะเชื่อมต่อทันที', vi: 'Chưa có khách sạn đã lưu · Thêm khách sạn trong Trợ lý du lịch để liên kết ngay', es: 'No hay hotel guardado · Añade un hotel en el Asistente de viaje para conectarlo' },
    appsHead: { ko: '현지 택시 앱', en: 'Local taxi apps', ja: '現地のタクシーアプリ', zh: '当地打车应用', th: 'แอปแท็กซี่ในพื้นที่', vi: 'Ứng dụng taxi địa phương', es: 'Apps de taxi locales' },
    appAria: { ko: '{a} 앱으로 택시 부르기', en: 'Call a taxi with {a}', ja: '{a} アプリでタクシーを呼ぶ', zh: '用 {a} 叫车', th: 'เรียกแท็กซี่ด้วย {a}', vi: 'Gọi taxi bằng {a}', es: 'Pedir un taxi con {a}' },
    top1: { ko: '현지 1순위', en: 'Top local pick', ja: '現地定番', zh: '当地首选', th: 'อันดับ 1 ในพื้นที่', vi: 'Lựa chọn số 1', es: 'Opción local n.º 1' },
    more: { ko: '택시 메뉴 전체 보기', en: 'See all taxi options', ja: 'タクシーメニューをすべて見る', zh: '查看全部打车选项', th: 'ดูตัวเลือกแท็กซี่ทั้งหมด', vi: 'Xem tất cả lựa chọn taxi', es: 'Ver todas las opciones de taxi' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar' },
    speakAria: { ko: '안내 읽어 주기', en: 'Read the prompt aloud', ja: '案内を読み上げる', zh: '朗读提示', th: 'อ่านข้อความให้ฟัง', vi: 'Đọc to lời nhắc', es: 'Leer el aviso en voz alta' },
    speakText: { ko: '{g} {q}', en: '{g} {q}', ja: '{g} {q}', zh: '{g} {q}', th: '{g} {q}', vi: '{g} {q}', es: '{g} {q}' },
    /* 설정 토글 */
    setTitle: { ko: '공항 도착 택시 도우미', en: 'Airport arrival taxi helper', ja: '空港到着タクシーアシスト', zh: '机场到达打车助手', th: 'ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน', vi: 'Trợ lý taxi khi đến sân bay', es: 'Asistente de taxi al llegar al aeropuerto' },
    setDesc: { ko: '공항을 빠져나오면 저장된 숙소까지 부를 현지 택시 앱을 1탭으로 띄워요 · 위치를 계속 켜 두지 않아 배터리를 아껴요', en: 'When you leave an airport, it shows the local taxi app to your saved hotel in one tap · It does not keep GPS running, so it saves battery', ja: '空港を出ると、保存された宿泊先までの現地タクシーアプリをワンタップで表示します · 位置情報を常時使わないので電池にやさしいです', zh: '走出机场后，一键弹出前往已保存酒店的当地打车应用 · 不会持续开启定位，更省电', th: 'เมื่อออกจากสนามบิน จะแสดงแอปแท็กซี่ในพื้นที่ไปยังโรงแรมที่บันทึกไว้ในแตะเดียว · ไม่เปิด GPS ตลอดเวลาจึงประหยัดแบตเตอรี่', vi: 'Khi rời sân bay, ứng dụng sẽ hiện ứng dụng taxi địa phương tới khách sạn đã lưu chỉ với một lần chạm · Không bật GPS liên tục nên tiết kiệm pin', es: 'Al salir de un aeropuerto muestra la app de taxi local hasta tu hotel guardado con un toque · No mantiene el GPS encendido, así ahorra batería' },
    setOn: { ko: '켜짐', en: 'On', ja: 'オン', zh: '已开启', th: 'เปิด', vi: 'Bật', es: 'Activado' },
    setOff: { ko: '꺼짐', en: 'Off', ja: 'オフ', zh: '已关闭', th: 'ปิด', vi: 'Tắt', es: 'Desactivado' },
    setAria: { ko: '공항 도착 택시 도우미 켜기 끄기', en: 'Turn Airport arrival taxi helper on or off', ja: '空港到着タクシーアシストのオン・オフ', zh: '开启或关闭机场到达打车助手', th: 'เปิดหรือปิดตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน', vi: 'Bật hoặc tắt trợ lý taxi khi đến sân bay', es: 'Activar o desactivar el asistente de taxi al llegar al aeropuerto' },
    setNote: { ko: '같은 공항에서는 30분에 한 번만 알려요', en: 'Shown once per airport every 30 minutes', ja: '同じ空港では30分に一度だけ表示します', zh: '同一机场每 30 分钟只提示一次', th: 'แสดงครั้งเดียวต่อสนามบินทุก 30 นาที', vi: 'Chỉ hiện một lần cho mỗi sân bay mỗi 30 phút', es: 'Se muestra una vez por aeropuerto cada 30 minutos' },
    setSaved: { ko: '공항 도착 택시 도우미 설정을 저장했어요', en: 'Airport taxi helper setting saved', ja: '空港到着タクシーアシストの設定を保存しました', zh: '已保存机场到达打车助手设置', th: 'บันทึกการตั้งค่าตัวช่วยแท็กซี่แล้ว', vi: 'Đã lưu cài đặt trợ lý taxi sân bay', es: 'Ajuste del asistente de taxi guardado' },
    /* 나라 이름 */
    ccKR: { ko: '대한민국', en: 'South Korea', ja: '韓国', zh: '韩国', th: 'เกาหลีใต้', vi: 'Hàn Quốc', es: 'Corea del Sur' },
    ccTH: { ko: '태국', en: 'Thailand', ja: 'タイ', zh: '泰国', th: 'ไทย', vi: 'Thái Lan', es: 'Tailandia' },
    ccJP: { ko: '일본', en: 'Japan', ja: '日本', zh: '日本', th: 'ญี่ปุ่น', vi: 'Nhật Bản', es: 'Japón' },
    ccVN: { ko: '베트남', en: 'Vietnam', ja: 'ベトナム', zh: '越南', th: 'เวียดนาม', vi: 'Việt Nam', es: 'Vietnam' },
    ccCN: { ko: '중국', en: 'China', ja: '中国', zh: '中国', th: 'จีน', vi: 'Trung Quốc', es: 'China' },
    ccHK: { ko: '홍콩', en: 'Hong Kong', ja: '香港', zh: '香港', th: 'ฮ่องกง', vi: 'Hồng Kông', es: 'Hong Kong' }
  };
  function tr(k, vars) {
    var row = T[k]; var s = row ? (row[lang433()] || row.ko || '') : String(k || '');
    if (vars) { for (var key in vars) { if (Object.prototype.hasOwnProperty.call(vars, key)) s = s.split('{' + key + '}').join(String(vars[key] == null ? '' : vars[key])); } }
    return s;
  }
  var CC_KEY = { KR: 'ccKR', TH: 'ccTH', JP: 'ccJP', VN: 'ccVN', CN: 'ccCN', HK: 'ccHK' };

  /* =====================================================================
     공항 17곳 (위도·경도는 WGS84) · 나라별 현지 택시 앱
     ===================================================================== */
  var AIRPORTS = [
    { code: 'ICN', cc: 'KR', lat: 37.4602, lng: 126.4407, n: { ko: '인천국제공항', en: 'Incheon Intl Airport', ja: '仁川国際空港', zh: '仁川国际机场', th: 'สนามบินอินชอน', vi: 'Sân bay Quốc tế Incheon', es: 'Aeropuerto Int. de Incheon' } },
    { code: 'GMP', cc: 'KR', lat: 37.5583, lng: 126.7906, n: { ko: '김포국제공항', en: 'Gimpo Intl Airport', ja: '金浦国際空港', zh: '金浦国际机场', th: 'สนามบินกิมโป', vi: 'Sân bay Quốc tế Gimpo', es: 'Aeropuerto Int. de Gimpo' } },
    { code: 'PUS', cc: 'KR', lat: 35.1796, lng: 128.9382, n: { ko: '김해국제공항', en: 'Gimhae Intl Airport', ja: '金海国際空港', zh: '金海国际机场', th: 'สนามบินกิมแฮ', vi: 'Sân bay Quốc tế Gimhae', es: 'Aeropuerto Int. de Gimhae' } },
    { code: 'CJU', cc: 'KR', lat: 33.5113, lng: 126.4930, n: { ko: '제주국제공항', en: 'Jeju Intl Airport', ja: '済州国際空港', zh: '济州国际机场', th: 'สนามบินเชจู', vi: 'Sân bay Quốc tế Jeju', es: 'Aeropuerto Int. de Jeju' } },
    { code: 'BKK', cc: 'TH', lat: 13.6900, lng: 100.7501, n: { ko: '수완나품 국제공항', en: 'Suvarnabhumi Airport', ja: 'スワンナプーム国際空港', zh: '素万那普国际机场', th: 'ท่าอากาศยานสุวรรณภูมิ', vi: 'Sân bay Suvarnabhumi', es: 'Aeropuerto Suvarnabhumi' } },
    { code: 'DMK', cc: 'TH', lat: 13.9126, lng: 100.6068, n: { ko: '돈므앙 국제공항', en: 'Don Mueang Intl Airport', ja: 'ドンムアン国際空港', zh: '廊曼国际机场', th: 'ท่าอากาศยานดอนเมือง', vi: 'Sân bay Don Mueang', es: 'Aeropuerto Don Mueang' } },
    { code: 'HKT', cc: 'TH', lat: 8.1132, lng: 98.3169, n: { ko: '푸켓 국제공항', en: 'Phuket Intl Airport', ja: 'プーケット国際空港', zh: '普吉国际机场', th: 'ท่าอากาศยานภูเก็ต', vi: 'Sân bay Phuket', es: 'Aeropuerto de Phuket' } },
    { code: 'CNX', cc: 'TH', lat: 18.7712, lng: 98.9626, n: { ko: '치앙마이 국제공항', en: 'Chiang Mai Intl Airport', ja: 'チェンマイ国際空港', zh: '清迈国际机场', th: 'ท่าอากาศยานเชียงใหม่', vi: 'Sân bay Chiang Mai', es: 'Aeropuerto de Chiang Mai' } },
    { code: 'NRT', cc: 'JP', lat: 35.7720, lng: 140.3929, n: { ko: '나리타 국제공항', en: 'Narita Intl Airport', ja: '成田国際空港', zh: '成田国际机场', th: 'ท่าอากาศยานนาริตะ', vi: 'Sân bay Narita', es: 'Aeropuerto de Narita' } },
    { code: 'HND', cc: 'JP', lat: 35.5494, lng: 139.7798, n: { ko: '하네다 공항', en: 'Haneda Airport', ja: '羽田空港', zh: '羽田机场', th: 'ท่าอากาศยานฮาเนดะ', vi: 'Sân bay Haneda', es: 'Aeropuerto de Haneda' } },
    { code: 'KIX', cc: 'JP', lat: 34.4347, lng: 135.2441, n: { ko: '간사이 국제공항', en: 'Kansai Intl Airport', ja: '関西国際空港', zh: '关西国际机场', th: 'ท่าอากาศยานคันไซ', vi: 'Sân bay Kansai', es: 'Aeropuerto de Kansai' } },
    { code: 'SGN', cc: 'VN', lat: 10.8188, lng: 106.6520, n: { ko: '떤선녓 국제공항', en: 'Tan Son Nhat Intl Airport', ja: 'タンソンニャット国際空港', zh: '新山一国际机场', th: 'ท่าอากาศยานเตินเซินเญิ้ต', vi: 'Sân bay Tân Sơn Nhất', es: 'Aeropuerto Tan Son Nhat' } },
    { code: 'HAN', cc: 'VN', lat: 21.2212, lng: 105.8072, n: { ko: '노이바이 국제공항', en: 'Noi Bai Intl Airport', ja: 'ノイバイ国際空港', zh: '内排国际机场', th: 'ท่าอากาศยานโน่ยบ่าย', vi: 'Sân bay Nội Bài', es: 'Aeropuerto Noi Bai' } },
    { code: 'DAD', cc: 'VN', lat: 16.0439, lng: 108.1994, n: { ko: '다낭 국제공항', en: 'Da Nang Intl Airport', ja: 'ダナン国際空港', zh: '岘港国际机场', th: 'ท่าอากาศยานดานัง', vi: 'Sân bay Đà Nẵng', es: 'Aeropuerto de Da Nang' } },
    { code: 'PVG', cc: 'CN', lat: 31.1443, lng: 121.8083, n: { ko: '푸둥 국제공항', en: 'Pudong Intl Airport', ja: '浦東国際空港', zh: '浦东国际机场', th: 'ท่าอากาศยานผู่ตง', vi: 'Sân bay Phố Đông', es: 'Aeropuerto de Pudong' } },
    { code: 'SZX', cc: 'CN', lat: 22.6393, lng: 113.8107, n: { ko: '선전 바오안 국제공항', en: 'Shenzhen Bao’an Intl Airport', ja: '深圳宝安国際空港', zh: '深圳宝安国际机场', th: 'ท่าอากาศยานเซินเจิ้นเป่าอัน', vi: 'Sân bay Bảo An Thâm Quyến', es: 'Aeropuerto Bao’an de Shenzhen' } },
    { code: 'HKG', cc: 'HK', lat: 22.3080, lng: 113.9185, n: { ko: '홍콩 국제공항', en: 'Hong Kong Intl Airport', ja: '香港国際空港', zh: '香港国际机场', th: 'ท่าอากาศยานนานาชาติฮ่องกง', vi: 'Sân bay Quốc tế Hồng Kông', es: 'Aeropuerto Int. de Hong Kong' } }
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
      { name: '고덕지도', pkg: 'com.autonavi.minimap', web: 'https://www.amap.com', top: 1, n: { ko: '고덕지도', en: 'Amap', ja: '高徳地図', zh: '高德地图', th: 'Amap', vi: 'Amap', es: 'Amap' } },
      { name: 'DiDi', pkg: 'com.sdu.didi.psnger', web: 'https://web.didiglobal.com', n: { ko: '디디', en: 'DiDi', ja: 'DiDi', zh: '滴滴出行', th: 'DiDi', vi: 'DiDi', es: 'DiDi' } }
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
      out.push({ code: a.code, country: a.cc, lat: a.lat, lng: a.lng, name: nameOfAirport(a) });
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
    return { code: String(o.code || ''), ts: Number(o.ts) || 0 };
  }
  function resetCooldown() { try { localStorage.removeItem(LS_LAST); } catch (e) { } return true; }
  function inCooldown(code, now) {
    var last = getLast();
    if (!last) return false;
    if (last.code && code && last.code !== code) return false;
    return (now - last.ts) < COOLDOWN_MS && (now - last.ts) >= 0;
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
    /* ⚙️ 설정 — 공항 도착 택시 도우미 토글 */
    s += '#v433AirportBox{margin:2px 0 10px;padding:11px 12px;border-radius:15px;border:1.5px solid var(--line,#E2E8F0);background:var(--card,#fff);box-sizing:border-box}' +
         'html[data-theme="dark"] #v433AirportBox{background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.14)}' +
         '#v433AirportBox .v433AbTop{display:flex;align-items:center;gap:8px}' +
         '#v433AirportBox .v433AbHead{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
         '#v433AirportBox .v433AbSw{flex:0 0 auto;min-width:56px;min-height:30px;border-radius:999px;border:1.5px solid #CBD5E1;background:#EEF2F6;color:#475569;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;padding:0 12px}' +
         '#v433AirportBox .v433AbSw[aria-checked="true"]{background:#F5B301;border-color:#B28A12;color:#2B1D00}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbSw{background:#232D3E;border-color:#3B4A63;color:#CBD5E1}' +
         'html[data-theme="dark"] #v433AirportBox .v433AbSw[aria-checked="true"]{background:#F5B301;border-color:#B28A12;color:#2B1D00}' +
         '#v433AirportBox .v433AbDesc{margin:6px 1px 0;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
         '#v433AirportBox .v433AbNote{margin:4px 1px 0;font-size:10.5px;font-weight:800;line-height:1.4;color:var(--sub,#64748b)}';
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
        '<div class="v433AtHeadTx" id="v433AtAppsHead"></div>' +
        '<div id="v433AtApps"></div>' +
        '<div class="v433AtFoot"><button type="button" class="v433AtMore" id="v433AtMore"></button><button type="button" class="v433AtClose" id="v433AtClose"></button></div>' +
      '</div>';
      (document.body || document.documentElement).appendChild(w);
      w.addEventListener('click', function (ev) { if (ev && ev.target === w) closeSheet(); });
      var x = el('v433AtX'); if (x) x.addEventListener('click', closeSheet);
      var cl = el('v433AtClose'); if (cl) cl.addEventListener('click', closeSheet);
      var sp = el('v433AtSpeak'); if (sp) sp.addEventListener('click', function () { speakPrompt(); });
      var mo = el('v433AtMore'); if (mo) mo.addEventListener('click', onMoreTaxi);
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
    var ttl = el('v433AtTitle'), sub = el('v433AtSub'), msg = el('v433AtMsg');
    var greet = tr('greet'), ask = tr('ask');
    if (ttl) ttl.textContent = greet;
    if (sub) sub.textContent = tr('sub', { a: (a ? nameOfAirport(a) : '') + (info.cc ? ' · ' + ccName(info.cc) : '') });
    if (msg) msg.textContent = ask;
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
    /* 택시 앱 목록 */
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
     동작 — 복사 · 지도 · 앱 열기 · 전체 택시 메뉴 · 읽어 주기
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
      var text = tr('greet') + ' ' + tr('ask');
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
     공항 이탈 핸들러 — Android GeofencingClient EXIT → WebView 브리지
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
    return { code: a ? a.code : (code || 'UNKNOWN'), airport: a, cc: cc || (a ? a.cc : 'GLOBAL'), name: o.airportName || (a ? nameOfAirport(a) : '') };
  }
  function onAirportExit(info) {
    var i = normalizeInfo(info);
    var now = nowMs();
    if (!isEnabled()) return { shown: false, reason: 'off', code: i.code };
    if (!i.airport) {
      /* 내장 목록에 없는 공항 — 좌표가 20km 안이거나 이름·나라가 있으면 그래도 안내 */
      if (!i.cc && !i.name) return { shown: false, reason: 'unknown_airport', code: i.code };
      if (!i.cc) i.cc = 'GLOBAL';
    }
    if (inCooldown(i.code, now)) {
      try { window.__v433Suppressed = (window.__v433Suppressed || 0) + 1; } catch (eS) { }
      return { shown: false, reason: 'cooldown', code: i.code, remainingMs: Math.max(0, COOLDOWN_MS - (now - ((getLast() || {}).ts || 0))) };
    }
    lsJsonSet(LS_LAST, { code: i.code, cc: i.cc, ts: now });
    openSheet(i);
    try { window.__v433LastShown = { code: i.code, cc: i.cc, at: now }; } catch (eL) { }
    return { shown: true, code: i.code, cc: i.cc, airport: i.airport ? i.airport.code : '', apps: getCountryApps(i.cc).map(function (x) { return x.name; }) };
  }
  function simulateExit(codeOrInfo) {
    if (codeOrInfo && typeof codeOrInfo === 'object') return onAirportExit(codeOrInfo);
    var a = byCode(codeOrInfo);
    if (!a) return { shown: false, reason: 'unknown_airport', code: String(codeOrInfo || '').toUpperCase() };
    return onAirportExit({ airportCode: a.code, airportName: nameOfAirport(a), country: a.cc, lat: a.lat, lng: a.lng });
  }

  /* =====================================================================
     ⚙️ 설정 칸 — 공항 도착 택시 도우미 ON/OFF (기존 설정 레이아웃 안에 끼워 넣기)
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
        box.innerHTML = '<div class="v433AbTop"><span class="v433AbHead" id="v433AbHead"></span>' +
          '<button type="button" class="v433AbSw" id="v433AbSw" role="switch" aria-checked="false"></button></div>' +
          '<p class="v433AbDesc" id="v433AbDesc"></p><p class="v433AbNote" id="v433AbNote"></p>';
        var before = el('v360AlertBox') || el('v358WxBox') || el('v355SosBox') || el('v353PlanRow');
        if (before && before.parentNode === card) card.insertBefore(box, before);
        else card.appendChild(box);
        var sw = el('v433AbSw');
        if (sw) sw.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } setEnabled(!isEnabled()); });
      }
      paintSettings();
      return true;
    } catch (e) { return false; }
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
      return true;
    } catch (e) { return false; }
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
    onAirportExit: onAirportExit,
    simulateExit: simulateExit,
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
    _state: function () { return { enabled: isEnabled(), open: isSheetOpen(), last: getLast(), cooldownMs: COOLDOWN_MS, code: sheet.code, cc: sheet.cc, dockSafe: (function () { try { return document.documentElement.classList.contains('v433DockSafe'); } catch (e) { return false; } })() }; },
    refresh: function () { ensureCss(); ensureDom(); ensureSettingsBox(); syncDock168(); return true; }
  };
  window.jb433AirportTaxi = window.jbAirportTaxi;

  if (document.readyState === 'loading') { try { document.addEventListener('DOMContentLoaded', init); } catch (eR) { } }
  else { init(); }
  try { setTimeout(function () { try { ensureSettingsBox(); syncDock168(); } catch (eS0) { } }, 600); } catch (eS1) { }
})();
