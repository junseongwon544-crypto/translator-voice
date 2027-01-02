/* =====================================================================
   v408 UX — 원준성 님 2026-12-31 새벽 실기기 확정 11건
   ---------------------------------------------------------------------
   ① 오너 달력 드래그 범위 선택 & 월 자동 넘김
        · [영업일 다중 선택] · [휴무일 다중 선택] 버튼 2개 제거(숨김)
        · 달력 날짜를 찍고 쭉 드래그(포인터·터치)하면 연속 범위 자동 선택
        · 1일 앞 / 말일 뒤 빈칸에 이전 달 · 다음 달 날짜를 연한 회색으로 채움(드래그 가능)
        · 월말에서 다음 달 칸/오른쪽 가장자리로 드래그하면 자동으로 다음 달로 넘어가며 이어서 선택
        · 1일이든 여러 날이든 아래 시간표 작성 화면은 항상 그대로 · 상단 라벨만
          "1월 7일 (목)" → "1월 2일 ~ 1월 6일 (5일 선택)" · 아래 선택 바 [영업일로 적용] [휴무 지정] [휴무 해제] [취소]
   ② 오너 등록 1직선 마법사 — v381 버튼 라벨(정보 저장 · 다음 단계 / 저장 · 다음 단계 / 저장 · 미리 보기) +
        저장 성공 초록 "저장되었습니다." 토스트 → 자동으로 다음 탭(섹션·품목 → 시간표 → 미리 보기) 전환 + 상단 스크롤
   ③ 지점별 전체 창 테마 컬러 통일 — 1 파랑 / 2 노랑 / 3 초록 / 4 보라
        · 예약 현황 · HoneyWay · 오너 모드 3창의 헤더 바 · 은은한 배경 톤 · 강조 버튼 · 테두리 전체
        · BeeChat [가게] 방 목록 및 해당 가게 대화방 메시지 배경 톤까지 같은 지점 색
   ④ BeeChat 단독 플로팅 창(❐) 드래그 이동(헤더) · 모서리 드래그 크기 조절
   ⑤ [2분할]·[3분할] 전환 시 BeeChat 플로팅 잔여 스타일(v406Ch3Small · 인라인 좌표) 강제 리셋 (v402 패치와 함께)
   ⑥ [문의하기] 첫 인사 자동 문구 "안녕하세요! [가게명] 문의드려요." (ko/en/th/vi/ja/zh/es) — v381 chatWithShop 이 이 훅을 부른다
   ⑦ 가게 전용 알림 음성 4종(문의 · 예약 · 취소 요청 · 취소 불가) + B 목소리 ko-kr-storyteller-9 (v389 · v402 패치)
   ⑧ 대표 사진 전환 효과 확장 + [전환 효과 ▾] | [속도 ▾] | [밝기·분위기 ▾] 3칸 조합 — 새 효과 CSS · 밝기·분위기 9종 CSS
   ⑨ HoneyWay [가] 빠른 시트(#v396FontSheet) 열릴 때 글씨체 34종 드롭다운 즉시 표시 보장(v396 패치 + 옵저버)
   ⑩ BeeChat 설정 안에 [글꼴 · 글씨 크기] 바로 가기 버튼
   ⑪ 하단 작업 표시줄(포스 창 바) 접기 · 펼치기(v / ^) 손잡이
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems v402-loader 가 v407-ux.js 다음에 불러온다.
   · 신규 API: window.jb408Ux
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb408Ux) return;

  var VERSION = 408;
  var VOICE_B = 'ko-kr-storyteller-9';
  var PALETTE = [
    { main: '#2563EB', bg: '#EFF6FF', bg2: '#DBEAFE', border: '#BFDBFE', ink: '#1D4ED8' },
    { main: '#D97706', bg: '#FEFCE8', bg2: '#FEF3C7', border: '#FDE68A', ink: '#B45309' },
    { main: '#059669', bg: '#ECFDF5', bg2: '#D1FAE5', border: '#A7F3D0', ink: '#047857' },
    { main: '#7C3AED', bg: '#F5F3FF', bg2: '#EDE9FE', border: '#DDD6FE', ink: '#6D28D9' }
  ];
  var WD = ['일', '월', '화', '수', '목', '금', '토'];
  var LS_HERO = 'jb408_hero_v1';
  var LS_DOCK = 'jb408_dock_min_v1';
  var HERO_FX_BASE = ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip', 'random', 'none'];
  var HERO_FX_EXT = ['curtain', 'iris', 'diag_wipe', 'rot_zoom', 'vslide'];
  var HERO_MOOD = ['default', 'bright', 'flash', 'blackfade', 'glow', 'warm', 'cool', 'dark', 'mono'];

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function hasCls(n, c) { try { return !!(n && n.classList && n.classList.contains(c)); } catch (e) { return false; } }
  function addCls(n, c) { try { if (n && n.classList && c && !n.classList.contains(c)) n.classList.add(c); } catch (e) { } }
  function rmCls(n, c) { try { if (n && n.classList && c && n.classList.contains(c)) n.classList.remove(c); } catch (e) { } }
  function setAttr(n, k, v) { try { if (n && n.getAttribute(k) !== String(v)) n.setAttribute(k, String(v)); } catch (e) { } }
  function setText(n, t) { try { if (n && n.textContent !== String(t)) n.textContent = String(t); } catch (e) { } }
  function setImp(n, prop, val) { try { if (n && n.style) n.style.setProperty(prop, val, 'important'); } catch (e) { } }
  function clrImp(n, prop) { try { if (n && n.style) n.style.removeProperty(prop); } catch (e) { } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function parseYmd(s) { var p = String(s || '').split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function validDate(s) { return /^\d{4}-\d{2}-\d{2}$/.test(String(s || '')); }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function fmtDate(ds) { try { var d = parseYmd(ds); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 (' + WD[d.getDay()] + ')'; } catch (e) { return String(ds || ''); } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function W389State() { try { var w = window.jb389OwnerWin; return (w && w.state) ? w.state() : null; } catch (e) { return null; } }
  function T402() { try { return window.jb402TabletDesktop || null; } catch (e) { return null; } }
  function U406() { try { return window.jb406Ux || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = CH3(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function isOwnerPos() {
    try { var t = T402(); if (t && t.isAuthed && t.isAuthed()) return true; } catch (e0) { }
    try { var j = J381(); if (j && j.sector && j.sector.isAuthed && j.sector.isAuthed()) return true; } catch (e1) { }
    return false;
  }
  function isSplitNow() { try { var t = T402(); return !!(t && t.isSplit && t.isSplit()); } catch (e) { return false; } }

  var S = {
    started: false, shopKey: '', shopNow: 0, roomNow: 0,
    dockMin: false, dockReady: false,
    wiz: { pending: '', lastNote: '', lastKind: '', lastAt: 0, timer: 0, sawBusy: false },
    heroRef: null, lastFormShop: '',
    ch3Float: { on: false, left: 0, top: 0, w: 0, h: 0 },
    greenTimer: 0, lastPaintAt: 0, suppressClickUntil: 0
  };
  var D = { down: false, active: false, anchor: '', last: '', dates: {}, moved: false, pointerId: null, lastTurnAt: 0, lastTurnMonth: '', pivot: null };
  var DM = { kind: '', id: null, x: 0, y: 0, left: 0, top: 0, w: 0, h: 0 };

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var out = [];
    /* ---------- ③ 지점별 전체 창 테마 컬러 ---------- */
    for (var i = 0; i < PALETTE.length; i++) {
      var p = PALETTE[i], n = i + 1;
      out.push('html[data-v408-shop="' + n + '"]{--v408Main:' + p.main + ';--v408Bg:' + p.bg + ';--v408Bg2:' + p.bg2 + ';--v408Border:' + p.border + ';--v408Ink:' + p.ink + '}');
    }
    /* 예약 현황 창 */
    out.push('html[data-v408-shop] #v389Win{border-color:var(--v408Main) !important;background:var(--v408Bg) !important}');
    out.push('html[data-v408-shop] #v389Win .v389Tbar{background:linear-gradient(135deg,var(--v408Main),var(--v408Ink)) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v389Win .v389Tbar .v389Ttl,html[data-v408-shop] #v389Win .v389Tbar .v389Tico{color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v389Win .v389Tbar .v389Wb{background:rgba(255,255,255,.24) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v389Win .v389Body{background:var(--v408Bg) !important}');
    out.push('html[data-v408-shop] #v389Win .v389Act.appr,html[data-v408-shop] #v389Win .v389Act.pri{background:var(--v408Main) !important;border-color:var(--v408Main) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v389Win .v389ShopChip.on{background:var(--v408Main) !important;border-color:var(--v408Main) !important}');
    out.push('html[data-v408-shop] #v389Win .v389Card,html[data-v408-shop] #v389Win .v389Bk{border-color:var(--v408Border) !important}');
    /* HoneyWay 창 */
    out.push('html[data-v408-shop] #v400HwWin{border-color:var(--v408Main) !important;background:var(--v408Bg) !important}');
    out.push('html[data-v408-shop] #v400HwWin .v400Tbar{background:linear-gradient(135deg,var(--v408Main),var(--v408Ink)) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v400HwWin .v400Tbar .v400Ttl,html[data-v408-shop] #v400HwWin .v400Tbar .v400SubT{color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v400HwWin .v400Tbar .v400Wb{background:rgba(255,255,255,.24) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v400HwWin .v400Body{background:var(--v408Bg) !important}');
    out.push('html[data-v408-shop] #v400HwWin .v400HwBtns button{background:var(--v408Main) !important;border-color:var(--v408Main) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v400HwWin .v400HwTop{border-color:var(--v408Border) !important}');
    /* 오너 모드 창 */
    out.push('html[data-v408-shop] #v381OwnerModal .v381Sheet{background:var(--v408Bg) !important;border:1.5px solid var(--v408Main) !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead{background:linear-gradient(135deg,var(--v408Main),var(--v408Ink)) !important;color:#FFFFFF !important;border-radius:14px !important;padding:9px 10px !important;border-bottom:0 !important;box-sizing:border-box}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v397DdBtn,html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v397DdName,html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v381X,html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v393BranchAdd,html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v397LockBtn,html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v397RoleBtn{color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v397DdBtn{background:rgba(255,255,255,.18) !important;border-color:rgba(255,255,255,.4) !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381Head.v393OwnerHead .v393BranchAdd{background:rgba(255,255,255,.22) !important;border-color:rgba(255,255,255,.45) !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381BtnPri{background:var(--v408Main) !important;border-color:var(--v408Main) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381Tab.on,html[data-v408-shop] #v381OwnerModal .v381Tabs .v381Tab.on{background:var(--v408Main) !important;border-color:var(--v408Main) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381CalDay.on,html[data-v408-shop] #v381OwnerModal .v381CalDay.has{background:var(--v408Bg2) !important;border-color:var(--v408Main) !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381SecChip.on{background:var(--v408Main) !important;border-color:var(--v408Main) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v393OwnerTabs,html[data-v408-shop] #v381OwnerModal .v381Note{border-color:var(--v408Border) !important}');
    out.push('html[data-v408-shop] #v381OwnerModal .v381Fld input:focus,html[data-v408-shop] #v381OwnerModal .v381Fld textarea:focus,html[data-v408-shop] #v381OwnerModal .v381Fld select:focus{border-color:var(--v408Main) !important}');
    /* BeeChat [가게] 방 목록 · 대화방 메시지 배경 톤 */
    out.push('html[data-v408-shop] #ch3App .ch3-room.v406ShopRoom:not(.v406ShopRoomOther){background:var(--v408Bg) !important;border-color:var(--v408Border) !important;border-left-color:var(--v408Main) !important}');
    out.push('html[data-v408-shop] #ch3App .v406RoomShop{background:var(--v408Main) !important}');
    out.push('html[data-v408-shop] #ch3App.v408RoomShopNow .ch3-msgs{background:linear-gradient(180deg,var(--v408Bg),var(--v408Bg2)) !important}');
    out.push('html[data-v408-shop] #ch3App.v408RoomShopNow .ch3-bubble{background:#FFFFFF !important;border-color:var(--v408Border) !important}');
    out.push('html[data-v408-shop] #ch3App.v408RoomShopNow .ch3-msg.mine .ch3-bubble{background:var(--v408Main) !important;border-color:var(--v408Main) !important;color:#FFFFFF !important}');
    out.push('html[data-v408-shop] #ch3App.v408RoomShopNow .ch3-roomhead{border-bottom-color:var(--v408Border) !important}');
    out.push('html[data-v408-shop] #ch3App .v406ShopTabHead b{color:var(--v408Ink)}');

    /* ---------- ① 오너 달력 드래그 범위 선택 ---------- */
    out.push('#v406CalBtns{display:none !important}');
    out.push('#v406MultiBar{display:none !important}');
    out.push('#v381OwnerCal{user-select:none;-webkit-user-select:none}');
    out.push('#v381OwnerCal .v381CalDay{touch-action:none;-webkit-touch-callout:none}');
    out.push('#v381OwnerCal .v381CalDay.v408AdjDay{color:#9CA3AF !important;opacity:.78;background:transparent !important;border-style:dashed !important}');
    out.push('#v381OwnerCal .v381CalDay.v408AdjDay .v393CalNum{font-weight:700}');
    out.push('#v381OwnerCal .v381CalDay.v408DragSel{outline:3px solid #2563EB !important;outline-offset:-3px;background:#DBEAFE !important;color:#1E3A8A !important}');
    out.push('#v381OwnerCal .v381CalDay.v408DragSel.v408DragOff{outline-color:#DC2626 !important;background:#FEE2E2 !important;color:#7F1D1D !important}');
    out.push('#v381OwnerCal .v381CalDay.v408DragAnchor{box-shadow:0 0 0 2px #1D4ED8 inset !important}');
    out.push('#v381OwnerCal .v381CalDay.v408DragSel::after{content:"✓";position:absolute;top:2px;right:4px;font-size:10px;font-weight:900;color:#1D4ED8}');
    out.push('#v381OwnerCal .v381CalDay{position:relative}');
    out.push('#v408MultiBar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0 4px;padding:9px 10px;border-radius:13px;border:1.5px solid #2563EB;background:#EFF6FF;color:#1E3A8A;font-size:12px;font-weight:900;line-height:1.4}');
    out.push('html[data-theme="dark"] #v408MultiBar{background:rgba(37,99,235,.18);color:#DBEAFE}');
    out.push('#v408MultiBar b{flex:1 1 100%;font-size:12.5px;font-weight:900}');
    out.push('#v408MultiBar span.v408MHint{flex:1 1 100%;font-size:11px;font-weight:700;word-break:keep-all;opacity:.85}');
    out.push('.v408MBtn{flex:1 1 0;min-height:38px;padding:0 8px;border-radius:11px;border:1.5px solid rgba(37,99,235,.5);background:#FFFFFF;color:#1E3A8A;font-family:inherit;font-size:12px;font-weight:900;line-height:1.15;cursor:pointer;white-space:nowrap}');
    out.push('.v408MBtn.pri{background:#2563EB;border-color:#2563EB;color:#FFFFFF}');
    out.push('.v408MBtn.priOff{background:#DC2626;border-color:#DC2626;color:#FFFFFF}');
    out.push('html[data-theme="dark"] .v408MBtn{background:#1C2028;color:#DBEAFE;border-color:#3B82F6}');
    out.push('html[data-theme="dark"] .v408MBtn.pri{background:#2563EB;color:#FFFFFF}');

    /* ---------- ② 마법사 초록 토스트 ---------- */
    out.push('#v408GreenToast{position:fixed;left:50%;top:18%;transform:translate(-50%,-8px);z-index:100130;max-width:86vw;padding:11px 20px;border-radius:999px;background:#16A34A;color:#FFFFFF;font-size:14px;font-weight:900;box-shadow:0 10px 26px rgba(22,163,74,.35);opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease;white-space:nowrap}');
    out.push('#v408GreenToast.on{opacity:1;transform:translate(-50%,0)}');

    /* ---------- ④ BeeChat 단독 플로팅 창 이동·크기 조절 ---------- */
    out.push('.v408Ch3Rz{display:none;position:absolute;right:0;bottom:0;width:36px;height:36px;z-index:100080;cursor:nwse-resize;touch-action:none}');
    out.push('.v408Ch3Rz::after{content:"";position:absolute;right:7px;bottom:7px;width:13px;height:13px;border-right:2.5px solid rgba(43,33,16,.45);border-bottom:2.5px solid rgba(43,33,16,.45);border-radius:0 0 3px 0;pointer-events:none}');
    out.push('html[data-theme="dark"] .v408Ch3Rz::after{border-color:rgba(253,224,71,.6)}');
    out.push('#ch3App.v408Ch3Float{position:fixed !important;border-radius:18px !important;overflow:hidden !important;box-shadow:0 18px 50px rgba(0,0,0,.38) !important;z-index:100066 !important;border:1.5px solid rgba(43,33,16,.35) !important}');
    out.push('#ch3App.v408Ch3Float .v408Ch3Rz{display:block}');
    out.push('#ch3App.v408Ch3Float .ch3-header{cursor:move;touch-action:none}');
    out.push('html.v403Split #ch3App.v408Ch3Float{left:auto !important;top:auto !important;width:auto !important;height:auto !important;border-radius:0 !important;box-shadow:none !important}');
    out.push('html.v403Split .v408Ch3Rz{display:none !important}');

    /* ---------- ⑧ 대표 사진 전환 효과 확장 + 밝기·분위기 ---------- */
    out.push('.v408HeroRow{display:grid !important;grid-template-columns:repeat(3,minmax(0,1fr)) !important;gap:6px !important;flex-wrap:nowrap !important}');
    out.push('.v408HeroRow .v381Fld{min-width:0;margin:0 !important}');
    out.push('.v408HeroRow .v381Fld>span{font-size:11px !important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}');
    out.push('.v408HeroRow select{font-size:12px !important;padding:6px 4px !important;min-height:40px !important}');
    var H = '#ch3App .v397Hero';
    out.push(H + '[data-fx="curtain"] .v391HeroTrack .v386HeroSlide{opacity:1;clip-path:inset(0 0 0 50%);transition:clip-path .8s cubic-bezier(.65,0,.35,1);z-index:1}');
    out.push(H + '[data-fx="curtain"] .v391HeroTrack .v386HeroSlide.on{clip-path:inset(0 0 0 0);z-index:2}');
    out.push(H + '[data-fx="curtain"] .v388Ken{animation:none !important}');
    out.push(H + '[data-fx="iris"] .v391HeroTrack .v386HeroSlide{opacity:1;clip-path:circle(0% at 50% 50%);transition:clip-path .85s cubic-bezier(.4,0,.2,1);z-index:1}');
    out.push(H + '[data-fx="iris"] .v391HeroTrack .v386HeroSlide.on{clip-path:circle(75% at 50% 50%);z-index:2}');
    out.push(H + '[data-fx="iris"] .v388Ken{animation:none !important}');
    out.push(H + '[data-fx="diag_wipe"] .v391HeroTrack .v386HeroSlide{opacity:1;clip-path:polygon(0 0,0 0,0 100%,0 100%);transition:clip-path .8s cubic-bezier(.3,.7,.2,1);z-index:1}');
    out.push(H + '[data-fx="diag_wipe"] .v391HeroTrack .v386HeroSlide.on{clip-path:polygon(0 0,100% 0,100% 100%,0 100%);z-index:2}');
    out.push(H + '[data-fx="diag_wipe"] .v388Ken{animation:none !important}');
    out.push(H + '[data-fx="rot_zoom"] .v391HeroTrack .v386HeroSlide{opacity:0;transform:rotate(-8deg) scale(1.22);transition:transform .7s cubic-bezier(.2,.75,.2,1),opacity .5s ease;z-index:1}');
    out.push(H + '[data-fx="rot_zoom"] .v391HeroTrack .v386HeroSlide.on{opacity:1;transform:rotate(0deg) scale(1);z-index:2}');
    out.push(H + '[data-fx="rot_zoom"] .v388Ken{animation:none !important}');
    out.push(H + '[data-fx="vslide"] .v391HeroTrack .v386HeroSlide{opacity:1;transform:translateY(-100%);transition:transform .7s cubic-bezier(.22,.75,.25,1),opacity .35s ease;z-index:1}');
    out.push(H + '[data-fx="vslide"] .v391HeroTrack .v386HeroSlide.on{transform:translateY(0);z-index:2;opacity:1}');
    out.push(H + '[data-fx="vslide"] .v388Ken{animation:none !important}');
    out.push(H + '[data-mood="bright"] .v386HeroSlide .v388Ken,' + H + '[data-mood="bright"] .v386HeroSlide .v388HeroVid{filter:brightness(1.18) contrast(1.04) saturate(1.08)}');
    out.push(H + '[data-mood="warm"] .v386HeroSlide .v388Ken,' + H + '[data-mood="warm"] .v386HeroSlide .v388HeroVid{filter:sepia(.28) saturate(1.2) brightness(1.04)}');
    out.push(H + '[data-mood="cool"] .v386HeroSlide .v388Ken,' + H + '[data-mood="cool"] .v386HeroSlide .v388HeroVid{filter:saturate(.82) hue-rotate(-12deg) contrast(1.06)}');
    out.push(H + '[data-mood="dark"] .v386HeroSlide .v388Ken,' + H + '[data-mood="dark"] .v386HeroSlide .v388HeroVid{filter:brightness(.62) contrast(1.08)}');
    out.push(H + '[data-mood="mono"] .v386HeroSlide .v388Ken,' + H + '[data-mood="mono"] .v386HeroSlide .v388HeroVid{filter:grayscale(1) contrast(1.08)}');
    out.push(H + '[data-mood="glow"]::after{content:"";position:absolute;inset:0;z-index:6;pointer-events:none;background:radial-gradient(ellipse at 50% 35%,rgba(255,255,255,.32),rgba(255,255,255,0) 62%)}');
    out.push(H + '[data-mood="flash"]::after{content:"";position:absolute;inset:0;z-index:7;pointer-events:none;background:#FFFFFF;animation:v408Flash 2.6s ease-out infinite}');
    out.push(H + '[data-mood="blackfade"]::after{content:"";position:absolute;inset:0;z-index:7;pointer-events:none;background:#000000;animation:v408BlackFade 2.6s ease-in-out infinite}');
    out.push('@keyframes v408Flash{0%{opacity:0}8%{opacity:.82}26%{opacity:0}100%{opacity:0}}');
    out.push('@keyframes v408BlackFade{0%{opacity:0}50%{opacity:.42}100%{opacity:0}}');

    /* ---------- ⑩ BeeChat 설정 글꼴 · 글씨 크기 바로 가기 ---------- */
    out.push('#v408FontShortcut{display:flex;align-items:center;gap:8px;width:100%;padding:12px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFFFFF;font-family:inherit;font-size:13px;font-weight:900;color:#2B2110;text-align:left;cursor:pointer;margin-bottom:4px;box-sizing:border-box}');
    out.push('#v408FontShortcut small{display:block;font-size:10.5px;color:#8A7B58;font-weight:700;margin-top:2px}');
    out.push('#v408FontShortcut b{font-size:16px;line-height:1;margin-right:2px}');

    /* ---------- ⑪ 하단 작업 표시줄 접기 · 펼치기 ---------- */
    out.push('#v408DockToggle{flex:none;align-self:stretch;min-width:24px;padding:0 5px;border-radius:10px;border:1.5px solid rgba(128,128,128,.34);background:rgba(128,128,128,.08);color:#1F2937;font-family:inherit;font-size:13px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}');
    out.push('html[data-theme="dark"] #v408DockToggle{color:#FDE68A;border-color:rgba(253,224,71,.4)}');
    out.push('html.v408DockMin #v402Dock{min-height:0 !important;height:24px !important;padding:0 !important;overflow:hidden !important;justify-content:center !important}');
    out.push('html.v408DockMin #v402Dock > *:not(#v408DockToggle){display:none !important}');
    out.push('html.v408DockMin #v408DockToggle{width:100% !important;min-height:0 !important;height:24px !important;border:0 !important;border-radius:0 !important;background:transparent !important;padding:0 !important}');
    return out.join('\n');
  }
  function injectCss() {
    try {
      if (el('v408Css')) return;
      var st = document.createElement('style'); st.id = 'v408Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function greenToast(msg) {
    try {
      var t = el('v408GreenToast');
      if (!t) { t = document.createElement('div'); t.id = 'v408GreenToast'; t.setAttribute('role', 'status'); (document.body || document.documentElement).appendChild(t); }
      t.textContent = String(msg || '저장되었습니다.');
      addCls(t, 'on');
      if (S.greenTimer) { try { clearTimeout(S.greenTimer); } catch (e0) { } }
      S.greenTimer = setTimeout(function () { rmCls(t, 'on'); }, 1800);
    } catch (e) { }
  }

  /* =====================================================================
     ⑥ [문의하기] 첫 인사 문구 — 유저 언어별
     ===================================================================== */
  function uiLang408() {
    try { var l = localStorage.getItem('ui_lang_v1'); if (l) return String(l).slice(0, 2).toLowerCase(); } catch (e0) { }
    try { var h = document.documentElement.getAttribute('lang'); if (h) return String(h).slice(0, 2).toLowerCase(); } catch (e1) { }
    return 'ko';
  }
  function inquiryGreeting(shop) {
    var name = String((shop && shop.name) || '').replace(/^\s+|\s+$/g, '') || '가게';
    var l = uiLang408();
    var map = {
      ko: '안녕하세요! ' + name + ' 문의드려요.',
      en: 'Hello! I have a question about ' + name + '.',
      ja: 'こんにちは！' + name + 'についてお問い合わせしたいです。',
      zh: '你好！我想咨询一下' + name + '。',
      th: 'สวัสดี! อยากสอบถามเกี่ยวกับ ' + name + ' ค่ะ',
      vi: 'Xin chào! Tôi muốn hỏi về ' + name + '.',
      es: '¡Hola! Quisiera preguntar sobre ', ru:'Привет! У меня есть вопрос о' + name + '.'
    };
    return map[l] || map.ko;
  }

  /* =====================================================================
     ⑦ 알림 문구 (v389 와 같은 규칙 · QA/외부 확인용)
     ===================================================================== */
  function alertText(kind, shopName) {
    var shop = String(shopName || '').replace(/^\s+|\s+$/g, '') || '가게';
    if (kind === 'booking') return shop + '에 새로운 예약 요청이 도착했습니다.';
    if (kind === 'cancel_request') return shop + '에 예약 취소 요청이 도착했습니다.';
    if (kind === 'cancel_blocked') return shop + ' 손님께 취소 불가 안내 메시지가 발송되었습니다.';
    if (kind === 'inquiry') return '사장님, ' + shop + '에 손님 문의가 왔습니다.';
    return '';
  }

  /* =====================================================================
     ③ 지점별 전체 창 테마 — 현재 가게 번호(1~4) 를 html[data-v408-shop] 으로
     ===================================================================== */
  function decorateTheme() {
    var u = U406(); if (!u) return;
    var shop = null; try { shop = u.currentShop ? u.currentShop() : null; } catch (e0) { }
    var key = shop ? String(shop.shopId || shop._draftId || '') : '';
    var idx = 0; try { idx = key ? Number(u.shopIndex(key)) || 0 : 0; } catch (e1) { }
    var n = idx >= 1 ? (((idx - 1) % 4) + 1) : 0;
    var root = document.documentElement;
    if (n) { if (root.getAttribute('data-v408-shop') !== String(n)) root.setAttribute('data-v408-shop', String(n)); }
    else if (root.getAttribute('data-v408-shop')) root.removeAttribute('data-v408-shop');
    S.shopNow = n;
    /* BeeChat 대화방이 이 가게 예약 대화방이면 메시지 배경 톤도 같은 색 */
    try {
      var app = el('ch3App'); if (!app) return;
      var st = ch3State(); var inRoom = !!(st && st.open && st.view === 'room' && st.roomId);
      var roomShopIdx = 0;
      if (inRoom) {
        var rid = String(st.roomId || '');
        var w = window.jb389OwnerWin; var items = [];
        try { if (w && w.chatRooms && w.chatRooms.items) items = w.chatRooms.items() || []; } catch (eI) { }
        for (var i = 0; i < items.length; i++) {
          if (items[i] && String(items[i].roomId) === rid) { roomShopIdx = Number(u.shopIndex(String(items[i].shopId || ''))) || 0; break; }
        }
        if (!roomShopIdx) {
          var W = W389State(); var bks = (W && W.bookings) || [];
          for (var j = 0; j < bks.length; j++) {
            if (bks[j] && String(bks[j].roomId) === rid) { roomShopIdx = Number(u.shopIndex(String(bks[j].shopId || ''))) || 0; break; }
          }
        }
      }
      var rn = roomShopIdx >= 1 ? (((roomShopIdx - 1) % 4) + 1) : 0;
      S.roomNow = rn;
      if (rn && n && rn === n) addCls(app, 'v408RoomShopNow'); else rmCls(app, 'v408RoomShopNow');
    } catch (e2) { }
  }

  /* =====================================================================
     ② 오너 등록 1직선 마법사 — 저장 성공 후 다음 단계 자동 전환
     ===================================================================== */
  function scrollOwnerTop() {
    try { var sh = qs('#v381OwnerModal .v381Sheet'); if (sh) sh.scrollTop = 0; } catch (e0) { }
    try { var om = el('v381OwnerModal'); if (om) om.scrollTop = 0; } catch (e1) { }
    try { window.scrollTo(0, 0); } catch (e3) { }
  }
  /* 탭 전환 렌더(overlay 가 이전 스크롤을 복원) 뒤에도 상단으로 — 0/80/240ms 재적용 */
  function scrollOwnerTopSoon() {
    scrollOwnerTop();
    try { setTimeout(scrollOwnerTop, 80); } catch (e0) { }
    try { setTimeout(scrollOwnerTop, 240); } catch (e1) { }
  }
  function clickOwnerTab(tab) {
    var btn = qs('#v393OwnerTabs [data-v381-act="ownerTab"][data-tab="' + tab + '"]');
    if (btn) { try { btn.click(); return true; } catch (e) { } }
    return false;
  }
  /* 다음 단계 탭으로 넘어가되, 직원 권한이 꺼져 잠금 패널만 뜨는 탭이면 넘어가지 않고 원래 탭에 머문다 */
  function advanceWizTab(fromTab, toTab) {
    clickOwnerTab(toTab);
    try {
      setTimeout(function () {
        try {
          var locked = !!qs('#v381OwnerBody #v401LockPanel');
          /* v438: 섹션이 0개인 새 가게의 2. 섹션·품목에는 [섹션·품목 저장] 대신 [추천 섹션 1탭 채우기]만 있어 — 빈 화면도 정상 단계로 본다 */
          var okBtn = toTab === 'sections' ? (el('v381OSecSave') || el('v381RecFillBtn')) : (toTab === 'schedule' ? el('v381OwnerSave') : el('v381OwnerPreviewBtn'));
          if (locked || !okBtn) { clickOwnerTab(fromTab); return; }
          scrollOwnerTopSoon();
        } catch (e1) { }
      }, 160);
    } catch (e2) { }
  }
  function wizStop() {
    if (S.wiz.timer) { try { clearInterval(S.wiz.timer); } catch (e) { } S.wiz.timer = 0; }
    S.wiz.pending = '';
  }
  function wizStart(kind) {
    var O = OState(); if (!O) return;
    wizStop();
    S.wiz.pending = kind;
    S.wiz.lastNote = String(O.note || '');
    S.wiz.lastKind = String(O.noteKind || '');
    S.wiz.sawBusy = !!O.busy;
    S.wiz.lastAt = Date.now();
    var iv = setInterval(function () {
      try {
        var O2 = OState(); if (!O2) { wizStop(); return; }
        if (O2.busy) { S.wiz.sawBusy = true; return; }
        var noteNow = String(O2.note || '');
        var kindNow = String(O2.noteKind || '');
        var changed = (noteNow !== S.wiz.lastNote) || (kindNow !== S.wiz.lastKind);
        if (!S.wiz.sawBusy && !changed) { if (Date.now() - S.wiz.lastAt > 15000) wizStop(); return; }
        if (kindNow === 'err') { wizStop(); return; }
        if (!noteNow || noteNow.indexOf('중') === noteNow.length - 1) return;   /* "저장 중…" 같은 진행 문구는 계속 대기 */
        if (noteNow.indexOf('저장') < 0 && noteNow.indexOf('저장되었습니다') < 0) { if (Date.now() - S.wiz.lastAt > 15000) wizStop(); return; }
        var k = S.wiz.pending; wizStop();
        if (!k) return;
        greenToast('저장되었습니다.');
        if (k === 'basic') { advanceWizTab('basic', 'sections'); }
        else if (k === 'sections') { advanceWizTab('sections', 'schedule'); }
        else if (k === 'schedule') {
          var pv = el('v381OwnerPreviewBtn') || qs('#v381OwnerModal [data-v381-act="ownerPreview"]');
          if (pv) { try { pv.click(); } catch (eP) { } }
          try { scrollOwnerTopSoon(); } catch (eS) { }
        }
      } catch (e) { wizStop(); }
    }, 90);
    S.wiz.timer = iv;
  }

  /* =====================================================================
     ① 오너 달력 드래그 범위 선택 & 월 자동 넘김
     ===================================================================== */
  function calEl() { try { return el('v381OwnerCal'); } catch (e) { return null; } }
  function ownerTabNow() { var O = OState(); return O ? String(O.tab || '') : ''; }
  function curCalMonth() {
    var O = OState(); var cm = O && O.calMonth ? String(O.calMonth) : '';
    if (!/^\d{4}-\d{2}/.test(cm)) cm = todayStr().slice(0, 7) + '-01';
    return cm.slice(0, 7);
  }
  function monthLastDay(ym) { var y = Number(ym.slice(0, 4)), m = Number(ym.slice(5, 7)); return y + '-' + pad2(m) + '-' + pad2(new Date(y, m, 0).getDate()); }
  function monthFirstDay(ym) { return ym + '-01'; }
  function shiftYm(ym, delta) { var y = Number(ym.slice(0, 4)), m = Number(ym.slice(5, 7)) - 1 + delta; var d = new Date(y, m, 1); return d.getFullYear() + '-' + pad2(d.getMonth() + 1); }
  function rangeDates(a, b) {
    if (!validDate(a) || !validDate(b)) return {};
    if (a > b) { var t = a; a = b; b = t; }
    var out = {}; var d = parseYmd(a); var end = parseYmd(b); var guard = 0;
    while (d <= end && guard < 400) { out[ymd(d)] = 1; d.setDate(d.getDate() + 1); guard++; }
    return out;
  }
  function selCount() { var n = 0; for (var k in D.dates) if (Object.prototype.hasOwnProperty.call(D.dates, k) && D.dates[k]) n++; return n; }
  function selSorted() { var a = []; for (var k in D.dates) if (Object.prototype.hasOwnProperty.call(D.dates, k) && D.dates[k]) a.push(k); a.sort(); return a; }
  function secName408() {
    var O = OState(); if (!O || !O.form) return '';
    var secs = O.form.sections || []; for (var i = 0; i < secs.length; i++) if (secs[i] && secs[i].id === O.schedSectionId) return String(secs[i].name || '');
    return '';
  }
  function syncTo406() {
    var u = U406(); if (!u) return;
    try {
      var st = u.state ? u.state() : null; if (!st || !st.multi) return;
      st.multi.mode = 'open';
      st.multi.dates = {};
      for (var k in D.dates) if (Object.prototype.hasOwnProperty.call(D.dates, k) && D.dates[k]) st.multi.dates[k] = 1;
    } catch (e) { }
  }
  function paintSelectionNow(force) {
    var now = Date.now();
    if (!force && now - S.lastPaintAt < 55) return;
    S.lastPaintAt = now;
    syncTo406();
    try { var u = U406(); if (u && u.tick) u.tick(); } catch (e0) { }
    decorateCalUI();
  }
  function clearSel408() {
    D.down = false; D.active = false; D.anchor = ''; D.last = ''; D.dates = {}; D.moved = false; D.pivot = null;
    try { var u = U406(); var st = u && u.state ? u.state() : null; if (st && st.multi) { st.multi.mode = ''; st.multi.dates = {}; } } catch (e0) { }
    try { var u2 = U406(); if (u2 && u2.tick) u2.tick(); } catch (e1) { }
    decorateCalUI();
  }
  function buildAdjacent(cal) {
    var ym = curCalMonth();
    var grid = qs('.v381CalGrid', cal); if (!grid) return;
    var sig = ym + '|' + qsa('.v381CalDay', grid).length + '|' + (OState() && OState().date || '');
    if (cal.getAttribute('data-v408-adj') === sig) return;
    var blanks = qsa('.v381CalBlank', grid);
    var y = Number(ym.slice(0, 4)), m = Number(ym.slice(5, 7)) - 1;
    var firstWd = new Date(y, m, 1).getDay();
    var dim = new Date(y, m + 1, 0).getDate();
    var prevDim = new Date(y, m, 0).getDate();
    function mkAdj(ds) {
      var btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'v381CalDay v408AdjDay';
      btn.setAttribute('data-v381-act', 'ownerCalDay');
      btn.setAttribute('data-day', ds);
      btn.setAttribute('data-v408-adj', '1');
      btn.innerHTML = '<span class="v393CalNum">' + Number(ds.slice(8, 10)) + '</span>';
      return btn;
    }
    /* 1일 앞 빈칸 → 이전 달 날짜 (연한 회색 · 드래그 가능) */
    for (var b = 0; b < blanks.length && b < firstWd; b++) {
      var pd = prevDim - firstWd + 1 + b;
      var pm = new Date(y, m, 0);
      var dsP = pm.getFullYear() + '-' + pad2(pm.getMonth() + 1) + '-' + pad2(pd);
      var bl = blanks[b];
      if (bl.parentNode === grid) grid.replaceChild(mkAdj(dsP), bl);
    }
    /* 말일 뒤 빈칸(마지막 줄 남는 칸) → 다음 달 날짜 — v381 은 뒤 빈칸을 만들지 않으므로 여기서 채운다 */
    var cells = firstWd + dim;
    var rem = (7 - (cells % 7)) % 7;
    var haveTrail = qsa('.v408AdjDay', grid).length - Math.min(blanks.length, firstWd);
    if (rem > 0 && haveTrail < rem) {
      for (var t = 0; t < rem; t++) {
        var nm = new Date(y, m + 1, 1 + t);
        var dsN = nm.getFullYear() + '-' + pad2(nm.getMonth() + 1) + '-' + pad2(nm.getDate());
        grid.appendChild(mkAdj(dsN));
      }
    }
    cal.setAttribute('data-v408-adj', sig);
  }
  function decorateCalUI() {
    var cal = calEl(); if (!cal) return;
    buildAdjacent(cal);
    var days = qsa('.v381CalDay[data-day]', cal);
    var offMode = D.offMode === true;
    var n = selCount();
    for (var i = 0; i < days.length; i++) {
      var d = days[i]; var ds = String(d.getAttribute('data-day') || '');
      var sel = !!(D.active && D.dates[ds]);
      if (sel) { addCls(d, 'v408DragSel'); if (ds === D.anchor) addCls(d, 'v408DragAnchor'); else rmCls(d, 'v408DragAnchor'); } else { rmCls(d, 'v408DragSel'); rmCls(d, 'v408DragAnchor'); }
    }
    /* 상단 라벨 — 1일이면 기존 날짜, 2일 이상이면 "1월 2일 ~ 1월 6일 (5일 선택)" */
    var head = qs('#v381OwnerBody .v393DateHead b');
    if (head) {
      var sn = secName408();
      var lbl = '';
      if (D.active && n >= 2) {
        var arr = selSorted();
        lbl = fmtDate(arr[0]) + ' ~ ' + fmtDate(arr[arr.length - 1]) + ' (' + n + '일 선택)';
      } else if (D.active && n === 1) {
        var arr1 = selSorted();
        lbl = fmtDate(arr1[0]);
      } else {
        var O = OState();
        if (O && validDate(O.date)) lbl = fmtDate(O.date); else lbl = String(head.getAttribute('data-v408-orig') || head.textContent || '');
      }
      var full = lbl + (sn ? ' · ' + sn : '');
      if (head.getAttribute('data-v408-lbl') !== full) {
        if (!head.getAttribute('data-v408-orig')) head.setAttribute('data-v408-orig', head.textContent || '');
        head.textContent = full; head.setAttribute('data-v408-lbl', full);
      }
    }
    /* 선택 바 — [영업일로 적용] [휴무 지정] [휴무 해제] [취소] */
    var bar = el('v408MultiBar');
    if (D.active && n > 0) {
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v408MultiBar'; bar.className = 'v408MultiBar';
        if (cal.parentNode) cal.parentNode.insertBefore(bar, cal.nextSibling);
      } else if (cal.nextSibling !== bar && cal.parentNode) { try { cal.parentNode.insertBefore(bar, cal.nextSibling); } catch (eB) { } }
      var arr2 = selSorted();
      var txt = n === 1 ? (fmtDate(arr2[0]) + ' 선택됨') : (fmtDate(arr2[0]) + ' ~ ' + fmtDate(arr2[arr2.length - 1]) + ' · ' + n + '일 선택됨');
      var sig = n + '|' + arr2[0] + '|' + arr2[arr2.length - 1] + '|' + (D.down ? '1' : '0');
      if (bar.getAttribute('data-v408-sig') !== sig) {
        bar.innerHTML = '<b>' + esc(txt) + '</b><span class="v408MHint">아래 시간표(시간대 · 정원 · 브레이크 타임)를 선택한 날짜에 그대로 적용하거나, 휴무로 정해요</span>' +
          '<button type="button" class="v408MBtn pri" id="v408ApplyOpen">' + (n === 1 ? '이 날 영업일로 적용' : '영업일로 적용') + '</button>' +
          '<button type="button" class="v408MBtn priOff" id="v408ApplyOff">휴무 지정</button>' +
          '<button type="button" class="v408MBtn" id="v408UnapplyOff">휴무 해제</button>' +
          '<button type="button" class="v408MBtn" id="v408CancelSel">취소</button>';
        bar.setAttribute('data-v408-sig', sig);
      }
    } else if (bar && bar.parentNode) { bar.parentNode.removeChild(bar); }
  }
  function turnMonth(delta) {
    var sel = delta > 0 ? '[data-v381-act="ownerCalNext"]' : '[data-v381-act="ownerCalPrev"]';
    var btn = qs('#v381OwnerCal ' + sel);
    if (btn) { try { btn.click(); return true; } catch (e) { } }
    return false;
  }
  function dayFromPoint(x, y) {
    try {
      var e = document.elementFromPoint(x, y); if (!e || !e.closest) return null;
      var d = e.closest('#v381OwnerCal .v381CalDay[data-day]');
      if (d) return d;
      return null;
    } catch (e0) { return null; }
  }
  function gridCellSize(cal) {
    var grid = qs('#v381OwnerCal .v381CalGrid', cal);
    var cell = qs('#v381OwnerCal .v381CalDay', cal);
    var cw = 50, ch = 50;
    try { if (grid) cw = grid.getBoundingClientRect().width / 7; } catch (e0) { }
    try { if (cell) ch = cell.getBoundingClientRect().height; } catch (e1) { }
    if (!(cw > 8)) cw = 50; if (!(ch > 8)) ch = 50;
    return { cw: cw, ch: ch };
  }
  function addDaysStr(ds, n) { var d = parseYmd(ds); d.setDate(d.getDate() + n); return ymd(d); }
  function startPivot(cal, px, py, ds) {
    var sz = gridCellSize(cal);
    D.pivot = { on: true, x: px, y: py, date: ds, cw: sz.cw, ch: sz.ch };
  }
  function applyPointerRange(x, y) {
    var cal = calEl(); if (!cal) return;
    var ym = curCalMonth();
    /* 달이 넘어간 직후 — 손가락이 격자에서 움직인 칸 수만큼 날짜를 이어서 늘린다(새 배치로 튀지 않게) */
    if (D.pivot && D.pivot.on) {
      var pv = D.pivot;
      var dxC = Math.round((x - pv.x) / pv.cw);
      var dyC = Math.round((y - pv.y) / pv.ch);
      var tds = addDaysStr(pv.date, dyC * 7 + dxC);
      D.last = tds; D.dates = rangeDates(D.anchor, tds); D.moved = true;
      paintSelectionNow(false);
      return;
    }
    var dEl = dayFromPoint(x, y);
    var rect = cal.getBoundingClientRect();
    var ds = '';
    if (dEl) {
      ds = String(dEl.getAttribute('data-day') || '');
      if (!validDate(ds)) return;
      var isAdj = hasCls(dEl, 'v408AdjDay');
      if (isAdj && ds.slice(0, 7) !== ym) {
        /* 이전/다음 달 칸 — 이 달 날짜에서 이어서 넘어간 경우에만 그 달로 자동 넘김.
           연한 회색 칸에서 시작해 회색 칸끼리 고르는 경우에는 달을 넘기지 않고 그대로 선택한다. */
        var anchorMonth = String(D.anchor || '').slice(0, 7);
        /* 다음 달 회색 칸으로 나갈 때만 자동 넘김(앞으로). 이전 달 회색 칸은 지나가는 길에 스쳐도 달을 되돌리지 않는다. */
        if (anchorMonth === ym && ds.slice(0, 7) > ym) {
          var dr = dEl.getBoundingClientRect();
          D.last = ds; D.dates = rangeDates(D.anchor, ds); D.moved = true;
          if (Date.now() - D.lastTurnAt > 280) {
            D.lastTurnAt = Date.now(); D.lastTurnMonth = ds.slice(0, 7);
            startPivot(cal, dr.left + dr.width / 2, dr.top + dr.height / 2, ds);
            turnMonth(1);
          }
          paintSelectionNow(true);
          return;
        }
      }
    } else {
      /* 달력 오른쪽/왼쪽 가장자리 드래그 → 다음/이전 달 자동 넘김 + 이어서 선택 */
      if (y >= rect.top && y <= rect.bottom && String(D.anchor || '').slice(0, 7) === ym) {
        if (x >= rect.right - 10) {
          var lastCur = monthLastDay(ym);
          var nextFirst = shiftYm(ym, 1) + '-01';
          if (D.last >= lastCur || D.last === '') {
            D.last = nextFirst; D.dates = rangeDates(D.anchor, nextFirst); D.moved = true;
            if (Date.now() - D.lastTurnAt > 280) {
              D.lastTurnAt = Date.now(); D.lastTurnMonth = nextFirst.slice(0, 7);
              startPivot(cal, x, y, nextFirst);
              turnMonth(1);
            }
            paintSelectionNow(true);
            return;
          }
        } else if (x <= rect.left + 10) {
          var firstCur = ym + '-01';
          var prevLast = monthLastDay(shiftYm(ym, -1));
          if (D.last <= firstCur) {
            D.last = prevLast; D.dates = rangeDates(D.anchor, prevLast); D.moved = true;
            if (Date.now() - D.lastTurnAt > 280) {
              D.lastTurnAt = Date.now(); D.lastTurnMonth = prevLast.slice(0, 7);
              startPivot(cal, x, y, prevLast);
              turnMonth(-1);
            }
            paintSelectionNow(true);
            return;
          }
        }
      }
      return;
    }
    D.last = ds; D.dates = rangeDates(D.anchor, ds); D.moved = true;
    paintSelectionNow(false);
  }
  function onPointerDown408(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* ④ BeeChat 플로팅 창 이동/크기 조절 시작 */
      var rz = tg.closest ? tg.closest('#ch3App.v408Ch3Float .v408Ch3Rz') : null;
      if (rz) {
        var app = el('ch3App');
        if (app) {
          var r0 = app.getBoundingClientRect();
          DM = { kind: 'resize', id: ev.pointerId, x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, left: r0.left, top: r0.top, w: r0.width, h: r0.height };
          try { ev.preventDefault(); } catch (e0) { }
          try { rz.setPointerCapture(ev.pointerId); } catch (e1) { }
        }
        return;
      }
      var hdr = tg.closest ? tg.closest('#ch3App.v408Ch3Float .ch3-header') : null;
      if (hdr) {
        /* 머리글 어디든 잡으면 이동 후보 — 6px 넘게 끌면 이동, 안 끌면 원래 버튼 클릭 그대로 */
        var app2 = el('ch3App');
        if (app2) {
          var r1 = app2.getBoundingClientRect();
          DM = { kind: 'moveMaybe', id: ev.pointerId, x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, left: r1.left, top: r1.top, w: r1.width, h: r1.height };
        }
        return;
      }
      /* ① 달력 날짜 드래그 시작 */
      if (ownerTabNow() !== 'schedule') return;
      var day = tg.closest('#v381OwnerCal .v381CalDay[data-day]');
      if (!day) return;
      if (day.disabled) return;
      if (ev.pointerType === 'mouse' && ev.button != null && ev.button !== 0) return;
      var ds = String(day.getAttribute('data-day') || ''); if (!validDate(ds)) return;
      try { ev.preventDefault(); } catch (e3) { }
      try { if (ev.stopPropagation) ev.stopPropagation(); } catch (e4) { }
      D.down = true; D.active = true; D.anchor = ds; D.last = ds; D.moved = false; D.pointerId = ev.pointerId;
      D.dates = {}; D.dates[ds] = 1; D.lastTurnAt = 0; D.lastTurnMonth = ''; D.pivot = null;
      paintSelectionNow(true);
    } catch (e) { }
  }
  function onPointerMove408(ev) {
    try {
      if (DM.kind === 'moveMaybe') {
        var dx0 = (Number(ev.clientX) || 0) - DM.x, dy0 = (Number(ev.clientY) || 0) - DM.y;
        if (Math.abs(dx0) < 6 && Math.abs(dy0) < 6) return;
        DM.kind = 'move'; S.suppressClickUntil = Date.now() + 500;
      }
      if (DM.kind) {
        var dx = (Number(ev.clientX) || 0) - DM.x, dy = (Number(ev.clientY) || 0) - DM.y;
        var app = el('ch3App'); if (!app) { DM.kind = ''; return; }
        var vw = window.innerWidth || 390, vh = window.innerHeight || 800;
        var dh = 0; try { var t = T402(); dh = (t && t.dockHeight) ? Number(t.dockHeight()) || 0 : 0; } catch (eD) { }
        if (DM.kind === 'move') {
          var nl = DM.left + dx, nt = DM.top + dy;
          var maxL = Math.max(0, vw - DM.w), maxT = Math.max(0, vh - dh - 60);
          nl = Math.max(0, Math.min(maxL, nl)); nt = Math.max(0, Math.min(maxT, nt));
          setImp(app, 'left', Math.round(nl) + 'px'); setImp(app, 'top', Math.round(nt) + 'px');
          setImp(app, 'right', 'auto'); setImp(app, 'bottom', 'auto');
          setImp(app, 'width', Math.round(DM.w) + 'px'); setImp(app, 'height', Math.round(DM.h) + 'px');
          S.ch3Float.left = Math.round(nl); S.ch3Float.top = Math.round(nt);
        } else {
          var maxW = Math.max(240, vw - DM.left); var maxH = Math.max(220, vh - dh - DM.top);
          var nw = Math.max(260, Math.min(maxW, DM.w + dx)); var nh = Math.max(240, Math.min(maxH, DM.h + dy));
          setImp(app, 'width', Math.round(nw) + 'px'); setImp(app, 'height', Math.round(nh) + 'px');
          S.ch3Float.w = Math.round(nw); S.ch3Float.h = Math.round(nh);
        }
        try { if (ev.preventDefault) ev.preventDefault(); } catch (eP) { }
        return;
      }
      if (!D.down) return;
      try { if (ev.cancelable) ev.preventDefault(); } catch (eC) { }
      applyPointerRange(Number(ev.clientX) || 0, Number(ev.clientY) || 0);
    } catch (e) { }
  }
  function onPointerUp408(ev) {
    try {
      if (DM.kind) {
        if (DM.kind === 'move') S.suppressClickUntil = Date.now() + 400;
        DM.kind = '';
        return;
      }
      if (!D.down) return;
      D.down = false; D.pivot = null;
      decorateCalUI();
    } catch (e) { }
  }
  function ensureCh3Rz(app) {
    if (!app) return;
    if (el('v408Ch3Rz')) return;
    var h = document.createElement('div');
    h.id = 'v408Ch3Rz'; h.className = 'v408Ch3Rz'; h.setAttribute('data-v408-ch3rz', '1'); h.setAttribute('aria-hidden', 'true');
    app.appendChild(h);
  }
  function floatifyCh3(app) {
    if (!app || hasCls(app, 'v408Ch3Float')) return;
    var r = app.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0)) return;
    var vw = window.innerWidth || 390, vh = window.innerHeight || 800;
    var w = Math.min(r.width, vw - 8), h = Math.min(r.height, vh - 8);
    var l = Math.max(0, Math.min(vw - w, r.left)), t = Math.max(0, Math.min(vh - h, r.top));
    setImp(app, 'left', Math.round(l) + 'px'); setImp(app, 'top', Math.round(t) + 'px');
    setImp(app, 'width', Math.round(w) + 'px'); setImp(app, 'height', Math.round(h) + 'px');
    setImp(app, 'right', 'auto'); setImp(app, 'bottom', 'auto');
    addCls(app, 'v408Ch3Float');
    ensureCh3Rz(app);
    S.ch3Float = { on: true, left: Math.round(l), top: Math.round(t), w: Math.round(w), h: Math.round(h) };
  }
  function clearCh3Float() {
    try {
      var app = el('ch3App');
      if (app) {
        rmCls(app, 'v408Ch3Float'); rmCls(app, 'v406Ch3Small');
        var ps = ['left', 'top', 'width', 'height', 'right', 'bottom'];
        for (var i = 0; i < ps.length; i++) { clrImp(app, ps[i]); try { app.style[ps[i]] = ''; } catch (e0) { } }
      }
    } catch (e1) { }
    S.ch3Float = { on: false, left: 0, top: 0, w: 0, h: 0 };
  }
  function decorateCh3Float() {
    var app = el('ch3App'); if (!app) return;
    var small = hasCls(app, 'v406Ch3Small');
    if (small && !hasCls(app, 'v408Ch3Float') && !isSplitNow()) floatifyCh3(app);
    else if (!small && hasCls(app, 'v408Ch3Float')) clearCh3Float();
    else if (small && hasCls(app, 'v408Ch3Float') && !el('v408Ch3Rz')) ensureCh3Rz(app);
  }

  /* =====================================================================
     ⑧ 대표 사진 전환 효과 · 밝기 — 로컬 저장 + 상세 슬라이드쇼 반영
     ===================================================================== */
  function heroMapLoad() { try { var s = localStorage.getItem(LS_HERO); var o = s ? JSON.parse(s) : {}; return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; } }
  function heroMapSave(m) { try { localStorage.setItem(LS_HERO, JSON.stringify(m || {})); } catch (e) { } }
  function heroMapSet(shopId, fx, mood, spd) {
    shopId = String(shopId || ''); if (!shopId) return false;
    var m = heroMapLoad(); m[shopId] = { fx: String(fx || 'fade_zoom'), mood: String(mood || 'default'), spd: String(spd || 'normal') };
    heroMapSave(m); return true;
  }
  function persistHeroFromForm() {
    var O = OState(); var f = O && O.form; if (!f) return;
    var id = String(f.shopId || ''); if (!id) return;
    var fx = String(f.heroEffectV2 || f.heroEffect || 'fade_zoom');
    var mood = String(f.heroMood || 'default');
    var spd = String(f.heroSpeed || 'normal');
    heroMapSet(id, fx, mood, spd);
  }
  function applyMapToOwnerForm() {
    var O = OState(); var f = O && O.form; if (!f) return;
    if (S.heroRef === f) return;
    S.heroRef = f;
    var id = String(f.shopId || ''); if (!id) return;
    var m = heroMapLoad(); var e = m[id];
    if (e) {
      var cur = String(f.heroEffectV2 || f.heroEffect || '');
      /* 서버에서 막 불러온 폼(확장값 없음)에만 로컬 저장값을 입힌다 — 편집 중인 값 덮어쓰기 방지 */
      if (HERO_FX_EXT.indexOf(cur) < 0 && HERO_FX_EXT.indexOf(String(e.fx || '')) >= 0) {
        f.heroEffectV2 = e.fx; f.heroEffect = 'fade_zoom';
        try {
          var sel = el('v397HeroEffect'); if (sel) sel.value = e.fx;
          var md = el('v397HeroMood'); if (md && e.mood) { f.heroMood = e.mood; md.value = e.mood; }
        } catch (eA) { }
      } else if (e.mood && String(f.heroMood || 'default') === 'default' && e.mood !== 'default') {
        f.heroMood = e.mood;
        try { var md2 = el('v397HeroMood'); if (md2) md2.value = e.mood; } catch (eB) { }
      }
    }
  }
  function decorateHeroDetail() {
    var hero = el('v381BkPhotos'); if (!hero) return;
    var s = null;
    try { var b = window.jb381 && jb381.book; var P = b && b.previewState ? b.previewState() : null; var R = b && b.state ? b.state() : null;
      if (P && P.preview && P.shop) s = P.shop; else if (R && R.shop) s = R.shop;
    } catch (e0) { }
    if (!s) return;
    var id = String(s.shopId || '');
    var m = heroMapLoad(); var e = (id && m[id]) ? m[id] : null;
    var fx = e && e.fx ? String(e.fx) : String(s.heroEffectV2 || s.heroEffect || 'fade_zoom');
    var spd = e && e.spd ? String(e.spd) : String(s.heroSpeed || 'normal');
    var mood = e && e.mood ? String(e.mood) : String(s.heroMood || 'default');
    if (HERO_FX_BASE.indexOf(fx) < 0 && HERO_FX_EXT.indexOf(fx) < 0) fx = 'fade_zoom';
    if (HERO_MOOD.indexOf(mood) < 0) mood = 'default';
    var sig = fx + '|' + spd + '|' + mood;
    if (hero.getAttribute('data-v408-sig') === sig) return;
    hero.setAttribute('data-v408-sig', sig);
    hero.setAttribute('data-fx-base', fx);
    if (hero.getAttribute('data-fx') !== fx || HERO_FX_EXT.indexOf(fx) >= 0) hero.setAttribute('data-fx', fx);
    hero.setAttribute('data-spd', spd);
    hero.setAttribute('data-mood', mood);
  }

  /* =====================================================================
     ⑨ HoneyWay [가] 빠른 시트 — 글씨체 34종 드롭다운 즉시 표시 보장
     ===================================================================== */
  function ensureSheetFontNow() {
    try {
      var sh = el('v396FontSheet'); if (!sh || sh.hidden) return;
      if (window.jb398Ux && typeof window.jb398Ux.ensureSheetFontBox === 'function') window.jb398Ux.ensureSheetFontBox();
    } catch (e) { }
  }
  function watchFontSheet() {
    try {
      var sh = el('v396FontSheet'); if (!sh || sh.__v408o) return; sh.__v408o = true;
      var mo = new MutationObserver(function () { try { if (!sh.hidden) ensureSheetFontNow(); } catch (e) { } });
      mo.observe(sh, { attributes: true, attributeFilter: ['hidden', 'class'], childList: true, subtree: true });
    } catch (e) { }
  }

  /* =====================================================================
     ⑩ BeeChat 설정 안 [글꼴 · 글씨 크기] 바로 가기
     ===================================================================== */
  function decorateCh3Settings() {
    try {
      var app = el('ch3App'); if (!app || app.hidden) return;
      var st = ch3State(); if (!st || !st.sheet || st.sheet.type !== 'settings') return;
      var sheet = qs('#ch3App .ch3-sheet'); if (!sheet) return;
      var btn = el('v408FontShortcut');
      if (btn && btn.parentNode !== sheet) { try { btn.parentNode.removeChild(btn); } catch (e0) { btn = null; } }
      if (btn) return;
      btn = document.createElement('button');
      btn.type = 'button'; btn.id = 'v408FontShortcut'; btn.className = 'v408FontShortcut';
      btn.setAttribute('aria-label', '글꼴 · 글씨 크기 설정 열기');
      btn.innerHTML = '<b>가</b><span>글꼴 · 글씨 크기<small>글씨체 34종 · 보통 / 크게 / 아주 크게</small></span>';
      var ghost = qs('.ch3-sheetbtn.ghost', sheet) || qs('.ch3-sheetbtn[data-act="sheetClose"]', sheet);
      if (ghost && ghost.parentNode === sheet) sheet.insertBefore(btn, ghost);
      else sheet.appendChild(btn);
    } catch (e) { }
  }

  /* =====================================================================
     ⑪ 하단 작업 표시줄 접기 · 펼치기 손잡이
     ===================================================================== */
  function applyDockMin() {
    var root = document.documentElement;
    if (S.dockMin) addCls(root, 'v408DockMin'); else rmCls(root, 'v408DockMin');
    var b = el('v408DockToggle');
    if (b) {
      var t = S.dockMin ? '^' : 'v';
      if (b.textContent !== t) b.textContent = t;
      var lab = S.dockMin ? '작업 표시줄 펼치기' : '작업 표시줄 접기';
      if (b.getAttribute('aria-label') !== lab) { b.setAttribute('aria-label', lab); b.setAttribute('title', lab); b.setAttribute('aria-expanded', S.dockMin ? 'false' : 'true'); }
    }
  }
  function toggleDock() {
    S.dockMin = !S.dockMin;
    applyDockMin();
    try { var t = T402(); if (t && t.sync) t.sync(); } catch (e) { }
    return S.dockMin;
  }
  function ensureDockToggle() {
    var dock = el('v402Dock');
    if (!dock || dock.hidden) {
      if (S.dockMin) { S.dockMin = false; applyDockMin(); }
      return;
    }
    var b = el('v408DockToggle');
    if (!b) {
      b = document.createElement('button');
      b.type = 'button'; b.id = 'v408DockToggle'; b.className = 'v408DockToggle';
      b.setAttribute('aria-label', '작업 표시줄 접기'); b.setAttribute('title', '작업 표시줄 접기');
      b.textContent = 'v';
      dock.appendChild(b);
    }
    if (!S.dockReady) { S.dockReady = true; try { var sv = localStorage.getItem(LS_DOCK); if (sv === '1') S.dockMin = true; } catch (e0) { } }
    applyDockMin();
    /* 접힘 상태면 높이 24px 를 v402 에 즉시 반영 */
    if (S.dockMin) { try { var t = T402(); if (t && t.sync) t.sync(); } catch (e1) { } }
  }

  /* =====================================================================
     클릭 위임 (캡처) — 달력 날짜 클릭 차단 · 선택 바 버튼 · 설정 바로 가기 · 도크 손잡이
     ===================================================================== */
  function onDocClick408(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* BeeChat 플로팅 창을 끌어 옮긴 직후의 클릭은 버튼 클릭으로 새지 않게 막는다 */
      if (S.suppressClickUntil && Date.now() < S.suppressClickUntil) {
        S.suppressClickUntil = 0;
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eSC) { }
        return;
      }
      /* 달력 드래그 선택 중에는 날짜 클릭이 원래 날짜 선택(ownerCalDayPick)으로 새지 않게 막는다 */
      if (D.active && tg.closest('#v381OwnerCal .v381CalDay[data-day]')) {
        try { ev.preventDefault(); } catch (e0) { }
        try { ev.stopPropagation(); } catch (e1) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
        return;
      }
      if (tg.closest('#v408ApplyOpen')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e3) { }
        syncTo406();
        var u = U406();
        try { if (u && u.multi && u.multi.applyOpen) u.multi.applyOpen(); } catch (e4) { }
        try { setTimeout(function () { if (!U406() || !U406().state || !U406().state().multi || U406().state().multi.mode !== 'open') clearSel408(); }, 260); } catch (e5) { }
        return;
      }
      if (tg.closest('#v408ApplyOff')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e6) { }
        syncTo406();
        try { var u2 = U406(); if (u2 && u2.multi && u2.multi.applyOff) u2.multi.applyOff(true); } catch (e7) { }
        try { setTimeout(function () { if (!U406() || !U406().state || !U406().state().multi || U406().state().multi.mode !== 'open') clearSel408(); }, 260); } catch (e8) { }
        return;
      }
      if (tg.closest('#v408UnapplyOff')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e9) { }
        syncTo406();
        try { var u3 = U406(); if (u3 && u3.multi && u3.multi.applyOff) u3.multi.applyOff(false); } catch (e10) { }
        try { setTimeout(function () { if (!U406() || !U406().state || !U406().state().multi || U406().state().multi.mode !== 'open') clearSel408(); }, 260); } catch (e11) { }
        return;
      }
      if (tg.closest('#v408CancelSel')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e12) { }
        clearSel408();
        return;
      }
      if (tg.closest('#v408FontShortcut')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e13) { }
        try { if (window.jb396Ux && typeof window.jb396Ux.openFontSheet === 'function') window.jb396Ux.openFontSheet(); } catch (e14) { }
        try { ensureSheetFontNow(); } catch (e15) { }
        return;
      }
      if (tg.closest('#v408DockToggle')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e16) { }
        toggleDock();
        return;
      }
      /* ② 마법사 — 저장 버튼 클릭을 감지해 저장 성공 시 다음 단계로 */
      if (tg.closest('#v381OBBasicSave')) { wizStart('basic'); return; }
      if (tg.closest('#v381OSecSave')) { wizStart('sections'); return; }
      if (tg.closest('#v381OwnerSave')) { wizStart('schedule'); return; }
    } catch (e) { }
  }
  function onChange408(ev) {
    try {
      var tg = ev && ev.target; if (!tg) return;
      if (tg.id === 'v397HeroEffect' || tg.id === 'v397HeroMood' || tg.id === 'v397HeroSpeed') {
        try { setTimeout(function () { persistHeroFromForm(); }, 0); } catch (e0) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     관찰자 · tick · init
     ===================================================================== */
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { decorateTheme(); } catch (e0) { }
    try { decorateCh3Float(); } catch (e1) { }
    try { ensureDockToggle(); } catch (e2) { }
    if (ownerTabNow() === 'schedule') { try { decorateCalUI(); } catch (e3) { } }
    try { decorateCh3Settings(); } catch (e4) { }
    try { watchFontSheet(); } catch (e5) { }
    try { applyMapToOwnerForm(); } catch (e6) { }
    try { persistHeroFromForm(); } catch (e7) { }
    try { decorateHeroDetail(); } catch (e8) { }
  }

  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('pointerdown', onPointerDown408, true); } catch (e1) { }
    try { document.addEventListener('pointermove', onPointerMove408, true); } catch (e2) { }
    try { document.addEventListener('pointerup', onPointerUp408, true); } catch (e3) { }
    try { document.addEventListener('pointercancel', onPointerUp408, true); } catch (e4) { }
    try { document.addEventListener('click', onDocClick408, true); } catch (e5) { }
    try { document.addEventListener('change', onChange408, true); } catch (e6) { }
    try { window.addEventListener('resize', function () { try { tick(); } catch (eR) { } }, false); } catch (e7) { }
    try { setInterval(tick, 300); } catch (e8) { }
    try { setTimeout(tick, 400); } catch (e9) { }
    try { setTimeout(tick, 1200); } catch (e10) { }
  }

  window.jb408Ux = {
    version: VERSION,
    PALETTE: PALETTE, VOICE_B: VOICE_B, HERO_FX_EXT: HERO_FX_EXT, HERO_MOOD: HERO_MOOD,
    state: function () { return S; },
    drag: function () { return D; },
    inquiryGreeting: inquiryGreeting,
    alertText: alertText,
    clearCh3Float: clearCh3Float,
    resetFloatForSplit: clearCh3Float,
    toggleDock: toggleDock,
    dockCollapsed: function () { return !!S.dockMin; },
    ensureSheetFontNow: ensureSheetFontNow,
    heroMap: heroMapLoad,
    heroMapSet: heroMapSet,
    clearSel: clearSel408,
    selectRange: function (a, b) { if (!validDate(a) || !validDate(b)) return false; D.active = true; D.anchor = a; D.last = b; D.dates = rangeDates(a, b); paintSelectionNow(true); return true; },
    tick: tick, dm: function () { return DM; }
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
