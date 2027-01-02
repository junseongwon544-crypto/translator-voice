/* =====================================================================
   v427 — 실기기 UX 8건 + 스티어링 보강 (단독 모듈 · 기존 모듈 무수정)
     ① 내 가게(.v381Sheet) 스크롤 · 도크 여백 · touch-action
     ② 내 가게 오른쪽 잘림(게재 중 배지 · 3. 시간표 탭) — min-width:0 · overflow-x:hidden
     ③ 태블릿 가로 온보딩(#aiSettingsBox) ↔ 여행 비서(#aiMainBox) 겹침 — [hidden] 무력화 원인 수정
     ④ 3분할 BeeChat 상단 상태 메시지 제거 → 오너 모드 ON/OFF 토글
     ⑤ [가게 관리] 전용 창(4종: 불 끄고 켜기 · 방해 금지 시간 · 스피커 볼륨 · 티켓 구매)
     ⑥ [하루 브리핑] [통합 | 1호점 | 2호점 …] 탭 + 지점 테마색 [확인]
     ⑦ 안내·설명 문구 일괄 숨김 + (?) 도움말 팝업(즉시 자동 확정·가게 공개 상태·사진·가게 소개글·위치·예상 매출)
     ⑧ 지점 칩 롱프레스(touchstart·contextmenu 대응 450ms) → 이름 변경 / 오늘 휴무 / 잠시 예약 중지 / 지점 색상(자유 컬러 피커)
        · 칩 자체가 가게 이름(기본 1호점·2호점, 변경명 즉시 반영) · 헤더·BeeChat [가게] 배지·브리핑 탭·가게 관리 동기화
        · 중복 상단 바(#v406V389ShopHead) 숨김
     ⑨ 지점 테마색 통일 — 헤더 · 3분할 세로선(2px 대칭) · 칩 · [가게 관리] · [하루 브리핑] · [확인] · 오너 모드(화이트 + 테마)
     ⑩ 배터리 최적화·권한 안내 최상단 z-index
     ⑪ 전 화면 Gowun Dodum 글씨체 보강 (글씨 크기 무수정)
     7개 국어 · 라이트/다크 · API 0원
   ===================================================================== */
