/* =====================================================================
   v374 🪪 디지털 명함 — 생성 우선(제너레이터) · 명함 지갑 검색/분류/정렬 · 원탭 전화 · 휴대폰 연락처 저장
     · 미저장(신규)일 때: 입력(이름·한 줄 소개·도시·전화번호) + 스타일 1줄 칩(🎲 랜덤 기본 · 럭셔리 · 미니멀 · 내추럴 · 네온) + [✨ 명함 생성]
       → 누르면 0원 클라이언트 생성기가 그라데이션·패턴(하이브·웨이브·기하·미니멀)·강조색·폰트·QR 위치 조합 → 짠! 등장(스파클)
       → [🔄 다른 디자인] 무한 리롤 · [💾 저장](12키 JSON ≤512B)
     · 지갑: 검색창 · 필터 칩(전체 · ⭐ 즐겨찾기 · 도시별 · 업종별) · 정렬(최신순/이름순) · 행마다 원탭 📞 · ⭐
     · 저장 직후 전화번호 있으면 “휴대폰 연락처에도 저장할까요?” [취소]/[확인] → AndroidBridge.saveContact(FN·ORG·TEL·메모) / vCard 폴백
     · window.jb374Cards = { version, generate, roll, save, filterWallet, promptContactSave, saveContactToPhone }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb374Cards) return;
  var VERSION = 374;
  var T = {
    genTitle: { ko: '✨ 명함 만들기', en: '✨ Make a card', ja: '✨ 名刺を作る', zh: '✨ 制作名片', th: '✨ สร้างนามบัตร', vi: '✨ Tạo danh thiếp', es: '✨ Crear tarjeta', ru:'✨ Сделать открытку' },
    fName: { ko: '이름', en: 'Name', ja: '名前', zh: '姓名', th: 'ชื่อ', vi: 'Tên', es: 'Nombre', ru:'Имя' },
    fTag: { ko: '한 줄 소개', en: 'One-line intro', ja: 'ひとこと紹介', zh: '一句话介绍', th: 'แนะนำสั้น ๆ', vi: 'Giới thiệu ngắn', es: 'Presentación breve', ru:'Однострочное вступление' },
    fCity: { ko: '도시', en: 'City', ja: '都市', zh: '城市', th: 'เมือง', vi: 'Thành phố', es: 'Ciudad', ru:'Город' },
    fPhone: { ko: '전화번호 (선택)', en: 'Phone (optional)', ja: '電話番号（任意）', zh: '电话号码（可选）', th: 'เบอร์โทร (ไม่บังคับ)', vi: 'Điện thoại (tùy chọn)', es: 'Teléfono (opcional)', ru:'Телефон (необязательно)' },
    style: { ko: '스타일', en: 'Style', ja: 'スタイル', zh: '风格', th: 'สไตล์', vi: 'Phong cách', es: 'Estilo', ru:'Стиль' },
    s_random: { ko: '🎲 랜덤', en: '🎲 Random', ja: '🎲 ランダム', zh: '🎲 随机', th: '🎲 สุ่ม', vi: '🎲 Ngẫu nhiên', es: '🎲 Aleatorio', ru:'🎲 Случайный' },
    s_luxury: { ko: '럭셔리', en: 'Luxury', ja: 'ラグジュアリー', zh: '奢华', th: 'หรูหรา', vi: 'Sang trọng', es: 'Lujo', ru:'Роскошь' },
    s_minimal: { ko: '미니멀', en: 'Minimal', ja: 'ミニマル', zh: '极简', th: 'มินิมอล', vi: 'Tối giản', es: 'Minimal', ru:'Минимальный' },
    s_natural: { ko: '내추럴', en: 'Natural', ja: 'ナチュラル', zh: '自然', th: 'ธรรมชาติ', vi: 'Tự nhiên', es: 'Natural', ru:'Естественный' },
    s_neon: { ko: '네온', en: 'Neon', ja: 'ネオン', zh: '霓虹', th: 'นีออน', vi: 'Neon', es: 'Neón', ru:'Неон' },
    genBtn: { ko: '✨ 명함 생성', en: '✨ Generate card', ja: '✨ 名刺を生成', zh: '✨ 生成名片', th: '✨ สร้างนามบัตร', vi: '✨ Tạo danh thiếp', es: '✨ Generar tarjeta', ru:'✨ Создать карту' },
    reroll: { ko: '🔄 다른 디자인', en: '🔄 Other design', ja: '🔄 別デザイン', zh: '🔄 换设计', th: '🔄 ดีไซน์อื่น', vi: '🔄 Thiết kế khác', es: '🔄 Otro diseño', ru:'🔄 Другой дизайн' },
    saveBtn: { ko: '💾 저장', en: '💾 Save', ja: '💾 保存', zh: '💾 保存', th: '💾 บันทึก', vi: '💾 Lưu', es: '💾 Guardar', ru:'💾 Сохранить' },
    saved: { ko: '내 명함을 저장했어요', en: 'Saved your card', ja: '名刺を保存しました', zh: '已保存名片', th: 'บันทึกนามบัตรแล้ว', vi: 'Đã lưu danh thiếp', es: 'Tarjeta guardada', ru:'Ваша карта сохранена' },
    needName: { ko: '이름을 먼저 적어 주세요', en: 'Enter your name first', ja: '先に名前を入力してください', zh: '请先填写姓名', th: 'กรุณากรอกชื่อก่อน', vi: 'Hãy nhập tên trước', es: 'Escribe primero tu nombre', ru:'Сначала введите свое имя' },
    q: { ko: '명함 검색 (이름 · 가게 · 전화)', en: 'Search cards (name · shop · phone)', ja: '名刺を検索', zh: '搜索名片', th: 'ค้นหานามบัตร', vi: 'Tìm danh thiếp', es: 'Buscar tarjetas', ru:'Поиск карточек (имя · магазин · телефон)' },
    cAll: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todas', ru:'Все' },
    cFav: { ko: '⭐ 즐겨찾기', en: '⭐ Favorites', ja: '⭐ お気に入り', zh: '⭐ 收藏', th: '⭐ รายการโปรด', vi: '⭐ Yêu thích', es: '⭐ Favoritos', ru:'⭐ Избранное' },
    cCity: { ko: '도시별', en: 'By city', ja: '都市別', zh: '按城市', th: 'ตามเมือง', vi: 'Theo thành phố', es: 'Por ciudad', ru:'По городу' },
    cInd: { ko: '업종별', en: 'By industry', ja: '業種別', zh: '按行业', th: 'ตามประเภท', vi: 'Theo ngành', es: 'Por sector', ru:'По отраслям' },
    sortNew: { ko: '최신순', en: 'Newest', ja: '新着順', zh: '最新', th: 'ล่าสุด', vi: 'Mới nhất', es: 'Recientes', ru:'Новейший' },
    sortName: { ko: '이름순', en: 'By name', ja: '名前順', zh: '按姓名', th: 'ตามชื่อ', vi: 'Theo tên', es: 'Por nombre', ru:'По имени' },
    callTitle: { ko: '전화 걸기', en: 'Call', ja: '電話をかける', zh: '拨打电话', th: 'โทร', vi: 'Gọi', es: 'Llamar', ru:'Вызов' },
    favAdd: { ko: '즐겨찾기', en: 'Favorite', ja: 'お気に入り', zh: '收藏', th: 'รายการโปรด', vi: 'Yêu thích', es: 'Favorito', ru:'Любимый' },
    contactPrompt: { ko: '휴대폰 연락처에도 저장할까요?', en: 'Also save to phone contacts?', ja: '携帯の連絡先にも保存しますか？', zh: '也保存到手机通讯录吗？', th: 'บันทึกในรายชื่อโทรศัพท์ด้วยไหม', vi: 'Lưu vào danh bạ điện thoại nữa không?', es: '¿Guardar también en los contactos del teléfono?', ru:'Также сохранить в контакты телефона?' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    ok: { ko: '확인', en: 'OK', ja: '確認', zh: '确认', th: 'ตกลง', vi: 'OK', es: 'Aceptar', ru:'ХОРОШО' },
    contactSaved: { ko: '휴대폰 연락처에 저장할게요', en: 'Saving to phone contacts', ja: '連絡先に保存します', zh: '正在保存到通讯录', th: 'บันทึกในรายชื่อโทรศัพท์', vi: 'Đang lưu vào danh bạ', es: 'Guardando en contactos', ru:'Сохранение в контакты телефона' },
    contactSavedWeb: { ko: '연락처 파일(vCard)을 내려받았어요', en: 'Downloaded contact file (vCard)', ja: '連絡先ファイル(vCard)をダウンロードしました', zh: '已下载联系人文件(vCard)', th: 'ดาวน์โหลดไฟล์รายชื่อ (vCard) แล้ว', vi: 'Đã tải tệp liên hệ (vCard)', es: 'Se descargó el archivo de contacto (vCard)', ru:'Загруженный файл контакта (vCard)' },
    empty: { ko: '조건에 맞는 명함이 없어요', en: 'No cards match', ja: '該当する名刺がありません', zh: '没有符合条件的名片', th: 'ไม่พบนามบัตรที่ตรงกัน', vi: 'Không có danh thiếp phù hợp', es: 'No hay tarjetas que coincidan', ru:'Ни одна карта не совпадает' }
  };
  function lang() { try { return String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { return 'ko'; } }
  function tr(k, vars) {
    var r = T[k] || {}; var s = String(r[lang()] || r.en || r.ko || k);
    if (vars) for (var v in vars) if (Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v]));
    return s;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) { try { if (window.jb373Card && window.jb373Card.toast) { } } catch (e0) { } try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { } try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e2) { } try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) JB_CH3_MESSENGER.toast(m); } catch (e3) { } }
  function C() { return window.jb373Card || null; }
  function B() { return window.jb358Card || null; }
  function hap(k) { try { if (window.jb374Haptic) window.jb374Haptic(k || 'tap'); } catch (e) { } }

  /* =====================================================================
     1. 0원 명함 생성기 — 스타일 + 키워드 매칭
     ===================================================================== */
  var STYLES = {
    luxury: { palettes: [['#0E0B1A', '#1C1633', '#E7C873'], ['#0B132B', '#1C2541', '#F2D18B'], ['#1A120B', '#2B1D12', '#E0B96A']], patterns: ['waves', 'honeycomb', 'none'], fonts: ['classic'], icons: ['⭐', '💼', '🏨', '🍹'], layouts: ['center', 'banner'] },
    minimal: { palettes: [['#FFFFFF', '#F3F4F6', '#111827'], ['#F7F5F0', '#ECE7DD', '#1F2937'], ['#111827', '#1F2937', '#F9FAFB']], patterns: ['none', 'dots', 'grid'], fonts: ['modern'], icons: ['💼', '☕', '✈️', '⭐'], layouts: ['minimal', 'left'] },
    natural: { palettes: [['#1F3A2E', '#2D5440', '#F2E8C9'], ['#2B2116', '#4A3722', '#E9C46A'], ['#14342B', '#1F4E3D', '#A7F3D0']], patterns: ['leaves', 'waves', 'honeycomb'], fonts: ['modern', 'classic'], icons: ['💆', '🍜', '☕', '🚐'], layouts: ['left', 'center'] },
    neon: { palettes: [['#0B0B1A', '#1B0B3A', '#00F5D4'], ['#0A0A0F', '#2A0A4A', '#FF3CAC'], ['#04121A', '#06283D', '#22D3EE']], patterns: ['grid', 'stripes', 'dots'], fonts: ['bold'], icons: ['🍹', '🛍️', '💊', '🐝'], layouts: ['banner', 'center'] }
  };
  var KEYWORD_STYLE = [
    [/massage|spa|마사지|스파|นวด|按摩/, 'natural', '💆'], [/restaurant|food|식당|레스토랑|맛집|ร้านอาหาร|餐厅/, 'natural', '🍜'],
    [/hotel|호텔|숙소|resort|리조트|โรงแรม|酒店/, 'luxury', '🏨'], [/cafe|coffee|카페|커피|คาเฟ่|咖啡/, 'minimal', '☕'],
    [/bar|pub|술집|바|night|나이트|ผับ|酒吧/, 'neon', '🍹'], [/tour|travel|guide|투어|여행|가이드|ทัวร์|导游/, 'natural', '🚐'],
    [/shop|store|상점|쇼핑|가게|ร้าน|商店/, 'neon', '🛍️'], [/clinic|pharmacy|약국|병원|의원|คลินิก|医院/, 'minimal', '💊'],
    [/business|회사|사업|office|비즈니스|บริษัท|公司/, 'luxury', '💼']
  ];
  var RAND = 0;
  function pick(arr, seed) { return arr[Math.abs(seed) % arr.length]; }
  function hashStr(s) { var h = 0; s = String(s || ''); for (var i = 0; i < s.length; i++) { h = ((h << 5) - h) + s.charCodeAt(i); h |= 0; } return Math.abs(h); }
  function detectStyle(text) {
    var s = String(text || '').toLowerCase();
    for (var i = 0; i < KEYWORD_STYLE.length; i++) if (KEYWORD_STYLE[i][0].test(s)) return { style: KEYWORD_STYLE[i][1], icon: KEYWORD_STYLE[i][2] };
    return null;
  }
  function generate(input, opts) {
    opts = opts || {};
    var c = C(); if (!c || typeof c.sanitize !== 'function') return null;
    var name = String((input && input.name) || '').trim();
    var tag = String((input && input.tagline) || '').trim();
    var city = String((input && input.city) || '').trim();
    var sty = String(opts.style || 'random').toLowerCase();
    var det = detectStyle(tag + ' ' + city + ' ' + name) || {};
    if (sty === 'random') sty = det.style || pick(['luxury', 'minimal', 'natural', 'neon'], (RAND = RAND + 1) + hashStr(name + tag + city));
    var S = STYLES[sty] || STYLES.minimal;
    var seed = (RAND = RAND + 1) * 7919 + hashStr(name + '|' + tag + '|' + city + '|' + sty) + (opts.roll || 0) * 104729;
    var pal = pick(S.palettes, seed);
    var pattern = pick(S.patterns, seed >> 3);                       /* honeycomb/waves/grid/dots/stripes/leaves/none */
    var icon = det.icon && (sty === det.style || opts.style !== 'random') ? det.icon : pick(S.icons, seed >> 5);
    var layout = pick(S.layouts, seed >> 7);
    var fontStyle = pick(S.fonts, seed >> 9);
    var accent = pal[2];
    var border = (sty === 'luxury') ? pick(['gold', 'thin', 'double'], seed >> 11) : (sty === 'neon' ? pick(['bold', 'thin'], seed >> 11) : pick(['thin', 'none', 'bold'], seed >> 11));
    var theme = c.sanitize({
      bg: pal[0], fg: sty === 'minimal' && pal[0] === '#FFFFFF' ? '#111827' : '#FFFFFF', accent: accent,
      pattern: pattern, icon: icon, layout: layout, name: String(sty),
      palette: String(sty), style: (fontStyle === 'classic' ? 'classic' : (fontStyle === 'bold' ? 'bold' : 'modern')),
      border: (border === 'border' ? 'bold' : border), textColor: (sty === 'minimal' ? pal[2] : '#FFFFFF'), gradient: true,
      /* v387 58-6: 미니 QR 는 토글 없이 항상 ON */
      qr: 1, q: [85, 76]
    });
    /* 그라데이션 보정: bg 위에 두 번째 색(pal[1])을 살리기 위해 gradient true + palette 키 유지 */
    return { theme: theme, style: sty, name: name, tagline: tag, city: city, phone: String((input && input.phone) || '').trim(), icon: icon, pattern: pattern, qrPos: (layout === 'left' ? 'right' : 'bottom') };
  }
  function previewHtml(g) {
    var c = C(); if (!c || !g) return '';
    var contacts = [];
    if (g.phone) contacts.push({ type: 'phone', value: g.phone });
    try {
      return c.cardHtml({ name: g.name || 'MY CARD', tagline: g.tagline, city: g.city, contacts: contacts, theme: g.theme }, { attr: ' data-v374-genprev="1"' });
    } catch (e) { return ''; }
  }
  function roll(s) {
    var inp = readGenInputs();
    GEN.style = s || GEN.style || 'random';
    GEN.roll = (GEN.roll || 0) + 1;
    GEN.card = generate(inp, { style: GEN.style, roll: GEN.roll });
    paintGenReveal(true);
    return GEN.card;
  }
  function readGenInputs() {
    function v(id) { var n = el(id); return n ? String(n.value || '').trim() : ''; }
    return { name: v('v374GenName'), tagline: v('v374GenTag'), city: v('v374GenCity'), phone: v('v374GenPhone') };
  }

  /* =====================================================================
     2. 명함 생성 UI (미저장 상태) + 지갑 정리
     ===================================================================== */
  var GEN = { style: 'random', roll: 0, card: null, shown: false };
  function hasSavedOwnCard() {
    try { var raw = localStorage.getItem('jb358_bizcard_v1'); if (!raw) return false; var o = JSON.parse(raw); return !!(o && String(o.name || '').trim()); } catch (e) { return false; }
  }
  function injectCss() {
    try {
      if (el('v374CardCss')) return;
      var st = document.createElement('style'); st.id = 'v374CardCss';
      st.textContent =
        '#v363CardEdit[hidden],#v363CardHost[hidden],#v373MineSec[hidden],#v373WalletSec[hidden],#v373ThemeBar[hidden],#v373MinePrevWrap[hidden]{display:none !important}' +
        '#v363PaneCard.v374GenMode #v363CardHost,#v363PaneCard.v374GenMode #v373MinePrevWrap,#v363PaneCard.v374GenMode #v373ThemeBar,#v363PaneCard.v374GenMode #v373ThemeChips{display:none !important}' +
        '#v374GenBox{display:flex;flex-direction:column;gap:8px;margin:4px 0 10px}' +
        '#v374GenBox[hidden]{display:none !important}' +
        '#v374GenBox .v374gf{display:flex;flex-direction:column;gap:3px}' +
        '#v374GenBox label{font-size:11.5px;font-weight:900;color:var(--sub,#64748b)}' +
        '#v374GenBox input{width:100%;box-sizing:border-box;min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:800}' +
        '#v374GenBox .v374gStyles{display:flex;flex-wrap:nowrap;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:2px 0}' +
        '#v374GenBox .v374gStyle{flex:0 0 auto;min-height:36px;padding:4px 12px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12.5px;font-weight:900;white-space:nowrap}' +
        '#v374GenBox .v374gStyle.on{border-color:#F59E0B;background:#FFF7DB;color:#92400E}' +
        'html[data-theme="dark"] #v374GenBox .v374gStyle.on{background:#3a2e10;color:#fde68a}' +
        '#v374GenBtn{min-height:50px;border-radius:15px;border:1.5px solid #C2410C;background:linear-gradient(135deg,#FF9A3D,#F97316);color:#fff;font-family:inherit;font-size:15.5px;font-weight:900;cursor:pointer;box-shadow:0 4px 14px rgba(249,115,22,.32)}' +
        '#v374GenBtn:active{transform:scale(.97)}' +
        '#v374GenReveal{display:flex;flex-direction:column;gap:8px}' +
        '#v374GenReveal[hidden]{display:none !important}' +
        '#v374GenReveal.reveal{animation:v374Sparkle .42s cubic-bezier(.22,.9,.25,1.15) both}' +
        '@keyframes v374Sparkle{0%{transform:scale(.86) rotate(-1.5deg);opacity:0;filter:brightness(1.6)}55%{transform:scale(1.03) rotate(.4deg);opacity:1;filter:brightness(1.15)}100%{transform:scale(1) rotate(0);opacity:1;filter:none}}' +
        '#v374GenReveal .v374gActs{display:flex;gap:8px}' +
        '#v374GenReveal .v374gActs button{flex:1 1 0;min-height:46px;border-radius:14px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '#v374GenReveal .v374gActs #v374GenSave{border-color:#16A34A;background:linear-gradient(135deg,#22C55E,#16A34A);color:#fff}' +
        '#v374GenReveal .v374gActs button:active{transform:scale(.96)}' +
        /* 지갑 검색·필터·정렬 */
        '#v374WalBar{display:flex;flex-direction:column;gap:6px;margin:6px 0 8px}' +
        '#v374WalBar[hidden]{display:none !important}' +
        '#v374WalBar input{width:100%;box-sizing:border-box;min-height:40px;padding:0 12px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13px;font-weight:800}' +
        '#v374WalBar .v374wrow{display:flex;gap:6px;align-items:center;overflow-x:auto;-webkit-overflow-scrolling:touch}' +
        '#v374WalBar .v374wchip{flex:0 0 auto;min-height:32px;padding:3px 11px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;white-space:nowrap}' +
        '#v374WalBar .v374wchip.on{border-color:#F59E0B;background:#FFF7DB;color:#92400E}' +
        '#v374WalBar select{margin-left:auto;flex:0 0 auto;min-height:32px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;padding:0 8px}' +
        '.v373wItem{position:relative}' +
        '.v373wItem .v374wTools{display:flex;align-items:center;gap:6px;justify-content:flex-end;margin:-34px 8px 4px 0;position:relative;z-index:3}' +
        '.v373wItem .v374wCall,.v373wItem .v374wFav{display:inline-flex;align-items:center;justify-content:center;min-width:38px;height:34px;padding:0 10px;border-radius:999px;border:1.5px solid #16A34A;background:#DCFCE7;color:#166534;font-family:inherit;font-size:13px;font-weight:900;text-decoration:none}' +
        '.v373wItem .v374wFav{border-color:#F59E0B;background:#FFF7DB;color:#92400E;min-width:34px;padding:0}' +
        '.v373wItem .v374wFav.on{background:#FDE68A}' +
        '.v373wItem .v374wCall:active,.v373wItem .v374wFav:active{transform:scale(.94)}' +
        '#v374ContactPrompt{position:fixed;inset:0;z-index:175000;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(8,10,16,.6)}' +
        '#v374ContactPrompt[hidden]{display:none !important}' +
        '#v374ContactPrompt .v374cpCard{width:min(420px,100%);border-radius:18px;padding:18px 16px;background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);font-family:inherit}' +
        '#v374ContactPrompt b{display:block;font-size:15.5px;font-weight:900;line-height:1.35;margin:0 0 6px}' +
        '#v374ContactPrompt p{font-size:12px;font-weight:700;line-height:1.5;color:var(--sub,#64748b);margin:0 0 12px;word-break:keep-all}' +
        '#v374ContactPrompt .v374cpBtns{display:flex;gap:8px}' +
        '#v374ContactPrompt button{flex:1 1 0;min-height:46px;border-radius:13px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '#v374ContactPrompt button.pri{border-color:#16A34A;background:linear-gradient(135deg,#22C55E,#16A34A);color:#fff}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function ensureGenBox() {
    var mine = el('v373MineSec'); if (!mine) return null;
    var box = el('v374GenBox'); if (box) return box;
    box = document.createElement('div'); box.id = 'v374GenBox';
    box.innerHTML =
      '<div style="font-size:13px;font-weight:900">' + esc(tr('genTitle')) + '</div>' +
      '<div class="v374gf"><label for="v374GenName">' + esc(tr('fName')) + '</label><input id="v374GenName" type="text" maxlength="24" autocomplete="off" placeholder="JUN"></div>' +
      '<div class="v374gf"><label for="v374GenTag">' + esc(tr('fTag')) + '</label><input id="v374GenTag" type="text" maxlength="60" autocomplete="off" placeholder="여행과 앱 만드는 사람"></div>' +
      '<div class="v374gf"><label for="v374GenCity">' + esc(tr('fCity')) + '</label><input id="v374GenCity" type="text" maxlength="28" autocomplete="off" placeholder="대구 / Bangkok"></div>' +
      '<div class="v374gf"><label for="v374GenPhone">' + esc(tr('fPhone')) + '</label><input id="v374GenPhone" type="tel" maxlength="40" autocomplete="off" placeholder="+66 89 111 2222"></div>' +
      '<div class="v374gf"><label>' + esc(tr('style')) + '</label><div class="v374gStyles" role="group" aria-label="style">' +
      '<button type="button" class="v374gStyle on" data-v374-style="random">' + esc(tr('s_random')) + '</button>' +
      '<button type="button" class="v374gStyle" data-v374-style="luxury">' + esc(tr('s_luxury')) + '</button>' +
      '<button type="button" class="v374gStyle" data-v374-style="minimal">' + esc(tr('s_minimal')) + '</button>' +
      '<button type="button" class="v374gStyle" data-v374-style="natural">' + esc(tr('s_natural')) + '</button>' +
      '<button type="button" class="v374gStyle" data-v374-style="neon">' + esc(tr('s_neon')) + '</button>' +
      '</div></div>' +
      '<button type="button" id="v374GenBtn">' + esc(tr('genBtn')) + '</button>' +
      '<div id="v374GenReveal" hidden><div id="v374GenPrev"></div><div class="v374gActs"><button type="button" id="v374GenReroll">' + esc(tr('reroll')) + '</button><button type="button" id="v374GenSave">' + esc(tr('saveBtn')) + '</button></div></div>';
    var tabs = el('v373CardTabs');
    if (tabs && tabs.parentNode === mine) mine.insertBefore(box, tabs.nextSibling); else mine.insertBefore(box, mine.firstChild);
    box.addEventListener('click', function (ev) {
      var tg = ev && ev.target;
      var sb = tg && tg.closest ? tg.closest('[data-v374-style]') : null;
      if (sb) {
        ev.preventDefault(); GEN.style = sb.getAttribute('data-v374-style');
        var all = box.querySelectorAll('[data-v374-style]');
        for (var i = 0; i < all.length; i++) { try { all[i].classList.toggle('on', all[i] === sb); } catch (e0) { } }
        if (GEN.card) { GEN.roll++; GEN.card = generate(readGenInputs(), { style: GEN.style, roll: GEN.roll }); paintGenReveal(true); }
        return;
      }
      if (tg && tg.closest && tg.closest('#v374GenBtn')) {
        ev.preventDefault();
        var inp = readGenInputs();
        if (!inp.name) { try { el('v374GenName').focus(); } catch (e1) { } toast(tr('needName')); return; }
        GEN.roll = (GEN.roll || 0) + 1;
        GEN.card = generate(inp, { style: GEN.style, roll: GEN.roll });
        paintGenReveal(true);
        hap('tap');
        return;
      }
      if (tg && tg.closest && tg.closest('#v374GenReroll')) {
        ev.preventDefault(); GEN.roll = (GEN.roll || 0) + 1;
        GEN.card = generate(readGenInputs(), { style: GEN.style, roll: GEN.roll });
        paintGenReveal(true); hap('tap'); return;
      }
      if (tg && tg.closest && tg.closest('#v374GenSave')) { ev.preventDefault(); saveGen(); return; }
    });
    return box;
  }
  function paintGenReveal(animate) {
    try {
      var r = el('v374GenReveal'), p = el('v374GenPrev');
      if (!r || !p) return false;
      var g = GEN.card; if (!g) return false;
      p.innerHTML = previewHtml(g);
      r.hidden = false;
      if (animate) {
        try { r.classList.remove('reveal'); void r.offsetWidth; r.classList.add('reveal'); } catch (e0) { }
      }
      return true;
    } catch (e) { return false; }
  }
  function saveGen() {
    var g = GEN.card; if (!g) return false;
    var inp = readGenInputs();
    if (!inp.name) { toast(tr('needName')); return false; }
    try {
      var b = B();
      if (b && typeof b.load === 'function' && typeof b.save === 'function') {
        var c = b.load() || {};
        c.name = inp.name.slice(0, 24); c.tagline = inp.tagline.slice(0, 60); c.city = inp.city.slice(0, 28);
        c.contacts = c.contacts || { kakao: { on: false, id: '' }, insta: { on: false, id: '' }, email: { on: false, id: '' }, phone: { on: false, id: '' } };
        if (inp.phone) c.contacts.phone = { on: true, id: inp.phone.slice(0, 48) };
        b.save(c);
      }
    } catch (e0) { }
    try { if (C() && C().setMyTheme) { C().setMyTheme(g.theme, g.style); } } catch (e1) { }
    try { if (C() && C().paintMinePreview) C().paintMinePreview(); } catch (e2) { }
    try { if (C() && C().paintWallet) C().paintWallet(); } catch (e3) { }
    toast(tr('saved')); hap('tap');
    if (inp.phone) promptContactSave({ name: inp.name, company: '', phone: inp.phone, note: inp.city });
    return true;
  }
  function decorateMine() {
    try {
      var mine = el('v373MineSec'); if (!mine) return false;
      var box = ensureGenBox(); if (!box) return false;
      var saved = hasSavedOwnCard();
      /* v376 ①: 생성기가 열려 있으면(GEN.shown) 저장된 카드가 있어도 단일 카드 규칙 — 상단 카드 숨기고 생성기 미리보기만 */
      var genOpen = (!saved) || !!GEN.shown;
      var host = el('v363CardHost'), prevWrap = el('v373MinePrevWrap'), themeBar = el('v373ThemeBar');
      var paneCard = el('v363PaneCard');
      /* v387 58-6: 명함 지갑 서브탭에서는 내 명함(미리보기 카드·생성기·테마 바)을 다시 켜지 않는다 — 지갑에는 타인 명함만 */
      var subNow = 'mine'; try { subNow = (C() && C().sub) ? C().sub() : 'mine'; } catch (eSub) { subNow = 'mine'; }
      if (subNow === 'wallet') {
        box.hidden = true;
        if (host) host.hidden = true;
        if (prevWrap) prevWrap.hidden = true;
        if (themeBar) themeBar.hidden = true;
        try { if (paneCard) paneCard.classList.remove('v374GenMode'); } catch (eW0) { }
        return true;
      }
      try { if (paneCard) paneCard.classList.toggle('v374GenMode', !!genOpen); } catch (eC0) { }
      if (genOpen) {
        /* 신규(미저장) 또는 새 명함 만들기: 완성된 카드 미리보기는 숨기고 입력+생성 버튼만 */
        box.hidden = false;
        if (host) host.hidden = true;
        if (prevWrap) prevWrap.hidden = true;
        if (themeBar) themeBar.hidden = true;
        var sub = C() && C().sub ? C().sub() : 'mine';
        if (!saved && sub === 'mine' && !GEN.prefilled) {
          GEN.prefilled = true;
          try {
            var b = B(); var c0 = b && b.load ? (b.load() || {}) : {};
            if (el('v374GenName') && !el('v374GenName').value && c0.name) el('v374GenName').value = c0.name;
            if (el('v374GenCity') && !el('v374GenCity').value && c0.city) el('v374GenCity').value = c0.city;
            if (el('v374GenTag') && !el('v374GenTag').value && c0.tagline) el('v374GenTag').value = c0.tagline;
          } catch (e0) { }
        }
      } else {
        box.hidden = true;
        if (host) host.hidden = false;
        if (prevWrap) prevWrap.hidden = false;
        if (themeBar) themeBar.hidden = false;
      }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     3. 지갑 검색·필터·정렬 + 원탭 📞 · ⭐
     ===================================================================== */
  var WAL = { q: '', chip: 'all', sort: 'new' };
  function ensureWalBar() {
    var sec = el('v373WalletSec'); if (!sec) return null;
    var bar = el('v374WalBar'); if (bar) return bar;
    bar = document.createElement('div'); bar.id = 'v374WalBar';
    bar.innerHTML = '<input id="v374WalQ" type="search" autocomplete="off" placeholder="' + esc(tr('q')) + '" aria-label="' + esc(tr('q')) + '">' +
      '<div class="v374wrow" id="v374WalChips" role="group">' +
      '<button type="button" class="v374wchip on" data-v374-chip="all">' + esc(tr('cAll')) + '</button>' +
      '<button type="button" class="v374wchip" data-v374-chip="fav">' + esc(tr('cFav')) + '</button>' +
      '<button type="button" class="v374wchip" data-v374-chip="city">' + esc(tr('cCity')) + '</button>' +
      '<button type="button" class="v374wchip" data-v374-chip="industry">' + esc(tr('cInd')) + '</button>' +
      '<select id="v374WalSort" aria-label="sort"><option value="new">' + esc(tr('sortNew')) + '</option><option value="name">' + esc(tr('sortName')) + '</option></select>' +
      '</div>';
    var cnt = el('v373WalletCount');
    if (cnt && cnt.parentNode === sec) sec.insertBefore(bar, cnt); else sec.insertBefore(bar, sec.firstChild);
    bar.addEventListener('click', function (ev) {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v374-chip]') : null; if (!b) return;
      WAL.chip = b.getAttribute('data-v374-chip') || 'all';
      var all = bar.querySelectorAll('[data-v374-chip]');
      for (var i = 0; i < all.length; i++) { try { all[i].classList.toggle('on', all[i] === b); } catch (e0) { } }
      applyWalletFilter();
    });
    el('v374WalQ').addEventListener('input', function () { WAL.q = String(this.value || ''); applyWalletFilter(); });
    el('v374WalSort').addEventListener('change', function () { WAL.sort = String(this.value || 'new'); applyWalletFilter(); });
    return bar;
  }
  function filterWallet(list, opts) {
    opts = opts || WAL;
    var arr = (list || []).slice();
    var q = String(opts.q || '').trim().toLowerCase();
    if (q) arr = arr.filter(function (e) { return [e.name, e.company, e.phone, e.city, e.address, e.industry, e.tagline].join(' ').toLowerCase().indexOf(q) >= 0; });
    if (opts.chip === 'fav') arr = arr.filter(function (e) { return !!e.fav; });
    else if (opts.chip === 'city') arr = arr.filter(function (e) { return !!String(e.city || e.address || '').trim(); });
    else if (opts.chip === 'industry') arr = arr.filter(function (e) { return !!String(e.industry || '').trim(); });
    if (opts.sort === 'name') arr.sort(function (a, b) { return String(a.name || a.company || '').localeCompare(String(b.name || b.company || ''), 'ko'); });
    else arr.sort(function (a, b) { return (Number(b.createdAt) || 0) - (Number(a.createdAt) || 0); });
    return arr;
  }
  function applyWalletFilter() {
    try {
      var list = el('v373WalletList'); if (!list) return false;
      var items = Array.prototype.slice.call(list.querySelectorAll('.v373wItem'));
      if (!items.length) return true;
      var cards = []; try { cards = C() && C().walletList ? C().walletList() : []; } catch (e0) { cards = []; }
      var byId = {}; for (var i = 0; i < cards.length; i++) if (cards[i] && cards[i].id) byId[cards[i].id] = cards[i];
      for (var j = 0; j < items.length; j++) enrichRow(items[j], byId);
      var order = filterWallet(cards, WAL).map(function (x) { return x.id; });
      /* 정렬·필터: id 순서대로 다시 붙이고, 조건 밖은 숨김 */
      var shown = 0;
      for (var k = 0; k < order.length; k++) {
        var node = list.querySelector('.v373wItem[data-v373-witem="' + cssEsc(order[k]) + '"]');
        if (node) { try { node.hidden = false; list.appendChild(node); } catch (e1) { } shown++; }
      }
      for (var m = 0; m < items.length; m++) {
        var id = items[m].getAttribute('data-v373-witem');
        if (order.indexOf(id) < 0) { try { items[m].hidden = true; } catch (e2) { } }
      }
      var emp = list.querySelector('.v374wNoMatch');
      if (!shown) {
        if (!emp) { emp = document.createElement('div'); emp.className = 'v374wNoMatch'; emp.style.cssText = 'font-size:12.5px;font-weight:800;color:var(--sub,#64748b);text-align:center;padding:14px 6px'; list.appendChild(emp); }
        emp.textContent = tr('empty'); emp.hidden = false;
      } else if (emp) emp.hidden = true;
      return true;
    } catch (e) { return false; }
  }
  function cssEsc(s) { return String(s || '').replace(/["\\]/g, '\\$&'); }
  function enrichRow(item, byId) {
    try {
      var id = item.getAttribute('data-v373-witem'); var e = byId[id]; if (!e) return;
      if (item.querySelector('.v374wTools')) { paintFav(item, e); return; }
      var tools = document.createElement('div'); tools.className = 'v374wTools';
      if (e.phone) {
        var a = document.createElement('a'); a.className = 'v374wCall'; a.href = 'tel:' + String(e.phone).replace(/[^\d+*#]/g, '');
        a.setAttribute('data-v374-call', e.phone); a.textContent = '📞 ' + tr('callTitle'); a.title = e.phone;
        a.addEventListener('click', function (ev) { try { ev.stopPropagation(); } catch (e0) { } hap('tap'); });
        tools.appendChild(a);
      }
      var f = document.createElement('button'); f.type = 'button'; f.className = 'v374wFav' + (e.fav ? ' on' : ''); f.setAttribute('data-v374-wfav', id); f.textContent = '⭐'; f.setAttribute('aria-label', tr('favAdd'));
      f.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        try { var r = C().walletUpdate(id, { fav: !e.fav }); } catch (e1) { }
        hap('tap'); applyWalletFilter();
      });
      tools.appendChild(f);
      var meta = item.querySelector('.v373wMeta');
      if (meta && meta.parentNode === item) item.insertBefore(tools, meta); else item.appendChild(tools);
    } catch (e) { }
  }
  function paintFav(item, e) { try { var f = item.querySelector('.v374wFav'); if (f) f.classList.toggle('on', !!e.fav); } catch (e0) { } }

  /* =====================================================================
     4. 휴대폰 연락처 저장 — “휴대폰 연락처에도 저장할까요?” [취소]/[확인]
     ===================================================================== */
  function ensureContactPrompt() {
    var m = el('v374ContactPrompt'); if (m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v374ContactPrompt'; m.hidden = true;
    m.innerHTML = '<div class="v374cpCard" role="dialog" aria-modal="true" aria-labelledby="v374CpTitle"><b id="v374CpTitle"></b><p id="v374CpDesc"></p><div class="v374cpBtns"><button type="button" id="v374CpNo"></button><button type="button" class="pri" id="v374CpYes"></button></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { if (ev.target === m) m.hidden = true; });
    el('v374CpNo').addEventListener('click', function () { m.hidden = true; });
    el('v374CpYes').addEventListener('click', function () {
      m.hidden = true;
      var e = window.__v374CpEntry; if (!e) return;
      saveContactToPhone(e);
    });
    return m;
  }
  function promptContactSave(entry) {
    try {
      var e = entry || {}; if (!e.phone) return false;
      window.__v374CpEntry = e;
      var m = ensureContactPrompt();
      el('v374CpTitle').textContent = tr('contactPrompt');
      el('v374CpDesc').textContent = (e.name || '') + (e.company ? ' · ' + e.company : '') + ' · ' + e.phone + (e.note ? ' · ' + e.note : '');
      el('v374CpNo').textContent = tr('cancel');
      el('v374CpYes').textContent = tr('ok');
      m.hidden = false;
      hap('tap');
      return true;
    } catch (err) { return false; }
  }
  function buildVcard(e) {
    var fn = String(e.name || e.company || '').replace(/[\r\n;]/g, ' ');
    var org = String(e.company || '').replace(/[\r\n;]/g, ' ');
    var tel = String(e.phone || '').replace(/[^\d+*#-]/g, '');
    var note = String(e.note || '').replace(/[\r\n;]/g, ' ');
    return ['BEGIN:VCARD', 'VERSION:3.0', 'FN:' + fn, org ? ('ORG:' + org) : '', tel ? ('TEL;TYPE=CELL:' + tel) : '', note ? ('NOTE:' + note) : '', 'END:VCARD'].filter(Boolean).join('\r\n');
  }
  function saveContactToPhone(entry) {
    var e = entry || {}; if (!e.name && !e.phone) return false;
    var note = [e.city || e.note || '', 'June bee 명함'].filter(Boolean).join(' · ');
    try {
      var N = window.AndroidBridge || null;
      if (N && typeof N.saveContact === 'function') {
        if (N.saveContact(String(e.name || ''), String(e.company || ''), String(e.phone || ''), note)) { toast(tr('contactSaved')); hap('tap'); return true; }
      }
    } catch (e0) { }
    try {
      var vc = buildVcard({ name: e.name, company: e.company, phone: e.phone, note: note });
      var blob = new Blob([vc], { type: 'text/vcard;charset=utf-8' });
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = String(e.name || 'contact').replace(/[^\w가-힣-]/g, '_') + '.vcf';
      (document.body || document.documentElement).appendChild(a); a.click();
      setTimeout(function () { try { URL.revokeObjectURL(a.href); a.parentNode.removeChild(a); } catch (e1) { } }, 800);
      toast(tr('contactSavedWeb')); hap('tap');
      return true;
    } catch (e2) { return false; }
  }

  /* =====================================================================
     5. tick
     ===================================================================== */
  var lastSig = '';
  function tick() {
    try {
      var pane = el('v363PaneCard'); if (!pane) return;
      var tabOpen = false; try { tabOpen = !!pane.offsetParent; } catch (e0) { tabOpen = false; }
      if (!tabOpen) return;
      injectCss();
      decorateMine();
      var sub = 'mine'; try { sub = C() && C().sub ? C().sub() : 'mine'; } catch (e1) { sub = 'mine'; }
      var bar = ensureWalBar();
      if (bar) bar.hidden = (sub !== 'wallet');
      if (sub === 'wallet') {
        var list = el('v373WalletList');
        if (list && !list.__v374wal) {
          list.__v374wal = true;
          try {
            var mo = new MutationObserver(function () { setTimeout(applyWalletFilter, 30); });
            mo.observe(list, { childList: true });
          } catch (e2) { }
        }
        var sig = list ? (list.querySelectorAll('.v373wItem').length + '|' + WAL.q + '|' + WAL.chip + '|' + WAL.sort) : '';
        if (sig !== lastSig) { lastSig = sig; applyWalletFilter(); }
      }
      /* 12키 JSON ≤ 512B 보장 (생성 테마) */
      if (GEN.card && C() && C().bytes && C().bytes(GEN.card.theme) > 512) { GEN.card.theme = C().sanitize(GEN.card.theme); }
    } catch (e) { }
  }

  window.jb374Cards = {
    version: VERSION, T: T, STYLES: STYLES,
    generate: generate, roll: function (style) { return roll(style); }, previewHtml: previewHtml,
    save: saveGen, filterWallet: filterWallet, promptContactSave: promptContactSave, saveContactToPhone: saveContactToPhone, buildVcard: buildVcard,
    state: function () { return { gen: GEN, wal: WAL }; }, tick: tick
  };
  try { setInterval(function () { try { if (document.hidden) return; tick(); } catch (e0) { } }, 500); } catch (eI) { }
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { injectCss(); }); else injectCss(); } catch (eJ) { }
})();
