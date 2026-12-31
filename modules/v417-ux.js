/* =====================================================================
   v417 June bee (1.0.217 / 417) — 구조 대통합 UX
   ---------------------------------------------------------------------
   · ① 예약 대화방 — 별도 플로팅 창(#v400ChatWin) 폐지 · BeeChat 통합
        · 오너: BeeChat [가게] 탭에서 방을 누르면 BeeChat 칸 안에서 바로 예약 대화방
          (#v381RoomModal) 을 호스팅하고 [←] 로 목록 복귀 (window.jb417OpenBookingRoom)
        · 유저: BeeChat [채팅] 탭 상단 2폴더 [일반 채팅] | [예약 채팅]
          (window.jb417ChatFolder · jb417ChatFolderBar 훅 — ch3-messenger chatsHtml 가 사용)
   · ③ 오른쪽 간편 POS (#v417Pos) — 카운터 현장용
        · ① 워크인 현장 손님 1탭 접수(빈 시간대 잔여 차감) ② 결제 완료 체크 · 영수증 보기
        · ③ 오늘 매출·건수 합계 (기기 저장 jb417_pos_v1 · API 0원)
        · 거래/영수증 데이터 필드: payMethod(cash|card|qr|onsite) · receiptNo · terminalRef · status
        · 확장 훅 window.jb417PosAdapter = { provider:'manual', connectTerminal, charge, printReceipt }
          — 지금은 수동(manual) stub. 추후 실제 카드 단말기·영수증 프린터 가맹 후 이 훅만 연결.
          ※ 실제 결제 API 키(가맹사 시크릿)는 절대 클라이언트(앱 JS·APK)에 넣지 않는다.
            추후 Cloudflare Worker 시크릿(env)에만 주입하고, 앱은 워커 결제 프록시만 호출하는 구조.
   · ⑥ 20분 마감 알림(#v389OwnerBanner.v417Hold) 위치·고정 보조 CSS (동작은 v389)
   · ⑨ BeeChat QR(#v341QrModal) · 친구 등록(#v363Add) 모달 최상위 z-index 100090+
   · ⑩ 글꼴(34종)·글씨 크기(4단계) 전 화면 통일 — 글씨체는 전 요소 상속, 크기는
        번역기 홈·여행 비서·커뮤니티(.wrap) · BeeChat · 예약 현황 · 간편 POS · QR · 하단 바까지
   · index.html 무증가 — v347-gems v417-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb417Ux) return;
  var VERSION = 417;
  var LS_CHAT_FOLDER = 'jb417_chat_folder_v1';
  var LS_POS = 'jb417_pos_v1';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function W389() { try { return (window.jb389OwnerWin && window.jb389OwnerWin.state) ? window.jb389OwnerWin.state() : null; } catch (e) { return null; } }
  function T402() { try { return window.jb402TabletDesktop || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ⑩ 글씨체 34종 — 모든 요소가 body 의 선택 글씨체를 상속(하드코딩 해제) */
    s += 'html[data-font-family] body *{font-family:inherit !important}' +
         'html[data-font-family] body input,html[data-font-family] body textarea,html[data-font-family] body select,html[data-font-family] body button{font-family:inherit !important}';
    /* ⑩ 글씨 크기 4단계 — 배율(--v417fz): md 한 단계 상향(1.12) · lg 1.25 · xl 1.40 · xxl 1.55 */
    s += 'html[data-font-scale="md"]{--v417fz:1.12}' +
         'html[data-font-scale="lg"]{--v417fz:1.25}' +
         'html[data-font-scale="xl"]{--v417fz:1.40}' +
         'html[data-font-scale="xxl"]{--v417fz:1.55}' +
         'html[data-font-scale] body{font-size:calc(16px * var(--v417fz,1))}';
    /* 주 화면 컨테이너 — 안쪽 내용을 배율만큼 키우고 폭을 되돌려 가로 넘침 0 */
    s += 'html[data-font-scale] body > .wrap{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1));max-width:calc(560px / var(--v417fz,1));box-sizing:border-box}' +
         'html[data-font-scale] #ch3App .ch3-main{zoom:var(--v417fz,1);width:100%}' +
         'html[data-font-scale] #ch3App .ch3-roomtop{flex-wrap:wrap;row-gap:2px}' +
         'html[data-font-scale] #ch3App .ch3-roomtop b{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         'html[data-font-scale] #ch3App .ch3-roomtop .v406RoomShop,html[data-font-scale] #ch3App .ch3-roomtop .v396BranchChip{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-font-scale] #ch3App .ch3-roommid,html[data-font-scale] #ch3App .ch3-roomsub{min-width:0}' +
         'html[data-font-scale] #ch3App .ch3-tabs{font-size:calc(1px * var(--v417fz,1))}' +
         'html[data-font-scale] #v417PosBody{zoom:var(--v417fz,1)}' +
         'html[data-font-scale] #v215ToolScroll{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))}' +
         'html[data-font-scale] #v281HubModal .v281Body{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))}' +
         'html[data-font-scale] #v341QrModal .v341qrTtl{font-size:calc(17px * var(--v417fz,1)) !important}' +
         'html[data-font-scale] #v341QrModal .v341qrGuide{font-size:calc(12.5px * var(--v417fz,1)) !important}' +
         'html[data-font-scale] #v341QrModal .v341qrLink{font-size:calc(13px * var(--v417fz,1)) !important}' +
         'html[data-font-scale] #v341QrModal .v341qrClose,html[data-font-scale] #v341QrModal .v341qrAct{font-size:calc(14px * var(--v417fz,1)) !important}' +
         '@media (min-width:950px){html[data-font-scale] #v402Dock .v402DockBtn{font-size:calc(13px * var(--v417fz,1)) !important}}' +
         '@media (max-width:949px){html[data-font-scale] #v402Dock .v402DockBtn{font-size:calc(8px * var(--v417fz,1)) !important}}' +
         'html[data-font-scale] #v417Pos .v417PosHead b{font-size:calc(14px * var(--v417fz,1)) !important}'
    /* ⑨ QR · 친구 등록 모달 최상위 z-index (분할 창 100062 · 작업 표시줄 100068 · 시트 100069 위) */
    s += '#v341QrModal,#v341QrModal.v341qrM{z-index:100090 !important}' +
         '#v363Add{z-index:100090 !important}' +
         '#v341QrModal[hidden],#v363Add[hidden]{display:none !important}';
    /* ⑥ 20분 마감 알림 고정 — BeeChat 칸 안쪽 상단 (v389 가 --v417BL/BT/BW 를 넣는다) */
    s += '#v389OwnerBanner.v417Hold{left:var(--v417BL,10px) !important;right:auto !important;top:var(--v417BT,10px) !important;width:var(--v417BW,auto) !important;max-width:none !important;margin:0 !important;z-index:100108}' +
         '#v389OwnerBanner.v417Hold .v389BnBody{-webkit-line-clamp:3}' +
         '#v389OwnerBanner.v417Hold .v389BnOk{min-height:44px;font-weight:900}';
    /* ① 예약 대화방 → BeeChat 칸 안 호스팅 */
    s += '#ch3App.v417RoomHost .ch3-header,#ch3App.v417RoomHost #ch3Main,#ch3App.v417RoomHost .ch3-tabs{display:none !important}' +
         '#ch3App.v417RoomHost{overflow:hidden}' +
         '#v381RoomModal.v417InCh3{position:fixed !important;inset:auto !important;left:var(--v417RL,0px) !important;top:var(--v417RT,0px) !important;width:var(--v417RW,0px) !important;height:var(--v417RH,0px) !important;right:auto !important;bottom:auto !important;z-index:100064 !important;display:flex !important;align-items:stretch !important;justify-content:stretch !important;padding:0 !important;background:transparent !important;overflow:hidden !important;border-radius:12px !important;box-shadow:0 8px 24px rgba(15,23,42,.25) !important}' +
         '#v381RoomModal.v417InCh3 .v381Sheet{width:100% !important;max-width:none !important;height:100% !important;max-height:none !important;border-radius:0 !important;box-shadow:none !important;border:0 !important;display:flex !important;flex-direction:column !important;box-sizing:border-box !important}' +
         '#v381RoomModal.v417InCh3 .v393RoomScroll{flex:1 1 auto !important;min-height:0 !important;overflow-y:auto !important}' +
         '.v417RoomBack{flex:none;width:34px;height:34px;border:1.5px solid rgba(128,128,128,.35);border-radius:11px;background:#FFFFFF;color:#1F2937;font-family:inherit;font-size:18px;font-weight:900;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0;margin-right:2px}' +
         'html[data-theme="dark"] .v417RoomBack{background:#1C2028;color:#F2F4F8;border-color:#475569}';
    /* ① 유저 [채팅] 상단 2폴더 */
    s += '.v417FolderBar{display:flex;gap:5px;margin:2px 0 10px;padding:4px;border-radius:14px;background:rgba(128,128,128,.12)}' +
         '.v417Folder{flex:1 1 0;min-width:0;min-height:38px;border-radius:10px;border:0;background:transparent;color:#5B6472;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '.v417Folder.on{background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00}' +
         'html[data-theme="dark"] .v417Folder{color:#BAC2CF}' +
         'html[data-theme="dark"] .v417Folder.on{color:#2B1D00}';
    /* ③ 간편 POS */
    s += '#v417Pos{position:fixed;right:12px;bottom:calc(74px + env(safe-area-inset-bottom,0px));width:min(360px,calc(100vw - 24px));height:min(540px,calc(100dvh - 140px));z-index:100055;display:flex;flex-direction:column;background:#FFFFFF;color:#111318;border:1.5px solid #2B2110;border-radius:16px;box-shadow:0 14px 40px rgba(15,23,42,.34);overflow:hidden;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
         'html[data-theme="dark"] #v417Pos{background:#161A22;color:#F2F4F8;border-color:#C9A300}' +
         '#v417Pos[hidden]{display:none !important}' +
         '.v417PosHead{flex:none;display:flex;align-items:center;gap:6px;height:40px;padding:0 6px 0 12px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit}' +
         '.v417PosHead b{font-size:14px;font-weight:900;white-space:nowrap}' +
         '.v417PosHead span{flex:1;min-width:0;font-size:11.5px;font-weight:800;opacity:.8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v417PosClose{flex:none;width:30px;height:30px;border:0;border-radius:9px;background:rgba(43,29,0,.12);color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;padding:0}' +
         '#v417PosBody{flex:1 1 auto;min-height:0;overflow-y:auto;padding:10px;-webkit-overflow-scrolling:touch;box-sizing:border-box}' +
         '.v417PosSum{display:flex;gap:8px;margin-bottom:10px}' +
         '.v417PosSumCard{flex:1 1 0;min-width:0;padding:9px 10px;border-radius:13px;border:1.5px solid #E3CF92;background:#FFF9E0}' +
         'html[data-theme="dark"] .v417PosSumCard{background:#2B313C;border-color:#7A6A2A}' +
         '.v417PosSumCard small{display:block;font-size:11px;font-weight:800;color:#7A6A45}' +
         'html[data-theme="dark"] .v417PosSumCard small{color:#C9CFDA}' +
         '.v417PosSumCard b{display:block;font-size:19px;font-weight:900;letter-spacing:-.3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v417PosSec{display:flex;align-items:baseline;gap:6px;margin:8px 2px 6px}' +
         '.v417PosSec b{font-size:13.5px;font-weight:900}' +
         '.v417PosSec span{font-size:11px;font-weight:700;color:#64748B}' +
         'html[data-theme="dark"] .v417PosSec span{color:#AAB3C2}' +
         '.v417PosSlot{display:flex;align-items:center;gap:5px;padding:6px 8px;margin-bottom:5px;border-radius:12px;border:1.5px solid #BFDBFE;background:#EFF6FF}' +
         'html[data-theme="dark"] .v417PosSlot{background:#172033;border-color:#1E40AF}' +
         '.v417PosSlot>b{flex:none;font-size:14px;font-weight:900;min-width:44px}' +
         '.v417PosSlot>span{flex:1;min-width:0;font-size:11.5px;font-weight:800;color:#1D4ED8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-theme="dark"] .v417PosSlot>span{color:#BFDBFE}' +
         '.v417PosAmt{flex:none;width:58px;height:30px;border:1.5px solid rgba(128,128,128,.35);border-radius:8px;background:#FFFFFF;color:inherit;font-family:inherit;font-size:12px;font-weight:800;padding:0 4px;box-sizing:border-box}' +
         'html[data-theme="dark"] .v417PosAmt{background:#11151C}' +
         '.v417PosSlot button,.v417PosRowB button{flex:none;min-height:30px;padding:0 9px;border-radius:9px;border:1.5px solid #2B2110;background:#FFD43B;color:#2B1D00;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '.v417PosRowB button.ghost{background:#FFFFFF;color:#1F2937;border-color:#94A3B8}' +
         'html[data-theme="dark"] .v417PosRowB button.ghost{background:#1C2028;color:#F2F4F8;border-color:#475569}' +
         '.v417PosRow{padding:8px 9px;margin-bottom:6px;border-radius:12px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.06)}' +
         '.v417PosRowTop{display:flex;align-items:center;gap:6px}' +
         '.v417PosRowTop b{flex:1;min-width:0;font-size:13.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v417PosSt{flex:none;font-style:normal;font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;background:#FEE2E2;color:#B91C1C}' +
         '.v417PosSt.paid{background:#DCFCE7;color:#166534}' +
         'html[data-theme="dark"] .v417PosSt{background:#4C1D1D;color:#FCA5A5}' +
         'html[data-theme="dark"] .v417PosSt.paid{background:#14532D;color:#86EFAC}' +
         '.v417PosRow small{display:block;margin:2px 0 5px;font-size:11.5px;font-weight:700;color:#64748B}' +
         'html[data-theme="dark"] .v417PosRow small{color:#AAB3C2}' +
         '.v417PosRowB{display:flex;align-items:center;gap:5px}' +
         '.v417PosRowB b{flex:1;min-width:0;font-size:14px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v417PosEmpty{margin:4px 0 8px;font-size:12px;font-weight:800;color:#64748B;text-align:center;padding:10px 4px}' +
         'html[data-theme="dark"] .v417PosEmpty{color:#94A3B8}' +
         '.v417PosRcOverlay{position:fixed;inset:0;z-index:100100;display:flex;align-items:center;justify-content:center;padding:12px;background:rgba(10,12,16,.58);box-sizing:border-box}' +
         '.v417PosRcOverlay[hidden]{display:none !important}' +
         '.v417PosRcCard{width:min(360px,100%);max-height:86dvh;overflow-y:auto;background:#FFFFFF;color:#111318;border-radius:18px;padding:14px 14px 12px;box-sizing:border-box;display:flex;flex-direction:column;gap:8px;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
         'html[data-theme="dark"] .v417PosRcCard{background:#1C2028;color:#F2F4F8}' +
         '.v417PosRcTtl{font-size:16px;font-weight:900;text-align:center}' +
         '.v417PosRcRow{display:flex;justify-content:space-between;gap:8px;font-size:12.5px;font-weight:800;border-bottom:1px dashed rgba(128,128,128,.35);padding-bottom:5px}' +
         '.v417PosRcRow span{color:#64748B}' +
         'html[data-theme="dark"] .v417PosRcRow span{color:#AAB3C2}' +
         '.v417PosRcBig{text-align:center;font-size:20px;font-weight:900;padding:6px 0}' +
         '#v417PosRcClose{min-height:42px;border-radius:12px;border:1.5px solid #2B2110;background:#FFD43B;color:#2B1D00;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] #v417PosRcClose{background:#F5B301}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v417Css')) return;
      var st = document.createElement('style'); st.id = 'v417Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① 예약 대화방 — BeeChat 칸 안 호스팅 (오너)
     ===================================================================== */
  function ownerCtx417() {
    try { var t = T402(); if (t && t.isAuthed && t.isAuthed()) return true; } catch (e0) { }
    return false;
  }
  function ensureBackBtn417(rm) {
    try {
      var head = qs('#v381RoomModal .v393RoomHead', rm) || qs('.v393RoomHead', rm); if (!head) return;
      if (qs('.v417RoomBack', head)) return;
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v417RoomBack'; b.className = 'v417RoomBack';
      b.setAttribute('aria-label', '뒤로 — 목록으로'); b.title = '목록으로'; b.textContent = '←';
      head.insertBefore(b, head.firstChild);
    } catch (e) { }
  }
  /* 예약 대화방을 BeeChat 칸 위에 고정 배치한다 — #ch3App 은 render() 마다 innerHTML 을 다시 쓰므로
     모달은 body 에 두고 BeeChat 칸 좌표(--v417RL/RT/RW/RH)에 맞춰 겹쳐 놓는다 */
  function positionRoom417() {
    try {
      var rm = el('v381RoomModal'); if (!rm || rm.hidden || !rm.classList || !rm.classList.contains('v417InCh3')) return false;
      var app = el('ch3App'); if (!app) return false;
      var r = app.getBoundingClientRect();
      if (r.width < 60 || r.height < 60) return false;
      rm.style.setProperty('--v417RL', Math.round(r.left) + 'px');
      rm.style.setProperty('--v417RT', Math.round(r.top) + 'px');
      rm.style.setProperty('--v417RW', Math.round(r.width) + 'px');
      rm.style.setProperty('--v417RH', Math.round(r.height) + 'px');
      return true;
    } catch (e) { return false; }
  }
  function hostRoomInCh3(rm) {
    try {
      var app = el('ch3App'); if (!app || !rm) return false;
      if (rm.parentNode !== (document.body || document.documentElement)) (document.body || document.documentElement).appendChild(rm);
      rm.classList.add('v417InCh3'); rm.hidden = false;
      app.classList.add('v417RoomHost');
      ensureBackBtn417(rm);
      positionRoom417();
      return true;
    } catch (e) { return false; }
  }
  function unhostRoom417() {
    try {
      var app = el('ch3App'); if (app) app.classList.remove('v417RoomHost');
      var rm = el('v381RoomModal');
      if (rm) {
        rm.classList.remove('v417InCh3');
        try { rm.style.removeProperty('--v417RL'); rm.style.removeProperty('--v417RT'); rm.style.removeProperty('--v417RW'); rm.style.removeProperty('--v417RH'); } catch (eS) { }
      }
    } catch (e) { }
  }
  function roomHosted417() { try { var rm = el('v381RoomModal'); return !!(rm && rm.classList && rm.classList.contains('v417InCh3') && !rm.hidden); } catch (e) { return false; } }
  /* 오너가 예약 대화방을 열 때 — 별도 플로팅 창 없이 BeeChat 칸 안에서 바로 */
  function openBookingRoom417(rid) {
    if (!rid) return false;
    if (!ownerCtx417()) return false;   /* 일반 유저는 기존 전체 화면 예약 대화방(#v381RoomModal) 그대로 */
    try {
      var t = T402();
      /* 분할 중인데 BeeChat 칸이 꺼져 있으면 켠다 */
      if (t && t.isSplit && t.isSplit()) {
        try {
          if (t.slots && t.slots.toggleKind && t.slots.list) {
            var list = t.slots.list();
            if (list.indexOf('ch3') >= 0) {
              var slotName = ['A', 'B', 'C'][list.indexOf('ch3')];
              if (t.slots.off && t.slots.off(slotName)) t.slots.toggleKind('ch3');
            }
          }
        } catch (eSpl) { }
      }
      var m = CH3();
      var st = m && m.getState ? m.getState() : null;
      if (!st || !st.open) { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'shop' }); }
      else if (st.view !== 'tabs' || st.tab !== 'shop') { try { st.tab = 'shop'; st.view = 'tabs'; if (m.render) m.render(); } catch (eT) { } }
      var j = J381(); if (!j || !j.room || typeof j.room.open !== 'function') return false;
      j.room.open(String(rid));
      var rm = el('v381RoomModal');
      if (!rm) return false;
      hostRoomInCh3(rm);
      return true;
    } catch (e) { return false; }
  }
  window.jb417OpenBookingRoom = openBookingRoom417;

  /* =====================================================================
     ① 유저 [채팅] 상단 2폴더 [일반 채팅] | [예약 채팅]
     ===================================================================== */
  function loadChatFolder() { try { var v = localStorage.getItem(LS_CHAT_FOLDER); if (v === 'booking') return 'booking'; } catch (e) { } return 'general'; }
  var chatFolder = loadChatFolder();
  window.jb417ChatFolder = function () {
    if (ownerCtx417()) return '';
    return chatFolder;
  };
  window.jb417ChatFolderBar = function () {
    if (ownerCtx417()) return '';
    var gOn = chatFolder !== 'booking', bOn = chatFolder === 'booking';
    return '<div class="v417FolderBar" id="v417FolderBar" role="tablist" aria-label="채팅 폴더">' +
      '<button type="button" class="v417Folder' + (gOn ? ' on' : '') + '" id="v417FolderGeneral" data-v417-folder="general" role="tab" aria-selected="' + (gOn ? 'true' : 'false') + '">일반 채팅</button>' +
      '<button type="button" class="v417Folder' + (bOn ? ' on' : '') + '" id="v417FolderBooking" data-v417-folder="booking" role="tab" aria-selected="' + (bOn ? 'true' : 'false') + '">예약 채팅</button>' +
      '</div>';
  };

  /* =====================================================================
     ③ 간편 POS
     ===================================================================== */
  var P = { open: false, ledger: {}, curKey: '', receiptKey: '', walkSeq: 0 };
  function loadPos() {
    try {
      var raw = localStorage.getItem(LS_POS); if (raw) { var o = JSON.parse(raw); if (o && typeof o === 'object') P.ledger = o; } } catch (e) { P.ledger = {}; }
    if (!P.ledger || typeof P.ledger !== 'object') P.ledger = {};
  }
  function savePos() { try { localStorage.setItem(LS_POS, JSON.stringify(P.ledger)); } catch (e) { } }
  function dayLedger(ds) {
    if (!P.ledger[ds] || typeof P.ledger[ds] !== 'object') P.ledger[ds] = { b: {}, w: [] };
    if (!P.ledger[ds].b || typeof P.ledger[ds].b !== 'object') P.ledger[ds].b = {};
    if (!P.ledger[ds].w || Object.prototype.toString.call(P.ledger[ds].w) !== '[object Array]') P.ledger[ds].w = [];
    return P.ledger[ds];
  }
  function mkReceiptNo(ds, seq) { return 'JB' + String(ds || '').replace(/-/g, '') + '-' + pad2(seq % 100) + (seq >= 100 ? '' : ''); }
  function bookingAmount(b) {
    if (!b) return { amt: 0, cur: '' };
    if (b.quoteOnly) return { amt: 0, cur: String(b.currency || ''), quote: true };
    var c = b.card || {};
    /* v418: 합계(totalPrice) 우선 — salePrice 는 1인 할인 단가(스냅샷)라 합계로 쓰면 인원수만큼 적게 나온다 */
    var partyB = Math.max(1, Number(b.partySize) || 1);
    var n = 0;
    if (b.totalPrice != null) n = Number(b.totalPrice);
    else if (c.totalPrice != null) n = Number(c.totalPrice);
    else if (b.salePrice != null && Number(b.salePrice) > 0) n = Number(b.salePrice) * partyB;
    else if (c.salePrice != null && Number(c.salePrice) > 0) n = Number(c.salePrice) * partyB;
    var cur = String(b.currency || c.currency || '');
    return { amt: isNaN(n) ? 0 : n, cur: cur };
  }
  function moneyStr(n, cur) {
    var v = Number(n) || 0;
    var s = String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return s + (cur ? (' ' + cur) : '');
  }
  function payLabelSt(status) { return status === 'paid' ? '결제 완료' : (status === 'void' ? '취소' : '결제 전'); }
  function posTxns(ds) {
    ds = ds || todayStr();
    var L = dayLedger(ds); var out = [];
    var W = W389(); var bk = (W && W.bookings) ? W.bookings : [];
    for (var i = 0; i < bk.length; i++) {
      var b = bk[i]; if (!b) continue;
      if (String(b.date || '') !== ds) continue;
      var st = String(b.status || '');
      if (st !== 'approved' && st !== 'completed') continue;
      var bid = String(b.bookingId || ''); if (!bid) continue;
      var rec = L.b[bid] || {};
      var am = bookingAmount(b);
      var status = rec.status || 'unpaid';
      /* v418 ①: 영수증 메시지 카드용 — 예약 대화방 id · 원가/할인/단가/할인율 */
      var ds418 = null; try { var jj418 = J381(); if (jj418 && jj418.util && typeof jj418.util.discSnap === 'function') ds418 = jj418.util.discSnap(b); } catch (eDS418) { }
      var party418 = Number(b.partySize) || 1;
      var orig418 = (ds418 && ds418.show && Number(ds418.origTotal) > 0) ? Number(ds418.origTotal) : (Number(b.originalPrice || 0) > 0 ? Number(b.originalPrice) * party418 : am.amt);
      var disc418 = (ds418 && ds418.show && orig418 > am.amt) ? (orig418 - am.amt) : 0;
      var unit418 = (ds418 && ds418.show && Number(ds418.unitPrice) > 0) ? Number(ds418.unitPrice) : (Number(b.unitPrice) > 0 ? Number(b.unitPrice) : am.amt);
      out.push({
        key: 'b:' + bid, kind: 'booking', bookingId: bid, name: String((b.userCard && (b.userCard.name || b.userCard.nickname)) || b.userName || b.guestName || '손님'),
        time: String(b.time || ''), item: String(b.itemName || b.sectionName || ''), party: party418,
        amount: am.amt, currency: am.cur, quote: !!am.quote,
        orig: orig418, discount: disc418, unit: unit418, pct: (ds418 && ds418.show) ? (Math.round(Number(ds418.discountPct) || 0)) : 0,
        roomId: String(b.roomId || ''),
        payMethod: rec.payMethod || 'cash', receiptNo: rec.receiptNo || '', terminalRef: rec.terminalRef || '', status: status
      });
    }
    for (var j = 0; j < L.w.length; j++) {
      var w = L.w[j] || {}; if (!w.id) continue;
      out.push({
        key: 'w:' + String(w.id), kind: 'walkin', bookingId: '', name: String(w.name || '현장 손님'),
        time: String(w.time || ''), item: '워크인 현장 접수', party: Number(w.party) || 1,
        amount: Number(w.amount) || 0, currency: String(w.currency || (out[0] && out[0].currency) || ''), quote: false,
        orig: Number(w.amount) || 0, discount: 0, unit: Number(w.amount) || 0, pct: 0, roomId: '',
        payMethod: String(w.payMethod || 'onsite'), receiptNo: String(w.receiptNo || ''), terminalRef: String(w.terminalRef || ''), status: String(w.status || 'unpaid')
      });
    }
    out.sort(function (a, b2) { return String(a.time || '') < String(b2.time || '') ? -1 : (String(a.time || '') > String(b2.time || '') ? 1 : 0); });
    return out;
  }
  function posTodaySlots() {
    var ds = todayStr(); var W = W389();
    var days = (W && W.days) ? W.days : null;
    if (days && Object.prototype.toString.call(days[ds]) === '[object Array]') return days[ds];
    if (days && days[ds] && Object.prototype.toString.call(days[ds].slots) === '[object Array]') return days[ds].slots;
    return [];
  }
  function walkinUsed(date, time) {
    var L = dayLedger(date); var n = 0;
    for (var i = 0; i < L.w.length; i++) if (L.w[i] && L.w[i].time === time) n += (Number(L.w[i].party) || 1);
    return n;
  }
  function posShopName() {
    try {
      var W = W389(); if (W && W.shop && W.shop.name) return String(W.shop.name);
      var j = J381(); var O = j && j.owner && j.owner.state ? j.owner.state() : null;
      if (O && O.shop && O.shop.name) return String(O.shop.name);
      if (O && O.shops && O.shops[0] && O.shops[0].name) return String(O.shops[0].name);
      var t = T402(); var cur = t && t.slots && window.jb406Ux && jb406Ux.currentShop ? jb406Ux.currentShop() : null;
      if (cur && cur.name) return String(cur.name);
    } catch (e) { }
    return '내 가게';
  }
  function ensurePosDom() {
    if (el('v417Pos')) return el('v417Pos');
    injectCss();
    var w = document.createElement('div');
    w.id = 'v417Pos'; w.className = 'v417Pos'; w.hidden = true; w.setAttribute('role', 'dialog'); w.setAttribute('aria-label', '간편 POS');
    w.innerHTML = '<div class="v417PosHead"><b>간편 POS</b><span id="v417PosShop"></span><span id="v417PosDate"></span>' +
      '<button type="button" class="v417PosClose" id="v417PosClose" aria-label="닫기" title="닫기">✕</button></div>' +
      '<div class="v417PosBody" id="v417PosBody"></div>';
    (document.body || document.documentElement).appendChild(w);
    if (!el('v417PosRc')) {
      var rc = document.createElement('div');
      rc.id = 'v417PosRc'; rc.className = 'v417PosRcOverlay'; rc.hidden = true;
      rc.innerHTML = '<div class="v417PosRcCard" role="dialog" aria-modal="true" aria-label="영수증"><b class="v417PosRcTtl" id="v417PosRcTtl">영수증</b><div id="v417PosRcBody"></div><button type="button" id="v417PosRcClose">닫기</button></div>';
      (document.body || document.documentElement).appendChild(rc);
    }
    return w;
  }
  function renderPos(force) {
    var w = ensurePosDom(); if (!w) return false;
    var ds = todayStr();
    var shopEl = el('v417PosShop'); if (shopEl) shopEl.textContent = posShopName();
    var dateEl = el('v417PosDate'); if (dateEl) dateEl.textContent = ds;
    var body = el('v417PosBody'); if (!body) return false;
    var txns = posTxns(ds);
    var paidCount = 0, unpaidCount = 0, sales = 0, cur = '';
    for (var i = 0; i < txns.length; i++) {
      if (!cur && txns[i].currency) cur = txns[i].currency;
      if (txns[i].status === 'paid') { paidCount++; sales += Number(txns[i].amount) || 0; } else unpaidCount++;
    }
    var slots = posTodaySlots(); var L = dayLedger(ds);
    var h = '';
    h += '<div class="v417PosSum">' +
      '<div class="v417PosSumCard"><small>오늘 매출</small><b id="v417PosSales" data-amt="' + sales + '">' + esc(moneyStr(sales, cur)) + '</b></div>' +
      '<div class="v417PosSumCard"><small>오늘 건수</small><b id="v417PosCount" data-n="' + txns.length + '">' + txns.length + '건</b></div>' +
      '</div>';
    h += '<div class="v417PosSec"><b>워크인 현장 손님</b><span>빈 시간대 1탭 접수</span></div>';
    h += '<div class="v417PosSlots" id="v417PosSlots">';
    if (!slots.length) h += '<p class="v417PosEmpty" id="v417PosSlotsEmpty">오늘 시간표가 아직 없어요</p>';
    else {
      for (var s = 0; s < slots.length; s++) {
        var sl = slots[s] || {}; var tm = String(sl.time || '');
        var cap = Number(sl.capacity) || 0, res = Number(sl.reserved) || 0;
        var rem = (sl.remaining != null) ? Number(sl.remaining) : Math.max(0, cap - res);
        rem = Math.max(0, rem - walkinUsed(ds, tm));
        h += '<div class="v417PosSlot" data-v417-slott="' + esc(tm) + '"><b>' + esc(tm) + '</b><span>잔여 ' + rem + '/' + cap + '</span>' +
          '<input type="number" inputmode="numeric" min="0" class="v417PosAmt" id="v417PosAmt' + esc(tm.replace(':', '')) + '" data-v417-amt="' + esc(tm) + '" placeholder="금액" aria-label="' + esc(tm) + ' 금액">' +
          '<button type="button" data-v417-walkin="' + esc(tm) + '"' + (rem <= 0 ? ' disabled' : '') + '>접수</button></div>';
      }
    }
    h += '</div>';
    h += '<div class="v417PosSec"><b>오늘 예약 · 결제</b><span>결제 완료 ' + paidCount + ' · 결제 전 ' + unpaidCount + '</span></div>';
    h += '<div class="v417PosList" id="v417PosList">';
    if (!txns.length) h += '<p class="v417PosEmpty" id="v417PosListEmpty">오늘 접수된 예약이 없어요</p>';
    for (var k = 0; k < txns.length; k++) {
      var t = txns[k]; var paid = t.status === 'paid';
      h += '<div class="v417PosRow" data-v417-key="' + esc(t.key) + '">' +
        '<div class="v417PosRowTop"><b>' + esc(t.name) + '</b><em class="v417PosSt' + (paid ? ' paid' : '') + '">' + esc(payLabelSt(t.status)) + '</em></div>' +
        '<small>' + esc(t.time) + ' · ' + esc(t.item || '예약') + ' · ' + t.party + '명 · ' + esc(t.payMethod) + '</small>' +
        '<div class="v417PosRowB"><b>' + (t.quote ? '상담 후 견적' : esc(moneyStr(t.amount, t.currency))) + '</b>' +
        '<button type="button" class="ghost" data-v417-pay="' + esc(t.key) + '">' + (paid ? '결제 취소' : '결제 완료') + '</button>' +
        '<button type="button" class="ghost" data-v417-receipt="' + esc(t.key) + '">영수증</button></div></div>';
    }
    h += '</div>';
    body.innerHTML = h;
    return true;
  }
  function txByKey(key, ds) {
    ds = ds || todayStr();
    var list = posTxns(ds);
    for (var i = 0; i < list.length; i++) if (list[i].key === key) return list[i];
    return null;
  }
  function payNo(t, ds) {
    if (t.receiptNo) return t.receiptNo;
    var L = dayLedger(ds); var n = 1;
    for (var bid in L.b) if (Object.prototype.hasOwnProperty.call(L.b, bid) && L.b[bid] && L.b[bid].receiptNo) n++;
    for (var i = 0; i < L.w.length; i++) if (L.w[i] && L.w[i].receiptNo) n++;
    return mkReceiptNo(ds, n);
  }
  function togglePay417(key) {
    var ds = todayStr(); var t = txByKey(key, ds); if (!t) return false;
    var L = dayLedger(ds);
    var paid = t.status === 'paid';
    if (t.kind === 'booking') {
      var rec = L.b[t.bookingId] || {};
      rec.status = paid ? 'unpaid' : 'paid';
      rec.payMethod = rec.payMethod || 'cash'; rec.terminalRef = rec.terminalRef || '';
      if (!paid) rec.receiptNo = rec.receiptNo || payNo(t, ds);
      L.b[t.bookingId] = rec;
    } else {
      var wid = t.key.slice(2);
      for (var i = 0; i < L.w.length; i++) {
        if (L.w[i] && String(L.w[i].id) === wid) {
          L.w[i].status = paid ? 'unpaid' : 'paid';
          L.w[i].payMethod = L.w[i].payMethod || 'onsite'; L.w[i].terminalRef = L.w[i].terminalRef || '';
          if (!paid) L.w[i].receiptNo = L.w[i].receiptNo || payNo(t, ds);
          break;
        }
      }
    }
    savePos(); renderPos();
    return true;
  }
  function addWalkin417(time) {
    time = String(time || ''); if (!time) return false;
    var ds = todayStr(); var L = dayLedger(ds);
    var amtEl = qs('[data-v417-amt="' + time + '"]');
    var amt = amtEl ? Number(amtEl.value) || 0 : 0;
    P.walkSeq = (P.walkSeq || 0) + 1;
    var id = 'w' + Date.now() + '_' + P.walkSeq;
    var t0 = txByKey('b:__none__', ds);
    var cur = ''; var tx = posTxns(ds); for (var i = 0; i < tx.length; i++) if (tx[i].currency) { cur = tx[i].currency; break; }
    L.w.push({ id: id, time: time, name: '현장 손님', party: 1, amount: amt, currency: cur, payMethod: 'onsite', receiptNo: '', terminalRef: '', status: 'unpaid', createdAt: Date.now() });
    savePos(); renderPos();
    try { toast('워크인 현장 손님을 ' + time + ' 에 접수했어요'); } catch (e) { }
    return true;
  }
  function openReceipt417(key) {
    var ds = todayStr(); var t = txByKey(key, ds); if (!t) return false;
    P.receiptKey = key;
    var rc = el('v417PosRc'); if (!rc) { ensurePosDom(); rc = el('v417PosRc'); }
    if (!rc) return false;
    var rno = t.receiptNo || (t.status === 'paid' ? payNo(t, ds) : '(결제 전 — 영수증 번호는 결제 완료 시 발급)');
    var html = '<div class="v417PosRcRow"><span>가게</span><b>' + esc(posShopName()) + '</b></div>' +
      '<div class="v417PosRcRow"><span>날짜</span><b>' + esc(ds) + ' ' + esc(t.time) + '</b></div>' +
      '<div class="v417PosRcRow"><span>고객</span><b>' + esc(t.name) + ' · ' + t.party + '명</b></div>' +
      '<div class="v417PosRcRow"><span>항목</span><b>' + esc(t.item || '예약') + '</b></div>' +
      '<div class="v417PosRcBig" id="v417PosRcAmt">' + (t.quote ? '상담 후 견적' : esc(moneyStr(t.amount, t.currency))) + '</div>' +
      '<div class="v417PosRcRow"><span>결제 방법</span><b>' + esc(t.payMethod) + '</b></div>' +
      '<div class="v417PosRcRow"><span>상태</span><b>' + esc(t.status) + ' · ' + esc(payLabelSt(t.status)) + '</b></div>' +
      '<div class="v417PosRcRow"><span>영수증 번호</span><b id="v417PosRcNo">' + esc(rno) + '</b></div>' +
      '<div class="v417PosRcRow"><span>단말기 참조</span><b>' + esc(t.terminalRef || '-') + '</b></div>' +
      /* v418 ①: 영수증 카드 아래 [손님 대화방에 보내기] 1탭 버튼 (예약 손님만 — 워크인은 대화방 없음) */
      '<button type="button" class="v418RcSend" id="v418RcSend" data-v418-rc-send="' + esc(key) + '"' + (t.roomId ? '' : ' disabled aria-disabled="true" title="예약 대화방이 없어 보낼 수 없어요"') + '>손님 대화방에 보내기</button>' +
      (t.roomId ? '' : '<div class="v418RcSendNote" id="v418RcSendNote">예약 손님만 대화방으로 보낼 수 있어요</div>');
    var bd = el('v417PosRcBody'); if (bd) bd.innerHTML = html;
    rc.hidden = false;
    return true;
  }
  function closeReceipt417() { var rc = el('v417PosRc'); if (rc) rc.hidden = true; return true; }
  function posShow(on) {
    var w = ensurePosDom(); if (!w) return false;
    on = !!on;
    P.open = on;
    w.hidden = !on;
    if (on) renderPos();
    try { var t = T402(); if (t && t.sync) t.sync(); } catch (e) { }
    return true;
  }
  function posVisible() { try { var w = el('v417Pos'); return !!(w && !w.hidden); } catch (e) { return false; } }
  function posToggle() { return posShow(!posVisible()); }

  /* 확장 인터페이스 자리 — 추후 실제 카드 단말기·영수증 프린터 가맹 후 이 훅만 연결한다.
     ※ 실제 결제 API 키(가맹사 시크릿·단말 인증키)는 절대 이 앱(클라이언트)에 넣지 않는다.
        추후 Cloudflare Worker 시크릿(env.*)에만 주입하고, 앱은 워커의 결제 프록시 엔드포인트만 호출한다. */
  window.jb417PosAdapter = {
    provider: 'manual',
    connectTerminal: function () { return Promise.resolve({ ok: false, provider: 'manual', error: 'not_configured' }); },
    charge: function (tx) { return Promise.resolve({ ok: false, provider: 'manual', error: 'not_configured', tx: tx || null }); },
    printReceipt: function (tx) { return Promise.resolve({ ok: false, provider: 'manual', error: 'not_configured', tx: tx || null }); }
  };

  /* =====================================================================
     이벤트 · 관찰자
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var fb = tg.closest('[data-v417-folder]');
      if (fb) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
        var f = String(fb.getAttribute('data-v417-folder') || 'general');
        chatFolder = (f === 'booking') ? 'booking' : 'general';
        try { localStorage.setItem(LS_CHAT_FOLDER, chatFolder); } catch (e1) { }
        try { var m = CH3(); if (m && m.render) m.render(); } catch (e2) { }
        return;
      }
      if (tg.closest('#v417PosClose')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { } posShow(false); return; }
      if (tg.closest('#v417PosRcClose')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { } closeReceipt417(); return; }
      var rcOv = tg.closest('#v417PosRc'); if (rcOv && tg === rcOv) { closeReceipt417(); return; }
      var wb = tg.closest('[data-v417-walkin]');
      if (wb) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e5) { } addWalkin417(String(wb.getAttribute('data-v417-walkin') || '')); return; }
      var pb = tg.closest('[data-v417-pay]');
      if (pb) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e6) { } togglePay417(String(pb.getAttribute('data-v417-pay') || '')); return; }
      var rb = tg.closest('[data-v417-receipt]');
      if (rb) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e7) { } openReceipt417(String(rb.getAttribute('data-v417-receipt') || '')); return; }
      if (tg.closest('#v417RoomBack')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e8) { }
        try { var j = J381(); if (j && j.room && typeof j.room.close === 'function') j.room.close(); else { var rm = el('v381RoomModal'); if (rm) rm.hidden = true; } } catch (e9) { }
        unhostRoom417();
        return;
      }
      /* [저장 · 미리 보기] → 하단 바 [메인] 단독 점등 (v402 mainOnly 가 owner 모달로 판정 · 펄스도 기록) */
      if (tg.closest('#v381OwnerSave') || tg.closest('#v381OwnerPreviewBtn')) {
        try { var t = T402(); if (t && t.state) t.state().mainPulse = Date.now(); if (t && t.sync) setTimeout(function () { try { t.sync(); } catch (e10) { } }, 30); } catch (e11) { }
      }
    } catch (e) { }
  }

  function wrapClose417() {
    try {
      if (typeof window.jbCloseMessenger !== 'function' || window.jbCloseMessenger.__v417wrap) return;
      var orig = window.jbCloseMessenger;
      var w = function () { try { if (roomHosted417()) { var j = J381(); if (j && j.room && typeof j.room.close === 'function') j.room.close(); } } catch (e0) { } try { unhostRoom417(); } catch (e1) { } return orig.apply(this, arguments); };
      w.__v417wrap = true; window.jbCloseMessenger = w;
    } catch (e) { }
  }
  function wrapPush417() {
    try {
      var orig = window.jb342OnPushHook;
      if (typeof orig !== 'function' || orig.__v417wrap) return;
      var w = function (d) {
        try {
          var ty = String((d && (d.workerType || d.type)) || '');
          if (ty === 'booking_hold_reminder') {
            var ok = false;
            try { if (window.jb389OwnerWin && typeof jb389OwnerWin.showHoldBanner === 'function') ok = jb389OwnerWin.showHoldBanner(d.title || '예약 요청 응답 마감 5분 전이에요', d.body || '예약 요청에 20분 안에 응답하지 않으면 자동 취소돼요. 5분 남았어요.', { roomId: d.roomId || '', bookingId: d.bookingId || '' }); } catch (e0) { }
            if (ok) return true;
          }
        } catch (e1) { }
        return orig.apply(this, arguments);
      };
      w.__v417wrap = true; window.jb342OnPushHook = w;
    } catch (e) { }
  }
  /* 예약 대화방이 다른 경로로 닫히면(closeOverlay 등) 호스팅 해제 */
  function watchRoom417() {
    try {
      var rm = el('v381RoomModal');
      if (rm && rm.hidden && rm.classList && rm.classList.contains('v417InCh3')) unhostRoom417();
      if (rm && !rm.hidden && rm.classList && rm.classList.contains('v417InCh3')) {
        ensureBackBtn417(rm);
        positionRoom417();
        var app = el('ch3App'); if (app && !app.classList.contains('v417RoomHost')) app.classList.add('v417RoomHost');
      }
    } catch (e) { }
  }
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { wrapClose417(); } catch (e0) { }
    try { wrapPush417(); } catch (e1) { }
    try { watchRoom417(); } catch (e2) { }
    try { if (posVisible()) renderPos(); } catch (e3) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { loadPos(); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e3) { }
    try { window.addEventListener('resize', function () { try { positionRoom417(); } catch (eRS) { } }, false); } catch (e3b) { }
    try { setInterval(tick, 700); } catch (e4) { }
    try { setTimeout(tick, 500); } catch (e5) { }
  }

  window.jb417Ux = {
    version: VERSION, LS_CHAT_FOLDER: LS_CHAT_FOLDER, LS_POS: LS_POS,
    posShow: posShow, posToggle: posToggle, posVisible: posVisible, renderPos: renderPos,
    posTxns: posTxns, posState: function () { return P; },
    pay: togglePay417, addWalkin: addWalkin417, receipt: openReceipt417, receiptClose: closeReceipt417,
    adapter: window.jb417PosAdapter,
    openBookingRoom: openBookingRoom417, unhostRoom: unhostRoom417, roomHosted: roomHosted417,
    chatFolder: function () { return chatFolder; }, setChatFolder: function (f) { chatFolder = (f === 'booking') ? 'booking' : 'general'; try { localStorage.setItem(LS_CHAT_FOLDER, chatFolder); } catch (e) { } },
    tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