(function () {
  'use strict';
  if (window.jb427Ux) return;
  var VERSION = 427;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_MGMT = 'jb423_shop_mgmt_v1';
  var LS_LABELS = 'jb427_shop_labels_v1';
  var LS_BASE = 'jb427_shop_base_v1';
  var LS_SET = 'jb427_shop_ctrl_v1';
  var BRANCH_HEX = { '1': '#2563EB', '2': '#D97706', '3': '#059669', '4': '#7C3AED' };
  var DEF_SET = { lights: true, dnd: false, dndStart: '22:00', dndEnd: '09:00', volume: 70 };

  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    ownerMode: { ko: '오너 모드', en: 'Owner mode', ja: 'オーナーモード', zh: '店主模式', th: 'โหมดเจ้าของ', vi: 'Chế độ chủ', es: 'Modo dueño', ru:'Режим владельца' },
    on: { ko: 'ON', en: 'ON', ja: 'ON', zh: 'ON', th: 'ON', vi: 'ON', es: 'ON', ru:'НА' },
    off: { ko: 'OFF', en: 'OFF', ja: 'OFF', zh: 'OFF', th: 'OFF', vi: 'OFF', es: 'OFF', ru:'ВЫКЛЮЧЕННЫЙ' },
    ownerNeed: { ko: '사장님 계정에서만 오너 모드를 켤 수 있어요', en: 'Only an owner account can turn on owner mode', ja: 'オーナーアカウントのみオーナーモードをオンにできます', zh: '只有店主账户可以开启店主模式', th: 'เฉพาะบัญชีเจ้าของร้านเท่านั้นที่เปิดโหมดเจ้าของได้', vi: 'Chỉ tài khoản chủ cửa hàng mới bật được chế độ chủ', es: 'Solo una cuenta de propietario puede activar el modo dueño', ru:'Только учетная запись владельца может включить режим владельца.' },
    shopMgr: { ko: '가게 관리', en: 'Shop settings', ja: '店舗管理', zh: '店铺管理', th: 'จัดการร้าน', vi: 'Quản lý cửa hàng', es: 'Gestionar tienda', ru:'Настройки магазина' },
    lights: { ko: '불 끄고 켜기', en: 'Lights on/off', ja: '照明のオン・オフ', zh: '开关灯', th: 'เปิด-ปิดไฟ', vi: 'Bật/tắt đèn', es: 'Luz encendida/apagada', ru:'Свет вкл/выкл' },
    soon: { ko: '연동 준비 중', en: 'Integration coming soon', ja: '連携準備中', zh: '联动准备中', th: 'กำลังเตรียมเชื่อมต่อ', vi: 'Đang chuẩn bị kết nối', es: 'Integración en preparación', ru:'Интеграция скоро будет' },
    onState: { ko: '켜짐', en: 'On', ja: 'オン', zh: '开启', th: 'เปิด', vi: 'Bật', es: 'Encendido', ru:'На' },
    offState: { ko: '꺼짐', en: 'Off', ja: 'オフ', zh: '关闭', th: 'ปิด', vi: 'Tắt', es: 'Apagado', ru:'Выключенный' },
    dnd: { ko: '방해 금지 시간', en: 'Do not disturb', ja: 'おやすみ時間', zh: '免打扰时间', th: 'เวลาห้ามรบกวน', vi: 'Giờ không làm phiền', es: 'No molestar', ru:'Просьба не беспокоить' },
    volume: { ko: '스피커 볼륨', en: 'Speaker volume', ja: 'スピーカー音量', zh: '扬声器音量', th: 'ระดับเสียงลำโพง', vi: 'Âm lượng loa', es: 'Volumen del altavoz', ru:'Громкость динамика' },
    testPlay: { ko: '테스트 재생', en: 'Test sound', ja: '音をテスト', zh: '试听', th: 'ทดสอบเสียง', vi: 'Nghe thử', es: 'Probar sonido', ru:'Тестовый звук' },
    ticket: { ko: '티켓 구매', en: 'Buy tickets', ja: 'チケット購入', zh: '购买票券', th: 'ซื้อตั๋ว', vi: 'Mua vé', es: 'Comprar tickets', ru:'Купить билеты' },
    promo: { ko: '오픈 프로모션 단가', en: 'Opening promo price', ja: 'オープンプロモ価格', zh: '开业促销价', th: 'ราคาโปรโมชั่นเปิดร้าน', vi: 'Giá khai trương', es: 'Precio promocional de apertura', ru:'Цена открытия акции' },
    paySoon: { ko: '결제 준비 중', en: 'Payment coming soon', ja: '決済準備中', zh: '支付准备中', th: 'กำลังเตรียมการชำระเงิน', vi: 'Đang chuẩn bị thanh toán', es: 'Pago en preparación', ru:'Платеж скоро будет' },
    buySoon: { ko: '구매 준비 중', en: 'Purchase coming soon', ja: '購入準備中', zh: '购买准备中', th: 'กำลังเตรียมการซื้อ', vi: 'Đang chuẩn bị mua', es: 'Compra en preparación', ru:'Покупка скоро будет' },
    thai: { ko: '태국 · THB', en: 'Thailand · THB', ja: 'タイ · THB', zh: '泰国 · THB', th: 'ไทย · THB', vi: 'Thái Lan · THB', es: 'Tailandia · THB', ru:'Таиланд · THB' },
    viet: { ko: '베트남 · VND', en: 'Vietnam · VND', ja: 'ベトナム · VND', zh: '越南 · VND', th: 'เวียดนาม · VND', vi: 'Việt Nam · VND', es: 'Vietnam · VND', ru:'Вьетнам · VND' },
    apply: { ko: '적용', en: 'Apply', ja: '適用', zh: '应用', th: 'ใช้', vi: 'Áp dụng', es: 'Aplicar', ru:'Применять' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    ok: { ko: '확인', en: 'OK', ja: '確認', zh: '确认', th: 'ตกลง', vi: 'OK', es: 'Aceptar', ru:'ХОРОШО' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    rename: { ko: '이름 변경', en: 'Rename', ja: '名前を変更', zh: '修改名称', th: 'เปลี่ยนชื่อ', vi: 'Đổi tên', es: 'Cambiar nombre', ru:'Переименовать' },
    holiday: { ko: '오늘 휴무 ON/OFF', en: 'Closed today ON/OFF', ja: '本日休業 ON/OFF', zh: '今日休息 ON/OFF', th: 'วันนี้หยุด ON/OFF', vi: 'Nghỉ hôm nay ON/OFF', es: 'Cerrado hoy ON/OFF', ru:'Сегодня закрыто ВКЛ/ВЫКЛ' },
    pause: { ko: '잠시 예약 중지', en: 'Pause bookings', ja: '予約を一時停止', zh: '暂停预约', th: 'หยุดรับจองชั่วคราว', vi: 'Tạm dừng nhận đặt', es: 'Pausar reservas', ru:'Приостановить бронирование' },
    color: { ko: '지점 색상 바꾸기', en: 'Change branch color', ja: '店舗カラーを変更', zh: '更改分店颜色', th: 'เปลี่ยนสีสาขา', vi: 'Đổi màu chi nhánh', es: 'Cambiar color de sucursal', ru:'Изменить цвет ветки' },
    colorPick: { ko: '색상 직접 선택', en: 'Pick a color', ja: '色を選ぶ', zh: '选择颜色', th: 'เลือกสี', vi: 'Chọn màu', es: 'Elegir color', ru:'Выберите цвет' },
    renameTitle: { ko: '가게 이름 변경', en: 'Rename shop', ja: '店舗名を変更', zh: '修改店铺名称', th: 'เปลี่ยนชื่อร้าน', vi: 'Đổi tên cửa hàng', es: 'Cambiar nombre de tienda', ru:'Переименовать магазин' },
    nameEmpty: { ko: '이름을 입력해 주세요', en: 'Please enter a name', ja: '名前を入力してください', zh: '请输入名称', th: 'กรุณากรอกชื่อ', vi: 'Vui lòng nhập tên', es: 'Introduce un nombre', ru:'Пожалуйста, введите имя' },
    colorDone: { ko: '지점 색상을 바꿨어요', en: 'Branch color updated', ja: '店舗カラーを変更しました', zh: '已更改分店颜色', th: 'เปลี่ยนสีสาขาแล้ว', vi: 'Đã đổi màu chi nhánh', es: 'Color de sucursal actualizado', ru:'Цвет ветки обновлен.' },
    nameDone: { ko: '이름을 바꿨어요', en: 'Name updated', ja: '名前を変更しました', zh: '已修改名称', th: 'เปลี่ยนชื่อแล้ว', vi: 'Đã đổi tên', es: 'Nombre actualizado', ru:'Имя обновлено' },
    briefAll: { ko: '통합', en: 'All', ja: '統合', zh: '合并', th: 'รวม', vi: 'Tổng hợp', es: 'Total', ru:'Все' },
    brTotal: { ko: '총 건수', en: 'Total', ja: '合計', zh: '总件数', th: 'ทั้งหมด', vi: 'Tổng số', es: 'Total', ru:'Общий' },
    brApproved: { ko: '승인', en: 'Approved', ja: '承認', zh: '已批准', th: 'อนุมัติ', vi: 'Đã duyệt', es: 'Aprobadas', ru:'Одобренный' },
    brPending: { ko: '대기', en: 'Pending', ja: '保留', zh: '等待', th: 'รอดำเนินการ', vi: 'Chờ', es: 'Pendientes', ru:'В ожидании' },
    brCancelled: { ko: '취소', en: 'Cancelled', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Đã hủy', es: 'Canceladas', ru:'Отменено' },
    brNoShow: { ko: '노쇼', en: 'No-show', ja: 'ノーショー', zh: '未到店', th: 'ไม่มา', vi: 'Không đến', es: 'Ausencias', ru:'Неявка' },
    brCompleted: { ko: '완료', en: 'Completed', ja: '完了', zh: '完成', th: 'เสร็จสิ้น', vi: 'Hoàn tất', es: 'Completadas', ru:'Завершенный' },
    brRevenue: { ko: '예상 매출', en: 'Est. revenue', ja: '予想売上', zh: '预计销售额', th: 'รายได้คาดการณ์', vi: 'Doanh thu dự kiến', es: 'Ingresos estimados', ru:'Стандартное восточное время. доход' },
    brRejected: { ko: '거절', en: 'Rejected', ja: '拒否', zh: '拒绝', th: 'ปฏิเสธ', vi: 'Từ chối', es: 'Rechazadas', ru:'Отклоненный' },
    brQuote: { ko: '견적', en: 'Quote', ja: '見積', zh: '报价', th: 'ใบเสนอราคา', vi: 'Báo giá', es: 'Presupuesto', ru:'Цитировать' },
    brUnit: { ko: '{n}건', en: '{n}', ja: '{n}件', zh: '{n}件', th: '{n} รายการ', vi: '{n} mục', es: '{n}', ru:'{n}' },
    brEmpty: { ko: '이 날은 예약이 없어요', en: 'No bookings on this day', ja: 'この日の予約はありません', zh: '这一天没有预约', th: 'วันนี้ไม่มีการจอง', vi: 'Ngày này không có đặt chỗ', es: 'No hay reservas este día', ru:'На этот день заказов нет' }
  };
  function tr(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) { for (var x in vars) if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); }
    return s;
  }
  /* (?) 도움말 6종 — 7개 국어 */
  var HELP = {
    autoConfirm: {
      t: { ko: '즉시 자동 확정', en: 'Instant auto-confirm', ja: '即時自動確定', zh: '立即自动确认', th: 'ยืนยันอัตโนมัติทันที', vi: 'Tự động xác nhận ngay', es: 'Confirmación automática inmediata', ru:'Мгновенное автоподтверждение' },
      d: { ko: '켜면 예약 요청이 들어오자마자 바로 확정돼요. 끄면 20분 안에 승인이나 거절을 해야 하고, 20분이 지나면 자동으로 취소돼요.', en: 'When on, a booking request is confirmed the moment it arrives. When off, you have 20 minutes to approve or reject it — after 20 minutes it is cancelled automatically.', ja: 'オンにすると予約リクエストが届いた瞬間に確定します。オフの場合は20分以内に承認か拒否が必要で、20分を過ぎると自動キャンセルされます。', zh: '开启后预约请求一到就立即确认。关闭后需在20分钟内批准或拒绝，超过20分钟会自动取消。', th: 'เมื่อเปิด คำขอจองจะได้รับการยืนยันทันทีที่เข้ามา เมื่อปิดต้องอนุมัติหรือปฏิเสธภายใน 20 นาที เกิน 20 นาทีจะถูกยกเลิกอัตโนมัติ', vi: 'Khi bật, yêu cầu đặt chỗ được xác nhận ngay khi đến. Khi tắt, bạn có 20 phút để duyệt hoặc từ chối — quá 20 phút sẽ tự động hủy.', es: 'Si está activado, la solicitud se confirma al instante. Si está desactivado, tienes 20 minutos para aprobar o rechazar; pasados 20 minutos se cancela automáticamente.', ru:'Если включено, запрос на бронирование подтверждается в момент его поступления. Если этот параметр отключен, у вас есть 20 минут, чтобы одобрить или отклонить его — через 20 минут он автоматически отменяется.' }
    },
    publish: {
      t: { ko: '가게 공개 상태', en: 'Shop visibility', ja: '店舗の公開状態', zh: '店铺公开状态', th: 'สถานะการแสดงร้าน', vi: 'Trạng thái hiển thị cửa hàng', es: 'Visibilidad de la tienda', ru:'Видимость магазина' },
      d: { ko: '게재 중이면 유저 HoneyWay 목록과 상세에 보여요. 내려두기(비공개)를 누르면 목록과 상세에서 잠시 숨겨지고, 언제든 다시 공개할 수 있어요.', en: 'While listed, your shop appears in the HoneyWay list and detail page. Hiding it (private) temporarily removes it from both, and you can publish again anytime.', ja: '掲載中はHoneyWayの一覧と詳細に表示されます。「非公開にする」を押すと一覧と詳細から一時的に隠れ、いつでも再公開できます。', zh: '展示中时会出现在 HoneyWay 列表和详情页。按下架（不公开）会暂时从列表和详情隐藏，随时可以重新公开。', th: 'เมื่อเผยแพร่ ร้านจะแสดงในรายการและหน้ารายละเอียด HoneyWay เมื่อซ่อน (ไม่เผยแพร่) จะถูกซ่อนชั่วคราวและเปิดใหม่ได้ทุกเมื่อ', vi: 'Khi đang hiển thị, cửa hàng xuất hiện trong danh sách và trang chi tiết HoneyWay. Khi ẩn (riêng tư), cửa hàng tạm ẩn khỏi cả hai và có thể hiển thị lại bất cứ lúc nào.', es: 'Mientras está publicado, tu local aparece en la lista y el detalle de HoneyWay. Al ocultarlo (privado) desaparece temporalmente de ambos y puedes volver a publicarlo cuando quieras.', ru:'Пока он указан в списке, ваш магазин отображается в списке HoneyWay и на странице сведений. Скрытие (частное) временно удаляет его из обоих источников, и вы можете опубликовать его снова в любое время.' }
    },
    photos: {
      t: { ko: '사진', en: 'Photos', ja: '写真', zh: '照片', th: 'รูปภาพ', vi: 'Ảnh', es: 'Fotos', ru:'Фотографии' },
      d: { ko: '가게 사진은 최대 5장까지 올릴 수 있어요. 한 번에 여러 장을 고르면 앱에 맞게 자동으로 줄여 저장하고, 대표 사진은 가게 카드와 상세 맨 위에 크게 보여요.', en: 'You can upload up to 5 shop photos. Pick several at once and they are resized automatically to fit the app; the cover photo appears large on your shop card and detail page.', ja: '店舗写真は最大5枚までアップロードできます。複数枚を一度に選ぶとアプリに合わせて自動で縮小保存され、代表写真は店舗カードと詳細の上部に大きく表示されます。', zh: '店铺照片最多可上传5张。一次选择多张时会按应用自动缩小保存，代表照片会放大显示在店铺卡片和详情页顶部。', th: 'อัปโหลดรูปหน้าร้านได้สูงสุด 5 รูป เลือกหลายรูปพร้อมกันได้ระบบจะย่อให้พอดีแอปอัตโนมัติ รูปหลักจะแสดงใหญ่บนการ์ดและหน้าแรกของหน้ารายละเอียด', vi: 'Có thể tải lên tối đa 5 ảnh cửa hàng. Chọn nhiều ảnh cùng lúc sẽ được tự động thu nhỏ cho vừa ứng dụng; ảnh đại diện hiển thị lớn trên thẻ và đầu trang chi tiết.', es: 'Puedes subir hasta 5 fotos del local. Si eliges varias a la vez se reducen automáticamente para la app; la foto principal se ve en grande en la tarjeta y en la parte superior del detalle.', ru:'Вы можете загрузить до 5 фотографий магазина. Выберите несколько одновременно, и их размер автоматически изменится в соответствии с приложением; Фотография обложки отображается большой на карточке вашего магазина и на странице сведений.' }
    },
    intro: {
      t: { ko: '가게 소개글', en: 'Shop introduction', ja: '店舗紹介文', zh: '店铺介绍', th: 'คำแนะนำร้าน', vi: 'Giới thiệu cửa hàng', es: 'Presentación del local', ru:'Введение в магазин' },
      d: { ko: '사진과 글을 자유롭게 넣어 블로그처럼 꾸밀 수 있어요. 여기서 쓴 내용은 유저 가게 상세에 그대로 보여요.', en: 'Mix photos and text freely like a blog. What you write here appears as-is on the guest shop detail page.', ja: '写真と文章を自由に組み合わせてブログのように作れます。ここで書いた内容はユーザーの店舗詳細にそのまま表示されます。', zh: '可以像博客一样自由添加照片和文字。这里写的内容会原样展示在用户的店铺详情页。', th: 'ใส่รูปและข้อความได้อิสระเหมือนบล็อก เนื้อหาที่เขียนที่นี่จะแสดงบนหน้ารายละเอียดร้านของผู้ใช้ตามเดิม', vi: 'Thoải mái kết hợp ảnh và chữ như blog. Nội dung viết ở đây hiển thị nguyên văn trên trang chi tiết cửa hàng của khách.', es: 'Combina fotos y texto libremente como un blog. Lo que escribes aquí aparece tal cual en el detalle del local que ve el cliente.', ru:'Свободно смешивайте фотографии и текст, как в блоге. То, что вы здесь пишете, отображается на странице сведений о гостевом магазине в неизменном виде.' }
    },
    location: {
      t: { ko: '위치', en: 'Location', ja: '位置', zh: '位置', th: 'ตำแหน่ง', vi: 'Vị trí', es: 'Ubicación', ru:'Расположение' },
      d: { ko: '지역과 주소를 적고 구글 지도 공유 링크를 붙이면 좌표를 자동으로 찾아 저장해요. 유저 화면에 지도와 길찾기 버튼이 생겨요.', en: 'Enter the area and address, then paste a Google Maps share link — coordinates are found and saved automatically. Guests get a map and directions button.', ja: '地域と住所を入力し、Googleマップの共有リンクを貼ると座標を自動で取得して保存します。ユーザー画面に地図とルート案内ボタンが表示されます。', zh: '填写地区和地址后粘贴谷歌地图分享链接，会自动查找并保存坐标。用户页面会出现地图和路线按钮。', th: 'กรอกพื้นที่และที่อยู่ แล้ววางลิงก์แชร์ Google Maps ระบบจะค้นหาและบันทึกพิกัดให้อัตโนมัติ หน้าผู้ใช้จะมีแผนที่และปุ่มนำทาง', vi: 'Nhập khu vực và địa chỉ rồi dán liên kết chia sẻ Google Maps — tọa độ sẽ được tự động tìm và lưu. Trang khách có bản đồ và nút chỉ đường.', es: 'Escribe la zona y la dirección y pega un enlace compartido de Google Maps: las coordenadas se buscan y guardan solas. El cliente verá un mapa y un botón de indicaciones.', ru:'Введите район и адрес, затем вставьте ссылку на общий ресурс Google Maps — координаты будут найдены и сохранены автоматически. Гости получают карту и кнопку направления.' }
    },
    revenue: {
      t: { ko: '예상 매출', en: 'Estimated revenue', ja: '予想売上', zh: '预计销售额', th: 'รายได้คาดการณ์', vi: 'Doanh thu dự kiến', es: 'Ingresos estimados', ru:'Предполагаемый доход' },
      d: { ko: '승인·완료된 예약의 금액을 합친 금액이에요. 현장 결제 기준이고 견적 예약(가격 숨김)은 빼요.', en: 'This is the sum of approved and completed bookings. It assumes payment on site and excludes quote-only bookings (price hidden).', ja: '承認・完了した予約の金額を合計した金額です。現地決済が前提で、見積予約（価格非表示）は含みません。', zh: '这是已批准和已完成预约金额的合计。按现场付款计算，不含报价预约（隐藏价格）。', th: 'เป็นผลรวมของยอดจองที่อนุมัติและเสร็จสิ้นแล้ว คิดตามการชำระเงินหน้างาน และไม่รวมการจองแบบใบเสนอราคา (ซ่อนราคา)', vi: 'Đây là tổng tiền các đặt chỗ đã duyệt và hoàn tất. Tính theo thanh toán tại chỗ và không gồm đặt chỗ báo giá (ẩn giá).', es: 'Es la suma de las reservas aprobadas y completadas. Se calcula con pago en el local y excluye las reservas de presupuesto (precio oculto).', ru:'Это сумма одобренных и завершенных бронирований. Он предполагает оплату на месте и исключает бронирование только по предварительному расчету (цена скрыта).' }
    }
  };

  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, root) { try { return (root || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(s)); } catch (e) { return []; } }
  function toast(msg) {
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(msg); return; } } catch (e0) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(msg); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(msg); return; } } catch (e2) { }
  }
  function lsJson(k, def) { try { var raw = localStorage.getItem(k); if (!raw) return def; var o = JSON.parse(raw); return (o && typeof o === 'object') ? o : def; } catch (e) { return def; } }
  function lsSet(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); } catch (e) { } }
  function hasOwn(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function W389S() { var w = W389(); try { return w && w.state ? w.state() : null; } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function ownerShops() {
    var arr = [];
    try { var O = OState(); if (O && O.shops && O.shops.length) arr = O.shops; } catch (e0) { }
    if (!arr.length) { try { var W = W389S(); if (W && W.shops && W.shops.length) arr = W.shops; } catch (e1) { } }
    /* v438 P0: 고정 순서 — 서버가 순서를 바꿔도 번호·기본 색이 바뀌지 않는다 */
    try { if (arr.length && typeof window.jb438SortShops === 'function') arr = window.jb438SortShops(arr); } catch (e2) { }
    return arr;
  }
  function shopKey(s) { return s ? String(s.shopId || s._draftId || '') : ''; }
  function shopIndex(sid) {
    sid = String(sid || ''); var arr = ownerShops();
    for (var i = 0; i < arr.length; i++) if (shopKey(arr[i]) === sid) return i + 1;
    return 0;
  }
  function shopBySid(sid) {
    sid = String(sid || ''); if (!sid) return null;
    var arr = ownerShops();
    for (var i = 0; i < arr.length; i++) if (shopKey(arr[i]) === sid) return arr[i];
    try { var W = W389S(); if (W) { if (W.shop && shopKey(W.shop) === sid) return W.shop; if (W.form && shopKey(W.form) === sid) return W.form; } } catch (e0) { }
    return null;
  }
  function mgmtAll() { var o = lsJson(LS_MGMT, {}); return (o && typeof o === 'object') ? o : {}; }
  function mgmtOf(sid) { var a = mgmtAll(); var m = a[String(sid || '')]; return (m && typeof m === 'object') ? m : {}; }

  /* ---------- 이름 ---------- */
  function labelOf(sid) {
    sid = String(sid || ''); if (!sid) return '';
    var labels = lsJson(LS_LABELS, {});
    if (labels[sid]) return String(labels[sid]);
    var sh = shopBySid(sid); var cur = sh ? String(sh.name || '').trim() : '';
    var base = lsJson(LS_BASE, {});
    if (cur) {
      if (!base[sid]) { base[sid] = cur; lsSet(LS_BASE, base); }
      else if (cur !== base[sid]) { labels[sid] = cur; lsSet(LS_LABELS, labels); return cur; }
    }
    var idx = shopIndex(sid) || 1;
    return idx + '호점';
  }
  function setLabel(sid, nm) {
    sid = String(sid || ''); if (!sid) return;
    var labels = lsJson(LS_LABELS, {}); labels[sid] = String(nm || ''); lsSet(LS_LABELS, labels);
    var base = lsJson(LS_BASE, {}); var sh = shopBySid(sid);
    if (sh && !base[sid]) { base[sid] = String(sh.name || ''); lsSet(LS_BASE, base); }
  }

  /* ---------- 색 ---------- */
  function hexToRgb(hex) {
    var h = String(hex || '').replace('#', ''); if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    var n = parseInt(h, 16); if (isNaN(n)) return { r: 37, g: 99, b: 235 };
    return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
  }
  function inkOf(hex) {
    var c = hexToRgb(hex); var yiq = (c.r * 299 + c.g * 587 + c.b * 114) / 1000;
    return yiq >= 150 ? '#111827' : '#FFFFFF';
  }
  function rgba(hex, a) { var c = hexToRgb(hex); return 'rgba(' + c.r + ',' + c.g + ',' + c.b + ',' + a + ')'; }
  function isHex(v) { return /^#[0-9a-fA-F]{6}$/.test(String(v || '')); }
  function colorOf(sid) {
    sid = String(sid || ''); if (!sid) return '#2563EB';
    var m = mgmtOf(sid); var c = m.color;
    if (isHex(c)) return String(c).toUpperCase();
    var idx = (c && BRANCH_HEX[String(c)]) ? Number(c) : (shopIndex(sid) || 1);
    var k = String((((idx - 1) % 4) + 4) % 4 + 1);
    return BRANCH_HEX[k] || '#2563EB';
  }
  function branchIdxOf(sid) {
    var m = mgmtOf(sid); var c = m.color;
    if (isHex(c)) {
      var hx = String(c).toUpperCase();
      for (var k in BRANCH_HEX) if (Object.prototype.hasOwnProperty.call(BRANCH_HEX, k) && String(BRANCH_HEX[k]).toUpperCase() === hx) return Number(k);
      return 1;
    }
    if (c && BRANCH_HEX[String(c)]) return Number(c);
    return ((shopIndex(sid) || 1) - 1) % 4 + 1;
  }
  function themeShopId() {
    /* v438 P0: 모든 모듈이 같은 shopId 를 본다 — 오너 모달이면 편집 중인 가게, 아니면 예약 현황에서 선택된 shopFilter → shopId */
    try { if (typeof window.jb438CurrentShopId === 'function') { var cid = String(window.jb438CurrentShopId() || ''); if (cid) return cid; } } catch (eH) { }
    try {
      var om = el('v381OwnerModal');
      if (om && !om.hidden) {
        var O = OState();
        if (O) {
          if (O.form && shopKey(O.form)) return shopKey(O.form);
          if (O.shop && shopKey(O.shop)) return shopKey(O.shop);
        }
      }
    } catch (e0) { }
    try { var W = W389S(); if (W) { if (W.shopFilter) return String(W.shopFilter); if (W.shopId) return String(W.shopId); } } catch (e1) { }
    return '';
  }
  function selectedChipShopId() {
    try { if (typeof window.jb438CurrentShopId === 'function') { var cid = String(window.jb438CurrentShopId() || ''); if (cid) return cid; } } catch (eH) { }
    try { var W = W389S(); if (W) { if (W.shopFilter) return String(W.shopFilter); if (W.shopId) return String(W.shopId); } } catch (e0) { }
    return themeShopId();
  }

  var lastNativeHex = '';
  function shadeHex(hex, f) {
    var c = hexToRgb(hex);
    function cl(v) { v = Math.round(v); return v < 0 ? 0 : (v > 255 ? 255 : v); }
    function h2(v) { var s = cl(v).toString(16).toUpperCase(); return s.length < 2 ? '0' + s : s; }
    return '#' + h2(c.r * f) + h2(c.g * f) + h2(c.b * f);
  }
  function applyTheme(force) {
    try {
      var sid = themeShopId();
      var hex = colorOf(sid); var ink = inkOf(hex); var idx = branchIdxOf(sid);
      var root = document.documentElement;
      if (!root) return;
      root.style.setProperty('--v427Theme', hex);
      root.style.setProperty('--v427Ink', ink);
      root.style.setProperty('--jbBranchHex', hex);
      root.style.setProperty('--v422theme', hex);
      /* v408 지점 테마 변수도 같은 색으로 덮어써 오너 모드·창들이 한 색으로 통일되게 */
      root.style.setProperty('--v408Main', hex);
      root.style.setProperty('--v408Ink', shadeHex(hex, 0.78));
      root.style.setProperty('--v408Border', rgba(hex, 0.5));
      root.style.setProperty('--v408Bg2', rgba(hex, 0.09));
      var isDark = false;
      try { isDark = (root.getAttribute('data-theme') === 'dark'); } catch (eD) { }
      if (isDark) { try { root.style.removeProperty('--v408Bg'); } catch (eDb) { } }
      else { root.style.setProperty('--v408Bg', '#FFFFFF'); }
      root.setAttribute('data-v427-theme', '1');
      if (root.getAttribute('data-v421-branch') !== String(idx)) { try { root.setAttribute('data-v421-branch', String(idx)); } catch (e0) { } }
      if (hex !== lastNativeHex || force) {
        lastNativeHex = hex;
        try {
          var A = window.AndroidBridge || window.AndroidNative;
          if (A && typeof A.setThemeColor === 'function') A.setThemeColor(hex);
        } catch (e1) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ① 스크롤 · 도크 여백 */
    s += '.v381Sheet{touch-action:pan-y !important;-webkit-overflow-scrolling:touch !important;overscroll-behavior:contain !important;overflow-x:hidden !important;min-width:0 !important}' +
         '#v381OwnerModal .v381Sheet{overflow-y:auto !important}' +
         'html.v402DockOn .v381Overlay .v381Sheet{max-height:calc(100dvh - var(--v402DockH, 0px) - 16px) !important}';
    /* ② 오른쪽 잘림 */
    s += '.v381Sheet > *{min-width:0 !important;max-width:100% !important;box-sizing:border-box !important}' +
         '#v381OwnerModal .v381OwnerCard,#v381OwnerModal .v392PublishBox,#v381OwnerModal .v381OwnerBar,#v381OwnerModal .v381Head,#v381OwnerModal .v393OwnerTabs{max-width:100% !important;min-width:0 !important;box-sizing:border-box !important}' +
         '#v393OwnerTabs{width:100% !important;max-width:100% !important;grid-template-columns:repeat(3,minmax(0,1fr)) !important;overflow:hidden !important}' +
         '#v393OwnerTabs .v381Tab{min-width:0 !important;max-width:100% !important;overflow:hidden !important;text-overflow:ellipsis !important;white-space:nowrap !important;padding-left:3px !important;padding-right:3px !important}' +
         '.v381ShopTop{min-width:0 !important;max-width:100% !important}' +
         '.v381ShopTop b{min-width:0 !important;overflow:hidden !important;text-overflow:ellipsis !important;white-space:nowrap !important}' +
         '#v381OwnerModal .v381Tier{flex:0 0 auto !important}' +
         '.v392PublishRow{min-width:0 !important;max-width:100% !important}' +
         '.v410AcBox{max-width:100% !important;min-width:0 !important}' +
         '.v410AcTxt{min-width:0 !important;max-width:100% !important}';
    /* ③ AI 온보딩 ↔ 여행 비서 겹침 */
    s += '#aiModal .procard > #aiMainBox[hidden],#aiMainBox[hidden]{display:none !important}' +
         '#aiModal .procard > #aiSettingsBox{max-width:100% !important;box-sizing:border-box !important}' +
         '#aiModal.v427AiSetOpen .procard{display:flex !important;flex-direction:column !important;align-items:stretch !important;background:#FFF8EC !important}' +
         'html[data-theme="dark"] #aiModal.v427AiSetOpen .procard{background:#0B1220 !important}' +
         '#aiModal.v427AiSetOpen .procard > #aiSettingsBox{display:block !important;width:100% !important;max-width:560px !important;margin:0 auto !important;box-sizing:border-box !important;position:static !important;z-index:2 !important}' +
         '@media (min-width:900px){#aiModal.v427AiSetOpen .procard > #aiSettingsBox{max-width:760px !important}}';
    /* ④ 3분할 BeeChat 오너 모드 토글 */
    s += 'html.v403Split #v385MeStatus{display:none !important}' +
         '#v427OwnerToggle{display:none}' +
         'html.v403Split #v427OwnerToggle{display:inline-flex !important;align-items:center;justify-content:center;gap:3px;flex:0 1 auto;min-width:0;max-width:48%;min-height:28px;padding:0 9px;border-radius:999px;border:1.5px solid rgba(255,255,255,.72);background:rgba(255,255,255,.2);color:var(--v427Ink,#fff);font-family:inherit;font-size:11px;font-weight:900;line-height:1.1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer;margin:0 2px 0 0;-webkit-tap-highlight-color:transparent}' +
         'html.v403Split #v427OwnerToggle.on{background:#FFD43B !important;color:#1F1300 !important;border-color:#FFD43B !important}' +
         'html.v403Split #v427OwnerToggle:active{transform:scale(.96)}';
    /* ⑨ 테마 통일 — 헤더·도크·구분선 */
    s += 'html[data-v427-theme] #v389Win .v389Tbar,html[data-v427-theme] #ch3App .ch3-header,html[data-v427-theme] #v417Pos .v417PosHead{background:var(--v427Theme,#2563EB) !important;border-bottom-color:rgba(0,0,0,.18) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         'html[data-v427-theme] #v423ShopMgmtBtn,html[data-v427-theme] #v411BriefBtn{border-color:var(--v427Theme,#2563EB) !important;background:#FFFFFF !important;color:var(--v427Theme,#2563EB) !important}' +
         'html.v403Split #v402Dock{background:var(--v427Theme,#2563EB) !important;border-top-color:rgba(255,255,255,.35) !important}' +
         'html.v403Split #v389Win.v417InSlot,html.v403Split #ch3App.v417InSlot,html.v403Split #v417Pos.v417InSlot,html.v403Split #v381OwnerModal.v417InSlot,html.v403Split #v400HwWin.v417InSlot{box-shadow:none !important;border-top:0 !important}' +
         'html.v403Split #v389Win.v417InSlot.v417Br,html.v403Split #ch3App.v417InSlot.v417Br,html.v403Split #v417Pos.v417InSlot.v417Br,html.v403Split #v381OwnerModal.v417InSlot.v417Br,html.v403Split #v400HwWin.v417InSlot.v417Br{border-right:2px solid var(--jbBranchHex,#2563EB) !important}' +
         'html.v403Split #ch3App,html.v403Split #v417Pos,html.v403Split #v389Win{border-left:0 !important;box-shadow:none !important}' +
         'html.v403Split:not(.v404Split2) #ch3App{border-right:2px solid var(--jbBranchHex,#2563EB) !important}' +
         'html.v403Split #v389Win:not(.v417InSlot){border-right:2px solid var(--jbBranchHex,#2563EB) !important}' +
         'html.v403Split.v404Split2 #v389Win{border-right:2px solid var(--jbBranchHex,#2563EB) !important}' +
         'html.v403Split.v404Split2 #v400HwWin{border-left:0 !important}' +
         'html.v403Split.v404Stack #v389Win,html.v403Split.v404Stack #v400HwWin,html.v403Split.v404Stack #ch3App,html.v403Split.v404Stack #v417Pos{border-right:0 !important}' +
         'html.v403Split.v404Stack #v389Win,html.v403Split.v404Stack #v400HwWin{border-bottom:2px solid var(--jbBranchHex,#2563EB) !important}' +
         'html.v403Split.v404Stack #ch3App,html.v403Split.v404Stack #v417Pos{box-shadow:none !important}';
    /* ⑦ 숨김 문구 */
    s += '#v381OwnerModal .v392PublishNote,#v381OwnerModal .v381Sub,#v381OwnerModal .v381SecTtl > span,#v381OwnerModal .v388MediaNote,#v381OwnerModal .v381BkNote,#v381OwnerModal #v410AutoConfirmDesc,#v381OwnerModal .v385LocNote,#v381OwnerModal .v394RuleHint,#v381OwnerModal .v420CatSt,#v381OwnerModal .v396Disclaimer,#v381OwnerModal .v397DiscPrev,#v381OwnerModal .v398AllDayTxt small,#v381OwnerModal .v394BreakHead span,#v381OwnerModal .v420TierNote,#v381OwnerModal .v405HpNote,#v381OwnerModal .v410AcTxt small{display:none !important}' +
         '#v411BriefCard .v411Sub,#v411BriefCard .v411BriefNote{display:none !important}' +
         '#v417Pos .v419MngHint{display:none !important}' +
         '#v389Win .v389Sub,#v389Win .v389Desc,#v389Win .v389Hint{display:none !important}' +
         '#v389Win #v406V389ShopHead{display:none !important}' +
         '#v381OwnerModal .v397DiscPrev{display:none !important}';
    /* ⑨ 오너 모드 — 화이트 + 지점 테마 */
    s += 'html[data-v427-theme] #v381OwnerModal .v381Sheet,#v381OwnerModal .v381Sheet{background:#FFFFFF !important}' +
         'html[data-theme="dark"][data-v427-theme] #v381OwnerModal .v381Sheet,html[data-theme="dark"] #v381OwnerModal .v381Sheet{background:#1D212A !important}' +
         'html[data-v427-theme] #v381OwnerModal .v381Head.v393OwnerHead,#v381OwnerModal .v381Head.v393OwnerHead{background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;border-radius:14px !important;padding:9px 10px !important;border-bottom:0 !important;box-sizing:border-box !important}' +
         'html[data-v427-theme] #v381OwnerModal .v381Head.v393OwnerHead *,#v381OwnerModal .v381Head.v393OwnerHead *{color:var(--v427Ink,#FFFFFF) !important}' +
         'html[data-v427-theme] #v381OwnerModal .v381Head.v393OwnerHead .v397RoleBtn.on{background:rgba(255,255,255,.92) !important;color:var(--v427Theme,#2563EB) !important}' +
         'html[data-v427-theme] #v381OwnerModal .v393OwnerTabs .v381Tab.on,html[data-v427-theme] #v381OwnerModal .v381Tab.on,html[data-v427-theme] #v381OwnerModal .v381Tabs .v381Tab.on{background:var(--v427Theme,#2563EB) !important;border-color:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         'html[data-v427-theme] #v381OwnerModal .v381SecChip.on{background:var(--v427Theme,#2563EB) !important;border-color:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         'html[data-v427-theme] #v381OwnerModal .v388CoverBtn{background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;border-color:var(--v427Theme,#2563EB) !important}' +
         'html[data-v427-theme] #v381OwnerModal .v381OwnerCard{border-color:var(--v427Theme,#2563EB) !important}' +
         'html[data-v427-theme] #v381OwnerModal .v381BtnPri{background:var(--v427Theme,#2563EB) !important;border-color:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}';
    /* ⑧ 칩 */
    s += '#v389ShopChips [data-v389="shopchip"]{-webkit-user-select:none !important;user-select:none !important;-webkit-touch-callout:none !important;-webkit-tap-highlight-color:transparent}' +
         '#v389ShopChips [data-v389="shopchip"][data-id] em.v396ShopChipBadge{z-index:2}';
    /* ⑩ 배터리·권한 안내 최상단 */
    s += '#v291BattNotice,#v372PermSheet,#v372NotifBar,#v372NotifBar * {font-family:inherit}' +
         '#v291BattNotice{z-index:2147483000 !important}' +
         '#v372PermSheet{z-index:2147483000 !important}' +
         '#v372NotifBar{z-index:2147483000 !important}';
    /* ⑪ Gowun Dodum 글씨체 (크기 무수정) */
    s += 'html[data-font-family="gowun"] body,html[data-font-family="gowun"] body *{font-family:\'Gowun Dodum\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif !important}' +
         'html[data-font-family="gowun"] #v381OwnerModal,html[data-font-family="gowun"] #v381OwnerModal *,html[data-font-family="gowun"] #v427ShopMgrModal,html[data-font-family="gowun"] #v427ShopMgrModal *,html[data-font-family="gowun"] #ch3App,html[data-font-family="gowun"] #ch3App *,html[data-font-family="gowun"] #v389Win,html[data-font-family="gowun"] #v389Win *,html[data-font-family="gowun"] #v417Pos,html[data-font-family="gowun"] #v417Pos *,html[data-font-family="gowun"] #v400HwWin,html[data-font-family="gowun"] #v400HwWin *,html[data-font-family="gowun"] #v411BriefCard,html[data-font-family="gowun"] #v411BriefCard *{font-family:\'Gowun Dodum\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif !important}';
    /* 도움말 (?) 버튼 · 팝업 · 가게 관리 · 브리핑 탭 · 칩 메뉴 */
    s += '.v427HelpBtn{display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;width:18px;height:18px;min-width:18px;min-height:18px;padding:0;margin:0 0 0 4px;border-radius:50%;border:1.5px solid rgba(128,128,128,.55);background:transparent;color:inherit;font-family:inherit;font-size:10px;font-weight:900;line-height:1;vertical-align:middle;cursor:pointer;opacity:.85;-webkit-tap-highlight-color:transparent}' +
         '.v427HelpBtn:active{transform:scale(.94)}' +
         '.v427Ov{position:fixed;inset:0;z-index:100169;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:rgba(8,10,14,.58);font-family:inherit}' +
         '.v427Ov[hidden]{display:none !important}' +
         '.v427OvCard{width:100%;max-width:400px;max-height:86dvh;overflow-y:auto;background:#FFFFFF;color:#111318;border-radius:20px;padding:14px 14px 12px;box-shadow:0 18px 60px rgba(0,0,0,.45);box-sizing:border-box}' +
         'html[data-theme="dark"] .v427OvCard{background:#1D212A;color:#F2F4F8}' +
         '.v427OvCard *{box-sizing:border-box}' +
         '.v427OvHead{display:flex;align-items:center;gap:8px;margin:0 0 10px}' +
         '.v427OvHead b{flex:1;min-width:0;font-size:15px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         '.v427OvX{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
         '.v427HelpText{margin:0 0 12px;font-size:13px;font-weight:700;line-height:1.55;color:#334155;word-break:keep-all}' +
         'html[data-theme="dark"] .v427HelpText{color:#CBD5E1}' +
         '.v427OvList{display:flex;flex-direction:column;gap:6px}' +
         '.v427OvItem{display:flex;align-items:center;gap:8px;width:100%;min-height:46px;padding:8px 12px;border-radius:13px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;text-align:left;cursor:pointer}' +
         '.v427OvItem small{margin-left:auto;font-size:11px;font-weight:700;color:#64748B;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:46%}' +
         'html[data-theme="dark"] .v427OvItem small{color:#AAB3C2}' +
         '.v427OvItem:active{transform:scale(.99)}' +
         '.v427Input{width:100%;min-height:44px;border-radius:12px;border:1.5px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;padding:0 11px;outline:none;margin:0 0 10px}' +
         '.v427OvBtns{display:flex;gap:8px}' +
         '.v427Ghost,.v427Primary{flex:1 1 0;min-height:44px;border-radius:12px;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         '.v427Ghost{border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit}' +
         '.v427Primary{border:1.5px solid var(--v427Theme,#2563EB);background:var(--v427Theme,#2563EB);color:var(--v427Ink,#FFFFFF)}' +
         '.v427ColorLab{display:flex;align-items:center;gap:10px;margin:2px 0 12px;font-size:13px;font-weight:900}' +
         '.v427ColorLab input[type="color"]{flex:none;width:64px;height:44px;padding:2px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;cursor:pointer}' +
         /* 가게 관리 전용 창 */
         '#v427ShopMgrModal{z-index:100130 !important;align-items:center !important;padding:14px;box-sizing:border-box}' +
         '#v427ShopMgrModal .v427MgSheet{border-radius:20px !important;padding:12px 14px calc(14px + env(safe-area-inset-bottom,0px)) !important;max-width:460px !important;width:100% !important;margin:auto !important}' +
         '.v427MgHead{display:flex;align-items:center;gap:8px;margin:0 0 10px}' +
         '.v427MgHead b{flex:none;font-size:16px;font-weight:900}' +
         '.v427MgShop{flex:1;min-width:0;font-size:11.5px;font-weight:900;color:var(--v427Theme,#2563EB);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         '.v427MgCard{border:1.5px solid rgba(128,128,128,.28);border-radius:14px;padding:11px 12px;margin:0 0 8px;display:flex;flex-direction:column;gap:8px;background:rgba(128,128,128,.04)}' +
         'html[data-theme="dark"] .v427MgCard{background:rgba(255,255,255,.04)}' +
         '.v427MgRow{display:flex;align-items:center;gap:8px}' +
         '.v427MgTx{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}' +
         '.v427MgTx b{font-size:13.5px;font-weight:900}' +
         '.v427MgTx small{font-size:11px;font-weight:800;color:#64748B}' +
         'html[data-theme="dark"] .v427MgTx small{color:#AAB3C2}' +
         '.v427Sw{flex:none;position:relative;width:48px;height:28px;border-radius:999px;border:1.5px solid rgba(128,128,128,.4);background:rgba(128,128,128,.28);cursor:pointer;padding:0;transition:background .15s}' +
         '.v427Sw i{position:absolute;top:2px;left:2px;width:21px;height:21px;border-radius:50%;background:#FFFFFF;box-shadow:0 1px 3px rgba(0,0,0,.3);transition:left .15s}' +
         '.v427Sw[aria-checked="true"]{background:var(--v427Theme,#2563EB);border-color:var(--v427Theme,#2563EB)}' +
         '.v427Sw[aria-checked="true"] i{left:22px}' +
         '.v427MgTimes{display:flex;align-items:center;gap:8px}' +
         '.v427MgTimes input[type="time"]{flex:1 1 0;min-width:0;min-height:40px;border-radius:11px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;padding:0 8px}' +
         '.v427MgVol{display:flex;align-items:center;gap:10px}' +
         '.v427MgVol input[type="range"]{flex:1;min-width:0;accent-color:var(--v427Theme,#2563EB)}' +
         '.v427MgVol b{flex:none;min-width:42px;text-align:right;font-size:13px;font-weight:900}' +
         '.v427MgBtn{min-height:40px;border-radius:11px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v427MgBtn:disabled{opacity:.55;cursor:default}' +
         '.v427MgTicketPrices{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;font-size:12px;font-weight:800}' +
         '.v427MgTicketPrices span{color:#64748B}' +
         'html[data-theme="dark"] .v427MgTicketPrices span{color:#AAB3C2}' +
         '.v427MgTicketPrices b{text-align:right}' +
         '.v427MgPromo{font-size:11px;font-weight:900;color:var(--v427Theme,#2563EB)}' +
         /* 하루 브리핑 탭 */
         '#v427BriefTabs{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 10px}' +
         '#v427BriefTabs .v427BTab{min-height:34px;padding:0 12px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}' +
         '#v427BriefTabs .v427BTab.on{border-color:var(--v427Theme,#2563EB) !important;background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         '#v411BriefOk{border-color:transparent !important}' +
         '#v411BriefStatHelp{display:inline-flex;vertical-align:middle}';
    /* HoneyWay 가게 카드 — 사진 3 : 글씨 1 · ~부터 중복 제거 · 태블릿 가로 3~4열 */
    s += '.v386CardPrice small{display:none !important}' +
         '.v388Card,.v386Card{display:grid !important;grid-template-rows:3fr 1fr !important;aspect-ratio:1/1 !important;overflow:hidden !important}' +
         '.v388Card .v386CardImg,.v386Card .v386CardImg{aspect-ratio:auto !important;height:100% !important;width:100% !important;min-height:0 !important;overflow:hidden !important}' +
         '.v388Card .v386CardImg img,.v386Card .v386CardImg img{width:100% !important;height:100% !important;object-fit:cover !important}' +
         '.v388Card .v386CardBody,.v386Card .v386CardBody{display:grid !important;grid-template-columns:1fr auto !important;align-items:center !important;align-content:center !important;gap:0 4px !important;padding:3px 8px 4px !important;min-height:0 !important;overflow:hidden !important}' +
         '.v388Card .v386CardName,.v386Card .v386CardName{grid-column:1 / -1 !important;display:block !important;-webkit-line-clamp:1 !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important;min-height:0 !important;line-height:1.25 !important}' +
         '.v388Card .v393CardCat,.v386Card .v393CardCat{grid-column:1 / -1 !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important}' +
         '.v388Card .v386CardRate,.v386Card .v386CardRate{grid-column:1 !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important;line-height:1.2 !important}' +
         '.v388Card .v386CardPrice,.v386Card .v386CardPrice{grid-column:2 !important;justify-self:end !important;margin:0 !important;line-height:1.2 !important;white-space:nowrap !important}' +
         '.v388Masonry.v427Wide{display:block !important;column-count:4 !important;column-width:300px !important;column-gap:10px !important}' +
         '.v388Masonry.v427Wide .v388Col{display:contents !important}' +
         '.v388Masonry.v427Wide .v388Card,.v388Masonry.v427Wide .v388Ad{display:inline-flex !important;width:100% !important;margin:0 0 10px !important;break-inside:avoid !important;-webkit-column-break-inside:avoid !important;page-break-inside:avoid !important}' +
         '.v388Masonry.v427Wide .v388Card{display:grid !important;max-height:253px !important}' +
         '.v388Masonry.v427Wide .v388Card .v386CardImg{max-height:190px !important}' +
         '.v386Grid.v427Wide{grid-template-columns:repeat(auto-fill,minmax(230px,1fr)) !important;gap:12px 10px !important}' +
         '.v386Grid.v427Wide .v386Card{max-height:253px !important}' +
         '.v386Grid.v427Wide .v386Card .v386CardImg{max-height:190px !important}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v427Css')) return;
      var st = document.createElement('style'); st.id = 'v427Css'; st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     칩 장식 (이름 · 색)
     ===================================================================== */
  function setChipLabel(chip, label) {
    try {
      var nodes = Array.prototype.slice.call(chip.childNodes);
      for (var i = 0; i < nodes.length; i++) if (nodes[i].nodeType === 3) chip.removeChild(nodes[i]);
      var tn = document.createTextNode(label);
      if (chip.firstChild) chip.insertBefore(tn, chip.firstChild); else chip.appendChild(tn);
      if (chip.getAttribute('data-v427-label') !== label) chip.setAttribute('data-v427-label', label);
      chip.setAttribute('title', label);
      chip.setAttribute('aria-label', label);
    } catch (e) { }
  }
  function decorateChips() {
    try {
      var chips = qsa('#v389ShopChips [data-v389="shopchip"]');
      for (var i = 0; i < chips.length; i++) {
        var chip = chips[i]; var sid = String(chip.getAttribute('data-id') || '');
        if (!sid) continue;
        var lab = labelOf(sid);
        if (chip.getAttribute('data-v427-label') !== lab || String(chip.textContent || '').indexOf(lab) !== 0) setChipLabel(chip, lab);
        var hex = colorOf(sid); var ink = inkOf(hex);
        var on = (chip.classList && chip.classList.contains('on')) || chip.getAttribute('aria-selected') === 'true';
        if (on) {
          chip.style.setProperty('background', hex, 'important');
          chip.style.setProperty('color', ink, 'important');
          chip.style.setProperty('border-color', hex, 'important');
        } else {
          chip.style.setProperty('background', rgba(hex, 0.12), 'important');
          chip.style.setProperty('border-color', hex, 'important');
          chip.style.removeProperty('color');
        }
      }
    } catch (e) { }
  }

  /* =====================================================================
     ④ 3분할 BeeChat 오너 모드 토글
     ===================================================================== */
  function updateOwnerToggle() {
    try {
      var b = el('v427OwnerToggle'); if (!b) return;
      var m = window.jb410OwnerMode;
      var on = !!(m && typeof m.isOn === 'function' && m.isOn());
      var lab = tr('ownerMode') + ' ' + (on ? tr('on') : tr('off'));
      if (b.textContent !== lab) b.textContent = lab;
      if (b.classList) { if (on) b.classList.add('on'); else b.classList.remove('on'); }
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.setAttribute('aria-label', lab);
    } catch (e) { }
  }
  function ensureChatOwnerToggle() {
    try {
      var head = qs('#ch3App .ch3-header'); if (!head) return;
      var b = el('v427OwnerToggle');
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.id = 'v427OwnerToggle'; b.className = 'v427OwnerToggle';
        b.setAttribute('data-v427-owner-toggle', '1');
        b.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          try {
            var m = window.jb410OwnerMode; if (!m) return;
            if (typeof m.isOwnerAccount === 'function' && !m.isOwnerAccount()) { toast(tr('ownerNeed')); return; }
            if (typeof m.setOn === 'function') m.setOn(!m.isOn()); else if (typeof m.toggle === 'function') m.toggle();
          } catch (e1) { }
          setTimeout(updateOwnerToggle, 30);
          setTimeout(updateOwnerToggle, 400);
        }, false);
      }
      var me = el('v385MeBtn');
      if (me && me.parentNode === head) {
        if (b.parentNode !== head || b.previousSibling !== me) head.insertBefore(b, me.nextSibling);
      } else if (b.parentNode !== head) {
        head.insertBefore(b, head.firstChild);
      }
      updateOwnerToggle();
    } catch (e) { }
  }

  /* =====================================================================
     ③ AI 설정 열림 시 여행 비서 격자 겹침 차단
     ===================================================================== */
  function guardAiOverlap() {
    try {
      var modal = el('aiModal'); if (!modal) return;
      var box = el('aiSettingsBox'); var main = el('aiMainBox'); var card = qs('#aiModal .procard');
      var openInModal = false;
      try { openInModal = !!(box && card && card.contains(box) && box.parentNode === card && !box.hidden); } catch (e0) { }
      if (openInModal) {
        if (main && !main.hidden) main.hidden = true;
        if (main) main.style.setProperty('display', 'none', 'important');
        if (!modal.classList.contains('v427AiSetOpen')) modal.classList.add('v427AiSetOpen');
      } else {
        if (main) main.style.removeProperty('display');
        if (modal.classList.contains('v427AiSetOpen')) modal.classList.remove('v427AiSetOpen');
      }
    } catch (e) { }
  }

  /* =====================================================================
     ⑦ (?) 도움말 버튼 · 팝업
     ===================================================================== */
  function helpBtnHtml(key) { return '<button type="button" class="v427HelpBtn" data-v427-help="' + esc(key) + '" aria-label="' + esc(tr('ok')) + '">?</button>'; }
  function ensureHelpBtn(parent, key, before) {
    try {
      if (!parent) return null;
      var b = parent.querySelector ? parent.querySelector('[data-v427-help="' + key + '"]') : null;
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.className = 'v427HelpBtn';
        b.setAttribute('data-v427-help', key); b.textContent = '?'; b.setAttribute('aria-label', '?');
        if (before && before.parentNode === parent) parent.insertBefore(b, before); else parent.appendChild(b);
      }
      return b;
    } catch (e) { return null; }
  }
  function ensureOwnerHelp() {
    try {
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      var sh = om.querySelector('.v381Sheet'); if (!sh) return;
      /* 가게 공개 상태 */
      var pubRow = sh.querySelector('.v392PublishRow');
      if (pubRow) ensureHelpBtn(pubRow, 'publish');
      /* 즉시 자동 확정 */
      var acName = el('v410AutoConfirmName');
      if (acName && acName.parentNode) ensureHelpBtn(acName.parentNode, 'autoConfirm', acName.nextSibling);
      /* 사진 */
      var grid = el('v381PhotoGrid');
      if (grid && grid.parentNode) {
        var ttl = grid.previousElementSibling;
        if (ttl && ttl.classList && ttl.classList.contains('v381SecTtl')) ensureHelpBtn(ttl, 'photos');
      }
      /* 가게 소개글 */
      var ed = el('v381BlkEditor');
      if (ed && ed.parentNode) {
        var ttl2 = ed.previousElementSibling;
        if (ttl2 && ttl2.classList && ttl2.classList.contains('v381SecTtl')) ensureHelpBtn(ttl2, 'intro');
      }
      /* 위치 */
      var reg = el('v381OBRegion');
      if (reg && reg.closest) {
        var row2 = reg.closest('.v381Row2');
        var ttl3 = row2 ? row2.previousElementSibling : null;
        if (ttl3 && ttl3.classList && ttl3.classList.contains('v381SecTtl')) ensureHelpBtn(ttl3, 'location');
      }
    } catch (e) { }
  }
  function ensureHelpDom() {
    try {
      if (el('v427HelpOv')) return;
      var d = document.createElement('div'); d.id = 'v427HelpOv'; d.className = 'v427Ov'; d.hidden = true;
      d.innerHTML = '<div class="v427OvCard" role="dialog" aria-modal="true" aria-labelledby="v427HelpTitle">' +
        '<div class="v427OvHead"><b id="v427HelpTitle"></b><button type="button" class="v427OvX" data-v427-close="help" aria-label="' + esc(tr('close')) + '">✕</button></div>' +
        '<p class="v427HelpText" id="v427HelpText"></p>' +
        '<div class="v427OvBtns"><button type="button" class="v427Primary" id="v427HelpOk" data-v427-close="help"></button></div></div>';
      (document.body || document.documentElement).appendChild(d);
    } catch (e) { }
  }
  function openHelp(key) {
    ensureHelpDom();
    var H = HELP[key]; if (!H) return false;
    var ti = el('v427HelpTitle'); if (ti) ti.textContent = L(H.t);
    var tx = el('v427HelpText'); if (tx) tx.textContent = L(H.d);
    var ok = el('v427HelpOk'); if (ok) ok.textContent = tr('ok');
    var ov = el('v427HelpOv'); if (ov) ov.hidden = false;
    return true;
  }

  /* =====================================================================
     ⑤ [가게 관리] 전용 창 (4종)
     ===================================================================== */
  function settingsOf(sid) {
    var all = lsJson(LS_SET, {}); var cur = all[String(sid || '')];
    var out = {}; for (var k in DEF_SET) if (hasOwn(DEF_SET, k)) out[k] = DEF_SET[k];
    if (cur && typeof cur === 'object') { for (var k2 in DEF_SET) if (hasOwn(DEF_SET, k2) && cur[k2] !== undefined) out[k2] = cur[k2]; }
    return out;
  }
  function saveSetting(sid, patch) {
    var all = lsJson(LS_SET, {}); var cur = settingsOf(sid);
    for (var k in patch) if (hasOwn(patch, k)) cur[k] = patch[k];
    all[String(sid || '')] = cur; lsSet(LS_SET, all);
    return cur;
  }
  function quietNow(sid) {
    try {
      var st = settingsOf(sid); if (!st.dnd) return false;
      var now = new Date(); var hm = now.getHours() * 60 + now.getMinutes();
      function toMin(v) { var p = String(v || '0:0').split(':'); return (Number(p[0]) || 0) * 60 + (Number(p[1]) || 0); }
      var a = toMin(st.dndStart), b = toMin(st.dndEnd);
      if (a === b) return false;
      if (a < b) return hm >= a && hm < b;
      return hm >= a || hm < b;
    } catch (e) { return false; }
  }
  function ensureShopMgrDom() {
    try {
      if (el('v427ShopMgrModal')) return;
      var d = document.createElement('div'); d.id = 'v427ShopMgrModal'; d.className = 'v381Overlay v427MgOv'; d.hidden = true;
      d.innerHTML = '<div class="v381Sheet v427MgSheet" role="dialog" aria-modal="true" aria-labelledby="v427MgTitle">' +
        '<div class="v427MgHead"><b id="v427MgTitle"></b><span class="v427MgShop" id="v427MgShop"></span><button type="button" class="v427OvX" id="v427MgClose" aria-label="' + esc(tr('close')) + '">✕</button></div>' +
        '<div class="v427MgCard" data-v427-mg="lights"><div class="v427MgRow"><div class="v427MgTx"><b id="v427MgLightsT"></b><small id="v427MgLightsSt"></small></div><button type="button" class="v427Sw" id="v427MgLightsSw" role="switch" aria-checked="true"><i></i></button></div></div>' +
        '<div class="v427MgCard" data-v427-mg="dnd"><div class="v427MgRow"><div class="v427MgTx"><b id="v427MgDndT"></b><small id="v427MgDndSt"></small></div><button type="button" class="v427Sw" id="v427MgDndSw" role="switch" aria-checked="false"><i></i></button></div>' +
        '<div class="v427MgTimes"><input type="time" id="v427MgDndStart" aria-label="start"><span>~</span><input type="time" id="v427MgDndEnd" aria-label="end"></div></div>' +
        '<div class="v427MgCard" data-v427-mg="volume"><div class="v427MgRow"><b id="v427MgVolT"></b><b id="v427MgVolVal" style="margin-left:auto">70%</b></div>' +
        '<div class="v427MgVol"><input type="range" id="v427MgVol" min="0" max="100" step="1" value="70" aria-label="volume"></div>' +
        '<button type="button" class="v427MgBtn" id="v427MgVolTest"></button></div>' +
        '<div class="v427MgCard" data-v427-mg="ticket"><div class="v427MgTx"><b id="v427MgTicketT"></b><small id="v427MgTicketSt"></small></div>' +
        '<div class="v427MgTicketPrices"><span id="v427MgThL"></span><b>15 THB / 150 THB</b><span id="v427MgVnL"></span><b>10,000 VND / 100,000 VND</b></div>' +
        '<div class="v427MgPromo" id="v427MgPromoL"></div>' +
        '<button type="button" class="v427MgBtn" id="v427MgBuy" disabled></button></div></div>';
      (document.body || document.documentElement).appendChild(d);
      var closeFn = function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeShopMgr(); };
      d.addEventListener('click', function (ev) {
        var tg = ev && ev.target; if (!tg) return;
        if (tg === d) { closeShopMgr(); return; }
        if (tg.closest && tg.closest('#v427MgClose')) { closeShopMgr(); return; }
        if (tg.closest && tg.closest('#v427MgLightsSw')) {
          var s = settingsOf(S.mgSid); var nv = saveSetting(S.mgSid, { lights: !s.lights });
          paintShopMgr(); return;
        }
        if (tg.closest && tg.closest('#v427MgDndSw')) {
          var s2 = settingsOf(S.mgSid); saveSetting(S.mgSid, { dnd: !s2.dnd }); paintShopMgr(); return;
        }
        if (tg.closest && tg.closest('#v427MgVolTest')) { testBeep(Number(settingsOf(S.mgSid).volume) || 0); return; }
      }, false);
      d.addEventListener('input', function (ev) {
        var tg = ev && ev.target; if (!tg) return;
        if (tg.id === 'v427MgVol') {
          var v = Math.max(0, Math.min(100, Number(tg.value) || 0));
          saveSetting(S.mgSid, { volume: v });
          var vv = el('v427MgVolVal'); if (vv) vv.textContent = v + '%';
        }
      }, false);
      d.addEventListener('change', function (ev) {
        var tg = ev && ev.target; if (!tg) return;
        if (tg.id === 'v427MgDndStart') saveSetting(S.mgSid, { dndStart: String(tg.value || '22:00') });
        else if (tg.id === 'v427MgDndEnd') saveSetting(S.mgSid, { dndEnd: String(tg.value || '09:00') });
      }, false);
    } catch (e) { }
  }
  function testBeep(vol) {
    try {
      window.__v427VolTest = { at: Date.now(), vol: vol };
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
      if (!window.__v427AC) window.__v427AC = new AC();
      var ctx = window.__v427AC; if (ctx.state === 'suspended' && ctx.resume) { try { ctx.resume(); } catch (e0) { } }
      var o = ctx.createOscillator(); var g = ctx.createGain();
      o.type = 'sine'; o.frequency.value = 660; g.gain.value = Math.max(0, Math.min(1, vol / 100)) * 0.25;
      o.connect(g); g.connect(ctx.destination); o.start(); o.stop(ctx.currentTime + 0.2);
      return true;
    } catch (e) { return false; }
  }
  function paintShopMgr() {
    try {
      var d = el('v427ShopMgrModal'); if (!d) return;
      var sid = S.mgSid; var st = settingsOf(sid);
      var t = el('v427MgTitle'); if (t) t.textContent = tr('shopMgr');
      var sh = el('v427MgShop'); if (sh) sh.textContent = sid ? labelOf(sid) : '';
      var lT = el('v427MgLightsT'); if (lT) lT.textContent = tr('lights');
      var lS = el('v427MgLightsSt'); if (lS) lS.textContent = (st.lights ? tr('onState') : tr('offState')) + ' · ' + tr('soon');
      var lSw = el('v427MgLightsSw'); if (lSw) lSw.setAttribute('aria-checked', st.lights ? 'true' : 'false');
      var dT = el('v427MgDndT'); if (dT) dT.textContent = tr('dnd');
      var dS = el('v427MgDndSt'); if (dS) dS.textContent = st.dnd ? tr('onState') : tr('offState');
      var dSw = el('v427MgDndSw'); if (dSw) dSw.setAttribute('aria-checked', st.dnd ? 'true' : 'false');
      var ds = el('v427MgDndStart'); if (ds && document.activeElement !== ds) ds.value = st.dndStart || '22:00';
      var de = el('v427MgDndEnd'); if (de && document.activeElement !== de) de.value = st.dndEnd || '09:00';
      var vT = el('v427MgVolT'); if (vT) vT.textContent = tr('volume');
      var vv = el('v427MgVolVal'); if (vv) vv.textContent = String(st.volume) + '%';
      var vr = el('v427MgVol'); if (vr) vr.value = String(st.volume);
      var vt = el('v427MgVolTest'); if (vt) vt.textContent = tr('testPlay');
      var tk = el('v427MgTicketT'); if (tk) tk.textContent = tr('ticket');
      var ts = el('v427MgTicketSt'); if (ts) ts.textContent = tr('paySoon');
      var tl = el('v427MgThL'); if (tl) tl.textContent = tr('thai');
      var vl = el('v427MgVnL'); if (vl) vl.textContent = tr('viet');
      var pl = el('v427MgPromoL'); if (pl) pl.textContent = tr('promo');
      var bb = el('v427MgBuy'); if (bb) bb.textContent = tr('buySoon');
    } catch (e) { }
  }
  function openShopMgr() {
    ensureShopMgrDom();
    S.mgSid = selectedChipShopId() || themeShopId() || '';
    paintShopMgr();
    var d = el('v427ShopMgrModal'); if (d) d.hidden = false;
    return true;
  }
  function closeShopMgr() { var d = el('v427ShopMgrModal'); if (d) d.hidden = true; }

  /* =====================================================================
     ⑥ 하루 브리핑 탭 + 지점별 집계 + 테마색 [확인]
     ===================================================================== */
  function todayYmd() { try { var j = J381(); if (j && j.util && typeof j.util.todayStr === 'function') return j.util.todayStr(); } catch (e0) { } var d = new Date(); function p(n) { return (n < 10 ? '0' : '') + n; } return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()); }
  function shopIdOfBooking(b) {
    try { var w = W389(); if (w && typeof w.shopIdOfBooking === 'function') { var v = w.shopIdOfBooking(b); if (v) return String(v); } } catch (e0) { }
    return String((b && (b.shopId || b.shop_id)) || '');
  }
  function computeBrief(dateStr, sid) {
    var out = { total: 0, approved: 0, pending: 0, cancelled: 0, noShow: 0, completed: 0, rejected: 0, revenue: 0, currencies: [], byCurrency: {}, quoteCount: 0 };
    var W = W389S(); var bookings = (W && W.bookings) || [];
    for (var i = 0; i < bookings.length; i++) {
      var b = bookings[i]; if (!b || String(b.date || '') !== String(dateStr || '')) continue;
      if (sid && shopIdOfBooking(b) !== String(sid)) continue;
      out.total++;
      var st = String(b.status || '');
      var isNoShow = (st === 'no_show' || b.noShow === true || b.noShow === 'true');
      if (isNoShow) out.noShow++;
      else if (st === 'approved') out.approved++;
      else if (st === 'requested' || st === 'counter_proposed' || st === 'cancel_requested') out.pending++;
      else if (st === 'completed') out.completed++;
      else if (st === 'cancelled' || st === 'expired') out.cancelled++;
      else if (st === 'rejected') out.rejected++;
      if (!isNoShow && (st === 'approved' || st === 'completed')) {
        if (b.quoteOnly === true || b.quoteOnly === 'true') { out.quoteCount++; continue; }
        var amt = Math.round(Number(b.totalPrice) || 0);
        if (amt > 0) { var cur = String(b.currency || 'THB').toUpperCase(); out.byCurrency[cur] = (out.byCurrency[cur] || 0) + amt; }
      }
    }
    var curs = []; for (var k in out.byCurrency) if (hasOwn(out.byCurrency, k)) curs.push(k);
    curs.sort(); out.currencies = curs;
    out.revenue = curs.length ? out.byCurrency[curs[0]] : 0;
    return out;
  }
  function comma(n) { try { return String(Math.round(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); } catch (e) { return String(n); } }
  function revenueText(br) {
    if (!br || !br.currencies || !br.currencies.length) return '0';
    var parts = []; for (var i = 0; i < br.currencies.length; i++) parts.push(comma(br.byCurrency[br.currencies[i]]) + ' ' + br.currencies[i]);
    return parts.join(' + ');
  }
  function briefTabsList() {
    var arr = ownerShops(); var out = [{ sid: '', label: tr('briefAll') }];
    for (var i = 0; i < arr.length; i++) {
      var sid = shopKey(arr[i]); if (!sid) continue;
      out.push({ sid: sid, label: labelOf(sid) });
    }
    return out;
  }
  function briefTabColor() {
    var sid = S.briefTab || '';
    var hex = sid ? colorOf(sid) : '#2563EB';
    return { hex: hex, ink: inkOf(hex) };
  }
  function briefBodyHtml(br) {
    var h = '<div class="v411BriefGrid" data-v427-brief="1">';
    h += '<div class="v411BriefStat" data-v411-br="total"><span>' + esc(tr('brTotal')) + '</span><b>' + esc(tr('brUnit', { n: br.total })) + '</b></div>';
    h += '<div class="v411BriefStat" data-v411-br="approved"><span>' + esc(tr('brApproved')) + '</span><b>' + esc(tr('brUnit', { n: br.approved })) + '</b></div>';
    h += '<div class="v411BriefStat" data-v411-br="pending"><span>' + esc(tr('brPending')) + '</span><b>' + esc(tr('brUnit', { n: br.pending })) + '</b></div>';
    h += '<div class="v411BriefStat" data-v411-br="cancelled"><span>' + esc(tr('brCancelled')) + '</span><b>' + esc(tr('brUnit', { n: br.cancelled })) + '</b></div>';
    h += '<div class="v411BriefStat" data-v411-br="noShow"><span>' + esc(tr('brNoShow')) + '</span><b>' + esc(tr('brUnit', { n: br.noShow })) + '</b></div>';
    h += '<div class="v411BriefStat" data-v411-br="completed"><span>' + esc(tr('brCompleted')) + '</span><b>' + esc(tr('brUnit', { n: br.completed })) + '</b></div>';
    h += '<div class="v411BriefStat rev" data-v411-br="revenue"><span>' + esc(tr('brRevenue')) + helpBtnHtml('revenue') + '</span><b>' + esc(revenueText(br)) + '</b></div>';
    h += '</div>';
    h += '<p class="v411BriefMisc" data-v411-br="misc"><b>' + esc(tr('brRejected') + ' ' + tr('brUnit', { n: br.rejected }) + (br.quoteCount ? ' · ' + tr('brQuote') + ' ' + tr('brUnit', { n: br.quoteCount }) : '')) + '</b></p>';
    if (!br.total) h += '<p class="v411BriefNote" style="margin-top:4px">' + esc(tr('brEmpty')) + '</p>';
    return h;
  }
  function ensureBrief() {
    try {
      var sh = el('v411BriefSheet');
      if (!sh || sh.hidden) { S.briefOpen = false; return; }
      if (!S.briefOpen) { S.briefOpen = true; S.briefTab = ''; S.briefSig = ''; }
      var card = el('v411BriefCard'); if (!card) return;
      var tabs = briefTabsList();
      var tabSig = ''; for (var i = 0; i < tabs.length; i++) tabSig += tabs[i].sid + '|' + tabs[i].label + ';';
      var bar = el('v427BriefTabs');
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v427BriefTabs'; bar.setAttribute('role', 'tablist');
        var sub = el('v411BriefSub');
        if (sub && sub.parentNode === card) card.insertBefore(bar, sub); else card.insertBefore(bar, card.firstChild);
      }
      if (bar.getAttribute('data-sig') !== tabSig || bar.children.length !== tabs.length) {
        var bh = '';
        for (var j = 0; j < tabs.length; j++) bh += '<button type="button" class="v427BTab' + (tabs[j].sid === S.briefTab ? ' on' : '') + '" data-v427-btab="' + esc(tabs[j].sid) + '" role="tab" aria-selected="' + (tabs[j].sid === S.briefTab ? 'true' : 'false') + '">' + esc(tabs[j].label) + '</button>';
        bar.innerHTML = bh; bar.setAttribute('data-sig', tabSig);
      } else {
        var bts = bar.querySelectorAll('.v427BTab');
        for (var k = 0; k < bts.length; k++) { var on = String(bts[k].getAttribute('data-v427-btab') || '') === String(S.briefTab || ''); if (on) bts[k].classList.add('on'); else bts[k].classList.remove('on'); bts[k].setAttribute('aria-selected', on ? 'true' : 'false'); }
      }
      /* 본문(지점 탭) 렌더 — v411 이 덮어써도 다시 우리 것으로 */
      var body = el('v411BriefBody'); if (!body) return;
      var W = W389S(); var ds = (W && W.dateSel) || todayYmd();
      var br = computeBrief(ds, S.briefTab || '');
      var sig = [S.briefTab || '', ds, br.total, br.approved, br.pending, br.cancelled, br.noShow, br.completed, br.rejected, br.quoteCount, revenueText(br)].join('|');
      if (body.getAttribute('data-v427-sig') !== sig || !body.querySelector('[data-v427-brief="1"]')) {
        body.innerHTML = briefBodyHtml(br);
        body.setAttribute('data-v427-sig', sig);
      }
      var tc = briefTabColor();
      var ok = el('v411BriefOk');
      if (ok) {
        ok.style.setProperty('background', tc.hex, 'important');
        ok.style.setProperty('color', tc.ink, 'important');
        ok.style.setProperty('border-color', tc.hex, 'important');
      }
    } catch (e) { }
  }

  /* =====================================================================
     ⑧ 지점 칩 롱프레스 — 메뉴 · 이름 변경 · 색상 피커
     ===================================================================== */
  var CHIP_HEXES = BRANCH_HEX;
  function ensureChipMenuDom() {
    try {
      if (!el('v427ChipMenuOv')) {
        var d = document.createElement('div'); d.id = 'v427ChipMenuOv'; d.className = 'v427Ov'; d.hidden = true;
        d.style.zIndex = '100155';
        d.innerHTML = '<div class="v427OvCard"><div class="v427OvHead"><b id="v427ChipMenuTitle"></b><button type="button" class="v427OvX" data-v427-close="chipmenu" aria-label="' + esc(tr('close')) + '">✕</button></div><div class="v427OvList" id="v427ChipMenuList"></div></div>';
        (document.body || document.documentElement).appendChild(d);
      }
      if (!el('v427RenameOv')) {
        var r = document.createElement('div'); r.id = 'v427RenameOv'; r.className = 'v427Ov'; r.hidden = true; r.style.zIndex = '100156';
        r.innerHTML = '<div class="v427OvCard"><div class="v427OvHead"><b id="v427RenameTitle"></b><button type="button" class="v427OvX" data-v427-close="rename" aria-label="' + esc(tr('close')) + '">✕</button></div><input id="v427RenameIn" class="v427Input" maxlength="40" autocomplete="off"><div class="v427OvBtns"><button type="button" class="v427Ghost" id="v427RenameCancel">' + esc(tr('cancel')) + '</button><button type="button" class="v427Primary" id="v427RenameSave">' + esc(tr('save')) + '</button></div></div>';
        (document.body || document.documentElement).appendChild(r);
        r.addEventListener('click', function (ev) {
          var tg = ev && ev.target; if (!tg) return;
          if (tg === r) { r.hidden = true; return; }
          if (tg.closest && tg.closest('#v427RenameCancel')) { r.hidden = true; return; }
          if (tg.closest && tg.closest('#v427RenameSave')) {
            var inp = el('v427RenameIn'); var nm = inp ? String(inp.value || '').trim() : '';
            if (!nm) { toast(tr('nameEmpty')); return; }
            r.hidden = true; doRename(S.renameSid, nm);
            return;
          }
        }, false);
        r.addEventListener('keydown', function (ev) { try { if (ev && (ev.key === 'Enter' || ev.keyCode === 13)) { var s = el('v427RenameSave'); if (s) s.click(); } } catch (e0) { } }, false);
      }
      if (!el('v427ColorOv')) {
        var c = document.createElement('div'); c.id = 'v427ColorOv'; c.className = 'v427Ov'; c.hidden = true; c.style.zIndex = '100157';
        c.innerHTML = '<div class="v427OvCard"><div class="v427OvHead"><b id="v427ColorTitle"></b><button type="button" class="v427OvX" data-v427-close="color" aria-label="' + esc(tr('close')) + '">✕</button></div><label class="v427ColorLab"><span id="v427ColorLab"></span><input type="color" id="v427ColorPick" value="#2563EB"></label><div class="v427OvBtns"><button type="button" class="v427Ghost" id="v427ColorCancel">' + esc(tr('cancel')) + '</button><button type="button" class="v427Primary" id="v427ColorApply">' + esc(tr('apply')) + '</button></div></div>';
        (document.body || document.documentElement).appendChild(c);
        c.addEventListener('click', function (ev) {
          var tg = ev && ev.target; if (!tg) return;
          if (tg === c) { c.hidden = true; return; }
          if (tg.closest && tg.closest('#v427ColorCancel')) { c.hidden = true; return; }
          if (tg.closest && tg.closest('#v427ColorApply')) {
            var pk = el('v427ColorPick'); var hex = pk ? String(pk.value || '').toUpperCase() : '';
            if (!isHex(hex)) return;
            c.hidden = true; setShopColor(S.colorSid, hex);
            return;
          }
        }, false);
      }
    } catch (e) { }
  }
  function openChipMenu(sid) {
    sid = String(sid || ''); if (!sid) return false;
    ensureChipMenuDom();
    var ov = el('v427ChipMenuOv'); if (ov && !ov.hidden && S.menuSid === sid) return true;
    S.menuSid = sid;
    var sh = shopBySid(sid); var lab = labelOf(sid);
    var ti = el('v427ChipMenuTitle'); if (ti) ti.textContent = lab;
    var m = mgmtOf(sid);
    var closed = false;
    try { closed = sh && (String(sh.bizStatus || '') === 'closed' || (Array.isArray(sh.closedDates) && sh.closedDates.indexOf(todayYmd()) >= 0)); } catch (e0) { }
    var rows = [
      { act: 'rename', label: tr('rename'), sub: sh ? String(sh.name || '') : '' },
      { act: 'holiday', label: tr('holiday'), sub: closed ? tr('onState') : tr('offState') },
      { act: 'pause', label: tr('pause'), sub: m.paused ? tr('onState') : tr('offState') },
      { act: 'color', label: tr('color'), sub: '' }
    ];
    var h = '';
    for (var i = 0; i < rows.length; i++) h += '<button type="button" class="v427OvItem" data-v427-chipact="' + rows[i].act + '">' + esc(rows[i].label) + (rows[i].sub ? '<small>' + esc(rows[i].sub) + '</small>' : '') + '</button>';
    var list = el('v427ChipMenuList'); if (list) list.innerHTML = h;
    var d = el('v427ChipMenuOv'); if (d) d.hidden = false;
    return true;
  }
  function openRename(sid) {
    ensureChipMenuDom();
    S.renameSid = sid;
    var ti = el('v427RenameTitle'); if (ti) ti.textContent = tr('renameTitle');
    var c = el('v427RenameCancel'); if (c) c.textContent = tr('cancel');
    var s = el('v427RenameSave'); if (s) s.textContent = tr('save');
    var inp = el('v427RenameIn'); if (inp) { inp.value = labelOf(sid); }
    var r = el('v427RenameOv'); if (r) r.hidden = false;
    try { if (inp) { inp.focus(); try { inp.select(); } catch (e0) { } } } catch (e1) { }
  }
  function openColor(sid) {
    ensureChipMenuDom();
    S.colorSid = sid;
    var ti = el('v427ColorTitle'); if (ti) ti.textContent = tr('color');
    var lb = el('v427ColorLab'); if (lb) lb.textContent = tr('colorPick');
    var cc = el('v427ColorCancel'); if (cc) cc.textContent = tr('cancel');
    var ca = el('v427ColorApply'); if (ca) ca.textContent = tr('apply');
    var pk = el('v427ColorPick'); if (pk) pk.value = colorOf(sid);
    var c = el('v427ColorOv'); if (c) c.hidden = false;
  }
  function closeAllOv() {
    try { var ids = ['v427ChipMenuOv', 'v427RenameOv', 'v427ColorOv', 'v427HelpOv']; for (var i = 0; i < ids.length; i++) { var e = el(ids[i]); if (e) e.hidden = true; } } catch (e) { }
  }
  function doRename(sid, nm) {
    sid = String(sid || ''); nm = String(nm || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    if (!sid || !nm) { toast(tr('nameEmpty')); return false; }
    setLabel(sid, nm);
    var ok = false;
    try { if (window.jb423Ux && jb423Ux.shopMgmt && typeof jb423Ux.shopMgmt.rename === 'function') { jb423Ux.shopMgmt.rename(sid, nm); ok = true; } } catch (e0) { }
    if (!ok) {
      var sh = shopBySid(sid); if (sh) sh.name = nm;
      try { var w = W389(); if (w && typeof w._render === 'function') w._render(); } catch (e1) { }
      try { var j = J381(); if (j && j.api && typeof j.api.ownerShopPatch === 'function') j.api.ownerShopPatch({ shopId: sid, name: nm }); } catch (e2) { }
    }
    decorateChips(); applyTheme(); ensureBrief();
    toast(tr('nameDone'));
    return true;
  }
  function setShopColor(sid, hex) {
    sid = String(sid || ''); hex = String(hex || '').toUpperCase();
    if (!sid || !isHex(hex)) return false;
    var all = mgmtAll(); var m = (all[sid] && typeof all[sid] === 'object') ? all[sid] : {};
    m.color = hex; all[sid] = m; lsSet(LS_MGMT, all);
    lastNativeHex = ''; applyTheme(true); decorateChips(); ensureBrief();
    toast(tr('colorDone'));
    return true;
  }
  function renderChipMenuActions(act) {
    var sid = S.menuSid; if (!sid) return;
    if (act === 'rename') { openRename(sid); return; }
    if (act === 'color') { openColor(sid); return; }
    if (act === 'holiday') {
      try { if (window.jb423Ux && jb423Ux.shopMgmt && typeof jb423Ux.shopMgmt.toggleHoliday === 'function') jb423Ux.shopMgmt.toggleHoliday(sid); } catch (e0) { }
      decorateChips(); return;
    }
    if (act === 'pause') {
      try { if (window.jb423Ux && jb423Ux.shopMgmt && typeof jb423Ux.shopMgmt.togglePause === 'function') jb423Ux.shopMgmt.togglePause(sid); } catch (e1) { }
      decorateChips(); return;
    }
  }

  /* =====================================================================
     롱프레스 — pointerdown + touchstart + contextmenu (450ms · 中복 가드)
     ===================================================================== */
  var LP = { tmr: 0, sid: '', target: null, x: 0, y: 0, firedAt: 0, armed: false };
  function chipOf(tg) {
    try { if (!tg || !tg.closest) return null; var c = tg.closest('#v389ShopChips [data-v389="shopchip"][data-id]'); if (c && String(c.getAttribute('data-id') || '')) return c; } catch (e) { }
    return null;
  }
  function cancelV423Lp() {
    try {
      var ev;
      try { ev = new PointerEvent('pointercancel', { bubbles: true }); } catch (e0) { ev = document.createEvent('Event'); ev.initEvent('pointercancel', true, true); }
      document.dispatchEvent(ev);
    } catch (e) { }
  }
  function lpCancel() { if (LP.tmr) { try { clearTimeout(LP.tmr); } catch (e) { } LP.tmr = 0; } LP.sid = ''; LP.target = null; LP.armed = false; }
  function lpStart(target, x, y) {
    var c = chipOf(target); if (!c) return;
    cancelV423Lp();
    lpCancel();
    LP.target = c; LP.sid = String(c.getAttribute('data-id') || ''); LP.x = Number(x) || 0; LP.y = Number(y) || 0; LP.armed = true;
    LP.tmr = setTimeout(function () {
      try {
        LP.tmr = 0; if (!LP.armed) return; LP.armed = false;
        if (!LP.sid) return;
        LP.firedAt = Date.now();
        openChipMenu(LP.sid);
      } catch (e0) { }
    }, 450);
  }
  function lpMove(x, y) {
    if (!LP.armed) return;
    var dx = (Number(x) || 0) - LP.x, dy = (Number(y) || 0) - LP.y;
    if ((dx * dx + dy * dy) > 196) lpCancel();
  }
  function onPointerDown427(ev) {
    try {
      if (!ev) return; if (ev.button != null && ev.button !== 0) return;
      var c = chipOf(ev.target); if (!c) return;
      lpStart(c, ev.clientX, ev.clientY);
    } catch (e) { }
  }
  function onPointerMove427(ev) { try { if (ev && ev.clientX != null) lpMove(ev.clientX, ev.clientY); } catch (e) { } }
  function onPointerUp427() { try { lpCancel(); } catch (e) { } }
  function onTouchStart427(ev) {
    try {
      var c = chipOf(ev && ev.target); if (!c) return;
      var t = (ev.touches && ev.touches[0]) || (ev.changedTouches && ev.changedTouches[0]) || null;
      lpStart(c, t ? t.clientX : 0, t ? t.clientY : 0);
    } catch (e) { }
  }
  function onTouchMove427(ev) { try { var t = ev && ev.touches && ev.touches[0]; if (t) lpMove(t.clientX, t.clientY); } catch (e) { } }
  function onTouchEnd427() { try { lpCancel(); } catch (e) { } }
  function onCtx427(ev) {
    try {
      var c = chipOf(ev && ev.target); if (!c) return;
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
      if (Date.now() - LP.firedAt < 800) return;
      lpCancel();
      LP.firedAt = Date.now();
      openChipMenu(String(c.getAttribute('data-id') || ''));
    } catch (e) { }
  }
  function onChipClickSuppress(ev) {
    try {
      if (!LP.firedAt || (Date.now() - LP.firedAt) > 700) return;
      var c = chipOf(ev && ev.target); if (!c) return;
      ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
      LP.firedAt = 0;
    } catch (e) { }
  }

  /* =====================================================================
     전역 캡처 클릭 — 우리 UI 우선 처리
     ===================================================================== */
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* 도움말 버튼 */
      var hb = tg.closest('.v427HelpBtn');
      if (hb) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
        openHelp(String(hb.getAttribute('data-v427-help') || '')); return;
      }
      /* 우리 오버레이 닫기 */
      var cl = tg.closest('[data-v427-close]');
      if (cl) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e1) { }
        var kind = String(cl.getAttribute('data-v427-close') || '');
        var id = kind === 'help' ? 'v427HelpOv' : kind === 'chipmenu' ? 'v427ChipMenuOv' : kind === 'rename' ? 'v427RenameOv' : kind === 'color' ? 'v427ColorOv' : '';
        if (id) { var o = el(id); if (o) o.hidden = true; }
        if (kind === 'chipmenu') S.menuSid = '';
        return;
      }
      if (tg.classList && tg.classList.contains('v427Ov')) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { }
        tg.hidden = true; return;
      }
      /* 칩 메뉴 항목 */
      var ca = tg.closest('[data-v427-chipact]');
      if (ca) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e3) { }
        var ov = el('v427ChipMenuOv'); if (ov) ov.hidden = true;
        renderChipMenuActions(String(ca.getAttribute('data-v427-chipact') || ''));
        return;
      }
      /* 하루 브리핑 탭 */
      var bt = tg.closest('#v427BriefTabs [data-v427-btab]');
      if (bt) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e4) { }
        S.briefTab = String(bt.getAttribute('data-v427-btab') || '');
        ensureBrief();
        return;
      }
      /* 가게 관리 헤더 버튼 — 오너 모드 편집창 대신 전용 창 */
      if (tg.closest('#v423ShopMgmtBtn')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e5) { }
        openShopMgr(); return;
      }
      /* 하루 브리핑 버튼 → v411 이 연 직후 우리 탭/본문을 바로 반영 */
      if (tg.closest('#v411BriefBtn')) {
        setTimeout(function () { try { ensureBrief(); } catch (e0) { } }, 30);
        setTimeout(function () { try { ensureBrief(); } catch (e1) { } }, 180);
        return;
      }
      /* 오너 모드 ⚙️ AI 설정 토글 → 겹침 즉시 보정 */
      if (tg.closest('#aiSettingsBtn')) {
        setTimeout(function () { try { guardAiOverlap(); } catch (e0) { } }, 20);
        setTimeout(function () { try { guardAiOverlap(); } catch (e1) { } }, 200);
        return;
      }
    } catch (e) { }
  }
  function onDocInputCapture(ev) {
    try { if (ev && ev.target && ev.target.id === 'v427RenameIn') { /* noop */ } } catch (e) { }
  }

  /* =====================================================================
     BeeChat [가게] 배지 이름 동기화 — ownerWin.chatRooms.items 래핑
     ===================================================================== */
  function wrapChatRoomsItems() {
    try {
      var w = W389(); if (!w || !w.chatRooms || typeof w.chatRooms.items !== 'function' || w.chatRooms.items.__v427w) return;
      var orig = w.chatRooms.items;
      var wrapped = function () {
        var r = orig.apply(this, arguments);
        try {
          if (r && r.length) {
            for (var i = 0; i < r.length; i++) {
              var it = r[i]; if (!it) continue;
              var sid = String(it.shopId || '');
              if (sid) { var lab = labelOf(sid); if (lab && it.branch !== lab) it.branch = lab; }
            }
          }
        } catch (e0) { }
        return r;
      };
      wrapped.__v427w = true;
      w.chatRooms.items = wrapped;
    } catch (e) { }
  }

  /* =====================================================================
     HoneyWay 가게 카드 — 태블릿 가로(넓은 컨테이너) 3~4열
     ===================================================================== */
  function markWideGrids() {
    try {
      var grids = qsa('.v388Masonry, .v386Grid');
      for (var i = 0; i < grids.length; i++) {
        var g = grids[i]; var w = 0;
        try { w = g.getBoundingClientRect().width || g.clientWidth || 0; } catch (e0) { w = 0; }
        if (w >= 760) { if (!g.classList.contains('v427Wide')) g.classList.add('v427Wide'); }
        else if (g.classList.contains('v427Wide')) g.classList.remove('v427Wide');
      }
    } catch (e) { }
  }

  /* =====================================================================
     tick · init
     ===================================================================== */
  var S = { mgSid: '', menuSid: '', renameSid: '', colorSid: '', briefOpen: false, briefTab: '', briefSig: '', started: false };
  var ticking = false;
  function tick() {
    if (ticking) return; ticking = true;
    try {
      try { injectCss(); } catch (e0) { }
      try { wrapChatRoomsItems(); } catch (e1) { }
      try { applyTheme(); } catch (e2) { }
      try { decorateChips(); } catch (e3) { }
      try { ensureChatOwnerToggle(); } catch (e4) { }
      try { guardAiOverlap(); } catch (e5) { }
      try { ensureOwnerHelp(); } catch (e6) { }
      try { ensureBrief(); } catch (e7) { }
      try { markWideGrids(); } catch (e9) { }
      try { var mg = el('v427ShopMgrModal'); if (mg && !mg.hidden) { var sh = el('v427MgShop'); if (sh) sh.textContent = S.mgSid ? labelOf(S.mgSid) : ''; } } catch (e8) { }
    } catch (e) { }
    ticking = false;
  }
  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    try {
      document.addEventListener('pointerdown', onPointerDown427, true);
      document.addEventListener('pointermove', onPointerMove427, true);
      document.addEventListener('pointerup', onPointerUp427, true);
      document.addEventListener('pointercancel', onPointerUp427, true);
      document.addEventListener('touchstart', onTouchStart427, true);
      document.addEventListener('touchmove', onTouchMove427, true);
      document.addEventListener('touchend', onTouchEnd427, true);
      document.addEventListener('touchcancel', onTouchEnd427, true);
      document.addEventListener('contextmenu', onCtx427, true);
    } catch (e1) { }
    try {
      document.addEventListener('click', onChipClickSuppress, true);
      document.addEventListener('click', onDocClickCapture, true);
      document.addEventListener('input', onDocInputCapture, true);
    } catch (e2) { }
    try { tick(); } catch (e3) { }
    try { setTimeout(tick, 120); } catch (e4) { }
    try { setTimeout(tick, 600); } catch (e5) { }
    try { setTimeout(tick, 1500); } catch (e6) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } tick(); }, 450); } catch (e7) { }
  }

  window.jb427Ux = {
    version: VERSION,
    t: tr, T: T, HELP: HELP,
    tick: tick,
    openShopMgr: openShopMgr, closeShopMgr: closeShopMgr,
    openChipMenu: openChipMenu, openRename: openRename, openColor: openColor,
    renameShop: doRename, setShopColor: setShopColor,
    colorOf: colorOf, inkOf: inkOf, labelOf: labelOf, settingsOf: settingsOf, quietNow: quietNow,
    openHelp: openHelp,
    brief: { render: ensureBrief, compute: computeBrief },
    theme: { apply: applyTheme, current: function () { var sid = themeShopId(); return { shopId: sid, hex: colorOf(sid), ink: inkOf(colorOf(sid)) }; } },
    LS: { MGMT: LS_MGMT, LABELS: LS_LABELS, BASE: LS_BASE, SET: LS_SET }
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  } catch (eI) { }
})();
