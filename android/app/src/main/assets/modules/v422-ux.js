/* =====================================================================
   v422 June bee (1.0.222 / 422) — 번역기 복구 · 화이트 통일 · 감성 글씨체 · 빈 슬롯 도킹 · 연동
   ---------------------------------------------------------------------
   · ① 번역기 홈 좌우 잘림/밀림 원복 — .wrap 100% 폭 · 버튼 1줄(nowrap)
   · ② BeeChat 유저 모드 상단 헤더 정리 — 프로필 + 닫기 + 깔끔한 버튼(QR·핀 바로가기 숨김)
   · ③ HoneyWay 탭 진입 시 최상단 프로필 줄 숨김 (바로 HoneyWay [음성 예약])
   · ④ 전 화면 상단·본문·하단 배경 단일 통일 — 라이트 #FFFFFF · 다크 #111318
        (오너 3분할 지점 테마 헤더 · 하단 도크 활성 버튼 구분색은 유지)
   · ⑤ HoneyWay 가게 카드 황금 비율 — 사진 4:3(≈62%) : 글씨 컴팩트(≈38%) · 광고 카드 균형
   · ⑥ 감성 글씨체(Gowun Dodum) 전 화면 고정 + HoneyWay [가] 버튼 삭제 + 비율별 글씨 최적화
   · ⑦ 빈 슬롯 자동 도킹 — 오너 모드 · 번역기 · AI (+ 예약 현황 · BeeChat · 간편 POS)
        슬롯 드롭다운에 오너 모드 · 번역기 · AI 옵션 추가 · 번역기/AI 슬롯 창(#v422HandsWin · #v422AiWin)
   · ⑧ 스피커 기본 ON · 번역기 ON → 스피커 자동 OFF · 번역기 OFF → 직전 상태 복구 (v402)
   · ⑨ 하단 도크 [메인] 직접 클릭 → [메인] 단독 점등 (window.__v422MainOnly → v402 mainOnly417)
   · ⑩ 3분할 3칸 상단 헤더 48px 높이 통일 · 지점 테마 프레임(헤더·구분선·슬롯 바·하단 도크) · 헤더 흰 글씨
   · ⑪ 예약 현황 3열 접힘 미니 카드 동일 높이(stretch · space-between · 시간/상태 점 일직선)
   · ⑫ 상태 칩 '대기' → '방문 대기'(v389·v421) · 지점 칩 'N번 가게' → 'N호점'(v389·v406)
   · index.html 무증가 — v347-gems v422-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb422Ux) return;
  var VERSION = 422;
  var FONT_KEY = 'gowun';
  var FONT_LINK = 'https://fonts.googleapis.com/css2?family=Gowun+Dodum&display=swap';
  var DARK_BG = '#111318';
  var BRANCH_COLORS = { '1': '#2563EB', '2': '#D97706', '3': '#059669', '4': '#7C3AED' };
  var T422 = {
    '방문 대기': { en: 'Visiting', ja: '来店待ち', zh: '到店等待', th: 'รอมาใช้บริการ', vi: 'Chờ đến', es: 'Visita hoy', ru:'Посещение' },
    '번역기': { en: 'Translator', ja: '翻訳機', zh: '翻译机', th: 'เครื่องแปล', vi: 'Trình dịch', es: 'Traductor', ru:'Переводчик' },
    '스피커': { en: 'Speaker', ja: 'スピーカー', zh: '扬声器', th: 'ลำโพง', vi: 'Loa', es: 'Altavoz', ru:'Спикер' },
    'AI': { en: 'AI', ja: 'AI', zh: 'AI', th: 'AI', vi: 'AI', es: 'AI', ru:'ИИ' },
    '켜짐': { en: 'On', ja: 'オン', zh: '开', th: 'เปิด', vi: 'Bật', es: 'Encendido', ru:'На' },
    '꺼짐': { en: 'Off', ja: 'オフ', zh: '关', th: 'ปิด', vi: 'Tắt', es: 'Apagado', ru:'Выключенный' },
    '번역기 켜기': { en: 'Turn on translator', ja: '翻訳機をオン', zh: '开启翻译机', th: 'เปิดเครื่องแปล', vi: 'Bật trình dịch', es: 'Activar traductor', ru:'Включить переводчик' },
    '번역기 끄기': { en: 'Turn off translator', ja: '翻訳機をオフ', zh: '关闭翻译机', th: 'ปิดเครื่องแปล', vi: 'Tắt trình dịch', es: 'Desactivar traductor', ru:'Выключить переводчик' },
    '스피커 켜기': { en: 'Turn on speaker', ja: 'スピーカーをオン', zh: '开启扬声器', th: 'เปิดลำโพง', vi: 'Bật loa', es: 'Activar altavoz', ru:'Включить динамик' },
    '스피커 끄기': { en: 'Turn off speaker', ja: 'スピーカーをオフ', zh: '关闭扬声器', th: 'ปิดลำโพง', vi: 'Tắt loa', es: 'Desactivar altavoz', ru:'Выключить динамик' }
  };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function T402() { try { return window.jb402TabletDesktop || null; } catch (e) { return null; } }
  function CH3() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function U410() { try { return window.jb410 || null; } catch (e) { return null; } }
  function U396() { try { return window.jb396Ux || null; } catch (e) { return null; } }
  function ownerModeOn() { try { return !!(window.jb410OwnerMode && window.jb410OwnerMode.isOn && window.jb410OwnerMode.isOn()); } catch (e) { return false; } }
  function uiLang() {
    try { var l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); if (['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'].indexOf(l) >= 0) return l; } catch (e0) { }
    return 'ko';
  }
  function loc422(ko) { var l = uiLang(); if (l === 'ko') return ko; var r = T422[ko]; return (r && (r[l] || r.en)) || ko; }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ---------- ① 번역기 홈 폭 복구 · 1줄 버튼 ---------- */
    s += 'html[data-font-scale="md"] body > .wrap{width:100% !important;max-width:560px !important;box-sizing:border-box}' +
         '#micBtn .micmain,#micBtn2 .micmain{flex-wrap:nowrap !important;white-space:nowrap !important}' +
         '#micBtn #micLabel,#micBtn2 #mic2Label{white-space:nowrap !important;word-break:keep-all}' +
         '#micBtn .miclang,#micBtn2 .miclang{white-space:nowrap}';
    /* ---------- ④ 배경 단일 통일 — 라이트 #FFFFFF / 다크 #111318 ---------- */
    s += 'html:not([data-theme="dark"]) body,html:not([data-theme="dark"]) body>.wrap{background:#FFFFFF !important;background-image:none !important}' +
         'html[data-theme="dark"] body,html[data-theme="dark"] body>.wrap{background:' + DARK_BG + ' !important;background-image:none !important}' +
         'html:not([data-theme="dark"]) #bottomToolsBar.btools{background:#FFFFFF !important;border-top-color:#FFFFFF !important}' +
         'html[data-theme="dark"] #bottomToolsBar.btools{background:' + DARK_BG + ' !important;border-top-color:#262B36 !important}' +
         /* BeeChat (라이트) */
         'html:not([data-theme="dark"]) #ch3App,html:not([data-theme="dark"]) #ch3App .ch3-main,html:not([data-theme="dark"]) #ch3App .ch3-tabs,html:not([data-theme="dark"]) #ch3App .ch3-msgs,html:not([data-theme="dark"]) #ch3App .ch3-roomhead{background:#FFFFFF !important}' +
         'html:not([data-theme="dark"]) #ch3App .ch3-tabs{border-top-color:transparent !important}' +
         /* BeeChat (다크) */
         'html[data-theme="dark"] #ch3App,html[data-theme="dark"] #ch3App .ch3-main,html[data-theme="dark"] #ch3App .ch3-tabs,html[data-theme="dark"] #ch3App .ch3-msgs,html[data-theme="dark"] #ch3App .ch3-roomhead{background:' + DARK_BG + ' !important}' +
         'html[data-theme="dark"] #ch3App .ch3-tabs{border-top-color:transparent !important}' +
         /* HoneyWay(예약 홈) · 예약 현황 · 간편 POS — 라이트/다크 */
         'html:not([data-theme="dark"]) #v386Home,html:not([data-theme="dark"]) #v381BookRoot,html:not([data-theme="dark"]) #ch3Main .v425HwWrap{background:#FFFFFF !important}' +
         'html[data-theme="dark"] #v386Home,html[data-theme="dark"] #v381BookRoot{background:' + DARK_BG + ' !important}' +
         'html[data-theme="dark"] #v389Win,html[data-theme="dark"] #v389Win .v389Body,html[data-theme="dark"] #v417Pos,html[data-theme="dark"] #v417Pos #v417PosBody,html[data-theme="dark"] #v417Pos .v419PosMain,html[data-theme="dark"] #v417Pos .v419PosWrap,html[data-theme="dark"] #v417Pos .v419PosCart,html[data-theme="dark"] #v417Pos .v419PosTabs{background:' + DARK_BG + ' !important}' +
         'html[data-theme="dark"] #v422HandsWin,html[data-theme="dark"] #v422AiWin{background:' + DARK_BG + ' !important}' +
         /* 비분할 라이트 — BeeChat 헤더 순백 */
         'html:not([data-theme="dark"]):not(.v403Split) #ch3App .ch3-header{background:#FFFFFF !important;border-bottom-color:transparent !important;color:#111318 !important}' +
         'html[data-theme="dark"]:not(.v403Split) #ch3App .ch3-header{background:' + DARK_BG + ' !important;border-bottom-color:transparent !important}' +
         'html:not(.v403Split) #ch3App .ch3-header .v385MeTxt b{color:#111318}' +
         'html[data-theme="dark"]:not(.v403Split) #ch3App .ch3-header .v385MeTxt b{color:#F4F6FA}' +
         'html:not(.v403Split) #ch3App .ch3-header .v385MeTxt small{color:#6E7686}' +
         'html[data-theme="dark"]:not(.v403Split) #ch3App .ch3-header .v385MeTxt small{color:#9AA6B8}';
    /* ---------- ② BeeChat 유저 헤더 정리 ---------- */
    s += '#ch3App .ch3-header.v385MeHead #ch3PinShortcutBtn{display:none !important}' +
         '#ch3App .ch3-header.v422UserHead [data-act="close"]{display:inline-flex !important;align-items:center !important;justify-content:center !important}' +
         '#ch3App .ch3-header.v422UserHead #v366QrBtn{display:none !important}' +
         /* ③ HoneyWay 탭 — 최상단 프로필 줄 숨김 */
         '#ch3App.v422Honey .ch3-header{display:none !important}' +
         /* 3분할 헤더 — 글씨·아이콘 흰색(테마 배경 대비) + 보조 아이콘 숨김 */
         'html.v403Split #ch3App .ch3-header .v385MeTxt b{color:#FFFFFF !important}' +
         'html.v403Split #ch3App .ch3-header .v385MeTxt small{color:rgba(255,255,255,.88) !important}' +
         'html.v403Split #ch3App .ch3-header .ch3-iconbtn,html.v403Split #ch3App .ch3-header .ch3-pinbtn{color:#FFFFFF !important;background:rgba(255,255,255,.18) !important;border-color:rgba(255,255,255,.5) !important}' +
         'html.v403Split #ch3App .ch3-header .v402Wb,html.v403Split #ch3App .ch3-header .v403Wb{color:#FFFFFF !important;background:rgba(255,255,255,.22) !important}' +
         'html.v403Split #ch3App .ch3-header #v366QrBtn,html.v403Split #ch3App .ch3-header #ch3AddFriendBtn,html.v403Split #ch3App .ch3-header #ch3PinShortcutBtn,html.v403Split #ch3App .ch3-header [data-act="openSettings"],html.v403Split #ch3App .ch3-header [data-act="close"]{display:none !important}' +
         'html.v403Split #ch3App .ch3-header .v385Me{padding:2px 2px;gap:6px}' +
         'html.v403Split #ch3App .ch3-header .v385Me .ch3-av{width:28px !important;height:28px !important}' +
         'html.v403Split #ch3App .ch3-header .v385MeTxt b{font-size:13px !important;line-height:1.15}' +
         'html.v403Split #ch3App .ch3-header .v385MeTxt small{font-size:10px !important;line-height:1.15}' +
         /* ⑩ 3분할 3칸 헤더 높이 48px 완전 동일 + 수직 중앙 */
         'html.v403Split #v389Win .v389Tbar,html.v403Split #ch3App .ch3-header,html.v403Split #v417Pos .v417PosHead{height:48px !important;min-height:48px !important;max-height:48px !important;box-sizing:border-box !important;align-items:center !important;overflow:hidden}' +
         'html.v403Split #ch3App .ch3-header{flex-wrap:nowrap !important}' +
         /* ⑩ 지점 테마 프레임 — 헤더 3 + 구분선 2px + 슬롯 바 + 하단 도크 */
         'html.v403Split{--v422theme:#2563EB}' +
         'html.v403Split[data-v421-branch="2"]{--v422theme:#D97706}' +
         'html.v403Split[data-v421-branch="3"]{--v422theme:#059669}' +
         'html.v403Split[data-v421-branch="4"]{--v422theme:#7C3AED}' +
         'html.v403Split #v389Win .v389Tbar,html.v403Split #ch3App .ch3-header,html.v403Split #v417Pos .v417PosHead{background:var(--v422theme,#2563EB) !important;border-bottom-color:rgba(0,0,0,.16) !important;color:#FFFFFF !important}' +
         'html.v403Split #v389Win .v389Tbar .v389Ttl,html.v403Split #v389Win .v389Tbar b,html.v403Split #v389Win .v389Tbar span,html.v403Split #v417Pos .v417PosHead b,html.v403Split #v417Pos .v417PosHead span{color:#FFFFFF !important}' +
         'html.v403Split #v389Win .v389Tbar .v402Wb,html.v403Split #v417Pos .v417PosHead .v417PosClose,html.v403Split #v417Pos .v417PosHead .v417PosWb{color:#FFFFFF !important;background:rgba(255,255,255,.22) !important}' +
         'html.v403Split #ch3App,html.v403Split #ch3App.v417InSlot{box-shadow:inset 2px 0 0 0 var(--v422theme,#2563EB),inset -2px 0 0 0 var(--v422theme,#2563EB) !important}' +
         'html.v403Split .v417Bar{background:var(--v422theme,#2563EB) !important;border-bottom-color:rgba(0,0,0,.18) !important;color:#FFFFFF !important}' +
         'html.v403Split .v417Bar b.v417BarTtl{color:#FFFFFF !important}' +
         'html.v403Split .v417Bar .v417Sel{background:rgba(255,255,255,.96) !important;color:#111318 !important;border-color:rgba(255,255,255,.85) !important}' +
         'html.v403Split .v417Bar .v417Off{background:rgba(255,255,255,.96) !important;color:#111318 !important;border-color:rgba(255,255,255,.85) !important}' +
         'html.v403Split #v402Dock{background:var(--v422theme,#2563EB) !important;border-top-color:rgba(255,255,255,.35) !important}' +
         'html.v403Split #v402Dock .v402DockSep{background:rgba(255,255,255,.5) !important}' +
         'html.v403Split #v402Dock .v402DockBtn{background:rgba(255,255,255,.94) !important;color:#111318 !important;border-color:rgba(255,255,255,.75) !important}' +
         'html.v403Split #v402Dock .v402DockBtn.on{background:linear-gradient(135deg,#FFE08A,#F5B301) !important;color:#2B1D00 !important;border-color:#2B2110 !important}' +
         'html.v403Split #v402Dock .v402DockBtn.v402DockHome{background:#2B2110 !important;color:#FFD43B !important;border-color:#2B2110 !important}' +
         'html.v403Split #v402Dock .v410DockAI{background:linear-gradient(135deg,#7C3AED,#4F46E5) !important;color:#FFFFFF !important;border-color:#4C1D95 !important}' +
         'html.v403Split #v402Dock .v404DockAct.on{background:linear-gradient(135deg,#FFB347,#F97316) !important;color:#2B1200 !important;border-color:#7C2D12 !important}' +
         'html.v403Split #v402Dock .v402DockBadge.amber{background:#F59E0B !important;color:#111318 !important}';
    /* ---------- ⑤ HoneyWay 가게 카드 황금 비율 (사진 4:3 ≈ 62% : 글씨 ≈ 38%) ---------- */
    s += '#ch3App #v381BkShops .v386CardImg{aspect-ratio:4/3 !important;height:auto !important;flex:none !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardImg{aspect-ratio:4/3 !important;height:auto !important;flex:none !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardBody{padding:6px 8px 7px !important;gap:1px !important;flex:none !important;min-height:0 !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardName{font-size:13px !important;line-height:1.22 !important;min-height:0 !important;max-height:none !important;display:-webkit-box !important;-webkit-line-clamp:2 !important;-webkit-box-orient:vertical !important;overflow:hidden !important}' +
         '#ch3App #v381BkShops .v386Card .v393CardCat{font-size:10.5px !important;line-height:1.2 !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardRate{font-size:10.5px !important;line-height:1.25 !important;margin-top:0 !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardPrice{margin-top:0 !important;line-height:1.2 !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardPrice b{font-size:13px !important;line-height:1.2 !important}' +
         '#ch3App #v381BkShops .v386Card .v386CardPrice small{font-size:10px !important}' +
         '#ch3App #v381BkShops .v388Ad{min-height:0 !important;height:178px !important;display:flex !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdInner{min-height:0 !important;height:100% !important;padding:8px 9px 8px !important;gap:2px !important;box-sizing:border-box !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdBrand{font-size:9.5px !important;line-height:1.15 !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdLabel,#ch3App #v381BkShops .v388Ad .v388AdCount{font-size:9px !important;line-height:1.2 !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdTitle{font-size:12px !important;line-height:1.18 !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdDesc{font-size:9.5px !important;line-height:1.28 !important;display:-webkit-box !important;-webkit-line-clamp:2 !important;-webkit-box-orient:vertical !important;overflow:hidden !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdCta{min-height:30px !important;font-size:11.5px !important;border-radius:9px !important}' +
         '#ch3App #v381BkShops .v388Ad .v388AdBody{gap:2px !important;overflow:hidden}' +
         /* ⑥ HoneyWay 제목·부제 작고 단정하게 */
         '#ch3App .v392HomeHead{gap:6px !important;align-items:center !important}' +
         '#ch3App .v392HomeTitle{font-size:21px !important;line-height:1.15 !important;letter-spacing:-.2px}' +
         '#ch3App .v392HomeHead small{font-size:11px !important;line-height:1.2 !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important;flex:1 1 auto !important;min-width:0 !important}' +
         '#ch3App .v392HomeHead #v410VoiceBookBtn{flex:none !important;font-size:11.5px !important;padding:5px 10px !important;white-space:nowrap !important}' +
         '#ch3App.v395BookHome.v395BookUser .v392HomeHead small{display:block !important}' +
         '#v396FontQuickBtn{display:none !important}' +
         /* ---------- ⑪ 예약 현황 3열 접힘 미니 카드 동일 높이 ---------- */
         '#v389BkList{align-items:stretch !important}' +
         '#v389BkList .v389Bk.v419Bk{display:flex !important;flex-direction:column !important;min-height:0 !important}' +
         '#v389BkList .v389Bk.v419Bk .v419BkSum{flex:1 1 auto !important;height:100% !important;min-height:76px !important;flex-direction:row !important;flex-wrap:wrap !important;align-items:center !important;align-content:space-between !important;box-sizing:border-box !important}' +
         '#v389BkList .v389Bk.v419Bk .v419BkSum > *{flex-shrink:0}' +
         '#v389BkList .v389Bk.v419Bk.v419Open{height:auto !important}' +
         '#v389BkList .v389Bk.v419Bk.v419Open .v419BkSum{flex:none !important;height:auto !important;min-height:40px !important}' +
         '#v389BkList .v389Bk.v419Bk .v410BkBadges{flex:none !important}' +
         /* ---------- ⑦④ 번역기 · AI 슬롯 창 ---------- */
         '#v422HandsWin,#v422AiWin{position:fixed;display:none;flex-direction:column;overflow:hidden;box-sizing:border-box;background:#FFFFFF;z-index:100062}' +
         '#v422HandsWin[hidden],#v422AiWin[hidden]{display:none !important}' +
         'html.v403Split #v422HandsWin.v417InSlot,html.v403Split #v422AiWin.v417InSlot{display:flex !important;position:fixed !important;left:var(--v417L) !important;top:var(--v417T) !important;right:auto !important;bottom:auto !important;width:var(--v417W) !important;height:var(--v417H) !important;max-width:none !important;max-height:none !important;margin:0 !important;border:0 !important;border-radius:0 !important;box-shadow:none !important;z-index:var(--v417Z,100062) !important}' +
         'html.v403Split #v422HandsWin.v417InSlot.v417Br,html.v403Split #v422AiWin.v417InSlot.v417Br{border-right:1px solid #CDB25C !important}' +
         'html.v403Split #v422HandsWin.v417InSlot.v417Bb,html.v403Split #v422AiWin.v417InSlot.v417Bb{border-bottom:1px solid #CDB25C !important}' +
         '#v422HandsWin .v422HandsBody{flex:1 1 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:14px;text-align:center}' +
         '#v422HandsWin .v422HandsIco{font-size:42px;line-height:1}' +
         '#v422HandsWin .v422HandsState{font-size:20px;font-weight:900;color:#111318}' +
         'html[data-theme="dark"] #v422HandsWin .v422HandsState{color:#F4F6FA}' +
         '#v422HandsWin .v422HandsCap{font-size:13px;font-weight:800;line-height:1.45;color:#475569;min-height:20px;word-break:keep-all}' +
         'html[data-theme="dark"] #v422HandsWin .v422HandsCap{color:#BAC2CF}' +
         '#v422HandsWin .v422HandsToggle{min-height:44px;padding:0 18px;border-radius:12px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
         '#v422AiWin .v410Card{width:100% !important;max-width:none !important;max-height:none !important;height:100% !important;border-radius:0 !important;padding:12px 12px 14px !important;box-sizing:border-box !important;overflow-y:auto !important}' +
         '#v422AiWin .v410Head b{font-size:15px}' +
         /* ⑫ [가게] 3열 노트 카드 지점 배지 — 지점 테마색 일치(1 블루 · 2 앰버 · 3 에메랄드 · 4 퍼플) + 흰 글씨 */
         '#ch3App #v406ShopList .v421ShopBranch.v396BranchChip{background:#64748B !important;color:#FFFFFF !important;border-color:#475569 !important}' +
         '#ch3App #v406ShopList .v421ShopBranch[data-branch^="1"]{background:#2563EB !important;color:#FFFFFF !important;border-color:#1D4ED8 !important}' +
         '#ch3App #v406ShopList .v421ShopBranch[data-branch^="2"]{background:#D97706 !important;color:#FFFFFF !important;border-color:#B45309 !important}' +
         '#ch3App #v406ShopList .v421ShopBranch[data-branch^="3"]{background:#059669 !important;color:#FFFFFF !important;border-color:#047857 !important}' +
         '#ch3App #v406ShopList .v421ShopBranch[data-branch^="4"]{background:#7C3AED !important;color:#FFFFFF !important;border-color:#6D28D9 !important}' +
         'html[data-theme="dark"] #ch3App #v406ShopList .v421ShopBranch{color:#FFFFFF !important}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v422Css')) return;
      var st = document.createElement('style'); st.id = 'v422Css'; st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ⑥ 감성 글씨체(Gowun Dodum) 전 화면 고정
     ===================================================================== */
  function ensureFontLink() {
    try {
      if (el('v398FontLink-' + FONT_KEY)) return;
      var lk = document.createElement('link');
      lk.id = 'v398FontLink-' + FONT_KEY; lk.rel = 'stylesheet'; lk.href = FONT_LINK;
      lk.setAttribute('data-v398-font-link', FONT_KEY);
      (document.head || document.documentElement).appendChild(lk);
    } catch (e) { }
  }
  var lastFontAt = 0;
  function forceFont(force) {
    try {
      var now = Date.now();
      if (!force && now - lastFontAt < 1400) return;
      var cur = document.documentElement.getAttribute('data-font-family') || '';
      if (cur !== FONT_KEY) {
        lastFontAt = now;
        if (window.jb398Ux && typeof window.jb398Ux.applyFontFamily === 'function') {
          window.jb398Ux.applyFontFamily(FONT_KEY, false, true);
        } else {
          document.documentElement.setAttribute('data-font-family', FONT_KEY);
          ensureFontLink();
        }
        try { localStorage.setItem('jb398_font_family_v1', FONT_KEY); } catch (e1) { }
      } else if (!el('v398FontLink-' + FONT_KEY)) {
        ensureFontLink();
      }
    } catch (e) { }
  }

  /* =====================================================================
     ② ③ BeeChat 헤더 · HoneyWay 탭 정리
     ===================================================================== */
  function syncCh3Head() {
    try {
      var app = el('ch3App'); if (!app) return;
      var M = CH3(); var st = M && M.getState ? M.getState() : null;
      var honey = !!(st && st.open && st.view === 'tabs' && st.tab === 'autoreserve');
      if (honey) { if (!app.classList.contains('v422Honey')) app.classList.add('v422Honey'); }
      else if (app.classList.contains('v422Honey')) app.classList.remove('v422Honey');
      var head = qs('.ch3-header', app); if (!head) return;
      var userHead = !ownerModeOn();   /* 오너 모드 OFF = 일반 유저 화면 */
      if (userHead) { if (!head.classList.contains('v422UserHead')) head.classList.add('v422UserHead'); }
      else if (head.classList.contains('v422UserHead')) head.classList.remove('v422UserHead');
      /* v424: 닫기 버튼을 런타임에 맨 끝으로 옮기던 코드 제거 — 첫 렌더부터 [친구+] [설정] [X] 순서가 고정이라
         화면이 뜬 뒤 버튼이 순간이동하던 깜빡임이 없다 (ch3-messenger headerHtml · v385 ensureHeader 가 순서 보장) */
      /* ② 오너 계정 + 오너 모드 OFF — 프로필 편집 시트 안에 [오너 모드 켜기] 진입 경로 유지 */
      try {
        if (st && st.open && st.sheet && st.sheet.type === 'profileEdit') ensureProfileOwnerEntry();
      } catch (eP) { }
    } catch (e) { }
  }
  function ensureProfileOwnerEntry() {
    try {
      var sheet = qs('#ch3App .ch3-sheet'); if (!sheet) return;
      if (el('v422OwnerEntry')) { updateProfileOwnerEntry(); return; }
      var isOwnerAcc = false; try { isOwnerAcc = !!(U410() && U410().isOwnerAccount && U410().isOwnerAccount()); } catch (e0) { }
      var row = document.createElement('div');
      row.id = 'v422OwnerEntry'; row.className = 'v410OwnerRow';
      row.setAttribute('role', 'group'); row.setAttribute('aria-label', '오너 모드');
      row.innerHTML = '<span class="v410OwnerTxt"><b id="v422OwnerEntryName">' + esc(loc422('오너 모드')) + '</b>' +
        '<small id="v422OwnerEntryDesc">' + esc(isOwnerAcc ? (ownerModeOn() ? '오너 모드가 켜져 있어요' : '눌러서 오너 모드(포스·가게 관리)를 켜요') : '사장님 계정으로 로그인하면 오너 모드를 켤 수 있어요') + '</small></span>' +
        '<button type="button" class="v410Switch" id="v422OwnerEntrySw" data-v422="ownerEntryToggle" role="switch" aria-checked="' + (ownerModeOn() ? 'true' : 'false') + '" aria-label="오너 모드"' + (isOwnerAcc ? '' : ' disabled') + '></button>';
      var save = qs('[data-act="profileSave"]', sheet);
      if (save && save.parentNode === sheet) sheet.insertBefore(row, save);
      else sheet.appendChild(row);
      updateProfileOwnerEntry();
    } catch (e) { }
  }
  function updateProfileOwnerEntry() {
    try {
      var sw = el('v422OwnerEntrySw'); if (!sw) return;
      sw.setAttribute('aria-checked', ownerModeOn() ? 'true' : 'false');
      var d = el('v422OwnerEntryDesc');
      if (d) d.textContent = ownerModeOn() ? '오너 모드가 켜져 있어요' : '눌러서 오너 모드(포스·가게 관리)를 켜요';
    } catch (e) { }
  }
  function onOwnerEntryClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (!tg.closest('[data-v422="ownerEntryToggle"]')) return;
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      var isOwnerAcc = false; try { isOwnerAcc = !!(U410() && U410().isOwnerAccount && U410().isOwnerAccount()); } catch (e2) { }
      if (!isOwnerAcc) { toast('사장님 계정으로 로그인하면 오너 모드를 켤 수 있어요'); return; }
      try { if (U410() && U410().toggleOwnerMode) U410().toggleOwnerMode(); } catch (e3) { }
      updateProfileOwnerEntry();
    } catch (e) { }
  }

  /* =====================================================================
     ④⑩ 지점 테마 · 테마색(meta theme-color) · 브리지(있으면)
     ===================================================================== */
  var lastTheme = '';
  function branchNo() {
    var b = ''; try { b = String(document.documentElement.getAttribute('data-v421-branch') || '1'); } catch (e) { }
    return BRANCH_COLORS[b] ? b : '1';
  }
  function syncTheme() {
    try {
      var t = T402(); var split = !!(t && t.isSplit && t.isSplit());
      var theme = split ? BRANCH_COLORS[branchNo()] : '#FFFFFF';
      if (document.documentElement.getAttribute('data-theme') === 'dark' && !split) theme = DARK_BG;
      if (theme !== lastTheme) {
        lastTheme = theme;
        try {
          var m = document.querySelector('meta[name="theme-color"]');
          if (m) m.setAttribute('content', theme);
        } catch (e0) { }
        try {
          if (window.AndroidBridge && typeof window.AndroidBridge.setThemeColor === 'function') window.AndroidBridge.setThemeColor(theme);
        } catch (e1) { }
        try {
          if (window.AndroidNative && typeof window.AndroidNative.setThemeColor === 'function') window.AndroidNative.setThemeColor(theme);
        } catch (e2) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     ⑦ 번역기 · AI 슬롯 창 (빈 슬롯 자동 도킹)
     ===================================================================== */
  var PANE = { hands: null, ai: null };
  function ensureHandsWin() {
    var w = el('v422HandsWin');
    if (w) return w;
    try {
      w = document.createElement('div'); w.id = 'v422HandsWin'; w.className = 'v422HandsWin'; w.hidden = true;
      w.innerHTML = '<div class="v422HandsBody">' +
        '<div class="v422HandsIco" aria-hidden="true">🎧</div>' +
        '<div class="v422HandsState" id="v422HandsState">' + esc(loc422('꺼짐')) + '</div>' +
        '<div class="v422HandsCap" id="v422HandsCap"></div>' +
        '<button type="button" class="v422HandsToggle" id="v422HandsToggle" data-v422="handsToggle">' + esc(loc422('번역기 켜기')) + '</button>' +
        '</div>';
      (document.body || document.documentElement).appendChild(w);
    } catch (e) { }
    return w;
  }
  function ensureAiWin() {
    var w = el('v422AiWin');
    if (w) return w;
    try {
      w = document.createElement('div'); w.id = 'v422AiWin'; w.className = 'v422AiWin'; w.hidden = true;
      (document.body || document.documentElement).appendChild(w);
    } catch (e) { }
    return w;
  }
  function handsOnNow() { try { return !!(T402() && T402().handsOn && T402().handsOn()); } catch (e) { return false; } }
  function syncHandsPane() {
    try {
      var on = handsOnNow();
      var st = el('v422HandsState'), btn = el('v422HandsToggle'), cap = el('v422HandsCap');
      if (st) { var tx = loc422(on ? '켜짐' : '꺼짐'); if (st.textContent !== tx) st.textContent = tx; }
      if (btn) { var bl = loc422(on ? '번역기 끄기' : '번역기 켜기'); if (btn.textContent !== bl) btn.textContent = bl; }
      if (cap) {
        var t = ''; try { var c = el('v405Cap'); var i = c ? c.querySelector('i') : null; if (i && c.className.indexOf('on') >= 0) t = String(i.textContent || ''); } catch (e0) { }
        if (!t) { try { t = String(T402().captionText() || ''); } catch (e1) { } }
        if (cap.textContent !== t) cap.textContent = t;
      }
    } catch (e) { }
  }
  function openPane(kind) {
    try {
      if (kind === 'hands') {
        var w = ensureHandsWin(); if (!w) return false;
        w.hidden = false; PANE.hands = w;
        syncHandsPane();
        return true;
      }
      if (kind === 'ai') {
        var w2 = ensureAiWin(); if (!w2) return false;
        try { if (U410() && U410().openAiSheet) U410().openAiSheet(); } catch (e0) { }
        var sh = el('v410AiSheet'), card = qs('#v410AiSheet .v410Card');
        if (card) { w2.appendChild(card); }
        else if (qs('#v422AiWin .v410Card')) { /* 이미 이동됨 */ }
        if (sh) sh.hidden = true;
        w2.hidden = false; PANE.ai = w2;
        return true;
      }
    } catch (e) { }
    return false;
  }
  function closePane(kind) {
    try {
      if (kind === 'hands') {
        var w = el('v422HandsWin'); if (w) w.hidden = true;
        PANE.hands = null;
        return true;
      }
      if (kind === 'ai') {
        var w2 = el('v422AiWin'); if (!w2) return true;
        var card = qs('#v422AiWin .v410Card');
        var sh = el('v410AiSheet');
        if (card) {
          if (sh) { sh.appendChild(card); sh.hidden = true; }
          else { card.parentNode.removeChild(card); }
        }
        w2.hidden = true; PANE.ai = null;
        try { if (U410() && U410().closeAiSheet) U410().closeAiSheet(); } catch (e0) { }
        return true;
      }
    } catch (e) { }
    return false;
  }
  function paneVisible(kind) {
    try {
      if (kind === 'hands') { var w = el('v422HandsWin'); return !!(w && !w.hidden); }
      if (kind === 'ai') { var a = el('v422AiWin'); return !!(a && !a.hidden && qs('.v410Card', a)); }
    } catch (e) { }
    return false;
  }
  function toggleHandsFromPane() {
    try { if (T402() && T402().toggleHands) T402().toggleHands(); } catch (e0) { }
    setTimeout(function () { try { syncHandsPane(); if (T402() && T402().sync) T402().sync(); } catch (e) { } }, 60);
  }
  /* 빈 슬롯에 해당 창 도킹 (없으면 false) — v402 가 노출한 window.__v422DockKindToEmpty 사용 */
  function dockKindToEmpty(kind) {
    try {
      if (typeof window.__v422DockKindToEmpty === 'function') return !!window.__v422DockKindToEmpty(kind);
    } catch (e) { }
    return false;
  }
  /* AI 도크 버튼 — 빈 슬롯 있으면 그 자리에 도킹 (없으면 기본 v410 시트 그대로) */
  function onAiDockClick() {
    setTimeout(function () {
      try {
        var t = T402(); if (!t || !t.isSplit || !t.isSplit()) return;
        if (dockKindToEmpty('ai')) {
          openPane('ai');
          try { if (t.sync) t.sync(); } catch (e0) { }
        }
      } catch (e) { }
    }, 40);
  }
  /* AI 창 안 닫기 ✕ → 슬롯도 비우기 */
  function onAiPaneCloseClick() {
    setTimeout(function () {
      try {
        var w = el('v422AiWin'); if (!w || w.hidden) return;
        var t = T402(); if (!t || !t.isSplit || !t.isSplit()) { closePane('ai'); return; }
        var a = t.slots && t.slots.list ? t.slots.list() : [];
        var idx = a.indexOf('ai');
        if (idx >= 0) t.slots.toggle(idx);
        else closePane('ai');
      } catch (e) { }
    }, 30);
  }

  /* =====================================================================
     ⑨ 하단 도크 [메인] 직접 클릭 → [메인] 단독 점등
     ===================================================================== */
  function onDockClick422(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v406DockMain')) {
        window.__v422MainOnly = true;
        setTimeout(function () { try { if (T402() && T402().sync) T402().sync(); } catch (e0) { } }, 0);
        return;
      }
      var db = tg.closest('#v402Dock [data-v402-dock]');
      if (db) { window.__v422MainOnly = false; return; }
      if (tg.closest('#v402Dock')) return;
      /* 다른 화면 조작 시 해제하지 않음(메인 단독 점등은 분할/창 진입까지 유지) */
    } catch (e) { }
  }
  function syncMainOnly() {
    try {
      if (!window.__v422MainOnly) return;
      var t = T402();
      if (t && t.isSplit && t.isSplit()) { window.__v422MainOnly = false; return; }
    } catch (e) { }
  }
  function syncSplitPanes() {
    try {
      var t = T402();
      if (t && t.isSplit && t.isSplit()) return;
      if (paneVisible('hands')) closePane('hands');
      if (paneVisible('ai')) closePane('ai');
    } catch (e) { }
  }

  /* =====================================================================
     클릭 위임 — window 캡처 단계(다른 모듈의 stopPropagation 보다 먼저)
     ===================================================================== */
  function onWinClick422(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* ⑨ [메인] 직접 클릭 → [메인] 단독 점등 */
      if (tg.closest('#v406DockMain')) {
        window.__v422MainOnly = true;
        setTimeout(function () { try { if (T402() && T402().sync) T402().sync(); } catch (e0) { } }, 30);
        setTimeout(function () { try { if (T402() && T402().sync) T402().sync(); } catch (e0b) { } }, 420);
      } else if (tg.closest('#v402Dock [data-v402-dock]')) {
        window.__v422MainOnly = false;
      }
      /* ⑦ AI 도크 → 빈 슬롯 있으면 그 자리에 도킹 */
      if (tg.closest('#v410DockAI')) { onAiDockClick(); }
      /* AI 창 안 닫기 ✕ → 슬롯도 비우기 */
      if (tg.closest('#v422AiWin') && tg.closest('[data-v410="aiClose"]')) { onAiPaneCloseClick(); }
      /* 번역기 슬롯 창 토글 */
      if (tg.closest('#v422HandsToggle')) {
        try { ev.preventDefault(); } catch (eH0) { }
        try { ev.stopPropagation(); } catch (eH1) { }
        toggleHandsFromPane(); return;
      }
      /* ② 프로필 시트 안 [오너 모드 켜기] */
      if (tg.closest('#v422OwnerEntrySw')) { onOwnerEntryClick(ev); return; }
    } catch (e) { }
  }

  /* =====================================================================
     주기 동기화
     ===================================================================== */
  var started = false;
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { forceFont(false); } catch (e0) { }
    try { syncCh3Head(); } catch (e1) { }
    try { syncTheme(); } catch (e2) { }
    try { syncHandsPane(); } catch (e3) { }
    try { syncMainOnly(); } catch (e4) { }
    try { syncSplitPanes(); } catch (e5) { }
  }
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    try { forceFont(true); } catch (e1) { }
    try { document.addEventListener('click', onWinClick422, true); } catch (e2) { }
    try { setInterval(tick, 450); } catch (e3) { }
    try { setTimeout(tick, 80); } catch (e4) { }
    try { setTimeout(tick, 700); } catch (e5) { }
    try { setTimeout(tick, 2000); } catch (e6) { }
  }

  window.jb422Ux = {
    version: VERSION, FONT_KEY: FONT_KEY, DARK_BG: DARK_BG, BRANCH_COLORS: BRANCH_COLORS,
    T: T422, loc: loc422, css: injectCss, forceFont: forceFont,
    openPane: openPane, closePane: closePane, paneVisible: paneVisible, syncHandsPane: syncHandsPane,
    dockKindToEmpty: dockKindToEmpty, sync: tick
  };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
