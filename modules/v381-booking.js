/* =====================================================================
   v381 (1.0.181 / 381) 예약 메시지 · 오너 모드 · 예약 탭 · 업체 홍보 게시판
     (modules/v381-booking.js · v347-gems v381-loader 가 불러온다 · index.html 무증가)
     ① BeeChat 예약 메시지 — 친구 롱프레스 메뉴에 「예약 메시지」 → 날짜·시간·문구 (+자동 번역) → 예약 걸기
        · 내 예약 메시지 목록·취소 · POST /ch3/schedule (targetUid) · GET /ch3/schedule ·
          GET /ch3/rooms/:roomId/schedule · DELETE /ch3/schedule/:id (미배포 404/405 → 로컬 폴백)
     ② BeeChat 오너 모드 — 설정 시트의 「오너 모드 (사업자)」 → 1회성 6자리 PIN (POST /owner/claim, 하드코딩 PIN 없음)
        · GET /owner/me · 달력·시간표 편집 GET/PUT /owner/shops/:shopId/schedule (최대 31일 · 48슬롯 · 요일 반복)
        · 들어온 예약 승인 / 다른 시간 제안 / 거절 / 완료 (POST /bookings/:id/action)
     ③ 예약 탭 (기존 #32 자동 예약 리뉴얼 · 전화 기능 제외) — 겉 탭 이름 「예약」
        · 업체 목록(카테고리·도시 검색 GET /shops) → 실시간 시간표 → 직접 예약 / 1:1 번역 채팅 /
          자동 예약 / 「AI 자동 예약 (프리미엄)」 버튼(무료·PRO 는 안내 팝업) · 내 예약 목록·취소
     ④ 커뮤니티 「업체 홍보 게시판」 — 상단 공식 제휴사(1호점 1년 무료 / 2~5호점 6개월 무료 · 프리미엄 회원 전용 할인권)
        · 하단 일반 업체 홍보글(디지털 명함 필수 연동 · 외부 연락처 정규식 차단 · 업체당 글 1개 · 동일 글 반복 차단)
        · 글쓰기 전 주의사항 팝업 → 동의 후 글쓰기 · 일반 업체 $1 개설비·문자 인증·월간 평점(3.5↓ 제한 / 4.5↑ 연장)·추천인 10명 안내
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb381) return;
  var VERSION = 381;
  var WORKER_ROOT = 'https://june-bee-ai.junseongwon544.workers.dev';
  var CONTACT_MSG = '외부 연락처를 적으면 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.';
  var CATS = [
    { k: 'all', label: '전체' }, { k: 'massage', label: '마사지' }, { k: 'restaurant', label: '레스토랑' },
    { k: 'cafe', label: '카페' }, { k: 'tour', label: '투어' }, { k: 'beauty', label: '뷰티' }
  ];
  var CATLAB = { massage: '마사지', restaurant: '레스토랑', cafe: '카페', tour: '투어', beauty: '뷰티', shop: '일반 업체' };
  var WD = ['일', '월', '화', '수', '목', '금', '토'];
  var STATUS_LAB = { requested: '요청됨', approved: '승인됨', counter_proposed: '다른 시간 제안', rejected: '거절됨', cancelled: '취소됨', completed: '완료' };

  var SEED_SHOPS = [
    { shopId: 'shp_bkk_001', name: 'Lek Massage', category: 'massage', city: 'Bangkok', tz: 'Asia/Bangkok', cardId: 'card_lek', ownerUid: 'u_somchai', status: 'active', tier: 'pilot_1y', tierLabel: '1호점 · 1년 무료', ratingAvg: 4.8, ratingCount: 14, couponText: '프리미엄 회원 10% 할인', desc: '아속역 3분 · 타이 전통 마사지' },
    { shopId: 'shp_bkk_002', name: 'Baan Thai Kitchen', category: 'restaurant', city: 'Bangkok', tz: 'Asia/Bangkok', cardId: 'card_baan', ownerUid: '', status: 'active', tier: 'pilot_6m', tierLabel: '2호점 · 6개월 무료', ratingAvg: 4.6, ratingCount: 9, couponText: '프리미엄 회원 웰컴 드링크', desc: '태국 가정식 · 저녁 예약' },
    { shopId: 'shp_bkk_003', name: 'Siam Coffee Roasters', category: 'cafe', city: 'Bangkok', tz: 'Asia/Bangkok', cardId: 'card_siam', ownerUid: '', status: 'active', tier: 'pilot_6m', tierLabel: '3호점 · 6개월 무료', ratingAvg: 4.7, ratingCount: 6, couponText: '프리미엄 회원 사이즈업 무료', desc: '스페셜티 원두 · 아침 8시 오픈' },
    { shopId: 'shp_pty_001', name: 'Pattaya Sunset Tour', category: 'tour', city: 'Pattaya', tz: 'Asia/Bangkok', cardId: 'card_sunset', ownerUid: '', status: 'active', tier: 'pilot_6m', tierLabel: '4호점 · 6개월 무료', ratingAvg: 4.5, ratingCount: 5, couponText: '프리미엄 회원 5% 할인', desc: '코랄섬 스노클링 반일 투어' },
    { shopId: 'shp_tyo_001', name: 'Sakura Nail & Spa', category: 'beauty', city: 'Tokyo', tz: 'Asia/Tokyo', cardId: 'card_sakura', ownerUid: '', status: 'active', tier: 'pilot_6m', tierLabel: '5호점 · 6개월 무료', ratingAvg: 4.4, ratingCount: 4, couponText: '프리미엄 회원 10% 할인', desc: '시부야 · 젤 네일과 헤드 스파' },
    { shopId: 'shp_sel_001', name: 'Myeongdong Skin Lab', category: 'beauty', city: 'Seoul', tz: 'Asia/Seoul', cardId: 'card_skin', ownerUid: '', status: 'active', tier: 'general', tierLabel: '일반 입점', ratingAvg: 4.2, ratingCount: 3, couponText: '', desc: '명동 · 피부 관리 예약제' }
  ];

  var LS = {
    SCHEDMSG: 'jb381_schedmsg_v1', SCHED: 'jb381_schedules_v1', BOOK: 'jb381_bookings_v1',
    OWNER: 'jb381_owner_v1', PROMO: 'jb381_promo_v1'
  };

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
  function diffDays(a, b) { return Math.round((parseYmd(b).getTime() - parseYmd(a).getTime()) / 86400000); }
  function validDate(s) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(s || ''))) return false;
    var p = String(s).split('-'); var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    return d.getFullYear() === Number(p[0]) && d.getMonth() === Number(p[1]) - 1 && d.getDate() === Number(p[2]);
  }
  function validTime(s) { return /^([01]\d|2[0-3]):[0-5]\d$/.test(String(s || '')); }
  function hex(n) { var s = ''; for (var i = 0; i < n; i++) s += Math.floor(Math.random() * 16).toString(16); return s; }
  function hashStr(s) { var h = 0; for (var i = 0; i < s.length; i++) h = ((h * 31) + s.charCodeAt(i)) >>> 0; return h; }
  function fmtSendAt(ms) { var d = new Date(Number(ms) || 0); return ymd(d) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes()); }
  function loadJson(k, def) { try { var raw = localStorage.getItem(k); if (raw == null) return def; var o = JSON.parse(raw); return o == null ? def : o; } catch (e) { return def; } }
  function saveJson(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); return true; } catch (e) { return false; } }
  function toast(m) {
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
  function shopById(id) { for (var i = 0; i < SEED_SHOPS.length; i++) if (SEED_SHOPS[i].shopId === id) return SEED_SHOPS[i]; return null; }
  function pubShop(s) {
    if (!s) return null;
    return { shopId: s.shopId, name: s.name, category: s.category, city: s.city, tz: s.tz, cardId: s.cardId, status: s.status, tier: s.tier, tierLabel: s.tierLabel || '', ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0, couponText: s.couponText || '', desc: s.desc || '', ownerUid: s.ownerUid || '' };
  }
  function isOfficial(s) { return !!(s && (s.tier === 'pilot_1y' || s.tier === 'pilot_6m')); }

  /* ------------------------------------------------------------------ *
   *  로컬 시드 · 저장소 (목/폴백)
   * ------------------------------------------------------------------ */
  function defaultSlots(shop, date, seedIdx) {
    var base;
    if (shop.category === 'restaurant') base = [['11:30', 4], ['13:00', 4], ['18:00', 4], ['19:30', 4]];
    else if (shop.category === 'cafe') base = [['09:00', 6], ['11:00', 6], ['14:00', 6], ['16:00', 6]];
    else if (shop.category === 'tour') base = [['08:00', 8], ['13:00', 8]];
    else base = [['10:00', 2], ['11:30', 2], ['13:00', 3], ['15:00', 2], ['17:00', 2]];
    var out = [];
    for (var i = 0; i < base.length; i++) {
      var h = hashStr(shop.shopId + date + i) % 5;
      var cap = base[i][1];
      var res = (h === 0) ? 1 : 0;
      if (res > cap - 1) res = 0;
      out.push({ time: base[i][0], capacity: cap, reserved: res, open: (i !== base.length - 1) || (seedIdx % 2 === 0) });
    }
    return out;
  }
  function seedBookings() {
    var t = todayStr();
    var now = nowMs();
    return [
      { bookingId: 'bk_seed_001', shopId: 'shp_bkk_001', shopName: 'Lek Massage', city: 'Bangkok', userUid: 'u_minji', user: { nickname: '민지', avatar: null }, date: addDaysStr(t, 1), time: '13:00', partySize: 2, mode: 'slot', status: 'requested', note: '아이 동반', couponApplied: false, proposedDate: '', proposedTime: '', proposedNote: '', createdAt: now - 3600000, updatedAt: now - 3600000 },
      { bookingId: 'bk_seed_002', shopId: 'shp_bkk_001', shopName: 'Lek Massage', city: 'Bangkok', userUid: 'u_yuki', user: { nickname: 'Yuki', avatar: null }, date: addDaysStr(t, 2), time: '15:00', partySize: 1, mode: 'auto', status: 'requested', note: '가능한 시간 아무 때나', couponApplied: false, proposedDate: '', proposedTime: '', proposedNote: '', createdAt: now - 7200000, updatedAt: now - 7200000 },
      { bookingId: 'bk_seed_003', shopId: 'shp_bkk_001', shopName: 'Lek Massage', city: 'Bangkok', userUid: 'u_carlos', user: { nickname: 'Carlos', avatar: null }, date: addDaysStr(t, 3), time: '15:00', partySize: 1, mode: 'slot', status: 'approved', note: '', couponApplied: false, proposedDate: '', proposedTime: '', proposedNote: '', createdAt: now - 9000000, updatedAt: now - 8000000 },
      { bookingId: 'bk_seed_mine', shopId: 'shp_bkk_002', shopName: 'Baan Thai Kitchen', city: 'Bangkok', userUid: 'me', user: { nickname: '준', avatar: null }, date: addDaysStr(t, 2), time: '18:00', partySize: 2, mode: 'slot', status: 'requested', note: '창가 자리 부탁해요', couponApplied: false, proposedDate: '', proposedTime: '', proposedNote: '', createdAt: now - 1800000, updatedAt: now - 1800000 }
    ];
  }
  function seedPromo() {
    var now = nowMs();
    return [
      { id: 'pr_seed_001', shopName: '오션 스파', category: 'massage', city: 'Pattaya', body: '이번 주 신규 오픈했어요. 시그니처 아로마 90분과 허브 스팀 테라피를 준비했어요. 예약은 디지털 명함으로 받아요.', cardId: 'card_ocean', cardName: '오션 스파 디지털 명함', createdAt: now - 86400000 * 2, mine: false, ratingAvg: 4.6 },
      { id: 'pr_seed_002', shopName: 'Saigon Pho House', category: 'restaurant', city: 'Ho Chi Minh', body: '쌀국수와 분짜를 매일 아침 직접 끓여요. 2층 단체석이 있어 가족 여행객도 편하게 드실 수 있어요.', cardId: 'card_pho', cardName: 'Saigon Pho House 디지털 명함', createdAt: now - 86400000, mine: false, ratingAvg: 4.5 }
    ];
  }
  function ensureData() {
    var sc = loadJson(LS.SCHED, null);
    if (!sc || typeof sc !== 'object') sc = {};
    var changed = false;
    var t0 = todayStr();
    for (var i = 0; i < SEED_SHOPS.length; i++) {
      var shop = SEED_SHOPS[i];
      if (!sc[shop.shopId]) { sc[shop.shopId] = {}; changed = true; }
      for (var d = 0; d < 16; d++) {
        var ds = addDaysStr(t0, d);
        if (!sc[shop.shopId][ds]) { sc[shop.shopId][ds] = { slots: defaultSlots(shop, ds, i), updatedAt: nowMs() }; changed = true; }
      }
    }
    if (changed) saveJson(LS.SCHED, sc);
    var bk = loadJson(LS.BOOK, null);
    if (!bk || !Array.isArray(bk.items)) { bk = { items: seedBookings() }; saveJson(LS.BOOK, bk); }
    var pr = loadJson(LS.PROMO, null);
    if (!pr || !Array.isArray(pr.posts)) { pr = { posts: seedPromo() }; saveJson(LS.PROMO, pr); }
    if (!loadJson(LS.OWNER, null)) saveJson(LS.OWNER, { claim: null, pins: [], attempts: [] });
    if (!loadJson(LS.SCHEDMSG, null)) saveJson(LS.SCHEDMSG, { items: [] });
    return { sched: sc, book: bk, promo: pr };
  }

  /* ------------------------------------------------------------------ *
   *  HTTP (실서버) + 미배포 판별 + 로컬 폴백
   * ------------------------------------------------------------------ */
  function ch3Base() {
    try { var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); if (b) return b; } catch (e0) { }
    return WORKER_ROOT + '/ch3';
  }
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
          return { ok: false, status: st, error: (j && j.error) || ('http_' + st), detail: (j && j.detail) || '', data: j, raw: tx ? String(tx).slice(0, 120) : '' };
        }, function () { return { ok: false, status: st, error: 'http_' + st }; });
      }, function () { return { ok: false, status: 0, error: 'network' }; });
    } catch (e1) { return Promise.resolve({ ok: false, status: 0, error: 'network' }); }
  }
  /* 워커 기본 헬스 응답 200 {"ok":true,"hasKey":true,"colo":...} → 미배포 라우트가 돌려주는 가짜 200 */
  function isDefaultHealth(r) {
    if (!r || !r.ok || !r.data || typeof r.data !== 'object') return false;
    return r.data.hasKey === true && !('owner' in r.data) && !('shops' in r.data) && !('items' in r.data)
      && !('booking' in r.data) && !('days' in r.data) && !('savedDays' in r.data) && !('scheduled' in r.data);
  }
  /* 404/405/501 + 본문 없음/라우트 없음 + 가짜 200 헬스 응답 → not_deployed (실 오류 pin_invalid 등은 그대로) */
  function isMissingRoute(r) {
    if (!r) return false;
    if (r.ok) return isDefaultHealth(r);
    if (r.status === 405 || r.status === 501) return true;
    if (r.status === 404) {
      if (!r.data) return true;
      var er = String(r.error || '');
      if (er === 'not_deployed' || er === 'http_404' || er === 'not_found' || er === 'method_not_allowed') return true;
    }
    return false;
  }
  function shouldFallback(r) { return !r || isMissingRoute(r) || r.status === 0 || r.error === 'network' || r.status >= 500; }

  /* ------------------------------------------------------------------ *
   *  API — 예약 메시지 (/ch3/schedule)
   * ------------------------------------------------------------------ */
  function localSchedMsgs() { var st = loadJson(LS.SCHEDMSG, { items: [] }); if (!st || !Array.isArray(st.items)) st = { items: [] }; return st; }
  function localCreateSchedMsg(p) {
    var st = localSchedMsgs();
    var text = String(p.text || '').trim();
    if (!text) return { ok: false, status: 400, error: 'bad_fields', detail: 'text' };
    if (text.length > 500) return { ok: false, status: 400, error: 'bad_fields', detail: 'text' };
    var sendAt = Number(p.sendAt);
    if (!isFinite(sendAt)) return { ok: false, status: 400, error: 'bad_fields', detail: 'sendAt' };
    var now = nowMs();
    if (sendAt < now + 60000) return { ok: false, status: 400, error: 'bad_fields', detail: 'too_soon' };
    if (sendAt > now + 30 * 86400000) return { ok: false, status: 400, error: 'bad_fields', detail: 'too_far' };
    var own = 0; for (var i = 0; i < st.items.length; i++) if (st.items[i].status === 'pending') own++;
    if (own >= 20) return { ok: false, status: 409, error: 'too_many_scheduled' };
    var uid = String(p.targetUid || '');
    if (!uid) return { ok: false, status: 400, error: 'bad_fields', detail: 'targetUid' };
    if (uid === 'me') return { ok: false, status: 400, error: 'self_message' };
    var existingRoom = null;
    try { var s = ch3State(); if (s && s.rooms) for (var k = 0; k < s.rooms.length; k++) { var r = s.rooms[k]; if (r && r.type === 'dm' && r.members && r.members.indexOf(uid) >= 0 && r.members.indexOf('me') >= 0) { existingRoom = r.roomId; break; } } } catch (e0) { }
    var rec = {
      id: 'sm_' + hex(16), ownerUid: 'me', targetUid: uid, targetName: String(p.targetName || ''), roomId: p.roomId || existingRoom || ('dm_me_' + uid),
      text: text, translatedText: String(p.translatedText || ''), lang: String(p.lang || ''), autoTranslate: !!p.autoTranslate,
      sendAt: sendAt, status: 'pending', createdAt: now, sentAt: 0, messageId: '', attempts: 0, localOnly: true
    };
    st.items.push(rec);
    saveJson(LS.SCHEDMSG, st);
    return { ok: true, roomId: rec.roomId, scheduled: rec, local: true };
  }
  function localListSchedMsgs(roomId) {
    var st = localSchedMsgs(); var out = [];
    for (var i = 0; i < st.items.length; i++) {
      var r = st.items[i]; if (!r || r.status !== 'pending') continue;
      if (roomId && r.roomId !== roomId) continue;
      out.push(r);
    }
    out.sort(function (a, b) { return (a.sendAt || 0) - (b.sendAt || 0); });
    return { ok: true, roomId: roomId || '', items: out, count: out.length, serverTime: nowMs(), local: true };
  }
  function localCancelSchedMsg(id) {
    var st = localSchedMsgs(); var rec = null;
    for (var i = 0; i < st.items.length; i++) if (st.items[i].id === id) rec = st.items[i];
    if (!rec) return { ok: false, status: 404, error: 'not_found' };
    if (rec.ownerUid !== 'me') return { ok: false, status: 403, error: 'forbidden' };
    if (rec.status === 'cancelled') return { ok: true, id: id, cancelled: false };
    if (rec.status === 'sent') return { ok: false, status: 409, error: 'conflict', detail: 'already_sent' };
    rec.status = 'cancelled'; rec.cancelledAt = nowMs();
    saveJson(LS.SCHEDMSG, st);
    return { ok: true, id: id, cancelled: true, local: true };
  }
  function schedMsgLabel(uid, fallback) {
    if (fallback) return fallback;
    try {
      var s = ch3State(); if (s && s.friends) for (var i = 0; i < s.friends.length; i++) if (s.friends[i].userId === uid) return String(s.friends[i].nickname || uid);
    } catch (e0) { }
    return String(uid || '');
  }
  function createScheduleMsg(p) {
    p = p || {};
    var body = { text: String(p.text || ''), sendAt: Number(p.sendAt) || 0, autoTranslate: !!p.autoTranslate };
    if (p.lang) body.lang = String(p.lang);
    if (p.translatedText) body.translatedText = String(p.translatedText);
    if (p.roomId) {
      if (!isLive()) return Promise.resolve(localCreateSchedMsg(p));
      return httpJson('POST', ch3Base() + '/rooms/' + enc(p.roomId) + '/schedule', body).then(function (r) {
        var sc = (r.ok && r.data) ? (r.data.scheduled || (r.data.data && r.data.data.scheduled)) : null;
        if (sc && typeof sc === 'object') return { ok: true, roomId: r.data.roomId || p.roomId, scheduled: sc, live: true };
        if (shouldFallback(r) || r.ok) { var lr = localCreateSchedMsg(p); lr.notDeployedFallback = true; return lr; }
        return r;
      });
    }
    body.targetUid = String(p.targetUid || '');
    if (!isLive()) return Promise.resolve(localCreateSchedMsg(p));
    return httpJson('POST', ch3Base() + '/schedule', body).then(function (r) {
      if (r.ok && r.data && r.data.scheduled && typeof r.data.scheduled === 'object') { var sc2 = r.data.scheduled; return { ok: true, roomId: r.data.roomId || '', roomCreated: !!r.data.roomCreated, scheduled: sc2, live: true }; }
      if (shouldFallback(r) || r.ok) { var lr2 = localCreateSchedMsg(p); lr2.notDeployedFallback = true; return lr2; }
      return r;
    });
  }
  function listScheduleMsgs() {
    if (!isLive()) return Promise.resolve(localListSchedMsgs(''));
    return httpJson('GET', ch3Base() + '/schedule').then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, items: items, count: items.length, live: true }; }
      if (shouldFallback(r) || r.ok) { var lr = localListSchedMsgs(''); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function listRoomScheduleMsgs(roomId) {
    if (!isLive()) return Promise.resolve(localListSchedMsgs(roomId));
    return httpJson('GET', ch3Base() + '/rooms/' + enc(roomId) + '/schedule').then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, roomId: roomId, items: items, count: items.length, live: true }; }
      if (shouldFallback(r) || r.ok) { var lr = localListSchedMsgs(roomId); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function cancelScheduleMsg(id) {
    if (!isLive()) return Promise.resolve(localCancelSchedMsg(id));
    return httpJson('DELETE', ch3Base() + '/schedule/' + enc(id)).then(function (r) {
      if (r.ok && r.data && ('cancelled' in r.data || 'id' in r.data)) return { ok: true, id: id, cancelled: r.data.cancelled !== false, live: true };
      if (shouldFallback(r) || r.ok) { var lr = localCancelSchedMsg(id); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }

  /* ------------------------------------------------------------------ *
   *  API — 업체 목록 · 빈 시간표 · 예약 · 오너
   * ------------------------------------------------------------------ */
  function localShopsList(q) {
    q = q || {};
    var ct = String(q.city || '').trim().toLowerCase();
    var cat = String(q.category || 'all');
    var out = [];
    for (var i = 0; i < SEED_SHOPS.length; i++) {
      var s = SEED_SHOPS[i];
      if (cat && cat !== 'all' && s.category !== cat) continue;
      if (ct && String(s.city || '').toLowerCase().indexOf(ct) < 0 && String(s.name || '').toLowerCase().indexOf(ct) < 0) continue;
      out.push(pubShop(s));
    }
    return out;
  }
  function shopsList(q) {
    q = q || {};
    if (!isLive()) return Promise.resolve({ ok: true, shops: localShopsList(q), mock: true });
    var url = WORKER_ROOT + '/shops?city=' + enc(q.city || '') + '&category=' + enc((q.category && q.category !== 'all') ? q.category : '');
    return httpJson('GET', url).then(function (r) {
      if (r.ok && r.data && (Array.isArray(r.data.shops) || Array.isArray(r.data.items))) {
        var arr = r.data.shops || r.data.items;
        if (arr.length) return { ok: true, shops: arr.map(function (x) { return pubShop(x); }), live: true };
      }
      var nd = isMissingRoute(r) || !!(r && r.ok);
      return { ok: true, shops: localShopsList(q), fallback: true, notDeployed: nd, notDeployedFallback: nd };
    });
  }
  function localGetSchedule(shopId, from, to) {
    ensureData();
    var shop = shopById(shopId); if (!shop) return { ok: false, status: 404, error: 'not_found' };
    from = from || todayStr(); to = to || addDaysStr(from, 6);
    if (!validDate(from) || !validDate(to) || to < from || diffDays(from, to) > 30) return { ok: false, status: 400, error: 'bad_fields', detail: 'range' };
    var sc = loadJson(LS.SCHED, {});
    var days = []; var n = diffDays(from, to);
    for (var i = 0; i <= n; i++) {
      var ds = addDaysStr(from, i);
      var rec = sc[shopId] && sc[shopId][ds];
      var slots = [];
      if (rec && Array.isArray(rec.slots)) {
        var arr = rec.slots.slice();
        arr.sort(function (a, b) { return String(a.time).localeCompare(String(b.time)); });
        for (var j = 0; j < arr.length; j++) {
          var s = arr[j]; var cap = Number(s.capacity) || 0; var res = Number(s.reserved) || 0; var op = s.open !== false;
          slots.push({ time: s.time, capacity: cap, reserved: res, remaining: op ? Math.max(0, cap - res) : 0, open: op });
        }
      }
      days.push({ date: ds, slots: slots });
    }
    var upd = 0; try { upd = (sc[shopId] && sc[shopId][from] && sc[shopId][from].updatedAt) || nowMs(); } catch (e0) { }
    return { ok: true, shopId: shopId, name: shop.name, category: shop.category, city: shop.city, tz: shop.tz, couponText: shop.couponText || '', status: shop.status, from: from, to: to, days: days, updatedAt: upd, local: true };
  }
  function getSchedule(shopId, from, to) {
    if (!isLive()) return Promise.resolve(localGetSchedule(shopId, from, to));
    var url = WORKER_ROOT + '/owner/shops/' + enc(shopId) + '/schedule?from=' + enc(from || '') + '&to=' + enc(to || '');
    return httpJson('GET', url).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.days)) return { ok: true, shopId: r.data.shopId || shopId, name: r.data.name || '', category: r.data.category || '', city: r.data.city || '', tz: r.data.tz || '', couponText: r.data.couponText || '', status: r.data.status || 'active', from: r.data.from || from, to: r.data.to || to, days: r.data.days, updatedAt: r.data.updatedAt || nowMs(), live: true };
      if (shouldFallback(r) || r.ok) { var lr = localGetSchedule(shopId, from, to); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function localPutSchedule(shopId, body) {
    ensureData();
    var shop = shopById(shopId); if (!shop) return { ok: false, status: 404, error: 'not_found' };
    body = body || {};
    var dates = Array.isArray(body.dates) ? body.dates : null;
    if (!dates || !dates.length || dates.length > 31) return { ok: false, status: 400, error: 'bad_fields', detail: 'dates' };
    var sc = loadJson(LS.SCHED, {});
    if (!sc[shopId]) sc[shopId] = {};
    var prepared = {};
    function prep(date, rawSlots) {
      if (!validDate(date)) return { ok: false, status: 400, error: 'bad_fields', detail: 'date' };
      var raw = Array.isArray(rawSlots) ? rawSlots : [];
      if (raw.length > 48) return { ok: false, status: 400, error: 'bad_fields', detail: 'slots' };
      var oldArr = (sc[shopId][date] && Array.isArray(sc[shopId][date].slots)) ? sc[shopId][date].slots : [];
      var seen = {}, out = [];
      for (var i = 0; i < raw.length; i++) {
        var s = raw[i] || {};
        if (!validTime(s.time)) return { ok: false, status: 400, error: 'bad_fields', detail: 'time' };
        if (seen[s.time]) return { ok: false, status: 400, error: 'bad_fields', detail: 'time' };
        seen[s.time] = 1;
        var cap = Number(s.capacity);
        if (!(cap >= 1 && cap <= 20) || Math.floor(cap) !== cap) return { ok: false, status: 400, error: 'bad_fields', detail: 'capacity' };
        var old = null;
        for (var k = 0; k < oldArr.length; k++) if (oldArr[k].time === s.time) old = oldArr[k];
        var res = old ? (Number(old.reserved) || 0) : 0;
        if (cap < res) return { ok: false, status: 400, error: 'bad_fields', detail: 'capacity' };
        out.push({ time: s.time, capacity: cap, reserved: res, open: s.open !== false });
      }
      for (var m = 0; m < oldArr.length; m++) {
        var o = oldArr[m];
        if (!seen[o.time] && (Number(o.reserved) || 0) > 0) return { ok: false, status: 409, error: 'conflict', detail: 'slot_has_reservations' };
      }
      return { ok: true, date: date, slots: out };
    }
    for (var i = 0; i < dates.length; i++) {
      var d = dates[i] || {};
      var pr = prep(String(d.date || ''), d.slots);
      if (!pr.ok) return pr;
      prepared[pr.date] = pr.slots;
    }
    if (body.repeat && Array.isArray(body.repeat.weekdays) && body.repeat.weekdays.length) {
      var first = dates[0] || {};
      var until = String(body.repeat.until || '');
      if (!validDate(until)) return { ok: false, status: 400, error: 'bad_fields', detail: 'until' };
      var today0 = todayStr();
      if (diffDays(today0, until) > 90 || until < first.date) return { ok: false, status: 400, error: 'bad_fields', detail: 'until' };
      var wd = {}; for (var w = 0; w < body.repeat.weekdays.length; w++) wd[Number(body.repeat.weekdays[w])] = 1;
      var baseRaw = (dates[0] && dates[0].slots) || [];
      var span = diffDays(first.date, until);
      for (var dd = 0; dd <= span; dd++) {
        var ds = addDaysStr(first.date, dd);
        var dow = parseYmd(ds).getDay();
        if (!wd[dow] || prepared[ds]) continue;
        var pr2 = prep(ds, baseRaw);
        if (!pr2.ok) return pr2;
        prepared[ds] = pr2.slots;
      }
    }
    var keys = Object.keys(prepared); var now = nowMs(); var outDays = [];
    for (var q = 0; q < keys.length; q++) {
      var dt = keys[q];
      sc[shopId][dt] = { slots: prepared[dt], updatedAt: now };
      outDays.push({ date: dt, slotCount: prepared[dt].length, updatedAt: now });
    }
    saveJson(LS.SCHED, sc);
    return { ok: true, shopId: shopId, savedDays: outDays.length, days: outDays, local: true };
  }
  function putSchedule(shopId, body) {
    if (!isLive()) return Promise.resolve(localPutSchedule(shopId, body));
    return httpJson('PUT', WORKER_ROOT + '/owner/shops/' + enc(shopId) + '/schedule', body).then(function (r) {
      if (r.ok && r.data && (typeof r.data.savedDays === 'number' || Array.isArray(r.data.days))) return { ok: true, shopId: r.data.shopId || shopId, savedDays: r.data.savedDays || 0, days: r.data.days || [], live: true };
      if (shouldFallback(r) || r.ok) { var lr = localPutSchedule(shopId, body); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function localBookingCreate(p) {
    ensureData();
    p = p || {};
    var shop = shopById(p.shopId); if (!shop) return { ok: false, status: 404, error: 'not_found' };
    if (shop.status !== 'active') return { ok: false, status: 409, error: 'shop_unavailable' };
    var party = Number(p.partySize);
    if (!(party >= 1 && party <= 10) || Math.floor(party) !== party) return { ok: false, status: 400, error: 'bad_fields', detail: 'partySize' };
    var date = String(p.date || '');
    if (!validDate(date)) return { ok: false, status: 400, error: 'bad_fields', detail: 'date' };
    var note = String(p.note || '').slice(0, 200);
    var mode = (p.mode === 'auto') ? 'auto' : 'slot';
    var sc = loadJson(LS.SCHED, {});
    var dayRec = sc[shop.shopId] && sc[shop.shopId][date];
    var slots = (dayRec && Array.isArray(dayRec.slots)) ? dayRec.slots.slice() : [];
    slots.sort(function (a, b) { return String(a.time).localeCompare(String(b.time)); });
    function avail(s) { return s && s.open !== false && (Number(s.capacity) - Number(s.reserved)) >= party; }
    var time = '';
    if (mode === 'auto') {
      var tf = String(p.timeFrom || ''), tt = String(p.timeTo || '');
      if (!validTime(tf) || !validTime(tt) || tf > tt) return { ok: false, status: 400, error: 'bad_fields', detail: 'timeFrom' };
      var had0 = loadJson(LS.BOOK, { items: [] });
      var mineAt = {};
      if (Array.isArray(had0.items)) for (var h0 = 0; h0 < had0.items.length; h0++) { var hb = had0.items[h0]; if (hb && hb.userUid === 'me' && hb.shopId === shop.shopId && hb.date === date && ['requested', 'counter_proposed', 'approved'].indexOf(hb.status) >= 0) mineAt[hb.time] = 1; }
      var cand = null;
      for (var i = 0; i < slots.length; i++) if (slots[i].time >= tf && slots[i].time <= tt && avail(slots[i]) && !mineAt[slots[i].time]) { cand = slots[i]; break; }
      if (!cand) return { ok: false, status: 409, error: 'no_slot_available' };
      time = cand.time;
    } else {
      time = String(p.time || '');
      if (!validTime(time)) return { ok: false, status: 400, error: 'bad_fields', detail: 'time' };
      var sl = null;
      for (var j = 0; j < slots.length; j++) if (slots[j].time === time) sl = slots[j];
      if (!sl || sl.open === false) return { ok: false, status: 409, error: 'slot_closed' };
      if ((Number(sl.capacity) - Number(sl.reserved)) < party) return { ok: false, status: 409, error: 'slot_full' };
    }
    var store = loadJson(LS.BOOK, { items: [] });
    if (!Array.isArray(store.items)) store.items = [];
    for (var k = 0; k < store.items.length; k++) {
      var b0 = store.items[k];
      if (b0.userUid === 'me' && b0.shopId === shop.shopId && b0.date === date && b0.time === time && ['requested', 'counter_proposed', 'approved'].indexOf(b0.status) >= 0) {
        return { ok: false, status: 409, error: 'conflict', detail: 'duplicate_request', bookingId: b0.bookingId };
      }
    }
    var bk = {
      bookingId: 'bk_' + hex(16), shopId: shop.shopId, shopName: shop.name, city: shop.city, userUid: 'me', user: { nickname: '준', avatar: null },
      date: date, time: time, partySize: party, mode: mode, status: 'requested', note: note, couponApplied: !!p.couponApplied,
      proposedDate: '', proposedTime: '', proposedNote: '', createdAt: nowMs(), updatedAt: nowMs()
    };
    store.items.unshift(bk);
    saveJson(LS.BOOK, store);
    return { ok: true, booking: bk, push: 'local', local: true };
  }
  function createBooking(p) {
    if (!isLive()) return Promise.resolve(localBookingCreate(p));
    return httpJson('POST', WORKER_ROOT + '/bookings', p).then(function (r) {
      if (r.ok && r.data && r.data.booking && typeof r.data.booking === 'object' && r.data.booking.bookingId) return { ok: true, booking: r.data.booking, push: r.data.push || '', live: true };
      if (shouldFallback(r) || r.ok) { var lr = localBookingCreate(p); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function mineBookings(q) {
    q = q || {};
    if (!isLive()) return Promise.resolve(localMine(q));
    var url = WORKER_ROOT + '/bookings/mine?status=' + enc(q.status || '') + '&limit=' + enc(q.limit || 20);
    return httpJson('GET', url).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, items: items, count: items.length, live: true }; }
      if (shouldFallback(r) || r.ok) { var lr = localMine(q); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function localMine(q) {
    ensureData();
    var store = loadJson(LS.BOOK, { items: [] });
    var out = [];
    for (var i = 0; i < store.items.length; i++) {
      var b = store.items[i];
      if (!b || b.userUid !== 'me') continue;
      if (q && q.status && b.status !== q.status) continue;
      var sh = shopById(b.shopId);
      out.push({
        bookingId: b.bookingId, shopId: b.shopId, shopName: b.shopName || (sh && sh.name) || '', city: b.city || (sh && sh.city) || '',
        date: b.date, time: b.time, partySize: b.partySize, mode: b.mode, status: b.status, note: b.note || '', couponApplied: !!b.couponApplied,
        proposedDate: b.proposedDate || '', proposedTime: b.proposedTime || '', proposedNote: b.proposedNote || '', createdAt: b.createdAt, updatedAt: b.updatedAt
      });
    }
    out.sort(function (a, b) { return (b.createdAt || 0) - (a.createdAt || 0); });
    var lim = Number(q && q.limit) || 20; if (lim > 50) lim = 50;
    out = out.slice(0, lim);
    return { ok: true, items: out, count: out.length, local: true };
  }
  function ownerBookings(shopId, q) {
    q = q || {};
    if (!isLive()) return Promise.resolve(localOwnerBookings(shopId, q));
    var url = WORKER_ROOT + '/owner/shops/' + enc(shopId) + '/bookings?date=' + enc(q.date || '') + '&status=' + enc(q.status || '') + '&limit=' + enc(q.limit || 50);
    return httpJson('GET', url).then(function (r) {
      if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, shopId: shopId, items: items, count: items.length, live: true }; }
      if (shouldFallback(r) || r.ok) { var lr = localOwnerBookings(shopId, q); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function localOwnerBookings(shopId, q) {
    ensureData();
    q = q || {};
    var store = loadJson(LS.BOOK, { items: [] });
    var out = [];
    for (var i = 0; i < store.items.length; i++) {
      var b = store.items[i];
      if (!b || b.shopId !== shopId) continue;
      if (q.status) { if (b.status !== q.status) continue; }
      else if (['requested', 'counter_proposed', 'approved'].indexOf(b.status) < 0) continue;
      if (q.date && b.date !== q.date) continue;
      var u = b.user || { nickname: schedMsgLabel(b.userUid, b.userUid), avatar: null };
      out.push({
        bookingId: b.bookingId, date: b.date, time: b.time, partySize: b.partySize, mode: b.mode, status: b.status, note: b.note || '',
        couponApplied: !!b.couponApplied, user: { nickname: u.nickname || '', avatar: u.avatar || null },
        proposedDate: b.proposedDate || '', proposedTime: b.proposedTime || '', proposedNote: b.proposedNote || '', createdAt: b.createdAt, updatedAt: b.updatedAt
      });
    }
    out.sort(function (a, b) { return (b.createdAt || 0) - (a.createdAt || 0); });
    return { ok: true, shopId: shopId, items: out, count: out.length, local: true };
  }
  function bookingAction(id, action, extra) {
    extra = extra || {};
    var body = { action: String(action || '') };
    if (extra.proposedDate) body.proposedDate = extra.proposedDate;
    if (extra.proposedTime) body.proposedTime = extra.proposedTime;
    if (extra.message) body.message = String(extra.message).slice(0, 200);
    if (!isLive()) return Promise.resolve(localAction(id, body));
    return httpJson('POST', WORKER_ROOT + '/bookings/' + enc(id) + '/action', body).then(function (r) {
      if (r.ok && r.data && r.data.booking && typeof r.data.booking === 'object' && r.data.booking.bookingId) return { ok: true, booking: r.data.booking, push: r.data.push || '', live: true };
      if (shouldFallback(r) || r.ok) { var lr = localAction(id, body); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function localAction(id, body) {
    ensureData();
    var store = loadJson(LS.BOOK, { items: [] });
    var b = null; for (var i = 0; i < store.items.length; i++) if (store.items[i].bookingId === id) b = store.items[i];
    if (!b) return { ok: false, status: 404, error: 'not_found' };
    var sc = loadJson(LS.SCHED, {});
    var action = String(body.action || '');
    var st = b.status;
    function slotOf(date, time) {
      var rec = sc[b.shopId] && sc[b.shopId][date]; if (!rec || !Array.isArray(rec.slots)) return null;
      for (var j = 0; j < rec.slots.length; j++) if (rec.slots[j].time === time) return rec.slots[j];
      return null;
    }
    function takeSlot(date, time) {
      var sl = slotOf(date, time);
      if (!sl || sl.open === false || (Number(sl.capacity) - Number(sl.reserved)) < Number(b.partySize)) return false;
      sl.reserved = Number(sl.reserved) + Number(b.partySize);
      return true;
    }
    if (action === 'approve') {
      if (st === 'requested') {
        if (!takeSlot(b.date, b.time)) return { ok: false, status: 409, error: 'slot_full' };
        b.status = 'approved';
      } else if (st === 'counter_proposed') {
        var d = b.proposedDate || b.date, t = b.proposedTime || b.time;
        if (!takeSlot(d, t)) return { ok: false, status: 409, error: 'slot_full' };
        b.date = d; b.time = t; b.status = 'approved';
      } else return { ok: false, status: 409, error: 'conflict', detail: 'bad_transition' };
    } else if (action === 'counter') {
      if (st !== 'requested') return { ok: false, status: 409, error: 'conflict', detail: 'bad_transition' };
      var pd = String(body.proposedDate || ''), pt = String(body.proposedTime || '');
      if (!validDate(pd) || !validTime(pt)) return { ok: false, status: 400, error: 'bad_fields', detail: 'proposedTime' };
      var sl3 = slotOf(pd, pt);
      if (!sl3 || sl3.open === false) return { ok: false, status: 400, error: 'bad_fields', detail: 'proposed_slot_closed' };
      b.proposedDate = pd; b.proposedTime = pt; b.proposedNote = String(body.message || '').slice(0, 200); b.status = 'counter_proposed';
    } else if (action === 'reject') {
      if (st !== 'requested') return { ok: false, status: 409, error: 'conflict', detail: 'bad_transition' };
      b.status = 'rejected'; if (body.message) b.proposedNote = String(body.message).slice(0, 200);
    } else if (action === 'complete') {
      if (st !== 'approved') return { ok: false, status: 409, error: 'conflict', detail: 'bad_transition' };
      b.status = 'completed'; b.completedAt = nowMs();
    } else if (action === 'cancel') {
      if (st === 'requested' || st === 'counter_proposed') { b.status = 'cancelled'; }
      else if (st === 'approved') {
        var sl4 = slotOf(b.date, b.time);
        if (sl4) sl4.reserved = Math.max(0, Number(sl4.reserved) - Number(b.partySize));
        b.status = 'cancelled';
      } else return { ok: false, status: 409, error: 'conflict', detail: 'bad_transition' };
    } else return { ok: false, status: 400, error: 'bad_fields', detail: 'action' };
    b.updatedAt = nowMs();
    saveJson(LS.BOOK, store); saveJson(LS.SCHED, sc);
    return { ok: true, booking: b, push: 'local', local: true };
  }
  function localOwnerState() {
    var o = loadJson(LS.OWNER, null);
    if (!o || typeof o !== 'object') o = { claim: null, pins: [], attempts: [] };
    if (!Array.isArray(o.pins)) o.pins = [];
    if (!Array.isArray(o.attempts)) o.attempts = [];
    return o;
  }
  function ownerLocalIssuePin(shopId) {
    shopId = shopId || 'shp_bkk_001';
    var o = localOwnerState(); var t = nowMs();
    o.pins = o.pins.filter(function (p) { return p && !p.used && Number(p.exp) > t; });
    var code = ''; for (var i = 0; i < 6; i++) code += Math.floor(Math.random() * 10);
    var rec = { code: code, shopId: shopId, exp: t + 30 * 60000, used: false, issuedAt: t };
    o.pins.push(rec);
    saveJson(LS.OWNER, o);
    return { ok: true, code: code, shopId: shopId, exp: rec.exp, localSim: true };
  }
  function localOwnerClaim(code) {
    var o = localOwnerState(); var t = nowMs();
    code = String(code || '');
    if (!/^\d{6}$/.test(code)) return { ok: false, status: 400, error: 'bad_fields', detail: 'code' };
    o.attempts = o.attempts.filter(function (a) { return t - Number(a) < 600000; });
    if (o.attempts.length >= 5) return { ok: false, status: 429, error: 'rate_limited' };
    o.attempts.push(t);
    var pin = null;
    for (var i = 0; i < o.pins.length; i++) { var p = o.pins[i]; if (p && p.code === code && !p.used && Number(p.exp) > t) { pin = p; break; } }
    if (!pin) { saveJson(LS.OWNER, o); return { ok: false, status: 404, error: 'pin_invalid' }; }
    pin.used = true;
    if (o.claim && o.claim.shopId && o.claim.shopId !== pin.shopId) { saveJson(LS.OWNER, o); return { ok: false, status: 409, error: 'conflict', detail: 'already_claimed' }; }
    o.claim = { shopId: pin.shopId, at: t }; o.attempts = [];
    saveJson(LS.OWNER, o);
    var shop = shopById(pin.shopId);
    return { ok: true, owner: true, shop: pubShop(shop), local: true };
  }
  function localOwnerMe() {
    var o = localOwnerState();
    if (o.claim && o.claim.shopId) {
      var s = shopById(o.claim.shopId);
      if (s) return { ok: true, owner: true, shops: [pubShop(s)], local: true };
    }
    return { ok: true, owner: false, shops: [], local: true };
  }
  function ownerClaim(code) {
    if (!isLive()) return Promise.resolve(localOwnerClaim(code));
    return httpJson('POST', WORKER_ROOT + '/owner/claim', { code: String(code || '') }).then(function (r) {
      if (r.ok && r.data && r.data.shop && typeof r.data.shop === 'object') return { ok: true, owner: true, shop: r.data.shop, live: true };
      if (shouldFallback(r) || r.ok) { var lr = localOwnerClaim(code); lr.notDeployedFallback = true; return lr; }
      return r;
    });
  }
  function ownerMe() {
    if (!isLive()) return Promise.resolve(localOwnerMe());
    return httpJson('GET', WORKER_ROOT + '/owner/me').then(function (r) {
      if (r.ok && r.data && typeof r.data.owner === 'boolean' && Array.isArray(r.data.shops)) {
        var shops = r.data.shops;
        return { ok: true, owner: !!r.data.owner && shops.length > 0, shops: shops.map(function (x) { return pubShop(x); }), live: true };
      }
      if (shouldFallback(r) || r.ok) { var lr = localOwnerMe(); lr.notDeployedFallback = true; return lr; }
      return r;
    });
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
        '.v381Sheet{width:100%;max-width:460px;max-height:90dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:12px 14px calc(18px + env(safe-area-inset-bottom,0px));box-sizing:border-box}' +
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
        '.v381Chk{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:800;margin:4px 0 8px;cursor:pointer}' +
        '.v381Chk input{width:18px;height:18px;accent-color:#F59E0B}' +
        '.v381BtnPri{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:46px;border-radius:14px;border:1.5px solid #b45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;margin:4px 0 8px}' +
        '.v381BtnPri.sm{width:auto;min-height:38px;padding:0 14px;font-size:12.5px;margin:0}' +
        '.v381BtnSm{min-height:40px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v381BtnXs{min-height:32px;padding:0 9px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v381BtnAi{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:44px;margin-top:8px;border-radius:13px;border:1.5px solid #2563EB;background:#EFF6FF;color:#1D4ED8;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v381BtnAi{background:#1e3a8a;color:#dbeafe;border-color:#60a5fa}' +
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
        '.v381Empty{padding:16px 8px;text-align:center;font-size:12px;font-weight:800;color:#6B7280}' +
        '.v381MsgItem{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v381MsgTop,.v381BkTop{display:flex;align-items:center;gap:8px}.v381MsgTop span,.v381BkTop span{margin-left:auto;font-size:11px;font-weight:900;color:#B45309}' +
        '.v381MsgTxt{font-size:12.5px;font-weight:700;line-height:1.4;white-space:pre-wrap;word-break:break-word}' +
        '.v381MsgMeta{font-size:10.5px;font-weight:800;color:#6B7280}' +
        '.v381MsgItem .v381BtnSm{align-self:flex-end}' +
        /* 오너 */
        '.v381ShopCard{border:1.5px solid rgba(128,128,128,.28);border-radius:14px;padding:10px 11px;display:flex;flex-direction:column;gap:5px}' +
        '.v381ShopCard.on{border-color:#F59E0B;background:rgba(255,212,59,.08)}' +
        '.v381ShopTop{display:flex;align-items:center;gap:6px}.v381ShopTop b{flex:1;min-width:0;font-size:14px;font-weight:900}' +
        '.v381Tier{padding:1px 7px;border-radius:999px;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;font-size:10px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] .v381Tier{background:#78350f;color:#fde68a}' +
        '.v381ShopCard small{font-size:11px;font-weight:800;color:#5B6472}' +
        'html[data-theme="dark"] .v381ShopCard small{color:#AAB3C2}' +
        '.v381ShopCard p{margin:0;font-size:12px;font-weight:700;line-height:1.4}' +
        '.v381Coupon p,.v381Coupon{font-size:11px;font-weight:900;color:#7C2D12;background:#FFEDD5;border-radius:9px;padding:4px 8px}' +
        'html[data-theme="dark"] .v381Coupon{background:#431407;color:#fed7aa}' +
        '.v381CardLine{font-size:11px;font-weight:800;color:#1D4ED8}' +
        'html[data-theme="dark"] .v381CardLine{color:#93c5fd}' +
        '.v381OwnerCard{border:1.5px solid #F59E0B;border-radius:14px;padding:10px 11px;margin-bottom:8px;display:flex;flex-direction:column;gap:4px}' +
        '.v381Tabs{display:flex;gap:6px;margin:8px 0}' +
        '.v381Tab{flex:1 1 0;min-height:38px;border-radius:11px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v381Tab.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v381Tab.on{background:#4a3506;color:#fde68a}' +
        '.v381SlotRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;border:1.5px solid rgba(128,128,128,.25);border-radius:12px;padding:7px 8px;margin:6px 0}' +
        '.v381SlotRow input[type="time"]{width:96px;min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;padding:0 6px}' +
        '.v381SlotRow input[type="number"]{width:52px;min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;text-align:center}' +
        '.v381SlotRow label{font-size:11.5px;font-weight:800;display:flex;align-items:center;gap:4px}' +
        '.v381SlotRes{font-size:10.5px;font-weight:900;color:#B45309;margin-left:auto}' +
        '.v381SlotRow .v381BtnXs{margin-left:4px}' +
        '.v381Repeat{margin-top:10px;border-top:1px dashed rgba(128,128,128,.35);padding-top:9px;display:flex;flex-direction:column;gap:6px}' +
        '.v381Repeat b{font-size:12.5px}' +
        '.v381Wds{display:flex;gap:4px;flex-wrap:wrap}' +
        '.v381WdL{display:inline-flex;align-items:center;gap:3px;font-size:11.5px;font-weight:800;border:1.5px solid rgba(128,128,128,.3);border-radius:9px;padding:3px 6px;cursor:pointer}' +
        '.v381WdL input{width:15px;height:15px;accent-color:#F59E0B;margin:0}' +
        '.v381OwnerBk{border:1.5px solid rgba(128,128,128,.28);border-radius:13px;padding:9px 10px;display:flex;flex-direction:column;gap:4px}' +
        '.v381Status{padding:1px 7px;border-radius:999px;font-size:10px;font-weight:900;background:#E5E7EB;color:#374151}' +
        '.v381Status.st-requested{background:#FEF3C7;color:#92400E}.v381Status.st-approved{background:#DCFCE7;color:#166534}' +
        '.v381Status.st-counter_proposed{background:#DBEAFE;color:#1E40AF}.v381Status.st-rejected,.v381Status.st-cancelled{background:#FEE2E2;color:#991B1B}' +
        '.v381Status.st-completed{background:#E5E7EB;color:#4B5563}' +
        '.v381BkActs{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}' +
        '.v381BkActs .v381BtnSm{min-height:34px;padding:0 9px;font-size:11.5px}' +
        '.v381BkActs .appr{border-color:#16A34A;color:#166534;background:#F0FDF4}' +
        '.v381BkActs .rej{border-color:#DC2626;color:#991B1B}' +
        '.v381CounterBox{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}' +
        '.v381CounterBox input{min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:800;padding:0 7px}' +
        '.v381CounterBox input[type="text"]{flex:1 1 100%}' +
        '.v381BkNote{font-size:11.5px;font-weight:700;color:#4B5563;line-height:1.4}' +
        'html[data-theme="dark"] .v381BkNote{color:#BAC2CF}' +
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
        '.v381Days{display:flex;gap:5px;overflow-x:auto;padding:2px 0}' +
        '.v381DayBtn{flex:0 0 auto;min-width:58px;min-height:50px;border-radius:12px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer}' +
        '.v381DayBtn small{font-size:10px;font-weight:800;color:#6B7280}' +
        '.v381DayBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v381DayBtn.on{background:#4a3506;color:#fde68a}' +
        '.v381Slots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}' +
        '.v381SlotBtn{min-height:46px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;cursor:pointer}' +
        '.v381SlotBtn small{font-size:10px;font-weight:800;color:#5B6472}' +
        '.v381SlotBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        '.v381SlotBtn[disabled]{opacity:.4}' +
        'html[data-theme="dark"] .v381SlotBtn.on{background:#4a3506;color:#fde68a}' +
        '.v381PartyRow{display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:900}' +
        '.v381PartyRow button{width:34px;height:34px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer}' +
        '.v381Acts{display:flex;gap:6px;margin-top:2px}' +
        '.v381AutoBox{border:1.5px dashed rgba(128,128,128,.35);border-radius:14px;padding:9px 10px;display:flex;flex-direction:column;gap:6px}' +
        '.v381AutoBox b{font-size:12.5px}.v381AutoBox small{font-size:11px;font-weight:700;color:#5B6472}' +
        '.v381AutoBox input[type="time"]{width:100%;min-height:38px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800;padding:0 7px}' +
        '.v381Acts2{display:flex;gap:6px;flex-wrap:wrap}.v381Acts2 .v381BtnSm{flex:1 1 0}' +
        '.v381SecTtl{display:flex;align-items:baseline;gap:8px;font-size:12.5px}.v381SecTtl span{font-size:11px;font-weight:700;color:#5B6472}' +
        '.v381RowBtns{display:flex;gap:6px;flex-wrap:wrap;margin-top:3px}' +
        '.v381RowBtns .v381BtnSm{min-height:32px;font-size:11.5px}' +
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
        '#ch3App .ch3-tabAuto .ch3-tabprem{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  오버레이 공통
   * ------------------------------------------------------------------ */
  function overlay(id, inner) {
    var o = el(id);
    if (!o) {
      o = document.createElement('div'); o.id = id; o.className = 'v381Overlay';
      o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true');
      (document.body || document.documentElement).appendChild(o);
      o.addEventListener('click', function (ev) { try { if (ev && ev.target === o) closeOverlay(id); } catch (e0) { } }, false);
    }
    o.innerHTML = '<div class="v381Sheet" data-v381-stop="1">' + inner + '</div>';
    o.hidden = false;
    return o;
  }
  function closeOverlay(id) { var o = el(id); if (o) o.hidden = true; }
  function headHtml(title, closeAct) {
    return '<div class="v381Head"><b>' + esc(title) + '</b><button type="button" class="v381X" data-v381-act="' + closeAct + '" aria-label="닫기">✕</button></div>';
  }

  /* ------------------------------------------------------------------ *
   *  ① 예약 메시지 모달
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
    if (r.error === 'self_message') return '나에게는 예약 메시지를 걸 수 없어요';
    if (r.error === 'too_many_scheduled') return '예약 메시지는 최대 20개까지 걸 수 있어요';
    if (r.error === 'rate_limited') return '잠시 후 다시 시도해 주세요';
    if (r.error === 'bad_fields') {
      if (r.detail === 'too_soon') return '지금부터 1분 뒤 이후로 정해 주세요';
      if (r.detail === 'too_far') return '30일 안의 날짜만 예약할 수 있어요';
      return '날짜·시간·문구를 다시 확인해 주세요';
    }
    if (r.status === 401) return '로그인이 필요해요';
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
    createScheduleMsg({ targetUid: M.uid, targetName: M.name, roomId: M.roomId || '', text: text, sendAt: sendAt, autoTranslate: auto }).then(function (r) {
      M.pending = false;
      if (r && r.ok) {
        M.note = (r.local || r.notDeployedFallback) ? ('예약 메시지를 이 기기에 임시 저장했어요 · ' + fmtSendAt(sendAt)) : ('예약 메시지를 걸었어요 · ' + fmtSendAt(sendAt));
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
   *  ② 오너 모드
   * ------------------------------------------------------------------ */
  var O = {
    step: 'pin', tab: 'schedule', shop: null, date: todayStr(), days: [], slots: [], weekdays: [], until: '',
    bookings: [], counterId: '', err: '', note: '', noteKind: '', localSim: false, busy: false
  };
  function ownerSetNote(msg, kind) { O.note = msg || ''; O.noteKind = kind || 'ok'; var n = el('v381OwnerNote'); if (n) { n.className = 'v381Note' + (O.noteKind === 'err' ? ' err' : ''); n.textContent = O.note; n.hidden = !O.note; } }
  function openOwner() {
    O.step = 'pin'; O.err = ''; O.note = ''; O.tab = 'schedule'; O.counterId = ''; O.localSim = !isLive();
    if (isLive()) {
      overlay('v381OwnerModal', headHtml('오너 모드', 'closeOwner') + '<div class="v381Empty">불러오는 중…</div>');
      ownerMe().then(function (r) {
        if (r && r.ok && r.owner && r.shops && r.shops.length) { O.shop = r.shops[0]; startOwnerHome(); }
        else { if (r && r.notDeployedFallback) O.localSim = true; renderOwnerPin(); }
      }, function () { renderOwnerPin(); });
    } else {
      var me = localOwnerMe();
      if (me.owner && me.shops.length) { O.shop = me.shops[0]; startOwnerHome(); }
      else renderOwnerPin();
    }
  }
  function renderOwnerPin() {
    var h = headHtml('오너 모드', 'closeOwner')
      + '<p class="v381Sub">사장님에게 받은 1회성 6자리 PIN을 입력해 주세요 · 서버에서 한 번만 쓸 수 있어요</p>'
      + '<label class="v381Fld"><span>6자리 PIN</span><input id="v381OwnerPin" type="text" inputmode="numeric" maxlength="6" pattern="[0-9]*" autocomplete="one-time-code" placeholder="••••••"></label>'
      + '<div class="v381Err" id="v381OwnerErr" role="alert">' + esc(O.err || '') + '</div>'
      + '<button type="button" class="v381BtnPri" id="v381OwnerPinGo" data-v381-act="ownerPinGo">오너 모드 시작</button>';
    if (!isLive() || O.localSim) {
      h += '<div class="v381AutoBox"><b>로컬 시뮬레이터 모드</b><small>워커가 배포되기 전에는 이 기기에서만 오너 모드를 연습할 수 있어요 · 서버 PIN 대신 테스트 PIN을 발급해요</small>'
        + '<button type="button" class="v381BtnSm" id="v381OwnerPinIssue" data-v381-act="ownerPinIssue">테스트 PIN 발급</button>'
        + '<div class="v381CardLine" id="v381OwnerPinHint"></div></div>';
    }
    overlay('v381OwnerModal', h);
  }
  function ownerIssuePinClick() {
    var r = ownerLocalIssuePin('shp_bkk_001');
    O.localSim = true;
    var hint = el('v381OwnerPinHint'); if (hint) hint.textContent = '테스트 PIN: ' + r.code + ' (30분 안 1회)';
    return r;
  }
  function ownerPinGoClick() {
    var inp = el('v381OwnerPin'); var code = inp ? String(inp.value || '').trim() : '';
    var er = el('v381OwnerErr');
    if (!/^\d{6}$/.test(code)) { if (er) er.textContent = '6자리 PIN을 입력해 주세요'; return; }
    if (O.busy) return; O.busy = true;
    var btn = el('v381OwnerPinGo'); if (btn) btn.disabled = true;
    ownerClaim(code).then(function (r) {
      O.busy = false; if (btn) btn.disabled = false;
      if (r && r.ok) {
        O.shop = r.shop || pubShop(shopById('shp_bkk_001'));
        if (r.notDeployedFallback) toast('워커 배포 전이라 이 기기의 로컬 오너 모드로 열었어요');
        startOwnerHome();
      } else {
        var m = '오너 모드로 전환하지 못했어요';
        if (r && r.error === 'pin_invalid') m = 'PIN이 올바르지 않거나 만료됐어요';
        else if (r && r.error === 'rate_limited') m = '시도가 너무 많아요. 10분 뒤 다시 시도해 주세요';
        else if (r && r.error === 'conflict') m = '이미 다른 계정에 연결된 업체예요';
        else if (r && r.error === 'bad_fields') m = '6자리 PIN을 입력해 주세요';
        if (er) er.textContent = m;
      }
    }, function () { O.busy = false; if (btn) btn.disabled = false; if (er) er.textContent = '오너 모드로 전환하지 못했어요'; });
  }
  function startOwnerHome() {
    O.step = 'home'; O.tab = 'schedule'; O.date = todayStr(); O.days = []; O.slots = []; O.bookings = []; O.counterId = ''; O.err = ''; O.note = ''; O.noteKind = 'ok'; O.weekdays = []; O.until = addDaysStr(todayStr(), 7);
    if (!O.shop) O.shop = pubShop(shopById('shp_bkk_001'));
    renderOwnerHome();
    loadOwnerSchedule();
    loadOwnerBookings();
  }
  function loadOwnerSchedule() {
    if (!O.shop) return;
    getSchedule(O.shop.shopId, O.date, addDaysStr(O.date, 6)).then(function (r) {
      if (r && r.ok) {
        O.days = r.days || [];
        var found = null;
        for (var i = 0; i < O.days.length; i++) if (O.days[i].date === O.date) found = O.days[i];
        if (!found && O.days.length) { O.date = O.days[0].date; found = O.days[0]; }
        O.slots = [];
        if (found && found.slots) for (var j = 0; j < found.slots.length; j++) { var s = found.slots[j]; O.slots.push({ time: s.time, capacity: s.capacity, reserved: s.reserved || 0, open: s.open !== false }); }
        if (O.step === 'home') renderOwnerHome();
      } else {
        O.err = '시간표를 불러오지 못했어요'; if (O.step === 'home') renderOwnerHome();
      }
    }, function () { O.err = '시간표를 불러오지 못했어요'; });
  }
  function loadOwnerBookings() {
    if (!O.shop) return;
    ownerBookings(O.shop.shopId, {}).then(function (r) {
      if (r && r.ok) O.bookings = r.items || [];
      else O.bookings = [];
      if (O.step === 'home') renderOwnerHome();
    }, function () { O.bookings = []; });
  }
  function ownerShopSun() {
    if (!O.shop) return 0;
    for (var i = 0; i < SEED_SHOPS.length; i++) if (SEED_SHOPS[i].shopId === O.shop.shopId) return 0;
    return 0;
  }
  function readOwnerSlots() {
    if (!el('v381OwnerModal') || O.step !== 'home' || O.tab !== 'schedule') return O.slots;
    var rows = qsa('.v381SlotRow', el('v381OwnerModal'));
    var out = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      var tEl = qs('.v381SlotTime', r), cEl = qs('.v381SlotCap', r), oEl = qs('.v381SlotOpen', r);
      out.push({ time: tEl ? String(tEl.value || '') : '', capacity: cEl ? Number(cEl.value || 0) : 0, reserved: Number(r.getAttribute('data-reserved')) || 0, open: oEl ? !!oEl.checked : true });
    }
    O.slots = out;
    return out;
  }
  function renderOwnerHome() {
    if (!O.shop) return;
    var sh = O.shop;
    var h = headHtml('오너 모드 · ' + sh.name, 'closeOwner');
    h += '<div class="v381OwnerCard"><div class="v381ShopTop"><b>' + esc(sh.name) + '</b><span class="v381Tier">' + esc(sh.tierLabel || (sh.tier === 'pilot_1y' ? '1호점 · 1년 무료' : (sh.tier === 'pilot_6m' ? '제휴 파일럿' : '일반 입점'))) + '</span></div>'
      + '<small>' + esc(CATLAB[sh.category] || sh.category) + ' · ' + esc(sh.city || '') + ' · 평점 ' + esc(String(sh.ratingAvg || '')) + ' (' + esc(String(sh.ratingCount || 0)) + ')</small>'
      + (sh.couponText ? '<div class="v381Coupon">프리미엄 회원 전용 할인권 · ' + esc(sh.couponText) + '</div>' : '')
      + '</div>';
    var bkN = 0; for (var i = 0; i < O.bookings.length; i++) if (O.bookings[i].status === 'requested') bkN++;
    h += '<div class="v381Tabs"><button type="button" class="v381Tab' + (O.tab === 'schedule' ? ' on' : '') + '" id="v381OwnerTabSchedule" data-v381-act="ownerTab" data-tab="schedule">시간표 편집</button>'
      + '<button type="button" class="v381Tab' + (O.tab === 'bookings' ? ' on' : '') + '" id="v381OwnerTabBookings" data-v381-act="ownerTab" data-tab="bookings">예약 요청 ' + O.bookings.length + (bkN ? ' · 새 ' + bkN : '') + '</button></div>';
    h += '<div class="v381Note' + (O.noteKind === 'err' ? ' err' : '') + '" id="v381OwnerNote"' + (O.note ? '' : ' hidden') + '>' + esc(O.note || '') + '</div>';
    if (O.tab === 'schedule') {
      h += '<label class="v381Fld"><span>날짜 (오늘부터 31일 안)</span><input type="date" id="v381OwnerDate" value="' + esc(O.date) + '" min="' + todayStr() + '" max="' + addDaysStr(todayStr(), 31) + '"></label>';
      h += '<div class="v381Days">';
      for (var d = 0; d < O.days.length; d++) {
        var dy = O.days[d]; var dt = parseYmd(dy.date); var opn = 0;
        for (var q = 0; q < dy.slots.length; q++) if (dy.slots[q].open !== false) opn++;
        h += '<button type="button" class="v381DayBtn' + (dy.date === O.date ? ' on' : '') + '" data-v381-act="ownerDay" data-day="' + esc(dy.date) + '">' + WD[dt.getDay()] + ' ' + dy.date.slice(5) + '<small>' + opn + '시간</small></button>';
      }
      h += '</div>';
      h += '<div class="v381SecTtl" style="margin-top:6px"><b>' + esc(O.date) + ' 빈 시간표</b><span>정원과 예약 받기 여부를 정해요</span></div>';
      h += '<div id="v381OwnerSlots">';
      if (!O.slots.length) h += '<div class="v381Empty">이 날은 아직 시간대가 없어요 — 시간대 추가를 눌러 주세요</div>';
      for (var s = 0; s < O.slots.length; s++) {
        var sl = O.slots[s];
        h += '<div class="v381SlotRow" data-idx="' + s + '" data-reserved="' + (sl.reserved || 0) + '">'
          + '<input type="time" class="v381SlotTime" value="' + esc(sl.time) + '" aria-label="시간">'
          + '<label>정원 <input type="number" class="v381SlotCap" min="1" max="20" value="' + esc(String(sl.capacity)) + '"></label>'
          + '<label><input type="checkbox" class="v381SlotOpen"' + (sl.open !== false ? ' checked' : '') + '> 예약 받기</label>'
          + '<span class="v381SlotRes">예약 ' + (sl.reserved || 0) + '석</span>'
          + '<button type="button" class="v381BtnXs" data-v381-act="ownerSlotDel" data-idx="' + s + '" aria-label="시간대 삭제">✕</button>'
          + '</div>';
      }
      h += '</div>';
      h += '<div class="v381Row2" style="margin-top:6px"><button type="button" class="v381BtnSm" id="v381OwnerAddSlot" data-v381-act="ownerSlotAdd">+ 시간대 추가</button>'
        + '<button type="button" class="v381BtnPri sm" id="v381OwnerSave" data-v381-act="ownerSave" style="width:100%">시간표 저장</button></div>';
      h += '<div class="v381Repeat"><b>요일 반복 복사</b><div class="v381Wds">';
      for (var w = 0; w < 7; w++) h += '<label class="v381WdL"><input type="checkbox" class="v381Wd" value="' + w + '"' + (O.weekdays.indexOf(w) >= 0 ? ' checked' : '') + '>' + WD[w] + '</label>';
      h += '</div><label class="v381Fld"><span>복사할 마지막 날짜</span><input type="date" id="v381OwnerUntil" value="' + esc(O.until) + '" min="' + esc(O.date) + '" max="' + addDaysStr(todayStr(), 90) + '"></label>'
        + '<button type="button" class="v381BtnSm" id="v381OwnerRepeatSave" data-v381-act="ownerRepeatSave">반복 복사해서 저장</button></div>';
    } else {
      h += '<div class="v381OwnerBks" id="v381OwnerBks">';
      if (!O.bookings.length) h += '<div class="v381Empty">들어온 예약 요청이 없어요</div>';
      for (var b = 0; b < O.bookings.length; b++) {
        var it = O.bookings[b];
        var uname = (it.user && it.user.nickname) || '손님';
        h += '<div class="v381OwnerBk" data-bk="' + esc(it.bookingId) + '">'
          + '<div class="v381BkTop"><b>' + esc(uname) + '</b><span class="v381Status st-' + esc(it.status) + '">' + esc(STATUS_LAB[it.status] || it.status) + '</span></div>'
          + '<div class="v381BkNote">' + esc(it.date) + ' ' + esc(it.time) + ' · ' + esc(String(it.partySize)) + '명 · ' + (it.mode === 'auto' ? '자동 예약 요청' : '직접 예약') + (it.couponApplied ? ' · 할인권' : '') + '</div>'
          + (it.note ? '<div class="v381BkNote">메모: ' + esc(it.note) + '</div>' : '')
          + (it.proposedDate ? '<div class="v381CardLine">제안한 시간: ' + esc(it.proposedDate) + ' ' + esc(it.proposedTime) + (it.proposedNote ? ' · ' + esc(it.proposedNote) : '') + '</div>' : '');
        h += '<div class="v381BkActs">';
        if (it.status === 'requested') {
          h += '<button type="button" class="v381BtnSm appr" data-v381-act="ownerBk" data-act2="approve" data-id="' + esc(it.bookingId) + '">승인</button>'
            + '<button type="button" class="v381BtnSm" data-v381-act="ownerBk" data-act2="counter" data-id="' + esc(it.bookingId) + '">다른 시간 제안</button>'
            + '<button type="button" class="v381BtnSm rej" data-v381-act="ownerBk" data-act2="reject" data-id="' + esc(it.bookingId) + '">거절</button>';
        } else if (it.status === 'approved') {
          h += '<button type="button" class="v381BtnSm appr" data-v381-act="ownerBk" data-act2="complete" data-id="' + esc(it.bookingId) + '">완료</button>'
            + '<button type="button" class="v381BtnSm rej" data-v381-act="ownerBk" data-act2="reject" data-id="' + esc(it.bookingId) + '">취소</button>';
        } else if (it.status === 'counter_proposed') {
          h += '<span class="v381BkNote">손님의 수락을 기다리는 중</span>';
        }
        h += '</div>';
        if (O.counterId === it.bookingId) {
          h += '<div class="v381CounterBox">'
            + '<input type="date" id="v381CounterDate" value="' + esc(it.proposedDate || it.date) + '">'
            + '<input type="time" id="v381CounterTime" value="' + esc(it.proposedTime || it.time) + '">'
            + '<input type="text" id="v381CounterMsg" maxlength="200" placeholder="예: 14시로 가능할까요?" value="' + esc(it.proposedNote || '') + '">'
            + '<button type="button" class="v381BtnSm appr" data-v381-act="ownerCounterGo" data-id="' + esc(it.bookingId) + '">제안 보내기</button>'
            + '<button type="button" class="v381BtnSm" data-v381-act="ownerCounterCancel">닫기</button></div>';
        }
        h += '</div>';
      }
      h += '</div>';
    }
    overlay('v381OwnerModal', h);
  }
  function nextFreeTime(slots) {
    var used = {}; for (var i = 0; i < slots.length; i++) used[slots[i].time] = 1;
    var m = 9 * 60;
    while (m <= 23 * 60 + 30) {
      var t = pad2(Math.floor(m / 60)) + ':' + pad2(m % 60);
      if (!used[t]) return t;
      m += 30;
    }
    return '';
  }
  function ownerTabClick(tab) {
    if (O.tab === 'schedule') readOwnerSlots();
    O.tab = tab === 'bookings' ? 'bookings' : 'schedule'; O.counterId = ''; O.note = ''; O.noteKind = 'ok';
    renderOwnerHome();
    if (O.tab === 'bookings') loadOwnerBookings();
  }
  function ownerDatePick(date) {
    if (!validDate(date)) return;
    readOwnerSlots();
    O.date = date; O.note = ''; O.noteKind = 'ok';
    loadOwnerSchedule();
  }
  function ownerAddSlot() {
    readOwnerSlots();
    if (O.slots.length >= 48) { ownerSetNote('하루에는 최대 48개 시간대까지 넣을 수 있어요', 'err'); return; }
    var t = nextFreeTime(O.slots);
    if (!t) { ownerSetNote('더 넣을 수 있는 시간대가 없어요', 'err'); return; }
    O.slots.push({ time: t, capacity: 2, reserved: 0, open: true });
    O.slots.sort(function (a, b) { return String(a.time).localeCompare(String(b.time)); });
    renderOwnerHome();
  }
  function ownerDelSlot(idx) {
    readOwnerSlots();
    if (idx < 0 || idx >= O.slots.length) return;
    if (O.slots[idx].reserved > 0) { ownerSetNote('예약이 잡힌 시간대는 뺄 수 없어요 — 예약 받기를 끄거나 정원을 늘려 주세요', 'err'); return; }
    O.slots.splice(idx, 1);
    renderOwnerHome();
  }
  function ownerSave(repeat) {
    readOwnerSlots();
    O.note = ''; O.noteKind = 'ok';
    var slots = [];
    var seen = {};
    for (var i = 0; i < O.slots.length; i++) {
      var s = O.slots[i];
      if (!validTime(s.time)) { ownerSetNote('시간은 HH:MM 형식으로 넣어 주세요', 'err'); return; }
      if (seen[s.time]) { ownerSetNote('같은 시간대를 두 번 넣을 수 없어요', 'err'); return; }
      seen[s.time] = 1;
      var cap = Number(s.capacity);
      if (!(cap >= 1 && cap <= 20) || Math.floor(cap) !== cap) { ownerSetNote('정원은 1~20 사이로 정해 주세요', 'err'); return; }
      if (cap < Number(s.reserved || 0)) { ownerSetNote('정원은 예약된 인원보다 적게 줄일 수 없어요', 'err'); return; }
      slots.push({ time: s.time, capacity: cap, open: s.open !== false });
    }
    if (!slots.length) { ownerSetNote('시간대를 하나 이상 넣어 주세요', 'err'); return; }
    var body = { dates: [{ date: O.date, slots: slots }] };
    if (repeat) {
      var wds = qsa('.v381Wd', el('v381OwnerModal')).filter(function (c) { return !!c.checked; }).map(function (c) { return Number(c.value); });
      var untilEl = el('v381OwnerUntil'); var until = untilEl ? String(untilEl.value || '') : '';
      if (!wds.length) { ownerSetNote('반복할 요일을 하나 이상 골라 주세요', 'err'); return; }
      if (!validDate(until) || until < O.date) { ownerSetNote('복사할 마지막 날짜를 확인해 주세요', 'err'); return; }
      O.weekdays = wds; O.until = until;
      body.repeat = { weekdays: wds, until: until };
    }
    if (O.busy) return; O.busy = true;
    putSchedule(O.shop.shopId, body).then(function (r) {
      O.busy = false;
      if (r && r.ok) {
        O.noteKind = 'ok'; O.note = '시간표를 저장했어요 · ' + (r.savedDays || 1) + '일'; toast(O.note);
        loadOwnerSchedule();
        if (O.step === 'home') renderOwnerHome();
        var n = el('v381OwnerNote'); if (n) { n.className = 'v381Note'; n.textContent = O.note; n.hidden = false; }
      } else {
        var m = '시간표를 저장하지 못했어요';
        if (r && r.error === 'conflict' && r.detail === 'slot_has_reservations') m = '예약이 잡힌 시간대는 뺄 수 없어요';
        else if (r && r.error === 'bad_fields') m = (r.detail === 'capacity') ? '정원은 예약된 인원보다 적게 줄일 수 없어요' : '시간표 값을 다시 확인해 주세요';
        else if (r && r.error === 'owner_required') m = '이 업체의 사장님 계정으로만 저장할 수 있어요';
        ownerSetNote(m, 'err');
      }
    }, function () { O.busy = false; ownerSetNote('시간표를 저장하지 못했어요', 'err'); });
  }
  function ownerBkAction(id, action) {
    if (!id) return;
    if (action === 'counter') { O.counterId = id; renderOwnerHome(); return; }
    var act = (action === 'reject' && isRejectCancel(id)) ? 'cancel' : action;
    bookingAction(id, act, {}).then(function (r) {
      if (r && r.ok) {
        var lab = action === 'approve' ? '예약을 승인했어요' : (action === 'reject' ? '예약을 거절했어요' : (action === 'complete' ? '방문 완료로 표시했어요' : '처리했어요'));
        O.noteKind = 'ok'; O.note = lab; toast(lab);
      } else {
        var m = '처리하지 못했어요';
        if (r && r.error === 'slot_full') m = '그 시간은 정원이 차서 승인할 수 없어요. 다른 시간을 제안해 주세요';
        else if (r && r.error === 'conflict') m = '이미 처리된 예약이에요';
        ownerSetNote(m, 'err');
      }
      loadOwnerBookings(); loadOwnerSchedule();
      if (O.step === 'home') renderOwnerHome();
    }, function () { ownerSetNote('처리하지 못했어요', 'err'); });
  }
  function isRejectCancel(id) {
    for (var i = 0; i < O.bookings.length; i++) if (O.bookings[i].bookingId === id) return O.bookings[i].status === 'approved';
    return false;
  }
  function ownerCounterGo(id) {
    var dEl = el('v381CounterDate'), tEl = el('v381CounterTime'), mEl = el('v381CounterMsg');
    var pd = dEl ? String(dEl.value || '') : '', pt = tEl ? String(tEl.value || '') : '', msg = mEl ? String(mEl.value || '') : '';
    if (!validDate(pd) || !validTime(pt)) { ownerSetNote('제안할 날짜와 시간을 골라 주세요', 'err'); return; }
    bookingAction(id, 'counter', { proposedDate: pd, proposedTime: pt, message: msg }).then(function (r) {
      if (r && r.ok) { O.counterId = ''; O.noteKind = 'ok'; O.note = '다른 시간을 제안했어요 · ' + pd + ' ' + pt; toast(O.note); }
      else {
        var m = '제안을 보내지 못했어요';
        if (r && r.error === 'bad_fields') m = '제안한 시간대가 마감이거나 없는 시간이에요';
        else if (r && r.error === 'conflict') m = '이미 처리된 예약이에요';
        ownerSetNote(m, 'err');
      }
      loadOwnerBookings();
      if (O.step === 'home') renderOwnerHome();
    }, function () { ownerSetNote('제안을 보내지 못했어요', 'err'); });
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
   *  ③ 예약 탭
   * ------------------------------------------------------------------ */
  var R = {
    view: 'shops', city: '', cat: 'all', shops: null, shopsLoading: false, shop: null, day: '', days: [], time: '',
    party: 2, from: '10:00', to: '17:00', note: '', mine: null, mineLoading: false, msg: '', msgKind: 'ok', err: '', busy: false
  };
  function bookActive() {
    var st = ch3State();
    return !!(st && st.open && st.view === 'tabs' && st.tab === 'autoreserve' && !st.sheet);
  }
  function ensureBookData() {
    if (R.shops === null && !R.shopsLoading) loadBookShops();
    if (R.mine === null && !R.mineLoading) loadBookMine();
  }
  function loadBookShops() {
    R.shopsLoading = true;
    shopsList({ city: R.city, category: R.cat }).then(function (r) {
      R.shopsLoading = false;
      R.shops = (r && r.ok && r.shops) ? r.shops : [];
      if (bookActive()) paintBookTab();
    }, function () { R.shopsLoading = false; R.shops = []; if (bookActive()) paintBookTab(); });
  }
  function loadBookMine() {
    R.mineLoading = true;
    mineBookings({}).then(function (r) {
      R.mineLoading = false; R.mine = (r && r.ok && r.items) ? r.items : [];
      if (bookActive()) paintBookTab();
    }, function () { R.mineLoading = false; R.mine = []; if (bookActive()) paintBookTab(); });
  }
  function paintBookTab() {
    try {
      var main = el('ch3Main'); if (!main) return false;
      var st = ch3State(); if (!st || !st.open || st.view !== 'tabs' || st.tab !== 'autoreserve' || st.sheet) return false;
      main.innerHTML = bookTabHtml();
      main.setAttribute('data-v381-book', '1');
      return true;
    } catch (e0) { return false; }
  }
  function bookTabHtml() {
    var mineN = 0; if (R.mine) for (var i = 0; i < R.mine.length; i++) if (['requested', 'counter_proposed', 'approved'].indexOf(R.mine[i].status) >= 0) mineN++;
    var h = '<div id="v381BookRoot" class="v381BookRoot">'
      + '<div class="v381BookHead"><div><b>예약</b><small>현지 업체의 빈 시간표를 보고 바로 예약해요</small></div>'
      + '<button type="button" class="v381BtnSm" id="v381BkMineBtn" data-v381-bk="mine">내 예약' + (mineN ? ' ' + mineN : '') + '</button></div>';
    if (R.msg) h += '<div class="v381Note' + (R.msgKind === 'err' ? ' err' : '') + '" id="v381BkMsg">' + esc(R.msg) + '</div>';
    if (R.err) h += '<div class="v381Note err" id="v381BkErr">' + esc(R.err) + '</div>';
    if (R.view === 'mine') h += mineHtml();
    else if (R.view === 'shop' && R.shop) h += shopDetailHtml();
    else h += shopsHtml();
    h += '</div>';
    return h;
  }
  function shopsHtml() {
    var h = '<div class="v381SearchRow"><input type="text" id="v381BkCity" class="v381Input" placeholder="도시 검색 (예: Bangkok, 파타야)" value="' + esc(R.city) + '"><button type="button" class="v381BtnSm" id="v381BkSearch" data-v381-bk="search">검색</button></div>';
    h += '<div class="v381Cats">';
    for (var c = 0; c < CATS.length; c++) h += '<button type="button" class="v381Cat' + (R.cat === CATS[c].k ? ' on' : '') + '" data-v381-bk="cat" data-cat="' + CATS[c].k + '">' + CATS[c].label + '</button>';
    h += '</div>';
    if (R.shops === null) h += '<div class="v381Empty">업체를 불러오는 중…</div>';
    else if (!R.shops.length) h += '<div class="v381Empty">찾는 도시·카테고리의 업체가 없어요</div>';
    else {
      h += '<div class="v381ShopList" id="v381BkShops">';
      for (var i = 0; i < R.shops.length; i++) {
        var s = R.shops[i];
        h += '<div class="v381ShopCard" data-shop="' + esc(s.shopId) + '">'
          + '<div class="v381ShopTop"><b>' + esc(s.name) + '</b>' + (isOfficial(s) ? '<span class="v381Tier">공식 제휴</span>' : '') + '</div>'
          + '<small>' + esc(CATLAB[s.category] || s.category) + ' · ' + esc(s.city || '') + ' · 평점 ' + esc(String(s.ratingAvg || '')) + ' (' + esc(String(s.ratingCount || 0)) + ')</small>'
          + (s.desc ? '<p>' + esc(s.desc) + '</p>' : '')
          + (s.couponText ? '<div class="v381Coupon">프리미엄 회원 전용 할인권 · ' + esc(s.couponText) + '</div>' : '')
          + '<button type="button" class="v381BtnPri sm" data-v381-bk="pickShop" data-shop="' + esc(s.shopId) + '">시간표 보기</button>'
          + '</div>';
      }
      h += '</div>';
    }
    return h;
  }
  function shopDetailHtml() {
    var s = R.shop;
    var h = '<div class="v381ShopDetail">'
      + '<button type="button" class="v381BtnXs" data-v381-bk="backShops">← 업체 목록</button>'
      + '<div class="v381ShopCard on" style="margin-top:6px"><div class="v381ShopTop"><b>' + esc(s.name) + '</b>' + (isOfficial(s) ? '<span class="v381Tier">공식 제휴</span>' : '') + '</div>'
      + '<small>' + esc(CATLAB[s.category] || s.category) + ' · ' + esc(s.city || '') + ' · 평점 ' + esc(String(s.ratingAvg || '')) + ' (' + esc(String(s.ratingCount || 0)) + ')</small>'
      + (s.couponText ? '<div class="v381Coupon">프리미엄 회원 전용 할인권 · ' + esc(s.couponText) + '</div>' : '')
      + '<div class="v381CardLine">디지털 명함 연동됨 · ' + esc(s.name) + '</div></div>';
    h += '<div class="v381SecTtl" style="margin-top:8px"><b>날짜와 시간</b><span>사장님이 직접 관리하는 실시간 시간표</span></div>';
    if (!R.days.length) h += '<div class="v381Empty">시간표를 불러오는 중…</div>';
    else {
      h += '<div class="v381Days" id="v381BkDays">';
      for (var i = 0; i < R.days.length; i++) {
        var dy = R.days[i]; var dt = parseYmd(dy.date); var opn = 0;
        for (var q = 0; q < dy.slots.length; q++) if (dy.slots[q].open !== false) opn++;
        h += '<button type="button" class="v381DayBtn' + (dy.date === R.day ? ' on' : '') + '" data-v381-bk="day" data-day="' + esc(dy.date) + '">' + WD[dt.getDay()] + ' ' + dy.date.slice(5) + '<small>' + (opn ? opn + '시간' : '없음') + '</small></button>';
      }
      h += '</div>';
      var dayObj = null; for (var d = 0; d < R.days.length; d++) if (R.days[d].date === R.day) dayObj = R.days[d];
      var slots = (dayObj && dayObj.slots) ? dayObj.slots : [];
      h += '<div class="v381Slots" id="v381BkSlots">';
      if (!slots.length) h += '<div class="v381Empty" style="grid-column:1/-1">이 날은 예약 가능한 시간이 없어요</div>';
      for (var j = 0; j < slots.length; j++) {
        var sl = slots[j];
        var can = sl.open !== false && (Number(sl.remaining) || 0) >= R.party;
        h += '<button type="button" class="v381SlotBtn' + (R.time === sl.time ? ' on' : '') + '" data-v381-bk="slot" data-time="' + esc(sl.time) + '"' + (can ? '' : ' disabled') + '>' + esc(sl.time) + '<small>' + (sl.open === false ? '마감' : ((Number(sl.remaining) || 0) <= 0 ? '만석' : '잔여 ' + sl.remaining)) + '</small></button>';
      }
      h += '</div>';
    }
    h += '<div class="v381PartyRow"><span>인원</span><button type="button" data-v381-bk="partyMinus" aria-label="인원 줄이기">-</button><b id="v381BkParty">' + R.party + '명</b><button type="button" data-v381-bk="partyPlus" aria-label="인원 늘리기">+</button></div>';
    h += '<label class="v381Fld"><span>요청 메모 (선택)</span><input type="text" id="v381BkNote" maxlength="200" value="' + esc(R.note) + '" placeholder="예: 아이 동반"></label>';
    h += '<button type="button" class="v381BtnPri" id="v381BkReserveSlot" data-v381-bk="reserveSlot">이 시간으로 예약</button>';
    h += '<div class="v381AutoBox"><b>자동 예약</b><small>고른 시간대 안에서 빈 슬롯을 찾아 요청해요</small>'
      + '<div class="v381Row2"><label class="v381Fld"><span>시작</span><input type="time" id="v381BkFrom" value="' + esc(R.from) + '"></label>'
      + '<label class="v381Fld"><span>종료</span><input type="time" id="v381BkTo" value="' + esc(R.to) + '"></label></div>'
      + '<button type="button" class="v381BtnSm" id="v381BkReserveAuto" data-v381-bk="reserveAuto">자동 예약</button>'
      + '<button type="button" class="v381BtnAi" id="v381AiPremiumBtn" data-v381-bk="aiAuto">AI 자동 예약 <span class="v381PremBadge">프리미엄</span></button></div>';
    h += '<div class="v381Acts2"><button type="button" class="v381BtnSm" id="v381BkOpenCard" data-v381-bk="openCard">1:1 번역 채팅</button>'
      + '<button type="button" class="v381BtnSm" data-v381-bk="mine">내 예약 보기</button></div>';
    return h;
  }
  function mineHtml() {
    var h = '<div class="v381MineHead" style="display:flex;align-items:center;gap:8px"><button type="button" class="v381BtnXs" data-v381-bk="backShops">← 업체 목록</button><b style="font-size:14px">내 예약</b></div>';
    if (R.mine === null) return h + '<div class="v381Empty">예약을 불러오는 중…</div>';
    if (!R.mine.length) return h + '<div class="v381Empty">아직 예약이 없어요</div>';
    h += '<div class="v381MineList" id="v381BkMineList">';
    for (var i = 0; i < R.mine.length; i++) {
      var b = R.mine[i];
      var st = b.status;
      h += '<div class="v381MineItem" data-bk="' + esc(b.bookingId) + '">'
        + '<div class="v381BkTop"><b>' + esc(b.shopName || '') + '</b><span class="v381Status st-' + esc(st) + '">' + esc(STATUS_LAB[st] || st) + '</span></div>'
        + '<div class="v381BkNote">' + esc(b.date) + ' ' + esc(b.time) + ' · ' + esc(String(b.partySize)) + '명 · ' + (b.mode === 'auto' ? '자동 예약' : '직접 예약') + '</div>'
        + (b.proposedDate ? '<div class="v381CardLine">다른 시간 제안: ' + esc(b.proposedDate) + ' ' + esc(b.proposedTime) + (b.proposedNote ? ' · ' + esc(b.proposedNote) : '') + '</div>' : '')
        + (b.note ? '<div class="v381BkNote">메모: ' + esc(b.note) + '</div>' : '');
      h += '<div class="v381RowBtns">';
      if (st === 'counter_proposed') h += '<button type="button" class="v381BtnSm appr" data-v381-bk="acceptCounter" data-bk="' + esc(b.bookingId) + '">제안 수락</button>';
      if (['requested', 'counter_proposed', 'approved'].indexOf(st) >= 0) h += '<button type="button" class="v381BtnSm rej" data-v381-bk="cancelBooking" data-bk="' + esc(b.bookingId) + '">예약 취소</button>';
      h += '</div></div>';
    }
    h += '</div>';
    return h;
  }
  function syncBookInputs() {
    var c = el('v381BkCity'); if (c) R.city = String(c.value || '');
    var n = el('v381BkNote'); if (n) R.note = String(n.value || '');
    var f = el('v381BkFrom'); if (f && validTime(f.value)) R.from = String(f.value);
    var t = el('v381BkTo'); if (t && validTime(t.value)) R.to = String(t.value);
  }
  function pickShop(shopId) {
    var s = null;
    if (R.shops) for (var i = 0; i < R.shops.length; i++) if (R.shops[i].shopId === shopId) s = R.shops[i];
    if (!s) s = pubShop(shopById(shopId));
    if (!s) return;
    R.shop = s; R.view = 'shop'; R.time = ''; R.msg = ''; R.msgKind = 'ok'; R.err = ''; R.note = ''; R.party = 2; R.day = todayStr(); R.days = [];
    paintBookTab();
    getSchedule(s.shopId, todayStr(), addDaysStr(todayStr(), 6)).then(function (r) {
      if (r && r.ok) {
        R.days = r.days || [];
        var best = '';
        for (var d = 0; d < R.days.length; d++) {
          var ds = R.days[d];
          for (var j = 0; j < ds.slots.length; j++) { var sl = ds.slots[j]; if (sl.open !== false && (Number(sl.remaining) || 0) >= R.party) { best = ds.date; break; } }
          if (best) break;
        }
        R.day = best || (R.days[0] ? R.days[0].date : todayStr());
      } else { R.err = '시간표를 불러오지 못했어요'; }
      if (bookActive()) paintBookTab();
    }, function () { R.err = '시간표를 불러오지 못했어요'; if (bookActive()) paintBookTab(); });
  }
  function bookErrText(r) {
    if (!r) return '예약 요청을 보내지 못했어요';
    if (r.error === 'slot_full') return '그 시간은 정원이 찼어요. 다른 시간을 골라 주세요.';
    if (r.error === 'slot_closed') return '마감된 시간이에요. 다른 시간을 골라 주세요.';
    if (r.error === 'no_slot_available') return '그 시간대에 빈 슬롯이 없어요. 다른 시간대를 골라 주세요.';
    if (r.error === 'conflict' && r.detail === 'duplicate_request') return '이미 같은 시간에 신청한 예약이 있어요.';
    if (r.error === 'shop_unavailable') return '지금은 예약을 받지 않는 업체예요.';
    if (r.error === 'rate_limited') return '예약 요청이 많아요. 잠시 후 다시 시도해 주세요.';
    if (r.error === 'not_found') return '업체를 찾을 수 없어요.';
    return '예약 요청을 보내지 못했어요.';
  }
  function doBookCreate(mode) {
    if (!R.shop || R.busy) return;
    syncBookInputs();
    var payload = { shopId: R.shop.shopId, date: R.day, partySize: R.party, mode: mode, note: R.note, couponApplied: !!(isPremium() && R.shop.couponText) };
    if (mode === 'auto') { payload.timeFrom = R.from; payload.timeTo = R.to; payload.mode = 'auto'; }
    else { if (!R.time) { R.msg = ''; R.msgKind = 'err'; R.err = '시간을 먼저 선택해 주세요'; paintBookTab(); return; } payload.time = R.time; payload.mode = 'slot'; }
    R.busy = true; R.err = '';
    createBooking(payload).then(function (r) {
      R.busy = false;
      if (r && r.ok && r.booking) {
        var b = r.booking;
        R.msg = '예약 요청을 보냈어요 · ' + (b.date || R.day) + ' ' + (b.time || '') + ' · 승인을 기다려요'; R.msgKind = 'ok'; R.err = ''; R.time = '';
        toast('예약 요청을 보냈어요 · ' + (b.date || '') + ' ' + (b.time || ''));
        loadBookMine();
      } else { R.msg = ''; R.msgKind = 'err'; R.err = bookErrText(r); }
      if (bookActive()) paintBookTab();
    }, function () { R.busy = false; R.msg = ''; R.msgKind = 'err'; R.err = '예약 요청을 보내지 못했어요'; if (bookActive()) paintBookTab(); });
  }
  function openPremiumPop() {
    overlay('v381PremiumPop',
      '<div class="v381Head"><b>AI 자동 예약 (프리미엄)</b><button type="button" class="v381X" data-v381-act="closePremiumPop" aria-label="닫기">✕</button></div>'
      + '<p class="v381Sub">AI 자동 예약은 프리미엄 회원 전용 기능이에요. 원하는 날짜와 시간대만 고르면 AI가 빈 시간을 찾아 예약 요청까지 도와드려요.</p>'
      + '<p class="v381Sub">지금은 <b>자동 예약</b> 버튼으로 빈 시간을 먼저 잡아 볼 수 있어요.</p>'
      + '<button type="button" class="v381BtnPri" data-v381-act="closePremiumPop">확인</button>');
  }
  function openCardPop(shop) {
    if (!shop) return;
    var h = '<div class="v381Head"><b>디지털 명함 · ' + esc(shop.name) + '</b><button type="button" class="v381X" data-v381-act="closeCardPop" aria-label="닫기">✕</button></div>'
      + '<div class="v381OwnerCard"><div class="v381ShopTop"><b>' + esc(shop.name) + '</b>' + (isOfficial(shop) ? '<span class="v381Tier">공식 제휴</span>' : '') + '</div>'
      + '<small>' + esc(CATLAB[shop.category] || shop.category) + ' · ' + esc(shop.city || '') + '</small>'
      + (shop.desc ? '<p style="margin:0;font-size:12px;font-weight:700">' + esc(shop.desc) + '</p>' : '')
      + (shop.couponText ? '<div class="v381Coupon">프리미엄 회원 전용 할인권 · ' + esc(shop.couponText) + '</div>' : '')
      + '<div class="v381CardLine">외부 연락처 대신 이 디지털 명함으로 1:1 번역 채팅을 해요</div></div>'
      + '<button type="button" class="v381BtnPri" id="v381CardChatGo" data-v381-act="cardChatGo" data-shop="' + esc(shop.shopId) + '">1:1 번역 채팅 열기</button>'
      + '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closeCardPop">닫기</button>';
    overlay('v381CardPop', h);
  }
  function cardChatGo(shopId) {
    closeOverlay('v381CardPop');
    var shop = null;
    if (R.shop && R.shop.shopId === shopId) shop = R.shop; else shop = shopById(shopId);
    var uid = shop && shop.ownerUid ? String(shop.ownerUid) : '';
    var m = ch3M();
    if (uid && m && typeof m.openDmWith === 'function') {
      try { m.openDmWith(uid); toast('업체 디지털 명함으로 1:1 번역 채팅을 열어요'); return; } catch (e0) { }
    }
    toast('이 업체는 아직 1:1 번역 채팅이 열려 있지 않아요 · 디지털 명함으로 연락해 주세요');
  }
  function cancelBookingClick(id) {
    bookingAction(id, 'cancel', {}).then(function (r) {
      if (r && r.ok) { R.msg = '예약을 취소했어요'; R.msgKind = 'ok'; R.err = ''; toast(R.msg); }
      else { R.msg = ''; R.msgKind = 'err'; R.err = '예약을 취소하지 못했어요'; }
      loadBookMine();
      if (bookActive()) paintBookTab();
    }, function () { R.msgKind = 'err'; R.msg = ''; R.err = '예약을 취소하지 못했어요'; if (bookActive()) paintBookTab(); });
  }
  function acceptCounterClick(id) {
    bookingAction(id, 'approve', {}).then(function (r) {
      if (r && r.ok) { R.msg = '제안한 시간으로 예약을 확정했어요'; R.msgKind = 'ok'; R.err = ''; toast(R.msg); }
      else {
        R.msg = ''; R.msgKind = 'err';
        R.err = (r && r.error === 'slot_full') ? '제안한 시간이 마감됐어요. 업체에 다시 문의해 주세요.' : '예약을 확정하지 못했어요';
      }
      loadBookMine();
      if (bookActive()) paintBookTab();
    }, function () { R.msgKind = 'err'; R.msg = ''; R.err = '예약을 확정하지 못했어요'; if (bookActive()) paintBookTab(); });
  }

  /* ------------------------------------------------------------------ *
   *  ④ 커뮤니티 업체 홍보 게시판
   * ------------------------------------------------------------------ */
  function localPromo() { var p = loadJson(LS.PROMO, null); if (!p || !Array.isArray(p.posts)) { ensureData(); p = loadJson(LS.PROMO, { posts: [] }); } return p; }
  var CONTACT_RES = [
    /(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)\d{3,4}[\s.-]\d{4}/,
    /\d{9,}/,
    /(https?:\/\/|www\.)/i,
    /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/,
    /(kakao|카카오|카톡|kk\s*:|line\s*id|라인\s*id|라인\s*[:@]|line\s*[:@]|whatsapp|왓츠앱|wechat|위챗|zalo|telegram|텔레그램|오픈채팅|오픈톡|t\.me|wa\.me|lin\.ee|open\.kakao|pf\.kakao)/i,
    /@[A-Za-z0-9_.]{3,}/
  ];
  function hasContactInfo(text) {
    var s = String(text || '');
    if (!s) return false;
    for (var i = 0; i < CONTACT_RES.length; i++) { try { if (CONTACT_RES[i].test(s)) return true; } catch (e0) { } }
    return false;
  }
  function promoList() { return localPromo().posts.slice(); }
  function promoValidate(f, posts) {
    f = f || {};
    var name = String(f.shopName || '').trim().slice(0, 40);
    var body = String(f.body || '').trim().slice(0, 500);
    var city = String(f.city || '').trim().slice(0, 40);
    var cat = String(f.category || 'shop');
    var cardId = String(f.cardId || ''), cardName = String(f.cardName || '');
    if (!name) return { ok: false, field: 'shopName', error: '업체명을 입력해 주세요' };
    if (!body) return { ok: false, field: 'body', error: '홍보 내용을 입력해 주세요' };
    if (!cardId) return { ok: false, field: 'cardId', error: '디지털 명함을 연결해 주세요' };
    if (hasContactInfo(name) || hasContactInfo(body) || hasContactInfo(city)) return { ok: false, field: 'contact', error: CONTACT_MSG };
    posts = posts || promoList();
    var nlow = name.toLowerCase();
    for (var i = 0; i < posts.length; i++) {
      if (String(posts[i].shopName || '').trim().toLowerCase() === nlow) return { ok: false, field: 'shopName', error: '업체당 홍보 글은 1개만 올릴 수 있어요.' };
    }
    var blow = body.replace(/\s+/g, ' ').trim().toLowerCase();
    for (var j = 0; j < posts.length; j++) {
      if (String(posts[j].body || '').replace(/\s+/g, ' ').trim().toLowerCase() === blow) return { ok: false, field: 'body', error: '같은 글은 반복해서 올릴 수 없어요.' };
    }
    return { ok: true, post: { shopName: name, category: cat, city: city, body: body, cardId: cardId, cardName: cardName || name + ' 디지털 명함' } };
  }
  function promoAdd(f) {
    var p = localPromo();
    var v = promoValidate(f, p.posts);
    if (!v.ok) return v;
    var post = v.post;
    post.id = 'pr_' + hex(12); post.createdAt = nowMs(); post.mine = true; post.ratingAvg = null;
    p.posts.unshift(post);
    saveJson(LS.PROMO, p);
    return { ok: true, post: post };
  }
  function promoOfficialHtml() {
    var h = '<div class="v381PromoHead"><b>공식 제휴사</b><span>파일럿</span></div>'
      + '<p class="v381PromoPilot">1호점 1년 무료 · 2~5호점 6개월 무료 · 프리미엄 회원 전용 할인권이 붙어요</p>';
    for (var i = 0; i < SEED_SHOPS.length; i++) {
      var s = SEED_SHOPS[i]; if (!isOfficial(s)) continue;
      h += '<div class="v381PromoShop" data-shop="' + esc(s.shopId) + '">'
        + '<div class="v381ShopTop"><b>' + esc(s.name) + '</b><span class="v381Tier">' + esc(s.tierLabel) + '</span></div>'
        + '<small>' + esc(CATLAB[s.category] || s.category) + ' · ' + esc(s.city) + ' · 평점 ' + esc(String(s.ratingAvg)) + '</small>'
        + '<div class="v381Coupon">프리미엄 회원 전용 할인권 · ' + esc(s.couponText || '') + '</div>'
        + '<div class="v381CardLine">디지털 명함 연동됨 · ' + esc(s.name) + '</div></div>';
    }
    return h;
  }
  function promoListHtml() {
    var posts = promoList(); var h = '';
    if (!posts.length) return '<div class="v381Empty">아직 일반 업체 홍보글이 없어요</div>';
    for (var i = 0; i < posts.length; i++) {
      var p = posts[i];
      h += '<div class="v381PromoPost" data-id="' + esc(p.id) + '">'
        + '<div class="v381ShopTop"><b>' + esc(p.shopName) + '</b>' + (p.mine ? '<span class="v381Tier">내 글</span>' : '') + '</div>'
        + '<small style="font-size:11px;font-weight:800;color:#5B6472">' + esc(CATLAB[p.category] || p.category || '일반 업체') + (p.city ? ' · ' + esc(p.city) : '') + '</small>'
        + '<div class="v381PromoBody">' + esc(p.body) + '</div>'
        + '<div class="v381CardLine">디지털 명함 연동됨 · ' + esc(p.cardName || '') + '</div></div>';
    }
    return h;
  }
  function promoPanelHtml() {
    var n = promoList().length;
    return '<div class="v276ph"><button type="button" class="v381BackBtn" id="v381PromoBack" data-v381-act="promoBack">← 돌아가기</button><h4>업체 홍보 게시판</h4></div>'
      + '<p class="v276hint">제휴 업체와 일반 업체의 소식을 나눠요 · 연락은 앱 안 디지털 명함으로만 받아요</p>'
      + '<div id="v381PromoOfficial" class="v381PromoOfficial">' + promoOfficialHtml() + '</div>'
      + '<div class="v381PromoHead" style="margin-top:14px"><b>일반 업체 홍보</b><span id="v381PromoCount">' + n + '개</span></div>'
      + '<p class="v381PromoNote">업체당 글 1개 · 같은 글 반복 불가 · 외부 연락처(전화번호 · 카톡/라인 ID · 링크) 기재 금지</p>'
      + '<button type="button" class="v276btn" id="v381PromoWriteBtn" data-v381-act="promoWrite">업체 홍보 글쓰기</button>'
      + '<div id="v381PromoList" class="v381PromoList">' + promoListHtml() + '</div>'
      + '<div class="v381PromoInfo" id="v381PromoInfo"><b>일반 업체 입점 안내</b><ul>'
      + '<li>최초 등록 · 문자 인증과 개설비 $1 (결제·SMS 실연동은 2단계)</li>'
      + '<li>월간 평점 3.5 이하 게시 제한 · 4.5 이상 제휴 연장</li>'
      + '<li>추천인 10명 소개 시 혜택</li></ul></div>';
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
  function openPromo() {
    try { if (window.jb276 && typeof jb276.showPanel === 'function') jb276.showPanel('promo'); } catch (e0) { }
    var p = ensurePromoPanel();
    if (p) { p.innerHTML = promoPanelHtml(); p.hidden = false; }
  }
  function syncPromoPanel() {
    var p = el('v381PromoPanel'); if (!p) return;
    var panel = '';
    try { var st = window.jb276 && window.jb276.state; if (typeof st === 'function') st = st(); panel = st && st.panel ? String(st.panel) : ''; } catch (e0) { }
    if (panel === 'promo') { if (p.hidden) { p.innerHTML = promoPanelHtml(); p.hidden = false; } }
    else if (!p.hidden) p.hidden = true;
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
    if (!out.length) {
      var nm = '내 디지털 명함';
      try { var st = ch3State(); if (st && st.profile && st.profile.nickname) nm = st.profile.nickname; } catch (e1) { }
      try { if (window.jb373Card && typeof jb373Card.myCardData === 'function') { var d = jb373Card.myCardData(); if (d && d.name) nm = d.name; } } catch (e2) { }
      out.push({ id: 'card_me_default', name: nm + ' 디지털 명함' });
    }
    return out;
  }
  function openPromoForm() {
    var cards = myCardOptions();
    var opts = '<option value="">디지털 명함을 선택하세요</option>';
    for (var i = 0; i < cards.length; i++) opts += '<option value="' + esc(cards[i].id) + '" data-name="' + esc(cards[i].name) + '">' + esc(cards[i].name) + '</option>';
    overlay('v381PromoForm',
      '<div class="v381Head"><b>업체 홍보 글쓰기</b><button type="button" class="v381X" data-v381-act="closePromoForm" aria-label="닫기">✕</button></div>'
      + '<label class="v381Fld"><span>업체명</span><input type="text" id="v381PfName" maxlength="40" placeholder="예: 오션 스파"></label>'
      + '<div class="v381Row2"><label class="v381Fld"><span>카테고리</span><select id="v381PfCat"><option value="massage">마사지</option><option value="restaurant">레스토랑</option><option value="cafe">카페</option><option value="tour">투어</option><option value="beauty">뷰티</option><option value="shop">기타</option></select></label>'
      + '<label class="v381Fld"><span>도시</span><input type="text" id="v381PfCity" maxlength="40" placeholder="예: Pattaya"></label></div>'
      + '<label class="v381Fld"><span>디지털 명함 (필수)</span><select id="v381PfCard">' + opts + '</select></label>'
      + '<label class="v381Fld"><span>홍보 내용</span><textarea id="v381PfBody" maxlength="500" rows="4" placeholder="외부 연락처 없이 앱 안 디지털 명함으로 연락받도록 적어 주세요"></textarea></label>'
      + '<div class="v381Err" id="v381PfErr" role="alert"></div>'
      + '<button type="button" class="v381BtnPri" id="v381PfSubmit" data-v381-act="promoSubmit">등록</button>'
      + '<button type="button" class="v381BtnSm" style="width:100%" data-v381-act="closePromoForm">취소</button>');
  }
  function promoSubmitClick() {
    var nEl = el('v381PfName'), cEl = el('v381PfCat'), ciEl = el('v381PfCity'), bEl = el('v381PfBody'), cdEl = el('v381PfCard');
    var cardId = cdEl ? String(cdEl.value || '') : '';
    var cardName = '';
    try { var op = cdEl && cdEl.options && cdEl.selectedIndex >= 0 ? cdEl.options[cdEl.selectedIndex] : null; cardName = op ? String(op.getAttribute('data-name') || op.textContent || '') : ''; } catch (e0) { }
    var f = { shopName: nEl ? nEl.value : '', category: cEl ? cEl.value : 'shop', city: ciEl ? ciEl.value : '', body: bEl ? bEl.value : '', cardId: cardId, cardName: cardName };
    var r = promoAdd(f);
    var er = el('v381PfErr');
    if (!r.ok) { if (er) er.textContent = r.error; return; }
    closeOverlay('v381PromoForm');
    toast('업체 홍보 글을 올렸어요');
    var p = el('v381PromoPanel');
    if (p && !p.hidden) { p.innerHTML = promoPanelHtml(); p.hidden = false; }
  }

  /* ------------------------------------------------------------------ *
   *  예약 탭 라벨 · afterRender 훅
   * ------------------------------------------------------------------ */
  function addStrings() {
    try {
      var m = ch3M();
      if (m && typeof m.addStrings === 'function') {
        m.addStrings({ tabAutoReserve: { ko: '예약', en: 'Booking', ja: '予約', zh: '预约', th: 'จอง', vi: 'Đặt chỗ', es: 'Reservas' } });
      }
    } catch (e0) { }
  }
  function ensureTabLabel() {
    try {
      var lab = qs('#ch3Tabs5 .ch3-tabAuto .ch3-tablab'); if (lab && lab.textContent !== '예약') lab.textContent = '예약';
      var btn = qs('#ch3Tabs5 .ch3-tabAuto'); if (btn) { btn.setAttribute('aria-label', '예약'); }
      var cLab = el('v276LabAuto'); if (cLab && cLab.textContent !== '예약') cLab.textContent = '예약';
    } catch (e0) { }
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
        if (!el('v381BookRoot')) { ensureBookData(); paintBookTab(); }
      }
    } catch (e5) { }
    try { ensurePromoGrid(); syncPromoPanel(); } catch (e6) { }
  }

  /* ------------------------------------------------------------------ *
   *  이벤트 위임
   * ------------------------------------------------------------------ */
  function onDocClick(ev) {
    var tg = ev && ev.target; if (!tg || !tg.closest) return;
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
    if (act === 'ownerDay') { ownerDatePick(node.getAttribute('data-day')); return; }
    if (act === 'ownerSlotAdd') { ownerAddSlot(); return; }
    if (act === 'ownerSlotDel') { ownerDelSlot(Number(node.getAttribute('data-idx'))); return; }
    if (act === 'ownerSave') { ownerSave(false); return; }
    if (act === 'ownerRepeatSave') { ownerSave(true); return; }
    if (act === 'ownerBk') { ownerBkAction(node.getAttribute('data-id'), node.getAttribute('data-act2')); return; }
    if (act === 'ownerCounterGo') { ownerCounterGo(node.getAttribute('data-id')); return; }
    if (act === 'ownerCounterCancel') { O.counterId = ''; renderOwnerHome(); return; }
    if (act === 'closePremiumPop') { closeOverlay('v381PremiumPop'); return; }
    if (act === 'closeCardPop') { closeOverlay('v381CardPop'); return; }
    if (act === 'cardChatGo') { cardChatGo(node.getAttribute('data-shop')); return; }
    if (act === 'promoBack') { try { if (window.jb276 && jb276.panelBack) jb276.panelBack(); } catch (e7) { } syncPromoPanel(); return; }
    if (act === 'promoWrite') { openPromoWarn(); return; }
    if (act === 'closePromoWarn') { closeOverlay('v381PromoWarn'); return; }
    if (act === 'promoWarnAgree') { closeOverlay('v381PromoWarn'); openPromoForm(); return; }
    if (act === 'closePromoForm') { closeOverlay('v381PromoForm'); return; }
    if (act === 'promoSubmit') { promoSubmitClick(); return; }
  }
  function handleBookAct(act, node) {
    if (!bookActive() && act !== 'mine' && act !== 'backShops') { /* 예약 탭 밖 */ }
    if (act === 'search') { syncBookInputs(); R.shops = null; R.msg = ''; R.err = ''; paintBookTab(); loadBookShops(); return; }
    if (act === 'cat') { syncBookInputs(); R.cat = String(node.getAttribute('data-cat') || 'all'); R.shops = null; R.msg = ''; R.err = ''; paintBookTab(); loadBookShops(); return; }
    if (act === 'pickShop') { pickShop(String(node.getAttribute('data-shop') || '')); return; }
    if (act === 'backShops') { syncBookInputs(); R.view = 'shops'; R.msg = ''; R.err = ''; R.msgKind = 'ok'; paintBookTab(); return; }
    if (act === 'day') { syncBookInputs(); R.day = String(node.getAttribute('data-day') || R.day); R.time = ''; R.msg = ''; R.err = ''; paintBookTab(); return; }
    if (act === 'slot') { if (node.disabled) return; syncBookInputs(); R.time = String(node.getAttribute('data-time') || ''); R.msg = ''; R.err = ''; paintBookTab(); return; }
    if (act === 'partyMinus') { syncBookInputs(); R.party = Math.max(1, R.party - 1); R.time = ''; paintBookTab(); return; }
    if (act === 'partyPlus') { syncBookInputs(); R.party = Math.min(10, R.party + 1); R.time = ''; paintBookTab(); return; }
    if (act === 'reserveSlot') { doBookCreate('slot'); return; }
    if (act === 'reserveAuto') { doBookCreate('auto'); return; }
    if (act === 'aiAuto') {
      if (!isPremium()) { openPremiumPop(); return; }
      doBookCreate('auto'); return;
    }
    if (act === 'openCard') { openCardPop(R.shop); return; }
    if (act === 'mine') { syncBookInputs(); R.view = 'mine'; R.msg = ''; R.err = ''; R.msgKind = 'ok'; loadBookMine(); paintBookTab(); return; }
    if (act === 'cancelBooking') { cancelBookingClick(String(node.getAttribute('data-bk') || '')); return; }
    if (act === 'acceptCounter') { acceptCounterClick(String(node.getAttribute('data-bk') || '')); return; }
  }
  function onDocChange(ev) {
    try {
      var id = ev && ev.target && ev.target.id;
      if (id === 'v381OwnerDate') { ownerDatePick(String(ev.target.value || '')); return; }
      if (id === 'v381MsgDate' || id === 'v381MsgTime') { M.err = ''; showMsgNote(); }
    } catch (e0) { }
  }
  function onDocKey(ev) {
    try {
      if (ev && ev.key === 'Enter' && ev.target && ev.target.id === 'v381OwnerPin') { ev.preventDefault(); ownerPinGoClick(); }
    } catch (e0) { }
  }
  function onDocDown(ev) { rememberFriendTarget(ev); }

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
  }
  function init() {
    try { ensureData(); } catch (e0) { }
    try { injectCss(); } catch (e1) { }
    try { addStrings(); } catch (e2) { }
    try {
      document.addEventListener('click', onDocClick, false);
      document.addEventListener('change', onDocChange, true);
      document.addEventListener('keydown', onDocKey, true);
      document.addEventListener('mousedown', onDocDown, true);
      document.addEventListener('touchstart', onDocDown, true);
    } catch (e3) { }
    try { hookAfterRender(); } catch (e4) { }
    try { hookFriendMenu(); } catch (e5) { }
    try { ensurePromoGrid(); } catch (e6) { }
    try { setTimeout(function () { try { afterRender381(); } catch (e7) { } }, 300); } catch (e8) { }
    try { setTimeout(function () { try { afterRender381(); } catch (e9) { } }, 1200); } catch (e10) { }
    try { setInterval(tick, 600); } catch (e11) { }
  }

  /* ------------------------------------------------------------------ *
   *  내보내기
   * ------------------------------------------------------------------ */
  window.jb381 = {
    version: VERSION, WORKER_ROOT: WORKER_ROOT, CONTACT_MSG: CONTACT_MSG,
    SEED_SHOPS: SEED_SHOPS, LS: LS,
    api: {
      shopsList: shopsList, getSchedule: getSchedule, putSchedule: putSchedule,
      createBooking: createBooking, mineBookings: mineBookings, ownerBookings: ownerBookings, bookingAction: bookingAction,
      ownerClaim: ownerClaim, ownerMe: ownerMe,
      createScheduleMsg: createScheduleMsg, listScheduleMsgs: listScheduleMsgs, listRoomScheduleMsgs: listRoomScheduleMsgs, cancelScheduleMsg: cancelScheduleMsg,
      isLive: isLive, ch3Base: ch3Base
    },
    owner: {
      open: openOwner, issueLocalPin: ownerLocalIssuePin, claimLocal: localOwnerClaim, meLocal: localOwnerMe,
      state: function () { return O; }
    },
    msg: { open: openReserveMsg, state: function () { return M; } },
    book: { state: function () { return R; }, paint: paintBookTab, pickShop: pickShop, refresh: ensureBookData },
    promo: {
      open: openPromo, list: promoList, validate: promoValidate, add: promoAdd, hasContactInfo: hasContactInfo,
      warnOpen: openPromoWarn, formOpen: openPromoForm
    },
    afterRender: afterRender381, tick: tick,
    util: { ymd: ymd, todayStr: todayStr, addDaysStr: addDaysStr, validDate: validDate, validTime: validTime }
  };

  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
