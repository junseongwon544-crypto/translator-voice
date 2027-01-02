/* =====================================================================
   v375 ② BeeChat · 번역 전화 다이얼 (modules/v375-beechat.js · v347-gems v375-loader)
     1. 롱프레스 진동 강화 — jb374Haptic('long') → AndroidBridge.hapticFeedback('long') (네이티브 oneShot(50,240)) · 폴백 vibrate(45)
     2. 오른쪽 세로 탭 「번역기」(#v366TrEdge) 제거
     3. 우→좌 스와이프 복귀 = BeeChat 을 열었던 직전 화면(lastScreenBeforeBeeChat: 여행 비서 / 커뮤니티 / 번역기)
     4. 친구·대화 아바타 깨짐 폴백 — ?raw=1 1회 재시도 → 안 되면 이니셜 아바타(onerror)
     5. 번역 전화 다이얼 — 왼쪽에서 오른쪽으로(translateX(-100%) → 0) · 상단 「현지어 실시간 번역 전화 · 준비 중이에요」 안내
        · 후후 스타일: 둥근 검색창(이름·번호 검색) + 그룹 필터(전체(N)·그룹별) + ＋연락처 추가
          행 = 파스텔 초성 아바타 + 이름 + ⭐ 즐겨찾기 + 초록 📞 원탭 통화 · 스크롤 시 하단 중앙 ↑ 맨 위로
          하단 탭 = 최근 기록 | 키패드 | 연락처 | 명함 (좌우 스와이프 전환)
          휴대폰 주소록(READ_CONTACTS)은 「연락처」 탭 진입 시에만 런타임 권한 요청
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 375;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang() { var l = 'ko'; try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { } if (l.indexOf('zh') === 0) l = 'zh'; if (LANGS.indexOf(l) < 0) l = 'ko'; return l; }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }
  function toast(m) {
    try { if (window.jb372 && typeof window.jb372.queueToast === 'function') { window.jb372.queueToast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e3) { }
  }
  function bridge() { try { return window.AndroidBridge || null; } catch (e) { return null; } }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }

  var T = {
    banner: { ko: '현지어 실시간 번역 전화 · 준비 중이에요', en: 'Live translated call · coming soon', ja: '現地語のリアルタイム翻訳通話 · 準備中です', zh: '当地语言实时翻译通话 · 筹备中', th: 'โทรแปลภาษาเรียลไทม์ · กำลังเตรียม', vi: 'Gọi dịch trực tiếp · đang chuẩn bị', es: 'Llamada con traducción en vivo · en preparación', ru:'Звонок в прямом эфире · скоро будет' },
    searchPh: { ko: '이름·번호 검색', en: 'Search name or number', ja: '名前・番号で検索', zh: '搜索姓名·号码', th: 'ค้นหาชื่อ·หมายเลข', vi: 'Tìm tên·số', es: 'Buscar nombre·número', ru:'Поиск по имени или номеру' },
    addAria: { ko: '연락처 추가', en: 'Add contact', ja: '連絡先を追加', zh: '添加联系人', th: 'เพิ่มรายชื่อ', vi: 'Thêm liên hệ', es: 'Añadir contacto', ru:'Добавить контакт' },
    all: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todo', ru:'Все' },
    fav: { ko: '⭐ 즐겨찾기', en: '⭐ Favorites', ja: '⭐ お気に入り', zh: '⭐ 收藏', th: '⭐ รายการโปรด', vi: '⭐ Yêu thích', es: '⭐ Favoritos', ru:'⭐ Избранное' },
    tabRecent: { ko: '최근 기록', en: 'Recent', ja: '履歴', zh: '最近记录', th: 'ล่าสุด', vi: 'Gần đây', es: 'Recientes', ru:'Недавний' },
    tabKeypad: { ko: '키패드', en: 'Keypad', ja: 'キーパッド', zh: '拨号键盘', th: 'แป้นตัวเลข', vi: 'Bàn phím số', es: 'Teclado', ru:'Клавиатура' },
    tabContacts: { ko: '연락처', en: 'Contacts', ja: '連絡先', zh: '联系人', th: 'รายชื่อ', vi: 'Danh bạ', es: 'Contactos', ru:'Контакты' },
    tabCards: { ko: '명함', en: 'Cards', ja: '名刺', zh: '名片', th: 'นามบัตร', vi: 'Danh thiếp', es: 'Tarjetas', ru:'Карты' },
    recentEmpty: { ko: '아직 통화 기록이 없어요', en: 'No recent calls yet', ja: 'まだ通話履歴がありません', zh: '还没有最近记录', th: 'ยังไม่มีประวัติการโทร', vi: 'Chưa có lịch sử gọi', es: 'Aún no hay llamadas recientes', ru:'Недавних звонков пока нет' },
    permTitle: { ko: '휴대폰 주소록을 불러올까요?', en: 'Load your phone contacts?', ja: 'スマホの連絡先を読み込みますか？', zh: '要读取手机通讯录吗？', th: 'โหลดรายชื่อในโทรศัพท์หรือไม่?', vi: 'Tải danh bạ điện thoại?', es: '¿Cargar los contactos del teléfono?', ru:'Загрузить контакты телефона?' },
    permBody: { ko: '「연락처」 탭에서 이름·번호를 찾을 때만 주소록을 읽어요. 허용하지 않아도 앱 안에 저장한 연락처·명함은 그대로 보여요.', en: 'Contacts are read only in the Contacts tab to find names and numbers. Saved contacts and cards still show without permission.', ja: '「連絡先」タブで名前・番号を探すときだけ読みます。許可しなくてもアプリ内の連絡先・名刺は表示されます。', zh: '仅在「联系人」页查找姓名·号码时读取。即使不允许，应用内保存的联系人和名片仍会显示。', th: 'อ่านรายชื่อเฉพาะในแท็บ联络처 เพื่อค้นหาชื่อ·หมายเลข หากไม่อนุญาต รายชื่อ·นามบัตรในแอปยังแสดงตามปกติ', vi: 'Chỉ đọc danh bạ trong tab Liên hệ để tìm tên·số. Không cho phép vẫn hiển thị liên hệ·danh thiếp đã lưu trong ứng dụng.', es: 'Los contactos solo se leen en la pestaña Contactos. Sin permiso se siguen mostrando los contactos y tarjetas guardados en la app.', ru:'Контакты доступны только для чтения на вкладке «Контакты», чтобы найти имена и номера. Сохраненные контакты и карточки по-прежнему отображаются без разрешения.' },
    permAllow: { ko: '허용하기', en: 'Allow', ja: '許可する', zh: '允许', th: 'อนุญาต', vi: 'Cho phép', es: 'Permitir', ru:'Позволять' },
    permNo: { ko: '나중에', en: 'Later', ja: 'あとで', zh: '以后再说', th: 'ไว้ทีหลัง', vi: 'Để sau', es: 'Después', ru:'Позже' },
    permDenied: { ko: '주소록 권한이 없어요 · 앱에 저장한 연락처·명함만 보여요', en: 'No contacts permission · showing saved contacts and cards only', ja: '連絡先の権限がありません · アプリ内の連絡先・名刺のみ表示', zh: '没有通讯录权限 · 仅显示应用内保存的联系人和名片', th: 'ไม่มีสิทธิ์รายชื่อ · แสดงเฉพาะรายชื่อ·นามบัตรในแอป', vi: 'Không có quyền danh bạ · chỉ hiện liên hệ·danh thiếp trong ứng dụng', es: 'Sin permiso de contactos · solo se muestran los contactos y tarjetas guardados', ru:'Нет разрешения на контакты · показаны только сохраненные контакты и карточки' },
    phoneContacts: { ko: '휴대폰 주소록', en: 'Phone contacts', ja: 'スマホの連絡先', zh: '手机通讯录', th: 'รายชื่อในโทรศัพท์', vi: 'Danh bạ điện thoại', es: 'Contactos del teléfono', ru:'Телефонные контакты' },
    appContacts: { ko: '저장한 연락처', en: 'Saved contacts', ja: '保存した連絡先', zh: '已保存的联系人', th: 'รายชื่อที่บันทึก', vi: 'Liên hệ đã lưu', es: 'Contactos guardados', ru:'Сохраненные контакты' },
    contactsEmpty: { ko: '연락처가 없어요 · ＋ 로 추가하거나 명함 지갑에 저장해 보세요', en: 'No contacts · add one with ＋ or save a card to the wallet', ja: '連絡先がありません · ＋ で追加するか名刺入れに保存してください', zh: '没有联系人 · 用＋添加或保存到名片钱包', th: 'ไม่มีรายชื่อ · เพิ่มด้วย＋ หรือบันทึกนามบัตรไว้ในกระเป๋า', vi: 'Chưa có liên hệ · thêm bằng ＋ hoặc lưu danh thiếp vào ví', es: 'Sin contactos · añade con ＋ o guarda una tarjeta en la cartera', ru:'Нет контактов · добавьте контакт с помощью + или сохраните карту в кошельке' },
    cardsEmpty: { ko: '저장된 명함이 없어요 · 명함 지갑에 저장하면 여기에 바로 떠요', en: 'No saved cards yet · cards in your wallet appear here', ja: '保存した名刺はまだありません', zh: '还没有保存的名片', th: 'ยังไม่มีนามบัตรที่บันทึกไว้', vi: 'Chưa có danh thiếp đã lưu', es: 'Aún no hay tarjetas guardadas', ru:'Сохраненных карт пока нет · здесь отображаются карты в вашем кошельке' },
    go: { ko: '통화', en: 'Call', ja: '発信', zh: '拨打', th: 'โทร', vi: 'Gọi', es: 'Llamar', ru:'Вызов' },
    soonCall: { ko: '현지어 실시간 번역 전화 · 곧 열릴 예정이에요 (준비 중)', en: 'Live translated call · coming soon', ja: '現地語のリアルタイム翻訳通話 · 近日公開予定です（準備中）', zh: '当地语言实时翻译通话 · 即将推出（筹备中）', th: 'โทรแปลภาษาเรียลไทม์ · เร็ว ๆ นี้ (กำลังเตรียม)', vi: 'Gọi dịch trực tiếp · sắp ra mắt (đang chuẩn bị)', es: 'Llamada con traducción en vivo · próximamente', ru:'Звонок в прямом эфире · скоро будет' },
    ticket: { ko: '통화 티켓', en: 'Call tickets', ja: '通話チケット', zh: '通话券', th: 'คูปองโทร', vi: 'Vé gọi', es: 'Tickets de llamada', ru:'Билеты на звонки' },
    backAria: { ko: '뒤로', en: 'Back', ja: '戻る', zh: '返回', th: 'ย้อนกลับ', vi: 'Quay lại', es: 'Atrás', ru:'Назад' },
    topAria: { ko: '맨 위로', en: 'Back to top', ja: '上へ', zh: '回到顶部', th: 'ขึ้นบนสุด', vi: 'Lên đầu', es: 'Arriba', ru:'Вернуться наверх' },
    addedName: { ko: '이름 (비우면 주소록 앱에서 입력)', en: 'Name (leave empty to type in the contacts app)', ja: '名前（空欄なら連絡先アプリで入力）', zh: '姓名（留空则在通讯录应用中填写）', th: 'ชื่อ (เว้นว่างเพื่อกรอกในแอปรายชื่อ)', vi: 'Tên (để trống để nhập trong ứng dụng danh bạ)', es: 'Nombre (vacío para escribir en la app de contactos)', ru:'Имя (оставьте пустым, чтобы ввести его в приложении контактов)' },
    addedPhone: { ko: '전화번호', en: 'Phone number', ja: '電話番号', zh: '电话号码', th: 'หมายเลขโทรศัพท์', vi: 'Số điện thoại', es: 'Número de teléfono', ru:'Номер телефона' },
    addedSave: { ko: '휴대폰 연락처에 추가', en: 'Add to phone contacts', ja: 'スマホの連絡先に追加', zh: '添加到手机通讯录', th: 'เพิ่มลงรายชื่อในโทรศัพท์', vi: 'Thêm vào danh bạ điện thoại', es: 'Añadir a contactos del teléfono', ru:'Добавить в контакты телефона' },
    addedCancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    addedApp: { ko: '저장했어요', en: 'Saved', ja: '保存しました', zh: '已保存', th: 'บันทึกแล้ว', vi: 'Đã lưu', es: 'Guardado', ru:'Сохранено' }
  };
  function t(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }

  /* =====================================================================
     1. 롱프레스 진동 강화
     ===================================================================== */
  function wireHaptic() {
    try {
      var prev = window.jb374Haptic;
      if (typeof prev !== 'function' || prev.__v375) return false;
      var w = function (kind) {
        var k = String(kind || 'tap').toLowerCase();
        var isLong = (k === 'long' || k === 'longpress' || k === 'long_press');
        if (!isLong) return prev.apply(this, arguments);
        try { var B = bridge(); if (B && typeof B.hapticFeedback === 'function') { if (B.hapticFeedback('long')) return true; } } catch (e0) { }
        try { if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function' && navigator.vibrate(45)) return true; } catch (e1) { }
        return prev.apply(this, arguments);
      };
      w.__v375 = true;
      window.jb374Haptic = w;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     3. 직전 화면 복귀 (lastScreenBeforeBeeChat) + 오른쪽 세로 탭 제거
     ===================================================================== */
  var PREV_SCREEN = 'translator', LAST_BEFORE = '', WAS_OPEN = false, CLOSED_AT = 0, returning = false;
  function curScreen() {
    try { if (window.jb371Modes && typeof window.jb371Modes.currentScreen === 'function') return String(window.jb371Modes.currentScreen() || 'translator'); } catch (e0) { }
    var c = el('ch3App'); if (c && !c.hidden) return 'beechat';
    var cm = el('v276CommModal'); if (cm && !cm.hidden) return 'community';
    var ai = el('aiModal'); if (ai && !ai.hidden) return 'assistant';
    return 'translator';
  }
  function goScreen(name) {
    try {
      if (name === 'community') { if (window.jb356Ch3 && typeof window.jb356Ch3.openCommunityFromLauncher === 'function') return !!window.jb356Ch3.openCommunityFromLauncher(); return false; }
      if (name === 'assistant') {
        var ai = el('aiModal'); if (ai && !ai.hidden) return true;
        if (window.jb175 && typeof window.jb175.openAssistant === 'function') { window.jb175.openAssistant(); return true; }
        if (typeof window.openAiModal === 'function') { window.openAiModal(); return true; }
      }
    } catch (e) { }
    return false;
  }
  function wireReturn() {
    try {
      var j = window.jb356Ch3; if (!j || typeof j.goTranslatorMain !== 'function' || j.goTranslatorMain.__v375) return false;
      var orig = j.goTranslatorMain;
      var w = function () {
        var just = WAS_OPEN || (CLOSED_AT && (Date.now() - CLOSED_AT) < 1500);
        var target = LAST_BEFORE;
        WAS_OPEN = false;
        var r = orig.apply(this, arguments);
        if (just && target && target !== 'translator' && !returning) {
          returning = true;
          try { goScreen(target); } catch (e0) { }
          setTimeout(function () { returning = false; }, 700);
        }
        return r;
      };
      w.__v375 = true;
      j.goTranslatorMain = w;
      return true;
    } catch (e) { return false; }
  }
  function trackScreens() {
    try {
      var s = curScreen();
      if (s === 'beechat') {
        if (!WAS_OPEN) { WAS_OPEN = true; LAST_BEFORE = PREV_SCREEN || 'translator'; }
      } else {
        if (WAS_OPEN) { WAS_OPEN = false; CLOSED_AT = Date.now(); }
        PREV_SCREEN = s;
      }
    } catch (e) { }
  }
  function hideEdgeTab() {
    try {
      var ed = el('v366TrEdge'); if (ed && ed.style.display !== 'none') ed.style.display = 'none';
    } catch (e) { }
  }

  /* =====================================================================
     4. 아바타 깨짐 폴백
     ===================================================================== */
  function avatarFallback(holder, im) {
    try {
      if (!holder) return false;
      /* 깨진 <img> 는 지우지 않고 숨긴 뒤 깔끔한 이니셜을 겹쳐 보여 준다 (src 는 그대로 남겨 재시도 가능) */
      var nm = '';
      try { var row = holder.closest('.ch3-row, .ch3-room, .v366prof, .ch3-reccard, .v375dlRow, .v375dlItem'); nm = row ? String(row.textContent || '').trim() : ''; } catch (e0) { }
      var clean = nm.replace(/^[^0-9A-Za-z\uAC00-\uD7A3]+/, '');
      var ch = clean.charAt(0) || '?';
      try { holder.classList.add('v375avFallback'); } catch (e1) { }
      var sp = holder.querySelector ? holder.querySelector('.v375avInit') : null;
      if (!sp) { sp = document.createElement('span'); sp.className = 'v375avInit'; holder.appendChild(sp); }
      sp.textContent = ch;
      if (im) { try { im.classList.add('v375avImgOff'); im.setAttribute('data-v375-broken', '1'); } catch (e2) { } }
      return true;
    } catch (e) { return false; }
  }
  function wireAvatarFallback() {
    if (window.__v375AvWire) return; window.__v375AvWire = true;
    document.addEventListener('error', function (ev) {
      try {
        var im = ev && ev.target;
        if (!im || !im.tagName || im.tagName !== 'IMG' || !im.parentNode) return;
        var holder = im.closest ? im.closest('.ch3-av, .v370nav, .v375dlAv') : null;
        if (!holder) return;
        if (holder.getAttribute('data-v375-avhold') === '1') return;
        var src = String(im.getAttribute('src') || '');
        if (holder.getAttribute('data-v375retry') !== '1' && /\/ch3\/(?:avatars|files)\//i.test(src) && !/[?&]raw=/.test(src)) {
          holder.setAttribute('data-v375retry', '1');
          im.src = src + (src.indexOf('?') >= 0 ? '&raw=1' : '?raw=1');
          return;
        }
        holder.setAttribute('data-v375-avhold', '1');
        avatarFallback(holder, im);
      } catch (e) { }
    }, true);
  }
  function sweepAvatars() {
    try {
      if (!el('ch3App') || el('ch3App').hidden) return;
      var imgs = qsa('#ch3App .ch3-av img, #ch3App .v370nav img');
      for (var i = 0; i < imgs.length; i++) {
        var im = imgs[i], holder = im.parentNode;
        if (!holder) continue;
        if (holder.getAttribute('data-v375-avhold') === '1') continue;
        if (im.complete && im.naturalWidth === 0) {
          var src = String(im.getAttribute('src') || '');
          if (holder.getAttribute('data-v375retry') !== '1' && /\/ch3\/(?:avatars|files)\//i.test(src) && !/[?&]raw=/.test(src)) {
            holder.setAttribute('data-v375retry', '1'); im.src = src + (src.indexOf('?') >= 0 ? '&raw=1' : '?raw=1');
          } else { holder.setAttribute('data-v375-avhold', '1'); avatarFallback(holder, im); }
        }
      }
    } catch (e) { }
  }

  /* =====================================================================
     2. 번역 전화 다이얼 — 후후 스타일
     ===================================================================== */
  var DL = { tab: 'contacts', q: '', group: 'all' };
  var LS_FAV = 'jb375_dl_fav_v1';
  var LS_RECENT = 'jb375_dl_recent_v1';
  var LS_ADDED = 'jb375_dl_added_v1';
  var LS_ROOMREM = 'jb375_room_removed_v1';
  var PASTEL = ['#F4A6A6', '#F6C177', '#F2DB7A', '#9AD7A0', '#7FD1C8', '#8BC0F0', '#B0A8F0', '#E8A6D8', '#F0A98B', '#A6D4A6'];
  function hash(s) { var h = 0; s = String(s || ''); for (var i = 0; i < s.length; i++) { h = ((h << 5) - h) + s.charCodeAt(i); h |= 0; } return Math.abs(h); }
  function pastelOf(name) { return PASTEL[hash(name) % PASTEL.length]; }
  function initialOf(name) { var s = String(name || '').trim(); if (!s) return '?'; var c = s.replace(/^[^0-9A-Za-z\uAC00-\uD7A3]+/, '').charAt(0); return c || s.charAt(0); }
  function favMap() { return lsJson(LS_FAV, {}); }
  function favToggle(key) { var m = favMap(); if (m[key]) delete m[key]; else m[key] = 1; lsSet(LS_FAV, JSON.stringify(m)); return !!m[key]; }
  function recentList() { var a = lsJson(LS_RECENT, []); return Array.isArray(a) ? a : []; }
  function recentPush(name, phone) {
    try { var a = recentList().filter(function (x) { return x && x.p !== phone; }); a.unshift({ n: name || phone, p: phone, at: Date.now() }); if (a.length > 30) a.length = 30; lsSet(LS_RECENT, JSON.stringify(a)); } catch (e) { }
  }
  function addedList() { var a = lsJson(LS_ADDED, []); return Array.isArray(a) ? a : []; }
  function dialSoon(num, name) {
    try { recentPush(name || num, num || ''); } catch (e0) { }
    try { window.__v374DialLastCall = { num: String(num || ''), at: Date.now() }; } catch (e1) { }
    toast(t('soonCall')); hap('long');
    paintDialPanels();
    return false;
  }
  function appContacts() {
    var out = [], seen = {};
    /* ① 앱 안에 추가한 연락처 (＋ 연락처 추가) */
    var ad = addedList();
    for (var i = 0; i < ad.length; i++) { var a = ad[i] || {}; if (!a.p && !a.n) continue; var k = (a.n || '') + '|' + (a.p || ''); if (seen[k]) continue; seen[k] = 1; out.push({ n: a.n || a.p, p: a.p || '', g: '', src: 'app' }); }
    /* ② 명함 지갑 */
    try {
      var wl = (window.jb373Card && typeof window.jb373Card.walletList === 'function') ? (window.jb373Card.walletList() || []) : [];
      for (var j = 0; j < wl.length; j++) {
        var c = wl[j] || {}; if (!c.phone) continue;
        var nm = c.company ? (c.name ? c.name + ' · ' + c.company : c.company) : (c.name || c.phone);
        var kk = nm + '|' + c.phone; if (seen[kk]) continue; seen[kk] = 1;
        out.push({ n: nm, p: String(c.phone), g: c.city || '', src: 'card' });
      }
    } catch (e0) { }
    try {
      if (window.jb358Card && typeof window.jb358Card.load === 'function') {
        var my = window.jb358Card.load() || {}; var ph = '';
        var pcs = (window.jb358Card.publicContacts && window.jb358Card.publicContacts(my)) || [];
        for (var k2 = 0; k2 < pcs.length; k2++) { if (pcs[k2] && /phone|전화|tel/i.test(String(pcs[k2].type || pcs[k2].label || ''))) { ph = pcs[k2].value || pcs[k2].text || ''; break; } }
        if (ph) { var kn = (my.name || '내 명함') + '|' + ph; if (!seen[kn]) { seen[kn] = 1; out.push({ n: my.name || '내 명함', p: String(ph), g: '', src: 'me' }); } }
      }
    } catch (e1) { }
    return out;
  }
  function phoneContacts() { var a = lsJson('jb375_phone_contacts_v1', []); return Array.isArray(a) ? a : []; }
  function contactsPermStatus() {
    try { var B = bridge(); if (B && typeof B.contactsPermStatus === 'function') return String(B.contactsPermStatus() || 'prompt'); } catch (e) { }
    return 'web';
  }
  function hasPhoneContactsLoaded() { return phoneContacts().length > 0; }
  var permBusy = false;
  function askContactsPerm() {
    if (permBusy) return false;
    var st = contactsPermStatus();
    if (st === 'granted') { loadPhoneContacts(); return true; }
    if (st !== 'prompt') { /* denied/web */ return false; }
    try {
      var B = bridge();
      if (B && typeof B.requestContactsPermission === 'function') { permBusy = true; B.requestContactsPermission(); return true; }
    } catch (e) { }
    return false;
  }
  window.jb375OnContactsPerm = function (granted) {
    permBusy = false;
    if (granted) { loadPhoneContacts(); toast(t('phoneContacts') + ' ' + 'OK'); }
    else toast(t('permDenied'));
    paintDialPanels();
  };
  function loadPhoneContacts() {
    try {
      var B = bridge(); if (!B || typeof B.contactsJson !== 'function') return false;
      var raw = String(B.contactsJson() || '[]');
      var arr = JSON.parse(raw);
      if (!Array.isArray(arr)) return false;
      var out = [];
      for (var i = 0; i < arr.length; i++) { var c = arr[i] || {}; var nm = String(c.n || c.p || '').trim(); if (!nm) continue; out.push({ n: nm, p: String(c.p || ''), g: String(c.g || '') }); }
      lsSet('jb375_phone_contacts_v1', JSON.stringify(out));
      return true;
    } catch (e) { return false; }
  }
  function allContacts() {
    var app = appContacts(), ph = phoneContacts();
    var seen = {}; var out = [];
    function push(c, src) { var key = (c.n || '') + '|' + (c.p || ''); if (seen[key]) return; seen[key] = 1; out.push({ n: c.n || c.p, p: c.p || '', g: c.g || '', src: src }); }
    for (var i = 0; i < app.length; i++) push(app[i], app[i].src || 'app');
    for (var j = 0; j < ph.length; j++) push(ph[j], 'phone');
    out.sort(function (a, b) { return String(a.n || '').localeCompare(String(b.n || ''), 'ko'); });
    return out;
  }
  function dlCardData() {
    try { if (window.jb373Card && typeof window.jb373Card.walletList === 'function') return window.jb373Card.walletList() || []; } catch (e) { }
    return [];
  }
  function contactKey(c) { return (c.n || '') + '|' + (c.p || ''); }

  function injectCss() {
    try {
      if (el('v375DialCss')) return;
      var st = document.createElement('style'); st.id = 'v375DialCss';
      st.textContent =
        /* 왼쪽에서 오른쪽으로 나오고, 닫으면 왼쪽으로 들어간다 */
        '#v374Dialer{transform:translate3d(-100%,0,0) !important;transition:transform 260ms cubic-bezier(.22,.72,.2,1) !important;background:var(--bg,#FFF8EC) !important}' +
        '#v374Dialer.v374DialOpen{transform:translate3d(0,0,0) !important}' +
        '#v374Dialer.v375dragging{transition:none !important}' +
        '#v366TrEdge{display:none !important}' +
        '.v375avFallback{position:relative;font-size:16px !important;font-weight:900;color:#5b4b22;background:#EFE6D2;display:inline-flex !important;align-items:center;justify-content:center;overflow:hidden}' +
        '.v375avFallback .v375avImgOff{display:none !important}' +
        '.v375avFallback .v375avInit{display:inline-flex;align-items:center;justify-content:center;width:100%;height:100%;font-size:inherit;font-weight:900;line-height:1}' +
        /* 다이얼 */
        '#v374Dialer{display:flex !important;flex-direction:column;overflow:hidden}' +
        '#v374Dialer .v375DlWrap{display:flex;flex-direction:column;height:100%;min-height:0}' +
        '#v374Dialer .v375DlBanner{flex:none;display:flex;align-items:center;justify-content:center;gap:6px;margin:calc(8px + env(safe-area-inset-top,0px)) 12px 4px;padding:9px 12px;border-radius:14px;background:#FFF4D6;border:1.5px solid #F5C84B;color:#7a4b00;font-size:12.5px;font-weight:900;line-height:1.3;text-align:center;word-break:keep-all}' +
        'html[data-theme="dark"] #v374Dialer .v375DlBanner{background:#3a2e10;border-color:#92610c;color:#fde68a}' +
        '#v374Dialer .v375DlHead{flex:none;display:flex;align-items:center;gap:6px;padding:6px 10px 4px}' +
        '#v374Dialer .v375DlSearch{flex:1 1 0;min-width:0;display:flex;align-items:center;gap:6px;min-height:44px;padding:0 12px;border-radius:999px;background:var(--card,#fff);border:1.5px solid var(--line,#cbd5e1)}' +
        'html[data-theme="dark"] #v374Dialer .v375DlSearch{background:#1E2532}' +
        '#v374Dialer .v375DlSearch input{flex:1 1 0;width:0;min-width:0;border:0;outline:0;background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:800;padding:0}' +
        '#v374Dialer .v375DlSearch svg{flex:none;opacity:.6}' +
        '#v374Dialer .v374DialTicket{flex:none;width:40px;height:40px;border-radius:999px;border:1.5px solid #F59E0B;background:#FFF7DB;color:#92400E;font-size:17px;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer}' +
        'html[data-theme="dark"] #v374Dialer .v374DialTicket{background:#3a2e10;color:#fde68a}' +
        '#v374Dialer .v375DlBack{flex:none;width:38px;height:38px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:inherit;font-size:17px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] #v374Dialer .v375DlBack{background:#1E2532}' +
        '#v374Dialer .v375DlAdd{flex:none;width:40px;height:40px;border-radius:999px;border:1.5px solid #16A34A;background:#DCFCE7;color:#166534;font-size:22px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer}' +
        '#v374Dialer .v375DlGroups{flex:none;display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:4px 12px 6px;scrollbar-width:none}' +
        '#v374Dialer .v375DlGroups::-webkit-scrollbar{display:none}' +
        '#v374Dialer .v375DlGrp{flex:0 0 auto;min-height:32px;padding:3px 12px;border-radius:999px;border:0;background:transparent;color:var(--sub,#64748b);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '#v374Dialer .v375DlGrp.on{color:#1D4ED8;border-bottom:2px solid #1D4ED8;border-radius:0}' +
        '#v374Dialer .v375DlBody{flex:1 1 auto;min-height:0;position:relative;display:flex;flex-direction:column}' +
        '#v374Dialer .v375DlPane{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:2px 0 84px}' +
        '#v374Dialer .v375DlPane[hidden]{display:none !important}' +
        '#v374Dialer .v375DlSec{padding:8px 16px 4px;font-size:11.5px;font-weight:900;color:var(--sub,#64748b)}' +
        '#v374Dialer .v375DlRow{display:flex;align-items:center;gap:10px;padding:9px 14px;border-bottom:1px solid var(--line,#eef2f7);background:transparent;border-left:0;border-right:0;border-top:0;width:100%;box-sizing:border-box;color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
        'html[data-theme="dark"] #v374Dialer .v375DlRow{border-bottom-color:#243044}' +
        '#v374Dialer .v375DlAv{flex:none;width:40px;height:40px;border-radius:999px;display:inline-flex;align-items:center;justify-content:center;font-size:15px;font-weight:900;color:#fff;overflow:hidden}' +
        '#v374Dialer .v375DlAv img{width:100%;height:100%;object-fit:cover}' +
        '#v374Dialer .v375DlTxt{flex:1 1 auto;min-width:0}' +
        '#v374Dialer .v375DlTxt b{display:block;font-size:14.5px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v374Dialer .v375DlTxt small{display:block;font-size:11.5px;font-weight:700;color:var(--sub,#94a3b8);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v374Dialer .v375DlFav{flex:none;width:34px;height:34px;border:0;background:transparent;font-size:18px;line-height:1;cursor:pointer;color:#cbd5e1}' +
        '#v374Dialer .v375DlFav.on{color:#F59E0B}' +
        '#v374Dialer .v375DlCall{flex:none;width:36px;height:36px;border-radius:999px;border:0;background:#DCFCE7;color:#16A34A;font-size:17px;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer}' +
        '#v374Dialer .v375DlCall:active,#v374Dialer .v375DlFav:active{transform:scale(.92)}' +
        '#v374Dialer .v375DlEmpty{padding:22px 16px;text-align:center;font-size:12.5px;font-weight:800;color:var(--sub,#64748b);line-height:1.5;word-break:keep-all}' +
        '#v374Dialer .v375DlTop{position:absolute;left:50%;bottom:calc(70px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);width:42px;height:42px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:inherit;font-size:18px;font-weight:900;box-shadow:0 4px 14px rgba(15,23,42,.18);cursor:pointer;z-index:5}' +
        'html[data-theme="dark"] #v374Dialer .v375DlTop{background:#1E2532}' +
        '#v374Dialer .v375DlTop[hidden]{display:none !important}' +
        '#v374Dialer .v375DlTabs{flex:none;display:flex;border-top:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);padding-bottom:env(safe-area-inset-bottom,0px)}' +
        'html[data-theme="dark"] #v374Dialer .v375DlTabs{background:#161D2B;border-top-color:#334155}' +
        '#v374Dialer .v375DlTab{flex:1 1 0;min-height:56px;border:0;background:transparent;color:var(--sub,#64748b);font-family:inherit;font-size:12px;font-weight:900;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer}' +
        '#v374Dialer .v375DlTab i{font-style:normal;font-size:17px;line-height:1}' +
        '#v374Dialer .v375DlTab.on{color:#1D4ED8}' +
        'html[data-theme="dark"] #v374Dialer .v375DlTab.on{color:#93c5fd}' +
        /* 키패드 */
        '#v374Dialer .v375DlIn{display:flex;align-items:center;justify-content:center;min-height:46px;margin:4px 18px 6px;padding:0 12px;border-radius:14px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);font-size:22px;font-weight:900;letter-spacing:1px}' +
        'html[data-theme="dark"] #v374Dialer .v375DlIn{background:#1E2532}' +
        '#v374Dialer .v375DlPad{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:6px 22px}' +
        '#v374Dialer .v375DlKey{min-height:52px;border-radius:16px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:inherit;font-family:inherit;font-size:22px;font-weight:900;line-height:1.05;cursor:pointer}' +
        'html[data-theme="dark"] #v374Dialer .v375DlKey{background:#1E2532;border-color:#334155}' +
        '#v374Dialer .v375DlKey small{display:block;font-size:9.5px;font-weight:800;color:var(--sub,#64748b);letter-spacing:1px}' +
        '#v374Dialer .v375DlKey:active{transform:scale(.94);background:#FFE9A8}' +
        '#v374Dialer .v375DlCallRow{display:flex;gap:8px;padding:8px 22px 6px}' +
        '#v374Dialer .v375DlCallRow button{flex:1 1 auto;min-height:48px;border-radius:16px;border:0;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer}' +
        '#v374Dialer .v375DlCallRow #v375DlGo{background:linear-gradient(135deg,#22C55E,#16A34A);color:#fff}' +
        '#v374Dialer .v375DlCallRow #v375DlDel{flex:0 0 76px;background:var(--card,#fff);border:1.5px solid var(--line,#cbd5e1);color:inherit}' +
        '#v374Dialer .v375DlNote{font-size:11px;font-weight:700;color:var(--sub,#64748b);text-align:center;padding:0 18px 4px;margin:0}' +
        /* ＋ 연락처 추가 시트 */
        '#v375DlAddModal{position:fixed;inset:0;z-index:170500;display:flex;align-items:flex-end;justify-content:center;background:rgba(8,10,16,.5)}' +
        '#v375DlAddModal[hidden]{display:none !important}' +
        '#v375DlAddModal .v375AmCard{width:min(480px,100%);border-radius:20px 20px 0 0;background:var(--card,#fff);color:var(--ink,#0f172a);padding:16px 16px calc(16px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:8px;font-family:inherit}' +
        '#v375DlAddModal b{font-size:15.5px;font-weight:900}' +
        '#v375DlAddModal input{width:100%;box-sizing:border-box;min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#fff);color:inherit;font-family:inherit;font-size:14px;font-weight:800}' +
        '#v375DlAddModal .v375AmBtns{display:flex;gap:8px}' +
        '#v375DlAddModal .v375AmBtns button{flex:1 1 0;min-height:46px;border-radius:13px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '#v375DlAddModal #v375AmSave{border-color:#16A34A;background:linear-gradient(135deg,#22C55E,#16A34A);color:#fff}' +
        /* 커뮤니티 목록에서 나간 방 제거용 */
        '.v375roomHidden{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function dialSvg(name) {
    if (name === 'search') return '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    if (name === 'recent') return '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="M12 7.5V12l3 2" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>';
    if (name === 'keypad') return '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><g fill="currentColor"><circle cx="6" cy="6" r="1.7"/><circle cx="12" cy="6" r="1.7"/><circle cx="18" cy="6" r="1.7"/><circle cx="6" cy="12" r="1.7"/><circle cx="12" cy="12" r="1.7"/><circle cx="18" cy="12" r="1.7"/><circle cx="6" cy="18" r="1.7"/><circle cx="12" cy="18" r="1.7"/><circle cx="18" cy="18" r="1.7"/></g></svg>';
    if (name === 'contacts') return '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="8.5" r="3.6" fill="currentColor"/><path d="M5 19c0-3.4 3.1-5.6 7-5.6s7 2.2 7 5.6z" fill="currentColor"/></svg>';
    if (name === 'cards') return '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="3.5" y="6" width="17" height="12" rx="2.4" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="M3.5 10.5h17" stroke="currentColor" stroke-width="1.9"/></svg>';
    return '';
  }

  function buildDialerHtml() {
    var keys = [['1', ''], ['2', 'ABC'], ['3', 'DEF'], ['4', 'GHI'], ['5', 'JKL'], ['6', 'MNO'], ['7', 'PQRS'], ['8', 'TUV'], ['9', 'WXYZ'], ['*', ''], ['0', '+'], ['#', '']];
    var pad = '';
    for (var i = 0; i < keys.length; i++) pad += '<button type="button" class="v375DlKey" data-v375-key="' + keys[i][0] + '" data-v374-key="' + keys[i][0] + '">' + keys[i][0] + (keys[i][1] ? '<small>' + keys[i][1] + '</small>' : '') + '</button>';
    return '<div class="v375DlWrap">' +
      '<div class="v375DlBanner" id="v375DlBanner">📞 ' + esc(t('banner')) + '</div>' +
      '<div class="v375DlHead">' +
        '<button type="button" class="v375DlBack" id="v375DlBack" aria-label="' + esc(t('backAria')) + '">←</button>' +
        '<div class="v375DlSearch">' + dialSvg('search') + '<input id="v375DlSearch" type="search" inputmode="search" autocomplete="off" placeholder="' + esc(t('searchPh')) + '" aria-label="' + esc(t('searchPh')) + '"></div>' +
        '<button type="button" class="v375DlAdd" id="v375DlAdd" aria-label="' + esc(t('addAria')) + '" title="' + esc(t('addAria')) + '">＋</button>' +
        '<button type="button" class="v374DialTicket" id="v374DialTicket" aria-label="' + esc(t('ticket')) + '" title="' + esc(t('ticket')) + '">🎫</button>' +
      '</div>' +
      '<div class="v375DlGroups" id="v375DlGroups" role="tablist"></div>' +
      '<div class="v375DlBody" id="v375DlBody">' +
        '<div class="v375DlPane" id="v375DlRecent" data-v375-pane="recent" hidden></div>' +
        '<div class="v375DlPane" id="v375DlKeypad" data-v375-pane="keypad" hidden>' +
          '<div class="v375DlIn" id="v375DlIn" aria-live="polite"></div>' +
          '<div class="v375DlPad">' + pad + '</div>' +
          '<div class="v375DlCallRow"><button type="button" id="v375DlGo">📞 ' + esc(t('go')) + '</button><button type="button" id="v375DlDel" aria-label="지우기">⌫</button></div>' +
          '<p class="v375DlNote">' + esc(t('banner')) + '</p>' +
        '</div>' +
        '<div class="v375DlPane" id="v375DlContacts" data-v375-pane="contacts" hidden></div>' +
        '<div class="v375DlPane" id="v375DlCards" data-v375-pane="cards" hidden></div>' +
        '<button type="button" class="v375DlTop" id="v375DlTop" hidden aria-label="' + esc(t('topAria')) + '">↑</button>' +
      '</div>' +
      '<nav class="v375DlTabs" role="tablist">' +
        '<button type="button" class="v375DlTab" data-v375-dltab="recent"><i>' + dialSvg('recent') + '</i>' + esc(t('tabRecent')) + '</button>' +
        '<button type="button" class="v375DlTab" data-v375-dltab="keypad"><i>' + dialSvg('keypad') + '</i>' + esc(t('tabKeypad')) + '</button>' +
        '<button type="button" class="v375DlTab" data-v375-dltab="contacts"><i>' + dialSvg('contacts') + '</i>' + esc(t('tabContacts')) + '</button>' +
        '<button type="button" class="v375DlTab" data-v375-dltab="cards"><i>' + dialSvg('cards') + '</i>' + esc(t('tabCards')) + '</button>' +
      '</nav>' +
      '</div>';
  }

  function ensureDialer() {
    injectCss();
    var d = el('v374Dialer');
    if (d && d.getAttribute('data-v375') !== '1') {
      d.setAttribute('data-v375', '1');
      d.innerHTML = buildDialerHtml();
      wireDialerEvents(d);
    }
    return d;
  }
  function wireDialerEvents(d) {
    d.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('#v375DlBack')) { ev.preventDefault(); closeDial(); return; }
        var tb = tg.closest('[data-v375-dltab]');
        if (tb) { ev.preventDefault(); dialTab(tb.getAttribute('data-v375-dltab')); return; }
        var gb = tg.closest('[data-v375-dlgrp]');
        if (gb) { ev.preventDefault(); DL.group = gb.getAttribute('data-v375-dlgrp') || 'all'; paintDialPanels(); return; }
        if (tg.closest('#v375DlAdd')) { ev.preventDefault(); openAddContact(); return; }
        if (tg.closest('#v374DialTicket')) { ev.preventDefault(); openTicket(); return; }
        var fb = tg.closest('[data-v375-dlfav]');
        if (fb) { ev.preventDefault(); ev.stopPropagation(); var k = fb.getAttribute('data-v375-dlfav'); var on = favToggle(k); fb.classList.toggle('on', on); fb.textContent = on ? '★' : '☆'; hap('tap'); return; }
        var cb = tg.closest('[data-v375-dlcall]');
        if (cb) { ev.preventDefault(); ev.stopPropagation(); var row = cb.closest('.v375DlRow'); dialSoon(cb.getAttribute('data-v375-dlcall'), row ? (row.getAttribute('data-v375-dlname') || '') : ''); return; }
        var k2 = tg.closest('[data-v375-key]');
        if (k2) { ev.preventDefault(); DLNUM.num += k2.getAttribute('data-v375-key'); paintDialIn(); hap('tap'); return; }
        if (tg.closest('#v375DlDel')) { ev.preventDefault(); DLNUM.num = DLNUM.num.slice(0, -1); paintDialIn(); return; }
        if (tg.closest('#v375DlGo')) { ev.preventDefault(); dialSoon(DLNUM.num, ''); return; }
        var cr = tg.closest('[data-v375-dlcard]');
        if (cr) { ev.preventDefault(); }
      } catch (e) { }
    });
    d.addEventListener('input', function (ev) {
      try { if (ev && ev.target && ev.target.id === 'v375DlSearch') { DL.q = String(ev.target.value || ''); paintDialPanels(); } } catch (e) { }
    });
    /* 스크롤 → ↑ 맨 위로 */
    var body = el('v375DlBody');
    if (body) body.addEventListener('scroll', function (ev) { updateTopBtn(ev.target); }, true);
    var top = el('v375DlTop');
    if (top) top.addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } scrollPaneTop(); });
    /* 좌우 스와이프로 탭 전환 */
    wireDialSwipe(d);
  }
  var DLNUM = { num: '' };
  function curPane() { return el('v375Dl' + DL.tab.charAt(0).toUpperCase() + DL.tab.slice(1)); }
  function scrollPaneTop() { try { var p = curPane(); if (p) p.scrollTop = 0; } catch (e) { } }
  function updateTopBtn(pane) {
    try { var b = el('v375DlTop'); if (!b) return; if (!pane || pane.hidden) return; if (b.hidden !== (pane.scrollTop < 120)) b.hidden = pane.scrollTop < 120; } catch (e) { }
  }
  function paintDialIn() { try { var n = el('v375DlIn'); if (n) n.textContent = DLNUM.num || ''; } catch (e) { } }
  function dialTab(name) {
    name = (name === 'recent' || name === 'keypad' || name === 'cards') ? name : 'contacts';
    DL.tab = name;
    var panes = qsa('#v374Dialer [data-v375-pane]');
    for (var i = 0; i < panes.length; i++) panes[i].hidden = panes[i].getAttribute('data-v375-pane') !== name;
    var tabs = qsa('#v374Dialer [data-v375-dltab]');
    for (var j = 0; j < tabs.length; j++) { var on = tabs[j].getAttribute('data-v375-dltab') === name; tabs[j].classList.toggle('on', on); tabs[j].setAttribute('aria-selected', on ? 'true' : 'false'); }
    try { var gb0 = el('v375DlGroups'); if (gb0) gb0.hidden = (name !== 'contacts'); } catch (eG) { }
    try { var sw0 = el('v375DlSearch'); if (sw0 && sw0.parentNode) sw0.parentNode.style.display = (name === 'keypad') ? 'none' : ''; } catch (eS) { }
    try { var tb = el('v375DlTop'); if (tb) tb.hidden = true; } catch (e0) { }
    if (name === 'contacts') { /* 연락처 탭 진입 시에만 주소록 권한 요청 */ onContactsTab(); }
    paintDialPanels();
    return name;
  }
  function onContactsTab() {
    try {
      var st = contactsPermStatus();
      if (st === 'prompt') { askContactsPerm(); return; }
      if (st === 'granted' && !hasPhoneContactsLoaded()) loadPhoneContacts();
    } catch (e) { }
  }
  function rowHtml(c) {
    var key = contactKey(c);
    var fav = !!favMap()[key];
    var bg = pastelOf(c.n || c.p || '?');
    var sub = c.p || '';
    if (c.g) sub = sub ? (sub + ' · ' + c.g) : c.g;
    return '<div class="v375DlRow" data-v375-dlname="' + esc(c.n || '') + '">' +
      '<span class="v375DlAv" style="background:' + bg + '">' + esc(initialOf(c.n || c.p)) + '</span>' +
      '<span class="v375DlTxt"><b>' + esc(c.n || c.p) + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : '') + '</span>' +
      '<button type="button" class="v375DlFav' + (fav ? ' on' : '') + '" data-v375-dlfav="' + esc(key) + '" aria-label="' + esc(t('fav')) + '" aria-pressed="' + (fav ? 'true' : 'false') + '">' + (fav ? '★' : '☆') + '</button>' +
      '<button type="button" class="v375DlCall" data-v375-dlcall="' + esc(c.p || '') + '" aria-label="' + esc(t('go')) + '">📞</button>' +
      '</div>';
  }
  function filteredContacts() {
    var a = allContacts();
    var q = String(DL.q || '').trim().toLowerCase();
    if (DL.group === 'fav') { var fm = favMap(); a = a.filter(function (c) { return !!fm[contactKey(c)]; }); }
    else if (DL.group && DL.group !== 'all') { a = a.filter(function (c) { return String(c.g || '') === DL.group; }); }
    if (q) a = a.filter(function (c) { return (String(c.n || '') + ' ' + String(c.p || '')).toLowerCase().indexOf(q) >= 0; });
    return a;
  }
  function paintGroups() {
    try {
      var box = el('v375DlGroups'); if (!box) return;
      var all = allContacts();
      var favN = 0, fm = favMap();
      var counts = {};
      for (var i = 0; i < all.length; i++) { if (fm[contactKey(all[i])]) favN++; var g = String(all[i].g || '').trim(); if (g) counts[g] = (counts[g] || 0) + 1; }
      var h = '<button type="button" class="v375DlGrp' + (DL.group === 'all' ? ' on' : '') + '" data-v375-dlgrp="all" role="tab">' + esc(t('all')) + '(' + all.length + ')</button>';
      if (favN) h += '<button type="button" class="v375DlGrp' + (DL.group === 'fav' ? ' on' : '') + '" data-v375-dlgrp="fav" role="tab">' + esc(t('fav')) + '(' + favN + ')</button>';
      var gs = Object.keys(counts).sort(); for (var j = 0; j < gs.length; j++) h += '<button type="button" class="v375DlGrp' + (DL.group === gs[j] ? ' on' : '') + '" data-v375-dlgrp="' + esc(gs[j]) + '" role="tab">' + esc(gs[j]) + '(' + counts[gs[j]] + ')</button>';
      box.innerHTML = h;
    } catch (e) { }
  }
  function paintContactsPane() {
    try {
      var box = el('v375DlContacts'); if (!box) return;
      var list = filteredContacts();
      var h = '';
      if (!list.length) {
        var st = contactsPermStatus();
        h = '<div class="v375DlEmpty">' + esc(st === 'denied' ? t('permDenied') : t('contactsEmpty')) + '</div>';
      } else {
        for (var i = 0; i < list.length; i++) h += rowHtml(list[i]);
      }
      box.innerHTML = h;
    } catch (e) { }
  }
  function paintRecentPane() {
    try {
      var box = el('v375DlRecent'); if (!box) return;
      var a = recentList();
      if (!a.length) { box.innerHTML = '<div class="v375DlEmpty">' + esc(t('recentEmpty')) + '</div>'; return; }
      var h = '';
      for (var i = 0; i < a.length; i++) { var r = a[i] || {}; h += rowHtml({ n: r.n || r.p, p: r.p || '', g: '' }); }
      box.innerHTML = h;
    } catch (e) { }
  }
  function paintCardsPane() {
    try {
      var box = el('v375DlCards'); if (!box) return;
      var wl = dlCardData();
      var h = '';
      var n = 0;
      for (var i = 0; i < wl.length && i < 80; i++) {
        var c = wl[i] || {}; if (!c.phone) continue; n++;
        var nm = c.company ? (c.name ? c.name + ' · ' + c.company : c.company) : (c.name || c.phone);
        h += rowHtml({ n: nm, p: String(c.phone), g: c.city || '' });
      }
      box.innerHTML = h || ('<div class="v375DlEmpty">' + esc(t('cardsEmpty')) + '</div>');
    } catch (e) { }
  }
  function paintDialPanels() {
    try {
      if (!el('v374Dialer')) return;
      paintGroups(); paintContactsPane(); paintRecentPane(); paintCardsPane(); paintDialIn();
    } catch (e) { }
  }
  function openTicket() {
    try {
      var b = qsa('#ch3App [data-act="openMyTickets"], #v366CallTicketBuy, [data-act="ticketBuy"]').filter(function (x) { return x && x.offsetParent !== null; })[0];
      if (b && b.click) { b.click(); return true; }
    } catch (e0) { }
    try { if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ sheet: 'ticket' }); } } catch (e2) { }
    return false;
  }
  function openAddContact() {
    try {
      var m = el('v375DlAddModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v375DlAddModal'; m.hidden = true;
        m.innerHTML = '<div class="v375AmCard"><b>' + esc(t('addAria')) + '</b>' +
          '<input id="v375AmName" type="text" maxlength="40" autocomplete="off" placeholder="' + esc(t('addedName')) + '">' +
          '<input id="v375AmPhone" type="tel" maxlength="40" autocomplete="off" placeholder="' + esc(t('addedPhone')) + '">' +
          '<div class="v375AmBtns"><button type="button" id="v375AmCancel">' + esc(t('addedCancel')) + '</button><button type="button" id="v375AmSave">' + esc(t('addedSave')) + '</button></div></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) { if (ev.target === m) m.hidden = true; });
        el('v375AmCancel').addEventListener('click', function () { m.hidden = true; });
        el('v375AmSave').addEventListener('click', function () {
          var nm = String((el('v375AmName') || {}).value || '').trim(), ph = String((el('v375AmPhone') || {}).value || '').trim();
          if (!nm && !ph) return;
          if (ph) { var a = addedList(); a.unshift({ n: nm || ph, p: ph, at: Date.now() }); lsSet(LS_ADDED, JSON.stringify(a.slice(0, 200))); }
          try { var B = bridge(); if (B && typeof B.saveContact === 'function') B.saveContact(nm, '', ph, ''); } catch (e0) { }
          m.hidden = true; toast(t('addedApp')); paintDialPanels();
        });
      }
      m.hidden = false;
      try { (el('v375AmName') || {}).value = ''; (el('v375AmPhone') || {}).value = ''; } catch (e1) { }
    } catch (e) { }
  }
  var V374DIAL = null, V374DIAL_ORIG = null;
  function openDial() {
    if (!el('v374Dialer')) {
      try { if (V374DIAL_ORIG && typeof V374DIAL_ORIG.open === 'function') V374DIAL_ORIG.open(); } catch (e90) { }
    }
    var d = ensureDialer(); if (!d) return false;
    DLNUM.num = '';
    try { var sh = el('v375DlSearch'); if (sh) sh.value = ''; } catch (e0) { }
    DL.q = '';
    d.hidden = false; void d.offsetWidth;
    try { d.classList.add('v374DialOpen'); } catch (e1) { }
    dialTab(DL.tab || 'contacts');
    hap('tap');
    return true;
  }
  function closeDial() {
    var d = el('v374Dialer'); if (!d) return false;
    try { d.classList.remove('v374DialOpen'); d.classList.remove('v375dragging'); d.style.transform = ''; d.style.transition = ''; } catch (e0) { }
    try { setTimeout(function () { if (d && !d.classList.contains('v374DialOpen')) d.hidden = true; }, 270); } catch (e1) { }
    return true;
  }
  function wireDialSwipe(d) {
    if (d.__v375sw) return; d.__v375sw = true;
    /* ① 왼쪽→오른쪽 스와이프 = 손가락 따라 다이얼이 왼쪽에서 나온다 · 오른쪽→왼쪽 = 닫힘 */
    var g = null;
    document.addEventListener('touchstart', function (ev) {
      try {
        if (window.__v384DialSheet) { g = null; return; }   /* v384: 바텀시트 다이얼로그가 자체 스와이프를 처리 */
        if (!ev.touches || ev.touches.length !== 1) { g = null; return; }
        var dd = el('v374Dialer'); if (!dd) { g = null; return; }
        var t0 = ev.touches[0];
        if (!dd.hidden) {
          g = { inside: true, x: t0.clientX, y: t0.clientY, open: dd.classList.contains('v374DialOpen') };
          return;
        }
        var app = el('ch3App'); if (!app || app.hidden) { g = null; return; }
        /* v378 ②: 전화 다이얼은 일직선 순서의 왼쪽 끝 — 친구(홈) 탭에서만 왼쪽→오른쪽으로 밀어 다이얼을 연다 (다른 탭에서는 이전 탭 이동) */
        try { var st378 = window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState ? window.JB_CH3_MESSENGER.getState() : null; if (!st378 || !st378.open || st378.view !== 'tabs' || st378.tab !== 'friends' || st378.sheet) { g = null; return; } } catch (e378) { g = null; return; }
        var tg = ev.target;
        if (tg && tg.closest && tg.closest('.ch3-room,.ch3-composer,.ch3-sheet-wrap,.ch3-sheet,input,textarea,.ch3-msgs')) { g = null; return; }
        var main = app.querySelector('.ch3-main'); if (!main || !tg || !main.contains(tg)) { g = null; return; }
        g = { inside: false, x: t0.clientX, y: t0.clientY, open: false, w: (window.innerWidth || 390) };
      } catch (e0) { g = null; }
    }, { passive: true, capture: true });
    document.addEventListener('touchmove', function (ev) {
      try {
        if (window.__v384DialSheet) return;
        if (!g || !ev.touches || ev.touches.length !== 1) return;
        var dd = el('v374Dialer'); if (!dd) return;
        var t0 = ev.touches[0]; var dx = t0.clientX - g.x, dy = t0.clientY - g.y;
        if (Math.abs(dy) > Math.abs(dx) * 1.2) return;
        if (!g.inside && dx > 14 && dx > Math.abs(dy) * 1.5) {
          /* 손가락 따라 왼쪽에서 나오는 중 */
          if (dd.hidden) dd.hidden = false;
          dd.classList.add('v375dragging');
          var pct = Math.max(-100, Math.min(0, -100 + (dx / g.w) * 100));
          dd.style.transform = 'translate3d(' + pct.toFixed(1) + '%,0,0)';
        } else if (g.inside && g.open && dx < -14 && Math.abs(dy) < Math.abs(dx) * 1.2) {
          dd.classList.add('v375dragging');
          var pct2 = Math.max(-100, Math.min(0, (dx / g.w) * 100));
          dd.style.transform = 'translate3d(' + pct2.toFixed(1) + '%,0,0)';
        }
      } catch (e1) { }
    }, { passive: true, capture: true });
    document.addEventListener('touchend', function (ev) {
      try {
        if (window.__v384DialSheet) { g = null; return; }
        if (!g) return;
        var gg = g; g = null;
        var dd = el('v374Dialer'); if (!dd) return;
        var t0 = ev && ev.changedTouches && ev.changedTouches[0]; if (!t0) return;
        var dx = t0.clientX - gg.x, dy = t0.clientY - gg.y;
        dd.classList.remove('v375dragging'); dd.style.transform = ''; dd.style.transition = '';
        if (!gg.inside) {
          if (dx >= 60 && Math.abs(dx) > Math.abs(dy) * 1.5) { /* v374 가 열게 두되, 혹시 안 열렸으면 여기서 연다 */ setTimeout(function () { var d2 = el('v374Dialer'); if (d2 && !d2.classList.contains('v374DialOpen')) openDial(); }, 30); }
          else if (dd.hidden === false && !dd.classList.contains('v374DialOpen')) { dd.hidden = true; }
        } else if (gg.open && dx <= -60 && Math.abs(dx) > Math.abs(dy) * 1.5) { closeDial(); }
      } catch (e2) { }
    }, { passive: true, capture: true });
  }

  /* =====================================================================
     커뮤니티 목록에서 나간 방 제거 (나가기 = 퇴장 + 목록 제거)
     ===================================================================== */
  window.jb375MarkRoomRemoved = function (rid) {
    try {
      if (!rid) return false;
      var a = lsJson(LS_ROOMREM, []); if (!Array.isArray(a)) a = [];
      if (a.indexOf(rid) < 0) a.push(rid);
      lsSet(LS_ROOMREM, JSON.stringify(a.slice(-100)));
      applyRoomRemoved();
      return true;
    } catch (e) { return false; }
  };
  function applyRoomRemoved() {
    try {
      var a = lsJson(LS_ROOMREM, []); if (!Array.isArray(a) || !a.length) return;
      for (var i = 0; i < a.length; i++) {
        var rows = qsa('#ch3App .ch3-room[data-rid="' + String(a[i]).replace(/"/g, '\\"') + '"]');
        for (var j = 0; j < rows.length; j++) { if (!rows[j].classList.contains('v375roomHidden')) rows[j].classList.add('v375roomHidden'); }
      }
    } catch (e) { }
  }

  /* =====================================================================
     tick · init
     ===================================================================== */
  function tick() {
    try { hideEdgeTab(); } catch (e0) { }
    try { trackScreens(); } catch (e1) { }
    try { sweepAvatars(); } catch (e2) { }
    try { applyRoomRemoved(); } catch (e3) { }
    try { var dd = el('v374Dialer'); if (dd && dd.getAttribute('data-v375') !== '1') { ensureDialer(); dialTab(DL.tab || 'contacts'); } } catch (e4) { }
  }
  function hookDialerApi() {
    try {
      var B4 = window.jb374Beep; if (!B4 || !B4.dialer || B4.dialer.__v375) return false;
      V374DIAL_ORIG = B4.dialer;
      B4.dialer = {
        open: openDial, close: closeDial, call: function (num, name) { return dialSoon(num, name || ''); },
        input: function () { return DLNUM.num; }, state: function () { return { open: !!(el('v374Dialer') && el('v374Dialer').classList.contains('v374DialOpen')), num: DLNUM.num, tab: DL.tab }; },
        tab: dialTab, __v375: true
      };
      return true;
    } catch (e) { return false; }
  }
  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    try { wireHaptic(); } catch (e1) { }
    try { wireReturn(); } catch (e2) { }
    try { wireAvatarFallback(); } catch (e3) { }
    try { ensureDialer(); } catch (e4) { }
    try { hookDialerApi(); } catch (e7) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } tick(); }, 600); } catch (e5) { }   /* v390 ⚡ 350ms → 600ms */
    try { tick(); } catch (e6) { }
  }
  window.jb375Beep = {
    version: VERSION, T: T, t: t,
    dialer: { open: openDial, close: closeDial, tab: dialTab, tabNow: function () { return DL.tab; }, state: function () { return DL; }, input: function () { return DLNUM.num; }, call: function (num, name) { return dialSoon(num, name || ''); }, search: function (q) { DL.q = String(q || ''); var s = el('v375DlSearch'); if (s) s.value = DL.q; paintDialPanels(); }, group: function (g) { DL.group = g || 'all'; paintDialPanels(); }, contacts: allContacts, panes: paintDialPanels },
    recent: { list: recentList },
    fav: { get: favMap, toggle: favToggle },
    contactsPerm: { status: contactsPermStatus, request: askContactsPerm, load: loadPhoneContacts, has: hasPhoneContactsLoaded },
    markRoomRemoved: window.jb375MarkRoomRemoved,
    avatarFallback: avatarFallback, trackScreens: trackScreens,
    lastBefore: function () { return LAST_BEFORE; }, prevScreen: function () { return PREV_SCREEN; }, hideEdgeTab: hideEdgeTab, tick: tick
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
