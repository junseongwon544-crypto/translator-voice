/* =====================================================================
   v379 ④ 번역기 상단 모드 버튼 단순화 + ? 안내 (modules/v379-mode-ui.js)
     · 중간 「대화 모드」 드롭다운(#v337ModeBtn → #v337Sheet)과 One by One 지름길을 감추고
       상단 막대에 [핸즈프리](큰 주 버튼) + [이어폰](작은 보조 버튼) + PRO 배지 1개(두 버튼 위 공통) + [?] 안내.
     · 기존 실제 버튼(#v221EarBtn · #v304EarModeBtn · #dialogBtn)은 DOM·핸들러 그대로 두고
       v337.jb337.chooseEar(false/true) / turnOff() 를 불러 켜고 끈다.
     · 핸즈프리 기본값 OFF — 새로 열면 아무것도 켜지 않는다.
     · 연간 시간 소진(v379-quota) 시 두 버튼을 잠그고 충전 티켓 팝업을 띄운다.
     · Emoji 최소 · 단색 라인 아이콘 · 라이트 모드 얇은 테두리·옅은 그림자·금색 PRO 배지 · 탭 햅틱.
     · index.html 무증가 · v347-gems v379-loader · 7개 국어.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb379Mode) return;
  var VERSION = 379;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  var T = {
    handsFree: { ko: '핸즈프리', en: 'Hands-free', ja: 'ハンズフリー', zh: '免提', th: 'แฮนด์ฟรี', vi: 'Rảnh tay', es: 'Manos libres', ru:'Громкая связь' },
    earbud: { ko: '이어폰', en: 'Earbud', ja: 'イヤホン', zh: '耳机', th: 'หูฟัง', vi: 'Tai nghe', es: 'Auriculares', ru:'Наушник' },
    helpBtn: { ko: '핸즈프리 · 이어폰 사용법과 요금 안내', en: 'Hands-free · earbud help and plans', ja: 'ハンズフリー・イヤホンの使い方と料金', zh: '免提·耳机使用说明与费用', th: 'วิธีใช้และราคาแฮนด์ฟรี · หูฟัง', vi: 'Hướng dẫn dùng và phí rảnh tay · tai nghe', es: 'Uso y precios de manos libres · auriculares', ru:'Громкая связь · Помощь и планы использования наушников' },
    helpTitle: { ko: '핸즈프리 · 이어폰 안내', en: 'Hands-free · Earbud help', ja: 'ハンズフリー・イヤホンのご案内', zh: '免提·耳机说明', th: 'คำแนะนำแฮนด์ฟรี · หูฟัง', vi: 'Hướng dẫn rảnh tay · tai nghe', es: 'Ayuda de manos libres · auriculares', ru:'Громкая связь · Помощь с наушниками' },
    hfDesc: { ko: '폰을 테이블에 두고 폰 마이크로 대화해요. 상대 말과 내 말을 자동으로 구분해 번역해요.', en: 'Put your phone on the table and talk with its mic. It separates both speakers and translates.', ja: 'スマホをテーブルに置き、スマホのマイクで会話します。2人の発話を自動で分けて翻訳します。', zh: '把手机放在桌上，用手机麦克风对话。自动区分两人并翻译。', th: 'วางโทรศัพท์บนโต๊ะแล้วคุยผ่านไมค์โทรศัพท์ ระบบแยกสองคนและแปลให้อัตโนมัติ', vi: 'Đặt điện thoại trên bàn và trò chuyện bằng mic điện thoại. Tự tách hai người và dịch.', es: 'Deja el móvil en la mesa y habla con su micrófono. Separa a ambos y traduce.', ru:'Положите телефон на стол и поговорите с его микрофоном. Он разделяет обоих говорящих и переводит.' },
    ebDesc: { ko: '이어폰 마이크로 듣고 이어폰으로 들려줘요. 이어폰을 끼고 폰과 조금 떨어져도 대화해요.', en: 'Listens with the earbud mic and plays through the earbuds. Talk with earbuds on, a little away from the phone.', ja: 'イヤホンのマイクで聞き、イヤホンから再生します。イヤホンを付けて少し離れても会話できます。', zh: '用耳机麦克风收音、从耳机播放。戴耳机离手机一点也能对话。', th: 'ฟังด้วยไมค์หูฟังและเล่นผ่านหูฟัง ใส่หูฟังแล้วห่างจากโทรศัพท์เล็กน้อยก็คุยได้', vi: 'Nghe bằng mic tai nghe và phát qua tai nghe. Đeo tai nghe và cách điện thoại chút vẫn trò chuyện được.', es: 'Escucha con el micrófono de los auriculares y suena por ellos. Habla con auriculares aunque te alejes un poco.', ru:'Слушает с помощью микрофона в наушниках и воспроизводит через наушники. Разговаривайте в наушниках, на небольшом расстоянии от телефона.' },
    pauseDesc: { ko: '번역이 끝나고 6초 조용하면 자동 대기(마이크·요금 멈춤) · 대기 뒤 30초 더 아무 동작이 없으면 자동 종료돼요.', en: '6 seconds of silence after a translation pauses it automatically (mic and billing stop) · 30 more seconds without any action turns it off.', ja: '翻訳のあと6秒静かなら自動待機（マイク・課金停止）· 待機のあと30秒さらに操作がなければ自動終了します。', zh: '翻译结束后安静 6 秒自动待机（麦克风·计费暂停）· 待机后再 30 秒无操作会自动关闭。', th: 'แปลเสร็จแล้วเงียบ 6 วินาทีจะพักอัตโนมัติ (หยุดไมค์และค่าใช้จ่าย) · พักแล้วไม่มีอะไรรวม 30 วินาทีจะปิดอัตโนมัติ', vi: 'Sau khi dịch, im lặng 6 giây sẽ tự tạm dừng (dừng mic và tính phí) · thêm 30 giây không thao tác sẽ tự tắt.', es: '6 segundos de silencio tras traducir lo pausan solo (para micro y cobro) · 30 segundos más sin tocar nada lo apaga.', ru:'6 секунд молчания после перевода автоматически приостанавливают его (микрофон и биллинг останавливаются). · Еще 30 секунд без каких-либо действий выключают его.' },
    allowance: { ko: 'PRO 연간 36시간 · 프리미엄 연간 60시간 포함 · 초과 시 충전 티켓 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원', en: 'PRO 36 hours a year · Premium 60 hours a year included · after that, recharge tickets: 30 min reg. ₩1,000 → 50% off ₩500 / 60 min reg. ₩1,900 → 50% off ₩950', ja: 'PRO 年間36時間 · プレミアム年間60時間込 · 超過時はチャージ券 30分 定価1,000ウォン → オープン50%オフ 500ウォン / 60分 定価1,900ウォン → オープン50%オフ 950ウォン', zh: 'PRO 每年 36 小时 · 高级版每年 60 小时包含 · 超出后充值券 30 分钟 原价 1,000 韩元 → 开业 5 折 500 韩元 / 60 分钟 原价 1,900 韩元 → 开业 5 折 950 韩元', th: 'PRO 36 ชั่วโมง/ปี · พรีเมียม 60 ชั่วโมง/ปี รวมแล้ว · เกินกว่านั้นใช้ตั๋วเติม 30 นาที ราคาปกติ 1,000 วอน → โปรเปิดตัว 50% 500 วอน / 60 นาที ราคาปกติ 1,900 วอน → โปรเปิดตัว 50% 950 วอน', vi: 'PRO 36 giờ/năm · Cao cấp 60 giờ/năm đã gồm · quá số đó dùng vé nạp 30 phút giá gốc 1.000 won → giảm 50% khai trương 500 won / 60 phút giá gốc 1.900 won → giảm 50% khai trương 950 won', es: 'PRO 36 horas al año · Premium 60 horas al año incluidas · al superarlo, bonos 30 min precio normal 1.000 wones → 50 % dscto. apertura 500 wones / 60 min precio normal 1.900 wones → 50 % dscto. apertura 950 wones', ru:'PRO 36 часов в год · Премиум 60 часов в год включено · после этого пополнение билетов: 30 мин рег. 1000 ₩ → скидка 50% 500 ₩ / 60 мин зарег. 1900 ₩ → скидка 50% 950 ₩' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    pauseT: { ko: '6초 무음 대기 → 30초 자동 종료', en: '6s silence pause → 30s auto-off', ja: '6秒の無音待機 → 30秒で自動終了', zh: '静音 6 秒待机 → 30 秒自动关闭', th: 'เงียบ 6 วินาทีพัก → ปิดอัตโนมัติที่ 30 วินาที', vi: 'Im lặng 6 giây tạm dừng → tự tắt sau 30 giây', es: 'Pausa tras 6 s de silencio → apagado a los 30 s', ru:'Пауза молчания 6 с → автоматическое выключение 30 с' },
    onState: { ko: '켜짐', en: 'on', ja: 'オン', zh: '开启', th: 'เปิด', vi: 'bật', es: 'encendido', ru:'на' }
  };
  function t(k) { var row = T[k] || {}; return String(row[lang()] || row.en || row.ko || k); }
  function byId(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function haptic() { try { if (typeof window.jb379Haptic === 'function') { window.jb379Haptic('tap'); return; } } catch (eH0) { } try { if (window.AndroidBridge && typeof window.AndroidBridge.haptic === 'function') { window.AndroidBridge.haptic(8); return; } } catch (e0) { } try { if (navigator.vibrate) navigator.vibrate(8); } catch (e1) { } }

  var ICON_HF = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0"/><path d="M12 18v3M8.5 21h7"/></svg>';
  var ICON_EB = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13.5" width="4.5" height="7" rx="1.6"/><rect x="16.5" y="13.5" width="4.5" height="7" rx="1.6"/></svg>';

  function injectCss() {
    try {
      if (byId('v379ModeCss')) return;
      var st = document.createElement('style'); st.id = 'v379ModeCss';
      st.textContent =
        '#v337ModeBtn{display:none !important}' +
        '#v222ModeRow.v222mgmtrow{display:flex !important;gap:6px !important;align-items:stretch !important}' +
        '#v222ModeRow.v222mgmtrow>#autoReadBtn{flex:0 0 44px !important;min-width:44px !important}' +
        '#v222ModeRow.v222mgmtrow>#v221EarSetBtn{flex:0 0 44px !important;min-width:44px !important}' +
        '#v379ModeBar{display:flex;gap:5px;align-items:stretch;flex:1 1 auto;min-width:0}' +
        '#v379ModePair{position:relative;display:flex;gap:6px;flex:1 1 auto;min-width:0}' +
        '.v379mb{position:relative;display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:42px;border-radius:13px;border:1px solid #E3E6EC;background:#FFFFFF;color:#1B1F27;font-family:inherit;font-weight:900;font-size:13px;letter-spacing:-.2px;line-height:1;cursor:pointer;padding:0 8px;box-shadow:0 1px 2px rgba(15,23,42,.06),0 4px 12px rgba(15,23,42,.05);transition:background .16s ease,border-color .16s ease,box-shadow .16s ease,transform .08s ease;-webkit-tap-highlight-color:transparent;box-sizing:border-box}' +
        '.v379mb:active{transform:scale(.97)}' +
        '#v379HandsFreeBtn{flex:1.55 1 0;background:linear-gradient(180deg,#FFFEF8 0%,#FFF5D8 100%);border-color:#F0C55A;color:#3A2A08}' +
        '#v379EarbudBtn{flex:1 1 0;font-size:12.5px;padding:0 6px}' +
        '#v379ModeHelpBtn{flex:0 0 40px;min-width:40px;width:40px;border-radius:50%;padding:0;font-size:15px;font-weight:900;color:#4B5563}' +
        'html[data-theme="dark"] .v379mb{background:#242A34;border-color:rgba(255,255,255,.14);color:#F2F4F8;box-shadow:0 1px 2px rgba(0,0,0,.3)}' +
        'html[data-theme="dark"] #v379HandsFreeBtn{background:linear-gradient(180deg,#3B3119 0%,#2B2413 100%);border-color:#B8860B;color:#FFE9A8}' +
        '.v379mb.on{background:linear-gradient(135deg,#FFD43B 0%,#F0A500 100%) !important;border-color:#E09600 !important;color:#2B2110 !important;box-shadow:0 2px 10px rgba(240,165,0,.38) !important}' +
        '.v379mb.lock{opacity:.55}' +
        '.v379mbIco{display:inline-flex;width:16px;height:16px;flex:none}' +
        '.v379mbIco svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}' +
        '.v379ProBadge{position:absolute;top:-7px;right:7px;padding:1px 6px;border-radius:999px;background:linear-gradient(135deg,#F8CE5B 0%,#D99600 100%);color:#2B1D00;font-size:8.5px;font-weight:900;letter-spacing:.3px;line-height:1.4;box-shadow:0 1px 4px rgba(180,120,0,.35);pointer-events:none;z-index:2}' +
        '#v379ModeHelpModal{position:fixed;inset:0;z-index:100125;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif}' +
        '#v379ModeHelpModal[hidden]{display:none}' +
        '#v379ModeHelpModal .v379mhCard{width:100%;max-width:360px;max-height:82vh;overflow:auto;border-radius:20px;background:#FFFFFF;color:#111318;padding:20px 18px 16px;box-shadow:0 20px 50px rgba(0,0,0,.28);border:1px solid rgba(17,24,39,.08)}' +
        'html[data-theme="dark"] #v379ModeHelpModal .v379mhCard{background:#20242C;color:#F2F4F8;border-color:rgba(255,255,255,.12)}' +
        '#v379ModeHelpModal .v379mhTitle{margin:0 0 12px;font-size:17px;font-weight:900;text-align:center;letter-spacing:-.2px}' +
        '#v379ModeHelpModal .v379mhRow{display:flex;gap:10px;align-items:flex-start;padding:10px 0;border-top:1px solid rgba(17,24,39,.08)}' +
        'html[data-theme="dark"] #v379ModeHelpModal .v379mhRow{border-top-color:rgba(255,255,255,.1)}' +
        '#v379ModeHelpModal .v379mhIco{flex:0 0 30px;width:30px;height:30px;border-radius:50%;background:rgba(240,165,0,.16);color:#B45309;display:flex;align-items:center;justify-content:center}' +
        '#v379ModeHelpModal .v379mhIco svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}' +
        '#v379ModeHelpModal .v379mhTx b{display:block;font-size:13px;font-weight:900;margin-bottom:2px}' +
        '#v379ModeHelpModal .v379mhTx span{display:block;font-size:12.5px;font-weight:700;line-height:1.45;color:#5A6272}' +
        'html[data-theme="dark"] #v379ModeHelpModal .v379mhTx span{color:#B9C0CC}' +
        '#v379ModeHelpModal .v379mhAll{font-size:12px;font-weight:800;line-height:1.45;color:#8A5A00;background:rgba(240,165,0,.12);border-radius:12px;padding:9px 11px;margin:10px 0 14px}' +
        'html[data-theme="dark"] #v379ModeHelpModal .v379mhAll{color:#FFD98A}' +
        '#v379ModeHelpModal .v379mhClose{width:100%;min-height:46px;border-radius:14px;border:1px solid rgba(17,24,39,.12);background:#F6F7F9;color:#111318;font-size:14px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] #v379ModeHelpModal .v379mhClose{background:#2B313C;color:#F2F4F8;border-color:rgba(255,255,255,.14)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function ensureBar() {
    var row = byId('v222ModeRow'); if (!row) return null;
    var bar = byId('v379ModeBar'); if (bar) return bar;
    bar = document.createElement('div'); bar.id = 'v379ModeBar';
    bar.innerHTML =
      '<div id="v379ModePair">' +
      '<button type="button" class="v379mb" id="v379HandsFreeBtn" aria-pressed="false"><span class="v379mbIco">' + ICON_HF + '</span><span class="v379mbLab">' + t('handsFree') + '</span></button>' +
      '<button type="button" class="v379mb" id="v379EarbudBtn" aria-pressed="false"><span class="v379mbIco">' + ICON_EB + '</span><span class="v379mbLab">' + t('earbud') + '</span></button>' +
      '<span class="v379ProBadge" id="v379ModeProBadge" aria-hidden="true">PRO</span>' +
      '</div>' +
      '<button type="button" class="v379mb" id="v379ModeHelpBtn" aria-label="' + t('helpBtn') + '" title="' + t('helpBtn') + '">?</button>';
    row.insertBefore(bar, row.firstChild);
    var hf = byId('v379HandsFreeBtn'), eb = byId('v379EarbudBtn'), hb = byId('v379ModeHelpBtn');
    if (hf) hf.addEventListener('click', function (ev) { onModeClick(ev, false); }, false);
    if (eb) eb.addEventListener('click', function (ev) { onModeClick(ev, true); }, false);
    if (hb) hb.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } haptic(); openHelp(); }, false);
    /* 기존 내부 대화 모드 시트·버튼은 감춘다 (핸들러·코드는 유지) */
    try { if (window.jb337 && typeof window.jb337.closeSheet === 'function') window.jb337.closeSheet(); } catch (e1) { }
    return bar;
  }

  function earOnNow() {
    try { if (window.v221EarActive && window.v221EarActive()) return true; } catch (e0) { }
    try { if (window.jb221 && typeof window.jb221.earActive === 'function' && window.jb221.earActive()) return true; } catch (e1) { }
    try { var b = byId('v221EarBtn'); if (b && b.classList && b.classList.contains('on')) return true; } catch (e2) { }
    return false;
  }
  function pocketNow() {
    try { if (window.v318 && typeof window.v318.pocketOn === 'function') return !!window.v318.pocketOn(); } catch (e0) { }
    try { var b = byId('v304EarModeBtn'); if (b && b.getAttribute && b.getAttribute('aria-pressed') === 'true') return true; } catch (e1) { }
    return false;
  }
  function quotaExhausted() {
    try { return !!(window.jb379Quota && window.jb379Quota.status().exhausted); } catch (e) { return false; }
  }
  function openHelp() {
    try {
      injectCss();
      var m = byId('v379ModeHelpModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v379ModeHelpModal'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
        m.innerHTML = '<div class="v379mhCard"><h3 class="v379mhTitle"></h3>' +
          '<div class="v379mhRow"><span class="v379mhIco">' + ICON_HF + '</span><span class="v379mhTx"><b class="v379mhHfT"></b><span class="v379mhHfS"></span></span></div>' +
          '<div class="v379mhRow"><span class="v379mhIco">' + ICON_EB + '</span><span class="v379mhTx"><b class="v379mhEbT"></b><span class="v379mhEbS"></span></span></div>' +
          '<div class="v379mhRow"><span class="v379mhIco" style="font-weight:900">6</span><span class="v379mhTx"><b class="v379mhPauseT"></b><span class="v379mhPauseS"></span></span></div>' +
          '<div class="v379mhAll"></div>' +
          '<button type="button" class="v379mhClose"></button></div>';
        document.body.appendChild(m);
        m.querySelector('.v379mhClose').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeHelp(); });
        m.addEventListener('click', function (ev) { if (ev && ev.target === m) closeHelp(); });
      }
      m.querySelector('.v379mhTitle').textContent = t('helpTitle');
      m.querySelector('.v379mhHfT').textContent = t('handsFree');
      m.querySelector('.v379mhHfS').textContent = t('hfDesc');
      m.querySelector('.v379mhEbT').textContent = t('earbud');
      m.querySelector('.v379mhEbS').textContent = t('ebDesc');
      m.querySelector('.v379mhPauseT').textContent = t('pauseT');
      m.querySelector('.v379mhPauseS').textContent = t('pauseDesc');
      m.querySelector('.v379mhAll').textContent = t('allowance');
      m.querySelector('.v379mhClose').textContent = t('close');
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeHelp() { try { var m = byId('v379ModeHelpModal'); if (m) m.hidden = true; } catch (e) { } return true; }

  function onModeClick(ev, wantPocket) {
    try { if (ev && ev.preventDefault) ev.preventDefault(); } catch (e0) { }
    try { if (ev && ev.stopPropagation) ev.stopPropagation(); } catch (e1) { }
    haptic();
    var J = window.jb337;
    var earOn = earOnNow(), pk = pocketNow();
    var activeSame = earOn && (wantPocket ? pk : !pk);
    if (activeSame) { /* 끄기 */ try { if (J && J.turnOff) J.turnOff(); } catch (e2) { } paint(); return false; }
    /* 연간 시간 소진 — 핸즈프리 잠금 + 충전 티켓 팝업 */
    if (quotaExhausted()) { try { if (window.jb379Quota) window.jb379Quota.openQuotaModal(); } catch (e3) { } return false; }
    if (J && J.switchingNow && J.switchingNow()) return false;
    try {
      if (J && typeof J.chooseEar === 'function') J.chooseEar(!!wantPocket);
      else {
        if (wantPocket && window.jb297 && typeof window.jb297.setEarMode === 'function') window.jb297.setEarMode('pocket');
        var b = byId('v221EarBtn'); if (b) b.click();
      }
    } catch (e4) { }
    try { if (J && J.closeSheet) J.closeSheet(); } catch (e5) { }
    setTimeout(paint, 60); setTimeout(paint, 360); setTimeout(paint, 900);
    return true;
  }

  var exShown = false;
  function paint() {
    try {
      var hf = byId('v379HandsFreeBtn'), eb = byId('v379EarbudBtn'), hb = byId('v379ModeHelpBtn');
      if (!hf || !eb) return false;
      var earOn = earOnNow(), pk = pocketNow();
      var hfOn = !!(earOn && !pk), ebOn = !!(earOn && pk);
      hf.classList.toggle('on', hfOn); eb.classList.toggle('on', ebOn);
      hf.setAttribute('aria-pressed', hfOn ? 'true' : 'false');
      eb.setAttribute('aria-pressed', ebOn ? 'true' : 'false');
      var lock = quotaExhausted();
      hf.classList.toggle('lock', lock); eb.classList.toggle('lock', lock);
      var lab = hf.querySelector('.v379mbLab'); if (lab && lab.textContent !== t('handsFree')) lab.textContent = t('handsFree');
      var lab2 = eb.querySelector('.v379mbLab'); if (lab2 && lab2.textContent !== t('earbud')) lab2.textContent = t('earbud');
      if (hb) { var hl = t('helpBtn'); if (hb.getAttribute('aria-label') !== hl) { hb.setAttribute('aria-label', hl); hb.setAttribute('title', hl); } }
      /* 시간 소진 순간 — 켜져 있던 모드를 끄고 충전 팝업을 한 번 띄운다 (0원 STT 로 조용히 바꾸지 않는다) */
      if (lock && earOn) {
        if (!exShown) {
          exShown = true;
          try { if (window.jb337 && window.jb337.turnOff) window.jb337.turnOff(); } catch (eL0) { }
          try { if (window.jb379Quota) window.jb379Quota.openQuotaModal(); } catch (eL1) { }
        }
      } else if (!lock) exShown = false;
      window.__jb379Active = earOn;
      return true;
    } catch (e) { return false; }
  }

  function tick() {
    try { if (!byId('v379ModeBar')) ensureBar(); } catch (e0) { }
    paint();
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    ensureBar();
    paint();
    try { setInterval(tick, 500); } catch (e1) { }
    try { window.addEventListener('jb379:quota', function () { try { paint(); } catch (e2) { } }); } catch (e3) { }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb379Mode = {
        version: VERSION, T: T, t: t, init: init, paint: paint, tick: tick,
        openHelp: openHelp, closeHelp: closeHelp, onModeClick: onModeClick,
        quotaExhausted: quotaExhausted, earOnNow: earOnNow, pocketNow: pocketNow,
        helpOpen: function () { var m = byId('v379ModeHelpModal'); return !!(m && !m.hidden); }
      };
    }
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eW) { }
})();
