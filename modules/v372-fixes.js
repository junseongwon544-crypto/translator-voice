/* =====================================================================
   v372 🔧 통합 수정 모듈 (modules/v372-fixes.js)
     B3 BeeChat 첫 진입 알림 권한 1회 요청 + 거부 시 안내
     B4 설정 「필수 권한 한눈에 보기」 6종 시트 (알림·배터리·마이크·카메라·블루투스·위치) ✅/⬜ + 1탭 허용
     D  바로가기 실행 시 BeeChat 직행 (window.jb342OpenBeeChatHook) + 단일 토스트 큐
     S2 백그라운드/갤러리 복귀·WebView 리로드 시 화면 유지 (jb372_last_screen_v1) — 콜드 스타트만 설정 메인
     S3 여행 비서 ↔ 여행자 커뮤니티 헤더 top 기준선 정렬 (빈 상단 슬롯 여백 제거 · --v372sloth)
     · index.html 무증가(v347-gems 의 v372Loader 가 v372-icons.js 다음으로 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  if (typeof window !== 'undefined' && window.jb372) return;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var LS_LAST = 'jb372_last_screen_v1';
  var LS_NOTIF_ASKED = 'jb372_notif_ask_v1';
  var SS_ALIVE = 'jb372_tab_alive_v1';

  function lang(){
    var l = 'ko';
    try{ l = String((window.JB_LANG) || localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    l = String(l).toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }

  var T = {
    permBtn:{ko:'🔐 필수 권한 한눈에 보기', en:'🔐 Required permissions at a glance', ja:'🔐 必須権限をひと目で', zh:'🔐 必需权限一览', th:'🔐 ดูสิทธิ์ที่จำเป็นทั้งหมด', vi:'🔐 Xem nhanh quyền bắt buộc', es:'🔐 Permisos necesarios de un vistazo', ru:'🔐 Краткий обзор необходимых разрешений'},
    permTitle:{ko:'필수 권한 한눈에 보기', en:'Required permissions at a glance', ja:'必須権限をひと目で', zh:'必需权限一览', th:'สิทธิ์ที่จำเป็นทั้งหมด', vi:'Quyền bắt buộc trong một cái nhìn', es:'Permisos necesarios de un vistazo', ru:'Краткий обзор необходимых разрешений'},
    permSub:{ko:'✅ 허용됨 · ⬜ 꺼짐 — 누르면 바로 허용하거나 설정을 열어요', en:'✅ Allowed · ⬜ Off — tap to allow or open settings', ja:'✅ 許可済み · ⬜ オフ — タップですぐ許可・設定を開く', zh:'✅ 已允许 · ⬜ 未开启 — 点击即可允许或打开设置', th:'✅ อนุญาตแล้ว · ⬜ ปิดอยู่ — แตะเพื่ออนุญาตหรือเปิดการตั้งค่า', vi:'✅ Đã cho phép · ⬜ Đang tắt — chạm để cho phép hoặc mở cài đặt', es:'✅ Permitido · ⬜ Desactivado — toca para permitir o abrir ajustes', ru:'✅ Разрешено · ⬜ Выкл. — коснитесь, чтобы разрешить или открыть настройки.'},
    permNotif:{ko:'알림', en:'Notifications', ja:'通知', zh:'通知', th:'การแจ้งเตือน', vi:'Thông báo', es:'Notificaciones', ru:'Уведомления'},
    permBatt:{ko:'배터리 절전 제외', en:'Battery optimization off', ja:'バッテリー最適化から除外', zh:'忽略电池优化', th:'ยกเว้นการประหยัดแบตเตอรี่', vi:'Miễn tối ưu pin', es:'Sin optimización de batería', ru:'Оптимизация батареи выключена'},
    permMic:{ko:'마이크', en:'Microphone', ja:'マイク', zh:'麦克风', th:'ไมโครโฟน', vi:'Micrô', es:'Micrófono', ru:'Микрофон'},
    permCam:{ko:'카메라', en:'Camera', ja:'カメラ', zh:'相机', th:'กล้อง', vi:'Máy ảnh', es:'Cámara', ru:'Камера'},
    permBt:{ko:'주변 기기 (블루투스)', en:'Nearby devices (Bluetooth)', ja:'近くのデバイス（Bluetooth）', zh:'附近设备（蓝牙）', th:'อุปกรณ์ใกล้เคียง (บลูทูธ)', vi:'Thiết bị lân cận (Bluetooth)', es:'Dispositivos cercanos (Bluetooth)', ru:'Устройства поблизости (Bluetooth)'},
    permLoc:{ko:'위치', en:'Location', ja:'位置情報', zh:'位置', th:'ตำแหน่งที่ตั้ง', vi:'Vị trí', es:'Ubicación', ru:'Расположение'},
    permAllow:{ko:'허용하기', en:'Allow', ja:'許可する', zh:'允许', th:'อนุญาต', vi:'Cho phép', es:'Permitir', ru:'Позволять'},
    permOpen:{ko:'설정 열기', en:'Open settings', ja:'設定を開く', zh:'打开设置', th:'เปิดการตั้งค่า', vi:'Mở cài đặt', es:'Abrir ajustes', ru:'Открыть настройки'},
    permOk:{ko:'허용됨', en:'Allowed', ja:'許可済み', zh:'已允许', th:'อนุญาตแล้ว', vi:'Đã cho phép', es:'Permitido', ru:'Допустимый'},
    permNo:{ko:'꺼짐', en:'Off', ja:'オフ', zh:'未开启', th:'ปิดอยู่', vi:'Đang tắt', es:'Desactivado', ru:'Выключенный'},
    permWeb:{ko:'앱에서만 확인할 수 있어요', en:'Available in the app only', ja:'アプリでのみ確認できます', zh:'只能在应用中查看', th:'ตรวจสอบได้ในแอปเท่านั้น', vi:'Chỉ kiểm tra được trong ứng dụng', es:'Solo disponible en la app', ru:'Доступно только в приложении'},
    permDone:{ko:'권한을 허용했어요', en:'Permission allowed', ja:'権限を許可しました', zh:'已允许权限', th:'อนุญาตสิทธิ์แล้ว', vi:'Đã cho phép quyền', es:'Permiso concedido', ru:'Разрешение разрешено'},
    permNeed:{ko:'아직 꺼져 있어요 — 설정에서 허용해 주세요', en:'Still off — please allow it in settings', ja:'まだオフです — 設定で許可してください', zh:'仍未开启 — 请在设置中允许', th:'ยังปิดอยู่ — โปรดอนุญาตในการตั้งค่า', vi:'Vẫn đang tắt — hãy cho phép trong cài đặt', es:'Sigue desactivado — actívalo en ajustes', ru:'Все еще отключено — разрешите это в настройках'},
    permClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    notifAsk:{ko:'🔔 알림을 허용하면 새 메시지가 오면 바로 알려 드려요', en:'🔔 Allow notifications to hear about new messages right away', ja:'🔔 通知を許可すると新着メッセージをすぐお知らせします', zh:'🔔 允许通知后，新消息到来时会立刻提醒', th:'🔔 อนุญาตการแจ้งเตือนเพื่อรู้ทันทีเมื่อมีข้อความใหม่', vi:'🔔 Cho phép thông báo để được báo ngay khi có tin nhắn mới', es:'🔔 Permite las notificaciones para avisarte al instante de mensajes nuevos', ru:'🔔 Разрешите уведомления, чтобы сразу узнавать о новых сообщениях.'},
    notifAllow:{ko:'허용', en:'Allow', ja:'許可', zh:'允许', th:'อนุญาต', vi:'Cho phép', es:'Permitir', ru:'Позволять'},
    notifLater:{ko:'나중에', en:'Later', ja:'あとで', zh:'以后', th:'ไว้ทีหลัง', vi:'Để sau', es:'Más tarde', ru:'Позже'},
    notifDenied:{ko:'알림이 꺼져 있어요 · 설정에서 알림을 허용해 주세요', en:'Notifications are off · allow them in settings', ja:'通知がオフです · 設定で通知を許可してください', zh:'通知已关闭 · 请在设置中允许通知', th:'การแจ้งเตือนปิดอยู่ · โปรดอนุญาตในการตั้งค่า', vi:'Thông báo đang tắt · hãy cho phép trong cài đặt', es:'Las notificaciones están desactivadas · actívalas en ajustes', ru:'Уведомления отключены · разрешите их в настройках'},
    notifOpenSet:{ko:'설정 열기', en:'Open settings', ja:'設定を開く', zh:'打开设置', th:'เปิดการตั้งค่า', vi:'Mở cài đặt', es:'Abrir ajustes', ru:'Открыть настройки'}
  };
  function t(k){ var row = T[k]; return row ? String(row[lang()] || row.en || row.ko || k) : k; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function bridge(){ try{ return window.AndroidBridge || null; }catch(e){ return null; } }
  function hasBridge(){ return !!bridge(); }
  function callB(name, args){
    try{
      var b = bridge(); if(!b || typeof b[name] !== 'function') return undefined;
      return b[name].apply(b, args || []);
    }catch(e){ return undefined; }
  }
  function toast(msg){
    /* BeeChat 이 열려 있으면 그 토스트(#ch3Toast), 아니면 메인 토스트(#toast) — 한 번에 하나만 보인다 */
    try{ if (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.toast && ch3Open()){ window.JB_CH3_MESSENGER.toast(msg); return; } }catch(e0){}
    try{
      var te = el('toast');
      if (te){ te.textContent = String(msg == null ? '' : msg); te.classList.add('on'); try{ clearTimeout(te._t); }catch(eT){} te._t = setTimeout(function(){ try{ te.classList.remove('on'); }catch(e1){} }, 1800); return; }
    }catch(e2){}
    try{ if (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.toast){ window.JB_CH3_MESSENGER.toast(msg); return; } }catch(e3){}
  }
  function ch3Open(){ var a = el('ch3App'); return !!(a && !a.hidden); }

  /* =====================================================================
     1. 단일 토스트 큐 — v215 toast(index #toast) 와 BeeChat #ch3Toast 가
        동시에 두 줄로 겹치지 않게 하나만 보이게 한다
     ===================================================================== */
  var toastQ = [], toastShowing = false, toastT = 0;
  function hideOtherToasts(who){
    try{ if (who !== 'main'){ var te = el('toast'); if (te) te.classList.remove('on'); } }catch(e0){}
    try{ if (who !== 'ch3'){ var tc = el('ch3Toast'); if (tc) tc.classList.remove('show'); } }catch(e1){}
  }
  function pumpToast(){
    if (toastShowing || !toastQ.length) return;
    var m = toastQ.shift(); toastShowing = true;
    var te = el('toast'); if (!te) { toastShowing = false; return; }
    hideOtherToasts('main');
    try{ te.textContent = m; te.classList.add('on'); }catch(e){}
    try{ clearTimeout(toastT); }catch(e1){}
    toastT = setTimeout(function(){
      try{ te.classList.remove('on'); }catch(e2){}
      toastShowing = false;
      setTimeout(pumpToast, 170);
    }, 1900);
  }
  function queueToast(m){
    var s = String(m == null ? '' : m); if (!s) return;
    if (toastQ.length >= 4) toastQ.shift();
    toastQ.push(s); pumpToast();
  }
  function wireSingleToast(){
    /* 단일 토스트 — 메인 #toast(on) 와 BeeChat #ch3Toast(show) 가 동시에 뜨지 않게 서로 숨긴다 (겹침 2줄 제거) */
    try{
      var tm = el('toast');
      if (tm && typeof MutationObserver !== 'undefined' && !tm.__v372obs){
        tm.__v372obs = true;
        var mo1 = new MutationObserver(function(){
          try{ if (tm.classList.contains('on')) hideOtherToasts('main'); }catch(e0){}
        });
        mo1.observe(tm, { attributes:true, attributeFilter:['class'] });
      }
    }catch(e1){}
    try{
      var tc = el('ch3Toast');
      if (tc && typeof MutationObserver !== 'undefined' && !tc.__v372obs){
        tc.__v372obs = true;
        var mo2 = new MutationObserver(function(){
          try{ if (tc.classList.contains('show')){ hideOtherToasts('ch3'); try{ clearTimeout(toastT); toastShowing = false; }catch(e0){} } }catch(e1){}
        });
        mo2.observe(tc, { attributes:true, attributeFilter:['class'] });
      }
    }catch(e2){}
  }

  /* =====================================================================
     2. 필수 권한 6종 — 상태 읽기 · 1탭 허용 · 시트
     ===================================================================== */
  var PERM_IDS = ['notif', 'battery', 'mic', 'cam', 'bt', 'loc'];
  function permKey(id){ return id === 'notif' ? 'permNotif' : id === 'battery' ? 'permBatt' : id === 'mic' ? 'permMic' : id === 'cam' ? 'permCam' : id === 'bt' ? 'permBt' : 'permLoc'; }
  function permState(){
    var s = { notif:false, battery:false, mic:false, cam:false, bt:false, loc:false, web:!hasBridge() };
    if (!hasBridge()){
      try{ s.notif = (typeof Notification !== 'undefined' && Notification.permission === 'granted'); }catch(e0){}
      return s;
    }
    try{
      var raw = callB('v372PermStatus', []);
      if (typeof raw === 'string' && raw.charAt(0) === '{'){
        var o = JSON.parse(raw);
        for (var i = 0; i < PERM_IDS.length; i++){ var k = PERM_IDS[i]; s[k] = !!o[k]; }
        return s;
      }
    }catch(e1){}
    /* 옛 브리지 폴백 — 기존 함수로 아는 것만 */
    s.notif = !!callB('hasNotificationPermission', []);
    s.battery = !!callB('isIgnoringBatteryOptimizations', []);
    s.mic = !!callB('hasMicPermission', []);
    s.bt = !!callB('hasBtPermission', []);
    return s;
  }
  function permRequest(id){
    if (!hasBridge()) return 'web';
    var r = callB('v372PermRequest', [String(id)]);
    if (typeof r === 'string' && r) return r;
    /* 폴백: 기존 함수 */
    if (id === 'notif') { var n = callB('requestNotificationPermission', []); return n ? 'granted' : 'requested'; }
    if (id === 'battery'){ callB('requestBatteryExemption', []); return 'requested'; }
    if (id === 'mic'){ callB('requestMicPermission', []); return 'requested'; }
    if (id === 'bt'){ var bt = callB('requestBtPermission', []); return bt ? 'granted' : 'requested'; }
    return 'requested';
  }

  function ensurePermCss(){
    try{
      if (el('v372PermCss')) return;
      var st = document.createElement('style'); st.id = 'v372PermCss';
      st.textContent =
        '#v372PermBtn{grid-column:1 / -1}' +
        '#v372PermSheet{position:fixed;inset:0;z-index:100200;display:flex;align-items:center;justify-content:center;padding:14px;box-sizing:border-box;background:rgba(8,10,14,.66);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v372PermSheet[hidden]{display:none !important}' +
        '#v372PermCard{width:100%;max-width:420px;max-height:88dvh;overflow-y:auto;background:#FFFFFF;color:#111318;border-radius:22px;padding:14px 14px calc(14px + env(safe-area-inset-bottom,0px));box-shadow:0 18px 60px rgba(0,0,0,.45);box-sizing:border-box}' +
        'html[data-theme="dark"] #v372PermCard{background:#16191F;color:#F2F4F8}' +
        '#v372PermCard *{box-sizing:border-box}' +
        '.v372permHead{display:flex;align-items:center;gap:8px;margin:0 0 4px}' +
        '.v372permHead b{flex:1;min-width:0;font-size:16px;font-weight:900;letter-spacing:-.2px}' +
        '.v372permX{flex:none;width:32px;height:32px;border-radius:50%;border:1px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v372permSub{margin:0 2px 10px;font-size:11.5px;font-weight:700;line-height:1.45;color:#5B6472;word-break:keep-all}' +
        'html[data-theme="dark"] .v372permSub{color:#BAC2CF}' +
        '.v372permRow{display:flex;align-items:center;gap:9px;padding:10px 11px;margin:0 0 7px;border-radius:14px;border:1.5px solid rgba(128,128,128,.26);background:rgba(128,128,128,.05)}' +
        '.v372permChk{flex:none;width:26px;height:26px;border-radius:8px;display:inline-flex;align-items:center;justify-content:center;font-size:15px;font-weight:900;background:#ECEEF3;color:#8A93A3}' +
        '.v372permChk.ok{background:#DCFCE7;color:#15803D}' +
        'html[data-theme="dark"] .v372permChk{background:#252B36;color:#8C95A6}' +
        'html[data-theme="dark"] .v372permChk.ok{background:#123A22;color:#4ADE80}' +
        '.v372permLab{flex:1;min-width:0;font-size:13.5px;font-weight:900;line-height:1.25}' +
        '.v372permLab small{display:block;margin-top:2px;font-size:10.5px;font-weight:700;color:#6E7686}' +
        'html[data-theme="dark"] .v372permLab small{color:#9AA4B5}' +
        '.v372permGo{flex:none;min-height:34px;padding:5px 12px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v372permGo.off{background:transparent;border-color:rgba(128,128,128,.45);color:inherit}' +
        '.v372permGo:disabled{opacity:.55;cursor:default}' +
        '.v372permFoot{width:100%;min-height:44px;margin-top:4px;border-radius:13px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        /* BeeChat 첫 진입 알림 안내 바 */
        '#v372NotifBar{position:fixed;left:10px;right:10px;top:calc(62px + env(safe-area-inset-top,0px));z-index:99997;display:flex;align-items:center;gap:8px;padding:10px 11px;border-radius:16px;background:#1D212A;color:#F2F4F8;border:1.5px solid #3B4354;box-shadow:0 8px 24px rgba(0,0,0,.4);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:12px;font-weight:800;line-height:1.35}' +
        '#v372NotifBar[hidden]{display:none !important}' +
        '#v372NotifBar .v372nbTx{flex:1;min-width:0;word-break:keep-all}' +
        '#v372NotifBar button{flex:none;min-height:34px;padding:5px 11px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '#v372NotifBar button.ghost{background:transparent;border-color:#5B6472;color:#D5DBE6}' +
        '#v372NotifBar.warn{border-color:#B45309;background:#3A2A10}' +
        /* 헤더 기준선 정렬용 슬롯 변수 */
        'html.v356topon #aiModal .procard,html.v356topon #v276CommModal .procard{padding-top:calc(16px + var(--v372sloth,0px)) !important}' +
        '#aiModal .procard,#v276CommModal .procard{padding-top:calc(16px + var(--v372sloth,0px)) !important}' +
        '#v356TopSlot[data-v372-empty="1"]{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  function ensurePermBtn(){
    try{
      ensurePermCss();
      var grid = document.querySelector ? document.querySelector('#setModal .v234setgrid, #setModal .v234setgrid') : null;
      if (!grid) return;
      var b = el('v372PermBtn');
      if (!b){
        b = document.createElement('button'); b.type = 'button'; b.id = 'v372PermBtn'; b.className = 'v234setbtn3';
        b.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} openPermSheet(); }, false);
        grid.appendChild(b);
      }
      var lab = t('permBtn');
      if (b.textContent !== lab) b.textContent = lab;
    }catch(e){}
  }

  function paintPermSheet(){
    try{
      var card = el('v372PermCard'); if (!card) return;
      var s = permState();
      var h = '<div class="v372permHead"><b>' + t('permTitle') + '</b><button type="button" class="v372permX" id="v372PermX" aria-label="' + t('permClose') + '">✕</button></div>' +
        '<p class="v372permSub">' + t('permSub') + '</p>';
      for (var i = 0; i < PERM_IDS.length; i++){
        var id = PERM_IDS[i], ok = !!s[id];
        var sub = s.web ? '<small>' + t('permWeb') + '</small>' : '';
        h += '<div class="v372permRow" data-v372-perm="' + id + '" data-ok="' + (ok ? '1' : '0') + '">' +
          '<span class="v372permChk' + (ok ? ' ok' : '') + '" aria-hidden="true">' + (ok ? '✅' : '⬜') + '</span>' +
          '<span class="v372permLab">' + t(permKey(id)) + sub + '</span>' +
          '<button type="button" class="v372permGo' + (ok ? ' off' : '') + '" data-v372-permgo="' + id + '"' + (ok || s.web ? ' disabled' : '') + '>' + (ok ? t('permOk') : t('permAllow')) + '</button>' +
          '</div>';
      }
      h += '<button type="button" class="v372permFoot" id="v372PermCloseBtn">' + t('permClose') + '</button>';
      card.innerHTML = h;
      var x = el('v372PermX'); if (x) x.addEventListener('click', closePermSheet, false);
      var cl = el('v372PermCloseBtn'); if (cl) cl.addEventListener('click', closePermSheet, false);
      var gos = card.querySelectorAll('[data-v372-permgo]');
      for (var j = 0; j < gos.length; j++){
        gos[j].addEventListener('click', function(ev){
          try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
          var pid = this.getAttribute('data-v372-permgo') || '';
          var r = permRequest(pid);
          if (r === 'granted'){ toast(t('permDone')); paintPermSheet(); }
          else { setTimeout(paintPermSheet, 700); setTimeout(paintPermSheet, 1800); }
        }, false);
      }
    }catch(e){}
  }
  var permPoll = 0;
  function openPermSheet(){
    try{
      ensurePermCss();
      var m = el('v372PermSheet');
      if (!m){
        m = document.createElement('div'); m.id = 'v372PermSheet'; m.hidden = true;
        m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
        m.innerHTML = '<div id="v372PermCard"></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function(ev){ try{ if (ev && ev.target === m) closePermSheet(); }catch(e0){} }, false);
      }
      m.hidden = false;
      paintPermSheet();
      try{ clearInterval(permPoll); }catch(e1){}
      permPoll = setInterval(function(){ if (el('v372PermSheet') && !el('v372PermSheet').hidden) paintPermSheet(); else { clearInterval(permPoll); permPoll = 0; } }, 900);
      return true;
    }catch(e){ return false; }
  }
  function closePermSheet(){
    try{ clearInterval(permPoll); permPoll = 0; }catch(e0){}
    var m = el('v372PermSheet'); if (m) m.hidden = true;
  }

  /* =====================================================================
     3. BeeChat 첫 진입 알림 권한 1회 요청 + 거부 시 안내 (B3)
     ===================================================================== */
  var notifBarMode = '';
  function ensureNotifBar(){
    try{
      ensurePermCss();
      var st = null;
      try{ st = (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) ? JB_CH3_MESSENGER.getState() : null; }catch(e0){}
      var open = ch3Open();
      if (!open || !st || !st.open || st.view === 'room' && false) { hideNotifBar(); return; }
      if (!hasBridge()) { hideNotifBar(); return; }
      var s = permState();
      if (s.notif){ if (notifBarMode) notifBarMode = ''; hideNotifBar(); return; }
      if (notifBarMode === 'warn') return;
      if (lsGet(LS_NOTIF_ASKED) === '1'){
        /* 한 번 물어본 뒤(나중에/거부)에는 조용히 둔다 — 설정 시트에서 다시 허용 */
        if (notifBarMode !== 'dismissed'){ notifBarMode = 'dismissed'; hideNotifBar(); }
        return;
      }
      if (!notifBarMode) showNotifBar('ask');
    }catch(e){}
  }
  function hideNotifBar(){
    var b = el('v372NotifBar'); if (b) b.hidden = true;
    if (notifBarMode !== 'warn') notifBarMode = '';
  }
  function showNotifBar(mode){
    try{
      var b = el('v372NotifBar');
      if (!b){
        b = document.createElement('div'); b.id = 'v372NotifBar';
        (document.body || document.documentElement).appendChild(b);
      }
      notifBarMode = mode;
      if (mode === 'ask'){
        b.classList.remove('warn');
        b.innerHTML = '<span class="v372nbTx">' + t('notifAsk') + '</span>' +
          '<button type="button" id="v372NotifAllow">' + t('notifAllow') + '</button>' +
          '<button type="button" class="ghost" id="v372NotifLater">' + t('notifLater') + '</button>';
        var a = el('v372NotifAllow'); if (a) a.addEventListener('click', function(ev){
          try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
          lsSet(LS_NOTIF_ASKED, '1');
          var r = permRequest('notif');
          if (r === 'granted'){ toast(t('permDone')); hideNotifBar(); notifBarMode = 'askDone'; }
          else { setTimeout(function(){ try{ var s = permState(); if (s.notif){ toast(t('permDone')); hideNotifBar(); } else { showNotifBar('warn'); } }catch(e1){} }, 1400); }
        }, false);
        var l = el('v372NotifLater'); if (l) l.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} lsSet(LS_NOTIF_ASKED, '1'); notifBarMode = 'dismissed'; hideNotifBar(); }, false);
      } else {
        b.classList.add('warn');
        b.innerHTML = '<span class="v372nbTx">' + t('notifDenied') + '</span>' +
          '<button type="button" id="v372NotifSet">' + t('notifOpenSet') + '</button>';
        var g = el('v372NotifSet'); if (g) g.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} permRequest('notif_settings'); }, false);
      }
      b.hidden = false;
    }catch(e){}
  }

  /* =====================================================================
     4. 바로가기 → BeeChat 직행 (D) + jb342 훅
     ===================================================================== */
  function saveLastSoon(){
    try{ clearTimeout(saveLastSoon._t); }catch(e0){}
    saveLastSoon._t = setTimeout(function(){ try{ captureLast(); }catch(e){} }, 400);
  }
  function openBeeChat(opts){
    opts = opts || {};
    if (typeof window.jbOpenMessenger !== 'function') return false;
    var o = {};
    var tab = String(opts.tab || '').toLowerCase();
    if (tab === 'friends' || tab === 'chats' || tab === 'groups' || tab === 'requests') o.tab = tab;
    if (opts.roomId) o.roomId = String(opts.roomId);
    try{
      var cm = el('v276CommModal'); if (cm && !cm.hidden) cm.hidden = true;
    }catch(e1){}
    try{ if (window.jbOpenMessenger(o)){ saveLastSoon(); return true; } }catch(e2){}
    return false;
  }
  try{
    window.jb342OpenBeeChatHook = function(q){
      var qq = q || {};
      try{ window.__jb372DeepAt = Date.now(); }catch(eD){}
      if (typeof window.jbOpenMessenger !== 'function') return false;
      try{ if (window.v342 && typeof v342.dismissPush === 'function'){ } }catch(e0){}
      var o = {};
      var tab = String(qq.tab || '').toLowerCase();
      if (tab === 'friends' || tab === 'chats' || tab === 'groups' || tab === 'requests') o.tab = tab;
      if (qq.room) o.roomId = String(qq.room);
      if (qq.open === 'chat' && !o.tab) o.tab = 'chats';
      try{ if (window.jbOpenMessenger(o)){ saveLastSoon(); return true; } }catch(e1){}
      return false;
    };
  }catch(eH){}

  /* =====================================================================
     5. 화면 유지 · 복원 (S2) — 콜드 스타트만 설정 메인
     ===================================================================== */
  var bootAt = Date.now(), _loadMode = null, _lastSig = '';
  function curScreen(){
    try{ if (window.jb371Modes && typeof window.jb371Modes.currentScreen === 'function') return window.jb371Modes.currentScreen(); }catch(e0){}
    if (ch3Open()) return 'beechat';
    var cm = el('v276CommModal'); if (cm && !cm.hidden) return 'community';
    var ai = el('aiModal'); if (ai && !ai.hidden) return 'assistant';
    return 'translator';
  }
  function snapshot(){
    var scr = curScreen();
    var o = { screen: scr, at: Date.now() };
    try{
      var st = (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) ? JB_CH3_MESSENGER.getState() : null;
      if (st && st.open){
        o.tab = String(st.tab || 'friends');
        if (st.view === 'room' && st.roomId) o.roomId = String(st.roomId);
      }
    }catch(e0){}
    return o;
  }
  function readLast(){
    try{ var o = JSON.parse(localStorage.getItem(LS_LAST) || 'null'); return (o && typeof o === 'object') ? o : null; }catch(e){ return null; }
  }
  function captureLast(){
    if (Date.now() - bootAt < 1800) return false;
    if (_loadMode === null) return false;
    /* 바로가기/딥링크로 막 연 경우 그 화면을 우선 저장하지 않는다 */
    try{ if (Date.now() - (window.__jb372DeepAt || 0) < 2500) return false; }catch(e0){}
    var o = snapshot();
    var sig = JSON.stringify([o.screen, o.tab || '', o.roomId || '']);
    if (sig === _lastSig) return false;
    _lastSig = sig;
    try{ localStorage.setItem(LS_LAST, JSON.stringify(o)); }catch(e1){}
    return true;
  }
  function closeCh3(){ try{ var a = el('ch3App'); if (a && !a.hidden){ if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); else a.hidden = true; } }catch(e){} }
  function closeComm(){ try{ var cm = el('v276CommModal'); if (cm && !cm.hidden){ cm.hidden = true; try{ cm.classList.remove('v276slidein'); }catch(e0){} try{ cm.style.transform = ''; cm.style.transition = ''; }catch(e1){} } }catch(e){} }
  function openCommunityLeft(){
    try{ var cm = el('v276CommModal'); if (cm && !cm.hidden) return true; }catch(e0){}
    /* 여행자 커뮤니티는 여행 비서 화면 위에 뜬다 — 비서가 닫혀 있으면 먼저 연다 */
    try{
      var ai = el('aiModal');
      if ((!ai || ai.hidden) && window.jb175 && typeof window.jb175.openAssistant === 'function') window.jb175.openAssistant();
    }catch(eA){}
    try{ if (window.jb356Ch3 && typeof window.jb356Ch3.openCommunityFromLauncher === 'function' && window.jb356Ch3.openCommunityFromLauncher()) return true; }catch(e1){}
    try{ if (window.jb276 && typeof window.jb276.openCommunity === 'function' && window.jb276.openCommunity('left')) return true; }catch(e2){}
    try{ var cm2 = el('v276CommModal'); var ai2 = el('aiModal'); if (cm2 && (!ai2 || !ai2.hidden)){ cm2.hidden = false; return true; } }catch(e3){}
    return false;
  }
  function restoreLast(){
    var o = readLast(); if (!o || !o.screen) return false;
    var scr = String(o.screen);
    if (scr === 'beechat'){
      var ok = openBeeChat({ tab: o.tab, roomId: o.roomId });
      return ok;
    }
    closeCh3();
    if (scr === 'community'){
      return openCommunityLeft();
    }
    closeComm();
    if (scr === 'assistant'){
      var ai = el('aiModal');
      if ((!ai || ai.hidden) && window.jb175 && typeof window.jb175.openAssistant === 'function'){ try{ window.jb175.openAssistant(); return true; }catch(e0){} }
      return !!(ai && !ai.hidden);
    }
    /* translator */
    try{ if (window.jb175 && typeof window.jb175.toTranslator === 'function') window.jb175.toTranslator(); }catch(e1){}
    return true;
  }
  function onPageLoad(fresh){
    var isFresh = (fresh === true || fresh === 1 || fresh === '1' || fresh === 'true');
    _loadMode = isFresh ? 'fresh' : 'restore';
    try{ sessionStorage.setItem(SS_ALIVE, '1'); }catch(e0){}
    if (isFresh){
      try{ localStorage.removeItem(LS_LAST); }catch(e1){}
      _lastSig = '';
      return 'fresh';
    }
    if (Date.now() - (window.__jb372DeepAt || 0) < 1500) return 'deeplink';
    var r = false;
    try{ r = restoreLast(); }catch(e2){ r = false; }
    try{ _lastSig = ''; }catch(e3){}
    return r ? 'restore' : 'none';
  }
  try{ window.jb372OnPageLoad = onPageLoad; }catch(eP){}
  try{ window.jb372OnFcmToken = function(tok){ try{ if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.ensurePushRegistered === 'function') JB_CH3_MESSENGER.ensurePushRegistered(); }catch(e){} return true; }; }catch(eT){}
  try{ window.jb372PermChanged = function(){ try{ if (el('v372PermSheet') && !el('v372PermSheet').hidden) paintPermSheet(); }catch(e){} return true; }; }catch(ePM){}

  /* =====================================================================
     6. 헤더 기준선 정렬 (S3) — 빈 상단 슬롯 제거 + 양 화면 같은 padding-top
     ===================================================================== */
  function fixTopSlot(){
    try{
      var slot = el('v356TopSlot'); var root = document.documentElement; if (!slot || !root) return;
      /* 측정 전에 우리가 붙였던 숨김 표시를 먼저 떼어 실제 높이를 잰다 */
      if (slot.getAttribute('data-v372-empty') === '1') slot.removeAttribute('data-v372-empty');
      var on = slot.classList && slot.classList.contains('on');
      var vis = 0, maxH = 0;
      if (on){
        var kids = slot.children || [];
        for (var i = 0; i < kids.length; i++){
          var c = kids[i]; if (!c || c.hidden) continue;
          var cs = window.getComputedStyle ? getComputedStyle(c) : null;
          if (cs && (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0)) continue;
          var cr = c.getBoundingClientRect();
          if (cr.height > 6){ vis++; if (cr.height > maxH) maxH = cr.height; }
        }
      }
      if (vis > 0){
        slot.removeAttribute('data-v372-empty');
        var full = Math.round(slot.getBoundingClientRect().height || 0);
        root.style.setProperty('--v372sloth', (full > 0 ? full : Math.round(maxH) + 3) + 'px');
        return;
      }
      /* 슬롯이 켜져 있지만 보이는 막대가 없다 → 남는 위쪽 빈 자리만 숨긴다 (높이가 8px 넘을 때만) */
      root.style.setProperty('--v372sloth', '0px');
      if (on && Math.round(slot.getBoundingClientRect().height || 0) > 8) slot.setAttribute('data-v372-empty', '1');
    }catch(e){}
  }

  /* =====================================================================
     7. 첫 안내 문구 현행화 (C) · 유휴 사전 로드 (F4) · FCM 즉시 fetch 훅 (F5)
     ===================================================================== */
  var COACH = {
    ko:'탭하면 바텀시트 · 꾹 누르면 숨은 기능이 나와요',
    en:'Tap for the bottom sheet · press and hold for hidden features',
    ja:'タップでボトムシート・長押しで隠れた機能',
    zh:'点按打开底部面板 · 长按显示隐藏功能',
    th:'แตะเพื่อเปิดแผงด้านล่าง · กดค้างเพื่อดูฟังก์ชันที่ซ่อนอยู่',
    vi:'Chạm để mở bảng dưới · nhấn giữ để xem tính năng ẩn',
    es:'Toca para el panel inferior · mantén pulsado para funciones ocultas', ru:'Нажмите, чтобы открыть нижний лист · нажмите и удерживайте, чтобы открыть скрытые функции'
  };
  function overrideCoach(){
    try{ if (window.jb215 && window.jb215.i18n) window.jb215.i18n.v275CoachMsg = COACH; }catch(e0){}
    try{ if (window.V215_I18N) window.V215_I18N.v275CoachMsg = COACH; }catch(e1){}
    try{ if (window.V275_T) window.V275_T.v275CoachMsg = COACH; }catch(e2){}
    try{
      var b = el('v275Bubble');
      if (b && /꾹 누르면 숨은 기능이 나와요/.test(String(b.textContent || ''))) b.textContent = L(COACH);
    }catch(e3){}
  }
  function preload(){
    try{ if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.preload === 'function') JB_CH3_MESSENGER.preload(); }catch(e0){}
  }
  function wrapPushHook(){
    try{
      var orig = window.jb342OnPushHook;
      if (typeof orig !== 'function' || orig.__v372wrap) return;
      var w = function(d){
        var r = false;
        try{ r = orig.apply(this, arguments); }catch(e0){ r = false; }
        try{
          var ty = String((d && d.type) || ''), wty = String((d && d.workerType) || '');
          var isMsg = (ty === 'ch3_msg' || ty === 'ch3_message' || wty === 'ch3_message' || !!(d && (d.roomId || d.msgId || d.messageId)));
          if (isMsg && window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.pollNow === 'function'){
            setTimeout(function(){ try{ JB_CH3_MESSENGER.pollNow(); }catch(eP){} }, 30);
          }
        }catch(e1){}
        return r;
      };
      w.__v372wrap = true;
      window.jb342OnPushHook = w;
    }catch(e2){}
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function tick(){
    try{ wireSingleToast(); }catch(eTW){}
    try{ ensurePermBtn(); }catch(e0){}
    try{ fixTopSlot(); }catch(e1){}
    try{ if (ch3Open()) ensureNotifBar(); else { var b = el('v372NotifBar'); if (b && !b.hidden) hideNotifBar(); } }catch(e2){}
    try{ captureLast(); }catch(e3){}
  }
  function init(){
    try{ ensurePermCss(); }catch(e0){}
    try{ wireSingleToast(); }catch(e1){}
    try{ ensurePermBtn(); }catch(e2){}
    try{ fixTopSlot(); }catch(e3){}
    try{
      if (!hasBridge()){
        /* 웹(브라우저): 같은 탭 새로고침이면 화면 복원 */
        var alive = false; try{ alive = sessionStorage.getItem(SS_ALIVE) === '1'; }catch(e4){}
        onPageLoad(!alive);
      } else {
        /* 앱: MainActivity.onPageFinished 가 jb372OnPageLoad(fresh) 를 부른다 — 안 오면 콜드 스타트로 본다 */
        setTimeout(function(){ if (_loadMode === null) onPageLoad(true); }, 1800);
      }
    }catch(e5){}
    try{ overrideCoach(); }catch(eC){}
    try{ wrapPushHook(); }catch(eW0){}
    try{ setTimeout(overrideCoach, 700); setTimeout(overrideCoach, 2000); setTimeout(wrapPushHook, 1200); setTimeout(wrapPushHook, 3000); }catch(eC2){}
    try{ setTimeout(preload, 1300); setTimeout(function(){ try{ if (window.jb342OnPushHook && !window.jb342OnPushHook.__v372wrap) wrapPushHook(); }catch(e0){} }, 2600); }catch(eP0){}
    try{ setTimeout(tick, 60); setTimeout(tick, 350); setTimeout(tick, 1200); setTimeout(tick, 2400); }catch(e6){}
    try{ setInterval(function(){ try{ if (typeof window.v338PollSkip === 'function' && window.v338PollSkip('v372')) return; }catch(eP){} tick(); }, 800); }catch(e7){}   /* v390 ⚡ 500ms → 800ms */
    try{ window.addEventListener('focus', function(){ try{ if (el('v372PermSheet') && !el('v372PermSheet').hidden) paintPermSheet(); }catch(e8){} }); }catch(e9){}
    try{ document.addEventListener('visibilitychange', function(){ if (!document.hidden){ try{ if (el('v372PermSheet') && !el('v372PermSheet').hidden) paintPermSheet(); }catch(eA){} } }); }catch(eB){}
  }
  try{
    if (typeof window !== 'undefined'){
      window.jb372 = {
        version: VERSION, T: T, t: t,
        curScreen: curScreen, snapshot: snapshot, readLast: readLast, capture: captureLast, restore: restoreLast,
        onPageLoad: onPageLoad, lastMode: function(){ return _loadMode; },
        openBeeChat: openBeeChat, permState: permState, permRequest: permRequest,
        openPermSheet: openPermSheet, closePermSheet: closePermSheet,
        showNotifBar: showNotifBar, hideNotifBar: hideNotifBar,
        queueToast: queueToast, fixTopSlot: fixTopSlot,
        keys: { last: LS_LAST, notifAsked: LS_NOTIF_ASKED, alive: SS_ALIVE }
      };
    }
  }catch(eW){}
  try{
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
