/* =====================================================================
   v423 June bee (1.0.223 / 423) — 남은 버그 7건 + 신규 5건
   ---------------------------------------------------------------------
   · 129번 오너 모드 핸즈프리 5분 대기(300,000ms) + 화면 위 고정 [대기 모드 · 다시 시작] 버튼
   · 130번 오너 모드 대기: 음성 안내 없이 잔잔한 대기 멜로디만(스피커 모드 포함) — v318 · MainActivity
   · 121번 예약 대화방(BeeChat [가게]) 통째로 삭제 — 롱프레스 → 확인창 → 숨김 저장 → 즉시 반영
   · 122번 BeeChat 1:1 개별 메시지 삭제 — 롱프레스 → 확인창 → 상태·저장 삭제 → 즉시 반영
   · 123번 15분 리마인드 차임 + 7개 국어 TTS (v389 alertOwner · showHoldBanner)
   · 133번 예약 상세 버튼 분리([예약 변경] / [다시 예약하기]) + 「찾을 수 없어요」 빨간 배너 제거
   · 128번 AI 렌즈 BYOK 알리 실상품 연동 · 아마존 링크 제거 · ✕ 결과 닫기/모달 ✕ 겹침 해소
   · v423 ① 하단 3버튼 내비바 몰입형 숨김 + 시스템 바 색 = 가게 테마 색 (MainActivity · JS 브리지)
   · v423 ② POS [메뉴 등록] [추천] 토글 배지 + [숨김] 단축 + 5버튼 한 줄 고정(flex-wrap:nowrap)
   · v423 ③ booking card expired → 자동 취소 7개 국어
   · v423 ④ 예약 현황 지점 칩 롱프레스 4종(이름 변경·오늘 휴무 ON/OFF·잠시 예약 중지·지점 색상) +
             [가게 관리] 버튼을 예약 현황 상단 헤더([하루 브리핑 ▸] 옆)에 배치 (하단 도크 아님)
   · v423 ⑤ POS 섹션 칩 롱프레스 [이름 변경] · [삭제](확인창 · HoneyWay 동기화)
   · ES5 · index.html 무증가 — v347-gems v423-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb423Ux) return;
  var VERSION = 423;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var raw = localStorage.getItem(k); if (!raw) return d; var o = JSON.parse(raw); return o == null ? d : o; } catch (e) { return d; } }
  function lsJsonSet(k, o) { try { localStorage.setItem(k, JSON.stringify(o == null ? {} : o)); return true; } catch (e) { return false; } }
  function toast(m) {
    var msg = String(m == null ? '' : m).trim(); if (!msg) return false;
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(msg); return true; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(msg); return true; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(msg); return true; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(msg); return true; } } catch (e3) { }
    return false;
  }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function U421() { try { return window.jb421Ux || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function W389S() { try { var w = W389(); return (w && w.state) ? w.state() : null; } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function CH3S() { try { var m = CH3(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function V318() { try { return window.v318 || window.jb318 || null; } catch (e) { return null; } }

  /* =====================================================================
     7개 국어 (ko/en/ja/zh/th/vi/es)
     ===================================================================== */
  function lang423() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : 'ko';
  }
  var T = {
    expired: { ko: '자동 취소', en: 'Auto-canceled', ja: '自動キャンセル', zh: '自动取消', th: 'ยกเลิกอัตโนมัติ', vi: 'Tự động hủy', es: 'Cancelada automáticamente', ru:'Автоматически отменено' },
    expiredBig: { ko: '자동 취소된 예약', en: 'Auto-canceled booking', ja: '自動キャンセルされた予約', zh: '已自动取消的预约', th: 'การจองที่ถูกยกเลิกอัตโนมัติ', vi: 'Lịch hẹn đã tự động hủy', es: 'Reserva cancelada automáticamente', ru:'Автоматически отмененное бронирование' },
    standby: { ko: '대기 모드 · 다시 시작', en: 'Standby · Resume', ja: '待機モード · 再開', zh: '待机模式 · 重新开始', th: 'โหมดพัก · เริ่มอีกครั้ง', vi: 'Chế độ chờ · Bắt đầu lại', es: 'Modo espera · Reanudar', ru:'Режим ожидания · Возобновить' },
    standbyAria: { ko: '대기 모드에서 다시 시작', en: 'Resume from standby', ja: '待機モードから再開', zh: '从待机模式重新开始', th: 'เริ่มอีกครั้งจากโหมดพัก', vi: 'Bắt đầu lại từ chế độ chờ', es: 'Reanudar desde modo espera', ru:'Возобновить работу из режима ожидания' },
    recommended: { ko: '추천', en: 'Featured', ja: 'おすすめ', zh: '推荐', th: 'แนะนำ', vi: 'Nổi bật', es: 'Destacado', ru:'Рекомендуемые' },
    hide: { ko: '숨김', en: 'Hide', ja: '非表示', zh: '隐藏', th: 'ซ่อน', vi: 'Ẩn', es: 'Ocultar', ru:'Скрывать' },
    showAgain: { ko: '다시 올리기', en: 'Show again', ja: '再表示', zh: '重新上架', th: 'แสดงอีกครั้ง', vi: 'Hiện lại', es: 'Mostrar', ru:'Показать еще раз' },
    featuredOn: { ko: '추천 메뉴로 표시했어요', en: 'Marked as featured', ja: 'おすすめに設定しました', zh: '已设为推荐菜单', th: 'ตั้งเป็นเมนูแนะนำแล้ว', vi: 'Đã đánh dấu là nổi bật', es: 'Marcado como destacado', ru:'Отмечено как избранное' },
    featuredOff: { ko: '추천 표시를 껐어요', en: 'Removed from featured', ja: 'おすすめを解除しました', zh: '已取消推荐', th: 'ยกเลิกเมนูแนะนำแล้ว', vi: 'Đã bỏ đánh dấu nổi bật', es: 'Quitado de destacados', ru:'Удален из избранного' },
    shopManage: { ko: '가게 관리', en: 'Shop settings', ja: '店舗管理', zh: '店铺管理', th: 'จัดการร้าน', vi: 'Quản lý cửa hàng', es: 'Gestionar tienda', ru:'Настройки магазина' },
    rename: { ko: '이름 변경', en: 'Rename', ja: '名前を変更', zh: '重命名', th: 'เปลี่ยนชื่อ', vi: 'Đổi tên', es: 'Renombrar', ru:'Переименовать' },
    holiday: { ko: '오늘 휴무 ON/OFF', en: 'Today closed ON/OFF', ja: '本日休業 ON/OFF', zh: '今日休息 ON/OFF', th: 'วันนี้หยุด ON/OFF', vi: 'Nghỉ hôm nay ON/OFF', es: 'Cerrado hoy ON/OFF', ru:'Сегодня закрыто ВКЛ/ВЫКЛ' },
    pauseBook: { ko: '잠시 예약 중지', en: 'Pause bookings', ja: '予約を一時停止', zh: '暂停预约', th: 'หยุดรับจองชั่วคราว', vi: 'Tạm dừng nhận đặt chỗ', es: 'Pausar reservas', ru:'Приостановить бронирование' },
    branchColor: { ko: '지점 색상 바꾸기', en: 'Change branch color', ja: '店舗カラーを変更', zh: '更改分店颜色', th: 'เปลี่ยนสีสาขา', vi: 'Đổi màu chi nhánh', es: 'Cambiar color de sucursal', ru:'Изменить цвет ветки' },
    stateOpen: { ko: '지금 영업 중', en: 'Open now', ja: '営業中', zh: '营业中', th: 'เปิดอยู่', vi: 'Đang mở', es: 'Abierto', ru:'Открыть сейчас' },
    stateClosed: { ko: '오늘 휴무', en: 'Closed today', ja: '本日休業', zh: '今日休息', th: 'วันนี้หยุด', vi: 'Nghỉ hôm nay', es: 'Cerrado hoy', ru:'Сегодня закрыто' },
    statePaused: { ko: '예약 중지 중', en: 'Bookings paused', ja: '予約停止中', zh: '暂停预约中', th: 'หยุดรับจองอยู่', vi: 'Đang tạm dừng nhận đặt chỗ', es: 'Reservas en pausa', ru:'Бронирования приостановлены' },
    stateActive: { ko: '예약 받는 중', en: 'Accepting bookings', ja: '予約受付中', zh: '正在接受预约', th: 'กำลังรับจอง', vi: 'Đang nhận đặt chỗ', es: 'Aceptando reservas', ru:'Прием заказов' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    del: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    ok: { ko: '확인', en: 'OK', ja: '確認', zh: '确认', th: 'ตกลง', vi: 'Xác nhận', es: 'Aceptar', ru:'ХОРОШО' },
    renameShopTitle: { ko: '가게 이름 변경', en: 'Rename shop', ja: '店舗名を変更', zh: '更改店铺名称', th: 'เปลี่ยนชื่อร้าน', vi: 'Đổi tên cửa hàng', es: 'Cambiar nombre de la tienda', ru:'Переименовать магазин' },
    renameShopPh: { ko: '새 가게 이름', en: 'New shop name', ja: '新しい店舗名', zh: '新店铺名称', th: 'ชื่อร้านใหม่', vi: 'Tên cửa hàng mới', es: 'Nuevo nombre de tienda', ru:'Новое название магазина' },
    shopRenamed: { ko: '가게 이름을 바꿨어요', en: 'Shop renamed', ja: '店舗名を変更しました', zh: '已更改店铺名称', th: 'เปลี่ยนชื่อร้านแล้ว', vi: 'Đã đổi tên cửa hàng', es: 'Nombre de la tienda cambiado', ru:'Магазин переименован' },
    shopRenameFail: { ko: '이름을 저장하지 못했어요', en: 'Could not save the name', ja: '名前を保存できませんでした', zh: '无法保存名称', th: 'บันทึกชื่อไม่สำเร็จ', vi: 'Không lưu được tên', es: 'No se pudo guardar el nombre', ru:'Не удалось сохранить имя' },
    shopNameEmpty: { ko: '가게 이름을 입력해 주세요', en: 'Enter a shop name', ja: '店舗名を入力してください', zh: '请输入店铺名称', th: 'กรุณากรอกชื่อร้าน', vi: 'Hãy nhập tên cửa hàng', es: 'Introduce un nombre de tienda', ru:'Введите название магазина' },
    todayClosedOn: { ko: '오늘 휴무로 바꿨어요', en: 'Marked as closed today', ja: '本日休業にしました', zh: '已设为今日休息', th: 'ตั้งเป็นวันนี้หยุดแล้ว', vi: 'Đã đặt nghỉ hôm nay', es: 'Marcado como cerrado hoy', ru:'Помечено как закрытое сегодня' },
    todayClosedOff: { ko: '오늘 영업으로 되돌렸어요', en: 'Reopened for today', ja: '本日営業に戻しました', zh: '已恢复今日营业', th: 'กลับมาเปิดวันนี้แล้ว', vi: 'Đã mở lại hôm nay', es: 'Reabierto para hoy', ru:'Открыто на сегодня' },
    holidayFail: { ko: '휴무 상태를 저장하지 못했어요', en: 'Could not save the holiday status', ja: '休業状態を保存できませんでした', zh: '无法保存休息状态', th: 'บันทึกสถานะวันหยุดไม่สำเร็จ', vi: 'Không lưu được trạng thái nghỉ', es: 'No se pudo guardar el estado de cierre', ru:'Не удалось сохранить статус выходного дня.' },
    pauseOn: { ko: '잠시 예약을 중지했어요', en: 'Bookings paused for now', ja: '予約を一時停止しました', zh: '已暂停预约', th: 'หยุดรับจองชั่วคราวแล้ว', vi: 'Đã tạm dừng nhận đặt chỗ', es: 'Reservas pausadas por ahora', ru:'Бронирование пока приостановлено' },
    pauseOff: { ko: '예약을 다시 받아요', en: 'Bookings resumed', ja: '予約受付を再開しました', zh: '已恢复接受预约', th: 'กลับมารับจองแล้ว', vi: 'Đã nhận đặt chỗ lại', es: 'Reservas reanudadas', ru:'Бронирование возобновлено' },
    colorTitle: { ko: '지점 색상', en: 'Branch color', ja: '店舗カラー', zh: '分店颜色', th: 'สีสาขา', vi: 'Màu chi nhánh', es: 'Color de sucursal', ru:'Цвет ветки' },
    colorBlue: { ko: '파랑', en: 'Blue', ja: 'ブルー', zh: '蓝色', th: 'สีน้ำเงิน', vi: 'Xanh dương', es: 'Azul', ru:'Синий' },
    colorAmber: { ko: '앰버', en: 'Amber', ja: 'アンバー', zh: '琥珀色', th: 'สีอำพัน', vi: 'Hổ phách', es: 'Ámbar', ru:'Янтарь' },
    colorGreen: { ko: '에메랄드', en: 'Emerald', ja: 'エメラルド', zh: '翡翠绿', th: 'สีมรกต', vi: 'Ngọc lục bảo', es: 'Esmeralda', ru:'Изумруд' },
    colorPurple: { ko: '퍼플', en: 'Purple', ja: 'パープル', zh: '紫色', th: 'สีม่วง', vi: 'Tím', es: 'Morado', ru:'Фиолетовый' },
    colorPicked: { ko: '지점 색상을 바꿨어요', en: 'Branch color changed', ja: '店舗カラーを変更しました', zh: '已更改分店颜色', th: 'เปลี่ยนสีสาขาแล้ว', vi: 'Đã đổi màu chi nhánh', es: 'Color de sucursal cambiado', ru:'Цвет ветки изменен' },
    delRoomTitle: { ko: '예약 대화방 삭제', en: 'Delete booking chat', ja: '予約チャットを削除', zh: '删除预约对话', th: 'ลบแชทการจอง', vi: 'Xóa trò chuyện đặt chỗ', es: 'Eliminar chat de reserva', ru:'Удалить чат бронирования' },
    delRoomDesc: { ko: '이 예약 대화방을 목록에서 삭제할까요? 예약과 메시지는 서버에 그대로 남아요', en: 'Remove this booking chat from the list? The booking and messages stay on the server', ja: 'この予約チャットを一覧から削除しますか？予約とメッセージはサーバーに残ります', zh: '要从列表中删除这个预约对话吗？预约和消息仍保留在服务器', th: 'ลบแชทการจองนี้ออกจากรายการหรือไม่? การจองและข้อความยังอยู่บนเซิร์ฟเวอร์', vi: 'Xóa trò chuyện đặt chỗ này khỏi danh sách? Đặt chỗ và tin nhắn vẫn còn trên máy chủ', es: '¿Quitar este chat de reserva de la lista? La reserva y los mensajes siguen en el servidor', ru:'Удалить этот чат бронирования из списка? Бронирование и сообщения остаются на сервере.' },
    delRoomDone: { ko: '예약 대화방을 삭제했어요', en: 'Booking chat removed', ja: '予約チャットを削除しました', zh: '已删除预约对话', th: 'ลบแชทการจองแล้ว', vi: 'Đã xóa trò chuyện đặt chỗ', es: 'Chat de reserva eliminado', ru:'Чат бронирования удален.' },
    delMsgTitle: { ko: '메시지 삭제', en: 'Delete message', ja: 'メッセージを削除', zh: '删除消息', th: 'ลบข้อความ', vi: 'Xóa tin nhắn', es: 'Eliminar mensaje', ru:'Удалить сообщение' },
    delMsgDesc: { ko: '이 메시지를 삭제할까요?', en: 'Delete this message?', ja: 'このメッセージを削除しますか？', zh: '删除这条消息吗？', th: 'ลบข้อความนี้หรือไม่?', vi: 'Xóa tin nhắn này?', es: '¿Eliminar este mensaje?', ru:'Удалить это сообщение?' },
    delMsgDone: { ko: '메시지를 삭제했어요', en: 'Message deleted', ja: 'メッセージを削除しました', zh: '已删除消息', th: 'ลบข้อความแล้ว', vi: 'Đã xóa tin nhắn', es: 'Mensaje eliminado', ru:'Сообщение удалено' },
    delMsgNone: { ko: '삭제할 메시지를 찾지 못했어요', en: 'Could not find that message', ja: '削除するメッセージが見つかりません', zh: '未找到要删除的消息', th: 'ไม่พบข้อความที่จะลบ', vi: 'Không tìm thấy tin nhắn để xóa', es: 'No se encontró el mensaje', ru:'Не удалось найти это сообщение' },
    renameSecTitle: { ko: '섹션 이름 변경', en: 'Rename section', ja: 'セクション名を変更', zh: '重命名分类', th: 'เปลี่ยนชื่อหมวด', vi: 'Đổi tên mục', es: 'Cambiar nombre de sección', ru:'Переименовать раздел' },
    renameSecPh: { ko: '새 섹션 이름', en: 'New section name', ja: '新しいセクション名', zh: '新分类名称', th: 'ชื่อหมวดใหม่', vi: 'Tên mục mới', es: 'Nuevo nombre de sección', ru:'Новое название раздела' },
    delSecTitle: { ko: '섹션 삭제', en: 'Delete section', ja: 'セクションを削除', zh: '删除分类', th: 'ลบหมวด', vi: 'Xóa mục', es: 'Eliminar sección', ru:'Удалить раздел' },
    delSecDesc: { ko: '이 섹션과 안의 메뉴를 삭제할까요? HoneyWay 고객 화면에서도 사라져요', en: 'Delete this section and its menu items? They also disappear from HoneyWay for customers', ja: 'このセクションと中のメニューを削除しますか？HoneyWayの顧客画面からも消えます', zh: '删除该分类及其中菜单吗？HoneyWay 顾客画面中也会消失', th: 'ลบหมวดนี้และเมนูข้างในหรือไม่? จะหายจากหน้าลูกค้า HoneyWay ด้วย', vi: 'Xóa mục này và các món bên trong? Chúng cũng mất khỏi màn hình khách HoneyWay', es: '¿Eliminar esta sección y sus menús? También desaparecen de HoneyWay para clientes', ru:'Удалить этот раздел и пункты его меню? Они также исчезают из HoneyWay для клиентов.' },
    delSecDone: { ko: '섹션을 삭제했어요', en: 'Section deleted', ja: 'セクションを削除しました', zh: '已删除分类', th: 'ลบหมวดแล้ว', vi: 'Đã xóa mục', es: 'Sección eliminada', ru:'Раздел удален' },
    secRenamed: { ko: '섹션 이름을 바꿨어요', en: 'Section renamed', ja: 'セクション名を変更しました', zh: '已重命名分类', th: 'เปลี่ยนชื่อหมวดแล้ว', vi: 'Đã đổi tên mục', es: 'Sección renombrada', ru:'Раздел переименован' },
    secEmpty: { ko: '섹션 이름을 입력해 주세요', en: 'Enter a section name', ja: 'セクション名を入力してください', zh: '请输入分类名称', th: 'กรุณากรอกชื่อหมวด', vi: 'Hãy nhập tên mục', es: 'Introduce un nombre de sección', ru:'Введите название раздела' },
    /* v423 149·150 — BeeChat 중앙 [다이얼] 탭 · 하단 도크 [번역기]·[스피커] 이름 변경 (7개 국어) */
    dial: { ko: '다이얼', en: 'Dialer', ja: 'ダイヤル', zh: '拨号', th: 'โทรออก', vi: 'Quay số', es: 'Marcador', ru:'номеронабиратель' },
    dialSoon: { ko: '현지어 실시간 번역 전화 · 준비 중이에요', en: 'Live translated call · coming soon', ja: '現地語のリアルタイム翻訳通話 · 準備中です', zh: '当地语言实时翻译通话 · 即将推出', th: 'โทรแปลภาษาอัตโนมัติ · กำลังจะเปิดให้ใช้', vi: 'Gọi dịch trực tiếp · sắp ra mắt', es: 'Llamada traducida en vivo · próximamente', ru:'Звонок в прямом эфире · скоро будет' },
    translator: { ko: '번역기', en: 'Translator', ja: '翻訳機', zh: '翻译机', th: 'เครื่องแปล', vi: 'Trình dịch', es: 'Traductor', ru:'Переводчик' },
    translatorShort: { ko: '번역', en: 'Trans', ja: '翻訳', zh: '翻译', th: 'แปล', vi: 'Dịch', es: 'Trad', ru:'Транс' },
    translatorTip: { ko: '번역기 켜기/끄기', en: 'Translator on/off', ja: '翻訳機のオン/オフ', zh: '翻译机开/关', th: 'เปิด/ปิดเครื่องแปล', vi: 'Bật/tắt trình dịch', es: 'Traductor encendido/apagado', ru:'Переводчик вкл/выкл' },
    speaker: { ko: '스피커', en: 'Speaker', ja: 'スピーカー', zh: '扬声器', th: 'ลำโพง', vi: 'Loa', es: 'Altavoz', ru:'Спикер' },
    speakerShort: { ko: '스피커', en: 'Speak', ja: 'スピーカー', zh: '扬声器', th: 'ลำโพง', vi: 'Loa', es: 'Voz', ru:'Говорить' },
    speakerTip: { ko: '스피커 켜기/끄기', en: 'Speaker on/off', ja: 'スピーカーのオン/オフ', zh: '扬声器开/关', th: 'เปิด/ปิดลำโพง', vi: 'Bật/tắt loa', es: 'Altavoz encendido/apagado', ru:'Динамик вкл/выкл' }
  };
  function t423(k) {
    var row = T[k]; if (!row) return k;
    var l = lang423();
    return String(row[l] || row.en || row.ko || k);
  }
  window.jb423L10n = { lang: lang423, term: function (k) { return t423(k); }, dict: T, t: t423 };

  /* =====================================================================
     CSS
     ===================================================================== */
  function css423() {
    var s = '';
    /* 129 — 화면 위 고정 [대기 모드 · 다시 시작] 버튼 (3분할/오너 화면 최상위) */
    s += '#v423StandbyBtn{position:fixed;left:50%;top:calc(10px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:100140;display:none;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 18px;border-radius:999px;border:1.5px solid #FDE68A;background:linear-gradient(135deg,#1F2937,#111827);color:#FDE68A;font-family:inherit;font-size:14px;font-weight:900;letter-spacing:-.2px;white-space:nowrap;box-shadow:0 8px 24px rgba(0,0,0,.4);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
         '#v423StandbyBtn.on{display:inline-flex}' +
         '#v423StandbyBtn:active{transform:translateX(-50%) scale(.96)}' +
         '#v423StandbyBtn .v423SbDot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#FBBF24;box-shadow:0 0 0 3px rgba(251,191,36,.25)}';
    /* 공통 오버레이 · 메뉴 · 확인창 · 입력창 */
    s += '.v423Ov{position:fixed;inset:0;z-index:100450;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.52);padding:16px;font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif}' +
         '.v423Ov[hidden]{display:none !important}' +
         '.v423Card{width:100%;max-width:340px;max-height:82vh;overflow-y:auto;background:#FFFFFF;color:#111318;border-radius:18px;padding:14px;box-sizing:border-box;box-shadow:0 20px 50px rgba(0,0,0,.34);display:flex;flex-direction:column;gap:7px}' +
         'html[data-theme="dark"] .v423Card{background:#161A22;color:#F2F4F8}' +
         '.v423Head{display:flex;align-items:center;gap:8px;padding:2px 2px 4px}' +
         '.v423Head b{flex:1 1 auto;min-width:0;font-size:15px;font-weight:900;line-height:1.3;word-break:keep-all;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         '.v423X{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.16);color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         '.v423Row{display:flex;flex-direction:column;align-items:flex-start;gap:1px;width:100%;min-height:48px;padding:8px 10px;border-radius:12px;border:1.5px solid rgba(128,128,128,.22);background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
         '.v423Row b{font-size:13.5px;font-weight:900}' +
         '.v423Row small{font-size:11px;font-weight:700;opacity:.7}' +
         '.v423Row.danger b{color:#B91C1C}' +
         'html[data-theme="dark"] .v423Row.danger b{color:#FCA5A5}' +
         '.v423Desc{margin:0 2px;font-size:12.5px;font-weight:800;line-height:1.5;color:#475569;word-break:keep-all}' +
         'html[data-theme="dark"] .v423Desc{color:#BAC2CF}' +
         '.v423In{width:100%;min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:#fff;color:#111318;font-family:inherit;font-size:14px;font-weight:800;box-sizing:border-box}' +
         'html[data-theme="dark"] .v423In{background:#11151C;color:#F2F4F8;border-color:#2B313C}' +
         '.v423Btns{display:flex;gap:8px;margin-top:3px}' +
         '.v423Btns button{flex:1 1 0;min-width:0;min-height:44px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         '.v423Btns button.v423Pri{background:linear-gradient(135deg,#FFE08A,#F5B301);border-color:#2B2110;color:#2B1D00}' +
         '.v423Btns button.v423Danger{background:#DC2626;border-color:#B91C1C;color:#fff}' +
         '.v423Colors{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}' +
         '.v423Color{display:flex;align-items:center;gap:8px;min-height:46px;padding:0 10px;border-radius:12px;border:1.5px solid rgba(128,128,128,.25);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v423Color i{flex:none;width:22px;height:22px;border-radius:50%;border:1.5px solid rgba(0,0,0,.15)}' +
         '.v423Color.on{border-color:#111318;box-shadow:0 0 0 2px rgba(17,19,24,.12)}';
    /* v423 ② POS [메뉴 등록] 5버튼 한 줄 고정 + [추천] 배지 */
    s += '#v417Pos .v419MngActs{display:flex !important;flex-wrap:nowrap !important;gap:3px !important;align-items:stretch}' +
         '#v417Pos .v419MngActs button{flex:1 1 0 !important;min-width:0 !important;width:auto !important;padding:0 2px !important;font-size:10px !important;letter-spacing:-.3px;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis}' +
         '#v417Pos .v419MngActs .v421MngDel{flex:1 1 0 !important}' +
         '#v417Pos .v419MngActs button.v423Feat.on{border-color:#C9A227;background:#FFF7D6;color:#7C4A03}' +
         'html[data-theme="dark"] #v417Pos .v419MngActs button.v423Feat.on{background:#3A2E10;border-color:#B8860B;color:#FDE68A}' +
         '#v417Pos .v419Tile .v423FeatBadge{position:absolute;left:4px;top:4px;z-index:2;display:inline-flex;align-items:center;padding:0 5px;border-radius:999px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#3B2600;font-style:normal;font-size:9px;font-weight:900;line-height:15px;box-shadow:0 1px 4px rgba(0,0,0,.18)}';
    /* 128 — AI 렌즈 ✕ 결과 닫기 ↔ 모달 ✕(v375LiveX) 겹침 해소 */
    s += '#liveFullModal.v423LensXOn #v380ResultX{margin-right:52px !important}' +
         '#liveFullModal #v375LiveX{z-index:1372}' +
         '#liveFullModal.v423LensXOn #v224LiveStack{padding-right:2px}';
    /* v423 ④ 지점 칩 작은 상태 태그 */
    s += '#v389ShopChips .v423ChipTag{display:inline-block;margin-left:4px;padding:0 4px;border-radius:999px;background:#FEE2E2;color:#991B1B;font-style:normal;font-size:8.5px;font-weight:900;line-height:13px;vertical-align:middle}' +
         'html[data-theme="dark"] #v389ShopChips .v423ChipTag{background:#3B0A0A;color:#FCA5A5}' +
         '.v423ShopMgmtBtn{flex:none;min-height:26px;padding:0 9px;border-radius:999px;border:1.5px solid #B45309;background:#FFF7ED;color:#9A3412;font-family:inherit;font-size:10.5px;font-weight:900;white-space:nowrap;cursor:pointer}' +
         'html[data-theme="dark"] .v423ShopMgmtBtn{background:#3A1D0A;border-color:#D97706;color:#FED7AA}';
    /* 149 — BeeChat 하단 탭 중앙 [다이얼] 아이콘 */
    s += '#ch3Tabs5 #v423DialTab{position:relative;flex:1;min-width:0}' +
         '#ch3Tabs5 #v423DialTab i{display:flex;align-items:center;justify-content:center;width:23px;height:23px;font-style:normal;line-height:1}' +
         '#ch3Tabs5 #v423DialTab i svg{width:22px;height:22px;display:block}' +
         '#ch3Tabs5 #v423DialTab .ch3-tablab{font-size:12px;font-weight:800;line-height:1.1;white-space:nowrap}' +
         '#ch3Tabs5 #v423DialTab.on{color:#2B2110;background:#FFF3C2}' +
         'html[data-theme="dark"] #ch3Tabs5 #v423DialTab.on{color:#F2F4F8;background:#3B3413}' +
         '#ch3App.v403Split #ch3Tabs5 #v423DialTab .ch3-tablab{font-size:9.5px}' +
         /* 150 — 도크 [번역기]·[스피커] 버튼 라벨 폭 안정 */
         '#v402Dock #v402DockHands .v404Lb,#v402Dock #v402DockTts .v404Lb{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}';
    /* v423 151 — 하단 도크 중앙 [v] 접기 손잡이 슬림화 (세로 11px 얇은 알약 · 다이얼 라벨 가림 0) */
    s += 'html.v402DockOn #v402Dock #v408DockToggle{top:-11px !important;width:44px !important;min-width:44px !important;height:11px !important;min-height:11px !important;max-height:11px !important;padding:0 !important;border-width:1.5px !important;border-bottom:0 !important;border-radius:8px 8px 0 0 !important;font-size:0 !important;line-height:0 !important;overflow:visible !important;display:flex !important;align-items:center !important;justify-content:center !important;box-shadow:0 -2px 5px rgba(15,23,42,.10) !important}' +
         'html.v402DockOn #v402Dock #v408DockToggle::before{content:"";position:absolute;left:-6px;right:-6px;top:-4px;bottom:-6px}' +
         'html.v402DockOn #v402Dock #v408DockToggle::after{content:"";display:block;width:0 !important;height:0 !important;border-left:4px solid transparent;border-right:4px solid transparent;border-top:4px solid #7A6A45;transform-origin:50% 50%}' +
         'html[data-theme="dark"].v402DockOn #v402Dock #v408DockToggle::after{border-top-color:#FDE68A}' +
         'html.v408DockMin.v402DockOn #v402Dock #v408DockToggle::after{transform:rotate(180deg)}' +
         'html.v408DockMin.v402DockOn #v402Dock #v408DockToggle{top:-11px !important;width:44px !important;min-width:44px !important;height:11px !important;min-height:11px !important;max-height:11px !important;border:1.5px solid #E3CF92 !important;border-bottom:0 !important;border-radius:8px 8px 0 0 !important;background:#FFFDF5 !important}' +
         'html[data-theme="dark"].v408DockMin.v402DockOn #v402Dock #v408DockToggle{background:#1C2028 !important;border-color:#92610C !important}';
    /* v423 151 — 도크가 켜진 BeeChat 하단 탭바: 슬림 손잡이(11px) 위로 [다이얼] 라벨이 100% 보이게 아래 여백 확보 */
    s += 'html.v402DockOn #ch3App .ch3-tabs{padding-bottom:12px !important}';
    /* v423 152 — 상단 3분할/2분할 슬롯 전환 바(1 예약 현황 v - …) 제거: 높이 0 · 숨김 (내부 슬롯 좌표/폭 계산은 유지) */
    s += '.v417Bar{height:0 !important;min-height:0 !important;max-height:0 !important;padding:0 !important;border:0 !important;overflow:hidden !important;visibility:hidden !important;pointer-events:none !important}' +
         '#v417Bars{height:0 !important;min-height:0 !important;overflow:visible !important}';
    /* 121·122 롱프레스 표시 */
    s += '#ch3Msgs .ch3-msg.v423LpTgt{filter:brightness(.94)}';
    return s;
  }
  function injectCss423() {
    try {
      if (el('v423Css')) return;
      var st = document.createElement('style'); st.id = 'v423Css'; st.textContent = css423();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     129번 — 오너 모드 대기 시 화면 위 고정 [대기 모드 · 다시 시작] 버튼
     ===================================================================== */
  function ownerStandby423() {
    try {
      if (!(window.jb410OwnerMode && typeof jb410OwnerMode.isOn === 'function' && jb410OwnerMode.isOn())) return false;
      var v = V318();
      if (!(v && typeof v.isPaused === 'function' && v.isPaused())) return false;
      if (typeof v.ownerHandsfreeOn === 'function') return !!v.ownerHandsfreeOn();
      return true;
    } catch (e) { return false; }
  }
  function ensureStandbyBtn423() {
    try {
      var b = el('v423StandbyBtn');
      var on = ownerStandby423();
      if (!on) { if (b && b.classList) b.classList.remove('on'); return false; }
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.id = 'v423StandbyBtn';
        b.innerHTML = '<span class="v423SbDot" aria-hidden="true"></span><span class="v423SbTx"></span>';
        b.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          try { var v0 = V318(); if (v0 && typeof v0.resume === 'function') v0.resume(); } catch (e1) { }
          try { b.classList.remove('on'); } catch (e2) { }
        }, false);
        (document.body || document.documentElement).appendChild(b);
      }
      var lab = t423('standby');
      var tx = b.querySelector ? b.querySelector('.v423SbTx') : null;
      if (tx && tx.textContent !== lab) tx.textContent = lab;
      if (b.getAttribute('aria-label') !== t423('standbyAria')) b.setAttribute('aria-label', t423('standbyAria'));
      if (b.classList && !b.classList.contains('on')) b.classList.add('on');
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     128번 — AI 렌즈 ✕ 겹침 해소
     ===================================================================== */
  function applyLensX423() {
    try {
      var live = el('liveFullModal'); if (!live || !live.classList) return false;
      var x = el('v375LiveX');
      var on = !!(x && !x.hidden);
      if (on && !live.classList.contains('v423LensXOn')) live.classList.add('v423LensXOn');
      else if (!on && live.classList.contains('v423LensXOn')) live.classList.remove('v423LensXOn');
      return on;
    } catch (e) { return false; }
  }

  /* =====================================================================
     공통 오버레이
     ===================================================================== */
  function buildOv423(id) {
    var ov = el(id); if (ov) return ov;
    ov = document.createElement('div'); ov.id = id; ov.className = 'v423Ov'; ov.hidden = true;
    ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true');
    ov.innerHTML = '<div class="v423Card" id="' + id + 'Card"></div>';
    (document.body || document.documentElement).appendChild(ov);
    ov.addEventListener('click', function (ev) { try { if (ev.target === ov) ov.hidden = true; } catch (e) { } }, false);
    return ov;
  }
  function closeOv423(id) { var o = el(id); if (o) { o.hidden = true; return true; } return false; }
  function openMenuOv423(id, title, rows, onPick) {
    var ov = buildOv423(id); var card = el(id + 'Card'); if (!card) return false;
    var h = '<div class="v423Head"><b>' + esc(title || '') + '</b><button type="button" class="v423X" data-v423-ov="close" aria-label="' + esc(t423('close')) + '">✕</button></div>';
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i] || {};
      h += '<button type="button" class="v423Row' + (r.cls ? ' ' + r.cls : '') + '" data-v423-ovpick="' + esc(r.act || '') + '"><b>' + esc(r.label || '') + '</b>' + (r.sub ? '<small>' + esc(r.sub) + '</small>' : '') + '</button>';
    }
    h += '<div class="v423Btns"><button type="button" data-v423-ov="close">' + esc(t423('cancel')) + '</button></div>';
    card.innerHTML = h;
    card.onclick = function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var cl = tg.closest('[data-v423-ov="close"]'); if (cl) { closeOv423(id); return; }
        var pk = tg.closest('[data-v423-ovpick]'); if (!pk) return;
        var act = String(pk.getAttribute('data-v423-ovpick') || '');
        closeOv423(id);
        if (typeof onPick === 'function') onPick(act);
      } catch (e) { }
    };
    ov.hidden = false;
    return true;
  }
  function openPromptOv423(id, title, value, ph, onSave) {
    var ov = buildOv423(id); var card = el(id + 'Card'); if (!card) return false;
    card.innerHTML = '<div class="v423Head"><b>' + esc(title || '') + '</b><button type="button" class="v423X" data-v423-ov="close" aria-label="' + esc(t423('close')) + '">✕</button></div>' +
      '<input type="text" class="v423In" id="' + id + 'In" maxlength="40" placeholder="' + esc(ph || '') + '" value="' + esc(value || '') + '">' +
      '<div class="v423Btns"><button type="button" data-v423-ov="close">' + esc(t423('cancel')) + '</button><button type="button" class="v423Pri" data-v423-ov="save">' + esc(t423('save')) + '</button></div>';
    var doSave = function () {
      var inp = el(id + 'In'); var v = inp ? String(inp.value || '').replace(/\s+/g, ' ').trim() : '';
      if (!v) { try { inp.focus(); } catch (e0) { } return; }
      closeOv423(id);
      if (typeof onSave === 'function') onSave(v);
    };
    card.onclick = function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('[data-v423-ov="save"]')) { doSave(); return; }
        if (tg.closest('[data-v423-ov="close"]')) closeOv423(id);
      } catch (e) { }
    };
    var inp = el(id + 'In');
    if (inp) inp.onkeydown = function (ev) { try { if (ev && ev.key === 'Enter') { ev.preventDefault(); doSave(); } } catch (e1) { } };
    ov.hidden = false;
    try { setTimeout(function () { var i2 = el(id + 'In'); if (i2) { i2.focus(); try { i2.select(); } catch (e2) { } } }, 60); } catch (e3) { }
    return true;
  }
  function openConfirmOv423(id, title, desc, okLabel, onOk, danger) {
    var ov = buildOv423(id); var card = el(id + 'Card'); if (!card) return false;
    card.innerHTML = '<div class="v423Head"><b>' + esc(title || '') + '</b><button type="button" class="v423X" data-v423-ov="close" aria-label="' + esc(t423('close')) + '">✕</button></div>' +
      '<p class="v423Desc">' + esc(desc || '') + '</p>' +
      '<div class="v423Btns"><button type="button" data-v423-ov="close">' + esc(t423('cancel')) + '</button><button type="button" class="' + (danger === false ? 'v423Pri' : 'v423Danger') + '" data-v423-ov="ok">' + esc(okLabel || t423('ok')) + '</button></div>';
    card.onclick = function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('[data-v423-ov="ok"]')) { closeOv423(id); if (typeof onOk === 'function') onOk(); return; }
        if (tg.closest('[data-v423-ov="close"]')) closeOv423(id);
      } catch (e) { }
    };
    ov.hidden = false;
    return true;
  }

  /* =====================================================================
     121번 — 예약 대화방(BeeChat [가게]) 통째로 삭제 (숨김 저장 · 재렌더)
     ===================================================================== */
  var LS_BKROOM_HIDE = 'jb423_hidden_bkrooms_v1';
  function bkHiddenMap423() { var o = lsJson(LS_BKROOM_HIDE, {}); return (o && typeof o === 'object') ? o : {}; }
  function isBkRoomHidden423(rid) { rid = String(rid || ''); if (!rid) return false; return !!bkHiddenMap423()[rid]; }
  function filterBkRooms423(arr) {
    var out = []; if (!Array.isArray(arr)) return out;
    var hid = bkHiddenMap423();
    for (var i = 0; i < arr.length; i++) { var it = arr[i]; if (!it) continue; if (hid[String(it.roomId || '')]) continue; out.push(it); }
    return out;
  }
  function askDelBkRoom423(rid) {
    rid = String(rid || ''); if (!rid) return false;
    return openConfirmOv423('v423ConfBkRoom', t423('delRoomTitle'), t423('delRoomDesc'), t423('del'), function () { delBkRoom423(rid); });
  }
  function delBkRoom423(rid) {
    rid = String(rid || ''); if (!rid) return false;
    var m = bkHiddenMap423(); m[rid] = Date.now(); lsJsonSet(LS_BKROOM_HIDE, m);
    try { var W = W389S(); if (W) { if (W.msgUnseen) { delete W.msgUnseen[rid]; } if (W.msgLast) { delete W.msgLast[rid]; } } } catch (e0) { }
    /* 활성 예약 대화방이었다면 닫는다 */
    try {
      var st = CH3S(); if (st && String(st.roomId || '') === rid && st.view === 'room') {
        var jr = J381(); if (jr && jr.room && typeof jr.room.close === 'function') jr.room.close();
      }
    } catch (e1) { }
    /* DOM 즉시 제거 + 상태 기반 목록 렌더 */
    try {
      var rows = qsa('[data-v393-bkroom]');
      for (var i = 0; i < rows.length; i++) if (String(rows[i].getAttribute('data-v393-bkroom') || '') === rid && rows[i].parentNode) rows[i].parentNode.removeChild(rows[i]);
    } catch (e2) { }
    try { var M = CH3(); if (M && typeof M.render === 'function') M.render(); } catch (e3) { }
    try { var u = U421(); if (u && u.shop && u.shop.apply) u.shop.apply(); } catch (e4) { }
    try { var w = W389(); if (w && w.badges && w.badges.sync) w.badges.sync(); } catch (e5) { }
    try { var l = window.__v423RoomDelLog = window.__v423RoomDelLog || []; l.push({ roomId: rid, at: Date.now(), persisted: isBkRoomHidden423(rid) }); } catch (e6) { }
    toast(t423('delRoomDone'));
    return true;
  }
  function wrapChatRooms423() {
    try {
      var w = W389(); if (!w || !w.chatRooms) return false;
      var cr = w.chatRooms;
      if (cr.items && !cr.items.__v423w) {
        var oi = cr.items;
        var wi = function () { return filterBkRooms423(oi.apply(this, arguments)); };
        wi.__v423w = true; cr.items = wi;
      }
      if (cr.rows && !cr.rows.__v423w) {
        var or = cr.rows;
        var wr = function () { return filterBkRooms423(or.apply(this, arguments)); };
        wr.__v423w = true; cr.rows = wr;
      }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     122번 — BeeChat 1:1 개별 메시지 삭제
     ===================================================================== */
  var LS_MSG_DEL = 'jb423_deleted_msgs_v1';
  function msgDelMap423() { var o = lsJson(LS_MSG_DEL, {}); return (o && typeof o === 'object') ? o : {}; }
  function msgDeleted423(rid, mid) { var m = msgDelMap423()[String(rid || '')]; return !!(m && m[String(mid || '')]); }
  function markMsgDeleted423(rid, mid) {
    var m = msgDelMap423(); var r = String(rid || ''); if (!m[r] || typeof m[r] !== 'object') m[r] = {};
    m[r][String(mid || '')] = Date.now(); lsJsonSet(LS_MSG_DEL, m);
  }
  function filterStateMsgs423(st) {
    try {
      if (!st || st.view !== 'room' || !st.roomId) return;
      var map = msgDelMap423()[String(st.roomId)]; if (!map) return;
      var arr = st.messages || []; var out = [];
      for (var i = 0; i < arr.length; i++) { var m = arr[i]; if (m && map[String(m.id || '')]) continue; out.push(m); }
      if (out.length !== arr.length) st.messages = out;
    } catch (e) { }
  }
  function isPersonalRoom423() {
    try {
      var st = CH3S(); if (!st || st.view !== 'room' || !st.roomId) return false;
      var r = st.room || {}; var ty = String(r.type || r.kind || '').toLowerCase();
      if (ty === 'group' || ty === 'meet' || ty === 'flash' || r.isGroup) return false;
      return true;
    } catch (e) { return false; }
  }
  function askDelMsg423(mid) {
    mid = String(mid || ''); if (!mid) return false;
    if (!isPersonalRoom423()) return false;
    return openConfirmOv423('v423ConfMsg', t423('delMsgTitle'), t423('delMsgDesc'), t423('del'), function () { delMsg423(mid); });
  }
  function delMsg423(mid) {
    mid = String(mid || ''); if (!mid) return false;
    var st = CH3S(); if (!st || !st.roomId) return false;
    var rid = String(st.roomId);
    var arr = st.messages || []; var hit = false; var out = [];
    for (var i = 0; i < arr.length; i++) {
      var m = arr[i];
      if (m && String(m.id || '') === mid) { hit = true; continue; }
      out.push(m);
    }
    if (!hit) { toast(t423('delMsgNone')); return false; }
    st.messages = out;
    markMsgDeleted423(rid, mid);
    try { var M = CH3(); if (M && M.cache && typeof M.cache.saveRoom === 'function') M.cache.saveRoom(rid, st.room, out); } catch (e0) { }
    try {
      var nodes = qsa('#ch3Msgs .ch3-msg[data-mid]');
      for (var k = 0; k < nodes.length; k++) if (String(nodes[k].getAttribute('data-mid') || '') === mid && nodes[k].parentNode) nodes[k].parentNode.removeChild(nodes[k]);
    } catch (e1) { }
    try { var M2 = CH3(); if (M2 && typeof M2.render === 'function') M2.render(); } catch (e2) { }
    /* 워커에 메시지 삭제 API 가 있으면 함께 알린다 (없어도 로컬 삭제는 유지) */
    try {
      var url = WORKER + '/ch3/rooms/' + encodeURIComponent(rid) + '/messages/' + encodeURIComponent(mid);
      var headers = { 'Content-Type': 'application/json' };
      try { if (typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers) || headers; } catch (eH) { }
      if (typeof fetch === 'function') fetch(url, { method: 'DELETE', headers: headers }).then(function (r) {
        try { var l = window.__v423MsgApiLog = window.__v423MsgApiLog || []; l.push({ roomId: rid, mid: mid, status: r.status, at: Date.now() }); } catch (eL) { }
      }, function (err) {
        try { var l2 = window.__v423MsgApiLog = window.__v423MsgApiLog || []; l2.push({ roomId: rid, mid: mid, status: 0, err: String((err && err.name) || 'network'), at: Date.now() }); } catch (eL2) { }
      });
    } catch (e3) { }
    try { var l3 = window.__v423MsgDelLog = window.__v423MsgDelLog || []; l3.push({ roomId: rid, mid: mid, at: Date.now(), persisted: msgDeleted423(rid, mid) }); } catch (e4) { }
    toast(t423('delMsgDone'));
    return true;
  }
  function wrapCh3Render423() {
    try {
      var M = CH3(); if (!M || typeof M.render !== 'function' || M.render.__v423w) return !!M;
      var orig = M.render;
      var w = function () { try { filterStateMsgs423(CH3S()); } catch (e0) { } var r0 = orig.apply(this, arguments); try { ensureDialTab423(); } catch (e0b) { } try { applyRename150423(); } catch (e0c) { } return r0; };
      w.__v423w = true; M.render = w;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     롱프레스 감지 (지점 칩 · POS 섹션 칩 · 예약 대화방 · 1:1 메시지)
     ===================================================================== */
  var LP = { tmr: 0, x: 0, y: 0, kind: '', target: null, firedAt: 0 };
  function lpCancel423() { if (LP.tmr) { try { clearTimeout(LP.tmr); } catch (e) { } LP.tmr = 0; } LP.kind = ''; LP.target = null; }
  function lpTargetOf423(tg) {
    if (!tg || !tg.closest) return null;
    var c = tg.closest('#v389ShopChips [data-v389="shopchip"][data-id]');
    if (c && String(c.getAttribute('data-id') || '')) return { kind: 'shop', node: c };
    c = tg.closest('#v419PosCats .v419Cat[data-v419-cat]');
    if (c) { var cat = String(c.getAttribute('data-v419-cat') || ''); if (cat && cat.indexOf('__') !== 0) return { kind: 'sec', node: c }; }
    c = tg.closest('#ch3App .ch3-room[data-v393-bkroom]');
    if (c) return { kind: 'bkroom', node: c };
    c = tg.closest('#ch3Msgs .ch3-msg[data-mid]');
    if (c) return { kind: 'msg', node: c };
    return null;
  }
  function onLpDown423(ev) {
    try {
      if (!ev || (ev.button != null && ev.button !== 0)) return;
      var hit = lpTargetOf423(ev.target); if (!hit) return;
      lpCancel423();
      LP.x = Number(ev.clientX) || 0; LP.y = Number(ev.clientY) || 0; LP.kind = hit.kind; LP.target = hit.node;
      LP.tmr = setTimeout(function () {
        try {
          LP.tmr = 0; LP.firedAt = Date.now();
          var n = LP.target; var kind = LP.kind;
          if (!n) return;
          if (kind === 'shop') openShopChipMenu423(String(n.getAttribute('data-id') || ''));
          else if (kind === 'sec') openSecMenu423(String(n.getAttribute('data-v419-cat') || ''));
          else if (kind === 'bkroom') askDelBkRoom423(String(n.getAttribute('data-v393-bkroom') || ''));
          else if (kind === 'msg') askDelMsg423(String(n.getAttribute('data-mid') || ''));
        } catch (e0) { }
      }, 480);
    } catch (e) { }
  }
  function onLpMove423(ev) {
    if (!LP.tmr) return;
    var dx = (Number(ev.clientX) || 0) - LP.x, dy = (Number(ev.clientY) || 0) - LP.y;
    if ((dx * dx + dy * dy) > 500) lpCancel423();
  }
  function onLpUp423() { lpCancel423(); }
  function onLpClickSuppress423(ev) {
    try {
      if (!LP.firedAt || (Date.now() - LP.firedAt) > 650) return;
      var tg = ev && ev.target;
      if (tg && tg.closest && tg.closest('.v423Ov')) return;
      if (tg && tg.closest && tg.closest('#v423StandbyBtn,#v423ShopMgmtBtn')) return;
      ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
      LP.firedAt = 0;
    } catch (e) { }
  }

  /* =====================================================================
     v423 ④ — 예약 현황 지점 칩 롱프레스 4종 + [가게 관리] 헤더 버튼
     ===================================================================== */
  var LS_MGMT = 'jb423_shop_mgmt_v1';
  var BRANCH_HEX = { '1': '#2563EB', '2': '#D97706', '3': '#059669', '4': '#7C3AED' };
  function mgmtAll423() { var o = lsJson(LS_MGMT, {}); return (o && typeof o === 'object') ? o : {}; }
  function mgmtOf423(sid) { var a = mgmtAll423(); var m = a[String(sid || '')]; return (m && typeof m === 'object') ? m : {}; }
  function mgmtSet423(sid, patch) {
    var a = mgmtAll423(); var k = String(sid || ''); var cur = (a[k] && typeof a[k] === 'object') ? a[k] : {};
    for (var x in patch) if (Object.prototype.hasOwnProperty.call(patch, x)) cur[x] = patch[x];
    a[k] = cur; lsJsonSet(LS_MGMT, a); return cur;
  }
  function ownerState423() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function ownerShops423() { var O = ownerState423(); var arr = (O && Array.isArray(O.shops)) ? O.shops : [];
    try { if (arr.length && typeof window.jb438SortShops === 'function') arr = window.jb438SortShops(arr); } catch (eS) { }
    return arr; }
  function shopObj423(sid) {
    sid = String(sid || ''); if (!sid) return null;
    var arr = ownerShops423();
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || arr[i]._draftId || '') === sid) return arr[i];
    try { if (window.jb406Ux && typeof window.jb406Ux.shopById === 'function') { var s0 = window.jb406Ux.shopById(sid); if (s0) return s0; } } catch (e0) { }
    try { var W = W389S(); if (W && W.shop && String(W.shop.shopId || '') === sid) return W.shop; } catch (e1) { }
    var O = ownerState423();
    if (O) { if (O.form && String(O.form.shopId || O.form._draftId || '') === sid) return O.form; if (O.shop && String(O.shop.shopId || '') === sid) return O.shop; }
    return null;
  }
  function isClosedToday423(sh) {
    if (!sh) return false;
    if (String(sh.bizStatus || '') === 'closed') return true;
    var a = sh.closedDates; if (!Array.isArray(a)) return false;
    return a.indexOf(todayStr()) >= 0;
  }
  function syncShopLocal423(sid, patch) {
    try {
      var O = ownerState423();
      if (O) {
        if (O.form && String(O.form.shopId || O.form._draftId || '') === sid) { for (var k in patch) if (Object.prototype.hasOwnProperty.call(patch, k)) O.form[k] = patch[k]; }
        if (O.shop && String(O.shop.shopId || '') === sid) { for (var k2 in patch) if (Object.prototype.hasOwnProperty.call(patch, k2)) O.shop[k2] = patch[k2]; }
        var arr = O.shops || [];
        for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || arr[i]._draftId || '') === sid) { for (var k3 in patch) if (Object.prototype.hasOwnProperty.call(patch, k3)) arr[i][k3] = patch[k3]; }
      }
    } catch (e0) { }
    try { var W = W389S(); if (W && W.shop && String(W.shop.shopId || '') === sid) { for (var k4 in patch) if (Object.prototype.hasOwnProperty.call(patch, k4)) W.shop[k4] = patch[k4]; } } catch (e1) { }
    try { var j = J381(); var R = j && j.book && j.book.state ? j.book.state() : null; var rs = (R && R.shops) || []; for (var x = 0; x < rs.length; x++) if (rs[x] && String(rs[x].shopId || '') === sid) { for (var k5 in patch) if (Object.prototype.hasOwnProperty.call(patch, k5)) rs[x][k5] = patch[k5]; } } catch (e2) { }
  }
  function ownerPatch423(sid, body, tag) {
    var full = { shopId: sid }; for (var k in body) if (Object.prototype.hasOwnProperty.call(body, k)) full[k] = body[k];
    try {
      var j = J381(); var a = j && j.api;
      if (!a || typeof a.ownerShopPatch !== 'function') { try { var l0 = window.__v423ShopLog = window.__v423ShopLog || []; l0.push({ tag: tag, sid: sid, api: 'none', at: Date.now() }); } catch (e0) { } return Promise.resolve({ ok: false, offline: true }); }
      var p = a.ownerShopPatch(full);
      if (p && typeof p.then === 'function') p.then(function (r) {
        try { var l = window.__v423ShopLog = window.__v423ShopLog || []; l.push({ tag: tag, sid: sid, ok: !!(r && r.ok !== false), at: Date.now() }); } catch (e1) { }
      }, function (err) {
        try { var l2 = window.__v423ShopLog = window.__v423ShopLog || []; l2.push({ tag: tag, sid: sid, ok: false, err: String((err && err.name) || 'net'), at: Date.now() }); } catch (e2) { }
      });
      return p || Promise.resolve({ ok: false });
    } catch (e) { return Promise.resolve({ ok: false }); }
  }
  function rerenderShop423() {
    try { var w = W389(); if (w && typeof w._render === 'function') w._render(); } catch (e0) { }
    try { var u = U421(); if (u && u.shop && u.shop.apply) u.shop.apply(); } catch (e1) { }
    try { var c = CH3(); if (c && typeof c.render === 'function') c.render(); } catch (e2) { }
    try { var t = window.jb402TabletDesktop; if (t && t.sync) t.sync(); } catch (e3) { }
    try { applyChipTags423(); } catch (e4) { }
  }
  function openShopChipMenu423(sid) {
    sid = String(sid || ''); if (!sid) return false;
    var sh = shopObj423(sid); var nm = sh ? String(sh.name || '') : '';
    var m = mgmtOf423(sid); var closed = isClosedToday423(sh);
    var rows = [
      { act: 'rename', label: t423('rename'), sub: nm },
      { act: 'holiday', label: t423('holiday'), sub: closed ? t423('stateClosed') : t423('stateOpen') },
      { act: 'pause', label: t423('pauseBook'), sub: m.paused ? t423('statePaused') : t423('stateActive') },
      { act: 'color', label: t423('branchColor'), sub: '' }
    ];
    return openMenuOv423('v423ShopMenu', nm || t423('shopManage'), rows, function (act) { onShopMenuPick423(sid, act); });
  }
  function onShopMenuPick423(sid, act) {
    if (act === 'rename') {
      var sh = shopObj423(sid);
      openPromptOv423('v423ShopRename', t423('renameShopTitle'), sh ? String(sh.name || '') : '', t423('renameShopPh'), function (nm) { renameShop423(sid, nm); });
    } else if (act === 'holiday') {
      toggleHoliday423(sid);
    } else if (act === 'pause') {
      togglePauseBook423(sid);
    } else if (act === 'color') {
      openColorOv423(sid);
    }
  }
  function renameShop423(sid, nm) {
    sid = String(sid || ''); nm = String(nm || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    if (!sid || !nm) { toast(t423('shopNameEmpty')); return false; }
    syncShopLocal423(sid, { name: nm });
    ownerPatch423(sid, { name: nm }, 'rename').then(function (r) {
      if (r && r.ok === false && !r.offline) toast(t423('shopRenameFail'));
    }, function () { });
    try {
      var chips = qsa('#v389ShopChips [data-v389="shopchip"]');
      for (var i = 0; i < chips.length; i++) if (String(chips[i].getAttribute('data-id') || '') === sid) chips[i].setAttribute('title', nm);
    } catch (e0) { }
    rerenderShop423();
    toast(t423('shopRenamed'));
    return true;
  }
  function toggleHoliday423(sid) {
    var sh = shopObj423(sid); if (!sh) { toast(t423('holidayFail')); return false; }
    var wasClosed = isClosedToday423(sh);
    var td = todayStr();
    var arr = Array.isArray(sh.closedDates) ? sh.closedDates.slice() : [];
    var ix = arr.indexOf(td);
    if (wasClosed) { if (ix >= 0) arr.splice(ix, 1); } else { if (ix < 0) arr.push(td); }
    var newBiz = wasClosed ? 'open' : 'closed';
    syncShopLocal423(sid, { closedDates: arr, bizStatus: newBiz });
    ownerPatch423(sid, { bizStatus: newBiz, closedDates: arr }, 'holiday').then(function (r) {
      if (r && r.ok === false && !r.offline) toast(t423('holidayFail'));
    }, function () { });
    rerenderShop423();
    toast(wasClosed ? t423('todayClosedOff') : t423('todayClosedOn'));
    return true;
  }
  function togglePauseBook423(sid) {
    var m = mgmtOf423(sid); var next = !m.paused;
    mgmtSet423(sid, { paused: next });
    ownerPatch423(sid, { bookingPaused: next }, 'pause');
    rerenderShop423();
    toast(next ? t423('pauseOn') : t423('pauseOff'));
    return true;
  }
  function openColorOv423(sid) {
    var ov = buildOv423('v423ColorOv'); var card = el('v423ColorOvCard'); if (!card) return false;
    var cur = String(mgmtOf423(sid).color || '');
    var cols = [['1', '#2563EB', 'colorBlue'], ['2', '#D97706', 'colorAmber'], ['3', '#059669', 'colorGreen'], ['4', '#7C3AED', 'colorPurple']];
    var h = '<div class="v423Head"><b>' + esc(t423('colorTitle')) + '</b><button type="button" class="v423X" data-v423-ov="close" aria-label="' + esc(t423('close')) + '">✕</button></div><div class="v423Colors">';
    for (var i = 0; i < cols.length; i++) h += '<button type="button" class="v423Color' + (cur === cols[i][0] ? ' on' : '') + '" data-v423-color="' + cols[i][0] + '"><i style="background:' + cols[i][1] + '"></i>' + esc(t423(cols[i][2])) + '</button>';
    h += '</div><div class="v423Btns"><button type="button" data-v423-ov="close">' + esc(t423('cancel')) + '</button></div>';
    card.innerHTML = h;
    card.onclick = function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('[data-v423-ov="close"]')) { closeOv423('v423ColorOv'); return; }
        var cb = tg.closest('[data-v423-color]'); if (!cb) return;
        var idx = String(cb.getAttribute('data-v423-color') || '1');
        closeOv423('v423ColorOv');
        pickBranchColor423(sid, idx);
      } catch (e) { }
    };
    ov.hidden = false; return true;
  }
  function pickBranchColor423(sid, idx) {
    idx = String(idx || '1'); if (!BRANCH_HEX[idx]) idx = '1';
    mgmtSet423(sid, { color: idx });
    applyBranchColor423(sid);
    toast(t423('colorPicked'));
    try { var l = window.__v423ColorLog = window.__v423ColorLog || []; l.push({ sid: sid, idx: idx, at: Date.now() }); } catch (e0) { }
    return true;
  }
  function selectedShopId423() {
    /* v438 P0: 단일 현재 가게(shopId) — 배열 인덱스 없이 shopId 키로만 지점을 본다 */
    try { if (typeof window.jb438CurrentShopId === 'function') { var cid = String(window.jb438CurrentShopId() || ''); if (cid) return cid; } } catch (eH) { }
    try { var W = W389S(); if (W && W.shopFilter) return String(W.shopFilter); if (W && W.shopId) return String(W.shopId); } catch (e0) { }
    return '';
  }
  var lastThemeSent423 = '';
  function applyBranchColor423(sid) {
    try {
      var useSid = String(sid || selectedShopId423() || '');
      var idx = '';
      if (useSid) { var m = mgmtOf423(useSid); if (m && m.color) idx = String(m.color); }
      if (!idx) { try { var u = U421(); if (u && u.theme && typeof u.theme.branchIndex === 'function') idx = String(u.theme.branchIndex()); } catch (e0) { } }
      if (!idx || !BRANCH_HEX[idx]) idx = '1';
      var root = document.documentElement;
      if (root && root.getAttribute('data-v421-branch') !== idx) { try { root.setAttribute('data-v421-branch', idx); } catch (e1) { } }
      var hex = BRANCH_HEX[idx] || BRANCH_HEX['1'];
      if (hex !== lastThemeSent423) {
        lastThemeSent423 = hex;
        try {
          var A = window.AndroidBridge || window.AndroidNative;
          if (A && typeof A.setThemeColor === 'function') { var ok = A.setThemeColor(hex); try { var l = window.__v423ThemeLog = window.__v423ThemeLog || []; l.push({ hex: hex, idx: idx, ok: !!ok, at: Date.now() }); } catch (e2) { } }
        } catch (e3) { }
      }
      return idx;
    } catch (e) { return '1'; }
  }
  function applyChipTags423() {
    try {
      var chips = qsa('#v389ShopChips [data-v389="shopchip"][data-id]');
      for (var i = 0; i < chips.length; i++) {
        var c = chips[i]; var sid = String(c.getAttribute('data-id') || ''); if (!sid) continue;
        var m = mgmtOf423(sid); var sh = shopObj423(sid);
        var del = c.querySelector ? c.querySelector('.v423ChipTag') : null;
        var txt = '';
        if (m.paused) txt = t423('badgePaused');
        else if (isClosedToday423(sh)) txt = t423('badgeClosed');
        if (txt) {
          if (!del) { del = document.createElement('em'); del.className = 'v423ChipTag'; c.appendChild(del); }
          if (del.textContent !== txt) del.textContent = txt;
        } else if (del && del.parentNode) { del.parentNode.removeChild(del); }
      }
    } catch (e) { }
  }
  function ensureShopMgmtBtn423() {
    try {
      var tbar = el('v389Tbar'); if (!tbar) return false;
      var b = el('v423ShopMgmtBtn');
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.id = 'v423ShopMgmtBtn'; b.className = 'v423ShopMgmtBtn';
        b.setAttribute('data-v423-sm', '1');
        var brief = el('v411BriefBtn'); var sp = qs('.v389Tsp', tbar);
        if (brief && brief.parentNode === tbar) tbar.insertBefore(b, brief);
        else if (sp && sp.parentNode === tbar) tbar.insertBefore(b, sp);
        else tbar.appendChild(b);
      }
      var lb = t423('shopManage');
      if (b.textContent !== lb) b.textContent = lb;
      b.setAttribute('aria-label', lb);
      return true;
    } catch (e) { return false; }
  }
  function openShopManage423() {
    try {
      var d = el('v402DockOwner');
      if (d && !d.hidden && d.offsetParent !== null && typeof d.click === 'function') { d.click(); return true; }
    } catch (e0) { }
    try { var p = window.jb400OwnerPip; if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(false); } catch (e1) { }
    try { var j = J381(); if (j && j.owner && typeof j.owner.open === 'function') { j.owner.open(); return true; } } catch (e2) { }
    try { var om = el('v381OwnerModal'); if (om) { om.hidden = false; return true; } } catch (e3) { }
    return false;
  }

  /* =====================================================================
     v423 ⑤ — POS 섹션 칩 롱프레스 [이름 변경] · [삭제] (HoneyWay 동기화)
     ===================================================================== */
  function posShop423() {
    try { if (window.jb406Ux && typeof window.jb406Ux.currentShop === 'function') { var s0 = window.jb406Ux.currentShop(); if (s0 && (s0.sections || s0.name)) return s0; } } catch (e0) { }
    try { var W = W389S(); if (W && W.shop) return W.shop; } catch (e1) { }
    var O = ownerState423(); if (O) { if (O.shop) return O.shop; if (O.form) return O.form; }
    return null;
  }
  function secIndexOf423(catId) {
    var sh = posShop423(); var secs = (sh && Array.isArray(sh.sections)) ? sh.sections : [];
    for (var i = 0; i < secs.length; i++) if (secs[i] && String(secs[i].id || ('sec' + i)) === String(catId)) return i;
    return -1;
  }
  function openSecMenu423(catId) {
    var ix = secIndexOf423(catId); if (ix < 0) return false;
    var sh = posShop423(); var sec = sh.sections[ix]; var nm = String(sec.name || '');
    return openMenuOv423('v423SecMenu', nm, [{ act: 'rename', label: t423('rename') }, { act: 'delete', label: t423('del'), cls: 'danger' }], function (act) {
      if (act === 'rename') openPromptOv423('v423SecRename', t423('renameSecTitle'), nm, t423('renameSecPh'), function (v) { renameSec423(catId, v); });
      else if (act === 'delete') openConfirmOv423('v423SecDel', t423('delSecTitle'), t423('delSecDesc'), t423('del'), function () { deleteSec423(catId); });
    });
  }
  function renameSec423(catId, v) {
    v = String(v || '').replace(/\s+/g, ' ').trim().slice(0, 30);
    if (!v) { toast(t423('secEmpty')); return false; }
    var ix = secIndexOf423(catId); if (ix < 0) return false;
    var sh = posShop423(); sh.sections[ix].name = v;
    try { var u = U417(); if (u && u.pos && typeof u.pos.menuPersist === 'function') u.pos.menuPersist(); } catch (e0) { }
    try { var u2 = U417(); if (u2 && typeof u2.renderPos === 'function') u2.renderPos(true); } catch (e1) { }
    toast(t423('secRenamed'));
    return true;
  }
  function deleteSec423(catId) {
    var ix = secIndexOf423(catId); if (ix < 0) return false;
    var sh = posShop423(); var nm = String((sh.sections[ix] && sh.sections[ix].name) || '');
    sh.sections.splice(ix, 1);
    try { var u = U417(); if (u && u.pos && u.pos.C) { if (String(u.pos.C.cat || '') === String(catId)) u.pos.C.cat = ''; if (u.pos.C.secAddOpen) u.pos.C.secAddOpen = false; } } catch (e0) { }
    try { var u2 = U417(); if (u2 && u2.pos && typeof u2.pos.menuPersist === 'function') u2.pos.menuPersist(); } catch (e1) { }
    try { var u3 = U417(); if (u3 && typeof u3.renderPos === 'function') u3.renderPos(true); } catch (e2) { }
    try { var l = window.__v423SecLog = window.__v423SecLog || []; l.push({ cat: catId, name: nm, op: 'delete', at: Date.now() }); } catch (e3) { }
    toast(t423('delSecDone'));
    return true;
  }

  /* =====================================================================
     v423 ② — POS [메뉴 등록] [추천] 토글 · [숨김] 단축 · 5버튼 한 줄 + 타일 추천 배지
     ===================================================================== */
  function posItemOf423(sid, iid) {
    var secs = [];
    try { var u = U417(); if (u && u.pos && typeof u.pos.menuSections === 'function') secs = u.pos.menuSections() || []; } catch (e0) { }
    for (var i = 0; i < secs.length; i++) {
      if (String(secs[i].id || ('sec' + i)) !== String(sid)) continue;
      var its = secs[i].items || [];
      for (var k = 0; k < its.length; k++) if (its[k] && String(its[k].id || its[k].name) === String(iid)) return its[k];
    }
    return null;
  }
  function itemHidden423(it) { return !!(it && (it.hidden === true || it.hidden === 'true' || it.visible === false)); }
  function itemFeatured423(it) { return !!(it && (it.featured === true || it.featured === 'true' || it.recommended === true)); }
  function enhancePos423() {
    try {
      var pos = el('v417Pos'); if (!pos) return;
      var rows = qsa('.v419MngRow[data-v419-mng]', pos);
      for (var i = 0; i < rows.length; i++) {
        var row = rows[i]; var pv = String(row.getAttribute('data-v419-mng') || '').split('|');
        var it = posItemOf423(pv[0], pv[1]); if (!it) continue;
        var acts = qs('.v419MngActs', row); if (!acts) continue;
        var feat = itemFeatured423(it);
        var fb = qs('[data-v423-feat]', acts);
        if (!fb) {
          fb = document.createElement('button'); fb.type = 'button';
          fb.setAttribute('data-v423-feat', String(pv[0]) + '|' + String(pv[1]));
          fb.className = 'v423Feat';
          if (acts.firstChild) acts.insertBefore(fb, acts.firstChild); else acts.appendChild(fb);
        }
        var fl = t423('recommended');
        if (fb.textContent !== fl) fb.textContent = fl;
        if (fb.classList) { if (feat) fb.classList.add('on'); else fb.classList.remove('on'); }
        if (fb.getAttribute('aria-pressed') !== (feat ? 'true' : 'false')) fb.setAttribute('aria-pressed', feat ? 'true' : 'false');
        var hb = qs('[data-v419-hide]', acts);
        if (hb) {
          var hid = itemHidden423(it);
          var hl = hid ? t423('showAgain') : t423('hide');
          if (hb.textContent !== hl) hb.textContent = hl;
        }
      }
      /* 타일 추천 배지 */
      var tiles = qsa('.v419Tile[data-v419-tile]', pos);
      for (var k = 0; k < tiles.length; k++) {
        var tl = tiles[k]; var tsid = String(tl.getAttribute('data-v419-sec') || ''); var tiid = String(tl.getAttribute('data-v419-tile') || '');
        var tit = posItemOf423(tsid, tiid);
        var bd = qs('.v423FeatBadge', tl);
        if (tit && itemFeatured423(tit)) {
          if (!bd) { bd = document.createElement('em'); bd.className = 'v423FeatBadge'; bd.textContent = t423('recommended'); tl.appendChild(bd); }
        } else if (bd && bd.parentNode) { bd.parentNode.removeChild(bd); }
      }
      /* 힌트 문구 */
      try { var hints = qsa('.v419MngHint', pos); for (var hh = 0; hh < hints.length; hh++) { var ht = hints[hh]; if (ht.getAttribute('data-v423-h') !== '1') { ht.setAttribute('data-v423-h', '1'); } } } catch (eH) { }
    } catch (e) { }
  }
  function wrapRenderPos423() {
    try {
      var u = U417(); if (!u || typeof u.renderPos !== 'function' || u.renderPos.__v423w) return !!(u && u.renderPos);
      var orig = u.renderPos;
      var w = function () { var r = orig.apply(this, arguments); try { enhancePos423(); } catch (e0) { } return r; };
      w.__v423w = true; u.renderPos = w;
      try { enhancePos423(); } catch (e1) { }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     123 보조 — 상태 문구(휴무·예약 중지)
     ===================================================================== */
  T.badgeClosed = { ko: '오늘 휴무', en: 'Closed today', ja: '本日休業', zh: '今日休息', th: 'วันนี้หยุด', vi: 'Nghỉ hôm nay', es: 'Cerrado hoy', ru:'Сегодня закрыто' };
  T.badgePaused = { ko: '예약 중지', en: 'Paused', ja: '予約停止', zh: '暂停预约', th: 'หยุดรับจอง', vi: 'Tạm dừng', es: 'En pausa', ru:'Приостановлено' };

  /* =====================================================================
     v421 i18n 사전 보강 (v389 예약 카드의 「자동 취소」 · 「숨김」 등 7개 국어)
     ===================================================================== */
  function registerDict423() {
    try {
      var u = U421(); if (!u || !u.i18n || !u.i18n.dict) return false;
      var d = u.i18n.dict;
      if (!d['자동 취소']) d['자동 취소'] = { en: T.expired.en, ja: T.expired.ja, zh: T.expired.zh, th: T.expired.th, vi: T.expired.vi, es: T.expired.es };
      if (!d['자동 취소된 예약']) d['자동 취소된 예약'] = { en: T.expiredBig.en, ja: T.expiredBig.ja, zh: T.expiredBig.zh, th: T.expiredBig.th, vi: T.expiredBig.vi, es: T.expiredBig.es };
      if (!d['숨김']) d['숨김'] = { en: T.hide.en, ja: T.hide.ja, zh: T.hide.zh, th: T.hide.th, vi: T.hide.vi, es: T.hide.es };
      if (!d['추천']) d['추천'] = { en: T.recommended.en, ja: T.recommended.ja, zh: T.recommended.zh, th: T.recommended.th, vi: T.recommended.vi, es: T.recommended.es };
      if (!d['가게 관리']) d['가게 관리'] = { en: T.shopManage.en, ja: T.shopManage.ja, zh: T.shopManage.zh, th: T.shopManage.th, vi: T.shopManage.vi, es: T.shopManage.es };
      if (!d['대기 모드 · 다시 시작']) d['대기 모드 · 다시 시작'] = { en: T.standby.en, ja: T.standby.ja, zh: T.standby.zh, th: T.standby.th, vi: T.standby.vi, es: T.standby.es };
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     전역 클릭 처리 (추천 토글 · 가게 관리 버튼)
     ===================================================================== */
  function onDocClick423(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var fb = tg.closest('[data-v423-feat]');
      if (fb) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        var pv = String(fb.getAttribute('data-v423-feat') || '').split('|');
        var it = posItemOf423(pv[0], pv[1]); if (!it) return;
        var next = !itemFeatured423(it);
        it.featured = next;
        try { var u = U417(); if (u && u.pos && typeof u.pos.menuPersist === 'function') u.pos.menuPersist(); if (u && typeof u.renderPos === 'function') u.renderPos(true); } catch (e1) { }
        toast(next ? t423('featuredOn') : t423('featuredOff'));
        return;
      }
      if (tg.closest('#v423ShopMgmtBtn')) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { }
        openShopManage423();
        return;
      }
      if (tg.closest('#v423StandbyBtn')) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { }
        try { var v1 = V318(); if (v1 && typeof v1.resume === 'function') v1.resume(); } catch (e4) { }
        ensureStandbyBtn423();
        return;
      }
    } catch (e) { }
  }

  /* =====================================================================
     v423 149 — BeeChat 하단 탭 중앙 [다이얼] 아이콘 탭 (친구 · 채팅 · 다이얼 · 가게 · 단체방)
     ===================================================================== */
  var DIAL_SVG_423 = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.86 19.86 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.86 19.86 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>';
  function dialerOpen423() {
    try {
      var d = el('v374Dialer'); if (!d || d.hidden) return false;
      if (d.classList && d.classList.contains('v374DialOpen')) return true;
      try { var cs = getComputedStyle(d); return cs.display !== 'none' && cs.visibility !== 'hidden'; } catch (e0) { }
    } catch (e) { }
    return false;
  }
  function openDialer423() {
    try { if (window.jb384Beechat && typeof window.jb384Beechat.openDial === 'function') { if (window.jb384Beechat.openDial()) return true; } } catch (e0) { }
    try { if (window.jb375Beep && window.jb375Beep.dialer && typeof window.jb375Beep.dialer.open === 'function') { if (window.jb375Beep.dialer.open()) { setTimeout(ensureDialTab423, 60); return true; } } } catch (e1) { }
    try { if (window.jb374Beep && window.jb374Beep.dialer && typeof window.jb374Beep.dialer.open === 'function') { if (window.jb374Beep.dialer.open()) { setTimeout(ensureDialTab423, 60); return true; } } } catch (e2) { }
    try { toast(t423('dialSoon')); } catch (e3) { }
    return false;
  }
  function ensureDialTab423() {
    try {
      var nav = el('ch3Tabs5'); if (!nav) return false;
      var b = el('v423DialTab');
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.id = 'v423DialTab'; b.className = 'ch3-tab v423DialTab';
        b.setAttribute('data-v423-dial', '1'); b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', 'false');
        b.innerHTML = '<i>' + DIAL_SVG_423 + '</i><span class="ch3-tablab"></span>';
        b.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          openDialer423();
        }, false);
      }
      var lab = t423('dial');
      if (b.getAttribute('aria-label') !== lab) b.setAttribute('aria-label', lab);
      if (b.getAttribute('title') !== lab) b.setAttribute('title', lab);
      var sp = b.querySelector ? b.querySelector('.ch3-tablab') : null;
      if (sp && sp.textContent !== lab) sp.textContent = lab;
      if (!b.parentNode || b.parentNode !== nav) {
        var anchor = nav.querySelector('[data-v406-tab="shop"]') || nav.querySelector('[data-tab="groups"]') || nav.querySelector('[data-tab="autoreserve"]');
        if (anchor && anchor.parentNode === nav) nav.insertBefore(b, anchor); else nav.appendChild(b);
      }
      var on = dialerOpen423();
      if (on && b.classList) b.classList.add('on'); else if (!on && b.classList) b.classList.remove('on');
      b.setAttribute('aria-selected', on ? 'true' : 'false');
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     v423 150 — 하단 도크 [핸즈프리]→[번역기] · [읽어주기]→[스피커] 이름 변경 (7개 국어)
     ===================================================================== */
  function relabelDockBtn423(id, fullKey, shortKey, tipKey) {
    var b = el(id); if (!b) return false;
    var full = t423(fullKey), short = t423(shortKey), tip = t423(tipKey);
    if (b.getAttribute('data-full') !== full) b.setAttribute('data-full', full);
    if (b.getAttribute('data-short') !== short) b.setAttribute('data-short', short);
    if (b.getAttribute('aria-label') !== full) b.setAttribute('aria-label', full);
    if (b.getAttribute('title') !== tip) b.setAttribute('title', tip);
    var compact = false; try { compact = (window.innerWidth || (document.documentElement && document.documentElement.clientWidth) || 0) < 950; } catch (e0) { }
    var want = compact ? short : full;
    var lb = b.querySelector ? b.querySelector('.v404Lb') : null;
    if (lb) { if (lb.textContent !== want) lb.textContent = want; }
    else if (b.textContent !== want) { b.textContent = want; }
    return true;
  }
  function applyRename150423() {
    try {
      relabelDockBtn423('v402DockHands', 'translator', 'translatorShort', 'translatorTip');
      relabelDockBtn423('v402DockTts', 'speaker', 'speakerShort', 'speakerTip');
      /* 슬롯 드롭다운(빈 칸 선택) hands 옵션도 [번역기] 로 7개 국어 표시 */
      var opts = qsa('#v417BarA option[value="hands"], #v417BarB option[value="hands"], #v417BarC option[value="hands"], #v417BarD option[value="hands"]');
      var tr = t423('translator');
      for (var i = 0; i < opts.length; i++) if (opts[i].textContent !== tr) opts[i].textContent = tr;
      /* v422 [번역기] 슬롯 창 토글 버튼 (v422 미로드 시에도 7개 국어 보정) */
      var ht = el('v422HandsToggle');
      if (ht) {
        var on = false; try { on = !!(window.jb402TabletDesktop && window.jb402TabletDesktop.handsOn && window.jb402TabletDesktop.handsOn()); } catch (e1) { }
        var want = t423(on ? 'translatorOff' : 'translatorOn');
        if (ht.textContent !== want) ht.textContent = want;
      }
    } catch (e) { }
  }
  T.translatorOn = { ko: '번역기 켜기', en: 'Turn on translator', ja: '翻訳機をオン', zh: '开启翻译机', th: 'เปิดเครื่องแปล', vi: 'Bật trình dịch', es: 'Activar traductor', ru:'Включить переводчик' };
  T.translatorOff = { ko: '번역기 끄기', en: 'Turn off translator', ja: '翻訳機をオフ', zh: '关闭翻译机', th: 'ปิดเครื่องแปล', vi: 'Tắt trình dịch', es: 'Desactivar traductor', ru:'Выключить переводчик' };

  /* =====================================================================
     주기 tick · 초기화
     ===================================================================== */
  var WDS = null, lastTickAt = 0;
  function tick423() {
    try { if (document.hidden) return; } catch (eH) { }
    try { wrapChatRooms423(); } catch (e0) { }
    try { wrapCh3Render423(); } catch (e0b) { }
    try { wrapRenderPos423(); } catch (e0c) { }
    try { registerDict423(); } catch (e0d) { }
    try { ensureStandbyBtn423(); } catch (e1) { }
    try { applyLensX423(); } catch (e2) { }
    try { ensureShopMgmtBtn423(); } catch (e3) { }
    try { applyBranchColor423(); } catch (e4) { }
    try { applyChipTags423(); } catch (e5) { }
    try { enhancePos423(); } catch (e6) { }
    try { ensureDialTab423(); } catch (e8) { }
    try { applyRename150423(); } catch (e9) { }
    /* 123 — 사전 등록 직후 바로 한국어->7개 국어 적용 (v421 이 없거나 늦게 로드된 경우 대비) */
    try { if (lang423() !== 'ko') { var u = U421(); if (u && u.i18n && typeof u.i18n.apply === 'function') u.i18n.apply(false); } } catch (e7) { }
  }
  function init423() {
    try { injectCss423(); } catch (e0) { }
    try { wrapChatRooms423(); } catch (e0a) { }
    try { wrapCh3Render423(); } catch (e0b) { }
    try { wrapRenderPos423(); } catch (e0c) { }
    try { registerDict423(); } catch (e0d) { }
    try { if (typeof window !== 'undefined' && window.addEventListener) { window.addEventListener('resize', function () { try { ensureStandbyBtn423(); } catch (eR) { } }); } } catch (e0e) { }
    try {
      document.addEventListener('pointerdown', onLpDown423, true);
      document.addEventListener('pointermove', onLpMove423, true);
      document.addEventListener('pointerup', onLpUp423, true);
      document.addEventListener('pointercancel', onLpUp423, true);
      document.addEventListener('touchmove', function (e) { try { var t0 = e && e.touches && e.touches[0]; if (t0 && LP.tmr) onLpMove423({ clientX: t0.clientX, clientY: t0.clientY }); } catch (eT) { } }, true);
      document.addEventListener('click', onLpClickSuppress423, true);
      document.addEventListener('click', onDocClick423, false);
    } catch (e1) { }
    try { tick423(); } catch (e2) { }
    try { setInterval(tick423, 600); } catch (e3) { }
    try { setTimeout(tick423, 250); } catch (e4) { }
    try { setTimeout(tick423, 1200); } catch (e5) { }
  }

  window.jb423Ux = {
    version: VERSION,
    lang: lang423, t: t423, T: T,
    tick: tick423,
    wrap: { chatRooms: wrapChatRooms423, ch3Render: wrapCh3Render423, renderPos: wrapRenderPos423 },
    standby: { show: ensureStandbyBtn423, on: ownerStandby423 },
    lens: { applyX: applyLensX423 },
    rooms: { hideMap: bkHiddenMap423, hidden: isBkRoomHidden423, del: delBkRoom423, ask: askDelBkRoom423, LS: LS_BKROOM_HIDE },
    msgs: { deleted: msgDeleted423, del: delMsg423, ask: askDelMsg423, LS: LS_MSG_DEL, filterState: filterStateMsgs423 },
    shopMgmt: { openMenu: openShopChipMenu423, rename: renameShop423, toggleHoliday: toggleHoliday423, togglePause: togglePauseBook423, pickColor: pickBranchColor423, applyColor: applyBranchColor423, applyChipTags: applyChipTags423, ensureBtn: ensureShopMgmtBtn423, LS: LS_MGMT, BRANCH_HEX: BRANCH_HEX },
    pos: { enhance: enhancePos423, secMenu: openSecMenu423, renameSec: renameSec423, deleteSec: deleteSec423 },
    l10n: { register: registerDict423 },
    dial: { ensure: ensureDialTab423, open: openDialer423, isOpen: dialerOpen423 },
    rename150: applyRename150423
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init423); else init423();
  } catch (eI) { }
})();
