/* =====================================================================
   v431 — 통합 머지 마감 8건 + 168·169 + 깔맞춤 (단독 모듈 · 기존 모듈 무수정)
     ① 다이얼 연락처 정리 — 폴더 [친구](명함·BeeChat 친구) / [가게](예약한 HoneyWay 가게)
        · 핸드폰 개인 연락처 동기화 기본 OFF (연락처 설정 안으로 숨김)
     ② BeeChat [친구] — 한 줄 알약 [↻ 친구 새로고침] 숨김 → 헤더 동그란 ↻ 아이콘 하나
     ③ BeeChat 프로필 카드 — 긴 세로 7줄 → 우상단 ☆ 즐겨찾기 + 3열 × 2줄 아이콘 카드
     ④ 예약 알림 이중 울림 차단 — 예약 대화방은 일반 'BeeChat' 알림을 스킵하고
        오너 모드에서 [가게명] 예약 요청 + 예약 전용 음성(new_request) 딱 1번만
     ⑤ 새 요청 자동 전환 — 승인·방문 대기·종료 탭에 있을 때 새 요청이 늘면
        예약 현황 · BeeChat [가게] 둘 다 [새 요청] 탭으로
     ⑥ 간편 POS 결제 완료 ↔ 예약 현황·BeeChat [가게] 자동 완료 (bookingId 있으면 completed)
     ⑦ 영수증 — 가게 아래 주소 1줄 추가(미등록 생략) · '현금 (cash)'→'현금' · 'unpaid · 결제 전'→'결제 전'
     ⑧ 예약 현황 5탭 날짜 필터 + 전체 카드 상태 배지 (v389 grouped421 와 함께 동작)
     ⑨ 168 — 홈 화면 하단 접기(#v274BarHideBtn) 시 #bottomToolsBar 5칸은 그대로 보이게
     ⑩ 깔맞춤 — 간편 POS 내부 포인트(활성 탭·활성 칩·가격·장바구니 금액·예약 연동 배지·결제 버튼)를
        현재 지점 테마색(--v427Theme / --v427Ink)으로 실시간 통일
     ⑪ 실시간 번역 자막(#v405Cap) — 화면 한 번 터치하면 자막 글씨만 숨기고 번역기(듣기·핸즈프리)는 유지
     7개 국어 · 라이트/다크 · API 0원
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || window.jb431Polish) return;
  var VERSION = 431;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e0) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    folderFriends: { ko: '친구', en: 'Friends', ja: '友だち', zh: '好友', th: 'เพื่อน', vi: 'Bạn bè', es: 'Amigos', ru:'Друзья' },
    folderShops: { ko: '가게', en: 'Shops', ja: 'お店', zh: '店铺', th: 'ร้านค้า', vi: 'Cửa hàng', es: 'Tiendas', ru:'Магазины' },
    subFriends: { ko: '명함 · BeeChat 친구', en: 'Cards · BeeChat friends', ja: '名刺・BeeChatの友だち', zh: '名片 · BeeChat 好友', th: 'นามบัตร · เพื่อน BeeChat', vi: 'Danh thiếp · bạn BeeChat', es: 'Tarjetas · amigos de BeeChat', ru:'Открытки · Друзья BeeChat' },
    subShops: { ko: '예약한 HoneyWay 가게', en: 'HoneyWay shops you booked', ja: '予約したHoneyWayのお店', zh: '预订过的 HoneyWay 店铺', th: 'ร้าน HoneyWay ที่คุณจอง', vi: 'Cửa hàng HoneyWay đã đặt', es: 'Tiendas HoneyWay reservadas', ru:'Магазины HoneyWay, которые вы забронировали' },
    backFolders: { ko: '폴더', en: 'Folders', ja: 'フォルダ', zh: '文件夹', th: 'โฟลเดอร์', vi: 'Thư mục', es: 'Carpetas', ru:'Папки' },
    contactSettings: { ko: '연락처 설정', en: 'Contact settings', ja: '連絡先の設定', zh: '联系人设置', th: 'ตั้งค่ารายชื่อ', vi: 'Cài đặt liên hệ', es: 'Ajustes de contactos', ru:'Настройки контактов' },
    phoneSync: { ko: '핸드폰 개인 연락처 동기화', en: 'Sync phone contacts', ja: 'スマホの連絡先を同期', zh: '同步手机通讯录', th: 'ซิงก์รายชื่อในโทรศัพท์', vi: 'Đồng bộ danh bạ điện thoại', es: 'Sincronizar contactos del teléfono', ru:'Синхронизировать контакты телефона' },
    phoneSyncOff: { ko: '기본 꺼짐 · 필요할 때만 켜요', en: 'Off by default · turn on only when needed', ja: '既定はオフ・必要なときだけオン', zh: '默认关闭 · 需要时才开启', th: 'ปิดโดยค่าเริ่มต้น · เปิดเมื่อจำเป็น', vi: 'Mặc định tắt · chỉ bật khi cần', es: 'Desactivado por defecto · actívalo solo si lo necesitas', ru:'По умолчанию выключено · включается только при необходимости' },
    phoneSyncOn: { ko: '켜짐 · 연락처 탭에 핸드폰 주소록을 함께 보여요', en: 'On · phone contacts appear in the Contacts tab', ja: 'オン・連絡先タブにスマホの連絡先も表示', zh: '开启 · 联系人页会一起显示手机通讯录', th: 'เปิด · แสดงรายชื่อในโทรศัพท์ในแท็บรายชื่อ', vi: 'Bật · danh bạ điện thoại hiện trong tab Liên hệ', es: 'Activado · los contactos del teléfono aparecen en Contactos', ru:'Включено · контакты телефона отображаются на вкладке «Контакты».' },
    friendsEmpty: { ko: '명함이나 BeeChat 친구가 아직 없어요', en: 'No cards or BeeChat friends yet', ja: '名刺もBeeChatの友だちもまだいません', zh: '还没有名片或 BeeChat 好友', th: 'ยังไม่มีนามบัตรหรือเพื่อน BeeChat', vi: 'Chưa có danh thiếp hoặc bạn BeeChat', es: 'Aún no hay tarjetas ni amigos de BeeChat', ru:'Пока нет открыток или друзей в BeeChat.' },
    shopsEmpty: { ko: '예약한 HoneyWay 가게가 아직 없어요', en: 'No HoneyWay shops booked yet', ja: '予約したHoneyWayのお店はまだありません', zh: '还没有预订过的 HoneyWay 店铺', th: 'ยังไม่มีร้าน HoneyWay ที่จองไว้', vi: 'Chưa đặt cửa hàng HoneyWay nào', es: 'Aún no has reservado tiendas HoneyWay', ru:'Ни один магазин HoneyWay еще не забронирован' },
    roleFriend: { ko: 'BeeChat 친구', en: 'BeeChat friend', ja: 'BeeChatの友だち', zh: 'BeeChat 好友', th: 'เพื่อน BeeChat', vi: 'Bạn BeeChat', es: 'Amigo de BeeChat', ru:'друг из BeeChat' },
    roleCard: { ko: '명함', en: 'Card', ja: '名刺', zh: '名片', th: 'นามบัตร', vi: 'Danh thiếp', es: 'Tarjeta', ru:'Карта' },
    roleShop: { ko: '예약한 가게', en: 'Booked shop', ja: '予約したお店', zh: '预订的店铺', th: 'ร้านที่จอง', vi: 'Cửa hàng đã đặt', es: 'Tienda reservada', ru:'Забронированный магазин' },
    noPhone: { ko: '번호 없음', en: 'No number', ja: '番号なし', zh: '无号码', th: 'ไม่มีหมายเลข', vi: 'Không có số', es: 'Sin número', ru:'Нет номера' },
    refreshFriends: { ko: '친구 목록 새로고침', en: 'Refresh friends', ja: '友だちリストを更新', zh: '刷新好友列表', th: 'รีเฟรชรายชื่อเพื่อน', vi: 'Làm mới danh sách bạn', es: 'Actualizar amigos', ru:'Обновить друзей' },
    refreshed: { ko: '친구 목록을 새로고침했어요', en: 'Friends refreshed', ja: '友だちリストを更新しました', zh: '已刷新好友列表', th: 'รีเฟรชรายชื่อเพื่อนแล้ว', vi: 'Đã làm mới danh sách bạn', es: 'Amigos actualizados', ru:'Друзья обновлены' },
    favAdd: { ko: '즐겨찾기', en: 'Favorite', ja: 'お気に入り', zh: '收藏', th: 'รายการโปรด', vi: 'Yêu thích', es: 'Favorito', ru:'Любимый' },
    favRemove: { ko: '즐겨찾기 해제', en: 'Remove favorite', ja: 'お気に入り解除', zh: '取消收藏', th: 'เลิกรายการโปรด', vi: 'Bỏ yêu thích', es: 'Quitar favorito', ru:'Удалить избранное' },
    cChat: { ko: '1:1 채팅', en: '1:1 Chat', ja: '1:1チャット', zh: '1:1 聊天', th: 'แชท 1:1', vi: 'Chat 1:1', es: 'Chat 1:1', ru:'1:1 Чат' },
    cCall: { ko: '일반 통화', en: 'Voice call', ja: '通常通話', zh: '普通通话', th: 'โทร সাধারণ', vi: 'Gọi thường', es: 'Llamada', ru:'Голосовой вызов' },
    cInterp: { ko: '통역 통화', en: 'Interpreter call', ja: '通訳通話', zh: '翻译通话', th: 'โทรแปลภาษา', vi: 'Gọi phiên dịch', es: 'Llamada con intérprete', ru:'Вызов переводчика' },
    cLocView: { ko: '위치 보기', en: 'View location', ja: '位置を見る', zh: '查看位置', th: 'ดูตำแหน่ง', vi: 'Xem vị trí', es: 'Ver ubicación', ru:'Посмотреть местоположение' },
    cLocSend: { ko: '내 위치', en: 'My location', ja: '自分の位置', zh: '我的位置', th: 'ตำแหน่งฉัน', vi: 'Vị trí của tôi', es: 'Mi ubicación', ru:'Мое местоположение' },
    cContact: { ko: '연락처', en: 'Contact', ja: '連絡先', zh: '联系人', th: 'รายชื่อ', vi: 'Liên hệ', es: 'Contacto', ru:'Контакт' },
    stNew: { ko: '새 요청', en: 'New request', ja: '新規リクエスト', zh: '新请求', th: 'คำขอใหม่', vi: 'Yêu cầu mới', es: 'Solicitud nueva', ru:'Новый запрос' },
    stApproved: { ko: '승인', en: 'Approved', ja: '承認', zh: '已批准', th: 'อนุมัติ', vi: 'Đã duyệt', es: 'Aprobada', ru:'Одобренный' },
    stVisit: { ko: '방문 대기', en: 'Awaiting visit', ja: '来店待ち', zh: '等待到店', th: 'รอเข้าร้าน', vi: 'Chờ đến', es: 'Esperando visita', ru:'Ожидает визита' },
    stClosed: { ko: '종료', en: 'Closed', ja: '終了', zh: '结束', th: 'สิ้นสุด', vi: 'Kết thúc', es: 'Cerrada', ru:'Закрыто' },
    tabAll: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todo', ru:'Все' },
    payCash: { ko: '현금', en: 'Cash', ja: '現金', zh: '现金', th: 'เงินสด', vi: 'Tiền mặt', es: 'Efectivo', ru:'Наличные' },
    payCard: { ko: '카드', en: 'Card', ja: 'カード', zh: '刷卡', th: 'บัตร', vi: 'Thẻ', es: 'Tarjeta', ru:'Карта' },
    payQr: { ko: 'QR', en: 'QR', ja: 'QR', zh: 'QR', th: 'QR', vi: 'QR', es: 'QR', ru:'QR-код' },
    payOnsite: { ko: '현장 결제', en: 'Pay on site', ja: '現地払い', zh: '现场付款', th: 'จ่ายหน้างาน', vi: 'Trả tại chỗ', es: 'Pago en el local', ru:'Оплата на месте' },
    addr: { ko: '주소', en: 'Address', ja: '住所', zh: '地址', th: 'ที่อยู่', vi: 'Địa chỉ', es: 'Dirección', ru:'Адрес' },
    paidDone: { ko: '결제 완료', en: 'Paid', ja: '支払い済み', zh: '已付款', th: 'ชำระแล้ว', vi: 'Đã thanh toán', es: 'Pagado', ru:'Оплаченный' },
    unpaid: { ko: '결제 전', en: 'Unpaid', ja: '未払い', zh: '未付款', th: 'ยังไม่ชำระ', vi: 'Chưa thanh toán', es: 'Sin pagar', ru:'Неоплачиваемый' },
    voidTx: { ko: '취소', en: 'Void', ja: '取消', zh: '作废', th: 'ยกเลิก', vi: 'Hủy', es: 'Anulado', ru:'Пустота' },
    bkCompleted: { ko: '결제 완료 · 예약을 종료로 옮겼어요', en: 'Paid · booking moved to Closed', ja: '支払い完了・予約を終了に移しました', zh: '已付款 · 预约已移至结束', th: 'ชำระแล้ว · ย้ายการจองไปสิ้นสุด', vi: 'Đã thanh toán · đã chuyển đặt chỗ sang Kết thúc', es: 'Pagado · reserva movida a Cerradas', ru:'Оплачено · бронирование переведено в статус «Закрыто»' },
    resvRequest: { ko: '예약 요청', en: 'Booking request', ja: '予約リクエスト', zh: '预订请求', th: 'คำขอจอง', vi: 'Yêu cầu đặt chỗ', es: 'Solicitud de reserva', ru:'Запрос на бронирование' },
    resvReqBody: { ko: '님이 예약을 요청했어요', en: 'requested a booking', ja: 'さんが予約をリクエストしました', zh: '提交了预订请求', th: 'ส่งคำขอจอง', vi: 'đã yêu cầu đặt chỗ', es: 'ha solicitado una reserva', ru:'запросил бронирование' },
    lbChat: { ko: '챗', en: 'Chat', ja: 'チャット', zh: '聊天', th: 'แชท', vi: 'Chat', es: 'Chat', ru:'Чат' },
    lbStore: { ko: '매장', en: 'Store', ja: '店', zh: '店铺', th: 'ร้าน', vi: 'Cửa hàng', es: 'Tienda', ru:'Магазин' },
    lbQr: { ko: 'QR', en: 'QR', ja: 'QR', zh: 'QR', th: 'QR', vi: 'QR', es: 'QR', ru:'QR-код' },
    lbPos: { ko: 'POS', en: 'POS', ja: 'POS', zh: 'POS', th: 'POS', vi: 'POS', es: 'POS', ru:'POS-терминал' },
    lb2p: { ko: '2P', en: '2P', ja: '2P', zh: '2P', th: '2P', vi: '2P', es: '2P', ru:'2П' },
    lb3p: { ko: '3P', en: '3P', ja: '3P', zh: '3P', th: '3P', vi: '3P', es: '3P', ru:'3П' },
    powerSave: { ko: '절전', en: 'Power', ja: '節電', zh: '省电', th: 'ประหยัด', vi: 'Tiết kiệm', es: 'Ahorro', ru:'Власть' },
    todayBookings: { ko: '오늘 예약 {n}건', en: 'Today {n} bookings', ja: '本日の予約 {n}件', zh: '今日预约 {n}件', th: 'วันนี้จอง {n} รายการ', vi: 'Hôm nay {n} đặt chỗ', es: 'Hoy {n} reservas', ru:'Сегодня {n} бронирований' },
    menuManage: { ko: '메뉴 관리', en: 'Menu manage', ja: 'メニュー管理', zh: '菜单管理', th: 'จัดการเมนู', vi: 'Quản lý menu', es: 'Gestionar menú', ru:'Управление меню' },
    mngHint: { ko: '내 게시글에 바로 반영돼요.', en: 'Changes show on your listing right away.', ja: '自分の掲載にすぐ反映されます。', zh: '会立即反映到我的发布内容。', th: 'แสดงบนประกาศของคุณทันที', vi: 'Hiển thị ngay trên tin của bạn.', es: 'Se refleja al instante en tu publicación.', ru:'Изменения сразу же появятся в вашем объявлении.' }
  };
  function tr(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) { for (var x in vars) if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); }
    return s;
  }

  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, root) { try { return (root || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(s)); } catch (e) { return []; } }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); } catch (e) { } }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }
  function toast(m) {
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e0) { }
    try { if (window.jb381 && jb381.util && typeof jb381.util.toast === 'function') { jb381.util.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e3) { }
  }
  function M() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function OW() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function ownerModeOn() {
    try { return !!(window.jb410OwnerMode && typeof jb410OwnerMode.isOn === 'function' && jb410OwnerMode.isOn()); } catch (e0) { }
    try { var s = localStorage.getItem('jb410_owner_mode_v1'); return s === '1' || s === 'true'; } catch (e1) { }
    return false;
  }
  var LS_PHONE_SYNC = 'jb431_phone_sync_v1';

  /* =====================================================================
     CSS
     ===================================================================== */
  function css() {
    var s = '';
    /* ⑩ 깔맞춤 — 간편 POS 내부 포인트 요소를 지점 테마색으로 */
    s += '#v417Pos .v419PosTab.on{color:var(--v427Theme,#2563EB) !important}' +
         '#v417Pos .v419PosTab.on::after{background:var(--v427Theme,#2563EB) !important}' +
         '#v417Pos .v419Cat.on{background:var(--v427Theme,#2563EB) !important;border-color:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         '#v417Pos .v419Tile:not(.v420Colored):not(.out) span{color:var(--v427Theme,#2563EB) !important}' +
         '#v417Pos .v419Tile:not(.v420Colored):not(.out) .v419TileFav.on{color:#F5A623 !important}' +
         '#v417Pos .v419PosCart .v419LineTop span{color:var(--v427Theme,#2563EB) !important}' +
         '#v417Pos .v419CartWho span{background:var(--v431Tint,rgba(37,99,235,.12)) !important;color:var(--v427Theme,#2563EB) !important;border:1px solid var(--v427Tint,rgba(37,99,235,.12)) !important}' +
         '#v417Pos #v419PosPay:not(:disabled){background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;box-shadow:0 4px 12px rgba(15,23,42,.18) !important}' +
         '#v417Pos #v419PosPay:not(:disabled) b{color:var(--v427Ink,#FFFFFF) !important}' +
         '#v417Pos .v419QrSend:not(:disabled),#v417Pos .v419CashSend:not(:disabled){background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         '#v417Pos .v419PaySheet [data-v419-method]{border-color:var(--v427Theme,#2563EB) !important;color:var(--v427Theme,#2563EB) !important}' +
         '#v417Pos .v417PosRcBig{color:var(--v427Theme,#2563EB) !important}';

    /* ① 다이얼 연락처 폴더 */
    s += '#v374Dialer #v375DlGroups{display:none !important}' +
         '.v431DlFolders{display:flex;flex-direction:column;gap:8px;padding:6px 2px}' +
         '.v431DlFolder{display:flex;align-items:center;gap:10px;width:100%;text-align:left;min-height:58px;padding:8px 12px;border-radius:16px;border:1.5px solid var(--line,#E2E8F0);background:var(--card,#FFFFFF);color:inherit;font-family:inherit;cursor:pointer}' +
         'html[data-theme="dark"] .v431DlFolder{background:#1C2028;border-color:#2B313C}' +
         '.v431DlFolder:active{transform:scale(.985)}' +
         '.v431DlFoldIco{flex:none;width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:19px;font-weight:900;background:#FFF3C2;color:#7A5B00}' +
         'html[data-theme="dark"] .v431DlFoldIco{background:#3B3413;color:#FDE68A}' +
         '.v431DlFoldTx{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
         '.v431DlFoldTx b{font-size:15px;font-weight:900}' +
         '.v431DlFoldTx small{font-size:11.5px;font-weight:700;color:var(--sub,#64748B);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v431DlFoldN{flex:none;font-size:13px;font-weight:900;color:var(--sub,#64748B)}' +
         '.v431DlHead{display:flex;align-items:center;gap:6px;margin:4px 2px 6px}' +
         '.v431DlBackFold{min-height:34px;padding:0 12px;border-radius:999px;border:1.5px solid var(--line,#E2E8F0);background:var(--card,#FFFFFF);color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v431DlGear{margin-left:auto;min-height:34px;padding:0 12px;border-radius:999px;border:1.5px solid var(--line,#E2E8F0);background:var(--card,#FFFFFF);color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] .v431DlBackFold,html[data-theme="dark"] .v431DlGear{background:#1C2028;border-color:#2B313C;color:#F2F4F8}' +
         '.v431DlSub{font-size:11px;font-weight:800;color:var(--sub,#64748B)}' +
         '#v431DlSetModal{position:fixed;inset:0;z-index:171500;display:flex;align-items:flex-end;justify-content:center;background:rgba(8,10,16,.5)}' +
         '#v431DlSetModal[hidden]{display:none !important}' +
         '.v431DlSetCard{width:min(460px,100%);border-radius:20px 20px 0 0;background:#FFFFFF;color:#111318;padding:16px 16px calc(16px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:10px;box-sizing:border-box}' +
         'html[data-theme="dark"] .v431DlSetCard{background:#1C2028;color:#F2F4F8}' +
         '.v431DlSetRow{display:flex;align-items:center;gap:10px}' +
         '.v431DlSetRow b{flex:1 1 auto;font-size:13.5px;font-weight:900}' +
         '.v431DlSetRow small{display:block;font-size:11px;font-weight:700;color:#6B7280;margin-top:2px}' +
         '.v431DlSw{flex:none;width:48px;height:28px;border-radius:999px;border:1.5px solid #CBD5E1;background:#E2E8F0;position:relative;cursor:pointer;padding:0}' +
         '.v431DlSw i{position:absolute;top:2px;left:2px;width:21px;height:21px;border-radius:50%;background:#FFFFFF;box-shadow:0 1px 2px rgba(0,0,0,.2)}' +
         '.v431DlSw[aria-checked="true"]{background:#2563EB;border-color:#2563EB}' +
         '.v431DlSw[aria-checked="true"] i{left:23px}' +
         '.v431DlSetClose{min-height:44px;border-radius:13px;border:1.5px solid #CBD5E1;background:#F1F5F9;color:#111318;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] .v431DlSetClose{background:#232935;color:#F2F4F8;border-color:#3B4354}';

    /* ② 친구 새로고침 — 알약 줄 숨김 + 헤더 동그란 ↻ */
    s += '#v389FrBar{display:none !important}' +
         '#v431FrRefresh{flex:none;display:none;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface,#FFFFFF);color:var(--v-text,#111318);font-size:0;line-height:0;cursor:pointer;padding:0}' +
         '#v431FrRefresh.on{display:inline-flex}' +
         '#v431FrRefresh:active{transform:scale(.94)}' +
         'html[data-theme="dark"] #v431FrRefresh{background:#16191F;border-color:#292E39;color:#F2F4F8}' +
         '#v431FrRefresh svg{width:19px;height:19px;display:block}';

    /* ③ 프로필 카드 — 3열 × 2줄 아이콘 카드 + 우상단 별 */
    s += '.v431ProfWrap{position:relative}' +
         '.v431ProfStar{position:absolute;top:-6px;right:-4px;width:38px;height:38px;border-radius:50%;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface,#FFFFFF);color:#9AA3AF;font-size:19px;line-height:1;font-weight:900;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0;z-index:2}' +
         '.v431ProfStar.on{color:#F5A623;border-color:#F5A623}' +
         'html[data-theme="dark"] .v431ProfStar{background:#16191F;border-color:#292E39}' +
         '.v431ProfGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:12px 0 4px}' +
         '.v431ProfCell{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;min-height:76px;padding:8px 4px;border-radius:16px;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface,#FFFFFF);color:var(--v-text,#111318);font-family:inherit;font-size:11.5px;font-weight:800;line-height:1.2;text-align:center;cursor:pointer}' +
         '.v431ProfCell:active{transform:scale(.97)}' +
         '.v431ProfCell i{display:flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:var(--v-chip,#ECEFF3);font-style:normal;font-size:0}' +
         '.v431ProfCell i svg{width:19px;height:19px;display:block}' +
         '.v431ProfCell .v431PfEm{font-size:17px;line-height:1;display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:var(--v-chip,#ECEFF3)}' +
         'html[data-theme="dark"] .v431ProfCell{background:#16191F;border-color:#292E39;color:#F2F4F8}' +
         'html[data-theme="dark"] .v431ProfCell i,html[data-theme="dark"] .v431ProfCell .v431PfEm{background:#242933}';

    /* ⑦ 영수증 보강 */
    s += '.v431RcAddr{font-size:11.5px}' +
         '.v431RcAddr b{font-weight:800;text-align:right;word-break:keep-all}';

    /* ⑧ 예약 현황 카드 상태 배지 */
    s += '#v389BkList{align-items:start !important}' +
         '.v431StBdg{display:inline-flex;align-items:center;margin-left:5px;padding:1px 7px;border-radius:999px;font-style:normal;font-size:9.5px;font-weight:900;line-height:1.5;letter-spacing:-.1px;white-space:nowrap;vertical-align:middle}' +
         '.v431StBdg.st-new{background:#FEE2E2;color:#B91C1C}' +
         '.v431StBdg.st-approved{background:#DBEAFE;color:#1D4ED8}' +
         '.v431StBdg.st-visit{background:#DCFCE7;color:#166534}' +
         '.v431StBdg.st-closed{background:#E5E7EB;color:#4B5563}' +
         'html[data-theme="dark"] .v431StBdg.st-new{background:#4C1D1D;color:#FCA5A5}' +
         'html[data-theme="dark"] .v431StBdg.st-approved{background:#1E3A8A;color:#BFDBFE}' +
         'html[data-theme="dark"] .v431StBdg.st-visit{background:#14532D;color:#86EFAC}' +
         'html[data-theme="dark"] .v431StBdg.st-closed{background:#2B313C;color:#CBD5E1}';

    /* BeeChat [가게] 필터 칩 — v437: v431 중복 4탭 칩은 페지 (v420 의 5탭 #v420ShopChips 하나만 남긴다) */
    s += '.v431ShopChips{display:flex;gap:5px;flex-wrap:wrap;margin:2px 0 8px}' +
         '.v431ShopChip{min-height:28px;padding:0 10px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#475569;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
         '.v431ShopChip.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
         'html[data-theme="dark"] .v431ShopChip{background:#1C2028;border-color:#3B4354;color:#BAC2CF}' +
         'html[data-theme="dark"] .v431ShopChip.on{background:#FFD43B;color:#171200;border-color:#FFD43B}' +
         '#ch3App #v406ShopList .ch3-room.v431Hide{display:none !important}';

    /* v437 — 헤더 [매장 ON/OFF] · [절전 ON/OFF] 표시 규칙
       · 오너 계정 + 매장 ON → 둘 다 · 오너 계정 + 매장 OFF → [매장 OFF] 만(절전 숨김) · 일반 계정 → 둘 다 숨김 */
    s += 'html.v437OwnerAcct #v427OwnerToggle{display:inline-flex !important;align-items:center;justify-content:center;gap:3px;flex:0 1 auto;min-width:0;max-width:48%;min-height:28px;padding:0 9px;border-radius:999px;border:1.5px solid #E3CF92;background:#FFFDF5;color:#2B2110;font-family:inherit;font-size:11px;font-weight:900;white-space:nowrap;cursor:pointer}' +
         'html.v437OwnerAcct #v427OwnerToggle.on{background:#FFD43B !important;color:#1F1300 !important;border-color:#FFD43B !important}' +
         'html[data-theme="dark"].v437OwnerAcct #v427OwnerToggle{background:#2A2310;border-color:#B28A12;color:#FDE68A}' +
         'html:not(.v437ShopOn) #v431PowerToggle{display:none !important}' +
         '#v431PowerToggle.v437Hide,#v427OwnerToggle.v437Hide{display:none !important}';

    /* ⑨ 168 — 홈 하단 접기(v274barhidden)에서도 5칸 도크는 그대로 보인다 */
    s += '#bottomToolsBar.v274barhidden{transform:none !important;opacity:1 !important;pointer-events:auto !important}' +
         '#bottomToolsBar.v274barhidden #v269CamBar,#bottomToolsBar.v274barhidden #v287MapSlot{display:none !important}' +
         '#bottomToolsBar.v274barhidden #v274BarHideBtn{pointer-events:auto !important}' +
         '#bottomToolsBar.v274barhidden #v274BarHideBtn::before{content:"";position:absolute;left:50%;top:50%;width:8px;height:8px;border-left:2px solid currentColor;border-top:2px solid currentColor;transform:translate(-50%,-30%) rotate(45deg);border-radius:1px}' +
         '#bottomToolsBar.v274barhidden #v274BarHideBtn{font-size:0 !important}' +
         'html.v431DockCollapsed #v274BarShowBtn{display:none !important}' +
         'body.v274barhidden .pad{height:calc(var(--v402DockH, 0px) + var(--jb-barh) + var(--jb-sab)) !important}' +
         'body.v274barhidden .btools{display:flex !important;visibility:visible !important;opacity:1 !important}';

    /* 도크 라벨 초간결 · 절전 토글 · OLED 절전 화면 · [메뉴 관리] 칩 */
    s += '#v431PowerToggle{flex:none;min-height:26px;padding:0 8px;border-radius:999px;border:1.5px solid #E3CF92;background:#FFFDF5;color:#2B2110;font-family:inherit;font-size:10.5px;font-weight:900;white-space:nowrap;cursor:pointer;margin-left:4px}' +
         'html[data-theme="dark"] #v431PowerToggle{background:#1C2028;border-color:#7A6A2A;color:#FDE68A}' +
         '#v431PowerToggle.on{background:#111318;border-color:#111318;color:#FFD43B}' +
         '#v431Oled{position:fixed;left:0;top:0;right:0;bottom:0;inset:0;width:100vw;height:100vh;height:100dvh;min-width:100vw;min-height:100vh;min-height:100dvh;z-index:2147483000;background:#000000;color:rgba(255,255,255,.34);display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;cursor:pointer;-webkit-tap-highlight-color:transparent;margin:0;padding:0;border:0;box-sizing:border-box;overscroll-behavior:none}' +
         'html.v431PowerSave,html.v431PowerSave body{background:#000000 !important;overflow:hidden !important}' +
         '#v431Oled.on{width:100vw;height:100vh;height:100dvh}' +
         '#v431Oled.on{display:flex}' +
         '#v431Oled .v431OledClock{font-size:56px;font-weight:300;letter-spacing:2px;color:rgba(255,255,255,.42);line-height:1}' +
         '#v431Oled .v431OledSub{font-size:13px;font-weight:700;color:rgba(255,255,255,.26);letter-spacing:.2px}' +
         '#v417Pos #v421CatMenu{flex:0 0 auto !important;flex-shrink:0 !important;margin-left:auto !important}' +
         '#v417Pos #v419PosCats{padding-right:12px !important;box-sizing:border-box;scroll-padding-right:12px}' +
         '#v417Pos .v419MngHint{display:block !important;margin:0 2px 6px !important;font-size:11px !important;font-weight:800 !important;line-height:1.35 !important;color:#6B7684 !important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-theme="dark"] #v417Pos .v419MngHint{color:#9AA3AF !important}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v431Css')) return;
      var st = document.createElement('style'); st.id = 'v431Css'; st.textContent = css();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     테마 틴트 (깔맞춤 보조 변수)
     ===================================================================== */
  function hexRgb(h) {
    h = String(h || '').replace('#', '').trim();
    if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    if (!/^[0-9a-fA-F]{6}$/.test(h)) return null;
    return { r: parseInt(h.slice(0, 2), 16), g: parseInt(h.slice(2, 4), 16), b: parseInt(h.slice(4, 6), 16) };
  }
  var lastTint = '';
  function syncTint() {
    try {
      var root = document.documentElement; if (!root) return;
      var hex = String(getComputedStyle(root).getPropertyValue('--v427Theme') || '').trim();
      if (!hex) { try { hex = String(jb427Ux.theme.current().hex || ''); } catch (e0) { hex = ''; } }
      if (!hex) hex = '#2563EB';
      var c = hexRgb(hex); if (!c) return;
      var tint = 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',0.12)';
      if (tint !== lastTint) { lastTint = tint; root.style.setProperty('--v431Tint', tint); }
    } catch (e) { }
  }

  /* =====================================================================
     ① 다이얼 연락처 정리 — [친구] / [가게] 폴더 + 핸드폰 연락처 기본 OFF
     ===================================================================== */
  var DL = { folder: '' };  /* '' = 폴더 목록 · 'friends' · 'shops' */
  function phoneSyncOn() { return lsGet(LS_PHONE_SYNC, '0') === '1'; }
  function dialFriends() {
    var out = [], seen = {};
    try {
      var st = M() && M().getState ? M().getState() : null;
      var fr = (st && st.friends) || [];
      for (var i = 0; i < fr.length; i++) {
        var f = fr[i] || {}; var nm = String(f.nickname || '').trim(); if (!nm) continue;
        var k = 'b|' + nm; if (seen[k]) continue; seen[k] = 1;
        out.push({ n: nm, p: '', g: tr('roleFriend'), src: 'beechat' });
      }
    } catch (e0) { }
    try {
      var wl = (window.jb373Card && typeof window.jb373Card.walletList === 'function') ? (window.jb373Card.walletList() || []) : [];
      for (var j = 0; j < wl.length; j++) {
        var c = wl[j] || {}; var nm2 = String(c.company ? (c.name ? c.name + ' · ' + c.company : c.company) : (c.name || c.phone || '')).trim(); if (!nm2) continue;
        var k2 = 'c|' + nm2 + '|' + String(c.phone || ''); if (seen[k2]) continue; seen[k2] = 1;
        out.push({ n: nm2, p: String(c.phone || ''), g: tr('roleCard'), src: 'card' });
      }
    } catch (e1) { }
    try {
      if (window.jb358Card && typeof window.jb358Card.load === 'function') {
        var my = window.jb358Card.load() || {}; var mn = String(my.name || '').trim();
        if (mn) { var k3 = 'me|' + mn; if (!seen[k3]) { seen[k3] = 1; out.push({ n: mn, p: '', g: tr('roleCard'), src: 'me' }); } }
      }
    } catch (e2) { }
    try {
      var ad = lsJson('jb375_dl_added_v1', []); if (Object.prototype.toString.call(ad) === '[object Array]') {
        for (var a = 0; a < ad.length; a++) { var q = ad[a] || {}; if (!q.n && !q.p) continue; var k4 = 'a|' + (q.n || '') + '|' + (q.p || ''); if (seen[k4]) continue; seen[k4] = 1; out.push({ n: q.n || q.p, p: String(q.p || ''), g: tr('roleCard'), src: 'app' }); }
      }
    } catch (e3) { }
    if (phoneSyncOn()) {
      try {
        var ph = lsJson('jb375_phone_contacts_v1', []); if (Object.prototype.toString.call(ph) === '[object Array]') {
          for (var p0 = 0; p0 < ph.length; p0++) { var x = ph[p0] || {}; if (!x.n && !x.p) continue; var k5 = 'p|' + (x.n || '') + '|' + (x.p || ''); if (seen[k5]) continue; seen[k5] = 1; out.push({ n: x.n || x.p, p: String(x.p || ''), g: '', src: 'phone' }); }
        }
      } catch (e4) { }
    }
    return out;
  }
  function dialShops() {
    var out = [], seen = {};
    try {
      var R = (window.jb381 && jb381.book && jb381.book.state) ? jb381.book.state() : null;
      var mine = (R && R.mine) || [];
      for (var i = 0; i < mine.length; i++) {
        var b = mine[i] || {}; var sid = String(b.shopId || ''); var nm = String(b.shopName || '').trim();
        if (!nm && !sid) continue;
        var k = sid || nm; if (seen[k]) continue; seen[k] = 1;
        out.push({ n: nm || sid, p: String(b.shopPhone || ''), g: tr('roleShop'), src: 'shop', shopId: sid });
      }
    } catch (e0) { }
    try {
      var W = OW() && OW().state ? OW().state() : null; var bk = (W && W.bookings) || [];
      for (var j = 0; j < bk.length; j++) {
        var b2 = bk[j] || {}; var sid2 = String(b2.shopId || ''); var nm2 = String(b2.shopName || '').trim();
        if (!nm2 && !sid2) continue;
        var k2 = sid2 || nm2; if (seen[k2]) continue; seen[k2] = 1;
        out.push({ n: nm2 || sid2, p: String(b2.shopPhone || ''), g: tr('roleShop'), src: 'shop', shopId: sid2 });
      }
    } catch (e1) { }
    return out;
  }
  function dialRowHtml(c) {
    var nm = String(c.n || c.p || '?');
    var ini = nm.replace(/^[^0-9A-Za-z\uAC00-\uD7A3]+/, '').charAt(0) || nm.charAt(0);
    var sub = [c.p || '', c.g || ''].filter(function (x) { return !!x; }).join(' · ');
    return '<div class="v375DlRow" data-v375-dlname="' + esc(nm) + '" data-v431-row="1">' +
      '<span class="v375DlAv" style="background:#F6C177">' + esc(ini) + '</span>' +
      '<span class="v375DlTxt"><b>' + esc(nm) + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : '') + '</span>' +
      '<button type="button" class="v375DlCall" data-v375-dlcall="' + esc(c.p || '') + '" aria-label="' + esc(tr('cCall')) + '">📞</button>' +
      '</div>';
  }
  function dialContactsSig() { return [DL.folder, phoneSyncOn() ? '1' : '0', dialFriends().length, dialShops().length, String(lsGet('ui_lang_v1', 'ko'))].join('|'); }
  function paintDialContacts() {
    try {
      var box = el('v375DlContacts'); if (!box) return false;
      var dial = el('v374Dialer'); if (!dial || dial.hidden) return false;
      var pane = box; if (!pane || pane.hidden) return false;
      var sig = dialContactsSig();
      if (box.getAttribute('data-v431-sig') === sig && qs('[data-v431-folder]', box)) return true;
      var q = '';
      try { var si = el('v375DlSearch'); q = String((si && si.value) || '').trim().toLowerCase(); } catch (eQ) { }
      var h = '';
      if (!DL.folder) {
        var nf = dialFriends().length, ns = dialShops().length;
        h += '<div class="v431DlFolders" data-v431-folder="root">' +
          '<button type="button" class="v431DlFolder" data-v431-fold="friends"><span class="v431DlFoldIco">👥</span><span class="v431DlFoldTx"><b>' + esc(tr('folderFriends')) + '</b><small>' + esc(tr('subFriends')) + '</small></span><span class="v431DlFoldN">' + nf + '</span></button>' +
          '<button type="button" class="v431DlFolder" data-v431-fold="shops"><span class="v431DlFoldIco">🏪</span><span class="v431DlFoldTx"><b>' + esc(tr('folderShops')) + '</b><small>' + esc(tr('subShops')) + '</small></span><span class="v431DlFoldN">' + ns + '</span></button>' +
          '<div class="v431DlHead"><button type="button" class="v431DlGear" data-v431-dlset="1">⚙ ' + esc(tr('contactSettings')) + '</button></div>' +
          '</div>';
      } else {
        var list = DL.folder === 'shops' ? dialShops() : dialFriends();
        if (q) list = list.filter(function (c) { return (String(c.n || '') + ' ' + String(c.p || '') + ' ' + String(c.g || '')).toLowerCase().indexOf(q) >= 0; });
        h += '<div data-v431-folder="' + esc(DL.folder) + '">' +
          '<div class="v431DlHead"><button type="button" class="v431DlBackFold" data-v431-foldback="1">‹ ' + esc(tr(DL.folder === 'shops' ? 'folderShops' : 'folderFriends')) + '</button><button type="button" class="v431DlGear" data-v431-dlset="1">⚙</button></div>';
        if (!list.length) h += '<div class="v375DlEmpty">' + esc(DL.folder === 'shops' ? tr('shopsEmpty') : tr('friendsEmpty')) + '</div>';
        else for (var i = 0; i < list.length; i++) h += dialRowHtml(list[i]);
        h += '</div>';
      }
      box.innerHTML = h;
      box.setAttribute('data-v431-sig', sig);
      return true;
    } catch (e) { return false; }
  }
  function openDialSettings() {
    try {
      var m = el('v431DlSetModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v431DlSetModal'; m.hidden = true;
        m.innerHTML = '<div class="v431DlSetCard"><b class="v431DlSub">' + esc(tr('contactSettings')) + '</b>' +
          '<div class="v431DlSetRow"><b>' + esc(tr('phoneSync')) + '<small id="v431PhoneSyncNote"></small></b>' +
          '<button type="button" class="v431DlSw" id="v431PhoneSyncSw" role="switch" aria-checked="false" aria-label="' + esc(tr('phoneSync')) + '"><i></i></button></div>' +
          '<button type="button" class="v431DlSetClose" id="v431DlSetClose">' + esc(L(T.tabAll ? { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' } : {})) + '</button></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) {
          try {
            var tg = ev && ev.target; if (!tg || !tg.closest) return;
            if (tg === m) { m.hidden = true; return; }
            if (tg.closest('#v431DlSetClose')) { m.hidden = true; return; }
            if (tg.closest('#v431PhoneSyncSw')) { setPhoneSync(!phoneSyncOn()); return; }
          } catch (e) { }
        });
      }
      paintDialSettings();
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function paintDialSettings() {
    try {
      var sw = el('v431PhoneSyncSw'); var on = phoneSyncOn();
      if (sw) sw.setAttribute('aria-checked', on ? 'true' : 'false');
      var n = el('v431PhoneSyncNote'); if (n) n.textContent = on ? tr('phoneSyncOn') : tr('phoneSyncOff');
    } catch (e) { }
  }
  function setPhoneSync(on) {
    on = !!on; lsSet(LS_PHONE_SYNC, on ? '1' : '0');
    if (on) {
      try {
        var B = window.AndroidBridge || null;
        if (B && typeof B.contactsPermStatus === 'function') {
          var st = String(B.contactsPermStatus() || '');
          if (st === 'granted' && typeof B.contactsJson === 'function') {
            try { var arr = JSON.parse(String(B.contactsJson() || '[]')); if (Object.prototype.toString.call(arr) === '[object Array]') lsSet('jb375_phone_contacts_v1', JSON.stringify(arr.map(function (c) { return { n: String((c && (c.n || c.p)) || ''), p: String((c && c.p) || ''), g: String((c && c.g) || '') }; }))); } catch (e0) { }
          } else if (st === 'prompt' && typeof B.requestContactsPermission === 'function') { try { B.requestContactsPermission(); } catch (e1) { } }
        }
      } catch (e2) { }
    }
    try { var box = el('v375DlContacts'); if (box) box.removeAttribute('data-v431-sig'); } catch (e3) { }
    paintDialSettings();
    paintDialContacts();
    return on;
  }
  function wireDial431() {
    try {
      var d = el('v374Dialer'); if (!d || d.getAttribute('data-v431-wire') === '1') return;
      d.setAttribute('data-v431-wire', '1');
      d.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target; if (!tg || !tg.closest) return;
          var fb = tg.closest('[data-v431-fold]');
          if (fb) { ev.preventDefault(); ev.stopPropagation(); DL.folder = fb.getAttribute('data-v431-fold') || ''; var box = el('v375DlContacts'); if (box) box.removeAttribute('data-v431-sig'); paintDialContacts(); return; }
          if (tg.closest('[data-v431-foldback]')) { ev.preventDefault(); ev.stopPropagation(); DL.folder = ''; var b2 = el('v375DlContacts'); if (b2) b2.removeAttribute('data-v431-sig'); paintDialContacts(); return; }
          if (tg.closest('[data-v431-dlset]')) { ev.preventDefault(); ev.stopPropagation(); openDialSettings(); return; }
        } catch (e) { }
      }, true);
      /* v375 의 paintContactsPane 이 다시 그리면 우리 폴더 UI 로 되돌린다 */
      var box = el('v375DlContacts');
      if (box && !box.__v431obs) {
        box.__v431obs = true;
        try {
          var mo = new MutationObserver(function () {
            try {
              var dial = el('v374Dialer'); var pane = el('v375DlContacts');
              if (!dial || dial.hidden || !pane || pane.hidden) return;
              if (qs('[data-v431-folder]', pane)) return;
              paintDialContacts();
            } catch (e0) { }
          });
          mo.observe(box, { childList: true });
        } catch (e1) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     ② BeeChat [친구] — 헤더 동그란 ↻ 아이콘
     ===================================================================== */
  var SVG_REFRESH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4.5V10h-5.5"/></svg>';
  function ensureFriendRefresh() {
    try {
      var app = el('ch3App'); if (!app || app.hidden) return;
      var st = M() && M().getState ? M().getState() : null; if (!st || !st.open) return;
      var on = (st.view === 'tabs' && st.tab === 'friends');
      var b = el('v431FrRefresh');
      if (!on && !b) return;
      var head = qs('#ch3App .ch3-header'); if (!head) return;
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.id = 'v431FrRefresh'; b.className = '';
        b.setAttribute('aria-label', tr('refreshFriends')); b.title = tr('refreshFriends'); b.innerHTML = SVG_REFRESH;
        b.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          try {
            var m = M(); var p = (m && m.v389 && typeof m.v389.syncFriendsNow === 'function') ? m.v389.syncFriendsNow({ force: true }) : null;
            if (p && typeof p.then === 'function') Promise.resolve(p).then(function () { toast(tr('refreshed')); }, function () { });
            else toast(tr('refreshed'));
          } catch (e1) { }
        }, false);
        var anchor = el('ch3AddFriendBtn');
        if (anchor && anchor.parentNode === head) head.insertBefore(b, anchor); else head.appendChild(b);
      }
      if (b.classList.contains('on') !== on) b.classList.toggle('on', on);
    } catch (e) { }
  }

  /* =====================================================================
     ③ BeeChat 프로필 카드 — ☆ 우상단 + 3열 × 2줄 아이콘 카드
     ===================================================================== */
  var P_ICONS = {
    cardChat: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6.5h16v10.5H9l-5 3.5z"/></svg>',
    normal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M5 4.5h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13.5l5 2v4a1.5 1.5 0 0 1-1.6 1.5C10 20.5 4 14.5 3.5 6A1.5 1.5 0 0 1 5 4.5z"/></svg>',
    interp: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M3.8 12h16.4M12 3.5c2.4 2.3 3.6 5.2 3.6 8.5s-1.2 6.2-3.6 8.5c-2.4-2.3-3.6-5.2-3.6-8.5S9.6 5.8 12 3.5z"/></svg>',
    locView: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    locSend: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><circle cx="12" cy="12" r="8" stroke-opacity=".45"/></svg>',
    contact: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="12" cy="10.5" r="2.3"/><path d="M8 17c.8-2 2.2-2.8 4-2.8s3.2.8 4 2.8"/></svg>'
  };
  function upgradeProfileCard() {
    try {
      var app = el('ch3App'); if (!app || app.hidden) return;
      var st = M() && M().getState ? M().getState() : null;
      if (!st || !st.sheet || st.sheet.type !== 'profileCard') return;
      var sheet = qs('#ch3App .ch3-sheet'); if (!sheet) return;
      if (qs('.v431ProfGrid', sheet)) return;
      var card = qs('.ch3-profilecard', sheet); if (!card) return;
      var btns = qsa('.ch3-sheetbtn', sheet);
      if (!btns.length) return;
      var fav = null, act = {};
      for (var i = 0; i < btns.length; i++) {
        var b = btns[i]; var a = String(b.getAttribute('data-act') || '');
        if (a === 'toggleFavFriend') { fav = b; continue; }
        if (a === 'cardChat') act.chat = b;
        else if (a === 'cardCallSheet' && b.getAttribute('data-mode') === 'interp') act.interp = b;
        else if (a === 'cardCallSheet') act.call = b;
        else if (a === 'v364LocView') act.locView = b;
        else if (a === 'v364LocSend') act.locSend = b;
        else if (a === 'cardSendContact') act.contact = b;
        else act.other = act.other || [];
        if (a === 'recAdd' || a === 'cardChat') { /* 친구 아님 카드는 아래에서 별도 처리 */ }
      }
      /* 친구가 아닌 프로필 카드(친구 추가/쪽지 보내기)는 기존 그대로 둔다 */
      var isFriend = !!(act.chat && (act.call || act.locView || act.contact));
      if (!isFriend) return;
      if (fav) {
        var star = document.createElement('button');
        star.type = 'button'; star.className = 'v431ProfStar' + (fav.classList.contains('on') ? ' on' : '');
        star.setAttribute('data-act', 'toggleFavFriend'); star.setAttribute('data-uid', fav.getAttribute('data-uid') || '');
        star.setAttribute('aria-pressed', fav.getAttribute('aria-pressed') || 'false');
        star.setAttribute('aria-label', tr('favAdd')); star.title = tr('favAdd');
        star.textContent = fav.classList.contains('on') ? '★' : '☆';
        fav.parentNode.removeChild(fav);
        card.parentNode.insertBefore(star, card);
        try {
          star.addEventListener('click', function () {
            var on = !star.classList.contains('on');
            star.classList.toggle('on', on); star.textContent = on ? '★' : '☆';
            star.setAttribute('aria-pressed', on ? 'true' : 'false');
          }, false);
        } catch (e0) { }
      }
      function cell(key, btn, label, ico) {
        if (!btn) return '';
        var attrs = '';
        for (var k = 0; k < btn.attributes.length; k++) { var at = btn.attributes[k]; if (at.name === 'class' || at.name === 'style') continue; attrs += ' ' + at.name + '="' + esc(at.value) + '"'; }
        return '<button type="button" class="v431ProfCell ch3-sheetbtn v431Cell" data-v431-cell="' + esc(key) + '"' + attrs + '><i>' + ico + '</i><span>' + esc(label) + '</span></button>';
      }
      var grid = '<div class="v431ProfGrid" data-v431-grid="1">' +
        cell('chat', act.chat, tr('cChat'), P_ICONS.cardChat) +
        cell('call', act.call, tr('cCall'), P_ICONS.normal) +
        cell('interp', act.interp, tr('cInterp'), P_ICONS.interp) +
        cell('locView', act.locView, tr('cLocView'), P_ICONS.locView) +
        cell('locSend', act.locSend, tr('cLocSend'), P_ICONS.locSend) +
        cell('contact', act.contact, tr('cContact'), P_ICONS.contact) +
        '</div>';
      /* 기존 세로 버튼 6개 제거(다른 버튼은 유지) */
      var used = [act.chat, act.call, act.interp, act.locView, act.locSend, act.contact];
      for (var u = 0; u < used.length; u++) if (used[u] && used[u].parentNode) used[u].parentNode.removeChild(used[u]);
      card.parentNode.insertBefore(document.createRange().createContextualFragment(grid), card.nextSibling);
    } catch (e) { }
  }

  /* =====================================================================
     ④ 예약 대화방 알림 — 일반 BeeChat 알림 스킵 + 오너 [가게명] 예약 요청 1번
     ===================================================================== */
  function roomMap() {
    var m = {};
    try {
      var W = OW() && OW().state ? OW().state() : null; var bk = (W && W.bookings) || [];
      for (var i = 0; i < bk.length; i++) {
        var b = bk[i] || {}; if (!b.roomId) continue;
        var rid = String(b.roomId);
        m[rid] = { bookingId: String(b.bookingId || ''), shopName: String(b.shopName || (W.shop && W.shop.name) || ''), status: String(b.status || ''), b: b };
      }
    } catch (e0) { }
    try {
      var R = (window.jb381 && jb381.book && jb381.book.state) ? jb381.book.state() : null; var mine = (R && R.mine) || [];
      for (var j = 0; j < mine.length; j++) {
        var b2 = mine[j] || {}; if (!b2.roomId) continue;
        var rid2 = String(b2.roomId); if (m[rid2]) continue;
        m[rid2] = { bookingId: String(b2.bookingId || ''), shopName: String(b2.shopName || ''), status: String(b2.status || ''), b: b2 };
      }
    } catch (e1) { }
    return m;
  }
  function isNewStatus(st) { st = String(st || ''); return st === 'requested' || st === 'counter_proposed' || st === 'cancel_requested'; }
  var alertLog431 = [], lastAlert431 = {};
  function ownerReservationAlert(rid, info, body, evtId) {
    try {
      if (!ownerModeOn()) return false;
      if (!rid) return false;
      var now = Date.now();
      if (lastAlert431[rid] && (now - lastAlert431[rid]) < 15000) return false;
      lastAlert431[rid] = now;
      var shop = String((info && info.shopName) || '');
      var title = '[' + (shop || '가게') + '] ' + tr('resvRequest');
      var bb = body || '';
      try {
        if (!bb && info && info.b) {
          var b = info.b; var nm = (b.userCard && (b.userCard.name || b.userCard.nickname)) || b.userName || '손님';
          bb = nm + ' ' + tr('resvReqBody') + ' · ' + String(b.date || '') + ' ' + String(b.time || '') + ' · ' + String(b.partySize || 1) + '명';
        }
      } catch (eB) { }
      /* 상단 배너 1번 (카톡 스타일) */
      try { if (window.jb379Banner && typeof jb379Banner.show === 'function') jb379Banner.show(title, bb || title, title.charAt(1) || 'B', { kind: 'booking', rid: rid }); } catch (eBn) { }
      /* 예약 전용 음성(new_request) — B 목소리 고정 멘트 mp3, 실패 시 TTS 폴백 · 같은 이벤트 1번 */
      var ctx = { kind: 'booking', bookingId: (info && info.bookingId) || '', roomId: rid, shopName: shop, evtId: 'v431:' + String(evtId || rid) };
      var ok = false;
      try { var W = OW(); if (W && typeof W._playAlertMp3 === 'function') ok = !!W._playAlertMp3('booking', ctx, ctx.evtId); } catch (eM) { ok = false; }
      if (!ok) { try { var W2 = OW(); if (W2 && typeof W2._speak === 'function') ok = !!W2._speak('booking', ctx); } catch (eS) { } }
      try { alertLog431.push({ kind: 'new_request', title: title, body: bb, roomId: rid, voice: ok, at: now }); if (alertLog431.length > 30) alertLog431.shift(); window.__v431AlertLog = alertLog431; } catch (eL) { }
      return true;
    } catch (e) { return false; }
  }
  function wrapNotify431() {
    try {
      var m = M();
      if (m && typeof m.notifyIncoming === 'function' && !m.notifyIncoming.__v431) {
        var orig = m.notifyIncoming;
        var w = function (roomId, title, body, msgId) {
          try {
            var rid = String(roomId || '');
            if (rid) {
              var rm = roomMap();
              if (rm[rid]) {
                if (ownerModeOn() && isNewStatus(rm[rid].status)) ownerReservationAlert(rid, rm[rid], '', String(msgId || rid));
                return false;
              }
            }
            var mid = String(msgId || '');
            if (mid.indexOf('unread:') === 0) {
              var rid2 = mid.split(':')[1] || '';
              var rm2 = roomMap();
              if (rid2 && rm2[rid2]) { return false; }
            }
          } catch (e0) { }
          return orig.apply(this, arguments);
        };
        w.__v431 = true; w.__orig = orig;
        try { m.notifyIncoming = w; } catch (e1) { }
        try { if (m.v379) m.v379.notifyIncoming = w; } catch (e2) { }
      }
    } catch (e) { }
    try {
      var j = window.jb342;
      if (j && typeof j.notifyInApp === 'function' && !j.notifyInApp.__v431) {
        var o2 = j.notifyInApp;
        var w2 = function (mode, title, body, msgId) {
          try {
            var mid = String(msgId || '');
            if (mid.indexOf('unread:') === 0) {
              var rid = mid.split(':')[1] || '';
              var rm = roomMap();
              if (rid && rm[rid]) return false;
            }
            if (String(title || '') === 'BeeChat' && mid && roomMap()[mid]) return false;
          } catch (e0) { }
          return o2.apply(this, arguments);
        };
        w2.__v431 = true; w2.__orig = o2;
        j.notifyInApp = w2;
      }
    } catch (e3) { }
    try {
      var bn = window.jb379Banner;
      if (bn && typeof bn.onPush === 'function' && !bn.onPush.__v431) {
        var o3 = bn.onPush;
        var w3 = function (d) {
          try {
            var rid = String((d && (d.roomId || d.rid || d.chatId)) || '');
            if (rid) {
              var rm = roomMap();
              if (rm[rid]) {
                if (ownerModeOn() && isNewStatus(rm[rid].status)) ownerReservationAlert(rid, rm[rid], String((d && (d.body || d.preview)) || ''), String((d && (d.msgId || d.messageId)) || rid));
                return false;
              }
            }
          } catch (e0) { }
          return o3.apply(this, arguments);
        };
        w3.__v431 = true; w3.__orig = o3;
        bn.onPush = w3;
      }
    } catch (e4) { }
    try {
      var hook = window.jb342OnPushHook;
      if (typeof hook === 'function' && !hook.__v431) {
        var w4 = function (d) {
          try {
            var rid = String((d && (d.roomId || d.rid || d.chatId)) || '');
            var ty = String((d && (d.type || d.workerType)) || '');
            /* 내가 보낸 메시지의 푸시 에코는 기존 핸들러(v426 166)가 처리하도록 넘긴다 */
            var myId = ''; try { var st0 = M() && M().getState ? M().getState() : null; myId = String((st0 && st0.profile && st0.profile.userId) || ''); } catch (eM0) { }
            var fromId = String((d && (d.fromUid || d.senderId || d.fromId || d.userId || d.from)) || '');
            if (myId && fromId && fromId === myId) return hook.apply(this, arguments);
            if (rid && /ch3_msg|ch3_message/.test(ty)) {
              var rm = roomMap();
              if (rm[rid]) {
                if (ownerModeOn() && isNewStatus(rm[rid].status)) ownerReservationAlert(rid, rm[rid], String((d && (d.body || d.preview)) || ''), String((d && (d.msgId || d.messageId)) || rid));
                return true;
              }
            }
          } catch (e0) { }
          return hook.apply(this, arguments);
        };
        w4.__v431 = true; w4.__orig = hook;
        window.jb342OnPushHook = w4;
      }
    } catch (e5) { }
  }

  /* =====================================================================
     ⑤ 새 요청 자동 전환 — 예약 현황 + BeeChat [가게]
     ===================================================================== */
  var ST = { prevNew: -1, shopFilter: 'all' };
  function newReqCount() {
    try { var W = OW(); if (W && W.badges && typeof W.badges.pendingAll === 'function') return Number(W.badges.pendingAll()) || 0; } catch (e0) { }
    try { var W2 = OW(); if (W2 && W2.state) { var arr = W2.state().bookings || [], n = 0; for (var i = 0; i < arr.length; i++) if (isNewStatus(arr[i] && arr[i].status)) n++; return n; } } catch (e1) { }
    return 0;
  }
  function autoSwitchNew() {
    try {
      var curr = newReqCount();
      var prev = ST.prevNew;
      ST.prevNew = curr;
      if (prev < 0) return false;
      if (!(curr > prev)) return false;
      var W = OW() && OW().state ? OW().state() : null;
      if (!W || !W.owner) return false;
      var sf = String(W.statusFilter || 'all');
      if (sf === 'approved' || sf === 'pending' || sf === 'closed') {
        try { OW()._setFilter('new'); } catch (e0) { }
      }
      if (ST.shopFilter && ST.shopFilter !== 'new') { ST.shopFilter = 'new'; paintShopFilter(); }
      /* [가게] 탭이 열려 있고 필터가 새 요청이 아니면 새 요청으로 (v437: v420 필터로 통일) */
      try {
        var st = M() && M().getState ? M().getState() : null;
        var fNow = 'all'; try { if (window.jb420Ux && jb420Ux.shop && typeof jb420Ux.shop.filter === 'function') fNow = String(jb420Ux.shop.filter() || 'all'); } catch (eF) { }
        if (st && st.open && st.tab === 'shop' && fNow !== 'new' && ST.shopFilter !== 'new') { ST.shopFilter = 'new'; paintShopFilter(); }
      } catch (e1) { }
      try { window.__v431AutoSwitch = { at: Date.now(), prev: prev, curr: curr }; } catch (e2) { }
      return true;
    } catch (e) { return false; }
  }
  function shopStatusOf(rid) {
    try { var rm = roomMap(); if (rm[rid]) return String(rm[rid].status || ''); } catch (e0) { }
    return '';
  }
  function paintShopFilter() {
    try {
      var tab = el('v406ShopTab'); if (!tab) return false;
      /* v437 — [가게] 탭 상태 칩은 v420 의 5탭(#v420ShopChips: 전체·새 요청·승인·방문 대기·종료 · 날짜 필터 반영) 하나만 남긴다.
         v431 이 따로 그리던 4탭(#v431ShopChips)은 중복이라 제거하고, 필터 선택은 v420 쪽으로 통일한다. */
      var dup = el('v431ShopChips');
      if (dup && dup.parentNode) dup.parentNode.removeChild(dup);
      var rows = qsa('#v406ShopList .ch3-room');
      for (var r = 0; r < rows.length; r++) { if (rows[r].classList.contains('v431Hide')) rows[r].classList.remove('v431Hide'); }
      if (ST.shopFilter !== 'all' && ST.shopFilter !== 'new' && ST.shopFilter !== 'approved' && ST.shopFilter !== 'closed') ST.shopFilter = 'all';
      try {
        if (window.jb420Ux && jb420Ux.shop && typeof jb420Ux.shop.filter === 'function') {
          var f420 = String(jb420Ux.shop.filter() || 'all');
          if (ST.last420 !== undefined && f420 !== ST.last420) ST.shopFilter = f420;   /* v420 칩 클릭으로 바뀜 */
          ST.last420 = f420;
          if (f420 !== ST.shopFilter && typeof jb420Ux.shop.setFilter === 'function') { jb420Ux.shop.setFilter(ST.shopFilter); ST.last420 = ST.shopFilter; }
        }
      } catch (e1) { }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     ⑥⑦ 간편 POS 결제 완료 ↔ 예약 완료 · 영수증 보강
     ===================================================================== */
  function shopAddressNow() {
    try { var O = (window.jb381 && jb381.owner && jb381.owner.state) ? jb381.owner.state() : null; var s = O && (O.shop || O.form); if (s) { var a = String(s.localAddress || s.address || '').trim(); if (a) return a; } } catch (e0) { }
    try { var W = OW() && OW().state ? OW().state() : null; if (W && W.shop) { var a2 = String(W.shop.localAddress || W.shop.address || '').trim(); if (a2) return a2; } } catch (e1) { }
    try { if (window.jb427Ux && jb427Ux.theme && jb427Ux.theme.current) { var sid = jb427Ux.theme.current().shopId; var O2 = jb381.owner.state(); var ss = (O2.shops || []); for (var i = 0; i < ss.length; i++) if (String(ss[i].shopId) === String(sid)) { var a3 = String(ss[i].localAddress || ss[i].address || '').trim(); if (a3) return a3; } } } catch (e2) { }
    return '';
  }
  var PAY_LABEL = { cash: 'payCash', card: 'payCard', qr: 'payQr', onsite: 'payOnsite' };
  function payLab431(m) { m = String(m || ''); var k = PAY_LABEL[m]; return k ? tr(k) : (m || tr('payOnsite')); }
  function stLab431(st) { st = String(st || ''); if (st === 'paid') return tr('paidDone'); if (st === 'void') return tr('voidTx'); return tr('unpaid'); }
  function receiptTextFix() {
    try {
      var body = el('v417PosRcBody'); if (!body) return false;
      var rows = qsa('.v417PosRcRow', body);
      for (var i = 0; i < rows.length; i++) {
        var lab = qs('span', rows[i]); var b = qs('b', rows[i]); if (!lab || !b) continue;
        var lt = String(lab.textContent || '').trim(); var bt = String(b.textContent || '');
        if (/^결제 방법$/.test(lt)) {
          var m = (bt.match(/\(([a-z]+)\)\s*$/i) || [])[1] || '';
          if (m) {
            var v = payLab431(m);
            if (b.textContent !== v) b.textContent = v;
          }
          if (b.id !== 'v417PosRcPay') b.id = 'v417PosRcPay';
        } else if (/^상태$/.test(lt)) {
          /* 원문 'paid · 결제 완료' 처럼 상태 코드가 들어 있을 때만 다듬는다 (반복 실행에 안전) */
          var mm = bt.match(/^\s*(paid|unpaid|void)\b/i);
          if (mm) { var v2 = stLab431(mm[1]); if (b.textContent !== v2) b.textContent = v2; }
        }
      }
      return true;
    } catch (e) { return false; }
  }
  function receiptAddAddress() {
    try {
      var rc = el('v417PosRc'); if (!rc || rc.hidden) return false;
      var body = el('v417PosRcBody'); if (!body) return false;
      if (qs('#v431RcAddr', body)) return true;
      var addr = shopAddressNow(); if (!addr) return false;
      var rows = qsa('.v417PosRcRow', body); var shopRow = null;
      for (var i = 0; i < rows.length; i++) { var sp = qs('span', rows[i]); if (sp && /^가게$/.test(String(sp.textContent || '').trim())) { shopRow = rows[i]; break; } }
      if (!shopRow) return false;
      var d = document.createElement('div'); d.className = 'v417PosRcRow v431RcAddr'; d.id = 'v431RcAddr';
      d.innerHTML = '<span>' + esc(tr('addr')) + '</span><b>' + esc(addr) + '</b>';
      if (shopRow.nextSibling) shopRow.parentNode.insertBefore(d, shopRow.nextSibling); else shopRow.parentNode.appendChild(d);
      return true;
    } catch (e) { return false; }
  }
  var completedFromPos = {};
  function completeBookingFromPos(bid) {
    try {
      bid = String(bid || ''); if (!bid) return false;
      if (completedFromPos[bid]) return false;
      var W = OW(); if (!W || !W.state) return false;
      var st = W.state(); var arr = st.bookings || []; var b = null;
      for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === bid) { b = arr[i]; break; }
      if (!b) return false;
      var cur = String(b.status || '');
      if (cur === 'completed' || cur === 'done') { completedFromPos[bid] = 1; return false; }
      completedFromPos[bid] = 1;
      b.status = 'completed'; b.completedAt = Date.now(); b.updatedAt = Date.now();
      st.seen = st.seen || {}; st.seen.ids = st.seen.ids || {}; st.seen.ids[bid] = 1;
      try { if (window.jb381 && jb381.api && typeof jb381.api.bookingAction === 'function') { Promise.resolve(jb381.api.bookingAction(bid, 'complete', {})).then(function () { }, function () { }); } } catch (e0) { }
      try { if (typeof W._render === 'function') W._render(); } catch (e1) { }
      try { if (W.badges && typeof W.badges.sync === 'function') W.badges.sync(); } catch (e2) { }
      try { if (W.chatRooms && typeof W.chatRooms.render === 'function') W.chatRooms.render(true); } catch (e3) { }
      try { var trel = el('v406ShopTab'); if (trel) { trel.setAttribute('data-v406-shoptab', ''); } } catch (e4) { }
      try { ST.shopFilter = ST.shopFilter || 'all'; } catch (e5) { }
      try { toast(tr('bkCompleted')); } catch (e6) { }
      try { window.__v431Completed = window.__v431Completed || []; window.__v431Completed.push(bid); } catch (e7) { }
      return true;
    } catch (e) { return false; }
  }
  function watchReceipt() {
    try {
      var rc = el('v417PosRc'); if (!rc || rc.hidden || rc.__v431obs) return;
      rc.__v431obs = true;
      var run = function () {
        try {
          if (rc.hidden) return;
          receiptTextFix(); receiptAddAddress();
          var send = el('v418RcSend');
          var key = send ? String(send.getAttribute('data-v418-rc-send') || '') : '';
          if (key.indexOf('b:') === 0) completeBookingFromPos(key.slice(2));
          if (rc.getAttribute('data-v431-bid') !== key) rc.setAttribute('data-v431-bid', key);
        } catch (e0) { }
      };
      var mo = new MutationObserver(function () { run(); });
      mo.observe(rc, { childList: true, subtree: true });
      run();
    } catch (e) { }
  }

  /* =====================================================================
     ⑧ 예약 현황 — 전체 카드 상태 배지 (그룹/필터 자체는 v389 grouped421)
     ===================================================================== */
  function statusKey431(b) {
    var st = String((b && b.status) || '');
    if (isNewStatus(st)) return 'new';
    if (st === 'approved') {
      try {
        var ds = String(jb389OwnerWin.state().dateSel || '');
        if (String(b.date || '') === ds) return 'visit';
      } catch (e0) { }
      return 'approved';
    }
    return 'closed';
  }
  function labelOfKey431(k) { return k === 'new' ? tr('stNew') : (k === 'visit' ? tr('stVisit') : (k === 'approved' ? tr('stApproved') : tr('stClosed'))); }
  function paintBookingBadges() {
    try {
      var W = OW() && OW().state ? OW().state() : null; if (!W) return;
      var list = el('v389BkList'); if (!list) return;
      var sf = String(W.statusFilter || 'all');
      var cards = qsa('.v389Bk', list);
      for (var i = 0; i < cards.length; i++) {
        var c = cards[i]; var st = String(c.getAttribute('data-status') || ''); var date = String(c.getAttribute('data-date') || '');
        var key = isNewStatus(st) ? 'new' : (st === 'approved' ? (date === String(W.dateSel || '') ? 'visit' : 'approved') : 'closed');
        var sum = qs('.v419BkSum', c);
        if (!sum) continue;
        var old = qs('.v431StBdg', sum);
        if (sf === 'all') {
          var txt = labelOfKey431(key);
          if (!old) {
            old = document.createElement('em'); old.className = 'v431StBdg st-' + key; old.setAttribute('data-v431-st', key);
            sum.appendChild(old);
          }
          if (old.getAttribute('data-v431-st') !== key) old.className = 'v431StBdg st-' + key;
          if (old.getAttribute('data-v431-st') !== key) old.setAttribute('data-v431-st', key);
          if (old.textContent !== txt) old.textContent = txt;
        } else if (old && old.parentNode) { old.parentNode.removeChild(old); }
      }
    } catch (e) { }
  }
  function watchWin431() {
    try {
      var body = el('v389WinBody'); if (!body || body.__v431obs) return;
      body.__v431obs = true;
      var mo = new MutationObserver(function () { try { paintBookingBadges(); } catch (e0) { } });
      mo.observe(body, { childList: true, subtree: true });
      paintBookingBadges();
    } catch (e) { }
  }

  /* =====================================================================
     ⑪ 실시간 번역 자막 — 화면 한 번 터치하면 자막만 숨김 (번역기는 유지)
     ===================================================================== */
  function capVisible() {
    try { var c = el('v405Cap'); return !!(c && c.classList && c.classList.contains('on')); } catch (e) { return false; }
  }
  function hideCaptionOnly() {
    try {
      if (typeof window.jb405CaptionHide === 'function') { window.jb405CaptionHide(); return true; }
      var c = el('v405Cap'); if (c) { c.classList.remove('on'); var i = qs('i', c); if (i) i.textContent = ''; }
      return true;
    } catch (e) { return false; }
  }
  function onCaptionTap(ev) {
    try {
      if (!capVisible()) return;
      hideCaptionOnly();
      try { window.__v431CapHidden = (window.__v431CapHidden || 0) + 1; } catch (e0) { }
      var tg = ev && ev.target; var inter = null;
      try { inter = (tg && tg.closest) ? tg.closest('button,a,input,textarea,select,[role="button"],[data-act],[data-v419-method]') : null; } catch (eC) { }
      if (!inter) { try { if (ev && ev.preventDefault) ev.preventDefault(); if (ev && ev.stopPropagation) ev.stopPropagation(); } catch (e1) { } }
    } catch (e) { }
  }

  /* =====================================================================
     ⑨ 168 — 홈 하단 접기에서 5칸 도크 유지 (상태 표시만)
     ===================================================================== */
  function syncDock431() {
    try {
      var bar = el('bottomToolsBar'); var root = document.documentElement;
      var col = !!(bar && bar.classList && bar.classList.contains('v274barhidden'));
      if (root.classList.contains('v431DockCollapsed') !== col) root.classList.toggle('v431DockCollapsed', col);
      var s = el('v274BarShowBtn'); if (s && col && !s.hidden) s.hidden = true;
    } catch (e) { }
  }

  /* =====================================================================
     도크 라벨 초간결 + 절전 토글 · OLED 절전 화면 + POS [메뉴 관리]
     ===================================================================== */
  function setDockLabel431(id, full, short) {
    try {
      var b = el(id); if (!b) return;
      if (b.getAttribute('data-full') !== full) b.setAttribute('data-full', full);
      if (b.getAttribute('data-short') !== short) b.setAttribute('data-short', short);
      var lb = qs('.v404Lb', b);
      if (lb) {
        var wide = false; try { wide = window.innerWidth >= 600; } catch (eW) { wide = false; }
        var t = wide ? full : short;
        if (lb.textContent !== t) lb.textContent = t;
      }
    } catch (e) { }
  }
  function shortDock431() {
    setDockLabel431('v402DockQr', tr('lbQr'), tr('lbQr'));
    setDockLabel431('v402DockPos', tr('lbPos'), tr('lbPos'));
    setDockLabel431('v402DockCh3', tr('lbChat'), tr('lbChat'));
    setDockLabel431('v402DockSplit2', tr('lb2p'), tr('lb2p'));
    setDockLabel431('v402DockSplit', tr('lb3p'), tr('lb3p'));
    setDockLabel431('v402DockOwner', tr('lbStore'), tr('lbStore'));
    /* 3분할 BeeChat 헤더의 v427 오너 토글 → 매장 ON/OFF (v427 이 다시 써도 바로 되돌린다) */
    try {
      var ot = el('v427OwnerToggle');
      if (ot) {
        if (!ot.__v431obs) {
          ot.__v431obs = true;
          try {
            var omo = new MutationObserver(function () { try { fixOwnerToggle431(); } catch (e) { } });
            omo.observe(ot, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['aria-pressed', 'class'] });
          } catch (eOmo) { }
        }
        fixOwnerToggle431();
      }
    } catch (eOt) { }
  }
  function fixOwnerToggle431() {
    try {
      var ot = el('v427OwnerToggle');
      var acct = isOwnerAcct431();
      var on = ownerModeOn();
      var root = document.documentElement;
      try { if (root.classList.contains('v437OwnerAcct') !== acct) root.classList.toggle('v437OwnerAcct', acct); } catch (eC) { }
      try { if (root.classList.contains('v437ShopOn') !== (acct && on)) root.classList.toggle('v437ShopOn', acct && on); } catch (eC2) { }
      if (ot) {
        setToggleDisp431(ot, acct);
        var txt = tr('lbStore') + ' ' + (on ? 'ON' : 'OFF');
        if (ot.textContent !== txt) ot.textContent = txt;
        if (ot.getAttribute('aria-label') !== txt) ot.setAttribute('aria-label', txt);
        if (ot.classList.contains('on') !== on) ot.classList.toggle('on', on);
        if (ot.getAttribute('aria-pressed') !== (on ? 'true' : 'false')) ot.setAttribute('aria-pressed', on ? 'true' : 'false');
      }
      var pw = el('v431PowerToggle');
      if (pw) {
        var showPw = acct && on;
        setToggleDisp431(pw, showPw);
        if (!showPw) {
          if (PS.on) setPower431(false);
          var ptxt = tr('powerSave') + ' OFF';
          if (pw.textContent !== ptxt) pw.textContent = ptxt;
        }
      }
    } catch (e) { }
  }
  function isOwnerAcct431() {
    try { return !!(window.jb410OwnerMode && typeof jb410OwnerMode.isOwnerAccount === 'function' && jb410OwnerMode.isOwnerAccount()); } catch (e) { return false; }
  }
  function setToggleDisp431(b, show) {
    try {
      if (!b) return;
      if (show) {
        try { b.style.removeProperty('display'); } catch (e0) { }
        if (b.classList.contains('v437Hide')) b.classList.remove('v437Hide');
        b.removeAttribute('aria-hidden');
      } else {
        try { b.style.setProperty('display', 'none', 'important'); } catch (e1) { }
        if (!b.classList.contains('v437Hide')) b.classList.add('v437Hide');
        b.setAttribute('aria-hidden', 'true');
      }
    } catch (e) { }
  }
  var PS = { on: false, idleAt: 0, lastAct: Date.now(), prevReq: -1, idleMin: 3 };
  function ensurePowerToggle() {
    try {
      var ot = el('v427OwnerToggle'); if (!ot || !ot.parentNode) return;
      var b = el('v431PowerToggle');
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.id = 'v431PowerToggle';
        b.setAttribute('data-v431-power', '1');
        b.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          setPower431(!PS.on);
        }, false);
        if (ot.nextSibling) ot.parentNode.insertBefore(b, ot.nextSibling); else ot.parentNode.appendChild(b);
      }
      var txt = tr('powerSave') + ' ' + (PS.on ? 'ON' : 'OFF');
      if (b.textContent !== txt) b.textContent = txt;
      b.setAttribute('aria-pressed', PS.on ? 'true' : 'false');
      b.setAttribute('aria-label', tr('powerSave'));
      if (b.classList.contains('on') !== PS.on) b.classList.toggle('on', PS.on);
      /* v437 — 매장 OFF(유저 모드)·일반 계정에서는 [절전] 숨김 */
      fixOwnerToggle431();
    } catch (e) { }
  }
  function todayBkCount431() {
    try {
      var W = OW() && OW().state ? OW().state() : null; if (!W) return 0;
      var today = ''; try { today = new Date().toISOString().slice(0, 10); } catch (e0) { }
      try { var d = new Date(); today = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); } catch (e1) { }
      var sel = String(W.dateSel || today); var arr = W.bookings || []; var n = 0;
      for (var i = 0; i < arr.length; i++) { var b = arr[i] || {}; if (String(b.date || '') !== sel) continue; var st = String(b.status || ''); if (st === 'rejected' || st === 'cancelled' || st === 'canceled' || st === 'expired') continue; n++; }
      return n;
    } catch (e) { return 0; }
  }
  function ensureOled() {
    try {
      var o = el('v431Oled');
      if (!o) {
        o = document.createElement('div'); o.id = 'v431Oled'; o.setAttribute('role', 'button'); o.setAttribute('aria-label', tr('powerSave'));
        o.innerHTML = '<div class="v431OledClock" id="v431OledClock"></div><div class="v431OledSub" id="v431OledSub"></div>';
        o.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } setPower431(false); }, false);
        o.addEventListener('touchstart', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } setPower431(false); }, false);
        (document.body || document.documentElement).appendChild(o);
      }
      return o;
    } catch (e) { return null; }
  }
  function paintOled() {
    try {
      var ck = el('v431OledClock'), sub = el('v431OledSub');
      var d = new Date();
      var hh = d.getHours(); var mm = d.getMinutes();
      var ampm = hh < 12 ? 'AM' : 'PM'; var h12 = hh % 12; if (!h12) h12 = 12;
      var time = h12 + ':' + (mm < 10 ? '0' + mm : mm) + ' ' + ampm;
      if (ck && ck.textContent !== time) ck.textContent = time;
      var s2 = tr('todayBookings', { n: todayBkCount431() });
      if (sub && sub.textContent !== s2) sub.textContent = s2;
    } catch (e) { }
  }
  /* v434 169: 절전/대기 화면 진입/해제를 안드로이드에 알린다 — 상태바·내비게이션 바를 검정(#000)으로 칠하고 systemBars 숨김 강제 */
  function notifyPowerNative434(on) {
    try {
      var A = window.AndroidBridge || window.AndroidNative;
      if (A && typeof A.setPowerSaveOverlay === 'function') { A.setPowerSaveOverlay(!!on); return true; }
    } catch (eN) { }
    return false;
  }
  function setPower431(on) {
    PS.on = !!on; PS.lastAct = Date.now();
    try {
      var o = on ? ensureOled() : el('v431Oled');
      if (o) o.classList.toggle('on', !!on);
      var root = document.documentElement;
      if (root.classList.contains('v431PowerSave') !== !!on) root.classList.toggle('v431PowerSave', !!on);
    } catch (e0) { }
    try { notifyPowerNative434(PS.on); } catch (eN0) { }
    ensurePowerToggle();
    if (on) paintOled();
    try { window.__v431Power = { on: PS.on, at: Date.now() }; } catch (e1) { }
    return PS.on;
  }
  function powerTick() {
    try {
      if (PS.on) paintOled();
      else if (PS.prevReq >= 0 && newReqCount() > PS.prevReq) { /* 새 예약 인입 → 절전 해제 */ setPower431(false); }
      PS.prevReq = newReqCount();
      /* N분 무조작 → 절전 (3분할 오너 화면에서만) */
      try {
        if (!PS.on && document.documentElement.classList.contains('v403Split') && ownerModeOn()) {
          if (Date.now() - PS.lastAct > PS.idleMin * 60000) setPower431(true);
        }
      } catch (e1) { }
    } catch (e) { }
  }
  function menuMgr431() {
    try {
      var m = el('v421CatMenu'); if (!m) return;
      /* 마사지·스파(v426)는 [코스 등록] 으로 바꾸는 중 — 우리가 바꿔 둔 게 있으면 되돌려 준다 */
      try {
        if (window.jb426Massage && typeof jb426Massage.isMassage === 'function' && jb426Massage.isMassage()) {
          var lbm = tr('menuManage');
          if (String(m.textContent || '').trim() === lbm) m.textContent = '메뉴 등록';
          return;
        }
      } catch (eM) { }
      /* 기본 라벨 '메뉴 등록' 만 '메뉴 관리' 로 — 마사지·스파의 '코스 등록'(v426)은 그대로 둔다 */
      var cur = String(m.textContent || '').trim();
      var lb = tr('menuManage');
      var base = { ko: '메뉴 등록', en: 'Menu register', ja: 'メニュー登録', zh: '添加菜单', th: 'ลงทะเบียนเมนู', vi: 'Đăng ký menu', es: 'Registrar menú', ru:'Регистрация меню' };
      var isBase = (cur === '메뉴 등록') || (cur === lb);
      for (var b in base) if (Object.prototype.hasOwnProperty.call(base, b) && cur === base[b]) isBase = true;
      if (isBase && cur !== lb) m.textContent = lb;
      var hints = qsa('#v419PosGrid .v419GridHint');
      for (var i = 0; i < hints.length; i++) {
        var t = String(hints[i].textContent || '');
        if (t.indexOf('[메뉴 등록]') >= 0) hints[i].textContent = t.split('[메뉴 등록]').join('[' + lb + ']');
      }
      /* 메뉴판 관리 아래 2줄 긴 안내 → 「내 게시글에 바로 반영돼요.」 1줄 */
      var mh = qsa('#v417Pos .v419MngHint');
      for (var k = 0; k < mh.length; k++) { var ht = tr('mngHint'); if (mh[k].textContent !== ht) mh[k].textContent = ht; }
    } catch (e) { }
  }

  /* =====================================================================
     tick
     ===================================================================== */
  var busy = false;
  function roomOpen431() { try { var rm = el('v381RoomModal'); return !!(rm && !rm.hidden); } catch (e) { return false; } }
  function shown431(id) {
    try { var e = el(id); if (!e || e.hidden) return false; var r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; } catch (e0) { return false; }
  }
  function tick() {
    if (busy) return; busy = true;
    try { syncTint(); } catch (e0) { }
    if (!roomOpen431()) {
      if (shown431('v374Dialer')) { try { wireDial431(); paintDialContacts(); } catch (e1) { } }
      if (shown431('ch3App')) { try { upgradeProfileCard(); } catch (e3) { } }
    }
    try { ensureFriendRefresh(); } catch (e2) { }
    try { wrapNotify431(); } catch (e4) { }
    try { autoSwitchNew(); } catch (e5) { }
    if (shown431('v417PosRc')) { try { watchReceipt(); receiptTextFix(); receiptAddAddress(); } catch (e6) { } }
    if (shown431('v389Win') && el('v389BkList')) { try { watchWin431(); paintBookingBadges(); } catch (e7) { } }
    if (!roomOpen431() && el('v406ShopTab')) { try { paintShopFilter(); } catch (e8) { } }
    try { syncDock431(); } catch (e9) { }
    try { shortDock431(); ensurePowerToggle(); powerTick(); } catch (e10) { }
    if (!roomOpen431() && shown431('v417Pos')) { try { menuMgr431(); } catch (e11) { } }
    busy = false;
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onCaptionTap, true); } catch (e1) { }
    try { document.addEventListener('touchstart', function () { PS.lastAct = Date.now(); }, true); } catch (e1b) { }
    try { document.addEventListener('click', function () { PS.lastAct = Date.now(); }, true); } catch (e1c) { }
    try { window.addEventListener('jb431:probe', function () { tick(); }); } catch (e2) { }
    try { setInterval(tick, 500); } catch (e3) { }
    try { setTimeout(tick, 100); } catch (e4) { }
  }

  window.jb431Polish = {
    version: VERSION, T: T, tr: tr, tick: tick,
    dial: { folder: function (f) { DL.folder = (f === 'friends' || f === 'shops') ? f : ''; var b = el('v375DlContacts'); if (b) b.removeAttribute('data-v431-sig'); return paintDialContacts(); }, list: { friends: dialFriends, shops: dialShops }, phoneSync: phoneSyncOn, setPhoneSync: setPhoneSync, openSettings: openDialSettings },
    alerts: { log: function () { return alertLog431.slice(); }, rooms: roomMap, ownerAlert: ownerReservationAlert },
    newReq: { count: newReqCount, autoSwitch: autoSwitchNew, shopFilter: function () { return ST.shopFilter; }, setShopFilter: function (f) { ST.shopFilter = String(f || 'all'); return paintShopFilter(); }, prev: function () { return ST.prevNew; }, _setPrev: function (n) { ST.prevNew = Number(n); } },
    pos: { completeBooking: completeBookingFromPos, receiptFix: function () { receiptTextFix(); receiptAddAddress(); } },
    caption: { visible: capVisible, hide: hideCaptionOnly },
    dock: { short: shortDock431 },
    power: { on: function () { return PS.on; }, set: setPower431, toggle: function () { return setPower431(!PS.on); }, oled: ensureOled, idleMin: function (n) { if (n != null) PS.idleMin = Number(n) || 3; return PS.idleMin; }, touch: function () { PS.lastAct = Date.now(); } },
    LS: { PHONE_SYNC: LS_PHONE_SYNC }
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
