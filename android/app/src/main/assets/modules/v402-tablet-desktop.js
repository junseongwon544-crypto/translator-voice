/* =====================================================================
   v402 June bee — 태블릿 · PC 데스크톱 창 UX (작업 표시줄 · 3버튼 헤더 · 드래그 리사이즈 · 맨 앞으로)
   ---------------------------------------------------------------------
   · ① 하단 고정 작업 표시줄(#v402Dock) — 화면 폭 ≥ 600px 이고 오너/직원 세션(인증)일 때만 표시
        [← 홈] | [HoneyWay] [예약 현황] [예약 대화] [오너 모드] (+ 열린 예약 대화방 알약)
        · 모든 창을 ✕ 로 닫아도 작업 표시줄은 그대로 → 버튼 탭으로 다시 열기/복원/맨 앞으로
        · 알림 배지: jb389OwnerWin.badges (pending · unseen · total) 와 동기화
        · 기존 하단 막대·시트와 0px 겹침 (html.v402DockOn + --v402DockH 로 그 막대들을 작업 표시줄 위로 비운다)
            - 번역기 홈 5칸 도크 .btools · .pad · #ch3Launcher
            - BeeChat #ch3App(탭 #ch3Tabs5 포함) · #v366CommBtn · #v396OwnerFab
            - 번역 전화 다이얼 시트 #v374Dialer (열려 있을 때 작업 표시줄 z 160001 로 맨 위 · 닫고 창 열기)
            - .v381Overlay · #toast · #liveFullModal · 중복 알약(#v400HwPill/#v400ChatPill/#v389Pill)은 숨김
   · ② 모든 분리/오너 창 상단 — / □·❐ / ✕ 3버튼 통일
        · HoneyWay(#v400HwWin) · 예약 대화방(#v400ChatWin) : □(최대화) ↔ ❐(이전 크기·위치로)
        · 예약 현황(#v389Win) : 기존 — / □·❐ / × 그대로 + 작업 표시줄 위까지만 최대화
        · 오너 모드(#v381OwnerModal) : 머리글에 — · □ 추가 (≥600px) · □ → 작업 표시줄 위 전체 화면
        · 하단 [작게 / 중간 / 전체화면] 막대(.v400SizeBar)는 CSS 로 숨김 (기존 setSize API·단위 검사 호환 유지)
   · ③ 모서리 드래그 리사이즈(터치+마우스 pointer · 최소 280×240 · 뷰포트/작업 표시줄 밖 탈출 방지)
        · .v402Resize 핸들 → HoneyWay · 예약 대화방 · 예약 현황
   · ④ bringToFront — pointerdown(capture · non-blocking) + hidden 변화 감시로 겹친 창 중
        탭한 창을 z-index(Z_BASE 100061~)로 맨 앞에 올린다 (HoneyWay · 예약 현황 · 예약 대화방 ·
        BeeChat 설정 시트(.ch3-sheet-wrap → #ch3App) · 오너 모드)
   · ⑤ v400 실기기 겹침 보정
        · AI 렌즈 #v382ErrBanner 가 상단 #aiGlassBanner(무료 AI 체험 D-3) 아래로 비켜 표시
        · HoneyWay 홈 하단 [내 가게 관리]|[예약 현황] 막대와 최소화 알약 #v389Pill 겹침 해소(위로 이동)
        · 예약 현황 가게 칩(#v389ShopChips): 태블릿에서 줄바꿈 · 폰에서는 가로 스크롤 여백 확보
        · HoneyWay 최대화 시 넓은 화면에서 가운데 정렬된 읽기 좋은 레이아웃
   · ⑥ v403 가로 3분할 픽스 (예약 현황 | HoneyWay | BeeChat) — 넓은 가로 화면(innerWidth ≥ 900 · 가로) + 오너/직원 세션이면 기본
        · 왼쪽 33.33% 예약 현황(#v389Win) · 가운데 33.33% HoneyWay(#v400HwWin) · 오른쪽 33.34% BeeChat(#ch3App)
        · 화면 전체 폭 · 작업 표시줄 위 전체 높이 · 바깥 여백 0 · 1px 구분선 · 모서리 둥글기 0 · 각 열 독립 스크롤
        · 작업 표시줄 [3분할] 버튼 — 다시 3분할로 맞춘다 / 한 번 더 누르면 자유 창 모드
        · 3분할 안에서도 세 창의 머리글 버튼(— / □·❐ / ✕)은 살아 있다
            — 그 창을 접고 자유 창 모드 · □ 그 창만 최대화(자유 창) · ✕ 닫고 자유 창 모드 · [← 홈] 3분할 종료 후 홈
        · 세로·좁은 화면(390×844 · 768×1024)에서는 3분할을 강제하지 않는다 · 직접 끄면(세션) 회전해도 다시 강제하지 않음
   · ⑦ v403 오너 모드 최대화(넓은 화면 ≥900px) — 안쪽 내용 max-width 720px 가운데 정렬 · 탭 3개 한 줄 균등 폭
   · ⑧ v403 P0 — [일반 모드] 전환 안전 처리: 3분할·최대화를 먼저 풀고 오너 모달만 닫는다
   · ⑨ v404 가로·세로 포스 창 [2분할] ↔ [3분할] 통합 레이아웃 (모바일 퍼스트)
        · 작업 표시줄(#v402Dock)을 오너·직원 세션이면 가로(≥900) · 세로·폰(390×844 · 768×1024) 모두 표시
            — 폰에서는 아이콘+짧은 이름의 콤팩트 단일 행(버튼 잘림·겹침 0) · 일반 여행자에게는 절대 표시 안 함
        · 2분할: 가로 = 왼쪽 50% 예약 현황 | 오른쪽 50% HoneyWay (BeeChat 은 작업 표시줄 버튼으로 최소화)
                  세로 = 위 50% 예약 현황 | 아래 50% HoneyWay
        · 3분할: 가로 = 33.33% 예약 현황 | 33.33% HoneyWay | 33.34% BeeChat
                  세로 = 위 33.33% 예약 현황 | 가운데 33.33% HoneyWay | 아래 33.34% BeeChat
        · 여백 0 · 1px 구분선 · border-radius 0 · 작업 표시줄 위 전체 · 각 창 독립 스크롤 · 머리글 버튼(— □·❐ ✕) 유지
        · 작업 표시줄 [2분할] [3분할] 버튼 — 한 번 더 누르면 자유 창 모드 · 프리셋 localStorage(jb404_pos_preset_v1)
   · ⑩ v404 [← 홈] ↔ [포스] 토글
        · [← 홈] → 포스 창(예약 현황 · HoneyWay · 예약 대화 · BeeChat · 오너 모드 · 떠 있는 모달) 모두 접고 분할 해제 → 번역기 홈
          작업 표시줄 버튼은 [포스] 로 바뀜 · [포스] 를 누르면 보던 분할(2분할 or 3분할) 그대로 복귀
   · ⑪ v404 하단 3총사 (상호 배타)
        · [번역기] ON/OFF — 기존 번역기 번역기 모드(window.jb221 earStart/earStop) 를 그대로 토글 · 포스 창 유지
        · [QR 스캔] — 기존 QR 스캐너(jb347Ch3.scanInviteQr) 1탭 호출 · 없으면 토스트 폴백(예외 0)
        · [스피커] ON/OFF — 새 채팅·예약 요청을 speechSynthesis 로 읽어 줌 · localStorage(jb404_tts_read_v1)
            — 번역기를 켜면 스피커 자동 OFF, 스피커를 켜면 번역기 자동 OFF (토스트 안내 · 동시에 켜질 수 없음)
   · ⑫ v404 P0 — .v381Overlay(예약 확인·규정·오너 모드 등 모든 시트) z-index 를 100069 로 올려
        BeeChat(bringToFront 100061) · 분할 창(100062~) · 작업 표시줄(100068) 위에 항상 표시 ([바로 예약] → 예약 확인 모달 가림 해결)
   · ⑬ v405 — 실기기 피드백 7건 + 후속:
        · [스피커] Android WebView 미지원 수정 — AndroidNative.speak / AndroidBridge.speak 네이티브 TTS 폴백 (ttsSupported·speak·stopSpeak)
        · 작업 표시줄 창 버튼 토글 — 이미 맨 앞에 열린 창은 다시 누르면 그 항목만 단독 닫힘(최소화) · 뒤에 가려진 창은 맨 앞으로(bringToFront)
            — 2분할·3분할 공통: 분할 칸이 열려 있으면 그 칸만 닫힘 · BeeChat 칸은 닫으면 2분할로 자연 전환
        · 가로·세로 조건부 중복 정리 — 가로 포스 창: [HoneyWay] [예약 현황] [BeeChat] [오너 모드] 4창만(예약 대화 제거) · HoneyWay 내부 3버튼 숨김 · BeeChat 하단 HoneyWay 탭 숨김(owner/staff)
            — 세로(폰) 포스 창: [예약 현황] [예약 대화] [오너 모드] 3버튼 · 2분할 = 위 예약 현황 | 아래 예약 대화(#v400ChatWin) · 3분할 = 예약 현황 | 예약 대화 | BeeChat
        · [번역기] 정중앙 큰 글씨 투명 자막(#v405Cap · pointer-events none · 1~2줄 · text-shadow) — jb332EarTts / #out 번역 결과에 연결 · window.jb405Caption 테스트 훅
        · [미리 보기] 오너 모드 상단 토글 — 누르면 닫힘 대신 유저용 HoneyWay 미리 보기 화면(ownerEnterPreview)으로 전환 · 중복 [유저 화면으로 미리 보기] 버튼 숨김 · 예약 현황 창 열기 1줄(nowrap)
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems v402-loader 가 불러온다.
   · 신규 API: window.jb402TabletDesktop (v404: isSplit · enterSplit · exitSplit · toggleSplit · toggleSplit2 · setPreset · sync · isStacked · preset · posHome · toggleHands · toggleTts · qrScanOpen · speak · ttsLog)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb402TabletDesktop) return;

  var VERSION = 405;
  var Z_BASE = 100061;          /* 맨 앞으로 올린 창들: 100061 ~ 100065 (작업 표시줄 100068 아래) */
  var Z_DOCK = 100068;          /* 기본 창 z(100050~100060)보다 위 · .v381Overlay(100069) · 100070+ 전체 모달보다 아래 */
  var MIN_W = 280, MIN_H = 240;
  var WIDE_PX = 600;
  var SPLIT_MIN_W = 900;        /* v403 가로 3분할 픽스 최소 폭(가로 방향) */
  var SS_SPLIT_OPTOUT = 'jb403_split_optout_v1';
  var LS_PRESET = 'jb404_pos_preset_v1';    /* v404: 포스 분할 프리셋 '2' | '3' */
  var LS_TTS = 'jb404_tts_read_v1';         /* v404: 스피커 ON/OFF */
  var LAYER_KINDS = ['hw', 'chat', 'v389', 'owner'];
  var LAYER_IDS = { hw: 'v400HwWin', chat: 'v400ChatWin', v389: 'v389Win', owner: 'v381OwnerModal', ch3: 'ch3App' };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function hasClass(n, c) { try { return !!(n && n.classList && n.classList.contains(c)); } catch (e) { return false; } }
  function addClass(n, c) { try { if (n && n.classList && !n.classList.contains(c)) n.classList.add(c); } catch (e) { } }
  function removeClass(n, c) { try { if (n && n.classList && n.classList.contains(c)) n.classList.remove(c); } catch (e) { } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function P400() { try { return window.jb400OwnerPip || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function isAuthed() {
    try { var j = J381(); if (j && j.sector && typeof j.sector.isAuthed === 'function' && j.sector.isAuthed()) return true; } catch (e0) { }
    try { var p = P400(); if (p && typeof p.isAuthed === 'function' && p.isAuthed()) return true; } catch (e1) { }
    return false;
  }
  /* v410: 오너 모드 토글 (기본 OFF) — OFF 면 사장님 계정이어도 포스 창·작업 표시줄을 띄우지 않는다 */
  function ownerModeOff410() { try { return !!(window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function' && !window.jb410OwnerMode.isOn()); } catch (e) { return false; } }
  function isWide() {
    try { return (window.innerWidth || (document.documentElement && document.documentElement.clientWidth) || 0) >= WIDE_PX; } catch (e) { return false; }
  }
  function isShown(n) {
    try {
      if (!n || n.hidden) return false;
      var cs = window.getComputedStyle ? window.getComputedStyle(n) : null;
      if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) return false;
      return true;
    } catch (e) { return false; }
  }
  /* v403: 넓은 가로 화면(≥900px · 가로)에서만 3분할 */
  function wideLandscape() {
    try { var w = window.innerWidth || 0, h = window.innerHeight || 0; return w >= SPLIT_MIN_W && w > h; } catch (e) { return false; }
  }
  /* v404: 좁은 폭(≤949px) — 콤팩트 단일 행 작업 표시줄(아이콘+짧은 이름). 950px 이상은 전체 이름 */
  var COMPACT_PX = 950;
  function isPhoneWidth() { try { return (window.innerWidth || (document.documentElement && document.documentElement.clientWidth) || 0) < COMPACT_PX; } catch (e) { return false; } }
  function isStacked() { try { var w = window.innerWidth || 0, h = window.innerHeight || 0; return w < WIDE_PX || h > w; } catch (e) { return false; } }
  function defaultPreset() { return wideLandscape() ? '3' : '2'; }
  function loadPreset() { try { var v = localStorage.getItem(LS_PRESET); if (v === '2' || v === '3') return v; } catch (e) { } return defaultPreset(); }
  function savePreset(p) { try { localStorage.setItem(LS_PRESET, String(p)); } catch (e) { } }
  /* v404: 오너·직원 세션이면 화면 폭과 상관없이 포스 창(가로 ≥900 · 세로·폰 390×844 · 768×1024) */
  function splitEligible() { return !!isAuthed() && !ownerModeOff410(); }
  function splitOptOut() { try { return sessionStorage.getItem(SS_SPLIT_OPTOUT) === '1'; } catch (e) { return false; } }
  function setSplitOptOut(on) { try { if (on) sessionStorage.setItem(SS_SPLIT_OPTOUT, '1'); else sessionStorage.removeItem(SS_SPLIT_OPTOUT); } catch (e) { } }
  function isSplit() { return !!S.split; }

  var S = {
    started: false,
    dockVisible: false, dockH: 0,
    layers: [], vis: {},
    resize: null,
    ownerMax: false,
    dockSig: '', badgeSig: '',
    glassAttached: {}, obsOwner: false,
    split: false, splitAt: 0, splitChatMin: false, ch3Auto: false, presetManual: false,
    preset: '', stack: false, posHome: false,
    hands: false, tts: false, ttsSeen: {}, ttsAt: 0, ttsLog: [], speakLog: [], lastPending: -1, compact: null,
    chatPane: false, capText: '', capAt: 0, capArmed: false, capObs: false, landCls: '',
    qrOn: false, ownerSlot: '',
    /* v417: 3분할 = [예약 현황 | BeeChat | 간편 POS] · 2분할 = [예약 현황 | BeeChat] · 슬롯 자유 ON/OFF · 창 스위치 */
    slots3: ['v389', 'ch3', 'pos'], slots2: ['v389', 'ch3'], slotOff: {}, slotAt: 0, posOn: false, mainPulse: 0
  };
  /* ---------- v417 슬롯 도우미 ---------- */
  var LS_SLOTS = 'jb417_slots_v1';
  var SLOT_KINDS = ['v389', 'ch3', 'pos', 'trans', 'owner', 'hands', 'ai'];
  var SLOT_LABEL = { v389: '예약 현황', ch3: 'BeeChat', pos: '간편 POS', trans: '번역기', owner: '내 가게 관리', hands: '번역기', ai: 'AI' };
  var V417_BARH = 0;   /* v423 152: 상단 슬롯 전환 바(1 예약 현황 v - …) 제거 — 창이 칸 맨 위(0px)부터 시작 */
  function loadSlots() {
    try {
      var raw = localStorage.getItem(LS_SLOTS); if (!raw) return;
      var o = JSON.parse(raw); if (!o || typeof o !== 'object') return;
      function clean(a) {
        if (!a || !a.length) return null; var out = [], seen = {};
        for (var i = 0; i < a.length; i++) { var k = String(a[i] || ''); if (SLOT_KINDS.indexOf(k) >= 0 && !seen[k]) { seen[k] = 1; out.push(k); } }
        return out.length ? out : null;
      }
      var a3 = clean(o.s3), a2 = clean(o.s2);
      function autoFillable(k) { return k !== 'trans' && k !== 'owner' && k !== 'hands' && k !== 'ai'; }
      if (a3) { while (a3.length < 3) { var miss = ''; for (var i0 = 0; i0 < SLOT_KINDS.length; i0++) if (a3.indexOf(SLOT_KINDS[i0]) < 0 && autoFillable(SLOT_KINDS[i0])) { miss = SLOT_KINDS[i0]; break; } if (!miss) break; a3.push(miss); } S.slots3 = a3.slice(0, 3); }
      if (a2) { while (a2.length < 2) { var miss2 = ''; for (var i1 = 0; i1 < SLOT_KINDS.length; i1++) if (a2.indexOf(SLOT_KINDS[i1]) < 0 && autoFillable(SLOT_KINDS[i1])) { miss2 = SLOT_KINDS[i1]; break; } if (!miss2) break; a2.push(miss2); } S.slots2 = a2.slice(0, 2); }
    } catch (e) { }
  }
  function saveSlots() { try { localStorage.setItem(LS_SLOTS, JSON.stringify({ s3: S.slots3, s2: S.slots2 })); } catch (e) { } }
  function slotArr() { return (S.preset === '2') ? S.slots2 : S.slots3; }
  function slotCount() { return S.preset === '2' ? 2 : 3; }
  function slotFor(kind) { var a = slotArr(); for (var i = 0; i < a.length; i++) if (a[i] === kind) return ['A', 'B', 'C'][i]; return ''; }
  function kindEl(kind) {
    if (kind === 'v389') return el('v389Win');
    if (kind === 'ch3') return el('ch3App');
    if (kind === 'pos') return el('v417Pos');
    if (kind === 'owner') return el('v381OwnerModal');
    if (kind === 'hands') return el('v422HandsWin');
    if (kind === 'ai') return el('v422AiWin');
    return null;
  }
  function kindVisible(kind) {
    try {
      if (kind === 'v389') { var w = W389(); var s = w && w.state ? w.state() : null; return !!(s && (s.win === 'open' || s.win === 'max') && isShown(el('v389Win'))); }
      if (kind === 'ch3') return h3open415();
      if (kind === 'pos') return !!(window.jb417Ux && window.jb417Ux.posVisible ? window.jb417Ux.posVisible() : false);
      if (kind === 'owner') return ownerOpen415();
      if (kind === 'hands') return !!(window.jb422Ux && window.jb422Ux.paneVisible('hands'));
      if (kind === 'ai') return !!(window.jb422Ux && window.jb422Ux.paneVisible('ai'));
      if (kind === 'trans') return true;
    } catch (e) { }
    return false;
  }
  function kindEnsureOpen(kind) {
    try {
      if (kind === 'v389') { var w = W389(); if (!w) return; var s = w.state(); if (s.win !== 'open' && s.win !== 'max') { if (typeof w.openMini === 'function') w.openMini(); } return; }
      if (kind === 'ch3') { if (!h3open415()) { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'shop' }); S.ch3Auto = true; } return; }
      if (kind === 'pos') { if (window.jb417Ux && window.jb417Ux.posShow) window.jb417Ux.posShow(true); return; }
      if (kind === 'owner') { var om = el('v381OwnerModal'); if (om && om.hidden) { var j = J381(); if (j && j.owner && typeof j.owner.open === 'function') j.owner.open(); } return; }
      if (kind === 'hands') { if (window.jb422Ux) window.jb422Ux.openPane('hands'); return; }
      if (kind === 'ai') { if (window.jb422Ux) window.jb422Ux.openPane('ai'); return; }
    } catch (e) { }
  }
  function kindEnsureClose(kind) {
    try {
      if (kind === 'v389') { var w = W389(); if (!w) return; var s = w.state(); if (s.win !== 'closed') { if (typeof w.close === 'function') w.close(); } return; }
      if (kind === 'ch3') { if (h3open415() && typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); return; }
      if (kind === 'pos') { if (window.jb417Ux && window.jb417Ux.posShow) window.jb417Ux.posShow(false); return; }
      if (kind === 'owner') { var om = el('v381OwnerModal'); if (om && !om.hidden) om.hidden = true; return; }
      if (kind === 'hands') { if (window.jb422Ux) window.jb422Ux.closePane('hands'); return; }
      if (kind === 'ai') { if (window.jb422Ux) window.jb422Ux.closePane('ai'); return; }
    } catch (e) { }
  }
  function ensureSlotUi417() {
    try {
      if (!el('v417Bars')) {
        var w = document.createElement('div'); w.id = 'v417Bars';
        var opts = '';
        for (var k = 0; k < SLOT_KINDS.length; k++) opts += '<option value="' + SLOT_KINDS[k] + '">' + SLOT_LABEL[SLOT_KINDS[k]] + '</option>';
        var h = '';
        for (var i = 0; i < 3; i++) {
          var s = ['A', 'B', 'C'][i];
          h += '<div class="v417Bar" id="v417Bar' + s + '" data-v417-bar="' + s + '" hidden><b class="v417BarTtl">' + (i + 1) + '</b>' +
               '<select class="v417Sel" data-v417-sel="' + s + '" aria-label="' + (i + 1) + '번 칸 창 전환">' + opts + '</select>' +
               '<button type="button" class="v417Off" data-v417-off="' + s + '" aria-label="칸 끄기" title="이 칸 끄기">−</button></div>';
          h += '<div class="v417Empty" id="v417Empty' + s + '" data-v417-empty="' + s + '" hidden><b></b><span>이 칸을 꺼 두었어요</span><button type="button" data-v417-off-slot="' + s + '">켜기</button></div>';
        }
        w.innerHTML = h;
        (document.body || document.documentElement).appendChild(w);
      }
    } catch (e) { }
  }
  function slotRect417(i, n, stack, vw, vh, dh) {
    var fullH = Math.max(120, vh - dh);
    if (!stack) {
      var colW = vw / n; var l = Math.round(i * colW); var ww = (i === n - 1) ? (vw - l) : Math.round(colW);
      return { l: l, t: 0, w: ww, h: fullH };
    }
    var u = fullH / n; var t = Math.round(i * u); var hh = (i === n - 1) ? (fullH - t) : Math.round(u);
    return { l: 0, t: t, w: vw, h: hh };
  }
  function clearSlotVars417(kind) {
    try {
      var n = kindEl(kind); if (!n) return;
      removeClass(n, 'v417InSlot'); removeClass(n, 'v417Br'); removeClass(n, 'v417Bb');
      try { n.style.removeProperty('--v417L'); n.style.removeProperty('--v417T'); n.style.removeProperty('--v417W'); n.style.removeProperty('--v417H'); n.style.removeProperty('--v417Z'); } catch (e0) { }
    } catch (e) { }
  }
  function layoutSlots417() {
    try {
      var root = document.documentElement;
      ensureSlotUi417();
      if (!S.split) {
        for (var q = 0; q < SLOT_KINDS.length; q++) clearSlotVars417(SLOT_KINDS[q]);
        for (var b = 0; b < 3; b++) { var sb = el('v417Bar' + 'ABC'[b]); if (sb) sb.hidden = true; var se = el('v417Empty' + 'ABC'[b]); if (se) se.hidden = true; }
        var old = el('v415Slots'); if (old) { var oc = old.children; for (var c0 = 0; c0 < oc.length; c0++) oc[c0].hidden = true; }
        try { root.removeAttribute('data-v415-owner-slot'); } catch (e0) { }
        S.ownerSlot = '';
        return;
      }
      var n = slotCount(); var a = slotArr(); var stack = !!S.stack;
      var vw = window.innerWidth || 0, vh = window.innerHeight || 0, dh = S.dockVisible ? S.dockH : 0;
      var shown = {};
      for (var i = 0; i < 3; i++) {
        var slot = ['A', 'B', 'C'][i];
        var bar = el('v417Bar' + slot), emp = el('v417Empty' + slot);
        if (i >= n) { if (bar) bar.hidden = true; if (emp) emp.hidden = true; continue; }
        var kind = a[i] || ''; var off = !!S.slotOff[slot]; var r = slotRect417(i, n, stack, vw, vh, dh);
        if (bar) {
          bar.hidden = false;
          bar.style.left = r.l + 'px'; bar.style.top = r.t + 'px'; bar.style.width = r.w + 'px'; bar.style.height = V417_BARH + 'px';
          var sel = qs('.v417Sel', bar); if (sel && sel.value !== kind) sel.value = kind;
          var ob = qs('.v417Off', bar); if (ob) { if (ob.textContent !== (off ? '+' : '−')) ob.textContent = off ? '+' : '−'; var lab = off ? '이 칸 켜기' : '이 칸 끄기'; if (ob.getAttribute('aria-label') !== lab) { ob.setAttribute('aria-label', lab); ob.title = lab; } if (off) addClass(ob, 'on'); else removeClass(ob, 'on'); }
        }
        var wEl = kindEl(kind);
        if (wEl && kind !== 'trans') {
          if (!off) {
            shown[kind] = 1;
            addClass(wEl, 'v417InSlot');
            wEl.style.setProperty('--v417L', r.l + 'px');
            wEl.style.setProperty('--v417T', (r.t + V417_BARH) + 'px');
            wEl.style.setProperty('--v417W', r.w + 'px');
            wEl.style.setProperty('--v417H', Math.max(80, r.h - V417_BARH) + 'px');
            wEl.style.setProperty('--v417Z', kind === 'owner' ? '100061' : '100062');
            if (i < n - 1) { if (stack) { addClass(wEl, 'v417Bb'); removeClass(wEl, 'v417Br'); } else { addClass(wEl, 'v417Br'); removeClass(wEl, 'v417Bb'); } }
            else { removeClass(wEl, 'v417Br'); removeClass(wEl, 'v417Bb'); }
            if (kind === 'owner') { S.ownerSlot = slot; root.setAttribute('data-v415-owner-slot', slot); }
          } else { clearSlotVars417(kind); }
        }
        if (emp) {
          if (off) {
            emp.hidden = false;
            emp.style.left = r.l + 'px'; emp.style.top = (r.t + V417_BARH) + 'px'; emp.style.width = r.w + 'px'; emp.style.height = Math.max(60, r.h - V417_BARH) + 'px';
            var eb = emp.querySelector('b'); if (eb) eb.textContent = (SLOT_LABEL[kind] || '') + ' 자리';
            if (!stack && i < n - 1) emp.style.borderRight = '1px solid #CDB25C'; else emp.style.borderRight = '0';
            if (stack && i < n - 1) emp.style.borderBottom = '1px solid #CDB25C'; else emp.style.borderBottom = '0';
          } else if (!emp.hidden) emp.hidden = true;
        }
      }
      /* 현 프리셋 슬롯에 없는 창들은 슬롯 도킹 해제 */
      for (var kj = 0; kj < SLOT_KINDS.length; kj++) { var kd = SLOT_KINDS[kj]; if (kd === 'trans') continue; if (!shown[kd]) clearSlotVars417(kd); }
      if (S.ownerSlot && !ownerOpen415()) { S.ownerSlot = ''; }
    } catch (e) { }
  }
  /* 슬롯 idx 창 스위치(드롭다운) — 다른 슬롯에 이미 있으면 서로 자리를 맞바꾼다 */
  function setSlotKind417(idx, kind) {
    try {
      if (SLOT_KINDS.indexOf(kind) < 0) return false;
      var a = slotArr().slice(); if (!a.length || idx < 0 || idx >= a.length) return false;
      var oldK = a[idx]; if (oldK === kind) return true;
      var j = a.indexOf(kind);
      if (j >= 0) { a[j] = oldK; }
      a[idx] = kind;
      if (S.preset === '2') S.slots2 = a.slice(); else S.slots3 = a.slice();
      saveSlots();
      S.slotOff['ABC'[idx]] = false; if (j >= 0) S.slotOff['ABC'[j]] = false;
      S.slotAt = Date.now();
      /* 새 구성에서 빠진 창은 닫고, 새로 들어온 창은 연다 */
      for (var q = 0; q < SLOT_KINDS.length; q++) {
        var kd = SLOT_KINDS[q]; if (kd === 'trans') continue;
        if (a.indexOf(kd) < 0) kindEnsureClose(kd);
      }
      if (kind === 'owner') { try { var om0 = el('v381OwnerModal'); if (om0) om0.hidden = false; } catch (eO0) { } }
      kindEnsureOpen(kind); if (j >= 0) kindEnsureOpen(oldK);
      layoutSlots417(); updateSplitBtn(); renderDock();
      return true;
    } catch (e) { return false; }
  }
  function toggleSlotIdx417(idx) {
    try {
      var a = slotArr(); if (!a.length || idx < 0 || idx >= a.length) return false;
      var slot = 'ABC'[idx]; var kind = a[idx];
      var off = !!S.slotOff[slot];
      if (off || !kindVisible(kind)) {
        S.slotOff[slot] = false;
        if (kind === 'owner') { try { var om1 = el('v381OwnerModal'); if (om1) om1.hidden = false; } catch (eO1) { } }
        kindEnsureOpen(kind);
      } else {
        S.slotOff[slot] = true;
        kindEnsureClose(kind);
      }
      S.slotAt = Date.now();
      layoutSlots417(); updateSplitBtn(); renderDock();
      return true;
    } catch (e) { return false; }
  }
  function toggleSlotKind417(kind) {
    try {
      var a = slotArr(); var idx = a.indexOf(kind);
      if (idx < 0) { setSlotKind417(a.length - 1, kind); return true; }
      return toggleSlotIdx417(idx);
    } catch (e) { return false; }
  }
  /* v422 ⑦: 꺼서 비워 둔 슬롯이 있으면 하단 도크/드롭다운으로 누른 창을 그 빈 자리에 바로 도킹한다 */
  function emptySlotIdx417() {
    try {
      if (!(S.split && !S.posHome)) return -1;
      var n = slotCount(); var a = slotArr();
      for (var i = 0; i < n; i++) {
        var sl = ['A', 'B', 'C'][i];
        if (S.slotOff[sl]) return i;
      }
    } catch (e) { }
    return -1;
  }
  function dockKindToEmpty417(kind) {
    try {
      if (SLOT_KINDS.indexOf(kind) < 0 || kind === 'trans') return false;
      if (!(S.split && !S.posHome)) return false;
      var idx = emptySlotIdx417(); if (idx < 0) return false;
      if (kindVisible(kind)) {
        var cur = slotFor(kind);
        if (cur && !S.slotOff[cur]) return false;   /* 이미 보이는 칸에 있으면 기존 토글에 맡긴다 */
      }
      /* v423 152: 헤더 [✕] 로 닫았던 바로 그 창(같은 kind)을 도크에서 다시 누르면 빈 칸에 그대로 다시 도킹 */
      var sl = 'ABC'[idx];
      if (slotArr()[idx] === kind && S.slotOff[sl]) {
        S.slotOff[sl] = false;
        if (kind === 'owner') { try { var omK = el('v381OwnerModal'); if (omK) omK.hidden = false; } catch (eOK) { } }
        kindEnsureOpen(kind);
        S.slotAt = Date.now();
        layoutSlots417(); updateSplitBtn(); renderDock();
        return true;
      }
      return setSlotKind417(idx, kind);
    } catch (e) { return false; }
  }
  window.__v422DockKindToEmpty = dockKindToEmpty417;

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    return [
      /* ---------- ① 하단 작업 표시줄 ---------- */
      '#v402Dock{position:fixed;left:0;right:0;bottom:0;z-index:' + Z_DOCK + ';display:flex;align-items:center;gap:6px;min-height:56px;padding:6px 10px calc(6px + var(--jb-sab, env(safe-area-inset-bottom,0px)));background:rgba(255,255,255,.97);border-top:1.5px solid #E3CF92;box-shadow:0 -6px 20px rgba(15,23,42,.14);box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;overflow-x:auto;overflow-y:hidden;white-space:nowrap;scrollbar-width:none;-webkit-tap-highlight-color:transparent}',
      '#v402Dock::-webkit-scrollbar{display:none}',
      '#v402Dock[hidden]{display:none !important}',
      '#v402Dock .v402DockBtn[hidden]{display:none !important}',
      'html[data-theme="dark"] #v402Dock{background:rgba(22,26,34,.97);border-top-color:#C9A300}',
      '.v402DockBtn{flex:0 0 auto;display:inline-flex;align-items:center;gap:5px;min-height:42px;padding:0 13px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);background:rgba(128,128,128,.07);color:#1F2937;font-family:inherit;font-size:13px;font-weight:900;line-height:1;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}',
      'html[data-theme="dark"] .v402DockBtn{color:#F2F4F8;border-color:rgba(148,163,184,.35)}',
      '.v402DockBtn:active{transform:scale(.97)}',
      '.v402DockBtn.on{background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;border-color:#2B2110}',
      '.v402DockBtn.v402DockHome{background:#2B2110;color:#FFD43B;border-color:#2B2110}',
      'html[data-theme="dark"] .v402DockBtn.v402DockHome{background:#FFD43B;color:#171200}',
      '.v402DockSep{flex:none;width:1px;height:26px;background:rgba(128,128,128,.32);margin:0 2px}',
      '.v402DockSp{flex:1 1 auto;min-width:4px}',
      '.v402DockBadge{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#D92D20;color:#fff;font-style:normal;font-size:10.5px;font-weight:900;line-height:1}',
      '.v402DockBadge[hidden]{display:none !important}',
      '.v402DockBadge.amber{background:#D97706}',
      '.v402DockRoom{max-width:190px;overflow:hidden;text-overflow:ellipsis}',
      '.v402DockRoom[hidden]{display:none !important}',
      /* 작업 표시줄이 켜지면 화면 맨 아래 요소들이 가리지 않게 위로 비운다 */
      'html.v402DockOn #ch3App{bottom:var(--v402DockH,0px) !important;margin-bottom:0 !important}',
      /* v420 145번: 도크 ON 이면 내부 ch3 하단 탭·본문 아래 여백 0 밀착 (세로 2분할 이중 여백 제거) */
      'html.v402DockOn #ch3App .ch3-tabs{padding-bottom:4px !important}',
      'html.v402DockOn #ch3App .ch3-main{padding-bottom:10px !important}',
      'html.v402DockOn.v403Split.v404Stack #ch3App{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .v381Overlay{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .btools{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .pad{height:calc(var(--jb-barh) + var(--jb-sab) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v374Dialer{bottom:var(--v402DockH,0px) !important}',
      'html.v402DockOn .ch3-launcher{bottom:calc(86px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #toast{bottom:calc(30px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #liveFullModal{height:calc(100dvh - var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v389Pill,html.v402DockOn #v400HwPill,html.v402DockOn #v400ChatPill{display:none !important}',
      'html.v402DockOn #v366CommBtn{bottom:calc(80px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v396OwnerFab{bottom:calc(66px + env(safe-area-inset-bottom,0px) + var(--v402DockH,0px)) !important}',
      /* ---------- ② 3버튼 헤더 통일 · 최대화는 작업 표시줄 위까지 ---------- */
      '.v400SizeBar{display:none !important}',
      '#v389Win .v389Wb{width:30px;height:30px;border:0;border-radius:9px;background:rgba(43,29,0,.12);color:#2B1D00;font-size:14px;font-weight:900}',
      'html[data-theme="dark"] #v389Win .v389Wb{background:rgba(255,224,102,.2);color:#FDE68A}',
      'html.v402DockOn .v400Win.v400Full{height:calc(100dvh - var(--v402DockH,0px)) !important}',
      'html.v402DockOn #v389Win.v389Max{height:calc(100dvh - var(--v402DockH,0px)) !important}',
      /* 오너 모드 머리글 — · □ 버튼 (≥600px 에서만) */
      '.v402Wb{flex:none;width:30px;height:30px;border:0;border-radius:50%;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:14px;font-weight:900;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0}',
      '.v402Wb:active{transform:scale(.94)}',
      '@media (max-width:599px){#v381OwnerModal .v402Wb{display:none !important}}',
      '@media (min-width:600px){#v381OwnerModal.v402OwnerMax{align-items:stretch !important;justify-content:stretch !important;padding:0 !important}}',
      '@media (min-width:600px){#v381OwnerModal.v402OwnerMax .v381Sheet{max-width:none !important;width:100% !important;max-height:none !important;height:100% !important;border-radius:0 !important;padding:16px 20px calc(20px + env(safe-area-inset-bottom,0px)) !important}}',
      '@media (min-width:600px){#v381OwnerModal.v402OwnerMax .v381Sheet > *{max-width:920px;margin-left:auto;margin-right:auto}}',
      /* ---------- ③ 드래그 리사이즈 핸들 ---------- */
      '.v402Resize{position:absolute;right:0;bottom:0;width:32px;height:32px;z-index:8;cursor:nwse-resize;touch-action:none;display:block}',
      '.v402Resize::after{content:"";position:absolute;right:7px;bottom:7px;width:12px;height:12px;border-right:2.5px solid rgba(43,33,16,.42);border-bottom:2.5px solid rgba(43,33,16,.42);border-radius:0 0 3px 0;pointer-events:none}',
      'html[data-theme="dark"] .v402Resize::after{border-color:rgba(253,224,71,.55)}',
      '.v402Resize:active{background:rgba(245,179,1,.2)}',
      '.v400Win.v400Full .v402Resize,#v389Win.v389Max .v402Resize{display:none !important}',
      /* ---------- ④ HoneyWay 최대화 — 넓은 화면에서 가운데 정렬 · 읽기 좋은 크기 ---------- */
      '@media (min-width:600px){.v400Win.v400Full .v400Tbar{height:44px;padding:0 12px 0 22px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400Ttl{font-size:15px;max-width:220px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400SubT{font-size:13px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400Wb{width:34px;height:34px;font-size:16px}}',
      '@media (min-width:600px){#v400HwWin.v400Full #v400HwBody{width:100%;max-width:680px;margin:0 auto;padding:20px 22px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwShop b{font-size:19px;max-width:420px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwSt{font-size:12px;padding:3px 10px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwSum{font-size:14px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwBtns{gap:8px;margin:10px 0}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwBtns button{min-height:48px;font-size:14px;border-radius:13px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwRow{font-size:14px;padding:10px 12px;gap:8px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwRow b{font-size:14.5px;max-width:160px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwRow button{min-height:36px;padding:0 14px;font-size:12.5px}}',
      '@media (min-width:600px){.v400Win.v400Full .v400HwEmpty{padding:26px 4px;font-size:14px}}',
      /* ---------- ⑤ 실기기 겹침 보정 ---------- */
      '.v382Banner.v402UnderGlass{top:calc(var(--v402GlassBottom,64px) + 6px) !important}',
      '#v389ShopChips{padding-right:16px;scroll-padding-right:16px}',
      '@media (min-width:600px){#v389ShopChips{flex-wrap:wrap;overflow-x:visible;padding-right:0}}',
      '#v389Pill.v402PillUp{bottom:calc(124px + env(safe-area-inset-bottom,0px)) !important}',
      /* ---------- ⑥ v403 가로 3분할 픽스 — 예약 현황 | HoneyWay | BeeChat (여백 0 · 1px 구분선 · 모서리 0) ---------- */
      '#v402DockSplit[hidden]{display:none !important}',
      '.v402DockBtn.v403DockSplit.on{background:#2B2110;color:#FDE68A;border-color:#2B2110}',
      'html[data-theme="dark"] .v402DockBtn.v403DockSplit.on{background:#FDE68A;color:#171200;border-color:#FDE68A}',
      'html.v403Split #v389Win,html.v403Split #v389Win.v389Max{position:fixed !important;left:0 !important;top:0 !important;width:33.3333% !important;height:calc(100dvh - var(--v402DockH,0px)) !important;max-width:none !important;max-height:none !important;margin:0 !important;border:0 !important;border-right:1px solid #CDB25C !important;border-radius:0 !important;box-shadow:none !important;z-index:100062 !important}',
      'html.v403Split #v400HwWin,html.v403Split #v400HwWin.v400Full{position:fixed !important;left:33.3333% !important;top:0 !important;width:33.3333% !important;height:calc(100dvh - var(--v402DockH,0px)) !important;max-width:none !important;max-height:none !important;margin:0 !important;border:0 !important;border-right:1px solid #CDB25C !important;border-radius:0 !important;box-shadow:none !important;z-index:100062 !important}',
      'html.v403Split #ch3App{position:fixed !important;left:66.6666% !important;right:0 !important;top:0 !important;bottom:var(--v402DockH,0px) !important;width:auto !important;height:auto !important;max-width:none !important;max-height:none !important;margin:0 !important;border:0 !important;border-left:1px solid #CDB25C !important;border-radius:0 !important;box-shadow:none !important;z-index:100063 !important}',
      'html.v403Split .v402Resize{display:none !important}',
      'html.v403Split #v389Win .v389Body,html.v403Split #v400HwWin .v400Body{overscroll-behavior:contain;-webkit-overflow-scrolling:touch}',
      'html.v403Split #ch3App .ch3-main{overscroll-behavior:contain}',
      'html.v403Split #ch3App .v396OwnerFab{left:auto !important;right:12px !important;width:calc(33.3334% - 24px) !important;max-width:none !important;margin:0 !important}',
      'html.v403Split #ch3App #v385AutoFab{bottom:calc(196px + env(safe-area-inset-bottom,0px)) !important}',
      'html.v403Split #ch3App .ch3-header{gap:4px !important;padding:0 6px !important}',
      'html.v403Split #ch3App .ch3-brandsub{display:none !important}',
      '.v403Ch3Btns{flex:none;display:inline-flex;align-items:center;gap:2px}',
      '.v403Wb{flex:none;width:30px !important;height:30px !important;min-height:0 !important}',
      /* ---------- ⑦ v403 오너 모드 최대화(넓은 화면 ≥900px) — 720px 가운데 정렬 · 탭 3개 한 줄 균등 ---------- */
      '@media (min-width:900px){#v381OwnerModal.v402OwnerMax .v381Sheet > *{max-width:720px !important;width:100% !important;margin-left:auto !important;margin-right:auto !important;box-sizing:border-box !important}}',
      '@media (min-width:900px){#v381OwnerModal.v402OwnerMax .v381Sheet > #v393OwnerTabs{display:flex !important;flex-wrap:nowrap !important;gap:8px !important;margin:8px auto !important}}',
      '@media (min-width:900px){#v381OwnerModal.v402OwnerMax .v381Sheet > #v393OwnerTabs > .v381Tab{flex:1 1 0 !important;width:auto !important;min-width:0 !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important}}',
      '@media (min-width:900px){#v381OwnerModal.v402OwnerMax .v381Sheet > #v396OwnerContactBtn{display:block !important;width:100% !important;max-width:720px !important;margin:14px auto 4px !important}}',
      '@media (min-width:900px){#v381OwnerModal.v402OwnerMax .v381Sheet > #v381OwnerBody #v381OBBasicSave{max-width:720px;margin-left:auto;margin-right:auto}}',
      /* ---------- ⑧ v404 상호작용 시트는 항상 창·작업 표시줄 위 (P0: [바로 예약] 확인 모달이 BeeChat·분할 창 뒤로 가리던 문제) ---------- */
      '.v381Overlay{z-index:100069 !important}',
      /* v415 ① 140번: QR 스캔 오버레이를 분할 창·시트·작업 표시줄보다 항상 위 최상위로(100500) */
      '#v357QrScan{z-index:100500 !important}',
      /* ---------- ⑨ v404 2분할(가로) — 예약 현황 50% | HoneyWay 50% ---------- */
      'html.v403Split.v404Split2 #v389Win{width:50% !important;border-right:1px solid #CDB25C !important}',
      'html.v403Split.v404Split2 #v400HwWin{left:50% !important;width:50% !important;border-left:1px solid #CDB25C !important;border-right:0 !important}',
      /* ---------- ⑩ v404 세로(폰·세로 태블릿) 2·3분할 스택 — 위에서 아래로 꽉 찬 분할 ---------- */
      'html.v403Split.v404Stack{--v404Unit:calc((100dvh - var(--v402DockH,0px)) / 3)}',
      'html.v403Split.v404Stack.v404Split2{--v404Unit:calc((100dvh - var(--v402DockH,0px)) / 2)}',
      'html.v403Split.v404Stack #v389Win{left:0 !important;right:0 !important;top:0 !important;width:auto !important;height:var(--v404Unit) !important;border:0 !important;border-bottom:1px solid #CDB25C !important;border-radius:0 !important}',
      'html.v403Split.v404Stack #v400HwWin{left:0 !important;right:0 !important;top:var(--v404Unit) !important;width:auto !important;height:var(--v404Unit) !important;border:0 !important;border-bottom:1px solid #CDB25C !important;border-radius:0 !important}',
      'html.v403Split.v404Stack #ch3App{left:0 !important;right:0 !important;top:calc(var(--v404Unit) * 2) !important;bottom:var(--v402DockH,0px) !important;width:auto !important;height:auto !important;border:0 !important;border-radius:0 !important}',
      'html.v403Split.v404Stack #ch3App .v396OwnerFab{width:auto !important;left:auto !important;right:12px !important}',
      'html.v403Split.v404Stack #ch3App #v385AutoFab{bottom:calc(24px + env(safe-area-inset-bottom,0px)) !important}',
      /* v404 2분할에서는 BeeChat 이 분할 칸에 끼지 않게 제 박스(전체 화면 기본 · z 99990)로 둔다 — 2분할 분할 창(z 100062)이 위를 덮는다 */
      'html.v403Split.v404Split2 #ch3App{left:0 !important;right:0 !important;top:0 !important;bottom:0 !important;width:auto !important;height:auto !important;border:0 !important;border-radius:0 !important;z-index:99990 !important}',
      /* ---------- ⑪ v404 폰 콤팩트 단일 행 작업 표시줄 (≤599px) ---------- */
      '@media (max-width:949px){#v402Dock{gap:2px;padding:4px 4px calc(4px + var(--jb-sab, env(safe-area-inset-bottom,0px)));min-height:0;align-items:stretch}}',
      '@media (max-width:949px){#v402Dock .v402DockBtn{flex:1 1 0 !important;min-width:0;flex-direction:column;justify-content:center;gap:1px;padding:0 1px;min-height:46px;border-radius:9px;font-size:8px;font-weight:800;line-height:1.05;letter-spacing:-.3px;overflow:visible;position:relative}}',
      '@media (max-width:949px){#v402Dock .v402DockBtn::before{content:attr(data-ic);display:block;font-size:15px;line-height:1;font-weight:400;letter-spacing:0}}',
      '@media (max-width:949px){#v402Dock .v402DockSep,#v402Dock .v402DockSp{display:none}}',
      '@media (max-width:949px){#v402Dock .v402DockRoom{display:none !important}}',
      '@media (max-width:949px){#v402Dock .v402DockBadge{position:absolute;top:1px;right:1px;min-width:14px;height:14px;padding:0 3px;font-size:8.5px}}',
      '@media (min-width:950px){#v402Dock .v402DockBtn::before{display:none}}',
      '#v402Dock .v404Lb{display:inline-block;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
      '#v402Dock .v404DockAct.on{background:linear-gradient(135deg,#FFB347,#F97316);color:#2B1200;border-color:#7C2D12}',
      'html[data-theme="dark"] #v402Dock .v404DockAct.on{background:linear-gradient(135deg,#FDBA74,#F97316);color:#1F0F00;border-color:#FDBA74}',
      /* ---------- ⑫ v405 조건부 중복 정리 · 세로(폰) 예약 대화 칸 · 번역기 자막 ---------- */
      'html.v402DockOn #ch3Tabs5 .ch3-tabAuto{display:none !important}',
      'html.v402DockOn.v405Land #v400HwBody .v400HwBtns{display:none !important}',
      '.v381OwnerBar{flex-wrap:nowrap !important;gap:6px !important}',
      '.v381OwnerBar .v381BtnSm{white-space:nowrap !important}',
      '.v381OwnerBar #v381OwnerPreviewBtn{display:none !important}',
      '#v389OpenWinBtn{white-space:nowrap !important;flex:0 0 auto}',
      /* v405 세로(폰) 포스 창 — 2분할·3분할의 아래 칸 = 예약 대화(#v400ChatWin) */
      'html.v403Split.v404Stack.v405ChatPane #v400HwWin{display:none !important}',
      'html.v403Split.v404Stack.v405ChatPane #v400ChatWin{position:fixed !important;left:0 !important;right:0 !important;top:var(--v404Unit) !important;width:auto !important;height:var(--v404Unit) !important;max-width:none !important;max-height:none !important;margin:0 !important;border:0 !important;border-bottom:1px solid #CDB25C !important;border-radius:0 !important;box-shadow:none !important;z-index:100062 !important}',
      'html.v403Split.v404Stack.v405ChatPane.v404Split2 #v400ChatWin{border-bottom:0 !important}',
      'html.v403Split.v404Stack.v405ChatPane #v400ChatWin .v402Resize,html.v403Split.v404Stack.v405ChatPane #v400ChatWin .v400SizeBar{display:none !important}',
      'html.v403Split.v404Stack.v405ChatPane #v400ChatWin .v400Tbar{flex:none}',
      /* v405 번역기 정중앙 큰 글씨 투명 자막 — 터치 통과(pointer-events none) */
      '#v405Cap{position:fixed;left:0;right:0;top:50%;transform:translateY(-50%);z-index:100067;pointer-events:none;text-align:center;padding:0 12px;box-sizing:border-box;display:none}',
      '#v405Cap.on{display:block}',
      '#v405Cap i{display:-webkit-box;margin:0 auto;max-width:100%;font-style:normal;font-weight:900;font-size:clamp(26px,6.4vw,70px);line-height:1.18;letter-spacing:-.6px;color:#FFFFFF;text-shadow:0 3px 16px rgba(0,0,0,.92),0 1px 5px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.95);word-break:keep-all;overflow-wrap:anywhere;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;white-space:normal;text-align:center}',
      /* ---------- ⑭ v415 ① 140번: QR 스캔 ON/OFF 토글 — 스캔 중에도 하단 바의 [QR 스캔] 을 다시 누를 수 있게 ---------- */
      'html.v415QrOn #v402Dock{z-index:100600 !important}',
      'html.v415QrOn #v402Dock #v402DockQr{background:linear-gradient(135deg,#FFB347,#F97316);color:#2B1200;border-color:#7C2D12}',
      /* ---------- ⑮ v415 ② 141번: 태블릿 3분할 고정 슬롯 타일링 — 닫힌 칸은 빈 슬롯, 하단 바에서 자동 도킹 ---------- */
      '.v415Slot{position:fixed;top:0;height:calc(100dvh - var(--v402DockH,0px));z-index:100060;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;box-sizing:border-box;background:#F8FAFC;border-right:1px solid #CDB25C;color:#64748B;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;text-align:center;padding:12px}',
      'html[data-theme="dark"] .v415Slot{background:#12151C;color:#94A3B8}',
      '.v415Slot[hidden]{display:none !important}',
      '.v415Slot[data-v415-slot="A"]{left:0;width:33.3333%}',
      '.v415Slot[data-v415-slot="B"]{left:33.3333%;width:33.3333%}',
      '.v415Slot[data-v415-slot="C"]{left:66.6666%;width:33.3334%;border-right:0}',
      'html.v404Stack .v415Slot{left:0 !important;right:0 !important;width:auto !important;border-right:0 !important;border-bottom:1px solid #CDB25C;height:var(--v404Unit)}',
      'html.v404Stack .v415Slot[data-v415-slot="A"]{top:0}',
      'html.v404Stack .v415Slot[data-v415-slot="B"]{top:var(--v404Unit)}',
      'html.v404Stack .v415Slot[data-v415-slot="C"]{top:calc(var(--v404Unit) * 2);border-bottom:0}',
      '.v415Slot b{font-size:13px;font-weight:900;letter-spacing:-.2px;color:#475569}',
      'html[data-theme="dark"] .v415Slot b{color:#CBD5E1}',
      '.v415Slot span{font-size:11.5px;font-weight:700;line-height:1.45;word-break:keep-all}',
      '.v415Slot button{min-height:36px;padding:0 14px;border-radius:10px;border:1.5px solid #94A3B8;background:#FFFFFF;color:#1F2937;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}',
      'html[data-theme="dark"] .v415Slot button{background:#1C2028;color:#F2F4F8;border-color:#475569}',
      /* v415 ③ 139번: 3분할에서 [대화] 로 연 예약 대화방 창(#v400ChatWin)은 분할 창 위 · 작업 표시줄 아래 최상단 */
      'html.v403Split #v400ChatWin{z-index:100066 !important}',
      /* v415 ②: 오너 모드 창을 빈 슬롯에 타일로 도킹 */
      'html[data-v415-owner-slot] #v381OwnerModal{left:0 !important;top:0 !important;bottom:var(--v402DockH,0px) !important;padding:0 !important;background:transparent !important;justify-content:stretch !important;align-items:stretch !important;z-index:100062 !important}',
      'html[data-v415-owner-slot="A"] #v381OwnerModal{left:0 !important;right:auto !important;width:33.3333% !important}',
      'html[data-v415-owner-slot="B"] #v381OwnerModal{left:33.3333% !important;right:auto !important;width:33.3333% !important}',
      'html[data-v415-owner-slot="C"] #v381OwnerModal{left:66.6666% !important;right:auto !important;width:33.3334% !important}',
      'html.v404Stack[data-v415-owner-slot] #v381OwnerModal{left:0 !important;right:0 !important;width:auto !important;height:var(--v404Unit) !important;bottom:auto !important}',
      'html.v404Stack[data-v415-owner-slot="A"] #v381OwnerModal{top:0 !important}',
      'html.v404Stack[data-v415-owner-slot="B"] #v381OwnerModal{top:var(--v404Unit) !important}',
      'html.v404Stack[data-v415-owner-slot="C"] #v381OwnerModal{top:calc(var(--v404Unit) * 2) !important}',
      'html[data-v415-owner-slot] #v381OwnerModal .v381Sheet{width:100% !important;max-width:none !important;height:100% !important;max-height:none !important;border-radius:0 !important;border:1px solid #CDB25C;box-sizing:border-box}',
      /* ---------- ⑯ v417 3분할 최종: [예약 현황 | BeeChat | 간편 POS] · 슬롯 상단 바 · 개별 ON/OFF · 자유 스위치 ---------- */
      '#v402DockChat,#v402DockHw,#v402DockRoom{display:none !important}',
      'html[data-font-family] #v402Dock,html[data-font-family] #v402Dock *,html[data-font-family] .v417Bar,html[data-font-family] .v417Bar *,html[data-font-family] .v417Empty,html[data-font-family] .v417Empty *{font-family:inherit !important}',
      '.v417Bar{position:fixed;top:0;left:0;z-index:100065;display:flex;align-items:center;gap:4px;height:' + V417_BARH + 'px;padding:0 4px 0 5px;box-sizing:border-box;background:#FFF6D6;border-bottom:1.5px solid #E3CF92;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}',
      'html[data-theme="dark"] .v417Bar{background:#1C2028;border-bottom-color:#C9A300}',
      '.v417Bar[hidden]{display:none !important}',
      '.v417Bar b.v417BarTtl{flex:none;font-size:11px;font-weight:900;color:#5B4A18;white-space:nowrap;letter-spacing:-.2px}',
      'html[data-theme="dark"] .v417Bar b.v417BarTtl{color:#FDE68A}',
      '.v417Sel{flex:1 1 auto;min-width:0;height:23px;border:1.5px solid #D9C27A;border-radius:7px;background:#FFFFFF;color:#1F2937;font-family:inherit;font-size:11px;font-weight:900;padding:0 2px;cursor:pointer}',
      'html[data-theme="dark"] .v417Sel{background:#11151C;color:#F2F4F8;border-color:#475569}',
      '.v417Off{flex:none;width:26px;height:23px;padding:0;border-radius:7px;border:1.5px solid #94A3B8;background:#FFFFFF;color:#1F2937;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer}',
      '.v417Off.on{background:#2B2110;color:#FDE68A;border-color:#2B2110}',
      'html[data-theme="dark"] .v417Off{background:#1C2028;color:#F2F4F8;border-color:#475569}',
      'html[data-theme="dark"] .v417Off.on{background:#FDE68A;color:#171200;border-color:#FDE68A}',
      '.v417Empty{position:fixed;z-index:100060;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;box-sizing:border-box;background:#F8FAFC;color:#64748B;border-right:1px solid #CDB25C;text-align:center;padding:8px;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}',
      'html[data-theme="dark"] .v417Empty{background:#12151C;color:#94A3B8}',
      '.v417Empty[hidden]{display:none !important}',
      '.v417Empty b{font-size:13px;font-weight:900;color:#475569}',
      'html[data-theme="dark"] .v417Empty b{color:#CBD5E1}',
      '.v417Empty span{font-size:11.5px;font-weight:700;line-height:1.45;word-break:keep-all}',
      '.v417Empty button{min-height:34px;padding:0 14px;border-radius:10px;border:1.5px solid #94A3B8;background:#FFFFFF;color:#1F2937;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}',
      'html[data-theme="dark"] .v417Empty button{background:#1C2028;color:#F2F4F8;border-color:#475569}',
      /* v417: 슬롯에 도킹된 창 — CSS 변수(--v417L/T/W/H) 로 자리를 잡는다 (가로·세로 공통) */
      'html.v403Split #v389Win.v417InSlot,html.v403Split #ch3App.v417InSlot,html.v403Split #v417Pos.v417InSlot,html.v403Split #v381OwnerModal.v417InSlot{position:fixed !important;left:var(--v417L) !important;top:var(--v417T) !important;right:auto !important;bottom:auto !important;width:var(--v417W) !important;height:var(--v417H) !important;max-width:none !important;max-height:none !important;margin:0 !important;border:0 !important;border-radius:0 !important;box-shadow:none !important;transform:none !important;z-index:var(--v417Z,100062) !important}',
      'html.v403Split #v389Win.v417InSlot.v417Br,html.v403Split #ch3App.v417InSlot.v417Br,html.v403Split #v417Pos.v417InSlot.v417Br,html.v403Split #v381OwnerModal.v417InSlot.v417Br{border-right:1px solid #CDB25C !important}',
      'html.v403Split #v389Win.v417InSlot.v417Bb,html.v403Split #ch3App.v417InSlot.v417Bb,html.v403Split #v417Pos.v417InSlot.v417Bb,html.v403Split #v381OwnerModal.v417InSlot.v417Bb{border-bottom:1px solid #CDB25C !important}',
      'html.v403Split #v381OwnerModal.v417InSlot{align-items:stretch !important;justify-content:stretch !important;padding:0 !important;background:transparent !important}',
      'html.v403Split #v381OwnerModal.v417InSlot .v381Sheet{width:100% !important;max-width:none !important;height:100% !important;max-height:none !important;border-radius:0 !important;box-sizing:border-box;overflow-y:auto}',
      'html.v403Split #v389Win.v417InSlot.v389Max{height:var(--v417H) !important}',
      'html.v403Split #v389Win.v417InSlot .v389Body,html.v403Split #ch3App.v417InSlot .ch3-main{overscroll-behavior:contain;-webkit-overflow-scrolling:touch}'
    ].join('\n');
  }
  function injectCss() {
    try {
      if (el('v402Css')) return;
      var st = document.createElement('style'); st.id = 'v402Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ④ bringToFront (z-index 관리)
     ===================================================================== */
  function layerEl(kind) {
    var id = LAYER_IDS[kind];
    return id ? el(id) : null;
  }
  function bringToFront(kind) {
    if (!kind) return false;
    var n = layerEl(kind); if (!n) return false;
    var i = S.layers.indexOf(kind); if (i >= 0) S.layers.splice(i, 1);
    S.layers.push(kind);
    for (var k = 0; k < S.layers.length; k++) {
      var m = layerEl(S.layers[k]); if (!m) continue;
      var z = String(Z_BASE + k);
      try { if (m.style.zIndex !== z) m.style.zIndex = z; } catch (e0) { }
    }
    return true;
  }
  function topLayer() { return S.layers.length ? S.layers[S.layers.length - 1] : ''; }
  function layerZ(kind) { try { var n = layerEl(kind); return n ? Number(n.style.zIndex || 0) : 0; } catch (e) { return 0; } }

  function attachLayerObs(n) {
    if (!n || n.__v402lobs) return;
    n.__v402lobs = true;
    try {
      var mo = new MutationObserver(function () { checkVis(); });
      mo.observe(n, { attributes: true, attributeFilter: ['hidden'] });
    } catch (e) { }
  }
  /* 새로 보이게 된 창(열림) → 자동으로 맨 앞으로 */
  function checkVis() {
    for (var i = 0; i < LAYER_KINDS.length; i++) {
      var k = LAYER_KINDS[i]; var n = layerEl(k);
      if (n) attachLayerObs(n);
      var v = !!(n && isShown(n));
      if (v && !S.vis[k]) bringToFront(k);
      S.vis[k] = v;
    }
    var sw = qs('.ch3-sheet-wrap');
    S.vis.ch3 = !!(sw && isShown(sw));
  }
  function onPointerDown(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v402Dock')) return;
      /* v403 3분할: 고정된 세 열에서는 머리글 드래그를 막는다(버튼은 그대로 동작) */
      if (S.split && !tg.closest('button') && tg.closest('#v400HwBar, #v389Tbar, #v400ChatBar')) { try { ev.stopPropagation(); } catch (eD) { } return; }
      var k = '';
      if (tg.closest('#v400HwWin')) k = 'hw';
      else if (tg.closest('#v400ChatWin')) k = 'chat';
      else if (tg.closest('#v389Win')) k = 'v389';
      else if (tg.closest('#v381OwnerModal')) k = 'owner';
      else if (tg.closest('.ch3-sheet-wrap')) k = 'ch3';
      if (!k) return;
      bringToFront(k);
    } catch (e) { }
  }

  /* =====================================================================
     ① 하단 작업 표시줄
     ===================================================================== */
  function ensureDock() {
    var d = el('v402Dock');
    if (d) return d;
    injectCss();
    d = document.createElement('div');
    d.id = 'v402Dock'; d.className = 'v402Dock'; d.hidden = true;
    d.setAttribute('role', 'toolbar'); d.setAttribute('aria-label', '작업 표시줄');
    d.innerHTML =
      '<button type="button" class="v402DockBtn v402DockHome" id="v402DockHome" data-v402-dock="home" aria-label="홈으로" data-ic="←" data-full="← 홈" data-short="홈"><span class="v404Lb">← 홈</span></button>' +
      '<span class="v402DockSep" aria-hidden="true"></span>' +
      /* v417: HoneyWay 버튼 제거 → 간편 POS 로 교체 · 예약 대화 버튼/알약(“대화 · ○○”) 제거 */
      '<button type="button" class="v402DockBtn" id="v402DockPos" data-v402-dock="pos" data-ic="▤" data-full="간편 POS" data-short="POS" aria-pressed="false"><span class="v404Lb">간편 POS</span></button>' +
      '<button type="button" class="v402DockBtn" id="v402DockV389" data-v402-dock="v389" data-ic="▦" data-full="예약 현황" data-short="예약"><span class="v404Lb">예약 현황</span><em class="v402DockBadge amber" id="v402DockV389Badge" hidden>0</em></button>' +
      '<button type="button" class="v402DockBtn" id="v402DockCh3" data-v402-dock="ch3" data-ic="◉" data-full="BeeChat" data-short="비챗"><span class="v404Lb">BeeChat</span></button>' +
      '<button type="button" class="v402DockBtn" id="v402DockOwner" data-v402-dock="owner" data-ic="◎" data-full="오너 모드" data-short="오너"><span class="v404Lb">오너 모드</span></button>' +
      '<span class="v402DockSep" aria-hidden="true"></span>' +
      '<button type="button" class="v402DockBtn v403DockSplit v404DockSplit2" id="v402DockSplit2" data-v402-dock="split2" data-ic="◫" data-full="2분할" data-short="2분할" aria-pressed="false" hidden><span class="v404Lb">2분할</span></button>' +
      '<button type="button" class="v402DockBtn v403DockSplit" id="v402DockSplit" data-v402-dock="split" data-ic="▥" data-full="3분할" data-short="3분할" aria-pressed="false" hidden><span class="v404Lb">3분할</span></button>' +
      '<span class="v402DockSep" aria-hidden="true"></span>' +
      '<button type="button" class="v402DockBtn v404DockAct" id="v402DockHands" data-v402-dock="hands" data-ic="♬" data-full="번역기" data-short="번역" aria-pressed="false"><span class="v404Lb">번역기</span></button>' +
      '<button type="button" class="v402DockBtn v404DockAct" id="v402DockQr" data-v402-dock="qr" data-ic="▩" data-full="QR 스캔" data-short="QR"><span class="v404Lb">QR 스캔</span></button>' +
      '<button type="button" class="v402DockBtn v404DockAct" id="v402DockTts" data-v402-dock="tts" data-ic="♪" data-full="스피커" data-short="스피커" aria-pressed="false"><span class="v404Lb">스피커</span></button>' +
      '<span class="v402DockSp" aria-hidden="true"></span>';
    (document.body || document.documentElement).appendChild(d);
    d.addEventListener('click', onDockClick, false);
    return d;
  }
  function onDockClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b = tg.closest('[data-v402-dock]'); if (!b) return;
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      dockAction(String(b.getAttribute('data-v402-dock') || ''));
    } catch (e) { }
  }
  function closeDialerIfOpen() {
    try {
      var dl = el('v374Dialer');
      if (dl && !dl.hidden && hasClass(dl, 'v374DialOpen')) {
        if (window.jb374Beep && jb374Beep.dialer && typeof jb374Beep.dialer.close === 'function') jb374Beep.dialer.close();
      }
    } catch (e) { }
  }
  function syncDockZ() {
    var d = el('v402Dock'); if (!d) return;
    var open = false;
    try { var dl = el('v374Dialer'); open = !!(dl && !dl.hidden && hasClass(dl, 'v374DialOpen')); } catch (e0) { }
    var z = open ? '160001' : String(Z_DOCK);
    try { if (d.style.zIndex !== z) d.style.zIndex = z; } catch (e1) { }
  }
  function reapplyLayouts() {
    try { var p = P400(); if (p && p.isAuthed && p.isAuthed() && p.applyLayout) p.applyLayout(); } catch (e0) { }
    try { var w = W389(); if (w && w.state && w.state().owner && w.applyWinLayout) w.applyWinLayout(); } catch (e1) { }
  }
  function setDockVisible(show) {
    var d = el('v402Dock');
    var root = document.documentElement;
    if (!show) {
      if (d) d.hidden = true;
      removeClass(root, 'v402DockOn');
      try { root.style.setProperty('--v402DockH', '0px'); } catch (e0) { }
      S.landCls = '';
      if (S.dockVisible) { S.dockVisible = false; S.dockH = 0; try { reapplyLayouts(); } catch (e1) { } }
      S.dockVisible = false; S.dockH = 0;
      return false;
    }
    if (!d) d = ensureDock();
    if (d.hidden) d.hidden = false;
    if (!hasClass(root, 'v402DockOn')) addClass(root, 'v402DockOn');
    var h = d.offsetHeight || 56;
    if (h !== S.dockH) { S.dockH = h; try { root.style.setProperty('--v402DockH', h + 'px'); } catch (e2) { } }
    if (!S.dockVisible) { S.dockVisible = true; try { reapplyLayouts(); } catch (e3) { } }
    return true;
  }
  function syncDock() {
    /* v404: 오너·직원 세션이면 화면 폭과 상관없이 작업 표시줄 표시 (가로 ≥900 · 세로·폰 390×844 · 768×1024)
       v410: 오너 모드 토글 OFF 면 숨김 */
    var show = isAuthed() && !ownerModeOff410();
    return setDockVisible(show);
  }
  function badgeNum(which) {
    try {
      var w = W389();
      if (w && w.badges && typeof w.badges[which] === 'function') return Number(w.badges[which]()) || 0;
    } catch (e) { }
    return 0;
  }
  function setDockBadge(id, n) {
    var b = el(id); if (!b) return;
    var v = Number(n) || 0;
    if (v > 0) { var t = v > 99 ? '99+' : String(v); if (b.textContent !== t) b.textContent = t; if (b.hidden) b.hidden = false; }
    else { if (!b.hidden) b.hidden = true; }
  }
  function setOn(id, on) { var b = el(id); if (!b) return; if (on) addClass(b, 'on'); else removeClass(b, 'on'); }
  function setPressed(id, on) { var b = el(id); if (!b) return; var v = on ? 'true' : 'false'; if (b.getAttribute('aria-pressed') !== v) b.setAttribute('aria-pressed', v); }

  /* v404: 폰(≤599px) 콤팩트 작업 표시줄 — 버튼 이름을 짧은 이름으로 바꾼다 (넓은 화면은 원래 이름) */
  function applyDockLabels() {
    try {
      var compact = isPhoneWidth();
      S.compact = compact;
      var ids = ['v402DockPos', 'v402DockV389', 'v402DockCh3', 'v402DockOwner', 'v402DockSplit2', 'v402DockSplit', 'v402DockHands', 'v402DockQr', 'v402DockTts'];
      for (var i = 0; i < ids.length; i++) {
        var b = el(ids[i]); if (!b) continue;
        var lb = qs('.v404Lb', b); if (!lb) continue;
        var t = compact ? (b.getAttribute('data-short') || '') : (b.getAttribute('data-full') || '');
        if (lb.textContent !== t) lb.textContent = t;
      }
      updateHomeBtn();
    } catch (e) { }
  }
  /* v404: [← 홈] ↔ [포스] 버튼 이름·아이콘 */
  function updateHomeBtn() {
    var b = el('v402DockHome'); if (!b) return;
    if (S.posHome) { b.setAttribute('data-full', '포스'); b.setAttribute('data-short', '포스'); b.setAttribute('data-ic', '▣'); b.setAttribute('aria-label', '포스로 돌아가기'); }
    else { b.setAttribute('data-full', '← 홈'); b.setAttribute('data-short', '홈'); b.setAttribute('data-ic', '←'); b.setAttribute('aria-label', '홈으로'); }
    var lb = qs('.v404Lb', b);
    if (lb) { var t = isPhoneWidth() ? b.getAttribute('data-short') : b.getAttribute('data-full'); if (lb.textContent !== t) lb.textContent = t; }
    if (S.posHome) addClass(b, 'pos'); else removeClass(b, 'pos');
  }
  /* v405: 가로(태블릿·PC) ↔ 세로(폰) 조건부 작업 표시줄 — 가로는 4창(예약 대화 제거) · 세로는 3창(예약 현황 · 예약 대화 · 오너 모드) */
  function applyDockOrientation() {
    var d = el('v402Dock'); if (!d || d.hidden) return;
    var root = document.documentElement;
    var stacked = isStacked();
    var sig = stacked ? 'P' : 'L';
    if (S.landCls === sig) return;
    S.landCls = sig;
    if (stacked) { addClass(root, 'v405Port'); removeClass(root, 'v405Land'); }
    else { addClass(root, 'v405Land'); removeClass(root, 'v405Port'); }
  }
  function H221() { try { return window.jb221 || null; } catch (e) { return null; } }
  function handsOn() { try { var h = H221(); return !!(h && typeof h.earOn === 'function' && h.earOn()); } catch (e) { return false; } }
  /* v405: [스피커] WebView — AndroidNative.speak(4인자 래퍼 · ok) → AndroidBridge.speak(3인자) → speechSynthesis 순서 */
  function nativeTts() { try { var n = window.AndroidNative; if (n && n.ok && typeof n.speak === 'function') return n; } catch (e) { } return null; }
  function bridgeTts() { try { var b = window.AndroidBridge; if (b && typeof b.speak === 'function') return b; } catch (e) { } return null; }
  function webTts() { try { return (typeof window.speechSynthesis !== 'undefined' && !!window.speechSynthesis && typeof window.SpeechSynthesisUtterance !== 'undefined'); } catch (e) { return false; } }
  function ttsSupported() { return !!(webTts() || nativeTts() || bridgeTts()); }
  function stopSpeak() {
    try { if (window.speechSynthesis && typeof window.speechSynthesis.cancel === 'function') window.speechSynthesis.cancel(); } catch (e0) { }
    try { var n = window.AndroidNative; if (n && typeof n.stopSpeech === 'function') n.stopSpeech(); } catch (e1) { }
    try { var b = window.AndroidBridge; if (b && typeof b.stopSpeaking === 'function') b.stopSpeaking(); } catch (e2) { }
  }

  /* =====================================================================
     ⑬ v405 번역기 정중앙 큰 글씨 투명 자막
        · hands-free ON 일 때만 표시 · jb332EarTts(번역문) / #out 번역 결과 DOM 변화에 연결
        · window.jb405Caption(text) — 테스트·수동 표시 훅 (hands-free ON 상태에서 표시)
     ===================================================================== */
  function capEl() {
    var c = el('v405Cap');
    if (c) return c;
    try {
      c = document.createElement('div'); c.id = 'v405Cap'; c.setAttribute('aria-hidden', 'true');
      c.innerHTML = '<i></i>';
      (document.body || document.documentElement).appendChild(c);
    } catch (e) { }
    return c;
  }
  function captionShow(text) {
    var t = String(text == null ? '' : text).replace(/\s+/g, ' ').trim();
    if (!t) return false;
    if (!handsOn()) return false;
    var c = capEl(); if (!c) return false;
    var i = qs('i', c) || c;
    if (i.textContent !== t) i.textContent = t;
    addClass(c, 'on');
    S.capText = t; S.capAt = Date.now();
    return true;
  }
  function captionHide() {
    S.capText = ''; S.capAt = 0;
    var c = el('v405Cap');
    if (c) {
      removeClass(c, 'on');
      var i = qs('i', c); if (i) i.textContent = '';
    }
  }
  window.jb405Caption = function (text) { return captionShow(text); };
  window.jb405CaptionHide = function () { captionHide(); return true; };
  function hookEarTts() {
    try {
      if (typeof window.jb332EarTts === 'function' && !window.jb332EarTts.__v405w) {
        var orig = window.jb332EarTts;
        var w = function (on, text) { try { if (on && text) captionShow(text); } catch (eC) { } return orig.apply(this, arguments); };
        w.__v405w = true; window.jb332EarTts = w;
      }
    } catch (e) { }
  }
  function hookOutObs() {
    try {
      var o = el('out'); if (!o || o.__v405obs) return;
      o.__v405obs = true;
      var mo = new MutationObserver(function () {
        try {
          if (!handsOn()) return;
          var t = String(o.textContent || '').replace(/\s+/g, ' ').trim();
          if (!t || t === '번역이 여기에 나와요') return;
          if (t !== S.capText) captionShow(t);
        } catch (e) { }
      });
      mo.observe(o, { childList: true, subtree: true, characterData: true });
    } catch (e) { }
  }
  function captionArm() {
    if (S.capArmed) return; S.capArmed = true;
    S.capText = ''; S.capAt = 0;
    hookEarTts(); hookOutObs();
    var c = el('v405Cap'); if (c) removeClass(c, 'on');
  }
  function captionSync() {
    if (handsOn()) { if (!S.capArmed) captionArm(); return; }
    if (S.capArmed) S.capArmed = false;
    if (S.capText || (el('v405Cap') && hasClass(el('v405Cap'), 'on'))) captionHide();
  }

  function mainOnly417() { return ownerOpen415() || !!window.__v422MainOnly; }
  function renderDock() {
    if (!S.dockVisible) return;
    try { applyDockOrientation(); } catch (eOri) { }
    var w = W389();
    var v389Visible = false; try { var vs = (w && w.state ? w.state().win : ''); v389Visible = !!(vs === 'open' || vs === 'max') && isShown(el('v389Win')); } catch (e2) { }
    var ownerOpen = ownerOpen415();
    var ch3Open = false; try { var m = window.JB_CH3_MESSENGER; ch3Open = !!(m && typeof m.getState === 'function' && m.getState().open && isShown(el('ch3App'))); } catch (e3b) { }
    var posVis = false; try { posVis = !!(window.jb417Ux && window.jb417Ux.posVisible && window.jb417Ux.posVisible()); } catch (ePos) { }
    var pending = badgeNum('pending'), unseen = badgeNum('unseen'), total = badgeNum('total');
    if (!total && (pending || unseen)) total = pending + unseen;
    /* v417: [오너 모드] 열기 · [저장 · 미리 보기] → [메인] 버튼 하나만 노란 불 ON (나머지 창 버튼 OFF) */
    var mainOnly = mainOnly417();
    var sig = [v389Visible ? 1 : 0, ownerOpen ? 1 : 0, ch3Open ? 1 : 0, posVis ? 1 : 0, pending, unseen, total, mainOnly ? 1 : 0,
      S.split ? 1 : 0, S.preset, S.posHome ? 1 : 0, handsOn() ? 1 : 0, S.tts ? 1 : 0, isPhoneWidth() ? 1 : 0, qrScanVisible() ? 1 : 0,
      S.slots3.join(','), S.slots2.join(','), S.slotOff.A ? 1 : 0, S.slotOff.B ? 1 : 0, S.slotOff.C ? 1 : 0].join('|');
    setOn('v402DockV389', v389Visible && !mainOnly);
    setOn('v402DockOwner', ownerOpen && !mainOnly);
    setOn('v402DockCh3', ch3Open && !mainOnly);
    setOn('v402DockPos', posVis && !mainOnly);
    setOn('v406DockMain', mainOnly);
    setOn('v402DockHw', false); setOn('v402DockChat', false);
    setOn('v402DockHands', handsOn());
    setOn('v402DockTts', !!S.tts);
    setOn('v402DockQr', qrScanVisible());
    setPressed('v402DockHands', handsOn());
    setPressed('v402DockTts', !!S.tts);
    setPressed('v402DockQr', qrScanVisible());
    var posBtn = el('v402DockPos'); if (posBtn) { var pOn = (posVis && !mainOnly) ? 'true' : 'false'; if (posBtn.getAttribute('aria-pressed') !== pOn) posBtn.setAttribute('aria-pressed', pOn); }
    setDockBadge('v402DockV389Badge', pending);
    var room = el('v402DockRoom'); if (room) { if (!room.hidden) room.hidden = true; }
    applyDockLabels();
    S.dockSig = sig;
    updateSplitBtn();
  }
  function openOwnerFromDock() {
    S.ownerPinnedAt = Date.now(); S.ownerUserOpen = true;
    /* v417: [오너 모드] = 내 가게 관리 — 분할을 끊지 않고 분할 창 위에 열었다가 닫으면 그대로 분할로 돌아온다 */
    var om = el('v381OwnerModal');
    if (om && !om.hidden) { bringToFront('owner'); return; }
    try { var p = P400(); if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(false); } catch (e0) { }
    try { var j = J381(); if (j && j.owner && typeof j.owner.open === 'function') j.owner.open(); } catch (e1) { }
    try { ensureOwnerChrome(); } catch (e2) { }
  }
  /* v404: 떠 있는 포스 창(예약 현황 · HoneyWay · 예약 대화 · BeeChat · 오너 모드)을 모두 접는다 */
  function posWinHideAll() {
    var did = false;
    try {
      var p = P400(); var st = (p && p.state) ? p.state() : null;
      if (st && st.chat && st.chat.state === 'open' && typeof p.minimize === 'function') { p.minimize('chat'); did = true; }
      if (st && st.hw && st.hw.state === 'open' && typeof p.minimize === 'function') { p.minimize('hw'); did = true; }
    } catch (e0) { }
    try {
      var w = W389(); var ws = (w && w.state) ? w.state() : null;
      if (ws && (ws.win === 'open' || ws.win === 'max') && typeof w.minimize === 'function') { w.minimize(); did = true; }
    } catch (e1) { }
    try {
      var om = el('v381OwnerModal');
      if (om && !om.hidden) {
        var j = J381();
        if (j && j.sector && typeof j.sector.switchTo === 'function') j.sector.switchTo('user'); else om.hidden = true;
        did = true;
      }
    } catch (e2) { }
    try {
      var rm = el('v381RoomModal');
      if (rm && !rm.hidden) { var j2 = J381(); if (j2 && j2.room && typeof j2.room.close === 'function') j2.room.close(); else rm.hidden = true; did = true; }
    } catch (e3) { }
    try {
      var m = window.JB_CH3_MESSENGER;
      if (m && typeof m.getState === 'function' && m.getState().open && typeof window.jbCloseMessenger === 'function') { window.jbCloseMessenger(); did = true; }
    } catch (e4) { }
    try { var ovs = qsa('.v381Overlay'); for (var i = 0; i < ovs.length; i++) { if (ovs[i] && !ovs[i].hidden) { ovs[i].hidden = true; did = true; } } } catch (e5) { }
    return did;
  }
  /* v404: [← 홈] — 포스 창을 전부 접고 분할을 풀어 번역기 홈 화면을 가림 없이 보여 준다. 버튼은 [포스] 로. */
  function goHome() {
    var did = false;
    try { closeDialerIfOpen(); } catch (eD) { }
    try { S.splitChatMin = false; } catch (eSC) { }
    if (S.split) { exitSplit(true, false); did = true; }
    if (posWinHideAll()) did = true;
    S.posHome = true;
    S.ownerMax = false;
    try { removeClass(el('v381OwnerModal'), 'v402OwnerMax'); } catch (eM) { }
    try { reapplyLayouts(); } catch (e1) { }
    try { window.scrollTo(0, 0); } catch (e4) { }
    updateHomeBtn();
    updateSplitBtn();
    return did;
  }
  /* v404: [포스] — 보던 분할(2분할 or 3분할) 그대로 포스 창 복귀 */
  function enterPos() {
    S.posHome = false;
    var pr = (S.preset === '2' || S.preset === '3') ? S.preset : loadPreset();
    var ok = enterSplit(true, pr);
    updateHomeBtn();
    return ok;
  }

  /* =====================================================================
     ⑪ v404 하단 3총사 — 번역기 · QR 스캔 · 스피커 (번역기 ↔ 스피커 상호 배타)
     ===================================================================== */
  function toggleHands() {
    var h = H221();
    if (!h || typeof h.earToggle !== 'function') { toast('번역기는 지원되지 않는 기기예요'); return false; }
    var was = handsOn();
    var preTts = !!S.tts;
    try { h.earToggle(); } catch (e0) { }
    var now = handsOn();
    S.hands = now;
    /* v422 ⑧: 번역기 ON → 스피커 자동 OFF · OFF → 켜기 직전 상태 그대로 복구(기본 ON) */
    if (now) {
      S.handsTtsPrev = preTts ? 1 : 0;
      if (S.tts) { try { setTts(false, true); } catch (eT0) { S.tts = false; } }
      captionArm();
      try { toast('번역기를 켜서 스피커를 자동으로 껐어요'); } catch (eT1) { }
    } else {
      captionHide();
      var want = (S.handsTtsPrev === null || S.handsTtsPrev === undefined) ? true : !!S.handsTtsPrev;
      S.handsTtsPrev = null;
      if (want && !S.tts) { try { setTts(true, true); } catch (eT2) { } }
      else if (!want && S.tts) { try { setTts(false, true); } catch (eT3) { } }
      if (was && !now) { try { toast(want ? '번역기를 껐어요 · 스피커를 다시 켰어요' : '번역기 모드를 껐어요'); } catch (eT4) { } }
    }
    setOn('v402DockHands', now); setPressed('v402DockHands', now);
    setOn('v402DockTts', !!S.tts); setPressed('v402DockTts', !!S.tts);
    return now;
  }
  /* v405: 네이티브(AndroidNative.speak → AndroidBridge.speak) 우선 · 없으면 웹 speechSynthesis */
  function speak(text) {
    var t = String(text == null ? '' : text).replace(/\s+/g, ' ').trim();
    if (!t) return false;
    var logTxt = t.length > 140 ? t.slice(0, 140) : t;
    var done = false, via = '';
    /* ① AndroidBridge.speak(문장, 언어, 덕킹) — 발화 id(문자열)를 돌려주면 성공 (v398 오너 음성 안내와 같은 경로) */
    var B = bridgeTts();
    if (B) {
      try {
        var r = B.speak(t, 'ko-KR', true);
        if (r !== '' && r !== undefined && r !== null) { done = true; via = 'bridge'; }
      } catch (eB) { }
    }
    /* ② AndroidNative.speak(문장, 언어, onDone, 덕킹) 래퍼 — 브리지가 id 를 안 주고 앱 다리(ok)만 있을 때
          · 래퍼는 B.speak 이 빈 id 를 돌려주면 onDone(false) 를 같은 틱에 부른다 → 그때는 실패로 보고 다음 경로로 넘어간다 */
    if (!done) {
      var N = nativeTts();
      if (N && typeof N.speak === 'function') {
        var nState = 0;   /* 0 확인 중 · 1 성공(비동기 접수) · -1 실패 */
        try {
          N.speak(t, 'ko-KR', function (ok) { nState = ok ? 1 : -1; }, true);
          if (nState === 0) nState = 1;   /* 콜백이 아직 안 오면 접수된 것 — 발화 완료는 ttsDone 이벤트가 따로 알린다 */
        } catch (eN) { nState = -1; }
        if (nState === 1) { done = true; via = 'native'; }
      }
    }
    if (!done && webTts()) {
      try {
        var u = new window.SpeechSynthesisUtterance(t);
        u.lang = 'ko-KR'; u.rate = 1;
        try { if (typeof window.speechSynthesis.cancel === 'function') window.speechSynthesis.cancel(); } catch (eC) { }
        window.speechSynthesis.speak(u);
        done = true; via = 'web';
      } catch (eW) { done = false; }
    }
    if (!done) return false;
    S.ttsLog.push(logTxt);
    if (S.ttsLog.length > 20) S.ttsLog.shift();
    S.speakLog.push({ text: logTxt, via: via, at: Date.now() });
    if (S.speakLog.length > 30) S.speakLog.shift();
    return true;
  }
  function chatIncomingItems() {
    var out = [];
    try {
      var m = window.JB_CH3_MESSENGER;
      var st = m && typeof m.getState === 'function' ? m.getState() : null;
      if (st && st.rooms) {
        for (var i = 0; i < st.rooms.length; i++) {
          var r = st.rooms[i]; if (!r) continue;
          var lm = r.lastMessage || null; if (!lm) continue;
          var from = String(lm.from || '');
          if (from === 'me' || from === 'ac_me') continue;
          out.push({ key: 'c:' + String(r.roomId || '') + ':' + String(lm.at || 0) + ':' + String(lm.seq || 0) + ':' + String(lm.preview || '').slice(0, 30), name: String(r.name || ''), text: String(lm.preview || ''), at: Number(lm.at) || 0 });
        }
      }
    } catch (e) { }
    return out;
  }
  function markTtsSeen() {
    var items = chatIncomingItems();
    for (var i = 0; i < items.length; i++) S.ttsSeen[items[i].key] = 1;
    S.lastPending = badgeNum('pending');
  }
  function setTts(on, quiet) {
    on = !!on;
    if (on) {
      if (!ttsSupported()) { if (!quiet) toast('이 기기에서는 스피커를 지원하지 않아요'); return false; }
      if (handsOn()) {
        try { var h = H221(); if (h && typeof h.earStop === 'function') h.earStop(); else if (h && typeof h.earToggle === 'function') h.earToggle(); } catch (e0) { }
        S.handsTtsPrev = null;
        if (!quiet) toast('번역기를 껐어요 · 스피커와 함께 켤 수 없어요');
      }
      S.tts = true;
      markTtsSeen();
      try { localStorage.setItem(LS_TTS, '1'); } catch (e2) { }
    } else {
      S.tts = false;
      try { localStorage.setItem(LS_TTS, '0'); } catch (e3) { }
      stopSpeak();
    }
    setOn('v402DockHands', handsOn()); setPressed('v402DockHands', handsOn());
    setOn('v402DockTts', !!S.tts); setPressed('v402DockTts', !!S.tts);
    return S.tts;
  }
  function toggleTts() { return setTts(!S.tts); }
  function ttsPoll() {
    /* v408: 채팅 메시지 본문 낭독 OFF (카운터 프라이버시 · 소음 방지) — 스피커는 v389 알림 4종 고정 멘트만 재생 */
    if (!S.tts) return;
    try { if (document.hidden) return; } catch (eH) { }
    var now = Date.now();
    if (now - S.ttsAt < 700) return;
    S.ttsAt = now;
    try { markTtsSeen(); } catch (eM) { }
  }
  /* v415 ① 140번: QR 스캔 오버레이 — 분할 창보다 항상 위(100500) + 하단 바 [QR 스캔] ON/OFF 토글 */
  function qrScanVisible() { try { var ov = el('v357QrScan'); return !!(ov && !ov.hidden); } catch (e) { return false; } }
  function qrForceTop415() {
    try {
      var ov = el('v357QrScan'); if (!ov) return false;
      var b = document.body || document.documentElement;
      if (ov.parentNode !== b) b.appendChild(ov);
      try { ov.style.setProperty('z-index', '100500', 'important'); } catch (e0) { ov.style.zIndex = '100500'; }
      try { document.documentElement.classList.add('v415QrOn'); } catch (e1) { }
      S.qrOn = true;
      return true;
    } catch (e) { return false; }
  }
  function qrScanClose415() {
    try {
      var c = window.jb347Ch3;
      if (c && typeof c.stopQrScan === 'function') c.stopQrScan();
      else { var ov = el('v357QrScan'); if (ov) { ov.hidden = true; var v = ov.querySelector('video'); if (v) try { v.srcObject = null; } catch (e0) { } } }
    } catch (e1) { }
    try { document.documentElement.classList.remove('v415QrOn'); } catch (e2) { }
    S.qrOn = false;
    setOn('v402DockQr', false); setPressed('v402DockQr', false);
    return true;
  }
  function qrScanOpen() {
    try {
      var c = window.jb347Ch3;
      if (c && typeof c.scanInviteQr === 'function') {
        var ok = false;
        try { ok = !!c.scanInviteQr(); } catch (e0) { ok = false; }
        if (ok) { qrForceTop415(); setOn('v402DockQr', true); setPressed('v402DockQr', true); return true; }
      }
      var alt = window.jbVoucherQrScan || window.jb392VoucherQr || window.jb389VoucherQr;
      if (typeof alt === 'function') { if (alt()) { qrForceTop415(); setOn('v402DockQr', true); setPressed('v402DockQr', true); return true; } }
    } catch (e1) { }
    toast('QR 스캔을 열 수 없어요 · 카메라가 있는 기기에서 열려요');
    return false;
  }
  /* 하단 바 [QR 스캔] 토글 — 켜진 상태에서 다시 누르면 닫힘 */
  function qrScanToggle() {
    if (qrScanVisible()) return qrScanClose415();
    return qrScanOpen();
  }

  /* =====================================================================
     ⑭ v415 ② 141번 — 태블릿 3분할 고정 슬롯 타일링
        · 창 하나를 닫아도 나머지 칸은 고정 유지 · 닫힌 칸만 빈 슬롯(.v415Slot)으로 비워 둠
        · 하단 바에서 창을 누르면 그 빈 슬롯에 자동 도킹 (오너 모드는 빈 슬롯에 타일로 도킹)
     ===================================================================== */
  function esc415(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function h3open415() { try { var m = window.JB_CH3_MESSENGER; return !!(m && typeof m.getState === 'function' && m.getState().open && isShown(el('ch3App'))); } catch (e) { return false; } }
  function ownerOpen415() { var om = el('v381OwnerModal'); return !!(om && !om.hidden); }
  function slotWinShown415(kind) { return kindVisible(kind); }
  function slotOccupant415(slot) { var i = ['A', 'B', 'C'].indexOf(slot); var a = slotArr(); return (i >= 0 && i < a.length) ? a[i] : ''; }
  function slotLabel415(kind) { return SLOT_LABEL[String(kind || '')] || ''; }
  function slotEmptyList415() {
    var out = [];
    if (!(S.split && !S.posHome)) return out;
    var n = slotCount();
    for (var i = 0; i < n; i++) { var sl = ['A', 'B', 'C'][i]; if (S.slotOff[sl] || !kindVisible(slotArr()[i])) out.push(sl); }
    return out;
  }
  function slotWrap415() { return el('v417Bars'); }
  /* v417: paintSlots415 = 슬롯 레이아웃(창 자리 · 슬롯 상단 바 · 꺼진 칸 안내)을 다시 그린다 */
  function paintSlots415() { layoutSlots417(); }
  function dockWindow415(kind) {
    try {
      var a = slotArr(); var idx = a.indexOf(kind);
      if (S.split && idx >= 0) {
        S.slotOff['ABC'[idx]] = false;
        if (kind === 'owner') { try { var om1 = el('v381OwnerModal'); if (om1) om1.hidden = false; } catch (eO1) { } }
        kindEnsureOpen(kind);
        S.slotAt = Date.now();
      } else { kindEnsureOpen(kind); }
      if (kind === 'ch3') { try { ensureCh3SplitChrome(); } catch (eCh) { } }
      layoutSlots417(); updateSplitBtn(); renderDock();
      return true;
    } catch (e) { return false; }
  }
  function ownerDockOpen415(slot) {
    if (!slot) return false;
    var a = slotArr(); var idx = ['A', 'B', 'C'].indexOf(slot);
    if (idx >= 0 && a[idx] !== 'owner') { setSlotKind417(idx, 'owner'); return true; }
    S.slotOff[slot] = false;
    try { var om = el('v381OwnerModal'); if (om) om.hidden = false; } catch (e1) { }
    try { var p = P400(); if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(false); } catch (e2) { }
    try { var j = J381(); if (j && j.owner && typeof j.owner.open === 'function') { var om2 = el('v381OwnerModal'); if (om2 && om2.hidden) j.owner.open(); else if (om2) om2.hidden = false; } } catch (e3) { }
    try { ensureOwnerChrome(); } catch (e4) { }
    layoutSlots417(); return true;
  }
  function ownerUndock415() {
    S.ownerSlot = '';
    try { document.documentElement.removeAttribute('data-v415-owner-slot'); } catch (e0) { }
  }
  function openSlot415(slot) {
    var idx = ['A', 'B', 'C'].indexOf(slot); if (idx < 0) return false;
    return toggleSlotIdx417(idx);
  }
  /* 번역기가 켜지면 스피커는 자동으로 꺼진다 (동시에 켜질 수 없음) */
  function syncActionState() {
    if (handsOn() && S.tts) {
      S.tts = false;
      try { localStorage.setItem(LS_TTS, '0'); } catch (e0) { }
      stopSpeak();
      toast('번역기가 켜져서 스피커를 껐어요');
    }
  }

  /* =====================================================================
     ⑬ v405 작업 표시줄 창 토글 — 맨 앞에 열린 창은 다시 누르면 단독 닫힘 · 뒤·닫힌 창은 맨 앞으로
     ===================================================================== */
  function winVis(kind) {
    try {
      if (kind === 'owner') { var om = el('v381OwnerModal'); return !!(om && !om.hidden); }
      if (kind === 'ch3') { var m = window.JB_CH3_MESSENGER; return !!(m && typeof m.getState === 'function' && m.getState().open); }
      if (kind === 'v389') { var w = W389(); var s = w && w.state ? w.state() : null; return !!(s && (s.win === 'open' || s.win === 'max') && isShown(el('v389Win'))); }
      var n = layerEl(kind);
      return !!(n && isShown(n));
    } catch (e) { return false; }
  }
  function zOf(n) { try { if (!n) return -1; var z = window.getComputedStyle ? parseInt(window.getComputedStyle(n).zIndex, 10) : 0; return isNaN(z) ? 0 : z; } catch (e) { return -1; } }
  function frontKind() {
    var best = '', bz = -1; var kinds = ['hw', 'chat', 'v389', 'owner', 'ch3'];
    for (var i = 0; i < kinds.length; i++) {
      var k = kinds[i]; if (!winVis(k)) continue;
      var n = layerEl(k); if (!n) continue;
      var z = zOf(n);
      if (z >= bz) { bz = z; best = k; }
    }
    return best;
  }
  /* v405: 세로(폰) 포스 창 — 예약 대화 칸(#v400ChatWin)에 열 최신 예약 대화방이 있는지 */
  function hasChatCandidate() {
    try {
      var w = W389();
      if (w && w.chatRooms && typeof w.chatRooms.items === 'function') { var a = w.chatRooms.items() || []; if (a.length) return true; }
      var W = (w && w.state) ? w.state() : null; var bk = (W && W.bookings) || [];
      for (var i = 0; i < bk.length; i++) if (bk[i] && bk[i].roomId) return true;
    } catch (e) { }
    return false;
  }
  function tryOpenChatPane() {
    try {
      var p = P400(); if (!p) return false;
      var st = p.state ? p.state() : null;
      var cw = el('v400ChatWin');
      if (st && st.chat && st.chat.state === 'open' && cw && !cw.hidden) return true;
      if (st && st.chat && st.chat.state === 'min') {
        try { if (typeof p.restore === 'function' && p.restore('chat')) return !!(cw && !cw.hidden); } catch (eR) { }
      }
      if (!hasChatCandidate()) return false;
      var ok = false; try { ok = !!p.openLatestChat(); } catch (eO) { ok = false; }
      return !!(ok && st && st.chat && st.chat.state === 'open' && cw && !cw.hidden);
    } catch (e) { return false; }
  }

  function dockAction(act) {
    if (act === 'home') { if (S.posHome) { enterPos(); } else { goHome(); } return; }
    if (act === 'split') { toggleSplit(true); return; }
    if (act === 'split2') { toggleSplit2(true); return; }
    if (act === 'hands') {
      var wasH = handsOn();
      toggleHands();
      var nowH = handsOn();
      if (nowH && S.split) { try { dockKindToEmpty417('hands'); } catch (eHD) { } }
      else if (!nowH && S.split) {
        var hs = slotFor('hands');
        if (hs && !S.slotOff[hs]) { try { toggleSlotIdx417(['A', 'B', 'C'].indexOf(hs)); } catch (eHS) { } }
      }
      return;
    }
    if (act === 'qr') { qrScanToggle(); return; }
    if (act === 'tts') { toggleTts(); return; }
    closeDialerIfOpen();
    S.posHome = false;
    if (act === 'owner') {
      if (winVis('owner')) {
        /* v417: 열려 있는 [오너 모드] 를 다시 누르면 닫힘(토글) */
        S.ownerMax = false;
        try { removeClass(el('v381OwnerModal'), 'v402OwnerMax'); } catch (eOM0) { }
        try {
          var jc = J381();
          if (jc && jc.util && typeof jc.util.closeOverlay === 'function') jc.util.closeOverlay('v381OwnerModal');
          else { var om0 = el('v381OwnerModal'); if (om0) om0.hidden = true; }
        } catch (eOC) { }
        try { var pm0 = P400(); if (pm0 && pm0.ownerMode && pm0.ownerMode.setOptOut) pm0.ownerMode.setOptOut(true); } catch (eOO) { }
        try { layoutSlots417(); } catch (eOP) { }
        try { reapplyLayouts(); } catch (eOR) { }
      } else {
        /* v417: 슬롯에 [내 가게 관리] 가 배치돼 있으면 그 칸에, 아니면 분할 위 오버레이로 연다 */
        /* v422 ⑦: 꺼 둔 빈 슬롯이 있으면 그 자리에 오너 모드를 도킹 */
        S.ownerPinnedAt = Date.now(); S.ownerUserOpen = true;
        if (S.split && dockKindToEmpty417('owner')) { /* 빈 슬롯에 도킹됨 */ }
        else if (S.split && slotFor('owner')) { toggleSlotKind417('owner'); }
        else { openOwnerFromDock(); }
      }
      updateHomeBtn(); renderDock();
      return;
    }
    if (act === 'pos') {
      if (S.split) { if (!dockKindToEmpty417('pos')) toggleSlotKind417('pos'); updateHomeBtn(); renderDock(); return; }
      try { if (window.jb417Ux && window.jb417Ux.posToggle) window.jb417Ux.posToggle(); } catch (eP) { }
      updateHomeBtn(); renderDock();
      return;
    }
    if (act === 'ch3' || act === 'chat' || act === 'chatRoom' || act === 'hw') {
      /* v417: 예약 대화/HoneyWay 버튼 폐지 — 모두 BeeChat 한 곳에서 */
      if (S.split) { if (!dockKindToEmpty417('ch3')) toggleSlotKind417('ch3'); updateHomeBtn(); renderDock(); return; }
      try {
        if (winVis('ch3')) { if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); }
        else {
          if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: isAuthed() ? 'shop' : 'chats' });
          bringToFront('ch3');
        }
      } catch (eM) { }
      updateHomeBtn(); renderDock();
      return;
    }
    if (act === 'v389') {
      var w = W389(); if (!w) return;
      try {
        var s = w.state();
        var vis = (s.win === 'open' || s.win === 'max') && isShown(el('v389Win'));
        if (S.split) { if (!dockKindToEmpty417('v389')) toggleSlotKind417('v389'); updateHomeBtn(); renderDock(); return; }
        if (vis) {
          if (frontKind() === 'v389') w.minimize(); else bringToFront('v389');
        } else if (s.win === 'min') { w.restore(); bringToFront('v389'); }
        else { w.openMini(); bringToFront('v389'); }
      } catch (e1) { }
      updateHomeBtn(); renderDock();
      return;
    }
  }
  function slotOfKind415(kind) {
    if (kind === 'v389') return 'A';
    if (kind === 'ch3') return 'C';
    if (kind === 'hw' || kind === 'chat') return 'B';
    return '';
  }
  /* v415 ③ 139번: [대화] 로 연 예약 대화방 창을 분할 창 위 최상단으로 · v416 ③: 분할이 아니어도 항상 최상위(100066)로 연다 */
  function chatTop415() {
    try {
      var cw = el('v400ChatWin'); if (!cw || cw.hidden) return false;
      var z = '100066';
      try { if (cw.style.getPropertyValue('z-index') !== z) cw.style.setProperty('z-index', z, 'important'); } catch (e0) { cw.style.zIndex = z; }
      return true;
    } catch (e) { return false; }
  }
  /* =====================================================================
     ② 오너 모드 머리글 — / □·❐ / ✕
     ===================================================================== */
  function ensureOwnerChrome() {
    var om = el('v381OwnerModal'); if (!om) return;
    var head = qs('.v381Head', om); if (!head) return;
    if (!S.obsOwner) { S.obsOwner = true; try { var mo = new MutationObserver(function () { ensureOwnerChrome(); checkVis(); }); mo.observe(om, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] }); } catch (eO) { } }
    var hasBtn = !!qs('.v402OwnerMinBtn', head);
    if (!hasBtn) {
      var x = qs('.v381X', head);
      var host = (x && x.parentNode) ? x.parentNode : head;
      var mk = document.createElement('button');
      mk.type = 'button'; mk.className = 'v402Wb v402OwnerMinBtn'; mk.id = 'v402OwnerMinBtn'; mk.textContent = '—';
      mk.setAttribute('data-v402-act', 'ownerMin'); mk.setAttribute('aria-label', '최소화'); mk.title = '최소화';
      var mx = document.createElement('button');
      mx.type = 'button'; mx.className = 'v402Wb v402OwnerMaxBtn'; mx.id = 'v402OwnerMaxBtn'; mx.textContent = '□';
      mx.setAttribute('data-v402-act', 'ownerMax'); mx.setAttribute('aria-label', '최대화'); mx.title = '최대화';
      if (x && x.parentNode === host) { host.insertBefore(mk, x); host.insertBefore(mx, x); }
      else { host.appendChild(mk); host.appendChild(mx); }
    }
    if (S.ownerMax) addClass(om, 'v402OwnerMax'); else removeClass(om, 'v402OwnerMax');
    var mxb = el('v402OwnerMaxBtn');
    if (mxb) {
      var t = S.ownerMax ? '❐' : '□';
      if (mxb.textContent !== t) mxb.textContent = t;
      var lab = S.ownerMax ? '이전 크기로' : '최대화';
      if (mxb.getAttribute('aria-label') !== lab) { mxb.setAttribute('aria-label', lab); mxb.title = lab; }
    }
  }
  function toggleOwnerMax() {
    S.ownerMax = !S.ownerMax;
    try { ensureOwnerChrome(); } catch (e) { }
    return S.ownerMax;
  }
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* v417: 슬롯 상단 바 — 꺼진 칸 [켜기] · 칸 ON/OFF 토글 */
      var sb = tg.closest('[data-v417-off-slot]');
      if (sb) {
        try { ev.preventDefault(); } catch (eSB0) { }
        try { ev.stopPropagation(); } catch (eSB1) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eSB2) { }
        var sIdx = ['A', 'B', 'C'].indexOf(String(sb.getAttribute('data-v417-off-slot') || ''));
        if (sIdx >= 0) toggleSlotIdx417(sIdx);
        updateHomeBtn(); return;
      }
      var ofb = tg.closest('[data-v417-off]');
      if (ofb) {
        try { ev.preventDefault(); } catch (eOF0) { }
        try { ev.stopPropagation(); } catch (eOF1) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eOF2) { }
        var oIdx = ['A', 'B', 'C'].indexOf(String(ofb.getAttribute('data-v417-off') || ''));
        if (oIdx >= 0) toggleSlotIdx417(oIdx);
        updateHomeBtn(); return;
      }
      /* v415 빈 슬롯 [열기] 버튼(구버전 호환) */
      var sb415 = tg.closest('[data-v415-slot-open]');
      if (sb415) {
        try { ev.preventDefault(); } catch (eSB3) { }
        try { ev.stopPropagation(); } catch (eSB4) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eSB5) { }
        openSlot415(String(sb415.getAttribute('data-v415-slot-open') || ''));
        updateHomeBtn(); return;
      }
      /* v417: 분할 안 창의 머리글 버튼(— □ ✕) → 그 칸만 OFF (나머지 칸 고정 · 슬롯 상단 바에서 다시 켜기) */
      if (S.split) {
        var ch3b = tg.closest('[data-v403-ch3]');
        if (ch3b) {
          try { ev.preventDefault(); } catch (eS0) { }
          try { ev.stopPropagation(); } catch (eS1) { }
          try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eS2) { }
          var chSlot = slotFor('ch3'); var chI = ['A', 'B', 'C'].indexOf(chSlot);
          if (chI >= 0) toggleSlotIdx417(chI);
          return;
        }
        if (tg.closest('#ch3App .ch3-header [data-act="close"]')) {
          try { ev.preventDefault(); } catch (eC0) { }
          try { ev.stopPropagation(); } catch (eC1) { }
          try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eC2) { }
          var chSlot2 = slotFor('ch3'); var chI2 = ['A', 'B', 'C'].indexOf(chSlot2);
          if (chI2 >= 0) { toggleSlotIdx417(chI2); return; }
          return;
        }
        if (tg.closest('#v389MinBtn') || tg.closest('#v389CloseBtn') || tg.closest('#v389MaxBtn')) {
          try { ev.preventDefault(); } catch (eC3) { }
          try { ev.stopPropagation(); } catch (eC4) { }
          try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eC5) { }
          var vSlot = slotFor('v389'); var vI = ['A', 'B', 'C'].indexOf(vSlot);
          if (vI >= 0) toggleSlotIdx417(vI);
          return;
        }
        if (tg.closest('#v400HwMaxBtn') || tg.closest('#v400HwMinBtn') || tg.closest('#v400HwCloseBtn')) {
          try { ev.preventDefault(); } catch (eH0) { }
          try { ev.stopPropagation(); } catch (eH1) { }
          return;
        }
      }
      /* v405 P0: [미리 보기] — 닫지 않고 유저용 HoneyWay 미리 보기 화면으로 전환 */
      if (tg.closest('#v381OwnerModal [data-v385-sector="user"]') || tg.closest('#v385SectorUser')) {
        try {
          if (S.split) exitSplit(true);
          setSplitOptOut(true);
          S.ownerMax = false;
          removeClass(el('v381OwnerModal'), 'v402OwnerMax');
          closeDialerIfOpen();
        } catch (eS4) { }
        return;   /* preventDefault 하지 않음 — v381 핸들러가 오너 모달을 미리 보기 화면으로 전환한다 */
      }
      var b = tg.closest('[data-v402-act]'); if (!b) return;
      var act = String(b.getAttribute('data-v402-act') || '');
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
      if (act === 'ownerMin') {
        var om = el('v381OwnerModal'); if (om) om.hidden = true;
        try { layoutSlots417(); } catch (eOM) { }
        return;
      }
      if (act === 'ownerMax') { toggleOwnerMax(); return; }
    } catch (e) { }
  }
  function onChange417(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var sl = tg.getAttribute('data-v417-sel'); if (!sl) return;
      var idx = ['A', 'B', 'C'].indexOf(sl); if (idx < 0) return;
      setSlotKind417(idx, String(tg.value || ''));
      updateHomeBtn();
    } catch (e) { }
  }

  /* =====================================================================
     ③ 드래그 리사이즈 (모서리 핸들)
     ===================================================================== */
  function winEl(kind) {
    if (kind === 'hw') return el('v400HwWin');
    if (kind === 'chat') return el('v400ChatWin');
    if (kind === 'v389') return el('v389Win');
    return null;
  }
  function isMaxed(kind) {
    var w = winEl(kind); if (!w) return false;
    if (kind === 'v389') return hasClass(w, 'v389Max');
    return hasClass(w, 'v400Full');
  }
  function ensureResizeHandles() {
    for (var i = 0; i < 3; i++) {
      var k = ['hw', 'chat', 'v389'][i];
      var w = winEl(k); if (!w) continue;
      if (qs('.v402Resize', w)) continue;
      var h = document.createElement('div');
      h.className = 'v402Resize'; h.setAttribute('data-v402-resize', k); h.setAttribute('aria-hidden', 'true');
      h.addEventListener('pointerdown', onResizeDown, false);
      h.addEventListener('pointermove', onResizeMove, false);
      h.addEventListener('pointerup', onResizeUp, false);
      h.addEventListener('pointercancel', onResizeUp, false);
      w.appendChild(h);
    }
  }
  function onResizeDown(ev) {
    try {
      var h = ev.currentTarget;
      var kind = String(h.getAttribute('data-v402-resize') || '');
      var w = winEl(kind); if (!w) return;
      if (isMaxed(kind)) return;
      var r = w.getBoundingClientRect();
      S.resize = { kind: kind, id: ev.pointerId, x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, w: r.width, h: r.height, left: r.left, top: r.top };
      /* 현재 위치를 상태에 기록 — 이후 최대화 ↔ 복원에서도 같은 자리 */
      try {
        if (kind === 'v389') { var ww0 = W389(); var W0 = (ww0 && ww0.state) ? ww0.state() : null; if (W0) W0.pos = { left: Math.round(r.left), top: Math.round(r.top) }; }
        else { var p0 = P400(); var st0 = (p0 && p0.state) ? p0.state() : null; if (st0 && st0[kind]) { st0[kind].left = Math.round(r.left); st0[kind].top = Math.round(r.top); } }
      } catch (ePos) { }
      try { h.setPointerCapture(ev.pointerId); } catch (e0) { }
      try { ev.preventDefault(); } catch (e1) { }
      try { ev.stopPropagation(); } catch (e2) { }
    } catch (e) { }
  }
  function onResizeMove(ev) {
    var rs = S.resize; if (!rs) return;
    try {
      var dx = (Number(ev.clientX) || 0) - rs.x, dy = (Number(ev.clientY) || 0) - rs.y;
      var vw = window.innerWidth || 0, vh = window.innerHeight || 0;
      var dh = S.dockVisible ? S.dockH : 0;
      var maxW = Math.max(MIN_W, vw - rs.left - 4);
      var maxH = Math.max(MIN_H, vh - dh - rs.top - 4);
      var nw = Math.round(clamp(rs.w + dx, MIN_W, maxW));
      var nh = Math.round(clamp(rs.h + dy, MIN_H, maxH));
      var w = winEl(rs.kind); if (!w) return;
      w.style.width = nw + 'px'; w.style.height = nh + 'px';
      if (rs.kind === 'v389') {
        var ww = W389(); var W = (ww && ww.state) ? ww.state() : null;
        if (W && W.size) { W.size.w = nw; W.size.h = nh; }
      } else {
        var p = P400(); var st = (p && p.state) ? p.state() : null;
        if (st && st[rs.kind]) { st[rs.kind].w = nw; st[rs.kind].h = nh; }
      }
      try { ev.preventDefault(); } catch (e1) { }
    } catch (e) { }
  }
  function onResizeUp(ev) {
    var rs = S.resize; if (!rs) return;
    S.resize = null;
    try {
      if (rs.kind === 'v389') {
        var ww = W389();
        if (ww && ww.applyWinLayout) ww.applyWinLayout();
        if (ww && ww.savePref) ww.savePref();
      } else {
        var p = P400();
        if (p && p.savePref) p.savePref();
      }
    } catch (e) { }
  }

  /* =====================================================================
     ⑤ 실기기 겹침 보정 — AI 렌즈 체험 배너 · 예약 현황 알약
     ===================================================================== */
  function syncGlass() {
    var b = el('v382ErrBanner'); if (!b) return;
    var g = el('aiGlassBanner');
    var gv = false, bottom = 0;
    if (g && isShown(g)) {
      try { var r = g.getBoundingClientRect(); if (r.height > 0) { gv = true; bottom = r.bottom; } } catch (e0) { }
    }
    if (gv) {
      addClass(b, 'v402UnderGlass');
      try { b.style.setProperty('--v402GlassBottom', Math.round(bottom) + 'px'); } catch (e1) { }
    } else {
      removeClass(b, 'v402UnderGlass');
      try { b.style.removeProperty('--v402GlassBottom'); } catch (e2) { }
    }
    var ebs = [b, g];
    for (var i = 0; i < ebs.length; i++) {
      var n = ebs[i]; if (!n || n.__v402gobs) continue;
      n.__v402gobs = true;
      try { var mo = new MutationObserver(function () { syncGlass(); }); mo.observe(n, { attributes: true, attributeFilter: ['hidden', 'class', 'style'] }); } catch (e3) { }
    }
  }
  function syncPillUp() {
    var p = el('v389Pill'); if (!p) return;
    var up = false;
    try {
      var fab = el('v396OwnerFab');
      if (fab && isShown(fab)) { var r = fab.getBoundingClientRect(); if (r.height > 0) up = true; }
    } catch (e0) { }
    if (up) addClass(p, 'v402PillUp'); else removeClass(p, 'v402PillUp');
  }

  /* =====================================================================
     ⑥ v403 가로 3분할 픽스 — 예약 현황 | HoneyWay | BeeChat
     ===================================================================== */
  var CH3_SPLIT_BTNS = '<button type="button" class="v402Wb v403Wb v403Ch3Min" data-v403-ch3="min" aria-label="최소화" title="최소화">—</button>' +
                       '<button type="button" class="v402Wb v403Wb v403Ch3Max" data-v403-ch3="max" aria-label="최대화" title="최대화">□</button>';
  function attachCh3Obs() {
    try {
      var app = el('ch3App'); if (!app || app.__v403obs) return;
      app.__v403obs = true;
      var mo = new MutationObserver(function () { try { if (S.split) ensureCh3SplitChrome(); } catch (e) { } });
      mo.observe(app, { childList: true, subtree: true });
    } catch (e) { }
  }
  function ensureCh3SplitChrome() {
    try {
      if (!S.split) return;
      var app = el('ch3App'); if (!app) return;
      attachCh3Obs();
      var head = qs('.ch3-header', app); if (!head) return;
      if (qs('[data-v403-ch3]', head)) return;
      var sp = document.createElement('span'); sp.className = 'v403Ch3Btns';
      sp.innerHTML = CH3_SPLIT_BTNS;
      head.appendChild(sp);
    } catch (e) { }
  }
  function removeCh3SplitChrome() {
    try { var bs = qsa('[data-v403-ch3]'); for (var i = 0; i < bs.length; i++) { var p = bs[i].parentNode; if (p && p.parentNode) p.parentNode.removeChild(p); } } catch (e) { }
  }
  function openCh3ForSplit() {
    try {
      var m = window.JB_CH3_MESSENGER;
      var st = m && typeof m.getState === 'function' ? m.getState() : null;
      if (!st || !st.open) {
        /* v417: 오너 포스 3분할 BeeChat 기본 탭 = [가게] (예약·문의 대화 통합) */
        if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ tab: 'shop' }); S.ch3Auto = true; }
      }
    } catch (e) { }
  }
  function applySplitClasses() {
    var root = document.documentElement;
    if (!S.split) { removeClass(root, 'v403Split'); removeClass(root, 'v404Stack'); removeClass(root, 'v404Split2'); removeClass(root, 'v405ChatPane'); return; }
    S.stack = isStacked();
    addClass(root, 'v403Split');
    if (S.stack) addClass(root, 'v404Stack'); else removeClass(root, 'v404Stack');
    if (S.preset === '2') addClass(root, 'v404Split2'); else removeClass(root, 'v404Split2');
    removeClass(root, 'v405ChatPane');
  }
  function closeCh3ForSplit() {
    try {
      var m = window.JB_CH3_MESSENGER;
      if (m && typeof m.getState === 'function' && m.getState().open && typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger();
    } catch (e) { }
  }
  function updateSplitBtn() {
    var show = splitEligible();
    var b3 = el('v402DockSplit'), b2 = el('v402DockSplit2');
    var on3 = !!(S.split && S.preset === '3'), on2 = !!(S.split && S.preset === '2');
    if (b3) {
      if (b3.hidden === show) b3.hidden = !show;
      if (on3) addClass(b3, 'on'); else removeClass(b3, 'on');
      var ap3 = on3 ? 'true' : 'false';
      if (b3.getAttribute('aria-pressed') !== ap3) b3.setAttribute('aria-pressed', ap3);
    }
    if (b2) {
      if (b2.hidden === show) b2.hidden = !show;
      if (on2) addClass(b2, 'on'); else removeClass(b2, 'on');
      var ap2 = on2 ? 'true' : 'false';
      if (b2.getAttribute('aria-pressed') !== ap2) b2.setAttribute('aria-pressed', ap2);
    }
  }
  function resetFloatForSplit() {
    try { var c = el('ch3App'); if (c) { removeClass(c, 'v406Ch3Small'); removeClass(c, 'v408Ch3Float'); c.style.left = ''; c.style.top = ''; c.style.width = ''; c.style.height = ''; c.style.right = ''; c.style.bottom = ''; } } catch (eR0) { }
    try { var w = el('v389Win'); if (w) { w.style.left = ''; w.style.top = ''; w.style.width = ''; w.style.height = ''; w.style.right = ''; w.style.bottom = ''; } } catch (eR1) { }
    try { var h = el('v400HwWin'); if (h) { h.style.left = ''; h.style.top = ''; h.style.width = ''; h.style.height = ''; h.style.right = ''; h.style.bottom = ''; } } catch (eR2) { }
    try { var ch = el('v400ChatWin'); if (ch) { ch.style.left = ''; ch.style.top = ''; ch.style.width = ''; ch.style.height = ''; ch.style.right = ''; ch.style.bottom = ''; } } catch (eR3) { }
    try { if (window.jb408Ux && typeof window.jb408Ux.clearCh3Float === 'function') window.jb408Ux.clearCh3Float(); } catch (eR4) { }
    try { var ps = el('v417Pos'); if (ps) { ps.style.left = ''; ps.style.top = ''; ps.style.width = ''; ps.style.height = ''; ps.style.right = ''; ps.style.bottom = ''; } } catch (eR5) { }
  }
  function setPreset(p, auto) {
    if (p !== '2' && p !== '3') return false;
    var changed = (S.preset !== p);
    S.preset = p; if (!auto) { S.presetManual = true; savePreset(p); }
    if (S.split) {
      try { resetFloatForSplit(); } catch (eRF0) { }
      S.slotOff = {}; S.slotAt = Date.now();
      var a = slotArr();
      /* 새 프리셋에 없는 창은 닫는다 (2분할로 가면 간편 POS 닫힘 등) */
      for (var q = 0; q < SLOT_KINDS.length; q++) { var kd = SLOT_KINDS[q]; if (kd === 'trans') continue; if (a.indexOf(kd) < 0) kindEnsureClose(kd); }
      for (var i = 0; i < a.length; i++) kindEnsureOpen(a[i]);
      applySplitClasses();
      try { ensureCh3SplitChrome(); } catch (e0) { }
      try { reapplyLayouts(); } catch (e1) { }
      layoutSlots417();
    }
    updateSplitBtn(); renderDock();
    return true;
  }
  function enterSplit(manual, preset) {
    if (S.split) { if (preset === '2' || preset === '3') setPreset(preset); return true; }
    if (!splitEligible()) return false;
    if (manual) { setSplitOptOut(false); S.presetManual = true; }
    /* v418 ⑤(136번): 자동 진입은 화면 방향 기본값 — 태블릿 가로 3분할 · 세로(세로·폰) 2분할 */
    S.preset = (preset === '2' || preset === '3') ? preset : (manual ? loadPreset() : defaultPreset());
    S.ownerSlot = '';
    try { document.documentElement.removeAttribute('data-v415-owner-slot'); } catch (eOS0) { }
    try { resetFloatForSplit(); } catch (eRF1) { }
    S.split = true; S.splitAt = Date.now(); S.posHome = false; S.chatPane = false; S.slotOff = {}; S.slotAt = Date.now();
    /* 오너 모드 모달이 화면을 덮고 있으면 접는다 — 포스 창이 기본 화면이다 */
    try { var om = el('v381OwnerModal'); if (om && !om.hidden) om.hidden = true; } catch (eM) { }
    try { var p0 = P400(); if (p0 && p0.ownerMode && p0.ownerMode.setOptOut) p0.ownerMode.setOptOut(true); } catch (eM2) { }
    /* v417: 슬롯 창을 모두 연다 — 3분할 [예약 현황 | BeeChat | 간편 POS] · 2분할 [예약 현황 | BeeChat] */
    var a = slotArr();
    for (var q = 0; q < SLOT_KINDS.length; q++) { var kd = SLOT_KINDS[q]; if (kd === 'trans') continue; if (a.indexOf(kd) < 0) kindEnsureClose(kd); }
    for (var i = 0; i < a.length; i++) kindEnsureOpen(a[i]);
    /* 예약 현황 — 최대화 상태면 일반 창으로 되돌린다 */
    try { var w = W389(); var ws = w && w.state ? w.state() : null; if (ws && ws.win === 'max') { ws.win = 'open'; if (w.applyWinLayout) w.applyWinLayout(); } } catch (e1) { }
    applySplitClasses();
    try { ensureCh3SplitChrome(); } catch (e2) { }
    updateSplitBtn();
    try { updateHomeBtn(); } catch (eH) { }
    layoutSlots417();
    try { renderDock(); } catch (eD) { }
    return true;
  }
  function exitSplit(optOut, keepCh3) {
    if (!S.split) return false;
    var a = slotArr().slice();
    S.split = false;
    S.exiting = true;
    if (optOut) setSplitOptOut(true);
    S.ownerSlot = '';
    try { document.documentElement.removeAttribute('data-v415-owner-slot'); } catch (eOS1) { }
    applySplitClasses();
    /* v417: 분할 OFF 일괄 연동 — 그 분할의 창(예약 현황 · BeeChat · 간편 POS …)을 모두 닫고 하단 바 버튼도 OFF */
    for (var i = 0; i < a.length; i++) { kindEnsureClose(a[i]); }
    kindEnsureClose('owner');
    S.slotOff = {};
    S.chatPane = false;
    if (!keepCh3 && S.ch3Auto) { try { if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); } catch (eC) { } }
    S.ch3Auto = false;
    try { reapplyLayouts(); } catch (e1) { }
    try { removeCh3SplitChrome(); } catch (e2) { }
    layoutSlots417();
    updateSplitBtn();
    try { updateHomeBtn(); } catch (eH) { }
    try { renderDock(); } catch (eD) { }
    S.exiting = false;
    return true;
  }
  /* [3분할] 버튼 — 3분할이면 끔(창·버튼 일괄 OFF) · 2분할이면 3분할로 · 아니면 3분할 진입 */
  function toggleSplit(manual) {
    if (S.split && S.preset === '3') return exitSplit(true);
    if (S.split) return setPreset('3');
    return enterSplit(manual !== false, '3');
  }
  /* [2분할] 버튼 — 2분할이면 끔(예약 현황·BeeChat 일괄 OFF) · 3분할이면 2분할로 · 아니면 2분할 진입 */
  function toggleSplit2(manual) {
    if (S.split && S.preset === '2') return exitSplit(true);
    if (S.split) return setPreset('2');
    return enterSplit(manual !== false, '2');
  }
  function rearmPanesForSplit() {
    S.stack = isStacked();
    applySplitClasses();
    layoutSlots417();
  }
  function tickSplit() {
    if (S.exiting) return;
    var elig = splitEligible();
    if (!elig) { if (S.split) exitSplit(false); if (S.posHome) { S.posHome = false; updateHomeBtn(); } return; }
    if (S.posHome) { updateSplitBtn(); return; }
    if (!S.split) { if (!splitOptOut()) enterSplit(false); return; }

    if (isStacked() !== S.stack) {
      S.stack = isStacked();
      /* v418 ⑤(136번): 회전 시 사용자가 직접 고른 적이 없으면 방향 기본값으로 (가로 3분할 · 세로 2분할) */
      if (!S.presetManual && S.preset !== defaultPreset()) { try { setPreset(defaultPreset(), true); } catch (eRotP) { } }
      applySplitClasses(); try { reapplyLayouts(); } catch (eRot) { }
      layoutSlots417();
    }
    /* 슬롯 ON 인데 창이 닫혀 버렸으면(창의 ✕·— 로 닫힘) 그 칸은 OFF 로 바꾼다 — 자동 재오픈은 안 한다 */
    var n = slotCount(); var a = slotArr();
    for (var i = 0; i < n; i++) {
      var slot = ['A', 'B', 'C'][i]; var kd = a[i]; if (S.slotOff[slot] || kd === 'trans') continue;
      if (!kindVisible(kd) && Date.now() - S.slotAt > 650) { S.slotOff[slot] = true; }
    }
    if (isShown(el('ch3App'))) ensureCh3SplitChrome();
    layoutSlots417();
    return;
  }

  /* =====================================================================
     tick · init
     ===================================================================== */
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { syncDock(); } catch (e0) { }
    try { applyDockOrientation(); } catch (eDO) { }
    try { tickSplit(); } catch (eS) { }
    try { paintSlots415(); } catch (ePS0) { }
    try { if (S.split && S.preset === '3' && winVis('chat')) chatTop415(); } catch (eCT0) { }
    if (S.dockVisible) { try { renderDock(); } catch (e1) { } try { syncDockZ(); } catch (e1z) { } }
    try { syncActionState(); } catch (eA) { }
    try { captionSync(); } catch (eC) { }
    try { if (S.dockVisible) ttsPoll(); } catch (eT) { }
    try { ensureResizeHandles(); } catch (e2) { }
    try { ensureOwnerChrome(); } catch (e3) { }
    try { checkVis(); } catch (e4) { }
    try { syncGlass(); } catch (e5) { }
    try { syncPillUp(); } catch (e6) { }
  }
  function onWinResize() { try { tick(); } catch (e) { } }

  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    /* v408: [스피커] 기본값 ON (저장값이 '0' 일 때만 OFF) */
    try { var ttsSaved408 = localStorage.getItem(LS_TTS); S.tts = (ttsSaved408 === null || ttsSaved408 === '') ? true : (ttsSaved408 === '1'); } catch (eT0) { S.tts = true; }
    try { S.preset = loadPreset(); } catch (eP0) { }
    try { loadSlots(); } catch (ePS9) { }
    try { hookEarTts(); } catch (eHT) { }
    try { document.addEventListener('pointerdown', onPointerDown, true); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { document.addEventListener('change', onChange417, true); } catch (e2b) { }
    try { window.addEventListener('resize', onWinResize, false); } catch (e3) { }
    try { window.addEventListener('orientationchange', onWinResize, false); } catch (e4) { }
    try { document.addEventListener('visibilitychange', function () { try { if (!document.hidden) tick(); } catch (e5) { } }); } catch (e6) { }
    try { setInterval(tick, 500); } catch (e7) { }
    try { setTimeout(tick, 350); } catch (e8) { }
    try { setTimeout(tick, 1200); } catch (e9) { }
  }

  window.jb402TabletDesktop = {
    version: VERSION,
    Z_BASE: Z_BASE, Z_DOCK: Z_DOCK, WIDE_PX: WIDE_PX, MIN_W: MIN_W, MIN_H: MIN_H, SPLIT_MIN_W: SPLIT_MIN_W,
    LS_PRESET: LS_PRESET, LS_TTS: LS_TTS,
    state: function () { return S; },
    dockHeight: function () { return S.dockVisible ? S.dockH : 0; },
    isDockVisible: function () { return !!S.dockVisible; },
    isWide: isWide,
    isAuthed: isAuthed,
    isStacked: isStacked,
    bringToFront: bringToFront,
    topLayer: topLayer, layerZ: layerZ,
    dockAction: dockAction, goHome: goHome, enterPos: enterPos,
    toggleOwnerMax: toggleOwnerMax,
    splitEligible: splitEligible, isSplit: isSplit, enterSplit: enterSplit, exitSplit: exitSplit, toggleSplit: toggleSplit, toggleSplit2: toggleSplit2,
    setPreset: setPreset, preset: function () { return S.preset; }, posHome: function () { return !!S.posHome; },
    chatPane: function () { return !!S.chatPane; },
    handsOn: handsOn, toggleHands: toggleHands, toggleTts: toggleTts, setTts: setTts, speak: speak, qrScanOpen: qrScanOpen,
    qrScanToggle: qrScanToggle, qrScanClose: qrScanClose415, qrScanVisible: qrScanVisible, qrForceTop: qrForceTop415,
    slots: { empty: slotEmptyList415, occupant: slotOccupant415, open: openSlot415, paint: paintSlots415, ownerSlot: function () { return S.ownerSlot || ''; },
      list: function () { return slotArr().slice(0, slotCount()); }, setKind: setSlotKind417, toggle: toggleSlotIdx417, toggleKind: toggleSlotKind417,
      off: function (slot) { return !!S.slotOff[slot]; }, labels: SLOT_LABEL, kinds: SLOT_KINDS, mainOnly: mainOnly417 },
    chatTop: chatTop415,
    ttsSupported: ttsSupported, stopSpeak: stopSpeak,
    ttsLog: function () { return S.ttsLog.slice(); }, speakLog: function () { return S.speakLog.slice(); },
    caption: captionShow, captionHide: captionHide, captionText: function () { return S.capText || ''; },
    winVis: winVis, frontKind: frontKind,
    sync: tick, _tick: tick, resetFloatForSplit: resetFloatForSplit
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
