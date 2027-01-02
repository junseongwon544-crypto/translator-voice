/* =====================================================================
   v355 ② 🚨 가족 SOS 홈 화면 위젯 설정 (modules/v355-sos-widget.js)
     · 네이티브 Android AppWidgetProvider(SosWidgetProvider · 기본 2×2 · 리사이즈 가능 · 고대비 빨간 SOS 카드) 설정 UI
     · 가족·지인 이름·전화번호 입력 + 📲 홈 화면에 위젯 추가(requestPinAppWidget) 버튼
     · 119·112·911 등 공공 긴급번호는 기본값·예시·저장 모두 차단 (가족·지인 번호 전용)
     · 저장 → localStorage(jb355_sos_v1) + AndroidBridge.setSosWidget(...) 로 위젯 SharedPreferences 동기화
     · 위젯 기본 동작은 ACTION_DIAL (CALL_PHONE 권한 없음 · Play 심사 안전)
     · ⚙️ 설정(#setModal) 안 「자주 쓰는 항목」 바로 아래에 박스(#v355SosBox)로 붙는다
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V355S_T = {
    head:{ko:'🚨 가족 SOS 위젯', en:'🚨 Family SOS widget', ja:'🚨 家族 SOS ウィジェット', zh:'🚨 家人 SOS 小组件', th:'🚨 วิดเจ็ต SOS ครอบครัว', vi:'🚨 Tiện ích SOS gia đình', es:'🚨 Widget SOS familiar', ru:'🚨 Семейный виджет SOS'},
    lead:{ko:'홈 화면에 놓는 2×2 큰 빨간 SOS 카드 — 이름·번호를 누르면 전화 걸기 화면이 바로 열려요. 가족·지인 번호만 넣고, 119·112·911 같은 공공 긴급번호는 넣을 수 없어요.', en:'A big red 2×2 SOS card on your home screen — tapping a name or number opens the phone dialer. Use only family or friend numbers; public emergency numbers like 119, 112 or 911 cannot be entered.', ja:'ホーム画面に置く 2×2 の大きな赤い SOS カード — 名前や番号を押すと電話発信画面がすぐ開きます。家族・知人の番号だけを入れ、119・112・911 などの公的緊急番号は登録できません。', zh:'放在主屏幕上的 2×2 大红色 SOS 卡片 — 点姓名或号码会直接打开拨号界面。只填写家人或朋友的号码，119、112、911 等公共紧急号码不能填写。', th:'การ์ด SOS สีแดงขนาด 2×2 บนหน้าจอหลัก — แตะชื่อหรือเบอร์จะเปิดหน้าจอโทรออกทันที ใส่เฉพาะเบอร์ครอบครัวหรือคนรู้จัก เบอร์ฉุกเฉินอย่าง 119, 112 หรือ 911 ใส่ไม่ได้', vi:'Thẻ SOS đỏ lớn 2×2 trên màn hình chính — chạm tên hoặc số sẽ mở ngay màn hình gọi điện. Chỉ nhập số của gia đình hoặc bạn bè; không thể nhập số khẩn cấp công cộng như 119, 112, 911.', es:'Tarjeta SOS roja grande 2×2 en la pantalla de inicio — al tocar un nombre o número se abre el marcador. Pon solo números de familiares o amigos; los números de emergencia públicos como 119, 112 o 911 no se pueden escribir.', ru:'Большая красная карточка SOS 2×2 на главном экране — нажатие на имя или номер открывает номеронабиратель телефона. Используйте только номера членов семьи или друзей; Номера экстренных служб, такие как 119, 112 или 911, ввести невозможно.'},
    name1:{ko:'1. 이름', en:'1. Name', ja:'1. 名前', zh:'1. 姓名', th:'1. ชื่อ', vi:'1. Tên', es:'1. Nombre', ru:'1. Имя'},
    num1:{ko:'1. 전화번호', en:'1. Phone number', ja:'1. 電話番号', zh:'1. 电话号码', th:'1. เบอร์โทร', vi:'1. Số điện thoại', es:'1. Número de teléfono', ru:'1. Номер телефона'},
    name2:{ko:'2. 이름 (선택)', en:'2. Name (optional)', ja:'2. 名前(任意)', zh:'2. 姓名（可选）', th:'2. ชื่อ (ไม่บังคับ)', vi:'2. Tên (tùy chọn)', es:'2. Nombre (opcional)', ru:'2. Имя (необязательно)'},
    num2:{ko:'2. 전화번호 (선택)', en:'2. Phone number (optional)', ja:'2. 電話番号(任意)', zh:'2. 电话号码（可选）', th:'2. เบอร์โทร (ไม่บังคับ)', vi:'2. Số điện thoại (tùy chọn)', es:'2. Número de teléfono (opcional)', ru:'2. Номер телефона (необязательно)'},
    confirm:{ko:'2초 안에 두 번 눌러야 전화 걸기 (오터치 방지)', en:'Require a second tap within 2 seconds (prevents accidental calls)', ja:'2秒以内に2回タップで発信（誤タップ防止）', zh:'2秒内点两次才拨号（防误触）', th:'ต้องแตะสองครั้งภายใน 2 วินาทีจึงจะโทร (กันกดพลาด)', vi:'Phải nhấn hai lần trong 2 giây mới gọi (tránh chạm nhầm)', es:'Pedir un segundo toque en 2 segundos (evita llamadas accidentales)', ru:'Требовать второго касания в течение 2 секунд (предотвращает случайные вызовы)'},
    save:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    pin:{ko:'📲 홈 화면에 위젯 추가', en:'📲 Add widget to home screen', ja:'📲 ホーム画面にウィジェット追加', zh:'📲 添加小组件到主屏幕', th:'📲 เพิ่มวิดเจ็ตที่หน้าจอหลัก', vi:'📲 Thêm tiện ích ra màn hình chính', es:'📲 Añadir widget a la pantalla de inicio', ru:'📲 Добавить виджет на главный экран'},
    saved:{ko:'저장했어요 · 홈 화면 SOS 위젯에 바로 반영돼요', en:'Saved · your home screen SOS widget updates right away', ja:'保存しました · ホーム画面の SOS ウィジェットにすぐ反映されます', zh:'已保存 · 主屏幕 SOS 小组件会立即更新', th:'บันทึกแล้ว · วิดเจ็ต SOS บนหน้าจอหลักอัปเดตทันที', vi:'Đã lưu · tiện ích SOS trên màn hình chính cập nhật ngay', es:'Guardado · el widget SOS de la pantalla de inicio se actualiza al instante', ru:'Сохранено · Виджет SOS на главном экране обновляется сразу же.'},
    savedWeb:{ko:'저장했어요 · 앱에서 홈 화면 위젯에 반영돼요', en:'Saved · the app applies it to the home screen widget', ja:'保存しました · アプリでホーム画面ウィジェットに反映されます', zh:'已保存 · 在应用中同步到主屏幕小组件', th:'บันทึกแล้ว · แอปจะนำไปใช้กับวิดเจ็ตหน้าจอหลัก', vi:'Đã lưu · ứng dụng sẽ áp dụng lên tiện ích màn hình chính', es:'Guardado · la app lo aplica al widget de la pantalla de inicio', ru:'Сохранено · приложение применяет его к виджету на главном экране.'},
    blocked:{ko:'119·112·911 같은 공공 긴급번호는 넣을 수 없어요 · 가족·지인 번호만 저장해요', en:'Public emergency numbers like 119, 112 or 911 cannot be entered · save only family or friend numbers', ja:'119・112・911 などの公的緊急番号は登録できません · 家族・知人の番号だけ保存してください', zh:'不能填写 119、112、911 等公共紧急号码 · 只保存家人或朋友号码', th:'ใส่เบอร์ฉุกเฉินอย่าง 119, 112 หรือ 911 ไม่ได้ · บันทึกเฉพาะเบอร์ครอบครัวหรือคนรู้จัก', vi:'Không thể nhập số khẩn cấp công cộng như 119, 112, 911 · chỉ lưu số gia đình hoặc bạn bè', es:'No se pueden poner números de emergencia públicos como 119, 112 o 911 · guarda solo números de familiares o amigos', ru:'Номера служб экстренной помощи, такие как 119, 112 или 911, ввести невозможно · сохраняйте только номера членов семьи или друзей.'},
    empty:{ko:'이름과 전화번호를 입력해 주세요', en:'Enter a name and phone number', ja:'名前と電話番号を入力してください', zh:'请输入姓名和电话号码', th:'กรุณากรอกชื่อและเบอร์โทร', vi:'Hãy nhập tên và số điện thoại', es:'Escribe un nombre y un número de teléfono', ru:'Введите имя и номер телефона'},
    badNum:{ko:'전화번호를 다시 확인해 주세요', en:'Please check the phone number', ja:'電話番号をもう一度確認してください', zh:'请再确认电话号码', th:'กรุณาตรวจสอบเบอร์โทรอีกครั้ง', vi:'Vui lòng kiểm tra lại số điện thoại', es:'Revisa el número de teléfono', ru:'Пожалуйста, проверьте номер телефона'},
    pinRequested:{ko:'홈 화면에 SOS 위젯을 놓을 수 있어요 · 확인을 눌러 주세요', en:'You can place the SOS widget on your home screen · tap Confirm', ja:'ホーム画面に SOS ウィジェットを置けます · 確認を押してください', zh:'可以把 SOS 小组件放到主屏幕 · 请点确认', th:'วางวิดเจ็ต SOS ที่หน้าจอหลักได้ · กดยืนยัน', vi:'Bạn có thể đặt tiện ích SOS lên màn hình chính · hãy nhấn Xác nhận', es:'Puedes poner el widget SOS en la pantalla de inicio · pulsa Confirmar', ru:'Вы можете разместить виджет SOS на главном экране · нажмите «Подтвердить».'},
    pinPinned:{ko:'이미 홈 화면에 SOS 위젯이 있어요', en:'The SOS widget is already on your home screen', ja:'ホーム画面に SOS ウィジェットがすでにあります', zh:'主屏幕上已经有 SOS 小组件', th:'มีวิดเจ็ต SOS บนหน้าจอหลักอยู่แล้ว', vi:'Đã có tiện ích SOS trên màn hình chính', es:'El widget SOS ya está en la pantalla de inicio', ru:'Виджет SOS уже на вашем главном экране.'},
    pinUnsupported:{ko:'홈 화면 빈 곳을 1초 꾹 누르면 위젯 목록에서 「June bee SOS」를 고를 수 있어요', en:'Long-press an empty spot on the home screen and pick June bee SOS from the widget list', ja:'ホーム画面の空いた場所を1秒長押しし、ウィジェット一覧から「June bee SOS」を選んでください', zh:'长按主屏幕空白处 1 秒，在小组件列表里选择「June bee SOS」', th:'กดค้างที่พื้นที่ว่างบนหน้าจอหลัก 1 วินาที แล้วเลือก June bee SOS จากรายการวิดเจ็ต', vi:'Nhấn giữ 1 giây vào chỗ trống trên màn hình chính rồi chọn June bee SOS trong danh sách tiện ích', es:'Mantén pulsado 1 segundo un espacio libre de la pantalla de inicio y elige June bee SOS en la lista de widgets', ru:'Нажмите и удерживайте пустое место на главном экране и выберите June Bee SOS из списка виджетов.'},
    pinWeb:{ko:'홈 화면 위젯은 앱(APK)에서 놓을 수 있어요', en:'Home screen widgets can be placed in the June bee app', ja:'ホーム画面ウィジェットは June bee アプリから置けます', zh:'主屏幕小组件可在 June bee 应用中添加', th:'วางวิดเจ็ตหน้าจอหลักได้ในแอป June bee', vi:'Có thể đặt tiện ích màn hình chính trong ứng dụng June bee', es:'El widget se puede colocar en la app June bee', ru:'Виджеты главного экрана можно разместить в приложении June Bee.'}
  };
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function t(k, vars){
    var row = V355S_T[k] || {};
    var s = String(row[lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  var LS_KEY = 'jb355_sos_v1';
  /* 공공 긴급·신고 단축번호 — 기본값·예시·저장 모두 차단 */
  var BLOCKED = ['110', '112', '113', '117', '118', '119', '122', '125', '129', '911', '1339'];
  function sanitize(raw){
    var s = String(raw == null ? '' : raw).replace(/^\s+|\s+$/g, '');
    var out = '';
    for(var i = 0; i < s.length; i++){
      var ch = s.charAt(i);
      if(ch >= '0' && ch <= '9') out += ch;
      else if(ch === '+' && i === 0) out += ch;
    }
    return out;
  }
  function isEmergency(raw){
    var s = String(raw == null ? '' : raw).replace(/^\s+|\s+$/g, '');
    if(s.charAt(0) === '+') return false;
    var d = sanitize(s);
    if(!d) return false;
    return BLOCKED.indexOf(d) >= 0;
  }
  function load(){
    try{
      var o = JSON.parse(lsGet(LS_KEY) || '{}') || {};
      return {
        name1:String(o.name1 || ''), num1:String(o.num1 || ''),
        name2:String(o.name2 || ''), num2:String(o.num2 || ''),
        confirm2tap:!!o.confirm2tap
      };
    }catch(e){ return { name1:'', num1:'', name2:'', num2:'', confirm2tap:false }; }
  }
  function store(o){ try{ lsSet(LS_KEY, JSON.stringify(o)); }catch(e){} }
  function bridge(){ try{ return window.AndroidBridge || null; }catch(e){ return null; } }
  function nativeCall(name, a, b, c, d, e){
    try{
      var br = bridge();
      if(br && typeof br[name] === 'function') return br[name](a, b, c, d, e);
    }catch(e0){}
    return null;
  }
  function installNative(){
    try{
      var N = window.AndroidNative;
      if(!N || typeof N !== 'object') return false;
      if(!N.requestPinSosWidget) N.requestPinSosWidget = function(){ var r = nativeCall('requestPinSosWidget'); return r == null ? '' : String(r); };
      if(!N.setSosWidget) N.setSosWidget = function(n1, p1, n2, p2, c2){
        var r = nativeCall('setSosWidget', String(n1 == null ? '' : n1), String(p1 == null ? '' : p1), String(n2 == null ? '' : n2), String(p2 == null ? '' : p2), !!c2);
        return r == null ? '' : String(r);
      };
      if(!N.getSosWidget) N.getSosWidget = function(){ var r = nativeCall('getSosWidget'); return r == null ? '' : String(r); };
      if(!N.sosWidgetCount) N.sosWidgetCount = function(){ var r = nativeCall('sosWidgetCount'); return Number(r) || 0; };
      return true;
    }catch(e){ return false; }
  }
  function pushNative(o){
    try{
      var r = nativeCall('setSosWidget', o.name1, o.num1, o.name2, o.num2, !!o.confirm2tap);
      return r == null ? '' : String(r);
    }catch(e){ return ''; }
  }
  function hasApp(){ try{ var b = bridge(); return !!(b && typeof b.setSosWidget === 'function'); }catch(e){ return false; } }

  function injectCss(){
    try{
      if(el('v355SosCss')) return;
      var st = document.createElement('style'); st.id = 'v355SosCss';
      st.textContent =
        '#v355SosBox{margin:2px 0 10px;padding:11px 11px 10px;border-radius:15px;border:1.5px solid rgba(220,38,38,.42);background:linear-gradient(180deg,rgba(254,226,226,.55),var(--bg,#fff));box-sizing:border-box}' +
        'html[data-theme="dark"] #v355SosBox{background:linear-gradient(180deg,rgba(127,29,29,.30),rgba(255,255,255,.02));border-color:rgba(252,165,165,.38)}' +
        '#v355SosBox .v355sHead{font-size:13.5px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
        '#v355SosBox .v355sLead{margin:5px 0 9px;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
        '#v355SosBox .v355sRow{display:flex;align-items:center;gap:6px;margin:0 0 6px}' +
        '#v355SosBox .v355sRow label{flex:0 0 104px;font-size:11.5px;font-weight:800;color:var(--ink,#0f172a);line-height:1.3}' +
        '#v355SosBox .v355sRow input{flex:1 1 auto;min-width:0;height:38px;padding:6px 10px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13px;font-weight:700;box-sizing:border-box}' +
        '#v355SosBox .v355sRow input.v355bad{border-color:#dc2626}' +
        '#v355SosBox .v355sChk{display:flex;align-items:center;gap:6px;margin:8px 0 4px;font-size:11.5px;font-weight:800;color:var(--ink,#0f172a);line-height:1.35}' +
        '#v355SosBox .v355sChk input{flex:0 0 auto;width:18px;height:18px}' +
        '#v355SosBox .v355sMsg{margin:6px 1px 0;font-size:11.5px;font-weight:800;line-height:1.4;color:var(--sub,#64748b);min-height:15px;word-break:keep-all}' +
        '#v355SosBox .v355sMsg.bad{color:#dc2626}' +
        '#v355SosBox .v355sMsg.ok{color:#15803d}' +
        'html[data-theme="dark"] #v355SosBox .v355sMsg.ok{color:#86efac}' +
        '#v355SosBox .v355sBtns{display:flex;gap:6px;margin-top:8px}' +
        '#v355SosBox .v355sBtn{flex:1 1 0;min-width:0;min-height:42px;padding:7px 8px;border-radius:12px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;line-height:1.2;cursor:pointer}' +
        '#v355SosBox .v355sBtn.primary{border-color:#dc2626;background:linear-gradient(135deg,#ef4444 0%,#dc2626 60%,#b91c1c 100%);color:#fff}' +
        '#v355SosBox .v355sBtn:active{transform:scale(.985)}' +
        '@media (max-width:360px){#v355SosBox .v355sRow label{flex-basis:88px;font-size:11px}#v355SosBox .v355sBtn{font-size:11.5px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function boxHtml(){
    return '<div class="v355sHead" id="v355SosHead">' + esc(t('head')) + '</div>' +
      '<p class="v355sLead" id="v355SosLead">' + esc(t('lead')) + '</p>' +
      '<div class="v355sRow"><label for="v355SosName1" id="v355SosName1Lab">' + esc(t('name1')) + '</label><input id="v355SosName1" type="text" autocomplete="off" maxlength="24" placeholder="' + esc(t('name1').replace(/^[0-9]+\.\s*/, '')) + '"></div>' +
      '<div class="v355sRow"><label for="v355SosNum1" id="v355SosNum1Lab">' + esc(t('num1')) + '</label><input id="v355SosNum1" type="tel" inputmode="tel" autocomplete="off" maxlength="20" placeholder="010-0000-0000"></div>' +
      '<div class="v355sRow"><label for="v355SosName2" id="v355SosName2Lab">' + esc(t('name2')) + '</label><input id="v355SosName2" type="text" autocomplete="off" maxlength="24"></div>' +
      '<div class="v355sRow"><label for="v355SosNum2" id="v355SosNum2Lab">' + esc(t('num2')) + '</label><input id="v355SosNum2" type="tel" inputmode="tel" autocomplete="off" maxlength="20"></div>' +
      '<label class="v355sChk" for="v355SosConfirm"><input type="checkbox" id="v355SosConfirm"><span id="v355SosConfirmLab">' + esc(t('confirm')) + '</span></label>' +
      '<p class="v355sMsg" id="v355SosMsg" role="status" aria-live="polite"></p>' +
      '<div class="v355sBtns">' +
        '<button type="button" class="v355sBtn primary" id="v355SosSave">' + esc(t('save')) + '</button>' +
        '<button type="button" class="v355sBtn" id="v355SosPin">' + esc(t('pin')) + '</button>' +
      '</div>';
  }
  function paintLabels(){
    try{
      var map = { v355SosHead:'head', v355SosLead:'lead', v355SosName1Lab:'name1', v355SosNum1Lab:'num1', v355SosName2Lab:'name2', v355SosNum2Lab:'num2', v355SosConfirmLab:'confirm', v355SosSave:'save', v355SosPin:'pin' };
      for(var id in map){ if(Object.prototype.hasOwnProperty.call(map, id)){ var n = el(id); if(n) n.textContent = t(map[id]); } }
    }catch(e){}
  }
  function syncInputs(){
    try{
      var o = load();
      var n1 = el('v355SosName1'); if(n1 && !n1.value) n1.value = o.name1;
      var p1 = el('v355SosNum1'); if(p1 && !p1.value) p1.value = o.num1;
      var n2 = el('v355SosName2'); if(n2 && !n2.value) n2.value = o.name2;
      var p2 = el('v355SosNum2'); if(p2 && !p2.value) p2.value = o.num2;
      var c = el('v355SosConfirm'); if(c) c.checked = !!o.confirm2tap;
    }catch(e){}
  }
  function setMsg(key, kind){
    try{
      var m = el('v355SosMsg'); if(!m) return;
      m.textContent = key ? t(key) : '';
      m.className = 'v355sMsg' + (kind ? ' ' + kind : '');
    }catch(e){}
  }
  function markBad(ids, bad){
    try{ for(var i = 0; i < ids.length; i++){ var n = el(ids[i]); if(n && n.classList){ if(bad) n.classList.add('v355bad'); else n.classList.remove('v355bad'); } } }catch(e){}
  }
  function ensureBox(){
    try{
      injectCss();
      var sm = el('setModal'); if(!sm || typeof document === 'undefined' || !document.body) return false;
      var card = sm.querySelector ? sm.querySelector('.procard') : null; if(!card) return false;
      var box = el('v355SosBox');
      if(!box){
        box = document.createElement('div'); box.id = 'v355SosBox';
        box.setAttribute('data-v355-sos', '1');
        box.innerHTML = boxHtml();
        var plan = el('v353PlanRow');
        var freq = el('v353FreqBox');
        var accAi = el('v353AccAi');
        var close = el('setCloseBtn');
        if(plan && plan.parentNode === card) card.insertBefore(box, plan.nextSibling);
        else if(freq && freq.parentNode === card) card.insertBefore(box, freq.nextSibling);
        else if(accAi && accAi.parentNode === card) card.insertBefore(box, accAi);
        else if(close && close.parentNode === card) card.insertBefore(box, close);
        else card.appendChild(box);
        var sv = el('v355SosSave'); if(sv) sv.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} save(); });
        var pn = el('v355SosPin'); if(pn) pn.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} pin(); });
        syncInputs();
      }
      paintLabels();
      return true;
    }catch(e){ return false; }
  }
  function save(){
    var n1 = String((el('v355SosName1') || {}).value || '').replace(/^\s+|\s+$/g, '');
    var p1raw = String((el('v355SosNum1') || {}).value || '');
    var n2 = String((el('v355SosName2') || {}).value || '').replace(/^\s+|\s+$/g, '');
    var p2raw = String((el('v355SosNum2') || {}).value || '');
    var c2 = !!((el('v355SosConfirm') || {}).checked);
    markBad(['v355SosNum1', 'v355SosNum2'], false);
    if(isEmergency(p1raw) || isEmergency(p2raw)){
      markBad(isEmergency(p1raw) ? ['v355SosNum1'] : [], true);
      markBad(isEmergency(p2raw) ? ['v355SosNum2'] : [], true);
      setMsg('blocked', 'bad');
      toast(t('blocked'));
      return false;
    }
    var p1 = sanitize(p1raw), p2 = sanitize(p2raw);
    if(!n1 || !p1){ setMsg('empty', 'bad'); toast(t('empty')); return false; }
    if(p1.length < 5){ markBad(['v355SosNum1'], true); setMsg('badNum', 'bad'); toast(t('badNum')); return false; }
    if(p2 && p2.length < 5){ markBad(['v355SosNum2'], true); setMsg('badNum', 'bad'); toast(t('badNum')); return false; }
    if(!p2){ p2 = ''; n2 = n2 || ''; }
    var o = { name1:n1, num1:p1, name2:n2, num2:p2, confirm2tap:c2 };
    store(o);
    var res = pushNative(o);
    if(res === 'blocked'){ setMsg('blocked', 'bad'); toast(t('blocked')); return false; }
    setMsg(hasApp() ? 'saved' : 'savedWeb', 'ok');
    toast(t(hasApp() ? 'saved' : 'savedWeb'));
    return true;
  }
  function pin(){
    var r = '';
    try{
      if(window.AndroidNative && typeof window.AndroidNative.requestPinSosWidget === 'function') r = String(window.AndroidNative.requestPinSosWidget() || '');
      else { var x = nativeCall('requestPinSosWidget'); r = x == null ? '' : String(x); }
    }catch(e){ r = ''; }
    if(r === 'requested'){ setMsg('pinRequested', 'ok'); toast(t('pinRequested')); return 'requested'; }
    if(r === 'pinned'){ setMsg('pinPinned', 'ok'); toast(t('pinPinned')); return 'pinned'; }
    if(r === 'unsupported'){ setMsg('pinUnsupported', ''); toast(t('pinUnsupported')); return 'unsupported'; }
    setMsg('pinWeb', ''); toast(t('pinWeb'));
    return 'web';
  }
  function openSettings(){
    try{
      var sb = el('setBtn');
      if(sb && typeof sb.click === 'function') sb.click();
      setTimeout(function(){ try{ ensureBox(); var b = el('v355SosBox'); if(b && b.scrollIntoView){ b.scrollIntoView({ block:'center' }); } }catch(e0){} }, 420);
      return true;
    }catch(e){ return false; }
  }
  function wrapWidgetAction(){
    try{
      var prev = window.jbWidgetAction;
      if(typeof prev !== 'function' || prev.__v355sos) return false;
      var w = function(act){
        var a = String(act == null ? '' : act).toLowerCase();
        if(a === 'soswidget'){ try{ if(typeof jbSplashHide === 'function') jbSplashHide(); }catch(e0){} openSettings(); return true; }
        return prev.apply(this, arguments);
      };
      w.__v355sos = true;
      window.jbWidgetAction = w;
      return true;
    }catch(e){ return false; }
  }
  function mirrorNative(){
    try{
      var raw = nativeCall('getSosWidget');
      if(!raw) return false;
      var o = null; try{ o = JSON.parse(String(raw)); }catch(e0){ return false; }
      if(!o || typeof o !== 'object') return false;
      var cur = load();
      if(!cur.num1 && o.num1){ store({ name1:String(o.name1 || ''), num1:String(o.num1 || ''), name2:String(o.name2 || ''), num2:String(o.num2 || ''), confirm2tap:!!o.confirm2tap }); }
      return true;
    }catch(e){ return false; }
  }
  function init(){
    try{ installNative(); }catch(e0){}
    try{ injectCss(); }catch(e1){}
    try{ mirrorNative(); }catch(e2){}
    try{
      var o = load();
      if(o.num1) pushNative(o);
    }catch(e3){}
    try{ wrapWidgetAction(); }catch(e4){}
    try{ ensureBox(); }catch(e5){}
    try{
      document.addEventListener('click', function(ev){
        try{
          var t0 = ev && ev.target;
          if(t0 && t0.closest && t0.closest('#setBtn')){ setTimeout(function(){ ensureBox(); syncInputs(); }, 40); setTimeout(function(){ ensureBox(); }, 380); }
        }catch(e0){}
      }, true);
    }catch(e6){}
    try{
      var tries = 0;
      var iv = setInterval(function(){
        tries++;
        try{ ensureBox(); }catch(e0){}
        try{ wrapWidgetAction(); }catch(e1){}
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v355Sos')){ if(tries > 40) clearInterval(iv); return; } }catch(e2){}
        var sm = el('setModal');
        if(sm && !sm.hidden){ try{ ensureBox(); syncInputs(); }catch(e3){} }
        if(tries > 40) clearInterval(iv);
      }, 800);
    }catch(e7){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v355Sos')) return; var sm = el('setModal'); if(sm && !sm.hidden && !el('v355SosBox')) ensureBox(); }catch(e0){} }, 900); }catch(e8){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb355Sos = {
        version: VERSION, T: V355S_T, t: t, BLOCKED: BLOCKED.slice(),
        sanitize: sanitize, isEmergency: isEmergency, load: load, save: save, pin: pin,
        ensureBox: ensureBox, openSettings: openSettings, installNative: installNative, pushNative: pushNative,
        LS_KEY: LS_KEY, syncInputs: syncInputs, setMsg: setMsg
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
