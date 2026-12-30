/* =====================================================================
   June bee — AI 대화 자동예약 라우터 (v383 통합 준비용 독립 모듈 · 실앱 무변경)
   파일: work/auto-booking-router/auto-booking-router.js
   실행: 브라우저 <script> → window.JBAutoBookingRouter
         테스트 quickjs/Node → module.exports (UMD)
   요약:
     · 유저 음성/텍스트 문장(한국어 우선 + 영어 기본)을 0원 규칙 기반으로 해석 →
         intent: 'local_booking' | 'klook_search' | 'free_board_qr'
         conditions: date · time · partySize · region · section · sortBy
     · 공식 제휴사(오너 모드, GET /shops · GET /shops/:id/schedule — v378 실서버 형식):
         nearest(위·경도 Haversine) / cheapest(KRW 환산 최저가) / soonest(가장 이른 잔여>0 슬롯) / rating
         → TOP 3 · 1등 자동 추천 → 컨펌 카드 + POST /bookings 페이로드
     · 클룩(Klook AID 150406) 원터치 반자동 버튼:
         https://www.klook.com/ko/search/result/?query=...&aid=150406
         openMode: 'in_app_custom_tab' · autoTranslate: false (우리 앱 안에서 완료 · 자동 번역 OFF)
     · 무료 홍보 게시판(비제휴 일반 업체):
         "공식 제휴사가 아니라 직접 예약하셔야 합니다." + 디지털 명함 QR 액션 객체
   제약:
     · 라이브 앱(origin/main · Cloudflare Pages · Drive APK · 워커 june-bee-ai) 변경 0
     · 외부 유료 API 0 · 서버 호출은 ctx.fetchJson 으로 주입(순수 조합 가능)
   ===================================================================== */
