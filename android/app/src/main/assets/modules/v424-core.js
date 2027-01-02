/* =====================================================================
   v424 June bee (1.0.224 / 424) — 154 · 151 · 50 · 가격표 정책 동기화
   ---------------------------------------------------------------------
   · 154번 번역기 화면 남은 번역 티켓 시간 배지(남은 42분 / 00:42:15) +
     5분 이하·0분이면 충전 안내 배너 버튼 → 티켓 충전 시트(30분/60분 · 내 국가 통화 1줄)
     기존 저장 키(jb366_call_tickets_v1 · jb423_owner_hf_remain_ms) 연동 + 시뮬레이션 훅(jb424TicketRemainMs · jb424_ticket_remain_ms)
   · 151번 예약 대화방(BeeChat [가게] / 유저 [예약]) 헤더 아래 무료 통화 · 번역 통화 버튼
     · 무료 통화: 연결 시도 → 상대 미연결 시 안전한 대기 안내
     · 번역 통화: 남은 통역 티켓 확인 → 차감 안내 후 시작, 없으면 티켓 구매 시트로 바로 이동
     · 통화 받기 ON/OFF 또는 예약 확정 손님 조건을 문의하기 옆 통화 버튼에도 존중
   · 50번 추천인 코드 1회 등록(설정) + 가게 BeeChat ID/@ID 그대로 입력 + QR 원터치 등록 +
     스마트 QR ?shop=...&ref=... 파싱(가게 연결 · 추천인 대기 저장·자동 채움)
   · 가격표·정책 UI 동기화 — 지점 요금(6개월 1·2호점 무료 → 이후 1호점만 무료, 2호점부터 지점 티켓),
     오너 티켓(3개월 프로모 15 THB / 10,000 VND = 번역 1시간 또는 통역 통화 1시간 · 자동 정기결제 없음),
     오너 AI 비서 월 150 THB / 100,000 VND, 글로벌 유저 30분/60분 티켓(국가 통화 1줄),
     프리미엄 연 구독료 해외 5개국 표 · PRO 해외 연 구독료 보류 유지
   · 3분할·2분할 창 사이 세로 구분선을 현재 테마색(#2563EB / 지점 테마색)으로 통일
   · ES5 · index.html 무증가 — v347-gems v424-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb424Core) return;
  var VERSION = 424;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_TICKET_SIM = 'jb424_ticket_remain_ms';
  var LS_TICKET_RUN = 'jb424_ticket_run_v1';
  var LS_OWNER_HF = 'jb423_owner_hf_remain_ms';
  var LS_CH3_TICKETS = 'jb366_call_tickets_v1';
  var LS_CURRENCY = 'jb424_currency_v1';
  var LS_REF = 'jb424_referral_v1';
  var LS_REF_PENDING = 'jb424_pending_ref_v1';
  var LS_PENDING_SHOP = 'jb424_pending_shop_v1';
  var LS_CALL_ACCEPT = 'jb424_call_accept';
  var LS_AI_AUTOREPLY = 'jb424_ai_autoreply_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function pad2(n) { n = Number(n) || 0; return (n < 10 ? '0' : '') + n; }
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

  /* =====================================================================
     7개 국어 (ko / en / ja / zh / th / vi / es)
     ===================================================================== */
  function lang424() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : 'ko';
  }
  var T = {
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    /* ---- 154 번역기 잔여 티켓 ---- */
    ticketLabel: { ko: '번역 티켓', en: 'Translation ticket', ja: '翻訳チケット', zh: '翻译券', th: 'ตั๋วแปลภาษา', vi: 'Vé dịch', es: 'Bono de traducción', ru:'Билет на перевод' },
    ticketRemain: { ko: '남은 {n}분', en: '{n} min left', ja: '残り{n}分', zh: '剩余 {n} 分钟', th: 'เหลือ {n} นาที', vi: 'Còn {n} phút', es: 'Quedan {n} min', ru:'{n} осталось минута' },
    ticketRemainHM: { ko: '남은 {h}시간 {m}분', en: '{h} h {m} min left', ja: '残り{h}時間{m}分', zh: '剩余 {h} 小时 {m} 分', th: 'เหลือ {h} ชม. {m} นาที', vi: 'Còn {h} giờ {m} phút', es: 'Quedan {h} h {m} min', ru:'{h} ч {m} минута осталось' },
    ticketRemainSec: { ko: '남은 {n}초', en: '{n} sec left', ja: '残り{n}秒', zh: '剩余 {n} 秒', th: 'เหลือ {n} วินาที', vi: 'Còn {n} giây', es: 'Quedan {n} s', ru:'{n} секунд осталось' },
    ticketRemainMin: { ko: '남은 {n}분', en: '{n} min left', ja: '残り{n}分', zh: '剩余 {n} 分钟', th: 'เหลือ {n} นาที', vi: 'Còn {n} phút', es: 'Quedan {n} min', ru:'{n} осталось минута' },
    ticketZero: { ko: '티켓 소진', en: 'Ticket empty', ja: 'チケット切れ', zh: '翻译券已用完', th: 'ตั๋วหมดแล้ว', vi: 'Hết vé', es: 'Bono agotado', ru:'Билет пуст' },
    ticketLow: { ko: '티켓이 {n}분 남았어요', en: 'Only {n} min left on your ticket', ja: 'チケット残り{n}分', zh: '翻译券仅剩 {n} 分钟', th: 'ตั๋วเหลือ {n} นาที', vi: 'Vé chỉ còn {n} phút', es: 'Quedan solo {n} min de bono', ru:'В вашем билете осталось всего {n} минута' },
    ticketCharge: { ko: '충전하기', en: 'Top up', ja: 'チャージ', zh: '充值', th: 'เติมเงิน', vi: 'Nạp thêm', es: 'Recargar', ru:'Пополнить' },
    ticketSheetTitle: { ko: '번역 · 통역 티켓 충전', en: 'Translation · call ticket top-up', ja: '翻訳・通訳チケットのチャージ', zh: '翻译 · 通话券充值', th: 'เติมตั๋วแปล · โทรแปล', vi: 'Nạp vé dịch · gọi dịch', es: 'Recarga de bonos de traducción y llamada', ru:'Перевод · пополнение билета на звонок' },
    ticketPaySoon: { ko: '결제 연결 준비 중이에요 · 곧 열려요', en: 'Payment connection is being prepared · coming soon', ja: '決済連携を準備中です · まもなく開きます', zh: '正在准备支付连接 · 即将开放', th: 'กำลังเตรียมเชื่อมต่อการชำระเงิน · เร็ว ๆ นี้', vi: 'Đang chuẩn bị kết nối thanh toán · sắp mở', es: 'Se está preparando el pago · próximamente', ru:'Платежное подключение готовится · скоро' },
    ticketBuyGo: { ko: '이 티켓 구매하기', en: 'Buy this ticket', ja: 'このチケットを購入', zh: '购买此券', th: 'ซื้อตั๋วนี้', vi: 'Mua vé này', es: 'Comprar este bono', ru:'Купить этот билет' },
    userPriceHead: { ko: '유저 번역 티켓 (30분 / 60분)', en: 'User translation tickets (30 / 60 min)', ja: 'ユーザー翻訳チケット（30分 / 60分）', zh: '用户翻译券（30 分钟 / 60 分钟）', th: 'ตั๋วแปลสำหรับผู้ใช้ (30 / 60 นาที)', vi: 'Vé dịch cho người dùng (30 / 60 phút)', es: 'Bonos de traducción (30 / 60 min)', ru:'Билеты на перевод пользователей (30/60 мин)' },
    userCurHint: { ko: '내 국가 통화 한 줄로만 표시돼요', en: 'Shown in one line in your country currency only', ja: '自国の通貨の1行だけ表示されます', zh: '只显示一行本国货币价格', th: 'แสดงเพียงบรรทัดเดียวในสกุลเงินประเทศของคุณ', vi: 'Chỉ hiển thị một dòng bằng tiền tệ quốc gia của bạn', es: 'Se muestra en una sola línea en la moneda de tu país', ru:'Отображается в одной строке только в валюте вашей страны.' },
    userLine30: { ko: '30분 {open} (정가 {reg})', en: '30 min {open} (reg. {reg})', ja: '30分 {open}（定価 {reg}）', zh: '30 分钟 {open}（原价 {reg}）', th: '30 นาที {open} (ราคาปกติ {reg})', vi: '30 phút {open} (giá gốc {reg})', es: '30 min {open} (precio normal {reg})', ru:'30 мин {open} (рег. {reg})' },
    userLine60: { ko: '60분 {open} (정가 {reg})', en: '60 min {open} (reg. {reg})', ja: '60分 {open}（定価 {reg}）', zh: '60 分钟 {open}（原价 {reg}）', th: '60 นาที {open} (ราคาปกติ {reg})', vi: '60 phút {open} (giá gốc {reg})', es: '60 min {open} (precio normal {reg})', ru:'60 мин {open} (рег. {reg})' },
    ticket30Name: { ko: '30분 티켓', en: '30 min ticket', ja: '30分チケット', zh: '30 分钟券', th: 'ตั๋ว 30 นาที', vi: 'Vé 30 phút', es: 'Bono 30 min', ru:'билет на 30 минут' },
    ticket60Name: { ko: '60분 티켓', en: '60 min ticket', ja: '60分チケット', zh: '60 分钟券', th: 'ตั๋ว 60 นาที', vi: 'Vé 60 phút', es: 'Bono 60 min', ru:'билет на 60 минут' },
    regShort: { ko: '정가', en: 'reg.', ja: '定価', zh: '原价', th: 'ราคาปกติ', vi: 'giá gốc', es: 'precio normal', ru:'рег.' },
    chargeNoteLabel: { ko: '충전 티켓', en: 'Top-up tickets', ja: 'チャージ券', zh: '充值券', th: 'ตั๋วเติมเวลา', vi: 'Vé nạp thêm', es: 'Bonos de recarga', ru:'Билеты для пополнения счета' },
    /* ---- 151 예약 대화방 통화 ---- */
    callFree: { ko: '무료 통화', en: 'Free call', ja: '無料通話', zh: '免费通话', th: 'โทรฟรี', vi: 'Gọi miễn phí', es: 'Llamada gratis', ru:'Бесплатный звонок' },
    callTrans: { ko: '번역 통화', en: 'Translated call', ja: '翻訳通話', zh: '翻译通话', th: 'โทรแปลภาษา', vi: 'Gọi dịch', es: 'Llamada traducida', ru:'Переведенный звонок' },
    callAi: { ko: 'AI 자동 응답', en: 'AI auto reply', ja: 'AI自動応答', zh: 'AI 自动回复', th: 'AI ตอบกลับ', vi: 'AI tự trả lời', es: 'IA auto respuesta', ru:'автоответчик с ИИ' },
    callAiOn: { ko: 'AI 자동 응답을 켰어요', en: 'AI auto reply is on', ja: 'AI自動応答をオンにしました', zh: '已开启 AI 自动回复', th: 'เปิดการตอบกลับอัตโนมัติ AI แล้ว', vi: 'Đã bật AI tự động trả lời', es: 'Respuesta automática IA activada', ru:'Автоответ AI включен' },
    callAiOff: { ko: 'AI 자동 응답을 껐어요', en: 'AI auto reply is off', ja: 'AI自動応答をオフにしました', zh: '已关闭 AI 自动回复', th: 'ปิดการตอบกลับอัตโนมัติ AI แล้ว', vi: 'Đã tắt AI tự động trả lời', es: 'Respuesta automática IA desactivada', ru:'Автоответ AI отключен' }, 
    callAiState: { ko: 'AI 자동 응답 상태', en: 'AI auto reply state', ja: 'AI自動応答の状態', zh: 'AI 自动回复状态', th: 'สถานะการตอบกลับอัตโนมัติ AI', vi: 'Trạng thái AI tự động trả lời', es: 'Estado de respuesta automática IA', ru:'Состояние автоответа AI' },
    callNeedTicket: { ko: '통역 티켓이 필요해요 · 먼저 티켓을 충전해 주세요', en: 'An interpreting ticket is needed · top up a ticket first', ja: '通訳チケットが必要です · 先にチケットをチャージしてください', zh: '需要口译券 · 请先充值券', th: 'ต้องมีตั๋วล่าม · กรุณาเติมตั๋วก่อน', vi: 'Cần vé phiên dịch · hãy nạp vé trước', es: 'Se necesita un bono de interpretación · recarga un bono primero', ru:'Требуется билет переводчика · предварительно пополните билет' },
    callNeedConfirm: { ko: '예약 확정 손님이거나 가게가 통화 받기를 켜면 통화할 수 있어요', en: 'Available for confirmed guests or when the shop turns on call reception', ja: '予約確定のお客様か、店が通話受付をオンにすると通話できます', zh: '预约已确认的顾客或店铺开启接听通话后即可通话', th: 'ลูกค้าที่ยืนยันการจองแล้วหรือร้านเปิดรับสายจึงจะโทรได้', vi: 'Khách đã xác nhận đặt chỗ hoặc khi quán bật nhận cuộc gọi mới gọi được', es: 'Disponible para clientes con reserva confirmada o cuando la tienda activa la recepción de llamadas', ru:'Доступно для подтвержденных гостей или когда магазин включит прием звонков.' },
    callDeductTitle: { ko: '번역 통화 시작', en: 'Start translated call', ja: '翻訳通話を開始', zh: '开始翻译通话', th: 'เริ่มโทรแปลภาษา', vi: 'Bắt đầu gọi dịch', es: 'Iniciar llamada traducida', ru:'Начать переведенный звонок' },
    callDeductDesc: { ko: '남은 통역 티켓 {n}분에서 통화한 만큼 차감돼요. 지금 시작할까요?', en: 'It uses your {n} min remaining interpreting ticket as you talk. Start now?', ja: '残り通訳チケット{n}分から通話した分だけ差し引かれます。今すぐ開始しますか？', zh: '会从剩余口译券 {n} 分钟中按通话时长扣除。现在开始吗？', th: 'จะหักจากตั๋วล่ามที่เหลือ {n} นาทีตามเวลาที่คุย เริ่มเลยไหม?', vi: 'Sẽ trừ dần vào {n} phút vé phiên dịch còn lại theo thời gian gọi. Bắt đầu ngay?', es: 'Se descuenta de tus {n} min de bono de interpretación según hables. ¿Empezar ahora?', ru:'Пока вы говорите, он использует ваш оставшийся билет на устный перевод в размере {n} минут. Начать сейчас?' },
    callStart: { ko: '통화 시작', en: 'Start call', ja: '通話開始', zh: '开始通话', th: 'เริ่มโทร', vi: 'Bắt đầu gọi', es: 'Iniciar llamada', ru:'Начать звонок' },
    callConnecting: { ko: '{name}님에게 연결 중…', en: 'Connecting to {name}…', ja: '{name}さんに接続中…', zh: '正在连接 {name}…', th: 'กำลังต่อสายหา {name}…', vi: 'Đang kết nối với {name}…', es: 'Conectando con {name}…', ru:'Подключение к {name}…' },
    callConnectingAny: { ko: '연결 중…', en: 'Connecting…', ja: '接続中…', zh: '正在连接…', th: 'กำลังต่อสาย…', vi: 'Đang kết nối…', es: 'Conectando…', ru:'Подключение…' },
    callConnected: { ko: '통화가 연결됐어요', en: 'Call connected', ja: '通話がつながりました', zh: '通话已接通', th: 'ต่อสายแล้ว', vi: 'Đã kết nối cuộc gọi', es: 'Llamada conectada', ru:'Вызов подключен' },
    callNoPeerTitle: { ko: '통화 연결 대기', en: 'Waiting for the call', ja: '通話接続待ち', zh: '等待通话接通', th: 'รอการเชื่อมต่อสาย', vi: 'Đang chờ kết nối cuộc gọi', es: 'Esperando la llamada', ru:'Ожидание звонка' },
    callNoPeer: { ko: '상대가 아직 앱에 연결되어 있지 않아요. 통화가 연결되면 알려 드릴게요 — 대화방에 메시지를 남겨 보세요.', en: 'The other person is not connected to the app yet. We will let you know when the call connects — leave a message in the chat.', ja: '相手はまだアプリに接続していません。通話がつながったらお知らせします — チャットにメッセージを残してみてください。', zh: '对方尚未连接到应用。通话接通后会通知您 — 请先在对话中留言。', th: 'อีกฝ่ายยังไม่ได้เชื่อมต่อแอป จะแจ้งให้ทราบเมื่อต่อสายได้ — ลองฝากข้อความไว้ในแชต', vi: 'Người kia chưa kết nối ứng dụng. Chúng tôi sẽ báo khi cuộc gọi kết nối — hãy để lại tin nhắn trong phòng chat.', es: 'La otra persona aún no está conectada a la app. Te avisaremos cuando se conecte la llamada: deja un mensaje en el chat.', ru:'Другой человек еще не подключен к приложению. Мы сообщим вам, когда произойдет звонок — оставьте сообщение в чате.' },
    callEnd: { ko: '통화 종료', en: 'End call', ja: '通話終了', zh: '结束通话', th: 'วางสาย', vi: 'Kết thúc', es: 'Finalizar llamada', ru:'Завершить вызов' },
    callEnded: { ko: '통화를 종료했어요', en: 'Call ended', ja: '通話を終了しました', zh: '已结束通话', th: 'วางสายแล้ว', vi: 'Đã kết thúc cuộc gọi', es: 'Llamada finalizada', ru:'Звонок завершен' },
    callUsedMin: { ko: '통역 티켓 1분을 사용했어요 · 남은 {n}분', en: 'Used 1 min of your interpreting ticket · {n} min left', ja: '通訳チケットを1分使用しました · 残り{n}分', zh: '已使用 1 分钟口译券 · 剩余 {n} 分钟', th: 'ใช้ตั๋วล่าม 1 นาที · เหลือ {n} นาที', vi: 'Đã dùng 1 phút vé phiên dịch · còn {n} phút', es: 'Usaste 1 min de tu bono de interpretación · quedan {n} min', ru:'Использована 1 минута вашего билета на устный перевод · осталось {n} минута' },
    callInquiry: { ko: '통화 문의', en: 'Call inquiry', ja: '通話で問い合わせ', zh: '通话咨询', th: 'โทรสอบถาม', vi: 'Gọi hỏi', es: 'Consultar por llamada', ru:'Запрос на звонок' },
    callAcceptTitle: { ko: '통화 받기 (사장님)', en: 'Call reception (owner)', ja: '通話受付（オーナー）', zh: '接听通话（店主）', th: 'รับสาย (เจ้าของร้าน)', vi: 'Nhận cuộc gọi (chủ quán)', es: 'Recepción de llamadas (dueño)', ru:'Прием звонков (владелец)' },
    callAcceptOn: { ko: '통화 받기 ON', en: 'Call reception ON', ja: '通話受付 ON', zh: '接听通话 ON', th: 'รับสาย ON', vi: 'Nhận cuộc gọi ON', es: 'Recibir llamadas ON', ru:'Прием вызовов включен' },
    callAcceptOff: { ko: '통화 받기 OFF', en: 'Call reception OFF', ja: '通話受付 OFF', zh: '接听通话 OFF', th: 'รับสาย OFF', vi: 'Nhận cuộc gọi OFF', es: 'Recibir llamadas OFF', ru:'Прием вызовов ВЫКЛ.' },
    callAcceptOnToast: { ko: '통화 받기를 켰어요', en: 'Call reception turned on', ja: '通話受付をオンにしました', zh: '已开启接听通话', th: 'เปิดรับสายแล้ว', vi: 'Đã bật nhận cuộc gọi', es: 'Recepción de llamadas activada', ru:'Прием звонков включен' },
    callAcceptOffToast: { ko: '통화 받기를 껐어요 · 예약 확정 손님만 통화할 수 있어요', en: 'Call reception turned off · only confirmed guests can call', ja: '通話受付をオフにしました · 予約確定のお客様のみ通話できます', zh: '已关闭接听通话 · 仅预约已确认的顾客可通话', th: 'ปิดรับสายแล้ว · ลูกค้าที่ยืนยันการจองแล้วเท่านั้นโทรได้', vi: 'Đã tắt nhận cuộc gọi · chỉ khách đã xác nhận đặt chỗ mới gọi được', es: 'Recepción de llamadas desactivada · solo pueden llamar clientes con reserva confirmada', ru:'Прием звонков отключен · звонить могут только подтвержденные гости' },
    callOwnerToggleHint: { ko: '끄면 예약 확정 손님만 통화할 수 있어요 · 켜면 문의 손님도 통화할 수 있어요', en: 'Off: only confirmed guests can call · On: inquiry guests can call too', ja: 'オフ: 予約確定のお客様のみ通話可 · オン: 問い合わせのお客様も通話可', zh: '关闭：仅预约确认顾客可通话 · 开启：咨询顾客也可通话', th: 'ปิด: เฉพาะลูกค้ายืนยันการจอง · เปิด: ลูกค้าสอบถามก็โทรได้', vi: 'Tắt: chỉ khách đã xác nhận đặt chỗ · Bật: khách hỏi tin cũng gọi được', es: 'Apagado: solo clientes confirmados · Encendido: también clientes que consultan', ru:'Выключено: звонить могут только подтвержденные гости · Включено: гости тоже могут звонить по запросу' },
    /* ---- 50 추천인 코드 ---- */
    refTitle: { ko: '추천인 코드 등록', en: 'Register referral code', ja: '紹介コード登録', zh: '登记推荐人代码', th: 'ลงทะเบียนรหัสผู้แนะนำ', vi: 'Đăng ký mã giới thiệu', es: 'Registrar código de referido', ru:'Зарегистрировать реферальный код' },
    refDesc: { ko: '가게의 BeeChat ID(@아이디) 또는 추천 코드를 넣으면 1회 등록돼요.', en: 'Enter the shop\'s BeeChat ID (@id) or a referral code to register once.', ja: '店のBeeChat ID（@ID）または紹介コードを入れると1回登録されます。', zh: '输入店铺的 BeeChat ID（@ID）或推荐码即可登记一次。', th: 'ใส่ BeeChat ID ของร้าน (@id) หรือรหัสผู้แนะนำเพื่อลงทะเบียนหนึ่งครั้ง', vi: 'Nhập BeeChat ID của quán (@id) hoặc mã giới thiệu để đăng ký một lần.', es: 'Ingresa el BeeChat ID de la tienda (@id) o un código de referido para registrar una vez.', ru:'Введите идентификатор BeeChat магазина (@id) или реферальный код, чтобы зарегистрироваться один раз.' },
    refPh: { ko: '추천인 코드 또는 @BeeChat ID', en: 'Referral code or @BeeChat ID', ja: '紹介コードまたは @BeeChat ID', zh: '推荐码或 @BeeChat ID', th: 'รหัสผู้แนะนำหรือ @BeeChat ID', vi: 'Mã giới thiệu hoặc @BeeChat ID', es: 'Código de referido o @BeeChat ID', ru:'Реферальный код или идентификатор @BeeChat' },
    refApply: { ko: '등록', en: 'Register', ja: '登録', zh: '登记', th: 'ลงทะเบียน', vi: 'Đăng ký', es: 'Registrar', ru:'Зарегистрироваться' },
    refQr: { ko: 'QR', en: 'QR', ja: 'QR', zh: 'QR', th: 'QR', vi: 'QR', es: 'QR', ru:'QR-код' },
    refOnceBadge: { ko: '1회 등록', en: 'One time', ja: '1回登録', zh: '限登记一次', th: 'ลงทะเบียนครั้งเดียว', vi: 'Một lần', es: 'Una vez', ru:'Один раз' },
    refLocked: { ko: '추천인은 1회만 등록할 수 있어요 · 변경할 수 없어요', en: 'A referral can be registered only once · it cannot be changed', ja: '紹介者は1回だけ登録できます · 変更できません', zh: '推荐人只能登记一次 · 无法更改', th: 'ลงทะเบียนผู้แนะนำได้เพียงครั้งเดียว · เปลี่ยนไม่ได้', vi: 'Chỉ đăng ký người giới thiệu một lần · không thể thay đổi', es: 'El referido solo se puede registrar una vez · no se puede cambiar', ru:'Реферала можно зарегистрировать только один раз · его нельзя изменить' },
    refRegistered: { ko: '등록된 추천인: {code}', en: 'Registered referral: {code}', ja: '登録済みの紹介者: {code}', zh: '已登记的推荐人：{code}', th: 'ผู้แนะนำที่ลงทะเบียน: {code}', vi: 'Người giới thiệu đã đăng ký: {code}', es: 'Referido registrado: {code}', ru:'Зарегистрированный реферал: {code}' },
    refDone: { ko: '추천인 {code} 님을 등록했어요', en: 'Registered referral {code}', ja: '紹介者 {code} を登録しました', zh: '已登记推荐人 {code}', th: 'ลงทะเบียนผู้แนะนำ {code} แล้ว', vi: 'Đã đăng ký người giới thiệu {code}', es: 'Referido {code} registrado', ru:'Зарегистрированный реферал {code}' },
    refInvalid: { ko: '코드를 확인해 주세요 (BeeChat ID는 영문 소문자·숫자·밑줄 4~12자)', en: 'Check the code (BeeChat ID: lowercase letters, digits, _ · 4–12 chars)', ja: 'コードを確認してください（BeeChat IDは英小文字・数字・_ 4〜12文字）', zh: '请检查代码（BeeChat ID 为小写字母、数字、下划线，4~12 位）', th: 'กรุณาตรวจสอบรหัส (BeeChat ID: ตัวพิมพ์เล็ก ตัวเลข _ 4–12 ตัว)', vi: 'Kiểm tra mã (BeeChat ID: chữ thường, số, _ 4–12 ký tự)', es: 'Revisa el código (BeeChat ID: minúsculas, números y _ · 4–12 caracteres)', ru:'Проверьте код (ID BeeChat: строчные буквы, цифры, _ · 4–12 символов)' },
    refAlready: { ko: '이미 추천인이 등록되어 있어요 · 1회만 등록할 수 있어요', en: 'A referral is already registered · only one registration is allowed', ja: 'すでに紹介者が登録されています · 登録は1回だけです', zh: '已登记推荐人 · 只能登记一次', th: 'ลงทะเบียนผู้แนะนำแล้ว · ลงทะเบียนได้ครั้งเดียว', vi: 'Đã có người giới thiệu · chỉ đăng ký một lần', es: 'Ya hay un referido registrado · solo se permite una vez', ru:'Реферал уже зарегистрирован · разрешена только одна регистрация' },
    refEmpty: { ko: '추천인 코드를 입력해 주세요', en: 'Enter a referral code', ja: '紹介コードを入力してください', zh: '请输入推荐码', th: 'กรุณาใส่รหัสผู้แนะนำ', vi: 'Hãy nhập mã giới thiệu', es: 'Introduce un código de referido', ru:'Введите реферальный код' },
    refPending: { ko: '추천인 {code} 님이 입력되어 있어요 · [등록]을 눌러 주세요', en: 'Referral {code} is filled in · tap Register', ja: '紹介者 {code} が入力されています · [登録]を押してください', zh: '已填入推荐人 {code} · 请点按[登记]', th: 'กรอกผู้แนะนำ {code} ไว้แล้ว · กด [ลงทะเบียน]', vi: 'Đã điền người giới thiệu {code} · nhấn [Đăng ký]', es: 'Referido {code} ya está escrito · pulsa Registrar', ru:'Реферал {code} заполнен · нажмите «Зарегистрироваться».' },
    refShopFound: { ko: '추천 가게: {shop}', en: 'Referred shop: {shop}', ja: '紹介店舗: {shop}', zh: '推荐店铺：{shop}', th: 'ร้านที่แนะนำ: {shop}', vi: 'Quán được giới thiệu: {shop}', es: 'Tienda referida: {shop}', ru:'Рекомендуемый магазин: {shop}' },
    refScanTitle: { ko: 'QR 찍기 · 추천인 등록', en: 'Scan QR · register referral', ja: 'QR読み取り・紹介者登録', zh: '扫二维码 · 登记推荐人', th: 'สแกน QR · ลงทะเบียนผู้แนะนำ', vi: 'Quét QR · đăng ký người giới thiệu', es: 'Escanear QR · registrar referido', ru:'Сканировать QR · зарегистрировать направление' },
    refScanDesc: { ko: '가게 QR 링크(?shop=…&ref=…)를 붙여 넣거나 QR 사진을 골라 주세요.', en: 'Paste the shop QR link (?shop=…&ref=…) or pick a QR photo.', ja: '店のQRリンク（?shop=…&ref=…）を貼り付けるか、QR写真を選んでください。', zh: '请粘贴店铺 QR 链接（?shop=…&ref=…）或选择 QR 照片。', th: 'วางลิงก์ QR ของร้าน (?shop=…&ref=…) หรือเลือกรูป QR', vi: 'Dán liên kết QR của quán (?shop=…&ref=…) hoặc chọn ảnh QR.', es: 'Pega el enlace QR de la tienda (?shop=…&ref=…) o elige una foto QR.', ru:'Вставьте QR-ссылку магазина (?shop=…&ref=…) или выберите QR-фотографию.' },
    refScanPh: { ko: 'QR 링크 붙여넣기', en: 'Paste QR link', ja: 'QRリンクを貼り付け', zh: '粘贴 QR 链接', th: 'วางลิงก์ QR', vi: 'Dán liên kết QR', es: 'Pegar enlace QR', ru:'Вставьте QR-ссылку' },
    refScanApply: { ko: 'QR 확인', en: 'Check QR', ja: 'QR確認', zh: '确认 QR', th: 'ตรวจสอบ QR', vi: 'Kiểm tra QR', es: 'Comprobar QR', ru:'Проверить QR-код' },
    refQrPhoto: { ko: 'QR 사진 고르기', en: 'Pick QR photo', ja: 'QR写真を選ぶ', zh: '选择 QR 照片', th: 'เลือกรูป QR', vi: 'Chọn ảnh QR', es: 'Elegir foto QR', ru:'Выберите QR-фото' },
    refScanFail: { ko: 'QR에서 가게·추천인 정보를 찾지 못했어요', en: 'Could not find shop or referral info in the QR', ja: 'QRから店・紹介者の情報が見つかりませんでした', zh: '未能从 QR 中识别店铺或推荐人信息', th: 'ไม่พบข้อมูลร้านหรือผู้แนะนำใน QR', vi: 'Không tìm thấy thông tin quán hoặc người giới thiệu trong QR', es: 'No se encontró la tienda ni el referido en el QR', ru:'Не удалось найти информацию о магазине или рекомендации в QR.' },
    refBanner: { ko: '추천인 {code} 님 초대 링크로 들어왔어요 · 눌러서 등록', en: 'You arrived from {code}\'s invite link · tap to register', ja: '{code} さんの招待リンクから来ました · タップして登録', zh: '您是通过 {code} 的邀请链接进入的 · 点按登记', th: 'คุณมาจากลิงก์เชิญของ {code} · แตะเพื่อลงทะเบียน', vi: 'Bạn đến từ liên kết mời của {code} · chạm để đăng ký', es: 'Llegaste desde el enlace de invitación de {code} · toca para registrar', ru:'Вы прибыли по ссылке-приглашению {code} · нажмите, чтобы зарегистрироваться' },
    /* ---- 가격표 · 정책 ---- */
    priceTitle: { ko: '가격표 · 정책', en: 'Pricing · Policy', ja: '料金表・ポリシー', zh: '价格表 · 政策', th: 'ตารางราคา · นโยบาย', vi: 'Bảng giá · Chính sách', es: 'Precios · Política', ru:'Ценообразование · Политика' },
    priceOpen: { ko: '💳 가격표 · 정책 보기', en: '💳 View pricing · policy', ja: '💳 料金表・ポリシーを見る', zh: '💳 查看价格表 · 政策', th: '💳 ดูตารางราคา · นโยบาย', vi: '💳 Xem bảng giá · chính sách', es: '💳 Ver precios · política', ru:'💳 Посмотреть ценовую политику ·' },
    priceSettingsRow: { ko: '💳 요금제 · 가격표', en: '💳 Plans · pricing', ja: '💳 料金プラン・価格表', zh: '💳 套餐 · 价格表', th: '💳 แพ็กเกจ · ตารางราคา', vi: '💳 Gói · bảng giá', es: '💳 Planes · precios', ru:'💳 Планы · цены' },
    secShop: { ko: '가게(지점) 요금', en: 'Shop (branch) pricing', ja: '店舗（支店）料金', zh: '店铺（分店）价格', th: 'ราคาร้าน (สาขา)', vi: 'Giá cửa hàng (chi nhánh)', es: 'Precios de tienda (sucursal)', ru:'Цены магазина (филиала)' },
    shopPolicy1: { ko: '오픈 6개월(제휴 기간): 1호점 · 2호점 무료 오픈', en: 'First 6 months (partner period): shop 1 and shop 2 open free', ja: 'オープン6か月（提携期間）: 1号店・2号店を無料で開設', zh: '开业 6 个月（合作期）：1 号店·2 号店免费开通', th: 'เปิด 6 เดือนแรก (ช่วงพาร์ทเนอร์): สาขา 1 และ 2 เปิดฟรี', vi: '6 tháng đầu (thời gian đối tác): cửa hàng 1 và 2 mở miễn phí', es: 'Primeros 6 meses (periodo de alianza): tienda 1 y tienda 2 gratis', ru:'Первые 6 месяцев (партнерский период): магазин 1 и магазин 2 открываются бесплатно.' },
    shopPolicy2: { ko: '6개월 후: 1호점만 계속 무료 · 2호점부터 추가 지점 티켓이 필요해요', en: 'After 6 months: only shop 1 stays free · extra shops from shop 2 need a branch ticket', ja: '6か月後: 1号店のみ無料 · 2号店から追加店舗チケットが必要です', zh: '6 个月后：仅 1 号店继续免费 · 2 号店起需要分店票', th: 'หลัง 6 เดือน: สาขา 1 ฟรีเท่านั้น · ตั้งแต่สาขา 2 ต้องใช้ตั๋วสาขาเพิ่ม', vi: 'Sau 6 tháng: chỉ cửa hàng 1 tiếp tục miễn phí · từ cửa hàng 2 cần vé chi nhánh', es: 'Tras 6 meses: solo la tienda 1 sigue gratis · desde la tienda 2 se necesita ticket de sucursal', ru:'Через 6 месяцев: только магазин 1 остается бесплатным · для дополнительных магазинов из магазина 2 требуется билет филиала' },
    shopWeek: { ko: '추가 지점 1주 · 300 THB / 200,000 VND', en: 'Extra shop 1 week · 300 THB / 200,000 VND', ja: '追加店舗 1週間 · 300 THB / 200,000 VND', zh: '追加分店 1 周 · 300 THB / 200,000 VND', th: 'สาขาเพิ่ม 1 สัปดาห์ · 300 THB / 200,000 VND', vi: 'Chi nhánh thêm 1 tuần · 300 THB / 200,000 VND', es: 'Sucursal adicional 1 semana · 300 THB / 200,000 VND', ru:'Дополнительный магазин 1 неделя · 300 бат / 200 000 донгов' },
    shopMonth: { ko: '추가 지점 1개월(4장) · 1,200 THB', en: 'Extra shop 1 month (4 tickets) · 1,200 THB', ja: '追加店舗 1か月（4枚）· 1,200 THB', zh: '追加分店 1 个月（4 张）· 1,200 THB', th: 'สาขาเพิ่ม 1 เดือน (4 ใบ) · 1,200 THB', vi: 'Chi nhánh thêm 1 tháng (4 vé) · 1,200 THB', es: 'Sucursal adicional 1 mes (4 tickets) · 1,200 THB', ru:'Дополнительный магазин 1 месяц (4 билета) · 1200 бат.' },
    secUser: { ko: '유저 번역 · 통역 티켓 (30분 / 60분)', en: 'User translation · call tickets (30 / 60 min)', ja: 'ユーザー翻訳・通訳チケット（30分 / 60分）', zh: '用户翻译 · 通话券（30 分钟 / 60 分钟）', th: 'ตั๋วแปล · โทรสำหรับผู้ใช้ (30 / 60 นาที)', vi: 'Vé dịch · gọi cho người dùng (30 / 60 phút)', es: 'Bonos de traducción · llamada (30 / 60 min)', ru:'Пользовательский перевод · билеты на звонки (30 / 60 мин)' },
    guestName: { ko: '손님', en: 'Guest', ja: 'お客様', zh: '顾客', th: 'ลูกค้า', vi: 'Khách', es: 'Cliente', ru:'Гость' },
    secOwner: { ko: '사장님(오너) 티켓 · 자동 정기결제 없음', en: 'Owner tickets · no automatic recurring billing', ja: 'オーナーチケット・自動定期決済なし', zh: '店主（业主）券 · 无自动定期扣款', th: 'ตั๋วเจ้าของร้าน · ไม่มีการตัดบัตรอัตโนมัติ', vi: 'Vé chủ quán · không tự động trừ định kỳ', es: 'Bonos de dueño · sin cobro recurrente automático', ru:'Билеты владельца · нет автоматического регулярного выставления счетов' },
    ownerPromo: { ko: '3개월 프로모 · 15 THB / 10,000 VND = 번역 1시간 또는 가게 통역 통화 1시간', en: '3-month promo · 15 THB / 10,000 VND = 1 hour of translation or 1 hour of shop interpreted call', ja: '3か月プロモ · 15 THB / 10,000 VND = 翻訳1時間または店の通訳通話1時間', zh: '3 个月推广 · 15 THB / 10,000 VND = 翻译 1 小时或店铺口译通话 1 小时', th: 'โปร 3 เดือน · 15 THB / 10,000 VND = แปล 1 ชั่วโมง หรือโทรแปลของร้าน 1 ชั่วโมง', vi: 'Khuyến mãi 3 tháng · 15 THB / 10,000 VND = dịch 1 giờ hoặc gọi phiên dịch của quán 1 giờ', es: 'Promo de 3 meses · 15 THB / 10,000 VND = 1 hora de traducción o 1 hora de llamada interpretada del local', ru:'Акция на 3 месяца · 15 бат / 10 000 донгов = 1 час перевода или 1 час устного перевода в магазине' },
    ownerAi: { ko: '사장님 AI 비서 · 월 150 THB / 100,000 VND', en: 'Owner AI assistant · 150 THB / 100,000 VND per month', ja: 'オーナーAIアシスタント · 月150 THB / 100,000 VND', zh: '店主 AI 助手 · 每月 150 THB / 100,000 VND', th: 'ผู้ช่วย AI เจ้าของร้าน · เดือนละ 150 THB / 100,000 VND', vi: 'Trợ lý AI chủ quán · 150 THB / 100,000 VND mỗi tháng', es: 'Asistente IA del dueño · 150 THB / 100,000 VND al mes', ru:'AI-помощник владельца · 150 бат / 100 000 донгов в месяц' },
    ownerNoRecur: { ko: '필요할 때만 충전 · 자동 결제 없음', en: 'Top up only when needed · no automatic charge', ja: '必要なときだけチャージ · 自動決済なし', zh: '需要时才充值 · 无自动扣费', th: 'เติมเมื่อจำเป็น · ไม่ตัดเงินอัตโนมัติ', vi: 'Chỉ nạp khi cần · không tự động trừ tiền', es: 'Recarga solo cuando lo necesites · sin cargo automático', ru:'Пополняйте счет только при необходимости · автоматическое списание средств не требуется.' },
    secPrem: { ko: '프리미엄 연 구독료 (AI 자동 예약 전용)', en: 'Premium yearly subscription (AI auto-booking only)', ja: 'プレミアム年額（AI自動予約専用）', zh: '高级版年订阅（AI 自动预约专用）', th: 'สมาชิกรายปีพรีเมียม (เฉพาะ AI จองอัตโนมัติ)', vi: 'Gói năm Premium (chỉ AI tự động đặt chỗ)', es: 'Suscripción anual Premium (solo reserva automática con IA)', ru:'Годовая подписка Премиум (только автоматическое бронирование с помощью AI)' },
    proOverseasHold: { ko: 'PRO 해외 연 구독료는 준비 중(보류)이에요', en: 'PRO overseas yearly pricing is on hold for now', ja: 'PRO海外年額の料金は準備中（保留）です', zh: 'PRO 海外年订阅价格暂缓（准备中）', th: 'ราคารายปี PRO ต่างประเทศ暫停止 (รอประกาศ)', vi: 'Giá năm PRO nước ngoài đang tạm hoãn', es: 'El precio anual PRO en el extranjero está en espera por ahora', ru:'Годовые цены на PRO за рубежом пока приостановлены.' },
    priceNote: { ko: '모든 가격은 각 나라 화폐로 결제되며, 유저 티켓은 내 국가 통화 한 줄로만 표시돼요.', en: 'All prices are charged in each country\'s currency, and user tickets show only one line in your country currency.', ja: 'すべての価格は各国の通貨で決済され、ユーザーチケットは自国通貨の1行だけ表示されます。', zh: '所有价格以各国货币结算，用户券只显示一行本国货币价格。', th: 'ราคาทั้งหมดชำระเป็นสกุลเงินของแต่ละประเทศ และตั๋วผู้ใช้แสดงเพียงบรรทัดเดียวในสกุลเงินประเทศของคุณ', vi: 'Tất cả giá được thanh toán bằng tiền tệ từng nước, và vé người dùng chỉ hiển thị một dòng bằng tiền tệ quốc gia của bạn.', es: 'Todos los precios se cobran en la moneda de cada país, y los bonos de usuario muestran una sola línea en la moneda de tu país.', ru:'Все цены взимаются в валюте каждой страны, а в билетах пользователей отображается только одна строка в валюте вашей страны.' }
  };
  function t424(k, vars) {
    var row = T[k] || {};
    var s = String(row[lang424()] || row.en || row.ko || k);
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }

  /* =====================================================================
     가격표 데이터 (v424 확정 정책)
     ===================================================================== */
  var CURRENCIES = {
    USD: { code: 'USD', open30: '$0.50', open60: '$1', reg30: '$1', reg60: '$2' },
    KRW: { code: 'KRW', open30: '500원', open60: '1,000원', reg30: '950원', reg60: '1,900원' },
    JPY: { code: 'JPY', open30: '¥80', open60: '¥150', reg30: '¥150', reg60: '¥300' },
    EUR: { code: 'EUR', open30: '€0.50', open60: '€1', reg30: '€1', reg60: '€2' },
    CNY: { code: 'CNY', open30: '¥4', open60: '¥7', reg30: '¥7', reg60: '¥14' }
  };
  var PREMIUM_ANNUAL = [
    { code: 'KRW', price: '28,000원' },
    { code: 'USD', price: '$19' },
    { code: 'EUR', price: '€18' },
    { code: 'JPY', price: '¥2,950' },
    { code: 'CNY', price: '¥140' }
  ];
  var LANG_CURRENCY = { ko: 'KRW', ja: 'JPY', zh: 'CNY', es: 'EUR', en: 'USD', th: 'USD', vi: 'USD' };
  function currency424() {
    try { if (typeof window.jb424Currency === 'function') { var f = String(window.jb424Currency() || '').toUpperCase(); if (CURRENCIES[f]) return f; } } catch (e0) { }
    var ov = lsGet(LS_CURRENCY).toUpperCase();
    if (CURRENCIES[ov]) return ov;
    var l = lang424();
    return LANG_CURRENCY[l] || 'USD';
  }
  function chargeLine424() { return '☎️ ' + t424('chargeNoteLabel') + ' ' + userPriceLine424(currency424()); }
  function userPriceLine424(cur) {
    var c = CURRENCIES[cur] || CURRENCIES.USD;
    return t424('userLine30', { open: c.open30, reg: c.reg30 }) + ' · ' + t424('userLine60', { open: c.open60, reg: c.reg60 });
  }

  /* =====================================================================
     공통 DOM 도우미
     ===================================================================== */
  function ensureOverlay(id) {
    var ov = el(id);
    if (ov) return ov;
    ov = document.createElement('div');
    ov.id = id; ov.className = 'v424Ov'; ov.hidden = true;
    (document.body || document.documentElement).appendChild(ov);
    return ov;
  }
  function closeOverlay424(id) { var ov = el(id); if (ov) ov.hidden = true; }

  function headHtml(titleKey, titleId) {
    return '<div class="v424Head"><h4' + (titleId ? ' id="' + titleId + '"' : '') + '>' + esc(t424(titleKey)) + '</h4>' +
      '<button type="button" class="v424X" data-v424-close="1" aria-label="' + esc(t424('close')) + '">✕</button></div>';
  }

  function css424() {
    var s = '';
    /* 154 번역기 잔여 티켓 배지 */
    s += '#v424TrTicketWrap{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:0 0 0 auto;font-family:inherit;justify-content:flex-end}' +
      '#v424TrTicketWrap[hidden]{display:none !important}' +
      '.v424TrTicket{display:inline-flex;align-items:center;gap:5px;min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid #F59E0B;background:#FFF7DC;color:#3B2A00;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;line-height:1;-webkit-tap-highlight-color:transparent}' +
      '.v424TrTicket:active{transform:scale(.97)}' +
      '.v424TrTicket.low{background:#FFE7C2;border-color:#EA580C;color:#7C2D12}' +
      '.v424TrTicket.empty{background:#FEE2E2;border-color:#DC2626;color:#7F1D1D}' +
      '.v424TrTkIco{font-size:13px;line-height:1}' +
      '.v424TrTkTime{font-size:11.5px;font-weight:800;opacity:.85;font-variant-numeric:tabular-nums}' +
      '.v424TrTicketLow{min-height:30px;padding:0 11px;border-radius:999px;border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;line-height:1}' +
      '.v424TrTicketLow[hidden]{display:none !important}' +
      'html[data-theme="dark"] .v424TrTicket{background:#3B3413;border-color:#FBBF24;color:#FDE68A}' +
      'html[data-theme="dark"] .v424TrTicket.low{background:#4A2A0A;border-color:#FB923C;color:#FDBA74}' +
      'html[data-theme="dark"] .v424TrTicket.empty{background:#4C1D1D;border-color:#F87171;color:#FECACA}';
    /* 151 예약 대화방 통화 바 */
    s += '.v424RoomCalls{display:flex;gap:5px;align-items:center;padding:6px 8px;border-bottom:1.5px solid rgba(128,128,128,.22);background:#FFF9E3;box-sizing:border-box;flex-wrap:nowrap}' +
      'html[data-theme="dark"] .v424RoomCalls{background:#1C2028;border-bottom-color:#2B313C}' +
      '.v424CallBtn{flex:1 1 0;min-width:0;min-height:38px;border-radius:11px;border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:3px;padding:0 4px;line-height:1;overflow:hidden}' +
      '.v424CallBtn.trans{border-color:#1D4ED8;background:linear-gradient(135deg,#93C5FD,#3B82F6);color:#0B1B3A}' +
      '.v424CallBtn.ai{border-color:#94A3B8;background:#F1F5F9;color:#334155}' +
      '.v424CallBtn.ai::after{content:"";flex:none;width:7px;height:7px;border-radius:50%;background:#94A3B8}' +
      '.v424CallBtn.ai.on{border-color:#16A34A;background:#DCFCE7;color:#14532D}' +
      '.v424CallBtn.ai.on::after{background:#16A34A}' +
      'html[data-theme="dark"] .v424CallBtn.ai{background:#232A36;border-color:#475569;color:#CBD5E1}' +
      'html[data-theme="dark"] .v424CallBtn.ai::after{background:#64748B}' +
      'html[data-theme="dark"] .v424CallBtn.ai.on{background:#052E16;border-color:#16A34A;color:#BBF7D0}' +
      'html[data-theme="dark"] .v424CallBtn.ai.on::after{background:#4ADE80}' +
      '.v424CallBtn.disabled,.v424CallBtn[disabled]{opacity:.45;filter:grayscale(.4);cursor:not-allowed}' +
      '.v424CallBtn:active{transform:scale(.98)}' +
      'html[data-theme="dark"] .v424CallBtn{color:#2B1D00}' +
      'html[data-theme="dark"] .v424CallBtn.trans{color:#0B1B3A}' +
      '#v424ShopCall{position:absolute !important;right:14px !important;bottom:calc(100% + 8px) !important;z-index:12;min-height:38px;padding:0 13px;border-radius:999px;border:1.5px solid #1D4ED8;background:linear-gradient(135deg,#93C5FD,#3B82F6);color:#0B1B3A;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap;box-shadow:0 4px 14px rgba(29,78,216,.3);line-height:1}' +
      '#v424ShopCall.disabled,#v424ShopCall[disabled]{opacity:.48;filter:grayscale(.4);cursor:not-allowed}' +
      '#v424ShopCall:active{transform:scale(.97)}';
    /* 50 추천인 카드 */
    s += '#v424RefCard{margin:0 0 10px;padding:10px 11px;border:1.5px solid #F59E0B;border-radius:14px;background:linear-gradient(180deg,#FFFBEB,#FFFFFF);box-sizing:border-box}' +
      'html[data-theme="dark"] #v424RefCard{background:#1B1F28;border-color:#B45309}' +
      '.v424RefHead{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:900;color:var(--ink,#111318)}' +
      '.v424RefBadge{margin-left:auto;font-size:10px;font-weight:900;padding:2px 7px;border-radius:999px;background:#FEF3C7;border:1px solid #F59E0B;color:#92400E;white-space:nowrap}' +
      '.v424RefDesc{margin:4px 0 8px;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
      '.v424RefRow{display:flex;gap:6px;align-items:center}' +
      '#v424RefInput{flex:1 1 auto;min-width:0;min-height:38px;border:1.5px solid var(--line,#CBD5E1);border-radius:10px;padding:0 9px;font-family:inherit;font-size:12.5px;font-weight:800;background:var(--bg,#fff);color:inherit;box-sizing:border-box}' +
      '#v424RefApply,#v424RefQrBtn{flex:none;min-height:38px;padding:0 12px;border-radius:10px;border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
      '#v424RefQrBtn{background:var(--bg,#fff);color:#B45309}' +
      '#v424RefApply[disabled],#v424RefQrBtn[disabled]{opacity:.45;cursor:not-allowed}' +
      '#v424RefStatus{margin-top:6px;font-size:11px;font-weight:800;line-height:1.4;color:#166534;word-break:break-word;min-height:0}' +
      '#v424RefStatus.warn{color:#9A3412}' +
      '#v424RefStatus.on{color:#166534}' +
      '#v424RefCard.locked #v424RefInput{opacity:.8}' +
      '#v424PriceRow{margin:0 0 10px}' +
      '#v424PriceRowBtn{width:100%;min-height:42px;border:1.5px solid #1D4ED8;border-radius:12px;background:linear-gradient(135deg,#DBEAFE,#93C5FD);color:#0B1B3A;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
      'html[data-theme="dark"] #v424PriceRowBtn{background:#1E3A8A;color:#DBEAFE;border-color:#60A5FA}' +
      '#v424RefBanner{position:fixed;left:10px;right:10px;top:8px;z-index:100150;display:none;align-items:center;gap:8px;padding:9px 12px;border-radius:14px;border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.3;box-shadow:0 8px 24px rgba(0,0,0,.28);cursor:pointer;box-sizing:border-box}' +
      '#v424RefBanner.on{display:flex}';
    /* 공통 오버레이·시트 */
    s += '.v424Ov{position:fixed;inset:0;z-index:100300;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(8,10,16,.58);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;box-sizing:border-box}' +
      '.v424Ov[hidden]{display:none !important}' +
      '.v424Card{width:min(430px,100%);max-height:88vh;overflow-y:auto;border-radius:20px;background:#FFFFFF;color:#111318;padding:16px 15px 14px;box-shadow:0 20px 60px rgba(0,0,0,.45);box-sizing:border-box;-webkit-overflow-scrolling:touch}' +
      'html[data-theme="dark"] .v424Card{background:#1B1F28;color:#F2F4F8}' +
      '.v424Head{display:flex;align-items:center;gap:8px;margin:0 0 8px}' +
      '.v424Head h4{flex:1;min-width:0;margin:0;font-size:16px;font-weight:900;line-height:1.3;word-break:keep-all}' +
      '.v424X{flex:none;width:32px;height:32px;border-radius:10px;border:1px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;line-height:1}' +
      '.v424Note{margin:0 0 8px;font-size:12.5px;font-weight:800;line-height:1.5;color:#1E3A8A;word-break:keep-all}' +
      'html[data-theme="dark"] .v424Note{color:#93C5FD}' +
      '.v424Small{margin:4px 0 0;font-size:11px;font-weight:700;line-height:1.45;color:#64748B;word-break:keep-all}' +
      'html[data-theme="dark"] .v424Small{color:#9AA4B5}' +
      '.v424Sec{border:1.5px solid rgba(128,128,128,.26);border-radius:14px;padding:10px 11px;margin:0 0 8px;background:rgba(128,128,128,.06)}' +
      '.v424Sec b{display:block;font-size:13px;font-weight:900;margin:0 0 5px;line-height:1.35}' +
      '.v424Sec p{margin:3px 0;font-size:12px;font-weight:700;line-height:1.5;word-break:keep-all}' +
      '.v424Sec p.v424Hi{font-weight:900;color:#B45309}' +
      'html[data-theme="dark"] .v424Sec p.v424Hi{color:#FBBF24}' +
      '.v424Cur{font-style:normal;font-size:11px;font-weight:900;padding:2px 7px;border-radius:999px;background:#DBEAFE;color:#1D4ED8;margin-left:4px}' +
      'html[data-theme="dark"] .v424Cur{background:#1E3A8A;color:#BFDBFE}' +
      '.v424TkRemain{display:flex;align-items:center;gap:8px;padding:9px 11px;border-radius:13px;background:#FFF7DC;border:1.5px solid #F59E0B;margin:0 0 8px}' +
      'html[data-theme="dark"] .v424TkRemain{background:#3B3413;border-color:#FBBF24}' +
      '.v424TkRemain span{font-size:11.5px;font-weight:800;opacity:.8}' +
      '.v424TkRemain b{font-size:15px;font-weight:900}' +
      '.v424TkRemain small{margin-left:auto;font-size:12px;font-weight:800;font-variant-numeric:tabular-nums}' +
      '.v424TkOpts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:0 0 8px}' +
      '.v424TkOpt{border:1.5px solid #F59E0B;border-radius:13px;padding:9px 8px;background:#FFFDF5;display:flex;flex-direction:column;gap:3px;align-items:flex-start;box-sizing:border-box}' +
      'html[data-theme="dark"] .v424TkOpt{background:#232833;border-color:#B45309}' +
      '.v424TkOpt span{font-size:11.5px;font-weight:900;opacity:.8}' +
      '.v424TkOpt b{font-size:17px;font-weight:900;line-height:1.15}' +
      '.v424TkOpt s{font-size:11px;font-weight:700;opacity:.55}' +
      '.v424Btns{display:flex;gap:7px;margin-top:8px}' +
      '.v424Btns button{flex:1 1 0;min-height:46px}' +
      '.v424Primary{width:100%;min-height:46px;border-radius:13px;border:1.5px solid #171200;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
      '.v424Ghost{border-radius:13px;border:1.5px solid rgba(128,128,128,.45);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;min-height:46px;display:inline-flex;align-items:center;justify-content:center;padding:0 12px;box-sizing:border-box}' +
      '.v424Input{width:100%;min-height:42px;border:1.5px solid rgba(128,128,128,.4);border-radius:11px;padding:0 10px;font-family:inherit;font-size:13px;font-weight:800;background:transparent;color:inherit;box-sizing:border-box}' +
      '.v424PremTable{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;margin-top:6px}' +
      '.v424PremCell{border:1px solid rgba(128,128,128,.3);border-radius:9px;padding:5px 2px;text-align:center;font-size:10px;font-weight:800;line-height:1.3}' +
      '.v424PremCell b{display:block;font-size:11px;margin-top:2px;font-weight:900}' +
      '.v424OwnerSw button{width:100%;min-height:40px;border-radius:11px;border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;margin-top:6px}' +
      '.v424OwnerSw button[data-v424-on="0"]{background:transparent;color:inherit;border-color:rgba(128,128,128,.45)}' +
      '.v424CallState{display:flex;flex-direction:column;align-items:center;gap:8px;padding:14px 6px 6px;text-align:center}' +
      '.v424CallIco{width:64px;height:64px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:28px;background:linear-gradient(135deg,#FFD43B,#F59E0B);border:2px solid #171200}' +
      '.v424CallIco.trans{background:linear-gradient(135deg,#93C5FD,#3B82F6);border-color:#1D4ED8}' +
      '.v424CallName{font-size:15px;font-weight:900;line-height:1.35;word-break:keep-all}' +
      '.v424CallSub{font-size:12.5px;font-weight:800;line-height:1.5;color:#475569;word-break:keep-all}' +
      'html[data-theme="dark"] .v424CallSub{color:#BAC2CF}' +
      '.v424ProBox{margin:0 0 10px}' +
      '.v424ProBox > b{display:block;font-size:12.5px;font-weight:900;margin:0 0 6px;color:#B45309}' +
      'html[data-theme="dark"] .v424ProBox > b{color:#FBBF24}' +
      '#v424ProBox{margin:0 0 10px}';
    /* 3분할 · 2분할 세로 구분선 — 현재 테마 파란색 */
    s += 'html.v403Split #v389Win.v417InSlot,html.v403Split #ch3App.v417InSlot,html.v403Split #v417Pos.v417InSlot,html.v403Split #v381OwnerModal.v417InSlot,html.v403Split #v400HwWin.v417InSlot{box-sizing:border-box !important}' +
      'html.v403Split #v389Win.v417InSlot.v417Br,html.v403Split #ch3App.v417InSlot.v417Br,html.v403Split #v417Pos.v417InSlot.v417Br,html.v403Split #v381OwnerModal.v417InSlot.v417Br,html.v403Split #v400HwWin.v417InSlot.v417Br{border-right:2px solid var(--v422theme,#2563EB) !important}' +
      'html.v403Split #v389Win.v417InSlot.v417Bb,html.v403Split #ch3App.v417InSlot.v417Bb,html.v403Split #v417Pos.v417InSlot.v417Bb,html.v403Split #v381OwnerModal.v417InSlot.v417Bb,html.v403Split #v400HwWin.v417InSlot.v417Bb{border-bottom:2px solid var(--v422theme,#2563EB) !important}' +
      'html.v403Split #ch3App.v417InSlot{box-shadow:inset 2px 0 0 0 var(--v422theme,#2563EB),inset -2px 0 0 0 var(--v422theme,#2563EB) !important}' +
      'html.v403Split #v417Pos.v417InSlot{box-shadow:inset 2px 0 0 0 var(--v422theme,#2563EB) !important}' +
      'html.v403Split.v404Stack #ch3App.v417InSlot,html.v403Split.v404Stack #v417Pos.v417InSlot{box-shadow:inset 0 2px 0 0 var(--v422theme,#2563EB) !important}' +
      /* 슬롯 호스팅이 아닌 예전 분할 규칙도 테마색으로 */
      'html.v403Split #v389Win,html.v403Split #v389Win.v389Max{border-right:2px solid var(--v422theme,#2563EB) !important}' +
      'html.v403Split #ch3App{border-left:2px solid var(--v422theme,#2563EB) !important}' +
      'html.v403Split #v417Pos{border-left:2px solid var(--v422theme,#2563EB) !important}' +
      'html.v403Split.v404Split2 #v389Win{border-right:2px solid var(--v422theme,#2563EB) !important}' +
      'html.v403Split.v404Split2 #v400HwWin{border-left:2px solid var(--v422theme,#2563EB) !important;border-right:0 !important}' +
      'html.v403Split.v404Stack #v389Win,html.v403Split.v404Stack #v400HwWin{border-bottom:2px solid var(--v422theme,#2563EB) !important}';
    return s;
  }
  function ensureCss424() {
    if (el('v424Css')) return;
    var st = document.createElement('style'); st.id = 'v424Css'; st.textContent = css424();
    (document.head || document.documentElement).appendChild(st);
  }

  /* =====================================================================
     154 — 번역기 잔여 티켓 시간
     ===================================================================== */
  function ch3TicketMinutes() {
    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.tickets === 'function') { var tk = JB_CH3_MESSENGER.tickets(); if (tk && typeof tk.minutes === 'number') return tk.minutes; } } catch (e0) { }
    try { var raw = localStorage.getItem(LS_CH3_TICKETS); if (raw) { var o = JSON.parse(raw); if (o && typeof o.minutes === 'number') return o.minutes; } } catch (e1) { }
    return null;
  }
  function ticketRemainMs() {
    try { if (typeof window.jb424TicketRemainMs === 'function') { var hv = Number(window.jb424TicketRemainMs()); if (isFinite(hv)) return Math.max(0, hv); } } catch (e0) { }
    var run = lsJson(LS_TICKET_RUN, null);
    if (run && typeof run.ms === 'number') {
      var elapsed = Date.now() - Number(run.at || 0); if (elapsed < 0) elapsed = 0;
      return Math.max(0, run.ms - elapsed);
    }
    var sim = lsGet(LS_TICKET_SIM);
    if (sim !== '') { var n = Number(sim); if (isFinite(n)) return Math.max(0, n); }
    var owner = lsGet(LS_OWNER_HF);
    if (owner !== '') { var n2 = Number(owner); if (isFinite(n2)) return Math.max(0, n2); }
    var mins = ch3TicketMinutes();
    if (mins == null) mins = 120;
    return Math.max(0, mins) * 60000;
  }
  function setTicketRemainMs(ms, run) {
    ms = Math.max(0, Number(ms) || 0);
    if (run) { lsJsonSet(LS_TICKET_RUN, { ms: ms, at: Date.now() }); try { localStorage.removeItem(LS_TICKET_SIM); } catch (e0) { } }
    else { lsSet(LS_TICKET_SIM, String(ms)); try { localStorage.removeItem(LS_TICKET_RUN); } catch (e1) { } }
    try { tickTicket154(); } catch (e2) { }
    return ms;
  }
  function clearTicketRemainSim() { try { localStorage.removeItem(LS_TICKET_SIM); localStorage.removeItem(LS_TICKET_RUN); } catch (e) { } try { tickTicket154(); } catch (e2) { } }
  function deductTicketMinute() {
    var hook = false; try { hook = (typeof window.jb424TicketRemainMs === 'function'); } catch (e0) { }
    var run = lsJson(LS_TICKET_RUN, null);
    if (!hook && run && typeof run.ms === 'number') {
      run.ms = Math.max(0, run.ms - 60000); run.at = Date.now(); lsJsonSet(LS_TICKET_RUN, run); return run.ms;
    }
    var sim = lsGet(LS_TICKET_SIM);
    if (!hook && sim !== '') { var nv = Math.max(0, (Number(sim) || 0) - 60000); lsSet(LS_TICKET_SIM, String(nv)); return nv; }
    var owner = lsGet(LS_OWNER_HF);
    if (!hook && owner !== '') { var ov = Math.max(0, (Number(owner) || 0) - 60000); lsSet(LS_OWNER_HF, String(ov)); return ov; }
    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.ticketUse === 'function') JB_CH3_MESSENGER.ticketUse(1, 'ticketUsedCall'); } catch (e1) { }
    return ticketRemainMs();
  }
  function fmtClock424(ms) {
    var s = Math.floor(Math.max(0, ms) / 1000);
    return pad2(Math.floor(s / 3600)) + ':' + pad2(Math.floor((s % 3600) / 60)) + ':' + pad2(s % 60);
  }
  function ticketMainLabel(ms) {
    if (ms <= 0) return t424('ticketZero');
    var h = Math.floor(ms / 3600000), m = Math.floor((ms % 3600000) / 60000), sec = Math.floor((ms % 60000) / 1000);
    if (h > 0) return t424('ticketRemainHM', { h: h, m: m });
    if (m > 0) return t424('ticketRemain', { n: m });
    return t424('ticketRemainSec', { n: sec });
  }
  function coversViewport424(e) {
    try { if (!e) return false; var r = e.getBoundingClientRect(); var w = window.innerWidth || 0, h = window.innerHeight || 0; return r.width >= w * 0.88 && r.height >= h * 0.75; } catch (e0) { return false; }
  }
  function translatorVisible424() {
    try {
      var wrap = qs('.wrap'); if (!wrap) return false;
      if (document.documentElement.classList.contains('v403Split')) return false;
      var st = getComputedStyle(wrap); if (st.display === 'none' || st.visibility === 'hidden') return false;
      var r = wrap.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) return false;
      var ch3 = el('ch3App'); if (ch3 && !ch3.hidden && getComputedStyle(ch3).display !== 'none' && coversViewport424(ch3)) return false;
      var ai = el('aiModal'); if (ai && !ai.hidden && coversViewport424(ai)) return false;
      var ow = el('v389Win'); if (ow && !ow.hidden && coversViewport424(ow)) return false;
      return true;
    } catch (e) { return false; }
  }
  function ensureTrTicketWrap() {
    var wrap = el('v424TrTicketWrap');
    if (wrap) return wrap;
    wrap = document.createElement('div'); wrap.id = 'v424TrTicketWrap'; wrap.className = 'v424TrTicketWrap';
    wrap.innerHTML = '<button type="button" id="v424TrTicket" class="v424TrTicket">' +
      '<span class="v424TrTkIco" aria-hidden="true">🎫</span>' +
      '<span class="v424TrTkMain" id="v424TrTicketMain"></span>' +
      '<span class="v424TrTkTime" id="v424TrTicketTime"></span>' +
      '</button>' +
      '<button type="button" id="v424TrTicketLow" class="v424TrTicketLow" hidden></button>';
    /* 번역기 입력칸 위 줄(#inPanelTop) 오른쪽 — 첫 실행 QR 힌트 말풍선에 가리지 않고 항상 보인다 */
    var top = el('inPanelTop');
    if (top) { top.appendChild(wrap); return wrap; }
    var brand = qs('.wrap .brand') || qs('header .brand');
    if (!brand) return null;
    brand.appendChild(wrap);
    return wrap;
  }
  function tickTicket154() {
    var wrap = ensureTrTicketWrap(); if (!wrap) return;
    if (!translatorVisible424()) { if (wrap.style.display !== 'none') wrap.style.display = 'none'; return; }
    if (wrap.style.display === 'none') wrap.style.display = '';
    var ms = ticketRemainMs();
    var main = el('v424TrTicketMain'), time = el('v424TrTicketTime'), badge = el('v424TrTicket'), lowBtn = el('v424TrTicketLow');
    if (!main || !time || !badge || !lowBtn) return;
    var low = ms > 0 && ms <= 300000, zero = ms <= 0;
    var cls = 'v424TrTicket' + (zero ? ' empty' : (low ? ' low' : ''));
    if (badge.className !== cls) badge.className = cls;
    var txt = ticketMainLabel(ms); if (main.textContent !== txt) main.textContent = txt;
    var clk = fmtClock424(ms); if (time.textContent !== clk) time.textContent = clk;
    var showLow = low || zero;
    if (lowBtn.hidden !== !showLow) lowBtn.hidden = !showLow;
    var lb = t424('ticketCharge'); if (lowBtn.textContent !== lb) lowBtn.textContent = lb;
    var aria = txt + ' · ' + clk + ' · ' + t424('ticketSheetTitle');
    if (badge.getAttribute('aria-label') !== aria) badge.setAttribute('aria-label', aria);
    badge.setAttribute('data-v424-low', showLow ? '1' : '0');
    badge.setAttribute('data-v424-ms', String(Math.round(ms)));
  }
  function ticketOptHtml424(cur, mins) {
    var c = CURRENCIES[cur] || CURRENCIES.USD;
    var name = mins === '30' ? t424('ticket30Name') : t424('ticket60Name');
    var open = mins === '30' ? c.open30 : c.open60;
    var reg = mins === '30' ? c.reg30 : c.reg60;
    return '<div class="v424TkOpt" data-v424-tkopt="' + mins + '"><span>' + esc(name) + '</span><b>' + esc(open) + '</b><s>' + esc(t424('regShort')) + ' ' + esc(reg) + '</s></div>';
  }
  function openTicketSheet424(noteKey) {
    var ov = ensureOverlay('v424TicketSheet');
    var cur = currency424();
    var remain = ticketRemainMs();
    var mins = Math.floor(remain / 60000);
    ov.innerHTML = '<div class="v424Card" role="dialog" aria-modal="true" aria-label="' + esc(t424('ticketSheetTitle')) + '">' +
      headHtml('ticketSheetTitle', 'v424TicketSheetTitle') +
      (noteKey ? '<p class="v424Note" id="v424TicketSheetNote">' + esc(t424(noteKey)) + '</p>' : '') +
      '<div class="v424TkRemain"><span>' + esc(t424('ticketLabel')) + '</span><b id="v424TicketSheetRemain">' + esc(t424('ticketRemainMin', { n: mins })) + '</b><small>' + esc(fmtClock424(remain)) + '</small></div>' +
      '<div class="v424Sec" data-v424-sec="user">' +
        '<b>' + esc(t424('userPriceHead')) + '<em class="v424Cur" id="v424TicketSheetCur">' + esc(cur) + '</em></b>' +
        '<div id="v424TicketSheetUserLine">' + esc(userPriceLine424(cur)) + '</div>' +
        '<p class="v424Small">' + esc(t424('userCurHint')) + '</p>' +
      '</div>' +
      '<div class="v424TkOpts" id="v424TicketOpts">' + ticketOptHtml424(cur, '30') + ticketOptHtml424(cur, '60') + '</div>' +
      '<button type="button" class="v424Primary" id="v424TicketSheetBuy" data-v424-buy="1">' + esc(t424('ticketBuyGo')) + '</button>' +
      '<p class="v424Small" style="margin-top:6px">' + esc(t424('ticketPaySoon')) + '</p>' +
      '</div>';
    ov.hidden = false;
    try { window.__v424TicketSheetOpen = { at: Date.now(), cur: cur, remain: remain }; } catch (e) { }
    return true;
  }

  /* =====================================================================
     151 — 예약 대화방 무료 통화 · 번역 통화
     ===================================================================== */
  function callAcceptOn424() { var v = lsGet(LS_CALL_ACCEPT); return v === '' ? true : v !== '0'; }
  /* v426 164: AI 자동 응답 ON/OFF (기본 OFF · 통화 허용 여부와 무관하게 토글 가능 · 실제 답장 생성은 AI 비서 단계) */
  function aiAutoReplyOn424() { return lsGet(LS_AI_AUTOREPLY) === '1'; }
  function setAiAutoReply424(on) {
    var v = !!on; lsSet(LS_AI_AUTOREPLY, v ? '1' : '0');
    try { window.__v424AiAutoReplyLog = window.__v424AiAutoReplyLog || []; window.__v424AiAutoReplyLog.push({ on: v, at: Date.now() }); } catch (e0) { }
    try { tickRoomCalls151(); } catch (e1) { }
    return v;
  }
  try {
    window.jb424AiAutoReply = {
      on: aiAutoReplyOn424,
      set: function (v) { return setAiAutoReply424(v); },
      toggle: function () { var n = setAiAutoReply424(!aiAutoReplyOn424()); try { toast(t424(n ? 'callAiOn' : 'callAiOff')); } catch (e0) { } return n; },
      LS: LS_AI_AUTOREPLY
    };
  } catch (eH0) { }
  function setCallAccept424(on) {
    lsSet(LS_CALL_ACCEPT, on ? '1' : '0');
    try { window.__v424CallAcceptLog = window.__v424CallAcceptLog || []; window.__v424CallAcceptLog.push({ on: !!on, at: Date.now() }); } catch (e) { }
    try { tickRoomCalls151(); tickShopCall151(); } catch (e2) { }
    return !!on;
  }
  function bookingStatus424() {
    try { var s = (window.jb381 && jb381.room && jb381.room.state) ? jb381.room.state() : null; return s ? { roomId: s.roomId, role: s.role, status: s.status, booking: s.booking, shopName: s.shopName, shopId: s.shopId } : null; } catch (e) { return null; }
  }
  function callAllowed424(status, role) {
    if (role === 'owner') return true;
    if (status === 'approved') return true;
    return callAcceptOn424();
  }
  function hasApprovedBooking424(shopId) {
    try { if (typeof window.jb424HasApprovedBooking === 'function') return !!window.jb424HasApprovedBooking(shopId); } catch (e0) { }
    try {
      var R = (window.jb381 && jb381.book && jb381.book.state) ? jb381.book.state() : null;
      var arr = (R && (R.mine || R.bookings)) || [];
      for (var i = 0; i < arr.length; i++) {
        var b = arr[i] || {};
        if (String(b.status || '') === 'approved' && (!shopId || String(b.shopId || '') === String(shopId))) return true;
      }
    } catch (e1) { }
    return false;
  }
  function peerName424() {
    var bs = bookingStatus424(); if (!bs) return '';
    try {
      var b = bs.booking || {};
      if (bs.role === 'owner') return String((b.userCard && (b.userCard.name || b.userCard.nickname)) || b.userName || '') || t424('guestName');
      return String(bs.shopName || b.shopName || (bs.shopId ? '' : '') || '');
    } catch (e) { return ''; }
  }
  function shopName424() {
    try { var R = (window.jb381 && jb381.book && jb381.book.state) ? jb381.book.state() : null; return R && R.shop ? String(R.shop.name || '') : ''; } catch (e) { return ''; }
  }
  function tickRoomCalls151() {
    var rm = el('v381RoomModal'); if (!rm || rm.hidden) return;
    var head = rm.querySelector ? rm.querySelector('.v393RoomHead') : null; if (!head || !head.parentNode) return;
    var bar = el('v424RoomCalls');
    if (!bar) {
      bar = document.createElement('div'); bar.id = 'v424RoomCalls'; bar.className = 'v424RoomCalls';
      bar.innerHTML = '<button type="button" class="v424CallBtn free" id="v424CallFree"></button>' +
        '<button type="button" class="v424CallBtn trans" id="v424CallTrans"></button>' +
        '<button type="button" class="v424CallBtn ai" id="v424CallAi" aria-pressed="false"></button>';
    }
    if (bar.parentNode !== head.parentNode || bar.previousSibling !== head) {
      /* v426 167: 통화 줄이 헤더 아래에 늦게 붙으면 스크롤 영역 높이가 줄어 맨 아래 위치가 51px 어긋난다 — 맨 아래를 보고 있었으면 다시 맨 아래로 */
      var scb167 = document.getElementById('v393RoomScroll'); var nearB167 = false;
      try { nearB167 = !!(scb167 && scb167.scrollTop > 0 && (scb167.scrollHeight - scb167.clientHeight - scb167.scrollTop) <= 90); } catch (eSb167) { }
      head.parentNode.insertBefore(bar, head.nextSibling);
      try { if (nearB167) scb167.scrollTop = scb167.scrollHeight; } catch (eSc167) { }
    }
    var bs = bookingStatus424();
    var allowed = bs ? callAllowed424(bs.status, bs.role) : callAcceptOn424();
    var bf = el('v424CallFree'), bt = el('v424CallTrans'), ba = el('v424CallAi'); if (!bf || !bt) return;
    var lf = '📞 ' + t424('callFree'), lt = '🌐 ' + t424('callTrans'), la = '🤖 ' + t424('callAi');
    if (bf.textContent !== lf) bf.textContent = lf;
    if (bt.textContent !== lt) bt.textContent = lt;
    if (ba) {
      if (ba.textContent !== la) ba.textContent = la;
      var aiOn = aiAutoReplyOn424();
      ba.setAttribute('aria-pressed', aiOn ? 'true' : 'false');
      ba.setAttribute('aria-label', t424('callAi') + ' ' + (aiOn ? 'ON' : 'OFF'));
      ba.setAttribute('title', t424('callAi') + ' · ' + (aiOn ? 'ON' : 'OFF'));
      if (aiOn) ba.classList.add('on'); else ba.classList.remove('on');
    }
    bf.disabled = !allowed; bt.disabled = !allowed;
    if (allowed) {
      bf.classList.remove('disabled'); bt.classList.remove('disabled');
      bf.removeAttribute('aria-disabled'); bt.removeAttribute('aria-disabled');
      bf.removeAttribute('title'); bt.removeAttribute('title');
    } else {
      bf.classList.add('disabled'); bt.classList.add('disabled');
      bf.setAttribute('aria-disabled', 'true'); bt.setAttribute('aria-disabled', 'true');
      bf.setAttribute('title', t424('callNeedConfirm')); bt.setAttribute('title', t424('callNeedConfirm'));
    }
    bar.setAttribute('data-v424-allowed', allowed ? '1' : '0');
  }
  function tickShopCall151() {
    /* 가게 상세 하단 CTA 바 위에 떠 있는 [📞 통화 문의] 알약 — 바 폭을 잡아먹지 않게 position:absolute (sticky 바 기준) */
    var bar = el('v386CtaBar'); if (!bar) return;
    if (el('v393MineCta') || el('v386CtaManage')) { var old = el('v424ShopCall'); if (old && old.parentNode) old.parentNode.removeChild(old); return; }
    var btn = el('v424ShopCall');
    if (!btn) {
      btn = document.createElement('button'); btn.type = 'button'; btn.id = 'v424ShopCall'; btn.className = 'v424ShopCall';
      bar.appendChild(btn);
    } else if (btn.parentNode !== bar) bar.appendChild(btn);
    var R = null; try { R = (window.jb381 && jb381.book && jb381.book.state) ? jb381.book.state() : null; } catch (e0) { }
    var shopId = R && R.shop ? String(R.shop.shopId || '') : '';
    var allowed = callAcceptOn424() || hasApprovedBooking424(shopId);
    var lab = '📞 ' + t424('callInquiry');
    if (btn.textContent !== lab) btn.textContent = lab;
    btn.disabled = !allowed;
    if (allowed) { btn.classList.remove('disabled'); btn.removeAttribute('aria-disabled'); btn.removeAttribute('title'); }
    else { btn.classList.add('disabled'); btn.setAttribute('aria-disabled', 'true'); btn.setAttribute('title', t424('callNeedConfirm')); }
    btn.setAttribute('data-v424-allowed', allowed ? '1' : '0');
    btn.setAttribute('data-v424-shop', shopId);
  }
  function renderCallSheet424(kind, name, state) {
    var ov = ensureOverlay('v424CallSheet');
    var title = '', sub = '', btns = '';
    if (state === 'waiting') {
      title = t424('callNoPeerTitle'); sub = t424('callNoPeer');
      btns = '<button type="button" class="v424Primary" data-v424-close="1">' + esc(t424('close')) + '</button>';
    } else if (state === 'connected') {
      title = name ? t424('callConnecting', { name: name }) : t424('callConnectingAny');
      sub = t424('callConnected');
      btns = '<button type="button" class="v424Primary" id="v424CallEnd">' + esc(t424('callEnd')) + '</button>';
    } else {
      title = name ? t424('callConnecting', { name: name }) : t424('callConnectingAny');
      sub = t424('callConnectingAny');
      btns = '<button type="button" class="v424Primary" id="v424CallEnd">' + esc(t424('callEnd')) + '</button>';
    }
    ov.innerHTML = '<div class="v424Card" role="dialog" aria-modal="true" data-v424-callkind="' + esc(kind) + '" data-v424-callstate="' + esc(state) + '">' +
      '<div class="v424Head"><h4 id="v424CallKindTitle">' + esc(kind === 'trans' ? t424('callTrans') : t424('callFree')) + '</h4>' +
      '<button type="button" class="v424X" data-v424-close="1" aria-label="' + esc(t424('close')) + '">✕</button></div>' +
      '<div class="v424CallState">' +
        '<div class="v424CallIco' + (kind === 'trans' ? ' trans' : '') + '" aria-hidden="true">' + (kind === 'trans' ? '🌐' : '📞') + '</div>' +
        '<div class="v424CallName" id="v424CallSheetTitle">' + esc(title) + '</div>' +
        '<div class="v424CallSub" id="v424CallSheetSub">' + esc(sub) + '</div>' +
      '</div>' +
      '<div style="margin-top:10px">' + btns + '</div>' +
      '</div>';
    ov.hidden = false;
    try { window.__v424CallSheet = { kind: kind, name: name || '', state: state, at: Date.now() }; } catch (e) { }
    return true;
  }
  function closeCallSheet424() {
    var ov = el('v424CallSheet');
    try { if (startCall424._tmr) clearTimeout(startCall424._tmr); } catch (e0) { }
    if (ov) ov.hidden = true;
    try { window.__v424CallLog = window.__v424CallLog || []; window.__v424CallLog.push({ kind: 'end', at: Date.now(), stage: 'ended' }); } catch (e1) { }
    toast(t424('callEnded'));
  }
  function startCall424(kind, name) {
    try { window.__v424CallLog = window.__v424CallLog || []; window.__v424CallLog.push({ kind: kind, name: name || '', at: Date.now(), stage: 'start' }); } catch (e0) { }
    var connected = false;
    try { if (typeof window.jb424CallHook === 'function') connected = !!window.jb424CallHook({ kind: kind, name: name || '' }); } catch (e1) { }
    renderCallSheet424(kind, name, connected ? 'connected' : 'connecting');
    if (!connected) {
      try {
        if (startCall424._tmr) clearTimeout(startCall424._tmr);
        startCall424._tmr = setTimeout(function () {
          try {
            var ov = el('v424CallSheet');
            if (ov && !ov.hidden) {
              renderCallSheet424(kind, name, 'waiting');
              try { window.__v424CallLog.push({ kind: kind, name: name || '', at: Date.now(), stage: 'waiting' }); } catch (eL) { }
            }
          } catch (e2) { }
        }, 1200);
      } catch (e3) { }
    }
    return true;
  }
  function startTransCall424(name) {
    var bs = bookingStatus424();
    if (bs && !callAllowed424(bs.status, bs.role)) { toast(t424('callNeedConfirm')); return false; }
    var remain = ticketRemainMs();
    if (remain < 60000) { openTicketSheet424('callNeedTicket'); return false; }
    var ov = ensureOverlay('v424CallConfirm');
    ov.innerHTML = '<div class="v424Card" role="dialog" aria-modal="true" aria-label="' + esc(t424('callDeductTitle')) + '">' +
      headHtml('callDeductTitle', 'v424CallConfirmTitle') +
      '<p class="v424Note" id="v424CallConfirmDesc">' + esc(t424('callDeductDesc', { n: Math.floor(remain / 60000) })) + '</p>' +
      '<div class="v424TkRemain"><span>' + esc(t424('ticketLabel')) + '</span><b>' + esc(t424('ticketRemainMin', { n: Math.floor(remain / 60000) })) + '</b><small>' + esc(fmtClock424(remain)) + '</small></div>' +
      '<div class="v424Btns"><button type="button" class="v424Ghost" data-v424-close="1">' + esc(t424('cancel')) + '</button>' +
      '<button type="button" class="v424Primary" id="v424CallConfirmStart">' + esc(t424('callStart')) + '</button></div></div>';
    ov.hidden = false;
    try { window.__v424TransConfirm = { remain: remain, name: name || '', at: Date.now() }; } catch (e) { }
    return true;
  }

  /* =====================================================================
     50 — 추천인 코드 1회 등록 · BeeChat ID · QR · 스마트 QR
     ===================================================================== */
  function normRefCode(v) { return String(v == null ? '' : v).trim().replace(/^@+/, '').toLowerCase().slice(0, 24); }
  function validRefCode(code) { return /^[a-z0-9_]{3,24}$/.test(String(code || '')); }
  function referralGet() { var o = lsJson(LS_REF, null); return (o && typeof o === 'object' && o.code) ? o : null; }
  function resolveShop424(code) {
    var c = normRefCode(code); if (!c) return null;
    try { if (typeof window.jb424ResolveShop === 'function') { var r0 = window.jb424ResolveShop(c); if (r0) return r0; } } catch (e0) { }
    try { var map = window.jb424Shops; if (map && map[c]) return map[c]; } catch (e1) { }
    try {
      var R = (window.jb381 && jb381.book && jb381.book.state) ? jb381.book.state() : null;
      var list = (R && (R.shops || R.allShops)) || [];
      for (var i = 0; i < list.length; i++) {
        var s = list[i] || {};
        var ids = [s.beeId, s.beechatId, s.handle, s.shopId];
        for (var j = 0; j < ids.length; j++) {
          if (ids[j] && String(ids[j]).toLowerCase().replace(/^@/, '') === c) return { shopId: s.shopId || '', name: s.name || '' };
        }
      }
    } catch (e2) { }
    return null;
  }
  function referralRegister(codeRaw, opts) {
    opts = opts || {};
    var cur = referralGet();
    if (cur) { toast(t424('refAlready')); return { ok: false, why: 'already', code: cur.code, rec: cur }; }
    var code = normRefCode(codeRaw);
    if (!code) { toast(t424('refEmpty')); return { ok: false, why: 'empty' }; }
    if (!validRefCode(code)) { toast(t424('refInvalid')); return { ok: false, why: 'invalid' }; }
    var shop = resolveShop424(code);
    var rec = { code: code, shopId: shop ? String(shop.shopId || '') : '', shopName: shop ? String(shop.name || '') : '', at: Date.now(), source: opts.source || 'manual' };
    lsJsonSet(LS_REF, rec);
    try { localStorage.removeItem(LS_REF_PENDING); } catch (e0) { }
    toast(t424('refDone', { code: '@' + code }));
    try { window.__v424RefLog = window.__v424RefLog || []; window.__v424RefLog.push(rec); } catch (e1) { }
    try { paintRefCard424(); paintRefBanner424(); } catch (e2) { }
    return { ok: true, code: code, shop: shop, rec: rec };
  }
  function ensureRefCard() {
    if (el('v424RefCard')) return el('v424RefCard');
    var card = qs('#setModal .procard'); if (!card) return null;
    var c = document.createElement('div'); c.id = 'v424RefCard'; c.className = 'v424RefCard';
    c.innerHTML = '<div class="v424RefHead"><span aria-hidden="true">🎟️</span><b id="v424RefTitle"></b><span class="v424RefBadge" id="v424RefBadge"></span></div>' +
      '<p class="v424RefDesc" id="v424RefDesc"></p>' +
      '<div class="v424RefRow"><input id="v424RefInput" type="text" autocomplete="off" inputmode="text" maxlength="32">' +
      '<button type="button" id="v424RefApply"></button><button type="button" id="v424RefQrBtn"></button></div>' +
      '<div id="v424RefStatus" role="status"></div>';
    var anchor = el('v349SetVer') || el('v353PlanRow');
    if (anchor && anchor.parentNode === card) card.insertBefore(c, anchor.nextSibling);
    else card.insertBefore(c, card.firstChild);
    return c;
  }
  function paintRefCard424() {
    var c = ensureRefCard(); if (!c) return false;
    var title = el('v424RefTitle'), badge = el('v424RefBadge'), desc = el('v424RefDesc'), inp = el('v424RefInput'), ap = el('v424RefApply'), qr = el('v424RefQrBtn'), st = el('v424RefStatus');
    if (!title || !inp || !ap || !st) return false;
    var t1 = t424('refTitle'); if (title.textContent !== t1) title.textContent = t1;
    var b1 = t424('refOnceBadge'); if (badge && badge.textContent !== b1) badge.textContent = b1;
    var d1 = t424('refDesc'); if (desc && desc.textContent !== d1) desc.textContent = d1;
    var a1 = t424('refApply'); if (ap.textContent !== a1) ap.textContent = a1;
    var q1 = t424('refQr'); if (qr && qr.textContent !== q1) qr.textContent = q1;
    if (qr) qr.setAttribute('aria-label', t424('refScanTitle'));
    inp.setAttribute('placeholder', t424('refPh'));
    inp.setAttribute('aria-label', t424('refTitle'));
    var reg = referralGet();
    var pending = normRefCode(lsGet(LS_REF_PENDING));
    if (reg) {
      c.classList.add('locked');
      if (inp.value !== '@' + reg.code) inp.value = '@' + reg.code;
      inp.disabled = true; ap.disabled = true;
      var s1 = t424('refRegistered', { code: '@' + reg.code }) + (reg.shopName ? ' · ' + t424('refShopFound', { shop: reg.shopName }) : '') + ' · ' + t424('refLocked');
      if (st.textContent !== s1) st.textContent = s1;
      st.className = 'on';
    } else {
      c.classList.remove('locked');
      inp.disabled = false; ap.disabled = false;
      try {
        if (pending && document.activeElement !== inp && inp.getAttribute('data-v424-auto') !== pending && inp.value !== pending) {
          inp.value = pending; inp.setAttribute('data-v424-auto', pending);
        }
      } catch (e0) { }
      var s2 = pending ? t424('refPending', { code: '@' + pending }) : '';
      if (st.textContent !== s2) st.textContent = s2;
      st.className = pending ? 'warn' : '';
    }
    return true;
  }
  function paintRefBanner424() {
    var reg = referralGet();
    var pending = normRefCode(lsGet(LS_REF_PENDING));
    var b = el('v424RefBanner');
    if (reg || !pending) { if (b) b.classList.remove('on'); return false; }
    if (!b) {
      b = document.createElement('div'); b.id = 'v424RefBanner'; b.setAttribute('role', 'button'); b.setAttribute('tabindex', '0');
      (document.body || document.documentElement).appendChild(b);
    }
    var txt = t424('refBanner', { code: '@' + pending });
    if (b.textContent !== txt) b.textContent = txt;
    if (!b.classList.contains('on')) b.classList.add('on');
    return true;
  }
  function openSettingsRef424() {
    try {
      var sm = el('setModal');
      if (sm && sm.hidden) { var sb = el('setBtn'); if (sb) sb.click(); else sm.hidden = false; }
      setTimeout(function () { try { var c = el('v424RefCard'); if (c && c.scrollIntoView) c.scrollIntoView({ block: 'center' }); } catch (e0) { } }, 120); return true;
    } catch (e) { return false; }
  }
  function parseQrText424(text) {
    var raw = String(text == null ? '' : text).trim();
    var out = { code: '', shop: '' };
    if (!raw) return out;
    var qi = raw.indexOf('?');
    if (qi >= 0) {
      var q = raw.slice(qi + 1).split('#')[0].split('&');
      for (var i = 0; i < q.length; i++) {
        var kv = q[i].split('=');
        var k = decodeURIComponent(kv[0] || '').toLowerCase();
        var v = decodeURIComponent((kv.slice(1).join('=') || '').replace(/\+/g, ' '));
        if (k === 'shop') out.shop = v;
        else if (k === 'ref' || k === 'r' || k === 'referral') out.code = normRefCode(v);
      }
      if (out.code) return out;
    }
    if (/^@?[A-Za-z0-9_]{3,24}$/.test(raw)) out.code = normRefCode(raw);
    return out;
  }
  function applyQrText424(text) {
    var p = parseQrText424(text);
    if (p.shop) lsSet(LS_PENDING_SHOP, p.shop);
    if (!p.code) { toast(t424('refScanFail')); return { ok: false, why: 'noref' }; }
    var res = referralRegister(p.code, { source: 'qr' });
    if (res && res.ok && p.shop) {
      var rec = referralGet();
      if (rec && !rec.shopId) { rec.shopId = p.shop; lsJsonSet(LS_REF, rec); }
    }
    try { paintRefCard424(); paintRefBanner424(); } catch (e) { }
    return res;
  }
  function openQrSheet424() {
    var ov = ensureOverlay('v424QrSheet');
    ov.innerHTML = '<div class="v424Card" role="dialog" aria-modal="true" aria-label="' + esc(t424('refScanTitle')) + '">' +
      headHtml('refScanTitle', 'v424QrTitle') +
      '<p class="v424Note">' + esc(t424('refScanDesc')) + '</p>' +
      '<input id="v424QrText" class="v424Input" type="text" autocomplete="off" placeholder="' + esc(t424('refScanPh')) + '">' +
      '<div class="v424Btns" style="margin-top:8px">' +
        '<label class="v424Ghost v424FileLbl" for="v424QrFile">' + esc(t424('refQrPhoto')) + '</label>' +
        '<button type="button" class="v424Primary" id="v424QrCheck">' + esc(t424('refScanApply')) + '</button>' +
      '</div>' +
      '<input id="v424QrFile" type="file" accept="image/*" style="display:none">' +
      '<div id="v424QrResult" class="v424Small" role="status"></div>' +
      '</div>';
    ov.hidden = false;
    try { window.__v424QrOpen = true; } catch (e) { }
    return true;
  }
  function smartQrUrl424(shopId, ref) {
    var q = [];
    if (shopId) q.push('shop=' + encodeURIComponent(String(shopId)));
    if (ref) q.push('ref=' + encodeURIComponent(normRefCode(ref)));
    return 'https://june-bee.pages.dev/' + (q.length ? ('?' + q.join('&')) : '');
  }
  function applyUrlParams424(search) {
    var qs0 = String(search == null ? ((typeof location !== 'undefined' && location.search) || '') : search);
    var shop = '', ref = '';
    try {
      var q = qs0.replace(/^\?/, '').split('#')[0].split('&');
      for (var i = 0; i < q.length; i++) {
        var kv = q[i].split('=');
        var k = decodeURIComponent(kv[0] || '').toLowerCase();
        var v = decodeURIComponent((kv.slice(1).join('=') || '').replace(/\+/g, ' '));
        if (k === 'shop') shop = v;
        else if (k === 'ref' || k === 'r' || k === 'referral') ref = normRefCode(v);
      }
    } catch (e0) { }
    var out = { shop: shop, ref: ref, opened: false };
    if (shop) lsSet(LS_PENDING_SHOP, shop);
    if (ref) lsSet(LS_REF_PENDING, ref);
    if (shop || ref) {
      try {
        if (window.jb381 && jb381.book && typeof jb381.book.openShop === 'function' && shop) { jb381.book.openShop(shop); out.opened = true; }
      } catch (e1) { }
      try { if (window.jb424OpenShopHook && typeof window.jb424OpenShopHook === 'function') { out.opened = !!window.jb424OpenShopHook(shop, ref) || out.opened; } } catch (e2) { }
    }
    try { window.__v424UrlLog = window.__v424UrlLog || []; window.__v424UrlLog.push(out); } catch (e3) { }
    try { paintRefBanner424(); paintRefCard424(); } catch (e4) { }
    return out;
  }

  /* =====================================================================
     가격표 · 정책 UI 동기화
     ===================================================================== */
  function priceSectionsHtml424(cur, withIds) {
    var h = '';
    h += '<div class="v424Sec v424SecPrem" data-v424-sec="prem"><b>' + esc(t424('secPrem')) + '</b>' +
      '<div class="v424PremTable" id="v424PremTable">';
    for (var i = 0; i < PREMIUM_ANNUAL.length; i++) {
      h += '<div class="v424PremCell" data-v424-cur="' + PREMIUM_ANNUAL[i].code + '"><span>' + esc(PREMIUM_ANNUAL[i].code) + '</span><b>' + esc(PREMIUM_ANNUAL[i].price) + '</b></div>';
    }
    h += '</div><p class="v424Small">' + esc(t424('proOverseasHold')) + '</p></div>';

    h += '<div class="v424Sec v424SecShop" data-v424-sec="shop"><b>' + esc(t424('secShop')) + '</b>' +
      '<p>' + esc(t424('shopPolicy1')) + '</p>' +
      '<p>' + esc(t424('shopPolicy2')) + '</p>' +
      '<p class="v424Hi">' + esc(t424('shopWeek')) + '</p>' +
      '<p class="v424Hi">' + esc(t424('shopMonth')) + '</p></div>';

    h += '<div class="v424Sec v424SecOwner" data-v424-sec="owner"><b>' + esc(t424('secOwner')) + '</b>' +
      '<p class="v424Hi">' + esc(t424('ownerPromo')) + '</p>' +
      '<p class="v424Hi">' + esc(t424('ownerAi')) + '</p>' +
      '<p class="v424Small">' + esc(t424('ownerNoRecur')) + '</p></div>';

    h += '<div class="v424Sec v424SecUser" data-v424-sec="user"><b>' + esc(t424('secUser')) + '<em class="v424Cur" data-v424-curcode="1">' + esc(cur) + '</em></b>' +
      '<div class="v424UserLine" data-v424-userline="1">' + esc(userPriceLine424(cur)) + '</div>' +
      '<p class="v424Small">' + esc(t424('userCurHint')) + '</p></div>';

    return h;
  }
  function openPriceSheet424() {
    var ov = ensureOverlay('v424PriceSheet');
    var cur = currency424();
    var on = callAcceptOn424();
    ov.innerHTML = '<div class="v424Card" role="dialog" aria-modal="true" aria-label="' + esc(t424('priceTitle')) + '">' +
      headHtml('priceTitle', 'v424PriceTitle') +
      priceSectionsHtml424(cur, true) +
      '<div class="v424Sec v424OwnerSw" data-v424-sec="callaccept"><b>' + esc(t424('callAcceptTitle')) + '</b>' +
        '<p class="v424Small">' + esc(t424('callOwnerToggleHint')) + '</p>' +
        '<button type="button" id="v424CallAcceptSw" data-v424-on="' + (on ? '1' : '0') + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(t424(on ? 'callAcceptOn' : 'callAcceptOff')) + '</button>' +
      '</div>' +
      '<p class="v424Small">' + esc(t424('priceNote')) + '</p>' +
      '<button type="button" class="v424Primary" data-v424-close="1" style="margin-top:8px">' + esc(t424('close')) + '</button>' +
      '</div>';
    ov.setAttribute('data-sig', lang424() + '|' + cur);
    ov.hidden = false;
    try { window.__v424PriceSheetOpen = { at: Date.now(), cur: cur }; } catch (e) { }
    return true;
  }
  function ensureSettingsPriceRow() {
    if (el('v424PriceRow')) return true;
    var card = qs('#setModal .procard'); if (!card) return false;
    var row = document.createElement('div'); row.id = 'v424PriceRow';
    row.innerHTML = '<button type="button" id="v424PriceRowBtn" data-v424-price-open="1"></button>';
    var anchor = el('v353PlanRow') || el('v349SetVer');
    if (anchor && anchor.parentNode === card) card.insertBefore(row, anchor.nextSibling); else card.insertBefore(row, card.firstChild);
    return true;
  }
  function ensureProAddons(pm) {
    if (!pm) return;
    var card = pm.querySelector ? pm.querySelector('.procard') : null; if (!card) return;
    var btn = el('v424PriceBtn');
    if (!btn) {
      btn = document.createElement('button'); btn.type = 'button'; btn.id = 'v424PriceBtn'; btn.className = 'proclose';
      btn.setAttribute('data-v424-price-open', '1');
      btn.style.cssText = 'margin-bottom:8px;border-color:#1D4ED8;color:#1D4ED8;background:#EFF6FF';
      var closeBtn = el('proCloseBtn');
      if (closeBtn && closeBtn.parentNode === card) card.insertBefore(btn, closeBtn); else card.appendChild(btn);
    }
    var pb = el('v424ProBox');
    if (!pb) {
      pb = document.createElement('div'); pb.id = 'v424ProBox'; pb.className = 'v424ProBox';
      var charge = el('proChargeNote');
      if (charge && charge.parentNode === card && charge.nextSibling) card.insertBefore(pb, charge.nextSibling);
      else card.appendChild(pb);
    }
    var sig = lang424() + '|' + currency424();
    if (pb.getAttribute('data-sig') !== sig) {
      pb.innerHTML = '<b>📋 ' + esc(t424('priceTitle')) + '</b>' + priceSectionsHtml424(currency424(), false) + '<p class="v424Small" id="v424ProNote">' + esc(t424('priceNote')) + '</p>';
      pb.setAttribute('data-sig', sig);
    }
  }
  function tickPricing4() {
    try { ensureSettingsPriceRow(); } catch (e0) { }
    var cur = currency424();
    var pm = el('proModal');
    if (pm) { try { ensureProAddons(pm); } catch (e1) { } }
    var line = userPriceLine424(cur);
    var cn = el('proChargeNote');
    if (cn) { var want = chargeLine424(); if (cn.textContent !== want) cn.textContent = want; }
    var btn = el('v424PriceBtn'); if (btn) { var bl = t424('priceOpen'); if (btn.textContent !== bl) btn.textContent = bl; }
    var rowBtn = el('v424PriceRowBtn'); if (rowBtn) { var rl = t424('priceSettingsRow'); if (rowBtn.textContent !== rl) rowBtn.textContent = rl; }
    var ps = el('v424PriceSheet');
    if (ps && !ps.hidden && ps.getAttribute('data-sig') !== (lang424() + '|' + cur)) openPriceSheet424();
  }

  /* =====================================================================
     클릭 처리
     ===================================================================== */
  function onDocClick424(ev) {
    var tg = ev && ev.target; if (!tg || !tg.closest) return;
    try {
      if (tg.closest('#v424TrTicket') || tg.closest('#v424TrTicketLow')) { ev.preventDefault(); openTicketSheet424(''); return; }
      if (tg.closest('#v424CallFree')) {
        var bf = tg.closest('#v424CallFree');
        if (bf.disabled) { toast(t424('callNeedConfirm')); return; }
        var bsF = bookingStatus424(); if (bsF && !callAllowed424(bsF.status, bsF.role)) { toast(t424('callNeedConfirm')); return; }
        ev.preventDefault(); startCall424('free', peerName424()); return;
      }
      if (tg.closest('#v424CallTrans')) {
        var bt = tg.closest('#v424CallTrans');
        if (bt.disabled) { toast(t424('callNeedConfirm')); return; }
        ev.preventDefault(); startTransCall424(peerName424()); return;
      }
      if (tg.closest('#v424CallAi')) {
        ev.preventDefault();
        var aiN = setAiAutoReply424(!aiAutoReplyOn424());
        toast(t424(aiN ? 'callAiOn' : 'callAiOff'));
        return;
      }
      if (tg.closest('#v424ShopCall')) {
        var sc = tg.closest('#v424ShopCall');
        if (sc.disabled) { toast(t424('callNeedConfirm')); return; }
        ev.preventDefault(); startTransCall424(shopName424()); return;
      }
      if (tg.closest('#v424CallConfirmStart')) {
        ev.preventDefault();
        var pendName = ''; try { pendName = (window.__v424TransConfirm && window.__v424TransConfirm.name) || ''; } catch (e0) { }
        closeOverlay424('v424CallConfirm');
        var after = deductTicketMinute();
        var leftMin = Math.floor(after / 60000);
        try { window.__v424TransLog = window.__v424TransLog || []; window.__v424TransLog.push({ remainAfter: after, at: Date.now() }); } catch (e1) { }
        toast(t424('callUsedMin', { n: leftMin }));
        startCall424('trans', pendName);
        try { tickTicket154(); } catch (e2) { }
        return;
      }
      if (tg.closest('#v424CallEnd')) { ev.preventDefault(); closeCallSheet424(); return; }
      if (tg.closest('#v424TicketSheetBuy')) { ev.preventDefault(); toast(t424('ticketPaySoon')); return; }
      if (tg.closest('#v424RefApply')) { ev.preventDefault(); var inp = el('v424RefInput'); referralRegister(inp ? inp.value : '', { source: 'settings' }); return; }
      if (tg.closest('#v424RefQrBtn')) { ev.preventDefault(); openQrSheet424(); return; }
      if (tg.closest('#v424QrCheck')) {
        ev.preventDefault();
        var t0 = el('v424QrText'); var res = applyQrText424(t0 ? t0.value : '');
        var rr = el('v424QrResult');
        if (rr) rr.textContent = (res && res.ok) ? t424('refDone', { code: '@' + res.code }) : t424('refScanFail');
        if (res && res.ok) closeOverlay424('v424QrSheet');
        return;
      }
      if (tg.closest('#v424RefBanner')) { ev.preventDefault(); openSettingsRef424(); return; }
      if (tg.closest('[data-v424-price-open]') || tg.closest('#v424PriceBtn') || tg.closest('#v424PriceRowBtn')) { ev.preventDefault(); openPriceSheet424(); return; }
      if (tg.closest('#v424CallAcceptSw')) {
        ev.preventDefault(); var now = !callAcceptOn424(); setCallAccept424(now);
        var sw = el('v424CallAcceptSw');
        if (sw) { sw.textContent = t424(now ? 'callAcceptOn' : 'callAcceptOff'); sw.setAttribute('data-v424-on', now ? '1' : '0'); sw.setAttribute('aria-pressed', now ? 'true' : 'false'); }
        toast(t424(now ? 'callAcceptOnToast' : 'callAcceptOffToast'));
        return;
      }
      if (tg.closest('[data-v424-close]')) {
        var ov = tg.closest('.v424Ov');
        if (ov) { if (ov.id === 'v424CallSheet') closeCallSheet424(); else ov.hidden = true; }
        return;
      }
      if (tg.classList && tg.classList.contains('v424Ov')) {
        if (tg.id === 'v424CallSheet') closeCallSheet424(); else tg.hidden = true;
      }
    } catch (e) { }
  }
  function onDocClickCapture424(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v366CallTicketBuy') || tg.closest('#v366TkBuy')) {
        ev.preventDefault(); ev.stopPropagation(); openTicketSheet424(''); return;
      }
    } catch (e) { }
  }

  /* =====================================================================
     주기 tick · 초기화
     ===================================================================== */
  function tickReferral50() {
    try { if (!el('v424RefCard')) ensureRefCard(); } catch (e0) { }
    try { paintRefCard424(); } catch (e1) { }
    try { paintRefBanner424(); } catch (e2) { }
  }
  function tick424() {
    try { if (document.hidden) return; } catch (eH) { }
    try { ensureCss424(); } catch (e0) { }
    try { tickTicket154(); } catch (e1) { }
    try { tickRoomCalls151(); } catch (e2) { }
    try { tickShopCall151(); } catch (e3) { }
    try { tickReferral50(); } catch (e4) { }
    try { tickPricing4(); } catch (e5) { }
  }
  function init424() {
    try { ensureCss424(); } catch (e0) { }
    try { document.addEventListener('click', onDocClickCapture424, true); } catch (e1) { }
    try { document.addEventListener('click', onDocClick424, false); } catch (e2) { }
    try { window.addEventListener('popstate', function () { try { applyUrlParams424(); } catch (eP) { } }); } catch (e3) { }
    try { applyUrlParams424(); } catch (e4) { }
    try { tick424(); } catch (e5) { }
    try { setInterval(tick424, 500); } catch (e6) { }
    try { setTimeout(tick424, 280); } catch (e7) { }
    try { setTimeout(tick424, 1300); } catch (e8) { }
  }

  window.jb424Core = {
    version: VERSION,
    lang: lang424, t: t424, T: T,
    tick: tick424,
    ticket: {
      remainMs: ticketRemainMs, setRemainMs: setTicketRemainMs, clearSim: clearTicketRemainSim,
      fmt: fmtClock424, mainLabel: ticketMainLabel, sheet: openTicketSheet424, deductMin: deductTicketMinute,
      LS_SIM: LS_TICKET_SIM, LS_RUN: LS_TICKET_RUN, LS_CH3: LS_CH3_TICKETS, LS_OWNER: LS_OWNER_HF
    },
    calls: {
      startFree: startCall424, startTrans: startTransCall424, allowed: callAllowed424,
      acceptOn: callAcceptOn424, setAccept: setCallAccept424, hasApproved: hasApprovedBooking424,
      state: bookingStatus424, LS_ACCEPT: LS_CALL_ACCEPT
    },
    aiAutoReply: { on: aiAutoReplyOn424, set: setAiAutoReply424, toggle: function () { return setAiAutoReply424(!aiAutoReplyOn424()); }, LS: LS_AI_AUTOREPLY },
    referral: {
      norm: normRefCode, valid: validRefCode, get: referralGet, register: referralRegister,
      resolve: resolveShop424, applyUrl: applyUrlParams424, parseQr: parseQrText424, applyQr: applyQrText424,
      smartQrUrl: smartQrUrl424, openQr: openQrSheet424, openCard: openSettingsRef424,
      LS: LS_REF, LS_PENDING: LS_REF_PENDING, LS_SHOP: LS_PENDING_SHOP
    },
    pricing: {
      currency: currency424, CURRENCIES: CURRENCIES, PREMIUM_ANNUAL: PREMIUM_ANNUAL,
      userPriceLine: userPriceLine424, chargeLine: chargeLine424, openSheet: openPriceSheet424, sectionsHtml: priceSectionsHtml424,
      LS_CURRENCY: LS_CURRENCY
    }
  };
  try { window.jb424 = window.jb424Core; } catch (eW) { }

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init424);
    else init424();
  } catch (eI) { }
})();
