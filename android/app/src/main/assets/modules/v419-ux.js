/* =====================================================================
   v419 June bee (1.0.219 / 419) — 세로형 상용 POS · 초컴팩트 예약 카드 · 1·2·3칸 동시 연동
   ---------------------------------------------------------------------
   · ① 1번 칸(예약 현황) — 초컴팩트 미니 카드 2열 격자 (품목 + 시간 + 상태 점)
        · 상단 '오너 설정 · 날짜 · 휴무 · 운영 시간표 · 정원·잔여 · 브레이크 타임' 점선 박스 제거(공간 양보)
        · 상단 요약 칩 = 상태 필터 (전체 · 새 요청 · 승인 · 대기 · 종료) — 중복 필터 바 통합
        · 접힌 카드: 손님 이름 숨김 · 품목 + 시간 + 상태 점 · 새 요청은 오른쪽 위 빨간 "1" 배지
        · 클릭(펼침): 이름 · 날짜 · 시간 · 인원 · 금액 · 액션 버튼 전체 + 골드/주황 선택 강조
        · 정렬: 새 요청(미처리) 최상단 → 예약 시간 오름차순
        · 다시 클릭: 접힘·선택 해제 (토글)
   · ② 2번 칸(BeeChat [가게]) — 1번과 통일감 있는 컴팩트 카드형 · 일괄 파란 테두리 제거
        · 기본 방 = 차분한 연회색 테두리/배경 · 선택·연동된 방만 골드/주황 강조 + 목록 맨 위
        · 새 요청 상태 카드에도 빨간 "1" 배지 (방을 열어 읽거나 처리되면 사라짐)
   · ③ 1 · 2 · 3번 동시 연동 (window.jb419Ux)
        · 1번 예약 카드 클릭 → 1번 펼침·강조 + 2번 [가게] 해당 손님 방 강조 + 3번 간편 POS 장바구니
          자동 세팅(메뉴·수량·할인 반영 최종 금액) → [N] ○○ THB 결제 버튼 활성화
        · 2번 [가게] 방 클릭 → 1번 해당 예약 펼침·강조 + 3번 POS 장바구니 세팅
   · ⑤ 137번 하단 작업 표시줄(도크) 버튼 순서 확정 —
        [← 홈][메인][2분할][3분할] | [예약 현황][BeeChat][간편 POS][오너 모드] | [핸즈프리][QR 스캔][읽어주기][AI]
   · ES5 · index.html 무증가 — v347-gems v419-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb419Ux) return;
  var VERSION = 419;
  var LS_SEEN419 = 'jb419_req_seen_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function addCls(n, c) { try { if (n && n.classList && c && !n.classList.contains(c)) n.classList.add(c); } catch (e) { } }
  function rmCls(n, c) { try { if (n && n.classList && c && n.classList.contains(c)) n.classList.remove(c); } catch (e) { } }
  function hasCls(n, c) { try { return !!(n && n.classList && n.classList.contains(c)); } catch (e) { return false; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }

  /* =====================================================================
     상태 — 선택된 예약 1건 (1 · 2 · 3번 칸 공유)
     ===================================================================== */
  var SEL = { bookingId: '', roomId: '', src: '', at: 0 };
  var SEEN = {};
  try { var rawS = localStorage.getItem(LS_SEEN419); if (rawS) SEEN = JSON.parse(rawS) || {}; } catch (e0) { SEEN = {}; }
  if (!SEEN || typeof SEEN !== 'object') SEEN = {};
  function seenSave() { try { localStorage.setItem(LS_SEEN419, JSON.stringify(SEEN)); } catch (e) { } }

  function allBookings() {
    try { var w = W389(); var s = w && w.state ? w.state() : null; return (s && s.bookings) || []; } catch (e) { return []; }
  }
  function findBooking(bid) {
    bid = String(bid || ''); if (!bid) return null;
    var arr = allBookings();
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === bid) return arr[i];
    return null;
  }
  function findBookingByRoom(rid) {
    rid = String(rid || ''); if (!rid) return null;
    var arr = allBookings();
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].roomId || '') === rid) return arr[i];
    return null;
  }
  function isPendStatus(st) { st = String(st || ''); return st === 'requested' || st === 'counter_proposed' || st === 'cancel_requested'; }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ---------- ① 예약 현황 — 초컴팩트 미니 카드 2열 격자 ---------- */
    s += '#v406DayInfo{display:none !important}' +
         '#v389Win .v389Body{padding:6px 7px 10px}' +
         '#v389Win .v406ShopHead{margin:0 0 5px !important;padding:5px 9px !important;font-size:12px !important}' +
         '#v389Win .v389Tools{margin:0 0 5px !important}' +
         '#v389Win .v419SumBar{margin:0 0 4px}' +
         '#v389Win #v389Fchips.v419Chips{display:flex;gap:4px;overflow-x:auto;flex-wrap:nowrap;margin:0;padding:1px 1px 3px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
         '#v389Win #v389Fchips.v419Chips::-webkit-scrollbar{display:none}' +
         '#v389Win .v419Chip{flex:none;min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:#FFFFFF;color:#475569;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '#v389Win .v419Chip.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
         'html[data-theme="dark"] #v389Win .v419Chip{background:#1C2028;color:#BAC2CF}' +
         'html[data-theme="dark"] #v389Win .v419Chip.on{background:#FFD43B;color:#171200;border-color:#FFD43B}' +
         '#v389Win .v389Slots{gap:4px !important;padding:0 1px 4px !important;margin:0 -1px 3px !important}' +
         '#v389Win .v389SlotChip{min-height:26px !important;padding:0 8px !important;font-size:10.5px !important}' +
         '#v389Win .v415NewBar{margin:0 0 5px !important;padding:5px 8px !important;font-size:11px !important}' +
         '#v389Win .v415NewBar button{min-height:28px !important;padding:0 8px !important;font-size:10.5px !important}' +
         '#v389Win .v415PendHead{margin:2px 0 5px !important;font-size:11px !important}' +
         /* v420 긴급(원준성 님 04:26): 한 줄에 3개 · 상하로 긴 노트/메모지 비율 */
         '#v389BkList{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;align-items:start}' +
         '#v389BkList .v389Bk.v419Bk{position:relative;margin:0 !important;padding:0 !important;border-radius:12px !important;overflow:visible !important;min-height:0}' +
         '#v389BkList .v389Bk.v419Bk .v419BkSum{display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;align-content:space-between;gap:2px 4px;width:100%;min-height:76px;padding:7px 8px;border:0;border-radius:12px;background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
         /* v410 상태 배지(임시 자리 확보·자동 확정 등) — 접힌 미니 카드에서는 한 줄 작은 알약으로 */
         '#v389BkList .v389Bk .v410BkBadges{display:block;padding:4px 6px 0 !important;gap:0 !important;flex-wrap:nowrap !important;overflow:hidden;white-space:nowrap;box-sizing:border-box;line-height:15px;height:19px}' +
         '#v389BkList .v389Bk .v410BkBadges .v410Bdg{display:inline-block;min-height:0 !important;height:15px;line-height:13px;padding:0 5px;font-size:9px !important;border-radius:999px;vertical-align:top;max-width:100%;overflow:hidden;text-overflow:ellipsis}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot{order:2;flex:none;width:8px;height:8px;border-radius:50%;background:#94A3B8}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot.st-requested{background:#F59E0B}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot.st-counter_proposed{background:#2563EB}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot.st-cancel_requested{background:#DC2626}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot.st-approved{background:#16A34A}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot.st-completed{background:#64748B}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDot.st-rejected,#v389BkList .v389Bk.v419Bk .v419BkDot.st-cancelled,#v389BkList .v389Bk.v419Bk .v419BkDot.st-expired{background:#94A3B8}' +
         '#v389BkList .v389Bk.v419Bk .v419BkItem{order:1;flex:0 0 100%;width:100%;min-width:0;font-size:11.5px;font-weight:900;line-height:1.25;white-space:normal;display:-webkit-box;overflow:hidden;-webkit-line-clamp:2;-webkit-box-orient:vertical;word-break:keep-all;overflow-wrap:anywhere;color:#111318}' +
         /* v426 162: 접힌 카드 시간 — 오른쪽 빈 공간에 크고 진하게(오른쪽 정렬 · 세로 가운데) */
         '#v389BkList .v389Bk.v419Bk .v419BkTime{order:3;flex:0 0 auto;min-width:0;margin-left:auto;margin-top:auto;font-size:19px;font-weight:900;color:#0A0C10;letter-spacing:0;line-height:1.15;text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}' +
         'html[data-theme="dark"] #v389BkList .v389Bk.v419Bk .v419BkItem{color:#F2F4F8}' +
         'html[data-theme="dark"] #v389BkList .v389Bk.v419Bk .v419BkTime{color:#FFFFFF}' +
         /* 접힌 카드 — 상세 숨김 · 펼친 카드 — 두 칸 전체 폭 + 골드/주황 선택 강조 */
         '#v389BkList .v389Bk.v419Bk .v419BkDet{display:none}' +
         '#v389BkList .v389Bk.v419Bk.v419Open{grid-column:1/-1;outline:3px solid #F59E0B;outline-offset:-1px;box-shadow:0 0 0 4px rgba(245,158,11,.22),0 8px 20px rgba(180,83,9,.22) !important;background:#FFF9E6 !important;border-color:#F59E0B !important;z-index:2}' +
         'html[data-theme="dark"] #v389BkList .v389Bk.v419Bk.v419Open{background:#3A2A12 !important;border-color:#F59E0B !important}' +
         '#v389BkList .v389Bk.v419Bk.v419Open .v419BkDet{display:block;padding:0 9px 8px}' +
         '#v389BkList .v389Bk.v419Bk.v419Open .v419BkSum{min-height:40px;padding-bottom:2px;border-bottom:1px dashed rgba(180,83,9,.35);border-radius:12px 12px 0 0}' +
         '#v389BkList .v389Bk.v419Bk.v419Open .v419BkItem{font-size:12.5px}' +
         '#v389BkList .v389Bk.v419Bk.v419Open .v419BkTime{font-size:18px}' +
         '#v389BkList .v389Bk.v419Bk .v419BkDet .v389BkTop{margin:6px 0 3px}' +
         /* 새 요청 빨간 "1" 배지 — 지점 버튼 배지처럼 모서리에 반쯤 물린 원형 */
         '.v419NewBadge{position:absolute;top:-7px;right:-7px;z-index:3;display:inline-flex;align-items:center;justify-content:center;min-width:19px;height:19px;padding:0 5px;border-radius:999px;background:#D92D20;color:#FFFFFF;border:1.5px solid #FFFFFF;font-style:normal;font-size:10px;font-weight:900;line-height:1;box-sizing:border-box;box-shadow:0 1px 4px rgba(0,0,0,.28);pointer-events:none}' +
         'html[data-theme="dark"] .v419NewBadge{background:#EF4444;border-color:#16191F}';
    /* ---------- ② BeeChat [가게] 탭 — 컴팩트 카드형 · 파란 일괄 테두리 제거 · 선택 강조 ---------- */
    s += '#ch3App #v406ShopTab .v406ShopTabHead{margin:2px 2px 2px;font-size:13px}' +
         '#ch3App #v406ShopTab .v406ShopTabNote{margin:0 2px 6px;font-size:10.5px}' +
         '#ch3App #v406ShopList{display:flex;flex-direction:column;gap:7px;padding:7px 2px 4px}' +
         '#ch3App .ch3-room.v406ShopRoom:not(.v419None),html[data-v408-shop] #ch3App .ch3-room.v406ShopRoom:not(.v419None){position:relative;background:#F7F8FA !important;border:1.5px solid #E3E8EE !important;border-left:1.5px solid #E3E8EE !important;border-radius:12px !important;padding:7px 9px !important;margin:0 !important;gap:8px !important;box-shadow:none !important;box-sizing:border-box !important}' +
         'html[data-theme="dark"] #ch3App .ch3-room.v406ShopRoom:not(.v419None),html[data-theme="dark"][data-v408-shop] #ch3App .ch3-room.v406ShopRoom:not(.v419None){background:#1C2028 !important;border:1.5px solid #2B313C !important}' +
         '#ch3App .ch3-room.v406ShopRoom .ch3-av{width:34px !important;height:34px !important;border-radius:11px !important}' +
         '#ch3App .v406ShopRoom .v393BkAvInit{font-size:14px !important}' +
         '#ch3App .v406ShopRoom .ch3-roomtop b{font-size:12.5px !important}' +
         '#ch3App .v406ShopRoom .ch3-roomsub{font-size:11px !important;margin-top:0 !important}' +
         '#ch3App .v406ShopRoom .v406RoomShop{font-size:9.5px !important;padding:0 5px !important}' +
         '#ch3App .v406ShopRoom .v393ChatChip{font-size:9.5px !important;padding:0 6px !important}' +
         '#ch3App .v406ShopRoom .ch3-time{font-size:10px !important}' +
         /* 선택·연동된 방만 확 띄는 골드/주황 강조 */
         '#ch3App .ch3-room.v406ShopRoom.v419RoomSel,html[data-v408-shop] #ch3App .ch3-room.v406ShopRoom.v419RoomSel{background:#FFF7DC !important;border:2px solid #F59E0B !important;border-left:2px solid #F59E0B !important;box-shadow:0 0 0 3px rgba(245,158,11,.28),0 6px 16px rgba(180,83,9,.18) !important}' +
         'html[data-theme="dark"] #ch3App .ch3-room.v406ShopRoom.v419RoomSel,html[data-theme="dark"][data-v408-shop] #ch3App .ch3-room.v406ShopRoom.v419RoomSel{background:#3A2A12 !important;border:2px solid #F59E0B !important}' +
         '#ch3App .v406ShopRoom.v419RoomSel .ch3-roomtop b{color:#7C2D12}' +
         'html[data-theme="dark"] #ch3App .v406ShopRoom.v419RoomSel .ch3-roomtop b{color:#FDE68A}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v419Css')) return;
      var st = document.createElement('style'); st.id = 'v419Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① 예약 현황 — 선택 카드 펼침 · 강조
     ===================================================================== */
  function applyV389() {
    try {
      var win = el('v389Win'); if (!win || win.hidden) return;
      var bid = SEL.bookingId;
      var cards = qsa('#v389BkList .v389Bk');
      for (var i = 0; i < cards.length; i++) {
        var c = cards[i]; var id = String(c.getAttribute('data-v389-bk') || '');
        var on = !!bid && id === bid;
        if (on) { addCls(c, 'v419Sel'); addCls(c, 'v419Open'); } else { rmCls(c, 'v419Sel'); rmCls(c, 'v419Open'); }
        var sb = qs('.v419BkSum', c); if (sb) sb.setAttribute('aria-expanded', on ? 'true' : 'false');
      }
    } catch (e) { }
  }
  function scrollSel419() {
    try {
      var bid = SEL.bookingId; if (!bid) return;
      var c = qs('#v389BkList .v389Bk[data-v389-bk="' + bid + '"]');
      if (c && c.scrollIntoView) c.scrollIntoView({ block: 'nearest' });
    } catch (e) { }
  }

  /* =====================================================================
     ② BeeChat [가게] — 선택 방 강조 · 새 요청 빨간 "1" 배지 · 맨 위로
     ===================================================================== */
  function applyCh3() {
    try {
      var list = el('v406ShopList'); if (!list) return;
      var items = [];
      try { var w = W389(); if (w && w.chatRooms && w.chatRooms.items) items = w.chatRooms.items() || []; } catch (e0) { }
      var byRoom = {};
      for (var i = 0; i < items.length; i++) if (items[i]) byRoom[String(items[i].roomId)] = items[i];
      var rows = qsa('.ch3-room', list);
      for (var r = 0; r < rows.length; r++) {
        var row = rows[r]; var rid = String(row.getAttribute('data-v393-bkroom') || '');
        var on = !!SEL.roomId && rid === SEL.roomId;
        if (on) addCls(row, 'v419RoomSel'); else rmCls(row, 'v419RoomSel');
        var it = byRoom[rid] || null;
        var bid = it ? String(it.bookingId || '') : '';
        if (!bid && it === null) { var fb = findBookingByRoom(rid); if (fb) { bid = String(fb.bookingId || ''); it = { status: String(fb.status || ''), mine: false }; } }
        var pend = !!(it && !it.mine && isPendStatus(it.status));
        var show = pend && !(bid && SEEN[bid]);
        var badge = qs('.v419NewBadge', row);
        if (show) {
          if (!badge) { badge = document.createElement('em'); badge.className = 'v419NewBadge'; badge.setAttribute('aria-label', '새 요청'); badge.textContent = '1'; row.appendChild(badge); }
        } else if (badge && badge.parentNode) badge.parentNode.removeChild(badge);
      }
      if (SEL.roomId) {
        var selRow = qs('#v406ShopList .ch3-room[data-v393-bkroom="' + SEL.roomId + '"]', list);
        if (selRow && list.firstChild && list.firstChild !== selRow) { try { list.insertBefore(selRow, list.firstChild); } catch (eM) { } }
      }
    } catch (e) { }
  }
  function markSeen(bid) { bid = String(bid || ''); if (!bid || SEEN[bid]) return; SEEN[bid] = 1; seenSave(); }
  function markSeenByRoom(rid) { var b = findBookingByRoom(rid); if (b) markSeen(b.bookingId); }

  /* =====================================================================
     ③ 1 · 2 · 3번 동시 연동
     ===================================================================== */
  function fillPos(bid) {
    try {
      var u = U417(); if (!u || !u.pos) return false;
      if (typeof u.pos.cartFromBooking === 'function') return !!u.pos.cartFromBooking(bid);
    } catch (e) { }
    return false;
  }
  function selectBooking(bid, src) {
    bid = String(bid || ''); if (!bid) return false; /* v426 161: src 'v389' 카드 선택은 onDocClick 에서 대화방 자동 열기 */
    var b = findBooking(bid);
    SEL.bookingId = bid; SEL.src = String(src || ''); SEL.at = Date.now();
    SEL.roomId = b ? String(b.roomId || '') : '';
    fillPos(bid);
    applyV389(); applyCh3();
    scrollSel419();
    try { if (window.jb421Ux && typeof window.jb421Ux.onSelectBooking === 'function') window.jb421Ux.onSelectBooking(bid, String(src || '')); } catch (e421s) { }
    return true;
  }
  function toggleBooking(bid, src) {
    bid = String(bid || '');
    if (!bid) return false;
    if (SEL.bookingId === bid) return clearSel();
    return selectBooking(bid, src || 'v389');
  }
  function clearSel() {
    var was = SEL.bookingId; var wasRoom = SEL.roomId;
    SEL.bookingId = ''; SEL.roomId = ''; SEL.src = ''; SEL.at = Date.now();
    /* v426 161: 카드 선택 해제 시 그 예약으로 자동으로 열렸던 대화방도 닫고 호스팅 해제 */
    try {
      if (wasRoom && window.jb417Ux && typeof jb417Ux.roomHosted === 'function' && jb417Ux.roomHosted()) {
        var rs0 = (window.jb381 && jb381.room && jb381.room.state) ? jb381.room.state() : null;
        if (rs0 && String(rs0.roomId || '') === String(wasRoom)) {
          if (jb381.room && typeof jb381.room.close === 'function') jb381.room.close();
          if (typeof jb417Ux.unhostRoom === 'function') jb417Ux.unhostRoom();
        }
      }
    } catch (eC0) { }
    try {
      var u = U417();
      if (u && u.pos && typeof u.pos.clearCart === 'function') {
        var c = u.pos.cart ? u.pos.cart() : null;
        if (c && c.bookingId && String(c.bookingId) === String(was)) u.pos.clearCart();
      }
    } catch (e0) { }
    applyV389(); applyCh3();
    try { if (window.jb421Ux && typeof window.jb421Ux.onSelectBooking === 'function') window.jb421Ux.onSelectBooking('', 'clear'); } catch (e421c) { }
    return true;
  }
  function selectByRoom(rid) {
    rid = String(rid || ''); if (!rid) return false;
    var b = findBookingByRoom(rid);
    if (!b) return false;
    markSeen(b.bookingId);
    if (SEL.bookingId !== String(b.bookingId)) return selectBooking(b.bookingId, 'ch3');
    SEL.roomId = rid; applyV389(); applyCh3();
    return true;
  }

  /* 2번 [가게] 방 클릭 → 예약 대화방 열기(기존 흐름) + 1번·3번 연동. 대화방을 연 예약 요청은 '읽음' 처리(배지 사라짐) */
  function wrapOpenRoom() {
    try {
      if (typeof window.jb417OpenBookingRoom !== 'function' || window.jb417OpenBookingRoom.__v419wrap) return;
      var orig = window.jb417OpenBookingRoom;
      var w = function (rid) {
        var out = orig.apply(this, arguments);
        try { if (rid) { selectByRoom(String(rid)); } } catch (e0) { }
        return out;
      };
      w.__v419wrap = true; window.jb417OpenBookingRoom = w;
    } catch (e) { }
  }
  /* 열려 있는 예약 대화방도 '읽음' 처리 — 방이 열린 채면 배지가 사라진다 */
  function watchRoomSeen() {
    try {
      var rm = el('v381RoomModal'); if (!rm || rm.hidden) return;
      var j = J381(); var st = j && j.room && j.room.state ? j.room.state() : null;
      var rid = st ? String(st.roomId || '') : '';
      if (rid) markSeenByRoom(rid);
    } catch (e) { }
  }

  /* =====================================================================
     ⑤ 137번 하단 작업 표시줄(도크) 버튼 순서
        [← 홈][메인][2분할][3분할] | [예약 현황][BeeChat][간편 POS][오너 모드] | [핸즈프리][QR 스캔][읽어주기][AI]
     ===================================================================== */
  var DOCK_IDS = ['v402DockHome', 'v406DockMain', 'v402DockSplit2', 'v402DockSplit', '__SEP__', 'v402DockV389', 'v402DockCh3', 'v402DockPos', 'v402DockOwner', '__SEP2__', 'v402DockHands', 'v402DockQr', 'v402DockTts', 'v410DockAI', '__SP__', 'v408DockToggle'];
  var dockSig = '';
  function dockCurSig(dock) {
    var a = [];
    var kids = dock.children || [];
    for (var i = 0; i < kids.length; i++) {
      var c = kids[i];
      if (c.style && c.style.display === 'none') continue;
      if (c.id) a.push(c.id);
      else if (hasCls(c, 'v402DockSep')) a.push('__SEP__');
      else if (hasCls(c, 'v402DockSp')) a.push('__SP__');
    }
    return a.join(',');
  }
  function dockWantSig(dock) {
    var a = [];
    for (var i = 0; i < DOCK_IDS.length; i++) {
      var k = DOCK_IDS[i];
      if (k === '__SEP__' || k === '__SEP2__') { a.push('__SEP__'); continue; }
      if (k === '__SP__') { a.push('__SP__'); continue; }
      var e = el(k); if (e && dock.contains(e)) a.push(k);
    }
    return a.join(',');
  }
  function applyDock() {
    try {
      var dock = el('v402Dock'); if (!dock || dock.hidden) return;
      var seps = qsa('.v402DockSep', dock);
      for (var s = 2; s < seps.length; s++) { if (seps[s].style.display !== 'none') seps[s].style.display = 'none'; }
      var want = dockWantSig(dock);
      if (want && dockCurSig(dock) !== want) {
        var sepI = 0; var sp = qs('.v402DockSp', dock);
        for (var i = 0; i < DOCK_IDS.length; i++) {
          var k = DOCK_IDS[i]; var node = null;
          if (k === '__SEP__') { node = seps[sepI++] || null; if (node) node.style.display = ''; }
          else if (k === '__SEP2__') { node = seps[sepI++] || null; if (node) node.style.display = ''; }
          else if (k === '__SP__') node = sp;
          else node = el(k);
          if (node && dock.contains(node)) dock.appendChild(node);
        }
        /* 남은 구분선(3번째 등)은 맨 뒤로 보내고 숨긴다 */
        for (var s2 = 2; s2 < seps.length; s2++) { try { seps[s2].style.display = 'none'; dock.appendChild(seps[s2]); } catch (eS2) { } }
      }
    } catch (e) { }
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var tb = tg.closest('[data-v419-bk-toggle]');
      if (tb) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
        var tbid = String(tb.getAttribute('data-v419-bk-toggle') || '');
        toggleBooking(tbid, 'v389');
        /* v426 161: 예약 현황 카드를 선택하면 옆 BeeChat 이 어느 탭(단체방 등)에 있든 [가게] 로 넘어가 그 예약 대화방을 연다 */
        try {
          if (String(SEL.bookingId) === tbid && SEL.roomId && typeof window.jb417OpenBookingRoom === 'function') window.jb417OpenBookingRoom(String(SEL.roomId));
        } catch (eOC) { }
        return;
      }
    } catch (e) { }
  }
  /* capture 단계 pointerdown — 예약 대화방 클릭 직전에 1·3번 연동 (390·가게 탭 모두) */
  function onPointerDown(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var row = tg.closest('[data-v393-bkroom]'); if (!row) return;
      var rid = String(row.getAttribute('data-v393-bkroom') || ''); if (!rid) return;
      selectByRoom(rid);
    } catch (e) { }
  }

  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { wrapOpenRoom(); } catch (e0) { }
    try { watchRoomSeen(); } catch (e1) { }
    try { applyV389(); } catch (e2) { }
    try { applyCh3(); } catch (e3) { }
    try { applyDock(); } catch (e4) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e1) { }
    try { document.addEventListener('pointerdown', onPointerDown, true); } catch (e2) { }
    try { setInterval(tick, 600); } catch (e3) { }
    try { setTimeout(tick, 400); } catch (e4) { }
  }

  window.jb419Ux = {
    version: VERSION, LS_SEEN: LS_SEEN419,
    state: function () { return SEL; }, sel: function () { return SEL.bookingId; }, selRoom: function () { return SEL.roomId; },
    isSel: function (bid) { return !!bid && String(SEL.bookingId) === String(bid); },
    select: selectBooking, toggle: toggleBooking, clear: clearSel, selectByRoom: selectByRoom,
    seen: function () { return SEEN; }, markSeen: markSeen,
    sync: tick, apply: function () { applyV389(); applyCh3(); applyDock(); },
    applyDock: applyDock, dockWantSig: function () { var d = el('v402Dock'); return d ? dockWantSig(d) : ''; }, dockCurSig: function () { var d = el('v402Dock'); return d ? dockCurSig(d) : ''; },
    isPendStatus: isPendStatus
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
