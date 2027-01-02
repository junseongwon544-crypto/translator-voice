/* =====================================================================
   v375 ③ 디지털 명함 생성기 확장 (modules/v375-cards.js · v347-gems v375-loader)
     · 메신저 ID 입력 3종 — KakaoTalk · WeChat · WhatsApp (짧은 키 kk · wc · wa 로 저장/전송)
     · 「기본 정보 저장」 — 이름·한 줄 소개·도시·전화·메신저를 localStorage 에 저장 → 다시 들어오면 자동 채움
     · 명함 내부 장식 아이콘/이모지 제거 (타이포그래피 중심)
     · 글씨 블록 길게 끌기 = 위치 이동 (카드 경계 clamp · theme.pos [x,y]% 로 ≤512B 안에 저장 · 공유/밀기/QR 동일 위치)
     · 글씨 블록 짧게 탭 = 스타일 미니 툴바 (크기 −/＋ 60~220% · 글씨체 6종 · 색상 스와치 10 + 컬러 인풋)
       → 기본값과 다른 항목만 압축 저장 (theme.sty) · 기존 v373/v374 스키마와 하위 호환
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 375;
  var LS_DEFAULTS = 'jb375_card_defaults_v1';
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
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }
  function C() { return window.jb373Card || null; }
  function B() { return window.jb358Card || null; }
  function G() { try { return (window.jb374Cards && window.jb374Cards.state) ? window.jb374Cards.state().gen : null; } catch (e) { return null; } }

  var T = {
    genTitle: { ko: '🪪 디지털 명함 만들기', en: '🪪 Make a digital card', ja: '🪪 デジタル名刺を作る', zh: '🪪 制作数字名片', th: '🪪 สร้างนามบัตรดิจิทัล', vi: '🪪 Tạo danh thiếp số', es: '🪪 Crear tarjeta digital', ru:'🪪 Сделайте цифровую карту' },
    fName: { ko: '이름', en: 'Name', ja: '名前', zh: '姓名', th: 'ชื่อ', vi: 'Tên', es: 'Nombre', ru:'Имя' },
    fTag: { ko: '한 줄 소개', en: 'One-line intro', ja: 'ひとこと紹介', zh: '一句话简介', th: 'แนะนำตัวสั้นๆ', vi: 'Giới thiệu ngắn', es: 'Presentación breve', ru:'Однострочное вступление' },
    fCity: { ko: '도시', en: 'City', ja: '都市', zh: '城市', th: 'เมือง', vi: 'Thành phố', es: 'Ciudad', ru:'Город' },
    fPhone: { ko: '전화번호', en: 'Phone', ja: '電話番号', zh: '电话号码', th: 'เบอร์โทร', vi: 'Điện thoại', es: 'Teléfono', ru:'Телефон' },
    fKk: { ko: 'KakaoTalk ID', en: 'KakaoTalk ID', ja: 'KakaoTalk ID', zh: 'KakaoTalk ID', th: 'KakaoTalk ID', vi: 'KakaoTalk ID', es: 'KakaoTalk ID', ru:'Идентификатор KakaoTalk' },
    fWc: { ko: 'WeChat ID', en: 'WeChat ID', ja: 'WeChat ID', zh: 'WeChat ID', th: 'WeChat ID', vi: 'WeChat ID', es: 'WeChat ID', ru:'Идентификатор WeChat' },
    fWa: { ko: 'WhatsApp 번호', en: 'WhatsApp number', ja: 'WhatsApp 番号', zh: 'WhatsApp 号码', th: 'เบอร์ WhatsApp', vi: 'Số WhatsApp', es: 'Número de WhatsApp', ru:'номер WhatsApp' },
    fMsgHead: { ko: '메신저 ID (선택)', en: 'Messenger IDs (optional)', ja: 'メッセンジャー ID（任意）', zh: '聊天软件 ID（可选）', th: 'ID แอปแชท (ไม่บังคับ)', vi: 'ID ứng dụng nhắn tin (tùy chọn)', es: 'ID de mensajería (opcional)', ru:'Идентификаторы сообщений (необязательно)' },
    memoBtn: { ko: '📌 기본 정보 저장', en: '📌 Save basic info', ja: '📌 基本情報を保存', zh: '📌 保存基本信息', th: '📌 บันทึกข้อมูลพื้นฐาน', vi: '📌 Lưu thông tin cơ bản', es: '📌 Guardar datos básicos', ru:'📌 Сохраните основную информацию' },
    memoSaved: { ko: '기본 정보를 저장했어요 · 다음에 들어오면 자동으로 채워져요', en: 'Basic info saved · it fills in next time', ja: '基本情報を保存しました · 次回は自動で入力されます', zh: '已保存基本信息 · 下次进入会自动填入', th: 'บันทึกข้อมูลพื้นฐานแล้ว · ครั้งหน้าจะกรอกให้อัตโนมัติ', vi: 'Đã lưu thông tin cơ bản · lần sau tự điền sẵn', es: 'Datos básicos guardados · se rellenan la próxima vez', ru:'Основная информация сохранена · она появится в следующий раз' },
    memoNeed: { ko: '이름을 먼저 적어 주세요', en: 'Type a name first', ja: '先に名前を入力してください', zh: '请先填写姓名', th: 'กรอกชื่อก่อน', vi: 'Hãy nhập tên trước', es: 'Escribe primero el nombre', ru:'Сначала введите имя' },
    blockName: { ko: '이름', en: 'Name', ja: '名前', zh: '姓名', th: 'ชื่อ', vi: 'Tên', es: 'Nombre', ru:'Имя' },
    blockSub: { ko: '회사·직함', en: 'Company·title', ja: '会社・役職', zh: '公司·职位', th: 'บริษัท·ตำแหน่ง', vi: 'Công ty·chức danh', es: 'Empresa·cargo', ru:'Компания·название' },
    blockTag: { ko: '한 줄 소개', en: 'One-line intro', ja: 'ひとこと紹介', zh: '一句话简介', th: 'แนะนำตัวสั้นๆ', vi: 'Giới thiệu ngắn', es: 'Presentación breve', ru:'Однострочное вступление' },
    blockCity: { ko: '도시', en: 'City', ja: '都市', zh: '城市', th: 'เมือง', vi: 'Thành phố', es: 'Ciudad', ru:'Город' },
    blockPhone: { ko: '전화번호', en: 'Phone', ja: '電話番号', zh: '电话号码', th: 'เบอร์โทร', vi: 'Điện thoại', es: 'Teléfono', ru:'Телефон' },
    blockEmail: { ko: '이메일', en: 'Email', ja: 'メール', zh: '邮箱', th: 'อีเมล', vi: 'Email', es: 'Correo', ru:'Электронная почта' },
    blockHandle: { ko: '아이디', en: 'Handle', ja: 'ID', zh: '账号', th: 'ไอดี', vi: 'Tài khoản', es: 'Usuario', ru:'Ручка' },
    blockKk: { ko: 'KakaoTalk', en: 'KakaoTalk', ja: 'KakaoTalk', zh: 'KakaoTalk', th: 'KakaoTalk', vi: 'KakaoTalk', es: 'KakaoTalk', ru:'КакаоTalk' },
    blockWc: { ko: 'WeChat', en: 'WeChat', ja: 'WeChat', zh: 'WeChat', th: 'WeChat', vi: 'WeChat', es: 'WeChat', ru:'Вичат' },
    blockWa: { ko: 'WhatsApp', en: 'WhatsApp', ja: 'WhatsApp', zh: 'WhatsApp', th: 'WhatsApp', vi: 'WhatsApp', es: 'WhatsApp', ru:'WhatsApp' },
    blockOther: { ko: '기타', en: 'Other', ja: 'その他', zh: '其他', th: 'อื่นๆ', vi: 'Khác', es: 'Otro', ru:'Другой' },
    blockFree: { ko: '자유 글씨', en: 'Free text', ja: '自由テキスト', zh: '自由文字', th: 'ข้อความอิสระ', vi: 'Chữ tự do', es: 'Texto libre', ru:'Произвольный текст' },
    tbDelete: { ko: '🗑 삭제', en: '🗑 Delete', ja: '🗑 削除', zh: '🗑 删除', th: '🗑 ลบ', vi: '🗑 Xóa', es: '🗑 Eliminar', ru:'🗑 Удалить' },
    barHint: { ko: '글씨를 탭하면 스타일 · 길게 끌면 위치 이동', en: 'Tap text for style · drag to move', ja: '文字をタップでスタイル · 長押しドラッグで移動', zh: '点按文字改样式 · 拖动可移动位置', th: 'แตะข้อความเพื่อจัดสไตล์ · ลากเพื่อย้ายตำแหน่ง', vi: 'Chạm chữ để chỉnh kiểu · kéo để di chuyển', es: 'Toca el texto para estilo · arrastra para mover', ru:'Коснитесь текста, чтобы добавить стиль · перетащите, чтобы переместить' },
    tbSize: { ko: '글씨 크기', en: 'Font size', ja: '文字サイズ', zh: '字号', th: 'ขนาดตัวอักษร', vi: 'Cỡ chữ', es: 'Tamaño', ru:'Размер шрифта' },
    tbFont: { ko: '글씨체', en: 'Font', ja: 'フォント', zh: '字体', th: 'ฟอนต์', vi: 'Phông chữ', es: 'Fuente', ru:'Шрифт' },
    tbColor: { ko: '글씨 색상', en: 'Color', ja: '文字色', zh: '文字颜色', th: 'สีตัวอักษร', vi: 'Màu chữ', es: 'Color', ru:'Цвет' },
    tbReset: { ko: '↺ 이 항목 초기화', en: '↺ Reset this block', ja: '↺ この項目を初期化', zh: '↺ 重置此块', th: '↺ รีเซ็ตส่วนนี้', vi: '↺ Đặt lại mục này', es: '↺ Restablecer este bloque', ru:'↺ Сбросить этот блок' },
    tbDone: { ko: '완료', en: 'Done', ja: '完了', zh: '完成', th: 'เสร็จ', vi: 'Xong', es: 'Listo', ru:'Сделанный' },
    fD: { ko: '기본', en: 'Default', ja: '基本', zh: '默认', th: 'ค่าเริ่มต้น', vi: 'Mặc định', es: 'Predeterminada', ru:'По умолчанию' },
    fS: { ko: '세리프', en: 'Serif', ja: 'セリフ', zh: '衬线', th: 'เซริฟ', vi: 'Chân', es: 'Serif', ru:'с засечками' },
    fG: { ko: '고딕', en: 'Gothic', ja: 'ゴシック', zh: '黑体', th: 'โกธิค', vi: 'Gothic', es: 'Gótica', ru:'Готика' },
    fR: { ko: '둥근', en: 'Round', ja: '丸', zh: '圆体', th: 'มน', vi: 'Tròn', es: 'Redonda', ru:'Круглый' },
    fH: { ko: '손글씨', en: 'Hand', ja: '手書き', zh: '手写', th: 'ลายมือ', vi: 'Viết tay', es: 'Manuscrita', ru:'Рука' },
    fM: { ko: '모노', en: 'Mono', ja: '等幅', zh: '等宽', th: 'โมโน', vi: 'Mono', es: 'Mono', ru:'Мононуклеоз' },
    copied: { ko: '복사했어요', en: 'Copied', ja: 'コピーしました', zh: '已复制', th: 'คัดลอกแล้ว', vi: 'Đã sao chép', es: 'Copiado', ru:'Скопировано' },
    copyFail: { ko: '복사하지 못했어요', en: 'Could not copy', ja: 'コピーできませんでした', zh: '复制失败', th: 'คัดลอกไม่ได้', vi: 'Không sao chép được', es: 'No se pudo copiar', ru:'Не удалось скопировать' }
  };
  function t(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }

  var BLK_NAME = { n: 'blockName', s: 'blockSub', t: 'blockTag', c: 'blockCity', ph: 'blockPhone', em: 'blockEmail', ha: 'blockHandle', kk: 'blockKk', wc: 'blockWc', wa: 'blockWa', ln: 'blockOther', zl: 'blockOther', wb: 'blockOther' };
  var SWATCH = ['#FFFFFF', '#111827', '#FFC62E', '#F59E0B', '#EF4444', '#EC4899', '#8B5CF6', '#3B82F6', '#10B981', '#14B8A6'];
  var FONT_CHIPS = [['d', 'fD'], ['s', 'fS'], ['g', 'fG'], ['r', 'fR'], ['h', 'fH'], ['m', 'fM']];

  /* ---------- 입력값 / 기본 정보 저장 ---------- */
  function readInputs() {
    function v(id) { var n = el(id); return n ? String(n.value || '').trim() : ''; }
    return { name: v('v374GenName'), tagline: v('v374GenTag'), city: v('v374GenCity'), phone: v('v374GenPhone'), kk: v('v375GenKk'), wc: v('v375GenWc'), wa: v('v375GenWa') };
  }
  function defaultsLoad() { var d = lsJson(LS_DEFAULTS, null); return (d && typeof d === 'object') ? d : null; }
  function saveDefaults() {
    var i = readInputs();
    if (!i.name) { toast(t('memoNeed')); try { el('v374GenName').focus(); } catch (e0) { } return false; }
    lsSet(LS_DEFAULTS, JSON.stringify({ name: i.name, tagline: i.tagline, city: i.city, phone: i.phone, kk: i.kk, wc: i.wc, wa: i.wa }));
    toast(t('memoSaved')); hap('tap');
    return true;
  }
  function prefillDefaults(force) {
    var d = defaultsLoad(); if (!d) return false;
    var map = { v374GenName: d.name, v374GenTag: d.tagline, v374GenCity: d.city, v374GenPhone: d.phone, v375GenKk: d.kk, v375GenWc: d.wc, v375GenWa: d.wa };
    for (var id in map) {
      if (!Object.prototype.hasOwnProperty.call(map, id)) continue;
      var n = el(id); if (!n) continue;
      if (force || !String(n.value || '').trim()) { if (map[id] != null && map[id] !== '') n.value = String(map[id]); }
    }
    return true;
  }

  /* ---------- 생성기 폼 확장 ---------- */
  function ensureGenExtra() {
    try {
      var box = el('v374GenBox'); if (!box) return false;
      if (!el('v375GenMsgRow')) {
        var head = document.createElement('div'); head.id = 'v375GenMsgRow'; head.className = 'v375gmHead';
        head.innerHTML = '<div class="v375gmTitle">' + esc(t('fMsgHead')) + '</div>' +
          '<div class="v375gmGrid">' +
          '<div class="v374gf"><label for="v375GenKk">' + esc(t('fKk')) + '</label><input id="v375GenKk" type="text" maxlength="40" autocomplete="off" placeholder="kakao ID"></div>' +
          '<div class="v374gf"><label for="v375GenWc">' + esc(t('fWc')) + '</label><input id="v375GenWc" type="text" maxlength="40" autocomplete="off" placeholder="wechat ID"></div>' +
          '<div class="v374gf"><label for="v375GenWa">' + esc(t('fWa')) + '</label><input id="v375GenWa" type="tel" maxlength="40" autocomplete="off" placeholder="+66 89 111 2222"></div>' +
          '</div>';
        var phone = el('v374GenPhone');
        var phoneField = phone ? (phone.closest ? phone.closest('.v374gf') : phone.parentNode) : null;
        if (phoneField && phoneField.parentNode === box) box.insertBefore(head, phoneField.nextSibling);
        else box.insertBefore(head, el('v374GenBtn') || box.firstChild);
      }
      if (!el('v375GenMemo')) {
        var memo = document.createElement('button'); memo.type = 'button'; memo.id = 'v375GenMemo';
        memo.textContent = t('memoBtn');
        var genBtn = el('v374GenBtn');
        if (genBtn && genBtn.parentNode === box) box.insertBefore(memo, genBtn); else box.appendChild(memo);
      }
      if (!el('v375GenHint')) {
        var hint = document.createElement('p'); hint.id = 'v375GenHint'; hint.textContent = t('barHint');
        var rv = el('v374GenReveal');
        if (rv && rv.parentNode === box) box.insertBefore(hint, rv); else box.appendChild(hint);
      }
      try { prefillDefaults(false); } catch (eP) { }
      return true;
    } catch (e) { return false; }
  }

  /* ---------- 현재 카드 상태 (블록 위치·스타일 · v376 자유 글씨 blocks · 미니 QR qr/q) ---------- */
  var CX = { ref: null, pos: {}, sty: {}, blocks: [], qr: 0, q: null, sel: '' };
  function freeIdx(id){ var m = /^f(\d+)$/.exec(String(id || '')); if(!m) return -1; var i = Number(m[1]); return (i >= 0 && i < CX.blocks.length) ? i : -1; }
  function newCardCheck(g) {
    if (!g) return;
    if (CX.ref !== g) {
      CX.ref = g; CX.sel = '';
      var th = null; try { th = C().sanitize(g.theme); } catch (e0) { }
      CX.pos = (th && th.pos) ? JSON.parse(JSON.stringify(th.pos)) : {};
      CX.sty = (th && th.sty) ? JSON.parse(JSON.stringify(th.sty)) : {};
      CX.blocks = (th && th.blocks) ? JSON.parse(JSON.stringify(th.blocks)) : [];
      /* v387 58-6: 미니 QR 는 토글 없이 항상 ON 고정 */
      CX.qr = 1;
      CX.q = (th && th.q && th.q.length === 2) ? th.q.slice() : [85, 76];
    }
  }
  function applyExtrasToTheme(g) {
    try {
      if (!g) return false;
      var th = C().sanitize(g.theme);
      if (Object.keys(CX.pos).length) th.pos = JSON.parse(JSON.stringify(CX.pos)); else delete th.pos;
      if (Object.keys(CX.sty).length) th.sty = JSON.parse(JSON.stringify(CX.sty)); else delete th.sty;
      if (CX.blocks && CX.blocks.length) th.blocks = JSON.parse(JSON.stringify(CX.blocks)); else delete th.blocks;
      /* v387 58-6: 미니 QR 항상 ON 고정 */
      th.qr = 1; th.q = (CX.q && CX.q.length === 2) ? CX.q.slice() : [85, 76];
      g.theme = C().sanitize(th);
      return true;
    } catch (e) { return false; }
  }
  function cardData(g) {
    var inp = readInputs();
    var contacts = [];
    if (inp.phone) contacts.push({ type: 'phone', value: inp.phone });
    if (inp.kk) contacts.push({ type: 'kk', value: inp.kk });
    if (inp.wc) contacts.push({ type: 'wc', value: inp.wc });
    if (inp.wa) contacts.push({ type: 'wa', value: inp.wa });
    return { name: inp.name || 'MY CARD', tagline: inp.tagline, city: inp.city, contacts: contacts, theme: g.theme };
  }
  function renderPreview() {
    var G0 = G(); var g = G0 && G0.card; if (!g) return false;
    newCardCheck(g);
    applyExtrasToTheme(g);
    var host = el('v374GenPrev'); if (!host) return false;
    try { host.innerHTML = C().cardHtml(cardData(g), { attr: ' data-v374-genprev="1"' }); } catch (e0) { return false; }
    try { host.setAttribute('data-v375-rendered', '1'); } catch (e1) { }
    return true;
  }

  /* ---------- 블록 드래그 이동 + 탭 스타일 툴바 ---------- */
  var DRAG = null;
  function blkEl(tg) { try { return tg && tg.closest ? tg.closest('#v374GenPrev [data-v375-blk]') : null; } catch (e) { return null; } }
  function wirePreviewPointer() {
    if (window.__v375CardDrag) return; window.__v375CardDrag = true;
    document.addEventListener('pointerdown', function (ev) {
      try {
        var bl = blkEl(ev.target); if (!bl) return;
        if (!ev.isPrimary && ev.pointerType !== 'touch') return;
        var card = bl.closest('.v373Card'); if (!card) return;
        var r = card.getBoundingClientRect(); if (!r.width || !r.height) return;
        DRAG = { bl: bl, card: card, id: bl.getAttribute('data-v375-blk'), x0: ev.clientX, y0: ev.clientY, moved: false, rect: r, pid: ev.pointerId };
        try { bl.setPointerCapture && ev.pointerId != null && bl.setPointerCapture(ev.pointerId); } catch (e0) { }
      } catch (e) { DRAG = null; }
    }, true);
    document.addEventListener('pointermove', function (ev) {
      try {
        if (!DRAG) return;
        var dx = ev.clientX - DRAG.x0, dy = ev.clientY - DRAG.y0;
        if (!DRAG.moved && (dx * dx + dy * dy) < 36) return;
        if (!DRAG.moved) { DRAG.moved = true; DRAG.bl.classList.add('v375Pos', 'v375Dragging'); try { DRAG.bl.setPointerCapture && ev.pointerId != null && DRAG.bl.setPointerCapture(ev.pointerId); } catch (e0) { } }
        var r = DRAG.rect;
        var px = Math.max(4, Math.min(96, ((ev.clientX - r.left) / r.width) * 100));
        var py = Math.max(4, Math.min(96, ((ev.clientY - r.top) / r.height) * 100));
        DRAG.bl.style.position = 'absolute'; DRAG.bl.style.left = px.toFixed(1) + '%'; DRAG.bl.style.top = py.toFixed(1) + '%'; var ftx = (freeIdx(DRAG.id) >= 0) ? (px <= 22 ? '0%' : (px >= 78 ? '-100%' : '-50%')) : '-50%'; DRAG.bl.style.transform = 'translate(' + ftx + ',-50%)'; DRAG.bl.style.whiteSpace = 'nowrap';
        DRAG.px = Math.round(px); DRAG.py = Math.round(py);
        try { ev.preventDefault(); } catch (e1) { }
      } catch (e) { }
    }, true);
    document.addEventListener('pointerup', function (ev) {
      try {
        if (!DRAG) return;
        var d = DRAG; DRAG = null;
        try { d.bl.classList.remove('v375Dragging'); } catch (e0) { }
        if (!d.moved) { openBlockBar(d.id); return; }
        if (d.px != null && d.py != null) {
          var fi = freeIdx(d.id);
          if (fi >= 0) { CX.blocks[fi].x = d.px; CX.blocks[fi].y = d.py; }
          else { CX.pos[d.id] = [d.px, d.py]; }
          CX.sel = d.id; renderPreview(); hap('tap');
        }
      } catch (e) { }
    }, true);
    document.addEventListener('pointercancel', function () { try { if (DRAG) { DRAG.bl.classList.remove('v375Dragging'); DRAG = null; } } catch (e) { } }, true);
  }

  function ensureBar() {
    try {
      var m = el('v375BlkBar');
      if (!m) {
        m = document.createElement('div'); m.id = 'v375BlkBar'; m.hidden = true;
        m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'false');
        m.innerHTML = '<div class="v375bbCard"><div class="v375bbHead"><b id="v375BbTitle"></b><button type="button" class="v375bbX" id="v375BbX" aria-label="' + esc(t('tbDone')) + '">✕</button></div>' +
          '<div class="v375bbRow"><span class="v375bbLab">' + esc(t('tbSize')) + '</span><div class="v375bbSeg"><button type="button" data-v375-sz="-10">−</button><b id="v375BbSz">100%</b><button type="button" data-v375-sz="10">＋</button></div></div>' +
          '<div class="v375bbRow v375bbCol"><span class="v375bbLab">' + esc(t('tbFont')) + '</span><div class="v375bbChips" id="v375BbFonts">' + FONT_CHIPS.map(function (f) { return '<button type="button" data-v375-font="' + f[0] + '">' + esc(t(f[1])) + '</button>'; }).join('') + '</div></div>' +
          '<div class="v375bbRow v375bbCol"><span class="v375bbLab">' + esc(t('tbColor')) + '</span><div class="v375bbChips" id="v375BbColors">' + SWATCH.map(function (c) { return '<button type="button" class="v375bbSw" data-v375-color="' + c + '" style="background:' + c + '" aria-label="' + c + '"></button>'; }).join('') +
          '<input type="color" id="v375BbColor" aria-label="' + esc(t('tbColor')) + '"></div></div>' +
          '<div class="v375bbFoot"><button type="button" class="v375bbDel" id="v375BbDel" hidden>' + esc(t('tbDelete')) + '</button><button type="button" class="v375bbReset" id="v375BbReset">' + esc(t('tbReset')) + '</button><button type="button" class="v375bbDone" id="v375BbDone">' + esc(t('tbDone')) + '</button></div></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) {
          try {
            var tg = ev.target; if (!tg || !tg.closest) return;
            if (tg === m) { closeBlockBar(); return; }
            if (tg.closest('#v375BbX') || tg.closest('#v375BbDone')) { ev.preventDefault(); closeBlockBar(); return; }
            if (tg.closest('#v375BbDel')) { ev.preventDefault(); deleteFreeBlock(CX.sel); return; }
            var szb = tg.closest('[data-v375-sz]');
            if (szb) { ev.preventDefault(); stepBlockSize(Number(szb.getAttribute('data-v375-sz')) || 0); return; }
            var fb = tg.closest('[data-v375-font]');
            if (fb) { ev.preventDefault(); setBlockStyle('f', fb.getAttribute('data-v375-font')); return; }
            var cb = tg.closest('[data-v375-color]');
            if (cb) { ev.preventDefault(); setBlockStyle('c', cb.getAttribute('data-v375-color')); return; }
            if (tg.closest('#v375BbReset')) { ev.preventDefault(); if (CX.sel) { var rfi = freeIdx(CX.sel); if (rfi >= 0) { delete CX.blocks[rfi].sz; delete CX.blocks[rfi].f; delete CX.blocks[rfi].c; renderPreview(); paintBar(); hap('tap'); } else { delete CX.sty[CX.sel]; renderPreview(); paintBar(); hap('tap'); } } return; }
          } catch (e) { }
        });
        var ci = el('v375BbColor');
        if (ci) ci.addEventListener('input', function () { try { setBlockStyle('c', String(this.value || '').toLowerCase(), true); } catch (e) { } });
      }
      return m;
    } catch (e) { return null; }
  }
  function curStyle(id) { var fi = freeIdx(id); if (fi >= 0) { var bl = CX.blocks[fi] || {}; var o = {}; if (bl.sz) o.s = bl.sz; if (bl.f) o.f = bl.f; if (bl.c) o.c = bl.c; return o; } return (CX.sty[id] && typeof CX.sty[id] === 'object') ? CX.sty[id] : {}; }
  function deleteFreeBlock(id) {
    var fi = freeIdx(id); if (fi < 0) return false;
    CX.blocks.splice(fi, 1);
    closeBlockBar(); renderPreview(); hap('tap');
    return true;
  }
  function setBlockStyle(key, val, quiet) {
    var id = CX.sel; if (!id) return false;
    var fi = freeIdx(id);
    if (fi >= 0) {
      var bl = CX.blocks[fi]; if (!bl) return false;
      if (key === 's') { var nf = Math.max(60, Math.min(220, Math.round(Number(val) || 100))); bl.sz = nf; }
      else if (key === 'f') { if (!val || val === 'd') delete bl.f; else bl.f = String(val); }
      else if (key === 'c') { var cf = String(val || '').toLowerCase(); if (!/^#[0-9a-f]{6}$/.test(cf)) delete bl.c; else bl.c = cf; }
      renderPreview(); paintBar();
      if (!quiet) hap('tap');
      return true;
    }
    var s = curStyle(id);
    var base = null; try { var g = G().card; base = C().sanitize(g && g.theme).textColor || ''; } catch (e0) { }
    if (key === 's') { var n = Math.max(60, Math.min(220, Math.round(Number(val) || 100))); if (n === 100) delete s.s; else s.s = n; }
    else if (key === 'f') { if (!val || val === 'd') delete s.f; else s.f = String(val); }
    else if (key === 'c') { var c = String(val || '').toLowerCase(); if (!/^#[0-9a-f]{6}$/.test(c) || c === String(base || '').toLowerCase()) delete s.c; else s.c = c; }
    if (Object.keys(s).length) CX.sty[id] = s; else delete CX.sty[id];
    renderPreview(); paintBar();
    if (!quiet) hap('tap');
    return true;
  }
  function stepBlockSize(d) {
    if (!CX.sel) return false;
    var cur = Number(curStyle(CX.sel).s) || 100;
    return setBlockStyle('s', Math.max(60, Math.min(220, cur + d)));
  }
  function paintBar() {
    try {
      var m = el('v375BlkBar'); if (!m || m.hidden) return;
      var id = CX.sel; var s = curStyle(id);
      var tt = el('v375BbTitle'); var tfi = freeIdx(id); if (tt) tt.textContent = (tfi >= 0) ? t('blockFree') : t(BLK_NAME[id] || 'blockOther');
      var dl = el('v375BbDel'); if (dl) dl.hidden = !(tfi >= 0);
      var sz = el('v375BbSz'); if (sz) sz.textContent = (Number(s.s) || 100) + '%';
      qsa('[data-v375-font]', m).forEach(function (b) { var f = b.getAttribute('data-v375-font'); var on = (f === 'd') ? (!s.f || s.f === 'd') : (s.f === f); b.classList.toggle('on', on); });
      var curC = s.c ? String(s.c).toLowerCase() : '';
      qsa('[data-v375-color]', m).forEach(function (b) { var c = String(b.getAttribute('data-v375-color')).toLowerCase(); b.classList.toggle('on', !!curC && c === curC); });
      var ci = el('v375BbColor'); if (ci) ci.value = /^#[0-9a-f]{6}$/.test(curC) ? curC : '#ffffff';
    } catch (e) { }
  }
  function openBlockBar(id) {
    if (!id) return false;
    CX.sel = id;
    var m = ensureBar(); if (!m) return false;
    m.hidden = false; paintBar(); hap('tap');
    return true;
  }
  function closeBlockBar() { try { var m = el('v375BlkBar'); if (m) m.hidden = true; CX.sel = ''; } catch (e) { } }

  /* ---------- 저장 시 메신저 ID 를 명함 연락처(kk·wc·wa)로 ---------- */
  var pendingSave = false;
  function onGenBoxClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v375GenMemo')) { ev.preventDefault(); saveDefaults(); return; }
      if (tg.closest('#v374GenBtn') || tg.closest('#v374GenReroll')) {
        /* 새 명함 = 블록 위치·스타일 새로 시작 */
        CX.ref = null; setTimeout(function () { try { var g = G() && G().card; if (g) { CX.ref = g; CX.pos = {}; CX.sty = {}; CX.sel = ''; renderPreview(); } } catch (e0) { } }, 0);
        return;
      }
      if (tg.closest('#v374GenSave')) { pendingSave = true; setTimeout(finishSave, 0); setTimeout(finishSave, 120); }
    } catch (e) { }
  }
  function finishSave() {
    try {
      if (!pendingSave) return;
      pendingSave = false;
      var inp = readInputs();
      var b = B();
      if (b && typeof b.load === 'function' && typeof b.save === 'function') {
        var c = b.load() || {};
        c.contacts = c.contacts || {};
        c.contacts.kk = { on: !!inp.kk, id: inp.kk || '' };
        c.contacts.wc = { on: !!inp.wc, id: inp.wc || '' };
        c.contacts.wa = { on: !!inp.wa, id: inp.wa || '' };
        if (inp.phone) c.contacts.phone = { on: true, id: inp.phone.slice(0, 48) };
        b.save(c);
      }
      var G0 = G(); if (G0 && G0.card) applyExtrasToTheme(G0.card);
      try { if (C() && C().paintMinePreview) C().paintMinePreview(); } catch (e1) { }
    } catch (e) { }
  }

  /* ---------- 저장된 명함(지갑·내 명함·밀기)에서 메신저 블록 탭 → 복사 ---------- */
  function copyText(s) {
    s = String(s || '').trim(); if (!s) return false;
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(s).then(function () { toast(t('copied')); }, function () { fallbackCopy(s); }); return true; } } catch (e0) { }
    return fallbackCopy(s);
  }
  function fallbackCopy(s) {
    try {
      var ta = document.createElement('textarea'); ta.value = s; ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
      (document.body || document.documentElement).appendChild(ta); ta.focus(); ta.select();
      var ok = false; try { ok = document.execCommand('copy'); } catch (e0) { ok = false; }
      if (ta.parentNode) ta.parentNode.removeChild(ta);
      toast(ok ? t('copied') : t('copyFail')); hap('tap');
      return ok;
    } catch (e) { return false; }
  }
  function wireSavedBlockTap() {
    if (window.__v375CardCopy) return; window.__v375CardCopy = true;
    document.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var bl = tg.closest('.v373Card [data-v375-blk]'); if (!bl) return;
        if (bl.closest('#v374GenPrev')) return;   /* 생성기 미리보기는 스타일 툴바 */
        var id = bl.getAttribute('data-v375-blk');
        if (id !== 'kk' && id !== 'wc' && id !== 'wa') return;
        var tx = String(bl.textContent || '').replace(/^(KakaoTalk|WeChat|WhatsApp)\s*/i, '').trim();
        if (!tx) return;
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        copyText(tx);
      } catch (e) { }
    }, true);
  }

  /* ---------- CSS ---------- */
  function injectCss() {
    try {
      if (el('v375CardCss')) return;
      var st = document.createElement('style'); st.id = 'v375CardCss';
      st.textContent =
        /* v375 블록형 명함 (아이콘 없음) */
        '.v373Card .v375CardIn{position:relative;z-index:1;flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:3px;padding:14px 16px}' +
        '.v373Card.v373lay-center .v375CardIn{align-items:center;text-align:center}' +
        '.v373Card.v373lay-left .v375CardIn{align-items:flex-start;text-align:left}' +
        '.v373Card.v373lay-banner .v375CardIn{align-items:flex-start;text-align:left;padding-top:24px}' +
        '.v373Card.v373lay-minimal .v375CardIn{align-items:flex-start;text-align:left;padding:12px 14px}' +
        '.v373Card .v375Blk{display:block;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.25}' +
        '.v373Card .v375Blk.v375Pos{overflow:visible;text-overflow:clip;z-index:2}' +
        '.v373Card .v375CardCity{font-size:10.5px;font-weight:700;opacity:.86}' +
        '.v373Card .v375CardCon{font-size:11px;font-weight:700;opacity:.95}' +
        '.v373Card.v373lay-center .v375CardCon{text-align:center}' +
        '.v373Card .v375Blk.v375Dragging{outline:1.5px dashed rgba(255,255,255,.55);outline-offset:2px;border-radius:4px}' +
        '#v374GenPrev .v373Card [data-v375-blk]{cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none}' +
        /* 생성기 폼 — 메신저 ID 3종 + 기본 정보 저장 */
        '#v375GenMsgRow{display:flex;flex-direction:column;gap:4px}' +
        '#v375GenMsgRow .v375gmTitle{font-size:11.5px;font-weight:900;color:var(--sub,#64748b)}' +
        '#v375GenMsgRow .v375gmGrid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px}' +
        '@media (max-width:380px){#v375GenMsgRow .v375gmGrid{grid-template-columns:1fr 1fr}}' +
        '#v375GenMsgRow input{width:100%;box-sizing:border-box;min-height:42px;padding:0 10px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12.5px;font-weight:800}' +
        '#v375GenMemo{min-height:42px;border-radius:13px;border:1.5px solid #2563EB;background:#EFF6FF;color:#1D4ED8;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] #v375GenMemo{background:#1e3a8a;color:#dbeafe}' +
        '#v375GenMemo:active{transform:scale(.97)}' +
        '#v375GenHint{font-size:11px;font-weight:800;color:var(--sub,#64748b);text-align:center;margin:0 0 2px;word-break:keep-all}' +
        /* 스타일 미니 툴바 */
        '#v375BlkBar{position:fixed;left:0;right:0;bottom:0;z-index:180000;display:flex;justify-content:center;padding:0 10px calc(10px + env(safe-area-inset-bottom,0px));pointer-events:none}' +
        '#v375BlkBar[hidden]{display:none !important}' +
        '#v375BlkBar .v375bbCard{pointer-events:auto;width:min(460px,100%);background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);border-radius:18px;box-shadow:0 14px 40px rgba(0,0,0,.3);padding:12px 12px 10px;display:flex;flex-direction:column;gap:8px;font-family:inherit}' +
        '#v375BlkBar .v375bbHead{display:flex;align-items:center;justify-content:space-between}' +
        '#v375BlkBar .v375bbHead b{font-size:14.5px;font-weight:900}' +
        '#v375BlkBar .v375bbX{width:34px;height:34px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '#v375BlkBar .v375bbRow{display:flex;align-items:center;gap:8px}' +
        '#v375BlkBar .v375bbRow.v375bbCol{flex-direction:column;align-items:stretch;gap:4px}' +
        '#v375BlkBar .v375bbLab{font-size:11.5px;font-weight:900;color:var(--sub,#64748b);flex:none}' +
        '#v375BlkBar .v375bbSeg{display:flex;align-items:center;gap:6px;margin-left:auto}' +
        '#v375BlkBar .v375bbSeg button{width:38px;height:36px;border-radius:11px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-size:17px;font-weight:900;cursor:pointer}' +
        '#v375BlkBar .v375bbSeg b{min-width:56px;text-align:center;font-size:13.5px;font-weight:900}' +
        '#v375BlkBar .v375bbChips{display:flex;flex-wrap:wrap;gap:6px;align-items:center}' +
        '#v375BlkBar .v375bbChips button{min-height:34px;padding:3px 11px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '#v375BlkBar .v375bbChips button.on{border-color:#F59E0B;background:#FFF7DB;color:#92400e}' +
        '#v375BlkBar .v375bbChips .v375bbSw{width:30px;min-width:30px;height:30px;min-height:30px;padding:0;border-radius:999px;border:1.5px solid rgba(15,23,42,.25)}' +
        '#v375BlkBar .v375bbChips .v375bbSw.on{box-shadow:0 0 0 2px var(--card,#fff),0 0 0 4px #F59E0B}' +
        '#v375BlkBar input[type="color"]{width:38px;height:30px;padding:0;border:1.5px solid var(--line,#cbd5e1);border-radius:8px;background:transparent}' +
        '#v375BlkBar .v375bbFoot{display:flex;gap:8px}' +
        '#v375BlkBar .v375bbFoot button{flex:1 1 0;min-height:42px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '#v375BlkBar .v375bbDone{border-color:#C2410C;background:linear-gradient(135deg,#FF9A3D,#F97316);color:#fff}' +
        '#v375BlkBar .v375bbDel{flex:0 0 auto !important;padding:0 12px;border-color:rgba(239,68,68,.6) !important;background:transparent !important;color:#EF4444 !important}' +
        '#v375BlkBar .v375bbDel[hidden]{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ---------- tick · init ---------- */
  function syncPreview() {
    try {
      var box = el('v374GenBox'); if (!box || box.hidden) return;
      ensureGenExtra();
      var g = G() && G().card; if (!g) return;
      if (CX.ref !== g) { renderPreview(); return; }
      /* 이름/소개/도시/전화/메신저 입력이 바뀌면 미리보기 갱신 (입력 디바운스) */
      var host = el('v374GenPrev'); if (!host) return;
      var inp = readInputs();
      var sig = [inp.name, inp.tagline, inp.city, inp.phone, inp.kk, inp.wc, inp.wa, JSON.stringify(CX.pos), JSON.stringify(CX.sty), JSON.stringify(CX.blocks), CX.qr, JSON.stringify(CX.q), String(g.theme && g.theme.name), String(g.theme && g.theme.pattern), String(g.theme && g.theme.accent)].join('|');
      if (host.getAttribute('data-v375-sig') !== sig) { host.setAttribute('data-v375-sig', sig); renderPreview(); }
    } catch (e) { }
  }
  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    try { wirePreviewPointer(); } catch (e1) { }
    try { wireSavedBlockTap(); } catch (e2) { }
    try {
      document.addEventListener('click', function (ev) { try { var box = el('v374GenBox'); if (box && ev && ev.target && box.contains(ev.target)) onGenBoxClick(ev); } catch (e0) { } }, false);
    } catch (e3) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } syncPreview(); }, 350); } catch (e4) { }
    try { syncPreview(); } catch (e5) { }
  }
  window.jb375Cards = {
    version: VERSION, T: T, t: t,
    readInputs: readInputs, saveDefaults: saveDefaults, prefillDefaults: prefillDefaults, defaults: defaultsLoad,
    renderPreview: renderPreview, state: function () { return CX; }, freeIdx: freeIdx, deleteFreeBlock: deleteFreeBlock,
    openBlockBar: openBlockBar, closeBlockBar: closeBlockBar, setBlockStyle: setBlockStyle, stepBlockSize: stepBlockSize,
    applyExtrasToTheme: applyExtrasToTheme, copyText: copyText, syncPreview: syncPreview, ensureGenExtra: ensureGenExtra,
    LS_DEFAULTS: LS_DEFAULTS
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