(function (root, factory) {
  'use strict';
  var api = factory();
  if (typeof module === 'object' && module && module.exports) module.exports = api;
  try { if (root) root.JBAutoBookingRouter = api; } catch (e0) { }
  if (typeof window !== 'undefined' && window) { try { window.JBAutoBookingRouter = api; } catch (e1) { } }
})(typeof globalThis !== 'undefined' ? globalThis : (typeof self !== 'undefined' ? self : this), function () {
  'use strict';
  var VERSION = 'v383-prep-1';
  var KLOOK_AID = '150406';
  var KLOOK_SEARCH = 'https://www.klook.com/ko/search/result/?query=';
  var KLOOK_OPEN_MODE = 'in_app_custom_tab';
  var FREE_BOARD_MESSAGE = '공식 제휴사가 아니라 직접 예약하셔야 합니다.';
  var DEFAULT_API_BASE = 'https://june-bee-ai.junseongwon544.workers.dev';
  var KST_OFFSET_MS = 9 * 3600 * 1000;
  var KLOOK_QUERY_NOTE = '제휴 링크(AID ' + KLOOK_AID + ') · 예약·결제는 클룩에서 진행돼요';
  var FREE_BOARD_SPEECH = FREE_BOARD_MESSAGE + ' 디지털 명함 QR을 보여 드릴게요.';
  /* 2026-12-28 원준성 님 승인 — 아이디어 수첩 23번: 음성 검색·클룩 원터치 예약 발견성 4종 */
  var KLOOK_OPEN_LABEL = '앱 안에서 바로 열기';
  var EXAMPLE_PROMPTS = ['다낭 바나힐 투어 찾아 줘', '제일 가까운 마사지샵', '방콕 eSIM 최저가'];
  var DESTINATION_TIP_ONCE_KEY = 'jb383_destination_tip_v1';

  /* v381-booking.js RATE_KRW 와 동일 (원화 약 환산 전용 · 실제 결제 환율 아님) */
  var RATE_KRW = {
    THB: 42, USD: 1400, KRW: 1, VND: 0.057, JPY: 9.3, PHP: 24, IDR: 0.09,
    MYR: 320, SGD: 1080, CNY: 195, EUR: 1520, TWD: 44, HKD: 180, LAK: 0.065, KHR: 0.35
  };

  /* ------------------------------------------------------------------ *
   *  사전 (0원 규칙 기반) — 모두 소문자 비교
   * ------------------------------------------------------------------ */
  /* 로컬 예약 섹션 — 마사지 · 스파 · 네일은 복합샵이 많아 한 카테고리(massage)로 묶임 */
  var SECTIONS = [
    { key: 'massage', label: '마사지', cats: ['massage', 'spa', 'nail', 'beauty'],
      terms: ['타이 마사지', '타이마사지', '오일 마사지', '오일마사지', '아로마 마사지', '아로마', '마사지', 'massage', 'thai massage', 'oil massage', 'aroma massage'] },
    { key: 'spa', label: '스파', cats: ['massage', 'spa', 'beauty'],
      terms: ['스팀 스파', '바디 스크럽', '스크럽', '사우나', '스파', 'spa', 'sauna', 'scrub'] },
    { key: 'nail', label: '네일', cats: ['massage', 'spa', 'nail', 'beauty'],
      terms: ['네일아트', '젤 네일', '속눈썹', '눈썹', '왁싱', '네일', 'nail', 'lashes', 'lash', 'waxing', 'wax'] },
    { key: 'tattoo', label: '타투', cats: ['tattoo', 'etc'],
      terms: ['타투', '문신', 'tattoo'] },
    { key: 'food', label: '맛집', cats: ['food', 'restaurant', 'cafe', 'etc'],
      terms: ['로컬 맛집', '맛집', '식당', '레스토랑', '음식점', '카페', 'restaurant', 'food', 'cafe'] },
    { key: 'beauty', label: '뷰티', cats: ['beauty', 'etc'],
      terms: ['미용실', '헤어숍', '헤어샵', '바버샵', '이발소', 'beauty salon', 'barber', 'hair salon'] }
  ];

  /* 클룩 반자동 전용 키워드 — 구체적인 명소 → 일반 카테고리 순서 */
  var KLOOK_ITEMS = [
    { key: 'banahills', label: '바나힐', terms: ['바나힐 힐스', '바나힐스', '바나힐', 'ba na hills', 'banahills', 'banahill'] },
    { key: 'universal', label: '유니버설 스튜디오', terms: ['유니버설 스튜디오', '유니버셜 스튜디오', '유니버설', '유니버셜', 'universal studios', 'universal studio', 'universal'] },
    { key: 'disney', label: '디즈니랜드', terms: ['디즈니랜드', '디즈니', 'disneyland', 'disney'] },
    { key: 'safari', label: '사파리', terms: ['사파리', 'safari'] },
    { key: 'cruise', label: '디너크루즈', terms: ['디너크루즈', '디너 크루즈', 'dinner cruise', '크루즈', 'cruise'] },
    { key: 'cablecar', label: '케이블카', terms: ['케이블카', 'cable car', 'cablecar'] },
    { key: 'themepark', label: '놀이공원', terms: ['놀이공원', '테마파크', 'theme park', 'themepark', 'amusement park'] },
    { key: 'ticket', label: '입장권', terms: ['입장권', '티켓', 'ticket'] },
    { key: 'tour', label: '투어', terms: ['투어', 'day tour', 'tour'] },
    { key: 'activity', label: '액티비티', terms: ['액티비티', '체험', 'activity', 'experience'] },
    { key: 'esim', label: 'eSIM', terms: ['esim', '이심', '유심', 'usim', '로밍', 'wifi', '와이파이'] },
    { key: 'pickup', label: '공항 픽업', terms: ['공항 픽업', '공항픽업', '픽업', 'airport pickup', 'airport transfer', '공항 이동', '샌딩', 'transfer'] },
    { key: 'transport', label: '교통패스', terms: ['교통패스', '기차표', '버스표', '페리', 'rail pass', 'transport pass', '공항철도'] },
    { key: 'show', label: '공연', terms: ['공연', '전시회', 'show ticket', 'concert'] }
  ];

  /* 지역 — 구체적인 동네(아속 등)를 도시(방콕)보다 먼저 */
  var REGIONS = [
    { key: 'asok', label: '아속', city: 'Bangkok', cityLabel: '방콕', terms: ['아속역', '아속', 'asok'] },
    { key: 'sukhumvit', label: '수쿰빗', city: 'Bangkok', cityLabel: '방콕', terms: ['수쿰빗', 'sukhumvit'] },
    { key: 'silom', label: '실롬', city: 'Bangkok', cityLabel: '방콕', terms: ['실롬', 'silom'] },
    { key: 'siam', label: '시암', city: 'Bangkok', cityLabel: '방콕', terms: ['시암', 'siam'] },
    { key: 'khaosan', label: '카오산', city: 'Bangkok', cityLabel: '방콕', terms: ['카오산', 'khaosan'] },
    { key: 'bangkok', label: '방콕', city: 'Bangkok', cityLabel: '방콕', terms: ['방콕', 'bangkok', 'bkk'] },
    { key: 'pattaya', label: '파타야', city: 'Pattaya', cityLabel: '파타야', terms: ['파타야', 'pattaya'] },
    { key: 'phuket', label: '푸켓', city: 'Phuket', cityLabel: '푸켓', terms: ['푸껫', '푸켓', 'phuket', 'hkt'] },
    { key: 'chiangmai', label: '치앙마이', city: 'Chiang Mai', cityLabel: '치앙마이', terms: ['치앙마이', 'chiang mai', 'chiangmai', 'cnx'] },
    { key: 'danang', label: '다낭', city: 'Da Nang', cityLabel: '다낭', terms: ['다낭', 'da nang', 'danang', 'dad'] },
    { key: 'nhatrang', label: '나트랑', city: 'Nha Trang', cityLabel: '나트랑', terms: ['나트랑', '냐짱', 'nha trang', 'nhatrang', 'cxr'] },
    { key: 'hoian', label: '호이안', city: 'Hoi An', cityLabel: '호이안', terms: ['호이안', 'hoi an', 'hoian'] },
    { key: 'hanoi', label: '하노이', city: 'Hanoi', cityLabel: '하노이', terms: ['하노이', 'hanoi', 'han'] },
    { key: 'hochiminh', label: '호치민', city: 'Ho Chi Minh', cityLabel: '호치민', terms: ['호찌민', '호치민', 'ho chi minh', 'hochiminh', '사이공', 'saigon', 'sgn'] },
    { key: 'dalat', label: '달랏', city: 'Da Lat', cityLabel: '달랏', terms: ['달랏', 'da lat', 'dalat', 'dli'] },
    { key: 'phuquoc', label: '푸꾸옥', city: 'Phu Quoc', cityLabel: '푸꾸옥', terms: ['푸꾸옥', 'phu quoc', 'phuquoc', 'pqc'] },
    { key: 'bali', label: '발리', city: 'Bali', cityLabel: '발리', terms: ['발리', 'bali', 'dps'] },
    { key: 'cebu', label: '세부', city: 'Cebu', cityLabel: '세부', terms: ['세부', 'cebu', 'ceb'] },
    { key: 'manila', label: '마닐라', city: 'Manila', cityLabel: '마닐라', terms: ['마닐라', 'manila', 'mnl'] },
    { key: 'singapore', label: '싱가포르', city: 'Singapore', cityLabel: '싱가포르', terms: ['싱가포르', '싱가폴', 'singapore', 'sin'] },
    { key: 'tokyo', label: '도쿄', city: 'Tokyo', cityLabel: '도쿄', terms: ['도쿄', '동경', 'tokyo', 'tyo'] },
    { key: 'osaka', label: '오사카', city: 'Osaka', cityLabel: '오사카', terms: ['오사카', 'osaka', 'kix'] },
    { key: 'kyoto', label: '교토', city: 'Kyoto', cityLabel: '교토', terms: ['교토', 'kyoto'] },
    { key: 'fukuoka', label: '후쿠오카', city: 'Fukuoka', cityLabel: '후쿠오카', terms: ['후쿠오카', 'fukuoka', 'fuk'] },
    { key: 'okinawa', label: '오키나와', city: 'Okinawa', cityLabel: '오키나와', terms: ['오키나와', 'okinawa', 'oka'] },
    { key: 'taipei', label: '타이베이', city: 'Taipei', cityLabel: '타이베이', terms: ['타이베이', '타이페이', 'taipei', 'tpe'] },
    { key: 'hongkong', label: '홍콩', city: 'Hong Kong', cityLabel: '홍콩', terms: ['홍콩', 'hong kong', 'hongkong', 'hkg'] },
    { key: 'macau', label: '마카오', city: 'Macau', cityLabel: '마카오', terms: ['마카오', 'macau', 'macao'] },
    { key: 'kualalumpur', label: '쿠알라룸푸르', city: 'Kuala Lumpur', cityLabel: '쿠알라룸푸르', terms: ['쿠알라룸푸르', '쿠알라룸풀', 'kuala lumpur', 'kualalumpur', 'kul'] }
  ];

  var SORT_RULES = [
    { key: 'nearest', res: [/(제일|가장)\s*가까운/, /가까운/, /최단\s*거리/, /거리순/, /근처/, /near\s*me/i, /\bnearest\b/i, /\bclosest\b/i] },
    { key: 'cheapest', res: [/최저가/, /최저\s*가격/, /(제일|가장)\s*싼/, /(제일|가장)\s*저렴/, /저렴한/, /싼\s*(곳|데|집|샵)/, /가성비/, /\bcheapest\b/i, /lowest\s*price/i, /\bcheap\b/i] },
    { key: 'soonest', res: [/(제일|가장)\s*빠른/, /빠른\s*시간/, /(제일|가장)\s*이른/, /이른\s*시간/, /\bsoonest\b/i, /\bearliest\b/i] },
    { key: 'rating', res: [/평점/, /별점/, /리뷰\s*(좋은|높은|많은)/, /평판/, /\brating\b/i, /top\s*rated/i, /best\s*rated/i, /highest\s*rated/i] }
  ];

  var FREE_BOARD_RES = [
    /무료\s*홍보/, /홍보\s*게시판/, /홍보\s*글/, /일반\s*업체/, /업체\s*홍보/, /광고\s*게시판/,
    /비제휴/, /제휴\s*아닌/, /제휴\s*아니/, /제휴사가\s*아닌/, /명함\s*qr/i, /디지털\s*명함/, /qr\s*(로|을|으로)?\s*(예약|문의)/i, /\bqr\b/i
  ];
  var KLOOK_RES = [/클룩/i, /\bklook\b/i, /케이록/];
  var BOOKING_VERB_RE = /(예약|잡아|찾아|받고\s*싶|하고\s*싶|가고\s*싶|보여|알려|book|reserve|find|want)/i;
  var CONFIRM_RE = /^(응|네|예|넵|그래|좋아|좋아요|확인|확정|ㅇㅋ|오케이|ok|okay|yes|yep|sure|confirm|book\s*it|예약해|예약해줘|예약해\s*줘|진행해|진행해줘|그렇게\s*해|그렇게\s*해줘)[\s.!~]*$/i;
  var CANCEL_RE = /^(아니|아니야|아뇨|취소|취소해|취소해줘|그만|됐어|no|nope|cancel)[\s.!~]*$/i;

  var HANGUL_NUM = { '한': 1, '두': 2, '세': 3, '네': 4, '다섯': 5, '여섯': 6, '일곱': 7, '여덟': 8, '아홉': 9, '열': 10 };

  /* ------------------------------------------------------------------ *
   *  기본 유틸
   * ------------------------------------------------------------------ */
  function pad2(n) { return (Number(n) < 10 ? '0' : '') + Number(n); }
  function isNum(v) { return v !== null && v !== undefined && v !== '' && isFinite(Number(v)); }
  function nowMsOf(v) {
    if (v === undefined || v === null) return Date.now();
    if (typeof v === 'number') return v;
    var t = new Date(v).getTime();
    return isFinite(t) ? t : Date.now();
  }
  function escapeRe(s) { return String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function isAsciiTerm(t) { return /^[a-z0-9 .:_-]+$/i.test(t); }
  function termIndex(hay, term) {
    var h = String(hay || '').toLowerCase();
    var t = String(term || '').toLowerCase();
    if (!t) return -1;
    if (isAsciiTerm(t)) {
      var re = new RegExp('(^|[^a-z0-9])' + escapeRe(t) + '([^a-z0-9]|$)');
      var m = re.exec(h);
      if (!m) return -1;
      return m.index + m[1].length;
    }
    return h.indexOf(t);
  }
  function anyTerm(text) {
    var h = String(text || '').toLowerCase();
    for (var i = 1; i < arguments.length; i++) if (termIndex(h, arguments[i]) >= 0) return true;
    return false;
  }
  function findSectionByKey(key) {
    if (!key) return null;
    for (var i = 0; i < SECTIONS.length; i++) if (SECTIONS[i].key === key) return SECTIONS[i];
    return null;
  }
  function findRegionByKey(key) {
    if (!key) return null;
    for (var i = 0; i < REGIONS.length; i++) if (REGIONS[i].key === key) return REGIONS[i];
    return null;
  }
  function kstParts(ms) {
    var d = new Date(Number(ms) + KST_OFFSET_MS);
    return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate() };
  }
  function fmtYmd(y, m, d) { return String(y) + '-' + pad2(m) + '-' + pad2(d); }
  function kstToday(ms) { var p = kstParts(ms); return fmtYmd(p.y, p.m, p.d); }
  function validYmd(y, m, d) {
    if (!(y >= 1970 && y <= 2100) || !(m >= 1 && m <= 12) || !(d >= 1 && d <= 31)) return false;
    var dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
  }
  function addDaysYmd(ymd, n) {
    var p = String(ymd || '').split('-');
    if (p.length !== 3) return '';
    var dt = new Date(Date.UTC(Number(p[0]), Number(p[1]) - 1, Number(p[2]) + Number(n || 0)));
    return fmtYmd(dt.getUTCFullYear(), dt.getUTCMonth() + 1, dt.getUTCDate());
  }
  function validYmdStr(s) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(s || ''))) return false;
    var p = String(s).split('-');
    return validYmd(Number(p[0]), Number(p[1]), Number(p[2]));
  }
  function validTimeStr(s) { return /^([01]\d|2[0-3]):[0-5]\d$/.test(String(s || '')); }
  function addMinutes(hhmm, min) {
    if (!validTimeStr(hhmm)) return '';
    var t = (Number(String(hhmm).slice(0, 2)) * 60 + Number(String(hhmm).slice(3, 5)) + Number(min || 0)) % 1440;
    if (t < 0) t += 1440;
    return pad2(Math.floor(t / 60)) + ':' + pad2(t % 60);
  }
  /* KST(UTC+9) 기준 date + HH:MM → epoch ms (postgres Date.UTC 는 시간 음수도 자동 보정) */
  function kstDateTimeMs(date, time) {
    if (!validYmdStr(date) || !validTimeStr(time)) return NaN;
    var p = date.split('-'), t = time.split(':');
    return Date.UTC(Number(p[0]), Number(p[1]) - 1, Number(p[2]), Number(t[0]) - 9, Number(t[1]), 0, 0);
  }
  function krwRate(cur) {
    var c = String(cur || 'THB').toUpperCase();
    var r = RATE_KRW[c];
    return (r === undefined || r === null) ? 1 : Number(r);
  }
  function toKrw(amount, cur) {
    if (!isNum(amount)) return null;
    return Math.round(Number(amount) * krwRate(cur));
  }
  function comma(n) { return String(Math.round(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function clampParty(n) {
    var v = Math.floor(Number(n));
    if (!isFinite(v) || v < 1) return 1;
    if (v > 10) return 10;
    return v;
  }
  function cleanLine(v, max) {
    return String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max || 200);
  }
  function haversineKm(a, b) {
    if (!a || !b) return null;
    if (!isNum(a.lat) || !isNum(a.lng) || !isNum(b.lat) || !isNum(b.lng)) return null;
    var lat1 = Number(a.lat), lng1 = Number(a.lng), lat2 = Number(b.lat), lng2 = Number(b.lng);
    if (lat1 < -90 || lat1 > 90 || lat2 < -90 || lat2 > 90 || lng1 < -180 || lng1 > 180 || lng2 < -180 || lng2 > 180) return null;
    var R = 6371;
    var rad = Math.PI / 180;
    var dLat = (lat2 - lat1) * rad;
    var dLng = (lng2 - lng1) * rad;
    var s = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(lat1 * rad) * Math.cos(lat2 * rad) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
    var c = 2 * Math.atan2(Math.sqrt(s), Math.sqrt(Math.max(0, 1 - s)));
    return Math.round(R * c * 100) / 100;
  }
  function distanceLabel(km) {
    if (km === null || km === undefined || !isFinite(km)) return '';
    if (km < 1) return Math.max(10, Math.round(km * 1000 / 10) * 10) + 'm';
    return (Math.round(km * 100) / 100).toFixed(1) + 'km';
  }

  /* ------------------------------------------------------------------ *
   *  문장 해석 — parseUtterance
   * ------------------------------------------------------------------ */
  function parseDate(text, nowMs) {
    var s = String(text || '');
    var today = kstToday(nowMs);
    var m, y, mo, d;
    /* 1) YYYY-MM-DD · YYYY.MM.DD · YYYY/MM/DD */
    m = /(?:^|[^\d])(\d{4})\s*[-./]\s*(\d{1,2})\s*[-./]\s*(\d{1,2})(?!\d)/.exec(s);
    if (m) {
      y = Number(m[1]); mo = Number(m[2]); d = Number(m[3]);
      if (validYmd(y, mo, d)) return { date: fmtYmd(y, mo, d), source: 'iso' };
    }
    /* 2) YYYY년 M월 D일 */
    m = /(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일/.exec(s);
    if (m) {
      y = Number(m[1]); mo = Number(m[2]); d = Number(m[3]);
      if (validYmd(y, mo, d)) return { date: fmtYmd(y, mo, d), source: 'ko-ymd' };
    }
    /* 3) 상대 날짜 — 긴 표현 먼저 */
    var low = s.toLowerCase();
    if (/(day\s+after\s+tomorrow|모레|글피)/i.test(s)) {
      var n = /글피/.test(s) ? 3 : 2;
      return { date: addDaysYmd(today, n), source: n === 2 ? 'day_after_tomorrow' : 'three_days' };
    }
    if (/(내일|tomorrow)/i.test(s)) return { date: addDaysYmd(today, 1), source: 'tomorrow' };
    if (/(오늘|today)/i.test(s)) return { date: today, source: 'today' };
    /* 4) M월 D일 (연도 생략 — 지나간 날짜면 내년) */
    m = /(?:^|[^\d])(\d{1,2})\s*월\s*(\d{1,2})\s*일/.exec(s);
    if (m) {
      mo = Number(m[1]); d = Number(m[2]);
      var p = kstParts(nowMs);
      y = p.y;
      if (validYmd(y, mo, d)) {
        var cand = fmtYmd(y, mo, d);
        if (cand < today) { if (validYmd(y + 1, mo, d)) cand = fmtYmd(y + 1, mo, d); }
        return { date: cand, source: 'ko-md' };
      }
    }
    return { date: null, source: '' };
  }

  function to24Hour(hour, marker) {
    var h = Number(hour);
    if (!isFinite(h) || h < 0 || h > 23) return null;
    if (marker === '오전' || marker === '새벽' || marker === '아침') return h === 12 ? 0 : h;
    if (marker === '오후' || marker === '저녁' || marker === '밤') return h < 12 ? h + 12 : h;
    if (marker === '점심') return (h >= 1 && h <= 5) ? h + 12 : h;
    /* 표시가 없으면 1~6시는 오후(예: "3시" → 15:00), 7~11시는 오전 그대로 */
    if (h >= 1 && h <= 6) return h + 12;
    return h;
  }

  function parseTime(text) {
    var s = String(text || '');
    var m, hh, mm, marker;
    /* 1) HH:MM (24시간) */
    m = /(?:^|[^\d])([01]?\d|2[0-3])\s*:\s*([0-5]\d)(?!\d)/.exec(s);
    if (m) {
      hh = Number(m[1]); mm = Number(m[2]);
      return { time: pad2(hh) + ':' + pad2(mm), source: 'hhmm' };
    }
    /* 2) 한국어 오전/오후 + N시 [M분|반] */
    m = /(오전|오후|저녁|점심|밤|새벽|아침)\s*(\d{1,2})\s*시(?!간)\s*(?:(\d{1,2})\s*분|(반))?/.exec(s);
    if (m) {
      marker = m[1]; hh = Number(m[2]);
      mm = m[3] !== undefined && m[3] !== '' ? Number(m[3]) : (m[4] === '반' ? 30 : 0);
      var h24 = to24Hour(hh, marker);
      if (h24 !== null && mm >= 0 && mm <= 59) return { time: pad2(h24) + ':' + pad2(mm), source: 'ko-marker' };
    }
    /* 3) 영어 N(am|pm) */
    m = /\b(\d{1,2})(?::([0-5]\d))?\s*(am|pm)\b/i.exec(s);
    if (m) {
      hh = Number(m[1]); mm = m[2] ? Number(m[2]) : 0;
      marker = m[3].toLowerCase() === 'am' ? '오전' : '오후';
      var h24e = to24Hour(hh, marker);
      if (h24e !== null) return { time: pad2(h24e) + ':' + pad2(mm), source: 'en-ampm' };
    }
    /* 4) 한국어 N시 [M분|반] (표시 없음) */
    m = /(?:^|[^\d])(\d{1,2})\s*시(?!간)\s*(?:(\d{1,2})\s*분|(반))?/.exec(s);
    if (m) {
      hh = Number(m[1]);
      mm = m[2] !== undefined && m[2] !== '' ? Number(m[2]) : (m[3] === '반' ? 30 : 0);
      var h24k = to24Hour(hh, '');
      if (h24k !== null && mm >= 0 && mm <= 59) return { time: pad2(h24k) + ':' + pad2(mm), source: 'ko-hour' };
    }
    /* 5) 시간대만 말한 경우 */
    var low = s.toLowerCase();
    if (/점심|noon/i.test(s)) return { time: '12:00', source: 'period-lunch' };
    if (/아침|morning/i.test(s)) return { time: '09:00', source: 'period-morning' };
    if (/새벽/.test(s)) return { time: '05:00', source: 'period-dawn' };
    if (/오전/.test(s)) return { time: '10:00', source: 'period-am' };
    if (/오후|afternoon/i.test(s)) return { time: '15:00', source: 'period-pm' };
    if (/저녁|evening/i.test(s)) return { time: '18:00', source: 'period-evening' };
    if (/밤|night/i.test(s)) return { time: '20:00', source: 'period-night' };
    return { time: null, source: '' };
  }

  function parsePartySize(text) {
    var s = String(text || '');
    var m, n;
    /* 일행 N명 · N명/N인/N people/guests/pax */
    m = /(\d{1,2})\s*(?:명|인|people|persons?|pax|guests?|adults?)/i.exec(s);
    if (m) return numParty(Number(m[1]));
    /* for 2 · party of 2 */
    m = /(?:for|party\s+of|group\s+of)\s*(\d{1,2})/i.exec(s);
    if (m) return numParty(Number(m[1]));
    /* 한/두/세/네 명 */
    m = /(한|두|세|네|다섯|여섯|일곱|여덟|아홉|열)\s*명/.exec(s);
    if (m && HANGUL_NUM[m[1]]) return numParty(HANGUL_NUM[m[1]]);
    /* 혼자·둘이·셋이·넷이 */
    if (/(혼자|혼자서|1인|一人|alone|solo)/i.test(s)) return { partySize: 1, source: 'solo' };
    if (/(둘이|둘|두\s*사람|two\s*people)/i.test(s)) return { partySize: 2, source: 'two' };
    if (/(셋이|세\s*사람|three\s*people)/i.test(s)) return { partySize: 3, source: 'three' };
    if (/(넷이|네\s*사람|four\s*people)/i.test(s)) return { partySize: 4, source: 'four' };
    return { partySize: null, source: '' };
  }
  function numParty(n) {
    if (!isFinite(n) || n < 1) return { partySize: null, source: '' };
    if (n > 50) return { partySize: 50, clamped: true, source: 'num' };
    return { partySize: Math.floor(n), source: 'num' };
  }

  function matchSection(text) {
    var low = String(text || '').toLowerCase();
    var best = null;
    for (var i = 0; i < SECTIONS.length; i++) {
      var def = SECTIONS[i];
      for (var j = 0; j < def.terms.length; j++) {
        var t = def.terms[j];
        var idx = termIndex(low, t);
        if (idx < 0) continue;
        var cand = { def: def, term: t, index: idx, len: t.length };
        if (!best || cand.index < best.index || (cand.index === best.index && cand.len > best.len)) best = cand;
      }
    }
    return best;
  }
  function matchKlookItem(text) {
    var low = String(text || '').toLowerCase();
    for (var i = 0; i < KLOOK_ITEMS.length; i++) {
      var def = KLOOK_ITEMS[i];
      for (var j = 0; j < def.terms.length; j++) {
        if (termIndex(low, def.terms[j]) >= 0) return { def: def, term: def.terms[j] };
      }
    }
    return null;
  }
  function matchRegion(text) {
    var low = String(text || '').toLowerCase();
    for (var i = 0; i < REGIONS.length; i++) {
      var def = REGIONS[i];
      for (var j = 0; j < def.terms.length; j++) {
        if (termIndex(low, def.terms[j]) >= 0) return { def: def, term: def.terms[j] };
      }
    }
    return null;
  }
  function matchSort(text) {
    var s = String(text || '');
    for (var i = 0; i < SORT_RULES.length; i++) {
      var rule = SORT_RULES[i];
      for (var j = 0; j < rule.res.length; j++) {
        if (rule.res[j].test(s)) return rule.key;
      }
    }
    return null;
  }
  function matchesAny(text, res) {
    for (var i = 0; i < res.length; i++) { try { if (res[i].test(text)) return true; } catch (e) { } }
    return false;
  }

  function parseUtterance(text, opts) {
    opts = opts || {};
    var raw = String(text == null ? '' : text);
    var textNorm = raw.replace(/\s+/g, ' ').trim();
    var nowMs = nowMsOf(opts.now);
    var dateR = parseDate(textNorm, nowMs);
    var timeR = parseTime(textNorm);
    var partyR = parsePartySize(textNorm);
    var sectionM = matchSection(textNorm);
    var klookM = matchKlookItem(textNorm);
    var regionM = matchRegion(textNorm);
    var sortBy = matchSort(textNorm);

    var klookMentioned = matchesAny(textNorm, KLOOK_RES);
    var freeBoardMentioned = matchesAny(textNorm, FREE_BOARD_RES);
    var bookingVerb = BOOKING_VERB_RE.test(textNorm);

    var intent;
    if (freeBoardMentioned) intent = 'free_board_qr';
    else if (klookMentioned) intent = 'klook_search';
    else if (klookM && !sectionM) intent = 'klook_search';
    else if (klookM && sectionM) {
      /* 둘 다 걸리면: esim·공항픽업·티켓·투어·명소는 클룩, 마사지·스파·네일·타투·맛집은 로컬 */
      intent = (klookM.def.key === 'esim' || klookM.def.key === 'pickup' || klookM.def.key === 'transport' ||
        klookM.def.key === 'ticket' || klookM.def.key === 'tour' || klookM.def.key === 'activity') ? 'klook_search' : 'local_booking';
    } else intent = 'local_booking';

    var conditions = {
      date: dateR.date,
      time: timeR.time,
      partySize: partyR.partySize,
      region: regionM ? regionM.def.label : null,
      regionKey: regionM ? regionM.def.key : null,
      regionCity: regionM ? regionM.def.city : null,
      section: sectionM ? sectionM.def.label : null,
      sectionKey: sectionM ? sectionM.def.key : null,
      klookKeyword: klookM ? klookM.def.label : null,
      klookKey: klookM ? klookM.def.key : null,
      sortBy: sortBy,
      memo: null
    };

    return {
      ok: true,
      text: textNorm,
      lang: /[가-힣]/.test(textNorm) ? 'ko' : 'en',
      intent: intent,
      conditions: conditions,
      signals: {
        klookMentioned: klookMentioned,
        freeBoardMentioned: freeBoardMentioned,
        bookingVerb: bookingVerb,
        dateSource: dateR.source,
        timeSource: timeR.source,
        partySource: partyR.source,
        partyClamped: !!partyR.clamped,
        sectionTerm: sectionM ? sectionM.term : '',
        regionTerm: regionM ? regionM.term : '',
        klookTerm: klookM ? klookM.term : ''
      },
      flags: {
        isConfirm: CONFIRM_RE.test(textNorm),
        isCancel: CANCEL_RE.test(textNorm)
      }
    };
  }

  function mergeConditions(prev, next) {
    var a = prev || {}, b = next || {};
    var out = {};
    var keys = ['date', 'time', 'partySize', 'region', 'regionKey', 'regionCity', 'section', 'sectionKey', 'klookKeyword', 'klookKey', 'sortBy', 'memo'];
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      out[k] = (b[k] !== undefined && b[k] !== null && b[k] !== '') ? b[k] : (a[k] !== undefined && a[k] !== null && a[k] !== '' ? a[k] : null);
    }
    return out;
  }

  /* ------------------------------------------------------------------ *
   *  클룩 원터치 액션 (AID 150406 · in_app_custom_tab · 자동 번역 OFF)
   * ------------------------------------------------------------------ */
  function klookQueryFrom(parsed, conditions) {
    var c = conditions || (parsed && parsed.conditions) || {};
    var parts = [];
    if (c.region) parts.push(c.region);
    var kw = c.klookKeyword;
    if (!kw && c.section) kw = c.section;
    if (kw) parts.push(kw);
    if (!parts.length && parsed && parsed.text) {
      /* 구조화 키워드가 없으면 문장에서 명령어·날짜·인원만 덜어 낸다 */
      var t = String(parsed.text || '');
      t = t.replace(/클룩\s*(으로|로|에서|에)?|klook/ig, ' ')
        .replace(/\d{4}[-./]\d{1,2}[-./]\d{1,2}|\d{1,2}\s*월\s*\d{1,2}\s*일/g, ' ')
        .replace(/(오늘|내일|모레|글피|today|tomorrow)/ig, ' ')
        .replace(/(오전|오후|저녁|점심|밤|새벽|아침)?\s*\d{1,2}\s*시\s*(\d{1,2}\s*분|반)?/g, ' ')
        .replace(/\d{1,2}\s*(명|인)|혼자|둘이|for\s*\d+/ig, ' ')
        .replace(/(제일|가장)?\s*(가까운|빠른|싼|저렴한)|최저가|거리순|평점\s*높은|찾아\s*줘|예약\s*해\s*줘?|예약|해줘|줘|으로|로|에서|에/g, ' ')
        .replace(/\s+/g, ' ').trim();
      if (t) parts.push(t);
    }
    if (!parts.length) parts.push('여행');
    return parts.join(' ');
  }

  function buildKlookAction(parsed, opts) {
    opts = opts || {};
    var conditions = (parsed && parsed.conditions) ? parsed.conditions : (parsed || {});
    var query = opts.query || klookQueryFrom(parsed || { conditions: conditions }, conditions);
    var url = KLOOK_SEARCH + encodeURIComponent(query) + '&aid=' + encodeURIComponent(KLOOK_AID);
    var date = conditions.date || null;
    var time = conditions.time || null;
    var partySize = conditions.partySize || null;
    var badges = [];
    if (conditions.region) badges.push(conditions.region);
    if (conditions.klookKeyword || conditions.section) badges.push(conditions.klookKeyword || conditions.section);
    if (date) badges.push(date);
    if (time) badges.push(time);
    if (partySize) badges.push(partySize + '명');
    var noteParts = [KLOOK_QUERY_NOTE];
    if (date || partySize) noteParts.push('날짜·인원은 클룩 화면에서 한 번 더 확인해 주세요');
    var action = {
      type: 'klook_one_touch',
      provider: 'klook',
      intent: 'klook_search',
      aid: KLOOK_AID,
      query: query,
      url: url,
      region: conditions.region || null,
      keyword: conditions.klookKeyword || conditions.section || null,
      date: date,
      time: time,
      partySize: partySize,
      dateInUrl: false,
      sortBy: conditions.sortBy || null,
      openMode: KLOOK_OPEN_MODE,
      inApp: true,
      autoTranslate: false,
      inAppNote: '앱 안에서 바로 열려요 · 자동 번역 없이 클룩 화면 그대로 열려요',
      title: '클룩 투어·티켓 예약',
      ctaLabel: KLOOK_OPEN_LABEL,
      openLabel: KLOOK_OPEN_LABEL,
      cardStyle: 'clean_in_app',
      note: noteParts.join(' · '),
      disclosure: '제휴 링크(AID ' + KLOOK_AID + ')',
      badges: badges,
      speech: (conditions.region ? conditions.region + ' ' : '') + (conditions.klookKeyword || conditions.section || '') +
        (conditions.klookKeyword || conditions.section ? ' ' : '') + '검색 결과를 카드로 보여 드릴게요. 앱 안에서 날짜와 인원을 확인하고 결제할 수 있어요.'
    };
    if (!action.keyword) action.keyword = query;
    return action;
  }

  /* 아이디어 수첩 23번 — 발견성 4종 (빈 화면 예시 칩 · 예약/투어 화면 마이크 힌트 · 인앱 오픈 라벨 · 여행지 첫 입력 1회성 팁) */
  function destinationOf(v) {
    var s = cleanLine(v || '', 40);
    if (!s) return '방콕';
    var r = matchRegion(s);
    if (r) return r.def.label;
    return s;
  }
  function buildExamplePrompts(destination) {
    /* 여행지 기준 동적 생성 — 여행지가 없으면 기본 3개(아이디어 수첩 23번 원문) */
    var d = cleanLine(destination || '', 40);
    if (!d) return EXAMPLE_PROMPTS.slice();
    var dd = destinationOf(d);
    return [dd + ' 바나힐 투어 찾아 줘', '제일 가까운 마사지샵', dd + ' eSIM 최저가'];
  }
  function buildMicHint(destination) {
    var d = destinationOf(destination);
    return '말로 해 보세요: ' + d + ' 디너크루즈 2명';
  }
  function buildDestinationTip(destination) {
    var d = destinationOf(destination);
    return {
      id: 'destination_first_tip_v1',
      text: d + ' 투어·티켓, AI한테 말로만 해도 바로 열어 줘요',
      showOnce: true,
      onceKey: DESTINATION_TIP_ONCE_KEY
    };
  }
  function buildDiscoverability(destination) {
    return {
      examplePrompts: buildExamplePrompts(destination),
      micHint: buildMicHint(destination),
      openLabel: KLOOK_OPEN_LABEL,
      openMode: KLOOK_OPEN_MODE,
      autoTranslate: false,
      destinationTip: buildDestinationTip(destination)
    };
  }

  /* ------------------------------------------------------------------ *
   *  무료 홍보 게시판(비제휴) — 안내문구 + 디지털 명함 QR 액션
   * ------------------------------------------------------------------ */
  function isPromoShop(shop) {
    if (!shop || typeof shop !== 'object') return false;
    if (shop.source === 'promo' || shop.isPromo === true || shop.official === false) return true;
    /* v381 커뮤니티 일반 업체 홍보글: shopName · body · cardId · cardName (shopId 없음) */
    if (!shop.shopId && (shop.shopName || shop.cardId || shop.body)) return true;
    return false;
  }
  function isPartnerShop(shop) {
    if (!shop || typeof shop !== 'object') return false;
    if (isPromoShop(shop)) return false;
    return !!shop.shopId;
  }
  function isOfficialShop(shop) {
    /* v381 클라이언트 isOfficialShop 과 동일 — 파일럿 1호점/2~5호점 배지 */
    return !!(shop && (shop.tier === 'pilot_1y' || shop.tier === 'pilot_6m'));
  }
  function buildFreeBoardAction(shop, opts) {
    opts = opts || {};
    var s = shop || {};
    var shopName = cleanLine(s.shopName || s.name || '홍보 업체', 60);
    var cardId = cleanLine(s.cardId || s.card_id || '', 80);
    var cardName = cleanLine(s.cardName || (shopName + ' 디지털 명함'), 80);
    var payload = cardId ? ('june-bee://card/' + cardId) : ('june-bee://promo/' + cleanLine(s.id || s.postId || 'shop', 40));
    var qr = {
      kind: 'digital_business_card',
      shopName: shopName,
      cardId: cardId,
      cardName: cardName,
      payload: payload,
      label: '디지털 명함 QR 보기',
      renderHint: 'jb374Cards / JB_CH3_MESSENGER 명함 QR'
    };
    var action = {
      type: 'free_board_qr',
      intent: 'free_board_qr',
      message: FREE_BOARD_MESSAGE,
      speech: FREE_BOARD_SPEECH,
      shop: {
        id: s.id || s.postId || '',
        shopName: shopName,
        category: s.category || '',
        city: s.city || s.cityLabel || '',
        body: cleanLine(s.body || '', 500),
        cardId: cardId,
        cardName: cardName,
        isPartner: false
      },
      qr: qr,
      actions: [
        { id: 'show_card_qr', type: 'show_qr', label: '디지털 명함 QR 보기', style: 'primary', qr: qr },
        { id: 'dismiss', type: 'dismiss', label: '닫기', style: 'ghost' }
      ],
      note: '무료 홍보 게시판 업체는 앱에서 자동 예약이 되지 않아요 · 앱 안 디지털 명함 QR로 직접 문의해 주세요'
    };
    if (opts && opts.includeGeneralGuide) {
      action.generalGuide = '공식 제휴사는 앱에서 실시간 빈 시간표와 자동 예약을 쓸 수 있어요.';
    }
    return action;
  }

  /* ------------------------------------------------------------------ *
   *  업체 섹션 · 품목 · 시간표 매칭
   * ------------------------------------------------------------------ */
  function enabledSections(shop) {
    var secs = (shop && Array.isArray(shop.sections)) ? shop.sections : [];
    var out = [];
    for (var i = 0; i < secs.length; i++) if (secs[i] && secs[i].enabled !== false) out.push(secs[i]);
    return out;
  }
  function resolveShopSection(shop, sectionKey) {
    var def = findSectionByKey(sectionKey);
    var secs = enabledSections(shop);
    if (!secs.length) return { section: null, sectionId: '', sectionName: '', matched: !def };
    if (!def) return { section: secs[0], sectionId: secs[0].id || '', sectionName: secs[0].name || '', matched: false };
    var i, j;
    /* 1) 섹션 이름이 요청 섹션 용어와 맞는지 */
    for (i = 0; i < secs.length; i++) {
      for (j = 0; j < def.terms.length; j++) {
        if (termIndex(secs[i].name || '', def.terms[j]) >= 0) {
          return { section: secs[i], sectionId: secs[i].id || '', sectionName: secs[i].name || '', matched: true };
        }
      }
    }
    /* 2) 섹션 품목 이름에 용어가 있는지 */
    for (i = 0; i < secs.length; i++) {
      var items = Array.isArray(secs[i].items) ? secs[i].items : [];
      for (var k = 0; k < items.length; k++) {
        for (j = 0; j < def.terms.length; j++) {
          if (termIndex(items[k] && items[k].name || '', def.terms[j]) >= 0) {
            return { section: secs[i], sectionId: secs[i].id || '', sectionName: secs[i].name || '', matched: true };
          }
        }
      }
    }
    /* 3) 이름은 커스텀(예: '바디 케어')이지만 업종 카테고리가 맞는 경우 — 섹션이 있다는 사실은 유지 */
    return { section: secs[0], sectionId: secs[0].id || '', sectionName: secs[0].name || '', matched: false };
  }
  function shopSupportsSection(shop, sectionKey, secInfo) {
    if (!sectionKey) return true;
    var secs = enabledSections(shop);
    if (secs.length) return !!(secInfo && secInfo.matched);
    var def = findSectionByKey(sectionKey);
    if (!def) return true;
    var cat = String(shop.category || '').toLowerCase();
    return def.cats.indexOf(cat) >= 0;
  }
  function itemKrw(item, partySize) {
    if (!item) return null;
    if (item.quoteOnly) return null;
    var unit = Number(item.price) || 0;
    var cur = String(item.currency || 'THB').toUpperCase();
    return Math.round(unit * clampParty(partySize || 1) * krwRate(cur));
  }
  function chooseItem(shop, section, sectionKey, sortBy, partySize) {
    var items = (section && Array.isArray(section.items)) ? section.items.filter(function (x) { return x && typeof x === 'object'; }) : [];
    if (!items.length) {
      return { item: null, itemId: '', itemName: '', durationMin: 0, unitPrice: 0, currency: 'THB', quoteOnly: false, totalPrice: 0, krwTotal: null, krwUnit: null, items: [] };
    }
    var def = findSectionByKey(sectionKey);
    var list = items.slice();
    /* 요청 섹션 용어와 이름이 맞는 품목 우선 */
    if (def) {
      var matched = [];
      for (var i = 0; i < list.length; i++) {
        for (var j = 0; j < def.terms.length; j++) {
          if (termIndex(list[i].name || '', def.terms[j]) >= 0) { matched.push(list[i]); break; }
        }
      }
      if (matched.length) list = matched;
    }
    var priced = list.filter(function (it) { return !it.quoteOnly; });
    var pool = priced.length ? priced : list;
    function krwUnit(it) { return it.quoteOnly ? Infinity : (Number(it.price) || 0) * krwRate(it.currency || 'THB'); }
    var cheapest = pool.slice().sort(function (a, b) { return krwUnit(a) - krwUnit(b); })[0] || list[0];
    var chosen;
    if (sortBy === 'cheapest') chosen = cheapest;
    else chosen = priced.length ? priced[0] : list[0];
    if (!chosen) chosen = list[0];
    var quoteOnly = !!chosen.quoteOnly;
    var unit = quoteOnly ? 0 : (Number(chosen.price) || 0);
    var cur = String(chosen.currency || 'THB').toUpperCase();
    var party = clampParty(partySize || 1);
    var total = quoteOnly ? 0 : unit * party;
    var topItems = list.slice(0, 4).map(function (it) {
      return {
        itemId: it.id || '', itemName: it.name || '', durationMin: Number(it.durationMin) || 0,
        unitPrice: it.quoteOnly ? 0 : (Number(it.price) || 0), currency: String(it.currency || 'THB').toUpperCase(),
        quoteOnly: !!it.quoteOnly, totalPrice: it.quoteOnly ? 0 : (Number(it.price) || 0) * party
      };
    });
    return {
      item: chosen,
      itemId: chosen.id || '',
      itemName: chosen.name || '',
      durationMin: Number(chosen.durationMin) || 0,
      unitPrice: unit,
      currency: cur,
      quoteOnly: quoteOnly,
      totalPrice: total,
      krwUnit: quoteOnly ? null : Math.round(unit * krwRate(cur)),
      krwTotal: quoteOnly ? null : Math.round(total * krwRate(cur)),
      items: topItems
    };
  }

  function slotRemaining(slot) {
    if (!slot) return 0;
    if (isNum(slot.remaining)) return Math.max(0, Number(slot.remaining));
    var cap = Number(slot.capacity) || 0, res = Number(slot.reserved) || 0;
    return Math.max(0, cap - res);
  }
  function scheduleDays(schedule) {
    if (!schedule) return [];
    if (Array.isArray(schedule.days)) return schedule.days;
    if (Array.isArray(schedule)) return schedule;
    return [];
  }
  /* 조건에 맞는 슬롯 선택 — 요청 시간이 마감이면 같은 날 가장 가까운 빈 슬롯으로 보정 */
  function pickSlot(schedule, cond, party, nowMs) {
    var days = scheduleDays(schedule);
    var reqDate = cond && cond.date ? cond.date : null;
    var reqTime = cond && cond.time ? cond.time : null;
    var now = nowMsOf(nowMs);
    var list = [];
    var i, j;
    for (i = 0; i < days.length; i++) {
      var day = days[i]; if (!day || !validYmdStr(day.date)) continue;
      if (reqDate && day.date !== reqDate) continue;
      var slots = Array.isArray(day.slots) ? day.slots : [];
      for (j = 0; j < slots.length; j++) {
        var sl = slots[j]; if (!sl || sl.open === false) continue;
        if (!validTimeStr(sl.time)) continue;
        if (slotRemaining(sl) < party) continue;
        var dt = kstDateTimeMs(day.date, sl.time);
        if (!isFinite(dt)) continue;
        if (dt <= now) continue; /* 이미 지난 시간대 제외 (오늘) */
        list.push({ date: day.date, time: sl.time, remaining: slotRemaining(sl), dt: dt });
      }
    }
    list.sort(function (a, b) { return a.dt - b.dt; });
    if (!list.length) return { slot: null, date: null, time: null, slotMs: null, timeAdjusted: false, dateAdjusted: false, requestedTime: reqTime, requestedDate: reqDate, availableSlots: [] };
    var chosen = null, timeAdjusted = false, dateAdjusted = false;
    if (reqTime) {
      var exact = null;
      for (i = 0; i < list.length; i++) if (list[i].time === reqTime) { exact = list[i]; break; }
      if (exact) chosen = exact;
      else {
        var baseDate = reqDate || list[0].date;
        var baseMs = kstDateTimeMs(baseDate, reqTime);
        var bestDiff = Infinity;
        for (i = 0; i < list.length; i++) {
          if (list[i].date !== baseDate) continue;
          var diff = Math.abs(list[i].dt - baseMs);
          if (diff < bestDiff) { bestDiff = diff; chosen = list[i]; }
        }
        if (chosen) timeAdjusted = true;
      }
    }
    if (!chosen) chosen = list[0];
    if (reqDate && chosen.date !== reqDate) dateAdjusted = true;
    if (reqTime && chosen.time !== reqTime) timeAdjusted = true;
    /* 같은 날 가능한 시간대 미리보기 */
    var preview = [];
    var seen = {};
    for (i = 0; i < list.length; i++) {
      if (list[i].date !== chosen.date) continue;
      if (seen[list[i].time]) continue;
      seen[list[i].time] = 1;
      preview.push({ time: list[i].time, remaining: list[i].remaining });
      if (preview.length >= 6) break;
    }
    return {
      slot: chosen, date: chosen.date, time: chosen.time, slotMs: chosen.dt,
      timeAdjusted: timeAdjusted, dateAdjusted: dateAdjusted,
      requestedTime: reqTime, requestedDate: reqDate,
      remaining: chosen.remaining, earliest: list[0],
      availableSlots: preview
    };
  }

  /* ------------------------------------------------------------------ *
   *  업체 랭킹 — rankShops
   * ------------------------------------------------------------------ */
  function normalizeShopList(shopsOrResponse) {
    if (!shopsOrResponse) return [];
    if (Array.isArray(shopsOrResponse)) return shopsOrResponse;
    if (Array.isArray(shopsOrResponse.shops)) return shopsOrResponse.shops;
    if (shopsOrResponse.data && Array.isArray(shopsOrResponse.data.shops)) return shopsOrResponse.data.shops;
    return [];
  }
  function shopText(shop) {
    return [shop.name, shop.region, shop.city, shop.address, shop.localAddress, shop.landmark, shop.description].join(' ').toLowerCase();
  }
  function regionMatchLevel(shop, regionKey, cityOnly) {
    var def = findRegionByKey(regionKey);
    if (!def) return false;
    var hay = shopText(shop);
    var terms = cityOnly ? [def.city, def.cityLabel] : def.terms.concat([def.label]);
    for (var i = 0; i < terms.length; i++) {
      if (terms[i] && termIndex(hay, terms[i]) >= 0) return true;
    }
    return false;
  }
  function compareRows(sortBy) {
    return function (a, b) {
      if (sortBy === 'nearest') {
        var da = a.distanceKm === null ? Infinity : a.distanceKm;
        var db = b.distanceKm === null ? Infinity : b.distanceKm;
        if (da !== db) return da - db;
        var ta = a.slotMs === null ? Infinity : a.slotMs, tb = b.slotMs === null ? Infinity : b.slotMs;
        if (ta !== tb) return ta - tb;
        return (b.ratingAvg || 0) - (a.ratingAvg || 0);
      }
      if (sortBy === 'cheapest') {
        var ca = a.krwTotal === null || a.krwTotal === undefined ? Infinity : a.krwTotal;
        var cb = b.krwTotal === null || b.krwTotal === undefined ? Infinity : b.krwTotal;
        if (ca !== cb) return ca - cb;
        var d2a = a.distanceKm === null ? Infinity : a.distanceKm;
        var d2b = b.distanceKm === null ? Infinity : b.distanceKm;
        if (d2a !== d2b) return d2a - d2b;
        return (b.ratingAvg || 0) - (a.ratingAvg || 0);
      }
      if (sortBy === 'soonest') {
        var sa = a.slotMs === null || a.slotMs === undefined ? Infinity : a.slotMs;
        var sb = b.slotMs === null || b.slotMs === undefined ? Infinity : b.slotMs;
        if (sa !== sb) return sa - sb;
        var d3a = a.distanceKm === null ? Infinity : a.distanceKm;
        var d3b = b.distanceKm === null ? Infinity : b.distanceKm;
        if (d3a !== d3b) return d3a - d3b;
        return (b.ratingAvg || 0) - (a.ratingAvg || 0);
      }
      /* rating (기본) */
      if ((b.ratingAvg || 0) !== (a.ratingAvg || 0)) return (b.ratingAvg || 0) - (a.ratingAvg || 0);
      if ((b.ratingCount || 0) !== (a.ratingCount || 0)) return (b.ratingCount || 0) - (a.ratingCount || 0);
      var d4a = a.distanceKm === null ? Infinity : a.distanceKm;
      var d4b = b.distanceKm === null ? Infinity : b.distanceKm;
      if (d4a !== d4b) return d4a - d4b;
      var ca2 = a.krwTotal === null || a.krwTotal === undefined ? Infinity : a.krwTotal;
      var cb2 = b.krwTotal === null || b.krwTotal === undefined ? Infinity : b.krwTotal;
      return ca2 - cb2;
    };
  }

  function rankShops(input) {
    input = input || {};
    var shops = normalizeShopList(input.shops);
    var cond = input.conditions || {};
    var schedules = input.schedules || {};
    var nowMs = nowMsOf(input.now);
    var party = clampParty(cond.partySize || 1);
    var sectionKey = cond.sectionKey || null;
    var userLoc = input.userLocation || null;
    var selectedShopId = input.selectedShopId || null;
    var maxResults = Math.max(1, Number(input.maxResults) || 3);
    var effectiveSort = cond.sortBy || (userLoc ? 'nearest' : 'rating');
    var hasSchedules = false;
    for (var sk in schedules) { if (Object.prototype.hasOwnProperty.call(schedules, sk) && schedules[sk]) { hasSchedules = true; break; } }

    var rows = [];
    for (var i = 0; i < shops.length; i++) {
      var shop = shops[i];
      if (!isPartnerShop(shop)) continue;
      if (selectedShopId && shop.shopId !== selectedShopId) continue;
      if (shop.status && shop.status !== 'active') continue;
      var secInfo = resolveShopSection(shop, sectionKey);
      if (!shopSupportsSection(shop, sectionKey, secInfo)) continue;
      var itemPick = chooseItem(shop, secInfo.section, sectionKey, effectiveSort, party);
      var sched = null;
      if (schedules && Object.prototype.hasOwnProperty.call(schedules, shop.shopId)) sched = schedules[shop.shopId];
      var picked = sched ? pickSlot(sched, cond, party, nowMs) : { slot: null, date: null, time: null, slotMs: null, timeAdjusted: false, dateAdjusted: false, requestedTime: cond.time || null, requestedDate: cond.date || null, availableSlots: [] };
      if (hasSchedules && !picked.slot) continue;
      var dist = userLoc ? haversineKm(userLoc, shop) : null;
      var date = picked.date || cond.date || null;
      var time = picked.time || cond.time || null;
      var endTime = (time && itemPick.durationMin > 0) ? addMinutes(time, itemPick.durationMin) : (time || '');
      rows.push({
        shopId: shop.shopId, name: shop.name || '', region: shop.region || '', city: shop.city || shop.region || '',
        category: shop.category || '', address: shop.address || '', localAddress: shop.localAddress || '', landmark: shop.landmark || '',
        description: shop.description || '', lat: isNum(shop.lat) ? Number(shop.lat) : null, lng: isNum(shop.lng) ? Number(shop.lng) : null,
        mapUrl: shop.mapUrl || '', cover: shop.cover || '', photoCount: Number(shop.photoCount) || 0,
        tier: shop.tier || 'general', isOfficialTier: isOfficialShop(shop), couponText: shop.couponText || '',
        ratingAvg: Number(shop.ratingAvg) || 0, ratingCount: Number(shop.ratingCount) || 0,
        distanceKm: dist, distanceLabel: distanceLabel(dist),
        sectionId: secInfo.sectionId || '', sectionName: secInfo.sectionName || '', sectionMatched: !!secInfo.matched,
        itemId: itemPick.itemId, itemName: itemPick.itemName, durationMin: itemPick.durationMin,
        unitPrice: itemPick.unitPrice, currency: itemPick.currency, quoteOnly: itemPick.quoteOnly,
        totalPrice: itemPick.totalPrice, krwUnit: itemPick.krwUnit, krwTotal: itemPick.krwTotal, items: itemPick.items,
        partySize: party,
        requestedDate: picked.requestedDate, requestedTime: picked.requestedTime,
        date: date, time: time, endTime: endTime, slotMs: picked.slotMs,
        remaining: picked.remaining !== undefined ? picked.remaining : null,
        timeAdjusted: !!picked.timeAdjusted, dateAdjusted: !!picked.dateAdjusted,
        availableSlots: picked.availableSlots || [],
        availabilityChecked: !!sched,
        _regionMatch: null
      });
    }

    /* 지역 필터 — 엄격(동네·랜드마크·주소) 우선, 없으면 도시로 완화 */
    var regionKey = cond.regionKey || null;
    if (regionKey && rows.length) {
      var strict = [], city = [];
      for (var r = 0; r < rows.length; r++) {
        var rawShop = null;
        for (var q = 0; q < shops.length; q++) if (shops[q] && shops[q].shopId === rows[r].shopId) { rawShop = shops[q]; break; }
        if (!rawShop) continue;
        if (regionMatchLevel(rawShop, regionKey, false)) strict.push(rows[r]);
        else if (regionMatchLevel(rawShop, regionKey, true)) city.push(rows[r]);
      }
      rows = strict.length ? strict : (city.length ? city : []);
    }

    rows.sort(compareRows(effectiveSort));
    var top = rows.slice(0, maxResults);
    for (var n = 0; n < top.length; n++) {
      top[n].rank = n + 1;
      top[n].isTop = n === 0;
      top[n].badges = buildBadges(top[n], effectiveSort, n === 0);
    }
    return {
      ok: true,
      sortBy: effectiveSort,
      requestedSortBy: cond.sortBy || null,
      count: rows.length,
      eligibilityChecked: hasSchedules,
      candidates: top,
      top3: top,
      recommendation: top[0] || null,
      top1: top[0] || null,
      excludedByRegion: 0
    };
  }

  function buildBadges(row, sortBy, isTop) {
    var b = [];
    if (isTop && sortBy === 'nearest' && row.distanceKm !== null) b.push('가장 가까워요');
    if (isTop && sortBy === 'cheapest' && row.krwTotal !== null && row.krwTotal !== undefined) b.push('최저가');
    if (isTop && sortBy === 'soonest' && row.time) b.push('가장 빨라요');
    if (isTop && sortBy === 'rating' && row.ratingAvg > 0) b.push('평점 1위');
    if (row.distanceKm !== null && b.indexOf('가장 가까워요') < 0) b.push(row.distanceLabel);
    if (row.ratingAvg > 0) b.push('★' + (Math.round(row.ratingAvg * 10) / 10));
    if (row.isOfficialTier) b.push('공식 제휴');
    return b;
  }

  /* ------------------------------------------------------------------ *
   *  컨펌 카드 + POST /bookings 페이로드
   * ------------------------------------------------------------------ */
  function buildBookingPayload(rec, conditions, opts) {
    opts = opts || {};
    if (!rec || !rec.shopId) return null;
    var party = clampParty(rec.partySize || (conditions && conditions.partySize) || 1);
    var date = rec.date || (conditions && conditions.date) || '';
    var time = rec.time || (conditions && conditions.time) || '';
    if (!validYmdStr(date) || !validTimeStr(time)) return null;
    var memo = cleanLine((conditions && conditions.memo) || opts.memo || '', 200);
    var payload = {
      shopId: String(rec.shopId),
      sectionId: String(rec.sectionId || ''),
      itemId: String(rec.itemId || ''),
      date: date,
      time: time,
      partySize: party,
      memo: memo
    };
    /* 섹션·품목이 없는 업체(자유 입력 없음)도 워커가 받도록 최소 필드 보강 */
    if (!rec.itemId) {
      payload.itemName = cleanLine(rec.itemName || (conditions && conditions.section) || '', 60);
      payload.unitPrice = Number(rec.unitPrice) || 0;
      payload.currency = String(rec.currency || 'THB').toUpperCase();
      payload.durationMin = Number(rec.durationMin) || 0;
      payload.quoteOnly = !!rec.quoteOnly;
    }
    if (opts.userCard && typeof opts.userCard === 'object') payload.userCard = opts.userCard;
    return payload;
  }

  function buildBookingConfirmCard(rec, conditions, opts) {
    opts = opts || {};
    if (!rec) return null;
    var party = clampParty(rec.partySize || (conditions && conditions.partySize) || 1);
    var time = rec.time || '';
    var endTime = rec.endTime || (time ? addMinutes(time, Number(rec.durationMin) || 0) : '');
    var payload = buildBookingPayload(rec, conditions, opts);
    var priceText;
    if (rec.quoteOnly) priceText = '상담 후 견적';
    else priceText = comma(rec.totalPrice) + (rec.currency || 'THB') + (rec.krwTotal !== null && rec.krwTotal !== undefined ? ' (약 ' + comma(rec.krwTotal) + '원)' : '');
    var dateLabel = rec.date || '';
    var timeLabel = time ? (time + (endTime && endTime !== time ? '~' + endTime : '')) : '';
    var shopName = rec.name || '가게';
    var itemLabel = rec.itemName || rec.sectionName || '예약';
    var speech = shopName + '에서 ' + dateLabel + (timeLabel ? ' ' + timeLabel : '') + ', ' + party + '명, ' + itemLabel +
      (priceText ? ', ' + priceText : '') + (rec.quoteOnly ? '' : '') + '로 예약할까요?';
    var card = {
      kind: 'booking_confirm',
      title: '예약 확인',
      shopId: rec.shopId, shopName: shopName, shopRegion: rec.region || '', shopAddress: rec.address || '',
      localAddress: rec.localAddress || '', landmark: rec.landmark || '', mapUrl: rec.mapUrl || '',
      lat: rec.lat, lng: rec.lng, distanceKm: rec.distanceKm, distanceLabel: rec.distanceLabel || '',
      sectionId: rec.sectionId || '', sectionName: rec.sectionName || '', itemId: rec.itemId || '', itemName: rec.itemName || '',
      durationMin: rec.durationMin || 0,
      unitPrice: rec.unitPrice || 0, currency: rec.currency || 'THB', quoteOnly: !!rec.quoteOnly,
      totalPrice: rec.totalPrice || 0, krwTotal: rec.krwTotal === undefined ? null : rec.krwTotal,
      partySize: party, date: rec.date || '', time: time, endTime: endTime,
      requestedDate: rec.requestedDate || null, requestedTime: rec.requestedTime || null,
      timeAdjusted: !!rec.timeAdjusted, dateAdjusted: !!rec.dateAdjusted,
      availableSlots: rec.availableSlots || [],
      couponText: rec.couponText || '',
      memo: cleanLine((conditions && conditions.memo) || opts.memo || '', 200),
      paymentNote: '현장 결제 · 지금 결제 없음',
      priceText: priceText,
      speechText: speech,
      confirmLabel: '이대로 예약하기',
      cancelLabel: '다시 고르기',
      lines: [
        shopName + (rec.distanceLabel ? ' · ' + rec.distanceLabel : ''),
        dateLabel + (timeLabel ? ' ' + timeLabel : '') + ' · ' + party + '명',
        itemLabel + (rec.durationMin ? ' (' + rec.durationMin + '분)' : '') + ' · ' + priceText
      ]
    };
    return {
      card: card,
      bookingPayload: payload,
      workerRequest: payload ? { method: 'POST', path: '/bookings', body: payload } : null,
      speech: speech
    };
  }

  /* ------------------------------------------------------------------ *
   *  오케스트레이션 — routeSync(순수) / route(비동기 fetchJson)
   * ------------------------------------------------------------------ */
  function replyNeedDatetime(cond, rank) {
    var label = cond.section || cond.klookKeyword || '예약';
    var n = rank.count || 0;
    var text = label + ' 가능한 공식 제휴 업체 ' + n + '곳을 찾았어요. 원하는 날짜와 시간대를 말씀해 주세요.';
    if (rank.recommendation) {
      var r = rank.recommendation;
      text += ' ' + (rank.sortBy === 'nearest' && r.distanceLabel ? '가장 가까운 곳은 ' + r.name + '(' + r.distanceLabel + ')이에요.' : '대표로 ' + r.name + '을(를) 추천해요.');
    }
    return text;
  }
  function briefShop(rec) {
    return {
      shopId: rec.shopId, name: rec.name, region: rec.region, category: rec.category,
      distanceKm: rec.distanceKm, distanceLabel: rec.distanceLabel, ratingAvg: rec.ratingAvg, ratingCount: rec.ratingCount,
      address: rec.address, localAddress: rec.localAddress, landmark: rec.landmark, mapUrl: rec.mapUrl, cover: rec.cover,
      sectionId: rec.sectionId, sectionName: rec.sectionName,
      itemId: rec.itemId, itemName: rec.itemName, durationMin: rec.durationMin,
      unitPrice: rec.unitPrice, currency: rec.currency, totalPrice: rec.totalPrice, krwTotal: rec.krwTotal, quoteOnly: rec.quoteOnly,
      date: rec.date, time: rec.time, endTime: rec.endTime, availableSlots: rec.availableSlots,
      availableSlotCount: (rec.availableSlots || []).length
    };
  }

  function routeSync(text, ctx) {
    ctx = ctx || {};
    var nowMs = nowMsOf(ctx.now);
    var parsed = parseUtterance(text, { now: nowMs });
    var prevCtx = ctx.context || null;

    /* 1) 직전 컨펌 카드에 대한 확인/취소 */
    if (prevCtx && prevCtx.stage === 'confirm' && prevCtx.pending && parsed.flags && parsed.flags.isConfirm) {
      return {
        ok: true, intent: 'local_booking', stage: 'submit',
        conditions: prevCtx.conditions || parsed.conditions,
        reply: '예약 요청을 보낼게요.',
        confirmCard: prevCtx.pending.confirmCard || null,
        bookingPayload: prevCtx.pending.bookingPayload || null,
        workerRequest: prevCtx.pending.bookingPayload ? { method: 'POST', path: '/bookings', body: prevCtx.pending.bookingPayload } : null,
        candidates: (prevCtx.pending.candidates || []),
        context: { stage: 'submit', conditions: prevCtx.conditions || parsed.conditions, pending: prevCtx.pending }
      };
    }
    if (prevCtx && prevCtx.stage && parsed.flags && parsed.flags.isCancel) {
      return {
        ok: true, intent: 'local_booking', stage: 'cancelled',
        conditions: prevCtx.conditions || parsed.conditions,
        reply: '알겠어요. 예약을 취소했어요. 다시 찾아드릴게요.',
        context: { stage: null, conditions: {}, pending: null }
      };
    }

    var conditions = mergeConditions(prevCtx && prevCtx.conditions, parsed.conditions);
    var intent = parsed.intent;

    /* 선택한 업체가 무료 홍보 게시판 업체면 안내 + QR */
    if (ctx.selectedShop && isPromoShop(ctx.selectedShop) && intent !== 'klook_search') intent = 'free_board_qr';
    if (intent !== 'free_board_qr' && ctx.selectedShop && isPartnerShop(ctx.selectedShop) && intent === 'free_board_qr' && !parsed.signals.freeBoardMentioned) {
      /* 공식 제휴 업체를 골랐는데 'QR' 같은 단어만 섞인 경우는 로컬 예약으로 */
      intent = 'local_booking';
    }

    if (intent === 'free_board_qr') {
      var fa = buildFreeBoardAction(ctx.selectedShop || null, { includeGeneralGuide: true });
      return {
        ok: true, intent: 'free_board_qr', stage: 'free_board_qr', conditions: conditions,
        reply: fa.speech, message: fa.message, action: fa, actions: fa.actions, qr: fa.qr,
        context: { stage: 'free_board_qr', conditions: conditions, pending: null }
      };
    }

    if (intent === 'klook_search') {
      /* 조건 병합본(이전 대화의 지역·키워드 포함)을 반영한 원터치 카드 */
      var ka = buildKlookAction({ conditions: conditions, text: parsed.text });
      return {
        ok: true, intent: 'klook_search', stage: 'klook_one_touch', conditions: conditions,
        reply: ka.speech, action: ka, actions: [ka],
        context: { stage: 'klook_one_touch', conditions: conditions, pending: null }
      };
    }

    /* ---- local_booking ---- */
    var shops = normalizeShopList(ctx.shops);
    var sectionLabel = conditions.section || conditions.klookKeyword || '예약';
    /* v389 추가(원준성 님 확정): 자동 예약 → 클룩(AID 150406) 검색 제휴 링크 폴백
       1순위 직접 제휴 가게가 0건이거나 미입점 지역이면 도시+키워드가 담긴 클룩 검색 제휴 링크 카드를 즉시 노출한다. */
    var KLOOK_FALLBACK_GUIDE = '아직 이 지역에 직접 제휴 가게가 없어요. 대신 클룩에서 바로 찾아보실 수 있어요.';
    var KLOOK_FALLBACK_SPEECH = '아직 이 지역에 직접 제휴 가게가 없어요. 대신 클룩에서 바로 찾아보실 수 있게 열어 드릴게요.';
    function noShopsResult(fb) {
      if (fb) { fb.fallbackGuide = KLOOK_FALLBACK_GUIDE; fb.fallbackSpeech = KLOOK_FALLBACK_SPEECH; fb.title = '클룩에서 바로 찾아보기'; }
      return {
        ok: true, intent: 'local_booking', stage: 'no_shops', conditions: conditions,
        reply: KLOOK_FALLBACK_SPEECH,
        fallbackKlook: fb, actions: [fb], candidates: [], count: 0,
        context: { stage: 'no_shops', conditions: conditions, pending: null }
      };
    }
    if (!shops.length) {
      var fb = buildKlookAction({ conditions: conditions, text: parsed.text });
      return noShopsResult(fb);
    }

    var rank = rankShops({
      shops: shops, schedules: ctx.schedules, conditions: conditions,
      userLocation: ctx.userLocation, now: nowMs,
      maxResults: ctx.maxResults || 3,
      selectedShopId: ctx.selectedShop && ctx.selectedShop.shopId ? ctx.selectedShop.shopId : null
    });

    if (!rank.recommendation) {
      /* v389 추가: 조건(도시·지역·키워드/종목)에 맞는 직접 제휴 가게가 0건 → 클룩 검색 제휴 링크 폴백 카드
         (단, 조건에 맞는 가게는 있지만 빈 시간이 없는 경우는 기존 no_availability 유지) */
      var condMatched = 0;
      if (rank.count) condMatched = rank.count;
      else if (shops.length) {
        for (var ci = 0; ci < shops.length; ci++) {
          var cs = shops[ci]; if (!cs || !isPartnerShop(cs) || (cs.status && cs.status !== 'active')) continue;
          var cSec = resolveShopSection(cs, conditions.sectionKey || null);
          if (!shopSupportsSection(cs, conditions.sectionKey || null, cSec)) continue;
          if (conditions.regionKey && !(regionMatchLevel(cs, conditions.regionKey, false) || regionMatchLevel(cs, conditions.regionKey, true))) continue;
          condMatched++;
        }
      }
      if (!condMatched) {
        var fbRegion = conditions.region || conditions.regionKey || '';
        var fbCond = { region: conditions.region || null, section: conditions.section || null, date: conditions.date || null, time: conditions.time || null, partySize: conditions.partySize || null };
        var fb2 = buildKlookAction({ conditions: fbCond, text: parsed.text });
        if (!fb2.region && fbRegion) fb2.region = fbRegion;
        return noShopsResult(fb2);
      }
      return {
        ok: true, intent: 'local_booking', stage: 'no_availability', conditions: conditions,
        reply: '요청하신 조건에 예약 가능한 빈 시간이 없어요. 날짜나 시간대를 바꿔서 다시 말씀해 주세요.',
        sortBy: rank.sortBy, candidates: [], count: 0,
        context: { stage: 'no_availability', conditions: conditions, pending: null }
      };
    }

    var noDateTime = !conditions.date && !conditions.time;
    var hasSort = !!conditions.sortBy;
    if (noDateTime && !hasSort) {
      var briefList = rank.top3.map(briefShop);
      return {
        ok: true, intent: 'local_booking', stage: 'need_datetime', conditions: conditions,
        reply: replyNeedDatetime(conditions, rank),
        sortBy: rank.sortBy, count: rank.count, candidates: briefList,
        shops: briefList,
        context: { stage: 'need_datetime', conditions: conditions, pending: null }
      };
    }

    /* 컨펌 카드 (1등 추천) */
    var rec = rank.recommendation;
    var confirm = buildBookingConfirmCard(rec, conditions, { userCard: ctx.userCard, memo: ctx.memo });
    var alt = rank.top3.slice(1).map(briefShop);
    var replyText = confirm ? confirm.speech : '예약 정보를 만들지 못했어요. 날짜와 시간을 다시 확인해 주세요.';
    if (rec.timeAdjusted && conditions.time) replyText = conditions.time + '는 마감이라 ' + rec.time + '으로 안내할게요. ' + replyText;
    if (rec.dateAdjusted && conditions.date) replyText = conditions.date + '는 빈 시간이 없어서 ' + rec.date + '로 안내할게요. ' + replyText;
    var stage = confirm ? 'confirm' : 'no_availability';
    return {
      ok: true, intent: 'local_booking', stage: stage, conditions: conditions,
      reply: replyText, sortBy: rank.sortBy, count: rank.count,
      recommendation: briefShop(rec),
      candidates: rank.top3.map(briefShop),
      alternatives: alt,
      confirmCard: confirm ? confirm.card : null,
      bookingPayload: confirm ? confirm.bookingPayload : null,
      workerRequest: confirm ? confirm.workerRequest : null,
      context: { stage: stage, conditions: conditions, pending: confirm ? { confirmCard: confirm.card, bookingPayload: confirm.bookingPayload, candidates: alt } : null }
    };
  }

  function apiBaseOf(ctx) { return String((ctx && ctx.apiBase) || DEFAULT_API_BASE).replace(/\/+$/, ''); }
  function callJson(ctx, method, url, body) {
    var fn = ctx && ctx.fetchJson;
    if (typeof fn !== 'function') return Promise.resolve(null);
    try {
      return Promise.resolve(fn(method, url, body)).then(function (r) {
        if (r && r.ok === false && r.error) return null;
        if (r && r.data && typeof r.data === 'object') return r.data;
        return r || null;
      }, function () { return null; });
    } catch (e) { return Promise.resolve(null); }
  }

  function route(text, ctx) {
    ctx = ctx || {};
    var nowMs = nowMsOf(ctx.now);
    var parsed = parseUtterance(text, { now: nowMs });
    var prevCtx = ctx.context || null;
    if (prevCtx && prevCtx.stage === 'confirm' && parsed.flags && (parsed.flags.isConfirm || parsed.flags.isCancel)) {
      return Promise.resolve(routeSync(text, ctx));
    }
    var intent = parsed.intent;
    if (ctx.selectedShop && isPromoShop(ctx.selectedShop) && intent !== 'klook_search') intent = 'free_board_qr';
    if (intent !== 'local_booking' || typeof ctx.fetchJson !== 'function' || (ctx.shops && ctx.schedules)) {
      return Promise.resolve(routeSync(text, ctx));
    }
    var base = apiBaseOf(ctx);
    var merged = mergeConditions(prevCtx && prevCtx.conditions, parsed.conditions);
    return callJson(ctx, 'GET', base + '/shops').then(function (res) {
      var shops = normalizeShopList(res);
      if (!shops.length) {
        return routeSync(text, Object.assign({}, ctx, { shops: [], schedules: {} }));
      }
      /* 스케줄 조회 대상 — 선택 업체가 있으면 그것만, 아니면 상위 후보(섹션·지역 대략 일치) 최대 N곳 */
      var targets = shops;
      if (ctx.selectedShop && isPartnerShop(ctx.selectedShop)) {
        targets = shops.filter(function (s) { return s && s.shopId === ctx.selectedShop.shopId; });
        if (!targets.length) targets = [ctx.selectedShop];
      } else {
        targets = shops.filter(function (s) { return isPartnerShop(s) && !(s.status && s.status !== 'active'); });
        if (merged.sectionKey) {
          var filtered = targets.filter(function (s) {
            var info = resolveShopSection(s, merged.sectionKey);
            return shopSupportsSection(s, merged.sectionKey, info);
          });
          if (filtered.length) targets = filtered;
        } else if (merged.regionKey) {
          var rfiltered = targets.filter(function (s) { return regionMatchLevel(s, merged.regionKey, false) || regionMatchLevel(s, merged.regionKey, true); });
          if (rfiltered.length) targets = rfiltered;
        }
        var cap = Math.max(1, Number(ctx.maxScheduleLookups) || 20);
        if (targets.length > cap) targets = targets.slice(0, cap);
      }
      var today = kstToday(nowMs);
      var from = merged.date || today;
      var to = merged.date || addDaysYmd(today, 6);
      var jobs = [];
      for (var i = 0; i < targets.length; i++) {
        (function (shop) {
          var info = resolveShopSection(shop, merged.sectionKey);
          var url = base + '/shops/' + encodeURIComponent(shop.shopId) + '/schedule?sectionId=' + encodeURIComponent(info.sectionId || '') +
            '&from=' + encodeURIComponent(from) + '&to=' + encodeURIComponent(to);
          jobs.push(callJson(ctx, 'GET', url).then(function (sr) { return { shopId: shop.shopId, data: sr }; }));
        })(targets[i]);
      }
      return Promise.all(jobs).then(function (results) {
        var schedules = {};
        for (var j = 0; j < results.length; j++) {
          if (results[j] && results[j].shopId) schedules[results[j].shopId] = results[j].data;
        }
        return routeSync(text, Object.assign({}, ctx, { shops: shops, schedules: schedules }));
      });
    });
  }

  function submitBooking(payload, ctx) {
    if (!payload || !payload.shopId) return Promise.resolve({ ok: false, error: 'bad_payload' });
    var base = apiBaseOf(ctx);
    return callJson(ctx, 'POST', base + '/bookings', payload);
  }

  function createRouter(options) {
    var baseOpts = options || {};
    return {
      version: VERSION,
      parse: function (text, opts) { return parseUtterance(text, Object.assign({}, baseOpts, opts || {})); },
      route: function (text, ctx) { return route(text, Object.assign({}, baseOpts, ctx || {})); },
      routeSync: function (text, ctx) { return routeSync(text, Object.assign({}, baseOpts, ctx || {})); },
      submitBooking: function (payload, ctx) { return submitBooking(payload, Object.assign({}, baseOpts, ctx || {})); }
    };
  }

  /* 공개 API */
  return {
    VERSION: VERSION,
    KLOOK_AID: KLOOK_AID,
    KLOOK_SEARCH_BASE: KLOOK_SEARCH,
    KLOOK_OPEN_MODE: KLOOK_OPEN_MODE,
    FREE_BOARD_MESSAGE: FREE_BOARD_MESSAGE,
    KLOOK_OPEN_LABEL: KLOOK_OPEN_LABEL,
    EXAMPLE_PROMPTS: EXAMPLE_PROMPTS,
    DESTINATION_TIP_ONCE_KEY: DESTINATION_TIP_ONCE_KEY,
    RATE_KRW: RATE_KRW,
    SECTIONS: SECTIONS,
    KLOOK_ITEMS: KLOOK_ITEMS,
    REGIONS: REGIONS,
    INTENTS: { LOCAL_BOOKING: 'local_booking', KLOOK_SEARCH: 'klook_search', FREE_BOARD_QR: 'free_board_qr' },
    parseUtterance: parseUtterance,
    mergeConditions: mergeConditions,
    parseDate: parseDate,
    parseTime: parseTime,
    parsePartySize: parsePartySize,
    buildKlookAction: buildKlookAction,
    klookQueryFrom: klookQueryFrom,
    buildExamplePrompts: buildExamplePrompts,
    buildMicHint: buildMicHint,
    buildDestinationTip: buildDestinationTip,
    buildDiscoverability: buildDiscoverability,
    buildFreeBoardAction: buildFreeBoardAction,
    isPromoShop: isPromoShop,
    isPartnerShop: isPartnerShop,
    isOfficialShop: isOfficialShop,
    resolveShopSection: resolveShopSection,
    chooseItem: chooseItem,
    pickSlot: pickSlot,
    rankShops: rankShops,
    buildBookingPayload: buildBookingPayload,
    buildBookingConfirmCard: buildBookingConfirmCard,
    routeSync: routeSync,
    route: route,
    submitBooking: submitBooking,
    createRouter: createRouter,
    _util: {
      haversineKm: haversineKm, toKrw: toKrw, addMinutes: addMinutes, kstToday: kstToday,
      addDaysYmd: addDaysYmd, kstDateTimeMs: kstDateTimeMs, validYmdStr: validYmdStr, validTimeStr: validTimeStr,
      slotRemaining: slotRemaining, clampParty: clampParty, nowMsOf: nowMsOf
    }
  };
});
