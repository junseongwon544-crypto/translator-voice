/* =====================================================================
   v430 June bee — 4대 카테고리 오너 플랫폼 4: 투어·액티비티(tour) 전용 UX
   ---------------------------------------------------------------------
   · ① 투어 상품 · 회차별 정원 보드
        · 날짜 선택(< 이전날 / 오늘 / 다음날 >) + 회차 타일(09:00 오전 반일 투어 · 14:00 선셋 보트 · + 회차 추가)
        · 회차마다 현재 예약 인원 / 정원 게이지 바 + 잔여 석 배지(예약 중 · 마감 임박 · 만석)
        · 회차 탭 → 명단·상태 시트: 예약자 리스트(성인/아동 · 픽업 호텔 · 집합 여부 · 메모)
          · 탑승/체크인 완료 · 투어 출발 · 투어 종료 · 워크인/전화 예약 추가 · 간편 POS 현장 추가 결제 연결
   · ② 집합 장소 · 픽업 호텔 · 차량 배차 관리
        · 상품별 집합 시간 · 집합 장소 · 픽업 가능(ON/OFF) 편집
        · 예약 손님별 픽업 호텔명 · 픽업 예정 시각 · 차량/가이드 배정 → 차량별 픽업 동선 리스트
   · ③ 성인 · 아동 요금 분리 & 추가 옵션
        · 상품별 성인 요금 / 아동 요금 / 유아(무료) · 추가 옵션(호텔 픽업 · 장비 대여 · 식사 포함 · 단독 가이드 · + 옵션 추가)
        · 합계 = 성인×성인가 + 아동×아동가 + 옵션 · 저장 localStorage jb430_tour_v1
   · ④ 손님용 투어 예약 / QR 바우처 미리보기
        · 7개 국어 즉시 전환 · 날짜/회차(잔여 석 실시간) · 성인/아동 스텝퍼 · 픽업 호텔 · 옵션 → 합계 → 예약 접수
        · 예약 접수 → 회차 정원 차감 · 명단 · 픽업 리스트 즉시 반영
   · 동작 범위: 현재 오너 지점 업종이 투어·액티비티(tour)일 때만. 그 외 업종 0 · setForce(bool) 테스트 스위치
   · ES5 · index.html 무증가 — v347-gems.js v430-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb430Tour) return;
  var VERSION = 430;
  var L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS = 'jb430_tour_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function trimStr(s) { return String(s == null ? '' : s).replace(/^\s+|\s+$/g, ''); }
  function num(v) { var n = Number(v); return isFinite(n) ? n : 0; }
  function comma(n) {
    var v = Math.round(num(n)); var neg = v < 0; var s = String(Math.abs(v)); var o = '';
    while (s.length > 3) { o = ',' + s.slice(-3) + o; s = s.slice(0, -3); }
    return (neg ? '-' : '') + s + o;
  }
  function pad2(n) { n = Number(n) || 0; return (n < 10 ? '0' : '') + n; }
  function padN(n, w) { var s = String(Math.round(num(n))); while (s.length < w) s = '0' + s; return s; }
  function uid(p) { return String(p || 'id') + '_' + Date.now().toString(36) + Math.floor(Math.random() * 900 + 100); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function U420() { try { return window.jb420Ux || null; } catch (e) { return null; } }
  function isDark() { try { return document.documentElement.getAttribute('data-theme') === 'dark'; } catch (e) { return false; } }

  /* =====================================================================
     7개 국어 사전 — ko / en / ja / zh / th / vi / es (기본 라벨)
     ===================================================================== */
  var T = {
    appTitle: { ko: '투어·액티비티 운영', en: 'Tours & Activities', ja: 'ツアー・アクティビティ運営', zh: '旅游·体验运营', th: 'ระบบทัวร์และกิจกรรม', vi: 'Vận hành tour & hoạt động', es: 'Gestión de tours y actividades', ru:'Туры и мероприятия' },
    posBtn: { ko: '투어', en: 'Tour', ja: 'ツアー', zh: '旅游', th: 'ทัวร์', vi: 'Tour', es: 'Tour', ru:'Тур' },
    tabBoard: { ko: '회차 보드', en: 'Slots', ja: '回ボード', zh: '班次看板', th: 'บอร์ดรอบทัวร์', vi: 'Bảng chuyến', es: 'Turnos', ru:'Слоты' },
    tabPickup: { ko: '픽업·배차', en: 'Pickup', ja: '送迎・配車', zh: '接送·配车', th: 'รับส่ง·จัดรถ', vi: 'Đón·Xe', es: 'Recogida', ru:'Подобрать' },
    tabRates: { ko: '요금·옵션', en: 'Rates', ja: '料金・オプション', zh: '价格·选项', th: 'ราคา·ตัวเลือก', vi: 'Giá·Tùy chọn', es: 'Tarifas·Opciones', ru:'Цены' },
    tabQr: { ko: '손님 QR', en: 'Guest QR', ja: 'お客様QR', zh: '客人QR', th: 'QR ลูกค้า', vi: 'QR khách', es: 'QR cliente', ru:'Гость QR' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    add: { ko: '추가', en: 'Add', ja: '追加', zh: '添加', th: 'เพิ่ม', vi: 'Thêm', es: 'Añadir', ru:'Добавлять' },
    del: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    saved: { ko: '저장되었습니다', en: 'Saved', ja: '保存しました', zh: '已保存', th: 'บันทึกแล้ว', vi: 'Đã lưu', es: 'Guardado', ru:'Сохранено' },
    copy: { ko: '복사', en: 'Copy', ja: 'コピー', zh: '复制', th: 'คัดลอก', vi: 'Sao chép', es: 'Copiar', ru:'Копировать' },
    copied: { ko: '복사했어요', en: 'Copied', ja: 'コピーしました', zh: '已复制', th: 'คัดลอกแล้ว', vi: 'Đã sao chép', es: 'Copiado', ru:'Скопировано' },
    total: { ko: '합계', en: 'Total', ja: '合計', zh: '合计', th: 'รวม', vi: 'Tổng', es: 'Total', ru:'Общий' },
    memo: { ko: '메모', en: 'Memo', ja: 'メモ', zh: '备注', th: 'บันทึก', vi: 'Ghi chú', es: 'Nota', ru:'Памятка' },
    datePrev: { ko: '< 이전날', en: '< Prev', ja: '< 前日', zh: '< 前一天', th: '< วันก่อน', vi: '< Ngày trước', es: '< Día ant.', ru:'< Предыдущий' },
    dateToday: { ko: '오늘', en: 'Today', ja: '今日', zh: '今天', th: 'วันนี้', vi: 'Hôm nay', es: 'Hoy', ru:'Сегодня' },
    dateNext: { ko: '다음날 >', en: 'Next >', ja: '翌日 >', zh: '后一天 >', th: 'วันถัดไป >', vi: 'Ngày sau >', es: 'Día sig. >', ru:'Далее >' },
    addSlot: { ko: '+ 회차 추가', en: '+ Slot', ja: '+ 回追加', zh: '+ 添加班次', th: '+ เพิ่มรอบ', vi: '+ Thêm chuyến', es: '+ Añadir turno', ru:'+ Слот' },
    slotAddTitle: { ko: '회차 추가', en: 'Add slot', ja: '回追加', zh: '添加班次', th: 'เพิ่มรอบทัวร์', vi: 'Thêm chuyến', es: 'Añadir turno', ru:'Добавить слот' },
    slotProductL: { ko: '투어 상품', en: 'Tour', ja: 'ツアー', zh: '旅游商品', th: 'ทัวร์', vi: 'Tour', es: 'Tour', ru:'Тур' },
    slotTimeL: { ko: '출발 시각', en: 'Departure', ja: '出発時刻', zh: '出发时间', th: 'เวลาออก', vi: 'Giờ khởi hành', es: 'Salida', ru:'Отправление' },
    slotCapL: { ko: '정원', en: 'Capacity', ja: '定員', zh: '名额', th: 'ความจุ', vi: 'Sức chứa', es: 'Capacidad', ru:'Емкость' },
    noSlots: { ko: '표시할 회차가 없어요', en: 'No slots to show', ja: '表示する回がありません', zh: '没有可显示的班次', th: 'ไม่มีรอบให้แสดง', vi: 'Không có chuyến để hiển thị', es: 'No hay turnos', ru:'Нет мест для показа' },
    badgeOpen: { ko: '예약 중', en: 'Booking open', ja: '予約受付中', zh: '可预约', th: 'เปิดจอง', vi: 'Đang nhận đặt', es: 'Reserva abierta', ru:'Бронирование открыто' },
    badgeAlmost: { ko: '마감 임박', en: 'Almost full', ja: '残りわずか', zh: '即将满员', th: 'ใกล้เต็ม', vi: 'Sắp đầy', es: 'Casi lleno', ru:'Почти полный' },
    badgeFull: { ko: '만석', en: 'Full', ja: '満席', zh: '满员', th: 'เต็ม', vi: 'Hết chỗ', es: 'Completo', ru:'Полный' },
    remainSeats: { ko: '잔여 {n}석', en: '{n} seats left', ja: '残り{n}席', zh: '剩{n}座', th: 'เหลือ {n} ที่นั่ง', vi: 'Còn {n} chỗ', es: 'Quedan {n} plazas', ru:'{n} мест осталось' },
    slotDeparted: { ko: '출발', en: 'Departed', ja: '出発済み', zh: '已出发', th: 'ออกแล้ว', vi: 'Đã khởi hành', es: 'Salido', ru:'Ушел' },
    slotDone: { ko: '종료', en: 'Ended', ja: '終了', zh: '结束', th: 'จบแล้ว', vi: 'Đã kết thúc', es: 'Finalizado', ru:'Закончено' },
    rosterTitle: { ko: '예약 명단', en: 'Guest list', ja: '予約名簿', zh: '预约名单', th: 'รายชื่อผู้จอง', vi: 'Danh sách khách', es: 'Lista de reservas', ru:'Список гостей' },
    meetTimeShort: { ko: '집합 {t}', en: 'Meet {t}', ja: '集合 {t}', zh: '集合 {t}', th: 'นัดพบ {t}', vi: 'Tập trung {t}', es: 'Encuentro {t}', ru:'Знакомьтесь: {t}' },
    pickupOn: { ko: '픽업 가능', en: 'Pickup available', ja: '送迎あり', zh: '可接送', th: 'มีรับส่ง', vi: 'Có đón', es: 'Recogida sí', ru:'Возможен самовывоз' },
    pickupOff: { ko: '픽업 불가', en: 'No pickup', ja: '送迎なし', zh: '无接送', th: 'ไม่มีรับส่ง', vi: 'Không đón', es: 'Sin recogida', ru:'Нет самовывоза' },
    noBookings: { ko: '예약 손님이 없어요', en: 'No bookings yet', ja: '予約のお客様はいません', zh: '暂无预约客人', th: 'ยังไม่มีการจอง', vi: 'Chưa có khách đặt', es: 'Sin reservas', ru:'Бронирований пока нет' },
    checkBtn: { ko: '탑승/체크인 완료', en: 'Boarded / checked in', ja: '乗車・チェックイン完了', zh: '登车/签到完成', th: 'ขึ้นรถ/เช็กอินแล้ว', vi: 'Đã lên xe/check-in', es: 'Embarcado / check-in', ru:'Посадили/зарегистрировались' },
    checkedTag: { ko: '탑승 완료', en: 'Boarded', ja: '乗車済み', zh: '已登车', th: 'ขึ้นรถแล้ว', vi: 'Đã lên xe', es: 'Embarcado', ru:'Посажен на борт' },
    statBooked: { ko: '예약', en: 'Booked', ja: '予約', zh: '已订', th: 'จองแล้ว', vi: 'Đã đặt', es: 'Reservada', ru:'Забронировано' },
    statDone: { ko: '완료', en: 'Done', ja: '完了', zh: '完成', th: 'เสร็จ', vi: 'Hoàn tất', es: 'Hecho', ru:'Сделанный' },
    statCancelled: { ko: '취소', en: 'Cancelled', ja: 'キャンセル済み', zh: '已取消', th: 'ยกเลิกแล้ว', vi: 'Đã hủy', es: 'Cancelada', ru:'Отменено' },
    departBtn: { ko: '투어 출발', en: 'Depart tour', ja: 'ツアー出発', zh: '出发', th: 'ออกทัวร์', vi: 'Khởi hành tour', es: 'Salir', ru:'Отправление тура' },
    endBtn: { ko: '투어 종료', en: 'End tour', ja: 'ツアー終了', zh: '结束行程', th: 'จบทัวร์', vi: 'Kết thúc tour', es: 'Finalizar tour', ru:'Завершить тур' },
    departedBtn: { ko: '출발 완료', en: 'Departed', ja: '出発済み', zh: '已出发', th: 'ออกแล้ว', vi: 'Đã khởi hành', es: 'Salido', ru:'Ушел' },
    endedBtn: { ko: '종료 완료', en: 'Ended', ja: '終了済み', zh: '已结束', th: 'จบแล้ว', vi: 'Đã kết thúc', es: 'Finalizado', ru:'Закончено' },
    walkinAdd: { ko: '워크인/전화 예약 추가', en: 'Add walk-in / phone', ja: '飛び込み・電話予約追加', zh: '添加现场/电话预订', th: 'เพิ่มวอล์กอิน/โทร', vi: 'Thêm khách lẻ/điện thoại', es: 'Añadir directo/teléfono', ru:'Добавить вход/телефон' },
    posExtra: { ko: '간편 POS로 현장 추가 결제 연결', en: 'Charge extra in POS', ja: '簡単POSで追加決済', zh: '用简易POS收取额外费用', th: 'ชำระเพิ่มใน POS', vi: 'Thu thêm qua POS', es: 'Cobrar extra en POS', ru:'Взимайте дополнительную плату в POS' },
    extraAmtPh: { ko: '추가 요금', en: 'Extra amount', ja: '追加料金', zh: '额外费用', th: 'ค่าใช้จ่ายเพิ่ม', vi: 'Phụ phí', es: 'Cargo extra', ru:'Дополнительная сумма' },
    extraLineName: { ko: '투어 현장 추가 결제', en: 'Tour extra', ja: 'ツアー追加料金', zh: '旅游加收', th: 'ค่าใช้จ่ายเพิ่มทัวร์', vi: 'Phụ phí tour', es: 'Cargo extra tour', ru:'Экстра тур' },
    guestName: { ko: '이름', en: 'Name', ja: 'お名前', zh: '姓名', th: 'ชื่อ', vi: 'Tên', es: 'Nombre', ru:'Имя' },
    guestDefault: { ko: '현장 손님', en: 'Walk-in guest', ja: '当日のお客様', zh: '现场客人', th: 'ลูกค้าหน้าเคาน์เตอร์', vi: 'Khách trực tiếp', es: 'Cliente directo', ru:'Гость' },
    adultsL: { ko: '성인', en: 'Adults', ja: '大人', zh: '成人', th: 'ผู้ใหญ่', vi: 'Người lớn', es: 'Adultos', ru:'Взрослые' },
    childrenL: { ko: '아동', en: 'Children', ja: '子ども', zh: '儿童', th: 'เด็ก', vi: 'Trẻ em', es: 'Niños', ru:'Дети' },
    infantsL: { ko: '유아', en: 'Infants', ja: '乳幼児', zh: '婴儿', th: 'ทารก', vi: 'Em bé', es: 'Bebés', ru:'Младенцы' },
    freeL: { ko: '무료', en: 'Free', ja: '無料', zh: '免费', th: 'ฟรี', vi: 'Miễn phí', es: 'Gratis', ru:'Бесплатно' },
    optionL: { ko: '추가 옵션', en: 'Options', ja: '追加オプション', zh: '附加选项', th: 'ตัวเลือกเสริม', vi: 'Tùy chọn thêm', es: 'Opciones extra', ru:'Параметры' },
    sourceL: { ko: '예약 경로', en: 'Source', ja: '予約経路', zh: '预订渠道', th: 'ช่องทาง', vi: 'Kênh', es: 'Canal', ru:'Источник' },
    srcWalkin: { ko: '워크인', en: 'Walk-in', ja: '飛び込み', zh: '现场', th: 'วอล์กอิน', vi: 'Khách lẻ', es: 'Directo', ru:'Вход' },
    srcPhone: { ko: '전화', en: 'Phone', ja: '電話', zh: '电话', th: 'โทรศัพท์', vi: 'Điện thoại', es: 'Teléfono', ru:'Телефон' },
    srcQr: { ko: 'QR', en: 'QR', ja: 'QR', zh: 'QR', th: 'QR', vi: 'QR', es: 'QR', ru:'QR-код' },
    pickupHotelL: { ko: '픽업 호텔', en: 'Pickup hotel', ja: '送迎ホテル', zh: '接送酒店', th: 'โรงแรมรับส่ง', vi: 'Khách sạn đón', es: 'Hotel de recogida', ru:'Пикап отель' },
    pickupTimeL: { ko: '픽업 시각', en: 'Pickup time', ja: '送迎時間', zh: '接送时间', th: 'เวลารับ', vi: 'Giờ đón', es: 'Hora de recogida', ru:'Время получения' },
    vehicleL: { ko: '차량', en: 'Vehicle', ja: '車両', zh: '车辆', th: 'รถ', vi: 'Xe', es: 'Vehículo', ru:'Транспортное средство' },
    vehicleNone: { ko: '미배정', en: 'Unassigned', ja: '未割当', zh: '未分配', th: 'ยังไม่กำหนด', vi: 'Chưa phân', es: 'Sin asignar', ru:'Неназначенный' },
    guideL: { ko: '가이드', en: 'Guide', ja: 'ガイド', zh: '导游', th: 'ไกด์', vi: 'Hướng dẫn viên', es: 'Guía', ru:'Гид' },
    selfMeet: { ko: '직접 집합', en: 'Meet directly', ja: '現地集合', zh: '自行集合', th: 'มาพบเอง', vi: 'Tự đến điểm hẹn', es: 'Encuentro directo', ru:'Встретьтесь напрямую' },
    pickupL: { ko: '픽업', en: 'Pickup', ja: '送迎', zh: '接送', th: 'รับส่ง', vi: 'Đón', es: 'Recogida', ru:'Подобрать' },
    bkDetail: { ko: '예약 상세', en: 'Booking detail', ja: '予約詳細', zh: '预订详情', th: 'รายละเอียดการจอง', vi: 'Chi tiết đặt chỗ', es: 'Detalle de reserva', ru:'Детали бронирования' },
    newBkTitle: { ko: '워크인/전화 예약 추가', en: 'Add walk-in / phone', ja: '飛び込み・電話予約追加', zh: '添加现场/电话预订', th: 'เพิ่มวอล์กอิน/โทร', vi: 'Thêm khách lẻ/điện thoại', es: 'Añadir directo/teléfono', ru:'Добавить вход/телефон' },
    saveBk: { ko: '예약 저장', en: 'Save booking', ja: '予約保存', zh: '保存预订', th: 'บันทึกการจอง', vi: 'Lưu đặt chỗ', es: 'Guardar reserva', ru:'Сохранить бронирование' },
    addBkBtn: { ko: '예약 등록', en: 'Register', ja: '予約登録', zh: '登记预订', th: 'ลงทะเบียน', vi: 'Đăng ký', es: 'Registrar', ru:'Зарегистрироваться' },
    cancelBk: { ko: '예약 취소', en: 'Cancel booking', ja: '予約取消', zh: '取消预订', th: 'ยกเลิกการจอง', vi: 'Hủy đặt chỗ', es: 'Cancelar reserva', ru:'Отменить бронирование' },
    bkAdded: { ko: '예약을 추가했어요', en: 'Booking added', ja: '予約を追加しました', zh: '已添加预订', th: 'เพิ่มการจองแล้ว', vi: 'Đã thêm đặt chỗ', es: 'Reserva añadida', ru:'Бронирование добавлено' },
    bkSaved: { ko: '예약을 저장했어요', en: 'Booking saved', ja: '予約を保存しました', zh: '已保存预订', th: 'บันทึกการจองแล้ว', vi: 'Đã lưu đặt chỗ', es: 'Reserva guardada', ru:'Бронирование сохранено.' },
    bkCancelled: { ko: '예약을 취소했어요', en: 'Booking cancelled', ja: '予約をキャンセルしました', zh: '已取消预订', th: 'ยกเลิกการจองแล้ว', vi: 'Đã hủy đặt chỗ', es: 'Reserva cancelada', ru:'Бронирование отменено' },
    checkedToast: { ko: '탑승 완료 처리했어요', en: 'Marked as boarded', ja: '乗車完了にしました', zh: '已标记为登车完成', th: 'บันทึกว่าขึ้นรถแล้ว', vi: 'Đã đánh dấu lên xe', es: 'Marcado como embarcado', ru:'Помечено как посаженное' },
    uncheckedToast: { ko: '탑승 대기로 되돌렸어요', en: 'Back to waiting', ja: '乗車待ちに戻しました', zh: '已恢复为待登车', th: 'กลับเป็นรอขึ้นรถ', vi: 'Trở lại chờ lên xe', es: 'De vuelta a espera', ru:'Вернуться к ожиданию' },
    departedToast: { ko: '투어 출발 처리했어요', en: 'Tour departed', ja: 'ツアー出発にしました', zh: '已标记出发', th: 'บันทึกว่าออกทัวร์แล้ว', vi: 'Tour đã khởi hành', es: 'Tour salido', ru:'Тур отправлен' },
    endedToast: { ko: '투어 종료 처리했어요', en: 'Tour ended', ja: 'ツアー終了にしました', zh: '已标记结束', th: 'บันทึกว่าจบทัวร์แล้ว', vi: 'Tour đã kết thúc', es: 'Tour finalizado', ru:'Тур окончен' },
    slotAdded: { ko: '회차를 추가했어요', en: 'Slot added', ja: '回を追加しました', zh: '已添加班次', th: 'เพิ่มรอบแล้ว', vi: 'Đã thêm chuyến', es: 'Turno añadido', ru:'Слот добавлен' },
    noSeat: { ko: '잔여 석이 부족해요', en: 'Not enough seats left', ja: '残席が足りません', zh: '剩余座位不足', th: 'ที่นั่งไม่พอ', vi: 'Không đủ chỗ', es: 'No hay plazas suficientes', ru:'Осталось недостаточно мест' },
    meetSettingsTitle: { ko: '투어 상품별 집합 안내', en: 'Meeting info per tour', ja: 'ツアー別集合案内', zh: '各旅游商品集合信息', th: 'ข้อมูลนัดพบต่อทัวร์', vi: 'Thông tin tập trung theo tour', es: 'Encuentro por tour', ru:'Информация о встречах за тур' },
    meetTimeL: { ko: '집합 시간', en: 'Meeting time', ja: '集合時間', zh: '集合时间', th: 'เวลานัดพบ', vi: 'Giờ tập trung', es: 'Hora de encuentro', ru:'Время встречи' },
    meetPlaceL: { ko: '집합 장소', en: 'Meeting place', ja: '集合場所', zh: '集合地点', th: 'จุดนัดพบ', vi: 'Điểm hẹn', es: 'Lugar de encuentro', ru:'Место встречи' },
    pickupAvailL: { ko: '픽업 가능', en: 'Pickup', ja: '送迎', zh: '接送', th: 'รับส่ง', vi: 'Đón', es: 'Recogida', ru:'Подобрать' },
    pickupToggleOn: { ko: '픽업 ON', en: 'Pickup ON', ja: '送迎 ON', zh: '接送 ON', th: 'รับส่ง ON', vi: 'Đón ON', es: 'Recogida ON', ru:'Пикап включен' },
    pickupToggleOff: { ko: '픽업 OFF', en: 'Pickup OFF', ja: '送迎 OFF', zh: '接送 OFF', th: 'รับส่ง OFF', vi: 'Đón OFF', es: 'Recogida OFF', ru:'Пикап ВЫКЛ.' },
    pickupRouteTitle: { ko: '픽업 동선', en: 'Pickup route', ja: '送迎ルート', zh: '接送路线', th: 'เส้นทางรับส่ง', vi: 'Lộ trình đón', es: 'Ruta de recogida', ru:'Маршрут самовывоза' },
    unassignedV: { ko: '배차 미정', en: 'Unassigned', ja: '配車未定', zh: '待分配', th: 'ยังไม่จัดรถ', vi: 'Chưa xếp xe', es: 'Sin asignar', ru:'Неназначенный' },
    paxN: { ko: '{n}명', en: '{n} pax', ja: '{n}名', zh: '{n}人', th: '{n} คน', vi: '{n} khách', es: '{n} pers.', ru:'{n} чел.' },
    paxLine: { ko: '성인 {a} · 아동 {c}', en: 'Adults {a} · Children {c}', ja: '大人{a}・子ども{c}', zh: '成人{a}·儿童{c}', th: 'ผู้ใหญ่ {a} · เด็ก {c}', vi: 'NL {a} · TE {c}', es: 'Adultos {a} · Niños {c}', ru:'Взрослые {a} · Дети {c}' },
    directMeetN: { ko: '직접 집합 {n}명', en: 'Meet directly {n}', ja: '現地集合 {n}名', zh: '自行集合 {n}人', th: 'มาพบเอง {n} คน', vi: 'Tự đến {n} khách', es: 'Encuentro directo {n}', ru:'Встречайтесь напрямую {n}' },
    noPickups: { ko: '이 날짜에 픽업 예정 손님이 없어요', en: 'No pickups on this date', ja: 'この日の送迎予定はありません', zh: '当天没有接送安排', th: 'วันนี้ไม่มีรายการรับส่ง', vi: 'Ngày này không có đón khách', es: 'Sin recogidas este día', ru:'В этот день самовывозов нет' },
    prodTitle: { ko: '투어 상품 · 요금', en: 'Tours · Rates', ja: 'ツアー・料金', zh: '旅游商品·价格', th: 'ทัวร์·ราคา', vi: 'Tour·Giá', es: 'Tours·Tarifas', ru:'Туры · Цены' },
    addProduct: { ko: '+ 상품 추가', en: '+ Tour', ja: '+ ツアー追加', zh: '+ 添加商品', th: '+ เพิ่มทัวร์', vi: '+ Thêm tour', es: '+ Añadir tour', ru:'+ Тур' },
    newProduct: { ko: '새 투어 상품', en: 'New tour', ja: '新しいツアー', zh: '新旅游商品', th: 'ทัวร์ใหม่', vi: 'Tour mới', es: 'Tour nuevo', ru:'Новый тур' },
    pnamePh: { ko: '상품 이름', en: 'Tour name', ja: 'ツアー名', zh: '商品名称', th: 'ชื่อทัวร์', vi: 'Tên tour', es: 'Nombre del tour', ru:'Название тура' },
    adultRateL: { ko: '성인 요금', en: 'Adult', ja: '大人料金', zh: '成人价格', th: 'ราคาผู้ใหญ่', vi: 'Giá người lớn', es: 'Precio adulto', ru:'Взрослый' },
    childRateL: { ko: '아동 요금', en: 'Child', ja: '子ども料金', zh: '儿童价格', th: 'ราคาเด็ก', vi: 'Giá trẻ em', es: 'Precio niño', ru:'Ребенок' },
    infantFree: { ko: '유아 무료', en: 'Infants free', ja: '乳幼児無料', zh: '婴儿免费', th: 'ทารกฟรี', vi: 'Em bé miễn phí', es: 'Bebés gratis', ru:'Младенцы бесплатно' },
    exampleTotal: { ko: '예시 · 성인 2 + 아동 1 = {total}', en: 'Example · 2 adults + 1 child = {total}', ja: '例・大人2＋子ども1＝{total}', zh: '示例·成人2+儿童1={total}', th: 'ตัวอย่าง · ผู้ใหญ่ 2 + เด็ก 1 = {total}', vi: 'Ví dụ · 2 NL + 1 TE = {total}', es: 'Ejemplo · 2 adultos + 1 niño = {total}', ru:'Пример · 2 взрослых + 1 ребенок = {total}' },
    optTitle: { ko: '추가 옵션', en: 'Extra options', ja: '追加オプション', zh: '附加选项', th: 'ตัวเลือกเพิ่มเติม', vi: 'Dịch vụ thêm', es: 'Opciones extra', ru:'Дополнительные возможности' },
    optNamePh: { ko: '옵션 이름', en: 'Option name', ja: 'オプション名', zh: '选项名称', th: 'ชื่อตัวเลือก', vi: 'Tên dịch vụ', es: 'Nombre de opción', ru:'Название опции' },
    optPricePh: { ko: '요금', en: 'Price', ja: '料金', zh: '价格', th: 'ราคา', vi: 'Giá', es: 'Precio', ru:'Цена' },
    addOpt: { ko: '+ 옵션 추가', en: '+ Option', ja: '+ オプション追加', zh: '+ 添加选项', th: '+ เพิ่มตัวเลือก', vi: '+ Thêm dịch vụ', es: '+ Añadir opción', ru:'+ Опция' },
    newOption: { ko: '새 옵션', en: 'New option', ja: '新しいオプション', zh: '新选项', th: 'ตัวเลือกใหม่', vi: 'Dịch vụ mới', es: 'Opción nueva', ru:'Новая опция' },
    saveRates: { ko: '요금 저장', en: 'Save rates', ja: '料金保存', zh: '保存价格', th: 'บันทึกราคา', vi: 'Lưu giá', es: 'Guardar tarifas', ru:'Сохранить цены' },
    qrTitle: { ko: '손님용 투어 예약 · QR 바우처', en: 'Guest tour booking · QR voucher', ja: 'お客様ツアー予約・QRバウチャー', zh: '客人旅游预订·QR凭证', th: 'หน้าจองทัวร์ลูกค้า·คูปอง QR', vi: 'Trang đặt tour·Phiếu QR', es: 'Reserva de tour·Bono QR', ru:'Бронирование гостевого тура · QR-ваучер' },
    qrSlotL: { ko: '회차 선택', en: 'Select slot', ja: '回を選択', zh: '选择班次', th: 'เลือกรอบ', vi: 'Chọn chuyến', es: 'Elegir turno', ru:'Выберите слот' },
    qrDateL: { ko: '날짜', en: 'Date', ja: '日付', zh: '日期', th: 'วันที่', vi: 'Ngày', es: 'Fecha', ru:'Дата' },
    preview: { ko: '손님 화면 미리보기', en: 'Guest preview', ja: 'お客様画面プレビュー', zh: '顾客端预览', th: 'ดูตัวอย่างหน้าลูกค้า', vi: 'Xem trước màn hình khách', es: 'Vista del cliente', ru:'Гостевой предварительный просмотр' },
    qrLink: { ko: '예약 링크', en: 'Booking link', ja: '予約リンク', zh: '预约链接', th: 'ลิงก์จอง', vi: 'Liên kết đặt chỗ', es: 'Enlace de reserva', ru:'Ссылка для бронирования' },
    gTitle: { ko: '투어 예약', en: 'Book a tour', ja: 'ツアー予約', zh: '旅游预订', th: 'จองทัวร์', vi: 'Đặt tour', es: 'Reservar tour', ru:'Забронировать тур' },
    gDate: { ko: '날짜', en: 'Date', ja: '日付', zh: '日期', th: 'วันที่', vi: 'Ngày', es: 'Fecha', ru:'Дата' },
    gSlot: { ko: '회차', en: 'Slot', ja: '回', zh: '班次', th: 'รอบ', vi: 'Chuyến', es: 'Turno', ru:'Слот' },
    gPickupPh: { ko: '호텔 이름', en: 'Hotel name', ja: 'ホテル名', zh: '酒店名称', th: 'ชื่อโรงแรม', vi: 'Tên khách sạn', es: 'Nombre del hotel', ru:'Название отеля' },
    gBook: { ko: '예약 접수', en: 'Book now', ja: '予約する', zh: '立即预订', th: 'จองเลย', vi: 'Đặt ngay', es: 'Reservar', ru:'Забронируйте сейчас' },
    gDone: { ko: '예약이 접수됐어요', en: 'Booking received', ja: '予約を受け付けました', zh: '已收到预订', th: 'ได้รับการจองแล้ว', vi: 'Đã nhận đặt chỗ', es: 'Reserva recibida', ru:'Бронирование получено' },
    gVoucher: { ko: '바우처', en: 'Voucher', ja: 'バウチャー', zh: '凭证', th: 'คูปอง', vi: 'Phiếu', es: 'Bono', ru:'Ваучер' },
    pdHalf: { ko: '오전 반일 투어', en: 'Morning Half-day Tour', ja: '午前半日ツアー', zh: '上午半日游', th: 'ทัวร์ครึ่งวันเช้า', vi: 'Tour nửa ngày sáng', es: 'Tour medio día mañana', ru:'Утренний тур на полдня' },
    pdSunset: { ko: '선셋 보트', en: 'Sunset Boat', ja: 'サンセットボート', zh: '日落游船', th: 'เรือชมพระอาทิตย์ตก', vi: 'Thuyền hoàng hôn', es: 'Barco del atardecer', ru:'Лодка на закате' },
    opPickup: { ko: '호텔 픽업', en: 'Hotel pickup', ja: 'ホテル送迎', zh: '酒店接送', th: 'รับจากโรงแรม', vi: 'Đón tại khách sạn', es: 'Recogida en hotel', ru:'Встреча в отеле' },
    opGear: { ko: '장비 대여', en: 'Gear rental', ja: '用具レンタル', zh: '装备租赁', th: 'เช่าอุปกรณ์', vi: 'Thuê dụng cụ', es: 'Alquiler de equipo', ru:'Прокат снаряжения' },
    opMeal: { ko: '식사 포함', en: 'Meal included', ja: '食事付き', zh: '含餐', th: 'รวมมื้ออาหาร', vi: 'Bao gồm bữa ăn', es: 'Comida incluida', ru:'Питание включено' },
    opGuide: { ko: '단독 가이드', en: 'Private guide', ja: '専属ガイド', zh: '专属导游', th: 'ไกด์ส่วนตัว', vi: 'Hướng dẫn riêng', es: 'Guía privado', ru:'Частный гид' },
    vehA: { ko: '차량 A', en: 'Van A', ja: '車両A', zh: '车辆A', th: 'รถ A', vi: 'Xe A', es: 'Vehículo A', ru:'Ван А' },
    vehB: { ko: '차량 B', en: 'Van B', ja: '車両B', zh: '车辆B', th: 'รถ B', vi: 'Xe B', es: 'Vehículo B', ru:'Ван Б.' },
    vehC: { ko: '차량 C', en: 'Van C', ja: '車両C', zh: '车辆C', th: 'รถ C', vi: 'Xe C', es: 'Vehículo C', ru:'Ван С.' }
  };
  var WD = {
    ko: ['일', '월', '화', '수', '목', '금', '토'],
    en: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
    ja: ['日', '月', '火', '水', '木', '金', '土'],
    zh: ['日', '一', '二', '三', '四', '五', '六'],
    th: ['อา', 'จ', 'อ', 'พ', 'พฤ', 'ศ', 'ส'],
    vi: ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'],
    es: ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb']
  };
  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (L7.indexOf(l) < 0) l = 'en';
    return l;
  }
  function trl(k, l, vars) {
    var row = T[k] || {};
    var s = String(row[l] || row.en || row.ko || k);
    if (vars) { for (var key in vars) { if (Object.prototype.hasOwnProperty.call(vars, key)) s = s.split('{' + key + '}').join(String(vars[key])); } }
    return s;
  }
  function tr(k, vars) { return trl(k, lang(), vars); }

  /* =====================================================================
     업종 판별 · 가게
     ===================================================================== */
  var FORCE_ON = false;
  function shopObj() {
    try { if (typeof window.jb438CurrentShop === 'function') { var c = window.jb438CurrentShop(); if (c) return c; } } catch (eH) { }
    try { var o = J381(); var os = (o && o.owner && o.owner.state) ? o.owner.state() : null; if (os && os.shop) return os.shop; } catch (e0) { }
    try { var w = W389(); var ws = (w && w.state) ? w.state() : null; if (ws && ws.shop) return ws.shop; } catch (e1) { }
    return {};
  }
  function shopId() { try { var s = shopObj(); return String(s.shopId || s._draftId || 'myshop'); } catch (e) { return 'myshop'; } }
  function rawCategory(sid) {
    sid = String(sid || shopId()); var c = '';
    try { var x = U420(); if (x && x.cat && typeof x.cat.get === 'function') { var g = x.cat.get(sid); c = String((g && g.cat) || ''); } } catch (e0) { }
    if (!c) { try { if (sid === shopId()) c = String(shopObj().category || ''); } catch (e1) { } }
    return c;
  }
  function isTourCat(c) {
    c = String(c || '');
    return /^(tour|tours|activity|activities|experience|trip)$/i.test(c) || /투어|액티비티|tour|activity|experience/i.test(c);
  }
  function isTour() { if (FORCE_ON) return true; return isTourCat(rawCategory()); }
  function cur() {
    try { var c = String(shopObj().currency || ''); if (c) return c; } catch (e0) { }
    return 'THB';
  }
  function money(n) { return comma(n) + ' ' + cur(); }
  function themeColor() {
    try {
      var v = String(getComputedStyle(document.documentElement).getPropertyValue('--jbBranchHex') || '').trim();
      if (/^#[0-9A-Fa-f]{6}$/.test(v)) return v;
    } catch (e0) { }
    var b = '1';
    try { b = String(document.documentElement.getAttribute('data-v421-branch') || '1'); } catch (e1) { }
    if (b === '2') return '#D97706';
    if (b === '3') return '#059669';
    if (b === '4') return '#7C3AED';
    return '#2563EB';
  }
  function themeInk() {
    var c = themeColor(); var h = c.replace('#', '');
    if (h.length !== 6) return '#FFFFFF';
    var r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), bl = parseInt(h.slice(4, 6), 16);
    return ((0.299 * r + 0.587 * g + 0.114 * bl) > 170) ? '#111827' : '#FFFFFF';
  }

  /* =====================================================================
     날짜 · 시각 헬퍼
     ===================================================================== */
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function parseD(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s || ''));
    if (!m) { var t = todayStr().split('-'); return new Date(Number(t[0]), Number(t[1]) - 1, Number(t[2])); }
    return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  }
  function fmtD(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function addDaysStr(s, n) { var d = parseD(s); return fmtD(new Date(d.getFullYear(), d.getMonth(), d.getDate() + Number(n || 0))); }
  function mdStr(s) { var d = parseD(s); return (d.getMonth() + 1) + '/' + d.getDate(); }
  function dowOf(s) { return parseD(s).getDay(); }
  function wdName(s) { var l = lang(); var a = WD[l] || WD.ko; return a[dowOf(s)] || ''; }
  function dateLabel(s, l) { var a = WD[l || lang()] || WD.ko; return mdStr(s) + ' (' + (a[dowOf(s)] || '') + ')'; }
  function normTime(v) {
    var m = /^(\d{1,2}):(\d{2})/.exec(String(v || '').replace(/^\s+|\s+$/g, ''));
    if (!m) return '';
    var h = Number(m[1]); var mi = Number(m[2]);
    if (!isFinite(h) || !isFinite(mi) || h < 0 || h > 23 || mi < 0 || mi > 59) return '';
    return pad2(h) + ':' + pad2(mi);
  }

  /* =====================================================================
     상태 저장 — localStorage jb430_tour_v1 (가게별)
     ===================================================================== */
  var ST = {};
  function storeAll() {
    try { var o = JSON.parse(localStorage.getItem(LS) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; }
  }
  function writeAll(all) { try { localStorage.setItem(LS, JSON.stringify(all || {})); return true; } catch (e) { return false; } }
  function defaultProducts() {
    return [
      { id: 'pd_half', name: '오전 반일 투어', adult: 1200, child: 600, meetTime: '08:30', meetPlace: '호텔 로비', pickup: true },
      { id: 'pd_sunset', name: '선셋 보트', adult: 1800, child: 900, meetTime: '15:30', meetPlace: '피어 2번 선착장', pickup: true }
    ];
  }
  function defaultSlots() {
    return [
      { id: 'sl_am', productId: 'pd_half', time: '09:00', cap: 12 },
      { id: 'sl_pm', productId: 'pd_sunset', time: '14:00', cap: 10 }
    ];
  }
  function defaultOptions() {
    return [
      { id: 'op_pickup', name: '호텔 픽업', price: 200 },
      { id: 'op_gear', name: '장비 대여', price: 300 },
      { id: 'op_meal', name: '식사 포함', price: 250 },
      { id: 'op_guide', name: '단독 가이드', price: 1500 }
    ];
  }
  function defaultVehicles() {
    return [
      { id: 'veh_a', name: '차량 A' },
      { id: 'veh_b', name: '차량 B' },
      { id: 'veh_c', name: '차량 C' }
    ];
  }
  function blankState() {
    return {
      v: 1,
      products: defaultProducts(),
      slots: defaultSlots(),
      options: defaultOptions(),
      vehicles: defaultVehicles(),
      bookings: [],
      slotState: {},
      seq: 0
    };
  }
  function isArr(x) { return Object.prototype.toString.call(x) === '[object Array]'; }
  function normalize(s) {
    if (!s || typeof s !== 'object') s = blankState();
    if (!isArr(s.products) || !s.products.length) s.products = defaultProducts();
    if (!isArr(s.slots)) s.slots = defaultSlots();
    if (!isArr(s.options)) s.options = defaultOptions();
    if (!isArr(s.vehicles) || !s.vehicles.length) s.vehicles = defaultVehicles();
    if (!isArr(s.bookings)) s.bookings = [];
    if (!s.slotState || typeof s.slotState !== 'object') s.slotState = {};
    for (var i = 0; i < s.products.length; i++) {
      var p = s.products[i]; if (!p) continue;
      if (!p.id) p.id = 'pd' + i;
      if (p.name == null) p.name = '';
      if (p.adult == null) p.adult = 0;
      if (p.child == null) p.child = 0;
      if (p.meetTime == null) p.meetTime = '';
      if (p.meetPlace == null) p.meetPlace = '';
      if (typeof p.pickup !== 'boolean') p.pickup = !!p.pickup;
    }
    for (var k = 0; k < s.slots.length; k++) {
      var sl = s.slots[k]; if (!sl) continue;
      if (!sl.id) sl.id = 'sl' + k;
      if (!sl.productId) sl.productId = s.products[0] ? s.products[0].id : '';
      if (sl.cap == null) sl.cap = 10;
      if (sl.time == null) sl.time = '';
    }
    for (var o = 0; o < s.options.length; o++) {
      var op = s.options[o]; if (!op) continue;
      if (!op.id) op.id = 'op' + o;
      if (op.name == null) op.name = '';
      if (op.price == null) op.price = 0;
    }
    for (var v = 0; v < s.vehicles.length; v++) {
      var vh = s.vehicles[v]; if (!vh) continue;
      if (!vh.id) vh.id = 'veh' + v;
      if (vh.name == null) vh.name = '';
    }
    for (var b = 0; b < s.bookings.length; b++) {
      var bk = s.bookings[b]; if (!bk) continue;
      if (!bk.id) bk.id = 'bk' + b;
      if (bk.adults == null) bk.adults = 1;
      if (bk.children == null) bk.children = 0;
      if (bk.infants == null) bk.infants = 0;
      if (!isArr(bk.options)) bk.options = [];
      if (!bk.status || ['booked', 'checked', 'done', 'cancelled'].indexOf(bk.status) < 0) bk.status = 'booked';
      if (bk.guest == null) bk.guest = '';
      if (bk.pickupHotel == null) bk.pickupHotel = '';
      if (bk.pickupTime == null) bk.pickupTime = '';
      if (bk.vehicleId == null) bk.vehicleId = '';
      if (bk.guide == null) bk.guide = '';
      if (bk.memo == null) bk.memo = '';
      if (!bk.code) bk.code = 'JBT-' + padN(bk.seq || (b + 1), 4);
    }
    if (s.seq == null) s.seq = s.bookings.length;
    return s;
  }
  function state(sid) {
    sid = String(sid || shopId());
    if (ST[sid]) return ST[sid];
    var all = storeAll(); var raw = all[sid]; var s;
    if (raw && typeof raw === 'object') { s = normalize(raw); }
    else { s = blankState(); all[sid] = s; writeAll(all); }
    ST[sid] = s;
    return s;
  }
  function save() {
    var sid = shopId(); var all = storeAll(); all[sid] = state(sid); return writeAll(all);
  }
  function resetState(sid) {
    sid = String(sid || shopId()); var s = blankState(); ST[sid] = s; var all = storeAll(); all[sid] = s; writeAll(all); return s;
  }

  /* 엔티티 조회 */
  function productById(s, id) { id = String(id || ''); for (var i = 0; i < s.products.length; i++) if (s.products[i] && String(s.products[i].id) === id) return s.products[i]; return null; }
  function slotById(s, id) { id = String(id || ''); for (var i = 0; i < s.slots.length; i++) if (s.slots[i] && String(s.slots[i].id) === id) return s.slots[i]; return null; }
  function optionById(s, id) { id = String(id || ''); for (var i = 0; i < s.options.length; i++) if (s.options[i] && String(s.options[i].id) === id) return s.options[i]; return null; }
  function vehicleById(s, id) { id = String(id || ''); if (!id) return null; for (var i = 0; i < s.vehicles.length; i++) if (s.vehicles[i] && String(s.vehicles[i].id) === id) return s.vehicles[i]; return null; }
  function bookingById(s, id) { id = String(id || ''); if (!id) return null; for (var i = 0; i < s.bookings.length; i++) if (s.bookings[i] && String(s.bookings[i].id) === id) return s.bookings[i]; return null; }
  function productNameL(p, l) {
    if (!p) return '';
    var nm = String(p.name || '');
    if (p.id === 'pd_half' && nm === '오전 반일 투어') return trl('pdHalf', l);
    if (p.id === 'pd_sunset' && nm === '선셋 보트') return trl('pdSunset', l);
    return nm;
  }
  function optNameL(o, l) {
    if (!o) return '';
    var nm = String(o.name || '');
    if (o.id === 'op_pickup' && nm === '호텔 픽업') return trl('opPickup', l);
    if (o.id === 'op_gear' && nm === '장비 대여') return trl('opGear', l);
    if (o.id === 'op_meal' && nm === '식사 포함') return trl('opMeal', l);
    if (o.id === 'op_guide' && nm === '단독 가이드') return trl('opGuide', l);
    return nm;
  }
  function vehNameL(v, l) {
    if (!v) return '';
    var nm = String(v.name || '');
    if (v.id === 'veh_a' && nm === '차량 A') return trl('vehA', l);
    if (v.id === 'veh_b' && nm === '차량 B') return trl('vehB', l);
    if (v.id === 'veh_c' && nm === '차량 C') return trl('vehC', l);
    return nm;
  }
  function slotLabel(sl, s, l) {
    if (!sl) return '';
    var p = productById(s, sl.productId);
    return String(sl.time || '') + ' ' + productNameL(p, l || lang());
  }

  /* =====================================================================
     요금 계산 — 성인×성인가 + 아동×아동가 + 옵션(1회) · 유아 무료
     ===================================================================== */
  function clampN(v, lo, hi) { var n = Math.round(num(v)); if (n < lo) n = lo; if (n > hi) n = hi; return n; }
  function quoteP(product, adults, children, optIds, s) {
    s = s || state();
    if (!product) product = s.products[0] || { id: '', adult: 0, child: 0 };
    adults = clampN(adults, 0, 99); children = clampN(children, 0, 99);
    var ar = num(product.adult), cr = num(product.child);
    var aT = adults * ar, cT = children * cr, oT = 0;
    optIds = optIds || [];
    for (var i = 0; i < optIds.length; i++) { var o = optionById(s, optIds[i]); if (o) oT += num(o.price); }
    return { productId: String(product.id || ''), adults: adults, children: children, adultRate: ar, childRate: cr, adultTotal: aT, childTotal: cT, optionTotal: oT, total: aT + cT + oT };
  }
  function quoteSlot(slotId, adults, children, optIds, s) {
    s = s || state();
    var sl = slotById(s, slotId) || s.slots[0] || { productId: '' };
    var p = productById(s, sl.productId) || s.products[0];
    var q = quoteP(p, adults, children, optIds, s);
    q.slotId = String(sl.id || ''); q.productId = String(p ? p.id : '');
    return q;
  }

  /* =====================================================================
     정원 · 상태
     ===================================================================== */
  function activePax(b) {
    if (!b) return 0;
    if (b.status === 'cancelled') return 0;
    return Math.max(0, Math.round(num(b.adults))) + Math.max(0, Math.round(num(b.children)));
  }
  function usedInSlot(s, slotId, date) {
    s = s || state(); var n = 0;
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.slotId) !== String(slotId)) continue;
      if (String(b.date) !== String(date)) continue;
      n += activePax(b);
    }
    return n;
  }
  function usedExclBooking(s, slotId, date, bookingId) {
    s = s || state(); var n = 0;
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.id) === String(bookingId)) continue;
      if (String(b.slotId) !== String(slotId)) continue;
      if (String(b.date) !== String(date)) continue;
      n += activePax(b);
    }
    return n;
  }
  function capOf(s, slotId) { var sl = slotById(s || state(), slotId); return sl ? Math.max(1, Math.round(num(sl.cap))) : 0; }
  function remainingInSlot(s, slotId, date) {
    s = s || state();
    return Math.max(0, capOf(s, slotId) - usedInSlot(s, slotId, date));
  }
  function badgeOf(used, cap) {
    if (used >= cap) return 'full';
    var rem = cap - used;
    if (rem <= Math.max(1, Math.floor(cap * 0.25))) return 'almost';
    return 'open';
  }
  function badgeKey(b) { return b === 'full' ? 'badgeFull' : b === 'almost' ? 'badgeAlmost' : 'badgeOpen'; }
  function bookingStatusKey(st) {
    if (st === 'checked') return 'checkedTag';
    if (st === 'done') return 'statDone';
    if (st === 'cancelled') return 'statCancelled';
    return 'statBooked';
  }
  function slotStateKey(s, slotId, date) { return String(date) + '|' + String(slotId); }
  function getSlotState(s, slotId, date) { var v = String((s.slotState || {})[slotStateKey(s, slotId, date)] || ''); return v === 'departed' || v === 'done' ? v : ''; }
  function setSlotState(s, slotId, date, v) {
    if (!s.slotState || typeof s.slotState !== 'object') s.slotState = {};
    s.slotState[slotStateKey(s, slotId, date)] = v;
  }

  /* 예약 생성/수정 */
  function newBooking(s, o) {
    o = o || {};
    var sl = slotById(s, o.slotId) || s.slots[0] || { id: '', productId: '' };
    var p = productById(s, sl.productId) || s.products[0] || { id: '' };
    var date = /^\d{4}-\d{2}-\d{2}$/.test(String(o.date || '')) ? String(o.date) : todayStr();
    var adults = clampN(o.adults == null ? 1 : o.adults, 0, 99);
    var children = clampN(o.children == null ? 0 : o.children, 0, 99);
    var infants = clampN(o.infants == null ? 0 : o.infants, 0, 99);
    var opts = isArr(o.options) ? o.options.slice() : [];
    var q = quoteP(p, adults, children, opts, s);
    s.seq = (Number(s.seq) || 0) + 1;
    var bk = {
      id: 'bk_' + s.seq + '_' + Date.now().toString(36),
      seq: s.seq,
      code: 'JBT-' + padN(s.seq, 4),
      slotId: String(sl.id || ''),
      productId: String(p.id || ''),
      date: date,
      guest: trimStr(o.guest || '') || tr('guestDefault'),
      adults: adults,
      children: children,
      infants: infants,
      options: opts,
      pickupHotel: trimStr(o.pickupHotel || '').slice(0, 40),
      pickupTime: normTime(o.pickupTime || ''),
      vehicleId: String(o.vehicleId || ''),
      guide: trimStr(o.guide || '').slice(0, 20),
      memo: String(o.memo || '').slice(0, 80),
      source: String(o.source || 'walkin'),
      status: String(o.status || 'booked'),
      adultTotal: q.adultTotal,
      childTotal: q.childTotal,
      optionTotal: q.optionTotal,
      total: q.total,
      createdAt: Date.now(),
      updatedAt: Date.now()
    };
    s.bookings.push(bk);
    return bk;
  }
  function recalcBooking(s, b) {
    if (!b) return;
    var p = productById(s, b.productId) || productById(s, (slotById(s, b.slotId) || {}).productId) || s.products[0];
    var q = quoteP(p, b.adults, b.children, b.options || [], s);
    b.adultTotal = q.adultTotal; b.childTotal = q.childTotal; b.optionTotal = q.optionTotal; b.total = q.total; b.updatedAt = Date.now();
  }

  /* =====================================================================
     UI 상태
     ===================================================================== */
  var UI = { open: false, tab: 'board', date: '', sheetSlot: '', dlg: null, qrSlot: '', qrDate: '', lastTab: '' };
  var G = { open: false, lang: 'ko', slotId: '', date: '', adults: 2, children: 0, opts: [], pickup: '', guest: '', done: false, code: '', lastId: '' };
  var LAST_SID = '';

  /* =====================================================================
     CSS — 화이트 단일 배경 · Gowun Dodum 감성 글씨체 · 전역 font-size 무변경
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v430Font')) return;
      var lk = document.createElement('link'); lk.id = 'v430Font'; lk.rel = 'stylesheet';
      lk.href = 'https://fonts.googleapis.com/css2?family=Gowun+Dodum&display=swap';
      (document.head || document.documentElement).appendChild(lk);
    } catch (eF) { }
    try {
      if (el('v430Css')) return;
      var FF = "font-family:'Gowun Dodum',-apple-system,system-ui,'Noto Sans KR',sans-serif;";
      var s = '';
      s += '#v430PosOpen{flex:none;height:28px;padding:0 8px;margin-right:4px;border-radius:8px;border:1.5px solid rgba(43,29,0,.35);background:rgba(255,255,255,.55);color:inherit;font-family:inherit;font-size:11px;font-weight:900;line-height:1;cursor:pointer;white-space:nowrap}' +
           '#v430Hotel{position:fixed;inset:0;z-index:100300;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.45);padding:12px;' + FF + '}' +
           '#v430Hotel[hidden]{display:none !important}' +
           '.v430Card{width:min(980px,96vw);height:min(760px,calc(100dvh - 24px));display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;border-radius:20px;border:1.5px solid #E2E8F0;box-shadow:0 18px 60px rgba(15,23,42,.28);overflow:hidden;box-sizing:border-box}' +
           'html[data-theme="dark"] .v430Card{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v430Card *{box-sizing:border-box}' +
           '.v430Head{flex:none;display:flex;align-items:center;gap:8px;height:54px;padding:0 12px 0 18px;border-bottom:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v430Head{background:#161A22;border-color:#334155}' +
           '.v430Head b{font-size:17px;font-weight:900;letter-spacing:-.3px;white-space:nowrap}' +
           '.v430Head span{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:800;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430X{flex:none;width:34px;height:34px;border:0;border-radius:10px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;padding:0}' +
           'html[data-theme="dark"] .v430X{background:#242B38;color:#E2E8F0}' +
           '.v430Tabs{flex:none;display:flex;gap:6px;padding:10px 14px;border-bottom:1.5px solid #E2E8F0;overflow-x:auto;-webkit-overflow-scrolling:touch}' +
           'html[data-theme="dark"] .v430Tabs{border-color:#334155}' +
           '.v430Tab{flex:none;min-height:38px;padding:0 14px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}' +
           'html[data-theme="dark"] .v430Tab{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v430Tab.on{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v430Body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:14px 16px 22px}' +
           /* 날짜 선택 */
           '.v430DateNav{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:12px}' +
           '.v430DateNav button{min-height:36px;padding:0 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v430DateNav button{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v430DateLab{margin-left:auto;font-size:14px;font-weight:900;color:#0F172A;white-space:nowrap}' +
           'html[data-theme="dark"] .v430DateLab{color:#F2F4F8}' +
           /* 회차 타일 */
           '.v430SlotGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}' +
           '.v430Slot{position:relative;display:flex;flex-direction:column;align-items:stretch;gap:6px;min-height:132px;padding:13px 14px 12px;border-radius:16px;border:2px solid #CBD5E1;background:#FFFFFF;color:#0F172A;text-align:left;font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .08s}' +
           'html[data-theme="dark"] .v430Slot{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v430Slot:active{transform:scale(.97)}' +
           '.v430SlotTop{display:flex;align-items:center;gap:6px}' +
           '.v430SlotTime{font-size:21px;font-weight:900;letter-spacing:-.4px;line-height:1.1}' +
           '.v430SlotName{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430SlotState{flex:none;font-style:normal;font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;background:#0F172A;color:#FFFFFF}' +
           '.v430Gauge{position:relative;height:10px;border-radius:999px;background:#E2E8F0;overflow:hidden}' +
           'html[data-theme="dark"] .v430Gauge{background:#334155}' +
           '.v430GaugeFill{display:block;height:100%;border-radius:999px;background:#2563EB;transition:width .18s}' +
           '.v430GaugeFill.b-almost{background:#F59E0B}' +
           '.v430GaugeFill.b-full{background:#DC2626}' +
           '.v430SlotFoot{display:flex;align-items:center;gap:6px}' +
           '.v430SlotCap{flex:1 1 auto;font-size:12.5px;font-weight:900;color:#475569}' +
           'html[data-theme="dark"] .v430SlotCap{color:#CBD5E1}' +
           '.v430Badge{flex:none;font-style:normal;font-size:11px;font-weight:900;padding:3px 9px;border-radius:999px}' +
           '.v430Badge.b-open{background:#EFF6FF;color:#1D4ED8}' +
           '.v430Badge.b-almost{background:#FEF3C7;color:#B45309}' +
           '.v430Badge.b-full{background:#FEE2E2;color:#B91C1C}' +
           '.v430AddBtn{min-height:42px;padding:0 16px;border-radius:12px;border:1.5px dashed #94A3B8;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v430AddBtn{background:#161A22;color:#CBD5E1}' +
           '.v430BoardFoot{margin-top:12px}' +
           '.v430Empty{font-size:13px;font-weight:800;color:#94A3B8;padding:6px 0 10px}' +
           /* 회차 시트 */
           '.v430SheetOv{position:absolute;inset:0;z-index:5;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,23,42,.35)}' +
           '.v430Sheet{width:min(580px,100%);max-height:90%;overflow-y:auto;background:#FFFFFF;color:#0F172A;border-radius:20px 20px 0 0;border-top:1.5px solid #E2E8F0;padding:16px 16px 20px;box-shadow:0 -10px 40px rgba(15,23,42,.2)}' +
           'html[data-theme="dark"] .v430Sheet{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v430SheetHead{display:flex;align-items:center;gap:8px;margin-bottom:8px}' +
           '.v430SheetHead b{flex:0 1 auto;min-width:0;font-size:18px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430SheetHead span{flex:1 1 auto;min-width:0;font-size:12px;font-weight:800;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430MeetLine{display:block;margin:0 0 10px;padding:9px 12px;border-radius:12px;background:#F8FAFC;border:1.5px solid #E2E8F0;font-size:12.5px;font-weight:900}' +
           'html[data-theme="dark"] .v430MeetLine{background:#1B2230;border-color:#334155}' +
           '.v430Bk{display:flex;align-items:stretch;gap:6px;margin-bottom:7px;padding:9px;border-radius:13px;border:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v430Bk{background:#1B2230;border-color:#334155}' +
           '.v430Bk.st-checked{border-color:#93C5FD;background:#EFF6FF}' +
           '.v430Bk.st-done{background:#F1F5F9}' +
           '.v430Bk.st-cancelled{opacity:.6}' +
           '.v430BkMain{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;align-items:flex-start;gap:2px;border:0;background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer;padding:0}' +
           '.v430BkTop{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
           '.v430BkTop b{font-size:14.5px;font-weight:900}' +
           '.v430BkSt{font-style:normal;font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;background:#EFF6FF;color:#1D4ED8}' +
           '.v430BkSt.s-checked{background:#2563EB;color:#FFFFFF}' +
           '.v430BkSt.s-done{background:#E2E8F0;color:#475569}' +
           '.v430BkSt.s-cancelled{background:#FEE2E2;color:#B91C1C}' +
           '.v430BkMeta{font-size:12px;font-weight:800;color:#475569;line-height:1.35}' +
           'html[data-theme="dark"] .v430BkMeta{color:#CBD5E1}' +
           '.v430BkMemo{font-size:11.5px;font-weight:800;color:#94A3B8}' +
           '.v430BkCheck{flex:none;align-self:center;min-height:40px;max-width:118px;padding:4px 10px;border-radius:11px;border:1.5px solid #2563EB;background:#EFF6FF;color:#1D4ED8;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;line-height:1.2}' +
           '.v430BkCheck.on{background:#2563EB;color:#FFFFFF}' +
           '.v430SheetActs{display:flex;gap:7px;flex-wrap:wrap;margin-top:8px}' +
           '.v430SAct{min-height:44px;padding:0 14px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v430SAct{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v430SAct.pri{flex:1 1 auto;background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v430SAct[disabled]{opacity:.5;cursor:default}' +
           '.v430ExtraRow{display:flex;gap:6px;margin-top:8px}' +
           '.v430ExtraIn{flex:0 0 110px;width:110px;height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:13px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v430ExtraIn{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v430ExtraBtn{flex:1 1 auto;min-height:42px;padding:0 12px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v430ExtraBtn{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           /* 픽업 · 배차 */
           '.v430SecT{margin:16px 0 8px;font-size:14px;font-weight:900}' +
           '.v430ProdMeet{margin-bottom:10px;padding:11px 12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v430ProdMeet{background:#1B2230;border-color:#334155}' +
           '.v430ProdMeet>b{display:block;font-size:13.5px;font-weight:900;margin-bottom:7px}' +
           '.v430MeetRow{display:flex;align-items:center;gap:5px;flex-wrap:wrap;margin-bottom:5px}' +
           '.v430MeetRow:last-child{margin-bottom:0}' +
           '.v430MeetRow label{flex:0 0 68px;font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v430MeetRow .v430MeetT{flex:0 0 124px;width:124px}' +
           '.v430MeetRow .v430MeetP{flex:1 1 160px;min-width:0}' +
           '.v430Inp{height:38px;border:1.5px solid #CBD5E1;border-radius:9px;padding:0 9px;font-family:inherit;font-size:13px;font-weight:800;background:#FFFFFF;color:#0F172A;min-width:0}' +
           'html[data-theme="dark"] .v430Inp{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v430Mode{min-height:36px;padding:0 11px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#64748B;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v430Mode{background:#161A22;color:#94A3B8;border-color:#475569}' +
           '.v430Mode.on{background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}' +
           '.v430VehG{margin-bottom:10px;border-radius:14px;border:1.5px solid #E2E8F0;overflow:hidden}' +
           'html[data-theme="dark"] .v430VehG{border-color:#334155}' +
           '.v430VehHead{display:flex;align-items:center;gap:8px;padding:8px 12px;background:#F8FAFC;border-bottom:1.5px solid #E2E8F0}' +
           'html[data-theme="dark"] .v430VehHead{background:#1B2230;border-color:#334155}' +
           '.v430VehHead b{flex:1 1 auto;font-size:13.5px;font-weight:900}' +
           '.v430VehHead span{flex:none;font-size:12px;font-weight:900;color:#64748B}' +
           '.v430PickupRow{display:flex;align-items:center;gap:8px;width:100%;min-height:46px;padding:7px 12px;border:0;border-bottom:1px dashed #E2E8F0;background:#FFFFFF;color:#0F172A;font-family:inherit;text-align:left;cursor:pointer}' +
           'html[data-theme="dark"] .v430PickupRow{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v430PickupRow:last-child{border-bottom:0}' +
           '.v430PTime{flex:0 0 48px;font-size:14px;font-weight:900;color:#2563EB}' +
           '.v430PInfo{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
           '.v430PInfo b{font-size:13px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430PInfo span{font-size:11.5px;font-weight:800;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430PSlot{flex:none;font-size:11.5px;font-weight:900;color:#475569;white-space:nowrap}' +
           '.v430PickSum{display:inline-block;margin:0 0 8px;padding:6px 11px;border-radius:999px;background:#F1F5F9;font-size:12px;font-weight:900;color:#475569}' +
           /* 요금 · 옵션 */
           '.v430ProdCard{margin-bottom:8px;padding:10px 12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v430ProdCard{background:#1B2230;border-color:#334155}' +
           '.v430ProdCard .v430PName{width:100%;margin-bottom:7px}' +
           '.v430ProdRates{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
           '.v430RateF{display:inline-flex;align-items:center;gap:5px}' +
           '.v430RateF label{font-size:12px;font-weight:900;color:#64748B}' +
           '.v430RateF .v430Pr{flex:0 0 92px;width:92px;text-align:right}' +
           '.v430RateF em{font-style:normal;font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v430InfTag{font-style:normal;font-size:11.5px;font-weight:900;padding:3px 9px;border-radius:999px;background:#DCFCE7;color:#15803D}' +
           '.v430Example{margin:6px 0 2px;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v430OptRow{display:flex;align-items:center;gap:5px;margin-bottom:6px}' +
           '.v430OptRow .v430OName{flex:1 1 auto}' +
           '.v430Pr{flex:0 0 88px;width:88px;text-align:right}' +
           '.v430PUnit{flex:none;font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v430XSm{flex:none;width:34px;height:34px;border-radius:9px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#DC2626;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v430AddSm{min-height:38px;padding:0 13px;border-radius:10px;border:1.5px dashed #94A3B8;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;margin-top:4px}' +
           'html[data-theme="dark"] .v430AddSm{background:#161A22;color:#CBD5E1}' +
           '.v430SaveRow{margin-top:16px;display:flex;justify-content:flex-end}' +
           '#v430RateSave{min-height:44px;padding:0 20px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           /* 손님 QR 탭 */
           '.v430QrWrap{display:flex;flex-direction:column;gap:10px;max-width:560px}' +
           '.v430QLab{font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v430QrSel,.v430QrInp{height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 10px;font-family:inherit;font-size:14px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v430QrSel,html[data-theme="dark"] .v430QrInp{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v430QrRow{display:flex;gap:8px}' +
           '.v430QrRow>div{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:5px}' +
           '.v430Prev{font-size:12px;font-weight:800;color:#64748B}' +
           '#v430QrPreview{min-height:46px;padding:0 18px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           '.v430QrBox{display:flex;flex-direction:column;gap:6px;padding:12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#F8FAFC}' +
           'html[data-theme="dark"] .v430QrBox{background:#1B2230;border-color:#334155}' +
           '.v430QrBox small{font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v430QrBox code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;font-weight:700;color:#0F172A;word-break:break-all;line-height:1.45}' +
           'html[data-theme="dark"] .v430QrBox code{color:#E2E8F0}' +
           '.v430QrBox button{align-self:flex-start;min-height:36px;padding:0 13px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
           /* 다이얼로그 */
           '#v430Dlg{position:fixed;inset:0;z-index:100330;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.4);padding:18px;' + FF + '}' +
           '#v430Dlg[hidden]{display:none !important}' +
           '.v430DlgCard{width:min(430px,100%);max-height:90vh;overflow-y:auto;background:#FFFFFF;color:#0F172A;border-radius:18px;border:1.5px solid #E2E8F0;box-shadow:0 16px 50px rgba(15,23,42,.3);padding:16px;box-sizing:border-box}' +
           'html[data-theme="dark"] .v430DlgCard{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v430DlgCard>b{display:block;font-size:15px;font-weight:900;margin-bottom:10px}' +
           '.v430DlgCard input,.v430DlgCard select{width:100%;height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:14px;font-weight:800;background:#FFFFFF;color:#0F172A;margin-bottom:9px;box-sizing:border-box}' +
           'html[data-theme="dark"] .v430DlgCard input,html[data-theme="dark"] .v430DlgCard select{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v430DlgRow{display:flex;align-items:center;gap:8px;margin-bottom:9px}' +
           '.v430DlgRow label{flex:0 0 70px;font-size:12px;font-weight:900;color:#64748B}' +
           '.v430DlgRow input,.v430DlgRow select{margin-bottom:0;flex:1 1 auto;min-width:0}' +
           '.v430Dlg3{display:flex;gap:6px;margin-bottom:9px}' +
           '.v430Dlg3>div{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:3px}' +
           '.v430Dlg3 label{font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v430Dlg3 input{margin-bottom:0}' +
           '.v430Opts{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}' +
           '.v430OptChip{min-height:36px;padding:0 11px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v430OptChip{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v430OptChip.on{background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}' +
           '.v430SrcRow{display:flex;gap:6px;margin-bottom:10px}' +
           '.v430BkBreak{font-size:12px;font-weight:800;color:#64748B;margin-bottom:4px;line-height:1.4}' +
           '.v430BkTotalRow{display:flex;align-items:baseline;gap:8px;margin-bottom:12px}' +
           '.v430BkTotalRow span{flex:1 1 auto;font-size:12px;font-weight:900;color:#64748B}' +
           '.v430BkTotalRow b{font-size:19px;font-weight:900}' +
           '.v430DlgActs{display:flex;gap:7px;justify-content:flex-end;flex-wrap:wrap}' +
           '.v430DlgActs button{min-height:42px;padding:0 14px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v430DlgActs button.pri{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v430DlgActs button.danger{background:#DC2626;border-color:#DC2626;color:#FFFFFF}' +
           /* 손님 화면 */
           '#v430Guest{position:fixed;inset:0;z-index:100360;display:flex;justify-content:center;background:#E2E8F0;' + FF + '}' +
           '#v430Guest[hidden]{display:none !important}' +
           '.v430GCard{width:min(430px,100vw);height:100%;display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;overflow:hidden;position:relative}' +
           'html[data-theme="dark"] .v430GCard{background:#161A22;color:#F2F4F8}' +
           '.v430GHead{flex:none;display:flex;align-items:center;gap:8px;padding:14px 14px 6px}' +
           '.v430GShop{flex:1 1 auto;min-width:0}' +
           '.v430GShop b{display:block;font-size:17px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430GShop span{display:block;font-size:12px;font-weight:800;color:#64748B;margin-top:2px}' +
           '#v430GuestClose{flex:none;width:34px;height:34px;border:0;border-radius:10px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;padding:0}' +
           '.v430GLangs{flex:none;display:flex;gap:4px;padding:6px 10px 10px;overflow-x:auto;-webkit-overflow-scrolling:touch;border-bottom:1.5px solid #E2E8F0}' +
           '.v430GLang{flex:none;min-height:30px;padding:0 7px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#475569;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v430GLang.on{background:#0F172A;border-color:#0F172A;color:#FFFFFF}' +
           '.v430GBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:12px 14px 18px}' +
           '.v430GDone{margin:0 0 10px;padding:12px;border-radius:12px;background:#DCFCE7;border:1.5px solid #86EFAC;color:#15803D;font-size:13.5px;font-weight:900;text-align:center}' +
           '.v430GVoucher{margin:0 0 12px;padding:12px;border-radius:14px;border:1.5px dashed #93C5FD;background:#EFF6FF;color:#1E3A8A}' +
           '.v430GVoucher small{display:block;font-size:11px;font-weight:900;color:#3B82F6;margin-bottom:2px}' +
           '.v430GVoucher b{display:block;font-size:22px;font-weight:900;letter-spacing:1px;margin-bottom:4px}' +
           '.v430GVoucher div{font-size:12px;font-weight:800;line-height:1.5}' +
           '.v430GField{display:flex;align-items:center;gap:8px;margin-bottom:10px}' +
           '.v430GField label{flex:0 0 74px;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v430GField input[type="date"]{flex:1 1 auto;min-width:0;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 9px;font-family:inherit;font-size:13.5px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           '.v430GField input[type="text"]{flex:1 1 auto;min-width:0;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:13.5px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v430GField input{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v430GStepper{flex:1 1 auto;display:flex;align-items:center;gap:8px}' +
           '.v430GStepper button{flex:none;width:40px;height:40px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer}' +
           '.v430GStepper b{flex:1 1 auto;text-align:center;font-size:15px;font-weight:900}' +
           '.v430GSecT{margin:12px 0 6px;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v430GSlots{display:flex;flex-direction:column;gap:7px}' +
           '.v430GSlot{display:flex;align-items:center;gap:8px;width:100%;min-height:52px;padding:8px 12px;border-radius:13px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#0F172A;font-family:inherit;text-align:left;cursor:pointer}' +
           'html[data-theme="dark"] .v430GSlot{background:#1B2230;color:#F2F4F8;border-color:#334155}' +
           '.v430GSlot.on{border-color:#2563EB;background:#EFF6FF}' +
           '.v430GSlot.full{opacity:.55}' +
           '.v430GSlot b{flex:0 0 auto;font-size:16px;font-weight:900}' +
           '.v430GSlot .v430GSlName{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
           '.v430GSlName strong{font-size:13.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v430GSlName em{font-style:normal;font-size:11.5px;font-weight:900;color:#15803D}' +
           '.v430GSlName em.full{color:#B91C1C}' +
           '.v430GOpts{display:flex;flex-wrap:wrap;gap:6px}' +
           '.v430GOpt{min-height:38px;padding:0 12px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v430GOpt.on{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v430GOpt small{font-size:11px;font-weight:800;opacity:.85;margin-left:3px}' +
           '.v430GSum{margin-top:12px;padding:12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#F8FAFC}' +
           'html[data-theme="dark"] .v430GSum{background:#1B2230;border-color:#334155}' +
           '.v430GSumRow{display:flex;align-items:baseline;gap:8px;padding:4px 0;font-size:13px}' +
           '.v430GSumRow span{flex:1 1 auto;font-weight:800;color:#475569}' +
           '.v430GSumRow b{flex:none;font-weight:900}' +
           '.v430GTotalRow{margin-top:4px;padding-top:8px;border-top:1.5px solid #E2E8F0}' +
           '.v430GTotalRow b{font-size:20px;letter-spacing:-.3px}' +
           '.v430GFoot{margin-top:14px;padding-bottom:env(safe-area-inset-bottom,0px)}' +
           '#v430GBook{width:100%;min-height:50px;border-radius:14px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer}' +
           '@media (max-width:520px){.v430Card{width:100vw;height:calc(100dvh - 8px);border-radius:16px}.v430Head{height:50px;padding:0 8px 0 14px}.v430Body{padding:12px 12px 18px}.v430SlotGrid{grid-template-columns:repeat(2,minmax(0,1fr))}.v430Slot{padding:10px 10px 9px;min-height:120px}.v430SlotTime{font-size:18px}#v430Hotel{padding:4px}}';
      var st = document.createElement('style'); st.id = 'v430Css'; st.textContent = s;
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     DOM 보장
     ===================================================================== */
  function ensureOverlay() {
    var d = el('v430Hotel');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v430Hotel'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureDlg() {
    var d = el('v430Dlg');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v430Dlg'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureGuest() {
    var d = el('v430Guest');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v430Guest'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }

  /* =====================================================================
     공통 — 날짜 네비게이션 · 활성 예약
     ===================================================================== */
  function curDate() { if (!/^\d{4}-\d{2}-\d{2}$/.test(String(UI.date || ''))) UI.date = todayStr(); return UI.date; }
  function dateNavHtml() {
    var d = curDate();
    return '<div class="v430DateNav">' +
      '<button type="button" data-v430-date="prev">' + esc(tr('datePrev')) + '</button>' +
      '<button type="button" data-v430-date="today">' + esc(tr('dateToday')) + '</button>' +
      '<span class="v430DateLab" id="v430DateLab">' + esc(dateLabel(d)) + '</span>' +
      '<button type="button" data-v430-date="next">' + esc(tr('dateNext')) + '</button>' +
      '</div>';
  }
  function navDate(dir) {
    var d = curDate();
    if (dir === 'today') UI.date = todayStr();
    else if (dir === 'prev') UI.date = addDaysStr(d, -1);
    else if (dir === 'next') UI.date = addDaysStr(d, 1);
    else return false;
    renderOverlay(); return true;
  }
  function bookingsFor(s, slotId, date) {
    var out = [];
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.slotId) !== String(slotId)) continue;
      if (String(b.date) !== String(date)) continue;
      out.push(b);
    }
    out.sort(function (x, y) { return (Number(x.seq) || 0) - (Number(y.seq) || 0); });
    return out;
  }

  /* =====================================================================
     ① 투어 상품 · 회차별 정원 보드
     ===================================================================== */
  function slotTileHtml(s, sl, date) {
    var p = productById(s, sl.productId);
    var cap = Math.max(1, Math.round(num(sl.cap)));
    var used = usedInSlot(s, sl.id, date);
    var rem = Math.max(0, cap - used);
    var bg = badgeOf(used, cap);
    var pct = Math.max(0, Math.min(100, Math.round(used / cap * 100)));
    var stt = getSlotState(s, sl.id, date);
    var h = '<button type="button" class="v430Slot" data-v430-slot="' + esc(sl.id) + '" data-badge="' + esc(bg) + '" data-used="' + esc(String(used)) + '" data-cap="' + esc(String(cap)) + '" aria-label="' + esc(String(sl.time || '') + ' ' + productNameL(p, lang())) + '">' +
      '<span class="v430SlotTop"><b class="v430SlotTime">' + esc(sl.time || '') + '</b><span class="v430SlotName">' + esc(productNameL(p, lang())) + '</span>' +
      (stt ? '<i class="v430SlotState">' + esc(tr(stt === 'done' ? 'slotDone' : 'slotDeparted')) + '</i>' : '') + '</span>' +
      '<span class="v430Gauge"><span class="v430GaugeFill b-' + esc(bg) + '" style="width:' + pct + '%"></span></span>' +
      '<span class="v430SlotFoot"><span class="v430SlotCap">' + esc(used + ' / ' + cap) + '</span><em class="v430Badge b-' + esc(bg) + '">' + esc(tr(badgeKey(bg))) + '</em></span>' +
      '<span class="v430SlotCap" style="font-size:11.5px">' + esc(bg === 'full' ? tr('badgeFull') : tr('remainSeats', { n: rem })) + '</span>' +
      '</button>';
    return h;
  }
  function boardHtml(s) {
    var date = curDate();
    var h = '<div id="v430Board">';
    h += dateNavHtml();
    h += '<div class="v430SlotGrid" id="v430SlotGrid">';
    for (var i = 0; i < s.slots.length; i++) {
      var sl = s.slots[i]; if (!sl) continue;
      h += slotTileHtml(s, sl, date);
    }
    h += '</div>';
    if (!s.slots.length) h += '<div class="v430Empty">' + esc(tr('noSlots')) + '</div>';
    h += '<div class="v430BoardFoot"><button type="button" class="v430AddBtn" id="v430SlotAddBtn" data-v430-slotadd="1">' + esc(tr('addSlot')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function rosterRowHtml(s, b) {
    var st = String(b.status || 'booked');
    var stKey = bookingStatusKey(st);
    var when = !trimStr(b.pickupHotel) ? tr('selfMeet') : (tr('pickupL') + (b.pickupTime ? (' ' + b.pickupTime) : '') + ' · ' + trimStr(b.pickupHotel) + ' · ' + (b.vehicleId ? (vehNameL(vehicleById(s, b.vehicleId), lang()) || tr('vehicleNone')) : tr('unassignedV')));
    var opts = [];
    for (var i = 0; i < (b.options || []).length; i++) { var o = optionById(s, b.options[i]); if (o) opts.push(optNameL(o, lang())); }
    var h = '<div class="v430Bk st-' + esc(st) + '" data-v430-bkrow="' + esc(b.id) + '">' +
      '<button type="button" class="v430BkMain" data-v430-bk="' + esc(b.id) + '">' +
      '<span class="v430BkTop"><b>' + esc(b.guest || '') + '</b><em class="v430BkSt s-' + esc(st) + '">' + esc(tr(stKey)) + '</em>' +
      (b.source === 'qr' ? '<em class="v430BkSt" style="background:#F1F5F9;color:#64748B">' + esc(tr('srcQr')) + '</em>' : '') + '</span>' +
      '<span class="v430BkMeta">' + esc(tr('paxLine', { a: b.adults, c: b.children })) + (num(b.infants) > 0 ? (' · ' + tr('infantsL') + ' ' + b.infants) : '') + ' · ' + esc(money(b.total)) + '</span>' +
      '<span class="v430BkMeta">' + esc(when) + (b.guide ? (' · ' + tr('guideL') + ' ' + b.guide) : '') + '</span>' +
      (b.options && b.options.length ? ('<span class="v430BkMeta">' + esc(tr('optionL') + ': ' + opts.join(', ')) + '</span>') : '') +
      (trimStr(b.memo) ? ('<span class="v430BkMemo">' + esc(b.memo) + '</span>') : '') +
      '</button>';
    if (st === 'booked') h += '<button type="button" class="v430BkCheck" data-v430-check="' + esc(b.id) + '">' + esc(tr('checkBtn')) + '</button>';
    else if (st === 'checked') h += '<button type="button" class="v430BkCheck on" data-v430-check="' + esc(b.id) + '">' + esc(tr('checkedTag')) + '</button>';
    h += '</div>';
    return h;
  }
  function slotSheetHtml(s, sl, date) {
    var p = productById(s, sl.productId);
    var cap = Math.max(1, Math.round(num(sl.cap)));
    var used = usedInSlot(s, sl.id, date);
    var rem = Math.max(0, cap - used);
    var list = bookingsFor(s, sl.id, date);
    var stt = getSlotState(s, sl.id, date);
    var h = '<div class="v430SheetOv" id="v430SlotSheetOv"><div class="v430Sheet" id="v430SlotSheet" role="dialog" aria-modal="true" aria-label="' + esc(tr('rosterTitle')) + '">';
    h += '<div class="v430SheetHead"><b>' + esc(String(sl.time || '') + ' · ' + productNameL(p, lang())) + '</b><span id="v430SheetSub">' + esc(dateLabel(date) + ' · ' + used + ' / ' + cap + ' · ' + (rem > 0 ? tr('remainSeats', { n: rem }) : tr('badgeFull'))) + '</span><button type="button" class="v430X" id="v430SlotClose" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    h += '<div class="v430MeetLine">' + esc(tr('meetTimeShort', { t: p && p.meetTime ? p.meetTime : '-' }) + ' · ' + ((p && p.meetPlace) ? p.meetPlace : '-') + ' · ' + (p && p.pickup ? tr('pickupOn') : tr('pickupOff'))) + '</div>';
    h += '<div id="v430Roster">';
    for (var i = 0; i < list.length; i++) h += rosterRowHtml(s, list[i]);
    if (!list.length) h += '<div class="v430Empty">' + esc(tr('noBookings')) + '</div>';
    h += '</div>';
    h += '<div class="v430SheetActs">' +
      '<button type="button" class="v430SAct pri" id="v430DepartBtn" data-v430-depart="1"' + (stt ? ' disabled' : '') + '>' + esc(stt ? tr('departedBtn') : tr('departBtn')) + '</button>' +
      '<button type="button" class="v430SAct" id="v430EndBtn" data-v430-end="1"' + (stt === 'done' ? ' disabled' : '') + '>' + esc(stt === 'done' ? tr('endedBtn') : tr('endBtn')) + '</button>' +
      '<button type="button" class="v430SAct" id="v430AddBkBtn" data-v430-addbk="1">' + esc(tr('walkinAdd')) + '</button>' +
      '</div>';
    h += '<div class="v430ExtraRow"><input type="number" class="v430ExtraIn" id="v430ExtraAmt" min="0" step="10" inputmode="numeric" placeholder="' + esc(tr('extraAmtPh')) + '" aria-label="' + esc(tr('extraAmtPh')) + '"><button type="button" class="v430ExtraBtn" id="v430PosExtraBtn" data-v430-extpos="1">' + esc(tr('posExtra')) + '</button></div>';
    h += '</div></div>';
    return h;
  }

  /* 회차 상태 동작 */
  function toggleCheck(bid) {
    var s = state(); var b = bookingById(s, bid); if (!b) return false;
    if (b.status === 'booked') { b.status = 'checked'; b.updatedAt = Date.now(); save(); toast(tr('checkedToast')); }
    else if (b.status === 'checked') { b.status = 'booked'; b.updatedAt = Date.now(); save(); toast(tr('uncheckedToast')); }
    else return false;
    renderOverlay(); return true;
  }
  function departSlot(slotId, date) {
    var s = state(); var sl = slotById(s, slotId); if (!sl) return false;
    setSlotState(s, sl.id, date, 'departed'); save(); toast(tr('departedToast')); renderOverlay(); return true;
  }
  function endSlot(slotId, date) {
    var s = state(); var sl = slotById(s, slotId); if (!sl) return false;
    setSlotState(s, sl.id, date, 'done');
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.slotId) !== String(sl.id) || String(b.date) !== String(date)) continue;
      if (b.status === 'booked' || b.status === 'checked') { b.status = 'done'; b.updatedAt = Date.now(); }
    }
    save(); toast(tr('endedToast')); renderOverlay(); return true;
  }
  function extraToPos() {
    var s = state(); var sl = slotById(s, UI.sheetSlot);
    var amtEl = el('v430ExtraAmt'); var amt = Math.round(num(amtEl ? amtEl.value : 0));
    var u = U417();
    if (amt > 0 && u && u.pos && u.pos.cart) {
      var c = u.pos.cart(); if (!c.lines) c.lines = [];
      c.lines.push({ kind: 'manual', id: 'tour_' + (sl ? sl.id : 'x') + '_' + Date.now(), name: tr('extraLineName') + (sl ? (' · ' + String(sl.time || '')) : ''), price: amt, qty: 1, sectionId: '' });
      try { if (typeof u.renderPos === 'function') u.renderPos(true); } catch (e0) { }
    }
    closeOverlay();
    try { if (u && typeof u.posShow === 'function') u.posShow(true); } catch (e1) { }
    enhancePos();
    return amt;
  }

  /* =====================================================================
     ② 집합 장소 · 픽업 호텔 · 차량 배차 관리
     ===================================================================== */
  function pickupsForDate(s, date) {
    var out = [];
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.date) !== String(date)) continue;
      if (b.status === 'cancelled') continue;
      if (!trimStr(b.pickupHotel)) continue;
      out.push(b);
    }
    return out;
  }
  function directCountForDate(s, date) {
    var n = 0;
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.date) !== String(date)) continue;
      if (b.status === 'cancelled') continue;
      if (trimStr(b.pickupHotel)) continue;
      n += activePax(b);
    }
    return n;
  }
  function pickupGroups(s, date) {
    var list = pickupsForDate(s, date);
    var order = []; var map = {};
    for (var v = 0; v < s.vehicles.length; v++) {
      var vh = s.vehicles[v]; if (!vh) continue;
      order.push(String(vh.id)); map[String(vh.id)] = { id: String(vh.id), name: vehNameL(vh, lang()), items: [] };
    }
    order.push(''); map[''] = { id: '', name: tr('unassignedV'), items: [] };
    for (var i = 0; i < list.length; i++) {
      var b = list[i];
      var vid = String(b.vehicleId || '');
      if (!map[vid]) { map[vid] = { id: vid, name: tr('vehicleNone'), items: [] }; order.push(vid); }
      map[vid].items.push(b);
    }
    var groups = [];
    for (var k = 0; k < order.length; k++) {
      var g = map[order[k]];
      if (!g || !g.items.length) continue;
      g.items.sort(function (x, y) {
        var tx = trimStr(x.pickupTime), ty = trimStr(y.pickupTime);
        if (tx === ty) return (Number(x.seq) || 0) - (Number(y.seq) || 0);
        if (!tx) return 1; if (!ty) return -1;
        return tx < ty ? -1 : 1;
      });
      var pax = 0; for (var j = 0; j < g.items.length; j++) pax += activePax(g.items[j]);
      g.pax = pax;
      groups.push(g);
    }
    return groups;
  }
  function pickupHtml(s) {
    var date = curDate();
    var h = '<div id="v430Pickup">';
    h += dateNavHtml();
    h += '<div class="v430SecT">' + esc(tr('meetSettingsTitle')) + '</div>';
    for (var i = 0; i < s.products.length; i++) {
      var p = s.products[i]; if (!p) continue;
      h += '<div class="v430ProdMeet" data-v430-meetprod="' + esc(p.id) + '">' +
        '<b>' + esc(productNameL(p, lang())) + '</b>' +
        '<div class="v430MeetRow"><label>' + esc(tr('meetTimeL')) + '</label><input type="time" class="v430Inp v430MeetT" data-v430-mtime="' + esc(p.id) + '" value="' + esc(p.meetTime || '') + '" aria-label="' + esc(tr('meetTimeL')) + '">' +
        '<input type="text" class="v430Inp v430MeetP" data-v430-mplace="' + esc(p.id) + '" value="' + esc(p.meetPlace || '') + '" maxlength="40" placeholder="' + esc(tr('meetPlaceL')) + '" aria-label="' + esc(tr('meetPlaceL')) + '"></div>' +
        '<div class="v430MeetRow"><label>' + esc(tr('pickupAvailL')) + '</label>' +
        '<button type="button" class="v430Mode' + (p.pickup ? ' on' : '') + '" data-v430-mpickup="' + esc(p.id) + '" aria-pressed="' + (p.pickup ? 'true' : 'false') + '">' + esc(p.pickup ? tr('pickupToggleOn') : tr('pickupToggleOff')) + '</button></div>' +
        '</div>';
    }
    h += '<div class="v430SecT">' + esc(tr('pickupRouteTitle')) + ' · ' + esc(dateLabel(date)) + '</div>';
    var groups = pickupGroups(s, date);
    if (!groups.length) h += '<div class="v430Empty">' + esc(tr('noPickups')) + '</div>';
    var direct = directCountForDate(s, date);
    if (direct > 0) h += '<span class="v430PickSum" id="v430DirectSum">' + esc(tr('directMeetN', { n: direct })) + '</span>';
    for (var gi = 0; gi < groups.length; gi++) {
      var g = groups[gi];
      h += '<div class="v430VehG" data-v430-veh="' + esc(g.id || 'none') + '"><div class="v430VehHead"><b>' + esc(g.name) + '</b><span>' + esc(tr('paxN', { n: g.pax })) + '</span></div>';
      for (var k = 0; k < g.items.length; k++) {
        var b = g.items[k];
        var sl = slotById(s, b.slotId); var p2 = productById(s, (sl && sl.productId) || b.productId);
        h += '<button type="button" class="v430PickupRow" data-v430-pickupbk="' + esc(b.id) + '">' +
          '<b class="v430PTime">' + esc(b.pickupTime || '--:--') + '</b>' +
          '<span class="v430PInfo"><b>' + esc(trimStr(b.pickupHotel) + ' · ' + b.guest) + '</b><span>' + esc(tr('paxLine', { a: b.adults, c: b.children })) + (b.guide ? (' · ' + tr('guideL') + ' ' + b.guide) : '') + '</span></span>' +
          '<span class="v430PSlot">' + esc(String((sl && sl.time) || '') + ' ' + productNameL(p2, lang())) + '</span>' +
          '</button>';
      }
      h += '</div>';
    }
    h += '</div>';
    return h;
  }

  /* =====================================================================
     ③ 성인 · 아동 요금 분리 & 추가 옵션
     ===================================================================== */
  function exampleText(s) {
    var p = s.products[0]; if (!p) return '';
    var q = quoteP(p, 2, 1, [], s);
    return tr('exampleTotal', { total: money(q.total) });
  }
  function ratesHtml(s) {
    var h = '<div id="v430Rates">';
    h += '<div class="v430SecT">' + esc(tr('prodTitle')) + '</div>';
    for (var i = 0; i < s.products.length; i++) {
      var p = s.products[i]; if (!p) continue;
      h += '<div class="v430ProdCard" data-v430-prod="' + esc(p.id) + '">' +
        '<input type="text" class="v430Inp v430PName" data-v430-pname="' + esc(p.id) + '" value="' + esc(p.name || '') + '" maxlength="24" placeholder="' + esc(tr('pnamePh')) + '" aria-label="' + esc(tr('pnamePh')) + '">' +
        '<div class="v430ProdRates">' +
        '<span class="v430RateF"><label>' + esc(tr('adultRateL')) + '</label><input type="number" class="v430Inp v430Pr" data-v430-padult="' + esc(p.id) + '" value="' + esc(String(num(p.adult))) + '" min="0" step="50" inputmode="numeric" aria-label="' + esc(productNameL(p, lang()) + ' ' + tr('adultRateL')) + '"><em>' + esc(cur()) + '</em></span>' +
        '<span class="v430RateF"><label>' + esc(tr('childRateL')) + '</label><input type="number" class="v430Inp v430Pr" data-v430-pchild="' + esc(p.id) + '" value="' + esc(String(num(p.child))) + '" min="0" step="50" inputmode="numeric" aria-label="' + esc(productNameL(p, lang()) + ' ' + tr('childRateL')) + '"><em>' + esc(cur()) + '</em></span>' +
        '<em class="v430InfTag">' + esc(tr('infantFree')) + '</em>' +
        '</div></div>';
    }
    h += '<div class="v430Example" id="v430Example">' + esc(exampleText(s)) + '</div>';
    h += '<button type="button" class="v430AddSm" id="v430ProdAdd" data-v430-paddproduct="1">' + esc(tr('addProduct')) + '</button>';
    h += '<div class="v430SecT">' + esc(tr('optTitle')) + '</div>';
    for (var q = 0; q < s.options.length; q++) {
      var o = s.options[q]; if (!o) continue;
      h += '<div class="v430OptRow" data-v430-optrow="' + esc(o.id) + '">' +
        '<input type="text" class="v430Inp v430OName" data-v430-oname="' + esc(o.id) + '" value="' + esc(o.name || '') + '" maxlength="24" placeholder="' + esc(tr('optNamePh')) + '" aria-label="' + esc(tr('optNamePh')) + '">' +
        '<input type="number" class="v430Inp v430Pr" data-v430-oprice="' + esc(o.id) + '" value="' + esc(String(num(o.price))) + '" min="0" step="10" inputmode="numeric" aria-label="' + esc(tr('optPricePh')) + '">' +
        '<span class="v430PUnit">' + esc(cur()) + '</span>' +
        '<button type="button" class="v430XSm" data-v430-odel="' + esc(o.id) + '" aria-label="' + esc(tr('del')) + '">✕</button></div>';
    }
    h += '<button type="button" class="v430AddSm" id="v430OptAdd" data-v430-oadd="1">' + esc(tr('addOpt')) + '</button>';
    h += '<div class="v430SaveRow"><button type="button" id="v430RateSave" data-v430-ratesave="1">' + esc(tr('saveRates')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function refreshExample() {
    var e = el('v430Example'); if (e) e.textContent = exampleText(state());
  }
  function addProduct() {
    var s = state();
    s.products.push({ id: uid('pd'), name: tr('newProduct'), adult: 0, child: 0, meetTime: '', meetPlace: '', pickup: false });
    save(); renderOverlay(); return s.products[s.products.length - 1];
  }

  /* =====================================================================
     ④ 손님용 투어 예약 / QR 바우처 미리보기
     ===================================================================== */
  function tourUrl(sid, slotId) {
    return 'https://june-bee-ai.junseongwon544.workers.dev/tour?shop=' + encodeURIComponent(String(sid || '')) + '&slot=' + encodeURIComponent(String(slotId || ''));
  }
  function qrResolve(s) {
    var sl = slotById(s, UI.qrSlot) || s.slots[0] || null;
    if (sl) UI.qrSlot = String(sl.id);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(UI.qrDate || ''))) UI.qrDate = todayStr();
    return { slot: sl, date: UI.qrDate };
  }
  function qrQuoteText(s) {
    var r = qrResolve(s); if (!r.slot) return '';
    var rem = remainingInSlot(s, r.slot.id, r.date);
    return slotLabel(r.slot, s, lang()) + ' · ' + dateLabel(r.date) + ' · ' + (rem > 0 ? tr('remainSeats', { n: rem }) : tr('badgeFull'));
  }
  function qrHtml(s) {
    var r = qrResolve(s);
    var h = '<div id="v430Qr" class="v430QrWrap">';
    h += '<div class="v430QLab">' + esc(tr('qrTitle')) + '</div>';
    h += '<div class="v430QLab">' + esc(tr('qrSlotL')) + '</div>';
    h += '<select id="v430QrSlot" class="v430QrSel" aria-label="' + esc(tr('qrSlotL')) + '">';
    for (var i = 0; i < s.slots.length; i++) {
      var sl = s.slots[i]; if (!sl) continue;
      h += '<option value="' + esc(sl.id) + '"' + (r.slot && String(sl.id) === String(r.slot.id) ? ' selected' : '') + '>' + esc(slotLabel(sl, s, lang())) + '</option>';
    }
    h += '</select>';
    h += '<div class="v430QrRow"><div><div class="v430QLab">' + esc(tr('qrDateL')) + '</div><input type="date" id="v430QrDate" class="v430QrInp" value="' + esc(r.date) + '" aria-label="' + esc(tr('qrDateL')) + '"></div></div>';
    h += '<div class="v430Prev" id="v430QrQuote">' + esc(qrQuoteText(s)) + '</div>';
    h += '<button type="button" id="v430QrPreview" data-v430-qrprev="1">' + esc(tr('preview')) + '</button>';
    h += '<div class="v430QrBox"><small>' + esc(tr('qrLink')) + '</small><code id="v430QrUrl">' + esc(tourUrl(shopId(), r.slot ? r.slot.id : '')) + '</code><button type="button" id="v430QrCopy" data-v430-qrcopy="1">' + esc(tr('copy')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function refreshQr() {
    var s = state();
    var e1 = el('v430QrQuote'); if (e1) e1.textContent = qrQuoteText(s);
    var e2 = el('v430QrUrl'); if (e2 && UI.qrSlot) e2.textContent = tourUrl(shopId(), UI.qrSlot);
  }
  function copyQrUrl() {
    var c = el('v430QrUrl'); var txt = c ? String(c.textContent || '') : '';
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt); } } catch (e0) { }
    try {
      var ta = document.createElement('textarea'); ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
    } catch (e1) { }
    toast(tr('copied'));
  }

  function guestLangPills() {
    var names = { ko: '한국어', en: 'English', ja: '日本語', zh: '中文', th: 'ไทย', vi: 'Tiếng Việt', es: 'Español' };
    var h = '';
    for (var i = 0; i < L7.length; i++) {
      var l = L7[i];
      h += '<button type="button" class="v430GLang' + (G.lang === l ? ' on' : '') + '" data-v430-glang="' + l + '" aria-pressed="' + (G.lang === l ? 'true' : 'false') + '">' + esc(names[l]) + '</button>';
    }
    return h;
  }
  function guestResolve(s) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(G.date || ''))) G.date = todayStr();
    var sl = slotById(s, G.slotId);
    if (!sl) sl = s.slots[0] || null;
    if (sl) G.slotId = String(sl.id);
    G.adults = clampN(G.adults, 1, 30);
    G.children = clampN(G.children, 0, 30);
    return sl;
  }
  function guestQuote(s) {
    var sl = guestResolve(s);
    if (!sl) return quoteP(null, 0, 0, [], s);
    return quoteSlot(sl.id, G.adults, G.children, G.opts, s);
  }
  function renderGuest() {
    var d = ensureGuest(); if (!d) return;
    if (!G.open) { d.hidden = true; return; }
    var l = G.lang || 'ko';
    var s = state();
    var sl = guestResolve(s);
    if (!sl) { d.hidden = true; return; }
    var p = productById(s, sl.productId) || s.products[0];
    var q = guestQuote(s);
    var shop = shopObj();
    var sc = 0; try { if (el('v430GBody')) sc = el('v430GBody').scrollTop; } catch (e0) { }
    var h = '<div class="v430GCard" role="dialog" aria-modal="true" aria-label="' + esc(trl('gTitle', l)) + '">';
    h += '<div class="v430GHead"><div class="v430GShop"><b>' + esc(String(shop.name || '')) + '</b><span>' + esc(trl('gTitle', l)) + '</span></div><button type="button" id="v430GuestClose" aria-label="' + esc(trl('close', l)) + '">✕</button></div>';
    h += '<div class="v430GLangs" role="tablist" aria-label="Language">' + guestLangPills() + '</div>';
    h += '<div class="v430GBody" id="v430GBody">';
    if (G.done) {
      h += '<div class="v430GDone" id="v430GDone">' + esc(trl('gDone', l)) + '</div>';
      var lastB = bookingById(s, G.lastId);
      if (lastB) {
        h += '<div class="v430GVoucher" id="v430GVoucher">' +
          '<small>' + esc(trl('gVoucher', l)) + '</small>' +
          '<b id="v430GCode">' + esc(lastB.code) + '</b>' +
          '<div>' + esc(slotLabel(slotById(s, lastB.slotId), s, l) + ' · ' + dateLabel(lastB.date, l)) + '</div>' +
          '<div>' + esc(trl('paxLine', l, { a: lastB.adults, c: lastB.children }) + (lastB.pickupHotel ? (' · ' + trl('pickupL', l) + ' ' + lastB.pickupHotel) : '')) + '</div>' +
          '<div>' + esc(trl('total', l) + ' ' + money(lastB.total)) + '</div>' +
          '</div>';
      }
    }
    h += '<div class="v430GField"><label for="v430GDate">' + esc(trl('gDate', l)) + '</label><input type="date" id="v430GDate" value="' + esc(G.date) + '"></div>';
    h += '<div class="v430GSecT">' + esc(trl('gSlot', l)) + '</div><div class="v430GSlots" id="v430GSlots">';
    for (var i = 0; i < s.slots.length; i++) {
      var s2 = s.slots[i]; if (!s2) continue;
      var p2 = productById(s, s2.productId);
      var rem = remainingInSlot(s, s2.id, G.date);
      var full = rem <= 0;
      var on = String(s2.id) === String(G.slotId);
      h += '<button type="button" class="v430GSlot' + (on ? ' on' : '') + (full ? ' full' : '') + '" data-v430-gslot="' + esc(s2.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '"' + (full ? ' disabled' : '') + '>' +
        '<b>' + esc(String(s2.time || '')) + '</b>' +
        '<span class="v430GSlName"><strong>' + esc(productNameL(p2, l)) + '</strong><em' + (full ? ' class="full"' : '') + '>' + esc(full ? trl('badgeFull', l) : trl('remainSeats', l, { n: rem })) + '</em></span>' +
        '</button>';
    }
    h += '</div>';
    h += '<div class="v430GField" style="margin-top:10px"><label>' + esc(trl('adultsL', l)) + '</label><div class="v430GStepper"><button type="button" id="v430GAMinus" aria-label="-">−</button><b id="v430GAdults">' + esc(String(G.adults)) + '</b><button type="button" id="v430GAPlus" aria-label="+">+</button></div></div>';
    h += '<div class="v430GField"><label>' + esc(trl('childrenL', l)) + '</label><div class="v430GStepper"><button type="button" id="v430GCMinus" aria-label="-">−</button><b id="v430GChildren">' + esc(String(G.children)) + '</b><button type="button" id="v430GCPlus" aria-label="+">+</button></div></div>';
    if (p && p.pickup) {
      h += '<div class="v430GField"><label for="v430GPickup">' + esc(trl('pickupHotelL', l)) + '</label><input type="text" id="v430GPickup" maxlength="40" placeholder="' + esc(trl('gPickupPh', l)) + '" value="' + esc(G.pickup) + '" aria-label="' + esc(trl('pickupHotelL', l)) + '"></div>';
    }
    h += '<div class="v430GSecT">' + esc(trl('optionL', l)) + '</div><div class="v430GOpts">';
    for (var k = 0; k < s.options.length; k++) {
      var o = s.options[k]; var on2 = G.opts.indexOf(String(o.id)) >= 0;
      h += '<button type="button" class="v430GOpt' + (on2 ? ' on' : '') + '" data-v430-gopt="' + esc(o.id) + '" aria-pressed="' + (on2 ? 'true' : 'false') + '">' + esc(optNameL(o, l)) + (num(o.price) > 0 ? ('<small> +' + esc(comma(o.price)) + '</small>') : '') + '</button>';
    }
    h += '</div>';
    h += '<div class="v430GField" style="margin-top:10px"><input type="text" id="v430GGuest" maxlength="24" placeholder="' + esc(trl('guestName', l)) + '" value="' + esc(G.guest) + '" aria-label="' + esc(trl('guestName', l)) + '"></div>';
    h += '<div class="v430GSum" id="v430GSum">' +
      '<div class="v430GSumRow"><span>' + esc(trl('adultsL', l) + ' ' + G.adults + ' × ' + comma(q.adultRate)) + '</span><b>' + esc(money(q.adultTotal)) + '</b></div>';
    if (G.children > 0) h += '<div class="v430GSumRow"><span>' + esc(trl('childrenL', l) + ' ' + G.children + ' × ' + comma(q.childRate)) + '</span><b>' + esc(money(q.childTotal)) + '</b></div>';
    if (q.optionTotal > 0) h += '<div class="v430GSumRow"><span>' + esc(trl('optionL', l)) + '</span><b>' + esc(money(q.optionTotal)) + '</b></div>';
    h += '<div class="v430GSumRow v430GTotalRow"><span>' + esc(trl('total', l)) + '</span><b id="v430GTotal">' + esc(money(q.total)) + '</b></div></div>';
    h += '<div class="v430GFoot"><button type="button" id="v430GBook">' + esc(trl('gBook', l)) + '</button></div>';
    h += '</div></div>';
    d.innerHTML = h; d.hidden = false;
    try { if (sc && el('v430GBody')) el('v430GBody').scrollTop = sc; } catch (e1) { }
  }
  function openGuest(slotId, date) {
    var s = state();
    var sl = slotById(s, slotId) || s.slots[0]; if (!sl) return false;
    G.open = true; G.lang = lang(); G.slotId = String(sl.id);
    G.date = /^\d{4}-\d{2}-\d{2}$/.test(String(date || '')) ? String(date) : todayStr();
    G.adults = 2; G.children = 0; G.opts = []; G.pickup = ''; G.guest = ''; G.done = false; G.code = ''; G.lastId = '';
    renderGuest(); return true;
  }
  function closeGuest() { G.open = false; var d = el('v430Guest'); if (d) d.hidden = true; if (UI.open) renderOverlay(); }
  function guestToggleOpt(oid) {
    oid = String(oid || ''); var ix = G.opts.indexOf(oid);
    if (ix >= 0) G.opts.splice(ix, 1); else G.opts.push(oid);
    G.done = false; renderGuest();
  }
  function guestBook() {
    var s = state(); var sl = guestResolve(s); if (!sl) return false;
    var ad = G.adults, ch = G.children;
    if (ad + ch <= 0) { toast(trl('noSeat', G.lang)); return false; }
    if (usedInSlot(s, sl.id, G.date) + ad + ch > Math.max(1, Math.round(num(sl.cap)))) { toast(trl('noSeat', G.lang)); return false; }
    var p = productById(s, sl.productId);
    var b = newBooking(s, {
      slotId: sl.id, date: G.date, guest: trimStr(G.guest) || trl('guestDefault', G.lang),
      adults: ad, children: ch, infants: 0, options: G.opts.slice(),
      pickupHotel: (p && p.pickup) ? G.pickup : '', pickupTime: '', vehicleId: '', guide: '', memo: '',
      source: 'qr', status: 'booked'
    });
    save();
    G.done = true; G.lastId = b.id; G.code = b.code;
    renderGuest();
    if (UI.open) renderOverlay();
    return b;
  }

  /* =====================================================================
     오버레이 · 다이얼로그 렌더
     ===================================================================== */
  function renderOverlay() {
    var d = ensureOverlay(); if (!d) return;
    if (!UI.open) { d.hidden = true; return; }
    var s = state();
    var shopName = ''; try { shopName = String(shopObj().name || ''); } catch (e0) { }
    var prev = 0; try { if (el('v430Body')) prev = el('v430Body').scrollTop; } catch (e1) { }
    var tab = UI.tab; if (['board', 'pickup', 'rates', 'qr'].indexOf(tab) < 0) tab = 'board';
    var h = '<div class="v430Card" id="v430Card" role="dialog" aria-modal="true" aria-label="' + esc(tr('appTitle')) + '">';
    h += '<div class="v430Head"><b>' + esc(tr('appTitle')) + '</b><span id="v430ShopName">' + esc(shopName) + '</span><button type="button" class="v430X" id="v430Close" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    h += '<div class="v430Tabs" role="tablist">' +
      '<button type="button" class="v430Tab' + (tab === 'board' ? ' on' : '') + '" data-v430-tab="board" role="tab" aria-selected="' + (tab === 'board' ? 'true' : 'false') + '">' + esc(tr('tabBoard')) + '</button>' +
      '<button type="button" class="v430Tab' + (tab === 'pickup' ? ' on' : '') + '" data-v430-tab="pickup" role="tab" aria-selected="' + (tab === 'pickup' ? 'true' : 'false') + '">' + esc(tr('tabPickup')) + '</button>' +
      '<button type="button" class="v430Tab' + (tab === 'rates' ? ' on' : '') + '" data-v430-tab="rates" role="tab" aria-selected="' + (tab === 'rates' ? 'true' : 'false') + '">' + esc(tr('tabRates')) + '</button>' +
      '<button type="button" class="v430Tab' + (tab === 'qr' ? ' on' : '') + '" data-v430-tab="qr" role="tab" aria-selected="' + (tab === 'qr' ? 'true' : 'false') + '">' + esc(tr('tabQr')) + '</button>' +
      '</div>';
    h += '<div class="v430Body" id="v430Body">';
    if (tab === 'board') h += boardHtml(s);
    else if (tab === 'pickup') h += pickupHtml(s);
    else if (tab === 'rates') h += ratesHtml(s);
    else h += qrHtml(s);
    h += '</div>';
    if (UI.sheetSlot && tab === 'board') {
      var sl = slotById(s, UI.sheetSlot);
      if (sl) h += slotSheetHtml(s, sl, curDate()); else UI.sheetSlot = '';
    }
    h += '</div>';
    d.innerHTML = h; d.hidden = false;
    if (UI.lastTab === tab) { try { if (el('v430Body')) el('v430Body').scrollTop = prev; } catch (e2) { } }
    UI.lastTab = tab;
  }

  /* ---- 회차 추가 다이얼로그 ---- */
  function openSlotAdd() {
    var s = state();
    UI.dlg = { kind: 'slotAdd', productId: s.products[0] ? String(s.products[0].id) : '', time: '18:00', cap: 10 };
    renderDlg(); return true;
  }
  function saveSlotAdd() {
    var s = state(); var dg = UI.dlg; if (!dg || dg.kind !== 'slotAdd') return false;
    var p = productById(s, dg.productId) || s.products[0]; if (!p) return false;
    var t = normTime(dg.time) || '18:00';
    var cap = clampN(dg.cap, 1, 99);
    var sl = { id: uid('sl'), productId: String(p.id), time: t, cap: cap };
    s.slots.push(sl); save(); UI.dlg = null; renderDlg(); renderOverlay(); toast(tr('slotAdded')); return sl;
  }

  /* ---- 예약 상세/추가 다이얼로그 ---- */
  function openNewBooking() {
    var s = state();
    if (!UI.sheetSlot) return false;
    UI.dlg = { kind: 'bk', mode: 'new', bookingId: '', slotId: String(UI.sheetSlot), date: curDate(), source: 'walkin', guest: '', adults: 2, children: 0, infants: 0, pickupHotel: '', pickupTime: '', vehicleId: '', guide: '', options: [], memo: '' };
    renderDlg(); return true;
  }
  function openEditBooking(bid) {
    var s = state(); var b = bookingById(s, bid); if (!b) return false;
    UI.dlg = { kind: 'bk', mode: 'edit', bookingId: String(b.id), slotId: String(b.slotId), date: String(b.date), source: String(b.source || 'walkin'), guest: String(b.guest || ''), adults: Math.round(num(b.adults)), children: Math.round(num(b.children)), infants: Math.round(num(b.infants)), pickupHotel: String(b.pickupHotel || ''), pickupTime: String(b.pickupTime || ''), vehicleId: String(b.vehicleId || ''), guide: String(b.guide || ''), options: (b.options || []).slice(), memo: String(b.memo || ''), status: String(b.status || 'booked') };
    renderDlg(); return true;
  }
  function bkDlgQuote() {
    var s = state(); var dg = UI.dlg; if (!dg) return quoteP(null, 0, 0, [], s);
    return quoteSlot(dg.slotId, dg.adults, dg.children, dg.options, s);
  }
  function refreshBkTotal() {
    var s = state(); var dg = UI.dlg; if (!dg) return;
    var q = bkDlgQuote();
    var t = el('v430BkTotal'); if (t) t.textContent = money(q.total);
    var br = el('v430BkBreak');
    if (br) {
      var parts = [];
      parts.push(tr('adultsL') + ' ' + q.adults + ' × ' + comma(q.adultRate) + ' = ' + comma(q.adultTotal));
      if (q.children > 0) parts.push(tr('childrenL') + ' ' + q.children + ' × ' + comma(q.childRate) + ' = ' + comma(q.childTotal));
      if (q.optionTotal > 0) parts.push(tr('optionL') + ' ' + comma(q.optionTotal));
      br.textContent = parts.join(' + ');
    }
  }
  function saveBkDlg() {
    var s = state(); var dg = UI.dlg; if (!dg || dg.kind !== 'bk') return false;
    var sl = slotById(s, dg.slotId) || s.slots[0]; if (!sl) return false;
    var ad = clampN(dg.adults, 0, 99), ch = clampN(dg.children, 0, 99), inf = clampN(dg.infants, 0, 99);
    if (ad + ch <= 0) { toast(tr('noSeat')); return false; }
    var cap = Math.max(1, Math.round(num(sl.cap)));
    if (dg.mode === 'new') {
      if (usedInSlot(s, sl.id, dg.date) + ad + ch > cap) { toast(tr('noSeat')); return false; }
      var b = newBooking(s, {
        slotId: sl.id, date: dg.date, guest: dg.guest, adults: ad, children: ch, infants: inf,
        options: dg.options.slice(), pickupHotel: dg.pickupHotel, pickupTime: dg.pickupTime, vehicleId: dg.vehicleId, guide: dg.guide, memo: dg.memo,
        source: dg.source === 'phone' ? 'phone' : 'walkin', status: 'booked'
      });
      save(); UI.dlg = null; renderDlg(); renderOverlay(); toast(tr('bkAdded')); return b;
    }
    var bk = bookingById(s, dg.bookingId); if (!bk) return false;
    if (bk.status !== 'cancelled') {
      if (usedExclBooking(s, bk.slotId, bk.date, bk.id) + ad + ch > cap) { toast(tr('noSeat')); return false; }
    }
    bk.guest = trimStr(dg.guest || '').slice(0, 24) || tr('guestDefault');
    bk.adults = ad; bk.children = ch; bk.infants = inf;
    bk.options = dg.options.slice();
    bk.pickupHotel = trimStr(dg.pickupHotel || '').slice(0, 40);
    bk.pickupTime = normTime(dg.pickupTime || '');
    bk.vehicleId = String(dg.vehicleId || '');
    bk.guide = trimStr(dg.guide || '').slice(0, 20);
    bk.memo = String(dg.memo || '').slice(0, 80);
    recalcBooking(s, bk);
    save(); UI.dlg = null; renderDlg(); renderOverlay(); toast(tr('bkSaved')); return bk;
  }
  function cancelBookingDlg() {
    var s = state(); var dg = UI.dlg; if (!dg || dg.kind !== 'bk' || dg.mode !== 'edit') return false;
    var bk = bookingById(s, dg.bookingId); if (!bk) return false;
    bk.status = 'cancelled'; bk.updatedAt = Date.now(); save();
    UI.dlg = null; renderDlg(); renderOverlay(); toast(tr('bkCancelled')); return true;
  }

  function renderDlg() {
    var d = ensureDlg(); if (!d) return;
    var s = state(); var h = '';
    var dg = UI.dlg;
    if (dg && dg.kind === 'slotAdd') {
      h = '<div class="v430DlgCard" id="v430SlDlg" role="dialog" aria-modal="true" aria-label="' + esc(tr('slotAddTitle')) + '">' +
        '<b>' + esc(tr('slotAddTitle')) + '</b>' +
        '<div class="v430DlgRow"><label for="v430SlProduct">' + esc(tr('slotProductL')) + '</label><select id="v430SlProduct" aria-label="' + esc(tr('slotProductL')) + '">';
      for (var i = 0; i < s.products.length; i++) {
        var p = s.products[i]; if (!p) continue;
        h += '<option value="' + esc(p.id) + '"' + (String(p.id) === String(dg.productId) ? ' selected' : '') + '>' + esc(productNameL(p, lang())) + '</option>';
      }
      h += '</select></div>' +
        '<div class="v430DlgRow"><label for="v430SlTime">' + esc(tr('slotTimeL')) + '</label><input type="time" id="v430SlTime" value="' + esc(dg.time || '18:00') + '" aria-label="' + esc(tr('slotTimeL')) + '"></div>' +
        '<div class="v430DlgRow"><label for="v430SlCap">' + esc(tr('slotCapL')) + '</label><input type="number" id="v430SlCap" min="1" max="99" inputmode="numeric" value="' + esc(String(dg.cap || 10)) + '" aria-label="' + esc(tr('slotCapL')) + '"></div>' +
        '<div class="v430DlgActs"><button type="button" id="v430SlCancel">' + esc(tr('cancel')) + '</button><button type="button" class="pri" id="v430SlSave">' + esc(tr('add')) + '</button></div></div>';
    } else if (dg && dg.kind === 'bk') {
      var sl2 = slotById(s, dg.slotId) || s.slots[0];
      var p2 = productById(s, (sl2 && sl2.productId) || '');
      var q = bkDlgQuote();
      var title = dg.mode === 'new' ? (tr('newBkTitle') + ' · ' + (sl2 ? String(sl2.time || '') : '') + ' ' + productNameL(p2, lang()) + ' · ' + dateLabel(dg.date))
        : (tr('bkDetail') + ' · ' + (trimStr(dg.guest) || tr('guestDefault')));
      h = '<div class="v430DlgCard" id="v430BkDlg" role="dialog" aria-modal="true" aria-label="' + esc(title) + '">' +
        '<b>' + esc(title) + '</b>';
      if (dg.mode === 'new') {
        h += '<div class="v430SrcRow"><button type="button" class="v430Mode' + (dg.source === 'walkin' ? ' on' : '') + '" data-v430-bksrc="walkin">' + esc(tr('srcWalkin')) + '</button><button type="button" class="v430Mode' + (dg.source === 'phone' ? ' on' : '') + '" data-v430-bksrc="phone">' + esc(tr('srcPhone')) + '</button></div>';
      }
      h += '<div class="v430DlgRow"><label for="v430BkGuest">' + esc(tr('guestName')) + '</label><input type="text" id="v430BkGuest" maxlength="24" value="' + esc(dg.guest) + '" placeholder="' + esc(tr('guestName')) + '" aria-label="' + esc(tr('guestName')) + '"></div>';
      h += '<div class="v430Dlg3">' +
        '<div><label for="v430BkAdults">' + esc(tr('adultsL')) + '</label><input type="number" id="v430BkAdults" min="0" max="99" inputmode="numeric" value="' + esc(String(dg.adults)) + '" aria-label="' + esc(tr('adultsL')) + '"></div>' +
        '<div><label for="v430BkChildren">' + esc(tr('childrenL')) + '</label><input type="number" id="v430BkChildren" min="0" max="99" inputmode="numeric" value="' + esc(String(dg.children)) + '" aria-label="' + esc(tr('childrenL')) + '"></div>' +
        '<div><label for="v430BkInfants">' + esc(tr('infantsL') + ' ' + tr('freeL')) + '</label><input type="number" id="v430BkInfants" min="0" max="99" inputmode="numeric" value="' + esc(String(dg.infants)) + '" aria-label="' + esc(tr('infantsL')) + '"></div>' +
        '</div>';
      h += '<div class="v430Opts">';
      for (var oi = 0; oi < s.options.length; oi++) {
        var op = s.options[oi]; var on = dg.options.indexOf(String(op.id)) >= 0;
        h += '<button type="button" class="v430OptChip' + (on ? ' on' : '') + '" data-v430-bkopt="' + esc(op.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(optNameL(op, lang())) + (num(op.price) > 0 ? (' +' + esc(comma(op.price))) : '') + '</button>';
      }
      h += '</div>';
      h += '<div class="v430DlgRow"><label for="v430BkPickupHotel">' + esc(tr('pickupHotelL')) + '</label><input type="text" id="v430BkPickupHotel" maxlength="40" value="' + esc(dg.pickupHotel) + '" placeholder="' + esc(tr('gPickupPh')) + '" aria-label="' + esc(tr('pickupHotelL')) + '"></div>';
      h += '<div class="v430DlgRow"><label for="v430BkPickupTime">' + esc(tr('pickupTimeL')) + '</label><input type="time" id="v430BkPickupTime" value="' + esc(dg.pickupTime || '') + '" aria-label="' + esc(tr('pickupTimeL')) + '"></div>';
      h += '<div class="v430DlgRow"><label for="v430BkVehicle">' + esc(tr('vehicleL')) + '</label><select id="v430BkVehicle" aria-label="' + esc(tr('vehicleL')) + '"><option value=""' + (!dg.vehicleId ? ' selected' : '') + '>' + esc(tr('vehicleNone')) + '</option>';
      for (var vi = 0; vi < s.vehicles.length; vi++) {
        var vh = s.vehicles[vi]; if (!vh) continue;
        h += '<option value="' + esc(vh.id) + '"' + (String(vh.id) === String(dg.vehicleId) ? ' selected' : '') + '>' + esc(vehNameL(vh, lang())) + '</option>';
      }
      h += '</select></div>';
      h += '<div class="v430DlgRow"><label for="v430BkGuide">' + esc(tr('guideL')) + '</label><input type="text" id="v430BkGuide" maxlength="20" value="' + esc(dg.guide) + '" placeholder="' + esc(tr('guideL')) + '" aria-label="' + esc(tr('guideL')) + '"></div>';
      h += '<div class="v430DlgRow"><label for="v430BkMemo">' + esc(tr('memo')) + '</label><input type="text" id="v430BkMemo" maxlength="80" value="' + esc(dg.memo) + '" placeholder="' + esc(tr('memo')) + '" aria-label="' + esc(tr('memo')) + '"></div>';
      h += '<div class="v430BkBreak" id="v430BkBreak"></div>' +
        '<div class="v430BkTotalRow"><span>' + esc(tr('total')) + '</span><b id="v430BkTotal">' + esc(money(q.total)) + '</b></div>' +
        '<div class="v430DlgActs">' +
        (dg.mode === 'edit' && dg.status !== 'cancelled' ? '<button type="button" class="danger" id="v430BkCancelBk" data-v430-bkcancelbk="1">' + esc(tr('cancelBk')) + '</button>' : '') +
        '<button type="button" id="v430BkCancel">' + esc(tr('cancel')) + '</button>' +
        '<button type="button" class="pri" id="v430BkSave">' + esc(tr('saveBk')) + '</button></div></div>';
    }
    if (!h) { d.hidden = true; d.innerHTML = ''; return; }
    d.innerHTML = h; d.hidden = false;
    if (dg && dg.kind === 'bk') refreshBkTotal();
  }

  /* =====================================================================
     열기/닫기/탭
     ===================================================================== */
  function openOverlay(tab) {
    if (!isTour()) return false;
    UI.open = true;
    if (tab && ['board', 'pickup', 'rates', 'qr'].indexOf(tab) >= 0) UI.tab = tab;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(UI.date || ''))) UI.date = todayStr();
    try { ensureOverlay(); } catch (e0) { }
    renderOverlay(); return true;
  }
  function closeOverlay() {
    UI.open = false; UI.sheetSlot = ''; UI.dlg = null;
    var d = el('v430Hotel'); if (d) d.hidden = true;
    renderDlg();
  }
  function setTab(tab) {
    if (['board', 'pickup', 'rates', 'qr'].indexOf(tab) < 0) return false;
    UI.tab = tab; UI.sheetSlot = ''; UI.dlg = null;
    renderDlg(); renderOverlay(); return true;
  }

  /* =====================================================================
     간편 POS 헤더 런처
     ===================================================================== */
  function enhancePos() {
    var pos = el('v417Pos'); if (!pos) return;
    if (!isTour()) {
      var ob = el('v430PosOpen'); if (ob && ob.parentNode) ob.parentNode.removeChild(ob);
      return;
    }
    var head = qs('.v417PosHead', pos);
    if (head && !el('v430PosOpen')) {
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v430PosOpen'; b.className = 'v430PosOpen';
      b.textContent = tr('posBtn'); b.setAttribute('aria-label', tr('appTitle'));
      var close = el('v417PosClose');
      if (close && close.parentNode === head) head.insertBefore(b, close); else head.appendChild(b);
    } else if (el('v430PosOpen')) {
      var ob2 = el('v430PosOpen'); if (ob2.textContent !== tr('posBtn')) ob2.textContent = tr('posBtn');
    }
  }

  /* =====================================================================
     이벤트 — window 캡처 (v417 document 캡처보다 먼저)
     ===================================================================== */
  function stopEv(ev) { try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e) { } }

  function onWinClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;

      /* ---- 손님 화면 ---- */
      if (tg.closest('#v430Guest')) {
        if (tg.closest('#v430GuestClose')) { stopEv(ev); closeGuest(); return; }
        var lp = tg.closest('[data-v430-glang]');
        if (lp) { stopEv(ev); G.lang = String(lp.getAttribute('data-v430-glang') || 'ko'); renderGuest(); return; }
        var gs = tg.closest('[data-v430-gslot]');
        if (gs) {
          stopEv(ev);
          var slid = String(gs.getAttribute('data-v430-gslot') || '');
          var sgs = state();
          if (remainingInSlot(sgs, slid, G.date) > 0) { G.slotId = slid; G.done = false; renderGuest(); }
          return;
        }
        if (tg.closest('#v430GAMinus')) { stopEv(ev); G.adults = clampN(G.adults - 1, 1, 30); G.done = false; renderGuest(); return; }
        if (tg.closest('#v430GAPlus')) { stopEv(ev); G.adults = clampN(G.adults + 1, 1, 30); G.done = false; renderGuest(); return; }
        if (tg.closest('#v430GCMinus')) { stopEv(ev); G.children = clampN(G.children - 1, 0, 30); G.done = false; renderGuest(); return; }
        if (tg.closest('#v430GCPlus')) { stopEv(ev); G.children = clampN(G.children + 1, 0, 30); G.done = false; renderGuest(); return; }
        var go = tg.closest('[data-v430-gopt]');
        if (go) { stopEv(ev); guestToggleOpt(go.getAttribute('data-v430-gopt')); return; }
        if (tg.closest('#v430GBook')) { stopEv(ev); guestBook(); return; }
        stopEv(ev); return;
      }

      /* ---- 다이얼로그 ---- */
      if (tg.closest('#v430Dlg')) {
        if (tg.id === 'v430Dlg') { stopEv(ev); UI.dlg = null; renderDlg(); return; }
        var dg = UI.dlg;
        if (tg.closest('#v430SlCancel')) { stopEv(ev); UI.dlg = null; renderDlg(); return; }
        if (tg.closest('#v430SlSave')) { stopEv(ev); saveSlotAdd(); return; }
        if (tg.closest('#v430BkCancel')) { stopEv(ev); UI.dlg = null; renderDlg(); return; }
        if (tg.closest('#v430BkSave')) { stopEv(ev); saveBkDlg(); return; }
        if (tg.closest('#v430BkCancelBk')) { stopEv(ev); cancelBookingDlg(); return; }
        var bs = tg.closest('[data-v430-bksrc]');
        if (bs) { stopEv(ev); if (dg && dg.kind === 'bk') { dg.source = String(bs.getAttribute('data-v430-bksrc') || 'walkin'); renderDlg(); } return; }
        var bo = tg.closest('[data-v430-bkopt]');
        if (bo) {
          stopEv(ev);
          if (dg && dg.kind === 'bk') {
            var oid = String(bo.getAttribute('data-v430-bkopt') || ''); var ix = dg.options.indexOf(oid);
            if (ix >= 0) dg.options.splice(ix, 1); else dg.options.push(oid);
            renderDlg();
          }
          return;
        }
        stopEv(ev); return;
      }

      /* ---- 투어 오버레이 ---- */
      if (tg.closest('#v430Hotel')) {
        if (tg.closest('#v430Close')) { stopEv(ev); closeOverlay(); return; }
        /* v439 공통 내비게이션·저장 바 */
        var ovb9 = tg.closest('[data-v439-ovback]'); if (ovb9) { stopEv(ev); try { window.jb439.overlay.act('back', 'tour'); } catch (e439a) { } return; }
        var ovc9 = tg.closest('[data-v439-ovclose]'); if (ovc9) { stopEv(ev); try { window.jb439.overlay.act('close', 'tour'); } catch (e439b) { } return; }
        var ovs9 = tg.closest('[data-v439-ovsave]'); if (ovs9) { stopEv(ev); try { window.jb439.overlay.act('save', 'tour'); } catch (e439c) { } return; }
        var tb = tg.closest('[data-v430-tab]');
        if (tb) { stopEv(ev); setTab(String(tb.getAttribute('data-v430-tab') || 'board')); return; }
        var dn = tg.closest('[data-v430-date]');
        if (dn) { stopEv(ev); navDate(String(dn.getAttribute('data-v430-date') || '')); return; }
        if (tg.closest('#v430SlotClose')) { stopEv(ev); UI.sheetSlot = ''; renderOverlay(); return; }
        if (tg.closest('#v430SlotSheetOv') && !tg.closest('#v430SlotSheet')) { stopEv(ev); UI.sheetSlot = ''; renderOverlay(); return; }
        var ck = tg.closest('[data-v430-check]');
        if (ck) { stopEv(ev); toggleCheck(String(ck.getAttribute('data-v430-check') || '')); return; }
        if (tg.closest('[data-v430-depart]')) { stopEv(ev); departSlot(UI.sheetSlot, curDate()); return; }
        if (tg.closest('[data-v430-end]')) { stopEv(ev); endSlot(UI.sheetSlot, curDate()); return; }
        if (tg.closest('[data-v430-addbk]')) { stopEv(ev); openNewBooking(); return; }
        if (tg.closest('[data-v430-extpos]')) { stopEv(ev); extraToPos(); return; }
        if (tg.closest('[data-v430-slotadd]')) { stopEv(ev); openSlotAdd(); return; }
        var tile = tg.closest('[data-v430-slot]');
        if (tile) { stopEv(ev); UI.sheetSlot = String(tile.getAttribute('data-v430-slot') || ''); renderOverlay(); return; }
        var bkRow = tg.closest('[data-v430-bk]');
        if (bkRow) { stopEv(ev); openEditBooking(String(bkRow.getAttribute('data-v430-bk') || '')); return; }
        var pbk = tg.closest('[data-v430-pickupbk]');
        if (pbk) { stopEv(ev); openEditBooking(String(pbk.getAttribute('data-v430-pickupbk') || '')); return; }
        var mp = tg.closest('[data-v430-mpickup]');
        if (mp) {
          stopEv(ev);
          var sm = state(); var pd = productById(sm, String(mp.getAttribute('data-v430-mpickup') || ''));
          if (pd) { pd.pickup = !pd.pickup; save(); renderOverlay(); }
          return;
        }
        if (tg.closest('[data-v430-paddproduct]')) { stopEv(ev); addProduct(); return; }
        var od = tg.closest('[data-v430-odel]');
        if (od) {
          stopEv(ev);
          var so = state(); var oid2 = String(od.getAttribute('data-v430-odel') || ''); var no = [];
          for (var a = 0; a < so.options.length; a++) if (so.options[a] && String(so.options[a].id) !== oid2) no.push(so.options[a]);
          so.options = no;
          for (var c = 0; c < so.bookings.length; c++) {
            var bk2 = so.bookings[c]; if (!bk2 || !bk2.options) continue;
            var ko = []; for (var d = 0; d < bk2.options.length; d++) if (String(bk2.options[d]) !== oid2) ko.push(bk2.options[d]);
            bk2.options = ko; recalcBooking(so, bk2);
          }
          save(); renderOverlay(); return;
        }
        if (tg.closest('[data-v430-oadd]')) {
          stopEv(ev); var sad = state(); sad.options.push({ id: uid('op'), name: tr('newOption'), price: 0 }); save(); renderOverlay(); return;
        }
        if (tg.closest('[data-v430-ratesave]')) { stopEv(ev); save(); refreshExample(); toast(tr('saved')); return; }
        if (tg.closest('#v430QrPreview')) {
          stopEv(ev); var sq = state(); var qr = qrResolve(sq);
          if (qr.slot) openGuest(qr.slot.id, qr.date);
          return;
        }
        if (tg.closest('#v430QrCopy')) { stopEv(ev); copyQrUrl(); return; }
        stopEv(ev); return;
      }

      /* ---- POS 헤더 런처 ---- */
      if (tg.closest('#v430PosOpen')) { stopEv(ev); openOverlay('board'); return; }
    } catch (e) { }
  }

  function onWinInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var id = String(tg.id || '');

      /* 손님 화면 — 재렌더 없이 상태만 */
      if (id === 'v430GGuest') { G.guest = String(tg.value || '').slice(0, 24); return; }
      if (id === 'v430GPickup') { G.pickup = String(tg.value || '').slice(0, 40); return; }

      /* 회차 추가 다이얼로그 */
      if (UI.dlg && UI.dlg.kind === 'slotAdd') {
        if (id === 'v430SlProduct') { UI.dlg.productId = String(tg.value || ''); return; }
        if (id === 'v430SlTime') { UI.dlg.time = String(tg.value || ''); return; }
        if (id === 'v430SlCap') { UI.dlg.cap = Math.round(num(tg.value)); return; }
      }

      /* 예약 다이얼로그 */
      if (UI.dlg && UI.dlg.kind === 'bk') {
        if (id === 'v430BkGuest') { UI.dlg.guest = String(tg.value || '').slice(0, 24); return; }
        if (id === 'v430BkAdults') { UI.dlg.adults = Math.max(0, Math.min(99, Math.round(num(tg.value)))); refreshBkTotal(); return; }
        if (id === 'v430BkChildren') { UI.dlg.children = Math.max(0, Math.min(99, Math.round(num(tg.value)))); refreshBkTotal(); return; }
        if (id === 'v430BkInfants') { UI.dlg.infants = Math.max(0, Math.min(99, Math.round(num(tg.value)))); return; }
        if (id === 'v430BkPickupHotel') { UI.dlg.pickupHotel = String(tg.value || '').slice(0, 40); return; }
        if (id === 'v430BkPickupTime') { UI.dlg.pickupTime = String(tg.value || ''); return; }
        if (id === 'v430BkGuide') { UI.dlg.guide = String(tg.value || '').slice(0, 20); return; }
        if (id === 'v430BkMemo') { UI.dlg.memo = String(tg.value || '').slice(0, 80); return; }
      }

      /* 픽업 탭 — 상품별 집합 안내 */
      var s = state();
      var m1 = tg.getAttribute('data-v430-mtime');
      if (m1) { var p1 = productById(s, m1); if (p1) { p1.meetTime = normTime(tg.value || ''); save(); } return; }
      var m2 = tg.getAttribute('data-v430-mplace');
      if (m2) { var p2 = productById(s, m2); if (p2) { p2.meetPlace = String(tg.value || '').slice(0, 40); save(); } return; }

      /* 요금 · 옵션 */
      var a1 = tg.getAttribute('data-v430-pname');
      if (a1) { var p3 = productById(s, a1); if (p3) { p3.name = String(tg.value || '').slice(0, 24); save(); refreshExample(); } return; }
      var a2 = tg.getAttribute('data-v430-padult');
      if (a2) { var p4 = productById(s, a2); if (p4) { p4.adult = Math.max(0, Math.round(num(tg.value))); save(); refreshExample(); } return; }
      var a3 = tg.getAttribute('data-v430-pchild');
      if (a3) { var p5 = productById(s, a3); if (p5) { p5.child = Math.max(0, Math.round(num(tg.value))); save(); refreshExample(); } return; }
      var a4 = tg.getAttribute('data-v430-oname');
      if (a4) { var o1 = optionById(s, a4); if (o1) { o1.name = String(tg.value || '').slice(0, 24); save(); } return; }
      var a5 = tg.getAttribute('data-v430-oprice');
      if (a5) { var o2 = optionById(s, a5); if (o2) { o2.price = Math.max(0, Math.round(num(tg.value))); save(); } return; }
    } catch (e) { }
  }
  function onWinChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var id = String(tg.id || '');
      if (id === 'v430SlProduct') { if (UI.dlg && UI.dlg.kind === 'slotAdd') UI.dlg.productId = String(tg.value || ''); return; }
      if (id === 'v430BkVehicle') { if (UI.dlg && UI.dlg.kind === 'bk') UI.dlg.vehicleId = String(tg.value || ''); return; }
      if (id === 'v430QrSlot') { var s1 = state(); if (slotById(s1, String(tg.value || ''))) UI.qrSlot = String(tg.value); refreshQr(); return; }
      if (id === 'v430QrDate') { if (/^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) UI.qrDate = String(tg.value); refreshQr(); return; }
      if (id === 'v430GDate') { if (/^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) G.date = String(tg.value); G.done = false; renderGuest(); return; }
    } catch (e) { }
  }

  /* =====================================================================
     주기 동기화
     ===================================================================== */
  function tick() {
    try {
      if (!isTour() && (UI.open || G.open)) { closeGuest(); closeOverlay(); }
      enhancePos();
      var sid = shopId();
      if (sid !== LAST_SID) { LAST_SID = sid; UI.sheetSlot = ''; UI.dlg = null; UI.qrSlot = ''; UI.qrDate = ''; }
    } catch (e) { }
  }

  /* =====================================================================
     API
     ===================================================================== */
  window.jb430Tour = {
    version: VERSION, L7: L7.slice(), T: T, LS: LS,
    lang: lang, t: function (k, vars) { return tr(k, vars); },
    isTour: isTour, isTourFor: function (sid) { return isTourCat(rawCategory(sid)); },
    setForce: function (on) { FORCE_ON = !!on; try { enhancePos(); } catch (e) { } return FORCE_ON; },
    forceOn: function () { return FORCE_ON; },
    shopId: shopId, cat: rawCategory, theme: themeColor, cur: cur,
    state: state, save: save, reset: resetState, storeKey: LS,
    open: openOverlay, close: closeOverlay, isOpen: function () { return !!UI.open; }, setTab: setTab, tab: function () { return UI.tab; },
    render: renderOverlay,
    products: {
      all: function () { return state().products.slice(); }, add: addProduct, byId: function (id) { return productById(state(), id); },
      label: function (p) { return productNameL(p, lang()); }
    },
    slots: {
      all: function () { return state().slots.slice(); }, byId: function (id) { return slotById(state(), id); },
      add: function (o) { var s = state(); var sl = { id: uid('sl'), productId: String((o && o.productId) || (s.products[0] ? s.products[0].id : '')), time: normTime(o && o.time) || '18:00', cap: clampN(o && o.cap, 1, 99) }; s.slots.push(sl); save(); renderOverlay(); return sl; },
      open: function (id) { UI.sheetSlot = String(id || ''); renderOverlay(); return UI.sheetSlot; },
      sheet: function () { return UI.sheetSlot; },
      used: function (id, date) { return usedInSlot(state(), id, date || curDate()); },
      remaining: function (id, date) { return remainingInSlot(state(), id, date || curDate()); },
      cap: function (id) { return capOf(state(), id); },
      badge: function (id, date) { var s = state(); var cap = capOf(s, id); return badgeOf(usedInSlot(s, id, date || todayStr()), cap); },
      state: function (id, date) { return getSlotState(state(), id, date || curDate()); },
      depart: departSlot, end: endSlot
    },
    pricing: {
      quoteSlot: function (slotId, adults, children, optIds) { return quoteSlot(slotId, adults, children, optIds || [], state()); },
      quoteProduct: function (productId, adults, children, optIds) { return quoteP(productById(state(), productId) || state().products[0], adults, children, optIds || [], state()); },
      options: function () { return state().options.slice(); }
    },
    bookings: {
      all: function () { return state().bookings.slice(); }, byId: function (id) { return bookingById(state(), id); },
      forSlot: function (slotId, date) { return bookingsFor(state(), slotId, date || curDate()); },
      add: function (o) { var s = state(); var b = newBooking(s, o || {}); save(); renderOverlay(); return b; },
      edit: openEditBooking, toggleCheck: toggleCheck, cancel: cancelBookingDlg,
      saveDlg: saveBkDlg
    },
    pickups: {
      groups: function (date) { return pickupGroups(state(), date || curDate()); },
      forDate: function (date) { return pickupsForDate(state(), date || curDate()); },
      directCount: function (date) { return directCountForDate(state(), date || curDate()); }
    },
    dlg: function () { return UI.dlg; },
    guest: {
      open: openGuest, close: closeGuest, isOpen: function () { return !!G.open; }, lang: function () { return G.lang; },
      setLang: function (l) { if (L7.indexOf(l) >= 0) { G.lang = l; renderGuest(); } return G.lang; },
      toggleOpt: guestToggleOpt, book: guestBook,
      quote: function () { return guestQuote(state()); }
    },
    qr: { url: function (sid, slid) { return tourUrl(sid || shopId(), slid || ''); }, copy: copyQrUrl },
    pos: { open: openOverlay, enhance: enhancePos, extraToPos: extraToPos },
    ui: UI, g: G,
    tick: tick, _themeInk: themeInk,
    today: todayStr, addDays: addDaysStr, md: mdStr
  };

  function init() {
    try { injectCss(); } catch (e0) { }
    try { window.addEventListener('click', onWinClick, true); } catch (e1) { }
    try { window.addEventListener('input', onWinInput, true); } catch (e2) { }
    try { window.addEventListener('change', onWinChange, true); } catch (e3) { }
    try { wrapRenderPos(); } catch (e10) { }
    try { tick(); } catch (e11) { }
    try { setInterval(tick, 650); } catch (e12) { }
    try { setTimeout(tick, 300); } catch (e13) { }
    try { setTimeout(tick, 1200); } catch (e14) { }
  }
  function wrapRenderPos() {
    try {
      var u = U417(); if (!u || typeof u.renderPos !== 'function' || u.renderPos.__v430w) return;
      var o = u.renderPos;
      var w = function () { var r = o.apply(this, arguments); try { enhancePos(); } catch (e0) { } return r; };
      w.__v430w = true; u.renderPos = w;
    } catch (e) { }
  }

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
