/* =====================================================================
   v435 June bee — 172번 메일 [공유] 예약 확인서 + 170번 공항 지오펜스 네이티브 브리지
   ---------------------------------------------------------------------
   172번: 메일 앱에서 [공유] → June bee 로 예약 확인 메일을 보내면
     MainActivity.sharedUrlFromIntent() 가 v279 주소 판독보다 먼저
     window.jbSharedMail.onReceive(text) 로 넘긴다.
     · parse(text) → { isMail, kind:'hotel'|'flight'|'tour'|'cancel'|'travel', subject, platform,
        confirmNo, title, checkIn, checkOut, guest, flightNo, route, freeCancel, cancel, masked, score }
     · S01 차단: "무료취소 / free cancellation" 은 혜택 문구일 뿐 —
        취소 확인서(kind 'cancel')로 오라우팅하지 않는다 (취소 안내 문구를 지운 뒤 취소 마커를 검사)
     · PII 마스킹: 이메일·전화·카드번호·여권번호·게스트 이름 일부를 가린다.
        원문은 저장하지 않는다 (localStorage 저장 0 · 서버 전송 0)
     · 7개 국어(ko/en/ja/zh/th/vi/es) 안내 시트
   170번 글루: 설정 토글 → AndroidBridge.setAirportGeofenceEnabled / enableAirportGeofenceWithPrompt,
     앱 시작 시 조용히 동기화 + 밀린 공유 메일 pollSharedMail(), '필수 권한 한눈에 보기'에 한 줄 추가
   · ES5 · index.html 무증가 — v347-gems v435-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  if (window.jbSharedMail) return;

  var VERSION = 435;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function trim(s) { return String(s == null ? '' : s).replace(/^\s+|\s+$/g, ''); }
  function nowMs() { try { return Date.now(); } catch (e) { return (new Date()).getTime(); } }

  function lang435() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : 'ko';
  }

  /* =====================================================================
     7개 국어 (ko / en / ja / zh / th / vi / es)
     ===================================================================== */
  var T = {
    hotelTitle: { ko: '숙소 예약 확인서예요', en: 'Hotel booking confirmation', ja: 'ホテル予約確認書です', zh: '这是酒店预订确认单', th: 'นี่คือใบยืนยันการจองโรงแรม', vi: 'Đây là xác nhận đặt phòng khách sạn', es: 'Confirmación de reserva de hotel', ru:'Подтверждение бронирования отеля' },
    flightTitle: { ko: '항공권 예약 확인서예요', en: 'Flight booking confirmation', ja: '航空券予約確認書です', zh: '这是机票预订确认单', th: 'นี่คือใบยืนยันการจองเที่ยวบิน', vi: 'Đây là xác nhận đặt vé máy bay', es: 'Confirmación de reserva de vuelo', ru:'Подтверждение бронирования рейса' },
    tourTitle: { ko: '투어 예약 확인서예요', en: 'Tour booking confirmation', ja: 'ツアー予約確認書です', zh: '这是行程预订确认单', th: 'นี่คือใบยืนยันการจองทัวร์', vi: 'Đây là xác nhận đặt tour', es: 'Confirmación de reserva de tour', ru:'Подтверждение бронирования тура' },
    cancelTitle: { ko: '예약이 취소되었대요', en: 'Your booking was cancelled', ja: '予約がキャンセルされました', zh: '您的预订已取消', th: 'การจองของคุณถูกยกเลิกแล้ว', vi: 'Đặt chỗ của bạn đã bị hủy', es: 'Tu reserva fue cancelada', ru:'Ваше бронирование было отменено' },
    travelTitle: { ko: '예약 확인서예요', en: 'Booking confirmation', ja: '予約確認書です', zh: '这是预订确认单', th: 'นี่คือใบยืนยันการจอง', vi: 'Đây là xác nhận đặt chỗ', es: 'Confirmación de reserva', ru:'Подтверждение бронирования' },
    subConfirm: { ko: '예약 확인서', en: 'Booking confirmation', ja: '予約確認書', zh: '预订确认单', th: 'ใบยืนยันการจอง', vi: 'Xác nhận đặt chỗ', es: 'Confirmación de reserva', ru:'Подтверждение бронирования' },
    lblConfirm: { ko: '예약번호', en: 'Booking number', ja: '予約番号', zh: '预订号', th: 'เลขที่การจอง', vi: 'Mã đặt chỗ', es: 'N.º de reserva', ru:'Номер бронирования' },
    lblHotel: { ko: '숙소', en: 'Hotel', ja: '宿泊先', zh: '酒店', th: 'โรงแรม', vi: 'Khách sạn', es: 'Hotel', ru:'Отель' },
    lblFlight: { ko: '항공편', en: 'Flight', ja: 'フライト', zh: '航班', th: 'เที่ยวบิน', vi: 'Chuyến bay', es: 'Vuelo', ru:'Полет' },
    lblTour: { ko: '투어 · 액티비티', en: 'Tour · Activity', ja: 'ツアー・アクティビティ', zh: '行程·体验', th: 'ทัวร์ · กิจกรรม', vi: 'Tour · Hoạt động', es: 'Tour · Actividad', ru:'Тур · Мероприятие' },
    lblBooking: { ko: '예약 내용', en: 'Booking', ja: '予約内容', zh: '预订内容', th: 'รายการจอง', vi: 'Nội dung đặt chỗ', es: 'Reserva', ru:'Бронирование' },
    lblCheckIn: { ko: '체크인', en: 'Check-in', ja: 'チェックイン', zh: '入住', th: 'เช็กอิน', vi: 'Nhận phòng', es: 'Entrada', ru:'Регистрироваться' },
    lblCheckOut: { ko: '체크아웃', en: 'Check-out', ja: 'チェックアウト', zh: '退房', th: 'เช็กเอาต์', vi: 'Trả phòng', es: 'Salida', ru:'Salida' },
    lblUseDate: { ko: '이용일', en: 'Date', ja: '利用日', zh: '使用日期', th: 'วันที่ใช้บริการ', vi: 'Ngày sử dụng', es: 'Fecha de uso', ru:'Дата' },
    lblGuest: { ko: '게스트', en: 'Guest', ja: 'ゲスト', zh: '住客', th: 'ผู้เข้าพัก', vi: 'Khách', es: 'Huésped', ru:'Гость' },
    freeCancel: { ko: '무료취소 가능', en: 'Free cancellation', ja: '無料キャンセル可', zh: '可免费取消', th: 'ยกเลิกได้ฟรี', vi: 'Hủy miễn phí', es: 'Cancelación gratuita', ru:'Бесплатная отмена' },
    copy: { ko: '복사', en: 'Copy', ja: 'コピー', zh: '复制', th: 'คัดลอก', vi: 'Sao chép', es: 'Copiar', ru:'Копировать' },
    copied: { ko: '예약번호를 복사했어요', en: 'Booking number copied', ja: '予約番号をコピーしました', zh: '已复制预订号', th: 'คัดลอกเลขที่การจองแล้ว', vi: 'Đã sao chép mã đặt chỗ', es: 'N.º de reserva copiado', ru:'Номер бронирования скопирован.' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    noConfirm: { ko: '예약번호를 찾지 못했어요 — 원문에서 직접 확인해 주세요', en: 'No booking number found — please check the original mail', ja: '予約番号が見つかりません — 原文でご確認ください', zh: '未找到预订号 — 请在原邮件中确认', th: 'ไม่พบเลขที่การจอง — กรุณาตรวจสอบในอีเมลต้นฉบับ', vi: 'Không tìm thấy mã đặt chỗ — hãy xem trong email gốc', es: 'No se encontró el n.º de reserva: revísalo en el correo original', ru:'Номер бронирования не найден — проверьте исходное письмо.' },
    maskNote: { ko: '개인정보(이메일 · 전화 · 카드번호 · 여권번호)는 가려서 보여요 · 원문은 어디에도 저장하지 않아요', en: 'Personal details (email, phone, card, passport) are hidden · The original mail is never stored', ja: '個人情報（メール・電話・カード番号・パスポート番号）は隠して表示します · 原文はどこにも保存しません', zh: '个人信息（邮箱、电话、卡号、护照号）已隐藏显示 · 原文不会保存在任何地方', th: 'ข้อมูลส่วนตัว (อีเมล เบอร์โทร เลขบัตร เลขพาสปอร์ต) ถูกซ่อนไว้ · ไม่มีการบันทึกข้อความต้นฉบับ', vi: 'Thông tin cá nhân (email, điện thoại, thẻ, hộ chiếu) được ẩn · Không lưu trữ email gốc ở đâu cả', es: 'Los datos personales (correo, teléfono, tarjeta, pasaporte) se muestran ocultos · El correo original nunca se guarda', ru:'Личные данные (электронная почта, телефон, карта, паспорт) скрыты · Исходное письмо никогда не сохраняется.' },
    /* v437 — 항공권 도착 공항·도착 시각 · 공항 도착 알림 연결 */
    lblArrival: { ko: '도착 예정', en: 'Arrival', ja: '到着予定', zh: '到达时间', th: 'เวลาถึง', vi: 'Giờ đến', es: 'Llegada', ru:'Прибытие' },
    lblRoute: { ko: '출발 → 도착', en: 'From → To', ja: '出発 → 到着', zh: '出发 → 到达', th: 'ต้นทาง → ปลายทาง', vi: 'Đi → Đến', es: 'Origen → Destino', ru:'Откуда → Куда' },
    ticketLinked: { ko: '공항 도착 알림에 연결됨 — 도착 공항에서만 알려요', en: 'Linked to airport arrival alerts — alerts only at the arrival airport', ja: '空港到着通知に登録済み — 到着空港でのみ通知します', zh: '已关联机场到达提醒 — 只在到达机场提醒', th: 'เชื่อมกับการแจ้งเตือนถึงสนามบินแล้ว — แจ้งเฉพาะสนามบินปลายทาง', vi: 'Đã liên kết thông báo đến sân bay — chỉ thông báo ở sân bay đến', es: 'Vinculado a los avisos de llegada — avisa solo en el aeropuerto de llegada', ru:'Связано с оповещениями о прибытии в аэропорт — оповещения только в аэропорту прибытия.' },
    permNote: { ko: '공항 도착 택시 도우미는 설정에서 켤 때만 위치 권한을 안내와 함께 물어봐요 · 앱을 켤 때는 묻지 않아요', en: 'The airport arrival taxi helper asks for location permission only when you turn it on in Settings · It never asks at app start', ja: '空港到着タクシーアシストは設定でオンにしたときだけ位置情報の許可を案内と一緒に尋ねます · アプリ起動時には尋ねません', zh: '机场到达打车助手只会在设置中开启时连同说明一起请求定位权限 · 应用启动时不会询问', th: 'ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบินจะขอสิทธิ์ตำแหน่งพร้อมคำอธิบายเฉพาะเมื่อคุณเปิดในตั้งค่า · จะไม่ถามตอนเปิดแอป', vi: 'Trợ lý taxi sân bay chỉ xin quyền vị trí kèm giải thích khi bạn bật trong Cài đặt · Không hỏi khi mở ứng dụng', es: 'El asistente de taxi al llegar al aeropuerto pide permiso de ubicación solo cuando lo activas en Ajustes · Nunca pregunta al abrir la app', ru:'Помощник по прибытию такси в аэропорт запрашивает разрешение на определение местоположения только тогда, когда вы включаете его в настройках · Он никогда не запрашивает разрешение при запуске приложения.' }
  };
  function tr(k, vars) {
    var row = T[k]; var s = row ? (row[lang435()] || row.ko || '') : String(k || '');
    if (vars) { for (var key in vars) { if (Object.prototype.hasOwnProperty.call(vars, key)) s = s.split('{' + key + '}').join(String(vars[key] == null ? '' : vars[key])); } }
    return s;
  }

  function toast(m) {
    var msg = String(m == null ? '' : m).trim(); if (!msg) return false;
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(msg); return true; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(msg); return true; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(msg); return true; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(msg); return true; } } catch (e3) { }
    return false;
  }

  /* =====================================================================
     PII 마스킹 — 이메일 · 전화 · 카드번호 · 여권번호
     ===================================================================== */
  function maskPii(t) {
    var s = String(t == null ? '' : t);
    s = s.replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, function (m) {
      var at = m.indexOf('@'); if (at <= 0) return '[email hidden]';
      var u = m.slice(0, at), d = m.slice(at + 1), dot = d.lastIndexOf('.');
      return u.charAt(0) + '***@' + d.charAt(0) + '***' + (dot >= 0 ? d.slice(dot) : '');
    });
    s = s.replace(/\+\d{1,3}[\s.\-]?(?:\(0\))?[\s.\-]?(?:\d[\s.\-]?){7,13}\d/g, '[phone hidden]');
    s = s.replace(/\b01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}\b/g, '[phone hidden]');
    s = s.replace(/\b(?:\d[ -]?){13,19}\b/g, function (m) {
      var d = m.replace(/[^0-9]/g, '');
      if (d.length < 13 || d.length > 19) return m;
      return '**** **** **** ' + d.slice(-4);
    });
    s = s.replace(/\b[A-Z]{1,2}\d{7,8}\b/g, '[passport hidden]');
    return s;
  }
  function maskName(n) {
    var s = trim(n); if (!s) return '';
    var parts = s.split(/\s+/), out = [], i;
    for (i = 0; i < parts.length; i++) {
      var p = parts[i], L = p.length;
      if (L <= 1) { out.push(p); continue; }
      out.push(p.charAt(0) + new Array(L - 1).join('*') + (L > 2 ? p.charAt(L - 1) : ''));
    }
    return out.join(' ');
  }

  /* =====================================================================
     예약 확인 메일 파싱
     ===================================================================== */
  var DATE_SRC = '(?:\\d{4}\\s*[년./-]\\s*\\d{1,2}\\s*[월./-]\\s*\\d{1,2}\\s*일?|\\d{1,2}\\s*월\\s*\\d{1,2}\\s*일?|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\\.?\\s+\\d{1,2}(?:,?\\s*\\d{4})?|\\d{1,2}\\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\\.?(?:,?\\s*\\d{4})?|\\d{1,2}\\/\\d{1,2}\\/\\d{2,4})';
  var RE_CHECKIN = /(?:체크\s*인|check[\s-]?in|입실(?:\s*(?:일|날짜|시간))?|arrival\s*date)/i;
  var RE_CHECKOUT = /(?:체크\s*아웃|check[\s-]?out|퇴실(?:\s*(?:일|날짜|시간))?|departure\s*date)/i;
  var STOP3 = { THE: 1, AND: 1, FOR: 1, YOU: 1, NOT: 1, ARE: 1, WAS: 1, HAS: 1, ALL: 1, NEW: 1, VIP: 1, PDF: 1, CAN: 1, MAY: 1, SUN: 1, MON: 1, TUE: 1, WED: 1, THU: 1, FRI: 1, SAT: 1, JAN: 1, FEB: 1, MAR: 1, APR: 1, JUN: 1, JUL: 1, AUG: 1, SEP: 1, OCT: 1, NOV: 1, DEC: 1 };

  function dateRe() { try { return new RegExp('(' + DATE_SRC + ')', 'i'); } catch (e) { return null; } }
  function cleanDate(s) { return trim(String(s == null ? '' : s).replace(/^[\s:：\-–—]+/, '').replace(/[\s,;.]+$/, '')); }
  function findDateFor(raw, labelRe) {
    var lines = raw.split('\n');
    for (var i = 0; i < lines.length; i++) {
      var ln = lines[i];
      var lm = labelRe.exec(ln);
      if (!lm) continue;
      var re = dateRe(); if (!re) return '';
      var tail = ln.slice(lm.index + lm[0].length);
      var m = re.exec(tail);
      if (m) return cleanDate(m[1]);
      if (i + 1 < lines.length) {
        var nx = lines[i + 1];
        if (!RE_CHECKIN.test(nx) && !RE_CHECKOUT.test(nx)) {
          m = re.exec(nx);
          if (m) return cleanDate(m[1]);
        }
      }
    }
    return '';
  }
  function findDateRange(raw) {
    try {
      var re = new RegExp('(' + DATE_SRC + ')\\s*(?:~|∼|—|–|부터|-|to)\\s*(' + DATE_SRC + ')', 'i');
      var m = re.exec(raw);
      if (m) {
        var a = cleanDate(m[1]), b = cleanDate(m[2]);
        if (a && b && a !== b) return { from: a, to: b };
      }
    } catch (e) { }
    return null;
  }
  function findConfirmNo(raw) {
    var re = /(?:예약\s*(?:번호|코드|확인\s*번호)|booking\s*(?:number|no\.?|ref(?:erence)?|code|id)|confirmation\s*(?:number|no\.?|code|id)?|reservation\s*(?:number|no\.?|code|id|ref(?:erence)?)|order\s*(?:number|no\.?|id)|e-?ticket\s*(?:number|no\.?)?|PNR|reference\s*(?:number|no\.?)?|확인\s*번호)\s*(?:is)?\s*[:：#]?\s*([A-Za-z0-9][A-Za-z0-9-]{3,19})/gi;
    var m;
    while ((m = re.exec(raw)) !== null) {
      var tok = String(m[1] || '').replace(/[.,;:]+$/, '');
      if (tok.length >= 5 && tok.length <= 20 && /\d/.test(tok) && /^[A-Za-z0-9-]+$/.test(tok)) return tok.toUpperCase();
    }
    return '';
  }
  function findLabeled(raw, re) {
    var m = re.exec(raw);
    if (!m) return '';
    var v = String(m[1] || '').replace(/^[\s:：\-–—]+/, '').replace(/\s+$/, '');
    v = v.split(/\s{2,}/)[0];
    v = v.replace(/\s+(?:e-?mail|phone|tel|mobile|연락처|이메일|전화|check[\s-]?in|check[\s-]?out|체크\s*인|체크\s*아웃|booking|reservation|예약\s*(?:번호|확인)|confirmation|guest|total|amount|address|주소|합계|총액)\s*[:：].*$/i, '');
    v = trim(v);
    if (v.length > 80) v = v.slice(0, 80);
    return v;
  }
  function findHotelLine(raw) {
    var lines = raw.split('\n');
    for (var i = 0; i < lines.length; i++) {
      var ln = trim(lines[i]);
      if (ln.length >= 4 && ln.length <= 60 && /(?:호텔|리조트|hotel|resort|hostel|guesthouse|리버|palace|residence)/i.test(ln) &&
          !/(?:예약|booking|check|체크|취소|cancel|확인|confirmation|http)/i.test(ln)) return ln;
    }
    return '';
  }
  function findTourLine(raw) {
    var lines = raw.split('\n');
    for (var i = 0; i < lines.length; i++) {
      var ln = trim(lines[i]);
      if (ln.length >= 4 && ln.length <= 60 && /(?:투어|액티비티|입장권|크루즈|activity|tour|cruise|admission|show|experience)/i.test(ln) &&
          !/(?:예약|booking|check|체크|취소|cancel|확인|confirmation|http)/i.test(ln)) return ln;
    }
    return '';
  }
  function findFlightRoute(raw) {
    var m = /\b([A-Z]{3})\s*(?:→|->|⇒|➔|–|—|-|to)\s*([A-Z]{3})\b/.exec(raw);
    if (m && !STOP3[m[1]] && !STOP3[m[2]] && m[1] !== m[2]) return m[1] + ' → ' + m[2];
    return '';
  }
  /* v437 — 항공권 확인서에서 출발·도착 공항 코드 (From/To · 출발/도착 라벨 보조) */
  function findAirportCode(raw, re) {
    var m = re.exec(raw);
    if (!m) return '';
    var c = String(m[1] || '').toUpperCase();
    if (!/^[A-Z]{3}$/.test(c) || STOP3[c]) return '';
    return c;
  }
  /* v437 — 도착 예정 시각(ms). 확인서에 도착 일시가 있을 때만 값이 있고 없으면 0 */
  var MONTHS = { jan: 0, feb: 1, mar: 2, apr: 3, may: 4, jun: 5, jul: 6, aug: 7, sep: 8, sept: 8, oct: 9, nov: 10, dec: 11 };
  function parseDateParts(ds) {
    var s = trim(ds);
    if (!s) return null;
    var m = /^(\d{4})\s*[년./-]\s*(\d{1,2})\s*[월./-]\s*(\d{1,2})/.exec(s);
    if (m) return { y: Number(m[1]), m: Number(m[2]) - 1, d: Number(m[3]) };
    m = /^(\d{1,2})\s*월\s*(\d{1,2})\s*일?/.exec(s);
    if (m) return { y: 0, m: Number(m[1]) - 1, d: Number(m[2]) };
    m = /^(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:,?\s*(\d{4}))?/i.exec(s);
    if (m && MONTHS[m[1].toLowerCase()] !== undefined) return { y: m[3] ? Number(m[3]) : 0, m: MONTHS[m[1].toLowerCase()], d: Number(m[2]) };
    m = /^(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?(?:,?\s*(\d{4}))?/i.exec(s);
    if (m && MONTHS[m[2].toLowerCase()] !== undefined) return { y: m[3] ? Number(m[3]) : 0, m: MONTHS[m[2].toLowerCase()], d: Number(m[1]) };
    m = /^(\d{1,2})\/(\d{1,2})\/(\d{2,4})/.exec(s);
    if (m) { var yy = Number(m[3]); if (yy < 100) yy += 2000; return { y: yy, m: Number(m[1]) - 1, d: Number(m[2]) }; }
    return null;
  }
  function parseTimeParts(ts) {
    var m = /(\d{1,2}):(\d{2})\s*(am|pm)?/i.exec(String(ts || ''));
    if (!m) return null;
    var hh = Number(m[1]), mm = Number(m[2]), ap = m[3] ? m[3].toLowerCase() : '';
    if (ap === 'pm' && hh < 12) hh += 12;
    if (ap === 'am' && hh === 12) hh = 0;
    if (hh > 23 || mm > 59) return null;
    return { h: hh, m: mm };
  }
  function partsToMs(dp, tp, fallbackYear) {
    if (!dp || !tp) return 0;
    var y = dp.y || fallbackYear || (new Date()).getFullYear();
    var dt = new Date(y, dp.m, dp.d, tp.h, tp.m, 0, 0);
    var v = dt.getTime();
    return isFinite(v) ? v : 0;
  }
  function findArrivalMs(raw, fallbackDateStr) {
    var lines = raw.split('\n');
    var labelRe = /(?:arriv(?:al|es|ing)?|도착|到着|到达|ถึง|đến|llegada?)/i;
    var dRe = dateRe(); if (!dRe) return 0;
    var timeRe = /(\d{1,2}:\d{2}\s*(?:am|pm)?)/i;
    var fb = parseDateParts(fallbackDateStr || '');
    var fbYear = fb && fb.y ? fb.y : (new Date()).getFullYear();
    if (fb && !fb.y) fb.y = fbYear;
    for (var i = 0; i < lines.length; i++) {
      var ln = lines[i];
      if (!labelRe.test(ln)) continue;
      if (/(?:departure|출발|出発|出发)\s*[:：]?\s*$/i.test(trim(ln))) continue;
      var dm = dRe.exec(ln);
      var tm = timeRe.exec(ln);
      if (dm && tm) {
        var ms1 = partsToMs(parseDateParts(dm[1]), parseTimeParts(tm[1]), fbYear);
        if (ms1 > 0) return ms1;
      }
      if (tm && !dm && fb) {
        var ms2 = partsToMs(fb, parseTimeParts(tm[1]), fbYear);
        if (ms2 > 0) return ms2;
      }
      if (dm && !tm && i + 1 < lines.length) {
        var tm2 = timeRe.exec(lines[i + 1]);
        if (tm2) {
          var ms3 = partsToMs(parseDateParts(dm[1]), parseTimeParts(tm2[1]), fbYear);
          if (ms3 > 0) return ms3;
        }
      }
    }
    /* "09:20 – 13:20" 처럼 한 줄에 두 시각이 있으면 뒤의 시각이 도착 */
    var tt = /(\d{1,2}:\d{2}\s*(?:am|pm)?)\s*(?:→|->|⇒|–|—|-|~|to)\s*(\d{1,2}:\d{2}\s*(?:am|pm)?)/i.exec(raw);
    if (tt && fb) {
      var ms4 = partsToMs(fb, parseTimeParts(tt[2]), fbYear);
      if (ms4 > 0) return ms4;
    }
    return 0;
  }
  function findFlightNo(raw) {
    var m = /(?:flight|항공편|편명|flight\s*no\.?|flight\s*number)\s*[:：#]?\s*([A-Z0-9]{2})[\s-]?(\d{1,4})\b/i.exec(raw);
    if (m) return (m[1] + m[2]).toUpperCase();
    var m2 = /\b([A-Z]{2})\s?(\d{2,4})\b/.exec(raw);
    if (m2 && /\d/.test(m2[2])) return (m2[1] + m2[2]).toUpperCase();
    return '';
  }
  var BRANDS = [
    { re: /agoda/i, name: 'Agoda' },
    { re: /trip\.com|tripcom/i, name: 'Trip.com' },
    { re: /booking\.com/i, name: 'Booking.com' },
    { re: /klook/i, name: 'Klook' },
    { re: /kkday/i, name: 'KKday' },
    { re: /expedia/i, name: 'Expedia' },
    { re: /hotels\.com/i, name: 'Hotels.com' },
    { re: /airbnb/i, name: 'Airbnb' },
    { re: /airasia/i, name: 'AirAsia' },
    { re: /vietjet/i, name: 'VietJet Air' },
    { re: /thai\s*airways|การบินไทย/i, name: 'Thai Airways' },
    { re: /korean\s*air|대한항공/i, name: 'Korean Air' },
    { re: /asiana|아시아나/i, name: 'Asiana Airlines' },
    { re: /jeju\s*air|제주항공/i, name: 'Jeju Air' },
    { re: /jin\s*air|진에어/i, name: 'Jin Air' },
    { re: /t'?way|티웨이/i, name: "T'way Air" },
    { re: /12go/i, name: '12Go' },
    { re: /getyourguide/i, name: 'GetYourGuide' },
    { re: /viator/i, name: 'Viator' },
    { re: /yanolja|야놀자/i, name: 'Yanolja' },
    { re: /myrealtrip|마이리얼트립/i, name: 'MyRealTrip' }
  ];
  function detectPlatform(raw) {
    for (var i = 0; i < BRANDS.length; i++) { if (BRANDS[i].re.test(raw)) return BRANDS[i].name; }
    return '';
  }
  function countRe(raw, re) {
    var m = raw.match(re);
    return m ? m.length : 0;
  }
  function neutralForCancel(raw) {
    /* S01: 혜택·규정 문구의 "취소" 를 먼저 지운다 — "무료취소" 가 취소 확인서로 오라우팅되지 않게 */
    return String(raw || '')
      .replace(/무료\s*취소/g, ' ')
      .replace(/free\s+cancell?ation/gi, ' ')
      .replace(/취소\s*(?:규정|정책|수수료|가능\s*(?:여부|시간|기한)?|불가|기한|마감|조건|안내)/g, ' ')
      .replace(/cancell?ation\s*(?:policy|policies|fee|fees|terms|window|deadline|allowed)/gi, ' ')
      .replace(/non[-\s]?refundable/gi, ' ');
  }
  function isCancelMail(neutral) {
    if (/(?:예약|부킹|숙박|항공권?|티켓|투어|booking|reservation|itinerary|order|flight|hotel)[^\n]{0,24}(?:취소\s*(?:가|이|로)?\s*(?:완료|되었|됐|처리|확인)|cancell?ed|cancell?ation\s*(?:confirm|complete))/i.test(neutral)) return true;
    if (/취소\s*(?:가|이)\s*완료|취소\s*되었습니다|취소\s*처리\s*완료|예약\s*취소\s*확인|has been cancell?ed|successfully cancell?ed|booking cancell?ed|reservation cancell?ed|cancell?ation confirmed/i.test(neutral)) return true;
    return false;
  }
  function firstMeaningfulLine(raw) {
    var lines = raw.split('\n');
    for (var i = 0; i < lines.length; i++) {
      var ln = trim(lines[i]);
      if (ln.length >= 4 && ln.length <= 70 && !/^https?:\/\//i.test(ln) && !/^(?:agoda|booking\.com|trip\.com|klook|kkday)$/i.test(ln)) return ln;
    }
    return '';
  }
  function defaultKind(platform) {
    if (/Agoda|Booking\.com|Hotels\.com|Airbnb|Trip\.com|Expedia/.test(platform)) return 'hotel';
    if (/Air|Airways|AirAsia|VietJet/.test(platform)) return 'flight';
    return 'travel';
  }

  function parse(text) {
    var raw = String(text == null ? '' : text).replace(/\r\n?/g, '\n').replace(/\u00a0/g, ' ');
    var masked = maskPii(raw);
    var platform = detectPlatform(raw);
    var benefit = /무료\s*취소|free\s+cancell?ation/i.test(raw);
    var cancelHit = isCancelMail(neutralForCancel(raw));

    var confirmNo = findConfirmNo(raw);
    var range = findDateRange(raw);
    var checkIn = findDateFor(raw, RE_CHECKIN); if (!checkIn && range) checkIn = range.from;
    var checkOut = findDateFor(raw, RE_CHECKOUT); if (!checkOut && range) checkOut = range.to;
    var route = findFlightRoute(raw);
    var flightNo = findFlightNo(raw);
    /* v437 — 출발·도착 공항 코드 · 도착 예정 시각 (지오펜스 필터용) */
    var depCode = '', arrCode = '';
    if (route) { var rparts = route.split(' → '); depCode = rparts[0] || ''; arrCode = rparts[1] || ''; }
    if (!depCode) depCode = findAirportCode(raw, /(?:from|출발\s*공항|출발지|departure(?:\s*airport)?|origin)\s*[:：]\s*([A-Z]{3})\b/i);
    if (!arrCode) arrCode = findAirportCode(raw, /(?:\bto\b|\barrival\s*airport\b|도착\s*공항|도착지|destination)\s*[:：]?\s*([A-Z]{3})\b/i);
    if (depCode === arrCode) { depCode = ''; arrCode = ''; }
    var guestRaw = findLabeled(raw, /(?:예약자|예약\s*이름|게스트(?:\s*이름)?|성함|이름|guest(?:\s*name)?|traveller|traveler|lead\s*guest|booked\s*by|passenger(?:\s*name)?)\s*[:：]\s*([^\n]{1,50})/i);
    var guest = guestRaw ? maskName(guestRaw) : '';
    var hotelName = findLabeled(raw, /(?:호텔(?:명)?|숙소(?:명)?|숙박처|hotel(?:\s*name)?|property(?:\s*name)?|accommodation)\s*[:：]\s*([^\n]{2,80})/i);
    if (!hotelName) hotelName = findHotelLine(raw);
    var tourName = findLabeled(raw, /(?:투어(?:명)?|액티비티(?:명)?|상품명?|tour(?:\s*name)?|activity|experience|admission)\s*[:：]\s*([^\n]{2,80})/i);
    if (!tourName) tourName = findTourLine(raw);

    var hs = countRe(raw, /호텔|숙소|숙박|객실|리조트|hotel|resort|hostel|guesthouse|accommodation|check[\s-]?in|check[\s-]?out|nights?|room\s*type/gi);
    var fs = countRe(raw, /항공편|항공권|탑승권|탑승|boarding|flight|airline|gate|terminal|게이트|탑승구|departure|arrival|e-?ticket|passenger/gi);
    var ts = countRe(raw, /투어|액티비티|입장권|체험|activity|tour|admission|experience|getyourguide|viator|ticket/gi);
    if (flightNo) fs += 2;
    if (route) fs += 2;

    var subject = 'travel';
    if (fs >= 2 && fs >= hs && fs >= ts) subject = 'flight';
    else if (ts >= 1 && ts >= hs) subject = 'tour';
    else if (hs >= 1) subject = 'hotel';
    else if (flightNo || route) subject = 'flight';
    else if (tourName) subject = 'tour';
    else if (hotelName) subject = 'hotel';
    else subject = defaultKind(platform);
    if (subject === 'flight' && !checkIn) {
      checkIn = findDateFor(raw, /(?:departure|출발\s*(?:일|날짜|시간)?|탑승일|flight\s*date|date|날짜)/i);
    }

    var arrTime = 0;
    if ((subject === 'flight' || flightNo) && !cancelHit) {
      try { arrTime = findArrivalMs(raw, checkIn); } catch (eAT) { arrTime = 0; }
    }

    var kind = cancelHit ? 'cancel' : subject;
    var title = '';
    if (subject === 'flight') {
      title = (route || '') + (route && flightNo ? ' · ' : '') + (flightNo || '');
      if (!title) title = firstMeaningfulLine(raw);
    } else if (subject === 'hotel') {
      title = hotelName || tourName || firstMeaningfulLine(raw);
    } else if (subject === 'tour') {
      title = tourName || hotelName || firstMeaningfulLine(raw);
    } else {
      title = hotelName || tourName || ((route || '') + (route && flightNo ? ' · ' : '') + (flightNo || '')) || firstMeaningfulLine(raw);
    }

    var strongWordHit = /예약번호|예약\s*번호|예약\s*확인|예약이\s*확정|예약이\s*완료|체크\s*인|체크\s*아웃|무료\s*취소|탑승권|confirmation|itinerary|booking\s*(?:number|confirmation|confirmed)|reservation\s*(?:number|confirmed)|check[\s-]?in|check[\s-]?out|e-?ticket|voucher|바우처/i.test(raw);
    var score = 0;
    if (platform) score += 1;
    if (confirmNo) score += 3;
    if (checkIn) score += 2;
    if (checkOut) score += 1;
    if (flightNo) score += 2;
    if (route) score += 2;
    if (hotelName && subject === 'hotel') score += 2;
    if (tourName && subject === 'tour') score += 2;
    if (strongWordHit) score += 1;
    if (benefit) score += 1;
    var isMail = score >= 3;

    return {
      isMail: isMail, version: VERSION, kind: kind, subject: subject, platform: platform, confirmNo: confirmNo,
      title: title, checkIn: checkIn, checkOut: checkOut, guest: guest, flightNo: flightNo, route: route,
      depCode: depCode, arrCode: arrCode, arrTime: arrTime,
      freeCancel: benefit, cancel: cancelHit, masked: masked, score: score
    };
  }

  /* =====================================================================
     스타일 · 시트 DOM
     ===================================================================== */
  function css435() {
    var s = '';
    s += '#v435SmWrap{position:fixed;left:0;right:0;top:0;bottom:0;z-index:2147482100;display:flex;align-items:flex-end;justify-content:center;background:rgba(8,10,16,.44);-webkit-tap-highlight-color:transparent;padding:0 0 env(safe-area-inset-bottom,0px)}' +
         '#v435SmWrap[hidden]{display:none !important}' +
         '#v435SmSheet{width:100%;max-width:460px;max-height:88dvh;overflow:auto;background:var(--card,#fff);color:var(--ink,#16181D);border-radius:24px 24px 0 0;box-shadow:0 -12px 40px rgba(8,12,22,.28);padding:10px 16px 16px;box-sizing:border-box;font-family:inherit;animation:v435SmUp .22s cubic-bezier(.22,.72,.2,1) both}' +
         'html[data-theme="dark"] #v435SmSheet{background:#171D29;border-top:1.5px solid #2B3446}' +
         '@keyframes v435SmUp{from{transform:translateY(28px);opacity:.4}to{transform:translateY(0);opacity:1}}' +
         '@media (prefers-reduced-motion: reduce){#v435SmSheet{animation:none}}' +
         '#v435SmSheet .v435SmHandle{width:38px;height:4px;border-radius:999px;background:var(--line,#E5E7EB);margin:0 auto 10px}' +
         '#v435SmSheet .v435SmHead{display:flex;align-items:center;gap:10px}' +
         '#v435SmSheet .v435SmIco{flex:0 0 auto;width:40px;height:40px;border-radius:13px;background:linear-gradient(135deg,#FFE08A,#F5B301);display:flex;align-items:center;justify-content:center}' +
         '#v435SmSheet .v435SmIco svg{width:24px;height:24px;display:block}' +
         '#v435SmSheet .v435SmHt{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
         '#v435SmSheet #v435SmTitle{margin:0;font-size:17px;font-weight:900;line-height:1.25;letter-spacing:-.3px;color:var(--ink,#16181D);word-break:keep-all}' +
         '#v435SmSheet #v435SmSub{font-size:11.5px;font-weight:800;color:var(--sub,#6F7278);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v435SmSheet .v435SmIconBtn{flex:0 0 auto;width:34px;height:34px;border-radius:999px;border:1.5px solid var(--line,#E5E7EB);background:var(--bg,#FBF6EC);color:var(--ink,#16181D);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;line-height:1;display:flex;align-items:center;justify-content:center;padding:0}' +
         'html[data-theme="dark"] #v435SmSheet .v435SmIconBtn{background:#1E2533;border-color:#33405A;color:#F4F6FA}' +
         '#v435SmBody{margin:12px 0 0}' +
         '#v435SmBody .v435SmRow{display:flex;align-items:flex-start;gap:10px;padding:10px 11px;margin:0 0 7px;border-radius:14px;border:1.5px solid var(--line,#E5E7EB);background:var(--bg,#FBF6EC)}' +
         'html[data-theme="dark"] #v435SmBody .v435SmRow{background:#1E2533;border-color:#33405A}' +
         '#v435SmBody .v435SmRowKey{border-color:#F5B301;background:#FFFDF5}' +
         'html[data-theme="dark"] #v435SmBody .v435SmRowKey{background:#241F10;border-color:#B28A12}' +
         '#v435SmBody .v435SmLbl{flex:0 0 92px;font-size:11.5px;font-weight:900;color:var(--sub,#6F7278);line-height:1.45}' +
         '#v435SmBody .v435SmVal{flex:1 1 auto;min-width:0;font-size:13.5px;font-weight:900;line-height:1.4;color:var(--ink,#16181D);word-break:break-word;display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
         '#v435SmBody .v435SmVal b{font-size:16px;letter-spacing:.4px;word-break:break-all}' +
         '#v435SmBody .v435SmCopy{flex:0 0 auto;min-height:32px;border-radius:10px;border:1.5px solid var(--line,#E5E7EB);background:var(--card,#fff);color:var(--ink,#16181D);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;padding:0 10px}' +
         'html[data-theme="dark"] #v435SmBody .v435SmCopy{background:#171D29;border-color:#33405A;color:#F4F6FA}' +
         '#v435SmBody .v435SmChip{display:inline-flex;align-items:center;min-height:30px;padding:0 12px;margin:0 0 8px;border-radius:999px;background:rgba(22,163,74,.14);color:#15803d;font-size:12px;font-weight:900;border:1.5px solid rgba(22,163,74,.35)}' +
         '#v435SmBody .v435SmLink{margin:0 0 8px;padding:9px 11px;border-radius:14px;border:1.5px solid rgba(37,99,235,.4);background:rgba(37,99,235,.08);color:#1D4ED8;font-size:11.5px;font-weight:900;line-height:1.45;word-break:keep-all}' +
         'html[data-theme="dark"] #v435SmBody .v435SmLink{color:#93C5FD;border-color:rgba(147,197,253,.4)}' +
         'html[data-theme="dark"] #v435SmBody .v435SmChip{color:#7CE2A3;border-color:rgba(124,226,163,.4)}' +
         '#v435SmBody .v435SmWarn{margin:0 0 8px;padding:10px 11px;border-radius:14px;border:1.5px dashed var(--line,#E5E7EB);background:var(--bg,#FBF6EC);font-size:12px;font-weight:800;line-height:1.45;color:var(--sub,#6F7278);word-break:keep-all}' +
         '#v435SmBody .v435SmNote{margin:6px 2px 0;font-size:10.5px;font-weight:700;line-height:1.45;color:var(--sub,#6F7278);word-break:keep-all}' +
         '#v435SmSheet .v435SmFoot{display:flex;gap:8px;margin-top:12px}' +
         '#v435SmSheet .v435SmClose{flex:1 1 auto;min-height:44px;border-radius:13px;border:1.5px solid #1F2937;background:#1F2937;color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] #v435SmSheet .v435SmClose{background:#F4F6FA;color:#111827;border-color:#F4F6FA}';
    return s;
  }
  function ensureCss() {
    try {
      if (el('v435SmCss')) return;
      var st = document.createElement('style'); st.id = 'v435SmCss'; st.textContent = css435();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  var SVG_MAIL = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="#2B1D00" d="M5 5.5h14c1.1 0 2 .9 2 2v9c0 1.1-.9 2-2 2H5c-1.1 0-2-.9-2-2v-9c0-1.1.9-2 2-2Zm0 2v.3l7 4.2 7-4.2v-.3H5Zm14 2.6-6.5 3.9c-.3.2-.7.2-1 0L5 10.1v6.4h14v-6.4Z"/><path fill="#2B1D00" d="m15.8 14.2 1.7 1.7 3.1-3.2-1.4-1.4-1.7 1.8-.5-.5-1.2 1.2.0 1.4Z"/></svg>';

  function ensureDom() {
    try {
      if (el('v435SmWrap')) return true;
      var w = document.createElement('div');
      w.id = 'v435SmWrap'; w.hidden = true;
      w.innerHTML = '<div id="v435SmSheet" role="dialog" aria-modal="true" aria-labelledby="v435SmTitle">' +
        '<div class="v435SmHandle" aria-hidden="true"></div>' +
        '<div class="v435SmHead">' +
          '<span class="v435SmIco" aria-hidden="true">' + SVG_MAIL + '</span>' +
          '<div class="v435SmHt"><b id="v435SmTitle"></b><span id="v435SmSub"></span></div>' +
          '<button type="button" class="v435SmIconBtn" id="v435SmX">✕</button>' +
        '</div>' +
        '<div id="v435SmBody"></div>' +
        '<div class="v435SmFoot"><button type="button" class="v435SmClose" id="v435SmClose"></button></div>' +
      '</div>';
      (document.body || document.documentElement).appendChild(w);
      w.addEventListener('click', function (ev) { if (ev && ev.target === w) closeSheet(); });
      var x = el('v435SmX'); if (x) x.addEventListener('click', closeSheet);
      var cl = el('v435SmClose'); if (cl) cl.addEventListener('click', closeSheet);
      return true;
    } catch (e) { return false; }
  }

  var lastResult = null;
  function titleLabel(subject) {
    if (subject === 'flight') return tr('lblFlight');
    if (subject === 'tour') return tr('lblTour');
    if (subject === 'hotel') return tr('lblHotel');
    return tr('lblBooking');
  }
  function kindTitle(kind) {
    if (kind === 'cancel') return tr('cancelTitle');
    if (kind === 'flight') return tr('flightTitle');
    if (kind === 'tour') return tr('tourTitle');
    if (kind === 'hotel') return tr('hotelTitle');
    return tr('travelTitle');
  }
  function paintSheet(p) {
    var ttl = el('v435SmTitle'), sub = el('v435SmSub'), body = el('v435SmBody');
    if (ttl) ttl.textContent = kindTitle(p.kind);
    if (sub) sub.textContent = p.platform ? (p.platform + ' · ' + tr('subConfirm')) : tr('subConfirm');
    var cl = el('v435SmClose'); if (cl) cl.textContent = tr('close');
    var x = el('v435SmX'); if (x) { x.setAttribute('aria-label', tr('close')); x.title = tr('close'); }
    if (!body) return;
    function row(lbl, val, cls) {
      if (!val) return '';
      return '<div class="v435SmRow' + (cls ? ' ' + cls : '') + '"><span class="v435SmLbl">' + esc(lbl) + '</span><span class="v435SmVal">' + esc(val) + '</span></div>';
    }
    var h = '';
    if (p.confirmNo) {
      h += '<div class="v435SmRow v435SmRowKey"><span class="v435SmLbl">' + esc(tr('lblConfirm')) + '</span>' +
           '<span class="v435SmVal"><b id="v435SmNo">' + esc(p.confirmNo) + '</b>' +
           '<button type="button" class="v435SmCopy" id="v435SmCopyBtn">' + esc(tr('copy')) + '</button></span></div>';
    } else {
      h += '<p class="v435SmWarn">' + esc(tr('noConfirm')) + '</p>';
    }
    if (p.kind === 'flight') {
      if (p.title) h += row(tr('lblFlight'), p.title);
    } else if (p.title) {
      h += row(titleLabel(p.subject), p.title);
    }
    if (p.checkIn) h += row(p.subject === 'tour' ? tr('lblUseDate') : tr('lblCheckIn'), p.checkIn);
    if (p.checkOut) h += row(tr('lblCheckOut'), p.checkOut);
    if (p.guest) h += row(tr('lblGuest'), p.guest);
    if (p.kind === 'flight' && p.depCode && p.arrCode) h += row(tr('lblRoute'), p.depCode + ' → ' + p.arrCode);
    if (p.kind === 'flight' && p.arrTime) h += row(tr('lblArrival'), fmtArrival(p.arrTime));
    if (p.kind === 'flight' && p.ticketLinked) h += '<div class="v435SmLink" id="v435SmTicketLink" data-v435-ticket="1">' + esc(tr('ticketLinked')) + '</div>';
    if (p.freeCancel) h += '<div class="v435SmChip" data-v435-fc="1">' + esc(tr('freeCancel')) + '</div>';
    h += '<p class="v435SmNote">' + esc(tr('maskNote')) + '</p>';
    body.innerHTML = h;
    var cp = el('v435SmCopyBtn'); if (cp) cp.addEventListener('click', copyConfirm);
  }
  function openSheet(p) {
    ensureCss(); ensureDom();
    paintSheet(p);
    var w = el('v435SmWrap'); if (!w) return false;
    w.hidden = false;
    try { document.body.classList.add('v435SmOpen'); } catch (e0) { }
    try { var x = el('v435SmX'); if (x && x.focus) x.focus(); } catch (e1) { }
    return true;
  }
  function closeSheet() {
    var w = el('v435SmWrap');
    var was = !!(w && !w.hidden);
    if (w) w.hidden = true;
    try { document.body.classList.remove('v435SmOpen'); } catch (e0) { }
    return was;
  }
  function isSheetOpen() { var w = el('v435SmWrap'); return !!(w && !w.hidden); }
  function copyText(txt) {
    var t = String(txt == null ? '' : txt);
    if (!t) return false;
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(t); return true; } } catch (e0) { }
    try {
      var ta = document.createElement('textarea');
      ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.left = '-9999px';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
      return true;
    } catch (e1) { return false; }
  }
  function copyConfirm() {
    var p = lastResult; if (!p || !p.confirmNo) return false;
    var ok = copyText(p.confirmNo);
    if (ok) toast(tr('copied'));
    return ok;
  }

  /* =====================================================================
     진입점 — Android MainActivity.sharedUrlFromIntent() → window.jbSharedMail.onReceive(text)
     ===================================================================== */
  function fmtArrival(ms) {
    try {
      var d = new Date(Number(ms)); if (!isFinite(d.getTime())) return '';
      function p2(n) { return (n < 10 ? '0' : '') + n; }
      return d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate()) + ' ' + p2(d.getHours()) + ':' + p2(d.getMinutes());
    } catch (e) { return ''; }
  }
  /* v437 — 항공권 확인서의 출발·도착 공항·도착 시각을 공항 지오펜스 필터(jb437_flights_v1)에 연결 (PII 없음) */
  function linkFlightTicket(p) {
    p.ticketLinked = false;
    try {
      if (!p || p.kind !== 'flight' || p.cancel) return false;
      if (!p.depCode || !p.arrCode || !p.arrTime || p.depCode === p.arrCode) return false;
      if (!window.jbAirportTaxi || typeof window.jbAirportTaxi.addTicket !== 'function') return false;
      var r = window.jbAirportTaxi.addTicket({ dep: p.depCode, arr: p.arrCode, arrTime: p.arrTime, src: 'mail' });
      p.ticketLinked = !!(r && r.ok);
      return p.ticketLinked;
    } catch (e) { return false; }
  }

  function onReceive(text) {
    var p;
    try { p = parse(text); } catch (e) { return { ok: false, reason: 'error' }; }
    if (!p || !p.isMail) return { ok: false, reason: 'not_confirmation' };
    try { linkFlightTicket(p); } catch (eL) { }
    lastResult = p;
    try { openSheet(p); } catch (e2) { }
    try { window.__v435LastMail = { kind: p.kind, subject: p.subject, platform: p.platform, depCode: p.depCode, arrCode: p.arrCode, arrTime: p.arrTime, at: nowMs() }; } catch (e3) { }
    return { ok: true, shown: true, kind: p.kind, subject: p.subject, platform: p.platform, confirmNo: !!p.confirmNo, freeCancel: !!p.freeCancel, cancel: !!p.cancel, depCode: p.depCode, arrCode: p.arrCode, arrTime: p.arrTime, ticketLinked: !!p.ticketLinked };
  }

  /* =====================================================================
     170번 글루 — 공항 도착 택시 도우미 토글 ↔ Android GeofencingClient
     ===================================================================== */
  function bridge435() { try { return window.AndroidBridge || null; } catch (e) { return null; } }
  function syncGeofenceNativeSilent() {
    try {
      var B = bridge435(); if (!B || typeof B.setAirportGeofenceEnabled !== 'function') return false;
      var on = true;
      try { if (window.jbAirportTaxi && typeof window.jbAirportTaxi.isEnabled === 'function') on = !!window.jbAirportTaxi.isEnabled(); } catch (e0) { }
      B.setAirportGeofenceEnabled(on);
      return true;
    } catch (e) { return false; }
  }
  /* v433-airport-taxi.js setEnabled() 가 토글 변화를 알려 준다 — 켤 때만 안내+권한 요청, 끄면 해제 */
  window.jb435GeofenceToggle = function (on) {
    try {
      var B = bridge435(); if (!B) return false;
      if (on) {
        if (typeof B.enableAirportGeofenceWithPrompt === 'function') { B.enableAirportGeofenceWithPrompt(); return true; }
        if (typeof B.setAirportGeofenceEnabled === 'function') { B.setAirportGeofenceEnabled(true); return true; }
      } else if (typeof B.setAirportGeofenceEnabled === 'function') {
        B.setAirportGeofenceEnabled(false);
        return true;
      }
    } catch (e) { }
    return false;
  };
  function pollSharedMailFromNative() {
    try {
      var B = bridge435(); if (!B || typeof B.pollSharedMail !== 'function') return false;
      var t = B.pollSharedMail();
      if (t) { onReceive(String(t)); return true; }
    } catch (e) { }
    return false;
  }

  /* '필수 권한 한눈에 보기' 안내에 공항 도착 택시 도우미 위치 권한 한 줄 추가 (v372 시트 다시 그려질 때마다 보장) */
  var permObs = null;
  function paintPermNote() {
    try {
      var sheet = el('v372PermSheet'); if (!sheet || sheet.hidden) return false;
      var card = el('v372PermCard'); if (!card) return false;
      var note = el('v435PermNote');
      if (!note) {
        note = document.createElement('p'); note.id = 'v435PermNote';
        note.setAttribute('data-v435-perm', '1');
        note.style.cssText = 'margin:2px 2px 8px;font-size:10.5px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all';
        var foot = card.querySelector ? card.querySelector('.v372permFoot') : null;
        if (foot && foot.parentNode) foot.parentNode.insertBefore(note, foot); else card.appendChild(note);
      }
      note.textContent = tr('permNote');
      if (!permObs && typeof MutationObserver !== 'undefined') {
        permObs = new MutationObserver(function () { try { paintPermNote(); } catch (e0) { } });
        permObs.observe(card, { childList: true });
      }
      return true;
    } catch (e) { return false; }
  }
  function watchPermSheet() {
    try {
      document.addEventListener('click', function (ev) {
        try {
          var n = ev && ev.target, d = 0, hit = false;
          while (n && d < 6) { if (n.id === 'v372PermBtn') { hit = true; break; } n = n.parentNode; d++; }
          setTimeout(function () { try { if (hit || (el('v372PermSheet') && !el('v372PermSheet').hidden)) paintPermNote(); } catch (e0) { } }, 90);
        } catch (eC) { }
      }, true);
      setTimeout(function () { try { paintPermNote(); } catch (e1) { } }, 800);
    } catch (e) { }
  }

  function init() {
    try { ensureCss(); } catch (e0) { }
    try { ensureDom(); } catch (e1) { }
    try { watchPermSheet(); } catch (e2) { }
    try { syncGeofenceNativeSilent(); } catch (e3) { }
    try { pollSharedMailFromNative(); } catch (e4) { }
    try {
      document.addEventListener('keydown', function (ev) {
        if (!ev || !(ev.key === 'Escape' || ev.keyCode === 27)) return;
        if (isSheetOpen()) closeSheet();
      });
    } catch (e5) { }
    try {
      document.addEventListener('change', function (ev) {
        try {
          if (ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(function () { try { if (isSheetOpen() && lastResult) paintSheet(lastResult); paintPermNote(); } catch (eD) { } }, 420);
        } catch (eE) { }
      }, true);
    } catch (e6) { }
    try { setTimeout(function () { try { syncGeofenceNativeSilent(); pollSharedMailFromNative(); } catch (eS) { } }, 900); } catch (eS1) { }
  }

  window.jbSharedMail = {
    version: VERSION,
    onReceive: onReceive,
    parse: parse,
    isConfirmationMail: function (t) { try { return !!parse(t).isMail; } catch (e) { return false; } },
    maskPii: maskPii,
    close: closeSheet,
    isOpen: isSheetOpen,
    last: function () { return lastResult; },
    refresh: function () { ensureCss(); ensureDom(); paintPermNote(); syncGeofenceNativeSilent(); pollSharedMailFromNative(); return true; }
  };
  window.jb435SharedMail = window.jbSharedMail;

  if (document.readyState === 'loading') { try { document.addEventListener('DOMContentLoaded', init); } catch (eR) { } }
  else { init(); }
})();
