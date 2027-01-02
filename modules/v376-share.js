/* =====================================================================
   v376 ④ 명함 지갑 롱프레스 빠른 전송 (modules/v376-share.js · v347-gems v376-loader 3번째)
     · #v373WalletList 의 아무 명함이나 꾹 누르면(520ms · long 햅틱) 전송 시트 오픈 (일반 탭 = 상세 보기 유지)
     · 맨 위 강조: 🐝 BeeChat으로 보내기 — BeeChat 대화방/친구 고르기 → 기존 BeeChat 전송 연결
     · 하단: 카카오톡 · LINE · 기타 앱 공유(ACTION_SEND) · 복사
         - Android: AndroidBridge.shareToApp(pkg, text, title) (com.kakao.talk · jp.naver.line.android) · AndroidBridge.shareText
         - 해당 앱 미설치/웹: Web Share(navigator.share) → 복사 폴백
     · window.jb376Share = { version, open, close, text, shareVia, openBeePick, sendBee, state }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb376Share) return;
  var VERSION = 376;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang() { var l = 'ko'; try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { } if (l.indexOf('zh') === 0) l = 'zh'; if (LANGS.indexOf(l) < 0) l = 'ko'; return l; }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s) { try { return document.querySelector(s); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (window.jb372 && typeof window.jb372.queueToast === 'function') { window.jb372.queueToast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e2) { }
  }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }
  function C() { return window.jb373Card || null; }
  function B() { return window.jb358Card || null; }

  var T = {
    sheetTitle: { ko: '명함 보내기', en: 'Send card', ja: '名刺を送る', zh: '发送名片', th: 'ส่งนามบัตร', vi: 'Gửi danh thiếp', es: 'Enviar tarjeta', ru:'Отправить карту' },
    bee: { ko: '🐝 BeeChat으로 보내기', en: '🐝 Send via BeeChat', ja: '🐝 BeeChatで送る', zh: '🐝 通过 BeeChat 发送', th: '🐝 ส่งทาง BeeChat', vi: '🐝 Gửi qua BeeChat', es: '🐝 Enviar por BeeChat', ru:'🐝 Отправить через BeeChat' },
    kakao: { ko: '💬 카카오톡', en: '💬 KakaoTalk', ja: '💬 カカオトーク', zh: '💬 KakaoTalk', th: '💬 KakaoTalk', vi: '💬 KakaoTalk', es: '💬 KakaoTalk', ru:'💬 КакаоОбсуждение' },
    line: { ko: '🟢 LINE', en: '🟢 LINE', ja: '🟢 LINE', zh: '🟢 LINE', th: '🟢 LINE', vi: '🟢 LINE', es: '🟢 LINE', ru:'🟢 ЛИНИЯ' },
    other: { ko: '📤 기타 앱 공유', en: '📤 Share to other apps', ja: '📤 他のアプリで共有', zh: '📤 分享到其他应用', th: '📤 แชร์ไปแอปอื่น', vi: '📤 Chia sẻ ứng dụng khác', es: '📤 Compartir a otras apps', ru:'📤 Поделитесь с другими приложениями' },
    copy: { ko: '📋 복사', en: '📋 Copy', ja: '📋 コピー', zh: '📋 复制', th: '📋 คัดลอก', vi: '📋 Sao chép', es: '📋 Copiar', ru:'📋 Копировать' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    copied: { ko: '명함을 복사했어요', en: 'Card copied', ja: '名刺をコピーしました', zh: '已复制名片', th: 'คัดลอกนามบัตรแล้ว', vi: 'Đã sao chép danh thiếp', es: 'Tarjeta copiada', ru:'Карта скопирована' },
    noApp: { ko: '앱이 없어 다른 앱 공유로 열어요', en: 'App not installed — opening share sheet', ja: 'アプリがないため共有シートで開きます', zh: '未安装应用，改用分享面板', th: 'ไม่มีแอป — เปิดแชร์แทน', vi: 'Chưa cài ứng dụng — mở chia sẻ', es: 'App no instalada — abriendo compartir', ru:'Приложение не установлено — открываю общий лист' },
    sharing: { ko: '공유 시트를 열었어요', en: 'Share sheet opened', ja: '共有シートを開きました', zh: '已打开分享面板', th: 'เปิดหน้าต่างแชร์แล้ว', vi: 'Đã mở bảng chia sẻ', es: 'Panel de compartir abierto', ru:'Лист обмена открыт' },
    sent: { ko: '명함을 보냈어요', en: 'Card sent', ja: '名刺を送りました', zh: '已发送名片', th: 'ส่งนามบัตรแล้ว', vi: 'Đã gửi danh thiếp', es: 'Tarjeta enviada', ru:'Карта отправлена' },
    pickTitle: { ko: 'BeeChat에서 보낼 곳', en: 'Send to BeeChat', ja: 'BeeChatの送信先', zh: '在 BeeChat 中选择', th: 'เลือกที่ส่งใน BeeChat', vi: 'Gửi tới BeeChat', es: 'Enviar a BeeChat', ru:'Отправить в BeeChat' },
    pickEmpty: { ko: 'BeeChat에 보낼 친구나 대화방이 없어요', en: 'No BeeChat rooms or friends yet', ja: 'BeeChatに送信先がありません', zh: 'BeeChat 里还没有好友或对话', th: 'ยังไม่มีห้องหรือเพื่อนใน BeeChat', vi: 'Chưa có phòng hay bạn trong BeeChat', es: 'Aún no hay salas ni amigos en BeeChat', ru:'Пока нет ни комнат BeeChat, ни друзей.' },
    pickRoom: { ko: '대화방', en: 'Chat', ja: 'トーク', zh: '对话', th: 'แชท', vi: 'Trò chuyện', es: 'Chat', ru:'Чат' },
    pickFriend: { ko: '친구', en: 'Friend', ja: '友だち', zh: '好友', th: 'เพื่อน', vi: 'Bạn', es: 'Amigo', ru:'Друг' },
    sendFail: { ko: '보내지 못했어요 · BeeChat을 열어 다시 시도해 주세요', en: 'Could not send · open BeeChat and try again', ja: '送信できません · BeeChatを開いて再試行してください', zh: '发送失败 · 请打开 BeeChat 重试', th: 'ส่งไม่ได้ · เปิด BeeChat แล้วลองใหม่', vi: 'Không gửi được · mở BeeChat và thử lại', es: 'No se pudo enviar · abre BeeChat e inténtalo de nuevo', ru:'Не удалось отправить · откройте BeeChat и повторите попытку.' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) for (var v in vars) if (Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v]));
    return s;
  }

  var CUR = null, OPEN = false;

  function entryText(e) {
    try {
      var c = C();
      var txt = (c && typeof c.cardToText === 'function') ? c.cardToText(e || {}) : '';
      var link = '';
      try { if (B() && typeof B().inviteLink === 'function') link = String(B().inviteLink() || ''); } catch (e0) { }
      if (link && txt.indexOf(link) < 0) txt += '\n' + link;
      return txt;
    } catch (e) { return ''; }
  }
  function copyText(s) {
    s = String(s == null ? '' : s);
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(s); return true; } } catch (e0) { }
    try { var A = window.AndroidNative; if (A && typeof A.copyText === 'function' && A.copyText(s)) return true; } catch (e1) { }
    try { var Bg = window.AndroidBridge; if (Bg && typeof Bg.copyText === 'function' && Bg.copyText(s)) return true; } catch (e2) { }
    try {
      var ta = document.createElement('textarea'); ta.value = s; ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
      (document.body || document.documentElement).appendChild(ta); ta.focus(); ta.select();
      var ok = false; try { ok = document.execCommand('copy'); } catch (e3) { ok = false; }
      if (ta.parentNode) ta.parentNode.removeChild(ta);
      return ok;
    } catch (e4) { return false; }
  }

  /* ---------- 공유 ---------- */
  function shareVia(kind, entry) {
    var e = entry || CUR || {};
    var text = entryText(e);
    var title = (e.name || 'June bee') + ' · June bee';
    if (!text) return 'empty';
    if (kind === 'copy') { copyText(text); toast(t('copied')); hap('tap'); return 'copy'; }
    var Bg = window.AndroidBridge || null;
    if (kind === 'kakao' || kind === 'line') {
      var pkg = (kind === 'kakao') ? 'com.kakao.talk' : 'jp.naver.line.android';
      try {
        if (Bg && typeof Bg.shareToApp === 'function') {
          var r = String(Bg.shareToApp(pkg, text, title) || '');
          if (r === 'ok') { toast(t('sharing')); hap('tap'); return 'ok'; }
          if (r === 'noapp') { toast(t('noApp')); /* 공유 시트로 폴백 */ }
        }
      } catch (e0) { }
      return shareVia('other', e);
    }
    /* 기타 앱 공유 (ACTION_SEND) */
    try {
      if (Bg && typeof Bg.shareText === 'function') {
        var r2 = String(Bg.shareText(text, title) || '');
        if (r2 === 'ok') { toast(t('sharing')); hap('tap'); return 'ok'; }
      }
    } catch (e1) { }
    /* 웹 공유 */
    try {
      if (navigator && typeof navigator.share === 'function') {
        var pr = navigator.share({ title: title, text: text });
        if (pr && pr.catch) pr.catch(function () { });
        toast(t('sharing')); hap('tap'); return 'web-share';
      }
    } catch (e2) { }
    copyText(text); toast(t('copied')); hap('tap');
    return 'copy-fallback';
  }

  /* ---------- BeeChat 전송 ---------- */
  function waitAndSend(text, tries) {
    tries = tries || 0;
    var st = (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null;
    var inp = el('ch3Input');
    if (inp && st && st.view === 'room' && inp.offsetParent !== null) {
      inp.value = text;
      try { inp.dispatchEvent(new Event('input', { bubbles: true })); } catch (e0) { }
      var sb = qs('#ch3App .ch3-send');
      if (sb) { sb.click(); toast(t('sent')); hap('tap'); return true; }
    }
    if (tries < 45) { setTimeout(function () { waitAndSend(text, tries + 1); }, 120); return false; }
    toast(t('sendFail'));
    return false;
  }
  function sendBee(target, entry) {
    try {
      var e = entry || CUR || {};
      var text = entryText(e);
      if (!text) return false;
      var M = window.JB_CH3_MESSENGER;
      if (!M) { toast(t('sendFail')); return false; }
      closeSheet(); closeBeePick();
      try { var app = el('ch3App'); if (app && app.hidden && typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'chats' }); } catch (e0) { }
      var tg = target || {};
      var go = function () {
        try {
          if (tg.roomId && typeof M.openRoomById === 'function') { Promise.resolve(M.openRoomById(tg.roomId)).then(function () { waitAndSend(text, 0); }, function () { waitAndSend(text, 0); }); return true; }
          if (tg.userId && typeof M.openDmWith === 'function') { Promise.resolve(M.openDmWith(tg.userId)).then(function () { waitAndSend(text, 0); }, function () { waitAndSend(text, 0); }); return true; }
        } catch (e1) { }
        toast(t('sendFail'));
        return false;
      };
      setTimeout(go, 250);
      return true;
    } catch (err) { return false; }
  }
  function openBeePick(entry) {
    try {
      if (entry) CUR = entry;
      var M = window.JB_CH3_MESSENGER;
      var st = (M && M.getState) ? M.getState() : null;
      var rooms = (st && st.rooms) || [];
      var friends = (st && st.friends) || [];
      closeSheet();
      var m = ensureBeePick(); m.hidden = false;
      el('v376BpTitle').textContent = t('pickTitle');
      var h = '';
      if (rooms.length) {
        h += '<div class="v376BpSec">' + esc(t('pickRoom')) + ' (' + rooms.length + ')</div>';
        for (var i = 0; i < rooms.length; i++) {
          var r = rooms[i] || {};
          h += '<button type="button" class="v376BpRow" data-v376-bee-room="' + esc(r.roomId || '') + '" data-v376-bee-type="' + esc(r.type || 'dm') + '">' +
            '<span class="v376BpAv">' + esc(String(r.name || '?').replace(/^@/, '').slice(0, 1)) + '</span>' +
            '<span class="v376BpName">' + esc(r.name || '?') + '</span><i>' + (r.type === 'group' ? '👥' : '💬') + '</i></button>';
        }
      }
      if (friends.length) {
        h += '<div class="v376BpSec">' + esc(t('pickFriend')) + ' (' + friends.length + ')</div>';
        for (var j = 0; j < friends.length; j++) {
          var f = friends[j] || {};
          h += '<button type="button" class="v376BpRow" data-v376-bee-uid="' + esc(f.userId || '') + '">' +
            '<span class="v376BpAv">' + esc(String(f.nickname || '?').slice(0, 1)) + '</span>' +
            '<span class="v376BpName">' + esc(f.nickname || '?') + (f.handle ? ' <small>@' + esc(String(f.handle).replace(/^@/, '')) + '</small>' : '') + '</span><i>🐝</i></button>';
        }
      }
      if (!h) h = '<div class="v376BpEmpty">' + esc(t('pickEmpty')) + '</div>';
      el('v376BpList').innerHTML = h;
      return true;
    } catch (e) { return false; }
  }
  function ensureBeePick() {
    var m = el('v376BeePick'); if (m) return m;
    m = document.createElement('div'); m.id = 'v376BeePick'; m.className = 'v376Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v376Sheet"><div class="v376SHead"><b id="v376BpTitle"></b><button type="button" id="v376BpX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div class="v376BpList" id="v376BpList"></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeBeePick(); } catch (e0) { } });
    el('v376BpX').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeBeePick(); });
    el('v376BpList').addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var rb = tg.closest('[data-v376-bee-room]');
        if (rb) { ev.preventDefault(); sendBee({ roomId: rb.getAttribute('data-v376-bee-room') }); return; }
        var ub = tg.closest('[data-v376-bee-uid]');
        if (ub) { ev.preventDefault(); sendBee({ userId: ub.getAttribute('data-v376-bee-uid') }); return; }
      } catch (e1) { }
    }, false);
    return m;
  }
  function closeBeePick() { var m = el('v376BeePick'); if (m) m.hidden = true; return true; }

  /* ---------- 전송 시트 ---------- */
  function ensureSheet() {
    var m = el('v376SendSheet'); if (m) return m;
    m = document.createElement('div'); m.id = 'v376SendSheet'; m.className = 'v376Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v376Sheet" role="document">' +
      '<div class="v376SHead"><b id="v376SsTitle"></b><button type="button" id="v376SsX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div class="v376SsPrev" id="v376SsPrev"></div>' +
      '<button type="button" class="v376SsBee" id="v376SendBee"></button>' +
      '<div class="v376SsGrid">' +
        '<button type="button" data-v376-share="kakao" id="v376SendKakao"></button>' +
        '<button type="button" data-v376-share="line" id="v376SendLine"></button>' +
        '<button type="button" data-v376-share="other" id="v376SendOther"></button>' +
        '<button type="button" data-v376-share="copy" id="v376SendCopy"></button>' +
      '</div>' +
      '<button type="button" class="v376SsClose" id="v376SendClose"></button>' +
    '</div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeSheet(); } catch (e0) { } });
    el('v376SsX').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeSheet(); });
    el('v376SendClose').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeSheet(); });
    el('v376SendBee').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } openBeePick(CUR); });
    m.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var sb = tg.closest('[data-v376-share]'); if (!sb) return;
        ev.preventDefault(); ev.stopPropagation();
        var k = sb.getAttribute('data-v376-share');
        if (k === 'copy') { shareVia('copy', CUR); return; }
        shareVia(k, CUR);
        if (k === 'kakao' || k === 'line' || k === 'other') closeSheet();
      } catch (e1) { }
    }, false);
    return m;
  }
  function openSheet(entryOrId) {
    try {
      var e = (typeof entryOrId === 'string') ? ((C() && C().walletGet) ? C().walletGet(entryOrId) : null) : entryOrId;
      if (!e) return false;
      CUR = e; OPEN = true;
      var m = ensureSheet();
      el('v376SsTitle').textContent = t('sheetTitle') + ' · ' + (e.name || e.company || '');
      el('v376SsPrev').innerHTML = (C() && C().cardHtml) ? C().cardHtml(e, { attr: ' data-v376-sscard="1"' }) : '';
      el('v376SendBee').textContent = t('bee');
      el('v376SendKakao').textContent = t('kakao');
      el('v376SendLine').textContent = t('line');
      el('v376SendOther').textContent = t('other');
      el('v376SendCopy').textContent = t('copy');
      el('v376SendClose').textContent = t('close');
      el('v376SsX').setAttribute('aria-label', t('close'));
      m.hidden = false;
      return true;
    } catch (err) { return false; }
  }
  function closeSheet() { OPEN = false; var m = el('v376SendSheet'); if (m) m.hidden = true; return true; }

  /* ---------- 명함 지갑 롱프레스 ---------- */
  var LP = { timer: 0, item: null, x0: 0, y0: 0, fired: false, firedEl: null, at: 0 };
  function cancelLp() {
    try { clearTimeout(LP.timer); } catch (e0) { }
    if (LP.item) { try { LP.item.classList.remove('v376Pressing'); } catch (e1) { } }
    LP.item = null; LP.timer = 0;
  }
  function wireLongPress() {
    if (window.__v376LpWire) return; window.__v376LpWire = true;
    document.addEventListener('pointerdown', function (ev) {
      try {
        if (!ev || (ev.pointerType === 'mouse' && ev.button !== 0)) return;
        var tg = ev.target; if (!tg || !tg.closest) return;
        var item = tg.closest('#v373WalletList .v373wItem'); if (!item) return;
        if (tg.closest('.v373wDel,.v374wFav,.v374wCall')) return;
        cancelLp();
        LP.item = item; LP.x0 = ev.clientX; LP.y0 = ev.clientY; LP.fired = false;
        LP.timer = setTimeout(function () {
          try {
            if (!LP.item) return;
            LP.fired = true; LP.at = Date.now(); LP.firedEl = LP.item;
            LP.item.classList.add('v376Pressing');
            hap('long');
            openSheet(LP.item.getAttribute('data-v373-witem'));
          } catch (e0) { }
        }, 520);
      } catch (e) { cancelLp(); }
    }, true);
    document.addEventListener('pointermove', function (ev) {
      try {
        if (!LP.item) return;
        if (Math.abs(ev.clientX - LP.x0) > 12 || Math.abs(ev.clientY - LP.y0) > 12) cancelLp();
      } catch (e) { }
    }, true);
    document.addEventListener('pointerup', function () { cancelLp(); }, true);
    document.addEventListener('pointercancel', function () { cancelLp(); }, true);
    document.addEventListener('click', function (ev) {
      try {
        /* 롱프레스 직후 같은 명함에서 발생하는 click 한 번만 억제 (시트 버튼 클릭은 막지 않는다) */
        if (LP.fired) {
          var tg0 = ev && ev.target;
          var same = !!(LP.firedEl && tg0 && LP.firedEl.contains && LP.firedEl.contains(tg0));
          LP.fired = false; LP.firedEl = null;
          if (same && (Date.now() - LP.at) < 900) { ev.preventDefault(); ev.stopPropagation(); }
        }
      } catch (e) { }
    }, true);
    document.addEventListener('contextmenu', function (ev) {
      try {
        var tg = ev && ev.target; if (tg && tg.closest && tg.closest('#v373WalletList .v373wItem')) ev.preventDefault();
      } catch (e) { }
    }, true);
    document.addEventListener('keydown', function (ev) {
      try {
        if (ev && (ev.key === 'Escape' || ev.keyCode === 27)) {
          var b = el('v376BeePick'); if (b && !b.hidden) { closeBeePick(); return; }
          var s = el('v376SendSheet'); if (s && !s.hidden) closeSheet();
        }
      } catch (e) { }
    });
  }

  function injectCss() {
    try {
      if (el('v376ShareCss')) return;
      var st = document.createElement('style'); st.id = 'v376ShareCss';
      st.textContent =
        '#v373WalletList .v373wItem{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}' +
        '#v373WalletList .v373wItem.v376Pressing{box-shadow:0 0 0 2px #F59E0B,0 6px 18px rgba(0,0,0,.2);transform:scale(.985)}' +
        '.v376Ov{position:fixed;inset:0;z-index:185000;display:flex;align-items:flex-end;justify-content:center;padding:0;background:rgba(8,10,16,.62);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v376Ov[hidden]{display:none !important}' +
        '.v376Sheet{width:100%;max-width:440px;max-height:88dvh;overflow-y:auto;border-radius:22px 22px 0 0;background:var(--card,#fff);color:var(--ink,#0f172a);padding:12px 14px calc(14px + env(safe-area-inset-bottom,0px));box-shadow:0 -12px 40px rgba(0,0,0,.35);box-sizing:border-box;display:flex;flex-direction:column;gap:9px}' +
        'html[data-theme="dark"] .v376Sheet{background:#1B1F28;color:#F2F4F8}' +
        '.v376SHead{display:flex;align-items:center;gap:8px}' +
        '.v376SHead b{flex:1;min-width:0;font-size:15px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v376SHead button{flex:none;width:32px;height:32px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:transparent;color:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v376SsPrev .v373Card{max-width:230px;margin:0 auto;box-shadow:0 6px 16px rgba(0,0,0,.2)}' +
        '.v376SsBee{width:100%;min-height:54px;border-radius:16px;border:2px solid #2B2110;background:linear-gradient(135deg,#FFE066,#FFC62E 60%,#F5A524);color:#1A1200;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer;box-shadow:0 4px 14px rgba(245,165,36,.4)}' +
        '.v376SsBee:active{transform:scale(.98)}' +
        '.v376SsGrid{display:grid;grid-template-columns:1fr 1fr;gap:7px}' +
        '.v376SsGrid button{min-height:46px;border-radius:13px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v376SsGrid button{background:#242A36;border-color:#3B4354}' +
        '.v376SsGrid button:active{transform:scale(.97)}' +
        '.v376SsClose{width:100%;min-height:42px;border-radius:13px;border:1.5px solid transparent;background:transparent;color:var(--sub,#64748b);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v376BpList{display:flex;flex-direction:column;gap:5px;max-height:58dvh;overflow-y:auto}' +
        '.v376BpSec{margin:6px 2px 2px;font-size:11px;font-weight:900;color:var(--sub,#64748b)}' +
        '.v376BpRow{display:flex;align-items:center;gap:9px;width:100%;min-height:48px;padding:5px 8px;border-radius:13px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;cursor:pointer;text-align:left}' +
        '.v376BpRow .v376BpAv{flex:none;width:34px;height:34px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:#FFE9A8;color:#4A3600;font-size:13px;font-weight:900}' +
        '.v376BpRow .v376BpName{flex:1;min-width:0;font-size:13px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v376BpRow .v376BpName small{font-weight:700;color:var(--sub,#64748b);font-size:11px}' +
        '.v376BpRow i{font-style:normal;font-size:14px}' +
        '.v376BpEmpty{padding:18px 6px;text-align:center;font-size:12.5px;font-weight:800;color:var(--sub,#64748b)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { wireLongPress(); } catch (e1) { }
  }
  window.jb376Share = {
    version: VERSION, T: T, t: t,
    open: openSheet, close: closeSheet, text: entryText, shareVia: shareVia,
    openBeePick: openBeePick, closeBeePick: closeBeePick, sendBee: sendBee,
    state: function () { return { open: OPEN, cur: CUR }; }
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
