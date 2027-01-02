/* =====================================================================
   v376 ⑥ 친구 추가 QR 화면 정리 (modules/v376-qr.js · v347-gems v376-loader 4번째)
     · 제목 「Bee 친구 추가」 → 「친구 추가」 (v363-beechat-add.js T.addTitle)
     · 「내 친구 QR」 배지 완전 삭제 (v374-ui.js decorateFriendQr) — 큰 QR 만 깔끔하게
     · 밀어 보내기 / 당겨 받기 버튼을 QR 위쪽 한 줄에: [↑ 밀어 보내기 ?] [↓ 당겨 받기 ?]
         - 각 ? → 해당 기능만 따로 설명하는 팝업 (#v376AirHelp)
     · 앱 설치 QR 화면은 블루/민트 + 📲 앱 설치 QR 그대로 유지
     · window.jb376Qr = { version, decorate, openHelp, closeHelp, state }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb376Qr) return;
  var VERSION = 376;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang() { var l = 'ko'; try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { } if (l.indexOf('zh') === 0) l = 'zh'; if (LANGS.indexOf(l) < 0) l = 'ko'; return l; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }

  var T = {
    airPush: { ko: '↑ 밀어 보내기', en: '↑ Push to send', ja: '↑ 押して送る', zh: '↑ 上推发送', th: '↑ ดันขึ้นส่ง', vi: '↑ Đẩy gửi', es: '↑ Empujar para enviar', ru:'↑ Нажмите, чтобы отправить' },
    airPull: { ko: '↓ 당겨 받기', en: '↓ Pull to receive', ja: '↓ 引いて受け取る', zh: '↓ 下拉接收', th: '↓ ดึงลงรับ', vi: '↓ Kéo nhận', es: '↓ Tirar para recibir', ru:'↓ Потяните, чтобы получить' },
    helpPushTitle: { ko: '↑ 밀어 보내기', en: '↑ Push to send', ja: '↑ 押して送る', zh: '↑ 上推发送', th: '↑ ดันขึ้นส่ง', vi: '↑ Đẩy gửi', es: '↑ Empujar para enviar', ru:'↑ Нажмите, чтобы отправить' },
    helpPullTitle: { ko: '↓ 당겨 받기', en: '↓ Pull to receive', ja: '↓ 引いて受け取る', zh: '↓ 下拉接收', th: '↓ ดึงลงรับ', vi: '↓ Kéo nhận', es: '↓ Tirar para recibir', ru:'↓ Потяните, чтобы получить' },
    helpPushBody: {
      ko: '내 명함을 위로 밀어 올려 가까이 있는 상대에게 보내요. 상대가 아래로 당겨 받으면 내 명함이 나타나요. 보낸 명함은 60초 동안 유지돼요.',
      en: 'Swipe up to push your card to someone nearby. When they pull down, your card appears. The pushed card stays for 60 seconds.',
      ja: '自分の名刺を上に押し上げて近くの人へ送ります。相手が下に引くと名刺が表示されます。送った名刺は60秒間保持されます。',
      zh: '向上推把你的名片发给附近的人。对方下拉就会出现你的名片。发出的名片保留 60 秒。',
      th: 'ดันนามบัตรขึ้นเพื่อส่งให้คนใกล้ๆ เมื่ออีกฝ่ายดึงลง นามบัตรจะปรากฏขึ้น นามบัตรที่ส่งจะอยู่ 60 วินาที',
      vi: 'Đẩy lên để gửi danh thiếp cho người ở gần. Khi họ kéo xuống, danh thiếp của bạn sẽ hiện ra. Danh thiếp gửi đi giữ 60 giây.',
      es: 'Desliza hacia arriba para enviar tu tarjeta a alguien cercano. Cuando la otra persona tira hacia abajo, aparece tu tarjeta. La tarjeta enviada dura 60 segundos.', ru:'Проведите пальцем вверх, чтобы передать карту кому-то поблизости. Когда они опускаются, появляется ваша карта. Вставленная карта остается на месте 60 секунд.'
    },
    helpPullBody: {
      ko: '가까이 있는 상대가 밀어 보낸 명함을 아래로 당겨 받아요. 받은 명함은 [친구 추가] 또는 [명함첩 저장]을 눌러야 저장돼요.',
      en: 'Pull down to receive a card pushed by someone nearby. A received card is saved only when you tap [Add friend] or [Save to wallet].',
      ja: '近くの人が押して送った名刺を下に引いて受け取ります。受け取った名刺は［友だち追加］または［名刺入れに保存］を押したときだけ保存されます。',
      zh: '下拉接收附近的人上推发来的名片。收到的名片要按［加好友］或［保存到名片夹］才会保存。',
      th: 'ดึงลงเพื่อรับนามบัตรที่คนใกล้ๆ ดันส่งมา นามบัตรที่รับจะถูกบันทึกเมื่อกด [เพิ่มเพื่อน] หรือ [บันทึกในกระเป๋า] เท่านั้น',
      vi: 'Kéo xuống để nhận danh thiếp người ở gần đẩy tới. Danh thiếp nhận được chỉ lưu khi bấm [Kết bạn] hoặc [Lưu vào ví].',
      es: 'Tira hacia abajo para recibir una tarjeta empujada por alguien cercano. Solo se guarda al tocar [Añadir amigo] o [Guardar en cartera].', ru:'Потяните вниз, чтобы получить карту, сдвинутую кем-то поблизости. Полученная карта сохраняется только при нажатии [Добавить друга] или [Сохранить в кошелек].'
    },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' }
  };
  function t(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }

  /* ---------- 밀기·당기기 한 줄 버튼 (QR 위쪽) ---------- */
  function decorateAirRow() {
    try {
      var card = el('v347AirCard'); if (!card) return false;
      var pane = el('v363PaneQr'); if (!pane || !pane.contains ? false : !pane.contains(card)) { /* 이동 전에도 계속 */ }
      var qcard = el('v363QrCard') || (pane ? pane.querySelector('.v363-qrcard') : null);
      var qframe = qcard ? qcard.querySelector('.v363-qrframe') : null;
      if (qcard && qframe && card.parentNode !== qcard) qcard.insertBefore(card, qframe);
      card.setAttribute('data-v376-airrow', '1');
      var head = card.querySelector('.v347airHead'); if (head) head.style.display = 'none';
      var ps = card.querySelectorAll('p'); for (var i = 0; i < ps.length; i++) ps[i].style.display = 'none';
      var btns = card.querySelector('.v347airBtns');
      var push = el('v347AirPushBtn'), pull = el('v347AirPullBtn');
      if (push) push.textContent = t('airPush');
      if (pull) pull.textContent = t('airPull');
      if (btns && push && pull && btns.getAttribute('data-v376-grp') !== '1') {
        try { btns.innerHTML = ''; } catch (e0) { }
        var g1 = document.createElement('span'); g1.className = 'v376AirGrp';
        var q1 = document.createElement('button'); q1.type = 'button'; q1.className = 'v376AirQ'; q1.setAttribute('data-v376-airhelp', 'push'); q1.setAttribute('aria-label', t('helpPushTitle')); q1.textContent = '?';
        g1.appendChild(push); g1.appendChild(q1);
        var g2 = document.createElement('span'); g2.className = 'v376AirGrp';
        var q2 = document.createElement('button'); q2.type = 'button'; q2.className = 'v376AirQ'; q2.setAttribute('data-v376-airhelp', 'pull'); q2.setAttribute('aria-label', t('helpPullTitle')); q2.textContent = '?';
        g2.appendChild(pull); g2.appendChild(q2);
        btns.appendChild(g1); btns.appendChild(g2);
        btns.setAttribute('data-v376-grp', '1');
      }
      return true;
    } catch (e) { return false; }
  }
  function decorate() {
    try {
      var pane = el('v363PaneQr'); if (!pane) return false;
      if (!pane.offsetParent) return false;
      /* 「내 친구 QR」 배지 제거 (v374 빌드 잔존분 방어) */
      var olds = pane.querySelectorAll('.v374QrBadge.friend,#v374FriendQrBadge');
      for (var i = 0; i < olds.length; i++) { try { if (olds[i].parentNode) olds[i].parentNode.removeChild(olds[i]); } catch (e0) { } }
      decorateAirRow();
      return true;
    } catch (e) { return false; }
  }

  /* ---------- ? 도움말 팝업 ---------- */
  function ensureHelp() {
    var m = el('v376AirHelp'); if (m) return m;
    m = document.createElement('div'); m.id = 'v376AirHelp'; m.className = 'v376AhOv'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v376AhCard"><b id="v376AhTitle"></b><p id="v376AhBody"></p><button type="button" id="v376AhClose"></button></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeHelp(); } catch (e0) { } });
    el('v376AhClose').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeHelp(); });
    return m;
  }
  function openHelp(kind) {
    try {
      var m = ensureHelp();
      var k = (kind === 'pull') ? 'pull' : 'push';
      el('v376AhTitle').textContent = t(k === 'pull' ? 'helpPullTitle' : 'helpPushTitle');
      el('v376AhBody').textContent = t(k === 'pull' ? 'helpPullBody' : 'helpPushBody');
      el('v376AhClose').textContent = t('close');
      m.hidden = false;
      hap('tap');
      return true;
    } catch (e) { return false; }
  }
  function closeHelp() { var m = el('v376AirHelp'); if (m) m.hidden = true; return true; }

  function wireHelp() {
    if (window.__v376AirHelpWire) return; window.__v376AirHelpWire = true;
    document.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        var b = tg.closest('[data-v376-airhelp]'); if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        openHelp(b.getAttribute('data-v376-airhelp'));
      } catch (e) { }
    }, true);
    document.addEventListener('keydown', function (ev) {
      try { if (ev && (ev.key === 'Escape' || ev.keyCode === 27)) { var m = el('v376AirHelp'); if (m && !m.hidden) closeHelp(); } } catch (e) { }
    });
  }

  function injectCss() {
    try {
      if (el('v376QrCss')) return;
      var st = document.createElement('style'); st.id = 'v376QrCss';
      st.textContent =
        /* 밀기·당기기 한 줄 — QR 위쪽 (노란 QR 카드 안) */
        '#v363QrCard #v347AirCard{background:rgba(255,255,255,.55);border:1.5px solid #E6C55C;border-radius:13px;margin:0 auto 9px;padding:5px 6px;color:#2B2110;box-shadow:none}' +
        '#v363QrCard #v347AirCard > b,#v363QrCard #v347AirCard > p{display:none !important}' +
        '#v363QrCard #v347AirCard .v347airHint{display:none !important}' +
        '#v363QrCard #v347AirCard .v347airBtns{display:flex;gap:6px;margin:0}' +
        '#v363QrCard #v347AirCard .v347airBtns > button{flex:1 1 auto}' +
        '.v376AirGrp{flex:1 1 0;min-width:0;display:flex;align-items:center;gap:3px}' +
        '.v376AirGrp > button:first-child{flex:1 1 auto;min-width:0;min-height:36px;padding:4px 4px;border-radius:10px;border:1.5px solid #E2C66A;background:#FFFDF4;color:#2B2110;font-family:inherit;font-size:11px;font-weight:900;line-height:1.15;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v376AirGrp > button:first-child:active{transform:scale(.96)}' +
        '.v376AirQ{flex:none;width:27px;min-width:27px;height:27px;min-height:27px !important;padding:0 !important;border-radius:50% !important;font-size:11.5px !important;font-weight:900;border:1.5px solid #B58A00 !important;background:#FFD43B !important;color:#2B2110 !important;line-height:1;cursor:pointer}' +
        'html[data-theme="dark"] #v363QrCard #v347AirCard{background:rgba(255,255,255,.72)}' +
        '@media (max-width:340px){.v376AirGrp > button:first-child{font-size:10px}}' +
        /* ? 도움말 팝업 */
        '.v376AhOv{position:fixed;inset:0;z-index:190000;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(8,10,16,.6);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v376AhOv[hidden]{display:none !important}' +
        '.v376AhCard{width:min(360px,100%);box-sizing:border-box;border-radius:18px;padding:17px 16px 14px;background:#fff;color:#111318;box-shadow:0 18px 50px rgba(0,0,0,.4)}' +
        'html[data-theme="dark"] .v376AhCard{background:#1B1F28;color:#F2F4F8}' +
        '.v376AhCard b{display:block;font-size:15.5px;font-weight:900;margin:0 0 8px}' +
        '.v376AhCard p{margin:0 0 13px;font-size:12.5px;font-weight:700;line-height:1.55;color:var(--sub,#475569);word-break:keep-all}' +
        '.v376AhCard button{width:100%;min-height:44px;border-radius:13px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { wireHelp(); } catch (e1) { }
    try { decorate(); } catch (e2) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } decorate(); }, 480); } catch (e3) { }
  }
  window.jb376Qr = { version: VERSION, T: T, t: t, decorate: decorate, decorateAirRow: decorateAirRow, openHelp: openHelp, closeHelp: closeHelp };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
