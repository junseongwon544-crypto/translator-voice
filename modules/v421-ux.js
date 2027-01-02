/* =====================================================================
   v421 June bee (1.0.221 / 421) — 9건 통합 · 동기화 · 7개국어 실시간 · 1칸 슬라이드
   ---------------------------------------------------------------------
   · ② 상태 칩 정의 통일(새 요청 · 대기 · 승인 · 종료) + 종료 방 24시간 자동 정리
   · ③ 예약 현황 ↔ BeeChat [가게] 필터·선택·정렬 완전 동기화
        · 예약 현황 칩 클릭 → BeeChat [가게] 같은 상태 칩으로 즉시 자동 전환
        · 예약 카드 클릭 → 그 예약 상태 칩으로 자동 전환 + 해당 방 최상단 + 골드 강조
        · [가게] 나열: 클릭한 방 최상단 → 나머지 예약 시간 오름차순
   · ④ BeeChat [가게] 초컴팩트 3열 노트 카드 격자 — 1호점/2호점 배지 + 품목만
   · ⑦ 예약 현황 지점 칩 줄 끝 [+] (가게 추가 · 사장님 전용) → 안내 → 새 가게 추가
   · ⑧ HoneyWay · POS · BeeChat [가게] · 예약 현황 7개 국어 실시간 동시 재렌더
   · ⑨ 위치·화면별 1칸 슬라이드 (첫 화면 특가 · 커뮤니티 아래 · 여행 비서 아래)
        · 보이는 칸은 딱 1칸 · 그 안에서 여러 장 크로스페이드 자동 전환
        · 오늘의 풍경·음식 감성 컷을 하루씩 섞어 비상업적 여행 감성 유지
   · (긴급) 예약 카드 아코디언 재클릭 접힘 · 펼침 카드/빨간 1 배지 겹침 0px
   · (긴급) 하단 도크 3그룹 space-between 정렬 (1280 가로)
   · ①⑤⑥ POS 기능은 v417-ux.js 내부에, ②③ 은 v389-owner-window.js 와 함께 동작한다
   · ES5 · index.html 무증가 — v347-gems v421-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb421Ux) return;
  var VERSION = 421;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function num(v) { var n = Number(v); return isFinite(n) ? n : 0; }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function W389S() { try { var w = W389(); return (w && w.state) ? w.state() : null; } catch (e) { return null; } }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function U420() { try { return window.jb420Ux || null; } catch (e) { return null; } }
  function U419() { try { return window.jb419Ux || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }

  /* =====================================================================
     ⑧ 통합 i18n 헬퍼 — 7개 국어(ko/en/ja/zh/th/vi/es) 실시간 동시 재렌더
        · localStorage 'ui_lang_v1' 변경을 감지(폴링 + v160ApplyExtraUi 래핑)
        · 한국어 하드코딩 문구(v417 POS · v419 · v420 · v421 · v389 예약 현황 · [가게])를
          DOM 텍스트 노드/속성 단위로 사전 치환한다(원문은 보관 → ko 로 되돌림 가능)
     ===================================================================== */
  var L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LAST_LANG = '';
  function lang421() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e0) { }
    l = l.slice(0, 2).toLowerCase();
    if (l === 'zh') l = 'zh';
    return L7.indexOf(l) >= 0 ? l : 'ko';
  }
  /* [한국어 원문] → 7개 국어 */
  var T421 = {
    '결제': { en: 'Pay', ja: '会計', zh: '结账', th: 'ชำระเงิน', vi: 'Thanh toán', es: 'Pagar', ru:'Платить' },
    '예약': { en: 'Bookings', ja: '予約', zh: '预约', th: 'การจอง', vi: 'Đặt chỗ', es: 'Reservas', ru:'Бронирование' },
    '매출': { en: 'Sales', ja: '売上', zh: '销售', th: 'ยอดขาย', vi: 'Doanh thu', es: 'Ventas', ru:'Продажи' },
    '직접입력': { en: 'Manual', ja: '手入力', zh: '手动输入', th: 'กรอกเอง', vi: 'Nhập tay', es: 'Manual', ru:'Руководство' },
    '메뉴 등록': { en: 'Menu', ja: 'メニュー登録', zh: '菜单管理', th: 'จัดการเมนู', vi: 'Quản lý menu', es: 'Menú', ru:'Меню' },
    '메뉴 추가': { en: 'Add item', ja: 'メニュー追加', zh: '添加菜单', th: 'เพิ่มเมนู', vi: 'Thêm món', es: 'Añadir', ru:'Добавить элемент' },
    '메뉴판 관리': { en: 'Menu editor', ja: 'メニュー管理', zh: '菜单管理', th: 'จัดการเมนู', vi: 'Quản lý thực đơn', es: 'Editor de menú', ru:'Редактор меню' },
    '품절': { en: 'Sold out', ja: '売切', zh: '售罄', th: 'หมด', vi: 'Hết hàng', es: 'Agotado', ru:'Распроданный' },
    '품절 해제': { en: 'In stock', ja: '売切解除', zh: '恢复', th: 'มีอีกครั้ง', vi: 'Còn hàng', es: 'Disponible', ru:'В наличии' },
    '메뉴 내리기(숨김)': { en: 'Hide', ja: '非表示', zh: '下架', th: 'ซ่อน', vi: 'Ẩn', es: 'Ocultar', ru:'Скрывать' },
    '다시 올리기': { en: 'Show again', ja: '再表示', zh: '重新上架', th: 'แสดงอีกครั้ง', vi: 'Hiện lại', es: 'Mostrar', ru:'Показать еще раз' },
    '편집': { en: 'Edit', ja: '編集', zh: '编辑', th: 'แก้ไข', vi: 'Sửa', es: 'Editar', ru:'Редактировать' },
    '삭제': { en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    '리셋': { en: 'Reset', ja: 'リセット', zh: '重置', th: 'รีเซ็ต', vi: 'Đặt lại', es: 'Reiniciar', ru:'Перезагрузить' },
    '팁': { en: 'Tip', ja: 'チップ', zh: '小费', th: 'ทิป', vi: 'Tiền tip', es: 'Propina', ru:'Кончик' },
    '할인': { en: 'Discount', ja: '割引', zh: '折扣', th: 'ส่วนลด', vi: 'Giảm giá', es: 'Descuento', ru:'Скидка' },
    '보류': { en: 'Hold', ja: '保留', zh: '暂存', th: 'พักบิล', vi: 'Tạm giữ', es: 'En espera', ru:'Держать' },
    '보류함': { en: 'Held bills', ja: '保留リスト', zh: '暂存单', th: 'บิลพัก', vi: 'Hóa đơn tạm giữ', es: 'Cuentas en espera', ru:'Удержанные счета' },
    '불러오기': { en: 'Recall', ja: '呼び出し', zh: '调出', th: 'เรียกคืน', vi: 'Gọi lại', es: 'Recuperar', ru:'Отзывать' },
    '적용': { en: 'Apply', ja: '適用', zh: '应用', th: 'ใช้', vi: 'Áp dụng', es: 'Aplicar', ru:'Применять' },
    '할인 없음': { en: 'No discount', ja: '割引なし', zh: '无折扣', th: 'ไม่มีส่วนลด', vi: 'Không giảm', es: 'Sin descuento', ru:'Нет скидки' },
    '팁 없음': { en: 'No tip', ja: 'チップなし', zh: '无小费', th: 'ไม่มีทิป', vi: 'Không tip', es: 'Sin propina', ru:'Нет чаевых' },
    '수량 빼기': { en: 'Decrease', ja: '数量を減らす', zh: '减少', th: 'ลดจำนวน', vi: 'Giảm', es: 'Restar', ru:'Снижаться' },
    '수량 더하기': { en: 'Increase', ja: '数量を増やす', zh: '增加', th: 'เพิ่มจำนวน', vi: 'Tăng', es: 'Sumar', ru:'Увеличивать' },
    '전체': { en: 'All', ja: '全体', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todo', ru:'Все' },
    '새 요청': { en: 'New', ja: '新規', zh: '新请求', th: 'คำขอใหม่', vi: 'Yêu cầu mới', es: 'Nueva', ru:'Новый' },
    '승인': { en: 'Approved', ja: '承認', zh: '已批准', th: 'อนุมัติ', vi: 'Đã duyệt', es: 'Aprobada', ru:'Одобренный' },
    '대기': { en: 'Waiting', ja: '待機', zh: '等待', th: 'รอรับ', vi: 'Đang chờ', es: 'En espera', ru:'Ожидающий' },
    '방문 대기': { en: 'Visiting', ja: '来店待ち', zh: '到店等待', th: 'รอมาใช้บริการ', vi: 'Chờ đến', es: 'Visita hoy', ru:'Посещение' },
    '종료': { en: 'Closed', ja: '終了', zh: '已结束', th: 'สิ้นสุด', vi: 'Đã kết thúc', es: 'Cerradas', ru:'Закрыто' },
    '예약 현황': { en: 'Bookings', ja: '予約状況', zh: '预约现状', th: 'สถานะการจอง', vi: 'Tình trạng đặt chỗ', es: 'Reservas', ru:'Бронирование' },
    '오늘': { en: 'Today', ja: '今日', zh: '今天', th: 'วันนี้', vi: 'Hôm nay', es: 'Hoy', ru:'Сегодня' },
    '달력': { en: 'Calendar', ja: 'カレンダー', zh: '日历', th: 'ปฏิทิน', vi: 'Lịch', es: 'Calendario', ru:'Календарь' },
    '승낙': { en: 'Accept', ja: '承諾', zh: '接受', th: 'ตกลง', vi: 'Chấp nhận', es: 'Aceptar', ru:'Принимать' },
    '거절': { en: 'Decline', ja: '拒否', zh: '拒绝', th: 'ปฏิเสธ', vi: 'Từ chối', es: 'Rechazar', ru:'Отклонить' },
    '대안 제안': { en: 'Suggest', ja: '代替提案', zh: '建议改期', th: 'เสนอเวลาใหม่', vi: 'Đề xuất khác', es: 'Proponer', ru:'Предлагать' },
    '대화': { en: 'Chat', ja: 'チャット', zh: '对话', th: 'แชท', vi: 'Trò chuyện', es: 'Chat', ru:'Чат' },
    '완료': { en: 'Complete', ja: '完了', zh: '完成', th: 'เสร็จสิ้น', vi: 'Hoàn tất', es: 'Completar', ru:'Полный' },
    '대화 보기': { en: 'View chat', ja: 'チャットを見る', zh: '查看对话', th: 'ดูแชท', vi: 'Xem trò chuyện', es: 'Ver chat', ru:'Посмотреть чат' },
    '취소 승인': { en: 'Approve cancel', ja: 'キャンセル承認', zh: '同意取消', th: 'อนุมัติยกเลิก', vi: 'Duyệt hủy', es: 'Aprobar cancelación', ru:'Утвердить отмену' },
    '새 요청 보기': { en: 'View new', ja: '新規を見る', zh: '查看新请求', th: 'ดูคำขอใหม่', vi: 'Xem yêu cầu mới', es: 'Ver nuevas', ru:'Посмотреть новые' },
    '새 요청이 없어요': { en: 'No new requests', ja: '新規リクエストはありません', zh: '没有新请求', th: 'ไม่มีคำขอใหม่', vi: 'Không có yêu cầu mới', es: 'No hay solicitudes nuevas', ru:'Нет новых запросов' },
    '대기 중인 예약이 없어요': { en: 'No bookings waiting', ja: '待機中の予約はありません', zh: '没有等待中的预约', th: 'ไม่มีการจองที่รออยู่', vi: 'Không có đặt chỗ đang chờ', es: 'No hay reservas en espera', ru:'Никаких ожидающих бронирований' },
    '승인된 예약이 없어요': { en: 'No approved bookings', ja: '承認済みの予約はありません', zh: '没有已批准的预约', th: 'ไม่มีการจองที่อนุมัติแล้ว', vi: 'Không có đặt chỗ đã duyệt', es: 'No hay reservas aprobadas', ru:'Нет одобренных бронирований' },
    '종료된 예약이 없어요': { en: 'No closed bookings', ja: '終了した予約はありません', zh: '没有已结束的预约', th: 'ไม่มีการจองที่สิ้นสุด', vi: 'Không có đặt chỗ đã kết thúc', es: 'No hay reservas cerradas', ru:'Нет закрытых бронирований' },
    '아직 들어온 예약이 없어요': { en: 'No bookings yet', ja: 'まだ予約はありません', zh: '还没有预约', th: 'ยังไม่มีการจอง', vi: 'Chưa có đặt chỗ nào', es: 'Aún no hay reservas', ru:'Бронирований пока нет' },
    '예약 현황을 불러오는 중…': { en: 'Loading bookings…', ja: '予約状況を読み込み中…', zh: '正在加载预约…', th: 'กำลังโหลดการจอง…', vi: 'Đang tải đặt chỗ…', es: 'Cargando reservas…', ru:'Загрузка бронирований…' },
    '손님을 고르거나 메뉴를 눌러 담으세요': { en: 'Pick a guest or tap a menu item', ja: 'お客様を選ぶかメニューを押してください', zh: '请选择客人或点击菜单', th: 'เลือกแขกหรือแตะเมนู', vi: 'Chọn khách hoặc chạm món', es: 'Elige un cliente o toca un menú', ru:'Выберите гостя или коснитесь пункта меню' },
    '워크인 손님': { en: 'Walk-in guest', ja: '飛び込み客', zh: '散客', th: 'ลูกค้าwalk-in', vi: 'Khách vãng lai', es: 'Cliente sin reserva', ru:'Гость' },
    '워크인 모드': { en: 'Walk-in mode', ja: '飛び込みモード', zh: '散客模式', th: 'โหมดwalk-in', vi: 'Chế độ khách lẻ', es: 'Modo sin reserva', ru:'Режим прохода' },
    '예약 손님': { en: 'Booked guest', ja: '予約客', zh: '预约客人', th: 'ลูกค้าที่จอง', vi: 'Khách đã đặt', es: 'Cliente con reserva', ru:'Забронированный гость' },
    '예약 연동': { en: 'Linked', ja: '予約連動', zh: '已关联预约', th: 'เชื่อมการจอง', vi: 'Đã liên kết', es: 'Vinculado', ru:'Связано' },
    '메모': { en: 'Memo', ja: 'メモ', zh: '备注', th: 'บันทึก', vi: 'Ghi chú', es: 'Nota', ru:'Памятка' },
    '금액 입력': { en: 'Enter amount', ja: '金額入力', zh: '输入金额', th: 'กรอกจำนวนเงิน', vi: 'Nhập số tiền', es: 'Ingresar monto', ru:'Введите сумму' },
    '영수증': { en: 'Receipt', ja: 'レシート', zh: '收据', th: 'ใบเสร็จ', vi: 'Hóa đơn', es: 'Recibo', ru:'Квитанция' },
    '닫기': { en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    '현금': { en: 'Cash', ja: '現金', zh: '现金', th: 'เงินสด', vi: 'Tiền mặt', es: 'Efectivo', ru:'Наличные' },
    '카드': { en: 'Card', ja: 'カード', zh: '银行卡', th: 'บัตร', vi: 'Thẻ', es: 'Tarjeta', ru:'Карта' },
    '결제 완료': { en: 'Paid', ja: '支払済', zh: '已支付', th: 'ชำระแล้ว', vi: 'Đã thanh toán', es: 'Pagado', ru:'Оплаченный' },
    '결제 전': { en: 'Unpaid', ja: '未払い', zh: '未支付', th: 'ยังไม่ชำระ', vi: 'Chưa thanh toán', es: 'Sin pagar', ru:'Неоплачиваемый' },
    '결제 취소': { en: 'Refund', ja: '支払取消', zh: '取消支付', th: 'ยกเลิกชำระ', vi: 'Hủy thanh toán', es: 'Anular pago', ru:'Возвращать деньги' },
    '오늘 매출': { en: 'Sales today', ja: '本日の売上', zh: '今日销售', th: 'ยอดขายวันนี้', vi: 'Doanh thu hôm nay', es: 'Ventas de hoy', ru:'Продажи сегодня' },
    '오늘 건수': { en: 'Count today', ja: '本日の件数', zh: '今日笔数', th: 'จำนวนวันนี้', vi: 'Số lượt hôm nay', es: 'Cantidad hoy', ru:'Посчитайте сегодня' },
    '오늘 시간표가 아직 없어요': { en: 'No schedule for today yet', ja: '本日の時間割はまだありません', zh: '今天还没有时间表', th: 'ยังไม่มีตารางวันนี้', vi: 'Hôm nay chưa có khung giờ', es: 'Aún no hay horario para hoy', ru:'Расписания на сегодня пока нет' },
    '워크인 현장 손님': { en: 'Walk-in guest', ja: '飛び込みの客', zh: '现场散客', th: 'ลูกค้าwalk-inหน้าร้าน', vi: 'Khách vãng lai', es: 'Cliente sin reserva', ru:'Гость' },
    '빈 시간대 1탭 접수': { en: 'One tap on a free slot', ja: '空き枠を1タップ受付', zh: '点一下空位即可登记', th: 'แตะช่องว่างเพื่อรับ', vi: 'Chạm chỗ trống để nhận', es: 'Un toque en un hueco libre', ru:'Одно нажатие на свободный слот' },
    '전화·워크인 예약 등록': { en: 'Phone / walk-in booking', ja: '電話・飛び込み予約登録', zh: '电话·到店预约登记', th: 'ลงทะเบียนจองทางโทรศัพท์', vi: 'Đặt chỗ qua điện thoại', es: 'Reserva por teléfono', ru:'Телефон/бронь при входе' },
    '예약 등록': { en: 'Add booking', ja: '予約を登録', zh: '登记预约', th: 'บันทึกการจอง', vi: 'Thêm đặt chỗ', es: 'Añadir reserva', ru:'Добавить бронирование' },
    '날짜': { en: 'Date', ja: '日付', zh: '日期', th: 'วันที่', vi: 'Ngày', es: 'Fecha', ru:'Дата' },
    '시간': { en: 'Time', ja: '時間', zh: '时间', th: 'เวลา', vi: 'Giờ', es: 'Hora', ru:'Время' },
    '품목': { en: 'Item', ja: '項目', zh: '项目', th: 'รายการ', vi: 'Mục', es: 'Ítem', ru:'Элемент' },
    '인원': { en: 'Guests', ja: '人数', zh: '人数', th: 'จำนวนคน', vi: 'Số người', es: 'Personas', ru:'Гости' },
    '고객명': { en: 'Guest name', ja: 'お客様名', zh: '客人姓名', th: 'ชื่อลูกค้า', vi: 'Tên khách', es: 'Nombre', ru:'Имя гостя' },
    '예약': { en: 'Bookings', ja: '予約', zh: '预约', th: 'การจอง', vi: 'Đặt chỗ', es: 'Reservas', ru:'Бронирование' },
    '가게': { en: 'Shop', ja: '店舗', zh: '店铺', th: 'ร้าน', vi: 'Cửa hàng', es: 'Tienda', ru:'Магазин' },
    '예약 대화': { en: 'Booking chat', ja: '予約チャット', zh: '预约对话', th: 'แชทการจอง', vi: 'Trò chuyện đặt chỗ', es: 'Chat de reserva', ru:'Бронирование чата' },
    '대화': { en: 'Chat', ja: 'チャット', zh: '对话', th: 'แชท', vi: 'Trò chuyện', es: 'Chat', ru:'Чат' },
    'HoneyWay': { en: 'HoneyWay', ja: 'HoneyWay', zh: 'HoneyWay', th: 'HoneyWay', vi: 'HoneyWay', es: 'HoneyWay', ru:'HoneyWay' },
    '여행지 가게 예약 · 투어 · 스파 · 맛집': { en: 'Local shops · tours · spa · food', ja: '現地の店・ツアー・スパ・グルメ', zh: '当地店铺·行程·水疗·美食', th: 'ร้านท้องถิ่น · ทัวร์ · สปา · อาหาร', vi: 'Cửa hàng · tour · spa · ẩm thực', es: 'Tiendas · tours · spa · comida', ru:'Местные магазины · туры · спа · еда' },
    '도시·가게 검색': { en: 'Search city or shop', ja: '都市・店を検索', zh: '搜索城市或店', th: 'ค้นหาเมืองหรือร้าน', vi: 'Tìm thành phố hoặc quán', es: 'Buscar ciudad o tienda', ru:'Поиск города или магазина' },
    '지도': { en: 'Map', ja: '地図', zh: '地图', th: 'แผนที่', vi: 'Bản đồ', es: 'Mapa', ru:'Карта' },
    '내 예약': { en: 'My bookings', ja: '我的预约', zh: '我的预约', th: 'การจองของฉัน', vi: 'Đặt chỗ của tôi', es: 'Mis reservas', ru:'Мои бронирования' },
    '관심': { en: 'Saved', ja: 'お気に入り', zh: '收藏', th: 'ที่ถูกใจ', vi: 'Đã lưu', es: 'Guardados', ru:'Сохранено' },
    '추천': { en: 'Top', ja: 'おすすめ', zh: '推荐', th: 'แนะนำ', vi: 'Đề xuất', es: 'Top', ru:'Вершина' },
    '주변': { en: 'Nearby', ja: '近く', zh: '附近', th: 'ใกล้ฉัน', vi: 'Gần đây', es: 'Cerca', ru:'Рядом' },
    '인기': { en: 'Popular', ja: '人気', zh: '热门', th: 'ยอดนิยม', vi: 'Phổ biến', es: 'Popular', ru:'Популярный' },
    '최근 본 가게': { en: 'Recently viewed', ja: '最近見た店', zh: '最近看过', th: 'ดูล่าสุด', vi: 'Vừa xem', es: 'Vistos', ru:'Недавно просмотренные' },
    '특가': { en: 'Deals', ja: '特価', zh: '特惠', th: 'ดีล', vi: 'Ưu đãi', es: 'Ofertas', ru:'Специальные предложения' },
    '특가 신청': { en: 'Apply deal', ja: '特価申請', zh: '申请特惠', th: 'ขอลงดีล', vi: 'Đăng ưu đãi', es: 'Solicitar oferta', ru:'Применить сделку' },
    '← 돌아가기': { en: '← Back', ja: '← 戻る', zh: '← 返回', th: '← กลับ', vi: '← Quay lại', es: '← Volver', ru:'← Назад' },
    '로컬 제휴 특가': { en: 'Local partner deals', ja: '現地提携の特価', zh: '本地合作特惠', th: 'ดีลพาร์ทเนอร์ท้องถิ่น', vi: 'Ưu đãi đối tác bản địa', es: 'Ofertas locales', ru:'Предложения местных партнеров' },
    '항공 특가 · 오늘 땡처리': { en: 'Flight deals · today', ja: '航空券特価・本日', zh: '机票特惠 · 今日', th: 'ตั๋วเครื่องบินราคาพิเศษ', vi: 'Vé máy bay giá sốc', es: 'Vuelos en oferta hoy', ru:'Предложения авиабилетов · сегодня' },
    '특가 전체 보기': { en: 'See all deals', ja: '特価をすべて見る', zh: '查看全部特惠', th: 'ดูดีลทั้งหมด', vi: 'Xem tất cả ưu đãi', es: 'Ver ofertas', ru:'Посмотреть все предложения' },
    '오늘의 풍경': { en: 'Scenery of the day', ja: '今日の風景', zh: '今日风景', th: 'วิววันนี้', vi: 'Phong cảnh hôm nay', es: 'Paisaje de hoy', ru:'Пейзаж дня' },
    '오늘의 음식': { en: 'Food of the day', ja: '今日の料理', zh: '今日美食', th: 'อาหารวันนี้', vi: 'Món ngon hôm nay', es: 'Comida de hoy', ru:'Еда дня' },
    '오늘의 여행 감성': { en: 'A travel moment', ja: '今日の旅の気分', zh: '今日旅行心情', th: 'อารมณ์ท่องเที่ยววันนี้', vi: 'Cảm xúc du lịch hôm nay', es: 'Un momento viajero', ru:'Момент путешествия' },
    '여행의 한 접시': { en: 'A plate of travel', ja: '旅の一皿', zh: '旅途的一盘', th: 'จานหนึ่งของการเดินทาง', vi: 'Một đĩa của chuyến đi', es: 'Un plato de viaje', ru:'Тарелка путешествия' },
    'eSIM/유심': { en: 'eSIM / SIM', ja: 'eSIM・SIM', zh: 'eSIM/电话卡', th: 'eSIM/ซิม', vi: 'eSIM/SIM', es: 'eSIM / SIM', ru:'eSIM / SIM-карта' },
    '제휴 레스토랑': { en: 'Partner restaurants', ja: '提携レストラン', zh: '合作餐厅', th: 'ร้านอาหารพาร์ทเนอร์', vi: 'Nhà hàng đối tác', es: 'Restaurantes socios', ru:'Рестораны-партнеры' },
    '호텔 제휴사': { en: 'Partner hotels', ja: '提携ホテル', zh: '合作酒店', th: 'โรงแรมพาร์ทเนอร์', vi: 'Khách sạn đối tác', es: 'Hoteles socios', ru:'Отели-партнеры' },
    '나머지 제휴사': { en: 'More partners', ja: 'その他の提携先', zh: '其他合作商家', th: 'พาร์ทเนอร์อื่น ๆ', vi: 'Đối tác khác', es: 'Más socios', ru:'Больше партнеров' },
    '공항 샌딩·기념품': { en: 'Airport transfer · gifts', ja: '空港送迎・お土産', zh: '送机·伴手礼', th: 'รถส่งสนามบิน · ของฝาก', vi: 'Đưa sân bay · quà', es: 'Traslado · souvenirs', ru:'Трансфер из аэропорта · подарки' },
    '마사지': { en: 'Massage', ja: 'マッサージ', zh: '按摩', th: 'นวด', vi: 'Massage', es: 'Masaje', ru:'Массаж' },
    '투어·액티비티': { en: 'Tours · activities', ja: 'ツアー・アクティビティ', zh: '行程·活动', th: 'ทัวร์ · กิจกรรม', vi: 'Tour · hoạt động', es: 'Tours · actividades', ru:'Туры · мероприятия' },
    '준비 중': { en: 'Coming soon', ja: '準備中', zh: '准备中', th: 'เร็ว ๆ นี้', vi: 'Sắp có', es: 'Próximamente', ru:'Вскоре' },
    '오픈 6개월(제휴 기간)은 1호점 · 2호점 무료': { en: 'First 6 months (partner period): shop 1 and shop 2 free', ja: 'オープン6か月（提携期間）は1号店・2号店無料', zh: '开业 6 个月（合作期）1 号店·2 号店免费', th: 'เปิด 6 เดือนแรก (ช่วงพาร์ทเนอร์) สาขา 1 และ 2 ฟรี', vi: '6 tháng đầu (thời gian đối tác): cửa hàng 1 và 2 miễn phí', es: 'Primeros 6 meses (periodo de alianza): tienda 1 y tienda 2 gratis', ru:'Первые 6 месяцев (партнерский период): магазин 1 и магазин 2 бесплатно.' },
    '6개월 후 1호점만 무료 · 2호점부터 지점 티켓(1주 300 THB / 200,000 VND · 1개월 4장 1,200 THB)': { en: 'After 6 months: shop 1 free · extra shops need a branch ticket (1 week 300 THB / 200,000 VND · 1 month, 4 tickets 1,200 THB)', ja: '6か月後は1号店のみ無料 · 2号店から店舗チケット（1週間 300 THB / 200,000 VND・1か月4枚 1,200 THB）', zh: '6 个月后仅 1 号店免费 · 2 号店起需分店票（1 周 300 THB / 200,000 VND · 1 个月 4 张 1,200 THB）', th: 'หลัง 6 เดือน สาขา 1 ฟรีเท่านั้น · ตั้งแต่สาขา 2 ต้องใช้ตั๋วสาขา (1 สัปดาห์ 300 THB / 200,000 VND · 1 เดือน 4 ใบ 1,200 THB)', vi: 'Sau 6 tháng: chỉ cửa hàng 1 miễn phí · từ cửa hàng 2 mua vé chi nhánh (1 tuần 300 THB / 200,000 VND · 1 tháng 4 vé 1.200 THB)', es: 'Tras 6 meses: solo tienda 1 gratis · desde tienda 2 se necesita ticket de sucursal (1 semana 300 THB / 200,000 VND · 1 mes, 4 tickets 1.200 THB)', ru:'Через 6 месяцев: 1 магазин бесплатно · для дополнительных магазинов нужен билет филиала (1 неделя 300 бат / 200 000 донгов · 1 месяц, 4 билета 1 200 бат)' },
    '간편 POS': { en: 'Quick POS', ja: 'かんたんPOS', zh: '快捷收银', th: 'POS ด่วน', vi: 'POS nhanh', es: 'POS rápido', ru:'Быстрый POS' },
    '새 가게 추가': { en: 'Add a shop', ja: '新しい店を追加', zh: '添加新店铺', th: 'เพิ่มร้านใหม่', vi: 'Thêm cửa hàng', es: 'Añadir tienda', ru:'Добавить магазин' },
    '확인': { en: 'OK', ja: '確認', zh: '确认', th: 'ตกลง', vi: 'Xác nhận', es: 'Aceptar', ru:'ХОРОШО' },
    '취소': { en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    '메뉴를 정말 삭제할까요?': { en: 'Delete this item?', ja: 'このメニューを削除しますか？', zh: '确定删除该菜单？', th: 'ลบเมนูนี้จริงหรือไม่?', vi: 'Xóa món này?', es: '¿Eliminar este ítem?', ru:'Удалить этот элемент?' },
    '예약을 등록했어요': { en: 'Booking added', ja: '予約を登録しました', zh: '已登记预约', th: 'บันทึกการจองแล้ว', vi: 'Đã thêm đặt chỗ', es: 'Reserva añadida', ru:'Бронирование добавлено' }
  };
  function t421(ko) {
    var l = lang421(); if (l === 'ko') return ko;
    var e = T421[ko]; if (!e) return ko;
    return e[l] || e.en || ko;
  }
  var CHIP_RE = /^(전체|새 요청|승인|방문 대기|대기|종료)\s+(\d+)$/;
  function trText421(txt) {
    var raw = String(txt == null ? '' : txt);
    var key = raw.replace(/^\s+|\s+$/g, '');
    if (!key) return raw;
    var m = CHIP_RE.exec(key);
    if (m) { var lab = t421(m[1]); if (lab !== m[1]) return raw.replace(m[1], lab); return raw; }
    if (Object.prototype.hasOwnProperty.call(T421, key)) { var tr = t421(key); if (tr !== key) return raw.replace(key, tr); }
    return raw;
  }
  var ATTR421 = ['placeholder', 'aria-label', 'title'];
  function trNode421(node, l) {
    /* 텍스트 노드 */
    var tw = null; try { tw = document.createTreeWalker(node, 4, null, false); } catch (e0) { tw = null; }
    if (tw) {
      var n = tw.nextNode();
      while (n) {
        var cur = String(n.nodeValue || '');
        var orig = n.__v421ko;
        if (orig == null) { orig = cur; n.__v421ko = orig; }
        var want = (l === 'ko') ? orig : trText421(orig);
        if (cur !== want) { try { n.nodeValue = want; } catch (e1) { } }
        n = tw.nextNode();
      }
    }
    var all = [];
    try { all = Array.prototype.slice.call(node.querySelectorAll('*')); } catch (e2) { all = []; }
    for (var i = 0; i < all.length; i++) {
      var e = all[i]; if (!e.getAttribute) continue;
      for (var k = 0; k < ATTR421.length; k++) {
        var an = ATTR421[k]; var av = e.getAttribute(an); if (!av) continue;
        if (e.__v421a == null) e.__v421a = {};
        if (e.__v421a[an] == null) e.__v421a[an] = av;
        var ao = e.__v421a[an];
        var aw = (l === 'ko') ? ao : trText421(ao);
        if (av !== aw) { try { e.setAttribute(an, aw); } catch (e3) { } }
      }
    }
  }
  var I18N_ROOTS = ['v417Pos', 'v389Win', 'v406ShopTab', 'v386Home', 'v381RoomModal', 'v420Deals', 'v420FirstDeal', 'v421CommCell', 'v421TripCell', 'v276CommModal'];
  function applyI18n421(force) {
    var l = lang421();
    if (!force && l === 'ko') return;
    for (var i = 0; i < I18N_ROOTS.length; i++) {
      var r = el(I18N_ROOTS[i]); if (!r) continue;
      if (r.hidden && I18N_ROOTS[i] !== 'v276CommModal') { if (I18N_ROOTS[i] !== 'v417Pos') continue; }
      try { trNode421(r, l); } catch (e0) { }
    }
  }
  function onLangChange421() {
    LAST_LANG = lang421();
    /* HoneyWay · POS · BeeChat [가게] · 예약 현황 전부 즉시 다시 그린다 */
    try { var u = U417(); if (u && typeof u.renderPos === 'function') u.renderPos(true); } catch (e0) { }
    try { var w = W389(); if (w && typeof w._render === 'function') w._render(); } catch (e1) { }
    try { var c = CH3(); if (c && typeof c.render === 'function') c.render(); } catch (e2) { }
    try { var j = J381(); if (j && typeof j.afterRender === 'function') j.afterRender(); } catch (e3) { }
    try { var x = U420(); if (x) { if (x.first && x.first.paint) x.first.paint(); if (x.deals && x.deals.paint) x.deals.paint(); } } catch (e4) { }
    try { renderCells421(); } catch (e5) { }
    try { applyShop(); } catch (e6) { }
    try { applyI18n421(true); } catch (e7) { }
  }
  function wrapApplyLang() {
    try {
      if (typeof window.v160ApplyExtraUi === 'function' && !window.v160ApplyExtraUi.__v421wrap) {
        var orig = window.v160ApplyExtraUi;
        var w = function () { var r = orig.apply(this, arguments); try { onLangChange421(); } catch (e0) { } return r; };
        w.__v421wrap = true; window.v160ApplyExtraUi = w;
      }
    } catch (e) { }
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ---------- 예약 카드: 아코디언 · 겹침 0 ---------- */
    s += '#v389BkList{grid-auto-flow:row dense;align-items:start}' +
         '#v389BkList .v389Bk.v419Bk.v419Open{grid-column:1/-1 !important;position:relative !important;z-index:3 !important;height:auto !important;max-height:none !important;overflow:visible !important;clear:both}' +
         '#v389BkList .v389Bk.v419Bk{position:relative;z-index:1}' +
         /* 빨간 1 배지 · 새 메시지 겹침 방지 — 카드 테두리 안쪽 모서리로 넣는다 */
         '#v389BkList .v389Bk.v419Bk .v419NewBadge{top:3px !important;right:3px !important;z-index:4}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDet{position:relative;z-index:2}';
    /* ---------- BeeChat [가게] — 3열 초컴팩트 노트 카드 + 5칩 ---------- */
    s += '#ch3App #v406ShopList{display:grid !important;grid-template-columns:repeat(3,minmax(0,1fr)) !important;gap:6px !important;align-items:start !important;padding:6px 2px 4px !important}' +
         '#ch3App #v406ShopList .ch3-room.v406ShopRoom:not(.v419None),html[data-v408-shop] #ch3App #v406ShopList .ch3-room.v406ShopRoom:not(.v419None){display:flex !important;flex-direction:column !important;align-items:flex-start !important;justify-content:flex-start !important;gap:3px !important;min-height:70px;padding:6px 6px 7px !important;border-radius:11px !important;position:relative !important;overflow:hidden !important}' +
         '#ch3App #v406ShopList .ch3-room.v421ShopCard{display:flex !important;flex-direction:column !important;align-items:flex-start !important}' +
         '#ch3App #v406ShopList .ch3-room.v406ShopRoom.v421ShopCard.v420Filtered,#ch3App #v406ShopList .ch3-room.v420Filtered{display:none !important}' +
         'html.v403Split #ch3App #v406ShopList,html.v404Split2 #ch3App #v406ShopList{gap:5px !important;padding:4px 1px 3px !important}' +
         '#ch3App #v406ShopList .v421ShopBranch{display:inline-block;font-style:normal;font-size:9px;font-weight:900;line-height:1.3;padding:0 5px;border-radius:999px;background:#2B2110;color:#FFD43B;white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-theme="dark"] #ch3App #v406ShopList .v421ShopBranch{background:#FFD43B;color:#171200}' +
         '#ch3App #v406ShopList .v421ShopItem{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:11.5px;font-weight:900;line-height:1.25;color:#111318;word-break:keep-all;overflow-wrap:anywhere;max-width:100%;margin-top:auto}' +
         'html[data-theme="dark"] #ch3App #v406ShopList .v421ShopItem{color:#F2F4F8}' +
         '#ch3App #v406ShopList .v419NewBadge{top:3px !important;right:3px !important}' +
         '#ch3App #v406ShopList .v421ShopUnread.ch3-unread{position:absolute !important;right:4px !important;bottom:4px !important;top:auto !important;left:auto !important;display:inline-flex;align-items:center;justify-content:center;min-width:16px;height:16px;padding:0 4px;border-radius:999px;background:#D92D20;color:#fff;font-size:9px;font-weight:900;line-height:1;box-sizing:border-box}' +
         '#ch3App #v406ShopList .ch3-room.v421ShopCard.v419RoomSel{border-width:2px !important}' +
         '#ch3App .v420ShopChips{display:flex;gap:4px;overflow-x:auto;flex-wrap:nowrap;margin:0 0 5px;padding:1px 1px 2px;scrollbar-width:none}' +
         '#ch3App .v420ShopChip[data-f="pending"]{}';
    /* ---------- 예약 현황 지점 칩 [+](가게 추가) ---------- */
    s += '#v389ShopChips{display:flex;gap:4px;flex-wrap:wrap;align-items:center}' +
         '#v389ShopChips .v421ShopAdd{flex:none;min-width:30px;min-height:28px;padding:0 8px;border-radius:999px;border:1.5px dashed #B8860B;background:#FFF9E6;color:#7C4A00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;line-height:1}' +
         'html[data-theme="dark"] #v389ShopChips .v421ShopAdd{background:#2A2308;color:#FDE68A;border-color:#8A6A1E}';
    /* ---------- 가게 추가 안내 확인창 ---------- */
    s += '.v421Overlay{position:fixed;inset:0;z-index:100420;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.55);padding:16px}' +
         '.v421Overlay[hidden]{display:none !important}' +
         '.v421OvCard{width:100%;max-width:380px;background:#fff;color:#111318;border-radius:18px;padding:16px;box-sizing:border-box;display:flex;flex-direction:column;gap:10px;box-shadow:0 18px 40px rgba(0,0,0,.32)}' +
         'html[data-theme="dark"] .v421OvCard{background:#161A22;color:#F2F4F8}' +
         '.v421OvCard h4{margin:0;font-size:16px;font-weight:900}' +
         '.v421OvCard p{margin:0;font-size:12.5px;font-weight:800;line-height:1.55;color:#475569;word-break:keep-all}' +
         'html[data-theme="dark"] .v421OvCard p{color:#BAC2CF}' +
         '.v421OvCard .v421OvPromo{padding:9px 10px;border-radius:12px;border:1.5px solid #E3CF92;background:#FFF9E6;color:#7C4A00;font-size:12px;font-weight:900;line-height:1.5}' +
         'html[data-theme="dark"] .v421OvCard .v421OvPromo{background:#3A2A12;border-color:#8A6A1E;color:#FDE68A}' +
         '.v421OvBtns{display:flex;gap:8px}' +
         '.v421OvBtns button{flex:1;min-height:44px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         '.v421OvBtns button.pri{background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;border-color:#2B2110}';
    /* ---------- POS ⑤⑥ ---------- */
    s += '.v419PosCats.v421PosCats{display:flex;gap:5px;align-items:center;overflow-x:auto;flex-wrap:nowrap}' +
         '#v421CatMenu{margin-left:auto !important;flex:none}' +
         '.v421CatAdd{flex:none;min-width:32px;justify-content:center;font-size:15px !important;font-weight:900;border-style:dashed !important}' +
         '.v421MngDel{flex:none;min-height:28px;padding:0 8px;border-radius:9px;border:1.5px solid #FCA5A5;background:#FEF2F2;color:#B91C1C;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] .v421MngDel{background:#3A1414;border-color:#7F1D1D;color:#FCA5A5}' +
         '.v421SecAdd{display:flex;gap:5px;align-items:center;margin:0 0 6px;padding:6px;border-radius:12px;border:1.5px dashed #C9A227;background:#FFFCF0}' +
         'html[data-theme="dark"] .v421SecAdd{background:#221D10;border-color:#8A6A1E}' +
         '.v421SecAdd input{flex:1 1 auto;min-width:0;min-height:34px;padding:0 9px;border-radius:9px;border:1.5px solid #E3E8EE;background:#fff;color:inherit;font-family:inherit;font-size:12px;font-weight:800}' +
         'html[data-theme="dark"] .v421SecAdd input{background:#11151C;border-color:#2B313C}' +
         '.v421SecAddGo{flex:none;min-height:34px;padding:0 10px;border-radius:9px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
         '.v421SecAddCancel{flex:none;min-height:34px;padding:0 9px;border-radius:9px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
         '.v421DelOverlay{position:fixed;inset:0;z-index:100430;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.55);padding:16px}' +
         '.v421DelCard{width:100%;max-width:340px;background:#fff;color:#111318;border-radius:18px;padding:16px;box-sizing:border-box;display:flex;flex-direction:column;gap:8px;box-shadow:0 18px 40px rgba(0,0,0,.32)}' +
         'html[data-theme="dark"] .v421DelCard{background:#161A22;color:#F2F4F8}' +
         '.v421DelTtl{font-size:15px;font-weight:900;line-height:1.35;word-break:keep-all}' +
         '.v421DelSub{margin:0;font-size:12px;font-weight:700;color:#64748B;line-height:1.45}' +
         '.v421DelBtns{display:flex;gap:8px;margin-top:4px}' +
         '.v421DelBtns button{flex:1;min-height:42px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         '.v421DelBtns .v421DelOk{background:#DC2626;color:#fff;border-color:#B91C1C}' +
         '.v421PosActs{display:flex;gap:5px;flex-wrap:nowrap}' +
         '.v421PosActs button{flex:1 1 0;min-width:0;position:relative}' +
         '.v421HoldBadge{position:absolute;top:-5px;right:-3px;display:inline-flex;align-items:center;justify-content:center;min-width:16px;height:16px;padding:0 4px;border-radius:999px;background:#D92D20;color:#fff;font-style:normal;font-size:9.5px;font-weight:900;line-height:1}' +
         '.v421TipQuick{display:flex;gap:6px;margin-bottom:5px}' +
         '.v421TipQuick button{min-height:32px;padding:0 12px;border-radius:999px;border:1.5px solid #C9A227;background:#FFF9E6;color:#7C4A00;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] .v421TipQuick button{background:#3A2A12;border-color:#8A6A1E;color:#FDE68A}' +
         '.v421TipNote{margin-top:3px;font-size:10px;font-weight:800;color:#8B95A1}' +
         '.v421HoldHead{display:flex;align-items:baseline;gap:5px;margin-bottom:4px}' +
         '.v421HoldHead b{font-size:11.5px;font-weight:900}' +
         '.v421HoldHead span{font-size:10px;font-weight:700;color:#8B95A1}' +
         '.v421HoldRow{display:flex;align-items:center;gap:4px;padding:3px 0;border-top:1px dashed #E3E8EE}' +
         '.v421HoldTx{flex:1 1 auto;min-width:0;font-size:11px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v421HoldRecall{flex:none;min-height:28px;padding:0 8px;border-radius:8px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
         '.v421HoldDel{flex:none;min-height:28px;padding:0 7px;border-radius:8px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
         '.v421HoldEmpty{font-size:11px;font-weight:700;color:#8B95A1;padding:3px 0}';
    /* ---------- POS ① 수동 예약 폼 ---------- */
    s += 'html .v421ResvForm{display:flex;flex-direction:column;gap:6px;padding:8px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFFDF5;margin-bottom:8px}' +
         'html[data-theme="dark"] .v421ResvForm{background:#221D10;border-color:#8A6A1E}' +
         '.v421ResvHead{display:flex;flex-direction:column;gap:1px}' +
         '.v421ResvHead b{font-size:13px;font-weight:900;color:#7C4A00}' +
         'html[data-theme="dark"] .v421ResvHead b{color:#FDE68A}' +
         '.v421ResvHead span{font-size:10.5px;font-weight:700;color:#8B7332;line-height:1.4;word-break:keep-all}' +
         'html[data-theme="dark"] .v421ResvHead span{color:#D6C48A}' +
         '.v421ResvGrid{display:grid;grid-template-columns:1fr 1fr;gap:5px}' +
         '.v421RFld{display:flex;flex-direction:column;gap:2px;font-size:10px;font-weight:900;color:#6B5B2A;min-width:0}' +
         'html[data-theme="dark"] .v421RFld{color:#D6C48A}' +
         '.v421RFld.v421RWide{grid-column:1/-1}' +
         '.v421RFld input,.v421RFld select{width:100%;min-width:0;min-height:34px;padding:0 8px;border-radius:9px;border:1.5px solid #E3E8EE;background:#fff;color:#111318;font-family:inherit;font-size:12px;font-weight:800;box-sizing:border-box}' +
         'html[data-theme="dark"] .v421RFld input,html[data-theme="dark"] .v421RFld select{background:#11151C;color:#F2F4F8;border-color:#2B313C}' +
         '.v421ResvSlotInfo{font-size:10.5px;font-weight:800;color:#7C4A00}' +
         'html[data-theme="dark"] .v421ResvSlotInfo{color:#FDE68A}' +
         '.v421ResvSave{min-height:40px;border-radius:11px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}';
    /* ---------- ⑨ 1칸 슬라이드 (커뮤니티 아래 · 여행 비서 아래) ---------- */
    s += '.v421Cell{position:relative;margin:8px 0 4px;border-radius:15px;overflow:hidden;background:#14120C;color:#FFF7DD;box-shadow:0 6px 16px rgba(15,23,42,.16);max-width:100%}' +
         '.v421Cell[hidden]{display:none !important}' +
         '.v421CellStage{position:relative;min-height:118px}' +
         '.v421CellTag{position:absolute;left:9px;top:9px;z-index:3;padding:2px 9px;border-radius:999px;background:rgba(20,18,12,.72);color:#FFD86B;font-size:10.5px;font-weight:900;border:1px solid rgba(255,216,107,.5)}' +
         '.v421CellSlide{position:absolute;inset:0;display:flex;align-items:flex-end;opacity:0;transition:opacity .6s ease;pointer-events:none}' +
         '.v421CellSlide.on{opacity:1;pointer-events:auto}' +
         '.v421CellSlide img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.82}' +
         '.v421CellShade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.08),rgba(0,0,0,.74))}' +
         '.v421CellTx{position:relative;z-index:1;display:flex;flex-direction:column;gap:1px;padding:12px 12px 11px;width:100%}' +
         '.v421CellTx b{font-size:14.5px;font-weight:900;line-height:1.25}' +
         '.v421CellTx span{font-size:11.5px;font-weight:800;opacity:.94}' +
         '.v421CellTx em{font-style:normal;font-size:14px;font-weight:900;color:#FFE08A}' +
         '.v421CellDots{position:absolute;right:10px;bottom:9px;z-index:3;display:flex;gap:4px}' +
         '.v421CellDot{width:6px;height:6px;border-radius:999px;border:0;padding:0;background:rgba(255,255,255,.42);cursor:pointer}' +
         '.v421CellDot.on{background:#FFD43B;width:14px}' +
         '.v421CellKind{position:absolute;right:9px;top:9px;z-index:3;padding:2px 8px;border-radius:999px;background:rgba(255,216,107,.16);color:#FFD86B;font-size:10px;font-weight:900;border:1px solid rgba(255,216,107,.45)}';
    /* ---------- 하단 도크 3그룹 space-between (1280 가로) ---------- */
    s += '@media (min-width:760px){' +
         '#v402Dock{justify-content:flex-start !important}' +
         '#v402Dock .v402DockSp{display:none !important}' +
         '#v402Dock #v402DockV389{margin-left:auto !important}' +
         '#v402Dock #v402DockHands{margin-left:auto !important}' +
         '}';
    /* ---------- 3분할 디자인 통일: 3칸 본문 화이트 + 지점 테마 헤더 색 ---------- */
    s += 'html:not([data-theme="dark"]) #v389Win,html:not([data-theme="dark"]) #v389Win .v389Body,html:not([data-theme="dark"]) #ch3App,html:not([data-theme="dark"]) #ch3App .ch3-main,html:not([data-theme="dark"]) #v417Pos,html:not([data-theme="dark"]) #v417Pos #v417PosBody,html:not([data-theme="dark"]) #v417Pos .v419PosMain,html:not([data-theme="dark"]) #v417Pos .v419PosWrap,html:not([data-theme="dark"]) #v417Pos .v419PosCart,html:not([data-theme="dark"]) #v417Pos .v419PosTabs,html:not([data-theme="dark"]) #ch3App .ch3-tabs,html:not([data-theme="dark"]) #v389Win .v389Tools,html:not([data-theme="dark"]) #v389Win .v419SumBar{background:#FFFFFF !important}' +
         'html[data-v421-branch="1"] #v389Win .v389Tbar,html[data-v421-branch="1"] #ch3App .ch3-header,html[data-v421-branch="1"] #v417Pos .v417PosHead{background:#2563EB !important;border-bottom-color:#1D4ED8 !important;color:#FFFFFF !important}' +
         'html[data-v421-branch="2"] #v389Win .v389Tbar,html[data-v421-branch="2"] #ch3App .ch3-header,html[data-v421-branch="2"] #v417Pos .v417PosHead{background:#D97706 !important;border-bottom-color:#B45309 !important;color:#FFFFFF !important}' +
         'html[data-v421-branch="3"] #v389Win .v389Tbar,html[data-v421-branch="3"] #ch3App .ch3-header,html[data-v421-branch="3"] #v417Pos .v417PosHead{background:#059669 !important;border-bottom-color:#047857 !important;color:#FFFFFF !important}' +
         'html[data-v421-branch="4"] #v389Win .v389Tbar,html[data-v421-branch="4"] #ch3App .ch3-header,html[data-v421-branch="4"] #v417Pos .v417PosHead{background:#7C3AED !important;border-bottom-color:#6D28D9 !important;color:#FFFFFF !important}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v421Css')) return;
      var st = document.createElement('style'); st.id = 'v421Css'; st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ②③④ BeeChat [가게] — 5칩 · 24시간 종료 정리 · 동기화 필터 · 정렬 · 3열 노트 카드
     ===================================================================== */
  var SHOPF = { f: 'all' };
  var CLOSED421 = { rejected: 1, canceled: 1, cancelled: 1, expired: 1, completed: 1, done: 1, no_show: 1, noshow: 1, noShow: 1, noshowed: 1 };
  var NEW421 = { requested: 1, counter_proposed: 1, cancel_requested: 1 };
  var DAY24 = 24 * 3600 * 1000;
  function isClosedSt421(st) { return !!CLOSED421[String(st || '')]; }
  function isNewSt421(st) { return !!NEW421[String(st || '')]; }
  function normFilter421(f) { f = String(f || 'all'); if (f !== 'all' && f !== 'new' && f !== 'approved' && f !== 'pending' && f !== 'closed') f = 'all'; return f; }
  function shopItems421() {
    try { var w = W389(); if (w && w.chatRooms && w.chatRooms.items) return w.chatRooms.items() || []; } catch (e0) { }
    return [];
  }
  function classifyShop421() {
    var items = shopItems421(); var today = todayStr(); var now = Date.now();
    var cls = {}, cnt = { all: 0, 'new': 0, approved: 0, pending: 0, closed: 0 }, hiddenOld = 0;
    for (var i = 0; i < items.length; i++) {
      var it = items[i] || {}; var rid = String(it.roomId || ''); var st = String(it.status || '');
      var f = 'approved';
      if (isClosedSt421(st)) {
        var at = Number(it.updatedAt) || Number(it.at) || 0;
        /* ② BeeChat [가게] 종료 방 자동 정리 — 종료 후 24시간 지난 항목은 목록에서 숨긴다(매출·예약 원본은 DB·매출 탭에 보관) */
        if (at && (now - at) > DAY24) { cls[rid] = 'old'; hiddenOld++; continue; }
        f = 'closed';
      } else if (isNewSt421(st)) f = 'new';
      else if (st === 'approved') f = (String(it.date || '') === today) ? 'pending' : 'approved';
      else f = 'approved';
      cls[rid] = f;
      if (f === 'closed') cnt.closed++;
      else {
        cnt.all++;
        if (f === 'new') cnt['new']++;
        else if (f === 'pending') { cnt.approved++; cnt.pending++; }
        else cnt.approved++;
      }
    }
    return { items: items, cls: cls, cnt: cnt, hiddenOld: hiddenOld };
  }
  function rowVisible421(f, cls) {
    if (cls === 'old' || !cls) return false;
    if (f === 'all') return cls !== 'closed';
    if (f === 'approved') return cls === 'approved' || cls === 'pending';
    if (f === 'pending') return cls === 'pending';
    if (f === 'new') return cls === 'new';
    if (f === 'closed') return cls === 'closed';
    return false;
  }
  function timeKey421(it) {
    /* 예약 시간 오름차순 — 날짜 + 시간 (HH:MM) */
    var d = String((it && it.date) || ''); var t = String((it && it.time) || '');
    t = t.replace(/^(\d):/, '0$1:');
    if (!t) return '~'; /* 시간 없는 방은 맨 뒤 */
    return (d || '0000-00-00') + ' ' + t;
  }
  var lastShopSig = '';
  function applyShop() {
    try {
      var tab = el('v406ShopTab'); if (!tab || !tab.parentNode) return;
      var list = el('v406ShopList'); if (!list) return;
      var chips = el('v420ShopChips');
      if (!chips) {
        chips = document.createElement('div'); chips.id = 'v420ShopChips'; chips.className = 'v420ShopChips';
        chips.setAttribute('role', 'tablist'); chips.setAttribute('aria-label', '가게 예약 상태 필터');
        tab.insertBefore(chips, tab.firstChild);
      }
      var info = classifyShop421(); var cnt = info.cnt; var cur = normFilter421(SHOPF.f);
      /* v420 의 SHOP_FILTER 가 바뀌었으면(칩 클릭 위임) 그 값을 따른다 — 필터 상태 한 곳으로 통일 */
      try { var xf = U420(); if (xf && xf.shop && typeof xf.shop.filter === 'function') { var vf = normFilter421(xf.shop.filter()); SHOPF.f = vf; cur = vf; } } catch (eF0) { }
      var h = '';
      var defs = [['all', '전체'], ['new', '새 요청'], ['approved', '승인'], ['pending', '방문 대기'], ['closed', '종료']];
      for (var d = 0; d < defs.length; d++) h += '<button type="button" class="v420ShopChip' + (cur === defs[d][0] ? ' on' : '') + '" data-v420-act="shopFilter" data-f="' + defs[d][0] + '" role="tab" aria-selected="' + (cur === defs[d][0] ? 'true' : 'false') + '">' + defs[d][1] + ' ' + cnt[defs[d][0]] + '</button>';
      if (chips.getAttribute('data-sig') !== h) { chips.innerHTML = h; chips.setAttribute('data-sig', h); }
      /* 선택된 방(1번 예약 현황과 공유) — 최상단 + 골드 강조 */
      var selRoom = ''; try { var u419 = U419(); if (u419 && u419.selRoom) selRoom = String(u419.selRoom() || ''); } catch (eSel) { }
      var byRoom = {}; for (var i = 0; i < info.items.length; i++) { var iit = info.items[i] || {}; byRoom[String(iit.roomId)] = iit; }
      var rows = qsa('.ch3-room', list);
      /* 정렬: 클릭한 방 최상단 → 나머지 예약 시간 오름차순 */
      var ordered = rows.slice();
      ordered.sort(function (a, b) {
        var ra = String(a.getAttribute('data-v393-bkroom') || ''), rb = String(b.getAttribute('data-v393-bkroom') || '');
        var sa = (selRoom && ra === selRoom) ? 0 : 1, sb = (selRoom && rb === selRoom) ? 0 : 1;
        if (sa !== sb) return sa - sb;
        var ka = timeKey421(byRoom[ra]), kb = timeKey421(byRoom[rb]);
        if (ka !== kb) return ka < kb ? -1 : 1;
        return 0;
      });
      var moved = false;
      for (var o = 0; o < ordered.length; o++) { var curChild = list.children[o]; if (curChild !== ordered[o]) { moved = true; break; } }
      if (moved) { for (var o2 = 0; o2 < ordered.length; o2++) { try { list.appendChild(ordered[o2]); } catch (eMv) { } } }
      /* 행 표시 + 3열 노트 카드 내용(1호점/2호점 배지 + 품목만 · 손님 이름·아바타·날짜 숨김) */
      var seen = {}; try { var u4 = U419(); if (u4 && u4.seen) seen = u4.seen() || {}; } catch (eSeen) { }
      for (var r = 0; r < ordered.length; r++) {
        var row = ordered[r]; var rid = String(row.getAttribute('data-v393-bkroom') || '');
        var c = info.cls[rid] || 'approved';
        var show = rowVisible421(cur, c);
        if (show) { if (row.classList.contains('v420Filtered')) row.classList.remove('v420Filtered'); try { if (row.style.getPropertyValue('display')) row.style.removeProperty('display'); } catch (eS1) { } }
        else { if (!row.classList.contains('v420Filtered')) row.classList.add('v420Filtered'); try { row.style.setProperty('display', 'none', 'important'); } catch (eS2) { } }
        if (!row.classList.contains('v421ShopCard')) row.classList.add('v421ShopCard');
        var it = byRoom[rid] || {};
        var branch = String(it.branch || '');
        var itemName = String(it.itemName || '').trim();
        if (!itemName) itemName = t421('예약');
        var pend = isNewSt421(it.status) && !it.mine;
        var bid = String(it.bookingId || '');
        var showBadge = pend && !(bid && seen[bid]);
        var unread = Number(it.unread || 0) || 0;
        var want = '<em class="v396BranchChip v421ShopBranch" data-branch="' + esc(branch) + '">' + esc(branch || t421('가게')) + '</em>' +
          '<b class="v421ShopItem">' + esc(itemName) + '</b>' +
          (showBadge ? '<em class="v419NewBadge" aria-label="' + esc(t421('새 요청')) + '">1</em>' : '') +
          (unread > 0 ? '<span class="ch3-unread v421ShopUnread" aria-label="unread">' + (unread > 99 ? '99+' : String(unread)) + '</span>' : '');
        var sig = 'v421|' + branch + '|' + itemName + '|' + (showBadge ? 1 : 0) + '|' + unread;
        if (row.getAttribute('data-v421-card') !== sig) {
          row.innerHTML = want;
          row.setAttribute('data-v421-card', sig);
          row.setAttribute('aria-label', (branch ? branch + ' · ' : '') + itemName);
          try { if (!show) row.style.setProperty('display', 'none', 'important'); } catch (eS3) { }
        }
      }
      lastShopSig = JSON.stringify([cur, cnt, selRoom]);
    } catch (e) { }
  }
  function setShopFilter421(f) {
    SHOPF.f = normFilter421(f);
    try { var x = U420(); if (x && x.shop && x.shop.setFilter) { x.shop.setFilter(SHOPF.f); } } catch (e0) { }
    try { applyShop(); } catch (e1) { }
    return SHOPF.f;
  }
  /* ③ 예약 현황 칩 클릭 → [가게] 도 같은 상태 칩으로 즉시 전환 */
  function onBookingFilter(sf, src) {
    sf = normFilter421(sf);
    try { if (U420() && U420().shop && U420().shop.setFilter) U420().shop.setFilter(sf); else setShopFilter421(sf); } catch (e0) { }
    SHOPF.f = sf;
    try { applyShop(); } catch (e1) { }
    return sf;
  }
  /* ③ 예약 카드 클릭 → 해당 예약 상태 칩으로 [가게] 자동 전환 + 그 방 최상단 + 골드 강조 */
  function statusFilterOfBooking421(b, curBookingFilter) {
    if (!b) return '';
    var st = String(b.status || '');
    var w = W389S();
    var cur = String((w && w.statusFilter) || 'all');
    /* 지금 예약 현황 필터가 이 예약을 포함하면 그 칩 그대로 */
    if (cur === 'new' && isNewSt421(st)) return 'new';
    if (cur === 'pending' && st === 'approved' && String(b.date || '') === todayStr()) return 'pending';
    if (cur === 'approved' && st === 'approved') return 'approved';
    if (cur === 'closed' && isClosedSt421(st)) return 'closed';
    if (isNewSt421(st)) return 'new';
    if (isClosedSt421(st)) return 'closed';
    if (st === 'approved') return 'approved';
    return 'all';
  }
  function onSelectBooking(bid, src) {
    try {
      if (!bid) return;
      var w = W389S(); var arr = (w && w.bookings) || []; var b = null;
      for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === String(bid)) { b = arr[i]; break; }
      if (!b) return;
      var tf = statusFilterOfBooking421(b, w && w.statusFilter);
      if (tf) setShopFilter421(tf);
      var x = U420(); if (x && x.shop && x.shop.setFilter && x.shop.filter && x.shop.filter() !== SHOPF.f) x.shop.setFilter(SHOPF.f);
      applyShop();
    } catch (e) { }
  }

  /* =====================================================================
     예약 카드 — 아코디언 재클릭 접힘 (버튼 제외한 펼친 카드 본문/헤더 클릭)
     ===================================================================== */
  function onDocClick421(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* ⑦ 가게 추가 [+] */
      if (tg.closest('#v421ShopAddBtn')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eA0) { } openAddShopWarn421(); return; }
      if (tg.closest('#v421AddShopOk')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eA1) { } closeAddShopWarn421(); doAddShop421(); return; }
      if (tg.closest('#v421AddShopCancel')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eA2) { } closeAddShopWarn421(); return; }
      if (tg.id === 'v421AddShopOv') { closeAddShopWarn421(); return; }
      /* 아코디언 — 펼쳐진 카드의 버튼이 아닌 곳을 다시 누르면 접힘(selectedBookingId 해제) */
      if (tg.closest('[data-v419-bk-toggle]')) return; /* v419 가 토글 처리 */
      var openCard = tg.closest('#v389BkList .v389Bk.v419Open');
      if (!openCard) return;
      if (tg.closest('.v419BkDet button, .v419BkDet a, .v419BkDet input, .v419BkDet select, .v419BkDet [data-v389], .v389Counter, .v389Counter button')) return;
      if (tg.closest('a[href]')) return;
      try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eA3) { }
      try { var u = U419(); if (u && typeof u.clear === 'function') u.clear(); } catch (eA4) { }
      return;
    } catch (e) { }
  }

  /* =====================================================================
     ⑦ 예약 현황 지점 칩 줄 끝 [+] (가게 추가) — 사장님 전용, 직원 모드 숨김
     ===================================================================== */
  function isStaffMode421() {
    try { var j = J381(); var O = j && j.owner && j.owner.state ? j.owner.state() : null; if (O && String(O.role || 'owner') === 'staff') return true; } catch (e0) { }
    try { var j2 = J381(); if (j2 && j2.owner && typeof j2.owner.isStaffLocked === 'function' && j2.owner.isStaffLocked()) return true; } catch (e1) { }
    try { var w = W389S(); if (w && w.shop && String(w.shop.role || '') === 'staff') return true; } catch (e2) { }
    return false;
  }
  function applyShopAddBtn421() {
    try {
      var chips = el('v389ShopChips'); if (!chips) return;
      var exist = el('v421ShopAddBtn');
      if (isStaffMode421()) { if (exist && exist.parentNode) exist.parentNode.removeChild(exist); return; }
      if (!exist) {
        exist = document.createElement('button');
        exist.type = 'button'; exist.id = 'v421ShopAddBtn'; exist.className = 'v396ShopChip v421ShopAdd';
        exist.setAttribute('data-v421-shopadd', '1');
        exist.setAttribute('aria-label', '가게 추가'); exist.title = '가게 추가';
        exist.textContent = '+';
        chips.appendChild(exist);
      } else if (chips.lastChild !== exist) { chips.appendChild(exist); }
      var lab = t421('가게 추가'); if (lab !== '가게 추가') { exist.setAttribute('aria-label', 'Add shop'); exist.title = 'Add shop'; }
    } catch (e) { }
  }
  function ensureOverlay421(id) {
    var ov = el(id); if (ov) return ov;
    ov = document.createElement('div'); ov.id = id; ov.className = 'v421Overlay'; ov.hidden = true;
    (document.body || document.documentElement).appendChild(ov);
    return ov;
  }
  function openAddShopWarn421() {
    var ov = ensureOverlay421('v421AddShopOv');
    ov.innerHTML = '<div class="v421OvCard" role="dialog" aria-modal="true" aria-label="가게 추가 안내">' +
      '<h4 id="v421AddShopTtl">' + esc(t421('새 가게 추가')) + '</h4>' +
      '<p id="v421AddShopWarnTxt">' + esc(t421('오픈 6개월(제휴 기간)은 1호점 · 2호점 무료')) + '</p>' +
      '<div class="v421OvPromo" id="v421AddShopPromo">' + esc(t421('6개월 후 1호점만 무료 · 2호점부터 지점 티켓(1주 300 THB / 200,000 VND · 1개월 4장 1,200 THB)')) + '</div>' +
      '<div class="v421OvBtns"><button type="button" id="v421AddShopCancel">' + esc(t421('취소')) + '</button>' +
      '<button type="button" class="pri" id="v421AddShopOk">' + esc(t421('확인')) + '</button></div></div>';
    ov.hidden = false;
  }
  function closeAddShopWarn421() { var ov = el('v421AddShopOv'); if (ov) ov.hidden = true; }
  function doAddShop421() {
    /* v381 오너 모드의 openOwnerAddShop() 을 data-v381-act 위임으로 호출 */
    try {
      var tmp = document.createElement('button');
      tmp.type = 'button'; tmp.setAttribute('data-v381-act', 'ownerShopAdd');
      tmp.style.position = 'fixed'; tmp.style.left = '-9999px'; tmp.style.opacity = '0';
      tmp.id = 'v421AddShopProxy';
      (document.body || document.documentElement).appendChild(tmp);
      try { tmp.click(); } catch (e0) { }
      setTimeout(function () { try { if (tmp && tmp.parentNode) tmp.parentNode.removeChild(tmp); } catch (e1) { } }, 60);
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     ⑨ 위치·화면별 1칸 슬라이드 — 풍경·음식 감성 컷 포함
     ===================================================================== */
  var LS_RET421 = 'jb421_return_date';
  var LS_EMO421 = 'jb421_emotion_last_v1';
  var SCENERY = ['bangkok', 'beach', 'danang', 'forest', 'tokyo', 'paris', 'resort', 'aurora', 'starry', 'snowmt', 'desert', 'newyork', 'seoul', 'runway', 'plane', 'foggym'];
  var FOODS = ['sushi', 'latte', 'beans', 'wine'];
  function dayIndex421() { var d = new Date(); return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000); }
  function emotionCut421() {
    /* 하루씩 번갈아: 풍경 사진 ↔ 음식 사진 — 매일 같은 날엔 같은 컷(하루 1장) */
    var idx = dayIndex421(); var food = ((idx % 2) === 0);
    var pool = food ? FOODS : SCENERY;
    var id = pool[Math.abs(idx) % pool.length];
    return { emotion: true, kind: food ? 'food' : 'scenery', title: t421(food ? '오늘의 음식' : '오늘의 풍경'), sub: t421(food ? '여행의 한 접시' : '오늘의 여행 감성'), price: '', photo: 'v376-themes/' + id + '.webp', id: 'emo_' + id };
  }
  function detectMode421() {
    try { var x = U420(); if (x && x.mode) { var m = x.mode(); if (m) return m; } } catch (e0) { }
    return { mode: 'home', city: '', cc: 'KR' };
  }
  function isReturnEve421() {
    var rd = lsGet(LS_RET421); if (!/^\d{4}-\d{2}-\d{2}$/.test(rd)) return false;
    var p = rd.split('-'); var ret = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    ret.setDate(ret.getDate() - 1);
    var r2 = ret.getFullYear() + '-' + pad2(ret.getMonth() + 1) + '-' + pad2(ret.getDate());
    return todayStr() === r2;
  }
  function setReturnDate421(ds) { ds = String(ds || ''); try { if (/^\d{4}-\d{2}-\d{2}$/.test(ds)) localStorage.setItem(LS_RET421, ds); else localStorage.removeItem(LS_RET421); } catch (e0) { } refreshCells421(); return ds; }
  function approvedDeals421(city) {
    try { var x = U420(); if (x && x.deals && x.deals.approved) return x.deals.approved(city || '') || []; } catch (e0) { }
    return [];
  }
  function catOfDeal421(d) {
    d = d || {};
    try { var x = U420(); if (x && x.cat && x.cat.get && d.shopId) { var c = x.cat.get(String(d.shopId)); if (c && c.cat) return String(c.cat); } } catch (e0) { }
    var s = String(d.shopName || '') + ' ' + String(d.itemName || '');
    if (/마사지|스파|massage|spa|นวด|按摩/i.test(s)) return 'massage';
    if (/투어|액티비티|체험|tour|activit|ทัวร์|体验/i.test(s)) return 'tour';
    if (/호텔|리조트|게스트|hotel|resort|โรงแรม|酒店/i.test(s)) return 'hotel';
    if (/식당|레스토랑|맛집|카페|restaurant|cafe|ร้านอาหาร|餐厅/i.test(s)) return 'food';
    if (/공항|샌딩|픽업|기념품|면세|airport|pickup|souvenir/i.test(s)) return 'airport';
    if (/eSIM|유심|SIM/i.test(s)) return 'esim';
    if (/보험|환전|insur|exchange/i.test(s)) return 'etc';
    return 'other';
  }
  function dealItem421(d, city) {
    return { kind: 'deal', id: String(d.id || ''), title: String(d.shopName || ''), sub: (String(d.itemName || '') + (d.discountPct ? (' · ' + d.discountPct + '%') : '') + (d.city ? (' · ' + d.city) : '')), price: String(d.salePrice || '') + ' ' + String(d.currency || ''), photo: (d.photos && d.photos[0]) || '', disc: d.discountPct || 0, shopId: d.shopId || '' };
  }
  function byCat421(city, cats) {
    var arr = approvedDeals421(city); var out = [];
    for (var i = 0; i < arr.length; i++) { var d = arr[i]; if (!d) continue; if (cats.indexOf(catOfDeal421(d)) >= 0) out.push(d); }
    out.sort(function (a, b) { return num(b.discountPct) - num(a.discountPct); });
    return out;
  }
  function placeholderCut421(title, sub) { return { kind: 'slot', id: '', title: title, sub: sub, price: '', photo: '' }; }
  /* ⑨ 첫 화면 특가 (1칸) — 국내=항공 특가 / 해외=마사지 ↔ 투어·액티비티 / 귀국 하루 전=공항 샌딩·기념품 */
  function firstSlides421() {
    var m = detectMode421(); var items = []; var tag = ''; var group = '';
    if (m.mode === 'abroad') {
      group = 'abroad-partner';
      tag = (m.city || '현지') + ' ' + t421('로컬 제휴 특가');
      if (isReturnEve421()) {
        tag = t421('공항 샌딩·기념품');
        group = 'return-eve';
        var air = byCat421(m.city, ['airport']);
        for (var a = 0; a < air.length; a++) items.push(dealItem421(air[a], m.city));
        if (!items.length) items.push(placeholderCut421(t421('공항 샌딩·기념품'), t421('귀국 하루 전 준비')));
      } else {
        var ms = byCat421(m.city, ['massage']); var tr = byCat421(m.city, ['tour']);
        /* 마사지 ↔ 투어·액티비티 번갈아 (할인율 높은 순) */
        var mi = 0, ti = 0;
        while (mi < ms.length || ti < tr.length) {
          if (mi < ms.length) { items.push(dealItem421(ms[mi], m.city)); mi++; }
          if (ti < tr.length) { items.push(dealItem421(tr[ti], m.city)); ti++; }
        }
        if (!items.length) items.push(placeholderCut421(t421('마사지') + ' ↔ ' + t421('투어·액티비티'), t421('준비 중')));
      }
    } else {
      group = 'home-flight';
      tag = '항공 특가 (오늘 땡처리)';
      try { var x = U420(); var fl = (x && x.deals && x.deals.flightDeals) ? x.deals.flightDeals() : [];
        for (var j = 0; j < fl.length; j++) items.push({ kind: 'flight', id: fl[j].id, title: fl[j].city + ' 항공권', sub: '오늘 땡처리 항공 특가', price: String(fl[j].price).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + ' ' + fl[j].currency, photo: '', disc: 0 });
      } catch (e0) { }
      if (!items.length) items.push(placeholderCut421(tag, '오늘 땡처리 항공 특가를 준비 중이에요'));
    }
    /* 오늘의 풍경 · 음식 감성 컷을 하루씩 섞는다(맨 앞 1장) */
    items.unshift(emotionCut421());
    return { mode: m.mode, city: m.city || '', tag: tag, group: group, items: items };
  }
  /* ⑨ 커뮤니티 아래 (1칸) / 여행 비서 아래 (1칸) */
  function cellModel421(kind) {
    var m = detectMode421(); var items = []; var tag = ''; var group = '';
    if (kind === 'comm') {
      if (m.mode === 'abroad') {
        group = 'restaurant'; tag = t421('제휴 레스토랑');
        var f = byCat421(m.city, ['food']); for (var i = 0; i < f.length; i++) items.push(dealItem421(f[i], m.city));
        if (!items.length) items.push(placeholderCut421(tag, t421('준비 중')));
      } else {
        group = 'esim'; tag = t421('eSIM/유심');
        var e = byCat421('', ['esim']); for (var j = 0; j < e.length; j++) items.push(dealItem421(e[j], ''));
        if (!items.length) items.push(placeholderCut421(tag, t421('준비 중')));
      }
    } else {
      if (m.mode === 'abroad') {
        group = 'rest'; tag = t421('나머지 제휴사');
        var r = byCat421(m.city, ['airport', 'etc', 'other']); for (var k = 0; k < r.length; k++) items.push(dealItem421(r[k], m.city));
        if (!items.length) items.push(placeholderCut421(tag, t421('준비 중')));
      } else {
        group = 'hotel'; tag = t421('호텔 제휴사');
        var hh = byCat421('', ['hotel']); for (var q = 0; q < hh.length; q++) items.push(dealItem421(hh[q], ''));
        if (!items.length) items.push(placeholderCut421(tag, t421('준비 중')));
      }
    }
    items.unshift(emotionCut421());
    return { cell: kind, mode: m.mode, city: m.city || '', tag: tag, group: group, items: items };
  }
  var CELL_AT = { comm: { idx: 0, at: 0 }, trip: { idx: 0, at: 0 } };
  /* 커뮤니티·여행 비서 패널이 한 번이라도 열리면 그 사실을 기억해 두고(모달이 바로 다시 숨겨져도) 그때 1칸 슬라이드를 만든다 */
  function watchModals421() {
    try {
      var ids = ['v276CommModal', 'aiModal'];
      for (var i = 0; i < ids.length; i++) {
        var m = el(ids[i]); if (!m || m.getAttribute('data-v421-watch')) continue;
        m.setAttribute('data-v421-watch', '1');
        if (!m.hidden) m.setAttribute('data-v421-seen', '1');
        if (typeof window.MutationObserver === 'function') {
          (function (node) {
            var mo = new MutationObserver(function () { try { if (!node.hidden) node.setAttribute('data-v421-seen', '1'); } catch (e0) { } });
            mo.observe(node, { attributes: true, attributeFilter: ['hidden', 'class', 'style'] });
          })(m);
        }
      }
    } catch (e) { }
  }
  function ensureCells421() {
    /* 커뮤니티 아래 — #v276Grid 바로 아래 1칸 (패널이 한 번 열린 뒤에만 만든다 — 부팅 DOM 무증가) */
    try {
      var cm0 = el('v276CommModal');
      var grid = (cm0 && (!cm0.hidden || cm0.getAttribute('data-v421-seen'))) ? el('v276Grid') : null; var card = el('v276CommCard');
      if (grid && grid.parentNode && !el('v421CommCell')) {
        var c1 = document.createElement('div');
        c1.id = 'v421CommCell'; c1.className = 'v421Cell';
        c1.setAttribute('data-v421-cell', 'comm');
        var ref = grid.nextSibling;
        if (ref && ref.parentNode === grid.parentNode) grid.parentNode.insertBefore(c1, ref); else grid.parentNode.appendChild(c1);
      }
      /* 여행 비서 아래 — #aiModal 안 맨 아래 1칸 */
      var ai = el('aiModal');
      if (ai && ai.hidden && !ai.getAttribute('data-v421-seen')) ai = null;
      if (ai && !el('v421TripCell')) {
        var c2 = document.createElement('div');
        c2.id = 'v421TripCell'; c2.className = 'v421Cell';
        c2.setAttribute('data-v421-cell', 'trip');
        var foot = el('v210AiFooter');
        if (foot && foot.parentNode === ai) ai.insertBefore(c2, foot); else ai.appendChild(c2);
      }
    } catch (e) { }
  }
  function cellHtml421(model, idx, cellId) {
    var items = model.items || [];
    var h = '<span class="v421CellTag" id="' + cellId + 'Tag">' + esc(model.tag) + '</span>' +
      '<span class="v421CellKind" data-v421-group="' + esc(model.group || '') + '">' + esc(model.mode === 'abroad' ? (model.city || '현지') : t421('국내')) + '</span>' +
      '<div class="v421CellStage" id="' + cellId + 'Stage" data-n="' + items.length + '" data-mode="' + esc(model.mode) + '" data-group="' + esc(model.group || '') + '">';
    for (var i = 0; i < items.length; i++) {
      var it = items[i] || {};
      h += '<div class="v421CellSlide' + (i === idx ? ' on' : '') + '" data-v421-slide="' + i + '">' +
        (it.photo ? '<img src="' + esc(it.photo) + '" alt="" loading="lazy" onerror="try{this.style.display=&quot;none&quot;}catch(e){}">' : '') +
        '<span class="v421CellShade"></span><div class="v421CellTx"><b>' + esc(it.title || '') + '</b><span>' + esc(it.sub || '') + '</span>' + (it.price ? '<em>' + esc(it.price) + '</em>' : '') + '</div></div>';
    }
    h += '<div class="v421CellDots">';
    for (var d = 0; d < items.length; d++) h += '<button type="button" class="v421CellDot' + (d === idx ? ' on' : '') + '" data-v421-cell-dot="' + d + '" aria-label="' + (d + 1) + '"></button>';
    h += '</div></div>';
    h += '<span class="v421CellMeta" id="' + cellId + 'Meta" hidden>' + items.length + ' slides · ' + esc(model.group || '') + '</span>';
    return h;
  }
  function renderCells421() {
    ensureCells421();
    var kinds = [['comm', 'v421CommCell'], ['trip', 'v421TripCell']];
    for (var k = 0; k < kinds.length; k++) {
      var kind = kinds[k][0], id = kinds[k][1]; var box = el(id); if (!box) continue;
      var model = cellModel421(kind);
      if (CELL_AT[kind].idx >= model.items.length) CELL_AT[kind].idx = 0;
      var html = cellHtml421(model, CELL_AT[kind].idx, id);
      var sig = 'v421c|' + lang421() + '|' + model.mode + '|' + model.city + '|' + model.tag + '|' + model.group + '|' + JSON.stringify(model.items);
      if (box.getAttribute('data-sig') !== sig) { box.innerHTML = html; box.setAttribute('data-sig', sig); box.setAttribute('data-kind', model.group || ''); }
    }
  }
  function cellNext421(kind) {
    var box = el(kind === 'comm' ? 'v421CommCell' : 'v421TripCell'); if (!box) return false;
    var model = cellModel421(kind); var n = (model.items || []).length; if (n <= 0) return false;
    CELL_AT[kind].idx = (CELL_AT[kind].idx + 1) % n; CELL_AT[kind].at = Date.now();
    var slides = qsa('.v421CellSlide', box);
    for (var i = 0; i < slides.length; i++) { if (i === CELL_AT[kind].idx) slides[i].classList.add('on'); else slides[i].classList.remove('on'); }
    var dots = qsa('.v421CellDot', box);
    for (var j = 0; j < dots.length; j++) { if (j === CELL_AT[kind].idx) dots[j].classList.add('on'); else dots[j].classList.remove('on'); }
    return true;
  }
  function refreshCells421() { try { renderCells421(); } catch (e0) { } try { var x = U420(); if (x && x.first && x.first.paint) x.first.paint(); } catch (e1) { } }

  /* =====================================================================
     3분할 3칸 디자인 통일 — 지점 테마(1번 가게 파랑 · 2번 앰버 · 3번 에메랄드 · 4번 퍼플)
     ===================================================================== */
  function branchIdx421() {
    var sf = ''; try { var w = W389S(); sf = String((w && w.shopFilter) || ''); } catch (e0) { }
    if (sf) {
      try { var x = window.jb406Ux; if (x && typeof x.shopIndex === 'function') { var i = x.shopIndex(sf); if (i) return i; } } catch (e1) { }
      try {
        var j = J381(); var O = j && j.owner && j.owner.state ? j.owner.state() : null; var arr = (O && O.shops) || [];
        for (var k = 0; k < arr.length; k++) if (arr[k] && String(arr[k].shopId || arr[k]._draftId || '') === sf) return k + 1;
      } catch (e2) { }
    }
    /* 전체(또는 지점 미선택) → 기본 블루(1번 테마) */
    return 1;
  }
  var lastBranch421 = '';
  function applyBranchTheme421() {
    try {
      var idx = branchIdx421(); if (idx > 4 || idx < 1) idx = 1;
      var v = String(idx);
      if (v !== lastBranch421) { lastBranch421 = v; try { document.documentElement.setAttribute('data-v421-branch', v); } catch (e0) { } }
    } catch (e1) { }
  }

  /* =====================================================================
     주기 동기화
     ===================================================================== */
  var lastTickAt = 0;
  /* ① POS 수동 예약(전화·워크인) — 로컬 저장분을 예약 현황(W.bookings)에 유지·재병합 (새로고침·서버 재조회 뒤에도 보이게) */
  var LS_MANUAL421 = 'jb421_pos_manual_bookings_v1';
  function mergeManual421() {
    try {
      var w = W389S(); if (!w || Object.prototype.toString.call(w.bookings) !== '[object Array]') return;
      var arr = []; try { arr = JSON.parse(localStorage.getItem(LS_MANUAL421) || '[]') || []; } catch (e0) { arr = []; }
      if (Object.prototype.toString.call(arr) !== '[object Array]' || !arr.length) return;
      var has = {}; for (var i = 0; i < w.bookings.length; i++) if (w.bookings[i]) has[String(w.bookings[i].bookingId)] = 1;
      for (var k = 0; k < arr.length; k++) {
        var b = arr[k]; if (!b || !b.bookingId) continue;
        if (!has[String(b.bookingId)]) { w.bookings.push(b); has[String(b.bookingId)] = 1; }
      }
    } catch (e1) { }
  }

  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { mergeManual421(); } catch (eM421) { }
    try { watchModals421(); } catch (eW0) { }
    try { var l = lang421(); if (l !== LAST_LANG) { LAST_LANG = l; onLangChange421(); } } catch (e0) { }
    try { wrapApplyLang(); } catch (e1) { }
    try { wrapCh3Render421(); } catch (e1c) { }
    try { applyShop(); } catch (e2) { }
    try { applyShopAddBtn421(); } catch (e3) { }
    try { applyBranchTheme421(); } catch (e3b) { }
    try { renderCells421(); } catch (e4) { }
    var now = Date.now();
    try {
      if (now - lastTickAt > 300) {
        lastTickAt = now;
        for (var ci = 0; ci < 2; ci++) {
          var kind = ci === 0 ? 'comm' : 'trip';
          if (now - (CELL_AT[kind].at || 0) > 3600) { CELL_AT[kind].at = now; cellNext421(kind); }
        }
      }
    } catch (e5) { }
    if (lang421() !== 'ko') { try { applyI18n421(false); } catch (e6) { } }
  }
  function onDocClickCell(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var c = tg.closest('[data-v421-cell]'); if (!c) return;
      var kind = c.getAttribute('data-kind') === 'trip' ? 'trip' : 'comm';
      var d = tg.closest('[data-v421-cell-dot]');
      if (d) { var di = Number(d.getAttribute('data-v421-cell-dot')) || 0; CELL_AT[kind].idx = di; CELL_AT[kind].at = Date.now(); renderCells421(); return; }
    } catch (e) { }
  }

  /* BeeChat 렌더 직후 [가게] 3열 카드형을 바로 다시 입힌다(깜빡임 방지) */
  function wrapCh3Render421() {
    try {
      var c = CH3(); if (!c || typeof c.render !== 'function' || c.render.__v421w) return;
      var o = c.render;
      var w = function () { var r = o.apply(this, arguments); try { applyShop(); } catch (e0) { } try { if (lang421() !== 'ko') applyI18n421(false); } catch (e1) { } return r; };
      w.__v421w = true; c.render = w;
    } catch (e) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { wrapApplyLang(); } catch (e1) { }
    try { wrapCh3Render421(); } catch (e1b) { }
    try { document.addEventListener('click', onDocClick421, true); } catch (e2) { }
    try { document.addEventListener('click', onDocClickCell, false); } catch (e3) { }
    try { LAST_LANG = lang421(); } catch (e4) { LAST_LANG = 'ko'; }
    try { tick(); } catch (e5) { }
    try { setInterval(tick, 600); } catch (e6) { }
    try { setTimeout(tick, 300); } catch (e7) { }
  }

  window.jb421Ux = {
    version: VERSION,
    lang: lang421, t: t421,
    i18n: { dict: T421, apply: applyI18n421, onChange: onLangChange421 },
    shop: {
      filter: function () { return SHOPF.f; }, setFilter: setShopFilter421, apply: applyShop,
      classify: classifyShop421, visible: rowVisible421, timeKey: timeKey421, DAY24: DAY24
    },
    onBookingFilter: onBookingFilter, onSelectBooking: onSelectBooking, statusFilterOfBooking: statusFilterOfBooking421,
    mergeManual: mergeManual421, LS_MANUAL: LS_MANUAL421,
    addShop: { warn: openAddShopWarn421, close: closeAddShopWarn421, go: doAddShop421, isStaff: isStaffMode421 },
    theme: { branchIndex: branchIdx421, apply: applyBranchTheme421 },
    slides: {
      mode: detectMode421, first: firstSlides421, cell: cellModel421, emotion: emotionCut421,
      render: renderCells421, next: cellNext421, refresh: refreshCells421,
      returnEve: isReturnEve421, setReturnDate: setReturnDate421, LS_RETURN: LS_RET421
    },
    tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
