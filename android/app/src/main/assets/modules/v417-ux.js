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
    /* ⑩ 글씨 크기 4단계 — 배율(--v417fz)
       v425 원복: v417 이 기본 md 를 1.12 로 올리면서(그 위에 v422 의 body > .wrap{width:100% !important} 가 겹쳐)
         번역기 헤더 [PRO]/⚙️ 잘림 · 원터치 말하기/BeeChat 겹침 · 여행 비서 부제 줄바꿈 · 커뮤니티 배너 찌그러짐이 생겼다.
         → 기본 md 는 확대 없음(1.00) · lg 1.12 · xl 1.24 · xxl 1.36 으로 한 단계씩 내려 원래(v416 이전) 크기로 되돌린다. */
    s += 'html[data-font-scale="md"]{--v417fz:1.00}' +
         'html[data-font-scale="lg"]{--v417fz:1.12}' +
         'html[data-font-scale="xl"]{--v417fz:1.24}' +
         'html[data-font-scale="xxl"]{--v417fz:1.36}' +
         'html[data-font-scale] body{font-size:calc(16px * var(--v417fz,1))}';
    /* v425: 기본 md 에서는 어떤 컨테이너도 확대하지 않는다(zoom:1) — v416 이전 레이아웃 그대로 */
    s += 'html[data-font-scale="md"] body > .wrap{zoom:1 !important;width:100% !important;max-width:560px !important;box-sizing:border-box}' +
         'html[data-font-scale="md"] #ch3App .ch3-main{zoom:1 !important;width:100% !important}' +
         'html[data-font-scale="md"] #v417PosBody{zoom:1 !important}' +
         'html[data-font-scale="md"] #v215ToolScroll{zoom:1 !important;width:100% !important}' +
         'html[data-font-scale="md"] #v281HubModal .v281Body{zoom:1 !important;width:100% !important}';
    /* v425: lg·xl·xxl 에서만 배율 zoom — 폭을 1/배율 로 되돌려(v422 의 md 전용 width:100% 와 충돌 없음) 헤더·버튼이 화면 밖으로 나가지 않는다 */
    s += 'html[data-font-scale="lg"] body > .wrap,html[data-font-scale="xl"] body > .wrap,html[data-font-scale="xxl"] body > .wrap{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1));max-width:calc(560px / var(--v417fz,1));box-sizing:border-box}' +
         'html[data-font-scale="lg"] #v215ToolScroll,html[data-font-scale="xl"] #v215ToolScroll,html[data-font-scale="xxl"] #v215ToolScroll{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))}' +
         'html[data-font-scale="lg"] #v281HubModal .v281Body,html[data-font-scale="xl"] #v281HubModal .v281Body,html[data-font-scale="xxl"] #v281HubModal .v281Body{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))}';
    /* v425: 언어 알약(#srcBtn/#tgtBtn)의 「🇰🇷 한국어」가 좁은 폭에서 두 줄로 접히지 않게 1줄 고정 */
    s += '#srcBtn,#tgtBtn,#srcLabel,#tgtLabel{white-space:nowrap !important}';
    /* v425: 여행자 커뮤니티 홈 — 명소·맛집 사진 배너(#v358PlaceComm)과 푸터가 flex 압축으로 납작해지지 않게 고정(남는 내용은 카드 스크롤) */
    s += '#v276CommCard > #v358PlaceComm,#v276CommCard > #v287CommFoot{flex:0 0 auto !important}';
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
    /* ③ 간편 POS — v419 토스 스타일 세로형 상용 UI (상단 탭 · 카테고리 · 타일 2열 · 하단 장바구니 · 결제 시트) */
    s += '#v417Pos{position:fixed;right:12px;bottom:calc(74px + env(safe-area-inset-bottom,0px));width:min(360px,calc(100vw - 24px));height:min(540px,calc(100dvh - 140px));z-index:100055;display:flex;flex-direction:column;background:#FFFFFF;color:#111318;border:1.5px solid #2B2110;border-radius:16px;box-shadow:0 14px 40px rgba(15,23,42,.34);overflow:hidden;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
         'html[data-theme="dark"] #v417Pos{background:#161A22;color:#F2F4F8;border-color:#C9A300}' +
         '#v417Pos[hidden]{display:none !important}' +
         '#v417Pos *{box-sizing:border-box}' +
         '.v417PosHead{flex:none;display:flex;align-items:center;gap:6px;height:40px;padding:0 6px 0 12px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit}' +
         '.v417PosHead b{font-size:14px;font-weight:900;white-space:nowrap}' +
         '.v417PosHead span{flex:1;min-width:0;font-size:11.5px;font-weight:800;opacity:.8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v417PosClose{flex:none;width:30px;height:30px;border:0;border-radius:9px;background:rgba(43,29,0,.12);color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;padding:0}' +
         '.v417PosWb{flex:none;width:30px;height:30px;border:0;border-radius:9px;background:rgba(43,29,0,.12);color:#2B1D00;font-family:inherit;font-size:15px;font-weight:900;line-height:1;cursor:pointer;padding:0;display:inline-flex;align-items:center;justify-content:center}' +
         '.v417PosWb:active,.v417PosClose:active{transform:scale(.94)}' +
         '.v419PosWrap{flex:1 1 auto;min-height:0;display:flex;flex-direction:column}' +
         /* [□] 전체 화면 — 3분할 밖 전체 폭 · 가로 2열(왼쪽 메뉴 타일 격자 | 오른쪽 장바구니) */
         'html.v419PosMax #v417Pos{left:0 !important;top:0 !important;right:auto !important;bottom:var(--v402DockH,0px) !important;width:100vw !important;height:calc(100dvh - var(--v402DockH,0px)) !important;max-width:none !important;max-height:none !important;border:0 !important;border-radius:0 !important;box-shadow:none !important;z-index:100067 !important}' +
         'html.v419PosMax .v417PosHead{height:46px;padding:0 10px 0 16px}' +
         'html.v419PosMax .v417PosHead b{font-size:16px}' +
         'html.v419PosMax .v419PosTabs{justify-content:flex-start}' +
         'html.v419PosMax .v419PosTab{flex:0 0 auto;min-width:120px;height:48px;font-size:15px}' +
         '@media (min-width:700px){html.v419PosMax .v419PosWrap{flex-direction:row}html.v419PosMax .v419PosWrap .v419PosMain{flex:1 1 auto;order:1;padding:14px 14px 12px}html.v419PosMax .v419PosWrap .v419PosCart{flex:0 0 36%;min-width:300px;max-width:460px;order:2;max-height:none;border-top:0;border-left:1.5px solid #E5E8EB;padding:12px 14px 14px}html.v419PosMax .v419PosGrid{grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}html.v419PosMax .v419Tile{min-height:84px;padding:12px}html.v419PosMax .v419Tile b{font-size:14.5px}html.v419PosMax .v419Tile span{font-size:13px}html.v419PosMax .v419Cat{min-height:38px;font-size:13.5px;padding:0 16px}html.v419PosMax .v419LineTop b,html.v419PosMax .v419LineTop span{font-size:14px}html.v419PosMax .v419PayBtn{min-height:58px;font-size:17px}html.v419PosMax .v417PosSumCard b{font-size:26px}}' +
         '#v417PosBody{position:relative;flex:1 1 auto;min-height:0;display:flex;flex-direction:column;overflow:hidden;padding:0}' +
         /* 상단 탭 결제 | 예약 | 매출 — 토스 블루 */
         '.v419PosTabs{flex:none;display:flex;border-bottom:1px solid #E5E8EB;background:#FFFFFF}' +
         'html[data-theme="dark"] .v419PosTabs{background:#161A22;border-bottom-color:#2B313C}' +
         '.v419PosTab{flex:1 1 0;min-width:0;height:42px;border:0;background:transparent;color:#6B7684;font-family:inherit;font-size:13.5px;font-weight:800;cursor:pointer;position:relative;padding:0;-webkit-tap-highlight-color:transparent}' +
         '.v419PosTab.on{color:#3182F6;font-weight:900}' +
         '.v419PosTab.on::after{content:"";position:absolute;left:16%;right:16%;bottom:0;height:3px;border-radius:3px 3px 0 0;background:#3182F6}' +
         'html[data-theme="dark"] .v419PosTab{color:#8B95A1}' +
         'html[data-theme="dark"] .v419PosTab.on{color:#6CA6FF}' +
         '.v419PosMain{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:8px 8px 6px}' +
         /* 카테고리 탭 */
         '.v419PosCats{display:flex;gap:5px;overflow-x:auto;padding:0 0 7px;scrollbar-width:none}' +
         '.v419PosCats::-webkit-scrollbar{display:none}' +
         '.v419Cat{flex:none;min-height:31px;padding:0 11px;border-radius:999px;border:1.5px solid #E5E8EB;background:#F2F4F6;color:#4E5968;font-family:inherit;font-size:12px;font-weight:800;white-space:nowrap;cursor:pointer}' +
         '.v419Cat.on{background:#3182F6;border-color:#3182F6;color:#FFFFFF;font-weight:900}' +
         'html[data-theme="dark"] .v419Cat{background:#1C2028;border-color:#2B313C;color:#B0B8C1}' +
         'html[data-theme="dark"] .v419Cat.on{background:#3182F6;border-color:#3182F6;color:#FFFFFF}' +
         /* v420 (원준성 님 04:26 확정): 한 줄에 3개씩 들어가고 상하로 긴 노트/메모지 비율 */
         '.v419PosGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}' +
         '.v419Tile{position:relative;display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between;gap:4px;min-height:96px;padding:8px 8px 8px;border-radius:14px;border:1.5px solid #E3E8EE;background:#F7F8FA;color:#111318;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent;overflow:hidden}' +
         '.v419Tile b{word-break:keep-all;overflow-wrap:anywhere}' +
         '.v420TileImg{position:absolute;right:6px;top:6px;width:24px;height:24px;border-radius:7px;object-fit:cover;opacity:.92}' +
         '.v419Tile.v420Colored b,.v419Tile.v420Colored span{color:#FFFFFF !important}' +
         '.v419Tile.v420Colored.v420Light b{color:#111318 !important}.v419Tile.v420Colored.v420Light span{color:#2B1D00 !important}' +
         '.v419Tile.v420Colored .v419SoldOut{background:rgba(17,19,24,.82)}' +
         '.v419PalRow{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin:0 0 2px}' +
         '.v419PalBtn{width:26px;height:26px;border-radius:50%;border:2px solid transparent;padding:0;cursor:pointer;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.7)}' +
         '.v419PalBtn.on{border-color:#111318;box-shadow:0 0 0 2px #FFD43B}' +
         '.v419PalNone{width:auto;height:26px;padding:0 9px;border-radius:999px;border:1.5px solid #C7CDD6;background:#FFFFFF;color:#4E5968;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
         '.v419PalNone.on{border-color:#111318;background:#111318;color:#FFD43B}' +
         '.v419MenuChk{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:800;color:#4E5968}' +
         '.v419MenuChk input{width:18px;height:18px;accent-color:#3182F6;margin:0}' +
         '.v419MngEdit{margin-left:5px;min-height:26px;padding:0 8px;border-radius:8px;border:1.5px solid #C7CDD6;background:#FFFFFF;color:#4E5968;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
         '.v419Tile:active{transform:scale(.97)}' +
         '.v419Tile:focus-visible{outline:2.5px solid #3182F6;outline-offset:-1px}' +
         '.v419Tile b{display:-webkit-box;width:100%;font-size:12.5px;font-weight:900;line-height:1.25;word-break:keep-all;overflow:hidden;-webkit-line-clamp:2;-webkit-box-orient:vertical}' +
         '.v419Tile span{font-size:11.5px;font-weight:800;color:#3182F6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}' +
         '.v419TileFav{position:absolute;top:3px;right:4px;font-style:normal;font-size:12px;line-height:1;color:#B0B8C1;padding:3px;cursor:pointer}' +
         '.v419TileFav.on{color:#F5A623}' +
         '.v419Tile.out{opacity:.55;background:#F2F4F6}' +
         '.v419Tile.out span{color:#8B95A1}' +
         '.v419SoldOut{position:absolute;right:6px;bottom:6px;padding:1px 6px;border-radius:6px;background:#111318;color:#FFFFFF;font-style:normal;font-size:10px;font-weight:900}' +
         'html[data-theme="dark"] .v419Tile{background:#1C2028;border-color:#2B313C;color:#F2F4F8}' +
         'html[data-theme="dark"] .v419Tile.out{background:#151922}' +
         'html[data-theme="dark"] .v419Tile b{color:#F2F4F8}' +
         '.v419GridHint{padding:12px 6px;text-align:center;font-size:11.5px;font-weight:700;line-height:1.45;color:#8B95A1;word-break:keep-all}' +
         /* 직접입력 */
         '.v419Manual{display:flex;flex-direction:column;gap:6px;padding:4px 0}' +
         '.v419Manual input{width:100%;min-height:42px;padding:0 12px;border-radius:12px;border:1.5px solid #E3E8EE;background:#F7F8FA;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800}' +
         'html[data-theme="dark"] .v419Manual input{background:#1C2028;border-color:#2B313C}' +
         '.v419ManualAdd{min-height:44px;border-radius:12px;border:1.5px solid #3182F6;background:#3182F6;color:#FFFFFF;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         /* 하단 장바구니 */
         '.v419PosCart{flex:none;border-top:1.5px solid #E5E8EB;background:#FFFFFF;padding:6px 8px calc(8px + env(safe-area-inset-bottom,0px));max-height:58%;overflow-y:auto;overscroll-behavior:contain}' +
         'html[data-theme="dark"] .v419PosCart{background:#161A22;border-top-color:#2B313C}' +
         '.v419CartEmpty{padding:8px 4px;text-align:center;font-size:11.5px;font-weight:800;color:#8B95A1}' +
         '.v419Line{padding:5px 2px;border-bottom:1px dashed #E5E8EB}' +
         'html[data-theme="dark"] .v419Line{border-bottom-color:#2B313C}' +
         '.v419LineTop{display:flex;align-items:baseline;gap:6px}' +
         '.v419LineTop b{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v419LineTop span{flex:none;font-size:12.5px;font-weight:900;color:#3182F6}' +
         '.v419LineBot{display:flex;align-items:center;gap:6px;margin-top:3px}' +
         '.v419Qty{display:inline-flex;align-items:center;border:1.5px solid #E3E8EE;border-radius:10px;overflow:hidden}' +
         '.v419Qty button{width:32px;height:30px;border:0;background:#F2F4F6;color:#111318;font-family:inherit;font-size:16px;font-weight:900;line-height:1;cursor:pointer;padding:0}' +
         '.v419Qty em{min-width:26px;text-align:center;font-style:normal;font-size:13px;font-weight:900}' +
         '.v419LineDel{margin-left:auto;min-height:30px;padding:0 10px;border-radius:9px;border:1.5px solid #E3E8EE;background:transparent;color:#8B95A1;font-family:inherit;font-size:11px;font-weight:800;cursor:pointer}' +
         'html[data-theme="dark"] .v419Qty button{background:#242933;color:#F2F4F8}' +
         '.v419CartWho{margin:5px 2px 0;font-size:11.5px;font-weight:800;color:#4E5968}' +
         '.v419CartWho b{font-weight:900;color:#111318}' +
         '.v419CartWho span{padding:1px 6px;border-radius:999px;background:#E8F3FF;color:#1B64DA;font-size:10px;font-weight:900}' +
         'html[data-theme="dark"] .v419CartWho{color:#B0B8C1}' +
         'html[data-theme="dark"] .v419CartWho b{color:#F2F4F8}' +
         '.v419CartNotes{display:flex;flex-wrap:wrap;gap:4px;margin:4px 2px 0}' +
         '.v419CartDisc{padding:2px 7px;border-radius:999px;background:#FEE2E2;color:#B91C1C;font-size:10.5px;font-weight:900}' +
         '.v419CartMemo{max-width:100%;padding:2px 7px;border-radius:999px;background:#F2F4F6;color:#4E5968;font-size:10.5px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v419PosActs{display:flex;gap:5px;margin:6px 0 0}' +
         '.v419PosActs button{flex:1 1 0;min-width:0;min-height:34px;border-radius:10px;border:1.5px solid #E3E8EE;background:#FFFFFF;color:#4E5968;font-family:inherit;font-size:11.5px;font-weight:800;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:0 4px}' +
         '.v419PosActs button.on{border-color:#3182F6;background:#E8F3FF;color:#1B64DA;font-weight:900}' +
         'html[data-theme="dark"] .v419PosActs button{background:#1C2028;border-color:#2B313C;color:#B0B8C1}' +
         'html[data-theme="dark"] .v419PosActs button.on{background:#172554;border-color:#3182F6;color:#93C5FD}' +
         '.v419CartPanel{display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin:6px 0 0;padding:6px 7px;border-radius:11px;border:1.5px solid #E3E8EE;background:#F7F8FA}' +
         'html[data-theme="dark"] .v419CartPanel{background:#1C2028;border-color:#2B313C}' +
         '.v419CartPanel input{flex:1 1 auto;min-width:0;min-height:34px;padding:0 9px;border-radius:9px;border:1.5px solid #E3E8EE;background:#FFFFFF;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800}' +
         'html[data-theme="dark"] .v419CartPanel input{background:#11151C;border-color:#2B313C}' +
         '.v419CartPanel button{min-height:34px;padding:0 10px;border-radius:9px;border:1.5px solid #E3E8EE;background:#FFFFFF;color:#4E5968;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '.v419CartPanel button.on{border-color:#3182F6;background:#3182F6;color:#FFFFFF}' +
         'html[data-theme="dark"] .v419CartPanel button{background:#242933;border-color:#2B313C;color:#B0B8C1}' +
         'html[data-theme="dark"] .v419CartPanel button.on{background:#3182F6;border-color:#3182F6;color:#FFFFFF}' +
         '.v419DiscRow{display:flex;flex:1 1 100%;gap:5px}' +
         '.v419DiscQuick{display:flex;flex:1 1 100%;gap:4px;flex-wrap:wrap}' +
         '.v419SplitLab{flex:1 1 auto;font-size:11.5px;font-weight:900;color:#4E5968}' +
         /* 맨 아래 메인 결제 버튼 */
         '.v419PayBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:50px;margin:7px 0 0;border-radius:14px;border:0;background:#3182F6;color:#FFFFFF;font-family:inherit;font-size:15px;font-weight:900;letter-spacing:-.2px;cursor:pointer;box-shadow:0 4px 12px rgba(49,130,246,.32)}' +
         '.v419PayBtn b{font-size:14px;font-weight:900;opacity:.92}' +
         '.v419PayBtn:active{transform:scale(.985)}' +
         '.v419PayBtn:disabled{background:#D1D6DB;color:#8B95A1;box-shadow:none;cursor:default}' +
         'html[data-theme="dark"] .v419PayBtn:disabled{background:#2B313C;color:#6B7684}' +
         /* 결제 수단 시트 */
         '.v419PaySheet{position:absolute;inset:0;z-index:100105;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.5);padding:10px}' +
         '.v419PaySheetCard{width:100%;border-radius:18px;background:#FFFFFF;color:#111318;padding:14px 12px 10px;box-shadow:0 16px 40px rgba(0,0,0,.35);display:flex;flex-direction:column;gap:8px}' +
         'html[data-theme="dark"] .v419PaySheetCard{background:#1C2028;color:#F2F4F8}' +
         '.v419PayTtl{font-size:14.5px;font-weight:900;text-align:center}' +
         '.v419PayAmt{text-align:center;font-size:19px;font-weight:900;color:#3182F6}' +
         '.v419PayMethods{display:flex;gap:6px}' +
         '.v419PayMethods button{flex:1 1 0;min-height:54px;border-radius:14px;border:1.5px solid #3182F6;background:#E8F3FF;color:#1B64DA;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
         '.v419PayMethods button:active{transform:scale(.97)}' +
         'html[data-theme="dark"] .v419PayMethods button{background:#172554;color:#93C5FD}' +
         '.v419PayCancel{min-height:40px;border-radius:12px;border:1.5px solid #E3E8EE;background:transparent;color:#6B7684;font-family:inherit;font-size:13px;font-weight:800;cursor:pointer}' +
         /* v420 긴급: QR 결제 대기 화면 (입금 확인 후에만 완료) */
         '.v419QrSheet{z-index:100070 !important}' +
         '.v419QrCard{gap:10px}' +
         '.v419QrAmt{font-size:30px;font-weight:900;letter-spacing:-1px;text-align:center;color:#191F28;line-height:1.1}' +
         'html[data-theme="dark"] .v419QrAmt{color:#F2F4F8}' +
         '.v419QrCount{text-align:center;font-size:11px;font-weight:800;color:#8B95A1}' +
         '.v419QrImg{display:block;width:220px;height:220px;max-width:78%;margin:2px auto;border-radius:14px;object-fit:contain;background:#fff;padding:6px;border:1.5px solid #E3E8EE;box-sizing:border-box}' +
         '.v419QrPh{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;width:200px;height:200px;max-width:76%;margin:2px auto;border-radius:16px;border:1.5px dashed #B0B8C1;background:#F9FAFB;color:#6B7684;text-align:center;padding:12px;box-sizing:border-box}' +
         'html[data-theme="dark"] .v419QrPh{background:#1C2028;border-color:#4B5563;color:#9CA3AF}' +
         '.v419QrIco{font-size:44px;line-height:1;color:#B0B8C1}' +
         '.v419QrPh b{font-size:11.5px;font-weight:900;line-height:1.4;word-break:keep-all}' +
         '.v419QrBtns{display:flex;gap:6px}' +
         '.v419QrBtns button{flex:1 1 0;min-height:48px;border-radius:13px;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;padding:0 6px}' +
         '.v419QrConfirm{border:1.5px solid #1B64DA;background:#3182F6;color:#FFFFFF}' +
         '.v419QrBtns .v419QrConfirm{border:1.5px solid #1B64DA;background:#3182F6;color:#FFFFFF}' +
         '.v419QrViewBtn{min-height:38px;border-radius:11px;border:1.5px solid #3182F6;background:#E8F3FF;color:#1B64DA;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v419QrSend{min-height:42px;border-radius:12px;border:1.5px solid #E3E8EE;background:transparent;color:#191F28;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] .v419QrSend{color:#F2F4F8}' +
         '.v419QrSend:disabled{opacity:.45;cursor:default}' +
         '.v419QrWrap[hidden]{display:none !important}' +
         '.v419CardNotice{padding:16px 10px;border-radius:13px;border:1.5px dashed #B0B8C1;background:#F9FAFB;text-align:center;font-size:14px;font-weight:900;color:#4E5968}' +
         'html[data-theme="dark"] .v419CardNotice{background:#1C2028;color:#D1D5DB}' +
         /* 예약 탭 */
         '.v419ResvHead{display:flex;align-items:baseline;gap:6px;margin:0 2px 6px}' +
         '.v419ResvHead b{font-size:13.5px;font-weight:900}' +
         '.v419ResvHead span{font-size:11px;font-weight:700;color:#8B95A1}' +
         '.v419ResvRow{padding:7px 9px;margin-bottom:6px;border-radius:12px;border:1.5px solid #E3E8EE;background:#F7F8FA}' +
         '.v419ResvRow.on{border-color:#3182F6;background:#E8F3FF;box-shadow:0 0 0 2px rgba(49,130,246,.18)}' +
         'html[data-theme="dark"] .v419ResvRow{background:#1C2028;border-color:#2B313C}' +
         '.v419ResvTop{display:flex;align-items:center;gap:6px}' +
         '.v419ResvTop b{font-size:13px;font-weight:900;white-space:nowrap}' +
         '.v419ResvName{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}' +
         '.v419ResvMid{margin:2px 0 5px;font-size:11.5px;font-weight:800;color:#4E5968}' +
         'html[data-theme="dark"] .v419ResvMid{color:#B0B8C1}' +
         '.v419ResvActs{display:flex;gap:5px}' +
         '.v419ResvActs button{flex:1 1 0;min-height:32px;padding:0 6px;border-radius:9px;border:1.5px solid #E3E8EE;background:#FFFFFF;color:#111318;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '.v419ResvActs .v419Add{border-color:#3182F6;background:#3182F6;color:#FFFFFF}' +
         'html[data-theme="dark"] .v419ResvActs button{background:#242933;border-color:#2B313C;color:#F2F4F8}' +
         'html[data-theme="dark"] .v419ResvActs .v419Add{background:#3182F6;border-color:#3182F6;color:#FFFFFF}' +
         '.v419SalesSub{margin:0 2px 6px;font-size:11.5px;font-weight:800;color:#6B7684}' +
         /* [메뉴 등록] 탭 — 메뉴판 관리 (품절 · 숨김 · 메뉴 추가) */
         '.v419MngHead{display:flex;align-items:center;justify-content:space-between;gap:6px;margin:0 2px 5px}' +
         '.v419MngHead b{font-size:13px;font-weight:900}' +
         '.v419MngAdd{min-height:34px;padding:0 12px;border-radius:10px;border:0;background:#3182F6;color:#FFFFFF;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
         '.v419MenuAdd{display:flex;flex-direction:column;gap:5px;margin:0 0 7px;padding:7px;border-radius:12px;border:1.5px solid #3182F6;background:#F4F9FF}' +
         'html[data-theme="dark"] .v419MenuAdd{background:#172033;border-color:#3182F6}' +
         '.v419MenuAdd input,.v419MenuAdd select{width:100%;min-height:38px;padding:0 10px;border-radius:10px;border:1.5px solid #E3E8EE;background:#FFFFFF;color:inherit;font-family:inherit;font-size:12.5px;font-weight:800}' +
         'html[data-theme="dark"] .v419MenuAdd input,html[data-theme="dark"] .v419MenuAdd select{background:#11151C;border-color:#2B313C}' +
         '.v419MenuAddSave{min-height:40px;border-radius:10px;border:1.5px solid #3182F6;background:#3182F6;color:#FFFFFF;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v419MngHint{margin:0 2px 6px;font-size:10.5px;font-weight:700;line-height:1.4;color:#8B95A1;word-break:keep-all}' +
         '.v419MngSec{display:flex;align-items:center;gap:6px;margin:6px 2px 4px}' +
         '.v419MngSec b{min-width:0;font-size:12px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v419MngSec span{flex:none;font-size:10.5px;font-weight:800;color:#8B95A1}' +
         '.v419MngSecAdd{flex:none;margin-left:auto;min-height:24px;padding:0 8px;border-radius:8px;border:1.5px solid #3182F6;background:#E8F3FF;color:#1B64DA;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '.v419MngSecAdd::before{content:"+";margin-right:3px;font-weight:900}' +
         'html[data-theme="dark"] .v419MngSecAdd{background:#172554;border-color:#3182F6;color:#93C5FD}' +
         '.v419MngRow{padding:6px 8px;margin-bottom:5px;border-radius:11px;border:1.5px solid #E3E8EE;background:#F7F8FA}' +
         '.v419MngRow.sold{background:#FFF1F1;border-color:#FCA5A5}' +
         '.v419MngRow.hid{opacity:.55}' +
         'html[data-theme="dark"] .v419MngRow{background:#1C2028;border-color:#2B313C}' +
         '.v419MngTop{display:flex;align-items:baseline;gap:6px}' +
         '.v419MngTop b{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v419MngTop span{flex:none;font-size:11.5px;font-weight:900;color:#3182F6}' +
         '.v419MngActs{display:flex;gap:5px;margin-top:5px}' +
         '.v419MngActs button{flex:1 1 0;min-height:30px;border-radius:9px;border:1.5px solid #E3E8EE;background:#FFFFFF;color:#4E5968;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap;padding:0 4px}' +
         '.v419MngActs button.on{border-color:#DC2626;background:#FEE2E2;color:#B91C1C}' +
         'html[data-theme="dark"] .v419MngActs button{background:#242933;border-color:#2B313C;color:#B0B8C1}' +
         'html[data-theme="dark"] .v419MngActs button.on{background:#4C1D1D;border-color:#DC2626;color:#FCA5A5}' +
         /* 매출 탭 합계 카드 · 예약/매출 공용 거래 행 · 워크인 시간대 행 · 영수증 모달 */
         '.v417PosSum{display:flex;gap:8px;margin-bottom:8px}' +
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
         'html[data-theme="dark"] #v417PosRcClose{background:#F5B301}' +
         /* v426 159: 전화·워크인 예약 등록 인원 −/+ 스텝 버튼 */
         '#v421ResvForm .v421PartyRow{display:flex;align-items:center;gap:4px;min-width:0}' +
         '#v421ResvForm .v421PartyRow input{flex:1 1 0;min-width:0;width:auto !important;text-align:center}' +
         '#v421ResvForm .v421PartyBtn{flex:none;width:34px;min-width:34px;min-height:34px;padding:0;border-radius:9px;border:1.5px solid #C7CDD6;background:#FFFFFF;color:#111318;font-family:inherit;font-size:16px;font-weight:900;line-height:1;cursor:pointer;box-sizing:border-box}' +
         'html[data-theme="dark"] #v421ResvForm .v421PartyBtn{background:#242933;border-color:#2B313C;color:#F2F4F8}';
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
     ③ 간편 POS — v419 토스 스타일 세로형 상용 UI (원준성 님 확정)
        · 상단 탭 [결제 | 예약 | 매출]
        · 카테고리 탭 [즐겨찾기 | 가게 섹션 자동 | 직접입력]
        · 상품 타일 2열 격자 — 이름 + 가격 + 품절 표시 · 톡톡 누르면 장바구니에 담김
        · 하단 장바구니 — [- 1 +] 수량 · 삭제 · 메모 · 할인 · 분할 결제
        · 맨 아래 [N] ○○ THB 결제 → 결제 수단 [현금 | 카드 | QR] → 완료 → 영수증(+손님 대화방에 보내기)
        · 거래 데이터 필드 유지: payMethod(cash|card|qr|onsite) · receiptNo · terminalRef · status
        · 확장 훅 window.jb417PosAdapter = { provider:'manual', connectTerminal, charge, printReceipt }
          — 지금은 수동(manual) stub. 실제 결제 API 키(가맹사 시크릿)는 절대 클라이언트에 넣지 않는다.
     ===================================================================== */
  var P = { open: false, ledger: {}, curKey: '', receiptKey: '', walkSeq: 0 };
  var LS_POS_FAV419 = 'jb419_pos_fav_v1';
  var C419 = { tab: 'pay', cat: '', menuAddOpen: false, menuEdit: '', menuDraftColor: '', qrOpen: false, cashOpen: false, cardOpen: false, qrShow: false, cart: null, payOpen: false, memoOpen: false, discOpen: false, splitOpen: false, sig: '', tipOpen: false, holdOpen: false, holds: null, secAddOpen: false, delAsk: '', resv: null, lastSec: '', menuAddSec: '' };
  var V419_PALETTE = ['#EF4444', '#F97316', '#F59E0B', '#EAB308', '#22C55E', '#14B8A6', '#3B82F6', '#8B5CF6', '#EC4899', '#64748B'];
  function v420LightColor(hex) { try { var h = String(hex || '').replace('#', ''); if (h.length !== 6) return false; var r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16); return (0.299 * r + 0.587 * g + 0.114 * b) > 170; } catch (e) { return false; } }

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
  function payMethodLab419(m) {
    m = String(m || '');
    if (m === 'cash') return '현금'; if (m === 'card') return '카드'; if (m === 'qr') return 'QR'; if (m === 'onsite') return '현장 결제';
    return m || '현금';
  }
  function bkName419(b) { return String((b && b.userCard && (b.userCard.name || b.userCard.nickname)) || (b && (b.userName || b.guestName)) || '손님'); }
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
      /* v419: 장바구니 결제로 추가 금액이 붙거나 할인을 바꾼 경우 paidTotal 우선 */
      var amt419 = (status === 'paid' && rec.paidTotal != null) ? Number(rec.paidTotal) : am.amt;
      out.push({
        key: 'b:' + bid, kind: 'booking', bookingId: bid, name: bkName419(b),
        time: String(b.time || ''), item: String(b.itemName || b.sectionName || ''), party: party418,
        amount: amt419, tip: Number(rec.tip) || 0, currency: am.cur, quote: !!am.quote,
        orig: orig418, discount: disc418 + ((rec.discount != null && rec.paidTotal != null) ? Math.max(0, Number(rec.discount) - disc418) : 0), unit: unit418, pct: (ds418 && ds418.show) ? (Math.round(Number(ds418.discountPct) || 0)) : 0,
        roomId: String(b.roomId || ''),
        payMethod: rec.payMethod || 'cash', receiptNo: rec.receiptNo || '', terminalRef: rec.terminalRef || '', status: status,
        items: rec.items || null, memo: rec.memo || String(b.memo || ''), split: Number(rec.split) || 0
      });
    }
    for (var j = 0; j < L.w.length; j++) {
      var w = L.w[j] || {}; if (!w.id) continue;
      var wItem = '워크인 현장 접수';
      if (w.items && w.items.length) { var wnm = []; for (var q = 0; q < w.items.length; q++) wnm.push(String(w.items[q].name || '') + '×' + (Number(w.items[q].qty) || 1)); if (wnm.length) wItem = wnm.join(' · '); }
      if (w.item) wItem = String(w.item);
      out.push({
        key: 'w:' + String(w.id), kind: 'walkin', bookingId: '', name: String(w.name || '현장 손님'),
        time: String(w.time || ''), item: wItem, party: Number(w.party) || 1,
        amount: Number(w.amount) || 0, tip: Number(w.tip) || 0, currency: String(w.currency || (out[0] && out[0].currency) || ''),
        quote: false, orig: (Number(w.sub) || Number(w.amount) || 0), discount: Number(w.discount) || 0,
        unit: Number(w.amount) || 0, pct: 0, roomId: '',
        payMethod: String(w.payMethod || 'onsite'), receiptNo: String(w.receiptNo || ''), terminalRef: String(w.terminalRef || ''), status: String(w.status || 'unpaid'),
        items: w.items || null, memo: String(w.memo || ''), split: Number(w.split) || 0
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
    for (var i = 0; i < L.w.length; i++) if (L.w[i] && L.w[i].time === time && !L.w[i].items) n += (Number(L.w[i].party) || 1);
    return n;
  }
  function posShopName() {
    /* v438 P0: 제목·메뉴·컨트롤이 같은 shopId 데이터만 보도록 단일 현재 가게 이름 우선 */
    try { if (typeof window.jb438CurrentShop === 'function') { var curH = window.jb438CurrentShop(); if (curH && curH.name) return String(curH.name); } } catch (eH) { }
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
  /* 현재 가게 객체 — 메뉴·코스·품목 자동 타일의 원천 */
  function posShopObj419() {
    /* v438 P0: 단일 현재 가게(shopId)를 최우선 — 1호점·3호점 교차 섞임 방지 */
    try { if (typeof window.jb438CurrentShop === 'function') { var curH = window.jb438CurrentShop(); if (curH && (curH.sections || curH.name || curH.shopId)) return curH; } } catch (eH) { }
    try { var u = window.jb406Ux && typeof window.jb406Ux.currentShop === 'function' ? window.jb406Ux.currentShop() : null; if (u && (u.sections || u.name)) return u; } catch (e0) { }
    try {
      var w = W389(); var s = w && w.state ? w.state().shop : null;
      if (s && (s.sections || s.name)) return s;
      if (s && s.shopId) {
        var j0 = J381(); var O0 = j0 && j0.owner && j0.owner.state ? j0.owner.state() : null; var arr0 = (O0 && O0.shops) || [];
        for (var i0 = 0; i0 < arr0.length; i0++) if (arr0[i0] && String(arr0[i0].shopId || '') === String(s.shopId)) return arr0[i0];
      }
    } catch (e1) { }
    try {
      var j = J381(); var O = j && j.owner && j.owner.state ? j.owner.state() : null;
      if (O) {
        var sid = String((O.shop && O.shop.shopId) || (O.form && (O.form.shopId || O.form._draftId)) || '');
        var arr = O.shops || [];
        for (var i = 0; i < arr.length; i++) if (arr[i] && sid && String(arr[i].shopId || arr[i]._draftId || '') === sid) return arr[i];
        if (O.shop && (O.shop.sections || O.shop.name)) return O.shop;
        if (O.form && (O.form.sections || O.form.name)) return O.form;
      }
    } catch (e2) { }
    return null;
  }
  function posSections419() {
    var sh = posShopObj419(); var out = []; var secs = (sh && sh.sections) || [];
    for (var i = 0; i < secs.length; i++) { var s = secs[i]; if (!s || s.enabled === false) continue; out.push(s); }
    return out;
  }
  function posCur419() {
    var sh = posShopObj419(); var cur = '';
    try { if (sh && sh.currency) cur = String(sh.currency); } catch (e0) { }
    var secs = (sh && sh.sections) || [];
    for (var i = 0; i < secs.length && !cur; i++) { var its = secs[i].items || []; for (var k = 0; k < its.length && !cur; k++) cur = String(its[k].currency || ''); }
    if (!cur) { try { var w = W389(); var bks = (w && w.bookings) || []; for (var b = 0; b < bks.length && !cur; b++) if (bks[b] && bks[b].currency) cur = String(bks[b].currency); } catch (e1) { } }
    if (!cur) cur = 'THB';
    return cur;
  }
  function itemEffPrice419(it) {
    var pr = Number(it && it.price) || 0; var sp = Number(it && it.salePrice) || 0;
    var dEn = !!(it && (it.discountEnabled === true || it.discountEnabled === 'true'));
    if (dEn && sp > 0 && sp < pr) return sp;
    if (dEn && Number(it.discountPct) > 0 && pr > 0) return Math.max(0, Math.round(pr * (100 - Number(it.discountPct)) / 100));
    return pr;
  }
  function itemSoldOut419(it) {
    if (!it) return false;
    if (it.soldOut === true || it.soldOut === 'true' || it.soldOut === 1 || it.soldOut === '1') return true;
    if (it.soldout === true || it.soldout === 'true') return true;
    if (it.isSoldOut === true) return true;
    if (it.stock != null && it.stock !== '' && Number(it.stock) <= 0) return true;
    return false;
  }
  /* ---------- 메뉴판 관리 (v419 [메뉴 등록] 탭) — 품절 · 메뉴 내리기(숨김) · [메뉴 추가]
     같은 가게 메뉴판 데이터(shops[].sections[].items[] · soldOut · hidden)를 그대로 쓴다 →
     추후 테이블 태블릿·주문 키오스크도 이 메뉴판을 함께 읽는다. ---------- */
  function posCatCur419() {
    var c = String(C419.cat || ''); var secs = posSections419();
    if (c === '__menu' || c === '__manual') return c;
    for (var i = 0; i < secs.length; i++) if (String(secs[i].id || ('sec' + i)) === c) return c;
    if (secs.length) return String(secs[0].id || 'sec0');
    return '__menu';
  }
  function menuAllSections419() {
    var sh = posShopObj419(); var out = []; var secs = (sh && sh.sections) || [];
    for (var i = 0; i < secs.length; i++) if (secs[i]) out.push(secs[i]);
    return out;
  }
  function itemHidden419(it) { return !!(it && (it.hidden === true || it.hidden === 'true' || it.visible === false)); }
  function menuFind419(secId, itemId) {
    var secs = menuAllSections419();
    for (var i = 0; i < secs.length; i++) {
      if (String(secs[i].id || ('sec' + i)) !== String(secId)) continue;
      var its = secs[i].items || [];
      for (var k = 0; k < its.length; k++) if (its[k] && String(its[k].id || its[k].name) === String(itemId)) return { sec: secs[i], item: its[k] };
    }
    return null;
  }
  function menuSaveLocal419() {
    try {
      var sh = posShopObj419(); if (!sh) return;
      var sid = String(sh.shopId || ''); var secs = sh.sections || [];
      var j = J381(); var O = j && j.owner && j.owner.state ? j.owner.state() : null;
      if (O) {
        if (O.form && String(O.form.shopId || O.form._draftId || '') === sid) { try { O.form.sections = JSON.parse(JSON.stringify(secs)); } catch (e0) { } }
        var arr = O.shops || []; for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].shopId || '') === sid && arr[i] !== sh) { try { arr[i].sections = JSON.parse(JSON.stringify(secs)); } catch (e1) { } }
        if (O.shop && O.shop !== sh && String(O.shop.shopId || '') === sid && O.shop.sections) { try { O.shop.sections = JSON.parse(JSON.stringify(secs)); } catch (e2) { } }
      }
      var w = W389(); var ws = w && w.shop ? w.shop : null;
      if (ws && ws !== sh && String(ws.shopId || '') === sid && ws.sections) { try { ws.sections = JSON.parse(JSON.stringify(secs)); } catch (e3) { } }
    } catch (e) { }
  }
  function menuPersist419() {
    try {
      menuSaveLocal419();
      var sh = posShopObj419(); var sid = String((sh && sh.shopId) || '');
      var j = J381(); var a = j && j.api;
      if (!a || typeof a.ownerShopPatch !== 'function' || !sid) return false;
      a.ownerShopPatch({ shopId: sid, sections: (sh && sh.sections) || [] });
      return true;
    } catch (e) { return false; }
  }
  function menuToggleSoldOut419(secId, itemId) {
    var f = menuFind419(secId, itemId); if (!f) return false;
    f.item.soldOut = !(f.item.soldOut === true || f.item.soldOut === 'true');
    menuPersist419(); renderPos(true);
    try { toast(String(f.item.name || '메뉴') + (f.item.soldOut ? ' · 품절로 표시했어요' : ' · 품절을 풀었어요')); } catch (e0) { }
    return true;
  }
  function menuToggleHidden419(secId, itemId) {
    var f = menuFind419(secId, itemId); if (!f) return false;
    f.item.hidden = !(f.item.hidden === true || f.item.hidden === 'true');
    menuPersist419(); renderPos(true);
    try { toast(String(f.item.name || '메뉴') + (f.item.hidden ? ' · 메뉴판에서 내렸어요' : ' · 메뉴판에 다시 올렸어요')); } catch (e1) { }
    return true;
  }
  function menuAddOpen419() { C419.menuAddOpen = !C419.menuAddOpen; renderPos(true); return true; }
  function menuAddSave419() {
    var nmEl = el('v419MenuName'), prEl = el('v419MenuPrice'), secEl = el('v419MenuSec');
    var nm = nmEl ? String(nmEl.value || '').replace(/\s+/g, ' ').trim() : '';
    var pr = prEl ? Math.round(Number(prEl.value) || 0) : 0;
    var sid = secEl ? String(secEl.value || '') : '';
    if (!nm) { try { toast('메뉴 이름을 입력해 주세요'); } catch (e0) { } try { if (nmEl) nmEl.focus(); } catch (e0f) { } return false; }
    if (!(pr > 0)) { try { toast('가격을 입력해 주세요'); } catch (e1) { } try { if (prEl) prEl.focus(); } catch (e1f) { } return false; }
    var sh = posShopObj419(); if (!sh) return false;
    if (!sh.sections || Object.prototype.toString.call(sh.sections) !== '[object Array]') sh.sections = [];
    var sec = null;
    for (var i = 0; i < sh.sections.length; i++) if (String(sh.sections[i].id || ('sec' + i)) === sid) sec = sh.sections[i];
    if (!sec) { sec = { id: 'sec_' + Date.now().toString(36), name: '기본 메뉴', enabled: true, items: [] }; sh.sections.push(sec); }
    if (!sec.items || Object.prototype.toString.call(sec.items) !== '[object Array]') sec.items = [];
    P.walkSeq = (P.walkSeq || 0) + 1;
    var nid = 'itm_' + Date.now().toString(36) + P.walkSeq;
    sec.items.push({ id: nid, name: nm.slice(0, 40), durationMin: 0, price: pr, currency: posCur419(), quoteOnly: false, description: '', soldOut: false, hidden: false });
    C419.menuAddOpen = false;
    menuPersist419(); renderPos(true);
    try { toast('메뉴를 추가했어요 · ' + nm); } catch (e2) { }
    return true;
  }

  /* ---------- 장바구니 ---------- */
  function cartBlank419() { return { lines: [], memo: '', discount: 0, tip: 0, split: 0, bookingId: '', bookingKey: '', roomId: '', name: '', walkin: false }; }
  function cart419() { if (!C419.cart) C419.cart = cartBlank419(); return C419.cart; }
  function cartReset419() { C419.cart = cartBlank419(); C419.payOpen = false; C419.memoOpen = false; C419.discOpen = false; C419.splitOpen = false; }
  function cartQty419() { var c = cart419(), n = 0; for (var i = 0; i < c.lines.length; i++) n += Number(c.lines[i].qty) || 0; return n; }
  function cartSub419() { var c = cart419(), s = 0; for (var i = 0; i < c.lines.length; i++) s += (Number(c.lines[i].price) || 0) * (Number(c.lines[i].qty) || 0); return s; }
  function cartDisc419() { var c = cart419(); var d = Number(c.discount) || 0; var sub = cartSub419(); if (!(d > 0)) d = 0; if (d > sub) d = sub; return d; }
  function cartTip419() { var c = cart419(); var t = Number(c.tip) || 0; return t > 0 ? Math.round(t) : 0; }
  function cartTotal419() { var t = cartSub419() - cartDisc419() + cartTip419(); return t < 0 ? 0 : t; }
  /* v421 ⑤: 보류함 — 현재 장바구니를 임시 보관하고 다른 손님을 먼저 결제한 뒤 다시 불러온다 */
  var LS_HOLDS421 = 'jb421_pos_holds_v1';
  function holds421() {
    if (C419.holds === null) { try { var raw = localStorage.getItem(LS_HOLDS421); C419.holds = raw ? (JSON.parse(raw) || []) : []; } catch (e0) { C419.holds = []; } }
    if (Object.prototype.toString.call(C419.holds) !== '[object Array]') C419.holds = [];
    return C419.holds;
  }
  function holdsSave421() { try { localStorage.setItem(LS_HOLDS421, JSON.stringify(C419.holds || [])); } catch (e0) { } }
  function cartHold421() {
    var c = cart419(); var hs = holds421();
    if (!c.lines.length) { C419.holdOpen = !C419.holdOpen; renderPos(true); return C419.holdOpen; }
    var cp = null; try { cp = JSON.parse(JSON.stringify(c)); } catch (e0) { cp = { lines: c.lines.slice(), memo: c.memo, discount: c.discount, tip: c.tip, bookingId: c.bookingId, bookingKey: c.bookingKey, roomId: c.roomId, name: c.name, walkin: c.walkin }; }
    hs.unshift({ id: 'hold_' + Date.now().toString(36) + Math.floor(Math.random() * 90 + 10), at: Date.now(), cart: cp, name: String(c.name || (c.bookingId ? '예약 손님' : '손님')), qty: cartQty419(), total: cartTotal419(), cur: posCur419() });
    if (hs.length > 12) hs.length = 12;
    holdsSave421();
    C419.cart = cartBlank419(); C419.payOpen = false; C419.tipOpen = false; C419.discOpen = false; C419.memoOpen = false; C419.splitOpen = false;
    C419.holdOpen = true;
    renderPos(true);
    try { toast('보류함에 저장했어요 · ' + hs.length + '건'); } catch (e1) { }
    return true;
  }
  function holdRecall421(id) {
    var hs = holds421(); var hit = null, out = [];
    for (var i = 0; i < hs.length; i++) { if (hs[i] && String(hs[i].id) === String(id)) hit = hs[i]; else out.push(hs[i]); }
    if (!hit) return false;
    C419.holds = out; holdsSave421();
    var c = cartBlank419(); var src = hit.cart || {};
    c.lines = src.lines || []; c.memo = src.memo || ''; c.discount = Number(src.discount) || 0; c.tip = Number(src.tip) || 0; c.bookingId = src.bookingId || ''; c.bookingKey = src.bookingKey || ''; c.roomId = src.roomId || ''; c.name = src.name || ''; c.walkin = !!src.walkin;
    C419.cart = c; C419.tab = 'pay'; C419.holdOpen = false; C419.payOpen = false;
    renderPos(true);
    try { toast('보류함에서 불러왔어요 · ' + String(c.name || '손님')); } catch (e0) { }
    return true;
  }
  function holdDrop421(id) {
    var hs = holds421(); var out = [];
    for (var i = 0; i < hs.length; i++) if (hs[i] && String(hs[i].id) !== String(id)) out.push(hs[i]);
    C419.holds = out; holdsSave421(); renderPos(true); return true;
  }
  function cartAdd419(line) {
    var c = cart419();
    for (var i = 0; i < c.lines.length; i++) {
      if (c.lines[i].kind === line.kind && String(c.lines[i].id) === String(line.id) && Number(c.lines[i].price) === Number(line.price)) { c.lines[i].qty = (Number(c.lines[i].qty) || 0) + (Number(line.qty) || 1); return c.lines[i]; }
    }
    line.qty = Number(line.qty) || 1; c.lines.push(line); return line;
  }
  /* 예약 1건 → 장바구니 자동 세팅 (메뉴·수량·할인 반영 최종 결제 금액) */
  function cartFromBooking419(bid) {
    var b = null;
    try { var w = W389(); var arr = (w && w.bookings) || []; for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === String(bid)) { b = arr[i]; break; } } catch (e0) { }
    if (!b) return false;
    var am = bookingAmount(b); var party = Math.max(1, Number(b.partySize) || 1);
    var total = Number(am.amt) || 0;
    var ds = null; try { var j = J381(); if (j && j.util && typeof j.util.discSnap === 'function') ds = j.util.discSnap(b); } catch (e1) { }
    var unit = 0, disc = 0;
    /* 할인 스냅샷(원가 → 할인가)이 있으면 원가 단가로 담고 차액을 할인으로 표시 · 없으면 합계를 인원수로 나눠 단가로 */
    if (ds && ds.show && Number(ds.origTotal) > total && Number(b.originalPrice) > 0) { unit = Number(b.originalPrice); disc = Number(ds.origTotal) - total; }
    else if (total > 0) { unit = Math.round(total / party); disc = Math.max(0, unit * party - total); }
    else { unit = Number(b.unitPrice) || 0; disc = 0; }
    var c = cartBlank419();
    c.bookingId = String(b.bookingId); c.bookingKey = 'b:' + String(b.bookingId); c.roomId = String(b.roomId || ''); c.name = bkName419(b);
    c.lines.push({ kind: 'booking', id: String(b.bookingId), name: String(b.itemName || b.sectionName || '예약'), price: unit, qty: party, sectionId: String(b.sectionId || '') });
    c.discount = disc;
    if (b.memo) c.memo = String(b.memo).slice(0, 80);
    C419.cart = c; C419.tab = 'pay'; C419.payOpen = false; C419.memoOpen = false; C419.discOpen = false; C419.splitOpen = false;
    if (C419.cat && C419.cat !== '__menu' && C419.cat !== '__manual') {
      var secs = posSections419(); var ok = false; for (var s = 0; s < secs.length; s++) if (String(secs[s].id || ('sec' + s)) === String(C419.cat)) ok = true;
      if (!ok) C419.cat = '';
    }
    return true;
  }
  function cartFromTx419(t) {
    if (!t) return false;
    if (t.kind === 'booking') return cartFromBooking419(t.bookingId);
    var c = cartBlank419();
    c.name = String(t.name || '현장 손님');
    c.lines.push({ kind: 'item', id: 'w_' + String(t.key || ''), name: String(t.item || '워크인 현장 접수'), price: Number(t.amount) || 0, qty: Math.max(1, Number(t.party) || 1) });
    C419.cart = c; C419.tab = 'pay'; C419.payOpen = false; C419.memoOpen = false; C419.discOpen = false; C419.splitOpen = false;
    return true;
  }

  /* ---------- 탭 · 카테고리 · 타일 ---------- */
  function posTabs419Html() {
    var t = C419.tab;
    function b(id, lab, key) { return '<button type="button" class="v419PosTab' + (t === key ? ' on' : '') + '" id="' + id + '" data-v419-postab="' + key + '" role="tab" aria-selected="' + (t === key ? 'true' : 'false') + '">' + lab + '</button>'; }
    return '<div class="v419PosTabs" id="v419PosTabs" role="tablist" aria-label="간편 POS 탭">' + b('v419PosTabPay', '결제', 'pay') + b('v419PosTabResv', '예약', 'resv') + b('v419PosTabSales', '매출', 'sales') + '</div>';
  }
  function posCats419Html() {
    var secs = posSections419(); var cur = posCatCur419();
    var h = '<div class="v419PosCats v421PosCats" id="v419PosCats" role="tablist" aria-label="메뉴 카테고리">';
    function c(key, lab, extra) { return '<button type="button" class="v419Cat' + (cur === key ? ' on' : '') + '" data-v419-cat="' + esc(key) + '" role="tab" aria-selected="' + (cur === key ? 'true' : 'false') + '"' + (extra || '') + '>' + esc(lab) + '</button>'; }
    /* v421 ⑥ 최종 순서: 섹션들 | [직접입력] | [+] | [메뉴 등록](오른쪽 끝 margin-left:auto 고정) */
    for (var i = 0; i < secs.length; i++) h += c(String(secs[i].id || ('sec' + i)), String(secs[i].name || ('메뉴 ' + (i + 1))));
    h += c('__manual', '직접입력');
    h += '<button type="button" class="v419Cat v421CatAdd" id="v421SecAddBtn" data-v421-sec-add="1" aria-label="새 섹션 추가" title="새 섹션 추가">+</button>';
    h += c('__menu', '메뉴 등록', ' id="v421CatMenu" style="margin-left:auto;flex:none"');
    return h + '</div>';
  }
  /* v421 ⑥: [+] 새 섹션 추가 폼 → PATCH /owner/shop 경유 HoneyWay 메인 가게 화면에 즉시 반영 */
  function posSecAddHtml421() {
    if (!C419.secAddOpen) return '';
    return '<div class="v421SecAdd" id="v421SecAdd"><input type="text" id="v421SecName" maxlength="30" placeholder="새 섹션 이름 (예: 추가 메뉴 · 패키지)" aria-label="새 섹션 이름">' +
      '<button type="button" class="v421SecAddGo" id="v421SecAddGo" data-v421-sec-save="1">섹션 추가</button>' +
      '<button type="button" class="v421SecAddCancel" data-v421-sec-cancel="1">취소</button></div>';
  }
  function secAddSave421() {
    var inp = el('v421SecName'); var nm = inp ? String(inp.value || '').replace(/\s+/g, ' ').trim().slice(0, 30) : '';
    if (!nm) { try { toast('새 섹션 이름을 입력해 주세요'); } catch (e0) { } try { if (inp) inp.focus(); } catch (e0f) { } return false; }
    var sh = posShopObj419(); if (!sh) return false;
    if (!sh.sections || Object.prototype.toString.call(sh.sections) !== '[object Array]') sh.sections = [];
    for (var i = 0; i < sh.sections.length; i++) if (String(sh.sections[i].name || '') === nm) { try { toast('이미 같은 이름의 섹션이 있어요'); } catch (e1) { } return false; }
    P.walkSeq = (P.walkSeq || 0) + 1;
    var nid = 'sec_' + Date.now().toString(36) + P.walkSeq;
    sh.sections.push({ id: nid, name: nm, enabled: true, items: [] });
    C419.secAddOpen = false; C419.cat = nid; C419.lastSec = nid;
    menuPersist419(); renderPos(true);
    try { toast('새 섹션을 추가했어요 · ' + nm); } catch (e2) { }
    return true;
  }
  /* v421 ⑥: [삭제] → 확인창 한 번 더 "○○ 메뉴를 정말 삭제할까요?" → 확인 시 PATCH /owner/shop 영구 삭제 */
  function menuDelAsk421(sid, iid) {
    var f = menuFind419(sid, iid); if (!f) return false;
    C419.delAsk = String(sid) + '|' + String(iid); renderPos(true);
    return true;
  }
  function menuDelOk421() {
    var pv = String(C419.delAsk || '').split('|'); if (!pv[0] || !pv[1]) { C419.delAsk = ''; renderPos(true); return false; }
    var f = menuFind419(pv[0], pv[1]); C419.delAsk = '';
    if (!f) { renderPos(true); return false; }
    var nm = String(f.item.name || '메뉴');
    var its = f.sec.items || [], out = [];
    for (var i = 0; i < its.length; i++) if (its[i] !== f.item) out.push(its[i]);
    f.sec.items = out;
    if (String(C419.menuEdit || '').indexOf(pv[0] + '|' + pv[1]) === 0) C419.menuEdit = '';
    menuPersist419(); renderPos(true);
    try { toast(nm + ' 메뉴를 삭제했어요'); } catch (e0) { }
    return true;
  }
  function posDelConfirm421Html() {
    if (!C419.delAsk) return '';
    var pv = String(C419.delAsk).split('|'); var f = menuFind419(pv[0], pv[1]); if (!f) return '';
    var nm = String(f.item.name || '메뉴');
    return '<div class="v421DelOverlay" id="v421DelConfirm" role="dialog" aria-modal="true" aria-label="메뉴 삭제 확인"><div class="v421DelCard">' +
      '<b class="v421DelTtl" id="v421DelTxt">' + esc(nm) + ' 메뉴를 정말 삭제할까요?</b>' +
      '<p class="v421DelSub">삭제하면 HoneyWay 고객 화면과 메뉴판에서 영구히 사라져요</p>' +
      '<div class="v421DelBtns"><button type="button" class="v421DelCancel" id="v421DelCancel" data-v421-del-cancel="1">취소</button>' +
      '<button type="button" class="v421DelOk" id="v421DelOk" data-v421-del-ok="1">삭제</button></div></div></div>';
  }
  function posMenuMng419Html() {
    var secs = menuAllSections419(); var h = ''; var cur = posCur419();
    h += '<div class="v419MngHead"><b>메뉴판 관리</b><button type="button" id="v419MenuAddBtn" class="v419MngAdd" data-v419-menu-add="1">메뉴 추가</button></div>';
    if (C419.menuAddOpen) h += menuFormHtml419(false);
    if (C419.menuEdit) {
      var pe = String(C419.menuEdit).split('|'); var fe = menuFind419(pe[0], pe[1]);
      if (fe) h += menuFormHtml419(true, fe.sec, fe.item);
    }
    h += '<div class="v419MngHint">품절 · 메뉴 내리기(숨김)는 누르면 바로 반영돼요 · [삭제]는 확인창 한 번 더 거쳐 HoneyWay 고객 화면에서도 영구 삭제돼요</div>';
    for (var i = 0; i < secs.length; i++) {
      var sec = secs[i]; var its = sec.items || [];
      var hsid = String(sec.id || ('sec' + i));
      h += '<div class="v419MngSec"><b>' + esc(String(sec.name || ('메뉴 ' + (i + 1)))) + '</b><span>' + its.length + '개</span><button type="button" class="v419MngSecAdd" data-v419-menu-add-sec="' + esc(hsid) + '" aria-label="메뉴 추가">메뉴 추가</button></div>';
      if (!its.length) h += '<div class="v419GridHint">이 카테고리에 메뉴가 없어요</div>';
      for (var k = 0; k < its.length; k++) {
        var it = its[k]; if (!it) continue; var sid = String(sec.id || ('sec' + i)); var iid = String(it.id || it.name);
        var sold = (it.soldOut === true || it.soldOut === 'true'); var hid = itemHidden419(it);
        var showC = !(it.showCustomer === false || it.showCustomer === 'false');
        h += '<div class="v419MngRow' + (hid ? ' hid' : '') + (sold ? ' sold' : '') + '" data-v419-mng="' + esc(sid + '|' + iid) + '">' +
          '<div class="v419MngTop"><b>' + esc(String(it.name || '메뉴')) + '</b><span>' + (it.quoteOnly ? '상담 후 견적' : esc(moneyStr(itemEffPrice419(it), String(it.currency || cur)))) + '</span></div>' +
          '<div class="v419MngActs">' +
          '<button type="button" class="' + (sold ? 'on' : '') + '" data-v419-soldout="' + esc(sid + '|' + iid) + '">' + (sold ? '품절 해제' : '품절') + '</button>' +
          '<button type="button" class="' + (hid ? 'on' : '') + '" data-v419-hide="' + esc(sid + '|' + iid) + '">' + (hid ? '다시 올리기' : '메뉴 내리기(숨김)') + '</button>' +
          '<button type="button" class="v419MngEdit" data-v419-edit="' + esc(sid + '|' + iid) + '">편집</button>' +
          '<button type="button" class="v421MngDel" data-v419-delitem="' + esc(sid + '|' + iid) + '" aria-label="' + esc(String(it.name || '메뉴')) + ' 메뉴 삭제">삭제</button>' +
          '</div>' +
          '<div class="v419MngMeta" style="font-size:10px;font-weight:800;color:#8B95A1;margin-top:3px">' + (showC ? '고객 채널 노출 ON' : '고객 채널 노출 OFF (POS 현장 전용)') + ((it.tileColor) ? (' · 타일 ' + esc(String(it.tileColor))) : '') + ((Number(it.durationMin) > 0) ? (' · ' + esc(String(it.durationMin)) + '분') : '') + ((it.imageUrl) ? ' · 사진' : '') + '</div>' +
          '</div>';
      }
    }
    if (!secs.length) h += '<div class="v419GridHint" id="v419NoMenu">가게에 등록된 메뉴가 없어요 · [메뉴 추가]로 메뉴판을 만들어 보세요</div>';
    return h;
  }
  /* v420 메뉴 추가/편집 고급 옵션 — soldOut · hidden · tileColor(10색) · showCustomer · imageUrl · durationMin */
  function imgUrlOk419(u) {
    u = String(u == null ? '' : u).trim();
    if (!u) return true;
    if (u.length > 500) return false;
    if (/[\s"'<>\\]/.test(u)) return false;
    if (/^https:\/\/[^\s]+$/i.test(u)) return true;
    if (/^\/media\/shops\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+\.(webp|jpg|jpeg|png|gif)$/i.test(u)) return true;
    if (/^\/[A-Za-z0-9_\-.\/]+$/.test(u) && u.charAt(1) !== '/') return true;
    return false;
  }
  function normColor419(c) {
    c = String(c == null ? '' : c).trim().toUpperCase();
    if (!c) return '';
    return /^#[0-9A-F]{6}$/.test(c) ? c : null;
  }
  function menuFormHtml419(isEdit, sec0, it0) {
    var secs = menuAllSections419();
    var sid0 = isEdit && sec0 ? String(sec0.id || '') : '';
    if (!isEdit) {
      var wantSec = String(C419.menuAddSec || C419.lastSec || '');
      for (var w0 = 0; w0 < secs.length; w0++) { if (String(secs[w0].id || ('sec' + w0)) === wantSec) { sid0 = wantSec; break; } }
      if (!sid0 && secs.length) sid0 = String(secs[0].id || 'sec0');
    }
    var its = it0 || {};
    var color = isEdit ? String(its.tileColor || '').toUpperCase() : String(C419.menuDraftColor || '');
    var opts = '';
    for (var s0 = 0; s0 < secs.length; s0++) { var sid1 = String(secs[s0].id || ('sec' + s0)); opts += '<option value="' + esc(sid1) + '"' + (sid1 === sid0 ? ' selected' : '') + '>' + esc(String(secs[s0].name || ('메뉴 ' + (s0 + 1)))) + '</option>'; }
    var h = '<div class="v419MenuAdd" id="' + (isEdit ? 'v419MenuEdit' : 'v419MenuAdd') + '" data-v420-menu-form="' + (isEdit ? 'edit' : 'add') + '">' +
      '<input type="text" id="v419MenuName" maxlength="40" placeholder="메뉴 이름 (예: 추가 마사지 30분)" aria-label="메뉴 이름" value="' + esc(isEdit ? String(its.name || '') : '') + '">' +
      '<input type="number" id="v419MenuPrice" inputmode="numeric" min="0" step="1" placeholder="가격 (예: 400)" aria-label="가격" value="' + esc(isEdit && Number(its.price) > 0 ? String(its.price) : '') + '">' +
      (opts ? ('<select id="v419MenuSec" aria-label="카테고리">' + opts + '</select>') : '') +
      '<input type="number" id="v419MenuDur" inputmode="numeric" min="0" step="5" placeholder="소요 시간 (분 · 예: 60)" aria-label="소요 시간" value="' + esc(isEdit && Number(its.durationMin) > 0 ? String(its.durationMin) : '') + '">' +
      '<div class="v419PalRow" id="v419PalRow" role="group" aria-label="타일 색상 10색">' +
      '<button type="button" class="v419PalNone' + (!color ? ' on' : '') + '" data-v419-mcolor="" aria-label="색상 없음">없음</button>' +
      (function () { var p = ''; for (var i = 0; i < V419_PALETTE.length; i++) { var c = V419_PALETTE[i]; p += '<button type="button" class="v419PalBtn' + (color === c ? ' on' : '') + '" data-v419-mcolor="' + c + '" style="background:' + c + '" aria-label="타일 색상 ' + c + '"></button>'; } return p; })() +
      '<input type="hidden" id="v419MenuColor" value="' + esc(color) + '"></div>' +
      '<input type="text" id="v419MenuImg" maxlength="500" placeholder="이미지 URL (https:// · /media/shops/… · /상대경로)" aria-label="이미지 URL" value="' + esc(isEdit ? String(its.imageUrl || '') : '') + '">' +
      '<label class="v419MenuChk"><input type="checkbox" id="v419MenuShowCust"' + ((isEdit && (its.showCustomer === false || its.showCustomer === 'false')) ? '' : ' checked') + '><span>고객 채널 노출 (ON = HoneyWay 예약 노출 · OFF = POS 현장 전용)</span></label>' +
      '<label class="v419MenuChk"><input type="checkbox" id="v419MenuSoldOut"' + ((isEdit && (its.soldOut === true || its.soldOut === 'true')) ? ' checked' : '') + '><span>품절</span></label>' +
      '<label class="v419MenuChk"><input type="checkbox" id="v419MenuHidden"' + ((isEdit && (its.hidden === true || its.hidden === 'true')) ? ' checked' : '') + '><span>메뉴 내리기(숨김)</span></label>' +
      '<button type="button" class="v419MenuAddSave" data-' + (isEdit ? 'v419-menu-edit-save="1"' : 'v419-menu-save="1"') + '>' + (isEdit ? '메뉴 저장' : '메뉴 추가') + '</button>' +
      (isEdit ? '<button type="button" class="v419MenuAddSave" data-v419-menu-edit-cancel="1" style="background:#FFFFFF;color:#4E5968;border-color:#C7CDD6">취소</button>' : '') +
      '</div>';
    return h;
  }
  function menuAddOpen419(secId) {
    var sid = String(secId || '');
    if (sid) { C419.menuAddOpen = true; C419.menuAddSec = sid; }
    else { C419.menuAddOpen = !C419.menuAddOpen; if (C419.menuAddOpen) C419.menuAddSec = String(C419.lastSec || ''); }
    if (C419.menuAddOpen) { C419.menuEdit = ''; C419.menuDraftColor = ''; }
    renderPos(true); return true;
  }
  function menuOpenEdit419(sid, iid) { C419.menuEdit = String(sid || '') + '|' + String(iid || ''); C419.menuAddOpen = false; renderPos(true); return true; }
  function menuEditCancel419() { C419.menuEdit = ''; renderPos(true); return true; }
  function menuReadForm419() {
    var nmEl = el('v419MenuName'), prEl = el('v419MenuPrice'), secEl = el('v419MenuSec'), durEl = el('v419MenuDur'), colEl = el('v419MenuColor'), imgEl = el('v419MenuImg'), scEl = el('v419MenuShowCust'), soEl = el('v419MenuSoldOut'), hiEl = el('v419MenuHidden');
    return {
      nmEl: nmEl, prEl: prEl,
      nm: nmEl ? String(nmEl.value || '').replace(/\s+/g, ' ').trim() : '',
      pr: prEl ? Math.round(Number(prEl.value) || 0) : 0,
      sid: secEl ? String(secEl.value || '') : '',
      dur: durEl ? Math.max(0, Math.round(Number(durEl.value) || 0)) : 0,
      color: normColor419(colEl ? colEl.value : ''),
      img: imgEl ? String(imgEl.value || '').trim() : '',
      show: scEl ? !!scEl.checked : true,
      sold: soEl ? !!soEl.checked : false,
      hid: hiEl ? !!hiEl.checked : false
    };
  }
  function menuWriteFields419(item, f) {
    item.name = f.nm.slice(0, 40); item.price = f.pr; item.durationMin = f.dur;
    item.tileColor = (f.color == null ? '' : f.color);
    item.showCustomer = (f.show !== false);
    item.imageUrl = (imgUrlOk419(f.img) ? f.img : '');
    item.soldOut = !!f.sold; item.hidden = !!f.hid;
    return item;
  }
  function menuAddSave419() {
    var f = menuReadForm419();
    if (!f.nm) { try { toast('메뉴 이름을 입력해 주세요'); } catch (e0) { } try { if (f.nmEl) f.nmEl.focus(); } catch (e0f) { } return false; }
    if (!(f.pr > 0)) { try { toast('가격을 입력해 주세요'); } catch (e1) { } try { if (f.prEl) f.prEl.focus(); } catch (e1f) { } return false; }
    if (f.color == null) { try { toast('타일 색상은 #RRGGBB 6자리 만 쓸 수 있어요'); } catch (e2) { } return false; }
    if (!imgUrlOk419(f.img)) { try { toast('이미지 주소는 https:// · /media/shops/… · /상대경로 만 넣을 수 있어요'); } catch (e3) { } try { if (el('v419MenuImg')) el('v419MenuImg').focus(); } catch (e3f) { } return false; }
    var sh = posShopObj419(); if (!sh) return false;
    if (!sh.sections || Object.prototype.toString.call(sh.sections) !== '[object Array]') sh.sections = [];
    var sec = null;
    for (var i = 0; i < sh.sections.length; i++) if (String(sh.sections[i].id || ('sec' + i)) === f.sid) sec = sh.sections[i];
    if (!sec) { sec = { id: 'sec_' + Date.now().toString(36), name: '기본 메뉴', enabled: true, items: [] }; sh.sections.push(sec); }
    if (!sec.items || Object.prototype.toString.call(sec.items) !== '[object Array]') sec.items = [];
    P.walkSeq = (P.walkSeq || 0) + 1;
    var nid = 'itm_' + Date.now().toString(36) + P.walkSeq;
    var item = menuWriteFields419({ id: nid, name: f.nm, price: f.pr, currency: posCur419(), quoteOnly: false, description: '', soldOut: f.sold, hidden: f.hid, tileColor: f.color, showCustomer: f.show, imageUrl: imgUrlOk419(f.img) ? f.img : '', durationMin: f.dur }, f);
    sec.items.push(item);
    C419.lastSec = String(f.sid || ''); C419.menuAddSec = String(f.sid || '');
    C419.menuAddOpen = false; C419.menuDraftColor = '';
    menuPersist419(); renderPos(true);
    try { toast('메뉴를 추가했어요 · ' + f.nm); } catch (e4) { }
    return true;
  }
  function menuEditSave419() {
    var pe = String(C419.menuEdit || '').split('|'); var found = menuFind419(pe[0], pe[1]); if (!found) { C419.menuEdit = ''; renderPos(true); return false; }
    var f = menuReadForm419();
    if (!f.nm) { try { toast('메뉴 이름을 입력해 주세요'); } catch (e0) { } return false; }
    if (!(f.pr > 0)) { try { toast('가격을 입력해 주세요'); } catch (e1) { } return false; }
    if (f.color == null) { try { toast('타일 색상은 #RRGGBB 6자리 만 쓸 수 있어요'); } catch (e2) { } return false; }
    if (!imgUrlOk419(f.img)) { try { toast('이미지 주소는 https:// · /media/shops/… · /상대경로 만 넣을 수 있어요'); } catch (e3) { } return false; }
    menuWriteFields419(found.item, f);
    found.item.currency = String(found.item.currency || posCur419());
    if (f.sid && String(found.sec.id || '') !== f.sid) {
      var sh = posShopObj419(); var target = null; var secs = (sh && sh.sections) || [];
      for (var i = 0; i < secs.length; i++) if (String(secs[i].id || ('sec' + i)) === f.sid) target = secs[i];
      if (target && target !== found.sec) {
        var src = found.sec.items || [], ni = [];
        for (var k = 0; k < src.length; k++) if (src[k] !== found.item) ni.push(src[k]);
        found.sec.items = ni; if (!target.items) target.items = []; target.items.push(found.item);
      }
    }
    C419.menuEdit = '';
    menuPersist419(); renderPos(true);
    try { toast('메뉴를 저장했어요 · ' + f.nm); } catch (e4) { }
    return true;
  }

  function posTiles419Html() {
    var secs = posSections419(); var cur = posCatCur419(); var curc = posCur419();
    var h = posSecAddHtml421();
    if (cur === '__menu') return h + posMenuMng419Html();
    if (cur === '__manual') {
      return '<div class="v419Manual" id="v419Manual">' +
        '<input type="text" id="v419ManualName" maxlength="40" placeholder="품목 이름 (예: 추가 마사지 30분)" aria-label="품목 이름">' +
        '<input type="number" id="v419ManualAmt" inputmode="numeric" min="0" step="1" placeholder="금액" aria-label="금액">' +
        '<button type="button" class="v419ManualAdd" data-v419-manual-add="1">장바구니에 담기</button></div>';
    }
    var list = [];
    for (var s = 0; s < secs.length; s++) {
      if (String(secs[s].id || ('sec' + s)) !== cur) continue;
      var its2 = secs[s].items || [];
      for (var k2 = 0; k2 < its2.length; k2++) if (its2[k2] && !itemHidden419(its2[k2])) list.push({ it: its2[k2], sec: secs[s] });
    }
    var shown = 0;
    h += '<div class="v419PosGrid" id="v419PosGrid">';
    for (var j = 0; j < list.length; j++) {
      var itm = list[j].it, sc = list[j].sec || {}; var sold = itemSoldOut419(itm);
      var nm = String(itm.name || '메뉴'); var iid = String(itm.id || nm);
      var tc = String(itm.tileColor || '').toUpperCase(); if (!/^#[0-9A-F]{6}$/.test(tc)) tc = '';
      var imgu = String(itm.imageUrl || '');
      var stStyle = tc ? (' style="background:' + tc + ';border-color:' + tc + ';color:' + (v420LightColor(tc) ? '#111318' : '#FFFFFF') + '"') : '';
      h += '<button type="button" class="v419Tile' + (sold ? ' out' : '') + (tc ? ' v420Colored' : '') + (tc && v420LightColor(tc) ? ' v420Light' : '') + '" data-v419-tile="' + esc(iid) + '" data-v419-sec="' + esc(String(sc.id || '')) + '" data-v420-color="' + esc(tc) + '"' + stStyle + (sold ? ' disabled aria-disabled="true"' : '') + '>' +
        (imgu ? '<img class="v420TileImg" src="' + esc(imgu) + '" alt="" loading="lazy">' : '') +
        '<b>' + esc(nm) + '</b>' +
        '<span>' + (itm.quoteOnly ? '상담 후 견적' : esc(moneyStr(itemEffPrice419(itm), String(itm.currency || curc)))) + '</span>' +
        (sold ? '<em class="v419SoldOut">품절</em>' : '') + '</button>';
      shown++;
    }
    h += '</div>';
    if (!shown) h += '<div class="v419GridHint" id="v419CatEmpty">이 카테고리에 판매할 메뉴가 없어요 · [메뉴 등록]에서 품절·숨김을 풀거나 [메뉴 추가]</div>';
    if (!secs.length) h += '<div class="v419GridHint" id="v419NoMenu">가게에 등록된 메뉴가 없어요 · [메뉴 등록]의 [메뉴 추가]로 만들어 보세요</div>';
    return h;
  }
  function posCart419Html() {
    var c = cart419(); var cur = posCur419(); var n = cartQty419(); var disc = cartDisc419(); var tot = cartTotal419();
    var h = '<div class="v419PosCart" id="v419PosCart">';
    if (!c.lines.length) h += '<div class="v419CartEmpty" id="v419CartEmpty">손님을 고르거나 메뉴를 눌러 담으세요</div>';
    else {
      h += '<div class="v419Lines" id="v419Lines">';
      for (var i = 0; i < c.lines.length; i++) {
        var L = c.lines[i]; var amt = (Number(L.price) || 0) * (Number(L.qty) || 0);
        h += '<div class="v419Line" data-v419-line="' + i + '">' +
          '<div class="v419LineTop"><b>' + esc(L.name) + '</b><span>' + esc(moneyStr(amt, cur)) + '</span></div>' +
          '<div class="v419LineBot"><span class="v419Qty">' +
          '<button type="button" data-v419-q="-1" data-v419-qi="' + i + '" aria-label="수량 빼기">−</button><em id="v419Qty' + i + '">' + esc(String(L.qty)) + '</em><button type="button" data-v419-q="1" data-v419-qi="' + i + '" aria-label="수량 더하기">+</button></span>' +
          '<button type="button" class="v419LineDel" data-v419-del="' + i + '">삭제</button></div></div>';
      }
      h += '</div>';
    }
    if (c.walkin) h += '<div class="v419CartWho" id="v419CartWho" data-v420-walkin="1"><b>워크인 손님</b> <span>워크인 모드</span> · 메뉴를 눌러 담으세요</div>';
    else if (c.bookingId || c.name) h += '<div class="v419CartWho" id="v419CartWho">' + (c.bookingId ? '예약 손님 · ' : '손님 · ') + '<b>' + esc(c.name || '현장 손님') + '</b>' + (c.bookingId ? ' <span>예약 연동</span>' : '') + '</div>';
    if (disc > 0 || c.memo) h += '<div class="v419CartNotes">' + (disc > 0 ? '<span class="v419CartDisc" id="v419CartDiscTag">할인 -' + esc(moneyStr(disc, cur)) + '</span>' : '') + (c.memo ? '<span class="v419CartMemo">메모 · ' + esc(c.memo) + '</span>' : '') + '</div>';
    /* v421 ⑤: 결제 버튼 위 1줄 4버튼 [리셋] | [팁] | [할인] | [보류] (분할 결제 제거 — 추후 [카드] 안 일시불·할부) */
    var tip421 = cartTip419(); var hn421 = holds421().length;
    h += '<div class="v419PosActs v421PosActs">' +
      '<button type="button" id="v419ActReset" class="' + (c.walkin ? 'on' : '') + '" data-v419-cartact="reset" aria-label=" 새 손님 · 워크인 모드">리셋</button>' +
      '<button type="button" id="v419ActTip" class="' + (C419.tipOpen || tip421 > 0 ? 'on' : '') + '" data-v419-cartact="tip">팁' + (tip421 > 0 ? (' +' + esc(moneyStr(tip421, cur))) : '') + '</button>' +
      '<button type="button" id="v419ActDisc" class="' + (C419.discOpen || disc > 0 ? 'on' : '') + '" data-v419-cartact="disc">할인</button>' +
      '<button type="button" id="v419ActHold" class="' + (C419.holdOpen || hn421 > 0 ? 'on' : '') + '" data-v419-cartact="hold">보류' + (hn421 > 0 ? '<em class="v421HoldBadge" id="v421HoldBadge">' + hn421 + '</em>' : '') + '</button>' +
      '</div>';
    if (C419.memoOpen) h += '<div class="v419CartPanel" id="v419MemoPanel"><input type="text" id="v419CartMemoInput" maxlength="80" placeholder="손님 메모 (예: 강도 약하게 · 알레르기)" value="' + esc(c.memo || '') + '" aria-label="손님 메모"></div>';
    if (C419.tipOpen) h += '<div class="v419CartPanel v421TipPanel" id="v421TipPanel">' +
      '<div class="v421TipQuick"><button type="button" data-v421-tip-add="50">+50</button><button type="button" data-v421-tip-add="100">+100</button>' +
      (tip421 > 0 ? '<button type="button" data-v421-tip-clear="1">팁 없음</button>' : '') + '</div>' +
      '<div class="v419DiscRow"><input type="number" id="v421TipAmt" inputmode="numeric" min="0" step="10" placeholder="팁 직접 입력" value="' + esc(String(tip421 || '')) + '" aria-label="팁 금액">' +
      '<button type="button" id="v421TipApply" data-v421-tip-set="1">적용</button></div>' +
      '<div class="v421TipNote">팁은 영수증 · 매출 기록에 함께 남아요' + (tip421 > 0 ? (' · 현재 +' + esc(moneyStr(tip421, cur))) : '') + '</div></div>';
    if (C419.holdOpen) h += '<div class="v419CartPanel v421HoldPanel" id="v421HoldPanel">' +
      '<div class="v421HoldHead"><b>보류함 ' + hn421 + '건</b><span>다른 손님 먼저 결제하고 다시 불러와요</span></div>' +
      (hn421 ? (function () { var hh = '', hs = holds421(); for (var hi = 0; hi < hs.length; hi++) { var ho = hs[hi] || {}; hh += '<div class="v421HoldRow" data-v421-hold-row="' + esc(String(ho.id || '')) + '"><span class="v421HoldTx"><b>' + esc(String(ho.name || '손님')) + '</b> · ' + esc(String(ho.qty || 0)) + '개 · ' + esc(moneyStr(ho.total || 0, ho.cur || cur)) + '</span>' +
        '<button type="button" class="v421HoldRecall" data-v421-hold-recall="' + esc(String(ho.id || '')) + '">불러오기</button>' +
        '<button type="button" class="v421HoldDel" data-v421-hold-del="' + esc(String(ho.id || '')) + '" aria-label="보류 삭제">삭제</button></div>'; } return hh; })() : '<div class="v421HoldEmpty" id="v421HoldEmpty">보류한 장바구니가 없어요 · 메뉴를 담고 [보류]를 누르면 여기에 보관돼요</div>') +
      '</div>';
    if (C419.discOpen) h += '<div class="v419CartPanel" id="v419DiscPanel">' +
      '<div class="v419DiscRow"><input type="number" id="v419CartDiscAmt" inputmode="numeric" min="0" step="1" placeholder="할인 금액" value="' + esc(String(disc || '')) + '" aria-label="할인 금액">' +
      '<button type="button" id="v419DiscApply" data-v419-disc-amt="1">적용</button></div>' +
      '<div class="v419DiscQuick"><button type="button" data-v419-disc-pct="10" id="v421Disc10">10%</button><button type="button" data-v419-disc-clear="1">할인 없음</button></div>'
      '<div class="v421TipNote">할인은 10% 프리셋 또는 금액 직접 입력</div></div>';
    if (C419.splitOpen) h += '<div class="v419CartPanel" id="v419SplitPanel"><span class="v419SplitLab">분할 결제</span>' +
      '<button type="button" class="' + (c.split === 2 ? 'on' : '') + '" data-v419-split="2">2회</button><button type="button" class="' + (c.split === 3 ? 'on' : '') + '" data-v419-split="3">3회</button><button type="button" class="' + (c.split === 4 ? 'on' : '') + '" data-v419-split="4">4회</button><button type="button" class="' + (!c.split ? 'on' : '') + '" data-v419-split="0">안 함</button></div>';
    var can = (c.lines.length > 0 && tot > 0);
    var lab = (c.lines.length && tot <= 0) ? '금액 입력' : moneyStr(tot, cur);
    h += '<button type="button" id="v419PosPay" class="v419PayBtn" data-v419-paybtn="1"' + (can ? '' : ' disabled aria-disabled="true"') + '><b>[' + n + ']</b> <span>' + esc(lab) + ' 결제</span></button>';
    h += '</div>';
    return h;
  }
  function posQrSheet419Html() {
    if (!C419.qrOpen) return '';
    var tot = cartTotal419(); var cur = posCur419(); var n = cartQty419(); var c = cart419();
    var room = String((c && c.roomId) || ''); var canSend = !!(c && c.bookingId && room);
    var qr = ''; try { var sh = posShopObj419(); if (sh) qr = String(sh.paymentQrUrl || sh.paymentQr || sh.qrImage || ''); } catch (e0) { }
    if (!qr) { try { var cg = window.jb420Ux && jb420Ux.cat ? jb420Ux.cat.get(String((posShopObj419() || {}).shopId || '')) : null; if (cg && cg.fields && cg.fields.paymentQr) qr = String(cg.fields.paymentQr); } catch (e1) { } }
    var qrHtml = '';
    if (qr && /^(https:\/\/|\/|data:image\/)/i.test(qr)) qrHtml = '<img class="v419QrImg" id="v419QrImg" src="' + esc(qr) + '" alt="가게 결제 QR">';
    else qrHtml = '<div class="v419QrPh" id="v419QrPlaceholder"><span class="v419QrIco" aria-hidden="true">▦</span><b>가게 설정/메뉴 등록에서 결제 QR 이미지를 등록해 주세요</b></div>';
    return '<div class="v419PaySheet v419QrSheet" id="v419QrSheet" role="dialog" aria-label="QR 결제 확인"><div class="v419PaySheetCard v419QrCard">' +
      '<b class="v419PayTtl">QR 결제 · 확인해 주세요</b>' +
      '<div class="v419QrAmt" id="v419QrAmt">' + esc(moneyStr(tot, cur)) + '</div>' +
      '<div class="v419QrCount" id="v419QrCount">[' + n + ']개 · QR 입금을 확인한 뒤 결제 완료를 눌러 주세요</div>' +
      '<div class="v419QrWrap" id="v419QrWrap"' + (C419.qrShow ? '' : ' hidden') + '>' + qrHtml + '</div>' +
      '<button type="button" class="v419QrViewBtn" id="v419QrView" data-v419-qr-view="1" aria-expanded="' + (C419.qrShow ? 'true' : 'false') + '">' + (C419.qrShow ? 'QR 닫기' : 'QR 보기') + '</button>' +
      '<div class="v419QrBtns"><button type="button" class="v419PayCancel" id="v419QrCancel" data-v419-qr-cancel="1">취소/뒤로</button>' +
      '<button type="button" class="v419QrConfirm" id="v419QrConfirm" data-v419-payconfirm="qr">확인 · 결제 완료</button></div>' +
      '<button type="button" class="v419QrSend" id="v419QrSend" data-v419-paysend="qr"' + (canSend ? '' : ' disabled aria-disabled="true" title="예약 손님만 영수증을 보낼 수 있어요"') + '>영수증 보내기</button>' +
      '</div></div>';
  }
  function posCashSheet419Html() {
    if (!C419.cashOpen) return '';
    var tot = cartTotal419(); var cur = posCur419(); var n = cartQty419(); var c = cart419();
    var canSend = !!(c && c.bookingId && String(c.roomId || ''));
    return '<div class="v419PaySheet v419QrSheet" id="v419CashSheet" role="dialog" aria-label="현금 결제 확인"><div class="v419PaySheetCard v419QrCard">' +
      '<b class="v419PayTtl">현금 결제 · 확인해 주세요</b>' +
      '<div class="v419QrAmt" id="v419CashAmt">' + esc(moneyStr(tot, cur)) + '</div>' +
      '<div class="v419QrCount" id="v419CashCount">[' + n + ']개 · 현금을 받은 뒤 결제 완료를 눌러 주세요</div>' +
      '<div class="v419QrBtns"><button type="button" class="v419PayCancel" id="v419CashCancel" data-v419-payback="1">취소/뒤로</button>' +
      '<button type="button" class="v419QrConfirm" id="v419CashConfirm" data-v419-payconfirm="cash">확인 · 결제 완료</button></div>' +
      '<button type="button" class="v419QrSend" id="v419CashSend" data-v419-paysend="cash"' + (canSend ? '' : ' disabled aria-disabled="true" title="예약 손님만 영수증을 보낼 수 있어요"') + '>영수증 보내기</button>' +
      '</div></div>';
  }
  function posCardSheet419Html() {
    if (!C419.cardOpen) return '';
    var tot = cartTotal419(); var cur = posCur419();
    return '<div class="v419PaySheet v419QrSheet" id="v419CardSheet" role="dialog" aria-label="카드 결제 안내"><div class="v419PaySheetCard v419QrCard">' +
      '<b class="v419PayTtl">카드 결제</b>' +
      '<div class="v419QrCount" id="v419CardAmt">' + esc(moneyStr(tot, cur)) + '</div>' +
      '<div class="v419CardNotice" id="v419CardNotice">카드 단말기 연동 준비 중입니다</div>' +
      '<div class="v419QrBtns"><button type="button" class="v419PayCancel" id="v419CardBack" data-v419-payback="1">뒤로</button>' +
      '<button type="button" class="v419QrConfirm" id="v419CardOk" data-v419-cardok="1">확인</button></div>' +
      '</div></div>';
  }
  function resetWalkin419() {
    C419.cart = cartBlank419();
    C419.cart.walkin = true; C419.cart.name = '워크인';
    C419.payOpen = false; C419.memoOpen = false; C419.discOpen = false; C419.splitOpen = false; C419.qrOpen = false; C419.cashOpen = false; C419.cardOpen = false; C419.qrShow = false;
    C419.tab = 'pay';
    renderPos(true);
    try { toast('워크인 모드 · 메뉴를 눌러 담으세요'); } catch (e0) { }
    return true;
  }
  function posPaySheet419Html() {
    if (!C419.payOpen) return '';
    var tot = cartTotal419(); var cur = posCur419(); var n = cartQty419();
    return '<div class="v419PaySheet" id="v419PaySheet" role="dialog" aria-label="결제 방법 선택"><div class="v419PaySheetCard">' +
      '<b class="v419PayTtl">결제 방법을 골라 주세요</b>' +
      '<div class="v419PayAmt" id="v419PayAmt">[' + n + '] ' + esc(moneyStr(tot, cur)) + '</div>' +
      '<div class="v419PayMethods">' +
      '<button type="button" data-v419-method="cash">현금</button>' +
      '<button type="button" data-v419-method="card">카드</button>' +
      '<button type="button" data-v419-method="qr">QR</button></div>' +
      '<button type="button" class="v419PayCancel" data-v419-paycancel="1">취소</button></div></div>';
  }
  /* =====================================================================
     v421 ① POS [예약] 탭 — 전화·워크인 손님 수동 예약 등록 폼
       · 오늘/미래 날짜 · 시간(시간표 잔여석) · 섹션/품목 · 인원 · 고객명/메모
       · 저장 시 로컬/워커 시간표 잔여석 자동 차감 + 예약 현황·앱 유저 시간표 즉시 반영(오버부킹 방지)
     ===================================================================== */
  var LS_MANUAL421 = 'jb421_pos_manual_bookings_v1';
  function resvSt421() {
    if (!C419.resv) C419.resv = { date: todayStr(), time: '', item: '', party: 2, name: '', memo: '' };
    if (!C419.resv.date) C419.resv.date = todayStr();
    return C419.resv;
  }
  function resvSlots421(date) {
    try {
      var W = W389(); if (!W || !W.days) return [];
      var d = W.days[String(date || '')];
      if (!d) return [];
      if (Object.prototype.toString.call(d) === '[object Array]') return d;
      if (Object.prototype.toString.call(d.slots) === '[object Array]') return d.slots;
    } catch (e0) { }
    return [];
  }
  function resvSlotRem421(sl, date, time) {
    if (!sl) return -1;
    var cap = Number(sl.capacity) || 0, res = Number(sl.reserved) || 0;
    var rem = (sl.remaining != null) ? Number(sl.remaining) : Math.max(0, cap - res);
    rem = Math.max(0, rem - walkinUsed(String(date || ''), String(time || '')));
    return rem;
  }
  function resvItemList421() {
    var secs = posSections419(); var out = [];
    for (var i = 0; i < secs.length; i++) {
      var its = secs[i].items || [];
      for (var k = 0; k < its.length; k++) if (its[k] && !itemHidden419(its[k])) out.push({ sec: secs[i], secId: String(secs[i].id || ('sec' + i)), secName: String(secs[i].name || '메뉴'), it: its[k], id: String(its[k].id || its[k].name) });
    }
    return out;
  }
  function manualBookings421() {
    var a = []; try { var raw = localStorage.getItem(LS_MANUAL421); a = raw ? (JSON.parse(raw) || []) : []; } catch (e0) { a = []; }
    if (Object.prototype.toString.call(a) !== '[object Array]') a = [];
    return a;
  }
  function manualSave421(a) { try { localStorage.setItem(LS_MANUAL421, JSON.stringify(a || [])); } catch (e0) { } }
  function posResv419Html() {
    var R = resvSt421(); var ds = String(R.date || todayStr());
    var slots = resvSlots421(ds); var today = todayStr();
    var times = []; for (var si = 0; si < slots.length; si++) { var sl0 = slots[si] || {}; var tm0 = String(sl0.time || ''); if (!tm0) continue; var rem0 = resvSlotRem421(sl0, ds, tm0); times.push({ time: tm0, cap: Number(sl0.capacity) || 0, rem: rem0, open: sl0.open !== false && !sl0.full }); }
    if (!R.time && times.length) { for (var tx0 = 0; tx0 < times.length; tx0++) if (times[tx0].open && times[tx0].rem > 0) { R.time = times[tx0].time; break; } if (!R.time) R.time = times[0].time; }
    var items = resvItemList421(); if (!R.item && items.length) R.item = items[0].secId + '|' + items[0].id;
    var cur = posCur419();
    var h = '<div class="v421ResvForm" id="v421ResvForm">' +
      '<div class="v421ResvHead"><b>전화·워크인 예약 등록</b><span>수동 예약 · 저장 즉시 시간표 잔여석 차감 · 예약 현황과 앱 시간표에 바로 반영</span></div>' +
      '<div class="v421ResvGrid">' +
      '<label class="v421RFld"><span>날짜</span><input type="date" id="v421ResvDate" value="' + esc(ds) + '" min="' + esc(today) + '" aria-label="예약 날짜"></label>';
    if (times.length) {
      h += '<label class="v421RFld"><span>시간</span><select id="v421ResvTime" aria-label="예약 시간">';
      for (var ti = 0; ti < times.length; ti++) {
        var tt = times[ti]; var dis = (!tt.open || tt.rem <= 0);
        h += '<option value="' + esc(tt.time) + '"' + (String(R.time) === String(tt.time) ? ' selected' : '') + (dis ? ' disabled' : '') + '>' + esc(tt.time) + ' · 잔여 ' + tt.rem + '/' + tt.cap + (dis ? ' (마감)' : '') + '</option>';
      }
      h += '</select></label>';
    } else {
      h += '<label class="v421RFld"><span>시간</span><input type="time" id="v421ResvTime" value="' + esc(String(R.time || '')) + '" aria-label="예약 시간"></label>';
    }
    h += '<label class="v421RFld v421RWide"><span>품목</span><select id="v421ResvItem" aria-label="예약 품목">';
    if (!items.length) h += '<option value="">메뉴가 없어요 · [메뉴 등록]에서 먼저 추가</option>';
    for (var ii = 0; ii < items.length; ii++) {
      var itm = items[ii]; var val = itm.secId + '|' + itm.id;
      h += '<option value="' + esc(val) + '"' + (String(R.item) === val ? ' selected' : '') + '>' + esc(itm.secName + ' · ' + String(itm.it.name || '메뉴')) + ' — ' + (itm.it.quoteOnly ? '상담 후 견적' : esc(moneyStr(itemEffPrice419(itm.it), String(itm.it.currency || cur)))) + '</option>';
    }
    h += '</select></label>' +
      '<label class="v421RFld"><span>인원</span><div class="v421PartyRow">' +
      '<button type="button" class="v421PartyBtn" data-v421-party-step="-1" aria-label="인원 줄이기">−</button>' +
      '<input type="number" id="v421ResvParty" inputmode="numeric" min="1" max="30" value="' + esc(String(Number(R.party) || 2)) + '" aria-label="예약 인원">' +
      '<button type="button" class="v421PartyBtn" data-v421-party-step="1" aria-label="인원 늘리기">+</button>' +
      '</div></label>' +
      '<label class="v421RFld"><span>고객명</span><input type="text" id="v421ResvName" maxlength="30" placeholder="전화 예약 손님" value="' + esc(String(R.name || '')) + '" aria-label="고객명"></label>' +
      '<label class="v421RFld v421RWide"><span>메모</span><input type="text" id="v421ResvMemo" maxlength="80" placeholder="예: 오후 3시 도착 · 주차 요청" value="' + esc(String(R.memo || '')) + '" aria-label="예약 메모"></label>' +
      '</div>' +
      '<div class="v421ResvSlotInfo" id="v421ResvSlotInfo">' + (times.length ? ('선택 시간 잔여석 ' + (function () { for (var q = 0; q < times.length; q++) if (String(times[q].time) === String(R.time)) return times[q].rem + '/' + times[q].cap; return '-'; })() + '명') : '이 날은 시간표가 없어요 · 시간을 적어 주세요') + '</div>' +
      '<button type="button" class="v421ResvSave" id="v421ResvSave" data-v421-resv-save="1">예약 등록</button>' +
      '</div>';
    /* 워크인 현장 손님 — 빈 시간대 1탭 접수 (기존 유지) */
    h += '<div class="v417PosSec"><b>워크인 현장 손님</b><span>빈 시간대 1탭 접수</span></div>';
    h += '<div class="v417PosSlots" id="v417PosSlots">';
    var slotsToday = posTodaySlots(); var dsT = todayStr();
    if (!slotsToday.length) h += '<p class="v417PosEmpty" id="v417PosSlotsEmpty">오늘 시간표가 아직 없어요</p>';
    else {
      for (var s = 0; s < slotsToday.length; s++) {
        var sl = slotsToday[s] || {}; var tm = String(sl.time || '');
        var cap = Number(sl.capacity) || 0, res = Number(sl.reserved) || 0;
        var rem = (sl.remaining != null) ? Number(sl.remaining) : Math.max(0, cap - res);
        rem = Math.max(0, rem - walkinUsed(dsT, tm));
        h += '<div class="v417PosSlot" data-v417-slott="' + esc(tm) + '"><b>' + esc(tm) + '</b><span>잔여 ' + rem + '/' + cap + '</span>' +
          '<input type="number" inputmode="numeric" min="0" class="v417PosAmt" id="v417PosAmt' + esc(tm.replace(':', '')) + '" data-v417-amt="' + esc(tm) + '" placeholder="금액" aria-label="' + esc(tm) + ' 금액">' +
          '<button type="button" data-v417-walkin="' + esc(tm) + '"' + (rem <= 0 ? ' disabled' : '') + '>접수</button></div>';
      }
    }
    h += '</div>';
    return h;
  }
  /* 수동 예약 등록 — 로컬 예약 목록 + 시간표 잔여석 차감(로컬/워커 PUT) + 예약 현황·앱 시간표 즉시 반영 */
  function resvSave421() {
    var R = resvSt421();
    var dateEl = el('v421ResvDate'), timeEl = el('v421ResvTime'), itemEl = el('v421ResvItem'), partyEl = el('v421ResvParty'), nameEl = el('v421ResvName'), memoEl = el('v421ResvMemo');
    var date = dateEl ? String(dateEl.value || '') : String(R.date || '');
    var time = timeEl ? String(timeEl.value || '') : String(R.time || '');
    var itemVal = itemEl ? String(itemEl.value || '') : String(R.item || '');
    var party = partyEl ? Math.max(1, Math.round(Number(partyEl.value) || 0)) : Math.max(1, Number(R.party) || 1);
    var name = nameEl ? String(nameEl.value || '').replace(/\s+/g, ' ').trim().slice(0, 30) : String(R.name || '');
    var memo = memoEl ? String(memoEl.value || '').replace(/\s+/g, ' ').trim().slice(0, 80) : String(R.memo || '');
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) { try { toast('날짜를 골라 주세요'); } catch (e0) { } return false; }
    if (date < todayStr()) { try { toast('지난 날짜에는 등록할 수 없어요'); } catch (e1) { } return false; }
    if (!/^\d{1,2}:\d{2}$/.test(time)) { try { toast('시간을 골라 주세요'); } catch (e2) { } return false; }
    var pv = itemVal.split('|'); var secId = pv[0] || '', itemId = pv[1] || '';
    var found = menuFind419(secId, itemId);
    if (!found) { try { toast('품목을 골라 주세요'); } catch (e3) { } return false; }
    /* 오버부킹 방지 — 시간표 잔여석 확인 */
    var slots = resvSlots421(date); var slHit = null;
    for (var si = 0; si < slots.length; si++) if (String(slots[si].time || '') === time) { slHit = slots[si]; break; }
    var remBefore = slHit ? resvSlotRem421(slHit, date, time) : -1;
    if (slHit && remBefore >= 0 && remBefore < party) {
      try { toast('잔여석이 부족해요 · ' + time + ' 잔여 ' + remBefore + '명 (오버부킹 방지)'); } catch (e4) { }
      return false;
    }
    var price1 = itemEffPrice419(found.item); var cur = String(found.item.currency || posCur419());
    var W = W389() || {}; var shopId = String((W.shop && W.shop.shopId) || W.shopId || ''); if (!shopId) { try { var o = posShopObj419(); shopId = String((o && o.shopId) || ''); } catch (e5) { } }
    var b = {
      bookingId: 'mb_' + Date.now().toString(36) + Math.floor(Math.random() * 900 + 100), roomId: '',
      shopId: shopId, shopName: posShopName(), date: date, time: time,
      partySize: party, sectionId: secId, sectionName: String(found.sec.name || ''), itemId: itemId, itemName: String(found.item.name || '예약'),
      durationMin: Number(found.item.durationMin) || 0,
      totalPrice: (Number(price1) || 0) * party, currency: cur, quoteOnly: !!found.item.quoteOnly,
      userName: (name || '전화 예약'), userCard: { name: (name || '전화 예약') },
      status: 'approved', memo: memo, source: 'pos_manual', manual: true,
      createdAt: Date.now(), updatedAt: Date.now()
    };
    /* 1) 로컬 저장 */
    var mb = manualBookings421(); mb.unshift(b); manualSave421(mb);
    /* 2) 예약 현황(W.bookings)에 즉시 추가 */
    try { if (W && Object.prototype.toString.call(W.bookings) === '[object Array]') { W.bookings.unshift(b); } } catch (e6) { }
    /* 3) 로컬 시간표 잔여석 차감 */
    if (slHit) {
      slHit.reserved = (Number(slHit.reserved) || 0) + party;
      slHit.remaining = Math.max(0, remBefore - party);
      if (slHit.remaining <= 0) slHit.full = true;
    }
    /* 4) 워커 시간표 PUT — 앱 유저 화면 시간표(GET /shops/:id/schedule)에도 즉시 반영 */
    try {
      var j = J381(); var a = j && j.api;
      if (a && typeof a.putSchedule === 'function' && shopId && slots.length) {
        var outSlots = [];
        for (var q = 0; q < slots.length; q++) { var sq = slots[q] || {}; outSlots.push({ time: String(sq.time || ''), capacity: Number(sq.capacity) || 0, reserved: Number(sq.reserved) || 0, remaining: (sq.remaining != null ? Number(sq.remaining) : Math.max(0, (Number(sq.capacity) || 0) - (Number(sq.reserved) || 0))), open: sq.open !== false, full: !!sq.full }); }
        try { a.putSchedule(shopId, (secId || shopSectionId421()), date, outSlots); } catch (e7) { }
      }
    } catch (e8) { }
    R.name = ''; R.memo = '';
    try { if (window.jb389OwnerWin && typeof window.jb389OwnerWin._render === 'function') jb389OwnerWin._render(); } catch (e9) { }
    try { if (window.jb389OwnerWin && typeof jb389OwnerWin.refreshBookings === 'function') { /* 서버 재조회는 다음 폴링에 맡김 */ } } catch (e10) { }
    renderPos(true);
    try { toast('예약을 등록했어요 · ' + (name || '전화 예약') + ' · ' + date + ' ' + time + ' · ' + party + '명'); } catch (e11) { }
    return true;
  }
  function shopSectionId421() {
    try { var secs = posSections419(); if (secs.length) return String(secs[0].id || ''); } catch (e0) { }
    return '';
  }
  function posSales419Html() {
    var ds = todayStr(); var txns = posTxns(ds);
    var paidCount = 0, unpaidCount = 0, sales = 0, cur = '';
    for (var i = 0; i < txns.length; i++) { if (!cur && txns[i].currency) cur = txns[i].currency; if (txns[i].status === 'paid') { paidCount++; sales += Number(txns[i].amount) || 0; } else unpaidCount++; }
    if (!cur) cur = posCur419();
    var h = '<div class="v417PosSum">' +
      '<div class="v417PosSumCard"><small>오늘 매출</small><b id="v417PosSales" data-amt="' + sales + '">' + esc(moneyStr(sales, cur)) + '</b></div>' +
      '<div class="v417PosSumCard"><small>오늘 건수</small><b id="v417PosCount" data-n="' + txns.length + '">' + txns.length + '건</b></div>' +
      '</div>';
    h += '<div class="v419SalesSub" id="v419SalesSub">결제 완료 ' + paidCount + ' · 결제 전 ' + unpaidCount + '</div>';
    h += '<div class="v417PosList" id="v417PosList">';
    if (!txns.length) h += '<p class="v417PosEmpty" id="v417PosListEmpty">오늘 접수된 예약이 없어요</p>';
    for (var k = 0; k < txns.length; k++) {
      var t = txns[k]; var paid = t.status === 'paid';
      h += '<div class="v417PosRow" data-v417-key="' + esc(t.key) + '">' +
        '<div class="v417PosRowTop"><b>' + esc(t.name) + '</b><em class="v417PosSt' + (paid ? ' paid' : '') + '">' + esc(payLabelSt(t.status)) + '</em></div>' +
        '<small>' + esc(t.time) + ' · ' + esc(t.item || '예약') + ' · ' + t.party + '명 · ' + esc(payMethodLab419(t.payMethod)) + '</small>' +
        '<div class="v417PosRowB"><b>' + (t.quote ? '상담 후 견적' : esc(moneyStr(t.amount, t.currency))) + '</b>' +
        '<button type="button" class="ghost" data-v417-pay="' + esc(t.key) + '">' + (paid ? '결제 취소' : '결제 완료') + '</button>' +
        '<button type="button" class="ghost" data-v417-receipt="' + esc(t.key) + '">영수증</button></div></div>';
    }
    h += '</div>';
    return h;
  }

  function ensurePosDom() {
    if (el('v417Pos')) return el('v417Pos');
    injectCss();
    var w = document.createElement('div');
    w.id = 'v417Pos'; w.className = 'v417Pos'; w.hidden = true; w.setAttribute('role', 'dialog'); w.setAttribute('aria-label', '간편 POS');
    w.innerHTML = '<div class="v417PosHead"><b>간편 POS</b><span id="v417PosShop"></span><span id="v417PosDate"></span>' +
      '<button type="button" class="v417PosWb" id="v417PosMin" aria-label="최소화" title="최소화">−</button>' +
      '<button type="button" class="v417PosWb" id="v417PosMax" aria-label="전체 화면" title="전체 화면">□</button>' +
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
  function posSectionsSig419() {
    var secs = posSections419(); var a = [];
    for (var i = 0; i < secs.length; i++) { var its = secs[i].items || []; var b = []; for (var k = 0; k < its.length; k++) b.push([its[k].id, its[k].name, its[k].price, its[k].salePrice, its[k].discountEnabled, its[k].soldOut, its[k].quoteOnly, its[k].currency, its[k].hidden]); a.push([secs[i].id, secs[i].name, b]); }
    return a;
  }
  function posSig419() {
    var c = cart419(); var ds = todayStr(); var tx = [];
    try { tx = posTxns(ds) || []; } catch (e0) { tx = []; }
    var txs = []; for (var i = 0; i < tx.length; i++) txs.push([tx[i].key, tx[i].status, tx[i].payMethod, tx[i].receiptNo, tx[i].amount, tx[i].item, tx[i].party, tx[i].time, tx[i].name, tx[i].discount, tx[i].split]);
    var slots = posTodaySlots(); var ss = [];
    for (var s = 0; s < slots.length; s++) ss.push([slots[s].time, slots[s].capacity, slots[s].reserved, slots[s].remaining]);
    return JSON.stringify([C419.tab, posCatCur419(), C419.menuAddOpen ? 1 : 0, C419.menuEdit || '', C419.qrOpen ? 1 : 0, C419.cashOpen ? 1 : 0, C419.cardOpen ? 1 : 0, C419.qrShow ? 1 : 0, c.walkin ? 1 : 0, C419.payOpen ? 1 : 0, C419.memoOpen ? 1 : 0, C419.discOpen ? 1 : 0, C419.tipOpen ? 1 : 0, C419.holdOpen ? 1 : 0, holds421().length, C419.secAddOpen ? 1 : 0, C419.delAsk || '', C419.resv || null, C419.splitOpen ? 1 : 0,
      c.lines, c.memo, c.discount, c.tip, c.split, c.bookingId, c.bookingKey, c.name, posShopName(), ds, txs, ss, posSectionsSig419()]);
  }
  function renderPos(force) {
    var w = ensurePosDom(); if (!w) return false;
    var ds = todayStr();
    var shopEl = el('v417PosShop'); if (shopEl) { var sn = posShopName(); if (shopEl.textContent !== sn) shopEl.textContent = sn; }
    var dateEl = el('v417PosDate'); if (dateEl) { if (dateEl.textContent !== ds) dateEl.textContent = ds; }
    var body = el('v417PosBody'); if (!body) return false;
    var sig = ''; try { sig = posSig419(); } catch (eS) { sig = ''; }
    if (!force) {
      if (sig === C419.sig) return false;
      try { var ae = document.activeElement; if (ae && body.contains(ae) && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA' || ae.tagName === 'SELECT')) return false; } catch (eA) { }
    }
    C419.sig = sig;
    var tab = C419.tab; if (tab !== 'pay' && tab !== 'resv' && tab !== 'sales') tab = 'pay';
    var html = posTabs419Html() + '<div class="v419PosWrap" id="v419PosWrap">';
    if (tab === 'pay') html += '<div class="v419PosMain" id="v419PosMain">' + posCats419Html() + posTiles419Html() + '</div>' + posCart419Html();
    else if (tab === 'resv') html += '<div class="v419PosMain" id="v419PosMain">' + posResv419Html() + '</div>';
    else html += '<div class="v419PosMain" id="v419PosMain">' + posSales419Html() + '</div>';
    html += '</div>' + posPaySheet419Html() + posQrSheet419Html() + posCashSheet419Html() + posCardSheet419Html() + posDelConfirm421Html();
    body.innerHTML = html;
    return true;
  }
  function setTab419(t) { if (t !== 'pay' && t !== 'resv' && t !== 'sales') return false; C419.tab = t; C419.payOpen = false; renderPos(true); return true; }
  function setCat419(c) {
    var cc = String(c || 'fav'); C419.cat = cc;
    if (cc !== '__menu' && cc !== '__manual' && cc !== 'fav') {
      var secs = posSections419();
      for (var i = 0; i < secs.length; i++) if (String(secs[i].id || ('sec' + i)) === cc) { C419.lastSec = cc; break; }
    }
    renderPos(true); return true;
  }
  function addTile419(id, secId) {
    var secs = posSections419(); var it = null;
    for (var i = 0; i < secs.length && !it; i++) { var its = secs[i].items || []; for (var k = 0; k < its.length; k++) { if (its[k] && String(its[k].id || its[k].name) === String(id)) { it = its[k]; break; } } }
    if (!it) return false;
    if (itemSoldOut419(it)) { try { toast('품절된 메뉴예요'); } catch (e0) { } return false; }
    cartAdd419({ kind: 'item', id: String(it.id || it.name), name: String(it.name || '메뉴'), price: it.quoteOnly ? 0 : itemEffPrice419(it), qty: 1, sectionId: String(secId || '') });
    renderPos(true); return true;
  }
  function addManual419() {
    var nmEl = el('v419ManualName'), amEl = el('v419ManualAmt');
    var nm = nmEl ? String(nmEl.value || '').replace(/\s+/g, ' ').trim() : ''; var amt = amEl ? Number(amEl.value) || 0 : 0;
    if (!nm) { try { toast('품목 이름을 입력해 주세요'); } catch (e0) { } try { if (nmEl) nmEl.focus(); } catch (e1) { } return false; }
    if (!(amt > 0)) { try { toast('금액을 입력해 주세요'); } catch (e2) { } try { if (amEl) amEl.focus(); } catch (e3) { } return false; }
    P.walkSeq = (P.walkSeq || 0) + 1;
    cartAdd419({ kind: 'manual', id: 'm_' + Date.now() + '_' + P.walkSeq, name: nm.slice(0, 40), price: Math.round(amt), qty: 1, sectionId: '' });
    renderPos(true); return true;
  }
  function cartQtyStep419(i, d) {
    var c = cart419(); var L = c.lines[i]; if (!L) return false;
    L.qty = (Number(L.qty) || 0) + (Number(d) || 0);
    if (L.qty <= 0) c.lines.splice(i, 1);
    renderPos(true); return true;
  }
  function cartDel419(i) { var c = cart419(); if (!c.lines[i]) return false; c.lines.splice(i, 1); renderPos(true); return true; }
  function cartDiscSet419(amt) { var c = cart419(); var sub = cartSub419(); var d = Math.round(Number(amt) || 0); if (d < 0) d = 0; if (d > sub) d = sub; c.discount = d; renderPos(true); return true; }
  function cartDiscPct419(pct) { var sub = cartSub419(); var p = Math.max(0, Math.min(100, Number(pct) || 0)); return cartDiscSet419(Math.round(sub * p / 100)); }
  function cartSplitSet419(n) { var c = cart419(); n = Number(n) || 0; if (n !== 2 && n !== 3 && n !== 4) n = 0; c.split = n; renderPos(true); return true; }
  function openPay419() {
    var c = cart419(); if (!c.lines.length) { try { toast('먼저 손님이나 메뉴를 담아 주세요'); } catch (e0) { } return false; }
    if (cartTotal419() <= 0) { try { toast('금액을 입력해 주세요'); } catch (e1) { } return false; }
    C419.payOpen = true; C419.qrOpen = false; C419.cashOpen = false; C419.cardOpen = false; C419.memoOpen = false; C419.discOpen = false; C419.splitOpen = false; renderPos(true); return true;
  }
  function nextReceiptNo419(ds) {
    var L = dayLedger(ds); var n = 1;
    for (var bid in L.b) if (Object.prototype.hasOwnProperty.call(L.b, bid) && L.b[bid] && L.b[bid].receiptNo) n++;
    for (var i = 0; i < L.w.length; i++) if (L.w[i] && L.w[i].receiptNo) n++;
    return mkReceiptNo(ds, n);
  }
  function completePay419(method, force) {
    method = String(method || 'cash'); if (method !== 'cash' && method !== 'card' && method !== 'qr') method = 'cash';
    if (!force) {
      C419.payOpen = false; C419.qrOpen = false; C419.cashOpen = false; C419.cardOpen = false; C419.qrShow = false;
      if (method === 'qr') { C419.qrOpen = true; renderPos(true); return 'qr_confirm'; }
      if (method === 'cash') { C419.cashOpen = true; renderPos(true); return 'cash_confirm'; }
      C419.cardOpen = true; renderPos(true); return 'card_notice';
    }
    C419.qrOpen = false; C419.cashOpen = false; C419.cardOpen = false; C419.qrShow = false;
    var c = cart419(); if (!c.lines.length) { C419.payOpen = false; renderPos(true); return false; }
    var ds = todayStr(); var L = dayLedger(ds); var tot = cartTotal419(); var n = cartQty419(); var cur = posCur419(); var disc = cartDisc419();
    var lines = []; for (var i = 0; i < c.lines.length; i++) lines.push({ name: String(c.lines[i].name || ''), qty: Number(c.lines[i].qty) || 1, price: Number(c.lines[i].price) || 0, amount: (Number(c.lines[i].price) || 0) * (Number(c.lines[i].qty) || 1) });
    var key = ''; var rno = '';
    if (c.bookingId) {
      var bid = String(c.bookingId); var rec = L.b[bid] || {};
      rno = rec.receiptNo || nextReceiptNo419(ds);
      rec.status = 'paid'; rec.payMethod = method; rec.receiptNo = rno; rec.terminalRef = rec.terminalRef || '';
      rec.paidTotal = tot; rec.items = lines; rec.memo = String(c.memo || ''); rec.discount = disc; rec.tip = cartTip419(); rec.split = Number(c.split) || 0; rec.paidAt = Date.now();
      L.b[bid] = rec; key = 'b:' + bid;
    } else {
      P.walkSeq = (P.walkSeq || 0) + 1;
      var id = 'w' + Date.now() + '_' + P.walkSeq;
      rno = nextReceiptNo419(ds);
      var now = new Date(); var tm = pad2(now.getHours()) + ':' + pad2(now.getMinutes());
      L.w.push({ id: id, time: tm, name: String(c.name || '현장 손님'), party: n || 1, amount: tot, currency: cur, payMethod: method, receiptNo: rno, terminalRef: '', status: 'paid', items: lines, memo: String(c.memo || ''), discount: disc, tip: cartTip419(), split: Number(c.split) || 0, sub: cartSub419(), createdAt: Date.now(), walkinMode: !!c.walkin });
      key = 'w:' + id;
    }
    savePos();
    C419.payOpen = false;
    LAST_TX_KEY = key;
    /* 확장 훅: 실제 단말기·프린터 가맹 후 jb417PosAdapter.charge 로 처리를 넘긴다 (지금은 manual stub → ok:false not_configured) */
    try { if (window.jb417PosAdapter && typeof window.jb417PosAdapter.charge === 'function') { window.jb417PosAdapter.charge({ key: key, amount: tot, currency: cur, payMethod: method, receiptNo: rno, items: lines }); } } catch (e0) { }
    cartReset419();
    renderPos(true);
    try { openReceipt417(key); } catch (e1) { }
    try { toast('결제 완료 · ' + moneyStr(tot, cur) + ' · ' + payMethodLab419(method)); } catch (e2) { }
    return true;
  }
  var LAST_TX_KEY = '';
  function payFinish419(method, send) {
    method = String(method || 'cash');
    var c = cart419(); if (!c.lines.length) return false;
    var ok = completePay419(method, true);
    if (!ok) return false;
    if (send) {
      var t = txByKey(LAST_TX_KEY, todayStr());
      if (t && t.roomId && window.jb418Ux && typeof window.jb418Ux.openConfirm === 'function') { try { window.jb418Ux.openConfirm(t); } catch (e0) { } }
      else if (t && !t.roomId) { try { toast('예약 손님만 영수증을 보낼 수 있어요'); } catch (e1) { } }
    }
    return true;
  }
  function syncMemo419() { var i = el('v419CartMemoInput'); if (i) cart419().memo = String(i.value || '').slice(0, 80); }

  function txByKey(key, ds) {
    ds = ds || todayStr();
    var list = posTxns(ds);
    for (var i = 0; i < list.length; i++) if (list[i].key === key) return list[i];
    return null;
  }
  function payNo(t, ds) {
    if (t.receiptNo) return t.receiptNo;
    return nextReceiptNo419(ds || todayStr());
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
    savePos(); renderPos(true);
    return true;
  }
  function addWalkin417(time) {
    time = String(time || ''); if (!time) return false;
    var ds = todayStr(); var L = dayLedger(ds);
    var amtEl = qs('[data-v417-amt="' + time + '"]');
    var amt = amtEl ? Number(amtEl.value) || 0 : 0;
    P.walkSeq = (P.walkSeq || 0) + 1;
    var id = 'w' + Date.now() + '_' + P.walkSeq;
    var cur = ''; var tx = posTxns(ds); for (var i = 0; i < tx.length; i++) if (tx[i].currency) { cur = tx[i].currency; break; }
    if (!cur) cur = posCur419();
    L.w.push({ id: id, time: time, name: '현장 손님', party: 1, amount: amt, currency: cur, payMethod: 'onsite', receiptNo: '', terminalRef: '', status: 'unpaid', createdAt: Date.now() });
    savePos(); renderPos(true);
    try { toast('워크인 현장 손님을 ' + time + ' 에 접수했어요'); } catch (e) { }
    return true;
  }
  function openReceipt417(key) {
    var ds = todayStr(); var t = txByKey(key, ds); if (!t) return false;
    P.receiptKey = key;
    var rc = el('v417PosRc'); if (!rc) { ensurePosDom(); rc = el('v417PosRc'); }
    if (!rc) return false;
    var rno = t.receiptNo || (t.status === 'paid' ? payNo(t, ds) : '(결제 전 — 영수증 번호는 결제 완료 시 발급)');
    var itemsHtml = '';
    if (t.items && t.items.length > 1) {
      itemsHtml = '<div class="v417PosRcRow v419RcItems"><span>내역</span><b>';
      for (var q = 0; q < t.items.length; q++) itemsHtml += esc(String(t.items[q].name || '')) + ' × ' + (Number(t.items[q].qty) || 1) + '<br>';
      itemsHtml += '</b></div>';
    }
    var html = '<div class="v417PosRcRow"><span>가게</span><b>' + esc(posShopName()) + '</b></div>' +
      '<div class="v417PosRcRow"><span>날짜</span><b>' + esc(ds) + ' ' + esc(t.time) + '</b></div>' +
      '<div class="v417PosRcRow"><span>고객</span><b>' + esc(t.name) + ' · ' + t.party + '명</b></div>' +
      '<div class="v417PosRcRow"><span>항목</span><b>' + esc(t.item || '예약') + '</b></div>' + itemsHtml +
      '<div class="v417PosRcBig" id="v417PosRcAmt">' + (t.quote ? '상담 후 견적' : esc(moneyStr(t.amount, t.currency))) + '</div>' +
      (t.discount > 0 ? '<div class="v417PosRcRow"><span>할인</span><b>-' + esc(moneyStr(t.discount, t.currency)) + '</b></div>' : '') +
      (t.tip > 0 ? '<div class="v417PosRcRow"><span>팁</span><b>+' + esc(moneyStr(t.tip, t.currency)) + '</b></div>' : '') +
      (t.split > 1 ? '<div class="v417PosRcRow"><span>분할 결제</span><b>' + t.split + '회 · 1회 ' + esc(moneyStr(Math.round((Number(t.amount) || 0) / t.split), t.currency)) + '</b></div>' : '') +
      (t.memo ? '<div class="v417PosRcRow"><span>메모</span><b>' + esc(String(t.memo).slice(0, 80)) + '</b></div>' : '') +
      '<div class="v417PosRcRow"><span>결제 방법</span><b id="v417PosRcPay">' + esc(payMethodLab419(t.payMethod)) + ' (' + esc(t.payMethod) + ')</b></div>' +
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
  /* v419: [- ] 최소화 · [□] 전체 화면(3분할 밖 전체 폭 · 가로 2열 = 왼쪽 메뉴 타일 | 오른쪽 장바구니) · [✕] 닫기 */
  function posIsMax419() { return !!C419.maxP; }
  function posApplyMax419(on) {
    var w = el('v417Pos'); var root = document.documentElement;
    C419.maxP = !!on;
    try { if (on) { if (root.classList) root.classList.add('v419PosMax'); } else { if (root.classList) root.classList.remove('v419PosMax'); } } catch (e0) { }
    if (!w) return false;
    try {
      if (on) {
        w.style.setProperty('left', '0px', 'important'); w.style.setProperty('top', '0px', 'important');
        w.style.setProperty('right', 'auto', 'important'); w.style.setProperty('bottom', 'var(--v402DockH,0px)', 'important');
        w.style.setProperty('width', '100vw', 'important'); w.style.setProperty('height', 'calc(100dvh - var(--v402DockH,0px))', 'important');
        w.style.setProperty('max-width', 'none', 'important'); w.style.setProperty('max-height', 'none', 'important');
        w.style.setProperty('border', '0', 'important'); w.style.setProperty('border-radius', '0', 'important');
        w.style.setProperty('box-shadow', 'none', 'important'); w.style.setProperty('z-index', '100067', 'important');
      } else {
        var props = ['left', 'top', 'right', 'bottom', 'width', 'height', 'max-width', 'max-height', 'border', 'border-radius', 'box-shadow', 'z-index'];
        for (var i = 0; i < props.length; i++) { try { w.style.removeProperty(props[i]); } catch (e1) { } }
      }
    } catch (e2) { }
    try { var mb = el('v417PosMax'); if (mb) { mb.textContent = on ? '❐' : '□'; mb.setAttribute('aria-label', on ? '이전 크기로' : '전체 화면'); mb.title = on ? '이전 크기로' : '전체 화면'; mb.setAttribute('aria-pressed', on ? 'true' : 'false'); } } catch (e3) { }
    try { var t = T402(); if (t && t.sync) t.sync(); } catch (e4) { }
    return true;
  }
  /* [-] 최소화 — 3분할 슬롯 안이면 그 슬롯을 [꺼짐]으로 표시(빈 자리 안내 + 도크 불 꺼짐) · 떠 있는 창이면 숨김 */
  function posMinimize419() {
    try {
      var t = T402(); var w = el('v417Pos');
      if (t && typeof t.isSplit === 'function' && t.isSplit() && t.slots && typeof t.slots.list === 'function' && w && w.classList.contains('v417InSlot') && !C419.maxP) {
        var a = t.slots.list(); var idx = a.indexOf('pos');
        if (idx >= 0 && typeof t.slots.toggle === 'function') { t.slots.toggle(idx); return true; }
      }
    } catch (e0) { }
    return posShow(false);
  }
  function posMaxToggle419(force) {
    var on = (typeof force === 'boolean') ? force : !C419.maxP;
    if (on && !posVisible()) posShow(true);
    return posApplyMax419(on);
  }
  function posShow(on) {
    var w = ensurePosDom(); if (!w) return false;
    on = !!on;
    P.open = on;
    w.hidden = !on;
    if (!on) { try { posApplyMax419(false); } catch (eM0) { } }
    if (on) renderPos(true);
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
    printReceipt: function (tx) { return Promise.resolve({ ok: false, provider: 'manual', error: 'not_configured', tx: tx || null }); },
    /* v420 긴급: QR 자동 입금 알림(PG 웨훅 Omise/PayOS 등) 연결용 자리 — 외부 결제·API 호출 없음 */
    onQrWebhookStatus: function (handler) {
      var st = { ok: false, state: 'stub', error: 'not_configured', provider: 'manual' };
      try { if (typeof handler === 'function') handler(st); } catch (e0) { }
      return st;
    }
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
      if (tg.closest('#v417PosMin')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3m) { } posMinimize419(); return; }
      if (tg.closest('#v417PosMax')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3x) { } posMaxToggle419(); return; }
      if (tg.closest('#v417PosClose')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { } posShow(false); return; }
      if (tg.closest('#v417PosRcClose')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { } closeReceipt417(); return; }
      var rcOv = tg.closest('#v417PosRc'); if (rcOv && tg === rcOv) { closeReceipt417(); return; }
      /* ---- v419 간편 POS 토스 스타일 세로형 — 탭 · 카테고리 · 타일 · 장바구니 · 결제 시트 ---- */
      var pt = tg.closest('[data-v419-postab]');
      if (pt) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419a) { } setTab419(String(pt.getAttribute('data-v419-postab') || '')); return; }
      var pc = tg.closest('[data-v419-cat]');
      if (pc) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419b) { } setCat419(String(pc.getAttribute('data-v419-cat') || 'fav')); return; }
      var msa419 = tg.closest('[data-v419-menu-add-sec]');
      if (msa419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419cs) { } menuAddOpen419(String(msa419.getAttribute('data-v419-menu-add-sec') || '')); return; }
      if (tg.closest('[data-v419-menu-add]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c) { } menuAddOpen419(); return; }
      if (tg.closest('[data-v419-menu-save]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c2) { } menuAddSave419(); return; }
      if (tg.closest('[data-v419-menu-edit-save]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c2e) { } menuEditSave419(); return; }
      if (tg.closest('[data-v419-menu-edit-cancel]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c2c) { } menuEditCancel419(); return; }
      var eb419 = tg.closest('[data-v419-edit]');
      if (eb419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c2d) { } var pv0 = String(eb419.getAttribute('data-v419-edit') || '').split('|'); menuOpenEdit419(pv0[0], pv0[1]); return; }
      var mc419 = tg.closest('[data-v419-mcolor]');
      if (mc419) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e419mc) { }
        var cval = String(mc419.getAttribute('data-v419-mcolor') || '').toUpperCase();
        var ci = el('v419MenuColor'); if (ci) ci.value = cval;
        C419.menuDraftColor = cval;
        var pals = tg.closest('#v419PalRow') ? qsa('[data-v419-mcolor]', tg.closest('#v419PalRow')) : [];
        for (var pi0 = 0; pi0 < pals.length; pi0++) { if (String(pals[pi0].getAttribute('data-v419-mcolor') || '') === cval) pals[pi0].classList.add('on'); else pals[pi0].classList.remove('on'); }
        return;
      }
      var so419 = tg.closest('[data-v419-soldout]');
      if (so419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c3) { } var pv1 = String(so419.getAttribute('data-v419-soldout') || '').split('|'); menuToggleSoldOut419(pv1[0], pv1[1]); return; }
      var hd419 = tg.closest('[data-v419-hide]');
      if (hd419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419c4) { } var pv2 = String(hd419.getAttribute('data-v419-hide') || '').split('|'); menuToggleHidden419(pv2[0], pv2[1]); return; }
      var tl = tg.closest('[data-v419-tile]');
      if (tl) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419d) { } if (!tl.disabled) addTile419(String(tl.getAttribute('data-v419-tile') || ''), String(tl.getAttribute('data-v419-sec') || '')); return; }
      if (tg.closest('[data-v419-manual-add]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419e) { } addManual419(); return; }
      var qb = tg.closest('[data-v419-q]');
      if (qb) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419f) { } cartQtyStep419(Number(qb.getAttribute('data-v419-qi')) || 0, Number(qb.getAttribute('data-v419-q')) || 0); return; }
      var db = tg.closest('[data-v419-del]');
      if (db) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419g) { } cartDel419(Number(db.getAttribute('data-v419-del')) || 0); return; }
      var ca = tg.closest('[data-v419-cartact]');
      if (ca) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e419h) { }
        var act419 = String(ca.getAttribute('data-v419-cartact') || '');
        if (act419 === 'reset') { resetWalkin419(); return; }
        if (act419 === 'memo') { C419.memoOpen = !C419.memoOpen; if (!C419.memoOpen) syncMemo419(); else { C419.discOpen = false; C419.tipOpen = false; C419.holdOpen = false; C419.splitOpen = false; } }
        else if (act419 === 'disc') { C419.discOpen = !C419.discOpen; if (C419.discOpen) { C419.memoOpen = false; C419.tipOpen = false; C419.holdOpen = false; C419.splitOpen = false; syncMemo419(); } }
        else if (act419 === 'tip') { C419.tipOpen = !C419.tipOpen; if (C419.tipOpen) { C419.memoOpen = false; C419.discOpen = false; C419.holdOpen = false; C419.splitOpen = false; syncMemo419(); } }
        else if (act419 === 'hold') { cartHold421(); return; }
        else if (act419 === 'split') { C419.splitOpen = !C419.splitOpen; if (C419.splitOpen) { C419.memoOpen = false; C419.discOpen = false; C419.tipOpen = false; C419.holdOpen = false; syncMemo419(); } }
        renderPos(true); return;
      }
      /* ---- v421 ⑤ 팁 · 보류 · ⑥ 섹션 추가 · 메뉴 삭제 ---- */
      var tadd = tg.closest('[data-v421-tip-add]');
      if (tadd) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eT1) { } var ta = Number(tadd.getAttribute('data-v421-tip-add')) || 0; var cc421 = cart419(); if (cc421.lines.length || cc421.bookingId) { cc421.tip = cartTip419() + ta; } else { cc421.tip = ta; } renderPos(true); return; }
      if (tg.closest('[data-v421-tip-set]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eT2) { } var ti421 = el('v421TipAmt'); cart419().tip = Math.max(0, Math.round(Number(ti421 ? ti421.value : 0) || 0)); renderPos(true); return; }
      if (tg.closest('[data-v421-tip-clear]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eT3) { } cart419().tip = 0; renderPos(true); return; }
      var hr421 = tg.closest('[data-v421-hold-recall]');
      if (hr421) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eH1) { } holdRecall421(String(hr421.getAttribute('data-v421-hold-recall') || '')); return; }
      var hd421 = tg.closest('[data-v421-hold-del]');
      if (hd421) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eH2) { } holdDrop421(String(hd421.getAttribute('data-v421-hold-del') || '')); return; }
      if (tg.closest('[data-v421-sec-add]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eS1) { } C419.secAddOpen = !C419.secAddOpen; if (C419.secAddOpen) { C419.menuAddOpen = false; } renderPos(true); return; }
      if (tg.closest('[data-v421-sec-cancel]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eS2) { } C419.secAddOpen = false; renderPos(true); return; }
      if (tg.closest('[data-v421-sec-save]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eS3) { } secAddSave421(); return; }
      var di421 = tg.closest('[data-v419-delitem]');
      if (di421) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eD1) { } var dv421 = String(di421.getAttribute('data-v419-delitem') || '').split('|'); menuDelAsk421(dv421[0], dv421[1]); return; }
      if (tg.closest('[data-v421-del-ok]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eD2) { } menuDelOk421(); return; }
      if (tg.closest('[data-v421-del-cancel]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eD3) { } C419.delAsk = ''; renderPos(true); return; }
      var ps421 = tg.closest('[data-v421-party-step]');
      if (ps421) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (ePS) { }
        var Rp = resvSt421(); var stepN = Number(ps421.getAttribute('data-v421-party-step')) || 0;
        var nextP = Math.max(1, Math.min(30, Math.round((Number(Rp.party) || 2) + stepN)));
        Rp.party = nextP;
        var pe421 = el('v421ResvParty'); if (pe421) pe421.value = String(nextP);
        /* v426 159: 주기 tick 의 sig 비교로 폼 전체가 재렌더되지 않게 현재 sig 를 맞춰 둔다(포커스·입력값 유지) */
        try { C419.sig = posSig419(); } catch (eSigP) { }
        return;
      }
      if (tg.closest('[data-v421-resv-save]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eR1) { } resvSave421(); return; }
      if (tg.closest('[data-v419-disc-amt]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419i) { } var da419 = el('v419CartDiscAmt'); cartDiscSet419(da419 ? Number(da419.value) || 0 : 0); return; }
      var dp419 = tg.closest('[data-v419-disc-pct]');
      if (dp419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419j) { } cartDiscPct419(Number(dp419.getAttribute('data-v419-disc-pct')) || 0); return; }
      if (tg.closest('[data-v419-disc-clear]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419k) { } cartDiscSet419(0); return; }
      var sp419 = tg.closest('[data-v419-split]');
      if (sp419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419l) { } cartSplitSet419(Number(sp419.getAttribute('data-v419-split')) || 0); return; }
      var ad419 = tg.closest('[data-v419-add]');
      if (ad419) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e419m) { }
        var k419 = String(ad419.getAttribute('data-v419-add') || ''); var t419 = txByKey(k419, todayStr());
        if (t419) { cartFromTx419(t419); renderPos(true); try { toast(bkName419({ userName: t419.name }) + ' 예약을 장바구니에 담았어요'); } catch (e419n) { } }
        return;
      }
      if (tg.closest('[data-v419-paybtn]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419o) { } openPay419(); return; }
      var pm419 = tg.closest('[data-v419-method]');
      if (pm419) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419p) { } completePay419(String(pm419.getAttribute('data-v419-method') || 'cash')); return; }
      if (tg.closest('[data-v419-paycancel]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419q) { } C419.payOpen = false; renderPos(true); return; }
      if (tg.closest('[data-v419-qr-cancel]') || tg.closest('[data-v419-payback]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419qc) { } C419.qrOpen = false; C419.cashOpen = false; C419.cardOpen = false; C419.qrShow = false; renderPos(true); return; }
      if (tg.closest('[data-v419-qr-view]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419qv) { } C419.qrShow = !C419.qrShow; renderPos(true); return; }
      if (tg.closest('[data-v419-cardok]')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419co) { } C419.cardOpen = false; renderPos(true); return; }
      var pconf = tg.closest('[data-v419-payconfirm]');
      if (pconf) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419cf) { } payFinish419(String(pconf.getAttribute('data-v419-payconfirm') || 'cash'), false); return; }
      var psend = tg.closest('[data-v419-paysend]');
      if (psend) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e419ps) { } if (!psend.disabled) payFinish419(String(psend.getAttribute('data-v419-paysend') || 'cash'), true); return; }
      var psOv = tg.closest('#v419PaySheet'); if (psOv && (tg === psOv || tg === tg.parentNode)) { C419.payOpen = false; renderPos(true); return; }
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
    try { syncMemo419(); } catch (eSm) { }
    try { wrapClose417(); } catch (e0) { }
    try { wrapPush417(); } catch (e1) { }
    try { watchRoom417(); } catch (e2) { }
    try { if (posVisible()) renderPos(); } catch (e3) { }
  }
  function onDocInput419(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.id) return;
      if (tg.id === 'v419CartMemoInput') { cart419().memo = String(tg.value || '').slice(0, 80); }
      /* v421 ① 수동 예약 폼 — 입력값을 상태에 기억해 두어 재렌더에도 유지 */
      var id421 = String(tg.id || '');
      if (id421.indexOf('v421Resv') === 0) {
        var R = resvSt421();
        if (id421 === 'v421ResvDate') { R.date = String(tg.value || ''); R.time = ''; renderPos(true); return; }
        if (id421 === 'v421ResvTime') { R.time = String(tg.value || ''); renderPos(true); return; }
        if (id421 === 'v421ResvItem') { R.item = String(tg.value || ''); }
        if (id421 === 'v421ResvParty') { R.party = Math.max(1, Math.round(Number(tg.value) || 1)); }
        if (id421 === 'v421ResvName') { R.name = String(tg.value || ''); }
        if (id421 === 'v421ResvMemo') { R.memo = String(tg.value || ''); }
      }
    } catch (e) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { loadPos(); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e3) { }
    try { document.addEventListener('input', onDocInput419, true); } catch (e3i) { }
    try { document.addEventListener('change', onDocInput419, true); } catch (e3c) { }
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
    /* v419 간편 POS 세로형 API */
    pos: { C: C419, tab: function () { return C419.tab; }, setTab: setTab419, setCat: setCat419, cart: cart419,
      cartFromBooking: function (bid) { var ok = cartFromBooking419(bid); if (ok) renderPos(true); return ok; },
      cartFromTx: function (k) { var t = txByKey(k, todayStr()); if (!t) return false; var ok = cartFromTx419(t); if (ok) renderPos(true); return ok; },
      addTile: addTile419, addManual: addManual419, qtyStep: cartQtyStep419, delLine: cartDel419,
      clearCart: function () { cartReset419(); renderPos(true); return true; },
      discSet: cartDiscSet419, discPct: cartDiscPct419, splitSet: cartSplitSet419,
      menuToggleSoldOut: menuToggleSoldOut419, menuToggleHidden: menuToggleHidden419, menuAddOpen: menuAddOpen419, menuAddSave: menuAddSave419, menuPersist: menuPersist419,
      menuOpenEdit: menuOpenEdit419, menuEditSave: menuEditSave419, menuEditCancel: menuEditCancel419, menuImgOk: imgUrlOk419, menuPalette: V419_PALETTE.slice(),
      menuSections: menuAllSections419, catCur: posCatCur419,
      openPay: openPay419, completePay: completePay419, payFinish: payFinish419, resetWalkin: resetWalkin419, maximize: posMaxToggle419, isMax: posIsMax419, minimize: posMinimize419,
      qty: cartQty419, sub: cartSub419, discount: cartDisc419, tip: cartTip419, total: cartTotal419, sections: posSections419,
      tipSet: function (n) { cart419().tip = Math.max(0, Math.round(Number(n) || 0)); renderPos(true); return cartTip419(); },
      hold: cartHold421, holdRecall: holdRecall421, holdDrop: holdDrop421, holds: function () { return holds421().slice(); },
      secAdd: function () { C419.secAddOpen = true; renderPos(true); return true; }, secAddSave: secAddSave421,
      menuDelAsk: menuDelAsk421, menuDelOk: menuDelOk421,
      resv: { state: function () { return resvSt421(); }, save: resvSave421, slots: resvSlots421, manual: manualBookings421 } },
    openBookingRoom: openBookingRoom417, unhostRoom: unhostRoom417, roomHosted: roomHosted417,
    chatFolder: function () { return chatFolder; }, setChatFolder: function (f) { chatFolder = (f === 'booking') ? 'booking' : 'general'; try { localStorage.setItem(LS_CHAT_FOLDER, chatFolder); } catch (e) { } },
    tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
