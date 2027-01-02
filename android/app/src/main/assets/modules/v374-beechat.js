/* =====================================================================
   v374 🐝 BeeChat — 알림음 2종 선택 · 전송 버튼 애니메이션/1탭 · 라인 SVG 마이크 ·
                    프로필 사진 라이트박스 · 내 연락처 보내기 피드백 · 번역 전화 다이얼 셸
     · 알림음: '비챗~'(기본 · beechat_v3_clean.mp3) / '왔어!'(beechat_v3_wasseo.mp3) — 채널 beechat_sound_v3 / beechat_sound_v3_wasseo
     · window.jb374Beep = { version, sound, preview, dialer, lightbox }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb374Beep) return;
  var VERSION = 374;
  var LS_SOUND = 'jb_beechat_notif_sound_v1';
  var T = {
    sndTitle: { ko: '알림음', en: 'Notification sound', ja: '通知音', zh: '通知音', th: 'เสียงแจ้งเตือน', vi: 'Âm thanh thông báo', es: 'Sonido de notificación', ru:'Звук уведомления' },
    sndClean: { ko: '비챗~', en: 'Bi-chat~', ja: 'ビーチャッ~', zh: '比聊~', th: 'บีแชท~', vi: 'Bi-chat~', es: 'Bi-chat~', ru:'Би-чат~' },
    sndWasseo: { ko: '왔어!', en: 'Wasseo!', ja: '来たよ!', zh: '来了!', th: 'มาแล้ว!', vi: 'Đến rồi!', es: '¡Llegó!', ru:'Вассео!' },
    sndSaved: { ko: '알림음을 바꿨어요', en: 'Notification sound changed', ja: '通知音を変更しました', zh: '已切换通知音', th: 'เปลี่ยนเสียงแจ้งเตือนแล้ว', vi: 'Đã đổi âm thanh thông báo', es: 'Sonido cambiado', ru:'Звук уведомлений изменен' },
    contactSent: { ko: '내 연락처를 보냈어요', en: 'Sent your contact', ja: '連絡先を送りました', zh: '已发送我的联系方式', th: 'ส่งข้อมูลติดต่อแล้ว', vi: 'Đã gửi liên hệ của bạn', es: 'Contacto enviado', ru:'Отправил ваш контакт' },
    dialerTitle: { ko: '번역 전화 다이얼', en: 'Translated call dialer', ja: '翻訳電話ダイヤル', zh: '翻译电话拨号', th: 'แป้นโทรแปลภาษา', vi: 'Bàn phím gọi dịch', es: 'Marcador con traducción', ru:'Переведенный номеронабиратель' },
    ticket: { ko: '통화 티켓', en: 'Call tickets', ja: '通話チケット', zh: '通话券', th: 'คูปองโทร', vi: 'Vé gọi', es: 'Tickets de llamada', ru:'Билеты на звонки' },
    soonCall: { ko: '현지어 실시간 번역 전화 · 곧 열릴 예정이에요 (준비 중)', en: 'Live translated call · coming soon', ja: '現地語のリアルタイム翻訳通話 · 近日公開予定です（準備中）', zh: '当地语言实时翻译通话 · 即将推出（筹备中）', th: 'โทรแปลภาษาเรียลไทม์ · เร็ว ๆ นี้ (กำลังเตรียม)', vi: 'Gọi dịch trực tiếp · sắp ra mắt (đang chuẩn bị)', es: 'Llamada traducida en vivo · muy pronto (en preparación)', ru:'Звонок в прямом эфире · скоро будет' },
    dialHint: { ko: '번호를 누르거나 저장된 명함을 눌러 바로 걸어요', en: 'Type a number or tap a saved card to call', ja: '番号を押すか保存した名刺をタップして発信', zh: '输入号码或点按已保存的名片拨打', th: 'พิมพ์หมายเลขหรือแตะนามบัตรที่บันทึกไว้เพื่อโทร', vi: 'Nhập số hoặc chạm danh thiếp đã lưu để gọi', es: 'Marca un número o toca una tarjeta guardada para llamar', ru:'Введите номер или коснитесь сохраненной карты, чтобы позвонить' },
    cardsEmpty: { ko: '저장된 명함이 없어요 · 명함 지갑에 저장하면 여기에 바로 떠요', en: 'No saved cards yet · cards in your wallet appear here', ja: '保存した名刺はまだありません', zh: '还没有保存的名片', th: 'ยังไม่มีนามบัตรที่บันทึกไว้', vi: 'Chưa có danh thiếp đã lưu', es: 'Aún no hay tarjetas guardadas', ru:'Сохраненных карт пока нет · здесь отображаются карты в вашем кошельке' }
  };
  function lang() { try { return String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { return 'ko'; } }
  function tr(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e2) { }
  }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }

  /* =====================================================================
     1. 알림음 2종 — 비챗~(clean · 기본) / 왔어!(wasseo)
     ===================================================================== */
  function nativeB() { try { return window.AndroidBridge || null; } catch (e) { return null; } }
  var sound = {
    get: function () {
      try { var B = nativeB(); if (B && typeof B.beechatNotifSound === 'function') { var v = String(B.beechatNotifSound() || ''); if (v === 'clean' || v === 'wasseo') { try { localStorage.setItem(LS_SOUND, v); } catch (e0) { } return v; } } } catch (e1) { }
      var l = 'clean'; try { l = String(localStorage.getItem(LS_SOUND) || 'clean'); } catch (e2) { }
      return (l === 'wasseo') ? 'wasseo' : 'clean';
    },
    set: function (v) {
      var k = (v === 'wasseo') ? 'wasseo' : 'clean';
      try { localStorage.setItem(LS_SOUND, k); } catch (e0) { }
      try { var B = nativeB(); if (B && typeof B.beechatSetNotifSound === 'function') B.beechatSetNotifSound(k); } catch (e1) { }
      paintSoundRow();
      return k;
    }
  };
  function previewWeb(v) {
    try {
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
      var ctx = new AC();
      function beep(freq, start, dur) {
        var o = ctx.createOscillator(), g = ctx.createGain();
        o.type = 'sine'; o.frequency.value = freq; g.gain.value = 0.05;
        o.connect(g); g.connect(ctx.destination);
        o.start(ctx.currentTime + start); o.stop(ctx.currentTime + start + dur);
      }
      if (v === 'wasseo') { beep(660, 0, 0.12); beep(880, 0.14, 0.16); }
      else { beep(740, 0, 0.11); beep(988, 0.12, 0.14); }
      setTimeout(function () { try { ctx.close(); } catch (e0) { } }, 500);
      return true;
    } catch (e) { return false; }
  }
  function preview(v) {
    var k = (v === 'wasseo') ? 'wasseo' : (v === 'clean' ? 'clean' : sound.get());
    var done = false;
    try { var B = nativeB(); if (B && typeof B.beechatPreviewSound === 'function') done = !!B.beechatPreviewSound(k); } catch (e0) { done = false; }
    if (!done) {
      try { var B2 = nativeB(); if (B2 && typeof B2.beechatTestNotification === 'function') done = !!B2.beechatTestNotification('sound'); } catch (e1) { }
    }
    if (!done) done = previewWeb(k);
    return done;
  }
  function injectCss() {
    try {
      if (el('v374BeepCss')) return;
      var st = document.createElement('style'); st.id = 'v374BeepCss';
      st.textContent =
        /* 전송 버튼 눌림 애니메이션 + 1탭 */
        '#ch3App .ch3-send{touch-action:manipulation;-webkit-tap-highlight-color:transparent;transition:transform .09s cubic-bezier(.2,.8,.2,1),background-color .09s ease,filter .09s ease;transform:translateZ(0)}' +
        '#ch3App .ch3-send:active,#ch3App .ch3-send.v374press{transform:scale(.90);background:#F2B705 !important;filter:brightness(.96)}' +
        '#ch3App .ch3-msg.pending .ch3-bubble{opacity:.72}' +
        '#ch3App .ch3-msg.pending .v374Pending{display:inline-block;font-size:10px;margin-left:3px;animation:v374Dot 0.9s ease-in-out infinite}' +
        '@keyframes v374Dot{0%,100%{opacity:.35}50%{opacity:1}}' +
        '#ch3App .ch3-msg.failed .ch3-bubble{border-color:#EF4444 !important}' +
        /* 라인 SVG 마이크 */
        '#v370MicBtn.v374MicSvg{padding:0 !important;display:inline-flex !important;align-items:center;justify-content:center;line-height:1}' +
        '#v370MicBtn.v374MicSvg svg{width:21px;height:21px;display:block;stroke:#6E5C2A;fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}' +
        'html[data-theme="dark"] #v370MicBtn.v374MicSvg svg{stroke:#E2D3A8}' +
        '#v370MicBtn.v374MicSvg.on svg{stroke:#fff}' +
        /* 알림음 선택 행 */
        '#v374SoundRow{display:flex;flex-direction:column;gap:8px;padding:11px 12px;border-radius:14px;border:1.5px solid #EFE4C7;background:#FFFFFF;margin-bottom:4px}' +
        'html[data-theme="dark"] #v374SoundRow{background:#1E2532;border-color:#334155;color:#F1F5F9}' +
        '#v374SoundRow b{display:block;font-size:13px;font-weight:900}' +
        '#v374SoundRow small{display:block;font-size:10.5px;font-weight:700;color:#8A7B58;line-height:1.35}' +
        'html[data-theme="dark"] #v374SoundRow small{color:#94A3B8}' +
        '#v374SoundRow .v374SndSeg{display:flex;gap:8px}' +
        '#v374SoundRow .v374SndBtn{flex:1 1 0;min-height:42px;border-radius:12px;border:1.5px solid #E2D9BF;background:#FAF6EA;color:#5B4B22;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;touch-action:manipulation}' +
        '#v374SoundRow .v374SndBtn.on{border-color:#2B2110;background:#FFD43B;color:#171200;box-shadow:0 1.5px 0 #2B2110}' +
        'html[data-theme="dark"] #v374SoundRow .v374SndBtn{background:#262F3F;border-color:#3B475C;color:#E2E8F0}' +
        'html[data-theme="dark"] #v374SoundRow .v374SndBtn.on{background:#FFD43B;color:#171200;border-color:#C9A300}' +
        '@keyframes v374SndPop{0%{transform:scale(.92)}60%{transform:scale(1.06)}100%{transform:scale(1)}}' +
        '#v374SoundRow .v374SndBtn:active{transform:scale(.94)}' +
        /* 프로필 사진 라이트박스 */
        '#v374Lightbox{position:fixed;inset:0;z-index:170000;display:flex;align-items:center;justify-content:center;background:rgba(3,6,12,.92)}' +
        '#v374Lightbox[hidden]{display:none !important}' +
        '#v374Lightbox img{max-width:94vw;max-height:82vh;border-radius:16px;object-fit:contain;box-shadow:0 12px 40px rgba(0,0,0,.6)}' +
        '#v374Lightbox .v374LbX{position:absolute;top:calc(14px + env(safe-area-inset-top));right:14px;width:42px;height:42px;border-radius:999px;border:0;background:rgba(255,255,255,.16);color:#fff;font-size:18px;font-weight:900}' +
        '.ch3-av-photo img{touch-action:manipulation}' +
        /* 번역 전화 다이얼 셸 */
        '#v374Dialer{position:fixed;inset:0;z-index:160000;display:flex;flex-direction:column;background:var(--bg,#FFF8EC);color:var(--ink,#0f172a);font-family:inherit;transform:translate3d(100%,0,0);transition:transform 260ms cubic-bezier(.22,.72,.2,1)}' +
        '#v374Dialer.v374DialOpen{transform:translate3d(0,0,0)}' +
        '#v374Dialer[hidden]{display:none !important}' +
        'html[data-theme="dark"] #v374Dialer{background:#0F172A;color:#F1F5F9}' +
        '#v374Dialer .v374DialHead{display:flex;align-items:center;gap:8px;padding:calc(12px + env(safe-area-inset-top,0px)) 14px 10px}' +
        '#v374Dialer .v374DialBack{width:38px;height:38px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:inherit;font-size:18px;font-weight:900}' +
        '#v374Dialer .v374DialTitle{font-size:17px;font-weight:900;margin:0}' +
        '#v374Dialer .v374DialTicket{margin-left:auto;min-height:36px;padding:4px 12px;border-radius:999px;border:1.5px solid #F59E0B;background:#FFF7DB;color:#92400E;font-family:inherit;font-size:12px;font-weight:900}' +
        'html[data-theme="dark"] #v374Dialer .v374DialTicket{background:#3a2e10;color:#fde68a}' +
        '#v374Dialer .v374DialIn{display:flex;align-items:center;justify-content:center;min-height:46px;margin:4px 18px 6px;padding:0 12px;border-radius:14px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);font-size:22px;font-weight:900;letter-spacing:1px}' +
        'html[data-theme="dark"] #v374Dialer .v374DialIn{background:#1E2532}' +
        '#v374Dialer .v374DialPad{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:6px 22px}' +
        '#v374Dialer .v374DialKey{min-height:52px;border-radius:16px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:inherit;font-family:inherit;font-size:22px;font-weight:900;line-height:1.05}' +
        'html[data-theme="dark"] #v374Dialer .v374DialKey{background:#1E2532;border-color:#334155}' +
        '#v374Dialer .v374DialKey small{display:block;font-size:9.5px;font-weight:800;color:var(--sub,#64748b);letter-spacing:1px}' +
        '#v374Dialer .v374DialKey:active{transform:scale(.94);background:#FFE9A8}' +
        '#v374Dialer .v374DialCall{display:flex;gap:8px;padding:8px 22px 6px}' +
        '#v374Dialer .v374DialCall button{flex:1 1 auto;min-height:48px;border-radius:16px;border:0;font-family:inherit;font-size:15px;font-weight:900}' +
        '#v374Dialer #v374DialGo{background:linear-gradient(135deg,#22C55E,#16A34A);color:#fff}' +
        '#v374Dialer #v374DialDel{flex:0 0 76px;background:var(--card,#fff);border:1.5px solid var(--line,#cbd5e1);color:inherit}' +
        '#v374Dialer .v374DialListH{display:flex;align-items:center;gap:6px;padding:4px 18px;font-size:12.5px;font-weight:900;color:var(--sub,#64748b)}' +
        '#v374Dialer .v374DialList{flex:1 1 auto;overflow-y:auto;padding:0 14px calc(16px + env(safe-area-inset-bottom,0px))}' +
        '#v374Dialer .v374DialRow{display:flex;align-items:center;gap:10px;width:100%;padding:10px 12px;margin:0 0 6px;border-radius:14px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:inherit;font-family:inherit;text-align:left}' +
        'html[data-theme="dark"] #v374Dialer .v374DialRow{background:#1E2532;border-color:#334155}' +
        '#v374Dialer .v374DialRow b{display:block;font-size:14px;font-weight:900}' +
        '#v374Dialer .v374DialRow small{display:block;font-size:11.5px;font-weight:800;color:var(--sub,#64748b)}' +
        '#v374Dialer .v374DialRow .v374DialTxt{flex:1 1 auto;min-width:0}' +
        '#v374Dialer .v374DialRow .v374DialTel{font-size:12px;font-weight:800;color:#0E7490;white-space:nowrap}' +
        '#v374Dialer .v374DialEmpty{font-size:12.5px;font-weight:800;color:var(--sub,#64748b);text-align:center;padding:14px 8px}' +
        '#v374Dialer .v374DialNote{font-size:11px;font-weight:700;color:var(--sub,#64748b);text-align:center;padding:0 18px 4px}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* 알림음 선택 행 — BeeChat 설정 시트 안에 주입 */
  function paintSoundRow() {
    try {
      var cur = sound.get();
      var btns = qsa('#v374SoundRow .v374SndBtn');
      for (var i = 0; i < btns.length; i++) {
        var on = btns[i].getAttribute('data-v374-snd') === cur;
        try { btns[i].classList.toggle('on', on); btns[i].setAttribute('aria-pressed', on ? 'true' : 'false'); } catch (e0) { }
      }
      return true;
    } catch (e) { return false; }
  }
  function decorateSettings() {
    try {
      var app = el('ch3App'); if (!app || app.hidden) return false;
      if (el('v374SoundRow')) { paintSoundRow(); return true; }
      var seg = app.querySelector('.ch3-sheet [data-act="setNotifyMode"]'); if (!seg) return false;
      var row = seg.closest ? seg.closest('.ch3-setrow') : seg.parentNode.parentNode;
      if (!row || !row.parentNode) return false;
      var box = document.createElement('div'); box.id = 'v374SoundRow'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', tr('sndTitle'));
      box.innerHTML = '<div><b>🔔 ' + esc(tr('sndTitle')) + '</b><small>비챗~ (기본) · 왔어!</small></div>' +
        '<div class="v374SndSeg">' +
        '<button type="button" class="v374SndBtn" data-v374-snd="clean" aria-pressed="false">🔊 ' + esc(tr('sndClean')) + '</button>' +
        '<button type="button" class="v374SndBtn" data-v374-snd="wasseo" aria-pressed="false">🔊 ' + esc(tr('sndWasseo')) + '</button>' +
        '</div>';
      row.parentNode.insertBefore(box, row.nextSibling);
      box.addEventListener('click', function (ev) {
        var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v374-snd]') : null; if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        var v = sound.set(b.getAttribute('data-v374-snd'));
        hap('tap');
        preview(v);
        toast(tr('sndSaved') + ' · ' + tr(v === 'wasseo' ? 'sndWasseo' : 'sndClean'));
      });
      paintSoundRow();
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     2. 전송 버튼 — 누름 애니메이션 + 햅틱(포인터다운)
     ===================================================================== */
  function wireSendButton() {
    if (window.__v374SendWire) return; window.__v374SendWire = true;
    document.addEventListener('pointerdown', function (ev) {
      try {
        var tg = ev && ev.target;
        var sb = tg && tg.closest ? tg.closest('.ch3-send') : null;
        if (!sb) return;
        hap('tap');
        try { sb.classList.add('v374press'); setTimeout(function () { try { sb.classList.remove('v374press'); } catch (e0) { } }, 130); } catch (e1) { }
      } catch (e) { }
    }, true);
    document.addEventListener('mousedown', function (ev) {
      try { var tg = ev && ev.target; if (tg && tg.closest && tg.closest('.ch3-send')) hap('tap'); } catch (e2) { }
    }, true);
  }

  /* =====================================================================
     3. 마이크 아이콘 — 라인 SVG
     ===================================================================== */
  var MIC_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0"/><path d="M12 18v3M8.5 21h7"/></svg>';
  function decorateMic() {
    try {
      var b = el('v370MicBtn'); if (!b) return false;
      var tx = String(b.textContent || '').trim();
      if (tx === '🎤' || tx === '' || tx === '…' && false) {
        if (b.getAttribute('data-v374-mic') !== '1') {
          b.innerHTML = MIC_SVG; b.setAttribute('data-v374-mic', '1');
        }
        if (!b.classList.contains('v374MicSvg')) b.classList.add('v374MicSvg');
      } else if (tx === '■') {
        b.classList.add('v374MicSvg');
      } else if (tx === '…') {
        if (b.getAttribute('data-v374-mic') !== '1') { b.innerHTML = MIC_SVG; b.setAttribute('data-v374-mic', '1'); }
        b.classList.add('v374MicSvg');
      }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     4. 프로필 사진 전체화면 라이트박스
     ===================================================================== */
  function openLightbox(src) {
    try {
      var m = el('v374Lightbox');
      if (!m) {
        m = document.createElement('div'); m.id = 'v374Lightbox'; m.hidden = true;
        m.innerHTML = '<img id="v374LbImg" alt="profile photo"><button type="button" class="v374LbX" id="v374LbX" aria-label="닫기">✕</button>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) { if (ev.target === m || (ev.target && ev.target.id === 'v374LbX')) closeLightbox(); });
      }
      var img = el('v374LbImg'); if (img) img.src = src;
      m.hidden = false;
      hap('tap');
      return true;
    } catch (e) { return false; }
  }
  function closeLightbox() { try { var m = el('v374Lightbox'); if (m) m.hidden = true; } catch (e) { } }
  function wireLightbox() {
    document.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target;
        if (!tg || !tg.closest) return;
        if (tg.closest('#v374Lightbox')) return;
        if (tg.tagName === 'IMG' && tg.closest('.ch3-profilecard')) {
          ev.preventDefault(); ev.stopPropagation();
          openLightbox(tg.src); return;
        }
      } catch (e) { }
    }, true);
  }

  /* =====================================================================
     5. 내 연락처 보내기 — 중복 클릭 방지 + 토스트 + 채팅방 열기
     ===================================================================== */
  function wireContactSend() {
    try {
      document.addEventListener('click', function (ev) {
        var tg = ev && ev.target;
        var b = tg && tg.closest ? tg.closest('[data-act="cardSendContact"]') : null;
        if (!b) return;
        if (b.getAttribute('data-v374-busy') === '1') { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); return; }
        b.setAttribute('data-v374-busy', '1'); try { b.disabled = true; } catch (e0) { }
        window.__v374ContactUid = b.getAttribute('data-uid') || '';
        window.__v374ContactAt = Date.now();
        setTimeout(function () { try { b.removeAttribute('data-v374-busy'); b.disabled = false; } catch (e1) { } }, 4000);
      }, true);
      if (typeof window.fetch === 'function' && !window.__v374ContactFetch) {
        window.__v374ContactFetch = true;
        var orig = window.fetch;
        window.fetch = function (input, init) {
          var url = (typeof input === 'string') ? input : (input && input.url) || '';
          var pr = orig.apply(window, arguments);
          if (url.indexOf('/contacts/send') >= 0 && pr && typeof pr.then === 'function') {
            return pr.then(function (res) {
              try {
                res.clone().json().then(function (j) {
                  if (j && (j.ok !== false)) {
                    var uid = window.__v374ContactUid || '';
                    var rid = j.roomId || '';
                    if (!rid && window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.getState === 'function') {
                      var st = JB_CH3_MESSENGER.getState(); var rooms = (st && st.rooms) || [];
                      for (var i = 0; i < rooms.length; i++) { var pr0 = rooms[i] && rooms[i].peer; if (pr0 && uid && pr0.userId === uid) { rid = rooms[i].roomId; break; } }
                    }
                    toast(tr('contactSent'));
                    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.closeSheet === 'function') JB_CH3_MESSENGER.closeSheet(); } catch (eS) { }
                    if (rid && window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.openRoomById === 'function') { try { JB_CH3_MESSENGER.openRoomById(rid); } catch (eR) { } }
                    hap('tap');
                  }
                }).catch(function () { });
              } catch (e0) { }
              return res;
            }, function (e) { toast('연락처를 보내지 못했어요 · ' + ((e && e.message) || 'network')); throw e; });
          }
          return pr;
        };
      }
    } catch (e) { }
  }

  /* =====================================================================
     6. BeeChat 메인(친구 탭) 왼쪽→오른쪽 스와이프 = 번역 전화 다이얼 셸
     ===================================================================== */
  var DIAL = { open: false, num: '' };
  function ensureDialer() {
    var d = el('v374Dialer'); if (d) return d;
    injectCss();
    d = document.createElement('div'); d.id = 'v374Dialer'; d.hidden = true; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
    var keys = [['1', ''], ['2', 'ABC'], ['3', 'DEF'], ['4', 'GHI'], ['5', 'JKL'], ['6', 'MNO'], ['7', 'PQRS'], ['8', 'TUV'], ['9', 'WXYZ'], ['*', ''], ['0', '+'], ['#', '']];
    var pad = '';
    for (var i = 0; i < keys.length; i++) pad += '<button type="button" class="v374DialKey" data-v374-key="' + keys[i][0] + '">' + keys[i][0] + (keys[i][1] ? '<small>' + keys[i][1] + '</small>' : '') + '</button>';
    d.innerHTML = '<div class="v374DialHead"><button type="button" class="v374DialBack" id="v374DialBack" aria-label="뒤로">←</button><h3 class="v374DialTitle">📞 ' + esc(tr('dialerTitle')) + '</h3>' +
      '<button type="button" class="v374DialTicket" id="v374DialTicket">🎫 ' + esc(tr('ticket')) + ' <span id="v374DialTicketN"></span></button></div>' +
      '<div class="v374DialIn" id="v374DialIn" aria-live="polite"></div>' +
      '<div class="v374DialPad">' + pad + '</div>' +
      '<div class="v374DialCall"><button type="button" id="v374DialGo">📞 ' + esc(lang() === 'ko' ? '통화' : 'Call') + '</button><button type="button" id="v374DialDel" aria-label="지우기">⌫</button></div>' +
      '<p class="v374DialNote">' + esc(tr('dialHint')) + '</p>' +
      '<div class="v374DialListH">🪪 ' + esc(lang() === 'ko' ? '저장된 명함 · 연락처' : 'Saved cards') + '</div>' +
      '<div class="v374DialList" id="v374DialList"></div>';
    (document.body || document.documentElement).appendChild(d);
    d.addEventListener('click', function (ev) {
      var tg = ev && ev.target;
      if (tg && tg.closest && tg.closest('#v374DialBack')) { closeDialer(); return; }
      if (tg && tg.closest && tg.closest('#v374DialDel')) { DIAL.num = DIAL.num.slice(0, -1); paintDialIn(); return; }
      if (tg && tg.closest && tg.closest('#v374DialGo')) { dialCall(DIAL.num); return; }
      var k = tg && tg.closest ? tg.closest('[data-v374-key]') : null;
      if (k) { DIAL.num += k.getAttribute('data-v374-key'); paintDialIn(); hap('tap'); return; }
      var row = tg && tg.closest ? tg.closest('[data-v374-dial-tel]') : null;
      if (row) { dialCall(row.getAttribute('data-v374-dial-tel') || ''); return; }
      if (tg && tg.closest && tg.closest('#v374DialTicket')) openTicket();
    });
    /* 오른쪽→왼쪽 스와이프로 닫기 */
    var stx = 0;
    d.addEventListener('touchstart', function (ev) { try { stx = Number(ev.touches[0].clientX) || 0; } catch (e0) { } }, { passive: true });
    d.addEventListener('touchend', function (ev) { try { var dx = (Number(ev.changedTouches[0].clientX) || 0) - stx; if (dx <= -60) closeDialer(); } catch (e1) { } }, { passive: true });
    return d;
  }
  function paintDialIn() { try { var n = el('v374DialIn'); if (n) n.textContent = DIAL.num || ''; } catch (e) { } }
  function dialCall(num) {
    try { toast(tr('soonCall')); hap('long'); } catch (e) { }
    try { window.__v374DialLastCall = { num: String(num || ''), at: Date.now() }; } catch (e0) { }
    return false;
  }
  function openTicket() {
    /* 기존 통화 티켓 구매/잔여 화면 연결 — BeeChat 통역 통화 시트의 티켓 버튼을 그대로 누른다 */
    try {
      var b = qsa('#ch3App [data-act="openMyTickets"], #v366CallTicketBuy, [data-act="ticketBuy"]').filter(function (x) { return x && x.offsetParent !== null; })[0];
      if (b && b.click) { b.click(); return true; }
    } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.tickets) { var tk = JB_CH3_MESSENGER.tickets() || {}; toast(tr('ticket') + ' · ' + (tk.minutes != null ? (tk.minutes + '분') : '구매 화면')); } } catch (e1) { }
    try { if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ sheet: 'ticket' }); } } catch (e2) { }
    return false;
  }
  function paintDialerList() {
    try {
      var list = el('v374DialList'); if (!list) return false;
      var cards = [];
      try { if (window.jb373Card && typeof window.jb373Card.walletList === 'function') cards = window.jb373Card.walletList() || []; } catch (e0) { cards = []; }
      var h = '';
      for (var i = 0; i < cards.length && i < 60; i++) {
        var c = cards[i] || {}; if (!c.phone) continue;
        var nm = c.company ? (c.name ? c.name + ' · ' + c.company : c.company) : (c.name || c.phone);
        h += '<button type="button" class="v374DialRow" data-v374-dial-tel="' + esc(c.phone) + '"><span class="v374DialTxt"><b>' + esc(nm) + '</b><small>' + esc(c.city || c.country || '') + '</small></span><span class="v374DialTel">' + esc(c.phone) + ' 📞</span></button>';
      }
      /* 내 연락처(내 명함)에 전화번호가 있으면 맨 앞에 */
      try {
        if (window.jb358Card && typeof window.jb358Card.load === 'function') {
          var my = window.jb358Card.load() || {}; var ph = '';
          var pcs = (window.jb358Card.publicContacts && window.jb358Card.publicContacts(my)) || [];
          for (var k = 0; k < pcs.length; k++) { if (pcs[k] && /phone|전화|tel/i.test(String(pcs[k].type || pcs[k].label || ''))) { ph = pcs[k].value || pcs[k].text || ''; break; } }
          if (ph) h = '<button type="button" class="v374DialRow" data-v374-dial-tel="' + esc(ph) + '"><span class="v374DialTxt"><b>🪪 ' + esc(my.name || '내 명함') + '</b><small>' + esc(lang() === 'ko' ? '내 연락처' : 'My contact') + '</small></span><span class="v374DialTel">' + esc(ph) + ' 📞</span></button>' + h;
        }
      } catch (e1) { }
      list.innerHTML = h || '<div class="v374DialEmpty">' + esc(tr('cardsEmpty')) + '</div>';
      return true;
    } catch (e) { return false; }
  }
  function paintDialerTicket() {
    try {
      var eln = el('v374DialTicketN'); if (!eln) return;
      var txt = '';
      try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.tickets) { var tk = JB_CH3_MESSENGER.tickets() || {}; if (tk.minutes != null) txt = tk.minutes + (lang() === 'ko' ? '분' : 'm'); } } catch (e0) { }
      eln.textContent = txt;
    } catch (e) { }
  }
  function openDialer() {
    var d = ensureDialer(); if (!d) return false;
    DIAL.num = ''; paintDialIn(); paintDialerList(); paintDialerTicket();
    d.hidden = false; void d.offsetWidth;
    try { d.classList.add('v374DialOpen'); } catch (e0) { }
    DIAL.open = true; hap('tap');
    return true;
  }
  function closeDialer() {
    var d = el('v374Dialer'); if (!d) return false;
    try { d.classList.remove('v374DialOpen'); } catch (e0) { }
    DIAL.open = false;
    setTimeout(function () { try { if (!DIAL.open) d.hidden = true; } catch (e1) { } }, 270);
    return true;
  }
  function wireDialerSwipe() {
    var st = null;
    document.addEventListener('touchstart', function (ev) {
      try {
        var app = el('ch3App'); if (!app || app.hidden) { st = null; return; }
        if (DIAL.open) { st = null; return; }
        if (!ev.touches || ev.touches.length !== 1) { st = null; return; }
        var t = ev.touches[0];
        var tg = ev.target;
        /* 친구 탭 메인(목록)에서만 — 대화방·입력칸·시트에서는 무시 */
        if (tg && tg.closest && tg.closest('.ch3-room,.ch3-composer,.ch3-sheet-wrap,.ch3-sheet,input,textarea,.ch3-msgs,[data-no-swipe]')) { st = null; return; }
        var body = app.querySelector('.ch3-main'); var inMain = body && tg && body.contains(tg);
        if (!inMain) { st = null; return; }
        st = { x: Number(t.clientX) || 0, y: Number(t.clientY) || 0, at: Date.now(), tg: tg };
      } catch (e0) { st = null; }
    }, { passive: true, capture: true });
    document.addEventListener('touchend', function (ev) {
      try {
        if (!st) return;
        var t = ev && ev.changedTouches && ev.changedTouches[0]; if (!t) { st = null; return; }
        var dx = (Number(t.clientX) || 0) - st.x, dy = (Number(t.clientY) || 0) - st.y; var s = st; st = null;
        if (Date.now() - s.at > 800) return;
        if (dx >= 60 && Math.abs(dx) > Math.abs(dy) * 1.5) { openDialer(); }
      } catch (e1) { }
    }, { passive: true, capture: true });
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    try { wireSendButton(); } catch (e1) { }
    try { wireLightbox(); } catch (e2) { }
    try { wireContactSend(); } catch (e3) { }
    try { wireDialerSwipe(); } catch (e4) { }
    try {
      setInterval(function () {
        try { if (document.hidden) return; } catch (eH) { }
        try { decorateSettings(); } catch (e5) { }
        try { decorateMic(); } catch (e6) { }
      }, 500);
    } catch (e7) { }
  }
  window.jb374Beep = {
    version: VERSION, T: T, sound: sound, preview: preview,
    dialer: { open: openDialer, close: closeDialer, call: dialCall, input: function () { return DIAL.num; }, state: function () { return DIAL; } },
    lightbox: { open: openLightbox, close: closeLightbox },
    micSvg: MIC_SVG, decorateSettings: decorateSettings, decorateMic: decorateMic
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
