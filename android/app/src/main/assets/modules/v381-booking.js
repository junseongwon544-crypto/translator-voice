/* =====================================================================
   v381 (1.0.181 / 381) 예약 · 오너 모드 — 실서버 연결 (시드/예시 0건)
     (modules/v381-booking.js · v347-gems v381-loader 가 불러온다 · index.html 무증가)
     ① BeeChat 예약 메시지 — 친구 롱프레스 메뉴 「예약 메시지」 → 날짜·시간·문구 (+자동 번역) →
        POST /ch3/schedule · GET /ch3/schedule · GET /ch3/rooms/:roomId/schedule · DELETE /ch3/schedule/:id
     ② 오너 모드 — 1회성 6자리 PIN /owner/claim · 내 가게 등록(POST /owner/pin/issue) · GET /owner/me
        · 가게 기본 정보(사진 최대 5장 · 글 · 위치 · 평균 답장 · 취소/노쇼 안내) PUT /owner/shop
        · 자유 입력 섹션/품목(추천 섹션 1탭 채우기) · 섹션별 달력→시간표 PUT /owner/schedule
        · 예약 수신함(유저 디지털 명함 · 답장하기 · 승낙 · 거절/대안 제안) GET /owner/bookings · POST /bookings/:id/action
        · 1인 검수 [유저 화면으로 미리 보기] ↔ [오너 모드로 돌아가기]
     ③ 예약 탭(유저) — 등록된 실제 업체만 GET /shops (빈 창 가능) · 거리·지역명 · [지도 보기]
        · 상세(사진 → 소개 글 → 위치·안내 → [예약하기]) · 섹션 탭 → 달력 → 시간 칩 → 인원 → 품목
        · 종료 시간 자동 · 최종 금액(현지 통화 + 원화 약 환산 + 프리미엄 할인가 + 현장 결제 · 지금 결제 없음)
        · 디지털 명함 자동 첨부 POST /bookings → 예약 전용 1:1 방(친구 추가 없음)
        · 내 예약(GET /bookings/mine) · 1:1 대화(GET·POST /booking-rooms/:roomId/messages) · 예약 취소 · 자동 확정 카드
     ④ 커뮤니티 업체 홍보 게시판 — 공식 제휴사(실서버 GET /shops 실제 업체) · 일반 업체 홍보(기기 저장)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb381) return;
  var VERSION = 381;
  var API_BASE = 'https://june-bee-ai.junseongwon544.workers.dev';
  var CONTACT_MSG = '외부 연락처를 적으면 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.';
  /* v397 91번: 오너 모드 ↔ 유저 모드(HoneyWay) 카테고리 1:1 통일 — 9종(massage·hotel·tour·food·beauty·tattoo·suit·activity·etc) */
  var CATS = [
    { k: 'all', label: '전체' }, { k: 'massage', label: '마사지/스파' }, { k: 'hotel', label: '호텔 · 숙박' }, { k: 'tour', label: '투어/티켓' },
    { k: 'food', label: '맛집/카페' }, { k: 'beauty', label: '뷰티/네일' }, { k: 'tattoo', label: '타투' }, { k: 'suit', label: '맞춤정장' },
    { k: 'activity', label: '액티비티' }, { k: 'etc', label: '기타' }
  ];
  var CAT_KEYS = ['massage', 'hotel', 'tour', 'food', 'beauty', 'tattoo', 'suit', 'activity', 'etc'];
  var CATLAB = { massage: '마사지/스파', hotel: '호텔 · 숙박', tour: '투어/티켓', food: '맛집/카페', beauty: '뷰티/네일', tattoo: '타투', suit: '맞춤정장', activity: '액티비티', etc: '기타', restaurant: '맛집/카페', cafe: '맛집/카페', shop: '기타' };
  /* v393: 업종 표시 라벨 — 기타(etc)에 사용자가 적은 업종명(categoryLabel)이 있으면 그걸 먼저 보여 준다 */
  function catLabelOf(s) {
    if (s == null) return '';
    if (typeof s === 'string') return CATLAB[s] || s;
    var subL = String(s.subCategory || '').trim();
    if (subL) return subL;
    var lab = String(s.categoryLabel || '').trim();
    var c = String(s.category || '');
    if (c === 'etc' && lab) return lab;
    return CATLAB[c] || lab || c || '';
  }
  function cleanCategoryLabel(v) { return String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, 30); }
  var WD = ['일', '월', '화', '수', '목', '금', '토'];
  var STATUS_LAB = { requested: '요청됨', approved: '승인됨', counter_proposed: '다른 시간 제안', cancel_requested: '취소 요청', rejected: '거절됨', cancelled: '취소됨', completed: '완료' };
  var CUR_LIST = ['THB', 'USD', 'KRW', 'VND', 'JPY', 'PHP', 'IDR', 'MYR', 'SGD', 'TWD'];
  var RATE_KRW = { THB: 42, USD: 1400, KRW: 1, VND: 0.057, JPY: 9.3, PHP: 24, IDR: 0.09, MYR: 320, SGD: 1080, CNY: 195, EUR: 1520, TWD: 44, HKD: 180, LAK: 0.065, KHR: 0.35 };
  var REC_SECTIONS = [
    { id: 'sec_massage', name: '마사지', enabled: true, items: [
      { id: 'itm_m60', name: '타이 마사지 60분', durationMin: 60, price: 400, currency: 'THB', quoteOnly: false, description: '' },
      { id: 'itm_m90', name: '아로마 마사지 90분', durationMin: 90, price: 600, currency: 'THB', quoteOnly: false, description: '' },
      { id: 'itm_m45', name: '발 마사지 45분', durationMin: 45, price: 300, currency: 'THB', quoteOnly: false, description: '' }
    ] },
    { id: 'sec_spa', name: '스파', enabled: true, items: [
      { id: 'itm_s60', name: '허브 스팀 스파 60분', durationMin: 60, price: 500, currency: 'THB', quoteOnly: false, description: '' },
      { id: 'itm_s45', name: '바디 스크럽 45분', durationMin: 45, price: 450, currency: 'THB', quoteOnly: false, description: '' }
    ] },
    { id: 'sec_nail', name: '네일', enabled: true, items: [
      { id: 'itm_n45', name: '젤 네일 45분', durationMin: 45, price: 500, currency: 'THB', quoteOnly: false, description: '' },
      { id: 'itm_n60', name: '속눈썹 연장 60분', durationMin: 60, price: 700, currency: 'THB', quoteOnly: false, description: '' }
    ] }
  ];
  var LS = { SCHEDMSG: 'jb381_schedmsg_v1', PROMO: 'jb381_promo_v2', HIDDEN: 'jb389_hidden_bookings_v1' };

  /* ------------------------------------------------------------------ *
   *  기본 유틸
   * ------------------------------------------------------------------ */
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function nowMs() { return Date.now(); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function todayStr() { return ymd(new Date()); }
  function parseYmd(s) { var p = String(s || '').split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function addDaysStr(s, n) { var d = parseYmd(s); d.setDate(d.getDate() + n); return ymd(d); }
  function validDate(s) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(s || ''))) return false;
    var p = String(s).split('-'); var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    return d.getFullYear() === Number(p[0]) && d.getMonth() === Number(p[1]) - 1 && d.getDate() === Number(p[2]);
  }
  function validTime(s) { return /^([01]\d|2[0-3]):[0-5]\d$/.test(String(s || '')); }
  function addMinutes(hhmm, min) {
    if (!validTime(hhmm)) return '';
    var t = (Number(hhmm.slice(0, 2)) * 60 + Number(hhmm.slice(3, 5)) + Number(min || 0)) % 1440;
    if (t < 0) t += 1440;
    return pad2(Math.floor(t / 60)) + ':' + pad2(t % 60);
  }
  function hex(n) { var s = ''; for (var i = 0; i < n; i++) s += Math.floor(Math.random() * 16).toString(16); return s; }
  function comma(n) { var x = Math.round(Number(n) || 0); return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function krwApprox(amount, currency) { var r = RATE_KRW[String(currency || '').toUpperCase()]; if (!r) r = 1; return Math.round((Number(amount) || 0) * r); }
  function fmtSendAt(ms) { var d = new Date(Number(ms) || 0); return ymd(d) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes()); }
  function fmtSlotDate(ds) { try { var d = parseYmd(ds); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 (' + WD[d.getDay()] + ')'; } catch (e) { return String(ds || ''); } }
  /* v394: 가게 현지 시간대(tz) 자동 매핑 · 취소 규정 · PREMIUM 할인율 계산 도우미 */
  var V394_TZ_RULES = [
    ['bangkok', 'Asia/Bangkok'], ['방콕', 'Asia/Bangkok'], ['pattaya', 'Asia/Bangkok'], ['파타야', 'Asia/Bangkok'], ['chiangmai', 'Asia/Bangkok'], ['chiang mai', 'Asia/Bangkok'], ['치앙마이', 'Asia/Bangkok'], ['phuket', 'Asia/Bangkok'], ['푸켓', 'Asia/Bangkok'], ['thailand', 'Asia/Bangkok'], ['태국', 'Asia/Bangkok'],
    ['danang', 'Asia/Ho_Chi_Minh'], ['da nang', 'Asia/Ho_Chi_Minh'], ['다낭', 'Asia/Ho_Chi_Minh'], ['nhatrang', 'Asia/Ho_Chi_Minh'], ['nha trang', 'Asia/Ho_Chi_Minh'], ['나트랑', 'Asia/Ho_Chi_Minh'], ['hochiminh', 'Asia/Ho_Chi_Minh'], ['ho chi minh', 'Asia/Ho_Chi_Minh'], ['호치민', 'Asia/Ho_Chi_Minh'], ['hanoi', 'Asia/Ho_Chi_Minh'], ['하노이', 'Asia/Ho_Chi_Minh'], ['vietnam', 'Asia/Ho_Chi_Minh'], ['베트남', 'Asia/Ho_Chi_Minh'],
    ['seoul', 'Asia/Seoul'], ['서울', 'Asia/Seoul'], ['daegu', 'Asia/Seoul'], ['대구', 'Asia/Seoul'], ['busan', 'Asia/Seoul'], ['부산', 'Asia/Seoul'], ['korea', 'Asia/Seoul'], ['한국', 'Asia/Seoul'],
    ['tokyo', 'Asia/Tokyo'], ['도쿄', 'Asia/Tokyo'], ['osaka', 'Asia/Tokyo'], ['오사카', 'Asia/Tokyo'], ['japan', 'Asia/Tokyo'], ['일본', 'Asia/Tokyo'],
    ['bali', 'Asia/Makassar'], ['발리', 'Asia/Makassar'], ['singapore', 'Asia/Singapore'], ['싱가포르', 'Asia/Singapore'], ['kualalumpur', 'Asia/Kuala_Lumpur'], ['kuala lumpur', 'Asia/Kuala_Lumpur'], ['쿠알라룸푸르', 'Asia/Kuala_Lumpur'], ['cebu', 'Asia/Manila'], ['세부', 'Asia/Manila'], ['manila', 'Asia/Manila'], ['taipei', 'Asia/Taipei'], ['타이베이', 'Asia/Taipei'], ['hongkong', 'Asia/Hong_Kong'], ['hong kong', 'Asia/Hong_Kong'], ['홍콩', 'Asia/Hong_Kong'], ['shanghai', 'Asia/Shanghai'], ['상하이', 'Asia/Shanghai'], ['beijing', 'Asia/Shanghai'], ['베이징', 'Asia/Shanghai'], ['shenzhen', 'Asia/Shanghai'], ['선전', 'Asia/Shanghai'], ['심천', 'Asia/Shanghai']
  ];
  function tzForCity(text) {
    var s = String(text == null ? '' : text).toLowerCase().replace(/\s+/g, ' ');
    if (!s) return '';
    var sN = s.replace(/\s+/g, '');
    for (var i = 0; i < V394_TZ_RULES.length; i++) {
      var k = String(V394_TZ_RULES[i][0]);
      var kN = k.replace(/\s+/g, '');
      if (s.indexOf(k) >= 0 || (kN.length >= 4 && sN.indexOf(kN) >= 0)) return V394_TZ_RULES[i][1];
    }
    return '';
  }
  function cancelRuleOf(obj) {
    obj = obj || {};
    var raw = obj.cancelCutoffHours;
    var h = Number(raw);
    var never = (obj.cancelNoRefund === true || obj.cancelNoRefund === 'true' || raw === -1 || raw === '-1');
    if (!isFinite(h)) h = 0;
    if (never) return { mode: 'never', hours: 0, label: '예약 확정 후 취소·환불 불가', short: '취소 불가' };
    if (h <= 0) return { mode: 'none', hours: 0, label: '취소 제한 없음', short: '제한 없음' };
    h = Math.max(1, Math.min(720, Math.floor(h)));
    return { mode: 'before', hours: h, label: '방문 ' + h + '시간 전까지 취소 가능', short: h + '시간 전까지' };
  }
  function promoDiscountOf(shop) {
    shop = shop || {};
    var en = shop.promoBenefitEnabled;
    if (en === false || en === 'false' || en === 0 || en === '0') return { on: false, pct: 0, text: '' };
    var txt = String(shop.promoBenefitText || shop.couponText || '').trim();
    var pct = Number(shop.promoDiscountPct);
    if (!isFinite(pct)) pct = 0;
    pct = Math.max(0, Math.min(90, Math.round(pct)));
    if (!pct && txt) { var m = txt.match(/(\d+)\s*%/); if (m) pct = Math.max(0, Math.min(90, Number(m[1]) || 0)); }
    if (pct > 0) return { on: true, pct: pct, text: txt };
    if (txt) return { on: true, pct: 0, text: txt };
    return { on: false, pct: 0, text: '' };
  }
  function loadJson(k, def) { try { var raw = localStorage.getItem(k); if (raw == null) return def; var o = JSON.parse(raw); return o == null ? def : o; } catch (e) { return def; } }
  function saveJson(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); return true; } catch (e) { return false; } }
  /* v389 66-6: 유저 내 예약 — 거절됨/취소됨/완료됨 카드 삭제(로컬 숨김 목록 jb389_hidden_bookings_v1 · 서버 DELETE 지원 시 함께 호출) */
  function hiddenBookingMap() { var a = loadJson(LS.HIDDEN, []), m = {}; if (Array.isArray(a)) for (var i = 0; i < a.length; i++) m[String(a[i])] = 1; return m; }
  function hideBookingLocal(id) { id = String(id || ''); if (!id) return false; var a = loadJson(LS.HIDDEN, []); if (!Array.isArray(a)) a = []; if (a.indexOf(id) < 0) a.push(id); if (a.length > 300) a = a.slice(-300); saveJson(LS.HIDDEN, a); return true; }
  function deleteBookingServer(id) { try { if (isLive() && id) httpJson('DELETE', API_BASE + '/bookings/' + enc(id)).then(function () { }, function () { }); } catch (e) { } }
  function toast(m) {
    /* v397 90번: 오너 시트(z 100060)보다 위인 전용 토스트(#v397Toast z 100300)를 먼저 쓴다 */
    try {
      var omT = el('v381OwnerModal'); var svT = /저장되었습니다|저장하지 못했|입력해 주세요|가게 이름|할인가|시간표/.test(String(m || ''));
      if (typeof window.jb397Toast === 'function' && omT && !omT.hidden) {
        window.jb397Toast(m);
        try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.toast === 'function') JB_CH3_MESSENGER.toast(m); } catch (e0x) { }
        return;
      }
      if (typeof window.jb397Toast === 'function' && svT) { window.jb397Toast(m); return; }
    } catch (eT397) { }
    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.toast === 'function') { JB_CH3_MESSENGER.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e2) { }
  }
  function tier() {
    try { if (typeof window.jbGetTier === 'function') return String(window.jbGetTier() || '');
    } catch (e0) { }
    try { if (window.v318 && typeof window.v318.getTier === 'function') return String(window.v318.getTier() || ''); } catch (e1) { }
    try { return String(localStorage.getItem('jb318_tier') || ''); } catch (e2) { return ''; }
  }
  function isPremium() { return tier() === 'premium'; }
  function ch3M() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = ch3M(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function ch3Profile() { try { var s = ch3State(); return (s && s.profile) ? s.profile : null; } catch (e) { return null; } }
  function B385() { try { return window.jb385Booking || null; } catch (e) { return null; } }
  function b385Haptic(ms) {
    try { var b = B385(); if (b && typeof b.haptic === 'function') return b.haptic(ms || 25); } catch (e0) { }
    try { if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') return navigator.vibrate(Number(ms) || 25); } catch (e1) { }
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  HTTP (실서버) — API_BASE = june-bee-ai 워커
   * ------------------------------------------------------------------ */
  function sessionToken() {
    try { if (window.JB_CH3_SESSION) return String(window.JB_CH3_SESSION); } catch (e0) { }
    try { return String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function isLive() { return !!(sessionToken() && typeof fetch === 'function'); }
  function enc(x) { return encodeURIComponent(String(x == null ? '' : x)); }
  function appHeaders() {
    var h = { 'Content-Type': 'application/json', 'Accept': 'application/json' };
    var tk = sessionToken(); if (tk) h['Authorization'] = 'Bearer ' + tk;
    try { if (window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; } catch (e0) { }
    try { if (!h['X-JB-App-Token'] && window.AndroidBridge && typeof window.AndroidBridge.appToken === 'function') { var at = String(window.AndroidBridge.appToken() || ''); if (at) h['X-JB-App-Token'] = at; } } catch (e1) { }
    return h;
  }
  function httpJson(method, url, body) {
    if (typeof fetch !== 'function') return Promise.resolve({ ok: false, status: 0, error: 'network' });
    try {
      return fetch(url, { method: method, headers: appHeaders(), body: body === undefined ? undefined : JSON.stringify(body) }).then(function (res) {
        var st = (res && res.status) || 0;
        return res.text().then(function (tx) {
          var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e0) { j = null; }
          if (st >= 200 && st < 300 && (!j || j.ok !== false)) return { ok: true, status: st, data: j || {} };
          return { ok: false, status: st, error: (j && j.error) || ('http_' + st), detail: (j && j.detail) || '', field: (j && j.field) || '', message: (j && j.message) || '', reason: (j && j.reason) || '', limit: (j && j.limit) || 0, notified: (j && j.notified) || false, roomId: (j && j.roomId) || '', data: j, raw: tx ? String(tx).slice(0, 120) : '' };
        }, function () { return { ok: false, status: st, error: 'http_' + st }; });
      }, function () { return { ok: false, status: 0, error: 'network' }; });
    } catch (e1) { return Promise.resolve({ ok: false, status: 0, error: 'network' }); }
  }
  /* v394 A7: 워커 오류의 field · detail · limit 을 읽기 쉬운 한 줄로 (413 too_large 포함) */
  function fileErrDetail(r) {
    if (!r) return '';
    var out = [];
    if (r.field) out.push('항목: ' + String(r.field));
    if (r.detail) out.push(String(r.detail));
    if (Number(r.limit) > 0) out.push('한도: ' + String(Number(r.limit)).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '자');
    return out.join(' · ');
  }
  /* v397(워커 v82): 400 contact_not_allowed 의 field 를 한글 항목명으로 */
  function contactFieldLabel(f) {
    f = String(f || '');
    var m = { includedList: '포함', excludedList: '불포함', 'preCheck.requirements': '예약 전 확인사항 · 이용요건', 'preCheck.additionalInfo': '예약 전 확인사항 · 추가정보', 'preCheck.restrictions': '예약 전 확인사항 · 규정 및 제한사항', 'preCheck.itemsToBring': '예약 전 확인사항 · 준비물', 'preCheck.accessibility': '예약 전 확인사항 · 편의성 · 접근성', 'termsInfo.confirmGuide': '이용약관 · 예약확정 안내', 'termsInfo.cancelRefundGuide': '이용약관 · 취소 및 환불 규정', 'howToUse.validity': '사용방법 · 사용(교환) 유효기간', 'howToUse.hours': '사용방법 · 운영시간 · 입장 마감', 'howToUse.voucherType': '사용방법 · 바우처 종류', 'howToUse.meetingInfo': '사용방법 · 미팅 정보' };
    if (m[f]) return m[f];
    if (f.indexOf('includedList') === 0) return m.includedList;
    if (f.indexOf('excludedList') === 0) return m.excludedList;
    if (f.indexOf('preCheck.') === 0) return '예약 전 확인사항 (' + f.slice(9) + ')';
    if (f.indexOf('termsInfo.') === 0) return '이용약관 (' + f.slice(10) + ')';
    if (f.indexOf('howToUse.') === 0) return '사용방법 (' + f.slice(9) + ')';
    return f;
  }
  function apiErrText(r, fallback) {
    if (!r) return fallback || '요청을 처리하지 못했어요';
    if (r.status === 401 || r.error === 'unauthorized') return 'BeeChat 로그인이 필요해요';
    if (r.error === 'rate_limited') return '잠시 후 다시 시도해 주세요';
    if (r.error === 'contact_not_allowed') {
      var cf = contactFieldLabel(r.field || r.detail || '');
      return (r.message ? String(r.message) : CONTACT_MSG) + (cf ? ' · 연락처가 들어간 항목: ' + cf + ' — 그 항목의 연락처를 지우고 다시 저장해 주세요' : '');
    }
    if (r.error === 'network' || r.status === 0) return '인터넷 연결을 확인해 주세요';
    if (r.error === 'owner_required') return '사장님만 할 수 있어요';
    if (r.error === 'permission_denied') return '권한이 꺼져 있어요';
    if (r.error === 'forbidden') return '권한이 없어요';
    if (r.error === 'not_found') return '찾을 수 없어요';
    if (r.error === 'too_large' || r.status === 413) {
      var baseT = r.message ? String(r.message) : '파일 용량이 커서 저장할 수 없어요';
      var dd = fileErrDetail(r);
      return baseT + (dd ? ' · ' + dd : ' · GIF는 1.1MB 이하(1,500,000자)만 올릴 수 있어요');
    }
    if (r.message) return String(r.message) + (r.field ? ' (' + String(r.field) + ')' : '');
    if (r.detail) return (fallback || '요청을 처리하지 못했어요') + ' · ' + String(r.detail);
    return fallback || '요청을 처리하지 못했어요';
  }

  /* ------------------------------------------------------------------ *
   *  API 함수 (실서버 전용 · 로컬 시드/폴백 없음)
   * ------------------------------------------------------------------ */
  function ownerMe() {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('GET', API_BASE + '/owner/me').then(function (r) {
      if (r.ok && r.data && typeof r.data.owner === 'boolean' && Array.isArray(r.data.shops)) return { ok: true, owner: !!r.data.owner, isOwner: r.data.isOwner === true, ownerFlag: r.data.ownerFlag === true, shopCount: Number(r.data.shopCount) || r.data.shops.length, hasShop: r.data.shops.length > 0, shops: r.data.shops, live: true };
      return r;
    });
  }
  function ownerPinIssue(shopId) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    var body = {}; if (shopId) body.shopId = String(shopId);
    return httpJson('POST', API_BASE + '/owner/pin/issue', body).then(function (r) {
      if (r.ok && r.data && r.data.code) return { ok: true, code: String(r.data.code), shopId: r.data.shopId, exp: r.data.exp, live: true };
      return r;
    });
  }
  function ownerClaim(code) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('POST', API_BASE + '/owner/claim', { code: String(code || '').trim() }).then(function (r) {
      if (r.ok && r.data && r.data.shop && typeof r.data.shop === 'object') return { ok: true, owner: true, shop: r.data.shop, live: true };
      return r;
    });
  }
  function ownerShopPut(body) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    /* v401 106·56번: 서버 직원 계정(shop.role==='staff')은 PUT 대신 PATCH /owner/shop 으로 권한 그룹 하나씩만 저장 */
    if (isServerStaff()) { try { if (window.jb401Staff && typeof window.jb401Staff.staffSave === 'function') return window.jb401Staff.staffSave(body); } catch (eS401b) { } }
    return httpJson('PUT', API_BASE + '/owner/shop', body).then(function (r) {
      if (r.ok && r.data && r.data.shop && typeof r.data.shop === 'object') return { ok: true, shop: r.data.shop, live: true };
      return r;
    });
  }
  /* v392: httpJson 은 본문을 r.data 에 담아 돌려준다 — 새 API 는 본문 필드를 최상위로 펼쳐 반환 */
  function unwrapData(r) {
    if (r && r.ok && r.data && typeof r.data === 'object') {
      var o = r.data; o.ok = true; o.httpStatus = r.status; return o;
    }
    return r;
  }
  /* v392 71번: 가게 내려두기/다시 공개 · 삭제 (워커 v78) */
  function ownerShopGet(shopId) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('GET', API_BASE + '/owner/shop' + (shopId ? ('?shopId=' + enc(shopId)) : '')).then(unwrapData);
  }
  function ownerShopPatch(body) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('PATCH', API_BASE + '/owner/shop', body || {}).then(unwrapData);
  }
  function ownerShopDelete(shopId) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('DELETE', API_BASE + '/owner/shop' + (shopId ? ('?shopId=' + enc(shopId)) : ''), shopId ? { shopId: shopId } : {}).then(unwrapData);
  }
  /* v393 74번(다중 지점): 새 가게 추가 — POST /owner/shop (워커 v79 가정 · 미지원이면 호출부에서 안내 메시지) */
  function ownerShopCreate(payload) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('POST', API_BASE + '/owner/shop', payload || {}).then(function (r) {
      var u = unwrapData(r);
      if (u && u.ok && u.shop && typeof u.shop === 'object') return u;
      if (u && u.ok && u.shopId && !u.shop) { u.shop = { shopId: u.shopId, name: (payload && payload.name) || '', status: u.status || '' }; return u; }
      if (u && u.ok && u.id && !u.shop) { u.shop = { shopId: u.id, name: (payload && payload.name) || '', status: u.status || '' }; return u; }
      return u;
    });
  }
  /* v396 P0 다중 지점: 목록 GET /owner/shops → { ok, shops, count } (active | paused | pending) */
  function ownerShopsList() {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('GET', API_BASE + '/owner/shops').then(function (r) {
      var u = unwrapData(r);
      if (u && u.ok && Array.isArray(u.shops)) { u.count = Number(u.count) || u.shops.length; return u; }
      return u;
    });
  }
  /* v396 78번: 가게 사진 R2 분리 업로드 POST /owner/media — 반환 url 또는 file 로 /media/shops/:shopId/:file */
  function ownerMediaUpload(shopId, dataUrl, meta) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    meta = meta || {};
    /* v397(워커 v82 대조): 요청은 정확히 { shopId, dataUrl } 만 — mime/name/kind 등 extra 키 제거
       응답 200: { ok, id, shopId, key, url, contentType, size } → url 최우선, 없으면 key 로 /media/shops/:shopId/:file 구성 */
    var body = { shopId: String(shopId || ''), dataUrl: String(dataUrl || '') };
    return httpJson('POST', API_BASE + '/owner/media', body).then(function (r) {
      var u = unwrapData(r);
      if (u && u.ok) {
        var url = String(u.url || u.mediaUrl || (u.media && u.media.url) || '');
        var file = String(u.file || u.key || (u.media && (u.media.file || u.media.key)) || '');
        if (!url && file) url = API_BASE + '/media/shops/' + enc(shopId) + '/' + enc(String(file).replace(/^shops\/[^\/]+\//, ''));
        if (url && url.charAt(0) === '/') url = API_BASE + url;
        u.url = url; u.file = file;
      }
      return u;
    });
  }
  /* v392 68번: 무료 홍보 게시판 (/promo-posts) — 워커 v78 실서버 계약 */
  function promoPostsList(mine) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('GET', API_BASE + '/promo-posts' + (mine ? '?mine=1' : '')).then(unwrapData);
  }
  function promoPostGet(id) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('GET', API_BASE + '/promo-posts/' + enc(id)).then(unwrapData);
  }
  function promoPostCreate(payload) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('POST', API_BASE + '/promo-posts', payload || {}).then(unwrapData);
  }
  function promoPostPatch(id, status) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('PATCH', API_BASE + '/promo-posts/' + enc(id), { status: status }).then(unwrapData);
  }
  function promoPostDelete(id) {
    if (!isLive()) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('DELETE', API_BASE + '/promo-posts/' + enc(id)).then(unwrapData);
  }
  /* v394 워커 v79: 무료 홍보 예약 요청 · 작성자 요청함 */
  function promoPostRequest(id, payload) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('POST', API_BASE + '/promo-posts/' + enc(id) + '/request', payload || {}).then(unwrapData);
  }
  function promoPostRequests(id) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('GET', API_BASE + '/promo-posts/' + enc(id) + '/requests').then(unwrapData);
  }
  function promoPostRequestAct(id, reqId, body) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('PATCH', API_BASE + '/promo-posts/' + enc(id) + '/requests/' + enc(reqId), body || {}).then(unwrapData);
  }
  function shopsList(q) {
    q = q || {};
    return httpJson('GET', API_BASE + '/shops?city=' + enc(q.city || '') + '&category=' + enc((q.category && q.category !== 'all') ? q.category : '')).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.shops)) return { ok: true, shops: r.data.shops, count: r.data.shops.length, live: true };
      return r;
    });
  }
  function shopGet(shopId) {
    return httpJson('GET', API_BASE + '/shops/' + enc(shopId)).then(function (r) {
      if (r.ok && r.data && r.data.shop && typeof r.data.shop === 'object') return { ok: true, shop: r.data.shop, live: true };
      return r;
    });
  }
  function getSchedule(shopId, sectionId, from, to) {
    var url = API_BASE + '/shops/' + enc(shopId) + '/schedule?sectionId=' + enc(sectionId || '') + '&from=' + enc(from || '') + '&to=' + enc(to || '');
    return httpJson('GET', url).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.days)) return { ok: true, shopId: r.data.shopId || shopId, sectionId: r.data.sectionId || '', from: r.data.from || from, to: r.data.to || to, days: r.data.days, updatedAt: r.data.updatedAt || 0, live: true };
      return r;
    });
  }
  /* v416 ①: 워커는 PUT /owner/schedule 의 dates[] 를 최대 31건까지 한 번에 저장한다 —
     date 자리에 [{date, slots}, …] 배열을 넘기면 일괄 저장(마지막 인자 slots 는 무시). 문자열이면 기존처럼 하루 저장 */
  function putSchedule(shopId, sectionId, date, slots) {
    /* v401 56번: 직원 계정은 schedule 권한이 켜져 있을 때만 — 꺼져 있으면 요청 자체를 보내지 않는다 */
    if (isServerStaff() && !staffPerm('schedule')) { try { toast('권한이 꺼져 있어요'); } catch (eS401) { } return Promise.resolve({ ok: false, status: 403, error: 'permission_denied', permission: 'schedule' }); }
    var list = [];
    if (Object.prototype.toString.call(date) === '[object Array]') {
      for (var i = 0; i < date.length; i++) {
        var e = date[i] || {};
        list.push({ date: String(typeof e === 'string' ? e : (e.date || '')), slots: Array.isArray(e && e.slots) ? e.slots : (Array.isArray(slots) ? slots : []) });
      }
    } else {
      list.push({ date: String(date || ''), slots: Array.isArray(slots) ? slots : [] });
    }
    if (!list.length) return Promise.resolve({ ok: false, status: 400, error: 'bad_fields', field: 'dates' });
    if (list.length > 31) return Promise.resolve({ ok: false, status: 400, error: 'bad_fields', field: 'dates' });
    var body = { shopId: shopId, sectionId: sectionId, dates: list };
    return httpJson('PUT', API_BASE + '/owner/schedule', body).then(function (r) {
      if (r.ok && r.data && (typeof r.data.savedDays === 'number' || Array.isArray(r.data.days))) return { ok: true, shopId: r.data.shopId || shopId, sectionId: r.data.sectionId || sectionId, savedDays: r.data.savedDays || list.length, days: r.data.days || [], batch: list.length, live: true };
      return r;
    });
  }
  function createBooking(payload) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('POST', API_BASE + '/bookings', payload).then(function (r) {
      if (r.ok && r.data && r.data.booking && r.data.booking.bookingId) return { ok: true, booking: r.data.booking, roomId: r.data.roomId || r.data.booking.roomId || '', push: r.data.push || '', live: true };
      return r;
    });
  }
  function mineBookings(q) {
    q = q || {};
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('GET', API_BASE + '/bookings/mine?status=' + enc(q.status || '') + '&limit=' + enc(q.limit || 30)).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) return { ok: true, items: r.data.items, count: r.data.items.length, live: true };
      return r;
    });
  }
  function ownerBookings(shopId, q) {
    q = q || {};
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    var url = API_BASE + '/owner/bookings?shopId=' + enc(shopId || '') + '&status=' + enc(q.status || 'all') + '&limit=' + enc(q.limit || 100);
    return httpJson('GET', url).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) return { ok: true, items: r.data.items, count: r.data.items.length, live: true };
      return r;
    });
  }
  function bookingAction(id, action, extra) {
    extra = extra || {};
    var body = { action: String(action || '') };
    if (extra.proposedDate) body.proposedDate = String(extra.proposedDate);
    if (extra.proposedTime) body.proposedTime = String(extra.proposedTime);
    if (extra.message) body.message = String(extra.message).slice(0, 200);
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('POST', API_BASE + '/bookings/' + enc(id) + '/action', body).then(function (r) {
      if (r.ok && r.data && r.data.booking && r.data.booking.bookingId) return { ok: true, booking: r.data.booking, roomId: r.data.roomId || r.data.booking.roomId || '', push: r.data.push || '', live: true };
      return r;
    });
  }
  function roomMessages(roomId) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('GET', API_BASE + '/booking-rooms/' + enc(roomId) + '/messages').then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.messages)) return { ok: true, roomId: roomId, role: r.data.role || '', messages: r.data.messages, booking: r.data.booking || null, shopName: r.data.shopName || '', shopId: r.data.shopId || '', status: r.data.status || '', closed: !!r.data.closed, readOnly: !!r.data.readOnly, seq: r.data.seq || 0, data: r.data, live: true };
      return r;
    });
  }
  function roomSend(roomId, text) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('POST', API_BASE + '/booking-rooms/' + enc(roomId) + '/messages', { text: String(text || '') }).then(function (r) {
      if (r.ok && r.data && r.data.message) return { ok: true, message: r.data.message, seq: r.data.seq || 0, live: true };
      return r;
    });
  }
  /* v396 81번(워커 v80): 대화방을 열면 읽음 처리 POST /booking-rooms/:roomId/read */
  function roomRead(roomId) {
    if (!isLive() || !roomId) return Promise.resolve({ ok: false, error: 'offline' });
    return httpJson('POST', API_BASE + '/booking-rooms/' + enc(roomId) + '/read', {}).then(unwrapData);
  }
  function createScheduleMsg(p) {
    p = p || {};
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    var body = { text: String(p.text || ''), sendAt: Number(p.sendAt) || 0, autoTranslate: !!p.autoTranslate };
    if (p.lang) body.lang = String(p.lang);
    if (p.translatedText) body.translatedText = String(p.translatedText);
    if (p.roomId) {
      return httpJson('POST', API_BASE + '/ch3/rooms/' + enc(p.roomId) + '/schedule', body).then(function (r) {
        if (r.ok && r.data && r.data.scheduled && typeof r.data.scheduled === 'object') return { ok: true, roomId: r.data.roomId || p.roomId, scheduled: r.data.scheduled, live: true };
        return r;
      });
    }
    body.targetUid = String(p.targetUid || '');
    return httpJson('POST', API_BASE + '/ch3/schedule', body).then(function (r) {
      if (r.ok && r.data && r.data.scheduled && typeof r.data.scheduled === 'object') return { ok: true, roomId: r.data.roomId || '', roomCreated: !!r.data.roomCreated, scheduled: r.data.scheduled, live: true };
      return r;
    });
  }
  function listScheduleMsgs() {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('GET', API_BASE + '/ch3/schedule').then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) return { ok: true, items: r.data.items, count: r.data.items.length, live: true };
      return r;
    });
  }
  function listRoomScheduleMsgs(roomId) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('GET', API_BASE + '/ch3/rooms/' + enc(roomId) + '/schedule').then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) return { ok: true, roomId: roomId, items: r.data.items, count: r.data.items.length, live: true };
      return r;
    });
  }
  function cancelScheduleMsg(id) {
    if (!isLive()) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    return httpJson('DELETE', API_BASE + '/ch3/schedule/' + enc(id)).then(function (r) {
      if (r.ok && r.data && ('cancelled' in r.data || 'id' in r.data)) return { ok: true, id: id, cancelled: r.data.cancelled !== false, live: true };
      return r;
    });
  }

  /* ------------------------------------------------------------------ *
   *  디지털 명함 · 위치 · 지도 · 택시 · 복사 · 금액
   * ------------------------------------------------------------------ */
  function myNickname() {
    var p = ch3Profile();
    if (p && p.nickname) return String(p.nickname);
    try { if (typeof window.jbGetName === 'function') { var n = String(window.jbGetName() || ''); if (n) return n; } } catch (e0) { }
    return '여행자';
  }
  function normalizeContacts(arr) {
    var out = [];
    if (!Array.isArray(arr)) return out;
    for (var i = 0; i < arr.length && out.length < 6; i++) {
      var x = arr[i]; if (!x) continue;
      if (typeof x === 'string') { var s0 = String(x).trim().slice(0, 60); if (s0) out.push({ label: '', value: s0 }); continue; }
      var v = x.value || x.val || x.text || x.id || '';
      var lb = x.label || x.type || x.kind || '';
      if (v) out.push({ label: String(lb).slice(0, 20), value: String(v).slice(0, 60) });
    }
    return out;
  }
  function myUserCard() {
    var d = null;
    try { if (window.jb376Card && typeof jb376Card.defaultEntry === 'function') d = jb376Card.defaultEntry(); } catch (e0) { }
    if (!d) { try { if (window.jb376Card && typeof jb376Card.loadMy === 'function') { var arr = jb376Card.loadMy(); if (arr && arr.length) d = arr.filter(function (x) { return x && x.isDefault; })[0] || arr[0]; } } catch (e1) { } }
    if (!d) { try { if (window.jb373Card && typeof jb373Card.myCardData === 'function') { var m = jb373Card.myCardData(); if (m && (m.name || m.tagline)) d = m; } } catch (e2) { } }
    var prof = ch3Profile();
    var lang = 'ko'; try { lang = String(localStorage.getItem('ui_lang_v1') || (navigator.language || 'ko')).slice(0, 2).toLowerCase(); } catch (e3) { }
    var name = (d && String(d.name || '').trim()) || myNickname();
    return {
      name: name.slice(0, 40), tagline: String((d && d.tagline) || '').slice(0, 80), city: String((d && d.city) || '').slice(0, 40),
      country: String((d && d.country) || 'KR').slice(0, 8), lang: lang, contacts: normalizeContacts(d && d.contacts),
      auto: !(d && String(d.name || '').trim()) && !(prof && prof.nickname)
    };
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
  function distanceKm(a, b) {
    if (!a || !b || a.lat == null || b.lat == null) return null;
    var toR = Math.PI / 180;
    var dLat = (b.lat - a.lat) * toR, dLng = (b.lng - a.lng) * toR;
    var la1 = a.lat * toR, la2 = b.lat * toR;
    var h = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(la1) * Math.cos(la2) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
    return 6371 * 2 * Math.atan2(Math.sqrt(h), Math.sqrt(1 - h));
  }
  function distLabel(shop) {
    var me = myLoc(); if (!me || !shop || shop.lat == null || shop.lng == null) return '';
    var km = distanceKm(me, { lat: Number(shop.lat), lng: Number(shop.lng) });
    if (km == null) return '';
    if (km < 1) return Math.max(10, Math.round(km * 1000 / 10) * 10) + 'm';
    return (Math.round(km * 10) / 10) + 'km';
  }
  function openExt(u) {
    var s = String(u || ''); if (!s) return false;
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function') { var r = window.AndroidBridge.openExternal(s); if (r || r === undefined) { /* bridge 는 '' 반환 */ } } } catch (e0) { }
    try { if (window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function') { window.AndroidNative.openExternalUrl(s); return true; } } catch (e1) { }
    try { window.open(s, '_blank'); return true; } catch (e2) { }
    try { location.href = s; return true; } catch (e3) { }
    return false;
  }
  /* v393 74번-3: 좌표 검증 · 지도 링크 좌표 추출 · 핀 우선(구글 지도 검색) 링크 */
  function validLatLng(lat, lng) {
    lat = Number(lat); lng = Number(lng);
    if (!isFinite(lat) || !isFinite(lng)) return false;
    if (Math.abs(lat) > 90 || Math.abs(lng) > 180) return false;
    if (lat === 0 && lng === 0) return false;
    return true;
  }
  function mapCoordsOf(shop) {
    if (!shop) return null;
    var lat = (shop.lat === 0 || shop.lat) ? Number(shop.lat) : NaN, lng = (shop.lng === 0 || shop.lng) ? Number(shop.lng) : NaN;
    if (validLatLng(lat, lng)) return { lat: lat, lng: lng };
    try { var bb = B385(); var c = (bb && bb.parseCoordsFromText) ? bb.parseCoordsFromText(shop.mapUrl || '') : null; if (c && validLatLng(c.lat, c.lng)) return { lat: Number(c.lat), lng: Number(c.lng) }; } catch (e0) { }
    return null;
  }
  function mapQueryOf(shop) {
    var c = mapCoordsOf(shop);
    if (c) return c.lat + ',' + c.lng;
    var addr = String((shop && (shop.localAddress || shop.address)) || '').trim();
    if (addr) return addr;
    var nm = String((shop && shop.name) || '').trim(), ct = String((shop && (shop.city || shop.region)) || '').trim();
    return (nm + (ct ? ' ' + ct : '')).trim();
  }
  function googleMapUrl(shop) {
    if (!shop) return '';
    var q = mapQueryOf(shop);
    if (!q) return '';
    return 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
  }
  function googleMapDirUrl(shop) {
    var c = mapCoordsOf(shop);
    if (!c) return '';
    return 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(c.lat + ',' + c.lng);
  }
  function openMap(shop) {
    if (!shop) return false;
    var c = mapCoordsOf(shop);
    try {
      /* 한국·중국 가게(좌표 기준)는 기존 3-way 지도 선택 유지. 해외는 구글 지도 핀 우선(현재 위치만 뜨는 dir_action=navigate 제거) */
      if (window.jb374Map && typeof jb374Map.open === 'function' && c) {
        var reg = typeof jb374Map.regionOf === 'function' ? jb374Map.regionOf(c.lat, c.lng) : 'world';
        if (reg === 'kr' || reg === 'cn') { if (jb374Map.open({ lat: c.lat, lng: c.lng, q: shop.name || '' })) return true; }
      }
    } catch (e0) { }
    var u = googleMapUrl(shop);
    if (!u) { toast('지도 정보가 없어요'); return false; }
    var dir = googleMapDirUrl(shop);
    window.__v393MapLast = { url: u, dir: dir, coords: c, query: mapQueryOf(shop) };
    return openExt(u);
  }
  function taxiUrlGrab(shop) {
    var lat = shop && shop.lat != null ? shop.lat : '', lng = shop && shop.lng != null ? shop.lng : '';
    var addr = (shop && (shop.localAddress || shop.address || shop.name)) || '';
    var u = 'grab://open?screenType=BOOKING';
    if (lat !== '') u += '&dropoffLatitude=' + enc(lat) + '&dropoffLongitude=' + enc(lng);
    u += '&dropoffAddress=' + enc(addr);
    return u;
  }
  function taxiUrlBolt(shop) {
    var lat = shop && shop.lat != null ? shop.lat : '', lng = shop && shop.lng != null ? shop.lng : '';
    var addr = (shop && (shop.localAddress || shop.address || shop.name)) || '';
    var u = 'https://bolt.eu/';
    if (lat !== '') u += '?dropoff[latitude]=' + enc(lat) + '&dropoff[longitude]=' + enc(lng) + '&dropoff[address]=' + enc(addr);
    return u;
  }
  /* v393 74번-2: 국가별 택시 부르기 — 가게 country 우선, 없으면 city/region 으로 판별 */
  function shopCountryOf(shop) {
    var raw = String((shop && (shop.country || shop.countryCode || shop.country_code)) || '').toLowerCase().trim();
    if (/^(th|tha|thailand)$/.test(raw)) return 'th';
    if (/^(vn|vnm|vietnam)$/.test(raw)) return 'vn';
    if (/^(kr|kor|south korea|korea)$/.test(raw)) return 'kr';
    if (/^(jp|jpn|japan)$/.test(raw)) return 'jp';
    var t = String((shop && (shop.city || shop.region)) || '').toLowerCase();
    if (/태국|방콕|파타야|치앙마이|푸켓|bangkok|pattaya|chiang|phuket|thailand/.test(t)) return 'th';
    if (/베트남|다낭|나트랑|호치민|하노이|vietnam|da ?nang|nha ?trang|hanoi|ho ?chi ?minh|saigon/.test(t)) return 'vn';
    if (/한국|대한민국|서울|부산|대구|인천|제주|korea|seoul|busan|daegu|incheon|jeju/.test(t)) return 'kr';
    if (/일본|도쿄|오사카|후쿠오카|교토|삿포로|japan|tokyo|osaka|fukuoka|kyoto|sapporo/.test(t)) return 'jp';
    return 'etc';
  }
  var TAXI_BY_COUNTRY = {
    th: [['grab', 'Grab'], ['bolt', 'Bolt']],
    vn: [['grab', 'Grab'], ['xanhsm', 'Xanh SM']],
    kr: [['kakaot', '카카오 T'], ['uber', 'Uber']],
    jp: [['go', 'GO'], ['uber', 'Uber']],
    etc: [['uber', 'Uber']]
  };
  function taxiOptionsFor(shop) { var c = shopCountryOf(shop); return { country: c, list: TAXI_BY_COUNTRY[c] || TAXI_BY_COUNTRY.etc }; }
  function shopHasDest(shop) { if (!shop) return false; if (mapCoordsOf(shop)) return true; return !!String(shop.localAddress || shop.address || '').trim(); }
  function taxiLinksFor(provider, shop) {
    var c = mapCoordsOf(shop);
    var lat = c ? c.lat : '', lng = c ? c.lng : '';
    var addr = String((shop && (shop.localAddress || shop.address)) || '').trim();
    var name = String((shop && shop.name) || '').trim();
    var label = name || addr || '목적지';
    var out = { deep: '', web: '' };
    if (provider === 'grab') {
      var g = 'grab://open?screenType=BOOKING';
      if (lat !== '') g += '&dropoffLatitude=' + enc(lat) + '&dropoffLongitude=' + enc(lng);
      if (addr) g += '&dropoffAddress=' + enc(addr);
      out.deep = g; out.web = 'https://ride.grab.com/';
    } else if (provider === 'bolt') {
      var b = 'https://bolt.eu/';
      var qs = [];
      if (lat !== '') { qs.push('dropoff[latitude]=' + enc(lat)); qs.push('dropoff[longitude]=' + enc(lng)); }
      if (addr) qs.push('dropoff[address]=' + enc(addr));
      if (qs.length) b += '?' + qs.join('&');
      out.web = b;
    } else if (provider === 'uber') {
      var ub = 'https://m.uber.com/ul/?action=setPickup&pickup=my_location';
      if (lat !== '') ub += '&dropoff[latitude]=' + enc(lat) + '&dropoff[longitude]=' + enc(lng) + '&dropoff[nickname]=' + enc(label);
      else if (addr) ub += '&dropoff[formatted_address]=' + enc(addr) + '&dropoff[nickname]=' + enc(label);
      out.web = ub;
    } else if (provider === 'kakaot') {
      var k = 'kakaot://route?';
      if (lat !== '') k += 'ep=' + enc(lat + ',' + lng) + '&epname=' + enc(label); else k += 'epname=' + enc(addr || label);
      out.deep = k;
      out.web = (lat !== '') ? ('https://map.kakao.com/link/to/' + enc(label) + ',' + enc(lat) + ',' + enc(lng)) : ('https://map.kakao.com/?q=' + enc(addr || label));
    } else if (provider === 'xanhsm') {
      out.web = 'https://www.xanhsm.com/';
    } else if (provider === 'go') {
      out.web = 'https://go.mobile/';
    }
    return out;
  }
  function openTaxi(provider, shop) {
    var links = taxiLinksFor(provider, shop);
    var target = links.deep || links.web;
    if (!target) { toast('이 국가에서 쓸 수 있는 택시 앱이 없어요'); return false; }
    window.__v393TaxiLast = { provider: provider, deep: links.deep, web: links.web, shopId: shop && shop.shopId || '' };
    openExt(target);
    if (links.deep && links.web) {
      try { setTimeout(function () { try { if (!document.hidden) openExt(links.web); } catch (e0) { } }, 1200); } catch (e1) { }
    }
    return true;
  }
  function openTaxiSheet(shop) {
    if (!shop) return false;
    var opt = taxiOptionsFor(shop);
    var can = shopHasDest(shop);
    var h = headHtml('택시 부르기 · ' + (shop.name || ''), 'closeTaxiSheet');
    h += '<p class="v381Sub">' + esc((shop.localAddress || shop.address || shop.name || '')) + (can ? '' : ' · 주소나 좌표가 없어요') + '</p>';
    h += '<div class="v393TaxiList" id="v393TaxiList" data-country="' + esc(opt.country) + '">';
    for (var i = 0; i < opt.list.length; i++) {
      var k = opt.list[i][0], lb = opt.list[i][1];
      h += '<button type="button" class="v393TaxiOpt" data-v381-act="taxiGo" data-provider="' + esc(k) + '"' + (can ? '' : ' disabled aria-disabled="true"') + '>' +
        '<b>' + esc(lb) + '</b><small>' + (can ? '이 가게 목적지로 바로 열기' : '주소·좌표가 없어 사용할 수 없어요') + '</small></button>';
    }
    h += '</div><div class="v386SheetNote">목적지 좌표·현지 주소를 앱 링크에 담아 열어요 · 앱이 없으면 웹으로 이어서 열려요</div>';
    h += '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closeTaxiSheet">닫기</button>';
    overlay('v393TaxiSheet', h);
    if (!can) toast('주소·좌표가 없어 택시를 부를 수 없어요');
    return true;
  }
  function legacyCopy(s, okMsg) {
    try {
      var ta = document.createElement('textarea'); ta.value = s; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.left = '-9999px';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); toast(okMsg || '복사했어요'); return true;
    } catch (e1) { toast('복사하지 못했어요'); return false; }
  }
  function copyText(txt, okMsg) {
    var s = String(txt || '');
    if (!s) { toast('복사할 주소가 없어요'); return false; }
    try {
      if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
        var pr = navigator.clipboard.writeText(s);
        if (pr && typeof pr.then === 'function') pr.then(function () { toast(okMsg || '복사했어요'); }, function () { legacyCopy(s, okMsg); });
        else toast(okMsg || '복사했어요');
        return true;
      }
    } catch (e0) { }
    return legacyCopy(s, okMsg);
  }
  function premiumDiscountPct(shop) {
    if (!isPremium() || !shop) return 0;
    var t = String(shop.couponText || '');
    var m = t.match(/(\d+)\s*%/);
    if (m) return Math.min(50, Math.max(0, Number(m[1])));
    return t ? 10 : 0;
  }
  function money(amount, cur) { return comma(amount) + ' ' + String(cur || 'THB').toUpperCase(); }
  /* =====================================================================
     v397 85번: 품목 할인가(salePrice) — 워커 v82 확정 계약
       · 품목: discountEnabled === true && 0 < salePrice < price → 유저 예약가 = salePrice
       · 예약 카드 스냅샷 5필드: originalPrice · salePrice · discountPct · discountEnabled · discountApplied
       · 서버가 POST /bookings 시 강제 계산한 discountApplied === true 일 때만 취소선 표시
         (클라이언트가 discountPct 로 금액을 재계산하지 않는다 · 레거시는 originalPrice = unitPrice 폴백 · 취소선 없음)
     ===================================================================== */
  function itemHasDiscount(it) {
    if (!it) return false;
    var on = (it.discountEnabled === true || it.discountEnabled === 'true');
    var pr = Number(it.price) || 0, sp = Number(it.salePrice) || 0;
    return !!(on && !it.quoteOnly && pr > 0 && sp > 0 && sp < pr);
  }
  function itemSalePrice(it) {
    if (itemHasDiscount(it)) return Math.round(Number(it.salePrice));
    return Number(it && it.price) || 0;
  }
  function discSnap(b) {
    b = b || {};
    var unit = Number(b.unitPrice) || 0;
    var orig = Number(b.originalPrice);
    var hasOrig = (b.originalPrice != null && b.originalPrice !== '' && isFinite(orig) && orig > 0);
    var origUnit = hasOrig ? orig : unit; /* 레거시(discountApplied 없음·false) → originalPrice = unitPrice 폴백 */
    var party = Math.max(1, Number(b.partySize) || 1);
    var total = Number(b.totalPrice) || 0;
    var applied = (b.discountApplied === true || b.discountApplied === 'true');
    var sale = Number(b.salePrice) || 0;
    var pct = Math.round(Number(b.discountPct) || 0);
    var dEn = (b.discountEnabled === true || b.discountEnabled === 'true');
    var origTotal = Math.round(origUnit * party);
    var show = !!(applied && !b.quoteOnly && total > 0 && origTotal > total);
    return { originalPrice: origUnit, salePrice: sale, discountPct: pct, discountEnabled: dEn, discountApplied: applied, show: show, unitPrice: unit, totalPrice: total, origTotal: origTotal, partySize: party, currency: b.currency || 'THB' };
  }
  function discAppliedOf(b) { return discSnap(b).show; }
  function origTotalOf(b) { return discSnap(b).origTotal; }
  function discPriceHtml(b) {
    var d = discSnap(b);
    if (d.show) {
      return '<span class="v397DiscWrap" data-disc-applied="1"><s class="v397Orig">' + esc(money(d.origTotal, d.currency)) + '</s> <b class="v397SaleAmt">' + esc(money(d.totalPrice, d.currency)) + '</b>' + (d.discountPct > 0 ? ' <em class="v397DiscBadge">' + d.discountPct + '% 할인</em>' : '') + '</span>';
    }
    return '<span class="v397DiscWrap" data-disc-applied="0">' + esc(money(d.totalPrice, d.currency)) + '</span>';
  }
  function discUnitHtml(b) {
    var d = discSnap(b);
    if (d.show && d.originalPrice > d.unitPrice) {
      return '<span class="v397DiscWrap" data-disc-applied="1"><s class="v397Orig">' + esc(money(d.originalPrice, d.currency)) + '</s> <b class="v397SaleAmt">' + esc(money(d.unitPrice, d.currency)) + '</b></span>';
    }
    return '<span class="v397DiscWrap" data-disc-applied="0">' + esc(money(d.unitPrice, d.currency)) + '</span>';
  }
  function discPriceText(b) {
    var d = discSnap(b);
    if (!d.show) return money(d.totalPrice, d.currency);
    return money(d.origTotal, d.currency) + ' → ' + money(d.totalPrice, d.currency) + (d.discountPct > 0 ? ' (' + d.discountPct + '% 할인)' : '');
  }
  function contactScore(text) {
    /* v384 ③(30번): 강화 CONTACT_RES 필터(전각숫자·우회 구분기호·+66/+84·인스타·오픈카톡·위챗·WhatsApp·LINE·링크) — modules/v384-promo.js */
    try { if (window.jb384Promo && typeof window.jb384Promo.contactScore === 'function') return !!window.jb384Promo.contactScore(text); } catch (eHP) { }
    var res = [
      /(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)\d{3,4}[\s.-]\d{4}/, /\d{9,}/, /(https?:\/\/|www\.)/i,
      /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/,
      /(kakao|카카오|카톡|line\s*id|whatsapp|wechat|zalo|telegram|오픈채팅|오픈톡|t\.me|wa\.me|lin\.ee|open\.kakao|pf\.kakao)/i, /@[A-Za-z0-9_.]{3,}/
    ];
    for (var i = 0; i < res.length; i++) { try { if (res[i].test(String(text || ''))) return true; } catch (e0) { } }
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  오버레이 공통
   * ------------------------------------------------------------------ */
  function overlay(id, inner) {
    var o = el(id);
    var wasOpen = !!(o && !o.hidden);
    var prevSt = 0, prevSt2 = 0;
    if (o) {
      /* v396 ⑦: 오너 모드 리렌더 시 스크롤 튐 방지 — scrollTop 저장→복원 */
      try { var ps = o.querySelector('.v381Sheet'); if (ps) prevSt = ps.scrollTop || 0; } catch (eS0) { }
      try { prevSt2 = o.scrollTop || 0; } catch (eS1) { }
    }
    if (!o) {
      o = document.createElement('div'); o.id = id; o.className = 'v381Overlay';
      o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true');
      (document.body || document.documentElement).appendChild(o);
      o.addEventListener('click', function (ev) { try { if (ev && ev.target === o) closeOverlay(id); } catch (e0) { } }, false);
    }
    o.innerHTML = '<div class="v381Sheet" data-v381-stop="1">' + inner + '</div>';
    o.hidden = false;
    if (wasOpen && (prevSt > 0 || prevSt2 > 0)) {
      try { var ns = o.querySelector('.v381Sheet'); if (ns && prevSt > 0) ns.scrollTop = prevSt; } catch (eR0) { }
      try { if (prevSt2 > 0) o.scrollTop = prevSt2; } catch (eR1) { }
      try { setTimeout(function () { try { var o2 = el(id); if (!o2 || o2.hidden) return; var ns2 = o2.querySelector('.v381Sheet'); if (ns2 && prevSt > 0) ns2.scrollTop = prevSt; if (prevSt2 > 0) o2.scrollTop = prevSt2; } catch (eR2) { } }, 0); } catch (eR3) { }
    }
    return o;
  }
  function closeOverlay(id) { var o = el(id); if (o) o.hidden = true; }
  function headHtml(title, closeAct) {
    return '<div class="v381Head"><b>' + esc(title) + '</b><button type="button" class="v381X" data-v381-act="' + closeAct + '" aria-label="닫기">✕</button></div>';
  }

  /* ------------------------------------------------------------------ *
   *  ① BeeChat 예약 메시지 모달 (/ch3/schedule 실서버)
   * ------------------------------------------------------------------ */
  var M = { uid: '', name: '', roomId: '', items: [], err: '', note: '', pending: false };
  function friendNameOf(uid) {
    try {
      var s = ch3State();
      if (s && s.friends) for (var i = 0; i < s.friends.length; i++) if (s.friends[i].userId === uid) return String(s.friends[i].nickname || uid);
    } catch (e0) { }
    return String(uid || '');
  }
  function openReserveMsg(uid, name, roomId) {
    M.uid = String(uid || ''); M.name = String(name || friendNameOf(uid)); M.roomId = String(roomId || '');
    M.err = ''; M.note = ''; M.items = []; M.pending = false;
    renderMsgModal();
    refreshMsgList();
  }
  function renderMsgModal() {
    var t0 = todayStr();
    var html = headHtml('예약 메시지' + (M.name ? ' · ' + M.name : ''), 'closeMsgModal')
      + '<p class="v381Sub">정한 날짜와 시간이 되면 이 친구에게 메시지를 자동으로 보내요 · 지금부터 1분 뒤 ~ 30일 안</p>'
      + '<div class="v381Row2">'
      + '<label class="v381Fld"><span>보낼 날짜</span><input type="date" id="v381MsgDate" value="' + t0 + '" min="' + t0 + '" max="' + addDaysStr(t0, 30) + '"></label>'
      + '<label class="v381Fld"><span>보낼 시간</span><input type="time" id="v381MsgTime" value="09:00"></label>'
      + '</div>'
      + '<label class="v381Fld"><span>보낼 문구</span><textarea id="v381MsgText" maxlength="500" rows="3" placeholder="예: 내일 오후 3시에 2명 예약하고 싶어요"></textarea></label>'
      + '<label class="v381Chk"><input type="checkbox" id="v381MsgAuto"><span>자동 번역해서 보내기</span></label>'
      + '<div class="v381Err" id="v381MsgErr" role="alert">' + esc(M.err) + '</div>'
      + '<div class="v381Note" id="v381MsgNote" hidden></div>'
      + '<button type="button" class="v381BtnPri" id="v381MsgSubmit" data-v381-act="msgSubmit">예약 걸기</button>'
      + '<div class="v381ListHead"><b>내 예약 메시지</b><span id="v381MsgCount">0</span></div>'
      + '<div class="v381List" id="v381MsgList"></div>';
    overlay('v381MsgModal', html);
    showMsgNote();
    paintMsgList();
  }
  function showMsgNote() {
    var n = el('v381MsgNote'); if (!n) return;
    if (M.note) { n.textContent = M.note; n.hidden = false; } else { n.textContent = ''; n.hidden = true; }
    var er = el('v381MsgErr'); if (er) er.textContent = M.err || '';
  }
  function paintMsgList() {
    var box = el('v381MsgList'); if (!box) return;
    var cnt = el('v381MsgCount'); if (cnt) cnt.textContent = String(M.items.length);
    if (!M.items.length) { box.innerHTML = '<div class="v381Empty">아직 예약 메시지가 없어요</div>'; return; }
    var h = '';
    for (var i = 0; i < M.items.length; i++) {
      var it = M.items[i];
      h += '<div class="v381MsgItem" data-id="' + esc(it.id) + '">'
        + '<div class="v381MsgTop"><b>' + esc(it.targetName || schedMsgLabel(it.targetUid, it.targetUid)) + '</b><span>' + esc(fmtSendAt(it.sendAt)) + '</span></div>'
        + '<div class="v381MsgTxt">' + esc(it.text || '') + '</div>'
        + '<div class="v381MsgMeta">' + (it.autoTranslate ? '자동 번역 켜짐 · ' : '') + '대기 중</div>'
        + '<button type="button" class="v381BtnSm" data-v381-act="msgCancel" data-id="' + esc(it.id) + '">취소</button>'
        + '</div>';
    }
    box.innerHTML = h;
  }
  function schedMsgLabel(uid, fallback) {
    if (fallback) return fallback;
    try {
      var s = ch3State(); if (s && s.friends) for (var i = 0; i < s.friends.length; i++) if (s.friends[i].userId === uid) return String(s.friends[i].nickname || uid);
    } catch (e0) { }
    return String(uid || '');
  }
  function refreshMsgList() {
    var p = M.roomId ? listRoomScheduleMsgs(M.roomId) : listScheduleMsgs();
    return p.then(function (r) {
      if (!r || !r.ok) { M.items = []; paintMsgList(); return; }
      var items = r.items || [];
      for (var i = 0; i < items.length; i++) { if (!items[i].targetName) items[i].targetName = schedMsgLabel(items[i].targetUid, items[i].targetUid); }
      M.items = items; paintMsgList();
    }, function () { M.items = []; paintMsgList(); });
  }
  function msgErrText(r) {
    if (!r) return '예약 메시지를 걸지 못했어요';
    if (r.status === 401 || r.error === 'unauthorized') return 'BeeChat 로그인이 필요해요';
    if (r.error === 'self_message') return '나에게는 예약 메시지를 걸 수 없어요';
    if (r.error === 'too_many_scheduled') return '예약 메시지는 최대 20개까지 걸 수 있어요';
    if (r.error === 'rate_limited') return '잠시 후 다시 시도해 주세요';
    if (r.error === 'bad_fields') {
      if (r.detail === 'too_soon') return '지금부터 1분 뒤 이후로 정해 주세요';
      if (r.detail === 'too_far') return '30일 안의 날짜만 예약할 수 있어요';
      return '날짜·시간·문구를 다시 확인해 주세요';
    }
    if (r.error === 'not_found') return '친구 계정을 찾을 수 없어요';
    return '예약 메시지를 걸지 못했어요';
  }
  function submitReserveMsg() {
    if (M.pending) return;
    var dEl = el('v381MsgDate'), tEl = el('v381MsgTime'), xEl = el('v381MsgText'), aEl = el('v381MsgAuto');
    var ds = dEl ? String(dEl.value || '') : '', ts = tEl ? String(tEl.value || '') : '', text = xEl ? String(xEl.value || '').trim() : '';
    var auto = aEl ? !!aEl.checked : false;
    M.err = ''; M.note = '';
    if (!validDate(ds) || !validTime(ts)) { M.err = '날짜와 시간을 선택해 주세요'; showMsgNote(); return; }
    var sendAt = parseYmd(ds).getTime() + (Number(ts.slice(0, 2)) * 60 + Number(ts.slice(3, 5))) * 60000;
    var now = nowMs();
    if (!text) { M.err = '보낼 문구를 입력해 주세요'; showMsgNote(); return; }
    if (sendAt < now + 60000) { M.err = '지금부터 1분 뒤 이후로 정해 주세요'; showMsgNote(); return; }
    if (sendAt > now + 30 * 86400000) { M.err = '30일 안의 날짜만 예약할 수 있어요'; showMsgNote(); return; }
    if (!M.uid) { M.err = '예약 메시지를 보낼 친구를 찾을 수 없어요'; showMsgNote(); return; }
    M.pending = true;
    createScheduleMsg({ targetUid: M.uid, roomId: M.roomId || '', text: text, sendAt: sendAt, autoTranslate: auto }).then(function (r) {
      M.pending = false;
      if (r && r.ok) {
        M.note = '예약 메시지를 걸었어요 · ' + fmtSendAt(sendAt);
        if (xEl) xEl.value = '';
        toast(M.note);
        refreshMsgList();
        showMsgNote();
      } else { M.err = msgErrText(r); showMsgNote(); }
    }, function () { M.pending = false; M.err = '예약 메시지를 걸지 못했어요'; showMsgNote(); });
  }
  function cancelReserveMsg(id) {
    if (!id) return;
    cancelScheduleMsg(id).then(function (r) {
      if (r && r.ok) { M.err = ''; M.note = r.cancelled === false ? '이미 취소된 예약 메시지예요' : '예약 메시지를 취소했어요'; toast(M.note); }
      else if (r && r.error === 'conflict' && r.detail === 'already_sent') { M.note = ''; M.err = '이미 보낸 메시지는 취소할 수 없어요'; }
      else { M.note = ''; M.err = '예약 메시지를 취소하지 못했어요'; }
      refreshMsgList(); showMsgNote();
    }, function () { M.note = ''; M.err = '예약 메시지를 취소하지 못했어요'; showMsgNote(); });
  }

  /* ------------------------------------------------------------------ *
   *  ①-b 친구 롱프레스 메뉴에 「예약 메시지」 행 추가
   * ------------------------------------------------------------------ */
  var LAST_FRIEND_UID = '', LAST_FRIEND_AT = 0;
  function rememberFriendTarget(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var row = tg.closest('.ch3-row[data-act="openProfileCard"]');
      if (row && row.getAttribute('data-uid')) { LAST_FRIEND_UID = String(row.getAttribute('data-uid')); LAST_FRIEND_AT = nowMs(); }
    } catch (e0) { }
  }
  function injectReserveRow(uid) {
    var card = el('v366ShCard'); var sheet = el('v366Sheet');
    if (!card || !sheet || sheet.hidden) return false;
    if (card.querySelector('[data-v381-row="reserveMsg"]')) return true;
    if (!card.querySelector('[data-v366-sh="fav"]')) return false;
    var useUid = String(uid || '');
    if (!useUid && nowMs() - LAST_FRIEND_AT < 8000) useUid = LAST_FRIEND_UID;
    if (!useUid) {
      var nm = String((card.querySelector('.v366shHead b') || {}).textContent || '').trim();
      try { var s = ch3State(); if (s && s.friends) for (var i = 0; i < s.friends.length; i++) { if (String(s.friends[i].nickname || '').trim() === nm) { useUid = s.friends[i].userId; break; } } } catch (e0) { }
    }
    if (!useUid) return false;
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'v366shRow'; b.setAttribute('data-v381-row', 'reserveMsg'); b.setAttribute('data-uid', useUid);
    b.innerHTML = '<b>예약 메시지</b><small>정한 날짜·시간에 자동으로 보내요</small>';
    var last = card.lastElementChild;
    if (last) card.insertBefore(b, last); else card.appendChild(b);
    return true;
  }
  function watchV366Sheet() {
    try {
      var sheet = el('v366Sheet'); if (!sheet || sheet.__v381obs) return;
      sheet.__v381obs = true;
      if (typeof MutationObserver === 'function') {
        var mo = new MutationObserver(function () { try { injectReserveRow(''); } catch (e0) { } });
        mo.observe(sheet, { attributes: true, attributeFilter: ['hidden', 'style', 'class'], childList: true, subtree: true });
      }
      injectReserveRow('');
    } catch (e0) { }
  }
  function hookFriendMenu() {
    try {
      var u = window.jb366UI;
      if (u && typeof u.openFriendMenu === 'function' && !u.openFriendMenu.__v381wrap) {
        var orig = u.openFriendMenu;
        var w = function (uid) { LAST_FRIEND_UID = String(uid || ''); LAST_FRIEND_AT = nowMs(); var r = orig.apply(this, arguments); try { injectReserveRow(uid); } catch (e0) { } return r; };
        w.__v381wrap = true; u.openFriendMenu = w;
      }
    } catch (e1) { }
  }

  /* ------------------------------------------------------------------ *
   *  ② 오너 모드 — 실서버 (PIN · 가게 정보 · 자유 섹션/품목 · 시간표 · 예약 수신함 · 미리 보기)
   * ------------------------------------------------------------------ */
  var O = {
    step: 'pin', tab: 'basic', shop: null, shops: [], form: null,
    secIdx: 0, schedSectionId: '', calMonth: '', calDays: null, calLoading: false, date: '', slots: [],
    bookings: [], inboxFilter: 'all', counterId: '', rejectId: '', counterBusy: false,
    err: '', note: '', noteKind: 'ok', busy: false, pinCode: '', pinShopId: '', pinExp: 0,
    role: 'owner' /* v397 92번: 'owner'(사장) | 'staff'(직원 — 시간표만 수정) */
  };
  /* v396 79번: 상세 안내 4단 직접 기입(포함/불포함 · 예약 전 확인사항 5종 · 이용약관 2종 · 사용방법 4종) 정규화 */
  function v396Lines(v, max) {
    var a = [];
    if (Array.isArray(v)) a = v.slice();
    else if (typeof v === 'string') a = v.split(/\r?\n/);
    var out = [];
    for (var i = 0; i < a.length && out.length < (max || 20); i++) {
      var t = String(a[i] == null ? '' : a[i]).replace(/^\s*[-•·✓✕]\s*/, '').replace(/\s+/g, ' ').trim();
      if (t) out.push(t.slice(0, 160));
    }
    return out;
  }
  function v396Str(v, n) { return String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, n || 300); }
  /* v397(워커 v82 대조): 79번 4단 상세 안내 — 서버 정확 키 우선 읽기 + 기존 별칭 폴백
     includedList[] · excludedList[] (각 20개·120자) · preCheck{requirements,additionalInfo,restrictions,itemsToBring,accessibility}
     termsInfo{confirmGuide,cancelRefundGuide} · howToUse{validity,hours,voucherType,meetingInfo} (각 500자) */
  function v397List(v, max, len) {
    var a = [];
    if (Array.isArray(v)) a = v.slice();
    else if (typeof v === 'string') a = v.split(/\r?\n/);
    var out = [];
    for (var i = 0; i < a.length && out.length < (max || 20); i++) {
      var t = String(a[i] == null ? '' : a[i]).replace(/^\s*[-•·✓✕]\s*/, '').replace(/\s+/g, ' ').trim();
      if (t) out.push(t.slice(0, len || 120));
    }
    return out;
  }
  function customInfoOf(s, fb) {
    s = s || {}; fb = fb || {};
    var inc = (s.includedList != null) ? s.includedList : ((s.included != null) ? s.included : ((s.includes != null) ? s.includes : ((s.includedItems != null) ? s.includedItems : fb.included)));
    var exc = (s.excludedList != null) ? s.excludedList : ((s.excluded != null) ? s.excluded : ((s.excludes != null) ? s.excludes : ((s.excludedItems != null) ? s.excludedItems : fb.excluded)));
    var pc = s.preCheck || s.precheck || s.preCheckInfo || s.precheckInfo || fb.precheck || {};
    var tm = s.termsInfo || s.terms || s.termsInfo || fb.terms || {};
    var ht = s.howToUse || s.howto || s.howTo || s.usage || s.usageInfo || fb.howto || {};
    return {
      included: v397List(inc, 20, 120), excluded: v397List(exc, 20, 120),
      precheck: {
        requirements: v396Str(pc.requirements || pc.requirement || pc.conditions || pc.useRequirements, 500),
        extra: v396Str(pc.additionalInfo || pc.extra || pc.additional || pc.extraInfo, 500),
        rules: v396Str(pc.restrictions || pc.rules || pc.limits || pc.ruleNotes, 500),
        prepare: v396Str(pc.itemsToBring || pc.prepare || pc.preparations || pc.bring || pc.items, 500),
        access: v396Str(pc.accessibility || pc.access || pc.accessInfo, 500)
      },
      terms: { confirm: v396Str(tm.confirmGuide || tm.confirm || tm.bookingConfirm || tm.confirmation || tm.confirmInfo, 500), refund: v396Str(tm.cancelRefundGuide || tm.refund || tm.refundPolicy || tm.cancelRefund || tm.refundInfo, 500) },
      howto: {
        validity: v396Str(ht.validity || ht.validPeriod || ht.validityPeriod || ht.valid, 500),
        hoursExtra: v396Str(ht.hours || ht.hoursExtra || ht.hoursNote || ht.openingHours || ht.enterDeadline, 500),
        voucher: v396Str(ht.voucherType || ht.voucher || ht.voucherInfo, 500),
        meeting: v396Str(ht.meetingInfo || ht.meeting || ht.meetingPoint, 500)
      }
    };
  }
  function freshForm(shop) {
    var s = shop || {};
    var lc = {}; try { var bb = B385(); if (bb && s.shopId) lc = bb.readLocalShop(s.shopId) || {}; } catch (e0) { }
    var blocks = Array.isArray(s.introBlocks) ? s.introBlocks : (Array.isArray(lc.introBlocks) ? lc.introBlocks : []);
    if (!blocks.length && s.description) blocks = [{ type: 'text', text: s.description, font: 'gothic', size: 'md' }];
    try { var bb2 = B385(); if (bb2) blocks = bb2.normalizeBlocks(blocks); } catch (e1) { }
    var promo = s.promoBenefitText || s.couponText || lc.promoBenefitText || '';
    var cutoffRaw = (s.cancelCutoffHours != null) ? s.cancelCutoffHours : ((lc.cancelCutoffHours != null) ? lc.cancelCutoffHours : ((s.cancelNoRefund === true || s.cancelNoRefund === 'true') ? -1 : 0));
    var cutoffNum = Number(cutoffRaw); if (!isFinite(cutoffNum)) cutoffNum = 0;
    if (cutoffNum === -1 || s.cancelNoRefund === true || lc.cancelNoRefund === true) cutoffNum = -1;
    var peRaw = (s.promoBenefitEnabled != null) ? s.promoBenefitEnabled : lc.promoBenefitEnabled;
    var peOn = (peRaw === false || peRaw === 'false' || peRaw === 0 || peRaw === '0') ? false : true;
    var pctRaw = (s.promoDiscountPct != null) ? s.promoDiscountPct : (lc.promoDiscountPct != null ? lc.promoDiscountPct : 0);
    var pctNum = Number(pctRaw); if (!isFinite(pctNum) || pctNum < 0) pctNum = 0; if (pctNum > 90) pctNum = 90;
    var ci = customInfoOf(s, lc);
    return {
      shopId: s.shopId || '', name: s.name || '', region: s.region || s.city || '', address: s.address || '', localAddress: s.localAddress || '',
      landmark: s.landmark || '', lat: (s.lat === 0 || s.lat) ? Number(s.lat) : null, lng: (s.lng === 0 || s.lng) ? Number(s.lng) : null,
      mapUrl: s.mapUrl || '', hours: s.hours || lc.hours || '',
      description: s.description || '', introBlocks: blocks, promoBenefitText: promo,
      photos: Array.isArray(s.photos) ? s.photos.slice() : [],
      /* v388 60·64번: 대표 사진(cover) · 짧은 영상(promoVideo) · 홍보 영상 링크(promoVideoLink/Kind) */
      cover: s.cover || lc.cover || '',
      promoVideo: s.promoVideo || lc.promoVideo || '',
      promoVideoLink: s.promoVideoLink || lc.promoVideoLink || '',
      promoVideoKind: s.promoVideoKind || lc.promoVideoKind || '',
      avgReplyMinutes: Number(s.avgReplyMinutes) || 0, cancelPolicy: s.cancelPolicy || '', noShowNotice: s.noShowNotice || '',
      couponText: promo, category: s.category || 'massage', categoryLabel: cleanCategoryLabel(s.categoryLabel), subCategory: String(s.subCategory || lc.subCategory || ''), subCategoryKey: String(s.subCategoryKey || lc.subCategoryKey || ''), status: s.status || 'active',
      /* v393 74번-8: 영업 상태 2종(영업 중/휴무) + 날짜별 휴무일 */
      bizStatus: (String(s.bizStatus || lc.bizStatus || '') === 'closed') ? 'closed' : 'open',
      closedDates: Array.isArray(s.closedDates) ? s.closedDates.map(String) : (Array.isArray(lc.closedDates) ? lc.closedDates.map(String) : []),
      /* v394: 취소 규정(0 제한 없음 · N시간 전까지 · -1 취소 불가) · PREMIUM 할인권 ON/OFF·할인율 · 현지 시간대(tz) · 브레이크 타임 */
      cancelCutoffHours: cutoffNum, cancelNoRefund: cutoffNum === -1,
      promoBenefitEnabled: peOn, promoDiscountPct: pctNum,
      tz: String(s.tz || lc.tz || tzForCity((s.region || s.city || '') + ' ' + (s.country || '')) || ''),
      breakStart: String(s.breakStart || lc.breakStart || ''), breakEnd: String(s.breakEnd || lc.breakEnd || ''),
      /* v396 79번: 상세 안내 4단 직접 기입 · 새 지점 초안(_draftId) */
      included: ci.included, excluded: ci.excluded, precheck: ci.precheck, terms: ci.terms, howto: ci.howto,
      /* v397 82번: hero 슬라이드쇼 전환 효과 12종 + 속도 */
      heroEffect: normHeroFx((s.heroEffect != null && s.heroEffect !== '') ? s.heroEffect : lc.heroEffect),
      heroSpeed: normHeroSpeed((s.heroSpeed != null && s.heroSpeed !== '') ? s.heroSpeed : lc.heroSpeed),
      heroEffectV2: normHeroFxV2(s.heroEffectV2 != null && s.heroEffectV2 !== '' ? s.heroEffectV2 : (lc.heroEffectV2 != null && lc.heroEffectV2 !== '' ? lc.heroEffectV2 : ((s.heroEffect != null && s.heroEffect !== '') ? s.heroEffect : lc.heroEffect))),
      heroMood: normHeroMood(s.heroMood != null && s.heroMood !== '' ? s.heroMood : lc.heroMood),
      /* v398 94번: 하루 종일 · 시간/인원 제한 없음 (가게 전체) */
      allDayUnlimited: (s.allDayUnlimited === true || s.allDayUnlimited === 'true'),
      /* v399 103번-4: 반려 메타 — GET /owner/shops status === 'rejected' 배너·사유 표시 */
      reviewReason: s.reviewReason || s.rejectReason || lc.reviewReason || '',
      reviewedAt: s.reviewedAt || lc.reviewedAt || 0,
      reviewedBy: s.reviewedBy || lc.reviewedBy || '',
      _draftId: s._draftId || '',
      /* v438: 새 가게 초안 여부 유지 — 모달을 닫았다 열어도 저장 전까지 대분류 업종 변경 가능 */
      _v438New: (s._v438New === true) ? true : undefined,
      sections: JSON.parse(JSON.stringify(Array.isArray(s.sections) ? s.sections : []))
    };
  }
  /* v438 P0: 지점 고정 순서 — 서버가 updatedAt 최신순으로 돌려줘도 1호점·2호점·3호점 번호가 바뀌지 않게
     createdAt 오름차순 + 첫 등장 순서(v438 공용 정렬)로 항상 같은 순서로 맞춘다. */
  function sortShopsP0(list) {
    try { if (typeof window.jb438SortShops === 'function') return window.jb438SortShops(list); } catch (eP0) { }
    return list;
  }
  /* v397 82번: hero 전환 효과 12종 · 속도 3종 정규화 */
  var HERO_FX = ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip', 'random', 'none'];
  var HERO_SPD = ['slow', 'normal', 'fast'];
  /* v408: 전환 효과 확장 5종(커튼 분할 · 원형 아이리스 · 대각선 와이프 · 회전 줌 · 수직 슬라이드) + 밝기·분위기 9종.
     워커 v91 은 heroEffect 로 기존 12종만 허용하므로 서버 heroEffect 에는 호환값(fade_zoom)을 보내고,
     확장 효과는 heroEffectV2 · 분위기는 heroMood 로 폼·로컬에 보관한다. */
  var HERO_FX_EXT = ['curtain', 'iris', 'diag_wipe', 'rot_zoom', 'vslide'];
  var HERO_FX_V2 = HERO_FX.concat(HERO_FX_EXT);
  var HERO_MOOD = ['default', 'bright', 'flash', 'blackfade', 'glow', 'warm', 'cool', 'dark', 'mono'];
  function normHeroFx(v) { v = String(v == null ? '' : v); return HERO_FX.indexOf(v) >= 0 ? v : 'fade_zoom'; }
  function normHeroSpeed(v) { v = String(v == null ? '' : v); return HERO_SPD.indexOf(v) >= 0 ? v : 'normal'; }
  function normHeroMood(v) { v = String(v == null ? '' : v); return HERO_MOOD.indexOf(v) >= 0 ? v : 'default'; }
  function extBaseFx(v) { v = String(v == null ? '' : v); return HERO_FX.indexOf(v) >= 0 ? v : 'fade_zoom'; }
  function normHeroFxV2(v) { v = String(v == null ? '' : v); return HERO_FX_V2.indexOf(v) >= 0 ? v : 'fade_zoom'; }
  function closedDatesOf(obj) {
    var a = obj && obj.closedDates;
    if (!Array.isArray(a)) return [];
    var out = []; for (var i = 0; i < a.length; i++) { var d = String(a[i] || ''); if (validDate(d)) out.push(d); }
    return out;
  }
  function isClosedToday(obj) {
    if (!obj) return false;
    if (String(obj.bizStatus || '') === 'closed') return true;
    return closedDatesOf(obj).indexOf(todayStr()) >= 0;
  }
  function bizBadgeLabel(obj) { return isClosedToday(obj) ? '휴무' : '게재 중'; }
  function bizBadgeHtml(obj, id, extraCls) {
    var cl = isClosedToday(obj) ? 'closed' : 'open';
    return '<span class="v393BizBadge ' + cl + (extraCls ? ' ' + extraCls : '') + '"' + (id ? ' id="' + id + '"' : '') + ' data-biz="' + cl + '">' + bizBadgeLabel(obj) + '</span>';
  }
  function ownerBizStatusSet(v) {
    if (isStaffLocked()) { try { toast('🔒 직원 모드는 영업 상태를 바꿀 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL8) { } return; }
    if (!O.form || !O.form.shopId || O.busy) return;
    v = (String(v) === 'closed') ? 'closed' : 'open';
    try { syncOwnerDom(); } catch (e0) { }
    O.form.bizStatus = v; if (O.shop) O.shop.bizStatus = v;
    O.busy = true;
    ownerShopPatch({ shopId: O.form.shopId, bizStatus: v }).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        for (var i = 0; i < (O.shops || []).length; i++) if (String(O.shops[i].shopId) === String(O.form.shopId)) O.shops[i].bizStatus = v;
        if (R && Array.isArray(R.shops)) for (var j = 0; j < R.shops.length; j++) if (String(R.shops[j].shopId) === String(O.form.shopId)) R.shops[j].bizStatus = v;
        toast(v === 'closed' ? '오늘 휴무로 바꿨어요' : '게재 중으로 바꿨어요');
        b385Haptic(20);
        if (O.step === 'home') renderOwner();
        try { if (R.shops !== null) uLoadShops(R); } catch (eL) { }
      } else { ownerSetNote(promoErrByCode(r, '영업 상태를 저장하지 못했어요'), 'err'); if (O.step === 'home') renderOwner(); }
    }, function () { O.busy = false; ownerSetNote('영업 상태를 저장하지 못했어요', 'err'); if (O.step === 'home') renderOwner(); });
  }
  function t398(t) { try { if (typeof window.v398TimeText === 'function') return window.v398TimeText(t); } catch (e398t) { } return String(t == null ? '' : t); }
  function rmu398(u) { try { if (typeof window.v398ResolveMediaUrl === 'function') return window.v398ResolveMediaUrl(u); } catch (e398r) { } return String(u == null ? '' : u); }
  function secName(id) { var ss = (O.form && O.form.sections) || []; for (var i = 0; i < ss.length; i++) if (ss[i].id === id) return ss[i].name || ''; return ''; }
  function ownerSetNote(msg, kind) {
    O.note = msg || ''; O.noteKind = kind || 'ok';
    var n = el('v381OwnerNote'); if (n) { n.className = 'v381Note' + (O.noteKind === 'err' ? ' err' : ''); n.textContent = O.note; n.hidden = !O.note; }
  }
  /* =====================================================================
     v385 36번 — 오너 모드 상단 2섹터(일반 모드 | 오너 모드) · 좌우 스와이프 전환
       · 일반 유저(PIN 인증 전): "말로 해보세요..." 바 그대로, 오너 모드 섹터 미노출
       · PIN 인증된 사장님: "말로 해보세요..." 바 숨김 → 그 자리에 2섹터 탭 + 터치/좌우 스와이프
     ===================================================================== */
  var OWNER_SECTOR = { authed: false, checkedAt: 0, checking: false, cbs: [], shopIds: [], syncing: false };
  function ownerAuthed() { return !!OWNER_SECTOR.authed; }
  function setMyShopIds(shops) {
    var a = [];
    if (Array.isArray(shops)) for (var i = 0; i < shops.length; i++) if (shops[i] && shops[i].shopId) a.push(String(shops[i].shopId));
    OWNER_SECTOR.shopIds = a;
  }
  function isMyShopId(id) {
    id = String(id || ''); if (!id) return false;
    var a = OWNER_SECTOR.shopIds || [];
    for (var i = 0; i < a.length; i++) if (a[i] === id) return true;
    var ss = O.shops || [];
    for (var j = 0; j < ss.length; j++) if (ss[j] && String(ss[j].shopId) === id) return true;
    return false;
  }
  function ownerAuthedNow() {
    return OWNER_SECTOR.authed || OWNER_SECTOR.shopIds.length > 0;
  }
  /* v406 (워커 v90 P0): 가게가 0곳이어도 오너 자격(isOwner)이 있으면 오너 모드로 들어간다 — 마지막 가게 삭제 뒤 PIN 재입력 방지 */
  function ownerMeHasAccess(r) {
    if (!r || !r.ok) return false;
    if (r.isOwner === true) return true;
    return !!(r.owner === true && Array.isArray(r.shops) && r.shops.length > 0);
  }
  function checkOwnerAuthed(cb) {
    if (typeof cb === 'function') OWNER_SECTOR.cbs.push(cb);
    if (!isLive()) { flushSectorCbs(false); return; }
    if (OWNER_SECTOR.authed && nowMs() - OWNER_SECTOR.checkedAt < 30000) { flushSectorCbs(true); return; }
    if (OWNER_SECTOR.checking) return;
    OWNER_SECTOR.checking = true;
    ownerMe().then(function (r) {
      OWNER_SECTOR.checking = false; OWNER_SECTOR.checkedAt = nowMs();
      if (ownerMeHasAccess(r) && Array.isArray(r.shops)) {
        OWNER_SECTOR.authed = true; O.shops = sortShopsP0(r.shops); if (!O.shop && O.shops.length) O.shop = O.shops[0];
        if (r.owner && (r.owner.uid || r.owner.userId)) OWNER_SECTOR.uid = r.owner.uid || r.owner.userId;
        setMyShopIds(O.shops);
      } else { OWNER_SECTOR.authed = false; OWNER_SECTOR.shopIds = []; }
      flushSectorCbs(OWNER_SECTOR.authed);
    }, function () { OWNER_SECTOR.checking = false; OWNER_SECTOR.checkedAt = nowMs(); flushSectorCbs(OWNER_SECTOR.authed); });
  }
  function flushSectorCbs(ok) {
    var a = OWNER_SECTOR.cbs; OWNER_SECTOR.cbs = [];
    for (var i = 0; i < a.length; i++) { try { a[i](ok); } catch (e) { } }
  }
  function sectorBarHtml(active) {
    /* v417 ⑧: 상단 [미리 보기 | 오너 모드] 전환 바 제거 — 하단 작업 표시줄 [오너 모드]·[메인] 버튼과 중복이라
       HoneyWay 상단 공간을 확보한다. (호환용으로 빈 문자열 반환) */
    return '';
  }
  function closeOwnerToUser() {
    /* v399 102번: 아래 일반 모드 화면은 그대로 두고 모달만 닫는다 — 전체 재렌더·네트워크 대기 없음 */
    closeOverlay('v381OwnerModal');
    if (O.step === 'preview') O.step = 'home';
    try { setTimeout(function () { try { if (window.jb395Chrome && typeof window.jb395Chrome.sync === 'function') window.jb395Chrome.sync(); } catch (eSC) { } }, 0); } catch (eSC0) { }
    try { b385Haptic(15); } catch (e1) { }
    return true;
  }
  window.__v385SectorActive = function () {
    try {
      var st = ch3State();
      if (!st || !st.open || st.sheet) return false;
      if (OWNER_SECTOR.authed && st.view === 'tabs' && st.tab === 'autoreserve') return true;
      var om = el('v381OwnerModal');
      if (OWNER_SECTOR.authed && om && !om.hidden) return true;
      return false;
    } catch (e) { return false; }
  };
  /* v386: 좌우 스와이프 모드 전환 제거 — 상단 [일반 모드 | 오너 모드] 버튼 클릭으로만 전환 */
  /* 35번: 예약 탭 안 우하단 — 노란 여행자 커뮤니티 버튼 바로 위에 큰 자동 예약(PREMIUM) 버튼 */
  function onAutoFabClick(ev) {
    try { if (ev && ev.preventDefault) ev.preventDefault(); if (ev && ev.stopPropagation) ev.stopPropagation(); } catch (e0) { }
    try { if (window.jb383AiChat && typeof window.jb383AiChat.open === 'function') { window.jb383AiChat.open(); return; } } catch (e1) { }
    toast('자동 예약은 AI 대화에서 말로 요청해 보세요');
  }
  function modalOpenById(id) { var m = el(id); try { return !!(m && !m.hidden); } catch (e) { return false; } }
  function v386ShouldShowFab() {
    try {
      if (!bookActive()) return false;
      if (!R || R.view !== 'shops') return false;
      if (R.preview) return false;
      if (modalOpenById('v381OwnerModal')) return false;
      if (modalOpenById('v381RoomModal')) return false;
      if (modalOpenById('v386EditorModal')) return false;
      var st = ch3State(); if (st && st.sheet) return false;
      return true;
    } catch (e) { return false; }
  }
  /* 38: 예약 목록 메인에서만 FAB — 상세·예약·대화방·내 예약·오너 에디터에서는 숨김 */
  window.__v386BlockFlanks = function () {
    try {
      if (modalOpenById('v381OwnerModal')) return true;
      if (modalOpenById('v381RoomModal')) return true;
      if (modalOpenById('v386EditorModal')) return true;
      var st = ch3State();
      if (st && st.open && st.view === 'tabs' && st.tab === 'autoreserve' && !st.sheet) {
        if (R.view !== 'shops') return true;
      }
      return false;
    } catch (e) { return false; }
  };
  var lastFabBlock = null;
  function syncFabVisibility() {
    try {
      var f = el('v385AutoFab'); if (f) f.hidden = !v386ShouldShowFab();
    } catch (e0) { }
    try {
      if (el('v366CommBtn')) {
        var hide = !!window.__v386BlockFlanks();
        /* v390 ⚡ 이 값이 그대로면 600ms tick 마다 syncEdges(모달 전체 스캔)를 다시 돌리지 않는다 — 바뀔 때만 */
        if (hide !== lastFabBlock) { lastFabBlock = hide; if (window.jb371Modes && window.jb371Modes.syncEdges) window.jb371Modes.syncEdges(); }
      }
    } catch (e1) { }
  }
  function ensureAutoFab(main) {
    try {
      main = main || el('ch3Main'); if (!main) return null;
      var f = el('v385AutoFab');
      if (f) { if (f.parentNode !== main) main.appendChild(f); f.hidden = !v386ShouldShowFab(); return f; }
      f = document.createElement('button');
      f.type = 'button'; f.id = 'v385AutoFab'; f.className = 'v385AutoFab';
      f.setAttribute('aria-label', '자동 예약 PREMIUM');
      f.innerHTML = '<span class="v385FabPrem">PREMIUM</span><b>자동 예약</b>';
      f.addEventListener('click', onAutoFabClick);
      main.appendChild(f);
      f.hidden = !v386ShouldShowFab();
      return f;
    } catch (e) { return null; }
  }
  function findOwnerShop(shopId) {
    shopId = String(shopId || '');
    if (!shopId) return null;
    var arr = O.shops || [];
    for (var i = 0; i < arr.length; i++) if (arr[i] && (String(arr[i].shopId) === shopId || String(arr[i]._draftId || '') === shopId)) return arr[i];
    return null;
  }
  /* v396 P0: 오너 진입 시 GET /owner/shops 로 동기화(active·paused·pending 포함)
     v399 102번: 화면을 먼저 그리고 동기화는 백그라운드에서 — 달라진 공개 상태만 조용히 반영한다 */
  function syncOwnerShopsNow(cb) {
    if (!isLive()) { if (typeof cb === 'function') cb(false); return; }
    ownerShopsList().then(function (r) {
      if (r && r.ok && Array.isArray(r.shops) && (r.shops.length || r.isOwner === true)) {
        O.shops = sortShopsP0(r.shops); setMyShopIds(O.shops);
        var changed = false;
        if (O.form && O.form.shopId) {
          for (var i = 0; i < O.shops.length; i++) if (String(O.shops[i].shopId) === String(O.form.shopId)) {
            var freshS = O.shops[i];
            var oldS = O.shop || {};
            var dataDiff = false;
            try { dataDiff = JSON.stringify(freshS) !== JSON.stringify(oldS); } catch (eDD) { dataDiff = false; }
            O.shop = freshS;
            if (String(O.form.status || '') !== String(freshS.status || '')) { O.form.status = freshS.status || ''; changed = true; }
            if (freshS.reviewReason !== undefined) O.form.reviewReason = freshS.reviewReason || '';
            if (freshS.rejectReason !== undefined) O.form.reviewReason = freshS.rejectReason || '';
            if (freshS.reviewedAt !== undefined) O.form.reviewedAt = freshS.reviewedAt || 0;
            if (freshS.reviewedBy !== undefined) O.form.reviewedBy = freshS.reviewedBy || '';
            /* v399 102번: 캐시로 먼저 그린 뒤 서버 데이터가 실제로 달라졌을 때만 폼을 새 값으로 교체 */
            if (dataDiff && O.step === 'home') { O.form = freshForm(freshS); changed = true; }
            break;
          }
        }
        try { var roleBefore401 = String(O.role || ''); syncOwnerRole(); if (String(O.role || '') !== roleBefore401 && O.step === 'home') changed = true; } catch (eSR401) { }
        if (typeof cb === 'function') cb(true, changed);
      } else if (typeof cb === 'function') cb(false, false);
    }, function () { if (typeof cb === 'function') cb(false, false); });
  }
  function openOwner(shopId) {
    O.err = ''; O.note = ''; O.noteKind = 'ok'; O.counterId = ''; O.rejectId = ''; O.busy = false;
    if (!isLive()) { O.step = 'pin'; renderOwnerPin(); return; }
    /* v399 102번: 이미 인증된 사장님이면 네트워크를 기다리지 않고 캐시된 가게로 즉시 화면 전환 */
    if (OWNER_SECTOR.authed && Array.isArray(O.shops)) {
      O.shop = findOwnerShop(shopId) || O.shop || O.shops[0] || null;
      if (!O.shop && O.shops.length) { O.step = 'pin'; renderOwnerPin(); return; }
      startOwnerHome();
      try { setTimeout(function () { try { syncOwnerShopsNow(function (okS, chg) { if (chg && O.step === 'home') renderOwner(); }); } catch (eBG) { } }, 80); } catch (eBG0) { }
      return;
    }
    O.step = 'pin';
    overlay('v381OwnerModal', headHtml('오너 모드', 'closeOwner') + '<div class="v381Empty">불러오는 중…</div>');
    ownerMe().then(function (r) {
      if (ownerMeHasAccess(r) && Array.isArray(r.shops)) {
        O.shops = sortShopsP0(r.shops); O.shop = findOwnerShop(shopId) || O.shops[0] || null;
        OWNER_SECTOR.authed = true; OWNER_SECTOR.checkedAt = nowMs(); setMyShopIds(O.shops); startOwnerHome();
        try { setTimeout(function () { try { syncOwnerShopsNow(function (okS, chg) { if (chg && O.step === 'home') renderOwner(); }); } catch (eBG2) { } }, 120); } catch (eBG3) { }
      }
      else { OWNER_SECTOR.authed = false; OWNER_SECTOR.shopIds = []; renderOwnerPin(); }
    }, function () { renderOwnerPin(); });
  }
  /* v386: 오너 권한은 운영자가 승인한 계정(GET /owner/me) 또는 안내받은 6자리 PIN 으로만 열린다.
     일반 유저 화면의 [오너 모드로 가게 등록하기] · [테스트 PIN 발급] 버튼은 제거했다. */
  function renderOwnerPin() {
    var h = headHtml('오너 모드', 'closeOwner');
    if (!isLive()) {
      h += '<p class="v381Sub">BeeChat 로그인 후 오너 모드를 쓸 수 있어요 · 제휴가 승인된 사장님 계정만 오너 모드가 열려요</p>';
      overlay('v381OwnerModal', h); return;
    }
    h += '<p class="v381Sub">제휴 승인을 받은 사장님께 안내된 1회성 6자리 PIN을 넣어 주세요 · 승인된 계정은 로그인하면 바로 오너 모드가 열려요</p>'
      + '<label class="v381Fld"><span>6자리 PIN</span><input id="v381OwnerPin" type="text" inputmode="numeric" maxlength="6" pattern="[0-9]*" autocomplete="one-time-code" placeholder="••••••" value="' + esc(O.pinCode || '') + '"></label>'
      + '<div class="v381Err" id="v381OwnerErr" role="alert">' + esc(O.err || '') + '</div>'
      + '<button type="button" class="v381BtnPri" id="v381OwnerPinGo" data-v381-act="ownerPinGo">오너 모드 시작</button>';
    overlay('v381OwnerModal', h);
  }
  function ownerIssuePinClick() {
    /* v386: 셀프 가게 등록·테스트 PIN 발급 제거 — 운영자 승인(GET /owner/me) 계정만 오너 권한을 받는다 */
    toast('가게 등록은 운영자 승인 후 열려요');
    return false;
  }
  function ownerPinGoClick() {
    var inp = el('v381OwnerPin'); var code = inp ? String(inp.value || '').trim() : '';
    O.pinCode = code;
    if (!/^\d{6}$/.test(code)) { O.err = '6자리 PIN을 입력해 주세요'; renderOwnerPin(); return; }
    if (O.busy) return; O.busy = true;
    ownerClaim(code).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        O.pinCode = ''; O.pinShopId = '';
        O.shop = r.shop; O.shops = sortShopsP0([r.shop]);
        OWNER_SECTOR.authed = true; OWNER_SECTOR.checkedAt = nowMs(); setMyShopIds(O.shops);
        startOwnerHome();
      } else {
        var m = '오너 모드로 전환하지 못했어요';
        if (r && r.error === 'pin_invalid') m = 'PIN이 올바르지 않거나 만료됐어요';
        else if (r && r.error === 'rate_limited') m = '시도가 너무 많아요. 10분 뒤 다시 시도해 주세요';
        else if (r && r.error === 'conflict') m = '이미 다른 계정에 연결된 업체예요';
        else if (r && r.error === 'bad_fields') m = '6자리 PIN을 입력해 주세요';
        else if (r && (r.status === 401 || r.error === 'unauthorized')) m = 'BeeChat 로그인이 필요해요';
        O.err = m; renderOwnerPin();
      }
    }, function () { O.busy = false; O.err = '오너 모드로 전환하지 못했어요'; renderOwnerPin(); });
  }
  function startOwnerHome() {
    OWNER_SECTOR.authed = true; OWNER_SECTOR.checkedAt = nowMs();
    if (O.shops && O.shops.length) { O.shops = sortShopsP0(O.shops); setMyShopIds(O.shops); }
    O.step = 'home'; O.tab = 'basic'; O.form = freshForm(O.shop || {});
    /* v397 92번: 사장 PIN 이 설정되어 있으면 잠긴 직원 모드로 시작(사장 탭 → PIN 입력 해제) · 미설정이면 자유 편집(사장 모드)
       v401 56번: 서버 직원 계정(shop.role==='staff')은 항상 직원 모드 — 권한(perms)이 켜진 탭부터 시작 */
    syncOwnerRole();
    if (isServerStaff() && tabLocked(O.tab)) {
      if (!tabLocked('basic')) O.tab = 'basic';
      else if (!tabLocked('sections')) O.tab = 'sections';
      else if (!tabLocked('schedule')) O.tab = 'schedule';
    }
    O.secIdx = 0; O.counterId = ''; O.rejectId = ''; O.note = ''; O.noteKind = 'ok'; O.err = '';
    O.schedSectionId = (O.form.sections[0] && O.form.sections[0].id) || '';
    O.calMonth = todayStr().slice(0, 7) + '-01'; O.calDays = null; O.date = ''; O.slots = []; O.bookings = []; O.inboxFilter = 'all';
    renderOwner();
    /* v399 102번: 첫 화면을 먼저 그린 뒤 예약 목록은 다음 틱에 비동기로 불러온다 */
    try { setTimeout(function () { try { if (O.step === 'home') loadOwnerBookings(); } catch (eLB) { } }, 0); } catch (eLB0) { }
    /* v401 56번: 권한 때문에 3. 시간표 탭부터 시작한 직원 계정 — 달력도 바로 불러온다 */
    try { if (O.tab === 'schedule') setTimeout(function () { try { if (O.step === 'home' && O.tab === 'schedule' && !O.calDays) ownerLoadCal(); } catch (eC401) { } }, 0); } catch (eC401b) { }
    try { if (window.jb389OwnerWin && typeof window.jb389OwnerWin.setShop === 'function' && O.shop) window.jb389OwnerWin.setShop(O.shop); } catch (eV) { }
  }
  /* v393 74번-4: 오너 모드 상단 지점 탭 전환 — 오너 폼과 예약 현황 창 데이터를 동시에 그 가게(shopId)로 바꿔요 */
  function ownerSwitchShop(shopId) {
    shopId = String(shopId || '');
    if (!shopId) return false;
    if (O.step === 'home') { try { syncOwnerDom(); } catch (e0) { } }
    var target = findOwnerShop(shopId);
    if (!target) { toast('가게를 찾을 수 없어요'); return false; }
    O.shop = target; O.form = freshForm(target);
    syncOwnerRole();
    if (O.tab === 'inbox') O.tab = 'basic';
    O.secIdx = 0; O.schedSectionId = (O.form.sections[0] && O.form.sections[0].id) || '';
    O.calDays = null; O.calMonth = todayStr().slice(0, 7) + '-01'; O.date = ''; O.slots = [];
    O.bookings = []; O.counterId = ''; O.rejectId = ''; O.note = ''; O.err = ''; O.noteKind = 'ok';
    renderOwner();
    loadOwnerBookings();
    if (O.tab === 'schedule') ownerLoadCal();
    try { if (window.jb389OwnerWin && typeof window.jb389OwnerWin.setShop === 'function') window.jb389OwnerWin.setShop(target); } catch (e1) { }
    toast('오너 모드 · ' + (target.name || '가게'));
    return true;
  }
  /* v438: [+ 가게 추가] 1단계 — 4대 플랫폼 우선 선택(2×2 카드) + 한 줄 특징.
     카드를 고르는 순간 그 플랫폼으로 form/shop/U420/v426~v430 이 초기화된 새 초안이 만들어진다. */
  var ADD_PLAT438 = [
    ['massage', '마사지·스파', '룸·코스 설정 · 강도·팁'],
    ['food', '식당·카페', '테이블 맵 · 주방 보드 · 테이블 QR'],
    ['hotel', '호텔·숙박', '객실 보드 · 주간 달력 · 체크인 QR'],
    ['tour', '투어·액티비티', '회차·정원 · 픽업 배차 · 바우처 QR']
  ];
  function openOwnerAddShop() {
    if (isStaffLocked()) { try { toast('🔒 직원 모드는 가게를 추가할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL3) { } return; }
    var h = headHtml('새 가게 추가', 'closeShopAdd');
    h += '<p class="v381Sub">어떤 가게인가요? 업종을 고르면 그 업종 전용 화면과 예시로 바로 시작해요</p>';
    h += '<div class="v438PickGrid" id="v438PickGrid" role="group" aria-label="새 가게 업종 선택">';
    for (var i = 0; i < ADD_PLAT438.length; i++) {
      h += '<button type="button" class="v438PickCard" data-v381-act="ownerShopAddPick" data-cat="' + ADD_PLAT438[i][0] + '"><b>' + ADD_PLAT438[i][1] + '</b><small>' + ADD_PLAT438[i][2] + '</small></button>';
    }
    h += '</div>';
    h += '<div class="v381Row2"><button type="button" class="v381BtnSm" data-v381-act="closeShopAdd">취소</button></div>';
    overlay('v393AddShopModal', h);
  }
  function ownerShopAddPick(cat) {
    if (isStaffLocked()) { try { toast('🔒 직원 모드는 가게를 추가할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL4) { } return; }
    cat = String(cat || 'massage');
    if (cat !== 'massage' && cat !== 'food' && cat !== 'hotel' && cat !== 'tour') cat = 'massage';
    /* v396 P0: '+' 새 지점은 로컬 초안으로만 추가 — 첫 저장 때 PUT /owner/shop {createNew:true} 로 서버에 생성하고
       반환된 shopId 를 즉시 고정한다(예전엔 shopId 없이 저장해 첫 번째 가게를 덮어썼다). */
    try { if (O.step === 'home') syncOwnerDom(); } catch (e0) { }
    var nextN = ((O.shops && O.shops.length) || 0) + 1;
    var nm = nextN + '번 가게';
    var draft = { shopId: '', _draftId: 'draft_' + Date.now() + '_' + hex(4), name: nm, category: cat, categoryLabel: '', subCategory: '', subCategoryKey: '', region: '', city: '', address: '', localAddress: '', landmark: '', lat: null, lng: null, mapUrl: '', hours: '', description: '', introBlocks: [], photos: [], cover: '', sections: [], status: '', bizStatus: 'open', closedDates: [], _v438New: true };
    try { if (window.jb438RegisterDraft) window.jb438RegisterDraft(draft._draftId); } catch (eRD438) { }
    O.shops = sortShopsP0((O.shops || []).concat([draft]));
    closeOverlay('v393AddShopModal');
    OWNER_SECTOR.authed = true; OWNER_SECTOR.checkedAt = nowMs();
    O.step = 'home'; O.tab = 'basic'; O.shop = draft; O.form = freshForm(draft);
    O.form._v438New = true;   /* v438: 새 가게 초안 — 저장하기 전까지 대분류 카테고리 변경 가능 */
    O.secIdx = 0; O.schedSectionId = ''; O.calDays = null; O.date = ''; O.slots = []; O.bookings = []; O.note = ''; O.err = ''; O.noteKind = 'ok';
    try { if (window.jb389OwnerWin && typeof window.jb389OwnerWin.setShop === 'function') window.jb389OwnerWin.setShop(draft); } catch (e1) { }
    try { if (window.jb432Polish && jb432Polish.owner && typeof jb432Polish.owner.applyCat === 'function') jb432Polish.owner.applyCat(cat, '', '', { rerender: false }); } catch (e2) { }
    renderOwner(); loadOwnerBookings();
    var plab = cat; for (var ai = 0; ai < ADD_PLAT438.length; ai++) if (ADD_PLAT438[ai][0] === cat) plab = ADD_PLAT438[ai][1];
    toast('새 가게를 추가했어요 · ' + plab + ' 화면으로 시작해요 · 저장하면 반영돼요');
  }
  function ownerShopAddGo() { ownerShopAddPick('massage'); }
  /* v437 — 오너(매장) 창 상단 [새로 쓰기] : 확인 1회 후 현재 폼의 입력칸·사진·섹션/품목·시간표·세부 카테고리를 빈 값으로 초기화한다.
     서버 데이터(기존 가게)는 지우지 않는다 — 저장 버튼을 누르기 전에는 기존 가게가 그대로 남는다. */
  function ownerFreshStart() {
    if (isStaffLocked()) { try { toast('🔒 직원 모드에서는 새로 쓰기를 할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL5) { } return false; }
    try {
      var ok = true;
      try { ok = (typeof window.confirm === 'function') ? window.confirm('입력된 가게 정보·사진·메뉴·시간표를 모두 비울까요? 저장 버튼을 누르기 전에는 기존 가게가 지워지지 않습니다.') : true; } catch (eC) { ok = true; }
      if (!ok) return false;
      if (O.step === 'home') { try { syncOwnerDom(); } catch (e0) { } }
      var oldF = O.form || {};
      var keepId = String(oldF.shopId || (O.shop && O.shop.shopId) || '');
      var keepDraft = String(oldF._draftId || (O.shop && O.shop._draftId) || '');
      var keepStatus = oldF.status || (O.shop && O.shop.status) || '';
      var keepBiz = oldF.bizStatus || (O.shop && O.shop.bizStatus) || 'open';
      var keepClosed = Array.isArray(oldF.closedDates) ? oldF.closedDates.slice() : [];
      var blank = freshForm({});
      blank.shopId = keepId; blank._draftId = keepDraft; blank.status = keepStatus; blank.bizStatus = keepBiz; blank.closedDates = keepClosed;
      blank.category = 'massage'; blank.categoryLabel = ''; blank.subCategory = ''; blank.subCategoryKey = '';
      blank.sections = [];
      blank._v438New = true;   /* v438: 새로 쓰기 직후 미저장 초안 — 대분류 카테고리 잠금 해제 */
      O.form = blank;
      O.tab = 'basic'; O.secIdx = 0; O.schedSectionId = ''; O.calDays = null; O.calMonth = todayStr().slice(0, 7) + '-01'; O.date = ''; O.slots = [];
      O.counterId = ''; O.rejectId = ''; O.err = ''; O.noteKind = 'ok';
      O.note = '새로 쓰기 — 입력 내용을 모두 비웠어요. 저장을 누르기 전에는 기존 가게가 그대로 남아 있어요.';
      /* v437: 로컬 초안 캐시(사진·효과 로컬 저장 v385, v436 세부 카테고리, v420 카테고리)만 비운다 — 서버 데이터는 손대지 않는다 */
      try {
        var sid = keepId || keepDraft;
        if (sid) {
          try { localStorage.removeItem('jb385_shop_local_v1:' + sid); } catch (eL0) { }
          try {
            var r436 = JSON.parse(localStorage.getItem('jb436_subcat_v1') || '{}');
            if (r436 && typeof r436 === 'object' && r436[sid]) { delete r436[sid]; localStorage.setItem('jb436_subcat_v1', JSON.stringify(r436)); }
          } catch (eL1) { }
          try {
            var r420 = JSON.parse(localStorage.getItem('jb420_shopcat_v1') || '{}');
            if (r420 && typeof r420 === 'object' && r420[sid]) { delete r420[sid]; localStorage.setItem('jb420_shopcat_v1', JSON.stringify(r420)); }
          } catch (eL2) { }
          try { if (typeof window.v420ShopCatClear === 'function') window.v420ShopCatClear(sid); } catch (eL3) { }
        }
      } catch (eL4) { }
      renderOwner();
      try { var sc = el('v381OwnerModal'); if (sc && sc.scrollTo) sc.scrollTo(0, 0); } catch (eS) { }
      try { toast('입력 내용을 모두 비웠어요 · 저장하기 전에는 기존 가게가 그대로예요'); } catch (eT) { }
      try { window.__v437Fresh = { at: Date.now(), shopId: keepId, draft: keepDraft }; } catch (eW) { }
      return true;
    } catch (e) { return false; }
  }
  /* v397 92번: 상단 가로 칩 → [현재 가게명 ▾] 드롭다운 + [+](가게 추가) + [직원|사장] + [🔒] 잠금
     · 기존 회귀 호환: #v393BranchTabs(overflow-x:auto) 안에 .v393BranchTab(data-id · on) 버튼을 그대로 두고, 접힘 상태만 hidden */
  function ownerHeadHtml(f) {
    var shops = O.shops || [];
    var curId = String((f && f.shopId) || (O.shop && (O.shop.shopId || O.shop._draftId)) || '');
    var curName = '';
    for (var ci = 0; ci < shops.length; ci++) {
      var cs = shops[ci] || {}; var csid = String(cs.shopId || cs._draftId || '');
      if (csid === curId || (!!cs.shopId && String(cs.shopId) === String(curId))) { curName = String(cs.name || '').trim() || ((ci + 1) + '번 가게'); break; }
    }
    if (!curName) curName = String((f && f.name) || '').trim() || '내 가게';
    var staff = isStaffLocked();
    var srvStaff = isServerStaff();
    var h = '<div class="v381Head v393OwnerHead v397OwnerHead">';
    h += '<div class="v397DdWrap" id="v397ShopDd">';
    h += '<button type="button" class="v397DdBtn" id="v397ShopDdBtn" data-v397-act="ddToggle" aria-haspopup="listbox" aria-expanded="false" aria-label="가게 선택 — ' + esc(curName) + '"><span class="v397DdName" id="v397ShopDdName">' + esc(curName) + '</span><i class="v397DdCaret" aria-hidden="true">▾</i></button>';
    h += '<div class="v393BranchTabs v397DdMenu" id="v393BranchTabs" role="tablist" aria-label="가게 지점" hidden>';
    for (var i = 0; i < shops.length; i++) {
      var s = shops[i] || {}; var sid = String(s.shopId || s._draftId || '');
      var nm = String(s.name || '').trim() || ((i + 1) + '번 가게');
      var on = sid === curId || (!!s.shopId && String(s.shopId) === String(curId));
      var pend = String(s.status || '') === 'pending';
      h += '<button type="button" class="v393BranchTab v397DdItem' + (on ? ' on' : '') + (pend ? ' v396PendTab' : '') + '" role="tab" aria-selected="' + (on ? 'true' : 'false') + '" data-v381-act="ownerShopSwitch" data-id="' + esc(sid) + '" data-idx="' + (i + 1) + '"><span class="v397DdItemName">' + esc(nm) + '</span>' + (pend ? '<em class="v396PendTag">승인 대기</em>' : '') + '</button>';
    }
    h += '</div></div>';
    h += '<div class="v397HeadRight">';
    if (srvStaff) {
      /* v401 56번: 직원 계정 — 가게 추가(사장님 전용)·역할 전환·PIN 잠금을 숨기고 「직원으로 참여 중」 배지 표시 */
      h += '<span class="v401StaffBadge" id="v401StaffBadge">직원으로 참여 중</span>';
    } else {
      h += '<button type="button" class="v393BranchAdd v397HeadAdd' + (staff ? ' locked' : '') + '" id="v393BranchAdd" data-v381-act="ownerShopAdd" aria-label="가게 추가" title="가게 추가"' + (staff ? ' disabled' : '') + '>+ 가게 추가</button>';
      h += '<div class="v397RoleSeg" id="v397RoleSeg" role="group" aria-label="편집 권한 (직원 | 사장)">' +
        '<button type="button" class="v397RoleBtn staff' + (staff ? ' on' : '') + '" id="v397RoleStaff" data-v397-act="roleStaff" aria-pressed="' + (staff ? 'true' : 'false') + '">직원</button>' +
        '<button type="button" class="v397RoleBtn owner' + (!staff ? ' on' : '') + '" id="v397RoleOwner" data-v397-act="roleOwner" aria-pressed="' + (!staff ? 'true' : 'false') + '">사장</button></div>';
      h += '<button type="button" class="v397LockBtn' + (staff ? ' locked' : '') + '" id="v397LockBtn" data-v397-act="lockTap" aria-label="' + (staff ? '편집 잠김 — 탭하면 PIN 입력' : '편집 잠금 (직원 모드로 전환)') + '" aria-pressed="' + (staff ? 'true' : 'false') + '">' + (staff ? '🔒' : '🔓') + '</button>';
    }
    h += '<button type="button" class="v381X" data-v381-act="closeOwner" aria-label="닫기">✕</button>';
    h += '</div></div>';
    return h;
  }
  /* v397 92번: 직원 모드 잠금 — 3. 시간표만 수정 가능, 나머지 전면 잠김 */
  function isStaffLocked() { return String(O.role || 'owner') === 'staff'; }
  /* v401 106·56번: 서버가 알려 준 직원 계정(shop.role === 'staff') — 권한(perms) 별로 편집 허용/잠금을 나눈다.
     · bookings: 예약 현황·예약 대화방 / schedule: 3. 시간표 / info: 1. 기본 정보(+사진) / menu: 2. 섹션·품목 */
  function isServerStaff() { try { return !!(O.shop && String(O.shop.role || '') === 'staff'); } catch (eSS) { return false; } }
  function staffPerm(key) {
    if (!isServerStaff()) return true;
    try { if (window.jb401Staff && typeof window.jb401Staff.permOf === 'function') return !!window.jb401Staff.permOf(key, O.shop); } catch (eSP) { }
    var p = (O.shop && O.shop.perms) || {};
    if (typeof p[key] === 'boolean') return p[key];
    return !!({ bookings: true, schedule: true, info: false, menu: false }[key]);
  }
  function tabLocked(tab) {
    if (isServerStaff()) {
      if (tab === 'basic') return !staffPerm('info');
      if (tab === 'sections') return !staffPerm('menu');
      if (tab === 'schedule') return !staffPerm('schedule');
      if (tab === 'inbox') return !staffPerm('bookings');
      return false;
    }
    return isStaffLocked() && tab !== 'schedule';
  }
  function syncOwnerRole() {
    if (isServerStaff()) { O.role = 'staff'; return O.role; }
    try { O.role = (window.jb397Ux && window.jb397Ux.pin && window.jb397Ux.pin.has()) ? 'staff' : 'owner'; } catch (eRole0) { O.role = 'owner'; }
    return O.role;
  }
  function staffLockPanelHtml(tab) {
    try { if (window.jb401Staff && typeof window.jb401Staff.lockPanelHtml === 'function') return window.jb401Staff.lockPanelHtml(tab); } catch (eLP) { }
    return '<div class="v401LockPanel" id="v401LockPanel" role="status"><b>권한이 꺼져 있어요</b></div>';
  }
  function staffNoteHtml(tab) {
    try { if (window.jb401Staff && typeof window.jb401Staff.staffNoteHtml === 'function') return window.jb401Staff.staffNoteHtml(tab); } catch (eSN) { }
    return '';
  }
  function countNewBookings() { var n = 0; for (var i = 0; i < O.bookings.length; i++) if (O.bookings[i].status === 'requested' || O.bookings[i].status === 'counter_proposed' || O.bookings[i].status === 'cancel_requested') n++; return n; }
  function loadOwnerBookings() {
    if (!O.shop) return;
    /* v401 56번: bookings 권한이 꺼진 직원 계정은 예약 목록 GET 을 보내지 않는다 */
    if (isServerStaff() && !staffPerm('bookings')) { O.bookings = []; return; }
    var sidLb = String(O.shop.shopId || '');
    var seqLb = (O._bkSeq = (Number(O._bkSeq) || 0) + 1);
    ownerBookings(sidLb, { status: 'all', limit: 100 }).then(function (r) {
      if (seqLb !== O._bkSeq) return;
      var items = (r && r.ok && r.items) ? r.items : [];
      var sig = items.length + '|' + ((items[0] && (items[0].bookingId + ':' + items[0].status + ':' + (items[0].updatedAt || 0))) || '');
      var changed = sig !== O._bkSig;
      O.bookings = items; O._bkSig = sig;
      /* v399 102번: 예약 탭(수신함)을 보고 있을 때만 다시 그린다 — 홈 전환 렉 방지 */
      if (changed && O.step === 'home' && O.tab === 'inbox') renderOwner();
    }, function () { if (seqLb === O._bkSeq) O.bookings = []; });
  }
  function tabBtn(tab, label) {
    return '<button type="button" class="v381Tab' + (O.tab === tab ? ' on' : '') + '" data-v381-act="ownerTab" data-tab="' + tab + '">' + label + '</button>';
  }
  /* v392 71번: 공식 제휴사(오너 모드) 가게 공개 상태 · 내려두기/다시 공개 · 삭제(2단계 확인) */
  function ownerStatusLabel(st) { var x = String(st); return x === 'paused' ? '비공개' : (x === 'pending' ? '승인 대기' : (x === 'rejected' ? '반려됨' : '게재 중')); }
  function ownerPublishBoxHtml() {
    var f = O.form || {};
    var paused = String(f.status) === 'paused';
    var h = '<div class="v392PublishBox" id="v392PublishBox">';
    h += '<div class="v392PublishRow"><b>가게 공개 상태</b><span class="v392PubBadge ' + (paused ? 'paused' : 'active') + '" id="v392OwnerStatusBadge">' + esc(ownerStatusLabel(f.status)) + '</span></div>';
    h += '<p class="v392PublishNote">' + (paused ? '비공개 상태예요 · 유저 HoneyWay 목록 · 검색 · 상세에서 보이지 않아요. 다시 게재하면 바로 보여요.' : '지금 유저 HoneyWay 목록과 상세에 게재 중이에요. 내려두면 목록과 상세에서 잠시 숨겨요.') + '</p>';
    h += '<div class="v392PublishBtns">';
    h += paused ? '<button type="button" class="v381BtnSm v392PubOnBtn" id="v392OwnerResumeBtn" data-v381-act="ownerResume">다시 공개</button>'
                 : '<button type="button" class="v381BtnSm v392PubOffBtn" id="v392OwnerPauseBtn" data-v381-act="ownerPause">내려두기(비공개)</button>';
    h += '<button type="button" class="v381BtnSm v392DelBtn" id="v392OwnerDelBtn" data-v381-act="ownerDelAsk">삭제</button>';
    h += '</div></div>';
    return h;
  }
  function ownerSetStatus(status) {
    if (isStaffLocked()) { try { toast('🔒 직원 모드는 공개 상태를 바꿀 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL5) { } return; }
    if (!O.form || !O.form.shopId) return;
    if (O.busy) return;
    status = String(status) === 'paused' ? 'paused' : 'active';
    O.busy = true; ownerSetNote(status === 'paused' ? '내려두는 중…' : '다시 공개하는 중…', 'ok');
    ownerShopPatch({ shopId: O.form.shopId, status: status }).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        O.form.status = status; if (O.shop) O.shop.status = status;
        for (var i = 0; i < (O.shops || []).length; i++) if (String(O.shops[i].shopId) === String(O.form.shopId)) O.shops[i].status = status;
        try { toast(status === 'paused' ? '가게를 내려뒀어요 · 다시 공개할 수 있어요' : '가게를 다시 공개했어요'); } catch (eT) { }
        b385Haptic(25);
        ownerSetNote(status === 'paused' ? '가게를 내려뒀어요 · 유저 목록과 상세에서 보이지 않아요' : '가게를 다시 공개했어요 · 유저 목록과 상세에 보여요', 'ok');
        if (O.step === 'home') renderOwner();
        try { if (R.shops !== null) uLoadShops(R); } catch (eL) { }
      } else {
        ownerSetNote(promoErrByCode(r, '가게 공개 상태를 바꾸지 못했어요'), 'err');
      }
    }, function () { O.busy = false; ownerSetNote('가게 공개 상태를 바꾸지 못했어요', 'err'); });
  }
  function openOwnerDelConfirm() {
    if (isStaffLocked()) { try { toast('🔒 직원 모드는 가게를 삭제할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL6) { } return; }
    if (!O.form || !O.form.shopId) return;
    var nm = esc(O.form.name || '내 가게');
    overlay('v392OwnerDelModal',
      headHtml('가게 삭제 확인', 'ownerDelNo')
      + '<p class="v381Sub">「' + nm + '」 가게를 정말 삭제할까요?</p>'
      + '<ul class="v381WarnList"><li>가게 정보 · 사진 · 소개글 · 섹션과 품목이 모두 삭제돼요</li><li>유저 HoneyWay 목록과 상세에서 사라지고 되돌릴 수 없어요</li></ul>'
      + '<div class="v381Row2"><button type="button" class="v381BtnSm" id="v392OwnerDelNo" data-v381-act="ownerDelNo">취소</button><button type="button" class="v381BtnSm rej" id="v392OwnerDelYes" data-v381-act="ownerDelYes">삭제 확정</button></div>');
  }
  function ownerDelConfirm() {
    if (isStaffLocked()) { try { toast('🔒 직원 모드는 가게를 삭제할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL7) { } return; }
    if (!O.form || !O.form.shopId || O.busy) return;
    var sid = O.form.shopId;
    O.busy = true;
    ownerShopDelete(sid).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        closeOverlay('v392OwnerDelModal');
        var left = []; for (var i = 0; i < (O.shops || []).length; i++) if (String(O.shops[i].shopId) !== String(sid)) left.push(O.shops[i]);
        O.shops = left; setMyShopIds(left);
        try { toast('가게를 삭제했어요'); } catch (eT) { }
        b385Haptic(30);
        try { if (R.shops !== null) uLoadShops(R); } catch (eL) { }
        if (left.length) { O.shop = left[0]; startOwnerHome(); }
        else { O.shop = null; O.form = null; O.step = 'pin'; OWNER_SECTOR.authed = false; OWNER_SECTOR.shopIds = []; closeOverlay('v381OwnerModal'); try { if (ch3M() && typeof ch3M().render === 'function') ch3M().render(); } catch (eR) { } if (R.shops !== null) uLoadShops(R); }
      } else {
        closeOverlay('v392OwnerDelModal');
        ownerSetNote(promoErrByCode(r, '가게를 삭제하지 못했어요'), 'err');
        if (O.step === 'home') renderOwner();
      }
    }, function () { O.busy = false; closeOverlay('v392OwnerDelModal'); ownerSetNote('가게를 삭제하지 못했어요', 'err'); });
  }
  /* v399 103번-4: 반려 상태 — 사유·검토 시각·검토자 표시 + [재신청](pending) 버튼 */
  function ownerRejectedBoxHtml() {
    var f = O.form || {};
    var reason = String(f.reviewReason || '').trim();
    var when = '';
    try { if (f.reviewedAt) { var d = new Date(Number(f.reviewedAt)); if (!isNaN(d.getTime())) when = d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes()); } } catch (e0) { }
    var h = '<div class="v392PublishBox v396PendingBox v399RejectedBox" id="v399RejectedBox">';
    h += '<div class="v392PublishRow v399PendRow"><b>가게 공개 상태</b><span class="v392PubBadge rejected" id="v399OwnerRejectedBadge">반려됨</span>'
      + '<button type="button" class="v399HelpQ" id="v399PendingHelpBtn" data-v399-act="pendingHelp" aria-label="승인 대기 도움말" aria-haspopup="dialog">?</button></div>';
    h += '<div class="v399RejectReason" id="v399RejectReason">반려 사유 · ' + esc(reason || '사유가 적혀 있지 않아요') + '</div>';
    if (when || f.reviewedBy) h += '<div class="v399RejectMeta">' + (when ? '검토 ' + esc(when) : '') + (f.reviewedBy ? (when ? ' · ' : '') + '검토자 ' + esc(String(f.reviewedBy)) : '') + '</div>';
    h += '<p class="v392PublishNote">사유를 확인하고 내용을 고친 뒤 [재신청]을 누르면 다시 승인을 요청할 수 있어요. 승인 전에도 저장해 둔 내용은 그대로 남아 있어요.</p>';
    h += '<div class="v399PendBtns"><button type="button" class="v399ReapplyBtn" id="v399ReapplyBtn" data-v399-act="reapply">재신청</button></div>';
    h += '</div>';
    return h;
  }
  function ownerPendingBoxHtml() {
    var f = O.form || {};
    var h = '<div class="v392PublishBox v396PendingBox v399PendingBox" id="v396PendingBox">';
    h += '<div class="v392PublishRow v399PendRow"><b>가게 공개 상태</b><span class="v392PubBadge pending" id="v396OwnerPendingBadge">승인 대기</span>'
      + '<button type="button" class="v399HelpQ" id="v399PendingHelpBtn" data-v399-act="pendingHelp" aria-label="승인 대기 도움말" aria-haspopup="dialog">?</button></div>';
    h += '<p class="v392PublishNote">운영팀 확인 후 게재됩니다 · 승인되면 유저 HoneyWay 목록과 상세에 보여요. 지금도 가게 정보 · 사진 · 메뉴 · 시간표를 미리 저장해 둘 수 있어요.</p>';
    h += '<div class="v399PendBtns"><button type="button" class="v381BtnSm v399ApproveMailBtn" id="v399PendingMailBtn" data-v399-act="pendingMail">승인 요청 메일 보내기</button></div>';
    h += '</div>';
    return h;
  }
  /* v399 100번: 상단 요약 카드 오른쪽 배지 — pending 이면 승인 대기, paused 면 비공개, 그 밖에는 게재 중/휴무 */
  function ownerSummaryBadgeHtml(f) {
    var st = String((f && f.status) || '');
    if (st === 'pending') return '<span class="v392PubBadge pending v399SumPending" id="v392OwnerCardStatus" data-biz="pending">승인 대기</span>';
    if (st === 'rejected') return '<span class="v392PubBadge rejected v399SumRejected" id="v392OwnerCardStatus" data-biz="rejected">반려됨</span>';
    if (st === 'paused') return '<span class="v393BizBadge closed v381Tier v399SumPaused" id="v392OwnerCardStatus" data-biz="closed">비공개</span>';
    return bizBadgeHtml(f, 'v392OwnerCardStatus', 'v381Tier');
  }
  function renderOwner() {
    if (O.step === 'pin') return renderOwnerPin();
    if (O.step === 'preview') return renderOwnerPreview();
    var f = O.form || {};
    var srvStaff = isServerStaff();
    var h = (OWNER_SECTOR.authed ? sectorBarHtml('owner') : '') + ownerHeadHtml(f);
    h += '<div class="v381OwnerBar"><button type="button" class="v381BtnSm" id="v381OwnerPreviewBtn" data-v381-act="ownerPreview">유저 화면으로 미리 보기</button>';
    /* v401 56번: 직원 계정 — 예약 응대(bookings) 권한이 꺼져 있으면 예약 현황 창 입구를 숨긴다 */
    /* v437: [예약 현황 창 열기] → [새로 쓰기](초안 전체 비우기) 로 교체 · 버튼 크기·위치·클래스 그대로, 텍스트만 새로 쓰기 */
    if (!(srvStaff && !staffPerm('bookings'))) h += '<button type="button" class="v381BtnSm v437FreshBtn" id="v437OwnerFreshBtn" data-v381-act="ownerFreshStart" aria-label="새로 쓰기">새로 쓰기</button>';
    h += '</div>';
    /* v393 74번-8: 상단 상태 배지 = 오늘 영업 중(초록)/휴무(회색) — 내려두기(비공개)는 아래 공개 상태 박스에서 따로 관리 */
    h += '<div class="v381OwnerCard"><div class="v381ShopTop"><b>' + esc(f.name || '내 가게') + '</b>' + ownerSummaryBadgeHtml(f) + '</div>'
      + '<small>' + esc(catLabelOf(f) || '마사지 · 스파 · 네일') + (f.region ? ' · ' + esc(f.region) : '') + ' · 섹션 ' + (f.sections ? f.sections.length : 0) + '개 · 사진 ' + (f.photos ? f.photos.length : 0) + '장</small></div>';
    /* v396 P0: status === 'pending' 지점은 [승인 대기] 배지 + "운영팀 확인 후 공개됩니다" 안내(내려두기/열기 버튼 대신)
       v399 103번-4: rejected 는 사유·검토 정보 + [재신청] 버튼 */
    /* v401 56번: 직원 계정에는 사장님 전용 공개 상태 박스(내려두기·다시 공개·삭제·승인 대기·반려)를 보여 주지 않는다 */
    if (!srvStaff) {
      if (String(f.status || '') === 'pending') h += ownerPendingBoxHtml();
      else if (String(f.status || '') === 'rejected') h += ownerRejectedBoxHtml();
      else h += ownerPublishBoxHtml();
    }
    /* v396 ⑦: 오너 3탭 번호·순서 [1. 기본 정보] · [2. 섹션·품목] · [3. 시간표] */
    h += '<div class="v381Tabs v393OwnerTabs" id="v393OwnerTabs">' + tabBtn('basic', '1. 기본 정보') + tabBtn('sections', '2. 섹션·품목') + tabBtn('schedule', '3. 시간표') + '</div>';
    h += '<div class="v381Note' + (O.noteKind === 'err' ? ' err' : '') + '" id="v381OwnerNote"' + (O.note ? '' : ' hidden') + '>' + esc(O.note || '') + '</div>';
    var body = O.tab === 'sections' ? renderOwnerSectionsHtml() : (O.tab === 'schedule' ? renderOwnerScheduleHtml() : (O.tab === 'inbox' ? renderOwnerInboxHtml() : renderOwnerBasicHtml()));
    /* v401 56번: 서버 직원 계정 — 권한(perms)이 켜진 탭만 편집 화면을 만들고 꺼진 탭은 「권한이 꺼져 있어요」 잠금 패널만 보여준다 */
    if (srvStaff) {
      if (tabLocked(O.tab)) body = staffLockPanelHtml(O.tab);
      else body = staffNoteHtml(O.tab) + body;
    } else /* v397 92번: 직원 모드 — 시간표 외 탭은 잠금 안내 배너 + 입력 전면 잠김(applyLockUi) */
    if (isStaffLocked()) {
      if (O.tab !== 'schedule') {
        body = '<div class="v397LockBanner" id="v397LockBanner" role="alert"><b>🔒 직원 모드 — 이 화면은 잠겨 있어요</b><span>직원 모드에서는 3. 시간표(예약 가능 시간 · 마감 · 휴무)만 수정할 수 있어요. 기본 정보 · 섹션·품목 · 가격/할인 · 소개글 · 가게 추가 · 비공개/삭제는 사장 모드에서만 바꿀 수 있어요.</span><button type="button" class="v397LockUnlockBtn" data-v397-act="roleOwner">사장 모드로 전환 (PIN 입력)</button></div>' + body;
      } else {
        body = '<div class="v397StaffNote" id="v397StaffNote">직원 모드 · 3. 시간표(예약 가능 시간 · 마감 · 휴무)만 수정할 수 있어요</div>' + body;
      }
    }
    h += '<div id="v381OwnerBody" class="' + ((srvStaff && tabLocked(O.tab)) ? 'v401BodyLocked' : ((!srvStaff && isStaffLocked() && O.tab !== 'schedule') ? 'v397BodyLocked' : '')) + '" data-tab="' + esc(String(O.tab || 'basic')) + '">' + body + '</div>';
    /* v396 ⑦: 오너 모드 맨 아래 — 운영팀 문의 · 불편 접수 (1순위 BeeChat 운영자 1:1, 2순위 mailto) */
    h += '<button type="button" class="v381BtnSm v396ContactBtn" id="v396OwnerContactBtn" data-v381-act="ownerContact">운영팀 문의 · 불편 접수</button>';
    overlay('v381OwnerModal', h);
    /* v393: 오너 모달을 다시 그릴 때마다 상단 예약 현황 창 배지(2색)를 최신 상태로 되살린다 */
    try { if (window.jb389OwnerWin && jb389OwnerWin.badges && jb389OwnerWin.badges.sync) jb389OwnerWin.badges.sync(); } catch (eBz) { }
    /* v397 92번: 직원 모드면 잠금 DOM 적용(입력 disabled + 잠금 표시) */
    try { if (window.jb397Ux && typeof window.jb397Ux.applyLockUi === 'function') window.jb397Ux.applyLockUi(); } catch (eLk) { }
    /* v401 106·56번: 오너 「직원 관리」 입구 · 직원 화면(탭 잠금 표시·배지·예약 응대 숨김) 보정 */
    try { if (window.jb401Staff && typeof window.jb401Staff.afterOwnerRender === 'function') window.jb401Staff.afterOwnerRender(); } catch (e401) { }
  }
  function curOptions(cur) {
    var c = String(cur || 'THB').toUpperCase(), h = '', found = false;
    for (var i = 0; i < CUR_LIST.length; i++) { if (CUR_LIST[i] === c) found = true; h += '<option value="' + CUR_LIST[i] + '"' + (CUR_LIST[i] === c ? ' selected' : '') + '>' + CUR_LIST[i] + '</option>'; }
    if (!found && c) h += '<option value="' + esc(c) + '" selected>' + esc(c) + '</option>';
    return h;
  }
  function catOptions(cur) {
    /* v397 91번: 유저 HoneyWay 탭과 1:1 동일한 9개 카테고리 키·라벨 */
    var ks = CAT_KEYS.slice(), h = '';
    cur = String(cur || 'massage'); if (cur === 'restaurant' || cur === 'cafe') cur = 'food'; if (cur === 'shop') cur = 'etc';
    for (var i = 0; i < ks.length; i++) h += '<option value="' + ks[i] + '"' + (ks[i] === cur ? ' selected' : '') + '>' + esc(CATLAB[ks[i]]) + '</option>';
    return h;
  }
  /* ---- 오너: 기본 정보 탭 ---- */
  /* v386: 오너 가게 소개글 — 네이버 스마트에디터 스타일 전체 화면 편집기(#v386EditorModal) */
  function ownerBlocksSummary(blocks) {
    var arr = Array.isArray(blocks) ? blocks : [];
    var c = { text: 0, photo: 0, quote: 0, divider: 0 }, first = '';
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i] || {};
      if (b.type === 'photo') c.photo++;
      else if (b.type === 'quote') { c.quote++; if (!first && b.text) first = String(b.text); }
      else if (b.type === 'divider') c.divider++;
      else { c.text++; if (!first && b.text) first = String(b.text); }
    }
    return { n: arr.length, text: c.text, photo: c.photo, quote: c.quote, divider: c.divider, first: first };
  }
  /* v396 추가: 소개글 사진 미리보기 — introBlocks 사진(photo/image/img 등)의 url/src 수집 (R2 URL · data: 모두) */
  function introPhotoUrls(blocks) {
    var out = [];
    var arr = Array.isArray(blocks) ? blocks : [];
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i] || {};
      var ty = String(b.type || '').toLowerCase();
      var isImg = (ty === 'photo' || ty === 'image' || ty === 'img' || ty === 'picture' || (ty === '' && (b.url || b.src)));
      if (!isImg) continue;
      var u = String(b.url || b.src || '');
      if (u && (u.indexOf('data:image/') === 0 || /^https?:\/\//i.test(u) || u.indexOf('/media/') === 0 || u.indexOf('modules/') === 0)) out.push(u);
    }
    return out;
  }
  function ownerEditorSave(blocks) {
    if (tabLocked('basic')) { try { toast(isServerStaff() ? '권한이 꺼져 있어요' : '🔒 직원 모드는 소개글을 수정할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL1) { } return; }
    if (!O.form) return;
    var bb = B385();
    var norm = bb ? bb.normalizeBlocks(blocks) : blocks;
    O.form.introBlocks = norm;
    try { if (bb) O.form.description = bb.blockTextJoin(norm, 2000); } catch (e0) { }
    /* 등록 → 기존 가게 정보 저장 흐름 그대로 PUT /owner/shop + 로컬 캐시 폴백 + "저장되었습니다." 토스트·진동 */
    ownerBasicSave();
  }
  function openShopEditor() {
    if (tabLocked('basic')) { try { toast(isServerStaff() ? '권한이 꺼져 있어요' : '🔒 직원 모드는 소개글을 수정할 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL2) { } return false; }
    try {
      if (!O.form) syncOwnerDom();
      var f = O.form || {};
      var ed = window.jb386Editor;
      if (ed && typeof ed.open === 'function') {
        ed.open({
          shopId: f.shopId || '', title: '가게 소개글', blocks: Array.isArray(f.introBlocks) ? f.introBlocks : [],
          onSave: function (blocks) { ownerEditorSave(blocks); }
        });
        return true;
      }
      toast('편집기를 불러오는 중이에요 · 잠시 후 다시 눌러 주세요');
    } catch (e1) { }
    return false;
  }
  /* v392 73번(오너 모드 누적 렉): 사진 그리드는 그리드 DOM 만 부분 갱신 — 전체 오너 폼·다른 dataURL 을 다시 그리지 않는다 */
  function ownerPhotoGridHtml() {
    var f = O.form || {};
    var h = '';
    var photos = f.photos || [];
    if (!f.cover && photos.length) f.cover = photos[0];
    for (var i = 0; i < photos.length; i++) {
      var isCov = (f.cover || photos[0]) === photos[i];
      h += '<div class="v381PhotoWrap v388PhotoWrap' + (isCov ? ' is-cover' : '') + '" data-v388-cover="' + (isCov ? '1' : '0') + '"><img class="v381Photo" src="' + esc(rmu398(photos[i])) + '" alt="가게 사진 ' + (i + 1) + '" onerror="try{window.v398ImgErr(this)}catch(e){}">' +
        '<button type="button" class="v388CoverBtn" data-v381-act="ownerPhotoCover" data-i="' + i + '" aria-label="대표 사진으로 선택">' + (isCov ? '대표' : '대표 사진') + '</button>' +
        '<button type="button" class="v381PhotoDel" data-v381-act="ownerPhotoDel" data-i="' + i + '" aria-label="사진 삭제">✕</button></div>';
    }
    if (photos.length < 5) h += '<label class="v381PhotoAdd" id="v381PhotoAddLabel">+ 사진 추가<input type="file" id="v381PhotoInput" accept="image/*" multiple hidden></label>';
    return h;
  }
  function paintOwnerPhotoGrid() {
    try { var g = el('v381PhotoGrid'); if (g && O.form) g.innerHTML = ownerPhotoGridHtml(); } catch (e) { }
  }
  function renderOwnerBasicHtml() {
    var f = O.form || {};
    var h = '<div class="v381SecTtl"><b>사진</b><span>최대 5장 · 한 번에 여러 장 선택 · 앱에 맞게 자동 축소</span></div>';
    h += '<div class="v381PhotoGrid" id="v381PhotoGrid">' + ownerPhotoGridHtml() + '</div>';
    /* v397 82번: hero 슬라이드쇼 전환 효과 12종 + 속도 3종 */
    var hFx = normHeroFx(f.heroEffect), hSpd = normHeroSpeed(f.heroSpeed);
    /* v408: [전환 효과 ▾] | [속도 ▾] | [밝기·분위기 ▾] 3칸 조합 드롭다운 — 기존 12종 + 커튼 · 아이리스 · 대각선 와이프 · 회전 줌 · 수직 슬라이드 */
    var hFxV2 = normHeroFxV2(f.heroEffectV2 || f.heroEffect), hMood = normHeroMood(f.heroMood);
    var FX_LAB = [['fade_zoom', '페이드 + 줌'], ['fade', '페이드'], ['slide_x', '가로 슬라이드'], ['slide_y', '세로 슬라이드'], ['zoom_cut', '줌 컷'], ['pan_kb', '패닝'], ['card_stack', '카드 스택'], ['blur_fade', '블러 페이드'], ['wipe', '와이프'], ['flip', '플립'], ['curtain', '커튼 분할'], ['iris', '원형 아이리스'], ['diag_wipe', '대각선 와이프'], ['rot_zoom', '회전 줌'], ['vslide', '수직 슬라이드'], ['random', '랜덤'], ['none', '효과 없음']];
    var SPD_LAB = [['slow', '느리게'], ['normal', '보통'], ['fast', '빠르게']];
    var MOOD_LAB = [['default', '기본'], ['bright', '화사하게'], ['flash', '화이트 플래시'], ['blackfade', '블랙 페이드'], ['glow', '은은한 글로우'], ['warm', '웜 톤'], ['cool', '쿨 시네마'], ['dark', '어둡게'], ['mono', '흑백']];
    h += '<div class="v381SecTtl"><b>사진 전환 효과</b><span>가게 상세 맨 위 사진 슬라이드쇼 · 효과 · 속도 · 밝기 조합</span></div>';
    h += '<div class="v397HeroSel" id="v397HeroSel"><div class="v381Row3 v408HeroRow"><label class="v381Fld"><span>전환 효과 ▾</span><select id="v397HeroEffect">';
    for (var fxi = 0; fxi < FX_LAB.length; fxi++) h += '<option value="' + FX_LAB[fxi][0] + '"' + (FX_LAB[fxi][0] === hFxV2 ? ' selected' : '') + '>' + FX_LAB[fxi][1] + '</option>';
    h += '</select></label><label class="v381Fld"><span>속도 ▾</span><select id="v397HeroSpeed">';
    for (var spi = 0; spi < SPD_LAB.length; spi++) h += '<option value="' + SPD_LAB[spi][0] + '"' + (SPD_LAB[spi][0] === hSpd ? ' selected' : '') + '>' + SPD_LAB[spi][1] + '</option>';
    h += '</select></label><label class="v381Fld"><span>밝기·분위기 ▾</span><select id="v397HeroMood">';
    for (var mdi = 0; mdi < MOOD_LAB.length; mdi++) h += '<option value="' + MOOD_LAB[mdi][0] + '"' + (MOOD_LAB[mdi][0] === hMood ? ' selected' : '') + '>' + MOOD_LAB[mdi][1] + '</option>';
    h += '</select></label></div></div>';
    /* v397 82#8: 짧은 영상·GIF 직접 업로드 버튼과 5줄 안내 삭제 — [홍보 영상 링크 붙이기] 1개만 유지 */
    h += '<div class="v381SecTtl"><b>가게 홍보 영상</b><span>유튜브 · 쇼츠 · 인스타 릴스 링크</span></div>';
    h += '<div class="v388MediaBox v397MediaBox" id="v388MediaBox">';
    h += '<div class="v388MediaRow">' +
      '<button type="button" class="v381BtnSm v388MediaBtn" id="v388PromoLinkBtn" data-v381-act="promoLinkOpen">홍보 영상 링크 붙이기</button>' +
      '</div>';
    h += '<p class="v388MediaNote" id="v388PromoLinkNote">유튜브 · 쇼츠 · 인스타 릴스 링크를 붙여 주세요! 유튜브 · 쇼츠는 가게 상세에서 바로 재생되고, 릴스는 보기 버튼으로 열려요.</p>';
    if (f.promoVideoLink) h += '<div class="v388MediaPrev" id="v388OwnerPromoLink"><span>' + promoLinkPrevHtml(f.promoVideoLink) + '</span><button type="button" class="v381BtnXs" data-v381-act="promoLinkDel">링크 삭제</button></div>';
    h += '</div>';
    h += '<label class="v381Fld"><span>가게 이름 (필수)</span><input id="v381OBName" maxlength="60" value="' + esc(f.name || '') + '" placeholder="예: 가게 이름"></label>';
    /* v386: 가게 소개글 — 네이버 스마트에디터 스타일 전체 화면 편집기(#v386EditorModal)로 교체 */
    var blkS = ownerBlocksSummary(f.introBlocks || []);
    h += '<div class="v381SecTtl"><b>가게 소개글</b><span>사진과 글을 자유롭게 — 네이버 블로그처럼</span></div>';
    h += '<div class="v386EdEntry" id="v381BlkEditor">';
    if (blkS.n) {
      h += '<div class="v386EdSum"><b>' + esc(blkS.first ? (blkS.first.length > 46 ? blkS.first.slice(0, 46) + '…' : blkS.first) : '소개글') + '</b><small>글 ' + blkS.text + ' · 사진 ' + blkS.photo + ' · 인용구 ' + blkS.quote + ' · 구분선 ' + blkS.divider + '</small></div>';
    } else {
      h += '<div class="v386EdSum"><b>아직 소개글이 없어요</b><small>사진을 넣고 그 밑에 글을 이어 쓰는 네이버 블로그 방식이에요</small></div>';
    }
    h += '<button type="button" class="v381BtnPri" id="v381BlkOpenEditor" data-v381-act="openEditor">소개글 ' + (blkS.n ? '편집' : '작성') + '</button>';
    h += '</div>';
    /* v396 추가: 소개글 사진 썸네일 미리보기 스트립 — [소개글 편집] 바로 아래 · 사진 0장이면 숨김 */
    var iph = introPhotoUrls(f.introBlocks);
    if (iph.length) {
      h += '<div class="v396EdThumbs" id="v396EdThumbs" aria-label="소개글 사진 미리보기">';
      for (var ipi = 0; ipi < iph.length; ipi++) h += '<button type="button" class="v396EdThumb" data-v381-act="openEditor" aria-label="소개글 편집 열기 (사진 ' + (ipi + 1) + ')"><img src="' + esc(rmu398(iph[ipi])) + '" alt="" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}"></button>';
      h += '</div>';
    }
    h += '<label class="v381Fld"><span>영업시간</span><input id="v381OBHours" maxlength="120" value="' + esc(f.hours || '') + '" placeholder="예: 매일 10:00–22:00 (라스트 오더 21:30)"></label>';
    /* v393 74번-8: 영업 상태 2종(영업 중=초록 / 휴무=회색) — 날짜별 휴무는 [시간표] 탭의 [이날 휴무] */
    var bz = (String(f.bizStatus || '') === 'closed') ? 'closed' : 'open';
    h += '<div class="v381SecTtl"><b>가게 상태</b><span>오늘 가게 카드 상단 배지 · 2종</span></div>';
    h += '<div class="v393BizSeg" id="v393BizSeg" role="group" aria-label="영업 상태">' +
      '<button type="button" class="v393BizBtn open' + (bz === 'open' ? ' on' : '') + '" data-v381-act="ownerBizStatus" data-v="open" aria-pressed="' + (bz === 'open' ? 'true' : 'false') + '">게재 중</button>' +
      '<button type="button" class="v393BizBtn closed' + (bz === 'closed' ? ' on' : '') + '" data-v381-act="ownerBizStatus" data-v="closed" aria-pressed="' + (bz === 'closed' ? 'true' : 'false') + '">휴무</button></div>';
    h += '<div class="v381BkNote" id="v393BizNote">' + (isClosedToday(f) ? '오늘은 휴무로 표시돼요.' : '오늘은 게재 중으로 표시돼요.') + '</div>';
    h += '<div class="v381SecTtl"><b>위치</b><span>구글 지도 링크 · 주소에서 좌표를 자동으로 찾아요</span></div>';
    h += '<div class="v381Row2"><label class="v381Fld"><span>지역 (도시)</span><input id="v381OBRegion" maxlength="60" value="' + esc(f.region || '') + '" placeholder="예: Bangkok"></label><label class="v381Fld"><span>랜드마크 한 줄</span><input id="v381OBLandmark" maxlength="120" value="' + esc(f.landmark || '') + '" placeholder="예: 아속역 3번 출구 도보 5분"></label></div>';
    /* v397 89번: 주소 입력칸 오른쪽 [지도 검색] — 0원 무료(구글 지도 열기 + OSM Nominatim 자동 채우기) */
    h += '<div class="v381Fld v397AddrFld"><span>주소</span><div class="v397AddrRow"><input id="v381OBAddress" maxlength="200" value="' + esc(f.address || '') + '" placeholder="현지 주소"><button type="button" class="v397MapBtn" id="v397MapSearchBtn" data-v397-act="mapSearch" aria-label="지도 검색">지도 검색</button></div></div>';
    h += '<label class="v381Fld"><span>현지어 주소 (택시에 보여 줄 주소)</span><input id="v381OBLocalAddress" maxlength="200" value="' + esc(f.localAddress || '') + '" placeholder="현지 언어로 된 주소"></label>';
    /* v385 39번: 위도·경도 숫자 입력 칸 숨김 — 구글 지도 공유 링크/주소에서 자동 추출, 저장된 좌표는 숨은 칸에 유지 */
    h += '<label class="v381Fld"><span>구글 지도 공유 링크 (붙여넣으면 위치 자동 저장)</span><input id="v381OBMapUrl" maxlength="500" value="' + esc(f.mapUrl || '') + '" placeholder="https://maps.google.com/... @13.7373,100.5600"></label>';
    h += '<input type="hidden" id="v381OBLat" value="' + (f.lat == null ? '' : esc(String(f.lat))) + '"><input type="hidden" id="v381OBLng" value="' + (f.lng == null ? '' : esc(String(f.lng))) + '">';
    h += '<div class="v385LocNote" id="v385LocNote">' + ((f.lat != null && f.lng != null) ? ('저장된 위치 좌표 · ' + Number(f.lat).toFixed(6) + ', ' + Number(f.lng).toFixed(6)) : '아직 위치 좌표가 없어요 — 구글 지도 공유 링크를 붙여넣어 주세요') + '</div>';
    /* v394: 가게 현지 시간대(tz) — 지역(도시)으로 자동 매핑해 저장·취소 마감 계산에 사용 */
    var tzShow = String(f.tz || tzForCity((f.region || '') + ' ' + (f.country || '')) || '');
    h += '<div class="v385LocNote v394TzNote" id="v394TzNote" data-tz="' + esc(tzShow) + '">' + (tzShow ? ('현지 시간대 자동 설정 · ' + esc(tzShow) + ' · 예약 시간과 취소 마감을 이 시간대로 계산해요') : '지역(도시)을 적으면 현지 시간대(tz)를 자동으로 맞춰 드려요') + '</div>';
    h += '<div class="v381SecTtl"><b>안내</b><span>유저 예약 화면에 그대로 보여요</span></div>';
    h += '<div class="v381Row2"><label class="v381Fld"><span>평균 답장 시간 (분)</span><input id="v381OBAvgReply" type="number" min="0" max="1440" value="' + esc(String(f.avgReplyMinutes || 0)) + '"></label><label class="v381Fld"><span>카테고리</span><select id="v381OBCategory">' + catOptions(f.category) + '</select></label></div>';
    /* v393: 기타(etc) 선택 시 업종 직접 입력 칸 노출 → categoryLabel (최대 30자) */
    h += '<label class="v381Fld v393CatLabelFld" id="v393CatLabelWrap"' + (String(f.category || '') === 'etc' ? '' : ' hidden') + '><span>업종 이름 (기타 선택 시 · 30자)</span><input type="text" id="v381OBCategoryLabel" maxlength="30" value="' + esc(cleanCategoryLabel(f.categoryLabel)) + '" placeholder="예: 렌터카, 다이빙, 사진관"></label>';
    /* v437: 자유 텍스트 [취소 안내] 입력칸 삭제 — 버튼식 [취소 규정](#v394CancelRule) 하나로 통일.
       기존 저장된 cancelPolicy 값은 f.cancelPolicy 에 그대로 보존되고(서버 호환 · syncOwnerDom 이 건드리지 않음), 유저 안내는 취소 규정 칩이 자동 연동한다. */
    /* v394 워커 v79: 예약 취소 규정 3단 선택 — 제한 없음(0) · N시간 전까지(1..720) · 취소 불가(-1) */
    var cr0 = cancelRuleOf(f);
    h += '<div class="v381Fld v394RuleFld" id="v394CancelRule"><span>취소 규정</span>';
    h += '<div class="v394Seg3" id="v394CancelRuleSeg" role="group" aria-label="취소 규정">' +
      '<button type="button" class="v394SegBtn' + (cr0.mode === 'none' ? ' on' : '') + '" data-v381-act="ownerCancelRule" data-mode="none" aria-pressed="' + (cr0.mode === 'none' ? 'true' : 'false') + '">제한 없음</button>' +
      '<button type="button" class="v394SegBtn' + (cr0.mode === 'before' ? ' on' : '') + '" data-v381-act="ownerCancelRule" data-mode="before" aria-pressed="' + (cr0.mode === 'before' ? 'true' : 'false') + '">N시간 전까지</button>' +
      '<button type="button" class="v394SegBtn' + (cr0.mode === 'never' ? ' on' : '') + '" data-v381-act="ownerCancelRule" data-mode="never" aria-pressed="' + (cr0.mode === 'never' ? 'true' : 'false') + '">취소 불가</button>' +
      '</div>';
    var crH = (cr0.mode === 'before' && cr0.hours > 0) ? cr0.hours : 2;
    h += '<div class="v394RuleDetail" id="v394CancelRuleDetail"' + (cr0.mode === 'before' ? '' : ' hidden') + '>';
    h += '<div class="v394PresetRow" id="v394CancelPresets">';
    var presets = [1, 2, 3, 6, 12, 24];
    for (var cpi = 0; cpi < presets.length; cpi++) h += '<button type="button" class="v394PresetBtn' + (crH === presets[cpi] ? ' on' : '') + '" data-v381-act="ownerCancelHoursSet" data-h="' + presets[cpi] + '">' + presets[cpi] + '시간</button>';
    h += '</div>';
    h += '<label class="v394HoursIn"><span>직접 입력</span><input type="number" id="v381OBCancelHours" min="1" max="720" value="' + esc(String(crH)) + '" inputmode="numeric"><em>시간 전까지 취소 가능</em></label>';
    h += '</div>';
    h += '<div class="v394RuleHint" id="v394CancelRuleHint">' + esc(cr0.label) + ' · 유저가 예약하기 전에 이 규정을 다시 확인해요</div></div>';
    h += '<label class="v381Fld"><span>노쇼 안내</span><input id="v381OBNoshow" maxlength="200" value="' + esc(f.noShowNotice || '') + '" placeholder="예: 15분 이상 지각 시 자동 취소"></label>';
    /* v394: PREMIUM 전용 할인권 ON/OFF + 할인율(%) 자동 계산 */
    var pct0 = Math.max(0, Math.min(90, Math.round(Number(f.promoDiscountPct) || 0)));
    var pctKnown = [0, 5, 10, 15, 20];
    var pctIsCustom = pctKnown.indexOf(pct0) < 0;
    h += '<div class="v381Fld v394PromoFld" id="v394PromoFld"><span>PREMIUM 전용 할인권 혜택</span>';
    h += '<label class="v394Chk" id="v394PromoOnWrap"><input type="checkbox" id="v381OBPromoEnabled"' + (f.promoBenefitEnabled !== false ? ' checked' : '') + '><span>유저 화면에 할인권 혜택 보여 주기 (ON)</span></label>';
    h += '<label class="v381Fld"><span>혜택 문구 (선택 · 120자)</span><input id="v381OBPromoBenefit" maxlength="120" value="' + esc(f.promoBenefitText || f.couponText || '') + '" placeholder="예: 프리미엄 회원 10% 할인 · 첫 방문 쿠폰"></label>';
    h += '<div class="v394PctRow"><label class="v381Fld"><span>할인율 (%)</span><select id="v381OBPromoPct">';
    for (var pki = 0; pki < pctKnown.length; pki++) h += '<option value="' + pctKnown[pki] + '"' + (!pctIsCustom && pct0 === pctKnown[pki] ? ' selected' : '') + '>' + pctKnown[pki] + '%</option>';
    h += '<option value="custom"' + (pctIsCustom ? ' selected' : '') + '>직접 입력</option></select></label>';
    h += '<label class="v381Fld v394PctCustom" id="v394PromoPctCustomWrap"' + (pctIsCustom ? '' : ' hidden') + '><span>직접 입력 (%)</span><input type="number" id="v381OBPromoPctCustom" min="0" max="90" step="1" value="' + (pctIsCustom ? pct0 : '') + '" inputmode="numeric" placeholder="0~90"></label></div>';
    h += '<div class="v394RuleHint" id="v394PromoHint">ON + 할인율이 0보다 크면 원래 금액에 취소선을 긋고 자동 계산된 최종 금액을 강조해요 · OFF면 유저 화면의 할인권 배너와 배지가 모두 숨겨져요</div></div>';
    /* v396 79번: 상세 안내 4단 직접 기입 (선택 · 빈 칸은 고정 문구 없이 유저 화면에서 숨김) */
    var ci0 = customInfoOf(f, null);
    h += '<div class="v381SecTtl"><b>상세 안내 (선택)</b><span>기입한 항목만 유저 화면에 보여요 · 빈 칸은 숨겨요</span></div>';
    h += '<div class="v396Disclaimer" id="v396Disclaimer" role="note">기입·고지하지 않은 사항으로 발생하는 고객 분쟁이나 피해에 대해서는 June bee가 책임을 지지 않습니다. 필요한 이용 요건·제한사항·환불 규정을 정확히 입력해 주세요.</div>';
    h += '<div class="v396DetailForm" id="v396DetailForm">';
    h += '<label class="v381Fld"><span>포함 (한 줄에 하나씩)</span><textarea id="v396Included" rows="3" maxlength="1200" placeholder="예: 기본 오일 마사지&#10;...">' + esc(ci0.included.join('\n')) + '</textarea></label>';
    h += '<label class="v381Fld"><span>불포함 (한 줄에 하나씩)</span><textarea id="v396Excluded" rows="3" maxlength="1200" placeholder="예: 교통비 · 개인 경비">' + esc(ci0.excluded.join('\n')) + '</textarea></label>';
    h += '<div class="v396SubTtl">예약 전 확인사항</div>';
    h += '<label class="v381Fld"><span>이용요건 (연령 · 인원 제한 등)</span><input id="v396PreRequirements" maxlength="500" value="' + esc(ci0.precheck.requirements) + '" placeholder="예: 만 18세 이상 · 최대 4인"></label>';
    h += '<label class="v381Fld"><span>추가정보 (건강 · 복장 · 반려동물 · 보관함 등)</span><input id="v396PreExtra" maxlength="500" value="' + esc(ci0.precheck.extra) + '" placeholder="예: 임산부 이용 불가"></label>';
    h += '<label class="v381Fld"><span>규정 및 제한사항 (외부 음식 금지 등)</span><input id="v396PreRules" maxlength="500" value="' + esc(ci0.precheck.rules) + '" placeholder="예: 외부 음식 반입 금지"></label>';
    h += '<label class="v381Fld"><span>준비물 (수영복 · 수건 등)</span><input id="v396PrePrepare" maxlength="500" value="' + esc(ci0.precheck.prepare) + '" placeholder="예: 수영복 · 수건 지참"></label>';
    h += '<label class="v381Fld"><span>편의성 · 접근성 (유모차 · 휠체어 가능 여부 등)</span><input id="v396PreAccess" maxlength="500" value="' + esc(ci0.precheck.access) + '" placeholder="예: 유모차 입장 가능"></label>';
    h += '<div class="v396SubTtl">이용약관</div>';
    h += '<label class="v381Fld"><span>예약확정 안내</span><input id="v396TermConfirm" maxlength="500" value="' + esc(ci0.terms.confirm) + '" placeholder="예: 사장님 승낙 후 확정 카드가 발송돼요"></label>';
    h += '<label class="v381Fld"><span>취소 및 환불 규정 (추가 문구)</span><input id="v396TermRefund" maxlength="500" value="' + esc(ci0.terms.refund) + '" placeholder="예: 당일 취소는 환불되지 않아요"></label>';
    h += '<div class="v396SubTtl">사용방법</div>';
    h += '<label class="v381Fld"><span>사용(교환) 유효기간</span><input id="v396HowValidity" maxlength="500" value="' + esc(ci0.howto.validity) + '" placeholder="예: 구매일로부터 90일"></label>';
    h += '<label class="v381Fld"><span>운영시간 · 입장 마감 (추가)</span><input id="v396HowHours" maxlength="500" value="' + esc(ci0.howto.hoursExtra) + '" placeholder="예: 입장 마감 21:00"></label>';
    h += '<label class="v381Fld"><span>바우처 종류</span><input id="v396HowVoucher" maxlength="500" value="' + esc(ci0.howto.voucher) + '" placeholder="예: 모바일 바우처 · QR 제시"></label>';
    h += '<label class="v381Fld"><span>미팅 정보</span><input id="v396HowMeeting" maxlength="500" value="' + esc(ci0.howto.meeting) + '" placeholder="예: 1층 로비에서 10분 전 집결"></label>';
    h += '</div>';
    h += '<button type="button" class="v381BtnPri" id="v381OBBasicSave" data-v381-act="ownerBasicSave">정보 저장 · 다음 단계</button>';
    return h;
  }
  function val(id) { var e = el(id); return e ? String(e.value || '') : null; }
  function syncOwnerDom() {
    if (!O.form || O.step !== 'home') return;
    var f = O.form;
    if (O.tab === 'basic') {
      var n = val('v381OBName'); if (n !== null) f.name = n;
      var d = val('v381OBDesc'); if (d !== null) f.description = d;
      var rg = val('v381OBRegion'); if (rg !== null) f.region = rg;
      var lm = val('v381OBLandmark'); if (lm !== null) f.landmark = lm;
      var ad = val('v381OBAddress'); if (ad !== null) f.address = ad;
      var la = val('v381OBLocalAddress'); if (la !== null) f.localAddress = la;
      var latv = val('v381OBLat'); if (latv !== null) f.lat = latv === '' ? null : Number(latv);
      var lngv = val('v381OBLng'); if (lngv !== null) f.lng = lngv === '' ? null : Number(lngv);
      var mu = val('v381OBMapUrl'); if (mu !== null) f.mapUrl = mu;
      var ar = val('v381OBAvgReply'); if (ar !== null) f.avgReplyMinutes = Number(ar) || 0;
      var cat = val('v381OBCategory'); if (cat !== null) f.category = cat;
      var cl = val('v381OBCategoryLabel'); if (cl !== null) f.categoryLabel = cleanCategoryLabel(cl);
      var cp = val('v381OBCancelPolicy'); if (cp !== null) f.cancelPolicy = cp;
      var ns = val('v381OBNoshow'); if (ns !== null) f.noShowNotice = ns;
      var cu = val('v381OBPromoBenefit'); if (cu !== null) { f.promoBenefitText = cu; f.couponText = cu; }
      var hrs = val('v381OBHours'); if (hrs !== null) f.hours = hrs;
      /* v394: 취소 규정 · PREMIUM 할인권 ON/OFF·할인율 · 현지 시간대(tz) */
      var chEl = el('v381OBCancelHours'); if (chEl && Number(f.cancelCutoffHours) > 0) { var chv = Math.floor(Number(chEl.value) || 0); if (chv >= 1 && chv <= 720) f.cancelCutoffHours = chv; }
      var hfxEl = el('v397HeroEffect'); if (hfxEl) { f.heroEffectV2 = normHeroFxV2(hfxEl.value); f.heroEffect = normHeroFx(extBaseFx(f.heroEffectV2)); }
      var hspEl = el('v397HeroSpeed'); if (hspEl) f.heroSpeed = normHeroSpeed(hspEl.value);
      var hmEl = el('v397HeroMood'); if (hmEl) f.heroMood = normHeroMood(hmEl.value);
      var peEl = el('v381OBPromoEnabled'); if (peEl) f.promoBenefitEnabled = !!peEl.checked;
      var psEl = el('v381OBPromoPct');
      if (psEl) {
        var psv = String(psEl.value || '0');
        if (psv === 'custom') { var pcEl = el('v381OBPromoPctCustom'); var pcv = pcEl ? Number(pcEl.value) : 0; f.promoDiscountPct = isFinite(pcv) ? Math.max(0, Math.min(90, Math.round(pcv))) : 0; }
        else { var pcn = Number(psv); f.promoDiscountPct = isFinite(pcn) ? Math.max(0, Math.min(90, Math.round(pcn))) : 0; }
      }
      f.tz = f.tz || tzForCity((f.region || '') + ' ' + (f.country || '')) || '';
      /* v396 79번: 상세 안내 4단 직접 기입 — 빈 칸은 빈 값 그대로 둔다(고정 기본 문구 없음) */
      var incV = val('v396Included'); if (incV !== null) f.included = v396Lines(incV, 20);
      var excV = val('v396Excluded'); if (excV !== null) f.excluded = v396Lines(excV, 20);
      if (!f.precheck) f.precheck = {};
      var pcr = val('v396PreRequirements'); if (pcr !== null) f.precheck.requirements = v396Str(pcr, 300);
      var pce = val('v396PreExtra'); if (pce !== null) f.precheck.extra = v396Str(pce, 300);
      var pcu = val('v396PreRules'); if (pcu !== null) f.precheck.rules = v396Str(pcu, 300);
      var pcp = val('v396PrePrepare'); if (pcp !== null) f.precheck.prepare = v396Str(pcp, 300);
      var pca = val('v396PreAccess'); if (pca !== null) f.precheck.access = v396Str(pca, 300);
      if (!f.terms) f.terms = {};
      var tmc = val('v396TermConfirm'); if (tmc !== null) f.terms.confirm = v396Str(tmc, 400);
      var tmr = val('v396TermRefund'); if (tmr !== null) f.terms.refund = v396Str(tmr, 400);
      if (!f.howto) f.howto = {};
      var htv = val('v396HowValidity'); if (htv !== null) f.howto.validity = v396Str(htv, 200);
      var hth = val('v396HowHours'); if (hth !== null) f.howto.hoursExtra = v396Str(hth, 200);
      var htvc = val('v396HowVoucher'); if (htvc !== null) f.howto.voucher = v396Str(htvc, 300);
      var htm = val('v396HowMeeting'); if (htm !== null) f.howto.meeting = v396Str(htm, 300);
      /* v386: introBlocks 는 전체 화면 편집기(#v386EditorModal)가 O.form.introBlocks 로 직접 넣는다 */
    } else if (O.tab === 'sections') {
      var sec = (f.sections || [])[O.secIdx];
      if (sec) {
        var sn = val('v381OSecName'); if (sn !== null) sec.name = sn;
        var se = el('v381OSecEnabled'); if (se) sec.enabled = !!se.checked;
        var cards = qsa('.v381ItemCard', el('v381OwnerModal'));
        for (var i = 0; i < cards.length; i++) {
          var j = Number(cards[i].getAttribute('data-j')); var it = (sec.items || [])[j]; if (!it) continue;
          var nm = qs('.v381ItemName', cards[i]); if (nm) it.name = String(nm.value || '');
          var du = qs('.v381ItemDur', cards[i]); if (du) it.durationMin = Math.max(0, Math.floor(Number(du.value) || 0));
          var pr = qs('.v381ItemPrice', cards[i]); if (pr) it.price = Number(pr.value) || 0;
          var cur = qs('.v381ItemCur', cards[i]); if (cur) it.currency = String(cur.value || 'THB');
          var qt = qs('.v381ItemQuote', cards[i]); if (qt) it.quoteOnly = !!qt.checked;
          var ds = qs('.v381ItemDesc', cards[i]); if (ds) it.description = String(ds.value || '');
          /* v397 85번: 할인 3필드 — discountEnabled · discountPct(0~99) · salePrice */
          var don = qs('.v397ItemDiscOn', cards[i]); if (don) it.discountEnabled = !!don.checked;
          var dpct = qs('.v397ItemDiscPct', cards[i]); if (dpct) { var dpv = Math.round(Number(dpct.value) || 0); it.discountPct = Math.max(0, Math.min(99, dpv)); }
          var dsal = qs('.v397ItemSalePrice', cards[i]); if (dsal) { it.salePrice = Math.max(0, Math.round(Number(dsal.value) || 0)); }
          if (it.discountEnabled === true) {
            var pr0 = Number(it.price) || 0;
            if (pr0 > 0 && !(it.salePrice > 0 && it.salePrice < pr0)) {
              if (it.discountPct > 0) it.salePrice = Math.round(pr0 * (100 - it.discountPct) / 100);
            }
          }
        }
      }
    } else if (O.tab === 'schedule') {
      readOwnerSlots();
    }
  }
  function ownerBody() {
    var f = O.form || {}; var b = B385();
    var blocks = b ? b.normalizeBlocks(f.introBlocks) : (f.introBlocks || []);
    var desc = b ? b.blockTextJoin(blocks, 2000) : String(f.description || '');
    var promo = String(f.promoBenefitText || f.couponText || '');
    var ciB = customInfoOf(f, null);
    return {
      shopId: f.shopId, name: f.name, region: f.region, city: f.region, address: f.address, localAddress: f.localAddress, landmark: f.landmark,
      lat: (f.lat === null || f.lat === '' || !isFinite(Number(f.lat))) ? null : Number(f.lat),
      lng: (f.lng === null || f.lng === '' || !isFinite(Number(f.lng))) ? null : Number(f.lng),
      mapUrl: f.mapUrl || '', hours: String(f.hours || ''), description: desc || String(f.description || ''),
      introBlocks: blocks, promoBenefitText: promo, avgReplyMinutes: Number(f.avgReplyMinutes) || 0,
      cancelPolicy: f.cancelPolicy || '', noShowNotice: f.noShowNotice || '', couponText: promo,
      /* v394 워커 v79: 취소 규정 · PREMIUM 할인권 ON/OFF·할인율 · 현지 시간대(tz) */
      cancelCutoffHours: (Number(f.cancelCutoffHours) === -1) ? -1 : Math.max(0, Math.min(720, Math.floor(Number(f.cancelCutoffHours) || 0))),
      cancelNoRefund: (Number(f.cancelCutoffHours) === -1),
      promoBenefitEnabled: (f.promoBenefitEnabled !== false),
      promoDiscountPct: Math.max(0, Math.min(90, Math.round(Number(f.promoDiscountPct) || 0))),
      tz: String(f.tz || tzForCity((f.region || '') + ' ' + (f.country || '')) || ''),
      category: f.category || 'massage', categoryLabel: cleanCategoryLabel(f.categoryLabel), photos: (f.photos || []).slice(0, 5), sections: f.sections || [],
      /* v388 60·64번: 대표 사진 · 짧은 영상 · 홍보 영상 링크 (서버가 모르는 필드는 무시될 뿐이라 로컬 캐시와 함께 남긴다) */
      cover: String(f.cover || (f.photos && f.photos[0]) || ''),
      promoVideo: String(f.promoVideo || ''),
      promoVideoLink: String(f.promoVideoLink || ''),
      promoVideoKind: String(f.promoVideoKind || ''),
      /* v393 74번-8: 영업 상태 2종 · 날짜별 휴무일(PATCH /owner/shop 에서도 저장) */
      bizStatus: (String(f.bizStatus || '') === 'closed') ? 'closed' : 'open',
      closedDates: closedDatesOf(f).slice(),
      /* v397(워커 v82 대조): 79번 4단 상세 안내 — 쓰기는 서버 정확 키만 전송(알 수 없는 옛 키는 워커가 무시하므로 제거)
         includedList[] · excludedList[] · preCheck{requirements,additionalInfo,restrictions,itemsToBring,accessibility}
         termsInfo{confirmGuide,cancelRefundGuide} · howToUse{validity,hours,voucherType,meetingInfo} */
      includedList: v397List(ciB.included, 20, 120), excludedList: v397List(ciB.excluded, 20, 120),
      preCheck: { requirements: v396Str(ciB.precheck.requirements, 500), additionalInfo: v396Str(ciB.precheck.extra, 500), restrictions: v396Str(ciB.precheck.rules, 500), itemsToBring: v396Str(ciB.precheck.prepare, 500), accessibility: v396Str(ciB.precheck.access, 500) },
      termsInfo: { confirmGuide: v396Str(ciB.terms.confirm, 500), cancelRefundGuide: v396Str(ciB.terms.refund, 500) },
      howToUse: { validity: v396Str(ciB.howto.validity, 500), hours: v396Str(ciB.howto.hoursExtra, 500), voucherType: v396Str(ciB.howto.voucher, 500), meetingInfo: v396Str(ciB.howto.meeting, 500) },
      /* v397 82번: hero 전환 효과 · 속도 (v408: 확장 효과는 서버 호환 heroEffect=호환값 + heroEffectV2 · heroMood) */
      heroEffect: normHeroFx(extBaseFx(f.heroEffectV2 || f.heroEffect)), heroSpeed: normHeroSpeed(f.heroSpeed),
      heroEffectV2: normHeroFxV2(f.heroEffectV2 || f.heroEffect), heroMood: normHeroMood(f.heroMood),
      /* v398 94번: 하루 종일 · 시간/인원 제한 없음 */
      allDayUnlimited: (f.allDayUnlimited === true)
    };
  }
  function applySavedShop(shop) {
    /* v401 56번: PATCH 응답 shop 에 role/perms 가 빠져 와도 직원 신원이 풀리지 않게 유지 */
    try { if (shop && !shop.role && O.shop && O.shop.role) { shop.role = O.shop.role; if (!shop.perms && O.shop.perms) shop.perms = O.shop.perms; } } catch (eRoleKeep) { }
    /* v393: 다중 지점 목록 유지 — 현재 가게만 교체 */
    var sid0 = String(shop && shop.shopId || '');
    var list0 = O.shops || []; var found0 = false;
    for (var si0 = 0; si0 < list0.length; si0++) if (list0[si0] && String(list0[si0].shopId) === sid0) { list0[si0] = shop; found0 = true; }
    if (!found0 && sid0) list0.push(shop);
    O.shops = sortShopsP0(list0); O.shop = shop; O.form = freshForm(shop);
    var okSec = false; for (var i = 0; i < O.form.sections.length; i++) if (O.form.sections[i].id === O.schedSectionId) okSec = true;
    if (!okSec) { O.schedSectionId = (O.form.sections[0] && O.form.sections[0].id) || ''; O.calDays = null; O.date = ''; O.slots = []; }
    if (O.secIdx >= O.form.sections.length) O.secIdx = Math.max(0, O.form.sections.length - 1);
  }
  function ownerSaveAll(msg, cb) {
    if (O.busy) return;
    O.busy = true;
    /* v385 37·38·35: 워커 v78 이전에도 새 필드가 남도록 로컬 캐시에 먼저 보관 */
    try {
      var bl = B385();
      if (bl && O.form && O.form.shopId) {
        /* v392 73번: 로컬 캐시에 소개글 사진 base64(최대 12장·장당 260KB)를 직렬화하지 않는다 — 서버가 원본을 보관 */
        var locBlocks = [];
        try { var nb = bl.normalizeBlocks(O.form.introBlocks); for (var nbi = 0; nbi < nb.length; nbi++) { if (nb[nbi].type !== 'photo') locBlocks.push(nb[nbi]); } } catch (eNB) { locBlocks = []; }
        var locObj = { hours: String(O.form.hours || ''), introBlocks: locBlocks, promoBenefitText: String(O.form.promoBenefitText || ''), promoBenefitEnabled: (O.form.promoBenefitEnabled !== false), promoDiscountPct: Math.max(0, Math.min(90, Math.round(Number(O.form.promoDiscountPct) || 0))), cancelCutoffHours: Number(O.form.cancelCutoffHours) === -1 ? -1 : Math.max(0, Math.min(720, Math.floor(Number(O.form.cancelCutoffHours) || 0))), cancelNoRefund: (Number(O.form.cancelCutoffHours) === -1), tz: String(O.form.tz || tzForCity((O.form.region || '') + ' ' + (O.form.country || '')) || ''), breakStart: String(O.form.breakStart || ''), breakEnd: String(O.form.breakEnd || ''), cover: (String(O.form.cover || '').length > 6000 ? '' : String(O.form.cover || '')), promoVideo: String(O.form.promoVideo || ''), promoVideoLink: String(O.form.promoVideoLink || ''), promoVideoKind: String(O.form.promoVideoKind || ''), bizStatus: (String(O.form.bizStatus || '') === 'closed' ? 'closed' : 'open'), closedDates: closedDatesOf(O.form).slice(), categoryLabel: cleanCategoryLabel(O.form.categoryLabel), includedList: v397List(O.form.included, 20, 120), excludedList: v397List(O.form.excluded, 20, 120), preCheck: { requirements: v396Str((O.form.precheck || {}).requirements, 500), additionalInfo: v396Str((O.form.precheck || {}).extra, 500), restrictions: v396Str((O.form.precheck || {}).rules, 500), itemsToBring: v396Str((O.form.precheck || {}).prepare, 500), accessibility: v396Str((O.form.precheck || {}).access, 500) }, termsInfo: { confirmGuide: v396Str((O.form.terms || {}).confirm, 500), cancelRefundGuide: v396Str((O.form.terms || {}).refund, 500) }, howToUse: { validity: v396Str((O.form.howto || {}).validity, 500), hours: v396Str((O.form.howto || {}).hoursExtra, 500), voucherType: v396Str((O.form.howto || {}).voucher, 500), meetingInfo: v396Str((O.form.howto || {}).meeting, 500) }, heroEffect: normHeroFx(O.form.heroEffect), heroSpeed: normHeroSpeed(O.form.heroSpeed), allDayUnlimited: (O.form.allDayUnlimited === true), at: Date.now() };
        /* v388: 큰 영상 dataURL 은 localStorage 용량을 먹을 수 있어 1.5MB 를 넘으면 로컬 캐시에는 비우고 서버 응답을 기다린다 */
        try { if (locObj.promoVideo && locObj.promoVideo.length > 2000000) locObj.promoVideo = ''; } catch (eQ) { }
        bl.writeLocalShop(O.form.shopId, locObj);
      }
    } catch (eL0) { }
    /* v396 P0: shopId 가 빈 새 지점은 처음 저장할 때만 createNew:true 로 생성 → 반환 shopId 를 즉시 고정(덮어쓰기 방지) */
    var v396IsNew = !String(O.form && O.form.shopId || '').trim();
    var v396DraftId = String(O.form && O.form._draftId || '');
    var v396Body = ownerBody();
    if (v396IsNew) { delete v396Body.shopId; v396Body.createNew = true; }
    ownerShopPut(v396Body).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        var shopR = (r.shop && typeof r.shop === 'object') ? r.shop : {};
        if (v396IsNew) {
          var newSid = String(shopR.shopId || r.shopId || r.id || '');
          if (newSid) shopR.shopId = newSid;
          if (!shopR.name && O.form) shopR.name = O.form.name || '';
          if (!shopR.status) shopR.status = r.status || 'pending';
          if (O.form) { O.form.shopId = newSid; O.form._draftId = ''; }
          /* 새 지점 초안을 실제 가게로 교체 */
          var nsL = []; var placed6 = false;
          for (var li6 = 0; li6 < (O.shops || []).length; li6++) {
            var s6 = O.shops[li6] || {};
            if (v396DraftId && String(s6._draftId || '') === v396DraftId) { nsL.push(shopR); placed6 = true; }
            else nsL.push(s6);
          }
          if (!placed6 && newSid) nsL.push(shopR);
          try { if (window.jb438ReplaceShopId && v396DraftId && newSid) window.jb438ReplaceShopId(v396DraftId, newSid); } catch (eRP438) { }
          O.shops = sortShopsP0(nsL); setMyShopIds(O.shops);
        }
        if (O.form) {
          if (!Array.isArray(shopR.introBlocks) || !shopR.introBlocks.length) shopR.introBlocks = (O.form.introBlocks || []).slice();
          if (!shopR.hours) shopR.hours = O.form.hours || '';
          if (!shopR.promoBenefitText) shopR.promoBenefitText = O.form.promoBenefitText || '';
          if (!shopR.couponText && shopR.promoBenefitText) shopR.couponText = shopR.promoBenefitText;
          /* v388: 서버가 새 필드를 비워 돌려줘도 방금 고른 대표 사진·영상이 풀리지 않게 유지 */
          if (!shopR.cover) shopR.cover = O.form.cover || '';
          if (!shopR.promoVideo) shopR.promoVideo = O.form.promoVideo || '';
          if (!shopR.promoVideoLink) shopR.promoVideoLink = O.form.promoVideoLink || '';
          if (!shopR.promoVideoKind) shopR.promoVideoKind = O.form.promoVideoKind || '';
          if (shopR.bizStatus == null) shopR.bizStatus = (String(O.form.bizStatus || '') === 'closed') ? 'closed' : 'open';
          if (!Array.isArray(shopR.closedDates)) shopR.closedDates = closedDatesOf(O.form).slice();
          if (shopR.categoryLabel == null) shopR.categoryLabel = cleanCategoryLabel(O.form.categoryLabel);
          if (!shopR.category && O.form.category) shopR.category = O.form.category;
          /* v436: 세부 카테고리 라벨 유지 (서버가 새 필드를 비워 돌려줘도 풀리지 않게) */
          if (shopR.subCategory == null) shopR.subCategory = String(O.form.subCategory || '');
          if (shopR.subCategoryKey == null) shopR.subCategoryKey = String(O.form.subCategoryKey || '');
          /* v394: 서버가 새 필드를 비워 돌려줘도 방금 고른 취소 규정·할인권 설정·시간대가 풀리지 않게 유지 */
          if (shopR.cancelCutoffHours == null && shopR.cancelNoRefund == null) shopR.cancelCutoffHours = (Number(O.form.cancelCutoffHours) === -1) ? -1 : Math.max(0, Math.floor(Number(O.form.cancelCutoffHours) || 0));
          if (shopR.cancelNoRefund == null) shopR.cancelNoRefund = (Number(shopR.cancelCutoffHours) === -1);
          if (shopR.promoBenefitEnabled == null) shopR.promoBenefitEnabled = (O.form.promoBenefitEnabled !== false);
          if (shopR.promoDiscountPct == null) shopR.promoDiscountPct = Math.max(0, Math.min(90, Math.round(Number(O.form.promoDiscountPct) || 0)));
          if (!shopR.tz) shopR.tz = O.form.tz || '';
          if (shopR.breakStart == null) shopR.breakStart = O.form.breakStart || '';
          if (shopR.breakEnd == null) shopR.breakEnd = O.form.breakEnd || '';
          /* v397(워커 v82): 상세 안내 4단 직접 기입 필드 유지 — 서버 정확 키 기준 */
          var ciKeep = customInfoOf(O.form, null);
          if (shopR.includedList == null) shopR.includedList = ciKeep.included.slice();
          if (shopR.excludedList == null) shopR.excludedList = ciKeep.excluded.slice();
          if (shopR.preCheck == null) shopR.preCheck = { requirements: ciKeep.precheck.requirements, additionalInfo: ciKeep.precheck.extra, restrictions: ciKeep.precheck.rules, itemsToBring: ciKeep.precheck.prepare, accessibility: ciKeep.precheck.access };
          if (shopR.termsInfo == null) shopR.termsInfo = { confirmGuide: ciKeep.terms.confirm, cancelRefundGuide: ciKeep.terms.refund };
          if (shopR.howToUse == null) shopR.howToUse = { validity: ciKeep.howto.validity, hours: ciKeep.howto.hoursExtra, voucherType: ciKeep.howto.voucher, meetingInfo: ciKeep.howto.meeting };
          if (shopR.heroEffect == null || HERO_FX.indexOf(String(shopR.heroEffect)) < 0) shopR.heroEffect = normHeroFx(O.form.heroEffect);
          if (shopR.heroSpeed == null || HERO_SPD.indexOf(String(shopR.heroSpeed)) < 0) shopR.heroSpeed = normHeroSpeed(O.form.heroSpeed);
          if (shopR.heroEffectV2 == null || HERO_FX_V2.indexOf(String(shopR.heroEffectV2)) < 0) shopR.heroEffectV2 = normHeroFxV2(O.form.heroEffectV2 || O.form.heroEffect);
          if (shopR.heroMood == null) shopR.heroMood = normHeroMood(O.form.heroMood);
          /* v398 94번: 서버가 새 필드를 비워 돌려줘도 하루 종일 설정 유지 */
          if (shopR.allDayUnlimited == null) shopR.allDayUnlimited = (O.form.allDayUnlimited === true);
          if (shopR.shopId == null) shopR.shopId = O.form.shopId || '';
          if (shopR.status == null) shopR.status = O.form.status || 'active';
        }
        var isPendSave = String(shopR.status || '') === 'pending';
        /* v438: 1. 기본 정보에서 저장하면 2. 섹션·품목 탭으로 자동 전환 + 맨 위로 스크롤 */
        var fromBasic438 = (String(O.tab || '') === 'basic');
        applySavedShop(shopR);
        var noteOk = '저장되었습니다.' + (isPendSave ? ' · 운영팀 승인 후 공개돼요' : '') + (O.locWarn ? ' · ' + O.locWarn : '');
        O.noteKind = 'ok';
        ownerSetNote(noteOk, 'ok'); toast(isPendSave ? '저장되었습니다 · 운영팀 승인 후 공개돼요' : '저장되었습니다'); b385Haptic(25);
        try { if (typeof window.jb397FlashSaveBtn === 'function') window.jb397FlashSaveBtn(); } catch (eFB) { }
        try { if (window.jb389OwnerWin && typeof window.jb389OwnerWin.setShop === 'function' && O.shop && O.shop.shopId) window.jb389OwnerWin.setShop(O.shop); } catch (eSw) { }
        if (fromBasic438) {
          O.tab = 'sections'; O.secIdx = 0;
          try { window.__v438SavedToSections = { at: Date.now(), shopId: String((O.form && O.form.shopId) || '') }; } catch (eW438) { }
        }
        renderOwner();
        if (fromBasic438) {
          try {
            var omS438 = el('v381OwnerModal'); if (omS438 && omS438.scrollTo) omS438.scrollTo(0, 0);
            var shS438 = qs('#v381OwnerModal .v381Sheet', omS438); if (shS438) shS438.scrollTop = 0;
          } catch (eS438) { }
        }
        try { if (R.shops !== null) uLoadShops(R); } catch (eUL) { }
        if (typeof cb === 'function') cb();
      } else {
        var emTxt = apiErrText(r, '저장하지 못했어요');
        if (r && r.error === 'shop_limit_reached') emTxt = '가게는 최대 ' + (Number(r.limit) > 0 ? Number(r.limit) : 5) + '곳까지 만들 수 있어요';
        else if (r && r.error === 'approval_required') emTxt = '2호점 이상은 운영팀 승인 후 공개돼요';
        ownerSetNote(emTxt, 'err'); try { toast('저장하지 못했어요 · ' + emTxt); } catch (eTErr) { }
        if (r && r.error === 'too_large') {
          O.tab = 'basic';
          if (O.step === 'home') { renderOwner(); ownerSetNote(emTxt, 'err'); }
        } else if (r && (r.error === 'bad_fields' || r.error === 'shop_limit_reached' || r.error === 'approval_required')) {
          var fld = String(r.field || r.detail || '');
          if (fld.indexOf('items') === 0) O.tab = 'sections'; else if (fld.indexOf('sections') === 0) O.tab = 'sections';
          else if (fld === 'photos') O.tab = 'basic';
          if (O.step === 'home') { renderOwner(); ownerSetNote(emTxt, 'err'); } else ownerSetNote(emTxt, 'err');
        }
      }
    }, function () { O.busy = false; ownerSetNote('저장하지 못했어요 · 인터넷 연결을 확인해 주세요', 'err'); try { toast('저장하지 못했어요 · 인터넷 연결을 확인해 주세요'); } catch (eTNet) { } });
  }
  /* v394: 취소 규정 3단 선택(제한 없음 / N시간 전까지 / 취소 불가) — 폼 상태만 바꾸고 저장 시 PUT /owner/shop */
  function ownerCancelRuleSet(mode) {
    if (tabLocked('basic')) return;
    if (!O.form) return;
    try { syncOwnerDom(); } catch (e0) { }
    mode = String(mode || 'none');
    if (mode === 'never') O.form.cancelCutoffHours = -1;
    else if (mode === 'before') {
      var curH = Number(O.form._v394CancelHours || 0);
      if (!(curH >= 1 && curH <= 720)) curH = 2;
      O.form.cancelCutoffHours = curH;
    } else O.form.cancelCutoffHours = 0;
    O.form.cancelNoRefund = (O.form.cancelCutoffHours === -1);
    renderOwner();
  }
  function ownerCancelHoursSet(h) {
    if (tabLocked('basic')) return;
    if (!O.form) return;
    h = Math.max(1, Math.min(720, Math.floor(Number(h) || 2)));
    O.form.cancelCutoffHours = h; O.form.cancelNoRefund = false; O.form._v394CancelHours = h;
    renderOwner();
  }
  function syncLocHidden() {
    try {
      var a = el('v381OBLat'); if (a) a.value = (O.form && O.form.lat != null) ? String(O.form.lat) : '';
      var b = el('v381OBLng'); if (b) b.value = (O.form && O.form.lng != null) ? String(O.form.lng) : '';
      var n = el('v385LocNote');
      if (n && O.form) {
        if (O.form.lat != null && O.form.lng != null) n.textContent = '저장된 위치 좌표 · ' + Number(O.form.lat).toFixed(6) + ', ' + Number(O.form.lng).toFixed(6);
        else n.textContent = '아직 위치 좌표가 없어요 — 구글 지도 공유 링크를 붙여넣어 주세요';
      }
    } catch (e) { }
  }
  function ownerBasicSave() {
    if (tabLocked('basic')) { try { toast(isServerStaff() ? '권한이 꺼져 있어요' : '🔒 직원 모드는 시간표만 수정할 수 있어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL0) { } return; }
    syncOwnerDom();
    var f = O.form;
    if (!String(f.name || '').trim()) { ownerSetNote('가게 이름을 입력해 주세요', 'err'); try { toast('가게 이름을 입력해 주세요'); } catch (eTNm) { } return; }
    var bb = B385();
    O.locWarn = '';
    var linkText = String(f.mapUrl || '');
    var addrText = String(f.address || '').trim();
    /* 39번: 링크·좌표 문자열에서 먼저 자동 추출 → 실패하면 (온라인일 때) 주소로 찾아보고, 저장된 좌표는 유지 */
    var c = bb ? bb.parseCoordsFromText(linkText) : null;
    if (c) {
      f.lat = c.lat; f.lng = c.lng; syncLocHidden();
      var ln0 = el('v385LocNote'); if (ln0) ln0.textContent = '위치 좌표를 찾았어요 · ' + c.lat.toFixed(6) + ', ' + c.lng.toFixed(6);
      ownerSaveAll('저장되었습니다.');
      return;
    }
    /* v393 74번-3: maps.app.goo.gl 단축 링크도 저장 시 확장 시도(브라우저 fetch 가능 범위) · 실패하면 주소/가게명 폴백 */
    if (bb && (linkText || addrText)) {
      var had = (f.lat != null && f.lng != null);
      ownerSetNote(linkText ? '지도 링크에서 위치를 찾아보는 중…' : '주소에서 위치를 찾아보는 중…', 'ok');
      bb.extractLocation(linkText, addrText, function (got) {
        if (got) {
          O.form.lat = got.lat; O.form.lng = got.lng; syncLocHidden(); O.locWarn = '';
        } else {
          O.locWarn = had ? '주소에서 좌표를 찾지 못해 저장된 좌표를 유지했어요' : '주소에서 좌표를 찾지 못했어요 — 주소·가게 이름으로 지도를 찾아요';
        }
        ownerSaveAll('저장되었습니다.');
      });
      return;
    }
    ownerSaveAll('저장되었습니다.');
  }
  /* ---- 오너: 사진 축소 업로드 (최대 5장 · dataURL) ---- */
  /* v398 99번: 사진 처리 실패 원인 구분(형식·용량·단계) */
  function photoErr398(file, err) {
    var type = (file && file.type) || '알 수 없는 형식';
    var name = String((file && file.name) || '');
    var kb = Math.round((Number(file && file.size) || 0) / 1024);
    var stage = (err && err.stage) || 'decode';
    var why = '';
    if (/heic|heif/i.test(type + ' ' + name)) why = 'HEIC/HEIF 형식은 읽지 못해요 · JPG나 PNG로 바꿔 주세요';
    else if (kb > 12288) why = '파일이 너무 커요(' + Math.round(kb / 1024) + 'MB) · 12MB 이하 사진을 골라 주세요';
    else if (stage === 'decode') why = '사진 형식을 읽지 못했어요(' + type + ')';
    else if (stage === 'read') why = '파일을 읽지 못했어요(' + type + ')';
    else if (stage === 'canvas') why = '사진을 줄이지 못했어요(캔버스 변환 실패)';
    else why = '사진을 처리하지 못했어요(' + stage + ')';
    return why + ' · ' + type + ' · ' + kb + 'KB';
  }
  /* v398 99번: createImageBitmap 우선 → 안드로이드 WebView 대용량 안전 리사이즈 · 미지원/실패 시 Image 폴백 */
  function withBitmap398(file, onDraw, onFail) {
    try {
      if (typeof window.createImageBitmap === 'function') {
        var pr = window.createImageBitmap(file);
        if (pr && typeof pr.then === 'function') {
          pr.then(function (bmp) {
            try { onDraw(bmp); } catch (eD) { onFail({ stage: 'decode' }); }
            try { if (bmp && bmp.close) bmp.close(); } catch (eC) { }
          }, function () { onFail(null); });
          return true;
        }
      }
    } catch (e0) { }
    return false;
  }
  function makeScaledPhoto(file, cb) {
    var done = false;
    function finish(u, err) { if (done) return; done = true; cb(u, err); }
    function viaImg() {
      try {
        var fr = new FileReader();
        fr.onload = function () {
          try {
            var img = new Image();
            img.onload = function () { draw(img); };
            img.onerror = function () { finish('', { stage: 'decode' }); };
            img.src = fr.result;
          } catch (eI) { finish('', { stage: 'decode' }); }
        };
        fr.onerror = function () { finish('', { stage: 'read' }); };
        fr.readAsDataURL(file);
      } catch (e1) { finish('', { stage: 'read' }); }
    }
    function draw(src) {
      try {
        var w0 = Number(src && (src.width || src.naturalWidth)) || 0, h0 = Number(src && (src.height || src.naturalHeight)) || 0;
        if (!(w0 > 0 && h0 > 0)) { finish('', { stage: 'canvas' }); return; }
        var tries = [[900, 0.72], [760, 0.62], [640, 0.55], [520, 0.5], [420, 0.45]];
        var last = '';
        for (var i = 0; i < tries.length; i++) {
          var md = tries[i][0], q = tries[i][1];
          var sc = Math.min(1, md / Math.max(w0, h0));
          var w = Math.max(1, Math.round(w0 * sc)), hh = Math.max(1, Math.round(h0 * sc));
          try {
            var cv = document.createElement('canvas'); cv.width = w; cv.height = hh;
            var cx = cv.getContext('2d'); cx.drawImage(src, 0, 0, w, hh);
            last = cv.toDataURL('image/jpeg', q);
            if (last.length <= 230000) { finish(last, null); return; }
          } catch (e0) { }
        }
        if (last) finish(last, null); else finish('', { stage: 'canvas' });
      } catch (e2) { finish('', { stage: 'canvas' }); }
    }
    if (withBitmap398(file, draw, function () { viaImg(); })) return;
    viaImg();
  }
  function isGifFile(file) {
    try { return !!file && (file.type === 'image/gif' || /\.gif$/i.test(String(file.name || ''))); } catch (e) { return false; }
  }
  function ensurePhotoCover() {
    try {
      if (!O.form) return;
      var ph = O.form.photos || [];
      if (!ph.length) { O.form.cover = ''; return; }
      var k = -1; for (var i = 0; i < ph.length; i++) if (ph[i] === O.form.cover) { k = i; break; }
      if (k < 0) O.form.cover = ph[0];
    } catch (e) { }
  }
  /* v396 78번: 가게 사진 R2 고화질 분리 업로드 — 긴 변 1600px · WebP/JPEG q 0.85~0.88 · 일반 2.5MB / GIF 3MB */
  var R2_MAX_BYTES = 2500000, GIF_MAX_CHARS = 4300000, GIF_MAX_BYTES = Math.floor(3 * 1024 * 1024);
  function gifSizeLabel(n) { var mb = (Number(n) || 0) / (1024 * 1024); return (Math.round(mb * 10) / 10) + 'MB'; }
  function webpSupported() {
    try { var cv = document.createElement('canvas'); cv.width = 2; cv.height = 2; return cv.toDataURL('image/webp', 0.8).indexOf('data:image/webp') === 0; } catch (e) { return false; }
  }
  /* 긴 변 1600px 로 리사이즈 → WebP(없으면 JPEG) q .86 — 2.5MB 이하 · v398 99번 createImageBitmap 폴백 + 실패 단계 반환 */
  function encodeR2Photo(file, cb) {
    var done = false;
    function finish(enc, err) { if (done) return; done = true; cb(enc, err); }
    function draw(src) {
      try {
        var w0 = Number(src && (src.width || src.naturalWidth)) || 0, h0 = Number(src && (src.height || src.naturalHeight)) || 0;
        if (!(w0 > 0 && h0 > 0)) { finish(null, { stage: 'canvas' }); return; }
        var useW = webpSupported(); var mime = useW ? 'image/webp' : 'image/jpeg';
        var tries = useW ? [[1600, 0.88], [1600, 0.85], [1440, 0.85], [1280, 0.82], [1080, 0.8]] : [[1600, 0.88], [1600, 0.85], [1440, 0.84], [1280, 0.82], [1080, 0.8]];
        var last = '';
        for (var i = 0; i < tries.length; i++) {
          var md = tries[i][0], q = tries[i][1];
          var sc = Math.min(1, md / Math.max(w0, h0));
          var w = Math.max(1, Math.round(w0 * sc)), hh = Math.max(1, Math.round(h0 * sc));
          try {
            var cv = document.createElement('canvas'); cv.width = w; cv.height = hh;
            var cx = cv.getContext('2d');
            try { cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; } catch (eQ) { }
            cx.drawImage(src, 0, 0, w, hh);
            last = cv.toDataURL(mime, q);
            if (last.length * 0.75 <= R2_MAX_BYTES) { finish({ dataUrl: last, mime: mime, w: w, h: hh }, null); return; }
          } catch (e0) { }
        }
        if (last) finish({ dataUrl: last, mime: last.indexOf('data:image/webp') === 0 ? 'image/webp' : 'image/jpeg', w: 0, h: 0 }, null);
        else finish(null, { stage: 'canvas' });
      } catch (e1) { finish(null, { stage: 'canvas' }); }
    }
    function viaImg() {
      try {
        var fr = new FileReader();
        fr.onload = function () {
          try {
            var img = new Image();
            img.onload = function () { draw(img); };
            img.onerror = function () { finish(null, { stage: 'decode' }); };
            img.src = fr.result;
          } catch (eI) { finish(null, { stage: 'decode' }); }
        };
        fr.onerror = function () { finish(null, { stage: 'read' }); };
        fr.readAsDataURL(file);
      } catch (e2) { finish(null, { stage: 'read' }); }
    }
    if (withBitmap398(file, draw, function () { viaImg(); })) return;
    viaImg();
  }
  function uploadR2Media(dataUrl, meta, cb) {
    var sid = String((O.form && O.form.shopId) || '');
    if (!sid) { cb(null, 'no_shop'); return; }   /* v398 99번: 새 지점 작성 중(shopId 없음) 실패 원인 구분 */
    if (!isLive()) { cb(null, 'offline'); return; }
    ownerMediaUpload(sid, dataUrl, meta || {}).then(function (r) {
      if (r && r.ok && r.url) cb(String(r.url), ''); else cb(null, 'upload_failed');
    }, function () { cb(null, 'network'); });
  }
  function setPhotoProg(txt) {
    try {
      var g = el('v381PhotoGrid'); var p = el('v396PhotoProg');
      if (!p && g && g.parentNode) { p = document.createElement('div'); p.id = 'v396PhotoProg'; p.className = 'v396PhotoProg'; try { g.parentNode.insertBefore(p, g.nextSibling); } catch (e0) { } }
      if (!p) return;
      if (txt) { p.textContent = String(txt); p.hidden = false; } else { p.textContent = ''; p.hidden = true; }
    } catch (e) { }
  }
  /* v396 78번 버그 수정: multiple 5장 선택 시 1~2장만 업로드되던 문제 — Array.from 선복사 + 순차 POST /owner/media + 진행률(1/5)
     · R2 업로드 실패 시 기존 압축 base64 로 폴백(안내 토스트) · 기존 data: 사진 하위 호환 유지 */
  function handlePhotoFiles(files) {
    if (tabLocked('basic')) { try { toast(isServerStaff() ? '권한이 꺼져 있어요' : '🔒 직원 모드는 사진을 바꿀 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL9) { } return; }
    if (!files || !files.length || !O.form) return;
    if (!Array.isArray(O.form.photos)) O.form.photos = [];
    var all = Array.prototype.slice.call(files);
    var slots = Math.max(0, 5 - O.form.photos.length);
    var list = all.slice(0, slots);
    if (all.length > slots) toast(slots > 0 ? ('사진은 최대 5장까지예요 · 지금 ' + O.form.photos.length + '장이 있어 ' + slots + '장만 더 추가돼요') : '사진은 최대 5장까지예요 · 사진 칸이 가득 찼어요');
    if (!list.length) return;
    var idx = 0, total = list.length;
    function doneOne() { try { if (O.form.photos.length > 5) O.form.photos.length = 5; } catch (eD) { } paintOwnerPhotoGrid(); }
    function next() {
      if (idx >= list.length) { setPhotoProg(''); ensurePhotoCover(); paintOwnerPhotoGrid(); return; }
      var file = list[idx++]; var n = idx;
      setPhotoProg('사진 업로드 ' + n + '/' + total + '…');
      if (isGifFile(file)) {
        if (Number(file.size) > GIF_MAX_BYTES) { toast('GIF는 3MB 이하만 올릴 수 있어요 · 고른 파일은 ' + gifSizeLabel(file.size) + '예요'); next(); return; }
        try {
          var fr = new FileReader();
          fr.onload = function () {
            var u = String(fr.result || '');
            if (u.indexOf('data:image/gif') !== 0) { toast('GIF를 읽지 못했어요 — 다른 파일로 다시 시도해 주세요'); next(); return; }
            uploadR2Media(u, { mime: 'image/gif', kind: 'gif', name: file.name || '' }, function (url, whyR) {
              if (url) { if (O.form.photos.length < 5) O.form.photos.push(url); }
              else if (u.length <= GIF_MAX_CHARS) { if (O.form.photos.length < 5) O.form.photos.push(u); toast(whyR === 'no_shop' ? '가게를 먼저 저장하면 고화질로 올라가요 · 지금은 압축 사진으로 담았어요' : 'R2 업로드에 실패해 기존 방식으로 저장했어요'); }
              else toast('GIF는 3MB 이하만 올릴 수 있어요 · 이 GIF는 ' + gifSizeLabel(file.size) + '예요');
              doneOne(); next();
            });
          };
          fr.onerror = function () { toast('GIF를 읽지 못했어요 — 다른 파일로 다시 시도해 주세요'); next(); };
          fr.readAsDataURL(file);
        } catch (eG) { toast('GIF를 읽지 못했어요 — 다른 파일로 다시 시도해 주세요'); next(); }
        return;
      }
      encodeR2Photo(file, function (enc, encErr) {
        if (enc && enc.dataUrl) {
          uploadR2Media(enc.dataUrl, { mime: enc.mime, kind: 'photo', name: file.name || '' }, function (url, whyR) {
            if (url) {
              if (O.form.photos.length < 5) O.form.photos.push(url);
              doneOne(); next(); return;
            }
            /* R2 실패 → 기존 축소 base64 폴백 · v398 99번 실패 원인 구분 안내 */
            makeScaledPhoto(file, function (legacy, legErr) {
              if (legacy && legacy.indexOf('data:image/') === 0 && legacy.length <= 250000) {
                if (O.form.photos.length < 5) O.form.photos.push(legacy);
                if (whyR === 'no_shop') toast('가게를 먼저 저장하면 고화질로 올라가요 · 지금은 압축 사진으로 담았어요');
                else toast('R2 업로드에 실패해 기존 압축 사진으로 저장했어요');
              } else {
                if (whyR === 'no_shop') toast('사진을 올리지 못했어요 · 가게를 먼저 저장한 뒤 다시 시도해 주세요 (' + photoErr398(file, legErr || encErr) + ')');
                else toast('사진을 올리지 못했어요 · ' + photoErr398(file, legErr || encErr));
              }
              doneOne(); next();
            });
          });
        } else {
          makeScaledPhoto(file, function (url, legErr) {
            if (url && url.indexOf('data:image/') === 0 && url.length <= 250000) { if (O.form.photos.length < 5) O.form.photos.push(url); }
            else toast('사진을 줄이지 못했어요 · ' + photoErr398(file, legErr || encErr));
            doneOne(); next();
          });
        }
      });
    }
    next();
  }
  /* v397 85번: 품목 할인 미리보기 문구 */
  function discItemPreviewText(it) {
    it = it || {};
    var pr = Number(it.price) || 0, sale = Number(it.salePrice) || 0, pct = Number(it.discountPct) || 0;
    var on = (it.discountEnabled === true || it.discountEnabled === 'true');
    var cur = String(it.currency || 'THB');
    if (!on) return '할인을 켜면 유저 예약 화면에 원래 가격(취소선)과 할인가가 함께 보여요';
    if (sale > 0 && pr > sale) return '할인가 ' + comma(sale) + ' ' + cur + ' · 원래 ' + comma(pr) + ' ' + cur + ' (' + pct + '% 할인)';
    if (pct > 0 && pr > 0) return '할인율 ' + pct + '% → 할인가 ' + comma(Math.round(pr * (100 - pct) / 100)) + ' ' + cur + ' · [섹션 · 품목 저장]을 눌러 저장해요';
    return '할인율이나 할인가를 입력해 주세요';
  }
  /* ---- 오너: 섹션 · 품목 탭 ---- */
  function renderOwnerSectionsHtml() {
    var secs = O.form.sections || [];
    if (O.secIdx >= secs.length) O.secIdx = 0; if (O.secIdx < 0) O.secIdx = 0;
    var h = '<p class="v381Sub">사장님이 섹션 이름과 품목을 직접 적어 주세요 · 유저 예약 화면 맨 위에 섹션 탭으로 보여요</p>';
    h += '<div class="v381ChipRow" id="v381SecChips">';
    for (var i = 0; i < secs.length; i++) h += '<button type="button" class="v381SecChip' + (i === O.secIdx ? ' on' : '') + '" data-v381-act="ownerSecPick" data-i="' + i + '">' + esc(secs[i].name || '이름 없음') + (secs[i].enabled === false ? ' (OFF)' : '') + '</button>';
    h += '</div>';
    h += '<div class="v381AddRow"><input id="v381NewSecName" class="v381Input" maxlength="40" placeholder="새 섹션 이름 (예: 마사지)"><button type="button" class="v381BtnSm" id="v381SecAddBtn" data-v381-act="ownerSecAdd">＋ 섹션 추가</button></div>';
    if (!secs.length) {
      h += '<div class="v381Empty">아직 섹션이 없어요 — 아래 [추천 섹션 1탭 채우기]로 마사지 · 스파 · 네일 예시를 채운 뒤 고쳐도 돼요</div>';
      h += '<button type="button" class="v381BtnPri" id="v381RecFillBtn" data-v381-act="ownerRecFill">추천 섹션 1탭 채우기 (마사지 · 스파 · 네일)</button>';
      return h;
    }
    var sec = secs[O.secIdx];
    if (sec) {
      var items = sec.items || [];
      h += '<div class="v381SecEditor">';
      h += '<div class="v381Row2"><label class="v381Fld"><span>섹션 이름</span><input id="v381OSecName" maxlength="40" value="' + esc(sec.name || '') + '"></label><label class="v381Chk" style="margin-top:20px"><input type="checkbox" id="v381OSecEnabled"' + (sec.enabled !== false ? ' checked' : '') + '><span>유저에게 보여 주기 (ON)</span></label></div>';
      h += '<button type="button" class="v381BtnXs" data-v381-act="ownerSecDel" data-i="' + O.secIdx + '" style="align-self:flex-end">이 섹션 삭제</button>';
      /* v398 95번: 섹션 전용 사진(최대 10장) · 섹션 한줄 설명 · 예약 방식 override */
      try { if (typeof window.v398OwnerSecHtml === 'function') h += window.v398OwnerSecHtml(sec, O.secIdx); } catch (eSX0) { }
      h += '<div class="v381SecTtl" style="margin-top:8px"><b>품목 · 가격</b><span>' + items.length + '개</span></div>';
      for (var j = 0; j < items.length; j++) {
        var it = items[j];
        h += '<div class="v381ItemCard" data-j="' + j + '">'
          + '<label class="v381Fld"><span>품목명</span><input class="v381ItemIn v381ItemName" data-k="name" maxlength="60" value="' + esc(it.name || '') + '" placeholder="예: 타이 마사지 60분"></label>'
          + '<div class="v381ItemGrid3"><label class="v381Fld"><span>소요 시간(분)</span><input class="v381ItemIn v381ItemDur" data-k="durationMin" type="number" min="0" max="1440" value="' + esc(String(it.durationMin || 0)) + '"></label>'
          + '<label class="v381Fld"><span>가격</span><input class="v381ItemIn v381ItemPrice" data-k="price" type="number" min="0" value="' + esc(String(it.price || 0)) + '"></label>'
          + '<label class="v381Fld"><span>통화</span><select class="v381ItemIn v381ItemCur" data-k="currency">' + curOptions(it.currency || 'THB') + '</select></label></div>'
          + '<label class="v381Chk"><input class="v381ItemIn v381ItemQuote" data-k="quoteOnly" type="checkbox"' + (it.quoteOnly ? ' checked' : '') + '><span>상담 후 견적 (가격 숨김)</span></label>'
          + '<label class="v381Fld"><span>한 줄 설명 (선택)</span><input class="v381ItemIn v381ItemDesc" data-k="description" maxlength="300" value="' + esc(it.description || '') + '"></label>'
          /* v397 85번: 품목별 할인 적용 스위치 + 할인가 ↔ 할인율(%) 양방향 자동 계산 */
          + '<div class="v397ItemDisc' + (it.discountEnabled === true || it.discountEnabled === 'true' ? ' on' : '') + '" data-j="' + j + '">'
          + '<label class="v397DiscSwitch"><input type="checkbox" class="v397ItemDiscOn" data-k="discountEnabled"' + (it.discountEnabled === true || it.discountEnabled === 'true' ? ' checked' : '') + '><span>할인 적용</span></label>'
          + '<div class="v397DiscRow">'
          + '<label class="v397DiscFld"><span>할인율 (%)</span><input type="number" class="v397ItemDiscPct" data-k="discountPct" min="0" max="99" step="1" inputmode="numeric" value="' + esc(String(Number(it.discountPct) || 0)) + '"></label>'
          + '<label class="v397DiscFld"><span>할인가 (' + esc(String(it.currency || 'THB')) + ')</span><input type="number" class="v397ItemSalePrice" data-k="salePrice" min="0" step="1" inputmode="numeric" value="' + esc(String(Number(it.salePrice) || 0)) + '"></label>'
          + '</div>'
          + '<div class="v397DiscPrev" data-j="' + j + '">' + discItemPreviewText(it) + '</div>'
          + '</div>'
          + '<button type="button" class="v381BtnXs" data-v381-act="ownerItemDel" data-j="' + j + '">이 품목 삭제</button>'
          + '</div>';
      }
      if (!items.length) h += '<div class="v381Empty">이 섹션에는 아직 품목이 없어요</div>';
      h += '<button type="button" class="v381BtnSm" id="v381ItemAddBtn" data-v381-act="ownerItemAdd">＋ 품목 추가</button>';
      h += '</div>';
    }
    h += '<div class="v381Row2" style="margin-top:8px"><button type="button" class="v381BtnSm" id="v381RecFillBtn" data-v381-act="ownerRecFill">추천 섹션 1탭 채우기</button><button type="button" class="v381BtnPri" id="v381OSecSave" data-v381-act="ownerSectionsSave">저장 · 다음 단계</button></div>';
    return h;
  }
  function ownerRecFill() {
    if (tabLocked('sections')) { try { toast(isServerStaff() ? '권한이 꺼져 있어요' : '🔒 직원 모드는 섹션·품목을 바꿀 수 없어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (eSL10) { } return; }
    syncOwnerDom();
    var secs = O.form.sections || [];
    var existing = {}; for (var i = 0; i < secs.length; i++) existing[String(secs[i].name || '').trim()] = 1;
    var added = 0;
    for (var k = 0; k < REC_SECTIONS.length; k++) {
      if (existing[REC_SECTIONS[k].name]) continue;
      var copy = JSON.parse(JSON.stringify(REC_SECTIONS[k]));
      copy.id = 'sec_' + hex(6);
      for (var q = 0; q < copy.items.length; q++) copy.items[q].id = 'itm_' + hex(6);
      secs.push(copy); added++;
    }
    O.form.sections = secs;
    if (added && !O.schedSectionId) O.schedSectionId = secs[0].id;
    renderOwner();
    ownerSetNote(added ? ('추천 섹션 ' + added + '개를 채웠어요 — 이름·품목·가격을 고친 뒤 [섹션 · 품목 저장]을 눌러 주세요') : '이미 추천 섹션이 다 들어 있어요', 'ok');
  }
  function ownerSectionsSave() {
    if (tabLocked('sections')) { toast(isServerStaff() ? '권한이 꺼져 있어요' : '🔒 직원 모드는 시간표만 수정할 수 있어요 · [사장]을 눌러 PIN을 입력해 주세요'); return; }
    syncOwnerDom();
    var secs = O.form.sections || [];
    function failMsg(i, msg) { O.secIdx = i; O.tab = 'sections'; renderOwner(); ownerSetNote(msg, 'err'); try { toast(msg); } catch (eTS) { } }
    for (var i = 0; i < secs.length; i++) {
      if (!String(secs[i].name || '').trim()) { failMsg(i, '섹션 이름을 입력해 주세요'); return; }
      for (var j = 0; j < (secs[i].items || []).length; j++) {
        var it = secs[i].items[j];
        if (!String(it.name || '').trim()) { failMsg(i, '품목 이름을 입력해 주세요'); return; }
        if (!it.quoteOnly && !(Number(it.price) > 0)) { failMsg(i, '«' + it.name + '» 가격을 넣거나 [상담 후 견적]을 체크해 주세요'); return; }
        /* v397 85번: 할인 적용 검증 — 0 < salePrice < price · discountPct 0~99 */
        if (it.discountEnabled === true || it.discountEnabled === 'true') {
          it.discountEnabled = true;
          var pr = Number(it.price) || 0;
          var pct = Math.round(Number(it.discountPct) || 0); if (pct < 0) pct = 0; if (pct > 99) pct = 99;
          var sale = Math.round(Number(it.salePrice) || 0);
          if (!it.quoteOnly && pr > 0) {
            if (!(sale > 0 && sale < pr)) {
              if (pct > 0) sale = Math.round(pr * (100 - pct) / 100); else { pct = 10; sale = Math.round(pr * (100 - pct) / 100); }
            }
            if (!(sale > 0 && sale < pr)) { failMsg(i, '«' + it.name + '» 할인가는 0보다 크고 원래 가격보다 작아야 해요'); return; }
            if (pct === 0) pct = Math.max(1, Math.min(99, Math.round((1 - sale / pr) * 100)));
          }
          it.discountPct = pct; it.salePrice = sale;
        } else { it.discountEnabled = false; }
      }
    }
    ownerSaveAll('섹션 · 품목을 저장했어요');
  }
  /* ---- 오너: 시간표 탭 (섹션별 달력 → 시간 슬롯) ---- */
  function ownerLoadCal(cb) {
    if (!O.form || !O.schedSectionId) return;
    var cm = O.calMonth || (todayStr().slice(0, 7) + '-01');
    var y = Number(cm.slice(0, 4)), m = Number(cm.slice(5, 7));
    var from = cm, to = y + '-' + pad2(m) + '-' + pad2(new Date(y, m, 0).getDate());
    O.calLoading = true;
    getSchedule(O.form.shopId, O.schedSectionId, from, to).then(function (r) {
      O.calLoading = false;
      if (r && r.ok) {
        var map = {}; var days = r.days || [];
        for (var i = 0; i < days.length; i++) map[days[i].date] = days[i].slots || [];
        O.calDays = map;
        /* v416 ①: 다중 선택 중 월을 넘긴 뒤에는 편집 중인 시간표 템플릿(O._tpl416)을 그대로 유지한다 */
        if (O.date && !O._tpl416) O.slots = (map[O.date] || []).map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; });
        if (!O.date) {
          var pick = '';
          for (var d = 1; d <= 31; d++) { var ds = y + '-' + pad2(m) + '-' + pad2(d); if (map[ds] && map[ds].length) { pick = ds; break; } }
          var t0 = todayStr();
          if (!pick && from <= t0 && t0 <= to) pick = t0;
          if (pick) { O.date = pick; O.slots = (map[pick] || []).map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; }); }
        }
      }
      if (O.step === 'home' && O.tab === 'schedule') renderOwner();
      if (typeof cb === 'function') cb();
    }, function () { O.calLoading = false; if (O.step === 'home' && O.tab === 'schedule') renderOwner(); });
  }
  function renderOwnerScheduleHtml() {
    var secs = O.form.sections || [];
    if (!secs.length) return '<div class="v381Empty">먼저 [섹션 · 품목] 탭에서 섹션을 만들어 주세요</div><button type="button" class="v381BtnSm" data-v381-act="ownerTab" data-tab="sections">섹션 만들러 가기</button>';
    var h = '';
    /* v398 94번: 가게 전체 [하루 종일 · 시간/인원 제한 없음] 토글 */
    try { if (typeof window.v398OwnerAllDayHtml === 'function') h += window.v398OwnerAllDayHtml(O.form); } catch (eAD0) { }
    var okS = false; for (var k = 0; k < secs.length; k++) if (secs[k].id === O.schedSectionId) okS = true;
    if (!okS) O.schedSectionId = secs[0].id;
    h += '<div class="v381ChipRow">';
    for (var i = 0; i < secs.length; i++) h += '<button type="button" class="v381SecChip' + (secs[i].id === O.schedSectionId ? ' on' : '') + '" data-v381-act="ownerSchedSec" data-id="' + esc(secs[i].id) + '">' + esc(secs[i].name || '') + '</button>';
    h += '</div>';
    var cm = O.calMonth || (todayStr().slice(0, 7) + '-01');
    var first = parseYmd(cm); var y = first.getFullYear(), m = first.getMonth();
    var firstWd = new Date(y, m, 1).getDay(); var dim = new Date(y, m + 1, 0).getDate();
    h += '<div class="v381Cal" id="v381OwnerCal"><div class="v381CalHead"><button type="button" class="v381BtnXs" data-v381-act="ownerCalPrev" aria-label="이전 달">◀</button><b>' + y + '년 ' + (m + 1) + '월</b><button type="button" class="v381BtnXs" data-v381-act="ownerCalNext" aria-label="다음 달">▶</button></div><div class="v381CalGrid">';
    for (var w = 0; w < 7; w++) h += '<span class="v381CalWd">' + WD[w] + '</span>';
    for (var b = 0; b < firstWd; b++) h += '<span class="v381CalBlank"></span>';
    var t0 = todayStr();
    var cdates = closedDatesOf(O.form);
    for (var d = 1; d <= dim; d++) {
      var ds = y + '-' + pad2(m + 1) + '-' + pad2(d);
      var slots = (O.calDays && O.calDays[ds]) || [];
      var has = false; for (var q = 0; q < slots.length; q++) if (slots[q] && slots[q].open !== false) has = true;
      var past = ds < t0;
      var isOff = cdates.indexOf(ds) >= 0;
      h += '<button type="button" class="v381CalDay' + (ds === O.date ? ' on' : '') + (has && !isOff ? ' has' : '') + (isOff ? ' off' : '') + '" data-v381-act="ownerCalDay" data-day="' + ds + '" data-off="' + (isOff ? '1' : '0') + '"' + (past ? ' disabled' : '') + '><span class="v393CalNum">' + d + '</span>' + (isOff ? '<em class="v393CalOff">휴무</em>' : '') + '</button>';
    }
    h += '</div></div>';
    if (!O.date) h += '<div class="v381Empty">달력에서 날짜를 눌러 시간표를 편집하세요</div>';
    else {
      var dayOff = cdates.indexOf(O.date) >= 0;
      h += '<div class="v381SecTtl v393DateHead" style="margin-top:6px"><b>' + esc(fmtSlotDate(O.date)) + ' · ' + esc(secName(O.schedSectionId)) + '</b>' +
        '<label class="v393DayOffToggle' + (dayOff ? ' on' : '') + '" id="v393DayOffLabel"><input type="checkbox" id="v393DayOff" data-day="' + esc(O.date) + '"' + (dayOff ? ' checked' : '') + '><span>이날 휴무</span></label></div>';
      if (dayOff) h += '<div class="v393OffBanner" id="v393OffBanner">이 날은 휴무예요 · 시간표 예약이 마감되고 달력에 휴무로 표시돼요</div>';
      h += '<div id="v381OwnerSlots">';
      var sl = O.slots || [];
      if (!sl.length) h += '<div class="v381Empty">이 날은 아직 시간대가 없어요 — [시간대 추가] 또는 [10~19시 1시간 간격 채우기]</div>';
      for (var s = 0; s < sl.length; s++) {
        var x = sl[s]; var rn = Number(x.reserved) || 0;
        h += '<div class="v381SlotRow" data-idx="' + s + '" data-reserved="' + rn + '" data-time="' + esc(x.time) + '" data-full="' + (x.full ? '1' : '0') + '">'
          + '<input type="time" class="v381SlotTime" value="' + esc(x.time) + '" aria-label="시간">'
          + '<label>정원 <input type="number" class="v381SlotCap" min="1" max="100" value="' + esc(String(x.capacity)) + '"></label>'
          + '<label><input type="checkbox" class="v381SlotOpen"' + (x.open !== false ? ' checked' : '') + '> 예약 받기</label>'
          + '<button type="button" class="v381BtnXs v394FullBtn' + (x.full ? ' on' : '') + '" data-v381-act="ownerSlotFull" data-idx="' + s + '" aria-pressed="' + (x.full ? 'true' : 'false') + '" aria-label="' + esc(x.time) + ' ' + (x.full ? '예약 마감(FULL) 해제' : '예약 마감(FULL)으로 막기') + '">' + (x.full ? '마감(Full)' : '예약 Full') + '</button>'
          + '<button type="button" class="v381SlotRes v393SlotResBtn' + (rn > 0 ? ' has' : ' empty') + '" data-v381-act="ownerSlotGuests" data-idx="' + s + '" data-time="' + esc(x.time) + '" aria-label="' + esc(x.time) + ' 예약 ' + rn + '석 손님 명함 보기">예약 ' + rn + '석</button>'
          + '<button type="button" class="v381BtnXs" data-v381-act="ownerSlotDel" data-idx="' + s + '" aria-label="시간대 삭제">✕</button>'
          + '</div>';
      }
      h += '</div>';
      /* v418 ②: 모든 섹션에 동일 적용 · 기존 날짜 시간표 복사 (날짜 선택 시) */
      h += '<div class="v381Row2 v418SchedActs" id="v418SchedActs">' +
        '<button type="button" class="v381BtnSm" id="v418AllSecApply" data-v381-act="ownerAllSecApply"' + (O.busy ? ' disabled' : '') + '>모든 섹션에 동일 적용</button>' +
        '<button type="button" class="v381BtnSm" id="v418PrevCopy" data-v381-act="ownerPrevCopy">' + esc(prevCopyLabel418()) + '</button>' +
        '</div>';
      /* v394 D2 + v439: 브레이크 타임 박스(시간만) ↔ 시간대 만들기 박스(기본 정원 + 시간대 추가 + 자동 생성) 분리 */
      h += '<div class="v394BreakRow v439BreakRow" id="v394BreakRow">';
      h += '<div class="v439BreakBox" id="v439BreakBox"><div class="v394BreakHead"><b>브레이크 타임</b><span>선택 · 자동 생성할 때 이 구간은 시간대를 만들지 않아요</span></div>';
      h += '<div class="v394BreakIn"><input type="time" id="v394BreakStart" value="' + esc(O.form.breakStart || '') + '" aria-label="브레이크 타임 시작"><em>~</em><input type="time" id="v394BreakEnd" value="' + esc(O.form.breakEnd || '') + '" aria-label="브레이크 타임 끝"></div></div>';
      h += '<div class="v439TimeBox" id="v439TimeBox"><div class="v394BreakHead"><b>시간대 만들기</b><span>기본 정원과 시간대를 한 번에 만들어요</span></div>';
      h += '<div class="v394BreakIn"><label class="v394AutoCapIn">기본 정원 <input type="number" id="v394AutoCap" min="1" max="100" value="' + esc(String(O.form._autoCap || 2)) + '"></label></div>';
      h += '<div class="v394BreakBtns"><button type="button" class="v381BtnSm" id="v381OwnerAddSlot" data-v381-act="ownerSlotAdd">＋ 시간대 추가</button><button type="button" class="v381BtnSm v394AutoBtn" id="v394AutoGenBtn" data-v381-act="ownerSlotAuto">브레이크 제외 · 10~19시 자동 생성</button></div></div></div>';
      h += '<div class="v381Row3 v394SaveRow"><button type="button" class="v381BtnSm v439FillBtn" data-v381-act="ownerSlotFill">10~19시 1시간 간격 채우기</button><button type="button" class="v381BtnPri sm" id="v381OwnerSave" data-v381-act="ownerSave">저장 · 미리 보기</button></div>';
    }
    return h;
  }
  /* v393 74번-8: 날짜별 휴무([이날 휴무]) — PATCH /owner/shop {shopId, closedDates} + 그날 슬롯 open=false PUT /owner/schedule */
  function ownerSetDayOff(date, off) {
    /* v401 56번: 날짜별 휴무(closedDates PATCH)는 schedule 권한 — 꺼져 있으면 보내지 않는다 */
    if (isServerStaff() && !staffPerm('schedule')) { try { toast('권한이 꺼져 있어요'); } catch (eDO401) { } return; }
    if (!O.form || !validDate(date)) return;
    if (O.busy) { renderOwner(); return; }
    try { syncOwnerDom(); } catch (e0) { }
    off = !!off;
    var arr = closedDatesOf(O.form).slice();
    if (off) { if (arr.indexOf(date) < 0) arr.push(date); }
    else { arr = arr.filter(function (x) { return x !== date; }); }
    O.form.closedDates = arr; if (O.shop) O.shop.closedDates = arr.slice();
    O.busy = true;
    ownerShopPatch({ shopId: O.form.shopId, closedDates: arr }).then(function (r) {
      if (!(r && r.ok)) { O.busy = false; ownerSetNote(promoErrByCode(r, '휴무일을 저장하지 못했어요'), 'err'); renderOwner(); return; }
      for (var i = 0; i < (O.shops || []).length; i++) if (String(O.shops[i].shopId) === String(O.form.shopId)) O.shops[i].closedDates = arr.slice();
      if (R && Array.isArray(R.shops)) for (var j = 0; j < R.shops.length; j++) if (String(R.shops[j].shopId) === String(O.form.shopId)) R.shops[j].closedDates = arr.slice();
      var slots = (O.slots || []).slice();
      if (!O._offPrev) O._offPrev = {};
      if (date === O.date && slots.length) {
        if (off) O._offPrev[date] = slots.map(function (s) { return { time: s.time, open: s.open !== false }; });
        var prev = O._offPrev[date] || [];
        var upd = slots.map(function (s) {
          var op = true; for (var z = 0; z < prev.length; z++) if (prev[z].time === s.time) op = !!prev[z].open;
          return { time: s.time, capacity: Number(s.capacity) || 1, open: off ? false : op };
        });
        putSchedule(O.form.shopId, O.schedSectionId, date, upd).then(function (r2) {
          O.busy = false;
          if (r2 && r2.ok) {
            O.slots = upd.map(function (x, ii) { return { time: x.time, capacity: x.capacity, reserved: (slots[ii] && slots[ii].reserved) || 0, open: x.open }; });
            toast(off ? (date + ' 휴무 · 그날 예약을 마감했어요') : (date + ' 휴무를 풀었어요'));
          } else { ownerSetNote(promoErrByCode(r2, '그날 시간표를 마감하지 못했어요'), 'err'); }
          ownerLoadCal(); renderOwner();
        }, function () { O.busy = false; ownerSetNote('그날 시간표를 마감하지 못했어요', 'err'); renderOwner(); });
      } else {
        O.busy = false;
        toast(off ? (date + '을(를) 휴무로 정했어요') : (date + ' 휴무를 풀었어요'));
        if (O.calDays) ownerLoadCal();
        renderOwner();
      }
    }, function () { O.busy = false; ownerSetNote('휴무일을 저장하지 못했어요', 'err'); renderOwner(); });
  }
  /* v393 74번-10: 시간표 [예약 N석] → 그 시간대 손님 디지털 명함 카드 팝업 */
  function slotGuestsOf(date, time) {
    var out = [], arr = O.bookings || [];
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i] || {};
      if (String(b.date || '') !== String(date || '') || String(b.time || '') !== String(time || '')) continue;
      if (['rejected', 'cancelled'].indexOf(String(b.status || '')) >= 0) continue;
      out.push(b);
    }
    return out;
  }
  function guestCardHtml(b, idx, total) {
    var uc = b.userCard || {};
    var nm = String(uc.name || b.userName || b.userNickname || '손님');
    var st = String(b.status || 'requested');
    var hasCard = !!(uc && (uc.name || uc.tagline || uc.city || uc.country || (uc.contacts && uc.contacts.length)));
    var h = '<div class="v393GuestCard" data-bk="' + esc(b.bookingId) + '" data-has-card="' + (hasCard ? '1' : '0') + '">';
    h += '<div class="v393GuestTop"><span class="v393GuestIdx">' + (idx + 1) + ' / ' + total + '</span><span class="v381Status st-' + esc(st) + '">' + esc(STATUS_LAB[st] || st) + '</span></div>';
    h += '<b class="v393GuestName">' + esc(nm) + '</b>';
    h += '<div class="v393GuestLine"><span>인원</span><b>' + esc(String(b.partySize || 1)) + '명</b></div>';
    h += '<div class="v393GuestLine"><span>예약번호</span><b>' + esc(b.bookingNo || '-') + '</b></div>';
    h += '<div class="v393GuestLine"><span>품목</span><b>' + esc(b.sectionName || '예약') + (b.itemName ? ' · ' + esc(b.itemName) : '') + '</b></div>';
    h += '<div class="v393GuestLine"><span>일시</span><b>' + esc(b.date || '') + ' ' + esc(t398(b.time || '')) + (b.endTime && b.endTime !== b.time ? ' ~ ' + esc(t398(b.endTime)) : '') + '</b></div>';
    if (hasCard) h += userCardBox(uc);
    h += '<div class="v393GuestActs">';
    if (b.roomId) h += '<button type="button" class="v381BtnSm msg" data-v381-act="guestCardChat" data-id="' + esc(b.bookingId) + '" data-room="' + esc(b.roomId) + '">1:1 예약 대화방</button>';
    if (st === 'requested' || st === 'counter_proposed') {
      h += '<span class="v393GuestActsLab">수락·거절</span>';
      h += '<button type="button" class="v381BtnSm appr" data-v381-act="guestCardAccept" data-id="' + esc(b.bookingId) + '">수락</button>';
      h += '<button type="button" class="v381BtnSm rej" data-v381-act="guestCardReject" data-id="' + esc(b.bookingId) + '">거절</button>';
    }
    h += '</div></div>';
    return h;
  }
  function openSlotGuests(date, time) {
    var list = slotGuestsOf(date, time);
    if (!list.length) { toast('아직 예약이 없어요'); return false; }
    var h = headHtml('손님 디지털 명함 · ' + time + ' (' + list.length + '명)', 'closeGuestCards');
    h += '<div class="v393GuestSwipe" id="v393GuestSwipe" data-n="' + list.length + '">';
    for (var i = 0; i < list.length; i++) h += guestCardHtml(list[i], i, list.length);
    h += '</div>';
    if (list.length > 1) h += '<div class="v386SheetNote">옆으로 넘기면 다음 손님 명함을 볼 수 있어요</div>';
    h += '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closeGuestCards">닫기</button>';
    overlay('v393GuestCardsModal', h);
    window.__v393GuestCards = { date: date, time: time, bookingIds: list.map(function (x) { return x.bookingId; }) };
    return true;
  }
  function readOwnerSlots() {
    var box = el('v381OwnerSlots'); if (!box) return O.slots;
    var rows = qsa('.v381SlotRow', box); var out = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      var tEl = qs('.v381SlotTime', r), cEl = qs('.v381SlotCap', r), oEl = qs('.v381SlotOpen', r);
      out.push({ time: tEl ? String(tEl.value || '') : '', capacity: cEl ? Number(cEl.value || 0) : 0, reserved: Number(r.getAttribute('data-reserved')) || 0, open: oEl ? !!oEl.checked : true, full: String(r.getAttribute('data-full') || '') === '1' || !!(r.querySelector && r.querySelector('.v394FullBtn.on')) });
    }
    O.slots = out;
    return out;
  }
  function ownerSlotAdd() {
    /* v418 ③: 맨 아래에 빈 시간 설정 칸을 추가하고 그 칸으로 스크롤 · 시간 입력에 포커스 (저장 시 자동 정렬·중복 체크) */
    readOwnerSlots();
    if (O.slots.length >= 48) { ownerSetNote('하루에는 최대 48개 시간대까지 넣을 수 있어요', 'err'); return; }
    O.slots.push({ time: '', capacity: 2, reserved: 0, open: true, full: false });
    O._tpl416 = null;
    renderOwner();
    try {
      var box = el('v381OwnerSlots');
      var rows = box ? qsa('.v381SlotRow', box) : [];
      var last = rows.length ? rows[rows.length - 1] : null;
      if (last) {
        try { if (last.scrollIntoView) last.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (eSI) { try { last.scrollIntoView(); } catch (eSI2) { } }
        var ti = qs('.v381SlotTime', last);
        if (ti) { try { ti.focus(); } catch (eF) { } }
      }
    } catch (eA) { }
    ownerSetNote('맨 아래에 빈 시간 칸을 추가했어요 — 시간을 고른 뒤 [저장 · 미리 보기]를 눌러 주세요', 'ok');
  }
  /* v418 ②-b: 기존 날짜 시간표 복사 — 이미 저장된 다른 날짜(어제·가장 최근 영업일)를 고른다 */
  function prevTplDate418() {
    var map = O.calDays || {}; var cur = O.date || ''; var before = '', after = '';
    for (var k in map) if (Object.prototype.hasOwnProperty.call(map, k)) {
      if (k === cur) continue;
      var sl = map[k] || []; var has = false;
      for (var i = 0; i < sl.length; i++) if (sl[i] && validTime(sl[i].time)) { has = true; break; }
      if (!has) continue;
      if (!before || (k < cur && k > before)) before = k;
      if (k > cur && (!after || k < after)) after = k;
      if (!cur && k > (before || '')) before = k;
    }
    if (before) return before;
    return after || '';
  }
  function prevCopyLabel418() {
    var src = prevTplDate418();
    if (!src) return '기존 날짜 시간표 복사';
    var p = src.split('-'); return '기존 날짜 시간표 복사 (' + Number(p[1]) + '/' + Number(p[2]) + ')';
  }
  function ownerPrevCopy() {
    readOwnerSlots();
    var src = prevTplDate418();
    if (!src) { ownerSetNote('복사할 다른 날짜 시간표가 없어요 — 먼저 다른 날짜에 시간표를 저장해 주세요', 'err'); return; }
    var arr = (O.calDays && O.calDays[src]) || [];
    O.slots = arr.map(function (x) { return { time: x.time, capacity: x.capacity, reserved: 0, open: x.open !== false, full: !!x.full }; });
    O._tpl416 = null;
    renderOwner();
    ownerSetNote(src + ' 시간표를 복사했어요 — [저장 · 미리 보기]를 눌러 이 날에 저장하세요', 'ok');
  }
  /* v418 ②-a: 현재 섹션의 시간표 템플릿을 같은 가게의 다른 모든 섹션에 dates[] 일괄 PUT(31일 청크 · 순차 240ms)으로 복사 */
  function ownerAllSecApply() {
    if (!O.form || !O.form.shopId) { ownerSetNote('가게를 먼저 저장해 주세요', 'err'); return; }
    if (O.busy) return;
    var allSecs = O.form.sections || [];
    var secs = []; for (var si0 = 0; si0 < allSecs.length; si0++) if (allSecs[si0] && allSecs[si0].id && allSecs[si0].id !== O.schedSectionId) secs.push(allSecs[si0]);
    if (!secs.length) { ownerSetNote('다른 섹션이 없어요 — [섹션 · 품목] 탭에서 섹션을 추가해 주세요', 'err'); return; }
    readOwnerSlots();
    var dates = {}, map = O.calDays || {};
    for (var k in map) if (Object.prototype.hasOwnProperty.call(map, k)) {
      var sl = map[k] || []; var out = [];
      for (var i = 0; i < sl.length; i++) if (sl[i] && validTime(sl[i].time)) out.push({ time: sl[i].time, capacity: Number(sl[i].capacity) || 1, open: sl[i].open !== false, full: !!sl[i].full });
      if (out.length) dates[k] = out;
    }
    if (O.date && validDate(O.date)) {
      var cur = [];
      for (var j = 0; j < O.slots.length; j++) { var x = O.slots[j]; if (validTime(x.time)) cur.push({ time: x.time, capacity: Number(x.capacity) || 1, open: x.open !== false, full: !!x.full }); }
      if (cur.length) dates[O.date] = cur;
    }
    var dkeys = []; for (var d in dates) if (Object.prototype.hasOwnProperty.call(dates, d)) dkeys.push(d);
    dkeys.sort();
    if (!dkeys.length) { ownerSetNote('먼저 이 섹션에 시간표를 만들어 저장해 주세요', 'err'); return; }
    var shopId = O.form.shopId;
    var okSec = 0, failSec = 0, lastErr = '';
    O.busy = true; ownerSetNote('모든 섹션에 동일 적용 중… (' + dkeys.length + '일 × ' + secs.length + '개 섹션)', 'ok');
    if (O.step === 'home' && O.tab === 'schedule') renderOwner();
    var si = 0;
    function finish418() {
      O.busy = false;
      if (failSec) { ownerSetNote('일부 섹션에 적용하지 못했어요 · ' + lastErr, 'err'); try { toast('일부 섹션에 적용하지 못했어요 · ' + lastErr); } catch (eTF) { } }
      else { ownerSetNote(secs.length + '개 섹션 · ' + dkeys.length + '일 시간표를 동일 적용했어요', 'ok'); try { toast(secs.length + '개 섹션에 동일 적용했어요'); } catch (eTO) { } }
      /* 적용 중 편집 중이던 현재 섹션 시간표(O.slots)는 그대로 유지 — 달력만 새로고침 */
      var snapFin = (O.slots || []).map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; });
      ownerLoadCal(function () { O.slots = snapFin; renderOwner(); });
      renderOwner();
    }
    function nextSec418() {
      if (si >= secs.length) { finish418(); return; }
      var sec = secs[si++]; var entries = [];
      for (var q = 0; q < dkeys.length; q++) {
        var src = dates[dkeys[q]]; var cp = [];
        for (var z = 0; z < src.length; z++) cp.push({ time: src[z].time, capacity: src[z].capacity, open: src[z].open, full: src[z].full });
        entries.push({ date: dkeys[q], slots: cp });
      }
      var ch = entries.slice(0, 31);
      var retry = function () { try { setTimeout(nextSec418, 240); } catch (eST) { nextSec418(); } };
      putSchedule(shopId, sec.id, ch).then(function (r) {
        if (r && r.ok) okSec++; else { failSec++; lastErr = apiErrText(r, '시간표를 저장하지 못했어요'); }
        retry();
      }, function () { failSec++; lastErr = '인터넷 연결을 확인해 주세요'; retry(); });
    }
    try { nextSec418(); } catch (eStart) { O.busy = false; ownerSetNote('모든 섹션에 적용하지 못했어요', 'err'); renderOwner(); }
  }
  function breakRangeNow() {
    var bs = el('v394BreakStart'), be = el('v394BreakEnd');
    var a = bs ? String(bs.value || '') : String((O.form && O.form.breakStart) || '');
    var b = be ? String(be.value || '') : String((O.form && O.form.breakEnd) || '');
    if (O.form) { O.form.breakStart = validTime(a) ? a : ''; O.form.breakEnd = validTime(b) ? b : ''; }
    if (!validTime(a) || !validTime(b) || a >= b) return null;
    return { start: a, end: b };
  }
  function inBreakRange(time, br) {
    if (!br || !validTime(time)) return false;
    return time >= br.start && time < br.end;
  }
  function ownerSlotFill() {
    readOwnerSlots();
    var br = breakRangeNow();
    var used = {}; for (var i = 0; i < O.slots.length; i++) if (validTime(O.slots[i].time)) used[O.slots[i].time] = 1;
    for (var hh = 10; hh <= 19; hh++) {
      var t = pad2(hh) + ':00';
      if (inBreakRange(t, br)) continue;
      if (!used[t] && O.slots.length < 48) O.slots.push({ time: t, capacity: 2, reserved: 0, open: true, full: false });
    }
    O.slots.sort(function (a, b) { return String(a.time).localeCompare(String(b.time)); });
    renderOwner();
    if (br) ownerSetNote('브레이크 타임 ' + br.start + ' ~ ' + br.end + ' 을 빼고 시간대를 채웠어요', 'ok');
  }
  /* v394 D2: 정원 입력값 기준으로 10~19시 슬롯 자동 생성 — 브레이크 타임 구간 제외 */
  function ownerSlotAuto() {
    readOwnerSlots();
    var br = breakRangeNow();
    var capEl = el('v394AutoCap'); var cap = capEl ? Number(capEl.value) : 2;
    if (!(cap >= 1 && cap <= 100) || Math.floor(cap) !== cap) { ownerSetNote('정원은 1~100 사이로 정해 주세요', 'err'); return; }
    O.form._autoCap = cap;
    var used = {}; for (var i = 0; i < O.slots.length; i++) if (validTime(O.slots[i].time)) used[O.slots[i].time] = 1;
    var added = 0;
    for (var hh = 10; hh <= 19; hh++) {
      var t = pad2(hh) + ':00';
      if (inBreakRange(t, br)) continue;
      if (!used[t] && O.slots.length < 48) { O.slots.push({ time: t, capacity: cap, reserved: 0, open: true, full: false }); added++; }
    }
    O.slots.sort(function (a, b) { return String(a.time).localeCompare(String(b.time)); });
    renderOwner();
    ownerSetNote((br ? ('브레이크 타임 ' + br.start + ' ~ ' + br.end + ' 제외하고 ') : '') + '가능 인원수 ' + cap + '명 기준으로 ' + added + '개 시간대를 만들었어요 — [시간표 저장]을 눌러 주세요', 'ok');
  }
  /* v394 D1: 시간별 [예약 Full / 마감] 1탭 토글 — seats=0 과 별도 플래그(full)로 저장해 해제 시 원래 정원이 바로 복원된다 */
  function ownerSlotFull(idx) {
    readOwnerSlots();
    if (idx < 0 || idx >= O.slots.length) return;
    O.slots[idx].full = !O.slots[idx].full;
    var st = O.slots[idx].full ? 'full' : 'open';
    renderOwner();
    ownerSetNote(st === 'full' ? (O.slots[idx].time + ' 시간을 예약 마감(Full)으로 표시했어요 — 유저 화면에는 예약 마감(Full)으로 보이고 [시간표 저장]을 눌러야 반영돼요') : (O.slots[idx].time + ' 예약 마감(Full)을 풀었어요 — 원래 정원 ' + (O.slots[idx].capacity || 1) + '명이 그대로 돌아와요'), 'ok');
  }
  function ownerSlotDel(idx) {
    readOwnerSlots();
    if (idx < 0 || idx >= O.slots.length) return;
    if ((O.slots[idx].reserved || 0) > 0) { ownerSetNote('예약이 잡힌 시간대는 뺄 수 없어요 — 예약 받기를 끄거나 정원을 늘려 주세요', 'err'); return; }
    O.slots.splice(idx, 1);
    renderOwner();
  }
  function ownerSaveSchedule() {
    readOwnerSlots();
    function schFail(msg) { ownerSetNote(msg, 'err'); try { toast(msg); } catch (eTS2) { } }
    if (!O.date || !validDate(O.date)) { schFail('달력에서 날짜를 먼저 골라 주세요'); return; }
    /* v418 ③: 맨 아래 빈 칸으로 추가한 시간도 저장 시 오름차순으로 자동 정렬 */
    var arrS = O.slots || [];
    for (var sa = 0; sa < arrS.length; sa++) for (var sb = sa + 1; sb < arrS.length; sb++) {
      if (String(arrS[sb].time || '').localeCompare(String(arrS[sa].time || '')) < 0) { var tmpS = arrS[sa]; arrS[sa] = arrS[sb]; arrS[sb] = tmpS; }
    }
    var seen = {}, slots = [];
    for (var i = 0; i < O.slots.length; i++) {
      var s = O.slots[i];
      if (!s.time) { schFail('빈 시간 칸에 시간을 넣어 주세요'); return; }
      if (!validTime(s.time)) { schFail('시간은 HH:MM 형식으로 넣어 주세요'); return; }
      if (seen[s.time]) { schFail('같은 시간대를 두 번 넣을 수 없어요'); return; }
      seen[s.time] = 1;
      var cap = Number(s.capacity);
      if (!(cap >= 1 && cap <= 100) || Math.floor(cap) !== cap) { schFail('정원은 1~100 사이로 정해 주세요'); return; }
      if (cap < Number(s.reserved || 0)) { schFail('정원은 예약된 인원보다 적게 줄일 수 없어요'); return; }
      slots.push({ time: s.time, capacity: cap, open: s.open !== false, full: !!s.full });
    }
    if (!slots.length) { schFail('시간대를 하나 이상 넣어 주세요'); return; }
    if (O.busy) return; O.busy = true;
    putSchedule(O.form.shopId, O.schedSectionId, O.date, slots).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        ownerSetNote('저장되었습니다.', 'ok'); toast('저장되었습니다'); b385Haptic(25);
        try { if (typeof window.jb397FlashSaveBtn === 'function') window.jb397FlashSaveBtn('v381OwnerSave'); } catch (eFB2) { }
        ownerLoadCal();
        renderOwner();
      } else {
        var m = '';
        if (r && r.error === 'conflict' && r.detail === 'slot_has_reservations') m = '예약이 잡힌 시간대는 뺄 수 없어요';
        else if (r && r.error === 'bad_fields' && (r.field === 'capacity' || r.detail === 'capacity')) m = '정원은 예약된 인원보다 적게 줄일 수 없어요';
        else if (r && r.error === 'bad_fields' && (r.field === 'time' || r.detail === 'time')) m = '같은 시간대를 두 번 넣을 수 없어요';
        else if (r && r.error === 'permission_denied') m = '권한이 꺼져 있어요';
        else if (r && r.error === 'owner_required') m = '사장님만 할 수 있어요';
        else if (r && r.error === 'bad_fields' && (r.field === 'sectionId' || r.detail === 'sectionId')) m = '섹션을 먼저 저장해 주세요';
        /* v416 ①: 매핑에 없는 오류(429 rate_limited · 401 · 5xx 등)도 실제 원인을 보여 준다 */
        if (!m) { var aeS = apiErrText(r, ''); m = '시간표를 저장하지 못했어요' + (aeS ? (' · ' + aeS) : ''); }
        ownerSetNote(m, 'err'); try { toast('저장하지 못했어요 · ' + m); } catch (eTSc) { }
      }
    }, function () { O.busy = false; ownerSetNote('시간표를 저장하지 못했어요 · 인터넷 연결을 확인해 주세요', 'err'); try { toast('시간표를 저장하지 못했어요 · 인터넷 연결을 확인해 주세요'); } catch (eTSn) { } });
  }
  /* ---- 오너: 예약 수신함 ---- */
  function userCardBox(uc) {
    uc = uc || {};
    var h = '<div class="v381UserCardBox"><div class="v381UcTop"><b>디지털 명함 · ' + esc(uc.name || '손님') + '</b>' + (uc.auto ? '<span class="v381UcAuto">기본 명함</span>' : '') + '</div>';
    if (uc.tagline) h += '<div class="v381UcLine">' + esc(uc.tagline) + '</div>';
    var loc = [uc.city, uc.country].filter(function (x) { return !!x; }).join(' · ');
    if (loc) h += '<div class="v381UcLine">' + esc(loc) + '</div>';
    var cs = Array.isArray(uc.contacts) ? uc.contacts : [];
    for (var i = 0; i < cs.length; i++) h += '<div class="v381UcContact">' + (cs[i].label ? esc(cs[i].label) + ' · ' : '') + esc(cs[i].value || '') + '</div>';
    h += '</div>';
    return h;
  }
  function actBtn(act2, label, cls, bookingId) {
    return '<button type="button" class="v381BtnSm ' + (cls || '') + '" data-v381-act="ownerBkAct" data-act2="' + act2 + '" data-id="' + esc(bookingId) + '">' + esc(label) + '</button>';
  }
  function renderOwnerInboxHtml() {
    var list = O.bookings || [];
    var f = O.inboxFilter || 'all';
    var filtered = list.filter(function (b) {
      if (f === 'all') return true;
      if (f === 'new') return b.status === 'requested' || b.status === 'counter_proposed' || b.status === 'cancel_requested';
      if (f === 'approved') return b.status === 'approved';
      return ['rejected', 'cancelled', 'completed'].indexOf(b.status) >= 0;
    });
    var closedN = 0; for (var z = 0; z < list.length; z++) if (['rejected', 'cancelled', 'completed'].indexOf(list[z].status) >= 0) closedN++;
    var apprN = 0; for (var z2 = 0; z2 < list.length; z2++) if (list[z2].status === 'approved') apprN++;
    var h = '<div class="v381ChipRow"><button type="button" class="v381SecChip' + (f === 'all' ? ' on' : '') + '" data-v381-act="ownerInboxFilter" data-f="all">전체 ' + list.length + '</button>'
      + '<button type="button" class="v381SecChip' + (f === 'new' ? ' on' : '') + '" data-v381-act="ownerInboxFilter" data-f="new">새 요청 ' + countNewBookings() + '</button>'
      + '<button type="button" class="v381SecChip' + (f === 'approved' ? ' on' : '') + '" data-v381-act="ownerInboxFilter" data-f="approved">승인됨 ' + apprN + '</button>'
      + '<button type="button" class="v381SecChip' + (f === 'closed' ? ' on' : '') + '" data-v381-act="ownerInboxFilter" data-f="closed">종료 ' + closedN + '</button></div>';
    if (!filtered.length) return h + '<div class="v381Empty">' + (list.length ? '이 분류의 예약이 없어요' : '아직 들어온 예약이 없어요 · 유저 화면으로 미리 보기에서 예약을 보내 시험해 볼 수 있어요') + '</div>';
    for (var i = 0; i < filtered.length; i++) {
      var b = filtered[i]; var uc = b.userCard || {};
      h += '<div class="v381OwnerBk" data-bk="' + esc(b.bookingId) + '">'
        + '<div class="v381BkTop"><b>' + esc(uc.name || '손님') + '</b><span class="v381Status st-' + esc(b.status) + '">' + esc(STATUS_LAB[b.status] || b.status) + '</span></div>'
        + userCardBox(uc)
        + '<div class="v381BkNote"><b>' + esc(b.sectionName || '예약') + (b.itemName ? ' · ' + esc(b.itemName) : '') + '</b> · ' + esc(String(b.durationMin || 0)) + '분</div>'
        + '<div class="v381BkNote">' + esc(b.date) + ' ' + esc(t398(b.time)) + (b.endTime && b.endTime !== b.time ? ' ~ ' + esc(t398(b.endTime)) : '') + ' · ' + esc(String(b.partySize)) + '명</div>'
        + '<div class="v381BkNote v397PriceLine" data-disc-applied="' + (discAppliedOf(b) ? '1' : '0') + '">' + (b.quoteOnly ? '상담 후 견적' : ('최종 금액 ' + discPriceHtml(b))) + ' · 현장 결제</div>'
        + (b.memo ? '<div class="v381BkNote">요청 메모: ' + esc(b.memo) + '</div>' : '')
        + (b.proposedTime ? '<div class="v381CardLine">제안한 시간: ' + esc(b.proposedDate) + ' ' + esc(b.proposedTime) + (b.proposedNote ? ' · ' + esc(b.proposedNote) : '') + '</div>' : '')
        + '<div class="v381BkActs">';
      if (b.status === 'requested' || b.status === 'counter_proposed') {
        h += actBtn('accept', '승낙', 'appr', b.bookingId) + actBtn('suggest', '대안 제안', '', b.bookingId) + actBtn('reject', '거절', 'rej', b.bookingId) + actBtn('chat', '답장하기', 'msg', b.bookingId);
      } else if (b.status === 'cancel_requested') {
        h += actBtn('cancel_approve', '취소 승인', 'appr', b.bookingId) + actBtn('cancel_reject', '거절', 'rej', b.bookingId) + actBtn('chat', '답장하기', 'msg', b.bookingId);
      } else if (b.status === 'approved') {
        h += actBtn('chat', '답장하기', 'msg', b.bookingId) + actBtn('complete', '완료', 'appr', b.bookingId) + actBtn('cancel', '취소', 'rej', b.bookingId);
      } else {
        h += actBtn('chat', '대화 보기', 'msg', b.bookingId);
      }
      h += '</div>';
      if (O.counterId === b.bookingId) {
        h += '<div class="v381CounterBox"><input type="date" id="v381CounterDate" value="' + esc(b.proposedDate || b.date) + '" min="' + todayStr() + '"><input type="time" id="v381CounterTime" value="' + esc(b.proposedTime || b.time) + '">'
          + '<input type="text" id="v381CounterMsg" maxlength="200" placeholder="예: 14시로 가능할까요?" value="' + esc(b.proposedNote || '') + '">'
          + '<button type="button" class="v381BtnSm appr" data-v381-act="ownerCounterGo" data-id="' + esc(b.bookingId) + '">제안 보내기</button>'
          + '<button type="button" class="v381BtnSm" data-v381-act="ownerCounterClose">닫기</button></div>';
      }
      if (O.rejectId === b.bookingId) {
        h += '<div class="v381CounterBox"><input type="text" id="v381RejectMsg" maxlength="200" placeholder="예: 죄송하지만 그 시간은 마감이에요">'
          + '<button type="button" class="v381BtnSm rej" data-v381-act="ownerRejectGo" data-id="' + esc(b.bookingId) + '">거절 보내기</button>'
          + '<button type="button" class="v381BtnSm" data-v381-act="ownerRejectClose">닫기</button></div>';
      }
      h += '</div>';
    }
    return h;
  }
  function findOwnerBooking(id) { for (var i = 0; i < O.bookings.length; i++) if (O.bookings[i].bookingId === id) return O.bookings[i]; return null; }
  function ownerBkAct(id, act, skipConfirm, rejectMsg) {
    if (!id) return;
    /* v389 66-5: [승낙]/[거절] 클릭 → 2단계 확인 모달(취소 시 아무 변화 없음) → 확인 버튼을 눌렀을 때만 API 실행 */
    if (!skipConfirm && (act === 'accept' || act === 'reject') && window.jb389OwnerWin && typeof window.jb389OwnerWin.confirmAction === 'function') {
      if (act === 'accept') { window.jb389OwnerWin.confirmAction(id, 'accept', function () { ownerBkAct(id, 'accept', true); }); return; }
      window.jb389OwnerWin.confirmAction(id, 'reject', function (msg) { ownerBkAct(id, 'reject', true, msg || ''); }); return;
    }
    if (act === 'suggest') { O.counterId = id; O.rejectId = ''; renderOwner(); return; }
    if (act === 'reject' && !skipConfirm) { O.rejectId = id; O.counterId = ''; renderOwner(); return; }
    if (act === 'chat') { var cb = findOwnerBooking(id); if (cb && cb.roomId) openRoom(cb.roomId); else toast('예약 대화 방을 찾을 수 없어요'); return; }
    if (O.counterBusy) return; O.counterBusy = true;
    bookingAction(id, act, (act === 'reject' && rejectMsg) ? { message: String(rejectMsg).slice(0, 200) } : {}).then(function (r) {
      O.counterBusy = false;
      if (r && r.ok) {
        var lab = act === 'accept' ? '예약을 승낙했어요 · 확정 카드를 보냈어요' : (act === 'cancel' ? '예약을 취소했어요' : (act === 'complete' ? '방문 완료로 표시했어요' : (act === 'cancel_approve' ? '취소 요청을 승인했어요 · 예약이 취소됐어요' : (act === 'cancel_reject' ? '취소 요청을 거절했어요 · 예약이 그대로 유지돼요' : '처리했어요'))));
        ownerSetNote(lab); toast(lab);
        /* v439: 예약 완료/종료 → BeeChat 자동 후기 요청 메시지 + [후기 작성하기] */
        try { if (act === 'complete' && window.jb439 && jb439.review && typeof jb439.review.ask === 'function') jb439.review.ask(id); } catch (eReview439) { }
      } else {
        var m = '처리하지 못했어요';
        if (r && r.error === 'slot_full') m = '그 시간은 정원이 차서 승낙할 수 없어요. 대안 시간을 제안해 주세요';
        else if (r && r.error === 'slot_closed') m = '그 시간은 마감됐어요. 대안 시간을 제안해 주세요';
        else if (r && r.error === 'conflict') m = (r && r.detail === 'bad_transition') ? '이미 처리된 취소 요청이에요' : '이미 처리된 예약이에요';
        ownerSetNote(m, 'err');
      }
      O.counterId = ''; O.rejectId = '';
      loadOwnerBookings();
    }, function () { O.counterBusy = false; ownerSetNote('처리하지 못했어요', 'err'); });
  }
  function ownerCounterGo(id) {
    var pd = val('v381CounterDate') || '', pt = val('v381CounterTime') || '', msg = val('v381CounterMsg') || '';
    if (!validDate(pd) || !validTime(pt)) { ownerSetNote('제안할 날짜와 시간을 골라 주세요', 'err'); return; }
    if (O.counterBusy) return; O.counterBusy = true;
    bookingAction(id, 'suggest', { proposedDate: pd, proposedTime: pt, message: msg }).then(function (r) {
      O.counterBusy = false;
      if (r && r.ok) { O.counterId = ''; ownerSetNote('다른 시간을 제안했어요 · ' + pd + ' ' + pt); toast('다른 시간을 제안했어요'); loadOwnerBookings(); }
      else {
        var m = '제안을 보내지 못했어요';
        if (r && r.error === 'bad_fields') m = '제안한 시간대가 마감이거나 없는 시간이에요';
        else if (r && r.error === 'slot_full') m = '제안한 시간대의 정원이 찼어요';
        else if (r && r.error === 'conflict') m = '이미 처리된 예약이에요';
        ownerSetNote(m, 'err');
      }
    }, function () { O.counterBusy = false; ownerSetNote('제안을 보내지 못했어요', 'err'); });
  }
  function ownerRejectGo(id) {
    var msg = val('v381RejectMsg') || '';
    if (O.counterBusy) return; O.counterBusy = true;
    bookingAction(id, 'reject', { message: msg }).then(function (r) {
      O.counterBusy = false;
      if (r && r.ok) { O.rejectId = ''; ownerSetNote('예약을 거절했어요'); toast('예약을 거절했어요'); loadOwnerBookings(); }
      else { ownerSetNote((r && r.error === 'conflict') ? '이미 처리된 예약이에요' : '거절하지 못했어요', 'err'); }
    }, function () { O.counterBusy = false; ownerSetNote('거절하지 못했어요', 'err'); });
  }
  /* ---- 1인 검수: 유저 화면 미리 보기 ↔ 오너 모드 ---- */
  function publicPreviewShop(form) {
    var s = JSON.parse(JSON.stringify(form || {}));
    s.city = s.region || '';
    s.sections = (s.sections || []).filter(function (x) { return x && x.enabled !== false; });
    return s;
  }
  function ownerEnterPreview() {
    syncOwnerDom();
    P = newUState(); P.preview = true; P.shop = publicPreviewShop(O.form); P.view = 'shop'; P.msg = ''; P.err = '';
    try { uPickDefaultOption(P); P.date = todayStr(); } catch (ePV0) { }
    O.step = 'preview';
    renderOwnerPreview();
    try { if (P.shop && P.shop.sections && P.shop.sections.length) uLoadSchedule(P); } catch (ePV1) { }
  }
  function ownerBackFromPreview() {
    O.step = 'home'; O.tab = O.tab || 'basic';
    renderOwner();
    if (O.tab === 'inbox') loadOwnerBookings();
  }
  function renderOwnerPreview() {
    var h = headHtml('유저 화면 미리 보기', 'closeOwner');
    h += '<div class="v381OwnerBar"><button type="button" class="v381BtnSm" id="v381OwnerBackBtn" data-v381-act="ownerBack">← 오너 모드로 돌아가기</button><span class="v381PreviewTag">내 가게가 유저에게 이렇게 보여요</span></div>';
    h += '<div id="v381OwnerBody"></div>';
    overlay('v381OwnerModal', h);
    uPaint(P);
  }
  function ownerTabClick(tab) {
    syncOwnerDom();
    O.tab = (tab === 'sections' || tab === 'schedule' || tab === 'inbox') ? tab : 'basic';
    O.counterId = ''; O.rejectId = ''; O.note = ''; O.noteKind = 'ok';
    if (O.tab === 'inbox') {
      /* v389 66-4·5: 오너 「예약 현황」 탭 → 별도 전용 화면(예약 현황 윈도우 최대화)으로 분리 표시 */
      if (window.jb389OwnerWin && typeof window.jb389OwnerWin.openFull === 'function') {
        try { O.tab = 'basic'; closeOverlay('v381OwnerModal'); window.jb389OwnerWin.openFull(); return; } catch (eOW) { }
      }
      renderOwner(); loadOwnerBookings(); return;
    }
    if (O.tab === 'schedule') {
      if (!O.calDays) { renderOwner(); ownerLoadCal(); return; }
    }
    renderOwner();
  }
  function ensureOwnerEntry() {
    try {
      var st = ch3State(); if (!st || !st.open || !st.sheet || st.sheet.type !== 'settings') return;
      var sheet = qs('#ch3App .ch3-sheet'); if (!sheet || el('v381OwnerEntry')) return;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'ch3-sheetbtn'; b.id = 'v381OwnerEntry';
      b.textContent = '오너 모드 (사업자)';
      b.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } try { if (ch3M() && ch3M().closeSheet) ch3M().closeSheet(); } catch (e1) { } openOwner(); });
      var ghost = qs('.ch3-sheetbtn.ghost', sheet) || qs('.ch3-sheetbtn[data-act="sheetClose"]', sheet);
      if (ghost && ghost.parentNode === sheet) sheet.insertBefore(b, ghost); else sheet.appendChild(b);
    } catch (e0) { }
  }

  /* ------------------------------------------------------------------ *
   *  ③ 예약 탭(유저) — 실서버 GET /shops · /shops/:id · /shops/:id/schedule · POST /bookings
   *     R = 예약 탭 상태 · P = 오너 모드 [유저 화면으로 미리 보기] 상태 (같은 렌더러 공유)
   * ------------------------------------------------------------------ */
  function newUState() {
    return {
      view: 'shops', preview: false, city: '', cat: 'all', shops: null, loading: false, showMap: false,
      shop: null, sectionId: '', date: '', days: null, calMonth: '', schedLoading: false, time: '', party: 2, itemId: '', note: '',
      mine: null, msg: '', msgKind: 'ok', err: '', busy: false, delAsk: '',
      /* v386: 클룩 스타일 홈·상세 · v392: 관심(찜) 모아 보기 */
      sortBy: 'rec', photoIdx: 0, detailTab: 'options', calOpen: false, descOpen: false, acc: {}, favOnly: false
    };
  }
  var R = newUState();
  var P = newUState(); P.preview = true;
  function bookActive() {
    var st = ch3State();
    return !!(st && st.open && st.view === 'tabs' && st.tab === 'autoreserve' && !st.sheet);
  }
  function sectionListOf(shop) { return ((shop && shop.sections) || []).filter(function (x) { return x && x.enabled !== false; }); }
  function curSection(S) {
    var ss = sectionListOf(S.shop);
    for (var i = 0; i < ss.length; i++) if (ss[i].id === S.sectionId) return ss[i];
    return ss.length ? ss[0] : null;
  }
  function curItem(S) {
    var sec = curSection(S); if (!sec) return null;
    var its = sec.items || [];
    for (var i = 0; i < its.length; i++) if (its[i].id === S.itemId) return its[i];
    return null;
  }
  function countOpenMine(S) { var n = 0; if (S.mine) for (var i = 0; i < S.mine.length; i++) if (['requested', 'counter_proposed', 'approved'].indexOf(S.mine[i].status) >= 0) n++; return n; }
  function isOfficialShop(s) { return !!(s && (s.tier === 'pilot_1y' || s.tier === 'pilot_6m')); }
  function shopOfBooking(b) {
    if (!b) return null;
    return { name: b.shopName || '', lat: b.shopLat, lng: b.shopLng, mapUrl: b.shopMapUrl || '', localAddress: b.localAddress || '', address: b.shopAddress || '', landmark: b.shopLandmark || '' };
  }
  function uHtml(S) {
    var mineN = countOpenMine(S);
    var h = '';
    if (S.preview) {
      var sh = S.shop || {};
      h += '<div class="v381BookHead"><div><b>' + esc(sh.name || '가게') + '</b><small>유저 화면 미리 보기</small></div><button type="button" class="v381BtnSm" id="v381BkMineBtn" data-v381-bk="mine">내 예약' + (mineN ? ' ' + mineN : '') + '</button></div>';
    } else if (S.view === 'shops') {
      /* v385 35번: 예약 타이틀 · 도시 검색 · 지도 · 카테고리 칩 = 총 2줄 헤더 (uShopsHtml 안에서 그린다) */
    } else if (S.view === 'shop' && !S.preview) {
      /* v386: 상세는 풀와이드 사진 슬라이더가 맨 위 — 별도 머리글 없음 (← 뒤로가기 버튼은 사진 위 오버레이) */
    } else {
      h += '<div class="v381BookHead"><div><b>' + esc(S.shop ? S.shop.name : '예약') + '</b><small>' + (S.shop ? (S.shop.region || S.shop.city || '') : '예약') + '</small></div><button type="button" class="v381BtnSm" id="v381BkMineBtn" data-v381-bk="mine">내 예약' + (mineN ? ' ' + mineN : '') + '</button></div>';
    }
    if (S.msg) h += '<div class="v381Note' + (S.msgKind === 'err' ? ' err' : '') + '" id="v381BkMsg">' + esc(S.msg) + '</div>';
    /* v423 133: 예약 상세(진행 중·확정 예약)에는 이전 오류 배너를 띄우지 않는다 — 특히 「찾을 수 없어요」 빨간 배너 겹침 제거 */
    var hideErr423 = (S.view === 'mineDetail' && !!S.detailBk && String(S.err || '') === '찾을 수 없어요');
    if (S.err && !hideErr423) h += '<div class="v381Note err" id="v381BkErr">' + esc(S.err) + '</div>';
    if (S.needLogin) h += '<div class="v394LoginCta" id="v394LoginCta"><span>BeeChat 로그인 후 예약 요청과 홍보 글쓰기를 할 수 있어요</span><button type="button" class="v381BtnSm" data-v381-bk="loginGo">로그인하기</button></div>';
    if (S.view === 'mine') h += uMineHtml(S);
    else if (S.view === 'mineDetail' && S.detailBk) h += (window.jb394 && window.jb394.detailHtml ? window.jb394.detailHtml(S) : uMineHtml(S));
    else if (S.view === 'shop' && S.shop) h += uDetailHtml(S);
    else if (S.view === 'book' && S.shop) h += uBookHtml(S);
    else h += uShopsHtml(S);
    return h;
  }
  function uPaint(S) {
    if (S === P) {
      var body = el('v381OwnerBody');
      if (body) body.innerHTML = '<div class="v381BookRoot" data-v381-preview="1">' + uHtml(P) + '</div>';
      return true;
    }
    return paintBookTab();
  }
  function paintBookTab() {
    try {
      var main = el('ch3Main'); if (!main) return false;
      var st = ch3State(); if (!st || !st.open || st.view !== 'tabs' || st.tab !== 'autoreserve' || st.sheet) return false;
      var secH = OWNER_SECTOR.authed ? sectorBarHtml('user') : '';
      main.innerHTML = secH + '<div id="v381BookRoot" class="v381BookRoot' + (OWNER_SECTOR.authed ? ' v385HasSector' : '') + '">' + uHtml(R) + '</div>';
      main.setAttribute('data-v381-book', '1');
      ensureAutoFab(main);
      try { if (typeof window.v398EnhanceDetail === 'function') window.v398EnhanceDetail(); } catch (e398e) { }
      /* v386: 상세 사진 슬라이더 배지(갤러리 1/N) 동기화 */
      try { var sc = el('v381BkPhotos'); if (sc) onHeroScroll(sc); } catch (eSC) { }
      return true;
    } catch (e0) { return false; }
  }
  function uLoadShops(S, manual) {
    S.loading = true;
    var reqId = (S._shopsReq = (Number(S._shopsReq) || 0) + 1);   /* v388 62번: 늦게 온 예전 응답이 새 목록을 덮지 않게 */
    /* v393: 호텔 · 숙박 탭은 GET /shops?category=hotel 서버 분류를 그대로 받고, 나머지 탭은 도시만 물어본다 */
    var qcat = (S.cat === 'hotel') ? 'hotel' : '';
    try { S._catQ = qcat; } catch (eCQ) { }
    shopsList({ city: S.city, category: qcat }).then(function (r) {
      if (reqId !== S._shopsReq) return;
      S.loading = false;
      if (r && r.ok && Array.isArray(r.shops)) { S.shops = r.shops; S.err = ''; if (manual) { try { toast('가게 목록을 새로고침했어요'); } catch (eT0) { } } }
      else { if (S.shops === null) S.shops = []; S.err = apiErrText(r, '업체 목록을 불러오지 못했어요'); }
      try { S._shopsAt = Date.now(); } catch (eT) { }
      uPaint(S);
    }, function () {
      if (reqId !== S._shopsReq) return;
      S.loading = false; if (S.shops === null) S.shops = []; S.err = '업체 목록을 불러오지 못했어요'; uPaint(S);
    });
  }
  function uLoadMine(S) {
    S.mine = S.mine === null ? null : S.mine;
    mineBookings({ limit: 30 }).then(function (r) {
      if (r && r.ok && Array.isArray(r.items)) { S.mine = r.items; S.err = ''; }
      else { if (S.mine === null) S.mine = []; if (S.view !== 'mineDetail') S.err = apiErrText(r, '예약을 불러오지 못했어요'); }
      uPaint(S);
    }, function () { if (S.mine === null) S.mine = []; if (S.view !== 'mineDetail') S.err = '예약을 불러오지 못했어요'; uPaint(S); });
  }
  function uLoadSchedule(S) {
    if (!S.shop) return;
    var from = todayStr(), to = addDaysStr(from, 30);
    S.schedLoading = true;
    getSchedule(S.shop.shopId, S.sectionId || '', from, to).then(function (r) {
      S.schedLoading = false;
      if (r && r.ok && Array.isArray(r.days)) {
        var map = {};
        for (var i = 0; i < r.days.length; i++) map[r.days[i].date] = r.days[i].slots || [];
        /* v418 ④(138번): 가게 상세 첫 진입 날짜는 기본 미선택(OFF) — 날짜를 눌러야 시간표·예약 버튼이 펼쳐진다
           (v386: 상세에서 이미 고른 날짜가 있으면 그대로 유지) */
        var keep = (S.date && validDate(S.date)) ? S.date : '';
        S.days = map; S.date = keep; S.calMonth = (keep || from).slice(0, 7) + '-01'; S.err = '';
        if (S.view !== 'shop') S.time = '';
      } else { S.days = {}; S.err = apiErrText(r, '시간표를 불러오지 못했어요'); }
      uPaint(S);
    }, function () { S.schedLoading = false; S.days = {}; S.err = '시간표를 불러오지 못했어요'; uPaint(S); });
  }
  /* ------------------------------------------------------------------ *
   *  v386: 예약 홈 · 상세 — 클룩 스타일 UI (modules/v386-booking-ui.js)
   * ------------------------------------------------------------------ */
  function CTX386(S) {
    var bb = B385();
    return {
      S: S, esc: esc, money: money, comma: comma,
      isOfficial: isOfficialShop, catLabel: function (c) { return catLabelOf(c); },
      minPrice: function (s) { return bb ? bb.minPriceOf(s) : null; },
      thumb: function (s) { var th0 = bb ? bb.thumbOf(s) : ''; try { if (typeof window.v398ResolveMediaUrl === 'function') return window.v398ResolveMediaUrl(th0); } catch (eTh398) { } return th0; },
      withLocal: function (s) { return bb ? bb.withLocalShop(s) : s; },
      promoBanner: function (t, p) { return bb ? bb.promoBannerHtml(t, p) : ''; },
      renderBlocks: function (b) { return bb ? bb.renderBlocks(b) : ''; },
      blockText: function (b) { return bb ? bb.blockTextJoin(b, 2000) : ''; },
      fair: function (o) { if (!bb) return null; var r = bb.checkPrice(o); return { level: r.level, text: bb.fairText(r), source: r.source || 'none' }; },
      distKm: function (s) { var me = myLoc(); if (!me || !s || s.lat == null || s.lng == null) return null; return distanceKm(me, { lat: Number(s.lat), lng: Number(s.lng) }); },
      isFav: function (id) { var u = UI386(); return u ? u.isFav(id) : false; },
      isMyShop: isMyShopId,
      isOwner: function () { return !!OWNER_SECTOR.authed; },
      today: function () { return todayStr(); },
      addDays: function (d, n) { return addDaysStr(d, n); },
      mapPanel: uMapPanelHtml
    };
  }
  function UI386() { try { return window.jb386Booking || null; } catch (e) { return null; } }
  function uShopsHtml(S) {
    var u = UI386();
    if (u && u.homeHtml) {
      /* v386: 카테고리는 글씨 탭만 · 최근 본 가게 · 추천/주변/인기 + 2열 사진 카드 */
      try { return u.homeHtml(S, CTX386(S)); } catch (e0) { }
    }
    return uShopsHtmlOld(S);
  }
  function uShopsHtmlOld(S) {
    var mineN = countOpenMine(S);
    var h = '<div class="v385BkTop" id="v385BkTop">' +
      '<input type="text" id="v381BkCity" class="v381Input v385BkCity" placeholder="도시·가게 검색" value="' + esc(S.city) + '" enterkeyhint="search">' +
      '<button type="button" class="v381BtnSm v385BkMapBtn" id="v381BkMapBtn" data-v381-bk="toggleMap">지도</button>' +
      '<button type="button" class="v381BtnSm v385BkMineBtn" id="v381BkMineBtn" data-v381-bk="mine">내 예약</button></div>';
    if (S.shops === null) h += '<div class="v381Empty">업체를 불러오는 중…</div>';
    else if (!S.shops.length) h += '<div class="v381EmptyBox" id="v381BkEmpty"><b>아직 등록된 업체가 없어요</b></div>';
    else {
      h += '<div class="v381ShopList v385ShopList" id="v381BkShops">';
      for (var i = 0; i < S.shops.length; i++) {
        var s = S.shops[i];
        h += '<div class="v381ShopCard v385ShopCard" data-v381-bk="pickShop" data-shop="' + esc(s.shopId) + '" role="button" tabindex="0"><div class="v385ShopInfo"><div class="v385ShopName"><b>' + esc(s.name) + '</b></div><small class="v385ShopMeta">' + esc((catLabelOf(s) || '') + (s.region ? ' · ' + s.region : '')) + '</small></div></div>';
      }
      h += '</div>';
    }
    return h;
  }
  function uMapPanelHtml(S) {
    var h = '<div class="v381MapPanel" id="v381MapPanel"><b>내 주변 업체 지도</b><small>무료 구글 지도 링크로 열려요</small>';
    var list = S.shops || [];
    if (!list.length) return h + '<div class="v381Empty">표시할 업체가 없어요</div></div>';
    for (var i = 0; i < list.length; i++) {
      var s = list[i]; var dist = distLabel(s);
      h += '<div class="v381MapRow"><b>' + esc(s.name) + '</b>' + (dist ? '<span>내 위치에서 ' + esc(dist) + '</span>' : '') + '<button type="button" class="v381BtnXs" data-v381-bk="mapOpen" data-shop="' + esc(s.shopId) + '">지도 열기</button></div>';
    }
    h += '</div>';
    return h;
  }
  function uDetailHtml(S) {
    var u = UI386();
    if (u && u.detailHtml) {
      /* v386: 클룩 상세 — 풀와이드 슬라이더 · 섹션 탭바 · 가로 옵션 카드 · 하단 고정 CTA */
      try { return u.detailHtml(S, CTX386(S)); } catch (e0) { }
    }
    var s = S.shop || {};
    var h = '<button type="button" class="v381BtnXs" data-v381-bk="backShops">← 업체 목록</button>';
    h += '<div class="v381ShopCard on"><div class="v381ShopTop"><b>' + esc(s.name || '') + '</b></div>';
    h += '<small>' + esc((catLabelOf(s) || '') + (s.region ? ' · ' + s.region : '')) + '</small></div>';
    h += '<button type="button" class="v381BtnPri" id="v381BkStartBook" data-v381-bk="startBook">예약하기</button>';
    return h;
  }
  function uBookHtml(S) {
    var s = S.shop || {};
    var secs = sectionListOf(s);
    var sec = curSection(S); if (sec) S.sectionId = sec.id;
    var items = sec ? (sec.items || []) : [];
    var h = '<button type="button" class="v381BtnXs" data-v381-bk="backDetail">← 가게 정보</button>';
    h += '<div class="v381SecTtl" style="margin-top:6px"><b>' + esc(s.name || '') + '</b><span>' + esc(s.region || '') + '</span></div>';
    if (secs.length) {
      h += '<div class="v381ChipRow" id="v381BkSections">';
      for (var i = 0; i < secs.length; i++) h += '<button type="button" class="v381SecChip' + (sec && sec.id === secs[i].id ? ' on' : '') + '" data-v381-bk="uSection" data-id="' + esc(secs[i].id) + '">' + esc(secs[i].name || '') + '</button>';
      h += '</div>';
    }
    /* 달력 */
    var cm = S.calMonth || (todayStr().slice(0, 7) + '-01');
    var first = parseYmd(cm); var y = first.getFullYear(), m = first.getMonth();
    var firstWd = new Date(y, m, 1).getDay(); var dim = new Date(y, m + 1, 0).getDate();
    var t0 = todayStr(), tMax = addDaysStr(t0, 30);
    h += '<div class="v381Cal" id="v381BkCal"><div class="v381CalHead"><button type="button" class="v381BtnXs" data-v381-bk="uCalPrev" aria-label="이전 달">◀</button><b>' + y + '년 ' + (m + 1) + '월</b><button type="button" class="v381BtnXs" data-v381-bk="uCalNext" aria-label="다음 달">▶</button></div><div class="v381CalGrid">';
    for (var w = 0; w < 7; w++) h += '<span class="v381CalWd">' + WD[w] + '</span>';
    for (var b = 0; b < firstWd; b++) h += '<span class="v381CalBlank"></span>';
    for (var d = 1; d <= dim; d++) {
      var ds = y + '-' + pad2(m + 1) + '-' + pad2(d);
      var slots = (S.days && S.days[ds]) || [];
      var has = false, avail = false;
      for (var q = 0; q < slots.length; q++) { if (slots[q] && slots[q].open !== false && !slots[q].full) { has = true; if ((Number(slots[q].remaining) || 0) >= S.party) avail = true; } }
      var off = ds < t0 || ds > tMax;
      h += '<button type="button" class="v381CalDay' + (ds === S.date ? ' on' : '') + (has ? ' has' : '') + (avail ? ' avail' : '') + '" data-v381-bk="uDay" data-day="' + ds + '"' + (off ? ' disabled' : '') + '>' + d + '</button>';
    }
    h += '</div></div>';
    /* 시간 칩 */
    var daySlots = (S.days && S.days[S.date]) || [];
    var adB = false; try { if (typeof window.v398AllDayOn === 'function') adB = !!window.v398AllDayOn(s, sec); } catch (eAD9) { }
    h += '<div class="v381SecTtl"><b>' + esc(S.date ? fmtSlotDate(S.date) : '날짜 선택') + (adB ? ' · 하루 종일' : ' 시간') + '</b><span>' + (adB ? '시간/인원 제한 없음' : '잔여 자리 기준') + '</span></div>';
    if (adB) h += '<div class="v398AllDayNote" id="v398AllDayNoteB">하루 종일 예약 가능 · 시간/인원 제한 없음</div>';
    h += '<div class="v381Slots" id="v381BkSlots">';
    if (S.schedLoading) h += '<div class="v381Empty" style="grid-column:1/-1">시간표를 불러오는 중…</div>';
    else if (!daySlots.length) h += '<div class="v381Empty" style="grid-column:1/-1">이 날은 예약 가능한 시간이 없어요</div>';
    else {
      for (var j = 0; j < daySlots.length; j++) {
        var sl = daySlots[j];
        var isFull = !!sl.full, closed = sl.open === false, rem = Number(sl.remaining) || 0;
        var can = !closed && !isFull && rem >= S.party;
        var sub = closed ? '마감' : (isFull ? '예약 마감(Full)' : (rem <= 0 ? '만석' : ('잔여 ' + rem)));
        h += '<button type="button" class="v381SlotBtn' + (S.time === sl.time ? ' on' : '') + (isFull ? ' v394SlotFull' : '') + '" data-v381-bk="uSlot" data-time="' + esc(sl.time) + '" data-full="' + (isFull ? '1' : '0') + '"' + (can ? '' : ' disabled') + '>' + esc(sl.time) + '<small>' + sub + '</small></button>';
      }
    }
    h += '</div>';
    /* 인원 */
    h += '<div class="v381PartyRow"><span>인원</span><button type="button" data-v381-bk="uPartyMinus" aria-label="인원 줄이기">-</button><b id="v381BkParty">' + S.party + '명</b><button type="button" data-v381-bk="uPartyPlus" aria-label="인원 늘리기">+</button><span class="v381PartyHint">최대 50명</span></div>';
    /* 품목 */
    if (items.length) {
      h += '<div class="v381SecTtl"><b>' + esc(sec.name || '') + ' 품목</b><span>' + items.length + '개 · 금액은 인원수 기준</span></div><div class="v381ItemPick" id="v381BkItems">';
      for (var k = 0; k < items.length; k++) {
        var it = items[k];
        var itP = it.quoteOnly ? '상담 후 견적' : (itemHasDiscount(it)
          ? '<span class="v397DiscWrap" data-disc-applied="1"><s class="v397Orig">' + esc(money(it.price, it.currency)) + '</s> <b class="v397SaleAmt">' + esc(money(it.salePrice, it.currency)) + '</b>' + (Number(it.discountPct) > 0 ? ' <em class="v397DiscBadge">' + Math.round(Number(it.discountPct)) + '% 할인</em>' : '') + '</span>'
          : esc(money(it.price, it.currency)));
        h += '<button type="button" class="v381ItemPickCard' + (S.itemId === it.id ? ' on' : '') + '" data-v381-bk="uItem" data-id="' + esc(it.id) + '">'
          + '<b>' + esc(it.name) + '</b><small>' + esc(String(it.durationMin || 0)) + '분 · ' + itP + '</small>'
          + (it.description ? '<span>' + esc(it.description) + '</span>' : '') + '</button>';
      }
      h += '</div>';
    } else if (sec) {
      h += '<div class="v381Empty">이 섹션은 품목이 없어요 — 시간만 고르고 예약하면 사장님이 금액을 안내해요</div>';
    }
    /* 종료 시간 · 최종 금액 */
    var itSel = curItem(S);
    var endT = (S.time && itSel && itSel.durationMin) ? addMinutes(S.time, itSel.durationMin) : '';
    h += '<div class="v381TotalBox" id="v381BkTotal">';
    if (S.time) h += '<div class="v381TotalLine" id="v381BkEndTime"><b>' + esc(S.time) + ' 시작</b>' + (itSel && itSel.durationMin ? (' · ' + esc(String(itSel.durationMin)) + '분 → <b>' + esc(endT) + ' 종료</b>') : '') + '</div>';
    if (itSel) {
      if (itSel.quoteOnly) h += '<div class="v381TotalLine">금액 · <b>상담 후 견적</b></div>';
      else {
        var itDis0 = itemHasDiscount(itSel);
        var effP = itemSalePrice(itSel);
        var subT = effP * S.party;
        if (itDis0) {
          var origT0 = (Number(itSel.price) || 0) * S.party;
          h += '<div class="v381TotalLine v397DiscLine" data-disc-applied="1"><s class="v397Orig">' + esc(money(itSel.price, itSel.currency)) + ' × ' + S.party + '명 = ' + esc(money(origT0, itSel.currency)) + '</s> <b class="v397SaleAmt">' + esc(money(effP, itSel.currency)) + ' × ' + S.party + '명 = ' + esc(money(subT, itSel.currency)) + '</b> <em class="v397DiscBadge">' + Math.round(Number(itSel.discountPct) || 0) + '% 할인</em></div>';
        } else {
          h += '<div class="v381TotalLine">' + esc(money(itSel.price, itSel.currency)) + ' × ' + S.party + '명 = <b>' + esc(money(subT, itSel.currency)) + '</b></div>';
        }
        h += '<div class="v381TotalSub">원화 약 환산 · 약 ₩' + comma(krwApprox(subT, itSel.currency)) + ' (환율은 약값)</div>';
        var pd0 = promoDiscountOf(s);
        var pct = (pd0.on && pd0.pct > 0 && isPremium()) ? pd0.pct : 0;
        if (pct > 0) {
          var disc = Math.round(subT * (100 - pct) / 100);
          h += '<div class="v381TotalDisc"><s class="v394Orig">' + esc(money(subT, itSel.currency)) + '</s> → 프리미엄 할인가 (-' + pct + '%) · <b>' + esc(money(disc, itSel.currency)) + '</b> · 약 ₩' + comma(krwApprox(disc, itSel.currency)) + '</div>';
        } else if (pd0.on && pd0.text) h += '<div class="v381TotalSub">프리미엄 회원 전용 할인권 · ' + esc(pd0.text) + '</div>';
      }
      /* v385 31번: 안심 가격 체크 — 같은 도시·품목 지역 평균가 비교(조용한 안내) */
      if (!itSel.quoteOnly && Number(itSel.price) > 0) {
        var bbF = B385();
        if (bbF) {
          var chkF = bbF.checkPrice({ city: s.region || s.city || '', item: itSel.name || '', currency: itSel.currency || 'THB', amount: Number(itSel.price) || 0 });
          h += '<div class="v385FairLine' + (chkF.level === 'high' ? ' high' : '') + '" id="v381BkFair" data-level="' + chkF.level + '" data-v385-fair="' + esc(chkF.source || 'none') + '">' + esc(bbF.fairText(chkF)) + '</div>';
        }
      }
    } else if (items.length) h += '<div class="v381TotalLine">품목을 고르면 최종 금액이 나와요</div>';
    h += '<div class="v381PayNote">현장 결제 · 지금 결제 없음</div></div>';
    if (s.cancelPolicy) h += '<div class="v381BkNote">취소 · ' + esc(s.cancelPolicy) + '</div>';
    if (s.noShowNotice) h += '<div class="v381BkNote">노쇼 · ' + esc(s.noShowNotice) + '</div>';
    if (Number(s.avgReplyMinutes) > 0) h += '<div class="v381BkNote">평균 답장 시간 · 보통 ' + esc(String(s.avgReplyMinutes)) + '분 내</div>';
    h += '<label class="v381Fld"><span>요청 메모 (선택)</span><input type="text" id="v381BkMemo" maxlength="200" value="' + esc(S.note) + '" placeholder="예: 아이 동반 · 가능하면 조용한 자리"></label>';
    h += '<button type="button" class="v381BtnPri" id="v381BkSubmit" data-v381-bk="uSubmit">' + (S.busy ? '보내는 중…' : '예약하기') + '</button>';
    h += '<div class="v381BkNote">예약하기를 누르면 내 디지털 명함과 예약 요청 카드가 사장님께 자동으로 가고, 친구 추가 없이 1:1 예약 대화방이 열려요</div>';
    return h;
  }
  function uMineHtml(S) {
    try { if (window.jb394 && typeof window.jb394.mineHtml === 'function') return window.jb394.mineHtml(S); } catch (e394M) { }
    var h = '<div class="v381MineHead"><button type="button" class="v381BtnXs" data-v381-bk="backShops">← 업체 목록</button><b>내 예약</b><button type="button" class="v381BtnXs" data-v381-bk="refreshMine" style="margin-left:auto">새로고침</button></div>';
    if (S.mine === null) return h + '<div class="v381Empty">예약을 불러오는 중…</div>';
    /* v389 66-6: 삭제한(숨긴) 예약은 내 예약 목록에서 뺀다 */
    var hidM = hiddenBookingMap();
    var mineShow = []; for (var mi = 0; mi < S.mine.length; mi++) { if (S.mine[mi] && !hidM[String(S.mine[mi].bookingId)]) mineShow.push(S.mine[mi]); }
    if (!mineShow.length) return h + '<div class="v381Empty">아직 예약이 없어요</div>';
    h += '<div class="v381MineList" id="v381BkMineList">';
    for (var i = 0; i < mineShow.length; i++) {
      var b = mineShow[i];
      h += '<div class="v381MineItem" data-bk="' + esc(b.bookingId) + '">'
        + '<div class="v381BkTop"><b>' + esc(b.shopName || '') + '</b><span class="v381Status st-' + esc(b.status) + '">' + esc(STATUS_LAB[b.status] || b.status) + '</span></div>'
        + '<div class="v381BkNote">' + (b.bookingNo ? esc(b.bookingNo) + ' · ' : '') + esc(b.date) + ' ' + esc(t398(b.time)) + (b.endTime && b.endTime !== b.time ? ' ~ ' + esc(t398(b.endTime)) : '') + ' · ' + esc(String(b.partySize)) + '명</div>'
        + (b.sectionName || b.itemName ? '<div class="v381BkNote">' + esc(b.sectionName || '') + (b.itemName ? ' · ' + esc(b.itemName) : '') + ' · ' + esc(String(b.durationMin || 0)) + '분</div>' : '')
        + '<div class="v381BkNote v397PriceLine" data-disc-applied="' + (discAppliedOf(b) ? '1' : '0') + '">' + (b.quoteOnly ? '상담 후 견적' : ('최종 금액 ' + discPriceHtml(b))) + ' · 현장 결제</div>'
        + (b.memo ? '<div class="v381BkNote">요청 메모: ' + esc(b.memo) + '</div>' : '')
        + (b.proposedTime ? '<div class="v381CardLine">다른 시간 제안: ' + esc(b.proposedDate) + ' ' + esc(b.proposedTime) + (b.proposedNote ? ' · ' + esc(b.proposedNote) : '') + '</div>' : '');
      if (b.status === 'approved') {
        /* v426 163: 주소 복사 · 길찾기 · 택시(국가별 앱 바텀시트) 아이콘 버튼 한 줄 — 보이는 글자는 아이콘만, 라벨은 title/aria-label 유지 */
        h += '<div class="v381Row3 v393IconRow"><button type="button" class="v381BtnXs v393IcoBtn" data-v381-bk="copyAddr" data-bk="' + esc(b.bookingId) + '" title="현지어 주소 복사" aria-label="현지어 주소 복사">현지어 주소 복사</button><button type="button" class="v381BtnXs v393IcoBtn" data-v381-bk="mapOpen" data-bk="' + esc(b.bookingId) + '" title="길찾기" aria-label="길찾기">길찾기</button><button type="button" class="v381BtnXs v393IcoBtn" data-v381-bk="taxiSheet" data-bk="' + esc(b.bookingId) + '" title="택시 부르기" aria-label="택시 부르기">택시 부르기</button></div>';
      }
      h += '<div class="v381RowBtns">'
        + (b.roomId ? '<button type="button" class="v381BtnSm msg" data-v381-bk="openRoom" data-room="' + esc(b.roomId) + '">' + (b.status === 'approved' ? '확정 카드 · 1:1 대화' : '1:1 예약 대화') + '</button>' : '')
        + (['requested', 'counter_proposed', 'approved'].indexOf(b.status) >= 0 ? '<button type="button" class="v381BtnSm rej" data-v381-bk="uCancel" data-id="' + esc(b.bookingId) + '">예약 취소</button>' : '')
        /* v389 66-6: 거절됨/취소됨/완료됨 카드 삭제 버튼 */
        + (['rejected', 'cancelled', 'completed'].indexOf(b.status) >= 0 ? '<button type="button" class="v381BtnSm v389MineDel" data-v381-bk="uDelAsk" data-id="' + esc(b.bookingId) + '">삭제</button>' : '')
        + '</div>'
        + (S.delAsk === b.bookingId ? '<div class="v389DelBox" id="v389DelBox"><span class="v389DelTxt">이 예약을 목록에서 삭제할까요?</span><div class="v381RowBtns"><button type="button" class="v381BtnSm rej" data-v381-bk="uDelYes" data-id="' + esc(b.bookingId) + '">삭제</button><button type="button" class="v381BtnSm" data-v381-bk="uDelNo">취소</button></div></div>' : '')
        + '</div>';
    }
    h += '</div>';
    return h;
  }
  function bookErrText(r) {
    if (!r) return '예약 요청을 보내지 못했어요';
    if (r.status === 401 || r.error === 'unauthorized') return 'BeeChat 로그인이 필요해요';
    if (r.error === 'slot_full') return '그 시간은 정원이 찼어요. 다른 시간을 골라 주세요.';
    if (r.error === 'slot_closed') return '마감된 시간이에요. 다른 시간을 골라 주세요.';
    if (r.error === 'section_closed') return '지금은 이 섹션 예약을 받지 않아요. 다른 섹션을 골라 주세요.';
    if (r.error === 'conflict' && r.detail === 'duplicate_request') return '이미 같은 시간에 신청한 예약이 있어요.';
    if (r.error === 'shop_unavailable') return '지금은 예약을 받지 않는 업체예요.';
    if (r.error === 'rate_limited') return '예약 요청이 많아요. 잠시 후 다시 시도해 주세요.';
    if (r.error === 'not_found') return '업체를 찾을 수 없어요.';
    if (r.error === 'bad_fields') {
      var f = r.field || r.detail || '';
      if (f === 'itemId') return '품목을 골라 주세요.';
      if (f === 'time') return '시간을 골라 주세요.';
      if (f === 'date') return '날짜를 골라 주세요.';
      if (f === 'partySize') return '인원은 1~50명까지예요.';
      return '예약 내용을 다시 확인해 주세요.';
    }
    return '예약 요청을 보내지 못했어요.';
  }
  function syncUInputs(S) {
    if (S === R) {
      var c = el('v381BkCity'); if (c) S.city = String(c.value || '');
      var m = el('v381BkMemo'); if (m) S.note = String(m.value || '').slice(0, 200);
    } else {
      var m2 = el('v381BkMemo'); if (m2) S.note = String(m2.value || '').slice(0, 200);
    }
  }
  function uResetDetail(S) {
    S.photoIdx = 0; S.detailTab = 'options'; S.calOpen = false; S.descOpen = false; S.acc = {};
  }
  function uPickDefaultOption(S) {
    try {
      var u = UI386(); var opts = (u && u.optionsOf) ? u.optionsOf(S.shop) : [];
      if (!opts.length) { S.itemId = ''; return; }
      var found = false; for (var i = 0; i < opts.length; i++) if (opts[i].it.id === S.itemId) { found = true; S.sectionId = opts[i].sec.id; break; }
      if (!found) { S.itemId = opts[0].it.id; S.sectionId = opts[0].sec.id; }
    } catch (e) { }
  }
  function uOpenShop(S, shopId) {
    var s = null;
    if (S.shops) for (var i = 0; i < S.shops.length; i++) if (S.shops[i].shopId === shopId) s = S.shops[i];
    var bb0 = B385();
    S.itemId = ''; S.date = ''; S.time = ''; S.days = null; uResetDetail(S);
    if (s) {
      s = bb0 ? bb0.withLocalShop(s) : s; if (bb0) { try { bb0.seedFromShop(s); } catch (eS0) { } }
      S.shop = s; S.view = 'shop'; S.msg = ''; S.err = '';
      try { var u0 = UI386(); if (u0 && !S.preview) u0.recentRecord(s, CTX386(S)); } catch (eRU) { }
      if (s.sections && s.sections.length) { uPickDefaultOption(S); S.sectionId = S.sectionId || s.sections[0].id; S.schedLoading = true; }
      uPaint(S);
      if (s.sections && s.sections.length) uLoadSchedule(S);
    }
    shopGet(shopId).then(function (r) {
      var bbs = B385();
      var got = (r && r.ok && r.shop) ? (bbs ? bbs.withLocalShop(r.shop) : r.shop) : null;
      if (got && bbs) { try { bbs.seedFromShop(got); } catch (eS1) { } }
      if (got && S.shop && S.shop.shopId === shopId) {
        if (s && s.ownerUid && !got.ownerUid) got.ownerUid = s.ownerUid;
        S.shop = got; var hadSec = (got.sections && got.sections.length);
        try { var u1 = UI386(); if (u1 && !S.preview) u1.recentRecord(got, CTX386(S)); } catch (eRU1) { }
        uPickDefaultOption(S); uPaint(S);
        if (hadSec && (!S.days || S.schedLoading)) { S.sectionId = S.sectionId || got.sections[0].id; if (!S.days) uLoadSchedule(S); }
      } else if (got && !S.shop) {
        S.shop = got; S.view = 'shop'; uResetDetail(S); uPickDefaultOption(S);
        try { var u2 = UI386(); if (u2 && !S.preview) u2.recentRecord(got, CTX386(S)); } catch (eRU2) { }
        uPaint(S);
        if (got.sections && got.sections.length) uLoadSchedule(S);
      } else if (!s) { S.err = apiErrText(r, '업체 정보를 불러오지 못했어요'); uPaint(S); }
    }, function () { });
  }
  function uStartBooking(S) {
    if (!S.shop) return;
    if (!S.preview && isMyShopId(S.shop.shopId)) { S.err = '내 가게는 예약할 수 없어요 · 내 가게 관리에서 수정해 주세요'; uPaint(S); return; }
    S.view = 'book'; S.msg = ''; S.err = ''; S.time = '';
    var secs = sectionListOf(S.shop);
    S.calMonth = (S.date && validDate(S.date) ? S.date : todayStr()).slice(0, 7) + '-01';
    if (!S.sectionId) S.sectionId = secs.length ? secs[0].id : '';
    if (S.shop.sections && S.shop.sections.length && !S.days) { S.schedLoading = true; uPaint(S); uLoadSchedule(S); return; }
    uPaint(S);
  }
  function uSubmit(S) {
    if (S.busy) return;
    var s = S.shop; if (!s) return;
    if (!S.preview && isMyShopId(s.shopId)) { S.err = '내 가게는 예약할 수 없어요'; uPaint(S); return; }
    syncUInputs(S);
    S.err = ''; S.msg = '';
    if (!S.preview && !isLive()) { S.needLogin = true; S.err = '예약을 보내려면 BeeChat 로그인이 필요해요'; S.msgKind = 'err'; uPaint(S); return; }
    S.needLogin = false;
    var sec = curSection(S), it = curItem(S);
    var items = sec ? (sec.items || []) : [];
    /* v398 94번: 하루 종일 · 시간/인원 제한 없음 — time 'ALL_DAY' 전송 · 휴무일은 차단 */
    var allDay398 = false;
    try { if (typeof window.v398AllDayOn === 'function') allDay398 = !!window.v398AllDayOn(s, sec); } catch (eAD1) { }
    if (!S.date || !validDate(S.date)) { S.err = '날짜를 골라 주세요'; uPaint(S); return; }
    if (allDay398) {
      var closed398 = false; try { if (typeof window.v398IsClosedDate === 'function') closed398 = !!window.v398IsClosedDate(s, S.date); } catch (eAD2) { }
      if (closed398) { S.err = '이 날은 휴무예요 · 다른 날짜를 골라 주세요'; uPaint(S); return; }
      S.time = 'ALL_DAY';
    }
    if (!S.time) { S.err = '시간을 골라 주세요'; uPaint(S); return; }
    if (items.length && !it) { S.err = '품목을 골라 주세요'; uPaint(S); return; }
    var endTime = allDay398 ? 'ALL_DAY' : ((it && it.durationMin) ? addMinutes(S.time, it.durationMin) : S.time);
    var unitPrice = (it && !it.quoteOnly) ? itemSalePrice(it) : 0;
    var payload = {
      shopId: s.shopId, sectionId: sec ? sec.id : (S.sectionId || ''), sectionName: sec ? (sec.name || '') : '',
      date: S.date, time: S.time, partySize: S.party,
      itemId: it ? it.id : '', itemName: it ? (it.name || '') : '', durationMin: it ? (Number(it.durationMin) || 0) : 0,
      unitPrice: unitPrice, currency: it ? (it.currency || 'THB') : 'THB', quoteOnly: it ? !!it.quoteOnly : false,
      totalPrice: it ? (it.quoteOnly ? 0 : unitPrice * S.party) : 0,
      endTime: endTime, memo: S.note || '', userCard: myUserCard()
    };
    S.busy = true; uPaint(S);
    createBooking(payload).then(function (r) {
      S.busy = false;
      if (r && r.ok && r.booking) {
        var b = r.booking;
        S.msg = '예약 요청을 보냈어요 · ' + (b.date || S.date) + ' ' + t398(b.time || S.time) + (b.endTime && b.endTime !== b.time ? ' ~ ' + t398(b.endTime) : '') + ' · 1:1 예약 대화방이 열렸어요';
        S.msgKind = 'ok'; S.err = ''; S.time = ''; S.note = ''; S.view = 'mine'; S.detailBk = null; S.v394MineTab = 'upcoming';
        toast('예약 요청을 보냈어요 · 1:1 예약 대화방이 열렸어요'); b385Haptic(25);
        uLoadMine(S);
        if (r.roomId) openRoom(r.roomId);
      } else {
        S.msg = ''; S.msgKind = 'err'; S.err = bookErrText(r); uPaint(S);
      }
    }, function () { S.busy = false; S.err = '예약 요청을 보내지 못했어요'; uPaint(S); });
  }
  function uCancelBooking(S, id) {
    bookingAction(id, 'cancel', {}).then(function (r) {
      if (r && r.ok) { S.msg = '예약을 취소했어요'; S.msgKind = 'ok'; S.err = ''; S.v394CancelBlocked = null; S.needLogin = false; toast('예약을 취소했어요'); b385Haptic(20); }
      else if (r && (r.error === 'cancel_blocked' || (r.data && r.data.error === 'cancel_blocked'))) {
        /* v394 워커 v79: 취소 마감 경과 · 취소 불가 → 예약 상태 유지 + 유저 안내 + 1:1 방에 시스템 메시지 */
        var cd = r.data || {};
        var cmsg = String(cd.message || r.message || '').trim();
        if (!cmsg) cmsg = (cd.reason === 'no_refund')
          ? '이 예약은 취소·환불이 불가한 예약이에요. 예약 노쇼 시 불이익을 당할 수 있습니다. 가게에 취소 시도 알림이 전달됐습니다.'
          : '취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다. 가게에 취소 시도 알림이 전달됐습니다.';
        if (cd.canRequest === true) cmsg = '부분 취소 구간이라 사장님 확인이 필요해요 · ' + cmsg;
        S.msg = ''; S.msgKind = 'err'; S.err = '';
        S.v394CancelBlocked = { id: String(id || ''), reason: String(cd.reason || ''), message: cmsg, notified: !!cd.notified, roomId: String(cd.roomId || ''), at: nowMs(), canRequest: cd.canRequest === true, requestAction: String(cd.requestAction || (cd.canRequest === true ? 'cancel_request' : '')) };
        try { toast(cmsg); } catch (eCB) { }
        b385Haptic(35);
      }
      else { S.msg = ''; S.msgKind = 'err'; S.err = (r && r.error === 'conflict') ? '이미 처리된 예약이에요' : apiErrText(r, '예약을 취소하지 못했어요'); }
      uLoadMine(S);
    }, function () { S.err = '예약을 취소하지 못했어요'; uPaint(S); });
  }
  /* v406 (워커 v90): 부분 취소 구간 — 취소 요청(cancel_request) 보내기 · 사장님 확인 후 취소 확정 */
  function uRequestCancelBooking(S, id) {
    bookingAction(id, 'cancel_request', {}).then(function (r) {
      if (r && r.ok) {
        S.msg = '취소 요청을 보냈어요 · 사장님 확인 후 취소가 확정돼요'; S.msgKind = 'ok'; S.err = ''; S.v394CancelBlocked = null; S.needLogin = false;
        toast('취소 요청을 보냈어요 · 사장님 확인 후 취소가 확정돼요'); b385Haptic(20);
      } else if (r && (r.error === 'cancel_blocked' || (r.data && r.data.error === 'cancel_blocked'))) {
        var cd = r.data || {};
        var cmsg = String(cd.message || r.message || '취소할 수 없는 예약이에요');
        S.msg = ''; S.msgKind = 'err'; S.err = '';
        S.v394CancelBlocked = { id: String(id || ''), reason: String(cd.reason || ''), message: cmsg, notified: !!cd.notified, roomId: String(cd.roomId || ''), at: nowMs(), canRequest: false, requestAction: '' };
        try { toast(cmsg); } catch (eCB2) { }
        b385Haptic(35);
      } else {
        S.msg = ''; S.msgKind = 'err';
        var er = (r && r.error) || '';
        if (er === 'conflict') S.err = (r && r.detail === 'already_requested') ? '이미 취소 요청을 보냈어요 · 사장님 확인을 기다려 주세요' : '이미 처리된 예약이에요';
        else if (er === 'forbidden') S.err = '사장님 계정에서는 바로 취소할 수 있어요';
        else S.err = apiErrText(r, '취소 요청을 보내지 못했어요');
      }
      uLoadMine(S);
    }, function () { S.err = '취소 요청을 보내지 못했어요'; uPaint(S); });
  }
  function activeUState() {
    try { if (O.step === 'preview' && el('v381OwnerModal') && !el('v381OwnerModal').hidden) return P; } catch (e0) { }
    return R;
  }
  function shopFromNode(S, node) {
    var sid = node.getAttribute('data-shop') || '';
    if (sid && S && S.shops) for (var i = 0; i < S.shops.length; i++) if (S.shops[i].shopId === sid) return S.shops[i];
    if (S && S.shop && (!sid || S.shop.shopId === sid)) return S.shop;
    var bkId = node.getAttribute('data-bk') || '';
    if (bkId && S && S.mine) for (var j = 0; j < S.mine.length; j++) if (S.mine[j].bookingId === bkId) return shopOfBooking(S.mine[j]);
    var roomBk = node.getAttribute('data-room') || '';
    if (roomBk && RM && RM.booking && RM.booking.roomId === roomBk) return shopOfBooking(RM.booking);
    return null;
  }
  /* ---- v386 상세 보조: 사진 슬라이더 배지 · 위치 시트 · 가게 디지털 명함 시트 ---- */
  function onHeroScroll(sc) {
    try {
      var sc2 = sc || el('v381BkPhotos'); if (!sc2) return;
      var track = qs('#v386HeroTrack', sc2); if (!track) return;
      /* v391: 크로스페이드 슬라이더 — 가로 스크롤 대신 지금 .on 인 슬라이드를 현재 사진으로 읽는다 */
      var slides = qsa('.v386HeroSlide', track);
      var n = slides.length || 1;
      var idx = 0;
      for (var hi = 0; hi < slides.length; hi++) { if (slides[hi].classList && slides[hi].classList.contains('on')) { idx = hi; break; } }
      if (!slides.length || !slides[idx] || !slides[idx].classList.contains('on')) idx = Number(sc2.getAttribute('data-v388-idx')) || 0;
      idx = Math.max(0, Math.min(n - 1, idx));
      var S = activeUState(); S.photoIdx = idx;
      var badge = el('v386GalBadge'); if (badge) badge.textContent = '갤러리 ' + (idx + 1) + '/' + n;
    } catch (e) { }
  }
  /* v392: 이용후기 전용 창 — 평점 요약 · 리뷰 카드 · 후기 사진 3장 가로 정렬 · 빈 상태 */
  function starsStr(rate) {
    var full = Math.round(Number(rate) || 0), out = '';
    for (var i = 1; i <= 5; i++) out += (i <= full) ? '★' : '☆';
    return out;
  }
  function openReviewsSheet(shop) {
    if (!shop) return;
    var s = B385() ? B385().withLocalShop(shop) : shop;
    var rate = Number(s.ratingAvg || s.rating || 0) || 0, rc = Number(s.ratingCount || s.reviewCount || 0) || 0;
    var h = headHtml('이용후기' + (s.name ? ' · ' + s.name : ''), 'closeReviewsSheet');
    h += '<div class="v392RevSheet" id="v392RevSheet">';
    if (rate > 0) h += '<div class="v386RevSum"><b class="v386RevScore">' + (Math.round(rate * 10) / 10) + '</b><div><div class="v386RevStars" aria-hidden="true">' + starsStr(rate) + '</div><small>리뷰 ' + rc + '개 · 실제 이용 고객 평점</small></div></div>';
    var rvs = Array.isArray(s.reviews) ? s.reviews : [];
    if (!rvs.length) h += '<div class="v386RevEmpty" id="v392RevEmpty">아직 등록된 후기가 없어요 · 이용 후 첫 후기를 남겨 주세요</div>';
    else {
      h += '<div class="v386RevList" id="v392RevList">';
      for (var i = 0; i < rvs.length; i++) {
        var rvw = rvs[i] || {};
        h += '<div class="v386RevItem"><b>' + esc(rvw.name || '여행자') + ' <span>★ ' + (Number(rvw.rating) || 0) + '</span></b><p>' + esc(rvw.text || '') + '</p>';
        if (Array.isArray(rvw.photos) && rvw.photos.length) {
          var ph = rvw.photos.filter(function (x) { return !!x; }).slice(0, 3);
          if (ph.length) { h += '<div class="v386RevPhotos" data-n="' + ph.length + '">'; for (var k = 0; k < ph.length; k++) h += '<img src="' + esc(rmu398(ph[k])) + '" alt="" onerror="try{window.v398ImgErr(this)}catch(e){}">'; h += '</div>'; }
        }
        h += '</div>';
      }
      h += '</div>';
    }
    h += '</div>';
    h += '<button type="button" class="v381BtnSm v392RevBackBtn" id="v392RevBack" data-v381-act="closeReviewsSheet">← 뒤로가기</button>';
    overlay('v392ReviewsSheet', h);
  }
  function openLocSheet(shop) {
    if (!shop) return;
    var s = B385() ? B385().withLocalShop(shop) : shop;
    var h = headHtml('위치 · 길찾기', 'closeLocSheet');
    h += '<div class="v381InfoBox" id="v386LocBox">';
    if (s.address) h += '<div class="v381InfoLine">주소 · ' + esc(s.address) + '</div>';
    if (s.localAddress) h += '<div class="v381InfoLine">현지어 주소 · ' + esc(s.localAddress) + '</div>';
    if (s.landmark) h += '<div class="v381InfoLine">랜드마크 · ' + esc(s.landmark) + '</div>';
    if (!s.address && !s.localAddress && !s.landmark) h += '<div class="v381InfoLine">등록된 주소가 없어요 · 가게 이름으로 지도를 검색해요</div>';
    h += '</div>';
    h += '<div class="v386SheetRow v393GuideRows"><button type="button" class="v381BtnPri" data-v381-bk="mapOpen" data-shop="' + esc(s.shopId || '') + '">구글 지도·길찾기</button>' +
      '<button type="button" class="v381BtnSm" data-v381-bk="copyAddr">현지어 주소 복사</button>' +
      '<button type="button" class="v381BtnSm" data-v381-bk="taxiSheet">택시 부르기</button></div>';
    overlay('v386LocSheet', h);
    RM.locShop = s;
  }
  function activeShopForSheet() {
    var S = activeUState();
    if (RM.locShop && el('v386LocSheet') && !el('v386LocSheet').hidden) return RM.locShop;
    if (RM.cardShop && el('v386ShopCardSheet') && !el('v386ShopCardSheet').hidden) return RM.cardShop;
    return (S && S.shop) ? S.shop : null;
  }
  /* v393 74번-5: 내 가게 상세 하단 [내 가게 관리] → 1번 가게 · 2번 가게 · 3번 가게 자동 동기화 시트(새 가게 추가 없음) */
  function manageShopListHtml(shops, curId) {
    var h = '<div class="v393ManageList" id="v393ManageList">';
    for (var i = 0; i < shops.length; i++) {
      var s = shops[i] || {}; var sid = String(s.shopId || '');
      var on = sid === String(curId || '');
      h += '<button type="button" class="v393ManageRow' + (on ? ' on' : '') + '" data-v381-act="managePickShop" data-id="' + esc(sid) + '">' +
        '<b>' + (i + 1) + '번 가게</b><span>' + esc(s.name || '이름 없음') + '</span>' + (on ? '<em>지금 보는 중</em>' : '') + '</button>';
    }
    return h + '</div>';
  }
  /* v396 ⑦: 오너 모드 맨 아래 '운영팀 문의 · 불편 접수' — 1순위 BeeChat 운영자 1:1, 2순위 mailto:junbeesupport@gmail.com */
  function openOperatorContactSheet() {
    var h = headHtml('운영팀 문의 · 불편 접수', 'closeOpContact');
    h += '<p class="v381Sub">불편한 점이나 궁금한 점을 편한 방법으로 보내 주세요 · 영업일 기준 순서대로 답변드려요.</p>';
    h += '<div class="v396ContactList">';
    h += '<button type="button" class="v381BtnPri" id="v396ContactChat" data-v381-act="ownerContactChat">BeeChat 운영자 1:1 문의</button>';
    h += '<button type="button" class="v381BtnSm" id="v396ContactMail" data-v381-act="ownerContactMail">이메일로 문의 · junbeesupport@gmail.com</button>';
    h += '</div>';
    h += '<button type="button" class="v381BtnSm" style="width:100%;margin-top:8px" data-v381-act="closeOpContact">닫기</button>';
    overlay('v396ContactSheet', h);
    return true;
  }
  function operatorUid() {
    try { if (window.JB_OPERATOR_UID) return String(window.JB_OPERATOR_UID); } catch (e0) { }
    try { return String(localStorage.getItem('jb396_operator_uid') || ''); } catch (e1) { }
    return '';
  }
  function operatorContactChat() {
    var uid = operatorUid();
    var ok = false;
    try {
      if (uid && window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.openDmWith === 'function') {
        var p = JB_CH3_MESSENGER.openDmWith(uid); ok = true;
        if (p && typeof p.then === 'function') { p.then(function () { closeOverlay('v396ContactSheet'); }, function () { operatorContactMail(true); }); }
        else closeOverlay('v396ContactSheet');
      }
    } catch (e0) { ok = false; }
    if (!ok) operatorContactMail(true);
    return true;
  }
  function operatorContactMail(quiet) {
    var url = 'mailto:junbeesupport@gmail.com?subject=' + enc('June bee 오너 모드 불편 접수') + '&body=' + enc('가게 이름: ' + ((O.form && O.form.name) || '') + '\n문의 내용: ');
    try { openExt(url); } catch (e0) { try { location.href = url; } catch (e1) { } }
    closeOverlay('v396ContactSheet');
    if (!quiet) toast('메일 앱으로 문의를 보내면 돼요');
    return true;
  }
  function openManageMyShopSheet(shop) {
    var curId = String((shop && shop.shopId) || (O.form && O.form.shopId) || '');
    function paint(shops) {
      var h = headHtml('내 가게 관리', 'closeManageSheet');
      h += '<p class="v381Sub">가게를 고르면 오너 모드와 예약 현황 창이 그 가게로 함께 바뀌어요</p>';
      h += manageShopListHtml(shops || [], curId);
      h += '<button type="button" class="v381BtnSm" style="width:100%;margin-top:8px" data-v381-act="closeManageSheet">닫기</button>';
      overlay('v393ManageSheet', h);
    }
    if (isLive()) {
      ownerShopsList().then(function (rS) {
        if (rS && rS.ok && Array.isArray(rS.shops) && (rS.shops.length || rS.isOwner === true)) { O.shops = rS.shops; setMyShopIds(rS.shops); OWNER_SECTOR.authed = true; OWNER_SECTOR.checkedAt = nowMs(); paint(rS.shops); return; }
        ownerMe().then(function (r) {
          if (ownerMeHasAccess(r) && Array.isArray(r.shops)) { O.shops = sortShopsP0(r.shops); setMyShopIds(O.shops); OWNER_SECTOR.authed = true; OWNER_SECTOR.checkedAt = nowMs(); paint(O.shops); }
          else paint(O.shops && O.shops.length ? O.shops : (shop ? [shop] : []));
        }, function () { paint(O.shops && O.shops.length ? O.shops : (shop ? [shop] : [])); });
      }, function () { paint(O.shops && O.shops.length ? O.shops : (shop ? [shop] : [])); });
    } else paint(O.shops && O.shops.length ? O.shops : (shop ? [shop] : []));
    return true;
  }
  function pickManageShop(shopId) {
    closeOverlay('v393ManageSheet');
    shopId = String(shopId || '');
    var ow = el('v381OwnerModal');
    if (ow && !ow.hidden) { ownerSwitchShop(shopId); return; }
    openOwner(shopId);
  }
  /* v393 74번-5: [예약 현황 창] 여닫기 토글 */
  function toggleReserveWin(shop) {
    var w = window.jb389OwnerWin;
    if (!w) { toast('예약 현황 창을 열 수 없어요'); return false; }
    var target = shop || activeShopForSheet() || (activeUState() && activeUState().shop) || null;
    if (target && target.shopId && typeof w.setShop === 'function') { try { w.setShop(target); } catch (e0) { } }
    var st = (typeof w.state === 'function') ? w.state() : null;
    var isOpen = !!(st && st.owner && (st.win === 'open' || st.win === 'max'));
    if (isOpen) { w.close(); toast('예약 현황 창을 닫았어요'); }
    else { if (typeof w.openMini === 'function') w.openMini(); else if (typeof w.open === 'function') w.open(); toast('예약 현황 창을 열었어요'); }
    return true;
  }
  function openShopCardSheet(shop) {
    if (!shop) return;
    var S = activeUState();
    var s = B385() ? B385().withLocalShop(shop) : shop;
    RM.cardShop = s;
    var u = UI386(); if (!u) return;
    var d = u.shopCardData(s, CTX386(S));
    var h = headHtml('가게 디지털 명함', 'closeShopCard');
    h += '<div class="v386ShopCardHost" id="v386ShopCardHost">' + u.shopCardHtml(d) + '</div>';
    h += '<div class="v386SheetNote">사장님이 앱 안에서 고객에게 보여 주는 가게 명함이에요 · 연락은 BeeChat 1:1 대화로만 받아요</div>';
    h += '<button type="button" class="v381BtnPri" id="v386ShopCardChat" data-v381-act="shopCardChat">BeeChat 1:1 연결</button>';
    h += '<div class="v386SheetRow"><button type="button" class="v381BtnSm" id="v386ShopCardSave" data-v381-act="shopCardSave">명함 지갑에 저장</button>' +
      '<button type="button" class="v381BtnSm" id="v386ShopCardShare" data-v381-act="shopCardShare">명함 공유 · 복사</button></div>';
    h += '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closeShopCard">닫기</button>';
    overlay('v386ShopCardSheet', h);
  }
  function shopCardSaveClick() {
    var s = RM.cardShop; if (!s) return;
    var S = activeUState(); var u = UI386(); if (!u) return;
    var d = u.shopCardData(s, CTX386(S));
    var C = null; try { C = window.jb373Card || null; } catch (e0) { }
    var res = null;
    if (C && typeof C.walletAdd === 'function') {
      try {
        res = C.walletAdd({ name: d.name, company: d.company, title: d.title, tagline: d.tagline, address: d.address, city: d.city, userId: d.userId, source: 'manual', theme: d.theme, memo: '가게 명함' });
      } catch (e1) { res = null; }
    }
    if (res && res.ok) { toast('가게 명함을 명함 지갑에 저장했어요'); b385Haptic(20); }
    else toast('명함 지갑에 저장하지 못했어요');
  }
  function shopCardShareClick() {
    var s = RM.cardShop; if (!s) return;
    var S = activeUState(); var u = UI386(); if (!u) return;
    var d = u.shopCardData(s, CTX386(S));
    var txt = u.shopCardText(d);
    try {
      if (navigator && typeof navigator.share === 'function') {
        navigator.share({ title: d.name || '가게 명함', text: txt }).then(function () { toast('가게 명함을 공유했어요'); }, function () { copyText(txt, '가게 명함을 복사했어요'); });
        return;
      }
    } catch (e0) { }
    copyText(txt, '가게 명함을 복사했어요');
  }
  function chatWithShop(shop) {
    var s = shop || activeShopForSheet(); if (!s) return;
    var sid = String(s.shopId || '');
    closeOverlay('v381ShopCardSheet'); closeOverlay('v386LocSheet');
    var uid = String(s.ownerUid || s.ownerId || s.chatUid || '');
    if (!uid) {
      /* ownerUid 가 없으면 이 가게의 기존 예약 1:1 방을 찾아 연다 · 없으면 바로 예약 안내 */
      var S0 = activeUState();
      var mi = (S0 && S0.mine) || (R && R.mine) || null;
      var openExisting = function (arr) {
        if (Array.isArray(arr)) for (var i = 0; i < arr.length; i++) { if (arr[i] && String(arr[i].shopId || '') === sid && arr[i].roomId) { openRoom(String(arr[i].roomId)); return true; } }
        return false;
      };
      if (openExisting(mi)) return;
      mineBookings({ limit: 30 }).then(function (r) {
        var arr = (r && r.ok && Array.isArray(r.items)) ? r.items : [];
        if (S0) S0.mine = arr;
        if (!openExisting(arr)) toast('1:1 문의 방은 [바로 예약]을 보내면 열려요 · 유저 디지털 명함이 자동으로 전달돼요');
      }, function () { toast('1:1 문의 방은 [바로 예약]을 보내면 열려요 · 유저 디지털 명함이 자동으로 전달돼요'); });
      return;
    }
    var done = false;
    try {
      if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.openDmWith === 'function') {
        JB_CH3_MESSENGER.openDmWith(uid); done = true;
      }
    } catch (e0) { done = false; }
    if (!done) { toast('BeeChat 연결을 열 수 없어요'); return; }
    /* 문의하기 1:1 방에도 첫 인사 문구 + 유저 디지털 명함을 함께 보낸다 (v408) — 인사 먼저, 0.65초 뒤 명함 카드 */
    setTimeout(function () {
      var sentGreet = false;
      try {
        var gTxt = '';
        try { if (window.jb408Ux && typeof window.jb408Ux.inquiryGreeting === 'function') gTxt = String(window.jb408Ux.inquiryGreeting(s) || ''); } catch (eG0) { }
        if (gTxt) {
          var inpG = el('ch3Input');
          if (inpG) {
            inpG.value = gTxt;
            try { inpG.dispatchEvent(new Event('input', { bubbles: true })); } catch (eG1) { }
            var sbG = qs('#ch3App .ch3-send');
            if (sbG) { sbG.click(); sentGreet = true; }
          }
        }
      } catch (eG2) { }
      setTimeout(function () {
        try {
          if (window.jb373Card && typeof window.jb373Card.sendMyCardToRoom === 'function') window.jb373Card.sendMyCardToRoom();
        } catch (e1) { }
      }, sentGreet ? 650 : 0);
    }, 900);
    b385Haptic(15);
  }
  function startBookForced(S) {
    if (!S || !S.shop) return;
    if (!S.preview && isMyShopId(S.shop.shopId)) { S.err = '내 가게는 예약할 수 없어요'; uPaint(S); return; }
    uStartBooking(S);
  }
  function handleBookAct(act, node) {
    var S = activeUState();
    if (act === 'loginGo') {
      try { if (window.jb367Auth && typeof window.jb367Auth.login === 'function') { window.jb367Auth.login(); return; } } catch (eLG) { }
      try { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'friends' }); } catch (eLG2) { }
      return;
    }
    try { if (window.jb394 && typeof window.jb394.act === 'function' && window.jb394.act(act, node, S)) return; } catch (e394a) { }
    if (act === 'goOwner') { openOwner(); return; }
    if (act === 'pickShop') { syncUInputs(S); uOpenShop(S, String(node.getAttribute('data-shop') || '')); return; }
    /* v396 ⑥: HoneyWay 홈 오너 플로팅 2버튼 — [내 가게 관리] 목록 시트 → 가게 선택 오너 직행 · [예약 현황] 창 */
    if (act === 'homeManageMy') { syncUInputs(S); openManageMyShopSheet(S && S.shop ? S.shop : null); return; }
    if (act === 'homeReserveWin') { toggleReserveWin(S && S.shop ? S.shop : null); return; }
    /* v396 ⑤: 유저 가게 상세 섹션 탭/칩 전환 — 모든 섹션 품목을 골라 볼 수 있음 */
    if (act === 'dSec') {
      syncUInputs(S); var dsId = String(node.getAttribute('data-id') || '');
      if (dsId && dsId !== String(S.detailSecId || '')) {
        S.detailSecId = dsId; S.sectionId = dsId; S.time = ''; S.msg = ''; S.err = '';
        uPaint(S); uLoadSchedule(S);
      }
      return;
    }
    if (act === 'sortTab') { syncUInputs(S); S.sortBy = String(node.getAttribute('data-sort') || 'rec'); uPaint(S); return; }
    if (act === 'search') { syncUInputs(S); S.shops = null; S.msg = ''; S.err = ''; uPaint(S); uLoadShops(S); return; }
    if (act === 'cat') {
      syncUInputs(S); var prevCat = S.cat; S.cat = String(node.getAttribute('data-cat') || 'all'); S.msg = ''; S.err = ''; uPaint(S);
      if (!S.shops || prevCat === 'hotel' || S.cat === 'hotel') uLoadShops(S);
      return;
    }
    if (act === 'toggleMap') { syncUInputs(S); S.showMap = !S.showMap; ensureLoc(function () { if (S.showMap) uPaint(S); }); uPaint(S); return; }
    if (act === 'mapOpen') { var sm = activeShopForSheet() || shopFromNode(S, node); if (sm) openMap(sm); return; }
    if (act === 'copyAddr') { var sc = activeShopForSheet() || shopFromNode(S, node); if (sc) copyText(sc.localAddress || sc.address || '', '현지어 주소를 복사했어요'); return; }
    if (act === 'taxiGrab') { var sg = activeShopForSheet() || shopFromNode(S, node); if (sg) openExt(taxiUrlGrab(sg)); return; }
    if (act === 'taxiBolt') { var sb = activeShopForSheet() || shopFromNode(S, node); if (sb) openExt(taxiUrlBolt(sb)); return; }
    if (act === 'taxiSheet') { var stx = activeShopForSheet() || shopFromNode(S, node); if (stx) openTaxiSheet(stx); return; }
    if (act === 'backShops') { syncUInputs(S); S.view = 'shops'; S.msg = ''; S.err = ''; S.msgKind = 'ok'; uPaint(S); uLoadShops(S); return; }
    /* v388 62번: 수동 새로고침(↻) — 목록을 비우지 않고 항상 GET /shops 재조회 */
    if (act === 'refreshShops') { syncUInputs(S); S.msg = ''; S.err = ''; uLoadShops(S, true); return; }
    if (act === 'backDetail') { syncUInputs(S); S.view = 'shop'; S.msg = ''; S.err = ''; S.msgKind = 'ok'; uPaint(S); return; }
    if (act === 'startBook') { syncUInputs(S); try { if (window.jb394 && typeof window.jb394.startFromDetail === 'function') { window.jb394.startFromDetail(S); return; } } catch (e394c) { } startBookForced(S); return; }
    /* v386: 상세 섹션 탭 · 날짜 칩 · 옵션 카드 · 아코디언 · 펼치기 · 찜 · 공유 · 위치 시트 · 가게 명함 */
    if (act === 'detailTab') {
      var tb = String(node.getAttribute('data-tab') || ''); if (!tb) return;
      /* v392: 이용후기는 본문 섹션 대신 전용 창(#v392ReviewsSheet)으로 연다 */
      if (tb === 'reviews') { S.detailTab = 'options'; syncUInputs(S); openReviewsSheet(S.shop); return; }
      S.detailTab = tb; uPaint(S);
      try {
        var sec = el(tb === 'options' ? 'v386SecOptions' : (tb === 'intro' ? 'v386SecIntro' : 'v386SecGuide'));
        if (sec && sec.scrollIntoView) sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
      } catch (eTab) { }
      return;
    }
    if (act === 'toggleDesc') { syncUInputs(S); S.descOpen = !S.descOpen; uPaint(S); return; }
    if (act === 'favToggle') { var uf = UI386(); var sF = S.shop || {}; if (uf && sF.shopId) { var on = uf.toggleFav(sF.shopId); toast(on ? '찜한 가게에 담았어요' : '찜을 해제했어요'); b385Haptic(15); uPaint(S); } return; }
    /* v392 관심(찜) 모아 보기 — HoneyWay 상단 [관심] 버튼 · 찜 카드 하트 해제 */
    if (act === 'favList') { syncUInputs(S); S.favOnly = !S.favOnly; S.msg = ''; S.err = ''; S.msgKind = 'ok'; uPaint(S); return; }
    if (act === 'favRemove') {
      var ufr = UI386(); var sidF = String(node.getAttribute('data-shop') || '');
      if (ufr && sidF) { if (ufr.isFav(sidF)) { ufr.toggleFav(sidF); toast('찜을 해제했어요'); b385Haptic(15); } uPaint(S); }
      return;
    }
    if (act === 'shareShop') {
      var sSh = S.shop || {}; var uS = UI386(); var bbS = B385();
      var txtS = (sSh.name || '') + (sSh.region ? ' · ' + sSh.region : '') + (sSh.address ? '\n' + sSh.address : '') + '\n' + googleMapUrl(sSh);
      try { if (navigator && typeof navigator.share === 'function') { navigator.share({ title: sSh.name || '가게', text: txtS }).then(function () { toast('가게 정보를 공유했어요'); }, function () { copyText(txtS, '가게 정보를 복사했어요'); }); return; } } catch (eSh) { }
      copyText(txtS, '가게 정보를 복사했어요'); return;
    }
    if (act === 'locSheet') { syncUInputs(S); openLocSheet(S.shop); return; }
    if (act === 'closeLocSheet') { closeOverlay('v386LocSheet'); RM.locShop = null; return; }
    if (act === 'shopCard') { syncUInputs(S); openShopCardSheet(S.shop); return; }
    if (act === 'closeShopCard') { closeOverlay('v386ShopCardSheet'); RM.cardShop = null; return; }
    if (act === 'shopCardSave') { shopCardSaveClick(); return; }
    if (act === 'shopCardShare') { shopCardShareClick(); return; }
    if (act === 'shopCardChat') { chatWithShop(RM.cardShop || S.shop); return; }
    if (act === 'chatShop') { syncUInputs(S); chatWithShop(S.shop); return; }
    if (act === 'manageMyShop') { openManageMyShopSheet(S.shop); return; }
    if (act === 'manageReserveWin') { toggleReserveWin(S.shop); return; }
    if (act === 'dateChip') {
      var d0 = String(node.getAttribute('data-d') || ''); syncUInputs(S);
      if (d0 === 'today') { S.date = todayStr(); S.calOpen = false; S.time = ''; }
      else if (d0 === 'tomorrow') { S.date = addDaysStr(todayStr(), 1); S.calOpen = false; S.time = ''; }
      else { S.calOpen = !S.calOpen; S.calMonth = (S.date || todayStr()).slice(0, 7) + '-01'; }
      if (d0 !== 'pick') S.sectionId = S.sectionId || ((sectionListOf(S.shop)[0] || {}).id || '');
      S.msg = ''; S.err = ''; uPaint(S); return;
    }
    if (act === 'optPick') {
      syncUInputs(S); var nid2 = String(node.getAttribute('data-id') || ''); var nsec = String(node.getAttribute('data-sec') || '');
      var changed = S.itemId !== nid2; S.itemId = nid2; S.msg = ''; S.err = '';
      if (nsec && nsec !== S.sectionId) { S.sectionId = nsec; S.time = ''; S.days = null; S.schedLoading = true; uPaint(S); uLoadSchedule(S); return; }
      if (changed) uPaint(S); return;
    }
    if (act === 'accToggle') { var ak = String(node.getAttribute('data-acc') || ''); syncUInputs(S); if (!S.acc) S.acc = {}; S.acc[ak] = !S.acc[ak]; uPaint(S); return; }
    if (act === 'uSection') { syncUInputs(S); var nid = String(node.getAttribute('data-id') || ''); if (nid !== S.sectionId) { S.sectionId = nid; S.time = ''; S.itemId = ''; S.days = null; S.date = ''; S.schedLoading = true; uPaint(S); uLoadSchedule(S); } return; }
    if (act === 'uCalPrev' || act === 'uCalNext') {
      syncUInputs(S); var cm = S.calMonth || (todayStr().slice(0, 7) + '-01'); var d0c = parseYmd(cm);
      d0c.setMonth(d0c.getMonth() + (act === 'uCalNext' ? 1 : -1)); S.calMonth = ymd(new Date(d0c.getFullYear(), d0c.getMonth(), 1)); uPaint(S); return;
    }
    if (act === 'uDay') { syncUInputs(S); S.date = String(node.getAttribute('data-day') || S.date); S.time = ''; S.msg = ''; S.err = ''; S.calOpen = false; uPaint(S); return; }
    if (act === 'uSlot') { if (node.disabled) return; syncUInputs(S); S.time = String(node.getAttribute('data-time') || ''); S.msg = ''; S.err = ''; uPaint(S); return; }
    if (act === 'uPartyMinus') { syncUInputs(S); S.party = Math.max(1, S.party - 1); S.time = ''; uPaint(S); return; }
    if (act === 'uPartyPlus') { syncUInputs(S); S.party = Math.min(50, S.party + 1); S.time = ''; uPaint(S); return; }
    if (act === 'uItem') { syncUInputs(S); S.itemId = String(node.getAttribute('data-id') || ''); S.msg = ''; S.err = ''; uPaint(S); return; }
    if (act === 'uSubmit') { try { if (window.jb394 && typeof window.jb394.beforeSubmit === 'function' && window.jb394.beforeSubmit(S)) return; } catch (e394b) { } uSubmit(S); return; }
    if (act === 'mine') { syncUInputs(S); S.view = 'mine'; S.msg = ''; S.err = ''; S.msgKind = 'ok'; uPaint(S); uLoadMine(S); return; }
    if (act === 'refreshMine') { uLoadMine(S); return; }
    if (act === 'uCancel') { uCancelBooking(S, String(node.getAttribute('data-id') || '')); return; }
    /* v389 66-6: 내 예약 — 종료된 예약 삭제(확인 후 숨김 목록 저장 + 서버 DELETE 시도) */
    if (act === 'uDelAsk') { syncUInputs(S); S.delAsk = String(node.getAttribute('data-id') || ''); uPaint(S); return; }
    if (act === 'uDelNo') { S.delAsk = ''; uPaint(S); return; }
    if (act === 'uDelYes') {
      var did = String(node.getAttribute('data-id') || '');
      hideBookingLocal(did); deleteBookingServer(did);
      S.delAsk = ''; S.msg = '예약을 목록에서 삭제했어요'; S.msgKind = 'ok';
      if (S.mine) { var left = []; for (var di = 0; di < S.mine.length; di++) if (String(S.mine[di].bookingId) !== did) left.push(S.mine[di]); S.mine = left; }
      toast('예약을 목록에서 삭제했어요'); uPaint(S); return;
    }
    if (act === 'openRoom') { var rid = String(node.getAttribute('data-room') || ''); if (rid) openRoom(rid); return; }
  }

  /* ------------------------------------------------------------------ *
   *  ③-b 예약 전용 1:1 BeeChat 방 (친구 추가 없음 · userUid·ownerUid 만)
   * ------------------------------------------------------------------ */
  var RM = { roomId: '', role: '', messages: [], booking: null, shopName: '', shopId: '', status: '', closed: false, readOnly: false, text: '', err: '', busy: false, lastSeq: -1, loaded: false, lastLoad: 0, data: {}, peerCover: '', peerAv: '' };
  var V393_SHOP_COVERS = {};
  function openRoom(roomId) {
    if (!roomId) return;
    RM.roomId = String(roomId); RM.messages = []; RM.booking = null; RM.err = ''; RM.text = ''; RM.busy = false; RM.lastSeq = -1; RM.loaded = false; RM.lastLoad = 0; RM.role = ''; RM.shopName = ''; RM.shopId = ''; RM.status = ''; RM.data = {}; RM.peerCover = ''; RM.peerAv = ''; RM._readSeq = -1;
    renderRoomModal();
    loadRoom(true);
    try { if (window.jb389OwnerWin && jb389OwnerWin.noteRoomSeen) jb389OwnerWin.noteRoomSeen(RM.roomId); } catch (eS) { }
    syncFabVisibility();
  }
  function closeRoom() { closeOverlay('v381RoomModal'); RM.roomId = ''; refreshAfterRoomClose(); syncFabVisibility(); }
  function refreshAfterRoomClose() {
    try { if (O.step === 'preview') uPaint(P); else if (O.step === 'home' && O.tab === 'inbox') loadOwnerBookings(); } catch (e0) { }
    try { if (R.view === 'mine' && R.mine !== null) uLoadMine(R); } catch (e1) { }
    try { if (bookActive()) paintBookTab(); } catch (e2) { }
  }
  function loadRoom(force) {
    if (!RM.roomId) return;
    var rid = RM.roomId; RM.lastLoad = nowMs();
    roomMessages(rid).then(function (r) {
      if (rid !== RM.roomId) return;
      if (r && r.ok) {
        var changed = (r.seq !== RM.lastSeq) || !RM.loaded || r.status !== RM.status || r.readOnly !== RM.readOnly;
        RM.role = r.role || ''; RM.messages = r.messages || []; RM.booking = r.booking || null; RM.shopName = r.shopName || '';
        RM.shopId = r.shopId || (r.booking && r.booking.shopId) || ''; RM.data = r.data || {};
        RM.status = r.status || ''; RM.closed = !!r.closed; RM.readOnly = !!r.readOnly; RM.lastSeq = r.seq || 0; RM.loaded = true; RM.err = '';
        /* v396 81번(워커 v80): 방을 열으면 읽음 처리 POST /booking-rooms/:roomId/read (seq 바뀰 때만) */
        try { if (RM._readSeq !== RM.lastSeq) { RM._readSeq = RM.lastSeq; roomRead(rid).then(function (rr) { if (rr && rr.ok) { try { if (window.jb389OwnerWin && jb389OwnerWin.noteRoomSeen) jb389OwnerWin.noteRoomSeen(rid); } catch (eNRS) { } } }, function () { }); } } catch (eRD) { }
        /* v393 74번-11: 손님 화면 프로필 사진 자리 = 가게 대표 사진 — 아직 없으면 가게 정보를 한 번 받아온다 */
        if (RM.role === 'user' && !(RM.booking && (RM.booking.shopCover || RM.booking.shopPhoto || RM.booking.shopThumb)) && !shopCoverOfId(RM.shopId)) {
          fetchShopCoverFor(RM.shopId, function (cov) { if (rid === RM.roomId) { RM.peerCover = cov; renderRoomModal(); } });
        }
        try {
          if (window.jb389OwnerWin && jb389OwnerWin.noteRoomSeen) jb389OwnerWin.noteRoomSeen(rid);
          var lt = ''; var la = 0; for (var li = RM.messages.length - 1; li >= 0; li--) { var lm = RM.messages[li] || {}; if (lm.type && lm.type !== 'text') continue; if (String(lm.role || '') === String(RM.role || '')) continue; if (lm.text) { lt = String(lm.text); la = Number(lm.at) || 0; break; } }
          if (window.jb389OwnerWin && jb389OwnerWin.noteRoomLast) jb389OwnerWin.noteRoomLast(rid, lt, la);
        } catch (eN) { }
        if (changed || force) renderRoomModal();
      } else if (force) { RM.err = apiErrText(r, '예약 대화를 불러오지 못했어요'); renderRoomModal(); }
    }, function () { });
  }
  /* v393 74번-11: 예약 대화방 — 일반 BeeChat 스타일 · 실제 프로필 · 읽음 숫자 1 */
  function shopCoverOfId(shopId) {
    shopId = String(shopId || ''); if (!shopId) return '';
    try {
      var list = (R && Array.isArray(R.shops)) ? R.shops : [];
      for (var i = 0; i < list.length; i++) if (list[i] && String(list[i].shopId) === shopId) return list[i].cover || (list[i].photos && list[i].photos[0]) || list[i].thumb || '';
    } catch (e0) { }
    try { if (V393_SHOP_COVERS[shopId]) return V393_SHOP_COVERS[shopId]; } catch (eC) { }
    try { var bb = B385(); if (bb && bb.readLocalShop) { var lc = bb.readLocalShop(shopId); if (lc && lc.cover) return lc.cover; } } catch (e1) { }
    return '';
  }
  function fetchShopCoverFor(shopId, cb) {
    shopId = String(shopId || ''); if (!shopId || V393_SHOP_COVERS[shopId] || typeof cb !== 'function') return;
    if (!isLive()) return;
    try {
      shopGet(shopId).then(function (r) {
        var sh = r && r.ok ? (r.shop || r) : null;
        var cov = sh && (sh.cover || (sh.photos && sh.photos[0]) || sh.thumb);
        if (cov) { V393_SHOP_COVERS[shopId] = String(cov); try { cb(cov); } catch (e0) { } }
      }, function () { });
    } catch (e1) { }
  }
  function avatarSrcOf(av) {
    if (!av) return '';
    if (typeof av === 'string') return av;
    if (typeof av === 'object') {
      if (av.type === 'photo' && av.fileId) {
        try { if (window.jb370Avatar && typeof window.jb370Avatar.srcOf === 'function') { var s0 = String(window.jb370Avatar.srcOf(av) || ''); if (s0) return s0; } } catch (e0) { }
        return 'https://june-bee-ai.junseongwon544.workers.dev/ch3/avatars/' + enc(av.fileId) + '?raw=1';
      }
      var ch = String(av.character || 'baseball');
      if (['baseball', 'camera', 'camping', 'coffee', 'cycling', 'music', 'surfing'].indexOf(ch) < 0) ch = 'baseball';
      if (av.type === 'character' || av.character) return 'modules/ch3-avatars/avatar-' + ch + '.webp';
      if (av.src) return String(av.src); if (av.url) return String(av.url);
    }
    return '';
  }
  function peerProfileNow() {
    var b = RM.booking || {};
    var role = String(RM.role || '');
    if (role === 'owner') {
      var uid = String(b.userUid || b.userId || '');
      var prof = null;
      try {
        var st = ch3State();
        if (st) {
          if (st.profileCache && uid && st.profileCache[uid]) prof = st.profileCache[uid];
          if (!prof && st.friends && uid) for (var i = 0; i < st.friends.length; i++) if (st.friends[i] && String(st.friends[i].userId) === uid) { prof = st.friends[i]; break; }
          if (!prof && st.rooms && uid) for (var j = 0; j < st.rooms.length; j++) { var rr = st.rooms[j]; if (rr && rr.peer && String(rr.peer.userId) === uid) { prof = rr.peer; break; } }
        }
      } catch (e0) { }
      var nm = (prof && prof.nickname) || (b.userCard && (b.userCard.name || b.userCard.nickname)) || b.userName || '손님';
      var av = (prof && prof.avatar) || b.userAvatar || (b.userCard && b.userCard.avatar) || '';
      for (var k = (RM.messages || []).length - 1; k >= 0; k--) {
        var m = RM.messages[k] || {};
        if (String(m.role || '') === 'owner') continue;
        if (!av && (m.fromAvatar || m.avatar)) av = m.fromAvatar || m.avatar;
        if (m.fromName && (nm === '손님' || !nm)) nm = String(m.fromName);
        if (av || m.fromName) break;
      }
      var src = avatarSrcOf(av);
      return { name: String(nm), src: src, initial: String(nm || '손').charAt(0), kind: 'guest' };
    }
    var shopName = RM.shopName || b.shopName || '예약 대화';
    var cov = b.shopCover || b.shopPhoto || b.shopThumb || shopCoverOfId(b.shopId) || shopCoverOfId(RM.shopId) || RM.peerCover || '';
    return { name: String(shopName), src: cov, initial: String(shopName || '가').charAt(0), kind: 'shop' };
  }
  function peerAvatarHtml(prof, big) {
    var cls = 'ch3-av ' + (big ? 'v393RoomHeadAv' : 'ch3-av-xs v393RoomMav') + (prof && prof.src ? ' ch3-av-photo' : '');
    if (prof && prof.src) return '<span class="' + cls + '"><img src="' + esc(rmu398(prof.src)) + '" alt="" onerror="try{window.v398ImgErr(this)}catch(e){}"></span>';
    return '<span class="' + cls + '">' + esc((prof && prof.initial) || '?') + '</span>';
  }
  function roomPeerLastSeq() {
    var role = String(RM.role || ''), best = 0;
    for (var i = 0; i < (RM.messages || []).length; i++) {
      var m = RM.messages[i] || {}; var ty = String(m.type || 'text');
      if (['text', 'image', 'file', 'location'].indexOf(ty) < 0) continue;
      if (String(m.role || '') === role) continue;
      best = Math.max(best, Number(m.seq) || 0);
    }
    return best;
  }
  function roomUnreadFor(m) {
    if (!m) return 0;
    if (m.read === true || m.readAt || m.readBy || m.readSeq) return 0;
    if (m.read === false) return 1;
    var d = RM.data || {};
    var seq = Number(m.seq) || 0; if (seq <= 0) return 0;
    var myUid = (RM.booking && RM.role === 'user') ? String(RM.booking.userUid || '') : String((RM.booking && RM.booking.ownerUid) || '');
    var peer = null;
    var reads = d.reads;
    if (reads && typeof reads === 'object') {
      if (Array.isArray(reads)) { for (var i = 0; i < reads.length; i++) { var x = reads[i] || {}; if (x.userId && myUid && String(x.userId) === myUid) continue; var v = Number(x.lastReadSeq != null ? x.lastReadSeq : x.seq); if (isFinite(v)) peer = (peer == null) ? v : Math.max(peer, v); } }
      else { for (var k in reads) { if (!Object.prototype.hasOwnProperty.call(reads, k)) continue; if (k === '__last' || (myUid && k === myUid)) continue; var v2 = Number(reads[k]); if (isFinite(v2)) peer = (peer == null) ? v2 : Math.max(peer, v2); } if (reads.__last != null) peer = (peer == null) ? Number(reads.__last) : Math.max(peer, Number(reads.__last)); }
    }
    if (peer == null && d.lastReadSeq != null && d.lastReadBy && (!myUid || String(d.lastReadBy) !== myUid)) peer = Number(d.lastReadSeq) || 0;
    if (peer == null && d.peerLastReadSeq != null) peer = Number(d.peerLastReadSeq) || 0;
    if (peer == null && d.lastReadSeq != null && d.lastReadBy == null) peer = Number(d.lastReadSeq) || 0;
    if (peer == null && d.lastReadAt && m.at) { return (Number(d.lastReadAt) >= Number(m.at)) ? 0 : 1; }
    if (peer == null) peer = roomPeerLastSeq();
    return (seq > peer) ? 1 : 0;
  }
  /* v426 167: 실제 스크롤 컨테이너는 #v393RoomScroll — 열린 방과 메시지 목록 둘 다 맨 아래로 (렌더 직후 한 프레임 뒤 보정 포함) */
  function scrollRoomBottom() {
    try {
      function go167() {
        try { var sc = el('v393RoomScroll'); if (sc) sc.scrollTop = sc.scrollHeight; } catch (e0) { }
        try { var box = el('v381RoomMsgs'); if (box) box.scrollTop = box.scrollHeight; } catch (e1) { }
      }
      go167();
      try { if (typeof requestAnimationFrame === 'function') requestAnimationFrame(go167); } catch (e2) { }
      try { setTimeout(go167, 0); setTimeout(go167, 60); setTimeout(go167, 350); setTimeout(go167, 700); } catch (e3) { }
    } catch (e) { }
  }
  function roomSummaryHtml(b) {
    var h = '<div class="v381RoomSummary"><div class="v381BkTop"><b>' + esc(b.shopName || '') + '</b><span class="v381Status st-' + esc(b.status) + '">' + esc(STATUS_LAB[b.status] || b.status) + '</span></div>'
      + '<div class="v381BkNote">' + (b.bookingNo ? esc(b.bookingNo) + ' · ' : '') + esc(b.date) + ' ' + esc(t398(b.time)) + (b.endTime && b.endTime !== b.time ? ' ~ ' + esc(t398(b.endTime)) : '') + ' · ' + esc(String(b.partySize)) + '명'
      + (b.sectionName ? ' · ' + esc(b.sectionName) : '') + (b.itemName ? ' · ' + esc(b.itemName) : '') + '</div>'
      + '<div class="v381BkNote v397PriceLine" data-disc-applied="' + (discAppliedOf(b) ? '1' : '0') + '">' + (b.quoteOnly ? '상담 후 견적' : ('최종 금액 ' + discPriceHtml(b))) + ' · 현장 결제 · 지금 결제 없음</div>';
    if (b.status === 'approved') {
      /* v426 163: 대화방 안내 버튼 4개 → 컴팩트 아이콘 3버튼 한 줄 (주소 복사 · 길찾기 · 택시 국가별 바텀시트) */
      h += '<div class="v381Row3 v393IconRow"><button type="button" class="v381BtnXs v393IcoBtn" data-v381-act="roomCopyAddr" title="현지어 주소 복사" aria-label="현지어 주소 복사">현지어 주소 복사</button>'
        + '<button type="button" class="v381BtnXs v393IcoBtn" data-v381-act="roomMap" title="구글 지도 길찾기" aria-label="구글 지도 길찾기">구글 지도 길찾기</button>'
        + '<button type="button" class="v381BtnXs v393IcoBtn" data-v381-act="roomTaxiSheet" title="택시 부르기" aria-label="택시 부르기">택시 부르기</button></div>';
    }
    h += '</div>';
    return h;
  }
  function bookingCardHtml(c, kind) {
    var title = kind === 'booking_confirm' ? '예약 확정' : (kind === 'booking_suggest' ? '다른 시간 제안' : (kind === 'booking_reject' ? '예약 거절' : (kind === 'booking_cancel' ? '예약 취소' : (kind === 'booking_complete' ? '방문 완료' : (kind === 'booking_cancel_request' ? '취소 요청' : (kind === 'booking_cancel_reject' ? '취소 요청 거절' : '예약 요청'))))));
    var h = '<div class="v381CardBox ' + kind + '">';
    h += '<div class="v381CardBoxHead"><b>' + esc(title) + '</b>' + (c.bookingNo ? '<span>' + esc(c.bookingNo) + '</span>' : '') + '</div>';
    if (kind === 'booking_suggest' && c.proposedTime) h += '<div class="v381CardLine">제안 시간 · ' + esc(c.proposedDate || '') + ' ' + esc(c.proposedTime) + '</div>';
    h += '<div class="v381CardRow"><b>' + esc(c.shopName || '') + '</b>' + (c.sectionName ? ' · ' + esc(c.sectionName) : '') + (c.itemName ? ' · ' + esc(c.itemName) : '') + '</div>';
    h += '<div class="v381CardRow">' + esc(c.date || '') + ' ' + esc(c.time || '') + (c.endTime && c.endTime !== c.time ? ' ~ ' + esc(c.endTime) : '') + (c.durationMin ? ' (' + esc(String(c.durationMin)) + '분)' : '') + ' · ' + esc(String(c.partySize || 1)) + '명</div>';
    h += '<div class="v381CardRow v397PriceLine" data-disc-applied="' + (discAppliedOf(c) ? '1' : '0') + '">' + (c.quoteOnly ? '상담 후 견적' : ('최종 금액 · ' + discPriceHtml(c))) + ' · 현장 결제 · 지금 결제 없음</div>';
    if (c.memo) h += '<div class="v381CardRow">요청 메모 · ' + esc(c.memo) + '</div>';
    if (c.message) h += '<div class="v381CardRow v381CardMsg">"' + esc(c.message) + '"</div>';
    if (kind === 'booking_confirm') {
      /* v386: 주소·길찾기·그랩·볼트 버튼은 상단 요약 바 1곳으로 통합 (확정 카드 중복 제거) */
      if (c.addressMain) h += '<div class="v381CardRow">주소 · ' + esc(c.addressMain) + '</div>';
      if (c.localAddress) h += '<div class="v381CardRow">현지어 주소 · ' + esc(c.localAddress) + '</div>';
      if (c.landmark) h += '<div class="v381CardRow">랜드마크 · ' + esc(c.landmark) + '</div>';
    }
    h += '</div>';
    return h;
  }
  /* v396 81번: 시스템 안내(role:'system') 수신 대상 구분 — audience 우선, 기존(v79) 데이터는 문구 패턴 폴백 */
  function roomSysAudienceOf(m) {
    var a = String((m && m.audience) || '').toLowerCase();
    if (a === 'user' || a === 'owner' || a === 'both') return a;
    var txt = String((m && m.text) || '');
    /* 유저 문구를 먼저 판별(옛 v79 통합 문구는 유저·사장님 표현을 함께 담아 유저에게 보여야 함) */
    if (/취소할\s*수\s*없습니다|취소\s*가능\s*시간이\s*지나|예약\s*노쇼\s*시\s*불이익|취소·환불이\s*불가한\s*예약|예약이\s*확정|확정\s*카드가\s*발송/.test(txt)) return 'user';
    if (/사장님|고객\s*노쇼|노쇼를\s*대비|취소\s*요청이\s*들어왔|취소\s*불가\s*메시지가\s*발송/.test(txt)) return 'owner';
    return 'both';
  }
  function roomSysVisibleFor(m, myRole) {
    var a = roomSysAudienceOf(m);
    if (a === 'both') return true;
    if (!myRole) return true;
    return String(myRole) === a;
  }
  function roomReceiptCardHtml(m) {
    try {
      var tx = String(m.text || ''); var ix = tx.indexOf('[[JBRECEIPT]]'); if (ix < 0) return '';
      var raw = tx.slice(ix + '[[JBRECEIPT]]'.length).trim();
      var o = JSON.parse(raw); if (!o || typeof o !== 'object') return '';
      var cur = String(o.cur || o.currency || ''); var fm = function (n) { return money(Number(n) || 0, cur); };
      var payN = { cash: '현금', card: '카드', qr: 'QR 결제', onsite: '현장 결제' };
      var h = '<div class="v418RcMsg" data-v418-rcmsg="1"><div class="v418RcCard">';
      h += '<div class="v418RcHead"><b>영수증</b><span>' + esc(o.shop || '') + '</span></div>';
      var nmRc = String(o.name || '손님'); if (!/님$/.test(nmRc)) nmRc += '님';
      h += '<div class="v418RcMeta">' + esc(nmRc) + ' · ' + esc(o.date || '') + ' ' + esc(o.time || '') + '</div>';
      var items = Array.isArray(o.items) ? o.items : [];
      for (var i = 0; i < items.length; i++) {
        var it = items[i] || {};
        h += '<div class="v418RcRow v418RcItem"><span>' + esc(it.n || '예약') + ' × ' + esc(String(it.q != null ? it.q : 1)) + '</span><b>' + esc(fm(it.a)) + '</b></div>';
      }
      var disc = Number(o.discount) || 0;
      if (disc > 0) h += '<div class="v418RcRow v418RcDisc"><span>할인' + (Number(o.pct) > 0 ? ' (' + esc(String(o.pct)) + '%)' : '') + '</span><b>-' + esc(fm(disc)) + '</b></div>';
      h += '<div class="v418RcRow"><span>결제 수단</span><b>' + esc(payN[String(o.pay || '')] || String(o.pay || '-')) + '</b></div>';
      h += '<div class="v418RcRow"><span>영수증 번호</span><b>' + esc(o.receiptNo || '-') + '</b></div>';
      h += '<div class="v418RcRow v418RcTotal"><span>합계</span><b>' + esc(fm(o.total)) + '</b></div>';
      h += '</div></div>';
      return h;
    } catch (e0) { return ''; }
  }
  function roomMessagesHtml() {
    if (!RM.messages || !RM.messages.length) return '<div class="v381Empty">아직 메시지가 없어요</div>';
    var h = ''; var peer = peerProfileNow(); var myRole = String(RM.role || '');
    for (var i = 0; i < RM.messages.length; i++) {
      var m = RM.messages[i] || {};
      var roleCls = m.role === 'owner' ? 'owner' : (m.role === 'user' ? 'user' : 'sys');
      /* v394: 취소 마감·취소 불가 시스템 알림 — 손님/사장님 라벨 없이 가운데 배지로 · v396: 내 역할(audience)에 해당하는 문구만 */
      if (String(m.role || '') === 'system' || m.type === 'notice') {
        if (!roomSysVisibleFor(m, myRole)) continue;
        h += '<div class="v394SysNotice" data-mtype="notice" data-mid="' + esc(m.id || '') + '" data-aud="' + esc(roomSysAudienceOf(m)) + '"><span>' + esc(m.text || '') + '</span></div>';
        continue;
      }
      if (m.type === 'user_card') {
        h += '<div class="v381UserCardMsg">' + userCardBox(m.card || {}) + '<div class="v381MsgMeta">유저 디지털 명함이 자동으로 전달됐어요</div></div>';
        continue;
      }
      /* v418 ①: 간편 POS 영수증 메시지 카드 ([[JBRECEIPT]]{json} 마커) */
      if (String(m.text || '').indexOf('[[JBRECEIPT]]') >= 0) {
        var rcH = roomReceiptCardHtml(m);
        if (rcH) { h += rcH; continue; }
      }
      if (m.type === 'booking_request' || m.type === 'booking_confirm' || m.type === 'booking_suggest') { h += '<div class="v393RoomCardWrap">' + bookingCardHtml(m.card || {}, m.type) + '</div>'; continue; }
      /* v397 85번: 확정·제안뿐 아니라 거절·취소·완료 카드에도 서버 스냅샷(5필드) 금액을 같은 규칙으로 렌더 */
      if (m.type === 'booking_reject') { h += '<div class="v381SysMsg rej"><b>예약 거절</b><span>' + esc(m.text || '') + '</span></div>'; if (m.card && (m.card.bookingId || m.card.totalPrice != null || m.card.unitPrice != null)) h += '<div class="v393RoomCardWrap">' + bookingCardHtml(m.card, 'booking_reject') + '</div>'; continue; }
      if (m.type === 'booking_cancel') { h += '<div class="v381SysMsg"><b>예약 취소</b><span>' + esc(m.text || '') + '</span></div>'; if (m.card && (m.card.bookingId || m.card.totalPrice != null || m.card.unitPrice != null)) h += '<div class="v393RoomCardWrap">' + bookingCardHtml(m.card, 'booking_cancel') + '</div>'; continue; }
      if (m.type === 'booking_complete') { h += '<div class="v381SysMsg"><b>방문 완료</b><span>' + esc(m.text || '') + '</span></div>'; if (m.card && (m.card.bookingId || m.card.totalPrice != null || m.card.unitPrice != null)) h += '<div class="v393RoomCardWrap">' + bookingCardHtml(m.card, 'booking_complete') + '</div>'; continue; }
      if (m.type === 'booking_cancel_request') { h += '<div class="v381SysMsg cancelreq"><b>취소 요청</b><span>' + esc(m.text || '취소 요청을 보냈어요. 사장님 확인 후 취소가 확정돼요.') + '</span></div>'; if (m.card && (m.card.bookingId || m.card.totalPrice != null || m.card.unitPrice != null)) h += '<div class="v393RoomCardWrap">' + bookingCardHtml(m.card, 'booking_cancel_request') + '</div>'; continue; }
      if (m.type === 'booking_cancel_reject') { h += '<div class="v381SysMsg rej"><b>취소 요청 거절</b><span>' + esc(m.text || '취소 요청이 거절됐어요.') + '</span></div>'; if (m.card && (m.card.bookingId || m.card.totalPrice != null || m.card.unitPrice != null)) h += '<div class="v393RoomCardWrap">' + bookingCardHtml(m.card, 'booking_cancel_reject') + '</div>'; continue; }
      var mine = String(m.role || '') === myRole && !!myRole;
      var tm = esc(fmtSendAt(m.at).slice(11));
      if (!mine) {
        h += '<div class="v393RoomMsg" data-mid="' + esc(m.id || '') + '">' + peerAvatarHtml(peer, false) +
          '<div class="v393RoomMsgBody"><div class="v393RoomSender">' + esc(peer.name || (m.role === 'owner' ? '사장님' : '손님')) + '</div>' +
          '<div class="v393RoomBubble">' + esc(m.text || '') + '</div></div>' +
          '<div class="v393RoomMeta"><span class="v393RoomTime">' + tm + '</span></div></div>';
      } else {
        var cnt = roomUnreadFor(m);
        h += '<div class="v393RoomMsg mine" data-mid="' + esc(m.id || '') + '">' +
          '<div class="v393RoomMsgBody"><div class="v393RoomBubble">' + esc(m.text || '') + '</div></div>' +
          '<div class="v393RoomMeta"><span class="v393RoomTime">' + tm + '</span>' +
          (cnt > 0 ? '<span class="v393RoomUnread" data-unread="' + cnt + '" aria-label="읽지 않음 ' + cnt + '">' + cnt + '</span>' : '') + '</div></div>';
      }
    }
    return h;
  }
  function renderRoomModal() {
    var b = RM.booking;
    var peer = peerProfileNow();
    var title = peer.name || (RM.role === 'owner' ? '손님' : '예약 대화');
    var sub = (b && b.bookingNo ? b.bookingNo + ' · ' : '') + (STATUS_LAB[RM.status] || RM.status || '예약 대화');
    var h = '<div class="v381Head v393RoomHead">' + peerAvatarHtml(peer, true) +
      '<div class="v393RoomHeadMid"><b id="v393RoomTitle">' + esc(title) + '</b><small id="v393RoomSub">' + esc(sub) + '</small></div>' +
      '<button type="button" class="v381X" data-v381-act="closeRoom" aria-label="닫기">✕</button></div>';
    h += '<div class="v393RoomScroll" id="v393RoomScroll">';
    if (b) h += roomSummaryHtml(b);
    if (RM.role === 'owner' && b && (RM.status === 'requested' || RM.status === 'counter_proposed')) {
      h += '<div class="v381Row3" style="margin:6px 0"><button type="button" class="v381BtnSm appr" id="v381RoomAccept" data-v381-act="roomAccept">승낙 (확정 카드 발송)</button><button type="button" class="v381BtnSm rej" id="v381RoomReject" data-v381-act="roomReject">거절</button></div>';
      h += '<div class="v381BkNote v385RoomHint" id="v386RoomHint">대안 시간 제안은 예약 수신함에서 할 수 있어요</div>';
    }
    if (RM.role === 'owner' && b && RM.status === 'cancel_requested') {
      h += '<div class="v381Row3" style="margin:6px 0"><button type="button" class="v381BtnSm appr" id="v381RoomCancelApprove" data-v381-act="roomCancelApprove">취소 승인</button><button type="button" class="v381BtnSm rej" id="v381RoomCancelReject" data-v381-act="roomCancelReject">거절</button></div>';
      h += '<div class="v381BkNote v385RoomHint">손님이 부분 취소 구간에 취소 요청을 보냈어요 · 승인하면 취소가 확정되고 거절하면 예약이 유지돼요</div>';
    }
    h += '<div class="v381RoomMsgs v393RoomMsgs" id="v381RoomMsgs">' + roomMessagesHtml() + '</div>';
    h += '</div>';
    if (RM.err) h += '<div class="v381Err v393RoomErr" role="alert">' + esc(RM.err) + '</div>';
    if (RM.readOnly) h += '<div class="v381Note v393RoomRO">종료 후 7일이 지나 읽기 전용이에요 · 계속 연락하려면 친구 추가를 해 주세요</div>';
    else {
      h += '<div class="v381RoomInput v393RoomComposer"><input type="text" id="v381RoomText" class="v381Input" maxlength="1000" placeholder="메시지를 입력해 주세요" value="' + esc(RM.text) + '"><button type="button" class="v381BtnPri sm" id="v381RoomSend" data-v381-act="roomSend">보내기</button></div>';
    }
    overlay('v381RoomModal', h);
    var sh = qs('#v381RoomModal .v381Sheet'); if (sh) sh.classList.add('v393RoomSheet');
    scrollRoomBottom();
  }
  function roomSendClick() {
    if (RM.busy || RM.readOnly || !RM.roomId) return;
    var inp = el('v381RoomText'); var text = inp ? String(inp.value || '').trim() : String(RM.text || '').trim();
    if (!text) { RM.err = '보낼 메시지를 입력해 주세요'; renderRoomModal(); return; }
    RM.busy = true; RM.text = '';
    roomSend(RM.roomId, text).then(function (r) {
      RM.busy = false;
      if (r && r.ok) { RM.err = ''; RM.lastLoad = 0; try { if (window.jb389OwnerWin && jb389OwnerWin.noteRoomLast) jb389OwnerWin.noteRoomLast(RM.roomId, text, Date.now()); } catch (eNL) { } loadRoom(true); }
      else { RM.err = apiErrText(r, r && r.error === 'read_only' ? '종료 후 7일이 지나 읽기 전용이에요' : '메시지를 보내지 못했어요'); renderRoomModal(); }
    }, function () { RM.busy = false; RM.err = '메시지를 보내지 못했어요'; renderRoomModal(); });
  }
  function roomAction(act) {
    if (!RM.booking || RM.busy) return;
    RM.busy = true;
    bookingAction(RM.booking.bookingId, act, {}).then(function (r) {
      RM.busy = false;
      if (r && r.ok) {
        RM.err = ''; toast(act === 'accept' ? '승낙했어요 · 확정 카드를 보냈어요' : (act === 'cancel_approve' ? '취소 요청을 승인했어요 · 예약이 취소됐어요' : (act === 'cancel_reject' ? '취소 요청을 거절했어요 · 예약이 그대로 유지돼요' : '거절했어요')));
        RM.lastLoad = 0; loadRoom(true);
        try { if (O.step === 'home') loadOwnerBookings(); } catch (e0) { }
      } else {
        RM.err = (r && r.error === 'slot_full') ? '그 시간은 정원이 차서 승낙할 수 없어요. 대안 시간을 제안해 주세요'
          : (r && r.error === 'slot_closed') ? '그 시간은 마감됐어요. 대안 시간을 제안해 주세요'
            : (r && r.error === 'conflict') ? '이미 처리된 예약이에요' : apiErrText(r, '처리하지 못했어요');
        renderRoomModal();
      }
    }, function () { RM.busy = false; RM.err = '처리하지 못했어요'; renderRoomModal(); });
  }

  /* ------------------------------------------------------------------ *
   *  ④ 커뮤니티 업체 홍보 게시판 (공식 제휴사 = 실서버 실제 업체 · 일반 홍보 = 기기 저장)
   * ------------------------------------------------------------------ */
  var PROMO_SHOPS = null;
  /* v392 68·71번: 무료 홍보 게시판 — 워커 v78 /promo-posts 실서버 + 오프라인/비로그인 시 기기 저장 폴백 */
  var PR = { loaded: false, loading: false, items: [], mine: [], err: '', mineErr: '', mineLogged: false, formPhotos: [], seq: 0, busy: false };
  var LS_PROMO_REQ = 'jb392_promo_requests_v1';
  function localPromo() { var p = loadJson(LS.PROMO, null); if (!p || !Array.isArray(p.posts)) p = { posts: [] }; return p; }
  function normPost(p) {
    p = p || {};
    var photos = Array.isArray(p.photos) ? p.photos.filter(function (x) { return typeof x === 'string' && !!x; }).slice(0, 3) : [];
    var name = String(p.name || p.shopName || '');
    var region = String(p.region || p.city || '');
    var desc = String(p.desc || p.body || '');
    return {
      id: String(p.id || p.postId || p._id || ''), name: name, region: region, desc: desc,
      price: Number(p.price) || 0, priceText: String(p.priceText || ''), photos: photos,
      status: String(p.status || 'active'), mine: !!p.mine, ownerUid: String(p.ownerUid || ''),
      createdAt: Number(p.createdAt || 0),
      /* 구버전 로컬 데이터 호환 필드 */
      shopName: name, body: desc, city: region, category: String(p.category || 'shop'), categoryLabel: cleanCategoryLabel(p.categoryLabel)
    };
  }
  function promoCatOf(p) {
    p = p || {};
    var c = String(p.category || 'etc'); var lab = cleanCategoryLabel(p.categoryLabel);
    if (c === 'etc' && lab) return lab;
    return CATLAB[c] || lab || '기타';
  }
  function promoLocalItems() {
    var arr = localPromo().posts.slice(), out = [];
    for (var i = 0; i < arr.length; i++) { var n = normPost(arr[i]); n._local = true; n.mine = true; out.push(n); }
    return out;
  }
  function promoList() {
    if (PR.loaded) return PR.items.slice();
    return promoLocalItems().filter(function (x) { return x.status !== 'paused'; });
  }
  function promoPriceLabel(p) {
    p = p || {};
    var pt = String(p.priceText || '').trim();
    if (pt) return pt;
    if (Number(p.price) > 0) return comma(p.price);
    return '가격 문의';
  }
  function promoOneLine(t, n) { t = String(t || '').replace(/\s+/g, ' ').trim(); n = n || 46; return t.length > n ? t.slice(0, n) + '…' : t; }
  function promoErrByCode(r, fallback) {
    if (!r) return fallback || '처리하지 못했어요';
    if (r.error === 'permission_denied') return '권한이 꺼져 있어요';
    if (r.error === 'owner_required') return '사장님만 할 수 있어요';
    if (r.status === 401 || r.error === 'unauthorized') return 'BeeChat 로그인이 필요해요';
    if (r.error === 'not_found') return '홍보 글을 찾을 수 없어요';
    if (r.error === 'forbidden') return '내가 올린 글만 관리할 수 있어요';
    if (r.error === 'contact_not_allowed') {
      var cf = contactFieldLabel(r.field || r.detail || '');
      return (r.message ? String(r.message) : CONTACT_MSG) + (cf ? ' · 연락처가 들어간 항목: ' + cf + ' — 그 항목의 연락처를 지우고 다시 저장해 주세요' : '');
    }
    if (r.error === 'bad_fields') return r.message ? String(r.message) : '입력 내용을 다시 확인해 주세요';
    if (r.error === 'too_large' || r.status === 413) return apiErrText(r, '파일 용량이 커서 저장할 수 없어요');
    if (r.error === 'rate_limited') return '잠시 후 다시 시도해 주세요';
    if (r.error === 'offline') return '서버에 연결하지 못했어요';
    return fallback || apiErrText(r, '처리하지 못했어요');
  }
  function paintPromoIfOpen() {
    var p = el('v381PromoPanel'); if (p && !p.hidden) { p.innerHTML = promoPanelHtml(); p.hidden = false; }
  }
  var _promoLoadingOnce = false;
  function promoLoad(force) {
    if (!isLive()) {
      PR.loaded = false; PR.loading = false; PR.items = promoLocalItems(); PR.mine = []; PR.mineErr = ''; PR.mineLogged = false;
      paintPromoIfOpen(); return;
    }
    if (PR.loading && !force) return;
    var seq = (PR.seq = (Number(PR.seq) || 0) + 1);
    PR.loading = true;
    if (!PR.loaded) paintPromoIfOpen();
    promoPostsList(false).then(function (r) {
      if (seq !== PR.seq) return;
      PR.loading = false;
      if (r && r.ok) {
        var arr = r.posts || r.items || [], out = [];
        for (var i = 0; i < arr.length; i++) out.push(normPost(arr[i]));
        PR.items = out; PR.loaded = true; PR.err = '';
      } else {
        PR.loaded = false; PR.items = promoLocalItems(); PR.err = '서버에서 홍보 글을 불러오지 못해 기기에 저장된 글만 보여요';
      }
      paintPromoIfOpen();
    }, function () {
      if (seq !== PR.seq) return;
      PR.loading = false; PR.loaded = false; PR.items = promoLocalItems(); PR.err = '서버에 연결하지 못해 기기에 저장된 글만 보여요';
      paintPromoIfOpen();
    });
    if (sessionToken()) {
      promoPostsList(true).then(function (m) {
        if (seq !== PR.seq) return;
        if (m && m.ok) {
          var marr = m.posts || m.items || [], mo = [];
          for (var j = 0; j < marr.length; j++) { var np = normPost(marr[j]); np.mine = true; mo.push(np); }
          PR.mine = mo; PR.mineErr = ''; PR.mineLogged = true;
        } else if (m && (m.status === 401 || m.error === 'unauthorized')) { PR.mine = []; PR.mineLogged = false; PR.mineErr = ''; }
        else { PR.mineErr = promoErrByCode(m, '내 홍보 글을 불러오지 못했어요'); }
        paintPromoIfOpen();
      }, function () { if (seq !== PR.seq) return; PR.mineErr = '내 홍보 글을 불러오지 못했어요'; });
    } else { PR.mine = []; PR.mineLogged = false; }
  }
  function promoValidate(f, posts) {
    f = f || {};
    var name = String(f.name != null ? f.name : (f.shopName || '')).trim().slice(0, 60);
    var desc = String(f.desc != null ? f.desc : (f.body || '')).trim().slice(0, 500);
    var region = String(f.region != null ? f.region : (f.city || '')).trim().slice(0, 60);
    var priceText = String(f.priceText != null ? f.priceText : '').trim().slice(0, 60);
    var price = Number(f.price) || 0;
    var category = String(f.category || 'etc').trim().slice(0, 30) || 'etc';
    var categoryLabel = cleanCategoryLabel(f.categoryLabel);
    if (!name) return { ok: false, field: 'name', error: '가게 이름을 입력해 주세요' };
    if (!desc) return { ok: false, field: 'desc', error: '한 줄 소개를 입력해 주세요' };
    if (price < 0 || price > 100000000) return { ok: false, field: 'price', error: '금액은 0~100,000,000 사이로 입력해 주세요' };
    /* v384 ③(30번): 공개 본문 강화 필터 — 오탐(온라인: · deadline:) 없이 차단, 비공개 연락처는 별도 필드 */
    try {
      if (window.jb384Promo && typeof window.jb384Promo.validatePublic === 'function') {
        var vp = window.jb384Promo.validatePublic({ name: name, desc: desc, region: region, priceText: priceText, shopName: name, body: desc, city: region });
        if (vp && vp.ok === false) return { ok: false, field: 'contact', error: vp.error || CONTACT_MSG, match: vp.match || '' };
      }
    } catch (eVP) { }
    if (contactScore(name) || contactScore(desc) || contactScore(region) || contactScore(priceText)) return { ok: false, field: 'contact', error: CONTACT_MSG };
    posts = posts || [];
    var nlow = name.toLowerCase();
    for (var i = 0; i < posts.length; i++) {
      if (String(posts[i].name || posts[i].shopName || '').trim().toLowerCase() === nlow) return { ok: false, field: 'name', error: '업체당 홍보 글은 1개만 올릴 수 있어요.' };
    }
    var blow = desc.replace(/\s+/g, ' ').trim().toLowerCase();
    for (var j = 0; j < posts.length; j++) {
      if (String(posts[j].desc || posts[j].body || '').replace(/\s+/g, ' ').trim().toLowerCase() === blow) return { ok: false, field: 'desc', error: '같은 글은 반복해서 올릴 수 없어요.' };
    }
    return { ok: true, post: { name: name, region: region, desc: desc, price: price, priceText: priceText, category: category, categoryLabel: categoryLabel, photos: Array.isArray(f.photos) ? f.photos.slice(0, 3) : [] } };
  }
  /* 오프라인/비로그인 폴백 — 기기 저장(localStorage) 홍보 글 */
  function promoAdd(f) {
    var p = localPromo();
    var v = promoValidate(f, p.posts);
    if (!v.ok) return v;
    var post = v.post;
    post.id = 'pr_' + hex(12); post.createdAt = nowMs(); post.mine = true; post.status = 'active'; post.ratingAvg = null;
    post.shopName = post.name; post.body = post.desc; post.city = post.region; post.category = v.post.category || 'etc'; post.categoryLabel = v.post.categoryLabel || '';
    var priv = null;
    try {
      if (window.jb384Promo && typeof window.jb384Promo.savePrivate === 'function') {
        var pp = window.jb384Promo.pickPrivate(f);
        if (window.jb384Promo.savePrivate(post.id, pp)) { post.hasPrivateContact = true; priv = pp; }
      }
    } catch (ePV) { }
    p.posts.unshift(post);
    saveJson(LS.PROMO, p);
    return { ok: true, post: post, privateSaved: !!priv };
  }
  function promoOfficialHtml() {
    var h = '<div class="v381PromoHead"><b>공식 제휴사</b><span>실서버 등록 업체</span></div>'
      + '<p class="v381PromoPilot">1호점 1년 무료 · 2~5호점 6개월 무료 · 프리미엄 회원 전용 할인권이 붙어요</p>';
    var list = PROMO_SHOPS;
    if (list === null) return h + '<div class="v381Empty">업체를 불러오는 중…</div>';
    if (!list.length) return h + '<div class="v381Empty">아직 등록된 제휴사가 없어요 · 오너 모드에서 첫 가게를 등록해 보세요</div>';
    for (var i = 0; i < list.length; i++) {
      var s = list[i];
      if (String(s.status) === 'paused') continue;   /* v392 71번: 내려둔 가게는 공개 목록에서 숨김 */
      h += '<div class="v381PromoShop" data-shop="' + esc(s.shopId) + '">'
        + '<div class="v381ShopTop"><b>' + esc(s.name) + '</b>' + (isOfficialShop(s) ? '<span class="v381Tier">공식 제휴</span>' : '') + '</div>'
        + '<small>' + esc(catLabelOf(s) || '') + (s.region ? ' · ' + esc(s.region) : '') + '</small>'
        + (s.couponText ? '<div class="v381Coupon">프리미엄 회원 전용 할인권 · ' + esc(s.couponText) + '</div>' : '')
        + '<div class="v381CardLine">BeeChat 예약 · 디지털 명함 연동</div></div>';
    }
    return h;
  }
  /* v392 68번: 목록(바깥) 카드 — 대표 사진 + 가게 이름 + 지역 배지 + 한 줄 소개만 (금액 미노출) */
  function promoCardHtml(it) {
    var ph = it.photos && it.photos[0];
    var h = '<button type="button" class="v392PromoCard" data-v381-act="promoOpen" data-id="' + esc(it.id) + '">';
    h += '<span class="v392PromoThumb">' + (ph ? '<img src="' + esc(rmu398(ph)) + '" alt="" loading="lazy" onerror="try{window.v398ImgErr(this)}catch(e){}">' : '<em>' + esc(String(it.name || '홍').charAt(0)) + '</em>') + '</span>';
    h += '<span class="v392PromoInfo">';
    h += '<b class="v392PromoName">' + esc(it.name || '업체') + '</b>';
    h += '<span class="v392PromoRegion">' + esc(it.region || '지역 미입력') + '</span>';
    h += '<span class="v393PromoCat" data-cat="' + esc(String(it.category || '')) + '">' + esc(promoCatOf(it)) + '</span>';
    h += '<span class="v392PromoDesc">' + esc(promoOneLine(it.desc, 44)) + '</span>';
    h += '</span></button>';
    return h;
  }
  /* v392 71번: 내 글 카드 — [내려두기]/[다시 공개] · [삭제] */
  function promoMineCardHtml(it) {
    var paused = String(it.status) === 'paused';
    var h = '<div class="v392MyPost' + (paused ? ' paused' : '') + '" data-id="' + esc(it.id) + '">';
    h += '<div class="v392MyPostTop"><b>' + esc(it.name || '업체') + '</b><span class="v392PubBadge ' + (paused ? 'paused' : 'active') + '">' + (paused ? '내려둠 · 비공개' : '공개 중') + '</span></div>';
    h += '<div class="v392MyPostMeta">' + esc(it.region || '지역 미입력') + ' · ' + esc(promoOneLine(it.desc, 34)) + '</div>';
    h += '<div class="v392MyPostBtns">';
    h += paused ? '<button type="button" class="v392BtnSm" data-v381-act="promoResume" data-id="' + esc(it.id) + '">다시 공개</button>'
                : '<button type="button" class="v392BtnSm" data-v381-act="promoPause" data-id="' + esc(it.id) + '">내려두기</button>';
    h += '<button type="button" class="v392BtnSm v392DelBtn" data-v381-act="promoDelAsk" data-id="' + esc(it.id) + '">삭제</button>';
    h += '</div></div>';
    return h;
  }
  function promoPanelHtml() {
    var items = PR.loaded ? PR.items : promoList();
    var n = items.length;
    var h = '<div class="v276ph"><button type="button" class="v381BackBtn" id="v381PromoBack" data-v381-act="promoBack">← 돌아가기</button><h4>업체 홍보 게시판</h4></div>'
      + '<p class="v276hint">공식 제휴사와 무료 홍보 업체 소식을 나눠요 · 연락은 앱 안 디지털 명함과 예약 요청으로만 받아요</p>'
      + '<div id="v381PromoOfficial" class="v381PromoOfficial">' + promoOfficialHtml() + '</div>'
      + '<div class="v381PromoHead" style="margin-top:14px"><b>무료 홍보 게시판</b><span id="v381PromoCount">' + n + '개</span></div>'
      + '<p class="v381PromoNote">사진 1~3장 · 업체당 글 1개 · 외부 연락처(전화번호 · 카톡/라인 ID · 링크) 기재 금지 · 금액은 카드를 눌러 상세에서만 보여요</p>'
      + '<div class="v392PromoActions"><button type="button" class="v276btn" id="v381PromoWriteBtn" data-v381-act="promoWrite">업체 홍보 글쓰기</button><button type="button" class="v381BtnSm" id="v392PromoReload" data-v381-act="promoReload">새로고침</button></div>';
    if (PR.err) h += '<div class="v381Note err" id="v392PromoErr">' + esc(PR.err) + '</div>';
    if (PR.loading && !PR.loaded) h += '<div class="v381Empty">홍보 글을 불러오는 중…</div>';
    else if (!items.length) h += '<div class="v381Empty" id="v392PromoEmpty">아직 등록된 홍보 글이 없어요 · 첫 홍보 글을 올려 보세요</div>';
    else {
      h += '<div class="v392PromoGrid" id="v392PromoGrid">';
      for (var i = 0; i < items.length; i++) h += promoCardHtml(items[i]);
      h += '</div>';
    }
    /* 내 글 — ?mine=1 (내려두기/다시 공개/삭제) */
    h += '<div class="v392PromoMine" id="v392PromoMine">';
    h += '<div class="v381PromoHead" style="margin-top:14px"><b>내 글</b><span>내려두기 · 다시 공개 · 삭제</span></div>';
    if (!isLive()) h += '<div class="v381Empty">오프라인에서는 내 글 관리(내려두기 · 삭제)를 할 수 없어요 · 서버에 연결되면 열려요</div>';
    else if (!sessionToken()) h += '<div class="v381Empty">BeeChat 로그인하면 내가 올린 홍보 글을 내려두거나 삭제할 수 있어요</div>';
    else if (PR.mineErr) h += '<div class="v381Note err">' + esc(PR.mineErr) + '</div>';
    else if (!PR.mine.length) h += '<div class="v381Empty" id="v392PromoMineEmpty">아직 올린 홍보 글이 없어요</div>';
    else {
      h += '<div class="v392MineList" id="v392MineList">';
      for (var j = 0; j < PR.mine.length; j++) h += promoMineCardHtml(PR.mine[j]);
      h += '</div>';
    }
    h += '</div>';
    h += '<div class="v381PromoInfo" id="v381PromoInfo"><b>일반 업체 입점 안내</b><ul>'
      + '<li>최초 등록 · 문자 인증과 개설비 $1 (결제·SMS 실연동은 2단계)</li>'
      + '<li>월간 평점 3.5 이하 게시 제한 · 4.5 이상 제휴 연장</li>'
      + '<li>추천인 10명 소개 시 혜택</li></ul></div>';
    return h;
  }
  function ensurePromoPanel() {
    var old = el('v381PromoPanel'); if (old) return old;
    var anchor = el('v276SoonPanel'); if (!anchor || !anchor.parentNode) return null;
    var p = document.createElement('section'); p.id = 'v381PromoPanel'; p.className = 'v276panel'; p.hidden = true;
    p.innerHTML = promoPanelHtml();
    anchor.parentNode.insertBefore(p, anchor.nextSibling);
    return p;
  }
  function ensurePromoGrid() {
    try {
      var grid = el('v276Grid'); if (!grid) return;
      if (!el('v276IcoPromo')) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'v276item'; b.id = 'v276IcoPromo'; b.style.order = '9';
        b.innerHTML = '<span class="v276ico v276icoPromo" aria-hidden="true">🏪</span><span class="v276lab" id="v276LabPromo">업체 홍보</span>';
        b.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } openPromo(); });
        grid.appendChild(b);
      }
      ensurePromoPanel();
    } catch (e0) { }
  }
  function promoLoadShops() {
    return shopsList({}).then(function (r) {
      PROMO_SHOPS = (r && r.ok && r.shops) ? r.shops : [];
      var off = el('v381PromoOfficial'); if (off) off.innerHTML = promoOfficialHtml();
    }, function () { PROMO_SHOPS = []; var off = el('v381PromoOfficial'); if (off) off.innerHTML = promoOfficialHtml(); });
  }
  function openPromo() {
    try { if (window.jb276 && typeof jb276.showPanel === 'function') jb276.showPanel('promo'); } catch (e0) { }
    var p = ensurePromoPanel();
    if (p) { p.innerHTML = promoPanelHtml(); p.hidden = false; promoLoadShops(); promoLoad(true); }
  }
  function syncPromoPanel() {
    var p = el('v381PromoPanel'); if (!p) return;
    var panel = '';
    try { var st = window.jb276 && window.jb276.state; if (typeof st === 'function') st = st(); panel = st && st.panel ? String(st.panel) : ''; } catch (e0) { }
    if (panel === 'promo') {
      if (p.hidden) { p.innerHTML = promoPanelHtml(); p.hidden = false; promoLoadShops(); promoLoad(false); }
    } else if (!p.hidden) p.hidden = true;
  }
  function openPromoWarn() {
    overlay('v381PromoWarn',
      '<div class="v381Head"><b>업체 홍보 글쓰기 전 확인</b><button type="button" class="v381X" data-v381-act="closePromoWarn" aria-label="닫기">✕</button></div>'
      + '<p class="v381Sub">아래 주의사항에 동의해야 글을 쓸 수 있어요</p>'
      + '<ul class="v381WarnList">'
      + '<li>디지털 명함 필수 연동 — 연락은 앱 안 디지털 명함으로만 받아요</li>'
      + '<li>외부 연락처(전화번호 · 카톡/라인/왓츠앱 ID · 이메일 · 링크)를 적으면 제휴 자격이 박탈될 수 있어요</li>'
      + '<li>업체당 홍보 글은 1개만 · 같은 글을 반복해서 올릴 수 없어요</li>'
      + '<li>월간 평점 3.5 이하 업체는 게시가 제한되고 4.5 이상이면 제휴가 연장돼요</li>'
      + '<li>일반 업체 최초 등록은 문자 인증과 개설비 $1 이 들어가요 (결제·SMS 는 2단계)</li>'
      + '</ul>'
      + '<button type="button" class="v381BtnPri" id="v381PromoWarnAgree" data-v381-act="promoWarnAgree">동의하고 글쓰기</button>'
      + '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closePromoWarn">취소</button>');
  }
  function myCardOptions() {
    var arr = [];
    try { if (window.jb376Card && typeof jb376Card.loadMy === 'function') arr = jb376Card.loadMy() || []; } catch (e0) { arr = []; }
    var out = [];
    for (var i = 0; i < arr.length; i++) { if (arr[i] && arr[i].name) out.push({ id: String(arr[i].id), name: String(arr[i].name) + (arr[i].tagline ? ' · ' + arr[i].tagline : '') }); }
    if (!out.length) out.push({ id: 'card_me_default', name: myNickname() + ' 디지털 명함' });
    return out;
  }
  /* v392 68번: 홍보 글쓰기 — 워커 v78 계약(photos[1~3] · name≤60 · region≤60 · desc≤500 · priceText≤60 · price 0~1e8 · privateContact 분리) */
  function promoFormPhotosHtml() {
    var h = '';
    for (var i = 0; i < PR.formPhotos.length; i++) {
      h += '<span class="v392PfThumb"><img src="' + esc(rmu398(PR.formPhotos[i])) + '" alt="홍보 사진 ' + (i + 1) + '" onerror="try{window.v398ImgErr(this)}catch(e){}"><button type="button" data-v381-act="promoPhotoDel" data-i="' + i + '" aria-label="사진 삭제">✕</button></span>';
    }
    if (PR.formPhotos.length < 3) h += '<label class="v392PfAdd" id="v392PfAddLabel">+ 사진 추가 (' + PR.formPhotos.length + '/3)<input type="file" id="v392PromoPhotos" accept="image/*" multiple hidden></label>';
    return h;
  }
  function paintPromoFormPhotos() {
    var w = el('v392PfPhotosWrap'); if (w) w.innerHTML = promoFormPhotosHtml();
  }
  function handlePromoFormPhotos(files) {
    if (!files || !files.length) return;
    var all = Array.prototype.slice.call(files);
    var slots = Math.max(0, 3 - PR.formPhotos.length);
    var list = all.slice(0, slots);
    if (all.length > slots) toast(slots > 0 ? ('홍보 사진은 최대 3장까지예요 · ' + slots + '장만 더 추가돼요') : '홍보 사진은 최대 3장까지예요');
    var idx = 0;
    function next() {
      if (idx >= list.length) { paintPromoFormPhotos(); return; }
      var file = list[idx++];
      makeScaledPhoto(file, function (url) {
        if (url && url.indexOf('data:image/') === 0 && url.length <= 250000 && PR.formPhotos.length < 3) PR.formPhotos.push(url);
        else toast('사진을 줄이지 못했어요 — 다른 사진으로 다시 시도해 주세요');
        next();
      });
    }
    next();
  }
  function promoFormPhotoDel(i) {
    if (i >= 0 && i < PR.formPhotos.length) PR.formPhotos.splice(i, 1);
    paintPromoFormPhotos();
  }
  function openPromoForm() {
    PR.formPhotos = [];
    overlay('v381PromoForm',
      '<div class="v381Head"><b>업체 홍보 글쓰기</b><button type="button" class="v381X" data-v381-act="closePromoForm" aria-label="닫기">✕</button></div>'
      + '<p class="v381Sub">사진 1~3장을 넣고 가게 이름 · 지역 · 한 줄 소개를 적어 주세요 · 금액은 상세 화면에서만 보여요</p>'
      + '<div class="v381Fld"><span>사진 (1~3장 · 한 번에 여러 장 선택)</span><div id="v392PfPhotosWrap">' + promoFormPhotosHtml() + '</div></div>'
      + '<label class="v381Fld"><span>가게 이름 (필수 · 60자)</span><input type="text" id="v381PfName" maxlength="60" placeholder="예: 오션 스파"></label>'
      + '<label class="v381Fld"><span>지역 (도시 · 60자)</span><input type="text" id="v381PfCity" maxlength="60" placeholder="예: 방콕"></label>'
      + '<label class="v381Fld"><span>업종</span><select id="v381PfCategory">' + catOptions('etc') + '</select></label>'
      + '<label class="v381Fld" id="v393PfCatLabelWrap"><span>업종 이름 (기타 선택 시 · 30자)</span><input type="text" id="v381PfCategoryLabel" maxlength="30" placeholder="예: 렌터카, 다이빙, 사진관"></label>'
      + '<label class="v381Fld"><span>한 줄 소개 (필수 · 500자)</span><textarea id="v381PfBody" maxlength="500" rows="4" placeholder="외부 연락처 없이 앱 안 디지털 명함으로 연락받도록 적어 주세요"></textarea></label>'
      + '<div class="v381Row2"><label class="v381Fld"><span>금액 표시 (선택 · 60자)</span><input type="text" id="v381PfPriceText" maxlength="60" placeholder="예: 400 THB~"></label><label class="v381Fld"><span>금액 숫자 (선택)</span><input type="number" id="v381PfPrice" min="0" max="100000000" value="0"></label></div>'
      /* v384 ③(30번): 운영자 전용 비공개 연락처 입력칸(5개) — 공개 글에는 표시되지 않음 */
      + (function () { try { if (window.jb384Promo && typeof window.jb384Promo.formFieldsHtml === 'function') return window.jb384Promo.formFieldsHtml(); } catch (eFF) { } return ''; })()
      + '<div class="v381Err" id="v381PfErr" role="alert"></div>'
      + '<button type="button" class="v381BtnPri" id="v381PfSubmit" data-v381-act="promoSubmit">등록</button>'
      + '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closePromoForm">취소</button>');
  }
  function promoSubmitClick() {
    var er = el('v381PfErr');
    var f = { name: val('v381PfName') || '', region: val('v381PfCity') || '', desc: val('v381PfBody') || '', priceText: val('v381PfPriceText') || '', price: Number(val('v381PfPrice')) || 0, category: val('v381PfCategory') || 'etc', categoryLabel: cleanCategoryLabel(val('v381PfCategoryLabel') || '') };
    var priv = {};
    try { if (window.jb384Promo && typeof window.jb384Promo.readFormPrivate === 'function') priv = window.jb384Promo.readFormPrivate() || {}; } catch (eRP) { }
    var v = promoValidate(f, PR.loaded ? PR.items : promoList());
    if (!v.ok) { if (er) er.textContent = v.error; return; }
    if (!PR.formPhotos.length) { if (er) er.textContent = '사진을 1장 이상 올려 주세요'; return; }
    if (PR.busy) return;
    if (!isLive()) { if (er) { er.innerHTML = 'BeeChat 로그인 후 홍보 글을 쓸 수 있어요 <button type="button" class="v381BtnXs" data-v381-bk="loginGo">로그인하기</button>'; } return; }
    var payload = { name: v.post.name, region: v.post.region, desc: v.post.desc, priceText: v.post.priceText, price: v.post.price, category: v.post.category, categoryLabel: v.post.categoryLabel, photos: PR.formPhotos.slice(0, 3) };
    var hasPriv = false; for (var pk in priv) if (Object.prototype.hasOwnProperty.call(priv, pk) && priv[pk]) hasPriv = true;
    if (hasPriv) payload.privateContact = priv;
    var finish = function (okPost, localOnly) {
      try { if (window.jb384Promo && typeof window.jb384Promo.clearFormPrivate === 'function') window.jb384Promo.clearFormPrivate(); } catch (eCP) { }
      if (okPost && okPost.id && hasPriv) { try { window.jb384Promo.savePrivate(okPost.id, priv); } catch (eSP) { } }
      closeOverlay('v381PromoForm');
      PR.formPhotos = [];
      if (localOnly) { PR.loaded = false; PR.items = promoLocalItems(); PR.err = ''; paintPromoIfOpen(); }
      else { promoLoad(true); }
      toast('업체 홍보 글을 올렸어요');
      b385Haptic(20);
    };
    if (isLive()) {
      PR.busy = true;
      promoPostCreate(payload).then(function (r) {
        PR.busy = false;
        if (r && r.ok) { finish(normPost(r.post || r), false); }
        else { if (er) er.textContent = promoErrByCode(r, '홍보 글을 올리지 못했어요'); }
      }, function () {
        PR.busy = false;
        /* 네트워크 실패 시에만 기기 저장으로 폴백 */
        var lr = promoAdd({ name: payload.name, region: payload.region, desc: payload.desc, price: payload.price, priceText: payload.priceText, category: payload.category, categoryLabel: payload.categoryLabel, photos: payload.photos });
        if (lr.ok) {
          try { var lp = localPromo(); for (var i = 0; i < lp.posts.length; i++) if (lp.posts[i].id === lr.post.id) lp.posts[i].photos = payload.photos.slice(0, 3); saveJson(LS.PROMO, lp); } catch (eLP) { }
          finish(lr.post, true);
        } else if (er) er.textContent = '서버에 연결하지 못했어요 · 잠시 후 다시 시도해 주세요';
      });
      return;
    }
    var lr2 = promoAdd({ name: payload.name, region: payload.region, desc: payload.desc, price: payload.price, priceText: payload.priceText, category: payload.category, categoryLabel: payload.categoryLabel, photos: payload.photos });
    if (!lr2.ok) { if (er) er.textContent = lr2.error; return; }
    try { var lp2 = localPromo(); for (var j = 0; j < lp2.posts.length; j++) if (lp2.posts[j].id === lr2.post.id) lp2.posts[j].photos = payload.photos.slice(0, 3); saveJson(LS.PROMO, lp2); } catch (eLP2) { }
    finish(lr2.post, true);
  }
  function promoFind(id) {
    var all = (PR.loaded ? PR.items : []).concat(PR.mine || []);
    for (var i = 0; i < all.length; i++) if (String(all[i].id) === String(id)) return all[i];
    var loc = promoLocalItems(); for (var j = 0; j < loc.length; j++) if (String(loc[j].id) === String(id)) return loc[j];
    return null;
  }
  function promoDetailHtml(p, loading) {
    var h = headHtml('홍보 글' + (p && p.name ? ' · ' + p.name : ''), 'closePromoDetail');
    if (loading) return h + '<div class="v381Empty">홍보 글을 불러오는 중…</div>';
    if (!p) return h + '<div class="v381Empty">홍보 글을 찾을 수 없어요</div>';
    var phs = p.photos || [];
    h += '<div class="v392PromoGallery" id="v392PromoGallery" data-n="' + phs.length + '">';
    if (phs.length) { for (var i = 0; i < phs.length; i++) h += '<div class="v392PromoShot"><img src="' + esc(rmu398(phs[i])) + '" alt="홍보 사진 ' + (i + 1) + '" onerror="try{window.v398ImgErr(this)}catch(e){}"></div>'; }
    else h += '<div class="v392PromoShot v392PromoShotPh"><em>' + esc(String(p.name || '홍').charAt(0)) + '</em></div>';
    h += '</div>';
    h += '<div class="v392PromoDHead"><h3 id="v392PromoDName">' + esc(p.name || '업체') + '</h3><span class="v392PromoRegion">' + esc(p.region || '지역 미입력') + '</span><span class="v393PromoCat v393PromoCatD" data-cat="' + esc(String(p.category || '')) + '">' + esc(promoCatOf(p)) + '</span></div>';
    h += '<p class="v392PromoDDesc" id="v392PromoDDesc">' + esc(p.desc || '').replace(/\n/g, '<br>') + '</p>';
    /* v392 68번: 금액은 상세 화면에서만 노출 */
    h += '<div class="v392PromoPrice" id="v392PromoPrice"><small>가격</small><b>' + esc(promoPriceLabel(p)) + '</b></div>';
    h += '<div class="v392PromoInfoNote">무료 홍보 업체예요 · 실시간 빈자리와 1:1 채팅 문의는 없어요 · 예약 요청을 보내면 사장님 확인 후 수락 또는 불가를 알려 드려요</div>';
    if (p.mine) {
      /* v394: 작성자 본인 홍보 글 — [받은 요청 N] 버튼 + 요청함 목록 시트 */
      var rqN = (PR.reqCount && PR.reqCount[p.id] != null) ? Number(PR.reqCount[p.id]) : null;
      h += '<div class="v394ReqInboxBar" id="v394ReqInboxBar"><button type="button" class="v381BtnSm v394ReqInboxBtn" id="v394ReqInboxBtn" data-v381-act="promoReqInbox" data-id="' + esc(p.id) + '">받은 요청' + (rqN != null ? ' <b id="v394ReqCount">' + rqN + '</b>' : ' <b id="v394ReqCount">-</b>') + '</button>' +
        '<span class="v394ReqInboxHint">예약 요청을 수락하거나 불가로 알려 줄 수 있어요</span></div>';
      h += '<div class="v394ReqInboxList" id="v394ReqInboxList" hidden></div>';
    } else if (!isLive()) {
      h += '<div class="v394LoginBox" id="v394PromoLoginBox"><span>예약 요청을 보내려면 BeeChat 로그인이 필요해요</span><button type="button" class="v381BtnSm" data-v381-bk="loginGo">로그인하기</button></div>';
    }
    h += '<div class="v392ReqBox" id="v392ReqBox"><b>예약 요청</b>';
    h += '<label class="v381Fld"><span>품목 (필수 · 60자)</span><input type="text" id="v392ReqItem" maxlength="60" placeholder="예: 타이 마사지 60분"></label>';
    h += '<div class="v381Row2"><label class="v381Fld"><span>희망 날짜</span><input type="date" id="v392ReqDate" min="' + todayStr() + '"></label><label class="v381Fld"><span>희망 시간</span><input type="time" id="v392ReqTime"></label></div>';
    h += '<div class="v381Row2"><label class="v381Fld"><span>인원 (1~10명)</span><input type="number" id="v392ReqParty" min="1" max="10" value="2"></label><label class="v381Fld"><span>요청 메모 (선택 · 200자)</span><input type="text" id="v392ReqNoteInput" maxlength="200" placeholder="예: 아이 동반 · 조용한 자리"></label></div>';
    h += '<button type="button" class="v381BtnPri" id="v392ReqSubmit" data-v381-act="promoReqSubmit" data-id="' + esc(p.id) + '">예약 요청 보내기</button>';
    h += '<div class="v392ReqNote" id="v392ReqNote"></div></div>';
    return h;
  }
  function openPromoDetail(id) {
    id = String(id || ''); if (!id) return;
    var p = promoFind(id);
    overlay('v392PromoDetail', promoDetailHtml(p, !p));
    if (isLive()) {
      promoPostGet(id).then(function (r) {
        var sh = el('v392PromoDetail'); if (!sh || sh.hidden) return;
        if (r && r.ok) {
          var sp = normPost(r.post || r.item || r);
          if (sp.mine || (p && p.mine) || String((r.post || r.item || r).ownerUid || '') === myUidSafe()) sp.mine = true;
          overlay('v392PromoDetail', promoDetailHtml(sp, false));
          if (sp.mine) refreshPromoReqCount(sp.id);
        } else if (!p) overlay('v392PromoDetail', promoDetailHtml(null, false));
      }, function () { if (!p) overlay('v392PromoDetail', promoDetailHtml(null, false)); });
    }
  }
  function myUidSafe() {
    try { var p = ch3Profile(); return String((p && (p.userId || p.uid || p.id)) || ''); } catch (e0) { }
    return '';
  }
  function promoReqErr(r) {
    if (!r) return '예약 요청을 보내지 못했어요';
    if (r.status === 401 || r.error === 'unauthorized') return 'BeeChat 로그인이 필요해요';
    if (r.status === 404 || r.error === 'not_found') return '없는 글이거나 비공개된 홍보 글이에요';
    if (r.error === 'self_request') return '내가 올린 홍보 글에는 예약 요청을 보낼 수 없어요';
    if (r.error === 'rate_limited') return '잠시 후 다시 시도해 주세요';
    if (r.error === 'bad_fields') return r.message ? String(r.message) : '입력 내용을 다시 확인해 주세요';
    if (r.error === 'network' || r.status === 0) return '인터넷 연결을 확인해 주세요';
    return r.message ? String(r.message) : '예약 요청을 보내지 못했어요';
  }
  /* v394 워커 v79: 무료 홍보 예약 요청 — Bearer POST /promo-posts/:id/request (로컬 저장 단독 금지) */
  function promoReqSubmit(id) {
    var note = el('v392ReqNote');
    var item = val('v392ReqItem'), date = val('v392ReqDate'), time = val('v392ReqTime'), party = Number(val('v392ReqParty')) || 1, memo = val('v392ReqNoteInput') || '';
    var err = '';
    if (!String(item || '').trim()) err = '품목을 입력해 주세요';
    else if (!date || !validDate(date)) err = '희망 날짜를 선택해 주세요';
    else if (!time || !validTime(time)) err = '희망 시간을 선택해 주세요';
    else if (!(party >= 1 && party <= 10)) err = '인원은 1~10명까지예요';
    else if (String(memo).length > 200) err = '요청 메모는 200자까지예요';
    if (err) { if (note) { note.className = 'v392ReqNote err'; note.textContent = err; } return; }
    if (!isLive()) {
      if (note) { note.className = 'v392ReqNote err'; note.innerHTML = '예약 요청을 보내려면 BeeChat 로그인이 필요해요 <button type="button" class="v381BtnXs" data-v381-bk="loginGo">로그인하기</button>'; }
      return;
    }
    if (PR.reqBusy) return;
    PR.reqBusy = true;
    if (note) { note.className = 'v392ReqNote'; note.textContent = '예약 요청을 보내는 중…'; }
    var p = promoFind(id) || {};
    var payload = { itemName: String(item).trim().slice(0, 60), itemId: String(p.itemId || ''), date: date, time: time, party: party, note: String(memo).trim().slice(0, 200) };
    try { var card = myUserCard(); if (card) payload.card = card; } catch (eC) { }
    promoPostRequest(id, payload).then(function (r) {
      PR.reqBusy = false;
      if (r && r.ok) {
        var rq = r.request || {};
        if (note) { note.className = 'v392ReqNote ok'; note.textContent = '예약 요청을 보냈어요 · ' + (rq.date || date) + ' ' + (rq.time || time) + ' · ' + (rq.partySize || party) + '명 · 사장님 확인 후 수락 또는 불가를 알려 드려요'; }
        toast('예약 요청을 보냈어요'); b385Haptic(20);
      } else {
        var msg = promoReqErr(r);
        if (note) {
          if (r && (r.status === 401 || r.error === 'unauthorized')) note.innerHTML = msg + ' <button type="button" class="v381BtnXs" data-v381-bk="loginGo">로그인하기</button>';
          else note.textContent = msg;
          note.className = 'v392ReqNote err';
        }
      }
    }, function () {
      PR.reqBusy = false;
      if (note) { note.className = 'v392ReqNote err'; note.textContent = '서버에 연결하지 못했어요 · 잠시 후 다시 시도해 주세요'; }
    });
  }
  /* v394: 홍보 글 작성자 요청함 — GET /promo-posts/:id/requests · PATCH /promo-posts/:id/requests/:reqId */
  function refreshPromoReqCount(id) {
    if (!isLive() || !id) return;
    promoPostRequests(id).then(function (r) {
      if (r && r.ok) {
        var arr = r.requests || r.items || [];
        PR.reqCount = PR.reqCount || {}; PR.reqCount[id] = arr.length;
        var c = el('v394ReqCount'); if (c) c.textContent = String(arr.length);
        PR.reqCache = PR.reqCache || {}; PR.reqCache[id] = arr;
      }
    }, function () { });
  }
  function promoReqStatusLab(st) {
    st = String(st || 'pending');
    if (st === 'accept' || st === 'accepted' || st === 'approved') return '수락됨';
    if (st === 'reject' || st === 'rejected') return '불가';
    return '대기 중';
  }
  function promoReqListHtml(id) {
    var arr = (PR.reqCache && PR.reqCache[id]) || null;
    if (arr === null) return '<div class="v394ReqEmpty">받은 요청을 불러오는 중…</div>';
    if (!arr.length) return '<div class="v394ReqEmpty" id="v394ReqEmpty">아직 받은 예약 요청이 없어요</div>';
    var h = '';
    for (var i = 0; i < arr.length; i++) {
      var q = arr[i] || {};
      var st = String(q.status || 'pending');
      var done = (st === 'accept' || st === 'accepted' || st === 'approved' || st === 'reject' || st === 'rejected');
      var qid = String(q.requestId || q.reqId || q.id || '');
      h += '<div class="v394ReqItem" data-req="' + esc(qid) + '" data-status="' + esc(st) + '">';
      h += '<div class="v394ReqTop"><b>' + esc(q.itemName || q.item || '예약 요청') + '</b><span class="v394ReqSt st-' + esc(st) + '">' + esc(promoReqStatusLab(st)) + '</span></div>';
      h += '<div class="v394ReqMeta">' + esc(q.date || '') + ' ' + esc(q.time || '') + ' · ' + esc(String(q.partySize || q.party || 1)) + '명' + (q.note ? ' · ' + esc(q.note) : '') + '</div>';
      if (q.card && q.card.name) h += '<div class="v394ReqMeta">신청자 · ' + esc(q.card.name) + '</div>';
      if (q.message) h += '<div class="v394ReqMeta">답장 · ' + esc(q.message) + '</div>';
      if (!done && qid) {
        h += '<div class="v394ReqActs"><button type="button" class="v381BtnSm appr" data-v381-act="promoReqAct" data-id="' + esc(id) + '" data-req="' + esc(qid) + '" data-status="accept">수락</button>' +
          '<button type="button" class="v381BtnSm rej" data-v381-act="promoReqAct" data-id="' + esc(id) + '" data-req="' + esc(qid) + '" data-status="reject">불가</button></div>';
      }
      h += '</div>';
    }
    return h;
  }
  function openPromoReqInbox(id) {
    var box = el('v394ReqInboxList');
    if (!box) return;
    PR.reqOpen = PR.reqOpen === id ? '' : id;
    if (!PR.reqOpen) { box.hidden = true; box.innerHTML = ''; return; }
    box.hidden = false; box.innerHTML = promoReqListHtml(id);
    if (!isLive()) return;
    promoPostRequests(id).then(function (r) {
      if (r && r.ok) {
        var arr = r.requests || r.items || [];
        PR.reqCache = PR.reqCache || {}; PR.reqCache[id] = arr;
        PR.reqCount = PR.reqCount || {}; PR.reqCount[id] = arr.length;
        var c = el('v394ReqCount'); if (c) c.textContent = String(arr.length);
        var b2 = el('v394ReqInboxList'); if (b2 && PR.reqOpen === id) { b2.hidden = false; b2.innerHTML = promoReqListHtml(id); }
      } else {
        var b3 = el('v394ReqInboxList'); if (b3) b3.innerHTML = '<div class="v394ReqEmpty err">' + esc(promoErrByCode(r, '받은 요청을 불러오지 못했어요')) + '</div>';
      }
    }, function () { var b4 = el('v394ReqInboxList'); if (b4) b4.innerHTML = '<div class="v394ReqEmpty err">서버에 연결하지 못했어요</div>'; });
  }
  function promoReqAct(id, reqId, status) {
    if (!isLive() || !id || !reqId) return;
    if (PR.reqBusy) return; PR.reqBusy = true;
    promoPostRequestAct(id, reqId, { status: String(status) === 'accept' ? 'accept' : 'reject' }).then(function (r) {
      PR.reqBusy = false;
      if (r && r.ok) {
        try { toast(String(status) === 'accept' ? '예약 요청을 수락했어요' : '예약 요청을 불가로 알렸어요'); b385Haptic(20); } catch (eT) { }
        var arr = (PR.reqCache && PR.reqCache[id]) || [];
        for (var i = 0; i < arr.length; i++) { if (String(arr[i].requestId || arr[i].reqId || arr[i].id || '') === String(reqId)) { arr[i].status = String(status) === 'accept' ? 'accept' : 'reject'; arr[i].message = (r.request && r.request.message) || arr[i].message || ''; } }
        var box = el('v394ReqInboxList'); if (box && PR.reqOpen === id) { box.hidden = false; box.innerHTML = promoReqListHtml(id); }
      } else {
        try { toast(promoErrByCode(r, '요청을 처리하지 못했어요')); } catch (eT2) { }
      }
    }, function () { PR.reqBusy = false; try { toast('서버에 연결하지 못했어요'); } catch (eT3) { } });
  }
  function promoSetStatus(id, status) {
    id = String(id || ''); if (!id) return;
    if (!isLive()) { toast('서버에 연결해야 상태를 바꿀 수 있어요'); return; }
    status = String(status) === 'paused' ? 'paused' : 'active';
    promoPostPatch(id, status).then(function (r) {
      if (r && r.ok) {
        for (var i = 0; i < PR.mine.length; i++) if (String(PR.mine[i].id) === id) PR.mine[i].status = status;
        for (var j = 0; j < PR.items.length; j++) if (String(PR.items[j].id) === id) PR.items[j].status = status;
        toast(status === 'paused' ? '홍보 글을 내려뒀어요 · 다시 공개할 수 있어요' : '홍보 글을 다시 공개했어요');
        b385Haptic(20);
        promoLoad(true);
      } else toast(promoErrByCode(r, '상태를 바꾸지 못했어요'));
    }, function () { toast('서버에 연결하지 못했어요'); });
  }
  function openPromoDelConfirm(id) {
    id = String(id || ''); if (!id) return;
    var p = promoFind(id) || {};
    overlay('v392PromoDelModal',
      headHtml('홍보 글 삭제 확인', 'promoDelNo')
      + '<p class="v381Sub">「' + esc(p.name || '홍보 글') + '」 홍보 글을 정말 삭제할까요?</p>'
      + '<ul class="v381WarnList"><li>삭제하면 목록에서 사라지고 되돌릴 수 없어요</li></ul>'
      + '<div class="v381Row2"><button type="button" class="v381BtnSm" id="v392PromoDelNo" data-v381-act="promoDelNo">취소</button><button type="button" class="v381BtnSm rej" id="v392PromoDelYes" data-v381-act="promoDelYes" data-id="' + esc(id) + '">삭제 확정</button></div>');
  }
  function promoDeleteConfirm(id) {
    id = String(id || ''); if (!id) return;
    if (!isLive()) { closeOverlay('v392PromoDelModal'); toast('서버에 연결해야 삭제할 수 있어요'); return; }
    promoPostDelete(id).then(function (r) {
      if (r && r.ok) {
        var nm = [], j; for (j = 0; j < PR.mine.length; j++) if (String(PR.mine[j].id) !== id) nm.push(PR.mine[j]); PR.mine = nm;
        var ni = []; for (j = 0; j < PR.items.length; j++) if (String(PR.items[j].id) !== id) ni.push(PR.items[j]); PR.items = ni;
        closeOverlay('v392PromoDelModal'); closeOverlay('v392PromoDetail');
        toast('홍보 글을 삭제했어요'); b385Haptic(25);
        promoLoad(true);
      } else { closeOverlay('v392PromoDelModal'); toast(promoErrByCode(r, '홍보 글을 삭제하지 못했어요')); }
    }, function () { closeOverlay('v392PromoDelModal'); toast('서버에 연결하지 못했어요'); });
  }

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v381Css')) return;
      var st = document.createElement('style'); st.id = 'v381Css';
      st.textContent =
        '.v381Overlay{position:fixed;inset:0;z-index:100060;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v381Overlay[hidden]{display:none !important}' +
        '.v381Sheet{width:100%;max-width:460px;max-height:92dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:12px 14px calc(18px + env(safe-area-inset-bottom,0px));box-sizing:border-box}' +
        'html[data-theme="dark"] .v381Sheet{background:#1D212A;color:#F2F4F8}' +
        '.v381Sheet *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v381Head{display:flex;align-items:center;gap:8px;padding:2px 2px 10px;border-bottom:1px solid rgba(128,128,128,.22);margin-bottom:10px}' +
        '.v381Head b{flex:1;min-width:0;font-size:15px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v381X{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v381Sub{margin:0 2px 10px;font-size:12px;font-weight:700;color:#5B6472;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v381Sub{color:#AAB3C2}' +
        '.v381Fld{display:flex;flex-direction:column;gap:4px;margin:0 0 8px;min-width:0}' +
        '.v381Fld span{font-size:11.5px;font-weight:900;color:#5B6472}' +
        'html[data-theme="dark"] .v381Fld span{color:#AAB3C2}' +
        '.v381Fld input,.v381Fld textarea,.v381Input,.v381Sheet select{width:100%;min-height:42px;padding:8px 10px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:700;outline:none}' +
        '.v381Fld textarea{min-height:76px;resize:vertical}' +
        '.v381Row2{display:flex;gap:8px}.v381Row2>*{flex:1 1 0;min-width:0}' +
        '.v381Row3{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0}.v381Row3 .v381BtnSm,.v381Row3 .v381BtnXs,.v381Row3 .v381BtnPri{flex:1 1 auto}' +
        '.v381Chk{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:800;margin:4px 0 8px;cursor:pointer}' +
        '.v381Chk input{width:18px;height:18px;accent-color:#F59E0B}' +
        '.v381BtnPri{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:46px;border-radius:14px;border:1.5px solid #b45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;margin:4px 0 8px;padding:0 12px}' +
        '.v381BtnPri.sm{width:auto;min-height:38px;padding:0 14px;font-size:12.5px;margin:0}' +
        '.v381BtnSm{min-height:40px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v381BtnSm.appr{border-color:#16A34A;color:#166534;background:#F0FDF4}' +
        '.v381BtnSm.rej{border-color:#DC2626;color:#991B1B}' +
        '.v381BtnSm.msg{border-color:#2563EB;color:#1D4ED8}' +
        'html[data-theme="dark"] .v381BtnSm.appr{background:#052e16;color:#bbf7d0}' +
        'html[data-theme="dark"] .v381BtnSm.rej{color:#fca5a5}' +
        'html[data-theme="dark"] .v381BtnSm.msg{color:#93c5fd}' +
        '.v381BtnXs{min-height:32px;padding:0 9px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v381BtnXs:disabled,.v381BtnSm:disabled{opacity:.45}' +
        '.v381PremBadge{padding:2px 7px;border-radius:999px;background:#2563EB;color:#fff;font-size:10px;font-weight:900}' +
        '.v381Err{min-height:16px;font-size:12px;font-weight:800;color:#C81E1E;margin:2px 2px 6px;line-height:1.4}' +
        'html[data-theme="dark"] .v381Err{color:#FF8A8A}' +
        '.v381Note{font-size:12px;font-weight:800;color:#166534;background:#ECFDF5;border:1px solid #86EFAC;border-radius:11px;padding:8px 10px;margin:4px 0 8px;line-height:1.4}' +
        '.v381Note.err{color:#991B1B;background:#FEF2F2;border-color:#FCA5A5}' +
        'html[data-theme="dark"] .v381Note{background:#052e16;color:#bbf7d0;border-color:#166534}' +
        'html[data-theme="dark"] .v381Note.err{background:#3b0a0a;color:#fecaca;border-color:#7f1d1d}' +
        '.v381ListHead{display:flex;align-items:center;gap:8px;margin:10px 0 6px;font-size:13px}' +
        '.v381ListHead span{margin-left:auto;font-size:11.5px;font-weight:900;color:#5B6472}' +
        '.v381List,.v381ShopList,.v381MineList,.v381OwnerBks{display:flex;flex-direction:column;gap:8px}' +
        '.v381Empty{padding:16px 8px;text-align:center;font-size:12px;font-weight:800;color:#6B7280;line-height:1.5}' +
        '.v381EmptyBox{padding:18px 12px;text-align:center;font-size:12.5px;font-weight:800;color:#4B5563;border:1.5px dashed rgba(128,128,128,.4);border-radius:14px;line-height:1.7}' +
        '.v381EmptyBox .v381BtnSm{margin-top:8px}' +
        'html[data-theme="dark"] .v381EmptyBox{color:#BAC2CF}' +
        '.v381MsgItem{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v381MsgTop,.v381BkTop{display:flex;align-items:center;gap:8px}.v381MsgTop span,.v381BkTop span{margin-left:auto;font-size:11px;font-weight:900;color:#B45309}' +
        '.v381MsgTxt{font-size:12.5px;font-weight:700;line-height:1.4;white-space:pre-wrap;word-break:break-word}' +
        '.v381MsgMeta{font-size:10.5px;font-weight:800;color:#6B7280}' +
        '.v381MsgItem .v381BtnSm{align-self:flex-end}' +
        /* 오너 */
        '.v381OwnerBar{display:flex;align-items:center;gap:8px;margin:0 0 8px}' +
        '.v381PreviewTag{font-size:11px;font-weight:900;color:#B45309}' +
        '.v381ShopCard{border:1.5px solid rgba(128,128,128,.28);border-radius:14px;padding:10px 11px;display:flex;flex-direction:column;gap:5px}' +
        '.v381ShopCard.on{border-color:#F59E0B;background:rgba(255,212,59,.08)}' +
        '.v381ShopTop{display:flex;align-items:center;gap:6px}.v381ShopTop b{flex:1;min-width:0;font-size:14px;font-weight:900}' +
        '.v381Tier{padding:1px 7px;border-radius:999px;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;font-size:10px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] .v381Tier{background:#78350f;color:#fde68a}' +
        '.v381ShopCard small,.v381PromoShop small{font-size:11px;font-weight:800;color:#5B6472}' +
        'html[data-theme="dark"] .v381ShopCard small{color:#AAB3C2}' +
        '.v381ShopCard p{margin:0;font-size:12px;font-weight:700;line-height:1.4}' +
        '.v381Coupon{font-size:11px;font-weight:900;color:#7C2D12;background:#FFEDD5;border-radius:9px;padding:4px 8px}' +
        'html[data-theme="dark"] .v381Coupon{background:#431407;color:#fed7aa}' +
        '.v381CardLine{font-size:11px;font-weight:800;color:#1D4ED8}' +
        'html[data-theme="dark"] .v381CardLine{color:#93c5fd}' +
        '.v381OwnerCard{border:1.5px solid #F59E0B;border-radius:14px;padding:10px 11px;margin-bottom:8px;display:flex;flex-direction:column;gap:4px}' +
        '.v381Tabs{display:flex;gap:6px;margin:8px 0;flex-wrap:wrap}' +
        '.v381Tab{flex:1 1 40%;min-height:40px;border-radius:11px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v381Tab.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v381Tab.on{background:#4a3506;color:#fde68a}' +
        '.v381PhotoGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-bottom:8px}' +
        '.v381PhotoWrap{position:relative;border-radius:12px;overflow:hidden;aspect-ratio:4/3;background:rgba(128,128,128,.12)}' +
        '.v381Photo{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v381PhotoDel{position:absolute;top:4px;right:4px;width:24px;height:24px;border-radius:50%;border:0;background:rgba(0,0,0,.6);color:#fff;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v381PhotoAdd{display:flex;align-items:center;justify-content:center;border-radius:12px;border:1.5px dashed rgba(128,128,128,.5);min-height:70px;font-size:12px;font-weight:900;color:#5B6472;cursor:pointer;aspect-ratio:4/3}' +
        '.v381Photos{display:flex;gap:6px;overflow-x:auto;padding:6px 0;scroll-snap-type:x mandatory}' +
        '.v381PhotoBig{flex:0 0 86%;max-height:230px;border-radius:14px;object-fit:cover;scroll-snap-align:center;background:rgba(128,128,128,.12)}' +
        '.v381PhotoEmpty{padding:18px 8px;text-align:center;font-size:11.5px;font-weight:800;color:#6B7280;border:1.5px dashed rgba(128,128,128,.4);border-radius:12px;margin-top:6px}' +
        '.v381SecTtl{display:flex;align-items:baseline;gap:8px;font-size:12.5px;margin:6px 0 4px}' +
        '.v381SecTtl span{font-size:11px;font-weight:700;color:#5B6472}' +
        '.v381ChipRow{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 6px}' +
        '.v381SecChip{min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v381SecChip.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v381SecChip.on{background:#4a3506;color:#fde68a}' +
        '.v381AddRow{display:flex;gap:6px;margin:4px 0 8px}.v381AddRow .v381Input{flex:1}' +
        '.v381SecEditor{display:flex;flex-direction:column;gap:6px;border-top:1px dashed rgba(128,128,128,.35);padding-top:8px;margin-top:4px}' +
        '.v381ItemCard{border:1.5px solid rgba(128,128,128,.25);border-radius:13px;padding:8px 9px;display:flex;flex-direction:column;gap:4px}' +
        '.v381ItemGrid3{display:flex;gap:6px}.v381ItemGrid3>*{flex:1 1 0;min-width:0}' +
        '.v381ItemPick{display:flex;flex-direction:column;gap:6px}' +
        '.v381ItemPickCard{text-align:left;border:1.5px solid rgba(128,128,128,.3);border-radius:13px;padding:9px 11px;background:transparent;color:inherit;font-family:inherit;display:flex;flex-direction:column;gap:2px;cursor:pointer}' +
        '.v381ItemPickCard b{font-size:13px;font-weight:900}.v381ItemPickCard small{font-size:11.5px;font-weight:800;color:#5B6472}.v381ItemPickCard span{font-size:11px;font-weight:700;color:#6B7280}' +
        '.v381ItemPickCard.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v381ItemPickCard.on{background:#4a3506;color:#fde68a}' +
        '.v381Cal{border:1.5px solid rgba(128,128,128,.25);border-radius:14px;padding:8px 8px 6px;margin:4px 0}' +
        '.v381CalHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px}.v381CalHead b{font-size:13px;font-weight:900}' +
        '.v381CalGrid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:3px}' +
        '.v381CalWd{text-align:center;font-size:10.5px;font-weight:900;color:#6B7280;padding:2px 0}' +
        '.v381CalBlank{min-height:34px}' +
        '.v381CalDay{min-height:34px;border-radius:9px;border:1.5px solid transparent;background:rgba(128,128,128,.08);color:inherit;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer;position:relative}' +
        '.v381CalDay.has{border-color:#86EFAC;background:#ECFDF5;color:#166534}' +
        '.v381CalDay.avail{border-color:#16A34A}' +
        '.v381CalDay.on{border-color:#F59E0B;background:#FFD43B;color:#2B1D00}' +
        '.v381CalDay:disabled{opacity:.3}' +
        'html[data-theme="dark"] .v381CalDay.has{background:#052e16;color:#bbf7d0;border-color:#166534}' +
        '.v381SlotRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;border:1.5px solid rgba(128,128,128,.25);border-radius:12px;padding:7px 8px;margin:6px 0}' +
        '.v381SlotRow input[type="time"]{width:96px;min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;padding:0 6px}' +
        '.v381SlotRow input[type="number"]{width:52px;min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;text-align:center}' +
        '.v381SlotRow label{font-size:11.5px;font-weight:800;display:flex;align-items:center;gap:4px}' +
        '.v381SlotRes{font-size:10.5px;font-weight:900;color:#B45309;margin-left:auto}' +
        '.v381Status{padding:1px 7px;border-radius:999px;font-size:10px;font-weight:900;background:#E5E7EB;color:#374151}' +
        '.v381Status.st-requested{background:#FEF3C7;color:#92400E}.v381Status.st-approved{background:#DCFCE7;color:#166534}' +
        '.v381Status.st-counter_proposed{background:#DBEAFE;color:#1E40AF}.v381Status.st-rejected,.v381Status.st-cancelled{background:#FEE2E2;color:#991B1B}' +
        '.v381Status.st-completed{background:#E5E7EB;color:#4B5563}' +
        '.v381OwnerBk{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px;margin-bottom:8px}' +
        '.v381BkActs{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}.v381BkActs .v381BtnSm{min-height:34px;padding:0 9px;font-size:11.5px}' +
        '.v381BkNote{font-size:11.5px;font-weight:700;color:#4B5563;line-height:1.4}' +
        'html[data-theme="dark"] .v381BkNote{color:#BAC2CF}' +
        '.v381CounterBox{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}' +
        '.v381CounterBox input{min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:800;padding:0 7px}' +
        '.v381CounterBox input[type="text"]{flex:1 1 100%}' +
        '.v381UserCardBox{border:1.5px solid #60A5FA;border-radius:12px;padding:8px 9px;margin:4px 0;display:flex;flex-direction:column;gap:2px;background:rgba(96,165,250,.07)}' +
        '.v381UcTop{display:flex;align-items:center;gap:6px}.v381UcTop b{font-size:12.5px;font-weight:900;flex:1}' +
        '.v381UcAuto{font-size:9.5px;font-weight:900;color:#1D4ED8;background:#DBEAFE;border-radius:999px;padding:1px 6px}' +
        '.v381UcLine{font-size:11.5px;font-weight:800}' +
        '.v381UcContact{font-size:11px;font-weight:700;color:#1D4ED8}' +
        /* 예약 탭 */
        '.v381BookRoot{display:flex;flex-direction:column;gap:8px;padding-bottom:24px}' +
        '.v381BookHead{display:flex;align-items:center;gap:8px}.v381BookHead>div{flex:1;min-width:0}' +
        '.v381BookHead b{display:block;font-size:18px;font-weight:900}' +
        '.v381BookHead small{display:block;font-size:11.5px;font-weight:700;color:#5B6472}' +
        'html[data-theme="dark"] .v381BookHead small{color:#AAB3C2}' +
        '.v381SearchRow{display:flex;gap:6px}.v381SearchRow .v381Input{flex:1}' +
        '.v381Cats{display:flex;gap:5px;flex-wrap:wrap}' +
        '.v381Cat{min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v381Cat.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v381Cat.on{background:#4a3506;color:#fde68a}' +
        '.v381MapPanel{border:1.5px dashed rgba(128,128,128,.45);border-radius:13px;padding:8px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v381MapPanel>b{font-size:12.5px}.v381MapPanel>small{font-size:10.5px;font-weight:800;color:#6B7280}' +
        '.v381MapRow{display:flex;align-items:center;gap:6px;font-size:11.5px;font-weight:800}.v381MapRow b{flex:1;min-width:0}' +
        '.v381MapRow span{font-size:10.5px;color:#6B7280}' +
        '.v381Desc{font-size:12.5px;font-weight:700;line-height:1.55;white-space:pre-wrap;word-break:break-word}' +
        '.v381InfoBox{border:1.5px solid rgba(128,128,128,.25);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v381InfoBox>b{font-size:12.5px}' +
        '.v381InfoLine{font-size:11.5px;font-weight:700;line-height:1.45;word-break:break-word}' +
        '.v381Slots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}' +
        '.v381SlotBtn{min-height:46px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;cursor:pointer}' +
        '.v381SlotBtn small{font-size:10px;font-weight:800;color:#5B6472}' +
        '.v381SlotBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        '.v381SlotBtn[disabled]{opacity:.4}' +
        'html[data-theme="dark"] .v381SlotBtn.on{background:#4a3506;color:#fde68a}' +
        '.v381PartyRow{display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:900}' +
        '.v381PartyRow button{width:34px;height:34px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer}' +
        '.v381PartyHint{margin-left:auto;font-size:10.5px;font-weight:800;color:#6B7280}' +
        '.v381TotalBox{border:1.5px solid #F59E0B;border-radius:14px;padding:9px 11px;display:flex;flex-direction:column;gap:4px;background:rgba(255,212,59,.06)}' +
        '.v381TotalLine{font-size:12.5px;font-weight:800}' +
        '.v381TotalSub{font-size:11px;font-weight:700;color:#5B6472}' +
        '.v381TotalDisc{font-size:12px;font-weight:900;color:#B45309}' +
        '.v381PayNote{font-size:11.5px;font-weight:900;color:#166534}' +
        'html[data-theme="dark"] .v381PayNote{color:#86efac}' +
        '.v381RowBtns{display:flex;gap:6px;flex-wrap:wrap;margin-top:3px}.v381RowBtns .v381BtnSm{min-height:32px;font-size:11.5px}' +
        '.v381MineHead{display:flex;align-items:center;gap:8px;font-size:13.5px}' +
        '.v381MineItem{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px}' +
        /* v389 66-6: 내 예약 종료 카드 삭제 버튼·확인 상자 (하단 예약 탭 PREMIUM 숨김도 함께) */
        '.v389MineDel{border-color:#DC2626 !important;color:#991B1B !important}' +
        '.v389DelBox{margin-top:6px;padding:8px 9px;border-radius:11px;border:1.5px dashed #DC2626;display:flex;flex-direction:column;gap:6px}' +
        '.v389DelTxt{font-size:12px;font-weight:900;color:#991B1B}' +
        'html[data-theme="dark"] .v389MineDel{color:#FCA5A5 !important}' +
        'html[data-theme="dark"] .v389DelTxt{color:#FCA5A5}' +
        '#ch3Tabs5 .ch3-tabAuto .ch3-tabprem{display:none !important}' +
        /* 예약 대화 방 */
        '.v381RoomSummary{border:1.5px solid rgba(128,128,128,.3);border-radius:13px;padding:8px 10px;display:flex;flex-direction:column;gap:3px;margin-bottom:8px}' +
        '.v381RoomMsgs{border:1.5px solid rgba(128,128,128,.2);border-radius:14px;padding:8px;max-height:44dvh;overflow-y:auto;display:flex;flex-direction:column;gap:7px;background:rgba(128,128,128,.05);margin-bottom:8px}' +
        '.v381BubbleRow{display:flex}.v381BubbleRow.user{justify-content:flex-end}' +
        '.v381Bubble{max-width:82%;padding:8px 10px;border-radius:13px;font-size:12.5px;font-weight:700;line-height:1.45;white-space:pre-wrap;word-break:break-word;background:#E5E7EB;color:#111318}' +
        '.v381BubbleMeta{display:block;margin-top:3px;font-size:9.5px;font-weight:800;color:#6B7280;text-align:right}' +
        '.v381BubbleRow.user .v381Bubble{background:#F59E0B;color:#2B1D00}' +
        'html[data-theme="dark"] .v381Bubble{background:#2B3240;color:#F2F4F8}' +
        '.v381SysMsg{align-self:center;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:11.5px;font-weight:800;color:#4B5563;background:rgba(128,128,128,.12);border-radius:11px;padding:6px 10px;text-align:center}' +
        '.v381SysMsg.rej{color:#991B1B;background:#FEE2E2}' +
        '.v381CardBox{border:1.5px solid #F59E0B;border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:3px;background:#FFFBEB;color:#2B1D00}' +
        '.v381CardBox.booking_confirm{border-color:#16A34A;background:#F0FDF4;color:#14532D}' +
        '.v381CardBox.booking_suggest{border-color:#2563EB;background:#EFF6FF;color:#1E3A8A}' +
        'html[data-theme="dark"] .v381CardBox{background:#3a2f06;color:#fde68a}' +
        'html[data-theme="dark"] .v381CardBox.booking_confirm{background:#052e16;color:#bbf7d0}' +
        'html[data-theme="dark"] .v381CardBox.booking_suggest{background:#172554;color:#dbeafe}' +
        '.v381CardBoxHead{display:flex;align-items:center;gap:6px}.v381CardBoxHead b{font-size:13px;font-weight:900;flex:1}.v381CardBoxHead span{font-size:10.5px;font-weight:900}' +
        '.v381CardRow{font-size:11.5px;font-weight:800;line-height:1.45;word-break:break-word}' +
        '.v381CardMsg{font-style:italic}' +
        '.v381RoomInput{display:flex;gap:6px;align-items:center}.v381RoomInput .v381Input{flex:1}' +
        '.v381RoomInput .v381BtnPri{min-height:42px}' +
        /* 커뮤니티 업체 홍보 게시판 */
        '#v381PromoPanel{display:flex;flex-direction:column;gap:8px}' +
        '#v381PromoPanel[hidden]{display:none !important}' +
        '#v276Grid #v276IcoPromo{order:9}' +
        '.v381BackBtn{min-height:30px;padding:4px 9px;border-radius:9px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;margin-right:6px}' +
        '.v381PromoHead{display:flex;align-items:center;gap:6px;margin:4px 0 2px;font-size:13px}' +
        '.v381PromoHead b{flex:1;font-size:14.5px;font-weight:900}' +
        '.v381PromoHead span{font-size:11px;font-weight:900;color:#B45309}' +
        '.v381PromoPilot{margin:0 0 4px;padding:6px 9px;border-radius:11px;background:#FEF3C7;color:#7C4A03;border:1px solid #F59E0B;font-size:11.5px;font-weight:900}' +
        'html[data-theme="dark"] .v381PromoPilot{background:#4a3506;color:#fde68a}' +
        '.v381PromoShop{border:1.5px solid #F59E0B;border-radius:13px;padding:9px 10px;margin:5px 0;display:flex;flex-direction:column;gap:4px;background:rgba(255,212,59,.07)}' +
        '.v381PromoNote{margin:0;font-size:11px;font-weight:800;color:#5B6472;line-height:1.45}' +
        'html[data-theme="dark"] .v381PromoNote{color:#AAB3C2}' +
        '.v381PromoPost{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v381PromoBody{font-size:12.5px;font-weight:700;line-height:1.5;white-space:pre-wrap;word-break:break-word}' +
        '.v381PromoInfo{border:1.5px dashed rgba(128,128,128,.4);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px;margin-top:8px}' +
        '.v381PromoInfo b{font-size:12.5px}.v381PromoInfo ul{margin:0;padding-left:16px;font-size:11.5px;font-weight:700;line-height:1.6}' +
        '.v381WarnList{margin:0 0 10px;padding:10px 12px 10px 26px;border-radius:12px;background:#FEF2F2;border:1px solid #FCA5A5;font-size:12px;font-weight:800;line-height:1.55;color:#7F1D1D}' +
        'html[data-theme="dark"] .v381WarnList{background:#3b0a0a;color:#fecaca;border-color:#7f1d1d}' +
        /* ===== v385 35~40 · 31 · 44 ===== */
        '.v385BkTop{display:flex;align-items:center;gap:5px;min-width:0}' +
        '.v385BkTitle{flex:0 0 auto;font-size:16px;font-weight:900;letter-spacing:-.3px}' +
        '.v385BkCity{flex:1 1 auto!important;min-width:0;min-height:38px!important;height:38px;padding:0 9px!important;font-size:12.5px!important}' +
        '.v385BkMapBtn,.v385BkMineBtn{flex:0 0 auto;min-height:36px!important;padding:0 9px!important;font-size:11px!important;white-space:nowrap}' +
        '.v385BkMapBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme=\"dark\"] .v385BkMapBtn.on{background:#4a3506;color:#fde68a}' +
        '.v385Cats{display:flex;flex-wrap:nowrap!important;overflow-x:auto;gap:5px;padding:2px 0 4px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v385Cats::-webkit-scrollbar{display:none}' +
        '.v385Cats .v381Cat{flex:0 0 auto;min-height:32px;padding:0 12px}' +
        '.v385ShopList{gap:6px!important}' +
        '.v385ShopCard{flex-direction:row!important;align-items:center;gap:10px;padding:8px 8px!important;cursor:pointer;border-radius:14px}' +
        '.v385ShopThumb{flex:0 0 auto;width:60px;height:60px;border-radius:11px;overflow:hidden;background:rgba(128,128,128,.12);display:flex;align-items:center;justify-content:center}' +
        '.v385ShopThumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v385ShopThumbPh{font-size:20px;font-weight:900;color:#8A7B58}' +
        '.v385ShopInfo{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v385ShopName{display:flex;align-items:center;gap:5px;min-width:0}' +
        '.v385ShopName b{flex:0 1 auto;min-width:0;font-size:14px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v385ShopMeta{font-size:11.5px;font-weight:800;color:#5B6472;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme=\"dark\"] .v385ShopMeta{color:#AAB3C2}' +
        '.v385ShopSub{font-size:10.5px;font-weight:700;color:#7A828F;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme=\"dark\"] .v385ShopSub{color:#8C95A6}' +
        '.v385ShopChev{flex:0 0 auto;font-size:18px;font-weight:900;color:#9AA1AB}' +
        '.v385DetailHours{color:#166534!important}' +
        'html[data-theme=\"dark\"] .v385DetailHours{color:#86efac!important}' +
        /* 37 blocks */
        '.v385BlkEditor{display:flex;flex-direction:column;gap:8px;margin:2px 0 8px}' +
        '.v385BlkEdit{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:8px 9px;display:flex;flex-direction:column;gap:6px;background:rgba(128,128,128,.04)}' +
        '.v385BlkBar{display:flex;align-items:center;gap:5px;flex-wrap:wrap}' +
        '.v385BlkBar b{font-size:12px;font-weight:900;margin-right:2px}' +
        '.v385BlkSel{min-height:30px;border-radius:9px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:11px;font-weight:800;padding:0 4px}' +
        '.v385BlkSzWrap{display:inline-flex;gap:3px}' +
        '.v385BlkSz{min-height:28px;padding:0 7px;border-radius:8px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
        '.v385BlkSz.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme=\"dark\"] .v385BlkSz.on{background:#4a3506;color:#fde68a}' +
        '.v385BlkMv{display:inline-flex;gap:3px;margin-left:auto}' +
        '.v385BlkMv .v381BtnXs{min-height:28px;padding:0 6px;font-size:11px}' +
        '.v385BlkText{width:100%;min-height:70px;padding:8px 9px;border-radius:10px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:600;line-height:1.5;box-sizing:border-box;resize:vertical}' +
        '.v385BlkImg{display:block;width:100%;border-radius:10px;object-fit:cover;max-height:180px}' +
        '.v385BlkImg.v385Photo-sm{max-width:45%;max-height:110px}' +
        '.v385BlkImg.v385Photo-md{max-width:80%;max-height:180px}' +
        '.v385BlkImg.v385Photo-lg{max-width:100%;max-height:260px}' +
        '.v385BlkEmptyPh{height:74px;border-radius:10px;border:1.5px dashed rgba(128,128,128,.4);display:flex;align-items:center;justify-content:center;font-size:11.5px;font-weight:800;color:#6B7280}' +
        '.v385BlkRep{display:inline-flex;align-items:center;justify-content:center;min-height:34px;padding:0 10px;border-radius:10px;border:1.5px dashed rgba(128,128,128,.45);font-size:11.5px;font-weight:900;color:#5B6472;cursor:pointer}' +
        'html[data-theme=\"dark\"] .v385BlkRep{color:#BAC2CF}' +
        '.v385LocNote{font-size:11px;font-weight:800;color:#5B6472;line-height:1.4;margin:-2px 2px 8px}' +
        'html[data-theme=\"dark\"] .v385LocNote{color:#AAB3C2}' +
        /* user detail blocks */
        '.v385BlogBlocks{display:flex;flex-direction:column;gap:10px;margin:6px 0}' +
        '.v385BlkOut{white-space:normal;word-break:break-word;font-size:13.5px;font-weight:600;line-height:1.65}' +
        '.v385BlkOut.v385Size-sm{font-size:12px}' +
        '.v385BlkOut.v385Size-lg{font-size:15.5px;font-weight:700}' +
        '.v385BlkOut.v385Font-gothic{font-family:-apple-system,BlinkMacSystemFont,\"Roboto\",\"Noto Sans KR\",sans-serif}' +
        '.v385BlkOut.v385Font-serif{font-family:\"Noto Serif KR\",\"Nanum Myeongjo\",Georgia,\"Times New Roman\",serif}' +
        '.v385BlkOut.v385Font-round{font-family:\"Nanum Round\",\"Noto Sans KR\",\"Apple SD Gothic Neo\",system-ui,sans-serif;letter-spacing:-.1px}' +
        '.v385BlogBlocks .v385BlkPhoto img{display:block;width:100%;border-radius:12px;object-fit:cover}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-sm{max-width:55%}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-md{max-width:82%}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-lg{max-width:100%}' +
        /* 38 promo banner */
        '.v385PromoBanner{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:14px;border:1.5px solid #E6B422;background:linear-gradient(135deg,#FFF8DD 0%,#FFEC9E 100%);color:#4A3506;box-shadow:0 2px 0 rgba(230,180,34,.35)}' +
        'html[data-theme=\"dark\"] .v385PromoBanner{background:linear-gradient(135deg,#3B2F0B 0%,#2A2308 100%);color:#FDE68A;border-color:#B8860B}' +
        '.v385PromoBadge{flex:0 0 auto;padding:2px 8px;border-radius:999px;background:#2B2110;color:#FFD43B;font-size:9.5px;font-weight:900;letter-spacing:.3px}' +
        '.v385PromoBody{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '.v385PromoBody b{font-size:12.5px;font-weight:900}' +
        '.v385PromoBody small{font-size:11.5px;font-weight:800;opacity:.9;line-height:1.35;word-break:keep-all}' +
        /* 31 fair line */
        '.v385FairLine{font-size:11.5px;font-weight:800;color:#166534;background:rgba(22,163,74,.08);border:1px solid rgba(22,163,74,.28);border-radius:9px;padding:5px 8px;line-height:1.35}' +
        '.v385FairLine.high{color:#92400E;background:rgba(245,158,11,.12);border-color:rgba(245,158,11,.4)}' +
        'html[data-theme=\"dark\"] .v385FairLine{color:#86efac}' +
        'html[data-theme=\"dark\"] .v385FairLine.high{color:#fde68a}' +
        /* 36 sector */
        '.v385SectorBar{display:flex;gap:4px;padding:4px;border-radius:13px;background:rgba(128,128,128,.14);position:relative;top:auto;z-index:6;margin-bottom:6px;box-sizing:border-box;flex:none}' +
        '.v385SectorBtn{flex:1 1 0;min-height:36px;border-radius:10px;border:0;background:transparent;color:#5B6472;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v385SectorBtn.on{background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;box-shadow:0 1.5px 0 rgba(43,33,16,.4)}' +
        'html[data-theme=\"dark\"] .v385SectorBtn{color:#BAC2CF}' +
        'html[data-theme=\"dark\"] .v385SectorBtn.on{color:#2B1D00}' +
        '.v385HasSector #v383MicHint{display:none!important}' +
        /* 35 auto reserve FAB */
        '#v385AutoFab{position:fixed;right:12px;bottom:calc(132px + env(safe-area-inset-bottom,0px));z-index:99992;height:52px;padding:0 15px 0 30px;border-radius:999px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A 0%,#F5B301 100%);color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;display:inline-flex;align-items:center;gap:4px;box-shadow:0 5px 16px rgba(180,120,0,.35);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v385AutoFab .v385FabPrem{position:absolute;top:-7px;left:10px;padding:1px 6px;border-radius:999px;background:#2B2110;color:#FFD43B;font-size:8px;font-weight:900;letter-spacing:.3px;line-height:1.4}' +
        '#v385AutoFab:active{transform:scale(.97)}' +
        'html[data-theme=\"dark\"] #v385AutoFab{box-shadow:0 5px 16px rgba(0,0,0,.5)}' +
        /* bottom tab premium */
        '#ch3App .ch3-tabAuto{position:relative;color:#8A5A00}' +
        '#ch3App .ch3-tabAuto .ch3-tabprem{display:inline-block!important;position:absolute;top:3px;right:2px;padding:1px 4px;border-radius:999px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#3B2A00;border:1px solid #B8860B;font-size:7px;font-weight:900;line-height:1.3;letter-spacing:0;white-space:nowrap}' +
        'html[data-theme=\"dark\"] #ch3App .ch3-tabAuto{color:#FFD86B}' +
        'html[data-theme=\"dark\"] #ch3App .ch3-tabAuto .ch3-tabprem{background:#4a3506;color:#fde68a;border-color:#B8860B}' +
        '#ch3App .ch3-tabAuto.on{background:linear-gradient(180deg,rgba(255,224,138,.6),rgba(245,179,1,.25));color:#5A3E00}' +
        'html[data-theme=\"dark\"] #ch3App .ch3-tabAuto.on{background:#4a3506;color:#fde68a}' +
        /* v366 자동예약 아이콘 배지 PREMIUM 금색 */
        '#v276Grid #v276IcoAutoReserve .v366commPrem{background:linear-gradient(135deg,#FFE08A,#F5B301)!important;color:#2B1D00!important;border:1px solid #2B2110!important;box-shadow:none!important}' +
        /* 44 booking dark tokens */
        'html[data-theme=\"dark\"] .v381Status{background:#242933;color:#CBD5E1}' +
        'html[data-theme=\"dark\"] .v381Status.st-requested{background:#4a3506;color:#fde68a}' +
        'html[data-theme=\"dark\"] .v381Status.st-approved{background:#052e16;color:#bbf7d0}' +
        'html[data-theme=\"dark\"] .v381Status.st-counter_proposed{background:#172554;color:#dbeafe}' +
        'html[data-theme=\"dark\"] .v381Status.st-rejected,html[data-theme=\"dark\"] .v381Status.st-cancelled{background:#3b0a0a;color:#fecaca}' +
        'html[data-theme=\"dark\"] .v381UserCardBox{background:rgba(96,165,250,.12);border-color:#3B82F6}' +
        'html[data-theme=\"dark\"] .v381UcAuto{background:#172554;color:#93c5fd}' +
        'html[data-theme=\"dark\"] .v381UcContact{color:#93c5fd}' +
        'html[data-theme=\"dark\"] .v381BubbleMeta{color:#9AA4B5}' +
        'html[data-theme=\"dark\"] .v381SysMsg{color:#CBD5E1}' +
        'html[data-theme=\"dark\"] .v381SysMsg.rej{color:#fecaca;background:#3b0a0a}' +
        'html[data-theme=\"dark\"] .v381Empty,html[data-theme=\"dark\"] .v381PhotoEmpty,html[data-theme=\"dark\"] .v381MapPanel>small,html[data-theme=\"dark\"] .v381MapRow span,html[data-theme=\"dark\"] .v381PartyHint,html[data-theme=\"dark\"] .v381CalWd,html[data-theme=\"dark\"] .v381MsgMeta,html[data-theme=\"dark\"] .v381TotalSub{color:#9AA4B5}' +
        'html[data-theme=\"dark\"] .v381Fld input,html[data-theme=\"dark\"] .v381Fld textarea,html[data-theme=\"dark\"] .v381Input,html[data-theme=\"dark\"] .v381Sheet select{background:#16191F;border-color:#333A4A;color:#F2F4F8}' +
        'html[data-theme=\"dark\"] .v381ShopCard,html[data-theme=\"dark\"] .v381ItemCard,html[data-theme=\"dark\"] .v381MineItem,html[data-theme=\"dark\"] .v381OwnerBk,html[data-theme=\"dark\"] .v381PromoPost{border-color:#333A4A}' +
        'html[data-theme=\"dark\"] .v381ItemPickCard,html[data-theme=\"dark\"] .v381SecChip,html[data-theme=\"dark\"] .v381Cat,html[data-theme=\"dark\"] .v381SlotBtn,html[data-theme=\"dark\"] .v381BtnSm,html[data-theme=\"dark\"] .v381BtnXs{border-color:#3B4354}' +
        'html[data-theme=\"dark\"] .v381CalDay.has{background:#052e16;color:#bbf7d0;border-color:#166534}' +
        'html[data-theme=\"dark\"] .v381SlotBtn small{color:#AAB3C2}' +
        'html[data-theme=\"dark\"] .v381OwnerCard{border-color:#B8860B}' +
        'html[data-theme=\"dark\"] .v381PhotoDel{background:rgba(0,0,0,.7)}' +
        'html[data-theme=\"dark\"] .v381SecTtl span,html[data-theme=\"dark\"] .v381ShopCard small{color:#AAB2C2}' +
        'html[data-theme=\"dark\"] .v381ShopCard.on{background:rgba(255,212,59,.08)}' +
        /* ===== v388 59·60·64번: 대표 사진 배지 버튼 · 가게 영상·GIF·홍보 링크 박스 ===== */
        '.v388PhotoWrap.is-cover{outline:2px solid #F59E0B;outline-offset:-2px}' +
        '.v388CoverBtn{position:absolute;left:4px;bottom:4px;min-height:22px;padding:0 7px;border-radius:999px;border:0;background:rgba(0,0,0,.62);color:#fff;font-family:inherit;font-size:9.5px;font-weight:900;line-height:1;cursor:pointer;white-space:nowrap}' +
        '.v381PhotoWrap.is-cover .v388CoverBtn{background:#F59E0B;color:#2B1D00}' +
        '.v388MediaBox{display:flex;flex-direction:column;gap:6px;margin:0 0 10px;padding:10px 11px;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.04)}' +
        'html[data-theme=\"dark\"] .v388MediaBox{background:#1C2028;border-color:#2C3342}' +
        '.v388MediaRow{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v388MediaRow .v388MediaBtn{flex:1 1 46%;display:inline-flex;align-items:center;justify-content:center;min-height:40px;text-align:center}' +
        '.v388MediaNote{margin:0;font-size:11px;font-weight:700;line-height:1.5;color:#5B6472;word-break:keep-all}' +
        'html[data-theme=\"dark\"] .v388MediaNote{color:#AAB3C2}' +
        '.v388PromoVidBox{display:flex;flex-direction:column;gap:6px;margin-top:4px}' +
        '.v388PromoVidBox video{width:100%;max-height:260px;border-radius:12px;display:block;background:#000;object-fit:cover}' +
        '.v388MediaPrev{display:flex;align-items:center;gap:6px;justify-content:space-between;padding:8px 9px;border-radius:11px;border:1px solid rgba(128,128,128,.28);font-size:11px;font-weight:700;line-height:1.4}' +
        '.v388MediaPrev span{flex:1;min-width:0;word-break:keep-all}' +
        '.v388MediaPrev b{font-weight:900}' +
        '.v388MediaPrev small{color:#6B7280}' +
        'html[data-theme=\"dark\"] .v388MediaPrev small{color:#9AA4B5}' +
        '.v388LinkPrev{padding:8px 10px;border-radius:11px;border:1.5px dashed rgba(128,128,128,.35);font-size:11.5px;font-weight:700;line-height:1.45;color:#4B5563;word-break:keep-all}' +
        'html[data-theme=\"dark\"] .v388LinkPrev{color:#BAC2CF}' +
        '.v388LinkPrev b{font-weight:900}' +
        '.v388LinkPrev.err{border-color:#FCA5A5;color:#C81E1E}' +
        'html[data-theme=\"dark\"] .v388LinkPrev.err{color:#fecaca}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  예약 탭 라벨 · afterRender 훅 · 통합
   * ------------------------------------------------------------------ */
  function addStrings() {
    try {
      var m = ch3M();
      /* v392 69번: 예약 탭 브랜드명 HoneyWay (7개 국어 공통 브랜드) */
      if (m && typeof m.addStrings === 'function') m.addStrings({ tabAutoReserve: { ko: 'HoneyWay', en: 'HoneyWay', ja: 'HoneyWay', zh: 'HoneyWay', th: 'HoneyWay', vi: 'HoneyWay', es: 'HoneyWay', ru:'HoneyWay' } });
    } catch (e0) { }
  }
  function ensureTabLabel() {
    try {
      /* v392 69번: 하단 4번째 탭 라벨 · 커뮤니티 예약 아이콘 라벨 = HoneyWay */
      var lab = qs('#ch3Tabs5 .ch3-tabAuto .ch3-tablab'); if (lab && lab.textContent !== 'HoneyWay') lab.textContent = 'HoneyWay';
      var btn = qs('#ch3Tabs5 .ch3-tabAuto'); if (btn) { btn.setAttribute('aria-label', 'HoneyWay'); }
      /* v389 66-3: 하단 예약 탭 아이콘의 PREMIUM 라벨 제거 (자동 예약 FAB·커뮤니티 아이콘만 프리미엄 표시 유지) */
      var prem = qs('#ch3Tabs5 .ch3-tabAuto .ch3-tabprem'); if (prem && prem.parentNode) prem.parentNode.removeChild(prem);
      var cp = qs('#v276IcoAutoReserve .v366commPrem'); if (cp && cp.textContent !== 'PREMIUM') cp.textContent = 'PREMIUM';
      var cLab = el('v276LabAuto'); if (cLab && cLab.textContent !== 'HoneyWay') cLab.textContent = 'HoneyWay';
    } catch (e0) { }
  }
  function ensureBookData(forceShops) {
    if ((forceShops || R.shops === null) && !R.loading) uLoadShops(R);
    if (R.mine === null) uLoadMine(R);
    ensureLoc(function () { if (R.view === 'shops' && bookActive()) paintBookTab(); });
  }
  function hookAfterRender() {
    try {
      var j = window.jb347Ch3;
      if (j && typeof j.afterRender === 'function' && !j.afterRender.__v381wrap) {
        var orig = j.afterRender;
        var w = function () { var r = orig.apply(this, arguments); try { afterRender381(); } catch (e0) { } return r; };
        w.__v381wrap = true; j.afterRender = w; return true;
      }
    } catch (e1) { }
    return false;
  }
  function afterRender381() {
    try { hookFriendMenu(); } catch (e1) { }
    try { watchV366Sheet(); injectReserveRow(''); } catch (e2) { }
    try { ensureTabLabel(); } catch (e3) { }
    try { ensureOwnerEntry(); } catch (e4) { }
    try {
      var st = ch3State();
      if (st && st.open && st.view === 'tabs' && st.tab === 'autoreserve' && !st.sheet) {
        /* v388 62번: 예약 홈 진입/복귀 시 GET /shops 항상 재조회 (빈 캐시 [] 고착 방지) */
        if (!el('v381BookRoot')) { ensureBookData(true); paintBookTab(); } else if (el('v381RoomModal') && !el('v381RoomModal').hidden) paintBookTab();
        /* v385 36번: PIN 인증된 사장님이면 상단 2섹터 표시 — 인증 여부를 조용히 확인 */
        checkOwnerAuthed(function (ok) {
          try {
            var st2 = ch3State();
            if (st2 && st2.open && st2.view === 'tabs' && st2.tab === 'autoreserve' && !st2.sheet) paintBookTab();
          } catch (eSec) { }
        });
      }
    } catch (e5) { }
    try { ensurePromoGrid(); syncPromoPanel(); } catch (e6) { }
    try { var rm = el('v381RoomModal'); if (rm && !rm.hidden && RM.roomId) renderRoomModal(); } catch (e7) { }
    try { syncFabVisibility(); } catch (e8) { }
  }

  /* ------------------------------------------------------------------ *
   *  이벤트 위임
   * ------------------------------------------------------------------ */
  function ownerCalShift(delta) {
    var cm = O.calMonth || (todayStr().slice(0, 7) + '-01'); var d = parseYmd(cm);
    d.setMonth(d.getMonth() + delta); O.calMonth = ymd(new Date(d.getFullYear(), d.getMonth(), 1));
    /* v416 ①: 다중 날짜 선택 중에 달을 넘겨도 지금 편집 중인 시간표(O.slots)를 템플릿으로 지켜 준다 —
       (예전에는 O.date · O.slots 를 비워 편집칸이 사라지고 [영업일로 적용] 이 빈 시간표로 중단됐다) */
    var multiOn = false;
    try { var m416 = window.jb406Ux && jb406Ux.multi && jb406Ux.multi.state ? jb406Ux.multi.state() : null; multiOn = !!(m416 && m416.mode); } catch (eM416) { }
    if (multiOn) {
      try { readOwnerSlots(); } catch (eRS416) { }
      var tpl416 = (O._tpl416 && O._tpl416.length) ? O._tpl416 : ((O.slots && O.slots.length) ? O.slots : null);
      if (tpl416 && tpl416.length) {
        O._tpl416 = tpl416.map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; });
        O.date = O.calMonth;
        O.slots = O._tpl416.map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; });
        O.calDays = null;
        renderOwner(); ownerLoadCal();
        return;
      }
    }
    O._tpl416 = null;
    O.date = ''; O.slots = []; O.calDays = null;
    renderOwner(); ownerLoadCal();
  }
  function ownerSchedSecPick(id) {
    syncOwnerDom();
    if (id === O.schedSectionId) return;
    O.schedSectionId = id; O.date = ''; O.slots = []; O.calDays = null; O._tpl416 = null;
    renderOwner(); ownerLoadCal();
  }
  function ownerCalDayPick(day) {
    if (!validDate(day)) return;
    O._tpl416 = null;
    readOwnerSlots();
    if (O.date && O.calDays) O.calDays[O.date] = O.slots.map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false }; });
    O.date = day;
    var arr = (O.calDays && O.calDays[day]) || [];
    O.slots = arr.map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false }; });
    O.note = ''; O.noteKind = 'ok';
    renderOwner();
  }
  function ownerSecAdd() {
    if (tabLocked('sections')) return;
    syncOwnerDom();
    var nm = String((val('v381NewSecName') || '')).trim().slice(0, 40);
    if (!nm) { ownerSetNote('새 섹션 이름을 입력해 주세요', 'err'); return; }
    if (contactScore(nm)) { ownerSetNote(CONTACT_MSG, 'err'); return; }
    var secs = O.form.sections || [];
    secs.push({ id: 'sec_' + hex(6), name: nm, enabled: true, items: [] });
    O.form.sections = secs; O.secIdx = secs.length - 1;
    renderOwner();
  }
  function ownerSecPick(i) { syncOwnerDom(); O.secIdx = i; renderOwner(); }
  function ownerSecDel(i) {
    if (tabLocked('sections')) return;
    syncOwnerDom();
    var secs = O.form.sections || [];
    if (i < 0 || i >= secs.length) return;
    secs.splice(i, 1); O.form.sections = secs;
    if (O.secIdx >= secs.length) O.secIdx = Math.max(0, secs.length - 1);
    if (O.schedSectionId && !secs.some(function (x) { return x.id === O.schedSectionId; })) { O.schedSectionId = (secs[0] && secs[0].id) || ''; O.calDays = null; O.date = ''; O.slots = []; }
    renderOwner();
    ownerSetNote('[섹션 · 품목 저장]을 눌러야 서버에 반영돼요', 'ok');
  }
  function ownerItemAdd() {
    if (tabLocked('sections')) return;
    syncOwnerDom();
    var sec = (O.form.sections || [])[O.secIdx]; if (!sec) return;
    if (!Array.isArray(sec.items)) sec.items = [];
    if (sec.items.length >= 40) { ownerSetNote('섹션당 품목은 최대 40개까지예요', 'err'); return; }
    sec.items.push({ id: 'itm_' + hex(6), name: '새 품목', durationMin: 60, price: 400, currency: 'THB', quoteOnly: false, description: '' });
    renderOwner();
  }
  function ownerItemDel(j) {
    if (tabLocked('sections')) return;
    syncOwnerDom();
    var sec = (O.form.sections || [])[O.secIdx]; if (!sec || !Array.isArray(sec.items)) return;
    if (j < 0 || j >= sec.items.length) return;
    sec.items.splice(j, 1);
    renderOwner();
  }
  function ownerPhotoDel(i) {
    if (tabLocked('basic')) return;
    syncOwnerDom();
    if (!O.form.photos) return;
    O.form.photos.splice(i, 1);
    ensurePhotoCover();
    paintOwnerPhotoGrid();
  }
  /* v388 60번: 대표 사진 선택 — 예약 홈 2열 카드 썸네일 · 상세 첫 장 고정 */
  function ownerPhotoCover(i) {
    if (tabLocked('basic')) return;
    syncOwnerDom();
    if (!O.form || !Array.isArray(O.form.photos)) return;
    if (i < 0 || i >= O.form.photos.length) return;
    O.form.cover = O.form.photos[i];
    paintOwnerPhotoGrid();
    toast('대표 사진으로 정했어요 · 예약 홈 카드와 상세 첫 장에 보여요');
    b385Haptic(20);
  }
  /* v388 64번: 짧은 영상(MP4 5MB·15초 이하) · GIF 올리기 — GIF는 가게 사진으로(원본 유지) */
  function handlePromoMediaFiles(files) {
    if (!files || !files.length || !O.form) return;
    var arr = Array.prototype.slice.call(files);
    var gifFiles = [], mp4Files = [];
    for (var i = 0; i < arr.length; i++) {
      var f = arr[i]; if (!f) continue;
      if (isGifFile(f)) gifFiles.push(f);
      else if (/^video\//i.test(String(f.type || '')) || /\.mp4$/i.test(String(f.name || ''))) mp4Files.push(f);
      else toast('GIF(움짤) 또는 MP4 짧은 영상만 올릴 수 있어요');
    }
    if (gifFiles.length) handlePhotoFiles(gifFiles);
    if (mp4Files.length) handlePromoMp4(mp4Files[0]);
  }
  function handlePromoMp4(file) {
    if (!file || !O.form) return;
    /* v392: 워커 v78 promoVideo 실질 dataURL 상한 약 1.1MB(base64) → 원본 파일 약 0.8MB 이하 */
    var MAXB = 800 * 1024, MAXS = 15;
    if (Number(file.size) > MAXB) { toast('영상은 0.8MB 이하만 올릴 수 있어요 (dataURL 약 1.1MB 상한 · 720p 권장)'); return; }
    try {
      var U = window.URL || window.webkitURL;
      var objUrl = U.createObjectURL(file);
      var v = document.createElement('video');
      v.preload = 'metadata'; v.muted = true; v.playsInline = true;
      var done = false;
      var finish = function (ok) {
        if (done) return; done = true;
        try { U.revokeObjectURL(objUrl); } catch (eR) { }
        if (!ok) { toast('영상 정보를 읽지 못했어요 — 15초·0.8MB 이하 MP4(720p)만 올릴 수 있어요'); return; }
        var fr = new FileReader();
        fr.onload = function () {
          var d = String(fr.result || '');
          if (d.indexOf('data:video/') === 0) {
            if (!O.form) return;
            O.form.promoVideo = d; O.form.promoVideoKind = 'mp4';
            renderOwner();
            toast('짧은 영상을 올렸어요 · 앱 안에서 자동 반복 재생돼요');
            b385Haptic(20);
          } else toast('영상을 읽지 못했어요 — 다른 파일로 다시 시도해 주세요');
        };
        fr.onerror = function () { toast('영상을 읽지 못했어요 — 다른 파일로 다시 시도해 주세요'); };
        fr.readAsDataURL(file);
      };
      v.onloadedmetadata = function () {
        var dur = Number(v.duration) || 0;
        if (dur > MAXS + 0.05) { done = true; try { U.revokeObjectURL(objUrl); } catch (eR2) { } toast('영상은 15초 이하만 올릴 수 있어요 (720p 권장)'); return; }
        if (dur > 0) { finish(true); return; }
        finish(false);
      };
      v.onerror = function () { finish(false); };
      setTimeout(function () { if (!done) finish(false); }, 3000);
      v.src = objUrl;
    } catch (e) { toast('영상을 확인하지 못했어요 — 다른 파일로 다시 시도해 주세요'); }
  }
  function promoLinkPrevHtml(url) {
    var u = UI386();
    var p = (u && u.parsePromoLink) ? u.parsePromoLink(url) : null;
    if (!p) return '<small>유튜브(youtube.com/watch?v=… · youtu.be/…) · 쇼츠(youtube.com/shorts/…) · 인스타 릴스(instagram.com/reel/…) 주소를 붙여넣어 주세요</small>';
    if (p.kind === 'reels') return '<b>인스타그램 릴스</b> <small>· 상세 화면에 [릴스 영상 보기] 버튼 카드로 보여요</small>';
    return '<b>' + (p.kind === 'shorts' ? '유튜브 쇼츠' : '유튜브 영상') + '</b> <small>· 앱 안 공식 플레이어로 바로 재생돼요 (' + esc(p.id) + ')</small>';
  }
  function openPromoLinkSheet() {
    if (tabLocked('basic')) return;
    if (!O.form) syncOwnerDom();
    var f = O.form || {};
    var cur = String(f.promoVideoLink || '');
    var h = headHtml('홍보 영상 링크 붙이기', 'closePromoLink');
    h += '<p class="v381Sub">긴 홍보 영상은 유튜브·쇼츠·인스타 릴스 링크로 올려 주세요! 유튜브·쇼츠는 앱 안 공식 플레이어로 바로 재생되고, 릴스는 보기 버튼으로 열려요.</p>';
    h += '<label class="v381Fld"><span>유튜브 · 쇼츠 · 인스타 릴스 링크</span><input type="url" id="v388PromoLinkInput" class="v381Input" maxlength="400" inputmode="url" autocomplete="off" placeholder="https://www.youtube.com/shorts/... 또는 https://www.instagram.com/reel/..." value="' + esc(cur) + '"></label>';
    h += '<div class="v388LinkPrev" id="v388LinkPrev">' + promoLinkPrevHtml(cur) + '</div>';
    h += '<div class="v381Row2"><button type="button" class="v381BtnSm" data-v381-act="closePromoLink">취소</button><button type="button" class="v381BtnPri" id="v388PromoLinkSave" data-v381-act="promoLinkSave">붙이기</button></div>';
    if (cur) h += '<button type="button" class="v381BtnXs" style="margin-top:8px" data-v381-act="promoLinkDel">붙인 링크 지우기</button>';
    overlay('v388PromoLinkSheet', h);
    return true;
  }
  function promoLinkSaveClick() {
    if (tabLocked('basic')) return;
    try {
      var inp = el('v388PromoLinkInput'); var raw = inp ? String(inp.value || '').trim() : '';
      var u = UI386(); var n = (u && u.normalizePromoLink) ? u.normalizePromoLink(raw) : null;
      if (!n) {
        var pv = el('v388LinkPrev'); if (pv) { pv.className = 'v388LinkPrev err'; pv.innerHTML = '<small>유튜브·쇼츠·인스타 릴스 링크만 붙일 수 있어요</small>'; }
        toast('유튜브·쇼츠·인스타 릴스 링크만 붙일 수 있어요');
        return;
      }
      if (!O.form) O.form = {};
      O.form.promoVideoLink = n.url; O.form.promoVideoKind = n.kind;
      closeOverlay('v388PromoLinkSheet');
      renderOwner();
      toast('홍보 영상 링크를 붙였어요');
      b385Haptic(20);
    } catch (e) { }
  }
  function promoLinkDel() {
    if (tabLocked('basic')) return;
    if (O.form) { O.form.promoVideoLink = ''; O.form.promoVideoKind = ''; }
    closeOverlay('v388PromoLinkSheet');
    renderOwner();
    toast('붙인 링크를 지웠어요');
  }
  function promoVideoDel() {
    if (tabLocked('basic')) return;
    if (O.form) { O.form.promoVideo = ''; if (O.form.promoVideoKind === 'mp4') O.form.promoVideoKind = ''; }
    renderOwner();
    toast('짧은 영상을 지웠어요');
  }
  function onDocClick(ev) {
    var tg = ev && ev.target; if (!tg || !tg.closest) return;
    /* v385 36번: 상단 2섹터(일반 모드 | 오너 모드) — 터치 전환 */
    var secBtn = null; try { secBtn = tg.closest('[data-v385-sector]'); } catch (eSec) { }
    if (secBtn) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (eSec0) { }
      var which = String(secBtn.getAttribute('data-v385-sector') || '');
      if (which === 'owner') openOwner();
      else {
        /* v405: [미리 보기] — 닫힘 대신 유저용 HoneyWay 미리 보기 화면(내 가게 미리 보기)으로 전환 */
        var omSec = el('v381OwnerModal');
        if (omSec && !omSec.hidden) { try { syncOwnerDom(); } catch (eSec1) { } ownerEnterPreview(); }
        else closeOwnerToUser();
      }
      return;
    }
    var row = null; try { row = tg.closest('[data-v381-row="reserveMsg"]'); } catch (e0) { }
    if (row) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
      var uid = String(row.getAttribute('data-uid') || '');
      try { if (window.jb366UI && typeof jb366UI.closeSheet === 'function') jb366UI.closeSheet(); } catch (e2) { }
      openReserveMsg(uid, friendNameOf(uid));
      return;
    }
    var bk = null; try { bk = tg.closest('[data-v381-bk]'); } catch (e3) { }
    if (bk) { try { ev.preventDefault(); } catch (e4) { } handleBookAct(bk.getAttribute('data-v381-bk'), bk); return; }
    var node = null; try { node = tg.closest('[data-v381-act]'); } catch (e5) { }
    if (!node) return;
    var act = node.getAttribute('data-v381-act');
    try { ev.preventDefault(); } catch (e6) { }
    if (act === 'closeMsgModal') { closeOverlay('v381MsgModal'); return; }
    if (act === 'msgSubmit') { submitReserveMsg(); return; }
    if (act === 'msgCancel') { cancelReserveMsg(node.getAttribute('data-id')); return; }
    if (act === 'closeOwner') { closeOverlay('v381OwnerModal'); return; }
    if (act === 'ownerPinIssue') { ownerIssuePinClick(); return; }
    if (act === 'ownerPinGo') { ownerPinGoClick(); return; }
    if (act === 'ownerTab') { ownerTabClick(node.getAttribute('data-tab')); return; }
    /* v393 74번: 지점 전환 · 새 가게 추가 · 영업 상태(2종) · 영업 현황/명함/택시 시트 */
    if (act === 'ownerShopSwitch') { ownerSwitchShop(node.getAttribute('data-id') || ''); return; }
    if (act === 'ownerShopAdd') { openOwnerAddShop(); return; }
    if (act === 'ownerShopAddPick') { ownerShopAddPick(node.getAttribute('data-cat') || 'massage'); return; }
    if (act === 'ownerFreshStart') { ownerFreshStart(); return; }
    if (act === 'closeShopAdd') { closeOverlay('v393AddShopModal'); return; }
    if (act === 'ownerShopAddGo') { ownerShopAddGo(); return; }
    if (act === 'ownerBizStatus') { ownerBizStatusSet(node.getAttribute('data-v') || 'open'); return; }
    if (act === 'closeTaxiSheet') { closeOverlay('v393TaxiSheet'); return; }
    if (act === 'taxiGo') { var tsg = activeShopForSheet() || (activeUState() && activeUState().shop); closeOverlay('v393TaxiSheet'); if (tsg) openTaxi(node.getAttribute('data-provider') || 'uber', tsg); return; }
    if (act === 'closeManageSheet') { closeOverlay('v393ManageSheet'); return; }
    if (act === 'managePickShop') { pickManageShop(node.getAttribute('data-id') || ''); return; }
    if (act === 'ownerSlotGuests') { openSlotGuests(O.date, node.getAttribute('data-time') || ''); return; }
    if (act === 'closeGuestCards') { closeOverlay('v393GuestCardsModal'); return; }
    if (act === 'guestCardChat') { var gcRid = node.getAttribute('data-room') || ''; closeOverlay('v393GuestCardsModal'); if (gcRid) openRoom(gcRid); return; }
    if (act === 'guestCardAccept') { var gcIdA = node.getAttribute('data-id') || ''; closeOverlay('v393GuestCardsModal'); ownerBkAct(gcIdA, 'accept'); return; }
    if (act === 'guestCardReject') { var gcIdR = node.getAttribute('data-id') || ''; closeOverlay('v393GuestCardsModal'); ownerBkAct(gcIdR, 'reject'); return; }
    if (act === 'ownerPreview') { ownerEnterPreview(); return; }
    if (act === 'ownerBack') { ownerBackFromPreview(); return; }
    if (act === 'ownerContact') { openOperatorContactSheet(); return; }
    if (act === 'ownerBasicSave') { ownerBasicSave(); return; }
    /* v386: 가게 소개글 — 네이버 스마트에디터 모달 */
    if (act === 'openEditor') { openShopEditor(); return; }
    if (act === 'closeLocSheet') { closeOverlay('v386LocSheet'); RM.locShop = null; return; }
    if (act === 'shopCardChat') { chatWithShop(RM.cardShop || (activeUState() && activeUState().shop)); return; }
    if (act === 'shopCardSave') { shopCardSaveClick(); return; }
    if (act === 'shopCardShare') { shopCardShareClick(); return; }
    if (act === 'closeShopCard') { closeOverlay('v386ShopCardSheet'); RM.cardShop = null; return; }
    if (act === 'ownerPhotoDel') { ownerPhotoDel(Number(node.getAttribute('data-i'))); return; }
    if (act === 'ownerPhotoCover') { ownerPhotoCover(Number(node.getAttribute('data-i'))); return; }
    /* v388 64번: 짧은 영상·GIF · 홍보 영상 링크 */
    if (act === 'promoLinkOpen') { syncOwnerDom(); openPromoLinkSheet(); return; }
    if (act === 'closePromoLink') { closeOverlay('v388PromoLinkSheet'); return; }
    if (act === 'promoLinkSave') { promoLinkSaveClick(); return; }
    if (act === 'promoLinkDel') { promoLinkDel(); return; }
    if (act === 'promoVideoDel') { promoVideoDel(); return; }
    if (act === 'ownerSecPick') { ownerSecPick(Number(node.getAttribute('data-i'))); return; }
    if (act === 'ownerSecAdd') { ownerSecAdd(); return; }
    if (act === 'ownerSecDel') { ownerSecDel(Number(node.getAttribute('data-i'))); return; }
    if (act === 'ownerRecFill') { ownerRecFill(); return; }
    if (act === 'ownerItemAdd') { ownerItemAdd(); return; }
    if (act === 'ownerItemDel') { ownerItemDel(Number(node.getAttribute('data-j'))); return; }
    if (act === 'ownerSectionsSave') { ownerSectionsSave(); return; }
    if (act === 'ownerSchedSec') { ownerSchedSecPick(String(node.getAttribute('data-id') || '')); return; }
    if (act === 'ownerCalPrev') { ownerCalShift(-1); return; }
    if (act === 'ownerCalNext') { ownerCalShift(1); return; }
    if (act === 'ownerCalDay') { ownerCalDayPick(String(node.getAttribute('data-day') || '')); return; }
    if (act === 'ownerSlotAdd') { ownerSlotAdd(); return; }
    if (act === 'ownerAllSecApply') { ownerAllSecApply(); return; }
    if (act === 'ownerPrevCopy') { ownerPrevCopy(); return; }
    if (act === 'ownerSlotFill') { ownerSlotFill(); return; }
    if (act === 'ownerSlotDel') { ownerSlotDel(Number(node.getAttribute('data-idx'))); return; }
    if (act === 'ownerSlotFull') { ownerSlotFull(Number(node.getAttribute('data-idx'))); return; }
    if (act === 'ownerSlotAuto') { ownerSlotAuto(); return; }
    if (act === 'ownerCancelRule') { ownerCancelRuleSet(node.getAttribute('data-mode') || 'none'); return; }
    if (act === 'ownerCancelHoursSet') { ownerCancelHoursSet(Number(node.getAttribute('data-h')) || 2); return; }
    if (act === 'promoReqInbox') { openPromoReqInbox(node.getAttribute('data-id') || ''); return; }
    if (act === 'promoReqAct') { promoReqAct(node.getAttribute('data-id') || '', node.getAttribute('data-req') || '', node.getAttribute('data-status') || 'reject'); return; }
    if (act === 'ownerSave') { ownerSaveSchedule(); return; }
    if (act === 'ownerBkAct') { ownerBkAct(node.getAttribute('data-id'), node.getAttribute('data-act2')); return; }
    if (act === 'ownerCounterGo') { ownerCounterGo(node.getAttribute('data-id')); return; }
    if (act === 'ownerCounterClose') { O.counterId = ''; renderOwner(); return; }
    if (act === 'ownerRejectGo') { ownerRejectGo(node.getAttribute('data-id')); return; }
    if (act === 'ownerRejectClose') { O.rejectId = ''; renderOwner(); return; }
    if (act === 'ownerInboxFilter') { O.inboxFilter = String(node.getAttribute('data-f') || 'all'); O.counterId = ''; O.rejectId = ''; renderOwner(); return; }
    if (act === 'closeRoom') { closeRoom(); return; }
    if (act === 'roomSend') { roomSendClick(); return; }
    if (act === 'roomAccept') { roomAction('accept'); return; }
    if (act === 'roomReject') { roomAction('reject'); return; }
    if (act === 'roomCancelApprove') { roomAction('cancel_approve'); return; }
    if (act === 'roomCancelReject') { roomAction('cancel_reject'); return; }
    if (act === 'roomCopyAddr') { var sb1 = RM.booking ? shopOfBooking(RM.booking) : null; if (sb1) copyText(sb1.localAddress || sb1.address || '', '현지어 주소를 복사했어요'); return; }
    if (act === 'roomMap') { var sb2 = RM.booking ? shopOfBooking(RM.booking) : null; if (sb2) openMap(sb2); return; }
    if (act === 'roomTaxiSheet') { var sb5 = RM.booking ? shopOfBooking(RM.booking) : null; if (sb5) openTaxiSheet(sb5); return; }
    if (act === 'roomGrab') { var sb3 = RM.booking ? shopOfBooking(RM.booking) : null; if (sb3) openExt(taxiUrlGrab(sb3)); return; }
    if (act === 'roomBolt') { var sb4 = RM.booking ? shopOfBooking(RM.booking) : null; if (sb4) openExt(taxiUrlBolt(sb4)); return; }
    if (act === 'promoBack') { try { if (window.jb276 && jb276.panelBack) jb276.panelBack(); } catch (e7) { } syncPromoPanel(); return; }
    if (act === 'promoWrite') { openPromoWarn(); return; }
    if (act === 'closePromoWarn') { closeOverlay('v381PromoWarn'); return; }
    if (act === 'promoWarnAgree') { closeOverlay('v381PromoWarn'); openPromoForm(); return; }
    if (act === 'closePromoForm') { closeOverlay('v381PromoForm'); return; }
    if (act === 'promoSubmit') { promoSubmitClick(); return; }
    /* v392 71번: 공식 제휴사(오너 모드) 내려두기·다시 공개·삭제(2단계 확인) */
    if (act === 'ownerPause') { ownerSetStatus('paused'); return; }
    if (act === 'ownerResume') { ownerSetStatus('active'); return; }
    if (act === 'ownerDelAsk') { openOwnerDelConfirm(); return; }
    if (act === 'ownerDelNo') { closeOverlay('v392OwnerDelModal'); return; }
    if (act === 'ownerDelYes') { ownerDelConfirm(); return; }
    if (act === 'closeOpContact') { closeOverlay('v396ContactSheet'); return; }
    if (act === 'ownerContactChat') { operatorContactChat(); return; }
    if (act === 'ownerContactMail') { operatorContactMail(false); return; };
    /* v392 68·71번: 무료 홍보 게시판 실서버 — 상세 · 예약 요청 · 내 글 내려두기/다시 공개/삭제 */
    if (act === 'promoOpen') { openPromoDetail(node.getAttribute('data-id')); return; }
    if (act === 'closePromoDetail') { closeOverlay('v392PromoDetail'); return; }
    if (act === 'closeReviewsSheet') { closeOverlay('v392ReviewsSheet'); try { var sR = activeUState(); if (sR && sR.detailTab === 'reviews') { sR.detailTab = 'options'; uPaint(sR); } } catch (eRS) { } return; }
    if (act === 'promoReload') { promoLoad(true); return; }
    if (act === 'promoPause') { promoSetStatus(node.getAttribute('data-id'), 'paused'); return; }
    if (act === 'promoResume') { promoSetStatus(node.getAttribute('data-id'), 'active'); return; }
    if (act === 'promoDelAsk') { openPromoDelConfirm(node.getAttribute('data-id')); return; }
    if (act === 'promoDelNo') { closeOverlay('v392PromoDelModal'); return; }
    if (act === 'promoDelYes') { promoDeleteConfirm(node.getAttribute('data-id')); return; }
    if (act === 'promoReqSubmit') { promoReqSubmit(node.getAttribute('data-id')); return; }
    if (act === 'promoPhotoDel') { promoFormPhotoDel(Number(node.getAttribute('data-i'))); return; }
  }
  function onDocChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg) return;
      var id = tg.id;
      if (id === 'v381PhotoInput') {
        /* v396 78번: FileList 를 먼저 배열로 선복사한 뒤 input.value 를 비운다 — 비우면 1~2장만 남는 버그 방지 */
        var fs0 = []; try { fs0 = Array.prototype.slice.call(tg.files || []); } catch (eF0) { fs0 = []; }
        try { tg.value = ''; } catch (e1) { }
        try { handlePhotoFiles(fs0); } catch (e0) { }
        return;
      }
      if (id === 'v388PromoMediaInput') {
        var fm0 = []; try { fm0 = Array.prototype.slice.call(tg.files || []); } catch (eFm) { fm0 = []; }
        try { tg.value = ''; } catch (eM1) { }
        try { handlePromoMediaFiles(fm0); } catch (eM0) { }
        return;
      }
      if (id === 'v392PromoPhotos') {
        var fp0 = []; try { fp0 = Array.prototype.slice.call(tg.files || []); } catch (eFp) { fp0 = []; }
        try { tg.value = ''; } catch (ePP1) { }
        try { handlePromoFormPhotos(fp0); } catch (ePP0) { }
        return;
      }
      if (id === 'v381MsgDate' || id === 'v381MsgTime') { M.err = ''; showMsgNote(); return; }
      if (tg.getAttribute && tg.getAttribute('data-v385-blkphoto') != null) { return; }   /* v386: inline 블록 에디터 제거 — 소개글은 #v386EditorModal 이 담당 */
      if (id === 'v381OBMapUrl' || id === 'v381OBAddress') {
        var bbLoc = B385();
        if (bbLoc && O.form) {
          var gotC = bbLoc.parseCoordsFromText(String(tg.value || ''));
          if (gotC) {
            syncOwnerDom();
            O.form.lat = gotC.lat; O.form.lng = gotC.lng; syncLocHidden();
            var lnC = el('v385LocNote'); if (lnC) lnC.textContent = '위치 좌표를 찾았어요 · ' + gotC.lat.toFixed(6) + ', ' + gotC.lng.toFixed(6);
          }
        }
        return;
      }
      if (id === 'v381OBCategory') {
        if (O.form) O.form.category = String(tg.value || 'massage');
        var cw = el('v393CatLabelWrap'); if (cw) cw.hidden = (String(tg.value || '') !== 'etc');
        return;
      }
      if (id === 'v381PfCategory') {
        var pw = el('v393PfCatLabelWrap'); if (pw) pw.hidden = (String(tg.value || '') !== 'etc');
        return;
      }
      if (id === 'v393DayOff') { ownerSetDayOff(String(tg.getAttribute('data-day') || O.date || ''), !!tg.checked); return; }
      /* v394: 취소 규정 시간 · 할인권 ON/OFF · 할인율 직접 입력 · 시간대 안내 갱신 */
      if (id === 'v381OBCancelHours') {
        var hv = Math.floor(Number(tg.value) || 0);
        if (O.form) {
          if (hv >= 1 && hv <= 720) { O.form.cancelCutoffHours = hv; O.form._v394CancelHours = hv; }
          var hnt = el('v394CancelRuleHint'); if (hnt) hnt.textContent = cancelRuleOf({ cancelCutoffHours: hv >= 1 ? hv : 2 }).label + ' · 유저가 예약하기 전에 이 규정을 다시 확인해요';
          var prs = qsa('#v394CancelPresets .v394PresetBtn'); for (var pi2 = 0; pi2 < prs.length; pi2++) { if (Number(prs[pi2].getAttribute('data-h')) === hv) prs[pi2].classList.add('on'); else prs[pi2].classList.remove('on'); }
        }
        return;
      }
      if (id === 'v381OBPromoEnabled') {
        if (O.form) O.form.promoBenefitEnabled = !!tg.checked;
        var pf = el('v394PromoFld'); if (pf) { if (tg.checked) pf.classList.remove('off'); else pf.classList.add('off'); }
        return;
      }
      if (id === 'v381OBPromoPct') {
        var cw = el('v394PromoPctCustomWrap'); if (cw) cw.hidden = (String(tg.value || '') !== 'custom');
        if (O.form) {
          if (String(tg.value || '') === 'custom') { var ce = el('v381OBPromoPctCustom'); O.form.promoDiscountPct = ce ? Math.max(0, Math.min(90, Math.round(Number(ce.value) || 0))) : 0; }
          else O.form.promoDiscountPct = Math.max(0, Math.min(90, Math.round(Number(tg.value) || 0)));
        }
        return;
      }
      if (id === 'v381OSecEnabled') { var sec = (O.form && O.form.sections) ? O.form.sections[O.secIdx] : null; if (sec) sec.enabled = !!tg.checked; return; }
      if (tg.classList && tg.classList.contains('v381ItemIn')) {
        var sec2 = (O.form && O.form.sections) ? O.form.sections[O.secIdx] : null; if (!sec2) return;
        var card = tg.closest ? tg.closest('.v381ItemCard') : null; if (!card) return;
        var j = Number(card.getAttribute('data-j')); var it = (sec2.items || [])[j]; if (!it) return;
        var k = tg.getAttribute('data-k');
        if (k === 'durationMin') it.durationMin = Math.max(0, Math.floor(Number(tg.value) || 0));
        else if (k === 'price') it.price = Number(tg.value) || 0;
        else if (k === 'currency') it.currency = String(tg.value || 'THB');
        else if (k === 'quoteOnly') it.quoteOnly = !!tg.checked;
        else if (k === 'name') it.name = String(tg.value || '');
        else if (k === 'description') it.description = String(tg.value || '');
        return;
      }
    } catch (e0) { }
  }
  function onDocInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg) return;
      var id = tg.id;
      if (id === 'v381RoomText') { RM.text = String(tg.value || ''); return; }
      if (id === 'v381BkMemo') { var S = activeUState(); S.note = String(tg.value || ''); return; }
      if (id === 'v381BkCity') { R.city = String(tg.value || ''); return; }
      if (id === 'v381OBRegion') {
        if (O.form) { O.form.region = String(tg.value || ''); O.form.tz = tzForCity(O.form.region + ' ' + (O.form.country || '')) || O.form.tz || ''; }
        var tzN = el('v394TzNote');
        if (tzN) { var tzs = tzForCity(String(tg.value || '') + ' ' + ((O.form && O.form.country) || '')); tzN.setAttribute('data-tz', tzs); tzN.textContent = tzs ? ('현지 시간대 자동 설정 · ' + tzs + ' · 예약 시간과 취소 마감을 이 시간대로 계산해요') : '지역(도시)을 적으면 현지 시간대(tz)를 자동으로 맞춰 드려요'; }
        return;
      }
      if (id === 'v381OBPromoPctCustom') { if (O.form) O.form.promoDiscountPct = Math.max(0, Math.min(90, Math.round(Number(tg.value) || 0))); return; }
      if (id === 'v394BreakStart' || id === 'v394BreakEnd') { breakRangeNow(); return; }
      if (id === 'v388PromoLinkInput') {
        var pvL = el('v388LinkPrev');
        if (pvL) { pvL.className = 'v388LinkPrev'; pvL.innerHTML = promoLinkPrevHtml(String(tg.value || '')); }
        return;
      }
      if (id === 'v381OwnerPin') { O.pinCode = String(tg.value || ''); return; }
      if (tg.classList && tg.classList.contains('v381ItemIn')) { onDocChange(ev); return; }
      if (id === 'v381OSecName') { var sec = (O.form && O.form.sections) ? O.form.sections[O.secIdx] : null; if (sec) sec.name = String(tg.value || ''); return; }
    } catch (e0) { }
  }
  function onDocKey(ev) {
    try {
      if (!ev || ev.key !== 'Enter' || !ev.target) return;
      var id = ev.target.id;
      if (id === 'v381OwnerPin') { ev.preventDefault(); ownerPinGoClick(); return; }
      if (id === 'v381RoomText') { ev.preventDefault(); roomSendClick(); return; }
      if (id === 'v381NewSecName') { ev.preventDefault(); ownerSecAdd(); return; }
      if (id === 'v381BkCity') { ev.preventDefault(); syncUInputs(R); R.shops = null; R.msg = ''; R.err = ''; uPaint(R); uLoadShops(R); return; }
    } catch (e0) { }
  }
  function onDocDown(ev) { rememberFriendTarget(ev); }
  function onDocScroll(ev) {
    try {
      var tg = ev && ev.target;
      if (tg && (tg.id === 'v381BkPhotos' || tg.id === 'v386HeroTrack')) onHeroScroll(el('v381BkPhotos'));
      else if (tg && tg.id === 'v381BkPhotos') onHeroScroll(tg);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  초기화
   * ------------------------------------------------------------------ */
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { hookAfterRender(); } catch (e1) { }
    try { hookFriendMenu(); } catch (e2) { }
    try { watchV366Sheet(); ensureOwnerEntry(); ensureTabLabel(); ensurePromoGrid(); syncPromoPanel(); } catch (e3) { }
    try {
      var st = ch3State();
      if (st && st.open && st.view === 'tabs' && st.tab === 'autoreserve' && !st.sheet && !el('v381BookRoot')) afterRender381();
    } catch (e4) { }
    try {
      var rm = el('v381RoomModal');
      if (rm && !rm.hidden && RM.roomId && RM.loaded && nowMs() - RM.lastLoad > 2500) loadRoom(false);
    } catch (e5) { }
    try { syncFabVisibility(); } catch (e6) { }
  }
  function init() {
    try { injectCss(); } catch (e1) { }
    try { addStrings(); } catch (e2) { }
    try {
      document.addEventListener('click', onDocClick, false);
      document.addEventListener('change', onDocChange, true);
      document.addEventListener('input', onDocInput, true);
      document.addEventListener('keydown', onDocKey, true);
      document.addEventListener('mousedown', onDocDown, true);
      document.addEventListener('touchstart', onDocDown, true);
      document.addEventListener('scroll', onDocScroll, true);
      /* v388 62번: 다른 앱에 다녀와 예약 홈으로 돌아오면 GET /shops 를 다시 불러온다 */
      document.addEventListener('visibilitychange', function () {
        try { if (document.hidden) return; if (bookActive() && R.view === 'shops') uLoadShops(R); } catch (eV) { }
      });
    } catch (e3) { }
    try { hookAfterRender(); } catch (e4) { }
    try { hookFriendMenu(); } catch (e5) { }
    /* v386: 좌우 스와이프 모드 전환 제거 — 상단 모드 버튼 클릭으로만 전환 */
    try { ensurePromoGrid(); } catch (e6) { }
    try { setTimeout(function () { try { afterRender381(); } catch (e7) { } }, 300); } catch (e8) { }
    try { setTimeout(function () { try { afterRender381(); } catch (e9) { } }, 1200); } catch (e10) { }
    try { setInterval(tick, 600); } catch (e11) { }
  }

  /* ------------------------------------------------------------------ *
   *  내보내기
   * ------------------------------------------------------------------ */
  window.jb381 = {
    version: VERSION, WORKER_ROOT: API_BASE, API_BASE: API_BASE, CONTACT_MSG: CONTACT_MSG, LS: LS,
    api: {
      ownerMe: ownerMe, ownerPinIssue: ownerPinIssue, ownerClaim: ownerClaim, ownerShopPut: ownerShopPut,
      ownerShopGet: ownerShopGet, ownerShopPatch: ownerShopPatch, ownerShopDelete: ownerShopDelete, ownerShopCreate: ownerShopCreate,
      ownerShopsList: ownerShopsList, ownerMediaUpload: ownerMediaUpload,
      promoPostsList: promoPostsList, promoPostGet: promoPostGet, promoPostCreate: promoPostCreate, promoPostPatch: promoPostPatch, promoPostDelete: promoPostDelete,
      promoPostRequest: promoPostRequest, promoPostRequests: promoPostRequests, promoPostRequestAct: promoPostRequestAct,
      shopsList: shopsList, shopGet: shopGet, getSchedule: getSchedule, putSchedule: putSchedule, apiErrText: apiErrText,
      createBooking: createBooking, mineBookings: mineBookings, ownerBookings: ownerBookings, bookingAction: bookingAction,
      roomMessages: roomMessages, roomSend: roomSend, roomRead: roomRead,
      createScheduleMsg: createScheduleMsg, listScheduleMsgs: listScheduleMsgs, listRoomScheduleMsgs: listRoomScheduleMsgs, cancelScheduleMsg: cancelScheduleMsg,
      isLive: isLive
    },
    owner: { open: openOwner, state: function () { return O; }, preview: ownerEnterPreview, recFill: ownerRecFill, render: renderOwner, saveAll: ownerSaveAll, note: ownerSetNote, setRole: function (r) { O.role = (String(r) === 'staff') ? 'staff' : 'owner'; try { if (O.step === 'home') renderOwner(); } catch (eRl) { } return O.role; }, isStaffLocked: isStaffLocked },
    msg: { open: openReserveMsg, state: function () { return M; } },
    book: { state: function () { return R; }, previewState: function () { return P; }, paint: paintBookTab, refresh: ensureBookData, openShop: function (id) { uOpenShop(R, id); },
      paintState: function (st) { try { return uPaint(st || R); } catch (ePS) { return false; } },
      submit: function (st) { try { uSubmit(st || R); return true; } catch (eSub) { return false; } },
      loadMine: function () { try { uLoadMine(R); return true; } catch (eLM) { return false; } },
      cancel: function (id) { try { uCancelBooking(R, String(id || '')); return true; } catch (eCancel) { return false; } },
      requestCancel: function (id) { try { uRequestCancelBooking(R, String(id || '')); return true; } catch (eReqCancel) { return false; } },
      openRoom: function (roomId) { try { openRoom(String(roomId || '')); return true; } catch (eOR) { return false; } },
      activeState: activeUState
    },
    room: { open: openRoom, close: closeRoom, state: function () { return RM; } },
    sector: {
      isAuthed: function () { return !!OWNER_SECTOR.authed; },
      check: checkOwnerAuthed,
      active: function () { return !!(window.__v385SectorActive && window.__v385SectorActive()); },
      switchTo: function (mode) { if (mode === 'owner') return openOwner(); return closeOwnerToUser(); },
      barHtml: sectorBarHtml
    },
    autoFab: function () { return el('v385AutoFab'); },
    isMyShop: isMyShopId, openShopEditor: openShopEditor, shopCard: { open: openShopCardSheet, save: shopCardSaveClick, share: shopCardShareClick, chat: chatWithShop },
    v386: { showFab: v386ShouldShowFab, syncFab: syncFabVisibility },
    promo: { open: openPromo, list: promoList, validate: promoValidate, add: promoAdd, hasContactInfo: contactScore, warnOpen: openPromoWarn, formOpen: openPromoForm, load: promoLoad, detailOpen: openPromoDetail, setStatus: promoSetStatus, del: promoDeleteConfirm, state: function () { return PR; } },
    promoOps: { pause: ownerSetStatus, delConfirm: ownerDelConfirm, delAsk: openOwnerDelConfirm },
    card: { mine: myUserCard },
    util: { ymd: ymd, todayStr: todayStr, discSnap: discSnap, discAppliedOf: discAppliedOf, origTotalOf: origTotalOf, discPriceHtml: discPriceHtml, discUnitHtml: discUnitHtml, discPriceText: discPriceText, itemHasDiscount: itemHasDiscount, itemSalePrice: itemSalePrice, HERO_FX: HERO_FX, HERO_SPD: HERO_SPD, HERO_FX_V2: HERO_FX_V2, HERO_MOOD: HERO_MOOD, normHeroFx: normHeroFx, normHeroSpeed: normHeroSpeed, normHeroMood: normHeroMood, normHeroFxV2: normHeroFxV2, contactFieldLabel: contactFieldLabel, isStaffLocked: isStaffLocked, fetchShopCoverFor: fetchShopCoverFor, shopCoverOfId: shopCoverOfId, catLabelOf: catLabelOf, catOptions: catOptions, addDaysStr: addDaysStr, validDate: validDate, validTime: validTime, addMinutes: addMinutes, krwApprox: krwApprox, taxiUrlGrab: taxiUrlGrab, taxiUrlBolt: taxiUrlBolt, googleMapUrl: googleMapUrl, googleMapDirUrl: googleMapDirUrl, mapCoordsOf: mapCoordsOf, distanceKm: distanceKm, taxiOptionsFor: taxiOptionsFor, taxiLinksFor: taxiLinksFor, shopCountryOf: shopCountryOf, openTaxi: openTaxi, openTaxiSheet: openTaxiSheet, isClosedToday: isClosedToday, bizBadgeLabel: bizBadgeLabel, ownerSwitchShop: ownerSwitchShop, overlay: overlay, closeOverlay: closeOverlay, toast: toast, copyText: copyText, esc: esc, money: money, comma: comma, fmtSlotDate: fmtSlotDate, parseYmd: parseYmd, pad2: pad2, tzForCity: tzForCity, cancelRuleOf: cancelRuleOf, promoDiscountOf: promoDiscountOf, isPremium: isPremium, hiddenBookingMap: hiddenBookingMap, STATUS_LAB: STATUS_LAB },
    afterRender: afterRender381, tick: tick
  };

  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
