/* =====================================================================
   v337 🗂 3칸 모드 선택 창 + ⚡ Deepgram 대화 중 선연결 유지(KeepAlive)
     ① 첫 화면의 모드 버튼 3개(자동 대화 · 핸즈프리 · 주머니 모드)를 깔끔한 버튼 1개(#v337ModeBtn)로 묶고,
        누르면 「어떻게 대화할까요?」 3칸 선택 창(바텀시트 #v337Sheet)이 뜬다 (7개 국어)
          1. 마주 보고 대화      — 폰만 들고 버튼 없이 번갈아 대화해요        (기존 자동 모드 · #dialogBtn)
          2. 이어폰 끼고 대화    — 폰을 테이블에 두고 이어폰으로 들으며 대화해요 (핸즈프리 일반 · #v221EarBtn + 폰 마이크)
          3. 이어폰 주머니 모드  — 폰이 주머니에 있거나 떨어져 있어도 대화해요 (핸즈프리 주머니 · #v221EarBtn + #v304EarModeBtn)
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
    earT:{ko:'이어폰 끼고 대화', en:'Talk with earbuds', ja:'イヤホンで会話', zh:'戴耳机对话', th:'คุยด้วยหูฟัง', vi:'Nói chuyện bằng tai nghe', es:'Hablar con auriculares'},
    earS:{ko:'폰을 테이블에 두고 이어폰으로 들으며 대화해요', en:'Leave your phone on the table and listen through your earbuds', ja:'スマホをテーブルに置いて、イヤホンで聞きながら話します', zh:'把手机放在桌上，用耳机边听边聊', th:'วางโทรศัพท์ไว้บนโต๊ะ แล้วฟังผ่านหูฟังขณะคุย', vi:'Đặt điện thoại trên bàn và nghe qua tai nghe khi trò chuyện', es:'Deja el móvil en la mesa y escucha por los auriculares'},
    pocketT:{ko:'이어폰 주머니 모드', en:'Earbud pocket mode', ja:'イヤホン ポケットモード', zh:'耳机口袋模式', th:'โหมดหูฟังในกระเป๋า', vi:'Chế độ túi tai nghe', es:'Modo bolsillo con auriculares'},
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
        '#v337Sheet .v337card .v337csub{font-size:12.5px;font-weight:700;line-height:1.4;color:var(--sub,#666);word-break:keep-all}' +
        '#v337Sheet .v337card .v337ck{flex:0 0 24px;width:24px;height:24px;border-radius:50%;border:2px solid var(--line);display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:900;color:transparent;box-sizing:border-box}' +
        '#v337Sheet .v337card.on{border-color:var(--accent);background:var(--soft);box-shadow:0 0 0 1px var(--accent) inset}' +
        '#v337Sheet .v337card.on .v337ci{background:var(--accent);color:#fff}' +
        '#v337Sheet .v337card.on .v337ck{border-color:var(--accent);background:var(--accent);color:#fff}' +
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
  function cardHtml(id, ico){
    return '<button type="button" class="v337card" id="v337Card_' + id + '" data-v337-card="' + id + '" aria-pressed="false">' +
      '<span class="v337ci" aria-hidden="true">' + ico + '</span>' +
      '<span class="v337ct"><b class="v337cttl" id="v337CT_' + id + '"></b><span class="v337csub" id="v337CS_' + id + '"></span></span>' +
      '<span class="v337ck" aria-hidden="true">✓</span></button>';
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
          '<div class="v337cards">' + cardHtml('face', '🔁') + cardHtml('ear', '🎧') + cardHtml('pocket', '👖') + '</div>' +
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
      var card = null, closeBtn = null, stopBtn = null;
      try{ card = (t && t.closest) ? t.closest('[data-v337-card]') : null; }catch(e0){ card = null; }
      try{ closeBtn = (t && t.closest) ? t.closest('#v337SheetX') : null; }catch(e1){ closeBtn = null; }
      try{ stopBtn = (t && t.closest) ? t.closest('#v337Stop') : null; }catch(e2){ stopBtn = null; }
      try{ if(t && t.getAttribute && t.getAttribute('data-v337-close') === '1') closeBtn = t; }catch(e3){}
      if(card){ onCardTap(card.getAttribute ? card.getAttribute('data-v337-card') : ''); return; }
      if(closeBtn){ closeSheet(); return; }
      if(stopBtn){ turnOff(); return; }
    });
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
      var tt = el('v337CT_' + id), ss = el('v337CS_' + id);
      if(tt && tt.textContent !== info.t) tt.textContent = info.t;
      if(ss && ss.textContent !== info.s) ss.textContent = info.s;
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
    var w = el('v337Sheet'); if(!w) return false;
    paintSheet();
    if(w.classList) w.classList.add('on');
    try{ w.hidden = false; }catch(e2){}
    return true;
  }
  function closeSheet(){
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
  /* 1. 마주 보고 대화 — 기존 자동 모드(#dialogBtn) */
  function chooseFace(){
    if(modeNow() === 'face'){ closeSheet(); return true; }
    /* 기존 v318 등급 규칙 그대로 — 무료는 자동 모드 10회 왕복 맛보기, 소진하면 PRO 잠금 */
    if(tierNow() === 'free' && freeUsed() >= freeMax()){ toast(T('proOnly')); return false; }
    var db = el('dialogBtn');
    if(db && typeof db.click === 'function'){ try{ db.click(); }catch(e0){} }
    else { try{ if(window.jb318 && typeof window.jb318.dialogStart === 'function') window.jb318.dialogStart(false); }catch(e1){} }
    if(!stNow().dialogOn){ toast(T('proOnly')); return false; }   /* 게이트에 막힘 — 안전망 */
    closeSheet();
    return true;
  }
  /* 2·3. 이어폰 끼고 대화(withPocket=false) · 이어폰 주머니 모드(withPocket=true) — 기존 핸즈프리(#v221EarBtn + #v304EarModeBtn) */
  function chooseEar(withPocket){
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
    closeSheet();
    return true;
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
    try{ syncKeepAlive(true); }catch(e2){}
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
    return !!(s.dialogOn || s.earOn) && !pausedNow();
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
    try{ injectCss(); }catch(e0){}
    try{ ensureModeBtn(); }catch(e1){}
    try{ ensureSheet(); }catch(e2){}
    try{ paintModeBtn(); }catch(e3){}
    try{ var w = el('v337Sheet'); if(w && w.classList && w.classList.contains('on')) paintSheet(); }catch(e4){}
    try{ syncKeepAlive(false); }catch(e5){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureModeBtn(); }catch(e1){}
    try{ ensureSheet(); }catch(e2){}
    try{ hookEvents(); }catch(e3){}
    tick();
    try{ setInterval(tick, 200); }catch(e4){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb337 = {
        version: 337,
        openSheet: openSheet,
        closeSheet: closeSheet,
        paintSheet: paintSheet,
        paintModeBtn: paintModeBtn,
        onCardTap: onCardTap,
        chooseFace: chooseFace,
        chooseEar: chooseEar,
        turnOff: turnOff,
        modeNow: modeNow,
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
