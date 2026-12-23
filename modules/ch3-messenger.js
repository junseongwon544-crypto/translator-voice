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
    appSub: { ko: '비챗', en: 'Messenger', ja: 'メッセンジャー', zh: '聊天', th: 'แชท', vi: 'Trò chuyện', es: 'Mensajería' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar' },
    settings: { ko: '설정', en: 'Settings', ja: '設定', zh: '设置', th: 'ตั้งค่า', vi: 'Cài đặt', es: 'Ajustes' },
    settingsTitle: { ko: 'BeeChat 설정', en: 'BeeChat settings', ja: 'BeeChat 設定', zh: 'BeeChat 设置', th: 'ตั้งค่า BeeChat', vi: 'Cài đặt BeeChat', es: 'Ajustes de BeeChat' },
    notifyMode: { ko: '알림 방식', en: 'Notification style', ja: '通知の方式', zh: '通知方式', th: 'รูปแบบการแจ้งเตือน', vi: 'Kiểu thông báo', es: 'Estilo de notificación' },
    notifySound: { ko: '🔔 소리', en: '🔔 Sound', ja: '🔔 サウンド', zh: '🔔 声音', th: '🔔 เสียง', vi: '🔔 Âm thanh', es: '🔔 Sonido' },
    notifyVibrate: { ko: '📳 진동', en: '📳 Vibrate', ja: '📳 バイブ', zh: '📳 震动', th: '📳 สั่น', vi: '📳 Rung', es: '📳 Vibración' },
    notifySilent: { ko: '🔕 무음', en: '🔕 Silent', ja: '🔕 サイレント', zh: '🔕 静音', th: '🔕 เงียบ', vi: '🔕 Im lặng', es: '🔕 Silencio' },
    notifyModeDesc: { ko: 'BeeChat 알림이 오면 소리·진동·무음 중 어떻게 알려 줄지 골라요', en: 'Choose how BeeChat alerts you for new messages' },
    notifyModeSaved: { ko: '알림 방식을 바꿨어요', en: 'Notification style changed' },
    notifyPreview: { ko: '🔔 알림 미리보기', en: '🔔 Preview notification' },
    notifyPreviewSound: { ko: '🔔 (소리) 새 쪽지가 도착했어요', en: '🔔 (Sound) New message arrived' },
    notifyPreviewVibrate: { ko: '📳 (진동) 새 쪽지가 도착했어요', en: '📳 (Vibrate) New message arrived' },
    notifyPreviewSilent: { ko: '🔕 (무음) 새 쪽지가 도착했어요', en: '🔕 (Silent) New message arrived' },
    profileCardTitle: { ko: '프로필 카드', en: 'Profile card' },
    pinShortcut: { ko: '📲 홈 화면에 추가', en: '📲 Add to home screen', ja: '📲 ホーム画面に追加', zh: '📲 添加到主屏幕', th: '📲 เพิ่มไปที่หน้าจอหลัก', vi: '📲 Thêm vào màn hình chính', es: '📲 Añadir a la pantalla de inicio' },
    pinRequested: { ko: '홈 화면에 BeeChat 바로가기를 추가하고 있어요', en: 'Adding the BeeChat shortcut to your home screen', ja: 'ホーム画面に BeeChat ショートカットを追加しています', zh: '正在将 BeeChat 快捷方式添加到主屏幕', th: 'กำลังเพิ่มทางลัด BeeChat ไปที่หน้าจอหลัก', vi: 'Đang thêm lối tắt BeeChat vào màn hình chính', es: 'Añadiendo el acceso directo de BeeChat a la pantalla de inicio' },
    pinUnavailable: { ko: '앱 설치 후 홈 화면에 BeeChat 바로가기를 추가할 수 있어요', en: 'After installing the app, you can add a BeeChat shortcut to your home screen', ja: 'アプリをインストールすると、ホーム画面に BeeChat ショートカットを追加できます', zh: '安装应用后，即可将 BeeChat 快捷方式添加到主屏幕', th: 'หลังติดตั้งแอป คุณสามารถเพิ่มทางลัด BeeChat ไปที่หน้าจอหลักได้', vi: 'Sau khi cài ứng dụng, bạn có thể thêm lối tắt BeeChat vào màn hình chính', es: 'Después de instalar la app, puedes añadir un acceso directo de BeeChat a la pantalla de inicio' },
    tabFriends: { ko: '친구', en: 'Friends', ja: '友だち', zh: '好友', th: 'เพื่อน', vi: 'Bạn bè', es: 'Amigos' },
    tabChats: { ko: '채팅', en: 'Chats', ja: 'チャット', zh: '聊天', th: 'แชท', vi: 'Trò chuyện', es: 'Chats' },
    tabRequests: { ko: '요청', en: 'Requests', ja: 'リクエスト', zh: '请求', th: 'คำขอ', vi: 'Yêu cầu', es: 'Solicitudes' },
    loading: { ko: '불러오는 중…', en: 'Loading…' },
    toastError: { ko: '잠시 후 다시 시도해 주세요', en: 'Please try again in a moment' },

    myProfile: { ko: '내 프로필', en: 'My profile' },
    editProfile: { ko: '프로필 편집', en: 'Edit profile' },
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
    noFriendRequests: { ko: '받은 친구 요청이 없어요', en: 'No friend requests' },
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
    var c = String(code || '').toUpperCase();
    var map = { KR: '🇰🇷', JP: '🇯🇵', CN: '🇨🇳', TH: '🇹🇭', VN: '🇻🇳', ES: '🇪🇸', FR: '🇫🇷', US: '🇺🇸', GB: '🇬🇧', DE: '🇩🇪' };
    return map[c] || '🌏';
  }
  function countryLabel(code) {
    var c = String(code || '').toUpperCase();
    if (!c) return '';
    return flagOf(c) + ' ' + c;
  }
  function avatarHtml(av, name, cls) {
    var c = 'ch3-av' + (cls ? ' ' + cls : '');
    if (av && av.type === 'photo' && av.fileId) {
      var prev = state.previews[av.fileId];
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
    notifyMode: 'sound'
  };
  var LS_NOTIFY = 'jb_ch3_notify_mode';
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

  function seedMock() {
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
      if (patch.country !== undefined) s.me.country = String(patch.country).trim().toUpperCase().slice(0, 40);
      if (patch.city !== undefined) s.me.city = String(patch.city).trim().slice(0, 40);
      if (patch.discoverable !== undefined) s.me.discoverable = !!patch.discoverable;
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
    try { tk = window.JB_CH3_SESSION || localStorage.getItem(LS_SESSION) || ''; } catch (e) { tk = ''; }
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
    async getMessages(roomId) { return await apiFetch('/rooms/' + encodeURIComponent(roomId) + '/messages?limit=100'); },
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

  function api() { return (apiBase()) ? realApi : mockApi; }
  function isMock() { return !apiBase(); }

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

  async function loadAll() {
    var a = api();
    state.loading = true;
    try {
      var res = await Promise.all([a.getProfile(), a.getFriends(), a.getFriendRequests(), a.getRecommended(), a.getRooms()]);
      var p = res[0];
      state.profile = p.profile;
      state.profileCache[p.profile.userId] = p.card || mockPub(p.profile);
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
  }

  async function refreshRooms() {
    try {
      var r = await api().getRooms();
      state.rooms = (r && r.items) || [];
      state.counts = (r && r.counts) || { requests: 0, unread: 0 };
    } catch (e) { /* ignore */ }
  }

  function openRoomListRefresh() { render(); }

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
      '.ch3-composer textarea{flex:1;min-height:38px;max-height:92px;resize:none;border:1.5px solid #E8DEC5;border-radius:19px;padding:9px 12px;font-family:inherit;font-size:13.5px;font-weight:600;color:#2B2110;background:#FBF7EF;outline:none}',
      '.ch3-send{flex:none;height:38px;padding:0 13px;border-radius:19px;border:1.5px solid #2B2110;background:#FFD43B;font-weight:900;font-size:12.5px;font-family:inherit;cursor:pointer;box-shadow:0 1.5px 0 #2B2110}',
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
      '.ch3-toast{position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom,0px));transform:translate(-50%,10px);z-index:100000;max-width:86vw;padding:10px 14px;border-radius:14px;background:#2B2110;color:#FFF8D9;font-size:12.5px;font-weight:800;opacity:0;pointer-events:none;transition:opacity .18s,transform .18s;text-align:center;line-height:1.35;box-shadow:0 4px 14px rgba(0,0,0,.25)}',
      '.ch3-toast.show{opacity:1;transform:translate(-50%,0)}',
      '.ch3-launcher{position:fixed;right:12px;bottom:calc(86px + env(safe-area-inset-bottom,0px));z-index:99980;height:42px;padding:0 13px;border-radius:999px;border:2px solid #2B2110;background:#FFD43B;color:#2B2110;font-family:inherit;font-size:12.5px;font-weight:900;display:inline-flex;align-items:center;gap:5px;box-shadow:0 3px 0 #2B2110;cursor:pointer}',
      '.ch3-launcher[hidden]{display:none}',
      '.ch3-lightbox{position:absolute;inset:0;z-index:99996;background:rgba(20,15,5,.86);display:flex;align-items:center;justify-content:center;padding:16px}',
      '.ch3-lightbox img{max-width:100%;max-height:100%;border-radius:14px}',
      '.ch3-lightbox button{position:absolute;top:14px;right:14px}'
    ].join('\n');
    var st = el('style', 'ch3Style'); st.textContent = css;
    (document.head || document.documentElement).appendChild(st);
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
    return '<header class="ch3-header">' +
      '<button type="button" class="ch3-iconbtn" data-act="close" aria-label="' + esc(t('closeAria')) + '">✕</button>' +
      '<div class="ch3-brand"><span class="ch3-bee" aria-hidden="true">🐝</span>' +
      '<span class="ch3-brandtxt"><b class="ch3-brandname">' + APP_NAME + '</b><i class="ch3-brandsub">' + esc(t('appSub')) + '</i></span></div>' +
      '<button type="button" id="ch3PinShortcutBtn" class="ch3-pinbtn" data-act="pinShortcut" aria-label="' + esc(t('pinShortcut')) + '">' + esc(t('pinShortcut')) + '</button>' +
      '<button type="button" class="ch3-iconbtn" data-act="openSettings" aria-label="' + esc(t('settings')) + '">⚙️</button>' +
      '</header>';
  }

  function tabbarHtml() {
    function tabBtn(tab, icon, label, badge, red) {
      var on_ = state.tab === tab ? ' on' : '';
      var b = '';
      if (badge > 0) b = '<span class="ch3-badge' + (red ? '' : '') + '">' + (badge > 99 ? '99+' : badge) + '</span>';
      return '<button type="button" class="ch3-tab' + on_ + '" data-act="tab" data-tab="' + tab + '" role="tab" aria-selected="' + (state.tab === tab) + '"><i>' + icon + '</i>' + esc(label) + b + '</button>';
    }
    return '<nav class="ch3-tabs" role="tablist">' +
      tabBtn('friends', '👥', t('tabFriends'), 0, false) +
      tabBtn('chats', '💬', t('tabChats'), state.counts.unread || 0, false) +
      tabBtn('requests', '📥', t('tabRequests'), state.counts.requests || 0, true) +
      '</nav>';
  }

  function friendsHtml() {
    var me = state.profile || {};
    var html = '';
    html += '<button type="button" class="ch3-mycard" data-act="openMyProfile">' + avatarHtml(me.avatar, me.nickname, '') +
      '<span class="ch3-myinfo"><b>' + esc(me.nickname || '') + '</b>' +
      '<span class="ch3-sub">' + esc(countryLabel(me.country) || '🌏') + '</span><br>' +
      '<span class="ch3-chip' + (me.discoverable === false ? ' off' : '') + '">' + esc(t('recommendVisible')) + ' ' + (me.discoverable === false ? 'OFF' : 'ON') + '</span></span>' +
      '<span class="ch3-edit">✏️ ' + esc(t('editProfile')) + '</span></button>';

    if (state.requests.length) {
      html += '<div class="ch3-section"><span>' + esc(t('friendRequests')) + '</span><small>' + state.requests.length + '</small></div><div class="ch3-list">';
      for (var i = 0; i < state.requests.length; i++) {
        var rq = state.requests[i]; var rp = rq.profile || {};
        html += '<div class="ch3-row" style="cursor:default">' + avatarHtml(rp.avatar, rp.nickname, '') +
          '<span class="ch3-rowmid"><b>' + esc(rp.nickname || '') + '</b><small>' + esc(countryLabel(rp.country)) + '</small></span>' +
          '<button type="button" class="ch3-mini" data-act="declineFriend" data-uid="' + esc(rq.userId) + '">' + esc(t('decline')) + '</button>' +
          '<button type="button" class="ch3-mini" style="background:#FFD43B;border-color:#2B2110" data-act="acceptFriend" data-uid="' + esc(rq.userId) + '">' + esc(t('accept')) + '</button></div>';
      }
      html += '</div>';
    }

    html += '<div class="ch3-section"><span>' + esc(t('recommended')) + '</span></div>';
    if (!state.recommended.length) {
      html += '<div class="ch3-empty">' + esc(t('noRecommended')) + '</div>';
    } else {
      html += '<div class="ch3-rec-row">';
      for (var j = 0; j < state.recommended.length; j++) {
        var rc = state.recommended[j];
        var isReq = !!state.requested[rc.userId] || !!rc.requested;
        html += '<div class="ch3-reccard" data-uid="' + esc(rc.userId) + '">' + avatarHtml(rc.avatar, rc.nickname, '') +
          '<b>' + esc(rc.nickname) + '</b><span class="ch3-sub">' + esc(countryLabel(rc.country)) + '</span>' +
          '<span class="ch3-reclabel">' + esc(t('recLabel')) + '</span>' +
          '<button type="button" class="ch3-btn ch3-mini' + (isReq ? '' : ' ch3-primary') + '" data-act="recAdd" data-uid="' + esc(rc.userId) + '"' + (isReq ? ' disabled' : '') + '>' + esc(isReq ? t('requested') : t('addFriend')) + '</button>' +
          '<button type="button" class="ch3-btn ch3-mini ch3-ghost" data-act="recMsg" data-uid="' + esc(rc.userId) + '">' + esc(t('sendNote')) + '</button>' +
          '</div>';
      }
      html += '</div>';
    }

    html += '<div class="ch3-section"><span>' + esc(t('friendsList')) + '</span><small>' + state.friends.length + '</small></div>';
    if (!state.friends.length) {
      html += '<div class="ch3-empty">' + esc(t('noFriends')) + '</div>';
    } else {
      html += '<div class="ch3-list">';
      for (var k = 0; k < state.friends.length; k++) {
        var fr = state.friends[k];
        html += '<button type="button" class="ch3-row" data-act="openProfileCard" data-uid="' + esc(fr.userId) + '">' + avatarHtml(fr.avatar, fr.nickname, '') +
          '<span class="ch3-rowmid"><b>' + esc(fr.nickname) + '</b><small>' + esc(countryLabel(fr.country)) + '</small></span><span style="color:#B7A77E;font-weight:900">›</span></button>';
      }
      html += '</div>';
    }
    return html;
  }

  function chatsHtml() {
    if (!state.rooms.length) return '<div class="ch3-empty" style="padding-top:48px">' + esc(t('noChats')) + '</div>';
    var items = state.rooms.slice();
    items.sort(function (a, b) { return (b.lastAt || 0) - (a.lastAt || 0); });
    var html = '';
    for (var i = 0; i < items.length; i++) {
      var r = items[i];
      var av = r.type === 'group' ? '<span class="ch3-av ch3-av-group">👥</span>' : avatarHtml(r.avatar || (r.peer && r.peer.avatar), r.name, '');
      var preview = r.lastMessage ? r.lastMessage.preview : '';
      if (r.state === 'request' && r.outgoingRequest) preview = '[' + t('outgoingRequest') + '] ' + preview;
      var time = fmtTime(r.lastAt);
      var bellOff = r.muted || r.notify === false;
      var bell = r.left ? '' : '<button type="button" class="ch3-bell' + (bellOff ? ' off' : '') + '" data-act="toggleMute" data-rid="' + esc(r.roomId) + '" aria-label="' + esc(bellOff ? t('notifyOff') : t('notifyOn')) + '">' + (bellOff ? '🔕' : '🔔') + '</button>';
      var badge = '';
      if (r.left) {
        badge = '<span class="ch3-newbadge">' + esc(t('newPosts', { n: r.newCount || r.unread || 0 })) + '</span>' +
          '<button type="button" class="ch3-joinbtn" data-act="joinRoom" data-rid="' + esc(r.roomId) + '">' + esc(t('rejoin')) + '</button>';
      } else if (r.unread > 0) {
        badge = '<span class="ch3-unread">' + (r.unread > 99 ? '99+' : r.unread) + '</span>';
      }
      var tag = (r.state === 'request' && r.outgoingRequest) ? '<span class="ch3-tag">' + esc(t('outgoingRequest')) + '</span>' : '';
      var subExtra = '';
      html += '<div class="ch3-room' + (r.left ? ' ch3-left' : '') + '" data-act="openRoom" data-rid="' + esc(r.roomId) + '" role="button" tabindex="0">' + av +
        '<div class="ch3-roommid"><div class="ch3-roomtop"><b>' + esc(r.name || '') + '</b>' + tag + '<span class="ch3-time">' + esc(time) + '</span></div>' +
        '<div class="ch3-roomsub">' + esc(preview || '') + '</div>' + (r.left ? '<div class="ch3-roomsub" style="color:#B36A1E">' + esc(t('leftBanner', { n: r.newCount || 0 })) + '</div>' : '') + '</div>' +
        '<div class="ch3-roomright">' + bell + badge + '</div></div>';
    }
    return html;
  }

  function requestsHtml() {
    var myId = (state.profile && state.profile.userId) || 'me';
    var reqs = [];
    for (var i = 0; i < state.rooms.length; i++) {
      var r = state.rooms[i];
      if (r.state === 'request' && r.requestFor === myId) reqs.push(r);
    }
    var html = '<div class="ch3-section" style="margin-top:2px"><span>' + esc(t('requestBoxTitle')) + '</span><small>' + reqs.length + '</small></div>' +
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
        '<button type="button" class="ch3-danger" data-act="reqBlock" data-uid="' + esc(q.peer && q.peer.userId) + '" data-rid="' + esc(q.roomId) + '">' + esc(t('block')) + '</button></span></div>' +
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
      '<button type="button" class="ch3-iconbtn" data-act="roomBack" aria-label="' + esc(t('backAria')) + '">←</button>' +
      '<div class="ch3-roomtitle"><b>' + esc(title) + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : '') + '</div>' +
      (r.left ? '' : '<button type="button" class="ch3-iconbtn" data-act="roomBell" aria-label="' + esc((r.muted || r.notify === false || r.state === 'request') ? t('notifyOff') : t('notifyOn')) + '">' + ((r.muted || r.notify === false || r.state === 'request') ? '🔕' : '🔔') + '</button>') +
      '<button type="button" class="ch3-iconbtn" data-act="roomCall" aria-label="' + esc(t('callTitle')) + '">📞</button>' +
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
    html += '<div class="ch3-msgs" id="ch3Msgs">';
    if (!state.messages.length) {
      html += '<div class="ch3-empty">' + esc(t('messagePlaceholder')) + '</div>';
    } else {
      html += '<div class="ch3-daysep">' + esc(t('chats')) + '</div>';
      for (var i = 0; i < state.messages.length; i++) html += messageHtml(state.messages[i], r, myId);
    }
    html += '</div>';
    if (!r.left) {
      var draft = state.drafts[r.roomId] || '';
      html += '<div class="ch3-composer">' +
        '<button type="button" class="ch3-plus" data-act="openAttach" aria-label="' + esc(t('attach')) + '">＋</button>' +
        '<textarea id="ch3Input" rows="1" placeholder="' + esc(t('messagePlaceholder')) + '" data-rid="' + esc(r.roomId) + '">' + esc(draft) + '</textarea>' +
        '<button type="button" class="ch3-send" data-act="sendText">' + esc(t('send')) + '</button>' +
        '</div>';
    }
    return html;
  }

  function messageHtml(m, r, myId) {
    var mine = m.from === myId;
    var html = '<div class="ch3-msg' + (mine ? ' mine' : '') + '" data-mid="' + esc(m.id) + '">';
    if (!mine && r.type === 'group') html += '<div class="ch3-sender">' + esc(m.fromName || '') + '</div>';
    if (m.type === 'contact_card') {
      var c = m.contactCard || {};
      html += '<div class="ch3-card"><div class="ch3-cardhead">' + avatarHtml(c.avatar, c.displayName, 'ch3-av-sm') +
        '<div><b>' + esc(c.displayName || '') + '</b><small>' + esc(c.revoked ? t('cardRevoked') : (c.phone || c.phoneMasked || t('cardNoPhone'))) + '</small></div></div>' +
        '<div class="ch3-cardbtns">' +
        '<button type="button" class="ch3-callbtn" data-act="cardCall" data-uid="' + esc(m.from) + '" data-name="' + esc(c.displayName || m.fromName || '') + '">' + esc(t('cardCall')) + '</button>' +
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
      html += '<div class="ch3-filebubble">📎 <b>' + esc(m.attach.name || '') + '</b><small>' + esc(fmtSize(m.attach.size)) + '</small></div>';
      if (m.text) html += '<div class="ch3-bubble" style="margin-top:4px">' + esc(m.text) + '</div>';
    } else {
      html += '<div class="ch3-bubble">' + esc(m.text || '') + '</div>';
    }
    html += '<div class="ch3-mtime">' + esc(fmtTime(m.at)) + '</div></div>';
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
      var h = '<div class="ch3-sheet-title">⚙️ ' + esc(t('settingsTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div>';
      if (isMock()) h += '<div class="ch3-reportnote">' + esc(t('demoNote')) + '</div>';
      h += '<div class="ch3-setrow"><div style="flex:1"><b>' + esc(t('recommendVisible')) + '</b><small>' + esc(d ? t('recommendOnDesc') : t('recommendOff')) + '</small></div>' +
        '<button type="button" class="ch3-switch' + (d ? ' on' : '') + '" data-act="toggleDiscoverable" role="switch" aria-checked="' + (d ? 'true' : 'false') + '" aria-label="' + esc(t('recommendVisible')) + '"><i></i></button></div>';
      h += '<div class="ch3-setrow" style="flex-direction:column;align-items:stretch;gap:8px"><div><b>' + esc(t('notifyMode')) + '</b><small>' + esc(t('notifyModeDesc')) + '</small></div>' +
        '<div class="ch3-seg" role="group" aria-label="' + esc(t('notifyMode')) + '">' +
        '<button type="button" class="ch3-segbtn' + (state.notifyMode === 'sound' ? ' on' : '') + '" data-act="setNotifyMode" data-mode="sound" aria-pressed="' + (state.notifyMode === 'sound') + '">' + esc(t('notifySound')) + '</button>' +
        '<button type="button" class="ch3-segbtn' + (state.notifyMode === 'vibrate' ? ' on' : '') + '" data-act="setNotifyMode" data-mode="vibrate" aria-pressed="' + (state.notifyMode === 'vibrate') + '">' + esc(t('notifyVibrate')) + '</button>' +
        '<button type="button" class="ch3-segbtn' + (state.notifyMode === 'silent' ? ' on' : '') + '" data-act="setNotifyMode" data-mode="silent" aria-pressed="' + (state.notifyMode === 'silent') + '">' + esc(t('notifySilent')) + '</button>' +
        '</div></div>';
      h += '<button type="button" class="ch3-sheetbtn" data-act="previewNotify">' + esc(t('notifyPreview')) + '<small>' + esc(state.notifyMode === 'sound' ? t('notifySound') : (state.notifyMode === 'vibrate' ? t('notifyVibrate') : t('notifySilent'))) + '</small></button>';
      h += '<button type="button" class="ch3-sheetbtn" data-act="pinShortcut">' + esc(t('pinShortcut')) + '</button>';
      if (isMock()) h += '<button type="button" class="ch3-sheetbtn ghost" data-act="resetMock">' + esc(t('resetDemo')) + '</button>';
      h += '<button type="button" class="ch3-sheetbtn ghost" data-act="sheetClose">' + esc(t('close')) + '</button>';
      return sheetWrap(h);
    }
    if (type === 'profileEdit') {
      var p = state.profile || {};
      return sheetWrap('<div class="ch3-sheet-title">✏️ ' + esc(t('editProfile')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
        '<div class="ch3-field"><label>' + esc(t('nickname')) + '</label><input id="ch3NickInput" maxlength="24" value="' + esc(p.nickname || '') + '"></div>' +
        '<div class="ch3-field"><label>' + esc(t('country')) + '</label><input id="ch3CountryInput" maxlength="40" value="' + esc(p.country || '') + '" placeholder="KR"></div>' +
        '<div class="ch3-field"><label>' + esc(t('city')) + '</label><input id="ch3CityInput" maxlength="40" value="' + esc(p.city || '') + '"></div>' +
        '<button type="button" class="ch3-btn ch3-primary" style="width:100%;height:42px" data-act="profileSave">' + esc(t('save')) + '</button>');
    }
    if (type === 'profileCard') {
      var uid = state.sheetData.uid || '';
      var pr = findProfile(uid);
      if (!pr) pr = { userId: uid, nickname: '', country: '', avatar: null };
      var isFriend = false;
      for (var i = 0; i < state.friends.length; i++) if (state.friends[i].userId === uid) isFriend = true;
      var isReq = !!state.requested[uid];
      var h2 = '<div class="ch3-sheet-title">' + esc(t('profileCardTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
        '<div class="ch3-profilecard">' + avatarHtml(pr.avatar, pr.nickname, 'ch3-av-lg') + '<b>' + esc(pr.nickname) + '</b><span>' + esc(countryLabel(pr.country) || '🌏') + '</span></div>';
      if (isFriend) {
        h2 += '<button type="button" class="ch3-sheetbtn" data-act="cardChat" data-uid="' + esc(uid) + '">💬 ' + esc(t('chat1to1')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardCallSheet" data-uid="' + esc(uid) + '" data-mode="dm" data-name="' + esc(pr.nickname) + '">' + esc(t('callNormal')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardCallSheet" data-uid="' + esc(uid) + '" data-mode="interp" data-name="' + esc(pr.nickname) + '">' + esc(t('callInterp')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardSendContact" data-uid="' + esc(uid) + '">📇 ' + esc(t('sendContact')) + '</button>';
      } else {
        h2 += '<button type="button" class="ch3-sheetbtn' + (isReq ? '' : '') + '" data-act="recAdd" data-uid="' + esc(uid) + '"' + (isReq ? ' disabled' : '') + '>➕ ' + esc(isReq ? t('requested') : t('addFriend')) + '</button>' +
          '<button type="button" class="ch3-sheetbtn" data-act="cardChat" data-uid="' + esc(uid) + '">💬 ' + esc(t('sendNote')) + '</button>';
      }
      return sheetWrap(h2);
    }
    if (type === 'call') {
      var mode = state.sheetData.mode || 'dm';
      var nm = state.sheetData.name || '';
      var h3 = '<div class="ch3-sheet-title">' + esc(t('callTitle')) + (nm ? ' <span style="font-size:12px;color:#7A6A42">· ' + esc(nm) + '</span>' : '') + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div>';
      if (mode === 'group') {
        h3 += '<button type="button" class="ch3-callopt" data-act="callPick" data-kind="group" data-mode="group">' + esc(t('groupCallBtn')) + '<small>' + esc(t('groupCallOnly')) + '</small></button>';
      } else {
        h3 += '<button type="button" class="ch3-callopt" data-act="callPick" data-kind="normal" data-mode="normal" data-uid="' + esc(state.sheetData.uid || '') + '" data-name="' + esc(nm) + '">' + esc(t('callNormal')) + '<small>' + esc(t('callNormalDesc')) + '</small></button>' +
          '<button type="button" class="ch3-callopt" data-act="callPick" data-kind="interp" data-mode="interp" data-uid="' + esc(state.sheetData.uid || '') + '" data-name="' + esc(nm) + '">' + esc(t('callInterp')) + '<small>' + esc(t('callInterpDesc')) + '</small></button>' +
          '<div class="ch3-reportnote" style="margin-top:10px">' + esc(t('callNote')) + '</div>';
      }
      return sheetWrap(h3);
    }
    if (type === 'attach') {
      return sheetWrap('<div class="ch3-sheet-title">＋ ' + esc(t('attachTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
        '<button type="button" class="ch3-sheetbtn" data-act="attachPick" data-kind="image">' + esc(t('attachPhoto')) + '</button>' +
        '<button type="button" class="ch3-sheetbtn" data-act="attachPick" data-kind="file">' + esc(t('attachFile')) + '</button>' +
        '<button type="button" class="ch3-sheetbtn" data-act="attachPick" data-kind="contact">' + esc(t('attachContact')) + '</button>' +
        '<div class="ch3-reportnote" style="margin-top:10px">' + esc(t('attachNote')) + '</div>');
    }
    if (type === 'report') {
      var reasons = [['spam', 'reportSpam'], ['abuse', 'reportAbuse'], ['scam', 'reportScam'], ['other', 'reportOther']];
      var h4 = '<div class="ch3-sheet-title">🚨 ' + esc(t('reportTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div><div class="ch3-reasons">';
      for (var q = 0; q < reasons.length; q++) {
        h4 += '<button type="button" class="ch3-reason' + (state.reportReason === reasons[q][0] ? ' on' : '') + '" data-act="pickReason" data-reason="' + reasons[q][0] + '">' + esc(t(reasons[q][1])) + '</button>';
      }
      h4 += '</div><textarea id="ch3ReportDetail" maxlength="500" placeholder="' + esc(t('reportDetail')) + '"></textarea>' +
        '<button type="button" class="ch3-btn ch3-primary" style="width:100%;height:42px;margin-top:10px" data-act="submitReport">' + esc(t('reportSubmit')) + '</button>';
      return sheetWrap(h4);
    }
    if (type === 'block') {
      var bn = state.sheetData.name || '';
      return sheetWrap('<div class="ch3-sheet-title">🚫 ' + esc(t('blockTitle')) + '<button type="button" class="ch3-sheet-x" data-act="sheetClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
        (bn ? '<div class="ch3-profilecard" style="padding-top:0"><b>' + esc(bn) + '</b></div>' : '') +
        '<div class="ch3-reportnote">' + esc(t('blockDesc')) + '</div>' +
        '<button type="button" class="ch3-btn" style="width:100%;height:42px;margin-bottom:8px" data-act="sheetClose">' + esc(t('cancel')) + '</button>' +
        '<button type="button" class="ch3-btn ch3-primary" style="width:100%;height:42px;background:#FF8A8A" data-act="confirmBlock">' + esc(t('blockConfirm')) + '</button>');
    }
    if (type === 'lightbox') {
      var src = state.sheetData.src || '';
      return '<div class="ch3-lightbox" data-act="sheetClose"><img src="' + esc(src) + '" alt=""><button type="button" class="ch3-iconbtn" data-act="sheetClose">✕</button></div>';
    }
    return '';
  }

  function mainHtml() {
    if (state.view === 'room') return roomHtml();
    if (state.tab === 'chats') return chatsHtml();
    if (state.tab === 'requests') return requestsHtml();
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
    if (prevMain && prevScroll !== null) {
      var nm = $('ch3Msgs'); if (nm) nm.scrollTop = prevScroll;
    }
    if (state.view === 'room' && lastRenderedRoomId !== state.roomId) {
      lastRenderedRoomId = state.roomId;
      scrollRoomToBottom();
    }
    if (state.view === 'tabs' && state.tab === 'chats') lastRenderedRoomId = null;
    if (launcherEl) launcherEl.hidden = true;
    ensurePreviews();
    if (state.view === 'room') {
      var inp = $('ch3Input');
      if (inp && state.focusInput) { try { inp.focus(); } catch (e) {} state.focusInput = false; }
    }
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
    injectStyle();
    ensureRoot();
    ensureToast();
    applyMockMode();
    state.lang = state.lang || detectLang();
    state.open = true;
    document.body.classList.add('ch3-open');
    if (opts.tab) state.tab = opts.tab;
    if (opts.roomId) { state.view = 'room'; state.roomId = opts.roomId; } else { state.view = 'tabs'; state.roomId = null; }
    ensureRoot().hidden = false;
    ensureRoot().innerHTML = '<main class="ch3-main"><div class="ch3-empty" style="padding-top:60px">' + esc(t('loading')) + '</div></main>';
    await loadAll();
    if (state.view === 'room' && state.roomId) await openRoom(state.roomId, true);
    render();
    if (launcherEl) launcherEl.hidden = true;
  }

  function closeApp() {
    state.open = false;
    state.view = 'tabs'; state.roomId = null; state.sheet = null;
    try { document.body.classList.remove('ch3-open'); } catch (e) {}
    if (rootEl) rootEl.hidden = true;
    if (launcherEl) launcherEl.hidden = !!(window.JB_CH3_HIDE_LAUNCHER);
    try {
      if (location.hash === '#messenger') history.replaceState(null, '', location.pathname + location.search);
    } catch (e2) {}
  }

  async function openRoom(roomId, silent) {
    state.view = 'room';
    state.roomId = roomId;
    state.sheet = null;
    state.room = null;
    state.messages = [];
    if (!silent) render();
    try {
      var res = await api().getMessages(roomId);
      state.room = res.room;
      state.messages = res.items || [];
      var myId = (state.profile && state.profile.userId) || 'me';
      if (state.room && state.room.state !== 'request' && !state.room.left) {
        try { await api().readRoom(roomId); state.room.unread = 0; state.messages.forEach(function (m) { if (m.from !== myId) { /* read */ } }); } catch (eR) {}
        /* 목록의 안읽음도 0으로 */
        for (var i = 0; i < state.rooms.length; i++) if (state.rooms[i].roomId === roomId) { state.rooms[i].unread = 0; }
      }
      if (!silent) { render(); scrollRoomToBottom(); }
      else { scrollRoomToBottom(); }
    } catch (e) {
      toast(errMsg(e));
      state.view = 'tabs';
      state.roomId = null;
      render();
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

  async function switchTab(tab) {
    state.tab = tab; state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = [];
    await refreshRooms();
    render();
  }

  function onPinShortcut() {
    var called = false;
    try {
      if (window.AndroidNative && typeof window.AndroidNative.pinMessengerShortcut === 'function') {
        window.AndroidNative.pinMessengerShortcut();
        called = true;
      }
    } catch (e) { called = false; }
    if (called) toast(t('pinRequested'));
    else toast(t('pinUnavailable'));
  }

  function sheetClose() { state.sheet = null; render(); }

  async function sendTextAction() {
    if (state.busy || !state.roomId || !state.room) return;
    var inp = $('ch3Input');
    var text = inp ? String(inp.value || '') : (state.drafts[state.roomId] || '');
    text = text.trim();
    if (!text) return;
    var wasRequest = state.room.state === 'request' && state.room.requestFor === ((state.profile && state.profile.userId) || 'me');
    state.busy = true;
    state.drafts[state.roomId] = '';
    try {
      var res = await api().sendMessage(state.roomId, { text: text });
      if (res && res.ok) {
        if (res.promoted || (wasRequest && res.roomState === 'accepted')) {
          state.busy = false;
          toast(t('requestAcceptedToast'));
          state.sheet = null;
          await switchTab('chats');
          if (res.promoted) await refreshRooms();
          render();
          return;
        }
        state.busy = false;
        state.focusInput = true;
        await reloadRoom(false);
        return;
      } else {
        toast(errMsg(res));
      }
    } catch (e) { toast(errMsg(e)); }
    state.busy = false;
    state.focusInput = true;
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
    if (act === 'sheetClose') { ev.preventDefault(); sheetClose(); return; }
    if (act === 'openMyProfile') { state.sheet = { type: 'profileEdit' }; render(); return; }
    if (act === 'openProfileCard') { openProfileCard(node.getAttribute('data-uid')); return; }
    if (act === 'openRoom') { ev.preventDefault(); openRoom(node.getAttribute('data-rid')); return; }
    if (act === 'roomBack') { state.view = 'tabs'; state.roomId = null; state.room = null; state.messages = []; refreshRooms().then(function () { render(); }); render(); return; }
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
    if (act === 'resetMock') { mockReset(); state.sheet = null; state.requested = {}; loadAll().then(function () { render(); toast(t('demoReset')); }); return; }
    if (act === 'openAttach') { state.sheet = { type: 'attach' }; render(); return; }
    if (act === 'attachPick') { attachPick(node.getAttribute('data-kind')); return; }
    if (act === 'sendText') { ev.preventDefault(); sendTextAction(); return; }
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
      if (res && res.ok) { toast(t('toastFriendAccepted')); await loadAll(); render(); }
      else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }
  async function declineFriendAction(uid) {
    try {
      var res = await api().declineFriend(uid);
      if (res && res.ok) { toast(t('toastFriendDeclined')); await loadAll(); render(); }
      else toast(errMsg(res));
    } catch (e) { toast(errMsg(e)); }
  }
  function loadNotifyMode() {
    var v = '';
    try { v = lsGet(LS_NOTIFY) || ''; } catch (e) { v = ''; }
    if (v === 'sound' || v === 'vibrate' || v === 'silent') state.notifyMode = v;
    return state.notifyMode;
  }
  function setNotifyMode(mode) {
    if (mode !== 'sound' && mode !== 'vibrate' && mode !== 'silent') return;
    state.notifyMode = mode;
    try { lsSet(LS_NOTIFY, mode); } catch (e) { /* ignore */ }
    toast(t('notifyModeSaved') + ' · ' + t(mode === 'sound' ? 'notifySound' : (mode === 'vibrate' ? 'notifyVibrate' : 'notifySilent')));
    render();
  }
  function previewNotification() {
    var mode = state.notifyMode || 'sound';
    if (mode === 'sound') {
      toast(t('notifyPreviewSound'));
      try {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (AC) {
          var ctx = new AC();
          var o = ctx.createOscillator(); var g = ctx.createGain();
          o.type = 'sine'; o.frequency.value = 880; g.gain.value = 0.06;
          o.connect(g); g.connect(ctx.destination); o.start();
          setTimeout(function () { try { o.stop(); ctx.close(); } catch (e0) {} }, 160);
        }
      } catch (e1) { /* sound may be blocked — toast still shows */ }
    } else if (mode === 'vibrate') {
      toast(t('notifyPreviewVibrate'));
      try { if (navigator.vibrate) navigator.vibrate(220); } catch (e2) { /* ignore */ }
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
  async function saveProfile() {
    var nick = $('ch3NickInput'); var country = $('ch3CountryInput'); var city = $('ch3CityInput');
    var patch = { nickname: nick ? nick.value : '', country: country ? country.value : '', city: city ? city.value : '' };
    try {
      var res = await api().updateProfile(patch);
      if (res && res.ok) {
        state.profile = res.profile;
        state.sheet = null;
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
    if (kind === 'interp') { toast(nm ? t('callingName', { name: nm }) : t('callMockInterp')); return; }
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
          render();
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
        launcherEl.innerHTML = '💬 ' + APP_NAME;
        launcherEl.setAttribute('aria-label', APP_NAME + ' ' + t('appSub'));
        document.body.appendChild(launcherEl);
      }
      if (!launcherEl.__ch3bound) {
        launcherEl.__ch3bound = true;
        on(launcherEl, 'click', function (ev) { ev.preventDefault(); openApp({}); });
      }
      if (state.open) launcherEl.hidden = true;
    } catch (e) { /* ignore */ }
  }

  function ensureSetRow() {
    try {
      if ($('ch3SetRowBtn')) return true;
      var grid = document.querySelector ? document.querySelector('.v234setgrid') : null;
      if (!grid) return false;
      var b = el('button', 'ch3SetRowBtn', 'v234setbtn3');
      b.type = 'button';
      b.textContent = '💬 ' + APP_NAME;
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
        if (tab === 'friends' || tab === 'chats' || tab === 'requests') o.tab = tab;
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
    if (deepLinkWantsMessenger()) openApp(deepLinkOpts());
  }

  window.jbOpenMessenger = function (opts) {
    try { openApp(typeof opts === 'object' && opts ? opts : {}); return true; } catch (e) { return false; }
  };
  window.jbCloseMessenger = function () { try { closeApp(); return true; } catch (e) { return false; } };
  window.JB_CH3_MESSENGER = {
    version: VERSION,
    appName: APP_NAME,
    open: window.jbOpenMessenger,
    close: window.jbCloseMessenger,
    pinShortcut: onPinShortcut,
    resetMock: function () { try { mockReset(); state.requested = {}; return true; } catch (e) { return false; } },
    getState: function () { return state; },
    isMock: isMock,
    getNotifyMode: function () { return state.notifyMode; },
    languages: LANGS,
    i18nKeys: function () { return Object.keys(T); },
    t: t
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot, false);
  } else {
    boot();
  }
})();
