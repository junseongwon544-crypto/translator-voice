/* =====================================================================
   v337 🗂 3칸 모드 선택 창 + ⚡ Deepgram 대화 중 선연결 유지(KeepAlive)
     ① 첫 화면의 모드 버튼 3개(자동 대화 · 핸즈프리 · 주머니 모드)를 깔끔한 버튼 1개(#v337ModeBtn)로 묶고,
        누르면 「어떻게 대화할까요?」 3칸 선택 창(바텀시트 #v337Sheet)이 뜬다 (7개 국어)
          1. 마주 보고 대화      — 폰만 들고 버튼 없이 번갈아 대화해요        (기존 자동 모드 · #dialogBtn)
          2. 핸즈프리 모드(프리미엄) — 폰을 테이블에 두고 이어폰으로 들으며 대화해요 (핸즈프리 일반 · #v221EarBtn + 폰 마이크)
          3. 핸즈프리 이어폰 모드(프리미엄) — 폰이 주머니에 있거나 떨어져 있어도 대화해요 (핸즈프리 주머니 · #v221EarBtn + #v304EarModeBtn)
        · 기존 버튼(#dialogBtn · #v221EarBtn · #v304EarModeBtn)은 DOM ID·클릭 핸들러 그대로 두고 CSS 로만 감춘 뒤
          카드 클릭을 기존 버튼 클릭으로 위임한다 → v318 등급 게이트 · v291 배터리 안내 · 기존 토스트 로직 그대로
        · 수동 「한 번 눌러 말하기」 · 「누르고 말하기」 버튼은 메인 화면에 그대로 유지 (기술 설명 문구 노출 없음)
        · 활성 모드가 있으면 버튼에 현재 모드명이 보이고, 시트 아래 「⏹ 대화 끄기」로 쉽게 종료
        · 무료 체험 소진/잠금 시 짧은 토스트 — 마주 보고 대화 → 「PRO 회원만 사용이 가능해요」
          이어폰 두 모드 → 「프리미엄 회원만 사용이 가능해요」 (7개 국어 · 기존 v318 등급 규칙에 위임)
     ② ⚡ Deepgram 선연결 유지 — JS 가 대화 활성(자동모드·핸즈프리, 대기 아님)이면
        AndroidBridge.setDeepgramKeepAlive(true), 대기 진입(jb318:pause · silencePause · isPaused) · 모드 종료 · 앱 이탈이면
        false 를 보낸다 → 네이티브(DeepgramSpeech)가 warm WebSocket 을 유지하거나 즉시 닫는다 (과금 방어)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V337_T = {
    title:{ko:'어떻게 대화할까요?', en:'How would you like to talk?', ja:'どうやって話しますか？', zh:'要怎么对话呢？', th:'จะคุยกันแบบไหนดี?', vi:'Bạn muốn trò chuyện thế nào?', es:'¿Cómo quieres hablar?'},
    modeTitle:{ko:'대화 모드', en:'Talk mode', ja:'会話モード', zh:'对话模式', th:'โหมดสนทนา', vi:'Chế độ trò chuyện', es:'Modo de conversación'},
    faceT:{ko:'마주 보고 대화', en:'Talk face to face', ja:'向かい合って会話', zh:'面对面对话', th:'คุยแบบเห็นหน้า', vi:'Nói chuyện trực tiếp', es:'Hablar cara a cara'},
    faceS:{ko:'폰만 들고 버튼 없이 번갈아 대화해요', en:'Just hold your phone and take turns — no buttons needed', ja:'スマホだけ持って、ボタンなしで交互に話します', zh:'只拿着手机，不用按键轮流说话', th:'ถือแค่โทรศัพท์ คุยสลับกันโดยไม่ต้องกดปุ่ม', vi:'Chỉ cầm điện thoại, nói luân phiên không cần bấm nút', es:'Solo con el móvil, sin botones, hablando por turnos'},
    earT:{ko:'핸즈프리 모드', en:'Hands-free mode', ja:'ハンズフリーモード', zh:'免提模式', th:'โหมดแฮนด์ฟรี', vi:'Chế độ rảnh tay', es:'Modo manos libres'},
    earS:{ko:'폰을 테이블에 두고 이어폰으로 들으며 대화해요', en:'Leave your phone on the table and listen through your earbuds', ja:'スマホをテーブルに置いて、イヤホンで聞きながら話します', zh:'把手机放在桌上，用耳机边听边聊', th:'วางโทรศัพท์ไว้บนโต๊ะ แล้วฟังผ่านหูฟังขณะคุย', vi:'Đặt điện thoại trên bàn và nghe qua tai nghe khi trò chuyện', es:'Deja el móvil en la mesa y escucha por los auriculares'},
    pocketT:{ko:'핸즈프리 이어폰 모드', en:'Hands-free earbud mode', ja:'ハンズフリーイヤホンモード', zh:'免提耳机模式', th:'โหมดหูฟังแฮนด์ฟรี', vi:'Chế độ tai nghe rảnh tay', es:'Modo auriculares manos libres'},
    badgePro:{ko:'PRO', en:'PRO', ja:'PRO', zh:'PRO', th:'PRO', vi:'PRO', es:'PRO'},
    infoTitle:{ko:'모드 자세히 보기', en:'About this mode', ja:'モードの詳細', zh:'模式详情', th:'รายละเอียดโหมด', vi:'Chi tiết chế độ', es:'Detalles del modo'},
    infoOpen:{ko:'설명 보기', en:'Details', ja:'説明を見る', zh:'查看说明', th:'ดูรายละเอียด', vi:'Xem chi tiết', es:'Ver detalles'},
    faceI:{ko:'폰만 들고 마주 앉아 번갈아 말할 때 좋아요. 버튼을 누르지 않아도 말이 끝나면 알아서 번역해 읽어 줘요.\n· 폰 마이크로 듣고 폰 스피커로 들려요 (이어폰을 꽂으면 이어폰으로)\n· 이어폰을 꽂아도 마이크는 폰 마이크를 써요\n· 무료 10회 왕복 맛보기 · PRO 무제한',
      en:'Great when you sit across from someone and take turns. No buttons — it translates and reads aloud when you finish speaking.\n· Listens with your phone mic and plays on the phone speaker (or connected earbuds)\n· Even with earbuds plugged in, it keeps using the phone mic\n· Free: 10 turns · PRO: unlimited',
      ja:'スマホだけを持って向かい合って交互に話すときにおすすめ。ボタンを押さなくても話し終えると自動で翻訳して読み上げます。\n· スマホのマイクで聞き、スマホのスピーカー（イヤホン接続時はイヤホン）で再生\n· イヤホンを接続してもマイクはスマホのマイクを使います\n· 無料: 10往復体験 · PRO: 無制限',
      zh:'只拿手机面对面轮流说话时很好用。不用按键，说完就会自动翻译并朗读。\n· 用手机麦克风收音，从手机扬声器（连接耳机时从耳机）播放\n· 插着耳机也仍然使用手机麦克风\n· 免费：10 轮体验 · PRO：无限',
      th:'เหมาะเวลานั่งคุยกันถือแค่โทรศัพท์ ไม่ต้องกดปุ่ม พอพูดจบจะแปลและอ่านออกเสียงให้เลย\n· ใช้ไมค์โทรศัพท์ฟัง และเล่นผ่านลำโพงโทรศัพท์ (หรือหูฟังเมื่อเสียบไว้)\n· ต่อหูฟังไว้แล้วก็ยังใช้ไมค์โทรศัพท์อยู่\n· ฟรี: ลอง 10 รอบ · PRO: ไม่จำกัด',
      vi:'Phù hợp khi cầm mỗi điện thoại ngồi đối diện nói luân phiên. Không cần bấm nút — nói xong sẽ tự dịch và đọc lên.\n· Nghe bằng mic điện thoại và phát qua loa điện thoại (hoặc tai nghe nếu có)\n· Cắm tai nghe vẫn dùng mic điện thoại\n· Miễn phí: dùng thử 10 lượt · PRO: không giới hạn',
      es:'Ideal para sentarse frente a frente con solo el móvil. Sin botones: al terminar de hablar traduce y lo lee en voz alta.\n· Escucha con el micrófono del móvil y suena por el altavoz (o auriculares conectados)\n· Aunque conectes auriculares, sigue usando el micrófono del móvil\n· Gratis: 10 turnos · PRO: ilimitado'},
    earI:{ko:'폰을 테이블에 두고 양손이 자유로울 때 좋아요. 이어폰을 끼고 있으면 두 사람의 말을 자동으로 구분해 번역해 들려줘요.\n· 폰 마이크로 듣고 이어폰으로 들려요\n· 화면을 꺼 두어도 계속 대화할 수 있어요\n· 💡 이어폰 버튼 1번: 대기 중이면 다시 시작 · 대화 중이면 상대 차례로 전환',
      en:'Great when your phone sits on the table and both hands are free. With earbuds in, it tells the two speakers apart and translates aloud.\n· Listens with the phone mic and plays through your earbuds\n· Keeps going even with the screen off\n· 💡 One tap on the earbud: resume when paused · switch to the other speaker when talking',
      ja:'スマホをテーブルに置いて両手を空けたいときにおすすめ。イヤホンを付けていると二人の話を自動で区別して翻訳し読み上げます。\n· スマホのマイクで聞き、イヤホンで再生\n· 画面を消しても会話を続けられます\n· 💡 イヤホンを1回タップ: 待機中は再開 · 会話中は相手の番へ切替',
      zh:'手机放在桌上、双手想空出来时很好用。戴着耳机时会自动区分两个人的话，翻译并朗读。\n· 用手机麦克风收音，从耳机播放\n· 熄屏后也能继续对话\n· 💡 轻触耳机一次：暂停时继续 · 对话中切到对方',
      th:'เหมาะเวลาวางโทรศัพท์บนโต๊ะแล้วอยากให้มือว่าง เมื่อใส่หูฟังไว้จะแยกเสียงสองคนและแปลอ่านให้อัตโนมัติ\n· ใช้ไมค์โทรศัพท์ฟัง เล่นผ่านหูฟัง\n· ปิดจออยู่ก็คุยต่อได้\n· 💡 แตะหูฟัง 1 ครั้ง: ตอนพัก = เล่นต่อ · ตอนคุย = สลับไปฝั่งอีกคน',
      vi:'Phù hợp khi đặt điện thoại trên bàn và muốn rảnh tay. Khi đeo tai nghe, máy tự phân biệt hai người rồi dịch và đọc lên.\n· Nghe bằng mic điện thoại, phát qua tai nghe\n· Tắt màn hình vẫn trò chuyện tiếp được\n· 💡 Chạm tai nghe 1 lần: đang tạm dừng = tiếp tục · đang nói = chuyển lượt người kia',
      es:'Ideal con el móvil sobre la mesa y las manos libres. Con auriculares puestos, distingue a las dos personas, traduce y lo lee.\n· Escucha con el micrófono del móvil y suena por los auriculares\n· Sigue funcionando con la pantalla apagada\n· 💡 Un toque en el auricular: reanudar en pausa · cambiar al otro hablante'},
    pocketI:{ko:'폰이 주머니에 있거나 조금 떨어져 있어도 대화하고 싶을 때 좋아요. 이어폰 마이크로 듣고 이어폰으로 들려줘요.\n· 블루투스 이어폰의 통화용 마이크를 사용해요\n· 주변 소음을 줄여 주지만 인식이 조금 떨어질 수 있어요\n· 💡 폰을 가까이 두고, 이어폰 버튼 1번으로 차례를 바꿔 보세요',
      en:'Great when the phone stays in your pocket or a bit away. It listens with the earbud mic and plays through your earbuds.\n· Uses the Bluetooth earbud call mic\n· Reduces surrounding noise, but recognition can be a bit weaker\n· 💡 Keep the phone fairly close and tap the earbud once to switch speakers',
      ja:'スマホをポケットに入れたまま、または少し離れていても会話したいときにおすすめ。イヤホンのマイクで聞き、イヤホンで再生します。\n· Bluetoothイヤホンの通話用マイクを使います\n· 周囲の雑音を抑えますが、認識が少し落ちることがあります\n· 💡 スマホを近くに置き、イヤホンを1回タップで相手の番へ',
      zh:'手机放在口袋里或离得稍远也想对话时很好用。用耳机麦克风收音，从耳机播放。\n· 使用蓝牙耳机的通话麦克风\n· 会降低周围噪音，但识别可能稍差一些\n· 💡 手机尽量放近一些，轻触耳机一次切换对方',
      th:'เหมาะเวลามือถืออยู่ในกระเป๋าหรือวางห่างออกไปเล็กน้อย ใช้ไมค์หูฟังฟังและเล่นผ่านหูฟัง\n· ใช้ไมค์สนทนาของหูฟังบลูทูธ\n· ช่วยลดเสียงรอบข้าง แต่การรู้จำอาจด้อยลงเล็กน้อย\n· 💡 วางโทรศัพท์ไว้ใกล้ๆ แล้วแตะหูฟัง 1 ครั้งเพื่อสลับฝั่ง',
      vi:'Phù hợp khi điện thoại trong túi hoặc để hơi xa. Nghe bằng mic tai nghe và phát qua tai nghe.\n· Dùng mic gọi của tai nghe Bluetooth\n· Giảm tiếng ồn xung quanh nhưng nhận dạng có thể yếu hơn chút\n· 💡 Để điện thoại gần một chút và chạm tai nghe 1 lần để đổi lượt',
      es:'Ideal con el móvil en el bolsillo o un poco lejos. Escucha con el micrófono del auricular y suena por los auriculares.\n· Usa el micrófono de llamadas del auricular Bluetooth\n· Reduce el ruido ambiente, pero el reconocimiento puede ser algo menor\n· 💡 Deja el móvil cerca y toca el auricular una vez para cambiar de hablante'},
    badgePrem:{ko:'프리미엄', en:'Premium', ja:'プレミアム', zh:'高级', th:'พรีเมียม', vi:'Premium', es:'Premium'}, 
    pocketS:{ko:'폰이 주머니에 있거나 떨어져 있어도 대화해요', en:'Talk even with your phone in your pocket or far away', ja:'スマホがポケットの中や離れた場所にあっても話せます', zh:'手机在口袋里或放在远处也能对话', th:'คุยได้แม้โทรศัพท์อยู่ในกระเป๋าหรืออยู่ไกล', vi:'Vẫn trò chuyện được dù điện thoại trong túi hay ở xa', es:'Habla aunque el móvil esté en el bolsillo o lejos'},
    stop:{ko:'⏹ 대화 끄기', en:'⏹ Turn off', ja:'⏹ 会話をオフ', zh:'⏹ 关闭对话', th:'⏹ ปิดโหมดสนทนา', vi:'⏹ Tắt trò chuyện', es:'⏹ Apagar conversación'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar'},
    ariaOpen:{ko:'대화 모드 선택 — 누르면 3가지 모드가 열려요', en:'Choose talk mode — opens 3 modes', ja:'会話モード選択 — 押すと3つのモードが開きます', zh:'选择对话模式 — 点按打开 3 种模式', th:'เลือกโหมดสนทนา — แตะเพื่อเปิด 3 โหมด', vi:'Chọn chế độ trò chuyện — chạm để mở 3 chế độ', es:'Elegir modo de conversación — abre 3 modos'},
    ariaCard:{ko:'선택하기', en:'select', ja:'選択', zh:'选择', th:'เลือก', vi:'chọn', es:'seleccionar'},
    proOnly:{ko:'PRO 회원만 사용이 가능해요', en:'Only PRO members can use this', ja:'PRO会員のみ利用できます', zh:'仅限 PRO 会员使用', th:'ใช้ได้เฉพาะสมาชิก PRO', vi:'Chỉ thành viên PRO mới dùng được', es:'Solo los miembros PRO pueden usar esto'},
    premiumOnly:{ko:'프리미엄 회원만 사용이 가능해요', en:'Only Premium members can use this', ja:'プレミアム会員のみ利用できます', zh:'仅限高级会员使用', th:'ใช้ได้เฉพาะสมาชิกพรีเมียม', vi:'Chỉ thành viên Premium mới dùng được', es:'Solo los miembros Premium pueden usar esto'}
  };
  var KA_RESEND_MS = 3000;
  var kaLast = null, kaSentAt = 0;

  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function el(id){ try{ return (typeof document !== 'undefined' && document && document.getElementById) ? document.getElementById(id) : null; }catch(e){ return null; } }
  function uiLang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function T(k){
    var e = V337_T[k] || {};
    return e[uiLang()] || e.ko || e.en || '';
  }
  function toast(msg){
    try{ if(window.jb318 && typeof window.jb318.toast === 'function'){ window.jb318.toast(msg); return true; } }catch(e0){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return true; } }catch(e2){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return true; } }catch(e3){}
    return false;
  }

  /* ---------- 상태 읽기 (기존 v318/jb318 훅 그대로 사용) ---------- */
  function v318api(){ try{ return window.v318 || null; }catch(e){ return null; } }
  function num(v){ v = Number(v); return (isFinite(v) && v > 0) ? v : 0; }
  function stNow(){
    try{ if(window.jb318 && typeof window.jb318.st === 'function'){ var s = window.jb318.st(); if(s) return s; } }catch(e){}
    return { dialogOn:false, earOn:false };
  }
  function pocketNow(){
    var v = v318api();
    try{ if(v && typeof v.pocketOn === 'function') return !!v.pocketOn(); }catch(e0){}
    try{ if(window.jb239 && typeof window.jb239.btMicOn === 'function') return !!window.jb239.btMicOn(); }catch(e1){}
    return false;
  }
  function pausedNow(){
    var v = v318api();
    try{ if(v && typeof v.isPaused === 'function') return !!v.isPaused(); }catch(e){}
    return false;
  }
  function tierNow(){
    var v = v318api();
    try{ if(v && typeof v.tier === 'function') return String(v.tier() || 'free'); }catch(e){}
    return 'free';
  }
  function freeUsed(){ var v = v318api(); try{ if(v && typeof v.freeTurns === 'function') return num(v.freeTurns()); }catch(e){} return 0; }
  function freeMax(){ var v = v318api(); try{ if(v && num(v.FREE_AUTO_MAX) > 0) return num(v.FREE_AUTO_MAX); }catch(e){} return 10; }
  function earUsed(){ var v = v318api(); try{ if(v && typeof v.earTurns === 'function') return num(v.earTurns()); }catch(e){} return 0; }
  function earMax(){ var v = v318api(); try{ if(v && num(v.FREE_EAR_MAX) > 0) return num(v.FREE_EAR_MAX); }catch(e){} return 20; }
  function modeNow(){
    var s = stNow();
    if(s.earOn) return pocketNow() ? 'pocket' : 'ear';
    if(s.dialogOn) return 'face';
    return '';
  }
  function modeInfo(m){
    if(m === 'face') return { ico:'🔁', t:T('faceT'), s:T('faceS') };
    if(m === 'ear') return { ico:'🎧', t:T('earT'), s:T('earS') };
    if(m === 'pocket') return { ico:'👖', t:T('pocketT'), s:T('pocketS') };
    return { ico:'💬', t:T('modeTitle'), s:'' };
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v337Style')) return true;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var st = document.createElement('style');
      st.id = 'v337Style';
      st.textContent =
        /* 기존 모드 버튼 3개는 DOM·핸들러 그대로 두고 시각적으로만 감춘다 (클릭 위임용) */
        '#v222ModeRow.v222mgmtrow #v221EarBtn,#v222ModeRow.v222mgmtrow #v304EarModeBtn,.dlgrow>#dialogBtn{display:none !important}' +
        /* 새 단일 모드 선택 버튼 (기존 자동 대화 버튼 자리 · 대기 버튼과 한 줄) */
        '.v337modebtn{flex:1 1 auto;min-width:0;display:inline-flex;align-items:center;justify-content:center;gap:6px;border:1.5px solid var(--line);background:var(--fill);color:var(--ink);border-radius:14px;padding:11px 10px;font-family:inherit;font-size:14px;font-weight:900;line-height:1.2;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .08s ease,box-shadow .15s ease}' +
        '.v337modebtn:active{transform:scale(.985)}' +
        '.v337modebtn .v337mbIco{flex:0 0 auto;font-size:16px;line-height:1}' +
        '.v337modebtn .v337mbTxt{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v337modebtn .v337mbCar{flex:0 0 auto;font-size:11px;opacity:.65}' +
        '.v337modebtn.on{background:linear-gradient(135deg,#FF8A3D 0%,#FF6A18 100%);border-color:#FF6A18;color:#fff;box-shadow:0 4px 14px rgba(255,106,24,.4)}' +
        '.v337modebtn.on .v337mbCar{opacity:.9}' +
        /* 바텀시트 3칸 선택 창 */
        '#v337Sheet{position:fixed;inset:0;z-index:100060;display:none}' +
        '#v337Sheet.on{display:block}' +
        '#v337Sheet .v337sheetBg{position:absolute;inset:0;background:rgba(8,10,16,.55);-webkit-backdrop-filter:blur(2px);backdrop-filter:blur(2px)}' +
        '#v337Sheet .v337sheet{position:absolute;left:50%;bottom:0;transform:translateX(-50%);width:min(100%,480px);max-height:92vh;overflow-y:auto;box-sizing:border-box;background:var(--card,#fff);color:var(--ink,#111);border-radius:22px 22px 0 0;padding:16px 14px calc(14px + env(safe-area-inset-bottom,0px));box-shadow:0 -12px 40px rgba(0,0,0,.35);font-family:inherit;animation:v337Up .18s ease-out}' +
        '@keyframes v337Up{from{transform:translate(-50%,26px);opacity:.4}to{transform:translate(-50%,0);opacity:1}}' +
        '#v337Sheet .v337shHead{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:2px 4px 12px}' +
        '#v337Sheet .v337shTtl{font-size:18px;font-weight:900;letter-spacing:-.3px;line-height:1.25;word-break:keep-all}' +
        '#v337Sheet .v337shX{flex:0 0 34px;width:34px;height:34px;border-radius:50%;border:1px solid var(--line);background:var(--fill);color:var(--ink);font-size:14px;font-weight:900;cursor:pointer;line-height:1;display:inline-flex;align-items:center;justify-content:center;-webkit-tap-highlight-color:transparent}' +
        '#v337Sheet .v337cards{display:flex;flex-direction:column;gap:9px}' +
        '#v337Sheet .v337card{display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;text-align:left;padding:14px 13px;border-radius:16px;border:1.5px solid var(--line);background:var(--fill);color:var(--ink);font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .08s ease}' +
        '#v337Sheet .v337card:active{transform:scale(.985)}' +
        '#v337Sheet .v337card .v337ci{flex:0 0 44px;width:44px;height:44px;border-radius:14px;background:var(--soft);display:inline-flex;align-items:center;justify-content:center;font-size:22px;line-height:1}' +
        '#v337Sheet .v337card .v337ct{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:3px}' +
        '#v337Sheet .v337card .v337cttl{font-size:16px;font-weight:900;line-height:1.25;letter-spacing:-.2px;word-break:keep-all}' +
        '#v337Sheet .v337card .v337cttlRow{display:flex;align-items:center;gap:6px;min-width:0;flex-wrap:nowrap}' +
        '#v337Sheet .v337card .v337bdg{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;padding:1px 6px;border-radius:999px;font-size:10px;font-weight:900;line-height:1.5;letter-spacing:.1px;white-space:nowrap}' +
        '#v337Sheet .v337card .v337bdg.bPro{background:#FFF1E0;color:#D84315;border:1px solid #FFB27A}' +
        '#v337Sheet .v337card .v337bdg.bPrem{background:linear-gradient(135deg,#FFE082,#FFB300);color:#4A2C00;border:1px solid #E6A200}' +
        'html[data-theme="dark"] #v337Sheet .v337card .v337bdg.bPro{background:#3a2415;color:#FFCC9A;border-color:#8a4b1d}' +
        'html[data-theme="dark"] #v337Sheet .v337card .v337bdg.bPrem{background:#4a3706;color:#FFE082;border-color:#B8860B}' +
        '#v337Sheet .v337card .v337csub{font-size:12.5px;font-weight:700;line-height:1.4;color:var(--sub,#666);word-break:keep-all}' +
        '#v337Sheet .v337card .v337ck{flex:0 0 24px;width:24px;height:24px;border-radius:50%;border:2px solid var(--line);display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:900;color:transparent;box-sizing:border-box}' +
        '#v337Sheet .v337card.on{border-color:var(--accent);background:var(--soft);box-shadow:0 0 0 1px var(--accent) inset}' +
        '#v337Sheet .v337card.on .v337ci{background:var(--accent);color:#fff}' +
        '#v337Sheet .v337card.on .v337ck{border-color:var(--accent);background:var(--accent);color:#fff}' +
        /* v338: 카드 오른쪽 ? 버튼 → 모드 상세 설명 시트 */
        '#v337Sheet .v337card .v337rt{flex:0 0 auto;display:inline-flex;align-items:center;gap:5px}' +
        '#v337Sheet .v337card .v337info{flex:0 0 26px;width:26px;height:26px;padding:0;border-radius:50%;border:1.5px solid var(--line);background:var(--card);color:var(--sub,#666);font-family:inherit;font-size:13px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v337Sheet .v337card .v337info:active{transform:scale(.94)}' +
        '#v337Info{position:fixed;inset:0;z-index:100070;display:none}' +
        '#v337Info.on{display:block}' +
        '#v337Info .v337infBg{position:absolute;inset:0;background:rgba(8,10,16,.55);-webkit-backdrop-filter:blur(2px);backdrop-filter:blur(2px)}' +
        '#v337Info .v337infPn{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(92%,420px);max-height:80vh;overflow-y:auto;box-sizing:border-box;background:var(--card,#fff);color:var(--ink,#111);border-radius:20px;padding:16px 15px;box-shadow:0 12px 40px rgba(0,0,0,.4);font-family:inherit}' +
        '#v337Info .v337infHead{display:flex;align-items:center;gap:8px;margin-bottom:8px}' +
        '#v337Info .v337infIco{flex:0 0 40px;width:40px;height:40px;border-radius:13px;background:var(--soft);display:inline-flex;align-items:center;justify-content:center;font-size:20px;line-height:1}' +
        '#v337Info .v337infTtl{flex:1 1 auto;min-width:0;font-size:17px;font-weight:900;line-height:1.25;letter-spacing:-.2px}' +
        '#v337Info .v337infX{flex:0 0 34px;width:34px;height:34px;border-radius:50%;border:1px solid var(--line);background:var(--fill);color:var(--ink);font-size:14px;font-weight:900;cursor:pointer;line-height:1;display:inline-flex;align-items:center;justify-content:center}' +
        '#v337Info .v337infBody{font-size:13.5px;font-weight:700;line-height:1.6;white-space:pre-line;word-break:keep-all;color:var(--ink)}' +
        '#v337Info .v337infClose{display:block;width:100%;margin-top:12px;padding:12px 10px;border-radius:14px;border:0;background:var(--accent,#FF6A18);color:#fff;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer}' +
        '#v337Sheet .v337stop{display:block;width:100%;margin-top:11px;padding:13px 10px;border-radius:14px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v337Sheet .v337stop[hidden]{display:none !important}' +
        /* 360px 좁은 화면 — 카드 여백만 살짝 줄여 줄바꿈·잘림 없이 */
        '@media (max-width:360px){#v337Sheet .v337sheet{padding:14px 11px calc(12px + env(safe-area-inset-bottom,0px))}#v337Sheet .v337card{gap:10px;padding:12px 11px}#v337Sheet .v337card .v337ci{flex-basis:40px;width:40px;height:40px;font-size:20px}#v337Sheet .v337card .v337cttl{font-size:15px}#v337Sheet .v337card .v337csub{font-size:12px}}';
      (document.head || document.documentElement || document.body).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 단일 모드 선택 버튼 ---------- */
  function ensureModeBtn(){
    try{
      if(el('v337ModeBtn')) return true;
      var db = el('dialogBtn'); if(!db || !db.parentNode) return false;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'dlg v337modebtn'; b.id = 'v337ModeBtn';
      b.setAttribute('aria-haspopup', 'dialog');
      b.setAttribute('aria-controls', 'v337Sheet');
      b.setAttribute('aria-pressed', 'false');
      var ico = document.createElement('span'); ico.className = 'v337mbIco'; ico.id = 'v337mbIco'; ico.textContent = '💬'; ico.setAttribute('aria-hidden', 'true');
      var tx = document.createElement('span'); tx.className = 'v337mbTxt'; tx.id = 'v337mbTxt'; tx.textContent = T('modeTitle');
      var car = document.createElement('span'); car.className = 'v337mbCar'; car.setAttribute('aria-hidden', 'true'); car.textContent = '▾';
      b.appendChild(ico); b.appendChild(tx); b.appendChild(car);
      b.addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
        openSheet();
      });
      db.parentNode.insertBefore(b, db);
      return true;
    }catch(e){ return false; }
  }
  function paintModeBtn(){
    var b = el('v337ModeBtn'); if(!b) return false;
    var m = modeNow();
    var info = modeInfo(m);
    var lg = uiLang();
    if(b.__m !== m || b.__lg !== lg){
      b.__m = m; b.__lg = lg;
      var ico = el('v337mbIco'), tx = el('v337mbTxt'), car = el('v337mbCar');
      if(ico && ico.textContent !== info.ico) ico.textContent = info.ico;
      if(tx && tx.textContent !== info.t) tx.textContent = info.t;
      if(car){ var cc = m ? '●' : '▾'; if(car.textContent !== cc) car.textContent = cc; }
      if(b.classList){ if(m) b.classList.add('on'); else b.classList.remove('on'); }
      try{ b.setAttribute('aria-pressed', m ? 'true' : 'false'); }catch(e0){}
      try{ b.setAttribute('aria-label', info.t + ' · ' + T('ariaOpen')); }catch(e1){}
    }
    return true;
  }

  /* ---------- 3칸 선택 창 ---------- */
  function cardHtml(id, ico, badge){
    /* v338: 카드 본체 = 모드 선택(div role=button · 안에 버튼을 못 넣으므로) · 오른쪽 ? 버튼 = 상세 설명(열기/닫기) */
    return '<div role="button" tabindex="0" class="v337card" id="v337Card_' + id + '" data-v337-card="' + id + '" aria-pressed="false">' +
      '<span class="v337ci" aria-hidden="true">' + ico + '</span>' +
      '<span class="v337ct"><span class="v337cttlRow"><b class="v337cttl" id="v337CT_' + id + '"></b><span class="v337bdg ' + (badge === 'pro' ? 'bPro' : 'bPrem') + '" id="v337CB_' + id + '"></span></span><span class="v337csub" id="v337CS_' + id + '"></span></span>' +
      '<span class="v337rt"><span class="v337ck" aria-hidden="true" id="v337CK_' + id + '">✓</span><button type="button" class="v337info" id="v337InfoBtn_' + id + '" data-v337-info="' + id + '" aria-label="?">?</button></span>' +
      '</div>';
  }
  function ensureSheet(){
    try{
      if(el('v337Sheet')) return true;
      if(typeof document === 'undefined' || !document || !document.body || !document.createElement) return false;
      var w = document.createElement('div');
      w.id = 'v337Sheet'; w.className = 'v337sheetWrap'; w.hidden = true;
      w.innerHTML =
        '<div class="v337sheetBg" data-v337-close="1"></div>' +
        '<div class="v337sheet" role="dialog" aria-modal="true" aria-labelledby="v337SheetTitle">' +
          '<div class="v337shHead"><b id="v337SheetTitle" class="v337shTtl"></b><button type="button" class="v337shX" id="v337SheetX" aria-label="">✕</button></div>' +
          '<div class="v337cards">' + cardHtml('face', '🔁', 'pro') + cardHtml('ear', '🎧', 'prem') + cardHtml('pocket', '👖', 'prem') + '</div>' +
          '<button type="button" class="v337stop" id="v337Stop" hidden></button>' +
        '</div>';
      document.body.appendChild(w);
      bindSheet();
      paintSheet();
      return true;
    }catch(e){ return false; }
  }
  function bindSheet(){
    var w = el('v337Sheet'); if(!w || w.__v337Bound) return false;
    w.__v337Bound = true;
    w.addEventListener('click', function(ev){
      var t = ev && ev.target;
      var card = null, closeBtn = null, stopBtn = null, infoBtn = null;
      /* v338: ? 버튼은 모드 선택과 분리 — 상세 설명만 연다 (stopPropagation) */
      try{ infoBtn = (t && t.closest) ? t.closest('[data-v337-info]') : null; }catch(eI){ infoBtn = null; }
      if(infoBtn){
        try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(eS0){}
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(eS1){}
        openInfo(infoBtn.getAttribute ? infoBtn.getAttribute('data-v337-info') : '');
        return;
      }
      try{ card = (t && t.closest) ? t.closest('[data-v337-card]') : null; }catch(e0){ card = null; }
      try{ closeBtn = (t && t.closest) ? t.closest('#v337SheetX') : null; }catch(e1){ closeBtn = null; }
      try{ stopBtn = (t && t.closest) ? t.closest('#v337Stop') : null; }catch(e2){ stopBtn = null; }
      try{ if(t && t.getAttribute && t.getAttribute('data-v337-close') === '1') closeBtn = t; }catch(e3){}
      if(card){ onCardTap(card.getAttribute ? card.getAttribute('data-v337-card') : ''); return; }
      if(closeBtn){ closeSheet(); return; }
      if(stopBtn){ turnOff(); return; }
    });
    try{
      w.addEventListener('keydown', function(ev){
        var t = ev && ev.target;
        var key = ev && (ev.key || '');
        if(key !== 'Enter' && key !== ' ' && key !== 'Spacebar') return;
        var card = null;
        try{ card = (t && t.closest) ? t.closest('[data-v337-card]') : null; }catch(eK0){ card = null; }
        var infoBtn = null;
        try{ infoBtn = (t && t.closest) ? t.closest('[data-v337-info]') : null; }catch(eK1){ infoBtn = null; }
        if(infoBtn){ try{ ev.preventDefault(); }catch(eK2){} openInfo(infoBtn.getAttribute('data-v337-info')); return; }
        if(card && t === card){ try{ ev.preventDefault(); }catch(eK3){} onCardTap(card.getAttribute('data-v337-card')); }
      });
    }catch(eKB){}
    return true;
  }

  /* ---------- v338 ? 버튼 → 모드 상세 설명 시트 (#v337Info) ---------- */
  var INFO_KEYS = { face:'faceI', ear:'earI', pocket:'pocketI' };
  function infoName(id){
    if(id === 'face') return T('faceT');
    if(id === 'ear') return T('earT');
    if(id === 'pocket') return T('pocketT');
    return '';
  }
  function infoIco(id){ return id === 'face' ? '🔁' : (id === 'ear' ? '🎧' : (id === 'pocket' ? '👖' : '💬')); }
  function ensureInfo(){
    try{
      if(el('v337Info')) return true;
      if(typeof document === 'undefined' || !document || !document.body || !document.createElement) return false;
      var w = document.createElement('div');
      w.id = 'v337Info'; w.hidden = true;
      w.innerHTML =
        '<div class="v337infBg" data-v337-infoclose="1"></div>' +
        '<div class="v337infPn" role="dialog" aria-modal="true" aria-labelledby="v337InfoTtl">' +
          '<div class="v337infHead"><span class="v337infIco" id="v337InfoIco" aria-hidden="true"></span><b class="v337infTtl" id="v337InfoTtl"></b><button type="button" class="v337infX" id="v337InfoX" aria-label="">✕</button></div>' +
          '<div class="v337infBody" id="v337InfoBody"></div>' +
          '<button type="button" class="v337infClose" id="v337InfoClose"></button>' +
        '</div>';
      document.body.appendChild(w);
      w.addEventListener('click', function(ev){
        var t = ev && ev.target;
        var closeHit = null;
        try{ closeHit = (t && t.closest) ? t.closest('#v337InfoX,#v337InfoClose,[data-v337-infoclose]') : null; }catch(eC){ closeHit = null; }
        if(closeHit) closeInfo();
      });
      return true;
    }catch(e){ return false; }
  }
  var infoCur = '';
  function openInfo(id){
    if(!INFO_KEYS[id]) return false;
    ensureInfo();
    var w = el('v337Info'); if(!w) return false;
    infoCur = id;
    paintInfo();
    try{ w.hidden = false; }catch(e0){}
    if(w.classList) w.classList.add('on');
    return true;
  }
  function closeInfo(){
    var w = el('v337Info'); if(!w) return false;
    if(w.classList) w.classList.remove('on');
    try{ w.hidden = true; }catch(e){}
    infoCur = '';
    return true;
  }
  function paintInfo(){
    var w = el('v337Info'); if(!w) return false;
    var id = infoCur || 'face';
    var tt = el('v337InfoTtl'); if(tt && tt.textContent !== infoName(id)) tt.textContent = infoName(id);
    var ic = el('v337InfoIco'); if(ic && ic.textContent !== infoIco(id)) ic.textContent = infoIco(id);
    var bd = el('v337InfoBody'); var btxt = T(INFO_KEYS[id]);
    if(bd && bd.textContent !== btxt) bd.textContent = btxt;
    var x = el('v337InfoX'); if(x && x.setAttribute && x.getAttribute('aria-label') !== T('close')) x.setAttribute('aria-label', T('close'));
    var cl = el('v337InfoClose'); if(cl && cl.textContent !== T('close')) cl.textContent = T('close');
    return true;
  }
  function paintSheet(){
    var w = el('v337Sheet'); if(!w) return false;
    var ttl = el('v337SheetTitle'); if(ttl && ttl.textContent !== T('title')) ttl.textContent = T('title');
    var x = el('v337SheetX'); if(x && x.setAttribute && x.getAttribute('aria-label') !== T('close')) x.setAttribute('aria-label', T('close'));
    var m = modeNow();
    var ids = ['face', 'ear', 'pocket'];
    for(var i = 0; i < ids.length; i++){
      var id = ids[i];
      var card = el('v337Card_' + id); if(!card) continue;
      var info = modeInfo(id);
      var tt = el('v337CT_' + id), ss = el('v337CS_' + id), bd = el('v337CB_' + id);
      if(tt && tt.textContent !== info.t) tt.textContent = info.t;
      if(ss && ss.textContent !== info.s) ss.textContent = info.s;
      var bt = T(id === 'face' ? 'badgePro' : 'badgePrem');
      if(bd && bd.textContent !== bt) bd.textContent = bt;
      var ib = el('v337InfoBtn_' + id);
      if(ib && ib.setAttribute){ var iar = T('infoTitle') + ' — ' + info.t; try{ if(ib.getAttribute('aria-label') !== iar){ ib.setAttribute('aria-label', iar); ib.title = T('infoOpen'); } }catch(eIB){} }
      var on = (m === id);
      if(card.classList){ if(on) card.classList.add('on'); else card.classList.remove('on'); }
      try{ card.setAttribute('aria-pressed', on ? 'true' : 'false'); }catch(e0){}
      try{ card.setAttribute('aria-label', info.t + ' — ' + info.s + ' · ' + T('ariaCard')); }catch(e1){}
    }
    var stp = el('v337Stop');
    if(stp){
      var show = !!m;
      if(stp.hidden === show) stp.hidden = !show;
      if(show && stp.textContent !== T('stop')) stp.textContent = T('stop');
    }
    return true;
  }
  function openSheet(){
    try{ injectCss(); }catch(e0){}
    try{ ensureSheet(); }catch(e1){}
    try{ closeInfo(); }catch(eI0){}
    var w = el('v337Sheet'); if(!w) return false;
    paintSheet();
    if(w.classList) w.classList.add('on');
    try{ w.hidden = false; }catch(e2){}
    return true;
  }
  function closeSheet(){
    try{ closeInfo(); }catch(eIC){}
    var w = el('v337Sheet'); if(!w) return false;
    if(w.classList) w.classList.remove('on');
    try{ w.hidden = true; }catch(e){}
    return true;
  }

  /* ---------- 카드 선택 → 기존 버튼·핸들러에 위임 ---------- */
  function onCardTap(id){
    if(id === 'face') return chooseFace();
    if(id === 'ear') return chooseEar(false);
    if(id === 'pocket') return chooseEar(true);
    return false;
  }
  /* ---------- v341 🔁 모드 전환 인계 — 이전 모드를 먼저 완전히 끄고 250ms 뒤 새 모드를 켠다 ----------
     · 제보(2026-12-24 01:39~01:42): 핸즈프리 → 자동: 화면만 바뀌고 무입력(핸즈프리 정리 작업이 새 자동 모드의 마이크·화면 켜짐을 덮어 끔)
       자동 → 핸즈프리: 전환 자체가 안 넘어감 (모드 시트를 v177 이 '화면 이탈'로 보고 닫을 때 자동 대화를 되살려 핸즈프리를 꺼 버림)
     · chooseFace/chooseEar: 이전 모드 명시적 선행 종료 → HANDOFF_MS(250ms) 인계 대기 → 새 모드 시작 → 화면 켜짐 재확보
     · 인계 중(switchingNow)에는 새 카드 탭 무시 · 새 탭이 오면 이전 예약을 취소한다 (연타 방어 토큰) */
  var HANDOFF_MS = 250;
  var handoffTimer = null, handoffSeq = 0, handoffAt = 0, handoffTo = '';
  function switchingNow(){ return !!handoffTimer || (nowMs() - handoffAt) < HANDOFF_MS; }
  /* v177 이 모드 시트를 '화면 이탈'로 보고 자동 대화를 되살리지 않게 예약 해제 (dialogOn 이면 중지까지 — 시작 전에만 부른다) */
  function clearAwayResume(){
    try{ if(window.jb177 && typeof window.jb177.stopAuto === 'function') window.jb177.stopAuto('v341-mode', false); }catch(eAR){}
    return true;
  }
  function keepScreenSync(){
    try{ if(typeof window.v341KeepScreen === 'function') return window.v341KeepScreen(); }catch(eKS){}
    return false;
  }
  function scheduleHandoff(to){
    if(handoffTimer){ try{ clearTimeout(handoffTimer); }catch(e0){} handoffTimer = null; }
    var my = ++handoffSeq;
    handoffTo = to; handoffAt = nowMs();
    try{
      handoffTimer = setTimeout(function(){
        if(my !== handoffSeq) return;
        handoffTimer = null; handoffAt = nowMs(); handoffTo = '';
        try{ if(to === 'face') startFaceNow(); else startEarNow(to === 'pocket'); }catch(e){}
        try{ paintModeBtn(); }catch(e1){}
        try{ paintSheet(); }catch(e2){}
        keepScreenSync();
      }, HANDOFF_MS);
    }catch(e){ handoffTimer = null; handoffAt = 0; return false; }
    return true;
  }
  function startFaceNow(){
    var db = el('dialogBtn');
    if(db && typeof db.click === 'function'){ try{ db.click(); }catch(e0){} }
    else { try{ if(window.jb318 && typeof window.jb318.dialogStart === 'function') window.jb318.dialogStart(false); }catch(e1){} }
    if(!stNow().dialogOn){ toast(T('proOnly')); return false; }   /* 게이트에 막힘 — 안전망 */
    closeSheet();
    try{ syncKeepAlive(true); }catch(e2){}
    keepScreenSync();
    return true;
  }
  function startEarNow(withPocket){
    var pk = pocketNow();
    /* 꺼져 있음 — 마이크 방식을 먼저 맞추고(프리미엄 확인 끝) 기존 핸즈프리 버튼(#v221EarBtn)을 눌러 켠다
       → v318 핸즈프리 게이트(20회 체험 토스트) · v291 배터리 안내창 그대로 */
    if(withPocket !== pk){
      try{ if(window.jb297 && typeof window.jb297.setEarMode === 'function') window.jb297.setEarMode(withPocket ? 'pocket' : 'phone'); }catch(e1){}
    }
    var eb = el('v221EarBtn');
    if(eb && typeof eb.click === 'function'){ try{ eb.click(); }catch(e2){} }
    if(!stNow().earOn){
      var bn = el('v291BattNotice');
      var battShown = !!(bn && bn.hidden === false);
      if(!battShown) toast(T('premiumOnly'));   /* 게이트에 막힘 — 짧은 안내 */
      return false;
    }
    try{ clearAwayResume(); }catch(eAR2){}
    closeSheet();
    keepScreenSync();
    return true;
  }
  /* 1. 마주 보고 대화 — 기존 자동 모드(#dialogBtn) */
  function chooseFace(){
    if(switchingNow()) return false;   /* 인계 중 — 연타 무시 */
    if(modeNow() === 'face'){ closeSheet(); return true; }
    /* 기존 v318 등급 규칙 그대로 — 무료는 자동 모드 10회 왕복 맛보기, 소진하면 PRO 잠금 */
    if(tierNow() === 'free' && freeUsed() >= freeMax()){ toast(T('proOnly')); return false; }
    var st = stNow();
    if(st.earOn){
      /* 핸즈프리 → 마주 보고 대화: 이전 모드를 먼저 끄고 250ms 뒤 자동 모드 시작 */
      try{ clearAwayResume(); }catch(eAR0){}
      try{
        if(window.jb318 && typeof window.jb318.v221EarStop === 'function') window.jb318.v221EarStop();
        else if(window.jb221 && typeof window.jb221.earStop === 'function') window.jb221.earStop();
      }catch(e0){}
      try{ if(window.jb318 && typeof window.jb318.v221EarStopTimers === 'function') window.jb318.v221EarStopTimers(); }catch(eS){}
      return scheduleHandoff('face');
    }
    clearAwayResume();   /* 자동 시작 전 — v177 예약이 남아 있으면 정리 (dialogOn 이면 중지 포함) */
    return startFaceNow();
  }
  /* 2·3. 핸즈프리 모드(withPocket=false) · 핸즈프리 이어폰 모드(withPocket=true) — 기존 핸즈프리(#v221EarBtn + #v304EarModeBtn) */
  function chooseEar(withPocket){
    if(switchingNow()) return false;   /* 인계 중 — 연타 무시 */
    var st = stNow();
    var tier = tierNow();
    var pk = pocketNow();
    if(st.earOn && ((withPocket && pk) || (!withPocket && !pk))){ closeSheet(); return true; }  /* 이미 그 모드로 사용 중 */
    /* 기존 v318 등급 규칙 그대로 — 주머니(듀얼)는 프리미엄 전용 · 핸즈프리는 무료/PRO 20회 체험 */
    if(withPocket && !pk && tier !== 'premium'){ toast(T('premiumOnly')); return false; }
    if(!st.earOn && (tier === 'free' || tier === 'pro') && earUsed() >= earMax()){ toast(T('premiumOnly')); return false; }
    if(st.earOn){
      /* 듣는 중 — 마이크 방식만 바꾼다 (실제 토글 버튼 #v304EarModeBtn 클릭 → 기존 핸들러·게이트) */
      if(withPocket !== pk){
        var mb = el('v304EarModeBtn');
        if(mb && typeof mb.click === 'function'){ try{ mb.click(); }catch(e0){} }
      }
      if(withPocket && !pocketNow()){ toast(T('premiumOnly')); return false; }   /* 게이트에 막힘 — 안전망 */
      closeSheet();
      return true;
    }
    /* 자동 모드 → 핸즈프리: 자동 모드를 먼저 완전히 끄고(설정 예약도 정리) 250ms 뒤 핸즈프리 시작 */
    var wasDialog = !!st.dialogOn;
    clearAwayResume();   /* dialogOn 이면 여기서 stopDialog 까지 된다 */
    if(wasDialog && stNow().dialogOn){
      try{ if(window.jb318 && typeof window.jb318.stopDialog === 'function') window.jb318.stopDialog(); }catch(e3){}
    }
    if(wasDialog) return scheduleHandoff(withPocket ? 'pocket' : 'ear');
    return startEarNow(withPocket);
  }
  /* ⏹ 대화 끄기 — 현재 모드 종료 */
  function turnOff(){
    var st = stNow();
    if(st.earOn){
      try{
        if(window.jb221 && typeof window.jb221.earStop === 'function') window.jb221.earStop();
        else if(window.jb318 && typeof window.jb318.v221EarStop === 'function') window.jb318.v221EarStop();
      }catch(e0){}
    }
    if(stNow().dialogOn){
      try{ if(window.jb318 && typeof window.jb318.stopDialog === 'function') window.jb318.stopDialog(); }catch(e1){}
    }
    closeSheet();
    try{ clearAwayResume(); }catch(eAR3){}
    try{ syncKeepAlive(true); }catch(e2){}
    keepScreenSync();
    return true;
  }

  /* ---------- ⚡ Deepgram 선연결 유지 상태 동기화 (JS → 네이티브) ----------
     대화 활성(자동모드·핸즈프리) && 대기 아님 → true · 대기 진입/모드 종료 → false */
  function nativeKA(on){
    try{
      var B = (typeof window !== 'undefined') ? window.AndroidBridge : null;
      if(B && typeof B.setDeepgramKeepAlive === 'function'){ B.setDeepgramKeepAlive(!!on); return true; }
    }catch(e0){}
    try{
      var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(A && typeof A.setDeepgramKeepAlive === 'function'){ A.setDeepgramKeepAlive(!!on); return true; }
    }catch(e1){}
    return false;
  }
  function kaDesired(){
    var s = stNow();
    var lk = false;
    try{ lk = !!(window.jb339 && typeof window.jb339.lockActive === 'function' && window.jb339.lockActive()); }catch(eLk339){}
    return !!(s.dialogOn || s.earOn || lk) && !pausedNow();
  }
  function syncKeepAlive(force){
    var want = kaDesired();
    var now = nowMs();
    if(!force && kaLast === want && !(want && (now - kaSentAt) > KA_RESEND_MS)) return want;
    kaLast = want; kaSentAt = now;
    nativeKA(want);
    return want;
  }
  function kaForce(flag){
    kaLast = !!flag; kaSentAt = nowMs();
    nativeKA(!!flag);
    return !!flag;
  }
  function hookEvents(){
    try{
      if(typeof window !== 'undefined' && window.addEventListener){
        window.addEventListener('jb318:pause', function(){ kaForce(false); });     /* 대기 진입 → 즉시 닫기 */
        window.addEventListener('jb318:resume', function(){ syncKeepAlive(true); }); /* 재개 → 다시 허용 */
      }
    }catch(e0){}
    try{
      if(typeof window !== 'undefined' && typeof window.__jbOn === 'function'){
        window.__jbOn('silencePause', function(){ kaForce(false); });
        window.__jbOn('srEngine', function(){ try{ syncKeepAlive(true); }catch(e){ } });
      }
    }catch(e1){}
  }

  function tick(){
    /* v338: 숨은 화면(document.hidden)에서는 UI 를 다시 그리지 않는다 — 선연결(KeepAlive) 동기화만 유지 */
    var hid = false;
    try{ hid = !!(typeof document !== 'undefined' && document && document.hidden); }catch(eH){}
    if(!hid){
      try{ injectCss(); }catch(e0){}
      try{ ensureModeBtn(); }catch(e1){}
      try{ ensureSheet(); }catch(e2){}
      try{ paintModeBtn(); }catch(e3){}
      try{ var w = el('v337Sheet'); if(w && w.classList && w.classList.contains('on')) paintSheet(); }catch(e4){}
    }
    try{ syncKeepAlive(false); }catch(e5){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureModeBtn(); }catch(e1){}
    try{ ensureSheet(); }catch(e2){}
    try{ hookEvents(); }catch(e3){}
    tick();
    try{ setInterval(tick, 1000); }catch(e4){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb337 = {
        version: 358,
        openSheet: openSheet,
        closeSheet: closeSheet,
        paintSheet: paintSheet,
        paintModeBtn: paintModeBtn,
        onCardTap: onCardTap,
        chooseFace: chooseFace,
        badgeOf: function(id){ return T(id === 'face' ? 'badgePro' : 'badgePrem'); },
        openInfo: openInfo, closeInfo: closeInfo, paintInfo: paintInfo, infoCur: function(){ return infoCur; }, infoName: infoName,
        chooseEar: chooseEar,
        turnOff: turnOff,
        modeNow: modeNow,
        HANDOFF_MS: HANDOFF_MS,
        switchingNow: switchingNow,
        startFaceNow: startFaceNow,
        startEarNow: startEarNow,
        clearAwayResume: clearAwayResume,
        syncKeepAlive: syncKeepAlive,
        kaForce: kaForce,
        kaDesired: kaDesired,
        tick: tick,
        T: V337_T
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
