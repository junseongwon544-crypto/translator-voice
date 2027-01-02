/* =====================================================================
   v347 ⑰ ? (사용설명서 #helpModal) 안 ✨ 숨은 꿀기능 5장 그림 카드
     · 기존 사용설명서 3장 카드와 같은 그림 + 1줄 + [바로 해 보기] 버튼
     · ① 이어폰 핸즈프리 통역 ② BeeChat 자동 번역 톡·통화 ③ 항공 지연·결항 서류 연결
       ④ 헤더 QR 친구 초대 ⑤ 밀기(↑)·당기기(↓) 명함 건네기
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    head:{ko:'✨ 숨은 꿀기능 5장', en:'✨ 5 hidden gems', ja:'✨ 隠れた便利機能 5枚', zh:'✨ 5 个隐藏宝藏功能', th:'✨ 5 ฟีเจอร์ลับสุดคุ้ม', vi:'✨ 5 tính năng ẩn hay ho', es:'✨ 5 funciones ocultas', ru:'✨ 5 скрытых драгоценностей'},
    sub:{ko:'그림을 보고 [바로 해 보기]를 누르면 1초 만에 써 볼 수 있어요', en:'Look at the picture and tap [Try now] to use it in a second', ja:'絵を見て［今すぐ試す］を押せばすぐに使えます', zh:'看图并点按[立即试试]，一秒就能用上', th:'ดูภาพแล้วแตะ [ลองเลย] เพื่อใช้งานได้ทันที', vi:'Xem hình và nhấn [Thử ngay] để dùng thử ngay', es:'Mira la imagen y toca [Probar ahora] para usarlo al instante', ru:'Посмотрите на изображение и нажмите [Попробовать сейчас], чтобы использовать его через секунду.'},
    tryBtn:{ko:'바로 해 보기', en:'Try now', ja:'今すぐ試す', zh:'立即试试', th:'ลองเลย', vi:'Thử ngay', es:'Probar ahora', ru:'Попробуйте сейчас'},
    g1t:{ko:'🎧 이어폰 핸즈프리 통역', en:'🎧 Earphone hands-free interpreting', ja:'🎧 イヤホンハンズフリー通訳', zh:'🎧 耳机免提翻译', th:'🎧 แปลแบบแฮนด์ฟรีด้วยหูฟัง', vi:'🎧 Phiên dịch rảnh tay bằng tai nghe', es:'🎧 Interpretación manos libres con auriculares', ru:'🎧 Перевод через наушники в режиме громкой связи'},
    g1d:{ko:'이어폰을 끼고 폰을 주머니에 넣어도 양방향으로 번역하고 읽어 줘요', en:'Put on your earphones, pocket your phone, and it translates both ways', ja:'イヤホンをしてスマホをポケットに入れても双方向で翻訳・読み上げします', zh:'戴上耳机把手机放进口袋，也能双向翻译并朗读', th:'ใส่หูฟังแล้วเก็บมือถือเข้ากระเป๋า ก็แปลและอ่านออกเสียงสองทางได้', vi:'Đeo tai nghe, cất điện thoại vào túi vẫn dịch và đọc hai chiều', es:'Con los auriculares y el móvil en el bolsillo traduce y lee en ambos sentidos', ru:'Наденьте наушники, положите телефон в карман, и он будет переводить в обе стороны.'},
    g2t:{ko:'💬 BeeChat 자동 번역 톡·통화', en:'💬 BeeChat auto-translate chat & call', ja:'💬 BeeChat 自動翻訳チャット・通話', zh:'💬 BeeChat 自动翻译聊天与通话', th:'💬 BeeChat แชท·โทรแปลอัตโนมัติ', vi:'💬 BeeChat chat·gọi tự động dịch', es:'💬 BeeChat chat y llamada con traducción automática', ru:'💬 BeeChat автоматически переводит чат и звонит'},
    g2d:{ko:'친구가 보낸 말을 내 앱 언어로 자동 번역해 주고, 통역 통화도 할 수 있어요', en:'Messages from friends are auto-translated into your app language, and you can make interpreter calls', ja:'友だちのメッセージをアプリの言語に自動翻訳し、通訳通話もできます', zh:'朋友发来的消息会自动翻译成我的应用语言，还能打通译电话', th:'ข้อความจากเพื่อนจะแปลเป็นภาษาของแอปอัตโนมัติ พร้อมโทรแปลภาษาได้', vi:'Tin nhắn bạn bè tự động dịch sang ngôn ngữ ứng dụng và có thể gọi phiên dịch', es:'Los mensajes de amigos se traducen solos a tu idioma y puedes hacer llamadas con intérprete', ru:'Сообщения от друзей автоматически переводятся на язык вашего приложения, и вы можете звонить переводчику.'},
    g3t:{ko:'✈️ 항공 지연·결항 서류 연결', en:'✈️ Flight delay·cancellation documents', ja:'✈️ 航空遅延・欠航の書類連携', zh:'✈️ 航班延误·取消资料关联', th:'✈️ เชื่อมเอกสารเที่ยวบินล่าช้า·ยกเลิก', vi:'✈️ Liên kết giấy tờ khi chuyến bay trễ·hủy', es:'✈️ Documentos por retraso·cancelación de vuelo', ru:'✈️ Документы на задержку рейса·отмену'},
    g3d:{ko:'항공권을 등록하면 지연·결항 때 증명서류를 바로 찾아 열어 줘요', en:'Register your ticket and it opens the right proof documents when a flight is delayed or cancelled', ja:'航空券を登録すると、遅延・欠航のときに証明書類をすぐ開けます', zh:'登记机票后，航班延误或取消时会立刻帮你打开证明文件', th:'ลงทะเบียนตั๋วแล้ว เมื่อเที่ยวบินล่าช้าหรือยกเลิก จะเปิดเอกสารรับรองให้ทันที', vi:'Đăng ký vé để khi trễ hoặc hủy chuyến sẽ mở ngay giấy tờ chứng minh', es:'Registra tu billete y abrirá los documentos de prueba si el vuelo se retrasa o cancela', ru:'Зарегистрируйте свой билет, и он откроет нужные подтверждающие документы в случае задержки или отмены рейса.'},
    g4t:{ko:'▦ 헤더 QR 친구 초대', en:'▦ Header QR friend invite', ja:'▦ ヘッダーQRで友だち招待', zh:'▦ 顶部 QR 邀请好友', th:'▦ QR ส่วนหัวเชิญเพื่อน', vi:'▦ QR thanh trên mời bạn bè', es:'▦ QR de enlace en la cabecera para invitar amigos', ru:'▦ Заголовок QR-приглашение друга'},
    g4d:{ko:'BeeChat 헤더 ▦를 누르면 내 초대 링크 QR이 떠요 — 찍으면 친구 연결까지 한 번에', en:'Tap ▦ in the BeeChat header for your personal invite QR — one scan connects you', ja:'BeeChatヘッダーの▦を押すと招待QRが表示 — 読み取るだけで友だちつながります', zh:'点按 BeeChat 顶部的 ▦ 就会出现我的邀请二维码 — 扫一扫即可连接好友', th:'แตะ ▦ ที่ส่วนหัว BeeChat เพื่อดู QR เชิญส่วนตัว — สแกนแล้วเชื่อมต่อเพื่อนทันที', vi:'Nhấn ▦ ở thanh trên BeeChat để hiện QR mời cá nhân — quét là kết nối bạn bè', es:'Toca ▦ en la cabecera de BeeChat para ver tu QR de invitación: un escaneo y conectados', ru:'Нажмите ▦ в заголовке BeeChat, чтобы увидеть QR-код вашего личного приглашения — одно сканирование соединит вас'},
    g5t:{ko:'💨 밀기(↑)·당기기(↓) 명함 건네기', en:'💨 Push(↑)·Pull(↓) contact card', ja:'💨 押し上げ(↑)・引き下げ(↓) 名刺渡し', zh:'💨 上推(↑)·下拉(↓) 交换名片', th:'💨 ดันขึ้น(↑)·ดึงลง(↓) ส่งนามบัตร', vi:'💨 Đẩy lên(↑)·Kéo xuống(↓) trao danh thiếp', es:'💨 Empujar(↑)·Tirar(↓) tarjeta de contacto', ru:'💨 Нажмите (↑) · Потяните (↓) карточку контакта'},
    g5d:{ko:'위로 밀어 두면 60초 대기, 상대가 아래로 당기면 가까이서 명함이 연결돼요', en:'Push up to wait 60 seconds; when someone nearby pulls down, your contact card connects', ja:'上に押して60秒待ち、相手が下に引くと近くで名刺がつながります', zh:'上推后等待60秒，对方下拉即可在附近连接名片', th:'ดันขึ้นแล้วรอ 60 วินาที เมื่ออีกฝ่ายดึงลง จะเชื่อมต่อนามบัตรในระยะใกล้', vi:'Đẩy lên chờ 60 giây, người gần đó kéo xuống là danh thiếp kết nối', es:'Empuja y espera 60 s; si alguien cerca tira, tu tarjeta se conecta', ru:'Нажмите вверх, чтобы подождать 60 секунд; когда кто-то поблизости тянет вниз, ваша карточка контакта подключается'},
    doneEar:{ko:'🎧 핸즈프리 버튼을 누르고 이어폰으로 말해 보세요', en:'🎧 Tap the hands-free button and speak through your earphones', ja:'🎧 ハンズフリーボタンを押してイヤホンで話してみてください', zh:'🎧 点按免提按钮，用耳机说说话吧', th:'🎧 แตะปุ่มแฮนด์ฟรีแล้วพูดผ่านหูฟัง', vi:'🎧 Nhấn nút rảnh tay rồi nói qua tai nghe', es:'🎧 Toca el botón manos libres y habla por los auriculares', ru:'🎧 Нажмите кнопку громкой связи и говорите через наушники.'},
    doneDelay:{ko:'✈️ 공항 혼잡도·지연 확인을 열었어요', en:'✈️ Opened airport congestion and delay check', ja:'✈️ 空港混雑度・遅延確認を開きました', zh:'✈️ 已打开机场拥挤度和延误查询', th:'✈️ เปิดหน้าตรวจความแออัดและความล่าช้าแล้ว', vi:'✈️ Đã mở kiểm tra độ đông và trễ chuyến', es:'✈️ Abierto el control de congestión y retrasos', ru:'✈️ Открыта проверка на пробки и задержки в аэропортах.'},
    doneAir:{ko:'💨 친구 탭에서 위로 밀거나 아래로 당겨 보세요', en:'💨 On the Friends tab, push up or pull down', ja:'💨 友だちタブで上に押すか下に引いてみてください', zh:'💨 在好友页上推或下拉试试', th:'💨 ที่แท็บเพื่อน ลองดันขึ้นหรือดึงลง', vi:'💨 Ở tab Bạn bè, hãy đẩy lên hoặc kéo xuống', es:'💨 En la pestaña Amigos, empuja hacia arriba o tira hacia abajo', ru:'💨 На вкладке «Друзья» нажмите вверх или потяните вниз.'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function toast(msg){
    try{ if(window.v234Toast){ window.v234Toast(msg); return; } }catch(e0){}
    try{ if(window.v215Toast){ window.v215Toast(msg); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return; } }catch(e2){}
  }
  function injectCss(){
    try{
      if(el('v347GemsCss')) return;
      var st = document.createElement('style'); st.id = 'v347GemsCss';
      st.textContent =
        '#v347Gems{margin:0 0 10px;padding:10px 10px 8px;border-radius:15px;border:1.5px solid var(--line,#e2e8f0);background:var(--soft,#f8fafc)}' +
        '#v347GemsHead{display:flex;align-items:center;gap:6px;margin:0 0 2px}' +
        '#v347GemsHead b{font-size:13.5px;font-weight:900;color:var(--ink,#0f172a);line-height:1.25}' +
        '#v347GemsSub{margin:0 0 8px;font-size:10.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.4;word-break:keep-all}' +
        '#v347GemsList{display:flex;flex-direction:column;gap:8px}' +
        '.v347gem{display:flex;align-items:center;gap:9px;padding:8px 9px;border-radius:13px;border:1px solid var(--line,#e2e8f0);background:var(--card,#fff)}' +
        '.v347gemPic{flex:0 0 58px;width:58px;height:58px;border-radius:12px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;background:linear-gradient(150deg,#fff7e0,#ffe8b8);font-size:26px;border:1px solid rgba(245,158,11,.35)}' +
        'html[data-theme="dark"] .v347gemPic{background:linear-gradient(150deg,#3a2c12,#2a2214)}' +
        '.v347gemPic i{position:absolute;right:5px;bottom:4px;font-style:normal;font-size:13px;opacity:.9}' +
        '.v347gemPic em{position:absolute;left:4px;top:4px;width:7px;height:7px;border-radius:50%;background:#f59e0b;box-shadow:10px 4px 0 -1px #fb7185;font-style:normal}' +
        '.v347gemTx{flex:1 1 auto;min-width:0}' +
        '.v347gemTx b{display:block;font-size:12px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3;word-break:keep-all}' +
        '.v347gemTx p{margin:2px 0 0;font-size:10.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.42;word-break:keep-all}' +
        '.v347gemTry{flex:0 0 auto;align-self:center;min-height:34px;padding:6px 9px;border-radius:11px;border:0;background:var(--accent,#f59e0b);color:#111827;font-family:inherit;font-size:10.5px;font-weight:900;line-height:1.2;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}' +
        '@media (max-width:360px){.v347gemPic{flex-basis:50px;width:50px;height:50px;font-size:22px}.v347gemTry{padding:6px 7px;font-size:10px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function closeHelp(){
    try{ var hm = el('helpModal'); if(hm) hm.hidden = true; }catch(e){}
    try{ var m1 = el('v271TrManual'); if(m1) m1.hidden = true; }catch(e1){}
    try{ var m2 = el('v271AsstManual'); if(m2) m2.hidden = true; }catch(e2){}
  }
  function act(k){
    closeHelp();
    if(k === 'ear'){
      setTimeout(function(){
        /* v348: #v304EarModeBtn 은 이어폰 연결 시에만 보인다 — 숨어 있으면 🎧 이어폰 모드 버튼(#v221EarBtn)으로 안내 */
        var b = el('v304EarModeBtn');
        if(b && b.offsetParent !== null){ try{ b.click(); }catch(e0){} }
        else {
          var e2 = el('v221EarBtn');
          if(e2){ try{ e2.click(); }catch(e9){} }
        }
        toast(t('doneEar'));
      }, 40);
    } else if(k === 'chat'){
      setTimeout(function(){
        try{ if(window.jbOpenMessenger) window.jbOpenMessenger({ tab:'chats' }); }catch(e1){}
      }, 40);
    } else if(k === 'delay'){
      setTimeout(function(){
        try{ if(window.jbTravelHub && typeof window.jbTravelHub.apOpenModal === 'function') window.jbTravelHub.apOpenModal(''); }catch(e2){}
        toast(t('doneDelay'));
      }, 40);
    } else if(k === 'qr'){
      setTimeout(function(){
        try{ if(window.jbOpenMessenger) window.jbOpenMessenger({}); }catch(e3){}
        setTimeout(function(){
          /* v363: QR 은 새 Bee 친구 추가(QR·명함 탭)로 통합 */
          try{ if(window.jb363Add && typeof window.jb363Add.open === 'function'){ window.jb363Add.open('qr'); return; } }catch(e3b){}
          try{ if(window.jb347Ch3 && window.jb347Ch3.openQrInvite) window.jb347Ch3.openQrInvite(); }catch(e4){}
        }, 160);
      }, 40);
    } else if(k === 'air'){
      setTimeout(function(){
        try{ if(window.jbOpenMessenger) window.jbOpenMessenger({ tab:'friends' }); }catch(e5){}
        setTimeout(function(){
          /* v363: 밀기·당기기 카드는 Bee 친구 추가(QR·명함) 안으로 이동 */
          try{ if(window.jb363Add && typeof window.jb363Add.open === 'function') window.jb363Add.open('qr'); }catch(e5b){}
          var card = el('v347AirCard');
          if(card && card.scrollIntoView){ try{ card.scrollIntoView({ block:'center' }); }catch(e6){} }
          toast(t('doneAir'));
        }, 260);
      }, 40);
    }
  }
  var GEMS = [
    { k:'ear', ico:'🎧', sub:'🔊', t:'g1t', d:'g1d' },
    { k:'chat', ico:'💬', sub:'🌐', t:'g2t', d:'g2d' },
    { k:'delay', ico:'✈️', sub:'📄', t:'g3t', d:'g3d' },
    { k:'qr', ico:'▦', sub:'🤝', t:'g4t', d:'g4d' },
    { k:'air', ico:'💨', sub:'↑↓', t:'g5t', d:'g5d' }
  ];
  function html(){
    var h = '<div id="v347Gems" data-v347-gems="1">' +
      '<div id="v347GemsHead"><b>' + esc(t('head')) + '</b></div>' +
      '<p id="v347GemsSub">' + esc(t('sub')) + '</p><div id="v347GemsList">';
    for(var i = 0; i < GEMS.length; i++){
      var g = GEMS[i];
      h += '<div class="v347gem" data-v347-gem="' + g.k + '">' +
        '<span class="v347gemPic" aria-hidden="true"><em></em>' + g.ico + '<i>' + g.sub + '</i></span>' +
        '<span class="v347gemTx"><b>' + esc(t(g.t)) + '</b><p>' + esc(t(g.d)) + '</p></span>' +
        '<button type="button" class="v347gemTry" data-v347-gemtry="' + g.k + '">' + esc(t('tryBtn')) + '</button>' +
      '</div>';
    }
    return h + '</div></div>';
  }
  var wired = false;
  function ensureInjected(){
    try{
      var hm = el('helpModal'); if(!hm || hm.hidden) return false;
      var body = el('helpBody'); if(!body) return false;
      if(el('v347Gems')) return true;
      injectCss();
      var tmp = document.createElement('div');
      tmp.innerHTML = html();
      var node = tmp.firstChild;
      if(!node) return false;
      body.insertBefore(node, body.firstChild);
      return true;
    }catch(e){ return false; }
  }
  function wire(){
    if(wired) return; wired = true;
    document.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, k = '';
      while(n && d < 7){ try{ if(n.getAttribute){ k = String(n.getAttribute('data-v347-gemtry') || ''); if(k) break; } }catch(e0){} n = n.parentNode; d++; }
      if(!k) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e2){}
      act(k);
    }, true);
    /* ? 도움말 버튼을 누르면 잠시 뒤 주입 (helpBody 가 비동기로 다시 그려질 수 있음) */
    document.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, hit = false;
      while(n && d < 6){ try{ if(n.id === 'helpBtn' || n.id === 'v288Manual'){ hit = true; break; } }catch(e3){} n = n.parentNode; d++; }
      if(hit){ setTimeout(ensureInjected, 60); setTimeout(ensureInjected, 400); }
    }, true);
  }
  var mo = null;
  function observe(){
    try{
      var hm = el('helpModal'), body = el('helpBody');
      if(typeof MutationObserver !== 'function' || !hm || mo) return;
      mo = new MutationObserver(function(){
        if(!hm.hidden) setTimeout(ensureInjected, 30);
      });
      mo.observe(hm, { attributes:true, attributeFilter:['hidden'] });
      if(body) mo.observe(body, { childList:true });
      var hb = el('helpBtn');
      if(hb) hb.addEventListener('click', function(){ setTimeout(ensureInjected, 60); setTimeout(ensureInjected, 360); });
    }catch(e){}
  }
  function open(){
    try{
      var hb = el('helpBtn'); if(hb) hb.click();
      setTimeout(function(){ ensureInjected(); var g = el('v347Gems'); if(g && g.scrollIntoView){ try{ g.scrollIntoView({ block:'start' }); }catch(e0){} } }, 500);
      return true;
    }catch(e){ return false; }
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wire(); }catch(e1){}
    try{ observe(); }catch(e2){}
    try{ ensureInjected(); }catch(e3){}
    try{ setInterval(function(){ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v347Gems')) return; var hm = el('helpModal'); if(hm && !hm.hidden) ensureInjected(); }, 700); }catch(e4){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb347Gems = { version: 347, open: open, ensure: ensureInjected, act: act, gems: GEMS, t: t, T: T };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();

/* ==== v348-loader — index.html 스크립트 줄을 늘리지 않고 v348 모듈 3개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v342-beechat-native-bridge.js : AndroidNative.pinMessengerShortcut 등 네이티브 글루 (ch3-messenger 뒤)
   · v342-beechat-error-report.js  : 🐞 오류 보내기 1탭 (/errlog 재사용)
   · v348-meet.js                  : 🤝 동행·번개 × BeeChat 단체방 통합 (도시·방 만들기/입장·실시간 대화·자동번역·운영자 삭제) */
(function v348Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v342-beechat-native-bridge.js', 'v342-beechat-error-report.js', 'v348-meet.js', 'v348-fixes.js', 'v349-fixes.js', 'v353-ux-cleanup.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v348-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v355-loader — index.html 스크립트 줄을 늘리지 않고 v355 모듈 3개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v355-deals-banner.js : 번역기 화면 🔥 오늘 땡처리 (국내 첫 실행 카드 · 해외 1줄 바 · v353 행사 바 단일 슬롯)
   · v355-sos-widget.js   : 🚨 가족 SOS 홈 화면 위젯 설정(가족·지인 번호 전용 · 119/112/911 차단) + 홈 화면에 위젯 추가
   · v355-live-hide.js    : 🎥 라이브 전체 화면(#liveFullModal) 동안 #ch3Launcher 자동 숨김·복귀 */
(function v355Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v355-deals-banner.js', 'v355-sos-widget.js', 'v355-live-hide.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v355-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v356-loader — index.html 스크립트 줄을 늘리지 않고 v356 모듈 4개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v356-front.js     : 비서 홈 3축·동적 그리드·라벨 4종·전체 도구 꾹 누르기 홈 꺼내기·상단 1줄 바 push-down·엣지 탭 통일·
                         어떻게 대화할까요? 3단 등급 컬러·낙서장 타이핑+저장 분리
   · v356-community.js : 커뮤니티 헤더/설정 정리·아이콘 순서·제휴 특가 통합 필터·여행 일기 회귀 수정·2탭·화면 동일 PNG·쇼츠 9:16
   · v356-beechat.js   : BeeChat → 번역기 복귀 규칙·화면 모드 3번째 BeeChat 모드·단체방 유지 기간 3분리
   · v356-pricing.js   : 요금제 전면 수정안 (30일 체험 제거 · 프리미엄/PRO 핵심 · 무료 이동 · 땡처리 제외)
   · v357-hotfix.js    : v357 핫픽스 — 헤더 🌤️ 날씨 아이콘 · 엣지 탭 28px/순서/모서리/3D 아이콘 · 바텀시트 골드 카드 · 바로가기 둥근 사각형 */
(function v356Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v356-front.js', 'v356-community.js', 'v356-beechat.js', 'v356-pricing.js', 'v357-hotfix.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v356-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v358-loader — index.html 스크립트 줄을 늘리지 않고 v358 모듈 3개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v358-place-photo.js : 🏞️ GPS 명소·지형 사진 카드 (Wikipedia GeoSearch + Wikimedia · 여행 비서·커뮤니티 홈)
   · v358-weather-fx.js  : ❄️ 눈·비 배경 애니메이션 (Canvas · 설정 ON/OFF)
   · v358-bizcard.js     : 🪪 BeeChat 디지털 명함 카드 + 자동 제작기 */
(function v358Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v358-place-photo.js', 'v358-weather-fx.js', 'v358-bizcard.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v358-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v360-loader — index.html 스크립트 줄을 늘리지 않고 v360 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v360-flights-detail.js : ✈️ 항공권 노선 상세 시트(날짜 칩·편 카드·예약하기) · 🔔 가격 알림 모달(목표가 슬라이더) · ⚙️ 설정 켜 둔 알림 목록 */
(function v360Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v360-flights-detail.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v360-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v361-loader — index.html 스크립트 줄을 늘리지 않고 v361 모듈 2개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v361-status-slot.js : ⓪ 🚨 상황 알림 통합 1줄 슬롯 (공항 혼잡 예고 빨강 최우선 · 항공 지연/결항 · 시위/교통 · 날씨 특보 · 행사 · 땡처리 · 3초 순환)
   · v361-beechat-id.js : 🆔 BeeChat 내 ID(@handle) 발급(프로필 편집 4~12자 영문 소문자·숫자·_) + 🔍 친구 검색(아이디·닉네임 → 친구 신청) */
(function v361Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v361-status-slot.js', 'v361-beechat-id.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v361-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v363-loader — index.html 스크립트 줄을 늘리지 않고 v363 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v363-beechat-add.js : 👥 Bee 친구 추가 화면 — 카톡 스타일 명함·QR 카드(공유/내보내기 · QR 찍기 · 링크 복사)
                           + 밀기·당기기(친구 탭 메인에서 이동) + Bee ID 검색·친구 신청 통합 + 디지털 명함 편집 링크 */
(function v363Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v363-beechat-add.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v363-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v365-loader — index.html 스크립트 줄을 늘리지 않고 v365 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v365-live.js : 🔌 워커 v365 실연동 — JB_CH3_API_BASE(/ch3) · BeeChat 세션 키 통일(jb_ch3_session) */
(function v365Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v365-live.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v365-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v364-loader — index.html 스크립트 줄을 늘리지 않고 v364 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v364-location.js : 📍 BeeChat 위치 공유(1탭 핀 · 실시간 15분/1시간/오늘 하루 · OSM 타일 + OSRM 도보 경로 미니 지도)
                        + v202 항공 알림 목록에 등록 출발 시각(time) 전달 (FlightAlertWorker 출발 3시간 전 알림) */
(function v364Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v364-location.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v364-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v366-loader — index.html 스크립트 줄을 늘리지 않고 v366 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v366-inapp-links.js      : ✈️ #38 항공권 예약·제휴 링크 → 인앱 브라우저(자동 번역 ON) 통일
   · v366-aff-amazon.js       : 🛒 C. AI 쇼핑·AI 렌즈 아마존 제휴 링크 + 몰 브랜드 배지
   · v366-beechat-clean.js    : 🐝 #26~#34 BeeChat 대청소 (헤더 검색·QR · 롱프레스 메뉴 · 읽음 숫자 · 설정 · 커뮤니티 자동예약)
   · v366-groups.js           : 🤝 #30 단체방 탭 대청소 (1 커뮤니티 / 2 동행·번개방 · + 방 만들기)
   · v366-exit.js             : 🚪 #37 ✕·◀·스와이프 → 번역기 복귀 · 커뮤니티 버튼 · 오른쪽 번역기 엣지 탭
   · v366-mode-screens.js     : 🔄 #37 두 모드 3화면 대칭 (번역기 왼쪽 엣지 = BeeChat · 스와이프)
   · v366-settings-modes.js   : ⚙️ 설정 모드 2×2 4칸 (번역기 · 비서 · 커뮤니티 · BeeChat) */
(function v366Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v366-inapp-links.js', 'v366-aff-amazon.js', 'v366-beechat-clean.js', 'v366-groups.js', 'v366-exit.js', 'v366-mode-screens.js', 'v366-settings-modes.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v366-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v367-loader — index.html 스크립트 줄을 늘리지 않고 v367 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v367-beechat-auth.js : 🐝 BeeChat 실서버 로그인 — Google 로그인 → POST /ch3/auth/google → jb_ch3_session → Bearer
                            (친구 탭 로그인 카드 · 설정 Google 로그인 행 · 401 만료 안내 · 로그아웃)
   · v367-perf.js        : ⚡ One by One 왕복 뒤 느려짐 점검 — __jbErrors 상한 60 · jb367Perf.snapshot() */
(function v367Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v367-beechat-auth.js', 'v367-perf.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v367-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v370-loader — index.html 스크립트 줄을 늘리지 않고 v370 모듈 3개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v370-profile.js : 🪪 프로필 사진 어댑터(영구 아바타 경로) · 친구 찾기 「주변 친구」 자리
   · v370-meet.js    : 🤝 커뮤니티 「동행·번개」 2섹션 분리(동행 게시글 보드 / 번개 BeeChat) · ⚡ 번개 36시간 제한 · 🐝 커뮤니티 Bearer 로그인
   · v370-beechat.js : 🎤 BeeChat 음성 타이핑 (입력줄 🎤 토글 · 받아쓴 글 입력창에) */
(function v370Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v370-profile.js', 'v370-meet.js', 'v370-beechat.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v370-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v371-loader — index.html 스크립트 줄을 늘리지 않고 v371 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v371-screen-modes.js : 🧭 화면 모드 2선택 재설계(윗줄 번역기/비서 + 아랫줄 커뮤니티/BeeChat · 4조합 일직선 · 끝 닫힘)
                             · 엣지 탭 화면당 좌/우 각 1개 · 우하단 플로팅 버튼 화면당 1개 · 겹침 4종 수정 */
(function v371Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v371-screen-modes.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v371-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v372-loader — index.html 스크립트 줄을 늘리지 않고 v372 모듈 2개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v372-icons.js : 🎨 #39 앱 내부 아이콘 통일 — A안 다크 미니멀(꿀벌 골드+화이트 인라인 SVG)
   · v372-fixes.js : 🔐 필수 권한 6종 시트 · BeeChat 알림 권한 · 바로가기 BeeChat 직행 · 화면 유지/복원 · 헤더 기준선 정렬 */
(function v372Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v372-icons.js', 'v372-fixes.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v372-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v373-loader — index.html 스크립트 줄을 늘리지 않고 v373 모듈 2개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v373-cardthemes.js : 🪪 명함 디자인 테마 · 밀기/당기기 슬라이드 다운(3버튼) · 명함 지갑 · 종이 명함 OCR · BeeChat 카드 전송
   · v373-fixes.js      : 🗣️ AI 튜터 Gemini 키 연결 시 자동 오픈 · 비밀리에 피드백 8종 · 공항 흡연실 배지 · 0/3 카운터 */
(function v373Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v373-cardthemes.js', 'v373-fixes.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v373-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();


/* ==== v374-loader — index.html 스크립트 줄을 늘리지 않고 v374 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v374-airports-data.js : 🌍 전 세계 공항 흡연실 2026 (119곳 = 4탭 114 + 아프리카 보너스 5)
   · v374-airports.js      : 🚬 공항 흡연실 4지역 2단 아코디언
   · v374-maps.js          : 🗺️ 지도 길찾기 3-way 0원 딥링크(네이버/카카오 · 고덕 Amap · 구글)
   · v374-ui.js            : 🎨 UI 폴리시 · 햅틱 · 스와이프 탭 · QR 구분 · 커뮤니티 계정 통합 · 화면 전환
   · v374-lens.js          : 🔍 AI 렌즈 /shop/image-search · raw JSON 가드 · 앱전환 유지 · 선명도 · 다시 번역
   · v374-beechat.js       : 🐝 알림음 2종 · 전송 버튼 · 라인 SVG 마이크 · 사진 라이트박스 · 번역 전화 다이얼
   · v374-cards.js         : 🪪 명함 생성기 · 지갑 검색/정렬 · 연락처 저장 */
(function v374Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v374-airports-data.js', 'v374-airports.js', 'v374-maps.js', 'v374-ui.js', 'v374-lens.js', 'v374-beechat.js', 'v374-cards.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v374-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v375-loader — index.html 스크립트 줄을 늘리지 않고 v375 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v375-fixes.js  : v285 맛집 후기 i18n 누출 수정 · 커뮤니티 서브 화면 공백 제거 · 상단 알림 바 · 여행 일기 3탭 통합
                      · 입국 패스 무료 · AI 튜터 PRO 배지 · AI 쇼핑 ✕ 닫기/아마존 중복 제거 · 미로그인 Google 연동 팝업
   · v375-beechat.js: 롱프레스 진동 강화 · 오른쪽 세로 탭 제거 · 직전 화면 복귀 · 아바타 폴백 · 후후 스타일 번역 전화 다이얼
   · v375-cards.js  : 디지털 명함 — 메신저 ID(kk·wc·wa) · 기본 정보 저장 · 아이콘 제거 · 글씨 드래그 · 블록 스타일 툴바 */
(function v375Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v375-fixes.js', 'v375-beechat.js', 'v375-cards.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v375-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v376-loader — index.html 스크립트 줄을 늘리지 않고 v376 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v376-themes.js : 🎨 디자인 선택 ▾ 2단 폴더형 테마 7카테고리 40종 (색상 13 · 도시 6 · 여행 5 · 푸드/카페 4 · 호텔/스파 3 · 비즈니스 4 · 자연 5 · 사진 배경 24종 오프라인 WebP)
   · v376-card.js   : ①「내 명함」 단일 카드 동기화 · ③ 자유 글씨 블록 · ④ 내 명함 다중 저장 + ⭐ 기본 명함 · ⑤ 미니 QR ON/OFF
   · v376-share.js  : ④ 명함 지갑 롱프레스 빠른 전송 (🐝 BeeChat · 카카오톡 · LINE · 기타 앱 공유 · 복사)
   · v376-qr.js     : ⑥ 친구 추가 QR 정리 (제목 친구 추가 · 내 친구 QR 배지 제거 · 밀어/당겨 한 줄 + ? 도움말) */
(function v376Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v376-themes.js', 'v376-card.js', 'v376-share.js', 'v376-qr.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v376-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v377-loader — index.html 스크립트 줄을 늘리지 않고 v377 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v377-haptic.js : 📳 탭 진동 보강 — jb374Haptic 래퍼(tap 13ms·진폭 190 네이티브 · 60ms 중복 무시) + 캡처 위임 1개
                      (BeeChat 하단 탭 · 비서 홈 격자 타일 · 비서 헤더 버튼 · 전체 도구/전체 메뉴)
   · v377-swipe.js  : 👆 분할 탭 화면 아무 데서나 좌우 스와이프 전환 (QR↔명함 · 내 명함↔명함 지갑 · 일기·코스 3탭 등)
   · v377-cards.js  : 🪪 내 명함 생성기 — 이름 칸만 보이다가 이름을 쓰면 아래 칸 펼침 */
(function v377Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v377-haptic.js', 'v377-swipe.js', 'v377-cards.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v377-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v378-loader — index.html 스크립트 줄을 늘리지 않고 v378 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v378-beechat.js      : BeeChat 비순환 일직선 스와이프(전화 다이얼↔친구↔채팅↔커뮤니티↔동행·번개방↔자동 예약↔요청) · 양 끝 정지
   · v378-community.js    : 일기·코스 공유 하위 2탭(일기 공유 · AI 코스 공유) · 추천 여행지 2탭(추천 여행지 + 사진 첨부 · AI 코스 자동 연동)
   · v378-diary-studio.js : 일기 스튜디오 — 직접 쓰기 디자인 선택 · AI 일기 자유 편집 블록 · 동영상 첨부 · 항공권 테이프 스티커 · 무료 쇼츠(9:16)
   · v378-backstack.js    : 앱 전역 뒤로가기 히스토리 스택 (항상 직전 화면으로 1칸 복귀 · 루트에서만 종료 확인) */
(function v378Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v378-beechat.js', 'v378-community.js', 'v378-diary-studio.js', 'v378-backstack.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v378-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v379-loader — index.html 스크립트 줄을 늘리지 않고 v379 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v379-quota.js         : 핸즈프리·이어폰 연간 시간(PRO 36h · 프리미엄 60h) + 충전 티켓(30분 정가 1,000원→오픈 50% 500원 / 60분 1,900원→950원) · 소진 시 잠금 + 충전 팝업 · 공통 탭 햅틱
   · v379-mode-ui.js       : 번역기 상단 [핸즈프리] · [이어폰] + PRO 배지 1개 + ? 안내 · 대화 모드 드롭다운/One by One 감춤 · 6초 대기 → 30초 자동 종료 안내
   · v379-beechat-banner.js : BeeChat 포그라운드 상단 드롭다운 배너 (같은 방 보는 중엔 배너·토스트 없음 · 4초 자동 닫힘 · 위로 스와이프 닫기)
   · v379-tutor.js         : AI 튜터 아이콘 항상 표시 · 개인 API 키 / PRO·프리미엄 첫 3일 체험 · 고정 팝업 [닫기] [API 연결 바로가기] */
(function v379Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v379-quota.js', 'v379-mode-ui.js', 'v379-beechat-banner.js', 'v379-tutor.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v379-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v380-loader — index.html 스크립트 줄을 늘리지 않고 v380 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v380-ux.js : AI 렌즈 결과 닫기 ✕·모드 칩 라벨(설명·제품 찾기·약국·화장품·면세환급·명소 해설) · 도크 5칸(번역·AI 대화·AI 렌즈·택시·＋)
                  · AI 대화 꿀벌 아이콘(ai-chat-bee.png) · 수하물 공항별 접힘 폴더 30곳 · 항공권 싼 시기 클룩(AID 150406) 링크 */
(function v380Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v380-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v380-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v381-loader — index.html 스크립트 줄을 늘리지 않고 v381 모듈을 불러온다 (async=false) ====
   · v381-booking.js : ① BeeChat 예약 메시지(친구 롱프레스 → 예약 메시지 · 목록·취소)
                       ② BeeChat 오너 모드(1회성 6자리 PIN · 빈 시간표 편집 · 예약 승인/다른 시간 제안/거절/완료)
                       ③ 예약 탭(업체 목록 → 실시간 시간표 → 직접/자동/AI 자동 예약(프리미엄) · 1:1 번역 채팅 · 내 예약)
                       ④ 커뮤니티 업체 홍보 게시판(공식 제휴사 · 일반 업체 홍보 · 주의사항 동의 · 외부 연락처 차단) */
(function v381Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v381-booking.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v381-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v382-loader — index.html 스크립트 줄을 늘리지 않고 v382 모듈을 불러온다 (async=false) ====
   · v382-byok.js : 개인 API 키(BYOK) 전체 AI 라우팅 — AI 튜터 · AI 렌즈 · 다시 번역 · AI 일기 · AI 코스
                    개인 키 우선 직접 호출(워커 0) · 무료 3단계 잠금(1~3일차 튜터만 · 4~6일차 렌즈만 공용 ·
                    7일차부터 전체) · 자동 안내 팝업(하루 1번/2번) · 개인 키 오류 안내 · 설정 문구 보강 */
(function v382Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v382-byok.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v382-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v383-loader — index.html 스크립트 줄을 늘리지 않고 v383 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v383-auto-booking-router.js : AI 대화 자동예약 라우터 (JBAutoBookingRouter — 공식 제휴사 TOP3·컨펌·POST /bookings · 클룩 원터치 · 무료 홍보 QR)
   · v383-fixes.js               : 도크 1번 사진 번역 시트(카메라·앨범 → v178 사진 번역) · 도크 편집 열기
   · v383-ai-chat.js             : AI 대화 화면(June bee 꿀벌 버튼 · 예시 칩 3개 · 음성/텍스트 · 클룩 [앱 안에서 바로 열기]) + 예약·투어 화면 마이크 힌트 + 여행지 첫 입력 1회성 팁 */
(function v383Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v383-auto-booking-router.js', 'v383-fixes.js', 'v383-ai-chat.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v383-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v384-loader — index.html 스크립트 줄을 늘리지 않고 v384 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v384-beechat.js : ① BeeChat 요청 탭 제거 · 친구 추가 숫자 배지 → 받은 친구 요청 화면 · 전화 다이얼로그 바텀시트
                          (준비 중입니다 · 하단 탭 연락처·최근 기록·키패드·명함 좌우 스와이프 · 아래로 스와이프 닫기)
                          · 한 줄 상태 메시지 여행 중 자동 「{국가} {도시} 여행 중」 + 숨김 토글
                       ② 단체방/번개방 롱프레스 입장·삭제·나가기(+방장 방 삭제) · 방 안 ⋯ 나가기 · 대화방 맨 상단 검색창
   · v384-promo.js   : ③ 강화 CONTACT_RES 외부 연락처 차단(우회 표기·전각숫자·+66/+84·인스타·오픈카톡·위챗·WhatsApp·LINE·링크,
                          온라인:/deadline: 오탐 없음) + 운영자 전용 비공개 연락처 분리 저장(jb384_promo_private_v1)
   · v384-flight.js  : ④ 기내 모니터 — 195개국 지도 재사용 100% 오프라인 · 자동 이륙 감지(8km 밖 + 200km/h) · [이륙했어요]
                          · 대권항로 시간 추정 · 남은 시간/진행률/거리/GPS 보정됨·시간 추정 중 · 상공 국가 라벨 · 낮/밤 음영
                          · GPS 자동 보정 · 탑승 전 지연·결항 오프라인 캐시 */
(function v384Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v384-beechat.js', 'v384-promo.js', 'v384-flight.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v384-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v385-loader — index.html 스크립트 줄을 늘리지 않고 v385 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v385-beechat.js : 42번 BeeChat 친구 추가 버튼 복구 · 상단 4아이콘 순서(QR → 친구 추가 → 바로가기 → 설정)
                        43번 카톡식 플랫 친구 탭 · 상단 왼쪽 내 프로필 · 받은 요청 칸 제거 · 추천 친구 접힘 · 친구 5명마다 슬림 배너
                        44번 BeeChat 다크 모드 토큰 보강 + 설정 다크 모드 토글 · 번역기로 돌아가기 버튼
   · v385-booking.js : 31번 안심 가격 체크 도우미 · 35~40번 예약 · 오너 모드 도우미(위치 자동 추출 · 블로그 블록 · 할인권 배너 · 저장 진동)
   · v385-flight.js  : 28번 후속 — 도착 40분 전 진동 전용 오프라인 알람(기본 ON · 끄기 토글) */
(function v385Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v385-beechat.js', 'v385-booking.js', 'v385-flight.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v385-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v386-loader — index.html 스크립트 줄을 늘리지 않고 v386 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v386-booking-ui.js : 예약 홈(클룩 스타일 · 글씨 카테고리 탭 · 최근 본 가게 · 2열 카드) · 가게 상세(풀와이드 슬라이더 · 섹션 탭 · 옵션 카드 · 하단 고정 CTA · 가게 디지털 명함)
   · v386-editor.js     : 오너 모드 가게 소개글 — 네이버 스마트에디터 스타일 전체 화면 편집기(#v386EditorModal) */
(function v386Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v386-booking-ui.js', 'v386-editor.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v386-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v387-loader — index.html 스크립트 줄을 늘리지 않고 v387 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v387-fixes.js : 55·58번 후속 — 친구 검색 QR/명함 버튼 · 받은/보낸 친구 요청 복구 · 명함 지갑 [친구 추가]
                      · 설정 스위치/알림 방식/성별 칩 ON·OFF 색상(다크 포함) 보정 */
(function v387Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v387-fixes.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v387-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v388-loader — index.html 스크립트 줄을 늘리지 않고 v388 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v388-booking-extra.js : 60번 상세 사진 자동 넘김(쇼츠·클룩식 · Ken Burns · 진행 바·점 · 터치 일시정지)
                             · 65번 예약 홈 메이슨리 2열 제휴·광고 카드 1/N 자동·수동 넘김 · [보러가기]
                             · 64번 인스타그램 릴스 [릴스 영상 보기] 버튼 */
(function v388Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v388-booking-extra.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v388-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v389-loader — index.html 스크립트 줄을 늘리지 않고 v389 모듈을 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v389-owner-window.js : 오너 전용 「예약 현황」 윈도우 창(최소화·최대화·닫기·드래그) · 알림 소리/진동/큰 배너
                              · 오늘의 예약 3단 뷰(요약·시간대 칩·대기 우선 정렬) · 월간 달력 · 2단계 확인 모달
   · v389-beechat.js     : 친구 탭 ↻ 새로고침 · 명함 지갑 [친구 추가] 즉시 노출 · 내 명함 탭 밀어 보내기 · QR 도착 팝업 */
(function v389Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v389-owner-window.js', 'v389-beechat.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v389-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v392-loader — index.html 스크립트 줄을 늘리지 않고 v392 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v392-honeyway.js : 69번 HoneyWay 브랜드 · 관심(찜) 모아 보기 · 71번 오너 가게/무료 홍보 내려두기·삭제
                         · 68번 무료 홍보 게시판 실서버(/promo-posts) 연동 · 73번 정렬/폰트 상향/오너 렉 완화 */
(function v392Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v392-honeyway.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v392-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v393-loader — index.html 스크립트 줄을 늘리지 않고 v393 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v393-booking.js : 74번 묶음 — 지점 탭 바 · 하단 2버튼 · 안내 3버튼/택시 시트 · 영업 상태 2종/이날 휴무
                         · 시간표 시간 잘림 수정 · 손님 명함 팝업 · 예약 대화방 BeeChat 스타일 */
(function v393Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v393-booking.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v393-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v394-loader — index.html 스크립트 줄을 늘리지 않고 v394 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v394-booking.js : 75번 클룩급 유저 예약내역 4탭 · 예약 상세 · PREMIUM 할인권 취소선/숨김
                        · 예약 전 규정 재확인 모달 · 409 cancel_blocked 안내 · tz 현지시간 취소 마감 */
(function v394Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v394-booking.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v394-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v395-loader — index.html 스크립트 줄을 늘리지 않고 v395 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v395-booking-chrome.js : 77번 예약(HoneyWay) 창 상단 정리 — 일반 유저는 프로필 헤더·모드 토글 바 숨김
                              · 투명 배경 플로팅 [← 뒤로] · [✕ 닫기] · 가게 상세 hero 맨 위까지 · 찜/공유 이동
                              · 오너(사업자) 계정은 [일반 모드 | 오너 모드] 토글 바 유지 */
(function v395Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v395-booking-chrome.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v395-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v396-loader — index.html 스크립트 줄을 늘리지 않고 v396 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v396-ux.js : 공통 UI(글씨 크기 3단계 · 카테고리 탭 스크롤 · 플로팅 2버튼 · 지점 칩/배지 · 4단 폼/면책 · 사진 썸네일 CSS) */
(function v396Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v396-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v396-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v397-loader — index.html 스크립트 줄을 늘리지 않고 v397 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v397-ux.js : 85번 할인가 CSS · 89번 [지도 검색](OSM Nominatim 무료 시트 + 구글 지도 열기) · 90번 오너 시트 위 "저장되었습니다" 토스트
                   · 92번 [가게명 ▾] 드롭다운/직원|사장/PIN 잠금 · 82번 hero 효과 12종 CSS · 설정 개인정보처리방침/회원 탈퇴 */
(function v397Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v397-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v397-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v398-loader — index.html 스크립트 줄을 늘리지 않고 v398 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v398-ux.js : 93번 글씨체 5종 · 94번 하루 종일 무제한 UI · 95번 섹션별 사진/설명/2단 독립 스크롤 · 97번 HoneyWay 홈 겹침 CSS
                   · 98번 [+ 가게 추가] · 99번 resolveMediaUrl/이미지 실패 플레이스홀더 · 사진 리사이즈 원인 안내 */
(function v398Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v398-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v398-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v399-loader — index.html 스크립트 줄을 늘리지 않고 v399 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v399-ux.js : 100번 승인 대기 ? 도움말·승인 요청 메일 · 101번 게재 중 배지 보조 · 102번 모드 전환 보조
                  · 103번 관리자 전용 승인 대기 가게 관리(ADMIN_API 격리 · GET /admin/me 인증 게이트)
                  · 104번 공개 지원 이메일 junbeesupport@gmail.com */
(function v399Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v399-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v399-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v402-loader — index.html 스크립트 줄을 늘리지 않고 v402 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v402-tablet-desktop.js : 태블릿/PC 하단 작업 표시줄 · 창 3버튼(—/□·❐/✕) 통일 · 모서리 드래그 리사이즈
                              · bringToFront(z-index) · v400 겹침 보정(AI 렌즈 배너 · 예약 현황 알약 · 가게 칩) · v405 포스 창 UX
   · v405-ux.js : 오너 모드 사진 전환 효과(heroEffect 12종 · heroSpeed 3종) 실시간 미리 보기 (v405)
   · v407-ux.js : PIN 화면 [PIN 발급 · 오너 시작] 화이트리스트 자동 개통 · 즉시 회원 탈퇴 훅 · 도크 표시 중 중복 2버튼 숨김 (v407)
   · v408-ux.js : 달력 드래그 범위 선택·월 자동 넘김 · 1직선 마법사 · 지점별 전체 창 테마 · BeeChat 플로팅 이동/크기 · 문의 인사 · 사진 효과 3칸 · 설정 글꼴 바로가기 · 도크 접기 (v408) */
(function v402Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v402-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v400-loader — index.html 스크립트 줄을 늘리지 않고 v400 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v400-owner-pip.js : 105번 오너·직원 전용 HoneyWay + 예약 대화방 분리 윈도우 창(작게/중간/전체화면 · 알약 최소화/복원)
                          · PIN 통과 시 오너 모드 기본 ON(일반 모드로 언제든 OFF) */
(function v400Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v400-owner-pip.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v400-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v401-loader — index.html 스크립트 줄을 늘리지 않고 v401 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v401-staff.js : 106번 오너 직원 관리(BeeChat ID·이메일 등록 · 1탭 삭제 · 최대 10명)
                      · 56번 직원별 권한 ON/OFF(예약 응대·시간표·기본 정보·섹션·품목) + 직원 모드 화면/저장 PATCH 분기 */
(function v401Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v401-staff.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v401-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v410-loader — index.html 스크립트 줄을 늘리지 않고 v410 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v410-ai.js : ① HoneyWay [가] 설정 시트 [오너 모드] 토글(기본 OFF · jb410_owner_mode_on)
                  ② 116번 Soft Hold · autoConfirm UI (20분 임시 자리 확보 · 응답 마감 5분 전 · 20분 무응답 자동 취소 + 대안 시간 칩 · 자동 확정)
                  ③ 사장님 [AI] + [?] 음성 비서 (확인 카드 → [적용] 에만 API) · ④ 무터치 음성 예약 + 클룩 제휴 링크 fallback (v410) */
(function v410Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v410-ai.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v410-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v411-loader — index.html 스크립트 줄을 늘리지 않고 v411 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v411-owner-ai.js : ① 118-7번 메뉴판 사진 스캔(다중 페이지 누적 · 체크 번호순 정렬 · 순서 조정 · 선택 품목 추가)
                         ② 118-2번 고객 요청 메모 핵심 요약·하이라이트(로컬 규칙 · API 0원)
                         ③ 118-9번 하루 요약 브리핑(총 건수 · 승인 · 대기 · 취소 · 노쇼 · 예상 매출 · 로컬 계산) (v411) */
(function v411Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v411-owner-ai.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v411-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v417-loader — index.html 스크립트 줄을 늘리지 않고 v417 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v417-ux.js : ① 예약 대화방 BeeChat 통합 호스팅(오너 [가게] 방 클릭 → BeeChat 칸 안) · 유저 [일반 채팅]|[예약 채팅] 2폴더
                   ③ 간편 POS(워크인 1탭 접수 · 결제 완료/영수증 · 오늘 매출/건수 · jb417PosAdapter 확장 훅)
                   ⑥ 20분 마감 알림 고정 CSS · ⑨ QR/친구 등록 모달 z-index 100090+ · ⑩ 글꼴·글씨 크기 전 화면 통일 (v417) */
(function v417Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v417-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v417-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v418-loader — index.html 스크립트 줄을 늘리지 않고 v418 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v418-ux.js : ① 간편 POS 영수증 [손님 대화방에 보내기] 확인창·영수증 메시지 카드 CSS
                   ④ 135번 지난 시간 슬롯 회색 비활성 · 138번 날짜 OFF 안내 CSS
                   ⑤ 137번 접기 손잡이 v 바 위쪽 탭 · 143번 가로 분할 중복 큰 버튼 숨김 · AI 시트 ? 버튼
                   긴급: BeeChat 토스트 z-index 100140(분할·도크 위) · HoneyWay 모바일 X 헤더 줄 합침 (v418) */
(function v418Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v418-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v418-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v419-loader — index.html 스크립트 줄을 늘리지 않고 v419 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v419-ux.js : ① 예약 현황 초컴팩트 미니 카드 2열 · 요약 칩 상태 필터 · 새 요청 빨간 1 배지 · 선택 강조
                   ② BeeChat [가게] 컴팩트 카드형(파란 일괄 테두리 제거) · 새 요청 빨간 1 배지
                   ③ 1·2·3번 동시 연동(jb419Ux) · ⑤ 137번 하단 작업 표시줄 버튼 순서 (v419) */
(function v419Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v419-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v419-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v420-loader — index.html 스크립트 줄을 늘리지 않고 v420 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v420-ux.js : ① 커뮤니티 꿀단지(HoneyWay) · 특가(2열 사진 카드 · [특가 신청] · 위치 기반 첫 화면 특가 · 등급별 할인권)
                   · 업체 홍보 게시판 단순화 · ③ 4대 카테고리별 오너 플랫폼(ESC/POS stub) · ④ 142/145/146 (v420) */
(function v420Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v420-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v420-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v421-loader — index.html 스크립트 줄을 늘리지 않고 v421 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v421-ux.js : ② 상태 칩 5종 정의 통일 · 종료 24시간 자동 정리 · ③ 예약 현황↔[가게] 필터·선택·정렬 동기화
                  · ④ [가게] 3열 초컴팩트 노트 카드 · ⑦ 지점 칩 [+] 가게 추가 · ⑧ 7개 국어 실시간 동시 재렌더
                  · ⑨ 위치·화면별 1칸 슬라이드(풍경·음식 감성 컷) · 3분할 3칸 화이트 본문 + 지점 테마 헤더 (v421) */
(function v421Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v421-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v421-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v422-loader — index.html 스크립트 줄을 늘리지 않고 v422 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v422-ux.js : ① 번역기 홈 폭 복구 · ②③ BeeChat 유저 헤더/HoneyWay 프로필 줄 숨김 · ④ 전 화면 배경 통일
                  · ⑤ HoneyWay 카드 황금 비율 · ⑥ 감성 글씨체 고정 + [가] 삭제 · ⑦ 빈 슬롯 자동 도킹(핸즈프리·AI 창)
                  · ⑩ 3분할 헤더 48px · 지점 테마 프레임 · ⑪ 예약 미니 카드 동일 높이 (v422) */
(function v422Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v422-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v422-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v423-loader — index.html 스크립트 줄을 늘리지 않고 v423 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v423-ux.js : 129·130 오너 핸즈프리 5분 대기·고정 대기 버튼·음성 없는 대기 멜로디(스피커 포함)
                  · 121 예약 대화방 통째 삭제 · 122 BeeChat 1:1 개별 메시지 삭제 · 123 15분 리마인드 차임+TTS 7개 국어
                  · 133 예약 변경/다시 예약하기 분리 · 128 AI 렌즈 BYOK 알리 연동·아마존 제거·✕ 겹침
                  · v423 ① 내비바 몰입형+테마색 · ② POS [추천]·[숨김] 5버튼 1줄 · ③ expired 자동 취소 7개 국어
                  · ④ 지점 칩 롱프레스 4종+[가게 관리] 헤더 · ⑤ POS 섹션 칩 롱프레스 이름 변경/삭제 (v423) */
(function v423Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v423-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v423-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v424-loader — index.html 스크립트 줄을 늘리지 않고 v424 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v424-core.js : 154 번역기 잔여 티켓 시간 배지/충전 안내 · 151 예약 대화방 무료/번역 통화 + 티켓 구매 시트
                    · 50 추천인 코드 1회 등록 + BeeChat ID/QR + 스마트 QR(?shop=&ref=) · 가격표·정책 UI 동기화(7개 국어)
                    · 3분할 창 사이 세로 구분선 테마색 · v423 시스템 바 테마색 브리지(AndroidBridge) 보강 */
(function v424Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v424-core.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v424-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v426-loader — index.html 스크립트 줄을 늘리지 않고 v426 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v426-massage.js : 4대 카테고리별 오너 플랫폼 1차 — 마사지·스파(massage) 전용 UX
                    · 용어 치환(섹션→룸 · 품목→코스 · 메뉴 등록→코스 등록) 7개 국어
                    · 코스 속성(소요 시간 칩 · 강도 · 팁 안내 · 오일 메모) 등록/수정 + localStorage 보조 저장
                    · 예약 카드 소요 시간·강도 배지·종료 예상 시각 1줄 컴팩트
                    · 간편 POS 헤더 날짜 컴팩트(01-01) · 타일 소요 시간 · 통화별 빠른 팁 시트 · 장바구니 요청 1줄
                    · BeeChat [가게] 예약 카드 코스명·소요 시간·강도 1줄 칩 (v426) */
(function v426Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v426-massage.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v426-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v427-loader — index.html 스크립트 줄을 늘리지 않고 v427 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v427-ux.js : ① .v381Sheet 스크롤·터치·도크 여백 ② 오른쪽 잘림 ③ AI 온보딩↔여행 비서 겹침
                  ④ 3분할 BeeChat 오너 모드 토글 ⑤ [가게 관리] 전용 창(4종) ⑥ 하루 브리핑 지점 탭 + 테마색 [확인]
                  ⑦ 설명 문구 숨김 + (?) 도움말 ⑧ 지점 칩 롱프레스·이름 변경·자유 컬러 피커
                  ⑨ 지점 테마색 통일(헤더·세로선·칩·오너 모드) ⑩ 배터리 안내 최상단 ⑪ Gowun Dodum 글씨체
                  · HoneyWay 카드 사진 3:글씨 1 · 태블릿 가로 3~4열 (v427) */
(function v427Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v427-ux.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v427-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v428-loader — index.html 스크립트 줄을 늘리지 않고 v428 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v428-restaurant.js : 4대 카테고리 오너 플랫폼 — 식당·카페(food) 전용
        · ① 홀·테이블 맵(구역·테이블 상태 4종·자리 이동·합석) ② 메뉴 옵션(사이즈·맵기·토핑 추가금)
        · ③ 주방 조리 상태 보드(접수→조리 중→서빙 완료·경과 시간·예약/워크인/포장 배지)
        · ④ 테이블 QR 주문 미리보기(7개 국어·옵션·주문 → 주방 큐 즉시 반영) */
(function v428Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v428-restaurant.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v428-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v429-loader — index.html 스크립트 줄을 늘리지 않고 v429 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v429-hotel.js : 4대 카테고리 오너 플랫폼 — 호텔·숙박(hotel) 전용
        · ① 객실 현황 보드(호실 타일·상태 4종·타입 필터·객실 타입/호실 추가·롱프레스 편집)
        · ② 주간 체크인~아웃 달력(연박 바·일별 잔여 객실·빈 칸 워크인/전화 예약 등록)
        · ③ 성수기·주말 요금 규칙(할증 %/고정가)과 숙박 추가 옵션·자동 합계
        · ④ 손님용 예약·체크인 안내 미리보기(7개 국어·실시간 총액 → 달력·보드 즉시 반영) */
(function v429Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v429-hotel.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v429-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v430-loader — index.html 스크립트 줄을 늘리지 않고 v430 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v430-tour.js : 4대 카테고리 오너 플랫폼 — 투어·액티비티(tour) 전용
        · ① 투어 상품·회차별 정원 보드(날짜 선택·회차 타일·게이지·잔여 석 배지·명단/상태 시트·탑승/출발/종료)
        · ② 집합 장소·픽업 호텔·차량 배차(상품별 집합 정보·픽업 동선 리스트)
        · ③ 성인·아동 요금 분리·추가 옵션·실시간 합계
        · ④ 손님용 투어 예약/QR 바우처 미리보기(7개 국어 → 명단·잔여 석·픽업 리스트 즉시 반영) */
(function v430Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v430-tour.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v430-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v431-loader — index.html 스크립트 줄을 늘리지 않고 v431 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v431-polish.js : 통합 마감 8건 + 168·169 + 깔맞춤 (단독 모듈)
        · ① 다이얼 연락처 [친구]·[가게] 폴더 + 핸드폰 연락처 동기화 기본 OFF(설정 안)
        · ② BeeChat [친구] 알약 줄 → 헤더 동그란 ↻ · ③ 프로필 카드 ☆ + 3열×2줄 아이콘
        · ④ 예약 대화방 일반 BeeChat 알림 스킵 + 오너 [가게명] 예약 요청 음성 1번
        · ⑤ 새 요청 자동 전환(예약 현황·BeeChat [가게]) · ⑥ POS 결제 완료 → 예약 completed
        · ⑦ 영수증 주소·결제 방법·상태 정리 · ⑧ 전체 카드 상태 배지 · ⑨ 168 홈 하단 접기 5칸 유지
        · ⑩ 간편 POS 지점 테마색 깔맞춤 · ⑪ 실시간 번역 자막 터치로 숨김 (번역기 유지) (v431) */
(function v431Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v431-polish.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v431-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v432-loader — index.html 스크립트 줄을 늘리지 않고 v432 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v432-polish.js : 실기기 마감 · POS 매출/통계 · GPU 60fps 폴리시 (단독 모듈)
        · A. 가게 상세 — 내 가게 하단 바 숨김 · 제목 강조 · [위치/명함]+지도 3버튼 상단 통합 · 시간대 기본 접힘
             · 상품 카드 줄바꿈/시간·가격 하단 · 안심 가격 체크 삭제 · 강조 타이포 · 이용후기 아코디언 전환
        · B. 오너 모드 1. 기본 정보 — 1~13번 순서 · 카테고리 즉시 전환 · 휴무 통합 · 영업시간 칩+시간선택
             · 위치 붙여넣기 · 취소 N일 전까지 · 제휴 할인권 통합 (?)·협찬 신청
        · C. 프로필 카드 ☆ 위치 · 간편 POS [매출] 오늘/주간/월간 + [통계] 무료
        · D. 드래그/리사이즈 GPU 가속 (body.jb432-dragging · rAF 1프레임 1회) · E. HoneyWay 우측 버튼 아이콘만 (v432) */
(function v432Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v432-polish.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v432-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v433-loader — index.html 스크립트 줄을 늘리지 않고 v433 모듈을 불러온다 (async=false 로 순서 보장) ====
   · v433-airport-taxi.js : 170번 공항 구역 이탈 감지 → 택시 앱 1탭 안내(7개 국어 · 30분 쿨다운 · 저장 숙소 연결)
                          · 168번 홈 하단 도크 접기(#v408DockToggle) 때도 #bottomToolsBar 5칸 바로 가기 바 유지
   · v433-anim.js : 155번 여행 비서 아이콘 8개 순차 파도타기 · 커뮤니티 아이콘 랜덤 1회 마이크로 애니메이션 */
(function v433Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v433-airport-taxi.js', 'v433-anim.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v433-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v435-loader — index.html 스크립트 줄을 늘리지 않고 v435 모듈을 불러온다 (async=false 로 순서 보장 · v433 뒤) ====
   · v435-shared-mail.js : 172번 메일 [공유] 예약 확인서 (window.jbSharedMail.onReceive · PII 마스킹 · 무료취소 오라우팅 차단)
                         · 170번 공항 지오펜스 네이티브 브리지 글루(토글 동기화 · 밀린 공유 메일 pollSharedMail · 권한 안내 한 줄) */
(function v435Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v435-shared-mail.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v435-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v438-loader — index.html 스크립트 줄을 늘리지 않고 v438 모듈을 불러온다 (async=false 로 순서 보장 · v435 뒤) ====
   · v438-platform-frontdoor.js : 4대 오너 플랫폼 앞문 완성 — 2. 섹션·품목 업종별 바로가기·예시·빈 화면 전환
        · 오른쪽 잘림 수정 · 제휴 할인권 옛 할인율 드롭다운 숨김·등급별 줄 밀착 · 새 가게 플랫폼 선택 카드 CSS */
(function v438Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v438-platform-frontdoor.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v438-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v439-loader — index.html 스크립트 줄을 늘리지 않고 v439 모듈을 불러온다 (async=false 로 순서 보장 · v438 뒤) ====
   · v439-hotel-tour.js : 앱 정리 4건 + 공통 오너 UX(시간표 브레이크 분리·다중 선택·스캔 4종 문구·Enter·공통 바·후기 요청) + 호텔 아고다형 완성 + 투어 출발·회차 달력·POS */
(function v439Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v439-hotel-tour.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v439-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v440-loader — index.html 스크립트 줄을 늘리지 않고 v440 모듈을 불러온다 (async=false 로 순서 보장 · v439 뒤) ====
   · v440-i18n-ru.js : 번역기 절(clause) 단위 로컬 회화사전 매칭 P0 + ru 정식 편입(8개 국어) + 390px 시간표 저장 줄 배치 */
(function v440Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v440-i18n-ru.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v440-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();
