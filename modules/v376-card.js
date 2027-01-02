/* =====================================================================
   v376 ①⑤③④ 「내 명함」 단일 카드 동기화 · 미니 QR · 자유 글씨 · 다중 저장 + 기본 명함
     (modules/v376-card.js · v347-gems v376-loader 2번째)
     · ① 상단 #v363CardHost = 실제 저장된 기본 명함하나만 렌더(cardHtml) — 기존 v358 캔버스 카드·중복 미리보기 숨김
          생성/저장/테마 변경/기본 명함 변경 즉시 위 카드 교체(단일 카드 규칙: 생성기 열리면 상단 카드 숨김)
     · ③ #v374GenPrev 빈 곳 탭 → ✍️ 글씨 쓰기 시트 → 자유 글씨 블록(CX.blocks · theme.blocks:[{t,x,y,sz?,f?,c?}])
          드래그 이동 · 탭 스타일 툴바 · 삭제는 v375-cards.js 와 연동
     · ④ 내 명함 여러 장 저장(LS jb376_mycards_v1) · 목록 · ⭐ 기본 명함 지정(전송·밀기·QR 은 기본 명함 사용)
          기본 명함 변경 시 기존 레거시(jb358_bizcard_v1 · jb373_mycard_theme_v1)와 단일 동기화
     · ⑤ 미니 QR 넣기 ON/OFF — theme.qr=1 (기본 우하단 · 드래그 theme.q=[x,y] · 내용은 @ID/초대 링크에서 재생성)
     · window.jb376Card = { version, loadMy, saveMy, defaultEntry, setDefaultMy, openNewCard, afterGenSave, onThemeChanged, toggleQr, openTextSheet, state, tick }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  var VERSION = 376;
  var LS_MYCARDS = 'jb376_mycards_v1';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang() { var l = 'ko'; try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { } if (l.indexOf('zh') === 0) l = 'zh'; if (LANGS.indexOf(l) < 0) l = 'ko'; return l; }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (window.jb372 && typeof window.jb372.queueToast === 'function') { window.jb372.queueToast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e2) { }
  }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }
  function C() { return window.jb373Card || null; }
  function B() { return window.jb358Card || null; }
  function G() { try { return (window.jb374Cards && window.jb374Cards.state) ? window.jb374Cards.state().gen : null; } catch (e) { return null; } }
  function CX() { try { return (window.jb375Cards && window.jb375Cards.state) ? window.jb375Cards.state() : null; } catch (e) { return null; } }

  var T = {
    toolsNew: { ko: '➕ 새 명함 만들기', en: '➕ New card', ja: '➕ 新しい名刺', zh: '➕ 新建名片', th: '➕ สร้างนามบัตรใหม่', vi: '➕ Tạo danh thiếp mới', es: '➕ Nueva tarjeta', ru:'➕ Новая карта' },
    qrToggle: { ko: '미니 QR 넣기', en: 'Mini QR', ja: 'ミニQRを入れる', zh: '放入迷你二维码', th: 'ใส่ QR เล็ก', vi: 'Thêm QR nhỏ', es: 'Añadir mini QR', ru:'Мини QR-код' },
    myHead: { ko: '내 명함', en: 'My cards', ja: 'マイ名刺', zh: '我的名片', th: 'นามบัตรของฉัน', vi: 'Danh thiếp của tôi', es: 'Mis tarjetas', ru:'Мои карты' },
    myCount: { ko: '{n}장', en: '{n} cards', ja: '{n}枚', zh: '{n} 张', th: '{n} ใบ', vi: '{n} thẻ', es: '{n} tarjetas', ru:'{n} карты' },
    defBadge: { ko: '⭐ 기본 명함', en: '⭐ Default', ja: '⭐ 基本名刺', zh: '⭐ 默认名片', th: '⭐ ค่าเริ่มต้น', vi: '⭐ Mặc định', es: '⭐ Predeterminada', ru:'⭐ По умолчанию' },
    setDef: { ko: '기본으로', en: 'Set default', ja: '基本にする', zh: '设为默认', th: 'ตั้งเป็นค่าเริ่มต้น', vi: 'Đặt mặc định', es: 'Predeterminar', ru:'Установить по умолчанию' },
    defSet: { ko: '기본 명함으로 설정했어요', en: 'Set as default card', ja: '基本名刺に設定しました', zh: '已设为默认名片', th: 'ตั้งเป็นนามบัตรค่าเริ่มต้นแล้ว', vi: 'Đã đặt làm danh thiếp mặc định', es: 'Establecida como tarjeta predeterminada', ru:'Установить картой по умолчанию' },
    alreadyDef: { ko: '이미 기본 명함이에요', en: 'Already the default card', ja: 'すでに基本名刺です', zh: '已是默认名片', th: 'เป็นค่าเริ่มต้นอยู่แล้ว', vi: 'Đã là mặc định rồi', es: 'Ya es la predeterminada', ru:'Уже карта по умолчанию' },
    genCancel: { ko: '✕ 새 명함 닫기', en: '✕ Close new card', ja: '✕ 閉じる', zh: '✕ 关闭新名片', th: '✕ ปิดนามบัตรใหม่', vi: '✕ Đóng', es: '✕ Cerrar nueva', ru:'✕ Закрыть новую карту' },
    genHint2: { ko: '빈 곳을 탭하면 글씨를 쓸 수 있어요 · QR은 끌어서 이동', en: 'Tap an empty spot to write text · drag the QR to move', ja: '空いている所をタップで文字 · QRはドラッグで移動', zh: '点按空白处写字 · 拖动二维码移动', th: 'แตะที่ว่างเพื่อเขียนข้อความ · ลาก QR เพื่อย้าย', vi: 'Chạm chỗ trống để viết chữ · kéo QR để di chuyển', es: 'Toca un espacio vacío para escribir · arrastra el QR', ru:'Коснитесь пустого места, чтобы написать текст · перетащите QR-код для перемещения' },
    txtTitle: { ko: '✍️ 글씨 쓰기', en: '✍️ Write text', ja: '✍️ 文字を書く', zh: '✍️ 写字', th: '✍️ เขียนข้อความ', vi: '✍️ Viết chữ', es: '✍️ Escribir texto', ru:'✍️ Написать текст' },
    txtPh: { ko: '문구를 입력하세요 (영업시간·위치·홍보 문구 등)', en: 'Type text (hours · location · promo)', ja: '文言を入力（営業時間・場所・宣伝など）', zh: '输入文案（营业时间·位置·宣传语）', th: 'พิมพ์ข้อความ (เวลาเปิด·ที่ตั้ง·โปรโมชัน)', vi: 'Nhập nội dung (giờ mở cửa·địa chỉ·khuyến mãi)', es: 'Escribe el texto (horario · ubicación · promoción)', ru:'Введите текст (часы работы · местоположение · промо)' },
    txtEmpty: { ko: '문구를 입력해 주세요', en: 'Please type some text', ja: '文言を入力してください', zh: '请输入文案', th: 'กรุณาพิมพ์ข้อความ', vi: 'Hãy nhập nội dung', es: 'Escribe algún texto', ru:'Пожалуйста, введите текст' },
    txtMax: { ko: '글씨는 최대 6개까지 넣을 수 있어요', en: 'Up to 6 text blocks', ja: '文字は最大6つまで', zh: '最多可放 6 段文字', th: 'ใส่ข้อความได้สูงสุด 6 ชิ้น', vi: 'Tối đa 6 khối chữ', es: 'Máximo 6 bloques de texto', ru:'До 6 текстовых блоков' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    ok: { ko: '확인', en: 'OK', ja: '確認', zh: '确认', th: 'ตกลง', vi: 'OK', es: 'Aceptar', ru:'ХОРОШО' },
    qrOn: { ko: '미니 QR ON', en: 'Mini QR ON', ja: 'ミニQR ON', zh: '迷你二维码 ON', th: 'QR เล็ก ON', vi: 'QR nhỏ ON', es: 'Mini QR ON', ru:'Мини QR ВКЛ.' },
    qrOff: { ko: '미니 QR OFF', en: 'Mini QR OFF', ja: 'ミニQR OFF', zh: '迷你二维码 OFF', th: 'QR เล็ก OFF', vi: 'QR nhỏ OFF', es: 'Mini QR OFF', ru:'Мини-QR ВЫКЛ.' },
    genFirst: { ko: '명함을 먼저 생성해 주세요', en: 'Generate a card first', ja: '先に名刺を生成してください', zh: '请先生成名片', th: 'สร้างนามบัตรก่อน', vi: 'Hãy tạo danh thiếp trước', es: 'Primero genera una tarjeta', ru:'Сначала создайте карту' },
    memoSaved: { ko: '기본 명함으로 저장했어요', en: 'Saved as default card', ja: '基本名刺として保存しました', zh: '已保存为默认名片', th: 'บันทึกเป็นนามบัตรค่าเริ่มต้นแล้ว', vi: 'Đã lưu làm danh thiếp mặc định', es: 'Guardada como predeterminada', ru:'Сохранено как карта по умолчанию.' },
    /* v387 58-6: 내 명함 삭제 · 0장 빈 상태 */
    myDel: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    myDelYes: { ko: '삭제하기', en: 'Delete', ja: '削除する', zh: '删除', th: 'ลบเลย', vi: 'Xóa ngay', es: 'Eliminar', ru:'Удалить' },
    myDelConfirm: { ko: '「{n}」 명함을 지울까요?', en: 'Delete the card “{n}”?', ja: '「{n}」の名刺を削除しますか？', zh: '要删除「{n}」名片吗？', th: 'ลบนามบัตร “{n}” ใช่ไหม?', vi: 'Xóa danh thiếp “{n}”?', es: '¿Eliminar la tarjeta «{n}»?', ru:'Удалить карточку «{n}»?' },
    myDelDone: { ko: '명함을 지웠어요', en: 'Card deleted', ja: '名刺を削除しました', zh: '已删除名片', th: 'ลบนามบัตรแล้ว', vi: 'Đã xóa danh thiếp', es: 'Tarjeta eliminada', ru:'Карта удалена' },
    myEmpty: { ko: '저장된 내 명함이 없어요 · 새 명함으로 만들어 보세요', en: 'No saved cards yet · make a new card', ja: '保存されたマイ名刺はありません · 新しい名刺を作ってみましょう', zh: '还没有保存的名片 · 试着新建一张', th: 'ยังไม่มีนามบัตรที่บันทึก · สร้างนามบัตรใหม่เลย', vi: 'Chưa có danh thiếp đã lưu · hãy tạo danh thiếp mới', es: 'Aún no tienes tarjetas · crea una nueva', ru:'Сохраненных карт пока нет · создать новую карту' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) for (var v in vars) if (Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v]));
    return s;
  }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }

  var SYNCING = false;
  var GEN_SAVING = 0;
  function inGenSave() { return !!(GEN_SAVING && (Date.now() - GEN_SAVING) < 3000); }
  /* v387 58-6: 내 명함을 전부 지워 0장이 된 상태 표시 (레거시 jb358 카드가 프로필 이름으로 되살아나지 않게) */
  var LS_CLEARED = 'jb376_mycards_cleared_v1';
  function isCleared() { try { return String(localStorage.getItem(LS_CLEARED) || '') === '1'; } catch (e) { return false; } }
  function setCleared(on) { lsSet(LS_CLEARED, on ? '1' : '0'); }

  /* =====================================================================
     1. 내 명함 저장소 (다중 · 기본 명함) + 레거시(jb358·jb373) 단일 동기화
     ===================================================================== */
  var CKEYS = ['kakao', 'insta', 'email', 'phone', 'kk', 'wc', 'wa'];
  function normContacts(rc) {
    rc = (rc && typeof rc === 'object') ? rc : {};
    var o = {};
    for (var i = 0; i < CKEYS.length; i++) {
      var k = CKEYS[i]; var row = rc[k] || {};
      var id = String(row.id || '').slice(0, 48);
      var on = (row.on !== undefined) ? !!row.on : !!id.trim();
      o[k] = { on: on, id: id };
    }
    return o;
  }
  function normEntry(raw) {
    if (!raw || typeof raw !== 'object') return null;
    var e = {
      id: String(raw.id || ('mc_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6))),
      name: String(raw.name || '').trim().slice(0, 24),
      tagline: String(raw.tagline || '').trim().slice(0, 60),
      city: String(raw.city || '').trim().slice(0, 28),
      country: String(raw.country || 'KR').toUpperCase().slice(0, 2),
      contacts: normContacts(raw.contacts),
      theme: C() && C().sanitize ? C().sanitize(raw.theme) : (raw.theme || {}),
      createdAt: Number(raw.createdAt) || Date.now(),
      isDefault: !!raw.isDefault || !!raw['default']
    };
    if (!e.name) return null;
    return e;
  }
  function entryFromLegacy(c) {
    c = c || (B() && B().load ? (B().load() || {}) : {});
    return {
      id: 'mc_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5),
      name: String(c.name || '').trim().slice(0, 24), tagline: String(c.tagline || '').trim().slice(0, 60),
      city: String(c.city || '').trim().slice(0, 28), country: String(c.country || 'KR').toUpperCase().slice(0, 2),
      contacts: normContacts(c.contacts), theme: C().myTheme(), createdAt: Date.now(), isDefault: true
    };
  }
  function saveMy(arr) {
    var out = [];
    for (var i = 0; i < (arr || []).length; i++) {
      var e = arr[i]; if (!e) continue;
      out.push({ id: e.id, name: e.name, tagline: e.tagline, city: e.city, country: e.country, contacts: e.contacts, theme: e.theme, createdAt: e.createdAt, isDefault: !!e.isDefault });
    }
    if (out.length) setCleared(false);
    return lsSet(LS_MYCARDS, JSON.stringify(out));
  }
  function loadMy() {
    var arr = lsJson(LS_MYCARDS, null);
    if (!Array.isArray(arr) || !arr.length) {
      if (isCleared()) return [];
      var c = B() && B().load ? (B().load() || {}) : {};
      if (String(c.name || '').trim()) {
        arr = [entryFromLegacy(c)];
        saveMy(arr);
      } else return [];
    }
    var out = [], hasDef = false;
    for (var i = 0; i < arr.length; i++) { var e = normEntry(arr[i]); if (!e) continue; out.push(e); if (e.isDefault) hasDef = true; }
    if (out.length && !hasDef) { out[0].isDefault = true; saveMy(out); }
    return out;
  }
  function defaultEntry(arr) {
    arr = arr || loadMy();
    for (var i = 0; i < arr.length; i++) if (arr[i].isDefault) return arr[i];
    return arr.length ? arr[0] : null;
  }
  function findEntry(arr, id) { for (var i = 0; i < arr.length; i++) if (arr[i].id === id) return arr[i]; return null; }
  function themeIdOf(th) { try { return String((th && th.palette) || '') || 'blackgold'; } catch (e) { return 'blackgold'; } }

  /* 기본 명함 → 기존 저장소(jb358_bizcard_v1 · jb373_mycard_theme_v1)로 단일 동기화 */
  function syncLegacy(e) {
    if (!e) return false;
    SYNCING = true;
    try {
      var b = B();
      if (b && typeof b.save === 'function') {
        var cur = b.load ? (b.load() || {}) : {};
        b.save({ name: e.name, tagline: e.tagline, city: e.city, country: e.country, avatar: cur.avatar || 'bee', contacts: e.contacts });
      }
      var c = C();
      if (c && typeof c.setMyTheme === 'function') c.setMyTheme(e.theme, themeIdOf(e.theme));
    } catch (e0) { }
    SYNCING = false;
    return true;
  }
  function setDefaultMy(id) {
    var arr = loadMy(); var e = findEntry(arr, id); if (!e) return false;
    if (e.isDefault) { toast(t('alreadyDef')); return true; }
    for (var i = 0; i < arr.length; i++) arr[i].isDefault = (arr[i].id === id);
    saveMy(arr);
    syncLegacy(e);
    paintMineTop(true); paintMyList(true); paintQrToggles();
    toast(t('defSet')); hap('tap');
    return true;
  }
  /* 디자인 적용(applyTheme) · 🎨 직접 만들기(setMyTheme) → 기본 명함 테마 갱신 */
  function onThemeChanged(th, id) {
    try {
      var arr = loadMy(); var d = defaultEntry(arr); if (!d) return false;
      d.theme = C().sanitize(th || d.theme);
      saveMy(arr);
      paintMineTop(true); paintMyList(true); paintQrToggles();
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     2. 상단 단일 카드 (#v363CardHost) — 실제 저장된 기본 명함 하나만
     ===================================================================== */
  function myData() {
    var d = null;
    try { if (C() && typeof C().myCardData === 'function') d = C().myCardData(); } catch (e0) { }
    if (!d) {
      var c = (B() && B().load) ? (B().load() || {}) : {};
      var pcs = []; try { if (B() && B().publicContacts) pcs = B().publicContacts(c) || []; } catch (e1) { }
      d = { name: c.name || 'JUNE', tagline: c.tagline || '', country: c.country || 'KR', city: c.city || '', contacts: pcs, theme: C().myTheme ? C().myTheme() : {} };
    }
    /* v387 58-6: 미니 QR 는 항상 ON — 내 명함 데이터에 qr:1/q 를 보장한다 */
    var th = (C() && C().sanitize) ? C().sanitize(d.theme) : (d.theme || {});
    th.qr = 1; if (!th.q || th.q.length !== 2) th.q = [85, 76];
    d.theme = th;
    return d;
  }
  function paintMineTop(force) {
    try {
      var host = el('v363CardHost'); if (!host) return false;
      var c = C(); if (!c || typeof c.cardHtml !== 'function') return false;
      var d = myData();
      var sig = JSON.stringify([d.name, d.tagline, d.city, d.country, d.contacts, d.theme]);
      if (!force && host.getAttribute('data-v376-sig') === sig && el('v376MineCard')) return true;
      host.setAttribute('data-v376-sig', sig);
      /* 기존 v358 캔버스 카드(고정 블랙골드)는 숨김 — 중복 카드 제거 (CSS #v358MyCard display:none) */
      var old = el('v358MyCard'); if (old) old.style.display = 'none';
      host.innerHTML = '<div id="v376MineCard" class="v376TopCard" aria-label="' + esc(String(d.name || '')) + '">' + c.cardHtml(d, { attr: ' data-v376-mycard="1"' }) + '</div>';
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     3. 내 명함 목록 (다중 저장 + ⭐ 기본 명함) · 도구 줄
     ===================================================================== */
  function entryCardData(e) {
    var cs = [];
    try { if (B() && typeof B().publicContacts === 'function') cs = B().publicContacts({ contacts: e.contacts }) || []; } catch (e0) { }
    return { name: e.name || 'MY CARD', tagline: e.tagline || '', city: e.city || '', country: e.country || 'KR', contacts: cs, theme: e.theme };
  }
  function ensureMineExtras() {
    try {
      var mine = el('v373MineSec'); if (!mine) return false;
      var bar = el('v373ThemeBar');
      if (!el('v376MineTools')) {
        var tools = document.createElement('div'); tools.id = 'v376MineTools';
        /* v387 58-6: 「미니 QR 넣기」 토글 제거(항상 ON) — 새 명함 만들기 버튼만 남긴다 */
        tools.innerHTML = '<button type="button" id="v376NewCard" class="v376ToolBtn">' + esc(t('toolsNew')) + '</button>';
        if (bar && bar.parentNode === mine) mine.insertBefore(tools, bar.nextSibling); else mine.appendChild(tools);
        tools.addEventListener('click', function (ev) {
          try {
            var tg = ev && ev.target; if (!tg || !tg.closest) return;
            if (tg.closest('#v376NewCard')) { ev.preventDefault(); ev.stopPropagation(); openNewCard(); return; }
          } catch (e0) { }
        }, false);
      }
      if (!el('v376MyList')) {
        var list = document.createElement('div'); list.id = 'v376MyList';
        var tools2 = el('v376MineTools');
        if (tools2 && tools2.parentNode === mine) mine.insertBefore(list, tools2.nextSibling); else mine.appendChild(list);
        list.addEventListener('click', function (ev) {
          try {
            var delB = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v376-mydel]') : null;
            if (delB) { ev.preventDefault(); ev.stopPropagation(); openMyDelete(delB.getAttribute('data-v376-mydel')); return; }
            var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v376-my]') : null; if (!b) return;
            ev.preventDefault(); ev.stopPropagation();
            setDefaultMy(b.getAttribute('data-v376-my'));
          } catch (e0) { }
        }, false);
      }
      return true;
    } catch (e) { return false; }
  }
  function paintMyList(force) {
    try {
      ensureMineExtras();
      var list = el('v376MyList'); if (!list) return false;
      var arr = loadMy();
      var th = C() && C().myTheme ? C().myTheme() : null;
      var sig = JSON.stringify([arr.map(function (e) { return [e.id, e.name, e.isDefault, e.theme && e.theme.palette, e.theme && e.theme.qr]; }), lang(), th && th.palette]);
      if (!force && list.getAttribute('data-v376-sig') === sig) return true;
      list.setAttribute('data-v376-sig', sig);
      if (!arr.length) { list.innerHTML = '<div class="v387MyEmpty" id="v387MyEmpty">' + esc(t('myEmpty')) + '</div>'; list.hidden = false; return true; }
      list.hidden = false;
      var h = '<div class="v376mlHead"><b>' + esc(t('myHead')) + ' <span>' + esc(t('myCount', { n: arr.length })) + '</span></b><small>' + esc(t('setDef')) + ' → ' + esc(t('defBadge')) + '</small></div><div class="v376mlRow">';
      for (var i = 0; i < arr.length; i++) {
        var e = arr[i];
        var tlab = (window.jb376Themes && window.jb376Themes.labelOfTheme) ? window.jb376Themes.labelOfTheme(e.theme) : String((e.theme && e.theme.name) || '');
        /* v387 58-6: 각 내 명함 옆에 삭제 버튼 — 버튼 안에 버튼을 넣지 않도록 div 래퍼로 분리 */
        h += '<div class="v376MyItem' + (e.isDefault ? ' on' : '') + '" data-v376-item="' + esc(e.id) + '">' +
          '<button type="button" class="v376MyPick" data-v376-my="' + esc(e.id) + '" aria-pressed="' + (e.isDefault ? 'true' : 'false') + '">' +
          '<span class="v376MiniCard">' + (C() && C().cardHtml ? C().cardHtml(entryCardData(e), { attr: ' data-v376-mymini="' + esc(e.id) + '"' }) : '') + '</span>' +
          '<span class="v376MyMeta"><b>' + esc(e.name) + '</b>' + (tlab ? '<em>' + esc(tlab) + '</em>' : '') +
          '<i class="' + (e.isDefault ? 'v376DefBadge' : 'v376SetDef') + '">' + esc(e.isDefault ? t('defBadge') : t('setDef')) + '</i></span></button>' +
          '<button type="button" class="v376MyDel" data-v376-mydel="' + esc(e.id) + '" aria-label="' + esc(t('myDel')) + '">' + esc(t('myDel')) + '</button></div>';
      }
      h += '</div>';
      list.innerHTML = h;
      return true;
    } catch (e) { return false; }
  }

  /* v387 58-6: 내 명함 삭제 — 확인창(취소/삭제) → 삭제 · 기본 명함이면 다음 명함이 기본이 되고, 0장도 허용 */
  function ensureMyDelModal() {
    var m = el('v376MyDelModal'); if (m) return m;
    m = document.createElement('div'); m.id = 'v376MyDelModal'; m.className = 'v373Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v373Sheet v387DelSheet"><div class="v373Head"><b class="v387DelTitle" id="v376MyDelTitle"></b><button type="button" class="v373X" id="v376MyDelX" aria-label="' + esc(t('cancel')) + '">✕</button></div>' +
      '<div class="v373Body"><p class="v387DelText" id="v376MyDelText"></p></div>' +
      '<div class="v373Foot"><button type="button" id="v376MyDelNo">' + esc(t('cancel')) + '</button><button type="button" class="pri v387DelYes" id="v376MyDelYes">' + esc(t('myDelYes')) + '</button></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeMyDelete(); } catch (e0) { } });
    el('v376MyDelX').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeMyDelete(); });
    el('v376MyDelNo').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeMyDelete(); });
    el('v376MyDelYes').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } confirmMyDelete(); });
    return m;
  }
  var DEL_ID = '';
  function openMyDelete(id) {
    try {
      var arr = loadMy(); var e = findEntry(arr, id); if (!e) return false;
      DEL_ID = e.id;
      var m = ensureMyDelModal();
      el('v376MyDelTitle').textContent = t('myDel');
      el('v376MyDelText').textContent = t('myDelConfirm', { n: e.name || '' });
      el('v376MyDelNo').textContent = t('cancel'); el('v376MyDelYes').textContent = t('myDelYes');
      m.hidden = false; hap('tap');
      return true;
    } catch (er) { return false; }
  }
  function closeMyDelete() { var m = el('v376MyDelModal'); if (m) m.hidden = true; DEL_ID = ''; return true; }
  function confirmMyDelete() {
    try {
      var id = DEL_ID; if (!id) return false;
      var arr = loadMy(); var idx = -1;
      for (var i = 0; i < arr.length; i++) if (arr[i].id === id) { idx = i; break; }
      if (idx < 0) { closeMyDelete(); return false; }
      var wasDef = !!arr[idx].isDefault;
      arr.splice(idx, 1);
      if (arr.length) {
        if (wasDef) for (var j = 0; j < arr.length; j++) arr[j].isDefault = (j === 0);
        saveMy(arr);
        syncLegacy(arr[0].isDefault ? arr[0] : defaultEntry(arr));
      } else {
        try { localStorage.setItem(LS_MYCARDS, JSON.stringify([])); localStorage.setItem(LS_CLEARED, '1'); } catch (e0) { }
        /* 레거시 카드도 비운다 — 프로필 이름으로 다시 생기지 않게 */
        try { var b = B(); if (b && b.save) b.save({ name: '', tagline: '', city: '', country: 'KR', contacts: { kakao: { on: false, id: '' }, insta: { on: false, id: '' }, email: { on: false, id: '' }, phone: { on: false, id: '' } } }); } catch (e1) { }
      }
      closeMyDelete();
      paintMineTop(true); paintMyList(true); paintQrToggles();
      try { if (window.jb374Cards && window.jb374Cards.tick) window.jb374Cards.tick(); } catch (e2) { }
      toast(t('myDelDone')); hap('tap');
      return true;
    } catch (e) { closeMyDelete(); return false; }
  }

  /* =====================================================================
     4. 생성기 확장 — 디자인 선택 은 v376-themes · 미니 QR 토글 · 빈 곳 글씨 · 새 명함 닫기
     ===================================================================== */
  function ensureGenExtras() {
    try {
      var box = el('v374GenBox'); if (!box) return false;
      if (window.jb376Themes && window.jb376Themes.ensureGenBtn) { try { window.jb376Themes.ensureGenBtn(); } catch (e0) { } }
      if (!el('v376GenQrRow')) {
        var row = document.createElement('div'); row.id = 'v376GenQrRow'; row.className = 'v376GenQrRow';
        /* v387 58-6: 미니 QR 토글 제거(항상 ON) — 새 명함 닫기 버튼만 */
        row.innerHTML = '<button type="button" id="v376GenCancel" class="v376GenCancel" hidden>' + esc(t('genCancel')) + '</button>';
        var genBtn = el('v374GenBtn');
        var anchor = el('v376GenDesign');
        if (anchor && anchor.parentNode === box) box.insertBefore(row, anchor.nextSibling);
        else if (genBtn && genBtn.parentNode === box) box.insertBefore(row, genBtn);
        else box.appendChild(row);
        row.addEventListener('click', function (ev) {
          try {
            var tg = ev && ev.target; if (!tg || !tg.closest) return;
            if (tg.closest('#v376GenCancel')) { ev.preventDefault(); ev.stopPropagation(); closeNewCard(); return; }
          } catch (e1) { }
        }, false);
      }
      if (!el('v376GenHint')) {
        var hint = document.createElement('p'); hint.id = 'v376GenHint'; hint.textContent = t('genHint2');
        var gbtn = el('v374GenBtn');
        if (gbtn && gbtn.parentNode === box) box.insertBefore(hint, gbtn); else box.appendChild(hint);
      }
      return true;
    } catch (e) { return false; }
  }
  function paintGenExtras() {
    try {
      ensureGenExtras();
      var g = G();
      var cancel = el('v376GenCancel');
      var saved = true; try { saved = !!(B() && B().load && String((B().load() || {}).name || '').trim()); } catch (e0) { }
      if (cancel) cancel.hidden = !(saved && g && g.shown);
      /* 로딩/저장 후 상태 동기화 (v375 syncPreview 가 처리) */
      return true;
    } catch (e) { return false; }
  }
  function openNewCard() {
    try {
      var g = G(); if (!g) return false;
      g.shown = true; g.card = null; g.roll = 0; g.style = 'random';
      var rv = el('v374GenReveal'); if (rv) rv.hidden = true;
      var cx = CX();
      if (cx) { cx.ref = null; cx.pos = {}; cx.sty = {}; cx.blocks = []; cx.qr = 0; cx.q = null; cx.sel = ''; }
      try { if (window.jb375Cards && window.jb375Cards.closeBlockBar) window.jb375Cards.closeBlockBar(); } catch (e0) { }
      try { if (window.jb375Cards) window.jb375Cards.prefillDefaults(false); } catch (e1) { }
      try { if (window.jb374Cards && window.jb374Cards.tick) window.jb374Cards.tick(); } catch (e2) { }
      paintGenExtras(); paintQrToggles();
      try { var box = el('v374GenBox'); if (box && box.scrollIntoView) box.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e3) { }
      hap('tap');
      return true;
    } catch (e) { return false; }
  }
  function closeNewCard() {
    try {
      var g = G(); if (!g) return false;
      g.shown = false; g.card = null;
      var rv = el('v374GenReveal'); if (rv) rv.hidden = true;
      try { if (window.jb374Cards && window.jb374Cards.tick) window.jb374Cards.tick(); } catch (e0) { }
      paintMineTop(true); paintMyList(true); paintQrToggles();
      hap('tap');
      return true;
    } catch (e) { return false; }
  }
  /* 저장 완료(v374 saveGen + v375 finishSave 뒤) → 내 명함 목록에 저장 · 기본 명함으로 교체 */
  var saveTimer = 0;
  function scheduleAfterSave() {
    try { clearTimeout(saveTimer); } catch (e0) { }
    saveTimer = setTimeout(afterGenSave, 200);
  }
  function afterGenSave() {
    try {
      var g = G(); if (!g || !g.card) return false;
      var c = C(); if (!c) return false;
      var inp = window.jb375Cards ? window.jb375Cards.readInputs() : {};
      if (!inp.name) return false;
      var arr = loadMy();
      var ex = null;
      for (var i = 0; i < arr.length; i++) if (String(arr[i].name).toLowerCase() === String(inp.name).toLowerCase()) { ex = arr[i]; break; }
      var contacts = ex ? normContacts(ex.contacts) : normContacts({});
      contacts.phone = { on: !!inp.phone, id: String(inp.phone || '').slice(0, 48) };
      contacts.kk = { on: !!inp.kk, id: String(inp.kk || '').slice(0, 48) };
      contacts.wc = { on: !!inp.wc, id: String(inp.wc || '').slice(0, 48) };
      contacts.wa = { on: !!inp.wa, id: String(inp.wa || '').slice(0, 48) };
      var entry = {
        id: ex ? ex.id : ('mc_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5)),
        name: String(inp.name).slice(0, 24), tagline: String(inp.tagline || '').slice(0, 60), city: String(inp.city || '').slice(0, 28),
        country: (ex && ex.country) || 'KR', contacts: contacts, theme: c.sanitize(g.card.theme),
        createdAt: Date.now(), isDefault: true
      };
      for (var j = 0; j < arr.length; j++) arr[j].isDefault = false;
      if (ex) { for (var k = 0; k < arr.length; k++) if (arr[k].id === ex.id) arr[k] = entry; }
      else arr.unshift(entry);
      saveMy(arr);
      g.shown = false; g.card = g.card;
      GEN_SAVING = 0;
      syncLegacy(entry);
      paintMineTop(true); paintMyList(true);
      try { if (window.jb374Cards && window.jb374Cards.tick) window.jb374Cards.tick(); } catch (e2) { }
      paintQrToggles();
      return true;
    } catch (e) { return false; }
  }

  /* ---------- ⑤ 미니 QR — v387 58-6: 토글 없이 항상 ON 고정 ---------- */
  function genVisible() {
    try { var box = el('v374GenBox'); return !!(box && !box.hidden && box.offsetParent); } catch (e) { return false; }
  }
  function qrOnNow() { return true; }
  function paintQrToggles() {
    try {
      qsa('.v376QrToggle').forEach(function (b) {
        b.textContent = t('qrToggle') + ' · ON';
        b.classList.add('on');
        b.setAttribute('aria-pressed', 'true');
      });
      return true;
    } catch (e) { return false; }
  }
  function toggleQr() {
    /* v387 58-6: 미니 QR 은 항상 ON — 끄지 않는다 */
    try {
      var c = C(); if (!c) return false;
      var g = G();
      if (genVisible()) {
        var cx = CX(); if (!cx) return false;
        cx.qr = 1; if (!cx.q || cx.q.length !== 2) cx.q = [85, 76];
        if (g && g.card) { try { if (window.jb375Cards && window.jb375Cards.applyExtrasToTheme) window.jb375Cards.applyExtrasToTheme(g.card); } catch (e0) { } try { if (window.jb375Cards && window.jb375Cards.renderPreview) window.jb375Cards.renderPreview(); } catch (e1) { } }
      } else {
        var arr = loadMy(); var d = defaultEntry(arr); if (!d) return false;
        var th = c.sanitize(d.theme); th.qr = 1; if (!th.q || th.q.length !== 2) th.q = [85, 76];
        d.theme = c.sanitize(th);
        saveMy(arr); syncLegacy(d); paintMineTop(true); paintMyList(true);
      }
      paintQrToggles(); hap('tap');
      toast(t('qrOn'));
      return true;
    } catch (e) { return false; }
  }

  /* ---------- ③ 빈 곳 탭 → ✍️ 글씨 쓰기 ---------- */
  var TXT = { x: 50, y: 50 };
  function ensureTextSheet() {
    var m = el('v376TextSheet'); if (m) return m;
    m = document.createElement('div'); m.id = 'v376TextSheet'; m.className = 'v373Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v373Sheet v376TxSheet"><div class="v373Head"><b class="v376TxTitle" id="v376TxTitle"></b><button type="button" class="v373X" id="v376TxX" aria-label="' + esc(t('cancel')) + '">✕</button></div>' +
      '<div class="v373Body"><input id="v376TextInput" class="v376TxInput" type="text" maxlength="40" autocomplete="off"><p class="v376TxHint" id="v376TxHint"></p></div>' +
      '<div class="v373Foot"><button type="button" id="v376TxCancel">' + esc(t('cancel')) + '</button><button type="button" class="pri" id="v376TxOk">' + esc(t('ok')) + '</button></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeTextSheet(); } catch (e0) { } });
    el('v376TxX').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeTextSheet(); });
    el('v376TxCancel').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeTextSheet(); });
    el('v376TxOk').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } confirmText(); });
    var inp = el('v376TextInput');
    if (inp) inp.addEventListener('keydown', function (ev) { try { if (ev && (ev.key === 'Enter' || ev.keyCode === 13)) { ev.preventDefault(); confirmText(); } } catch (e1) { } });
    return m;
  }
  function openTextSheet(x, y) {
    try {
      TXT.x = Math.max(8, Math.min(92, Math.round(Number(x) || 50)));
      TXT.y = Math.max(8, Math.min(92, Math.round(Number(y) || 50)));
      var m = ensureTextSheet();
      el('v376TxTitle').textContent = t('txtTitle');
      var inp = el('v376TextInput'); inp.placeholder = t('txtPh'); inp.value = '';
      el('v376TxHint').textContent = t('txtMax');
      el('v376TxCancel').textContent = t('cancel'); el('v376TxOk').textContent = t('ok');
      m.hidden = false;
      try { setTimeout(function () { try { inp.focus(); } catch (e0) { } }, 60); } catch (e1) { }
      return true;
    } catch (e) { return false; }
  }
  function closeTextSheet() { var m = el('v376TextSheet'); if (m) m.hidden = true; return true; }
  function confirmText() {
    try {
      var inp = el('v376TextInput'); var v = inp ? String(inp.value || '').replace(/\s+/g, ' ').trim() : '';
      if (!v) { toast(t('txtEmpty')); return false; }
      var g = G(); if (!g || !g.card) { closeTextSheet(); return false; }
      var cx = CX(); if (!cx) return false;
      if (cx.blocks.length >= 6) { toast(t('txtMax')); closeTextSheet(); return false; }
      cx.blocks.push({ t: v.slice(0, 40), x: TXT.x, y: TXT.y });
      try { if (window.jb375Cards && window.jb375Cards.applyExtrasToTheme) window.jb375Cards.applyExtrasToTheme(g.card); } catch (e0) { }
      try { if (window.jb375Cards && window.jb375Cards.renderPreview) window.jb375Cards.renderPreview(); } catch (e1) { }
      closeTextSheet(); hap('tap');
      return true;
    } catch (e) { return false; }
  }

  /* ---------- 미니 QR 드래그 (생성기 미리보기) ---------- */
  var QD = null, QD_AT = 0;
  function wireQrDrag() {
    if (window.__v376QrDrag) return; window.__v376QrDrag = true;
    document.addEventListener('pointerdown', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var qb = tg.closest('#v374GenPrev [data-v376-qr]'); if (!qb) return;
        var card = qb.closest('.v373Card'); if (!card) return;
        var r = card.getBoundingClientRect(); if (!r.width || !r.height) return;
        QD = { el: qb, card: card, x0: ev.clientX, y0: ev.clientY, rect: r, moved: false, pid: ev.pointerId };
        try { qb.setPointerCapture && ev.pointerId != null && qb.setPointerCapture(ev.pointerId); } catch (e0) { }
      } catch (e) { QD = null; }
    }, true);
    document.addEventListener('pointermove', function (ev) {
      try {
        if (!QD) return;
        var dx = ev.clientX - QD.x0, dy = ev.clientY - QD.y0;
        if (!QD.moved && (dx * dx + dy * dy) < 36) return;
        if (!QD.moved) { QD.moved = true; QD.el.classList.add('v376QrDragging'); try { QD.el.setPointerCapture && ev.pointerId != null && QD.el.setPointerCapture(ev.pointerId); } catch (e0) { } }
        var r = QD.rect;
        var px = Math.max(10, Math.min(90, ((ev.clientX - r.left) / r.width) * 100));
        var py = Math.max(10, Math.min(90, ((ev.clientY - r.top) / r.height) * 100));
        QD.el.style.left = px.toFixed(1) + '%'; QD.el.style.top = py.toFixed(1) + '%';
        QD.px = Math.round(px); QD.py = Math.round(py);
        try { ev.preventDefault(); } catch (e1) { }
      } catch (e) { }
    }, true);
    document.addEventListener('pointerup', function (ev) {
      try {
        if (!QD) return; var d = QD; QD = null;
        try { d.el.classList.remove('v376QrDragging'); } catch (e0) { }
        if (!d.moved) return;
        QD_AT = Date.now();
        if (d.px != null && d.py != null) {
          var cx = CX(); if (cx) cx.q = [d.px, d.py];
          var g = G(); if (g && g.card) { try { if (window.jb375Cards && window.jb375Cards.applyExtrasToTheme) window.jb375Cards.applyExtrasToTheme(g.card); } catch (e1) { } try { if (window.jb375Cards && window.jb375Cards.renderPreview) window.jb375Cards.renderPreview(); } catch (e2) { } }
          hap('tap');
        }
      } catch (e) { }
    }, true);
    document.addEventListener('pointercancel', function () { try { if (QD) { QD.el.classList.remove('v376QrDragging'); QD = null; } } catch (e) { } }, true);
  }

  /* ---------- 빈 곳 탭 → 글씨 쓰기 시트 열기 ---------- */
  function wireEmptyTap() {
    if (window.__v376EmptyTap) return; window.__v376EmptyTap = true;
    document.addEventListener('click', function (ev) {
      try {
        if (Date.now() - QD_AT < 350) return;
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var card = tg.closest('#v374GenPrev .v373Card'); if (!card) return;
        if (tg.closest('[data-v375-blk]')) return;
        if (tg.closest('[data-v376-qr]')) return;
        var r = card.getBoundingClientRect(); if (!r.width || !r.height) return;
        var x = Math.round(((ev.clientX - r.left) / r.width) * 100);
        var y = Math.round(((ev.clientY - r.top) / r.height) * 100);
        ev.preventDefault(); ev.stopPropagation();
        openTextSheet(x, y);
      } catch (e) { }
    }, true);
  }

  /* ---------- 저장 버튼 클릭 가로채기 (v374 saveGen · v375 finishSave 이후 동기화) ---------- */
  function wireSaveClick() {
    if (window.__v376SaveHook) return; window.__v376SaveHook = true;
    /* capture: v374 saveGen(B.save · setMyTheme) 보다 먼저 「생성기 저장 중」 표시 → 레거시 동기화 래퍼가 새 카드를 기존 기본 명함에 덮어쓰지 않게 */
    document.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('#v374GenSave')) { GEN_SAVING = Date.now(); scheduleAfterSave(); }
      } catch (e) { }
    }, true);
  }

  /* =====================================================================
     5. CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v376CardCss')) return;
      var st = document.createElement('style'); st.id = 'v376CardCss';
      st.textContent =
        /* ① 단일 카드 — 고정 v358 캔버스 카드 · 중복 미리보기 숨김 */
        '#v358MyCard{display:none !important}' +
        '#v373MinePrevWrap{display:none !important}' +
        '#v373ThemeChips{display:none !important}' +
        '.v374GenMode #v376MineTools,.v374GenMode #v376MyList{display:none !important}' +
        '.v376TopCard{margin:0 0 6px}' +
        '.v376TopCard .v373Card{max-width:320px;margin:0 auto}' +
        /* 도구 줄 */
        '#v376MineTools{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 6px}' +
        '.v376ToolBtn{flex:1 1 0;min-width:0;min-height:40px;padding:5px 10px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;-webkit-tap-highlight-color:transparent}' +
        '.v376ToolBtn:active{transform:scale(.97)}' +
        '.v376QrToggle.on{border-color:#F59E0B;background:#FFF7DB;color:#92400E}' +
        'html[data-theme="dark"] .v376QrToggle.on{background:#3a2e10;color:#fde68a}' +
        '#v376NewCard{border-color:#2563EB;background:#EFF6FF;color:#1D4ED8}' +
        'html[data-theme="dark"] #v376NewCard{background:#1e3a8a;color:#dbeafe}' +
        '.v376GenCancel{border-color:rgba(239,68,68,.55) !important;color:#EF4444 !important;background:transparent !important}' +
        '.v376GenCancel[hidden]{display:none !important}' +
        '#v376GenQrRow{display:flex;gap:6px}' +
        '#v376GenHint{font-size:11px;font-weight:800;color:var(--sub,#64748b);text-align:center;margin:0 0 2px;word-break:keep-all}' +
        '.v376GenDesign{margin:0}' +
        /* 내 명함 목록 */
        '#v376MyList{margin:2px 0 8px}' +
        '#v376MyList[hidden]{display:none !important}' +
        '.v376mlHead{display:flex;align-items:center;justify-content:space-between;gap:6px;margin:0 2px 5px}' +
        '.v376mlHead b{font-size:12px;font-weight:900;color:var(--ink,#0f172a)}' +
        '.v376mlHead b span{font-weight:800;color:var(--sub,#64748b);font-size:11px}' +
        '.v376mlHead small{font-size:10px;font-weight:800;color:var(--sub,#64748b);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v376mlRow{display:flex;gap:7px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:2px 2px 6px}' +
        '.v376MyItem{flex:0 0 132px;display:flex;flex-direction:column;gap:3px;min-width:0;padding:4px;border-radius:13px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:inherit;font-family:inherit;cursor:pointer;text-align:left;-webkit-tap-highlight-color:transparent}' +
        '.v376MyItem.on{border-color:#F59E0B;box-shadow:0 0 0 2px rgba(245,158,11,.35)}' +
        '.v376MyItem:active{transform:scale(.97)}' +
        '.v376MiniCard{display:block}' +
        '.v376MiniCard .v373Card{aspect-ratio:16/10;border-radius:9px;box-shadow:none}' +
        '.v376MiniCard .v375CardIn{padding:6px 7px !important;gap:1px !important}' +
        '.v376MiniCard .v375Blk{font-size:6.5px !important;line-height:1.2}' +
        '.v376MiniCard .v373CardName{font-size:9.5px !important}' +
        '.v376MiniCard .v376QrBox{display:none !important}' +
        '.v376MyMeta{display:flex;flex-direction:column;gap:1px;min-width:0}' +
        '.v376MyMeta b{font-size:11px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v376MyMeta em{font-style:normal;font-size:9.5px;font-weight:800;color:var(--sub,#64748b);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v376MyMeta i{font-style:normal;align-self:flex-start;margin-top:1px;padding:1px 7px;border-radius:999px;font-size:9.5px;font-weight:900}' +
        '.v376DefBadge{background:#FFD43B;color:#171200;border:1px solid #B58A00}' +
        '.v376SetDef{background:var(--bg,#f1f5f9);color:var(--sub,#475569);border:1px dashed var(--line,#cbd5e1)}' +
        /* 글씨 쓰기 시트 */
        '.v376TxSheet{max-width:390px}' +
        '.v376TxTitle{flex:1;font-size:15px;font-weight:900;margin:0}' +
        '.v376TxInput{width:100%;box-sizing:border-box;min-height:46px;padding:0 12px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:800;margin:6px 0 6px}' +
        'html:not([data-theme="dark"]) .v376TxInput{background:#fff;color:#111318}' +
        '.v376TxHint{margin:0 2px;font-size:10.5px;font-weight:800;color:var(--sub,#64748b)}' +
        'html:not([data-theme="dark"]) .v376TxSheet{background:#fff;color:#111318}' +
        'html:not([data-theme="dark"]) .v376TxSheet .v373Foot button{color:#111318}' +
        'html:not([data-theme="dark"]) .v376TxSheet .v373Foot button.pri{color:#171200}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     6. 레거시 함수 감싸기 · tick
     ===================================================================== */
  function wrapLegacy() {
    try {
      var c = C();
      if (c && !c.__v376wrapped) {
        var origSet = c.setMyTheme;
        if (typeof origSet === 'function') {
          c.setMyTheme = function (th, ind) {
            var r = origSet.apply(this, arguments);
            if (!SYNCING && !inGenSave()) { try { onThemeChanged(r, ind); } catch (e0) { } }
            return r;
          };
        }
        var origPaint = c.paintMinePreview;
        if (typeof origPaint === 'function') {
          c.paintMinePreview = function () {
            var r = origPaint.apply(this, arguments);
            try { paintMineTop(false); } catch (e1) { }
            return r;
          };
        }
        c.__v376wrapped = true;
      }
    } catch (e) { }
    try {
      var b = B();
      if (b && !b.__v376wrapped) {
        var origSave = b.save;
        if (typeof origSave === 'function') {
          b.save = function (card) {
            var r = origSave.apply(this, arguments);
            if (!SYNCING && !inGenSave()) {
              try {
                var arr = loadMy(); var d = defaultEntry(arr);
                if (d && !(d.name === String(r.name || d.name).trim() && d.tagline === String(r.tagline || '').trim())) {
                  /* 프로필 편집 저장 → 기본 명함 프로필·연락처도 동기화 (테마 유지) */
                  d.name = r.name || d.name; d.tagline = r.tagline || ''; d.city = r.city || ''; d.country = r.country || d.country;
                  d.contacts = normContacts(r.contacts);
                  saveMy(arr);
                  paintMineTop(true); paintMyList(true);
                }
              } catch (e2) { }
            }
            return r;
          };
        }
        b.__v376wrapped = true;
      }
    } catch (e3) { }
  }

  var lastTickKey = '';
  function tick() {
    try {
      var pane = el('v363PaneCard'); if (!pane) return;
      if (!pane.offsetParent) return;
      injectCss();
      wrapLegacy();
      try { if (window.jb374Cards && window.jb374Cards.tick) window.jb374Cards.tick(); } catch (eT0) { }
      ensureMineExtras();
      if (genVisible()) {
        ensureGenExtras();
        var g = G();
        if (g && g.card) { try { if (window.jb375Cards && window.jb375Cards.syncPreview) window.jb375Cards.syncPreview(); } catch (e0) { } }
        paintGenExtras();
        var cancel = el('v376GenCancel');
        if (cancel) { var saved = true; try { saved = !!(B() && B().load && String((B().load() || {}).name || '').trim()); } catch (e1) { } cancel.hidden = !(saved && g && g.shown); }
      } else {
        paintMineTop(false);
        paintMyList(false);
      }
      if (window.jb376Themes && window.jb376Themes.decorate) { try { window.jb376Themes.decorate(); } catch (e2) { } }
      paintQrToggles();
    } catch (e) { }
  }

  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    try { wireQrDrag(); } catch (e1) { }
    try { wireEmptyTap(); } catch (e2) { }
    try { wireSaveClick(); } catch (e3) { }
    try { wrapLegacy(); } catch (e4) { }
    try {
      var boot = setInterval(function () { try { if (C() && B() && window.jb374Cards) { wrapLegacy(); clearInterval(boot); } } catch (e) { } }, 120);
    } catch (e5) { }
    try {
      document.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target; if (!tg || !tg.closest) return;
          if (tg.closest('#v363Add,#v363TabCard,#v363TabMine,#v363TabWallet,#v366QrBtn')) { setTimeout(tick, 40); setTimeout(tick, 240); setTimeout(tick, 560); }
        } catch (eC) { }
      }, true);
    } catch (e8) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } tick(); }, 450); } catch (e6) { }
    try { setTimeout(tick, 150); setTimeout(tick, 700); } catch (e7) { }
  }

  window.jb376Card = {
    version: VERSION, T: T, t: t, LS_MYCARDS: LS_MYCARDS,
    loadMy: loadMy, saveMy: saveMy, defaultEntry: defaultEntry, setDefaultMy: setDefaultMy, entryCardData: entryCardData,
    onThemeChanged: onThemeChanged, paintMineTop: paintMineTop, paintMyList: paintMyList,
    openNewCard: openNewCard, closeNewCard: closeNewCard, afterGenSave: afterGenSave, scheduleAfterSave: scheduleAfterSave,
    toggleQr: toggleQr, qrOnNow: qrOnNow, paintQrToggles: paintQrToggles,
    openTextSheet: openTextSheet, closeTextSheet: closeTextSheet, confirmText: confirmText,
    state: function () { return { TXT: TXT }; }, tick: tick, ensureMineExtras: ensureMineExtras
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
