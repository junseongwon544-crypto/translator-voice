/* =====================================================================
   ch3-messenger.js — BeeChat (비챗) · June bee 챕터 3 메신저 UI 모듈
   ---------------------------------------------------------------------
   · 카톡형 하단 탭: 친구 / 채팅 / 요청(배지 N) — 전체 화면 오버레이(기존 화면을 건드리지 않음)
   · 친구: 내 프로필 요약(사진 없으면 기본 아바타 7종 중 랜덤 캐릭터×색 고정) · 추천 친구(기준·거리 비노출,
     "추천 친구" 라벨만) · 친구 목록(프로필 카드: 사진·닉네임·출신국만 + 1:1 채팅/일반 통화/통역 통화/내 연락처 보내기)
     · 받은 친구 요청 수락/거절
   · 채팅: 방 목록(1:1·단체) · 나간 방 `새 글 N` 배지 + 들어가기 · 방별 🔔 알림 ON/OFF
     · 대화방: 텍스트 + 명함 카드(📞 전화 걸기) + 사진/파일 첨부(＋, KV 폴백 안내) + 상단 고정 신고·차단
     · 1:1 📞 통화 선택 시트(일반 무료 / 통역 통화 티켓) · 단체방은 일반 무료 음성만
   · 쪽지 요청함: 모르는 사람·추천 친구의 첫 쪽지(푸시 X · 요청 N 배지만) · 수락/답장 시 채팅 탭으로 승격
   · 설정: 추천 친구 노출 ON/OFF · 📲 홈 화면에 추가(#ch3PinShortcutBtn)
   · 홈 화면 바로가기: AndroidNative.pinMessengerShortcut() 있으면 호출, 없으면 안내 토스트
   · 진입: window.jbOpenMessenger() / URL ?view=messenger / #messenger / 설정 더보기 또는 런처 버튼
   · 데이터: window.JB_CH3_API_BASE 있으면 실제 /ch3/* fetch, 없으면 localStorage 목(mock) 모드
   · 7개 국어 키 구조 (ko/en 완비 · 나머지 언어는 안전 폴백)
   · 스타일·아바타 에셋: modules/ch3-avatars/avatar-<character>.webp (7종)
===================================================================== */
(function () {
  'use strict';

  var APP_NAME = 'BeeChat';
  var VERSION = '1.0.0';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var CHARS = ['baseball', 'coffee', 'surfing', 'camera', 'camping', 'cycling', 'music'];
  var BG_OF = { baseball: 'sky', coffee: 'latte', surfing: 'mint', camera: 'lavender', camping: 'sage', cycling: 'pink', music: 'lemon' };
  var LS_MOCK = 'jb_ch3_mock_v1';
  var LS_SESSION = 'jb_ch3_session';

  /* v345 🎨 카톡급 선명화 CSS — 단색 고대비·그림자/이중 테두리 제거·다크 모드 (ch3Style 뒤에 덮어쓴다) */
  var CRISP_CSS = "/* ===== v345 🎨 BeeChat 카톡급 선명화 — 단색 고대비 · 그림자/이중 테두리 제거 · 다크 모드 ===== */\n#ch3App{--v-bg:#F2F3F5;--v-surface:#FFFFFF;--v-surface2:#F6F7F9;--v-line:#E1E4EA;--v-line2:#CFD3DB;--v-text:#111318;--v-sub:#474E5C;--v-mute:#6E7686;--v-accent:#FFD43B;--v-accent-ink:#171200;--v-on-bg:#FFF0AE;--v-bubble:#FFFFFF;--v-bubble-line:#DFE2E8;--v-mine:#FFE45C;--v-mine-line:#DCC014;--v-mine-ink:#171200;--v-chip:#ECEFF3;--v-danger:#C81E1E;--v-ok:#157347;--v-overlay:rgba(10,12,16,.5);--v-sheet:#FFFFFF;\n  position:fixed;inset:0;z-index:99990;display:flex;flex-direction:column;background:var(--v-bg);color:var(--v-text);\n  font-family:-apple-system,system-ui,BlinkMacSystemFont,\"Roboto\",\"Noto Sans KR\",\"Noto Sans CJK KR\",\"Apple SD Gothic Neo\",\"Malgun Gothic\",\"Segoe UI\",sans-serif;\n  -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;text-rendering:optimizeLegibility;font-synthesis:none;font-size:14px;line-height:1.4;letter-spacing:-.15px;touch-action:manipulation}\nhtml[data-theme=\"dark\"] #ch3App{--v-bg:#0C0E12;--v-surface:#16191F;--v-surface2:#1C2028;--v-line:#292E39;--v-line2:#3B4354;--v-text:#F2F4F8;--v-sub:#BAC2CF;--v-mute:#8C95A6;--v-on-bg:#3B3413;--v-bubble:#212632;--v-bubble-line:#333A4A;--v-mine:#FFD43B;--v-mine-line:#C9A300;--v-mine-ink:#171200;--v-chip:#242933;--v-danger:#FF7066;--v-ok:#4ADE80;--v-overlay:rgba(0,0,0,.66);--v-sheet:#16191F}\n#ch3App[hidden]{display:none !important}\n#ch3App .ch3-ico{display:inline-block;vertical-align:middle;flex:none;width:20px;height:20px;pointer-events:none}\n#ch3App .ch3-icotxt{display:inline-flex;align-items:center;gap:7px;min-width:0}\n#ch3App .ch3-icotxt .ch3-ico{width:17px;height:17px}\n/* 헤더 */\n#ch3App .ch3-header{background:var(--v-surface);border-bottom:1px solid var(--v-line);box-shadow:none;height:54px;padding:0 10px;gap:6px}\n#ch3App .ch3-brandname{color:var(--v-text);font-weight:800;letter-spacing:-.3px;font-size:17px}\n#ch3App .ch3-brandsub{color:var(--v-sub);font-weight:600;letter-spacing:0}\n#ch3App .ch3-bee{background:var(--v-accent);border:1px solid var(--v-accent-ink);color:var(--v-accent-ink);width:30px;height:30px}\n#ch3App .ch3-bee .ch3-ico{width:20px;height:20px}\n#ch3App .ch3-iconbtn{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-text);width:36px;height:36px;font-size:0;line-height:0;border-radius:12px}\n#ch3App .ch3-iconbtn .ch3-ico{width:20px;height:20px}\n#ch3App .ch3-pinbtn{background:var(--v-accent);border:1px solid var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none;height:32px;display:inline-flex;align-items:center;padding:0 9px;border-radius:999px;font-weight:800;font-size:10.5px}\n#ch3App .ch3-pinbtn .ch3-icotxt{gap:4px}\n#ch3App .ch3-pinbtn .ch3-ico{width:14px;height:14px}\n/* 본문 · 탭바 */\n#ch3App .ch3-main{background:var(--v-bg);padding:10px 12px 18px}\n#ch3App .ch3-main.ch3-roommain{padding:0}\n#ch3App .ch3-tabs{background:var(--v-surface);border-top:1px solid var(--v-line);padding:5px 6px calc(5px + env(safe-area-inset-bottom,0px));gap:2px}\n#ch3App .ch3-tab{color:var(--v-sub);font-weight:600;font-size:11.5px;letter-spacing:-.25px;gap:3px;height:52px;border-radius:12px;background:transparent}\n#ch3App .ch3-tab i{display:flex;align-items:center;justify-content:center;height:24px;font-size:0;line-height:0}\n#ch3App .ch3-tab .ch3-ico{width:23px;height:23px}\n#ch3App .ch3-tab.on{color:var(--v-text);background:var(--v-on-bg);font-weight:800}\n#ch3App .ch3-tab.on .ch3-ico{stroke-width:2.1}\n#ch3App .ch3-badge{border:1.5px solid var(--v-surface);background:#D92D20;color:#fff;font-weight:800}\n#ch3App .ch3-badge.gray{background:#5B6472}\n/* 섹션 · 카드 · 목록 */\n#ch3App .ch3-section{color:var(--v-sub);font-weight:700;font-size:12px;letter-spacing:-.1px}\n#ch3App .ch3-section small{color:var(--v-mute);font-weight:600}\n#ch3App .ch3-mycard{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none;border-radius:16px}\n#ch3App .ch3-mycard .ch3-sub{color:var(--v-sub)}\n#ch3App .ch3-chip{background:var(--v-chip);border:1px solid var(--v-line);color:var(--v-sub)}\n#ch3App .ch3-chip.off{background:var(--v-chip);color:var(--v-mute);border-color:var(--v-line)}\n#ch3App .ch3-edit{color:var(--v-sub);font-weight:700;display:inline-flex;align-items:center}\n#ch3App .ch3-edit .ch3-ico{width:14px;height:14px}\n#ch3App .ch3-av{background:var(--v-surface2);border:1px solid var(--v-line);color:var(--v-sub)}\n#ch3App .ch3-av img{width:100%;height:100%;object-fit:cover;display:block;image-rendering:auto}\n#ch3App .ch3-av.ch3-av-lg{box-shadow:none;border-width:2px;border-color:var(--v-line2)}\n#ch3App .ch3-av.ch3-av-group{background:var(--v-on-bg);border-color:var(--v-line);color:var(--v-text);font-size:0}\n#ch3App .ch3-av.ch3-av-group .ch3-ico{width:58%;height:58%}\n#ch3App .ch3-empty{color:var(--v-mute)}\n#ch3App .ch3-reccard{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none;border-radius:16px}\n#ch3App .ch3-reccard .ch3-sub{color:var(--v-sub)}\n#ch3App .ch3-reclabel{background:var(--v-chip);color:var(--v-sub);font-weight:700}\n#ch3App .ch3-row{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none;border-radius:16px}\n#ch3App .ch3-rowmid small{color:var(--v-sub)}\n#ch3App .ch3-reqwho small{color:var(--v-sub)}\n#ch3App .ch3-room{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none;border-radius:16px}\n#ch3App .ch3-room.ch3-left{background:var(--v-surface2);border-style:dashed}\n#ch3App .ch3-roomsub{color:var(--v-sub)}\n#ch3App .ch3-leftnote{color:#B45309 !important}\nhtml[data-theme=\"dark\"] #ch3App .ch3-leftnote{color:#FBBF77 !important}\n#ch3App .ch3-chev{color:var(--v-mute);font-weight:900}\n#ch3App .ch3-roomtop .ch3-time{color:var(--v-mute)}\n#ch3App .ch3-tag{background:var(--v-chip);color:var(--v-sub)}\n#ch3App .ch3-unread{background:#D92D20;color:#fff}\n#ch3App .ch3-newbadge{background:var(--v-text);color:var(--v-surface)}\n#ch3App .ch3-joinbtn{background:var(--v-accent);border:1px solid var(--v-accent-ink);box-shadow:none;color:var(--v-accent-ink)}\n#ch3App .ch3-bell{background:var(--v-surface);border:1px solid var(--v-line);font-size:0;line-height:0;color:var(--v-sub);width:32px;height:32px}\n#ch3App .ch3-bell .ch3-ico{width:17px;height:17px}\n#ch3App .ch3-bell.off{background:var(--v-chip);color:var(--v-mute);opacity:1}\n/* 버튼 */\n#ch3App .ch3-reqacts button,#ch3App .ch3-mini{border:1px solid var(--v-line2);background:var(--v-surface);color:var(--v-text);font-weight:700}\n#ch3App .ch3-reqacts .ch3-danger{color:var(--v-danger);border-color:var(--v-line2)}\n#ch3App .ch3-btn{border:1px solid var(--v-line2);background:var(--v-surface);color:var(--v-text);font-weight:700}\n#ch3App .ch3-btn.ch3-primary{background:var(--v-accent);border-color:var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none;font-weight:800}\n#ch3App .ch3-btn.ch3-ghost{background:transparent}\n#ch3App .ch3-reqcard{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none}\n#ch3App .ch3-reqprev{background:var(--v-surface2);color:var(--v-text)}\n#ch3App .ch3-reqprev span.ch3-reqtime{color:var(--v-mute)}\n/* 대화방 */\n#ch3App .ch3-roomhead{background:var(--v-surface);border-bottom:1px solid var(--v-line)}\n#ch3App .ch3-roomhead .ch3-iconbtn{width:32px;height:32px;border-radius:11px}\n#ch3App .ch3-roomhead .ch3-iconbtn .ch3-ico{width:18px;height:18px}\n#ch3App .ch3-roomtitle small{color:var(--v-sub)}\n#ch3App .ch3-rhbtn{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-sub);font-weight:700}\n#ch3App .ch3-rhbtn.danger{color:var(--v-danger)}\n#ch3App .ch3-banner{background:var(--v-on-bg);border-bottom:1px solid var(--v-line);color:var(--v-text)}\n#ch3App .ch3-banner button{background:var(--v-accent);border:1px solid var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none}\n#ch3App .ch3-msgs{background:var(--v-bg)}\n#ch3App .ch3-daysep{background:var(--v-chip);color:var(--v-sub)}\n#ch3App .ch3-sender{color:var(--v-sub)}\n#ch3App .ch3-bubble{background:var(--v-bubble);border:1px solid var(--v-bubble-line);color:var(--v-text);box-shadow:none;font-weight:500}\n#ch3App .ch3-msg.mine .ch3-bubble{background:var(--v-mine);border-color:var(--v-mine-line);color:var(--v-mine-ink);box-shadow:none;font-weight:600}\n#ch3App .ch3-mtime{color:var(--v-mute) !important}\n#ch3App .ch3-card{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none}\n#ch3App .ch3-cardhead small{color:var(--v-sub)}\n#ch3App .ch3-callbtn{background:var(--v-accent);border:1px solid var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none;font-weight:800;display:inline-flex;align-items:center;justify-content:center}\n#ch3App .ch3-callbtn .ch3-icotxt{justify-content:center}\n#ch3App .ch3-cardbtns .ch3-mini{background:var(--v-surface);border:1px solid var(--v-line2);color:var(--v-text);box-shadow:none}\n#ch3App .ch3-tel{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-sub)}\n#ch3App .ch3-saved{color:var(--v-ok)}\n#ch3App .ch3-filebubble{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-text)}\n#ch3App .ch3-filebubble small{color:var(--v-sub)}\n#ch3App .ch3-filebubble .ch3-ico{width:15px;height:15px}\n#ch3App .ch3-imgbubble img{border:1px solid var(--v-line)}\n/* 입력줄 */\n#ch3App .ch3-composer{background:var(--v-surface);border-top:1px solid var(--v-line)}\n#ch3App .ch3-plus{background:var(--v-surface2);border:1px solid var(--v-line);color:var(--v-text);font-size:0;line-height:0;display:flex;align-items:center;justify-content:center}\n#ch3App .ch3-plus .ch3-ico{width:20px;height:20px}\n#ch3App .ch3-composer textarea{background:var(--v-surface2);border:1px solid var(--v-line);color:var(--v-text);font-weight:500}\n#ch3App .ch3-composer textarea::placeholder{color:var(--v-mute)}\n#ch3App .ch3-send{background:var(--v-accent);border:1px solid var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none;font-weight:800}\n/* 시트 */\n#ch3App .ch3-sheet-wrap{background:var(--v-overlay)}\n#ch3App .ch3-sheet{background:var(--v-sheet);border:1px solid var(--v-line);border-bottom:0;box-shadow:none}\n#ch3App .ch3-sheet-title{color:var(--v-text);gap:7px}\n#ch3App .ch3-sheet-title .ch3-ico{width:18px;height:18px}\n#ch3App .ch3-sheet-title .ch3-icotxt .ch3-ico{width:18px;height:18px}\n#ch3App .ch3-sheet-x{background:var(--v-chip);color:var(--v-text);font-size:0;line-height:0;display:flex;align-items:center;justify-content:center}\n#ch3App .ch3-sheet-x .ch3-ico{width:15px;height:15px}\n#ch3App .ch3-sheetbtn,#ch3App .ch3-callopt{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-text)}\n#ch3App .ch3-sheetbtn small,#ch3App .ch3-callopt small{color:var(--v-sub)}\n#ch3App .ch3-sheetbtn.ghost{background:transparent;border-style:dashed;color:var(--v-sub)}\n#ch3App .ch3-setrow{background:var(--v-surface);border:1px solid var(--v-line)}\n#ch3App .ch3-setrow small{color:var(--v-sub)}\n#ch3App .ch3-switch{background:var(--v-chip);border:1px solid var(--v-line2)}\n#ch3App .ch3-switch i{box-shadow:none;background:#fff}\n#ch3App .ch3-switch.on{background:var(--v-accent);border-color:var(--v-accent-ink)}\n#ch3App .ch3-segbtn{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-sub);display:inline-flex;align-items:center;justify-content:center;gap:3px}\n#ch3App .ch3-segbtn .ch3-ico{width:14px;height:14px}\n#ch3App .ch3-segbtn.on{background:var(--v-accent);border-color:var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none}\n#ch3App .ch3-field label{color:var(--v-sub)}\n#ch3App .ch3-field input,#ch3App .ch3-sheet textarea{background:var(--v-surface2);border:1px solid var(--v-line);color:var(--v-text)}\n#ch3App .ch3-profilecard b{color:var(--v-text)}\n#ch3App .ch3-profilecard span{color:var(--v-sub)}\n#ch3App .ch3-reason{background:var(--v-surface);border:1px solid var(--v-line);color:var(--v-sub)}\n#ch3App .ch3-reason.on{background:var(--v-on-bg);border-color:var(--v-accent-ink);color:var(--v-text)}\n#ch3App .ch3-reportnote{color:var(--v-sub)}\n#ch3App .ch3-sheet-title span{color:var(--v-sub)}\n#ch3App .ch3-lightbox{background:rgba(0,0,0,.92)}\n/* 단체방 탭 */\n#ch3App .ch3-ghead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:2px 2px 6px}\n#ch3App .ch3-ghead b{font-size:13px;font-weight:800;color:var(--v-text);letter-spacing:-.2px}\n#ch3App .ch3-prembadge{display:inline-flex;align-items:center;padding:3px 9px;border-radius:999px;background:var(--v-on-bg);color:var(--v-text);font-size:11px;font-weight:800;border:1px solid var(--v-line);white-space:nowrap}\n#ch3App .ch3-locked{display:flex;flex-direction:column;align-items:center;gap:8px;padding:54px 18px;text-align:center;color:var(--v-text)}\n#ch3App .ch3-locked .ch3-ico{width:38px;height:38px;color:var(--v-mute)}\n#ch3App .ch3-locked b{font-size:14.5px;font-weight:800}\n#ch3App .ch3-locked small{font-size:12px;color:var(--v-sub);font-weight:600}\n/* 토스트 · 런처 */\n#ch3Toast{border-radius:12px;background:#1B1D22;color:#FFFFFF;box-shadow:none;font-weight:700;-webkit-font-smoothing:antialiased}\nhtml[data-theme=\"dark\"] #ch3Toast{background:#F2F4F8;color:#111318}\n#ch3Launcher{background:#FFD43B;color:#111318;border:2px solid #111318;box-shadow:none;font-weight:800}\n#ch3Launcher .ch3-ico{width:17px;height:17px}\n/* ===== v370 프로필 편집 — 사진·국가 ===== */\n#ch3App .v370avrow{display:flex;align-items:center;gap:10px}\n#ch3App .v370avprev{display:inline-flex;flex:none}\n#ch3App .v370avbtn{flex:1 1 auto;min-height:42px;padding:0 12px;font-weight:800;display:inline-flex;align-items:center;justify-content:center}\n#ch3App .v370avclr{flex:none;width:42px;min-height:42px;padding:0;font-weight:900}\n#ch3App .v370avnote{font-size:11.5px;font-weight:700;color:var(--v-sub);margin-top:6px;min-height:14px}\n#ch3App .v370ctyrow{display:flex;align-items:center;gap:8px}\n#ch3App .v370ctyflag{flex:none;font-size:22px;line-height:1}\n#ch3App .v370ctynote{font-size:11px;font-weight:600;color:var(--v-mute);margin-top:4px}\n#ch3App .v370ctyrow input{flex:1;min-width:0;text-transform:uppercase}";

  /* 아바타 에셋 경로 — 이 스크립트의 src 기준 (index.html → modules/ch3-avatars/) */
  var ASSET_BASE = 'modules/ch3-avatars/';
  try {
    var cs = document.currentScript;
    if (cs && cs.src) ASSET_BASE = cs.src.replace(/[^\/]*(\?.*)?$/, '') + 'ch3-avatars/';
  } catch (e0) { /* fallback */ }

  /* ------------------------------------------------------------------ *
   *  I18N — 7개 국어 키 구조 (ko/en 완비, 나머지는 en→ko 순서로 안전 폴백)
   * ------------------------------------------------------------------ */
  var T = {
    appSub: { ko: '비챗', en: 'Messenger', ja: 'メッセンジャー', zh: '聊天', th: 'แชท', vi: 'Trò chuyện', es: 'Mensajería', ru:'Мессенджер' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    settings: { ko: '설정', en: 'Settings', ja: '設定', zh: '设置', th: 'ตั้งค่า', vi: 'Cài đặt', es: 'Ajustes', ru:'Настройки' },
    settingsTitle: { ko: 'BeeChat 설정', en: 'BeeChat settings', ja: 'BeeChat 設定', zh: 'BeeChat 设置', th: 'ตั้งค่า BeeChat', vi: 'Cài đặt BeeChat', es: 'Ajustes de BeeChat', ru:'Настройки БиЧата' },
    notifyMode: { ko: '알림 방식', en: 'Notification style', ja: '通知の方式', zh: '通知方式', th: 'รูปแบบการแจ้งเตือน', vi: 'Kiểu thông báo', es: 'Estilo de notificación', ru:'Стиль уведомлений' },
    notifySound: { ko: '🔔 소리', en: '🔔 Sound', ja: '🔔 サウンド', zh: '🔔 声音', th: '🔔 เสียง', vi: '🔔 Âm thanh', es: '🔔 Sonido', ru:'🔔 Звук' },
    notifyVibrate: { ko: '📳 진동', en: '📳 Vibrate', ja: '📳 バイブ', zh: '📳 震动', th: '📳 สั่น', vi: '📳 Rung', es: '📳 Vibración', ru:'📳 Вибрация' },
    notifySilent: { ko: '🔕 무음', en: '🔕 Silent', ja: '🔕 サイレント', zh: '🔕 静音', th: '🔕 เงียบ', vi: '🔕 Im lặng', es: '🔕 Silencio', ru:'🔕 Тихий' },
    notifyModeDesc: { ko: 'BeeChat 알림이 오면 소리·진동·무음 중 어떻게 알려 줄지 골라요', en: 'Choose how BeeChat alerts you for new messages' },
    notifyModeSaved: { ko: '알림 방식을 바꿨어요', en: 'Notification style changed' },
    notifyPreview: { ko: '🔔 알림 미리보기', en: '🔔 Preview notification' },
    notifyPreviewSound: { ko: '🔔 (소리) 새 쪽지가 도착했어요', en: '🔔 (Sound) New message arrived' },
    notifyPreviewVibrate: { ko: '📳 (진동) 새 쪽지가 도착했어요', en: '📳 (Vibrate) New message arrived' },
    notifyPreviewSilent: { ko: '🔕 (무음) 새 쪽지가 도착했어요', en: '🔕 (Silent) New message arrived' },
    profileCardTitle: { ko: '프로필 카드', en: 'Profile card' },
    pinShortcut: { ko: '📲 홈 화면에 추가', en: '📲 Add to home screen', ja: '📲 ホーム画面に追加', zh: '📲 添加到主屏幕', th: '📲 เพิ่มไปที่หน้าจอหลัก', vi: '📲 Thêm vào màn hình chính', es: '📲 Añadir a la pantalla de inicio', ru:'📲 Добавить на главный экран' },
    pinRequested: { ko: '홈 화면에 BeeChat 바로가기를 추가하고 있어요', en: 'Adding the BeeChat shortcut to your home screen', ja: 'ホーム画面に BeeChat ショートカットを追加しています', zh: '正在将 BeeChat 快捷方式添加到主屏幕', th: 'กำลังเพิ่มทางลัด BeeChat ไปที่หน้าจอหลัก', vi: 'Đang thêm lối tắt BeeChat vào màn hình chính', es: 'Añadiendo el acceso directo de BeeChat a la pantalla de inicio', ru:'Добавление ярлыка BeeChat на главный экран' },
    pinAlready: { ko: '이미 홈 화면에 바로가기가 있어요', en: 'A shortcut is already on your home screen', ja: 'ホーム画面にすでにショートカットがあります', zh: '主屏幕上已经有快捷方式了', th: 'มีทางลัดอยู่บนหน้าจอหลักแล้ว', vi: 'Đã có lối tắt trên màn hình chính', es: 'Ya hay un acceso directo en tu pantalla de inicio', ru:'Ярлык уже находится на главном экране.' },
    pinUnavailable: { ko: '앱 설치 후 홈 화면에 BeeChat 바로가기를 추가할 수 있어요', en: 'After installing the app, you can add a BeeChat shortcut to your home screen', ja: 'アプリをインストールすると、ホーム画面に BeeChat ショートカットを追加できます', zh: '安装应用后，即可将 BeeChat 快捷方式添加到主屏幕', th: 'หลังติดตั้งแอป คุณสามารถเพิ่มทางลัด BeeChat ไปที่หน้าจอหลักได้', vi: 'Sau khi cài ứng dụng, bạn có thể thêm lối tắt BeeChat vào màn hình chính', es: 'Después de instalar la app, puedes añadir un acceso directo de BeeChat a la pantalla de inicio', ru:'После установки приложения вы можете добавить ярлык BeeChat на главный экран.' },
    tabFriends: { ko: '친구', en: 'Friends', ja: '友だち', zh: '好友', th: 'เพื่อน', vi: 'Bạn bè', es: 'Amigos', ru:'Друзья' },
    toastFriendListUpdated: { ko: '친구 목록이 업데이트됐어요', en: 'Friend list updated', ja: '友だちリストを更新しました', zh: '好友列表已更新', th: 'อัปเดตรายชื่อเพื่อนแล้ว', vi: 'Đã cập nhật danh sách bạn bè', es: 'Lista de amigos actualizada', ru:'Список друзей обновлен' },
    tabChats: { ko: '채팅', en: 'Chats', ja: 'チャット', zh: '聊天', th: 'แชท', vi: 'Trò chuyện', es: 'Chats', ru:'Чаты' },
    tabRequests: { ko: '요청', en: 'Requests', ja: 'リクエスト', zh: '请求', th: 'คำขอ', vi: 'Yêu cầu', es: 'Solicitudes', ru:'Запросы' },
    tabGroups: { ko: '단체방', en: 'Groups', ja: 'グループ', zh: '群聊', th: 'กลุ่ม', vi: 'Nhóm', es: 'Grupos', ru:'Группы' },
    groupsTitle: { ko: '동행·번개방', en: 'Meetups & groups', ja: '同行・グループ', zh: '结伴·群聊', th: 'กลุ่มเดินทาง·นัดพบ', vi: 'Nhóm đồng hành·hẹn gặp', es: 'Grupos y quedadas', ru:'Встречи и группы' },
    groupsNote: { ko: '여행 동행·번개 모임 단체방을 1:1 채팅과 따로 모아 보여요', en: 'Group rooms for travel meetups, kept apart from 1:1 chats', ja: '旅行の同行・オフ会グループルームを1:1チャットと分けて表示します', zh: '旅行结伴·临时聚会群聊与1:1聊天分开显示', th: 'ห้องกลุ่มสำหรับนัดรวมตัวเดินทาง แยกจากแชท 1:1', vi: 'Phòng nhóm đồng hành·hẹn gặp được tách riêng khỏi trò chuyện 1:1', es: 'Salas grupales para quedadas y viajes, separadas de los chats 1:1', ru:'Групповые комнаты для встреч в поездках, отдельно от чатов 1:1.' },
    noGroups: { ko: '아직 단체방이 없어요', en: 'No group rooms yet', ja: 'まだグループルームがありません', zh: '还没有群聊', th: 'ยังไม่มีห้องกลุ่ม', vi: 'Chưa có phòng nhóm nào', es: 'Aún no hay salas grupales', ru:'Групповых номеров пока нет' },
    groupBadge: { ko: 'PRO', en: 'PRO', ja: 'PRO', zh: 'PRO', th: 'PRO', vi: 'PRO', es: 'PRO', ru:'ПРО' },   /* v365 (#20): 작은 👑 이모지 제거 — PRO 만 */
    groupPremBadge: { ko: 'PRO', en: 'PRO', ja: 'PRO', zh: 'PRO', th: 'PRO', vi: 'PRO', es: 'PRO', ru:'ПРО' },
    groupPremOnly: { ko: 'PRO 회원만 사용이 가능해요', en: 'Available to PRO members only', ja: 'PRO会員のみご利用いただけます', zh: '仅PRO会员可以使用', th: 'ใช้งานได้เฉพาะสมาชิก PRO เท่านั้น', vi: 'Chỉ thành viên PRO mới sử dụng được', es: 'Solo disponible para miembros PRO', ru:'Доступно только для членов PRO' },
    groupPremNote: { ko: '단체방은 PRO 회원 전용이에요', en: 'Group rooms are for PRO members', ja: 'グループルームはPRO会員専用です', zh: '群聊仅限PRO会员使用', th: 'ห้องกลุ่มสำหรับสมาชิก PRO เท่านั้น', vi: 'Phòng nhóm chỉ dành cho thành viên PRO', es: 'Las salas grupales son solo para miembros PRO', ru:'Групповые комнаты предназначены для участников PRO.' },
    loading: { ko: '불러오는 중…', en: 'Loading…' },
    toastError: { ko: '잠시 후 다시 시도해 주세요', en: 'Please try again in a moment' },

    myProfile: { ko: '내 프로필', en: 'My profile' },
    editProfile: { ko: '프로필 편집', en: 'Edit profile' },
    /* v370: 프로필 편집 창 — 사진(아바타) · 한 줄 상태 · 국가(기본 KR) */
    profilePhoto: { ko: '프로필 사진', en: 'Profile photo', ja: 'プロフィール写真', zh: '个人资料照片', th: 'รูปโปรไฟล์', vi: 'Ảnh hồ sơ', es: 'Foto de perfil', ru:'Фото профиля' },
    choosePhoto: { ko: '사진 고르기', en: 'Choose photo', ja: '写真を選ぶ', zh: '选择照片', th: 'เลือกรูปภาพ', vi: 'Chọn ảnh', es: 'Elegir foto', ru:'Выбрать фото' },
    photoUploading: { ko: '사진을 올리는 중…', en: 'Uploading photo…', ja: '写真をアップロード中…', zh: '正在上传照片…', th: 'กำลังอัปโหลดรูป…', vi: 'Đang tải ảnh lên…', es: 'Subiendo foto…', ru:'Загрузка фотографии…' },
    photoPicked: { ko: '사진을 골랐어요 · 저장을 눌러 주세요', en: 'Photo chosen · tap Save to apply', ja: '写真を選びました · 保存を押してください', zh: '已选好照片 · 请点保存', th: 'เลือกรูปแล้ว · กดบันทึกเพื่อใช้', vi: 'Đã chọn ảnh · nhấn Lưu để áp dụng', es: 'Foto elegida · pulsa Guardar', ru:'Фотография выбрана · нажмите «Сохранить», чтобы подать заявку' },
    photoReadFail: { ko: '사진을 읽지 못했어요 · 다시 골라 주세요', en: 'Could not read the photo · please choose again', ja: '写真を読み込めません · もう一度選んでください', zh: '无法读取照片 · 请重新选择', th: 'อ่านรูปไม่ได้ · โปรดเลือกใหม่', vi: 'Không đọc được ảnh · hãy chọn lại', es: 'No se pudo leer la foto · elige otra vez', ru:'Не удалось прочитать фото · выберите еще раз' },
    countryCodeHint: { ko: '2자리 국가 코드 (예: KR)', en: '2-letter country code (e.g. KR)', ja: '2文字の国コード（例: KR）', zh: '两位国家代码（例：KR）', th: 'รหัสประเทศ 2 ตัว (เช่น KR)', vi: 'Mã quốc gia 2 ký tự (vd: KR)', es: 'Código de país de 2 letras (ej. KR)', ru:'Двухбуквенный код страны (например, KR)' },
    defaultCountryNote: { ko: '비어 있으면 🇰🇷 한국(KR)으로 저장해요', en: 'If empty, saved as 🇰🇷 South Korea (KR)', ja: '空欄なら 🇰🇷 韓国(KR) として保存します', zh: '留空时保存为 🇰🇷 韩国(KR)', th: 'ถ้าว่างจะบันทึกเป็น 🇰🇷 เกาหลีใต้ (KR)', vi: 'Nếu để trống sẽ lưu là 🇰🇷 Hàn Quốc (KR)', es: 'Si está vacío se guarda como 🇰🇷 Corea del Sur (KR)', ru:'Если пусто, сохранено как 🇰🇷 Южная Корея (KR)' }, 
    nickname: { ko: '닉네임', en: 'Nickname' },
    country: { ko: '출신국', en: 'Country' },
    city: { ko: '도시 (선택)', en: 'City (optional)' },
    save: { ko: '저장', en: 'Save' },
    cancel: { ko: '취소', en: 'Cancel' },
    profileSaved: { ko: '프로필을 저장했어요', en: 'Profile saved' },
    recommendVisible: { ko: '추천 친구 노출', en: 'Show in friend recommendations' },
    recommendOnDesc: { ko: 'BeeChat 추천 친구에 내 프로필이 보여요', en: 'Your profile can appear in BeeChat friend recommendations' },
    recommendOff: { ko: '추천 친구에 내 프로필이 보이지 않아요', en: 'Your profile is hidden from friend recommendations' },
    recommendOffToast: { ko: '추천 친구에서 내 프로필을 숨겼어요', en: 'Your profile is hidden from recommendations' },
    recommendOnToast: { ko: '추천 친구에 내 프로필을 보여 줘요', en: 'Your profile can now be shown in recommendations' },
    resetDemo: { ko: '데모 데이터 초기화', en: 'Reset demo data' },
    demoReset: { ko: '데모 데이터를 초기화했어요', en: 'Demo data reset' },
    demoNote: { ko: '지금은 데모(목) 모드예요 — 서버 연결 전에도 모든 화면을 눌러 볼 수 있어요', en: 'Demo mode — you can try every screen before the server is connected' },

    recommended: { ko: '추천 친구', en: 'Recommended friends' },
    recLabel: { ko: '추천 친구', en: 'Recommended' },
    addFriend: { ko: '친구 신청', en: 'Add friend' },
    requested: { ko: '요청 보냄', en: 'Requested' },
    sendNote: { ko: '쪽지 보내기', en: 'Send message' },
    accept: { ko: '수락', en: 'Accept' },
    decline: { ko: '거절', en: 'Decline' },
    friendsList: { ko: '친구 목록', en: 'Friends' },
    friendRequests: { ko: '받은 친구 요청', en: 'Friend requests' },
    noFriends: { ko: '아직 친구가 없어요. BeeChat에서 친구를 찾아보세요', en: 'No friends yet — find friends on BeeChat' },
    noRecommended: { ko: '지금은 추천할 친구가 없어요', en: 'No friend recommendations right now' },
    noFriendRequests: { ko: '받은 친구 요청이 없어요', en: 'No friend requests', ja: '届いた友だち申請はありません', zh: '没有收到的好友申请', th: 'ไม่มีคำขอเป็นเพื่อนที่ได้รับ', vi: 'Không có lời mời kết bạn nào', es: 'No hay solicitudes de amistad recibidas', ru:'Нет запросов в друзья' },
    toastFriendRequested: { ko: '친구 요청을 보냈어요', en: 'Friend request sent' },
    toastFriendAccepted: { ko: '친구가 됐어요', en: 'You are now friends' },
    toastFriendDeclined: { ko: '요청을 거절했어요', en: 'Request declined' },
    friendRequestExists: { ko: '이미 보낸 요청이 있어요', en: 'A request is already pending' },
    cannotRequest: { ko: '지금은 친구 신청을 보낼 수 없어요', en: 'Cannot send a friend request right now' },

    chat1to1: { ko: '1:1 채팅', en: '1:1 Chat' },
    callNormal: { ko: '📞 일반 통화(무료)', en: '📞 Free voice call' },
    callInterp: { ko: '🌐 통역 통화(티켓)', en: '🌐 Interpreted call (ticket)' },
    sendContact: { ko: '내 연락처 보내기', en: 'Send my contact' },
    callTitle: { ko: '📞 통화', en: '📞 Call' },
    callNormalDesc: { ko: '1:1 일반 통화 · 무료 · 앱 안 음성 통화', en: '1:1 voice call · Free · in-app audio' },
    callInterpDesc: { ko: '1:1 통역 통화 · 티켓 사용 · 순차 통역', en: '1:1 interpreted call · uses a ticket · consecutive interpretation' },
    callNote: { ko: '발신자 부담 · 통화 시작 후 1분 단위 올림 과금', en: 'Caller pays · billed per started minute after connecting' },
    groupCallOnly: { ko: '단체방은 일반 무료 음성만 지원해요', en: 'Group rooms support free voice calls only' },
    groupCallBtn: { ko: '📞 단체 일반 무료 음성', en: '📞 Free group voice call' },
    callMockNormal: { ko: '일반 통화는 무료예요 (통화 연결은 다음 단계에서 열려요)', en: 'Voice calls are free (call connection opens in the next step)' },
    callMockInterp: { ko: '통역 통화는 티켓 1개로 연결돼요 (통역 통화는 다음 단계에서 열려요)', en: 'Interpreted calls use 1 ticket (opens in the next step)' },
    callingName: { ko: '{name}님에게 전화 거는 중…', en: 'Calling {name}…' },

    chats: { ko: '채팅', en: 'Chats' },
    noChats: { ko: '아직 대화가 없어요. BeeChat에서 친구와 첫 대화를 시작해 보세요', en: 'No chats yet — start your first chat with a friend on BeeChat' },
    notifyOn: { ko: '방 알림 켜짐', en: 'Room notifications on' },
    notifyOff: { ko: '방 알림 꺼짐', en: 'Room notifications off' },
    newPosts: { ko: '새 글 {n}', en: '{n} new' },
    rejoin: { ko: '들어가기', en: 'Join' },
    leftBanner: { ko: '이 방에서 나갔어요 · 새 글 {n}개', en: 'You left this room · {n} new' },
    joined: { ko: '방에 들어왔어요', en: 'Joined the room' },
    you: { ko: '나', en: 'You' },
    outgoingRequest: { ko: '요청 보냄', en: 'Request sent' },
    outgoingNote: { ko: '상대가 수락하면 알림이 켜져요', en: 'Notifications turn on when they accept or reply' },
    requestBanner: { ko: '쪽지 요청함 · 첫 쪽지는 알림이 울리지 않아요', en: 'Message requests · first messages do not notify' },
    requestBannerOut: { ko: '요청 보냄 · 상대가 수락하면 알림이 켜져요', en: 'Request sent · notifications turn on when they accept' },
    reply: { ko: '답장', en: 'Reply' },
    requestAcceptedToast: { ko: '채팅으로 옮겼어요', en: 'Moved to Chats' },
    groupMembers: { ko: '멤버 {n}명', en: '{n} members' },

    requestBoxTitle: { ko: '📥 쪽지 요청함', en: '📥 Message requests' },
    requestBoxNote: { ko: '모르는 사람의 첫 쪽지는 알림이 울리지 않아요. 수락하거나 답장하면 채팅으로 옮겨져요.', en: 'First messages from strangers do not notify. Accept or reply to move them to Chats.' },
    noRequests: { ko: '새 쪽지 요청이 없어요', en: 'No message requests' },
    requestTag: { ko: '쪽지 요청', en: 'Message request' },

    send: { ko: '전송', en: 'Send' },
    messagePlaceholder: { ko: '메시지 입력', en: 'Type a message' },
    attach: { ko: '첨부', en: 'Attach' },
    attachTitle: { ko: '무엇을 보낼까요?', en: 'What would you like to send?' },
    attachPhoto: { ko: '📷 사진 보내기', en: '📷 Send photo' },
    attachFile: { ko: '📎 파일 보내기', en: '📎 Send file' },
    attachContact: { ko: '📇 내 연락처 보내기', en: '📇 Send my contact' },
    /* v364 📍 위치 공유 — 1:1 채팅방 + (첨부) · 친구 프로필 시트 */
    attachLoc: { ko: '📍 위치 공유', en: '📍 Share location', ja: '📍 位置を共有', zh: '📍 共享位置', th: '📍 แชร์ตำแหน่ง', vi: '📍 Chia sẻ vị trí', es: '📍 Compartir ubicación', ru:'📍 Поделиться местоположением' },
    locView: { ko: '📍 위치 보기', en: '📍 View location', ja: '📍 位置を見る', zh: '📍 查看位置', th: '📍 ดูตำแหน่ง', vi: '📍 Xem vị trí', es: '📍 Ver ubicación', ru:'📍 Посмотреть местоположение' },
    locSend: { ko: '📍 내 위치 보내기', en: '📍 Send my location', ja: '📍 自分の位置を送る', zh: '📍 发送我的位置', th: '📍 ส่งตำแหน่งของฉัน', vi: '📍 Gửi vị trí của tôi', es: '📍 Enviar mi ubicación', ru:'📍 Отправить мое местоположение' },
    locPreview: { ko: '📍 위치', en: '📍 Location', ja: '📍 位置', zh: '📍 位置', th: '📍 ตำแหน่ง', vi: '📍 Vị trí', es: '📍 Ubicación', ru:'📍Местоположение' },
    attachNote: { ko: '사진 최대 5MB · 파일은 R2 연결 전까지 KV에 임시 저장(최대 10MB)돼요', en: 'Photos up to 5MB · files are temporarily stored in KV until R2 is enabled (up to 10MB)' },
    photoTooBig: { ko: '사진은 5MB까지 보낼 수 있어요', en: 'Photos can be up to 5MB' },
    fileTooBig: { ko: '파일이 너무 커요 (R2 연결 전 최대 10MB)', en: 'File is too large (up to 10MB until R2 is enabled)' },
    uploadFail: { ko: '첨부를 보내지 못했어요', en: 'Could not send the attachment' },
    sending: { ko: '보내는 중…', en: 'Sending…' },

    report: { ko: '신고', en: 'Report' },
    block: { ko: '차단', en: 'Block' },
    reportTitle: { ko: '신고하기', en: 'Report' },
    reportSpam: { ko: '스팸·광고', en: 'Spam or ads' },
    reportAbuse: { ko: '욕설·괴롭힘', en: 'Abuse or harassment' },
    reportScam: { ko: '사기·사칭', en: 'Scam or impersonation' },
    reportOther: { ko: '기타', en: 'Other' },
    reportDetail: { ko: '내용 (선택)', en: 'Details (optional)' },
    reportSubmit: { ko: '신고 접수', en: 'Submit report' },
    reportDone: { ko: '신고가 접수됐어요', en: 'Report submitted' },
    reportFailed: { ko: '신고를 접수하지 못했어요', en: 'Could not submit the report' },
    blockTitle: { ko: '차단할까요?', en: 'Block this person?' },
    blockDesc: { ko: '차단하면 이 사람의 쪽지·명함·통화를 받지 않아요.', en: 'You will not receive their messages, contact cards, or calls.' },
    blockConfirm: { ko: '차단하기', en: 'Block' },
    blockDone: { ko: '차단했어요', en: 'Blocked' },

    cardCall: { ko: '📞 전화 걸기', en: '📞 Call' },
    cardSave: { ko: '저장', en: 'Save' },
    cardSaved: { ko: '저장됨', en: 'Saved' },
    cardRevoke: { ko: '회수', en: 'Revoke' },
    cardRevoked: { ko: '회수된 명함', en: 'Contact revoked' },
    cardSent: { ko: '내 연락처를 보냈어요', en: 'Your contact was sent' },
    cardNoPhone: { ko: '전화번호 미등록', en: 'No phone number' },
    telApp: { ko: '기본 전화앱', en: 'Phone app' },
    cardMine: { ko: '내가 보낸 명함', en: 'Your contact card' },
    toastSavedCard: { ko: '명함을 저장했어요', en: 'Contact saved' },
    toastRevoked: { ko: '명함을 회수했어요', en: 'Contact revoked' },

    closeAria: { ko: '닫기', en: 'Close' },
    backAria: { ko: '뒤로', en: 'Back' },
    noPhone: { ko: '전화번호가 없어요', en: 'No phone number' },
    blockedDoneToast: { ko: '차단했어요', en: 'Blocked' },
    /* v369 실시간 폴링 · 앱 안 알림 */
    newMsgPreview: { ko: '새 메시지', en: 'New message', ja: '新着メッセージ', zh: '新消息', th: 'ข้อความใหม่', vi: 'Tin nhắn mới', es: 'Mensaje nuevo', ru:'Новое сообщение' },
    friendReqNew: { ko: '새 친구 요청이 왔어요', en: 'New friend request', ja: '新しい友だち申請が届きました', zh: '有新的好友请求', th: 'มีคำขอเป็นเพื่อนใหม่', vi: 'Có lời mời kết bạn mới', es: 'Nueva solicitud de amistad', ru:'Новый запрос на добавление в друзья' },
    offlineMode: { ko: '데모', en: 'Demo' }
  };

  function detectLang() {
    var cand = '';
    try {
      cand = window.JB_LANG || (document.documentElement && document.documentElement.lang) || localStorage.getItem('jb_lang') || '';
    } catch (e) { cand = ''; }
    if (!cand) { try { cand = navigator.language || navigator.userLanguage || ''; } catch (e2) { cand = ''; } }
    cand = String(cand || '').toLowerCase().split(/[-_]/)[0];
    if (cand === 'zh') {
      var full = '';
      try { full = String(navigator.language || '').toLowerCase(); } catch (e3) { full = ''; }
      if (full.indexOf('tw') >= 0 || full.indexOf('hant') >= 0) cand = 'zh';
    }
    if (LANGS.indexOf(cand) >= 0) return cand;
    if (cand === 'kr') return 'ko';
    return 'ko';
  }

  function t(key, vars) {
    var row = T[key];
    var s = key;
    if (row) {
      var l = state.lang || 'ko';
      s = row[l] || row.en || row.ko || key;
    }
    if (vars) {
      for (var k in vars) {
        if (Object.prototype.hasOwnProperty.call(vars, k)) s = s.split('{' + k + '}').join(String(vars[k]));
      }
    }
    return s;
  }

  /* ------------------------------------------------------------------ *
   *  DOM / 포맷 유틸
   * ------------------------------------------------------------------ */
  function esc(v) {
    return String(v == null ? '' : v)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function $(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function el(tag, id, cls) { var e = document.createElement(tag); if (id) e.id = id; if (cls) e.className = cls; return e; }
  function on(e, ev, fn) { if (e && e.addEventListener) e.addEventListener(ev, fn, false); }
  function nowMs() { return Date.now(); }

  /* ------------------------------------------------------------------ *
   *  v345 🎨 카톡급 선명화 — 단색 벡터 선 아이콘(24px stroke SVG · currentColor)
   *  표정 이모지 → 단색 선 SVG 로 교체. 모든 아이콘은 같은 굵기(1.8)로 또렷하게.
   * ------------------------------------------------------------------ */
  var ICONS = {
    x: '<path d="M6 6l12 12M18 6L6 18"/>',
    tune: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
    bee: '<ellipse cx="12" cy="14.2" rx="4.5" ry="6.2"/><path d="M8 11.6h8M8 15h8"/><path d="M7.6 8.6C5.4 6.2 2.8 6.7 2.8 8.7c0 1.9 2.1 2.7 4.9 2.1"/><path d="M16.4 8.6c2.2-2.4 4.8-1.9 4.8.1 0 1.9-2.1 2.7-4.9 2.1"/><path d="M12 8V5.2"/>',
    pin: '<rect x="7" y="2.6" width="10" height="18.8" rx="2.6"/><path d="M12 8.2v5.6M9.2 11h5.6"/>',
    users: '<circle cx="9" cy="8" r="3.4"/><path d="M2.8 20c0-3.4 2.8-5.6 6.2-5.6s6.2 2.2 6.2 5.6"/><path d="M16.2 5.3a3 3 0 0 1 0 5.7"/><path d="M17.4 14.8c2.2.6 3.8 2.3 3.8 5.2"/>',
    chat: '<path d="M4 6.6A2.6 2.6 0 0 1 6.6 4h10.8A2.6 2.6 0 0 1 20 6.6v6.8a2.6 2.6 0 0 1-2.6 2.6H10l-4.6 4v-4A1.6 1.6 0 0 1 4 14.4z"/><path d="M8.4 10h.01M12 10h.01M15.6 10h.01"/>',
    groups: '<circle cx="12" cy="7" r="2.9"/><circle cx="5" cy="9.6" r="2.2"/><circle cx="19" cy="9.6" r="2.2"/><path d="M7.6 20c0-3 2-5 4.4-5s4.4 2 4.4 5"/><path d="M2.6 19c0-2 1.2-3.4 3-3.8"/><path d="M21.4 19c0-2-1.2-3.4-3-3.8"/>',
    inbox: '<path d="M3.5 13.5 6 5.5h12l2.5 8v5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/><path d="M3.5 13.5H9l1 2.5h4l1-2.5h5.5"/>',
    back: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    bell: '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.6 2.2H4.4z"/><path d="M10 20.6a2.2 2.2 0 0 0 4 0"/>',
    bellOff: '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.6 2.2H4.4z"/><path d="M10 20.6a2.2 2.2 0 0 0 4 0"/><path d="M4 4l16 16"/>',
    phone: '<path d="M6.4 3.6h2.9l1.4 3.8-2 1.5a12.2 12.2 0 0 0 5.4 5.4l1.5-2 3.8 1.4v2.9a2 2 0 0 1-2.2 2A16.4 16.4 0 0 1 4.4 5.8a2 2 0 0 1 2-2.2z"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    edit: '<path d="M4 20l.8-4 11-11a2.1 2.1 0 0 1 3 3l-11 11z"/><path d="M14.5 6.5l3 3"/>',
    image: '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><circle cx="9" cy="10" r="1.5"/><path d="M4.5 17.5l4.5-4 3.5 3 2.5-2 4.5 4"/>',
    file: '<path d="M20 11.5l-8.2 8.2a5 5 0 0 1-7.1-7.1l9-9a3.4 3.4 0 0 1 4.8 4.8l-9 9a1.8 1.8 0 0 1-2.5-2.5l8.2-8.2"/>',
    contact: '<rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="9" cy="11" r="2"/><path d="M6 16c.5-1.6 1.7-2.4 3-2.4s2.5.8 3 2.4"/><path d="M14.5 10h4M14.5 13.5h4"/>',
    globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.4 3.8 5.2 3.8 8.5s-1.3 6.1-3.8 8.5c-2.5-2.4-3.8-5.2-3.8-8.5S9.5 5.9 12 3.5z"/>',
    vibrate: '<rect x="8.5" y="5" width="7" height="14" rx="2"/><path d="M4.5 9v6M2 10.5v3M19.5 9v6M22 10.5v3"/>',
    lock: '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
    flag: '<path d="M5 21V4M5 4h12l-2.2 4.2L17 12.5H5"/>',
    ban: '<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>',
    /* v366: 검색 · QR · 달력(자동 예약) · 더보기 · 티켓 · 나가기 */
    search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    qr: '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2v2h-2zM18 14h2v2h-2zM14 18h2v2h-2zM18 18h2v2h-2z"/>',
    calendar: '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M8.5 14h2M13.5 14h2M8.5 17.2h2"/>',
    dots: '<circle cx="5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="19" cy="12" r="1.6"/>',
    ticket: '<path d="M3.5 8.5a2 2 0 0 1 2-2h13a2 2 0 0 1 2 2v2.1a1.9 1.9 0 0 0 0 3.8v2.1a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2v-2.1a1.9 1.9 0 0 0 0-3.8z"/><path d="M14.5 7v10" stroke-dasharray="2 2"/>',
    leave: '<path d="M10 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h4"/><path d="M15 8l4 4-4 4M19 12H9"/>'
  };
  function svgIcon(name){
    var p = ICONS[name];
    if (!p) return '';
    return '<svg class="ch3-ico" data-ch3-ico="' + name + '" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + p + '</svg>';
  }
  /* 앞머리 이모지+공백 제거 (labelIco 로 SVG 아이콘을 앞에 붙일 때) */
  function stripLead(s){
    return String(s == null ? '' : s).replace(/^(?:[\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]|[\uD83C-\uD83E][\uDC00-\uDFFF]\uFE0F?)+[ \u00A0]*/, '');
  }
  function labelIco(key, icon){
    return '<span class="ch3-icotxt">' + svgIcon(icon) + '<span>' + esc(stripLead(t(key))) + '</span></span>';
  }
  function initial(name) { var s = String(name || '?').trim(); return s ? s.charAt(0).toUpperCase() : '?'; }
  function fmtTime(ms) {
    try {
      var d = new Date(Number(ms) || 0);
      var h = d.getHours(), m = d.getMinutes();
      var ampm = h < 12 ? '오전' : '오후';
      var hh = h % 12; if (hh === 0) hh = 12;
      return (state.lang === 'ko' ? ampm + ' ' : '') + hh + ':' + (m < 10 ? '0' + m : m);
    } catch (e) { return ''; }
  }
  function fmtSize(b) {
    var n = Number(b) || 0;
    if (n < 1024) return n + ' B';
    if (n < 1024 * 1024) return (n / 1024).toFixed(1) + ' KB';
    return (n / 1024 / 1024).toFixed(1) + ' MB';
  }
  function flagOf(code) {
    /* v370: 두 글자 국가 코드면 모두 국기 이모지로 (🇰🇷·🇹🇭·🇻🇳… 전 세계) — 아니면 🌏 */
    var c = String(code || '').trim().toUpperCase();
    if (!/^[A-Z]{2}$/.test(c)) return '🌏';
    try { return String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65); } catch (e) { return '🌏'; }
  }
  function normCountryCode(v) {
    var c = String(v == null ? '' : v).trim().toUpperCase().replace(/[^A-Z]/g, '');
    return c.slice(0, 2);
  }
  function countryLabel(code) {
    var c = String(code || '').toUpperCase();
    if (!c) return '';
    return flagOf(c) + ' ' + c;
  }
  /* v370: 내 프로필 국가가 비어 있으면 KR(🇰🇷) 기본값으로 — 내 줄·친구 목록·명함 모두 국기로 보이게 */
  function meCountry(me) {
    var c = normCountryCode(me && me.country);
    return c || 'KR';
  }
  function avatarHtml(av, name, cls) {
    var c = 'ch3-av' + (cls ? ' ' + cls : '');
    if (av && av.type === 'photo' && av.fileId) {
      var prev = state.previews[av.fileId];
      /* v370: 영구 아바타(av_…)는 공개 주소 GET /ch3/avatars/<avId> 를 바로 <img src> 에 (v370-profile.js) */
      if (!prev) { try { if (window.jb370Avatar && typeof window.jb370Avatar.srcOf === 'function') prev = String(window.jb370Avatar.srcOf(av) || ''); } catch (eAv0) { } }
      if (prev) return '<span class="' + c + ' ch3-av-photo"><img src="' + esc(prev) + '" alt=""></span>';
      return '<span class="' + c + ' ch3-av-photo" data-avfile="' + esc(av.fileId) + '">' + esc(initial(name)) + '</span>';
    }
    var ch = (av && av.character) || 'baseball';
    if (CHARS.indexOf(ch) < 0) ch = 'baseball';
    return '<span class="' + c + '"><img src="' + esc(ASSET_BASE + 'avatar-' + ch + '.webp') + '" alt="" loading="lazy"></span>';
  }
  function findProfile(uid) {
    if (!uid) return null;
    if (state.profile && state.profile.userId === uid) return state.profile;
    for (var i = 0; i < state.rooms.length; i++) {
      var r = state.rooms[i];
      if (r.peer && r.peer.userId === uid) return r.peer;
    }
    for (var j = 0; j < state.friends.length; j++) if (state.friends[j].userId === uid) return state.friends[j];
    for (var k = 0; k < state.requests.length; k++) if (state.requests[k].userId === uid) return state.requests[k].profile;
    for (var q = 0; q < state.recommended.length; q++) if (state.recommended[q].userId === uid) return state.recommended[q];
    return state.profileCache && state.profileCache[uid] ? state.profileCache[uid] : null;
  }

  /* ------------------------------------------------------------------ *
   *  상태
   * ------------------------------------------------------------------ */
  var state = {
    open: false, lang: 'ko', tab: 'friends', view: 'tabs', roomId: null,
    profile: null, friends: [], requests: [], recommended: [], rooms: [], counts: { requests: 0, unread: 0 },
    room: null, messages: [], drafts: {}, previews: {}, profileCache: {},
    sheet: null, sheetData: {}, requested: {}, busy: false, loading: false, mock: false,
    pendingFileKind: 'file', reportReason: 'spam', mockFiles: null, filePreviews: {},
    notifyMode: 'sound', allNotify: true,
    avatarDraft: null, avatarBusy: false   /* v370: 프로필 편집 창에서 고른 새 사진(저장 전) */
  };
  var LS_NOTIFY = 'jb_ch3_notify_mode';
  /* v366: #27 즐겨찾기·이름 변경 · #28 상단 고정 · #29 전체 알림 · #31 요청 무시 · #33 통화 티켓 · #34 읽음 표시 */
  var LS_V366_FAV = 'jb366_fav_v1', LS_V366_ALIAS = 'jb366_alias_v1', LS_V366_PIN = 'jb366_pin_v1', LS_V366_ALLNOTI = 'jb366_all_notify_v1';
  var LS_V366_RECDIS = 'jb366_rec_dismiss_v1', LS_V366_REQDIS = 'jb366_req_dismiss_v1', LS_V366_STATUS = 'jb366_status_v1', LS_V366_READS = 'jb366_reads_v1', LS_V366_TICKETS = 'jb366_call_tickets_v1';
  function v366Map(k){ try{ var o = JSON.parse(localStorage.getItem(k) || '{}'); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; } }
  function v366MapSet(k, o){ try{ localStorage.setItem(k, JSON.stringify(o || {})); }catch(e){} }
  function v366Get(k, d){ try{ var v = localStorage.getItem(k); return v == null ? d : v; }catch(e){ return d; } }
  function v366Set(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  var toastTimer = null;
  var rootEl = null;
  var toastEl = null;
  var fileInputEl = null;
  var launcherEl = null;

  /* ------------------------------------------------------------------ *
   *  MOCK 어댑터 — localStorage 기반 (서버 연결 전에도 모든 화면을 눌러 볼 수 있게)
   * ------------------------------------------------------------------ */
  function mockPub(p) {
    if (!p) return null;
    var av = p.avatar || { type: 'character', character: 'baseball', bg: 'sky' };
    if (av.type === 'photo') return { userId: p.userId, nickname: p.nickname, country: p.country || '', avatar: { type: 'photo', fileId: av.fileId } };
    var ch = av.character || 'baseball';
    if (CHARS.indexOf(ch) < 0) ch = 'baseball';
    return { userId: p.userId, nickname: p.nickname, country: p.country || '', avatar: { type: 'character', character: ch, bg: BG_OF[ch] } };
  }

  /* v387 55번: 예시(더미) 데이터 제거 — 기본 목 상태는 완전히 빈 페이지.
     · seedMock() = 빈 상태(내 프로필만) · 아래 seedDemoMock() 은 자동 QA 검사가 명시적으로 부를 때만 쓰는 예시 데이터 */
  function seedDemoMock() {
    var now = Date.now();
    var me = {
      userId: 'me', nickname: '준', country: 'KR', city: 'Daegu', lang: 'ko', discoverable: true,
      avatar: { type: 'character', character: 'coffee', bg: 'latte', bgHex: '#F6DCC8' },
      phone: '+821066329978', phoneMasked: '010-****-9978'
    };
    function prof(uid, nickname, country, city, lang, character) {
      return { userId: uid, nickname: nickname, country: country, city: city, lang: lang, discoverable: true, avatar: { type: 'character', character: character, bg: BG_OF[character] } };
    }
    var profiles = {
      u_yuki: prof('u_yuki', 'Yuki', 'JP', 'Osaka', 'ja', 'surfing'),
      u_minji: prof('u_minji', '민지', 'KR', 'Daegu', 'ko', 'camera'),
      u_carlos: prof('u_carlos', 'Carlos', 'ES', 'Madrid', 'es', 'cycling'),
      u_sora: prof('u_sora', 'Sora', 'JP', 'Tokyo', 'ja', 'baseball'),
      u_somchai: prof('u_somchai', 'Somchai', 'TH', 'Bangkok', 'th', 'camping'),
      u_lin: prof('u_lin', 'Lin', 'CN', 'Shanghai', 'zh', 'music'),
      u_emma: prof('u_emma', 'Emma', 'FR', 'Paris', 'fr', 'coffee'),
      u_alex: prof('u_alex', 'Alex', 'US', 'Los Angeles', 'en', 'baseball'),
      u_nok: prof('u_nok', 'Nok', 'TH', 'Phuket', 'th', 'surfing')
    };
    var rooms = [];
    rooms.push({
      roomId: 'dm_me_u_yuki', type: 'dm', name: '', owner: '', members: ['me', 'u_yuki'], state: 'accepted', requestFor: null, seq: 4,
      createdAt: now - 86400000 * 3, updatedAt: now - 60000 * 18, lastAt: now - 60000 * 18,
      lastMessage: { from: 'u_yuki', type: 'contact_card', preview: '📇 Yuki', at: now - 60000 * 18, seq: 4 },
      prefs: { me: { state: 'active', mute: false, lastReadSeq: 3, joinedAt: now - 86400000 * 3 }, u_yuki: { state: 'active', mute: false, lastReadSeq: 4, joinedAt: now - 86400000 * 3 } },
      messages: [
        { id: 'm_y1', seq: 1, from: 'me', type: 'text', text: 'Hi Yuki! 오사카 날씨 어때?', at: now - 60000 * 70 },
        { id: 'm_y2', seq: 2, from: 'u_yuki', type: 'text', text: '맑아요 ☀️ 지금 18도!', at: now - 60000 * 65 },
        { id: 'm_y3', seq: 3, from: 'me', type: 'text', text: '좋다~ 저녁에 같이 통역 통화 해요', at: now - 60000 * 22 },
        { id: 'm_y4', seq: 4, from: 'u_yuki', type: 'contact_card', text: '연락처 보내요!', at: now - 60000 * 18, contactCard: { displayName: 'Yuki', avatar: { type: 'character', character: 'surfing', bg: 'mint' }, phone: '+819012345678', phoneMasked: '090-****-5678', revoked: false, savedBy: [] } }
      ]
    });
    rooms.push({
      roomId: 'rm_bkk', type: 'group', name: 'Bangkok Trip 🌴', owner: 'me', members: ['me', 'u_yuki', 'u_somchai'], state: 'accepted', requestFor: null, seq: 5,
      createdAt: now - 86400000 * 2, updatedAt: now - 60000 * 7, lastAt: now - 60000 * 7,
      lastMessage: { from: 'u_somchai', type: 'text', preview: '내일 수상시장 8시 어때요?', at: now - 60000 * 7, seq: 5 },
      prefs: { me: { state: 'active', mute: false, lastReadSeq: 3, joinedAt: now - 86400000 * 2 }, u_yuki: { state: 'active', mute: false, lastReadSeq: 5, joinedAt: now - 86400000 * 2 }, u_somchai: { state: 'active', mute: false, lastReadSeq: 5, joinedAt: now - 86400000 * 2 } },
      messages: [
        { id: 'm_g1', seq: 1, from: 'me', type: 'text', text: '방콕 여행 일정 공유해요!', at: now - 60000 * 120 },
        { id: 'm_g2', seq: 2, from: 'u_yuki', type: 'text', text: '좋아요! 왓아룬 야경 꼭 가요', at: now - 60000 * 100 },
        { id: 'm_g3', seq: 3, from: 'me', type: 'text', text: '수상시장은 아침이 좋대요', at: now - 60000 * 60 },
        { id: 'm_g4', seq: 4, from: 'u_somchai', type: 'text', text: '차이나타운 맛집도 추천할게요', at: now - 60000 * 12 },
        { id: 'm_g5', seq: 5, from: 'u_somchai', type: 'text', text: '내일 수상시장 8시 어때요?', at: now - 60000 * 7 }
      ]
    });
    rooms.push({
      roomId: 'rm_daegu', type: 'group', name: 'Daegu Foodies 🍜', owner: 'u_minji', members: ['me', 'u_minji', 'u_lin'], state: 'accepted', requestFor: null, seq: 7,
      createdAt: now - 86400000 * 9, updatedAt: now - 60000 * 50, lastAt: now - 60000 * 50,
      lastMessage: { from: 'u_minji', type: 'text', preview: '그 식당 웨이팅 있대요!', at: now - 60000 * 50, seq: 7 },
      prefs: { me: { state: 'left', mute: true, lastReadSeq: 4, joinedAt: now - 86400000 * 9, leftAt: now - 60000 * 55 }, u_minji: { state: 'active', mute: false, lastReadSeq: 7, joinedAt: now - 86400000 * 9 }, u_lin: { state: 'active', mute: false, lastReadSeq: 7, joinedAt: now - 86400000 * 9 } },
      messages: [
        { id: 'm_d1', seq: 1, from: 'me', type: 'text', text: '대구 맛집 공유해요', at: now - 60000 * 300 },
        { id: 'm_d2', seq: 2, from: 'u_minji', type: 'text', text: '동성로 떡볶이집 강추', at: now - 60000 * 280 },
        { id: 'm_d3', seq: 3, from: 'u_lin', type: 'text', text: '저도 가보고 싶어요', at: now - 60000 * 260 },
        { id: 'm_d4', seq: 4, from: 'me', type: 'text', text: '주말에 가요!', at: now - 60000 * 240 },
        { id: 'm_d5', seq: 5, from: 'u_minji', type: 'text', text: '토요일 7시 어때요?', at: now - 60000 * 70 },
        { id: 'm_d6', seq: 6, from: 'u_minji', type: 'text', text: '예약은 제가 할게요', at: now - 60000 * 60 },
        { id: 'm_d7', seq: 7, from: 'u_minji', type: 'text', text: '그 식당 웨이팅 있대요!', at: now - 60000 * 50 }
      ]
    });
    rooms.push({
      roomId: 'dm_me_u_alex', type: 'dm', name: '', owner: '', members: ['me', 'u_alex'], state: 'request', requestFor: 'me', seq: 1,
      createdAt: now - 60000 * 40, updatedAt: now - 60000 * 35, lastAt: now - 60000 * 35,
      lastMessage: { from: 'u_alex', type: 'text', preview: '안녕하세요! 번역기 앱에서 보고 왔어요 👋', at: now - 60000 * 35, seq: 1 },
      prefs: { me: { state: 'active', mute: false, lastReadSeq: 0, joinedAt: now - 60000 * 40 }, u_alex: { state: 'active', mute: false, lastReadSeq: 1, joinedAt: now - 60000 * 40 } },
      messages: [
        { id: 'm_a1', seq: 1, from: 'u_alex', type: 'text', text: '안녕하세요! 번역기 앱에서 보고 왔어요 👋', at: now - 60000 * 35 }
      ]
    });
    rooms.push({
      roomId: 'dm_me_u_nok', type: 'dm', name: '', owner: '', members: ['me', 'u_nok'], state: 'request', requestFor: 'me', seq: 2,
      createdAt: now - 60000 * 20, updatedAt: now - 60000 * 16, lastAt: now - 60000 * 16,
      lastMessage: { from: 'u_nok', type: 'text', preview: '파타야 추천 숙소 알려줄 수 있어요?', at: now - 60000 * 16, seq: 2 },
      prefs: { me: { state: 'active', mute: false, lastReadSeq: 0, joinedAt: now - 60000 * 20 }, u_nok: { state: 'active', mute: false, lastReadSeq: 2, joinedAt: now - 60000 * 20 } },
      messages: [
        { id: 'm_n1', seq: 1, from: 'u_nok', type: 'text', text: '안녕하세요! 3월에 파타야 가요?', at: now - 60000 * 19 },
        { id: 'm_n2', seq: 2, from: 'u_nok', type: 'text', text: '파타야 추천 숙소 알려줄 수 있어요?', at: now - 60000 * 16 }
      ]
    });
    return {
      v: 1, me: me, profiles: profiles,
      friendships: { u_yuki: { since: now - 86400000 * 12 }, u_minji: { since: now - 86400000 * 5 } },
      incoming: { u_carlos: { at: now - 3600000 * 5 } },
      outgoing: {}, declined: {}, blocked: [],
      rooms: rooms
    };
  }
  function seedMock() {
    return {
      v: 1,
      me: {
        userId: 'me', nickname: '준', country: 'KR', city: 'Daegu', lang: 'ko', discoverable: true,
        avatar: { type: 'character', character: 'coffee', bg: 'latte', bgHex: '#F6DCC8' },
        phone: '+821066329978', phoneMasked: '010-****-9978'
      },
      profiles: {}, friendships: {}, incoming: {}, outgoing: {}, declined: {}, blocked: [], rooms: []
    };
  }

  var mockStore = null;
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function mockLoad() {
    if (mockStore) return mockStore;
    var raw = null;
    try { raw = lsGet(LS_MOCK); } catch (e) { raw = null; }
    if (raw) {
      try { var j = JSON.parse(raw); if (j && j.v === 1 && j.me && j.rooms) { mockStore = j; return mockStore; } } catch (e2) { /* reseed */ }
    }
    mockStore = seedMock();
    mockPersist();
    return mockStore;
  }
  function mockPersist() {
    if (!mockStore) return;
    try { lsSet(LS_MOCK, JSON.stringify(mockStore)); } catch (e) { /* quota */ }
  }
  function mockReset() {
    mockStore = seedMock();
    if (state.mockFiles) { for (var k in state.mockFiles) delete state.mockFiles[k]; }
    state.previews = {};
    mockPersist();
  }
  function mProf(uid) { var s = mockLoad(); if (uid === 'me') return s.me; return s.profiles[uid] || { userId: uid, nickname: '?', country: '', avatar: null }; }
  function mRoom(rid) { var s = mockLoad(); for (var i = 0; i < s.rooms.length; i++) if (s.rooms[i].roomId === rid) return s.rooms[i]; return null; }
  function mPref(room, uid) { if (!room.prefs) room.prefs = {}; if (!room.prefs[uid]) room.prefs[uid] = { state: 'active', mute: false, lastReadSeq: 0, joinedAt: nowMs() }; return room.prefs[uid]; }
  function mUnread(room, uid) {
    var p = mPref(room, uid); var n = 0; var ms = room.messages || [];
    for (var i = 0; i < ms.length; i++) if (ms[i].seq > p.lastReadSeq && ms[i].from !== uid) n++;
    return n;
  }
  function mPreview(msg) {
    if (!msg) return '';
    if (msg.type === 'contact_card') return '📇 ' + ((msg.contactCard && msg.contactCard.displayName) || 'Yuki');
    if (msg.type === 'location') return '📍 ' + ((msg.location && msg.location.name) || '위치');
    if (msg.type === 'image') return '📷 사진';
    if (msg.type === 'file') return '📎 ' + ((msg.attach && msg.attach.name) || '파일');
    return String(msg.text || '').slice(0, 60);
  }
  function mSummary(room, viewer) {
    var p = mPref(room, viewer); var unread = mUnread(room, viewer);
    var left = p.state === 'left';
    var peer = null, avatar = null, title = room.name || '';
    if (room.type === 'dm') {
      var pid = null; for (var i = 0; i < room.members.length; i++) if (room.members[i] !== viewer) pid = room.members[i];
      var pp = mProf(pid); title = pp.nickname || '?'; peer = mockPub(pp); avatar = peer.avatar;
    }
    var muted = !!p.mute || left;
    var notify = !left && !muted && room.state !== 'request';
    return {
      roomId: room.roomId, type: room.type, name: title, owner: room.owner || '', state: room.state || 'accepted',
      requestFor: room.state === 'request' ? room.requestFor : null,
      outgoingRequest: room.state === 'request' && room.requestFor !== viewer,
      peer: peer, avatar: avatar, memberCount: room.members.length,
      left: left, muted: !!p.mute, notify: notify, unread: unread, newCount: left ? unread : 0,
      lastMessage: room.lastMessage || null, lastAt: room.lastAt || room.createdAt || 0, seq: room.seq || 0, createdAt: room.createdAt || 0
    };
  }
  function mHydrate(room, msg, viewer) {
    var s = mockLoad();
    var fp = mProf(msg.from);
    var out = { id: msg.id, roomId: room.roomId, from: msg.from, type: msg.type, text: msg.text || '', at: msg.at, seq: msg.seq, fromName: fp.nickname || '', fromAvatar: fp.avatar || null };
    if (msg.attach) out.attach = msg.attach;
    if (msg.location) out.location = msg.location;
    if (msg.type === 'contact_card') {
      var c = msg.contactCard || {};
      var cc = { displayName: c.displayName || '', avatar: c.avatar || null, phoneMasked: c.phoneMasked || '', revoked: !!c.revoked, saved: (c.savedBy || []).indexOf(viewer) >= 0, mine: msg.from === viewer };
      if (viewer !== msg.from && !c.revoked && s.blocked.indexOf(msg.from) < 0) cc.phone = c.phone;
      out.contactCard = cc;
    }
    return out;
  }
  function mBlocks(uid) { var s = mockLoad(); return s.blocked.indexOf(uid) >= 0; }

  var mockApi = {
    name: 'mock',
    async getProfile() {
      var s = mockLoad();
      var me = s.me;
      return {
        ok: true,
        profile: { userId: me.userId, nickname: me.nickname, country: me.country || '', city: me.city || '', lang: me.lang || '', discoverable: me.discoverable !== false, avatar: me.avatar, updatedAt: 0, phoneVerified: true },
        card: mockPub(me)
      };
    },
    async updateProfile(patch) {
      var s = mockLoad();
      if (patch.nickname !== undefined) s.me.nickname = String(patch.nickname).trim().slice(0, 24) || s.me.nickname;
      if (patch.country !== undefined) s.me.country = normCountryCode(patch.country) || 'KR';
      if (patch.city !== undefined) s.me.city = String(patch.city).trim().slice(0, 40);
      if (patch.discoverable !== undefined) s.me.discoverable = !!patch.discoverable;
      /* v370: 프로필 사진 — photoFileId 또는 avatar{type:'photo',fileId} */
      if (patch.photoFileId) s.me.avatar = { type: 'photo', fileId: String(patch.photoFileId) };
      else if (patch.avatar && patch.avatar.type === 'photo' && patch.avatar.fileId) s.me.avatar = { type: 'photo', fileId: String(patch.avatar.fileId) };
      else if (patch.avatar !== undefined && patch.avatar) s.me.avatar = patch.avatar;
      mockPersist();
      return { ok: true, profile: { userId: 'me', nickname: s.me.nickname, country: s.me.country, city: s.me.city, lang: s.me.lang, discoverable: s.me.discoverable, avatar: s.me.avatar }, card: mockPub(s.me) };
    },
    async getFriends() {
      var s = mockLoad(); var out = [];
      for (var uid in s.friendships) if (s.profiles[uid] && !mBlocks(uid)) out.push(Object.assign(mockPub(s.profiles[uid]), { since: s.friendships[uid].since || 0 }));
      return { ok: true, items: out };
    },
    async getFriendRequests() {
      var s = mockLoad(); var out = [];
      for (var uid in s.incoming) if (s.profiles[uid]) out.push({ userId: uid, profile: mockPub(s.profiles[uid]), at: s.incoming[uid].at || 0 });
      out.sort(function (a, b) { return b.at - a.at; });
      return { ok: true, items: out };
    },
    async getRecommended() {
      var s = mockLoad(); var out = [];
      var myFriends = s.friendships, blocked = s.blocked;
      for (var uid in s.profiles) {
        if (uid === 'me') continue;
        if (myFriends[uid] || blocked.indexOf(uid) >= 0) continue;
        if (s.incoming[uid] || s.outgoing[uid] || s.declined[uid]) continue;
        if (s.profiles[uid].discoverable === false) continue;
        out.push(mockPub(s.profiles[uid]));
      }
      return { ok: true, items: out };
    },
    async requestFriend(uid) {
      var s = mockLoad();
      if (s.friendships[uid]) return { ok: false, error: 'conflict', detail: 'already_friends' };
      if (s.declined[uid]) return { ok: false, error: 'conflict', detail: 'declined_before' };
      s.outgoing[uid] = { at: nowMs() };
      mockPersist();
      return { ok: true, state: 'pending' };
    },
    async acceptFriend(uid) {
      var s = mockLoad();
      delete s.incoming[uid];
      s.friendships[uid] = { since: nowMs() };
      mockPersist();
      return { ok: true, state: 'accepted', friend: mockPub(s.profiles[uid]) };
    },
    async declineFriend(uid) {
      var s = mockLoad();
      delete s.incoming[uid]; s.declined[uid] = { at: nowMs() };
      mockPersist();
      return { ok: true, state: 'declined' };
    },
    async getRooms() {
      var s = mockLoad(); var items = []; var requests = 0, unreadTotal = 0;
      for (var i = 0; i < s.rooms.length; i++) {
        var room = s.rooms[i]; var sum = mSummary(room, 'me');
        if (room.type === 'dm') { var pid = null; for (var k = 0; k < room.members.length; k++) if (room.members[k] !== 'me') pid = room.members[k]; if (pid && mBlocks(pid)) continue; }
        if (sum.state === 'request' && sum.requestFor === 'me') requests++;
        if (sum.state === 'accepted' && !sum.left) unreadTotal += sum.unread;
        items.push(sum);
      }
      items.sort(function (a, b) { return b.lastAt - a.lastAt; });
      return { ok: true, items: items, counts: { requests: requests, unread: unreadTotal, rooms: items.length } };
    },
    async createDm(peerId) {
      var s = mockLoad();
      if (mBlocks(peerId)) return { ok: false, error: 'blocked' };
      var rid = 'dm_' + ['me', peerId].sort().join('_');
      var room = mRoom(rid);
      if (!room) {
        var friends = !!s.friendships[peerId];
        var prefs = { me: { state: 'active', mute: false, lastReadSeq: 0, joinedAt: nowMs() } };
        prefs[peerId] = { state: 'active', mute: false, lastReadSeq: 0, joinedAt: nowMs() };
        room = {
          roomId: rid, type: 'dm', name: '', owner: '', members: ['me', peerId], state: friends ? 'accepted' : 'request', requestFor: friends ? null : peerId,
          seq: 0, createdAt: nowMs(), updatedAt: nowMs(), lastAt: nowMs(), lastMessage: null, messages: [],
          prefs: prefs
        };
        s.rooms.push(room);
      } else {
        var p = mPref(room, 'me'); if (p.state === 'left') { p.state = 'active'; p.mute = false; p.lastReadSeq = room.seq; }
      }
      mockPersist();
      return { ok: true, room: mSummary(room, 'me') };
    },
    async getMessages(roomId) {
      var room = mRoom(roomId);
      if (!room) return { ok: false, error: 'not_found' };
      var out = [];
      for (var i = 0; i < room.messages.length; i++) out.push(mHydrate(room, room.messages[i], 'me'));
      return { ok: true, room: mSummary(room, 'me'), items: out, seq: room.seq };
    },
    async getMessagesSince(roomId, since) {
      var room = mRoom(roomId);
      if (!room) return { ok: false, error: 'not_found' };
      var s0 = Number(since) || 0, out = [];
      for (var i = 0; i < room.messages.length; i++) {
        var m0 = room.messages[i];
        if ((Number(m0.seq) || 0) > s0) { out.push(mHydrate(room, m0, 'me')); if (out.length >= 50) break; }
      }
      return { ok: true, room: mSummary(room, 'me'), items: out, seq: room.seq };
    },
    async sendMessage(roomId, payload) {
      var s = mockLoad();
      var room = mRoom(roomId); if (!room) return { ok: false, error: 'not_found' };
      var pref = mPref(room, 'me'); if (pref.state === 'left') return { ok: false, error: 'conflict', detail: 'left' };
      if (room.type === 'dm') { var pid = null; for (var i = 0; i < room.members.length; i++) if (room.members[i] !== 'me') pid = room.members[i]; if (pid && mBlocks(pid)) return { ok: false, error: 'blocked' }; }
      var type = payload.type || 'text';
      var text = String(payload.text || '').trim().slice(0, 1000);
      if (type === 'text' && !text) return { ok: false, error: 'bad_fields', field: 'text' };
      if (payload.clientId) {
        for (var c = room.messages.length - 1; c >= 0 && c >= room.messages.length - 20; c--) {
          if (room.messages[c].from === 'me' && room.messages[c].clientId === payload.clientId) {
            return { ok: true, duplicate: true, message: mHydrate(room, room.messages[c], 'me'), notify: false, push: 'none', roomState: room.state, seq: room.messages[c].seq };
          }
        }
      }
      var promoted = false;
      if (room.type === 'dm' && room.state === 'request' && room.requestFor === 'me') { room.state = 'accepted'; room.requestFor = null; promoted = true; }
      var msg = { id: 'm_' + Math.random().toString(16).slice(2, 10), roomId: roomId, from: 'me', type: type, text: text, at: nowMs(), seq: (room.seq || 0) + 1, clientId: payload.clientId || '' };
      if (type === 'image' || type === 'file') {
        var f = state.mockFiles && state.mockFiles[payload.fileId];
        if (!f) return { ok: false, error: 'not_found' };
        msg.attach = { fileId: f.meta.id, name: f.meta.name, mime: f.meta.mime, size: f.meta.size, kind: f.meta.kind };
      }
      if (type === 'contact_card') {
        msg.contactCard = { displayName: s.me.nickname, avatar: s.me.avatar, phone: s.me.phone, phoneMasked: s.me.phoneMasked, revoked: false, savedBy: [] };
      }
      /* v364 📍 위치 카드 — localStorage(mock) 메시지 모델에 type:'location' 지원 */
      if (type === 'location') {
        var lc = payload.location || {};
        var la = Number(lc.lat), ln = Number(lc.lng != null ? lc.lng : lc.lon);
        if (!isFinite(la) || !isFinite(ln)) return { ok: false, error: 'bad_fields', field: 'location' };
        msg.location = {
          lat: la, lng: ln,
          name: String(lc.name || '').slice(0, 120), addr: String(lc.addr || '').slice(0, 200),
          live: !!lc.live, until: Number(lc.until || 0), at: Number(lc.at || msg.at)
        };
      }
      room.seq = msg.seq;
      room.messages.push(msg);
      room.lastMessage = { from: 'me', type: msg.type, preview: mPreview(msg), at: msg.at, seq: msg.seq };
      room.lastAt = msg.at; room.updatedAt = msg.at;
      pref.lastReadSeq = msg.seq;
      mockPersist();
      var notify = room.state !== 'request';
      return { ok: true, message: mHydrate(room, msg, 'me'), notify: notify, push: room.state === 'request' ? 'suppressed' : 'skipped', roomState: room.state, promoted: promoted, seq: msg.seq };
    },
    async readRoom(roomId) {
      var room = mRoom(roomId); if (!room) return { ok: false, error: 'not_found' };
      var p = mPref(room, 'me'); p.lastReadSeq = room.seq || 0; mockPersist();
      return { ok: true, roomId: roomId, lastReadSeq: p.lastReadSeq, unread: 0 };
    },
    async muteRoom(roomId, mute) {
      var room = mRoom(roomId); if (!room) return { ok: false, error: 'not_found' };
      var p = mPref(room, 'me'); if (p.state === 'left') return { ok: false, error: 'conflict', detail: 'left' };
      p.mute = !!mute; mockPersist();
      return { ok: true, roomId: roomId, muted: p.mute, notify: p.state === 'active' && !p.mute && room.state !== 'request' };
    },
    async acceptRoom(roomId) {
      var room = mRoom(roomId); if (!room) return { ok: false, error: 'not_found' };
      if (room.state !== 'request') return { ok: true, roomId: roomId, state: room.state, already: true };
      room.state = 'accepted'; room.requestFor = null;
      var p = mPref(room, 'me'); p.lastReadSeq = room.seq || 0;
      mockPersist();
      return { ok: true, roomId: roomId, state: 'accepted' };
    },
    async joinRoom(roomId) {
      var room = mRoom(roomId); if (!room) return { ok: false, error: 'not_found' };
      var p = mPref(room, 'me'); p.state = 'active'; p.mute = false; p.lastReadSeq = room.seq || 0;
      mockPersist();
      return { ok: true, roomId: roomId, left: false, unread: 0, room: mSummary(room, 'me') };
    },
    async leaveRoom(roomId, hard) {
      var room = mRoom(roomId); if (!room) return { ok: false, error: 'not_found' };
      if (hard) { mockLoad().rooms = mockLoad().rooms.filter(function (r) { return r.roomId !== roomId; }); mockPersist(); return { ok: true, roomId: roomId, left: true, hard: true }; }
      var p = mPref(room, 'me'); p.state = 'left'; p.mute = true; p.lastReadSeq = room.seq || 0;
      mockPersist();
      return { ok: true, roomId: roomId, left: true, hard: false };
    },
    async sendContactCard(uid) {
      var r = await mockApi.createDm(uid);
      if (!r.ok) return r;
      var res = await mockApi.sendMessage(r.room.roomId, { type: 'contact_card', text: '' });
      if (res.ok) { res.roomId = r.room.roomId; res.noteId = res.message.id; res.phoneAttached = true; }
      return res;
    },
    async revokeCard(noteId) {
      var s = mockLoad();
      for (var i = 0; i < s.rooms.length; i++) {
        var ms = s.rooms[i].messages || [];
        for (var k = 0; k < ms.length; k++) if (ms[k].id === noteId) { if (ms[k].contactCard) ms[k].contactCard.revoked = true; mockPersist(); return { ok: true, noteId: noteId, revoked: true }; }
      }
      return { ok: false, error: 'not_found' };
    },
    async saveCard(noteId) {
      var s = mockLoad();
      for (var i = 0; i < s.rooms.length; i++) {
        var ms = s.rooms[i].messages || [];
        for (var k = 0; k < ms.length; k++) if (ms[k].id === noteId) {
          if (!ms[k].contactCard) ms[k].contactCard = {};
          if (!ms[k].contactCard.savedBy) ms[k].contactCard.savedBy = [];
          if (ms[k].contactCard.savedBy.indexOf('me') < 0) ms[k].contactCard.savedBy.push('me');
          mockPersist(); return { ok: true, noteId: noteId, saved: true };
        }
      }
      return { ok: false, error: 'not_found' };
    },
    async report(payload) {
      return { ok: true, reportId: 'rp_demo' + Math.floor(Math.random() * 100000), targetType: payload.targetType || 'user', count: 1, autoFlagged: false };
    },
    async blockUser(uid) {
      var s = mockLoad();
      if (s.blocked.indexOf(uid) < 0) s.blocked.push(uid);
      mockPersist();
      return { ok: true, userId: uid, blocked: true };
    },
    async unblockUser(uid) {
      var s = mockLoad(); s.blocked = s.blocked.filter(function (x) { return x !== uid; }); mockPersist();
      return { ok: true, userId: uid, blocked: false };
    },
    /* v379 P0: 친구 삭제(목) — 양방향 삭제 규칙을 목에서도 동일하게 */
    async removeFriend(uid) {
      var s = mockLoad(); if (s.friendships && s.friendships[uid]) { delete s.friendships[uid]; mockPersist(); }
      return { ok: true, userId: uid, removed: true };
    },
    async uploadFile(f) {
      if (!state.mockFiles) state.mockFiles = {};
      var dataUrl = f.dataUrl || '';
      var kind = (f.kind === 'image' || /^image\//.test(f.mime || '')) ? 'image' : 'file';
      if (kind === 'image' && f.size > 5 * 1024 * 1024) return { ok: false, error: 'file_too_large', kind: 'image' };
      if (kind !== 'image' && f.size > 10 * 1024 * 1024) return { ok: false, error: 'file_too_large', kind: 'file' };
      var id = 'fl_' + Math.random().toString(16).slice(2, 14);
      var meta = { id: id, name: f.name || 'file', mime: f.mime || (kind === 'image' ? 'image/png' : 'application/octet-stream'), size: f.size || 0, kind: kind, storage: 'kv' };
      state.mockFiles[id] = { meta: meta, dataUrl: dataUrl };
      if (kind === 'image') state.previews[id] = dataUrl;
      return { ok: true, file: meta, storage: 'kv' };
    },
    async getFilePreview(fileId) {
      if (state.previews[fileId]) return state.previews[fileId];
      if (state.mockFiles && state.mockFiles[fileId]) return state.mockFiles[fileId].dataUrl || '';
      return '';
    }
  };

  /* ------------------------------------------------------------------ *
   *  REAL 어댑터 — window.JB_CH3_API_BASE 가 있으면 /ch3/* fetch
   * ------------------------------------------------------------------ */
  function apiBase() {
    var b = '';
    try { b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); } catch (e) { b = ''; }
    return b;
  }
  function apiToken() {
    var tk = '';
    try { tk = window.JB_CH3_SESSION || localStorage.getItem(LS_SESSION) || localStorage.getItem('jb_ch3_session_v1') || ''; } catch (e) { tk = ''; }
    return tk;
  }
  async function apiFetch(path, opts) {
    opts = opts || {};
    var headers = { 'Content-Type': 'application/json' };
    var tk = apiToken();
    if (tk) headers['Authorization'] = 'Bearer ' + tk;
    var appTk = '';
    try { appTk = window.JB_APP_TOKEN || ''; } catch (e) { appTk = ''; }
    if (appTk) headers['X-JB-App-Token'] = appTk;
    var res = null;
    try {
      res = await fetch(apiBase() + path, { method: opts.method || 'GET', headers: headers, body: opts.body === undefined ? undefined : JSON.stringify(opts.body) });
    } catch (e) { var ne = new Error('network'); ne.code = 'network'; throw ne; }
    var j = null;
    try { j = await res.json(); } catch (e2) { j = null; }
    if (!res.ok || !j || j.ok === false) {
      var er = new Error((j && j.error) || ('http_' + res.status));
      er.code = j && j.error; er.detail = j && j.detail; er.status = res.status; er.payload = j;
      throw er;
    }
    return j;
  }

  var realApi = {
    name: 'real',
    async getProfile() { return await apiFetch('/profile'); },
    async updateProfile(patch) { return await apiFetch('/profile', { method: 'POST', body: patch }); },
    async getFriends() { return await apiFetch('/friends?kind=app'); },
    async getFriendRequests() { return await apiFetch('/friends/requests'); },
    async getRecommended() { return await apiFetch('/friends/recommended?limit=20'); },
    async requestFriend(uid) { return await apiFetch('/friends/request', { method: 'POST', body: { userId: uid } }); },
    async acceptFriend(uid) { return await apiFetch('/friends/accept', { method: 'POST', body: { userId: uid } }); },
    async declineFriend(uid) { return await apiFetch('/friends/decline', { method: 'POST', body: { userId: uid } }); },
    async getRooms() { return await apiFetch('/rooms'); },
    async createDm(peerId) { return await apiFetch('/rooms', { method: 'POST', body: { type: 'dm', userId: peerId } }); },
    async createGroup(name, memberIds) { return await apiFetch('/rooms', { method: 'POST', body: { type: 'group', name: String(name || ''), memberIds: (memberIds || []).slice(0, 50) } }); },
    async getMessages(roomId) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/messages?limit=100'); },
    async getMessagesSince(roomId, since) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/messages?since=' + encodeURIComponent(Number(since) || 0) + '&limit=50'); },
    async sendMessage(roomId, payload) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/messages', { method: 'POST', body: payload }); },
    async readRoom(roomId) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/read', { method: 'POST', body: {} }); },
    async muteRoom(roomId, mute) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/mute', { method: 'POST', body: { mute: !!mute } }); },
    async acceptRoom(roomId) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/accept', { method: 'POST', body: {} }); },
    async joinRoom(roomId) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/join', { method: 'POST', body: {} }); },
    async leaveRoom(roomId, hard) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + (hard ? '/exit' : '/leave'), { method: 'POST', body: {} }); },
    async sendContactCard(uid) { return await apiFetch('/contacts/send', { method: 'POST', body: { toUserId: uid } }); },
    async revokeCard(noteId) { return await apiFetch('/contacts/' + encodeURIComponent(noteId) + '/revoke', { method: 'POST', body: {} }); },
    async saveCard(noteId) { return await apiFetch('/contacts/' + encodeURIComponent(noteId) + '/save', { method: 'POST', body: {} }); },
    async report(payload) { return await apiFetch('/report', { method: 'POST', body: payload }); },
    async blockUser(uid) { return await apiFetch('/block', { method: 'POST', body: { userId: uid } }); },
    async unblockUser(uid) { return await apiFetch('/block/' + encodeURIComponent(uid), { method: 'DELETE' }); },
    /* v379 P0: 친구 삭제 — 워커 계약 DELETE /ch3/friends/:uid → { ok:true } (양방향 삭제) */
    async removeFriend(uid) { return await apiFetch('/friends/' + encodeURIComponent(uid), { method: 'DELETE' }); },
    async uploadFile(f) {
      var data = String(f.dataUrl || '');
      var m = /^data:([^;,]+)?;base64,(.*)$/.exec(data);
      var body = { name: f.name || 'file', mime: (m && m[1]) || f.mime || 'application/octet-stream', data: m ? m[2] : data };
      return await apiFetch('/files', { method: 'POST', body: body });
    },
    async getFilePreview(fileId) {
      var j = await apiFetch('/files/' + encodeURIComponent(fileId));
      return 'data:' + ((j.file && j.file.mime) || 'image/png') + ';base64,' + (j.data || '');
    }
  };

  /* v365 (#18): API 베이스가 있어도 BeeChat 세션이 있을 때만 실제 워커로 — 로그인 전에는 기존 목(mock) 유지 */
  function api() { return (apiBase() && apiToken()) ? realApi : mockApi; }
  function isMock() { return !(apiBase() && apiToken()); }
  /* v379 P0: 친구 삭제 서버 호출 — v366-beechat-clean delFriend 가 쓴다.
     · 목(오프라인) 모드: { ok:true, mock:true } (로컬 정리는 호출한 쪽)
     · 실서버: DELETE /ch3/friends/<uid> Bearer + X-JB-App-Token
         - 200/204/ok → { ok:true, status }
         - 404/405 → { ok:false, status, error:'not_deployed' } (워커 패치 전 — 정직하게 안내)
         - 그 밖 → { ok:false, status, error } */
  function deleteFriendOnServer(uid) {
    uid = String(uid || '');
    if (!uid) return Promise.resolve({ ok: false, status: 0, error: 'bad_uid' });
    if (isMock()) return Promise.resolve(mockApi.removeFriend(uid)).then(function () { return { ok: true, mock: true, status: 200 }; });
    var headers = { 'Content-Type': 'application/json' };
    var tk = apiToken(); if (tk) headers['Authorization'] = 'Bearer ' + tk;
    var appTk = ''; try { appTk = window.JB_APP_TOKEN || ''; } catch (eTk) { }
    if (appTk) headers['X-JB-App-Token'] = appTk;
    return fetch(apiBase() + '/friends/' + encodeURIComponent(uid), { method: 'DELETE', headers: headers }).then(function (res) {
      var st = (res && res.status) || 0;
      if (st === 404 || st === 405) return { ok: false, status: st, error: 'not_deployed' };
      if (st >= 200 && st < 300) return { ok: true, status: st };   /* 200/204 모두 성공 (204는 본문 없음) */
      return res.json().then(
        function (j) { return { ok: false, status: st, error: (j && j.error) || ('http_' + st), detail: (j && j.detail) || '' }; },
        function () { return { ok: false, status: st, error: 'http_' + st }; }
      );
    }, function () { return { ok: false, status: 0, error: 'network' }; });
  }


  /* v345 🤝 단체방 탭 — v318-stereo-tier.js:142 개방 스위치(JB_CHAT_OPEN_BETA)를 그대로 존중한다.
     v348 등급 정책: true(초기) = 전원 무료 오픈 + 👑 PRO (오픈 무료) 배지 · false = PRO·프리미엄만 개방(무료 진입 차단 + 토스트) */
  function chatOpenBeta() {
    try { if (window.v318 && typeof window.v318.chatMeetOpen === 'function') return !!window.v318.chatMeetOpen(); } catch (e0) {}
    try { if (window.JB_CHAT_OPEN_BETA === undefined) return true; return window.JB_CHAT_OPEN_BETA === true; } catch (e1) { return true; }
  }
  function chatMeetAllowed() {
    try { if (window.v318 && typeof window.v318.chatMeetAllowed === 'function') return !!window.v318.chatMeetAllowed(); } catch (e0) {}
    if (chatOpenBeta()) return true;
    var tr = '';
    try { tr = (typeof window.jbGetTier === 'function') ? String(window.jbGetTier() || '') : ''; } catch (e1) {}
    if (!tr) { try { tr = String(localStorage.getItem('jb318_tier') || '').toLowerCase(); } catch (e2) {} }
    return tr === 'pro' || tr === 'premium';
  }

  /* ------------------------------------------------------------------ *
   *  데이터 로딩
   * ------------------------------------------------------------------ */
  function errMsg(e) {
    if (!e) return t('toastError');
    if (e.code === 'blocked') return T.block ? T.block.ko : 'blocked';
    if (e.code === 'rate_limited') return e.detail === 'upload_quota' ? t('uploadFail') : t('toastError');
    if (e.code === 'file_too_large') return e.payload && e.payload.kind === 'image' ? t('photoTooBig') : t('fileTooBig');
    return t('toastError');
  }

  /* v372 ⚡ 전환 속도 — 로컬 캐시로 0ms 선표시 후 백그라운드 갱신 */
  var LS_CACHE = 'jb372_ch3_cache_v1', LS_ROOMCACHE = 'jb372_ch3_roomcache_v1';
  var ROOM_CACHE = {};
  function saveCache(){
    try{
      if (isMock()) return;
      var o = { at: Date.now(), profile: state.profile, rooms: state.rooms, counts: state.counts, friends: state.friends, requests: state.requests };
      var js = JSON.stringify(o);
      if (js.length < 120000) localStorage.setItem(LS_CACHE, js);
    }catch(e){}
  }
  function hydrateFromCache(){
    try{
      if (isMock()) return !!(state.rooms && state.rooms.length);
      if (state.__v372Hyd === true) return !!(state.rooms && state.rooms.length) || !!state.profile;
      state.__v372Hyd = true;
      var o = JSON.parse(localStorage.getItem(LS_CACHE) || 'null');
      if (!o || typeof o !== 'object') return !!(state.rooms && state.rooms.length) || !!state.profile;
      if (!state.profile && o.profile) state.profile = o.profile;
      if (!(state.rooms && state.rooms.length) && Array.isArray(o.rooms)) state.rooms = o.rooms;
      if (!state.counts && o.counts) state.counts = o.counts;
      if (!(state.friends && state.friends.length) && Array.isArray(o.friends)) state.friends = o.friends;
      if (!(state.requests && state.requests.length) && Array.isArray(o.requests)) state.requests = o.requests;
      return !!(state.rooms && state.rooms.length) || !!state.profile;
    }catch(e){ return !!(state.rooms && state.rooms.length) || !!state.profile; }
  }
  function saveRoomCache(rid, room, items){
    try{
      if (isMock() || !rid || !room) return;
      var it = (items || []).slice(-60);
      ROOM_CACHE[rid] = { at: Date.now(), rid: rid, room: room, items: it };
      try{ localStorage.setItem(LS_ROOMCACHE, JSON.stringify({ at: Date.now(), rid: rid, room: room, items: it.slice(-40) })); }catch(e1){}
    }catch(e){}
  }
  function roomCacheOf(rid){
    try{
      if (!rid) return null;
      if (ROOM_CACHE[rid]) return ROOM_CACHE[rid];
      var o = JSON.parse(localStorage.getItem(LS_ROOMCACHE) || 'null');
      if (o && o.rid === rid && o.room){ ROOM_CACHE[rid] = o; return o; }
    }catch(e){}
    return null;
  }

  async function loadAll() {
    var a = api();
    state.loading = true;
    try {
      var res = await Promise.all([a.getProfile(), a.getFriends(), a.getFriendRequests(), a.getRecommended(), a.getRooms()]);
      var p = res[0];
      state.profile = p.profile;
      state.profileCache[p.profile.userId] = p.card || mockPub(p.profile);
      /* v370: 서버 프로필 country 가 비어 있으면 KR(🇰🇷) 기본값으로 채워 저장·표시 (내 줄·친구 목록·명함) */
      if (state.profile && !normCountryCode(state.profile.country)) {
        state.profile.country = 'KR';
        if (state.profileCache[state.profile.userId]) state.profileCache[state.profile.userId].country = 'KR';
        try {
          var pres = await a.updateProfile({ country: 'KR' });
          if (pres && pres.ok && pres.profile) {
            var prevAv = state.profile.avatar;
            state.profile = pres.profile;
            if (!normCountryCode(state.profile.country)) state.profile.country = 'KR';
            if (!state.profile.avatar && prevAv) state.profile.avatar = prevAv;
            state.profileCache[state.profile.userId] = pres.card || mockPub(state.profile);
            if (state.profileCache[state.profile.userId] && !normCountryCode(state.profileCache[state.profile.userId].country)) state.profileCache[state.profile.userId].country = 'KR';
          }
        } catch (eCty) { /* 저장 실패해도 화면 표시는 KR 기본값 유지 */ }
      }
      state.friends = (res[1] && res[1].items) || [];
      state.requests = (res[2] && res[2].items) || [];
      state.recommended = (res[3] && res[3].items) || [];
      state.rooms = (res[4] && res[4].items) || [];
      state.counts = (res[4] && res[4].counts) || { requests: 0, unread: 0 };
      for (var i = 0; i < state.recommended.length; i++) state.profileCache[state.recommended[i].userId] = state.recommended[i];
      for (var j = 0; j < state.friends.length; j++) state.profileCache[state.friends[j].userId] = state.friends[j];
    } catch (e) {
      toast(errMsg(e));
    }
    state.loading = false;
    try { saveCache(); } catch (eC) {}
  }

  async function refreshRooms() {
    try {
      var r = await api().getRooms();
      state.rooms = (r && r.items) || [];
      state.counts = (r && r.counts) || { requests: 0, unread: 0 };
    } catch (e) { /* ignore */ }
  }

  function openRoomListRefresh() { render(); }

  /* v385 44번: BeeChat 다크 모드 토큰 전수 보강 — CRISP_CSS 뒤에 붙어 html[data-theme="dark"] 에서만 덮어쓴다 */
  var V385_DARK_CSS = "\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-header{background:var(--v-surface,#16191F);border-bottom-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-roomhead{background:var(--v-surface,#16191F);border-bottom-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-brandname{color:var(--v-text,#F2F4F8)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-brandsub{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-row,html[data-theme=\"dark\"] #ch3App .ch3-reccard,html[data-theme=\"dark\"] #ch3App .ch3-mycard{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-rowmid small,html[data-theme=\"dark\"] #ch3App .ch3-reccard .ch3-sub{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-section{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-section small,html[data-theme=\"dark\"] #ch3App .ch3-empty{color:var(--v-mute,#8C95A6)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-sheet{background:var(--v-sheet,#16191F);color:var(--v-text,#F2F4F8)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-sheetbtn,html[data-theme=\"dark\"] #ch3App .ch3-callopt{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39);color:var(--v-text,#F2F4F8)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-sheetbtn small,html[data-theme=\"dark\"] #ch3App .ch3-callopt small{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-setrow{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-setrow small{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-switch{background:var(--v-chip,#242933);border-color:var(--v-line2,#3B4354)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-switch i{background:#F2F4F8}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-field input,html[data-theme=\"dark\"] #ch3App .ch3-sheet textarea{background:var(--v-surface2,#1C2028);border-color:var(--v-line,#292E39);color:var(--v-text,#F2F4F8)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-segbtn,html[data-theme=\"dark\"] #ch3App .ch3-reason{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39);color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-chip{background:var(--v-chip,#242933);border-color:var(--v-line,#292E39);color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-toast{background:#F2F4F8;color:#16191F}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-launcher{background:#16191F;color:#F2F4F8;border-color:#3B4354}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-tabs{background:var(--v-surface,#16191F);border-top-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-tab{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-tab.on{color:var(--v-text,#F2F4F8);background:var(--v-on-bg,#3B3413)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-composer{background:var(--v-surface,#16191F);border-top-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-composer textarea{background:var(--v-surface2,#1C2028);color:var(--v-text,#F2F4F8)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-msgs{background:var(--v-bg,#0C0E12)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-bubble{background:var(--v-bubble,#212632);color:var(--v-text,#F2F4F8);border-color:var(--v-bubble-line,#333A4A)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-msg.mine .ch3-bubble{background:var(--v-mine,#FFD43B);color:var(--v-mine-ink,#171200)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-banner{background:var(--v-on-bg,#3B3413);color:var(--v-text,#F2F4F8);border-bottom-color:var(--v-line,#292E39)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-roomtitle small{color:var(--v-sub,#BAC2CF)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-daysep{color:var(--v-mute,#8C95A6)}\n" +
    "html[data-theme=\"dark\"] #ch3App .ch3-badge.gray{background:#3B4354;color:#F2F4F8}\n";
  /* ------------------------------------------------------------------ *
   *  스타일 주입
   * ------------------------------------------------------------------ */
  function injectStyle() {
    if ($('ch3Style')) return;
    var css = [
      '.ch3-app{position:fixed;inset:0;z-index:99990;display:flex;flex-direction:column;background:#FBF7EF;color:#2B2110;font-family:-apple-system,BlinkMacSystemFont,"Noto Sans KR","Apple SD Gothic Neo","Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased;font-size:14px;line-height:1.35;touch-action:manipulation}',
      '.ch3-app[hidden]{display:none}',
      '.ch3-app *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}',
      '.ch3-header{flex:none;display:flex;align-items:center;gap:6px;height:54px;padding:0 8px;background:linear-gradient(180deg,#FFF8D9 0%,#FFEEB0 100%);border-bottom:1px solid #EFD98E;box-shadow:0 1px 0 rgba(43,33,16,.04)}',
      '.ch3-brand{display:flex;align-items:center;gap:6px;flex:1;min-width:0}',
      '.ch3-bee{width:30px;height:30px;border-radius:50%;background:#FFD43B;border:1.5px solid #2B2110;display:flex;align-items:center;justify-content:center;font-size:16px;flex:none}',
      '.ch3-brandtxt{display:flex;flex-direction:column;min-width:0;line-height:1.05}',
      '.ch3-brandname{font-size:16px;font-weight:900;letter-spacing:-.2px;white-space:nowrap}',
      '.ch3-brandsub{font-size:10px;font-weight:700;color:#7A6420;font-style:normal;white-space:nowrap}',
      '.ch3-iconbtn{flex:none;width:34px;height:34px;border-radius:50%;border:1.5px solid #E3CF92;background:#FFFDF5;color:#2B2110;font-size:15px;font-weight:900;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0}',
      '.ch3-pinbtn{flex:none;height:32px;padding:0 8px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#2B2110;font-size:10.5px;font-weight:900;white-space:nowrap;cursor:pointer;box-shadow:0 1.5px 0 #2B2110}',
      '.ch3-main{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:10px 12px 18px;overscroll-behavior:contain}',
      '.ch3-main.ch3-roommain{padding:0;display:flex;flex-direction:column;overflow:hidden}',
      '.ch3-tabs{flex:none;display:flex;background:#FFFFFF;border-top:1px solid #E8DEC5;padding:4px 6px calc(4px + env(safe-area-inset-bottom,0px));gap:4px}',
      '.ch3-tab{position:relative;flex:1;height:50px;border:0;background:transparent;color:#9A8A64;font-weight:800;font-size:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;border-radius:14px;cursor:pointer;font-family:inherit}',
      '.ch3-tab i{font-style:normal;font-size:19px;line-height:1}',
      '.ch3-tab.on{color:#2B2110;background:#FFF3C2}',
      '.ch3-badge{position:absolute;top:3px;left:calc(50% + 8px);min-width:17px;height:17px;padding:0 4px;border-radius:999px;background:#FF5A5F;color:#fff;font-size:10px;font-weight:900;display:flex;align-items:center;justify-content:center;border:1.5px solid #fff}',
      '.ch3-badge.gray{background:#9A8A64}',
      '.ch3-section{margin:14px 0 6px;display:flex;align-items:center;justify-content:space-between;font-size:12px;font-weight:900;color:#6E5C2A;letter-spacing:-.1px}',
      '.ch3-section small{font-weight:700;color:#A99B78;font-size:11px}',
      '.ch3-mycard{display:flex;align-items:center;gap:10px;width:100%;padding:12px;border-radius:20px;border:1.5px solid #F0DFA6;background:linear-gradient(120deg,#FFFDF3,#FFF4C9);box-shadow:0 2px 0 #EFD98E;cursor:pointer;text-align:left;font-family:inherit;color:inherit}',
      '.ch3-mycard b{font-size:16px;font-weight:900;display:block}',
      '.ch3-mycard .ch3-sub{font-size:11.5px;color:#7A6A42;font-weight:700}',
      '.ch3-myinfo{flex:1;min-width:0}',
      '.ch3-chip{display:inline-block;margin-top:3px;padding:2px 7px;border-radius:999px;background:#fff;border:1px solid #E3CF92;font-size:10px;font-weight:800;color:#6E5C2A}',
      '.ch3-chip.off{background:#EFEADF;color:#8C8472;border-color:#DDD5C2}',
      '.ch3-edit{font-size:11px;font-weight:800;color:#7A6420;white-space:nowrap}',
      '.ch3-av{flex:none;width:52px;height:52px;border-radius:50%;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;background:#FFF1B8;border:1.5px solid #EBD894;font-weight:900;color:#6E5C2A}',
      '.ch3-av img{width:100%;height:100%;object-fit:cover;display:block}',
      '.ch3-av.ch3-av-sm{width:42px;height:42px}',
      '.ch3-av.ch3-av-lg{width:84px;height:84px;border-width:2px;box-shadow:0 3px 0 #E5CF88}',
      '.ch3-av.ch3-av-xs{width:28px;height:28px;border-width:1px}',
      '.ch3-av.ch3-av-group{background:#E9F5FF;border-color:#BFDDF5;font-size:24px}',
      '.ch3-av.ch3-av-photo{background:#EFE6D2}',
      '.ch3-empty{padding:18px 10px;text-align:center;color:#9A8A64;font-size:12.5px;font-weight:700;line-height:1.5}',
      '.ch3-rec-row{display:flex;gap:10px;overflow-x:auto;padding:2px 2px 8px;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch}',
      '.ch3-reccard{flex:none;width:136px;background:#FFFFFF;border:1.5px solid #EFE4C7;border-radius:20px;padding:12px 10px 10px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:3px;box-shadow:0 2px 0 #EFE4C7;scroll-snap-align:start}',
      '.ch3-reccard .ch3-av{width:64px;height:64px}',
      '.ch3-reccard b{font-size:13.5px;font-weight:900;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
      '.ch3-reccard .ch3-sub{font-size:11px;color:#7A6A42;font-weight:700}',
      '.ch3-reclabel{font-size:9.5px;font-weight:800;color:#A07B16;background:#FFF3C2;border-radius:999px;padding:2px 7px;margin-top:2px}',
      '.ch3-reccard .ch3-mini{padding:4px 8px;font-size:11px}',
      '.ch3-list{display:flex;flex-direction:column;gap:8px}',
      '.ch3-row{display:flex;align-items:center;gap:10px;padding:10px 12px;background:#FFFFFF;border:1.5px solid #EFE4C7;border-radius:18px;box-shadow:0 1.5px 0 #EFE4C7;width:100%;text-align:left;font-family:inherit;color:inherit;cursor:pointer}',
      '.ch3-row .ch3-av{width:46px;height:46px}',
      '.ch3-rowmid{flex:1;min-width:0}',
      '.ch3-rowmid b{display:block;font-size:14.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '.ch3-rowmid small{display:block;font-size:11.5px;color:#8A7B58;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '.ch3-reqcard{background:#FFFFFF;border:1.5px solid #EFE4C7;border-radius:18px;box-shadow:0 1.5px 0 #EFE4C7;padding:10px 12px;margin-bottom:8px}',
      '.ch3-reqtop{display:flex;align-items:center;gap:8px}',
      '.ch3-reqwho{flex:1;min-width:0;display:flex;align-items:center;gap:8px;border:0;background:transparent;padding:0;text-align:left;font-family:inherit;color:inherit;cursor:pointer}',
      '.ch3-reqwho b{display:block;font-size:13.5px;font-weight:900}',
      '.ch3-reqwho small{display:block;font-size:11px;color:#8A7B58;font-weight:700}',
      '.ch3-reqacts{display:flex;gap:4px;flex:none}',
      '.ch3-reqacts button,.ch3-mini{border:1px solid #E3CF92;background:#FFFDF5;color:#6E5C2A;font-size:10.5px;font-weight:800;border-radius:999px;padding:4px 8px;cursor:pointer;font-family:inherit;white-space:nowrap}',
      '.ch3-reqacts .ch3-danger{color:#B33A3A;border-color:#F0C4C4}',
      '.ch3-reqprev{display:flex;align-items:center;gap:6px;width:100%;margin:8px 0 8px;padding:8px 10px;background:#FBF7EF;border:0;border-radius:12px;text-align:left;font-size:12.5px;color:#4A3D22;font-weight:700;cursor:pointer;font-family:inherit}',
      '.ch3-reqprev span.ch3-reqtime{margin-left:auto;font-size:10.5px;color:#A99B78;white-space:nowrap}',
      '.ch3-reqbtns{display:flex;gap:6px}',
      '.ch3-btn{flex:1;height:36px;border-radius:12px;border:1.5px solid #DCC68A;background:#FFFDF5;color:#2B2110;font-weight:900;font-size:12.5px;cursor:pointer;font-family:inherit}',
      '.ch3-btn.ch3-primary{background:#FFD43B;border-color:#2B2110;box-shadow:0 1.5px 0 #2B2110}',
      '.ch3-btn.ch3-ghost{background:transparent}',
      '.ch3-btn[disabled]{opacity:.55;box-shadow:none;cursor:default}',
      '.ch3-room{display:flex;align-items:center;gap:10px;padding:10px 12px;background:#FFFFFF;border:1.5px solid #EFE4C7;border-radius:18px;box-shadow:0 1.5px 0 #EFE4C7;margin-bottom:8px;cursor:pointer;position:relative}',
      '.ch3-room.ch3-left{background:#FBF7EF;border-style:dashed;box-shadow:none}',
      '.ch3-room.ch3-left .ch3-av{opacity:.65;filter:saturate(.6)}',
      '.ch3-roommid{flex:1;min-width:0}',
      '.ch3-roomtop{display:flex;align-items:center;gap:6px}',
      '.ch3-roomtop b{font-size:14px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '.ch3-roomtop .ch3-time{margin-left:auto;font-size:10.5px;color:#A99B78;font-weight:700;white-space:nowrap}',
      '.ch3-roomsub{font-size:12px;color:#7A6A42;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}',
      '.ch3-roomright{flex:none;display:flex;flex-direction:column;align-items:flex-end;gap:4px}',
      '.ch3-bell{width:28px;height:28px;border-radius:50%;border:1px solid #E3CF92;background:#FFFDF5;font-size:13px;cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0}',
      '.ch3-bell.off{background:#F1EDE3;opacity:.75}',
      '.ch3-unread{min-width:20px;height:20px;padding:0 5px;border-radius:999px;background:#FF5A5F;color:#fff;font-size:11px;font-weight:900;display:inline-flex;align-items:center;justify-content:center}',
      '.ch3-newbadge{display:inline-flex;align-items:center;gap:3px;padding:2px 7px;border-radius:999px;background:#2B2110;color:#FFD43B;font-size:10.5px;font-weight:900;white-space:nowrap}',
      '.ch3-joinbtn{padding:4px 9px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;font-size:10.5px;font-weight:900;line-height:1.25;cursor:pointer;font-family:inherit;box-shadow:0 1px 0 #2B2110;white-space:nowrap}',
      '.ch3-roomright{justify-content:center}',
      '.ch3-room.ch3-left{padding-top:9px;padding-bottom:9px}',
      '.ch3-tag{display:inline-block;padding:1px 6px;border-radius:999px;background:#EFE6D2;color:#7A6A42;font-size:9.5px;font-weight:800;white-space:nowrap}',
      '.ch3-roomhead{flex:none;display:flex;align-items:center;gap:5px;padding:6px 8px;background:#FFF8D9;border-bottom:1px solid #EFD98E}',
      '.ch3-roomhead .ch3-iconbtn{width:32px;height:32px;font-size:14px}',
      '.ch3-roomtitle{flex:1;min-width:0;padding-left:2px}',
      '.ch3-roomtitle b{display:block;font-size:14px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '.ch3-roomtitle small{display:block;font-size:10px;color:#7A6420;font-weight:700;white-space:nowrap}',
      '.ch3-rhbtn{flex:none;height:30px;padding:0 7px;border-radius:999px;border:1px solid #E3CF92;background:#FFFDF5;font-size:10.5px;font-weight:900;cursor:pointer;font-family:inherit;color:#6E5C2A;white-space:nowrap}',
      '.ch3-rhbtn.danger{color:#B33A3A;border-color:#F0C4C4}',
      '.ch3-banner{flex:none;display:flex;align-items:center;gap:8px;padding:7px 10px;background:#FFF3C2;border-bottom:1px solid #EFD98E;font-size:11px;font-weight:800;color:#6E5C2A}',
      '.ch3-banner span{flex:1;min-width:0;line-height:1.3}',
      '.ch3-banner button{flex:none;height:28px;padding:0 10px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;font-size:11px;font-weight:900;font-family:inherit;cursor:pointer;box-shadow:0 1px 0 #2B2110}',
      '.ch3-msgs{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:10px 10px 14px;display:flex;flex-direction:column;gap:7px;background:linear-gradient(180deg,#FDF9EF,#FBF4E2)}',
      '.ch3-daysep{align-self:center;font-size:10.5px;font-weight:800;color:#8A7B58;background:#EFE6D2;border-radius:999px;padding:2px 10px;margin-bottom:2px}',
      '.ch3-msg{display:flex;flex-direction:column;max-width:82%;align-self:flex-start}',
      '.ch3-msg.mine{align-self:flex-end;align-items:flex-end}',
      '.ch3-sender{font-size:10.5px;font-weight:800;color:#7A6A42;margin:0 4px 2px}',
      '.ch3-bubble{padding:8px 11px;border-radius:16px;border:1.5px solid #EFE4C7;background:#FFFFFF;font-size:13.5px;font-weight:600;color:#2B2110;word-break:break-word;white-space:pre-wrap;box-shadow:0 1px 0 #EFE4C7}',
      '.ch3-msg.mine .ch3-bubble{background:#FFE36E;border-color:#E8C334;box-shadow:0 1px 0 #E8C334}',
      '.ch3-mtime{font-size:9.5px;color:#A99B78;font-weight:700;margin:2px 5px 0}',
      '.ch3-card{width:210px;max-width:100%;border-radius:16px;border:1.5px solid #E3CF92;background:linear-gradient(160deg,#FFFDF5,#FFF4C9);padding:10px;box-shadow:0 2px 0 #E3CF92}',
      '.ch3-cardhead{display:flex;align-items:center;gap:8px}',
      '.ch3-cardhead b{display:block;font-size:13.5px;font-weight:900}',
      '.ch3-cardhead small{display:block;font-size:11.5px;font-weight:800;color:#7A6420;letter-spacing:.1px}',
      '.ch3-cardbtns{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}',
      '.ch3-callbtn{flex:1;min-width:110px;height:32px;border-radius:11px;border:1.5px solid #2B2110;background:#FFD43B;font-size:11.5px;font-weight:900;cursor:pointer;font-family:inherit;box-shadow:0 1.5px 0 #2B2110}',
      '.ch3-cardbtns .ch3-mini{height:32px;padding:0 9px}',
      '.ch3-tel{display:inline-flex;align-items:center;height:32px;padding:0 9px;border-radius:999px;border:1px solid #E3CF92;background:#fff;color:#6E5C2A;font-size:10.5px;font-weight:800;text-decoration:none}',
      '.ch3-saved{display:inline-flex;align-items:center;height:32px;padding:0 8px;font-size:10.5px;font-weight:800;color:#3C8A4A}',
      '.ch3-imgbubble img{display:block;max-width:200px;max-height:220px;border-radius:12px;border:1px solid #E8DEC5}',
      '.ch3-fileph{display:flex;align-items:center;gap:6px;font-size:12px;color:#6E5C2A;font-weight:800}',
      '.ch3-filebubble{display:flex;align-items:center;gap:7px;padding:9px 11px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFFFFF;font-size:12.5px;font-weight:800;max-width:210px}',
      '.ch3-filebubble small{color:#8A7B58;font-size:10.5px;font-weight:700}',
      '.ch3-composer{flex:none;display:flex;align-items:flex-end;gap:6px;padding:7px 8px calc(7px + env(safe-area-inset-bottom,0px));background:#FFFFFF;border-top:1px solid #E8DEC5}',
      '.ch3-plus{flex:none;width:38px;height:38px;border-radius:50%;border:1.5px solid #E3CF92;background:#FFF8D9;font-size:20px;font-weight:900;color:#6E5C2A;cursor:pointer;line-height:1;padding:0}',
      '.ch3-composer textarea{flex:1;min-height:44px;max-height:92px;resize:none;border:1.5px solid #E8DEC5;border-radius:22px;padding:11px 12px;font-family:inherit;font-size:13.5px;font-weight:600;color:#2B2110;background:#FBF7EF;outline:none;touch-action:manipulation}',
      '.ch3-send{flex:none;height:44px;min-height:44px;padding:0 14px;border-radius:22px;border:1.5px solid #2B2110;background:#FFD43B;font-weight:900;font-size:12.5px;font-family:inherit;cursor:pointer;box-shadow:0 1.5px 0 #2B2110;touch-action:manipulation;-webkit-tap-highlight-color:transparent}',
      '.ch3-sheet-wrap{position:absolute;inset:0;z-index:99995;display:flex;align-items:flex-end;justify-content:center;background:rgba(30,22,8,.42)}',
      '.ch3-sheet{width:100%;max-width:480px;max-height:84%;overflow-y:auto;background:#FFFDF5;border-radius:22px 22px 0 0;border:1.5px solid #E3CF92;border-bottom:0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));box-shadow:0 -6px 24px rgba(43,33,16,.18);animation:ch3up .18s ease-out}',
      '@keyframes ch3up{from{transform:translateY(24px);opacity:.4}to{transform:none;opacity:1}}',
      '.ch3-sheet-title{font-size:15px;font-weight:900;margin-bottom:10px;display:flex;align-items:center;gap:6px}',
      '.ch3-sheet-x{margin-left:auto;border:0;background:#F1EAD8;width:28px;height:28px;border-radius:50%;font-size:13px;cursor:pointer;font-weight:900}',
      '.ch3-sheetbtn{display:flex;align-items:center;gap:8px;width:100%;padding:12px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFFFFF;font-family:inherit;font-size:13px;font-weight:900;color:#2B2110;cursor:pointer;margin-top:8px;text-align:left}',
      '.ch3-sheetbtn small{display:block;font-size:10.5px;color:#8A7B58;font-weight:700;margin-top:2px}',
      '.ch3-sheetbtn.ghost{background:transparent;border-style:dashed;color:#6E5C2A;justify-content:center}',
      '.ch3-setrow{display:flex;align-items:center;gap:10px;padding:11px 12px;border-radius:14px;border:1.5px solid #EFE4C7;background:#FFFFFF;margin-bottom:4px}',
      '.ch3-setrow b{display:block;font-size:13px;font-weight:900}',
      '.ch3-setrow small{display:block;font-size:10.5px;color:#8A7B58;font-weight:700;line-height:1.35}',
      '.ch3-switch{flex:none;width:46px;height:26px;border-radius:999px;border:1.5px solid #CBB77D;background:#E9E1CE;position:relative;cursor:pointer;padding:0}',
      '.ch3-switch i{position:absolute;top:1.5px;left:2px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.2);transition:left .15s}',
      '.ch3-switch.on{background:#FFD43B;border-color:#2B2110}',
      '.ch3-switch.on i{left:20px}',
      '.ch3-seg{display:flex;gap:5px;width:100%}',
      '.ch3-segbtn{flex:1;height:34px;border-radius:11px;border:1.5px solid #E3CF92;background:#fff;font-family:inherit;font-size:11.5px;font-weight:900;color:#7A6A42;cursor:pointer;white-space:nowrap}',
      '.ch3-segbtn.on{background:#FFD43B;border-color:#2B2110;color:#2B2110;box-shadow:0 1.5px 0 #2B2110}',
      '.ch3-field{margin-bottom:9px}',
      '.ch3-field label{display:block;font-size:11px;font-weight:900;color:#6E5C2A;margin-bottom:4px}',
      '.ch3-field input{width:100%;height:40px;border-radius:12px;border:1.5px solid #E3CF92;padding:0 11px;font-family:inherit;font-size:13.5px;font-weight:700;background:#fff;outline:none}',
      '.ch3-profilecard{display:flex;flex-direction:column;align-items:center;padding:8px 0 4px;text-align:center}',
      '.ch3-profilecard b{font-size:18px;font-weight:900;margin-top:8px}',
      '.ch3-profilecard span{font-size:12px;color:#7A6A42;font-weight:800}',
      '.ch3-reasons{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 10px}',
      '.ch3-reason{height:32px;padding:0 10px;border-radius:999px;border:1.5px solid #E3CF92;background:#fff;font-size:11.5px;font-weight:800;font-family:inherit;cursor:pointer;color:#6E5C2A}',
      '.ch3-reason.on{background:#FFE36E;border-color:#2B2110;color:#2B2110}',
      '.ch3-sheet textarea{width:100%;min-height:70px;border-radius:12px;border:1.5px solid #E3CF92;padding:9px 11px;font-family:inherit;font-size:13px;font-weight:600;background:#fff;outline:none;resize:none}',
      '.ch3-reportnote{font-size:11px;color:#8A7B58;font-weight:700;margin-bottom:8px}',
      '.ch3-callopt{display:flex;flex-direction:column;align-items:flex-start;width:100%;padding:12px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFFFFF;font-family:inherit;font-size:13.5px;font-weight:900;color:#2B2110;cursor:pointer;margin-top:8px;text-align:left}',
      '.ch3-callopt small{font-size:10.5px;color:#8A7B58;font-weight:700;margin-top:2px}',
      '.ch3-toast{position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom,0px));transform:translate(-50%,10px);z-index:100030;max-width:86vw;padding:10px 14px;border-radius:14px;background:#2B2110;color:#FFF8D9;font-size:12.5px;font-weight:800;opacity:0;pointer-events:none;transition:opacity .18s,transform .18s;text-align:center;line-height:1.35;box-shadow:0 4px 14px rgba(0,0,0,.25)}',
      '.ch3-toast.show{opacity:1;transform:translate(-50%,0)}',
      '.ch3-launcher{position:fixed;right:12px;bottom:calc(86px + env(safe-area-inset-bottom,0px));z-index:99980;height:42px;padding:0 13px;border-radius:999px;border:2px solid #2B2110;background:#FFD43B;color:#2B2110;font-family:inherit;font-size:12.5px;font-weight:900;display:inline-flex;align-items:center;gap:5px;box-shadow:0 3px 0 #2B2110;cursor:pointer}',
      '.ch3-launcher[hidden]{display:none}',
      '.ch3-lightbox{position:absolute;inset:0;z-index:99996;background:rgba(20,15,5,.86);display:flex;align-items:center;justify-content:center;padding:16px}',
      '.ch3-lightbox img{max-width:100%;max-height:100%;border-radius:14px}',
      '.ch3-lightbox button{position:absolute;top:14px;right:14px}'
    ].join('\n');
    var st = el('style', 'ch3Style'); st.textContent = css;
    (document.head || document.documentElement).appendChild(st);
    /* v345 🎨 카톡급 선명화 레이어 — ch3Style 뒤에 붙어 #ch3App 스코프로 덮어쓴다 */
    if (!$('ch3CrispStyle')) {
      var stC = el('style', 'ch3CrispStyle'); stC.textContent = CRISP_CSS + V385_DARK_CSS;
      (document.head || document.documentElement).appendChild(stC);
    }
  }

  /* ------------------------------------------------------------------ *
   *  렌더 — 헤더 / 탭 / 각 화면
   * ------------------------------------------------------------------ */
  function ensureRoot() {
    if (rootEl && rootEl.parentNode) return rootEl;
    rootEl = $('ch3App');
    if (!rootEl) {
      rootEl = el('div', 'ch3App', 'ch3-app');
      rootEl.hidden = true;
      rootEl.setAttribute('role', 'dialog');
      rootEl.setAttribute('aria-label', APP_NAME);
      document.body.appendChild(rootEl);
      on(rootEl, 'click', onRootClick);
      on(rootEl, 'input', onRootInput);
      on(rootEl, 'keydown', onRootKeydown);
      on(rootEl, 'change', onRootChange);
      /* v372 ⚡ 전송 버튼 1탭 즉시 전송 — pointerdown 기본동작을 막아 포커스·키보드를 유지한 채 바로 보낸다 */
      rootEl.addEventListener('pointerdown', function(ev){
        try{
          var tg = ev && ev.target; var sb = (tg && tg.closest) ? tg.closest('.ch3-send') : null;
          if (!sb) return;
          ev.preventDefault();
          if (window.__v372SendAt && (Date.now() - window.__v372SendAt) < 350) return;
          window.__v372SendAt = Date.now();
          sendTextAction();
        }catch(e0){}
      }, true);
      rootEl.addEventListener('mousedown', function(ev){
        try{ var tg = ev && ev.target; if (tg && tg.closest && tg.closest('.ch3-send')) ev.preventDefault(); }catch(e0){}
      }, true);
    }
    return rootEl;
  }
  function ensureToast() {
    if (toastEl && toastEl.parentNode) return toastEl;
    toastEl = $('ch3Toast');
    if (!toastEl) {
      toastEl = el('div', 'ch3Toast', 'ch3-toast');
      toastEl.setAttribute('role', 'status');
      document.body.appendChild(toastEl);
    }
    return toastEl;
  }
  function toast(msg) {
    try {
      var tEl = ensureToast();
      tEl.textContent = String(msg || '');
      tEl.classList.add('show');
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { try { tEl.classList.remove('show'); } catch (e) {} }, 2600);
    } catch (e) { /* ignore */ }
  }

  function headerHtml() {
    /* v345 🎨 이모지 → 단색 SVG 선 아이콘 (헤더: 닫기 · 벌 로고 · 홈 화면 추가 · 설정) */
    /* v424: 우측 버튼 순서를 첫 렌더부터 [친구+] [설정] [X] 로 고정 — 닫기(X)는 항상 맨 끝 (v385·v422 가 런타임에 옮기지 않는다) */
    return '<header class="ch3-header">' +
      '<div class="ch3-brand"><span class="ch3-bee" aria-hidden="true">' + svgIcon('bee') + '</span>' +
      '<span class="ch3-brandtxt"><b class="ch3-brandname">' + APP_NAME + '</b><i class="ch3-brandsub">' + esc(t('appSub')) + '</i></span></div>' +
      '<button type="button" id="ch3PinShortcutBtn" class="ch3-pinbtn" data-act="pinShortcut" aria-label="' + esc(stripLead(t('pinShortcut'))) + '">' + labelIco('pinShortcut', 'pin') + '</button>' +
      '<button type="button" class="ch3-iconbtn" data-act="openSettings" aria-label="' + esc(t('settings')) + '">' + svgIcon('tune') + '</button>' +
      '<button type="button" class="ch3-iconbtn" data-act="close" aria-label="' + esc(t('closeAria')) + '">' + svgIcon('x') + '</button>' +
      '</header>';
  }

  function tabbarHtml() {
    /* v345 🎨 탭바 아이콘 = 단색 SVG 선 아이콘 · v345 🤝 채팅 옆에 단체방 탭 추가
       v366 (#32): 하단 5탭 대칭 — 친구 | 채팅 | 단체방 | 자동 예약(PRO·프리미엄 배지) | 요청 */
    function tabBtn(tab, icon, label, badge, red) {
      var on_ = state.tab === tab ? ' on' : '';
      var b = '';
      if (badge > 0) b = '<span class="ch3-badge' + (red ? '' : '') + '">' + (badge > 99 ? '99+' : badge) + '</span>';
      return '<button type="button" class="ch3-tab' + on_ + '" data-act="tab" data-tab="' + tab + '" role="tab" aria-selected="' + (state.tab === tab) + '"><i>' + icon + '</i><span class="ch3-tablab">' + esc(label) + '</span>' + b + '</button>';
    }
    /* v369: 친구 요청 배지 = 쪽지 요청 방 수(counts.requests)와 받은 친구 요청 수(state.requests) 중 큰 값 */
    var reqN = Math.max(effectiveRequestCount(), (state.requests || []).length);
    /* v378 ①: 채팅(1:1) · 단체방 배지를 방 목록 기준으로 분리 — 수락(accepted) · 나가지 않은 방만, 알림 규칙은 그대로 */
    var un = roomUnreadSplit();
    var arOn = state.tab === 'autoreserve';
    var arBtn = '<button type="button" class="ch3-tab ch3-tabAuto' + (arOn ? ' on' : '') + '" data-act="tab" data-tab="autoreserve" role="tab" aria-selected="' + (arOn ? 'true' : 'false') + '" aria-label="' + esc(t('tabAutoReserve')) + '"><i>' + svgIcon('calendar') + '</i><span class="ch3-tablab">' + esc(t('tabAutoReserve')) + '</span><span class="ch3-tabprem" aria-hidden="true">PRO</span></button>';
    /* v384 ①: 하단 「요청」 탭 제거 — 받은 친구 요청은 상단 친구 추가 버튼 숫자 배지로 안내 (modules/v384-beechat.js) */
    return '<nav class="ch3-tabs" id="ch3Tabs5" role="tablist">' +
      tabBtn('friends', svgIcon('users'), t('tabFriends'), 0, false) +
      tabBtn('chats', svgIcon('chat'), t('tabChats'), un.dm, false) +
      tabBtn('groups', svgIcon('groups'), t('tabGroups'), un.grp, false) +
      arBtn +
      '</nav>';
  }

  /* v378 ①: 탭별 안 읽은 수 — 채팅 = accepted && !left && !group · 단체방 = accepted && !left && group */
  function roomUnreadSplit() {
    var dm = 0, grp = 0, rs = state.rooms || [];
    for (var i = 0; i < rs.length; i++) {
      var r = rs[i]; if (!r) continue;
      if (r.left) continue;
      var st = r.state || 'accepted';
      if (st !== 'accepted') continue;
      var u = Number(r.unread) || 0;
      if (u <= 0) continue;
      if (r.type === 'group') grp += u; else dm += u;
    }
    return { dm: dm, grp: grp };
  }

  /* v366 (#31): 무시한 쪽지 요청은 목록·빨간 숫자에서 빠진다 */
  function reqDismissMap(){ return v366Map(LS_V366_REQDIS); }
  function effectiveRequestCount() {
    var myId = (state.profile && state.profile.userId) || 'me';
    var dm = reqDismissMap();
    var has = false, n = 0;
    for (var i = 0; i < (state.rooms || []).length; i++) {
      var r = state.rooms[i];
      if (r && r.state === 'request' && r.requestFor === myId) { has = true; if (!dm[r.roomId]) n++; }
    }
    if (has) return n;
    return Math.max(0, Number(state.counts && state.counts.requests) || 0);
  }
  function recDismissMap(){ return v366Map(LS_V366_RECDIS); }
  function friendAlias(uid){ var m = v366Map(LS_V366_ALIAS); return String(m[uid] || ''); }
  function friendFav(uid){ var m = v366Map(LS_V366_FAV); return !!m[uid]; }
  /* v387 58-4: 친구 행/카드 시트의 ☆★ 토글 — jb366_fav_v1 에 저장하고 친구 목록을 다시 그린다 */
  function toggleFavFriend(uid){
    uid = String(uid || ''); if(!uid) return false;
    var m = v366Map(LS_V366_FAV); var on = !m[uid];
    if(on) m[uid] = Date.now(); else delete m[uid];
    v366MapSet(LS_V366_FAV, m);
    toast(t(on ? 'favAddedToast' : 'favRemovedToast'));
    render();
    return on;
  }
  function friendDisplayName(fr){ var a = friendAlias(fr && fr.userId); return a || String((fr && fr.nickname) || ''); }
  function profileStatus(){ return String(v366Get(LS_V366_STATUS, '') || ''); }

  /* v366 (#33) 통역 통화 티켓 — 기기에 저장되는 mock 잔액·사용 내역 (가격 문구 없음 · 결제 연동 전) */
  function ticketLoad(){
    try{
      var o = JSON.parse(localStorage.getItem(LS_V366_TICKETS) || 'null');
      if (o && typeof o === 'object' && typeof o.minutes === 'number') return { minutes: Math.max(0, Math.floor(o.minutes)), log: (o.log && o.log.length) ? o.log : [] };
    }catch(e){}
    var t0 = { minutes: 120, log: [{ at: Date.now(), min: 120, note: 'ticketAdded' }] };
    try{ localStorage.setItem(LS_V366_TICKETS, JSON.stringify(t0)); }catch(e2){}
    return t0;
  }
  function ticketSave(o){ try{ localStorage.setItem(LS_V366_TICKETS, JSON.stringify(o)); }catch(e){} }
  function ticketRemainMin(){ try{ return ticketLoad().minutes; }catch(e){ return 0; } }
  function ticketUse(min, noteKey){
    var o = ticketLoad();
    if (o.minutes <= 0) return false;
    var cut = Math.min(o.minutes, Math.max(1, Math.floor(min || 1)));
    o.minutes -= cut;
    o.log = o.log || []; o.log.unshift({ at: Date.now(), min: -cut, note: noteKey || 'ticketUsedCall' });
    if (o.log.length > 30) o.log.length = 30;
    ticketSave(o); return true;
  }
  function ticketLogHtml(tk){
    var lg = (tk && tk.log) || [];
    if (!lg.length) return '<div class="v366tkEmpty">' + esc(t('ticketEmpty')) + '</div>';
    var h = '';
    for (var i = 0; i < lg.length; i++){
      var it = lg[i] || {};
      var noteKey = String(it.note || 'ticketUsedCall');
      var note = T[noteKey] ? t(noteKey) : noteKey;
      var mm = Number(it.min) || 0;
      h += '<div class="v366tkRow"><span class="v366tkTime">' + esc(fmtTime(it.at)) + '</span><span class="v366tkNote">' + esc(note) + '</span><b class="v366tkDelta' + (mm < 0 ? ' neg' : ' pos') + '">' + (mm > 0 ? '+' : '') + mm + esc(t('ticketMinUnit')) + '</b></div>';
    }
    return h;
  }
  function syncNotifyToNative(mode){
    try{ if (window.jb342 && typeof jb342.setNotifMode === 'function'){ jb342.setNotifMode(mode); return; } }catch(e0){}
    try{ var B = window.AndroidBridge; if (B && typeof B.beechatSetNotifMode === 'function'){ B.beechatSetNotifMode(mode); return; } }catch(e1){}
    try{ var N = window.AndroidNative; if (N && typeof N.beechatSetNotifMode === 'function') N.beechatSetNotifMode(mode); }catch(e2){}
  }
  function toggleAllNotify(){
    state.allNotify = !(state.allNotify !== false);
    v366Set(LS_V366_ALLNOTI, state.allNotify ? '1' : '0');
    var doneA = false;
    try{ if (window.jb342 && typeof jb342.setAllNotify === 'function'){ jb342.setAllNotify(!!state.allNotify); doneA = true; } }catch(e0){}
    try{ var B = window.AndroidBridge; if (!doneA && B && typeof B.beechatSetAllNotify === 'function'){ B.beechatSetAllNotify(!!state.allNotify); doneA = true; } }catch(e1){}
    try{ var N = window.AndroidNative; if (!doneA && N && typeof N.beechatSetAllNotify === 'function') N.beechatSetAllNotify(!!state.allNotify); }catch(e2){}
    toast(t(state.allNotify ? 'allNotifyOnToast' : 'allNotifyOffToast'));
    render();
  }
  function recDismiss(uid){
    if (!uid) return;
    var m = recDismissMap(); m[uid] = Date.now(); v366MapSet(LS_V366_RECDIS, m);
    toast(t('recDismissedToast')); render();
  }
  function dismissRequest(rid){
    if (!rid) return;
    var m = reqDismissMap(); m[rid] = Date.now(); v366MapSet(LS_V366_REQDIS, m);
    try{ if (state.counts) state.counts.requests = Math.max(0, (Number(state.counts.requests) || 0) - 1); }catch(e){}
    toast(t('reqDismissedToast')); render();
  }
  /* v373: 그룹채팅 만들기 — 실서버 POST /ch3/rooms { type:'group', name(≤40), memberIds(["ac_…"], 최대 50) }
     → 200 { ok:true, created:true, room } · 워커 미연결(mock)이면 기존 로컬 그룹방 생성 */
  async function createGroupRoom(name, uids){
    var nm = String(name == null ? '' : name).replace(/\s+/g, ' ').trim().slice(0, 40);
    var ids = [];
    for (var i = 0; i < (uids || []).length; i++){ var u = String(uids[i] || ''); if (u && u !== 'me' && ids.indexOf(u) < 0) ids.push(u); }
    if (nm.length < 2 || !ids.length) return { ok: false, error: 'bad_fields' };
    if (ids.length > 50) ids = ids.slice(0, 50);
    if (!isMock()) {
      try {
        var gres = await realApi.createGroup(nm, ids);
        if (gres && gres.ok !== false) {
          var groom = gres.room || {};
          var grid = String(groom.roomId || groom.id || gres.roomId || '');
          try { await refreshRooms(); } catch (eR) {}
          if (grid) { try { if (typeof openRoom === 'function') openRoom(grid); } catch (eO) {} }
          return { ok: true, created: true, roomId: grid, room: groom };
        }
        return { ok: false, error: (gres && (gres.error || gres.code)) || 'server_error' };
      } catch (e) {
        var code = (e && (e.code || e.message)) || 'network';
        return { ok: false, error: code, detail: (e && e.detail) || '', status: (e && e.status) || 0 };
      }
    }
    var s = mockLoad();
    var rid = 'rm_' + Math.random().toString(16).slice(2, 10);
    var prefs = { me: { state: 'active', mute: false, lastReadSeq: 0, joinedAt: nowMs() } };
    for (var k = 0; k < ids.length; k++) prefs[ids[k]] = { state: 'active', mute: false, lastReadSeq: 0, joinedAt: nowMs() };
    var room = { roomId: rid, type: 'group', name: nm, owner: 'me', members: ['me'].concat(ids), state: 'accepted', requestFor: null, seq: 0, createdAt: nowMs(), updatedAt: nowMs(), lastAt: nowMs(), lastMessage: null, messages: [], prefs: prefs };
    s.rooms.push(room); mockPersist();
    await refreshRooms();
    openRoom(rid);
    return { ok: true, roomId: rid };
  }
  function openIdEdit(){
    state.avatarDraft = null;
    state.sheet = { type: 'profileEdit' }; render();
    setTimeout(function(){ try{ var f = $('v361HandleField'); if (f && f.scrollIntoView) f.scrollIntoView({ block: 'center' }); }catch(e){} }, 240);
  }
  /* v366 (#28): 방 나가기(leave) / 삭제(hard) */
  async function leaveRoomAction(rid, hard){
    try{
      var res = await api().leaveRoom(rid, hard);
      if (res && res.ok) {
        toast(t(hard ? 'deleteDoneToast' : 'leaveDoneToast'));
        state.sheet = null;
        if (state.view === 'room' && state.roomId === rid) { state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = []; }
        await refreshRooms(); render(); syncPolls();
        return true;
      }
      toast(errMsg(res));
    }catch(e){ toast(errMsg(e)); }
    return false;
  }

  function friendsHtml() {
    var me = state.profile || {};
    var html = '';
    /* v366 (#26) ① 내 프로필 컴팩트 1줄 — 아바타 · 닉네임 · 국적 · 한 줄 상태 메시지 */
    var stTxt = profileStatus();
    html += '<button type="button" class="v366prof" id="v366ProfileLine" data-act="openMyProfile">' + avatarHtml(me.avatar, me.nickname, 'ch3-av-xs') +
      '<b>' + esc(me.nickname || '') + '</b>' +
      '<span class="v366profsub">' + esc(countryLabel(meCountry(me)) || '🇰🇷 KR') + '</span>' +
      '<span class="v366profstat' + (stTxt ? '' : ' ph') + '">' + esc(stTxt || t('statusPh')) + '</span></button>';
    html += '<button type="button" class="ch3-mycard v358hidden" data-act="openMyProfile">' + avatarHtml(me.avatar, me.nickname, '') +
      '<span class="ch3-myinfo"><b>' + esc(me.nickname || '') + '</b>' +
      '<span class="ch3-sub">' + esc(countryLabel(meCountry(me)) || '🇰🇷 KR') + '</span><br>' +
      '<span class="ch3-chip' + (me.discoverable === false ? ' off' : '') + '">' + esc(t('recommendVisible')) + ' ' + (me.discoverable === false ? 'OFF' : 'ON') + '</span></span>' +
      '<span class="ch3-edit">' + labelIco('editProfile', 'edit') + '</span></button>';

    /* v368: 받은 친구 요청 칸은 항상 보여 주고, 비어 있으면 한 줄 안내로 "여기가 요청 오는 자리"임을 알린다 */
    html += '<div class="ch3-section" data-v368-reqsec="1"><span>' + esc(t('friendRequests')) + '</span><small>' + state.requests.length + '</small></div>';
    if (state.requests.length) {
      html += '<div class="ch3-list">';
      for (var i = 0; i < state.requests.length; i++) {
        var rq = state.requests[i]; var rp = rq.profile || {};
        html += '<div class="ch3-row" style="cursor:default">' + avatarHtml(rp.avatar, rp.nickname, '') +
          '<span class="ch3-rowmid"><b>' + esc(rp.nickname || '') + '</b><small>' + esc(countryLabel(rp.country)) + '</small></span>' +
          '<button type="button" class="ch3-mini" data-act="declineFriend" data-uid="' + esc(rq.userId) + '">' + esc(t('decline')) + '</button>' +
          '<button type="button" class="ch3-mini" style="background:#FFD43B;border-color:#2B2110" data-act="acceptFriend" data-uid="' + esc(rq.userId) + '">' + esc(t('accept')) + '</button></div>';
      }
      html += '</div>';
    } else {
      html += '<div class="ch3-empty" id="v368NoFriendReq">' + esc(t('noFriendRequests')) + '</div>';
    }

    /* v366 (#26) ② 추천 친구 — 각 카드 우상단 ✕ 삭제 버튼 · v387: 0명이면 섹션 자체를 숨긴다 */
    var recDis = recDismissMap();
    var recs = [];
    for (var r0 = 0; r0 < state.recommended.length; r0++) { var rr0 = state.recommended[r0]; if (rr0 && !recDis[rr0.userId]) recs.push(rr0); }
    if (recs.length) {
      html += '<div class="ch3-section"><span>' + esc(t('recommended')) + '</span></div>';
      html += '<div class="ch3-rec-row">';
      for (var j = 0; j < recs.length; j++) {
        var rc = recs[j];
        var isReq = !!state.requested[rc.userId] || !!rc.requested;
        html += '<div class="ch3-reccard" data-uid="' + esc(rc.userId) + '">' +
          '<button type="button" class="ch3-recdismiss" data-act="recDismiss" data-uid="' + esc(rc.userId) + '" aria-label="' + esc(t('recDismissAria')) + '">✕</button>' + avatarHtml(rc.avatar, rc.nickname, '') +
          '<b>' + esc(rc.nickname) + '</b><span class="ch3-sub">' + esc(countryLabel(rc.country)) + '</span>' +
          '<span class="ch3-reclabel">' + esc(t('recLabel')) + '</span>' +
          '<button type="button" class="ch3-btn ch3-mini' + (isReq ? '' : ' ch3-primary') + '" data-act="recAdd" data-uid="' + esc(rc.userId) + '"' + (isReq ? ' disabled' : '') + '>' + esc(isReq ? t('requested') : t('addFriend')) + '</button>' +
          '<button type="button" class="ch3-btn ch3-mini ch3-ghost" data-act="recMsg" data-uid="' + esc(rc.userId) + '">' + esc(t('sendNote')) + '</button>' +
          '</div>';
      }
      html += '</div>';
    }

    /* v387 58-4: ③ 즐겨찾기 친구 — 추천 친구 아래 · 일반 친구 목록 위. 0명이면 숨김 · 행/시트 ☆★ 토글로 추가·해제 */
    function favRowHtml(fr, isFav) {
      return '<div class="ch3-row v387FRow' + (isFav ? ' v366fav' : '') + '" role="button" tabindex="0" data-act="openProfileCard" data-uid="' + esc(fr.userId) + '">' + avatarHtml(fr.avatar, fr.nickname, '') +
        '<span class="ch3-rowmid"><b>' + esc(friendDisplayName(fr)) + '</b><small>' + esc(countryLabel(fr.country)) + '</small></span>' +
        '<span class="ch3-chev">›</span>' +
        '<button type="button" class="v387StarBtn' + (isFav ? ' on' : '') + '" data-act="toggleFavFriend" data-uid="' + esc(fr.userId) + '" data-fav="' + (isFav ? '1' : '0') + '" aria-pressed="' + (isFav ? 'true' : 'false') + '" aria-label="' + esc(t(isFav ? 'favRemove' : 'favAdd')) + '">' + (isFav ? '★' : '☆') + '</button></div>';
    }
    var favs = [], rest = [];
    for (var f0 = 0; f0 < state.friends.length; f0++) { if (friendFav(state.friends[f0].userId)) favs.push(state.friends[f0]); else rest.push(state.friends[f0]); }
    if (favs.length) {
      html += '<div class="ch3-section v387FavSec" id="v387FavSec"><span>' + esc(t('favSection')) + '</span><small>' + favs.length + '</small></div>';
      html += '<div class="ch3-list v385FlatList v387FavList" id="v387FavList">';
      for (var kf = 0; kf < favs.length; kf++) html += favRowHtml(favs[kf], true);
      html += '</div>';
    }
    /* ④ 친구 목록 — 즐겨찾기를 뺀 나머지 · 이름 변경(별명) 반영 · 모두 비었으면 깔끔한 빈 안내 */
    if (rest.length || !favs.length) {
      html += '<div class="ch3-section v387FriendsSec" id="v387FriendsSec"><span>' + esc(t('friendsList')) + '</span><small>' + rest.length + '</small></div>';
      if (!rest.length) {
        html += '<div class="v387EmptyBox" id="v387FriendsEmpty"><b>' + esc(t('friendsEmptyTitle')) + '</b><span>' + esc(t('friendsEmptySub')) + '</span></div>';
      } else {
        html += '<div class="ch3-list v385FlatList v387FriendList" id="v387FriendList">';
        for (var k = 0; k < rest.length; k++) html += favRowHtml(rest[k], false);
        html += '</div>';
      }
    }
    return html;
  }

  /* v389 66-13: 단체방 기본 3인 아이콘 대신 방장(owner/host/creator) 프로필 사진 아바타 — 사진도 없을 때만 기본 아이콘 폴백 */
  function groupAvatarHtml(r) {
    try {
      if (!r) return '<span class="ch3-av ch3-av-group">' + svgIcon('groups') + '</span>';
      var kindBase = 'ch3-av ch3-av-group';
      /* ① 방 커스텀 이미지 */
      var cust = r.groupAvatar || r.roomAvatar || r.avatarImage || r.image || '';
      if (cust && typeof cust === 'string') return '<span class="' + kindBase + ' ch3-av-photo"><img src="' + esc(cust) + '" alt=""></span>';
      if (r.avatar && typeof r.avatar === 'object') { if (r.avatar.type === 'photo' && r.avatar.fileId) return avatarHtml(r.avatar, r.name, 'ch3-av-group'); }
      else if (r.avatar && typeof r.avatar === 'string' && /^(https?:|data:|\/|modules\/)/.test(r.avatar)) return '<span class="' + kindBase + ' ch3-av-photo"><img src="' + esc(r.avatar) + '" alt=""></span>';
      /* ② 방장(owner/host/creator) 프로필 */
      var cands = [r.ownerProfile, r.hostProfile, r.creatorProfile, r.ownerObj, (r.owner && typeof r.owner === 'object' ? r.owner : null), r.host, r.creator];
      var host = null;
      for (var i = 0; i < cands.length; i++) { var c = cands[i]; if (c && typeof c === 'object' && (c.avatar || c.photo || c.avatarUrl)) { host = c; break; } }
      if (host && !host.avatar && host.photo) host = { avatar: host.photo, photo: host.photo };
      var huid = String(r.ownerUid || r.hostUid || r.creatorUid || (typeof r.owner === 'string' ? r.owner : (r.owner && r.owner.userId) || '') || r.ownerId || r.createdBy || r.hostUid || '');
      if (!host && huid) { try { host = findProfile(huid); } catch (eF0) { host = null; } }
      if (!host && huid && huid === 'me' && state.profile) host = state.profile;
      if (host) {
        if (host.avatar && typeof host.avatar === 'object' && host.avatar.type === 'photo' && host.avatar.fileId) return avatarHtml(host.avatar, r.name || '', 'ch3-av-group');
        if (host.avatar && typeof host.avatar === 'object' && host.avatar.type === 'character') return avatarHtml(host.avatar, r.name || '', 'ch3-av-group');
        var ps = (typeof host.avatar === 'string' && host.avatar) ? host.avatar : ((typeof host.avatarUrl === 'string' && host.avatarUrl) ? host.avatarUrl : ((typeof host.photo === 'string' && host.photo) ? host.photo : ''));
        if (ps) return '<span class="' + kindBase + ' ch3-av-photo"><img src="' + esc(ps) + '" alt=""></span>';
      }
    } catch (eG) { }
    return '<span class="ch3-av ch3-av-group">' + svgIcon('groups') + '</span>';
  }

  /* v345 🤝 단체방 방 카드 — 채팅 탭(1:1)과 단체방 탭이 같은 카드 모양을 쓴다 (아이콘은 단색 SVG) */
  function roomRowHtml(r) {
    var av = r.type === 'group' ? groupAvatarHtml(r) : avatarHtml(r.avatar || (r.peer && r.peer.avatar), r.name, '');
    var preview = r.lastMessage ? r.lastMessage.preview : '';
    if (r.state === 'request' && r.outgoingRequest) preview = '[' + t('outgoingRequest') + '] ' + preview;
    var time = fmtTime(r.lastAt);
    var bellOff = r.muted || r.notify === false;
    var bell = r.left ? '' : '<button type="button" class="ch3-bell' + (bellOff ? ' off' : '') + '" data-act="toggleMute" data-rid="' + esc(r.roomId) + '" aria-label="' + esc(bellOff ? t('notifyOff') : t('notifyOn')) + '">' + (bellOff ? svgIcon('bellOff') : svgIcon('bell')) + '</button>';
    var badge = '';
    if (r.left) {
      badge = '<span class="ch3-newbadge">' + esc(t('newPosts', { n: r.newCount || r.unread || 0 })) + '</span>' +
        '<button type="button" class="ch3-joinbtn" data-act="joinRoom" data-rid="' + esc(r.roomId) + '">' + esc(t('rejoin')) + '</button>';
    } else if (r.unread > 0) {
      badge = '<span class="ch3-unread">' + (r.unread > 99 ? '99+' : r.unread) + '</span>';
    }
    var tag = (r.state === 'request' && r.outgoingRequest) ? '<span class="ch3-tag">' + esc(t('outgoingRequest')) + '</span>' : '';
    return '<div class="ch3-room' + (r.left ? ' ch3-left' : '') + '" data-act="openRoom" data-rid="' + esc(r.roomId) + '" role="button" tabindex="0">' + av +
      '<div class="ch3-roommid"><div class="ch3-roomtop"><b>' + esc(r.name || '') + '</b>' + tag + '<span class="ch3-time">' + esc(time) + '</span></div>' +
      '<div class="ch3-roomsub">' + esc(preview || '') + '</div>' + (r.left ? '<div class="ch3-roomsub ch3-leftnote">' + esc(t('leftBanner', { n: r.newCount || 0 })) + '</div>' : '') + '</div>' +
      '<div class="ch3-roomright">' + bell + badge + '</div></div>';
  }

  /* v345 💬 채팅 탭 — 1:1 대화만 (동행·번개 단체방은 단체방 탭으로 분리)
     v393 74번-11: 예약 1:1 대화방도 일반 채팅방과 같은 스타일·같은 리스트에 섞어 최신순으로 보여 준다 */
  function chatsHtml() {
    var rows = [], seenR = {};
    /* v417 ①: 유저 [채팅] 탭 상단 2폴더 [일반 채팅] | [예약 채팅] — window.jb417ChatFolder 훅으로 폴더 분리 */
    var folder417 = '';
    try { if (typeof window.jb417ChatFolder === 'function') folder417 = String(window.jb417ChatFolder() || ''); } catch (eF0) { }
    var showGeneral = (folder417 !== 'booking');
    var showBooking = (folder417 !== 'general');
    if (showGeneral) {
      for (var n = 0; n < state.rooms.length; n++) {
        if (state.rooms[n].type === 'group') continue;
        rows.push({ at: Number(state.rooms[n].lastAt) || 0, roomId: String(state.rooms[n].roomId || ''), html: roomRowHtml(state.rooms[n]) });
        if (state.rooms[n].roomId) seenR[String(state.rooms[n].roomId)] = 1;
      }
    }
    if (showBooking) {
      try {
        var bk = window.jb389OwnerWin && window.jb389OwnerWin.chatRooms && window.jb389OwnerWin.chatRooms.rows ? window.jb389OwnerWin.chatRooms.rows() : null;
        if (Array.isArray(bk)) {
          for (var b = 0; b < bk.length; b++) {
            var it = bk[b]; if (!it || !it.roomId || seenR[String(it.roomId)]) continue;
            seenR[String(it.roomId)] = 1;
            rows.push({ at: Number(it.at) || 0, roomId: String(it.roomId), html: it.html });
          }
        }
      } catch (eBk) { }
    }
    var body417 = '';
    if (!rows.length) body417 = '<div class="ch3-empty" id="ch3ChatsEmpty" style="padding-top:48px">' + esc(t('noChats')) + '</div>';
    else {
      rows.sort(function (a, b) { return (b.at || 0) - (a.at || 0); });
      for (var i = 0; i < rows.length; i++) body417 += rows[i].html;
    }
    var fb417 = '';
    try { if (typeof window.jb417ChatFolderBar === 'function') fb417 = String(window.jb417ChatFolderBar() || ''); } catch (eF1) { }
    return fb417 + body417;
  }

  /* v366 (#30) 단체방 탭 대청소 — 상단 탭 2개(1. 커뮤니티 무료 / 2. 동행·번개방 PRO) + BeeChat 단체방 리스트만.
     도시·필터·경고·빈 상태 영역은 v348 #v348MeetBox(동행·번개방 탭)와 + 방 만들기 안으로 옮겼다 (modules/v366-groups.js 가 배선) */
  function groupsHtml() {
    if (!chatMeetAllowed()) {
      return '<div class="ch3-locked" id="ch3GroupsLocked">' + svgIcon('lock') +
        '<b>' + esc(t('groupPremOnly')) + '</b><small>' + esc(t('groupPremNote')) + '</small></div>';
    }
    var items = [];
    for (var n = 0; n < state.rooms.length; n++) if (state.rooms[n].type === 'group') items.push(state.rooms[n]);
    items.sort(function (a, b) { return (b.lastAt || 0) - (a.lastAt || 0); });
    var html = '<div id="v366GroupsRoot" class="v366groot">' +
      '<div id="v366GroupTabs" class="v366gtabs" role="tablist"></div>' +
      '<div id="v366GroupCommPane" class="v366gpane" data-v366-gpane="comm">';
    if (!items.length) html += '<div class="ch3-empty v366gempty" style="padding-top:36px">' + esc(t('commEmpty')) + '</div>';
    else {
      html += '<div class="ch3-grouplist">';
      for (var i = 0; i < items.length; i++) html += roomRowHtml(items[i]);
      html += '</div>';
    }
    html += '</div>' +
      '<div id="v366GroupMeetPane" class="v366gpane" data-v366-gpane="meet" hidden>' +
      /* v348: 🤝 동행·번개(도시 선택·방 만들기·실시간 대화) 통합 영역 — modules/v348-meet.js 가 채운다 */
      '<div id="v348MeetBox"></div></div>' +
      '</div>';
    return html;
  }

  function requestsHtml() {
    var myId = (state.profile && state.profile.userId) || 'me';
    var dm = reqDismissMap();
    var reqs = [];
    for (var i = 0; i < state.rooms.length; i++) {
      var r = state.rooms[i];
      if (r.state === 'request' && r.requestFor === myId && !dm[r.roomId]) reqs.push(r);
    }
    var html = '<div class="ch3-section" style="margin-top:2px"><span class="ch3-icotxt">' + svgIcon('inbox') + '<span>' + esc(stripLead(t('requestBoxTitle'))) + '</span></span><small>' + reqs.length + '</small></div>' +
      '<div class="ch3-reportnote" style="margin:0 2px 10px">' + esc(t('requestBoxNote')) + '</div>';
    if (!reqs.length) return html + '<div class="ch3-empty">' + esc(t('noRequests')) + '</div>';
    for (var k = 0; k < reqs.length; k++) {
      var q = reqs[k];
      var name = (q.peer && q.peer.nickname) || q.name || '';
      var prev = q.lastMessage ? q.lastMessage.preview : '';
      html += '<div class="ch3-reqcard" data-rid="' + esc(q.roomId) + '">' +
        '<div class="ch3-reqtop"><button type="button" class="ch3-reqwho" data-act="openRoom" data-rid="' + esc(q.roomId) + '">' + avatarHtml(q.avatar, name, 'ch3-av-sm') +
        '<span><b>' + esc(name) + '</b><small>' + esc(countryLabel(q.peer && q.peer.country)) + '</small></span></button>' +
        '<span class="ch3-reqacts"><button type="button" data-act="reqReport" data-rid="' + esc(q.roomId) + '">' + esc(t('report')) + '</button>' +
        '<button type="button" class="ch3-danger" data-act="reqBlock" data-uid="' + esc(q.peer && q.peer.userId) + '" data-rid="' + esc(q.roomId) + '">' + esc(t('block')) + '</button>' +
        /* v366 (#31): 차단 옆 ✕ 무시·삭제 — 목록에서 빠지고 빨간 숫자도 줄어든다 */
        '<button type="button" class="ch3-reqx" data-act="reqDismiss" data-rid="' + esc(q.roomId) + '" aria-label="' + esc(t('reqDismiss')) + '" title="' + esc(t('reqDismiss')) + '">✕</button></span></div>' +
        '<button type="button" class="ch3-reqprev" data-act="openRoom" data-rid="' + esc(q.roomId) + '">' + esc(prev) + '<span class="ch3-reqtime">' + esc(fmtTime(q.lastAt)) + '</span>' +
        (q.unread > 0 ? '<span class="ch3-unread">' + q.unread + '</span>' : '') + '</button>' +
        '<div class="ch3-reqbtns"><button type="button" class="ch3-btn" data-act="openRoom" data-rid="' + esc(q.roomId) + '">' + esc(t('reply')) + '</button>' +
        '<button type="button" class="ch3-btn ch3-primary" data-act="acceptRequest" data-rid="' + esc(q.roomId) + '">' + esc(t('accept')) + '</button></div></div>';
    }
    return html;
  }

  function roomHtml() {
    var r = state.room;
    if (!r) return '<div class="ch3-empty" style="padding-top:40px">' + esc(t('loading')) + '</div>';
    var myId = (state.profile && state.profile.userId) || 'me';
    var title = r.name || '';
    var sub = r.type === 'group' ? t('groupMembers', { n: r.memberCount || 0 }) : '';
    var html = '<div class="ch3-roomhead">' +
      '<button type="button" class="ch3-iconbtn" data-act="roomBack" aria-label="' + esc(t('backAria')) + '">' + svgIcon('back') + '</button>' +
      '<div class="ch3-roomtitle"><b>' + esc(title) + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : '') + '</div>' +
      (r.left ? '' : '<button type="button" class="ch3-iconbtn' + ((r.muted || r.notify === false || r.state === 'request') ? ' off' : '') + '" data-act="roomBell" aria-label="' + esc((r.muted || r.notify === false || r.state === 'request') ? t('notifyOff') : t('notifyOn')) + '">' + ((r.muted || r.notify === false || r.state === 'request') ? svgIcon('bellOff') : svgIcon('bell')) + '</button>') +
      '<button type="button" class="ch3-iconbtn" data-act="roomCall" aria-label="' + esc(stripLead(t('callTitle'))) + '">' + svgIcon('phone') + '</button>' +
      /* v366 (#28): 방 안 더보기(⋮) — 알림 끄기/켜기 · 나가기 · 티켓 */
      '<button type="button" class="ch3-iconbtn v366rmore" data-act="v366RoomMore" aria-label="' + esc(t('roomMore')) + '" title="' + esc(t('roomMore')) + '">' + svgIcon('dots') + '</button>' +
      '<button type="button" class="ch3-rhbtn" data-act="roomReport">' + esc(t('report')) + '</button>' +
      '<button type="button" class="ch3-rhbtn danger" data-act="roomBlock">' + esc(t('block')) + '</button>' +
      '</div>';
    if (r.state === 'request' && r.requestFor === myId) {
      html += '<div class="ch3-banner"><span>' + esc(t('requestBanner')) + '</span><button type="button" data-act="roomAccept">' + esc(t('accept')) + '</button></div>';
    } else if (r.state === 'request' && r.requestFor !== myId) {
      html += '<div class="ch3-banner"><span>' + esc(t('outgoingNote')) + '</span></div>';
    }
    if (r.left) {
      html += '<div class="ch3-banner"><span>' + esc(t('leftBanner', { n: r.newCount || 0 })) + '</span><button type="button" data-act="joinRoom" data-rid="' + esc(r.roomId) + '">' + esc(t('rejoin')) + '</button></div>';
    }
    /* v364 📍 실시간 위치 공유 중이면 대화방 맨 위에 배너 + 중단 버튼 (modules/v364-location.js) */
    try { if (window.jb364Loc && typeof window.jb364Loc.bannerHtml === 'function') html += window.jb364Loc.bannerHtml(r.roomId); } catch (e364b) {}
    html += '<div class="ch3-msgs" id="ch3Msgs">' + messagesInnerHtml() + '</div>';
    if (!r.left) {
      var draft = state.drafts[r.roomId] || '';
      html += '<div class="ch3-composer">' +
        '<button type="button" class="ch3-plus" data-act="openAttach" aria-label="' + esc(t('attach')) + '">' + svgIcon('plus') + '</button>' +
        '<textarea id="ch3Input" rows="1" enterkeyhint="send" inputmode="text" autocomplete="off" placeholder="' + esc(t('messagePlaceholder')) + '" data-rid="' + esc(r.roomId) + '">' + esc(draft) + '</textarea>' +
        '<button type="button" class="ch3-send" data-act="sendText">' + esc(t('send')) + '</button>' +
        '</div>';
    }
    return html;
  }

  /* v366 (#34) 말풍선 읽음 표시 — 내 메시지 오른쪽 안 읽은 사람 수 (1:1 1 → 읽으면 사라짐 · 단체방 나 제외 4→3→2→1) */
  function serverReadsOf(rm) {
    /* v372: 워커가 내려 주는 reads(사용자별 마지막 읽은 seq) / lastReadSeq 필드를 그대로 쓴다 */
    try {
      if (!rm || typeof rm !== 'object') return null;
      if (rm.reads && typeof rm.reads === 'object') return rm.reads;
      if (Array.isArray(rm.reads)) {
        var o0 = {};
        for (var i0 = 0; i0 < rm.reads.length; i0++){ var x = rm.reads[i0]; if (x && x.userId) o0[x.userId] = Number(x.lastReadSeq != null ? x.lastReadSeq : x.seq) || 0; }
        return o0;
      }
      if (rm.lastReadSeq != null && rm.lastReadBy) { var o1 = {}; o1[rm.lastReadBy] = Number(rm.lastReadSeq) || 0; return o1; }
      if (rm.lastReadSeq != null && rm.type !== 'group') { return { __last: Number(rm.lastReadSeq) || 0 }; }
    } catch (e0) {}
    return null;
  }
  function roomReads(roomId, roomObj) {
    try {
      /* ⓪ 넘겨받은 방 객체의 서버 reads 필드 (워커 응답) — 순수 계산·테스트용 */
      if (roomObj && typeof roomObj === 'object') { var sr0 = serverReadsOf(roomObj); if (sr0) return sr0; }
      /* ① 지금 열린 방 객체의 서버 reads 필드 (워커 응답) */
      try { if (state.room && state.room.roomId === roomId) { var sr = serverReadsOf(state.room); if (sr) return sr; } } catch (eS0) {}
      /* ② 방 목록 요약에 실려 온 reads 필드 */
      try { for (var ri = 0; ri < (state.rooms || []).length; ri++) { var rr = state.rooms[ri]; if (rr && rr.roomId === roomId) { var sr2 = serverReadsOf(rr); if (sr2) return sr2; } } } catch (eS1) {}
      var all = v366Map(LS_V366_READS); var r = all[roomId];
      if (r && typeof r === 'object') return r;
      if (isMock()) {
        var mr = mRoom(roomId);
        if (mr && mr.prefs) { var o = {}; for (var uid in mr.prefs) { if (Object.prototype.hasOwnProperty.call(mr.prefs, uid)) o[uid] = Number(mr.prefs[uid].lastReadSeq) || 0; } return o; }
      }
    } catch (e) {}
    return null;
  }
  function roomOthers(room, myId) {
    var out = [];
    if (!room) return out;
    try {
      if (isMock()) {
        var mr = mRoom(room.roomId);
        if (mr && mr.members) { for (var i = 0; i < mr.members.length; i++) if (mr.members[i] !== myId) out.push(mr.members[i]); return out; }
      }
    } catch (e) {}
    /* v372: 워커 reads(사용자별 읽은 seq)가 있으면 그 키들을 상대 목록으로 쓴다 */
    try {
      var rd = roomReads(room.roomId, room);
      if (rd) {
        var ks = [];
        for (var kk in rd) { if (Object.prototype.hasOwnProperty.call(rd, kk) && kk !== '__last' && kk !== myId) ks.push(kk); }
        if (ks.length) return ks;
      }
    } catch (eR) {}
    if (room.type !== 'group') {
      if (room.peer && room.peer.userId) return [String(room.peer.userId)];
      var nDm = Math.max(1, (Number(room.memberCount) || 2) - 1);
      for (var k0 = 0; k0 < nDm; k0++) out.push('peer' + k0);
      return out;
    }
    var n = Math.max(0, (Number(room.memberCount) || 0) - 1);
    for (var k = 0; k < n; k++) out.push('peer' + k);
    return out;
  }
  function myUnreadFor(room, m, myId) {
    try {
      if (!room || !m || m.from !== myId) return 0;
      var seq = Number(m.seq) || 0; if (seq <= 0) return 0;
      var others = roomOthers(room, myId); if (!others.length) return 0;
      var reads = roomReads(room.roomId, room);
      var n = 0;
      if (!reads) {
        /* v372: 읽음 정보(워커 reads/lastReadSeq)가 아직 없으면 「확실히 아직 안 읽은 상태」로 본다 —
           내가 보낸 말풍선(seq>0) 모두에 인원수를 보여 준다 (받는 쪽 빨간 배지 N개와 일치) */
        return others.length;
      }
      var any = false;
      for (var i = 0; i < others.length; i++) {
        var rd = reads[others[i]];
        if (rd == null && reads.__last != null && others.length === 1) rd = reads.__last;
        if (rd == null) { any = true; n++; continue; }
        any = true;
        if (Number(rd) < seq) n++;
      }
      if (!any && reads.__last != null) return (Number(reads.__last) < seq) ? 1 : 0;
      return n;
    } catch (e) { return 0; }
  }
  function messageHtml(m, r, myId) {
    var mine = m.from === myId;
    var cnt = mine ? myUnreadFor(r, m, myId) : 0;
    var av = '';
    if (!mine) {
      var pav = m.fromAvatar || null;
      if (!pav && r && r.type === 'dm' && r.peer) pav = r.peer.avatar;
      if (!pav) { try { var pr = findProfile(m.from); if (pr && pr.avatar) pav = pr.avatar; } catch (eA) {} }
      av = '<span class="ch3-mavwrap" aria-hidden="true">' + avatarHtml(pav, m.fromName || '', 'ch3-av-xs') + '</span>';
    }
    var html = '<div class="ch3-msg' + (mine ? ' mine' : '') + (m.pending ? ' pending' : '') + (m.failed ? ' failed' : '') + '" data-mid="' + esc(m.id) + '">' + av +
      '<div class="ch3-msgbody">';
    if (!mine && r.type === 'group') html += '<div class="ch3-sender">' + esc(m.fromName || '') + '</div>';
    if (m.type === 'contact_card') {
      var c = m.contactCard || {};
      html += '<div class="ch3-card"><div class="ch3-cardhead">' + avatarHtml(c.avatar, c.displayName, 'ch3-av-sm') +
        '<div><b>' + esc(c.displayName || '') + '</b><small>' + esc(c.revoked ? t('cardRevoked') : (c.phone || c.phoneMasked || t('cardNoPhone'))) + '</small></div></div>' +
        '<div class="ch3-cardbtns">' +
        '<button type="button" class="ch3-callbtn" data-act="cardCall" data-uid="' + esc(m.from) + '" data-name="' + esc(c.displayName || m.fromName || '') + '">' + labelIco('cardCall', 'phone') + '</button>' +
        (c.phone && !mine && !c.revoked ? '<a class="ch3-tel" href="tel:' + esc(c.phone) + '">' + esc(t('telApp')) + '</a>' : '') +
        (!mine && !c.revoked ? (c.saved ? '<span class="ch3-saved">✓ ' + esc(t('cardSaved')) + '</span>' : '<button type="button" class="ch3-mini" data-act="cardSave" data-note="' + esc(m.id) + '">' + esc(t('cardSave')) + '</button>') : '') +
        (mine && !c.revoked ? '<button type="button" class="ch3-mini" data-act="cardRevoke" data-note="' + esc(m.id) + '">' + esc(t('cardRevoke')) + '</button>' : '') +
        '</div>' + (m.text ? '<div class="ch3-mtime" style="margin:6px 0 0;color:#6E5C2A">' + esc(m.text) + '</div>' : '') + '</div>';
    } else if (m.type === 'image' && m.attach) {
      var prev = state.previews[m.attach.fileId];
      html += '<div class="ch3-imgbubble" data-act="openImage" data-file="' + esc(m.attach.fileId) + '">' +
        (prev ? '<img src="' + esc(prev) + '" alt="' + esc(m.attach.name || '') + '">' : '<div class="ch3-bubble"><span class="ch3-fileph">🖼️ ' + esc(m.attach.name || '') + '</span></div>') + '</div>';
      if (m.text) html += '<div class="ch3-bubble" style="margin-top:4px">' + esc(m.text) + '</div>';
    } else if (m.type === 'file' && m.attach) {
      html += '<div class="ch3-filebubble">' + svgIcon('file') + ' <b>' + esc(m.attach.name || '') + '</b><small>' + esc(fmtSize(m.attach.size)) + '</small></div>';
      if (m.text) html += '<div class="ch3-bubble" style="margin-top:4px">' + esc(m.text) + '</div>';
    } else if (m.type === 'location' && m.location) {
      /* v364 📍 위치 카드 — 좌표·장소명·지도에서 보기·구글 지도 길찾기 (modules/v364-location.js) */
      if (window.jb364Loc && typeof window.jb364Loc.cardHtml === 'function') html += window.jb364Loc.cardHtml(m, mine, r);
      else html += '<div class="ch3-bubble">📍 ' + esc(Number(m.location.lat).toFixed(5) + ', ' + Number(m.location.lng).toFixed(5)) + '</div>';
    } else {
      html += '<div class="ch3-bubble">' + esc(m.text || '') + '</div>';
    }
    html += '</div>' +
      '<div class="ch3-msgmeta"><span class="ch3-mtime">' + esc(fmtTime(m.at)) + '</span>' +
      (m.pending ? '<span class="v374Pending" aria-label="sending">⏳</span>' : '') +
      (m.failed ? '<span class="v374Pending" style="color:#EF4444" aria-label="failed">!</span>' : '') +
      (!m.pending && !m.failed && cnt > 0 ? '<span class="ch3-unreadnum" data-unread="' + cnt + '" aria-label="' + esc(t('unreadAria', { n: cnt })) + '">' + cnt + '</span>' : '') +
      '</div></div>';
    return html;
  }

  function sheetWrap(inner) {
    return '<div class="ch3-sheet-wrap" data-act="sheetBackdrop"><div class="ch3-sheet" data-act="sheetStop">' + inner + '</div></div>';
  }

  function sheetHtml() {
    var s = state.sheet;
    if (!s) return '';
    var type = s.type;
    if (type === 'settings') {
      var d = state.profile && state.profile.discoverable !== false;
      var h = '<div class="ch3-sheet-title">' + svgIcon('tune') + ' ' + esc(t('settingsTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>';
      /* v387 55번: 데모(목) 안내 줄·데모 초기화 버튼 제거 — 예시 데이터 없는 빈 상태로 동작 */
      h += '<div class="ch3-setrow"><div style="flex:1"><b>' + esc(t('recommendVisible')) + '</b><small>' + esc(d ? t('recommendOnDesc') : t('recommendOff')) + '</small></div>' +
        '<button type="button" class="ch3-switch' + (d ? ' on' : '') + '" data-act="toggleDiscoverable" role="switch" aria-checked="' + (d ? 'true' : 'false') + '" aria-label="' + esc(t('recommendVisible')) + '"><i></i></button></div>';
      h += '<div class="ch3-setrow" style="flex-direction:column;align-items:stretch;gap:8px"><div><b>' + esc(t('notifyMode')) + '</b><small>' + esc(t('notifyModeDesc')) + '</small></div>' +
        '<div class="ch3-seg" role="group" aria-label="' + esc(t('notifyMode')) + '">' +
        '<button type="button" class="ch3-segbtn' + (state.notifyMode === 'sound' ? ' on' : '') + '" data-act="setNotifyMode" data-mode="sound" aria-pressed="' + (state.notifyMode === 'sound') + '">' + labelIco('notifySound', 'bell') + '</button>' +
        '<button type="button" class="ch3-segbtn' + (state.notifyMode === 'vibrate' ? ' on' : '') + '" data-act="setNotifyMode" data-mode="vibrate" aria-pressed="' + (state.notifyMode === 'vibrate') + '">' + labelIco('notifyVibrate', 'vibrate') + '</button>' +
        '<button type="button" class="ch3-segbtn' + (state.notifyMode === 'silent' ? ' on' : '') + '" data-act="setNotifyMode" data-mode="silent" aria-pressed="' + (state.notifyMode === 'silent') + '">' + labelIco('notifySilent', 'bellOff') + '</button>' +
        '</div></div>';
      h += '<button type="button" class="ch3-sheetbtn" data-act="previewNotify">' + labelIco('notifyPreview', 'bell') + '<small>' + esc(stripLead(state.notifyMode === 'sound' ? t('notifySound') : (state.notifyMode === 'vibrate' ? t('notifyVibrate') : t('notifySilent')))) + '</small></button>';
      /* v366 (#29): 전체 알림 ON/OFF 토글 · 내 ID(@handle) 발급·변경 · 통역 통화 잔여 시간 한 줄 */
      var allOn = state.allNotify !== false;
      h += '<div class="ch3-setrow"><div style="flex:1"><b>' + esc(t('settingsAllNotify')) + '</b><small>' + esc(allOn ? t('settingsAllNotifyOn') : t('settingsAllNotifyOff')) + '</small></div>' +
        '<button type="button" class="ch3-switch' + (allOn ? ' on' : '') + '" id="v366AllNotifySw" data-act="toggleAllNotify" role="switch" aria-checked="' + (allOn ? 'true' : 'false') + '" aria-label="' + esc(t('settingsAllNotify')) + '"><i></i></button></div>';
      var myH0 = ''; try{ myH0 = String((window.jb361Ch3 && window.jb361Ch3.getMyHandle) ? (window.jb361Ch3.getMyHandle() || '') : ''); }catch(eH0){}
      var idLk = false; try{ idLk = !!(window.jb361Ch3 && jb361Ch3.isIdLocked && jb361Ch3.isIdLocked()); }catch(eL0){}
      h += '<div class="ch3-setrow v366setid" id="v366SetIdRow"><div style="flex:1"><b>' + esc(t('settingsMyId')) + '</b><small>' + (myH0 ? ('@' + esc(myH0)) : esc(t('myIdMake'))) + (idLk ? ' · ' + esc(t('myIdLockedNote')) : '') + '</small></div>' +
        '<button type="button" class="v366setidbtn" id="v366SetIdBtn" data-act="settingsEditId">' + esc(myH0 ? t('myIdChange') : t('myIdMake')) + '</button></div>';
      h += '<button type="button" class="ch3-sheetbtn" id="v366SetTicketRow" data-act="openMyTickets">' + svgIcon('ticket') + ' ' + esc(t('settingsTicket')) + '<small>' + esc(t('ticketMin', { n: ticketRemainMin() })) + '</small></button>';
      h += '<button type="button" class="ch3-sheetbtn" data-act="pinShortcut">' + labelIco('pinShortcut', 'pin') + '</button>';
      h += '<button type="button" class="ch3-sheetbtn ghost" data-act="sheetClose">' + esc(t('close')) + '</button>';
      return sheetWrap(h);
    }
    if (type === 'profileEdit') {
      var p = state.profile || {};
      /* v370: 프로필 편집 창 — 사진(아바타) · 이름 · 한 줄 상태 · 국가(기본 KR 🇰🇷) · 도시 */
      var avCur = state.avatarDraft || p.avatar;
      var cty0 = normCountryCode(p.country) || 'KR';
      return sheetWrap('<div class="ch3-sheet-title">' + svgIcon('edit') + ' ' + esc(t('editProfile')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>' +
        '<div class="ch3-field v370avfield"><label>' + esc(t('profilePhoto')) + '</label>' +
        '<div class="v370avrow"><span class="v370avprev" id="v370AvPrev">' + avatarHtml(avCur, p.nickname, 'ch3-av-lg') + '</span>' +
        '<label class="ch3-btn v370avbtn" id="v370AvPick" data-act="pickAvatar" for="v370AvFile" role="button" tabindex="0">' + esc(t('choosePhoto')) + '</label>' +
        (state.avatarDraft ? '<button type="button" class="ch3-btn v370avclr" id="v370AvClear" data-act="clearAvatar" aria-label="' + esc(t('cancel')) + '">✕</button>' : '') +
        '</div><input type="file" id="v370AvFile" accept="image/*" tabindex="-1" aria-hidden="true" style="position:absolute;left:-9999px;top:0;width:1px;height:1px;opacity:0"><div class="v370avnote" id="v370AvNote"></div></div>' +
        '<div class="ch3-field"><label>' + esc(t('nickname')) + '</label><input id="ch3NickInput" maxlength="24" value="' + esc(p.nickname || '') + '"></div>' +
        '<div class="ch3-field"><label for="ch3CountryInput">' + esc(t('country')) + '</label><div class="v370ctyrow"><span class="v370ctyflag" id="v370CtyFlag" aria-hidden="true">' + esc(flagOf(cty0)) + '</span><input id="ch3CountryInput" maxlength="2" autocomplete="off" autocapitalize="characters" value="' + esc(cty0) + '" placeholder="KR"></div><div class="v370ctynote">' + esc(t('defaultCountryNote')) + '</div></div>' +
        '<div class="ch3-field"><label>' + esc(t('city')) + '</label><input id="ch3CityInput" maxlength="40" value="' + esc(p.city || '') + '"></div>' +
        /* v366 (#26): 한 줄 상태 메시지 */
        '<div class="ch3-field"><label for="ch3StatusInput">' + esc(t('statusLabel')) + '</label><input id="ch3StatusInput" maxlength="60" autocomplete="off" value="' + esc(profileStatus()) + '" placeholder="' + esc(t('statusPh')) + '"></div>' +
        '<button type="button" class="ch3-btn ch3-primary" style="width:100%;height:42px" data-act="profileSave">' + esc(t('save')) + '</button>');
    }
    if (type === 'profileCard') {
      var uid = state.sheetData.uid || '';
      var pr = findProfile(uid);
      if (!pr) pr = { userId: uid, nickname: '', country: '', avatar: null };
      var isFriend = false;
      for (var i = 0; i < state.friends.length; i++) if (state.friends[i].userId === uid) isFriend = true;
      var isReq = !!state.requested[uid];
      var h2 = '<div class="ch3-sheet-title">' + esc(t('profileCardTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>' +
        '<div class="ch3-profilecard">' + avatarHtml(pr.avatar, pr.nickname, 'ch3-av-lg') + '<b>' + esc(pr.nickname) + '</b><span>' + esc(countryLabel(pr.country) || '🌏') + '</span></div>';
      if (isFriend) {
        var favNow = friendFav(uid);
        h2 += '<button type="button" class="ch3-sheetbtn v387FavBtn' + (favNow ? ' on' : '') + '" data-act="toggleFavFriend" data-uid="' + esc(uid) + '" aria-pressed="' + (favNow ? 'true' : 'false') + '">' + (favNow ? '★ ' + esc(t('favRemove')) : '☆ ' + esc(t('favAdd'))) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardChat" data-uid="' + esc(uid) + '">' + svgIcon('chat') + ' ' + esc(t('chat1to1')) + '</button>' +
          /* v364 📍 친구 위치 보기 / 내 위치 보내기 (modules/v364-location.js) */
          '<button type="button" class="ch3-sheetbtn" data-act="v364LocView" data-uid="' + esc(uid) + '">' + esc(t('locView')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="v364LocSend" data-uid="' + esc(uid) + '">' + esc(t('locSend')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardCallSheet" data-uid="' + esc(uid) + '" data-mode="dm" data-name="' + esc(pr.nickname) + '">' + labelIco('callNormal', 'phone') + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardCallSheet" data-uid="' + esc(uid) + '" data-mode="interp" data-name="' + esc(pr.nickname) + '">' + labelIco('callInterp', 'globe') + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardSendContact" data-uid="' + esc(uid) + '">' + svgIcon('contact') + ' ' + esc(t('sendContact')) + '</button>';
      } else {
        h2 += '<button type="button" class="ch3-sheetbtn' + (isReq ? '' : '') + '" data-act="recAdd" data-uid="' + esc(uid) + '"' + (isReq ? ' disabled' : '') + '>' + svgIcon('plus') + ' ' + esc(isReq ? t('requested') : t('addFriend')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardChat" data-uid="' + esc(uid) + '">' + svgIcon('chat') + ' ' + esc(t('sendNote')) + '</button>';
      }
      return sheetWrap(h2);
    }
    if (type === 'call') {
      var mode = state.sheetData.mode || 'dm';
      var nm = state.sheetData.name || '';
      var h3 = '<div class="ch3-sheet-title">' + labelIco('callTitle', 'phone') + (nm ? ' <span style="font-size:12px;color:#7A6A42">· ' + esc(nm) + '</span>' : '') + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>';
      if (mode === 'group') {
        h3 += '<button type="button" class="ch3-callopt" data-act="callPick" data-kind="group" data-mode="group">' + labelIco('groupCallBtn', 'phone') + '<small>' + esc(t('groupCallOnly')) + '</small></button>';
      } else {
        h3 += '<button type="button" class="ch3-callopt" data-act="callPick" data-kind="normal" data-mode="normal" data-uid="' + esc(state.sheetData.uid || '') + '" data-name="' + esc(nm) + '">' + labelIco('callNormal', 'phone') + '<small>' + esc(t('callNormalDesc')) + '</small></button>' +
          '<button type="button" class="ch3-callopt" data-act="callPick" data-kind="interp" data-mode="interp" data-uid="' + esc(state.sheetData.uid || '') + '" data-name="' + esc(nm) + '">' + labelIco('callInterp', 'globe') + '<small>' + esc(t('callInterpDesc')) + '</small></button>' +
          /* v366 (#33): 통역 통화 바텀시트 — 내 통화 티켓 · 티켓 구매 (가격 문구는 v350 정책으로 없음) */
          '<button type="button" class="ch3-sheetbtn" id="v366CallMyTickets" data-act="openMyTickets">' + svgIcon('ticket') + ' ' + esc(t('myTickets')) + '<small>' + esc(t('ticketMin', { n: ticketRemainMin() })) + '</small></button>' +
          '<button type="button" class="ch3-sheetbtn v366buybtn" id="v366CallTicketBuy" data-act="ticketBuy">' + esc(t('ticketBuy')) + '</button>' +
          '<div class="ch3-reportnote" style="margin-top:10px">' + esc(t('callNote')) + '</div>';
      }
      return sheetWrap(h3);
    }
    if (type === 'tickets') {
      /* v366 (#33): 내 통화 티켓 — 남은 시간 · 사용/차감 내역 · 티켓 구매 */
      var tk = ticketLoad();
      var hT = '<div class="ch3-sheet-title">' + svgIcon('ticket') + ' ' + esc(t('myTickets')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>' +
        '<div class="v366tkCard"><span class="v366tkLab">' + esc(t('ticketRemain')) + '</span><b class="v366tkMin" id="v366TkRemain">' + esc(t('ticketMin', { n: tk.minutes })) + '</b></div>' +
        '<div class="v366tkHead">' + esc(t('ticketUsage')) + '</div>' +
        '<div class="v366tkLog" id="v366TkLog">' + ticketLogHtml(tk) + '</div>' +
        '<button type="button" class="ch3-btn ch3-primary v366buybtn" id="v366TkBuy" data-act="ticketBuy" style="width:100%;height:42px;margin-top:8px">' + esc(t('ticketBuy')) + '</button>';
      return sheetWrap(hT);
    }
    if (type === 'attach') {
      var locBtn = (state.room && state.room.type === 'dm') ? '<button type="button" class="ch3-sheetbtn" data-act="v364LocPick" data-kind="location">' + esc(t('attachLoc')) + '</button>' : '';
      return sheetWrap('<div class="ch3-sheet-title">' + svgIcon('plus') + ' ' + esc(t('attachTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>' +
        '<button type="button" class="ch3-sheetbtn" data-act="attachPick" data-kind="image">' + labelIco('attachPhoto', 'image') + '</button>' +
        '<button type="button" class="ch3-sheetbtn" data-act="attachPick" data-kind="file">' + labelIco('attachFile', 'file') + '</button>' +
        '<button type="button" class="ch3-sheetbtn" data-act="attachPick" data-kind="contact">' + labelIco('attachContact', 'contact') + '</button>' +
        locBtn +
        '<div class="ch3-reportnote" style="margin-top:10px">' + esc(t('attachNote')) + '</div>');
    }
    if (type === 'report') {
      var reasons = [['spam', 'reportSpam'], ['abuse', 'reportAbuse'], ['scam', 'reportScam'], ['other', 'reportOther']];
      var h4 = '<div class="ch3-sheet-title">' + svgIcon('flag') + ' ' + esc(t('reportTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div><div class="ch3-reasons">';
      for (var q = 0; q < reasons.length; q++) {
        h4 += '<button type="button" class="ch3-reason' + (state.reportReason === reasons[q][0] ? ' on' : '') + '" data-act="pickReason" data-reason="' + reasons[q][0] + '">' + esc(t(reasons[q][1])) + '</button>';
      }
      h4 += '</div><textarea id="ch3ReportDetail" maxlength="500" placeholder="' + esc(t('reportDetail')) + '"></textarea>' +
        '<button type="button" class="ch3-btn ch3-primary" style="width:100%;height:42px;margin-top:10px" data-act="submitReport">' + esc(t('reportSubmit')) + '</button>';
      return sheetWrap(h4);
    }
    if (type === 'block') {
      var bn = state.sheetData.name || '';
      return sheetWrap('<div class="ch3-sheet-title">' + svgIcon('ban') + ' ' + esc(t('blockTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">' + svgIcon('x') + '</button></div>' +
        (bn ? '<div class="ch3-profilecard" style="padding-top:0"><b>' + esc(bn) + '</b></div>' : '') +
        '<div class="ch3-reportnote">' + esc(t('blockDesc')) + '</div>' +
        '<button type="button" class="ch3-btn" style="width:100%;height:42px;margin-bottom:8px" data-act="sheetClose">' + esc(t('cancel')) + '</button>' +
        '<button type="button" class="ch3-btn ch3-primary" style="width:100%;height:42px;background:#FF8A8A" data-act="confirmBlock">' + esc(t('blockConfirm')) + '</button>');
    }
    if (type === 'lightbox') {
      var src = state.sheetData.src || '';
      return '<div class="ch3-lightbox" data-act="sheetClose"><img src="' + esc(src) + '" alt=""><button type="button" class="ch3-iconbtn" data-act="sheetClose">' + svgIcon('x') + '</button></div>';
    }
    return '';
  }

  /* v378 ②: 자동 예약 탭 — 빈 화면 대신 깔끔한 「업데이트 예정」 안내 뷰 */
  function autoReserveHtml() {
    return '<div class="ch3-locked v378AutoSoon" id="v378AutoSoon">' +
      '<b>' + esc(t('autoReserveSoonTitle')) + '</b>' +
      '<small>' + esc(t('autoReserveSoonDesc')) + '</small></div>';
  }

  function mainHtml() {
    if (state.view === 'room') return roomHtml();
    if (state.tab === 'chats') return chatsHtml();
    if (state.tab === 'groups') return groupsHtml();
    if (state.tab === 'requests') return requestsHtml();
    if (state.tab === 'autoreserve') return autoReserveHtml();
    return friendsHtml();
  }

  var lastRenderedRoomId = null;
  function render() {
    if (!state.open) return;
    var root = ensureRoot();
    var prevMain = $('ch3Msgs');
    var prevScroll = null;
    if (prevMain) prevScroll = prevMain.scrollTop;
    var html = headerHtml() +
      '<main class="ch3-main' + (state.view === 'room' ? ' ch3-roommain' : '') + '" id="ch3Main">' + mainHtml() + '</main>' +
      (state.view === 'tabs' ? tabbarHtml() : '') + sheetHtml();
    if (prevMain && prevScroll !== null) { /* restore after innerHTML below */ }
    root.innerHTML = html;
    root.hidden = false;
    /* v357 ⑨: 대화방 맨 위 단체방 유지 기간 알림창 — 다시 그릴 때마다 깜빡이지 않게 여기서 바로 다시 넣는다 */
    try { if (window.jb356Ch3 && typeof window.jb356Ch3.ensureGroupLegend === 'function') window.jb356Ch3.ensureGroupLegend(); } catch (eGL) {}
    if (prevMain && prevScroll !== null) {
      var nm = $('ch3Msgs'); if (nm) nm.scrollTop = prevScroll;
    }
    if (state.view === 'room' && lastRenderedRoomId !== state.roomId) {
      lastRenderedRoomId = state.roomId;
      scrollRoomToBottom();
    }
    if (state.view === 'tabs' && state.tab === 'chats') lastRenderedRoomId = null;
    if (launcherEl) { var __v357cyc = false; try { __v357cyc = !!(window.jb356Ch3 && typeof window.jb356Ch3.isModeCycle === 'function' && window.jb356Ch3.isModeCycle()); } catch (eCyc) {} if (!__v357cyc) launcherEl.hidden = true; }
    ensurePreviews();
    if (state.view === 'room') {
      var inp = $('ch3Input');
      if (inp && state.focusInput) { try { inp.focus(); } catch (e) {} state.focusInput = false; }
    }
    /* v347: 자동 번역 토글·QR 개인 초대·밀기/당기기 친구 연결 확장 훅 (modules/v347-beechat.js) */
    try { if (window.jb347Ch3 && typeof window.jb347Ch3.afterRender === 'function') window.jb347Ch3.afterRender(); } catch (e347) {}
    /* v348: 🤝 동행·번개 통합(단체방 탭 · 도시 선택 · 방 만들기/입장 · 실시간 대화) 훅 (modules/v348-meet.js) */
    try { if (window.jb348Meet && typeof window.jb348Meet.afterRender === 'function') window.jb348Meet.afterRender(); } catch (e348) {}
    /* v364: 📍 위치 공유 배너 카운트다운·만료 자동 종료 훅 (modules/v364-location.js) */
    try { if (window.jb364Loc && typeof window.jb364Loc.afterRender === 'function') window.jb364Loc.afterRender(); } catch (e364) {}
    /* v367: 🐝 Google 로그인 카드·설정 행 (modules/v367-beechat-auth.js) */
    try { if (window.jb367Auth && typeof window.jb367Auth.afterRender === 'function') window.jb367Auth.afterRender(); } catch (e367) {}
  }

  function scrollRoomToBottom() {
    try { var m = $('ch3Msgs'); if (m) m.scrollTop = m.scrollHeight; } catch (e) {}
  }

  function ensurePreviews() {
    if (!rootEl) return;
    try {
      var avs = rootEl.querySelectorAll('[data-avfile]');
      for (var i = 0; i < avs.length; i++) {
        (function (node) {
          var fid = node.getAttribute('data-avfile');
          if (!fid || state.previews[fid]) return;
          var directAv = '';
          try { if (window.jb370Avatar && typeof window.jb370Avatar.srcOf === 'function') directAv = String(window.jb370Avatar.srcOf({ type: 'photo', fileId: fid }) || ''); } catch (eAv1) { }
          if (directAv) { state.previews[fid] = directAv; var imAv = document.createElement('img'); imAv.src = directAv; node.innerHTML = ''; node.appendChild(imAv); return; }
          api().getFilePreview(fid).then(function (url) { if (!url) return; state.previews[fid] = url; var img = document.createElement('img'); img.src = url; node.innerHTML = ''; node.appendChild(img); }).catch(function () {});
        })(avs[i]);
      }
      var imgs = rootEl.querySelectorAll('.ch3-imgbubble[data-file]');
      for (var j = 0; j < imgs.length; j++) {
        (function (node) {
          var fid = node.getAttribute('data-file');
          if (!fid || state.previews[fid]) { if (state.previews[fid] && !node.querySelector('img')) node.innerHTML = '<img src="' + esc(state.previews[fid]) + '" alt="">'; return; }
          api().getFilePreview(fid).then(function (url) {
            if (!url) return;
            state.previews[fid] = url;
            if (rootEl && rootEl.contains(node)) node.innerHTML = '<img src="' + esc(url) + '" alt="">';
          }).catch(function () {});
        })(imgs[j]);
      }
    } catch (e) { /* ignore */ }
  }

  /* ------------------------------------------------------------------ *
   *  동작 — 열기 / 닫기 / 탭 / 방 / 액션
   * ------------------------------------------------------------------ */
  function applyMockMode() {
    state.mock = isMock();
  }

  async function openApp(opts) {
    opts = opts || {};
    stopRoomPoll(); stopListPoll();
    injectStyle();
    ensureRoot();
    ensureToast();
    applyMockMode();
    state.lang = state.lang || detectLang();
    state.open = true;
    document.body.classList.add('ch3-open');
    if (opts.tab) {
      if (opts.tab === 'groups' && !chatMeetAllowed()) { if (state.tab === 'groups') state.tab = 'friends'; toast(t('groupPremOnly')); }
      else state.tab = opts.tab;
    }
    if (opts.roomId) { state.view = 'room'; state.roomId = opts.roomId; } else { state.view = 'tabs'; state.roomId = null; }
    var root0 = ensureRoot();
    root0.hidden = false;
    /* v372 ⚡ 캐시 화면을 0ms 에 먼저 그린다 — '불러오는 중…'으로 막지 않는다 */
    var hasData = false;
    try { hasData = hydrateFromCache(); } catch (eH0) { hasData = false; }
    if (hasData) {
      if (state.view === 'room' && state.roomId && !state.room) {
        var rc0 = null; try { rc0 = roomCacheOf(state.roomId); } catch (eRC) {}
        if (rc0 && rc0.room) { state.room = rc0.room; state.messages = (rc0.items || []).slice(); }
      }
      render();
    } else {
      root0.innerHTML = '<main class="ch3-main"><div class="ch3-empty" style="padding-top:60px">' + esc(t('loading')) + '</div></main>';
    }
    await loadAll();
    try { v369SeenUnread = unreadSnapshot(); } catch (eU0) {}
    if (state.view === 'room' && state.roomId) await openRoom(state.roomId, true);
    render();
    if (launcherEl) { var __v357cyc2 = false; try { __v357cyc2 = !!(window.jb356Ch3 && typeof window.jb356Ch3.isModeCycle === 'function' && window.jb356Ch3.isModeCycle()); } catch (eCyc2) {} if (!__v357cyc2) launcherEl.hidden = true; }
    /* v369: 실시간 폴링 시작 + FCM 푸시 토큰 등록 보장 */
    try { syncPolls(); } catch (ePoll0) {}
    try { ensurePushRegistered(); } catch (ePush0) {}
  }

  function closeApp() {
    stopRoomPoll(); stopListPoll();
    state.open = false;
    state.view = 'tabs'; state.roomId = null; state.sheet = null;
    try { window.__v363ReturnToAdd = ''; window.__v363ReturnAt = 0; } catch (eR3) {}
    try { document.body.classList.remove('ch3-open'); } catch (e) {}
    if (rootEl) rootEl.hidden = true;
    if (launcherEl) launcherEl.hidden = !!(window.JB_CH3_HIDE_LAUNCHER);
    try {
      if (location.hash === '#messenger') history.replaceState(null, '', location.pathname + location.search);
    } catch (e2) {}
  }

  async function openRoom(roomId, silent) {
    stopRoomPoll(); stopListPoll();
    state.view = 'room';
    state.roomId = roomId;
    state.sheet = null;
    state.room = null;
    state.messages = [];
    var cached0 = null;
    try { cached0 = roomCacheOf(roomId); } catch (eRC1) {}
    if (cached0 && cached0.room) { state.room = cached0.room; state.messages = (cached0.items || []).slice(); }
    if (!silent || cached0) render();
    try {
      var res = await api().getMessages(roomId);
      state.room = res.room;
      state.messages = res.items || [];
      try { saveRoomCache(roomId, state.room, state.messages); } catch (eSC) {}
      var myId = (state.profile && state.profile.userId) || 'me';
      if (state.room && state.room.state !== 'request' && !state.room.left) {
        try { await api().readRoom(roomId); state.room.unread = 0; state.messages.forEach(function (m) { if (m.from !== myId) { /* read */ } }); } catch (eR) {}
        /* 목록의 안읽음도 0으로 */
        for (var i = 0; i < state.rooms.length; i++) if (state.rooms[i].roomId === roomId) { state.rooms[i].unread = 0; }
      }
      if (!silent) { render(); scrollRoomToBottom(); }
      else { scrollRoomToBottom(); }
      /* v369: 방 열림 동안 4초 간격 증분 폴링 */
      try { syncPolls(); } catch (ePoll1) {}
    } catch (e) {
      toast(errMsg(e));
      state.view = 'tabs';
      state.roomId = null;
      render();
      try { syncPolls(); } catch (ePoll2) {}
    }
  }

  async function reloadRoom(keepScroll) {
    if (!state.roomId) return;
    try {
      var res = await api().getMessages(state.roomId);
      state.room = res.room;
      state.messages = res.items || [];
      render();
      if (!keepScroll) scrollRoomToBottom();
    } catch (e) { toast(errMsg(e)); }
  }

  /* ------------------------------------------------------------------ *
   *  v369 실시간 반영 — 폴링 (mock 모드에선 안 함) · 낙관적 말풍선 · 앱 안 알림
   *    · 대화방 열림: 4초 간격 GET /ch3/rooms/:id/messages?since=<마지막 seq>&limit=50
   *    · 목록·배지: 탭 화면 12초 간격 GET /ch3/rooms · 친구 탭이면 15초 간격 GET /ch3/friends/requests
   *    · 방 닫기 · 앱 닫기 · document.hidden · visibilitychange 에서 타이머 정리 (타이머는 하나만)
   * ------------------------------------------------------------------ */
  var POLL_ROOM_MS = 1500, POLL_LIST_MS = 12000, POLL_REQ_MS = 15000;   /* v372: 대화방 4초 → 1.5초 */
  var roomPollTimer = 0, listPollTimer = 0, reqPollTimer = 0;
  var roomPollBusy = false, listPollBusy = false, reqPollBusy = false;
  var v369SeenUnread = null;

  function canPollNow() { try { return !!(state.open && !isMock() && !document.hidden); } catch (e) { return false; } }
  function stopRoomPoll() { if (roomPollTimer) { try { clearInterval(roomPollTimer); } catch (e) {} roomPollTimer = 0; } roomPollBusy = false; }
  function stopListPoll() {
    if (listPollTimer) { try { clearInterval(listPollTimer); } catch (e) {} listPollTimer = 0; }
    if (reqPollTimer) { try { clearInterval(reqPollTimer); } catch (e) {} reqPollTimer = 0; }
    if (friendsPollTimer) { try { clearInterval(friendsPollTimer); } catch (eF) {} friendsPollTimer = 0; }
    listPollBusy = false; reqPollBusy = false; friendsPollBusy = false;
  }
  function syncPolls() {
    /* v390 ⚡ 탭을 오갈 때마다 타이머를 해제·재생성하지 않는다 — 같은 구성이면 그대로 두고, 필요한 것만 켜고 끈다 */
    if (!canPollNow()) { stopRoomPoll(); stopListPoll(); return false; }
    if (state.view === 'room' && state.roomId) {
      if (listPollTimer || reqPollTimer || friendsPollTimer) stopListPoll();
      if (!roomPollTimer) roomPollTimer = setInterval(function () { pollRoomOnce(); }, POLL_ROOM_MS);
      return true;
    }
    if (state.view === 'tabs') {
      if (roomPollTimer) stopRoomPoll();
      if (!listPollTimer) listPollTimer = setInterval(function () { pollListOnce(); }, POLL_LIST_MS);
      /* v389 66-15: BeeChat 이 열려 있는 동안 15초마다 가벼운 친구 목록 폴링(바뀔 때만 재렌더) */
      if (!friendsPollTimer) friendsPollTimer = setInterval(function () { pollFriendsOnce(); }, FRIENDS_POLL_MS);
      if (state.tab === 'friends') {
        if (!reqPollTimer) reqPollTimer = setInterval(function () { pollReqOnce(); }, POLL_REQ_MS);
      } else if (reqPollTimer) { try { clearInterval(reqPollTimer); } catch (eCqr) { } reqPollTimer = 0; reqPollBusy = false; }
      return true;
    }
    stopRoomPoll(); stopListPoll();
    return false;
  }
  function maxMsgSeq() {
    var mx = 0;
    for (var i = 0; i < state.messages.length; i++) { var s = Number(state.messages[i] && state.messages[i].seq) || 0; if (s > mx) mx = s; }
    return mx;
  }
  /* 중복 id/seq 를 빼고 새 메시지만 append (서버 seq 오름차순 유지) */
  function appendMessages(items) {
    var added = 0, seenId = {}, seenSeq = {};
    for (var i = 0; i < state.messages.length; i++) {
      var ex = state.messages[i]; if (!ex) continue;
      if (ex.id) seenId[String(ex.id)] = 1;
      var sq0 = Number(ex.seq) || 0; if (sq0 > 0) seenSeq[sq0] = 1;
    }
    for (var j = 0; j < (items || []).length; j++) {
      var m = items[j]; if (!m) continue;
      var mid = String(m.id || ''), sq = Number(m.seq) || 0;
      if ((mid && seenId[mid]) || (sq > 0 && seenSeq[sq])) continue;
      state.messages.push(m); added++;
      if (mid) seenId[mid] = 1; if (sq > 0) seenSeq[sq] = 1;
    }
    if (added) {
      var allSeq = true;
      for (var k = 0; k < state.messages.length; k++) if ((Number(state.messages[k] && state.messages[k].seq) || 0) <= 0) { allSeq = false; break; }
      if (allSeq) state.messages.sort(function (a, b) { return (Number(a.seq) || 0) - (Number(b.seq) || 0); });
    }
    return added;
  }
  function isMsgsAtBottom() {
    try { var m = $('ch3Msgs'); if (!m) return true; return (m.scrollHeight - m.scrollTop - m.clientHeight) < 90; } catch (e) { return true; }
  }
  function messagesInnerHtml() {
    var r = state.room;
    if (!r) return '';
    if (!state.messages.length) return '<div class="ch3-empty">' + esc(t('messagePlaceholder')) + '</div>';
    var myId = (state.profile && state.profile.userId) || 'me';
    var html = '<div class="ch3-daysep">' + esc(t('chats')) + '</div>';
    for (var i = 0; i < state.messages.length; i++) html += messageHtml(state.messages[i], r, myId);
    return html;
  }
  /* 메시지 목록만 다시 그린다 — 입력창(textarea) 노드·포커스·키보드는 그대로 (v369 보내기 지연 수정) */
  function paintRoomMessages() {
    var host = $('ch3Msgs'); if (!host) return false;
    host.innerHTML = messagesInnerHtml();
    try { if (window.jb347Ch3 && typeof window.jb347Ch3.paintRoomTranslations === 'function') window.jb347Ch3.paintRoomTranslations(); } catch (e0) {}
    try { ensurePreviews(); } catch (e1) {}
    return true;
  }
  /* v369: 앱 안 알림 — state.notifyMode(sound/vibrate/silent) · 방별 알림 · 전체 알림 존중 */
  /* v379 ⑩: 지금 화면에 띄워 보고 있는 그 대화방인가 — 맞으면 알림음·진동·상단 배너를 모두 울리지 않는다 */
  function viewingRoomNow(rid) {
    try {
      var id = String(rid || ''); if (!id) return false;
      if (typeof document !== 'undefined' && document && document.hidden) return false;
      /* v426 166: BeeChat 일반 방 외에 예약 대화방(#v381RoomModal)을 같은 방으로 열어 보고 있으면 알림음·진동을 울리지 않는다 */
      try {
        var rmv = document.getElementById('v381RoomModal');
        if (rmv && !rmv.hidden && window.jb381 && jb381.room && typeof jb381.room.state === 'function') {
          var rsv = jb381.room.state();
          if (rsv && String(rsv.roomId || '') === id) return true;
        }
      } catch (eRV) { }
      if (!state.open || state.view !== 'room' || String(state.roomId || '') !== id) return false;
      var root = $('ch3App'); if (root && root.hidden) return false;
      return true;
    } catch (e) { return false; }
  }
  function notifyIncoming(roomId, title, body, msgId) {
    try {
      if (state.allNotify === false) return false;
      var rid = String(roomId || '');
      /* v379 ⑩: 같은 방을 보고 있는 중이면 알림음·진동 없음 (메시지는 말풍선으로 이미 보인다) */
      if (viewingRoomNow(rid)) return false;
      if (rid) {
        for (var i = 0; i < (state.rooms || []).length; i++) {
          var r = state.rooms[i];
          if (r && r.roomId === rid && (r.muted || r.notify === false || r.state === 'request')) return false;
        }
        if (state.room && state.room.roomId === rid && (state.room.muted || state.room.notify === false || state.room.state === 'request')) return false;
      }
      var mode = state.notifyMode || 'sound';
      var ok = false;
      try { if (window.jb342 && typeof window.jb342.notifyInApp === 'function') ok = !!window.jb342.notifyInApp(mode, String(title || 'BeeChat'), String(body || ''), String(msgId || '')); } catch (e2) {}
      if (!ok) { try { var B = window.AndroidBridge; if (B && typeof B.beechatNotifyInApp === 'function') ok = !!B.beechatNotifyInApp(mode, String(title || 'BeeChat'), String(body || ''), String(msgId || '')); } catch (e3) {} }
      if (!ok) {
        /* 웹(브라우저) 폴백: 소리 = 부드러운 WebAudio 2음 차임 · 진동 = navigator.vibrate
           v398 96번: 날카로운 고음 → 중음대 따뜻한 2음(523Hz → 659Hz) · 어택 0.02s · 페이드아웃 0.35s · gain 0.045 */
        if (mode === 'sound') { try { var AC = window.AudioContext || window.webkitAudioContext; if (AC) { var ctx = new AC(); var t0c = ctx.currentTime + 0.01; var ts = [[523.25, 0, 0.35], [659.25, 0.16, 0.38]]; for (var ci = 0; ci < ts.length; ci++) { (function (fq, st, du) { var o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sine'; try { o.frequency.setValueAtTime(fq, t0c + st); } catch (eF0) { o.frequency.value = fq; } try { g.gain.setValueAtTime(0.0001, t0c + st); g.gain.linearRampToValueAtTime(0.045, t0c + st + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0c + st + du); } catch (eG0) { g.gain.value = 0.045; } o.connect(g); g.connect(ctx.destination); o.start(t0c + st); o.stop(t0c + st + du + 0.03); })(ts[ci][0], ts[ci][1], ts[ci][2]); } setTimeout(function () { try { ctx.close(); } catch (e4) {} }, 1000); } } catch (e5) {} }
        if (mode !== 'silent') { try { if (navigator.vibrate) navigator.vibrate(mode === 'vibrate' ? 260 : [120, 80, 120]); } catch (e6) {} }
      }
      return true;
    } catch (e) { return false; }
  }
  /* v379: 읽음 상태 서명 — 상대가 읽기만 해도(새 메시지 0개) 말풍선의 읽음 숫자(1)를 다시 그리기 위해 비교한다 */
  function roomReadSig(rm) {
    try {
      if (!rm || typeof rm !== 'object') return '';
      return JSON.stringify({
        reads: serverReadsOf(rm) || null,
        lastReadSeq: (rm.lastReadSeq != null ? Number(rm.lastReadSeq) : null),
        lastReadBy: String(rm.lastReadBy || '')
      });
    } catch (e) { return ''; }
  }
  async function pollRoomOnce() {
    if (roomPollBusy || !canPollNow() || state.view !== 'room' || !state.roomId) return 0;
    var rid = state.roomId;
    roomPollBusy = true;
    try {
      var since = maxMsgSeq();
      var prevReadSig = roomReadSig(state.room);
      var res = await api().getMessagesSince(rid, since);
      if (state.view !== 'room' || state.roomId !== rid) return 0;
      if (res && res.room && typeof res.room === 'object') {
        if (!state.room) state.room = res.room;
        else { for (var k in res.room) if (Object.prototype.hasOwnProperty.call(res.room, k)) { if (k !== 'peer' || !state.room.peer) state.room[k] = res.room[k]; } }
      }
      var items = (res && res.items) || [];
      var added = appendMessages(items);
      /* v379 P0: 새 메시지가 없어도 reads/lastReadSeq 가 바뀌었으면 반드시 다시 그린다 (읽음 1 해제) */
      var readChanged = (roomReadSig(state.room) !== prevReadSig);
      if (added > 0 || readChanged) {
        var myId = (state.profile && state.profile.userId) || 'me';
        var host = $('ch3Msgs');
        var atBottom = isMsgsAtBottom();
        var keepTop = host ? host.scrollTop : 0;
        paintRoomMessages();
        if (added > 0 && atBottom) scrollRoomToBottom();
        else if (!atBottom && host) { try { host.scrollTop = keepTop; } catch (eS) {} }
        if (added > 0) {
          for (var a = 0; a < state.rooms.length; a++) if (state.rooms[a].roomId === rid) state.rooms[a].unread = 0;
          if (state.room) state.room.unread = 0;
          if (state.room && state.room.state !== 'request' && !state.room.left) { try { await api().readRoom(rid); } catch (eR) {} }
          var lastOther = null;
          for (var i = items.length - 1; i >= 0; i--) { var m = items[i]; if (m && m.from !== myId) { lastOther = m; break; } }
          if (lastOther) {
            var body = String(lastOther.text || '');
            if (!body) body = lastOther.type === 'location' ? t('locPreview') : (lastOther.type === 'image' ? '📷' : (lastOther.type === 'file' ? '📎' : t('newMsgPreview')));
            notifyIncoming(rid, (state.room && state.room.name) || lastOther.fromName || 'BeeChat', body, lastOther.id || String(lastOther.seq || ''));
          }
        } else if (state.room) {
          state.room.unread = 0;
        }
      }
      return added;
    } catch (e) { /* 폴링 실패는 조용히 다음 주기에 다시 */ }
    finally { roomPollBusy = false; }
    return 0;
  }
  function roomsSig() { try { return JSON.stringify({ items: state.rooms || [], counts: state.counts || {} }); } catch (e) { return ''; } }
  function unreadSnapshot() {
    var o = {};
    for (var i = 0; i < (state.rooms || []).length; i++) { var r = state.rooms[i]; if (r && r.roomId) o[r.roomId] = Number(r.unread) || 0; }
    return o;
  }
  function alertUnreadIncrease(prev) {
    if (!prev) return;
    for (var i = 0; i < (state.rooms || []).length; i++) {
      var r = state.rooms[i]; if (!r || !r.roomId) continue;
      var now = Number(r.unread) || 0, was = (prev[r.roomId] == null) ? 0 : Number(prev[r.roomId]);
      if (now > was && !(state.view === 'room' && state.roomId === r.roomId)) {
        var lm = r.lastMessage || {};
        notifyIncoming(r.roomId, r.name || 'BeeChat', String(lm.preview || t('newMsgPreview')), 'unread:' + r.roomId + ':' + now);
      }
    }
  }
  async function pollListOnce() {
    if (listPollBusy || !canPollNow() || state.view !== 'tabs') return;
    listPollBusy = true;
    try {
      var before = roomsSig(), prevUnread = v369SeenUnread;
      var r = await api().getRooms();
      if (state.view !== 'tabs') return;
      state.rooms = (r && r.items) || [];
      state.counts = (r && r.counts) || { requests: 0, unread: 0 };
      alertUnreadIncrease(prevUnread);
      v369SeenUnread = unreadSnapshot();
      if (roomsSig() !== before) render();
    } catch (e) {}
    finally { listPollBusy = false; }
  }
  function reqSig() { try { return JSON.stringify((state.requests || []).map(function (q) { return { u: q.userId, n: q.nickname }; })); } catch (e) { return ''; } }
  async function pollReqOnce() {
    if (reqPollBusy || !canPollNow() || state.view !== 'tabs' || state.tab !== 'friends') return;
    reqPollBusy = true;
    try {
      var beforeSig = reqSig(), beforeIds = {};
      for (var i = 0; i < (state.requests || []).length; i++) beforeIds[String(state.requests[i].userId || '')] = 1;
      var r = await api().getFriendRequests();
      if (state.view !== 'tabs' || state.tab !== 'friends') return;
      var items = (r && r.items) || [];
      var freshReq = null;
      for (var j = 0; j < items.length; j++) { var u = String(items[j] && items[j].userId || ''); if (u && !beforeIds[u]) { freshReq = items[j]; break; } }
      state.requests = items;
      for (var k = 0; k < items.length; k++) { var pr = items[k] && items[k].profile ? items[k].profile : items[k]; if (pr && pr.userId) state.profileCache[pr.userId] = items[k].profile || items[k]; }
      if (freshReq) { var fp = freshReq.profile || {}; toast('BeeChat · ' + t('friendReqNew') + (fp.nickname ? ' (' + fp.nickname + ')' : '')); notifyIncoming('', 'BeeChat', t('friendReqNew'), 'freq:' + String(freshReq.userId || '')); }
      if (reqSig() !== beforeSig) render();
    } catch (e) {}
    finally { reqPollBusy = false; }
  }
  /* v369: 앱 시작·로그인 직후 FCM 토큰 등록 — 6시간에 한 번만 시도 */
  function ensurePushRegistered() {
    if (isMock()) return false;
    try {
      var LS_REG = 'jb369_push_reg_at';
      var last = Number(lsGet(LS_REG) || 0);
      if (last && (Date.now() - last) < 6 * 3600 * 1000) return false;
      if (!(window.jb342 && typeof window.jb342.registerPush === 'function')) return false;
      var tok = '';
      try { tok = window.jb342.fcmToken(); } catch (eT) {}
      if (!tok) return false;
      lsSet(LS_REG, String(Date.now()));
      Promise.resolve(window.jb342.registerPush(apiToken())).then(function (r) { if (!r || !r.ok) { try { localStorage.removeItem(LS_REG); } catch (e0) {} } }, function () { try { localStorage.removeItem(LS_REG); } catch (e1) {} });
      return true;
    } catch (e) { return false; }
  }
  function goRoomBack() {
    /* v369: 방 ◀ → 목록 탭 (roomBack 버튼 · 하드웨어 back 이 같은 함수를 쓴다) */
    stopRoomPoll();
    state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = [];
    refreshRooms().then(function () { try { v369SeenUnread = unreadSnapshot(); } catch (eU) {} render(); syncPolls(); });
    render();
    syncPolls();
  }
  /* v369: ◀ 뒤로가기 한 칸 — 시트를 닫거나 대화방 → 목록으로. 처리했으면 true */
  function backAction() {
    if (!state.open) return false;
    if (state.sheet) {
      var wasPE1 = !!(state.sheet && state.sheet.type === 'profileEdit');
      state.sheet = null;
      if (wasPE1) returnToAddAfterProfile();
      render(); return true;
    }
    if (state.view === 'room') { goRoomBack(); return true; }
    return false;
  }

  /* v390 ⚡ 탭 전환 지연 수정 — 전에는 switchTab 이 refreshRooms()(네트워크)를 await 한 뒤에야 render() 해서
     응답이 올 때까지 화면이 그대로였다 (서버가 느리면 탭 전환이 그만큼 늦어짐).
     이제 캐시된 state 로 같은 프레임에 먼저 그리고, 응답으로 목록·배지가 실제로 바뀌었을 때만 다시 그린다. */
  function listSig() {
    try {
      var p = [], rs = state.rooms || [];
      for (var i = 0; i < rs.length; i++) {
        var r = rs[i]; if (!r) continue;
        p.push([r.roomId, r.type, r.state, r.left ? 1 : 0, r.lastAt || 0, Number(r.unread) || 0, r.name || '',
          r.lastMessage ? ((r.lastMessage.preview || '') + '|' + (r.lastMessage.at || 0)) : '', r.memberCount || 0]);
      }
      var fr = state.friends || [], fq = [], rq = state.requests || [];
      for (var j = 0; j < fr.length; j++) if (fr[j]) fq.push([fr[j].userId, fr[j].nickname || '', fr[j].avatar ? 1 : 0, friendAlias(fr[j].userId), friendFav(fr[j].userId) ? 1 : 0]);
      for (var k = 0; k < rq.length; k++) if (rq[k]) p.push(['q', rq[k].userId || rq[k]]);
      return JSON.stringify([p, fq, state.counts && state.counts.requests, state.counts && state.counts.unread]);
    } catch (eLs) { return ''; }
  }
  async function switchTab(tab) {
    /* v378 ②: 자동 예약 탭 — 이제 토스트만 띄우지 않고 「업데이트 예정」 안내 탭으로 전환한다 */
    if (tab === 'autoreserve') {
      stopRoomPoll(); stopListPoll();
      state.tab = 'autoreserve'; state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = [];
      render();
      return;
    }
    /* v345 🤝 단체방 — 오픈 스위치가 꺼져 있으면 무료는 진입 차단 + PRO 안내 토스트 */
    if (tab === 'groups' && !chatMeetAllowed()) { toast(t('groupPremOnly')); return; }
    state.tab = tab; state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = [];
    /* v390 ⚡ await 없이 먼저 그린다 — 탭 강조·목록이 클릭한 그 프레임에 바뀐다 */
    render();
    var sig0 = listSig();
    await refreshRooms();
    /* v389 66-15: 친구 탭 진입/복귀 시 서버 친구 목록 강제 동기화 */
    if (tab === 'friends') { try { await syncFriendsNow({ force: true }); } catch (eFS) { } }
    try { v369SeenUnread = unreadSnapshot(); } catch (eU2) {}
    /* 응답이 새 내용을 가져왔을 때만 다시 그린다 (같으면 DOM 재조립 0회) */
    if (state.open && state.view === 'tabs' && state.tab === tab && listSig() !== sig0) render();
    try { syncPolls(); } catch (ePoll3) {}
  }

  function onPinShortcut() {
    /* v356 P0: jb342.pinMessengerShortcut() → AndroidBridge.pinMessengerShortcut() → AndroidNative 순서로 연결 */
    var called = false;
    try {
      if (window.jb342 && typeof window.jb342.pinMessengerShortcut === 'function') {
        var r342 = window.jb342.pinMessengerShortcut();
        /* v372: 이미 홈 화면에 고정돼 있으면 중복 생성하지 않고 단일 토스트만 */
        if (r342 === 'already_pinned') { toast(t('pinAlready')); return; }
        if (r342 !== false && r342 !== 'unavailable' && r342 !== 'web' && r342 !== 'failed' && r342 !== '') called = true;
      }
    } catch (e342) { called = false; }
    if (!called) {
      try {
        if (window.AndroidBridge && typeof window.AndroidBridge.pinMessengerShortcut === 'function') {
          var rB = window.AndroidBridge.pinMessengerShortcut();
          if (rB !== '' && rB !== 'unavailable' && rB != null) called = true;
        }
      } catch (eB) { called = false; }
    }
    if (!called) {
      try {
        if (window.AndroidNative && typeof window.AndroidNative.pinMessengerShortcut === 'function') {
          window.AndroidNative.pinMessengerShortcut();
          called = true;
        }
      } catch (e) { called = false; }
    }
    if (called) toast(t('pinRequested'));
    else toast(t('pinUnavailable'));
  }

  /* v377 ⑦: 친구 추가(QR)에서 연 프로필 편집 시트를 닫으면 친구 추가 창으로 복귀 */
  function returnToAddAfterProfile() {
    try {
      if (!window.jb363Add || typeof window.jb363Add.takeReturnTab !== 'function') return false;
      var tab = window.jb363Add.takeReturnTab();
      if (!tab) return false;
      if (typeof window.jb363Add.open === 'function') window.jb363Add.open(tab === 'card' ? 'card' : 'qr');
      return true;
    } catch (eRA) { return false; }
  }
  function sheetClose() {
    var wasPE = !!(state.sheet && state.sheet.type === 'profileEdit');
    state.sheet = null;
    if (wasPE) returnToAddAfterProfile();
    render();
  }

  async function sendTextAction() {
    if (state.busy || !state.roomId || !state.room) return;
    var inp = $('ch3Input');
    /* v372: 한글 IME 조합 중인 글도 inp.value 에 들어 있으므로 value 우선, 비면 초안(state.drafts) 사용 */
    var text = inp ? String(inp.value || '') : '';
    if (!text.trim()) text = String(state.drafts[state.roomId] || '');
    text = text.trim();
    if (!text) return;
    var rid = state.roomId;
    var wasRequest = state.room.state === 'request' && state.room.requestFor === ((state.profile && state.profile.userId) || 'me');
    /* v374 ⚡ 낙관적(optimistic) 전송 — 누른 즉시 0ms 에 말풍선 먼저 표시(⏳) → 응답 오면 실제 메시지로 교체 */
    var tmpId = 'v374tmp_' + Date.now().toString(36) + Math.floor(Math.random() * 9999).toString(16);
    var tmpMsg = { id: tmpId, from: 'me', type: 'text', text: text, at: Date.now(), pending: true, roomId: rid };
    try {
      state.messages.push(tmpMsg);
      state.drafts[rid] = '';
      if (inp) { try { inp.value = ''; } catch (eIv) { } }
      paintRoomMessages();
      scrollRoomToBottom();
      try { requestAnimationFrame(scrollRoomToBottom); } catch (eRa0) { }
    } catch (eOpt) { }
    function settleTmp(real, failed) {
      try {
        for (var ti = 0; ti < state.messages.length; ti++) {
          if (state.messages[ti] && state.messages[ti].id === tmpId) {
            if (real) { state.messages[ti] = real; }
            else if (failed) { state.messages.splice(ti, 1); }   /* v374: 실패한 ⏳ 말풍선은 지우고 입력창 글을 되돌린다 */
            else { state.messages[ti].pending = false; }
            return true;
          }
        }
      } catch (eSt) { }
      return false;
    }
    state.busy = true;
    try {
      var res = await api().sendMessage(rid, { text: text });
      if (res && res.ok) {
        if (res.promoted || (wasRequest && res.roomState === 'accepted')) {
          state.busy = false;
          state.drafts[rid] = '';
          toast(t('requestAcceptedToast'));
          state.sheet = null;
          await switchTab('chats');
          if (res.promoted) await refreshRooms();
          render();
          return;
        }
        state.busy = false;
        /* v369 낙관적 표시 — 응답의 message 를 바로 말풍선에 붙이고, 입력창(textarea)·포커스·키보드는 그대로 둔다.
           reloadRoom() 전체 재렌더를 하지 않으므로 보내기 버튼의 1~2초 지연·포커스 풀림이 없다. */
        var msg = res.message || null;
        if (!msg) { settleTmp(null, false); state.focusInput = true; await reloadRoom(false); return; }
        if (msg.roomId == null) msg.roomId = rid;
        /* v374: ⏳ 임시 말풍선 자리에 실제 메시지를 바로 꽂는다 */
        var settled = settleTmp(msg, false);
        var dup = settled;
        for (var i = 0; i < state.messages.length; i++) {
          var ex = state.messages[i];
          if (ex === msg) continue;   /* 방금 꽂은 실제 메시지 자신은 건너뛴다 */
          if (ex && ex.id !== tmpId && ((msg.id && ex.id === msg.id) || (Number(msg.seq) > 0 && Number(ex.seq) === Number(msg.seq)))) { dup = true; if (settled) { try { state.messages.splice(i, 1); i--; } catch (eD) { } } break; }
        }
        if (!dup) state.messages.push(msg);
        var atMs = Number(msg.at) || Date.now();
        var lastPrev = String(msg.text || text || '');
        if (!lastPrev) lastPrev = (msg.type === 'location') ? t('locPreview') : (msg.type === 'image' ? '📷' : '📎');
        if (state.room) { state.room.seq = Math.max(Number(state.room.seq) || 0, Number(res.seq) || Number(msg.seq) || 0); state.room.lastMessage = { from: msg.from || 'me', type: msg.type || 'text', preview: lastPrev, at: atMs, seq: Number(msg.seq) || 0 }; state.room.lastAt = atMs; }
        for (var j = 0; j < state.rooms.length; j++) {
          if (state.rooms[j].roomId === rid) { state.rooms[j].lastMessage = { from: msg.from || 'me', type: msg.type || 'text', preview: lastPrev, at: atMs, seq: Number(msg.seq) || 0 }; state.rooms[j].lastAt = atMs; state.rooms[j].unread = 0; }
        }
        state.drafts[rid] = '';
        if (inp) { try { inp.value = ''; } catch (eI) {} try { if (document.activeElement !== inp) inp.focus(); } catch (eF) {} }
        else state.focusInput = true;
        paintRoomMessages();
        scrollRoomToBottom();
        try { requestAnimationFrame(scrollRoomToBottom); } catch (eRA) {}
        return;
      } else {
        settleTmp(null, true); try { paintRoomMessages(); } catch (eP0) { }
        if (inp && !String(inp.value || '').trim()) { try { inp.value = text; } catch (eR1) { } }
        toast(errMsg(res));
      }
    } catch (e) {
      settleTmp(null, true); try { paintRoomMessages(); } catch (eP1) { }
      if (inp && !String(inp.value || '').trim()) { try { inp.value = text; } catch (eR2) { } }
      toast(errMsg(e));
    }
    state.busy = false;
    /* 실패 — 입력창 글은 그대로 남는다 (바로 다시 보낼 수 있게) */
  }

  async function sendContactAction(uid) {
    if (!uid) return;
    try {
      var res = await api().sendContactCard(uid);
      if (res && res.ok) {
        toast(t('cardSent'));
        state.sheet = null;
        await refreshRooms();
        await openRoom(res.roomId || state.roomId);
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  async function acceptRequestAction(rid) {
    try {
      var res = await api().acceptRoom(rid);
      if (res && res.ok) {
        toast(t('requestAcceptedToast'));
        await switchTab('chats');
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  async function joinRoomAction(rid) {
    try {
      var res = await api().joinRoom(rid);
      if (res && res.ok) {
        toast(t('joined'));
        if (state.view === 'room' && state.roomId === rid) await reloadRoom(true);
        await refreshRooms();
        render();
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  async function toggleMuteAction(rid) {
    var room = null;
    for (var i = 0; i < state.rooms.length; i++) if (state.rooms[i].roomId === rid) room = state.rooms[i];
    if (!room) return;
    if (room.left) { toast(t('notifyOff')); return; }
    if (room.state === 'request') { toast(t('requestBanner')); return; }
    try {
      var res = await api().muteRoom(rid, !room.muted);
      if (res && res.ok) {
        room.muted = !!res.muted; room.notify = !!res.notify;
        if (state.room && state.room.roomId === rid) { state.room.muted = room.muted; state.room.notify = room.notify; }
        toast(room.notify ? t('notifyOn') : t('notifyOff'));
        render();
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  async function openProfileCard(uid) {
    if (!uid) return;
    state.sheet = { type: 'profileCard' };
    state.sheetData = { uid: uid };
    render();
  }

  async function sendRecFriend(uid) {
    if (!uid) return;
    try {
      var res = await api().requestFriend(uid);
      if (res && res.ok) {
        state.requested[uid] = true;
        toast(t('toastFriendRequested'));
        state.sheet = null;
        await loadAll();
        render();
      } else {
        if (res && res.error === 'conflict') toast(res.detail === 'already_requested' ? t('friendRequestExists') : t('cannotRequest'));
        else toast(errMsg(res));
      }
    } catch (e) {
      if (e && e.code === 'conflict') toast(e.detail === 'already_requested' ? t('friendRequestExists') : t('cannotRequest'));
      else toast(errMsg(e));
    }
  }

  async function handleFilePicked(file, kind) {
    if (!file || !state.roomId) return;
    var isImg = kind === 'image' || /^image\//.test(file.type || '');
    if (isImg && file.size > 5 * 1024 * 1024) { toast(t('photoTooBig')); return; }
    if (!isImg && file.size > 10 * 1024 * 1024) { toast(t('fileTooBig')); return; }
    toast(t('sending'));
    var dataUrl = await new Promise(function (resolve) {
      try {
        var fr = new FileReader();
        fr.onload = function () { resolve(String(fr.result || '')); };
        fr.onerror = function () { resolve(''); };
        fr.readAsDataURL(file);
      } catch (e) { resolve(''); }
    });
    if (!dataUrl) { toast(t('uploadFail')); return; }
    try {
      var up = await api().uploadFile({ name: file.name || 'file', mime: file.type || '', size: file.size || 0, dataUrl: dataUrl, kind: isImg ? 'image' : 'file' });
      if (!up || !up.ok) { toast(errMsg(up)); return; }
      var f = up.file || up;
      if ((f.kind || '') === 'image') state.previews[f.id] = dataUrl;
      var res = await api().sendMessage(state.roomId, { type: (f.kind === 'image' ? 'image' : 'file'), fileId: f.id });
      if (res && res.ok) {
        if (res.promoted) { toast(t('requestAcceptedToast')); state.sheet = null; await switchTab('chats'); return; }
        await reloadRoom(false);
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  /* ------------------------------------------------------------------ *
   *  이벤트 (위임)
   * ------------------------------------------------------------------ */
  function onRootClick(ev) {
    var target = ev.target;
    var node = target && target.closest ? target.closest('[data-act]') : null;
    if (!node) return;
    var act = node.getAttribute('data-act');
    if (act === 'sheetStop') { return; }
    if (act === 'sheetBackdrop') { if (target === node) { sheetClose(); } return; }
    if (act === 'close') { closeApp(); return; }
    if (act === 'openSettings') { ev.preventDefault(); state.sheet = { type: 'settings' }; render(); return; }
    if (act === 'pinShortcut') { ev.preventDefault(); onPinShortcut(); return; }
    if (act === 'tab') { ev.preventDefault(); switchTab(node.getAttribute('data-tab') || 'friends'); return; }
    /* v366 (#26~#34) */
    if (act === 'recDismiss') { ev.preventDefault(); ev.stopPropagation(); recDismiss(node.getAttribute('data-uid')); return; }
    if (act === 'reqDismiss') { ev.preventDefault(); ev.stopPropagation(); dismissRequest(node.getAttribute('data-rid')); return; }
    if (act === 'toggleAllNotify') { ev.preventDefault(); toggleAllNotify(); return; }
    if (act === 'openMyTickets') { ev.preventDefault(); state.sheet = { type: 'tickets' }; render(); return; }
    if (act === 'ticketBuy') { ev.preventDefault(); toast(t('ticketBuySoon')); return; }
    if (act === 'settingsEditId') { ev.preventDefault(); openIdEdit(); return; }
    if (act === 'v366RoomMore') { ev.preventDefault(); if (window.jb366UI && typeof window.jb366UI.roomMenu === 'function') window.jb366UI.roomMenu(); return; }
    if (act === 'sheetClose') { ev.preventDefault(); sheetClose(); return; }
    if (act === 'openMyProfile') { ev.preventDefault(); state.avatarDraft = null; state.sheet = { type: 'profileEdit' }; render(); return; }
    if (act === 'openProfileCard') { openProfileCard(node.getAttribute('data-uid')); return; }
    if (act === 'toggleFavFriend') { ev.preventDefault(); ev.stopPropagation(); toggleFavFriend(node.getAttribute('data-uid')); return; }
    if (act === 'openRoom') { ev.preventDefault(); openRoom(node.getAttribute('data-rid')); return; }
    if (act === 'roomBack') { ev.preventDefault(); goRoomBack(); return; }
    if (act === 'toggleMute') { ev.preventDefault(); ev.stopPropagation(); toggleMuteAction(node.getAttribute('data-rid')); return; }
    if (act === 'joinRoom') { ev.preventDefault(); ev.stopPropagation(); joinRoomAction(node.getAttribute('data-rid')); return; }
    if (act === 'acceptRequest') { ev.preventDefault(); acceptRequestAction(node.getAttribute('data-rid')); return; }
    if (act === 'roomAccept') { ev.preventDefault(); if (state.roomId) acceptRequestAction(state.roomId); return; }
    if (act === 'roomBell') { if (state.roomId) toggleMuteAction(state.roomId); return; }
    if (act === 'roomCall') {
      if (!state.room) return;
      state.sheet = { type: 'call' };
      state.sheetData = state.room.type === 'group' ? { mode: 'group', name: state.room.name, uid: '' } : { mode: 'dm', uid: (state.room.peer && state.room.peer.userId) || '', name: state.room.name };
      render(); return;
    }
    if (act === 'cardCallSheet') {
      var m0 = node.getAttribute('data-mode') || 'dm';
      state.sheet = { type: 'call' };
      state.sheetData = { mode: (m0 === 'interp' ? 'interp' : 'dm'), uid: node.getAttribute('data-uid') || '', name: node.getAttribute('data-name') || '' };
      render(); return;
    }
    if (act === 'roomReport' || act === 'reqReport') {
      state.reportReason = 'spam';
      state.sheet = { type: 'report' };
      var rid = node.getAttribute('data-rid') || state.roomId || '';
      var rep = null;
      for (var i = 0; i < state.rooms.length; i++) if (state.rooms[i].roomId === rid) rep = state.rooms[i];
      state.sheetData = { rid: rid, mode: (act === 'reqReport' ? 'request' : 'room'), uid: (rep && rep.peer && rep.peer.userId) || (state.room && state.room.peer && state.room.peer.userId) || '', name: (rep && rep.name) || (state.room && state.room.name) || '' };
      render(); return;
    }
    if (act === 'roomBlock' || act === 'reqBlock') {
      var buid = node.getAttribute('data-uid') || (state.room && state.room.peer && state.room.peer.userId) || '';
      var broomId = node.getAttribute('data-rid') || state.roomId || '';
      state.sheet = { type: 'block' };
      state.sheetData = { uid: buid, rid: broomId, name: (state.room && state.room.name) || '' };
      render(); return;
    }
    if (act === 'confirmBlock') { doBlock(); return; }
    if (act === 'pickReason') { state.reportReason = node.getAttribute('data-reason') || 'spam'; render(); return; }
    if (act === 'submitReport') { submitReport(); return; }
    if (act === 'recAdd') { sendRecFriend(node.getAttribute('data-uid')); return; }
    if (act === 'recMsg') {
      var uidm = node.getAttribute('data-uid');
      state.sheet = null;
      openDmWith(uidm); return;
    }
    if (act === 'cardChat') { var uidc = node.getAttribute('data-uid'); state.sheet = null; openDmWith(uidc); return; }
    if (act === 'cardSendContact') { sendContactAction(node.getAttribute('data-uid')); return; }
    if (act === 'acceptFriend') { acceptFriendAction(node.getAttribute('data-uid')); return; }
    if (act === 'declineFriend') { declineFriendAction(node.getAttribute('data-uid')); return; }
    if (act === 'toggleDiscoverable') { toggleDiscoverable(); return; }
    if (act === 'setNotifyMode') { setNotifyMode(node.getAttribute('data-mode')); return; }
    if (act === 'previewNotify') { previewNotification(); return; }
    if (act === 'profileSave') { saveProfile(); return; }
    /* v370: 프로필 편집 — 사진 고르기 / 고른 사진 빼기 */
    /* v387 58-8: #v370AvPick 은 <label for="v370AvFile"> — preventDefault 하지 않고 네이티브 label 탭으로 연다(안드로이드 WebView 에서 hidden input.click() 차단 문제) */
    if (act === 'pickAvatar') { try { var avInp0 = $('v370AvFile'); if (avInp0) avInp0.value = ''; } catch (eAv0) {} return; }
    if (act === 'clearAvatar') { ev.preventDefault(); state.avatarDraft = null; render(); return; }
    if (act === 'resetMock') { mockReset(); state.sheet = null; state.requested = {}; loadAll().then(function () { render(); toast(t('demoReset')); }); return; }
    if (act === 'openAttach') { state.sheet = { type: 'attach' }; render(); return; }
    if (act === 'attachPick') { attachPick(node.getAttribute('data-kind')); return; }
    /* v364 📍 위치 공유 — 1:1 첨부 시트 · 친구 프로필 시트 · 위치 카드 · 실시간 공유 중단 (modules/v364-location.js) */
    if (act === 'v364LocPick') { ev.preventDefault(); if (window.jb364Loc && typeof window.jb364Loc.openSheet === 'function') { state.sheet = null; render(); window.jb364Loc.openSheet(state.roomId); } return; }
    if (act === 'v364LocView') { ev.preventDefault(); if (window.jb364Loc && typeof window.jb364Loc.viewFriend === 'function') window.jb364Loc.viewFriend(node.getAttribute('data-uid')); return; }
    if (act === 'v364LocSend') { ev.preventDefault(); if (window.jb364Loc && typeof window.jb364Loc.sendToFriend === 'function') window.jb364Loc.sendToFriend(node.getAttribute('data-uid')); return; }
    if (act === 'v364LocOpenMap') { ev.preventDefault(); if (window.jb364Loc && typeof window.jb364Loc.openMapForMessage === 'function') window.jb364Loc.openMapForMessage(node.getAttribute('data-mid')); return; }
    if (act === 'v364LocLiveStop') { ev.preventDefault(); if (window.jb364Loc && typeof window.jb364Loc.stopLive === 'function') window.jb364Loc.stopLive(); return; }
    if (act === 'sendText') { ev.preventDefault(); if (window.__v372SendAt && (Date.now() - window.__v372SendAt) < 500) return; sendTextAction(); return; }
    if (act === 'cardCall') { doCardCall(node.getAttribute('data-uid'), node.getAttribute('data-name')); return; }
    if (act === 'callPick') { doCallPick(node); return; }
    if (act === 'cardSave') { doCardSave(node.getAttribute('data-note')); return; }
    if (act === 'cardRevoke') { doCardRevoke(node.getAttribute('data-note')); return; }
    if (act === 'openImage') {
      var fid = node.getAttribute('data-file');
      if (fid && state.previews[fid]) { state.sheet = { type: 'lightbox' }; state.sheetData = { src: state.previews[fid] }; render(); }
      return;
    }
  }

  function onRootInput(ev) {
    var tg = ev.target;
    if (tg && tg.id === 'ch3Input') {
      state.drafts[tg.getAttribute('data-rid') || state.roomId] = tg.value;
    }
    /* v370: 국가 코드를 치면 옆에 국기 이모지를 바로 바꿔 보여 준다 */
    if (tg && tg.id === 'ch3CountryInput') {
      var fl = $('v370CtyFlag'); if (fl) fl.textContent = flagOf(normCountryCode(tg.value) || 'KR');
    }
  }
  function onRootKeydown(ev) {
    var tg = ev.target;
    if (tg && tg.id === 'ch3Input' && ev.key === 'Enter' && !ev.shiftKey) {
      ev.preventDefault();
      sendTextAction();
    }
  }
  function onRootChange(ev) {
    var tg = ev.target;
    if (tg && tg.id === 'ch3FileInput') {
      var f = tg.files && tg.files[0];
      var kind = state.pendingFileKind || 'file';
      handleFilePicked(f, kind);
      try { tg.value = ''; } catch (e) {}
    }
    /* v370: 프로필 사진 — 고른 사진을 256px JPEG 로 줄여 올리고 미리보기 */
    if (tg && tg.id === 'v370AvFile') {
      var af = tg.files && tg.files[0];
      try { tg.value = ''; } catch (eAf) {}
      if (af) handleAvatarPicked(af);
    }
  }

  async function openDmWith(uid) {
    if (!uid) return;
    try {
      var res = await api().createDm(uid);
      if (res && res.ok && res.room) {
        state.sheet = null;
        await refreshRooms();
        await openRoom(res.room.roomId);
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  async function acceptFriendAction(uid) {
    try {
      var res = await api().acceptFriend(uid);
      if (res && res.ok) {
        toast(t('toastFriendAccepted'));
        await loadAll();
        /* v389 66-15: 수락 직후 서버 친구 목록을 즉시 강제 동기화 + 재렌더(양쪽 폰 반영) */
        try { await syncFriendsNow({ force: true, quiet: true }); } catch (eF) { }
        render();
      }
      else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }
  async function declineFriendAction(uid) {
    try {
      var res = await api().declineFriend(uid);
      if (res && res.ok) { toast(t('toastFriendDeclined')); await loadAll(); try { await syncFriendsNow({ force: true, quiet: true }); } catch (eF) { } render(); }
      else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }
  /* v389 66-15: 친구 목록 즉시 동기화 — [수락]/[거절]/[친구 요청] 직후 · 친구 탭 진입/복귀 · visibilitychange · 15초 가벼운 폴링(바뀔 때만 재렌더) */
  var FRIENDS_POLL_MS = 15000, friendsPollTimer = 0, friendsPollBusy = false, friendsSyncBusy = false;
  function friendsSigNow(list) {
    try { return JSON.stringify((list || []).map(function (f) { return [String((f && f.userId) || ''), String((f && f.nickname) || ''), String((f && f.country) || '')]; })); } catch (e) { return ''; }
  }
  async function syncFriendsNow(opts) {
    if (isMock()) return false;
    if (friendsSyncBusy) return false;
    friendsSyncBusy = true;
    try {
      var a = api();
      var before = friendsSigNow(state.friends);
      var res = await Promise.all([a.getFriends(), a.getFriendRequests()]);
      var f = (res[0] && res[0].items) || [];
      var r = (res[1] && res[1].items) || [];
      var changed = (friendsSigNow(f) !== before);
      state.friends = f; state.requests = r;
      for (var i = 0; i < f.length; i++) if (f[i] && f[i].userId) state.profileCache[f[i].userId] = f[i];
      for (var j = 0; j < r.length; j++) { var pr = (r[j] && r[j].profile) ? r[j].profile : r[j]; if (pr && pr.userId) state.profileCache[pr.userId] = (r[j] && r[j].profile) ? r[j].profile : r[j]; }
      try { saveCache(); } catch (eC) { }
      if (changed || (opts && opts.force)) {
        try { render(); } catch (eR) { }
        if (changed && opts && opts.quiet) { try { toast(t('toastFriendListUpdated')); } catch (eT) { } }
      }
      return changed;
    } catch (e) { return false; }
    finally { friendsSyncBusy = false; }
  }
  async function pollFriendsOnce() {
    if (friendsPollBusy || !canPollNow() || state.view !== 'tabs') return false;
    friendsPollBusy = true;
    try { return await syncFriendsNow({ quiet: true }); }
    catch (e) { return false; }
    finally { friendsPollBusy = false; }
  }
  function loadNotifyMode() {
    var v = '';
    try { v = lsGet(LS_NOTIFY) || ''; } catch (e) { v = ''; }
    if (v === 'sound' || v === 'vibrate' || v === 'silent') state.notifyMode = v;
    else { try { if (window.jb342 && typeof jb342.notifMode === 'function'){ var nm = jb342.notifMode(); if (nm === 'sound' || nm === 'vibrate' || nm === 'silent') state.notifyMode = nm; } }catch(eN){} }
    try { state.allNotify = lsGet(LS_V366_ALLNOTI) !== '0'; } catch (e3) { state.allNotify = true; }
    try { syncNotifyToNative(state.notifyMode); } catch (e4) {}
    return state.notifyMode;
  }
  function setNotifyMode(mode) {
    if (mode !== 'sound' && mode !== 'vibrate' && mode !== 'silent') return;
    state.notifyMode = mode;
    try { lsSet(LS_NOTIFY, mode); } catch (e) { /* ignore */ }
    try { syncNotifyToNative(mode); } catch (eS) { /* ignore */ }
    toast(t('notifyModeSaved') + ' · ' + t(mode === 'sound' ? 'notifySound' : (mode === 'vibrate' ? 'notifyVibrate' : 'notifySilent')));
    render();
  }
  function previewNotification() {
    var mode = state.notifyMode || 'sound';
    /* v372: 앱이면 실제 네이티브 알림(「비 챗!」 R.raw.beechat_notif)을 먼저 재생 — 웹일 때만 WebAudio 폴백 */
    var nativeDone = false;
    try {
      if (window.jb342 && typeof window.jb342.testNotification === 'function') {
        nativeDone = !!window.jb342.testNotification(mode);
      }
    } catch (eN0) { nativeDone = false; }
    if (!nativeDone) {
      try {
        if (window.jb342 && typeof window.jb342.notifyInApp === 'function') nativeDone = !!window.jb342.notifyInApp(mode, 'BeeChat', t('notifyPreviewSound'), 'preview');
      } catch (eN1) { nativeDone = false; }
    }
    if (mode === 'sound') {
      toast(t('notifyPreviewSound'));
      if (nativeDone) return;
      /* v374: 옛 880Hz 가짜 삑 소리 제거 — 새 알림음 2종(비챗~ / 왔어!) 웹 미리듣기로 바꾼다 */
      try { if (window.jb374Beep && typeof window.jb374Beep.preview === 'function') window.jb374Beep.preview(); } catch (e1n) { }
    } else if (mode === 'vibrate') {
      toast(t('notifyPreviewVibrate'));
      if (!nativeDone) { try { if (navigator.vibrate) navigator.vibrate(220); } catch (e2) { /* ignore */ } }
    } else {
      toast(t('notifyPreviewSilent'));
    }
  }

  async function toggleDiscoverable() {
    var cur = !(state.profile && state.profile.discoverable === false);
    try {
      var res = await api().updateProfile({ discoverable: !cur });
      if (res && res.ok) {
        state.profile = res.profile;
        toast(!cur ? t('recommendOnToast') : t('recommendOffToast'));
        render();
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }
  /* v370: 프로필 사진 고르기 — 입력창(#v370AvFile)을 연다 (v387: hidden 대신 화면 밖 투명 input + label[for]) */
  function pickAvatarFile() {
    var inp = $('v370AvFile');
    if (inp) { try { inp.value = ''; } catch (eRst) {} }
    if (inp && inp.click) { try { inp.click(); } catch (ePa) {} }
  }
  /* v370: 고른 사진을 256px 정사각 JPEG 로 줄여 data URL 로 (프로필 사진은 작게 올린다) */
  function avatarResize(file, cb) {
    try {
      var fr = new FileReader();
      fr.onload = function () {
        var src = String(fr.result || '');
        if (!src) { cb(''); return; }
        try {
          var img = new Image();
          img.onload = function () {
            try {
              var S = 256, cv = document.createElement('canvas'); cv.width = S; cv.height = S;
              var cx = cv.getContext('2d');
              var sw = img.naturalWidth || img.width || S, sh = img.naturalHeight || img.height || S;
              var side = Math.min(sw, sh);
              cx.drawImage(img, (sw - side) / 2, (sh - side) / 2, side, side, 0, 0, S, S);
              cb(cv.toDataURL('image/jpeg', 0.86));
            } catch (eCv) { cb(src); }
          };
          img.onerror = function () { cb(src); };
          img.src = src;
        } catch (eImg) { cb(src); }
      };
      fr.onerror = function () { cb(''); };
      fr.readAsDataURL(file);
    } catch (eFr) { cb(''); }
  }
  async function handleAvatarPicked(file) {
    if (!file || state.avatarBusy) return;
    if (!/^image\//.test(file.type || '')) { toast(t('photoReadFail')); return; }
    state.avatarBusy = true;
    var note = $('v370AvNote'); if (note) note.textContent = t('photoUploading');
    try {
      var dataUrl = await new Promise(function (resolve) { avatarResize(file, resolve); });
      if (!dataUrl) { toast(t('photoReadFail')); return; }
      /* 번역기 앱 어댑터(v370-profile.js) — 워커 v371 영구 아바타 POST /ch3/profile/avatar (로그인 세션이 있을 때만) */
      var up = null;
      try { if (!isMock() && window.jb370Avatar && typeof window.jb370Avatar.upload === 'function') up = await window.jb370Avatar.upload(dataUrl, { mime: 'image/jpeg', name: 'avatar.jpg' }); } catch (eAd0) { up = null; }
      if (!up || up.ok === false) {
        if (up && up.ok === false && up.status === 401) { toast(t('uploadFail')); return; }
        if (!up) {
          try {
            up = await api().uploadFile({ name: 'avatar.jpg', mime: 'image/jpeg', size: Math.round(dataUrl.length * 0.75), dataUrl: dataUrl, kind: 'image' });
            if (up && up.ok) up = { ok: true, fileId: (up.photoFileId || up.fileId || (up.file && up.file.id) || '') };
          } catch (eUp) { up = null; }
        }
      }
      var fid = up && up.ok ? String(up.photoFileId || up.fileId || (up.file && up.file.id) || (up.avatar && up.avatar.fileId) || '') : '';
      if (!fid) { toast(t('uploadFail')); return; }
      state.previews[fid] = dataUrl;
      state.avatarDraft = { type: 'photo', fileId: fid };
      if (up && up.permanent) state.avatarDraft.permanent = true;
      if (note) note.textContent = t('photoPicked');
      /* 미리보기만 바로 바꾸고 시트 전체를 다시 그리지 않는다(입력 중인 이름·상태 유지) */
      var prev = $('v370AvPrev'); if (prev) prev.innerHTML = avatarHtml(state.avatarDraft, (state.profile && state.profile.nickname) || '', 'ch3-av-lg');
      if (!$('v370AvClear')) { var row = document.querySelector('.v370avrow'); if (row) { var cb = document.createElement('button'); cb.type = 'button'; cb.className = 'ch3-btn v370avclr'; cb.id = 'v370AvClear'; cb.setAttribute('data-act', 'clearAvatar'); cb.textContent = '✕'; row.appendChild(cb); } }
      toast(t('photoPicked'));
    } catch (eAv) { toast(t('uploadFail')); }
    finally { state.avatarBusy = false; }
  }
  async function saveProfile() {
    var nick = $('ch3NickInput'); var country = $('ch3CountryInput'); var city = $('ch3CityInput');
    var stInp = $('ch3StatusInput');
    var cty = normCountryCode(country ? country.value : '') || 'KR';
    var patch = { nickname: nick ? nick.value : '', country: cty, city: city ? city.value : '' };
    /* v370: 고른 사진이 있으면 photoFileId 와 avatar{type:'photo',fileId} 를 함께 보낸다 (원문 글은 그대로) */
    if (state.avatarDraft && state.avatarDraft.fileId) {
      patch.photoFileId = state.avatarDraft.fileId;
      patch.avatar = { type: 'photo', fileId: state.avatarDraft.fileId };
    }
    try {
      var res = await api().updateProfile(patch);
      if (res && res.ok) {
        if (stInp) { try { v366Set(LS_V366_STATUS, String(stInp.value || '').trim().slice(0, 60)); } catch (eSt) {} }
        state.profile = res.profile;
        if (state.profile && !normCountryCode(state.profile.country)) state.profile.country = cty;
        /* 서버가 프로필 응답에 새 사진을 아직 안 실어 주면 방금 고른 사진을 그대로 유지 */
        if (state.avatarDraft && state.profile && (!state.profile.avatar || state.profile.avatar.type !== 'photo')) {
          state.profile.avatar = { type: 'photo', fileId: state.avatarDraft.fileId };
          if (state.avatarDraft.permanent) state.profile.avatar.permanent = true;
        }
        /* v370: 영구 아바타(av_…)는 저장 뒤 공개 주소 GET /ch3/avatars/<avId> 로 그리게 — 방금 고른 data URL 미리보기를 지운다 */
        var __permFid = (state.avatarDraft && state.avatarDraft.permanent) ? state.avatarDraft.fileId : '';
        if (__permFid && state.profile && state.profile.avatar && String(state.profile.avatar.fileId) === String(__permFid)) {
          try { delete state.previews[__permFid]; } catch (ePv0) { }
        }
        state.avatarDraft = null;
        state.sheet = null;
        returnToAddAfterProfile();   /* v377 ⑦: 친구 추가에서 연 경우 저장 후에도 QR 창으로 복귀 */
        toast(t('profileSaved'));
        await loadAll();
        render();
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  function attachPick(kind) {
    if (kind === 'contact') {
      state.sheet = null;
      var uid = (state.room && state.room.peer && state.room.peer.userId) || '';
      if (!uid) { toast(t('toastError')); return; }
      sendContactAction(uid);
      return;
    }
    state.pendingFileKind = kind === 'image' ? 'image' : 'file';
    state.sheet = null;
    render();
    var inp = $('ch3FileInput');
    if (!inp) {
      inp = el('input', 'ch3FileInput');
      inp.type = 'file';
      inp.style.display = 'none';
      inp.accept = state.pendingFileKind === 'image' ? 'image/*' : '';
      document.body.appendChild(inp);
      inp.addEventListener('change', function () { var f = inp.files && inp.files[0]; if (f) handleFilePicked(f, state.pendingFileKind); try { inp.value = ''; } catch (e) {} }, false);
    }
    inp.accept = state.pendingFileKind === 'image' ? 'image/*' : '';
    try { inp.click(); } catch (e) {}
  }

  function doCardCall(uid, name) {
    state.sheet = { type: 'call' };
    state.sheetData = { mode: 'dm', uid: uid || '', name: name || '' };
    render();
  }
  function doCallPick(node) {
    var kind = node.getAttribute('data-kind');
    var nm = node.getAttribute('data-name') || '';
    state.sheet = null;
    render();
    if (kind === 'group') { toast(t('callMockNormal')); return; }
    if (kind === 'interp') {
      /* v366 (#33): 통역 통화 = 티켓에서 1분 차감 (결제 연동 전 mock) */
      if (!ticketUse(1, 'ticketUsedCall')) { toast(t('ticketEmpty')); return; }
      toast(nm ? t('callingName', { name: nm }) : t('callMockInterp')); return;
    }
    toast(nm ? t('callingName', { name: nm }) : t('callMockNormal'));
  }
  async function doCardSave(noteId) {
    if (!noteId) return;
    try {
      var res = await api().saveCard(noteId);
      if (res && res.ok) { toast(t('toastSavedCard')); await reloadRoom(true); }
      else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }
  async function doCardRevoke(noteId) {
    if (!noteId) return;
    try {
      var res = await api().revokeCard(noteId);
      if (res && res.ok) { toast(t('toastRevoked')); await reloadRoom(true); }
      else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  async function submitReport() {
    var d = $('ch3ReportDetail');
    var detail = d ? String(d.value || '').slice(0, 500) : '';
    var sd = state.sheetData || {};
    var payload = { reason: state.reportReason || 'other', detail: detail };
    if (sd.mode === 'request' || sd.mode === 'room') {
      var rid = sd.rid || '';
      var room = null;
      for (var i = 0; i < state.rooms.length; i++) if (state.rooms[i].roomId === rid) room = state.rooms[i];
      if (rid && (!room || room.state === 'request') && sd.uid) payload = { targetType: 'user', targetId: sd.uid, reason: payload.reason, detail: detail };
      else if (rid) payload = { targetType: 'room', roomId: rid, reason: payload.reason, detail: detail };
      else if (sd.uid) payload = { targetType: 'user', targetId: sd.uid, reason: payload.reason, detail: detail };
    }
    try {
      var res = await api().report(payload);
      state.sheet = null;
      render();
      if (res && res.ok) toast(t('reportDone')); else toast(t('reportFailed'));
    } catch (e) { toast(t('reportFailed')); }
  }

  async function doBlock() {
    var sd = state.sheetData || {};
    var uid = sd.uid || '';
    var rid = sd.rid || '';
    try {
      var res = await api().blockUser(uid);
      if (res && res.ok) {
        state.sheet = null;
        toast(t('blockDone'));
        await refreshRooms();
        if (state.view === 'room') {
          state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = [];
          if (state.tab === 'requests') state.tab = 'chats';
          render(); syncPolls();
        } else {
          await loadAll();
          render();
        }
      } else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }

  /* ------------------------------------------------------------------ *
   *  진입점 — 런처 · 설정 더보기 행 · 딥링크 · window.jbOpenMessenger
   * ------------------------------------------------------------------ */
  function ensureLauncher() {
    try {
      if (launcherEl && launcherEl.parentNode) return;
      launcherEl = $('ch3Launcher');
      if (!launcherEl) {
        launcherEl = el('button', 'ch3Launcher', 'ch3-launcher');
        launcherEl.type = 'button';
        launcherEl.innerHTML = svgIcon('chat') + ' ' + APP_NAME;
        launcherEl.setAttribute('aria-label', APP_NAME + ' ' + t('appSub'));
        document.body.appendChild(launcherEl);
      }
      if (!launcherEl.__ch3bound) {
        launcherEl.__ch3bound = true;
        on(launcherEl, 'click', function (ev) { ev.preventDefault(); openApp({}); });
      }
      if (state.open) { var __v357cyc3 = false; try { __v357cyc3 = !!(window.jb356Ch3 && typeof window.jb356Ch3.isModeCycle === 'function' && window.jb356Ch3.isModeCycle()); } catch (eCyc3) {} if (!__v357cyc3) launcherEl.hidden = true; }
    } catch (e) { /* ignore */ }
  }

  function ensureSetRow() {
    try {
      if ($('ch3SetRowBtn')) return true;
      var grid = document.querySelector ? document.querySelector('.v234setgrid') : null;
      if (!grid) return false;
      var b = el('button', 'ch3SetRowBtn', 'v234setbtn3');
      b.type = 'button';
      b.innerHTML = svgIcon('chat') + ' ' + APP_NAME;
      b.setAttribute('aria-label', APP_NAME + ' ' + t('appSub'));
      on(b, 'click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
        try { var sm = $('setModal'); if (sm) sm.hidden = true; } catch (e1) {}
        openApp({});
      });
      grid.appendChild(b);
      return true;
    } catch (e) { return false; }
  }

  function deepLinkWantsMessenger() {
    try {
      var h = String(location.hash || '').replace(/^#\/?/, '').toLowerCase();
      if (h === 'messenger' || h.indexOf('view=messenger') >= 0) return true;
      if (location.search) {
        var p = new URLSearchParams(location.search);
        if (String(p.get('view') || '').toLowerCase() === 'messenger') return true;
        if (String(p.get('open') || '').toLowerCase() === 'messenger') return true;
      }
    } catch (e) { /* ignore */ }
    return false;
  }
  function deepLinkOpts() {
    var o = {};
    try {
      if (location.search) {
        var p = new URLSearchParams(location.search);
        var tab = String(p.get('tab') || '').toLowerCase();
        if (tab === 'friends' || tab === 'chats' || tab === 'groups' || tab === 'requests') o.tab = tab;
        var rid = p.get('room');
        if (rid) o.roomId = rid;
      }
    } catch (e) { /* ignore */ }
    return o;
  }

  function boot() {
    state.lang = detectLang();
    /* v343: 앱을 열자마자 💬 BeeChat 노란 알약 런처가 제 자리(오른쪽 아래 고정)에 보이도록 스타일을 먼저 주입한다 */
    try { injectStyle(); } catch (eS0) {}
    loadNotifyMode();
    applyMockMode();
    ensureLauncher();
    ensureSetRow();
    try {
      setTimeout(function () { try { ensureSetRow(); } catch (e) {} }, 1400);
    } catch (e) {}
    try {
      window.addEventListener('hashchange', function () {
        if (deepLinkWantsMessenger() && !state.open) openApp(deepLinkOpts());
      });
    } catch (e2) {}
    /* v369: 화면이 숨겨지면 폴링 중지 · 돌아오면 다시 (visibilitychange) */
    try {
      document.addEventListener('visibilitychange', function () {
        if (document.hidden) { stopRoomPoll(); stopListPoll(); }
        else if (state.open) { syncPolls(); try { syncFriendsNow({ force: true, quiet: true }); } catch (eFV) { } }
      });
    } catch (eVis) {}
    if (deepLinkWantsMessenger()) openApp(deepLinkOpts());
  }

  window.jbOpenMessenger = function (opts) {
    try { openApp(typeof opts === 'object' && opts ? opts : {}); return true; } catch (e) { return false; }
  };
  window.jbCloseMessenger = function () { try { closeApp(); return true; } catch (e) { return false; } };
  async function sendLocationAction(roomId, loc, extra) {
    if (!roomId) return { ok: false, error: 'no_room' };
    var payload = { type: 'location', text: (extra && extra.text) || '', location: loc || {} };
    try {
      var res = await api().sendMessage(roomId, payload);
      if (res && res.ok) { await reloadRoom(false); return res; }
      return res || { ok: false };
    } catch (e) {
      /* v364: 서버 미연결·type:'location' 미지원이어도 화면에는 바로 보이게 로컬(mock) 저장으로 폴백 */
      try {
        var lres = await mockApi.sendMessage(roomId, payload);
        if (lres && lres.ok) {
          if (!state.messages) state.messages = [];
          state.messages.push(lres.message);
          render(); scrollRoomToBottom();
          return lres;
        }
      } catch (e2) {}
      throw e;
    }
  }

  window.JB_CH3_MESSENGER = {
    version: VERSION,
    appName: APP_NAME,
    open: window.jbOpenMessenger,
    close: window.jbCloseMessenger,
    pinShortcut: onPinShortcut,
    resetMock: function () { try { mockReset(); state.requested = {}; return true; } catch (e) { return false; } },
    /* v387: 자동 QA 검사용 — 예시(더미) 데이터를 명시적으로 주입한다. 기본 화면은 절대 자동 시드하지 않는다 */
    v387: {
      seedDemo: function () {
        try {
          mockStore = seedDemoMock(); state.requested = {}; mockPersist();
          return Promise.resolve(loadAll()).then(function () { try { render(); } catch (e0) { } return true; }, function () { return false; });
        } catch (e) { return Promise.resolve(false); }
      },
      clearDemo: function () { try { mockStore = seedMock(); state.requested = {}; mockPersist(); return Promise.resolve(loadAll()).then(function () { try { render(); } catch (e0) { } return true; }); } catch (e) { return Promise.resolve(false); } }
    },
    getState: function () { return state; },
    isMock: isMock,
    getNotifyMode: function () { return state.notifyMode; },
    languages: LANGS,
    i18nKeys: function () { return Object.keys(T); },
    t: t,
    groupsAllowed: chatMeetAllowed,
    groupsOpenBeta: chatOpenBeta,
    iconNames: function () { return Object.keys(ICONS); },
    /* v364 (modules/v364-location.js 가 쓴다) */
    sendLocation: sendLocationAction,
    /* v366 (modules/v366-*.js 가 쓴다) */
    leaveRoom: leaveRoomAction,
    createGroup: createGroupRoom,
    /* v379 P0: 친구 삭제 서버 동기화 — DELETE /ch3/friends/:uid */
    deleteFriendOnServer: deleteFriendOnServer,
    /* v384 ①: 받은 친구 요청 화면(modules/v384-beechat.js)에서 수락·거절 */
    acceptFriend: acceptFriendAction,
    declineFriend: declineFriendAction,
    /* v389 66-15: 친구 목록 강제 동기화·폴링 */
    v389: { syncFriendsNow: syncFriendsNow, pollFriendsOnce: pollFriendsOnce, FRIENDS_POLL_MS: FRIENDS_POLL_MS },
    /* v379 ⑨⑩: 읽음 폴링·현재 방 알림 차단 검증용 */
    v379: { roomReadSig: roomReadSig, viewingRoomNow: viewingRoomNow, notifyIncoming: notifyIncoming },
    addStrings: function (o) { try { for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) T[k] = o[k]; } catch (e) { } return true; },
    toast: toast,
    recDismiss: recDismiss, dismissRequest: dismissRequest, toggleAllNotify: toggleAllNotify,
    setNotifyMode: setNotifyMode, syncNotifyToNative: syncNotifyToNative,
    tickets: function () { return ticketLoad(); }, ticketUse: ticketUse,
    recDismissed: recDismissMap, reqDismissed: reqDismissMap,
    myUnreadFor: myUnreadFor, roomReads: roomReads, roomOthers: roomOthers,
    render: function () { try { render(); return true; } catch (e) { return false; } },
    /* v367: 🐝 Google 로그인 / 로그아웃 뒤 실서버 데이터로 다시 불러오기 (modules/v367-beechat-auth.js) */
    reload: function () { try { return Promise.resolve(loadAll()).then(function () { render(); return true; }); } catch (e) { return Promise.resolve(false); } },
    refreshRoom: function (keepScroll) { try { return reloadRoom(!!keepScroll); } catch (e) { return false; } },
    openRoomById: function (rid) { return openRoom(rid); },
    openDmWith: function (uid) { return openDmWith(uid); },
    closeSheet: function () { try { sheetClose(); return true; } catch (e) { return false; } },
    /* v369: ◀ 뒤로가기 한 칸(시트 닫기 · 대화방→목록) · 앱 안 알림음/진동 · 실시간 폴링 상태 */
    back: backAction, returnToAdd: returnToAddAfterProfile,
    goRoomBack: goRoomBack,
    notifyIncoming: notifyIncoming,
    paintRoomTranslations: function () { try { if (window.jb347Ch3 && typeof window.jb347Ch3.paintRoomTranslations === 'function') window.jb347Ch3.paintRoomTranslations(); } catch (e) {} },
    pollNow: function () { try { if (state.view === 'room' && state.roomId) return pollRoomOnce(); return state.view === 'tabs' ? pollListOnce() : 0; } catch (e) { return 0; } },
    /* v372 ⚡ 전환 속도 — 유휴 시점 사전 로드(스타일·루트·캐시 미리 준비) */
    preload: function () { try { injectStyle(); ensureRoot(); ensureToast(); ensureLauncher(); ensureSetRow(); hydrateFromCache(); return true; } catch (e) { return false; } },
    cache: { hydrate: hydrateFromCache, save: saveCache, room: saveRoomCache, roomOf: roomCacheOf },
    /* v372: 읽음 계산 내부 함수 — 테스트/검증용 */
    previewNotification: previewNotification,
    v372: { serverReadsOf: serverReadsOf, roomOthers: roomOthers, myUnreadFor: myUnreadFor, hydrate: hydrateFromCache, saveRoom: saveRoomCache, roomCacheOf: roomCacheOf },
    v369: {
      POLL_ROOM_MS: POLL_ROOM_MS, POLL_LIST_MS: POLL_LIST_MS, POLL_REQ_MS: POLL_REQ_MS,
      roomPolling: function () { return !!roomPollTimer; }, listPolling: function () { return !!listPollTimer; }, reqPolling: function () { return !!reqPollTimer; },
      pollRoomOnce: pollRoomOnce, pollListOnce: pollListOnce, pollReqOnce: pollReqOnce, maxMsgSeq: maxMsgSeq,
      seenUnread: function () { return v369SeenUnread; }, ensurePushRegistered: ensurePushRegistered
    }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot, false);
  } else {
    boot();
  }
})();
