/* =====================================================================
   v383 ② AI 대화 화면 — modules/v383-ai-chat.js
     · 하단 도크 2번 칸 꿀벌(고정)을 누르면 열리는 예약·투어 음성/텍스트 비서 (AI 튜터와 분리)
     · 메인 버튼 = June bee 꿀벌 마스코트(ai-chat-bee.png)
         대기: 은은한 부유 + "꿀벌을 눌러서 말씀해 주세요"
         듣는 중: 노란 파동 링 + "듣고 있어요..."
         찾는 중: 가벼운 흔들림 + "찾고 있어요..."
     · 하단 예시 말풍선 칩 3개: "다낭 바나힐 투어 찾아 줘" · "제일 가까운 마사지샵" · "방콕 eSIM 최저가" (1탭 즉시 실행)
     · 음성/텍스트 → modules/v383-auto-booking-router.js (JBAutoBookingRouter) 연동
         - 공식 제휴사(GET /shops · GET /shops/:id/schedule): TOP 3 + 1등 추천 + 컨펌 카드 → [이대로 예약하기] POST /bookings
         - 클룩(AID 150406): openMode 'in_app_custom_tab' · autoTranslate false · [앱 안에서 바로 열기]
           → AndroidBridge.openInAppBrowserLangNoTr (없으면 openInAppBrowserLang → jb366Links → openUrl)
         - 무료 홍보 게시판(비제휴): "공식 제휴사가 아니라 직접 예약하셔야 합니다." + 디지털 명함 QR
     · 발견성 4종 — 빈 화면 예시 칩 3개 · 예약/투어 화면 상단 한 줄 마이크 힌트 · 클룩 카드 라벨 · 여행지 첫 입력 1회성 팁
     · 프리미엄 배지 유지 (AI 자동 예약은 프리미엄 전용 안내 · 무료·PRO는 예약 탭 직접 예약 안내)
     · index.html 무증가 — v347-gems v383-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb383AiChat) return;
  var VERSION = 383;
  var API_BASE = 'https://june-bee-ai.junseongwon544.workers.dev';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LANG_TAG = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', th: 'th-TH', vi: 'vi-VN', es: 'es-ES', ru:'ru-US' };
  var T = {
    title: { ko: 'AI 대화', en: 'AI chat', ja: 'AI会話', zh: 'AI 对话', th: 'คุยกับ AI', vi: 'Trò chuyện AI', es: 'Charla IA', ru:'AI чат' },
    /* v387 58-1: 자동 예약만 하는 기능처럼 보이지 않도록 안내 문구를 바꿈 — 여행 질문·맛집 추천·자동 예약 모두 가능 */
    guide: { ko: '여행 질문 · 맛집 추천 · 자동 예약까지 뭐든 물어보세요', en: 'Travel questions · food recommendations · auto booking — ask anything', ja: '旅行の質問・グルメおすすめ・自動予約まで、何でも聞いてください', zh: '旅行提问 · 美食推荐 · 自动预约，什么都可以问', th: 'ถามเรื่องท่องเที่ยว · ร้านอร่อย · จองอัตโนมัติ ได้ทุกเรื่อง', vi: 'Câu hỏi du lịch · gợi ý quán ngon · đặt chỗ tự động — hỏi gì cũng được', es: 'Preguntas de viaje · recomendaciones de comida · reserva automática — pregunta lo que quieras', ru:'Вопросы о путешествиях · рекомендации по еде · автобронирование — спрашивайте что угодно' },
    prem: { ko: '프리미엄', en: 'Premium', ja: 'プレミアム', zh: '高级', th: 'พรีเมียม', vi: 'Cao cấp', es: 'Premium', ru:'Премиум' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    idle: { ko: '꿀벌을 눌러서 말씀해 주세요', en: 'Tap the bee and speak', ja: '蜂を押して話してください', zh: '点一下小蜜蜂说话', th: 'แตะผึ้งแล้วพูดได้เลย', vi: 'Chạm vào ong và nói', es: 'Toca la abeja y habla', ru:'Нажмите на пчелу и говорите' },
    listening: { ko: '듣고 있어요...', en: 'Listening...', ja: '聞いています...', zh: '正在听...', th: 'กำลังฟัง...', vi: 'Đang nghe...', es: 'Escuchando...', ru:'Слушаю...' },
    searching: { ko: '찾고 있어요...', en: 'Searching...', ja: '探しています...', zh: '正在查找...', th: 'กำลังค้นหา...', vi: 'Đang tìm...', es: 'Buscando...', ru:'Идет поиск...' },
    inputPh: { ko: '말로 하거나 여기에 적어 주세요', en: 'Speak or type here', ja: '話すか、ここに入力してください', zh: '说出来或写在这里', th: 'พูดหรือพิมพ์ตรงนี้', vi: 'Nói hoặc gõ tại đây', es: 'Habla o escribe aquí', ru:'Говорите или печатайте здесь' },
    send: { ko: '보내기', en: 'Send', ja: '送信', zh: '发送', th: 'ส่ง', vi: 'Gửi', es: 'Enviar', ru:'Отправлять' },
    noVoice: { ko: '이 기기에서는 음성 인식을 쓸 수 없어요 · 아래에 적어 주세요', en: 'Voice input is not available on this device · type below', ja: 'この端末では音声入力を使えません · 下に入力してください', zh: '此设备无法使用语音识别 · 请在下方输入', th: 'อุปกรณ์นี้ใช้การรู้จำเสียงไม่ได้ · โปรดพิมพ์ด้านล่าง', vi: 'Thiết bị này không dùng được nhận dạng giọng nói · hãy gõ bên dưới', es: 'El reconocimiento de voz no está disponible en este dispositivo · escribe abajo', ru:'Голосовой ввод недоступен на этом устройстве · введите ниже' },
    micDenied: { ko: '마이크 권한을 허용해 주세요', en: 'Please allow microphone permission', ja: 'マイクの権限を許可してください', zh: '请允许麦克风权限', th: 'โปรดอนุญาตสิทธิ์ไมโครโฟน', vi: 'Hãy cho phép quyền micro', es: 'Permite el permiso del micrófono', ru:'Разрешите доступ к микрофону' },
    micFail: { ko: '음성 인식을 시작하지 못했어요 · 아래에 적어 주세요', en: 'Could not start voice input · type below', ja: '音声入力を開始できません · 下に入力してください', zh: '无法开始语音识别 · 请在下方输入', th: 'เริ่มการรู้จำเสียงไม่ได้ · โปรดพิมพ์ด้านล่าง', vi: 'Không bắt đầu được nhận dạng giọng nói · hãy gõ bên dưới', es: 'No se pudo iniciar el reconocimiento de voz · escribe abajo', ru:'Не удалось запустить голосовой ввод · введите ниже' },
    confirm: { ko: '이대로 예약하기', en: 'Book this', ja: 'このまま予約', zh: '就这样预约', th: 'จองแบบนี้', vi: 'Đặt như vậy', es: 'Reservar así', ru:'Забронируйте это' },
    recall: { ko: '다시 고르기', en: 'Choose again', ja: '選び直す', zh: '重新选择', th: 'เลือกใหม่', vi: 'Chọn lại', es: 'Elegir de nuevo', ru:'Выбрать еще раз' },
    topRec: { ko: '1등 추천', en: 'Top pick', ja: '1位おすすめ', zh: '首选推荐', th: 'แนะนำอันดับ 1', vi: 'Gợi ý số 1', es: 'Recomendado nº 1', ru:'Лучший выбор' },
    rankN: { ko: '{n}순위', en: '#{n}', ja: '{n}位', zh: '第 {n}', th: 'อันดับ {n}', vi: 'Hạng {n}', es: 'Nº {n}', ru:'#{n}' },
    official: { ko: '공식 제휴', en: 'Official partner', ja: '公式提携', zh: '官方合作', th: 'พาร์ตเนอร์ทางการ', vi: 'Đối tác chính thức', es: 'Socio oficial', ru:'Официальный партнер' },
    bookTitle: { ko: '예약 확인', en: 'Booking confirm', ja: '予約確認', zh: '预约确认', th: 'ยืนยันการจอง', vi: 'Xác nhận đặt chỗ', es: 'Confirmar reserva', ru:'Бронирование подтвердить' },
    payNote: { ko: '현장 결제 · 지금 결제 없음', en: 'Pay on site · no payment now', ja: '現地払い · 今は支払いなし', zh: '现场付款 · 现在无需付款', th: 'ชำระหน้างาน · ยังไม่ต้องจ่ายตอนนี้', vi: 'Thanh toán tại chỗ · chưa thanh toán bây giờ', es: 'Pago en el sitio · sin pago ahora', ru:'Оплата на месте · оплаты сейчас нет' },
    premiumNote: { ko: 'AI 자동 예약은 프리미엄 전용이에요 · 예약 탭에서 직접 예약할 수 있어요', en: 'AI auto booking is Premium only · you can book directly in the Booking tab', ja: 'AI自動予約はプレミアム限定です · 予約タブから直接予約できます', zh: 'AI 自动预约仅限高级会员 · 可在预约标签直接预约', th: 'การจองอัตโนมัติ AI สำหรับพรีเมียมเท่านั้น · จองเองได้ที่แท็บการจอง', vi: 'Đặt chỗ tự động AI chỉ dành cho Cao cấp · có thể tự đặt ở tab Đặt chỗ', es: 'La reserva automática IA es solo Premium · puedes reservar directamente en la pestaña Reservas', ru:'Автоматическое бронирование с помощью AI доступно только для Премиум · вы можете забронировать непосредственно на вкладке «Бронирование»' },
    openBookTab: { ko: '예약 탭 열기', en: 'Open Booking tab', ja: '予約タブを開く', zh: '打开预约标签', th: 'เปิดแท็บการจอง', vi: 'Mở tab Đặt chỗ', es: 'Abrir pestaña Reservas', ru:'Открыть вкладку «Бронирование»' },
    openRoom: { ko: '예약 대화방 열기', en: 'Open booking chat', ja: '予約チャットを開く', zh: '打开预约聊天', th: 'เปิดแชตการจอง', vi: 'Mở chat đặt chỗ', es: 'Abrir chat de reserva', ru:'Открыть чат бронирования' },
    bookDone: { ko: '예약 요청을 보냈어요. 사장님이 승낙하면 예약 확정 카드가 예약 대화방으로 와요.', en: 'Your booking request is sent. When the shop accepts, the confirmation card arrives in the booking chat.', ja: '予約リクエストを送りました。お店が承諾すると予約確定カードが予約チャットに届きます。', zh: '预约申请已发送。商家同意后，确认卡会出现在预约聊天中。', th: 'ส่งคำขอจองแล้ว เมื่อร้านอนุมัติ การ์ดยืนยันจะมาในแชตการจอง', vi: 'Đã gửi yêu cầu đặt chỗ. Khi cửa hàng đồng ý, thẻ xác nhận sẽ đến chat đặt chỗ.', es: 'Solicitud de reserva enviada. Cuando el local acepte, la tarjeta de confirmación llegará al chat de reserva.', ru:'Ваш запрос на бронирование отправлен. Когда магазин принимает, в чат бронирования поступает карта подтверждения.' },
    bookOkTitle: { ko: '예약 요청 완료', en: 'Booking requested', ja: '予約リクエスト完了', zh: '预约申请完成', th: 'ส่งคำขอจองแล้ว', vi: 'Đã gửi yêu cầu', es: 'Reserva solicitada', ru:'Запрошено бронирование' },
    requested: { ko: '요청됨', en: 'Requested', ja: 'リクエスト済み', zh: '已申请', th: 'ส่งคำขอแล้ว', vi: 'Đã yêu cầu', es: 'Solicitado', ru:'Запрошено' },
    noResult: { ko: '결과를 받지 못했어요. 다시 말씀해 주세요.', en: 'No result came back. Please try again.', ja: '結果が返ってきませんでした。もう一度話してください。', zh: '没有收到结果，请再说一次。', th: 'ไม่ได้รับผลลัพธ์ โปรดลองพูดอีกครั้ง', vi: 'Không có kết quả. Hãy thử lại.', es: 'No llegó ningún resultado. Inténtalo de nuevo.', ru:'Результат не вернулся. Пожалуйста, попробуйте еще раз.' },
    needDateHint: { ko: '날짜와 시간을 말해 보세요 · 예: 내일 오후 3시 2명', en: 'Say a date and time · e.g. tomorrow 3 pm for 2', ja: '日時を話してください · 例：明日の午後3時 2名', zh: '请说日期和时间 · 例：明天下午3点 2人', th: 'บอกวันที่และเวลาด้วย · เช่น พรุ่งนี้บ่ายสามโมง 2 คน', vi: 'Hãy nói ngày và giờ · ví dụ: mai 3 giờ chiều 2 người', es: 'Di la fecha y la hora · ej.: mañana a las 15:00 para 2', ru:'Назовите дату и время · например. завтра в 15:00 на двоих' },
    freeQr: { ko: '디지털 명함 QR 보기', en: 'Show digital card QR', ja: 'デジタル名刺QRを見る', zh: '查看数字名片二维码', th: 'ดู QR นามบัตรดิจิทัล', vi: 'Xem QR danh thiếp số', es: 'Ver QR de tarjeta digital', ru:'Показать цифровую карту QR' },
    hintLabel: { ko: 'AI 대화', en: 'AI chat', ja: 'AI会話', zh: 'AI 对话', th: 'คุยกับ AI', vi: 'Trò chuyện AI', es: 'Charla IA', ru:'AI чат' },
    errNet: { ko: '연결하지 못했어요 · 다시 시도해 주세요', en: 'Could not connect · please try again', ja: '接続できませんでした · もう一度お試しください', zh: '无法连接 · 请重试', th: 'เชื่อมต่อไม่ได้ · โปรดลองอีกครั้ง', vi: 'Không kết nối được · hãy thử lại', es: 'No se pudo conectar · inténtalo de nuevo', ru:'Не удалось подключиться · попробуйте еще раз' },
    errSlotFull: { ko: '그 시간은 마감됐어요 · 다른 시간을 말씀해 주세요', en: 'That time is full · please say another time', ja: 'その時間は満席です · 別の時間を話してください', zh: '该时段已满 · 请说别的时间', th: 'เวลานั้นเต็มแล้ว · โปรดบอกเวลาอื่น', vi: 'Khung giờ đó đã đầy · hãy nói giờ khác', es: 'Esa hora está completa · di otra hora', ru:'Это время занято · пожалуйста, скажи в другой раз' },
    errDuplicate: { ko: '이미 같은 시간에 요청한 예약이 있어요', en: 'You already requested a booking at this time', ja: '同じ時間にすでにリクエスト済みです', zh: '同一时间已有预约申请', th: 'คุณส่งคำขอจองเวลานี้แล้ว', vi: 'Bạn đã gửi yêu cầu đặt chỗ giờ này rồi', es: 'Ya solicitaste una reserva a esta hora', ru:'Вы уже запросили бронирование в это время' },
    errClosed: { ko: '지금은 예약할 수 없는 시간이에요 · 다시 골라 주세요', en: 'This slot cannot be booked · choose again', ja: '今は予約できない時間です · 選び直してください', zh: '该时段现在无法预约 · 请重新选择', th: 'ช่วงเวลานี้จองไม่ได้ตอนนี้ · โปรดเลือกใหม่', vi: 'Khung giờ này không thể đặt lúc này · hãy chọn lại', es: 'Esta hora no se puede reservar · elige de nuevo', ru:'Это место невозможно забронировать · выбрать еще раз' },
    errGeneric: { ko: '예약을 보내지 못했어요 · 잠시 후 다시 시도해 주세요', en: 'Could not send the booking · please try again shortly', ja: '予約を送れませんでした · しばらくして再試行してください', zh: '无法发送预约 · 请稍后再试', th: 'ส่งการจองไม่ได้ · โปรดลองอีกครั้งในภายหลัง', vi: 'Không gửi được yêu cầu đặt chỗ · hãy thử lại sau', es: 'No se pudo enviar la reserva · inténtalo de nuevo pronto', ru:'Не удалось отправить бронирование · повторите попытку позже.' },
    /* v389 추가(원준성 님 확정): AI 대화 0원 내장 음성 답변(TTS) 토글 — 기본 ON */
    ttsOn: { ko: '음성 ON', en: 'Voice ON', ja: '音声 ON', zh: '语音 开', th: 'เสียง เปิด', vi: 'Giọng nói BẬT', es: 'Voz ACTIVADA', ru:'Голос включен' },
    ttsOff: { ko: '음성 OFF', en: 'Voice OFF', ja: '音声 OFF', zh: '语音 关', th: 'เสียง ปิด', vi: 'Giọng nói TẮT', es: 'Voz DESACTIVADA', ru:'Голос ВЫКЛ.' },
    ttsAria: { ko: 'AI 답변 음성 읽기 켜기·끄기', en: 'Turn AI answer voice on or off', ja: 'AIの回答の音声読み上げを切り替え', zh: '开关 AI 回答语音朗读', th: 'เปิด-ปิดการอ่านออกเสียงคำตอบของ AI', vi: 'Bật tắt đọc to câu trả lời của AI', es: 'Activar o desactivar la voz de las respuestas de la IA', ru:'Включить или отключить голосовой ответ AI' },
    ttsStop: { ko: '음성 답변을 중지했어요', en: 'Voice answer stopped', ja: '音声回答を止めました', zh: '已停止语音回答', th: 'หยุดเสียงตอบแล้ว', vi: 'Đã dừng trả lời bằng giọng nói', es: 'Respuesta de voz detenida', ru:'Голосовой ответ остановлен' }
  };
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function langTag() { return LANG_TAG[lang()] || 'ko-KR'; }
  function t(k, vars) {
    var row = T[k] || {}; var s = String(row[lang()] || row.en || row.ko || k);
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { var mm = window.JB_CH3_MESSENGER; if (mm && typeof mm.toast === 'function') { mm.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function haptic() {
    try { if (typeof window.jb377Haptic === 'function') { window.jb377Haptic('tap'); return; } } catch (e0) { }
    try { if (window.v234Haptic) { window.v234Haptic(8); return; } } catch (e1) { }
    try { if (navigator.vibrate) navigator.vibrate(8); } catch (e2) { }
  }
  function R() { try { return window.JBAutoBookingRouter || null; } catch (e) { return null; } }
  var MIC_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0"/><path d="M12 18v3M8.5 21h7"/></svg>';

  /* ------------------------------------------------------------------ *
   *  서버 연결 — v381 예약 API 와 같은 워커·같은 세션(jb_ch3_session)
   * ------------------------------------------------------------------ */
  function sessionToken() {
    try { if (window.JB_CH3_SESSION) return String(window.JB_CH3_SESSION); } catch (e0) { }
    try { return String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function appHeaders() {
    var h = { 'Content-Type': 'application/json', 'Accept': 'application/json' };
    var tk = sessionToken(); if (tk) h['Authorization'] = 'Bearer ' + tk;
    try { if (window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; } catch (e0) { }
    try { if (!h['X-JB-App-Token'] && window.AndroidBridge && typeof window.AndroidBridge.appToken === 'function') { var at = String(window.AndroidBridge.appToken() || ''); if (at) h['X-JB-App-Token'] = at; } } catch (e1) { }
    return h;
  }
  /* 라우터의 ctx.fetchJson 규격: 성공 시 본문 JSON, 실패 시 {ok:false, error} */
  function fetchJson(method, url, body) {
    if (typeof fetch !== 'function') return Promise.resolve({ ok: false, status: 0, error: 'network' });
    var opt = { method: String(method || 'GET').toUpperCase(), headers: appHeaders() };
    if (body !== undefined && body !== null) opt.body = JSON.stringify(body);
    try {
      return fetch(url, opt).then(function (res) {
        var st = (res && res.status) || 0;
        return res.text().then(function (tx) {
          var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e0) { j = null; }
          if (!res.ok) {
            var o = (j && typeof j === 'object') ? j : {}; o.ok = false; o.status = st; if (!o.error) o.error = 'http_' + st;
            return o;
          }
          return (j && typeof j === 'object') ? j : { ok: true, status: st };
        }, function () { return { ok: false, status: st, error: 'http_' + st }; });
      }, function () { return { ok: false, status: 0, error: 'network' }; });
    } catch (e1) { return Promise.resolve({ ok: false, status: 0, error: 'network' }); }
  }
  var LOC = { asked: false, lat: null, lng: null };
  function myLoc() {
    try { if (window.__jb381Loc && isFinite(Number(window.__jb381Loc.lat))) return { lat: Number(window.__jb381Loc.lat), lng: Number(window.__jb381Loc.lng) }; } catch (e0) { }
    if (LOC.lat != null) return { lat: LOC.lat, lng: LOC.lng };
    return null;
  }
  function ensureLoc(onGot) {
    var m = myLoc(); if (m) return;
    if (LOC.asked) return; LOC.asked = true;
    try {
      if (navigator && navigator.geolocation && typeof navigator.geolocation.getCurrentPosition === 'function') {
        navigator.geolocation.getCurrentPosition(function (pos) {
          try { LOC.lat = pos.coords.latitude; LOC.lng = pos.coords.longitude; if (typeof onGot === 'function') onGot(); } catch (e0) { }
        }, function () { }, { enableHighAccuracy: false, timeout: 5000, maximumAge: 600000 });
      }
    } catch (e1) { }
  }
  function myCard() {
    try { if (window.jb381 && window.jb381.card && typeof window.jb381.card.mine === 'function') return window.jb381.card.mine(); } catch (e0) { }
    return null;
  }
  function tier() {
    try { if (typeof window.jbGetTier === 'function') return String(window.jbGetTier() || ''); } catch (e0) { }
    try { if (window.v318 && typeof window.v318.getTier === 'function') return String(window.v318.getTier() || ''); } catch (e1) { }
    try { return String(localStorage.getItem('jb318_tier') || ''); } catch (e2) { return ''; }
  }
  function isPremium() { return tier() === 'premium'; }

  /* ------------------------------------------------------------------ *
   *  여행지 도시 — 항공권 도착지 · 제휴 특가 여행지 · 최근 입력 도시 순서
   * ------------------------------------------------------------------ */
  function destCity() {
    var c = '';
    try { c = String(localStorage.getItem('v328_deals_trip_city') || '').trim(); } catch (e0) { }
    if (c) return c;
    var raw = '';
    try {
      var m = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || 'null');
      var tk = m && m.ticket;
      if (tk && String(tk.to || '').trim()) raw = String(tk.to).trim();
      if (raw && tk && tk.flight && m.returnMode && m.returnTicket && String(m.returnTicket.to || '').trim()) raw = String(m.returnTicket.to).trim();
    } catch (e1) { }
    if (!raw) {
      try {
        var d = JSON.parse(localStorage.getItem('jb168_lodging_v1') || 'null');
        var f = d && d.flights && d.flights.outbound;
        if (f && String(f.to || '').trim()) raw = String(f.to).trim();
      } catch (e2) { }
    }
    if (raw) {
      var nm = '';
      try { if (window.jb285 && typeof window.jb285.cityFromText === 'function') nm = String(window.jb285.cityFromText(raw) || ''); } catch (e3) { }
      return nm || raw;
    }
    try { c = String(localStorage.getItem('v383_dest_v1') || '').trim(); } catch (e4) { }
    return c;
  }

  /* ------------------------------------------------------------------ *
   *  상태
   * ------------------------------------------------------------------ */
  var S = {
    open: false, busy: false, status: 'idle',
    said: '', reply: '', cards: '',
    ctx: null, result: null, klook: null, booking: null, roomId: '',
    voice: false, chips: [], tts: true, speaking: false, lastTts: ''
  };
  var rec = null, listening = false;
  /* =====================================================================
     v389 추가(원준성 님 확정): AI 대화 0원 내장 음성 답변(TTS)
       · 추가 API 0원 — AndroidBridge.speak/tts 브리지가 있으면 우선, 없으면 window.speechSynthesis
       · 짧은 핵심 문장으로 읽어 준다 · 상단 음성 ON/OFF 토글(기본 ON · localStorage 저장)
       · 꿀벌(마이크) 버튼을 누르거나 창을 닫으면 재생 중인 음성을 즉시 중지
     ===================================================================== */
  var LS_TTS = 'jb389_ai_tts_v1';
  try { S.tts = (localStorage.getItem(LS_TTS) !== '0'); } catch (eTts0) { }
  function ttsOn() { return S.tts !== false; }
  function paintTts() {
    var b = el('v383AiTts'); if (!b) return;
    var on = ttsOn();
    b.textContent = on ? t('ttsOn') : t('ttsOff');
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('aria-label', t('ttsAria')); b.title = t('ttsAria');
    try { if (on) b.classList.remove('off'); else b.classList.add('off'); } catch (e0) { }
  }
  function stopTts() {
    /* v394 P0-3: 안드로이드 TTS 무음·중지 불가 — Native.stopSpeech() 와 AndroidBridge.stopSpeaking() 까지 모두 호출 */
    try { if (window.speechSynthesis && window.speechSynthesis.speaking) window.speechSynthesis.cancel(); } catch (e0) { }
    try { if (window.speechSynthesis && window.speechSynthesis.pending) window.speechSynthesis.cancel(); } catch (e0b) { }
    try { var N0 = window.AndroidNative; if (N0 && typeof N0.stopSpeech === 'function') N0.stopSpeech(); } catch (eNS) { }
    try { var B = window.AndroidBridge; if (B && typeof B.stopSpeaking === 'function') B.stopSpeaking(); } catch (eBS) { }
    try { var B2 = window.AndroidBridge; if (B2 && typeof B2.stopSpeak === 'function') B2.stopSpeak(); else if (B2 && typeof B2.ttsStop === 'function') B2.ttsStop(); } catch (e1) { }
    try { var N = window.AndroidNative; if (N && typeof N.stopSpeak === 'function') N.stopSpeak(); } catch (e2) { }
    S.speaking = false;
  }
  function shortSpeech(text) {
    var s = String(text || '').replace(/\s+/g, ' ').trim();
    if (!s) return '';
    if (s.length > 140) {
      var m = s.match(/^[^.!?。？！]{1,140}[.!?。？！]?/);
      s = m ? m[0] : s.slice(0, 140);
    }
    return s.trim();
  }
  function speakOut(text) {
    try {
      if (!ttsOn()) return false;
      var say = shortSpeech(text); if (!say) return false;
      stopTts();
      S.lastTts = say;
      try { window.__jb389Tts = { text: say, at: Date.now() }; } catch (eW0) { }
      /* v394 P0-3: 앱(안드로이드)에서는 AndroidNative.speak(text, lang, onDone, duck) 4인자 래퍼를 먼저 쓴다(무음·중지 불가 버그 수정) */
      var N = window.AndroidNative;
      if (N && N.ok && typeof N.speak === 'function') {
        try { N.speak(say, langTag(), null, true); S.speaking = true; return true; } catch (eN) { }
      }
      var B = window.AndroidBridge;
      if (B && typeof B.speak === 'function') {
        var r = '';
        try { r = B.speak(say, langTag(), true); } catch (eB1) { try { r = B.speak(say, langTag()); } catch (eB2) { r = ''; } }
        if (r !== '' && r !== undefined && r !== null) { S.speaking = true; return true; }
      }
      if (B && typeof B.tts === 'function') { var r2 = B.tts(say, langTag()); if (r2 !== '' && r2 !== undefined && r2 !== null) { S.speaking = true; return true; } }
      if (window.speechSynthesis && typeof window.SpeechSynthesisUtterance !== 'undefined') {
        var u = new SpeechSynthesisUtterance(say); u.lang = langTag(); u.rate = 1.02; u.pitch = 1.0;
        window.speechSynthesis.speak(u); S.speaking = true; return true;
      }
    } catch (e) { }
    return false;
  }
  function toggleTts() {
    S.tts = !ttsOn();
    try { localStorage.setItem(LS_TTS, S.tts ? '1' : '0'); } catch (e0) { }
    paintTts();
    if (!S.tts) { stopTts(); toast(t('ttsOff')); }
    else { toast(t('ttsOn')); if (S.reply) speakOut(S.reply); }
    return S.tts;
  }

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v383ChatCss')) return;
      var st = document.createElement('style'); st.id = 'v383ChatCss';
      st.textContent =
        '.v383Overlay{position:fixed;inset:0;z-index:100070;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v383Overlay[hidden]{display:none !important}' +
        '.v383Chat{width:100%;max-width:460px;max-height:92vh;display:flex;flex-direction:column;background:var(--card,#fff);color:var(--ink,#0f172a);border-radius:22px 22px 0 0;box-shadow:0 -14px 44px rgba(0,0,0,.35);overflow:hidden}' +
        '.v383ChatHead{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:12px 14px 9px;border-bottom:1px solid rgba(100,116,139,.18)}' +
        '.v383ChatTitle{display:flex;align-items:center;gap:8px}.v383ChatTitle b{font-size:17px;font-weight:900}' +
        '.v383PremBadge{font-size:10px;font-weight:900;color:#7C2D12;background:#FFEDD5;border:1px solid #F59E0B;border-radius:999px;padding:2px 8px;line-height:1.35}' +
        'html[data-theme="dark"] .v383PremBadge{background:#4a2a06;color:#fde68a}' +
        '.v383AiX{width:34px;height:34px;border:0;border-radius:50%;background:rgba(100,116,139,.14);color:var(--sub,#475569);font-size:14px;font-weight:900;cursor:pointer}' +
        '.v383AiGuide{flex:0 0 auto;margin:0;padding:0 14px 8px;font-size:12px;font-weight:800;line-height:1.4;color:var(--sub,#475569);text-align:center;word-break:keep-all}' +
        'html[data-theme="dark"] .v383AiGuide{color:#BAC2CF}' +
        '.v383ChatBody{flex:1 1 auto;min-height:0;overflow-y:auto;padding:6px 14px 10px;display:flex;flex-direction:column;gap:8px}' +
        '.v383BeeStage{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;gap:4px;padding:6px 0 2px}' +
        '.v383BeeBtn{position:relative;width:148px;height:148px;border:0;background:transparent;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center;-webkit-tap-highlight-color:transparent}' +
        '.v383BeeImg{position:relative;z-index:1;width:132px;height:132px;object-fit:contain;display:block;animation:v383Float 2.8s ease-in-out infinite;filter:drop-shadow(0 10px 16px rgba(15,23,42,.18));pointer-events:none}' +
        '@keyframes v383Float{0%,100%{transform:translateY(0) rotate(-1deg)}50%{transform:translateY(-7px) rotate(1deg)}}' +
        '@keyframes v383Ring{0%{transform:scale(.82);opacity:.95}100%{transform:scale(1.2);opacity:0}}' +
        '@keyframes v383Shake{0%,100%{transform:rotate(-6deg) translateY(-2px)}50%{transform:rotate(6deg) translateY(-4px)}}' +
        '@media (prefers-reduced-motion:reduce){.v383BeeImg{animation:none !important}.v383BeeRing{animation:none !important}}' +
        '.v383BeeRing{position:absolute;inset:6px;border-radius:50%;border:0 solid rgba(250,204,21,0);pointer-events:none;z-index:0}' +
        '.v383BeeStage[data-state="listening"] .v383BeeRing{border:4px solid rgba(250,204,21,.8);animation:v383Ring 1.1s ease-out infinite}' +
        '.v383BeeStage[data-state="listening"] .v383BeeImg{animation:v383Float 1.2s ease-in-out infinite}' +
        '.v383BeeStage[data-state="searching"] .v383BeeImg{animation:v383Shake .55s ease-in-out infinite}' +
        '.v383BeeStage[data-state="searching"] .v383BeeBtn::after{content:"";position:absolute;inset:10px;border-radius:50%;border:3px dashed rgba(245,158,11,.55);animation:v383Spin 1.6s linear infinite}' +
        '@keyframes v383Spin{to{transform:rotate(360deg)}}' +
        '.v383AiStatus{margin:0;font-size:13px;font-weight:900;color:#92400E;text-align:center;line-height:1.35}' +
        'html[data-theme="dark"] .v383AiStatus{color:#FDE68A}' +
        '.v383AiFlow{display:flex;flex-direction:column;gap:8px}' +
        '.v383AiUser{align-self:flex-end;max-width:86%;padding:8px 12px;border-radius:14px 14px 4px 14px;background:rgba(15,23,42,.9);color:#fff;font-size:12.5px;font-weight:800;line-height:1.4;word-break:break-word}' +
        '.v383AiUser[hidden]{display:none !important}' +
        '.v383AiReply{align-self:flex-start;max-width:94%;padding:10px 12px;border-radius:14px 14px 14px 4px;background:rgba(250,204,21,.18);border:1px solid rgba(245,158,11,.4);font-size:13px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        '.v383AiReply[hidden]{display:none !important}' +
        '.v383AiCards{display:flex;flex-direction:column;gap:8px}' +
        '.v383AiCards:empty{display:none}' +
        '.v383Card{border:1.5px solid rgba(100,116,139,.28);border-radius:15px;padding:11px 12px;display:flex;flex-direction:column;gap:6px;background:var(--bg,#f8fafc)}' +
        '.v383Card.rec{border-color:#F59E0B;box-shadow:0 4px 14px rgba(245,158,11,.16)}' +
        '.v383Card.ok{border-color:#16A34A;background:rgba(22,163,74,.08)}' +
        '.v383Card.err{border-color:#DC2626;background:rgba(220,38,38,.08)}' +
        '.v383CTop{display:flex;align-items:center;gap:6px}.v383CTop b{flex:1;min-width:0;font-size:13.5px;font-weight:900}' +
        '.v383CName{font-size:14.5px;font-weight:900;line-height:1.3;word-break:keep-all}' +
        '.v383Rank{flex:0 0 auto;font-size:10.5px;font-weight:900;border-radius:999px;padding:2px 8px;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;white-space:nowrap}' +
        '.v383Rank.ok{background:#DCFCE7;color:#166534;border-color:#16A34A}' +
        '.v383Rank.warn{background:#FFEDD5;color:#9A3412;border-color:#FB923C}' +
        'html[data-theme="dark"] .v383Rank{background:#4a3506;color:#fde68a}' +
        'html[data-theme="dark"] .v383Rank.ok{background:#052e16;color:#bbf7d0}' +
        '.v383Badges{display:flex;gap:5px;flex-wrap:wrap}' +
        '.v383Badge{font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;background:rgba(100,116,139,.15);color:inherit;white-space:nowrap}' +
        '.v383Card small{font-size:11.5px;font-weight:800;color:#5B6472;line-height:1.4}' +
        'html[data-theme="dark"] .v383Card small{color:#AAB3C2}' +
        '.v383PayNote{margin:0;font-size:11px;font-weight:800;color:#5B6472;line-height:1.4}' +
        'html[data-theme="dark"] .v383PayNote{color:#AAB3C2}' +
        '.v383ConfLines{display:flex;flex-direction:column;gap:2px;font-size:12.5px;font-weight:800;line-height:1.45}' +
        '.v383BtnRow{display:flex;gap:6px;flex-wrap:wrap;margin-top:2px}' +
        '.v383BtnPri{flex:1 1 auto;min-height:44px;padding:0 14px;border-radius:12px;border:0;background:linear-gradient(160deg,#FFE08A 0%,#F6C63B 100%);color:#3B2A00;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v383BtnSm{flex:0 0 auto;min-height:44px;padding:0 13px;border-radius:12px;border:1.5px solid rgba(100,116,139,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v383PremNote{font-size:12px;font-weight:900;color:#92400E;background:rgba(250,204,21,.18);border:1px solid rgba(245,158,11,.45);border-radius:11px;padding:8px 10px;line-height:1.4}' +
        'html[data-theme="dark"] .v383PremNote{color:#fde68a}' +
        /* 클룩 원터치 — 깔끔한 카드 (장사치 느낌 0%) */
        '.v383KlookCard{border:1.5px solid rgba(100,116,139,.3);border-radius:15px;padding:12px;display:flex;flex-direction:column;gap:7px;background:var(--card,#fff)}' +
        '.v383KTop{display:flex;align-items:center;gap:8px}.v383KTop b{flex:1;min-width:0;font-size:14px;font-weight:900}' +
        '.v383KLogo{flex:0 0 auto;width:26px;height:26px;border-radius:8px;background:#FF5722;color:#fff;font-size:13px;font-weight:900;display:inline-flex;align-items:center;justify-content:center}' +
        '.v383KQuery{margin:0;font-size:12.5px;font-weight:800;line-height:1.4;color:#475569}' +
        'html[data-theme="dark"] .v383KQuery{color:#cbd5e1}' +
        '.v383KNote{margin:0;font-size:11px;font-weight:800;line-height:1.4;color:#64748b}' +
        'html[data-theme="dark"] .v383KNote{color:#94A3B8}' +
        '.v383KlookBtn{width:100%;min-height:46px;border-radius:12px;border:0;background:#0F172A;color:#FFC62E;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;letter-spacing:.1px}' +
        '.v383KlookBtn:active{filter:brightness(1.15)}' +
        '.v383QrBox{width:150px;height:150px;margin:2px auto;padding:6px;background:#fff;border-radius:12px;border:1px solid rgba(100,116,139,.25);box-sizing:border-box}' +
        '.v383QrBox svg{width:100%;height:100%;display:block}' +
        '.v383QrFallback{font-size:10px;font-weight:800;color:#111827;word-break:break-all;padding:4px}' +
        '.v383FreeMsg{margin:0;font-size:13.5px;font-weight:900;line-height:1.45;color:#9A3412}' +
        'html[data-theme="dark"] .v383FreeMsg{color:#fed7aa}' +
        /* 입력 · 예시 칩 */
        '.v383AiInputRow{flex:0 0 auto;display:flex;gap:6px;padding:8px 12px 4px;border-top:1px solid rgba(100,116,139,.16)}' +
        '.v383AiInput{flex:1 1 auto;min-width:0;min-height:42px;border-radius:12px;border:1.5px solid rgba(100,116,139,.35);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13.5px;font-weight:700;padding:0 12px;box-sizing:border-box}' +
        '.v383AiSend{flex:0 0 auto;min-height:42px;padding:0 14px;border-radius:12px;border:0;background:#0F172A;color:#FFC62E;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v383AiChips{flex:0 0 auto;display:flex;gap:6px;padding:6px 0 calc(10px + env(safe-area-inset-bottom,0px));overflow-x:auto;-webkit-overflow-scrolling:touch;scroll-padding-left:12px;background:rgba(100,116,139,.05)}' +
        '.v383Chip{flex:0 0 auto;min-height:36px;padding:0 12px;border-radius:999px;border:1.5px solid rgba(245,158,11,.55);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '.v383Chip:first-child{margin-left:12px}.v383Chip:last-child{margin-right:12px}' +
        '.v383Chip:active{filter:brightness(.96)}' +
        /* 발견성 — 예약·투어 화면 상단 한 줄 마이크 힌트 */
        '.v383MicHint{display:flex;align-items:center;gap:8px;margin:0 0 8px;padding:8px 10px 8px 12px;border-radius:13px;border:1.5px solid rgba(245,158,11,.5);background:linear-gradient(160deg,rgba(255,224,138,.32) 0%,rgba(250,204,21,.12) 100%)}' +
        '.v383MhTxt{flex:1 1 auto;min-width:0;font-size:12px;font-weight:900;line-height:1.35;color:#7C4A03;word-break:keep-all}' +
        'html[data-theme="dark"] .v383MhTxt{color:#fde68a}' +
        '.v383MhBtn{flex:0 0 auto;width:38px;height:38px;border-radius:50%;border:0;background:#0F172A;color:#FFC62E;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}' +
        '.v383MhBtn svg{width:20px;height:20px;stroke:currentColor}' +
        /* 여행지 첫 입력 1회성 팁 */
        '.v383DestTip{position:fixed;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom,0px));z-index:100080;max-width:436px;margin:0 auto;display:flex;align-items:center;gap:8px;padding:10px 10px 10px 13px;border-radius:15px;background:#0F172A;color:#F8FAFC;box-shadow:0 14px 36px rgba(0,0,0,.4);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v383DestTip[hidden]{display:none !important}' +
        '.v383DestTipTxt{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:900;line-height:1.4;word-break:keep-all;color:#FDE68A}' +
        '.v383DestTipBtn{flex:0 0 auto;min-height:34px;padding:0 11px;border-radius:999px;border:0;background:#FFC62E;color:#2B1D00;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        /* v385 41번 — 대화·결과가 뜨면 내용은 맨 위로, 꿀벌(마이크) 버튼은 입력창 옆 아래(엄지 자리)로 작게 */
        '.v383Chat.v385Convo .v383ChatBody{padding-top:4px;justify-content:flex-start}' +
        '.v383AiInputRow #v383BeeStage{flex:0 0 auto;flex-direction:row;padding:0;margin:0;gap:0}' +
        '.v383AiInputRow #v383BeeStage .v383AiStatus{display:none!important}' +
        '.v383AiInputRow #v383BeeBtn{width:46px;height:46px}' +
        '.v383AiInputRow .v383BeeImg{width:42px;height:42px;filter:none;animation:none}' +
        '.v383AiInputRow .v383BeeRing{inset:2px}' +
        '.v383AiInputRow #v383BeeStage[data-state="listening"] .v383BeeImg{animation:v383Float 1.2s ease-in-out infinite}' +
        '.v383AiTts{flex:none;min-height:30px;padding:0 9px;border-radius:999px;border:1.5px solid #B8860B;background:#FFF3C4;color:#4A3506;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer;margin-right:4px;-webkit-tap-highlight-color:transparent}' +
        '.v383AiTts.off{background:transparent;color:#6B7280;border-color:rgba(128,128,128,.45)}' +
        'html[data-theme="dark"] .v383AiTts{background:#3B3413;color:#FDE68A;border-color:#B8860B}' +
        'html[data-theme="dark"] .v383AiTts.off{background:transparent;color:#8C95A6}' +
        '.v383Chat.v385Convo .v383AiFlow{order:0}' +
        '.v383Chat.v385Convo #v383AiScroll{overflow-y:auto}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  화면 만들기
   * ------------------------------------------------------------------ */
  function ensureModal() {
    var o = el('v383AiModal');
    if (o) return o;
    o = document.createElement('div');
    o.id = 'v383AiModal'; o.className = 'v383Overlay promodal'; o.hidden = true;
    o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.setAttribute('aria-label', t('title'));
    o.innerHTML =
      '<div class="v383Chat" data-v383-stop="1">' +
      '<div class="v383ChatHead"><div class="v383ChatTitle"><b id="v383AiTitle">' + esc(t('title')) + '</b><span class="v383PremBadge" id="v383PremBadge">' + esc(t('prem')) + '</span></div>' +
      '<button type="button" id="v383AiTts" class="v383AiTts" data-v383-act="tts-toggle" aria-pressed="true" aria-label="' + esc(t('ttsAria')) + '" title="' + esc(t('ttsAria')) + '">' + esc(t('ttsOn')) + '</button>' +
      '<button type="button" id="v383AiClose" class="v383AiX" aria-label="' + esc(t('close')) + '" title="' + esc(t('close')) + '">✕</button></div>' +
      '<p class="v383AiGuide" id="v383AiGuide">' + esc(t('guide')) + '</p>' +
      '<div class="v383ChatBody" id="v383AiScroll">' +
      '<div class="v383BeeStage" id="v383BeeStage" data-state="idle">' +
      '<button type="button" id="v383BeeBtn" class="v383BeeBtn" aria-label="' + esc(t('idle')) + '" title="' + esc(t('idle')) + '"><span class="v383BeeRing" aria-hidden="true"></span><img class="v383BeeImg" src="ai-chat-bee.png" alt="" draggable="false"></button>' +
      '<p class="v383AiStatus" id="v383AiStatus">' + esc(t('idle')) + '</p></div>' +
      '<div class="v383AiFlow"><div class="v383AiUser" id="v383AiUser" hidden></div><div class="v383AiReply" id="v383AiReply" hidden></div><div class="v383AiCards" id="v383AiCards"></div></div>' +
      '</div>' +
      '<div class="v383AiInputRow"><input id="v383AiInput" class="v383AiInput" type="text" maxlength="200" autocomplete="off" placeholder="' + esc(t('inputPh')) + '" aria-label="' + esc(t('inputPh')) + '"><button type="button" id="v383AiSend" class="v383AiSend">' + esc(t('send')) + '</button></div>' +
      '<div class="v383AiChips" id="v383AiChips"></div>' +
      '</div>';
    (document.body || document.documentElement).appendChild(o);
    o.addEventListener('click', onModalClick, false);
    var inp = el('v383AiInput');
    if (inp) inp.addEventListener('keydown', function (ev) {
      try { if (ev && (ev.key === 'Enter' || ev.keyCode === 13)) { ev.preventDefault(); submitText(inp.value); } } catch (e0) { }
    });
    return o;
  }
  /* v387 58-1: 일반 질문/대화 예시 칩 — 자동 예약 칩과 번갈아 섞어 배치한다 (7개 국어) */
  var GENERAL_CHIPS = [
    { ko: '공항 흡연실 어디?', en: 'Where is the airport smoking room?', ja: '空港の喫煙所はどこ？', zh: '机场吸烟室在哪？', th: 'ห้องสูบบุหรี่ในสนามบินอยู่ไหน?', vi: 'Phòng hút thuốc ở sân bay ở đâu?', es: '¿Dónde está la zona de fumadores del aeropuerto?', ru:'Где находится курительная комната в аэропорту?' },
    { ko: '오늘 환율 얼마야?', en: "What's today's exchange rate?", ja: '今日の為替レートは？', zh: '今天汇率是多少？', th: 'วันนี้อัตราแลกเปลี่ยนเท่าไหร่?', vi: 'Tỷ giá hôm nay bao nhiêu?', es: '¿Cuál es el tipo de cambio de hoy?' },
    { ko: '태국 기본 인사말', en: 'Basic Thai greetings', ja: 'タイ語の基本あいさつ', zh: '泰语基本问候语', th: 'คำทักทายพื้นฐานภาษาไทย', vi: 'Lời chào cơ bản tiếng Thái', es: 'Saludos básicos en tailandés', ru:'Базовые тайские приветствия' }
  ];
  function generalChips() {
    var lg = lang(); var out = [];
    for (var i = 0; i < GENERAL_CHIPS.length; i++) { var r = GENERAL_CHIPS[i]; out.push(String(r[lg] || r.ko || '')); }
    return out;
  }
  function chipList() {
    var r = R();
    var book = null;
    if (r && typeof r.buildExamplePrompts === 'function') { try { var a = r.buildExamplePrompts(destCity()); if (a && a.length) book = a; } catch (e0) { } }
    if (!book && r && r.EXAMPLE_PROMPTS && r.EXAMPLE_PROMPTS.length) book = r.EXAMPLE_PROMPTS.slice();
    if (!book) book = ['다낭 바나힐 투어 찾아 줘', '제일 가까운 마사지샵', '방콕 eSIM 최저가'];
    var gen = generalChips();
    var out = [];
    var n = Math.max(book.length, gen.length);
    for (var i = 0; i < n; i++) { if (i < book.length) out.push(book[i]); if (i < gen.length) out.push(gen[i]); }
    return out;
  }
  function paintChips() {
    var box = el('v383AiChips'); if (!box) return;
    var list = chipList(); S.chips = list.slice();
    var h = '';
    for (var i = 0; i < list.length; i++) {
      h += '<button type="button" class="v383Chip" id="v383Chip' + i + '" data-v383-chip="' + esc(list[i]) + '">' + esc(list[i]) + '</button>';
    }
    box.innerHTML = h;
  }
  function setStatus(state) {
    S.status = state || 'idle';
    try { applyLayout(); } catch (eL0) { }
    var stg = el('v383BeeStage'), tx = el('v383AiStatus');
    if (stg) stg.setAttribute('data-state', S.status);
    if (tx) tx.textContent = t(S.status === 'listening' ? 'listening' : (S.status === 'searching' ? 'searching' : 'idle'));
    var bb = el('v383BeeBtn'); if (bb) bb.setAttribute('aria-label', tx ? tx.textContent : t('idle'));
  }
  /* v385 41번: 대화·결과 카드가 뜨면 내용을 맨 위로 올리고 꿀벌 버튼을 작게 입력창 옆으로 내린다 (빈 화면은 큰 꿀벌 중앙) */
  function applyLayout() {
    try {
      var chat = qs('.v383Chat'), stage = el('v383BeeStage'), row = qs('.v383AiInputRow'), body = el('v383AiScroll');
      var convo = !!(S.said || S.reply || S.cards);
      if (chat) { if (convo) chat.classList.add('v385Convo'); else chat.classList.remove('v385Convo'); }
      if (!stage) return;
      if (convo) {
        if (row && stage.parentNode !== row) row.insertBefore(stage, row.firstChild);
      } else {
        if (body && stage.parentNode !== body) body.insertBefore(stage, body.firstChild);
      }
    } catch (e) { }
  }
  function paintFlow() {
    var u = el('v383AiUser'), rp = el('v383AiReply'), cs = el('v383AiCards');
    if (u) { u.textContent = S.said || ''; u.hidden = !S.said; }
    if (rp) { rp.textContent = S.reply || ''; rp.hidden = !S.reply; }
    if (cs) cs.innerHTML = S.cards || '';
    applyLayout();
  }
  function scrollTop0() { try { var sc = el('v383AiScroll'); if (sc) sc.scrollTop = 0; } catch (e) { } }

  /* ------------------------------------------------------------------ *
   *  결과 카드
   * ------------------------------------------------------------------ */
  function badgesHtml(list) {
    if (!list || !list.length) return '';
    var h = '<div class="v383Badges">';
    for (var i = 0; i < list.length; i++) h += '<span class="v383Badge">' + esc(list[i]) + '</span>';
    return h + '</div>';
  }
  function needDatetimeHtml(res) {
    var cands = res.candidates || res.shops || [];
    var h = '';
    for (var i = 0; i < cands.length; i++) {
      var c = cands[i] || {};
      var badges = [];
      if (c.distanceLabel) badges.push(c.distanceLabel);
      if (c.ratingAvg > 0) badges.push('★' + (Math.round(Number(c.ratingAvg) * 10) / 10));
      if (c.availableSlotCount) badges.push('빈 시간 ' + c.availableSlotCount);
      h += '<div class="v383Card' + (i === 0 ? ' rec' : '') + '" data-v383-shop="' + esc(c.shopId || '') + '">' +
        '<div class="v383CTop"><b>' + esc(c.name || '가게') + '</b><span class="v383Rank">' + esc(i === 0 ? t('topRec') : t('rankN', { n: i + 1 })) + '</span></div>' +
        (c.sectionName ? '<small>' + esc(c.sectionName) + (c.itemName ? ' · ' + esc(c.itemName) : '') + '</small>' : '') +
        badgesHtml(badges) +
        (c.landmark || c.localAddress ? '<small>' + esc(c.landmark || c.localAddress) + '</small>' : '') +
        '</div>';
    }
    h += '<div class="v383Card" id="v383NeedHint" style="border-style:dashed"><small>' + esc(t('needDateHint')) + '</small></div>';
    return h;
  }
  function confirmHtml(res) {
    var c = res.confirmCard || {};
    var badges = [];
    if (c.distanceLabel) badges.push(c.distanceLabel);
    if (c.shopRegion) badges.push(c.shopRegion);
    badges.push(t('official'));
    var lines = '';
    var ls = c.lines || [];
    for (var i = 0; i < ls.length; i++) lines += '<div>' + esc(ls[i]) + '</div>';
    var prem = isPremium();
    var acts = '';
    if (prem) {
      acts = '<div class="v383BtnRow"><button type="button" class="v383BtnPri" id="v383BkConfirm" data-v383-act="confirm">' + esc(c.confirmLabel || t('confirm')) + '</button>' +
        '<button type="button" class="v383BtnSm" id="v383BkRecall" data-v383-act="recall">' + esc(c.cancelLabel || t('recall')) + '</button></div>';
    } else {
      acts = '<div class="v383PremNote" id="v383PremNote">' + esc(t('premiumNote')) + '</div>' +
        '<div class="v383BtnRow"><button type="button" class="v383BtnSm" id="v383OpenBookTab" data-v383-act="open-booktab">' + esc(t('openBookTab')) + '</button>' +
        '<button type="button" class="v383BtnSm" id="v383BkRecall" data-v383-act="recall">' + esc(c.cancelLabel || t('recall')) + '</button></div>';
    }
    return '<div class="v383Card rec" id="v383ConfirmCard" data-v383-shop="' + esc(c.shopId || '') + '" data-v383-date="' + esc(c.date || '') + '" data-v383-time="' + esc(c.time || '') + '">' +
      '<div class="v383CTop"><b>' + esc(c.title || t('bookTitle')) + '</b><span class="v383Rank">' + esc(t('topRec')) + '</span></div>' +
      '<b class="v383CName">' + esc(c.shopName || '가게') + '</b>' +
      badgesHtml(badges) +
      '<div class="v383ConfLines" id="v383ConfLines">' + (lines || (esc(c.date || '') + ' ' + esc(c.time || '') + ' · ' + esc(c.partySize || 1) + '명')) + '</div>' +
      '<p class="v383PayNote">' + esc(c.paymentNote || t('payNote')) + '</p>' +
      acts + '</div>';
  }
  function klookCardHtml(a) {
    if (!a) return '';
    var badges = (a.badges && a.badges.length) ? badgesHtml(a.badges) : '';
    return '<div class="v383KlookCard" id="v383KlookCard" data-v383-open-mode="' + esc(a.openMode || 'in_app_custom_tab') + '" data-v383-autotranslate="' + (a.autoTranslate === false ? 'false' : 'true') + '" data-v383-aid="' + esc(a.aid || '') + '" data-v383-url="' + esc(a.url || '') + '">' +
      '<div class="v383KTop"><span class="v383KLogo" aria-hidden="true">K</span><b>' + esc(a.title || '클룩 투어·티켓 예약') + '</b></div>' +
      badges +
      (a.query ? '<p class="v383KQuery">' + esc(a.query) + '</p>' : '') +
      '<p class="v383KNote">' + esc(a.note || '') + '</p>' +
      '<button type="button" class="v383KlookBtn" id="v383KlookOpen" data-v383-act="open-klook">' + esc(a.ctaLabel || a.openLabel || '앱 안에서 바로 열기') + '</button>' +
      '</div>';
  }
  function freeBoardHtml(res) {
    var a = res.action || {}; var qr = res.qr || a.qr || {};
    var qsvg = '';
    try { if (window.jb376Themes && typeof window.jb376Themes.qrSvg === 'function') qsvg = String(window.jb376Themes.qrSvg(qr.payload || 'https://june-bee.pages.dev/', '#111827') || ''); } catch (e0) { }
    if (!qsvg) qsvg = '<div class="v383QrFallback">' + esc(qr.payload || '') + '</div>';
    var msg = res.message || (R() ? R().FREE_BOARD_MESSAGE : '공식 제휴사가 아니라 직접 예약하셔야 합니다.');
    return '<div class="v383Card" id="v383FreeBoardCard">' +
      '<div class="v383CTop"><b>' + esc((qr.shopName || (a.shop && a.shop.shopName) || '업체')) + '</b><span class="v383Rank warn">직접 예약</span></div>' +
      '<p class="v383FreeMsg" id="v383FreeMsg">' + esc(msg) + '</p>' +
      '<div class="v383QrBox" id="v383FreeQr" aria-label="' + esc(qr.label || t('freeQr')) + '">' + qsvg + '</div>' +
      '<small>' + esc(qr.label || t('freeQr')) + (qr.cardName ? ' · ' + esc(qr.cardName) : '') + '</small>' +
      (a.note ? '<p class="v383PayNote">' + esc(a.note) + '</p>' : '') +
      '</div>';
  }
  function successHtml(res) {
    var b = res.booking || {};
    var price = (b.quoteOnly ? '상담 후 견적' : ((Number(b.totalPrice) || 0).toLocaleString('ko-KR') + ' ' + String(b.currency || 'THB')));
    try { var DU383 = window.jb381 && jb381.util; if (DU383 && DU383.discAppliedOf && DU383.discAppliedOf(b)) { var ds383 = DU383.discSnap(b); price = String(Number(ds383.origTotal) || 0).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + ' ' + String(b.currency || 'THB') + ' → ' + String(Number(ds383.totalPrice) || 0).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + ' ' + String(b.currency || 'THB') + (ds383.discountPct > 0 ? ' (' + ds383.discountPct + '% 할인)' : ''); } } catch (eD383) { }
    var badge = [];
    if (b.itemName) badge.push(b.itemName);
    if (b.durationMin) badge.push(b.durationMin + '분');
    badge.push(price);
    var when = String(b.date || '') + (b.time ? ' ' + b.time + (b.endTime && b.endTime !== b.time ? '~' + b.endTime : '') : '') + ' · ' + (b.partySize || 1) + '명';
    return '<div class="v383Card ok" id="v383BookOk" data-v383-booking-id="' + esc(b.bookingId || '') + '" data-v383-room-id="' + esc(res.roomId || '') + '">' +
      '<div class="v383CTop"><b>' + esc(t('bookOkTitle')) + '</b><span class="v383Rank ok">' + esc(t('requested')) + '</span></div>' +
      '<b class="v383CName">' + esc(b.shopName || '가게') + '</b>' +
      (b.bookingNo ? '<small id="v383BookingNo">예약번호 ' + esc(b.bookingNo) + '</small>' : '') +
      badgesHtml(badge) +
      '<div class="v383ConfLines"><div>' + esc(when) + '</div></div>' +
      '<p class="v383PayNote">' + esc(t('payNote')) + '</p>' +
      '<div class="v383BtnRow"><button type="button" class="v383BtnPri" id="v383OpenRoom" data-v383-act="open-room">' + esc(t('openRoom')) + '</button>' +
      '<button type="button" class="v383BtnSm" data-v383-act="close">' + esc(t('close')) + '</button></div></div>';
  }

  function renderResult(res) {
    S.result = res || null;
    S.reply = (res && res.reply) ? String(res.reply) : '';
    S.klook = null; S.booking = null; S.roomId = '';
    var h = '';
    if (!res) { S.reply = t('noResult'); }
    else if (res.stage === 'klook_one_touch') { S.klook = res.action || null; h = klookCardHtml(S.klook); }
    else if (res.stage === 'no_shops') {
      /* v389: 직접 제휴 가게 0건 → 클룩 검색 제휴 링크 폴백 카드 + 낭독용 안내 문장 */
      S.klook = res.fallbackKlook || null; h = klookCardHtml(S.klook);
      if (!S.reply) S.reply = (S.klook && S.klook.fallbackSpeech) || '아직 이 지역에 직접 제휴 가게가 없어요. 대신 클룩에서 바로 찾아보실 수 있게 열어 드릴게요.';
    }
    else if (res.stage === 'need_datetime') { h = needDatetimeHtml(res); }
    else if (res.stage === 'confirm') { h = confirmHtml(res); }
    else if (res.stage === 'free_board_qr') { h = freeBoardHtml(res); }
    else if (res.stage === 'no_availability' || res.stage === 'cancelled') { h = ''; }
    else { h = ''; }
    S.cards = h;
    paintFlow(); scrollTop0();
    /* v389: AI 답변을 짧은 핵심 문장으로 낭독(음성 ON 일 때만) */
    if (S.reply) { try { speakOut(S.reply); } catch (eTts1) { } }
  }
  function showErrorCard(msg) {
    S.reply = String(msg || t('errGeneric'));
    S.cards = '';
    paintFlow(); scrollTop0();
  }

  /* ------------------------------------------------------------------ *
   *  문장 보내기 → 라우터
   * ------------------------------------------------------------------ */
  function submitText(text) {
    var txt = String(text == null ? '' : text).trim();
    if (!txt || S.busy) return false;
    var r = R();
    if (!r) { showErrorCard(t('errGeneric')); return false; }
    S.said = txt; S.reply = ''; S.cards = ''; S.klook = null; S.result = null;
    paintFlow();
    setStatus('searching');
    S.busy = true; haptic();
    var ctx = {
      fetchJson: fetchJson, apiBase: API_BASE, context: S.ctx,
      userLocation: myLoc(), userCard: myCard(), now: Date.now()
    };
    try {
      Promise.resolve(r.route(txt, ctx)).then(function (res) {
        S.busy = false; setStatus('idle');
        if (res && res.stage === 'submit' && res.bookingPayload) {
          S.ctx = res.context || S.ctx;
          S.reply = res.reply || ''; S.cards = '';
          paintFlow();
          sendBooking(res.bookingPayload);
          return;
        }
        S.ctx = (res && res.context) ? res.context : null;
        renderResult(res);
      }, function () {
        S.busy = false; setStatus('idle'); showErrorCard(t('errNet'));
      });
    } catch (e) {
      S.busy = false; setStatus('idle'); showErrorCard(t('errNet'));
    }
    return true;
  }

  function bookingErrText(res) {
    var code = String((res && (res.error || (res.detail && res.detail))) || '');
    if (code === 'slot_full') return t('errSlotFull');
    if (code === 'duplicate_request') return t('errDuplicate');
    if (code === 'slot_closed' || code === 'section_closed' || code === 'bad_transition' || code === 'conflict') return t('errClosed');
    return t('errGeneric');
  }

  function sendBooking(payload) {
    if (!payload) return false;
    if (!isPremium()) {
      S.cards = '<div class="v383Card rec"><div class="v383PremNote">' + esc(t('premiumNote')) + '</div>' +
        '<div class="v383BtnRow"><button type="button" class="v383BtnSm" data-v383-act="open-booktab">' + esc(t('openBookTab')) + '</button></div></div>';
      paintFlow(); return false;
    }
    var r = R(); if (!r) return false;
    setStatus('searching'); S.busy = true;
    try {
      Promise.resolve(r.submitBooking(payload, { fetchJson: fetchJson, apiBase: API_BASE })).then(function (res) {
        S.busy = false; setStatus('idle');
        if (res && res.ok && res.booking) {
          S.ctx = null; S.result = null; S.klook = null;
          S.booking = res.booking; S.roomId = res.roomId || res.booking.roomId || '';
          S.reply = t('bookDone');
          S.cards = successHtml(res);
          paintFlow(); scrollTop0();
          try { speakOut(S.reply); } catch (eTts2) { }
          return;
        }
        showErrorCard(bookingErrText(res));
      }, function () { S.busy = false; setStatus('idle'); showErrorCard(t('errNet')); });
    } catch (e) { S.busy = false; setStatus('idle'); showErrorCard(t('errNet')); }
    return true;
  }

  /* ------------------------------------------------------------------ *
   *  클룩 — 앱 안에서 바로 열기 (자동 번역 OFF · Custom Tab 역할의 인앱 WebView)
   * ------------------------------------------------------------------ */
  function openKlook(a) {
    var act = a || S.klook; if (!act || !act.url) return false;
    var url = String(act.url), title = String(act.title || 'Klook');
    var lc = langTag();
    try { var b0 = window.AndroidBridge; if (b0 && typeof b0.openInAppBrowserLangNoTr === 'function') { if (b0.openInAppBrowserLangNoTr(url, title, lc)) return true; } } catch (e0) { }
    try { var b1 = window.AndroidBridge; if (b1 && typeof b1.openInAppBrowserLang === 'function') { if (b1.openInAppBrowserLang(url, title, lc)) return true; } } catch (e1) { }
    try { var n = window.AndroidNative; if (n && typeof n.openInAppBrowser === 'function') { if (n.openInAppBrowser(url, title)) return true; } } catch (e2) { }
    try { var b2 = window.AndroidBridge; if (b2 && typeof b2.openInAppBrowser === 'function') { if (b2.openInAppBrowser(url, title)) return true; } } catch (e3) { }
    try { if (window.jb366Links && typeof window.jb366Links.openInApp === 'function') { if (window.jb366Links.openInApp(url, title)) return true; } } catch (e4) { }
    try { if (window.jb215 && typeof window.jb215.openUrl === 'function') { window.jb215.openUrl(url); return true; } } catch (e5) { }
    try { window.open(url, '_blank'); return true; } catch (e6) { }
    try { location.href = url; return true; } catch (e7) { }
    return false;
  }
  function openBookingTab() {
    try { if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ tab: 'autoreserve' }); close(); return true; } } catch (e0) { }
    try { var tb = qs('#ch3Tabs5 [data-tab="autoreserve"]'); if (tb && tb.click) { tb.click(); close(); return true; } } catch (e1) { }
    return false;
  }
  function openRoom() {
    var rid = S.roomId; if (!rid) return false;
    try { if (window.jb381 && window.jb381.room && typeof window.jb381.room.open === 'function') { close(); return !!window.jb381.room.open(rid); } } catch (e0) { }
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  음성 입력 — v396 P0: 안드로이드 네이티브 STT 브리지(AndroidBridge.startListening) 1순위
   *     · 웹/미지원 환경에서만 SpeechRecognition 폴백
   *     · interimResults(srPartial) 실시간 입력창 반영 · srFinal → 자동 전송 · 실패 이유 토스트
   * ------------------------------------------------------------------ */
  function SR() { try { return window.SpeechRecognition || window.webkitSpeechRecognition || null; } catch (e) { return null; } }
  function nativeSttBridge() {
    try { var B = window.AndroidBridge; if (B && typeof B.startListening === 'function') return B; } catch (e0) { }
    try { var N = window.AndroidNative; if (N && typeof N.startListening === 'function') return N; } catch (e1) { }
    return null;
  }
  var v396NativeOn = false, v396Wired = false, v396SawStart = false, v396Partial = '', v396Err = '', v396Engine = '';
  function voiceOnNativeEv(ev, fn) {
    try { if (typeof window.__jbOn === 'function') { window.__jbOn(ev, fn); return; } } catch (e0) { }
    try { window.addEventListener('android:' + ev, function (e) { try { fn((e && e.detail) || {}); } catch (x) { } }); } catch (e1) { }
  }
  function setAiInput(txt) { var inp = el('v383AiInput'); if (inp) { try { inp.value = String(txt == null ? '' : txt); } catch (e0) { } } }
  function wireNativeStt() {
    if (v396Wired) return; v396Wired = true;
    voiceOnNativeEv('srEngine', function (d) { try { v396Engine = String((d && d.engine) || ''); } catch (e0) { } });
    voiceOnNativeEv('srStart', function () { if (!v396NativeOn) return; v396SawStart = true; });
    voiceOnNativeEv('srPartial', function (d) {
      if (!v396NativeOn) return;
      var tx = String((d && d.text) || '').trim(); if (!tx) return;
      v396SawStart = true; v396Partial = tx;
      setAiInput(tx);
    });
    voiceOnNativeEv('srFinal', function (d) {
      if (!v396NativeOn) return;
      var tx = String((d && d.text) || v396Partial || '').trim();
      v396SawStart = true;
      if (tx) setAiInput(tx);
      stopVoice();
      if (tx) submitText(tx);
      else toast(t('micFail') + ' · no-speech');
    });
    voiceOnNativeEv('srError', function (d) {
      if (!v396NativeOn) return;
      var code = String((d && (d.code || d.error)) || 'other'); v396Err = code;
      stopVoice();
      if (code === 'not-allowed' || code === 'service-not-allowed' || code === 'permission') toast(t('micDenied') + ' · ' + code);
      else if (code === 'no-speech' || code === 'aborted') toast('음성을 듣지 못했어요 · 다시 눌러 주세요 (' + code + ')');
      else toast(t('micFail') + ' · ' + code);
    });
    voiceOnNativeEv('srEnd', function () {
      if (!v396NativeOn) return;
      var tx = String(v396Partial || '').trim();
      stopVoice();
      if (tx) submitText(tx);
      else if (v396Err !== 'aborted') toast('음성을 듣지 못했어요 · 다시 눌러 주세요 (' + (v396Err || 'no-speech') + ')');
    });
  }
  function stopVoice() {
    listening = false; S.voice = false;
    try { if (rec && typeof rec.stop === 'function') rec.stop(); } catch (e0) { }
    if (v396NativeOn) {
      try { var Bs = nativeSttBridge(); if (Bs && typeof Bs.stopListening === 'function') Bs.stopListening(); } catch (e1) { }
      try { var Bs2 = nativeSttBridge(); if (Bs2 && typeof Bs2.setBeechatVoiceBasic === 'function') Bs2.setBeechatVoiceBasic(false); } catch (e2) { }
    }
    v396NativeOn = false; rec = null;
    if (S.status === 'listening') setStatus('idle');
  }
  function startVoice() {
    try { stopTts(); } catch (eTts5) { }   /* v389: 꿀벌(마이크) 버튼을 누르면 음성 답변 즉시 중지 — 에코·끼어들기 방지 */
    if (listening) { stopVoice(); return true; }
    /* v396 P0: 안드로이드 앱에서는 네이티브 STT 브리지 1순위 (WebView SpeechRecognition 먹통 해결) */
    var NB = nativeSttBridge();
    if (NB) {
      try {
        wireNativeStt();
        v396NativeOn = true; v396SawStart = false; v396Partial = ''; v396Err = ''; v396Engine = '';
        listening = true; S.voice = true; rec = null;
        setStatus('listening');
        try { if (typeof NB.setBeechatVoiceBasic === 'function') NB.setBeechatVoiceBasic(true); } catch (eB0) { }
        NB.startListening(langTag(), false, true);
        return true;
      } catch (eNs) {
        v396NativeOn = false; listening = false; S.voice = false; setStatus('idle');
        toast(t('micFail') + ' · native-start');
        return false;
      }
    }
    var SRec = SR();
    if (!SRec) { toast(t('noVoice')); return false; }
    try {
      var r = new SRec();
      try { r.lang = langTag(); } catch (eL) { }
      try { r.interimResults = true; } catch (eI) { }
      try { r.continuous = false; } catch (eC) { }
      try { r.maxAlternatives = 1; } catch (eM) { }
      rec = r; listening = true; S.voice = true;
      setStatus('listening');
      r.onresult = function (ev) {
        try {
          var interim = '', finalTxt = '';
          var n = (ev && ev.results && ev.results.length) || 0;
          for (var i = (ev && ev.resultIndex) || 0; i < n; i++) {
            var res = ev.results[i]; if (!res) continue;
            var tx = (res[0] && res[0].transcript) || '';
            if (res.isFinal) finalTxt += tx; else interim += tx;
          }
          var got = String(finalTxt || interim || '').trim();
          if (got) setAiInput(got);
          if (String(finalTxt || '').trim()) {
            var say = String(finalTxt).trim();
            stopVoice(); submitText(say);
          }
        } catch (eR) { }
      };
      r.onerror = function (ev) {
        var code = (ev && (ev.error || ev.code)) || '';
        stopVoice();
        if (code === 'not-allowed' || code === 'service-not-allowed' || code === 'permission') toast(t('micDenied') + ' · ' + code);
        else if (code !== 'no-speech' && code !== 'aborted') toast(t('micFail') + ' · ' + (code || 'other'));
      };
      r.onend = function () { if (listening) stopVoice(); };
      r.start();
      return true;
    } catch (eS) {
      stopVoice(); toast(t('micFail') + ' · start'); return false;
    }
  }

  /* ------------------------------------------------------------------ *
   *  열기 · 닫기 · 클릭 처리
   * ------------------------------------------------------------------ */
  function open(opts) {
    try {
      injectCss();
      var o = ensureModal();
      var tl = el('v383AiTitle'); if (tl) tl.textContent = t('title');
      var pb = el('v383PremBadge'); if (pb) pb.textContent = t('prem');
      paintTts();
      var cl = el('v383AiClose'); if (cl) { cl.setAttribute('aria-label', t('close')); cl.title = t('close'); }
      var inp = el('v383AiInput'); if (inp) { inp.placeholder = t('inputPh'); inp.setAttribute('aria-label', t('inputPh')); }
      var sb = el('v383AiSend'); if (sb) sb.textContent = t('send');
      paintChips();
      paintFlow();
      setStatus(S.status === 'idle' ? 'idle' : S.status);
      o.hidden = false; S.open = true;
      if (opts && opts.text) submitText(opts.text);
      haptic();
      return true;
    } catch (e) { return false; }
  }
  function close() {
    var o = el('v383AiModal'); if (o) o.hidden = true;
    S.open = false;
    if (listening) stopVoice();
    try { stopTts(); } catch (eTts3) { }   /* v389: 창을 닫으면 재생 중인 음성 답변 즉시 중지 */
    return true;
  }
  function onModalClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var o = el('v383AiModal');
      if (tg === o) { close(); return; }
      if (tg.closest('#v383AiClose')) { ev.preventDefault(); close(); return; }
      if (tg.closest('#v383AiTts')) { ev.preventDefault(); ev.stopPropagation(); toggleTts(); return; }
      if (tg.closest('#v383BeeBtn')) { ev.preventDefault(); ev.stopPropagation(); try { stopTts(); } catch (eTts4) { } startVoice(); return; }
      var chip = tg.closest('[data-v383-chip]');
      if (chip) { ev.preventDefault(); ev.stopPropagation(); submitText(chip.getAttribute('data-v383-chip') || ''); return; }
      if (tg.closest('#v383AiSend')) { ev.preventDefault(); var inp = el('v383AiInput'); submitText(inp ? inp.value : ''); return; }
      var actEl = tg.closest('[data-v383-act]');
      if (!actEl) return;
      var act = String(actEl.getAttribute('data-v383-act') || '');
      ev.preventDefault(); ev.stopPropagation();
      if (act === 'confirm') {
        if (S.result && S.result.bookingPayload) sendBooking(S.result.bookingPayload);
        else if (S.result && S.result.context && S.result.context.pending) sendBooking(S.result.context.pending.bookingPayload);
        return;
      }
      if (act === 'recall') { submitText('취소'); return; }
      if (act === 'open-klook') { openKlook(); return; }
      if (act === 'open-booktab') { openBookingTab(); return; }
      if (act === 'open-room') { openRoom(); return; }
      if (act === 'close') { close(); return; }
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  발견성 — 예약·투어 화면 상단 한 줄 마이크 힌트 · 여행지 첫 입력 1회성 팁
   * ------------------------------------------------------------------ */
  function micHintText() {
    try { var r = R(); if (r && typeof r.buildMicHint === 'function') return r.buildMicHint(destCity()); } catch (e0) { }
    return '말로 해 보세요: 방콕 디너크루즈 2명';
  }
  function paintMicHint() {
    var tx = el('v383MicHintTxt'); if (tx) { var s = micHintText(); if (tx.textContent !== s) tx.textContent = s; }
    var tx2 = el('v383TourMicHintTxt'); if (tx2) { var s2 = micHintText(); if (tx2.textContent !== s2) tx2.textContent = s2; }
  }
  function hintHtml(prefix) {
    return '<span class="v383MhTxt" id="' + prefix + 'Txt"></span>' +
      '<button type="button" class="v383MhBtn" id="' + prefix + 'Btn" aria-label="' + esc(t('hintLabel')) + '" title="' + esc(t('hintLabel')) + '">' + MIC_SVG + '</button>';
  }
  function ensureMicHint() {
    try {
      if (document.hidden) return;
      /* v388 62번: 예약 탭 상단 「말로 해 보세요」 바(#v383MicHint) 완전 제거 — 오너 폰·일반 유저 폰 모두 하단 「자동 예약」 버튼으로 일원화 */
      var oldMh = el('v383MicHint'); if (oldMh && oldMh.parentNode) oldMh.parentNode.removeChild(oldMh);
      var kc = el('v380KlookCard');
      if (kc && kc.parentNode && !el('v383TourMicHint')) {
        var d2 = document.createElement('div'); d2.id = 'v383TourMicHint'; d2.className = 'v383MicHint';
        d2.innerHTML = hintHtml('v383TourMicHint');
        kc.parentNode.insertBefore(d2, kc);
        paintMicHint();
        var b2 = el('v383TourMicHintBtn');
        if (b2) b2.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } open(); });
      }
      paintMicHint();
    } catch (e) { }
  }

  function showDestinationTip(city) {
    var raw = String(city == null ? '' : city).trim(); if (!raw) return false;
    var r = R(); if (!r) return false;
    var tip = null; try { tip = r.buildDestinationTip(raw); } catch (e0) { tip = null; }
    if (!tip) return false;
    try { localStorage.setItem('v383_dest_v1', raw); } catch (e1) { }
    paintMicHint();
    if (el('v383AiModal') && !el('v383AiModal').hidden) paintChips();
    var key = tip.onceKey || 'jb383_destination_tip_v1';
    var seen = false; try { seen = localStorage.getItem(key) === '1'; } catch (e2) { }
    if (seen) return false;
    try { localStorage.setItem(key, '1'); } catch (e3) { }
    try {
      var b = el('v383DestTip');
      if (!b) {
        b = document.createElement('div'); b.id = 'v383DestTip'; b.className = 'v383DestTip';
        (document.body || document.documentElement).appendChild(b);
        b.addEventListener('click', function (ev) {
          try {
            var tg = ev && ev.target;
            if (tg && tg.closest && tg.closest('#v383DestTipBtn')) {
              ev.preventDefault(); ev.stopPropagation();
              var bx = el('v383DestTip'); if (bx) bx.hidden = true;
              open();
            }
          } catch (e4) { }
        });
      }
      b.innerHTML = '<span class="v383DestTipTxt" id="v383DestTipTxt">' + esc(tip.text) + '</span><button type="button" id="v383DestTipBtn" class="v383DestTipBtn">' + esc(t('hintLabel')) + '</button>';
      b.hidden = false;
      try {
        clearTimeout(showDestinationTip._t);
        showDestinationTip._t = setTimeout(function () { var x = el('v383DestTip'); if (x) x.hidden = true; }, 9000);
      } catch (e5) { }
      return true;
    } catch (e6) { return false; }
  }
  function wireDestTip() {
    try {
      document.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target; if (!tg || !tg.closest) return;
          if (tg.closest('#v219WxSearchBtn')) {
            var inp = el('v219WxCity'); var v = inp ? String(inp.value || '').trim() : '';
            if (v) showDestinationTip(v);
          } else if (tg.closest('#ltDestSearchBtn')) {
            var i2 = el('ltDestInput'); var v2 = i2 ? String(i2.value || '').trim() : '';
            if (v2) showDestinationTip(v2);
          }
        } catch (e0) { }
      }, true);
      document.addEventListener('change', function (ev) {
        try {
          var tg = ev && ev.target; if (!tg || !tg.tagName) return;
          var tag = String(tg.tagName).toLowerCase(); if (tag !== 'input' && tag !== 'select') return;
          var id = String(tg.id || '');
          var ph = String((tg.getAttribute && tg.getAttribute('placeholder')) || '');
          var ar = String((tg.getAttribute && tg.getAttribute('aria-label')) || '');
          if (id === 'v219WxCity' || id === 'ltDestInput' || id === 'ltCitySel' || /여행지|도착지|destination/i.test(ph + ' ' + ar)) {
            var v = String(tg.value || '').trim();
            if (v && v.length >= 2) showDestinationTip(v);
          }
        } catch (e1) { }
      }, true);
      document.addEventListener('keydown', function (ev) {
        try {
          if (!ev || (ev.key !== 'Enter' && ev.keyCode !== 13)) return;
          var id = String((ev.target && ev.target.id) || '');
          if (id === 'v219WxCity' || id === 'ltDestInput') {
            var v = String(ev.target.value || '').trim(); if (v) showDestinationTip(v);
          }
        } catch (e2) { }
      }, true);
    } catch (eW) { }
    try {
      document.addEventListener('keydown', function (ev) {
        try {
          if (!ev || (ev.key !== 'Escape' && ev.keyCode !== 27)) return;
          var o = el('v383AiModal'); if (o && !o.hidden) close();
        } catch (e0) { }
      }, true);
    } catch (eE) { }
  }

  /* ------------------------------------------------------------------ *
   *  초기화
   * ------------------------------------------------------------------ */
  var tickTimer = 0;
  function init() {
    try { injectCss(); } catch (e0) { }
    try { wireDestTip(); } catch (e1) { }
    try { ensureLoc(function () { }); } catch (e2) { }
    try { ensureMicHint(); } catch (e3) { }
    try {
      tickTimer = setInterval(function () {
        try { if (document.hidden) return; } catch (eH) { }
        try { ensureMicHint(); } catch (e4) { }
      }, 500);
    } catch (e5) { }
  }

  try {
    window.jb383AiChat = {
      version: VERSION, T: T, t: t,
      open: open, close: close, submitText: submitText, sendBooking: sendBooking,
      openKlook: openKlook, openBookingTab: openBookingTab, openRoom: openRoom,
      startVoice: startVoice, stopVoice: stopVoice,
      voiceEngine: function () { return v396NativeOn ? 'native' : 'fallback'; },
      /* v389 추가: 0원 내장 음성 답변(TTS) — 토글·중지·낭독 */
      tts: { on: ttsOn, toggle: toggleTts, stop: stopTts, speak: function (txt) { return speakOut(txt); }, last: function () { return S.lastTts; } },
      destinationTip: showDestinationTip, micHintText: micHintText,
      relocalize: function () { try { paintChips(); paintMicHint(); setStatus(S.status); var gd = el('v383AiGuide'); if (gd) gd.textContent = t('guide'); var ti = el('v383AiTitle'); if (ti) ti.textContent = t('title'); } catch (e) { } },
      generalChips: generalChips,
      applyLayout: applyLayout,
      state: function () {
        return {
          open: S.open, busy: S.busy, status: S.status, said: S.said, reply: S.reply,
          result: S.result, klook: S.klook, booking: S.booking, roomId: S.roomId, chips: S.chips.slice(),
          context: S.ctx, tts: S.tts, speaking: S.speaking, lastTts: S.lastTts
        };
      }
    };
  } catch (eW) { }
  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
