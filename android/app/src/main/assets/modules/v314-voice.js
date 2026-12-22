(function(){
  /* ================================================================
     v314 🔊 자동모드 TTS 보호 · 👖 주머니 모드 격리 · ⇄ 자동모드 방향 라벨 통일 · ⚡ 자동모드 즉시 연결
       Q1 🔊 자동모드 TTS 완벽 보호
          · 자동 대화(dialogOn)에서 speakText 로 읽기 시작 → reading=true
          · 읽는 동안(reading)에는 새 읽기·새 문장 확정(dialogHandle)·턴 전환(flipListen/switchTurnNow)·
            중간 stopSpeak/v156QuietForListen/v177StopSpeakForListen·blur 끊기를 모두 막는다
          · 읽기 끝(ttsDone/ttsError → speakText onDone) 뒤 잔향 간격(GAP_MS 1100 · BT 1400)이 지나야
            dialogStart(마이크/Deepgram 열기)를 연다 (그 전에는 120ms 재확인으로 미룸)
          · 사용자의 ⏹ 정지(stopSpeak(true))·앱 이탈(hidden/pagehide)만 강제로 끊는다
       Q2 👖 주머니 모드 완벽 격리
          · 👖(SCO 마이크 · -26dB)는 핸즈프리 모드(v221EarOn) ON + 블루투스 이어폰 실제 연결일 때만 유효
          · 자동모드·수동모드·핸즈프리 OFF 에서는 v239BtMicOn/v256MicMode 가 항상 false('phone') → 📱 폰 마이크
          · 블루투스 미연결인데 👖를 누르면 거부 + 안내 토스트 · 연결이 끊기거나 핸즈프리를 끄면 자동 📱 복귀
       Q3 ⇄ 자동모드 방향 라벨 통일
          · 위 버튼(듣는중 · 출발 → 도착) · 입력 힌트(출발로 말씀하세요) · 본문 방향 라벨 · 결과 카드 언어 라벨을
            항상 현재 듣는 차례(listenLang → 상대)에 맞춘다
          · 턴이 넘어가면(flipListen) 지난 턴 입력글이 새 방향과 어긋나지 않게 비우고 새 방향으로 다시 칠한다
          · v310DirectionTick 은 자동모드에서 이 함수(window.v314AutoDirPaint)에 맡긴다
       window.v314 — 진단·테스트 API (reading · audioBlocked · pocketAllowed · dirNow · T)
     ================================================================ */
  if(typeof window === 'undefined') return;
  var doc = (typeof document !== 'undefined') ? document : null;
  var GAP_MS = 1100;          // 읽기 끝 → 마이크 재개까지 잔향 간격 (폰 스피커)
  var GAP_BT_MS = 1400;       // 블루투스·이어폰 출력은 링크·버퍼까지 더 기다린다
  var READ_MAX_MS = 30000;    // 안전장치 — 읽기 시작 뒤 이만큼 지나면 잠금을 스스로 푼다
  var DEFER_MS = 120;         // 잠금 중 dialogStart 재확인 간격

  var V314_T = {
    noEar: {
      ko: '👖 주머니 모드는 🎧 핸즈프리 모드를 켜고 블루투스 이어폰을 연결했을 때만 쓸 수 있어요',
      en: '👖 Pocket mode only works with 🎧 Hands-free mode on and Bluetooth earbuds connected',
      ja: '👖 ポケットモードは🎧ハンズフリーモードON＋Bluetoothイヤホン接続のときだけ使えます',
      zh: '👖 口袋模式仅在开启🎧免提模式并连接蓝牙耳机时可用',
      th: '👖 โหมดกระเป๋าใช้ได้เมื่อเปิด🎧โหมดแฮนด์ฟรีและเชื่อมต่อหูฟัง Bluetooth เท่านั้น',
      vi: '👖 Chế độ túi áo chỉ dùng được khi bật 🎧 chế độ rảnh tay và đã kết nối tai nghe Bluetooth',
      es: '👖 El modo bolsillo solo funciona con el modo 🎧 manos libres activado y auriculares Bluetooth conectados'
    },
    noBt: {
      ko: '📱 블루투스 이어폰이 연결돼 있지 않아 일반 모드로 바꿨어요',
      en: '📱 No Bluetooth earbuds connected — switched to Normal mode',
      ja: '📱 Bluetoothイヤホンが接続されていないため通常モードに切り替えました',
      zh: '📱 未连接蓝牙耳机 — 已切换到普通模式',
      th: '📱 ไม่ได้เชื่อมต่อหูฟัง Bluetooth — เปลี่ยนเป็นโหมดปกติแล้ว',
      vi: '📱 Chưa kết nối tai nghe Bluetooth — đã chuyển sang chế độ thường',
      es: '📱 No hay auriculares Bluetooth conectados — cambiado a modo normal'
    }
  };

  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function byId(id){ try{ return doc ? doc.getElementById(id) : null; }catch(e){ return null; } }
  function isAuto(){ try{ return !!window.dialogOn; }catch(e){ return false; } }
  function isTranslating(){
    var t = byId('detectTag');
    var tx = t ? String(t.textContent || '') : '';
    return tx.indexOf('번역 중') >= 0;
  }
  function v314Toast(msg){
    var s = String(msg == null ? '' : msg).trim();
    if(!s) return;
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(s); return; } }catch(e){}
    try{ if(typeof window.toast === 'function') window.toast(s); }catch(e2){}
  }
  function v314T(key){
    var lg = 'ko';
    try{ lg = String(window.uiLang || 'ko'); }catch(e){}
    var m = V314_T[key] || V314_T.noEar;
    return m[lg] || m.en || m.ko;
  }

  /* ===================== Q2 👖 주머니 모드 격리 ===================== */
  function btOn(){
    try{
      var A = window.AND || window.AndroidNative;
      if(A && typeof A.isBluetoothHeadphoneOn === 'function') return !!A.isBluetoothHeadphoneOn();
    }catch(e){}
    return false;
  }
  function earOn(){
    try{
      if(window.v221EarOn) return true;
      if(window.jb221 && typeof window.jb221.earOn === 'function') return !!window.jb221.earOn();
    }catch(e){}
    return false;
  }
  function pocketAllowed(){ return earOn() && btOn(); }
  function pocketSaved(){
    try{ return (typeof localStorage !== 'undefined' && localStorage.getItem('jb239_ear_btmic_v1') === '1'); }catch(e){ return false; }
  }
  var _inPaintPocket = false, _inPocketWatch = false;
  function v314PaintPocket(){
    if(_inPaintPocket) return;
    _inPaintPocket = true;
    try{
      try{ if(typeof window.v256PaintMicMode === 'function') window.v256PaintMicMode(); }catch(e){}
      try{ if(typeof window.v297PaintEarMode === 'function') window.v297PaintEarMode(); }catch(e2){}
    }finally{ _inPaintPocket = false; }
  }
  var origBtMicOn = window.v239BtMicOn;
  var origSetBtMic = window.v239SetBtMic;
  /* 유효 주머니 모드 — 저장값이 1 이어도 핸즈프리 ON + 블루투스 이어폰 연결일 때만 true */
  function v314BtMicOn(){
    var raw = false;
    try{ raw = origBtMicOn ? !!origBtMicOn() : false; }catch(e){ raw = false; }
    return raw && pocketAllowed();
  }
  /* 👖 켜기 요청 — 조건(핸즈프리 ON + BT 연결)이 아니면 거부하고 📱 로 유지 + 안내 토스트 */
  function v314SetBtMic(on){
    on = !!on;
    if(on && !pocketAllowed()){
      var noBt = earOn() && !btOn();
      try{ if(origSetBtMic) origSetBtMic.call(this, false); }catch(e){}
      try{ v314PaintPocket(); }catch(e2){}
      /* v307 알약 클릭 핸들러(60ms 뒤 토스트)보다 뒤에 안내가 남게 한 번 더 띄운다 */
      try{
        setTimeout(function(){ v314Toast(noBt ? (function(){ try{ if(window.v307 && typeof window.v307.T === 'function'){ var m = window.v307.T('pocketNoBt'); if(m) return m; } }catch(e0){} return v314T('noBt'); })() : v314T('noEar')); }, 90);
      }catch(e3){}
      v314Toast(noBt ? v314T('noBt') : v314T('noEar'));
      return false;
    }
    var res = false;
    try{ res = origSetBtMic ? origSetBtMic.apply(this, arguments) : false; }catch(e4){ res = false; }
    try{ v314PaintPocket(); }catch(e5){}
    return res;
  }
  var lastRevertAt = 0, pocketPrev = { ear:false, bt:false };
  /* 저장된 👖 가 더는 유효하지 않으면(핸즈프리 OFF · BT 끊김) 자동으로 📱 복귀 */
  function v314PocketRevert(notify){
    if(!pocketSaved()) return false;
    if(pocketAllowed()) return false;
    var noBt = earOn() && !btOn();
    try{ if(origSetBtMic) origSetBtMic.call(window, false); }catch(e1){}
    try{ v314PaintPocket(); }catch(e2){}
    if(notify){
      var t = nowMs();
      if((t - lastRevertAt) > 6000){
        lastRevertAt = t;
        v314Toast(noBt ? v314T('noBt') : v314T('noEar'));
      }
    }
    return true;
  }
  function v314PocketWatch(){
    if(_inPocketWatch) return false;
    _inPocketWatch = true;
    try{
      var e = earOn(), b = btOn();
      var raw = pocketSaved();
      if(raw && !(e && b)){
        var notify = !!(pocketPrev.ear && e && !b);   // 핸즈프리는 켜져 있는데 BT 가 끊긴 경우 안내
        v314PocketRevert(notify);
      }
      pocketPrev.ear = e; pocketPrev.bt = b;
      return raw;
    }catch(err){ return false; }
    finally{ _inPocketWatch = false; }
  }

  /* ===================== Q1 🔊 자동모드 TTS 보호 ===================== */
  var reading = false, readingAt = 0, tailUntil = 0, deferTmr = 0;
  function readingAlive(){
    if(!reading) return false;
    if(readingAt && (nowMs() - readingAt) > READ_MAX_MS){ reading = false; return false; }
    return true;
  }
  function audioBlocked(){
    if(readingAlive()) return true;
    if(tailUntil && nowMs() < tailUntil) return true;
    return false;
  }
  function v314ClearTtsLock(){
    reading = false; tailUntil = 0;
    if(deferTmr){ try{ clearTimeout(deferTmr); }catch(e){} deferTmr = 0; }
  }
  function deferDialogStart(keepText){
    if(deferTmr){ try{ clearTimeout(deferTmr); }catch(e){} }
    deferTmr = setTimeout(function(){
      deferTmr = 0;
      if(!isAuto()) return;
      try{ if(typeof window.dialogStart === 'function') window.dialogStart(!!keepText); }catch(e0){}
    }, DEFER_MS);
  }
  function wrapSpeakText(){
    var orig = window.speakText;
    if(typeof orig !== 'function') return;
    window.speakText = function(text, code, onDone, opts){
      var auto = isAuto();
      var replay = !!(opts && opts.replay);
      if(auto && readingAlive()){
        if(!replay) return false;                       // 자동모드 읽는 중 새 읽기 → 재생을 끊지 않는다
        try{ if(typeof window.stopSpeak === 'function') window.stopSpeak(true); }catch(e0){}
        v314ClearTtsLock();
      }
      if(!auto) return orig.apply(this, arguments);
      reading = true; readingAt = nowMs(); tailUntil = 0;
      var called = false;
      var done = function(){
        if(called) return; called = true;
        reading = false;
        var gap = (btOn() || earOn()) ? GAP_BT_MS : GAP_MS;
        tailUntil = nowMs() + gap;
        try{ if(typeof onDone === 'function') onDone.apply(this, arguments); }catch(e1){}
      };
      return orig.call(this, text, code, done, opts);
    };
  }
  function wrapDialogStart(){
    var orig = window.dialogStart;
    if(typeof orig !== 'function') return;
    window.dialogStart = function(keepText){
      if(isAuto() && (audioBlocked() || isTranslating())){
        deferDialogStart(keepText);                      // TTS 끝 + 잔향 뒤에만 마이크/Deepgram 재개
        return false;
      }
      return orig.apply(this, arguments);
    };
  }
  function wrapDialogHandle(){
    var orig = window.dialogHandle;
    if(typeof orig !== 'function') return;
    window.dialogHandle = function(q){
      if(isAuto() && readingAlive()){
        try{ window.dialogFinalizing = false; }catch(e0){}
        return false;                                    // 읽는 중 새 문장 확정이 끼어들지 못한다
      }
      return orig.apply(this, arguments);
    };
  }
  function wrapStopProtection(){
    var os = window.stopSpeak;
    if(typeof os === 'function'){
      window.stopSpeak = function(force){
        if(isAuto() && readingAlive() && !force) return false;   // 자동모드 읽는 중 중간 끊기 차단
        if(force) v314ClearTtsLock();
        return os.apply(this, arguments);
      };
    }
    var oq = window.v156QuietForListen;
    if(typeof oq === 'function'){
      window.v156QuietForListen = function(){
        if(isAuto() && readingAlive()) return false;     // 듣기를 열려고 읽던 소리를 끊지 않는다
        return oq.apply(this, arguments);
      };
    }
    var oq2 = window.v177StopSpeakForListen;
    if(typeof oq2 === 'function'){
      window.v177StopSpeakForListen = function(){
        if(isAuto() && readingAlive()) return false;
        return oq2.apply(this, arguments);
      };
    }
    var om = window.v157MuteSpeech;
    if(typeof om === 'function'){
      window.v157MuteSpeech = function(why){
        if(isAuto() && readingAlive() && String(why || '').indexOf('blur') >= 0) return false;   // blur 로 읽기를 끊지 않는다
        return om.apply(this, arguments);
      };
    }
    var od = window.stopDialog;
    if(typeof od === 'function'){
      window.stopDialog = function(){
        var was = isAuto();
        v314ClearTtsLock();
        var r = od.apply(this, arguments);
        if(was){ try{ if(typeof window.stopSpeak === 'function') window.stopSpeak(true); }catch(e){} }
        return r;
      };
    }
  }

  /* ===================== Q3 ⇄ 자동모드 방향 라벨 통일 ===================== */
  function langNameSafe(code){
    try{ if(typeof window.langLabel === 'function') return String(window.langLabel(code) || ''); }catch(e){}
    return '';
  }
  function dirNow(){
    var from = '';
    try{ from = String(window.listenLang || 'ko'); }catch(e){ from = 'ko'; }
    var to = '';
    try{ to = (typeof window.dialogOther === 'function') ? String(window.dialogOther(from)) : (from === 'ko' ? 'en' : 'ko'); }
    catch(e2){ to = (from === 'ko' ? 'en' : 'ko'); }
    return { from:from, to:to, fromName:langNameSafe(from), toName:langNameSafe(to) };
  }
  var _inDirPaint = false, _origDialogLabel = null;
  /* 자동모드의 모든 방향 표시를 현재 듣는 차례(dirNow)로 맞춘다 */
  function v314AutoDirPaint(){
    if(_inDirPaint) return false;
    _inDirPaint = true;
    try{
      if(!isAuto()) return false;
      var d = dirNow();
      if(!d.fromName || !d.toName) return false;
      var s = byId('srcLabel'), t = byId('tgtLabel'), tag = byId('detectTag'), ol = byId('outLang');
      if(s && String(s.textContent || '') !== d.fromName) s.textContent = d.fromName;
      if(t && String(t.textContent || '') !== d.toName) t.textContent = d.toName;
      var want = d.fromName + ' → ' + d.toName;
      /* v315: "자동 감지 · …" 구분 표기(v315-stt.js)는 덮어쓰지 않는다 */
      if(tag && !isTranslating() && String(tag.textContent || '') !== want && String(tag.textContent || '').indexOf(' · ') < 0) tag.textContent = want;
      if(ol && String(ol.textContent || '') !== d.toName) ol.textContent = d.toName;
      /* 입력 힌트 · 듣는 중 버튼 문구가 다른 방향이면 다시 칠한다 */
      var hint = byId('micLangHint');
      var ht = hint ? String(hint.textContent || '') : '';
      if(hint && ht && ht.indexOf(d.fromName) < 0){
        try{ if(typeof window.updateMicLangHint === 'function') window.updateMicLangHint(); }catch(e0){}
      }
      var db = byId('dialogBtn');
      var dbt = db ? String(db.textContent || '') : '';
      if(db && dbt.indexOf(d.fromName) < 0 && dbt.indexOf(d.toName) < 0){
        try{ if(typeof _origDialogLabel === 'function') _origDialogLabel(); }catch(e1){}
      }
      return true;
    }catch(e){ return false; }
    finally{ _inDirPaint = false; }
  }
  /* 턴이 넘어가면 지난 턴 글씨를 비우고 새 방향으로 칠한다 (지난 턴 글씨가 새 방향과 엇갈리지 않게) */
  function v314ClearStaleTurn(){
    try{
      if(!isAuto()) return false;
      var inp = byId('input');
      if(inp){ inp.value = ''; try{ if(typeof window.autoGrow === 'function') window.autoGrow(); }catch(e0){} }
      try{ if(typeof window.showEmpty === 'function') window.showEmpty((typeof window.uiT === 'function') ? window.uiT('outEmpty') : '번역이 여기에 나와요'); }catch(e1){}
      var tag = byId('detectTag'); if(tag) tag.textContent = '';
      var roman = byId('roman'); if(roman) roman.textContent = '';
      v314AutoDirPaint();
      return true;
    }catch(e){ return false; }
  }
  function wrapFlipListen(){
    var orig = window.flipListen;
    if(typeof orig !== 'function') return;
    window.flipListen = function(){
      if(isAuto() && readingAlive()) return false;       // 읽는 중 턴 전환 금지
      var r = orig.apply(this, arguments);
      if(isAuto()) v314ClearStaleTurn();
      return r;
    };
  }
  function wrapSwitchTurn(){
    var orig = window.switchTurnNow;
    if(typeof orig !== 'function') return;
    window.switchTurnNow = function(){
      if(isAuto() && (readingAlive() || isTranslating())) return false;
      return orig.apply(this, arguments);
    };
  }
  function wrapDialogLabel(){
    var od = window.dialogLabel;
    if(typeof od !== 'function') return;
    _origDialogLabel = od;
    window.dialogLabel = function(){
      var r = od.apply(this, arguments);
      if(isAuto()) v314AutoDirPaint();
      return r;
    };
  }

  /* ===================== 초기 연결 ===================== */
  function wirePocket(){
    /* 전역 함수(v256MicMode 등이 이름으로 부른다)와 jb239 객체 참조 둘 다 v314 격리 함수로 바꾼다 */
    try{ window.v239BtMicOn = v314BtMicOn; }catch(eG1){}
    try{ window.v239SetBtMic = v314SetBtMic; }catch(eG2){}
    try{ if(window.jb239){ window.jb239.btMicOn = v314BtMicOn; window.jb239.setBtMic = v314SetBtMic; } }catch(e){}
    try{
      var eb = byId('v221EarBtn');
      if(eb && eb.addEventListener) eb.addEventListener('click', function(){ setTimeout(function(){ v314PocketWatch(); v314PaintPocket(); }, 120); });
    }catch(e2){}
    try{
      var db = byId('dialogBtn');
      if(db && db.addEventListener) db.addEventListener('click', function(){ setTimeout(function(){ v314PocketWatch(); v314PaintPocket(); }, 160); });
    }catch(e3){}
    try{
      var mb = byId('v304EarModeBtn');
      if(mb && mb.addEventListener) mb.addEventListener('click', function(){ setTimeout(function(){ v314PocketWatch(); v314PaintPocket(); }, 60); });
    }catch(e4){}
    try{
      if(doc && doc.addEventListener) doc.addEventListener('visibilitychange', function(){
        if(!doc.hidden){ v314PocketWatch(); if(isAuto()) v314AutoDirPaint(); }
      });
    }catch(e6){}
    try{
      setInterval(function(){
        try{ if(typeof window.v313Hidden === 'function' && window.v313Hidden('v314VoicePoll')) return; }catch(e0){}
        v314PocketWatch();
        if(isAuto()) v314AutoDirPaint();
      }, 900);
    }catch(e7){}
    try{ setTimeout(function(){ try{ v314PocketWatch(); v314PaintPocket(); }catch(e8a){} }, 1800); }catch(e8){}
  }
  function v314Init(){
    try{ wrapStopProtection(); }catch(e1){}
    try{ wrapSpeakText(); }catch(e2){}
    try{ wrapDialogHandle(); }catch(e3){}
    try{ wrapDialogStart(); }catch(e4){}
    try{ wrapFlipListen(); }catch(e5){}
    try{ wrapSwitchTurn(); }catch(e6){}
    try{ wrapDialogLabel(); }catch(e7){}
    try{ wirePocket(); }catch(e8){}
  }

  try{
    window.v314 = {
      version: 314,
      reading: readingAlive,
      audioBlocked: audioBlocked,
      tailUntil: function(){ return tailUntil; },
      isTranslating: isTranslating,
      pocketAllowed: pocketAllowed,
      pocketSaved: pocketSaved,
      pocketWatch: v314PocketWatch,
      pocketRevert: v314PocketRevert,
      btMicOn: v314BtMicOn,
      setBtMic: v314SetBtMic,
      dirPaint: v314AutoDirPaint,
      clearStale: v314ClearStaleTurn,
      dirNow: dirNow,
      clearTtsLock: v314ClearTtsLock,
      T: v314T
    };
    window.v314AutoDirPaint = v314AutoDirPaint;
    window.v314TtsBlocked = audioBlocked;
  }catch(eW){}

  v314Init();
})();
