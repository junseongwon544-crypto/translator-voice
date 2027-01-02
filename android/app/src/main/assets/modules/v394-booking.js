/* =====================================================================
   v394 June bee (1.0.194 / 394) — 클룩급 유저 예약내역 · 예약 상세 · PREMIUM 할인권 · 규정 확인
   ---------------------------------------------------------------------
   75번  유저 예약내역 4탭(전체 / 이용 예정 / 이용후기 작성 / 취소 완료) · 취소 하위 필터 칩
         · 카드형 레이아웃(카테고리 아이콘 + 가게명 / 옵션·날짜·인원·금액 / 우측 둥근 썸네일)
         · 예약 확정=선명한 초록, 취소·거절·만료=흐린 카드 + 회색 안내 박스 + [다시 예약하기]
   75번  예약 상세 — 상단 < · 예약번호 [복사] · 1:1 문의
         · 상태 카드(상태·금액·다시 예약하기·영수증/내역) · 상품 요약 카드(정사각 썸네일·회색 박스)
         · 접힘 행(취소 및 환불 규정 / 포함사항 / 사용방법 / 예약 전 확인사항 / 추가 정보)
         · 하단 기본 예약 정보(예약번호 [복사] · 예약 일자)
   75번  PREMIUM 전용 할인권 — ON+할인율>0 원래 금액 취소선 + 자동 계산 최종 금액 강조
         · OFF/빈 값이면 배너·배지 완전 숨김(표시는 v385/v386)
   v79   예약 전 취소·노쇼 규정 재확인 모달 · 상세 [바로 예약] 단일 요약 → 규정 확인 → 제출
         · 409 cancel_blocked 안내 · 현지 시간대(tz) 적용 취소 마감 계산 · 역할 system 알림은 v381
   v409  115번 — 예약 2단계: 1단계 [예약하기] → 2단계 규정 확인 전용 창(긴 규정 스크롤 · 맨 아래 최종 [예약하기])
         · 스크롤 끝까지 내려야 최종 버튼 활성(checkRuleBottom) · 취소/돌아가기 복귀 · 페이로드/에러/로딩/beforeSubmit 유지
         · 1·2단계 문구 ko/en/ja/zh/th/vi/es 7개 국어(T394 · tr394)
   · index.html 무증가 — v347-gems v394-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb394) return;
  var VERSION = 394;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function JB() { try { return window.jb381 || null; } catch (e) { return null; } }
  function U() { var j = JB(); return (j && j.util) ? j.util : null; }
  function activeState() {
    try { var j = JB(); if (j && j.book && j.book.activeState) return j.book.activeState(); } catch (e0) { }
    try { var j2 = JB(); if (j2 && j2.book && j2.book.state) return j2.book.state(); } catch (e1) { }
    return null;
  }
  function paintState(S) {
    try { var j = JB(); if (j && j.book && j.book.paintState) return j.book.paintState(S); } catch (e0) { }
    try { var j2 = JB(); if (j2 && j2.book && j2.book.paint) return j2.book.paint(); } catch (e1) { }
    return false;
  }
  function esc(s) { var u = U(); if (u && u.esc) return u.esc(s); return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\"/g, '&quot;'); }
  function money(a, c) { var u = U(); if (u && u.money) return u.money(a, c); return Math.round(Number(a) || 0) + ' ' + String(c || 'THB').toUpperCase(); }
  function toast(m) { try { var u = U(); if (u && u.toast) { u.toast(m); return; } } catch (e0) { } }
  function haptic(ms) { try { if (window.jb385Booking && window.jb385Booking.haptic) { window.jb385Booking.haptic(ms || 20); return; } } catch (e0) { } try { if (navigator && navigator.vibrate) navigator.vibrate(ms || 20); } catch (e1) { } }
  function copyText(t, ok) { try { var u = U(); if (u && u.copyText) { u.copyText(t, ok); return true; } } catch (e0) { } return false; }
  function overlay(id, html) { try { var u = U(); if (u && u.overlay) return u.overlay(id, html); } catch (e0) { } return null; }
  function closeOverlay(id) { try { var u = U(); if (u && u.closeOverlay) u.closeOverlay(id); } catch (e0) { } }
  function cancelRuleOf(o) { var u = U(); if (u && u.cancelRuleOf) return u.cancelRuleOf(o || {}); return { mode: 'none', hours: 0, label: '취소 제한 없음', short: '제한 없음' }; }
  function promoDiscountOf(o) { var u = U(); if (u && u.promoDiscountOf) return u.promoDiscountOf(o || {}); return { on: false, pct: 0, text: '' }; }
  function isPremium() { try { var u = U(); if (u && u.isPremium) return !!u.isPremium(); } catch (e0) { } return false; }

  /* ------------------------------------------------------------------ *
   *  v409 115번 — 예약 2단계(예약 확인 → 규정 확인 창 → 최종 예약하기)
   *   · 7개 국어(ko/en/ja/zh/th/vi/es) UI 문구 · ui_lang_v1 기준
   * ------------------------------------------------------------------ */
  var LANG7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function uiLang394() {
    try { var l = localStorage.getItem('ui_lang_v1'); if (l) { var c = String(l).slice(0, 2).toLowerCase(); if (LANG7.indexOf(c) >= 0) return c; } } catch (e0) { }
    try { var h = document.documentElement.getAttribute('lang'); if (h) { var c2 = String(h).slice(0, 2).toLowerCase(); if (LANG7.indexOf(c2) >= 0) return c2; } } catch (e1) { }
    return 'ko';
  }
  var T394 = {
    sumTitle: { ko: '예약 확인', en: 'Booking check', ja: '予約確認', zh: '预约确认', th: 'ตรวจสอบการจอง', vi: 'Xác nhận đặt chỗ', es: 'Confirmar reserva', ru:'Проверка бронирования' },
    pickOption: { ko: '옵션을 골라 주세요', en: 'Please choose an option', ja: 'オプションを選んでください', zh: '请选择选项', th: 'กรุณาเลือกตัวเลือก', vi: 'Vui lòng chọn một tùy chọn', es: 'Elige una opción', ru:'Пожалуйста, выберите вариант' },
    date: { ko: '날짜', en: 'Date', ja: '日付', zh: '日期', th: 'วันที่', vi: 'Ngày', es: 'Fecha', ru:'Дата' },
    time: { ko: '시간', en: 'Time', ja: '時間', zh: '时间', th: 'เวลา', vi: 'Giờ', es: 'Hora', ru:'Время' },
    pickTime: { ko: '시간을 골라 주세요', en: 'Please choose a time', ja: '時間を選んでください', zh: '请选择时间', th: 'กรุณาเลือกเวลา', vi: 'Vui lòng chọn giờ', es: 'Elige una hora', ru:'Пожалуйста, выберите время' },
    allDayClosed: { ko: '이 날은 휴무예요 · 다른 날짜를 골라 주세요', en: 'Closed on this day · Please choose another date', ja: 'この日は休業日です・別の日を選んでください', zh: '当天休息 · 请选择其他日期', th: 'วันนี้ร้านหยุด · กรุณาเลือกวันอื่น', vi: 'Ngày này nghỉ · Vui lòng chọn ngày khác', es: 'Cerrado este día · Elige otra fecha', ru:'В этот день закрыто · Пожалуйста, выберите другую дату' },
    allDayNote: { ko: '하루 종일 예약 가능 · 시간/인원 제한 없음', en: 'Available all day · No time or party limits', ja: '終日予約可能・時間・人数制限なし', zh: '全天可预约 · 不限时间与人数', th: 'จองได้ทั้งวัน · ไม่จำกัดเวลา/จำนวนคน', vi: 'Đặt cả ngày · Không giới hạn giờ/số người', es: 'Disponible todo el día · Sin límite de hora o personas', ru:'Доступно в течение всего дня · Никаких ограничений по времени и группам' },
    allDayWord: { ko: '하루 종일', en: 'All day', ja: '終日', zh: '全天', th: 'ทั้งวัน', vi: 'Cả ngày', es: 'Todo el día', ru:'Весь день' },
    noSlot: { ko: '이 날은 예약 가능한 시간이 없어요 · 다른 날짜를 골라 주세요', en: 'No available times on this day · Please choose another date', ja: 'この日は予約できる時間がありません・別の日を選んでください', zh: '当天没有可预约的时间 · 请选择其他日期', th: 'วันนี้ไม่มีเวลาที่ว่าง · กรุณาเลือกวันอื่น', vi: 'Ngày này không có giờ trống · Vui lòng chọn ngày khác', es: 'No hay horas disponibles este día · Elige otra fecha', ru:'В этот день нет свободного времени · Пожалуйста, выберите другую дату' },
    slotFull: { ko: '예약 마감(Full)', en: 'Full', ja: '満席(Full)', zh: '已满(Full)', th: 'เต็ม (Full)', vi: 'Hết chỗ (Full)', es: 'Completo (Full)', ru:'Полный' },
    slotClosed: { ko: '마감', en: 'Closed', ja: '受付終了', zh: '已截止', th: 'ปิด', vi: 'Đóng', es: 'Cerrado', ru:'Закрыто' },
    slotSold: { ko: '만석', en: 'Sold out', ja: '満席', zh: '满座', th: 'เต็ม', vi: 'Hết chỗ', es: 'Lleno', ru:'Распроданный' },
    slotLeft: { ko: '잔여 {n}', en: '{n} left', ja: '残り{n}', zh: '剩余{n}', th: 'เหลือ {n}', vi: 'Còn {n}', es: 'Quedan {n}', ru:'{n} осталось' },
    party: { ko: '인원', en: 'Party', ja: '人数', zh: '人数', th: 'จำนวนคน', vi: 'Số người', es: 'Personas', ru:'Вечеринка' },
    partyN: { ko: '{n}명', en: '{n}', ja: '{n}名', zh: '{n}人', th: '{n} คน', vi: '{n} người', es: '{n} pers.', ru:'{n}' },
    partyMinus: { ko: '인원 줄이기', en: 'Fewer people', ja: '人数を減らす', zh: '减少人数', th: 'ลดจำนวนคน', vi: 'Giảm số người', es: 'Menos personas', ru:'Меньше людей' },
    partyPlus: { ko: '인원 늘리기', en: 'More people', ja: '人数を増やす', zh: '增加人数', th: 'เพิ่มจำนวนคน', vi: 'Tăng số người', es: 'Más personas', ru:'Больше людей' },
    memoLabel: { ko: '요청 메모 (선택 · 200자)', en: 'Request note (optional · 200 characters)', ja: 'リクエストメモ（任意・200字）', zh: '备注（选填 · 200 字）', th: 'หมายเหตุ (ไม่บังคับ · 200 ตัวอักษร)', vi: 'Ghi chú (tùy chọn · 200 ký tự)', es: 'Nota (opcional · 200 caracteres)', ru:'Примечание к запросу (необязательно · 200 символов)' },
    memoPh: { ko: '예: 아이 동반 · 조용한 자리', en: 'e.g. with child · quiet seat', ja: '例：子ども連れ・静かな席', zh: '例：带小孩 · 安静座位', th: 'เช่น พาเด็กมา · ที่นั่งเงียบๆ', vi: 'VD: có trẻ em · chỗ yên tĩnh', es: 'Ej.: con niños · asiento tranquilo', ru:'например с ребенком · тихое место' },
    finalPrice: { ko: '최종 금액', en: 'Total', ja: '最終金額', zh: '最终金额', th: 'ยอดรวม', vi: 'Tổng tiền', es: 'Total', ru:'Общий' },
    payNote: { ko: '현장 결제 · 지금 결제 없음', en: 'Pay at the shop · No payment now', ja: '現地払い・今は支払いなし', zh: '到店付款 · 现在不付款', th: 'ชำระที่ร้าน · ยังไม่ต้องชำระ', vi: 'Thanh toán tại quán · Chưa thanh toán', es: 'Pago en el local · Sin pago ahora', ru:'Оплатить в магазине · Платить сейчас нельзя' },
    priceAsk: { ko: '가격 문의', en: 'Ask for price', ja: '料金はお問い合わせ', zh: '价格请咨询', th: 'สอบถามราคา', vi: 'Hỏi giá', es: 'Consultar precio', ru:'Спросить цену' },
    priceQuote: { ko: '상담 후 견적', en: 'Quote after consultation', ja: '相談後に見積もり', zh: '咨询后报价', th: 'ประเมินราคาหลังปรึกษา', vi: 'Báo giá sau khi tư vấn', es: 'Presupuesto tras consultar', ru:'Цена после консультации' },
    back: { ko: '돌아가기', en: 'Back', ja: '戻る', zh: '返回', th: 'ย้อนกลับ', vi: 'Quay lại', es: 'Volver', ru:'Назад' },
    book: { ko: '예약하기', en: 'Book now', ja: '予約する', zh: '预约', th: 'จองเลย', vi: 'Đặt chỗ', es: 'Reservar', ru:'Забронируйте сейчас' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    minN: { ko: '{n}분', en: '{n} min', ja: '{n}分', zh: '{n}分钟', th: '{n} นาที', vi: '{n} phút', es: '{n} min', ru:'{n} мин.' },
    ruleTitle: { ko: '취소 · 노쇼 규정', en: 'Cancellation · no-show policy', ja: 'キャンセル・無断欠席規定', zh: '取消 · 未到店规定', th: 'กฎการยกเลิก · ไม่มา', vi: 'Quy định hủy · vắng mặt', es: 'Normas de cancelación · no-show', ru:'Отмена · правила неявки' },
    ruleAsk: { ko: '예약 전 취소·노쇼 규정을 다시 한 번 확인해 주세요.', en: 'Please check the cancellation and no-show policy again before booking.', ja: '予約前にキャンセル・無断欠席規定をもう一度ご確認ください。', zh: '预约前请再次确认取消·未到店规定。', th: 'กรุณาตรวจสอบกฎการยกเลิกและไม่มาอีกครั้งก่อนจอง', vi: 'Vui lòng xem lại quy định hủy và vắng mặt trước khi đặt chỗ.', es: 'Revisa de nuevo la política de cancelación y no-show antes de reservar.', ru:'Пожалуйста, проверьте правила отмены бронирования и неявки еще раз перед бронированием.' },
    ruleWarn: { ko: '업체 불가피한 사정으로 예약이 취소될 수 있으며, 이 경우 사전 안내됩니다.', en: 'The booking may be cancelled due to unavoidable circumstances at the shop; you will be notified in advance.', ja: '店舗のやむを得ない事情により予約がキャンセルされる場合があり、その際は事前にご案内します。', zh: '因商家不可避免的情况，预约可能被取消，届时会提前通知。', th: 'การจองอาจถูกยกเลิกเพราะเหตุสุดวิสัยของร้าน และจะแจ้งให้ทราบล่วงหน้า', vi: 'Đặt chỗ có thể bị hủy do sự cố bất khả kháng của quán và sẽ được báo trước.', es: 'La reserva puede cancelarse por causas inevitables del local y se avisará con antelación.', ru:'Бронирование может быть отменено из-за непредвиденных обстоятельств в магазине; вы будете уведомлены заранее.' },
    ruleModalTitle: { ko: '예약 전 규정 확인', en: 'Check the policy before booking', ja: '予約前の規定確認', zh: '预约前规定确认', th: 'ตรวจสอบกฎก่อนจอง', vi: 'Kiểm tra quy định trước khi đặt chỗ', es: 'Revisa las normas antes de reservar', ru:'Проверьте правила перед бронированием' },
    ruleLead: { ko: '아래 규정을 끝까지 확인한 뒤 맨 아래 [예약하기] 버튼을 눌러 주세요.', en: 'Please read the policy below to the end, then tap the [Book now] button at the bottom.', ja: '下の規定を最後まで確認してから、一番下の[予約する]ボタンを押してください。', zh: '请读完下面的规定，然后点击最下方的 [预约] 按钮。', th: 'กรุณาอ่านกฎด้านล่างจนจบ แล้วกดปุ่ม [จองเลย] ที่อยู่ด้านล่างสุด', vi: 'Vui lòng đọc hết quy định bên dưới rồi nhấn nút [Đặt chỗ] ở cuối trang.', es: 'Lee las normas de abajo hasta el final y pulsa el botón [Reservar] de abajo.', ru:'Пожалуйста, прочтите приведенную ниже политику до конца, затем нажмите кнопку [Забронировать сейчас] внизу.' },
    sumLineLabel: { ko: '예약 내용', en: 'Booking summary', ja: '予約内容', zh: '预约内容', th: 'รายละเอียดการจอง', vi: 'Nội dung đặt chỗ', es: 'Resumen de la reserva', ru:'Сводка бронирования' },
    secRefund: { ko: '취소 · 환불 안내', en: 'Cancellation & refund notice', ja: 'キャンセル・返金のご案内', zh: '取消 · 退款须知', th: 'แจ้งการยกเลิก · คืนเงิน', vi: 'Thông báo hủy · hoàn tiền', es: 'Aviso de cancelación y reembolso', ru:'Уведомление об отмене и возврате средств' },
    secNoShow: { ko: '노쇼 · 지각 안내', en: 'No-show & lateness', ja: '無断欠席・遅刻のご案内', zh: '未到店 · 迟到须知', th: 'แจ้งเรื่องไม่มา · มาสาย', vi: 'Lưu ý vắng mặt · đến muộn', es: 'Aviso de no-show y retraso', ru:'Неявка и опоздание' },
    secPrecheck: { ko: '예약 전 확인사항', en: 'Before you book', ja: '予約前の確認事項', zh: '预约前确认事项', th: 'ข้อควรตรวจสอบก่อนจอง', vi: 'Những điều cần kiểm tra trước khi đặt', es: 'Antes de reservar', ru:'Прежде чем забронировать' },
    secGuide: { ko: '이용 유의사항', en: 'Good to know', ja: 'ご利用の注意', zh: '使用注意事项', th: 'ข้อควรทราบ', vi: 'Lưu ý khi sử dụng', es: 'Consejos útiles', ru:'Приятно знать' },
    noShowDefault: { ko: '약속 시간보다 15분 이상 늦으면 예약이 취소될 수 있어요.', en: 'Arriving more than 15 minutes late may cancel your booking.', ja: '予約時間より15分以上遅れるとキャンセル扱いになる場合があります。', zh: '迟到超过 15 分钟预约可能被取消。', th: 'มาสายเกิน 15 นาทีอาจถูกยกเลิกการจอง', vi: 'Đến muộn hơn 15 phút có thể bị hủy đặt chỗ.', es: 'Llegar más de 15 minutos tarde puede cancelar tu reserva.', ru:'Опоздание более чем на 15 минут может привести к отмене бронирования.' },
    g1: { ko: '예약은 사장님이 확인한 뒤 확정돼요.', en: 'Your booking is confirmed after the owner approves it.', ja: '予約はオーナーの確認後に確定します。', zh: '预约在商家确认后生效。', th: 'การจองจะยืนยันหลังจากเจ้าของร้านตรวจสอบ', vi: 'Đặt chỗ được xác nhận sau khi chủ quán đồng ý.', es: 'La reserva se confirma cuando el local la aprueba.', ru:'Ваше бронирование будет подтверждено после того, как его одобрит владелец.' },
    g2: { ko: '결제는 가게에서 현장 결제로 하고, 앱에서는 결제하지 않아요.', en: 'Pay at the shop in person; no payment is taken in the app.', ja: '支払いは店舗での現地払いで、アプリでは請求しません。', zh: '请在店内现场付款，应用内不会扣款。', th: 'ชำระเงินที่ร้านเท่านั้น แอปไม่เรียกเก็บเงิน', vi: 'Thanh toán trực tiếp tại quán; ứng dụng không thu tiền.', es: 'Se paga en el local; la app no cobra nada.', ru:'Оплата в магазине лично; в приложении оплата не берется.' },
    g3: { ko: '예약 변경·취소는 1:1 예약 대화방에서 사장님께 요청해 주세요.', en: 'For changes or cancellations, ask the owner in the 1:1 booking chat.', ja: '予約の変更・キャンセルは1:1予約チャットでオーナーにお願いしてください。', zh: '如需更改或取消，请在 1:1 预约聊天中向商家提出。', th: 'เปลี่ยนแปลง/ยกเลิกการจอง โปรดแจ้งเจ้าของร้านในแชตจอง 1:1', vi: 'Muốn đổi hoặc hủy, hãy nhắn chủ quán trong chat đặt chỗ 1:1.', es: 'Para cambiar o cancelar, pídelo al local en el chat de reserva 1:1.', ru:'Об изменениях или аннулировании обращайтесь к владельцу в чате бронирования 1:1.' },
    g4: { ko: '예약한 인원·시간과 다르게 방문하면 입장이 제한될 수 있어요.', en: 'Arriving with a different headcount or time may be refused.', ja: '予約した人数・時間と異なる来店は入店をお断りする場合があります。', zh: '到店人数或时间与预约不符时可能无法入场。', th: 'มาผิดจำนวนหรือเวลา อาจถูกปฏิเสธการเข้าใช้', vi: 'Đến khác số người hoặc giờ đã đặt có thể bị từ chối.', es: 'Si llegas con otro número de personas u hora pueden no admitirte.', ru:'В приезде с другой численностью и временем может быть отказано.' },
    g5: { ko: '지각할 것 같으면 미리 대화방으로 알려 주세요.', en: 'If you think you will be late, let the shop know in the chat in advance.', ja: '遅れそうな場合は事前にチャットでお知らせください。', zh: '如预计迟到，请提前在聊天中告知。', th: 'หากจะมาสาย โปรดแจ้งล่วงหน้าในแชต', vi: 'Nếu có thể đến muộn, hãy báo trước trong chat.', es: 'Si crees que llegarás tarde, avísalo antes en el chat.', ru:'Если вы думаете, что опоздаете, заранее сообщите об этом магазину в чате.' },
    g6: { ko: '노쇼가 반복되면 이후 예약이 제한될 수 있어요.', en: 'Repeated no-shows may limit future bookings.', ja: '無断欠席が続くと今後の予約が制限される場合があります。', zh: '多次未到店可能会限制以后的预约。', th: 'ไม่มาตามนัดซ้ำๆ อาจถูกจำกัดการจองในครั้งถัดไป', vi: 'Vắng mặt nhiều lần có thể bị hạn chế đặt chỗ sau này.', es: 'Los no-show repetidos pueden limitar futuras reservas.', ru:'Повторные неявки могут ограничить будущие бронирования.' },
    g7: { ko: '영업시간·휴무일은 가게 안내를 확인해 주세요.', en: 'Check the shop notice for opening hours and days off.', ja: '営業時間・休業日は店舗の案内をご確認ください。', zh: '营业时间与休息日请查看商家公告。', th: 'โปรดตรวจสอบเวลาเปิด-ปิดและวันหยุดของร้าน', vi: 'Vui lòng xem thông báo của quán về giờ mở cửa và ngày nghỉ.', es: 'Consulta el aviso del local para horarios y días de cierre.', ru:'Часы работы и выходные дни можно узнать в объявлении магазина.' },
    g8: { ko: '현장 상황에 따라 대기 시간이 생길 수 있어요.', en: 'There may be a short wait depending on how busy the shop is.', ja: '店内の状況により待ち時間が発生する場合があります。', zh: '视店内情况可能需要稍作等待。', th: 'อาจมีเวลารอตามสถานการณ์หน้าร้าน', vi: 'Có thể phải chờ tùy tình hình tại quán.', es: 'Puede haber algo de espera según la ocupación del local.', ru:'Ожидание может занять некоторое время в зависимости от загруженности магазина.' },
    g9: { ko: '요청 메모는 참고용이며 꼭 지켜지지 않을 수 있어요.', en: 'Your request note is a preference and may not always be guaranteed.', ja: 'リクエストメモは参考程度で、必ずしもお約束できません。', zh: '备注仅供参考，不一定能全部满足。', th: 'หมายเหตุเป็นเพียงข้อมูลอ้างอิง อาจไม่ได้ตามนั้นทุกข้อ', vi: 'Ghi chú chỉ mang tính tham khảo và có thể không được đáp ứng hoàn toàn.', es: 'La nota es solo una preferencia y puede no garantizarse.', ru:'Примечание к вашему запросу является предпочтительным и не всегда может быть гарантировано.' },
    footHint: { ko: '규정을 끝까지 확인했어요 · 이제 아래 [예약하기]를 눌러 주세요', en: 'You have read the policy · Now tap [Book now] below', ja: '規定を最後まで確認しました・下の[予約する]を押してください', zh: '已读完规定 · 请点击下方 [预约]', th: 'อ่านกฎครบแล้ว · กด [จองเลย] ด้านล่างได้เลย', vi: 'Đã đọc hết quy định · Hãy nhấn [Đặt chỗ] bên dưới', es: 'Ya leíste las normas · Pulsa [Reservar] abajo', ru:'Вы прочитали политику · Теперь нажмите [Забронировать сейчас] ниже.' },
    scrollHint: { ko: '규정을 끝까지 내려야 [예약하기] 버튼이 켜져요', en: 'Scroll to the end of the policy to enable [Book now]', ja: '規定を最後までスクロールすると[予約する]が押せます', zh: '滑到规定末尾后 [预约] 按钮才会变亮', th: 'เลื่อนกฎจนสุดเพื่อให้ปุ่ม [จองเลย] กดได้', vi: 'Cuộn hết quy định để mở nút [Đặt chỗ]', es: 'Desliza hasta el final de las normas para activar [Reservar]', ru:'Прокрутите политику до конца, чтобы включить [Забронировать сейчас]' }
  };
  function tr394(key, vars) {
    var row = T394[key] || {};
    var s = row[uiLang394()] || row.ko || key;
    if (vars) { for (var k in vars) { if (Object.prototype.hasOwnProperty.call(vars, k)) s = s.split('{' + k + '}').join(String(vars[k])); } }
    return s;
  }

  var WD = ['일', '월', '화', '수', '목', '금', '토'];
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function t398(t) { try { if (typeof window.v398TimeText === 'function') return window.v398TimeText(t); } catch (e398t) { } return String(t == null ? '' : t); }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  /* v418 ④(135번): 오늘 이미 지나간 시간 슬롯은 회색 비활성 */
  function slotPast394(dateStr, timeStr) {
    if (String(dateStr) !== todayStr()) return false;
    var m = String(timeStr || '').match(/^(\d{1,2}):(\d{2})/); if (!m) return false;
    var d = new Date(); var nowM = d.getHours() * 60 + d.getMinutes();
    return (Number(m[1]) * 60 + Number(m[2])) <= nowM;
  }
  function parseYmd(s) { var p = String(s || '').split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function dateShort(dateStr) {
    try { var d = parseYmd(dateStr); if (isNaN(d.getTime())) return String(dateStr || ''); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 (' + WD[d.getDay()] + ')'; } catch (e) { return String(dateStr || ''); }
  }
  function dateFull(dateStr) {
    try { var d = parseYmd(dateStr); if (isNaN(d.getTime())) return String(dateStr || ''); var w = WD[d.getDay()]; return d.getFullYear() + '년 ' + (d.getMonth() + 1) + '월 ' + d.getDate() + '일 (' + w + ')'; } catch (e) { return String(dateStr || ''); }
  }
  function msDateTime(ms) {
    try { var d = new Date(Number(ms) || 0); if (!(Number(ms) > 0)) return ''; return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes()); } catch (e) { return ''; }
  }

  /* ------------------------------------------------------------------ *
   *  현지 시간대(tz) 계산 — Intl.formatToParts 로 오프셋을 구해 ES5 에서도 동작
   * ------------------------------------------------------------------ */
  var TZ_FRIEND = {
    'Asia/Bangkok': '방콕 현지시간', 'Asia/Ho_Chi_Minh': '베트남 현지시간', 'Asia/Seoul': '한국 시간', 'Asia/Tokyo': '일본 현지시간',
    'Asia/Makassar': '발리 현지시간', 'Asia/Singapore': '싱가포르 현지시간', 'Asia/Kuala_Lumpur': '쿠알라룸푸르 현지시간',
    'Asia/Manila': '필리핀 현지시간', 'Asia/Taipei': '타이베이 현지시간', 'Asia/Hong_Kong': '홍콩 현지시간', 'Asia/Shanghai': '중국 현지시간'
  };
  function tzLabel(tz) { tz = String(tz || ''); return TZ_FRIEND[tz] || tz || ''; }
  function userTz() {
    try { var t = Intl.DateTimeFormat().resolvedOptions().timeZone; if (t) return String(t); } catch (e0) { }
    try { return String(localStorage.getItem('jb394_user_tz_test') || 'Asia/Seoul'); } catch (e1) { return 'Asia/Seoul'; }
  }
  function tzOffsetMs(tz, ms) {
    try {
      var dtf = new Intl.DateTimeFormat('en-US', { timeZone: tz, hour12: false, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });
      var parts = dtf.formatToParts(new Date(ms)); var o = {};
      for (var i = 0; i < parts.length; i++) o[parts[i].type] = parts[i].value;
      var hh = Number(o.hour); if (hh === 24) hh = 0;
      var asUTC = Date.UTC(Number(o.year), Number(o.month) - 1, Number(o.day), hh, Number(o.minute), Number(o.second));
      return asUTC - ms;
    } catch (e) { return 0; }
  }
  function wallToMs(tz, dateStr, timeStr) {
    var dp = String(dateStr || '').split('-'); if (dp.length < 3) return NaN;
    var tp = String(timeStr || '00:00').split(':');
    var naive = Date.UTC(Number(dp[0]), Number(dp[1]) - 1, Number(dp[2]), Number(tp[0] || 0), Number(tp[1] || 0), 0);
    if (!tz || !isFinite(naive)) return naive;
    var o1 = tzOffsetMs(tz, naive);
    var ms = naive - o1;
    var o2 = tzOffsetMs(tz, ms);
    if (o2 !== o1) ms = naive - o2;
    return ms;
  }
  function msParts(tz, ms) {
    try {
      var dtf = new Intl.DateTimeFormat('en-US', { timeZone: tz, hour12: false, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
      var ps = dtf.formatToParts(new Date(ms)); var o = {};
      for (var i = 0; i < ps.length; i++) o[ps[i].type] = ps[i].value;
      var hh = Number(o.hour); if (hh === 24) hh = 0;
      var y = Number(o.year), m = Number(o.month), d = Number(o.day);
      var wd = new Date(Date.UTC(y, m - 1, d)).getUTCDay();
      return { y: y, m: m, d: d, hh: hh, mm: Number(o.minute), wd: wd };
    } catch (e) { return null; }
  }
  function msText(tz, ms) {
    var p = msParts(tz, ms); if (!p) return '';
    return (p.m) + '월 ' + p.d + '일 (' + WD[p.wd] + ') ' + pad2(p.hh) + ':' + pad2(p.mm);
  }
  function msHM(tz, ms) { var p = msParts(tz, ms); if (!p) return ''; return pad2(p.hh) + ':' + pad2(p.mm); }

  /* ------------------------------------------------------------------ *
   *  가게 정보 캐시(썸네일 · 카테고리 · 취소 규정 · tz · 운영 정보)
   * ------------------------------------------------------------------ */
  function safeImg(u) {
    u = String(u == null ? '' : u).trim();
    if (/[\"'<>]/.test(u)) return '';
    if (/^data:image\//i.test(u) || /^https?:\/\//i.test(u)) return u;
    return '';
  }
  function shopMeta(S, shopId) {
    if (!shopId) return null;
    if (!S._shopCache) S._shopCache = {};
    var key = String(shopId);
    if (S._shopCache[key]) return S._shopCache[key];
    var arr = (S && Array.isArray(S.shops)) ? S.shops : null;
    if (!arr) { try { var j = JB(); var R = j && j.book && j.book.state ? j.book.state() : null; if (R && Array.isArray(R.shops)) arr = R.shops; } catch (e0) { } }
    if (arr) {
      for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId) === key) { S._shopCache[key] = arr[i]; return arr[i]; }
    }
    if (!S._shopFetch) S._shopFetch = {};
    if (!S._shopFetch[key]) {
      S._shopFetch[key] = 1;
      try {
        var j2 = JB(); var api = j2 && j2.api;
        if (api && api.shopGet) {
          api.shopGet(key).then(function (r) {
            if (r && r.ok && r.shop) {
              S._shopCache[key] = r.shop;
              try { if (S === activeState()) paintState(S); } catch (eR) { }
            }
          }, function () { });
        }
      } catch (e1) { }
    }
    return null;
  }
  function coverOf(shop, b) {
    var u = safeImg(b && (b.shopCover || b.shopThumb || b.cover)) || '';
    if (u) return u;
    if (!shop) return '';
    var c = safeImg(shop.cover) || '';
    if (c) return c;
    if (Array.isArray(shop.photos)) { for (var i = 0; i < shop.photos.length; i++) { var p = safeImg(shop.photos[i]); if (p) return p; } }
    return '';
  }
  function catOfShop(shop, b) {
    var c = String((shop && shop.category) || (b && b.category) || '').toLowerCase();
    if (c) return c;
    var nm = (String((b && b.sectionName) || '') + ' ' + String((b && b.itemName) || '') + ' ' + String((b && b.shopName) || '')).toLowerCase();
    if (/마사지|스파|spa|massage|네일|nail/.test(nm)) return 'massage';
    if (/호텔|숙박|hotel|리조트/.test(nm)) return 'hotel';
    if (/맛집|식당|카페|food|cafe|noodle/.test(nm)) return 'food';
    if (/투어|체험|티켓|tour|ticket/.test(nm)) return 'tour';
    if (/타투|tattoo|뷰티|beauty/.test(nm)) return 'beauty';
    return 'etc';
  }
  var CAT_SVG = {
    massage: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 15c2.5-4 5.5-6 8-6s5.5 2 8 6"/><path d="M12 9V4"/><path d="M8.5 5.5C10 7 12 7 15.5 5.5"/></svg>',
    hotel: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18V7"/><path d="M3 14h18v4"/><path d="M7 14v-3h5a4 4 0 0 1 4 3"/><circle cx="7.5" cy="9.5" r="1.6"/></svg>',
    food: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3v8"/><path d="M5 3v4a2 2 0 0 0 4 0V3"/><path d="M7 11v10"/><path d="M17 3c-1.8 1.6-2.5 4-2.5 6.5 0 1.6.8 2.5 2 2.5V21"/></svg>',
    tour: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8.5A1.5 1.5 0 0 1 5.5 7h13A1.5 1.5 0 0 1 20 8.5v1.6a2 2 0 0 0 0 3.8v1.6a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 15.5v-1.6a2 2 0 0 0 0-3.8z"/><path d="M9 10.5h6M9 13.5h4"/></svg>',
    beauty: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.7 4.3L18 9l-4.3 1.7L12 15l-1.7-4.3L6 9l4.3-1.7z"/><path d="M18 15l.8 2 .8-2 2-.8-2-.8-.8-2-.8 2-2 .8z"/></svg>',
    etc: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12.5l-7.5 7.5a1.5 1.5 0 0 1-2.1 0L4 13.6V5a1 1 0 0 1 1-1h8.6l6.4 6.4a1.5 1.5 0 0 1 0 2.1z"/><circle cx="8.5" cy="8.5" r="1.4"/></svg>'
  };
  function catSvg(c) { return CAT_SVG[c] || CAT_SVG.etc; }

  /* ------------------------------------------------------------------ *
   *  75번 예약내역 — 4탭 · 취소 필터 · 카드형
   * ------------------------------------------------------------------ */
  /* v423 ③: expired 배지 7개 국어 (ko 자동 취소 · en Auto-canceled …) — v423 모듈이 없으면 한국어 기본값 */
  function expLabel423(kind) {
    try { if (window.jb423L10n && typeof window.jb423L10n.term === 'function') return window.jb423L10n.term(kind); } catch (e0) { }
    if (kind === 'expiredBig') return '자동 취소된 예약';
    return '자동 취소';
  }
  function statusInfo(st) {
    st = String(st || '');
    if (st === 'approved') return { lab: '예약 확정', cls: 'confirmed', big: '예약 확정' };
    if (st === 'requested') return { lab: '확정 대기', cls: 'pending', big: '확정 대기' };
    if (st === 'counter_proposed') return { lab: '시간 제안됨', cls: 'pending', big: '다른 시간 제안' };
    if (st === 'cancel_requested') return { lab: '취소 요청 중', cls: 'pending', big: '취소 요청 중' };
    if (st === 'completed') return { lab: '이용 완료', cls: 'done', big: '이용 완료' };
    if (st === 'cancelled') return { lab: '취소됨', cls: 'muted', big: '취소된 예약' };
    if (st === 'rejected') return { lab: '거절됨', cls: 'muted', big: '거절된 예약' };
    if (st === 'expired') return { lab: expLabel423('expired'), cls: 'muted', big: expLabel423('expiredBig') };
    return { lab: st || '예약', cls: 'muted', big: st || '예약' };
  }
  function isMutedStatus(st) { return ['cancelled', 'rejected', 'expired', 'no_show'].indexOf(String(st || '')) >= 0; }
  function mutedNotice(st) {
    st = String(st || '');
    if (st === 'rejected') return '사장님이 이 예약을 거절했어요. 다른 날짜나 시간으로 다시 예약해 보세요.';
    if (st === 'cancelled') return '취소한 예약이에요. 같은 가게에 다시 예약할 수 있어요.';
    if (st === 'expired') return '본 예약은 정해진 기간 내에 결제가 완료되지 않았습니다.';
    if (st === 'no_show') return '노쇼로 처리된 예약이에요. 가게에 다시 문의해 주세요.';
    return '';
  }
  function inTab(b, tab) {
    var st = String(b && b.status || '');
    if (tab === 'upcoming') return ['requested', 'counter_proposed', 'approved', 'cancel_requested'].indexOf(st) >= 0;
    if (tab === 'review') return st === 'completed';
    if (tab === 'cancelled') return ['cancelled', 'rejected', 'expired', 'no_show'].indexOf(st) >= 0;
    return true;
  }
  function inCancelFilter(b, f) {
    if (!f || f === 'all') return true;
    var st = String(b && b.status || '');
    if (f === 'rejected') return st === 'rejected';
    if (f === 'cancelled') return st === 'cancelled';
    if (f === 'expired') return st === 'expired' || st === 'no_show';
    return true;
  }
  function visibleMine(S) {
    var hidden = {}; try { var u = U(); if (u && u.hiddenBookingMap) hidden = u.hiddenBookingMap() || {}; } catch (e0) { }
    var out = []; var arr = S.mine || [];
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i]; if (!b) continue; if (hidden[String(b.bookingId)]) continue;
      out.push(b);
    }
    return out;
  }
  function blockedBoxHtml(S, small) {
    var cb = S.v394CancelBlocked; if (!cb || !cb.message) return '';
    var h = '<div class="v394BlockedNotice" id="v394BlockedNotice" data-reason="' + esc(cb.reason || '') + '" data-notified="' + (cb.notified ? '1' : '0') + '" data-can-request="' + (cb.canRequest ? '1' : '0') + '">';
    h += '<b>' + (cb.canRequest ? '사장님 확인이 필요해요' : '취소할 수 없어요') + '</b>';
    h += '<span>' + esc(cb.message) + '</span>';
    h += '<div class="v394BlockedActs">';
    if (cb.canRequest) h += '<button type="button" class="v381BtnSm v394CancelReqBtn" id="v394CancelReqBtn" data-v394="cancelRequest" data-id="' + esc(cb.id || '') + '">사장님께 취소 요청 보내기</button>';
    if (cb.roomId) h += '<button type="button" class="v381BtnSm" data-v381-bk="openRoom" data-room="' + esc(cb.roomId) + '">대화방에서 확인</button>';
    h += '<button type="button" class="v381BtnSm v394BlockedClose" data-v394="dismissBlocked">닫기</button></div></div>';
    return h;
  }
  function tabMotif(tab) {
    if (tab === 'upcoming') return { t: '예정된 예약이 없어요', s: '가게를 둘러보고 예약하면 여기에 모여요' };
    if (tab === 'review') return { t: '작성할 이용후기가 없어요', s: '이용을 마친 예약이 생기면 여기에서 후기를 남길 수 있어요' };
    if (tab === 'cancelled') return { t: '취소된 예약이 없어요', s: '취소·거절·만료된 예약이 이곳에 모여요' };
    return { t: '아직 예약 내역이 없어요', s: '가게를 둘러보고 예약하면 여기에 차곡차곡 모여요' };
  }

  function mineHtml(S) {
    var tab = String(S.v394MineTab || 'all');
    var cf = String(S.v394CancelFilter || 'all');
    var h = '<div class="v394Mine" id="v394Mine">';
    h += '<div class="v394MineHead"><button type="button" class="v394IconBtn" data-v381-bk="backShops" aria-label="뒤로">‹</button><b>예약내역</b><button type="button" class="v394IconBtn" data-v381-bk="refreshMine" aria-label="새로고침">↻</button></div>';
    var tabs = [['all', '전체'], ['upcoming', '이용 예정'], ['review', '이용후기 작성'], ['cancelled', '취소 완료']];
    h += '<div class="v394MineTabs" id="v394MineTabs" role="tablist">';
    for (var t = 0; t < tabs.length; t++) h += '<button type="button" class="v394MineTab' + (tab === tabs[t][0] ? ' on' : '') + '" data-v394="tab" data-tab="' + tabs[t][0] + '" role="tab" aria-selected="' + (tab === tabs[t][0] ? 'true' : 'false') + '">' + tabs[t][1] + '</button>';
    h += '</div>';
    if (S.v394CancelBlocked) h += blockedBoxHtml(S);
    if (S.mine === null) return h + '<div class="v394MineLoading" id="v394MineLoading">예약 내역을 불러오는 중…</div></div>';
    var all = visibleMine(S);
    var list = [];
    for (var i = 0; i < all.length; i++) { if (inTab(all[i], tab) && (tab !== 'cancelled' || inCancelFilter(all[i], cf))) list.push(all[i]); }
    if (tab === 'cancelled') {
      var cfs = [['all', '전체'], ['rejected', '거절됨'], ['cancelled', '취소됨'], ['expired', '만료']];
      h += '<div class="v394ChipRow" id="v394CancelChips" role="tablist">';
      for (var c = 0; c < cfs.length; c++) h += '<button type="button" class="v394Chip' + (cf === cfs[c][0] ? ' on' : '') + '" data-v394="cfilter" data-f="' + cfs[c][0] + '" role="tab" aria-selected="' + (cf === cfs[c][0] ? 'true' : 'false') + '">' + cfs[c][1] + '</button>';
      h += '</div>';
    }
    if (!list.length) {
      var mo = tabMotif(tab);
      h += '<div class="v394Empty" id="v394MineEmpty"><span class="v394EmptyIco">' + CAT_SVG.tour + '</span><b>' + esc(mo.t) + '</b><span>' + esc(mo.s) + '</span>';
      if (tab === 'all' || tab === 'upcoming') h += '<button type="button" class="v381BtnSm v394EmptyBtn" data-v381-bk="backShops">가게 둘러보기</button>';
      h += '</div></div>';
      return h;
    }
    h += '<div class="v394BkList" id="v394BkList">';
    for (var j = 0; j < list.length; j++) h += cardHtml(S, list[j]);
    h += '</div></div>';
    return h;
  }

  function cardHtml(S, b) {
    var st = String(b.status || '');
    var si = statusInfo(st);
    var meta = shopMeta(S, b.shopId);
    var shopName = String(b.shopName || (meta && meta.name) || '가게');
    var cat = catOfShop(meta, b);
    var thumb = coverOf(meta, b);
    var muted = isMutedStatus(st);
    var opt = [b.sectionName || '', b.itemName || ''].filter(function (x) { return !!x; }).join(' · ');
    var dur = Number(b.durationMin) > 0 ? (' · ' + Number(b.durationMin) + '분') : '';
    var dateTxt = dateShort(b.date) + ' ' + t398(b.time || '') + (b.endTime && b.endTime !== b.time ? ' ~ ' + t398(b.endTime) : '');
    /* v397 85번: 서버 스냅샷 discountApplied === true 일 때만 originalPrice 취소선 + totalPrice 강조 */
    var discApplied = false, discPriceIn = esc(money(b.totalPrice, b.currency));
    try { var DU = window.jb381 && jb381.util; if (DU && DU.discAppliedOf) { discApplied = DU.discAppliedOf(b); discPriceIn = DU.discPriceHtml(b); } } catch (eDU) { }
    var priceTxt = b.quoteOnly ? '상담 후 견적' : discPriceIn;
    var h = '<div class="v394BkCard' + (muted ? ' muted' : '') + (discApplied ? ' v397DiscCard' : '') + ' st-' + esc(st) + '" data-bk="' + esc(b.bookingId) + '" data-status="' + esc(st) + '" data-disc-applied="' + (discApplied ? '1' : '0') + '">';
    h += '<button type="button" class="v394BkMain" data-v394="openDetail" data-id="' + esc(b.bookingId) + '">';
    h += '<span class="v394BkLeft">';
    h += '<span class="v394BkTop"><span class="v394CatIco" data-cat="' + esc(cat) + '" aria-hidden="true">' + catSvg(cat) + '</span><b class="v394ShopName">' + esc(shopName) + '</b><span class="v394St ' + si.cls + '">' + esc(si.lab) + '</span></span>';
    if (opt) h += '<span class="v394BkLine">' + esc(opt) + esc(dur) + '</span>';
    h += '<span class="v394BkLine">' + esc(dateTxt) + ' · ' + esc(String(b.partySize || 1)) + '명</span>';
    h += '<span class="v394BkPrice' + (discApplied ? ' v397DiscPrice' : '') + '">' + priceTxt + (b.quoteOnly ? '' : '<em>현장 결제</em>') + '</span>';
    if (b.proposedTime && st === 'counter_proposed') h += '<span class="v394BkLine sub">제안 시간 · ' + esc(b.proposedDate || '') + ' ' + esc(b.proposedTime) + '</span>';
    h += '</span>';
    h += '<span class="v394BkThumb">' + (thumb ? '<img src="' + esc(thumb) + '" alt="" loading="lazy">' : '<em>' + esc(String(shopName || '가').charAt(0)) + '</em>') + '</span>';
    h += '</button>';
    if (muted) {
      var mn = mutedNotice(st);
      if (mn) h += '<div class="v394MutedBox" data-muted="' + esc(st) + '"><span>' + esc(mn) + '</span><div class="v394CardActs">' +
        '<button type="button" class="v394ReBtn" data-v381-bk="pickShop" data-shop="' + esc(b.shopId || '') + '">다시 예약하기</button>' +
        '<button type="button" class="v394DelBtn" data-v381-bk="uDelAsk" data-id="' + esc(b.bookingId) + '">삭제</button></div></div>';
      if (S.delAsk === b.bookingId) h += delAskHtml(b);
    }
    h += '</div>';
    return h;
  }
  function delAskHtml(b) {
    return '<div class="v394DelAsk" id="v394DelAsk"><span>이 예약을 목록에서 삭제할까요?</span><div class="v394CardActs">' +
      '<button type="button" class="v381BtnSm rej" data-v381-bk="uDelYes" data-id="' + esc(b.bookingId) + '">삭제</button>' +
      '<button type="button" class="v381BtnSm" data-v381-bk="uDelNo">취소</button></div></div>';
  }

  /* ------------------------------------------------------------------ *
   *  75번 예약 상세
   * ------------------------------------------------------------------ */
  function bookingNoOf(b) { return String((b && (b.bookingNo || b.bookingId)) || ''); }
  function tzOfBooking(b, meta) {
    var tz = String((meta && meta.tz) || (b && b.tz) || '');
    if (!tz) {
      var u = U();
      var region = String((b && b.shopRegion) || (meta && (meta.region || meta.city)) || '');
      if (u && u.tzForCity) tz = u.tzForCity(region) || '';
    }
    return tz || '';
  }
  function deadlineHtml(b, meta, tz) {
    var ruleObj = (b && (b.cancelCutoffHours != null || b.cancelNoRefund != null)) ? b : (meta || {});
    var cr = cancelRuleOf(ruleObj);
    if (cr.mode !== 'before') return { rule: cr, line: '' };
    if (!tz) return { rule: cr, line: '' };
    var ms = wallToMs(tz, b.date, b.time);
    if (!isFinite(ms)) return { rule: cr, line: '' };
    var dl = ms - (cr.hours * 3600000);
    var ut = userTz();
    var txt = msText(tz, dl) + ' (현지)';
    if (String(ut) !== String(tz)) txt += ' · 내 시간 ' + msText(ut, dl);
    return { rule: cr, line: txt, deadlineMs: dl, passed: Date.now() > dl };
  }
  function dateTimeBoxHtml(b, meta, tz) {
    var allDayT = String(b.time || '') === 'ALL_DAY';
    var startTxt = dateShort(b.date) + ' ' + t398(b.time || '') + (!allDayT && b.endTime && b.endTime !== b.time ? ' ~ ' + t398(b.endTime) : '');
    var h = '<div class="v394GLine"><span>날짜 · 시간</span><b>' + esc(startTxt) + '</b></div>';
    if (tz && !allDayT) {
      h += '<div class="v394GSub v394GSubTz"><em>' + esc(tzLabel(tz)) + '</em></div>';
      var ms = wallToMs(tz, b.date, b.time);
      var ut = userTz();
      if (isFinite(ms) && String(ut) !== String(tz)) {
        var uTxt = dateShort(b.date) + ' ' + msHM(ut, ms) + (b.endTime && b.endTime !== b.time ? ' ~ ' + msHM(ut, wallToMs(tz, b.date, b.endTime)) : '');
        h += '<div class="v394GSub" id="v394UserTime">내 시간 ' + esc(uTxt) + '</div>';
      }
    }
    h += '<div class="v394GLine"><span>인원</span><b>' + esc(String(b.partySize || 1)) + '명</b></div>';
    return h;
  }
  function discountLineHtml(b, meta) {
    var pd = promoDiscountOf(meta || b || {});
    if (!pd.on || !(pd.pct > 0) || b.quoteOnly) return '';
    var unit = Number(b.unitPrice) || 0, total = Number(b.totalPrice) || (unit * (Number(b.partySize) || 1));
    if (!(total > 0)) return '';
    var final = Math.round(total * (100 - pd.pct) / 100);
    return '<div class="v394GLine v394DiscLine" id="v394DiscLine"><span>할인가</span><b><s class="v394Orig">' + esc(money(total, b.currency)) + '</s> ' + esc(money(final, b.currency)) + ' <em class="v394PctChip">PREMIUM -' + pd.pct + '%</em></b></div>';
  }
  function accItemHtml(key, title, lines, open) {
    var ls = [];
    for (var i = 0; i < (lines || []).length; i++) if (lines[i]) ls.push(lines[i]);
    if (!ls.length) return '';
    var h = '<div class="v394AccItem' + (open ? ' open' : '') + '" data-acc="' + esc(key) + '">';
    h += '<button type="button" class="v394AccHead" data-v394="acc" data-acc="' + esc(key) + '" aria-expanded="' + (open ? 'true' : 'false') + '"><span>' + esc(title) + '</span><i aria-hidden="true">›</i></button>';
    h += '<div class="v394AccBody"' + (open ? '' : ' hidden') + '>';
    for (var l = 0; l < ls.length; l++) h += '<div class="v394AccLine">' + esc(ls[l]) + '</div>';
    h += '</div></div>';
    return h;
  }
  /* v423 133: 예약 변경 버튼·변경 요청 문구 7개 국어 */
  var MODIFY_LAB = { ko: '예약 변경', en: 'Change booking', ja: '予約変更', zh: '修改预约', th: 'เปลี่ยนการจอง', vi: 'Thay đổi lịch hẹn', es: 'Cambiar reserva', ru:'Изменить бронирование' };
  var MODIFY_NO_ROOM = { ko: '예약 대화방이 없어 변경 요청을 보낼 수 없어요', en: 'No booking chat is available to send the change request', ja: '予約チャットがないため変更リクエストを送れません', zh: '没有预约对话，无法发送修改请求', th: 'ไม่มีแชทการจองจึงส่งคำขอเปลี่ยนแปลงไม่ได้', vi: 'Không có trò chuyện đặt chỗ để gửi yêu cầu thay đổi', es: 'No hay chat de reserva para enviar el cambio', ru:'Чат бронирования недоступен для отправки запроса на изменение.' };
  function lang423v394() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    if (l === 'zh') l = 'zh';
    return MODIFY_LAB[l] ? l : 'ko';
  }
  function modifyLabel423() { return MODIFY_LAB[lang423v394()] || MODIFY_LAB.ko; }
  function modifyDraft423(b) {
    var l = lang423v394();
    var when = String((b && b.date) || '') + ' ' + t398((b && b.time) || '');
    var party = String((b && b.partySize) || 1);
    var item = String((b && (b.itemName || b.sectionName)) || '');
    var tail = item ? (' (' + item + ')') : '';
    if (l === 'en') return 'I would like to change my booking · currently ' + when + ' · ' + party + ' guests' + tail + '. Could we change the date or time?';
    if (l === 'ja') return '予約の変更をお願いします · 現在 ' + when + ' · ' + party + '名' + tail + '。日時を変更できますか？';
    if (l === 'zh') return '我想修改预约 · 目前 ' + when + ' · ' + party + '人' + tail + '。可以改日期或时间吗？';
    if (l === 'th') return 'ขอเปลี่ยนการจอง · ตอนนี้ ' + when + ' · ' + party + ' คน' + tail + ' ขอเปลี่ยนวันหรือเวลาได้ไหม';
    if (l === 'vi') return 'Tôi muốn thay đổi lịch hẹn · hiện tại ' + when + ' · ' + party + ' người' + tail + '. Có thể đổi ngày hoặc giờ không?';
    if (l === 'es') return 'Quiero cambiar mi reserva · actualmente ' + when + ' · ' + party + ' personas' + tail + '. ¿Podemos cambiar la fecha o la hora?';
    return '예약 변경을 요청하고 싶어요 · 현재 ' + when + ' · ' + party + '명' + tail + '. 날짜나 시간을 바꿀 수 있을까요?';
  }
  function startModify423(b) {
    if (!b) return false;
    var rid = String(b.roomId || '');
    if (!rid) { try { toast(MODIFY_NO_ROOM[lang423v394()] || MODIFY_NO_ROOM.ko); } catch (e0) { } return false; }
    var draft = modifyDraft423(b);
    var opened = false;
    try { var j = JB(); if (j && j.room && typeof j.room.open === 'function') { j.room.open(rid); opened = true; } } catch (e1) { }
    if (!opened) return false;
    var tries = 0;
    (function fill() {
      try {
        var inp = el('v381RoomText');
        if (inp && inp.value !== draft) {
          inp.value = draft;
          try { inp.dispatchEvent(new Event('input', { bubbles: true })); } catch (e2) { }
          try { inp.focus(); } catch (e3) { }
          return;
        }
      } catch (e4) { }
      tries++; if (tries < 16) setTimeout(fill, 120);
    })();
    return true;
  }

  function detailHtml(S) {
    var b = S.detailBk || {};
    var st = String(b.status || '');
    var si = statusInfo(st);
    var meta = shopMeta(S, b.shopId);
    var shopName = String(b.shopName || (meta && meta.name) || '가게');
    var tz = tzOfBooking(b, meta);
    var thumb = coverOf(meta, b);
    var bookingNo = bookingNoOf(b);
    var crD = deadlineHtml(b, meta, tz);
    var cr = crD.rule;
    var pd = promoDiscountOf(meta || b || {});
    var openAcc = S.v394Acc || {};
    var h = '<div class="v394Detail" id="v394Detail">';
    /* ① 상단 바: < 뒤로가기 · 예약번호 [복사] · 우측 1:1 문의 */
    h += '<div class="v394DTop">';
    h += '<button type="button" class="v394IconBtn" id="v394BackMine" data-v394="backMine" aria-label="예약내역으로">‹</button>';
    h += '<div class="v394DNo"><span>예약번호</span><b id="v394NoText">' + esc(bookingNo) + '</b><button type="button" class="v394CopyBtn" data-v394="copyNo">복사</button></div>';
    if (b.roomId) h += '<button type="button" class="v394IconBtn v394ChatBtn" id="v394ChatBtn" data-v381-bk="openRoom" data-room="' + esc(b.roomId) + '" aria-label="1:1 문의" title="1:1 문의"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.5A1.5 1.5 0 0 1 5.5 4h13A1.5 1.5 0 0 1 20 5.5v9a1.5 1.5 0 0 1-1.5 1.5H10l-4 3.5V16H5.5A1.5 1.5 0 0 1 4 14.5z"/></svg></button>';
    else h += '<span class="v394TopSpacer"></span>';
    h += '</div>';

    /* ② 상태 카드 */
    h += '<div class="v394StatusCard ' + si.cls + '" id="v394StatusCard" data-status="' + esc(st) + '">';
    h += '<div class="v394StRow"><b class="v394StBig">' + esc(si.big) + '</b><span class="v394StSub">예약 일자 · ' + esc(msDateTime(b.createdAt) || dateFull(b.date)) + '</span></div>';
    /* v397 85번: 서버가 계산한 discountApplied === true 일 때만 원래 금액(originalPrice × 인원) 취소선 + 할인된 총액 강조 */
    var dU397 = null; try { var DUd = window.jb381 && jb381.util; if (DUd && DUd.discSnap) dU397 = DUd.discSnap(b); } catch (eDUd) { }
    var dShow397 = !!(dU397 && dU397.show);
    var amtB397 = b.quoteOnly ? '상담 후 견적' : (dShow397
      ? '<span class="v397DiscWrap" data-disc-applied="1"><s class="v397Orig">' + esc(money(dU397.origTotal, b.currency)) + '</s> <b class="v397SaleAmt">' + esc(money(dU397.totalPrice, b.currency)) + '</b>' + (dU397.discountPct > 0 ? ' <em class="v397DiscBadge">' + dU397.discountPct + '% 할인</em>' : '') + '</span>'
      : esc(money(b.totalPrice, b.currency)));
    h += '<div class="v394Amount' + (dShow397 ? ' v397DiscAmount' : '') + '" id="v397DetailAmount" data-disc-applied="' + (dShow397 ? '1' : '0') + '"><small>총 금액</small><b>' + amtB397 + '</b><em>' + (b.quoteOnly ? '현장에서 안내' : '현장 결제 · 지금 결제 없음') + '</em></div>';
    if (pd.on && pd.pct > 0 && !b.quoteOnly) {
      var t0 = Number(b.totalPrice) || 0;
      if (t0 > 0) h += '<div class="v394Amount v394AmountDisc"><small>PREMIUM -' + pd.pct + '%</small><b class="v394Final">' + esc(money(Math.round(t0 * (100 - pd.pct) / 100), b.currency)) + '</b><em><s class="v394Orig">' + esc(money(t0, b.currency)) + '</s></em></div>';
    }
    /* v423 133: 진행 중(요청됨·예약 확정 등)은 [예약 변경], 종료(완료·취소·거절·만료)는 [다시 예약하기] */
    var ended423 = ['completed', 'cancelled', 'canceled', 'rejected', 'expired', 'no_show'].indexOf(st) >= 0;
    h += '<div class="v394StBtns">';
    if (ended423) {
      h += '<button type="button" class="v394ReBtn" id="v394ReBookBtn" data-v381-bk="pickShop" data-shop="' + esc(b.shopId || '') + '">다시 예약하기</button>';
    } else {
      h += '<button type="button" class="v394ReBtn v394ModifyBtn" id="v394ModifyBtn" data-v394="modify" data-id="' + esc(b.bookingId) + '">' + esc(modifyLabel423()) + '</button>';
    }
    h += '<button type="button" id="v394ReceiptBtn" data-v394="receipt" aria-expanded="' + (S.v394Receipt ? 'true' : 'false') + '">영수증/내역</button>';
    h += '</div>';
    /* v394 A5: 취소 버튼 — 마감·취소 불가 상태에서도 먹통이 아니라 시각적 잠금 배지와 함께 탭 가능(서버 409 cancel_blocked 안내) */
    if (['requested', 'counter_proposed', 'approved'].indexOf(st) >= 0) {
      var locked = (cr.mode === 'never') || (crD.passed === true);
      var lockLab = (cr.mode === 'never') ? '취소 불가' : (crD.passed ? '취소 마감' : '');
      h += '<button type="button" class="v394CancelBtn' + (locked ? ' locked' : '') + '" id="v394CancelBtn" data-v394="cancel" data-id="' + esc(b.bookingId) + '" data-locked="' + (locked ? '1' : '0') + '">예약 취소' + (locked ? '<em class="v394LockBadge">' + esc(lockLab) + '</em>' : '') + '</button>';
    }
    h += '<div class="v394Receipt" id="v394Receipt"' + (S.v394Receipt ? '' : ' hidden') + '>';
    if (b.quoteOnly) h += '<div class="v394RecLine"><span>금액</span><b>상담 후 견적 · 현장 결제</b></div>';
    else {
      var unitH397 = esc(money(b.unitPrice, b.currency)); try { var DUu = window.jb381 && jb381.util; if (dShow397 && DUu && DUu.discUnitHtml) unitH397 = DUu.discUnitHtml(b); } catch (eDUu) { }
      if (Number(b.unitPrice) > 0 && Number(b.partySize) > 1) h += '<div class="v394RecLine v397RecUnit"><span>옵션 금액</span><b>' + unitH397 + ' × ' + esc(String(b.partySize || 1)) + '명</b></div>';
      if (dShow397 && dU397.origTotal > dU397.totalPrice) h += '<div class="v394RecLine v397RecOrig"><span>원래 금액</span><b><s class="v397Orig">' + esc(money(dU397.origTotal, b.currency)) + '</s></b></div>';
      h += '<div class="v394RecLine v397RecTotal"><span>총 금액</span><b>' + (dShow397 ? '<span class="v397DiscWrap" data-disc-applied="1"><b class="v397SaleAmt">' + esc(money(dU397.totalPrice, b.currency)) + '</b></span>' : esc(money(b.totalPrice, b.currency))) + '</b></div>';
      if (dShow397) h += '<div class="v394RecLine v397RecDisc"><span>할인</span><b>' + (dU397.discountPct > 0 ? ('-' + dU397.discountPct + '% · ') : '') + '품목 할인가 적용</b></div>';
      h += discountLineHtml(b, meta);
      h += '<div class="v394RecLine"><span>결제</span><b>현장 결제 · 지금 결제 없음</b></div>';
    }
    h += '<div class="v394RecNote">카드 결제·온라인 결제가 아니라 매장에서 직접 결제해요 · 결제 내역은 매장에 문의해 주세요</div>';
    h += '</div></div>';

    if (S.v394CancelBlocked && (!S.v394CancelBlocked.id || String(S.v394CancelBlocked.id) === String(b.bookingId))) h += blockedBoxHtml(S);
    if (st === 'cancel_requested') h += '<div class="v394BlockedNotice" id="v394CancelPending"><b>취소 요청 중이에요</b><span>사장님이 확인하면 취소가 확정돼요 · 거절되면 예약이 그대로 유지돼요</span></div>';

    /* ③ 상품 요약 카드 */
    h += '<div class="v394ProdCard" id="v394ProdCard">';
    h += '<div class="v394ProdTop"><b>' + esc(shopName) + '</b><span class="v394ProdThumb">' + (thumb ? '<img src="' + esc(thumb) + '" alt="" loading="lazy">' : '<em>' + esc(String(shopName || '가').charAt(0)) + '</em>') + '</span></div>';
    var optTxt = [b.sectionName || '', b.itemName || ''].filter(function (x) { return !!x; }).join(' · ') + (Number(b.durationMin) > 0 ? ' · ' + Number(b.durationMin) + '분' : '');
    if (optTxt) h += '<div class="v394ProdOpt" id="v394ProdOpt">' + esc(optTxt) + '</div>';
    h += '<div class="v394GrayBox" id="v394DateTimeBox">' + dateTimeBoxHtml(b, meta, tz) + '</div>';
    h += '</div>';

    /* ④ 접힘 행 — 내용이 있는 항목만 */
    h += '<div class="v394Accs" id="v394Accs">';
    var cancelLines = [];
    cancelLines.push('취소 규정 · ' + cr.label);
    if (crD.line) cancelLines.push('취소 가능 마감 · ' + crD.line + (crD.passed ? ' (마감 지남)' : ''));
    if (b.cancelPolicy || (meta && meta.cancelPolicy)) cancelLines.push('안내 · ' + (b.cancelPolicy || meta.cancelPolicy));
    if (b.noShowNotice || (meta && meta.noShowNotice)) cancelLines.push('노쇼 · ' + (b.noShowNotice || meta.noShowNotice));
    h += accItemHtml('cancel', '취소 및 환불 규정', cancelLines, !!openAcc.cancel);
    var incl = [];
    if (b.itemName) incl.push(b.itemName + ' 1인 이용');
    if (b.durationMin) incl.push('이용 시간 ' + Number(b.durationMin) + '분');
    incl.push('1:1 예약 대화방 · 확정 카드');
    incl.push('현장 결제 · 앱 수수료 없음');
    h += accItemHtml('include', '포함사항', incl, !!openAcc.include);
    var how = ['예약 확정 카드와 1:1 대화방에서 가게 안내를 확인해요', '방문할 때 [길찾기] · [택시 부르기]로 가게를 찾아가요', '결제는 매장에서 현장 결제로 해요'];
    h += accItemHtml('how', '사용방법', how, !!openAcc.how);
    var pre = [];
    pre.push('취소 규정 · ' + cr.label);
    if (b.noShowNotice || (meta && meta.noShowNotice)) pre.push('노쇼 · ' + (b.noShowNotice || meta.noShowNotice));
    if ((meta && meta.hours) || b.shopHours) pre.push('영업시간 · ' + ((meta && meta.hours) || b.shopHours));
    if (meta && Number(meta.avgReplyMinutes) > 0) pre.push('평균 답장 · 보통 ' + Number(meta.avgReplyMinutes) + '분 내');
    h += accItemHtml('pre', '예약 전 확인사항', pre, !!openAcc.pre);
    var extra = [];
    if (b.memo) extra.push('요청 메모 · ' + b.memo);
    var addr = (meta && (meta.address || meta.localAddress || meta.landmark)) || b.shopAddress || b.localAddress || '';
    if (addr) extra.push('주소 · ' + addr);
    if (meta && meta.landmark) extra.push('랜드마크 · ' + meta.landmark);
    if (meta && meta.hours) extra.push('영업시간 · ' + meta.hours);
    h += accItemHtml('extra', '추가 정보', extra, !!openAcc.extra);
    h += '</div>';

    /* ⑤ 하단 기본 예약 정보 */
    h += '<div class="v394DInfo" id="v394DInfo">';
    h += '<div class="v394DInfoRow"><span>예약번호</span><b>' + esc(bookingNo) + '</b><button type="button" class="v394CopyBtn" data-v394="copyNo">복사</button></div>';
    h += '<div class="v394DInfoRow"><span>예약 일자</span><b>' + esc(msDateTime(b.createdAt) || dateFull(b.date)) + '</b></div>';
    h += '</div>';

    h += '</div>';
    return h;
  }

  /* ------------------------------------------------------------------ *
   *  예약 전 규정 재확인 모달 · 상세 [바로 예약] 단일 요약 → 규정 확인 → 제출
   * ------------------------------------------------------------------ */
  function ruleBoxHtml(obj) {
    var cr = cancelRuleOf(obj || {});
    var txt = cr.label;
    var h = '<div class="v394RuleBox" id="v394RuleBox" data-mode="' + esc(cr.mode) + '" data-hours="' + esc(String(cr.hours || 0)) + '">';
    h += '<b>' + esc(tr394('ruleTitle')) + '</b>';
    h += '<div class="v394RuleMain">' + esc(txt) + '</div>';
    var ns = obj && (obj.noShowNotice || '');
    if (ns) h += '<div class="v394RuleSub">' + esc(ns) + '</div>';
    h += '<div class="v394RuleAsk">' + esc(tr394('ruleAsk')) + '</div>';
    h += '<div class="v394RuleWarn">' + esc(tr394('ruleWarn')) + '</div>';
    h += '</div>';
    return h;
  }
  function _lines394(v) {
    if (Array.isArray(v)) { var o = []; for (var i = 0; i < v.length; i++) { var t = String(v[i] == null ? '' : v[i]).replace(/^\s*[-•·✓✕]\s*/, '').trim(); if (t) o.push(t); } return o; }
    if (typeof v === 'string') { var a = v.split(/\r?\n/), r = []; for (var j = 0; j < a.length; j++) { var t2 = a[j].replace(/^\s*[-•·✓✕]\s*/, '').trim(); if (t2) r.push(t2); } return r; }
    return [];
  }
  function _str394(v) { return String(v == null ? '' : v).replace(/\s+/g, ' ').trim(); }
  function shopRulesOf(shop) {
    shop = shop || {};
    var pc = shop.preCheck || shop.precheck || shop.precheckInfo || {};
    var tm = shop.termsInfo || shop.terms || {};
    var ht = shop.howToUse || shop.howto || shop.howTo || shop.usage || shop.usageInfo || {};
    return {
      precheck: [
        _str394(pc.requirements || pc.requirement || pc.conditions || pc.useRequirements),
        _str394(pc.additionalInfo || pc.extra || pc.additional || pc.extraInfo),
        _str394(pc.restrictions || pc.rules || pc.limits || pc.ruleNotes),
        _str394(pc.itemsToBring || pc.prepare || pc.preparations || pc.bring || pc.items),
        _str394(pc.accessibility || pc.access || pc.accessInfo)
      ],
      confirm: _str394(tm.confirmGuide || tm.confirm || tm.bookingConfirm || tm.confirmation || tm.confirmInfo),
      refund: _str394(tm.cancelRefundGuide || tm.refund || tm.refundPolicy || tm.cancelRefund || tm.refundInfo),
      hours: _str394(ht.hours || ht.hoursExtra || ht.hoursNote || ht.openingHours),
      meeting: _str394(ht.meetingInfo || ht.meeting),
      validity: _str394(ht.validity || ht.validPeriod || ht.validityPeriod || ht.valid)
    };
  }
  /* 2단계 규정 확인 창 본문 — 스크롤로 읽는 규정 전문 (취소·환불 / 노쇼·지각 / 예약 전 확인 / 이용 유의) */
  function ruleDocHtml(S) {
    var shop = (S && S.shop) || {};
    var info = shopRulesOf(shop);
    var h = '';
    h += '<div class="v394RuleDocSec" data-sec="cancel">';
    h += ruleBoxHtml(shop);
    var refund = [];
    if (info.confirm) refund.push(info.confirm);
    if (shop.cancelPolicy) refund.push(String(shop.cancelPolicy));
    if (info.refund) refund.push(info.refund);
    if (refund.length) {
      h += '<div class="v394RuleDocTtl">' + esc(tr394('secRefund')) + '</div>';
      for (var r = 0; r < refund.length; r++) h += '<div class="v394RuleDocLine">' + esc(refund[r]) + '</div>';
    }
    h += '</div>';

    h += '<div class="v394RuleDocSec" data-sec="noshow">';
    h += '<div class="v394RuleDocTtl">' + esc(tr394('secNoShow')) + '</div>';
    if (shop.noShowNotice) h += '<div class="v394RuleDocLine">' + esc(shop.noShowNotice) + '</div>';
    else h += '<div class="v394RuleDocLine">' + esc(tr394('noShowDefault')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g5')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g6')) + '</div>';
    h += '</div>';

    h += '<div class="v394RuleDocSec" data-sec="precheck">';
    h += '<div class="v394RuleDocTtl">' + esc(tr394('secPrecheck')) + '</div>';
    for (var p = 0; p < info.precheck.length; p++) if (info.precheck[p]) h += '<div class="v394RuleDocLine">' + esc(info.precheck[p]) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g1')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g2')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g3')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g4')) + '</div>';
    h += '</div>';

    h += '<div class="v394RuleDocSec" data-sec="guide">';
    h += '<div class="v394RuleDocTtl">' + esc(tr394('secGuide')) + '</div>';
    if (shop.hours) h += '<div class="v394RuleDocLine">' + esc(shop.hours) + '</div>';
    if (info.hours) h += '<div class="v394RuleDocLine">' + esc(info.hours) + '</div>';
    if (info.meeting) h += '<div class="v394RuleDocLine">' + esc(info.meeting) + '</div>';
    if (info.validity) h += '<div class="v394RuleDocLine">' + esc(info.validity) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g7')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g8')) + '</div>';
    h += '<div class="v394RuleDocLine">' + esc(tr394('g9')) + '</div>';
    h += '</div>';
    return h;
  }
  function selectedOptionOf(S) {
    try {
      var shop = S.shop || {};
      var secs = (shop.sections || []).filter(function (x) { return x && x.enabled !== false; });
      for (var i = 0; i < secs.length; i++) {
        var its = secs[i].items || [];
        for (var j = 0; j < its.length; j++) if (its[j] && its[j].id === S.itemId) return { sec: secs[i], it: its[j] };
      }
    } catch (e0) { }
    return null;
  }
  function ruleScrollEl() { var o = el('v394RuleModal'); if (!o || o.hidden) return null; return qs('.v381Sheet', o); }
  function checkRuleBottom() {
    try {
      var sc = ruleScrollEl(); if (!sc) return false;
      var go = el('v394RuleGo'); if (!go) return false;
      if (!(sc.clientHeight > 0)) return false;
      var atBottom = (sc.scrollTop + sc.clientHeight) >= (sc.scrollHeight - 24);
      if (atBottom) {
        if (go.disabled) { try { go.disabled = false; } catch (e0) { } }
        try { go.setAttribute('aria-disabled', 'false'); } catch (e1) { }
        try { var o = el('v394RuleModal'); if (o && o.getAttribute('data-v394-rule-bottom') !== '1') o.setAttribute('data-v394-rule-bottom', '1'); } catch (e2) { }
        var hint = el('v394RuleStepHint');
        if (hint) { var tx = tr394('footHint'); if (hint.textContent !== tx) hint.textContent = tx; try { hint.className = 'v394RuleFootHint done'; } catch (e3) { } }
      }
      return atBottom;
    } catch (e) { return false; }
  }
  function onDocScroll(ev) {
    try {
      var o = el('v394RuleModal'); if (!o || o.hidden) return;
      var tg = ev && ev.target;
      if (tg && (tg === o || (o.contains && o.contains(tg)))) checkRuleBottom();
    } catch (e0) { }
  }
  /* 115번 — 2단계 전용 '규정 확인' 창 (스크롤 맨 아래 최종 [예약하기]) */
  function openRuleModal(S) {
    var shop = S.shop || {};
    var sel = selectedOptionOf(S);
    var optTxt = '';
    if (sel) optTxt = (sel.sec.name ? sel.sec.name + ' · ' : '') + (sel.it.name || '') + (Number(sel.it.durationMin) > 0 ? ' · ' + tr394('minN', { n: Number(sel.it.durationMin) }) : '');
    var whenTxt = dateShort(S.date || '') + ' ' + (String(S.time) === 'ALL_DAY' ? tr394('allDayWord') : t398(S.time || ''));
    var html = '<div class="v394ModalHead"><b>' + esc(tr394('ruleModalTitle')) + '</b><button type="button" class="v381X" data-v394="ruleClose" aria-label="' + esc(tr394('close')) + '">✕</button></div>';
    html += '<div class="v394RuleLead" id="v394RuleLead">' + esc(tr394('ruleLead')) + '</div>';
    html += '<div class="v394ModalBody">';
    html += '<div class="v394ModalShop" id="v394RuleShop">' + esc(shop.name || '가게') + '</div>';
    html += '<div class="v394RuleSum" id="v394RuleSum"><b>' + esc(tr394('sumLineLabel')) + '</b><span>' + esc(optTxt || tr394('pickOption')) + '</span><span>' + esc(whenTxt) + ' · ' + esc(tr394('partyN', { n: Number(S.party) || 1 })) + '</span></div>';
    html += '<div class="v394RuleDoc" id="v394RuleDoc">' + ruleDocHtml(S) + '</div>';
    html += '</div>';
    html += '<div class="v394RuleFoot" id="v394RuleFoot">';
    html += '<div class="v394RuleFootHint" id="v394RuleStepHint">' + esc(tr394('scrollHint')) + '</div>';
    html += '<div class="v394ModalBtns"><button type="button" class="v381BtnSm" id="v394RuleBack" data-v394="ruleClose">' + esc(tr394('back')) + '</button><button type="button" class="v381BtnPri" id="v394RuleGo" data-v394="ruleGo" disabled aria-disabled="true">' + esc(tr394('book')) + '</button></div>';
    html += '</div>';
    var o = overlay('v394RuleModal', html);
    try { var sc = o ? qs('.v381Sheet', o) : null; if (sc) sc.scrollTop = 0; } catch (eR0) { }
    try { if (o) o.setAttribute('data-v394-rule-bottom', '0'); } catch (eR1) { }
    try {
      setTimeout(function () {
        try { var sc2 = ruleScrollEl(); if (sc2) sc2.scrollTop = 0; checkRuleBottom(); } catch (eR2) { }
      }, 40);
    } catch (eR3) { }
    return true;
  }
  function summaryPriceHtml(S, sel) {
    var shop = S.shop || {};
    var pd = promoDiscountOf(shop);
    if (!sel) return tr394('priceAsk');
    var it = sel.it;
    if (it.quoteOnly) return tr394('priceQuote');
    var sub = (Number(it.price) || 0) * (Number(S.party) || 1);
    var pn = esc(tr394('partyN', { n: S.party || 1 }));
    var txt = esc(money(sub, it.currency)) + ' (' + esc(money(it.price, it.currency)) + ' × ' + pn + ')';
    if (pd.on && pd.pct > 0 && sub > 0) {
      var fin = Math.round(sub * (100 - pd.pct) / 100);
      txt = '<s class="v394Orig">' + esc(money(sub, it.currency)) + '</s> <b class="v394Final">' + esc(money(fin, it.currency)) + '</b> <em class="v394PctChip">PREMIUM -' + pd.pct + '%</em> <small>(' + esc(money(it.price, it.currency)) + ' × ' + pn + ')</small>';
    }
    return txt;
  }
  function openSummaryModal(S) {
    var shop = S.shop || {};
    var sel = selectedOptionOf(S);
    var daySlots = (S.days && S.days[S.date]) || [];
    var dateTxt = dateShort(S.date);
    /* v398 94번: 하루 종일 · 시간/인원 제한 없음 — 시간 칩 없이 안내 · ALL_DAY 전송 · 휴무일 차단 */
    var allDay398 = false; try { if (typeof window.v398AllDayOn === 'function') allDay398 = !!window.v398AllDayOn(shop, sel ? sel.sec : null); } catch (eAD394) { }
    var allDayClosed398 = false; try { if (allDay398 && typeof window.v398IsClosedDate === 'function') allDayClosed398 = !!window.v398IsClosedDate(shop, S.date); } catch (eAD394b) { }
    if (allDay398) S.time = allDayClosed398 ? '' : 'ALL_DAY';
    var h = '<div class="v394ModalHead"><b>' + esc(tr394('sumTitle')) + '</b><button type="button" class="v381X" data-v394="sumClose" aria-label="' + esc(tr394('close')) + '">✕</button></div>';
    h += '<div class="v394ModalBody" id="v394SummaryBody">';
    h += '<div class="v394ModalShop">' + esc(shop.name || '') + '</div>';
    if (sel) h += '<div class="v394SumOpt">' + esc(sel.sec.name || '') + ' · <b>' + esc(sel.it.name || '') + '</b>' + (Number(sel.it.durationMin) > 0 ? ' · ' + esc(tr394('minN', { n: Number(sel.it.durationMin) })) : '') + '</div>';
    else h += '<div class="v394SumOpt">' + esc(tr394('pickOption')) + '</div>';
    h += '<div class="v394SumLine"><span>' + esc(tr394('date')) + '</span><b>' + esc(dateTxt) + '</b></div>';
    h += '<div class="v394SumLine"><span>' + esc(tr394('time')) + '</span><b>' + (S.time ? esc(String(S.time) === 'ALL_DAY' ? tr394('allDayWord') : t398(S.time)) : esc(tr394('pickTime'))) + '</b></div>';
    if (allDay398) {
      h += allDayClosed398
        ? '<div class="v398ClosedNote" id="v394AllDayClosed">' + esc(tr394('allDayClosed')) + '</div>'
        : '<div class="v398AllDayNote" id="v394AllDayNote">' + esc(tr394('allDayNote')) + '</div>';
    } else {
    h += '<div class="v394SumSlots" id="v394SumSlots">';
    if (!daySlots.length) h += '<div class="v394SumNoSlot">' + esc(tr394('noSlot')) + '</div>';
    for (var i = 0; i < daySlots.length; i++) {
      var sl = daySlots[i] || {};
      var full = !!sl.full, closed = sl.open === false, rem = Number(sl.remaining) || 0;
      var past = slotPast394(S.date, sl.time);
      var can = !closed && !full && !past && rem >= (S.party || 1);
      var subTxt = past ? '지난 시간' : (full ? tr394('slotFull') : (closed ? tr394('slotClosed') : (rem <= 0 ? tr394('slotSold') : tr394('slotLeft', { n: rem }))));
      h += '<button type="button" class="v394SumSlot' + (S.time === sl.time ? ' on' : '') + (full ? ' full' : '') + (past ? ' past' : '') + '" data-v394="sumTime" data-time="' + esc(sl.time) + '" data-past="' + (past ? '1' : '0') + '"' + (can ? '' : ' disabled') + '>' + esc(sl.time) + '<small>' + esc(subTxt) + '</small></button>';
    }
    h += '</div>';
    }
    h += '<div class="v394SumParty"><span>' + esc(tr394('party')) + '</span><button type="button" class="v394StepBtn" data-v394="sumParty" data-d="-1" aria-label="' + esc(tr394('partyMinus')) + '">-</button><b id="v394SumPartyN">' + esc(tr394('partyN', { n: S.party || 1 })) + '</b><button type="button" class="v394StepBtn" data-v394="sumParty" data-d="1" aria-label="' + esc(tr394('partyPlus')) + '">+</button></div>';
    h += '<label class="v381Fld v394SumMemo"><span>' + esc(tr394('memoLabel')) + '</span><input type="text" id="v394SumMemo" maxlength="200" value="' + esc(S.note || '') + '" placeholder="' + esc(tr394('memoPh')) + '"></label>';
    h += '<div class="v394SumPrice"><span>' + esc(tr394('finalPrice')) + '</span><b>' + summaryPriceHtml(S, sel) + '</b><em>' + esc(tr394('payNote')) + '</em></div>';
    h += ruleBoxHtml(shop);
    h += '</div>';
    h += '<div class="v394ModalBtns"><button type="button" class="v381BtnSm" id="v394SumBack" data-v394="sumClose">' + esc(tr394('back')) + '</button><button type="button" class="v381BtnPri" id="v394SumGo" data-v394="sumGo"' + (S.time ? '' : ' disabled') + '>' + esc(tr394('book')) + '</button></div>';
    overlay('v394SummaryModal', h);
    return true;
  }
  function startFromDetail(S) {
    if (!S || !S.shop) return false;
    /* v418 ④(138번): 날짜를 고르기 전에는 예약을 열지 않는다 */
    if (!S.date || !/^\d{4}-\d{2}-\d{2}$/.test(String(S.date))) { S.calOpen = true; try { toast('날짜를 먼저 선택해 주세요'); } catch (eNd) { } try { paintState(S); } catch (eNd2) { } return true; }
    var sel = selectedOptionOf(S);
    if (!sel && S.itemId) S.itemId = '';
    /* v398 94번: 하루 종일 — 시간 선택 없이 바로 예약 확인 · 휴무일은 차단 */
    var allDayS = false; try { if (typeof window.v398AllDayOn === 'function') allDayS = !!window.v398AllDayOn(S.shop || {}, sel ? sel.sec : null); } catch (eADS394) { }
    if (allDayS) {
      var closedS = false; try { closedS = !!(window.v398IsClosedDate && window.v398IsClosedDate(S.shop || {}, S.date)); } catch (eCS394) { }
      if (closedS) { S.time = ''; toast(tr394('allDayClosed')); return true; }
      S.time = 'ALL_DAY'; openSummaryModal(S); return true;
    }
    if (!S.time) {
      var slots = (S.days && S.days[S.date]) || [];
      for (var i = 0; i < slots.length; i++) { var sl = slots[i] || {}; if (sl.open !== false && !sl.full && !slotPast394(S.date, sl.time) && (Number(sl.remaining) || 0) >= (S.party || 1)) { S.time = String(sl.time); break; } }
    } else {
      var slots2 = (S.days && S.days[S.date]) || [];
      var okT = false;
      for (var k = 0; k < slots2.length; k++) { var s2 = slots2[k] || {}; if (String(s2.time) === String(S.time) && s2.open !== false && !s2.full && !slotPast394(S.date, s2.time) && (Number(s2.remaining) || 0) >= (S.party || 1)) okT = true; }
      if (!okT) S.time = '';
      if (!S.time) for (var k2 = 0; k2 < slots2.length; k2++) { var s3 = slots2[k2] || {}; if (s3.open !== false && !s3.full && !slotPast394(S.date, s3.time) && (Number(s3.remaining) || 0) >= (S.party || 1)) { S.time = String(s3.time); break; } }
    }
    openSummaryModal(S);
    return true;
  }
  function beforeSubmit(S) {
    if (!S || S.v394Bypass) return false;
    openRuleModal(S);
    return true;
  }

  /* ------------------------------------------------------------------ *
   *  이벤트 — data-v394 버튼 (v381 의 data-v381-bk / data-v381-act 와 겹치지 않는다)
   * ------------------------------------------------------------------ */
  function onDocClick(ev) {
    var tg = ev && ev.target; if (!tg || !tg.closest) return;
    var node = null; try { node = tg.closest('[data-v394]'); } catch (e0) { }
    if (!node) return;
    var act = String(node.getAttribute('data-v394') || '');
    var S = activeState(); if (!S) return;
    try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
    if (act === 'tab') { S.v394MineTab = String(node.getAttribute('data-tab') || 'all'); S.v394CancelFilter = 'all'; S.delAsk = ''; paintState(S); return; }
    if (act === 'cfilter') { S.v394CancelFilter = String(node.getAttribute('data-f') || 'all'); paintState(S); return; }
    if (act === 'dismissBlocked') { S.v394CancelBlocked = null; paintState(S); return; }
    if (act === 'cancelRequest') {
      var crId = String(node.getAttribute('data-id') || '');
      if (!crId) return;
      try { var jcr = JB(); if (jcr && jcr.book && jcr.book.requestCancel) { jcr.book.requestCancel(crId); } } catch (eCR) { }
      return;
    }
    if (act === 'modify') {
      var mbid = String(node.getAttribute('data-id') || '');
      var mb = (S.detailBk && String(S.detailBk.bookingId) === mbid) ? S.detailBk : null;
      if (!mb) { var marr = S.mine || []; for (var mi = 0; mi < marr.length; mi++) if (marr[mi] && String(marr[mi].bookingId) === mbid) { mb = marr[mi]; break; } }
      startModify423(mb);
      return;
    }
    if (act === 'openDetail') {
      var id = String(node.getAttribute('data-id') || '');
      var arr = S.mine || []; var found = null;
      for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === id) { found = arr[i]; break; }
      if (!found) return;
      S.detailBk = found; S.view = 'mineDetail'; S.v394Acc = {}; S.v394Receipt = false; S.delAsk = '';
      /* v423 133: 상세 진입 시 이전 화면의 오류 배너(특히 「찾을 수 없어요」)를 지운다 */
      S.err = ''; S.msg = ''; S.v394CancelBlocked = null;
      shopMeta(S, found.shopId);
      paintState(S);
      try { var main = el('ch3Main'); if (main) main.scrollTop = 0; } catch (eS) { }
      try { window.scrollTo(0, 0); } catch (eW) { }
      return;
    }
    if (act === 'backMine') { S.view = 'mine'; S.detailBk = null; S.v394Acc = {}; paintState(S); return; }
    if (act === 'receipt') {
      S.v394Receipt = !S.v394Receipt;
      var rb = el('v394Receipt'); if (rb) rb.hidden = !S.v394Receipt;
      try { node.setAttribute('aria-expanded', S.v394Receipt ? 'true' : 'false'); node.classList.toggle('on', S.v394Receipt); } catch (eR) { }
      return;
    }
    if (act === 'acc') {
      var key = String(node.getAttribute('data-acc') || '');
      if (!S.v394Acc) S.v394Acc = {};
      S.v394Acc[key] = !S.v394Acc[key];
      var item = null; try { item = node.closest('.v394AccItem'); } catch (eA) { }
      if (item) {
        var body = qs('.v394AccBody', item);
        var on = !!S.v394Acc[key];
        try { if (item.classList) item.classList.toggle('open', on); node.setAttribute('aria-expanded', on ? 'true' : 'false'); } catch (eA2) { }
        if (body) body.hidden = !on;
      }
      return;
    }
    if (act === 'copyNo') {
      var bk = S.detailBk || {};
      var txt = bookingNoOf(bk);
      if (txt) copyText(txt, '예약번호를 복사했어요');
      return;
    }
    if (act === 'cancel') {
      var cid = String(node.getAttribute('data-id') || '');
      if (!cid) return;
      S.v394CancelBusy = true;
      try { var jc = JB(); if (jc && jc.book && jc.book.cancel) jc.book.cancel(cid); } catch (eCancel) { S.v394CancelBusy = false; }
      return;
    }
    if (act === 'ruleClose') { closeOverlay('v394RuleModal'); return; }
    if (act === 'ruleGo') {
      /* 115번: 스크롤을 끝까지 내려 켜진 최종 [예약하기] 만 동작 */
      if (node && (node.disabled || node.getAttribute('aria-disabled') === 'true')) return;
      closeOverlay('v394RuleModal');
      S.v394Bypass = true;
      try { var j = JB(); if (j && j.book && j.book.submit) j.book.submit(S); } catch (eRG) { }
      try { setTimeout(function () { S.v394Bypass = false; }, 50); } catch (eRG2) { }
      return;
    }
    if (act === 'sumClose') { closeOverlay('v394SummaryModal'); return; }
    if (act === 'sumTime') {
      if (node.disabled) return;
      S.time = String(node.getAttribute('data-time') || '');
      openSummaryModal(S);
      return;
    }
    if (act === 'sumParty') {
      var d = Number(node.getAttribute('data-d')) || 0;
      var memoEl = el('v394SumMemo'); if (memoEl) S.note = String(memoEl.value || '').slice(0, 200);
      S.party = Math.max(1, Math.min(50, (Number(S.party) || 2) + d));
      /* v398 94번: 하루 종일이면 인원을 바꿔도 시간 유지 */
      var allDayP = false; try { if (typeof window.v398AllDayOn === 'function') { var selP = selectedOptionOf(S); allDayP = !!window.v398AllDayOn(S.shop || {}, selP ? selP.sec : null); } } catch (eADP394) { }
      if (allDayP) { openSummaryModal(S); return; }
      var slots3 = (S.days && S.days[S.date]) || []; var okT2 = false;
      for (var q = 0; q < slots3.length; q++) { var s4 = slots3[q] || {}; if (String(s4.time) === String(S.time) && s4.open !== false && !s4.full && (Number(s4.remaining) || 0) >= S.party) okT2 = true; }
      if (!okT2) S.time = '';
      openSummaryModal(S);
      return;
    }
    if (act === 'sumGo') {
      /* 115번: 1단계 [예약하기] → 바로 전송하지 않고 2단계 '규정 확인' 창을 연다 */
      var memoEl2 = el('v394SumMemo'); if (memoEl2) S.note = String(memoEl2.value || '').slice(0, 200);
      if (!S.time) { toast(tr394('pickTime')); return; }
      closeOverlay('v394SummaryModal');
      openRuleModal(S);
      return;
    }
  }

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v394Css')) return;
      var st = document.createElement('style'); st.id = 'v394Css';
      st.textContent =
        /* ===== 예약내역 ===== */
        '.v394Mine{padding-bottom:26px}' +
        '.v394MineHead{display:flex;align-items:center;gap:4px;padding:4px 2px 6px}' +
        '.v394MineHead b{flex:1;text-align:center;font-size:18px;font-weight:900;letter-spacing:-.3px;line-height:1.35}' +
        '.v394IconBtn{width:40px;height:40px;border-radius:50%;border:0;background:transparent;color:inherit;font-family:inherit;font-size:22px;font-weight:800;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v394TopSpacer{display:inline-block;width:40px;height:40px}' +
        '.v394MineTabs{display:flex;gap:2px;border-bottom:1.5px solid rgba(128,128,128,.22);margin-bottom:4px}' +
        '.v394MineTab{flex:1 1 0;min-width:0;position:relative;min-height:46px;border:0;background:transparent;color:#6B7280;font-family:inherit;font-size:13.5px;font-weight:800;letter-spacing:-.25px;cursor:pointer;white-space:nowrap;padding:0 2px;line-height:1.4}' +
        '.v394MineTab.on{color:#111318;font-weight:900}' +
        '.v394MineTab.on:after{content:"";position:absolute;left:14%;right:14%;bottom:-1.5px;height:3px;border-radius:3px;background:#F59E0B}' +
        'html[data-theme="dark"] .v394MineTab{color:#9AA4B5}' +
        'html[data-theme="dark"] .v394MineTab.on{color:#FFFFFF}' +
        '@media (max-width:380px){.v394MineTab{font-size:12.5px!important;letter-spacing:-.5px}}' +
        '.v394ChipRow{display:flex;gap:6px;overflow-x:auto;padding:10px 2px 4px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v394ChipRow::-webkit-scrollbar{display:none}' +
        '.v394Chip{flex:0 0 auto;min-height:34px;padding:0 13px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:#4B5563;font-family:inherit;font-size:13px;font-weight:800;cursor:pointer;white-space:nowrap;line-height:1.4}' +
        '.v394Chip.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v394Chip{color:#BAC2CF;border-color:#3B4354}' +
        'html[data-theme="dark"] .v394Chip.on{background:#4a3506;color:#fde68a;border-color:#B8860B}' +
        '.v394MineLoading{padding:56px 16px;text-align:center;font-size:14px;font-weight:700;color:#6B7280}' +
        '.v394BkList{display:flex;flex-direction:column;gap:10px;margin-top:8px}' +
        '.v394BkCard{border:1px solid rgba(128,128,128,.2);border-radius:16px;background:#FFFFFF;overflow:hidden}' +
        'html[data-theme="dark"] .v394BkCard{background:#1C2028;border-color:#2C3342}' +
        '.v394BkCard.muted{background:#F4F5F7;border-color:rgba(128,128,128,.16)}' +
        'html[data-theme="dark"] .v394BkCard.muted{background:#171A21;border-color:#272C37}' +
        '.v394BkMain{display:flex;align-items:stretch;gap:11px;width:100%;padding:13px 13px 12px;border:0;background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v394BkLeft{flex:1;min-width:0;display:flex;flex-direction:column;gap:4px}' +
        '.v394BkTop{display:flex;align-items:center;gap:6px;min-width:0}' +
        '.v394CatIco{flex:0 0 26px;width:26px;height:26px;border-radius:9px;background:#FFF3C4;color:#B45309;display:inline-flex;align-items:center;justify-content:center}' +
        '.v394CatIco svg{width:15px;height:15px}' +
        'html[data-theme="dark"] .v394CatIco{background:#3a2f06;color:#fde68a}' +
        '.v394ShopName{flex:1;min-width:0;font-size:16px;font-weight:900;line-height:1.35;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v394St{flex:0 0 auto;padding:2px 8px;border-radius:999px;font-size:12px;font-weight:900;line-height:1.5;border:1px solid;white-space:nowrap}' +
        '.v394St.confirmed{background:#DCFCE7;color:#15803D;border-color:#16A34A}' +
        '.v394St.pending{background:#FEF3C7;color:#92400E;border-color:#F59E0B}' +
        '.v394St.done{background:#E5E7EB;color:#374151;border-color:#9CA3AF}' +
        '.v394St.muted{background:#E5E7EB;color:#6B7280;border-color:#9CA3AF}' +
        'html[data-theme="dark"] .v394St.confirmed{background:#052e16;color:#bbf7d0;border-color:#16A34A}' +
        'html[data-theme="dark"] .v394St.pending{background:#4a3506;color:#fde68a;border-color:#B8860B}' +
        'html[data-theme="dark"] .v394St.done,html[data-theme="dark"] .v394St.muted{background:#2B303B;color:#C3CBD8;border-color:#4B5563}' +
        '.v394BkLine{display:block;font-size:13.5px;font-weight:700;color:#4B5563;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v394BkLine.sub{color:#6B7280;font-weight:800}' +
        'html[data-theme="dark"] .v394BkLine{color:#BAC2CF}' +
        'html[data-theme="dark"] .v394BkLine.sub{color:#8F99AA}' +
        '.v394BkPrice{display:block;font-size:14.5px;font-weight:900;color:#111318;line-height:1.45;margin-top:1px}' +
        'html[data-theme="dark"] .v394BkPrice{color:#FFFFFF}' +
        '.v394BkPrice em{font-style:normal;font-size:12px;font-weight:800;color:#6B7280;margin-left:6px}' +
        'html[data-theme="dark"] .v394BkPrice em{color:#9AA4B5}' +
        '.v394BkCard.muted .v394BkPrice{color:#6B7280}' +
        'html[data-theme="dark"] .v394BkCard.muted .v394BkPrice{color:#9AA4B5}' +
        '.v394BkThumb{flex:0 0 82px;width:82px;height:82px;border-radius:14px;overflow:hidden;background:rgba(128,128,128,.12);align-self:center;display:flex;align-items:center;justify-content:center}' +
        '.v394BkThumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v394BkThumb em{font-style:normal;font-size:26px;font-weight:900;color:#8A7B58}' +
        '.v394MutedBox{margin:0 12px 12px;padding:11px 12px;border-radius:12px;background:#E9EBEF;color:#4B5563;font-size:13px;font-weight:700;line-height:1.55;display:flex;flex-direction:column;gap:9px;word-break:keep-all}' +
        'html[data-theme="dark"] .v394MutedBox{background:#222733;color:#C3CBD8}' +
        '.v394CardActs{display:flex;gap:8px;flex-wrap:wrap}' +
        '.v394ReBtn{min-height:40px;padding:0 14px;border-radius:11px;border:1.5px solid #F59E0B;background:#FFF7D6;color:#7C4A03;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;line-height:1.4}' +
        'html[data-theme="dark"] .v394ReBtn{background:#4a3506;color:#fde68a;border-color:#B8860B}' +
        '.v394DelBtn{min-height:40px;padding:0 13px;border-radius:11px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:#6B7280;font-family:inherit;font-size:13px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v394DelBtn{color:#AAB3C2;border-color:#3B4354}' +
        '.v394DelAsk{margin:0 12px 12px;padding:10px 12px;border-radius:12px;border:1.5px dashed rgba(128,128,128,.4);display:flex;flex-direction:column;gap:8px;font-size:13px;font-weight:800}' +
        '.v394Empty{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:54px 20px 64px;text-align:center}' +
        '.v394EmptyIco{width:66px;height:66px;border-radius:22px;background:rgba(245,158,11,.12);color:#D97706;display:flex;align-items:center;justify-content:center}' +
        '.v394EmptyIco svg{width:30px;height:30px}' +
        '.v394Empty b{font-size:16.5px;font-weight:900;line-height:1.4}' +
        '.v394Empty span:not(.v394EmptyIco){font-size:13.5px;font-weight:700;color:#6B7280;line-height:1.55;word-break:keep-all}' +
        'html[data-theme="dark"] .v394Empty span:not(.v394EmptyIco){color:#9AA4B5}' +
        '.v394EmptyBtn{margin-top:8px;min-height:44px;padding:0 20px}' +
        /* ===== 취소 불가 안내 · 로그인 유도 ===== */
        '.v394BlockedNotice{margin:10px 0;padding:12px 13px;border-radius:14px;background:#FEF2F2;border:1.5px solid #FCA5A5;color:#991B1B;font-size:13px;font-weight:800;line-height:1.55;display:flex;flex-direction:column;gap:8px;word-break:keep-all}' +
        'html[data-theme="dark"] .v394BlockedNotice{background:#3a1414;border-color:#7f1d1d;color:#fecaca}' +
        '.v394BlockedNotice b{font-size:14.5px;font-weight:900}' +
        '.v394BlockedActs{display:flex;gap:8px;flex-wrap:wrap}' +
        '.v394LoginCta,.v394LoginBox{display:flex;align-items:center;gap:10px;padding:12px 13px;border-radius:14px;background:#FFF7D6;border:1.5px solid #F59E0B;margin:8px 0;font-size:13px;font-weight:800;color:#7C4A03;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v394LoginCta,html[data-theme="dark"] .v394LoginBox{background:#4a3506;border-color:#B8860B;color:#fde68a}' +
        '.v394LoginCta span,.v394LoginBox span{flex:1;min-width:0}' +
        /* ===== 예약 상세 ===== */
        '.v394Detail{padding-bottom:30px}' +
        '.v394DTop{display:flex;align-items:center;gap:4px;min-height:46px;padding:4px 0 8px}' +
        '.v394DNo{flex:1;min-width:0;display:flex;align-items:center;justify-content:center;gap:6px;font-size:12.5px;font-weight:800;color:#6B7280;white-space:nowrap;overflow:hidden}' +
        '.v394DNo b{font-size:14px;font-weight:900;color:#111318;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v394DNo{color:#9AA4B5} html[data-theme="dark"] .v394DNo b{color:#FFFFFF}' +
        '.v394CopyBtn{flex:0 0 auto;min-height:28px;padding:0 9px;border-radius:8px;border:1px solid rgba(128,128,128,.4);background:transparent;color:#4B5563;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;line-height:1.4}' +
        'html[data-theme="dark"] .v394CopyBtn{color:#C3CBD8;border-color:#4B5563}' +
        '.v394ChatBtn{color:#B45309}' +
        'html[data-theme="dark"] .v394ChatBtn{color:#FFD43B}' +
        '.v394StatusCard{border-radius:18px;padding:15px 16px;display:flex;flex-direction:column;gap:8px;border:1px solid}' +
        '.v394StatusCard.confirmed{background:#F0FDF4;border-color:#86EFAC}' +
        '.v394StatusCard.pending{background:#FFFBEB;border-color:#FCD34D}' +
        '.v394StatusCard.done,.v394StatusCard.muted{background:#F3F4F6;border-color:#D1D5DB}' +
        'html[data-theme="dark"] .v394StatusCard.confirmed{background:#08210f;border-color:#16A34A}' +
        'html[data-theme="dark"] .v394StatusCard.pending{background:#33280a;border-color:#B8860B}' +
        'html[data-theme="dark"] .v394StatusCard.done,html[data-theme="dark"] .v394StatusCard.muted{background:#1C2028;border-color:#3B4354}' +
        '.v394StRow{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}' +
        '.v394StBig{font-size:19px;font-weight:900;letter-spacing:-.2px;line-height:1.35}' +
        '.v394StatusCard.confirmed .v394StBig{color:#15803D}' +
        '.v394StatusCard.pending .v394StBig{color:#B45309}' +
        '.v394StatusCard.done .v394StBig,.v394StatusCard.muted .v394StBig{color:#4B5563}' +
        'html[data-theme="dark"] .v394StatusCard.confirmed .v394StBig{color:#86efac}' +
        'html[data-theme="dark"] .v394StatusCard.pending .v394StBig{color:#fde68a}' +
        'html[data-theme="dark"] .v394StatusCard.done .v394StBig,html[data-theme="dark"] .v394StatusCard.muted .v394StBig{color:#C3CBD8}' +
        '.v394StSub{font-size:12.5px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v394StSub{color:#9AA4B5}' +
        '.v394Amount{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}' +
        '.v394Amount small{font-size:12px;font-weight:800;color:#6B7280}' +
        '.v394Amount b{font-size:21px;font-weight:900;letter-spacing:-.3px}' +
        '.v394Amount em{font-style:normal;font-size:12px;font-weight:800;color:#6B7280}' +
        'html[data-theme="dark"] .v394Amount small,html[data-theme="dark"] .v394Amount em{color:#9AA4B5}' +
        '.v394AmountDisc b{font-size:18px}' +
        '.v394StBtns{display:flex;gap:8px;margin-top:3px}' +
        '.v394StBtns>button{flex:1 1 0;min-width:0;min-height:43px;border-radius:12px;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:#111318;padding:0 6px}' +
        'html[data-theme="dark"] .v394StBtns>button{background:#1C2028;color:#F2F4F8;border-color:#3B4354}' +
        '.v394StBtns>.v394ReBtn{background:#FFD43B;border-color:#DCC014;color:#2B1D00}' +
        'html[data-theme="dark"] .v394StBtns>.v394ReBtn{background:#FFD43B;color:#2B1D00;border-color:#DCC014}' +
        '.v394StBtns>#v394ReceiptBtn.on{border-color:#F59E0B;color:#B45309}' +
        '.v394CancelBtn{width:100%;min-height:42px;margin-top:8px;border-radius:12px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:#6B7280;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;line-height:1.4}' +
        'html[data-theme="dark"] .v394CancelBtn{color:#AAB3C2;border-color:#3B4354}' +
        '.v394CancelBtn.locked{border-style:dashed;background:rgba(128,128,128,.07);color:#8A93A3}' +
        '.v394LockBadge{font-style:normal;font-size:12px;font-weight:900;padding:1px 7px;border-radius:999px;background:#E5E7EB;color:#4B5563;white-space:nowrap;line-height:1.5}' +
        'html[data-theme="dark"] .v394LockBadge{background:#2B303B;color:#C3CBD8}' +
        '.v394Receipt{margin-top:4px;padding:11px 12px;border-radius:12px;background:rgba(255,255,255,.72);border:1px dashed rgba(128,128,128,.35);display:flex;flex-direction:column;gap:6px}' +
        '.v394Receipt[hidden]{display:none!important}' +
        'html[data-theme="dark"] .v394Receipt{background:rgba(0,0,0,.2)}' +
        '.v394RecLine{display:flex;justify-content:space-between;gap:10px;font-size:13px;font-weight:700;color:#4B5563;line-height:1.5}' +
        '.v394RecLine b{font-weight:900;color:#111318;text-align:right}' +
        'html[data-theme="dark"] .v394RecLine{color:#BAC2CF} html[data-theme="dark"] .v394RecLine b{color:#FFFFFF}' +
        '.v394RecNote{font-size:12px;font-weight:700;color:#6B7280;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v394RecNote{color:#9AA4B5}' +
        '.v394ProdCard{border:1px solid rgba(128,128,128,.2);border-radius:18px;padding:14px;margin-top:12px;background:#FFFFFF;display:flex;flex-direction:column;gap:9px}' +
        'html[data-theme="dark"] .v394ProdCard{background:#1C2028;border-color:#2C3342}' +
        '.v394ProdTop{display:flex;align-items:flex-start;gap:11px}' +
        '.v394ProdTop b{flex:1;min-width:0;font-size:16.5px;font-weight:900;line-height:1.35;word-break:keep-all}' +
        '.v394ProdThumb{flex:0 0 74px;width:74px;height:74px;border-radius:14px;overflow:hidden;background:rgba(128,128,128,.12);display:flex;align-items:center;justify-content:center}' +
        '.v394ProdThumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v394ProdThumb em{font-style:normal;font-size:24px;font-weight:900;color:#8A7B58}' +
        '.v394ProdOpt{font-size:14px;font-weight:800;color:#374151;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v394ProdOpt{color:#D7DEE8}' +
        '.v394GrayBox{border-radius:14px;background:#F1F3F5;padding:11px 12px;display:flex;flex-direction:column;gap:7px}' +
        'html[data-theme="dark"] .v394GrayBox{background:#232833}' +
        '.v394GLine{display:flex;align-items:baseline;gap:8px;font-size:13.5px;line-height:1.5;flex-wrap:wrap}' +
        '.v394GLine span{flex:0 0 68px;font-size:12px;font-weight:800;color:#6B7280}' +
        '.v394GLine b{font-weight:900;color:#111318;word-break:keep-all}' +
        'html[data-theme="dark"] .v394GLine span{color:#9AA4B5} html[data-theme="dark"] .v394GLine b{color:#FFFFFF}' +
        '.v394GLine em{font-style:normal;font-size:12px;font-weight:900;color:#B45309;background:#FFF3C4;border-radius:6px;padding:1px 6px;white-space:nowrap}' +
        'html[data-theme="dark"] .v394GLine em{background:#4a3506;color:#fde68a}' +
        '.v394GSub{font-size:12px;font-weight:700;color:#6B7280;padding-left:76px;line-height:1.5}' +
        '.v394GSubTz em{font-style:normal;display:inline-block;padding:1px 7px;border-radius:6px;background:#FFF3C4;color:#B45309;font-size:12px;font-weight:900}' +
        'html[data-theme="dark"] .v394GSubTz em{background:#4a3506;color:#fde68a}' +
        'html[data-theme="dark"] .v394GSub{color:#9AA4B5}' +
        '.v394Accs{border:1px solid rgba(128,128,128,.2);border-radius:18px;margin-top:12px;overflow:hidden;background:#FFFFFF}' +
        'html[data-theme="dark"] .v394Accs{background:#1C2028;border-color:#2C3342}' +
        '.v394AccItem+.v394AccItem{border-top:1px solid rgba(128,128,128,.14)}' +
        '.v394AccHead{width:100%;display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:50px;padding:0 15px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:14.5px;font-weight:800;text-align:left;cursor:pointer;line-height:1.45}' +
        '.v394AccHead i{font-style:normal;font-size:17px;font-weight:800;color:#8A93A3;transition:transform .15s;line-height:1}' +
        '.v394AccItem.open .v394AccHead i{transform:rotate(90deg);color:#F59E0B}' +
        '.v394AccBody{padding:0 15px 13px;display:flex;flex-direction:column;gap:6px}' +
        '.v394AccBody[hidden]{display:none!important}' +
        '.v394AccLine{font-size:13.5px;font-weight:600;line-height:1.6;color:#4B5563;word-break:keep-all}' +
        'html[data-theme="dark"] .v394AccLine{color:#BAC2CF}' +
        '.v394DInfo{border:1px solid rgba(128,128,128,.2);border-radius:18px;margin-top:12px;padding:3px 14px;background:#FFFFFF}' +
        'html[data-theme="dark"] .v394DInfo{background:#1C2028;border-color:#2C3342}' +
        '.v394DInfoRow{display:flex;align-items:center;gap:8px;min-height:46px;font-size:13.5px}' +
        '.v394DInfoRow+.v394DInfoRow{border-top:1px solid rgba(128,128,128,.14)}' +
        '.v394DInfoRow span{flex:0 0 68px;font-size:12px;font-weight:800;color:#6B7280}' +
        '.v394DInfoRow b{flex:1;min-width:0;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v394DInfoRow span{color:#9AA4B5}' +
        /* ===== 할인 취소선 · 배지 ===== */
        '.v394Orig{font-style:normal;text-decoration:line-through;color:#8A93A3;font-weight:700;margin-right:2px}' +
        '.v394Final{color:#C2410C;font-weight:900}' +
        'html[data-theme="dark"] .v394Final{color:#fdba74}' +
        '.v394PctChip{display:inline-flex;align-items:center;padding:1px 6px;border-radius:6px;background:#FEF3C7;color:#B45309;font-style:normal;font-size:12px!important;font-weight:900;white-space:nowrap;line-height:1.5;vertical-align:middle}' +
        'html[data-theme="dark"] .v394PctChip{background:#4a3506;color:#fde68a}' +
        '.v386OptCard .v394Orig{font-size:11.5px} .v386OptCard .v394Final{font-size:12.5px}' +
        '.v394CtaDisc .v394Orig{font-size:14px} .v394CtaDisc .v394Final{font-size:18px}' +
        /* ===== 규정 확인 · 요약 모달 ===== */
        '.v394ModalHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:4px}' +
        '.v394ModalHead b{font-size:17.5px;font-weight:900;letter-spacing:-.2px}' +
        '.v394ModalBody{display:flex;flex-direction:column;gap:9px;padding:2px 0 4px}' +
        '.v394ModalShop{font-size:16px;font-weight:900;line-height:1.35}' +
        '.v394RuleBox{border-radius:14px;border:1.5px solid #FCD34D;background:#FFFBEB;padding:12px 13px;display:flex;flex-direction:column;gap:5px}' +
        'html[data-theme="dark"] .v394RuleBox{background:#33280a;border-color:#B8860B}' +
        '.v394RuleBox>b{font-size:13px;font-weight:900;color:#92400E}' +
        'html[data-theme="dark"] .v394RuleBox>b{color:#fde68a}' +
        '.v394RuleMain{font-size:15.5px;font-weight:900;color:#111318;line-height:1.45}' +
        'html[data-theme="dark"] .v394RuleMain{color:#FFFFFF}' +
        '.v394RuleSub{font-size:12.5px;font-weight:700;color:#6B7280;line-height:1.5}' +
        'html[data-theme="dark"] .v394RuleSub{color:#C3CBD8}' +
        '.v394RuleAsk{margin-top:3px;font-size:13px;font-weight:800;color:#7C4A03;line-height:1.55;word-break:keep-all}' +
        'html[data-theme="dark"] .v394RuleAsk{color:#fde68a}' +
        '.v394RuleWarn{font-size:12px;font-weight:700;color:#6B7280;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v394RuleWarn{color:#9AA4B5}' +
        '.v394ModalBtns{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.4fr);gap:8px;margin-top:6px}' +
        '.v394ModalBtns .v381BtnSm,.v394ModalBtns .v381BtnPri{width:100%;min-width:0;margin:0;min-height:48px;padding:3px 6px;font-size:14.5px!important;line-height:1.2;white-space:normal;word-break:keep-all;height:auto}' +
        '.v394ModalBtns .v381BtnPri:disabled,.v394ModalBtns .v381BtnPri[aria-disabled="true"]{opacity:.45;cursor:default;filter:grayscale(.35)}' +
        /* v409 115번 — 2단계 규정 확인 창 (스크롤 문서 + 맨 아래 최종 [예약하기]) */
        '.v394RuleLead{padding:9px 11px;border-radius:12px;border:1.5px solid #FCD34D;background:#FFFBEB;color:#7C4A03;font-size:13px;font-weight:900;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v394RuleLead{background:#33280a;border-color:#B8860B;color:#fde68a}' +
        '.v394RuleSum{display:flex;flex-direction:column;gap:2px;padding:9px 11px;border-radius:12px;background:#F1F3F5;font-size:13px;font-weight:800;line-height:1.5;color:#374151}' +
        'html[data-theme="dark"] .v394RuleSum{background:#232833;color:#D7DEE8}' +
        '.v394RuleSum>b{font-size:12px;font-weight:900;color:#6B7280}' +
        'html[data-theme="dark"] .v394RuleSum>b{color:#9AA4B5}' +
        '.v394RuleDoc{display:flex;flex-direction:column;gap:12px;padding-bottom:4px}' +
        '.v394RuleDocSec{display:flex;flex-direction:column;gap:7px}' +
        '.v394RuleDocTtl{font-size:14px;font-weight:900;color:#B45309;line-height:1.4;padding-top:2px}' +
        'html[data-theme="dark"] .v394RuleDocTtl{color:#fde68a}' +
        '.v394RuleDocLine{position:relative;padding-left:13px;font-size:13px;font-weight:700;color:#374151;line-height:1.6;word-break:keep-all}' +
        '.v394RuleDocLine:before{content:"";position:absolute;left:2px;top:8px;width:5px;height:5px;border-radius:50%;background:#F59E0B}' +
        'html[data-theme="dark"] .v394RuleDocLine{color:#D7DEE8}' +
        '.v394RuleFoot{display:flex;flex-direction:column;gap:6px;margin-top:10px;padding-top:10px;border-top:1px dashed rgba(128,128,128,.35)}' +
        '.v394RuleFootHint{font-size:12px;font-weight:800;color:#B45309;line-height:1.45;text-align:center;word-break:keep-all}' +
        '.v394RuleFootHint.done{color:#15803D}' +
        'html[data-theme="dark"] .v394RuleFootHint{color:#fde68a}' +
        'html[data-theme="dark"] .v394RuleFootHint.done{color:#86efac}' +
        '.v394SumOpt{font-size:14px;font-weight:800;color:#374151;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v394SumOpt{color:#D7DEE8}' +
        '.v394SumLine{display:flex;align-items:baseline;gap:8px;font-size:13.5px;line-height:1.5}' +
        '.v394SumLine span{flex:0 0 52px;font-size:12px;font-weight:800;color:#6B7280}' +
        '.v394SumLine b{font-weight:900}' +
        'html[data-theme="dark"] .v394SumLine span{color:#9AA4B5}' +
        '.v394SumSlots{display:flex;flex-wrap:wrap;gap:6px}' +
        '.v394SumSlot{min-height:42px;min-width:66px;padding:3px 10px;border-radius:11px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;line-height:1.3;display:inline-flex;flex-direction:column;align-items:center;justify-content:center}' +
        '.v394SumSlot small{font-size:12px;font-weight:800;color:#6B7280;line-height:1.3}' +
        '.v394SumSlot.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        '.v394SumSlot.full{border-style:dashed;background:rgba(128,128,128,.08);color:#8A93A3}' +
        '.v394SumSlot:disabled{opacity:.55;cursor:default}' +
        'html[data-theme="dark"] .v394SumSlot.on{background:#4a3506;color:#fde68a}' +
        '.v394SumNoSlot{font-size:13px;font-weight:700;color:#6B7280;line-height:1.5}' +
        '.v394SumParty{display:flex;align-items:center;gap:10px;font-size:13.5px;font-weight:800}' +
        '.v394SumParty span{flex:0 0 52px;font-size:12px;color:#6B7280}' +
        '.v394StepBtn{width:36px;height:36px;border-radius:50%;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:18px;font-weight:900;line-height:1;cursor:pointer}' +
        '.v394SumParty b{min-width:40px;text-align:center;font-weight:900}' +
        '.v394SumPrice{display:flex;flex-direction:column;gap:3px;padding:11px 12px;border-radius:14px;background:#F1F3F5}' +
        'html[data-theme="dark"] .v394SumPrice{background:#232833}' +
        '.v394SumPrice span{font-size:12px;font-weight:800;color:#6B7280}' +
        '.v394SumPrice b{font-size:16.5px;font-weight:900;line-height:1.4}' +
        '.v394SumPrice b small{font-size:12px;font-weight:700;color:#6B7280}' +
        '.v394SumPrice em{font-style:normal;font-size:12px;font-weight:800;color:#6B7280}' +
        '.v394SumMemo{margin:0}' +
        /* ===== 예약 대화방 시스템 알림 ===== */
        '.v394SysNotice{display:flex;justify-content:center;margin:4px 0}' +
        '.v394SysNotice span{max-width:92%;padding:7px 12px;border-radius:12px;background:rgba(128,128,128,.14);color:#4B5563;font-size:12.5px;font-weight:800;line-height:1.5;text-align:center;word-break:keep-all}' +
        'html[data-theme="dark"] .v394SysNotice span{background:#262C38;color:#C3CBD8}' +
        '.v381SlotBtn.v394SlotFull{border-style:dashed;background:rgba(128,128,128,.08);color:#8A93A3}' +
        /* ===== 오너 취소 규정 · 할인권 · 시간표 Full/브레이크 ===== */
        '.v394RuleFld,.v394PromoFld{margin-top:6px}' +
        '.v394Seg3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:5px 0 8px}' +
        '.v394SegBtn{min-height:42px;border-radius:11px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;padding:0 4px;line-height:1.3}' +
        '.v394SegBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v394SegBtn.on{background:#4a3506;color:#fde68a}' +
        '.v394RuleDetail{display:flex;flex-direction:column;gap:8px;margin-bottom:8px;padding:10px 11px;border-radius:12px;background:rgba(128,128,128,.06);border:1px solid rgba(128,128,128,.18)}' +
        '.v394RuleDetail[hidden]{display:none!important}' +
        '.v394PresetRow{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v394PresetBtn{min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v394PresetBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v394PresetBtn.on{background:#4a3506;color:#fde68a}' +
        '.v394HoursIn{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:800}' +
        '.v394HoursIn span{flex:0 0 auto}' +
        '.v394HoursIn input{width:86px;min-height:40px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:800;padding:0 8px}' +
        '.v394HoursIn em{font-style:normal;color:#6B7280;font-weight:800}' +
        'html[data-theme="dark"] .v394HoursIn em{color:#AAB3C2}' +
        '.v394RuleHint{font-size:12px;font-weight:700;color:#6B7280;line-height:1.5;word-break:keep-all;margin-top:3px}' +
        'html[data-theme="dark"] .v394RuleHint{color:#AAB3C2}' +
        '.v394Chk{display:flex;align-items:center;gap:8px;min-height:40px;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v394Chk input{width:19px;height:19px;margin:0;accent-color:#F59E0B}' +
        '.v394PctRow{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;align-items:end}' +
        '.v394PctCustom[hidden]{display:none!important}' +
        '.v394PromoFld.off .v394PctRow,.v394PromoFld.off #v394PromoHint{opacity:.45}' +
        '.v394BreakRow{border:1.5px solid rgba(128,128,128,.22);border-radius:14px;padding:11px 12px;margin:10px 0 8px;display:flex;flex-direction:column;gap:8px}' +
        '.v394BreakHead{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}' +
        '.v394BreakHead b{font-size:14.5px;font-weight:900}' +
        '.v394BreakHead span{font-size:12px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v394BreakHead span{color:#AAB3C2}' +
        '.v394BreakIn{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '.v394BreakIn input[type="time"]{min-height:42px;padding:0 7px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:800;width:100px}' +
        '.v394BreakIn em{font-style:normal;font-weight:900}' +
        '.v394AutoCapIn{display:flex;align-items:center;gap:5px;font-size:12.5px;font-weight:800;color:#4B5563}' +
        'html[data-theme="dark"] .v394AutoCapIn{color:#BAC2CF}' +
        '.v394AutoCapIn input{width:62px;min-height:42px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:800;text-align:center}' +
        '.v394BreakBtns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}' +
        '.v394BreakBtns .v381BtnSm{width:100%;min-width:0;margin:0;min-height:44px;font-size:13px!important;line-height:1.3;white-space:normal;word-break:keep-all}' +
        '.v394SaveRow{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:8px}' +
        '.v394SaveRow .v381BtnSm,.v394SaveRow .v381BtnPri{width:100%;margin:0;min-height:46px}' +
        '.v394FullBtn{min-height:38px!important;padding:0 10px!important;border-radius:10px!important;border:1.5px solid rgba(128,128,128,.35)!important;background:transparent;color:inherit;font-weight:900!important;white-space:nowrap}' +
        '.v394FullBtn.on{border-color:#DC2626!important;background:#FEE2E2!important;color:#991B1B!important}' +
        'html[data-theme="dark"] .v394FullBtn.on{background:#3b0a0a!important;color:#fecaca!important}' +
        /* ===== 홍보 글 받은 요청 ===== */
        '.v394ReqInboxBar{display:flex;align-items:center;gap:8px;margin:8px 0 4px;flex-wrap:wrap}' +
        '.v394ReqInboxBtn{min-height:42px;padding:0 14px;border-radius:11px;border:1.5px solid #F59E0B;background:#FFF7D6;color:#7C4A03;font-weight:900}' +
        'html[data-theme="dark"] .v394ReqInboxBtn{background:#4a3506;color:#fde68a;border-color:#B8860B}' +
        '.v394ReqInboxBtn b{font-weight:900}' +
        '.v394ReqInboxHint{font-size:12px;font-weight:700;color:#6B7280;line-height:1.45}' +
        'html[data-theme="dark"] .v394ReqInboxHint{color:#AAB3C2}' +
        '.v394ReqInboxList{display:flex;flex-direction:column;gap:8px;margin:6px 0 8px}' +
        '.v394ReqInboxList[hidden]{display:none!important}' +
        '.v394ReqItem{border:1.5px solid rgba(128,128,128,.26);border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:5px}' +
        '.v394ReqTop{display:flex;align-items:center;gap:8px}' +
        '.v394ReqTop b{flex:1;min-width:0;font-size:14.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v394ReqSt{flex:0 0 auto;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:900;border:1px solid;background:#FEF3C7;color:#92400E;border-color:#F59E0B}' +
        '.v394ReqSt.st-accept,.v394ReqSt.st-accepted,.v394ReqSt.st-approved{background:#DCFCE7;color:#15803D;border-color:#16A34A}' +
        '.v394ReqSt.st-reject,.v394ReqSt.st-rejected{background:#E5E7EB;color:#4B5563;border-color:#9CA3AF}' +
        '.v394ReqMeta{font-size:13px;font-weight:700;color:#4B5563;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v394ReqMeta{color:#BAC2CF}' +
        '.v394ReqActs{display:flex;gap:8px;margin-top:2px}' +
        '.v394ReqActs .v381BtnSm{flex:1 1 0;margin:0;min-height:42px}' +
        '.v394ReqEmpty{padding:14px 12px;border-radius:12px;background:rgba(128,128,128,.07);font-size:13px;font-weight:800;color:#6B7280;text-align:center;line-height:1.5}' +
        '.v394ReqEmpty.err{color:#C81E1E}' +
        '.v394GLine.v394DiscLine b{color:#C2410C}' +
        'html[data-theme="dark"] .v394GLine.v394DiscLine b{color:#fdba74}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { setTimeout(injectCss, 300); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { document.addEventListener('scroll', onDocScroll, true); } catch (e3) { }
  }

  try {
    if (typeof window !== 'undefined') window.jb394 = {
      version: VERSION, injectCss: injectCss, mineHtml: mineHtml, detailHtml: detailHtml,
      act: function () { return false; }, beforeSubmit: beforeSubmit, startFromDetail: startFromDetail,
      openSummary: openSummaryModal, openRuleModal: openRuleModal, checkRuleBottom: checkRuleBottom,
      T394: T394, tr: tr394, uiLang: uiLang394,
      tzLabel: tzLabel, tzOfBooking: tzOfBooking, wallToMs: wallToMs, msText: msText, msHM: msHM,
      ruleBoxHtml: ruleBoxHtml, userTz: userTz, deadlineHtml: deadlineHtml,
      v423: { modifyLabel: modifyLabel423, startModify: function (b) { return startModify423(b || (S && S.detailBk)); }, draft: modifyDraft423 }
    };
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
