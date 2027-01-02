/* =====================================================================
   v429 June bee — 4대 카테고리 오너 플랫폼 3: 호텔·숙박(hotel) 전용 UX
   ---------------------------------------------------------------------
   · ① 객실 현황 보드 (호실 · 타입 · 상태 4종)
        · 타입 필터(전체 · 스탠다드 · 디럭스 · 스위트 · + 객실 타입 추가) · 호실 타일 · [+ 객실 추가]
        · 롱프레스(터치 520ms / 우클릭) → 호실명 · 타입 · 정원 변경 및 삭제 확인
        · 상태 4종: 빈 방(화이트) · 투숙 중(테마색) · 체크아웃/청소 대기(앰버) · 점검 중(그레이)
        · 호실 탭 → 정보 시트: 투숙객명 · 연박 일정 · 추가 옵션 · 메모 · 체크인/체크아웃/청소 완료 ·
          간편 POS로 추가 요금 결제 연결
   · ② 날짜별 체크인~아웃 달력 · 잔여 객실 매트릭스
        · 주간(월~일 7일) 그리드: 세로 = 객실 타입/호실, 가로 = 날짜(7일) · < 이전주 / 오늘 / 다음주 >
        · 연박 바(투숙객 · 박수) · 일별 잔여 객실 수 자동 집계 · 빈 칸 탭 → 워크인/전화 예약 등록
   · ③ 성수기 · 주말 요금 규칙 & 숙박 추가 옵션
        · 객실 타입 기본 1박 요금 · 주말(금·토) 할증 % 또는 고정가 · 성수기 기간 지정 요금 규칙
        · 추가 옵션(조식·얼리 체크인·레이트 체크아웃·공항 픽업·+ 옵션 추가) · 저장 localStorage jb429_hotel_v1
        · 합계 = 박수 × 요금(성수기 > 주말 > 평일 순 적용) + 옵션(1회)
   · ④ 손님용 체크인 안내 / QR 예약 요약 미리보기
        · 7개 국어 즉시 전환 · 객실 타입/날짜/박수/옵션 선택 → 실시간 총액(주말·성수기 자동 반영)
        · 예약 접수 → 달력 · 객실 보드에 즉시 반영
   · 동작 범위: 현재 오너 지점 업종이 호텔·숙박(hotel)일 때만. 그 외 업종 0 · setForce(bool) 테스트 스위치
   · ES5 · index.html 무증가 — v347-gems.js v429-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb429Hotel) return;
  var VERSION = 429;
  var L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS = 'jb429_hotel_v1';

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
  function uid(p) { return String(p || 'id') + '_' + Date.now().toString(36) + Math.floor(Math.random() * 900 + 100); }
  function toInt(v, d) { var n = Math.round(num(v)); return n || 0; }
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
    appTitle: { ko: '호텔·숙박 운영', en: 'Hotel', ja: 'ホテル運営', zh: '酒店住宿运营', th: 'ระบบโรงแรม', vi: 'Vận hành khách sạn', es: 'Gestión de hotel', ru:'Отель' },
    posBtn: { ko: '호텔', en: 'Hotel', ja: 'ホテル', zh: '酒店', th: 'โรงแรม', vi: 'Khách sạn', es: 'Hotel', ru:'Отель' },
    tabRooms: { ko: '객실 보드', en: 'Rooms', ja: '客室ボード', zh: '客房看板', th: 'บอร์ดห้อง', vi: 'Bảng phòng', es: 'Habitaciones', ru:'Номера' },
    tabCal: { ko: '3. 객실·요금 달력', en: '3. Room & rate calendar', ja: '3. 客室・料金カレンダー', zh: '3. 客房·房价日历', th: '3. ปฏิทินห้อง·ราคา', vi: '3. Lịch phòng·giá', es: '3. Calendario habitaciones·tarifas', ru:'3. Календарь номеров и тарифов' },
    tabRates: { ko: '요금·옵션', en: 'Rates', ja: '料金・オプション', zh: '房价·选项', th: 'ราคา·ตัวเลือก', vi: 'Giá·Tùy chọn', es: 'Tarifas·Opciones', ru:'Цены' },
    tabQr: { ko: '손님 QR', en: 'Guest QR', ja: 'お客様QR', zh: '客人QR', th: 'QR ลูกค้า', vi: 'QR khách', es: 'QR cliente', ru:'Гость QR' },
    filterAll: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todos', ru:'Все' },
    addType: { ko: '+ 객실 타입 추가', en: '+ Room type', ja: '+ 客室タイプ追加', zh: '+ 添加房型', th: '+ เพิ่มประเภทห้อง', vi: '+ Thêm loại phòng', es: '+ Añadir tipo', ru:'+ Тип номера' },
    typePh: { ko: '타입 이름', en: 'Type name', ja: 'タイプ名', zh: '房型名称', th: 'ชื่อประเภทห้อง', vi: 'Tên loại phòng', es: 'Nombre del tipo', ru:'Введите имя' },
    add: { ko: '추가', en: 'Add', ja: '追加', zh: '添加', th: 'เพิ่ม', vi: 'Thêm', es: 'Añadir', ru:'Добавлять' },
    addRoom: { ko: '+ 객실 추가', en: '+ Room', ja: '+ 客室追加', zh: '+ 添加客房', th: '+ เพิ่มห้อง', vi: '+ Thêm phòng', es: '+ Añadir habitación', ru:'+ Комната' },
    roomUnit: { ko: '{n}호', en: 'Room {n}', ja: '{n}号室', zh: '{n}号房', th: 'ห้อง {n}', vi: 'Phòng {n}', es: 'Hab. {n}', ru:'Комната {n}' },
    capN: { ko: '{n}인', en: '{n} guests', ja: '{n}名', zh: '{n}人', th: '{n} ท่าน', vi: '{n} khách', es: '{n} pers.', ru:'{n} гостей' },
    stVacant: { ko: '빈 방', en: 'Vacant', ja: '空室', zh: '空房', th: 'ว่าง', vi: 'Phòng trống', es: 'Libre', ru:'Вакантный' },
    stOccupied: { ko: '투숙 중', en: 'Occupied', ja: '宿泊中', zh: '入住中', th: 'มีผู้เข้าพัก', vi: 'Đang ở', es: 'Ocupada', ru:'Оккупированный' },
    stDirty: { ko: '체크아웃/청소 대기', en: 'Checkout · To clean', ja: 'チェックアウト・清掃待ち', zh: '退房·待打扫', th: 'เช็กเอาต์·รอทำความสะอาด', vi: 'Trả phòng·Chờ dọn', es: 'Salida·Por limpiar', ru:'Оформить заказ · Почистить' },
    stMaint: { ko: '점검 중', en: 'Maintenance', ja: '点検中', zh: '检修中', th: 'ปิดปรับปรุง', vi: 'Bảo trì', es: 'Mantenimiento', ru:'Обслуживание' },
    roomInfo: { ko: '객실 정보', en: 'Room info', ja: '客室情報', zh: '客房信息', th: 'ข้อมูลห้องพัก', vi: 'Thông tin phòng', es: 'Info de habitación', ru:'Информация о номере' },
    rename: { ko: '이름 변경', en: 'Rename', ja: '名前変更', zh: '重命名', th: 'เปลี่ยนชื่อ', vi: 'Đổi tên', es: 'Cambiar nombre', ru:'Переименовать' },
    setType: { ko: '타입 변경', en: 'Change type', ja: 'タイプ変更', zh: '更换房型', th: 'เปลี่ยนประเภท', vi: 'Đổi loại', es: 'Cambiar tipo', ru:'Тип изменения' },
    setCap: { ko: '정원 변경', en: 'Set guests', ja: '定員変更', zh: '设置人数', th: 'ตั้งจำนวนคน', vi: 'Đặt số khách', es: 'Fijar huéspedes', ru:'Установить гостей' },
    del: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    guestName: { ko: '투숙객명', en: 'Guest name', ja: '宿泊者名', zh: '入住人姓名', th: 'ชื่อผู้เข้าพัก', vi: 'Tên khách', es: 'Nombre del huésped', ru:'Имя гостя' },
    guestDefault: { ko: '현장 손님', en: 'Walk-in guest', ja: '当日のお客様', zh: '现场客人', th: 'ลูกค้าหน้าโรงแรม', vi: 'Khách đến trực tiếp', es: 'Huésped directo', ru:'Гость' },
    memo: { ko: '메모', en: 'Memo', ja: 'メモ', zh: '备注', th: 'บันทึก', vi: 'Ghi chú', es: 'Nota', ru:'Памятка' },
    checkIn: { ko: '체크인 처리', en: 'Check in', ja: 'チェックイン', zh: '办理入住', th: 'เช็กอิน', vi: 'Nhận phòng', es: 'Check-in', ru:'Регистрироваться' },
    checkOut: { ko: '체크아웃 처리', en: 'Check out', ja: 'チェックアウト', zh: '办理退房', th: 'เช็กเอาต์', vi: 'Trả phòng', es: 'Check-out', ru:'Проверить' },
    cleanDone: { ko: '청소 완료', en: 'Cleaned', ja: '清掃完了', zh: '清洁完成', th: 'ทำความสะอาดเสร็จ', vi: 'Dọn xong', es: 'Limpieza lista', ru:'Очищенный' },
    extraPay: { ko: '간편 POS로 추가 요금 결제', en: 'Extra charge in POS', ja: '簡単POSで追加料金を決済', zh: '用简易POS收取额外费用', th: 'ชำระค่าเพิ่มใน POS', vi: 'Thu phụ phí qua POS', es: 'Cobrar extra en POS', ru:'Доплата в POS' },
    extraAmtPh: { ko: '추가 요금', en: 'Extra charge', ja: '追加料金', zh: '额外费用', th: 'ค่าใช้จ่ายเพิ่ม', vi: 'Phụ phí', es: 'Cargo extra', ru:'Дополнительная плата' },
    extraLineName: { ko: '숙박 추가 요금', en: 'Hotel extra', ja: '宿泊追加料金', zh: '住宿加费', th: 'ค่าใช้จ่ายเพิ่มโรงแรม', vi: 'Phụ phí khách sạn', es: 'Cargo extra hotel', ru:'Отель экстра' },
    delConfirm: { ko: '이 객실을 삭제할까요?', en: 'Delete this room?', ja: 'この客室を削除しますか?', zh: '要删除这间客房吗?', th: 'ลบห้องนี้ไหม', vi: 'Xóa phòng này?', es: '¿Eliminar esta habitación?', ru:'Удалить эту комнату?' },
    nightsN: { ko: '{n}박', en: '{n} nights', ja: '{n}泊', zh: '{n}晚', th: '{n} คืน', vi: '{n} đêm', es: '{n} noches', ru:'{n} ночи' },
    noBooking: { ko: '예약 없음', en: 'No booking', ja: '予約なし', zh: '无预订', th: 'ไม่มีการจอง', vi: 'Chưa có đặt phòng', es: 'Sin reserva', ru:'Нет бронирования' },
    optTitle: { ko: '숙박 추가 옵션', en: 'Extra options', ja: '宿泊オプション', zh: '住宿附加选项', th: 'ตัวเลือกเพิ่มเติม', vi: 'Dịch vụ thêm', es: 'Opciones extra', ru:'Дополнительные возможности' },
    optNamePh: { ko: '옵션 이름', en: 'Option name', ja: 'オプション名', zh: '选项名称', th: 'ชื่อตัวเลือก', vi: 'Tên dịch vụ', es: 'Nombre de opción', ru:'Название опции' },
    optPricePh: { ko: '요금', en: 'Price', ja: '料金', zh: '价格', th: 'ราคา', vi: 'Giá', es: 'Precio', ru:'Цена' },
    addOpt: { ko: '+ 옵션 추가', en: '+ Option', ja: '+ オプション追加', zh: '+ 添加选项', th: '+ เพิ่มตัวเลือก', vi: '+ Thêm dịch vụ', es: '+ Añadir opción', ru:'+ Опция' },
    newOption: { ko: '새 옵션', en: 'New option', ja: '新しいオプション', zh: '新选项', th: 'ตัวเลือกใหม่', vi: 'Dịch vụ mới', es: 'Opción nueva', ru:'Новая опция' },
    newType: { ko: '새 타입', en: 'New type', ja: '新しいタイプ', zh: '新房型', th: 'ประเภทใหม่', vi: 'Loại mới', es: 'Tipo nuevo', ru:'Новый тип' },
    newPeak: { ko: '새 성수기', en: 'New period', ja: '新しい繁忙期', zh: '新旺季', th: 'ช่วงไฮซีซั่นใหม่', vi: 'Đợt cao điểm mới', es: 'Temporada nueva', ru:'Новый период' },
    rateTitle: { ko: '객실 타입 · 기본 1박 요금', en: 'Room types · Base rate', ja: '客室タイプ・基本1泊料金', zh: '房型·基础房价', th: 'ประเภทห้อง·ราคาพื้นฐาน', vi: 'Loại phòng·Giá cơ bản', es: 'Tipos·Tarifa base', ru:'Типы номеров · Базовая цена' },
    baseRate: { ko: '기본 1박', en: 'Base 1 night', ja: '基本1泊', zh: '基础1晚', th: 'ราคาพื้นฐาน', vi: 'Giá cơ bản', es: 'Base 1 noche', ru:'База 1 ночь' },
    weekendTitle: { ko: '주말 요금 (금·토)', en: 'Weekend rate (Fri·Sat)', ja: '週末料金（金・土）', zh: '周末房价（周五·周六）', th: 'ราคาสุดสัปดาห์ (ศุกร์·เสาร์)', vi: 'Giá cuối tuần (T6·T7)', es: 'Tarifa fin de semana (Vie·Sáb)', ru:'Тариф выходного дня (пт · сб)' },
    modePct: { ko: '할증 %', en: 'Surcharge %', ja: '割増 %', zh: '加价 %', th: 'บวก %', vi: 'Phụ thu %', es: 'Recargo %', ru:'Доплата %' },
    modeFixed: { ko: '고정가', en: 'Fixed', ja: '固定料金', zh: '固定价', th: 'ราคาคงที่', vi: 'Giá cố định', es: 'Precio fijo', ru:'Зафиксированный' },
    peakTitle: { ko: '성수기 기간 요금', en: 'Peak season rates', ja: '繁忙期料金', zh: '旺季房价', th: 'ราคาช่วงไฮซีซั่น', vi: 'Giá mùa cao điểm', es: 'Tarifa temporada alta', ru:'Цены в пик сезона' },
    peakNamePh: { ko: '기간 이름', en: 'Period name', ja: '期間名', zh: '期间名称', th: 'ชื่อช่วง', vi: 'Tên đợt', es: 'Nombre del período', ru:'Название периода' },
    addPeak: { ko: '+ 성수기 추가', en: '+ Peak period', ja: '+ 繁忙期追加', zh: '+ 添加旺季', th: '+ เพิ่มช่วงไฮซีซั่น', vi: '+ Thêm cao điểm', es: '+ Añadir temporada', ru:'+ Пиковый период' },
    fromL: { ko: '시작', en: 'From', ja: '開始', zh: '开始', th: 'เริ่ม', vi: 'Từ', es: 'Desde', ru:'От' },
    toL: { ko: '종료', en: 'To', ja: '終了', zh: '结束', th: 'ถึง', vi: 'Đến', es: 'Hasta', ru:'К' },
    saveRates: { ko: '요금 저장', en: 'Save rates', ja: '料金保存', zh: '保存价格', th: 'บันทึกราคา', vi: 'Lưu giá', es: 'Guardar tarifas', ru:'Сохранить цены' },
    saved: { ko: '저장되었습니다', en: 'Saved', ja: '保存しました', zh: '已保存', th: 'บันทึกแล้ว', vi: 'Đã lưu', es: 'Guardado', ru:'Сохранено' },
    unitNight: { ko: '1박', en: 'per night', ja: '1泊', zh: '每晚', th: 'ต่อคืน', vi: 'mỗi đêm', es: 'por noche', ru:'за ночь' },
    calPrev: { ko: '이전주', en: 'Prev week', ja: '前週', zh: '上一周', th: 'สัปดาห์ก่อน', vi: 'Tuần trước', es: 'Sem. ant.', ru:'Предыдущая неделя' },
    calToday: { ko: '오늘', en: 'Today', ja: '今日', zh: '今天', th: 'วันนี้', vi: 'Hôm nay', es: 'Hoy', ru:'Сегодня' },
    calNext: { ko: '다음주', en: 'Next week', ja: '次週', zh: '下一周', th: 'สัปดาห์หน้า', vi: 'Tuần sau', es: 'Sem. sig.', ru:'На следующей неделе' },
    remainN: { ko: '잔여 {n}', en: '{n} left', ja: '残り{n}', zh: '余{n}', th: 'ว่าง {n}', vi: 'Còn {n}', es: 'Quedan {n}', ru:'{n} осталось' },
    calTitle: { ko: '체크인~아웃 달력', en: 'Check-in/out calendar', ja: 'チェックイン〜アウトカレンダー', zh: '入住~退房日历', th: 'ปฏิทินเช็กอิน–เอาต์', vi: 'Lịch nhận–trả phòng', es: 'Calendario entrada–salida', ru:'Календарь заезда/отъезда' },
    regTitle: { ko: '워크인/전화 예약 등록', en: 'Walk-in / phone booking', ja: '飛び込み・電話予約登録', zh: '登记现场/电话预订', th: 'ลงทะเบียนวอล์กอิน·โทร', vi: 'Đăng ký khách lẻ·điện thoại', es: 'Reserva directa·teléfono', ru:'Запись/запись по телефону' },
    sourceL: { ko: '예약 경로', en: 'Source', ja: '予約経路', zh: '预订渠道', th: 'ช่องทาง', vi: 'Kênh', es: 'Canal', ru:'Источник' },
    srcWalkin: { ko: '워크인', en: 'Walk-in', ja: '飛び込み', zh: '现场', th: 'วอล์กอิน', vi: 'Khách lẻ', es: 'Directa', ru:'Вход' },
    srcPhone: { ko: '전화', en: 'Phone', ja: '電話', zh: '电话', th: 'โทรศัพท์', vi: 'Điện thoại', es: 'Teléfono', ru:'Телефон' },
    nightsLabel: { ko: '박수', en: 'Nights', ja: '泊数', zh: '晚数', th: 'จำนวนคืน', vi: 'Số đêm', es: 'Noches', ru:'Ночи' },
    regBtn: { ko: '예약 등록', en: 'Register', ja: '予約登録', zh: '登记预订', th: 'ลงทะเบียน', vi: 'Đăng ký', es: 'Registrar', ru:'Зарегистрироваться' },
    total: { ko: '합계', en: 'Total', ja: '合計', zh: '合计', th: 'รวม', vi: 'Tổng', es: 'Total', ru:'Общий' },
    optionSum: { ko: '옵션', en: 'Options', ja: 'オプション', zh: '选项', th: 'ตัวเลือก', vi: 'Dịch vụ thêm', es: 'Opciones', ru:'Параметры' },
    roomSum: { ko: '숙박', en: 'Stay', ja: '宿泊', zh: '房费', th: 'ค่าห้อง', vi: 'Tiền phòng', es: 'Alojamiento', ru:'Оставаться' },
    noRooms: { ko: '표시할 객실이 없어요', en: 'No rooms to show', ja: '表示する客室がありません', zh: '没有可显示的客房', th: 'ไม่มีห้องให้แสดง', vi: 'Không có phòng để hiển thị', es: 'No hay habitaciones', ru:'Нет комнат для показа' },
    regDone: { ko: '예약을 등록했어요', en: 'Booking added', ja: '予約を登録しました', zh: '已登记预订', th: 'ลงทะเบียนแล้ว', vi: 'Đã đăng ký', es: 'Reserva registrada', ru:'Бронирование добавлено' },
    checkedIn: { ko: '체크인 처리했어요', en: 'Checked in', ja: 'チェックインしました', zh: '已办理入住', th: 'เช็กอินแล้ว', vi: 'Đã nhận phòng', es: 'Check-in hecho', ru:'Зарегистрировался' },
    checkedOut: { ko: '체크아웃 처리했어요', en: 'Checked out', ja: 'チェックアウトしました', zh: '已办理退房', th: 'เช็กเอาต์แล้ว', vi: 'Đã trả phòng', es: 'Check-out hecho', ru:'Выписано' },
    cleaned: { ko: '청소 완료 · 빈 방', en: 'Cleaned · vacant', ja: '清掃完了・空室', zh: '清洁完成·空房', th: 'ทำความสะอาดแล้ว·ว่าง', vi: 'Dọn xong·trống', es: 'Limpieza lista·libre', ru:'Убрано · освободилось' },
    overlap: { ko: '이미 예약이 있는 날짜가 있어요', en: 'Some nights are already booked', ja: 'すでに予約がある日があります', zh: '其中有日期已有预订', th: 'มีบางคืนที่ถูกจองแล้ว', vi: 'Có đêm đã được đặt trước', es: 'Algunas noches ya están reservadas', ru:'Некоторые ночи уже забронированы' },
    qrTitle: { ko: '손님용 예약 · 체크인 안내', en: 'Guest booking page', ja: 'お客様予約・チェックイン案内', zh: '客人预订·入住指南', th: 'หน้าจอง·เช็กอินลูกค้า', vi: 'Trang đặt phòng·nhận phòng', es: 'Página de reserva·check-in', ru:'Страница бронирования гостей' },
    pickType: { ko: '객실 타입 선택', en: 'Select room type', ja: '客室タイプを選択', zh: '选择房型', th: 'เลือกประเภทห้อง', vi: 'Chọn loại phòng', es: 'Elegir tipo', ru:'Выберите тип номера' },
    qrType: { ko: '객실 타입', en: 'Room type', ja: '客室タイプ', zh: '房型', th: 'ประเภทห้อง', vi: 'Loại phòng', es: 'Tipo de habitación', ru:'Тип номера' },
    qrDate: { ko: '체크인 날짜', en: 'Check-in date', ja: 'チェックイン日', zh: '入住日期', th: 'วันเช็กอิน', vi: 'Ngày nhận phòng', es: 'Fecha de entrada', ru:'Дата заезда' },
    preview: { ko: '손님 화면 미리보기', en: 'Guest preview', ja: 'お客様画面プレビュー', zh: '顾客端预览', th: 'ดูตัวอย่างหน้าลูกค้า', vi: 'Xem trước màn hình khách', es: 'Vista del huésped', ru:'Гостевой предварительный просмотр' },
    qrLink: { ko: '예약 링크', en: 'Booking link', ja: '予約リンク', zh: '预约链接', th: 'ลิงก์จอง', vi: 'Liên kết đặt phòng', es: 'Enlace de reserva', ru:'Ссылка для бронирования' },
    copy: { ko: '복사', en: 'Copy', ja: 'コピー', zh: '复制', th: 'คัดลอก', vi: 'Sao chép', es: 'Copiar', ru:'Копировать' },
    copied: { ko: '복사했어요', en: 'Copied', ja: 'コピーしました', zh: '已复制', th: 'คัดลอกแล้ว', vi: 'Đã sao chép', es: 'Copiado', ru:'Скопировано' },
    gTitle: { ko: '숙박 예약', en: 'Book a stay', ja: '宿泊予約', zh: '住宿预订', th: 'จองที่พัก', vi: 'Đặt phòng', es: 'Reservar alojamiento', ru:'Забронировать проживание' },
    gCheckIn: { ko: '체크인', en: 'Check-in', ja: 'チェックイン', zh: '入住', th: 'เช็กอิน', vi: 'Nhận phòng', es: 'Entrada', ru:'Регистрироваться' },
    gNights: { ko: '숙박', en: 'Nights', ja: '泊数', zh: '住宿', th: 'จำนวนคืน', vi: 'Số đêm', es: 'Noches', ru:'Ночи' },
    gTypes: { ko: '객실 타입', en: 'Room type', ja: '客室タイプ', zh: '房型', th: 'ประเภทห้อง', vi: 'Loại phòng', es: 'Tipo de habitación', ru:'Тип номера' },
    gOptions: { ko: '추가 옵션', en: 'Extras', ja: '追加オプション', zh: '附加选项', th: 'ตัวเลือกเพิ่ม', vi: 'Dịch vụ thêm', es: 'Extras', ru:'Дополнительно' },
    gGuest: { ko: '이름', en: 'Name', ja: 'お名前', zh: '姓名', th: 'ชื่อ', vi: 'Tên', es: 'Nombre', ru:'Имя' },
    gBook: { ko: '예약 접수', en: 'Book now', ja: '予約する', zh: '立即预订', th: 'จองเลย', vi: 'Đặt phòng', es: 'Reservar', ru:'Забронируйте сейчас' },
    gDone: { ko: '예약이 접수됐어요', en: 'Booking received', ja: '予約を受け付けました', zh: '已收到预订', th: 'ได้รับการจองแล้ว', vi: 'Đã nhận đặt phòng', es: 'Reserva recibida', ru:'Бронирование получено' },
    tyStd: { ko: '스탠다드', en: 'Standard', ja: 'スタンダード', zh: '标准房', th: 'สแตนดาร์ด', vi: 'Standard', es: 'Estándar', ru:'Стандартный' },
    tyDlx: { ko: '디럭스', en: 'Deluxe', ja: 'デラックス', zh: '豪华房', th: 'ดีลักซ์', vi: 'Deluxe', es: 'Deluxe', ru:'Делюкс' },
    tySte: { ko: '스위트', en: 'Suite', ja: 'スイート', zh: '套房', th: 'สวีท', vi: 'Suite', es: 'Suite', ru:'Люкс' },
    opBf: { ko: '조식', en: 'Breakfast', ja: '朝食', zh: '早餐', th: 'อาหารเช้า', vi: 'Bữa sáng', es: 'Desayuno', ru:'Завтрак' },
    opEci: { ko: '얼리 체크인', en: 'Early check-in', ja: 'アーリーチェックイン', zh: '提前入住', th: 'เช็กอินก่อนเวลา', vi: 'Nhận phòng sớm', es: 'Entrada anticipada', ru:'Ранний заезд' },
    opLco: { ko: '레이트 체크아웃', en: 'Late check-out', ja: 'レイトチェックアウト', zh: '延迟退房', th: 'เช็กเอาต์สาย', vi: 'Trả phòng muộn', es: 'Salida tardía', ru:'Поздний выезд' },
    opPk: { ko: '공항 픽업', en: 'Airport pickup', ja: '空港送迎', zh: '机场接送', th: 'รับจากสนามบิน', vi: 'Đón sân bay', es: 'Recogida aeropuerto', ru:'Встреча в аэропорту' },
    peakTag: { ko: '성수기', en: 'Peak', ja: '繁忙期', zh: '旺季', th: 'ไฮซีซั่น', vi: 'Cao điểm', es: 'Temporada alta', ru:'Пик' },
    weekendTag: { ko: '주말', en: 'Weekend', ja: '週末', zh: '周末', th: 'สุดสัปดาห์', vi: 'Cuối tuần', es: 'Fin de semana', ru:'Выходные' },
    baseTag: { ko: '평일', en: 'Weekday', ja: '平日', zh: '平日', th: 'วันธรรมดา', vi: 'Ngày thường', es: 'Entre semana', ru:'Будний день' },
    resShort: { ko: '예약', en: 'Booked', ja: '予約', zh: '已订', th: 'จองแล้ว', vi: 'Đã đặt', es: 'Reservada', ru:'Забронировано' },
    /* v439 호텔 아고다형 완성 */
    typeSetTitle: { ko: '객실 타입 설정', en: 'Room type settings', ja: '客室タイプ設定', zh: '房型设置', th: 'ตั้งค่าประเภทห้อง', vi: 'Cài đặt loại phòng', es: 'Ajustes del tipo de habitación', ru:'Настройки типа номера' },
    typePhoto: { ko: '객실 사진', en: 'Room photo', ja: '客室写真', zh: '客房照片', th: 'รูปห้องพัก', vi: 'Ảnh phòng', es: 'Foto de la habitación', ru:'Фото номера' },
    photoPick: { ko: '사진 선택', en: 'Choose photo', ja: '写真を選ぶ', zh: '选择照片', th: 'เลือกรูปภาพ', vi: 'Chọn ảnh', es: 'Elegir foto', ru:'Выбрать фото' },
    areaL: { ko: '면적(㎡)', en: 'Area (m²)', ja: '面積(㎡)', zh: '面积(㎡)', th: 'พื้นที่(ตร.ม.)', vi: 'Diện tích (m²)', es: 'Superficie (m²)', ru:'Площадь (м²)' },
    maxGuestsL: { ko: '최대 인원', en: 'Max guests', ja: '最大人数', zh: '最多入住', th: 'จำนวนคนสูงสุด', vi: 'Số khách tối đa', es: 'Máx. huéspedes', ru:'Макс. гостей' },
    bedL: { ko: '침대', en: 'Bed', ja: 'ベッド', zh: '床型', th: 'เตียง', vi: 'Giường', es: 'Cama', ru:'Кровать' },
    bedPh: { ko: '예: 더블베드 1개', en: 'e.g. 1 double bed', ja: '例: ダブルベッド1台', zh: '例: 1张双人床', th: 'เช่น เตียงดับเบิล 1 เตียง', vi: 'VD: 1 giường đôi', es: 'Ej: 1 cama doble', ru:'например 1 двуспальная кровать' },
    viewL: { ko: '전망', en: 'View', ja: '眺望', zh: '景观', th: 'วิว', vi: 'Tầm nhìn', es: 'Vista', ru:'Вид' },
    viewPh: { ko: '예: 시티뷰', en: 'e.g. City view', ja: '例: シティビュー', zh: '例: 城市景观', th: 'เช่น วิวเมือง', vi: 'VD: view thành phố', es: 'Ej: vistas ciudad', ru:'например Вид на город' },
    baseNoBfL: { ko: '기본 1박(조식 미포함)', en: 'Base 1 night (no breakfast)', ja: '基本1泊（朝食なし）', zh: '基础1晚（不含早餐）', th: 'ราคา 1 คืน (ไม่รวมอาหารเช้า)', vi: 'Giá 1 đêm (không bữa sáng)', es: '1 noche base (sin desayuno)', ru:'База 1 ночь (без завтрака)' },
    bfSupL: { ko: '조식 포함 차액(+금액)', en: 'Breakfast add-on (+amount)', ja: '朝食込み差額（+金額）', zh: '含早餐差额（+金额）', th: 'ส่วนต่างรวมอาหารเช้า (+บาท)', vi: 'Phụ thu bữa sáng (+tiền)', es: 'Suplemento desayuno (+importe)', ru:'Дополнительный завтрак (+количество)' },
    freeCancelL: { ko: '무료 취소', en: 'Free cancellation', ja: '無料キャンセル', zh: '免费取消', th: 'ยกเลิกฟรี', vi: 'Hủy miễn phí', es: 'Cancelación gratis', ru:'Бесплатная отмена' },
    payLaterL: { ko: '후지불', en: 'Pay later', ja: '後払い', zh: '先住后付', th: 'จ่ายทีหลัง', vi: 'Trả sau', es: 'Pago posterior', ru:'Плати позже' },
    chipAc: { ko: '에어컨', en: 'Air conditioning', ja: 'エアコン', zh: '空调', th: 'เครื่องปรับอากาศ', vi: 'Điều hòa', es: 'Aire acondicionado', ru:'Кондиционер' },
    chipTub: { ko: '욕조', en: 'Bathtub', ja: 'バスタブ', zh: '浴缸', th: 'อ่างอาบน้ำ', vi: 'Bồn tắm', es: 'Bañera', ru:'Ванна' },
    chipBalcony: { ko: '발코니', en: 'Balcony', ja: 'バルコニー', zh: '阳台', th: 'ระเบียง', vi: 'Ban công', es: 'Balcón', ru:'Балкон' },
    chipNoSmoke: { ko: '금연', en: 'Non-smoking', ja: '禁煙', zh: '禁烟', th: 'ห้ามสูบบุหรี่', vi: 'Không hút thuốc', es: 'No fumadores', ru:'Для некурящих' },
    chipFridge: { ko: '냉장고', en: 'Fridge', ja: '冷蔵庫', zh: '冰箱', th: 'ตู้เย็น', vi: 'Tủ lạnh', es: 'Nevera', ru:'Холодильник' },
    chipPool: { ko: '전용 수영장', en: 'Private pool', ja: '専用プール', zh: '独立泳池', th: 'สระว่ายน้ำส่วนตัว', vi: 'Hồ bơi riêng', es: 'Piscina privada', ru:'Частный бассейн' },
    chipTv: { ko: 'TV', en: 'TV', ja: 'TV', zh: '电视', th: 'ทีวี', vi: 'TV', es: 'TV', ru:'ТВ' },
    chipWifi: { ko: '무료 Wi-Fi', en: 'Free Wi-Fi', ja: '無料Wi-Fi', zh: '免费Wi-Fi', th: 'Wi-Fi ฟรี', vi: 'Wi-Fi miễn phí', es: 'Wi-Fi gratis', ru:'Бесплатный Wi-Fi' },
    bldgTitle: { ko: '건물·동 구분', en: 'Buildings', ja: '棟の区分', zh: '楼栋区分', th: 'แยกอาคาร', vi: 'Phân tòa nhà', es: 'Edificios', ru:'Здания' },
    addBldg: { ko: '+ 동 추가', en: '+ Building', ja: '+ 棟追加', zh: '+ 添加楼栋', th: '+ เพิ่มอาคาร', vi: '+ Thêm tòa', es: '+ Añadir edificio', ru:'+ Здание' },
    bldgPh: { ko: '동 이름 (예: A동)', en: 'Building name (e.g. A)', ja: '棟名（例: A棟）', zh: '楼栋名称（例: A栋）', th: 'ชื่ออาคาร (เช่น A)', vi: 'Tên tòa (VD: A)', es: 'Nombre (ej: A)', ru:'Название здания (например, А)' },
    halfDayL: { ko: '반일 숙박(데이유즈 / 0.5박) 판매', en: 'Day-use / half-night stay', ja: '半日宿泊（デイユース/0.5泊）販売', zh: '半日住宿（日间房/0.5晚）销售', th: 'ขายพักครึ่งวัน (เดย์ยูส / 0.5 คืน)', vi: 'Bán nghỉ nửa ngày (day-use / 0.5 đêm)', es: 'Venta de media estancia (day-use / 0.5 noche)', ru:'Дневное пребывание/полдня' },
    hoursL: { ko: '이용 시간', en: 'Hours', ja: '利用時間', zh: '使用时间', th: 'ระยะเวลา', vi: 'Thời gian', es: 'Horas', ru:'Часы' },
    halfRateL: { ko: '반일 요금', en: 'Half-day rate', ja: '半日料金', zh: '半日房价', th: 'ราคาครึ่งวัน', vi: 'Giá nửa ngày', es: 'Tarifa media estancia', ru:'Тариф за полдня' },
    h4: { ko: '4시간', en: '4 hours', ja: '4時間', zh: '4小时', th: '4 ชั่วโมง', vi: '4 giờ', es: '4 horas', ru:'4 часа' },
    h6: { ko: '6시간', en: '6 hours', ja: '6時間', zh: '6小时', th: '6 ชั่วโมง', vi: '6 giờ', es: '6 horas', ru:'6 часов' },
    allBldg: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todos', ru:'Все' },
    calTotalL: { ko: '총 {n}방', en: 'Total {n} rooms', ja: '全{n}室', zh: '共{n}间', th: 'ทั้งหมด {n} ห้อง', vi: 'Tổng {n} phòng', es: 'Total {n} hab.', ru:'Всего {n} номеров' },
    calRemainShort: { ko: '잔여 {n}', en: '{n} left', ja: '残り{n}', zh: '余{n}', th: 'ว่าง {n}', vi: 'Còn {n}', es: 'Quedan {n}', ru:'{n} осталось' },
    calBlocked: { ko: '마감', en: 'Closed', ja: '締切', zh: '停售', th: 'ปิด', vi: 'Đóng', es: 'Cerrado', ru:'Закрыто' },
    calHint: { ko: '날짜 칸을 누르거나 끌어 여러 날을 선택하세요 · 1박 요금 덮어쓰기 / 마감(방 막기)', en: 'Tap or drag date cells to select several days · override the nightly rate / block rooms', ja: '日付セルをタップまたはドラッグで複数選択 · 1泊料金の上書き／締切（部屋を塞ぐ）', zh: '点击或拖动日期格可多选 · 覆盖每晚房价／停售（锁房）', th: 'แตะหรือลากช่องวันที่เพื่อเลือกหลายวัน · เขียนทับราคาต่อคืน / ปิดห้อง', vi: 'Chạm hoặc kéo ô ngày để chọn nhiều ngày · ghi đè giá mỗi đêm / khóa phòng', es: 'Toca o arrastra celdas para elegir varios días · sobrescribir tarifa por noche / cerrar habitaciones', ru:'Коснитесь или перетащите ячейки с датами, чтобы выбрать несколько дней · отменить ночную ставку/заблокировать номера' },
    calSelN: { ko: '{n}일 선택', en: '{n} days selected', ja: '{n}日選択', zh: '已选{n}天', th: 'เลือก {n} วัน', vi: 'Đã chọn {n} ngày', es: '{n} días elegidos', ru:'выбрано {n} дней' },
    calSetRate: { ko: '1박 요금 덮어쓰기', en: 'Override nightly rate', ja: '1泊料金を上書き', zh: '覆盖每晚房价', th: 'เขียนทับราคาต่อคืน', vi: 'Ghi đè giá mỗi đêm', es: 'Sobrescribir tarifa por noche', ru:'Переопределить ночную ставку' },
    calApplyRate: { ko: '요금 적용', en: 'Apply rate', ja: '料金適用', zh: '应用房价', th: 'ใช้ราคา', vi: 'Áp dụng giá', es: 'Aplicar tarifa', ru:'Применить ставку' },
    calBlockBtn: { ko: '마감(방 막기)', en: 'Block rooms', ja: '締切（部屋を塞ぐ）', zh: '停售（锁房）', th: 'ปิดห้อง', vi: 'Khóa phòng', es: 'Cerrar habitaciones', ru:'Блочные комнаты' },
    calUnblockBtn: { ko: '마감 해제', en: 'Unblock', ja: '締切解除', zh: '解除停售', th: 'เปิดห้อง', vi: 'Mở khóa', es: 'Reabrir', ru:'Разблокировать' },
    calClearRate: { ko: '요금 원래대로', en: 'Reset rate', ja: '料金を元に戻す', zh: '恢复原价', th: 'รีเซ็ตราคา', vi: 'Đặt lại giá', es: 'Restablecer tarifa', ru:'Сбросить ставку' },
    calTotalEdit: { ko: '총 방 수', en: 'Total rooms', ja: '総部屋数', zh: '总房间数', th: 'จำนวนห้องทั้งหมด', vi: 'Tổng số phòng', es: 'Total habitaciones', ru:'Всего номеров' },
    typePickHint: { ko: '객실 타입(스탠다드·디럭스·스위트)을 누르면 사진·스펙·요금을 설정할 수 있어요', en: 'Pick a room type (Standard · Deluxe · Suite) to edit its photo, specs and rates', ja: '客室タイプ（スタンダード・デラックス・スイート）を選ぶと写真・仕様・料金を設定できます', zh: '选择房型（标准·豪华·套房）即可设置照片、规格和房价', th: 'เลือกประเภทห้อง (สแตนดาร์ด·ดีลักซ์·สวีท) เพื่อตั้งค่ารูป ข้อมูลจำเพาะ และราคา', vi: 'Chọn loại phòng (Standard·Deluxe·Suite) để đặt ảnh, thông số và giá', es: 'Elige un tipo (Estándar·Deluxe·Suite) para ajustar foto, detalles y tarifas', ru:'Выберите тип номера (Стандарт · Делюкс · Люкс), чтобы отредактировать его фотографию, характеристики и цены.' }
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
  function isHotelCat(c) {
    c = String(c || '');
    return /^(hotel|stay|inn|resort)$/i.test(c) || /호텔|숙박|hotel|guesthouse|resort/i.test(c);
  }
  function isHotel() { if (FORCE_ON) return true; return isHotelCat(rawCategory()); }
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
     날짜 헬퍼 — 모든 날짜는 'YYYY-MM-DD' 로컬 달력 날짜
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
  function isWeekendNight(s) { var w = dowOf(s); return w === 5 || w === 6; }
  function weekStartStr(s) { var d = parseD(s); var diff = (d.getDay() + 6) % 7; return fmtD(new Date(d.getFullYear(), d.getMonth(), d.getDate() - diff)); }
  function nextFridayStr() {
    var t = todayStr();
    for (var i = 1; i <= 7; i++) { var d = addDaysStr(t, i); if (dowOf(d) === 5) return d; }
    return addDaysStr(t, 7);
  }
  function wdName(s) { var l = lang(); var a = WD[l] || WD.ko; return a[dowOf(s)] || ''; }

  /* =====================================================================
     상태 저장 — localStorage jb429_hotel_v1 (가게별)
     ===================================================================== */
  var ST = {};
  function storeAll() {
    try { var o = JSON.parse(localStorage.getItem(LS) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; }
  }
  function writeAll(all) { try { localStorage.setItem(LS, JSON.stringify(all || {})); return true; } catch (e) { return false; } }
  function defaultTypes() {
    return [
      { id: 'ty_std', name: '스탠다드', rate: 1200, cap: 2 },
      { id: 'ty_dlx', name: '디럭스', rate: 1800, cap: 3 },
      { id: 'ty_ste', name: '스위트', rate: 3200, cap: 4 }
    ];
  }
  function defaultRooms() {
    var spec = [[201, 'ty_std', 2], [202, 'ty_std', 2], [203, 'ty_std', 2], [301, 'ty_dlx', 3], [302, 'ty_dlx', 3], [303, 'ty_dlx', 3], [401, 'ty_ste', 4], [402, 'ty_ste', 4]];
    var out = [];
    for (var i = 0; i < spec.length; i++) {
      out.push({ id: 'rm' + spec[i][0], no: spec[i][0], typeId: spec[i][1], cap: spec[i][2], status: 'vacant', guest: '', memo: '', options: [], bookingId: '', name: '' });
    }
    return out;
  }
  function defaultOptions() {
    return [
      { id: 'op_bf', name: '조식', price: 150 },
      { id: 'op_eci', name: '얼리 체크인', price: 200 },
      { id: 'op_lco', name: '레이트 체크아웃', price: 200 },
      { id: 'op_pk', name: '공항 픽업', price: 500 }
    ];
  }
  function blankState() {
    return {
      v: 1,
      types: defaultTypes(),
      rooms: defaultRooms(),
      bookings: [],
      seq: 0,
      weekend: { mode: 'pct', pct: 20, fixed: 1500 },
      peaks: [{ id: 'pk_ny', name: '신정 연휴', from: '2027-01-01', to: '2027-01-03', mode: 'pct', pct: 30, fixed: 0 }],
      options: defaultOptions(),
      filter: 'all',
      /* v439: 동 추가 · 반일 숙박 */
      buildings: [],
      halfDay: { on: false, hours: 4, rate: 0 },
      /* v439: 호텔 POS 전용 저장소 — 고객 페이지·객실 섹션과 완전 분리 (룸서비스·미니바·세탁·레이트/얼리 체크인 추가금·파손) */
      posOnly: [
        { id: 'po_rs', name: '룸서비스', price: 300 },
        { id: 'po_mb', name: '미니바', price: 150 },
        { id: 'po_ld', name: '세탁', price: 200 },
        { id: 'po_late', name: '레이트 체크아웃 추가금', price: 200 },
        { id: 'po_early', name: '얼리 체크인 추가금', price: 200 },
        { id: 'po_dmg', name: '파손 변상', price: 500 }
      ]
    };
  }
  function normalizeRule(r) {
    if (!r || typeof r !== 'object') r = {};
    if (r.mode !== 'fixed') r.mode = 'pct';
    if (r.pct == null) r.pct = 0;
    if (r.fixed == null) r.fixed = 0;
    return r;
  }
  function normalize(s) {
    if (!s || typeof s !== 'object') s = blankState();
    if (!s.types || Object.prototype.toString.call(s.types) !== '[object Array]' || !s.types.length) s.types = defaultTypes();
    if (!s.rooms || Object.prototype.toString.call(s.rooms) !== '[object Array]') s.rooms = defaultRooms();
    if (!s.bookings || Object.prototype.toString.call(s.bookings) !== '[object Array]') s.bookings = [];
    if (!s.options || Object.prototype.toString.call(s.options) !== '[object Array]') s.options = defaultOptions();
    if (!s.peaks || Object.prototype.toString.call(s.peaks) !== '[object Array]') s.peaks = [];
    s.weekend = normalizeRule(s.weekend);
    for (var p = 0; p < s.peaks.length; p++) { s.peaks[p] = normalizeRule(s.peaks[p]); if (!s.peaks[p].id) s.peaks[p].id = 'pk' + p; }
    if (!s.filter) s.filter = 'all';
    if (s.seq == null) s.seq = s.bookings.length;
    /* v439: 동 구분 · 반일 숙박 · 호텔 POS 전용 저장소 */
    if (Object.prototype.toString.call(s.buildings) !== '[object Array]') s.buildings = [];
    if (!s.halfDay || typeof s.halfDay !== 'object') s.halfDay = { on: false, hours: 4, rate: 0 };
    if (s.halfDay.on !== true) s.halfDay.on = false;
    if (Number(s.halfDay.hours) !== 6) s.halfDay.hours = 4;
    if (s.halfDay.rate == null) s.halfDay.rate = 0;
    if (Object.prototype.toString.call(s.posOnly) !== '[object Array]' || !s.posOnly.length) s.posOnly = blankState().posOnly;
    for (var i = 0; i < s.types.length; i++) {
      var t = s.types[i]; if (!t.id) t.id = 'ty' + i;
      if (t.rate == null) t.rate = 0;
      if (t.cap == null) t.cap = 2;
      if (t.name == null) t.name = '';
      /* v439: 호텔 객실 타입 스펙·옵션 칩·조식 차액·무료 취소/후지불·날짜별 요금/마감 */
      if (t.area == null) t.area = '';
      if (t.bed == null) t.bed = '';
      if (t.view == null) t.view = '';
      if (Object.prototype.toString.call(t.chips) !== '[object Array]') t.chips = [];
      if (t.photo == null) t.photo = '';
      if (t.bfSup == null) t.bfSup = 0;
      if (t.freeCancel == null) t.freeCancel = true;
      if (t.payLater == null) t.payLater = true;
      if (!t.dateRates || typeof t.dateRates !== 'object') t.dateRates = {};
      if (!t.dateBlocked || typeof t.dateBlocked !== 'object') t.dateBlocked = {};
    }
    for (var k = 0; k < s.rooms.length; k++) {
      var r = s.rooms[k];
      if (!r.id) r.id = 'rm' + (k + 1);
      if (r.no == null) r.no = 100 + k + 1;
      if (!r.typeId) r.typeId = s.types[0] ? s.types[0].id : '';
      if (r.cap == null) r.cap = 2;
      if (!r.status || ['vacant', 'occupied', 'dirty', 'maint'].indexOf(r.status) < 0) r.status = 'vacant';
      if (r.guest == null) r.guest = '';
      if (r.memo == null) r.memo = '';
      if (r.name == null) r.name = '';
      if (r.bookingId == null) r.bookingId = '';
      if (r.building == null) r.building = '';
      if (!r.options || Object.prototype.toString.call(r.options) !== '[object Array]') r.options = [];
    }
    for (var b = 0; b < s.bookings.length; b++) {
      var bk = s.bookings[b]; if (!bk) continue;
      if (!bk.id) bk.id = 'bk' + b;
      if (!bk.nights || num(bk.nights) < 1) bk.nights = 1;
      if (!bk.status) bk.status = 'reserved';
      if (!bk.options || Object.prototype.toString.call(bk.options) !== '[object Array]') bk.options = [];
    }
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
  function typeById(s, id) { id = String(id || ''); for (var i = 0; i < s.types.length; i++) if (s.types[i] && String(s.types[i].id) === id) return s.types[i]; return null; }
  function roomById(s, id) { id = String(id || ''); if (!id) return null; for (var i = 0; i < s.rooms.length; i++) if (s.rooms[i] && String(s.rooms[i].id) === id) return s.rooms[i]; return null; }
  function optionById(s, id) { id = String(id || ''); for (var i = 0; i < s.options.length; i++) if (s.options[i] && String(s.options[i].id) === id) return s.options[i]; return null; }
  function bookingById(s, id) { id = String(id || ''); if (!id) return null; for (var i = 0; i < s.bookings.length; i++) if (s.bookings[i] && String(s.bookings[i].id) === id) return s.bookings[i]; return null; }
  function peakById(s, id) { id = String(id || ''); for (var i = 0; i < s.peaks.length; i++) if (s.peaks[i] && String(s.peaks[i].id) === id) return s.peaks[i]; return null; }
  function roomsSorted(s) {
    var a = s.rooms.slice();
    a.sort(function (x, y) { return (Number(x.no) || 0) - (Number(y.no) || 0); });
    return a;
  }
  function roomLabel(r) {
    if (!r) return '';
    if (trimStr(r.name)) return String(r.name);
    var base = tr('roomUnit', { n: r.no });
    var bd = trimStr(r.building || '');
    return bd ? (bd + ' ' + base) : base;
  }
  function typeNameL(t, l) {
    if (!t) return '';
    var nm = String(t.name || '');
    if (t.id === 'ty_std' && nm === '스탠다드') return trl('tyStd', l);
    if (t.id === 'ty_dlx' && nm === '디럭스') return trl('tyDlx', l);
    if (t.id === 'ty_ste' && nm === '스위트') return trl('tySte', l);
    return nm;
  }
  function optNameL(o, l) {
    if (!o) return '';
    var nm = String(o.name || '');
    if (o.id === 'op_bf' && nm === '조식') return trl('opBf', l);
    if (o.id === 'op_eci' && nm === '얼리 체크인') return trl('opEci', l);
    if (o.id === 'op_lco' && nm === '레이트 체크아웃') return trl('opLco', l);
    if (o.id === 'op_pk' && nm === '공항 픽업') return trl('opPk', l);
    return nm;
  }

  /* =====================================================================
     요금 계산 — 성수기 > 주말(금·토) > 평일 순 적용 · 옵션은 1회 합산
     ===================================================================== */
  function ruleVal(r) { if (!r) return 0; return r.mode === 'fixed' ? num(r.fixed) : num(r.pct); }
  function applyRule(base, rule) {
    if (!rule) return Math.round(base);
    if (rule.mode === 'fixed') return Math.max(0, Math.round(num(rule.fixed)));
    return Math.round(base * (100 + num(rule.pct)) / 100);
  }
  function peakFor(s, date) {
    for (var i = 0; i < s.peaks.length; i++) {
      var p = s.peaks[i]; if (!p || !p.from || !p.to) continue;
      if (String(p.from) <= date && date <= String(p.to)) return p;
    }
    return null;
  }
  function nightRateFor(s, type, date) {
    s = s || state();
    var base = num(type && type.rate);
    /* v439: 날짜별 1박 요금 덮어쓰기 최우선 */
    if (type && type.dateRates && type.dateRates[date] != null && type.dateRates[date] !== '' && isFinite(Number(type.dateRates[date]))) {
      return { rate: Math.max(0, Math.round(Number(type.dateRates[date]))), kind: 'override', name: '' };
    }
    var p = peakFor(s, date);
    if (p) return { rate: applyRule(base, p), kind: 'peak', name: String(p.name || '') };
    if (isWeekendNight(date)) return { rate: applyRule(base, s.weekend), kind: 'weekend', name: '' };
    return { rate: Math.round(base), kind: 'base', name: '' };
  }
  /* v439: 객실 타입별 총 방 수 · 날짜별 잔여 방 수 · 마감(방 막기) */
  function typeRooms(s, typeId) {
    var out = []; for (var i = 0; i < s.rooms.length; i++) if (String(s.rooms[i].typeId) === String(typeId)) out.push(s.rooms[i]);
    return out;
  }
  function typeTotal(s, ty) { return typeRooms(s, ty && ty.id).length; }
  function typeBlocked(ty, date) { return !!(ty && ty.dateBlocked && ty.dateBlocked[date]); }
  function typeRemaining(s, ty, date) {
    if (!ty) return 0;
    if (typeBlocked(ty, date)) return 0;
    var rooms = typeRooms(s, ty.id); var n = 0;
    for (var i = 0; i < rooms.length; i++) if (!hasActive(s, rooms[i].id, date)) n++;
    return n;
  }
  function setTypeTotal(s, ty, total) {
    if (!ty) return false;
    total = Math.max(0, Math.min(60, Math.round(num(total))));
    var rooms = typeRooms(s, ty.id); var cur = rooms.length;
    if (total > cur) {
      for (var a = cur; a < total; a++) {
        var maxNo = 0; for (var i = 0; i < s.rooms.length; i++) { var rb = String(s.rooms[i].building || ''); if (rb === '') maxNo = Math.max(maxNo, Number(s.rooms[i].no) || 0); }
        var no = maxNo + 1; var id = 'rm' + no; var n = 1;
        while (roomById(s, id)) { id = 'rm' + no + 'x' + n; n++; }
        s.rooms.push({ id: id, no: no, typeId: ty.id, cap: Math.max(1, Math.round(num(ty.cap) || 2)), status: 'vacant', guest: '', memo: '', options: [], bookingId: '', name: '', building: '' });
      }
    } else if (total < cur) {
      var remove = [];
      rooms.sort(function (x, y) { return (Number(y.no) || 0) - (Number(x.no) || 0); });
      for (var k = 0; k < rooms.length && remove.length < (cur - total); k++) {
        var r = rooms[k];
        if (activeBooking(s, r)) continue;
        remove.push(String(r.id));
      }
      if (remove.length) {
        var keep = []; for (var q = 0; q < s.rooms.length; q++) if (remove.indexOf(String(s.rooms[q].id)) < 0) keep.push(s.rooms[q]);
        s.rooms = keep;
      }
    }
    return true;
  }
  function quote(typeId, checkIn, nights, optIds, s) {
    s = s || state();
    var type = typeById(s, typeId) || s.types[0] || { id: '', rate: 0 };
    nights = Math.max(1, Math.min(30, Math.round(num(nights) || 1)));
    var ci = /^\d{4}-\d{2}-\d{2}$/.test(String(checkIn || '')) ? String(checkIn) : todayStr();
    var list = []; var roomTotal = 0;
    for (var i = 0; i < nights; i++) {
      var d = addDaysStr(ci, i); var r = nightRateFor(s, type, d);
      list.push({ date: d, rate: r.rate, kind: r.kind }); roomTotal += r.rate;
    }
    var optionTotal = 0; optIds = optIds || [];
    for (var k = 0; k < optIds.length; k++) { var o = optionById(s, optIds[k]); if (o) optionTotal += num(o.price); }
    return { typeId: String(type.id || ''), checkIn: ci, nights: nights, list: list, roomTotal: roomTotal, optionTotal: optionTotal, total: roomTotal + optionTotal };
  }

  /* 예약(투숙) */
  function covers(b, date) {
    if (!b) return false;
    if (b.status === 'cancelled') return false;
    var end = addDaysStr(b.checkIn, b.nights);
    return String(b.checkIn) <= date && date < end;
  }
  function bookingOn(s, roomId, date) {
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.roomId) !== String(roomId)) continue;
      if (covers(b, date)) return b;
    }
    return null;
  }
  function hasActive(s, roomId, date) {
    for (var i = 0; i < s.bookings.length; i++) {
      var b = s.bookings[i]; if (!b) continue;
      if (String(b.roomId) !== String(roomId)) continue;
      if (b.status !== 'reserved' && b.status !== 'in') continue;
      if (covers(b, date)) return true;
    }
    return false;
  }
  function remainingFor(s, date) {
    s = s || state();
    var n = 0;
    for (var i = 0; i < s.rooms.length; i++) { if (!hasActive(s, s.rooms[i].id, date)) n++; }
    return n;
  }
  function activeBooking(s, r) {
    if (!r) return null;
    var b = bookingById(s, r.bookingId);
    if (b && (b.status === 'in' || b.status === 'reserved')) return b;
    var today = todayStr(); var next = null;
    for (var i = 0; i < s.bookings.length; i++) {
      var bk = s.bookings[i]; if (!bk) continue;
      if (String(bk.roomId) !== String(r.id)) continue;
      if (bk.status === 'in') return bk;
      if (bk.status === 'reserved' && covers(bk, today)) return bk;
      if (bk.status === 'reserved') { if (!next || String(bk.checkIn) < String(next.checkIn)) next = bk; }
    }
    if (next) return next;
    if (b) return b;
    return null;
  }
  function newBooking(s, o) {
    o = o || {};
    var room = roomById(s, o.roomId) || {};
    var ci = /^\d{4}-\d{2}-\d{2}$/.test(String(o.checkIn || '')) ? String(o.checkIn) : todayStr();
    var nights = Math.max(1, Math.min(30, Math.round(num(o.nights) || 1)));
    var opts = (o.options || []).slice();
    var q = quote(room.typeId, ci, nights, opts, s);
    s.seq = (Number(s.seq) || 0) + 1;
    var bk = {
      id: 'bk_' + s.seq + '_' + Date.now().toString(36),
      seq: s.seq,
      roomId: String(o.roomId || ''),
      guest: trimStr(o.guest || '') || tr('guestDefault'),
      checkIn: ci,
      nights: nights,
      options: opts,
      memo: String(o.memo || ''),
      source: String(o.source || 'front'),
      status: String(o.status || 'reserved'),
      roomTotal: o.roomTotal != null ? num(o.roomTotal) : q.roomTotal,
      optionTotal: o.optionTotal != null ? num(o.optionTotal) : q.optionTotal,
      total: o.total != null ? num(o.total) : q.total,
      createdAt: Date.now(),
      updatedAt: Date.now()
    };
    s.bookings.push(bk);
    return bk;
  }
  function syncBookingTotals(s, room, b) {
    if (!room || !b) return;
    var q = quote(room.typeId, b.checkIn, b.nights, b.options || [], s);
    b.roomTotal = q.roomTotal; b.optionTotal = q.optionTotal; b.total = q.total; b.updatedAt = Date.now();
  }
  function bookingTotal(s, room, b) {
    if (!b) return 0;
    if (b.total == null) syncBookingTotals(s, room, b);
    return num(b.total);
  }

  /* =====================================================================
     UI 상태
     ===================================================================== */
  var UI = { open: false, tab: 'rooms', typeAdd: false, sheetRoom: '', calAnchor: '', qrType: '', qrDate: '', qrNights: 1, rmenu: '', input: null, confirm: null, reg: null, lastTab: '',
    /* v439: 동 필터/추가 · 달력 다중 선택 */
    bldg: '', bldgAdd: false, calSel: null, calSelType: '' };
  var G = { open: false, lang: 'ko', typeId: '', date: '', nights: 1, opts: [], guest: '', done: false };
  var LAST_SID = '';

  /* =====================================================================
     CSS — 화이트 단일 배경 · Gowun Dodum 감성 글씨체 · 전역 font-size 무변경
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v429Font')) return;
      var lk = document.createElement('link'); lk.id = 'v429Font'; lk.rel = 'stylesheet';
      lk.href = 'https://fonts.googleapis.com/css2?family=Gowun+Dodum&display=swap';
      (document.head || document.documentElement).appendChild(lk);
    } catch (eF) { }
    try {
      if (el('v429Css')) return;
      var FF = "font-family:'Gowun Dodum',-apple-system,system-ui,'Noto Sans KR',sans-serif;";
      var s = '';
      s += '#v429PosOpen{flex:none;height:28px;padding:0 8px;margin-right:4px;border-radius:8px;border:1.5px solid rgba(43,29,0,.35);background:rgba(255,255,255,.55);color:inherit;font-family:inherit;font-size:11px;font-weight:900;line-height:1;cursor:pointer;white-space:nowrap}' +
           '#v429Hotel{position:fixed;inset:0;z-index:100300;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.45);padding:12px;' + FF + '}' +
           '#v429Hotel[hidden]{display:none !important}' +
           '.v429Card{width:min(980px,96vw);height:min(760px,calc(100dvh - 24px));display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;border-radius:20px;border:1.5px solid #E2E8F0;box-shadow:0 18px 60px rgba(15,23,42,.28);overflow:hidden;box-sizing:border-box}' +
           'html[data-theme="dark"] .v429Card{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v429Card *{box-sizing:border-box}' +
           '.v429Head{flex:none;display:flex;align-items:center;gap:8px;height:54px;padding:0 12px 0 18px;border-bottom:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v429Head{background:#161A22;border-color:#334155}' +
           '.v429Head b{font-size:17px;font-weight:900;letter-spacing:-.3px;white-space:nowrap}' +
           '.v429Head span{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:800;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v429X{flex:none;width:34px;height:34px;border:0;border-radius:10px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;padding:0}' +
           'html[data-theme="dark"] .v429X{background:#242B38;color:#E2E8F0}' +
           '.v429Tabs{flex:none;display:flex;gap:6px;padding:10px 14px;border-bottom:1.5px solid #E2E8F0;overflow-x:auto;-webkit-overflow-scrolling:touch}' +
           'html[data-theme="dark"] .v429Tabs{border-color:#334155}' +
           '.v429Tab{flex:none;min-height:38px;padding:0 14px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}' +
           'html[data-theme="dark"] .v429Tab{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v429Tab.on{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v429Body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:14px 16px 22px}' +
           /* 객실 보드 */
           '.v429Filters{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}' +
           '.v429Filter,.v429FilterAdd{min-height:36px;padding:0 13px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v429Filter,html[data-theme="dark"] .v429FilterAdd{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v429Filter.on{background:#0F172A;border-color:#0F172A;color:#FFFFFF}' +
           'html[data-theme="dark"] .v429Filter.on{background:#F2F4F8;border-color:#F2F4F8;color:#111827}' +
           '.v429FilterAdd{border-style:dashed;color:#64748B}' +
           '.v429TypeForm{display:flex;gap:6px;margin-bottom:10px}' +
           '.v429TypeForm input{flex:1 1 auto;min-width:0;height:38px;border:1.5px solid #CBD5E1;border-radius:10px;padding:0 10px;font-family:inherit;font-size:13px;background:#FFFFFF;color:#0F172A}' +
           '.v429TypeForm button{flex:none;min-height:38px;padding:0 14px;border-radius:10px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v429RGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}' +
           '.v429Room{position:relative;display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between;gap:4px;min-height:108px;padding:12px 12px 11px;border-radius:16px;border:2px solid #CBD5E1;text-align:left;font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .08s}' +
           '.v429Room:active{transform:scale(.97)}' +
           '.v429Room b{font-size:19px;font-weight:900;letter-spacing:-.4px;line-height:1.15}' +
           '.v429Room .v429RSt{font-style:normal;font-size:12px;font-weight:900;opacity:.95}' +
           '.v429Room .v429RType{font-size:11.5px;font-weight:800;opacity:.85}' +
           '.v429Room .v429RGuest{font-size:11.5px;font-weight:900;opacity:.95}' +
           '.v429RoomsFoot{display:flex;gap:8px;margin-top:12px}' +
           '.v429Empty{font-size:13px;font-weight:800;color:#94A3B8;padding:6px 0 10px}' +
           '.v429AddBtn{min-height:42px;padding:0 16px;border-radius:12px;border:1.5px dashed #94A3B8;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v429AddBtn{background:#161A22;color:#CBD5E1}' +
           /* 객실 시트 */
           '.v429SheetOv{position:absolute;inset:0;z-index:5;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,23,42,.35);padding:0}' +
           '.v429Sheet{width:min(540px,100%);max-height:88%;overflow-y:auto;background:#FFFFFF;color:#0F172A;border-radius:20px 20px 0 0;border-top:1.5px solid #E2E8F0;padding:16px 16px 20px;box-shadow:0 -10px 40px rgba(15,23,42,.2)}' +
           'html[data-theme="dark"] .v429Sheet{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v429SheetHead{display:flex;align-items:center;gap:8px;margin-bottom:12px}' +
           '.v429SheetHead b{flex:1 1 auto;min-width:0;font-size:18px;font-weight:900}' +
           '.v429SheetHead span{flex:none;font-size:12px;font-weight:800;color:#64748B}' +
           '.v429StRow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin-bottom:12px}' +
           '.v429StBtn{min-height:44px;padding:4px 2px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;line-height:1.2}' +
           'html[data-theme="dark"] .v429StBtn{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v429StBtn.on{border-color:#0F172A;background:#F1F5F9}' +
           'html[data-theme="dark"] .v429StBtn.on{background:#242B38;border-color:#CBD5E1}' +
           '.v429StBtn i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:4px;font-style:normal}' +
           '.v429Fld{display:flex;align-items:center;gap:8px;margin-bottom:8px}' +
           '.v429Fld label{flex:0 0 74px;font-size:12px;font-weight:900;color:#64748B}' +
           '.v429MemoIn{flex:1 1 auto;min-width:0;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:13px;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v429MemoIn{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v429Stay{display:block;margin:0 0 10px;padding:10px 12px;border-radius:12px;background:#F8FAFC;border:1.5px solid #E2E8F0;font-size:13px;font-weight:900}' +
           'html[data-theme="dark"] .v429Stay{background:#1B2230;border-color:#334155}' +
           '.v429Opts{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}' +
           '.v429OptChip{min-height:36px;padding:0 11px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v429OptChip{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v429OptChip.on{background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}' +
           '.v429ExtraRow{display:flex;gap:6px;margin-bottom:8px}' +
           '.v429ExtraIn{flex:1 1 auto;min-width:0;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:13px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v429ExtraIn{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v429SheetActs{display:flex;gap:7px;flex-wrap:wrap;margin-top:4px}' +
           '.v429SAct{min-height:44px;padding:0 14px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v429SAct{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v429SAct.pri{flex:1 1 auto;background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v429SAct.full{flex:1 1 100%}' +
           /* 달력 */
           '.v429CalNav{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:10px}' +
           '.v429CalNav button{min-height:36px;padding:0 12px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v429CalNav button{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v429CalRange{margin-left:auto;font-size:13px;font-weight:900;color:#64748B;white-space:nowrap}' +
           '.v429CalScroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1.5px solid #E2E8F0;border-radius:14px;padding:8px}' +
           'html[data-theme="dark"] .v429CalScroll{border-color:#334155}' +
           '.v429CalInner{min-width:760px}' +
           '.v429CalRowG{display:grid;grid-template-columns:84px repeat(7,minmax(92px,1fr));gap:4px;align-items:stretch;margin-bottom:4px}' +
           '.v429CalHead{margin-bottom:6px}' +
           '.v429CalDay{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;padding:5px 2px;border-radius:10px;background:#F8FAFC;border:1.5px solid #E2E8F0;min-height:54px}' +
           'html[data-theme="dark"] .v429CalDay{background:#1B2230;border-color:#334155}' +
           '.v429CalDay.today{background:#EFF6FF;border-color:#93C5FD}' +
           '.v429CalDay b{font-size:12.5px;font-weight:900}' +
           '.v429CalDay em{font-style:normal;font-size:10.5px;font-weight:800;color:#64748B}' +
           '.v429CalRem{font-size:11px;font-weight:900;color:#15803D;white-space:nowrap}' +
           '.v429CalType{margin-top:2px}' +
           '.v429CalTypeLab{display:flex;align-items:center;font-size:12.5px;font-weight:900;color:#64748B;padding:2px 4px}' +
           '.v429CalTypeSpan{grid-column:2 / span 7;border-bottom:1.5px dashed #E2E8F0;height:100%}' +
           '.v429CalCell{min-height:38px;display:flex;align-items:center}' +
           '.v429CalRoom{flex-direction:column;align-items:flex-start;justify-content:center;gap:0;padding:0 4px}' +
           '.v429CalRoom b{font-size:13px;font-weight:900;white-space:nowrap}' +
           '.v429CalRoom span{font-size:10px;font-weight:800;color:#64748B;white-space:nowrap}' +
           '.v429CalBar{flex:1 1 auto;width:100%;min-height:34px;display:flex;align-items:center;gap:4px;padding:0 7px;border-radius:9px;border:1.5px solid transparent;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;text-align:left;overflow:hidden}' +
           '.v429CalBar b{flex:1 1 auto;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v429CalBar span{flex:none;font-size:10.5px;font-weight:800;opacity:.9}' +
           '.v429CalBar.k-reserved{background:#F59E0B;border-color:#D97706;color:#3B2600}' +
           '.v429CalBar.k-out{background:#E2E8F0;border-color:#CBD5E1;color:#475569}' +
           '.v429CalEmpty{flex:1 1 auto;width:100%;min-height:34px;border-radius:9px;border:1.5px dashed #E2E8F0;background:#FFFFFF;cursor:pointer;padding:0}' +
           'html[data-theme="dark"] .v429CalEmpty{background:#161A22;border-color:#334155}' +
           '.v429CalEmpty:hover{border-color:#93C5FD;background:#EFF6FF}' +
           /* 요금 · 옵션 */
           '.v429SecT{margin:16px 0 8px;font-size:14px;font-weight:900}' +
           '.v429SecT:first-child{margin-top:0}' +
           '.v429TypeRow{display:flex;align-items:center;gap:7px;margin-bottom:6px}' +
           '.v429TypeRow b{flex:1 1 auto;min-width:0;font-size:13.5px;font-weight:900}' +
           '.v429TypeRow span,.v429PUnit{flex:none;font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v429Inp{height:38px;border:1.5px solid #CBD5E1;border-radius:9px;padding:0 9px;font-family:inherit;font-size:13px;font-weight:800;background:#FFFFFF;color:#0F172A;min-width:0}' +
           'html[data-theme="dark"] .v429Inp{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v429Pr{flex:0 0 88px;width:88px;text-align:right}' +
           '.v429WkRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
           '.v429Mode{min-height:36px;padding:0 11px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#64748B;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v429Mode{background:#161A22;color:#94A3B8;border-color:#475569}' +
           '.v429Mode.on{background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}' +
           '.v429Prev{margin:6px 0 2px;font-size:12px;font-weight:800;color:#64748B}' +
           '.v429PeakRow{display:flex;align-items:center;gap:5px;flex-wrap:wrap;padding:9px 0;border-bottom:1px dashed #E2E8F0;margin-bottom:2px}' +
           'html[data-theme="dark"] .v429PeakRow{border-color:#334155}' +
           '.v429PeakRow .v429PName{flex:1 1 120px}' +
           '.v429PeakRow .v429PDate{flex:0 0 136px;width:136px;padding:0 6px}' +
           '.v429PeakRow .v429Prev{flex:1 1 100%;margin:2px 0 0}' +
           '.v429XSm{flex:none;width:34px;height:34px;border-radius:9px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#DC2626;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v429OptRow{display:flex;align-items:center;gap:5px;margin-bottom:6px}' +
           '.v429OptRow .v429OName{flex:1 1 auto}' +
           '.v429AddSm{min-height:38px;padding:0 13px;border-radius:10px;border:1.5px dashed #94A3B8;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;margin-top:4px}' +
           'html[data-theme="dark"] .v429AddSm{background:#161A22;color:#CBD5E1}' +
           '.v429SaveRow{margin-top:16px;display:flex;justify-content:flex-end}' +
           '#v429RateSave{min-height:44px;padding:0 20px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           /* QR 탭 */
           '.v429QrWrap{display:flex;flex-direction:column;gap:10px;max-width:560px}' +
           '.v429QLab{font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v429QrSel,.v429QrInp{height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 10px;font-family:inherit;font-size:14px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v429QrSel,html[data-theme="dark"] .v429QrInp{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v429QrRow{display:flex;gap:8px}' +
           '.v429QrRow>div{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:5px}' +
           '#v429QrPreview{min-height:46px;padding:0 18px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           '.v429QrBox{display:flex;flex-direction:column;gap:6px;padding:12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#F8FAFC}' +
           'html[data-theme="dark"] .v429QrBox{background:#1B2230;border-color:#334155}' +
           '.v429QrBox small{font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v429QrBox code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;font-weight:700;color:#0F172A;word-break:break-all;line-height:1.45}' +
           'html[data-theme="dark"] .v429QrBox code{color:#E2E8F0}' +
           '.v429QrBox button{align-self:flex-start;min-height:36px;padding:0 13px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
           /* 다이얼로그 */
           '#v429Dlg{position:fixed;inset:0;z-index:100330;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.4);padding:18px;' + FF + '}' +
           '#v429Dlg[hidden]{display:none !important}' +
           '.v429DlgCard{width:min(380px,100%);max-height:88vh;overflow-y:auto;background:#FFFFFF;color:#0F172A;border-radius:18px;border:1.5px solid #E2E8F0;box-shadow:0 16px 50px rgba(15,23,42,.3);padding:16px;box-sizing:border-box}' +
           'html[data-theme="dark"] .v429DlgCard{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v429DlgCard b{display:block;font-size:15px;font-weight:900;margin-bottom:10px}' +
           '.v429DlgCard input,.v429DlgCard select{width:100%;height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:14px;font-weight:800;background:#FFFFFF;color:#0F172A;margin-bottom:10px;box-sizing:border-box}' +
           'html[data-theme="dark"] .v429DlgCard input,html[data-theme="dark"] .v429DlgCard select{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v429DlgActs{display:flex;gap:7px;justify-content:flex-end}' +
           '.v429DlgActs button{min-height:42px;padding:0 14px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v429DlgActs button.pri{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v429DlgActs button.danger{background:#DC2626;border-color:#DC2626;color:#FFFFFF}' +
           '.v429RMenuRow{display:block;width:100%;min-height:46px;margin-bottom:7px;border-radius:12px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#0F172A;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;text-align:center}' +
           'html[data-theme="dark"] .v429RMenuRow{background:#1B2230;color:#F2F4F8;border-color:#334155}' +
           '.v429RMenuRow.danger{color:#DC2626;border-color:#FCA5A5}' +
           '.v429RegRow{display:flex;align-items:center;gap:8px;margin-bottom:10px}' +
           '.v429RegRow label{flex:0 0 52px;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v429RegRow input{margin-bottom:0;flex:1 1 auto}' +
           '.v429SrcRow{display:flex;gap:6px;margin-bottom:10px}' +
           '.v429RegCard .v429Opts{margin-bottom:10px}' +
           '.v429RegTotal{display:flex;align-items:baseline;gap:8px;margin-bottom:12px}' +
           '.v429RegTotal span{flex:1 1 auto;font-size:12px;font-weight:900;color:#64748B}' +
           '.v429RegTotal b{font-size:19px;font-weight:900;margin:0}' +
           /* 손님 화면 */
           '#v429Guest{position:fixed;inset:0;z-index:100360;display:flex;justify-content:center;background:#E2E8F0;' + FF + '}' +
           '#v429Guest[hidden]{display:none !important}' +
           '.v429GCard{width:min(430px,100vw);height:100%;display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;overflow:hidden;position:relative}' +
           'html[data-theme="dark"] .v429GCard{background:#161A22;color:#F2F4F8}' +
           '.v429GHead{flex:none;display:flex;align-items:center;gap:8px;padding:14px 14px 6px}' +
           '.v429GShop{flex:1 1 auto;min-width:0}' +
           '.v429GShop b{display:block;font-size:17px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v429GShop span{display:block;font-size:12px;font-weight:800;color:#64748B;margin-top:2px}' +
           '#v429GuestClose{flex:none;width:34px;height:34px;border:0;border-radius:10px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;padding:0}' +
           '.v429GLangs{flex:none;display:flex;gap:4px;padding:6px 10px 10px;overflow-x:auto;-webkit-overflow-scrolling:touch;border-bottom:1.5px solid #E2E8F0}' +
           '.v429GLang{flex:none;min-height:30px;padding:0 7px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#475569;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v429GLang.on{background:#0F172A;border-color:#0F172A;color:#FFFFFF}' +
           '.v429GBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:12px 14px 18px}' +
           '.v429GDone{margin:0 0 12px;padding:12px;border-radius:12px;background:#DCFCE7;border:1.5px solid #86EFAC;color:#15803D;font-size:13.5px;font-weight:900;text-align:center}' +
           '.v429GField{display:flex;align-items:center;gap:8px;margin-bottom:10px}' +
           '.v429GField label{flex:0 0 78px;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v429GField input[type="date"]{flex:1 1 auto;min-width:0;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 9px;font-family:inherit;font-size:13.5px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           '.v429GField input[type="text"]{flex:1 1 auto;min-width:0;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:13.5px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] .v429GField input{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v429GStepper{flex:1 1 auto;display:flex;align-items:center;gap:8px}' +
           '.v429GStepper button{flex:none;width:40px;height:40px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer}' +
           '.v429GStepper b{flex:1 1 auto;text-align:center;font-size:15px;font-weight:900}' +
           '.v429GSecT{margin:12px 0 6px;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v429GTypes{display:flex;flex-direction:column;gap:7px}' +
           '.v429GType{display:flex;align-items:center;gap:8px;width:100%;min-height:50px;padding:8px 12px;border-radius:13px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#0F172A;font-family:inherit;text-align:left;cursor:pointer}' +
           'html[data-theme="dark"] .v429GType{background:#1B2230;color:#F2F4F8;border-color:#334155}' +
           '.v429GType.on{border-color:#2563EB;background:#EFF6FF}' +
           '.v429GType b{flex:1 1 auto;min-width:0;font-size:14.5px;font-weight:900}' +
           '.v429GType span{flex:none;font-size:12.5px;font-weight:900;color:#2563EB}' +
           '.v429GType em{flex:none;font-style:normal;font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;background:#F1F5F9;color:#64748B}' +
           '.v429GType em.v429Tag-weekend{background:#FEF3C7;color:#B45309}' +
           '.v429GType em.v429Tag-peak{background:#FEE2E2;color:#B91C1C}' +
           '.v429GOpts{display:flex;flex-wrap:wrap;gap:6px}' +
           '.v429GOpt{min-height:38px;padding:0 12px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v429GOpt.on{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v429GOpt small{font-size:11px;font-weight:800;opacity:.85;margin-left:3px}' +
           '.v429GSum{margin-top:12px;padding:12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#F8FAFC}' +
           'html[data-theme="dark"] .v429GSum{background:#1B2230;border-color:#334155}' +
           '.v429GSumRow{display:flex;align-items:baseline;gap:8px;padding:4px 0;font-size:13px}' +
           '.v429GSumRow span{flex:1 1 auto;font-weight:800;color:#475569}' +
           '.v429GSumRow b{flex:none;font-weight:900}' +
           '.v429GTotalRow{margin-top:4px;padding-top:8px;border-top:1.5px solid #E2E8F0}' +
           '.v429GTotalRow b{font-size:20px;letter-spacing:-.3px}' +
           '.v429GFoot{margin-top:14px;padding-bottom:env(safe-area-inset-bottom,0px)}' +
           '#v429GBook{width:100%;min-height:50px;border-radius:14px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer}' +
           '@media (max-width:520px){.v429Card{width:100vw;height:calc(100dvh - 8px);border-radius:16px}.v429Head{height:50px;padding:0 8px 0 14px}.v429Body{padding:12px 12px 18px}.v429RGrid{grid-template-columns:repeat(2,minmax(0,1fr))}.v429StRow{grid-template-columns:repeat(2,minmax(0,1fr))}.v429PeakRow .v429PDate{flex:1 1 130px;width:auto}#v429Hotel{padding:4px}}';
      var st = document.createElement('style'); st.id = 'v429Css'; st.textContent = s;
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     DOM 보장
     ===================================================================== */
  function ensureOverlay() {
    var d = el('v429Hotel');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v429Hotel'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureDlg() {
    var d = el('v429Dlg');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v429Dlg'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureGuest() {
    var d = el('v429Guest');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v429Guest'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }

  /* =====================================================================
     ① 객실 현황 보드
     ===================================================================== */
  function statusText(st) { return st === 'occupied' ? tr('stOccupied') : st === 'dirty' ? tr('stDirty') : st === 'maint' ? tr('stMaint') : tr('stVacant'); }
  function statusDot(st) { return st === 'occupied' ? themeColor() : st === 'dirty' ? '#F59E0B' : st === 'maint' ? '#94A3B8' : '#FFFFFF'; }
  function tileStyle(st) {
    if (st === 'occupied') { var c = themeColor(); return 'background:' + c + ';color:' + themeInk() + ';border-color:' + c; }
    if (st === 'dirty') return 'background:#F59E0B;color:#3B2600;border-color:#D97706';
    if (st === 'maint') return 'background:#E2E8F0;color:#475569;border-color:#CBD5E1';
    if (isDark()) return 'background:#161A22;color:#F2F4F8;border-color:#334155';
    return 'background:#FFFFFF;color:#0F172A;border-color:#CBD5E1';
  }
  function roomsFiltered(s) {
    var out = []; var list = roomsSorted(s);
    var f = String(s.filter || 'all');
    var bf = String(UI.bldg || '');
    for (var i = 0; i < list.length; i++) {
      var r = list[i];
      if (f !== 'all' && String(r.typeId) !== f) continue;
      if (bf && String(r.building || '') !== bf) continue;
      out.push(r);
    }
    return out;
  }
  var SPEC_CHIPS = [['ac', 'chipAc'], ['tub', 'chipTub'], ['balcony', 'chipBalcony'], ['nonsmoking', 'chipNoSmoke'], ['fridge', 'chipFridge'], ['pool', 'chipPool'], ['tv', 'chipTv'], ['wifi', 'chipWifi']];
  function typeSettingsHtml(s, ty) {
    var l = lang();
    var h = '<div class="v439TypePanel" id="v439TypePanel" data-type="' + esc(ty.id) + '">';
    h += '<div class="v439TPHead"><b>' + esc(typeNameL(ty, l) + ' · ' + tr('typeSetTitle')) + '</b></div>';
    h += '<div class="v439PhotoRow">' + (ty.photo ? '<img class="v439TPhoto" src="' + esc(ty.photo) + '" alt="">' : '<span class="v439TPhotoPh">' + esc(tr('typePhoto')) + '</span>') +
      '<label class="v439PhotoBtn"><input type="file" accept="image/*" id="v439TypePhotoIn" data-v439-tphoto="' + esc(ty.id) + '" style="display:none">' + esc(tr('photoPick')) + '</label>' +
      (ty.photo ? '<button type="button" class="v439PhotoDel" data-v439-tphotodel="' + esc(ty.id) + '">' + esc(tr('del')) + '</button>' : '') + '</div>';
    h += '<div class="v439SpecGrid">' +
      '<label class="v439Fld"><span>' + esc(tr('areaL')) + '</span><input type="number" min="0" inputmode="numeric" data-v439-tarea="' + esc(ty.id) + '" value="' + esc(String(ty.area == null ? '' : ty.area)) + '"></label>' +
      '<label class="v439Fld"><span>' + esc(tr('maxGuestsL')) + '</span><input type="number" min="1" max="20" inputmode="numeric" data-v439-tcap="' + esc(ty.id) + '" value="' + esc(String(ty.cap == null ? 2 : ty.cap)) + '"></label>' +
      '<label class="v439Fld"><span>' + esc(tr('bedL')) + '</span><input type="text" maxlength="20" data-v439-tbed="' + esc(ty.id) + '" value="' + esc(String(ty.bed || '')) + '" placeholder="' + esc(tr('bedPh')) + '"></label>' +
      '<label class="v439Fld"><span>' + esc(tr('viewL')) + '</span><input type="text" maxlength="20" data-v439-tview="' + esc(ty.id) + '" value="' + esc(String(ty.view || '')) + '" placeholder="' + esc(tr('viewPh')) + '"></label>' +
      '</div>';
    h += '<div class="v439ChipRow">';
    for (var c = 0; c < SPEC_CHIPS.length; c++) {
      var ck = SPEC_CHIPS[c][0]; var on = (ty.chips || []).indexOf(ck) >= 0;
      h += '<button type="button" class="v439Chip' + (on ? ' on' : '') + '" data-v439-tchip="' + esc(ty.id + '|' + ck) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(tr(SPEC_CHIPS[c][1])) + '</button>';
    }
    h += '</div>';
    h += '<div class="v439SpecGrid">' +
      '<label class="v439Fld"><span>' + esc(tr('baseNoBfL')) + '</span><input type="number" min="0" step="50" inputmode="numeric" data-v429-trate="' + esc(ty.id) + '" value="' + esc(String(num(ty.rate))) + '"></label>' +
      '<label class="v439Fld"><span>' + esc(tr('bfSupL')) + '</span><input type="number" min="0" step="10" inputmode="numeric" data-v439-tbfsup="' + esc(ty.id) + '" value="' + esc(String(num(ty.bfSup))) + '"></label>' +
      '</div>';
    h += '<div class="v439ToggleRow">' +
      '<button type="button" class="v439Tgl' + (ty.freeCancel !== false ? ' on' : '') + '" data-v439-tfree="' + esc(ty.id) + '" aria-pressed="' + (ty.freeCancel !== false ? 'true' : 'false') + '">' + esc(tr('freeCancelL')) + '</button>' +
      '<button type="button" class="v439Tgl' + (ty.payLater !== false ? ' on' : '') + '" data-v439-tpay="' + esc(ty.id) + '" aria-pressed="' + (ty.payLater !== false ? 'true' : 'false') + '">' + esc(tr('payLaterL')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function roomsHtml(s) {
    var h = '<div id="v429RoomsTab">';
    h += '<div class="v429Filters" role="tablist">';
    var f = String(s.filter || 'all');
    h += '<button type="button" class="v429Filter' + (f === 'all' ? ' on' : '') + '" data-v429-filter="all" aria-pressed="' + (f === 'all' ? 'true' : 'false') + '">' + esc(tr('filterAll')) + '</button>';
    for (var t = 0; t < s.types.length; t++) {
      var ty = s.types[t];
      h += '<button type="button" class="v429Filter' + (f === String(ty.id) ? ' on' : '') + '" data-v429-filter="' + esc(ty.id) + '" aria-pressed="' + (f === String(ty.id) ? 'true' : 'false') + '">' + esc(typeNameL(ty, lang())) + '</button>';
    }
    h += '<button type="button" class="v429FilterAdd" data-v429-typeadd="1">' + esc(tr('addType')) + '</button></div>';
    if (UI.typeAdd) {
      h += '<div class="v429TypeForm"><input type="text" id="v429TypeName" maxlength="20" placeholder="' + esc(tr('typePh')) + '" aria-label="' + esc(tr('typePh')) + '"><button type="button" data-v429-typeok="1">' + esc(tr('add')) + '</button></div>';
    }
    /* v439: 선택한 객실 타입의 사진·스펙/옵션 칩·요금 설정 */
    if (f !== 'all') { var tySel = typeById(s, f); if (tySel) h += typeSettingsHtml(s, tySel); }
    else h += '<div class="v439TypeHint" id="v439TypeHint">' + esc(tr('typePickHint')) + '</div>';
    /* v439: 선택적 건물/동 구분 */
    h += '<div class="v439BldgBar" id="v439BldgBar"><span class="v439BldgLab">' + esc(tr('bldgTitle')) + '</span>';
    if (s.buildings.length) {
      h += '<button type="button" class="v439BldgBtn' + (!UI.bldg ? ' on' : '') + '" data-v429-bldg="">' + esc(tr('allBldg')) + '</button>';
      for (var b = 0; b < s.buildings.length; b++) {
        var bn = String(s.buildings[b]);
        h += '<button type="button" class="v439BldgBtn' + (UI.bldg === bn ? ' on' : '') + '" data-v429-bldg="' + esc(bn) + '">' + esc(bn) + '</button>';
      }
    }
    h += '<button type="button" class="v439BldgAdd" data-v429-bldgadd="1">' + esc(tr('addBldg')) + '</button>';
    if (UI.bldgAdd) h += '<span class="v439BldgForm"><input type="text" id="v439BldgName" maxlength="14" placeholder="' + esc(tr('bldgPh')) + '" aria-label="' + esc(tr('bldgPh')) + '"><button type="button" data-v429-bldgok="1">' + esc(tr('add')) + '</button></span>';
    h += '</div>';
    var list = roomsFiltered(s);
    h += '<div class="v429RGrid" id="v429RGrid">';
    for (var i = 0; i < list.length; i++) {
      var r = list[i];
      var ty2 = typeById(s, r.typeId);
      var bk = activeBooking(s, r);
      var gtxt = '';
      if (r.status === 'occupied') gtxt = String(r.guest || (bk ? bk.guest : '') || '');
      else if (bk && bk.status === 'reserved') gtxt = tr('resShort') + ' · ' + mdStr(bk.checkIn);
      h += '<button type="button" class="v429Room st-' + esc(r.status) + '" data-v429-room="' + esc(r.id) + '" data-status="' + esc(r.status) + '" style="' + tileStyle(r.status) + '">' +
        '<b>' + esc(roomLabel(r)) + '</b>' +
        '<i class="v429RSt">' + esc(statusText(r.status)) + '</i>' +
        '<span class="v429RType">' + esc((ty2 ? typeNameL(ty2, lang()) : '') + ' · ' + tr('capN', { n: r.cap })) + '</span>' +
        (gtxt ? '<span class="v429RGuest">' + esc(gtxt) + '</span>' : '') +
        '</button>';
    }
    h += '</div>';
    if (!list.length) h += '<div class="v429Empty">' + esc(tr('noRooms')) + '</div>';
    h += '<div class="v429RoomsFoot"><button type="button" class="v429AddBtn" data-v429-addroom="1">' + esc(tr('addRoom')) + '</button></div>';
    /* v439: 반일 숙박(데이유즈 / 0.5박) 판매 — OFF 면 기존 1박 화면 그대로 */
    h += '<div class="v439HalfBox" id="v439HalfBox"><label class="v439HalfTgl"><input type="checkbox" id="v439HalfOn" data-v429-halfon="1"' + (s.halfDay.on ? ' checked' : '') + '><span>' + esc(tr('halfDayL')) + '</span></label>';
    if (s.halfDay.on) {
      h += '<div class="v439SpecGrid">' +
        '<label class="v439Fld"><span>' + esc(tr('hoursL')) + '</span><select id="v439HalfHours" data-v429-halfhours="1"><option value="4"' + (Number(s.halfDay.hours) === 4 ? ' selected' : '') + '>' + esc(tr('h4')) + '</option><option value="6"' + (Number(s.halfDay.hours) === 6 ? ' selected' : '') + '>' + esc(tr('h6')) + '</option></select></label>' +
        '<label class="v439Fld"><span>' + esc(tr('halfRateL')) + '</span><input type="number" min="0" step="50" inputmode="numeric" id="v439HalfRate" data-v429-halfrate="1" value="' + esc(String(num(s.halfDay.rate))) + '"></label></div>';
    }
    h += '</div>';
    h += '</div>';
    return h;
  }
  function roomSheetHtml(s, r) {
    var ty = typeById(s, r.typeId);
    var b = activeBooking(s, r);
    var h = '<div class="v429SheetOv" id="v429RoomSheetOv"><div class="v429Sheet" id="v429RoomSheet" role="dialog" aria-modal="true" aria-label="' + esc(tr('roomInfo')) + '">';
    h += '<div class="v429SheetHead"><b>' + esc(roomLabel(r)) + '</b><span>' + esc((ty ? typeNameL(ty, lang()) : '') + ' · ' + tr('capN', { n: r.cap })) + '</span><button type="button" class="v429X" id="v429SheetClose" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    var sts = ['vacant', 'occupied', 'dirty', 'maint'];
    h += '<div class="v429StRow" role="group" aria-label="' + esc(tr('roomInfo')) + '">';
    for (var i = 0; i < sts.length; i++) {
      var st = sts[i];
      h += '<button type="button" class="v429StBtn' + (r.status === st ? ' on' : '') + '" data-v429-setst="' + st + '" aria-pressed="' + (r.status === st ? 'true' : 'false') + '"><i style="background:' + statusDot(st) + ';border:1px solid #CBD5E1"></i>' + esc(statusText(st)) + '</button>';
    }
    h += '</div>';
    h += '<div class="v429Fld"><label for="v429GuestName">' + esc(tr('guestName')) + '</label><input type="text" class="v429MemoIn" id="v429GuestName" maxlength="24" placeholder="' + esc(tr('guestName')) + '" value="' + esc(b ? b.guest : (r.guest || '')) + '"></div>';
    h += '<div class="v429Stay" id="v429Stay">';
    if (b) h += esc(mdStr(b.checkIn) + ' → ' + mdStr(addDaysStr(b.checkIn, b.nights)) + ' · ' + tr('nightsN', { n: b.nights }) + ' · ' + money(bookingTotal(s, r, b)));
    else h += esc(tr('noBooking'));
    h += '</div>';
    var sel = b && (b.status === 'in' || b.status === 'reserved') ? (b.options || []) : (r.options || []);
    h += '<div class="v429Opts">';
    for (var k = 0; k < s.options.length; k++) {
      var o = s.options[k]; var on = sel.indexOf(String(o.id)) >= 0;
      h += '<button type="button" class="v429OptChip' + (on ? ' on' : '') + '" data-v429-sopt="' + esc(o.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(optNameL(o, lang())) + (num(o.price) > 0 ? (' +' + esc(comma(o.price))) : '') + '</button>';
    }
    h += '</div>';
    h += '<div class="v429Fld"><label for="v429Memo">' + esc(tr('memo')) + '</label><input type="text" class="v429MemoIn" id="v429Memo" maxlength="80" placeholder="' + esc(tr('memo')) + '" value="' + esc(b ? (b.memo || '') : (r.memo || '')) + '"></div>';
    h += '<div class="v429ExtraRow"><input type="number" class="v429ExtraIn" id="v429ExtraAmt" min="0" step="10" inputmode="numeric" placeholder="' + esc(tr('extraAmtPh')) + '" aria-label="' + esc(tr('extraAmtPh')) + '"></div>';
    h += '<div class="v429SheetActs">' +
      '<button type="button" class="v429SAct pri" data-v429-ci="1">' + esc(tr('checkIn')) + '</button>' +
      '<button type="button" class="v429SAct" data-v429-co="1">' + esc(tr('checkOut')) + '</button>' +
      '<button type="button" class="v429SAct" data-v429-clean="1">' + esc(tr('cleanDone')) + '</button>' +
      '<button type="button" class="v429SAct full" data-v429-extpos="1">' + esc(tr('extraPay')) + '</button>' +
      '</div>';
    h += '</div></div>';
    return h;
  }
  function openRoomSheet(rid) {
    var s = state(); if (!roomById(s, rid)) return false;
    UI.sheetRoom = String(rid); UI.tab = 'rooms'; renderOverlay(); return true;
  }
  function openRoomMenu(rid) {
    if (!UI.open || UI.tab !== 'rooms') return;
    var s = state(); if (!roomById(s, rid)) return;
    UI.rmenu = String(rid); renderDlg();
  }
  function addRoom() {
    var s = state(); var bld = String(UI.bldg || ''); var maxNo = 0;
    for (var i = 0; i < s.rooms.length; i++) { if (String(s.rooms[i].building || '') === bld) maxNo = Math.max(maxNo, Number(s.rooms[i].no) || 0); }
    var no = maxNo + 1; var id = 'rm' + (bld ? bld.replace(/\s+/g, '') : '') + no; var n = 1;
    while (roomById(s, id)) { id = 'rm' + (bld ? bld.replace(/\s+/g, '') : '') + no + 'x' + n; n++; }
    var ty = null;
    if (s.filter && s.filter !== 'all') ty = typeById(s, s.filter);
    if (!ty) ty = s.types[0] || null;
    var r = { id: id, no: no, typeId: ty ? ty.id : '', cap: ty ? Math.max(1, Math.round(num(ty.cap) || 2)) : 2, status: 'vacant', guest: '', memo: '', options: [], bookingId: '', name: '', building: bld };
    s.rooms.push(r); save(); renderOverlay();
    toast(roomLabel(r) + ' ' + tr('add')); return r;
  }
  function addType() {
    var inp = el('v429TypeName'); var nm = trimStr(inp ? inp.value : '').slice(0, 20);
    if (!nm) nm = tr('newType');
    var s = state(); var t = { id: uid('ty'), name: nm, rate: 0, cap: 2, area: '', bed: '', view: '', chips: [], photo: '', bfSup: 0, freeCancel: true, payLater: true, dateRates: {}, dateBlocked: {} };
    s.types.push(t); s.filter = String(t.id); save(); UI.typeAdd = false; renderOverlay(); return t;
  }
  function addBuilding() {
    var inp = el('v439BldgName'); var nm = trimStr(inp ? inp.value : '').slice(0, 14);
    if (!nm) { toast(tr('bldgPh')); return false; }
    var s = state();
    if (s.buildings.indexOf(nm) < 0) s.buildings.push(nm);
    UI.bldg = nm; UI.bldgAdd = false; save(); renderOverlay(); return true;
  }
  function setRoomStatus(rid, st) {
    var s = state(); var r = roomById(s, rid); if (!r) return false;
    if (['vacant', 'occupied', 'dirty', 'maint'].indexOf(st) < 0) return false;
    r.status = st;
    if (st === 'vacant') { r.bookingId = ''; r.guest = ''; r.memo = ''; r.options = []; }
    save(); renderOverlay(); return true;
  }
  function toggleSheetOpt(oid) {
    var s = state(); var r = roomById(s, UI.sheetRoom); if (!r) return false;
    var b = activeBooking(s, r); oid = String(oid || '');
    if (b && (b.status === 'in' || b.status === 'reserved')) {
      var arr = (b.options || []).slice(); var ix = arr.indexOf(oid);
      if (ix >= 0) arr.splice(ix, 1); else arr.push(oid);
      b.options = arr; r.options = arr.slice(); syncBookingTotals(s, r, b);
    } else {
      var a2 = (r.options || []).slice(); var ix2 = a2.indexOf(oid);
      if (ix2 >= 0) a2.splice(ix2, 1); else a2.push(oid);
      r.options = a2;
    }
    save(); renderOverlay(); return true;
  }
  function checkInRoom(rid) {
    var s = state(); var r = roomById(s, rid); if (!r) return false;
    var today = todayStr(); var due = null; var soon = null;
    for (var i = 0; i < s.bookings.length; i++) {
      var bk = s.bookings[i]; if (!bk || String(bk.roomId) !== String(r.id)) continue;
      if (bk.status !== 'reserved') continue;
      if (String(bk.checkIn) <= today) { if (!due || String(bk.checkIn) < String(due.checkIn)) due = bk; }
      else if (!soon || String(bk.checkIn) < String(soon.checkIn)) soon = bk;
    }
    var b = due || soon;
    if (!b) {
      b = newBooking(s, { roomId: r.id, guest: trimStr(r.guest) || tr('guestDefault'), checkIn: today, nights: 1, options: (r.options || []).slice(), memo: r.memo || '', source: 'walkin', status: 'reserved' });
    }
    b.status = 'in'; b.updatedAt = Date.now();
    if (!trimStr(b.guest)) b.guest = tr('guestDefault');
    r.status = 'occupied'; r.bookingId = b.id; r.guest = b.guest; r.options = (b.options || []).slice(); r.memo = b.memo || '';
    syncBookingTotals(s, r, b);
    save(); toast(tr('checkedIn')); renderOverlay(); return b;
  }
  function checkOutRoom(rid) {
    var s = state(); var r = roomById(s, rid); if (!r) return false;
    var b = bookingById(s, r.bookingId);
    if (!b || b.status !== 'in') {
      b = null;
      for (var i = 0; i < s.bookings.length; i++) { var bk = s.bookings[i]; if (bk && String(bk.roomId) === String(r.id) && bk.status === 'in') b = bk; }
    }
    if (b) { b.status = 'out'; b.updatedAt = Date.now(); r.bookingId = b.id; r.guest = b.guest; r.memo = b.memo || ''; }
    r.status = 'dirty';
    save(); toast(tr('checkedOut')); renderOverlay(); return b;
  }
  function cleanRoom(rid) {
    var s = state(); var r = roomById(s, rid); if (!r) return false;
    r.status = 'vacant'; r.bookingId = ''; r.guest = ''; r.memo = ''; r.options = [];
    save(); toast(tr('cleaned')); renderOverlay(); return true;
  }
  function extraToPos() {
    var s = state(); var r = roomById(s, UI.sheetRoom);
    var amtEl = el('v429ExtraAmt'); var amt = Math.round(num(amtEl ? amtEl.value : 0));
    var u = U417();
    if (amt > 0 && u && u.pos && u.pos.cart) {
      var c = u.pos.cart(); if (!c.lines) c.lines = [];
      c.lines.push({ kind: 'manual', id: 'hotel_' + (r ? r.id : 'x') + '_' + Date.now(), name: tr('extraLineName') + (r ? (' · ' + roomLabel(r)) : ''), price: amt, qty: 1, sectionId: '' });
      try { if (typeof u.renderPos === 'function') u.renderPos(true); } catch (e0) { }
    }
    closeOverlay();
    try { if (u && typeof u.posShow === 'function') u.posShow(true); } catch (e1) { }
    enhancePos();
    return amt;
  }

  /* =====================================================================
     ② 주간 체크인~아웃 달력 · 잔여 객실 매트릭스
     ===================================================================== */
  function calAnchor() { if (!UI.calAnchor) UI.calAnchor = todayStr(); return UI.calAnchor; }
  function weekDays() {
    var ws = weekStartStr(calAnchor()); var out = [];
    for (var i = 0; i < 7; i++) out.push(addDaysStr(ws, i));
    return out;
  }
  function barStyle(st) {
    if (st === 'in') { var c = themeColor(); return 'background:' + c + ';border-color:' + c + ';color:' + themeInk(); }
    return '';
  }
  function calSelDates() {
    var out = [];
    if (!UI.calSel || !UI.calSelType) return out;
    var m = UI.calSel[UI.calSelType] || {};
    for (var k in m) if (Object.prototype.hasOwnProperty.call(m, k) && m[k]) out.push(k);
    out.sort(); return out;
  }
  function calSelSet(typeId, anchor, last) {
    var a = anchor < last ? anchor : last; var b = anchor < last ? last : anchor;
    UI.calSel = {}; UI.calSel[typeId] = {};
    var d = parseD(a); var end = parseD(b); var guard = 0;
    while (d <= end && guard < 60) { UI.calSel[typeId][fmtD(d)] = 1; d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1); guard++; }
    UI.calSelType = typeId;
  }
  function calPaintSel() {
    var cal = el('v429Cal'); if (!cal) return;
    var cells = qsa('[data-v429-ccal]', cal);
    for (var i = 0; i < cells.length; i++) {
      var p = String(cells[i].getAttribute('data-v429-ccal') || '').split('|');
      var on = !!(UI.calSel && UI.calSel[p[0]] && UI.calSel[p[0]][p[1]]);
      if (on) { if (!cells[i].classList.contains('v439Sel')) cells[i].classList.add('v439Sel'); }
      else if (cells[i].classList.contains('v439Sel')) cells[i].classList.remove('v439Sel');
    }
  }
  var CD = { down: false, typeId: '', anchor: '', last: '', moved: false };
  function calCellFromPoint(x, y) {
    try { var e = document.elementFromPoint(x, y); if (!e || !e.closest) return null; return e.closest('#v429Cal [data-v429-ccal]'); } catch (e0) { return null; }
  }
  function onPtrDown(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (!UI.open || UI.tab !== 'cal') return;
      var cell = tg.closest('#v429Cal [data-v429-ccal]'); if (!cell) return;
      if (ev.pointerType === 'mouse' && ev.button != null && ev.button !== 0) return;
      var p = String(cell.getAttribute('data-v429-ccal') || '').split('|'); if (!p[0] || !p[1]) return;
      CD.down = true; CD.typeId = p[0]; CD.anchor = p[1]; CD.last = p[1]; CD.moved = false;
      calSelSet(p[0], p[1], p[1]); calPaintSel();
      try { ev.preventDefault(); } catch (e1) { }
    } catch (e) { }
  }
  function onPtrMove(ev) {
    try {
      if (!CD.down) return;
      var cell = calCellFromPoint(Number(ev.clientX) || 0, Number(ev.clientY) || 0); if (!cell) return;
      var p = String(cell.getAttribute('data-v429-ccal') || '').split('|');
      if (p[0] !== CD.typeId || !/^\d{4}-\d{2}-\d{2}$/.test(String(p[1] || ''))) return;
      if (p[1] !== CD.last) { CD.last = p[1]; CD.moved = true; }
      calSelSet(CD.typeId, CD.anchor, CD.last); calPaintSel();
      try { if (ev.cancelable) ev.preventDefault(); } catch (e1) { }
    } catch (e) { }
  }
  function onPtrUp(ev) {
    try {
      if (!CD.down) return;
      CD.down = false;
      if (UI.open && UI.tab === 'cal') renderOverlay();
    } catch (e) { }
  }
  function calHtml(s) {
    var days = weekDays(); var today = todayStr();
    var h = '<div id="v429Cal" class="v439Cal">';
    h += '<div class="v429CalNav">';
    h += '<button type="button" data-v429-cal="prev">' + esc('< ' + tr('calPrev')) + '</button>';
    h += '<button type="button" data-v429-cal="today">' + esc(tr('calToday')) + '</button>';
    h += '<button type="button" data-v429-cal="next">' + esc(tr('calNext') + ' >') + '</button>';
    h += '<span class="v429CalRange" id="v429CalRange">' + esc(mdStr(days[0]) + ' ~ ' + mdStr(days[6])) + '</span>';
    h += '</div>';
    h += '<div class="v439CalHint" id="v439CalHint">' + esc(tr('calHint')) + '</div>';
    h += '<div class="v439CalTable" id="v439CalTable">';
    h += '<div class="v439CalHd"><div class="v439CalHdType">' + esc(tr('typeSetTitle')) + '</div>';
    for (var d0 = 0; d0 < days.length; d0++) h += '<div class="v439CalHdDay' + (days[d0] === today ? ' today' : '') + '"><b>' + esc(mdStr(days[d0])) + '</b><em>' + esc(wdName(days[d0])) + '</em></div>';
    h += '</div>';
    for (var t = 0; t < s.types.length; t++) {
      var ty = s.types[t]; if (!ty) continue;
      var total = typeTotal(s, ty);
      h += '<div class="v439CalTrow" data-v439-ctype="' + esc(ty.id) + '">';
      h += '<div class="v439CalTinfo"><b>' + esc(typeNameL(ty, lang())) + '</b>' +
        '<span class="v439CalTotal" id="v439CalTotal_' + esc(ty.id) + '">' + esc(tr('calTotalL', { n: total })) + '</span>' +
        '<label class="v439CalTotIn"><em>' + esc(tr('calTotalEdit')) + '</em><input type="number" min="0" max="60" inputmode="numeric" data-v439-ctotal="' + esc(ty.id) + '" value="' + esc(String(total)) + '" aria-label="' + esc(typeNameL(ty, lang()) + ' ' + tr('calTotalEdit')) + '"></label></div>';
      for (var c = 0; c < days.length; c++) {
        var day = days[c];
        var blocked = typeBlocked(ty, day);
        var rem = typeRemaining(s, ty, day);
        var dr = (ty.dateRates && ty.dateRates[day] != null && ty.dateRates[day] !== '') ? Number(ty.dateRates[day]) : null;
        var sel = !!(UI.calSel && UI.calSel[ty.id] && UI.calSel[ty.id][day]);
        h += '<button type="button" class="v439CalCell' + (blocked ? ' blocked' : '') + (rem <= 0 && !blocked ? ' full' : '') + (day === today ? ' today' : '') + (sel ? ' v439Sel' : '') + '" data-v429-ccal="' + esc(ty.id + '|' + day) + '" aria-pressed="' + (sel ? 'true' : 'false') + '">' +
          '<b>' + (blocked ? esc(tr('calBlocked')) : esc(tr('calRemainShort', { n: rem }))) + '</b>' +
          '<span>' + (blocked ? '/' + total : ('/' + total)) + '</span>' +
          (dr != null ? '<em>' + esc(comma(dr)) + '</em>' : '') +
          '</button>';
      }
      h += '</div>';
    }
    h += '</div>';
    var seld = calSelDates();
    if (UI.calSelType && seld.length) {
      var sty = typeById(s, UI.calSelType);
      h += '<div class="v439CalBulk" id="v439CalBulk" data-type="' + esc(UI.calSelType) + '"><div class="v439CalBulkTop"><b>' + esc((sty ? typeNameL(sty, lang()) : '') + ' · ' + tr('calSelN', { n: seld.length })) + '</b><span>' + esc(mdStr(seld[0]) + (seld.length > 1 ? (' ~ ' + mdStr(seld[seld.length - 1])) : '')) + '</span></div>' +
        '<div class="v439CalBulkIn"><input type="number" min="0" step="50" inputmode="numeric" id="v439CalRateVal" placeholder="' + esc(tr('calSetRate')) + '" aria-label="' + esc(tr('calSetRate')) + '"><button type="button" class="pri" data-v429-calbulk="rate">' + esc(tr('calApplyRate')) + '</button></div>' +
        '<div class="v439CalBulkBtns"><button type="button" data-v429-calbulk="block">' + esc(tr('calBlockBtn')) + '</button><button type="button" data-v429-calbulk="unblock">' + esc(tr('calUnblockBtn')) + '</button><button type="button" data-v429-calbulk="clear">' + esc(tr('calClearRate')) + '</button><button type="button" data-v429-calbulk="cancel">' + esc(tr('cancel')) + '</button></div></div>';
    }
    h += '</div>';
    return h;
  }
  function applyCalBulk(kind) {
    var s = state(); var typeId = String(UI.calSelType || ''); var ty = typeById(s, typeId); if (!ty) return false;
    var dates = calSelDates(); if (!dates.length) return false;
    if (kind === 'rate') {
      var inp = el('v439CalRateVal'); var v = Math.max(0, Math.round(num(inp ? inp.value : 0)));
      if (!(v > 0)) { toast(tr('calSetRate')); return false; }
      if (!ty.dateRates) ty.dateRates = {};
      for (var i = 0; i < dates.length; i++) ty.dateRates[dates[i]] = v;
      toast(typeNameL(ty, lang()) + ' · ' + dates.length + ' · ' + comma(v) + ' ' + cur());
    } else if (kind === 'block') {
      if (!ty.dateBlocked) ty.dateBlocked = {};
      for (var b = 0; b < dates.length; b++) ty.dateBlocked[dates[b]] = 1;
      toast(tr('calBlockBtn') + ' · ' + dates.length);
    } else if (kind === 'unblock') {
      if (ty.dateBlocked) for (var u = 0; u < dates.length; u++) { delete ty.dateBlocked[dates[u]]; }
      toast(tr('calUnblockBtn') + ' · ' + dates.length);
    } else if (kind === 'clear') {
      if (ty.dateRates) for (var c = 0; c < dates.length; c++) { delete ty.dateRates[dates[c]]; }
      toast(tr('calClearRate') + ' · ' + dates.length);
    }
    UI.calSel = null; UI.calSelType = '';
    save(); renderOverlay(); return true;
  }
  function calNav(dir) {
    if (dir === 'today') UI.calAnchor = todayStr();
    else if (dir === 'prev') UI.calAnchor = addDaysStr(calAnchor(), -7);
    else if (dir === 'next') UI.calAnchor = addDaysStr(calAnchor(), 7);
    else return false;
    renderOverlay(); return true;
  }
  function openReg(roomId, date) {
    var s = state(); var r = roomById(s, roomId); if (!r) return false;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(date || ''))) date = todayStr();
    UI.reg = { roomId: String(roomId), date: String(date), guest: '', nights: 1, source: (date === todayStr() ? 'walkin' : 'phone'), options: [] };
    UI.rmenu = ''; UI.input = null; UI.confirm = null;
    renderDlg(); return true;
  }
  function regQuote(s) {
    var rg = UI.reg; if (!rg) return { total: 0, roomTotal: 0, optionTotal: 0 };
    var r = roomById(s, rg.roomId); if (!r) return { total: 0, roomTotal: 0, optionTotal: 0 };
    return quote(r.typeId, rg.date, rg.nights, rg.options, s);
  }
  function saveReg() {
    var s = state(); var rg = UI.reg; if (!rg) return false;
    var room = roomById(s, rg.roomId); if (!room) return false;
    var nights = Math.max(1, Math.min(30, Math.round(num(rg.nights) || 1)));
    var roomType = typeById(s, room.typeId);
    for (var i = 0; i < nights; i++) {
      var d = addDaysStr(rg.date, i);
      if (typeBlocked(roomType, d) || bookingOn(s, room.id, d)) { toast(tr('overlap')); return false; }
    }
    var today = todayStr();
    var st = (rg.source === 'walkin' && rg.date === today) ? 'in' : 'reserved';
    var q = quote(room.typeId, rg.date, nights, rg.options, s);
    var b = newBooking(s, { roomId: room.id, guest: trimStr(rg.guest) || tr('guestDefault'), checkIn: rg.date, nights: nights, options: (rg.options || []).slice(), memo: '', source: rg.source, status: st, roomTotal: q.roomTotal, optionTotal: q.optionTotal, total: q.total });
    if (st === 'in') { room.status = 'occupied'; room.bookingId = b.id; room.guest = b.guest; room.options = b.options.slice(); }
    save(); UI.reg = null; renderDlg(); renderOverlay(); toast(tr('regDone'));
    return b;
  }

  /* =====================================================================
     ③ 성수기 · 주말 요금 규칙 & 추가 옵션
     ===================================================================== */
  function wkPrevText(s) {
    var t = s.types[0]; if (!t) return '';
    var d = nextFridayStr(); var r = nightRateFor(s, t, d);
    return typeNameL(t, lang()) + ' · ' + mdStr(d) + '(' + wdName(d) + ') · ' + money(r.rate);
  }
  function peakPrevText(s, p) {
    var t = s.types[0]; if (!t || !p || !p.from) return '';
    var dd = /^\d{4}-\d{2}-\d{2}$/.test(String(p.from)) ? String(p.from) : todayStr();
    var r = nightRateFor(s, t, dd);
    return typeNameL(t, lang()) + ' · ' + mdStr(dd) + ' · ' + money(r.rate) + (p.mode === 'pct' ? (' · ' + tr('modePct')) : (' · ' + tr('modeFixed')));
  }
  function ratesHtml(s) {
    var h = '<div id="v429Rates">';
    h += '<div class="v429SecT">' + esc(tr('rateTitle')) + '</div>';
    for (var i = 0; i < s.types.length; i++) {
      var t = s.types[i]; if (!t) continue;
      h += '<div class="v429TypeRow"><b>' + esc(typeNameL(t, lang())) + '</b><input type="number" class="v429Inp v429Pr" data-v429-trate="' + esc(t.id) + '" value="' + esc(String(num(t.rate))) + '" min="0" step="50" inputmode="numeric" aria-label="' + esc(typeNameL(t, lang()) + ' ' + tr('baseRate')) + '"><span>' + esc(cur()) + '</span></div>';
    }
    h += '<div class="v429SecT">' + esc(tr('weekendTitle')) + '</div>';
    h += '<div class="v429WkRow">' +
      '<button type="button" class="v429Mode' + (s.weekend.mode === 'pct' ? ' on' : '') + '" data-v429-wkmode="pct" aria-pressed="' + (s.weekend.mode === 'pct' ? 'true' : 'false') + '">' + esc(tr('modePct')) + '</button>' +
      '<button type="button" class="v429Mode' + (s.weekend.mode === 'fixed' ? ' on' : '') + '" data-v429-wkmode="fixed" aria-pressed="' + (s.weekend.mode === 'fixed' ? 'true' : 'false') + '">' + esc(tr('modeFixed')) + '</button>' +
      '<input type="number" class="v429Inp v429Pr" id="v429WkVal" value="' + esc(String(num(ruleVal(s.weekend)))) + '" min="0" step="1" inputmode="numeric" aria-label="' + esc(tr('weekendTitle')) + '">' +
      '<span id="v429WkUnit">' + esc(s.weekend.mode === 'pct' ? '%' : cur()) + '</span></div>';
    h += '<div class="v429Prev" id="v429WkPrev">' + esc(wkPrevText(s)) + '</div>';
    h += '<div class="v429SecT">' + esc(tr('peakTitle')) + '</div>';
    for (var k = 0; k < s.peaks.length; k++) {
      var p = s.peaks[k]; if (!p) continue;
      h += '<div class="v429PeakRow" data-v429-peak="' + esc(p.id) + '">' +
        '<input type="text" class="v429Inp v429PName" data-v429-pname="' + esc(p.id) + '" value="' + esc(p.name || '') + '" maxlength="20" placeholder="' + esc(tr('peakNamePh')) + '" aria-label="' + esc(tr('peakNamePh')) + '">' +
        '<input type="date" class="v429Inp v429PDate" data-v429-pfrom="' + esc(p.id) + '" value="' + esc(p.from || '') + '" aria-label="' + esc(tr('fromL')) + '">' +
        '<input type="date" class="v429Inp v429PDate" data-v429-pto="' + esc(p.id) + '" value="' + esc(p.to || '') + '" aria-label="' + esc(tr('toL')) + '">' +
        '<button type="button" class="v429Mode' + (p.mode === 'pct' ? ' on' : '') + '" data-v429-pmode="' + esc(p.id + '|pct') + '" aria-pressed="' + (p.mode === 'pct' ? 'true' : 'false') + '">' + esc(tr('modePct')) + '</button>' +
        '<button type="button" class="v429Mode' + (p.mode === 'fixed' ? ' on' : '') + '" data-v429-pmode="' + esc(p.id + '|fixed') + '" aria-pressed="' + (p.mode === 'fixed' ? 'true' : 'false') + '">' + esc(tr('modeFixed')) + '</button>' +
        '<input type="number" class="v429Inp v429Pr" data-v429-pval="' + esc(p.id) + '" value="' + esc(String(num(ruleVal(p)))) + '" min="0" step="1" inputmode="numeric" aria-label="' + esc(tr('peakTitle')) + '">' +
        '<span class="v429PUnit">' + esc(p.mode === 'pct' ? '%' : cur()) + '</span>' +
        '<button type="button" class="v429XSm" data-v429-pdel="' + esc(p.id) + '" aria-label="' + esc(tr('del')) + '">✕</button>' +
        '<div class="v429Prev" id="v429PeakPrev_' + esc(p.id) + '">' + esc(peakPrevText(s, p)) + '</div>' +
        '</div>';
    }
    h += '<button type="button" class="v429AddSm" id="v429PeakAdd" data-v429-padd="1">' + esc(tr('addPeak')) + '</button>';
    h += '<div class="v429SecT">' + esc(tr('optTitle')) + '</div>';
    for (var q = 0; q < s.options.length; q++) {
      var o = s.options[q]; if (!o) continue;
      h += '<div class="v429OptRow" data-v429-optrow="' + esc(o.id) + '">' +
        '<input type="text" class="v429Inp v429OName" data-v429-oname="' + esc(o.id) + '" value="' + esc(o.name || '') + '" maxlength="24" placeholder="' + esc(tr('optNamePh')) + '" aria-label="' + esc(tr('optNamePh')) + '">' +
        '<input type="number" class="v429Inp v429Pr" data-v429-oprice="' + esc(o.id) + '" value="' + esc(String(num(o.price))) + '" min="0" step="10" inputmode="numeric" aria-label="' + esc(tr('optPricePh')) + '">' +
        '<span class="v429PUnit">' + esc(cur()) + '</span>' +
        '<button type="button" class="v429XSm" data-v429-odel="' + esc(o.id) + '" aria-label="' + esc(tr('del')) + '">✕</button></div>';
    }
    h += '<button type="button" class="v429AddSm" id="v429OptAdd" data-v429-oadd="1">' + esc(tr('addOpt')) + '</button>';
    h += '<div class="v429SaveRow"><button type="button" id="v429RateSave" data-v429-ratesave="1">' + esc(tr('saveRates')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function refreshRatePrev() {
    var s = state();
    var e1 = el('v429WkPrev'); if (e1) e1.textContent = wkPrevText(s);
    for (var i = 0; i < s.peaks.length; i++) {
      var p = s.peaks[i]; if (!p) continue;
      var e2 = el('v429PeakPrev_' + p.id); if (e2) e2.textContent = peakPrevText(s, p);
      var row = qs('[data-v429-peak="' + p.id + '"] .v429PUnit'); if (row) row.textContent = p.mode === 'pct' ? '%' : cur();
    }
    var wu = el('v429WkUnit'); if (wu) wu.textContent = s.weekend.mode === 'pct' ? '%' : cur();
  }
  function addPeak() {
    var s = state(); var t = todayStr();
    var p = { id: uid('pk'), name: tr('newPeak'), from: t, to: addDaysStr(t, 2), mode: 'pct', pct: 20, fixed: 0 };
    s.peaks.push(p); save(); renderOverlay(); return p;
  }

  /* =====================================================================
     ④ 손님용 체크인 안내 / QR 예약 요약 미리보기
     ===================================================================== */
  function hotelUrl(sid, tid) {
    return 'https://june-bee-ai.junseongwon544.workers.dev/hotel?shop=' + encodeURIComponent(String(sid || '')) + '&type=' + encodeURIComponent(String(tid || ''));
  }
  function qrResolve(s) {
    var t = typeById(s, UI.qrType) || s.types[0] || null;
    if (t) UI.qrType = String(t.id);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(UI.qrDate || ''))) UI.qrDate = todayStr();
    UI.qrNights = Math.max(1, Math.min(30, Math.round(num(UI.qrNights) || 1)));
    return { type: t, date: UI.qrDate, nights: UI.qrNights };
  }
  function qrQuoteText(s) {
    var r = qrResolve(s); if (!r.type) return '';
    var q = quote(r.type.id, r.date, r.nights, [], s);
    return typeNameL(r.type, lang()) + ' · ' + mdStr(r.date) + ' → ' + mdStr(addDaysStr(r.date, r.nights)) + ' · ' + tr('nightsN', { n: r.nights }) + ' · ' + money(q.total);
  }
  function qrHtml(s) {
    var r = qrResolve(s);
    var h = '<div id="v429Qr" class="v429QrWrap">';
    h += '<div class="v429QLab">' + esc(tr('qrType')) + '</div>';
    h += '<select id="v429QrType" class="v429QrSel" aria-label="' + esc(tr('qrType')) + '">';
    for (var i = 0; i < s.types.length; i++) {
      var t = s.types[i];
      h += '<option value="' + esc(t.id) + '"' + (r.type && String(t.id) === String(r.type.id) ? ' selected' : '') + '>' + esc(typeNameL(t, lang()) + ' · ' + money(t.rate)) + '</option>';
    }
    h += '</select>';
    h += '<div class="v429QrRow"><div><div class="v429QLab">' + esc(tr('qrDate')) + '</div><input type="date" id="v429QrDate" class="v429QrInp" value="' + esc(r.date) + '" aria-label="' + esc(tr('qrDate')) + '"></div>' +
      '<div><div class="v429QLab">' + esc(tr('gNights')) + '</div><input type="number" id="v429QrNights" class="v429QrInp" value="' + esc(String(r.nights)) + '" min="1" max="30" inputmode="numeric" aria-label="' + esc(tr('gNights')) + '"></div></div>';
    h += '<div class="v429Prev" id="v429QrQuote">' + esc(qrQuoteText(s)) + '</div>';
    h += '<button type="button" id="v429QrPreview" data-v429-qrprev="1">' + esc(tr('preview')) + '</button>';
    h += '<div class="v429QrBox"><small>' + esc(tr('qrLink')) + '</small><code id="v429QrUrl">' + esc(hotelUrl(shopId(), r.type ? r.type.id : '')) + '</code><button type="button" id="v429QrCopy" data-v429-qrcopy="1">' + esc(tr('copy')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function refreshQr() {
    var s = state();
    var e1 = el('v429QrQuote'); if (e1) e1.textContent = qrQuoteText(s);
    var e2 = el('v429QrUrl'); if (e2 && UI.qrType) e2.textContent = hotelUrl(shopId(), UI.qrType);
  }
  function copyQrUrl() {
    var c = el('v429QrUrl'); var txt = c ? String(c.textContent || '') : '';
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
      h += '<button type="button" class="v429GLang' + (G.lang === l ? ' on' : '') + '" data-v429-glang="' + l + '" aria-pressed="' + (G.lang === l ? 'true' : 'false') + '">' + esc(names[l]) + '</button>';
    }
    return h;
  }
  function renderGuest() {
    var d = ensureGuest(); if (!d) return;
    if (!G.open) { d.hidden = true; return; }
    var l = G.lang || 'ko';
    var s = state();
    var type = typeById(s, G.typeId) || s.types[0];
    if (!type) { d.hidden = true; return; }
    G.typeId = String(type.id);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(G.date || ''))) G.date = todayStr();
    G.nights = Math.max(1, Math.min(30, Math.round(num(G.nights) || 1)));
    var q = quote(type.id, G.date, G.nights, G.opts, s);
    var shop = shopObj();
    var sc = 0; try { if (el('v429GBody')) sc = el('v429GBody').scrollTop; } catch (e0) { }
    var h = '<div class="v429GCard" role="dialog" aria-modal="true" aria-label="' + esc(trl('gTitle', l)) + '">';
    h += '<div class="v429GHead"><div class="v429GShop"><b>' + esc(String(shop.name || '')) + '</b><span>' + esc(trl('gTitle', l)) + '</span></div><button type="button" id="v429GuestClose" aria-label="' + esc(trl('close', l)) + '">✕</button></div>';
    h += '<div class="v429GLangs" role="tablist" aria-label="Language">' + guestLangPills() + '</div>';
    h += '<div class="v429GBody" id="v429GBody">';
    if (G.done) h += '<div class="v429GDone" id="v429GDone">' + esc(trl('gDone', l)) + '</div>';
    h += '<div class="v429GField"><label for="v429GDate">' + esc(trl('gCheckIn', l)) + '</label><input type="date" id="v429GDate" value="' + esc(G.date) + '"></div>';
    h += '<div class="v429GField"><label>' + esc(trl('gNights', l)) + '</label><div class="v429GStepper"><button type="button" id="v429GNMinus" aria-label="-">−</button><b id="v429GNights">' + esc(trl('nightsN', l, { n: G.nights })) + '</b><button type="button" id="v429GNPlus" aria-label="+">+</button></div></div>';
    h += '<div class="v429GSecT">' + esc(trl('gTypes', l)) + '</div><div class="v429GTypes">';
    for (var i = 0; i < s.types.length; i++) {
      var t = s.types[i]; var nr = nightRateFor(s, t, G.date); var on = String(t.id) === String(G.typeId);
      var tg = trl(nr.kind === 'peak' ? 'peakTag' : nr.kind === 'weekend' ? 'weekendTag' : 'baseTag', l);
      h += '<button type="button" class="v429GType' + (on ? ' on' : '') + '" data-v429-gtype="' + esc(t.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '"><b>' + esc(typeNameL(t, l)) + '</b><span>' + esc(trl('unitNight', l) + ' ' + money(nr.rate)) + '</span><em class="v429Tag-' + esc(nr.kind) + '">' + esc(tg) + '</em></button>';
    }
    h += '</div>';
    h += '<div class="v429GSecT">' + esc(trl('gOptions', l)) + '</div><div class="v429GOpts">';
    for (var k = 0; k < s.options.length; k++) {
      var o = s.options[k]; var on2 = G.opts.indexOf(String(o.id)) >= 0;
      h += '<button type="button" class="v429GOpt' + (on2 ? ' on' : '') + '" data-v429-gopt="' + esc(o.id) + '" aria-pressed="' + (on2 ? 'true' : 'false') + '">' + esc(optNameL(o, l)) + (num(o.price) > 0 ? ('<small> +' + esc(comma(o.price)) + '</small>') : '') + '</button>';
    }
    h += '</div>';
    h += '<div class="v429GField" style="margin-top:10px"><input type="text" id="v429GGuest" maxlength="24" placeholder="' + esc(trl('gGuest', l)) + '" value="' + esc(G.guest) + '" aria-label="' + esc(trl('gGuest', l)) + '"></div>';
    h += '<div class="v429GSum" id="v429GSum"><div class="v429GSumRow"><span>' + esc(trl('roomSum', l) + ' · ' + trl('nightsN', l, { n: G.nights })) + '</span><b>' + esc(money(q.roomTotal)) + '</b></div>';
    if (q.optionTotal > 0) h += '<div class="v429GSumRow"><span>' + esc(trl('optionSum', l)) + '</span><b>' + esc(money(q.optionTotal)) + '</b></div>';
    h += '<div class="v429GSumRow v429GTotalRow"><span>' + esc(trl('total', l)) + '</span><b id="v429GTotal">' + esc(money(q.total)) + '</b></div></div>';
    h += '<div class="v429GFoot"><button type="button" id="v429GBook">' + esc(trl('gBook', l)) + '</button></div>';
    h += '</div></div>';
    d.innerHTML = h; d.hidden = false;
    try { if (sc && el('v429GBody')) el('v429GBody').scrollTop = sc; } catch (e1) { }
  }
  function openGuest(typeId, date, nights) {
    var s = state();
    var t = typeById(s, typeId) || s.types[0]; if (!t) return false;
    G.open = true; G.lang = lang(); G.typeId = String(t.id);
    G.date = /^\d{4}-\d{2}-\d{2}$/.test(String(date || '')) ? String(date) : todayStr();
    G.nights = Math.max(1, Math.min(30, Math.round(num(nights) || 1)));
    G.opts = []; G.guest = ''; G.done = false;
    renderGuest(); return true;
  }
  function closeGuest() { G.open = false; var d = el('v429Guest'); if (d) d.hidden = true; if (UI.open) renderOverlay(); }
  function guestToggleOpt(oid) {
    oid = String(oid || ''); var ix = G.opts.indexOf(oid);
    if (ix >= 0) G.opts.splice(ix, 1); else G.opts.push(oid);
    G.done = false; renderGuest();
  }
  function guestBook() {
    var s = state(); var type = typeById(s, G.typeId); if (!type) return false;
    var q = quote(type.id, G.date, G.nights, G.opts, s);
    var rooms = roomsSorted(s); var pick = null;
    for (var i = 0; i < rooms.length; i++) {
      var r = rooms[i]; if (String(r.typeId) !== String(type.id)) continue;
      var free = true;
      for (var k = 0; k < q.nights; k++) { var dk = addDaysStr(G.date, k); if (typeBlocked(type, dk) || bookingOn(s, r.id, dk)) { free = false; break; } }
      if (free) { pick = r; break; }
    }
    if (!pick) { toast(trl('noRooms', G.lang)); return false; }
    var b = newBooking(s, { roomId: pick.id, guest: trimStr(G.guest) || trl('guestDefault', G.lang), checkIn: G.date, nights: q.nights, options: G.opts.slice(), memo: '', source: 'qr', status: 'reserved', roomTotal: q.roomTotal, optionTotal: q.optionTotal, total: q.total });
    save();
    G.done = true; G.lastId = b.id; G.lastRoom = pick.id; renderGuest();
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
    var prev = 0; try { if (el('v429Body')) prev = el('v429Body').scrollTop; } catch (e1) { }
    var tab = UI.tab; if (['rooms', 'cal', 'rates', 'qr'].indexOf(tab) < 0) tab = 'rooms';
    var h = '<div class="v429Card" id="v429Card" role="dialog" aria-modal="true" aria-label="' + esc(tr('appTitle')) + '">';
    h += '<div class="v429Head"><b>' + esc(tr('appTitle')) + '</b><span id="v429ShopName">' + esc(shopName) + '</span><button type="button" class="v429X" id="v429Close" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    h += '<div class="v429Tabs" role="tablist">' +
      '<button type="button" class="v429Tab' + (tab === 'rooms' ? ' on' : '') + '" data-v429-tab="rooms" role="tab" aria-selected="' + (tab === 'rooms' ? 'true' : 'false') + '">' + esc(tr('tabRooms')) + '</button>' +
      '<button type="button" class="v429Tab' + (tab === 'cal' ? ' on' : '') + '" data-v429-tab="cal" role="tab" aria-selected="' + (tab === 'cal' ? 'true' : 'false') + '">' + esc(tr('tabCal')) + '</button>' +
      '<button type="button" class="v429Tab' + (tab === 'rates' ? ' on' : '') + '" data-v429-tab="rates" role="tab" aria-selected="' + (tab === 'rates' ? 'true' : 'false') + '">' + esc(tr('tabRates')) + '</button>' +
      '<button type="button" class="v429Tab' + (tab === 'qr' ? ' on' : '') + '" data-v429-tab="qr" role="tab" aria-selected="' + (tab === 'qr' ? 'true' : 'false') + '">' + esc(tr('tabQr')) + '</button>' +
      '</div>';
    h += '<div class="v429Body" id="v429Body">';
    if (tab === 'rooms') h += roomsHtml(s);
    else if (tab === 'cal') h += calHtml(s);
    else if (tab === 'rates') h += ratesHtml(s);
    else h += qrHtml(s);
    h += '</div>';
    if (UI.sheetRoom && tab === 'rooms') { var rm = roomById(s, UI.sheetRoom); if (rm) h += roomSheetHtml(s, rm); else UI.sheetRoom = ''; }
    h += '</div>';
    d.innerHTML = h; d.hidden = false;
    if (UI.lastTab === tab) { try { if (el('v429Body')) el('v429Body').scrollTop = prev; } catch (e2) { } }
    UI.lastTab = tab;
  }
  function renderDlg() {
    var d = ensureDlg(); if (!d) return;
    var s = state(); var h = '';
    if (UI.rmenu) {
      var r = roomById(s, UI.rmenu);
      if (!r) { UI.rmenu = ''; d.hidden = true; d.innerHTML = ''; return; }
      var ty = typeById(s, r.typeId);
      h = '<div class="v429DlgCard" id="v429RoomMenu" role="dialog" aria-modal="true" aria-label="' + esc(roomLabel(r)) + '">' +
        '<b>' + esc(roomLabel(r) + ' · ' + (ty ? typeNameL(ty, lang()) : '')) + '</b>' +
        '<button type="button" class="v429RMenuRow" data-v429-rmenu="rename">' + esc(tr('rename')) + '</button>' +
        '<button type="button" class="v429RMenuRow" data-v429-rmenu="type">' + esc(tr('setType')) + '</button>' +
        '<button type="button" class="v429RMenuRow" data-v429-rmenu="cap">' + esc(tr('setCap')) + '</button>' +
        '<button type="button" class="v429RMenuRow danger" data-v429-rmenu="del">' + esc(tr('del')) + '</button>' +
        '<button type="button" class="v429RMenuRow" data-v429-rmenu="cancel">' + esc(tr('cancel')) + '</button>' +
        '</div>';
    } else if (UI.input && UI.input.mode === 'type') {
      var rt = roomById(s, UI.input.roomId);
      if (!rt) { UI.input = null; d.hidden = true; d.innerHTML = ''; return; }
      h = '<div class="v429DlgCard" id="v429Input" role="dialog" aria-modal="true" aria-label="' + esc(tr('setType')) + '">' +
        '<b>' + esc(tr('setType') + ' · ' + roomLabel(rt)) + '</b>' +
        '<select id="v429TypeSel" aria-label="' + esc(tr('setType')) + '">';
      for (var i = 0; i < s.types.length; i++) {
        var tt = s.types[i];
        h += '<option value="' + esc(tt.id) + '"' + (String(tt.id) === String(rt.typeId) ? ' selected' : '') + '>' + esc(typeNameL(tt, lang())) + '</option>';
      }
      h += '</select><div class="v429DlgActs"><button type="button" id="v429InputCancel" data-v429-inputcancel="1">' + esc(tr('cancel')) + '</button><button type="button" class="pri" id="v429InputSave" data-v429-inputsave="1">' + esc(tr('save')) + '</button></div></div>';
    } else if (UI.input) {
      var r2 = roomById(s, UI.input.roomId);
      if (!r2) { UI.input = null; d.hidden = true; d.innerHTML = ''; return; }
      var isCap = UI.input.mode === 'cap';
      var val = isCap ? String(r2.cap) : String(r2.name || '');
      h = '<div class="v429DlgCard" id="v429Input" role="dialog" aria-modal="true" aria-label="' + esc(isCap ? tr('setCap') : tr('rename')) + '">' +
        '<b>' + esc((isCap ? tr('setCap') : tr('rename')) + ' · ' + roomLabel(r2)) + '</b>' +
        '<input type="' + (isCap ? 'number' : 'text') + '" id="v429InputVal" value="' + esc(val) + '"' + (isCap ? ' min="1" max="30" inputmode="numeric"' : ' maxlength="20"') + ' aria-label="' + esc(isCap ? tr('setCap') : tr('rename')) + '">' +
        '<div class="v429DlgActs"><button type="button" id="v429InputCancel" data-v429-inputcancel="1">' + esc(tr('cancel')) + '</button><button type="button" class="pri" id="v429InputSave" data-v429-inputsave="1">' + esc(tr('save')) + '</button></div></div>';
    } else if (UI.confirm) {
      var cf = UI.confirm; var ctext = cf.kind === 'delRoom' ? tr('delConfirm') : String(cf.text || '');
      h = '<div class="v429DlgCard" id="v429Confirm" role="dialog" aria-modal="true" aria-label="' + esc(ctext) + '">' +
        '<b>' + esc(ctext) + '</b>' +
        '<div class="v429DlgActs"><button type="button" id="v429ConfirmCancel" data-v429-confirmcancel="1">' + esc(tr('cancel')) + '</button><button type="button" class="danger" id="v429ConfirmOk" data-v429-confirmok="1">' + esc(tr('del')) + '</button></div></div>';
    } else if (UI.reg) {
      var rg = UI.reg; var rr = roomById(s, rg.roomId);
      if (!rr) { UI.reg = null; d.hidden = true; d.innerHTML = ''; return; }
      var q = regQuote(s);
      h = '<div class="v429DlgCard v429RegCard" id="v429Reg" role="dialog" aria-modal="true" aria-label="' + esc(tr('regTitle')) + '">' +
        '<b>' + esc(roomLabel(rr) + ' · ' + mdStr(rg.date) + ' · ' + tr('regTitle')) + '</b>' +
        '<input type="text" id="v429RegGuest" maxlength="24" placeholder="' + esc(tr('guestName')) + '" value="' + esc(rg.guest) + '" aria-label="' + esc(tr('guestName')) + '">' +
        '<div class="v429RegRow"><label for="v429RegNights">' + esc(tr('nightsLabel')) + '</label><input type="number" id="v429RegNights" min="1" max="30" inputmode="numeric" value="' + esc(String(rg.nights)) + '" aria-label="' + esc(tr('nightsLabel')) + '"></div>' +
        '<div class="v429SrcRow"><button type="button" class="v429Mode' + (rg.source === 'walkin' ? ' on' : '') + '" data-v429-src="walkin">' + esc(tr('srcWalkin')) + '</button><button type="button" class="v429Mode' + (rg.source === 'phone' ? ' on' : '') + '" data-v429-src="phone">' + esc(tr('srcPhone')) + '</button></div>' +
        '<div class="v429Opts">';
      for (var oi = 0; oi < s.options.length; oi++) {
        var op = s.options[oi]; var on3 = rg.options.indexOf(String(op.id)) >= 0;
        h += '<button type="button" class="v429OptChip' + (on3 ? ' on' : '') + '" data-v429-ropt="' + esc(op.id) + '" aria-pressed="' + (on3 ? 'true' : 'false') + '">' + esc(optNameL(op, lang())) + (num(op.price) > 0 ? (' +' + esc(comma(op.price))) : '') + '</button>';
      }
      h += '</div>' +
        '<div class="v429RegTotal"><span>' + esc(tr('total') + ' · ' + tr('nightsN', { n: rg.nights })) + '</span><b id="v429RegTotal">' + esc(money(q.total)) + '</b></div>' +
        '<div class="v429DlgActs"><button type="button" id="v429RegCancel">' + esc(tr('cancel')) + '</button><button type="button" class="pri" id="v429RegSave">' + esc(tr('regBtn')) + '</button></div>' +
        '</div>';
    }
    if (!h) { d.hidden = true; d.innerHTML = ''; return; }
    d.innerHTML = h; d.hidden = false;
  }

  /* =====================================================================
     열기/닫기/탭
     ===================================================================== */
  function openOverlay(tab) {
    if (!isHotel()) return false;
    UI.open = true;
    if (tab && ['rooms', 'cal', 'rates', 'qr'].indexOf(tab) >= 0) UI.tab = tab;
    try { ensureOverlay(); } catch (e0) { }
    renderOverlay(); return true;
  }
  function closeOverlay() {
    UI.open = false; UI.sheetRoom = ''; UI.rmenu = ''; UI.input = null; UI.confirm = null; UI.reg = null; UI.typeAdd = false;
    var d = el('v429Hotel'); if (d) d.hidden = true;
    renderDlg();
  }
  function setTab(tab) {
    if (['rooms', 'cal', 'rates', 'qr'].indexOf(tab) < 0) return false;
    UI.tab = tab; UI.sheetRoom = ''; UI.rmenu = ''; UI.input = null; UI.confirm = null; UI.reg = null; UI.typeAdd = false;
    UI.calSel = null; UI.calSelType = ''; UI.bldgAdd = false;
    renderDlg(); renderOverlay(); return true;
  }

  /* =====================================================================
     간편 POS 헤더 런처
     ===================================================================== */
  function enhancePos() {
    var pos = el('v417Pos'); if (!pos) return;
    if (!isHotel()) {
      var ob = el('v429PosOpen'); if (ob && ob.parentNode) ob.parentNode.removeChild(ob);
      return;
    }
    var head = qs('.v417PosHead', pos);
    if (head && !el('v429PosOpen')) {
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v429PosOpen'; b.className = 'v429PosOpen';
      b.textContent = tr('posBtn'); b.setAttribute('aria-label', tr('appTitle'));
      var close = el('v417PosClose');
      if (close && close.parentNode === head) head.insertBefore(b, close); else head.appendChild(b);
    } else if (el('v429PosOpen')) {
      var ob2 = el('v429PosOpen'); if (ob2.textContent !== tr('posBtn')) ob2.textContent = tr('posBtn');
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
      if (tg.closest('#v429Guest')) {
        if (tg.closest('#v429GuestClose')) { stopEv(ev); closeGuest(); return; }
        var lp = tg.closest('[data-v429-glang]');
        if (lp) { stopEv(ev); G.lang = String(lp.getAttribute('data-v429-glang') || 'ko'); renderGuest(); return; }
        var gt = tg.closest('[data-v429-gtype]');
        if (gt) { stopEv(ev); G.typeId = String(gt.getAttribute('data-v429-gtype') || ''); G.done = false; renderGuest(); return; }
        var go = tg.closest('[data-v429-gopt]');
        if (go) { stopEv(ev); guestToggleOpt(go.getAttribute('data-v429-gopt')); return; }
        if (tg.closest('#v429GNMinus')) { stopEv(ev); G.nights = Math.max(1, (Math.round(num(G.nights)) || 1) - 1); G.done = false; renderGuest(); return; }
        if (tg.closest('#v429GNPlus')) { stopEv(ev); G.nights = Math.min(30, (Math.round(num(G.nights)) || 1) + 1); G.done = false; renderGuest(); return; }
        if (tg.closest('#v429GBook')) { stopEv(ev); guestBook(); return; }
        stopEv(ev); return;
      }

      /* ---- 다이얼로그 ---- */
      if (tg.closest('#v429Dlg')) {
        var rm = tg.closest('[data-v429-rmenu]');
        if (rm) {
          stopEv(ev);
          var act = String(rm.getAttribute('data-v429-rmenu') || '');
          var rid = UI.rmenu;
          if (act === 'rename') { UI.rmenu = ''; UI.input = { mode: 'rename', roomId: rid }; renderDlg(); }
          else if (act === 'type') { UI.rmenu = ''; UI.input = { mode: 'type', roomId: rid }; renderDlg(); }
          else if (act === 'cap') { UI.rmenu = ''; UI.input = { mode: 'cap', roomId: rid }; renderDlg(); }
          else if (act === 'del') { UI.rmenu = ''; UI.confirm = { kind: 'delRoom', roomId: rid }; renderDlg(); }
          else { UI.rmenu = ''; renderDlg(); }
          return;
        }
        if (tg.closest('#v429InputSave')) {
          stopEv(ev);
          var s1 = state(); var inp1 = UI.input ? roomById(s1, UI.input.roomId) : null;
          if (inp1 && UI.input) {
            if (UI.input.mode === 'type') {
              var sel = el('v429TypeSel'); var tv = sel ? String(sel.value || '') : '';
              if (typeById(s1, tv)) inp1.typeId = tv;
            } else if (UI.input.mode === 'cap') {
              var vin = el('v429InputVal'); var nv = Math.round(num(vin ? vin.value : 0));
              if (nv < 1) nv = 1; if (nv > 30) nv = 30; inp1.cap = nv;
            } else {
              var vin2 = el('v429InputVal'); inp1.name = trimStr(vin2 ? vin2.value : '').slice(0, 20);
            }
            save();
          }
          UI.input = null; renderDlg(); renderOverlay(); return;
        }
        if (tg.closest('#v429InputCancel') || tg.id === 'v429Dlg') { stopEv(ev); UI.input = null; UI.rmenu = ''; UI.confirm = null; UI.reg = null; renderDlg(); return; }
        if (tg.closest('#v429ConfirmOk')) {
          stopEv(ev);
          var cf = UI.confirm; UI.confirm = null;
          if (cf && cf.kind === 'delRoom') {
            var s2 = state(); var keepT = []; var did = String(cf.roomId || '');
            for (var i = 0; i < s2.rooms.length; i++) if (String(s2.rooms[i].id) !== did) keepT.push(s2.rooms[i]);
            s2.rooms = keepT;
            var keepK = []; for (var k = 0; k < s2.bookings.length; k++) if (String(s2.bookings[k].roomId || '') !== did) keepK.push(s2.bookings[k]);
            s2.bookings = keepK;
            if (String(UI.sheetRoom) === did) UI.sheetRoom = '';
            save();
          }
          renderDlg(); renderOverlay(); return;
        }
        if (tg.closest('#v429ConfirmCancel')) { stopEv(ev); UI.confirm = null; renderDlg(); return; }
        var src = tg.closest('[data-v429-src]');
        if (src) { stopEv(ev); if (UI.reg) { UI.reg.source = String(src.getAttribute('data-v429-src') || 'walkin'); renderDlg(); } return; }
        var ropt = tg.closest('[data-v429-ropt]');
        if (ropt) {
          stopEv(ev);
          if (UI.reg) {
            var oid = String(ropt.getAttribute('data-v429-ropt') || ''); var ix = UI.reg.options.indexOf(oid);
            if (ix >= 0) UI.reg.options.splice(ix, 1); else UI.reg.options.push(oid);
            renderDlg();
          }
          return;
        }
        if (tg.closest('#v429RegSave')) { stopEv(ev); saveReg(); return; }
        if (tg.closest('#v429RegCancel')) { stopEv(ev); UI.reg = null; renderDlg(); return; }
        stopEv(ev); return;
      }

      /* ---- 호텔 오버레이 ---- */
      if (tg.closest('#v429Hotel')) {
        if (tg.closest('#v429Close')) { stopEv(ev); closeOverlay(); return; }
        /* v439 공통 내비게이션·저장 바 */
        var ovb9 = tg.closest('[data-v439-ovback]'); if (ovb9) { stopEv(ev); try { window.jb439.overlay.act('back', 'hotel'); } catch (e439a) { } return; }
        var ovc9 = tg.closest('[data-v439-ovclose]'); if (ovc9) { stopEv(ev); try { window.jb439.overlay.act('close', 'hotel'); } catch (e439b) { } return; }
        var ovs9 = tg.closest('[data-v439-ovsave]'); if (ovs9) { stopEv(ev); try { window.jb439.overlay.act('save', 'hotel'); } catch (e439c) { } return; }
        /* v439: 동 구분 · 객실 타입 스펙/옵션 칩 · 달력 일괄 적용 */
        var bl = tg.closest('[data-v429-bldg]');
        if (bl) { stopEv(ev); UI.bldg = String(bl.getAttribute('data-v429-bldg') || ''); UI.bldgAdd = false; renderOverlay(); return; }
        if (tg.closest('[data-v429-bldgadd]')) { stopEv(ev); UI.bldgAdd = !UI.bldgAdd; renderOverlay(); return; }
        if (tg.closest('[data-v429-bldgok]')) { stopEv(ev); addBuilding(); return; }
        var tc = tg.closest('[data-v439-tchip]');
        if (tc) {
          stopEv(ev); var tcp = String(tc.getAttribute('data-v439-tchip') || '').split('|'); var stc = state(); var tyc = typeById(stc, tcp[0]);
          if (tyc) {
            if (!tyc.chips) tyc.chips = [];
            var ix = tyc.chips.indexOf(tcp[1]); if (ix >= 0) tyc.chips.splice(ix, 1); else tyc.chips.push(tcp[1]);
            save(); renderOverlay();
          }
          return;
        }
        var tfr = tg.closest('[data-v439-tfree]');
        if (tfr) { stopEv(ev); var tfy = typeById(state(), tfr.getAttribute('data-v439-tfree')); if (tfy) { tfy.freeCancel = (tfy.freeCancel === false); save(); renderOverlay(); } return; }
        var tpy = tg.closest('[data-v439-tpay]');
        if (tpy) { stopEv(ev); var tp2 = typeById(state(), tpy.getAttribute('data-v439-tpay')); if (tp2) { tp2.payLater = (tp2.payLater === false); save(); renderOverlay(); } return; }
        var tpd = tg.closest('[data-v439-tphotodel]');
        if (tpd) { stopEv(ev); var tp3 = typeById(state(), tpd.getAttribute('data-v439-tphotodel')); if (tp3) { tp3.photo = ''; save(); renderOverlay(); } return; }
        var cbk = tg.closest('[data-v429-calbulk]');
        if (cbk) { stopEv(ev); applyCalBulk(String(cbk.getAttribute('data-v429-calbulk') || '')); return; }
        var tb = tg.closest('[data-v429-tab]');
        if (tb) { stopEv(ev); setTab(String(tb.getAttribute('data-v429-tab') || 'rooms')); return; }
        var fb = tg.closest('[data-v429-filter]');
        if (fb) { stopEv(ev); var s3 = state(); s3.filter = String(fb.getAttribute('data-v429-filter') || 'all'); save(); UI.typeAdd = false; renderOverlay(); return; }
        if (tg.closest('[data-v429-typeadd]')) { stopEv(ev); UI.typeAdd = !UI.typeAdd; renderOverlay(); return; }
        if (tg.closest('[data-v429-typeok]')) { stopEv(ev); addType(); return; }
        if (tg.closest('[data-v429-addroom]')) { stopEv(ev); addRoom(); return; }
        var tile = tg.closest('[data-v429-room]');
        if (tile) { stopEv(ev); openRoomSheet(String(tile.getAttribute('data-v429-room') || '')); return; }
        if (tg.closest('#v429SheetClose')) { stopEv(ev); UI.sheetRoom = ''; renderOverlay(); return; }
        if (tg.closest('#v429RoomSheetOv') && !tg.closest('#v429RoomSheet')) { stopEv(ev); UI.sheetRoom = ''; renderOverlay(); return; }
        var ssb = tg.closest('[data-v429-setst]');
        if (ssb) { stopEv(ev); setRoomStatus(UI.sheetRoom, String(ssb.getAttribute('data-v429-setst') || 'vacant')); return; }
        var sop = tg.closest('[data-v429-sopt]');
        if (sop) { stopEv(ev); toggleSheetOpt(String(sop.getAttribute('data-v429-sopt') || '')); return; }
        if (tg.closest('[data-v429-ci]')) { stopEv(ev); checkInRoom(UI.sheetRoom); return; }
        if (tg.closest('[data-v429-co]')) { stopEv(ev); checkOutRoom(UI.sheetRoom); return; }
        if (tg.closest('[data-v429-clean]')) { stopEv(ev); cleanRoom(UI.sheetRoom); return; }
        if (tg.closest('[data-v429-extpos]')) { stopEv(ev); extraToPos(); return; }
        var calb = tg.closest('[data-v429-cal]');
        if (calb) { stopEv(ev); calNav(String(calb.getAttribute('data-v429-cal') || '')); return; }
        var bar = tg.closest('[data-v429-bar]');
        if (bar) { stopEv(ev); openRoomSheet(String(bar.getAttribute('data-v429-barroom') || '')); return; }
        var cell = tg.closest('[data-v429-cell]');
        if (cell) { stopEv(ev); var cp = String(cell.getAttribute('data-v429-cell') || '').split('|'); openReg(cp[0], cp[1]); return; }
        var wm = tg.closest('[data-v429-wkmode]');
        if (wm) { stopEv(ev); var s4 = state(); s4.weekend.mode = String(wm.getAttribute('data-v429-wkmode') || 'pct') === 'fixed' ? 'fixed' : 'pct'; save(); renderOverlay(); return; }
        var pm = tg.closest('[data-v429-pmode]');
        if (pm) {
          stopEv(ev); var pp = String(pm.getAttribute('data-v429-pmode') || '').split('|'); var s5 = state(); var pk5 = peakById(s5, pp[0]);
          if (pk5) { pk5.mode = pp[1] === 'fixed' ? 'fixed' : 'pct'; save(); renderOverlay(); }
          return;
        }
        var pdel = tg.closest('[data-v429-pdel]');
        if (pdel) {
          stopEv(ev); var s6 = state(); var did6 = String(pdel.getAttribute('data-v429-pdel') || ''); var np = [];
          for (var a = 0; a < s6.peaks.length; a++) if (s6.peaks[a] && String(s6.peaks[a].id) !== did6) np.push(s6.peaks[a]);
          s6.peaks = np; save(); renderOverlay(); return;
        }
        if (tg.closest('[data-v429-padd]')) { stopEv(ev); addPeak(); return; }
        var odel = tg.closest('[data-v429-odel]');
        if (odel) {
          stopEv(ev); var s7 = state(); var oid7 = String(odel.getAttribute('data-v429-odel') || ''); var no7 = [];
          for (var b = 0; b < s7.options.length; b++) if (s7.options[b] && String(s7.options[b].id) !== oid7) no7.push(s7.options[b]);
          s7.options = no7;
          for (var c = 0; c < s7.bookings.length; c++) {
            var bk7 = s7.bookings[c]; if (!bk7 || !bk7.options) continue;
            var ko7 = []; for (var d = 0; d < bk7.options.length; d++) if (String(bk7.options[d]) !== oid7) ko7.push(bk7.options[d]);
            bk7.options = ko7;
          }
          save(); renderOverlay(); return;
        }
        if (tg.closest('[data-v429-oadd]')) {
          stopEv(ev); var s8 = state(); s8.options.push({ id: uid('op'), name: tr('newOption'), price: 0 }); save(); renderOverlay(); return;
        }
        if (tg.closest('[data-v429-ratesave]')) { stopEv(ev); save(); refreshRatePrev(); toast(tr('saved')); return; }
        if (tg.closest('#v429QrPreview')) {
          stopEv(ev); var s9 = state(); var qr = qrResolve(s9);
          if (qr.type) openGuest(qr.type.id, qr.date, qr.nights);
          return;
        }
        if (tg.closest('#v429QrCopy')) { stopEv(ev); copyQrUrl(); return; }
        stopEv(ev); return;
      }

      /* ---- POS 헤더 런처 ---- */
      if (tg.closest('#v429PosOpen')) { stopEv(ev); openOverlay('rooms'); return; }
    } catch (e) { }
  }

  function onWinInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var id = String(tg.id || '');

      /* 손님 화면 이름 입력 — 재렌더 없이 상태만 */
      if (id === 'v429GGuest') { G.guest = String(tg.value || '').slice(0, 24); return; }

      /* 객실 시트 */
      if (id === 'v429GuestName') {
        var ss = state(); var r = roomById(ss, UI.sheetRoom); if (!r) return;
        var val = String(tg.value || '').slice(0, 24);
        var b = activeBooking(ss, r);
        if (b && (b.status === 'in' || b.status === 'reserved')) { b.guest = val; r.guest = val; }
        else { r.guest = val; }
        save(); return;
      }
      if (id === 'v429Memo') {
        var sm = state(); var r2 = roomById(sm, UI.sheetRoom); if (!r2) return;
        var mv = String(tg.value || '').slice(0, 80);
        var b2 = activeBooking(sm, r2);
        if (b2 && (b2.status === 'in' || b2.status === 'reserved')) { b2.memo = mv; r2.memo = mv; }
        else { r2.memo = mv; }
        save(); return;
      }

      /* 예약 등록 다이얼로그 */
      if (id === 'v429RegGuest') { if (UI.reg) UI.reg.guest = String(tg.value || '').slice(0, 24); return; }
      if (id === 'v429RegNights') {
        if (UI.reg) {
          UI.reg.nights = Math.max(1, Math.min(30, Math.round(num(tg.value) || 1)));
          var srg = state(); var tot = el('v429RegTotal'); if (tot) tot.textContent = money(regQuote(srg).total);
        }
        return;
      }

      /* QR 탭 */
      if (id === 'v429QrDate') { UI.qrDate = /^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || '')) ? String(tg.value) : UI.qrDate; refreshQr(); return; }
      if (id === 'v429QrNights') { UI.qrNights = Math.max(1, Math.min(30, Math.round(num(tg.value) || 1))); refreshQr(); return; }

      /* v439: 객실 타입 스펙 · 반일 숙박 */
      var s9i = state();
      var ta9 = tg.getAttribute('data-v439-tarea'); if (ta9) { var tya9 = typeById(s9i, ta9); if (tya9) { tya9.area = String(tg.value || '').slice(0, 10); save(); } return; }
      var tca9 = tg.getAttribute('data-v439-tcap'); if (tca9) { var tyb9 = typeById(s9i, tca9); if (tyb9) { tyb9.cap = Math.max(1, Math.min(20, Math.round(num(tg.value) || 2))); save(); } return; }
      var tbe9 = tg.getAttribute('data-v439-tbed'); if (tbe9) { var tyd9 = typeById(s9i, tbe9); if (tyd9) { tyd9.bed = String(tg.value || '').slice(0, 20); save(); } return; }
      var tvi9 = tg.getAttribute('data-v439-tview'); if (tvi9) { var tye9 = typeById(s9i, tvi9); if (tye9) { tye9.view = String(tg.value || '').slice(0, 20); save(); } return; }
      var tbf9 = tg.getAttribute('data-v439-tbfsup'); if (tbf9) { var tyf9 = typeById(s9i, tbf9); if (tyf9) { tyf9.bfSup = Math.max(0, Math.round(num(tg.value))); save(); } return; }
      if (id === 'v439HalfRate') { s9i.halfDay.rate = Math.max(0, Math.round(num(tg.value))); save(); return; }

      /* 요금 · 옵션 */
      var s = state();
      if (id === 'v429WkVal') {
        var v = Math.max(0, Math.round(num(tg.value)));
        if (s.weekend.mode === 'fixed') s.weekend.fixed = v; else s.weekend.pct = v;
        save(); refreshRatePrev(); return;
      }
      var a1 = tg.getAttribute('data-v429-trate');
      if (a1) { var ty1 = typeById(s, a1); if (ty1) { ty1.rate = Math.max(0, Math.round(num(tg.value))); save(); refreshRatePrev(); } return; }
      var a2 = tg.getAttribute('data-v429-pname');
      if (a2) { var p1 = peakById(s, a2); if (p1) { p1.name = String(tg.value || '').slice(0, 20); save(); } return; }
      var a3 = tg.getAttribute('data-v429-pfrom');
      if (a3) { var p2 = peakById(s, a3); if (p2 && /^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) { p2.from = String(tg.value); save(); refreshRatePrev(); } return; }
      var a4 = tg.getAttribute('data-v429-pto');
      if (a4) { var p3 = peakById(s, a4); if (p3 && /^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) { p3.to = String(tg.value); save(); refreshRatePrev(); } return; }
      var a5 = tg.getAttribute('data-v429-pval');
      if (a5) {
        var p4 = peakById(s, a5); if (!p4) return;
        var vv = Math.max(0, Math.round(num(tg.value)));
        if (p4.mode === 'fixed') p4.fixed = vv; else p4.pct = vv;
        save(); refreshRatePrev(); return;
      }
      var a6 = tg.getAttribute('data-v429-oname');
      if (a6) { var o1 = optionById(s, a6); if (o1) { o1.name = String(tg.value || '').slice(0, 24); save(); } return; }
      var a7 = tg.getAttribute('data-v429-oprice');
      if (a7) { var o2 = optionById(s, a7); if (o2) { o2.price = Math.max(0, Math.round(num(tg.value))); save(); } return; }
    } catch (e) { }
  }
  function onWinChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var id = String(tg.id || '');
      /* v439: 달력 총 방 수 · 반일 숙박 · 객실 타입 사진 */
      var ct9 = tg.getAttribute('data-v439-ctotal');
      if (ct9) { var s9c = state(); var ty9c = typeById(s9c, ct9); if (ty9c) { setTypeTotal(s9c, ty9c, tg.value); save(); renderOverlay(); } return; }
      if (id === 'v439HalfOn') { var s9h = state(); s9h.halfDay.on = !!tg.checked; save(); renderOverlay(); return; }
      if (id === 'v439HalfHours') { var s9u = state(); s9u.halfDay.hours = (Number(tg.value) === 6) ? 6 : 4; save(); renderOverlay(); return; }
      if (id === 'v439TypePhotoIn') {
        var tid9 = String(tg.getAttribute('data-v439-tphoto') || ''); var f9 = (tg.files && tg.files[0]) ? tg.files[0] : null;
        if (f9 && tid9 && typeof FileReader !== 'undefined') {
          var fr9 = new FileReader();
          fr9.onload = function () {
            try {
              var img9 = new Image();
              img9.onload = function () {
                try {
                  var cw9 = img9.width, ch9 = img9.height; var mx9 = 520; var sc9 = Math.min(1, mx9 / Math.max(cw9, ch9));
                  var cv9 = document.createElement('canvas'); cv9.width = Math.max(1, Math.round(cw9 * sc9)); cv9.height = Math.max(1, Math.round(ch9 * sc9));
                  var cx9 = cv9.getContext('2d'); cx9.drawImage(img9, 0, 0, cv9.width, cv9.height);
                  var data9 = ''; try { data9 = cv9.toDataURL('image/jpeg', 0.72); } catch (eC9) { data9 = String(fr9.result || ''); }
                  var s9p = state(); var ty9p = typeById(s9p, tid9); if (ty9p) { ty9p.photo = data9; save(); renderOverlay(); }
                } catch (eD9) { }
              };
              img9.onerror = function () { try { var s9e = state(); var ty9e = typeById(s9e, tid9); if (ty9e) { ty9e.photo = String(fr9.result || ''); save(); renderOverlay(); } } catch (eE9) { } };
              img9.src = String(fr9.result || '');
            } catch (eF9) { }
          };
          fr9.readAsDataURL(f9);
        }
        return;
      }
      if (id === 'v429QrType') { var s = state(); if (typeById(s, String(tg.value || ''))) UI.qrType = String(tg.value); refreshQr(); return; }
      if (id === 'v429QrDate') { if (/^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) UI.qrDate = String(tg.value); refreshQr(); return; }
      if (id === 'v429QrNights') { UI.qrNights = Math.max(1, Math.min(30, Math.round(num(tg.value) || 1))); refreshQr(); return; }
      if (id === 'v429GDate') { if (/^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) G.date = String(tg.value); G.done = false; renderGuest(); return; }
      var a3 = tg.getAttribute('data-v429-pfrom');
      if (a3) { var st1 = state(); var p2 = peakById(st1, a3); if (p2 && /^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) { p2.from = String(tg.value); save(); refreshRatePrev(); } return; }
      var a4 = tg.getAttribute('data-v429-pto');
      if (a4) { var st2 = state(); var p3 = peakById(st2, a4); if (p3 && /^\d{4}-\d{2}-\d{2}$/.test(String(tg.value || ''))) { p3.to = String(tg.value); save(); refreshRatePrev(); } return; }
    } catch (e) { }
  }

  /* 롱프레스 — 터치 520ms / 우클릭(contextmenu) */
  var LP = { timer: 0, id: '' };
  function lpClear() { if (LP.timer) { try { clearTimeout(LP.timer); } catch (e) { } LP.timer = 0; } }
  function lpStart(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var tile = tg.closest('#v429Hotel [data-v429-room]'); if (!tile) return;
      if (!UI.open || UI.tab !== 'rooms') return;
      var id = String(tile.getAttribute('data-v429-room') || ''); if (!id) return;
      lpClear(); LP.id = id;
      LP.timer = setTimeout(function () { LP.timer = 0; openRoomMenu(id); }, 520);
    } catch (e) { }
  }
  function onContext(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var tile = tg.closest('#v429Hotel [data-v429-room]');
      if (tile) {
        ev.preventDefault(); lpClear();
        openRoomMenu(String(tile.getAttribute('data-v429-room') || ''));
      }
    } catch (e) { }
  }

  /* =====================================================================
     주기 동기화
     ===================================================================== */
  function tick() {
    try {
      if (!isHotel() && (UI.open || G.open)) { closeGuest(); closeOverlay(); }
      enhancePos();
      var sid = shopId();
      if (sid !== LAST_SID) { LAST_SID = sid; UI.sheetRoom = ''; UI.qrType = ''; UI.qrDate = ''; UI.reg = null; }
    } catch (e) { }
  }

  /* =====================================================================
     API
     ===================================================================== */
  window.jb429Hotel = {
    version: VERSION, L7: L7.slice(), T: T, LS: LS,
    lang: lang, t: function (k, vars) { return tr(k, vars); },
    isHotel: isHotel, isHotelFor: function (sid) { return isHotelCat(rawCategory(sid)); },
    setForce: function (on) { FORCE_ON = !!on; try { enhancePos(); } catch (e) { } return FORCE_ON; },
    forceOn: function () { return FORCE_ON; },
    shopId: shopId, cat: rawCategory, theme: themeColor, cur: cur,
    state: state, save: save, reset: resetState, storeKey: LS,
    open: openOverlay, close: closeOverlay, isOpen: function () { return !!UI.open; }, setTab: setTab, tab: function () { return UI.tab; },
    render: renderOverlay,
    rooms: {
      all: function () { return roomsSorted(state()); }, filtered: function () { return roomsFiltered(state()); },
      label: roomLabel, add: addRoom, setStatus: setRoomStatus, open: openRoomSheet, menu: openRoomMenu,
      checkIn: checkInRoom, checkOut: checkOutRoom, clean: cleanRoom, sheet: function () { return UI.sheetRoom; }, activeBooking: function (rid) { return activeBooking(state(), roomById(state(), rid)); }
    },
    types: {
      all: function () { return state().types.slice(); }, add: addType, label: function (t) { return typeNameL(t, lang()); }
    },
    calendar: {
      week: weekDays, anchor: calAnchor, nav: calNav, remaining: function (d) { return remainingFor(state(), d || todayStr()); },
      openReg: function (rid, date) { UI.tab = 'cal'; renderOverlay(); return openReg(rid, date); },
      /* v439: 타입별 총 방 수·날짜별 잔여·마감·요금 덮어쓰기·다중 선택 */
      typeTotal: function (tid) { var s = state(); var ty = typeById(s, tid); return ty ? typeTotal(s, ty) : 0; },
      typeRemaining: function (tid, d) { var s = state(); var ty = typeById(s, tid); return ty ? typeRemaining(s, ty, d) : 0; },
      typeBlocked: function (tid, d) { var s = state(); var ty = typeById(s, tid); return ty ? typeBlocked(ty, d) : false; },
      setTotal: function (tid, n) { var s = state(); var ty = typeById(s, tid); if (!ty) return false; setTypeTotal(s, ty, n); save(); renderOverlay(); return true; },
      select: function (tid, a, b) { if (!typeById(state(), tid)) return false; calSelSet(tid, a || b, b || a); if (UI.open && UI.tab === 'cal') renderOverlay(); return true; },
      bulk: function (kind) { return applyCalBulk(String(kind || '')); },
      sel: function () { return { type: UI.calSelType, dates: calSelDates() }; },
      setRate: function (tid, dates, v) { var s = state(); var ty = typeById(s, tid); if (!ty) return false; ty.dateRates = ty.dateRates || {}; for (var i = 0; i < (dates || []).length; i++) ty.dateRates[dates[i]] = Math.max(0, Math.round(num(v))); save(); renderOverlay(); return true; },
      block: function (tid, dates, on) { var s = state(); var ty = typeById(s, tid); if (!ty) return false; ty.dateBlocked = ty.dateBlocked || {}; for (var i = 0; i < (dates || []).length; i++) { if (on === false) delete ty.dateBlocked[dates[i]]; else ty.dateBlocked[dates[i]] = 1; } save(); renderOverlay(); return true; },
      rateOn: function (tid, d) { var s = state(); var ty = typeById(s, tid); if (!ty || !ty.dateRates) return null; return (ty.dateRates[d] != null) ? Number(ty.dateRates[d]) : null; }
    },
    rates: {
      quote: function (typeId, checkIn, nights, optIds) { return quote(typeId, checkIn, nights, optIds || [], state()); },
      night: function (typeId, date) { var s = state(); var t = typeById(s, typeId); return nightRateFor(s, t, date); },
      types: function () { return state().types.slice(); }, weekend: function () { return state().weekend; }, peaks: function () { return state().peaks.slice(); },
      ruleVal: ruleVal
    },
    options: { all: function () { return state().options.slice(); } },
    /* v439: 건물/동 · 반일 숙박 · 호텔 POS 전용 저장소 */
    buildings: {
      all: function () { return state().buildings.slice(); },
      add: function (name) { var s = state(); var nm = trimStr(name || '').slice(0, 14); if (!nm) return false; if (s.buildings.indexOf(nm) < 0) s.buildings.push(nm); UI.bldg = nm; save(); renderOverlay(); return nm; },
      set: function (name) { UI.bldg = String(name || ''); if (UI.open) renderOverlay(); return UI.bldg; }
    },
    halfDay: {
      get: function () { var h = state().halfDay; return { on: !!h.on, hours: Number(h.hours) || 4, rate: Number(h.rate) || 0 }; },
      set: function (o) { var s = state(); o = o || {}; if (o.on != null) s.halfDay.on = !!o.on; if (o.hours != null) s.halfDay.hours = (Number(o.hours) === 6) ? 6 : 4; if (o.rate != null) s.halfDay.rate = Math.max(0, Math.round(num(o.rate))); save(); if (UI.open) renderOverlay(); return s.halfDay; }
    },
    typeSet: {
      get: function (tid) { var ty = typeById(state(), tid); return ty || null; },
      set: function (tid, o) { var s = state(); var ty = typeById(s, tid); if (!ty) return false; o = o || {}; for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ty[k] = o[k]; save(); if (UI.open) renderOverlay(); return ty; },
      toggleChip: function (tid, k) { var s = state(); var ty = typeById(s, tid); if (!ty) return false; ty.chips = ty.chips || []; var ix = ty.chips.indexOf(k); if (ix >= 0) ty.chips.splice(ix, 1); else ty.chips.push(k); save(); if (UI.open) renderOverlay(); return ty.chips.slice(); }
    },
    posOnly: {
      all: function () { return state().posOnly.slice(); },
      add: function (name, price) { var s = state(); var nm = trimStr(name || '').slice(0, 24); if (!nm) return false; var it = { id: uid('po'), name: nm, price: Math.max(0, Math.round(num(price))) }; s.posOnly.push(it); save(); return it; },
      del: function (id) { var s = state(); var out = []; for (var i = 0; i < s.posOnly.length; i++) if (String(s.posOnly[i].id) !== String(id)) out.push(s.posOnly[i]); s.posOnly = out; save(); return true; }
    },
    bookings: {
      all: function () { return state().bookings.slice(); }, byId: function (id) { return bookingById(state(), id); },
      add: function (o) { var s = state(); var b = newBooking(s, o || {}); save(); renderOverlay(); return b; }
    },
    guest: {
      open: openGuest, close: closeGuest, isOpen: function () { return !!G.open; }, lang: function () { return G.lang; },
      setLang: function (l) { if (L7.indexOf(l) >= 0) { G.lang = l; renderGuest(); } return G.lang; },
      toggleOpt: guestToggleOpt, book: guestBook,
      quote: function () { return quote(G.typeId, G.date, G.nights, G.opts, state()); }
    },
    qr: { url: function (sid, tid) { return hotelUrl(sid || shopId(), tid || ''); }, copy: copyQrUrl },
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
    try { window.addEventListener('pointerdown', onPtrDown, true); } catch (e15) { }
    try { window.addEventListener('pointermove', onPtrMove, false); } catch (e16) { }
    try { window.addEventListener('pointerup', onPtrUp, false); } catch (e17) { }
    try { window.addEventListener('pointercancel', onPtrUp, false); } catch (e18) { }
    try { window.addEventListener('touchstart', lpStart, true); } catch (e4) { }
    try { window.addEventListener('mousedown', function (ev) { if (!ev || ev.button == null || ev.button === 0) lpStart(ev); }, true); } catch (e5) { }
    try { window.addEventListener('touchend', lpClear, true); } catch (e6) { }
    try { window.addEventListener('touchmove', lpClear, true); } catch (e7) { }
    try { window.addEventListener('mouseup', lpClear, true); } catch (e8) { }
    try { window.addEventListener('contextmenu', onContext, true); } catch (e9) { }
    try { wrapRenderPos(); } catch (e10) { }
    try { tick(); } catch (e11) { }
    try { setInterval(tick, 650); } catch (e12) { }
    try { setTimeout(tick, 300); } catch (e13) { }
    try { setTimeout(tick, 1200); } catch (e14) { }
  }
  function wrapRenderPos() {
    try {
      var u = U417(); if (!u || typeof u.renderPos !== 'function' || u.renderPos.__v429w) return;
      var o = u.renderPos;
      var w = function () { var r = o.apply(this, arguments); try { enhancePos(); } catch (e0) { } return r; };
      w.__v429w = true; u.renderPos = w;
    } catch (e) { }
  }

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
