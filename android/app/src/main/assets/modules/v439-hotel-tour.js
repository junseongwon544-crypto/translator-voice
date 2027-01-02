/* =====================================================================
   v439 June bee (1.0.239 / 439) — 앱 정리 + 공통 오너 UX + 호텔 아고다형 완성 + 투어 달력·POS
   ---------------------------------------------------------------------
   A. 앱 정리
        ① 상단 노란 바(#v361StatusSlot) → 4.5초 일시 배너 (v361-status-slot.js 직접 수정)
        ② 첫 화면 특가(#v420FirstDeal) → 항공 특가 전용 원복 (v420-ux.js firstSlides)
        ③ 눈·비 날씨 효과(v358-weather-fx.js) 기본 OFF · 설정에서 켜기 유지
        ④ 홈 부가 기능 더보기 접기 — AI 튜터 · 여행 일기(일기 스튜디오)를 #v439MoreBox 로 접고
           [더보기] #v439MoreCell 로 펼침 · 동행·번개(#v276IcoMeet)는 전면 유지
   B. 공통 오너 UX · 버그
        ⑤ 3. 시간표 브레이크 타임 박스 ↔ 시간대 만들기 박스 분리 · 줄바꿈 1줄 (v381-booking.js · CSS)
        ⑥ 3. 시간표 다중 선택 시 selectedDate 자동 지정(편집창 항상 열림) · 섹션명 변경 보존
        ⑦ 업종별 스캔 버튼 문구 4종(7개 국어) — 파싱 엔진 v411-owner-ai.js 무수정
        ⑧ Enter → 다음 보이는 한 줄 입력칸 자동 포커스(enterkeyhint=next) · textarea 유지
        ⑨ 4대 운영 오버레이 공통 [← 뒤로] [제목] [× 닫기] 헤더 + 하단 [닫기] [저장하기] 바
        ⑩ 예약 완료/종료 → BeeChat 자동 후기 요청 메시지([[JB439REVIEW]]) + [후기 작성하기] 버튼
   C. 호텔 최종 아고다형 완성
        ⑪ 1. 기본 정보: 편의시설 체크 칩 10종 · 체크인 15:00 / 체크아웃 11:00 기본값 ·
           얼리/레이트 체크인 정책(불가/가능(무료)/가능(추가금) + 기준 시간)
        ⑫ 2. 섹션·품목 초슬림화: [객실 보드|주간 달력|체크인 QR] + 스캔 + 할인 적용 + 저장·다음 단계만
        ⑬ 객실 보드 일원화: 타입별 사진·스펙/옵션 칩·기본 1박(조식 미포함)·조식 포함 차액·무료 취소/후지불 ·
           [+ 동 추가](동별 호수 중복 관리) · 반일 숙박(데이유즈/0.5박) 체크 시 이용 시간·반일 요금
        ⑭ 3. 객실·요금 달력(타입별 총 방 수·날짜별 잔여·1박 요금 덮어쓰기·마감·드래그 일괄/개별)
        ⑮ 호텔 POS 전용 저장소(고객 페이지·객실 섹션 미노출) · POS 결제 연동(객실·박수·인원·조식·숙박료·
           얼리/레이트 추가금·디파짓 수령/반환/차감·추가 과금·체크아웃 영수증) · POS 예약 탭(체크인~아웃 달력·
           남은 방 카드·오늘 빈 방 1탭 체크인) · 예약 현황 방문 대기 [레이트 시간 (+추가금)] 배지
   D. 투어·액티비티
        ⑯ 3. 출발·회차 달력 — 10~19시·브레이크 타임 숨김 · 출발 회차 + 회차별 정원 + 드래그 일괄 마감/휴무 +
           특정 날짜 개별 마감/요금 수정
        ⑰ 투어 POS — 회차별 인원(성인/아동) · 픽업 배차 · 바우처 QR 체크인 · 기상악화/취소 처리
   · ES5 · index.html 무증가 — v347-gems v439-loader 가 맨 뒤에서 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || window.jb439) return;
  var VERSION = 439;
  var L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_MORE = 'jb439_more_open_v1';
  var LS_HBASIC = 'jb439_hotel_basic_v1';
  var LS_TOURSCHED = 'jb439_tour_sched_v1';
  var LS_REVIEW = 'jb439_review_sent_v1';
  var LS_DEPOSIT = 'jb439_deposits_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function trimStr(s) { return String(s == null ? '' : s).replace(/^\s+|\s+$/g, ''); }
  function num(v) { var n = Number(v); return isFinite(n) ? n : 0; }
  function comma(n) { var v = Math.round(num(n)); var s = String(Math.abs(v)); var o = ''; while (s.length > 3) { o = ',' + s.slice(-3) + o; s = s.slice(0, -3); } return (v < 0 ? '-' : '') + s + o; }
  function pad2(n) { n = Number(n) || 0; return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function todayStr() { return iso(new Date()); }
  function parseD(s) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s || '')); if (!m) { var t = todayStr().split('-'); return new Date(Number(t[0]), Number(t[1]) - 1, Number(t[2])); } return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])); }
  function addDaysStr(s, n) { var d = parseD(s); return iso(new Date(d.getFullYear(), d.getMonth(), d.getDate() + Number(n || 0))); }
  function mdStr(s) { var d = parseD(s); return (d.getMonth() + 1) + '/' + d.getDate(); }
  function validDate(s) { return /^\d{4}-\d{2}-\d{2}$/.test(String(s || '')); }
  function daysBetween(a, b) { if (!validDate(a) || !validDate(b)) return 1; var ms = parseD(b).getTime() - parseD(a).getTime(); var n = Math.round(ms / 86400000); return n > 0 ? n : 1; }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function G429() { try { return window.jb429Hotel || null; } catch (e) { return null; } }
  function G430() { try { return window.jb430Tour || null; } catch (e) { return null; } }
  function G438() { try { return window.jb438Front || null; } catch (e) { return null; } }
  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (L7.indexOf(l) < 0) l = 'en';
    return l;
  }
  function pick(row) { if (!row) return ''; return String(row[lang()] || row.en || row.ko || ''); }
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function lsObj(k) { try { var o = JSON.parse(localStorage.getItem(k) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; } }
  function visible(n) {
    try { if (!n || n.hidden) return false; var cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return false; var r = n.getBoundingClientRect(); return r.width > 0 && r.height > 0; } catch (e) { return false; }
  }
  function ownerState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function ownerOpen() { try { var m = el('v381OwnerModal'); return !!(m && !m.hidden); } catch (e) { return false; } }
  function posOpen() { try { var p = el('v417Pos'); return !!(p && !p.hidden); } catch (e) { return false; } }
  function platOwner() {
    try { if (G438() && typeof G438().platform === 'function') return String(G438().platform() || 'massage'); } catch (e0) { }
    try {
      var O = ownerState(); var c = String((O && O.form && O.form.category) || '');
      if (/hotel|stay|inn|resort|호텔|숙박/i.test(c)) return 'hotel';
      if (/tour|activity|투어/i.test(c)) return 'tour';
      if (/food|rest|cafe|식당|카페/i.test(c)) return 'food';
    } catch (e1) { }
    return 'massage';
  }
  function platPos() {
    try { if (G438() && typeof G438().platformPos === 'function') return String(G438().platformPos() || 'massage'); } catch (e0) { }
    return platOwner();
  }
  function isHotelMode() { try { return !!(window.jb429Hotel && window.jb429Hotel.isHotel()); } catch (e) { return platOwner() === 'hotel'; } }
  function isTourMode() { try { return !!(window.jb430Tour && window.jb430Tour.isTour()); } catch (e) { return platOwner() === 'tour'; } }

  /* =====================================================================
     7개 국어 문구 (v439 신규)
     ===================================================================== */
  var T = {
    more: { ko: '더보기', en: 'More', ja: 'もっと見る', zh: '更多', th: 'เพิ่มเติม', vi: 'Thêm', es: 'Más', ru:'Более' },
    hotelBasicHead: { ko: '호텔 편의시설 · 체크인 정책', en: 'Hotel amenities · check-in policy', ja: 'ホテル設備・チェックイン規定', zh: '酒店设施·入住政策', th: 'สิ่งอำนวยความสะดวก·นโยบายเช็กอิน', vi: 'Tiện nghi khách sạn·chính sách nhận phòng', es: 'Servicios del hotel·política de entrada', ru:'Удобства в отеле · правила регистрации заезда' },
    amenWi: { ko: '무료 Wi-Fi', en: 'Free Wi-Fi', ja: '無料Wi-Fi', zh: '免费Wi-Fi', th: 'Wi-Fi ฟรี', vi: 'Wi-Fi miễn phí', es: 'Wi-Fi gratis', ru:'Бесплатный Wi-Fi' },
    amenPool: { ko: '수영장', en: 'Pool', ja: 'プール', zh: '泳池', th: 'สระว่ายน้ำ', vi: 'Hồ bơi', es: 'Piscina', ru:'Бассейн' },
    amenFront: { ko: '24시간 프런트', en: '24h front desk', ja: '24時間フロント', zh: '24小时前台', th: 'ฟรอนต์ 24 ชม.', vi: 'Lễ tân 24h', es: 'Recepción 24h', ru:'24-часовая стойка регистрации' },
    amenFit: { ko: '피트니스', en: 'Fitness', ja: 'フィットネス', zh: '健身房', th: 'ฟิตเนส', vi: 'Phòng gym', es: 'Gimnasio', ru:'Фитнес' },
    amenPark: { ko: '주차', en: 'Parking', ja: '駐車場', zh: '停车场', th: 'ที่จอดรถ', vi: 'Bãi đỗ xe', es: 'Aparcamiento', ru:'Стоянка' },
    amenLug: { ko: '짐 보관', en: 'Luggage storage', ja: '荷物預かり', zh: '行李寄存', th: 'ฝากกระเป๋า', vi: 'Gửi hành lý', es: 'Consigna de equipaje', ru:'Камера хранения багажа' },
    amenBal: { ko: '발코니/테라스', en: 'Balcony/terrace', ja: 'バルコニー/テラス', zh: '阳台/露台', th: 'ระเบียง/เฉลียง', vi: 'Ban công/sân hiên', es: 'Balcón/terraza', ru:'Балкон/терраса' },
    amenGarden: { ko: '정원', en: 'Garden', ja: '庭園', zh: '花园', th: 'สวน', vi: 'Vườn', es: 'Jardín', ru:'Сад' },
    amenShuttle: { ko: '공항 셔틀', en: 'Airport shuttle', ja: '空港シャトル', zh: '机场接送', th: 'รถรับส่งสนามบิน', vi: 'Xe đưa đón sân bay', es: 'Traslado aeropuerto', ru:'Трансфер в аэропорт' },
    amenRest: { ko: '레스토랑', en: 'Restaurant', ja: 'レストラン', zh: '餐厅', th: 'ร้านอาหาร', vi: 'Nhà hàng', es: 'Restaurante', ru:'Ресторан' },
    checkInT: { ko: '체크인', en: 'Check-in', ja: 'チェックイン', zh: '入住', th: 'เช็กอิน', vi: 'Nhận phòng', es: 'Entrada', ru:'Регистрироваться' },
    checkOutT: { ko: '체크아웃', en: 'Check-out', ja: 'チェックアウト', zh: '退房', th: 'เช็กเอาต์', vi: 'Trả phòng', es: 'Salida', ru:'Проверить' },
    earlyL: { ko: '얼리 체크인', en: 'Early check-in', ja: 'アーリーチェックイン', zh: '提前入住', th: 'เช็กอินก่อนเวลา', vi: 'Nhận phòng sớm', es: 'Entrada anticipada', ru:'Ранний заезд' },
    lateL: { ko: '레이트 체크인', en: 'Late check-in', ja: 'レイトチェックイン', zh: '延迟入住', th: 'เช็กอินสาย', vi: 'Nhận phòng muộn', es: 'Entrada tardía', ru:'Поздний заезд' },
    baseTimeL: { ko: '기준 시간', en: 'From', ja: '基準時刻', zh: '基准时间', th: 'เวลา 기준', vi: 'Từ', es: 'Desde', ru:'От' },
    pNo: { ko: '불가', en: 'Not allowed', ja: '不可', zh: '不可', th: 'ไม่ได้', vi: 'Không', es: 'No', ru:'Не разрешено' },
    pFree: { ko: '가능(무료)', en: 'Available (free)', ja: '可能（無料）', zh: '可以（免费）', th: 'ได้ (ฟรี)', vi: 'Có (miễn phí)', es: 'Sí (gratis)', ru:'Доступно (бесплатно)' },
    pPaid: { ko: '가능(추가금)', en: 'Available (fee)', ja: '可能（追加料金）', zh: '可以（收费）', th: 'ได้ (มีค่าใช้จ่าย)', vi: 'Có (phụ phí)', es: 'Sí (de pago)', ru:'Доступно (платно)' },
    slimNote: { ko: '객실 사진·스펙·요금은 위 [객실 보드]에서 설정해요 · 할인 적용과 스캔만 여기서 관리해요', en: 'Set room photos, specs and rates in [Rooms] above · only discounts and scan are managed here', ja: '客室の写真・仕様・料金は上の[客室ボード]で設定します · 割引とスキャンのみここで管理します', zh: '客房照片·规格·房价在上方[客房看板]设置 · 这里只管理折扣和扫描', th: 'ตั้งค่ารูป ข้อมูล และราคาห้องที่ [บอร์ดห้อง] ด้านบน · จัดการเฉพาะส่วนลดและสแกนที่นี่', vi: 'Đặt ảnh, thông số và giá phòng ở [Bảng phòng] phía trên · ở đây chỉ quản lý giảm giá và quét', es: 'Configura fotos, detalles y tarifas en [Habitaciones] arriba · aquí solo descuentos y escaneo', ru:'Установите фотографии номеров, характеристики и цены в разделе [Номера] выше · здесь можно управлять только скидками и сканами.' },
    calHint: { ko: '날짜를 끌어 여러 날을 한 번에 선택 · 1박 요금 덮어쓰기 · 마감(방 막기) · 하루만 콕 찍어 개별 적용', en: 'Drag across dates to select several · override nightly rate · block rooms · tap one day for a single change', ja: '日付をドラッグして複数選択 · 1泊料金を上書き · 締切（部屋ブロック）· 1日だけ個別に適用', zh: '拖动日期可一次多选 · 覆盖每晚房价 · 停售（锁房）· 点一天单独设置', th: 'ลากวันที่เพื่อเลือกหลายวัน · เขียนทับราคาต่อคืน · ปิดห้อง · แตะวันเดียวเพื่อตั้งแยก', vi: 'Kéo qua các ngày để chọn nhiều ngày · ghi đè giá mỗi đêm · khóa phòng · chạm một ngày để đặt riêng', es: 'Arrastra fechas para elegir varias · sobrescribe tarifa por noche · cierra habitaciones · toca un día para cambio individual', ru:'Перетаскивайте даты, чтобы выбрать несколько · отменить ночную ставку · заблокировать номера · коснитесь одного дня, чтобы внести одно изменение' },
    calTotalEdit: { ko: '총 방 수', en: 'Total rooms', ja: '総客室数', zh: '总房数', th: 'จำนวนห้องทั้งหมด', vi: 'Tổng số phòng', es: 'Total habitaciones', ru:'Всего номеров' },
    cal3Hotel: { ko: '3. 객실·요금 달력', en: '3. Room & rate calendar', ja: '3. 客室・料金カレンダー', zh: '3. 客房·房价日历', th: '3. ปฏิทินห้อง·ราคา', vi: '3. Lịch phòng·giá', es: '3. Calendario habitaciones·tarifas', ru:'3. Календарь номеров и тарифов' },
    cal3Tour: { ko: '3. 출발·회차 달력', en: '3. Departure calendar', ja: '3. 出発・回次カレンダー', zh: '3. 出发·班次日历', th: '3. ปฏิทินรอบออกเดินทาง', vi: '3. Lịch khởi hành·chuyến', es: '3. Calendario de salidas', ru:'3. Календарь выездов' },
    tab3Old: { ko: '3. 시간표', en: '3. Schedule', ja: '3. 時間割', zh: '3. 时间表', th: '3. ตารางเวลา', vi: '3. Lịch trình', es: '3. Horario', ru:'3. Расписание' },
    prevW: { ko: '◀ 이전 주', en: '◀ Prev week', ja: '◀ 前の週', zh: '◀ 上周', th: '◀ สัปดาห์ก่อน', vi: '◀ Tuần trước', es: '◀ Semana ant.', ru:'◀ Предыдущая неделя' },
    nextW: { ko: '다음 주 ▶', en: 'Next week ▶', ja: '次の週 ▶', zh: '下周 ▶', th: 'สัปดาห์หน้า ▶', vi: 'Tuần sau ▶', es: 'Semana sig. ▶', ru:'Semana sig. ▶' },
    todayB: { ko: '오늘', en: 'Today', ja: '今日', zh: '今天', th: 'วันนี้', vi: 'Hôm nay', es: 'Hoy', ru:'Сегодня' },
    totalN: { ko: '총 {n}방', en: 'Total {n}', ja: '全{n}室', zh: '共{n}间', th: 'ทั้งหมด {n}', vi: 'Tổng {n}', es: 'Total {n}', ru:'Total {n}' },
    remainN: { ko: '잔여 {n}', en: '{n} left', ja: '残り{n}', zh: '余{n}', th: 'ว่าง {n}', vi: 'Còn {n}', es: 'Quedan {n}', ru:'{n} осталось' },
    closedB: { ko: '마감', en: 'Closed', ja: '締切', zh: '停售', th: 'ปิด', vi: 'Đóng', es: 'Cerrado', ru:'Закрыто' },
    selDays: { ko: '{n}일 선택', en: '{n} days', ja: '{n}日選択', zh: '已选{n}天', th: 'เลือก {n} วัน', vi: 'Chọn {n} ngày', es: '{n} días', ru:'{n} дней' },
    overrideRate: { ko: '1박 요금 덮어쓰기', en: 'Override nightly rate', ja: '1泊料金を上書き', zh: '覆盖每晚房价', th: 'เขียนทับราคาต่อคืน', vi: 'Ghi đè giá mỗi đêm', es: 'Sobrescribir tarifa', ru:'Переопределить ночную ставку' },
    applyRate: { ko: '요금 적용', en: 'Apply', ja: '適用', zh: '应用', th: 'ใช้ราคา', vi: 'Áp dụng', es: 'Aplicar', ru:'Применять' },
    blockB: { ko: '마감(방 막기)', en: 'Block', ja: '締切', zh: '停售', th: 'ปิดห้อง', vi: 'Khóa', es: 'Cerrar', ru:'Блокировать' },
    unblockB: { ko: '마감 해제', en: 'Unblock', ja: '解除', zh: '解除', th: 'เปิดห้อง', vi: 'Mở khóa', es: 'Reabrir', ru:'Разблокировать' },
    resetRate: { ko: '요금 원래대로', en: 'Reset rate', ja: '料金を戻す', zh: '恢复原价', th: 'รีเซ็ตราคา', vi: 'Đặt lại giá', es: 'Restablecer', ru:'Сбросить ставку' },
    cancelB: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    backB: { ko: '뒤로', en: 'Back', ja: '戻る', zh: '返回', th: 'ย้อนกลับ', vi: 'Quay lại', es: 'Atrás', ru:'Назад' },
    closeB: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    saveB: { ko: '저장하기', en: 'Save', ja: '保存する', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    reviewAsk: { ko: '이용해 주셔서 감사합니다. 이용은 어떠셨나요? 후기를 남겨 주세요.', en: 'Thank you for visiting. How was your experience? Please leave a review.', ja: 'ご利用ありがとうございました。いかがでしたか？レビューをお願いします。', zh: '感谢您的光临。体验如何？请留下评价。', th: 'ขอบคุณที่มาใช้บริการ รู้สึกอย่างไรบ้าง? กรุณาเขียนรีวิว', vi: 'Cảm ơn bạn đã ghé. Trải nghiệm thế nào? Hãy để lại đánh giá.', es: 'Gracias por su visita. ¿Qué tal la experiencia? Déjenos una reseña.', ru:'Спасибо за посещение. Как прошел ваш опыт? Пожалуйста, оставьте отзыв.' },
    reviewBtn: { ko: '후기 작성하기', en: 'Write a review', ja: 'レビューを書く', zh: '写评价', th: 'เขียนรีวิว', vi: 'Viết đánh giá', es: 'Escribir reseña', ru:'Написать отзыв' },
    posOnlyHead: { ko: 'POS 전용 항목 · 고객 화면에 안 보여요', en: 'POS-only items · hidden from guests', ja: 'POS専用項目・お客様画面には表示されません', zh: 'POS专用项目·顾客端不显示', th: 'รายการเฉพาะ POS · ไม่แสดงให้ลูกค้าเห็น', vi: 'Mục chỉ dành cho POS · khách không thấy', es: 'Artículos solo POS · ocultos al huésped', ru:'Товары только для POS · скрыты от гостей' },
    manualB: { ko: '직접입력', en: 'Manual', ja: '直接入力', zh: '直接输入', th: 'พิมพ์เอง', vi: 'Nhập tay', es: 'Manual', ru:'Руководство' },
    stayHead: { ko: '투숙 정보 불러옴', en: 'Stay loaded', ja: '滞在情報を読み込み', zh: '已载入住宿信息', th: 'โหลดข้อมูลเข้าพักแล้ว', vi: 'Đã tải thông tin lưu trú', es: 'Estancia cargada', ru:'Оставайтесь загруженными' },
    roomNoL: { ko: '객실', en: 'Room', ja: '客室', zh: '客房', th: 'ห้อง', vi: 'Phòng', es: 'Habitación', ru:'Комната' },
    nightsL: { ko: '박수', en: 'Nights', ja: '泊数', zh: '晚数', th: 'คืน', vi: 'Đêm', es: 'Noches', ru:'Ночи' },
    guestsL: { ko: '인원', en: 'Guests', ja: '人数', zh: '人数', th: 'จำนวนคน', vi: 'Khách', es: 'Huéspedes', ru:'Гости' },
    bfL: { ko: '조식', en: 'Breakfast', ja: '朝食', zh: '早餐', th: 'อาหารเช้า', vi: 'Bữa sáng', es: 'Desayuno', ru:'Завтрак' },
    roomRateL: { ko: '객실 요금', en: 'Room rate', ja: '室料', zh: '房费', th: 'ค่าห้อง', vi: 'Tiền phòng', es: 'Tarifa habitación', ru:'Стоимость номера' },
    earlyFeeL: { ko: '얼리 체크인 (+추가금)', en: 'Early check-in (+fee)', ja: 'アーリーチェックイン（+追加料金）', zh: '提前入住（+收费）', th: 'เช็กอินก่อนเวลา (+ค่าใช้จ่าย)', vi: 'Nhận sớm (+phí)', es: 'Entrada anticipada (+cargo)', ru:'Ранний заезд (+плата)' },
    lateFeeL: { ko: '레이트 체크인 (+추가금)', en: 'Late check-in (+fee)', ja: 'レイトチェックイン（+追加料金）', zh: '延迟入住（+收费）', th: 'เช็กอินสาย (+ค่าใช้จ่าย)', vi: 'Nhận muộn (+phí)', es: 'Entrada tardía (+cargo)', ru:'Поздний заезд (+плата)' },
    depositL: { ko: '디파짓(보증금)', en: 'Deposit', ja: 'デポジット（保証金）', zh: '押金', th: 'เงินมัดจำ', vi: 'Tiền đặt cọc', es: 'Depósito', ru:'Депозит' },
    depTake: { ko: '디파짓 수령', en: 'Collect deposit', ja: 'デポジット受領', zh: '收取押金', th: 'รับมัดจำ', vi: 'Thu cọc', es: 'Cobrar depósito', ru:'Собрать депозит' },
    depReturn: { ko: '반환', en: 'Return', ja: '返却', zh: '退还', th: 'คืนเงิน', vi: 'Hoàn trả', es: 'Devolver', ru:'Возвращаться' },
    depDeduct: { ko: '차감', en: 'Deduct', ja: '差し引き', zh: '扣除', th: 'หัก', vi: 'Khấu trừ', es: 'Deducir', ru:'Deducir' },
    addCharge: { ko: '추가 과금', en: 'Add charge', ja: '追加請求', zh: '追加收费', th: 'เรียกเก็บเพิ่ม', vi: 'Thu thêm', es: 'Cargo extra', ru:'Добавить плату' },
    checkoutRc: { ko: '체크아웃 영수증', en: 'Checkout receipt', ja: 'チェックアウト領収書', zh: '退房收据', th: 'ใบเสร็จเช็กเอาต์', vi: 'Hóa đơn trả phòng', es: 'Recibo de salida', ru:'Квитанция об оплате' },
    hotelResvHead: { ko: '호텔 예약 등록', en: 'Hotel reservation', ja: 'ホテル予約登録', zh: '酒店预订登记', th: 'ลงทะเบียนจองโรงแรม', vi: 'Đăng ký đặt phòng', es: 'Registrar reserva de hotel', ru:'Бронирование отеля' },
    ciL: { ko: '체크인', en: 'Check-in', ja: 'チェックイン', zh: '入住', th: 'เช็กอิน', vi: 'Nhận phòng', es: 'Entrada', ru:'Регистрироваться' },
    coL: { ko: '체크아웃', en: 'Check-out', ja: 'チェックアウト', zh: '退房', th: 'เช็กเอาต์', vi: 'Trả phòng', es: 'Salida', ru:'Проверить' },
    restRooms: { ko: '남은 방 카드', en: 'Available rooms', ja: '残り部屋', zh: '剩余房间', th: 'ห้องที่เหลือ', vi: 'Phòng còn trống', es: 'Habitaciones libres', ru:'Доступные номера' },
    guestNameL: { ko: '고객명', en: 'Guest name', ja: 'お名前', zh: '客人姓名', th: 'ชื่อลูกค้า', vi: 'Tên khách', es: 'Nombre', ru:'Имя гостя' },
    memoL: { ko: '메모', en: 'Memo', ja: 'メモ', zh: '备注', th: 'บันทึก', vi: 'Ghi chú', es: 'Nota', ru:'Памятка' },
    lateChk: { ko: '레이트 체크아웃 (+추가금)', en: 'Late checkout (+fee)', ja: 'レイトチェックアウト（+追加料金）', zh: '延迟退房（+收费）', th: 'เช็กเอาต์สาย (+ค่าใช้จ่าย)', vi: 'Trả muộn (+phí)', es: 'Salida tardía (+cargo)', ru:'Поздний выезд (+плата)' },
    resvBtn: { ko: '예약 등록', en: 'Register', ja: '予約登録', zh: '登记预订', th: 'ลงทะเบียน', vi: 'Đăng ký', es: 'Registrar', ru:'Зарегистрироваться' },
    todayEmpty: { ko: '오늘 빈 방 1탭 체크인', en: 'Today vacant rooms · 1-tap check-in', ja: '本日の空室 1タップチェックイン', zh: '今日空房 1键入住', th: 'ห้องว่างวันนี้ เช็กอิน 1 แตะ', vi: 'Phòng trống hôm nay · nhận phòng 1 chạm', es: 'Habitaciones libres hoy · 1 toque', ru:'Сегодня свободные номера · Регистрация в одно касание' },
    lateBadge: { ko: '레이트 시간 (+추가금)', en: 'Late time (+fee)', ja: 'レイト時間（+追加料金）', zh: '延迟时间（+收费）', th: 'เวลาเลท (+ค่าใช้จ่าย)', vi: 'Giờ muộn (+phí)', es: 'Hora tarde (+cargo)', ru:'Опоздание (+плата)' },
    tourPri: { ko: '회차별 인원 (성인/아동)', en: 'Per-departure pax (adult/child)', ja: '回次別人数（大人/子供）', zh: '班次人数（成人/儿童）', th: 'จำนวนต่อรอบ (ผู้ใหญ่/เด็ก)', vi: 'Số khách theo chuyến (người lớn/trẻ em)', es: 'Pax por salida (adulto/niño)', ru:'За каждое отправление (взрослый/ребенок)' },
    adultL: { ko: '성인', en: 'Adult', ja: '大人', zh: '成人', th: 'ผู้ใหญ่', vi: 'Người lớn', es: 'Adulto', ru:'Взрослый' },
    childL: { ko: '아동', en: 'Child', ja: '子供', zh: '儿童', th: 'เด็ก', vi: 'Trẻ em', es: 'Niño', ru:'Ребенок' },
    roundL: { ko: '회차', en: 'Departure', ja: '回次', zh: '班次', th: 'รอบ', vi: 'Chuyến', es: 'Salida', ru:'Отправление' },
    addCartB: { ko: '장바구니 담기', en: 'Add to cart', ja: 'カートに追加', zh: '加入购物车', th: 'ใส่ตะกร้า', vi: 'Thêm vào giỏ', es: 'Añadir al carrito', ru:'Добавить в корзину' },
    pickupAssign: { ko: '픽업 배차', en: 'Pickup dispatch', ja: 'ピックアップ配車', zh: '接送调度', th: 'จัดรถรับส่ง', vi: 'Điều xe đón', es: 'Reparto de recogida', ru:'Отправка самовывозом' },
    voucherQr: { ko: '바우처 QR 체크인', en: 'Voucher QR check-in', ja: 'バウチャーQRチェックイン', zh: '凭证QR签到', th: 'เช็กอิน QR วอเชอร์', vi: 'Check-in QR voucher', es: 'Check-in QR bono', ru:'Ваучер QR-регистрация' },
    weatherCancel: { ko: '기상악화/취소 처리', en: 'Weather/cancel handling', ja: '悪天候・キャンセル処理', zh: '恶劣天气/取消处理', th: 'จัดการอากาศไม่ดี/ยกเลิก', vi: 'Xử lý thời tiết xấu/hủy', es: 'Mal tiempo/cancelación', ru:'Обработка погоды/отмены' },
    checkinDone: { ko: '체크인 완료', en: 'Checked in', ja: 'チェックイン済み', zh: '已签到', th: 'เช็กอินแล้ว', vi: 'Đã check-in', es: 'Check-in hecho', ru:'Зарегистрировался' },
    weatherCancelB: { ko: '취소 처리', en: 'Cancel', ja: 'キャンセル処理', zh: '取消处理', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    roundsHead: { ko: '출발 회차 · 회차별 정원(명)', en: 'Departure rounds · capacity', ja: '出発回次・回次別定員', zh: '出发班次·每班人数', th: 'รอบออกเดินทาง · จำนวนต่อรอบ', vi: 'Chuyến khởi hành · sức chứa', es: 'Salidas · capacidad', ru:'Выездные рейсы · вместимость' },
    addRound: { ko: '+ 회차 추가', en: '+ Round', ja: '+ 回次追加', zh: '+ 添加班次', th: '+ เพิ่มรอบ', vi: '+ Thêm chuyến', es: '+ Añadir salida', ru:'+ Круглый' },
    tourCalHint: { ko: '날짜를 누르거나 끌어 여러 날을 선택하세요 · 일괄 마감/휴무(기상악화·정비) · 특정 날짜만 요금 수정', en: 'Tap or drag dates · bulk close/off (weather · maintenance) · per-date rate override', ja: '日付をタップまたはドラッグで複数選択 · 一括締切/休業（悪天候・整備）· 特定日の料金変更', zh: '点击或拖动日期可多选 · 批量停售/休息（恶劣天气·维护）· 仅修改某天价格', th: 'แตะหรือลากวันที่เลือกหลายวัน · ปิด/หยุดแบบเหมารวม (อากาศ·ซ่อมบำรุง) · แก้ราคาเฉพาะวัน', vi: 'Chạm hoặc kéo ngày · đóng/nghỉ hàng loạt (thời tiết·bảo trì) · sửa giá từng ngày', es: 'Toca o arrastra fechas · cierre/descanso masivo (clima·mantenimiento) · tarifa por día', ru:'Коснитесь или перетащите даты · массовое закрытие/выключение (погода · техническое обслуживание) · переопределение тарифа для каждой даты' },
    weatherOff: { ko: '휴무(기상악화·정비)', en: 'Day off (weather·maintenance)', ja: '休業（悪天候・整備）', zh: '休息（恶劣天气·维护）', th: 'หยุด (อากาศ·ซ่อมบำรุง)', vi: 'Nghỉ (thời tiết·bảo trì)', es: 'Descanso (clima·mantenimiento)', ru:'Выходной день (уход за погодой)' },
    closeDate: { ko: '일괄 마감', en: 'Close dates', ja: '一括締切', zh: '批量停售', th: 'ปิดแบบเหมารวม', vi: 'Đóng hàng loạt', es: 'Cerrar fechas', ru:'Близкие даты' },
    releaseDate: { ko: '해제', en: 'Release', ja: '解除', zh: '解除', th: 'เปิด', vi: 'Mở', es: 'Liberar', ru:'Выпускать' },
    adultRate: { ko: '성인 요금', en: 'Adult rate', ja: '大人料金', zh: '成人价', th: 'ราคาผู้ใหญ่', vi: 'Giá người lớn', es: 'Tarifa adulto', ru:'Взрослый тариф' },
    childRate: { ko: '아동 요금', en: 'Child rate', ja: '子供料金', zh: '儿童价', th: 'ราคาเด็ก', vi: 'Giá trẻ em', es: 'Tarifa niño', ru:'Детский тариф' },
    roundsN: { ko: '{n}회차', en: '{n} rounds', ja: '{n}回次', zh: '{n}班次', th: '{n} รอบ', vi: '{n} chuyến', es: '{n} salidas', ru:'{n} раундов' },
    offTag: { ko: '휴무', en: 'Off', ja: '休業', zh: '休息', th: 'หยุด', vi: 'Nghỉ', es: 'Cierre', ru:'Выключенный' },
    closedTag: { ko: '마감', en: 'Closed', ja: '締切', zh: '停售', th: 'ปิด', vi: 'Đóng', es: 'Cerrado', ru:'Закрыто' },
    wholeDay: { ko: '종일', en: 'All day', ja: '終日', zh: '全天', th: 'ทั้งวัน', vi: 'Cả ngày', es: 'Todo el día', ru:'Весь день' },
    am: { ko: '오전', en: 'AM', ja: '午前', zh: '上午', th: 'เช้า', vi: 'Sáng', es: 'Mañana', ru:'ЯВЛЯЮСЬ' },
    pm: { ko: '오후', en: 'PM', ja: '午後', zh: '下午', th: 'บ่าย', vi: 'Chiều', es: 'Tarde', ru:'ПМ' },
    capL: { ko: '정원(명)', en: 'Capacity', ja: '定員(名)', zh: '人数', th: 'จำนวน (คน)', vi: 'Sức chứa', es: 'Capacidad', ru:'Емкость' },
    timeL: { ko: '시간', en: 'Time', ja: '時刻', zh: '时间', th: 'เวลา', vi: 'Giờ', es: 'Hora', ru:'Время' },
    labelL: { ko: '이름', en: 'Label', ja: '名前', zh: '名称', th: 'ชื่อ', vi: 'Nhãn', es: 'Etiqueta', ru:'Этикетка' }
  };
  function t(k, vars) {
    var s = pick(T[k]) || k;
    if (vars) { for (var key in vars) if (Object.prototype.hasOwnProperty.call(vars, key)) s = s.split('{' + key + '}').join(String(vars[key])); }
    return s;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v439Css')) return;
      var s = '';
      /* A4 더보기 */
      s += '.v439MoreCell{order:20;display:flex;justify-content:center;align-items:center;justify-self:center;margin:0;min-width:0}' +
        '#v439MoreBtn{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;width:74px;height:74px;border-radius:999px;border:2px dashed rgba(100,116,139,.55);background:rgba(255,255,255,.72);color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;padding:0;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #v439MoreBtn{background:#1C2430;color:#E2E8F0;border-color:rgba(148,163,184,.55)}' +
        '#v439MoreBtn .v439MoreIco{font-size:22px;line-height:1;font-weight:900}' +
        '#v439MoreBox{order:21;grid-column:1 / -1;display:none;flex-wrap:wrap;gap:8px;justify-content:center;align-items:flex-start;width:100%;min-width:0;padding:6px 4px 2px;box-sizing:border-box}' +
        '#v439MoreBox.v439Open{display:flex !important}' +
        '#v439MoreBox > .v214cell{display:flex !important;justify-content:center;margin:0;min-width:0}' +
        /* B5 브레이크/시간대 박스 분리 + 1줄 */
        '.v439BreakRow{border:0 !important;padding:0 !important;margin:8px 0 8px !important;display:flex !important;flex-direction:column !important;gap:8px !important}' +
        '.v439BreakBox,.v439TimeBox{border:1.5px solid rgba(128,128,128,.26);border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:8px;box-sizing:border-box}' +
        '.v439BreakBox{border-color:#F59E0B;background:rgba(254,243,199,.35)}' +
        'html[data-theme="dark"] .v439BreakBox{background:rgba(120,53,15,.22);border-color:#B45309}' +
        '.v394SaveRow .v439FillBtn{white-space:nowrap !important;word-break:keep-all !important;font-size:12px !important;letter-spacing:-.4px !important;padding:0 4px !important;line-height:1.15 !important;min-height:46px}' +
        '@media (max-width:360px){.v394SaveRow .v439FillBtn{font-size:11px !important}}' +
        /* B9 공통 오버레이 바 */
        '.v439OvBack{flex:none;min-height:34px;padding:0 10px;border-radius:10px;border:1.5px solid #CBD5E1;background:#F8FAFC;color:#0F172A;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439OvBack{background:#242B38;color:#E2E8F0;border-color:#475569}' +
        '.v428Head,.v429Head,.v430Head{padding-right:12px !important;gap:6px !important;min-width:0 !important}' +
        '.v428Head b,.v429Head b,.v430Head b{flex:0 0 auto;max-width:46%;overflow:hidden;text-overflow:ellipsis}' +
        '.v428Head span,.v429Head span,.v430Head span{min-width:0 !important;flex:1 1 auto !important;overflow:hidden;text-overflow:ellipsis}' +
        '.v428X,.v429X,.v430X{flex:0 0 auto !important;min-width:34px !important;width:34px !important;display:inline-flex;align-items:center;justify-content:center}' +
        '.v439OvFoot{flex:none;display:flex;gap:8px;padding:8px 12px calc(8px + env(safe-area-inset-bottom,0px));border-top:1.5px solid #E2E8F0;background:#FFFFFF;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439OvFoot{background:#161A22;border-color:#334155}' +
        '.v439OvFoot button{flex:1 1 0;min-height:44px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439OvFoot button{background:#242B38;color:#E2E8F0;border-color:#475569}' +
        '.v439OvFoot button.pri{border-color:#2563EB;background:#2563EB;color:#FFFFFF}' +
        '#v439PosFoot{flex:none;display:flex;gap:6px;padding:6px 8px calc(6px + env(safe-area-inset-bottom,0px));border-top:1.5px solid #E3CF92;background:#FFF9E0;box-sizing:border-box}' +
        'html[data-theme="dark"] #v439PosFoot{background:#20242C;border-color:#7A6A2A}' +
        '#v439PosFoot button{flex:1 1 0;min-height:36px;border-radius:10px;border:1.5px solid #C9A300;background:#FFFFFF;color:#2B1D00;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] #v439PosFoot button{background:#2B313C;color:#F2F4F8;border-color:#7A6A2A}' +
        '#v439PosFoot button.pri{background:#FFD43B;color:#2B1D00;border-color:#2B2110}' +
        '.v439PosBack{flex:none;height:28px;padding:0 8px;border-radius:8px;border:1.5px solid rgba(43,29,0,.35);background:rgba(255,255,255,.55);color:inherit;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        /* B11 호텔 기본 정보 */
        '#v439HotelBasic{margin:6px 0 10px;padding:11px 12px;border:1.5px solid #BFDBFE;border-radius:14px;background:#F8FBFF;display:flex;flex-direction:column;gap:9px;box-sizing:border-box}' +
        'html[data-theme="dark"] #v439HotelBasic{background:#172033;border-color:#1E40AF}' +
        '#v439HotelBasic .v439HbHead b{font-size:14.5px;font-weight:900}' +
        '#v439HotelBasic .v439HbLbl{font-size:11.5px;font-weight:900;color:#475569;margin-bottom:3px;display:block}' +
        'html[data-theme="dark"] #v439HotelBasic .v439HbLbl{color:#B8C2D0}' +
        '.v439HbChips{display:flex;flex-wrap:wrap;gap:5px}' +
        '.v439HbChip{min-height:32px;padding:0 10px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439HbChip{background:#1C2430;color:#CBD5E1;border-color:#475569}' +
        '.v439HbChip.on{border-color:#2563EB;background:#DBEAFE;color:#1D4ED8}' +
        'html[data-theme="dark"] .v439HbChip.on{background:#1E3A8A;color:#DBEAFE;border-color:#60A5FA}' +
        '.v439HbRow{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-end}' +
        '.v439HbFld{display:flex;flex-direction:column;gap:3px;font-size:11.5px;font-weight:900;color:#475569;min-width:0;flex:1 1 140px}' +
        'html[data-theme="dark"] .v439HbFld{color:#B8C2D0}' +
        '.v439HbFld input,.v439HbFld select{min-height:40px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800;padding:0 8px;box-sizing:border-box;width:100%}' +
        'html[data-theme="dark"] .v439HbFld input,html[data-theme="dark"] .v439HbFld select{background:#11151C}' +
        /* B12 호텔 섹션 초슬림 */
        '#v381OwnerBody.v439HotelSlim > *:not(#v438ShortBar):not(#v439SlimNote):not(.v381SecEditor):not(.v397ItemDisc):not(#v411MenuScanBtn):not(.v381Row2){display:none !important}' +
        '#v381OwnerBody.v439HotelSlim .v381SecEditor,#v381OwnerBody.v439HotelSlim .v381ItemCard{display:contents !important}' +
        '#v381OwnerBody.v439HotelSlim .v381SecEditor > *:not(.v381ItemCard){display:none !important}' +
        '#v381OwnerBody.v439HotelSlim .v381ItemCard > *:not(.v397ItemDisc){display:none !important}' +
        '#v381OwnerBody.v439HotelSlim .v381Row2 > #v381RecFillBtn{display:none !important}' +
        '#v381OwnerBody.v439HotelSlim .v397ItemDisc{display:flex !important;flex-wrap:wrap;align-items:center;gap:8px;margin:4px 0}' +
        '#v439SlimNote{margin:2px 0 4px;padding:8px 10px;border-radius:11px;border:1.5px dashed #93C5FD;background:#EFF6FF;color:#1D4ED8;font-size:11.5px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] #v439SlimNote{background:#172033;border-color:#1E40AF;color:#BFDBFE}' +
        /* 호텔 객실 타입 설정 패널 */
        '.v439TypePanel{border:1.5px solid #CBD5E1;border-radius:14px;padding:10px 12px;margin:4px 0 10px;display:flex;flex-direction:column;gap:8px;background:#F8FAFC;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439TypePanel{background:#1A2029;border-color:#334155}' +
        '.v439TPHead b{font-size:14px;font-weight:900}' +
        '.v439PhotoRow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
        '.v439TPhoto{width:76px;height:56px;object-fit:cover;border-radius:10px;border:1px solid #CBD5E1}' +
        '.v439TPhotoPh{display:inline-flex;align-items:center;justify-content:center;min-width:76px;height:56px;padding:0 8px;border:1.5px dashed #CBD5E1;border-radius:10px;font-size:11px;font-weight:800;color:#64748B}' +
        '.v439PhotoBtn,.v439PhotoDel{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:0 12px;border-radius:10px;border:1.5px solid #2563EB;background:#EFF6FF;color:#1D4ED8;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v439PhotoDel{border-color:#FCA5A5;background:#FEF2F2;color:#B91C1C}' +
        '.v439SpecGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}' +
        '.v439Fld{display:flex;flex-direction:column;gap:3px;font-size:11px;font-weight:900;color:#475569;min-width:0}' +
        'html[data-theme="dark"] .v439Fld{color:#B8C2D0}' +
        '.v439Fld input,.v439Fld select{min-height:38px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:13px;font-weight:800;padding:0 7px;box-sizing:border-box;width:100%;min-width:0}' +
        'html[data-theme="dark"] .v439Fld input,html[data-theme="dark"] .v439Fld select{background:#11151C}' +
        '.v439ChipRow{display:flex;flex-wrap:wrap;gap:5px}' +
        '.v439Chip{min-height:32px;padding:0 10px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439Chip{background:#1C2430;color:#CBD5E1;border-color:#475569}' +
        '.v439Chip.on{border-color:#2563EB;background:#DBEAFE;color:#1D4ED8}' +
        'html[data-theme="dark"] .v439Chip.on{background:#1E3A8A;color:#DBEAFE;border-color:#60A5FA}' +
        '.v439ToggleRow{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v439Tgl{min-height:36px;padding:0 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#64748B;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439Tgl{background:#1C2430;border-color:#475569;color:#94A3B8}' +
        '.v439Tgl.on{border-color:#059669;background:#D1FAE5;color:#065F46}' +
        'html[data-theme="dark"] .v439Tgl.on{background:#064E3B;color:#A7F3D0;border-color:#34D399}' +
        '.v439Tgl.on::before{content:"\\2713 "}' +
        '.v439TypeHint{margin:2px 2px 8px;font-size:12px;font-weight:800;color:#64748B;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v439TypeHint{color:#94A3B8}' +
        '.v439BldgBar{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:4px 0 8px}' +
        '.v439BldgLab{font-size:11.5px;font-weight:900;color:#475569}' +
        'html[data-theme="dark"] .v439BldgLab{color:#B8C2D0}' +
        '.v439BldgBtn,.v439BldgAdd{min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v439BldgBtn,html[data-theme="dark"] .v439BldgAdd{background:#1C2430;color:#CBD5E1;border-color:#475569}' +
        '.v439BldgBtn.on{background:#0F172A;border-color:#0F172A;color:#FFFFFF}' +
        '.v439BldgAdd{border-style:dashed;color:#2563EB}' +
        '.v439BldgForm{display:inline-flex;gap:5px;align-items:center}' +
        '.v439BldgForm input{min-height:34px;width:120px;border-radius:9px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:12px;font-weight:800;padding:0 7px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439BldgForm input{background:#11151C}' +
        '.v439BldgForm button{min-height:34px;padding:0 10px;border-radius:9px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v439HalfBox{margin:10px 0 2px;padding:10px 12px;border:1.5px solid #E2E8F0;border-radius:14px;display:flex;flex-direction:column;gap:8px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439HalfBox{border-color:#334155}' +
        '.v439HalfTgl{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v439HalfTgl input{width:19px;height:19px;margin:0;accent-color:#2563EB}' +
        /* 달력 (호텔 오버레이 + 오너 탭 공용) */
        '.v439CalHint{margin:2px 2px 8px;font-size:12px;font-weight:800;color:#64748B;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v439CalHint{color:#94A3B8}' +
        '.v439CalTable{display:flex;flex-direction:column;gap:6px;min-width:0}' +
        '.v439CalHd,.v439CalTrow{display:grid;grid-template-columns:118px repeat(7,minmax(0,1fr));gap:4px;align-items:stretch;min-width:0}' +
        '.v439CalHdDay{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:36px;font-size:11px;font-weight:900;color:#475569;line-height:1.15}' +
        'html[data-theme="dark"] .v439CalHdDay{color:#B8C2D0}' +
        '.v439CalHdDay.today b{color:#2563EB}' +
        '.v439CalHdType{display:flex;align-items:center;font-size:11px;font-weight:900;color:#64748B}' +
        '.v439CalTinfo{display:flex;flex-direction:column;gap:2px;justify-content:center;min-width:0;padding:4px 4px 4px 0}' +
        '.v439CalTinfo b{font-size:12.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v439CalTotal{font-size:10.5px;font-weight:800;color:#64748B}' +
        'html[data-theme="dark"] .v439CalTotal{color:#94A3B8}' +
        '.v439CalTotIn{display:flex;align-items:center;gap:3px;font-size:10px;font-weight:900;color:#475569;min-width:0}' +
        'html[data-theme="dark"] .v439CalTotIn{color:#B8C2D0}' +
        '.v439CalTotIn em{font-style:normal;white-space:nowrap}' +
        '.v439CalTotIn input{width:38px;min-width:0;height:30px;border-radius:8px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:12px;font-weight:900;text-align:center;padding:0}' +
        'html[data-theme="dark"] .v439CalTotIn input{background:#11151C}' +
        '.v439CalCell{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-height:52px;min-width:0;padding:2px 1px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#0F172A;font-family:inherit;cursor:pointer;touch-action:none;box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v439CalCell{background:#1A2029;color:#F2F4F8;border-color:#334155}' +
        '.v439CalCell b{font-size:10.5px;font-weight:900;line-height:1.15;white-space:nowrap}' +
        '.v439CalCell span{font-size:9px;font-weight:800;color:#64748B;line-height:1}' +
        '.v439CalCell em{font-style:normal;font-size:9px;font-weight:900;color:#2563EB;line-height:1.1}' +
        '.v439CalCell.today{border-color:#60A5FA}' +
        '.v439CalCell.full{background:#F1F5F9}' +
        'html[data-theme="dark"] .v439CalCell.full{background:#242B38}' +
        '.v439CalCell.blocked{background:#FEE2E2;border-color:#FCA5A5;color:#991B1B}' +
        'html[data-theme="dark"] .v439CalCell.blocked{background:#3B0A0A;border-color:#7F1D1D;color:#FECACA}' +
        '.v439CalCell.v439Sel{outline:3px solid #2563EB;outline-offset:-1px;background:#DBEAFE;border-color:#2563EB;color:#1E3A8A}' +
        'html[data-theme="dark"] .v439CalCell.v439Sel{background:#1E3A8A;color:#EFF6FF}' +
        '.v439CalBulk{margin:10px 0 2px;padding:10px 12px;border:1.5px solid #2563EB;border-radius:14px;background:#F4F8FF;display:flex;flex-direction:column;gap:8px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439CalBulk{background:#172033;border-color:#1E40AF}' +
        '.v439CalBulkTop{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}' +
        '.v439CalBulkTop b{font-size:13px;font-weight:900}' +
        '.v439CalBulkTop span{font-size:11.5px;font-weight:800;color:#475569}' +
        'html[data-theme="dark"] .v439CalBulkTop span{color:#B8C2D0}' +
        '.v439CalBulkIn{display:flex;gap:6px;align-items:center}' +
        '.v439CalBulkIn input{flex:1 1 auto;min-width:0;min-height:40px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800;padding:0 8px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439CalBulkIn input{background:#11151C}' +
        '.v439CalBulkIn button,.v439CalBulkBtns button{min-height:40px;padding:0 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v439CalBulkIn button,html[data-theme="dark"] .v439CalBulkBtns button{background:#242B38;color:#E2E8F0;border-color:#475569}' +
        '.v439CalBulkIn button.pri{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
        '.v439CalBulkBtns{display:flex;gap:6px;flex-wrap:wrap}' +
        /* 오너 탭3 공용 */
        '#v381OwnerBody.v439HTSched > *:not(#v439HT){display:none !important}' +
        '#v439HT{margin:4px 0 8px;display:flex;flex-direction:column;gap:4px;min-width:0}' +
        '.v439HtHead{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
        '.v439HtHead b{font-size:15px;font-weight:900}' +
        '.v439HtNav{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:2px 0 4px}' +
        '.v439HtNav button{min-height:36px;padding:0 11px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439HtNav button{background:#1C2430;color:#CBD5E1;border-color:#475569}' +
        '.v439HtRange{font-size:12px;font-weight:900;color:#475569}' +
        '.v439HtMon{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin-top:4px}' +
        '.v439HtWd{text-align:center;font-size:11px;font-weight:900;color:#64748B;padding:2px 0}' +
        '.v439HtDay{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-height:48px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#0F172A;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;touch-action:none;box-sizing:border-box;padding:2px 1px}' +
        'html[data-theme="dark"] .v439HtDay{background:#1A2029;color:#F2F4F8;border-color:#334155}' +
        '.v439HtDay small{font-size:9px;font-weight:800;color:#64748B;line-height:1.1}' +
        '.v439HtDay.off{background:#FEE2E2;border-color:#FCA5A5;color:#991B1B}' +
        'html[data-theme="dark"] .v439HtDay.off{background:#3B0A0A;border-color:#7F1D1D;color:#FECACA}' +
        '.v439HtDay.closed{background:#F1F5F9;color:#64748B}' +
        'html[data-theme="dark"] .v439HtDay.closed{background:#242B38}' +
        '.v439HtDay.v439Sel{outline:3px solid #2563EB;outline-offset:-1px;background:#DBEAFE;border-color:#2563EB;color:#1E3A8A}' +
        'html[data-theme="dark"] .v439HtDay.v439Sel{background:#1E3A8A;color:#EFF6FF}' +
        '.v439HtDay.blank{border:0;background:transparent;pointer-events:none}' +
        '.v439HtRounds{display:flex;flex-direction:column;gap:6px;margin:4px 0}' +
        '.v439HtRound{display:grid;grid-template-columns:92px 86px 58px 1fr;gap:5px;align-items:center}' +
        '.v439HtRound input,.v439HtRound select{min-height:38px;min-width:0;border-radius:9px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;padding:0 6px;box-sizing:border-box;width:100%}' +
        'html[data-theme="dark"] .v439HtRound input,html[data-theme="dark"] .v439HtRound select{background:#11151C}' +
        '.v439HtAdd{min-height:38px;border-radius:10px;border:1.5px dashed #2563EB;background:#EFF6FF;color:#1D4ED8;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439HtAdd{background:#172033;color:#BFDBFE}' +
        /* 호텔/투어 POS 패널 */
        '#v439PosHotel,#v439PosTour{margin:0 0 8px;padding:8px 9px;border:1.5px solid #E3CF92;border-radius:13px;background:#FFFBE6;display:flex;flex-direction:column;gap:6px;box-sizing:border-box}' +
        'html[data-theme="dark"] #v439PosHotel,html[data-theme="dark"] #v439PosTour{background:#2B2818;border-color:#7A6A2A}' +
        '.v439PosHead{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '.v439PosHead b{flex:1 1 auto;min-width:0;font-size:11.5px;font-weight:900;color:#7A5C00;line-height:1.3}' +
        'html[data-theme="dark"] .v439PosHead b{color:#F5D67A}' +
        '.v439PosManualBtn{flex:none;min-height:30px;padding:0 8px;border-radius:8px;border:1.5px solid #C9A300;background:#FFFFFF;color:#2B1D00;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439PosManualBtn{background:#2B313C;color:#F2F4F8;border-color:#7A6A2A}' +
        '.v439PoGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}' +
        '.v439PoTile{display:flex;flex-direction:column;align-items:flex-start;gap:2px;min-height:46px;padding:6px 8px;border-radius:10px;border:1.5px solid #E3CF92;background:#FFFFFF;color:#2B1D00;font-family:inherit;cursor:pointer;text-align:left;box-sizing:border-box;min-width:0}' +
        'html[data-theme="dark"] .v439PoTile{background:#1C2028;color:#F2F4F8;border-color:#5A5230}' +
        '.v439PoTile b{font-size:11.5px;font-weight:900;line-height:1.2;word-break:keep-all}' +
        '.v439PoTile span{font-size:10.5px;font-weight:800;color:#8A6A00}' +
        'html[data-theme="dark"] .v439PoTile span{color:#E8C766}' +
        '.v439StayCard{margin:0 0 6px;padding:7px 8px;border:1.5px solid #BFDBFE;border-radius:11px;background:#EFF6FF;display:flex;flex-direction:column;gap:4px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439StayCard{background:#172033;border-color:#1E40AF}' +
        '.v439StayRow{display:flex;justify-content:space-between;gap:6px;font-size:11px;font-weight:800}' +
        '.v439StayRow b{font-weight:900}' +
        '.v439StayBtns{display:flex;gap:4px;flex-wrap:wrap;margin-top:2px}' +
        '.v439StayBtns button{min-height:30px;padding:0 7px;border-radius:8px;border:1.5px solid #93C5FD;background:#FFFFFF;color:#1D4ED8;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v439StayBtns button{background:#1C2430;color:#BFDBFE;border-color:#1E40AF}' +
        '.v439DepIn{width:52px;height:28px;border-radius:7px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:11px;font-weight:900;text-align:center;padding:0}' +
        'html[data-theme="dark"] .v439DepIn{background:#11151C}' +
        '.v439PosResv{margin:0 0 8px;padding:9px 10px;border:1.5px solid #E3CF92;border-radius:13px;background:#FFFBE6;display:flex;flex-direction:column;gap:7px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439PosResv{background:#2B2818;border-color:#7A6A2A}' +
        '.v439PosResv b.v439PrHead{font-size:12.5px;font-weight:900}' +
        '.v439PrRow{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}' +
        '.v439PrFld{display:flex;flex-direction:column;gap:2px;font-size:10.5px;font-weight:900;color:#7A5C00;min-width:0}' +
        'html[data-theme="dark"] .v439PrFld{color:#F5D67A}' +
        '.v439PrFld input,.v439PrFld select{min-height:36px;border-radius:9px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;padding:0 6px;box-sizing:border-box;width:100%;min-width:0}' +
        'html[data-theme="dark"] .v439PrFld input,html[data-theme="dark"] .v439PrFld select{background:#11151C}' +
        '.v439PrTypes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}' +
        '.v439PrType{display:flex;flex-direction:column;gap:2px;padding:6px 6px;border-radius:10px;border:1.5px solid #D9C27A;background:#FFFFFF;color:#2B1D00;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;text-align:left;min-width:0}' +
        'html[data-theme="dark"] .v439PrType{background:#1C2028;color:#F2F4F8;border-color:#5A5230}' +
        '.v439PrType.on{border-color:#2563EB;background:#DBEAFE;color:#1D4ED8}' +
        '.v439PrType span{font-size:10px;font-weight:800;opacity:.85}' +
        '.v439PrSave{min-height:42px;border-radius:11px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v439PrQuick{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}' +
        '.v439PrQuick button{min-height:36px;padding:0 6px;border-radius:9px;border:1.5px solid #059669;background:#ECFDF5;color:#065F46;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v439PrQuick button{background:#064E3B;color:#A7F3D0;border-color:#34D399}' +
        '.v439TourPanel{margin:6px 0;padding:7px 8px;border:1.5px solid #D9C27A;border-radius:11px;background:#FFFFFF;display:flex;flex-direction:column;gap:5px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v439TourPanel{background:#1C2028;border-color:#5A5230}' +
        '.v439TourRow{display:flex;align-items:center;gap:5px;font-size:11px;font-weight:800;flex-wrap:wrap}' +
        '.v439TourRow b{font-weight:900}' +
        '.v439TourRow button{min-height:28px;padding:0 7px;border-radius:8px;border:1.5px solid #CBD5E1;background:#F8FAFC;color:#0F172A;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439TourRow button{background:#242B38;color:#E2E8F0;border-color:#475569}' +
        '.v439TourRow button.warn{border-color:#FCA5A5;background:#FEF2F2;color:#B91C1C}' +
        '.v439Step{display:inline-flex;align-items:center;gap:5px}' +
        '.v439Step button{width:26px;height:28px;padding:0;border-radius:7px;border:1.5px solid #C9A300;background:#FFFFFF;color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v439Step button{background:#2B313C;color:#F2F4F8;border-color:#7A6A2A}' +
        '.v439Step b{min-width:20px;text-align:center;font-size:12.5px}' +
        /* 후기 버튼 */
        '.v439ReviewBtn{display:inline-flex;align-items:center;justify-content:center;min-height:36px;margin-top:6px;padding:0 14px;border-radius:11px;border:1.5px solid #2563EB;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        /* 예약 현황 레이트 배지 */
        '.v439LateBadge{display:inline-flex;align-items:center;margin:4px 0 0;padding:2px 8px;border-radius:999px;border:1.5px solid #F59E0B;background:#FEF3C7;color:#92400E;font-size:10.5px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] .v439LateBadge{background:#4A3506;color:#FDE68A;border-color:#B8860B}' +
        '.v439Hidden{display:none !important}' +
        '#v417Pos.v439HotelPosPay .v419MngHead,#v417Pos.v439HotelPosPay .v419MngHint,#v417Pos.v439HotelPosPay .v419MngSec,#v417Pos.v439HotelPosPay #v421SecAddBtn,#v417Pos.v439HotelPosPay .v421SecAdd,#v417Pos.v439HotelPosPay #v419CatEmpty{display:none !important}';
      var st = document.createElement('style'); st.id = 'v439Css'; st.textContent = s;
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     A4. 홈 부가 기능 더보기 접기
     ===================================================================== */
  var MORE = { open: false };
  try { MORE.open = lsGet(LS_MORE) === '1'; } catch (eM0) { }
  function toggleMore() {
    MORE.open = !MORE.open;
    try { lsSet(LS_MORE, MORE.open ? '1' : '0'); } catch (e0) { }
    applyMore439(true);
  }
  function applyMore439(force) {
    var grid = el('v214IconGrid'); if (!grid) return;
    var cell = el('v439MoreCell');
    if (!cell) {
      cell = document.createElement('div'); cell.id = 'v439MoreCell'; cell.className = 'v214cell v439MoreCell';
      cell.innerHTML = '<button type="button" id="v439MoreBtn" aria-expanded="false"><span class="v439MoreIco" aria-hidden="true">⋯</span><span class="v439MoreLab" id="v439MoreLab">' + esc(t('more')) + '</span></button>';
      var btn0 = el('v439MoreBtn'); if (btn0) btn0.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } toggleMore(); });
      grid.appendChild(cell);
    }
    var box = el('v439MoreBox');
    if (!box) {
      box = document.createElement('div'); box.id = 'v439MoreBox'; box.className = 'v439MoreBox';
      grid.appendChild(box);
    }
    var ids = ['v265CallCell', 'v265DiaryCell'];
    var moved = 0;
    for (var i = 0; i < ids.length; i++) {
      var c = el(ids[i]);
      if (c) {
        if (c.parentNode !== box) { try { box.appendChild(c); } catch (e2) { } }
        moved++;
        try { c.style.removeProperty('order'); } catch (e3) { }
        if (MORE.open) { c.style.setProperty('display', 'flex', 'important'); }
        else { c.style.setProperty('display', 'none', 'important'); }
      }
    }
    if (MORE.open) { if (!box.classList.contains('v439Open')) box.classList.add('v439Open'); }
    else { box.classList.remove('v439Open'); }
    box.hidden = !MORE.open;
    box.setAttribute('data-n', String(moved));
    var b = el('v439MoreBtn'); if (b) b.setAttribute('aria-expanded', MORE.open ? 'true' : 'false');
    var lab = el('v439MoreLab'); if (lab) { var tx = t('more') + (moved ? (' (' + moved + ')') : ''); if (lab.textContent !== tx) lab.textContent = tx; }
    /* 동행·번개(#v276IcoMeet)는 항상 전면 유지 */
    try { var meet = el('v276IcoMeet'); if (meet && meet.style && meet.style.display === 'none') meet.style.removeProperty('display'); } catch (e4) { }
  }

  /* =====================================================================
     B7. 업종별 스캔 버튼 문구 (7개 국어) — v411 파싱 엔진 무수정
     ===================================================================== */
  var SCAN_TXT = {
    massage: { ko: '메뉴판·가격표 사진 스캔', en: 'Scan menu & price list photo', ja: 'メニュー表・価格表の写真スキャン', zh: '菜单·价目表照片扫描', th: 'สแกนรูปเมนู·ตารางราคา', vi: 'Quét ảnh thực đơn·bảng giá', es: 'Escanear foto de carta·lista de precios', ru:'Сканировать меню и фото прайс-листа' },
    food: { ko: '메뉴판 사진 스캔', en: 'Scan menu photo', ja: 'メニュー表の写真スキャン', zh: '扫描菜单照片', th: 'สแกนรูปเมนู', vi: 'Quét ảnh thực đơn', es: 'Escanear foto de la carta', ru:'Сканировать фотографию меню' },
    hotel: { ko: '객실·요금표 사진 스캔', en: 'Scan room & rate sheet photo', ja: '客室・料金表の写真スキャン', zh: '客房·价目表照片扫描', th: 'สแกนรูปห้อง·ตารางราคา', vi: 'Quét ảnh phòng·bảng giá', es: 'Escanear foto de habitación·tarifas', ru:'Сканировать фото номера и прейскуранта' },
    tour: { ko: '투어·전단지 사진 스캔', en: 'Scan tour & flyer photo', ja: 'ツアー・チラシの写真スキャン', zh: '旅游·传单照片扫描', th: 'สแกนรูปทัวร์·ใบปลิว', vi: 'Quét ảnh tour·tờ rơi', es: 'Escanear foto de tour·folleto', ru:'Сканируйте фото тура и флаера' }
  };
  function scanText439(plat) { var row = SCAN_TXT[plat] || SCAN_TXT.massage; return String(row[lang()] || row.en || row.ko); }
  function decorateScan439() {
    if (!ownerOpen()) return;
    var plat = platOwner();
    var row = SCAN_TXT[plat] || SCAN_TXT.massage;
    /* v411 의 문구 소스(jb411.T.scanBtn / scanTitle)만 업종별 7개 국어로 덮어쓴다 — 파싱 엔진은 그대로 */
    try {
      if (window.jb411 && window.jb411.T) {
        if (window.jb411.T.scanBtn !== row) window.jb411.T.scanBtn = row;
        if (window.jb411.T.scanTitle !== row) window.jb411.T.scanTitle = row;
      }
    } catch (eT0) { }
    var btn = el('v411MenuScanBtn');
    if (btn) {
      var want = scanText439(plat);
      if (btn.textContent !== want) btn.textContent = want;
      if (btn.getAttribute('data-v439-scan-plat') !== plat) btn.setAttribute('data-v439-scan-plat', plat);
    }
    var sh = el('v411ScanSheet');
    if (sh && !sh.hidden) {
      var ti = el('v411ScanTitle'); if (ti) { var w2 = scanText439(plat); if (ti.textContent !== w2) ti.textContent = w2; }
    }
  }

  /* =====================================================================
     B8. Enter → 다음 보이는 한 줄 입력칸 자동 포커스
     ===================================================================== */
  var ENTER_TYPES = { text: 1, number: 1, search: 1, tel: 1, email: 1, url: 1, password: 1 };
  function isOneLineInput(n) {
    try {
      if (!n || n.tagName !== 'INPUT') return false;
      var ty = String(n.type || 'text').toLowerCase();
      if (!ENTER_TYPES[ty]) return false;
      if (n.disabled || n.readOnly) return false;
      return visible(n);
    } catch (e) { return false; }
  }
  function onKeyDown439(ev) {
    try {
      if (!ev || ev.key !== 'Enter' || ev.defaultPrevented) return;
      var tg = ev.target; if (!isOneLineInput(tg)) return;
      var host = tg.closest ? tg.closest('#v381OwnerModal, #v417Pos, #v381RoomModal, #v389Win, #v429Dlg, #v439HT') : null;
      if (!host) return;
      var all = qsa('input', host); var list = [];
      for (var i = 0; i < all.length; i++) if (isOneLineInput(all[i])) list.push(all[i]);
      var ix = list.indexOf(tg); if (ix < 0) return;
      try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
      if (ix + 1 < list.length) {
        var nx = list[ix + 1];
        try { nx.focus(); } catch (e1) { }
        try { if (nx.scrollIntoView) nx.scrollIntoView({ block: 'center' }); } catch (e2) { }
      } else { try { tg.blur(); } catch (e3) { } }
    } catch (e) { }
  }
  function decorateEnter439() {
    var hosts = ['v381OwnerModal', 'v417Pos', 'v389Win', 'v439HT'];
    for (var h = 0; h < hosts.length; h++) {
      var host = el(hosts[h]); if (!host || host.hidden) continue;
      var ins = qsa('input', host);
      for (var i = 0; i < ins.length; i++) {
        if (!isOneLineInput(ins[i])) continue;
        if (ins[i].getAttribute('enterkeyhint') !== 'next') ins[i].setAttribute('enterkeyhint', 'next');
      }
    }
  }

  /* =====================================================================
     B9. 4대 운영 오버레이 공통 내비게이션 · 저장 바
     ===================================================================== */
  var OVDEF = [
    { key: 'rest', card: 'v428Card', head: 'v428Head', close: 'v428Close', api: 'jb428Rest', tabs: ['hall', 'kitchen', 'menu', 'qr'] },
    { key: 'hotel', card: 'v429Card', head: 'v429Head', close: 'v429Close', api: 'jb429Hotel', tabs: ['rooms', 'cal', 'rates', 'qr'] },
    { key: 'tour', card: 'v430Card', head: 'v430Head', close: 'v430Close', api: 'jb430Tour', tabs: ['board', 'pickup', 'rates', 'qr'] }
  ];
  function ovApi(def) { try { return window[def.api] || null; } catch (e) { return null; } }
  function decorateOv439() {
    for (var i = 0; i < OVDEF.length; i++) {
      var def = OVDEF[i]; var card = el(def.card); if (!card) continue;
      var head = qs('.' + def.head, card); if (!head) continue;
      if (!head.querySelector('.v439OvBack')) {
        var bb = document.createElement('button'); bb.type = 'button'; bb.className = 'v439OvBack'; bb.setAttribute('data-v439-ovback', def.key);
        bb.textContent = '← ' + t('backB');
        try { head.insertBefore(bb, head.firstChild); } catch (e0) { }
      }
      if (!card.querySelector('.v439OvFoot')) {
        var ft = document.createElement('div'); ft.className = 'v439OvFoot'; ft.setAttribute('data-v439-ovfoot', def.key);
        ft.innerHTML = '<button type="button" data-v439-ovclose="' + def.key + '">' + esc(t('closeB')) + '</button><button type="button" class="pri" data-v439-ovsave="' + def.key + '">' + esc(t('saveB')) + '</button>';
        card.appendChild(ft);
      }
    }
    /* 간편 POS (마사지 등) 공통 바 */
    var pos = el('v417Pos');
    if (pos) {
      var ph = qs('.v417PosHead', pos);
      if (ph && !ph.querySelector('.v439PosBack')) {
        var pb = document.createElement('button'); pb.type = 'button'; pb.className = 'v439PosBack'; pb.setAttribute('data-v439-posback', '1'); pb.textContent = '← ' + t('backB');
        try { ph.insertBefore(pb, ph.firstChild); } catch (e1) { }
      }
      if (ph && ph.querySelector('.v439PosBack')) { var pb2 = ph.querySelector('.v439PosBack'); var wt = '← ' + t('backB'); if (pb2.textContent !== wt) pb2.textContent = wt; }
      if (!pos.querySelector('#v439PosFoot')) {
        var pf = document.createElement('div'); pf.id = 'v439PosFoot';
        pf.innerHTML = '<button type="button" data-v439-posclose="1">' + esc(t('closeB')) + '</button><button type="button" class="pri" data-v439-possav="1">' + esc(t('saveB')) + '</button>';
        pos.appendChild(pf);
      }
    }
  }
  function overlayAct(kind, which) {
    var def = null; for (var i = 0; i < OVDEF.length; i++) if (OVDEF[i].key === which) def = OVDEF[i];
    if (!def) return false;
    var api = ovApi(def); if (!api) return false;
    if (kind === 'close') { try { api.close(); } catch (e0) { } return true; }
    if (kind === 'save') {
      try { if (typeof api.save === 'function') api.save(); } catch (e1) { }
      try { if (typeof api.render === 'function') api.render(); } catch (e2) { }
      toast('저장되었습니다'); return true;
    }
    if (kind === 'back') {
      try {
        var tb = typeof api.tab === 'function' ? String(api.tab() || '') : '';
        var ix = def.tabs.indexOf(tb);
        if (ix > 0) { api.setTab(def.tabs[ix - 1]); return true; }
      } catch (e3) { }
      try { api.close(); } catch (e4) { }
      return true;
    }
    return false;
  }
  function onDocClick439(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var bk = tg.closest('[data-v439-ovback]');
      if (bk) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } overlayAct('back', String(bk.getAttribute('data-v439-ovback') || '')); return; }
      var cl = tg.closest('[data-v439-ovclose]');
      if (cl) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } overlayAct('close', String(cl.getAttribute('data-v439-ovclose') || '')); return; }
      var sv = tg.closest('[data-v439-ovsave]');
      if (sv) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { } overlayAct('save', String(sv.getAttribute('data-v439-ovsave') || '')); return; }
      if (tg.closest('[data-v439-posback]') || tg.closest('[data-v439-posclose]')) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { }
        var u = U417(); if (u && u.posShow) u.posShow(false); return;
      }
      if (tg.closest('[data-v439-possav]')) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { }
        var u2 = U417(); if (u2 && u2.renderPos) u2.renderPos(true); toast('저장되었습니다'); return;
      }
    } catch (e) { }
  }

  /* =====================================================================
     B10. 예약 완료/종료 → BeeChat 자동 후기 요청 + [후기 작성하기]
     ===================================================================== */
  function findBooking439(id) {
    id = String(id || ''); if (!id) return null;
    var arrs = [];
    try { var w = W389(); if (w && w.state && w.state().bookings) arrs.push(w.state().bookings); } catch (e0) { }
    try { var O = ownerState(); if (O && O.bookings) arrs.push(O.bookings); } catch (e1) { }
    try { var j = J381(); if (j && j.book && j.book.state && j.book.state().mine) arrs.push(j.book.state().mine); } catch (e2) { }
    for (var a = 0; a < arrs.length; a++) {
      for (var i = 0; i < arrs[a].length; i++) { var b = arrs[a][i]; if (b && String(b.bookingId || b.id || '') === id) return b; }
    }
    var hb = findHotelBooking439(id); if (hb && hb.b) return hb.b;
    return null;
  }
  /* v439: 호텔 예약 — 모든 지점의 jb429_hotel_v1 저장소까지 뒤져 예약과 그 호텔 상태를 찾는다 */
  function findHotelBooking439(id) {
    id = String(id || ''); if (!id) return null;
    try {
      var g = G429(); if (g && g.state) {
        var st0 = g.state();
        for (var i0 = 0; i0 < st0.bookings.length; i0++) {
          var b0 = st0.bookings[i0];
          if (b0 && (String(b0.id) === id || String(b0.bookingId) === id)) return { st: st0, b: b0, sid: g.shopId ? g.shopId() : '' };
        }
      }
    } catch (e0) { }
    try {
      var all = JSON.parse(localStorage.getItem('jb429_hotel_v1') || '{}');
      for (var sid in all) {
        if (!Object.prototype.hasOwnProperty.call(all, sid)) continue;
        var st = all[sid]; if (!st || !st.bookings) continue;
        for (var i = 0; i < st.bookings.length; i++) {
          var b = st.bookings[i];
          if (b && (String(b.id) === id || String(b.bookingId) === id)) return { st: st, b: b, sid: sid };
        }
      }
    } catch (e1) { }
    return null;
  }
  function reviewSentMap() { return lsObj(LS_REVIEW); }
  function reviewAsk439(bookingId) {
    try {
      bookingId = String(bookingId || ''); if (!bookingId) return false;
      var sent = reviewSentMap(); if (sent[bookingId]) return false;
      var b = findBooking439(bookingId);
      var roomId = b ? String(b.roomId || '') : '';
      if (!roomId) return false;
      var j = J381(); if (!j || !j.api || typeof j.api.roomSend !== 'function') return false;
      var shopName = String((b && b.shopName) || '');
      var txt = (shopName ? ('[' + shopName + '] ') : '') + t('reviewAsk') + '\n[[JB439REVIEW]]';
      sent[bookingId] = Date.now(); lsSet(LS_REVIEW, JSON.stringify(sent));
      var pr = j.api.roomSend(roomId, txt);
      if (pr && typeof pr.then === 'function') {
        pr.then(function (r) { if (!(r && r.ok)) { try { var s2 = reviewSentMap(); delete s2[bookingId]; lsSet(LS_REVIEW, JSON.stringify(s2)); } catch (e0) { } } }, function () { try { var s3 = reviewSentMap(); delete s3[bookingId]; lsSet(LS_REVIEW, JSON.stringify(s3)); } catch (e1) { } });
      }
      return true;
    } catch (e) { return false; }
  }
  function openReviewTab439() {
    try {
      var j = J381(); if (!j) return false;
      try { if (j.room && j.room.close) j.room.close(); } catch (e0) { }
      var S = (j.book && j.book.activeState) ? j.book.activeState() : (j.book && j.book.state ? j.book.state() : null);
      if (!S) return false;
      S.view = 'mine'; S.v394MineTab = 'review'; S.v394CancelFilter = 'all'; S.detailBk = null; S.sheet = ''; S.delAsk = ''; S.v394Acc = {};
      try { if (j.book.loadMine) j.book.loadMine(); } catch (e1) { }
      try { if (j.book.paintState) j.book.paintState(S); } catch (e2) { }
      try { if (j.book.paint) j.book.paint(); } catch (e3) { }
      return true;
    } catch (e4) { return false; }
  }
  function decorateReview439() {
    var boxes = qsa('.v393RoomBubble');
    for (var i = 0; i < boxes.length; i++) {
      var b = boxes[i]; var tx = String(b.textContent || '');
      if (tx.indexOf('[[JB439REVIEW]]') < 0) continue;
      var clean = trimStr(tx.replace('[[JB439REVIEW]]', ''));
      if (b.textContent !== clean) b.textContent = clean;
      var body = b.closest ? b.closest('.v393RoomMsgBody') : null;
      if (!body) continue;
      var mine = false; try { var rm = body.closest('.v393RoomMsg'); mine = !!(rm && rm.classList && rm.classList.contains('mine')); } catch (e0) { }
      var role = ''; try { var j = J381(); role = String((j && j.room && j.room.state) ? j.room.state().role : ''); } catch (e1) { }
      /* 손님(유저) 화면의 사장님 메시지에만 [후기 작성하기] 버튼 */
      if (role === 'user' && !mine && !body.querySelector('.v439ReviewBtn')) {
        var bt = document.createElement('button'); bt.type = 'button'; bt.className = 'v439ReviewBtn'; bt.setAttribute('data-v439-review', '1'); bt.textContent = t('reviewBtn');
        body.appendChild(bt);
      }
    }
  }

  /* =====================================================================
     B11. 호텔 1. 기본 정보 — 편의시설 체크 칩 · 체크인/아웃 기본 시간 · 얼리/레이트 정책
     ===================================================================== */
  var AMEN = [['wifi', 'amenWi'], ['pool', 'amenPool'], ['front24', 'amenFront'], ['fitness', 'amenFit'], ['parking', 'amenPark'], ['luggage', 'amenLug'], ['balcony', 'amenBal'], ['garden', 'amenGarden'], ['shuttle', 'amenShuttle'], ['restaurant', 'amenRest']];
  function shopKey439() { try { if (window.jb438CurrentShopId) return String(window.jb438CurrentShopId() || 'myshop'); } catch (e0) { } try { var O = ownerState(); var f = O && O.form ? O.form : {}; return String(f.shopId || f._draftId || 'myshop'); } catch (e1) { return 'myshop'; } }
  function hbasicGet(sid) {
    sid = String(sid || shopKey439()); var all = lsObj(LS_HBASIC); var o = all[sid];
    if (!o || typeof o !== 'object') o = {};
    var def = { amenities: [], checkIn: '15:00', checkOut: '11:00', earlyTime: '12:00', earlyPolicy: 'no', lateTime: '14:00', latePolicy: 'no' };
    if (!o.amenities || Object.prototype.toString.call(o.amenities) !== '[object Array]') o.amenities = def.amenities.slice();
    for (var k in def) if (Object.prototype.hasOwnProperty.call(def, k) && o[k] == null) o[k] = def[k];
    if (o.earlyPolicy !== 'free' && o.earlyPolicy !== 'paid') o.earlyPolicy = 'no';
    if (o.latePolicy !== 'free' && o.latePolicy !== 'paid') o.latePolicy = 'no';
    return o;
  }
  function hbasicSet(o, sid) {
    sid = String(sid || shopKey439()); var cur = hbasicGet(sid);
    if (o) for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) cur[k] = o[k];
    var all = lsObj(LS_HBASIC); all[sid] = cur; lsSet(LS_HBASIC, JSON.stringify(all)); return cur;
  }
  function hbasicHtml439(o) {
    var h = '<div class="v439HbHead"><b>' + esc(t('hotelBasicHead')) + '</b></div>';
    h += '<div><span class="v439HbLbl">' + esc('편의시설') + '</span><div class="v439HbChips" id="v439HbChips">';
    for (var i = 0; i < AMEN.length; i++) {
      var on = o.amenities.indexOf(AMEN[i][0]) >= 0;
      h += '<button type="button" class="v439HbChip' + (on ? ' on' : '') + '" data-v439-amen="' + esc(AMEN[i][0]) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(t(AMEN[i][1])) + '</button>';
    }
    h += '</div></div>';
    h += '<div class="v439HbRow">' +
      '<label class="v439HbFld"><span>' + esc(t('checkInT')) + '</span><input type="time" id="v439HbCi" data-v439-hbf="checkIn" value="' + esc(o.checkIn) + '"></label>' +
      '<label class="v439HbFld"><span>' + esc(t('checkOutT')) + '</span><input type="time" id="v439HbCo" data-v439-hbf="checkOut" value="' + esc(o.checkOut) + '"></label>' +
      '</div>';
    h += '<div class="v439HbRow">' +
      '<label class="v439HbFld"><span>' + esc(t('earlyL') + ' · ' + t('baseTimeL')) + '</span><input type="time" id="v439HbEt" data-v439-hbf="earlyTime" value="' + esc(o.earlyTime) + '"></label>' +
      '<label class="v439HbFld"><span>' + esc(t('earlyL')) + '</span><select id="v439HbEp" data-v439-hbp="earlyPolicy">' +
      '<option value="no"' + (o.earlyPolicy === 'no' ? ' selected' : '') + '>' + esc(t('pNo')) + '</option>' +
      '<option value="free"' + (o.earlyPolicy === 'free' ? ' selected' : '') + '>' + esc(t('pFree')) + '</option>' +
      '<option value="paid"' + (o.earlyPolicy === 'paid' ? ' selected' : '') + '>' + esc(t('pPaid')) + '</option></select></label>' +
      '</div>';
    h += '<div class="v439HbRow">' +
      '<label class="v439HbFld"><span>' + esc(t('lateL') + ' · ' + t('baseTimeL')) + '</span><input type="time" id="v439HbLt" data-v439-hbf="lateTime" value="' + esc(o.lateTime) + '"></label>' +
      '<label class="v439HbFld"><span>' + esc(t('lateL')) + '</span><select id="v439HbLp" data-v439-hbp="latePolicy">' +
      '<option value="no"' + (o.latePolicy === 'no' ? ' selected' : '') + '>' + esc(t('pNo')) + '</option>' +
      '<option value="free"' + (o.latePolicy === 'free' ? ' selected' : '') + '>' + esc(t('pFree')) + '</option>' +
      '<option value="paid"' + (o.latePolicy === 'paid' ? ' selected' : '') + '>' + esc(t('pPaid')) + '</option></select></label>' +
      '</div>';
    return h;
  }
  function decorateHotelBasic439() {
    if (!ownerOpen()) return;
    var O = ownerState(); if (!O || O.step !== 'home') return;
    var body = el('v381OwnerBody'); if (!body) return;
    var plat = platOwner();
    var box = el('v439HotelBasic');
    if (plat !== 'hotel' || O.tab !== 'basic') {
      if (box && box.parentNode) box.parentNode.removeChild(box);
      return;
    }
    var sid = shopKey439();
    if (!box) {
      box = document.createElement('div'); box.id = 'v439HotelBasic'; box.setAttribute('data-sid', sid);
      box.innerHTML = hbasicHtml439(hbasicGet(sid));
      try { body.insertBefore(box, body.firstChild); } catch (e0) { }
      return;
    }
    if (box.getAttribute('data-sid') !== sid) { box.setAttribute('data-sid', sid); box.innerHTML = hbasicHtml439(hbasicGet(sid)); }
  }

  /* =====================================================================
     B12. 호텔 2. 섹션·품목 초슬림화
     ===================================================================== */
  function decorateHotelSlim439() {
    if (!ownerOpen()) return;
    var O = ownerState(); if (!O || O.step !== 'home') return;
    var body = el('v381OwnerBody'); if (!body) return;
    var plat = platOwner();
    var want = (plat === 'hotel' && O.tab === 'sections');
    if (want) { if (!body.classList.contains('v439HotelSlim')) body.classList.add('v439HotelSlim'); }
    else if (body.classList.contains('v439HotelSlim')) body.classList.remove('v439HotelSlim');
    var note = el('v439SlimNote');
    if (!want) { if (note && note.parentNode) note.parentNode.removeChild(note); return; }
    if (!note) {
      note = document.createElement('div'); note.id = 'v439SlimNote'; note.textContent = t('slimNote');
      var bar = el('v438ShortBar');
      try { if (bar && bar.parentNode === body) body.insertBefore(note, bar.nextSibling); else body.insertBefore(note, body.firstChild); } catch (e0) { }
    } else {
      var tx = t('slimNote'); if (note.textContent !== tx) note.textContent = tx;
      var bar2 = el('v438ShortBar');
      if (bar2 && bar2.parentNode === body && note.previousSibling !== bar2) { try { body.insertBefore(note, bar2.nextSibling); } catch (e1) { } }
    }
  }

  /* =====================================================================
     B6. 3. 시간표 — 다중 선택 시 편집창 항상 열림(selectedDate 자동 지정) · 섹션명 변경 보존
     ===================================================================== */
  var SCHED = { sid: '', idx: -1, name: '', date: '', slots: null, tpl: null };
  function cloneSlots(a) { var o = []; for (var i = 0; i < (a || []).length; i++) o.push({ time: a[i].time, capacity: a[i].capacity, reserved: a[i].reserved || 0, open: a[i].open !== false, full: !!a[i].full }); return o; }
  function scheduleFix439() {
    try {
      if (!ownerOpen()) return;
      var O = ownerState(); if (!O || O.step !== 'home' || O.tab !== 'schedule') return;
      var j = J381(); var secs = (O.form && O.form.sections) || [];
      /* 섹션명 변경/재저장으로 섹션 id 가 바뀐 경우: 같은 순번/이름 섹션으로 시간표·선택 상태 보존 */
      var foundId = false; for (var i = 0; i < secs.length; i++) if (String(secs[i].id) === String(O.schedSectionId)) foundId = true;
      if (!foundId && SCHED.sid) {
        var pickSec = null;
        if (SCHED.idx >= 0 && SCHED.idx < secs.length) pickSec = secs[SCHED.idx];
        if (!pickSec) { for (var k = 0; k < secs.length; k++) if (String(secs[k].name || '') === String(SCHED.name)) { pickSec = secs[k]; break; } }
        if (pickSec) {
          O.schedSectionId = String(pickSec.id);
          if (SCHED.date && !O.date) {
            O.date = SCHED.date;
            var tpl = SCHED.tpl && SCHED.tpl.length ? SCHED.tpl : SCHED.slots;
            if (tpl && tpl.length) { O._tpl416 = cloneSlots(tpl); O.slots = cloneSlots(tpl); }
          }
          try { j.owner.render(); } catch (eR) { }
        }
      }
      /* 현재 섹션·편집 상태 기록 */
      if (foundId || O.schedSectionId) {
        for (var q = 0; q < secs.length; q++) if (String(secs[q].id) === String(O.schedSectionId)) { SCHED.sid = String(O.schedSectionId); SCHED.idx = q; SCHED.name = String(secs[q].name || ''); }
      }
      if (O.date && O.slots && O.slots.length) { SCHED.date = O.date; SCHED.slots = cloneSlots(O.slots); }
      if (O._tpl416 && O._tpl416.length) SCHED.tpl = cloneSlots(O._tpl416);
      /* v408 드래그 다중 선택 중 selectedDate 비어 있으면 선택된 첫 날짜로 자동 지정 → 하단 편집창 항상 표시 */
      var drag = null; try { drag = (window.jb408Ux && window.jb408Ux.drag) ? window.jb408Ux.drag() : null; } catch (eD) { }
      if (drag && drag.active && drag.dates) {
        var sel = []; for (var d in drag.dates) if (Object.prototype.hasOwnProperty.call(drag.dates, d) && drag.dates[d]) sel.push(d);
        sel.sort();
        if (sel.length) {
          var first = sel[0];
          var need = (!O.date || sel.indexOf(O.date) < 0);
          if (need) {
            var prevDate = O.date; var prevSlots = cloneSlots(O.slots || []);
            O.date = first;
            var arr = (O.calDays && O.calDays[first]) || [];
            if (prevDate && prevDate !== first && prevSlots.length) { if (!O.calDays) O.calDays = {}; O.calDays[prevDate] = cloneSlots(prevSlots); }
            if (O._tpl416 && O._tpl416.length) O.slots = cloneSlots(O._tpl416);
            else if (arr.length) O.slots = arr.map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; });
            else if (!prevSlots.length) O.slots = [];
            try { j.owner.render(); } catch (eR2) { }
          }
        }
      }
    } catch (e) { }
  }

  /* =====================================================================
     호텔·투어 3번 탭 (오너 모드) — 3. 객실·요금 달력 / 3. 출발·회차 달력
     ===================================================================== */
  var HT = { hotelAnchor: '', tourYm: '', hSelType: '', hSel: {}, tSel: {}, tBulkTab: '', drag: null };
  function weekStart(s) { var d = parseD(s); var diff = (d.getDay() + 6) % 7; return iso(new Date(d.getFullYear(), d.getMonth(), d.getDate() - diff)); }
  function hotelWeekDays() { var ws = weekStart(HT.hotelAnchor || todayStr()); var out = []; for (var i = 0; i < 7; i++) out.push(addDaysStr(ws, i)); return out; }
  var WD_KO = ['일', '월', '화', '수', '목', '금', '토'];
  function wdKo(s) { return WD_KO[parseD(s).getDay()] || ''; }
  function hotelCal439Html() {
    var g = G429(); if (!g) return '';
    var s = g.state(); if (!s) return '';
    var days = hotelWeekDays(); var today = todayStr();
    var h = '<div class="v439HtHead"><b>' + esc(t('cal3Hotel')) + '</b></div>';
    h += '<div class="v439HtNav"><button type="button" data-v439-ht="hprev">' + esc(t('prevW')) + '</button><button type="button" data-v439-ht="htoday">' + esc(t('todayB')) + '</button><button type="button" data-v439-ht="hnext">' + esc(t('nextW')) + '</button><span class="v439HtRange">' + esc(mdStr(days[0]) + ' ~ ' + mdStr(days[6])) + '</span></div>';
    h += '<div class="v439CalHint">' + esc(t('calHint')) + '</div>';
    h += '<div class="v439CalTable" id="v439Hcal">';
    h += '<div class="v439CalHd"><div class="v439CalHdType">' + esc(t('calTotalEdit')) + '</div>';
    for (var d = 0; d < 7; d++) h += '<div class="v439CalHdDay' + (days[d] === today ? ' today' : '') + '"><b>' + esc(mdStr(days[d])) + '</b><em>' + esc(wdKo(days[d])) + '</em></div>';
    h += '</div>';
    for (var ti = 0; ti < s.types.length; ti++) {
      var ty = s.types[ti]; if (!ty) continue;
      var total = s.rooms.filter(function (r) { return String(r.typeId) === String(ty.id); }).length;
      h += '<div class="v439CalTrow"><div class="v439CalTinfo"><b>' + esc(String(ty.name || '')) + '</b><span class="v439CalTotal">' + esc(t('totalN', { n: total })) + '</span><label class="v439CalTotIn"><em>' + esc(t('calTotalEdit')) + '</em><input type="number" min="0" max="60" inputmode="numeric" data-v439-hctotal="' + esc(ty.id) + '" value="' + esc(String(total)) + '" aria-label="' + esc(String(ty.name || '') + ' ' + t('calTotalEdit')) + '"></label></div>';
      for (var c = 0; c < 7; c++) {
        var day = days[c];
        var blocked = g.calendar.typeBlocked(ty.id, day);
        var rem = g.calendar.typeRemaining(ty.id, day);
        var dr = g.calendar.rateOn(ty.id, day);
        var sel = !!(HT.hSel[ty.id] && HT.hSel[ty.id][day]);
        h += '<button type="button" class="v439CalCell' + (blocked ? ' blocked' : '') + (rem <= 0 && !blocked ? ' full' : '') + (day === today ? ' today' : '') + (sel ? ' v439Sel' : '') + '" data-v439-hcell="' + esc(ty.id + '|' + day) + '" aria-pressed="' + (sel ? 'true' : 'false') + '"><b>' + (blocked ? esc(t('closedB')) : esc(t('remainN', { n: rem }))) + '</b><span>/' + total + '</span>' + (dr != null ? '<em>' + esc(comma(dr)) + '</em>' : '') + '</button>';
      }
      h += '</div>';
    }
    h += '</div>';
    var seld = hSelDates439();
    if (HT.hSelType && seld.length) {
      var sty = null; for (var x = 0; x < s.types.length; x++) if (String(s.types[x].id) === String(HT.hSelType)) sty = s.types[x];
      h += '<div class="v439CalBulk" id="v439HcalBulk"><div class="v439CalBulkTop"><b>' + esc((sty ? String(sty.name || '') : '') + ' · ' + t('selDays', { n: seld.length })) + '</b><span>' + esc(mdStr(seld[0]) + (seld.length > 1 ? (' ~ ' + mdStr(seld[seld.length - 1])) : '')) + '</span></div>' +
        '<div class="v439CalBulkIn"><input type="number" min="0" step="50" inputmode="numeric" id="v439HcalRate" placeholder="' + esc(t('overrideRate')) + '" aria-label="' + esc(t('overrideRate')) + '"><button type="button" class="pri" data-v439-hbulk="rate">' + esc(t('applyRate')) + '</button></div>' +
        '<div class="v439CalBulkBtns"><button type="button" data-v439-hbulk="block">' + esc(t('blockB')) + '</button><button type="button" data-v439-hbulk="unblock">' + esc(t('unblockB')) + '</button><button type="button" data-v439-hbulk="clear">' + esc(t('resetRate')) + '</button><button type="button" data-v439-hbulk="cancel">' + esc(t('cancelB')) + '</button></div></div>';
    }
    return h;
  }
  function hSelDates439() {
    var out = []; var m = HT.hSel[HT.hSelType] || {};
    for (var k in m) if (Object.prototype.hasOwnProperty.call(m, k) && m[k]) out.push(k);
    out.sort(); return out;
  }
  /* ---- 투어 출발·회차 달력 ---- */
  function tourStoreAll() { return lsObj(LS_TOURSCHED); }
  function tourState(sid) {
    sid = String(sid || shopKey439()); var all = tourStoreAll(); var s = all[sid];
    if (!s || typeof s !== 'object') s = {};
    if (!s.closed || typeof s.closed !== 'object') s.closed = {};
    if (!s.off || typeof s.off !== 'object') s.off = {};
    if (!s.rates || typeof s.rates !== 'object') s.rates = {};
    if (!s.rounds || Object.prototype.toString.call(s.rounds) !== '[object Array]' || !s.rounds.length) {
      s.rounds = [];
      try {
        var g = G430(); var gs = g ? g.state() : null; var slots = (gs && gs.slots) || [];
        for (var i = 0; i < slots.length; i++) {
          var tm = String(slots[i].time || ''); var hh = Number(tm.split(':')[0] || 0);
          var lb = hh < 12 ? t('am') : t('pm');
          s.rounds.push({ id: String(slots[i].id || ('r' + i)), time: tm, label: lb, cap: Math.max(1, Math.round(num(slots[i].cap) || 10)) });
        }
      } catch (e0) { }
      if (!s.rounds.length) { s.rounds.push({ id: 'r_am', time: '08:00', label: t('am'), cap: 12 }); s.rounds.push({ id: 'r_pm', time: '13:00', label: t('pm'), cap: 10 }); }
      var hasAll = false; for (var k = 0; k < s.rounds.length; k++) if (!s.rounds[k].time) hasAll = true;
      if (!hasAll) s.rounds.push({ id: 'r_all', time: '', label: t('wholeDay'), cap: 20 });
      all[sid] = s; lsSet(LS_TOURSCHED, JSON.stringify(all));
    }
    return s;
  }
  function tourSave(sid, s) { sid = String(sid || shopKey439()); var all = tourStoreAll(); all[sid] = s; lsSet(LS_TOURSCHED, JSON.stringify(all)); }
  function tourRoundLabel(r) { var lb = String(r.label || ''); if (lb === '오전' || lb === 'am') lb = t('am'); if (lb === '오후' || lb === 'pm') lb = t('pm'); if (!r.time) return t('wholeDay'); return String(r.time) + (lb ? (' ' + lb) : ''); }
  function tourSelDates439() { var out = []; for (var k in HT.tSel) if (Object.prototype.hasOwnProperty.call(HT.tSel, k) && HT.tSel[k]) out.push(k); out.sort(); return out; }
  function tourCal439Html() {
    var s = tourState(); var ym = HT.tourYm || (todayStr().slice(0, 7));
    var y = Number(ym.slice(0, 4)), m = Number(ym.slice(5, 7));
    var firstWd = new Date(y, m - 1, 1).getDay(); var dim = new Date(y, m, 0).getDate();
    var h = '<div class="v439HtHead"><b>' + esc(t('cal3Tour')) + '</b></div>';
    h += '<div class="v439HtNav"><button type="button" data-v439-ht="tprev">◀</button><b>' + y + '년 ' + m + '월</b><button type="button" data-v439-ht="tnext">▶</button><button type="button" data-v439-ht="ttoday">' + esc(t('todayB')) + '</button></div>';
    /* 출발 회차 + 회차별 정원 */
    h += '<div class="v439HtRounds" id="v439HtRounds"><b style="font-size:12.5px;font-weight:900">' + esc(t('roundsHead')) + '</b>';
    for (var r = 0; r < s.rounds.length; r++) {
      var rd = s.rounds[r];
      h += '<div class="v439HtRound" data-v439-round="' + esc(rd.id) + '">' +
        '<input type="time" data-v439-rfield="time|' + esc(rd.id) + '" value="' + esc(String(rd.time || '')) + '" aria-label="' + esc(t('timeL')) + '">' +
        '<select data-v439-rfield="label|' + esc(rd.id) + '" aria-label="' + esc(t('labelL')) + '"><option value="' + esc(t('am')) + '"' + (String(rd.label) === '오전' || String(rd.label) === 'am' || String(rd.label) === t('am') ? ' selected' : '') + '>' + esc(t('am')) + '</option><option value="' + esc(t('pm')) + '"' + (String(rd.label) === '오후' || String(rd.label) === 'pm' || String(rd.label) === t('pm') ? ' selected' : '') + '>' + esc(t('pm')) + '</option><option value="' + esc(t('wholeDay')) + '"' + (!rd.time ? ' selected' : '') + '>' + esc(t('wholeDay')) + '</option></select>' +
        '<input type="number" min="1" max="99" inputmode="numeric" data-v439-rfield="cap|' + esc(rd.id) + '" value="' + esc(String(num(rd.cap) || 10)) + '" aria-label="' + esc(t('capL')) + '">' +
        '<span style="font-size:11px;font-weight:900;color:#64748B">' + esc(t('capL')) + ' ' + esc(String(num(rd.cap) || 10)) + '명</span>' +
        '</div>';
    }
    h += '<button type="button" class="v439HtAdd" id="v439HtAddRound" data-v439-addround="1">' + esc(t('addRound')) + '</button></div>';
    h += '<div class="v439CalHint">' + esc(t('tourCalHint')) + '</div>';
    h += '<div class="v439HtMon" id="v439HtMon">';
    for (var w = 0; w < 7; w++) h += '<span class="v439HtWd">' + WD_KO[w] + '</span>';
    for (var b = 0; b < firstWd; b++) h += '<span class="v439HtDay blank"></span>';
    for (var d = 1; d <= dim; d++) {
      var ds = y + '-' + ('0' + m).slice(-2) + '-' + ('0' + d).slice(-2);
      var isOff = !!s.off[ds]; var isClosed = !!s.closed[ds]; var rt = s.rates[ds];
      var sel = !!HT.tSel[ds];
      var sub = isOff ? t('offTag') : (isClosed ? t('closedTag') : (rt ? (t('adultL') + ' ' + comma(rt.adult || 0)) : t('roundsN', { n: s.rounds.length })));
      h += '<button type="button" class="v439HtDay' + (isOff ? ' off' : '') + (isClosed && !isOff ? ' closed' : '') + (sel ? ' v439Sel' : '') + '" data-v439-tcal="' + esc(ds) + '" aria-pressed="' + (sel ? 'true' : 'false') + '"><b>' + d + '</b><small>' + esc(sub) + '</small></button>';
    }
    h += '</div>';
    var tsel = tourSelDates439();
    if (tsel.length) {
      h += '<div class="v439CalBulk" id="v439TourBulk"><div class="v439CalBulkTop"><b>' + esc(t('selDays', { n: tsel.length })) + '</b><span>' + esc(mdStr(tsel[0]) + (tsel.length > 1 ? (' ~ ' + mdStr(tsel[tsel.length - 1])) : '')) + '</span></div>' +
        '<div class="v439PrRow"><label class="v439PrFld"><span>' + esc(t('adultRate')) + '</span><input type="number" min="0" step="50" inputmode="numeric" id="v439TourAdultRate" placeholder="' + esc(t('adultRate')) + '"></label>' +
        '<label class="v439PrFld"><span>' + esc(t('childRate')) + '</span><input type="number" min="0" step="50" inputmode="numeric" id="v439TourChildRate" placeholder="' + esc(t('childRate')) + '"></label></div>' +
        '<div class="v439CalBulkBtns"><button type="button" class="pri" data-v439-tbulk="rate">' + esc(t('applyRate')) + '</button><button type="button" data-v439-tbulk="closed">' + esc(t('closeDate')) + '</button><button type="button" data-v439-tbulk="off">' + esc(t('weatherOff')) + '</button><button type="button" data-v439-tbulk="release">' + esc(t('releaseDate')) + '</button><button type="button" data-v439-tbulk="clearRate">' + esc(t('resetRate')) + '</button><button type="button" data-v439-tbulk="cancel">' + esc(t('cancelB')) + '</button></div></div>';
    }
    return h;
  }
  function decorateOwnerTab3() {
    if (!ownerOpen()) return;
    var O = ownerState(); if (!O || O.step !== 'home') return;
    var body = el('v381OwnerBody'); if (!body) return;
    var t3 = qs('#v393OwnerTabs .v381Tab[data-tab="schedule"]');
    var plat = platOwner();
    var isHT = (plat === 'hotel' || plat === 'tour');
    var tabIsSched = (O.tab === 'schedule');
    /* 탭 이름 */
    if (t3) {
      var lab = plat === 'hotel' ? t('cal3Hotel') : (plat === 'tour' ? t('cal3Tour') : '');
      if (isHT) { if (t3.textContent !== lab) t3.textContent = lab; }
      else { var old = t('tab3Old'); if (plat === 'massage') { try { if (window.jb426Massage && jb426Massage.term) { var term = jb426Massage.term('scheduleTab'); if (term) old = term; } } catch (e0) { } } }
    }
    var ht = el('v439HT');
    if (!isHT || !tabIsSched) {
      if (ht && ht.parentNode) ht.parentNode.removeChild(ht);
      if (body.classList.contains('v439HTSched')) body.classList.remove('v439HTSched');
      return;
    }
    if (!body.classList.contains('v439HTSched')) body.classList.add('v439HTSched');
    var html = plat === 'hotel' ? hotelCal439Html() : tourCal439Html();
    var sig = plat + '|' + shopKey439() + '|' + (plat === 'hotel' ? (HT.hotelAnchor + '|' + JSON.stringify(HT.hSel) + '|' + HT.hSelType + '|' + JSON.stringify(G429() ? G429().state() : {})) : (HT.tourYm + '|' + JSON.stringify(HT.tSel) + '|' + JSON.stringify(tourState())));
    if (!ht) {
      ht = document.createElement('div'); ht.id = 'v439HT';
      body.insertBefore(ht, body.firstChild);
    }
    if (ht.getAttribute('data-sig') !== sig) {
      try { var ae = document.activeElement; if (ae && ht.contains(ae) && (ae.tagName === 'INPUT' || ae.tagName === 'SELECT' || ae.tagName === 'TEXTAREA')) return; } catch (eAE) { }
      ht.innerHTML = html; ht.setAttribute('data-sig', sig);
    }
  }

  /* =====================================================================
     호텔 POS · 투어 POS
     ===================================================================== */
  var POSX = { stay: null, tourOpen: '', tourAdults: 2, tourChildren: 0, tourRound: '', tourPanel: '' };
  var HOTEL_DEFAULT_POSONLY = null;
  function hotelPosOnly() { try { var g = G429(); return g ? g.state().posOnly : []; } catch (e) { return []; } }
  function cartPush439(line) {
    try {
      var u = U417(); if (!u || !u.pos || !u.pos.cart) return false;
      var c = u.pos.cart();
      if (!c.lines) c.lines = [];
      c.lines.push(line);
      try { if (u.renderPos) u.renderPos(true); } catch (e0) { }
      return true;
    } catch (e1) { return false; }
  }
  function posToast439(m) { toast(m); }
  function depositsAll() { return lsObj(LS_DEPOSIT); }
  function depositOf(bookingId) {
    var all = depositsAll(); var d = all[String(bookingId)] || { amount: 500, taken: false, returned: false, deducted: 0 };
    if (d.amount == null) d.amount = 500;
    return d;
  }
  function depositSet(bookingId, patch) {
    var all = depositsAll(); var d = depositOf(bookingId);
    for (var k in patch) if (Object.prototype.hasOwnProperty.call(patch, k)) d[k] = patch[k];
    all[String(bookingId)] = d; lsSet(LS_DEPOSIT, JSON.stringify(all)); return d;
  }
  function loadStay439(bookingId) {
    try {
      var b = findBooking439(bookingId); var hb = findHotelBooking439(bookingId);
      if (!b && hb) b = hb.b;
      if (!b) return false;
      var st = null; try { var g = G429(); st = g ? g.state() : null; } catch (e00) { }
      if (hb && hb.st) st = hb.st;
      var room = null; if (st && b.roomId) { for (var i = 0; i < st.rooms.length; i++) if (String(st.rooms[i].id) === String(b.roomId)) room = st.rooms[i]; }
      var ty = null; if (st && room) { for (var t = 0; t < st.types.length; t++) if (String(st.types[t].id) === String(room.typeId)) ty = st.types[t]; }
      var nights = Math.max(1, Math.round(num(b.nights) || 1));
      var rate = num(b.total) || (ty ? num(ty.rate) * nights : 0);
      var memo = String(b.memo || '');
      var hasEarly = /얼리/.test(memo); var hasLate = /레이트/.test(memo);
      var guests = Math.max(1, Math.round(num(b.partySize) || num(b.guests) || (room ? num(room.cap) : 2)));
      var hasBf = /조식/.test(memo) || (b.options && String(b.options).indexOf('op_bf') >= 0);
      var roomLabelTxt = room ? (trimStr(room.name) ? String(room.name) : ((room.building ? room.building + ' ' : '') + String(room.no) + '호')) : String(b.roomNo || '-');
      var bfSup = ty ? num(ty.bfSup) : 0;
      POSX.stay = { bookingId: String(bookingId), guest: String(b.guest || b.userName || '손님'), roomLabel: roomLabelTxt, nights: nights, guests: guests, breakfast: hasBf, roomRate: rate, bfSup: bfSup, early: hasEarly, late: hasLate, earlyFee: hasEarly ? 200 : 0, lateFee: hasLate ? 200 : 0, checkIn: String(b.checkIn || b.date || ''), memo: memo };
      /* POS 장바구니에 예약 연결 + 객실 요금 자동 로드 */
      try {
        var u = U417(); if (u && u.pos && u.pos.cart) {
          var c = u.pos.cart(); c.bookingId = String(bookingId); c.bookingKey = ''; c.name = POSX.stay.guest; c.walkin = false;
          c.lines = [];
          if (rate > 0) c.lines.push({ kind: 'manual', id: 'stay_' + bookingId, name: '객실 요금 · ' + roomLabelTxt + ' · ' + nights + '박', price: Math.round(rate), qty: 1, sectionId: '' });
          if (hasBf && bfSup > 0) c.lines.push({ kind: 'manual', id: 'bf_' + bookingId, name: '조식 포함 차액 · ' + guests + '명', price: Math.round(bfSup * guests), qty: 1, sectionId: '' });
          if (hasEarly) c.lines.push({ kind: 'manual', id: 'early_' + bookingId, name: '얼리 체크인 추가금', price: 200, qty: 1, sectionId: '' });
          if (hasLate) c.lines.push({ kind: 'manual', id: 'late_' + bookingId, name: '레이트 체크아웃 추가금', price: 200, qty: 1, sectionId: '' });
        }
      } catch (e1) { }
      try { var u2 = U417(); if (u2 && u2.pos && u2.pos.setTab) u2.pos.setTab('pay'); } catch (e2) { }
      try { var u3 = U417(); if (u3 && u3.posShow) u3.posShow(true); } catch (e3) { }
      try { var u4 = U417(); if (u4 && u4.renderPos) u4.renderPos(true); } catch (e4) { }
      return true;
    } catch (e) { return false; }
  }
  function stayCardHtml439() {
    var s = POSX.stay; if (!s) return '';
    var dep = depositOf(s.bookingId);
    var h = '<div class="v439StayCard" id="v439StayCard" data-booking="' + esc(s.bookingId) + '">';
    h += '<div class="v439StayRow"><span>' + esc(t('stayHead')) + '</span><b id="v439StayGuest">' + esc(s.guest) + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('roomNoL')) + '</span><b id="v439StayRoom">' + esc(s.roomLabel) + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('nightsL') + ' · ' + t('guestsL')) + '</span><b>' + esc(s.nights + '박 · ' + s.guests + '명') + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('bfL')) + '</span><b id="v439StayBf">' + esc(s.breakfast ? ('포함 (+' + comma(s.bfSup) + ')') : '미포함') + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('roomRateL')) + '</span><b id="v439StayRate">' + esc(comma(s.roomRate)) + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('earlyFeeL')) + '</span><b>' + esc(s.early ? ('+' + comma(s.earlyFee)) : '-') + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('lateFeeL')) + '</span><b>' + esc(s.late ? ('+' + comma(s.lateFee)) : '-') + '</b></div>';
    h += '<div class="v439StayRow"><span>' + esc(t('depositL')) + ' <input type="number" class="v439DepIn" id="v439DepAmt" min="0" step="50" inputmode="numeric" value="' + esc(String(num(dep.amount) || 500)) + '"></span><b id="v439DepSt">' + esc(dep.taken ? (dep.returned ? ('반환 ' + comma(dep.deducted || dep.amount)) : ('수령 ' + comma(dep.amount) + (dep.deducted > 0 ? (' · 차감 ' + comma(dep.deducted)) : ''))) : '미수령') + '</b></div>';
    h += '<div class="v439StayBtns"><button type="button" data-v439-dep="take">' + esc(t('depTake')) + '</button><button type="button" data-v439-dep="return">' + esc(t('depReturn')) + '</button><button type="button" data-v439-dep="deduct">' + esc(t('depDeduct')) + '</button><button type="button" data-v439-dep="extra">' + esc(t('addCharge')) + '</button><button type="button" data-v439-dep="receipt">' + esc(t('checkoutRc')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function trCls440(s) { return ''; }  function decoratePos439() {
    if (!posOpen()) return;
    var pos = el('v417Pos'); if (!pos) return;
    var plat = platPos();
    var body = el('v417PosBody'); if (!body) return;
    var main = el('v419PosMain'); if (!main) return;
    var tab = ''; try { tab = String(U417().pos.tab() || 'pay'); } catch (e0) { }
    /* 기존 패널 제거 (렌더마다 새로 만듦) */
    var oldH = el('v439PosHotel'); if (oldH && oldH.parentNode) oldH.parentNode.removeChild(oldH);
    var oldT = el('v439PosTour'); if (oldT && oldT.parentNode) oldT.parentNode.removeChild(oldT);
    var oldS = el('v439StayCard'); if (oldS && oldS.parentNode) oldS.parentNode.removeChild(oldS);
    if (!(plat === 'hotel' && tab === 'resv')) { var oldR = el('v439PosResv'); if (oldR && oldR.parentNode) oldR.parentNode.removeChild(oldR); }

    if (!(plat === 'hotel' && tab === 'pay') && pos.classList.contains('v439HotelPosPay')) pos.classList.remove('v439HotelPosPay');
    if (plat === 'hotel' && tab === 'pay') {
      /* 호텔: 매장 섹션(고객 메뉴) 숨김 → POS 전용 항목만 */
      if (!pos.classList.contains('v439HotelPosPay')) pos.classList.add('v439HotelPosPay');
      var cats = el('v419PosCats'); if (cats) cats.classList.add('v439Hidden');
      var grid = el('v419PosGrid'); if (grid) grid.classList.add('v439Hidden');
      var manual = el('v419Manual'); if (manual) manual.classList.remove('v439Hidden');
      if (!el('v439PosHotel')) {
        var items = hotelPosOnly();
        var h = '<div id="v439PosHotel"><div class="v439PosHead"><b>' + esc(t('posOnlyHead')) + '</b><button type="button" class="v439PosManualBtn" data-v439-posmanual="1">' + esc(t('manualB')) + '</button></div><div class="v439PoGrid">';
        for (var i = 0; i < items.length; i++) h += '<button type="button" class="v439PoTile" data-v439-hpos="' + esc(items[i].id) + '"><b>' + esc(String(items[i].name || '')) + '</b><span>+' + esc(comma(items[i].price)) + '</span></button>';
        h += '</div></div>';
        var wrap = document.createElement('div'); wrap.innerHTML = h;
        var node = wrap.firstChild;
        try { main.insertBefore(node, main.firstChild); } catch (e1) { main.appendChild(node); }
      }
      /* 투숙 카드 — 장바구니 위 */
      if (POSX.stay) {
        var cart = el('v419PosCart');
        if (cart) { var w2 = document.createElement('div'); w2.innerHTML = stayCardHtml439(); var sc = w2.firstChild; if (sc) cart.insertBefore(sc, cart.firstChild); }
      }
    } else if (plat === 'hotel' && tab === 'resv') {
      var f421 = el('v421ResvForm'); if (f421) f421.classList.add('v439Hidden');
      var slotsEl = el('v417PosSlots'); if (slotsEl) slotsEl.classList.add('v439Hidden');
      var secHead = main.querySelector('.v417PosSec'); if (secHead) secHead.classList.add('v439Hidden');
      var emptyEl = el('v417PosSlotsEmpty'); if (emptyEl) emptyEl.classList.add('v439Hidden');
      injectHotelResv439(main);
    } else if (plat === 'tour' && tab === 'pay') {
      /* 투어 전용 — 마사지/식당 전용(강도 등) 숨김 */
      var req = el('v426CartReq'); if (req) req.classList.add('v439Hidden');
      var cats2 = el('v419PosCats'); if (cats2) cats2.classList.remove('v439Hidden');
      if (!el('v439PosTour')) {
        var rounds = tourState().rounds;
        if (!POSX.tourRound && rounds.length) POSX.tourRound = String(rounds[0].id);
        var th = '<div id="v439PosTour"><div class="v439PosHead"><b>' + esc(t('tourPri')) + '</b></div>' +
          '<div class="v439TourRow"><span>' + esc(t('roundL')) + '</span><select id="v439TourRound" data-v439-tourround="1" style="min-height:30px;border-radius:8px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:11.5px;font-weight:800;padding:0 5px">';
        for (var r = 0; r < rounds.length; r++) th += '<option value="' + esc(rounds[r].id) + '"' + (String(POSX.tourRound) === String(rounds[r].id) ? ' selected' : '') + '>' + esc(tourRoundLabel(rounds[r])) + '(정원 ' + esc(String(num(rounds[r].cap) || 0)) + ')</option>';
        th += '</select></div>' +
          '<div class="v439TourRow"><span>' + esc(t('adultL')) + '</span><span class="v439Step"><button type="button" data-v439-tstep="a|-1">−</button><b id="v439TourA">' + POSX.tourAdults + '</b><button type="button" data-v439-tstep="a|1">+</button></span>' +
          '<span>' + esc(t('childL')) + '</span><span class="v439Step"><button type="button" data-v439-tstep="c|-1">−</button><b id="v439TourC">' + POSX.tourChildren + '</b><button type="button" data-v439-tstep="c|1">+</button></span>' +
          '<button type="button" data-v439-tadd="1" style="min-height:30px;padding:0 10px;border-radius:8px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer">' + esc(t('addCartB')) + '</button></div>' +
          '<div class="v439TourRow"><button type="button" data-v439-tpanel="pickup">' + esc(t('pickupAssign')) + '</button><button type="button" data-v439-tpanel="qr">' + esc(t('voucherQr')) + '</button><button type="button" class="warn" data-v439-tpanel="cancel">' + esc(t('weatherCancel')) + '</button></div>' +
          tourPanelHtml439() + '</div>';
        var w3 = document.createElement('div'); w3.innerHTML = th;
        try { main.insertBefore(w3.firstChild, main.firstChild); } catch (e2) { main.appendChild(w3.firstChild); }
      }
      var cats3 = el('v426CartReq'); if (cats3) cats3.classList.add('v439Hidden');
    }
  }
  function tourPanelHtml439() {
    if (!POSX.tourPanel) return '';
    var g = G430(); if (!g) return '';
    var s = g.state(); var today = todayStr();
    var list = []; for (var i = 0; i < s.bookings.length; i++) { var b = s.bookings[i]; if (b && String(b.date) === today && b.status !== 'cancelled') list.push(b); }
    var h = '<div class="v439TourPanel" id="v439TourPanel" data-kind="' + esc(POSX.tourPanel) + '">';
    if (POSX.tourPanel === 'pickup') {
      if (!list.length) h += '<div class="v439TourRow">오늘 픽업 손님이 없어요</div>';
      for (var p = 0; p < list.length; p++) {
        var b1 = list[p];
        var veh = ''; for (var v = 0; v < s.vehicles.length; v++) if (String(s.vehicles[v].id) === String(b1.vehicleId)) veh = String(s.vehicles[v].name || '');
        h += '<div class="v439TourRow"><b>' + esc(String(b1.guest || '손님')) + '</b><span>' + esc(String(b1.pickupTime || '-') + ' · ' + String(b1.pickupHotel || '직접 집결') + ' · ' + (veh || '배차 전')) + '</span>' +
          '<select data-v439-tveh="' + esc(b1.id) + '" style="min-height:28px;border-radius:7px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:inherit;font-family:inherit;font-size:10.5px;font-weight:800"><option value="">배차</option>';
        for (var v2 = 0; v2 < s.vehicles.length; v2++) h += '<option value="' + esc(s.vehicles[v2].id) + '"' + (String(b1.vehicleId) === String(s.vehicles[v2].id) ? ' selected' : '') + '>' + esc(String(s.vehicles[v2].name || '')) + '</option>';
        h += '</select></div>';
      }
    } else if (POSX.tourPanel === 'qr') {
      if (!list.length) h += '<div class="v439TourRow">오늘 투어 예약이 없어요</div>';
      for (var q = 0; q < list.length; q++) {
        var b2 = list[q];
        h += '<div class="v439TourRow"><b>' + esc(String(b2.guest || '손님')) + '</b><span>' + esc(String(b2.code || '')) + ' · ' + esc(String(b2.adults || 1) + '성인 ' + String(b2.children || 0) + '아동') + '</span>' +
          '<button type="button" data-v439-tcheck="' + esc(b2.id) + '">' + esc(b2.status === 'checked' || b2.status === 'done' ? t('checkinDone') : '체크인') + '</button></div>';
      }
    } else if (POSX.tourPanel === 'cancel') {
      if (!list.length) h += '<div class="v439TourRow">오늘 투어 예약이 없어요</div>';
      for (var c = 0; c < list.length; c++) {
        var b3 = list[c];
        h += '<div class="v439TourRow"><b>' + esc(String(b3.guest || '손님')) + '</b><span>' + esc(String(b3.code || '')) + '</span><button type="button" class="warn" data-v439-tcancel="' + esc(b3.id) + '">' + esc(t('weatherCancelB')) + '</button></div>';
      }
    }
    h += '</div>';
    return h;
  }
  /* ---- 호텔 POS 예약 탭 UI ---- */
  var HR = { ci: '', co: '', typeId: '', guests: 2, name: '', memo: '', late: false };
  function hrState() {
    if (!HR.ci) HR.ci = todayStr();
    if (!HR.co || HR.co <= HR.ci) HR.co = addDaysStr(HR.ci, 1);
    return HR;
  }
  function injectHotelResv439(main) {
    if (!el('v419PosMain')) return;
    if (el('v439PosResv')) return;
    var r = hrState(); var g = G429(); if (!g) return;
    var st = g.state();
    if (!HR.typeId && st.types.length) HR.typeId = String(st.types[0].id);
    var nights = daysBetween(r.ci, r.co);
    var h = '<div class="v439PosResv" id="v439PosResv"><b class="v439PrHead">' + esc(t('hotelResvHead')) + '</b>';
    h += '<div class="v439PrRow"><label class="v439PrFld"><span>' + esc(t('ciL')) + '</span><input type="date" id="v439HrCi" value="' + esc(r.ci) + '" aria-label="' + esc(t('ciL')) + '"></label>' +
      '<label class="v439PrFld"><span>' + esc(t('coL')) + ' · ' + nights + '박</span><input type="date" id="v439HrCo" value="' + esc(r.co) + '" aria-label="' + esc(t('coL')) + '"></label></div>';
    h += '<div><span style="font-size:10.5px;font-weight:900;color:#7A5C00">' + esc(t('restRooms') + ' · ' + mdStr(r.ci) + ' · ' + nights + '박') + '</span><div class="v439PrTypes" id="v439HrTypes">';
    for (var i = 0; i < st.types.length; i++) {
      var ty = st.types[i]; var free = 0;
      var rooms = []; for (var k = 0; k < st.rooms.length; k++) if (String(st.rooms[k].typeId) === String(ty.id)) rooms.push(st.rooms[k]);
      for (var ri = 0; ri < rooms.length; ri++) {
        var ok = true;
        for (var n = 0; n < nights; n++) { var dd = addDaysStr(r.ci, n); if (g.calendar.typeBlocked(ty.id, dd)) { ok = false; break; } if (g.calendar.typeRemaining(ty.id, dd) <= 0) { ok = false; break; } if (hasBooking439(st, rooms[ri].id, dd)) { ok = false; break; } }
        if (ok) free++;
      }
      h += '<button type="button" class="v439PrType' + (String(HR.typeId) === String(ty.id) ? ' on' : '') + '" data-v439-hrtype="' + esc(ty.id) + '"><b>' + esc(String(ty.name || '')) + '</b><span>' + esc(t('remainN', { n: free }) + ' · ' + comma(num(ty.rate))) + '</span></button>';
    }
    h += '</div></div>';
    h += '<div class="v439PrRow"><label class="v439PrFld"><span>' + esc(t('guestsL')) + '</span><input type="number" id="v439HrGuests" min="1" max="20" inputmode="numeric" value="' + esc(String(r.guests)) + '" aria-label="' + esc(t('guestsL')) + '"></label>' +
      '<label class="v439PrFld"><span>' + esc(t('guestNameL')) + '</span><input type="text" id="v439HrName" maxlength="24" value="' + esc(r.name) + '" placeholder="' + esc(t('guestNameL')) + '" aria-label="' + esc(t('guestNameL')) + '"></label></div>';
    h += '<label class="v439PrFld"><span>' + esc(t('memoL')) + '</span><input type="text" id="v439HrMemo" maxlength="80" value="' + esc(r.memo) + '" placeholder="' + esc(t('memoL')) + '" aria-label="' + esc(t('memoL')) + '"></label>';
    h += '<label style="display:flex;align-items:center;gap:6px;font-size:11px;font-weight:900"><input type="checkbox" id="v439HrLate"' + (r.late ? ' checked' : '') + ' style="width:17px;height:17px;margin:0">' + esc(t('lateChk')) + '</label>';
    h += '<button type="button" class="v439PrSave" id="v439HrSave" data-v439-hrsave="1">' + esc(t('resvBtn')) + '</button>';
    /* 오늘 빈 방 1탭 체크인 */
    var today = todayStr(); var vacant = [];
    for (var q = 0; q < st.rooms.length; q++) { var rm = st.rooms[q]; if (rm.status === 'vacant' && !hasBooking439(st, rm.id, today)) vacant.push(rm); }
    h += '<div style="font-size:11px;font-weight:900;color:#065F46">' + esc(t('todayEmpty')) + '</div><div class="v439PrQuick" id="v439HrQuick">';
    for (var v = 0; v < vacant.length && v < 12; v++) {
      var lbl = trimStr(vacant[v].name) ? vacant[v].name : ((vacant[v].building ? vacant[v].building + ' ' : '') + vacant[v].no + '호');
      h += '<button type="button" data-v439-hrcheckin="' + esc(vacant[v].id) + '">' + esc(lbl + ' 체크인') + '</button>';
    }
    h += '</div></div>';
    var w = document.createElement('div'); w.innerHTML = h;
    try { main.insertBefore(w.firstChild, main.firstChild); } catch (e0) { main.appendChild(w.firstChild); }
  }
  function hasBooking439(st, roomId, date) {
    for (var i = 0; i < st.bookings.length; i++) {
      var b = st.bookings[i]; if (!b || b.status === 'cancelled') continue;
      if (String(b.roomId) !== String(roomId)) continue;
      var end = addDaysStr(b.checkIn, b.nights);
      if (String(b.checkIn) <= date && date < end) return true;
    }
    return false;
  }
  function hotelResvSave439() {
    try {
      var r = hrState(); var g = G429(); if (!g) return false;
      var ci = el('v439HrCi') ? String(el('v439HrCi').value || '') : r.ci;
      var co = el('v439HrCo') ? String(el('v439HrCo').value || '') : r.co;
      if (!validDate(ci) || !validDate(co) || co <= ci) { toast('날짜를 확인해 주세요'); return false; }
      var nights = daysBetween(ci, co);
      var st = g.state(); var ty = null; for (var i = 0; i < st.types.length; i++) if (String(st.types[i].id) === String(HR.typeId)) ty = st.types[i];
      if (!ty) { toast('객실 타입을 골라 주세요'); return false; }
      var pick = null;
      for (var k = 0; k < st.rooms.length; k++) {
        var rm = st.rooms[k]; if (String(rm.typeId) !== String(ty.id)) continue;
        var ok = true;
        for (var n = 0; n < nights; n++) { var dd = addDaysStr(ci, n); if (g.calendar.typeBlocked(ty.id, dd) || hasBooking439(st, rm.id, dd)) { ok = false; break; } }
        if (ok) { pick = rm; break; }
      }
      if (!pick) { toast('남은 방이 없어요'); return false; }
      var guests = el('v439HrGuests') ? Math.max(1, Math.round(num(el('v439HrGuests').value) || 2)) : r.guests;
      var name = el('v439HrName') ? trimStr(el('v439HrName').value || '') : r.name;
      var memo = el('v439HrMemo') ? trimStr(el('v439HrMemo').value || '') : r.memo;
      var late = el('v439HrLate') ? !!el('v439HrLate').checked : r.late;
      if (late) memo = (memo ? (memo + ' · ') : '') + '레이트 체크아웃';
      var b = g.bookings.add({ roomId: pick.id, guest: name || '전화 예약', checkIn: ci, nights: nights, memo: memo, source: 'pos_manual', status: 'reserved' });
      /* 예약 현황 목록에도 즉시 추가 (레이트 배지 대상) */
      try {
        var w = W389(); var stw = w && w.state ? w.state() : null;
        if (stw && Object.prototype.toString.call(stw.bookings) === '[object Array]') {
          stw.bookings.unshift({ bookingId: 'hb_' + b.id, id: 'hb_' + b.id, roomId: pick.id, shopId: shopKey439(), shopName: '', date: ci, time: '15:00', partySize: guests, sectionName: String(ty.name || ''), itemName: (trimStr(pick.name) ? pick.name : (pick.no + '호')) + ' · ' + nights + '박', totalPrice: num(b.total), currency: 'THB', userName: name || '전화 예약', userCard: { name: name || '전화 예약' }, status: 'approved', memo: memo, source: 'pos_manual', hotelManual: true, nights: nights, late: late, createdAt: Date.now() });
        }
      } catch (eW) { }
      HR.name = ''; HR.memo = ''; HR.late = false;
      try { var u = U417(); if (u && u.renderPos) u.renderPos(true); } catch (eR) { }
      toast('예약을 등록했어요 · ' + (trimStr(pick.name) ? pick.name : (pick.no + '호')) + ' · ' + ci + ' ~ ' + co + ' (' + nights + '박)');
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     예약 현황: 호텔 손님 클릭 → POS 연동 + 레이트 배지
     ===================================================================== */
  function decorateOwin439() {
    try {
      var win = el('v389Win'); if (!win || win.hidden) return;
      var cards = qsa('.v389Bk[data-v389-bk]', win);
      for (var i = 0; i < cards.length; i++) {
        var card = cards[i]; var id = String(card.getAttribute('data-v389-bk') || '');
        var b = findBooking439(id) || findBookingEl439(card);
        var isLate = false;
        try { var memo = String((b && b.memo) || ''); if (/레이트/.test(memo) || (b && b.late)) isLate = true; } catch (e0) { }
        if (!isLate) { var tx0 = String(card.textContent || ''); if (/레이트/.test(tx0)) isLate = true; }
        if (isLate && !card.querySelector('.v439LateBadge')) {
          var bd = document.createElement('span'); bd.className = 'v439LateBadge'; bd.textContent = t('lateBadge');
          var acts = card.querySelector('.v389BkActs'); if (acts && acts.parentNode) acts.parentNode.insertBefore(bd, acts); else card.appendChild(bd);
        }
      }
    } catch (e) { }
  }
  function findBookingEl439(card) {
    try {
      var id = String(card.getAttribute('data-v389-bk') || '');
      var w = W389(); var stw = w && w.state ? w.state() : null;
      if (stw && stw.bookings) for (var i = 0; i < stw.bookings.length; i++) if (String(stw.bookings[i].bookingId || stw.bookings[i].id || '') === id) return stw.bookings[i];
      var txt = String(card.textContent || '');
      return { bookingId: id, memo: txt, guest: (card.querySelector('b') ? card.querySelector('b').textContent : '손님') };
    } catch (e) { return null; }
  }

  /* =====================================================================
     이벤트 (window capture) — 오너 탭3 · 호텔 기본정보 · POS · 예약현황 · 후기
     ===================================================================== */
  function onWinClick439(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* ---- 예약 현황 호텔 손님 클릭 → POS 투숙 카드 자동 로드 ---- */
      {
        var bk = tg.closest('#v389Win .v389Bk[data-v389-bk]');
        if (bk) {
          var bid = String(bk.getAttribute('data-v389-bk') || '');
          var hbCheck = findHotelBooking439(bid); var wbCheck = findBooking439(bid);
          var looksHotel = !!hbCheck || (wbCheck && (wbCheck.hotelManual || (wbCheck.nights != null && wbCheck.nights > 0))) || isHotelMode();
          if (looksHotel) { try { setTimeout(function () { loadStay439(bid); }, 60); } catch (e0) { } }
        }
      }
      /* ---- 후기 작성하기 ---- */
      if (tg.closest('[data-v439-review]')) { ev.preventDefault(); ev.stopPropagation(); openReviewTab439(); return; }
      /* ---- POS 공통 바 [← 뒤로] · [닫기] · [저장하기] ---- */
      if (tg.closest('[data-v439-posback]') || tg.closest('[data-v439-posclose]')) {
        ev.preventDefault(); ev.stopPropagation();
        var uP = U417(); if (uP && uP.posShow) uP.posShow(false); return;
      }
      if (tg.closest('[data-v439-possav]')) {
        ev.preventDefault(); ev.stopPropagation();
        var uSv = U417(); if (uSv && uSv.renderPos) uSv.renderPos(true); toast('저장되었습니다'); return;
      }
      /* ---- 호텔 기본 정보 ---- */
      var am = tg.closest('[data-v439-amen]');
      if (am) {
        ev.preventDefault(); ev.stopPropagation();
        var key = String(am.getAttribute('data-v439-amen') || '');
        var cur = hbasicGet(); var arr = cur.amenities.slice(); var ix = arr.indexOf(key);
        if (ix >= 0) arr.splice(ix, 1); else arr.push(key);
        hbasicSet({ amenities: arr });
        var on = ix < 0; if (on) am.classList.add('on'); else am.classList.remove('on');
        am.setAttribute('aria-pressed', on ? 'true' : 'false');
        return;
      }
      /* ---- 오너 탭3: 주/월 이동 ---- */
      var ht = tg.closest('[data-v439-ht]');
      if (ht) {
        ev.preventDefault(); ev.stopPropagation();
        var act = String(ht.getAttribute('data-v439-ht') || '');
        if (act === 'hprev') HT.hotelAnchor = addDaysStr(HT.hotelAnchor || todayStr(), -7);
        else if (act === 'hnext') HT.hotelAnchor = addDaysStr(HT.hotelAnchor || todayStr(), 7);
        else if (act === 'htoday') HT.hotelAnchor = todayStr();
        else if (act === 'tprev' || act === 'tnext' || act === 'ttoday') {
          var ym = HT.tourYm || todayStr().slice(0, 7);
          if (act === 'ttoday') ym = todayStr().slice(0, 7);
          else { var yy = Number(ym.slice(0, 4)), mm = Number(ym.slice(5, 7)) + (act === 'tnext' ? 1 : -1); var dt = new Date(yy, mm - 1, 1); ym = dt.getFullYear() + '-' + pad2(dt.getMonth() + 1); }
          HT.tourYm = ym;
        }
        forceRedrawHT439(); return;
      }
      /* ---- 오너 호텔 달력 일괄 적용 ---- */
      var hb = tg.closest('[data-v439-hbulk]');
      if (hb) {
        ev.preventDefault(); ev.stopPropagation();
        var hk = String(hb.getAttribute('data-v439-hbulk') || ''); var g = G429(); if (!g) return;
        var seld = hSelDates439(); if (!HT.hSelType || !seld.length) return;
        if (hk === 'rate') {
          var inp = el('v439HcalRate'); var v = Math.max(0, Math.round(num(inp ? inp.value : 0)));
          if (!(v > 0)) { toast(t('overrideRate')); return; }
          g.calendar.setRate(HT.hSelType, seld, v);
        } else if (hk === 'block') { g.calendar.block(HT.hSelType, seld, true); }
        else if (hk === 'unblock') { g.calendar.block(HT.hSelType, seld, false); }
        else if (hk === 'clear') {
          var st = g.state(); var ty = null; for (var i1 = 0; i1 < st.types.length; i1++) if (String(st.types[i1].id) === String(HT.hSelType)) ty = st.types[i1];
          if (ty && ty.dateRates) for (var d1 = 0; d1 < seld.length; d1++) delete ty.dateRates[seld[d1]];
          g.save(); g.render();
        }
        HT.hSel = {}; HT.hSelType = '';
        forceRedrawHT439(); return;
      }
      /* ---- 투어 달력 일괄 ---- */
      var tb = tg.closest('[data-v439-tbulk]');
      if (tb) {
        ev.preventDefault(); ev.stopPropagation();
        tourBulk439(String(tb.getAttribute('data-v439-tbulk') || '')); return;
      }
      if (tg.closest('[data-v439-addround]')) {
        ev.preventDefault(); ev.stopPropagation();
        var ts = tourState(); ts.rounds.push({ id: 'r_' + Date.now().toString(36), time: '', label: t('wholeDay'), cap: 10 }); tourSave(null, ts); forceRedrawHT439(); return;
      }
      /* ---- 호텔 POS ---- */
      var hp = tg.closest('[data-v439-hpos]');
      if (hp) {
        ev.preventDefault(); ev.stopPropagation();
        var pid = String(hp.getAttribute('data-v439-hpos') || ''); var items = hotelPosOnly(); var it = null;
        for (var i2 = 0; i2 < items.length; i2++) if (String(items[i2].id) === pid) it = items[i2];
        if (it) { cartPush439({ kind: 'manual', id: 'po_' + it.id + '_' + Date.now(), name: String(it.name || ''), price: num(it.price), qty: 1, sectionId: '' }); toast(String(it.name || '') + ' +' + comma(it.price)); }
        return;
      }
      if (tg.closest('[data-v439-posmanual]')) {
        ev.preventDefault(); ev.stopPropagation();
        var u = U417(); if (u && u.pos && u.pos.setCat) u.pos.setCat('__manual'); return;
      }
      var dep = tg.closest('[data-v439-dep]');
      if (dep) {
        ev.preventDefault(); ev.stopPropagation();
        var da = String(dep.getAttribute('data-v439-dep') || ''); if (!POSX.stay) return;
        var bid2 = POSX.stay.bookingId; var amtEl = el('v439DepAmt'); var amt = Math.max(0, Math.round(num(amtEl ? amtEl.value : 500)));
        var d0 = depositOf(bid2);
        if (da === 'take') depositSet(bid2, { amount: amt, taken: true, returned: false, deducted: 0 });
        else if (da === 'return') depositSet(bid2, { returned: true, deducted: d0.deducted || d0.amount });
        else if (da === 'deduct') { depositSet(bid2, { taken: true, deducted: amt }); cartPush439({ kind: 'manual', id: 'depded_' + Date.now(), name: '디파짓 차감', price: amt, qty: 1, sectionId: '' }); }
        else if (da === 'extra') { try { var p = el('v417Pos'); if (p) p.scrollIntoView({ block: 'nearest' }); } catch (e5) { } toast('POS 전용 항목을 눌러 추가 과금해 주세요'); }
        else if (da === 'receipt') { try { var uu = U417(); if (uu && uu.pos && uu.pos.openPay) { var okp = uu.pos.openPay(); if (!okp) uu.renderPos(true); } } catch (e6) { } }
        try { var u2 = U417(); if (u2 && u2.renderPos) u2.renderPos(true); } catch (e7) { }
        return;
      }
      /* ---- 호텔 POS 예약 탭 ---- */
      var hr = tg.closest('[data-v439-hrtype]');
      if (hr) { ev.preventDefault(); ev.stopPropagation(); HR.typeId = String(hr.getAttribute('data-v439-hrtype') || ''); redrawPos439(); return; }
      if (tg.closest('[data-v439-hrsave]')) { ev.preventDefault(); ev.stopPropagation(); hotelResvSave439(); return; }
      var hci = tg.closest('[data-v439-hrcheckin]');
      if (hci) {
        ev.preventDefault(); ev.stopPropagation();
        var rid = String(hci.getAttribute('data-v439-hrcheckin') || ''); var gg = G429();
        if (gg && gg.rooms && gg.rooms.checkIn) { var rb = gg.rooms.checkIn(rid); toast(rb ? ('체크인 완료 · ' + (rb.guest || '손님')) : '체크인하지 못했어요'); }
        redrawPos439(); return;
      }
      /* ---- 투어 POS ---- */
      var ts2 = tg.closest('[data-v439-tstep]');
      if (ts2) {
        ev.preventDefault(); ev.stopPropagation();
        var pv = String(ts2.getAttribute('data-v439-tstep') || '').split('|'); var dlt = Number(pv[1]) || 0;
        if (pv[0] === 'a') POSX.tourAdults = Math.max(1, Math.min(50, POSX.tourAdults + dlt)); else POSX.tourChildren = Math.max(0, Math.min(50, POSX.tourChildren + dlt));
        redrawPos439(); return;
      }
      if (tg.closest('[data-v439-tadd]')) {
        ev.preventDefault(); ev.stopPropagation();
        var g430 = G430(); if (!g430) return;
        var st4 = g430.state(); var rds = tourState().rounds; var rsel = null; for (var i3 = 0; i3 < rds.length; i3++) if (String(rds[i3].id) === String(POSX.tourRound)) rsel = rds[i3];
        var prod = null; if (rsel && rsel.time) { for (var i4 = 0; i4 < st4.slots.length; i4++) if (String(st4.slots[i4].time) === String(rsel.time)) { for (var i5 = 0; i5 < st4.products.length; i5++) if (String(st4.products[i5].id) === String(st4.slots[i4].productId)) prod = st4.products[i5]; } }
        if (!prod) prod = st4.products[0] || { name: '투어', adult: 0, child: 0 };
        var price = (num(prod.adult) * POSX.tourAdults) + (num(prod.child) * POSX.tourChildren);
        var nm = String(prod.name || '투어') + ' · ' + (rsel ? tourRoundLabel(rsel) : '') + ' · ' + t('adultL') + ' ' + POSX.tourAdults + ' ' + t('childL') + ' ' + POSX.tourChildren;
        cartPush439({ kind: 'manual', id: 'tour_' + Date.now(), name: nm, price: price, qty: 1, sectionId: '' });
        toast(nm + ' · ' + comma(price)); return;
      }
      var tp = tg.closest('[data-v439-tpanel]');
      if (tp) {
        ev.preventDefault(); ev.stopPropagation();
        var kind = String(tp.getAttribute('data-v439-tpanel') || '');
        POSX.tourPanel = (POSX.tourPanel === kind) ? '' : kind;
        redrawPos439(); return;
      }
      var tck = tg.closest('[data-v439-tcheck]');
      if (tck) {
        ev.preventDefault(); ev.stopPropagation();
        var cid = String(tck.getAttribute('data-v439-tcheck') || ''); var g5 = G430();
        if (g5 && g5.bookings && g5.bookings.toggleCheck) { try { g5.bookings.toggleCheck(cid); } catch (e8) { } }
        redrawPos439(); return;
      }
      var tcn = tg.closest('[data-v439-tcancel]');
      if (tcn) {
        ev.preventDefault(); ev.stopPropagation();
        var cid2 = String(tcn.getAttribute('data-v439-tcancel') || ''); var g6 = G430();
        if (g6) { var s6 = g6.state(); for (var i6 = 0; i6 < s6.bookings.length; i6++) if (String(s6.bookings[i6].id) === cid2) { s6.bookings[i6].status = 'cancelled'; s6.bookings[i6].updatedAt = Date.now(); } g6.save(); try { g6.render(); } catch (e9) { } toast('취소 처리했어요 · 기상악화/취소'); }
        redrawPos439(); return;
      }
      /* ---- 더보기(직접 DOM 핸들러가 없을 때 대비) ---- */
      if (tg.closest('#v439MoreBtn')) { ev.preventDefault(); ev.stopPropagation(); toggleMore(); return; }
    } catch (e) { }
  }
  function tourBulk439(kind) {
    try {
      var ts = tourState(); var dates = tourSelDates439(); if (!dates.length) return false;
      if (kind === 'rate') {
        var a = Math.max(0, Math.round(num(el('v439TourAdultRate') ? el('v439TourAdultRate').value : 0)));
        var c = Math.max(0, Math.round(num(el('v439TourChildRate') ? el('v439TourChildRate').value : 0)));
        if (!(a > 0)) { toast(t('adultRate')); return false; }
        for (var i = 0; i < dates.length; i++) ts.rates[dates[i]] = { adult: a, child: c };
      } else if (kind === 'closed') { for (var j = 0; j < dates.length; j++) { ts.closed[dates[j]] = 1; delete ts.off[dates[j]]; } }
      else if (kind === 'off') { for (var k = 0; k < dates.length; k++) { ts.off[dates[k]] = 1; delete ts.closed[dates[k]]; } }
      else if (kind === 'release') { for (var m = 0; m < dates.length; m++) { delete ts.closed[dates[m]]; delete ts.off[dates[m]]; } }
      else if (kind === 'clearRate') { for (var n = 0; n < dates.length; n++) delete ts.rates[dates[n]]; }
      tourSave(null, ts); HT.tSel = {}; forceRedrawHT439(); return true;
    } catch (e) { return false; }
  }
  function forceRedrawHT439() {
    var ht = el('v439HT'); if (ht) ht.removeAttribute('data-sig');
    try { decorateOwnerTab3(); } catch (e) { }
  }
  function redrawPos439() {
    try { var u = U417(); if (u && u.renderPos) u.renderPos(true); } catch (e0) { }
  }
  function onWinInput439(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      /* 호텔 기본 정보 입력 */
      var hbf = tg.getAttribute('data-v439-hbf');
      if (hbf) { var o = {}; o[hbf] = String(tg.value || ''); hbasicSet(o, tg.closest('#v439HotelBasic') ? tg.closest('#v439HotelBasic').getAttribute('data-sid') : null); return; }
      var hbp = tg.getAttribute('data-v439-hbp');
      if (hbp) { var o2 = {}; o2[hbp] = String(tg.value || 'no'); hbasicSet(o2, tg.closest('#v439HotelBasic') ? tg.closest('#v439HotelBasic').getAttribute('data-sid') : null); return; }
      /* 오너 탭3 호텔 총 방 수 */
      var hct = tg.getAttribute('data-v439-hctotal');
      if (hct) { var g = G429(); if (g && g.calendar && g.calendar.setTotal) { /* change 이벤트에서 처리 */ } return; }
      /* 투어 회차 */
      var rf = tg.getAttribute('data-v439-rfield');
      if (rf) {
        var pv = String(rf).split('|'); var ts = tourState();
        for (var i = 0; i < ts.rounds.length; i++) {
          if (String(ts.rounds[i].id) !== pv[1]) continue;
          if (pv[0] === 'cap') ts.rounds[i].cap = Math.max(1, Math.min(99, Math.round(num(tg.value) || 1)));
          else if (pv[0] === 'time') ts.rounds[i].time = String(tg.value || '');
          else if (pv[0] === 'label') { var lv = String(tg.value || ''); ts.rounds[i].label = lv; if (lv === t('wholeDay')) ts.rounds[i].time = ''; }
        }
        tourSave(null, ts); return;
      }
      /* 호텔 POS 예약 입력 */
      if (tg.id === 'v439HrCi') { HR.ci = String(tg.value || HR.ci); if (!HR.co || HR.co <= HR.ci) HR.co = addDaysStr(HR.ci, 1); return; }
      if (tg.id === 'v439HrCo') { HR.co = String(tg.value || HR.co); return; }
      if (tg.id === 'v439HrGuests') { HR.guests = Math.max(1, Math.round(num(tg.value) || 2)); return; }
      if (tg.id === 'v439HrName') { HR.name = String(tg.value || ''); return; }
      if (tg.id === 'v439HrMemo') { HR.memo = String(tg.value || ''); return; }
    } catch (e) { }
  }
  function onWinChange439(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var hct = tg.getAttribute('data-v439-hctotal');
      if (hct) { var g = G429(); if (g && g.calendar && g.calendar.setTotal) { g.calendar.setTotal(hct, tg.value); forceRedrawHT439(); } return; }
      var hbp9 = tg.getAttribute('data-v439-hbp');
      if (hbp9) { var o9 = {}; o9[hbp9] = String(tg.value || 'no'); var bx9 = tg.closest('#v439HotelBasic'); hbasicSet(o9, bx9 ? bx9.getAttribute('data-sid') : null); return; }
      if (tg.id === 'v439HrLate') { HR.late = !!tg.checked; return; }
      if (tg.id === 'v439HrCi') { HR.ci = String(tg.value || HR.ci); if (!HR.co || HR.co <= HR.ci) HR.co = addDaysStr(HR.ci, 1); redrawPos439(); return; }
      if (tg.id === 'v439HrCo') { HR.co = String(tg.value || HR.co); redrawPos439(); return; }
      var rf = tg.getAttribute('data-v439-rfield');
      if (rf) { forceRedrawHT439(); return; }
      var tveh = tg.getAttribute('data-v439-tveh');
      if (tveh) {
        var g2 = G430(); if (g2) { var s = g2.state(); for (var i = 0; i < s.bookings.length; i++) if (String(s.bookings[i].id) === String(tveh)) s.bookings[i].vehicleId = String(tg.value || ''); g2.save(); toast('차량을 배정했어요'); }
        return;
      }
      if (tg.id === 'v439TourRound') { POSX.tourRound = String(tg.value || ''); return; }
    } catch (e) { }
  }
  /* ---- 포인터 드래그(호텔 달력 · 투어 달력 다중 선택) ---- */
  var DR = { down: false, kind: '', key: '', anchor: '', last: '' };
  function cellAt(x, y, sel) {
    try { var e = document.elementFromPoint(x, y); if (!e || !e.closest) return null; return e.closest(sel); } catch (e0) { return null; }
  }
  function applyRangeH439(typeId, a, b) {
    if (a > b) { var t0 = a; a = b; b = t0; }
    HT.hSel = {}; HT.hSel[typeId] = {};
    var d = parseD(a); var end = parseD(b); var guard = 0;
    while (d <= end && guard < 40) { HT.hSel[typeId][iso(d)] = 1; d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1); guard++; }
    HT.hSelType = typeId;
  }
  function applyRangeT439(a, b) {
    if (a > b) { var t0 = a; a = b; b = t0; }
    HT.tSel = {};
    var d = parseD(a); var end = parseD(b); var guard = 0;
    while (d <= end && guard < 62) { HT.tSel[iso(d)] = 1; d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1); guard++; }
  }
  function htPaintSel() {
    var ht = el('v439HT'); if (!ht) return;
    var hc = qsa('[data-v439-hcell]', ht);
    for (var i = 0; i < hc.length; i++) {
      var p = String(hc[i].getAttribute('data-v439-hcell') || '').split('|');
      var on = !!(HT.hSel[p[0]] && HT.hSel[p[0]][p[1]]);
      if (on) hc[i].classList.add('v439Sel'); else hc[i].classList.remove('v439Sel');
    }
    var tc = qsa('[data-v439-tcal]', ht);
    for (var j = 0; j < tc.length; j++) {
      var d = String(tc[j].getAttribute('data-v439-tcal') || '');
      if (HT.tSel[d]) tc[j].classList.add('v439Sel'); else tc[j].classList.remove('v439Sel');
    }
  }
  function onPtrDown439(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (ev.pointerType === 'mouse' && ev.button != null && ev.button !== 0) return;
      var hc = tg.closest('#v439HT [data-v439-hcell]');
      if (hc) {
        var p = String(hc.getAttribute('data-v439-hcell') || '').split('|');
        DR.down = true; DR.kind = 'h'; DR.key = p[0]; DR.anchor = p[1]; DR.last = p[1];
        applyRangeH439(p[0], p[1], p[1]); htPaintSel();
        try { ev.preventDefault(); } catch (e1) { } return;
      }
      var tc = tg.closest('#v439HT [data-v439-tcal]');
      if (tc) {
        var ds = String(tc.getAttribute('data-v439-tcal') || '');
        DR.down = true; DR.kind = 't'; DR.key = ''; DR.anchor = ds; DR.last = ds;
        applyRangeT439(ds, ds); htPaintSel();
        try { ev.preventDefault(); } catch (e2) { } return;
      }
    } catch (e) { }
  }
  function onPtrMove439(ev) {
    try {
      if (!DR.down) return;
      var x = Number(ev.clientX) || 0, y = Number(ev.clientY) || 0;
      if (DR.kind === 'h') {
        var c = cellAt(x, y, '#v439HT [data-v439-hcell]'); if (!c) return;
        var p = String(c.getAttribute('data-v439-hcell') || '').split('|');
        if (p[0] !== DR.key) return;
        if (p[1] !== DR.last) { DR.last = p[1]; applyRangeH439(DR.key, DR.anchor, DR.last); htPaintSel(); }
        try { if (ev.cancelable) ev.preventDefault(); } catch (e1) { }
      } else if (DR.kind === 't') {
        var c2 = cellAt(x, y, '#v439HT [data-v439-tcal]'); if (!c2) return;
        var ds = String(c2.getAttribute('data-v439-tcal') || '');
        if (ds !== DR.last) { DR.last = ds; applyRangeT439(DR.anchor, DR.last); htPaintSel(); }
        try { if (ev.cancelable) ev.preventDefault(); } catch (e2) { }
      }
    } catch (e) { }
  }
  function onPtrUp439(ev) {
    try {
      if (!DR.down) return;
      DR.down = false;
      forceRedrawHT439();
    } catch (e) { }
  }

  /* =====================================================================
     주기 tick · 초기화
     ===================================================================== */
  var busy = false;
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    if (busy) return; busy = true;
    try { injectCss(); } catch (e0) { }
    try { applyMore439(); } catch (e1) { }
    try { decorateScan439(); } catch (e2) { }
    try { decorateOv439(); } catch (e3) { }
    try { decorateReview439(); } catch (e4) { }
    try { decorateHotelBasic439(); } catch (e5) { }
    try { decorateHotelSlim439(); } catch (e6) { }
    try { scheduleFix439(); } catch (e7) { }
    try { decorateOwnerTab3(); } catch (e8) { }
    try { decoratePos439(); } catch (e9) { }
    try { decorateOwin439(); } catch (e10) { }
    try { decorateEnter439(); } catch (e11) { }
    busy = false;
  }
  function wrapBookingApi() {
    try {
      var j = J381(); if (!j || !j.api || typeof j.api.bookingAction !== 'function' || j.api.bookingAction.__v439w) return;
      var orig = j.api.bookingAction;
      var w = function (id, action, extra) {
        var r = orig.apply(this, arguments);
        try {
          if (r && typeof r.then === 'function') {
            return r.then(function (res) { try { if (res && res.ok && String(action) === 'complete') reviewAsk439(id); } catch (e0) { } return res; });
          }
        } catch (e1) { }
        return r;
      };
      w.__v439w = true; j.api.bookingAction = w;
    } catch (e) { }
  }
  function wrapRenderPos439() {
    try {
      var u = U417(); if (!u || typeof u.renderPos !== 'function' || u.renderPos.__v439w) return;
      var orig = u.renderPos;
      var w = function () { var r = orig.apply(this, arguments); try { decoratePos439(); } catch (e0) { } try { decorateOv439(); } catch (e1) { } return r; };
      w.__v439w = true; u.renderPos = w;
    } catch (e) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { window.addEventListener('keydown', onKeyDown439, true); } catch (e1) { }
    try { window.addEventListener('click', onWinClick439, true); } catch (e2) { }
    try { window.addEventListener('input', onWinInput439, true); } catch (e3) { }
    try { window.addEventListener('change', onWinChange439, true); } catch (e4) { }
    try { window.addEventListener('pointerdown', onPtrDown439, true); } catch (e5) { }
    try { window.addEventListener('pointermove', onPtrMove439, false); } catch (e6) { }
    try { window.addEventListener('pointerup', onPtrUp439, false); } catch (e7) { }
    try { window.addEventListener('pointercancel', onPtrUp439, false); } catch (e8) { }
    try { wrapRenderPos439(); } catch (e9) { }
    try { wrapBookingApi(); } catch (e10) { }
    try { tick(); } catch (e11) { }
    try { setTimeout(tick, 250); } catch (e12) { }
    try { setTimeout(tick, 1200); } catch (e13) { }
    try { setInterval(tick, 400); } catch (e14) { }
    try { setInterval(function () { try { wrapRenderPos439(); wrapBookingApi(); } catch (eW) { } }, 1500); } catch (e15) { }
  }

  window.jb439 = {
    version: VERSION,
    t: t, lang: lang, tick: tick,
    more: { open: function () { return MORE.open; }, toggle: toggleMore, apply: applyMore439 },
    scan: { text: scanText439, table: SCAN_TXT, decorate: decorateScan439 },
    enter: { decorate: decorateEnter439 },
    overlay: { act: overlayAct, decorate: decorateOv439 },
    review: { ask: reviewAsk439, openTab: openReviewTab439, decorate: decorateReview439 },
    hotelBasic: { get: hbasicGet, set: hbasicSet, decorate: decorateHotelBasic439 },
    slim: { decorate: decorateHotelSlim439 },
    schedule: { fix: scheduleFix439, state: function () { return SCHED; } },
    ownerCal: { decorate: decorateOwnerTab3, redraw: forceRedrawHT439, state: function () { return { hotelAnchor: HT.hotelAnchor, tourYm: HT.tourYm, hSelType: HT.hSelType, hSel: HT.hSel, tSel: HT.tSel }; }, hSel: hSelDates439, tSel: tourSelDates439 },
    tourSched: {
      state: function (sid) { return tourState(sid); },
      rounds: function () { return tourState().rounds.slice(); },
      setRound: function (id, o) { var s = tourState(); for (var i = 0; i < s.rounds.length; i++) if (String(s.rounds[i].id) === String(id)) { for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) s.rounds[i][k] = o[k]; } tourSave(null, s); return s.rounds; },
      addRound: function (o) { var s = tourState(); s.rounds.push({ id: 'r_' + Date.now().toString(36), time: String((o && o.time) || ''), label: String((o && o.label) || t('wholeDay')), cap: Math.max(1, Math.round(num(o && o.cap) || 10)) }); tourSave(null, s); return s.rounds; },
      select: function (a, b) { if (!validDate(a)) return false; applyRangeT439(a, b || a); forceRedrawHT439(); return true; },
      bulk: tourBulk439,
      day: function (d) { var s = tourState(); return { off: !!s.off[d], closed: !!s.closed[d], rate: s.rates[d] || null }; },
      setRate: function (d, adult, child) { var s = tourState(); s.rates[d] = { adult: Math.max(0, Math.round(num(adult))), child: Math.max(0, Math.round(num(child))) }; tourSave(null, s); return s.rates[d]; },
      block: function (d, kind, on) { var s = tourState(); var map = kind === 'off' ? s.off : s.closed; if (on === false) delete map[d]; else map[d] = 1; tourSave(null, s); return map[d] || null; }
    },
    hotelPos: {
      loadStay: loadStay439, stay: function () { return POSX.stay; },
      deposit: depositOf,
      depositAct: function (bookingId, act, amt) {
        var d = depositOf(bookingId); amt = Math.max(0, Math.round(num(amt == null ? d.amount : amt)));
        if (act === 'take') return depositSet(bookingId, { amount: amt, taken: true, returned: false, deducted: 0 });
        if (act === 'return') return depositSet(bookingId, { returned: true, deducted: d.deducted || d.amount });
        if (act === 'deduct') return depositSet(bookingId, { taken: true, deducted: amt });
        return d;
      },
      posOnly: function () { return hotelPosOnly(); },
      decorate: decoratePos439,
      resv: { state: function () { return HR; }, save: hotelResvSave439, set: function (o) { if (o) for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) HR[k] = o[k]; redrawPos439(); return HR; } }
    },
    tourPos: {
      state: function () { return { adults: POSX.tourAdults, children: POSX.tourChildren, round: POSX.tourRound, panel: POSX.tourPanel }; },
      set: function (o) { if (o) { if (o.adults != null) POSX.tourAdults = Math.max(1, Math.round(num(o.adults))); if (o.children != null) POSX.tourChildren = Math.max(0, Math.round(num(o.children))); if (o.round != null) POSX.tourRound = String(o.round); if (o.panel != null) POSX.tourPanel = String(o.panel); } redrawPos439(); return POSX; },
      add: function () { try { var b = qs('[data-v439-tadd]'); if (b) b.click(); } catch (e) { } },
      cancelBooking: function (id) { var g = G430(); if (!g) return false; var s = g.state(); for (var i = 0; i < s.bookings.length; i++) if (String(s.bookings[i].id) === String(id)) { s.bookings[i].status = 'cancelled'; g.save(); return true; } return false; }
    },
    _internal: { HT: HT, SCHED: SCHED, POSX: POSX }
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
