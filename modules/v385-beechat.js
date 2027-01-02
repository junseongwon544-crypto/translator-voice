/* =====================================================================
   v385 ① BeeChat 정리 — 42번 · 43번 · 44번
   ---------------------------------------------------------------------
   42번 상단 「친구 추가」(#ch3AddFriendBtn) P1 버그 수정 & 아이콘 순서 고정
     · 헤더가 다시 그려질 때마다 #ch3AddFriendBtn · #v366QrBtn · #ch3PinShortcutBtn · 설정 버튼을
       확실히 보장하고, 왼쪽 → 오른쪽 순서를
       1. 명함 QR(#v366QrBtn) → 2. 친구 추가(#ch3AddFriendBtn) → 3. 바로가기(#ch3PinShortcutBtn)
       → 4. 설정([data-act="openSettings"], 맨 오른쪽 끝) 으로 고정한다.
     · 360px 좁은 화면에서도 4개 아이콘이 잘리지 않게 크기·간격을 줄인다.
   43번 카톡식 플랫 친구 탭 & 상단 왼쪽 「내 프로필」
     · 상단 왼쪽의 「BeeChat 비챗」 타이틀과 ✕ 닫기 버튼을 빼고, 그 자리에 내 프로필
       (원형 사진 + 이름 + 한 줄 상태 메시지)을 컴팩트하게 둔다.
     · 본문 「받은 친구 요청」 섹션 제거 (상단 친구 추가 버튼 숫자 배지로만 안내).
     · 「추천 친구」는 기본 접힘 — 헤더 1줄을 누르면 펼침/접힘.
     · 친구 목록은 박스·테두리·그림자 없는 플랫 리스트 (원형 사진 + 굵은 이름 + 연회색 한 줄 상태).
     · 친구 5명마다 친구 1명 행 높이의 슬림 배너 슬롯 삽입 (5명 미만이면 아무것도 넣지 않음).
     · 설정 시트 안에 「번역기로 돌아가기」 1탭 버튼 추가.
   44번 BeeChat 다크 모드 완성 & 설정 토글
     · html[data-theme="dark"] 토큰 보강 (ch3-messenger · v384-beechat · v381-booking CSS + 이 모듈)
     · BeeChat 설정 시트 안에 전역 테마(html[data-theme] · theme_v1)와 연동되는 「다크 모드」 토글
   · index.html 무증가 — v347-gems v385-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 385;
  if (window.jb385Beechat) return;

  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    if (l.indexOf('zh') === 0) l = 'zh';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }

  var T = {
    myProfile: { ko: '내 프로필', en: 'My profile', ja: 'マイプロフィール', zh: '我的资料', th: 'โปรไฟล์ของฉัน', vi: 'Hồ sơ của tôi', es: 'Mi perfil', ru:'Мой профиль' },
    statusPh: { ko: '상태 메시지를 남겨 보세요', en: 'Add a status message', ja: 'ステータスメッセージを入力', zh: '写一条状态消息', th: 'เขียนข้อความสถานะ', vi: 'Viết trạng thái', es: 'Escribe un estado', ru:'Добавить статусное сообщение' },
    addFriend: { ko: '친구 추가', en: 'Add friend', ja: '友だち追加', zh: '添加朋友', th: 'เพิ่มเพื่อน', vi: 'Thêm bạn', es: 'Añadir amigo', ru:'Добавить друга' },
    qrBtn: { ko: '명함 QR', en: 'QR card', ja: '名刺QR', zh: '名片二维码', th: 'นามบัตร QR', vi: 'Thẻ QR', es: 'Tarjeta QR', ru:'QR-карта' },
    darkMode: { ko: '다크 모드', en: 'Dark mode', ja: 'ダークモード', zh: '深色模式', th: 'โหมดมืด', vi: 'Chế độ tối', es: 'Modo oscuro', ru:'Темный режим' },
    darkOn: { ko: '어두운 화면으로 바꿔요', en: 'Switches to a dark screen', ja: '暗い画面に切り替えます', zh: '切换到深色画面', th: 'เปลี่ยนเป็นหน้าจอมืด', vi: 'Chuyển sang màn hình tối', es: 'Cambia a pantalla oscura', ru:'Переключается на темный экран' },
    darkOff: { ko: '밝은 화면으로 바꿔요', en: 'Switches to a light screen', ja: '明るい画面に切り替えます', zh: '切换到浅色画面', th: 'เปลี่ยนเป็นหน้าจอสว่าง', vi: 'Chuyển sang màn hình sáng', es: 'Cambia a pantalla clara', ru:'Переключается на световой экран' },
    darkToastOn: { ko: '다크 모드를 켰어요', en: 'Dark mode on', ja: 'ダークモードをオンにしました', zh: '已开启深色模式', th: 'เปิดโหมดมืดแล้ว', vi: 'Đã bật chế độ tối', es: 'Modo oscuro activado', ru:'Темный режим включен' },
    darkToastOff: { ko: '라이트 모드로 바꿨어요', en: 'Light mode on', ja: 'ライトモードにしました', zh: '已切换到浅色模式', th: 'เปลี่ยนเป็นโหมดสว่างแล้ว', vi: 'Đã chuyển sang chế độ sáng', es: 'Modo claro activado', ru:'Световой режим включен' },
    exitToTranslator: { ko: '번역기로 돌아가기', en: 'Back to translator', ja: '翻訳機に戻る', zh: '返回翻译器', th: 'กลับไปที่Translator', vi: 'Quay lại trình dịch', es: 'Volver al traductor', ru:'Вернуться к переводчику' },
    recOpen: { ko: '펼치기', en: 'Show', ja: '開く', zh: '展开', th: 'ขยาย', vi: 'Mở', es: 'Mostrar', ru:'Показывать' },
    recClose: { ko: '접기', en: 'Hide', ja: '閉じる', zh: '收起', th: 'พับ', vi: 'Thu gọn', es: 'Ocultar', ru:'Скрывать' },
    bannerTitle: { ko: '친구 더 찾기', en: 'Find more friends', ja: '友だちをもっと探す', zh: '寻找更多朋友', th: 'ค้นหาเพื่อนเพิ่ม', vi: 'Tìm thêm bạn bè', es: 'Encuentra más amigos', ru:'Найдите больше друзей' },
    bannerDesc: { ko: '추천 친구를 펼쳐 보세요', en: 'Open recommended friends', ja: 'おすすめの友だちを開いてみましょう', zh: '展开推荐朋友看看', th: 'ลองขยายเพื่อนแนะนำ', vi: 'Mở bạn gợi ý để xem', es: 'Abre los amigos recomendados', ru:'Открыть рекомендованных друзей' },
    recommended: { ko: '추천 친구', en: 'Recommended friends', ja: 'おすすめの友だち', zh: '推荐朋友', th: 'เพื่อนแนะนำ', vi: 'Bạn gợi ý', es: 'Amigos recomendados', ru:'Рекомендуемые друзья' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(sel, root) { try { return (root || document).querySelector(sel); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\"/g, '&quot;'); }
  function M() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = M(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function render() { try { var m = M(); if (m && m.render) { m.render(); return true; } } catch (e) { } return false; }
  function toast(m) {
    try { var mm = M(); if (mm && mm.toast) { mm.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
  }
  function hap() { try { if (window.jb374Haptic) window.jb374Haptic('tap'); } catch (e) { } }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }

  var SVG_QR = '<svg class="ch3-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="3.5" width="7" height="7" rx="1.2"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.2"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.2"/><path d="M14 14h2.4v2.4H14zM19.5 14v2.4M14 19.5h2.4M19.5 19.5h1.2M19.5 17.4h1.2"/></svg>';
  var SVG_ADD = '<svg class="ch3-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9.5" cy="8" r="3.4"/><path d="M3.6 19c.6-3.1 3-4.7 5.9-4.7s5.3 1.6 5.9 4.7"/><path d="M18.6 7.5v5.2M16 10.1h5.2"/></svg>';
  var SVG_PIN = '<svg class="ch3-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v10"/><path d="M8 7l4-4 4 4"/><rect x="5" y="13" width="14" height="8" rx="2"/></svg>';

  var recOpen = false;   /* 추천 친구 기본 접힘 */

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v385BeechatCss')) return;
      var st = document.createElement('style'); st.id = 'v385BeechatCss';
      st.textContent =
        /* 42 — 헤더(내 프로필 + 4아이콘) */
        '#ch3App .ch3-header.v385MeHead{padding:0 6px;gap:4px}' +
        '#ch3App .v385Hide{display:none !important}' +
        '#ch3App .v385Me{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:7px;padding:3px 4px;border:0;background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer;border-radius:12px;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .v385Me .ch3-av{flex:none;width:34px;height:34px;border-radius:50%;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;background:var(--v-chip,#ECEFF3)}' +
        '#ch3App .v385Me .ch3-av img{width:100%;height:100%;object-fit:cover;display:block}' +
        '#ch3App .v385MeTxt{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;line-height:1.15;gap:1px}' +
        '#ch3App .v385MeTxt b{font-size:14.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--v-text,#111318);letter-spacing:-.2px}' +
        '#ch3App .v385MeTxt small{font-size:11px;font-weight:700;color:var(--v-mute,#6E7686);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#ch3App .ch3-header.v385MeHead .ch3-iconbtn{flex:none;width:34px;height:34px;border-radius:11px;padding:0}' +
        '#ch3App .ch3-header.v385MeHead #ch3PinShortcutBtn{flex:none;width:34px;height:34px;padding:0;justify-content:center;border-radius:11px}' +
        '#ch3App .ch3-header.v385MeHead #ch3PinShortcutBtn .ch3-icotxt span{display:none}' +
        '#ch3App .ch3-header.v385MeHead #v366QrBtn,#ch3App .ch3-header.v385MeHead #ch3AddFriendBtn{display:inline-flex!important;align-items:center;justify-content:center;visibility:visible!important;opacity:1!important}' +
        '@media (max-width:360px){' +
          '#ch3App .ch3-header.v385MeHead{padding:0 4px;gap:2px}' +
          '#ch3App .ch3-header.v385MeHead .ch3-iconbtn,#ch3App .ch3-header.v385MeHead #ch3PinShortcutBtn{width:32px!important;height:32px!important}' +
          '#ch3App .ch3-header.v385MeHead .ch3-iconbtn .ch3-ico{width:18px;height:18px}' +
          '#ch3App .v385Me{gap:5px;padding:2px}' +
          '#ch3App .v385Me .ch3-av{width:30px;height:30px}' +
          '#ch3App .v385MeTxt b{font-size:13.5px}' +
          '#ch3App .v385MeTxt small{font-size:10px}' +
        '}' +
        /* 43 — 플랫 친구 목록 */
        '#ch3App .v385FlatList{gap:0!important;background:transparent!important}' +
        '#ch3App .v385FlatList .ch3-row{background:transparent!important;border:0!important;border-bottom:1px solid rgba(128,128,128,.12)!important;box-shadow:none!important;border-radius:0!important;padding:9px 4px!important;gap:11px!important;min-height:64px}' +
        '#ch3App .v385FlatList .ch3-row:last-child{border-bottom:0!important}' +
        '#ch3App .v385FlatList .ch3-row .ch3-av{width:44px;height:44px}' +
        '#ch3App .v385FlatList .ch3-rowmid b{font-size:15px;font-weight:800}' +
        '#ch3App .v385FlatList .ch3-rowmid small{font-size:12px;font-weight:600;color:var(--v-mute,#8C95A6)!important}' +
        '#ch3App .v385FlatList .ch3-row .ch3-chev{display:none}' +
        '#ch3App .v385SlimBanner{display:flex;align-items:center;gap:8px;height:64px;min-height:64px;box-sizing:border-box;margin:4px 0;padding:0 12px;border-radius:12px;border:1px dashed var(--v-line2,#CFD3DB);background:var(--v-surface2,#F6F7F9);color:var(--v-sub,#474E5C);font-size:12px;font-weight:700;line-height:1.35;overflow:hidden}' +
        '#ch3App .v385SlimBanner b{font-size:12.5px;font-weight:900;color:var(--v-text,#111318);white-space:nowrap}' +
        '#ch3App .v385SlimBanner span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        /* 43 — 추천 친구 접힘 */
        '#ch3App .ch3-section.v385RecHead{cursor:pointer;user-select:none;-webkit-user-select:none;padding:5px 2px;margin:10px 0 4px;border-bottom:1px solid var(--v-line,#E1E4EA)}' +
        '#ch3App .ch3-section.v385RecHead .v385RecChev{display:inline-block;margin-left:5px;font-size:11px;color:var(--v-mute,#6E7686);transition:transform .15s}' +
        '#ch3App .ch3-section.v385RecHead[aria-expanded="false"] .v385RecChev{transform:rotate(-90deg)}' +
        '#ch3App .ch3-section.v385RecHead .v385RecHint{font-size:10.5px;font-weight:700;color:var(--v-mute,#6E7686);margin-left:auto}' +
        '#ch3App .v385RecBody[hidden]{display:none!important}' +
        /* 44 — 설정 토글 · 돌아가기 */
        '#ch3App #v385DarkRow{display:flex}' +
        '#ch3App #v385ExitBtn{justify-content:center;font-weight:900;border-color:var(--v-line2,#CFD3DB)}' +
        /* 44 — v384 밝은 색 다크 보강 */
        'html[data-theme="dark"] #ch3App #ch3AddFriendBtn .v384AddBadge{border-color:#16191F}' +
        'html[data-theme="dark"] .v384ReqAv{background:#3A3220;color:#FDE68A}' +
        'html[data-theme="dark"] .v384ReqMid small,html[data-theme="dark"] .v384ReqEmpty{color:#9AA4B5}' +
        'html[data-theme="dark"] .v384ReqBtns button.v384ReqYes{border-color:#C9A300}' +
        'html[data-theme="dark"] #v384DialBackdrop{background:rgba(0,0,0,.62)}' +
        'html[data-theme="dark"] #v374Dialer{background:#16191F!important;color:#F2F4F8!important;border-color:#292E39!important}' +
        /* 44 — BeeChat 본체 남은 밝은 색 다크 보강 */
        'html[data-theme="dark"] #ch3App .ch3-header{background:var(--v-surface,#16191F);border-bottom-color:var(--v-line,#292E39)}' +
        'html[data-theme="dark"] #ch3App .ch3-roomhead{background:var(--v-surface,#16191F);border-bottom-color:var(--v-line,#292E39)}' +
        'html[data-theme="dark"] #ch3App .ch3-row{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39)}' +
        'html[data-theme="dark"] #ch3App .ch3-sheet{background:var(--v-sheet,#16191F);color:var(--v-text,#F2F4F8)}' +
        'html[data-theme="dark"] #ch3App .ch3-switch i{background:#F2F4F8}' +
        'html[data-theme="dark"] #ch3App .ch3-toast{background:#F2F4F8;color:#16191F}' +
        'html[data-theme="dark"] #ch3App .ch3-empty,html[data-theme="dark"] #ch3App .ch3-section small{color:var(--v-mute,#8C95A6)}' +
        'html[data-theme="dark"] #ch3App .ch3-setrow{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39)}' +
        'html[data-theme="dark"] #ch3App .ch3-setrow small{color:var(--v-sub,#BAC2CF)}' +
        'html[data-theme="dark"] #ch3App .ch3-sheetbtn{background:var(--v-surface,#16191F);border-color:var(--v-line,#292E39);color:var(--v-text,#F2F4F8)}' +
        'html[data-theme="dark"] #ch3App .ch3-sheetbtn small{color:var(--v-sub,#BAC2CF)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     42 — 헤더 아이콘 보장 + 순서 고정 + 내 프로필
     ===================================================================== */
  function avatarHtml385(av, name) {
    try {
      var a = av || {};
      if (a.type === 'photo' && a.fileId) {
        var src = '';
        try { if (window.jb370Avatar && typeof window.jb370Avatar.srcOf === 'function') src = String(window.jb370Avatar.srcOf(a) || ''); } catch (e0) { }
        if (src) return '<span class="ch3-av"><img src="' + esc(src) + '" alt=""></span>';
        return '<span class="ch3-av ch3-av-photo" data-avfile="' + esc(a.fileId) + '">' + esc(String(name || '?').charAt(0).toUpperCase()) + '</span>';
      }
      var ch = String(a.character || 'baseball').replace(/[^a-z0-9_-]/gi, '');
      var base = 'modules/ch3-avatars/';
      try {
        var cs = qs('script[src*="modules/"]');
        if (cs && cs.src) base = cs.src.replace(/[^\/]*(\?.*)?$/, '') + 'ch3-avatars/';
      } catch (e1) { }
      return '<span class="ch3-av"><img src="' + esc(base + 'avatar-' + ch + '.webp') + '" alt="" loading="lazy"></span>';
    } catch (e) { return '<span class="ch3-av"></span>'; }
  }
  function meStatusText() {
    try {
      if (window.jb384Beechat && typeof window.jb384Beechat.effectiveStatus === 'function') {
        var e = window.jb384Beechat.effectiveStatus();
        if (e && e.text) return String(e.text);
      }
    } catch (e0) { }
    try { return String(lsGet('jb366_status_v1', '') || ''); } catch (e1) { return ''; }
  }
  function openAddFriend() {
    try {
      if (window.jb363Add && typeof window.jb363Add.open === 'function') { window.jb363Add.open('id'); return true; }
    } catch (e0) { }
    try {
      if (window.jb347Ch3 && typeof window.jb347Ch3.openQrInvite === 'function') { window.jb347Ch3.openQrInvite(); return true; }
    } catch (e1) { }
    return false;
  }
  function ensureAddBtn(head) {
    var b = el('ch3AddFriendBtn');
    if (b) return b;
    b = document.createElement('button');
    b.type = 'button'; b.id = 'ch3AddFriendBtn'; b.className = 'ch3-iconbtn';
    b.setAttribute('aria-label', t('addFriend')); b.title = t('addFriend');
    b.innerHTML = SVG_ADD;
    b.addEventListener('click', function (ev) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
      openAddFriend();
    });
    head.appendChild(b);
    return b;
  }
  function ensureQrBtn(head) {
    var b = el('v366QrBtn');
    if (b) return b;
    b = document.createElement('button');
    b.type = 'button'; b.id = 'v366QrBtn'; b.className = 'ch3-iconbtn';
    b.setAttribute('aria-label', t('qrBtn')); b.title = t('qrBtn');
    b.innerHTML = SVG_QR;
    b.addEventListener('click', function (ev) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
      try {
        if (window.jb363Add && typeof window.jb363Add.open === 'function') { window.jb363Add.open('qr'); return; }
      } catch (e1) { }
      try { if (window.jb347Ch3 && typeof window.jb347Ch3.openQrInvite === 'function') window.jb347Ch3.openQrInvite(); } catch (e2) { }
    });
    head.appendChild(b);
    return b;
  }
  function ensurePinBtn(head) {
    var b = el('ch3PinShortcutBtn');
    if (b) return b;
    b = document.createElement('button');
    b.type = 'button'; b.id = 'ch3PinShortcutBtn'; b.className = 'ch3-pinbtn';
    b.setAttribute('data-act', 'pinShortcut');
    b.setAttribute('aria-label', t('pinShortcut'));
    b.innerHTML = '<span class="ch3-icotxt">' + SVG_PIN + '<span>' + esc(t('pinShortcut')) + '</span></span>';
    head.appendChild(b);
    return b;
  }
  function ensureHeader(st) {
    var head = qs('#ch3App .ch3-header'); if (!head) return false;
    if (st && st.view && st.view !== 'tabs') return false;   /* 대화방 등 다른 화면은 그대로 */
    head.classList.add('v385MeHead');
    /* 왼쪽: ✕ 닫기 · BeeChat 비챗 타이틀 → 내 프로필 */
    var oldClose = head.querySelector('[data-act="close"]'); if (oldClose) oldClose.classList.add('v385Hide');
    var brand = head.querySelector('.ch3-brand'); if (brand) brand.classList.add('v385Hide');
    if (!el('v385MeBtn')) {
      var me = (st && st.profile) || {};
      var stx = meStatusText();
      var btn = document.createElement('button');
      btn.type = 'button'; btn.id = 'v385MeBtn'; btn.className = 'v385Me';
      btn.setAttribute('data-act', 'openMyProfile');
      btn.setAttribute('aria-label', t('myProfile'));
      btn.innerHTML = avatarHtml385(me.avatar, me.nickname) +
        '<span class="v385MeTxt"><b id="v385MeName">' + esc(me.nickname || '') + '</b>' +
        '<small id="v385MeStatus">' + esc(stx || t('statusPh')) + '</small></span>';
      head.insertBefore(btn, head.firstChild);
    } else {
      /* 같은 렌더 안에서 프로필이 바뀌었을 수 있으니 글자만 동기화 */
      var nm = el('v385MeName'); if (nm && st && st.profile && nm.textContent !== String(st.profile.nickname || '')) nm.textContent = String(st.profile.nickname || '');
      syncMeStatus();
    }
    /* 오른쪽 4아이콘 보장 + 순서 고정: QR → 친구 추가 → 바로가기 → 설정 */
    var qr = ensureQrBtn(head);
    var hadAdd = !!el('ch3AddFriendBtn');
    var add = ensureAddBtn(head);
    var pin = ensurePinBtn(head);
    var set = head.querySelector('[data-act="openSettings"]');
    if (!set) {
      set = document.createElement('button');
      set.type = 'button'; set.className = 'ch3-iconbtn'; set.setAttribute('data-act', 'openSettings');
      set.setAttribute('aria-label', '설정'); set.innerHTML = '<svg class="ch3-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h10M18 7h2M4 12h4M12 12h8M4 17h10M18 17h2"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="16" cy="17" r="2"/></svg>';
      head.appendChild(set);
    }
    head.appendChild(qr); head.appendChild(add); head.appendChild(pin); head.appendChild(set);
    /* v424: 닫기(X) 버튼은 항상 맨 오른쪽 끝 — [친구+] [설정] [X] 순서 고정 (초기 깜빡임/순간이동 제거) */
    var closeEnd = head.querySelector('[data-act="close"]');
    if (closeEnd && head.lastChild !== closeEnd) { try { head.appendChild(closeEnd); } catch (eCE) { } }
    if (!hadAdd) {
      /* 새로 만든 친구 추가 버튼에 v384 받은 친구 요청 배지를 바로 입힌다 */
      try { if (window.jb384Beechat && typeof window.jb384Beechat.afterRender === 'function') window.jb384Beechat.afterRender(); } catch (e3) { }
    }
    return true;
  }
  function syncMeStatus() {
    var s = el('v385MeStatus'); if (!s) return;
    var stx = meStatusText();
    var tx = stx || t('statusPh');
    if (s.textContent !== tx) s.textContent = tx;
  }

  /* =====================================================================
     43 — 받은 친구 요청 섹션 제거 · 추천 친구 접힘 · 플랫 목록 · 5명마다 배너
     ===================================================================== */
  function removeRequestSection() {
    try {
      var sec = qs('#ch3Main [data-v368-reqsec="1"]');
      if (!sec) return 0;
      var nx = sec.nextElementSibling;
      if (nx && (nx.id === 'v368NoFriendReq' || (nx.classList && nx.classList.contains('ch3-list') && nx.querySelector('[data-act="acceptFriend"], [data-act="declineFriend"]')))) {
        if (nx.parentNode) nx.parentNode.removeChild(nx);
      }
      if (sec.parentNode) sec.parentNode.removeChild(sec);
      return 1;
    } catch (e) { return 0; }
  }
  function recToggleLabel() {
    var lab = recOpen ? t('recClose') : t('recOpen');
    return '<small class="v385RecHint" id="v385RecHint">' + esc(lab) + '</small><span class="v385RecChev" aria-hidden="true">▾</span>';
  }
  function applyRecState() {
    var head = el('v385RecToggle'); if (!head) return;
    head.setAttribute('aria-expanded', recOpen ? 'true' : 'false');
    var bodies = qsa('#ch3Main .v385RecBody');
    for (var i = 0; i < bodies.length; i++) { if (recOpen) bodies[i].removeAttribute('hidden'); else bodies[i].setAttribute('hidden', ''); }
    var hint = el('v385RecHint'); if (hint) hint.textContent = recOpen ? t('recClose') : t('recOpen');
  }
  function toggleRec() {
    recOpen = !recOpen;
    applyRecState();
    hap();
    return recOpen;
  }
  function decorateRecommended() {
    try {
      var main = el('ch3Main'); if (!main) return 0;
      if (el('v385RecToggle')) { applyRecState(); return 1; }
      var secs = qsa(':scope > .ch3-section', main);
      if (!secs.length) secs = qsa('#ch3Main .ch3-section');
      var recSec = null;
      var want = '추천 친구', wantEn = String(L(T.recommended) || '');
      for (var i = 0; i < secs.length; i++) {
        var tx = String(secs[i].textContent || '');
        if (tx.indexOf(want) >= 0 || (wantEn && tx.indexOf(wantEn) >= 0)) { recSec = secs[i]; break; }
      }
      if (!recSec) return 0;
      recSec.id = 'v385RecToggle';
      recSec.className = recSec.className + ' v385RecHead';
      recSec.setAttribute('role', 'button');
      recSec.setAttribute('tabindex', '0');
      recSec.setAttribute('aria-controls', 'v385RecBody');
      var lab = recSec.querySelector('span');
      if (lab && !lab.id) lab.id = 'v385RecLabel';
      if (!recSec.querySelector('.v385RecChev')) {
        var tmp = document.createElement('span');
        tmp.innerHTML = recToggleLabel();
        while (tmp.firstChild) recSec.appendChild(tmp.firstChild);
      }
      var nx = recSec.nextElementSibling; var n = 0;
      while (nx && !(nx.classList && nx.classList.contains('ch3-section'))) {
        nx.classList.add('v385RecBody');
        if (n === 0) nx.id = 'v385RecBody';
        n++;
        nx = nx.nextElementSibling;
      }
      applyRecState();
      return 1;
    } catch (e) { return 0; }
  }
  function slimBannerHtml() {
    return '<div class="v385SlimBanner" data-v385-aff-slot="1" role="note"><b>' + esc(t('bannerTitle')) + '</b><span>' + esc(t('bannerDesc')) + '</span></div>';
  }
  function decorateFriends(st) {
    if (!st || st.view !== 'tabs' || st.tab !== 'friends') return false;
    try { removeRequestSection(); } catch (e0) { }
    try { decorateRecommended(); } catch (e1) { }
    try {
      var prof = el('v366ProfileLine'); if (prof && el('v385MeBtn')) prof.classList.add('v385Hide');
    } catch (e2) { }
    try {
      var rows = qsa('#ch3Main .ch3-row[data-act="openProfileCard"]');
      if (!rows.length) return false;
      var list = rows[0].parentNode;
      if (list && list.classList) list.classList.add('v385FlatList');
      for (var i = 0; i < rows.length; i++) {
        var r = rows[i];
        var uid = r.getAttribute('data-uid') || '';
        var fr = null;
        if (uid && st.friends) for (var k = 0; k < st.friends.length; k++) if (st.friends[k] && st.friends[k].userId === uid) { fr = st.friends[k]; break; }
        var sm = r.querySelector('.ch3-rowmid small');
        if (sm && fr && fr.statusMsg) { var tx = String(fr.statusMsg); if (sm.textContent !== tx) sm.textContent = tx; }
      }
      /* 친구 5명마다 슬림 배너 (이미 있으면 다시 넣지 않음) */
      var have = list.querySelectorAll('.v385SlimBanner').length;
      var wantN = Math.floor(rows.length / 5);
      if (have === 0 && wantN > 0) {
        for (var j = 4; j < rows.length; j += 5) {
          var d = document.createElement('div');
          d.innerHTML = slimBannerHtml();
          var bn = d.firstChild;
          if (rows[j].parentNode) rows[j].parentNode.insertBefore(bn, rows[j].nextSibling);
        }
      }
    } catch (e3) { }
    return true;
  }

  /* =====================================================================
     44 — 다크 모드 (전역 html[data-theme] · theme_v1 연동)
     ===================================================================== */
  function isDark() { try { return document.documentElement.getAttribute('data-theme') === 'dark'; } catch (e) { return false; } }
  function setDark(on) {
    var next = on ? 'dark' : 'light';
    try {
      if (typeof window.applyTheme === 'function') window.applyTheme(next, true);
      else {
        document.documentElement.setAttribute('data-theme', next);
        try { localStorage.setItem('theme_v1', next); } catch (e0) { }
      }
    } catch (e1) { }
    try { if (typeof window.v273PaintTheme === 'function') window.v273PaintTheme(); } catch (e2) { }
    syncDarkRow();
    try { toast(next === 'dark' ? t('darkToastOn') : t('darkToastOff')); } catch (e3) { }
    return next;
  }
  function toggleDark() { var r = setDark(!isDark()); hap(); return r; }
  function syncDarkRow() {
    var sw = el('v385DarkSw'); if (!sw) return;
    var d = isDark();
    if (sw.classList) { if (d) sw.classList.add('on'); else sw.classList.remove('on'); }
    sw.setAttribute('aria-checked', d ? 'true' : 'false');
    var sub = el('v385DarkSub'); if (sub) sub.textContent = d ? t('darkOn') : t('darkOff');
  }
  function exitToTranslator() {
    try {
      var st = ch3State(); if (st) { try { st.sheet = null; } catch (e0) { } }
    } catch (e1) { }
    try {
      if (window.jb366Exit && typeof window.jb366Exit.exitToBase === 'function') { window.jb366Exit.exitToBase(); return true; }
    } catch (e2) { }
    try { if (window.jbCloseMessenger) window.jbCloseMessenger(); } catch (e3) { }
    return true;
  }
  function ensureSheetRows(st) {
    if (!st || !st.sheet || st.sheet.type !== 'settings') return false;
    var sheet = qs('#ch3App .ch3-sheet'); if (!sheet) return false;
    if (!el('v385DarkRow')) {
      var d = document.createElement('div');
      d.className = 'ch3-setrow'; d.id = 'v385DarkRow';
      d.innerHTML = '<div style="flex:1;min-width:0"><b>' + esc(t('darkMode')) + '</b><small id="v385DarkSub"></small></div>' +
        '<button type="button" class="ch3-switch" id="v385DarkSw" data-v385-act="toggleDark" role="switch" aria-checked="false" aria-label="' + esc(t('darkMode')) + '"><i></i></button>';
      var ticket = el('v366SetTicketRow');
      var anchor = ticket || qs('#v381OwnerEntry', sheet) || qs('.ch3-sheetbtn', sheet);
      if (anchor && anchor.parentNode === sheet) sheet.insertBefore(d, anchor); else sheet.appendChild(d);
    }
    if (!el('v385ExitBtn')) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'ch3-sheetbtn'; b.id = 'v385ExitBtn';
      b.textContent = t('exitToTranslator');
      var ghost = qs('.ch3-sheetbtn.ghost', sheet) || qs('.ch3-sheetbtn[data-act="sheetClose"]', sheet);
      if (ghost && ghost.parentNode === sheet) sheet.insertBefore(b, ghost); else sheet.appendChild(b);
    }
    syncDarkRow();
    return true;
  }

  /* =====================================================================
     이벤트 · afterRender · tick
     ===================================================================== */
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v385RecToggle')) { ev.preventDefault(); ev.stopPropagation(); toggleRec(); return; }
      if (tg.closest('#v385DarkSw')) { ev.preventDefault(); ev.stopPropagation(); toggleDark(); return; }
      if (tg.closest('#v385ExitBtn')) { ev.preventDefault(); ev.stopPropagation(); exitToTranslator(); return; }
    } catch (e) { }
  }
  function onDocKey(ev) {
    try {
      if (!ev || (ev.key !== 'Enter' && ev.key !== ' ' && ev.keyCode !== 13 && ev.keyCode !== 32)) return;
      var tg = ev.target;
      if (tg && tg.id === 'v385RecToggle') { ev.preventDefault(); toggleRec(); }
    } catch (e) { }
  }
  function afterRender385() {
    try { injectCss(); } catch (e0) { }
    var st = ch3State(); if (!st || !st.open) return;
    try { ensureHeader(st); } catch (e1) { }
    try { decorateFriends(st); } catch (e2) { }
    try { ensureSheetRows(st); } catch (e3) { }
  }
  function hookAfterRender() {
    try {
      var j = window.jb347Ch3;
      if (j && typeof j.afterRender === 'function' && !j.afterRender.__v385wrap) {
        var orig = j.afterRender;
        var w = function () { var r = orig.apply(this, arguments); try { afterRender385(); } catch (e) { } return r; };
        w.__v385wrap = true;
        j.afterRender = w;
        return true;
      }
    } catch (e0) { }
    return false;
  }
  var tickBusy = false;
  function tick() {
    if (tickBusy) return; tickBusy = true;
    try { if (document.hidden) { tickBusy = false; return; } } catch (eH) { }
    try { hookAfterRender(); } catch (e0) { }
    try {
      var st = ch3State();
      if (st && st.open) {
        var head = qs('#ch3App .ch3-header');
        if (head && st.view === 'tabs') {
          var qr = el('v366QrBtn'), add = el('ch3AddFriendBtn'), pin = el('ch3PinShortcutBtn'), set = head.querySelector('[data-act="openSettings"]');
          if (!qr || !add || !pin || !set || !head.classList.contains('v385MeHead')) ensureHeader(st);
          else if (head.lastElementChild !== set || set.previousElementSibling !== pin || pin.previousElementSibling !== add || add.previousElementSibling !== qr) ensureHeader(st);
          syncMeStatus();
          if (!el('v385MeBtn')) ensureHeader(st);
        }
        if (st.view === 'tabs' && st.tab === 'friends' && el('v385MeBtn')) {
          var prof = el('v366ProfileLine'); if (prof && !prof.classList.contains('v385Hide')) prof.classList.add('v385Hide');
          if (!el('v385RecToggle') || qsa('#ch3Main .v385FlatList').length === 0) decorateFriends(st);
        }
        if (st.sheet && st.sheet.type === 'settings') { ensureSheetRows(st); syncDarkRow(); }
      }
    } catch (e1) { }
    tickBusy = false;
  }

  var inited = false;
  function init() {
    if (inited) return; inited = true;
    try { injectCss(); } catch (e0) { }
    try { hookAfterRender(); } catch (e1) { }
    try { document.addEventListener('click', onDocClickCapture, true); } catch (e2) { }
    try { document.addEventListener('keydown', onDocKey, true); } catch (e3) { }
    try { setInterval(tick, 400); } catch (e4) { }
    try { setTimeout(function () { try { hookAfterRender(); } catch (e) { } }, 900); } catch (e5) { }
  }

  window.jb385Beechat = {
    version: VERSION, T: T, t: t,
    ensureHeader: ensureHeader, decorateFriends: decorateFriends, toggleRec: toggleRec,
    recOpen: function () { return recOpen; }, setRecOpen: function (v) { recOpen = !!v; applyRecState(); return recOpen; },
    isDark: isDark, setDark: setDark, toggleDark: toggleDark,
    ensureSheetRows: ensureSheetRows, exitToTranslator: exitToTranslator,
    meStatusText: meStatusText, slimBannerHtml: slimBannerHtml,
    afterRender: afterRender385, tick: tick
  };

  try {
    if (typeof document === 'undefined') { /* 단독 실행 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
