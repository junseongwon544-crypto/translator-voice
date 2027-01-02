/* =====================================================================
   v384 ③ 30번 — 무료 홍보 게시판 외부 연락처 자동 차단 & 운영자 전용 비공개 연락처 분리
   ---------------------------------------------------------------------
     · 공개 본문 자동 차단 (CONTACT_RES 강화)
         - 전화번호: 010-1234-5678 · 010·1234·5678 · 010 1234 5678 · 01012345678
                     전각 숫자 ０１０－１２３４－５６７８ · 국제번호 +66 / +84 / 00…
         - 인스타그램(@handle · insta · 인스타그램) · 오픈카톡(카톡 · 오픈채팅 · open.kakao)
           위챗(wechat · 위챗) · WhatsApp(왓츠앱 · wa.me) · LINE(라인 ID · line id · lin.ee)
         - 외부 링크(https:// · www. · 도메인) · 이메일
         - 오탐 방지: 「온라인:」 (라인 앞 글자가 한글) · 「deadline:」 (line 앞 글자가 영문) 통과
     · 운영자 전용 비공개 연락처 (인스타 · 오픈카톡 · 위챗 · WhatsApp · 전화번호)
         - 홍보 글 기록에는 공개 필드만 저장 (private 값은 글 객체에 넣지 않는다)
         - 비공개 값은 기기 저장소 jb384_promo_private_v1 에 글 id 별로 따로 보관
         - 일반 사용자 화면·공개 목록에는 절대 표시하지 않고, 읽기 API 도 운영자 모드일 때만 값을 반환
         - 운영자/관리자(jb347Op · jb338_test_mode==='operator') 화면에서만 「운영자 전용」 블록으로 열람
     · 서버(워커) 적용이 필요할 때의 계약은 최종 보고서에 적어 둔다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 384;
  if (window.jb384Promo) return;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function normLang(v) { var l = String(v || '').toLowerCase().split(/[-_]/)[0]; if (l === 'kr') l = 'ko'; if (l.indexOf('zh') === 0) l = 'zh'; return LANGS.indexOf(l) >= 0 ? l : ''; }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    return 'ko';
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    privHead: { ko: '비공개 연락처 (운영자 전용)', en: 'Private contacts (operator only)', ja: '非公開の連絡先（運営者のみ）', zh: '私密联系方式（仅运营者）', th: 'ช่องทางติดต่อส่วนตัว (เฉพาะผู้ดูแล)', vi: 'Liên hệ riêng tư (chỉ quản trị)', es: 'Contactos privados (solo operador)', ru:'Частные контакты (только оператор)' },
    privNote: { ko: '운영자(예약 조율)만 열람 · 공개 글에는 표시되지 않아요', en: 'Only operators see this for booking coordination · never shown in the public post', ja: '運営者（予約調整）のみ閲覧 · 公開投稿には表示されません', zh: '只有运营者（预约协调）可查看 · 公开帖子不会显示', th: 'ผู้ดูแล (ประสานการจอง) เท่านั้นที่เห็น · ไม่แสดงในโพสต์สาธารณะ', vi: 'Chỉ quản trị viên (điều phối đặt chỗ) xem được · không hiện trong bài công khai', es: 'Solo los operadores lo ven para coordinar reservas · no aparece en la publicación pública', ru:'Только операторы видят это для координации бронирования · никогда не отображается в общедоступной публикации.' },
    fIg: { ko: '인스타그램', en: 'Instagram', ja: 'Instagram', zh: 'Instagram', th: 'Instagram', vi: 'Instagram', es: 'Instagram', ru:'Инстаграм' },
    fKakao: { ko: '오픈카톡', en: 'OpenKakao', ja: 'OpenKakao', zh: 'OpenKakao', th: 'OpenKakao', vi: 'OpenKakao', es: 'OpenKakao', ru:'OpenKakao' },
    fWechat: { ko: '위챗', en: 'WeChat', ja: 'WeChat', zh: 'WeChat', th: 'WeChat', vi: 'WeChat', es: 'WeChat', ru:'Вичат' },
    fWhatsapp: { ko: 'WhatsApp', en: 'WhatsApp', ja: 'WhatsApp', zh: 'WhatsApp', th: 'WhatsApp', vi: 'WhatsApp', es: 'WhatsApp', ru:'WhatsApp' },
    fPhone: { ko: '전화번호', en: 'Phone', ja: '電話番号', zh: '电话号码', th: 'เบอร์โทร', vi: 'Điện thoại', es: 'Teléfono', ru:'Телефон' },
    opBadge: { ko: '운영자 전용 · 일반 사용자에게 보이지 않아요', en: 'Operator only · not visible to ordinary users', ja: '運営者のみ · 一般ユーザーには表示されません', zh: '仅运营者 · 普通用户看不到', th: 'เฉพาะผู้ดูแล · ผู้ใช้ทั่วไปไม่เห็น', vi: 'Chỉ quản trị · người dùng thường không thấy', es: 'Solo operador · no visible para usuarios', ru:'Только оператор · не виден обычным пользователям' },
    opNone: { ko: '저장된 비공개 연락처가 없어요', en: 'No private contacts saved', ja: '保存された非公開の連絡先はありません', zh: '没有保存的私密联系方式', th: 'ไม่มีช่องทางติดต่อส่วนตัวที่บันทึกไว้', vi: 'Chưa có liên hệ riêng tư', es: 'No hay contactos privados guardados', ru:'Личные контакты не сохранены.' },
    contactMsg: { ko: '외부 연락처를 적으면 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.', en: 'External contact details may cost your partnership status. Please use the in-app digital card.', ja: '外部の連絡先を書くと提携資格がはく奪されることがあります。アプリ内のデジタル名刺で連絡してください。', zh: '填写外部联系方式可能导致合作伙伴资格被取消。请通过应用内数字名片联系。', th: 'การใส่ช่องทางติดต่อภายนอกอาจทำให้เสียสิทธิ์พาร์ตเนอร์ กรุณาใช้นามบัตรดิจิทัลในแอป', vi: 'Ghi liên hệ bên ngoài có thể mất tư cách đối tác. Hãy dùng danh thiếp số trong ứng dụng.', es: 'Poner contactos externos puede costar tu condición de socio. Usa la tarjeta digital de la app.', ru:'Внешние контактные данные могут стоить вашего партнерского статуса. Пожалуйста, используйте цифровую карту в приложении.' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  /* =====================================================================
     강화 CONTACT_RES — 외부 연락처 필터
     ===================================================================== */
  var RULES = [
    { k: 'email', re: /[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+/ },
    { k: 'link', re: /(?:https?:\/\/|www\.)/i },
    { k: 'domain', re: /(?:^|[^A-Za-z0-9\-])(?:[A-Za-z0-9\-]+\.)+(?:com|net|org|io|co|me|ly|link|kr|th|vn|jp|cn|hk|tw|gg|app|shop|store|xyz|info|biz|club|site|online|vip|pro|travel|life|world|asia|cc|tv|us|uk|de|fr|es|ru|in|id|my|ph|sg|to|be|gl|fm|page|dev|ai|cloud|tech|space|live|news|today|email|group|team)(?![A-Za-z0-9])/i },
    { k: 'instagram', re: /(?:인스타(?:그램)?|insta(?:gram)?|ig\s*(?:id|아이디|:|@))|(?:^|[^A-Za-z0-9_.])@[A-Za-z0-9_.]{3,}/i },
    { k: 'openkakao', re: /(?:오픈\s*카톡|오픈\s*채팅|오픈\s*톡|open\.?\s*kakao|openkakao|pf\.kakao|kakao\s*talk|카카오\s*톡|카톡|kakao)/i },
    { k: 'wechat', re: /(?:위\s*챗|we\s*chat|weixin|微信)/i },
    { k: 'whatsapp', re: /(?:왓츠\s*앱|왓쯔\s*앱|whats\s*app|wa\.me)/i },
    { k: 'line', re: /(?:(?:^|[^가-힣A-Za-z])라인\s*(?:id|아이디|친구|추가|문의|검색|연락|으로|주세요|:|@|\d))|(?:\bline\s*(?:id|아이디|:|@|\d))|(?:lin\.ee|line\.me|lineapp)/i },
    /* 국제번호 (+66 · +84 · 0066 …) — 자리 구분 기호 허용 */
    { k: 'phone_intl', re: /(?:\+|(?:^|[^\d])00)\s*\d{1,3}[\s\-_\.·•・ㆍ∙⋅]*\d{1,4}[\s\-_\.·•・ㆍ∙⋅]*\d{2,4}(?:[\s\-_\.·•・ㆍ∙⋅]*\d{2,4})?/ },
    /* 0으로 시작하는 국내 휴대폰·지역번호 (010-1234-5678 · 010·1234·5678 · 081-234-5678) */
    { k: 'phone_local', re: /(?:^|[^\d])0\d{1,2}[\s\-_\.·•・ㆍ∙⋅]*\d{3,4}[\s\-_\.·•・ㆍ∙⋅]*\d{4}(?:[^\d]|$)/ },
    /* 3~4자리 묶음 전화번호 (123·456·7890 등) */
    { k: 'phone_group', re: /(?:^|[^\d])\d{2,4}[\s\-_\.·•・ㆍ∙⋅]+\d{3,4}[\s\-_\.·•・ㆍ∙⋅]+\d{4}(?:[^\d]|$)/ }
  ];
  /* 구분 기호를 지운 숫자열에서 잡는 패턴 (01012345678 · +66812345678) */
  var COMPACT_RULES = [
    { k: 'phone_compact', re: /(?:^|\D)0\d{8,10}(?:\D|$)/ },
    { k: 'phone_intl_compact', re: /(?:\+|(?:^|\D)00)(?:1|7|20|27|30|31|32|33|34|36|39|40|41|43|44|45|46|47|48|49|51|52|53|54|55|56|57|58|60|61|62|63|64|65|66|81|82|84|86|90|91|92|93|94|95|98|971|972|974|966|965|968|962|961|960|880|94|977|976|998)\d{7,12}(?:\D|$)/ }
  ];
  var CONTACT_RES = [];
  (function () { for (var i = 0; i < RULES.length; i++) CONTACT_RES.push(RULES[i].re); for (var j = 0; j < COMPACT_RULES.length; j++) CONTACT_RES.push(COMPACT_RULES[j].re); })();

  function normalizeText(s) {
    s = String(s == null ? '' : s);
    try { if (s.normalize) s = s.normalize('NFKC'); } catch (e0) { }
    /* NFKC 미지원 환경 폴백 — 전각 숫자·영문 */
    s = s.replace(/[\uFF10-\uFF19\uFF21-\uFF3A\uFF41-\uFF5A]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0xFEE0); });
    return s;
  }
  function compactDigits(s) {
    var n = normalizeText(s);
    return n.replace(/(\d)[\s\u00A0\-\u2010-\u2015_\.·•・ㆍ∙⋅]+(?=\d)/g, '$1');
  }
  function findContact(text) {
    var raw = String(text == null ? '' : text);
    if (!raw) return '';
    var n = normalizeText(raw);
    for (var i = 0; i < RULES.length; i++) { try { if (RULES[i].re.test(n)) return RULES[i].k; } catch (e0) { } }
    var c = compactDigits(raw);
    for (var j = 0; j < COMPACT_RULES.length; j++) { try { if (COMPACT_RULES[j].re.test(c)) return COMPACT_RULES[j].k; } catch (e1) { } }
    return '';
  }
  function contactScore(text) { return !!findContact(text); }
  function contactMsg() {
    try { if (window.jb381 && window.jb381.CONTACT_MSG) return String(window.jb381.CONTACT_MSG); } catch (e0) { }
    return L(T.contactMsg);
  }
  var PUBLIC_FIELDS = ['shopName', 'body', 'city', 'category', 'cardName', 'name', 'description'];
  function validatePublic(f) {
    f = f || {};
    for (var i = 0; i < PUBLIC_FIELDS.length; i++) {
      var k = PUBLIC_FIELDS[i]; if (f[k] == null) continue;
      var hit = findContact(f[k]);
      if (hit) return { ok: false, field: 'contact', match: hit, error: contactMsg() };
    }
    return { ok: true };
  }

  /* =====================================================================
     운영자 전용 비공개 연락처 — 공개 필드와 완전히 분리 저장
     ===================================================================== */
  var LS_PRIVATE = 'jb384_promo_private_v1';
  var PRIVATE_FIELDS = ['instagram', 'openKakao', 'wechat', 'whatsapp', 'phone'];
  var FIELD_LABEL = { instagram: 'fIg', openKakao: 'fKakao', wechat: 'fWechat', whatsapp: 'fWhatsapp', phone: 'fPhone' };
  var FIELD_INPUT_ID = { instagram: 'v381PfIg', openKakao: 'v381PfKakao', wechat: 'v381PfWechat', whatsapp: 'v381PfWhatsapp', phone: 'v381PfPhone' };
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); return true; } catch (e) { return false; } }
  function rawStore() { var o = lsJson(LS_PRIVATE, {}); return (o && typeof o === 'object') ? o : {}; }
  function cleanVal(v) { return String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]/g, '').trim().slice(0, 100); }
  function pickPrivate(f) {
    f = f || {};
    var src = (f.privateContacts && typeof f.privateContacts === 'object') ? f.privateContacts : f;
    var out = {};
    for (var i = 0; i < PRIVATE_FIELDS.length; i++) {
      var k = PRIVATE_FIELDS[i]; var v = cleanVal(src[k]);
      if (v) out[k] = v;
    }
    return out;
  }
  function hasAny(obj) { for (var k in obj) if (Object.prototype.hasOwnProperty.call(obj, k) && obj[k]) return true; return false; }
  function savePrivate(postId, contacts) {
    postId = String(postId || '').trim(); if (!postId) return false;
    var p = pickPrivate(contacts);
    var st = rawStore();
    if (!hasAny(p)) { if (st[postId]) { delete st[postId]; lsSet(LS_PRIVATE, st); } return false; }
    p.at = Date.now();
    st[postId] = p;
    lsSet(LS_PRIVATE, st);
    return true;
  }
  function isOperator() {
    try { if (typeof window.jb347Op === 'function') return !!window.jb347Op(); } catch (e0) { }
    try {
      if (typeof window.jb349DevAllowed === 'function' && !window.jb349DevAllowed()) return false;
      return localStorage.getItem('jb338_test_mode') === 'operator' || !!localStorage.getItem('jb347_admin_key');
    } catch (e1) { return false; }
  }
  function rawPrivate(postId) {
    postId = String(postId || '').trim(); if (!postId) return null;
    var st = rawStore(); var r = st[postId];
    if (!r || typeof r !== 'object') return null;
    var out = {}; var any = false;
    for (var i = 0; i < PRIVATE_FIELDS.length; i++) { var k = PRIVATE_FIELDS[i]; if (r[k]) { out[k] = String(r[k]); any = true; } }
    return any ? out : null;
  }
  /* 일반 사용자 읽기 차단 — 운영자 모드가 아니면 언제나 null */
  function getPrivate(postId) {
    if (!isOperator()) return null;
    return rawPrivate(postId);
  }
  function listPrivate() {
    if (!isOperator()) return null;
    var st = rawStore(); var out = {};
    for (var id in st) { if (Object.prototype.hasOwnProperty.call(st, id)) { var r = rawPrivate(id); if (r) out[id] = r; } }
    return out;
  }
  function hasPrivate(postId) { return !!rawPrivate(postId); }
  function stripPrivate(post) {
    if (!post || typeof post !== 'object') return post;
    var out = {};
    for (var k in post) {
      if (!Object.prototype.hasOwnProperty.call(post, k)) continue;
      if (k === 'privateContacts' || k === 'privateContact' || k === 'private' || k === 'instagram' || k === 'openKakao' || k === 'wechat' || k === 'whatsapp' || k === 'phone') continue;
      out[k] = post[k];
    }
    return out;
  }
  function operatorViewHtml(postId) {
    if (!isOperator()) return '';
    var r = rawPrivate(postId);
    var h = '<div class="v384PrivBox" data-v384-private="' + esc(postId) + '" data-v384-operator="1">' +
      '<div class="v384PrivTag">🔒 ' + esc(t('opBadge')) + '</div>';
    if (!r) { h += '<div class="v384PrivEmpty">' + esc(t('opNone')) + '</div></div>'; return h; }
    for (var i = 0; i < PRIVATE_FIELDS.length; i++) {
      var k = PRIVATE_FIELDS[i]; if (!r[k]) continue;
      h += '<div class="v384PrivRow"><span>' + esc(t(FIELD_LABEL[k])) + '</span><b>' + esc(r[k]) + '</b></div>';
    }
    h += '</div>';
    return h;
  }
  function formFieldsHtml() {
    var h = '<div class="v384PrivSec" id="v384PrivSec">' +
      '<div class="v384PrivHead"><b>🔒 ' + esc(t('privHead')) + '</b><small>' + esc(t('privNote')) + '</small></div>';
    for (var i = 0; i < PRIVATE_FIELDS.length; i++) {
      var k = PRIVATE_FIELDS[i];
      h += '<label class="v381Fld"><span>' + esc(t(FIELD_LABEL[k])) + ' · ' + esc(t('privHead').split(' ')[0]) + '</span>' +
        '<input type="text" id="' + FIELD_INPUT_ID[k] + '" maxlength="100" autocomplete="off" data-v384-priv="' + k + '" placeholder="' + esc(t('privNote')) + '"></label>';
    }
    return h + '</div>';
  }
  function readFormPrivate() {
    var out = {};
    for (var i = 0; i < PRIVATE_FIELDS.length; i++) {
      var k = PRIVATE_FIELDS[i]; var e = el(FIELD_INPUT_ID[k]);
      var v = e ? cleanVal(e.value) : '';
      if (v) out[k] = v;
    }
    return out;
  }
  function clearFormPrivate() {
    for (var i = 0; i < PRIVATE_FIELDS.length; i++) { var e = el(FIELD_INPUT_ID[PRIVATE_FIELDS[i]]); if (e) { try { e.value = ''; } catch (e0) { } } }
  }
  function injectCss() {
    try {
      if (el('v384PromoCss')) return;
      var st = document.createElement('style'); st.id = 'v384PromoCss';
      st.textContent =
        '.v384PrivSec{margin-top:6px;padding:10px 10px 4px;border-radius:14px;border:1.5px dashed #9333ea;background:rgba(147,51,234,.06)}' +
        'html[data-theme="dark"] .v384PrivSec{background:rgba(168,85,247,.12);border-color:#a855f7}' +
        '.v384PrivHead{margin:0 0 8px}' +
        '.v384PrivHead b{display:block;font-size:12.5px;font-weight:900;color:#6b21a8}' +
        'html[data-theme="dark"] .v384PrivHead b{color:#d8b4fe}' +
        '.v384PrivHead small{display:block;margin-top:3px;font-size:10.5px;font-weight:700;color:#5B6472;line-height:1.4;word-break:keep-all}' +
        'html[data-theme="dark"] .v384PrivHead small{color:#AAB3C2}' +
        '.v384PrivBox{margin-top:6px;padding:8px 10px;border-radius:11px;border:1.5px dashed #9333ea;background:rgba(147,51,234,.07)}' +
        'html[data-theme="dark"] .v384PrivBox{background:rgba(168,85,247,.14);border-color:#a855f7}' +
        '.v384PrivTag{font-size:10.5px;font-weight:900;color:#6b21a8;margin-bottom:4px}' +
        'html[data-theme="dark"] .v384PrivTag{color:#d8b4fe}' +
        '.v384PrivRow{display:flex;gap:8px;font-size:12px;font-weight:800;line-height:1.5}' +
        '.v384PrivRow span{flex:0 0 72px;color:#5B6472}' +
        'html[data-theme="dark"] .v384PrivRow span{color:#AAB3C2}' +
        '.v384PrivRow b{flex:1;min-width:0;color:inherit;word-break:break-all}' +
        '.v384PrivEmpty{font-size:11.5px;font-weight:800;color:#6E7686}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  injectCss();

  window.jb384Promo = {
    version: VERSION, T: T, t: t,
    CONTACT_RES: CONTACT_RES, RULES: RULES, COMPACT_RULES: COMPACT_RULES,
    normalizeText: normalizeText, compactDigits: compactDigits,
    contactScore: contactScore, findContact: findContact, validatePublic: validatePublic,
    PRIVATE_FIELDS: PRIVATE_FIELDS, LS_PRIVATE: LS_PRIVATE,
    savePrivate: savePrivate, getPrivate: getPrivate, listPrivate: listPrivate, hasPrivate: hasPrivate,
    pickPrivate: pickPrivate, stripPrivate: stripPrivate, isOperator: isOperator,
    operatorViewHtml: operatorViewHtml, formFieldsHtml: formFieldsHtml, readFormPrivate: readFormPrivate, clearFormPrivate: clearFormPrivate
  };
})();
