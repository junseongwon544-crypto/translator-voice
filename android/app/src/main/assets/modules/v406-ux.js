/* =====================================================================
   v406 UX — 실기기 피드백 10건 (원준성 님 2026-12-31 확정)
   ---------------------------------------------------------------------
   · ① 오너 모드 BeeChat [가게] 전용 탭 분리 — 오너/포스 모드에서 하단 탭 [친구 | 채팅 | 가게 | 단체방]
        · [가게] 탭 = 예약/문의 샵 메시지만 모아 개인 채팅과 분리 (일반 여행자 화면에서는 숨김 · 변경 없음)
        · 일반 여행자: 기존 BeeChat(친구 | 채팅 | 단체방 | HoneyWay) 그대로
   · ② 가게별 고유 색상 코딩 + 이름 앞 고정 번호(1. · 2. · 3. · 4.)
        · 1번 #2563EB/#EFF6FF · 2번 #D97706/#FEFCE8 · 3번 #059669/#ECFDF5 · 4번 #7C3AED/#F5F3FF
        · 예약 현황 가게 칩 클릭 시 고유 색 점등 · 예약 카드 · HoneyWay 오너 리스트 · BeeChat [가게] 방 카드
          바탕색을 연한 파스텔 고유 색으로 통일
        · 예약 현황 · HoneyWay · 오너 모드 상단 가게 이름 앞에 항상 고정 번호(1. 스파 …)
   · ③ 오너 달력 다중 날짜 선택 일괄 등록 — [영업일 다중 선택] · [휴무일 다중 선택] 분리
        · 영업일: 달력에서 여러 날을 골라 지금 편집 중인 시간표·정원·브레이크 타임을 한 번에 저장/적용
        · 휴무일: 별도 모드에서 여러 날을 골라 휴무 지정/해제를 한 번에
   · ④ [미리 보기] 화면 맨 아래 [업로드] — 현재 편집 중인 가게 정보를 저장·업로드한 뒤
        유저 모드 HoneyWay 화면에서 내 가게가 바로 반영됐는지 확인(내 가게 상세 열기)
   · ⑤ 1번~4번 가게 전환 전역 연동 — 예약 현황 · HoneyWay · 오너 모드 세 창이 단일 공용 상태(jb406Ux.setShop)
        와 이벤트(jb406shop)로 동시에 같은 가게로 동기화
   · ⑥ 예약 현황 달력 날짜 선택 시 오너 설정 정보 — 휴무 여부 · 운영 시간표 · 정원/잔여 · 브레이크 타임
   · ⑦ 하단 작업 표시줄 [메인] 버튼 — 1탭으로 유저들이 보는 HoneyWay 첫 화면(목록)으로 이동
   · ⑧ BeeChat 단독 전체 화면(오너/포스 모드) 상단 —(숨기기) · ❐(창 크기 줄이기) 버튼 상시 노출
   · ⑨ [핸즈프리] 정중앙 큰 번역문(#v405Cap) 바로 위에 내가 말한 원문(STT 인식 결과 · #input) 작게 병기
   · ⑩ 오너 모드 사장 인증 30분 유지 — 창 최소화·닫았다 열기·지점 전환에도 사장 모드 유지,
        마지막 조작 후 30분 무조작 또는 앱 완전 재시작(또는 상단 자물쇠 수동 잠금) 시에만 직원 모드
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems v402-loader 가 v402-tablet-desktop.js · v405-ux.js 다음에 불러온다.
   · 신규 API: window.jb406Ux
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb406Ux) return;

  var VERSION = 406;
  var LOCK_IDLE_MS = 30 * 60 * 1000;   /* ⑩ 사장 모드 무조작 자동 잠금 30분 */
  var PALETTE = [
    { main: '#2563EB', bg: '#EFF6FF', border: '#BFDBFE', ink: '#1D4ED8' },
    { main: '#D97706', bg: '#FEFCE8', border: '#FDE68A', ink: '#B45309' },
    { main: '#059669', bg: '#ECFDF5', border: '#A7F3D0', ink: '#047857' },
    { main: '#7C3AED', bg: '#F5F3FF', border: '#DDD6FE', ink: '#6D28D9' }
  ];
  var WD = ['일', '월', '화', '수', '목', '금', '토'];

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function hasCls(n, c) { try { return !!(n && n.classList && n.classList.contains(c)); } catch (e) { return false; } }
  function addCls(n, c) { try { if (n && n.classList && c && !n.classList.contains(c)) n.classList.add(c); } catch (e) { } }
  function rmCls(n, c) { try { if (n && n.classList && c && n.classList.contains(c)) n.classList.remove(c); } catch (e) { } }
  function setAttr(n, k, v) { try { if (n && n.getAttribute(k) !== String(v)) n.setAttribute(k, String(v)); } catch (e) { } }
  function setText(n, t) { try { if (n && n.textContent !== String(t)) n.textContent = String(t); } catch (e) { } }
  function setHtml(n, html, sig) { try { if (!n) return; if (n.getAttribute('data-v406-sig') === sig) return; n.innerHTML = html; n.setAttribute('data-v406-sig', sig); } catch (e) { } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function parseYmd(s) { var p = String(s || '').split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function validDate(s) { return /^\d{4}-\d{2}-\d{2}$/.test(String(s || '')); }
  function validTime(s) { return /^([01]\d|2[0-3]):[0-5]\d$/.test(String(s || '')); }
  function fmtDate(ds) { try { var d = parseYmd(ds); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 (' + WD[d.getDay()] + ')'; } catch (e) { return String(ds || ''); } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }

  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function W389State() { try { var w = W389(); return (w && w.state) ? w.state() : null; } catch (e) { return null; } }
  function P400() { try { return window.jb400OwnerPip || null; } catch (e) { return null; } }
  function T402() { try { return window.jb402TabletDesktop || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = CH3(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }

  /* 오너/포스 모드 여부 — 일반 여행자 화면과 구분. v416 ②: 오너 모드 토글 OFF 면 사장님 계정이어도 일반 유저 모드 */
  function ownerModeOff416() {
    try { if (window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function' && !window.jb410OwnerMode.isOn()) return true; } catch (e0) { }
    return false;
  }
  function isOwnerPos() {
    if (ownerModeOff416()) return false;
    try { var t = T402(); if (t && t.isAuthed && t.isAuthed()) return true; } catch (e0) { }
    try { var p = P400(); if (p && p.isAuthed && p.isAuthed()) return true; } catch (e1) { }
    try { var j = J381(); if (j && j.sector && j.sector.isAuthed && j.sector.isAuthed()) return true; } catch (e2) { }
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  가게 목록 · 고유 색 · 고정 번호
   * ------------------------------------------------------------------ */
  function oShops() { var O = OState(); return (O && Array.isArray(O.shops)) ? O.shops : []; }
  function shopKeyOf(s) { return String((s && (s.shopId || s._draftId)) || ''); }
  function shopKeyById(shopId) {
    shopId = String(shopId || ''); if (!shopId) return '';
    var a = oShops();
    for (var i = 0; i < a.length; i++) { var s = a[i] || {}; if (String(s.shopId || '') === shopId) return shopId; if (String(s._draftId || '') === shopId) return shopId; }
    return shopId;
  }
  function shopIndexById(shopId) {
    shopId = String(shopId || ''); if (!shopId) return 0;
    var a = oShops();
    for (var i = 0; i < a.length; i++) { var s = a[i] || {}; if (shopId && (String(s.shopId || '') === shopId || String(s._draftId || '') === shopId)) return i + 1; }
    return 0;
  }
  function palOf(idx) { if (!(idx >= 1)) return null; return PALETTE[(idx - 1) % PALETTE.length]; }
  function cNum(idx) { return idx >= 1 ? (((idx - 1) % PALETTE.length) + 1) : 0; }
  function clsOf(idx) { var c = cNum(idx); return c ? ('v406C' + c) : 'v406C0'; }
  function shopById(shopId) {
    shopId = String(shopId || ''); if (!shopId) return null;
    var a = oShops();
    for (var i = 0; i < a.length; i++) { var s = a[i] || {}; if (String(s.shopId || '') === shopId || String(s._draftId || '') === shopId) return s; }
    return null;
  }
  function baseNameOf(shop, idx) { var nm = String((shop && shop.name) || '').trim(); return nm || (idx ? (idx + '번 가게') : '내 가게'); }
  function shopLabel(shop, idx) {
    if (typeof shop === 'string') { idx = shopIndexById(shop); shop = shopById(shop); }
    if (!shop) return '';
    if (!idx) idx = shopIndexById(shopKeyOf(shop));
    var nm = baseNameOf(shop, idx);
    return idx ? (idx + '. ' + nm) : nm;
  }
  function currentShop() {
    var O = OState(); var s = (O && (O.shop || (O.shops && O.shops[0]))) || null;
    if (!s) { var w = W389State(); s = (w && w.shop) || null; }
    return s;
  }
  function bookingShopId(bkId) {
    var W = W389State(); if (!W) return '';
    var arr = W.bookings || [];
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === String(bkId)) return String(arr[i].shopId || '');
    return '';
  }
  function closedDatesOf(O) {
    try {
      if (O && O.form && Array.isArray(O.form.closedDates)) return O.form.closedDates;
      var sh = O && (O.form || O.shop); if (sh && Array.isArray(sh.closedDates)) return sh.closedDates;
    } catch (e) { }
    return [];
  }

  var S = {
    started: false, obs: {},
    multi: { mode: '', dates: {}, err: '' }, multiBusy: false,
    uploadBusy: false, uploadShopId: '', uploadSig: '',
    ownerUnlocked: false, lockAt: 0, lockLog: [],
    capSrc: '', capSrcOverride: '',
    shopTabSig: '', ch3Small: false, mainAt: 0, lastShopId: ''
  };

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var out = [];
    out.push('.v406C1{--v406Main:#2563EB;--v406Bg:#EFF6FF;--v406Border:#BFDBFE;--v406Ink:#1D4ED8}');
    out.push('.v406C2{--v406Main:#D97706;--v406Bg:#FEFCE8;--v406Border:#FDE68A;--v406Ink:#B45309}');
    out.push('.v406C3{--v406Main:#059669;--v406Bg:#ECFDF5;--v406Border:#A7F3D0;--v406Ink:#047857}');
    out.push('.v406C4{--v406Main:#7C3AED;--v406Bg:#F5F3FF;--v406Border:#DDD6FE;--v406Ink:#6D28D9}');
    out.push('.v406C0{--v406Main:#64748B;--v406Bg:#F8FAFC;--v406Border:#E2E8F0;--v406Ink:#334155}');
    /* ② 예약 현황 가게 칩 — 고유 색 점등 */
    out.push('#v389ShopChips .v396ShopChip.v406ShopChip:not(.on){background:var(--v406Bg) !important;color:var(--v406Ink) !important;border-color:var(--v406Border) !important}');
    out.push('#v389ShopChips .v396ShopChip.v406ShopChip.on{background:var(--v406Main) !important;color:#FFFFFF !important;border-color:var(--v406Main) !important;box-shadow:0 2px 8px rgba(15,23,42,.22)}');
    out.push('#v389ShopChips .v396ShopChip.v406ShopChip.on .v396ShopChipBadge{background:#FFFFFF !important;color:var(--v406Main) !important}');
    out.push('html[data-theme="dark"] #v389ShopChips .v396ShopChip.v406ShopChip:not(.on){background:rgba(128,128,128,.12) !important;color:var(--v406Main) !important;border-color:var(--v406Main) !important}');
    /* v416 ④ 지점 버튼(1번 가게 · 2번 가게 …) 숫자 배지 — 버튼 오른쪽 위 모서리에 반쯤 물린 원형 빨간 배지 */
    out.push('#v389ShopChips{gap:10px !important;padding:9px 10px 6px 3px !important;margin-bottom:4px !important}');
    out.push('#v389ShopChips .v396ShopChip{position:relative !important;overflow:visible !important}');
    out.push('#v389ShopChips .v396ShopChip .v396ShopChipBadge{position:absolute !important;top:-8px !important;right:-8px !important;left:auto !important;bottom:auto !important;z-index:2;display:inline-flex !important;align-items:center;justify-content:center;min-width:19px !important;height:19px !important;padding:0 5px !important;border-radius:999px !important;background:#D92D20 !important;color:#FFFFFF !important;border:1.5px solid #FFFFFF !important;font-style:normal;font-size:10px !important;font-weight:900 !important;line-height:1 !important;box-sizing:border-box;box-shadow:0 1px 4px rgba(0,0,0,.28)}');
    out.push('html[data-theme="dark"] #v389ShopChips .v396ShopChip .v396ShopChipBadge{background:#EF4444 !important;color:#FFFFFF !important;border-color:#16191F !important}');
    out.push('#v389ShopChips .v396ShopChip.v406ShopChip.on .v396ShopChipBadge{background:#D92D20 !important;color:#FFFFFF !important;border-color:#FFFFFF !important}');
    out.push('html[data-theme="dark"] #v389ShopChips .v396ShopChip.v406ShopChip.on .v396ShopChipBadge{background:#EF4444 !important;color:#FFFFFF !important;border-color:#16191F !important}');
    /* ② 예약 카드 파스텔 */
    out.push('#v389Win .v389Bk.v406ShopBk{background:var(--v406Bg) !important;border-color:var(--v406Border) !important}');
    out.push('html[data-theme="dark"] #v389Win .v389Bk.v406ShopBk{background:rgba(128,128,128,.10) !important;border-color:var(--v406Main) !important;border-left:4px solid var(--v406Main) !important}');
    out.push('html[data-theme="light"] #v389Win .v389Bk.v406ShopBk, #v389Win .v389Bk.v406ShopBk{border-left:4px solid var(--v406Main) !important}');
    /* ② · ⑥ 예약 현황 상단 가게 이름(고정 번호) · 달력 날짜 오너 설정 정보 */
    out.push('.v406ShopHead{display:flex;align-items:center;gap:7px;margin:0 0 7px;padding:7px 10px;border-radius:11px;background:var(--v406Bg,#F1F5F9);border:1.5px solid var(--v406Border,#CBD5E1);color:var(--v406Ink,#1F2937);font-size:12.5px;font-weight:900;line-height:1.3;word-break:keep-all}');
    out.push('.v406ShopHead i{font-style:normal;flex:none;width:10px;height:10px;border-radius:50%;background:var(--v406Main,#64748B)}');
    out.push('html[data-theme="dark"] .v406ShopHead{background:rgba(128,128,128,.12);color:#F2F4F8}');
    out.push('.v406DayInfo{margin:0 0 8px;padding:8px 10px;border-radius:12px;border:1.5px dashed rgba(128,128,128,.5);background:rgba(128,128,128,.06);display:flex;flex-direction:column;gap:4px}');
    out.push('.v406DiHead{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:11.5px;font-weight:900}');
    out.push('.v406DiHead em{font-style:normal;font-size:10.5px;font-weight:900;padding:2px 8px;border-radius:999px;background:#DCFCE7;color:#166534}');
    out.push('.v406DiHead em.closed{background:#FEE2E2;color:#991B1B}');
    out.push('.v406DiRow{display:flex;align-items:flex-start;gap:6px;font-size:11.5px;font-weight:700;line-height:1.42}');
    out.push('.v406DiRow span{flex:none;min-width:62px;color:#6B7280;font-weight:800}');
    out.push('.v406DiRow b{flex:1;min-width:0;font-weight:900;word-break:keep-all}');
    out.push('html[data-theme="dark"] .v406DiRow span{color:#9CA3AF}');
    out.push('.v406DiRow b.v406DiClosedTxt{color:#B91C1C}');
    /* ② HoneyWay 오너 리스트 파스텔 */
    out.push('#v400HwWin .v400HwRow.v406HwRow{background:var(--v406Bg) !important;border-color:var(--v406Border) !important;border-left:4px solid var(--v406Main) !important}');
    out.push('html[data-theme="dark"] #v400HwWin .v400HwRow.v406HwRow{background:rgba(128,128,128,.10) !important;border-color:var(--v406Main) !important}');
    out.push('#v400HwWin .v400HwTop.v406HwTop{padding:6px 8px;border-radius:12px;background:var(--v406Bg) !important;border:1.5px solid var(--v406Border) !important}');
    out.push('html[data-theme="dark"] #v400HwWin .v400HwTop.v406HwTop{background:rgba(128,128,128,.10) !important;border-color:var(--v406Main) !important}');
    out.push('#v400HwWin .v400HwShop b.v406ShopNum{color:var(--v406Ink) !important}');
    out.push('html[data-theme="dark"] #v400HwWin .v400HwShop b.v406ShopNum{color:#F2F4F8 !important}');
    /* ② 오너 모드 가게 이름 번호 · 지점 목록 색 */
    out.push('#v381OwnerModal .v393BranchTab.v406BranchItem{border-left:4px solid var(--v406Main) !important}');
    out.push('#v381OwnerModal .v393BranchTab.v406BranchItem.v397DdItem.on{background:var(--v406Bg) !important}');
    out.push('.v406UpBar{display:flex;flex-direction:column;gap:6px;position:sticky;bottom:-1px;z-index:40;margin:12px -2px 0;padding:10px 2px calc(8px + env(safe-area-inset-bottom,0px));background:#FFFFFF;border-top:1px solid rgba(128,128,128,.28);box-shadow:0 -10px 18px -12px rgba(0,0,0,.22)}');
    out.push('html[data-theme="dark"] .v406UpBar{background:#171A21}');
    out.push('.v406UploadBtn{width:100%;min-height:52px;border-radius:14px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFD43B,#F5B301);color:#2B1D00;font-family:inherit;font-size:16.5px;font-weight:900;letter-spacing:-.2px;cursor:pointer;box-shadow:0 2px 0 #B8860B}');
    out.push('.v406UploadBtn:active{transform:scale(.985)}');
    out.push('.v406UploadBtn:disabled{opacity:.62}');
    out.push('.v406UpNote{margin:0;font-size:11.5px;font-weight:700;color:#6B7280;text-align:center;word-break:keep-all}');
    out.push('html[data-theme="dark"] .v406UpNote{color:#AAB3C2}');
    /* ③ 다중 선택 */
    out.push('.v406CalBtns{display:flex;gap:6px;margin:6px 0 2px}');
    out.push('.v406MultiBtn{flex:1 1 0;min-height:40px;padding:0 10px;border-radius:12px;border:1.5px solid rgba(128,128,128,.45);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.2;cursor:pointer;word-break:keep-all}');
    out.push('.v406MultiBtn:active{transform:scale(.97)}');
    out.push('#v406OpenSelBtn.v406Active{background:#2563EB !important;color:#FFFFFF !important;border-color:#2563EB !important}');
    out.push('#v406OffSelBtn.v406Active{background:#DC2626 !important;color:#FFFFFF !important;border-color:#DC2626 !important}');
    out.push('.v406MultiBar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0 2px;padding:8px 10px;border-radius:12px;border:1.5px solid #2563EB;background:#EFF6FF;color:#1E3A8A;font-size:12px;font-weight:900;line-height:1.4}');
    out.push('.v406MultiBar.onoff{border-color:#DC2626;background:#FEF2F2;color:#7F1D1D}');
    out.push('html[data-theme="dark"] .v406MultiBar{background:rgba(37,99,235,.16);color:#DBEAFE}');
    out.push('html[data-theme="dark"] .v406MultiBar.onoff{background:rgba(220,38,38,.16);color:#FECACA}');
    out.push('.v406MultiBar b{flex:1 1 100%;font-size:12.5px;font-weight:900}');
    out.push('.v406MultiBar span{flex:1 1 100%;font-size:11.5px;font-weight:700;word-break:keep-all}');
    out.push('.v406MultiBar .v406MultiBtn{flex:1 1 0;min-height:38px}');
    out.push('.v406MultiBtn.pri{background:#2563EB;color:#FFFFFF;border-color:#2563EB}');
    out.push('.v406MultiBtn.priOff{background:#DC2626;color:#FFFFFF;border-color:#DC2626}');
    out.push('#v381OwnerCal .v381CalDay.v406Sel{outline:3px solid #2563EB !important;outline-offset:-3px;background:#DBEAFE !important}');
    out.push('#v381OwnerCal .v381CalDay.v406SelOff{outline:3px solid #DC2626 !important;outline-offset:-3px;background:#FEE2E2 !important}');
    out.push('#v381OwnerCal .v381CalDay[data-v406-sel="1"]::after{content:"✓";position:absolute;top:2px;right:4px;font-size:10px;font-weight:900;color:#1D4ED8}');
    out.push('#v381OwnerCal .v381CalDay{position:relative}');
    /* ① BeeChat [가게] 탭 */
    out.push('#ch3Tabs5 .ch3-tab.v406TabShop .ch3-ico{width:23px;height:23px}');
    out.push('.v406ShopTab{padding:2px 0 8px}');
    out.push('.v406ShopTabHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:2px 2px 4px;font-size:14px;font-weight:900}');
    out.push('.v406ShopTabHead span{font-size:11.5px;font-weight:800;color:#6B7280}');
    out.push('.v406ShopTabNote{margin:0 2px 10px;font-size:11.5px;font-weight:700;line-height:1.45;color:#6B7280;word-break:keep-all}');
    out.push('html[data-theme="dark"] .v406ShopTabNote{color:#9CA3AF}');
    out.push('#ch3App .ch3-room.v406ShopRoom{background:var(--v406Bg,#FFFFFF) !important;border-color:var(--v406Border,#E1E4EA) !important;border-left:5px solid var(--v406Main,#9CA3AF) !important}');
    out.push('html[data-theme="dark"] #ch3App .ch3-room.v406ShopRoom{background:rgba(128,128,128,.10) !important;border-color:var(--v406Main,#9CA3AF) !important}');
    out.push('#ch3App .v406ShopRoom .v406RoomShop{display:inline-block;margin-right:4px;padding:1px 7px;border-radius:999px;background:var(--v406Main,#64748B);color:#FFFFFF;font-size:10px;font-weight:900;white-space:nowrap}');
    /* ⑧ BeeChat 단독 전체 화면 상단 — · ❐ */
    out.push('.v406Ch3Btns{flex:none;display:inline-flex;align-items:center;gap:4px;margin-left:2px}');
    out.push('.v406Ch3Btn{flex:none;width:32px !important;height:32px !important;min-height:0 !important;border-radius:10px !important;border:1.5px solid #E3CF92 !important;background:#FFFDF5 !important;color:#2B2110 !important;font-family:inherit;font-size:15px !important;font-weight:900 !important;line-height:1 !important;display:inline-flex !important;align-items:center;justify-content:center;padding:0 !important;cursor:pointer}');
    out.push('.v406Ch3Btn:active{transform:scale(.94)}');
    out.push('html[data-theme="dark"] .v406Ch3Btn{background:#1C2028 !important;color:#FDE68A !important;border-color:rgba(253,224,71,.35) !important}');
    out.push('html.v402DockOn #ch3App.v406Ch3Small{left:8vw !important;right:8vw !important;top:6vh !important;bottom:calc(var(--v402DockH,0px) + 6vh) !important;width:auto !important;height:auto !important;border-radius:20px !important;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.38) !important;z-index:100066 !important;border:1.5px solid rgba(43,33,16,.35)}');
    /* ⑨ 핸즈프리 자막 위 원문 */
    out.push('#v406CapSrc{position:fixed;left:0;right:0;z-index:100067;pointer-events:none;text-align:center;padding:0 16px;box-sizing:border-box;display:none}');
    out.push('#v406CapSrc.on{display:block}');
    out.push('#v406CapSrc i{display:block;margin:0 auto;max-width:100%;font-style:normal;font-weight:800;font-size:clamp(13px,2.2vw,20px);line-height:1.3;letter-spacing:-.2px;color:#FFFFFF;opacity:.85;text-shadow:0 2px 8px rgba(0,0,0,.92),0 1px 3px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.95);word-break:keep-all;overflow-wrap:anywhere;white-space:normal;text-align:center}');
    return out.join('\n');
  }
  function injectCss() {
    try {
      if (el('v406Css')) return;
      var st = document.createElement('style'); st.id = 'v406Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ⑤ 가게 전환 전역 연동 — 단일 공용 상태 + 이벤트
     ===================================================================== */
  function emitShop(shopId, src) {
    try {
      var ev = null;
      try { ev = new CustomEvent('jb406shop', { detail: { shopId: shopId, src: src || '' } }); }
      catch (e0) { ev = document.createEvent('CustomEvent'); ev.initCustomEvent('jb406shop', true, false, { shopId: shopId, src: src || '' }); }
      document.dispatchEvent(ev);
    } catch (e1) { }
  }
  function setShop(shopId, src) {
    shopId = String(shopId || ''); if (!shopId) return false;
    var O = OState(); if (!O) return false;
    var target = shopById(shopId); if (!target) return false;
    var realId = String(target.shopId || target._draftId || '');
    var om = el('v381OwnerModal'); var modalOpen = !!(om && !om.hidden);
    var cur = shopKeyOf(O.shop);
    if (modalOpen) {
      if (cur !== realId) {
        try { var j = J381(); if (j && j.util && j.util.ownerSwitchShop) j.util.ownerSwitchShop(realId); } catch (e0) { }
      }
    } else {
      /* 오너 모달이 닫혀 있을 때는 상태만 조용히 맞춘다(모달을 열지 않음) */
      if (cur !== realId) O.shop = target;
    }
    /* 예약 현황 창 */
    try {
      var w = W389(); var ws = w && w.state ? w.state() : null;
      if (ws) {
        if (String(ws.shopId || '') !== realId) { if (w.setShop) w.setShop(target); }
        else if (String(ws.shopFilter || '') !== realId) {
          ws.shopFilter = realId; ws.shop = target;
          if (w.refreshBookings) w.refreshBookings();
        }
      }
    } catch (e1) { }
    /* HoneyWay 오너 창 */
    try { var p = P400(); if (p && p.render) p.render(true); } catch (e2) { }
    /* 오너 모드 렌더 보정(모달이 열려 있으면 ownerSwitchShop 이 이미 렌더했다) */
    if (modalOpen && cur !== realId) { try { decorateOwner(); decorateSchedule(); } catch (e3) { } }
    S.lastShopId = realId;
    window.__jb406ShopId = realId;
    emitShop(realId, src);
    decorateV389(); decorateHw(); decorateOwner(); decorateBeechat();
    return true;
  }

  /* =====================================================================
     ② · ⑥ 예약 현황 창 — 가게 칩 색 · 예약 카드 파스텔 · 상단 가게 이름 · 날짜 오너 설정 정보
     ===================================================================== */
  function shopForV389(W) {
    var arr = oShops();
    var sid = String((W && W.shopFilter) || (W && W.shopId) || '');
    if (sid) { for (var i = 0; i < arr.length; i++) if (arr[i] && (String(arr[i].shopId || '') === sid || String(arr[i]._draftId || '') === sid)) return arr[i]; }
    var O = OState(); if (O && O.shop) return O.shop;
    if (W && W.shop) return W.shop;
    return arr[0] || null;
  }
  function daySlotsOf(W, ds) {
    try { var arr = W && W.days ? W.days[ds] : null; return Array.isArray(arr) ? arr : null; } catch (e) { return null; }
  }
  function breakOfShop(sh) {
    if (!sh) return '';
    var a = String(sh.breakStart || ''), b = String(sh.breakEnd || '');
    if (!validTime(a) && !validTime(b)) return '';
    if (validTime(a) && validTime(b)) return a + ' ~ ' + b;
    return validTime(a) ? (a + ' ~') : ('~ ' + b);
  }
  function dayInfoHtml(W, ds, sh) {
    var closedArr = [];
    try { if (sh && Array.isArray(sh.closedDates)) closedArr = sh.closedDates; } catch (e0) { }
    var isClosed = closedArr.indexOf(ds) >= 0;
    var slots = daySlotsOf(W, ds);
    var times = []; var cap = 0, res = 0, rem = 0, openN = 0, fullN = 0, closedN = 0;
    if (Array.isArray(slots)) {
      for (var i = 0; i < slots.length; i++) {
        var s = slots[i] || {}; var t = String(s.time || ''); if (!validTime(t)) continue;
        var c = Number(s.capacity) || 0, r = Number(s.reserved) || 0;
        var isOpen = s.open !== false && !s.full;
        var rr = (s.remaining != null) ? Number(s.remaining) : Math.max(0, c - r);
        cap += c; res += r;
        if (isOpen) { openN++; rem += Math.max(0, rr); times.push(t); }
        else { if (s.full) { fullN++; times.push(t + '(마감)'); } else { closedN++; times.push(t + '(휴무)'); } }
      }
    }
    var hasSlots = Array.isArray(slots) && slots.length > 0;
    var statusTxt = '';
    if (isClosed) statusTxt = '휴무';
    else if (sh && sh.allDayUnlimited === true) statusTxt = '하루 종일 무제한';
    else if (hasSlots && openN === 0) statusTxt = '휴무 (모든 시간대 마감)';
    else if (hasSlots) statusTxt = '영업 중';
    else statusTxt = '등록된 시간표 없음';
    var hoursTxt = !hasSlots ? '아직 등록된 시간표 없음' : (times.length ? times.join(' · ') + ' (' + times.length + '개)' : '시간대 없음');
    var seatsTxt = hasSlots ? ('정원 ' + cap + '명 · 예약 ' + res + '명 · 잔여 ' + rem + '명') : '—';
    var brTxt = breakOfShop(sh) || '없음';
    var closedCls = isClosed ? ' closed' : '';
    var h = '';
    h += '<div class="v406DiHead"><b>오너 설정 · ' + esc(fmtDate(ds)) + '</b><em class="v406DiBadge' + closedCls + '" data-k="status">' + esc(statusTxt) + '</em></div>';
    h += '<div class="v406DiRow"><span>휴무 여부</span><b data-k="closed">' + (isClosed ? '휴무일 · 이 날은 예약을 받지 않아요' : '휴무 아님 · 예약 가능') + '</b></div>';
    h += '<div class="v406DiRow"><span>운영 시간표</span><b data-k="hours">' + esc(hoursTxt) + '</b></div>';
    h += '<div class="v406DiRow"><span>정원 · 잔여</span><b data-k="seats">' + esc(seatsTxt) + '</b></div>';
    h += '<div class="v406DiRow"><span>브레이크 타임</span><b data-k="break">' + esc(brTxt) + '</b></div>';
    return h;
  }
  function decorateV389() {
    var body = el('v389WinBody'); if (!body) return;
    var W = W389State(); if (!W || !W.owner) return;
    var win = el('v389Win'); if (!win || win.hidden) return;
    /* ① 가게 칩 고유 색 */
    var chips = qsa('#v389ShopChips .v396ShopChip', body);
    for (var i = 0; i < chips.length; i++) {
      var chip = chips[i]; var sid = String(chip.getAttribute('data-id') || '');
      if (!sid) { chip.setAttribute('data-v406-chip', 'all'); continue; }
      var idx = shopIndexById(sid); if (!idx) continue;
      addCls(chip, 'v406ShopChip'); addCls(chip, clsOf(idx));
      setAttr(chip, 'data-shop-idx', idx);
    }
    /* ② 상단 가게 이름(고정 번호) */
    var sh = shopForV389(W);
    var sidx = shopIndexById(shopKeyOf(sh));
    var head = el('v406V389ShopHead');
    if (!head) {
      head = document.createElement('div'); head.id = 'v406V389ShopHead'; head.className = 'v406ShopHead';
      try { body.insertBefore(head, body.firstChild); } catch (e0) { return; }
    }
    if (body.firstChild !== head) { try { body.insertBefore(head, body.firstChild); } catch (e1) { } }
    var lab = shopLabel(sh, sidx);
    var multi = oShops().length > 1;
    var all = String(W.shopFilter || '') === '' && multi;
    var headTxt = all ? ('전체 지점 · ' + lab) : (lab || '내 가게');
    if (sidx) addCls(head, clsOf(sidx));
    setAttr(head, 'data-shop-idx', sidx);
    setAttr(head, 'data-shop-filter', String(W.shopFilter || ''));
    if (head.getAttribute('data-v406-txt') !== headTxt) {
      head.innerHTML = '<i></i><span>' + esc(headTxt) + '</span>';
      head.setAttribute('data-v406-txt', headTxt);
    }
    /* ② 예약 카드 파스텔 */
    var cards = qsa('#v389BkList .v389Bk', body);
    for (var c = 0; c < cards.length; c++) {
      var card = cards[c]; var bkid = String(card.getAttribute('data-v389-bk') || '');
      var bsid = bookingShopId(bkid) || shopKeyOf(sh);
      var bidx = shopIndexById(bsid) || sidx;
      if (!bidx) continue;
      addCls(card, 'v406ShopBk'); addCls(card, clsOf(bidx));
      setAttr(card, 'data-shop-idx', bidx);
    }
    /* ⑥ 날짜 선택 시 오너 설정 정보 */
    var dinfo = el('v406DayInfo');
    var sum = el('v389Summary', body);
    if (W.view === 'calendar' || !sum) {
      if (dinfo && dinfo.parentNode) dinfo.parentNode.removeChild(dinfo);
      return;
    }
    var ds = String(W.dateSel || '');
    var html = dayInfoHtml(W, ds, sh);
    if (!dinfo) {
      dinfo = document.createElement('div'); dinfo.id = 'v406DayInfo'; dinfo.className = 'v406DayInfo';
      var anchor = el('v389Slots', body) || sum;
      if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(dinfo, anchor.nextSibling); else body.appendChild(dinfo);
    }
    setAttr(dinfo, 'data-date', ds);
    setAttr(dinfo, 'data-shop-idx', sidx);
    var closedNow = false;
    try { closedNow = Array.isArray(sh && sh.closedDates) && sh.closedDates.indexOf(ds) >= 0; } catch (e2) { }
    setAttr(dinfo, 'data-closed', closedNow ? '1' : '0');
    setHtml(dinfo, html, ds + '|' + sidx + '|' + html);
  }

  /* =====================================================================
     ② HoneyWay 오너 리스트 — 상단 가게 이름 고정 번호 · 리스트 카드 파스텔
     ===================================================================== */
  function decorateHw() {
    var win = el('v400HwWin'); if (!win || win.hidden) return;
    var O = OState(); var shop = (O && (O.shop || (O.shops && O.shops[0]))) || null;
    var idx = shopIndexById(shopKeyOf(shop));
    var nmEl = qs('#v400HwWin .v400HwShop b', win);
    if (nmEl && shop) {
      var lab = shopLabel(shop, idx);
      setText(nmEl, lab); addCls(nmEl, 'v406ShopNum'); setAttr(nmEl, 'data-shop-idx', idx);
    }
    var top = qs('#v400HwWin .v400HwTop', win);
    if (top && idx) { addCls(top, 'v406HwTop'); addCls(top, clsOf(idx)); setAttr(top, 'data-shop-idx', idx); }
    var rows = qsa('#v400HwList .v400HwRow', win);
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i]; var bkId = String(row.getAttribute('data-bk') || '');
      var sid = bookingShopId(bkId) || shopKeyOf(shop);
      var bidx = shopIndexById(sid) || idx;
      if (!bidx) continue;
      addCls(row, 'v406HwRow'); addCls(row, clsOf(bidx)); setAttr(row, 'data-shop-idx', bidx);
    }
  }

  /* =====================================================================
     ② 오너 모드 — 상단 가게 이름 고정 번호(1. 스파) · 지점 목록 색
     ===================================================================== */
  function decorateOwner() {
    var om = el('v381OwnerModal'); if (!om || om.hidden) return;
    var O = OState(); if (!O) return;
    var f = O.form || {};
    var sid = String(f.shopId || f._draftId || shopKeyOf(O.shop) || '');
    var idx = shopIndexById(sid);
    var base = baseNameOf(f, idx);
    var lab = idx ? (idx + '. ' + base) : base;
    var dd = el('v397ShopDdName');
    if (dd) { setText(dd, lab); addCls(dd, 'v406ShopNum'); setAttr(dd, 'data-shop-idx', idx); }
    var ddb = el('v397ShopDdBtn');
    if (ddb && idx) { addCls(ddb, clsOf(idx)); setAttr(ddb, 'data-shop-idx', idx); }
    var top = qs('#v381OwnerModal .v381ShopTop b', om);
    if (top) { setText(top, lab); addCls(top, 'v406ShopNum'); setAttr(top, 'data-shop-idx', idx); }
    var items = qsa('#v393BranchTabs .v393BranchTab', om);
    for (var i = 0; i < items.length; i++) {
      var it = items[i]; var id = String(it.getAttribute('data-id') || '');
      var i2 = shopIndexById(id);
      if (!i2) continue;
      addCls(it, 'v406BranchItem'); addCls(it, clsOf(i2)); setAttr(it, 'data-shop-idx', i2);
      var nmSpan = qs('.v397DdItemName', it);
      var shopObj = shopById(id);
      if (nmSpan && shopObj) setText(nmSpan, i2 + '. ' + baseNameOf(shopObj, i2));
    }
  }

  /* =====================================================================
     ③ 오너 달력 다중 날짜 선택 — [영업일 다중 선택] · [휴무일 다중 선택]
     ===================================================================== */
  function resetMulti() {
    S.multi.mode = ''; S.multi.dates = {}; S.multi.err = '';
    /* v416 ①: 월 넘김으로 생긴 편집 템플릿은 다중 선택을 끝내면 놓아 준다 */
    try { var O = OState(); if (O && O._tpl416) { O._tpl416 = null; reloadCalAndRender(); } } catch (eR0) { }
  }
  /* v416 ①: 실제 오류 문구(429 rate_limited 등)를 그대로 보여 준다 */
  function errText416(r, fb) {
    try { var j = J381(); if (j && j.api && j.api.apiErrText) return j.api.apiErrText(r, fb); } catch (e0) { }
    if (r && r.status === 429) return '잠시 후 다시 시도해 주세요';
    return fb || '시간표를 저장하지 못했어요';
  }
  function noteErr416(msg) {
    try { var j = J381(); if (j && j.owner && typeof j.owner.note === 'function') j.owner.note(msg, 'err'); } catch (e0) { }
  }
  function tplSlots416(O) {
    /* 편집칸 DOM 이 비어도 [영업일로 적용] 이 쓸 템플릿 — 월 넘김 중 O._tpl416 → O.slots 순 */
    try {
      var t = (O && O._tpl416 && O._tpl416.length) ? O._tpl416 : ((O && O.slots && O.slots.length) ? O.slots : null);
      if (!t) return [];
      return t.map(function (x) { return { time: x.time, capacity: Number(x.capacity) || 1, open: x.open !== false, full: !!x.full }; });
    } catch (e) { return []; }
  }
  function selDates() {
    var out = []; for (var k in S.multi.dates) if (Object.prototype.hasOwnProperty.call(S.multi.dates, k) && S.multi.dates[k]) out.push(k);
    out.sort(); return out;
  }
  function openMulti(mode) {
    mode = (mode === 'off') ? 'off' : 'open';
    if (S.multi.mode === mode) { resetMulti(); decorateSchedule(); return; }
    S.multi.mode = mode; S.multi.dates = {};
    decorateSchedule();
    toast(mode === 'open' ? '영업일 다중 선택 — 달력에서 영업할 날짜를 여러 개 눌러 주세요' : '휴무일 다중 선택 — 달력에서 쉴 날짜를 여러 개 눌러 주세요');
  }
  function toggleMultiDate(ds) {
    if (!validDate(ds)) return;
    if (S.multi.dates[ds]) delete S.multi.dates[ds]; else S.multi.dates[ds] = 1;
    decorateSchedule();
  }
  function readSlotsFromDom() {
    var rows = qsa('#v381OwnerSlots .v381SlotRow'); var out = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      var tEl = qs('.v381SlotTime', r), cEl = qs('.v381SlotCap', r), oEl = qs('.v381SlotOpen', r);
      var t = tEl ? String(tEl.value || '') : '';
      var cap = cEl ? Number(cEl.value || 0) : 0;
      if (!validTime(t)) return { err: '시간은 HH:MM 형식으로 넣어 주세요' };
      if (!(cap >= 1 && cap <= 100) || Math.floor(cap) !== cap) return { err: '정원은 1~100 사이로 정해 주세요' };
      var full = false; try { full = !!(qs('.v394FullBtn.on', r)); } catch (e0) { }
      out.push({ time: t, capacity: cap, open: oEl ? !!oEl.checked : true, full: full });
    }
    return { slots: out };
  }
  function reloadCalAndRender(cb) {
    var O = OState(); if (!O) return;
    var j = J381(); var api = j && j.api;
    var cm = O.calMonth || (todayStr().slice(0, 7) + '-01');
    var y = Number(cm.slice(0, 4)), m = Number(cm.slice(5, 7));
    var from = cm, to = y + '-' + pad2(m) + '-' + pad2(new Date(y, m, 0).getDate());
    function renderNow() { try { if (j && j.owner && j.owner.render) j.owner.render(); } catch (e0) { } if (typeof cb === 'function') cb(); }
    if (api && api.getSchedule && O.form && O.form.shopId && O.schedSectionId) {
      api.getSchedule(O.form.shopId, O.schedSectionId, from, to).then(function (r) {
        if (r && r.ok) {
          var map = {}; var days = r.days || [];
          for (var i = 0; i < days.length; i++) map[days[i].date] = days[i].slots || [];
          O.calDays = map;
          if (O.date && !O._tpl416) O.slots = (map[O.date] || []).map(function (x) { return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, open: x.open !== false, full: !!x.full }; });
        }
        renderNow();
      }, function () { renderNow(); });
    } else renderNow();
  }
  function updateClosedOnServer(O, closed) {
    try {
      var j = J381(); var api = j && j.api;
      if (!api || !api.ownerShopPatch || !O.form || !O.form.shopId) return Promise.resolve({ ok: true });
      return api.ownerShopPatch({ shopId: O.form.shopId, closedDates: closed });
    } catch (e) { return Promise.resolve({ ok: false }); }
  }
  function applyClosedListLocal(O, closed) {
    if (!O) return;
    if (O.form) O.form.closedDates = closed.slice();
    if (O.shop) O.shop.closedDates = closed.slice();
    var arr = O.shops || [];
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || '') === String(O.form && O.form.shopId || '')) arr[i].closedDates = closed.slice();
  }
  function applyOpenMulti() {
    var O = OState(); if (!O || !O.form) return false;
    if (S.multiBusy) return false;
    var dates = selDates();
    if (!dates.length) { toast('달력에서 영업할 날짜를 먼저 여러 개 골라 주세요'); return false; }
    var rd = readSlotsFromDom();
    if (rd.err) { toast(rd.err); return false; }
    var slots = rd.slots || [];
    /* v416 ①: 월 넘김 등으로 편집칸이 비어 있으면 편집 템플릿(O._tpl416 · O.slots)으로 폴백 */
    if (!slots.length) slots = tplSlots416(O);
    if (!slots.length) { toast('먼저 적용할 시간표를 만들어 주세요 — [시간대 추가] 또는 [자동 생성]'); return false; }
    var brS = el('v394BreakStart'), brE = el('v394BreakEnd');
    var bs = brS ? String(brS.value || '') : String(O.form.breakStart || '');
    var be = brE ? String(brE.value || '') : String(O.form.breakEnd || '');
    O.form.breakStart = validTime(bs) ? bs : ''; O.form.breakEnd = validTime(be) ? be : '';
    var j = J381(); var api = j && j.api; if (!api || !api.putSchedule) { toast('실서버 연결 후에 할 수 있어요'); return false; }
    var shopId = O.form.shopId, secId = O.schedSectionId;
    if (!shopId || !secId) { toast('가게와 섹션을 먼저 저장해 주세요'); return false; }
    /* 선택한 날이 휴무였으면 휴무를 풀어 영업일로 */
    var closed = closedDatesOf(O).slice();
    var nextClosed = closed.filter(function (x) { return dates.indexOf(x) < 0; });
    var closedChanged = nextClosed.length !== closed.length;
    if (closedChanged) applyClosedListLocal(O, nextClosed);
    S.multiBusy = true; S.multi.err = '';
    decorateSchedule();
    /* v416 ①: 워커 dates[] 일괄 PUT (최대 31일/건) — 17일을 골라도 PUT 1건 */
    var chunks = []; for (var ci = 0; ci < dates.length; ci += 31) chunks.push(dates.slice(ci, ci + 31));
    var ci2 = 0, okN = 0, failDates = [], lastErr = '';
    function finish() {
      S.multiBusy = false;
      if (closedChanged) { try { updateClosedOnServer(O, nextClosed); } catch (eC) { } }
      /* 브레이크 타임도 가게 설정에 저장 */
      try { if (api.ownerShopPatch) api.ownerShopPatch({ shopId: shopId, breakStart: O.form.breakStart, breakEnd: O.form.breakEnd }); } catch (eB) { }
      if (failDates.length) {
        /* 실패한 날짜는 선택에 남겨 바로 다시 시도할 수 있게 하고, 실제 오류를 배너·토스트에 보여 준다 */
        S.multi.dates = {}; for (var fi = 0; fi < failDates.length; fi++) S.multi.dates[failDates[fi]] = 1;
        S.multi.err = lastErr || '시간표를 저장하지 못했어요';
        noteErr416('시간표를 저장하지 못했어요 · ' + S.multi.err);
        toast(okN + '일 저장 · ' + failDates.length + '일 실패 · ' + S.multi.err);
        decorateSchedule(); reloadCalAndRender();
        return;
      }
      S.multi.err = '';
      resetMulti();
      toast(okN + '일 영업일 시간표를 저장했어요');
      reloadCalAndRender();
    }
    function step() {
      if (ci2 >= chunks.length) { finish(); return; }
      var ch = chunks[ci2++];
      var entries = []; for (var k = 0; k < ch.length; k++) entries.push({ date: ch[k], slots: slots });
      api.putSchedule(shopId, secId, entries).then(function (r) {
        if (r && r.ok) {
          var saved = (typeof r.savedDays === 'number') ? r.savedDays : ch.length;
          if (saved >= ch.length) okN += ch.length;
          else { okN += saved; for (var k2 = 0; k2 < ch.length; k2++) failDates.push(ch[k2]); lastErr = lastErr || '시간표를 저장하지 못했어요'; }
        } else {
          for (var k3 = 0; k3 < ch.length; k3++) failDates.push(ch[k3]);
          lastErr = errText416(r, '시간표를 저장하지 못했어요');
        }
        step();
      }, function () {
        for (var k4 = 0; k4 < ch.length; k4++) failDates.push(ch[k4]);
        lastErr = '인터넷 연결을 확인해 주세요';
        step();
      });
    }
    step();
    return true;
  }
  function applyOffMulti(off) {
    var O = OState(); if (!O || !O.form) return false;
    if (S.multiBusy) return false;
    var dates = selDates();
    if (!dates.length) { toast('달력에서 ' + (off ? '휴무로 정할' : '휴무를 풀') + ' 날짜를 먼저 여러 개 골라 주세요'); return false; }
    var j = J381(); var api = j && j.api; if (!api || !api.ownerShopPatch) { toast('실서버 연결 후에 할 수 있어요'); return false; }
    var shopId = O.form.shopId, secId = O.schedSectionId;
    if (!shopId) { toast('가게를 먼저 저장해 주세요'); return false; }
    var closed = closedDatesOf(O).slice();
    var nextClosed = closed.slice();
    if (off) { for (var i = 0; i < dates.length; i++) if (nextClosed.indexOf(dates[i]) < 0) nextClosed.push(dates[i]); }
    else nextClosed = nextClosed.filter(function (x) { return dates.indexOf(x) < 0; });
    S.multiBusy = true;
    decorateSchedule();
    updateClosedOnServer(O, nextClosed).then(function (r) {
      if (!(r && r.ok)) {
        S.multiBusy = false;
        toast('휴무일을 저장하지 못했어요');
        decorateSchedule(); return;
      }
      applyClosedListLocal(O, nextClosed);
      /* 슬롯이 있는 날은 그날 시간표 open 도 함께 */
      var todo = [];
      if (O.calDays) {
        for (var k = 0; k < dates.length; k++) {
          var ds = dates[k]; var sl = O.calDays[ds];
          if (Array.isArray(sl) && sl.length) todo.push(ds);
        }
      }
      try { O._v406OffPrev = O._v406OffPrev || {}; } catch (eP) { }
      /* v416 ①: 휴무 처리할 시간표도 31일 청크로 묶어 dates[] 일괄 PUT */
      var entries = [];
      for (var e0 = 0; e0 < todo.length; e0++) {
        var d2 = todo[e0];
        var cur = (O.calDays[d2] || []).slice();
        var prevArr = (O._v406OffPrev && O._v406OffPrev[d2]) || null;
        if (off) O._v406OffPrev[d2] = cur.map(function (x) { return { time: x.time, open: x.open !== false }; });
        var upd = cur.map(function (x) {
          var op = true;
          if (off) op = false;
          else if (prevArr) { for (var z = 0; z < prevArr.length; z++) if (prevArr[z].time === x.time) op = !!prevArr[z].open; }
          return { time: x.time, capacity: Number(x.capacity) || 1, open: op, full: !!x.full };
        });
        entries.push({ date: d2, slots: upd });
      }
      var chunks = []; for (var ci = 0; ci < entries.length; ci += 31) chunks.push(entries.slice(ci, ci + 31));
      var ci2 = 0;
      function stepSlot() {
        if (ci2 >= chunks.length || !api.putSchedule) {
          S.multiBusy = false;
          resetMulti();
          toast(off ? (dates.length + '일을 휴무로 정했어요') : (dates.length + '일 휴무를 풀었어요'));
          reloadCalAndRender();
          return;
        }
        var ch = chunks[ci2++];
        api.putSchedule(shopId, secId, ch).then(function (r) {
          if (!(r && r.ok)) { S.multi.err = errText416(r, '휴무일 시간표를 저장하지 못했어요'); noteErr416(S.multi.err); }
          stepSlot();
        }, function () { S.multi.err = '인터넷 연결을 확인해 주세요'; stepSlot(); });
      }
      stepSlot();
    }, function () { S.multiBusy = false; toast('휴무일을 저장하지 못했어요'); decorateSchedule(); });
    return true;
  }
  function decorateSchedule() {
    var body = el('v381OwnerBody'); if (!body) return;
    if (body.getAttribute('data-tab') !== 'schedule') {
      if (S.multi.mode) resetMulti();
      return;
    }
    /* v416 ①: 다중 선택이 끝났는데(취소 등) 월 넘김 템플릿이 남아 있으면 놓아 준다 */
    if (!S.multi.mode) { try { var O9 = OState(); if (O9 && O9._tpl416) { O9._tpl416 = null; reloadCalAndRender(); } } catch (e9T) { } }
    var cal = el('v381OwnerCal'); if (!cal) return;
    var row = el('v406CalBtns');
    if (!row) {
      row = document.createElement('div'); row.className = 'v406CalBtns'; row.id = 'v406CalBtns';
      if (cal.parentNode) cal.parentNode.insertBefore(row, cal.nextSibling);
    }
    setHtml(row,
      '<button type="button" class="v406MultiBtn" id="v406OpenSelBtn" data-v406-multi="open" aria-pressed="' + (S.multi.mode === 'open' ? 'true' : 'false') + '">영업일 다중 선택</button>' +
      '<button type="button" class="v406MultiBtn" id="v406OffSelBtn" data-v406-multi="off" aria-pressed="' + (S.multi.mode === 'off' ? 'true' : 'false') + '">휴무일 다중 선택</button>',
      S.multi.mode);
    var ob = el('v406OpenSelBtn'), fb = el('v406OffSelBtn');
    if (ob) { if (S.multi.mode === 'open') addCls(ob, 'v406Active'); else rmCls(ob, 'v406Active'); }
    if (fb) { if (S.multi.mode === 'off') addCls(fb, 'v406Active'); else rmCls(fb, 'v406Active'); }
    var bar = el('v406MultiBar');
    if (S.multi.mode) {
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v406MultiBar';
        if (row.parentNode) row.parentNode.insertBefore(bar, row.nextSibling);
      }
      bar.className = 'v406MultiBar' + (S.multi.mode === 'off' ? ' onoff' : '');
      var n = selDates().length;
      var html;
      if (S.multi.mode === 'open') {
        html = '<b>영업일 다중 선택 · ' + n + '일 선택됨</b><span>지금 편집 중인 시간표(시간대 · 정원 · 브레이크 타임)를 선택한 날짜에 똑같이 적용해요 · 달력 날짜를 눌러 여러 개 고르세요</span>' +
          '<button type="button" class="v406MultiBtn pri" id="v406MultiApply"' + (S.multiBusy ? ' disabled' : '') + '>' + (S.multiBusy ? '저장 중…' : '영업일로 적용') + '</button>' +
          '<button type="button" class="v406MultiBtn" id="v406MultiCancel">취소</button>';
      } else {
        html = '<b>휴무일 다중 선택 · ' + n + '일 선택됨</b><span>선택한 날짜를 한 번에 휴무로 지정하거나 휴무를 풀어요 · 달력 날짜를 눌러 여러 개 고르세요</span>' +
          '<button type="button" class="v406MultiBtn priOff" id="v406MultiApply"' + (S.multiBusy ? ' disabled' : '') + '>' + (S.multiBusy ? '저장 중…' : '휴무 지정') + '</button>' +
          '<button type="button" class="v406MultiBtn" id="v406MultiUnapply"' + (S.multiBusy ? ' disabled' : '') + '>휴무 해제</button>' +
          '<button type="button" class="v406MultiBtn" id="v406MultiCancel">취소</button>';
      }
      setHtml(bar, html + (S.multi.err ? '<em class="v406MultiErr" style="flex:1 1 100%;font-style:normal;color:#B91C1C;font-weight:900">' + esc(S.multi.err) + '</em>' : ''), S.multi.mode + '|' + n + '|' + (S.multiBusy ? '1' : '0') + '|' + S.multi.err);
    } else if (bar && bar.parentNode) { bar.parentNode.removeChild(bar); }
    var days = qsa('.v381CalDay[data-day]', cal);
    for (var i = 0; i < days.length; i++) {
      var d = days[i]; var ds = String(d.getAttribute('data-day') || '');
      var sel = !!S.multi.dates[ds];
      if (sel && S.multi.mode === 'open') addCls(d, 'v406Sel'); else rmCls(d, 'v406Sel');
      if (sel && S.multi.mode === 'off') addCls(d, 'v406SelOff'); else rmCls(d, 'v406SelOff');
      if (sel) setAttr(d, 'data-v406-sel', '1'); else if (d.getAttribute('data-v406-sel')) d.removeAttribute('data-v406-sel');
    }
  }

  /* =====================================================================
     ④ [미리 보기] 화면 맨 아래 [업로드] → 저장 후 유저 모드 HoneyWay 로
     ===================================================================== */
  function decoratePreview() {
    var om = el('v381OwnerModal'); var O = OState();
    var bar = el('v406UpBar');
    if (!om || om.hidden || !O || O.step !== 'preview') {
      if (bar && bar.parentNode) bar.parentNode.removeChild(bar);
      return;
    }
    if (bar) {
      var b0 = el('v406UploadBtn');
      if (b0) { b0.disabled = !!(S.uploadBusy || O.busy); setText(b0, S.uploadBusy ? '업로드 중…' : '업로드'); }
      return;
    }
    var sheet = qs('.v381Sheet', om); if (!sheet) return;
    bar = document.createElement('div'); bar.className = 'v406UpBar'; bar.id = 'v406UpBar';
    bar.innerHTML = '<button type="button" class="v406UploadBtn" id="v406UploadBtn" aria-label="저장하고 유저 HoneyWay 화면에서 확인">업로드</button>' +
      '<p class="v406UpNote">지금 편집 중인 가게 정보를 저장하고 유저 HoneyWay 화면에서 내 가게가 반영됐는지 바로 확인해요</p>';
    sheet.appendChild(bar);
  }
  function afterUpload(shopId) {
    toast('업로드했어요 · 유저 HoneyWay 화면에서 내 가게를 확인해요');
    var t = T402();
    try { if (t && t.isSplit && t.isSplit()) t.exitSplit(true); } catch (e0) { }
    try { if (t && t.state) { t.state().posHome = false; } } catch (e0b) { }
    try { var O = OState(); if (O) O.step = 'home'; } catch (e1) { }
    try { var om = el('v381OwnerModal'); if (om && !om.hidden && window.jb381 && jb381.sector && jb381.sector.switchTo) jb381.sector.switchTo('user'); } catch (e2) { }
    try { var p = P400(); if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(true); } catch (e3) { }
    try { var w = W389(); var ws = w && w.state ? w.state() : null; if (ws && (ws.win === 'open' || ws.win === 'max') && w.minimize) w.minimize(); } catch (e4) { }
    try { var b = window.jb381 && jb381.book; var R = b && b.state ? b.state() : null; if (R) { R.view = 'shops'; R.shop = null; R.msg = ''; R.err = ''; } if (b && b.refresh) b.refresh(true); } catch (e5) { }
    try { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'autoreserve' }); } catch (e6) { }
    try { if (t && t.sync) t.sync(); } catch (e8) { }
    try {
      setTimeout(function () {
        try {
          var b2 = window.jb381 && jb381.book; var R2 = b2 && b2.state ? b2.state() : null;
          if (R2) { R2.view = 'shops'; R2.shop = null; }
          if (b2 && b2.refresh) b2.refresh(true);
          if (b2 && b2.paintState) b2.paintState(R2);
        } catch (e7) { }
        try {
          if (shopId && b2 && b2.openShop) b2.openShop(shopId);
          var R3 = b2 && b2.state ? b2.state() : null;
          if (R3) R3._v406FromUpload = 1;
        } catch (e7b) { }
      }, 480);
    } catch (e9) { }
  }
  function startUpload() {
    var O = OState(); if (!O) return false;
    if (S.uploadBusy || O.busy) return false;
    var j = J381(); if (!j || !j.owner || typeof j.owner.saveAll !== 'function') return false;
    var shopId = String((O.form && O.form.shopId) || '');
    S.uploadBusy = true; S.uploadShopId = shopId;
    var btn = el('v406UploadBtn'); if (btn) { btn.disabled = true; setText(btn, '업로드 중…'); }
    var done = false; var startedAt = Date.now();
    function fin(ok) {
      if (done) return; done = true; S.uploadBusy = false;
      var b2 = el('v406UploadBtn'); if (b2) { b2.disabled = false; setText(b2, '업로드'); }
      if (ok) { try { afterUpload(shopId); } catch (e0) { } }
    }
    try { j.owner.saveAll('저장되었습니다.', function () { fin(true); }); } catch (e1) { fin(false); return false; }
    try {
      var iv = setInterval(function () {
        if (done) { try { clearInterval(iv); } catch (eC) { } return; }
        var O2 = OState();
        if (O2 && !O2.busy && (Date.now() - startedAt) > 400 && O2.noteKind === 'err' && !S.uploadBusy) { }
        if (O2 && !O2.busy && (Date.now() - startedAt) > 400) {
          if (O2.noteKind === 'err') { try { clearInterval(iv); } catch (eC2) { } fin(false); return; }
        }
        if (Date.now() - startedAt > 12000) { try { clearInterval(iv); } catch (eC3) { } fin(false); }
      }, 150);
    } catch (e2) { }
    return true;
  }

  /* =====================================================================
     ⑦ 하단 작업 표시줄 [메인] 버튼 — 1탭으로 유저 HoneyWay 첫 화면(목록)
     ===================================================================== */
  function ensureDockMain() {
    var dock = el('v402Dock'); if (!dock) return;
    var b = el('v406DockMain');
    if (!b) {
      b = document.createElement('button');
      b.type = 'button'; b.id = 'v406DockMain'; b.className = 'v402DockBtn v406DockMain';
      b.setAttribute('data-ic', '⌂'); b.setAttribute('data-full', '메인'); b.setAttribute('data-short', '메인');
      b.setAttribute('aria-label', '유저 HoneyWay 첫 화면으로');
      b.innerHTML = '<span class="v404Lb">메인</span>';
      var home = el('v402DockHome');
      if (home && home.parentNode === dock) dock.insertBefore(b, home.nextSibling);
      else dock.insertBefore(b, dock.firstChild);
      b.addEventListener('click', function (ev) {
        try { ev.preventDefault(); } catch (e0) { }
        try { ev.stopPropagation(); } catch (e1) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
        openMain();
      }, false);
    }
    var lb = b.querySelector('.v404Lb'); if (lb) setText(lb, '메인');
  }
  function finishOpenMain(shopId) {
    try {
      var b = window.jb381 && jb381.book; var R = b && b.state ? b.state() : null;
      if (R) { R.view = 'shops'; R.shop = null; R.msg = ''; R.err = ''; }
      if (b && b.refresh) b.refresh(true);
      if (b && b.paintState) b.paintState(R);
    } catch (e0) { }
    try { var M = CH3(); if (M && M.render) M.render(); } catch (e1) { }
    try { decorateBeechat(); } catch (e2) { }
  }
  function openMain() {
    var t = T402();
    try { if (t && t.isSplit && t.isSplit()) t.exitSplit(true); } catch (e0) { }
    try { if (t && t.state) { t.state().posHome = false; } } catch (e0b) { }
    try { var om = el('v381OwnerModal'); if (om && !om.hidden && window.jb381 && jb381.sector && jb381.sector.switchTo) jb381.sector.switchTo('user'); } catch (e1) { }
    try { var p = P400(); if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(true); } catch (e2) { }
    try { var w = W389(); var ws = w && w.state ? w.state() : null; if (ws && (ws.win === 'open' || ws.win === 'max') && w.minimize) w.minimize(); } catch (e3) { }
    try {
      var p2 = P400(); var ps = p2 && p2.state ? p2.state() : null;
      if (ps) { if (ps.hw && ps.hw.state === 'open' && p2.minimize) p2.minimize('hw'); if (ps.chat && ps.chat.state === 'open' && p2.minimize) p2.minimize('chat'); }
    } catch (e4) { }
    try { var b0 = window.jb381 && jb381.book; var R0 = b0 && b0.state ? b0.state() : null; if (R0) { R0.view = 'shops'; R0.shop = null; R0.msg = ''; R0.err = ''; } } catch (e5) { }
    try { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'autoreserve' }); } catch (e6) { }
    S.mainAt = Date.now();
    try { setTimeout(function () { finishOpenMain(); }, 420); } catch (e7) { }
    try { if (t && t.sync) t.sync(); } catch (e8) { }
    return true;
  }

  /* =====================================================================
     ① BeeChat [가게] 전용 탭 · 가게별 파스텔 방 카드 (오너/포스 모드 전용)
     ===================================================================== */
  var SHOP_ICO = '<svg class="ch3-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 9.5 5 4h14l1.5 5.5"/><path d="M4.5 9.5V20h15V9.5"/><path d="M9.5 20v-6h5v6"/></svg>';
  function shopTabItems() {
    var out = [];
    try { var w = W389(); if (w && w.chatRooms && w.chatRooms.items) out = w.chatRooms.items() || []; } catch (e) { }
    return out;
  }
  function shopTabSigOf(items) {
    var p = [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i]; p.push([it.roomId, it.shopId, it.displayName, it.status, it.preview, it.unread, it.at].join('~'));
    }
    return p.join('|');
  }
  function renderShopTab(app, st) {
    var main = el('ch3Main'); if (!main) return;
    var items = shopTabItems();
    var sig = 'shop|' + shopTabSigOf(items) + '|' + oShops().length;
    if (main.getAttribute('data-v406-shoptab') === sig && el('v406ShopTab')) return;
    var wrap = '<div class="v406ShopTab" id="v406ShopTab" data-n="' + items.length + '">' +
      '<div class="v406ShopTabHead"><b>가게 예약 · 문의 메시지</b><span>' + items.length + '개</span></div>' +
      '<p class="v406ShopTabNote">예약 손님과의 1:1 대화만 모아 보여요 · 개인 채팅과 섞이지 않아요</p>';
    if (!items.length) {
      wrap += '<div class="ch3-empty" id="v406ShopEmpty" style="padding-top:36px">아직 가게 예약 · 문의 메시지가 없어요</div>';
    } else {
      wrap += '<div class="v406ShopList" id="v406ShopList">';
      var w = W389();
      for (var i = 0; i < items.length; i++) {
        var it = items[i]; var html = '';
        try { html = (w && w.chatRooms && w.chatRooms.rowHtml) ? w.chatRooms.rowHtml(it) : ''; } catch (e0) { html = ''; }
        wrap += html;
      }
      wrap += '</div>';
    }
    wrap += '</div>';
    main.innerHTML = wrap;
    main.setAttribute('data-v406-shoptab', sig);
    /* 방 카드에 가게 고유 색 파스텔 + 가게 번호 라벨 */
    var rows = qsa('.ch3-room', main);
    var idxByRoom = {}; for (var k = 0; k < items.length; k++) idxByRoom[String(items[k].roomId)] = items[k];
    for (var r = 0; r < rows.length; r++) {
      var row = rows[r]; var rid = String(row.getAttribute('data-v393-bkroom') || '');
      var itm = idxByRoom[rid] || null;
      var sid = itm ? String(itm.shopId || '') : '';
      var sidx = shopIndexById(sid); if (!sidx && itm) sidx = shopIndexById(String(itm.shopId || ''));
      var ownerShop = !!sidx;
      addCls(row, 'v406ShopRoom'); addCls(row, clsOf(sidx)); setAttr(row, 'data-shop-idx', sidx); setAttr(row, 'data-shop-id', sid);
      var topEl = qs('.ch3-roomtop', row);
      if (topEl && !qs('.v406RoomShop', topEl)) {
        if (ownerShop) {
          var tag = document.createElement('span'); tag.className = 'v406RoomShop v406C' + cNum(sidx);
          tag.textContent = shopLabel(sid, sidx);
          try { topEl.insertBefore(tag, topEl.firstChild); } catch (eT) { }
        } else { addCls(row, 'v406ShopRoomOther'); }
      }
    }
  }
  function decorateBeechat() {
    var app = el('ch3App'); if (!app || app.hidden) return;
    var M = CH3(); var st = M && M.getState ? M.getState() : null; if (!st) return;
    var owner = isOwnerPos();
    var tabs = el('ch3Tabs5');
    if (tabs) {
      var shopTab = tabs.querySelector('[data-v406-tab="shop"]');
      var auto = tabs.querySelector('.ch3-tabAuto');
      if (owner) {
        if (!shopTab) {
          shopTab = document.createElement('button');
          shopTab.type = 'button'; shopTab.className = 'ch3-tab v406TabShop';
          shopTab.setAttribute('data-act', 'tab'); shopTab.setAttribute('data-tab', 'shop'); shopTab.setAttribute('data-v406-tab', 'shop'); shopTab.setAttribute('role', 'tab');
          shopTab.innerHTML = '<i>' + SHOP_ICO + '</i><span class="ch3-tablab">가게</span>';
          var grp = tabs.querySelector('[data-tab="groups"]');
          if (grp && grp.parentNode === tabs) tabs.insertBefore(shopTab, grp); else tabs.appendChild(shopTab);
          /* v415 ①: 139번 — [가게] 탭 배지(예약 대화방·가게 문의 미읽음)를 탭이 새로 생길 때마다 바로 다시 붙인다 */
          try { if (window.jb389OwnerWin && jb389OwnerWin.badges && jb389OwnerWin.badges.sync) jb389OwnerWin.badges.sync(); } catch (eSB0) { }
        }
        if (auto) auto.style.display = 'none';
        var onShop = st.view === 'tabs' && st.tab === 'shop';
        if (onShop) addCls(shopTab, 'on'); else rmCls(shopTab, 'on');
        setAttr(shopTab, 'aria-selected', onShop ? 'true' : 'false');
      } else {
        if (shopTab && shopTab.parentNode) shopTab.parentNode.removeChild(shopTab);
        if (auto) auto.style.display = '';
        /* v416 ②: 오너 모드 OFF 인데 [가게] 탭에 머물러 있으면 유저 모드 기본 탭(HoneyWay)으로 돌린다 */
        if (st.tab === 'shop') { st.tab = 'autoreserve'; try { if (M && M.render) M.render(); } catch (eSW) { } }
      }
      /* v416 ②: [가게] 탭 배지(예약방·가게 미읽음)가 탭바 재생성으로 사라졌을 때만 다시 붙인다(매번 호출 시 옵저버 무한 반복 방지) */
      if (owner && !el('v415ShopTabBadge')) { try { var w9 = W389(); if (w9 && w9.badges && w9.badges.sync) w9.badges.sync(); } catch (eSB9) { } }
    }
    if (!owner) return;
    if (st.open && st.view === 'tabs' && st.tab === 'shop') { renderShopTab(app, st); return; }
    var main = el('ch3Main');
    if (main && main.getAttribute('data-v406-shoptab')) { main.removeAttribute('data-v406-shoptab'); }
    if (st.open && st.view === 'tabs' && st.tab === 'chats') {
      /* 오너 모드에서는 예약/문의 방을 [가게] 탭에서만 — 개인 [채팅]과 분리 */
      var bkRows = qsa('#ch3Main .v393BkRoomRow', app);
      for (var i = 0; i < bkRows.length; i++) { if (bkRows[i].parentNode) bkRows[i].parentNode.removeChild(bkRows[i]); }
    }
  }

  /* =====================================================================
     ⑧ BeeChat 단독 전체 화면(오너/포스 모드) — · ❐ 버튼 상시 노출
     ===================================================================== */
  function decorateCh3Controls() {
    var app = el('ch3App');
    var wrap = el('v406Ch3Btns');
    if (!app || app.hidden || !isOwnerPos()) { if (wrap && wrap.parentNode) wrap.parentNode.removeChild(wrap); return; }
    var head = qs('.ch3-header', app); if (!head) return;
    var inSplit = false; try { var t = T402(); inSplit = !!(t && t.isSplit && t.isSplit()); } catch (e0) { }
    if (inSplit || head.querySelector('[data-v403-ch3]')) { if (wrap && wrap.parentNode) wrap.parentNode.removeChild(wrap); return; }
    if (!wrap || wrap.parentNode !== head) {
      if (wrap && wrap.parentNode) wrap.parentNode.removeChild(wrap);
      wrap = document.createElement('span'); wrap.className = 'v406Ch3Btns'; wrap.id = 'v406Ch3Btns';
      wrap.innerHTML = '<button type="button" class="v406Ch3Btn" id="v406Ch3MinBtn" data-v406-ch3="min" aria-label="숨기기" title="숨기기">—</button>' +
        '<button type="button" class="v406Ch3Btn" id="v406Ch3SizeBtn" data-v406-ch3="size" aria-label="창 크기 줄이기" title="창 크기 줄이기">❐</button>';
      head.appendChild(wrap);
    }
    var szb = el('v406Ch3SizeBtn');
    if (szb) {
      var small = hasCls(app, 'v406Ch3Small');
      setText(szb, small ? '□' : '❐');
      var lab = small ? '원래 크기로' : '창 크기 줄이기';
      setAttr(szb, 'aria-label', lab); setAttr(szb, 'title', lab);
    }
  }
  function onCh3CtlClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b = tg.closest('[data-v406-ch3]'); if (!b) return;
      ev.preventDefault(); try { ev.stopPropagation(); } catch (e0) { } try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e1) { }
      var act = String(b.getAttribute('data-v406-ch3') || '');
      var app = el('ch3App');
      if (act === 'min') {
        try { if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); else if (app) app.hidden = true; } catch (e2) { }
      } else if (act === 'size') {
        if (app) { if (hasCls(app, 'v406Ch3Small')) rmCls(app, 'v406Ch3Small'); else addCls(app, 'v406Ch3Small'); }
        S.ch3Small = !!(app && hasCls(app, 'v406Ch3Small'));
        decorateCh3Controls();
      }
    } catch (e) { }
  }

  /* =====================================================================
     ⑨ 핸즈프리 정중앙 큰 번역문 바로 위 — 내가 말한 원문(STT) 작게 병기
     ===================================================================== */
  function ensureCapSrc() {
    var s = el('v406CapSrc');
    if (s) return s;
    try {
      s = document.createElement('div'); s.id = 'v406CapSrc'; s.setAttribute('aria-hidden', 'true');
      s.innerHTML = '<i></i>';
      (document.body || document.documentElement).appendChild(s);
    } catch (e) { }
    return s;
  }
  function readSourceText() {
    if (S.capSrcOverride) return S.capSrcOverride;
    try {
      var inp = el('input');
      if (inp && typeof inp.value === 'string') {
        var v = String(inp.value || '').replace(/\s+/g, ' ').trim();
        if (v) return v;
      }
    } catch (e) { }
    return '';
  }
  function syncCapSrc() {
    var c = el('v405Cap'); var s = ensureCapSrc(); if (!s) return;
    var srcCap = readSourceText();
    if (!c || !hasCls(c, 'on')) {
      if (hasCls(s, 'on')) rmCls(s, 'on');
      if (S.capSrc) { var i0 = s.querySelector('i'); if (i0) i0.textContent = ''; S.capSrc = ''; }
      if (!hasCls(c || {}, 'on')) S.capSrcOverride = '';
      return;
    }
    var capTxt = ''; try { var ci = c.querySelector('i'); capTxt = ci ? String(ci.textContent || '').replace(/\s+/g, ' ').trim() : ''; } catch (e0) { }
    if (!srcCap || srcCap === capTxt) {
      if (hasCls(s, 'on')) rmCls(s, 'on');
      S.capSrc = '';
      return;
    }
    var i = s.querySelector('i'); if (i) setText(i, srcCap);
    addCls(s, 'on');
    S.capSrc = srcCap;
    try {
      var cr = c.getBoundingClientRect(); var sr = s.getBoundingClientRect();
      var top = Math.round(cr.top - sr.height - 10);
      if (top < 8) top = 8;
      var cur = String(s.style.top || '');
      if (cur !== (top + 'px')) s.style.top = top + 'px';
    } catch (e1) { }
  }
  window.jb406CaptionSource = function (text) {
    S.capSrcOverride = String(text == null ? '' : text).replace(/\s+/g, ' ').trim();
    syncCapSrc();
    return S.capSrcOverride;
  };

  /* =====================================================================
     ⑩ 오너 모드 사장 인증 30분 유지 · 무조작 자동 잠금
     ===================================================================== */
  function realPinHas() {
    try {
      var u = window.jb397Ux;
      if (u && u.pin && u.__v406OrigHas) return !!u.__v406OrigHas();
      if (u && u.pin && typeof u.pin.has === 'function') return !!u.pin.has();
    } catch (e) { }
    return false;
  }
  function hookPin() {
    try {
      var u = window.jb397Ux; if (!u || !u.pin || u.__v406Hooked) return;
      var origHas = u.pin.has;
      u.__v406OrigHas = function () { try { return !!origHas.call(u.pin); } catch (e) { return false; } };
      u.pin.has = function () {
        try { if (S.ownerUnlocked) return false; } catch (e0) { }
        return !!origHas.call(u.pin);
      };
      u.__v406Hooked = true;
    } catch (e1) { }
  }
  function hookSetRole() {
    try {
      var j = J381(); if (!j || !j.owner || j.owner.__v406Hooked) return;
      var orig = j.owner.setRole;
      if (typeof orig !== 'function') return;
      j.owner.setRole = function (r) {
        var om0 = document.getElementById('v381OwnerModal');
        var wasHidden = !om0 || om0.hidden;
        var out = orig.apply(this, arguments);
        try { if (wasHidden && om0) om0.hidden = true; } catch (eH) { }
        try {
          if (String(r) === 'owner') { S.ownerUnlocked = true; S.lockAt = Date.now(); S.lockLog.push({ ev: 'unlock', at: S.lockAt }); }
          else { S.ownerUnlocked = false; S.lockLog.push({ ev: 'lock', at: Date.now() }); }
        } catch (e0) { }
        return out;
      };
      j.owner.__v406Hooked = true;
    } catch (e1) { }
  }
  function noteActivity() {
    if (!S.ownerUnlocked) return;
    S.lockAt = Date.now();
  }
  function lockNow(reason) {
    var was = S.ownerUnlocked;
    S.ownerUnlocked = false;
    S.lockLog.push({ ev: 'autolock', reason: String(reason || ''), at: Date.now() });
    try { var j = J381(); if (j && j.owner && j.owner.setRole) j.owner.setRole('staff'); } catch (e0) { }
    try { if (window.jb397Ux && typeof window.jb397Ux.applyLockUi === 'function') window.jb397Ux.applyLockUi(); } catch (e1) { }
    decorateOwner();
    if (was) { try { toast('30분 동안 조작이 없어 직원 모드로 잠겼어요 · [사장]을 눌러 PIN을 입력해 주세요'); } catch (e2) { } }
    return S.ownerUnlocked;
  }
  function lockTick() {
    hookPin(); hookSetRole();
    if (!S.ownerUnlocked) return;
    if (!realPinHas()) { /* PIN 미설정 계정은 잠글 수 없으니 유지 */ S.lockAt = Date.now(); return; }
    if (Date.now() - S.lockAt >= LOCK_IDLE_MS) lockNow('idle30m');
  }

  /* =====================================================================
     클릭 · 입력 위임
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* ③ 다중 선택 모드 — 달력 날짜 클릭은 선택 토글(원래 날짜 선택 막음) */
      if (S.multi.mode) {
        var day = tg.closest('#v381OwnerCal .v381CalDay[data-v381-act="ownerCalDay"]');
        if (day && !day.disabled) {
          try { ev.preventDefault(); } catch (e0) { }
          try { ev.stopPropagation(); } catch (e1) { }
          try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
          toggleMultiDate(String(day.getAttribute('data-day') || ''));
          return;
        }
      }
      var mb = tg.closest('[data-v406-multi]');
      if (mb) {
        try { ev.preventDefault(); } catch (e3) { } try { ev.stopPropagation(); } catch (e4) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e5) { }
        openMulti(String(mb.getAttribute('data-v406-multi') || 'open'));
        return;
      }
      if (tg.closest('#v406MultiApply')) {
        try { ev.preventDefault(); } catch (e6) { } try { ev.stopPropagation(); } catch (e7) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e8) { }
        if (S.multi.mode === 'off') applyOffMulti(true); else applyOpenMulti();
        return;
      }
      if (tg.closest('#v406MultiUnapply')) {
        try { ev.preventDefault(); } catch (e9) { } try { ev.stopPropagation(); } catch (e10) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e11) { }
        applyOffMulti(false);
        return;
      }
      if (tg.closest('#v406MultiCancel')) {
        try { ev.preventDefault(); } catch (e12) { } try { ev.stopPropagation(); } catch (e13) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e14) { }
        resetMulti(); decorateSchedule();
        return;
      }
      /* ④ [업로드] */
      if (tg.closest('#v406UploadBtn')) {
        try { ev.preventDefault(); } catch (e15) { } try { ev.stopPropagation(); } catch (e16) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e17) { }
        startUpload();
        return;
      }
      /* ⑤ 가게 전환 연동 — 예약 현황 가게 칩 · 오너 모드 지점 선택 */
      var chip = tg.closest('#v389ShopChips [data-v389="shopchip"]');
      if (chip) {
        var sid = String(chip.getAttribute('data-id') || '');
        try { setTimeout(function () { if (sid) setShop(sid, 'v389chip'); else { decorateV389(); decorateHw(); } }, 20); } catch (e18) { }
        return;
      }
      var sw = tg.closest('[data-v381-act="ownerShopSwitch"]');
      if (sw) {
        var id2 = String(sw.getAttribute('data-id') || '');
        try { setTimeout(function () { if (id2) setShop(id2, 'ownerSwitch'); }, 20); } catch (e19) { }
        return;
      }
    } catch (e) { }
  }
  function onDocInput() { noteActivity(); }

  /* =====================================================================
     관찰자 · tick · init
     ===================================================================== */
  function attachObs() {
    var list = [
      ['v389WinBody', decorateV389],
      ['v400HwBody', decorateHw],
      ['v381OwnerModal', function () { decorateOwner(); decorateSchedule(); decoratePreview(); }],
      ['ch3App', function () { decorateBeechat(); decorateCh3Controls(); }],
      ['v402Dock', ensureDockMain],
      ['v405Cap', syncCapSrc],
      ['out', function () { try { setTimeout(syncCapSrc, 25); } catch (e) { } }]
    ];
    for (var i = 0; i < list.length; i++) {
      var id = list[i][0], fn = list[i][1];
      var n = el(id); if (!n) continue;
      var flag = '__v406o_' + id; if (n[flag]) continue;
      n[flag] = true;
      try {
        (function (f) {
          var mo = new MutationObserver(function () { try { f(); } catch (e) { } });
          mo.observe(n, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['class', 'hidden', 'data-tab'] });
        })(fn);
      } catch (e) { }
    }
  }
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { lockTick(); } catch (e0) { }
    try { hookSetRole(); } catch (e0b) { }
    try { ensureDockMain(); } catch (e1) { }
    try { decorateV389(); } catch (e2) { }
    try { decorateHw(); } catch (e3) { }
    try { decorateOwner(); } catch (e4) { }
    try { decorateSchedule(); } catch (e5) { }
    try { decoratePreview(); } catch (e6) { }
    try { decorateBeechat(); } catch (e7) { }
    try { decorateCh3Controls(); } catch (e8) { }
    try { syncCapSrc(); } catch (e9) { }
    try { attachObs(); } catch (e10) { }
  }
  function decorateAll() { try { decorateV389(); decorateHw(); decorateOwner(); decorateSchedule(); decoratePreview(); decorateBeechat(); decorateCh3Controls(); } catch (e) { } }

  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    try { hookPin(); } catch (e1) { }
    try { hookSetRole(); } catch (e2) { }
    try { document.addEventListener('click', onCh3CtlClick, true); } catch (e3) { }
    try { document.addEventListener('click', onDocClick, false); } catch (e4) { }
    try { document.addEventListener('pointerdown', noteActivity, true); } catch (e5) { }
    try { document.addEventListener('keydown', noteActivity, true); } catch (e6) { }
    try { document.addEventListener('input', onDocInput, true); } catch (e7) { }
    try { document.addEventListener('scroll', noteActivity, true); } catch (e8) { }
    try { window.addEventListener('resize', function () { try { syncCapSrc(); } catch (eR) { } }, false); } catch (e9) { }
    try { document.addEventListener('jb406shop', function () { try { decorateAll(); } catch (eD) { } }, false); } catch (e10) { }
    /* v415 ①: 139번 — 예약 목록/상태 변경(jb415sync) 시 BeeChat [가게] 탭 목록을 즉시 다시 그린다 */
    try { document.addEventListener('jb415sync', function () { try { decorateBeechat(); } catch (e15) { } }, false); } catch (e15b) { }
    try { setInterval(tick, 420); } catch (e11) { }
    try { setTimeout(tick, 500); } catch (e12) { }
    try { setTimeout(tick, 1400); } catch (e13) { }
    try { setTimeout(tick, 2600); } catch (e14) { }
  }

  window.jb406Ux = {
    version: VERSION,
    PALETTE: PALETTE, LOCK_IDLE_MS: LOCK_IDLE_MS,
    state: function () { return S; },
    palette: function (idx) { return palOf(idx); },
    shopIndex: shopIndexById, shopLabel: shopLabel, shopById: shopById, currentShop: currentShop,
    setShop: setShop, openMain: openMain, startUpload: startUpload,
    multi: { open: openMulti, toggle: toggleMultiDate, applyOpen: applyOpenMulti, applyOff: applyOffMulti, cancel: function () { resetMulti(); decorateSchedule(); }, state: function () { return S.multi; } },
    ownerLock: {
      isUnlocked: function () { return !!S.ownerUnlocked; },
      lastAt: function () { return S.lockAt; },
      idleMs: function () { return Date.now() - S.lockAt; },
      realPinHas: realPinHas,
      lockNow: lockNow,
      simulateIdle: function (ms) { S.lockAt = Date.now() - (Number(ms) || 0); return S.lockAt; },
      tick: lockTick,
      log: function () { return S.lockLog.slice(); }
    },
    captionSource: function (text) { return window.jb406CaptionSource(text); },
    tick: tick, decorate: decorateAll
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
