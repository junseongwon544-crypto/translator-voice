/* =====================================================================
   v384 ④ 28번 — 비행기 안 오프라인 비행 위치 표시 & 기내 모니터 UI (정식 출시 전 필수)
   ---------------------------------------------------------------------
     · 내장 195개국 세계 지도 데이터(v346-map-data.js · window.JB346_MAP) 재사용 → 100% 오프라인 · 0원 · APK 증가 최소
     · 자동 이륙 감지: 출발 공항 반경 8km 밖 + 속도 200km/h 이상이면 실제 이륙 시각 기록 (지연 출발도 그대로 반영)
     · 수동 폴백: [이륙했어요] 원탭 버튼 + 시각 수정 입력(datetime-local) — 창가·복도 좌석(GPS 없음)용
     · 대권항로(great-circle) 곡선 위 시간 기반 추측 항법(dead reckoning) 이동 + 진행 방향으로 기울인 비행기 아이콘
         - 하단 바: 남은 시간 · 진행률(%) · 남은 거리(km) · 상태(GPS 보정됨 / 시간 추정 중)
         - 상공 국가·지역 라벨 실시간 갱신 (예: 중국 상공 → 베트남 상공 → 태국 진입) + 낮/밤 종단선 음영(선택)
     · GPS 자동 보정: 비행 중 GPS 좌표가 들어오면 실제 위치로 스냅하고 남은 거리·남은 시간 재계산
     · 탑승 전 캐시: 온라인일 때 지연·결항 정보(워커 ?flight=)를 미리 저장해 비행기 모드(오프라인)에서도 조회
     · 진입: 여행 비서 홈 「여행 중」 폴더의 「기내 모니터」 또는 window.jb384Flight.open()
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 384;
  if (window.jb384Flight) return;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function normLang(v) { var l = String(v || '').toLowerCase().split(/[-_]/)[0]; if (l === 'kr') l = 'ko'; if (l.indexOf('zh') === 0) l = 'zh'; return LANGS.indexOf(l) >= 0 ? l : ''; }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    title: { ko: '기내 모니터', en: 'In-flight monitor', ja: '機内モニター', zh: '机上显示器', th: 'จอในเครื่องบิน', vi: 'Màn hình trên máy bay', es: 'Monitor de vuelo', ru:'Бортовой монитор' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    loadTicket: { ko: '항공권 불러오기', en: 'Load ticket', ja: '航空券を読み込む', zh: '读取机票', th: 'โหลดตั๋ว', vi: 'Tải vé', es: 'Cargar billete', ru:'Загрузить билет' },
    settings: { ko: '설정', en: 'Settings', ja: '設定', zh: '设置', th: 'ตั้งค่า', vi: 'Cài đặt', es: 'Ajustes', ru:'Настройки' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    reset: { ko: '초기화', en: 'Reset', ja: 'リセット', zh: '重置', th: 'รีเซ็ต', vi: 'Đặt lại', es: 'Restablecer', ru:'Перезагрузить' },
    phasePre: { ko: '이륙 전', en: 'Before takeoff', ja: '離陸前', zh: '起飞前', th: 'ก่อนขึ้นบิน', vi: 'Chưa cất cánh', es: 'Antes de despegar', ru:'Перед взлетом' },
    phaseAir: { ko: '비행 중', en: 'In flight', ja: '飛行中', zh: '飞行中', th: 'กำลังบิน', vi: 'Đang bay', es: 'En vuelo', ru:'В полете' },
    phaseLand: { ko: '착륙', en: 'Landed', ja: '着陸', zh: '已降落', th: 'ลงจอด', vi: 'Đã hạ cánh', es: 'Aterrizado', ru:'Приземлился' },
    phaseIdle: { ko: '항공권을 불러오거나 설정에서 출발·도착 공항을 정해 주세요', en: 'Load a ticket or set departure and arrival airports in Settings', ja: '航空券を読み込むか、設定で出発・到着空港を決めてください', zh: '请读取机票或在设置中选择出发·到达机场', th: 'โหลดตั๋วหรือตั้งค่าสนามบินต้นทาง·ปลายทาง', vi: 'Tải vé hoặc đặt sân bay đi·đến trong Cài đặt', es: 'Carga un billete o elige aeropuertos en Ajustes', ru:'Загрузите билет или укажите аэропорты вылета и прибытия в настройках.' },
    remaining: { ko: '남은 시간', en: 'Time left', ja: '残り時間', zh: '剩余时间', th: 'เวลาที่เหลือ', vi: 'Thời gian còn lại', es: 'Tiempo restante', ru:'Оставшееся время' },
    progress: { ko: '진행률', en: 'Progress', ja: '進行率', zh: '进度', th: 'ความคืบหน้า', vi: 'Tiến độ', es: 'Progreso', ru:'Прогресс' },
    distance: { ko: '남은 거리', en: 'Distance left', ja: '残り距離', zh: '剩余距离', th: 'ระยะทางที่เหลือ', vi: 'Quãng đường còn lại', es: 'Distancia restante', ru:'Расстояние осталось' },
    statusLabel: { ko: '상태', en: 'Status', ja: '状態', zh: '状态', th: 'สถานะ', vi: 'Trạng thái', es: 'Estado', ru:'Статус' },
    statusGps: { ko: 'GPS 보정됨', en: 'GPS calibrated', ja: 'GPS補正済み', zh: 'GPS 已校正', th: 'ปรับด้วย GPS แล้ว', vi: 'Đã hiệu chỉnh GPS', es: 'GPS calibrado', ru:'GPS-калибровка' },
    statusTime: { ko: '시간 추정 중', en: 'Time estimated', ja: '時間推定中', zh: '时间推算中', th: 'ประมาณด้วยเวลา', vi: 'Ước tính theo giờ', es: 'Estimado por hora', ru:'Расчетное время' },
    statusPre: { ko: '이륙 전', en: 'Before takeoff', ja: '離陸前', zh: '起飞前', th: 'ก่อนขึ้นบิน', vi: 'Chưa cất cánh', es: 'Antes de despegar', ru:'Перед взлетом' },
    takeoffBtn: { ko: '이륙했어요', en: 'We took off', ja: '離陸しました', zh: '已起飞', th: 'บินขึ้นแล้ว', vi: 'Đã cất cánh', es: 'Ya despegamos', ru:'Мы взлетели' },
    takeoffNote: { ko: '창가·복도 좌석도 괜찮아요 · 실제 이륙 시각으로 위치를 추정해요', en: 'Works for window or aisle seats · estimates position from the actual takeoff time', ja: '窓側・通路側でもOK · 実際の離陸時刻から位置を推定します', zh: '靠窗、过道座位都可以 · 按实际起飞时间推算位置', th: 'นั่งริมหน้าต่างหรือทางเดินก็ได้ · ประมาณตำแหน่งจากเวลาบินขึ้นจริง', vi: 'Áp dụng cho cả ghế cửa sổ·lối đi · ước tính vị trí từ giờ cất cánh thực tế', es: 'Sirve para ventana o pasillo · estima la posición con la hora real de despegue', ru:'Работает для мест у окна или у прохода · оценивает положение по фактическому времени взлета' },
    takeoffRecorded: { ko: '이륙 기록', en: 'Takeoff recorded', ja: '離陸の記録', zh: '起飞记录', th: 'บันทึกการบินขึ้น', vi: 'Đã ghi giờ cất cánh', es: 'Despegue registrado', ru:'Взлет записан' },
    takeoffAuto: { ko: '자동 감지', en: 'auto', ja: '自動検知', zh: '自动检测', th: 'ตรวจจับอัตโนมัติ', vi: 'tự động', es: 'automático', ru:'авто' },
    takeoffManual: { ko: '직접 입력', en: 'manual', ja: '手動入力', zh: '手动输入', th: 'กรอกเอง', vi: 'thủ công', es: 'manual', ru:'руководство' },
    overSky: { ko: '{c} 상공', en: 'Over {c}', ja: '{c} 上空', zh: '{c} 上空', th: 'เหนือ{c}', vi: 'Trên không phận {c}', es: 'Sobre {c}', ru:'Более {c}' },
    overEnter: { ko: '{c} 진입', en: 'Entering {c}', ja: '{c} 進入', zh: '进入{c}', th: 'เข้าสู่{c}', vi: 'Vào {c}', es: 'Entrando en {c}', ru:'Ввод {c}' },
    overSea: { ko: '바다 상공', en: 'Over the sea', ja: '海上', zh: '海上', th: 'เหนือทะเล', vi: 'Trên biển', es: 'Sobre el mar', ru:'Над морем' },
    durH: { ko: '{h}시간 {m}분', en: '{h}h {m}m', ja: '{h}時間{m}分', zh: '{h}小时{m}分', th: '{h} ชม. {m} นาที', vi: '{h} giờ {m} phút', es: '{h} h {m} min', ru:'{h}ч {m}м' },
    durHM: { ko: '{h}시간', en: '{h}h', ja: '{h}時間', zh: '{h}小时', th: '{h} ชม.', vi: '{h} giờ', es: '{h} h', ru:'{h}ч' },
    durM: { ko: '{m}분', en: '{m}m', ja: '{m}分', zh: '{m}分钟', th: '{m} นาที', vi: '{m} phút', es: '{m} min', ru:'{m}м' },
    kmUnit: { ko: '{n} km', en: '{n} km', ja: '{n} km', zh: '{n} km', th: '{n} กม.', vi: '{n} km', es: '{n} km', ru:'{n} км' },
    cacheTitle: { ko: '지연·결항 정보', en: 'Delay & cancellation', ja: '遅延・欠航情報', zh: '延误·取消信息', th: 'ข้อมูลล่าช้า·ยกเลิก', vi: 'Thông tin trễ·hủy chuyến', es: 'Retrasos y cancelaciones', ru:'Задержка и отмена' },
    cacheSave: { ko: '오프라인용으로 미리 저장', en: 'Save for offline', ja: 'オフライン用に保存', zh: '保存供离线查看', th: 'บันทึกไว้ออฟไลน์', vi: 'Lưu để xem ngoại tuyến', es: 'Guardar sin conexión', ru:'Сохранить для оффлайн' },
    cacheSaved: { ko: '지연·결항 정보를 저장했어요 · 비행기 모드에서도 볼 수 있어요', en: 'Saved delay info · viewable in airplane mode', ja: '遅延・欠航情報を保存しました · 機内モードでも見られます', zh: '已保存延误信息 · 飞行模式下也能查看', th: 'บันทึกข้อมูลล่าช้าแล้ว · ดูได้ในโหมดเครื่องบิน', vi: 'Đã lưu thông tin trễ · xem được khi chế độ máy bay', es: 'Información guardada · visible en modo avión', ru:'Сохраненная информация о задержке · доступна для просмотра в режиме полета' },
    cacheFail: { ko: '지금은 최신 정보를 받지 못했어요 · 저장된 정보를 보여 드려요', en: 'Could not refresh now · showing saved info', ja: '今は最新情報を取得できません · 保存済みを表示します', zh: '暂时无法获取最新信息 · 显示已保存信息', th: 'ตอนนี้ดึงข้อมูลล่าสุดไม่ได้ · แสดงข้อมูลที่บันทึกไว้', vi: 'Không lấy được tin mới · hiển thị tin đã lưu', es: 'No se pudo actualizar · mostrando lo guardado', ru:'Не удалось обновить сейчас · показывает сохраненную информацию' },
    cacheNone: { ko: '지연·결항 정보가 아직 없어요 · 온라인일 때 미리 저장해 두면 비행기 모드에서도 볼 수 있어요', en: 'No delay info yet · save it while online to view in airplane mode', ja: '遅延・欠航情報はまだありません · オンライン時に保存すれば機内モードでも見られます', zh: '还没有延误信息 · 联网时保存后飞行模式下也能查看', th: 'ยังไม่มีข้อมูลล่าช้า · บันทึกตอนออนไลน์เพื่อดูในโหมดเครื่องบิน', vi: 'Chưa có tin trễ · lưu khi trực tuyến để xem khi chế độ máy bay', es: 'Aún no hay info de retrasos · guárdala en línea para verla en modo avión', ru:'Информации о задержке пока нет · сохраните ее, находясь в сети, чтобы просмотреть в режиме полета' },
    cacheAsOf: { ko: '{d} 기준 · 오프라인 저장', en: 'As of {d} · saved offline', ja: '{d} 時点 · オフライン保存', zh: '截至 {d} · 离线保存', th: 'ข้อมูล ณ {d} · บันทึกออฟไลน์', vi: 'Tính đến {d} · đã lưu ngoại tuyến', es: 'A {d} · guardado sin conexión', ru:'По состоянию на {d} · сохранено офлайн.' },
    cacheOntime: { ko: '정시 출발', en: 'On time', ja: '定刻出発', zh: '准点起飞', th: 'ออกตามเวลา', vi: 'Đúng giờ', es: 'A tiempo', ru:'Вовремя' },
    cacheDelayed: { ko: '지연 +{n}분', en: 'Delayed +{n}m', ja: '遅延 +{n}分', zh: '延误 +{n}分钟', th: 'ล่าช้า +{n} นาที', vi: 'Trễ +{n} phút', es: 'Retraso +{n} min', ru:'Задержка +{n}м' },
    cacheCancelled: { ko: '결항', en: 'Cancelled', ja: '欠航', zh: '取消', th: 'ยกเลิกเที่ยวบิน', vi: 'Đã hủy chuyến', es: 'Cancelado', ru:'Отменено' },
    cacheDiverted: { ko: '회항', en: 'Diverted', ja: '経由地変更', zh: '改航', th: 'เปลี่ยนเส้นทาง', vi: 'Chuyển hướng', es: 'Desviado', ru:'перенаправлен' },
    cfgNo: { ko: '편명', en: 'Flight no.', ja: '便名', zh: '航班号', th: 'เที่ยวบิน', vi: 'Số chuyến bay', es: 'Vuelo', ru:'Номер рейса.' },
    cfgFrom: { ko: '출발 공항 (IATA)', en: 'From (IATA)', ja: '出発空港 (IATA)', zh: '出发机场 (IATA)', th: 'สนามบินต้นทาง (IATA)', vi: 'Sân bay đi (IATA)', es: 'Salida (IATA)', ru:'Откуда (ИАТА)' },
    cfgTo: { ko: '도착 공항 (IATA)', en: 'To (IATA)', ja: '到着空港 (IATA)', zh: '到达机场 (IATA)', th: 'สนามบินปลายทาง (IATA)', vi: 'Sân bay đến (IATA)', es: 'Llegada (IATA)', ru:'В (ИАТА)' },
    cfgDep: { ko: '출발 시각', en: 'Departure time', ja: '出発時刻', zh: '出发时间', th: 'เวลาออก', vi: 'Giờ đi', es: 'Hora de salida', ru:'Время отправления' },
    cfgArr: { ko: '도착 시각', en: 'Arrival time', ja: '到着時刻', zh: '到达时间', th: 'เวลาถึง', vi: 'Giờ đến', es: 'Hora de llegada', ru:'Время прибытия' },
    cfgNight: { ko: '낮/밤 영역 표시', en: 'Show day/night shading', ja: '昼・夜の領域を表示', zh: '显示昼夜区域', th: 'แสดงพื้นที่กลางวัน/กลางคืน', vi: 'Hiện vùng ngày/đêm', es: 'Mostrar día/noche', ru:'Показывать дневное/ночное затенение' },
    cfgHint: { ko: '공항 코드와 시각을 직접 넣거나 항공권에서 불러오세요', en: 'Enter airport codes and times, or load from your ticket', ja: '空港コードと時刻を入力するか、航空券から読み込んでください', zh: '直接输入机场代码和时间，或从机票读取', th: 'กรอกรหัสสนามบินและเวลา หรือโหลดจากตั๋ว', vi: 'Nhập mã sân bay và giờ, hoặc tải từ vé', es: 'Escribe códigos y horas o carga desde el billete', ru:'Введите коды и время аэропорта или загрузите их из своего билета.' },
    ticketLoaded: { ko: '항공권을 불러왔어요', en: 'Ticket loaded', ja: '航空券を読み込みました', zh: '已读取机票', th: 'โหลดตั๋วแล้ว', vi: 'Đã tải vé', es: 'Billete cargado', ru:'Билет загружен' },
    ticketNone: { ko: '등록된 항공권이 없어요 · 설정에서 직접 입력해 주세요', en: 'No ticket found · enter the flight in Settings', ja: '登録された航空券がありません · 設定で直接入力してください', zh: '没有已登记的机票 · 请在设置中直接输入', th: 'ไม่พบตั๋วที่ลงทะเบียน · กรุณากรอกในตั้งค่า', vi: 'Không có vé đã đăng ký · hãy nhập trong Cài đặt', es: 'No hay billete registrado · escríbelo en Ajustes', ru:'Билет не найден · введите рейс в настройках' },
    resetDone: { ko: '기내 모니터 기록을 지웠어요', en: 'In-flight monitor reset', ja: '機内モニターの記録を消しました', zh: '已清除机上显示器记录', th: 'ล้างข้อมูลจอในเครื่องบินแล้ว', vi: 'Đã xóa dữ liệu màn hình bay', es: 'Monitor reiniciado', ru:'Сброс бортового монитора' },
    noFlight: { ko: '출발·도착 공항을 먼저 정해 주세요', en: 'Set departure and arrival airports first', ja: '出発・到着空港を先に設定してください', zh: '请先设置出发·到达机场', th: 'กรุณาตั้งสนามบินต้นทาง·ปลายทางก่อน', vi: 'Hãy đặt sân bay đi·đến trước', es: 'Elige primero los aeropuertos', ru:'Сначала укажите аэропорты вылета и прибытия.' },
    saved: { ko: '저장했어요', en: 'Saved', ja: '保存しました', zh: '已保存', th: 'บันทึกแล้ว', vi: 'Đã lưu', es: 'Guardado', ru:'Сохранено' },
    from: { ko: '출발', en: 'From', ja: '出発', zh: '出发', th: 'จาก', vi: 'Từ', es: 'Desde', ru:'От' },
    to: { ko: '도착', en: 'To', ja: '到着', zh: '到达', th: 'ถึง', vi: 'Đến', es: 'Hasta', ru:'К' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }

  /* =====================================================================
     오프라인 공항 좌표표 — v347-flights 의 도시/공항 코드 161개 (OpenFlights 공개 데이터 오프라인 내장)
     [위도, 경도, 국가코드]
     ===================================================================== */
  var AIRPORTS = {"SEL":[37.469,126.451,"KR"],"ICN":[37.469,126.451,"KR"],"GMP":[37.558,126.791,"KR"],"PUS":[35.18,128.938,"KR"],"TAE":[35.897,128.655,"KR"],"CJU":[33.511,126.493,"KR"],"CJJ":[36.717,127.499,"KR"],"KWJ":[35.123,126.805,"KR"],"YNY":[38.061,128.669,"KR"],"USN":[35.593,129.352,"KR"],"WJU":[37.441,127.964,"KR"],"KPO":[35.988,129.42,"KR"],"RSU":[34.842,127.617,"KR"],"TYO":[35.765,140.386,"JP"],"NRT":[35.765,140.386,"JP"],"HND":[35.552,139.78,"JP"],"OSA":[34.427,135.244,"JP"],"KIX":[34.427,135.244,"JP"],"ITM":[34.785,135.438,"JP"],"FUK":[33.586,130.451,"JP"],"CTS":[42.775,141.692,"JP"],"OKA":[26.196,127.646,"JP"],"TAK":[34.214,134.016,"JP"],"KOJ":[31.803,130.719,"JP"],"KMJ":[32.837,130.855,"JP"],"NGS":[32.917,129.914,"JP"],"MYJ":[33.827,132.7,"JP"],"HIJ":[34.436,132.919,"JP"],"OKJ":[34.757,133.855,"JP"],"SDJ":[38.14,140.917,"JP"],"HKD":[41.77,140.822,"JP"],"AOJ":[40.735,140.691,"JP"],"ISG":[24.396,124.245,"JP"],"MMY":[24.783,125.295,"JP"],"ASJ":[28.431,129.713,"JP"],"PEK":[40.08,116.585,"CN"],"BJS":[40.08,116.585,"CN"],"PKX":[39.51,116.411,"CN"],"PVG":[31.143,121.805,"CN"],"SHA":[31.198,121.336,"CN"],"TAO":[36.266,120.374,"CN"],"YNJ":[42.883,129.451,"CN"],"CAN":[23.392,113.299,"CN"],"SZX":[22.639,113.811,"CN"],"CTU":[30.579,103.947,"CN"],"CKG":[29.719,106.642,"CN"],"XIY":[34.447,108.752,"CN"],"HGH":[30.229,120.434,"CN"],"NKG":[31.742,118.862,"CN"],"WUH":[30.784,114.208,"CN"],"CSX":[28.189,113.22,"CN"],"KMG":[25.102,102.929,"CN"],"HAK":[19.935,110.459,"CN"],"SYX":[18.303,109.412,"CN"],"HRB":[45.623,126.25,"CN"],"SHE":[41.64,123.483,"CN"],"DLC":[38.966,121.539,"CN"],"TSN":[39.124,117.346,"CN"],"TYN":[37.747,112.628,"CN"],"LHW":[36.515,103.62,"CN"],"URC":[43.907,87.474,"CN"],"HKG":[22.309,113.915,"HK"],"MFM":[22.15,113.592,"MO"],"TPE":[25.078,121.233,"TW"],"TSA":[25.069,121.552,"TW"],"KHH":[22.577,120.35,"TW"],"TNN":[22.95,120.206,"TW"],"RMQ":[24.265,120.621,"TW"],"BKK":[13.681,100.747,"TH"],"DMK":[13.913,100.607,"TH"],"CNX":[18.767,98.963,"TH"],"CEI":[19.952,99.883,"TH"],"HKT":[8.113,98.317,"TH"],"USM":[9.548,100.062,"TH"],"KBV":[8.099,98.986,"TH"],"HDY":[6.933,100.393,"TH"],"UTP":[12.68,101.005,"TH"],"SGN":[10.819,106.652,"VN"],"HAN":[21.221,105.807,"VN"],"DAD":[16.044,108.199,"VN"],"HPH":[20.819,106.725,"VN"],"CXR":[11.998,109.219,"VN"],"PQC":[10.17,103.993,"VN"],"DLI":[11.75,108.367,"VN"],"HUI":[16.402,107.703,"VN"],"PNH":[11.547,104.844,"KH"],"REP":[13.411,103.813,"KH"],"SAI":[13.411,103.813,"KH"],"VTE":[17.988,102.563,"LA"],"LPQ":[19.897,102.161,"LA"],"RGN":[16.907,96.133,"MM"],"MDL":[21.702,95.978,"MM"],"KUL":[2.746,101.71,"MY"],"PEN":[5.297,100.277,"MY"],"BKI":[5.937,116.051,"MY"],"KCH":[1.485,110.347,"MY"],"JHB":[1.641,103.67,"MY"],"SIN":[1.35,103.994,"SG"],"BWN":[4.944,114.928,"BN"],"MNL":[14.509,121.02,"PH"],"CEB":[10.307,123.979,"PH"],"DVO":[7.126,125.646,"PH"],"ILO":[10.833,122.493,"PH"],"KLO":[11.679,122.376,"PH"],"CGK":[-6.126,106.656,"ID"],"DPS":[-8.748,115.167,"ID"],"SUB":[-7.38,112.787,"ID"],"DEL":[28.567,77.103,"IN"],"BOM":[19.089,72.868,"IN"],"BLR":[13.198,77.706,"IN"],"MLE":[4.192,73.529,"MV"],"KTM":[27.697,85.359,"NP"],"CMB":[7.181,79.884,"LK"],"DXB":[25.253,55.364,"AE"],"AUH":[24.433,54.651,"AE"],"DOH":[25.273,51.608,"QA"],"IST":[41.275,28.752,"TR"],"SAW":[40.899,29.309,"TR"],"SVO":[55.973,37.415,"RU"],"VVO":[43.399,132.148,"RU"],"UBN":[47.843,106.767,"MN"],"ULN":[47.843,106.767,"MN"],"GUM":[13.483,144.796,"GU"],"SPN":[15.119,145.729,"MP"],"HNL":[21.321,-157.924,"US"],"LAX":[33.943,-118.408,"US"],"JFK":[40.64,-73.779,"US"],"EWR":[40.693,-74.169,"US"],"ORD":[41.979,-87.905,"US"],"SFO":[37.619,-122.375,"US"],"SEA":[47.449,-122.309,"US"],"DFW":[32.897,-97.038,"US"],"ATL":[33.637,-84.428,"US"],"IAD":[38.944,-77.456,"US"],"BOS":[42.364,-71.005,"US"],"LAS":[36.08,-115.152,"US"],"MIA":[25.793,-80.291,"US"],"YVR":[49.194,-123.184,"CA"],"YYZ":[43.677,-79.631,"CA"],"MEX":[19.436,-99.072,"MX"],"SYD":[-33.946,151.177,"AU"],"MEL":[-37.673,144.843,"AU"],"BNE":[-27.384,153.117,"AU"],"PER":[-31.94,115.967,"AU"],"AKL":[-37.008,174.792,"NZ"],"CDG":[49.013,2.55,"FR"],"FRA":[50.033,8.571,"DE"],"MUC":[48.354,11.786,"DE"],"LHR":[51.471,-0.462,"GB"],"AMS":[52.309,4.764,"NL"],"FCO":[41.8,12.239,"IT"],"MAD":[40.472,-3.563,"ES"],"BCN":[41.297,2.078,"ES"],"VIE":[48.11,16.57,"AT"],"PRG":[50.101,14.26,"CZ"],"ZRH":[47.465,8.549,"CH"],"CPH":[55.618,12.656,"DK"],"HEL":[60.317,24.963,"FI"],"ARN":[59.652,17.919,"SE"],"LIS":[38.781,-9.136,"PT"],"CAI":[30.122,31.406,"EG"]};
  var LS_STATE = 'jb384_flight_v1';
  var LS_INFO = 'jb384_flight_info_v1';
  var TAKEOFF_RADIUS_KM = 8;     /* 출발 공항 반경 5~10km */
  var TAKEOFF_SPEED_KMH = 200;   /* 이륙 속도 200km/h 이상 */
  var GPS_FRESH_MS = 30000;      /* GPS 보정 유효 시간 */
  var CRUISE_KMH = 820;
  var MAP_W = 1000, MAP_H = 500;

  function parseAirportCode(str) {
    var s = String(str || '').toUpperCase();
    var m = /(?:^|[^A-Z])([A-Z]{3})(?![A-Z])/.exec(s);
    return m ? m[1] : '';
  }
  function airportName(code) {
    var c = String(code || '').toUpperCase(); if (!c) return '';
    try { if (window.jb347Flights && typeof window.jb347Flights.cityName === 'function') { var n = window.jb347Flights.cityName(c); if (n && n !== c) return String(n); } } catch (e0) { }
    return c;
  }
  function airportInfo(code) {
    var c = String(code || '').toUpperCase(); if (!c) return null;
    var a = AIRPORTS[c]; if (!a) return null;
    return { code: c, lat: Number(a[0]), lng: Number(a[1]), cc: String(a[2] || ''), name: airportName(c) };
  }
  function countryNameOf(cc) {
    cc = String(cc || '').toUpperCase(); if (!cc) return '';
    try { if (window.jb346Map && typeof window.jb346Map.displayName === 'function') { var n = window.jb346Map.displayName(cc); if (n && n !== cc) return String(n); } } catch (e0) { }
    try {
      if (typeof Intl !== 'undefined' && Intl.DisplayNames) {
        var locs = { ko: 'ko', en: 'en', ja: 'ja', zh: 'zh-Hans', th: 'th', vi: 'vi', es: 'es', ru:'ru' };
        var dn = new Intl.DisplayNames([locs[lang()] || 'ko'], { type: 'region' });
        var x = dn.of(cc); if (x && x !== cc) return String(x);
      }
    } catch (e1) { }
    return cc;
  }

  /* =====================================================================
     대권항로(great-circle) 수학
     ===================================================================== */
  function toRad(d) { return Number(d) * Math.PI / 180; }
  function toDeg(r) { return Number(r) * 180 / Math.PI; }
  function haversineKm(a, b) {
    if (!a || !b) return 0;
    var R = 6371.0088;
    var dLat = toRad(b.lat - a.lat), dLng = toRad((b.lng != null ? b.lng : b.lon) - (a.lng != null ? a.lng : a.lon));
    var la1 = toRad(a.lat), la2 = toRad(b.lat);
    var h = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(la1) * Math.cos(la2) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
    return 2 * R * Math.atan2(Math.sqrt(h), Math.sqrt(Math.max(0, 1 - h)));
  }
  function initialBearing(a, b) {
    if (!a || !b) return 0;
    var la1 = toRad(a.lat), la2 = toRad(b.lat), dLng = toRad((b.lng != null ? b.lng : b.lon) - (a.lng != null ? a.lng : a.lon));
    var y = Math.sin(dLng) * Math.cos(la2);
    var x = Math.cos(la1) * Math.sin(la2) - Math.sin(la1) * Math.cos(la2) * Math.cos(dLng);
    var br = toDeg(Math.atan2(y, x));
    return (br + 360) % 360;
  }
  /* f(0~1) 위치의 대권항로 위 좌표 (구면 선형 보간) */
  function interpolateGC(a, b, f) {
    f = Math.max(0, Math.min(1, Number(f) || 0));
    if (!a || !b) return { lat: 0, lng: 0 };
    if (f <= 0) return { lat: Number(a.lat), lng: Number(a.lng) };
    if (f >= 1) return { lat: Number(b.lat), lng: Number(b.lng) };
    var la1 = toRad(a.lat), lo1 = toRad(a.lng), la2 = toRad(b.lat), lo2 = toRad(b.lng);
    var d = 2 * Math.asin(Math.sqrt(Math.pow(Math.sin((la2 - la1) / 2), 2) + Math.cos(la1) * Math.cos(la2) * Math.pow(Math.sin((lo2 - lo1) / 2), 2)));
    if (d < 1e-9) return { lat: Number(a.lat), lng: Number(a.lng) };
    var sd = Math.sin(d);
    var A = Math.sin((1 - f) * d) / sd, B = Math.sin(f * d) / sd;
    var x = A * Math.cos(la1) * Math.cos(lo1) + B * Math.cos(la2) * Math.cos(lo2);
    var y = A * Math.cos(la1) * Math.sin(lo1) + B * Math.cos(la2) * Math.sin(lo2);
    var z = A * Math.sin(la1) + B * Math.sin(la2);
    return { lat: toDeg(Math.atan2(z, Math.sqrt(x * x + y * y))), lng: toDeg(Math.atan2(y, x)) };
  }
  function estimateDurationMin(from, to) {
    var a = airportInfo(from), b = airportInfo(to);
    if (!a || !b) return 120;
    var km = haversineKm(a, b);
    return Math.max(30, Math.round((km / CRUISE_KMH) * 60 + 30));
  }

  /* =====================================================================
     상태 저장
     ===================================================================== */
  function loadState() {
    var o = lsJson(LS_STATE, null) || {};
    return {
      flightNo: String(o.flightNo || '').toUpperCase(),
      from: String(o.from || '').toUpperCase(), to: String(o.to || '').toUpperCase(),
      departAt: Number(o.departAt) || 0, arriveAt: Number(o.arriveAt) || 0,
      takeoffAt: Number(o.takeoffAt) || 0, takeoffSource: String(o.takeoffSource || ''),
      gps: (o.gps && typeof o.gps === 'object' && isFinite(Number(o.gps.lat))) ? { lat: Number(o.gps.lat), lng: Number(o.gps.lng), at: Number(o.gps.at) || 0, speedKmh: Number(o.gps.speedKmh) || 0 } : null,
      night: o.night !== false, updatedAt: Number(o.updatedAt) || 0
    };
  }
  function saveState(s) { s.updatedAt = Date.now(); lsSet(LS_STATE, JSON.stringify(s)); return s; }
  function configure(patch) {
    patch = patch || {};
    var st = loadState();
    if (patch.flightNo !== undefined) st.flightNo = String(patch.flightNo || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 8);
    if (patch.from !== undefined) st.from = parseAirportCode(patch.from) || String(patch.from || '').toUpperCase().slice(0, 3);
    if (patch.to !== undefined) st.to = parseAirportCode(patch.to) || String(patch.to || '').toUpperCase().slice(0, 3);
    if (patch.departAt !== undefined) st.departAt = Number(patch.departAt) || 0;
    if (patch.arriveAt !== undefined) st.arriveAt = Number(patch.arriveAt) || 0;
    if (patch.night !== undefined) st.night = !!patch.night;
    if (st.from && st.to && st.departAt && !st.arriveAt) st.arriveAt = st.departAt + estimateDurationMin(st.from, st.to) * 60000;
    if (st.departAt && st.arriveAt && st.arriveAt <= st.departAt) st.arriveAt = st.departAt + estimateDurationMin(st.from, st.to) * 60000;
    saveState(st);
    return st;
  }
  function ymdHmMs(date, time) {
    var m = /^(\d{4})-(\d{1,2})-(\d{1,2})/.exec(String(date || '').trim()); if (!m) return 0;
    var hh = 9, mm = 0; var tm = /^(\d{1,2}):(\d{2})/.exec(String(time || '').trim());
    if (tm) { hh = Number(tm[1]); mm = Number(tm[2]); }
    var d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]), hh, mm, 0, 0);
    var ms = d.getTime(); return isNaN(ms) ? 0 : ms;
  }
  function fmtLocalInput(ms) {
    var d = new Date(ms || Date.now());
    function p(n) { return (n < 10 ? '0' : '') + n; }
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + 'T' + p(d.getHours()) + ':' + p(d.getMinutes());
  }
  function parseLocalInput(v) {
    var m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(String(v || '').trim()); if (!m) return 0;
    var d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]), Number(m[4]), Number(m[5]), 0, 0);
    var ms = d.getTime(); return isNaN(ms) ? 0 : ms;
  }
  function fmtClock(ms) {
    try { var d = new Date(ms); function p(n) { return (n < 10 ? '0' : '') + n; } return p(d.getHours()) + ':' + p(d.getMinutes()); } catch (e) { return ''; }
  }
  function fmtDateTime(ms) {
    try { var d = new Date(ms); function p(n) { return (n < 10 ? '0' : '') + n; } return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()); } catch (e) { return ''; }
  }
  function fmtDur(min) {
    var m = Math.max(0, Math.round(Number(min) || 0));
    if (m >= 60) { var h = Math.floor(m / 60), r = m % 60; return r ? t('durH', { h: h, m: r }) : t('durHM', { h: h }); }
    return t('durM', { m: m });
  }
  /* 항공권(jb179)에서 불러오기 */
  function loadFromTicket() {
    try {
      var tk = (window.jb179 && typeof window.jb179.tickets === 'function') ? window.jb179.tickets() : null;
      if (!tk) return null;
      var cands = [];
      if (tk.outbound && (tk.outbound.flight || tk.outbound.from || tk.outbound.to)) cands.push(tk.outbound);
      if (tk.ret && (tk.ret.flight || tk.ret.from || tk.ret.to)) cands.push(tk.ret);
      if (!cands.length) return null;
      var cur = loadState(); var pick = null;
      for (var i = 0; i < cands.length; i++) { if (cur.flightNo && String(cands[i].flight || '').toUpperCase() === cur.flightNo) { pick = cands[i]; break; } }
      if (!pick) {
        var rm = false; try { rm = window.jb179 && typeof window.jb179.isReturnMode === 'function' && window.jb179.isReturnMode(); } catch (e0) { }
        pick = (rm && cands.length > 1) ? cands[1] : cands[0];
      }
      var from = parseAirportCode(pick.from), to = parseAirportCode(pick.to);
      var dep = ymdHmMs(pick.date, pick.time) || (Date.now() + 3600000);
      var no = String(pick.flight || '').toUpperCase();
      var cinfo = cachedInfo(no);
      var durMs = 0;
      if (cinfo && cinfo.depScheduledMs && cinfo.arrScheduledMs && cinfo.arrScheduledMs > cinfo.depScheduledMs) durMs = cinfo.arrScheduledMs - cinfo.depScheduledMs;
      if (!durMs && from && to) durMs = estimateDurationMin(from, to) * 60000;
      if (!durMs) durMs = 120 * 60000;
      var st = loadState();
      var changedFlight = (st.from !== (from || st.from)) || (st.to !== (to || st.to)) || (Math.abs((st.departAt || 0) - dep) > 6 * 3600000);
      st.flightNo = no || st.flightNo;
      if (from) st.from = from; if (to) st.to = to;
      st.departAt = dep; st.arriveAt = dep + durMs;
      if (changedFlight) { st.takeoffAt = 0; st.takeoffSource = ''; st.gps = null; }
      saveState(st);
      return st;
    } catch (e1) { return null; }
  }

  /* =====================================================================
     자동 이륙 감지 · GPS 보정 · 추측 항법
     ===================================================================== */
  function detectTakeoff(lat, lng, speedKmh, fromCode, radiusKm, speedLimit) {
    var dep = airportInfo(fromCode);
    if (!dep) return { takeoff: false, distanceKm: 0, inRadius: false, speedOk: false, reason: 'no_airport' };
    var d = haversineKm(dep, { lat: Number(lat), lng: Number(lng) });
    var r = (radiusKm == null) ? TAKEOFF_RADIUS_KM : Number(radiusKm);
    var s = (speedLimit == null) ? TAKEOFF_SPEED_KMH : Number(speedLimit);
    var inR = d < r, spOk = Number(speedKmh) >= s;
    return { takeoff: !inR && spOk, distanceKm: d, inRadius: inR, speedOk: spOk, reason: (!spOk ? 'speed' : (!inR ? 'ok' : 'radius')) };
  }
  /* GPS 좌표 도착 처리 — 자동 이륙 기록 + 비행 중 실제 위치 스냅 (테스트에서도 직접 호출) */
  function geoUpdate(lat, lng, speedKmh, accuracy, atMs) {
    var st = loadState();
    if (!st.from || !st.to) return null;
    lat = Number(lat); lng = Number(lng);
    if (!isFinite(lat) || !isFinite(lng)) return null;
    var at = Number(atMs) || Date.now();
    var kmh = Number(speedKmh) || 0;
    var changed = false;
    if (!st.takeoffAt) {
      var dt = detectTakeoff(lat, lng, kmh, st.from);
      if (dt.takeoff) { st.takeoffAt = at; st.takeoffSource = 'auto'; st.gps = { lat: lat, lng: lng, at: at, speedKmh: kmh }; changed = true; }
    }
    if (st.takeoffAt) {
      /* 비행 중이면 실제 위치로 스냅 (출발 공항 근처의 이상치는 제외) */
      var dep = airportInfo(st.from);
      var ddep = dep ? haversineKm(dep, { lat: lat, lng: lng }) : 9999;
      if (ddep >= 5 && (!accuracy || Number(accuracy) < 30000)) {
        st.gps = { lat: lat, lng: lng, at: at, speedKmh: kmh };
        changed = true;
      }
    }
    if (changed) saveState(st);
    return st;
  }
  function recordTakeoff(atMs, source) {
    var st = loadState();
    st.takeoffAt = Number(atMs) || Date.now();
    st.takeoffSource = source || 'manual';
    st.gps = null;
    saveState(st);
    return st;
  }
  function resetTakeoff() {
    var st = loadState(); st.takeoffAt = 0; st.takeoffSource = ''; st.gps = null; saveState(st); return st;
  }
  function overflightFor(lat, lng, destCC) {
    var cc = '';
    try { if (window.jb346Map && typeof window.jb346Map.ccAtLatLon === 'function') cc = String(window.jb346Map.ccAtLatLon(Number(lat), Number(lng)) || ''); } catch (e0) { }
    if (!cc) return { cc: '', text: L(T.overSea) };
    var nm = countryNameOf(cc);
    var dc = String(destCC || '').toUpperCase();
    if (dc && String(cc).toUpperCase() === dc) return { cc: cc.toUpperCase(), text: t('overEnter', { c: nm }) };
    return { cc: cc.toUpperCase(), text: t('overSky', { c: nm }) };
  }
  /* 현재 위치·진행률·남은 시간·남은 거리 계산 */
  function positionNow(now) {
    now = Number(now) || Date.now();
    var st = loadState();
    var dep = airportInfo(st.from), arr = airportInfo(st.to);
    if (!dep || !arr) {
      return { phase: 'idle', statusKey: 'pre', statusText: L(T.statusPre), lat: 0, lng: 0, heading: 0, progressPct: 0, remainKm: 0, remainMin: 0, totalKm: 0, source: '', overflight: { cc: '', text: '' }, destCC: '', etaAt: 0 };
    }
    var totalKm = haversineKm(dep, arr);
    var schedMin = (st.departAt && st.arriveAt && st.arriveAt > st.departAt) ? (st.arriveAt - st.departAt) / 60000 : estimateDurationMin(st.from, st.to);
    if (!(schedMin > 1)) schedMin = 60;
    var cruiseKmPerMin = totalKm / schedMin;
    var destCC = arr.cc;
    if (!st.takeoffAt) {
      var landedPre = !!(st.arriveAt && now > st.arriveAt + 30 * 60000);
      var remainPre = st.arriveAt ? Math.max(0, (st.arriveAt - now) / 60000) : schedMin;
      return {
        phase: landedPre ? 'landed' : 'preflight', statusKey: 'pre', statusText: L(T.statusPre),
        lat: dep.lat, lng: dep.lng, heading: initialBearing(dep, arr), progressPct: 0, remainKm: totalKm, remainMin: remainPre,
        totalKm: totalKm, totalMin: schedMin, source: '', overflight: { cc: dep.cc, text: '' }, destCC: destCC, etaAt: st.arriveAt || 0
      };
    }
    var totalMs = Math.max(schedMin * 60000, 60000);
    var elapsed = Math.max(0, now - st.takeoffAt);
    var f = Math.max(0, Math.min(1, elapsed / totalMs));
    var pos = interpolateGC(dep, arr, f);
    var gpsFresh = !!(st.gps && (now - Number(st.gps.at || 0)) <= GPS_FRESH_MS && Number(st.gps.at || 0) > 0);
    var remainKm, remainMin, pct, stKey, heading, src;
    if (gpsFresh) {
      pos = { lat: Number(st.gps.lat), lng: Number(st.gps.lng) };
      remainKm = haversineKm(pos, arr);
      remainMin = cruiseKmPerMin > 0 ? (remainKm / cruiseKmPerMin) : 0;
      pct = totalKm > 0 ? Math.max(0, Math.min(100, (1 - remainKm / totalKm) * 100)) : 100;
      stKey = 'gps'; src = 'gps';
    } else {
      remainKm = haversineKm(pos, arr);
      remainMin = Math.max(0, (totalMs - elapsed) / 60000);
      pct = f * 100;
      stKey = 'time'; src = 'time';
    }
    heading = initialBearing(pos, arr);
    var phase = (pct >= 99.5 || (now >= st.takeoffAt + totalMs && remainKm < 25) || (gpsFresh && remainKm < 10)) ? 'landed' : 'airborne';
    var ov = overflightFor(pos.lat, pos.lng, destCC);
    return {
      phase: phase, statusKey: stKey, statusText: (stKey === 'gps' ? L(T.statusGps) : L(T.statusTime)),
      lat: pos.lat, lng: pos.lng, heading: heading, progressPct: pct, remainKm: remainKm, remainMin: remainMin,
      totalKm: totalKm, totalMin: schedMin, source: src, overflight: ov, destCC: destCC,
      etaAt: gpsFresh ? (now + remainMin * 60000) : (st.takeoffAt + totalMs)
    };
  }

  /* =====================================================================
     낮/밤 종단선(night terminator) 근사 — 현재 UTC 시각 기준
     ===================================================================== */
  function nightPolygon(now) {
    var d = new Date(Number(now) || Date.now());
    var y = d.getUTCFullYear();
    var doy = Math.floor((Date.UTC(y, d.getUTCMonth(), d.getUTCDate()) - Date.UTC(y, 0, 1)) / 86400000) + 1;
    var hUTC = d.getUTCHours() + d.getUTCMinutes() / 60 + d.getUTCSeconds() / 3600;
    var decDeg = 23.44 * Math.sin(2 * Math.PI * (284 + doy) / 365);
    var dec = decDeg * Math.PI / 180;
    var subLon = -15 * (hUTC - 12);
    while (subLon > 180) subLon -= 360; while (subLon < -180) subLon += 360;
    function xy(lon, lat) {
      var x = ((lon + 180) / 360) * MAP_W;
      var yy = ((90 - lat) / 180) * MAP_H;
      return [Math.round(x * 10) / 10, Math.round(yy * 10) / 10];
    }
    var pts = [];
    if (Math.abs(decDeg) < 0.5) {
      var l1 = subLon + 90, l2 = subLon + 270;
      pts.push(xy(l1, -90)); pts.push(xy(l2, -90)); pts.push(xy(l2, 90)); pts.push(xy(l1, 90));
    } else {
      for (var lon = -180; lon <= 180; lon += 5) {
        var Hh = (lon - subLon) * Math.PI / 180;
        var latR = Math.atan(-Math.cos(Hh) / Math.tan(dec));
        pts.push(xy(lon, latR * 180 / Math.PI));
      }
      if (decDeg > 0) { pts.push(xy(180, -90)); pts.push(xy(-180, -90)); }
      else { pts.push(xy(180, 90)); pts.push(xy(-180, 90)); }
    }
    var p = 'M' + pts[0][0] + ' ' + pts[0][1];
    for (var i = 1; i < pts.length; i++) p += 'L' + pts[i][0] + ' ' + pts[i][1];
    return { path: p + 'Z', decDeg: decDeg, subLon: subLon, doy: doy };
  }

  /* =====================================================================
     지도(195개국 — v346-map-data 재사용)
     ===================================================================== */
  function mapData() { try { return window.JB346_MAP || null; } catch (e) { return null; } }
  function pathD(rings) {
    var out = '';
    for (var r = 0; r < rings.length; r++) {
      var flat = rings[r], n = flat.length / 2;
      for (var i = 0; i < n; i++) {
        var x = (flat[i * 2] / 10), y = (flat[i * 2 + 1] / 10);
        out += (i === 0 ? 'M' : 'L') + Math.round(x * 10) / 10 + ' ' + Math.round(y * 10) / 10;
      }
      out += 'Z';
    }
    return out;
  }
  var MAP_PATHS_CACHE = '';
  function buildCountryPaths() {
    if (MAP_PATHS_CACHE) return MAP_PATHS_CACHE;
    var MAP = mapData(); if (!MAP || !MAP.polys) return '';
    var out = '';
    for (var cc in MAP.polys) {
      if (!Object.prototype.hasOwnProperty.call(MAP.polys, cc)) continue;
      var d = pathD(MAP.polys[cc]); if (!d) continue;
      out += '<path data-v384-cc="' + esc(cc) + '" d="' + d + '"/>';
    }
    MAP_PATHS_CACHE = out;
    return out;
  }
  function latLngToXY(lat, lng) { return { x: ((Number(lng) + 180) / 360) * MAP_W, y: ((90 - Number(lat)) / 180) * MAP_H }; }

  /* =====================================================================
     탑승 전 캐시 — 지연·결항 정보(워커 ?flight=)
     ===================================================================== */
  function infoStore() { var o = lsJson(LS_INFO, {}); return (o && typeof o === 'object') ? o : {}; }
  function cachedInfo(no) { no = String(no || '').toUpperCase(); if (!no) return null; var s = infoStore(); return s[no] || null; }
  function toMs(v) {
    if (v == null || v === '' || v === 0) return 0;
    if (typeof v === 'number' || /^-?\d{9,13}$/.test(String(v).trim())) {
      var n = Number(v); if (!isFinite(n) || !n) return 0;
      if (Math.abs(n) < 1e12) n *= 1000;
      return Math.round(n);
    }
    var d = new Date(v); var ms = d.getTime(); return isNaN(ms) ? 0 : ms;
  }
  function pickNum(o, keys) {
    for (var i = 0; i < keys.length; i++) { var v = o ? o[keys[i]] : null; if (v != null && v !== '' && isFinite(Number(v))) return Number(v); }
    return NaN;
  }
  function extractLat(obj) { return pickNum(obj, ['lat', 'latitude', 'lat_dd', 'latDeg', 'Lat', 'Latitude']); }
  function extractLng(obj) { return pickNum(obj, ['lng', 'lon', 'longitude', 'lng_dd', 'longitude_dd', 'Lng', 'Lon', 'Longitude']); }
  function workerBase() {
    try { var b = String(window.AI_PROXY_URL || ''); if (/^https?:\/\//i.test(b)) return b.replace(/\/+$/, ''); } catch (e0) { }
    return 'https://june-bee-ai.junseongwon544.workers.dev';
  }
  function fetchFlightInfo(no) {
    no = String(no || '').toUpperCase(); if (!no) return Promise.resolve(null);
    if (typeof fetch !== 'function') return Promise.resolve(null);
    var url = workerBase() + '/?flight=' + encodeURIComponent(no);
    var headers = { 'Accept': 'application/json' };
    try { if (typeof window.jb283WorkerHeaders === 'function') { var hh = window.jb283WorkerHeaders(url, headers); if (hh) headers = hh; } } catch (e0) { }
    return fetch(url, { method: 'GET', headers: headers }).then(function (res) { return res && res.json ? res.json() : null; }).then(function (j) {
      if (!j || j.ok !== true || !j.origin || !j.destination) return null;
      var gd = j.gateDepartureTimes || {}, ga = j.gateArrivalTimes || {};
      var o = j.origin, de = j.destination;
      var oLat = extractLat(o), oLng = extractLng(o), dLat = extractLat(de), dLng = extractLng(de);
      var rec = {
        flightNo: no, fetchedAt: Date.now(), cancelled: !!j.cancelled, diverted: !!j.diverted,
        depScheduledMs: toMs(gd.scheduled), depEstimatedMs: toMs(gd.estimated || gd.actual),
        arrScheduledMs: toMs(ga.scheduled), arrEstimatedMs: toMs(ga.estimated || ga.actual),
        origin: { iata: String(o.iata || o.altIdent || '').toUpperCase(), lat: isFinite(oLat) ? oLat : null, lng: isFinite(oLng) ? oLng : null },
        dest: { iata: String(de.iata || de.altIdent || '').toUpperCase(), lat: isFinite(dLat) ? dLat : null, lng: isFinite(dLng) ? dLng : null }
      };
      var st = infoStore(); st[no] = rec; lsSet(LS_INFO, JSON.stringify(st));
      return rec;
    }, function () { return null; });
  }
  function cacheSummaryText(info) {
    if (!info) return '';
    if (info.cancelled) return L(T.cacheCancelled);
    if (info.diverted) return L(T.cacheDiverted);
    var sMs = Number(info.depScheduledMs) || 0, eMs = Number(info.depEstimatedMs) || 0;
    if (sMs && eMs && eMs > sMs) {
      var dm = Math.round((eMs - sMs) / 60000);
      if (dm > 15) return t('cacheDelayed', { n: dm });
      return L(T.cacheOntime);
    }
    if (sMs) return L(T.cacheOntime);
    return L(T.cacheOntime);
  }

  /* =====================================================================
     CSS · 모달 UI
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v384FlightCss')) return;
      var st = document.createElement('style'); st.id = 'v384FlightCss';
      st.textContent =
        '#v384FlightModal{position:fixed;inset:0;z-index:100085;display:flex;align-items:stretch;justify-content:center;background:#0B1220;color:#F1F5F9;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v384FlightModal[hidden]{display:none !important}' +
        '#v384FlightCard{width:100%;max-width:480px;height:100%;display:flex;flex-direction:column;overflow:hidden;background:linear-gradient(180deg,#0B1220 0%,#0F1B33 100%)}' +
        '#v384FlightCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v384FlHead{flex:none;display:flex;align-items:center;gap:8px;padding:calc(10px + env(safe-area-inset-top,0px)) 12px 8px}' +
        '.v384FlHead b{flex:1;min-width:0;font-size:16.5px;font-weight:900}' +
        '.v384FlHead .v384FlX{flex:none;width:34px;height:34px;border-radius:50%;border:1.5px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);color:#F1F5F9;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v384FlHead .v384FlHbtn{flex:none;min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);color:#F1F5F9;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v384FlBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:0 12px calc(16px + env(safe-area-inset-bottom,0px))}' +
        '.v384FlRoute{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:2px 2px 8px}' +
        '.v384FlRoute b{font-size:15px;font-weight:900}' +
        '.v384FlRoute .v384FlNo{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;font-weight:900;padding:2px 9px;border-radius:999px;background:#FFD43B;color:#171200}' +
        '.v384FlPhase{margin-left:auto;font-size:11px;font-weight:900;padding:3px 10px;border-radius:999px;border:1.5px solid rgba(255,255,255,.3);white-space:nowrap}' +
        '.v384FlPhase.airborne{background:#0E7490;border-color:#67e8f9;color:#ecfeff}' +
        '.v384FlPhase.landed{background:#166534;border-color:#86efac;color:#f0fdf4}' +
        '.v384FlMapWrap{position:relative;border-radius:16px;overflow:hidden;border:1.5px solid rgba(255,255,255,.18);background:#0E1A30}' +
        '#v384FlightMap{display:block;width:100%;height:auto;aspect-ratio:2 / 1;background:radial-gradient(circle at 30% 20%,#13284a 0%,#0b1730 70%)}' +
        '#v384FlightMap .v384MapBg path{fill:#1E3354;stroke:rgba(148,163,184,.32);stroke-width:.4}' +
        '#v384FlightMap .v384MapBg path.on{fill:#F59E0B;stroke:#FFD43B;stroke-width:.6}' +
        '#v384Night{fill:rgba(2,6,23,.5);pointer-events:none}' +
        '#v384Route{fill:none;stroke:#FFD43B;stroke-width:1.6;stroke-dasharray:4 3;stroke-linecap:round;vector-effect:non-scaling-stroke}' +
        '#v384DepPin circle,#v384ArrPin circle{fill:#FFD43B;stroke:#111827;stroke-width:1}' +
        '#v384ArrPin circle{fill:#38BDF8}' +
        '#v384FlPinTxt{font-size:11px;font-weight:900;fill:#F8FAFC;paint-order:stroke;stroke:#0B1220;stroke-width:2.4px;stroke-linejoin:round}' +
        '#v384Plane path{fill:#FFD43B;stroke:#111827;stroke-width:1;vector-effect:non-scaling-stroke}' +
        '#v384Overflight{position:absolute;left:10px;top:10px;padding:4px 10px;border-radius:999px;background:rgba(11,18,32,.78);border:1px solid rgba(255,212,59,.6);font-size:12.5px;font-weight:900;color:#FFE9A8;backdrop-filter:blur(4px)}' +
        '.v384FlHint{padding:14px 12px;text-align:center;font-size:12.5px;font-weight:800;line-height:1.5;color:#CBD5E1}' +
        '.v384FlBar{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:10px}' +
        '.v384FlCell{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:60px;padding:6px 4px;border-radius:13px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14)}' +
        '.v384FlCell small{font-size:9.5px;font-weight:800;color:#94A3B8;letter-spacing:.2px}' +
        '.v384FlCell b{font-size:13.5px;font-weight:900;text-align:center;line-height:1.2;word-break:keep-all}' +
        '.v384FlCell.gps b{color:#86EFAC}' +
        '.v384FlCell.time b{color:#FDE68A}' +
        '.v384FlTakeoff{margin-top:10px;padding:11px 12px;border-radius:15px;background:rgba(255,255,255,.06);border:1.5px solid rgba(255,212,59,.4)}' +
        '.v384FlTakeoff .v384FlTakeRow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
        '.v384FlTakeoff input[type="datetime-local"]{flex:1 1 170px;min-width:0;min-height:40px;padding:0 10px;border-radius:11px;border:1.5px solid rgba(255,255,255,.25);background:#0E1A30;color:#F1F5F9;font-family:inherit;font-size:12.5px;font-weight:800}' +
        '.v384FlTakeoff button{flex:0 0 auto;min-height:42px;padding:0 16px;border-radius:12px;border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v384FlTakeoff button.ghost{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.25);color:#E2E8F0}' +
        '.v384FlTakeoff p{margin:7px 0 0;font-size:10.5px;font-weight:700;line-height:1.45;color:#94A3B8;word-break:keep-all}' +
        '.v384FlTakeRec{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12.5px;font-weight:900;color:#FFE9A8}' +
        '.v384FlTakeRec span.mode{font-size:10.5px;font-weight:900;padding:2px 8px;border-radius:999px;background:rgba(255,212,59,.2);border:1px solid rgba(255,212,59,.5)}' +
        '.v384FlCache{margin-top:10px;padding:11px 12px;border-radius:15px;background:rgba(255,255,255,.06);border:1.5px solid rgba(148,163,184,.35)}' +
        '.v384FlCache .v384FlCacheHead{display:flex;align-items:center;gap:8px}' +
        '.v384FlCache b.v384FlCacheTtl{flex:1;font-size:12.5px;font-weight:900}' +
        '.v384FlCache .v384FlCacheStatus{margin-top:5px;font-size:13px;font-weight:900;color:#FDE68A}' +
        '.v384FlCache .v384FlCacheStatus.cancel{color:#FCA5A5}' +
        '.v384FlCache .v384FlCacheMeta{margin-top:3px;font-size:10.5px;font-weight:700;color:#94A3B8;line-height:1.4}' +
        '.v384FlCache button{min-height:32px;padding:0 10px;border-radius:999px;border:1.5px solid rgba(255,212,59,.6);background:rgba(255,212,59,.12);color:#FFE9A8;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v384FlCfg{margin-top:10px;padding:11px 12px;border-radius:15px;background:rgba(255,255,255,.06);border:1.5px solid rgba(148,163,184,.35)}' +
        '.v384FlCfg[hidden]{display:none !important}' +
        '.v384FlCfg .v384FlCfgRow{display:flex;gap:8px;margin-bottom:8px}' +
        '.v384FlCfg label{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:3px;font-size:10.5px;font-weight:800;color:#94A3B8}' +
        '.v384FlCfg input[type="text"],.v384FlCfg input[type="datetime-local"]{width:100%;min-height:38px;padding:0 9px;border-radius:10px;border:1.5px solid rgba(255,255,255,.25);background:#0E1A30;color:#F1F5F9;font-family:inherit;font-size:12.5px;font-weight:800}' +
        '.v384FlCfg .v384FlCfgBtns{display:flex;gap:8px;flex-wrap:wrap;margin-top:4px}' +
        '.v384FlCfg button{flex:1 1 auto;min-height:38px;padding:0 12px;border-radius:11px;border:1.5px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);color:#E2E8F0;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v384FlCfg button.pri{border-color:#B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00}' +
        '.v384FlCfg .v384FlChk{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:800;color:#E2E8F0;margin:2px 0 6px}' +
        '.v384FlCfg .v384FlChk input{width:18px;height:18px;accent-color:#F59E0B}' +
        '.v384FlCfg .v384FlCfgHint{font-size:10.5px;font-weight:700;color:#94A3B8;line-height:1.4;margin:0 0 8px;word-break:keep-all}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function planeSvgPath() {
    return 'M0,-13 L3.2,-3.5 L12,2 L12,5 L3.2,2 L2.2,8.5 L5.5,11.5 L5.5,13.5 L0,11.5 L-5.5,13.5 L-5.5,11.5 L-2.2,8.5 L-3.2,2 L-12,5 L-12,2 L-3.2,-3.5 Z';
  }
  function ensureModal() {
    var m = el('v384FlightModal');
    if (m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v384FlightModal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v384FlTitle');
    m.innerHTML = '<div id="v384FlightCard">' +
      '<div class="v384FlHead"><b id="v384FlTitle"></b>' +
      '<button type="button" class="v384FlHbtn" id="v384CfgToggle"></button>' +
      '<button type="button" class="v384FlX" id="v384FlightClose">✕</button></div>' +
      '<div class="v384FlBody">' +
      '<div class="v384FlRoute" id="v384FlightRoute"></div>' +
      '<div class="v384FlMapWrap" id="v384FlMapWrap">' +
      '<svg id="v384FlightMap" viewBox="0 0 1000 500" preserveAspectRatio="xMidYMid meet" role="img" aria-label="flight map">' +
      '<g class="v384MapBg" id="v384MapBg"></g>' +
      '<path id="v384Night" d=""></path>' +
      '<polyline id="v384Route" points=""></polyline>' +
      '<g id="v384DepPin"><circle r="4"></circle></g>' +
      '<g id="v384ArrPin"><circle r="4"></circle></g>' +
      '<text id="v384DepTxt" class="v384FlPinTxt" text-anchor="middle"></text>' +
      '<text id="v384ArrTxt" class="v384FlPinTxt" text-anchor="middle"></text>' +
      '<g id="v384Plane"><path d="' + planeSvgPath() + '"></path></g>' +
      '</svg>' +
      '<div id="v384Overflight"></div>' +
      '</div>' +
      '<div class="v384FlHint" id="v384FlHint"></div>' +
      '<div class="v384FlBar" id="v384FlightBar">' +
      '<div class="v384FlCell"><small id="v384BarTimeLbl"></small><b id="v384BarTime"></b></div>' +
      '<div class="v384FlCell"><small id="v384BarPctLbl"></small><b id="v384BarPct"></b></div>' +
      '<div class="v384FlCell"><small id="v384BarDistLbl"></small><b id="v384BarDist"></b></div>' +
      '<div class="v384FlCell" id="v384BarStatusCell"><small id="v384BarStatusLbl"></small><b id="v384BarStatus"></b></div>' +
      '</div>' +
      '<div class="v384FlTakeoff" id="v384TakeoffBox"></div>' +
      '<div class="v384FlCache" id="v384FlightCache"></div>' +
      '<div class="v384FlCfg" id="v384FlightCfg" hidden>' +
      '<p class="v384FlCfgHint" id="v384CfgHint"></p>' +
      '<div class="v384FlCfgRow"><label><span id="v384CfgNoL"></span><input type="text" id="v384CfgNo" maxlength="8" autocomplete="off"></label>' +
      '<label><span id="v384CfgFromL"></span><input type="text" id="v384CfgFrom" maxlength="3" autocomplete="off"></label>' +
      '<label><span id="v384CfgToL"></span><input type="text" id="v384CfgTo" maxlength="3" autocomplete="off"></label></div>' +
      '<div class="v384FlCfgRow"><label><span id="v384CfgDepL"></span><input type="datetime-local" id="v384CfgDep"></label>' +
      '<label><span id="v384CfgArrL"></span><input type="datetime-local" id="v384CfgArr"></label></div>' +
      '<label class="v384FlChk"><input type="checkbox" id="v384CfgNight"><span id="v384CfgNightL"></span></label>' +
      '<div class="v384FlCfgBtns"><button type="button" class="pri" id="v384CfgSave"></button><button type="button" id="v384CfgTicket"></button><button type="button" id="v384CfgReset"></button></div>' +
      '</div>' +
      '</div></div>';
    (document.body || document.documentElement).appendChild(m);
    var bg = el('v384MapBg'); if (bg) bg.innerHTML = buildCountryPaths();
    m.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg) return;
        if (tg === m) { close(); return; }
        if (tg.closest('#v384FlightClose')) { ev.preventDefault(); close(); return; }
        if (tg.closest('#v384CfgToggle')) { ev.preventDefault(); toggleCfg(); return; }
        if (tg.closest('#v384TakeoffBtn')) { ev.preventDefault(); onTakeoffClick(); return; }
        if (tg.closest('#v384TakeoffEdit')) {
          ev.preventDefault();
          editMode = true;
          var stE = loadState(); var boxE = el('v384TakeoffBox');
          if (boxE) boxE.setAttribute('data-mode', '');
          var nowE = Date.now(); paintTakeoffBox(stE, positionNow(nowE), nowE);
          var inpE = el('v384TakeoffTime'); if (inpE && stE.takeoffAt) inpE.value = fmtLocalInput(stE.takeoffAt);
          return;
        }
        if (tg.closest('#v384TakeoffUndo')) { ev.preventDefault(); editMode = false; resetTakeoff(); paint(); return; }
        if (tg.closest('#v384CacheBtn')) { ev.preventDefault(); onCacheClick(); return; }
        if (tg.closest('#v384CfgSave')) { ev.preventDefault(); onCfgSave(); return; }
        if (tg.closest('#v384CfgTicket')) { ev.preventDefault(); onLoadTicketClick(); return; }
        if (tg.closest('#v384CfgReset')) { ev.preventDefault(); onResetClick(); return; }
      } catch (e) { }
    }, false);
    var nEl = el('v384CfgNight');
    if (nEl && nEl.addEventListener) nEl.addEventListener('change', function () { configure({ night: !!nEl.checked }); paint(); });
    return m;
  }
  function toggleCfg() {
    var c = el('v384FlightCfg'); if (!c) return;
    c.hidden = !c.hidden;
    if (!c.hidden) paintCfgValues();
  }
  function paintCfgValues() {
    var st = loadState();
    try {
      if (el('v384CfgNo')) el('v384CfgNo').value = st.flightNo || '';
      if (el('v384CfgFrom')) el('v384CfgFrom').value = st.from || '';
      if (el('v384CfgTo')) el('v384CfgTo').value = st.to || '';
      if (el('v384CfgDep')) el('v384CfgDep').value = st.departAt ? fmtLocalInput(st.departAt) : '';
      if (el('v384CfgArr')) el('v384CfgArr').value = st.arriveAt ? fmtLocalInput(st.arriveAt) : '';
      if (el('v384CfgNight')) el('v384CfgNight').checked = st.night !== false;
    } catch (e) { }
  }
  function paintLabels() {
    try {
      if (el('v384FlTitle')) el('v384FlTitle').textContent = L(T.title);
      if (el('v384CfgToggle')) el('v384CfgToggle').textContent = L(T.settings);
      if (el('v384FlightClose')) el('v384FlightClose').setAttribute('aria-label', L(T.close));
      if (el('v384BarTimeLbl')) el('v384BarTimeLbl').textContent = L(T.remaining);
      if (el('v384BarPctLbl')) el('v384BarPctLbl').textContent = L(T.progress);
      if (el('v384BarDistLbl')) el('v384BarDistLbl').textContent = L(T.distance);
      if (el('v384BarStatusLbl')) el('v384BarStatusLbl').textContent = L(T.statusLabel);
      if (el('v384CfgHint')) el('v384CfgHint').textContent = L(T.cfgHint);
      if (el('v384CfgNoL')) el('v384CfgNoL').textContent = L(T.cfgNo);
      if (el('v384CfgFromL')) el('v384CfgFromL').textContent = L(T.cfgFrom);
      if (el('v384CfgToL')) el('v384CfgToL').textContent = L(T.cfgTo);
      if (el('v384CfgDepL')) el('v384CfgDepL').textContent = L(T.cfgDep);
      if (el('v384CfgArrL')) el('v384CfgArrL').textContent = L(T.cfgArr);
      if (el('v384CfgNightL')) el('v384CfgNightL').textContent = L(T.cfgNight);
      if (el('v384CfgSave')) el('v384CfgSave').textContent = L(T.save);
      if (el('v384CfgTicket')) el('v384CfgTicket').textContent = L(T.loadTicket);
      if (el('v384CfgReset')) el('v384CfgReset').textContent = L(T.reset);
    } catch (e) { }
  }
  function onTakeoffClick() {
    var st = loadState();
    if (!st.from || !st.to) { toast(L(T.noFlight)); return; }
    var inp = el('v384TakeoffTime');
    var val = inp ? parseLocalInput(inp.value) : 0;
    editMode = false;
    recordTakeoff(val && val <= Date.now() + 300000 ? val : Date.now(), 'manual');
    paint();
  }
  function onCacheClick() {
    var st = loadState(); if (!st.flightNo) { toast(L(T.ticketNone)); return; }
    toast(L(T.cacheTitle) + ' …');
    fetchFlightInfo(st.flightNo).then(function (r) {
      if (r) toast(L(T.cacheSaved)); else toast(L(T.cacheFail));
      paint();
    });
  }
  function onCfgSave() {
    var from = (el('v384CfgFrom') || {}).value || '', to = (el('v384CfgTo') || {}).value || '';
    var dep = parseLocalInput((el('v384CfgDep') || {}).value || '');
    var arr = parseLocalInput((el('v384CfgArr') || {}).value || '');
    var no = (el('v384CfgNo') || {}).value || '';
    if (!parseAirportCode(from) || !parseAirportCode(to)) { toast(L(T.noFlight)); return; }
    var st = loadState(); var oldFrom = st.from, oldTo = st.to, oldDep = st.departAt;
    var next = configure({ flightNo: no, from: from, to: to, departAt: dep || Date.now() + 3600000, arriveAt: arr, night: (el('v384CfgNight') || {}).checked });
    if (next.from !== oldFrom || next.to !== oldTo || Math.abs((next.departAt || 0) - (oldDep || 0)) > 6 * 3600000) { resetTakeoff(); }
    toast(L(T.saved));
    paintCfgValues(); paint();
  }
  function onLoadTicketClick() {
    var st = loadFromTicket();
    if (!st) { toast(L(T.ticketNone)); return; }
    toast(L(T.ticketLoaded));
    paintCfgValues(); paint();
  }
  function onResetClick() {
    try { localStorage.removeItem(LS_STATE); } catch (e) { }
    toast(L(T.resetDone));
    paintCfgValues(); paint();
  }

  var mapBuilt = false;
  var editMode = false;
  function paintTakeoffBox(st, info, now) {
    var box = el('v384TakeoffBox'); if (!box) return;
    if (!st.from || !st.to) { box.innerHTML = ''; box.hidden = true; return; }
    box.hidden = false;
    if (!st.takeoffAt || editMode) {
      var val = (editMode && st.takeoffAt) ? st.takeoffAt : now;
      var html = '<div class="v384FlTakeRow">' +
        '<input type="datetime-local" id="v384TakeoffTime" value="' + esc(fmtLocalInput(val)) + '" aria-label="' + esc(L(T.takeoffRecorded)) + '">' +
        '<button type="button" id="v384TakeoffBtn">' + esc(L(T.takeoffBtn)) + '</button></div>' +
        '<p>' + esc(L(T.takeoffNote)) + '</p>';
      if (box.getAttribute('data-mode') !== 'pre') { box.setAttribute('data-mode', 'pre'); box.innerHTML = html; }
      else {
        var inp = el('v384TakeoffTime');
        if (inp && !inp.value) inp.value = fmtLocalInput(val);
      }
      return;
    }
    var src = st.takeoffSource === 'auto' ? L(T.takeoffAuto) : L(T.takeoffManual);
    box.setAttribute('data-mode', 'rec');
    box.innerHTML = '<div class="v384FlTakeRec">' + esc(L(T.takeoffRecorded)) + ' · ' + esc(fmtClock(st.takeoffAt)) + ' <span class="mode">' + esc(src) + '</span>' +
      '<button type="button" class="ghost" id="v384TakeoffEdit" style="flex:0 0 auto;min-height:32px;padding:0 12px">' + esc(L(T.takeoffBtn)) + ' ✎</button>' +
      '<button type="button" class="ghost" id="v384TakeoffUndo" style="flex:0 0 auto;min-height:32px;padding:0 12px">↺</button></div>' +
      '<p>' + esc(L(T.takeoffNote)) + '</p>';
  }
  function paintCacheBox(st) {
    var box = el('v384FlightCache'); if (!box) return;
    var info = cachedInfo(st.flightNo);
    var h = '<div class="v384FlCacheHead"><b class="v384FlCacheTtl">' + esc(L(T.cacheTitle)) + (st.flightNo ? ' · ' + esc(st.flightNo) : '') + '</b>' +
      '<button type="button" id="v384CacheBtn">' + esc(L(T.cacheSave)) + '</button></div>';
    if (!info) {
      h += '<div class="v384FlCacheMeta">' + esc(L(T.cacheNone)) + '</div>';
    } else {
      var sum = cacheSummaryText(info);
      h += '<div class="v384FlCacheStatus' + ((info.cancelled || info.diverted) ? ' cancel' : '') + '" id="v384CacheStatus">' + esc(sum) + '</div>';
      var meta = L(T.cacheAsOf).split('{d}').join(fmtDateTime(info.fetchedAt));
      if (info.depScheduledMs) meta += ' · ' + esc(fmtClock(info.depScheduledMs)) + (info.depEstimatedMs && info.depEstimatedMs !== info.depScheduledMs ? ' → ' + esc(fmtClock(info.depEstimatedMs)) : '');
      if (info.arrScheduledMs) meta += ' → ' + esc(fmtClock(info.arrScheduledMs)) + (info.arrEstimatedMs && info.arrEstimatedMs !== info.arrScheduledMs ? ' → ' + esc(fmtClock(info.arrEstimatedMs)) : '');
      h += '<div class="v384FlCacheMeta" id="v384CacheMeta">' + meta + '</div>';
    }
    if (box.getAttribute('data-sig') !== h) { box.setAttribute('data-sig', h); box.innerHTML = h; }
  }
  function paint() {
    if (!isOpen()) return;
    var st = loadState(); var now = Date.now();
    paintLabels();
    var info = positionNow(now);
    var route = el('v384FlightRoute'); if (route) {
      var dep = airportInfo(st.from), arr = airportInfo(st.to);
      var phTxt = info.phase === 'idle' ? L(T.phaseIdle) : (info.phase === 'preflight' ? L(T.phasePre) : (info.phase === 'landed' ? L(T.phaseLand) : L(T.phaseAir)));
      var h = '';
      if (st.flightNo) h += '<span class="v384FlNo">' + esc(st.flightNo) + '</span>';
      if (dep && arr) h += '<b>' + esc(st.from) + ' ' + esc(dep.name) + ' → ' + esc(st.to) + ' ' + esc(arr.name) + '</b>';
      else h += '<b>' + esc(L(T.title)) + '</b>';
      h += '<span class="v384FlPhase ' + esc(info.phase) + '" id="v384FlightPhase">' + esc(phTxt) + '</span>';
      if (route.getAttribute('data-sig') !== h) { route.setAttribute('data-sig', h); route.innerHTML = h; }
    }
    var hint = el('v384FlHint');
    if (hint) { if (!dep || !arr) { hint.style.display = ''; hint.textContent = L(T.phaseIdle); } else hint.style.display = 'none'; }
    var mapWrap = el('v384FlMapWrap');
    if (mapWrap) mapWrap.style.display = (!dep || !arr) ? 'none' : '';
    if (dep && arr) {
      var map = el('v384FlightMap');
      /* 노선 폴리라인 (32점) */
      var pts = [], minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
      for (var i = 0; i <= 32; i++) {
        var p = interpolateGC(dep, arr, i / 32);
        var xy = latLngToXY(p.lat, p.lng);
        pts.push(Math.round(xy.x * 10) / 10 + ',' + Math.round(xy.y * 10) / 10);
        if (xy.x < minX) minX = xy.x; if (xy.x > maxX) maxX = xy.x;
        if (xy.y < minY) minY = xy.y; if (xy.y > maxY) maxY = xy.y;
      }
      var pl = el('v384Route'); if (pl) pl.setAttribute('points', pts.join(' '));
      /* viewBox — 노선이 들어오게 여유 있게 */
      var vw = Math.max(maxX - minX, 90), vh = Math.max(maxY - minY, 45);
      var pad = Math.max(vw, vh * 2) * 0.28;
      var vbW = vw + pad * 2, vbH = Math.max(vh + pad * 2, vbW / 2);
      var vbX = (minX + maxX) / 2 - vbW / 2, vbY = (minY + maxY) / 2 - vbH / 2;
      if (map) map.setAttribute('viewBox', [vbX.toFixed(1), vbY.toFixed(1), vbW.toFixed(1), vbH.toFixed(1)].join(' '));
      /* 비행기 */
      var curXY = latLngToXY(info.lat, info.lng);
      var plane = el('v384Plane');
      if (plane) {
        var psc = Math.max(0.6, Math.min(3.4, vbW / 1000 * 2.6));
        plane.setAttribute('transform', 'translate(' + curXY.x.toFixed(1) + ' ' + curXY.y.toFixed(1) + ') rotate(' + info.heading.toFixed(1) + ') scale(' + psc.toFixed(2) + ')');
      }
      var dxy = latLngToXY(dep.lat, dep.lng), axy = latLngToXY(arr.lat, arr.lng);
      var dp = el('v384DepPin'), ap = el('v384ArrPin');
      if (dp) dp.setAttribute('transform', 'translate(' + dxy.x.toFixed(1) + ' ' + dxy.y.toFixed(1) + ')');
      if (ap) ap.setAttribute('transform', 'translate(' + axy.x.toFixed(1) + ' ' + axy.y.toFixed(1) + ')');
      var dt = el('v384DepTxt'), at = el('v384ArrTxt');
      var fs = Math.max(9, vbW / 38);
      if (dt) { dt.setAttribute('x', dxy.x.toFixed(1)); dt.setAttribute('y', (dxy.y - 7 - fs * 0.5).toFixed(1)); dt.setAttribute('font-size', fs.toFixed(1)); dt.textContent = st.from; }
      if (at) { at.setAttribute('x', axy.x.toFixed(1)); at.setAttribute('y', (axy.y - 7 - fs * 0.5).toFixed(1)); at.setAttribute('font-size', fs.toFixed(1)); at.textContent = st.to; }
      /* 낮/밤 종단선 */
      var night = el('v384Night');
      if (night) {
        if (st.night !== false) { var np = nightPolygon(now); night.setAttribute('d', np.path); night.style.display = ''; }
        else { night.style.display = 'none'; }
      }
      /* 상공 국가 라벨 + 해당 국가 강조 */
      var ov = el('v384Overflight');
      var ovTxt = (info.phase === 'preflight' || info.phase === 'idle') ? '' : (info.overflight && info.overflight.text ? info.overflight.text : '');
      if (ov) { if (ov.textContent !== ovTxt) ov.textContent = ovTxt; ov.style.display = ovTxt ? '' : 'none'; }
      var ccOn = (info.phase === 'preflight' || info.phase === 'idle') ? '' : (info.overflight && info.overflight.cc ? info.overflight.cc : '');
      var oldOn = qsa('#v384MapBg path.on');
      for (var oi = 0; oi < oldOn.length; oi++) oldOn[oi].classList.remove('on');
      if (ccOn) { var pth = qs('#v384MapBg path[data-v384-cc="' + ccOn + '"]'); if (pth && pth.classList) pth.classList.add('on'); }
      /* 하단 바 */
      if (el('v384BarTime')) el('v384BarTime').textContent = info.phase === 'landed' ? L(T.phaseLand) : fmtDur(info.remainMin);
      if (el('v384BarPct')) el('v384BarPct').textContent = Math.round(Math.max(0, Math.min(100, info.progressPct))) + '%';
      if (el('v384BarDist')) el('v384BarDist').textContent = t('kmUnit', { n: Math.round(info.remainKm).toLocaleString('en-US') });
      var bs = el('v384BarStatus'), bc = el('v384BarStatusCell');
      if (bs) bs.textContent = info.statusText;
      if (bc) { bc.classList.toggle('gps', info.statusKey === 'gps'); bc.classList.toggle('time', info.statusKey === 'time'); }
    }
    paintTakeoffBox(st, info, now);
    paintCacheBox(st);
  }

  /* =====================================================================
     열기 · 닫기 · 타이머 · 위치 감시
     ===================================================================== */
  var timer = 0, watchId = null, geoWatch = false, opened = false;
  function isOpen() { try { var m = el('v384FlightModal'); return !!(m && !m.hidden); } catch (e) { return false; } }
  function startGeoWatch() {
    if (geoWatch) return false;
    try {
      if (!navigator || !navigator.geolocation || typeof navigator.geolocation.watchPosition !== 'function') return false;
      geoWatch = true;
      watchId = navigator.geolocation.watchPosition(function (pos) {
        try {
          var c = pos.coords || {};
          var sp = (c.speed != null && isFinite(c.speed)) ? Number(c.speed) * 3.6 : 0;
          geoUpdate(c.latitude, c.longitude, sp, c.accuracy, pos.timestamp || Date.now());
          paint();
        } catch (e0) { }
      }, function () { }, { enableHighAccuracy: true, maximumAge: 2000, timeout: 15000 });
      return true;
    } catch (e) { return false; }
  }
  function stopGeoWatch() {
    try { if (watchId != null && navigator && navigator.geolocation && navigator.geolocation.clearWatch) navigator.geolocation.clearWatch(watchId); } catch (e) { }
    watchId = null; geoWatch = false;
  }
  function open() {
    injectCss();
    var m = ensureModal();
    var st = loadState();
    if (!st.from || !st.to) {
      var loaded = loadFromTicket();
      if (loaded) st = loaded;
    }
    m.hidden = false; opened = true;
    editMode = false;
    mapBuilt = true;
    paintCfgValues();
    paint();
    if (!timer) { try { timer = setInterval(function () { try { if (!isOpen()) return; paint(); } catch (e0) { } }, 1000); } catch (e1) { } }
    try { startGeoWatch(); } catch (e2) { }
    /* 탑승 전(온라인)일 때 지연·결항 최신 정보를 조용히 미리 저장 */
    try {
      var st2 = loadState();
      var online = (typeof navigator === 'undefined') || navigator.onLine !== false;
      if (st2.flightNo && online) fetchFlightInfo(st2.flightNo).then(function () { try { if (isOpen()) paint(); } catch (e3) { } }, function () { });
    } catch (e4) { }
    return true;
  }
  function close() {
    var m = el('v384FlightModal'); if (m) m.hidden = true;
    opened = false;
    if (timer) { try { clearInterval(timer); } catch (e0) { } timer = 0; }
    stopGeoWatch();
    return true;
  }

  /* =====================================================================
     init — 여행 비서 「여행 중」 폴더에 기내 모니터 항목 추가
     ===================================================================== */
  function hookTripFolder() {
    try {
      if (window.__v384TripHook) return false;
      var orig = window.jb356SheetItems;
      if (typeof orig !== 'function') return false;
      window.__v384TripHook = true;
      window.jb356SheetItems = function (defId) {
        var arr = orig.apply(this, arguments);
        if (defId === 'v356TripFolder' && arr && arr.length) {
          var has = false;
          for (var i = 0; i < arr.length; i++) { if (arr[i] && arr[i].id === 'inflightMonitor') has = true; }
          if (!has) arr.push({ id: 'inflightMonitor', ico: '✈️', lab: L(T.title), run: function () { try { return open(); } catch (e) { return false; } } });
        }
        return arr;
      };
      return true;
    } catch (e) { return false; }
  }
  var inited = false;
  function init() {
    if (inited) return; inited = true;
    try { injectCss(); } catch (e0) { }
    try { hookTripFolder(); } catch (e1) { }
    try { setTimeout(function () { try { hookTripFolder(); } catch (e) { } }, 800); } catch (e2) { }
    try {
      document.addEventListener('keydown', function (ev) {
        try { if (ev && (ev.key === 'Escape' || ev.keyCode === 27) && isOpen()) close(); } catch (e) { }
      }, true);
    } catch (e3) { }

  }

  window.jb384Flight = {
    version: VERSION, T: T, t: t,
    AIRPORTS: AIRPORTS, TAKEOFF_RADIUS_KM: TAKEOFF_RADIUS_KM, TAKEOFF_SPEED_KMH: TAKEOFF_SPEED_KMH, GPS_FRESH_MS: GPS_FRESH_MS,
    LS_STATE: LS_STATE, LS_INFO: LS_INFO,
    haversineKm: haversineKm, initialBearing: initialBearing, interpolateGC: interpolateGC,
    estimateDurationMin: estimateDurationMin, airportInfo: airportInfo, parseAirportCode: parseAirportCode,
    loadState: loadState, configure: configure, loadFromTicket: loadFromTicket,
    detectTakeoff: detectTakeoff, geoUpdate: geoUpdate, recordTakeoff: recordTakeoff, resetTakeoff: resetTakeoff,
    positionNow: positionNow, overflightFor: overflightFor, nightPolygon: nightPolygon,
    cachedInfo: cachedInfo, fetchFlightInfo: fetchFlightInfo, cacheSummaryText: cacheSummaryText,
    buildCountryPaths: buildCountryPaths, fmtDur: fmtDur,
    open: open, close: close, isOpen: isOpen, paint: paint,
    _geo: function (lat, lng, kmh, acc) { var st = geoUpdate(lat, lng, kmh, acc); try { if (isOpen()) paint(); } catch (e) { } return st; }
  };

  try {
    if (typeof document === 'undefined') { /* 단독 실행 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
