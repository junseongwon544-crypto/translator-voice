/* =====================================================================
   v428 June bee — 4대 카테고리 오너 플랫폼 2: 식당·카페(food) 전용 UX
   ---------------------------------------------------------------------
   · ① 홀 · 테이블 맵 관리 (자리 상태 실시간 보드)
        · 홀 / 테라스 / 룸 구역 + [+ 구역 추가] · 테이블 타일 1번~N번 · [+ 테이블 추가]
        · 정원 설정 · 롱프레스(터치 520ms / 우클릭) → 이름 변경 · 정원 설정 · 삭제
        · 상태 4종: 빈 자리(화이트) · 이용 중(테마색) · 예약석(앰버) · 정리 중(그레이)
        · 테이블 탭 → 테이블 정보 시트(주문 내역 · 메모 · 상태 · [간편 POS로 주문])
        · 자리 이동 / 합석 — 출발 테이블 → 대상 테이블 선택으로 주문·메모 자동 합산·이동
   · ② 메뉴 옵션 관리 (사이즈 · 맵기 · 토핑)
        · 옵션 그룹/항목 이름 · 추가금 편집 · 필수/복수 선택 · 메뉴별 적용 그룹 ON/OFF
        · 저장: localStorage jb428_rest_v1 (가게별)
        · 간편 POS 메뉴 타일 클릭 → 옵션 선택 시트 → 추가금 자동 합산해 장바구니 담기
   · ③ 주문 · 조리 상태 보드 (주방 큐)
        · 테이블 / 포장 주문 티켓 · 상태 원탭 전환: 접수 → 조리 중 → 서빙 완료 · 경과 시간
        · 구분 배지: 예약 / 워크인 / 포장
   · ④ 와이파이 다중 테이블 태블릿 / QR 주문 모드 미리보기
        · [테이블 번호 선택] → 손님용 다국어 메뉴판 + 장바구니 주문 미리보기 시트
        · shopId + tableNo 기반 주문 URL 문자열 생성 (IP·네트워크 설정 없음)
        · 손님 화면 7개 국어 즉시 전환 · 옵션 선택 · 주문하기 → 카운터 주방 큐 즉시 반영
   · 동작 범위: 현재 오너 지점 업종이 식당·카페(food)일 때만. 그 외 업종 0.
   · ES5 · index.html 무증가 — v347-gems.js v428-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb428Rest) return;
  var VERSION = 428;
  var L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS = 'jb428_rest_v1';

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
  function clone(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }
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
    appTitle: { ko: '식당 운영', en: 'Restaurant', ja: '飲食店 運営', zh: '餐厅运营', th: 'ระบบร้านอาหาร', vi: 'Vận hành nhà hàng', es: 'Gestión de restaurante', ru:'Ресторан' },
    posBtn: { ko: '식당', en: 'Food', ja: '飲食', zh: '餐饮', th: 'ร้านอาหาร', vi: 'Nhà hàng', es: 'Restaurante', ru:'Еда' },
    tabHall: { ko: '홀 맵', en: 'Floor', ja: 'ホール', zh: '大厅', th: 'ผังโต๊ะ', vi: 'Sơ đồ bàn', es: 'Sala', ru:'Пол' },
    tabKitchen: { ko: '주방', en: 'Kitchen', ja: 'キッチン', zh: '厨房', th: 'ครัว', vi: 'Bếp', es: 'Cocina', ru:'Кухня' },
    tabMenu: { ko: '메뉴 옵션', en: 'Options', ja: 'メニュー', zh: '菜单选项', th: 'ตัวเลือกเมนู', vi: 'Tùy chọn', es: 'Opciones', ru:'Параметры' },
    tabQr: { ko: 'QR 주문', en: 'QR Order', ja: 'QR注文', zh: '扫码点餐', th: 'สั่งผ่าน QR', vi: 'Gọi món QR', es: 'Pedido QR', ru:'QR-заказ' },
    addZone: { ko: '+ 구역 추가', en: '+ Area', ja: '+ エリア追加', zh: '+ 添加区域', th: '+ เพิ่มโซน', vi: '+ Thêm khu vực', es: '+ Añadir zona', ru:'+ Площадь' },
    zonePh: { ko: '구역 이름', en: 'Area name', ja: 'エリア名', zh: '区域名称', th: 'ชื่อโซน', vi: 'Tên khu vực', es: 'Nombre de zona', ru:'Название региона' },
    add: { ko: '추가', en: 'Add', ja: '追加', zh: '添加', th: 'เพิ่ม', vi: 'Thêm', es: 'Añadir', ru:'Добавлять' },
    addTable: { ko: '+ 테이블 추가', en: '+ Table', ja: '+ テーブル追加', zh: '+ 添加餐桌', th: '+ เพิ่มโต๊ะ', vi: '+ Thêm bàn', es: '+ Añadir mesa', ru:'+ Стол' },
    tableUnit: { ko: '{n}번', en: 'Table {n}', ja: '{n}番', zh: '{n}号桌', th: 'โต๊ะ {n}', vi: 'Bàn {n}', es: 'Mesa {n}', ru:'Таблица {n}' },
    seatsN: { ko: '{n}인', en: '{n} seats', ja: '{n}名', zh: '{n}人', th: '{n} ที่นั่ง', vi: '{n} chỗ', es: '{n} personas', ru:'{n} мест' },
    stEmpty: { ko: '빈 자리', en: 'Free', ja: '空席', zh: '空桌', th: 'ว่าง', vi: 'Bàn trống', es: 'Libre', ru:'Бесплатно' },
    stBusy: { ko: '이용 중', en: 'In use', ja: '使用中', zh: '用餐中', th: 'กำลังใช้', vi: 'Đang dùng', es: 'En uso', ru:'В использовании' },
    stReserved: { ko: '예약석', en: 'Reserved', ja: '予約席', zh: '已预订', th: 'จองแล้ว', vi: 'Đã đặt trước', es: 'Reservada', ru:'Сдержанный' },
    stClean: { ko: '정리 중', en: 'Cleaning', ja: '片付け中', zh: '清理中', th: 'กำลังเก็บ', vi: 'Đang dọn', es: 'Limpiando', ru:'Очистка' },
    tableInfo: { ko: '테이블 정보', en: 'Table info', ja: 'テーブル情報', zh: '餐桌信息', th: 'ข้อมูลโต๊ะ', vi: 'Thông tin bàn', es: 'Info de mesa', ru:'Информация о таблице' },
    rename: { ko: '이름 변경', en: 'Rename', ja: '名前変更', zh: '重命名', th: 'เปลี่ยนชื่อ', vi: 'Đổi tên', es: 'Cambiar nombre', ru:'Переименовать' },
    setSeats: { ko: '정원 설정', en: 'Set seats', ja: '定員設定', zh: '设置人数', th: 'ตั้งจำนวนที่นั่ง', vi: 'Đặt số chỗ', es: 'Fijar plazas', ru:'Установить сиденья' },
    del: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    move: { ko: '자리 이동', en: 'Move table', ja: '席移動', zh: '换桌', th: 'ย้ายโต๊ะ', vi: 'Chuyển bàn', es: 'Cambiar mesa', ru:'Переместить таблицу' },
    merge: { ko: '합석', en: 'Combine', ja: '席合わせ', zh: '拼桌', th: 'รวมโต๊ะ', vi: 'Ghép bàn', es: 'Juntar mesas', ru:'Объединить' },
    moveHint: { ko: '옮길 대상 테이블을 고르세요', en: 'Pick the table to move to', ja: '移動先のテーブルを選んでください', zh: '请选择要换到的餐桌', th: 'เลือกโต๊ะปลายทาง', vi: 'Chọn bàn muốn chuyển đến', es: 'Elige la mesa de destino', ru:'Выберите стол, к которому хотите перейти' },
    mergeHint: { ko: '합칠 대상 테이블을 고르세요', en: 'Pick the table to combine with', ja: '合わせるテーブルを選んでください', zh: '请选择要拼桌的餐桌', th: 'เลือกโต๊ะที่จะรวม', vi: 'Chọn bàn muốn ghép', es: 'Elige la mesa para juntar', ru:'Выберите стол для объединения с' },
    posOrder: { ko: '간편 POS로 주문', en: 'Order in POS', ja: '簡単POSで注文', zh: '用简易POS点餐', th: 'สั่งใน POS', vi: 'Gọi món trong POS', es: 'Pedir en POS', ru:'Заказать в POS' },
    memo: { ko: '메모', en: 'Memo', ja: 'メモ', zh: '备注', th: 'บันทึก', vi: 'Ghi chú', es: 'Nota', ru:'Памятка' },
    orderEmpty: { ko: '주문 없음', en: 'No order', ja: '注文なし', zh: '暂无订单', th: 'ยังไม่มีออร์เดอร์', vi: 'Chưa có đơn', es: 'Sin pedido', ru:'Нет заказа' },
    kitchenTitle: { ko: '주방 주문 보드', en: 'Kitchen board', ja: 'キッチン注文ボード', zh: '厨房订单板', th: 'บอร์ดครัว', vi: 'Bảng bếp', es: 'Tablero de cocina', ru:'Кухонная доска' },
    stReceived: { ko: '접수', en: 'New', ja: '受付', zh: '已接单', th: 'รับออร์เดอร์', vi: 'Đã nhận', es: 'Recibido', ru:'Новый' },
    stCooking: { ko: '조리 중', en: 'Cooking', ja: '調理中', zh: '制作中', th: 'กำลังทำ', vi: 'Đang nấu', es: 'Cocinando', ru:'Кулинария' },
    stServed: { ko: '서빙 완료', en: 'Served', ja: '提供済み', zh: '已上菜', th: 'เสิร์ฟแล้ว', vi: 'Đã phục vụ', es: 'Servido', ru:'Подается' },
    nextCook: { ko: '조리 시작', en: 'Start cooking', ja: '調理開始', zh: '开始制作', th: 'เริ่มทำ', vi: 'Bắt đầu nấu', es: 'Empezar a cocinar', ru:'Начать готовить' },
    nextServe: { ko: '서빙 완료', en: 'Serve done', ja: '提供完了', zh: '完成上菜', th: 'เสิร์ฟเสร็จ', vi: 'Phục vụ xong', es: 'Servido', ru:'Подавать готово' },
    nextDone: { ko: '완료됨', en: 'Done', ja: '完了', zh: '已完成', th: 'เสร็จสิ้น', vi: 'Hoàn tất', es: 'Terminado', ru:'Сделанный' },
    elapsed: { ko: '{m}분 경과', en: '{m} min', ja: '{m}分経過', zh: '已过 {m} 分钟', th: 'ผ่านไป {m} นาที', vi: 'Đã {m} phút', es: 'Hace {m} min', ru:'{m} мин.' },
    elapsedJust: { ko: '방금 전', en: 'just now', ja: 'たった今', zh: '刚刚', th: 'เมื่อสักครู่', vi: 'Vừa xong', es: 'Ahora mismo', ru:'прямо сейчас' },
    badgeReserve: { ko: '예약', en: 'Reserved', ja: '予約', zh: '预订', th: 'จอง', vi: 'Đặt trước', es: 'Reserva', ru:'Сдержанный' },
    badgeWalkin: { ko: '워크인', en: 'Walk-in', ja: '飛び込み', zh: '现场', th: 'Walk-in', vi: 'Khách vãng lai', es: 'Sin reserva', ru:'Вход' },
    badgeTakeaway: { ko: '포장', en: 'Takeaway', ja: 'テイクアウト', zh: '打包', th: 'กลับบ้าน', vi: 'Mang đi', es: 'Para llevar', ru:'Еда на вынос' },
    takeawayAdd: { ko: '+ 포장 접수', en: '+ Takeaway', ja: '+ テイクアウト受付', zh: '+ 打包接单', th: '+ รับกลับบ้าน', vi: '+ Nhận mang đi', es: '+ Para llevar', ru:'+ Еда на вынос' },
    takeawayTitle: { ko: '포장 주문 접수', en: 'New takeaway', ja: 'テイクアウト受付', zh: '打包订单', th: 'รับออร์เดอร์กลับบ้าน', vi: 'Nhận đơn mang đi', es: 'Nuevo para llevar', ru:'Новый вынос' },
    order: { ko: '접수', en: 'Accept', ja: '受付', zh: '接单', th: 'รับออร์เดอร์', vi: 'Nhận đơn', es: 'Aceptar', ru:'Принимать' },
    optTitle: { ko: '메뉴 옵션 관리', en: 'Menu options', ja: 'メニューオプション', zh: '菜单选项', th: 'จัดการตัวเลือกเมนู', vi: 'Tùy chọn menu', es: 'Opciones del menú', ru:'Опции меню' },
    optGroups: { ko: '옵션 그룹', en: 'Option groups', ja: 'オプショングループ', zh: '选项组', th: 'กลุ่มตัวเลือก', vi: 'Nhóm tùy chọn', es: 'Grupos de opciones', ru:'Группы опций' },
    addGroup: { ko: '+ 옵션 그룹', en: '+ Group', ja: '+ グループ', zh: '+ 选项组', th: '+ เพิ่มกลุ่ม', vi: '+ Thêm nhóm', es: '+ Grupo', ru:'+ Группа' },
    addOpt: { ko: '+ 항목', en: '+ Option', ja: '+ 項目', zh: '+ 选项', th: '+ ตัวเลือก', vi: '+ Lựa chọn', es: '+ Opción', ru:'+ Опция' },
    groupNamePh: { ko: '그룹 이름', en: 'Group name', ja: 'グループ名', zh: '组名', th: 'ชื่อกลุ่ม', vi: 'Tên nhóm', es: 'Nombre del grupo', ru:'Название группы' },
    optNamePh: { ko: '항목 이름', en: 'Option name', ja: '項目名', zh: '选项名', th: 'ชื่อตัวเลือก', vi: 'Tên lựa chọn', es: 'Nombre de opción', ru:'Название опции' },
    extraPricePh: { ko: '추가금', en: 'Extra', ja: '追加料金', zh: '加价', th: 'ราคาเพิ่ม', vi: 'Phụ thu', es: 'Cargo extra', ru:'Дополнительный' },
    required: { ko: '필수', en: 'Required', ja: '必須', zh: '必选', th: 'จำเป็น', vi: 'Bắt buộc', es: 'Obligatorio', ru:'Необходимый' },
    multi: { ko: '복수 선택', en: 'Multi', ja: '複数選択', zh: '多选', th: 'เลือกหลายอย่าง', vi: 'Chọn nhiều', es: 'Múltiple', ru:'Мульти' },
    menuAssign: { ko: '메뉴별 적용', en: 'Apply per menu', ja: 'メニュー別に適用', zh: '按菜单应用', th: 'ใช้กับเมนู', vi: 'Áp dụng theo món', es: 'Aplicar por plato', ru:'Применить по меню' },
    saveOpt: { ko: '옵션 저장', en: 'Save options', ja: 'オプション保存', zh: '保存选项', th: 'บันทึกตัวเลือก', vi: 'Lưu tùy chọn', es: 'Guardar opciones', ru:'Сохранить параметры' },
    saved: { ko: '저장되었습니다', en: 'Saved', ja: '保存しました', zh: '已保存', th: 'บันทึกแล้ว', vi: 'Đã lưu', es: 'Guardado', ru:'Сохранено' },
    noItems: { ko: '메뉴가 없어요', en: 'No menu items', ja: 'メニューがありません', zh: '没有菜单', th: 'ยังไม่มีเมนู', vi: 'Chưa có món', es: 'Sin platos', ru:'Нет пунктов меню' },
    qrTitle: { ko: '테이블 QR 주문', en: 'Table QR order', ja: 'テーブルQR注文', zh: '餐桌扫码点餐', th: 'สั่งผ่าน QR โต๊ะ', vi: 'Gọi món QR theo bàn', es: 'Pedido QR por mesa', ru:'Таблица QR-заказа' },
    pickTable: { ko: '테이블 번호 선택', en: 'Select table', ja: 'テーブル番号を選択', zh: '选择桌号', th: 'เลือกเลขโต๊ะ', vi: 'Chọn số bàn', es: 'Elegir mesa', ru:'Выбрать стол' },
    preview: { ko: '손님 화면 미리보기', en: 'Customer preview', ja: 'お客様画面プレビュー', zh: '顾客端预览', th: 'ดูตัวอย่างหน้าลูกค้า', vi: 'Xem trước màn hình khách', es: 'Vista del cliente', ru:'Предварительный просмотр клиента' },
    qrLink: { ko: '주문 링크', en: 'Order link', ja: '注文リンク', zh: '点餐链接', th: 'ลิงก์สั่งอาหาร', vi: 'Liên kết gọi món', es: 'Enlace de pedido', ru:'Ссылка для заказа' },
    copy: { ko: '복사', en: 'Copy', ja: 'コピー', zh: '复制', th: 'คัดลอก', vi: 'Sao chép', es: 'Copiar', ru:'Копировать' },
    copied: { ko: '복사했어요', en: 'Copied', ja: 'コピーしました', zh: '已复制', th: 'คัดลอกแล้ว', vi: 'Đã sao chép', es: 'Copiado', ru:'Скопировано' },
    custMenu: { ko: '메뉴판', en: 'Menu', ja: 'メニュー', zh: '菜单', th: 'เมนู', vi: 'Thực đơn', es: 'Menú', ru:'Меню' },
    cart: { ko: '장바구니', en: 'Cart', ja: 'カート', zh: '购物车', th: 'ตะกร้า', vi: 'Giỏ hàng', es: 'Carrito', ru:'Корзина' },
    addCart: { ko: '담기', en: 'Add to cart', ja: 'カートに追加', zh: '加入购物车', th: 'ใส่ตะกร้า', vi: 'Thêm vào giỏ', es: 'Añadir', ru:'Добавить в корзину' },
    orderNow: { ko: '주문하기', en: 'Place order', ja: '注文する', zh: '下单', th: 'สั่งอาหาร', vi: 'Đặt món', es: 'Pedir', ru:'Разместить заказ' },
    optSheet: { ko: '옵션 선택', en: 'Choose options', ja: 'オプション選択', zh: '选择选项', th: 'เลือกตัวเลือก', vi: 'Chọn tùy chọn', es: 'Elegir opciones', ru:'Выберите варианты' },
    total: { ko: '합계', en: 'Total', ja: '合計', zh: '合计', th: 'รวม', vi: 'Tổng cộng', es: 'Total', ru:'Общий' },
    orderDone: { ko: '주문이 주방으로 전달됐어요', en: 'Order sent to kitchen', ja: '注文を厨房に送りました', zh: '订单已送到厨房', th: 'ส่งออร์เดอร์ไปครัวแล้ว', vi: 'Đã gửi đơn đến bếp', es: 'Pedido enviado a cocina', ru:'Заказ отправлен на кухню' },
    cartEmpty: { ko: '장바구니가 비어 있어요', en: 'Cart is empty', ja: 'カートは空です', zh: '购物车是空的', th: 'ตะกร้าว่าง', vi: 'Giỏ hàng trống', es: 'El carrito está vacío', ru:'Корзина пуста' },
    table: { ko: '테이블', en: 'Table', ja: 'テーブル', zh: '餐桌', th: 'โต๊ะ', vi: 'Bàn', es: 'Mesa', ru:'Стол' },
    noTable: { ko: '없음', en: 'None', ja: 'なし', zh: '无', th: 'ไม่มี', vi: 'Không', es: 'Ninguna', ru:'Никто' },
    sendKitchen: { ko: '주방 접수', en: 'Send to kitchen', ja: '厨房へ受付', zh: '送后厨', th: 'ส่งเข้าครัว', vi: 'Gửi bếp', es: 'Enviar a cocina', ru:'Отправить на кухню' },
    kitchenSent: { ko: '주방에 접수했어요', en: 'Sent to kitchen', ja: '厨房に受け付けました', zh: '已送到后厨', th: 'ส่งเข้าครัวแล้ว', vi: 'Đã gửi bếp', es: 'Enviado a cocina', ru:'Отправлено на кухню' },
    noItemsInCart: { ko: '담긴 메뉴가 없어요', en: 'No items in cart', ja: 'カートに商品がありません', zh: '购物车里没有菜品', th: 'ไม่มีเมนูในตะกร้า', vi: 'Chưa có món trong giỏ', es: 'No hay platos en el carrito', ru:'В корзине нет товаров' },
    kitchenEmpty: { ko: '주방 대기 중인 주문이 없어요', en: 'No orders in kitchen', ja: 'キッチンの注文はありません', zh: '厨房暂无订单', th: 'ไม่มีออร์เดอร์ในครัว', vi: 'Bếp chưa có đơn', es: 'No hay pedidos en cocina', ru:'Нет заказов на кухне' },
    delConfirm: { ko: '이 테이블을 삭제할까요?', en: 'Delete this table?', ja: 'このテーブルを削除しますか?', zh: '要删除这张餐桌吗?', th: 'ลบโต๊ะนี้ไหม', vi: 'Xóa bàn này?', es: '¿Eliminar esta mesa?', ru:'Удалить эту таблицу?' },
    moveDone: { ko: '자리를 옮겼어요', en: 'Table moved', ja: '席を移動しました', zh: '已换桌', th: 'ย้ายโต๊ะแล้ว', vi: 'Đã chuyển bàn', es: 'Mesa cambiada', ru:'Таблица перемещена' },
    mergeDone: { ko: '합석했어요', en: 'Tables combined', ja: '席を合わせました', zh: '已拼桌', th: 'รวมโต๊ะแล้ว', vi: 'Đã ghép bàn', es: 'Mesas juntadas', ru:'Таблицы комбинированные' },
    newGroup: { ko: '새 그룹', en: 'New group', ja: '新しいグループ', zh: '新选项组', th: 'กลุ่มใหม่', vi: 'Nhóm mới', es: 'Grupo nuevo', ru:'Новая группа' },
    newOption: { ko: '새 항목', en: 'New option', ja: '新しい項目', zh: '新选项', th: 'ตัวเลือกใหม่', vi: 'Lựa chọn mới', es: 'Opción nueva', ru:'Новая опция' },
    qty: { ko: '수량', en: 'Qty', ja: '数量', zh: '数量', th: 'จำนวน', vi: 'Số lượng', es: 'Cant.', ru:'Кол-во' },
    nameLabel: { ko: '이름', en: 'Name', ja: '名前', zh: '名称', th: 'ชื่อ', vi: 'Tên', es: 'Nombre', ru:'Имя' },
    seatsLabel: { ko: '정원', en: 'Seats', ja: '定員', zh: '人数', th: 'ที่นั่ง', vi: 'Số chỗ', es: 'Plazas', ru:'Сиденья' },
    zoneDefault: { ko: '구역', en: 'Area', ja: 'エリア', zh: '区域', th: 'โซน', vi: 'Khu vực', es: 'Zona', ru:'Область' }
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
     업종 판별 · 가게 · 메뉴 조회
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
  function isFoodCat(c) {
    c = String(c || '');
    return /^(food|restaurant|cafe)$/i.test(c) || /맛집|카페|식당|restaurant|cafe/i.test(c);
  }
  function isRest() { if (FORCE_ON) return true; return isFoodCat(rawCategory()); }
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
  function menuSections() {
    try {
      var u = U417();
      if (u && u.pos && typeof u.pos.menuSections === 'function') {
        var a = u.pos.menuSections();
        if (a && a.length) return a;
      }
    } catch (e0) { }
    var sh = shopObj();
    var secs = (sh && sh.sections) || [];
    return secs;
  }
  function flatItems() {
    var secs = menuSections() || []; var out = [];
    for (var i = 0; i < secs.length; i++) {
      var sc = secs[i] || {}; var its = sc.items || [];
      for (var k = 0; k < its.length; k++) {
        var it = its[k]; if (!it) continue;
        out.push({ id: String(it.id || it.name || ('item' + k)), name: String(it.name || '메뉴'), price: it.quoteOnly ? 0 : (num(it.price)), currency: String(it.currency || ''), sectionId: String(sc.id || sc.name || ''), sectionName: String(sc.name || ''), raw: it });
      }
    }
    return out;
  }
  function findItem(iid) {
    var arr = flatItems(); iid = String(iid || '');
    for (var i = 0; i < arr.length; i++) if (arr[i].id === iid) return arr[i];
    return null;
  }
  function shopCur() {
    var arr = flatItems();
    for (var i = 0; i < arr.length; i++) if (arr[i].currency) return arr[i].currency;
    try { var s = shopObj(); if (s && s.currency) return String(s.currency); } catch (e0) { }
    return 'THB';
  }
  function money(n, cur) { return comma(n) + ' ' + String(cur || shopCur()); }

  /* =====================================================================
     상태 저장 — localStorage jb428_rest_v1 (가게별)
     ===================================================================== */
  var ST = {};
  function storeAll() {
    try { var o = JSON.parse(localStorage.getItem(LS) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; }
  }
  function writeAll(all) { try { localStorage.setItem(LS, JSON.stringify(all || {})); return true; } catch (e) { return false; } }
  function defaultGroups() {
    return [
      { id: 'g_size', name: '사이즈', required: true, multi: false, opts: [{ id: 'o_s1', name: '기본', price: 0 }, { id: 'o_s2', name: '라지', price: 100 }] },
      { id: 'g_spice', name: '맵기', required: true, multi: false, opts: [{ id: 'o_p1', name: '안 맵게', price: 0 }, { id: 'o_p2', name: '보통', price: 0 }, { id: 'o_p3', name: '맵게', price: 0 }] },
      { id: 'g_top', name: '토핑', required: false, multi: true, opts: [{ id: 'o_t1', name: '치즈', price: 50 }, { id: 'o_t2', name: '계란', price: 30 }] }
    ];
  }
  function blankTables() {
    var out = [];
    var spec = [[1, 'z_hall', 4], [2, 'z_hall', 4], [3, 'z_hall', 4], [4, 'z_hall', 4], [5, 'z_terrace', 4], [6, 'z_terrace', 4], [7, 'z_room', 6], [8, 'z_room', 6]];
    for (var i = 0; i < spec.length; i++) {
      out.push({ id: 'tb' + spec[i][0], no: spec[i][0], zoneId: spec[i][1], name: '', seats: spec[i][2], status: 'empty', memo: '', ticketId: '' });
    }
    return out;
  }
  function blankState() {
    return {
      v: 1,
      zones: [{ id: 'z_hall', name: '홀' }, { id: 'z_terrace', name: '테라스' }, { id: 'z_room', name: '룸' }],
      curZone: 'z_hall',
      tables: blankTables(),
      tickets: [],
      ticketSeq: 0,
      groups: defaultGroups(),
      itemGroups: {},
      posTableId: ''
    };
  }
  function normalize(s) {
    if (!s || typeof s !== 'object') s = blankState();
    if (!s.zones || !s.zones.length) s.zones = [{ id: 'z_hall', name: '홀' }, { id: 'z_terrace', name: '테라스' }, { id: 'z_room', name: '룸' }];
    if (!s.tables || Object.prototype.toString.call(s.tables) !== '[object Array]') s.tables = blankTables();
    if (!s.tickets || Object.prototype.toString.call(s.tickets) !== '[object Array]') s.tickets = [];
    if (!s.groups || Object.prototype.toString.call(s.groups) !== '[object Array]') s.groups = defaultGroups();
    if (!s.itemGroups || typeof s.itemGroups !== 'object') s.itemGroups = {};
    if (s.ticketSeq == null) s.ticketSeq = s.tickets.length;
    if (!s.curZone) s.curZone = s.zones[0].id;
    var okZone = false;
    for (var i = 0; i < s.zones.length; i++) if (s.zones[i] && s.zones[i].id === s.curZone) okZone = true;
    if (!okZone) s.curZone = s.zones[0].id;
    for (var t = 0; t < s.tables.length; t++) {
      var tb = s.tables[t];
      if (!tb.id) tb.id = 'tb' + (t + 1);
      if (tb.no == null) tb.no = t + 1;
      if (!tb.zoneId) tb.zoneId = s.curZone;
      if (tb.seats == null) tb.seats = 4;
      if (!tb.status) tb.status = 'empty';
      if (tb.name == null) tb.name = '';
      if (tb.memo == null) tb.memo = '';
      if (tb.ticketId == null) tb.ticketId = '';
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
  function tableById(s, id) {
    id = String(id || ''); if (!id) return null;
    for (var i = 0; i < s.tables.length; i++) if (String(s.tables[i].id) === id) return s.tables[i];
    return null;
  }
  function tableByNo(s, no) {
    for (var i = 0; i < s.tables.length; i++) if (Number(s.tables[i].no) === Number(no)) return s.tables[i];
    return null;
  }
  function zoneName(s, zid) {
    for (var i = 0; i < s.zones.length; i++) if (s.zones[i].id === zid) return String(s.zones[i].name || '');
    return '';
  }
  function tableLabel(t) {
    if (!t) return '';
    if (trimStr(t.name)) return String(t.name);
    return tr('tableUnit', { n: t.no });
  }
  function tablesSorted(s) {
    var a = s.tables.slice();
    a.sort(function (x, y) { return (Number(x.no) || 0) - (Number(y.no) || 0); });
    return a;
  }
  function ticketById(s, id) {
    id = String(id || ''); if (!id) return null;
    for (var i = 0; i < s.tickets.length; i++) if (s.tickets[i] && String(s.tickets[i].id) === id) return s.tickets[i];
    return null;
  }
  function activeTicket(s, t) {
    if (!t) return null;
    var tk = ticketById(s, t.ticketId);
    if (tk) return tk;
    for (var i = s.tickets.length - 1; i >= 0; i--) if (s.tickets[i] && String(s.tickets[i].tableId || '') === String(t.id)) return s.tickets[i];
    return null;
  }
  function newTicket(s, o) {
    o = o || {};
    s.ticketSeq = (Number(s.ticketSeq) || 0) + 1;
    var tk = {
      id: 'tk_' + s.ticketSeq + '_' + Date.now().toString(36),
      seq: s.ticketSeq,
      tableId: String(o.tableId || ''),
      tableNo: Number(o.tableNo || 0),
      badge: String(o.badge || 'walkin'),
      source: String(o.source || 'pos'),
      status: 'received',
      items: o.items || [],
      memo: String(o.memo || ''),
      createdAt: Date.now(),
      updatedAt: Date.now()
    };
    s.tickets.push(tk);
    return tk;
  }
  function ticketTotal(tk) {
    var sum = 0; var its = (tk && tk.items) || [];
    for (var i = 0; i < its.length; i++) sum += num(its[i].price) * Math.max(1, num(its[i].qty) || 1);
    return sum;
  }
  function elapsedText(tk) {
    var ms = Date.now() - (Number(tk && tk.createdAt) || Date.now());
    var m = Math.floor(ms / 60000);
    if (m < 1) return tr('elapsedJust');
    if (m > 599) m = 599;
    return tr('elapsed', { m: m });
  }
  function statusLabel(st) { return st === 'cooking' ? tr('stCooking') : st === 'served' ? tr('stServed') : tr('stReceived'); }
  function badgeLabel(b, l) { return b === 'reserve' ? trl('badgeReserve', l || lang()) : b === 'takeaway' ? trl('badgeTakeaway', l || lang()) : trl('badgeWalkin', l || lang()); }
  function nextStatus(st) { return st === 'received' ? 'cooking' : st === 'cooking' ? 'served' : ''; }
  function nextLabel(st) { return st === 'received' ? tr('nextCook') : st === 'cooking' ? tr('nextServe') : tr('nextDone'); }
  function kitchenPendingCount(s) {
    var n = 0; for (var i = 0; i < s.tickets.length; i++) if (s.tickets[i] && s.tickets[i].status !== 'served') n++;
    return n;
  }

  /* 옵션 그룹 헬퍼 */
  function groupById(s, gid) {
    gid = String(gid || '');
    for (var i = 0; i < s.groups.length; i++) if (s.groups[i] && String(s.groups[i].id) === gid) return s.groups[i];
    return null;
  }
  function itemGroupIds(s, itemId) {
    itemId = String(itemId || '');
    if (Object.prototype.hasOwnProperty.call(s.itemGroups, itemId)) {
      var arr = s.itemGroups[itemId];
      if (Object.prototype.toString.call(arr) !== '[object Array]') return [];
      return arr;
    }
    var all = []; for (var i = 0; i < s.groups.length; i++) if (s.groups[i]) all.push(String(s.groups[i].id));
    return all;
  }
  function optPriceOf(sel, gid, oid) {
    var s = state(); var g = groupById(s, gid); if (!g) return 0;
    for (var i = 0; i < (g.opts || []).length; i++) if (String(g.opts[i].id) === String(oid)) return num(g.opts[i].price);
    return 0;
  }

  /* =====================================================================
     UI 상태
     ===================================================================== */
  var UI = { open: false, tab: 'hall', zoneAdd: false, sheetTable: '', tmenu: '', input: null, confirm: null, takeaway: false, qrTableId: '', lastTab: '' };
  var MOVE = null; /* {mode:'move'|'merge', fromId} */
  var OPT = { open: false, itemId: '', secId: '', sel: {}, fromPos: true };
  var CUST = { open: false, lang: 'ko', tableId: '', cart: [], opt: null, optSel: {}, showCart: false, done: false };
  var LAST_SID = '';

  /* =====================================================================
     CSS — 화이트 단일 배경 · Gowun Dodum 감성 글씨체 · 전역 font-size 무변경
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v428Font')) return;
      var lk = document.createElement('link'); lk.id = 'v428Font'; lk.rel = 'stylesheet';
      lk.href = 'https://fonts.googleapis.com/css2?family=Gowun+Dodum&display=swap';
      (document.head || document.documentElement).appendChild(lk);
    } catch (eF) { }
    try {
      if (el('v428Css')) return;
      var FF = "font-family:'Gowun Dodum',-apple-system,system-ui,'Noto Sans KR',sans-serif;";
      var s = '';
      s += '#v428PosOpen{flex:none;height:28px;padding:0 8px;margin-right:4px;border-radius:8px;border:1.5px solid rgba(43,29,0,.35);background:rgba(255,255,255,.55);color:inherit;font-family:inherit;font-size:11px;font-weight:900;line-height:1;cursor:pointer;white-space:nowrap}' +
           '#v428PosBar{display:flex;align-items:center;gap:5px;padding:6px 8px;margin:0 0 6px;border-radius:11px;border:1.5px solid #E2E8F0;background:#F8FAFC;' + FF + '}' +
           'html[data-theme="dark"] #v428PosBar{background:#1B2230;border-color:#334155}' +
           '.v428PosLab{flex:none;font-size:11px;font-weight:900;color:#64748B;white-space:nowrap}' +
           '#v428PosTable{flex:1 1 auto;min-width:0;height:30px;border:1.5px solid #CBD5E1;border-radius:8px;background:#FFFFFF;color:#0F172A;font-family:inherit;font-size:12px;font-weight:800;padding:0 4px}' +
           'html[data-theme="dark"] #v428PosTable{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '#v428PosKitchen{flex:none;height:30px;padding:0 9px;border-radius:8px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '#v428Rest{position:fixed;inset:0;z-index:100300;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.45);padding:12px;' + FF + '}' +
           '#v428Rest[hidden]{display:none !important}' +
           '.v428Card{width:min(980px,96vw);height:min(760px,calc(100dvh - 24px));display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;border-radius:20px;border:1.5px solid #E2E8F0;box-shadow:0 18px 60px rgba(15,23,42,.28);overflow:hidden;box-sizing:border-box}' +
           'html[data-theme="dark"] .v428Card{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v428Card *{box-sizing:border-box}' +
           '.v428Head{flex:none;display:flex;align-items:center;gap:8px;height:54px;padding:0 12px 0 18px;border-bottom:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v428Head{background:#161A22;border-color:#334155}' +
           '.v428Head b{font-size:17px;font-weight:900;letter-spacing:-.3px;white-space:nowrap}' +
           '.v428Head span{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:800;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v428X{flex:none;width:34px;height:34px;border:0;border-radius:10px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;padding:0}' +
           'html[data-theme="dark"] .v428X{background:#242B38;color:#E2E8F0}' +
           '.v428Tabs{flex:none;display:flex;gap:6px;padding:10px 14px;border-bottom:1.5px solid #E2E8F0;overflow-x:auto;-webkit-overflow-scrolling:touch}' +
           'html[data-theme="dark"] .v428Tabs{border-color:#334155}' +
           '.v428Tab{flex:none;min-height:38px;padding:0 14px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}' +
           'html[data-theme="dark"] .v428Tab{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v428Tab.on{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v428Tab em{font-style:normal;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#EF4444;color:#FFFFFF;font-size:11px;font-weight:900;line-height:18px;text-align:center}' +
           '.v428Body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:14px 16px 22px}' +
           /* 홀 맵 */
           '.v428Zones{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}' +
           '.v428Zone,.v428ZoneAdd{min-height:36px;padding:0 13px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v428Zone,html[data-theme="dark"] .v428ZoneAdd{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v428Zone.on{background:#0F172A;border-color:#0F172A;color:#FFFFFF}' +
           'html[data-theme="dark"] .v428Zone.on{background:#F2F4F8;border-color:#F2F4F8;color:#111827}' +
           '.v428ZoneAdd{border-style:dashed;color:#64748B}' +
           '.v428ZoneForm{display:flex;gap:6px;margin-bottom:10px}' +
           '.v428ZoneForm input{flex:1 1 auto;min-width:0;height:38px;border:1.5px solid #CBD5E1;border-radius:10px;padding:0 10px;font-family:inherit;font-size:13px;background:#FFFFFF;color:#0F172A}' +
           '.v428ZoneForm button{flex:none;min-height:38px;padding:0 14px;border-radius:10px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v428MoveHint{display:flex;align-items:center;gap:8px;margin-bottom:10px;padding:10px 12px;border-radius:12px;background:#EFF6FF;border:1.5px solid #BFDBFE;color:#1D4ED8;font-size:13px;font-weight:900}' +
           '.v428MoveHint span{flex:1 1 auto;min-width:0}' +
           '.v428MoveHint button{flex:none;min-height:32px;padding:0 10px;border-radius:9px;border:1.5px solid #93C5FD;background:#FFFFFF;color:#1D4ED8;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
           '.v428TGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}' +
           '.v428Table{position:relative;display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between;gap:5px;min-height:104px;padding:12px 12px 11px;border-radius:16px;border:2px solid #CBD5E1;text-align:left;font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .08s}' +
           '.v428Table:active{transform:scale(.97)}' +
           '.v428Table b{font-size:19px;font-weight:900;letter-spacing:-.4px;line-height:1.15}' +
           '.v428Table .v428StI{font-style:normal;font-size:12px;font-weight:900;opacity:.95}' +
           '.v428Table .v428Seats{font-size:11.5px;font-weight:800;opacity:.85}' +
           '.v428Table .v428Tk{font-size:11.5px;font-weight:900;opacity:.95}' +
           '.v428Table.v428Pick{outline:3px solid #2563EB;outline-offset:2px}' +
           '.v428HallFoot{display:flex;gap:8px;margin-top:12px}' +
           '.v428AddBtn{min-height:42px;padding:0 16px;border-radius:12px;border:1.5px dashed #94A3B8;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v428AddBtn{background:#161A22;color:#CBD5E1}' +
           /* 테이블 시트 */
           '.v428SheetOv{position:absolute;inset:0;z-index:5;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,23,42,.35);padding:0}' +
           '.v428Sheet{width:min(520px,100%);max-height:86%;overflow-y:auto;background:#FFFFFF;color:#0F172A;border-radius:20px 20px 0 0;border-top:1.5px solid #E2E8F0;padding:16px 16px 20px;box-shadow:0 -10px 40px rgba(15,23,42,.2)}' +
           'html[data-theme="dark"] .v428Sheet{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v428SheetHead{display:flex;align-items:center;gap:8px;margin-bottom:12px}' +
           '.v428SheetHead b{flex:1 1 auto;min-width:0;font-size:18px;font-weight:900}' +
           '.v428SheetHead span{flex:none;font-size:12px;font-weight:800;color:#64748B}' +
           '.v428StRow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin-bottom:12px}' +
           '.v428StBtn{min-height:44px;padding:4px 2px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;line-height:1.2}' +
           'html[data-theme="dark"] .v428StBtn{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v428StBtn.on{border-color:#0F172A;background:#F1F5F9}' +
           'html[data-theme="dark"] .v428StBtn.on{background:#242B38;border-color:#CBD5E1}' +
           '.v428StBtn i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:4px;font-style:normal}' +
           '.v428MemoIn{width:100%;height:40px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:13px;background:#FFFFFF;color:#0F172A;margin-bottom:10px}' +
           'html[data-theme="dark"] .v428MemoIn{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v428TkList{margin-bottom:10px}' +
           '.v428TkLine{display:flex;align-items:baseline;gap:8px;padding:8px 0;border-bottom:1px dashed #E2E8F0;font-size:13px}' +
           'html[data-theme="dark"] .v428TkLine{border-color:#334155}' +
           '.v428TkLine b{flex:1 1 auto;min-width:0;font-weight:900;word-break:keep-all}' +
           '.v428TkLine span{flex:none;font-size:12px;font-weight:800;color:#64748B}' +
           '.v428TkLine em{flex:none;font-style:normal;font-weight:900}' +
           '.v428Empty{font-size:13px;font-weight:800;color:#94A3B8;padding:6px 0 10px}' +
           '.v428SheetActs{display:flex;gap:7px;flex-wrap:wrap;margin-top:6px}' +
           '.v428SAct{min-height:44px;padding:0 14px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v428SAct{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v428SAct.pri{flex:1 1 auto;background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v428SAct.danger{color:#DC2626;border-color:#FCA5A5}' +
           /* 주방 */
           '.v428KHead{display:flex;align-items:center;gap:8px;margin-bottom:8px}' +
           '.v428KHead b{flex:1 1 auto;font-size:16px;font-weight:900}' +
           '.v428KHead button{flex:none;min-height:38px;padding:0 13px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
           'html[data-theme="dark"] .v428KHead button{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v428KSum{font-size:12px;font-weight:800;color:#64748B;margin-bottom:10px}' +
           '.v428KList{display:flex;flex-direction:column;gap:9px}' +
           '.v428Kt{padding:12px 13px;border-radius:15px;border:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v428Kt{background:#1B2230;border-color:#334155}' +
           '.v428KtTop{display:flex;align-items:center;gap:7px;margin-bottom:6px;flex-wrap:wrap}' +
           '.v428KtTop b{font-size:15px;font-weight:900}' +
           '.v428Kt .v428Elapsed{margin-left:auto;font-size:11.5px;font-weight:800;color:#64748B;white-space:nowrap}' +
           '.v428Badge{display:inline-flex;align-items:center;height:21px;padding:0 8px;border-radius:999px;font-size:11px;font-weight:900;white-space:nowrap}' +
           '.v428Badge.b-walkin{background:#DBEAFE;color:#1D4ED8}' +
           '.v428Badge.b-reserve{background:#FEF3C7;color:#B45309}' +
           '.v428Badge.b-takeaway{background:#CCFBF1;color:#0F766E}' +
           '.v428KtItems{margin:0 0 8px}' +
           '.v428KtIt{display:flex;align-items:baseline;gap:8px;padding:5px 0;border-bottom:1px dashed #EEF2F7;font-size:13px}' +
           '.v428KtIt b{flex:1 1 auto;min-width:0;font-weight:800;word-break:keep-all}' +
           '.v428KtIt span{flex:none;font-weight:900;color:#64748B}' +
           '.v428KtFoot{display:flex;align-items:center;gap:8px}' +
           '.v428KtStatus{display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;font-size:11.5px;font-weight:900}' +
           '.v428KtStatus.st-received{background:#FEE2E2;color:#B91C1C}' +
           '.v428KtStatus.st-cooking{background:#FEF3C7;color:#B45309}' +
           '.v428KtStatus.st-served{background:#DCFCE7;color:#15803D}' +
           '.v428KtSum{margin-left:auto;font-size:13px;font-weight:900}' +
           '.v428Next{min-height:38px;padding:0 13px;border-radius:11px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v428Next.done{background:#E2E8F0;color:#64748B;cursor:default}' +
           /* 주방 — 메뉴 옵션 */
           '.v428MTtl{font-size:14px;font-weight:900;margin:0 0 8px}' +
           '.v428Grp{border:1.5px solid #E2E8F0;border-radius:14px;padding:11px 11px 9px;margin-bottom:9px;background:#FFFFFF}' +
           'html[data-theme="dark"] .v428Grp{background:#1B2230;border-color:#334155}' +
           '.v428GrpTop{display:flex;align-items:center;gap:5px;flex-wrap:wrap;margin-bottom:7px}' +
           '.v428Inp{height:36px;border:1.5px solid #CBD5E1;border-radius:9px;padding:0 9px;font-family:inherit;font-size:13px;font-weight:800;background:#FFFFFF;color:#0F172A;min-width:0}' +
           'html[data-theme="dark"] .v428Inp{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v428GName{flex:1 1 130px;font-weight:900}' +
           '.v428Chip{min-height:34px;padding:0 10px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#64748B;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v428Chip{background:#161A22;color:#94A3B8;border-color:#475569}' +
           '.v428Chip.on{background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}' +
           '.v428DelBtn{min-height:34px;padding:0 10px;border-radius:9px;border:1.5px solid #FCA5A5;background:#FFFFFF;color:#DC2626;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v428OptRow{display:flex;align-items:center;gap:5px;margin-bottom:5px}' +
           '.v428OName{flex:1 1 auto}' +
           '.v428Pr{flex:0 0 78px;width:78px;text-align:right}' +
           '.v428ORm{flex:none;width:34px;height:34px;border-radius:9px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#64748B;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v428AddSm{min-height:36px;padding:0 12px;border-radius:10px;border:1.5px dashed #94A3B8;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;margin-top:3px}' +
           'html[data-theme="dark"] .v428AddSm{background:#161A22;color:#CBD5E1}' +
           '.v428Asg{display:flex;align-items:center;gap:8px;padding:9px 0;border-bottom:1px dashed #E2E8F0;flex-wrap:wrap}' +
           'html[data-theme="dark"] .v428Asg{border-color:#334155}' +
           '.v428Asg>b{flex:1 1 110px;min-width:0;font-size:13px;font-weight:900}' +
           '.v428AsgChips{display:flex;gap:5px;flex-wrap:wrap}' +
           '.v428OptSaveRow{margin-top:14px;display:flex;justify-content:flex-end}' +
           '#v428OptSave{min-height:44px;padding:0 20px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           /* QR */
           '.v428QrWrap{display:flex;flex-direction:column;gap:10px;max-width:560px}' +
           '.v428QLab{font-size:12.5px;font-weight:900;color:#64748B}' +
           '#v428QrTable{height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 10px;font-family:inherit;font-size:14px;font-weight:800;background:#FFFFFF;color:#0F172A}' +
           'html[data-theme="dark"] #v428QrTable{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '#v428QrPreview{min-height:46px;padding:0 18px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           '.v428QrBox{display:flex;flex-direction:column;gap:6px;padding:12px;border-radius:14px;border:1.5px solid #E2E8F0;background:#F8FAFC}' +
           'html[data-theme="dark"] .v428QrBox{background:#1B2230;border-color:#334155}' +
           '.v428QrBox small{font-size:11.5px;font-weight:900;color:#64748B}' +
           '.v428QrBox code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;font-weight:700;color:#0F172A;word-break:break-all;line-height:1.45}' +
           'html[data-theme="dark"] .v428QrBox code{color:#E2E8F0}' +
           '.v428QrBox button{align-self:flex-start;min-height:36px;padding:0 13px;border-radius:10px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
           /* 다이얼로그 */
           '#v428Dlg{position:fixed;inset:0;z-index:100330;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.4);padding:18px;' + FF + '}' +
           '#v428Dlg[hidden]{display:none !important}' +
           '.v428DlgCard{width:min(360px,100%);background:#FFFFFF;color:#0F172A;border-radius:18px;border:1.5px solid #E2E8F0;box-shadow:0 16px 50px rgba(15,23,42,.3);padding:16px;box-sizing:border-box}' +
           'html[data-theme="dark"] .v428DlgCard{background:#161A22;color:#F2F4F8;border-color:#334155}' +
           '.v428DlgCard b{display:block;font-size:15px;font-weight:900;margin-bottom:10px}' +
           '.v428DlgCard input,.v428DlgCard select{width:100%;height:42px;border:1.5px solid #CBD5E1;border-radius:11px;padding:0 11px;font-family:inherit;font-size:14px;font-weight:800;background:#FFFFFF;color:#0F172A;margin-bottom:10px}' +
           'html[data-theme="dark"] .v428DlgCard input,html[data-theme="dark"] .v428DlgCard select{background:#11151C;color:#F2F4F8;border-color:#475569}' +
           '.v428DlgActs{display:flex;gap:7px;justify-content:flex-end}' +
           '.v428DlgActs button{min-height:42px;padding:0 14px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '.v428DlgActs button.pri{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v428DlgActs button.danger{background:#DC2626;border-color:#DC2626;color:#FFFFFF}' +
           '.v428TMenuRow{display:block;width:100%;min-height:46px;margin-bottom:7px;border-radius:12px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#0F172A;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;text-align:center}' +
           'html[data-theme="dark"] .v428TMenuRow{background:#1B2230;color:#F2F4F8;border-color:#334155}' +
           '.v428TMenuRow.danger{color:#DC2626;border-color:#FCA5A5}' +
           /* POS 옵션 시트 */
           '#v428OptSheet{position:fixed;inset:0;z-index:100340;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,23,42,.42);padding:0;' + FF + '}' +
           '#v428OptSheet[hidden]{display:none !important}' +
           '.v428OptCard{width:min(460px,100%);max-height:88%;display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;border-radius:20px 20px 0 0;box-shadow:0 -10px 40px rgba(15,23,42,.3);overflow:hidden}' +
           'html[data-theme="dark"] .v428OptCard{background:#161A22;color:#F2F4F8}' +
           '.v428OptHead{flex:none;display:flex;align-items:center;gap:8px;padding:14px 14px 10px;border-bottom:1.5px solid #E2E8F0}' +
           'html[data-theme="dark"] .v428OptHead{border-color:#334155}' +
           '.v428OptHead b{flex:1 1 auto;min-width:0;font-size:17px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v428OptBase{flex:none;font-size:12.5px;font-weight:900;color:#64748B}' +
           '.v428OptX{flex:none;width:32px;height:32px;border:0;border-radius:9px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;padding:0}' +
           '.v428OptBody{flex:1 1 auto;min-height:0;overflow-y:auto;padding:12px 14px 6px}' +
           '.v428OGrp{margin-bottom:13px}' +
           '.v428OGrpT{display:flex;align-items:center;gap:6px;margin-bottom:6px}' +
           '.v428OGrpT b{font-size:13.5px;font-weight:900}' +
           '.v428OGrpT span{font-size:11px;font-weight:800;color:#64748B}' +
           '.v428OOpts{display:flex;flex-wrap:wrap;gap:6px}' +
           '.v428OptBtn{min-height:40px;padding:0 13px;border-radius:11px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           'html[data-theme="dark"] .v428OptBtn{background:#161A22;color:#CBD5E1;border-color:#475569}' +
           '.v428OptBtn.on{background:#2563EB;border-color:#2563EB;color:#FFFFFF}' +
           '.v428OptBtn small{font-size:11px;font-weight:800;opacity:.85;margin-left:4px}' +
           '.v428OptFoot{flex:none;display:flex;align-items:center;gap:8px;padding:12px 14px 16px;border-top:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v428OptFoot{background:#161A22;border-color:#334155}' +
           '.v428OptFoot .v428TotLab{font-size:12px;font-weight:900;color:#64748B}' +
           '#v428OptTotal{flex:1 1 auto;font-size:19px;font-weight:900;letter-spacing:-.3px;white-space:nowrap}' +
           '#v428OptCancel{min-height:46px;padding:0 14px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
           '#v428OptAdd{min-height:46px;padding:0 20px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           /* 손님 QR 화면 */
           '#v428Cust{position:fixed;inset:0;z-index:100360;display:flex;justify-content:center;background:#E2E8F0;' + FF + '}' +
           '#v428Cust[hidden]{display:none !important}' +
           '.v428CustCard{width:min(430px,100vw);height:100%;display:flex;flex-direction:column;background:#FFFFFF;color:#0F172A;overflow:hidden;position:relative}' +
           'html[data-theme="dark"] .v428CustCard{background:#161A22;color:#F2F4F8}' +
           '.v428CustHead{flex:none;display:flex;align-items:center;gap:8px;padding:14px 14px 6px}' +
           '.v428CustShop{flex:1 1 auto;min-width:0}' +
           '.v428CustShop b{display:block;font-size:17px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '.v428CustShop span{display:block;font-size:12px;font-weight:800;color:#64748B;margin-top:2px}' +
           '#v428CustClose{flex:none;width:34px;height:34px;border:0;border-radius:10px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;padding:0}' +
           '.v428CLangs{flex:none;display:flex;gap:4px;padding:6px 10px 10px;overflow-x:auto;-webkit-overflow-scrolling:touch;border-bottom:1.5px solid #E2E8F0}' +
           '.v428CLang{flex:none;min-height:30px;padding:0 7px;border-radius:999px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#475569;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap}' +
           '.v428CLang.on{background:#0F172A;border-color:#0F172A;color:#FFFFFF}' +
           '.v428CBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:12px 14px 16px}' +
           '.v428CDone{margin:0 0 12px;padding:12px;border-radius:12px;background:#DCFCE7;border:1.5px solid #86EFAC;color:#15803D;font-size:13.5px;font-weight:900;text-align:center}' +
           '.v428CSecT{margin:6px 0 6px;font-size:13px;font-weight:900;color:#64748B}' +
           '.v428CMenu{display:flex;align-items:center;gap:10px;width:100%;padding:13px 13px;margin-bottom:8px;border-radius:14px;border:1.5px solid #E2E8F0;background:#FFFFFF;color:#0F172A;font-family:inherit;text-align:left;cursor:pointer}' +
           'html[data-theme="dark"] .v428CMenu{background:#1B2230;color:#F2F4F8;border-color:#334155}' +
           '.v428CMenu b{flex:1 1 auto;min-width:0;font-size:14.5px;font-weight:900;word-break:keep-all}' +
           '.v428CMenu span{flex:none;font-size:13.5px;font-weight:900;color:#2563EB}' +
           '.v428CBtm{flex:none;display:flex;align-items:center;gap:8px;padding:10px 14px calc(12px + env(safe-area-inset-bottom,0px));border-top:1.5px solid #E2E8F0;background:#FFFFFF}' +
           'html[data-theme="dark"] .v428CBtm{background:#161A22;border-color:#334155}' +
           '.v428CBtmInfo{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
           '#v428CCartBtn{flex:none;min-height:46px;padding:0 13px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '#v428COrder{flex:none;min-height:46px;padding:0 18px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           '.v428CArt{max-height:150px;overflow-y:auto;padding:10px 14px;border-top:1.5px solid #E2E8F0;background:#F8FAFC;font-size:12.5px}' +
           '.v428CArtRow{display:flex;align-items:baseline;gap:8px;padding:4px 0}' +
           '.v428CArtRow b{flex:1 1 auto;min-width:0;font-weight:800}' +
           '.v428CArtRow span{flex:none;font-weight:900}' +
           '.v428CArtEmpty{color:#94A3B8;font-weight:800}' +
           '.v428COv{position:absolute;left:0;right:0;bottom:0;z-index:6;background:#FFFFFF;border-top:1.5px solid #E2E8F0;border-radius:20px 20px 0 0;box-shadow:0 -10px 30px rgba(15,23,42,.22);padding:14px 14px calc(14px + env(safe-area-inset-bottom,0px));max-height:78%;overflow-y:auto}' +
           'html[data-theme="dark"] .v428COv{background:#161A22;border-color:#334155}' +
           '.v428COvHead{display:flex;align-items:center;gap:8px;margin-bottom:10px}' +
           '.v428COvHead b{flex:1 1 auto;min-width:0;font-size:16px;font-weight:900}' +
           '.v428COvHead button{flex:none;width:32px;height:32px;border:0;border-radius:9px;background:#F1F5F9;color:#334155;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           '.v428CFoot{display:flex;align-items:center;gap:8px;margin-top:10px}' +
           '.v428CFoot span{font-size:12px;font-weight:900;color:#64748B}' +
           '.v428CFoot b{flex:1 1 auto;font-size:18px;font-weight:900}' +
           '#v428CCancel,#v428CCancel2{min-height:46px;padding:0 13px;border-radius:12px;border:1.5px solid #CBD5E1;background:#FFFFFF;color:#334155;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
           '#v428CAdd{min-height:46px;padding:0 20px;border-radius:12px;border:0;background:#2563EB;color:#FFFFFF;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
           '@media (max-width:520px){.v428Card{width:100vw;height:calc(100dvh - 8px);border-radius:16px}.v428Head{height:50px;padding:0 8px 0 14px}.v428Body{padding:12px 12px 18px}.v428TGrid{grid-template-columns:repeat(2,minmax(0,1fr))}.v428StRow{grid-template-columns:repeat(2,minmax(0,1fr))}#v428Rest{padding:4px}}';
      var st = document.createElement('style'); st.id = 'v428Css'; st.textContent = s;
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     DOM 보장
     ===================================================================== */
  function ensureOverlay() {
    var d = el('v428Rest');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v428Rest'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureDlg() {
    var d = el('v428Dlg');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v428Dlg'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureOpt() {
    var d = el('v428OptSheet');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v428OptSheet'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function ensureCust() {
    var d = el('v428Cust');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v428Cust'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }

  /* =====================================================================
     ① 홀 · 테이블 맵
     ===================================================================== */
  function tileStyle(st) {
    if (st === 'busy') { var c = themeColor(); return 'background:' + c + ';color:' + themeInk() + ';border-color:' + c; }
    if (st === 'reserved') return 'background:#F59E0B;color:#3B2600;border-color:#D97706';
    if (st === 'clean') return 'background:#E2E8F0;color:#475569;border-color:#CBD5E1';
    if (isDark()) return 'background:#161A22;color:#F2F4F8;border-color:#334155';
    return 'background:#FFFFFF;color:#0F172A;border-color:#CBD5E1';
  }
  function statusText(st) { return st === 'busy' ? tr('stBusy') : st === 'reserved' ? tr('stReserved') : st === 'clean' ? tr('stClean') : tr('stEmpty'); }
  function statusColorDot(st) { return st === 'busy' ? themeColor() : st === 'reserved' ? '#F59E0B' : st === 'clean' ? '#94A3B8' : '#FFFFFF'; }
  function hallHtml(s) {
    var h = '<div id="v428Hall">';
    h += '<div class="v428Zones">';
    for (var z = 0; z < s.zones.length; z++) {
      var zn = s.zones[z]; if (!zn) continue;
      h += '<button type="button" class="v428Zone' + (s.curZone === zn.id ? ' on' : '') + '" data-v428-zone="' + esc(zn.id) + '">' + esc(zn.name) + '</button>';
    }
    h += '<button type="button" class="v428ZoneAdd" data-v428-zoneadd="1">' + esc(tr('addZone')) + '</button></div>';
    if (UI.zoneAdd) {
      h += '<div class="v428ZoneForm"><input type="text" id="v428ZoneName" maxlength="20" placeholder="' + esc(tr('zonePh')) + '" aria-label="' + esc(tr('zonePh')) + '"><button type="button" data-v428-zoneok="1">' + esc(tr('add')) + '</button></div>';
    }
    if (MOVE) {
      var ft = tableById(s, MOVE.fromId);
      h += '<div class="v428MoveHint" id="v428MoveHint" data-mode="' + esc(MOVE.mode) + '"><span>' + esc(MOVE.mode === 'merge' ? tr('mergeHint') : tr('moveHint')) + (ft ? (' · ' + esc(tableLabel(ft))) : '') + '</span><button type="button" data-v428-movecancel="1">' + esc(tr('cancel')) + '</button></div>';
    }
    h += '<div class="v428TGrid" id="v428TGrid">';
    var list = tablesSorted(s); var shown = 0;
    for (var i = 0; i < list.length; i++) {
      var t = list[i]; if (String(t.zoneId) !== String(s.curZone)) continue; shown++;
      var tk = activeTicket(s, t);
      var isPick = MOVE && String(MOVE.fromId) === String(t.id);
      h += '<button type="button" class="v428Table st-' + esc(t.status) + (isPick ? ' v428Pick' : '') + '" data-v428-table="' + esc(t.id) + '" data-status="' + esc(t.status) + '" style="' + tileStyle(t.status) + '">' +
        '<b>' + esc(tableLabel(t)) + '</b>' +
        '<i class="v428StI">' + esc(statusText(t.status)) + '</i>' +
        '<span class="v428Seats">' + esc(tr('seatsN', { n: t.seats })) + '</span>' +
        (tk && tk.items && tk.items.length ? '<span class="v428Tk">' + esc(String(tk.items.length)) + '개 · ' + esc(money(ticketTotal(tk))) + '</span>' : '') +
        '</button>';
    }
    h += '</div>';
    if (!shown) h += '<div class="v428Empty">' + esc(tr('noItems')) + '</div>';
    h += '<div class="v428HallFoot"><button type="button" class="v428AddBtn" data-v428-addtable="1">' + esc(tr('addTable')) + '</button></div>';
    h += '</div>';
    return h;
  }

  function tableSheetHtml(s, t) {
    var tk = activeTicket(s, t);
    var h = '<div class="v428SheetOv" id="v428TableSheetOv"><div class="v428Sheet" id="v428TableSheet" role="dialog" aria-modal="true" aria-label="' + esc(tr('tableInfo')) + '">';
    h += '<div class="v428SheetHead"><b>' + esc(tableLabel(t)) + '</b><span>' + esc(zoneName(s, t.zoneId)) + ' · ' + esc(tr('seatsN', { n: t.seats })) + '</span><button type="button" class="v428X" id="v428SheetClose" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    h += '<div class="v428StRow" role="group" aria-label="' + esc(tr('tableInfo')) + '">';
    var sts = ['empty', 'busy', 'reserved', 'clean'];
    for (var i = 0; i < sts.length; i++) {
      var st = sts[i];
      h += '<button type="button" class="v428StBtn' + (t.status === st ? ' on' : '') + '" data-v428-setst="' + st + '" aria-pressed="' + (t.status === st ? 'true' : 'false') + '"><i style="background:' + statusColorDot(st) + ';border:1px solid #CBD5E1"></i>' + esc(statusText(st)) + '</button>';
    }
    h += '</div>';
    h += '<input type="text" class="v428MemoIn" id="v428TableMemo" maxlength="80" placeholder="' + esc(tr('memo')) + '" value="' + esc(t.memo || '') + '" aria-label="' + esc(tr('memo')) + '">';
    if (tk && tk.items && tk.items.length) {
      h += '<div class="v428TkList">';
      for (var k = 0; k < tk.items.length; k++) {
        var it = tk.items[k] || {};
        h += '<div class="v428TkLine"><b>' + esc(it.name || '') + '</b><span>×' + esc(String(it.qty || 1)) + '</span><em>' + esc(money(num(it.price) * Math.max(1, num(it.qty) || 1))) + '</em></div>';
      }
      h += '</div>';
    } else {
      h += '<div class="v428Empty">' + esc(tr('orderEmpty')) + '</div>';
    }
    h += '<div class="v428SheetActs">' +
      '<button type="button" class="v428SAct pri" data-v428-posorder="1">' + esc(tr('posOrder')) + '</button>' +
      '<button type="button" class="v428SAct" data-v428-move="1">' + esc(tr('move')) + '</button>' +
      '<button type="button" class="v428SAct" data-v428-merge="1">' + esc(tr('merge')) + '</button>' +
      '</div>';
    h += '</div></div>';
    return h;
  }

  function openTableSheet(tid) {
    var s = state(); if (!tableById(s, tid)) return false;
    UI.sheetTable = String(tid); renderOverlay(); return true;
  }
  function openTableMenu(tid) {
    if (!UI.open || UI.tab !== 'hall' || MOVE) return;
    var s = state(); var t = tableById(s, tid); if (!t) return;
    UI.tmenu = String(tid); renderDlg();
  }
  function addTable() {
    var s = state(); var maxNo = 0;
    for (var i = 0; i < s.tables.length; i++) maxNo = Math.max(maxNo, Number(s.tables[i].no) || 0);
    var no = maxNo + 1; var id = 'tb' + no; var n = 1;
    while (tableById(s, id)) { id = 'tb' + no + 'x' + n; n++; }
    var t = { id: id, no: no, zoneId: s.curZone, name: '', seats: 4, status: 'empty', memo: '', ticketId: '' };
    s.tables.push(t); save(); renderOverlay();
    toast(tableLabel(t) + ' ' + tr('add')); return t;
  }
  function setTableStatus(tid, st) {
    var s = state(); var t = tableById(s, tid); if (!t) return false;
    if (['empty', 'busy', 'reserved', 'clean'].indexOf(st) < 0) return false;
    t.status = st; save(); renderOverlay(); renderDlg(); return true;
  }
  function combineTables(mode, fromId, toId) {
    var s = state();
    if (String(fromId) === String(toId)) { MOVE = null; renderOverlay(); return false; }
    var from = tableById(s, fromId), to = tableById(s, toId);
    if (!from || !to) { MOVE = null; renderOverlay(); return false; }
    var ft = activeTicket(s, from), tt = activeTicket(s, to);
    var items = [];
    if (tt && tt.items) items = items.concat(tt.items);
    if (ft && ft.items) items = items.concat(ft.items);
    var merged = [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i] || {}; var found = null;
      for (var k = 0; k < merged.length; k++) {
        if (String(merged[k].itemId || merged[k].name) === String(it.itemId || it.name) && String(merged[k].name) === String(it.name) && num(merged[k].price) === num(it.price)) { found = merged[k]; break; }
      }
      if (found) found.qty = (num(found.qty) || 1) + (num(it.qty) || 1);
      else merged.push({ itemId: String(it.itemId || ''), name: String(it.name || ''), qty: Math.max(1, num(it.qty) || 1), price: num(it.price), options: it.options || [] });
    }
    var memoParts = [];
    if (trimStr(to.memo)) memoParts.push(trimStr(to.memo));
    if (trimStr(from.memo)) memoParts.push(trimStr(from.memo));
    if (trimStr(from.name)) memoParts.push('(' + tableLabel(from) + ' → ' + tableLabel(to) + ')');
    var memo = memoParts.join(' / ');
    if (merged.length) {
      var tk = tt || newTicket(s, { tableId: to.id, tableNo: to.no, badge: to.status === 'reserved' ? 'reserve' : 'walkin', source: 'pos', items: [], memo: '' });
      tk.items = merged; tk.memo = memo; tk.updatedAt = Date.now(); tk.tableId = to.id; tk.tableNo = to.no;
      if (tk.status === 'served') tk.status = 'received';
      to.ticketId = tk.id; to.status = 'busy';
    }
    to.memo = memo;
    if (ft && ft.id !== (tt && tt.id)) {
      var keep = [];
      for (var q = 0; q < s.tickets.length; q++) if (s.tickets[q] && String(s.tickets[q].id) !== String(ft.id)) keep.push(s.tickets[q]);
      s.tickets = keep;
    }
    from.ticketId = ''; from.status = 'empty'; from.memo = '';
    save(); MOVE = null; UI.sheetTable = ''; renderOverlay();
    toast(mode === 'merge' ? tr('mergeDone') : tr('moveDone'));
    return true;
  }

  /* =====================================================================
     ② 메뉴 옵션 관리
     ===================================================================== */
  function menuTabHtml(s) {
    var h = '<div id="v428Menu">';
    h += '<div class="v428MTtl">' + esc(tr('optGroups')) + '</div>';
    for (var i = 0; i < s.groups.length; i++) {
      var g = s.groups[i]; if (!g) continue;
      h += '<div class="v428Grp" data-v428-g="' + esc(g.id) + '">';
      h += '<div class="v428GrpTop"><input type="text" class="v428Inp v428GName" data-v428-gname="' + esc(g.id) + '" value="' + esc(g.name || '') + '" maxlength="24" placeholder="' + esc(tr('groupNamePh')) + '" aria-label="' + esc(tr('groupNamePh')) + '">' +
        '<button type="button" class="v428Chip' + (g.required ? ' on' : '') + '" data-v428-greq="' + esc(g.id) + '" aria-pressed="' + (g.required ? 'true' : 'false') + '">' + esc(tr('required')) + '</button>' +
        '<button type="button" class="v428Chip' + (g.multi ? ' on' : '') + '" data-v428-gmulti="' + esc(g.id) + '" aria-pressed="' + (g.multi ? 'true' : 'false') + '">' + esc(tr('multi')) + '</button>' +
        '<button type="button" class="v428DelBtn" data-v428-gdel="' + esc(g.id) + '">' + esc(tr('del')) + '</button></div>';
      var opts = g.opts || [];
      for (var k = 0; k < opts.length; k++) {
        var o = opts[k]; if (!o) continue; var key = g.id + '|' + o.id;
        h += '<div class="v428OptRow" data-v428-orow="' + esc(key) + '">' +
          '<input type="text" class="v428Inp v428OName" data-v428-oname="' + esc(key) + '" value="' + esc(o.name || '') + '" maxlength="24" placeholder="' + esc(tr('optNamePh')) + '" aria-label="' + esc(tr('optNamePh')) + '">' +
          '<input type="number" class="v428Inp v428Pr" data-v428-oprice="' + esc(key) + '" value="' + esc(String(num(o.price))) + '" min="0" step="10" inputmode="numeric" placeholder="' + esc(tr('extraPricePh')) + '" aria-label="' + esc(tr('extraPricePh')) + '">' +
          '<button type="button" class="v428ORm" data-v428-odel="' + esc(key) + '" aria-label="' + esc(tr('del')) + '">✕</button></div>';
      }
      h += '<button type="button" class="v428AddSm" data-v428-oadd="' + esc(g.id) + '">' + esc(tr('addOpt')) + '</button>';
      h += '</div>';
    }
    h += '<button type="button" class="v428AddSm" id="v428GroupAdd" data-v428-gadd="1">' + esc(tr('addGroup')) + '</button>';
    h += '<div class="v428MTtl" style="margin-top:16px">' + esc(tr('menuAssign')) + '</div>';
    var items = flatItems();
    if (!items.length) h += '<div class="v428Empty">' + esc(tr('noItems')) + '</div>';
    for (var m = 0; m < items.length; m++) {
      var it = items[m]; var gids = itemGroupIds(s, it.id);
      h += '<div class="v428Asg"><b>' + esc(it.name) + '</b><div class="v428AsgChips">';
      for (var q = 0; q < s.groups.length; q++) {
        var gg = s.groups[q]; if (!gg) continue;
        var on = gids.indexOf(String(gg.id)) >= 0;
        h += '<button type="button" class="v428Chip' + (on ? ' on' : '') + '" data-v428-assign="' + esc(it.id + '|' + gg.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(gg.name || '') + '</button>';
      }
      h += '</div></div>';
    }
    h += '<div class="v428OptSaveRow"><button type="button" id="v428OptSave" data-v428-optsave="1">' + esc(tr('saveOpt')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function optionGroupsFor(s, itemId) {
    var ids = itemGroupIds(s, itemId); var out = [];
    for (var i = 0; i < ids.length; i++) { var g = groupById(s, ids[i]); if (g) out.push(g); }
    return out;
  }
  function defaultSelFor(groups) {
    var sel = {};
    for (var i = 0; i < groups.length; i++) {
      var g = groups[i]; var opts = g.opts || [];
      if (!g.multi && opts.length) sel[g.id] = [String(opts[0].id)];
      else sel[g.id] = [];
    }
    return sel;
  }

  /* =====================================================================
     ③ 주방 주문 보드
     ===================================================================== */
  function kitchenTabHtml(s) {
    var list = s.tickets.slice();
    var order = { received: 0, cooking: 1, served: 2 };
    list.sort(function (a, b) {
      var oa = order[a.status] != null ? order[a.status] : 1, ob = order[b.status] != null ? order[b.status] : 1;
      if (oa !== ob) return oa - ob;
      return (Number(a.createdAt) || 0) - (Number(b.createdAt) || 0);
    });
    var cnt = { received: 0, cooking: 0, served: 0 };
    for (var c = 0; c < list.length; c++) { if (cnt[list[c].status] != null) cnt[list[c].status]++; }
    var h = '<div id="v428Kitchen">';
    h += '<div class="v428KHead"><b>' + esc(tr('kitchenTitle')) + '</b><button type="button" data-v428-takeaway="1">' + esc(tr('takeawayAdd')) + '</button></div>';
    h += '<div class="v428KSum" id="v428KSum">' + esc(tr('stReceived')) + ' ' + cnt.received + ' · ' + esc(tr('stCooking')) + ' ' + cnt.cooking + ' · ' + esc(tr('stServed')) + ' ' + cnt.served + '</div>';
    h += '<div class="v428KList">';
    if (!list.length) h += '<div class="v428Empty" id="v428KEmpty">' + esc(tr('kitchenEmpty')) + '</div>';
    for (var i = 0; i < list.length; i++) {
      var tk = list[i]; if (!tk) continue;
      var tb = tk.tableId ? tableById(s, tk.tableId) : null;
      var title = tb ? tableLabel(tb) : (tk.tableNo ? tr('tableUnit', { n: tk.tableNo }) : (tr('badgeTakeaway') + ' #' + String(tk.seq || '')));
      h += '<div class="v428Kt" data-v428-ticket="' + esc(tk.id) + '" data-v428-tkstatus="' + esc(tk.status) + '">';
      h += '<div class="v428KtTop"><span class="v428Badge b-' + esc(tk.badge) + '">' + esc(badgeLabel(tk.badge)) + '</span><b>' + esc(title) + '</b><span class="v428Elapsed" data-v428-el="' + esc(tk.id) + '">' + esc(elapsedText(tk)) + '</span></div>';
      h += '<div class="v428KtItems">';
      var its = tk.items || [];
      for (var k = 0; k < its.length; k++) {
        var it = its[k] || {};
        h += '<div class="v428KtIt"><b>' + esc(it.name || '') + '</b><span>×' + esc(String(Math.max(1, num(it.qty) || 1))) + '</span><span>' + esc(money(num(it.price) * Math.max(1, num(it.qty) || 1))) + '</span></div>';
      }
      h += '</div>';
      var ns = nextStatus(tk.status);
      h += '<div class="v428KtFoot"><span class="v428KtStatus st-' + esc(tk.status) + '">' + esc(statusLabel(tk.status)) + '</span><span class="v428KtSum">' + esc(money(ticketTotal(tk))) + '</span>' +
        '<button type="button" class="v428Next' + (ns ? '' : ' done') + '" data-v428-next="' + esc(tk.id) + '"' + (ns ? '' : ' disabled aria-disabled="true"') + '>' + esc(ns ? nextLabel(tk.status) : tr('nextDone')) + '</button></div>';
      h += '</div>';
    }
    h += '</div></div>';
    return h;
  }
  function advanceTicket(tid) {
    var s = state(); var tk = ticketById(s, tid); if (!tk) return false;
    var ns = nextStatus(tk.status); if (!ns) return false;
    tk.status = ns; tk.updatedAt = Date.now(); save(); renderOverlay();
    return true;
  }
  function createTakeaway(itemId, qty) {
    var s = state(); var it = findItem(itemId); if (!it) return false;
    qty = Math.max(1, Math.round(num(qty) || 1));
    var tk = newTicket(s, { badge: 'takeaway', source: 'takeaway', items: [{ itemId: it.id, name: it.name, qty: qty, price: it.price, options: [] }], memo: '' });
    save(); UI.takeaway = false; renderDlg(); renderOverlay(); return tk;
  }

  /* =====================================================================
     ④ QR 주문 · 손님 화면 미리보기
     ===================================================================== */
  function orderUrl(sid, tableNo) {
    return 'https://june-bee-ai.junseongwon544.workers.dev/order?shop=' + encodeURIComponent(String(sid || '')) + '&table=' + encodeURIComponent(String(tableNo || ''));
  }
  function qrTabHtml(s) {
    var list = tablesSorted(s); var cur = null;
    for (var i = 0; i < list.length; i++) if (String(list[i].id) === String(UI.qrTableId)) cur = list[i];
    if (!cur && list.length) { cur = list[0]; UI.qrTableId = String(cur.id); }
    var h = '<div id="v428Qr" class="v428QrWrap">';
    h += '<div class="v428QLab">' + esc(tr('pickTable')) + '</div>';
    h += '<select id="v428QrTable" aria-label="' + esc(tr('pickTable')) + '">';
    for (var k = 0; k < list.length; k++) {
      var t = list[k];
      h += '<option value="' + esc(t.id) + '"' + (cur && t.id === cur.id ? ' selected' : '') + '>' + esc(tableLabel(t) + ' · ' + zoneName(s, t.zoneId)) + '</option>';
    }
    h += '</select>';
    h += '<button type="button" id="v428QrPreview" data-v428-qrprev="1">' + esc(tr('preview')) + '</button>';
    h += '<div class="v428QrBox"><small>' + esc(tr('qrLink')) + '</small><code id="v428QrUrl">' + esc(orderUrl(shopId(), cur ? cur.no : '')) + '</code><button type="button" id="v428QrCopy" data-v428-qrcopy="1">' + esc(tr('copy')) + '</button></div>';
    h += '</div>';
    return h;
  }
  function copyQrUrl() {
    var c = el('v428QrUrl'); var txt = c ? String(c.textContent || '') : '';
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt); } } catch (e0) { }
    try {
      var ta = document.createElement('textarea'); ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
    } catch (e1) { }
    toast(tr('copied'));
  }

  function custLangPills() {
    var names = { ko: '한국어', en: 'English', ja: '日本語', zh: '中文', th: 'ไทย', vi: 'Tiếng Việt', es: 'Español' };
    var h = '';
    for (var i = 0; i < L7.length; i++) {
      var l = L7[i];
      h += '<button type="button" class="v428CLang' + (CUST.lang === l ? ' on' : '') + '" data-v428-clang="' + l + '" aria-pressed="' + (CUST.lang === l ? 'true' : 'false') + '">' + esc(names[l]) + '</button>';
    }
    return h;
  }
  function custTotal() { var s = 0; for (var i = 0; i < CUST.cart.length; i++) s += num(CUST.cart[i].price) * Math.max(1, num(CUST.cart[i].qty) || 1); return s; }
  function custQty() { var n = 0; for (var i = 0; i < CUST.cart.length; i++) n += Math.max(1, num(CUST.cart[i].qty) || 1); return n; }
  function customerOptTotal() {
    if (!CUST.opt) return 0;
    var it = findItem(CUST.opt); if (!it) return 0;
    var s = state(); var gs = optionGroupsFor(s, it.id); var tot = it.price;
    for (var i = 0; i < gs.length; i++) {
      var g = gs[i]; var sel = CUST.optSel[g.id] || [];
      for (var k = 0; k < sel.length; k++) tot += optPriceOf(sel, g.id, sel[k]);
    }
    return tot;
  }
  function customerSelections() {
    var out = [];
    if (!CUST.opt) return out;
    var it = findItem(CUST.opt); if (!it) return out;
    var s = state(); var gs = optionGroupsFor(s, it.id);
    for (var i = 0; i < gs.length; i++) {
      var g = gs[i]; var sel = CUST.optSel[g.id] || [];
      for (var k = 0; k < sel.length; k++) {
        var gid = g.id, oid = sel[k]; var g2 = groupById(s, gid); var oname = '', price = 0;
        for (var q = 0; q < (g2.opts || []).length; q++) if (String(g2.opts[q].id) === String(oid)) { oname = String(g2.opts[q].name || ''); price = num(g2.opts[q].price); }
        out.push({ groupId: String(gid), gname: String(g2.name || ''), oid: String(oid), name: oname, price: price });
      }
    }
    return out;
  }
  function renderCust() {
    var d = ensureCust(); if (!d) return;
    if (!CUST.open) { d.hidden = true; return; }
    var l = CUST.lang || 'ko';
    var s = state(); var t = tableById(s, CUST.tableId);
    var shop = shopObj();
    var sc = null; try { sc = el('v428CBody') ? el('v428CBody').scrollTop : 0; } catch (e0) { }
    var h = '<div class="v428CustCard" role="dialog" aria-modal="true" aria-label="' + esc(trl('custMenu', l)) + '">';
    h += '<div class="v428CustHead"><div class="v428CustShop"><b>' + esc(String(shop.name || '')) + '</b><span>' + esc(t ? tableLabel(t) + ' · ' + zoneName(s, t.zoneId) : '') + '</span></div><button type="button" id="v428CustClose" aria-label="' + esc(trl('close', l)) + '">✕</button></div>';
    h += '<div class="v428CLangs" role="tablist" aria-label="Language">' + custLangPills() + '</div>';
    h += '<div class="v428CBody" id="v428CBody">';
    if (CUST.done) h += '<div class="v428CDone" id="v428CDone">' + esc(trl('orderDone', l)) + '</div>';
    h += '<div class="v428CSecT">' + esc(trl('custMenu', l)) + '</div>';
    var secs = menuSections() || [];
    var any = false;
    for (var i = 0; i < secs.length; i++) {
      var sec = secs[i] || {}; var its = sec.items || []; if (!its.length) continue;
      for (var k = 0; k < its.length; k++) {
        var it = its[k]; if (!it) continue; any = true;
        var id = String(it.id || it.name);
        h += '<button type="button" class="v428CMenu" data-v428-citem="' + esc(id) + '"><b>' + esc(String(it.name || '메뉴')) + '</b><span>' + esc(money(it.quoteOnly ? 0 : num(it.price), String(it.currency || shopCur()))) + '</span></button>';
      }
    }
    if (!any) h += '<div class="v428Empty">' + esc(trl('noItems', l)) + '</div>';
    h += '</div>';
    if (CUST.showCart) {
      h += '<div class="v428CArt" id="v428CArt">';
      if (!CUST.cart.length) h += '<div class="v428CArtEmpty">' + esc(trl('cartEmpty', l)) + '</div>';
      for (var c = 0; c < CUST.cart.length; c++) {
        var ln = CUST.cart[c];
        h += '<div class="v428CArtRow"><b>' + esc(ln.name) + ' ×' + esc(String(ln.qty || 1)) + '</b><span>' + esc(money(num(ln.price) * Math.max(1, num(ln.qty) || 1))) + '</span></div>';
      }
      h += '</div>';
    }
    h += '<div class="v428CBtm"><span class="v428CBtmInfo" id="v428CInfo">' + esc(String(custQty())) + ' · ' + esc(money(custTotal())) + '</span>' +
      '<button type="button" id="v428CCartBtn">' + esc(trl('cart', l)) + '</button>' +
      '<button type="button" id="v428COrder">' + esc(trl('orderNow', l)) + '</button></div>';
    if (CUST.opt) {
      var oit = findItem(CUST.opt);
      if (oit) {
        var gs = optionGroupsFor(s, oit.id);
        h += '<div class="v428COv" id="v428CustOpt"><div class="v428COvHead"><b>' + esc(oit.name) + ' · ' + esc(trl('optSheet', l)) + '</b><button type="button" id="v428CCancel" aria-label="' + esc(trl('close', l)) + '">✕</button></div>';
        for (var gi = 0; gi < gs.length; gi++) {
          var g = gs[gi]; var sel = CUST.optSel[g.id] || [];
          h += '<div class="v428OGrp"><div class="v428OGrpT"><b>' + esc(g.name || '') + '</b>' + (g.required ? '<span>' + esc(trl('required', l)) + '</span>' : '') + (g.multi ? '<span>' + esc(trl('multi', l)) + '</span>' : '') + '</div><div class="v428OOpts">';
          var opts = g.opts || [];
          for (var oi = 0; oi < opts.length; oi++) {
            var o = opts[oi]; var on = sel.indexOf(String(o.id)) >= 0;
            h += '<button type="button" class="v428OptBtn' + (on ? ' on' : '') + '" data-v428-copt="' + esc(g.id + '|' + o.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(String(o.name || '')) + (num(o.price) > 0 ? '<small>+' + esc(comma(o.price)) + '</small>' : '') + '</button>';
          }
          h += '</div></div>';
        }
        h += '<div class="v428CFoot"><span>' + esc(trl('total', l)) + '</span><b id="v428COptTotal">' + esc(money(customerOptTotal())) + '</b><button type="button" id="v428CCancel2">' + esc(trl('cancel', l)) + '</button><button type="button" id="v428CAdd">' + esc(trl('addCart', l)) + '</button></div></div>';
      }
    }
    h += '</div>';
    d.innerHTML = h; d.hidden = false;
    try { if (sc && el('v428CBody')) el('v428CBody').scrollTop = sc; } catch (e1) { }
  }
  function openCustomer(tid) {
    var s = state(); var t = tableById(s, tid); if (!t) return false;
    CUST.open = true; CUST.tableId = String(t.id); CUST.cart = []; CUST.opt = null; CUST.optSel = {}; CUST.showCart = false; CUST.done = false;
    CUST.lang = lang();
    renderCust(); return true;
  }
  function closeCustomer() { CUST.open = false; var d = el('v428Cust'); if (d) d.hidden = true; if (UI.open) renderOverlay(); }
  function custOpenOpt(itemId) {
    var s = state(); var it = findItem(itemId); if (!it) return;
    var gs = optionGroupsFor(s, it.id);
    CUST.opt = String(it.id); CUST.optSel = defaultSelFor(gs); CUST.showCart = false; CUST.done = false;
    renderCust();
  }
  function custToggleOpt(gid, oid) {
    var s = state(); var g = groupById(s, gid); if (!g) return;
    var sel = CUST.optSel[gid] || [];
    if (g.multi) {
      var ix = sel.indexOf(String(oid));
      if (ix >= 0) sel.splice(ix, 1); else sel.push(String(oid));
    } else {
      sel = [String(oid)];
    }
    CUST.optSel[gid] = sel; renderCust();
  }
  function custAdd() {
    if (!CUST.opt) return false;
    var it = findItem(CUST.opt); if (!it) return false;
    var sels = customerSelections();
    var extra = 0; var names = [];
    for (var i = 0; i < sels.length; i++) { extra += num(sels[i].price); names.push(sels[i].name); }
    if (it.raw && it.raw.quoteOnly) { toast(tr('noItems')); return false; }
    var price = it.price + extra;
    var sig = it.id + '#' + (function () { var a = []; for (var k = 0; k < sels.length; k++) a.push(sels[k].groupId + ':' + sels[k].oid); return a.join(','); })();
    var nm = it.name + (names.length ? (' · ' + names.join('/')) : '');
    var found = null;
    for (var c = 0; c < CUST.cart.length; c++) if (CUST.cart[c].sig === sig && num(CUST.cart[c].price) === price) { found = CUST.cart[c]; break; }
    if (found) found.qty = Math.max(1, num(found.qty) || 1) + 1;
    else CUST.cart.push({ sig: sig, itemId: it.id, name: nm, baseName: it.name, price: price, qty: 1, options: sels });
    CUST.opt = null; CUST.optSel = {}; CUST.showCart = true; CUST.done = false;
    renderCust(); return true;
  }
  function custOrder() {
    if (!CUST.cart.length) { toast(trl('cartEmpty', CUST.lang)); return false; }
    var s = state(); var t = tableById(s, CUST.tableId);
    var items = [];
    for (var i = 0; i < CUST.cart.length; i++) {
      var c = CUST.cart[i];
      items.push({ itemId: String(c.itemId || ''), name: String(c.name || ''), qty: Math.max(1, num(c.qty) || 1), price: num(c.price), options: c.options || [] });
    }
    var tk = null;
    if (t) {
      tk = activeTicket(s, t);
      if (tk) {
        tk.items = (tk.items || []).concat(items); tk.updatedAt = Date.now();
        if (tk.status === 'served') tk.status = 'received';
      } else {
        tk = newTicket(s, { tableId: t.id, tableNo: t.no, badge: t.status === 'reserved' ? 'reserve' : 'walkin', source: 'qr', items: items });
        t.ticketId = tk.id;
      }
      t.status = 'busy';
      if (s.posTableId === t.id) { /* keep */ }
    } else {
      tk = newTicket(s, { badge: 'takeaway', source: 'qr', items: items });
    }
    save();
    CUST.cart = []; CUST.opt = null; CUST.optSel = {}; CUST.showCart = false; CUST.done = true;
    renderCust(); if (UI.open) renderOverlay();
    return true;
  }

  /* =====================================================================
     간편 POS 연동 — 메뉴 타일 옵션 시트 · 테이블 선택 · 주방 접수
     ===================================================================== */
  function posTableFromState(s) {
    if (!s) return null;
    if (s.posTableId) { var t = tableById(s, s.posTableId); if (t) return t; }
    return null;
  }
  function enhancePos() {
    var pos = el('v417Pos'); if (!pos) return;
    if (!isRest()) {
      var ob = el('v428PosOpen'); if (ob && ob.parentNode) ob.parentNode.removeChild(ob);
      var bb = el('v428PosBar'); if (bb && bb.parentNode) bb.parentNode.removeChild(bb);
      return;
    }
    var head = qs('.v417PosHead', pos);
    if (head && !el('v428PosOpen')) {
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v428PosOpen'; b.className = 'v428PosOpen';
      b.textContent = tr('posBtn'); b.setAttribute('aria-label', tr('appTitle'));
      var close = el('v417PosClose');
      if (close && close.parentNode === head) head.insertBefore(b, close); else head.appendChild(b);
    } else if (el('v428PosOpen')) {
      var ob2 = el('v428PosOpen'); if (ob2.textContent !== tr('posBtn')) ob2.textContent = tr('posBtn');
    }
    var cart = el('v419PosCart'); if (!cart) return;
    var s = state();
    var selId = s.posTableId || '';
    var optsHtml = '<option value="">' + esc(tr('noTable')) + '</option>';
    var list = tablesSorted(s);
    for (var i = 0; i < list.length; i++) {
      var t = list[i];
      optsHtml += '<option value="' + esc(t.id) + '"' + (String(t.id) === String(selId) ? ' selected' : '') + '>' + esc(tableLabel(t)) + '</option>';
    }
    var sig = optsHtml + '|' + selId + '|' + lang();
    var bar = el('v428PosBar');
    if (!bar) {
      bar = document.createElement('div'); bar.id = 'v428PosBar'; bar.className = 'v428PosBar';
      cart.insertBefore(bar, cart.firstChild);
      bar.innerHTML = '<span class="v428PosLab">' + esc(tr('table')) + '</span><select id="v428PosTable" aria-label="' + esc(tr('table')) + '">' + optsHtml + '</select><button type="button" id="v428PosKitchen">' + esc(tr('sendKitchen')) + '</button>';
      bar.setAttribute('data-sig', sig);
    } else {
      if (cart.firstChild !== bar) cart.insertBefore(bar, cart.firstChild);
      if (bar.getAttribute('data-sig') !== sig) {
        var sb = el('v428PosTable');
        if (!sb || document.activeElement !== sb) {
          bar.innerHTML = '<span class="v428PosLab">' + esc(tr('table')) + '</span><select id="v428PosTable" aria-label="' + esc(tr('table')) + '">' + optsHtml + '</select><button type="button" id="v428PosKitchen">' + esc(tr('sendKitchen')) + '</button>';
          bar.setAttribute('data-sig', sig);
        }
      }
    }
  }

  function openOptSheet(itemId, secId) {
    if (!isRest()) return false;
    var it = findItem(itemId); if (!it) return false;
    var s = state(); var gs = optionGroupsFor(s, it.id);
    if (!gs.length) {
      addLineToCart({ kind: 'item', id: it.id, itemId: it.id, name: it.name, baseName: it.name, price: it.price, qty: 1, sectionId: String(secId || it.sectionId || ''), options: [] });
      toast(tr('addCart') + ' · ' + it.name);
      return true;
    }
    OPT.open = true; OPT.itemId = String(it.id); OPT.secId = String(secId || it.sectionId || '');
    OPT.sel = defaultSelFor(gs);
    renderOptSheet(); return true;
  }
  function closeOptSheet() { OPT.open = false; OPT.itemId = ''; var d = el('v428OptSheet'); if (d) d.hidden = true; }
  function optSheetTotal() {
    var it = findItem(OPT.itemId); if (!it) return 0;
    var s = state(); var gs = optionGroupsFor(s, it.id); var tot = it.price;
    for (var i = 0; i < gs.length; i++) {
      var g = gs[i]; var sel = OPT.sel[g.id] || [];
      for (var k = 0; k < sel.length; k++) tot += optPriceOf(sel, g.id, sel[k]);
    }
    return tot;
  }
  function renderOptSheet() {
    var d = ensureOpt(); if (!d) return;
    if (!OPT.open) { d.hidden = true; return; }
    var it = findItem(OPT.itemId); if (!it) { closeOptSheet(); return; }
    var s = state(); var gs = optionGroupsFor(s, it.id);
    var h = '<div class="v428OptCard" role="dialog" aria-modal="true" aria-label="' + esc(tr('optSheet')) + '">';
    h += '<div class="v428OptHead"><b>' + esc(it.name) + '</b><span class="v428OptBase">' + esc(money(it.price)) + '</span><button type="button" class="v428OptX" id="v428OptX" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    h += '<div class="v428OptBody">';
    for (var gi = 0; gi < gs.length; gi++) {
      var g = gs[gi]; var sel = OPT.sel[g.id] || [];
      h += '<div class="v428OGrp"><div class="v428OGrpT"><b>' + esc(g.name || '') + '</b>' + (g.required ? '<span>' + esc(tr('required')) + '</span>' : '') + (g.multi ? '<span>' + esc(tr('multi')) + '</span>' : '') + '</div><div class="v428OOpts">';
      var opts = g.opts || [];
      for (var oi = 0; oi < opts.length; oi++) {
        var o = opts[oi]; var on = sel.indexOf(String(o.id)) >= 0;
        h += '<button type="button" class="v428OptBtn' + (on ? ' on' : '') + '" data-v428-opt="' + esc(g.id + '|' + o.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(String(o.name || '')) + (num(o.price) > 0 ? '<small>+' + esc(comma(o.price)) + '</small>' : '') + '</button>';
      }
      h += '</div></div>';
    }
    h += '</div>';
    h += '<div class="v428OptFoot"><span class="v428TotLab">' + esc(tr('total')) + '</span><b id="v428OptTotal">' + esc(money(optSheetTotal())) + '</b>' +
      '<button type="button" id="v428OptCancel">' + esc(tr('cancel')) + '</button><button type="button" id="v428OptAdd">' + esc(tr('addCart')) + '</button></div>';
    h += '</div>';
    d.innerHTML = h; d.hidden = false;
  }
  function optToggle(gid, oid) {
    var s = state(); var g = groupById(s, gid); if (!g) return;
    var sel = OPT.sel[gid] || [];
    if (g.multi) {
      var ix = sel.indexOf(String(oid));
      if (ix >= 0) sel.splice(ix, 1); else sel.push(String(oid));
    } else sel = [String(oid)];
    OPT.sel[gid] = sel; renderOptSheet();
  }
  function optSelections() {
    var out = [];
    var it = findItem(OPT.itemId); if (!it) return out;
    var s = state(); var gs = optionGroupsFor(s, it.id);
    for (var i = 0; i < gs.length; i++) {
      var g = gs[i]; var sel = OPT.sel[g.id] || [];
      for (var k = 0; k < sel.length; k++) {
        var g2 = groupById(s, g.id); var oname = '', price = 0;
        for (var q = 0; q < (g2.opts || []).length; q++) if (String(g2.opts[q].id) === String(sel[k])) { oname = String(g2.opts[q].name || ''); price = num(g2.opts[q].price); }
        out.push({ groupId: String(g.id), gname: String(g2.name || ''), oid: String(sel[k]), name: oname, price: price });
      }
    }
    return out;
  }
  function addLineToCart(line) {
    var u = U417(); if (!u || !u.pos || !u.pos.cart) return false;
    var c = u.pos.cart();
    if (!c.lines) c.lines = [];
    var found = null;
    for (var i = 0; i < c.lines.length; i++) {
      if (String(c.lines[i].id) === String(line.id) && num(c.lines[i].price) === num(line.price)) { found = c.lines[i]; break; }
    }
    if (found) found.qty = (num(found.qty) || 1) + (num(line.qty) || 1);
    else c.lines.push(line);
    try { if (typeof u.renderPos === 'function') u.renderPos(true); } catch (e0) { }
    enhancePos();
    return true;
  }
  function optConfirm() {
    var it = findItem(OPT.itemId); if (!it) return false;
    var sels = optSelections(); var extra = 0; var names = []; var sigParts = [];
    for (var i = 0; i < sels.length; i++) { extra += num(sels[i].price); names.push(sels[i].name); sigParts.push(sels[i].groupId + ':' + sels[i].oid); }
    var price = it.price + extra;
    var lineId = it.id + (sigParts.length ? ('#' + sigParts.join(',')) : '');
    var nm = it.name + (names.length ? (' · ' + names.join('/')) : '');
    addLineToCart({ kind: 'item', id: lineId, itemId: it.id, name: nm, baseName: it.name, price: price, qty: 1, sectionId: OPT.secId || it.sectionId || '', options: sels });
    closeOptSheet();
    toast(tr('addCart') + ' · ' + nm);
    return true;
  }
  function cartLineToItem(L) {
    return { itemId: String(L.itemId || L.id || ''), name: String(L.name || '메뉴'), qty: Math.max(1, num(L.qty) || 1), price: num(L.price), options: L.options || [] };
  }
  function sendKitchen() {
    var u = U417(); var c = (u && u.pos && u.pos.cart) ? u.pos.cart() : null;
    if (!c || !c.lines || !c.lines.length) { toast(tr('noItemsInCart')); return false; }
    var s = state(); var t = posTableFromState(s);
    var items = []; for (var i = 0; i < c.lines.length; i++) items.push(cartLineToItem(c.lines[i]));
    if (t) {
      var tk = activeTicket(s, t); var baseItems = [];
      if (tk) {
        if (c.__v428Tk === tk.id && c.__v428Base) baseItems = c.__v428Base;
        else { baseItems = (tk.items || []).slice(); c.__v428Tk = tk.id; c.__v428Base = baseItems; }
        tk.items = baseItems.concat(items); tk.updatedAt = Date.now();
        if (tk.status === 'served') tk.status = 'received';
      } else {
        tk = newTicket(s, { tableId: t.id, tableNo: t.no, badge: t.status === 'reserved' ? 'reserve' : 'walkin', source: 'pos', items: items, memo: String(c.memo || '') });
        t.ticketId = tk.id; c.__v428Tk = tk.id; c.__v428Base = [];
      }
      t.status = 'busy';
      if (trimStr(c.memo)) { tk.memo = trimStr(c.memo); if (!trimStr(t.memo)) t.memo = trimStr(c.memo); }
    } else {
      var tk2 = newTicket(s, { badge: 'takeaway', source: 'takeaway', items: items, memo: String(c.memo || '') });
      c.__v428Tk = tk2.id; c.__v428Base = [];
    }
    save(); if (UI.open) renderOverlay(); toast(tr('kitchenSent'));
    return true;
  }

  /* =====================================================================
     오버레이 · 다이얼로그 렌더
     ===================================================================== */
  function renderOverlay() {
    var d = ensureOverlay(); if (!d) return;
    if (!UI.open) { d.hidden = true; return; }
    var s = state();
    var shopName = '';
    try { shopName = String(shopObj().name || ''); } catch (e0) { }
    var prevScroll = 0;
    try { prevScroll = el('v428Body') ? el('v428Body').scrollTop : 0; } catch (e1) { }
    var tab = UI.tab; if (['hall', 'kitchen', 'menu', 'qr'].indexOf(tab) < 0) tab = 'hall';
    var kb = kitchenPendingCount(s);
    var h = '<div class="v428Card" id="v428Card" role="dialog" aria-modal="true" aria-label="' + esc(tr('appTitle')) + '">';
    h += '<div class="v428Head"><b>' + esc(tr('appTitle')) + '</b><span id="v428ShopName">' + esc(shopName) + '</span><button type="button" class="v428X" id="v428Close" aria-label="' + esc(tr('close')) + '">✕</button></div>';
    h += '<div class="v428Tabs" role="tablist">' +
      '<button type="button" class="v428Tab' + (tab === 'hall' ? ' on' : '') + '" data-v428-tab="hall" role="tab" aria-selected="' + (tab === 'hall' ? 'true' : 'false') + '">' + esc(tr('tabHall')) + '</button>' +
      '<button type="button" class="v428Tab' + (tab === 'kitchen' ? ' on' : '') + '" data-v428-tab="kitchen" role="tab" aria-selected="' + (tab === 'kitchen' ? 'true' : 'false') + '">' + esc(tr('tabKitchen')) + (kb > 0 ? '<em id="v428KBadge">' + esc(String(kb)) + '</em>' : '') + '</button>' +
      '<button type="button" class="v428Tab' + (tab === 'menu' ? ' on' : '') + '" data-v428-tab="menu" role="tab" aria-selected="' + (tab === 'menu' ? 'true' : 'false') + '">' + esc(tr('tabMenu')) + '</button>' +
      '<button type="button" class="v428Tab' + (tab === 'qr' ? ' on' : '') + '" data-v428-tab="qr" role="tab" aria-selected="' + (tab === 'qr' ? 'true' : 'false') + '">' + esc(tr('tabQr')) + '</button>' +
      '</div>';
    h += '<div class="v428Body" id="v428Body">';
    if (tab === 'hall') h += hallHtml(s);
    else if (tab === 'kitchen') h += kitchenTabHtml(s);
    else if (tab === 'menu') h += menuTabHtml(s);
    else h += qrTabHtml(s);
    h += '</div>';
    if (UI.sheetTable && tab === 'hall') { var st = tableById(s, UI.sheetTable); if (st) h += tableSheetHtml(s, st); else UI.sheetTable = ''; }
    h += '</div>';
    d.innerHTML = h; d.hidden = false;
    if (UI.lastTab === tab) { try { if (el('v428Body')) el('v428Body').scrollTop = prevScroll; } catch (e2) { } }
    UI.lastTab = tab;
  }
  function renderDlg() {
    var d = ensureDlg(); if (!d) return;
    var s = state(); var h = '';
    if (UI.tmenu) {
      var t = tableById(s, UI.tmenu);
      if (!t) { UI.tmenu = ''; d.hidden = true; d.innerHTML = ''; return; }
      h = '<div class="v428DlgCard" id="v428TableMenu" role="dialog" aria-modal="true" aria-label="' + esc(tableLabel(t)) + '">' +
        '<b>' + esc(tableLabel(t)) + ' · ' + esc(zoneName(s, t.zoneId)) + '</b>' +
        '<button type="button" class="v428TMenuRow" data-v428-tmenu="rename">' + esc(tr('rename')) + '</button>' +
        '<button type="button" class="v428TMenuRow" data-v428-tmenu="seats">' + esc(tr('setSeats')) + '</button>' +
        '<button type="button" class="v428TMenuRow danger" data-v428-tmenu="del">' + esc(tr('del')) + '</button>' +
        '<button type="button" class="v428TMenuRow" data-v428-tmenu="cancel">' + esc(tr('cancel')) + '</button>' +
        '</div>';
    } else if (UI.input) {
      var tt = tableById(s, UI.input.tableId);
      var isSeats = UI.input.mode === 'seats';
      var val = isSeats ? String(tt ? tt.seats : 4) : String(tt ? (tt.name || '') : '');
      h = '<div class="v428DlgCard" id="v428Input" role="dialog" aria-modal="true" aria-label="' + esc(isSeats ? tr('setSeats') : tr('rename')) + '">' +
        '<b>' + esc(isSeats ? tr('setSeats') : tr('rename')) + ' · ' + esc(tt ? tableLabel(tt) : '') + '</b>' +
        '<input type="' + (isSeats ? 'number' : 'text') + '" id="v428InputVal" value="' + esc(val) + '"' + (isSeats ? ' min="1" max="30" inputmode="numeric"' : ' maxlength="20"') + ' aria-label="' + esc(isSeats ? tr('seatsLabel') : tr('nameLabel')) + '">' +
        '<div class="v428DlgActs"><button type="button" id="v428InputCancel" data-v428-inputcancel="1">' + esc(tr('cancel')) + '</button><button type="button" class="pri" id="v428InputSave" data-v428-inputsave="1">' + esc(tr('save')) + '</button></div></div>';
    } else if (UI.confirm) {
      var cf = UI.confirm;
      var ctext = cf.kind === 'delTable' ? tr('delConfirm') : String(cf.text || '');
      h = '<div class="v428DlgCard" id="v428Confirm" role="dialog" aria-modal="true" aria-label="' + esc(ctext) + '">' +
        '<b>' + esc(ctext) + '</b>' +
        '<div class="v428DlgActs"><button type="button" id="v428ConfirmCancel" data-v428-confirmcancel="1">' + esc(tr('cancel')) + '</button><button type="button" class="danger" id="v428ConfirmOk" data-v428-confirmok="1">' + esc(tr('del')) + '</button></div></div>';
    } else if (UI.takeaway) {
      var items = flatItems();
      h = '<div class="v428DlgCard" id="v428Takeaway" role="dialog" aria-modal="true" aria-label="' + esc(tr('takeawayTitle')) + '">' +
        '<b>' + esc(tr('takeawayTitle')) + '</b>' +
        '<select id="v428TkItem" aria-label="' + esc(tr('takeawayTitle')) + '">';
      for (var i = 0; i < items.length; i++) h += '<option value="' + esc(items[i].id) + '">' + esc(items[i].name + ' · ' + money(items[i].price, items[i].currency || shopCur())) + '</option>';
      h += '</select>' +
        '<input type="number" id="v428TkQty" value="1" min="1" max="99" inputmode="numeric" placeholder="' + esc(tr('qty')) + '" aria-label="' + esc(tr('qty')) + '">' +
        '<div class="v428DlgActs"><button type="button" id="v428TkCancel" data-v428-tkcancel="1">' + esc(tr('cancel')) + '</button><button type="button" class="pri" id="v428TkSave" data-v428-tksave="1">' + esc(tr('order')) + '</button></div></div>';
    }
    if (!h) { d.hidden = true; d.innerHTML = ''; return; }
    d.innerHTML = h; d.hidden = false;
  }

  /* =====================================================================
     열기/닫기/탭
     ===================================================================== */
  function openOverlay(tab) {
    if (!isRest()) return false;
    UI.open = true;
    if (tab && ['hall', 'kitchen', 'menu', 'qr'].indexOf(tab) >= 0) UI.tab = tab;
    try { ensureOverlay(); } catch (e0) { }
    renderOverlay(); return true;
  }
  function closeOverlay() {
    UI.open = false; UI.sheetTable = ''; UI.tmenu = ''; UI.input = null; UI.confirm = null; UI.takeaway = false; UI.zoneAdd = false; MOVE = null;
    var d = el('v428Rest'); if (d) d.hidden = true;
    renderDlg();
  }
  function setTab(tab) {
    if (['hall', 'kitchen', 'menu', 'qr'].indexOf(tab) < 0) return false;
    UI.tab = tab; UI.sheetTable = ''; UI.tmenu = ''; MOVE = null;
    renderDlg(); renderOverlay(); return true;
  }

  /* =====================================================================
     이벤트 — window 캡처 (v417 document 캡처보다 먼저)
     ===================================================================== */
  function stopEv(ev) { try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e) { } }

  function onWinClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;

      /* ---- 손님 QR 화면 ---- */
      if (tg.closest('#v428Cust')) {
        if (tg.closest('#v428CustClose')) { stopEv(ev); closeCustomer(); return; }
        var lp = tg.closest('[data-v428-clang]');
        if (lp) { stopEv(ev); CUST.lang = String(lp.getAttribute('data-v428-clang') || 'ko'); renderCust(); return; }
        var cit = tg.closest('[data-v428-citem]');
        if (cit) { stopEv(ev); custOpenOpt(cit.getAttribute('data-v428-citem')); return; }
        var co = tg.closest('[data-v428-copt]');
        if (co) { stopEv(ev); var pv = String(co.getAttribute('data-v428-copt') || '').split('|'); custToggleOpt(pv[0], pv[1]); return; }
        if (tg.closest('#v428CAdd')) { stopEv(ev); custAdd(); return; }
        if (tg.closest('#v428CCancel') || tg.closest('#v428CCancel2')) { stopEv(ev); CUST.opt = null; CUST.optSel = {}; renderCust(); return; }
        if (tg.closest('#v428CCartBtn')) { stopEv(ev); CUST.showCart = !CUST.showCart; renderCust(); return; }
        if (tg.closest('#v428COrder')) { stopEv(ev); custOrder(); return; }
        return;
      }

      /* ---- POS 옵션 시트 ---- */
      if (tg.closest('#v428OptSheet')) {
        if (tg.closest('#v428OptX') || tg.closest('#v428OptCancel')) { stopEv(ev); closeOptSheet(); return; }
        var ob = tg.closest('[data-v428-opt]');
        if (ob) { stopEv(ev); var ov = String(ob.getAttribute('data-v428-opt') || '').split('|'); optToggle(ov[0], ov[1]); return; }
        if (tg.closest('#v428OptAdd')) { stopEv(ev); optConfirm(); return; }
        if (tg.id === 'v428OptSheet') { stopEv(ev); closeOptSheet(); return; }
        stopEv(ev); return;
      }

      /* ---- 다이얼로그 ---- */
      if (tg.closest('#v428Dlg')) {
        if (tg.closest('[data-v428-tmenu]')) {
          stopEv(ev);
          var act = String(tg.closest('[data-v428-tmenu]').getAttribute('data-v428-tmenu') || '');
          var tid = UI.tmenu;
          if (act === 'rename') { UI.tmenu = ''; UI.input = { mode: 'rename', tableId: tid }; renderDlg(); }
          else if (act === 'seats') { UI.tmenu = ''; UI.input = { mode: 'seats', tableId: tid }; renderDlg(); }
          else if (act === 'del') { UI.tmenu = ''; UI.confirm = { kind: 'delTable', tableId: tid }; renderDlg(); }
          else { UI.tmenu = ''; renderDlg(); }
          return;
        }
        if (tg.closest('#v428InputSave')) {
          stopEv(ev);
          var inp = el('v428InputVal'); var val = inp ? String(inp.value || '') : '';
          var s1 = state(); var t1 = UI.input ? tableById(s1, UI.input.tableId) : null;
          if (t1 && UI.input) {
            if (UI.input.mode === 'seats') { var nn = Math.round(num(val)); if (nn < 1) nn = 1; if (nn > 30) nn = 30; t1.seats = nn; }
            else { t1.name = trimStr(val).slice(0, 20); }
            save();
          }
          UI.input = null; renderDlg(); renderOverlay(); return;
        }
        if (tg.closest('#v428InputCancel') || tg.id === 'v428Dlg') { stopEv(ev); UI.input = null; UI.tmenu = ''; UI.confirm = null; UI.takeaway = false; renderDlg(); return; }
        if (tg.closest('#v428ConfirmOk')) {
          stopEv(ev);
          var cf = UI.confirm; UI.confirm = null;
          if (cf && cf.kind === 'delTable') {
            var s2 = state(); var keepT = []; var delId = String(cf.tableId || '');
            for (var i = 0; i < s2.tables.length; i++) if (String(s2.tables[i].id) !== delId) keepT.push(s2.tables[i]);
            s2.tables = keepT;
            var keepK = []; for (var k = 0; k < s2.tickets.length; k++) if (String(s2.tickets[k].tableId || '') !== delId) keepK.push(s2.tickets[k]);
            s2.tickets = keepK;
            if (String(s2.posTableId) === delId) s2.posTableId = '';
            if (String(UI.sheetTable) === delId) UI.sheetTable = '';
            save();
          }
          renderDlg(); renderOverlay(); return;
        }
        if (tg.closest('#v428ConfirmCancel')) { stopEv(ev); UI.confirm = null; renderDlg(); return; }
        if (tg.closest('#v428TkSave')) {
          stopEv(ev);
          var isel = el('v428TkItem'); var qin = el('v428TkQty');
          var iid = isel ? String(isel.value || '') : ''; var qv = qin ? num(qin.value) : 1;
          UI.takeaway = false; createTakeaway(iid, qv); return;
        }
        if (tg.closest('#v428TkCancel')) { stopEv(ev); UI.takeaway = false; renderDlg(); return; }
        stopEv(ev); return;
      }

      /* ---- 레스토랑 오버레이 ---- */
      if (tg.closest('#v428Rest')) {
        if (tg.closest('#v428Close')) { stopEv(ev); closeOverlay(); return; }
        /* v439 공통 내비게이션·저장 바 */
        var ovb9 = tg.closest('[data-v439-ovback]'); if (ovb9) { stopEv(ev); try { window.jb439.overlay.act('back', 'rest'); } catch (e439a) { } return; }
        var ovc9 = tg.closest('[data-v439-ovclose]'); if (ovc9) { stopEv(ev); try { window.jb439.overlay.act('close', 'rest'); } catch (e439b) { } return; }
        var ovs9 = tg.closest('[data-v439-ovsave]'); if (ovs9) { stopEv(ev); try { window.jb439.overlay.act('save', 'rest'); } catch (e439c) { } return; }
        var tb = tg.closest('[data-v428-tab]');
        if (tb) { stopEv(ev); setTab(String(tb.getAttribute('data-v428-tab') || 'hall')); return; }
        var zc = tg.closest('[data-v428-zone]');
        if (zc) { stopEv(ev); var s3 = state(); s3.curZone = String(zc.getAttribute('data-v428-zone') || ''); save(); UI.sheetTable = ''; UI.zoneAdd = false; renderOverlay(); return; }
        if (tg.closest('[data-v428-zoneadd]')) { stopEv(ev); UI.zoneAdd = !UI.zoneAdd; renderOverlay(); return; }
        if (tg.closest('[data-v428-zoneok]')) {
          stopEv(ev);
          var zin = el('v428ZoneName'); var znm = trimStr(zin ? zin.value : '').slice(0, 20);
          var s4 = state();
          if (!znm) znm = tr('zoneDefault') + ' ' + (s4.zones.length + 1);
          var zid = uid('z');
          s4.zones.push({ id: zid, name: znm }); s4.curZone = zid; save(); UI.zoneAdd = false; renderOverlay(); return;
        }
        if (tg.closest('[data-v428-addtable]')) { stopEv(ev); addTable(); return; }
        var tile = tg.closest('[data-v428-table]');
        if (tile) {
          stopEv(ev);
          var id = String(tile.getAttribute('data-v428-table') || '');
          if (MOVE) { combineTables(MOVE.mode, MOVE.fromId, id); return; }
          openTableSheet(id); return;
        }
        if (tg.closest('#v428SheetClose')) { stopEv(ev); UI.sheetTable = ''; renderOverlay(); return; }
        if (tg.closest('#v428TableSheetOv') && !tg.closest('#v428TableSheet')) { stopEv(ev); UI.sheetTable = ''; renderOverlay(); return; }
        var ssb = tg.closest('[data-v428-setst]');
        if (ssb) { stopEv(ev); setTableStatus(UI.sheetTable, String(ssb.getAttribute('data-v428-setst') || 'empty')); return; }
        if (tg.closest('[data-v428-posorder]')) {
          stopEv(ev);
          var s5 = state(); var t5 = tableById(s5, UI.sheetTable);
          if (t5) {
            s5.posTableId = t5.id; save();
            UI.sheetTable = ''; closeOverlay();
            try { var u = U417(); if (u && typeof u.posShow === 'function') u.posShow(true); } catch (eP) { }
            enhancePos();
          }
          return;
        }
        if (tg.closest('[data-v428-move]')) { stopEv(ev); MOVE = { mode: 'move', fromId: UI.sheetTable }; UI.sheetTable = ''; renderOverlay(); return; }
        if (tg.closest('[data-v428-merge]')) { stopEv(ev); MOVE = { mode: 'merge', fromId: UI.sheetTable }; UI.sheetTable = ''; renderOverlay(); return; }
        if (tg.closest('[data-v428-movecancel]')) { stopEv(ev); MOVE = null; renderOverlay(); return; }
        var nx = tg.closest('[data-v428-next]');
        if (nx) { stopEv(ev); advanceTicket(String(nx.getAttribute('data-v428-next') || '')); return; }
        if (tg.closest('[data-v428-takeaway]')) { stopEv(ev); UI.takeaway = true; UI.tmenu = ''; UI.input = null; UI.confirm = null; renderDlg(); return; }
        var gadd = tg.closest('[data-v428-gadd]');
        if (gadd) { stopEv(ev); var s6 = state(); s6.groups.push({ id: uid('g'), name: tr('newGroup'), required: false, multi: false, opts: [{ id: uid('o'), name: tr('newOption'), price: 0 }] }); save(); renderOverlay(); return; }
        var gdel = tg.closest('[data-v428-gdel]');
        if (gdel) {
          stopEv(ev);
          var gidD = String(gdel.getAttribute('data-v428-gdel') || ''); var s7 = state(); var ng = [];
          for (var a = 0; a < s7.groups.length; a++) if (s7.groups[a] && String(s7.groups[a].id) !== gidD) ng.push(s7.groups[a]);
          s7.groups = ng;
          for (var key in s7.itemGroups) {
            if (!Object.prototype.hasOwnProperty.call(s7.itemGroups, key)) continue;
            if (Object.prototype.toString.call(s7.itemGroups[key]) !== '[object Array]') continue;
            var narr = []; for (var b = 0; b < s7.itemGroups[key].length; b++) if (String(s7.itemGroups[key][b]) !== gidD) narr.push(s7.itemGroups[key][b]);
            s7.itemGroups[key] = narr;
          }
          save(); renderOverlay(); return;
        }
        var greq = tg.closest('[data-v428-greq]');
        if (greq) { stopEv(ev); var s8 = state(); var g8 = groupById(s8, greq.getAttribute('data-v428-greq')); if (g8) { g8.required = !g8.required; save(); renderOverlay(); } return; }
        var gmul = tg.closest('[data-v428-gmulti]');
        if (gmul) { stopEv(ev); var s9 = state(); var g9 = groupById(s9, gmul.getAttribute('data-v428-gmulti')); if (g9) { g9.multi = !g9.multi; save(); renderOverlay(); } return; }
        var oadd = tg.closest('[data-v428-oadd]');
        if (oadd) { stopEv(ev); var s10 = state(); var g10 = groupById(s10, oadd.getAttribute('data-v428-oadd')); if (g10) { if (!g10.opts) g10.opts = []; g10.opts.push({ id: uid('o'), name: tr('newOption'), price: 0 }); save(); renderOverlay(); } return; }
        var odel = tg.closest('[data-v428-odel]');
        if (odel) {
          stopEv(ev);
          var pk = String(odel.getAttribute('data-v428-odel') || '').split('|'); var s11 = state(); var g11 = groupById(s11, pk[0]);
          if (g11 && g11.opts) { var no = []; for (var c = 0; c < g11.opts.length; c++) if (String(g11.opts[c].id) !== String(pk[1])) no.push(g11.opts[c]); g11.opts = no; save(); renderOverlay(); }
          return;
        }
        var asg = tg.closest('[data-v428-assign]');
        if (asg) {
          stopEv(ev);
          var ap = String(asg.getAttribute('data-v428-assign') || '').split('|'); var s12 = state();
          var cur = itemGroupIds(s12, ap[0]).slice(); var ix = cur.indexOf(String(ap[1]));
          if (ix >= 0) cur.splice(ix, 1); else cur.push(String(ap[1]));
          s12.itemGroups[String(ap[0])] = cur; save(); renderOverlay(); return;
        }
        if (tg.closest('#v428OptSave')) { stopEv(ev); save(); toast(tr('saved')); return; }
        if (tg.closest('#v428QrPreview')) { stopEv(ev); var s13 = state(); var qid = UI.qrTableId; if (!qid) { var l0 = tablesSorted(s13); if (l0.length) qid = l0[0].id; } if (qid) openCustomer(qid); return; }
        if (tg.closest('#v428QrCopy')) { stopEv(ev); copyQrUrl(); return; }
        stopEv(ev); return;
      }

      /* ---- POS 바 · 런처 ---- */
      if (tg.closest('#v428PosBar')) {
        if (tg.closest('#v428PosKitchen')) { stopEv(ev); sendKitchen(); return; }
        try { ev.stopPropagation(); } catch (ePS) { }
        return;
      }
      if (tg.closest('#v428PosOpen')) { stopEv(ev); openOverlay('hall'); return; }

      /* ---- 간편 POS 메뉴 타일 → 옵션 선택 시트 ---- */
      if (isRest()) {
        var pt = tg.closest('#v417Pos .v419Tile');
        if (pt) {
          var iid = String(pt.getAttribute('data-v419-tile') || '');
          var psec = String(pt.getAttribute('data-v419-sec') || '');
          if (iid && findItem(iid)) { stopEv(ev); openOptSheet(iid, psec); return; }
        }
      }
    } catch (e) { }
  }

  function onWinInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var s = state();
      if (tg.id === 'v428TableMemo') {
        var t = tableById(s, UI.sheetTable); if (t) { t.memo = String(tg.value || '').slice(0, 80); save(); }
        return;
      }
      var gname = tg.getAttribute('data-v428-gname');
      if (gname) { var g = groupById(s, gname); if (g) { g.name = String(tg.value || '').slice(0, 24); save(); } return; }
      var oname = tg.getAttribute('data-v428-oname');
      if (oname) {
        var p1 = String(oname).split('|'); var g1 = groupById(s, p1[0]);
        if (g1 && g1.opts) for (var i = 0; i < g1.opts.length; i++) if (String(g1.opts[i].id) === String(p1[1])) { g1.opts[i].name = String(tg.value || '').slice(0, 24); save(); break; }
        return;
      }
      var oprice = tg.getAttribute('data-v428-oprice');
      if (oprice) {
        var p2 = String(oprice).split('|'); var g2 = groupById(s, p2[0]);
        if (g2 && g2.opts) for (var k = 0; k < g2.opts.length; k++) if (String(g2.opts[k].id) === String(p2[1])) { var v = Math.round(num(tg.value)); if (v < 0) v = 0; g2.opts[k].price = v; save(); break; }
        return;
      }
    } catch (e) { }
  }
  function onWinChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      if (tg.id === 'v428PosTable') {
        var s = state(); s.posTableId = String(tg.value || ''); save();
        var bar = el('v428PosBar'); if (bar) bar.setAttribute('data-sig', '');
        enhancePos(); return;
      }
      if (tg.id === 'v428QrTable') {
        UI.qrTableId = String(tg.value || ''); var s2 = state(); var t = tableById(s2, UI.qrTableId);
        var u = el('v428QrUrl'); if (u) u.textContent = orderUrl(shopId(), t ? t.no : '');
        return;
      }
      if (tg.id === 'v428TableMemo') {
        var s3 = state(); var tt = tableById(s3, UI.sheetTable); if (tt) { tt.memo = String(tg.value || '').slice(0, 80); save(); }
        return;
      }
    } catch (e) { }
  }

  /* 롱프레스 — 터치 520ms / 우클릭(contextmenu) */
  var LP = { timer: 0, id: '' };
  function lpClear() { if (LP.timer) { try { clearTimeout(LP.timer); } catch (e) { } LP.timer = 0; } }
  function lpStart(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var tile = tg.closest('#v428Rest [data-v428-table]'); if (!tile) return;
      if (MOVE) return;
      var id = String(tile.getAttribute('data-v428-table') || ''); if (!id) return;
      lpClear(); LP.id = id;
      LP.timer = setTimeout(function () { LP.timer = 0; openTableMenu(id); }, 520);
    } catch (e) { }
  }
  function onContext(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var tile = tg.closest('#v428Rest [data-v428-table]');
      if (tile) {
        ev.preventDefault(); lpClear();
        openTableMenu(String(tile.getAttribute('data-v428-table') || ''));
      }
    } catch (e) { }
  }

  /* =====================================================================
     주기 동기화
     ===================================================================== */
  function updateElapsed() {
    if (!UI.open || UI.tab !== 'kitchen') return;
    var s = state(); var els = qsa('#v428Rest .v428Elapsed');
    for (var i = 0; i < els.length; i++) {
      var id = String(els[i].getAttribute('data-v428-el') || ''); var tk = ticketById(s, id); if (!tk) continue;
      var txt = elapsedText(tk); if (els[i].textContent !== txt) els[i].textContent = txt;
    }
    var kb = kitchenPendingCount(s); var bd = el('v428KBadge');
    if (bd && String(bd.textContent) !== String(kb)) { if (kb > 0) bd.textContent = String(kb); else if (bd.parentNode) bd.parentNode.removeChild(bd); }
  }
  function tick() {
    try {
      if (!isRest() && (UI.open || CUST.open)) { closeCustomer(); closeOverlay(); }
      enhancePos();
      var sid = shopId();
      if (sid !== LAST_SID) { LAST_SID = sid; UI.sheetTable = ''; UI.qrTableId = ''; MOVE = null; }
      if (UI.open) updateElapsed();
      if (CUST.open) { /* customer is driven by own events */ }
    } catch (e) { }
  }

  /* =====================================================================
     API
     ===================================================================== */
  window.jb428Rest = {
    version: VERSION, L7: L7.slice(), T: T, LS: LS,
    lang: lang, t: function (k, vars) { return tr(k, vars); },
    isRestaurant: isRest, isRestaurantFor: function (sid) { return isFoodCat(rawCategory(sid)); },
    setForce: function (on) { FORCE_ON = !!on; try { enhancePos(); } catch (e) { } return FORCE_ON; },
    forceOn: function () { return FORCE_ON; },
    shopId: shopId, cat: rawCategory, theme: themeColor,
    state: state, save: save, reset: resetState, storeKey: LS,
    open: openOverlay, close: closeOverlay, isOpen: function () { return !!UI.open; }, setTab: setTab, tab: function () { return UI.tab; },
    render: renderOverlay,
    tables: {
      all: function () { return tablesSorted(state()); }, label: tableLabel, add: addTable, setStatus: setTableStatus,
      open: openTableSheet, menu: openTableMenu, combine: combineTables, sheet: function () { return UI.sheetTable; }, move: function () { return MOVE; }
    },
    options: {
      groups: function () { return state().groups; }, forItem: function (iid) { return optionGroupsFor(state(), iid); },
      toggleGroupForItem: function (iid, gid) {
        var s = state(); var cur = itemGroupIds(s, iid).slice(); var ix = cur.indexOf(String(gid));
        if (ix >= 0) cur.splice(ix, 1); else cur.push(String(gid));
        s.itemGroups[String(iid)] = cur; save(); return cur;
      },
      open: openOptSheet, close: closeOptSheet, isOpen: function () { return !!OPT.open; }, total: optSheetTotal, confirm: optConfirm, select: optToggle
    },
    kitchen: {
      tickets: function () { return state().tickets.slice(); }, pending: function () { return kitchenPendingCount(state()); },
      advance: advanceTicket, send: sendKitchen, takeaway: createTakeaway, elapsed: elapsedText
    },
    customer: {
      open: openCustomer, close: closeCustomer, isOpen: function () { return !!CUST.open; }, lang: function () { return CUST.lang; },
      setLang: function (l) { if (L7.indexOf(l) >= 0) { CUST.lang = l; renderCust(); } return CUST.lang; },
      item: custOpenOpt, toggle: custToggleOpt, add: custAdd, order: custOrder,
      cart: function () { return CUST.cart.slice(); }, total: custTotal, table: function () { return CUST.tableId; },
      selectTable: function (tid) { if (tableById(state(), tid)) { CUST.tableId = String(tid); if (CUST.open) renderCust(); return true; } return false; }
    },
    pos: { open: function () { return openOverlay('hall'); }, sendKitchen: sendKitchen, enhance: enhancePos, table: function () { return state().posTableId; } },
    qr: { url: function (sid, no) { return orderUrl(sid || shopId(), no || 0); }, copy: copyQrUrl },
    ui: UI, cust: CUST, opt: OPT,
    tick: tick, _themeInk: themeInk,
    _setTicketAge: function (tid, minutes) { var s = state(); var tk = ticketById(s, tid); if (!tk) return null; tk.createdAt = Date.now() - (Math.max(0, num(minutes)) * 60000); save(); if (UI.open) renderOverlay(); return tk.createdAt; }
  };

  function init() {
    try { injectCss(); } catch (e0) { }
    try { window.addEventListener('click', onWinClick, true); } catch (e1) { }
    try { window.addEventListener('input', onWinInput, true); } catch (e2) { }
    try { window.addEventListener('change', onWinChange, true); } catch (e3) { }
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
      var u = U417(); if (!u || typeof u.renderPos !== 'function' || u.renderPos.__v428w) return;
      var o = u.renderPos;
      var w = function () { var r = o.apply(this, arguments); try { enhancePos(); } catch (e0) { } return r; };
      w.__v428w = true; u.renderPos = w;
    } catch (e) { }
  }

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
