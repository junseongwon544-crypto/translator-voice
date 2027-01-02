/* =====================================================================
   v389 66번 — 오너 전용 「예약 현황」 윈도우 창 · 알림 · 오늘 3단 뷰 · 달력 · 확인 모달
   ---------------------------------------------------------------------
   1. 오너(PIN/승인 계정)일 때만 보이는 미니 플로팅 윈도우 창 (#v389Win)
        · 타이틀 바: 예약 현황 + 미확인 숫자 배지 + 드래그 이동(뷰포트 밖 탈출 방지)
        · 우측 버튼 3개: — 최소화(하단 알약 #v389Pill) · □ 최대화(전체 화면) · × 닫기
        · 앱 안 모든 화면 위(z 100050, v381 모달 아래)에서 유지
   2. 오너 전용 알림 — 새 예약 요청 / 새 고객 메시지 감지(폴링 diff)
        · WebAudio 짧은 차임 + 진동 · 화면 상단 큰 알림창(#v389OwnerBanner) + [확인]
        · [확인] → 해당 1:1 예약 대화방(jb381.room.open) 또는 예약 현황 창
        · 미확인 숫자 배지: 하단 예약 탭 · 윈도우 타이틀 바/접힌 알약 · 오너 모드 탭/버튼
        · 일반 유저에게는 절대 표시하지 않음
   3. 오늘의 예약 한눈에 3단 뷰
        · 요약 1줄: 오늘 총 N건 · 승인 A · 대기 P · 잔여 R명
        · 시간대별 가로 스크롤 칩: 10:00 [2/4 여유] / 14:00 [4/4 만석] / 16:00 [0/4 비어 있음] / 마감
          → 칩 탭으로 그 시간대만 필터(다시 탭하면 해제)
        · 새 요청(requested) 맨 위 고정 + 승인됨(approved) 시간순 + 종료
   4. 월간 달력 뷰(토글) — [오늘]/[달력], ‹ › 달 이동, 날짜 점/건수(대기=주황 · 승인만=초록 · 오늘=테두리)
        · 날짜 클릭 → 3단 뷰가 그 날짜 기준으로 즉시 전환
   5. [승낙]/[거절] 2단계 확인 모달 (#v389Confirm) — 취소 시 아무 변화 없음
   6. 채팅 탭 상단 「예약 대화」 섹션 (#v389ChatBkRooms) — 유저/오너 모두 1:1 예약 대화방 바로가기
   ---------------------------------------------------------------------
   · index.html 무증가 — v347-gems v389-loader 가 불러온다.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb389OwnerWin) return;
  var VERSION = 389;

  var LS_PREF = 'jb389_owner_win_pref_v1';
  var LS_SEEN = 'jb389_owner_seen_v1';
  var LS_HIDDEN = 'jb389_hidden_bookings_v1';
  var POLL_MS = 5000;
  var AUTH_IDLE_MS = 9000;
  var STATUS_LAB = { requested: '요청됨', approved: '승인됨', counter_proposed: '다른 시간 제안', cancel_requested: '취소 요청', rejected: '거절됨', cancelled: '취소됨', completed: '완료', expired: '자동 취소' };
  /* v423 ③: expired(자동 취소) 배지 7개 국어 — ko 자동 취소 · en Auto-canceled · ja 自動キャンセル · zh 自动取消 · th ยกเลิกอัตโนมัติ · vi Tự động hủy · es Cancelada automáticamente */
  function statusLabel389(st) {
    st = String(st || '');
    /* ko 원문은 '자동 취소' — 7개 국어는 v423 이 T421 dict 에 등록한 번역으로 표시된다 */
    return STATUS_LAB[st] || st;
  }
  var WD = ['일', '월', '화', '수', '목', '금', '토'];

  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function todayStr() { return ymd(new Date()); }
  function parseYmd(s) { var p = String(s || '').split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function validDate(s) { return /^\d{4}-\d{2}-\d{2}$/.test(String(s || '')); }
  function validTime(s) { return /^([01]\d|2[0-3]):[0-5]\d$/.test(String(s || '')); }
  function fmtSlotDate(ds) { try { var d = parseYmd(ds); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 (' + WD[d.getDay()] + ')'; } catch (e) { return String(ds || ''); } }
  function comma(n) { var x = Math.round(Number(n) || 0); return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function money(amount, cur) { return comma(amount) + ' ' + String(cur || 'THB').toUpperCase(); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function loadJson(k, def) { try { var raw = localStorage.getItem(k); if (raw == null) return def; var o = JSON.parse(raw); return o == null ? def : o; } catch (e) { return def; } }
  function saveJson(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); return true; } catch (e) { return false; } }
  function JB() { try { return window.jb381 || null; } catch (e) { return null; } }
  function api() { var j = JB(); return (j && j.api) ? j.api : null; }
  function isLive() { try { var a = api(); return !!(a && a.isLive && a.isLive()); } catch (e) { return false; } }
  function ch3State() { try { return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }
  function toast(msg) {
    try { if (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.toast) { window.JB_CH3_MESSENGER.toast(msg); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(msg); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(msg); return; } } catch (e2) { }
  }
  function setText(node, txt) { if (node && node.textContent !== String(txt)) node.textContent = String(txt); }

  var W = {
    owner: false,
    shopId: '', shop: null,
    bookings: [], bookingsAt: 0,
    days: {}, schedKey: '', schedAt: 0,
    dateSel: todayStr(),
    view: 'today',
    calMonth: todayStr().slice(0, 7) + '-01',
    slotFilter: '',
    statusFilter: 'all',
    win: 'open',            /* open | max | min | closed */
    pos: { left: 12, top: 64 },
    size: { w: 332, h: 470 },
    counterId: '', counterDraft: { date: '', time: '', msg: '' },
    confirm: null,
    seen: { ids: {}, rooms: {}, seeded: false },
    msgUnseen: {},
    shopFilter: '',           /* v396 ⑥: '' = 전체 | shopId = 그 지점만 */
    pollAt: 0, pollBusy: false, authAt: 0, authBusy: false,
    mineRooms: [], mineAt: 0, msgLast: {}, shopCovers: {},
    lastSig: '',
    alertLog: [],
    bannerCtx: null, bannerTimer: 0,
    dragging: null
  };

  function loadPref() {
    var p = loadJson(LS_PREF, null);
    if (p && typeof p === 'object') {
      if (p.pos && typeof p.pos.left === 'number' && typeof p.pos.top === 'number') W.pos = { left: p.pos.left, top: p.pos.top };
      if (p.size && p.size.w >= 240 && p.size.h >= 260) W.size = { w: p.size.w, h: p.size.h };
      if (p.closed === true) W.win = 'closed';
    }
    var s = loadJson(LS_SEEN, null);
    if (s && typeof s === 'object') {
      W.seen = { ids: s.ids || {}, rooms: s.rooms || {}, seeded: !!s.seeded };
    }
  }
  function savePref(extra) {
    var p = { pos: W.pos, size: W.size, closed: W.win === 'closed' };
    if (extra && typeof extra === 'object') for (var k in extra) if (Object.prototype.hasOwnProperty.call(extra, k)) p[k] = extra[k];
    saveJson(LS_PREF, p);
  }
  function saveSeen() { saveJson(LS_SEEN, W.seen); }
  function hiddenMap() {
    var a = loadJson(LS_HIDDEN, []), m = {};
    if (Array.isArray(a)) for (var i = 0; i < a.length; i++) m[String(a[i])] = 1;
    return m;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v389OwnerCss')) return;
      var st = document.createElement('style'); st.id = 'v389OwnerCss';
      st.textContent =
        /* 윈도우 창 */
        '#v389Win{position:fixed;z-index:100050;display:flex;flex-direction:column;background:#FFFFFF;color:#111318;border:1.5px solid #2B2110;border-radius:16px;box-shadow:0 14px 40px rgba(15,23,42,.34);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;overflow:hidden;box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '#v389Win[hidden]{display:none !important}' +
        '#v389Win.v389Max{left:0 !important;top:0 !important;width:100vw !important;height:100vh !important;height:100dvh !important;border-radius:0;border:0}' +
        'html[data-theme="dark"] #v389Win{background:#161A22;color:#F2F4F8;border-color:#C9A300}' +
        '#v389Win *{box-sizing:border-box}' +
        '.v389Tbar{flex:none;display:flex;align-items:center;gap:6px;height:42px;padding:0 4px 0 11px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none}' +
        '.v389Tbar:active{cursor:grabbing}' +
        '.v389Tico{font-size:14px;line-height:1}' +
        '.v389Ttl{font-size:13.5px;font-weight:900;letter-spacing:-.2px;white-space:nowrap}' +
        '.v389Tsp{flex:1 1 auto}' +
        '.v389Tbadge{display:inline-flex;align-items:center;justify-content:center;min-width:19px;height:19px;padding:0 5px;border-radius:999px;background:#D92D20;color:#fff;font-size:10.5px;font-weight:900;line-height:1}' +
        '.v389Tbadge[hidden]{display:none !important}' +
        '.v389Wb{flex:none;width:32px;height:30px;border-radius:9px;border:1.5px solid rgba(43,33,0,.45);background:rgba(255,255,255,.55);color:#2B1D00;font-family:inherit;font-size:15px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}' +
        '.v389Wb:active{transform:scale(.94)}' +
        '.v389WbX:hover{background:#FEE2E2}' +
        '.v389Body{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:8px 10px 12px;-webkit-overflow-scrolling:touch}' +
        /* 도구 줄 */
        '.v389Tools{display:flex;align-items:center;gap:5px;margin:0 0 7px}' +
        '.v389Seg{display:inline-flex;padding:2px;border-radius:10px;background:rgba(128,128,128,.16);gap:2px}' +
        '.v389Seg button{min-height:28px;padding:0 9px;border:0;border-radius:8px;background:transparent;color:#5B6472;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v389Seg button.on{background:#FFD43B;color:#171200}' +
        'html[data-theme="dark"] .v389Seg button{color:#BAC2CF}' +
        'html[data-theme="dark"] .v389Seg button.on{background:#FFD43B;color:#171200}' +
        '.v389Nav{flex:none;width:28px;height:28px;border-radius:8px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;padding:0}' +
        '.v389DateLab{flex:1;min-width:0;text-align:center;font-size:12px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        /* 요약 1줄 */
        '.v389Sum{display:flex;align-items:center;gap:5px;padding:8px 10px;border-radius:11px;background:linear-gradient(135deg,#FFF8DD,#FFEC9E);border:1px solid #E6B422;color:#4A3506;font-size:11.5px;font-weight:900;line-height:1.35;margin:0 0 7px;flex-wrap:wrap}' +
        'html[data-theme="dark"] .v389Sum{background:#2A2308;border-color:#B8860B;color:#FDE68A}' +
        /* 시간대 칩 */
        '.v389Slots{display:flex;gap:5px;overflow-x:auto;padding:1px 1px 6px;margin:0 -1px 4px;-webkit-overflow-scrolling:touch}' +
        '.v389SlotChip{flex:none;min-height:30px;padding:0 9px;border-radius:999px;border:1.5px solid rgba(128,128,128,.35);background:#F8FAFC;color:#1F2937;font-family:inherit;font-size:11px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '.v389SlotChip.st-free{background:#ECFDF5;border-color:#34D399;color:#065F46}' +
        '.v389SlotChip.st-empty{background:#F1F5F9;border-color:#CBD5E1;color:#475569}' +
        '.v389SlotChip.st-full{background:#FEF2F2;border-color:#F87171;color:#991B1B}' +
        '.v389SlotChip.st-closed{background:#E5E7EB;border-color:#9CA3AF;color:#6B7280}' +
        '.v389SlotChip.on{outline:2.5px solid #F59E0B;outline-offset:0}' +
        'html[data-theme="dark"] .v389SlotChip{background:#1C2028;color:#E2E8F0;border-color:#3B4354}' +
        'html[data-theme="dark"] .v389SlotChip.st-free{background:#052E16;border-color:#16A34A;color:#86EFAC}' +
        'html[data-theme="dark"] .v389SlotChip.st-empty{background:#1E2532;border-color:#3B4354;color:#BAC2CF}' +
        'html[data-theme="dark"] .v389SlotChip.st-full{background:#3B0A0A;border-color:#DC2626;color:#FCA5A5}' +
        'html[data-theme="dark"] .v389SlotChip.st-closed{background:#2A2F3A;border-color:#4B5465;color:#8C95A6}' +
        '.v389SlotEmpty{font-size:11px;font-weight:700;color:#6B7280;padding:3px 2px 5px}' +
        'html[data-theme="dark"] .v389SlotEmpty{color:#8C95A6}' +
        /* 상태 필터 */
        '.v389Fchips{display:flex;gap:4px;flex-wrap:wrap;margin:0 0 7px}' +
        '.v389Fchip{min-height:26px;padding:0 8px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:#475569;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
        '.v389Fchip.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
        'html[data-theme="dark"] .v389Fchip{color:#BAC2CF}' +
        'html[data-theme="dark"] .v389Fchip.on{background:#FFD43B;color:#171200;border-color:#FFD43B}' +
        /* 예약 카드 */
        '.v389Bk{border:1.5px solid rgba(128,128,128,.3);border-radius:13px;padding:9px 10px;margin:0 0 8px;background:#FCFCFD}' +
        'html[data-theme="dark"] .v389Bk{background:#1C2028;border-color:#333D4E}' +
        '.v389Bk.st-requested{border-color:#F59E0B;background:#FFFBEB}' +
        'html[data-theme="dark"] .v389Bk.st-requested{background:#2A2308;border-color:#B8860B}' +
        'html[data-theme="dark"] .v389Bk.st-approved{background:#052E16;border-color:#166534}' +
        '.v389BkTop{display:flex;align-items:center;gap:6px;margin:0 0 4px}' +
        '.v389BkTop b{flex:1;min-width:0;font-size:13px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v389St{flex:none;padding:2px 7px;border-radius:999px;background:#E5E7EB;color:#334155;font-size:9.5px;font-weight:900;white-space:nowrap}' +
        '.v389St.st-requested{background:#FEF3C7;color:#92400E}' +
        '.v389St.st-approved{background:#DCFCE7;color:#166534}' +
        '.v389St.st-counter_proposed{background:#DBEAFE;color:#1D4ED8}' +
        '.v389St.st-rejected,.v389St.st-cancelled{background:#FEE2E2;color:#991B1B}' +
        'html[data-theme="dark"] .v389St{background:#2A2F3A;color:#CBD5E1}' +
        'html[data-theme="dark"] .v389St.st-requested{background:#4A3506;color:#FDE68A}' +
        'html[data-theme="dark"] .v389St.st-approved{background:#052E16;color:#86EFAC}' +
        'html[data-theme="dark"] .v389St.st-counter_proposed{background:#172554;color:#93C5FD}' +
        '.v389BkLine{font-size:11.5px;font-weight:700;line-height:1.45;color:#475569;word-break:break-word}' +
        'html[data-theme="dark"] .v389BkLine{color:#BAC2CF}' +
        '.v389BkLine b{color:#111318;font-weight:900}' +
        'html[data-theme="dark"] .v389BkLine b{color:#F2F4F8}' +
        '.v389BkActs{display:flex;gap:5px;flex-wrap:wrap;margin:7px 0 0}' +
        '.v389Act{min-height:34px;padding:0 10px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:#fff;color:#111318;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v389Act{background:#242933;color:#F2F4F8;border-color:#3B4354}' +
        '.v389Act.appr{border-color:#16A34A;color:#166534;background:#F0FDF4}' +
        '.v389Act.rej{border-color:#DC2626;color:#991B1B;background:#FEF2F2}' +
        '.v389Act.msg{border-color:#2563EB;color:#1D4ED8;background:#EFF6FF}' +
        'html[data-theme="dark"] .v389Act.appr{background:#052E16;color:#86EFAC}' +
        'html[data-theme="dark"] .v389Act.rej{background:#3B0A0A;color:#FCA5A5}' +
        'html[data-theme="dark"] .v389Act.msg{background:#172554;color:#93C5FD}' +
        '.v389Act:active{transform:scale(.97)}' +
        '.v389Counter{display:flex;flex-direction:column;gap:5px;margin:8px 0 0;padding:8px;border-radius:11px;border:1.5px dashed rgba(128,128,128,.45)}' +
        '.v389Counter input{min-height:34px;padding:4px 8px;border-radius:9px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:700}' +
        '.v389Empty{padding:18px 8px;text-align:center;font-size:12px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v389Empty{color:#8C95A6}' +
        /* 달력 */
        '.v389Cal{margin:0 0 7px;padding:8px;border-radius:13px;border:1.5px solid rgba(128,128,128,.3);background:#FCFCFD}' +
        'html[data-theme="dark"] .v389Cal{background:#1C2028;border-color:#333D4E}' +
        '.v389CalGrid{display:grid;grid-template-columns:repeat(7,1fr);gap:3px}' +
        '.v389CalWd{text-align:center;font-size:10px;font-weight:900;color:#6B7280;padding:2px 0}' +
        '.v389CalDay{position:relative;min-height:40px;border-radius:10px;border:1.5px solid transparent;background:transparent;color:#111318;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;padding:2px 0}' +
        'html[data-theme="dark"] .v389CalDay{color:#F2F4F8}' +
        '.v389CalDay.other{opacity:.28}' +
        '.v389CalDay.today{border-color:#F59E0B}' +
        '.v389CalDay.sel{background:#FFD43B;color:#171200}' +
        '.v389CalDay.pend{background:#FFF0C2}' +
        'html[data-theme="dark"] .v389CalDay.pend{background:#3B3413;color:#FDE68A}' +
        '.v389CalDay.appr{background:#ECFDF5}' +
        'html[data-theme="dark"] .v389CalDay.appr{background:#052E16;color:#86EFAC}' +
        '.v389CalDay.sel{background:#FFD43B !important;color:#171200 !important}' +
        '.v389CalDot{display:inline-flex;align-items:center;justify-content:center;min-width:14px;height:14px;padding:0 3px;border-radius:999px;font-size:8.5px;font-weight:900;line-height:1}' +
        '.v389CalDot.pend{background:#F59E0B;color:#fff}' +
        '.v389CalDot.appr{background:#22C55E;color:#fff}' +
        '.v389CalLegend{display:flex;align-items:center;gap:8px;margin-top:6px;font-size:10px;font-weight:800;color:#6B7280}' +
        'html[data-theme="dark"] .v389CalLegend{color:#8C95A6}' +
        '.v389LgDot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:3px;vertical-align:-1px}' +
        /* 최소화 하단 알약 */
        '#v389Pill{position:fixed;left:50%;bottom:calc(120px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:100050;display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 14px;border-radius:999px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:12.5px;font-weight:900;box-shadow:0 6px 18px rgba(180,120,0,.38);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v389Pill[hidden]{display:none !important}' +
        '#v389Pill .v389Tbadge{background:#D92D20;color:#fff}' +
        /* 큰 알림창 */
        '#v389OwnerBanner{position:fixed;left:10px;right:10px;top:calc(10px + env(safe-area-inset-top,0px));z-index:100108;max-width:440px;margin:0 auto;display:flex;align-items:center;gap:10px;padding:13px 12px 13px 13px;border-radius:18px;border:2px solid #F59E0B;background:#FFFDF5;color:#111318;box-shadow:0 14px 40px rgba(15,23,42,.30);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;transform:translateY(-140%);opacity:0;pointer-events:none;transition:transform .26s cubic-bezier(.2,.8,.25,1),opacity .18s ease;box-sizing:border-box}' +
        'html[data-theme="dark"] #v389OwnerBanner{background:#1E2532;color:#F2F4F8;border-color:#F59E0B}' +
        '#v389OwnerBanner.on{transform:translateY(0);opacity:1;pointer-events:auto}' +
        '#v389OwnerBanner .v389BnIco{flex:none;width:42px;height:42px;border-radius:14px;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;display:flex;align-items:center;justify-content:center;font-size:19px;font-weight:900}' +
        '#v389OwnerBanner .v389BnMid{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '#v389OwnerBanner .v389BnTtl{font-size:14.5px;font-weight:900;line-height:1.25;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v389OwnerBanner .v389BnBody{font-size:12.5px;font-weight:800;line-height:1.35;color:#475569;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}' +
        'html[data-theme="dark"] #v389OwnerBanner .v389BnBody{color:#BAC2CF}' +
        '#v389OwnerBanner .v389BnOk{flex:none;min-height:40px;padding:0 13px;border-radius:12px;border:1.5px solid #171200;background:#FFD43B;color:#171200;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v389OwnerBanner .v389BnX{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.18);color:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        /* 2단계 확인 모달 */
        '#v389Confirm{position:fixed;inset:0;z-index:100220;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(8,10,16,.62);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v389Confirm[hidden]{display:none !important}' +
        '.v389CfCard{width:min(360px,100%);border-radius:20px;background:#fff;color:#111318;padding:18px 16px 14px;box-shadow:0 22px 60px rgba(0,0,0,.45);box-sizing:border-box}' +
        'html[data-theme="dark"] .v389CfCard{background:#1B1F28;color:#F2F4F8}' +
        '.v389CfTtl{display:block;font-size:17px;font-weight:900;line-height:1.3;margin:0 0 10px;word-break:keep-all}' +
        '.v389CfInfo{border-radius:13px;border:1.5px solid rgba(128,128,128,.3);padding:9px 10px;margin:0 0 9px;display:flex;flex-direction:column;gap:3px}' +
        '.v389CfInfo .v389CfRow{font-size:12.5px;font-weight:800;line-height:1.45;color:#475569;word-break:break-word}' +
        'html[data-theme="dark"] .v389CfInfo .v389CfRow{color:#BAC2CF}' +
        '.v389CfInfo .v389CfRow b{color:#111318;font-weight:900}' +
        'html[data-theme="dark"] .v389CfInfo .v389CfRow b{color:#F2F4F8}' +
        '.v389CfNote{font-size:11.5px;font-weight:800;line-height:1.45;color:#92400E;background:#FEF3C7;border-radius:10px;padding:7px 9px;margin:0 0 10px;word-break:keep-all}' +
        'html[data-theme="dark"] .v389CfNote{background:#3B3413;color:#FDE68A}' +
        '.v389CfNote.rej{color:#991B1B;background:#FEE2E2}' +
        'html[data-theme="dark"] .v389CfNote.rej{background:#3B0A0A;color:#FCA5A5}' +
        '.v389CfMsg{width:100%;min-height:58px;padding:8px 9px;border-radius:11px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:700;margin:0 0 10px;resize:vertical;box-sizing:border-box}' +
        '.v389CfBtns{display:flex;gap:8px}' +
        '.v389CfBtns button{flex:1 1 0;min-height:46px;border-radius:13px;border:1.5px solid rgba(128,128,128,.45);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v389CfBtns button.ok{background:linear-gradient(135deg,#FFD43B,#F59E0B);border-color:#171200;color:#2B1D00}' +
        '.v389CfBtns button.ok.rej{background:#DC2626;border-color:#DC2626;color:#fff}' +
        /* 오너 모드 탭/버튼 배지 */
        '.v389OwnerTabBadge{display:inline-flex;align-items:center;justify-content:center;min-width:17px;height:17px;padding:0 4px;margin-left:4px;border-radius:999px;background:#D92D20;color:#fff;font-size:9.5px;font-weight:900;line-height:1;vertical-align:1px}' +
        '.v389OwnerTabBadge:empty{display:none}' +
        /* 하단 예약 탭 배지 + PREMIUM 숨김 */
        '#ch3Tabs5 .ch3-tabAuto .ch3-tabprem{display:none !important}' +
        '#ch3Tabs5 .ch3-tabAuto .v389TabBadge{position:absolute;top:3px;left:calc(50% + 6px);min-width:17px;height:17px;padding:0 4px;border-radius:999px;background:#D92D20;color:#fff;font-size:10px;font-weight:900;display:inline-flex;align-items:center;justify-content:center;border:1.5px solid #fff;line-height:1}' +
        'html[data-theme="dark"] #ch3Tabs5 .ch3-tabAuto .v389TabBadge{border-color:#16191F}' +
        /* 채팅 탭 예약 대화 섹션 */
        '.v389Cbr{margin:0 0 10px;padding:8px 9px 4px;border-radius:16px;border:1.5px solid #E6C55C;background:#FFFBE8}' +
        'html[data-theme="dark"] .v389Cbr{background:#2A2308;border-color:#B8860B}' +
        '.v389CbrH{display:flex;align-items:center;justify-content:space-between;margin:0 2px 6px;font-size:12px;font-weight:900;color:#6E5C2A}' +
        'html[data-theme="dark"] .v389CbrH{color:#FDE68A}' +
        '.v389CbrRow{display:flex;align-items:center;gap:8px;width:100%;padding:8px 8px;margin:0 0 6px;border-radius:12px;border:1.5px solid rgba(128,128,128,.28);background:#fff;color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
        'html[data-theme="dark"] .v389CbrRow{background:#1C2028;border-color:#333D4E}' +
        '.v389CbrMid{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '.v389CbrMid b{font-size:12.5px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v389CbrMid small{font-size:11px;font-weight:700;color:#5B6472;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        'html[data-theme="dark"] .v389CbrMid small{color:#BAC2CF}' +
        '.v389CbrSt{flex:none;padding:2px 6px;border-radius:999px;background:#FFF0AE;color:#6E5C2A;font-size:9.5px;font-weight:900}' +
        'html[data-theme="dark"] .v389CbrSt{background:#3B3413;color:#FDE68A}' +
        /* v393 74번-6: 2색 배지 — 빨강(새 메시지/안 읽은 알림) · 파랑(예약받은 현황 접수·확정 대기) */
        '.v389OwnerTabBadge.v393Dual{min-width:0;width:auto;height:auto;padding:0;margin-left:5px;border-radius:0;background:transparent;color:inherit;gap:3px;vertical-align:0}' +
        '.v389OwnerTabBadge.v393Dual:empty{display:none}' +
        '.v389TabBadge.v393Dual{left:auto!important;right:1px!important;top:1px!important;min-width:0!important;width:auto!important;height:auto!important;padding:0!important;border-radius:0!important;background:transparent!important;border:0!important;gap:2px;line-height:1}' +
        '.v393BPill{display:inline-flex;align-items:center;justify-content:center;min-width:16px;height:16px;padding:0 4px;border-radius:999px;color:#fff;font-size:9.5px;font-weight:900;line-height:16px;text-align:center;box-sizing:border-box;border:1.5px solid #fff}' +
        '.v393BPill.red{background:#D92D20}' +
        '.v393BPill.blue{background:#2563EB}' +
        'html[data-theme="dark"] .v393BPill{border-color:#16191F}' +
        '#ch3Tabs5 .v393BPill{min-width:15px;height:15px;line-height:15px;font-size:9px;padding:0 3px}' +
        /* v393 74번-11: 채팅 탭 목록에 섞인 예약 대화방 행 */
        '#ch3App .v393BkRoomRow{padding:10px 12px 10px 12px}' +
        '#ch3App .v393BkRoomRow .ch3-av{width:46px;height:46px}' +
        '#ch3App .v393BkRoomRow .v393BkAvInit{font-size:17px;font-weight:900;color:#6E5C2A}' +
        '#ch3App .v393ChatChip{display:inline-flex;align-items:center;padding:1px 7px;border-radius:999px;font-size:10px;font-weight:900;line-height:1.4;white-space:nowrap}' +
        '#ch3App .v393ChatChip.approved{background:#DCFCE7;color:#166534}' +
        '#ch3App .v393ChatChip.rejected{background:#FEE2E2;color:#991B1B}' +
        'html[data-theme="dark"] #ch3App .v393ChatChip.approved{background:#052e16;color:#bbf7d0}' +
        'html[data-theme="dark"] #ch3App .v393ChatChip.rejected{background:#3b0a0a;color:#fecaca}' +
        '#ch3App .v393ChatChip.pending{background:#FEF3C7;color:#92400E}' +
        'html[data-theme="dark"] #ch3App .v393ChatChip.pending{background:#4A3506;color:#FDE68A}' +
        /* v415 ① 139번: BeeChat [가게] 탭 배지 — 예약 대화방·가게 문의 미읽음 전용 */
        '#ch3Tabs5 .v406TabShop .v415ShopTabBadge{position:absolute;top:3px;left:calc(50% + 8px);min-width:17px;height:17px;padding:0 4px;border-radius:999px;background:#D92D20;color:#fff;font-size:10px;font-weight:900;display:inline-flex;align-items:center;justify-content:center;border:1.5px solid #fff;line-height:1}' +
        '#ch3Tabs5 .v406TabShop .v415ShopTabBadge[hidden]{display:none !important}' +
        'html[data-theme="dark"] #ch3Tabs5 .v406TabShop .v415ShopTabBadge{border-color:#16191F}' +
        /* v415 ① 139번: 예약 현황 새 요청(전체 날짜) 안내·날짜 배지 */
        '.v415NewBar{display:flex;align-items:center;gap:6px;margin:0 0 6px;padding:7px 9px;border-radius:11px;background:#FEF3C7;border:1.5px solid #F59E0B;color:#78350F;font-size:11.5px;font-weight:900;line-height:1.35}' +
        'html[data-theme="dark"] .v415NewBar{background:#3B2A05;border-color:#D97706;color:#FDE68A}' +
        '.v415NewBar b{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v415NewBar button{flex:none;min-height:30px;padding:0 10px;border-radius:9px;border:1.5px solid #B45309;background:#FFD43B;color:#2B1D00;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v415BkDate{display:inline-flex;align-items:center;flex:none;padding:2px 7px;border-radius:999px;background:#2563EB;color:#FFFFFF;font-size:9.5px;font-weight:900;white-space:nowrap}' +
        '.v415BkDate.today{background:#64748B}' +
        '.v415BkDate.past{background:#94A3B8}' +
        '.v415BkBr{display:inline-flex;align-items:center;flex:none;padding:2px 7px;border-radius:999px;background:#E2E8F0;color:#334155;font-size:9.5px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] .v415BkBr{background:#334155;color:#E2E8F0}' +
        '.v415PendHead{display:flex;align-items:center;gap:6px;margin:2px 0 6px;font-size:11.5px;font-weight:900;color:#92400E}' +
        'html[data-theme="dark"] .v415PendHead{color:#FDE68A}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     윈도우 DOM
     ===================================================================== */
  function ensureWin() {
    if (el('v389Win')) return el('v389Win');
    injectCss();
    var w = document.createElement('div');
    w.id = 'v389Win'; w.hidden = true; w.setAttribute('role', 'dialog'); w.setAttribute('aria-label', '예약 현황');
    w.innerHTML =
      '<div class="v389Tbar" id="v389Tbar">' +
        '<span class="v389Tico" aria-hidden="true">▦</span>' +
        '<b class="v389Ttl">예약 현황</b>' +
        '<span class="v389Tbadge" id="v389WinBadge" hidden>0</span>' +
        '<span class="v389Tsp"></span>' +
        '<button type="button" class="v389Wb" id="v389MinBtn" data-v389="min" aria-label="최소화" title="최소화">—</button>' +
        '<button type="button" class="v389Wb" id="v389MaxBtn" data-v389="max" aria-label="최대화" title="최대화">□</button>' +
        '<button type="button" class="v389Wb v389WbX" id="v389CloseBtn" data-v389="close" aria-label="닫기" title="닫기">×</button>' +
      '</div>' +
      '<div class="v389Body" id="v389WinBody"></div>';
    (document.body || document.documentElement).appendChild(w);
    var tb = el('v389Tbar');
    tb.addEventListener('pointerdown', onTbarDown, false);
    tb.addEventListener('pointermove', onTbarMove, false);
    tb.addEventListener('pointerup', onTbarUp, false);
    tb.addEventListener('pointercancel', onTbarUp, false);
    /* 하단 접힌 알약 */
    if (!el('v389Pill')) {
      var p = document.createElement('div');
      p.id = 'v389Pill'; p.hidden = true; p.setAttribute('role', 'button'); p.setAttribute('tabindex', '0'); p.setAttribute('aria-label', '예약 현황 펼치기');
      p.innerHTML = '<span>예약 현황</span><span class="v389Tbadge" id="v389PillBadge" hidden>0</span>';
      p.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } restoreFromMin(); }, false);
      (document.body || document.documentElement).appendChild(p);
    }
    return w;
  }
  function onTbarDown(ev) {
    try {
      if (W.win === 'max') return;
      var tg = ev.target;
      if (tg && tg.closest && tg.closest('.v389Wb')) return;
      if (ev.button != null && ev.button !== 0) return;
      var r = el('v389Win').getBoundingClientRect();
      W.dragging = { x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, l: r.left, t: r.top };
      try { ev.currentTarget.setPointerCapture(ev.pointerId); } catch (e0) { }
      try { ev.preventDefault(); } catch (e1) { }
    } catch (e) { }
  }
  function onTbarMove(ev) {
    if (!W.dragging) return;
    try {
      var w = el('v389Win'); if (!w) return;
      var vw = window.innerWidth || 390, vh = window.innerHeight || 700;
      var ww = w.offsetWidth || W.size.w, wh = w.offsetHeight || W.size.h;
      var nl = W.dragging.l + ((Number(ev.clientX) || 0) - W.dragging.x);
      var nt = W.dragging.t + ((Number(ev.clientY) || 0) - W.dragging.y);
      var maxL = Math.max(0, vw - ww), maxT = Math.max(0, vh - 48);
      nl = Math.max(0, Math.min(maxL, nl)); nt = Math.max(0, Math.min(maxT, nt));
      W.pos = { left: Math.round(nl), top: Math.round(nt) };
      w.style.left = W.pos.left + 'px'; w.style.top = W.pos.top + 'px';
      try { ev.preventDefault(); } catch (e1) { }
    } catch (e) { }
  }
  function onTbarUp(ev) {
    if (!W.dragging) return;
    W.dragging = null;
    try { savePref(); } catch (e0) { }
  }
  /* v395 77번 후속: 내 가게 상세(#v393MineCta · [내 가게 관리] | [예약 현황 창])가 보이면
     이미 [예약 현황 창] 버튼이 있으므로 최소화 알약 #v389Pill 을 숨긴다(중복 방지) */
  function ownShopDetailActive() {
    try {
      var c = el('v393MineCta'); if (!c) return false;
      if (c.getClientRects && c.getClientRects().length === 0) return false;
      var app = el('ch3App'); if (app && app.hidden) return false;
      var st = (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null;
      if (st && (!st.open || st.view !== 'tabs' || st.tab !== 'autoreserve')) return false;
      return true;
    } catch (e) { return false; }
  }
  /* v410: 오너 모드 토글 (기본 OFF) — OFF 면 예약 현황 창·배지·오너 폴링을 쉬고 일반 여행자 화면으로 둔다 */
  function ownerModeOff410() { try { return !!(window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function' && !window.jb410OwnerMode.isOn()); } catch (e) { return false; } }
  function pillShouldShow() { return !!(W.owner && !ownerModeOff410() && W.win === 'min') && !ownShopDetailActive(); }
  function refreshPill() {
    var p = el('v389Pill'); if (!p) return;
    p.hidden = !pillShouldShow();
    try { if (pillShouldShow()) p.classList.remove('v395PillHide'); else p.classList.add('v395PillHide'); } catch (e0) { }
  }
  function applyWinLayout() {
    var w = ensureWin(); if (!w) return;
    var pill = el('v389Pill');
    var open = W.owner && !ownerModeOff410() && (W.win === 'open' || W.win === 'max');
    w.hidden = !open;
    if (pill) { pill.hidden = !pillShouldShow(); try { if (pillShouldShow()) pill.classList.remove('v395PillHide'); else pill.classList.add('v395PillHide'); } catch (eP) { } }
    if (!open) return;
    var vw = window.innerWidth || 390, vh = window.innerHeight || 700;
    if (W.win === 'max') {
      w.classList.add('v389Max');
      w.style.left = ''; w.style.top = ''; w.style.width = ''; w.style.height = '';
      var mb = el('v389MaxBtn'); if (mb) { mb.textContent = '❐'; mb.setAttribute('aria-label', '이전 크기로'); mb.title = '이전 크기로'; }
    } else {
      w.classList.remove('v389Max');
      var ww = Math.min(W.size.w, Math.max(240, vw - 16));
      var hh = Math.min(W.size.h, Math.max(260, vh - 130));
      var maxL = Math.max(0, vw - ww), maxT = Math.max(0, vh - 48);
      if (W.pos.left > maxL) W.pos.left = maxL;
      if (W.pos.left < 0) W.pos.left = 0;
      if (W.pos.top > maxT) W.pos.top = maxT;
      if (W.pos.top < 0) W.pos.top = 0;
      w.style.left = W.pos.left + 'px';
      w.style.top = W.pos.top + 'px';
      w.style.width = ww + 'px';
      w.style.height = hh + 'px';
      var mb2 = el('v389MaxBtn'); if (mb2) { mb2.textContent = '□'; mb2.setAttribute('aria-label', '최대화'); mb2.title = '최대화'; }
    }
  }

  /* =====================================================================
     데이터
     ===================================================================== */
  function shopSections() {
    var ss = [];
    try {
      var j = JB(); var O = j && j.owner && j.owner.state ? j.owner.state() : null;
      if (W.shop && Array.isArray(W.shop.sections) && W.shop.sections.length) ss = W.shop.sections;
      else if (O && O.form && Array.isArray(O.form.sections) && O.form.sections.length) ss = O.form.sections;
      else if (O && O.shop && Array.isArray(O.shop.sections)) ss = O.shop.sections;
    } catch (e) { }
    return ss;
  }
  function firstSectionId() {
    var ss = shopSections();
    for (var i = 0; i < ss.length; i++) if (ss[i] && ss[i].enabled !== false && ss[i].id) return String(ss[i].id);
    return (ss[0] && ss[0].id) ? String(ss[0].id) : '';
  }
  function monthRange(monthStr) { /* 'YYYY-MM-01' → ['YYYY-MM-01','YYYY-MM-last'] */
    var d = parseYmd(monthStr); var y = d.getFullYear(), m = d.getMonth();
    var last = new Date(y, m + 1, 0).getDate();
    return [y + '-' + pad2(m + 1) + '-01', y + '-' + pad2(m + 1) + '-' + pad2(last)];
  }
  function ownerShopsArr() {
    try { var j = JB(); var O = j && j.owner && j.owner.state ? j.owner.state() : null; var arr = (O && Array.isArray(O.shops)) ? O.shops : [];
      /* v438 P0: 서버 응답 순서와 무관하게 고정 순서(1호점·2호점·3호점) — 첫 등장 순서 · createdAt 오름차순 */
      if (arr.length && typeof window.jb438SortShops === 'function') arr = window.jb438SortShops(arr);
      return arr; } catch (e) { return []; }
  }
  /* v438 P0: 현재 선택된 지점을 고정 순서 목록에서 shopId 로만 찾는다 */
  function selectedOwnerShop() {
    try { var arr = ownerShopsArr(); var sid = String(W.shopFilter || W.shopId || ''); if (sid) { for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || arr[i]._draftId || '') === sid) return arr[i]; } } catch (e0) { }
    try { var j = JB(); var O = j && j.owner && j.owner.state ? j.owner.state() : null; if (O && O.shop) return O.shop; } catch (e1) { }
    var a = ownerShopsArr(); return a[0] || null;
  }
  /* v401 56번: 직원 계정에서 예약 응대(bookings) 권한이 꺼져 있으면 예약 현황·예약 대화는 열지 않는다 (요청도 보내지 않음) */
  function bookingsBlocked401() { try { return !!(window.jb401Staff && typeof window.jb401Staff.blocked === 'function' && window.jb401Staff.blocked('bookings')); } catch (e) { return false; } }
  function shopObj415(sid) { var arr = ownerShopsArr(); for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || '') === String(sid)) return arr[i]; return null; }
  function shopScoped415(list) {
    var f = String(W.shopFilter || ''); var L = list || [];
    if (!f) return L;
    var out = [];
    for (var i = 0; i < L.length; i++) { var b = L[i]; if (!b) continue; if (String(shopIdOfBooking415(b) || '') === f) out.push(b); }
    return out;
  }
  function fetchBookingsItems(done) {
    var a = api(); if (!a || !isLive() || bookingsBlocked401()) { done([]); return; }
    /* v415 ① 139번: 지점별 배지·목록 정확 귀속 — 오너 가게가 여러 곳이면 선택한 지점과 무관하게 모든 지점의 예약을 받아
       각 예약을 올바른 shopId 로 정규화해 둔다(배지·전체/새 요청·가게 탭 동기화의 기반) */
    var arr = ownerShopsArr(); var ids = [];
    for (var i = 0; i < arr.length; i++) { var s0 = arr[i] || {}; var id0 = String(s0.shopId || ''); if (id0 && ids.indexOf(id0) < 0) ids.push(id0); }
    if (!ids.length && W.shopId) ids.push(String(W.shopId));
    if (!ids.length) { done([]); return; }
    if (ids.length === 1) {
      a.ownerBookings(ids[0], { status: 'all', limit: 100 }).then(function (r) {
        done((r && r.ok && Array.isArray(r.items)) ? r.items : []);
      }, function () { done([]); });
      return;
    }
    var lists = [], left = ids.length;
    function fin() {
      left--; if (left > 0) return;
      var out = [], seen = {};
      for (var i = 0; i < lists.length; i++) {
        var L = lists[i] || [];
        for (var j = 0; j < L.length; j++) {
          var b = L[j] || {}; var bid = String(b.bookingId || '');
          if (bid && seen[bid]) continue;
          if (bid) seen[bid] = 1;
          out.push(b);
        }
      }
      out.sort(function (x, y) { return (Number(y.createdAt) || 0) - (Number(x.createdAt) || 0); });
      done(out);
    }
    for (var si = 0; si < ids.length; si++) {
      (function (sid) {
        var sh = shopObj415(sid);
        a.ownerBookings(sid, { status: 'all', limit: 100 }).then(function (r) {
          var its = (r && r.ok && Array.isArray(r.items)) ? r.items : [];
          for (var k = 0; k < its.length; k++) {
            var b = its[k] || {};
            var nmSid = shopIdByName415(b.shopName);
            if (!b.shopId || (nmSid && nmSid !== String(b.shopId))) b.shopId = nmSid || String(b.shopId || sid);
            if (!b.shopName) b.shopName = String((sh && sh.name) || '');
          }
          lists.push(its); fin();
        }, function () { lists.push([]); fin(); });
      })(ids[si]);
    }
  }
  function loadBookings(cb, silent) {
    var a = api(); if (!a || !isLive() || !W.shopId) { if (cb) cb(false); return; }
    fetchBookingsItems(function (items) {
      W.bookings = normalizeBookings415(items || []); W.bookingsAt = Date.now();
      processBookings(W.bookings, !silent);
      syncBadges();
      renderWin();
      announceSync415();
      if (cb) cb(true);
    });
  }
  /* v415 ① 139번: 지점별 배지 귀속 — 예약의 shopName 이 오너 가게 이름과 정확히 하나로 일치하면 그 가게로 귀속(서버 shopId 가 어긴 경우 보정)
     · 이름 불일치/중복이면 서버 shopId → 없으면 '' (다른 가게로 절대 둔갑하지 않게) */
  function shopIdByName415(name) {
    var nm = String(name || '').replace(/^\s+|\s+$/g, ''); if (!nm) return '';
    var arr = ownerShopsArr(); var hit = '', cnt = 0;
    for (var i = 0; i < arr.length; i++) {
      var s = arr[i] || {}; var sn = String(s.name || '').replace(/^\s+|\s+$/g, '');
      if (sn && sn === nm && s.shopId) { hit = String(s.shopId); cnt++; }
    }
    return cnt === 1 ? hit : '';
  }
  function shopIdOfBooking415(b) {
    if (!b) return '';
    var byName = shopIdByName415(b.shopName);
    if (byName) return byName;
    var sid = String(b.shopId || (b.shop && b.shop.shopId) || '');
    if (sid) return sid;
    var rid = String(b.roomId || '');
    if (rid && W.msgUnseen && W.msgUnseen[rid] && W.msgUnseen[rid].shopId) return String(W.msgUnseen[rid].shopId);
    return '';
  }
  function normalizeBookings415(items) {
    items = items || [];
    for (var i = 0; i < items.length; i++) {
      var b = items[i]; if (!b) continue;
      var sid = shopIdOfBooking415(b);
      if (sid) b.shopId = sid;
    }
    return items;
  }
  /* v415 ① 139번: 예약 목록이 바뀌면 BeeChat [가게] 탭 등 다른 창도 즉시 다시 그리게 알림 */
  var syncBurst415 = { at: 0, timer: 0 };
  function announceSync415() {
    try {
      var now = Date.now();
      if (now - syncBurst415.at < 60) { if (!syncBurst415.timer) syncBurst415.timer = setTimeout(function () { syncBurst415.timer = 0; announceSync415(); }, 70); return; }
      syncBurst415.at = now;
      var ev = null;
      try { ev = new CustomEvent('jb415sync', { detail: { at: now } }); } catch (e0) { ev = document.createEvent('CustomEvent'); ev.initCustomEvent('jb415sync', true, false, { at: now }); }
      document.dispatchEvent(ev);
    } catch (e1) { }
  }
  /* v394 P1-6: 예약 현황 창 시간대 칩·잔여 자리는 이 가게의 모든 섹션(마사지·스파·네일…)을 합산한다 */
  function shopSectionIds() {
    var ss = shopSections(); var out = [];
    for (var i = 0; i < ss.length; i++) { if (ss[i] && ss[i].enabled !== false && ss[i].id) out.push(String(ss[i].id)); }
    if (!out.length) { var f = firstSectionId(); if (f) out.push(f); }
    return out;
  }
  function mergeSectionDays(dayLists) {
    var merged = {};   /* date -> { time -> { capacity, reserved, remaining, open, full, any } } */
    for (var li = 0; li < dayLists.length; li++) {
      var days = dayLists[li] || [];
      for (var di = 0; di < days.length; di++) {
        var d = days[di] || {}; var date = String(d.date || ''); if (!date) continue;
        if (!merged[date]) merged[date] = {};
        var slots = d.slots || [];
        for (var si = 0; si < slots.length; si++) {
          var sl = slots[si] || {}; var t = String(sl.time || ''); if (!validTime(t)) continue;
          var m = merged[date][t] || (merged[date][t] = { time: t, capacity: 0, reserved: 0, remaining: 0, anyOpen: false, anyFull: false });
          var cap = Number(sl.capacity) || 0, res = Number(sl.reserved) || 0;
          var open = sl.open !== false, full = !!sl.full;
          var rem = (sl.remaining != null) ? Number(sl.remaining) : Math.max(0, cap - res);
          m.capacity += cap; m.reserved += res;
          if (open && !full) { m.anyOpen = true; m.remaining += Math.max(0, rem); }
          if (full) m.anyFull = true;
        }
      }
    }
    var out = {};
    for (var date2 in merged) {
      if (!Object.prototype.hasOwnProperty.call(merged, date2)) continue;
      var times = [], tm = merged[date2];
      for (var tt in tm) if (Object.prototype.hasOwnProperty.call(tm, tt)) times.push(tt);
      times.sort();
      var arr = [];
      for (var ti = 0; ti < times.length; ti++) {
        var x = tm[times[ti]];
        var openAll = x.anyOpen;
        arr.push({ time: x.time, capacity: x.capacity, reserved: x.reserved, remaining: x.remaining, open: openAll, full: (!x.anyOpen && x.anyFull) });
      }
      out[date2] = arr;
    }
    return out;
  }
  function loadSchedule(dateStr, force, cb) {
    var a = api(); if (!a || !isLive() || !W.shopId) { if (cb) cb(false); return; }
    var month = String(dateStr || W.dateSel).slice(0, 7) + '-01';
    var secIds = shopSectionIds(); if (!secIds.length) { if (cb) cb(false); return; }
    var key = W.shopId + '|' + secIds.join(',') + '|' + month;
    if (!force && W.schedKey === key && (Date.now() - W.schedAt) < 45000) { if (cb) cb(true); return; }
    var rg = monthRange(month);
    var lists = [], left = secIds.length, okAny = false;
    function fin() {
      left--;
      if (left > 0) return;
      if (okAny) {
        var merged = mergeSectionDays(lists);
        /* 이번 달 응답으로 해당 월 날짜를 통째로 갱신(섹션 응답이 비어 있던 날짜도 지운다) */
        for (var dk in W.days) { if (Object.prototype.hasOwnProperty.call(W.days, dk) && dk.slice(0, 7) === month.slice(0, 7)) delete W.days[dk]; }
        for (var d2 in merged) if (Object.prototype.hasOwnProperty.call(merged, d2)) W.days[d2] = merged[d2];
        W.schedKey = key; W.schedAt = Date.now();
        renderWin();
      }
      if (cb) cb(okAny);
    }
    for (var i = 0; i < secIds.length; i++) {
      (function (sid) {
        a.getSchedule(W.shopId, sid, rg[0], rg[1]).then(function (r) {
          if (r && r.ok && Array.isArray(r.days)) { okAny = true; lists.push(r.days); } else lists.push([]);
          fin();
        }, function () { lists.push([]); fin(); });
      })(secIds[i]);
    }
  }
  function refreshAll(force) {
    loadBookings(null, true);
    loadSchedule(W.dateSel, !!force);
    loadMineRooms(true);
  }

  /* ---- 폴링(diff) → 새 예약/새 메시지 알림 ---- */
  function bookingName(b) { return (b && b.userCard && (b.userCard.name || b.userCard.nickname)) || (b && b.userName) || '손님'; }
  function t398(t) { try { if (typeof window.v398TimeText === 'function') return window.v398TimeText(t); } catch (e398t) { } return String(t == null ? '' : t); }
  function cancelKind398(txt, isSys) {
    var t = String(txt || '');
    if (/취소\s*불가\s*시간|취소\s*불가\s*메시지|cancel_blocked/i.test(t)) return 'cancel_blocked';
    if (isSys && /취소\s*요청/.test(t)) return 'cancel_request';
    if (!isSys && /취소\s*요청|예약\s*취소|취소\s*할게|취소\s*하고\s*싶|취소\s*해\s*주|취소\s*부탁/.test(t)) return 'cancel_request';
    return '';
  }
  /* v396 81번: 시스템 안내(role:'system') 수신 대상 구분 — audience 우선, 기존(v79) 데이터는 문구 패턴 폴백.
     · 유저용: "취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다."
     · 사장님용: "취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요." */
  function sysAudienceOf(m) {
    var a = String((m && m.audience) || '').toLowerCase();
    if (a === 'user' || a === 'owner' || a === 'both') return a;
    var txt = String((m && m.text) || '');
    /* 유저 문구를 먼저 판별(옛 v79 통합 문구는 유저·사장님 표현을 함께 담아 유저에게 보여야 함) */
    if (/취소할\s*수\s*없습니다|취소\s*가능\s*시간이\s*지나|예약\s*노쇼\s*시\s*불이익|취소·환불이\s*불가한\s*예약|예약이\s*확정|확정\s*카드가\s*발송/.test(txt)) return 'user';
    if (/사장님|고객\s*노쇼|노쇼를\s*대비|취소\s*요청이\s*들어왔|취소\s*불가\s*메시지가\s*발송/.test(txt)) return 'owner';
    return 'both';
  }
  function sysVisibleFor(m, role) { var a = sysAudienceOf(m); return a === 'both' || String(role || '') === a; }
  function processBookings(items, allowAlert) {
    items = items || [];
    if (!W.seen.seeded) {
      for (var i = 0; i < items.length; i++) W.seen.ids[String(items[i].bookingId)] = 1;
      W.seen.seeded = true; saveSeen();
      return;
    }
    var fresh = [];
    for (var j = 0; j < items.length; j++) {
      var b = items[j]; var id = String(b.bookingId || ''); if (!id) continue;
      if (!W.seen.ids[id]) {
        W.seen.ids[id] = 1;
        if (b.status === 'requested' || b.status === 'counter_proposed') fresh.push(b);
      }
    }
    if (fresh.length) {
      saveSeen();
      if (allowAlert) {
        fresh.sort(function (x, y) { return (Number(y.createdAt) || 0) - (Number(x.createdAt) || 0); });
        var top = fresh[0];
        var body = bookingName(top) + ' 님이 예약을 요청했어요 · ' + String(top.date || '') + ' ' + t398(top.time) + ' · ' + String(top.partySize || 1) + '명' + (top.sectionName ? ' · ' + top.sectionName : '');
        alertOwner('새 예약 요청 · ' + (top.shopName || (W.shop && W.shop.name) || '내 가게'), body, { roomId: top.roomId || '', bookingId: top.bookingId || '', kind: 'booking', shopName: String(top.shopName || (W.shop && W.shop.name) || ''), shopId: String(top.shopId || ''), evtId: 'bk:' + String(top.bookingId || '') });
      }
    }
    pollRoomMessages(items, allowAlert);
  }
  function pollRoomMessages(items, allowAlert) {
    if (!allowAlert || !isLive()) return;
    var a = api(); if (!a) return;
    var cands = [];
    for (var i = 0; i < items.length; i++) {
      var b = items[i]; if (!b || !b.roomId) continue;
      if (['requested', 'counter_proposed', 'approved'].indexOf(b.status) < 0) continue;
      cands.push(b);
    }
    cands.sort(function (x, y) { return (Number(y.updatedAt) || Number(y.createdAt) || 0) - (Number(x.updatedAt) || Number(x.createdAt) || 0); });
    cands = cands.slice(0, 8);
    var seq = 0;
    function next() {
      if (seq >= cands.length) { syncBadges(); announceSync415(); return; }
      var b = cands[seq++];
      var rid = String(b.roomId);
      a.roomMessages(rid).then(function (r) {
        try {
          if (r && r.ok && Array.isArray(r.messages)) {
            var sidMsg415 = shopIdByName415(r.shopName) || String(r.shopId || (r.booking && r.booking.shopId) || '') || shopIdOfBooking415(b);
            if (sidMsg415 && b && String(b.shopId || '') !== String(sidMsg415)) b.shopId = sidMsg415;
            var lastSeq = 0, lastTxt = '', lastAnyTxt = '', lastAnyAt = 0, lastKind398 = '', lastRemind417 = false;
            for (var k = 0; k < r.messages.length; k++) {
              var m = r.messages[k] || {};
              var ty = String(m.type || 'text');
              /* v396 81번: role:'system' 안내도 오너에게 해당하는 audience(owner/both)만 집계해 배지·상단 팝업을 울린다 */
              var isSysMsg = (String(m.role || '') === 'system' || ty === 'notice' || ty === 'system');
              if (String(m.role || '') !== 'user' && !isSysMsg) continue;
              if (isSysMsg && !sysVisibleFor(m, 'owner')) continue;
              if (ty === 'user_card' || ty === 'booking_request' || ty === 'booking_confirm' || ty === 'booking_suggest' || ty === 'booking_cancel' || ty === 'booking_reject' || ty === 'booking_complete') continue;
              if ((ty === 'text' || isSysMsg) && m.text) { lastAnyTxt = String(m.text); lastAnyAt = Number(m.at) || 0; }
              var sq = Number(m.seq) || 0;
              if (sq >= lastSeq) { lastSeq = sq; lastTxt = String(m.text || ''); lastKind398 = cancelKind398(m.text, isSysMsg); lastRemind417 = (isSysMsg && ty === 'booking_hold_reminder'); }
            }
            if (lastAnyTxt) W.msgLast[rid] = { text: lastAnyTxt, at: lastAnyAt || (Number(b.updatedAt) || Date.now()) };
            var prev = W.seen.rooms[rid];
            if (prev == null) { W.seen.rooms[rid] = lastSeq; saveSeen(); }
            else if (lastSeq > prev) {
              W.seen.rooms[rid] = lastSeq; saveSeen();
              var oRoom = ''; try { oRoom = String((window.jb381 && window.jb381.room && window.jb381.room.state && window.jb381.room.state().roomId) || ''); } catch (eR0) { }
              var rmEl = el('v381RoomModal'); var viewing = !!(rmEl && !rmEl.hidden && oRoom === rid);
              if (!viewing) {
                W.msgUnseen[rid] = { bookingId: b.bookingId || '', name: bookingName(b), text: String(lastTxt || '').slice(0, 80), at: Date.now(), shopId: String(sidMsg415 || b.shopId || '') };
                if (lastRemind417) {
                  /* v417 ⑥: 20분 마감 알림 — [확인] 누르기 전까지 고정 표시 · BeeChat 칸 안쪽 상단 */
                  alertOwner('예약 요청 응답 마감 5분 전이에요', lastTxt || '예약 요청에 20분 안에 응답하지 않으면 자동 취소돼요. 5분 남았어요.', { roomId: rid, bookingId: b.bookingId || '', kind: 'hold_reminder', shopName: String(r.shopName || b.shopName || (W.shop && W.shop.name) || ''), shopId: String(sidMsg415 || b.shopId || ''), evtId: 'msg:' + rid + ':' + String(lastSeq) });
                } else alertOwner(bookingName(b) + ' 님의 새 메시지', lastTxt || '새 메시지가 도착했어요', { roomId: rid, bookingId: b.bookingId || '', kind: lastKind398 || 'message', shopName: String(r.shopName || b.shopName || (W.shop && W.shop.name) || ''), shopId: String(sidMsg415 || b.shopId || ''), evtId: 'msg:' + rid + ':' + String(lastSeq) });
              }
            }
          }
        } catch (e0) { }
        next();
      }, function () { next(); });
    }
    next();
  }
  function pollNow() {
    if (W.pollBusy) return;
    if (!W.owner || !W.shopId || !isLive() || bookingsBlocked401()) return;
    if (document.hidden) return;
    W.pollBusy = true; W.pollAt = Date.now();
    fetchBookingsItems(function (items) {
      W.pollBusy = false;
      W.bookings = normalizeBookings415(items || []); W.bookingsAt = Date.now();
      processBookings(W.bookings, true);
      syncBadges();
      renderWinIfChanged();
      announceSync415();
    });
  }

  /* =====================================================================
     알림 (소리·진동·큰 배너)
     ===================================================================== */
  /* v398 96번: 부드러운 기본 차임음 — 중음대의 따뜻한 2음(523Hz → 659Hz) · 어택 0.02s · 긴 페이드아웃 0.35s · gain 0.045 */
  function chime() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
      var ctx = new AC();
      if (ctx.state === 'suspended' && ctx.resume) { try { ctx.resume(); } catch (eS) { } }
      var t0 = ctx.currentTime + 0.01;
      function tone(f, st, dur) {
        var o = ctx.createOscillator(), g = ctx.createGain();
        o.type = 'sine';
        try { o.frequency.setValueAtTime(f, t0 + st); } catch (eF) { o.frequency.value = f; }
        try {
          g.gain.setValueAtTime(0.0001, t0 + st);
          g.gain.linearRampToValueAtTime(0.045, t0 + st + 0.02);
          g.gain.exponentialRampToValueAtTime(0.0001, t0 + st + dur);
        } catch (eG) { g.gain.value = 0.045; }
        o.connect(g); g.connect(ctx.destination);
        o.start(t0 + st); o.stop(t0 + st + dur + 0.03);
      }
      tone(523.25, 0, 0.35); tone(659.25, 0.16, 0.38);
      setTimeout(function () { try { ctx.close(); } catch (eC) { } }, 1000);
      return true;
    } catch (e) { return false; }
  }
  function vibrateAlert() {
    var ok = false;
    try { if (navigator.vibrate && navigator.vibrate([140, 70, 140])) ok = true; } catch (e0) { }
    try { var B = window.AndroidBridge; if (B && typeof B.hapticFeedback === 'function') { B.hapticFeedback('long'); ok = true; } } catch (e1) { }
    return ok;
  }
  function ensureBanner() {
    var b = el('v389OwnerBanner'); if (b) return b;
    b = document.createElement('div'); b.id = 'v389OwnerBanner'; b.hidden = true; b.setAttribute('role', 'alert');
    b.innerHTML = '<span class="v389BnIco" aria-hidden="true">▦</span>' +
      '<div class="v389BnMid"><b class="v389BnTtl" id="v389BnTtl"></b><span class="v389BnBody" id="v389BnBody"></span></div>' +
      '<button type="button" class="v389BnOk" id="v389BnOk" data-v389="bnok">확인</button>' +
      '<button type="button" class="v389BnX" id="v389BnX" data-v389="bnx" aria-label="닫기">×</button>';
    (document.body || document.documentElement).appendChild(b);
    b.addEventListener('click', function (ev) {
      try {
        var tg = ev.target;
        if (tg && tg.closest && tg.closest('#v389BnX')) { hideBanner(); return; }
        if ((tg && tg.closest && tg.closest('#v389BnOk')) || (tg && tg.closest && tg.closest('.v389BnMid'))) { confirmBanner(); }
      } catch (e0) { }
    }, false);
    return b;
  }
  /* v417 ⑥: 20분 마감 알림 고정 — [확인] 누르기 전까지 자동으로 닫히지 않고 BeeChat 칸 안쪽 상단에 뜬다 */
  function positionHoldBanner417() {
    var b = el('v389OwnerBanner'); if (!b || b.hidden) return;
    if (!(W.bannerCtx && W.bannerCtx.kind === 'hold_reminder')) return;
    try {
      var app = el('ch3App');
      var r = (app && !app.hidden) ? app.getBoundingClientRect() : null;
      if (r && r.width > 120 && r.height > 80) {
        var pad = 8;
        b.style.setProperty('--v417BL', Math.round(r.left + pad) + 'px');
        b.style.setProperty('--v417BT', Math.round(r.top + pad) + 'px');
        b.style.setProperty('--v417BW', Math.round(r.width - pad * 2) + 'px');
      } else {
        b.style.removeProperty('--v417BL'); b.style.removeProperty('--v417BT'); b.style.removeProperty('--v417BW');
      }
    } catch (e) { }
  }
  function showBanner(title, body, ctx) {
    try {
      if (!W.owner) return false;
      var b = ensureBanner();
      setText(el('v389BnTtl'), title || '예약 현황');
      setText(el('v389BnBody'), body || '');
      W.bannerCtx = ctx || {};
      b.hidden = false;
      var sticky = (String((ctx && ctx.kind) || '') === 'hold_reminder');
      try { if (sticky) b.classList.add('v417Hold'); else b.classList.remove('v417Hold'); } catch (eSt) { }
      try { if (!sticky) { b.style.removeProperty('--v417BL'); b.style.removeProperty('--v417BT'); b.style.removeProperty('--v417BW'); } } catch (eCl) { }
      try { void b.offsetHeight; } catch (e0) { }
      try { b.classList.add('on'); } catch (e1) { }
      if (W.bannerTimer) { try { clearTimeout(W.bannerTimer); } catch (e2) { } W.bannerTimer = 0; }
      /* v426 158: 오너 알림 배너 4종(booking·cancel_request·cancel_blocked·inquiry) 모두 자동으로 사라지지 않는다 — 오너가 [확인]·[×] 를 눌러야 닫힌다 (새 알림이 오면 내용만 최신으로 교체) */
      W.bannerTimer = 0;
      W._bannerOpen = true;
      if (sticky) positionHoldBanner417();
      return true;
    } catch (e) { return false; }
  }
  function hideBanner() {
    if (W.bannerTimer) { try { clearTimeout(W.bannerTimer); } catch (e0) { } W.bannerTimer = 0; }
    var b = el('v389OwnerBanner');
    if (b) { try { b.classList.remove('on'); } catch (e1) { } try { b.hidden = true; } catch (e2) { } try { b.classList.remove('v417Hold'); } catch (e3) { } }
    W._bannerOpen = false;
  }
  function confirmBanner() {
    var c = W.bannerCtx || {};
    hideBanner();
    try {
      if (c.roomId) {
        try { var p4o = window.jb400OwnerPip; if (p4o && typeof p4o.openChat === 'function' && p4o.openChat(String(c.roomId))) return; } catch (eP4o) { }
        var j = JB();
        if (j && j.room && typeof j.room.open === 'function') { j.room.open(String(c.roomId)); return; }
      }
    } catch (e0) { }
    openFull();
  }
  /* v398 96번 → v408: 오너 알림 음성 안내 — 부드러운 차임 직후 기기 TTS로 한 줄 읽어 주기
     · v408 가게 전용 알림 음성 4종 고정 멘트(가게 이름 포함) · 하단 바 [읽어주기] 기본 ON 일 때만 재생
     · 채팅 메시지 본문은 읽지 않는다(카운터 프라이버시) — 문의 / 예약 / 취소 요청 / 취소 불가 4종만
     · B 목소리 ko-kr-storyteller-9 (차분한 여성 톤) — 브리지 speakVoice 가 있으면 그 목소리, 웹은 여성 한국어 음성 + 낮은 톤 */
  var OWNER_VOICE_B = 'ko-kr-storyteller-9';
  var OWNER_SPEECH_398 = { booking: 1, cancel_request: 1, cancel_blocked: 1, inquiry: 1, hold_reminder: 1 };
  /* v415 ④: 시안 B 목소리(ko-kr-storyteller-9) 고정 멘트 4종 mp3 — modules/alerts/ (+ android assets 미러)
     · [읽어주기] ON 일 때만 재생 · 같은 이벤트 ID 는 한 번만(중복 재생 방지) · Audio 실패/차단 시 기존 TTS 브리지로 안전 폴백 */
  var OWNER_ALERT_MP3 = {
    inquiry: 'modules/alerts/alert-inquiry.mp3',
    booking: 'modules/alerts/alert-booking.mp3',
    cancel_request: 'modules/alerts/alert-cancel_request.mp3',
    cancel_blocked: 'modules/alerts/alert-cancel_blocked.mp3'
  };
  var OWNER_ALERT_PHRASE_415 = {
    inquiry: '새 문의가 도착했어요.',
    booking: '새 예약 요청이 들어왔어요.',
    cancel_request: '예약 취소 요청이 들어왔어요.',
    cancel_blocked: '취소 불가 안내가 발송됐어요.'
  };
  function audioLog415(kind, url, ok, why, evtId) {
    W.alertAudioLog = W.alertAudioLog || [];
    W.alertAudioLog.push({ kind: String(kind || ''), url: String(url || ''), ok: !!ok, why: String(why || ''), evtId: String(evtId || ''), at: Date.now() });
    if (W.alertAudioLog.length > 30) W.alertAudioLog.shift();
    try { window.__v415AlertAudioLog = W.alertAudioLog; } catch (e0) { }
  }
  function stopAlertAudio415() {
    try { var el0 = W.alertAudio && W.alertAudio.el; if (el0 && typeof el0.pause === 'function') el0.pause(); } catch (e0) { }
  }
  function alertMp3Url415(kind) { return OWNER_ALERT_MP3[String(kind || '')] || ''; }
  /* Audio 재생 — 성공(true) 이면 그대로, 실패(오류·차단) 시 speakOwnerTTS398 로 폴백 */
  function playAlertMp3_415(kind, ctx, evtId) {
    var k = String(kind || '');
    var url = alertMp3Url415(k); if (!url) return false;
    try {
      var A = window.Audio; if (typeof A !== 'function') return false;
      try { stopAlertAudio415(); } catch (eS) { }
      var au = new A(url);
      try { au.preload = 'auto'; } catch (eP) { }
      try { au.volume = 1; } catch (eV) { }
      W.alertAudio = W.alertAudio || {};
      W.alertAudio.el = au; W.alertAudio.kind = k; W.alertAudio.at = Date.now(); W.alertAudio.evt = String(evtId || '');
      var settled = false;
      function fail(reason) {
        if (settled) return; settled = true;
        audioLog415(k, url, false, String(reason || 'audio_fail'), evtId);
        try { speakOwnerTTS398(k, ctx, evtId); } catch (eF) { }
      }
      try {
        if (au.addEventListener) {
          au.addEventListener('error', function () { fail('audio_error'); }, false);
          au.addEventListener('ended', function () { try { if (typeof au.pause === 'function') au.pause(); } catch (eE0) { } }, false);
        }
      } catch (eL) { }
      var p = null;
      try { p = au.play(); } catch (eCall) { audioLog415(k, url, false, 'audio_throw', evtId); return false; }
      if (p && typeof p.then === 'function') {
        p.then(function () {
          if (settled) return; settled = true;
          audioLog415(k, url, true, 'audio_mp3', evtId);
        }, function (err) {
          var nm = (err && err.name) ? String(err.name) : 'reject';
          fail('audio_blocked_' + nm);
        });
        return true;
      }
      settled = true; audioLog415(k, url, true, 'audio_mp3', evtId);
      return true;
    } catch (e) { return false; }
  }
  /* TTS 폴백 — AndroidBridge.speakVoice → AndroidBridge.speak → 웹 speechSynthesis */
  function speakOwnerTTS398(kind, ctx, evtId) {
    try {
      var text = ownerSpeechText408(kind, ctx); if (!text) return false;
      var done = false, why = '';
      var lcode = (String(kind || '') === 'hold_reminder') ? uiLang423v389() : 'ko';
      var langTag = OWNER_TTS_LANG_423[lcode] || 'ko-KR';
      try {
        var B = window.AndroidBridge;
        if (lcode === 'ko' && B && typeof B.speakVoice === 'function') {
          var rv = ''; try { rv = B.speakVoice(text, 'ko-KR', OWNER_VOICE_B, true); } catch (eBV) { rv = ''; }
          if (rv !== '' && rv !== undefined && rv !== null) { done = true; why = 'bridge_voice_B'; }
        }
        if (!done && B && typeof B.speak === 'function') {
          var r = ''; try { r = B.speak(text, langTag, true); } catch (eB1) { try { r = B.speak(text, langTag); } catch (eB2) { r = ''; } }
          if (r !== '' && r !== undefined && r !== null) { done = true; why = 'bridge'; }
        }
      } catch (eBr) { }
      if (!done) {
        try {
          if (window.speechSynthesis && typeof window.SpeechSynthesisUtterance !== 'undefined') {
            var u = new window.SpeechSynthesisUtterance(text); u.lang = langTag;
            /* B 톤 — 차분한 여성 한국어 음성 + 조금 낮은 톤 · 여유 있는 속도 */
            u.rate = 0.94; u.pitch = 1.06;
            if (lcode === 'ko') { var vv = pickVoiceB408(); if (vv) { try { u.voice = vv; } catch (eV) { } } }
            try { if (typeof window.speechSynthesis.cancel === 'function') window.speechSynthesis.cancel(); } catch (eC) { }
            window.speechSynthesis.speak(u); done = true; why = (lcode === 'ko' ? 'web_voice_B' : 'web_voice_7');
          }
        } catch (eWeb) { }
      }
      ttsLog398(kind, text, done, done ? why : 'no_tts');
      return done;
    } catch (e) { return false; }
  }
  function ownerTtsOn408() { 
    try { var t = window.jb402TabletDesktop; var st = (t && typeof t.state === 'function') ? t.state() : null; return !!(st && st.tts); } catch (e0) { }
    return false;
  }
  function shopNameForSpeech408(ctx) {
    ctx = ctx || {};
    try { if (ctx.shopName) return String(ctx.shopName); } catch (e0) { }
    try {
      var bid = String(ctx.bookingId || '');
      if (bid) { for (var i = 0; i < (W.bookings || []).length; i++) { var b = W.bookings[i]; if (b && String(b.bookingId) === bid) return String(b.shopName || (W.shop && W.shop.name) || ''); } }
      var sid = String(ctx.shopId || '');
      if (sid) { for (var j = 0; j < (W.bookings || []).length; j++) { var b2 = W.bookings[j]; if (b2 && String(b2.shopId) === sid && b2.shopName) return String(b2.shopName); } }
      if (W.shop && W.shop.name) return String(W.shop.name);
      for (var k = 0; k < (W.bookings || []).length; k++) { if (W.bookings[k] && W.bookings[k].shopName) return String(W.bookings[k].shopName); }
    } catch (e1) { }
    return '가게';
  }
  /* v423 123: 15분 리마인드(booking_hold_reminder) 7개 국어 TTS 문구 */
  var HOLD_SPEECH_423 = {
    ko: '예약 응답 마감 5분 전이에요. 예약 요청에 응답해 주세요.',
    en: 'Five minutes left to respond to the booking request. Please reply now.',
    ja: '予約リクエストの回答期限まで残り5分です。回答してください。',
    zh: '预约请求还剩5分钟截止，请尽快回复。',
    th: 'เหลือเวลาตอบรับคำขอจองอีก 5 นาที กรุณาตอบกลับ',
    vi: 'Còn 5 phút để phản hồi yêu cầu đặt chỗ. Vui lòng trả lời ngay.',
    es: 'Quedan 5 minutos para responder a la solicitud de reserva. Responde ahora.', ru:'Осталось пять минут, чтобы ответить на запрос на бронирование. Пожалуйста, ответьте сейчас.'
  };
  var OWNER_TTS_LANG_423 = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', th: 'th-TH', vi: 'vi-VN', es: 'es-ES', ru:'ru-US' };
  function uiLang423v389() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    if (l === 'kr') l = 'ko';
    return HOLD_SPEECH_423[l] ? l : 'ko';
  }
  function ownerSpeechText408(kind, ctx) {
    kind = String(kind || '');
    var shop = shopNameForSpeech408(ctx || {});
    if (kind === 'hold_reminder') return HOLD_SPEECH_423[uiLang423v389()] || HOLD_SPEECH_423.ko;
    if (kind === 'booking') return shop + '에 새로운 예약 요청이 도착했습니다.';
    if (kind === 'cancel_request') return shop + '에 예약 취소 요청이 도착했습니다.';
    if (kind === 'cancel_blocked') return shop + ' 손님께 취소 불가 안내 메시지가 발송되었습니다.';
    if (kind === 'inquiry') return '사장님, ' + shop + '에 손님 문의가 왔습니다.';
    return '';
  }
  function notifyMode398() {
    try { if (window.jb342 && typeof window.jb342.notifMode === 'function') { var m = window.jb342.notifMode(); if (m === 'sound' || m === 'vibrate' || m === 'silent') return m; } } catch (e0) { }
    try { var m2 = localStorage.getItem('jb_ch3_notify_mode'); if (m2 === 'sound' || m2 === 'vibrate' || m2 === 'silent') return m2; } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.getNotifyMode === 'function') { var m3 = window.JB_CH3_MESSENGER.getNotifyMode(); if (m3 === 'sound' || m3 === 'vibrate' || m3 === 'silent') return m3; } } catch (e2) { }
    return 'sound';
  }
  function ttsLog398(kind, text, ok, why) {
    W.ttsLog = W.ttsLog || [];
    W.ttsLog.push({ kind: kind, text: text, ok: !!ok, why: why || '', at: Date.now() });
    if (W.ttsLog.length > 30) W.ttsLog.shift();
    try { window.__v389OwnerTtsLog = W.ttsLog; } catch (e0) { }
  }
  function pickVoiceB408() {
    try {
      if (!window.speechSynthesis || typeof window.speechSynthesis.getVoices !== 'function') return null;
      var vs = window.speechSynthesis.getVoices() || [];
      var best = null, bestScore = -1;
      for (var i = 0; i < vs.length; i++) {
        var v = vs[i]; if (!v) continue;
        var nm = String(v.name || '') + ' ' + String(v.voiceURI || '');
        if (!/^ko/i.test(String(v.lang || '')) && !/korean|한국/i.test(nm)) continue;
        var sc = 1;
        if (/storyteller/i.test(nm)) sc += 10;
        if (/female|여성|yuna|sunhi|heami|sora/i.test(nm)) sc += 5;
        if (/google/i.test(nm)) sc += 2;
        if (sc > bestScore) { bestScore = sc; best = v; }
      }
      return best;
    } catch (e) { return null; }
  }
  function speakOwner398(kind, ctx) {
    try {
      var text = ownerSpeechText408(kind, ctx); if (!text) return false;
      if (!ownerTtsOn408()) { ttsLog398(kind, text, false, 'tts_off'); return false; }
      var mode = notifyMode398();
      if (mode === 'silent' || mode === 'vibrate') { ttsLog398(kind, text, false, 'skipped_mode_' + mode); return false; }
      var key = String(kind) + '|' + String((ctx && (ctx.roomId || ctx.bookingId)) || '');
      var now = Date.now();
      var evtId = String((ctx && ctx.evtId) || '');
      W.spoken398 = W.spoken398 || {};
      W.playedEvt415 = W.playedEvt415 || {};
      /* v415 ④: 같은 이벤트 ID 는 두 번 재생하지 않는다 */
      if (evtId) {
        var pe = W.playedEvt415[evtId];
        if (pe && (now - pe) < 120000) { ttsLog398(kind, text, false, 'dup_event'); return false; }
      }
      if (W.spoken398[key] && (now - W.spoken398[key]) < 6000) { ttsLog398(kind, text, false, 'cooldown'); return false; }
      W.spoken398[key] = now;
      if (evtId) {
        var keys = []; for (var kk in W.playedEvt415) if (Object.prototype.hasOwnProperty.call(W.playedEvt415, kk)) keys.push(kk);
        if (keys.length > 60) { keys.sort(function (a, b) { return W.playedEvt415[a] - W.playedEvt415[b]; }); for (var i0 = 0; i0 < keys.length - 40; i0++) delete W.playedEvt415[keys[i0]]; }
        W.playedEvt415[evtId] = now;
      }
      W.lastSpeech415 = { kind: kind, text: text, evtId: evtId, at: now };
      var audioOk = false;
      try { audioOk = playAlertMp3_415(kind, ctx || {}, evtId); } catch (eA) { audioOk = false; }
      if (!audioOk) { try { return speakOwnerTTS398(kind, ctx || {}, evtId); } catch (eT) { return false; } }
      return true;
    } catch (e) { return false; }
  }
  function alertOwner(title, body, ctx) {
    if (!W.owner) return false;
    var nm423 = notifyMode398();
    /* v423 123: 알림 방식이 무음·진동이면 차임을 울리지 않는다 (소리일 때만 차임 → 음성 안내) */
    var cOk = (nm423 === 'sound') ? chime() : false;
    var vOk = vibrateAlert();
    showBanner(title, body, ctx);
    var rawKind = String((ctx && ctx.kind) || 'booking');
    var spKind = (rawKind === 'message') ? 'inquiry' : rawKind;
    if (OWNER_SPEECH_398[spKind]) { try { setTimeout(function () { speakOwner398(spKind, ctx || {}); }, 360); } catch (eSp) { } }
    var rec = { title: title, body: body, roomId: (ctx && ctx.roomId) || '', kind: (ctx && ctx.kind) || 'booking', chime: cOk, vibrated: vOk, at: Date.now() };
    W.alertLog.push(rec); if (W.alertLog.length > 30) W.alertLog.shift();
    try { window.__v389AlertLog = W.alertLog; } catch (e) { }
    return true;
  }

  /* =====================================================================
     배지 동기화
     ===================================================================== */
  function pendingList() {
    var out = []; for (var i = 0; i < W.bookings.length; i++) { var b = W.bookings[i]; if (b && (b.status === 'requested' || b.status === 'counter_proposed' || b.status === 'cancel_requested')) out.push(b); } return out;
  }
  function pendingCount() { return pendingList().length; }
  /* v415 ① 139번: 선택한 날짜와 무관하게 전체 날짜의 미처리 요청(requested · counter_proposed · cancel_requested) */
  function pendingAllList() {
    var out = []; for (var i = 0; i < W.bookings.length; i++) { var b = W.bookings[i]; if (b && (b.status === 'requested' || b.status === 'counter_proposed' || b.status === 'cancel_requested') && validDate(b.date)) out.push(b); }
    out.sort(function (x, y) {
      var rx = orderRank(x), ry = orderRank(y); if (rx !== ry) return rx - ry;
      /* 최신에 들어온 요청이 맨 위로 */
      var cx = Number(x.createdAt) || Number(x.updatedAt) || 0, cy = Number(y.createdAt) || Number(y.updatedAt) || 0;
      if (cx !== cy) return cy - cx;
      var dx = String(x.date || ''), dy = String(y.date || ''); if (dx !== dy) return dx < dy ? -1 : 1;
      var tx = String(x.time || ''), ty = String(y.time || ''); if (tx !== ty) return tx < ty ? -1 : 1;
      return 0;
    });
    return out;
  }
  function pendingAllCount() { return pendingAllList().length; }
  /* 날짜 배지 라벨: 오늘 12/31 · 내일 01/01 · 어제 12/30 · 1/2 (금) */
  function dayTag415(ds) {
    ds = String(ds || ''); if (!validDate(ds)) return '';
    var t0 = todayStr();
    var d0 = parseYmd(t0).getTime(), d = parseYmd(ds).getTime();
    var diff = Math.round((d - d0) / 86400000);
    var mmdd = String(ds).slice(5, 7) + '/' + String(ds).slice(8, 10);
    var wd = WD[parseYmd(ds).getDay()];
    if (diff === 0) return '오늘 ' + mmdd;
    if (diff === 1) return '내일 ' + mmdd;
    if (diff === -1) return '어제 ' + mmdd;
    return (parseYmd(ds).getMonth() + 1) + '/' + parseYmd(ds).getDate() + ' (' + wd + ')';
  }
  function dayTagCls415(ds) {
    var t0 = todayStr(); var d0 = parseYmd(t0).getTime(), d = parseYmd(String(ds || '')).getTime();
    if (d === d0) return ' today'; if (d < d0) return ' past'; return '';
  }
  function pendingOtherDates(ds) {
    var list = pendingAllList(); var out = [];
    for (var i = 0; i < list.length; i++) if (String(list[i].date) !== String(ds)) out.push(list[i]);
    return out;
  }
  function branchLab415(b) {
    var arr = ownerShopsArr(); if (arr.length < 2) return '';
    var sid = shopIdOfBooking415(b); if (!sid) return '';
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || '') === String(sid)) return (i + 1) + '. ' + String(arr[i].name || '');
    return '';
  }
  function unseenMsgCount() { var n = 0; for (var k in W.msgUnseen) if (Object.prototype.hasOwnProperty.call(W.msgUnseen, k)) n++; return n; }
  function badgeTotal() { return pendingCount() + unseenMsgCount(); }
  function setBadge(id, n) { var e = el(id); if (!e) return; if (n > 0) { setText(e, n > 99 ? '99+' : String(n)); e.hidden = false; } else { setText(e, '0'); e.hidden = true; } }
  /* v393 74번-6: 배지 2색 분리 — 빨강=새 메시지/안 읽은 예약 알림(unseenMsgCount) · 파랑=예약받은 현황 건수(접수·확정 대기=pendingCount) */
  function paintDualBadge(e, red, blue) {
    if (!e) return;
    if (!(e.classList && e.classList.contains('v393Dual'))) { setBadge(e.id, (red || 0) + (blue || 0)); return; }
    if ((red || 0) > 0 || (blue || 0) > 0) {
      var h = '';
      if ((blue || 0) > 0) h += '<span class="v393BPill blue" data-badge="blue" aria-label="예약 현황 ' + blue + '건">' + (blue > 99 ? '99+' : String(blue)) + '</span>';
      if ((red || 0) > 0) h += '<span class="v393BPill red" data-badge="red" aria-label="새 알림 ' + red + '건">' + (red > 99 ? '99+' : String(red)) + '</span>';
      /* v416 ②: 같은 내용이면 다시 쓰지 않는다(MutationObserver 무한 반복 방지) */
      if (e.getAttribute('data-v389-dual') !== h) { e.innerHTML = h; e.setAttribute('data-v389-dual', h); }
      e.hidden = false;
    } else { if (e.getAttribute('data-v389-dual')) { e.innerHTML = ''; e.removeAttribute('data-v389-dual'); } e.hidden = true; }
  }
  function ensureTabBadge() {
    try {
      var tab = qs('#ch3Tabs5 .ch3-tabAuto'); if (!tab) return null;
      var b = el('v389TabBadge');
      if (!b) {
        b = document.createElement('span'); b.id = 'v389TabBadge'; b.className = 'v389TabBadge v393Dual'; b.hidden = true; b.setAttribute('aria-hidden', 'true');
        tab.appendChild(b);
      }
      if (b.classList && !b.classList.contains('v393Dual')) b.classList.add('v393Dual');
      return b;
    } catch (e) { return null; }
  }
  /* v415 ① 139번: 채팅 탭 배지 오배치 수정 —
     · v396 81번의 '예약 대화방 안 읽은 건수 → 채팅 탭 배지 합산'을 띄돌린다
       (채팅 탭 배지 = ch3 자체 계산인 개인 1:1/단체 채팅 미읽음만)
     · 예약 대화방·가게 문의 미읽음은 BeeChat [가게] 탭 배지(#v415ShopTabBadge)에만 집계한다
     v416 ②: 앱을 다시 열면 W.msgUnseen 이 비어 있어도 서버 unreadOwner(예약 목록의 unread)를 함께 세어
     [가게] 탭 배지가 실제 목록의 빨간 미읽음 배지 합계와 항상 같게 만든다 */
  function bookingChatUnread() {
    if (!W.owner) return 0;
    var seen = {}, n = 0;
    var arr = W.bookings || [];
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i]; if (!b || !b.roomId) continue;
      var rid = String(b.roomId); if (seen[rid]) continue; seen[rid] = 1;
      var live = (W.msgUnseen && W.msgUnseen[rid]) ? 1 : 0;
      var srv = Number(b.unread || b.unreadCount || 0) || 0;
      var u = Math.max(live, srv);
      if (u > 0) n += (u > 99 ? 99 : u);
    }
    for (var k in W.msgUnseen) if (Object.prototype.hasOwnProperty.call(W.msgUnseen, k) && W.msgUnseen[k] && !seen[k]) n++;
    var mr = W.mineRooms || [];
    for (var j = 0; j < mr.length; j++) {
      var m = mr[j]; if (!m || !m.roomId) continue;
      var rid2 = String(m.roomId); if (seen[rid2]) continue; seen[rid2] = 1;
      if (W.msgUnseen && W.msgUnseen[rid2]) { n++; continue; }
      var u2 = Number(m.unread || m.unreadCount || m.userUnread || 0) || 0;
      if (u2 > 0) n += u2;
    }
    return n;
  }
  /* v416 ②: [가게] 탭 목록에 실제로 그려진 .ch3-unread 합계 */
  function shopRenderedUnread() {
    try {
      var rows = qsa('#v406ShopList .ch3-room');
      if (!rows.length) rows = qsa('#ch3Main .v393BkRoomRow');
      var n = 0;
      for (var i = 0; i < rows.length; i++) {
        var u = rows[i].querySelector ? rows[i].querySelector('.ch3-unread') : null; if (!u) continue;
        var t = parseInt(String(u.textContent || '').replace(/[^0-9]/g, ''), 10);
        if (t > 0) n += t;
      }
      return n;
    } catch (e) { return 0; }
  }
  /* v416 ②: 채팅 탭 배지 = 순수 개인 1:1·단체방 미읽음만 (ch3 state.rooms 기준 · 예약방 제외) */
  function ch3PersonalUnread() {
    var st = null; try { st = ch3State(); } catch (e0) { }
    if (!st || !Array.isArray(st.rooms)) return null;
    var rs = st.rooms; var dm = 0, grp = 0;
    for (var i = 0; i < rs.length; i++) {
      var r = rs[i]; if (!r) continue;
      if (r.left) continue;
      var rid = String(r.roomId || '');
      if (String(r.type || '') === 'booking' || rid.indexOf('br_') === 0) continue;
      if (String(r.state || 'accepted') !== 'accepted') continue;
      var u = Number(r.unread) || 0; if (u <= 0) continue;
      if (r.type === 'group') grp += u; else dm += u;
    }
    return { dm: dm, grp: grp, all: dm + grp };
  }
  function syncChatTabBadge() {
    try {
      var tab = qs('#ch3Tabs5 .ch3-tab[data-tab="chats"]'); if (!tab) return;
      var b = tab.querySelector('.ch3-badge');
      var pu = ch3PersonalUnread(); if (!pu) return;
      var n = pu.dm;
      /* 옛 v396 합산 배지가 남아 있으면 정리 */
      if (b && (b.id === 'v396ChatBkBadge' || String(b.className || '').indexOf('v396ChatBkBadge') >= 0)) { b.removeAttribute('id'); b.className = 'ch3-badge'; }
      if (b) b.removeAttribute('data-v396-base');
      if (n > 0) {
        if (!b) { b = document.createElement('span'); b.className = 'ch3-badge'; tab.appendChild(b); }
        var t = n > 99 ? '99+' : String(n);
        if (b.textContent !== t) b.textContent = t;
        if (b.hidden) b.hidden = false;
      } else if (b) {
        if (!b.hidden) b.hidden = true;
        if (b.textContent !== '0') b.textContent = '0';
      }
    } catch (e) { }
  }
  /* v415 ①: BeeChat [가게] 탭 배지 — 예약 대화방·가게 문의 미읽음만 */
  function ensureShopTabBadge() {
    try {
      var tab = qs('#ch3Tabs5 .v406TabShop'); if (!tab) tab = qs('#ch3Tabs5 [data-v406-tab="shop"]');
      if (!tab) return null;
      var b = el('v415ShopTabBadge');
      if (!b || b.parentNode !== tab) {
        if (b && b.parentNode) b.parentNode.removeChild(b);
        b = document.createElement('span'); b.id = 'v415ShopTabBadge'; b.className = 'ch3-badge v415ShopTabBadge'; b.hidden = true; b.setAttribute('aria-hidden', 'true');
        tab.appendChild(b);
      }
      return b;
    } catch (e) { return null; }
  }
  function syncShopTabBadge() {
    try {
      var b = ensureShopTabBadge(); if (!b) return;
      var n = W.owner ? bookingChatUnread() : 0;
      /* v416 ②: 목록에 그려진 미읽음 합계와 비교해 둘 중 큰 값(지점 필터 중에도 전체 합계 유지) */
      if (W.owner) { var rn = shopRenderedUnread(); if (rn > n) n = rn; }
      if (n > 0) { var t = n > 99 ? '99+' : String(n); if (b.textContent !== t) b.textContent = t; if (b.hidden) b.hidden = false; }
      else { if (!b.hidden) b.hidden = true; if (b.textContent !== '0') b.textContent = '0'; }
    } catch (e) { }
  }
  function syncBadges() {
    var red = W.owner ? unseenMsgCount() : 0;
    var blue = W.owner ? pendingCount() : 0;
    var n = red + blue;
    setBadge('v389WinBadge', n);
    setBadge('v389PillBadge', n);
    paintDualBadge(el('v389OwnerTabBadge'), red, blue);
    paintDualBadge(el('v389OpenWinBadge'), red, blue);
    var tb = ensureTabBadge();
    if (tb) paintDualBadge(tb, red, blue);
    try { syncChatTabBadge(); } catch (eCB) { }
    try { syncShopTabBadge(); } catch (eSB) { }
    /* 오너 탭 「예약 현황」 라벨의 · 새 N 표시도 함께 정리 (v393: 탭 삭제됨) */
    try {
      var ot = qs('#v381OwnerModal .v381Tab[data-tab="inbox"]');
      if (ot) { var tspan = ot.querySelector('.v389OwnerTabTxt'); if (tspan) setText(tspan, '예약 현황'); }
    } catch (e0) { }
  }

  /* =====================================================================
     오늘 3단 뷰 + 달력 렌더
     ===================================================================== */
  function daySlots(dateStr) {
    var arr = W.days[dateStr];
    if (Array.isArray(arr)) return arr;
    return null;
  }
  function summaryFor(dateStr) {
    var list = shopScoped415(W.bookings || []);
    var total = 0, appr = 0, pend = 0, closed = 0;
    for (var i = 0; i < list.length; i++) {
      var b = list[i]; if (!b || String(b.date) !== dateStr) continue;
      if (b.status === 'approved') { appr++; total++; }
      else if (b.status === 'requested' || b.status === 'counter_proposed') { pend++; total++; }
      else if (b.status === 'completed') { total++; }
      else closed++;
    }
    var slots = daySlots(dateStr) || [];
    var remain = 0;
    for (var k = 0; k < slots.length; k++) {
      var s = slots[k] || {}; if (s.open === false || s.full) continue;
      var cap = Number(s.capacity) || 0, res = Number(s.reserved) || 0;
      var rem = (s.remaining != null) ? Number(s.remaining) : Math.max(0, cap - res);
      if (rem > 0) remain += rem;
    }
    return { total: total, approved: appr, pending: pend, closed: closed, remain: remain };
  }
  function summaryLine(dateStr) {
    var sm = summaryFor(dateStr);
    var isToday = dateStr === todayStr();
    var label = isToday ? '오늘' : (parseYmd(dateStr).getMonth() + 1) + '월 ' + parseYmd(dateStr).getDate() + '일';
    return label + ' 총 ' + sm.total + '건 · 승인 ' + sm.approved + ' · 대기 ' + sm.pending + ' · 잔여 ' + sm.remain + '명';
  }
  function slotChipHtml(time, s) {
    var cap = Number(s && s.capacity) || 0, res = Number(s && s.reserved) || 0;
    var open = !(s && s.open === false);
    var full = !!(s && s.full);
    var cls = 'st-free', lab = '여유';
    if (full) { cls = 'st-closed'; lab = '마감(Full)'; }
    else if (!open) { cls = 'st-closed'; lab = '마감'; }
    else if (res <= 0) { cls = 'st-empty'; lab = '비어 있음'; }
    else if (res >= cap) { cls = 'st-full'; lab = '만석'; }
    var on = (W.slotFilter === time) ? ' on' : '';
    return '<button type="button" class="v389SlotChip ' + cls + on + '" data-v389="slot" data-time="' + esc(time) + '" aria-pressed="' + (W.slotFilter === time ? 'true' : 'false') + '">' + esc(time) + ' [' + res + '/' + cap + ' ' + lab + ']</button>';
  }
  function slotsHtml(dateStr) {
    var slots = daySlots(dateStr);
    if (!slots) return '<div class="v389SlotEmpty">이 날은 시간표 정보가 없어요 · ↻ 새로고침</div>';
    if (!slots.length) return '<div class="v389SlotEmpty">이 날은 등록된 시간대가 없어요</div>';
    var h = '<div class="v389Slots" id="v389Slots" role="group" aria-label="시간대별 여유">';
    for (var i = 0; i < slots.length; i++) {
      var s = slots[i] || {};
      var t = String(s.time || ''); if (!validTime(t)) continue;
      h += slotChipHtml(t, s);
    }
    return h + '</div>';
  }
  function orderRank(b) {
    if (b.status === 'requested' || b.status === 'counter_proposed') return 0;
    if (b.status === 'approved') return 1;
    return 2;
  }
  function bkPend419(st) { return st === 'requested' || st === 'counter_proposed' || st === 'cancel_requested'; }
  /* v421 ②③: 상태 칩(전체·새 요청·승인·대기·종료) 단일 분류 함수.
     칩 숫자(카운트)와 실제 렌더 카드 목록이 이 결과 배열(grouped[tab])을 그대로 공유한다 → 숫자 N === 카드 N장 100% 일치.
     · 새 요청 = 미처리(요청·대안 제안·취소 요청) 전체 날짜   · 승인 = 승인 완료 전체(미래 포함)
     · 대기 = 선택한 날짜(오늘) 방문을 기다리는 승인 예약      · 종료 = 방문 완료·거절·취소·만료·노쇼 */
  function bkNew421(st) { st = String(st || ''); return st === 'requested' || st === 'counter_proposed' || st === 'cancel_requested'; }
  function bkClosed421(st) { st = String(st || ''); return st === 'completed' || st === 'done' || st === 'rejected' || st === 'cancelled' || st === 'canceled' || st === 'expired' || st === 'no_show' || st === 'noshow' || st === 'noShow' || st === 'noshowed'; }
  /* v431 ⑧: 현장 워크인(포스·현장 접수) 예약인가 — 방문 대기에 포함 */
  function walkin431(b) { return !!(b && (b.walkin === true || b.source === 'walkin' || b.origin === 'walkin' || b.createdBy === 'pos' || b.from === 'pos')); }
  function grouped421(dateStr) {
    var ds = String(dateStr || W.dateSel || todayStr());
    var g = { all: [], 'new': [], approved: [], pending: [], closed: [] };
    var list = shopScoped415(W.bookings || []);
    /* [새 요청]은 지점 선택·날짜와 무관하게 전체 미처리 요청(v415 139번 그대로) */
    var allB = W.bookings || [];
    for (var i = 0; i < list.length; i++) {
      var b = list[i]; if (!b) continue;
      var st = String(b.status || '');
      var bdate = String(b.date || '');
      var sameDay = (bdate === ds);
      var slotOk = (!W.slotFilter || String(b.time) === String(W.slotFilter));
      /* v431 ⑧: 승인 · 종료 = 상단 선택 날짜(selectedDate)만 표시 (미래 날짜 승인은 그 날짜를 고르면 보인다) */
      if (st === 'approved' && sameDay) { g.approved.push(b); }
      if (bkClosed421(st) && sameDay && slotOk) g.closed.push(b);
    }
    for (var i2 = 0; i2 < allB.length; i2++) { var b2 = allB[i2]; if (b2 && bkNew421(String(b2.status || ''))) g['new'].push(b2); }
    function ct(a, b) { var ta = String(a.time || ''), tb = String(b.time || ''); if (ta !== tb) return ta < tb ? -1 : 1; return (Number(a.createdAt) || 0) - (Number(b.createdAt) || 0); }
    g['new'].sort(function (a, b) { var ca = Number(a.createdAt) || Number(a.updatedAt) || 0, cb = Number(b.createdAt) || Number(b.updatedAt) || 0; if (ca !== cb) return cb - ca; return ct(a, b); });
    g.approved.sort(function (a, b) { var da = String(a.date || ''), db = String(b.date || ''); if (da !== db) return da < db ? -1 : 1; return ct(a, b); });
    /* v431 ⑧: 방문 대기 = 선택 날짜 방문 예정(승인) 건 + 현장 워크인 (미래 날짜 건 제외) */
    for (var p = 0; p < g.approved.length; p++) { var ba = g.approved[p]; if (slotOk || walkin431(ba)) g.pending.push(ba); }
    for (var w = 0; w < list.length; w++) { var bw = list[w]; if (!bw || !walkin431(bw)) continue; if (String(bw.date || '') !== ds) continue; if (bkNew421(String(bw.status || '')) || bkClosed421(String(bw.status || ''))) continue; var dup = false; for (var q = 0; q < g.pending.length; q++) if (g.pending[q] === bw) { dup = true; break; } if (!dup && String(bw.status || '') !== 'approved') g.pending.push(bw); }
    g.pending.sort(ct);
    g.closed.sort(function (a, b) { var ua = Number(a.updatedAt) || 0, ub = Number(b.updatedAt) || 0; if (ua !== ub) return ub - ua; return ct(a, b); });
    /* v431 ⑧: 전체 = 새 요청(모든 날짜) + 승인·방문 대기·종료(선택 날짜) 전부 — 중복 없이 */
    var seenA = {};
    function pushAll(x) { var id = String((x && x.bookingId) || '') || (String((x && x.date) || '') + '|' + String((x && x.time) || '') + '|' + String((x && x.shopId) || '')); if (seenA[id]) return; seenA[id] = 1; g.all.push(x); }
    for (var an = 0; an < g['new'].length; an++) pushAll(g['new'][an]);
    for (var aa = 0; aa < g.approved.length; aa++) pushAll(g.approved[aa]);
    for (var ap = 0; ap < g.pending.length; ap++) pushAll(g.pending[ap]);
    for (var ac = 0; ac < g.closed.length; ac++) pushAll(g.closed[ac]);
    g.all.sort(function (a, b) { var ra = bkNew421(a.status) ? 0 : (String(a.status || '') === 'approved' ? 1 : 2), rb = bkNew421(b.status) ? 0 : (String(b.status || '') === 'approved' ? 1 : 2); if (ra !== rb) return ra - rb; if (ra === 0) { var ca = Number(a.createdAt) || 0, cb = Number(b.createdAt) || 0; if (ca !== cb) return cb - ca; } var da = String(a.date || ''), db = String(b.date || ''); if (da !== db) return da < db ? -1 : 1; return ct(a, b); });
    return g;
  }
  function filteredBookings(dateStr) {
    var g = grouped421(dateStr);
    return g[W.statusFilter || 'all'] || g.all;
  }
  function bookingCardHtml(b) {
    var name = bookingName(b);
    var st = String(b.status || '');
    var showDateTag = validDate(b.date) && ((W.statusFilter || 'all') === 'new' || String(b.date) !== String(W.dateSel));
    var sfNow415 = W.statusFilter || 'all';
    var brLab415 = '';
    try { if ((sfNow415 === 'new' || String(shopIdOfBooking415(b) || '') !== String(W.shopFilter || '')) && ownerShopsArr().length > 1) brLab415 = branchLab415(b); } catch (eBr415) { }
    var isPend419 = bkPend419(st);
    var sel419 = false; try { if (window.jb419Ux && typeof window.jb419Ux.isSel === 'function') sel419 = !!window.jb419Ux.isSel(b.bookingId); } catch (eSel419) { }
    var h = '<div class="v389Bk v419Bk st-' + esc(st) + (isPend419 ? ' v419Pend' : '') + (sel419 ? ' v419Sel v419Open' : '') + '" data-v389-bk="' + esc(b.bookingId) + '" data-status="' + esc(st) + '" data-time="' + esc(b.time) + '" data-date="' + esc(b.date || '') + '" data-shop-id="' + esc(shopIdOfBooking415(b) || '') + '" data-v419-pend="' + (isPend419 ? '1' : '0') + '">';
    /* v419 초컴팩트 미니 카드 — 접힌 기본: 품목 + 시간 + 상태 점 (+ 새 요청 빨간 1 배지) · 이름은 펼치면 표시 */
    h += '<button type="button" class="v419BkSum" data-v419-bk-toggle="' + esc(b.bookingId) + '" aria-expanded="' + (sel419 ? 'true' : 'false') + '">' +
      '<i class="v419BkDot st-' + esc(st) + '" aria-hidden="true"></i>' +
      '<b class="v419BkItem">' + esc(b.itemName || b.sectionName || '예약') + '</b>' +
      '<span class="v419BkTime">' + esc(t398(b.time)) + '</span>' +
      '</button>';
    if (isPend419) h += '<em class="v419NewBadge" aria-label="새 요청">1</em>';
    /* 펼친 상세 — 이름 · 날짜 · 시간 · 인원 · 금액 · 액션 버튼 전체 */
    h += '<div class="v419BkDet">';
    h += '<div class="v389BkTop"><b>' + esc(name) + '</b>' + (brLab415 ? '<span class="v415BkBr">' + esc(brLab415) + '</span>' : '') + (showDateTag ? '<span class="v415BkDate' + dayTagCls415(b.date) + '">' + esc(dayTag415(b.date)) + '</span>' : '') + '<span class="v389St st-' + esc(st) + '">' + esc(statusLabel389(st)) + '</span></div>';
    var dur419 = (Number(b.durationMin) > 0 && String(b.itemName || '').indexOf('분') < 0) ? (' · ' + esc(String(b.durationMin)) + '분') : '';
    var secPart419 = (b.sectionName && b.itemName && b.sectionName !== b.itemName) ? (' · ' + esc(b.sectionName)) : '';
    h += '<div class="v389BkLine"><b>' + esc(b.itemName || b.sectionName || '예약') + '</b>' + secPart419 + dur419 + '</div>';
    h += '<div class="v389BkLine">' + esc(b.date) + ' ' + esc(t398(b.time)) + (b.endTime && b.endTime !== b.time ? ' ~ ' + esc(t398(b.endTime)) : '') + ' · ' + esc(String(b.partySize || 1)) + '명</div>';
    /* v397 85번: 오너 예약 현황 카드 — 서버 스냅샷 discountApplied === true 일 때만 취소선 + 할인가 강조 */
    var dApp389 = false, dHtml389 = esc(money(b.totalPrice, b.currency));
    try { var DU389 = window.jb381 && jb381.util; if (DU389 && DU389.discAppliedOf) { dApp389 = DU389.discAppliedOf(b); dHtml389 = DU389.discPriceHtml(b); } } catch (eD389) { }
    h += '<div class="v389BkLine v397PriceLine' + (dApp389 ? ' v397DiscPrice' : '') + '" data-disc-applied="' + (dApp389 ? '1' : '0') + '">' + (b.quoteOnly ? '상담 후 견적' : ('최종 금액 ' + dHtml389)) + ' · 현장 결제</div>';
    if (b.memo) h += '<div class="v389BkLine">요청 메모: ' + esc(b.memo) + '</div>';
    if (b.proposedTime) h += '<div class="v389BkLine">제안한 시간: ' + esc(b.proposedDate) + ' ' + esc(b.proposedTime) + (b.proposedNote ? ' · ' + esc(b.proposedNote) : '') + '</div>';
    h += '<div class="v389BkActs">';
    if (st === 'requested' || st === 'counter_proposed') {
      h += '<button type="button" class="v389Act appr" data-v389="accept" data-id="' + esc(b.bookingId) + '">승낙</button>';
      h += '<button type="button" class="v389Act" data-v389="suggest" data-id="' + esc(b.bookingId) + '">대안 제안</button>';
      h += '<button type="button" class="v389Act rej" data-v389="reject" data-id="' + esc(b.bookingId) + '">거절</button>';
      h += '<button type="button" class="v389Act msg" data-v389="chat" data-id="' + esc(b.bookingId) + '">대화</button>';
    } else if (st === 'cancel_requested') {
      h += '<button type="button" class="v389Act appr" data-v389="cancelApprove" data-id="' + esc(b.bookingId) + '">취소 승인</button>';
      h += '<button type="button" class="v389Act rej" data-v389="cancelReject" data-id="' + esc(b.bookingId) + '">거절</button>';
      h += '<button type="button" class="v389Act msg" data-v389="chat" data-id="' + esc(b.bookingId) + '">대화</button>';
    } else if (st === 'approved') {
      h += '<button type="button" class="v389Act msg" data-v389="chat" data-id="' + esc(b.bookingId) + '">대화</button>';
      h += '<button type="button" class="v389Act appr" data-v389="complete" data-id="' + esc(b.bookingId) + '">완료</button>';
    } else {
      h += '<button type="button" class="v389Act msg" data-v389="chat" data-id="' + esc(b.bookingId) + '">대화 보기</button>';
    }
    h += '</div>';
    if (W.counterId === b.bookingId) {
      var d = W.counterDraft || { date: '', time: '', msg: '' };
      h += '<div class="v389Counter" id="v389Counter">' +
        '<input type="date" id="v389CounterDate" value="' + esc(d.date || b.proposedDate || b.date) + '" aria-label="제안 날짜">' +
        '<input type="time" id="v389CounterTime" value="' + esc(d.time || b.proposedTime || b.time) + '" aria-label="제안 시간">' +
        '<input type="text" id="v389CounterMsg" maxlength="200" placeholder="예: 14시로 가능할까요?" value="' + esc(d.msg || b.proposedNote || '') + '">' +
        '<div class="v389BkActs"><button type="button" class="v389Act appr" data-v389="suggestGo" data-id="' + esc(b.bookingId) + '">제안 보내기</button>' +
        '<button type="button" class="v389Act" data-v389="suggestClose">닫기</button></div></div>';
    }
    h += '</div>';
    h += '</div>';
    return h;
  }
  function calendarHtml() {
    var cm = W.calMonth || (todayStr().slice(0, 7) + '-01');
    var first = parseYmd(cm), y = first.getFullYear(), m = first.getMonth();
    var firstWd = new Date(y, m, 1).getDay();
    var dim = new Date(y, m + 1, 0).getDate();
    var prevDim = new Date(y, m, 0).getDate();
    var t0 = todayStr();
    /* 날짜별 대기/승인 집계 */
    var cnt = {};
    var calList415 = shopScoped415(W.bookings || []);
    for (var i = 0; i < calList415.length; i++) {
      var b = calList415[i]; if (!b || !b.date) continue;
      var d = String(b.date); if (!cnt[d]) cnt[d] = { p: 0, a: 0 };
      if (b.status === 'requested' || b.status === 'counter_proposed') cnt[d].p++;
      else if (b.status === 'approved') cnt[d].a++;
    }
    var h = '<div class="v389Cal" id="v389Cal"><div class="v389CalGrid">';
    for (var w = 0; w < 7; w++) h += '<span class="v389CalWd">' + WD[w] + '</span>';
    for (var p = 0; p < firstWd; p++) {
      var pd = prevDim - firstWd + p + 1;
      h += '<button type="button" class="v389CalDay other" data-v389="month" data-m="' + (m === 0 ? y - 1 : y) + '-' + pad2(m === 0 ? 12 : m) + '-' + pad2(pd) + '" disabled>' + pd + '</button>';
    }
    for (var d2 = 1; d2 <= dim; d2++) {
      var ds = y + '-' + pad2(m + 1) + '-' + pad2(d2);
      var c = cnt[ds] || { p: 0, a: 0 };
      var cls = 'v389CalDay';
      if (ds === t0) cls += ' today';
      if (ds === W.dateSel) cls += ' sel';
      if (c.p > 0) cls += ' pend'; else if (c.a > 0) cls += ' appr';
      var dot = '';
      if (c.p > 0) dot = '<span class="v389CalDot pend">' + c.p + '</span>';
      else if (c.a > 0) dot = '<span class="v389CalDot appr">' + c.a + '</span>';
      h += '<button type="button" class="' + cls + '" data-v389="day" data-d="' + ds + '" data-p="' + c.p + '" data-a="' + c.a + '" aria-label="' + esc(fmtSlotDate(ds) + ' 대기 ' + c.p + ' 승인 ' + c.a) + '"><span>' + d2 + '</span>' + dot + '</button>';
    }
    var tail = (firstWd + dim) % 7; var after = tail ? (7 - tail) : 0;
    for (var a = 1; a <= after; a++) {
      h += '<button type="button" class="v389CalDay other" data-v389="month" data-m="' + (m === 11 ? y + 1 : y) + '-' + pad2(m === 11 ? 1 : m + 2) + '-' + pad2(a) + '" disabled>' + a + '</button>';
    }
    h += '</div><div class="v389CalLegend"><span><i class="v389LgDot" style="background:#F59E0B"></i>대기 있음</span><span><i class="v389LgDot" style="background:#22C55E"></i>승인만</span><span><i class="v389LgDot" style="background:transparent;border:2px solid #F59E0B"></i>오늘</span></div></div>';
    return h;
  }
  function shopBadgeCount(sid) {
    var n = 0, list = W.bookings || [];
    for (var i = 0; i < list.length; i++) { var b = list[i]; if (b && String(shopIdOfBooking415(b) || '') === String(sid) && (b.status === 'requested' || b.status === 'counter_proposed' || b.status === 'cancel_requested')) n++; }
    for (var k in W.msgUnseen) if (Object.prototype.hasOwnProperty.call(W.msgUnseen, k)) { var u = W.msgUnseen[k]; if (u && String(u.shopId || '') === String(sid)) n++; }
    return n;
  }
  function shopChipsHtml() {
    var arr = ownerShopsArr(); if (arr.length < 2) return '';
    var cur = String(W.shopFilter || '');
    var h = '<div class="v396ShopChips" id="v389ShopChips" role="tablist" aria-label="가게 지점">';
    h += '<button type="button" class="v396ShopChip' + (cur === '' ? ' on' : '') + '" data-v389="shopchip" data-id="" role="tab" aria-selected="' + (cur === '' ? 'true' : 'false') + '">전체</button>';
    for (var i = 0; i < arr.length; i++) {
      var s = arr[i] || {}; var sid = String(s.shopId || s._draftId || ''); if (!sid) continue;
      var on = cur === sid;
      var nm = String(s.name || '').trim();
      var bc = shopBadgeCount(sid);
      h += '<button type="button" class="v396ShopChip' + (on ? ' on' : '') + '" data-v389="shopchip" data-id="' + esc(sid) + '" role="tab" aria-selected="' + (on ? 'true' : 'false') + '" title="' + esc(nm) + '">' + (i + 1) + '호점' +
        (bc > 0 ? '<em class="v396ShopChipBadge">' + (bc > 99 ? '99+' : bc) + '</em>' : '') + '</button>';
    }
    return h + '</div>';
  }
  function bodyHtml() {
    var ds = W.dateSel;
    var h = shopChipsHtml();
    h += '<div class="v389Tools">' +
      '<div class="v389Seg" role="tablist">' +
        '<button type="button" class="' + (W.view === 'today' ? 'on' : '') + '" data-v389="view" data-v="today" role="tab" aria-selected="' + (W.view === 'today') + '">오늘</button>' +
        '<button type="button" class="' + (W.view === 'calendar' ? 'on' : '') + '" data-v389="view" data-v="calendar" role="tab" aria-selected="' + (W.view === 'calendar') + '">달력</button>' +
      '</div>' +
      '<button type="button" class="v389Nav" data-v389="prev" aria-label="이전">‹</button>' +
      '<b class="v389DateLab" id="v389DateLab">' + (W.view === 'calendar' ? (parseYmd(W.calMonth).getFullYear() + '년 ' + (parseYmd(W.calMonth).getMonth() + 1) + '월') : esc(fmtSlotDate(ds))) + '</b>' +
      '<button type="button" class="v389Nav" data-v389="next" aria-label="다음">›</button>' +
      '<button type="button" class="v389Nav" data-v389="refresh" aria-label="새로고침" title="새로고침">↻</button>' +
      '</div>';
    if (W.view === 'calendar') {
      h += calendarHtml();
      h += '<div class="v389Empty">날짜를 누르면 그 날의 예약을 한눈에 보여 줘요</div>';
      return h;
    }
    /* v421 ②: 칩 숫자 = 실제 카드 수 — grouped421 하나로만 센다 */
    var G421 = grouped421(ds);
    var tN = G421.all.length, pN = G421.pending.length, aN = G421.approved.length, cN = G421.closed.length;
    var sf = W.statusFilter || 'all';
    /* v415 ① 139번: [새 요청]은 전체 날짜 기준 — 날짜 필터(오늘 등)에 숨어도 상단 미처리 알림으로 보여 준다 */
    var paAll = G421['new']; var paN = paAll.length;
    var paOther = pendingOtherDates(ds);
    /* v419: 상단 요약 칩 = 상태 필터 (전체 · 새 요청 · 승인 · 대기 · 종료) — 중복 필터 바 통합 · 누르면 그 상태만 즉시 나열 */
    h += '<div class="v419SumBar" id="v389Summary"><div class="v389Fchips v419Chips" id="v389Fchips" role="tablist" aria-label="예약 상태 필터">' +
      '<button type="button" class="v389Fchip v419Chip' + (sf === 'all' ? ' on' : '') + '" data-v389="sfilter" data-f="all" role="tab" aria-selected="' + (sf === 'all') + '" title="오늘 총 ' + tN + '건">전체 ' + tN + '</button>' +
      '<button type="button" class="v389Fchip v419Chip' + (sf === 'new' ? ' on' : '') + '" data-v389="sfilter" data-f="new" role="tab" aria-selected="' + (sf === 'new') + '">새 요청 ' + paN + '</button>' +
      '<button type="button" class="v389Fchip v419Chip' + (sf === 'approved' ? ' on' : '') + '" data-v389="sfilter" data-f="approved" role="tab" aria-selected="' + (sf === 'approved') + '">승인 ' + aN + '</button>' +
      '<button type="button" class="v389Fchip v419Chip' + (sf === 'pending' ? ' on' : '') + '" data-v389="sfilter" data-f="pending" role="tab" aria-selected="' + (sf === 'pending') + '">방문 대기 ' + pN + '</button>' +
      '<button type="button" class="v389Fchip v419Chip' + (sf === 'closed' ? ' on' : '') + '" data-v389="sfilter" data-f="closed" role="tab" aria-selected="' + (sf === 'closed') + '">종료 ' + cN + '</button>' +
      '</div></div>';
    h += slotsHtml(ds);
    if (paN > 0 && sf !== 'new' && paOther.length) {
      var topP = paOther[0];
      var topPBr = branchLab415(topP);
      h += '<div class="v415NewBar" id="v415NewBar"><b>새 예약 요청 ' + paN + '건 · ' + (topPBr ? esc(topPBr) + ' · ' : '') + esc(dayTag415(topP.date)) + ' ' + esc(t398(topP.time)) + ' · ' + esc(bookingName(topP)) + '</b>' +
        '<button type="button" data-v389="sfilter" data-f="new">새 요청 보기</button></div>';
    }
    if (sf === 'new') h += '<div class="v415PendHead" id="v415PendHead">새 요청 ' + paN + '건 · 전체 날짜(오늘·내일·미래) 미처리 요청</div>';
    var list = G421[sf] || G421.all;
    if (!list.length) {
      var em419 = '';
      if (sf === 'new') em419 = '새 요청이 없어요';
      else if (sf === 'pending') em419 = '대기 중인 예약이 없어요';
      else if (sf === 'approved') em419 = '승인된 예약이 없어요';
      else if (sf === 'closed') em419 = '종료된 예약이 없어요';
      else em419 = (W.slotFilter ? (W.slotFilter + ' 시간대에는 예약이 없어요') : (tN ? '이 날은 예약이 없어요' : '아직 들어온 예약이 없어요'));
      h += '<div class="v389Empty" id="v389BkEmpty">' + em419 + '</div>';
    } else {
      h += '<div id="v389BkList">';
      for (var j = 0; j < list.length; j++) h += bookingCardHtml(list[j]);
      h += '</div>';
    }
    return h;
  }
  function renderWin() {
    var body = el('v389WinBody'); if (!body) return;
    var html = bodyHtml();
    body.innerHTML = html;
    try { W.lastSig = sigNow(); } catch (e) { }
  }
  function sigNow() {
    /* v416 ②: msgUnseen·msgLast 도 시그니처에 포함 — 새 메시지 미읽음이 바뀌면 목록을 다시 그린다 */
    try { return JSON.stringify([W.dateSel, W.view, W.calMonth, W.slotFilter, W.statusFilter, W.counterId, W.shopFilter, W.bookings, W.days[W.dateSel] || null, W.msgUnseen, W.msgLast]); } catch (e) { return ''; }
  }
  function renderWinIfChanged() {
    var body = el('v389WinBody'); if (!body) return;
    if (el('v389Win').hidden) return;
    var s = sigNow();
    if (s !== W.lastSig) renderWin();
  }

  /* =====================================================================
     오너 감지 · 열기/닫기
     ===================================================================== */
  /* v393 74번-4·5: 지점(shopId) 전환 — 오너 폼과 예약 현황 창 데이터를 동시에 바꾼다 */
  function setShop(shop) {
    if (!shop) {
      try { var j0 = JB(); var O0 = j0 && j0.owner && j0.owner.state ? j0.owner.state() : null; shop = O0 && (O0.shop || (O0.shops && O0.shops[0])); } catch (e0) { }
    }
    if (typeof shop === 'string') {
      var sidW = String(shop); shop = null;
      try { var j1 = JB(); var O1 = j1 && j1.owner && j1.owner.state ? j1.owner.state() : null; var arrS = (O1 && O1.shops) || []; for (var i = 0; i < arrS.length; i++) if (arrS[i] && String(arrS[i].shopId) === sidW) shop = arrS[i]; } catch (e1) { }
    }
    if (!shop || !shop.shopId) return false;
    var changed = String(W.shopId || '') !== String(shop.shopId || '');
    W.shop = shop; W.shopId = String(shop.shopId);
    if (shop.shopId) W.shopFilter = String(shop.shopId);
    if (changed) { W.bookings = []; W.bookingsAt = 0; W.days = {}; W.schedKey = ''; W.schedAt = 0; W.slotFilter = ''; W.counterId = ''; W.dateSel = todayStr(); W.calMonth = todayStr().slice(0, 7) + '-01'; }
    if (W.owner) {
      if (W.win !== 'closed') { try { applyWinLayout(); } catch (e2) { } }
      loadBookings(null, true); loadSchedule(W.dateSel, true); syncBadges(); if (W.win === 'open' || W.win === 'max') renderWin();
    }
    return true;
  }
  function setOwner(on) {
    var was = W.owner;
    W.owner = !!on;
    if (!on) {
      if (W.win === 'min') W.win = W._prev || 'open';
      W.bookings = []; W.msgUnseen = {}; W.shopId = ''; W.shop = null;
      hideBanner();
      applyWinLayout();
      syncBadges();
      return;
    }
    try {
      var prevShopId = String(W.shopId || '');
      var selS = selectedOwnerShop(); if (selS) W.shop = selS;
      if (W.shop && W.shop.shopId) W.shopId = String(W.shop.shopId);
      if (prevShopId && prevShopId !== String(W.shopId)) { W.bookings = []; W.bookingsAt = 0; W.days = {}; W.schedKey = ''; W.schedAt = 0; }
    } catch (e0) { }
    if (!W.shopId) return;
    syncBadges();
    if (!was) {
      loadBookings(null, true);
      loadSchedule(W.dateSel, true);
      /* 처음 오너가 되면 저장된 pref 가 closed 가 아닐 때만 미니 창을 자동으로 보여 준다 */
      applyWinLayout(); renderWin(); syncBadges();
    }
  }
  function checkAuth(force) {
    var j = JB(); if (!j || !j.sector || !isLive()) { if (W.owner) setOwner(false); return; }
    var now = Date.now();
    if (!force && W.authBusy) return;
    if (!force && W.authAt && (now - W.authAt) < (W.owner ? 30000 : AUTH_IDLE_MS)) return;
    if (!force && W.authBusy) return;
    W.authAt = now; W.authBusy = true;
    try {
      j.sector.check(function (ok) {
        W.authBusy = false;
        if (ok && bookingsBlocked401()) { setOwner(false); return; }
        if (ok && ownerModeOff410()) { setOwner(false); return; }
        if (ok) {
          try {
            var selS0 = selectedOwnerShop(); if (selS0) W.shop = selS0;
            if (W.shop && W.shop.shopId) W.shopId = String(W.shop.shopId);
          } catch (e0) { }
          setOwner(true);
        } else setOwner(false);
      });
    } catch (e) { W.authBusy = false; }
  }
  function open() { openMini(); }
  function openMini() {
    if (bookingsBlocked401()) return false;
    W.win = 'open';
    savePref({ closed: false });
    ensureWin(); applyWinLayout(); renderWin(); syncBadges();
    if (W.owner) refreshAll(false);
    return true;
  }
  function openFull() {
    if (bookingsBlocked401()) return false;
    W.win = 'max';
    savePref({ closed: false });
    ensureWin(); applyWinLayout(); renderWin(); syncBadges();
    if (W.owner) refreshAll(false);
    return true;
  }
  function minimize() {
    if (W.win === 'max') W._prev = 'max'; else W._prev = 'open';
    W.win = 'min'; applyWinLayout(); syncBadges();
    return true;
  }
  function restoreFromMin() {
    W.win = (W._prev === 'max') ? 'max' : 'open';
    applyWinLayout(); renderWin();
    return true;
  }
  function maximize() {
    if (W.win === 'max') { W.win = 'open'; } else { W.win = 'max'; }
    applyWinLayout(); renderWin();
    return W.win;
  }
  function close() {
    W.win = 'closed';
    savePref({ closed: true });
    applyWinLayout(); hideBanner();
    return true;
  }

  /* =====================================================================
     2단계 확인 모달 + 액션
     ===================================================================== */
  function findBooking(id) {
    id = String(id || '');
    for (var i = 0; i < W.bookings.length; i++) if (String(W.bookings[i].bookingId) === id) return W.bookings[i];
    try {
      var j = JB(); var O = j && j.owner && j.owner.state ? j.owner.state() : null;
      var arr = (O && O.bookings) || [];
      for (var k = 0; k < arr.length; k++) if (String(arr[k].bookingId) === id) return arr[k];
    } catch (e) { }
    return { bookingId: id, status: 'requested', userCard: {}, date: '', time: '', partySize: 1, sectionName: '', itemName: '' };
  }
  function ensureConfirm() {
    var m = el('v389Confirm'); if (m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v389Confirm'; m.hidden = true;
    m.innerHTML = '<div class="v389CfCard" role="dialog" aria-modal="true" aria-labelledby="v389CfTtl"></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeConfirm(); } catch (e0) { } }, false);
    return m;
  }
  function confirmAction(id, act, onOk) {
    try {
      var b = findBooking(id);
      var known = { accept: 1, reject: 1, complete: 1, cancel_approve: 1, cancel_reject: 1 };
      act = known[act] ? String(act) : 'accept';
      W.confirm = { id: String(id), act: act, onOk: onOk };
      var m = ensureConfirm();
      var card = m.querySelector('.v389CfCard');
      var isRej = (act === 'reject' || act === 'cancel_reject');
      var title = '이 예약을 승낙할까요?', okLab = '승낙하기', note = '승낙하면 손님에게 확정 카드가 바로 발송되고 그 시간의 자리가 확정돼요.';
      if (act === 'reject') { title = '이 예약을 거절할까요?'; okLab = '거절하기'; note = '거절하면 손님에게 거절 안내가 바로 전달돼요.'; }
      else if (act === 'cancel_approve') { title = '이 예약의 취소를 승인할까요?'; okLab = '취소 승인하기'; note = '승인하면 예약이 취소되고 손님에게 취소 확정 안내가 바로 전달돼요. 되돌릴 수 없어요.'; }
      else if (act === 'cancel_reject') { title = '취소 요청을 거절할까요?'; okLab = '거절하기'; note = '거절하면 예약이 그대로 유지되고 손님에게 취소가 어렵다는 안내가 전달돼요.'; }
      else if (act === 'complete') { title = '방문 완료로 표시할까요?'; okLab = '완료 처리하기'; note = '완료로 바꾸면 예약이 종료되고 손님 예약 내역에 완료로 표시돼요.'; }
      var menu = (b.sectionName || '예약') + (b.itemName ? ' · ' + b.itemName : '') + (Number(b.durationMin) > 0 ? ' · ' + b.durationMin + '분' : '');
      var html = '<b class="v389CfTtl" id="v389CfTtl">' + esc(title) + '</b>' +
        '<div class="v389CfInfo">' +
          '<div class="v389CfRow">손님 <b>' + esc(bookingName(b)) + '</b></div>' +
          '<div class="v389CfRow">예약 일시 <b>' + esc(b.date || '-') + ' ' + esc(t398(b.time || '')) + '</b>' + (b.endTime && b.endTime !== b.time ? ' ~ ' + esc(t398(b.endTime)) : '') + '</div>' +
          '<div class="v389CfRow">인원 <b>' + esc(String(b.partySize || 1)) + '명</b></div>' +
          '<div class="v389CfRow">메뉴 <b>' + esc(menu) + '</b></div>' +
        '</div>' +
        '<div class="v389CfNote' + (isRej ? ' rej' : '') + '">' + esc(note) + '</div>' +
        (act === 'reject' ? '<textarea class="v389CfMsg" id="v389CfMsg" maxlength="200" placeholder="거절 사유 (선택) · 예: 죄송하지만 그 시간은 마감이에요"></textarea>' : '') +
        '<div class="v389CfBtns"><button type="button" data-v389="cfCancel" id="v389CfCancel">취소</button>' +
        '<button type="button" class="ok' + (isRej ? ' rej' : '') + '" data-v389="cfOk" id="v389CfOk">' + esc(okLab) + '</button></div>';
      card.innerHTML = html;
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeConfirm() {
    var m = el('v389Confirm'); if (m) m.hidden = true;
    W.confirm = null;
  }
  function acceptConfirm() {
    var c = W.confirm; if (!c) return;
    var msgEl = el('v389CfMsg'); var msg = msgEl ? String(msgEl.value || '').trim() : '';
    var act = c.act, id = c.id, cb = c.onOk;
    closeConfirm();
    if (typeof cb === 'function') { try { cb(msg); } catch (e) { } return; }
    doAction(id, act, msg);
  }
  function actionErrText(r, act) {
    var e = r && r.error;
    if (e === 'slot_full') return '그 시간은 정원이 차서 승낙할 수 없어요. 대안 시간을 제안해 주세요';
    if (e === 'slot_closed') return '그 시간은 마감됐어요. 대안 시간을 제안해 주세요';
    if (e === 'conflict') return (r && r.detail === 'bad_transition') ? '이미 처리된 취소 요청이에요' : '이미 처리된 예약이에요';
    if (e === 'bad_fields') return act === 'suggest' ? '제안한 시간대가 마감이거나 없는 시간이에요' : '내용을 다시 확인해 주세요';
    return act === 'accept' ? '승낙하지 못했어요' : (act === 'reject' ? '거절하지 못했어요' : '처리하지 못했어요');
  }
  function doAction(id, act, msg) {
    var a = api(); if (!a || !isLive()) { toast('실서버 연결 후에 할 수 있어요'); return; }
    if (W._acting) return; W._acting = true;
    var extra = {};
    if (act === 'suggest' && msg && typeof msg === 'object') extra = msg;
    else if (act === 'reject' && msg) extra = { message: String(msg).slice(0, 200) };
    a.bookingAction(id, act, extra).then(function (r) {
      W._acting = false;
      if (r && r.ok) {
        var lab = act === 'accept' ? '예약을 승낙했어요 · 확정 카드를 보냈어요' : (act === 'reject' ? '예약을 거절했어요' : (act === 'complete' ? '방문 완료로 표시했어요' : (act === 'suggest' ? '다른 시간을 제안했어요' : (act === 'cancel_approve' ? '취소 요청을 승인했어요 · 예약이 취소됐어요' : (act === 'cancel_reject' ? '취소 요청을 거절했어요 · 예약이 그대로 유지돼요' : '처리했어요')))));
        toast(lab);
        W.counterId = ''; W.counterDraft = { date: '', time: '', msg: '' };
        loadBookings(null, true);
        loadSchedule(W.dateSel, true);
        renderWin();
        syncBadges();
        announceSync415();
      } else { toast(actionErrText(r, act)); }
    }, function () { W._acting = false; toast('처리하지 못했어요'); });
  }
  function submitSuggest(id) {
    var dEl = el('v389CounterDate'), tEl = el('v389CounterTime'), mEl = el('v389CounterMsg');
    var pd = dEl ? String(dEl.value || '') : '', pt = tEl ? String(tEl.value || '') : '', pm = mEl ? String(mEl.value || '').trim() : '';
    if (!validDate(pd) || !validTime(pt)) { toast('제안할 날짜와 시간을 골라 주세요'); return; }
    W.counterDraft = { date: pd, time: pt, msg: pm };
    doAction(id, 'suggest', { proposedDate: pd, proposedTime: pt, message: pm.slice(0, 200) });
  }
  function openChatForBooking(id) {
    var b = findBooking(id);
    if (b && b.roomId) {
      try {
        W.msgUnseen[String(b.roomId)] = null; delete W.msgUnseen[String(b.roomId)];
      } catch (e0) { }
      syncBadges();
      /* v415 ③ 139번: 어느 창에서든 [대화] → 숨겨진 예약 대화방(#v400ChatWin)을 분할 창 위 최상단으로 연다 */
      try {
        var p4 = window.jb400OwnerPip;
        if (p4 && typeof p4.openChat === 'function' && p4.openChat(String(b.roomId))) return;
      } catch (eP4) { }
      try { var j = JB(); if (j && j.room && j.room.open) { j.room.open(String(b.roomId)); return; } } catch (e1) { }
    }
    toast('예약 대화 방을 찾을 수 없어요');
  }

  /* =====================================================================
     채팅 탭 「예약 대화」 섹션
     ===================================================================== */
  function loadMineRooms(force) {
    var a = api(); if (!a || !isLive()) { W.mineRooms = []; return; }
    if (!force && W.mineAt && (Date.now() - W.mineAt) < 15000) return;
    if (W._mineBusy) return;
    W._mineBusy = true; W.mineAt = Date.now();
    a.mineBookings({ limit: 30 }).then(function (r) {
      W._mineBusy = false;
      W.mineRooms = (r && r.ok && Array.isArray(r.items)) ? r.items : [];
      renderChatBookingRooms();
    }, function () { W._mineBusy = false; });
  }
  function avatarSrc389(av) {
    if (!av) return '';
    if (typeof av === 'string') return av;
    if (typeof av === 'object') {
      if (av.type === 'photo' && av.fileId) {
        try { if (window.jb370Avatar && typeof window.jb370Avatar.srcOf === 'function') { var s0 = String(window.jb370Avatar.srcOf(av) || ''); if (s0) return s0; } } catch (e0) { }
        return 'https://june-bee-ai.junseongwon544.workers.dev/ch3/avatars/' + encodeURIComponent(av.fileId) + '?raw=1';
      }
      var ch = String(av.character || 'baseball');
      if (['baseball', 'camera', 'camping', 'coffee', 'cycling', 'music', 'surfing'].indexOf(ch) < 0) ch = 'baseball';
      if (av.type === 'character' || av.character) return 'modules/ch3-avatars/avatar-' + ch + '.webp';
      if (av.src) return String(av.src); if (av.url) return String(av.url);
    }
    return '';
  }
  function shopCover389(shopId) {
    shopId = String(shopId || ''); if (!shopId) return '';
    try { if (W.shopCovers && W.shopCovers[shopId]) return W.shopCovers[shopId]; } catch (eC) { }
    try {
      var j = JB(); var S = (j && j.book && j.book.state) ? j.book.state() : null; var list = (S && Array.isArray(S.shops)) ? S.shops : [];
      for (var i = 0; i < list.length; i++) if (list[i] && String(list[i].shopId) === shopId) { var cv = list[i].cover || (list[i].photos && list[i].photos[0]) || list[i].thumb || ''; if (cv) return cv; }
    } catch (e0) { }
    try { var bb = window.jb385Booking; if (bb && bb.readLocalShop) { var lc = bb.readLocalShop(shopId); if (lc && lc.cover) return lc.cover; } } catch (e1) { }
    return '';
  }
  function fetchShopCover389(shopId) {
    shopId = String(shopId || ''); if (!shopId) return;
    W._covReq = W._covReq || {}; if (W._covReq[shopId]) return;
    var j = JB(); var apiB = (j && j.api) ? j.api : (j && j.book && j.book.api ? j.book.api : null); if (!apiB || !apiB.shopGet) return;
    W._covReq[shopId] = 1;
    try {
      apiB.shopGet(shopId).then(function (r) {
        var sh = r && r.ok ? (r.shop || r) : null;
        var cv = sh && (sh.cover || (sh.photos && sh.photos[0]) || sh.thumb);
        if (cv) { W.shopCovers = W.shopCovers || {}; W.shopCovers[shopId] = String(cv); lastCbrSig = ''; renderChatBookingRooms(true); }
        else W._covReq[shopId] = 0;
      }, function () { W._covReq[shopId] = 0; });
    } catch (e2) { W._covReq[shopId] = 0; }
  }
  function guestProfile389(uid) {
    var st = ch3State() || {}; var uidS = String(uid || ''); var prof = null;
    try {
      if (uidS && st.profileCache && st.profileCache[uidS]) prof = st.profileCache[uidS];
      if (!prof && uidS && st.friends) for (var i = 0; i < st.friends.length; i++) if (st.friends[i] && String(st.friends[i].userId) === uidS) { prof = st.friends[i]; break; }
      if (!prof && uidS && st.rooms) for (var j = 0; j < st.rooms.length; j++) { var r = st.rooms[j]; if (r && r.peer && String(r.peer.userId) === uidS) { prof = r.peer; break; } }
    } catch (e0) { }
    return prof;
  }
  function rowTime389(ms) {
    try {
      ms = Number(ms) || 0; if (!ms) return '';
      var d = new Date(ms); var now = new Date();
      if (d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth() && d.getDate() === now.getDate()) return pad2(d.getHours()) + ':' + pad2(d.getMinutes());
      return (d.getMonth() + 1) + '/' + d.getDate();
    } catch (e) { return ''; }
  }
  function branchLabelOf(shopId, shopName) {
    var arr = ownerShopsArr();
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || '') === String(shopId || '')) return (i + 1) + '호점';
    var nm = String(shopName || '').trim(); if (!nm) return '';
    return nm.length > 6 ? nm.slice(0, 6) : nm;
  }
  /* v419: 영수증 카드 메시지([[JBRECEIPT]]{json})는 목록 미리보기에서 마커 뒤 JSON 을 감춘다 */
  function prevClean419(txt) {
    var s = String(txt || ''); var ix = s.indexOf('[[JBRECEIPT]]');
    if (ix < 0) return s.slice(0, 120);
    var head = s.slice(0, ix).replace(/\s+$/, '');
    return (head ? head + ' ' : '') + '· 영수증 카드';
  }
  function chatBookingItems() {
    var hid = hiddenMap();
    var out = [];
    if (W.owner && W.bookings && W.bookings.length) {
      /* v415: 가게 탭 방 목록도 선택한 지점 기준(전체 지점이면 모두) */
      var ownList415 = shopScoped415(W.bookings);
      for (var i = 0; i < ownList415.length; i++) {
        var b = ownList415[i]; if (!b || !b.roomId) continue;
        if (['rejected', 'cancelled'].indexOf(b.status) >= 0 && (Date.now() - (Number(b.updatedAt) || 0)) > 7 * 86400000) continue;
        var gprof = guestProfile389(b.userUid || b.userId);
        var gnm = (gprof && gprof.nickname) || bookingName(b);
        var gav = avatarSrc389((gprof && gprof.avatar) || b.userAvatar || (b.userCard && b.userCard.avatar));
        var rid = String(b.roomId); var last = W.msgLast[rid] || null;
        var prev = (last && last.text) ? prevClean419(String(last.text)) : ((b.date || '') + ' ' + (b.time || '') + ' · ' + (b.partySize || 1) + '명' + (b.itemName ? ' · ' + b.itemName : ''));
        var at = Math.max(Number(last && last.at) || 0, Number(b.updatedAt) || Number(b.createdAt) || 0);
        out.push({ roomId: rid, bookingId: String(b.bookingId || ''), name: gnm, displayName: gnm, avatarSrc: gav, status: String(b.status || ''), date: b.date, time: b.time, party: b.partySize, preview: prev, unread: W.msgUnseen[rid] ? 1 : (Number(b.unread || b.unreadCount || 0) || 0), at: at, mine: false, shopId: String(shopIdOfBooking415(b) || ''), shopName: String(b.shopName || ''), branch: branchLabelOf(shopIdOfBooking415(b) || '', b.shopName || ''), itemName: String(b.itemName || b.sectionName || ''), updatedAt: Number(b.updatedAt) || Number(b.createdAt) || 0 });
      }
    }
    if (W.mineRooms && W.mineRooms.length) {
      for (var k = 0; k < W.mineRooms.length; k++) {
        var m = W.mineRooms[k]; if (!m || !m.roomId) continue;
        if (hid[String(m.bookingId)]) continue;
        if (['rejected', 'cancelled'].indexOf(m.status) >= 0 && (Date.now() - (Number(m.updatedAt) || 0)) > 7 * 86400000) continue;
        var rid2 = String(m.roomId); var last2 = W.msgLast[rid2] || null;
        var lastMsg = m.lastMessage ? (typeof m.lastMessage === 'string' ? m.lastMessage : (m.lastMessage.preview || m.lastMessage.text || '')) : '';
        var prev2 = (last2 && last2.text) ? prevClean419(String(last2.text)) : (lastMsg ? prevClean419(lastMsg) : ((m.date || '') + ' ' + (m.time || '') + ' · ' + (m.partySize || 1) + '명' + (m.itemName ? ' · ' + m.itemName : '')));
        var cov = m.shopCover || m.shopPhoto || m.shopThumb || shopCover389(m.shopId);
        if (!cov && m.shopId) fetchShopCover389(m.shopId);
        var at2 = Math.max(Number(last2 && last2.at) || 0, Number(m.lastMessageAt) || Number(m.updatedAt) || Number(m.createdAt) || 0);
        out.push({ roomId: rid2, name: m.shopName || '예약 대화', displayName: m.shopName || '예약 대화', avatarSrc: cov, status: String(m.status || ''), date: m.date, time: m.time, party: m.partySize, preview: prev2, unread: Number(m.unread || m.unreadCount || m.userUnread || 0) || 0, at: at2, mine: true, itemName: String(m.itemName || m.sectionName || ''), updatedAt: Number(m.updatedAt) || Number(m.createdAt) || 0 });
      }
    }
    /* roomId 중복 제거 + 최신순 + 최대 8개 — v415 ①: 미처리(new) 방을 최상단에 우선 노출 */
    function pendRank415(b) { var s = String(b && b.status || ''); return (s === 'requested' || s === 'counter_proposed' || s === 'cancel_requested') ? 0 : 1; }
    out.sort(function (x, y) { var rx = pendRank415(x), ry = pendRank415(y); if (rx !== ry) return rx - ry; return (y.at || 0) - (x.at || 0); });
    var seen = {}, res = [];
    for (var z = 0; z < out.length && res.length < 8; z++) { if (seen[out[z].roomId]) continue; seen[out[z].roomId] = 1; res.push(out[z]); }
    return res;
  }
  function chatBookingRowHtml(it) {
    var chip = ''; var stt = String(it.status || '');
    /* 상태 칩은 승인됨/거절됨만 작은 칩으로 */
    if (stt === 'cancel_requested') chip = '<span class="v393ChatChip pending">취소 요청</span>';
    else if (stt === 'requested' || stt === 'counter_proposed') chip = '<span class="v393ChatChip pending">새 요청</span>';
    else if (stt === 'approved') chip = '<span class="v393ChatChip approved">승인됨</span>';
    else if (stt === 'rejected') chip = '<span class="v393ChatChip rejected">거절됨</span>';
    var av;
    if (it.avatarSrc) av = '<span class="ch3-av ch3-av-photo v393BkAv"><img src="' + esc(it.avatarSrc) + '" alt="" loading="lazy"></span>';
    else av = '<span class="ch3-av v393BkAv"><span class="v393BkAvInit">' + esc(String(it.displayName || '예').charAt(0)) + '</span></span>';
    var badge = (it.unread > 0) ? '<span class="ch3-unread">' + (it.unread > 99 ? '99+' : it.unread) + '</span>' : '';
    /* v420 146번: 1호점 / 2호점 배지를 카드 왼쪽 아바타 쪽으로 옮겨 카드 안 1호점 1줄을 없앤다 */
    var brChip = (W.owner && it.branch) ? '<em class="v396BranchChip v420AvBranch" data-branch="' + esc(it.branch) + '">' + esc(it.branch) + '</em>' : '';
    var avWrap = '<span class="v393BkAvWrap">' + av + brChip + '</span>';
    return '<div class="ch3-room v393BkRoomRow" data-v393-bkroom="' + esc(it.roomId) + '" role="button" tabindex="0" aria-label="' + esc(it.displayName) + ' 예약 대화방">' + avWrap +
      '<div class="ch3-roommid"><div class="ch3-roomtop"><b>' + esc(it.displayName) + '</b>' + chip + '<span class="ch3-time">' + esc(rowTime389(it.at)) + '</span></div>' +
      '<div class="ch3-roomsub">' + esc(it.preview || '') + '</div></div>' +
      '<div class="ch3-roomright">' + badge + '</div></div>';
  }
  /* v393 74번-11: 일반 BeeChat 채팅 목록에 예약 대화방도 같은 스타일로 섞어 보여 준다 (ch3-messenger chatsHtml 이 호출) */
  function chatBookingRows() {
    var items = chatBookingItems(); var out = [];
    for (var i = 0; i < items.length; i++) out.push({ roomId: items[i].roomId, at: Number(items[i].at) || 0, html: chatBookingRowHtml(items[i]) });
    return out;
  }
  function chatRoomsSig(items) {
    var p = []; for (var i = 0; i < items.length; i++) p.push([items[i].roomId, items[i].bookingId || '', items[i].status, items[i].displayName, items[i].preview, items[i].unread, items[i].at, String(items[i].avatarSrc || '').slice(-24)]);
    return JSON.stringify(p);
  }
  var lastCbrSig = '';
  function renderChatBookingRooms(force) {
    try {
      var st = ch3State();
      if (!st || !st.open || st.view !== 'tabs' || st.tab !== 'chats' || st.sheet) return;
      var items = chatBookingItems();
      var sig = chatRoomsSig(items);
      if (!force && sig === lastCbrSig) return;
      lastCbrSig = sig;
      try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.render === 'function') JB_CH3_MESSENGER.render(); } catch (eR) { }
    } catch (e) { }
  }
  function ensureChatBookingRooms() {
    try {
      var st = ch3State();
      if (!st || !st.open || st.view !== 'tabs' || st.tab !== 'chats' || st.sheet) return;
      loadMineRooms(false);
      renderChatBookingRooms(false);
    } catch (e) { }
  }
  function noteRoomSeen(roomId) {
    roomId = String(roomId || ''); if (!roomId) return;
    if (W.msgUnseen && W.msgUnseen[roomId]) { delete W.msgUnseen[roomId]; }
    syncBadges();
  }
  function noteRoomLast(roomId, text, at) {
    roomId = String(roomId || ''); if (!roomId) return;
    if (text) W.msgLast[roomId] = { text: String(text).slice(0, 120), at: Number(at) || Date.now() };
  }

  /* =====================================================================
     클릭 위임
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var t = tg.closest('[data-v389]'); if (!t) return;
      var act = t.getAttribute('data-v389');
      if (act === 'cbr') { ev.preventDefault(); ev.stopPropagation(); var rid = t.getAttribute('data-room') || ''; if (rid) { try { var p4c = window.jb400OwnerPip; if (p4c && typeof p4c.openChat === 'function' && p4c.openChat(rid)) return; } catch (eP4c) { } try { var j = JB(); if (j && j.room && j.room.open) j.room.open(rid); } catch (e0) { } } return; }
      if (W.win === 'closed' && act !== 'openwin') { /* closed 상태 버튼 없음 */ }
      if (act === 'min') { ev.preventDefault(); ev.stopPropagation(); minimize(); return; }
      if (act === 'max') { ev.preventDefault(); ev.stopPropagation(); maximize(); return; }
      if (act === 'close') { ev.preventDefault(); ev.stopPropagation(); close(); return; }
      if (act === 'view') {
        ev.preventDefault(); ev.stopPropagation();
        var vv = (t.getAttribute('data-v') === 'calendar') ? 'calendar' : 'today';
        if (vv === 'today' && W.dateSel !== todayStr()) { W.dateSel = todayStr(); W.slotFilter = ''; W.statusFilter = 'all'; loadSchedule(W.dateSel, false); }
        W.view = vv; renderWin(); return;
      }
      if (act === 'prev' || act === 'next') {
        ev.preventDefault(); ev.stopPropagation();
        var dir = act === 'next' ? 1 : -1;
        if (W.view === 'calendar') {
          var cm = parseYmd(W.calMonth || (todayStr().slice(0, 7) + '-01'));
          cm.setMonth(cm.getMonth() + dir);
          W.calMonth = ymd(new Date(cm.getFullYear(), cm.getMonth(), 1));
          renderWin();
        } else {
          var d = parseYmd(W.dateSel); d.setDate(d.getDate() + dir); W.dateSel = ymd(d); W.slotFilter = '';
          loadSchedule(W.dateSel, false); renderWin();
        }
        return;
      }
      if (act === 'refresh') { ev.preventDefault(); ev.stopPropagation(); refreshAll(true); toast('예약 현황을 새로고침했어요'); return; }
      if (act === 'day') {
        ev.preventDefault(); ev.stopPropagation();
        var ds = t.getAttribute('data-d') || ''; if (!validDate(ds)) return;
        W.dateSel = ds; W.view = 'today'; W.slotFilter = ''; W.statusFilter = 'all';
        loadSchedule(ds, false); renderWin(); return;
      }
      if (act === 'slot') { ev.preventDefault(); ev.stopPropagation(); var tm = t.getAttribute('data-time') || ''; W.slotFilter = (W.slotFilter === tm) ? '' : tm; renderWin(); return; }
      if (act === 'shopchip') {
        ev.preventDefault(); ev.stopPropagation();
        var sidC = t.getAttribute('data-id') || '';
        if (!sidC) { W.shopFilter = ''; loadBookings(null, true); renderWin(); syncBadges(); return; }
        W.shopFilter = sidC;
        var arrC = ownerShopsArr(); var hitC = null;
        for (var ic = 0; ic < arrC.length; ic++) if (arrC[ic] && String(arrC[ic].shopId || arrC[ic]._draftId || '') === sidC) { hitC = arrC[ic]; break; }
        /* v438 P0: 지점 전환은 단일 경로(jb406Ux.setShop)로 — W389 · 오너 모드 · POS · 테마가 같은 shopId 를 본다 */
        var switched = false;
        if (hitC && window.jb406Ux && typeof window.jb406Ux.setShop === 'function') { try { switched = window.jb406Ux.setShop(sidC, 'v389chip') !== false; } catch (eSC0) { switched = false; } }
        if (!switched) { if (hitC) setShop(hitC); else { loadBookings(null, true); renderWin(); syncBadges(); } }
        return;
      }
      if (act === 'sfilter') { ev.preventDefault(); ev.stopPropagation(); W.statusFilter = t.getAttribute('data-f') || 'all'; renderWin(); try { if (window.jb421Ux && typeof window.jb421Ux.onBookingFilter === 'function') window.jb421Ux.onBookingFilter(W.statusFilter, 'v389'); } catch (e421sf) { } return; }
      if (act === 'accept') { ev.preventDefault(); ev.stopPropagation(); var aid = t.getAttribute('data-id') || ''; confirmAction(aid, 'accept', function () { doAction(aid, 'accept'); }); return; }
      if (act === 'reject') { ev.preventDefault(); ev.stopPropagation(); var rid2 = t.getAttribute('data-id') || ''; confirmAction(rid2, 'reject', function (msg) { doAction(rid2, 'reject', msg); }); return; }
      if (act === 'complete') { ev.preventDefault(); ev.stopPropagation(); var cid = t.getAttribute('data-id') || ''; confirmAction(cid, 'complete', function () { doAction(cid, 'complete'); }); return; }
      /* v416 ③: 취소 승인 · 취소 거절도 승낙·거절과 같은 2단계 확인창을 거친다 */
      if (act === 'cancelApprove') { ev.preventDefault(); ev.stopPropagation(); var caid = t.getAttribute('data-id') || ''; confirmAction(caid, 'cancel_approve', function () { doAction(caid, 'cancel_approve'); }); return; }
      if (act === 'cancelReject') { ev.preventDefault(); ev.stopPropagation(); var crid = t.getAttribute('data-id') || ''; confirmAction(crid, 'cancel_reject', function () { doAction(crid, 'cancel_reject'); }); return; }
      if (act === 'suggest') {
        ev.preventDefault(); ev.stopPropagation();
        var sid = t.getAttribute('data-id') || ''; var sb = findBooking(sid);
        W.counterId = (W.counterId === sid) ? '' : sid;
        W.counterDraft = { date: (sb.proposedDate || sb.date || todayStr()), time: (sb.proposedTime || sb.time || '10:00'), msg: (sb.proposedNote || '') };
        renderWin(); return;
      }
      if (act === 'suggestClose') { ev.preventDefault(); ev.stopPropagation(); W.counterId = ''; renderWin(); return; }
      if (act === 'suggestGo') { ev.preventDefault(); ev.stopPropagation(); submitSuggest(t.getAttribute('data-id') || ''); return; }
      if (act === 'chat') { ev.preventDefault(); ev.stopPropagation(); openChatForBooking(t.getAttribute('data-id') || ''); return; }
      if (act === 'cfCancel') { ev.preventDefault(); ev.stopPropagation(); closeConfirm(); return; }
      if (act === 'cfOk') { ev.preventDefault(); ev.stopPropagation(); acceptConfirm(); return; }
      if (act === 'bnok') { ev.preventDefault(); ev.stopPropagation(); confirmBanner(); return; }
      if (act === 'bnx') { ev.preventDefault(); ev.stopPropagation(); hideBanner(); return; }
      if (act === 'openwin') { ev.preventDefault(); ev.stopPropagation(); try { var om = el('v381OwnerModal'); if (om) om.hidden = true; } catch (eOm) { } openMini(); return; }
    } catch (e) { }
  }
  function onDocInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.id) return;
      if (tg.id === 'v389CounterDate') W.counterDraft.date = String(tg.value || '');
      else if (tg.id === 'v389CounterTime') W.counterDraft.time = String(tg.value || '');
      else if (tg.id === 'v389CounterMsg') W.counterDraft.msg = String(tg.value || '');
    } catch (e) { }
  }
  function onKey(ev) {
    try {
      if (ev && (ev.key === 'Escape' || ev.keyCode === 27)) {
        var m = el('v389Confirm'); if (m && !m.hidden) { closeConfirm(); }
      }
    } catch (e) { }
  }

  /* =====================================================================
     tick
     ===================================================================== */
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { checkAuth(false); } catch (e0) { }
    if (W.owner) {
      if (!W.pollAt || (Date.now() - W.pollAt) >= POLL_MS) { try { pollNow(); } catch (e1) { } }
      try {
        var j = JB(); var rm = el('v381RoomModal');
        if (rm && !rm.hidden && j && j.room && j.room.state) {
          var rid = String(j.room.state().roomId || '');
          if (rid && W.msgUnseen[rid]) { delete W.msgUnseen[rid]; syncBadges(); }
        }
      } catch (e2) { }
      try { ensureTabBadge(); syncBadges(); } catch (e3) { }
    }
    try { ensureChatBookingRooms(); } catch (e4) { }
    try { if (W._bannerOpen) positionHoldBanner417(); } catch (e4b) { }
    try {
      /* 오너 모드 탭/버튼에 배지·문구가 다시 그려진 직후에도 유지 */
      var ob = el('v389OpenWinBtn');
      if (ob) { var bd = el('v389OpenWinBadge'); if (bd) paintDualBadge(bd, W.owner ? unseenMsgCount() : 0, W.owner ? pendingCount() : 0); }
    } catch (e5) { }
  }

  function init() {
    try { loadPref(); } catch (e0) { }
    try { injectCss(); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, false); } catch (e2) { }
    try {
      /* v393: 채팅 탭 목록에 섞인 예약 대화방 행 → 예약 1:1 대화방 열기 */
      document.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target; var row = (tg && tg.closest) ? tg.closest('[data-v393-bkroom]') : null;
          if (!row) return;
          try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
          var rid = row.getAttribute('data-v393-bkroom') || ''; if (!rid) return;
          /* v416 ③: 예약 대화방 창이 최소화돼 있으면 [가게] 탭에서 방을 누르는 즉시 복원·최상위 오픈 */
          try { var p4 = window.jb400OwnerPip; if (p4 && typeof p4.openChat === 'function' && p4.openChat(rid)) return; } catch (eP4) { }
          try { var j = JB(); if (j && j.room && j.room.open) j.room.open(rid); } catch (e1) { }
        } catch (e2) { }
      }, true);
    } catch (eCap) { }
    try { document.addEventListener('keydown', function (ev) { try { if (!ev || ev.key !== 'Enter') return; var tg = ev.target; var row = (tg && tg.closest) ? tg.closest('[data-v393-bkroom]') : null; if (!row) return; ev.preventDefault(); var rid = row.getAttribute('data-v393-bkroom') || ''; var p4k = window.jb400OwnerPip; if (rid && p4k && typeof p4k.openChat === 'function' && p4k.openChat(rid)) return; var j = JB(); if (rid && j && j.room && j.room.open) j.room.open(rid); } catch (eK) { } }, false); } catch (eKey) { }
    try { document.addEventListener('input', onDocInput, true); } catch (e3) { }
    try { document.addEventListener('keydown', onKey, false); } catch (e4) { }
    try {
      document.addEventListener('visibilitychange', function () {
        try { if (document.hidden) return; W.authAt = 0; checkAuth(true); if (W.owner) { refreshAll(false); loadBookings(null, true); } } catch (eV) { }
      });
    } catch (e5) { }
    try { window.addEventListener('resize', function () { try { applyWinLayout(); } catch (eR) { } }); } catch (e6) { }
    try { ensureWin(); applyWinLayout(); } catch (e7) { }
    try { setTimeout(function () { try { checkAuth(true); } catch (e8) { } }, 600); } catch (e9) { }
    try { setTimeout(function () { try { checkAuth(true); } catch (e10) { } }, 2200); } catch (e11) { }
    try { setInterval(tick, 500); } catch (e12) { }
  }

  window.jb389OwnerWin = {
    version: VERSION,
    state: function () { return W; },
    isOwner: function () { return !!W.owner; },
    open: open, openMini: openMini, openFull: openFull, minimize: minimize, maximize: maximize, close: close,
    restore: restoreFromMin, refreshPill: refreshPill, pillShouldShow: pillShouldShow, setShop: setShop, noteRoomSeen: noteRoomSeen, noteRoomLast: noteRoomLast,
    applyWinLayout: applyWinLayout, savePref: savePref,
    refresh: refreshAll, refreshBookings: function () { loadBookings(null, true); },
    pollNow: pollNow, checkAuth: checkAuth,
    confirmAction: confirmAction, closeConfirm: closeConfirm,
    badges: { total: badgeTotal, pending: pendingCount, pendingAll: pendingAllCount, unseen: unseenMsgCount, shopUnread: bookingChatUnread, sync: syncBadges },
    summary: summaryFor, summaryLine: summaryLine,
    pendingAll: pendingAllList, dayTag: dayTag415, shopIdOfBooking: shopIdOfBooking415, shopIdByName: shopIdByName415,
    grouped: grouped421, isNewStatus: bkNew421, isClosedStatus: bkClosed421, shopScoped: shopScoped415,
    _setFilter: function (f) { W.statusFilter = String(f || 'all'); try { renderWin(); } catch (e0) { } return W.statusFilter; },
    alerts: function () { return W.alertLog; },
    showHoldBanner: function (title, body, ctx) { var c = ctx || {}; c.kind = 'hold_reminder'; return alertOwner(title || '예약 요청 응답 마감 5분 전이에요', body || '예약 요청에 20분 안에 응답하지 않으면 자동 취소돼요. 5분 남았어요.', c); },
    alertAudio: { urls: OWNER_ALERT_MP3, phrases: OWNER_ALERT_PHRASE_415, voice: OWNER_VOICE_B, log: function () { return (W.alertAudioLog || []).slice(); }, last: function () { return W.lastSpeech415 || null; }, stop: stopAlertAudio415 },
    _speak: speakOwner398, _playAlertMp3: playAlertMp3_415,
    chatRooms: { items: chatBookingItems, rows: chatBookingRows, rowHtml: chatBookingRowHtml, render: renderChatBookingRooms, reload: function () { loadMineRooms(true); }, sig: function () { return chatRoomsSig(chatBookingItems()); } },
    _setDate: function (d) { if (validDate(d)) { W.dateSel = d; W.view = 'today'; renderWin(); loadSchedule(d, false); return true; } return false; },
    _setView: function (v) { W.view = (v === 'calendar') ? 'calendar' : 'today'; renderWin(); return W.view; },
    _render: renderWin
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
