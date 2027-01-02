/* =====================================================================
   v334 🎤 한 번 눌러 말하기(1탭 1턴) · 일반 자동모드 에코 가드 · 진단 바 여백/위치 · 이전 「EN ·」 라벨 정리
     ① 수동 카드 2곳(위/아래)에 「한 번 눌러 말하기」 버튼 추가
        · 한 번 톡 탭 → ■ 정지 아이콘 + 「듣고 있습니다…」 로 바뀌고 실시간 interim 이 입력칸에 쭉 올라온다
        · 말이 끝나면(Deepgram speech_final · google onend) 자동 종료 → 번역·읽기 → 다시 🎤 대기
        · 녹음 중 ■ 를 한 번 더 누르면 즉시 종료(지금까지 들은 말로 번역) · 기존 누르고 말하기(PTT)는 그대로
     ② 일반 자동모드 에코 가드 — TTS 종료 직후 3.5초 안에 직전 TTS 문장과 닮은 문장이 들어오면 버린다
        (index.html dialogHandle 이 window.jb334Echo(q) 를 기존 에코 필터와 함께 부른다)
     ③ 하단 진단 바(#v322Diag) — 하단 툴바에 단단히 붙이고(둥근 상단 · 불투명) 본문 여백·최근 목록 아래 여백 보강
        · 새 「방금 한 말」이 추가될 때 화면이 맨 아래를 보고 있었으면 맨 아래로 따라가 첫 줄이 가리지 않게
     ④ 이어폰 자동모드 여유 — JS 안전망 3600ms(이어폰) 는 Deepgram 엔드포인팅 1400ms 로 넘긴다 (폰 마이크는 v333 그대로)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V334_T = {
    tap: {
      ko: '원터치 말하기', en: 'One-touch talk', ja: 'ワンタッチで話す', zh: '一键说话',
      th: 'พูดแตะเดียว', vi: 'Nói một chạm', es: 'Hablar con un toque', ru:'Разговор в одно касание'
    },
    tapSub: {
      ko: '1탭 · 자동으로 끝', en: '1-tap · auto stop', ja: '1タップ・自動停止', zh: '单击 · 自动停止',
      th: 'แตะ 1 ครั้ง · หยุดอัตโนมัติ', vi: '1 chạm · tự dừng', es: '1 toque · fin automático', ru:'1 нажатие · автоматическая остановка'
    },
    tapOn: {
      ko: '듣고 있습니다…', en: 'Listening…', ja: '聞き取り中…', zh: '正在聆听…',
      th: 'กำลังฟัง…', vi: 'Đang nghe…', es: 'Escuchando…', ru:'Слушаю…'
    },
    tapOnSub: {
      ko: '■ 다시 누르면 멈춤', en: '■ tap to stop', ja: '■ タップで停止', zh: '■ 点一下停止',
      th: '■ แตะเพื่อหยุด', vi: '■ chạm để dừng', es: '■ toca para parar', ru:'■ нажмите, чтобы остановить'
    },
    tapAria: {
      ko: '원터치 말하기 — 말이 끝나면 자동으로 번역해요', en: 'One-touch talk — stops by itself when you finish',
      ja: 'ワンタッチで話す — 話し終わると自動で翻訳', zh: '一键说话 — 说完自动翻译',
      th: 'พูดแตะเดียว — พูดจบแล้วแปลอัตโนมัติ', vi: 'Nói một chạm — nói xong tự động dịch',
      es: 'Hablar con un toque — al terminar traduce solo', ru:'Разговор в одно касание — прекращается сам по себе, когда вы заканчиваете'
    },
    tapOnAria: {
      ko: '듣고 있습니다 — 다시 누르면 지금까지 들은 말로 번역해요', en: 'Listening — tap again to stop and translate',
      ja: '聞き取り中 — もう一度タップすると停止して翻訳', zh: '正在聆听 — 再点一下停止并翻译',
      th: 'กำลังฟัง — แตะอีกครั้งเพื่อหยุดและแปล', vi: 'Đang nghe — chạm lần nữa để dừng và dịch',
      es: 'Escuchando — toca otra vez para parar y traducir', ru:'Слушаю — нажмите еще раз, чтобы остановить и перевести'
    }
  };
  var V334_NATIVE_EAR_MS = 1400;   /* 이어폰 자동모드 Deepgram 엔드포인팅 */
  var V334_SRC_SILENCE = 3600;     /* index.html V334_EAR_SILENCE_MS */
  var V334_TAP_MAX_MS = 25000;     /* 1탭 듣기 안전 상한 */
  var ECHO_TAIL_MS = 3500;

  function nowMs(){ return Date.now(); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function uiLang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function T(k){
    var e = V334_T[k] || {};
    return e[uiLang()] || e.ko || e.en || '';
  }

  function injectCss(){
    try{
      if(el('v334Style')) return true;
      var st = document.createElement('style');
      st.id = 'v334Style';
      st.textContent =
        /* ① 1탭 말하기 버튼 — 기존 누르고 말하기(PTT) 옆 */
        '.microw .mic.v334tap{flex:0 0 44% !important;min-width:0;flex-direction:column;gap:2px;padding:8px 6px !important;font-size:12.5px;line-height:1.2}' +
        '.mic.v334tap .micmain{flex-wrap:wrap;gap:3px;text-align:center}' +
        '.mic.v334tap .miclang{font-size:10px;letter-spacing:0}' +
        '.mic.v334tap.on{background:var(--accent);color:#fff;border-color:var(--accent);animation:pulse 1.1s ease-in-out infinite}' +
        '.microw2 .mic.v334tap{background:rgba(255,255,255,.14) !important;border-color:rgba(255,255,255,.8) !important;color:#fff !important}' +
        '.microw2 .mic.v334tap.on{background:#fff !important;color:var(--accent-ink) !important;border-color:#fff !important}' +
        '@media (max-width:360px){.mic.v334tap{font-size:11.5px !important}.mic.v334tap .miclang{font-size:9px}}' +
        /* ③ 하단 진단 바 — 하단 툴바 꼭대기에 단단히 붙이고(불투명 · 둥근 상단) 가림 방지 여백 */
        'html.jb334diagon #v322Diag{bottom:calc(var(--jb-sab,0px) + 56px) !important;background:#0b1220 !important;border-radius:10px 10px 0 0 !important;padding:4px 8px !important;box-shadow:0 -1px 0 rgba(255,255,255,.08) !important;opacity:1 !important}' +
        'html.jb334diagon body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 96px) !important}' +
        'html.jb334diagon #recentWrap{padding-bottom:34px !important;scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 100px) !important}' +
        'html.jb334diagon{scroll-padding-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 100px) !important}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ① 1탭 말하기 버튼 ---------- */
  function makeBtn(id, icId, labId, subId, w){
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'mic v334tap'; b.id = id;
    b.setAttribute('aria-pressed', 'false');
    b.innerHTML = '<span class="miclang" id="' + subId + '"></span><span class="micmain"><span class="ic" id="' + icId + '">🎤</span><span id="' + labId + '"></span></span>';
    b.addEventListener('click', function(e){
      try{ if(e && e.preventDefault) e.preventDefault(); if(e && e.stopPropagation) e.stopPropagation(); }catch(e1){}
      try{ if(typeof window.v234Haptic === 'function') window.v234Haptic(10); }catch(e2){}
      try{ if(typeof window.jb334Tap === 'function') window.jb334Tap(w); }catch(e3){}
      paint();
    });
    return b;
  }
  function ensureButtons(){
    try{
      var src = el('micBtn');
      if(src && src.parentNode && !el('v334TapSrc')){
        var b1 = makeBtn('v334TapSrc', 'v334TapSrcIc', 'v334TapSrcLab', 'v334TapSrcSub', 'src');
        src.parentNode.insertBefore(b1, src.nextSibling);
      }
      var tgt = el('micBtn2');
      if(tgt && tgt.parentNode && !el('v334TapTgt')){
        var b2 = makeBtn('v334TapTgt', 'v334TapTgtIc', 'v334TapTgtLab', 'v334TapTgtSub', 'tgt');
        tgt.parentNode.insertBefore(b2, tgt.nextSibling);
      }
      return true;
    }catch(e){ return false; }
  }
  function activeTap(){
    try{ return (typeof window.jb334TW === 'function') ? window.jb334TW() : null; }catch(e){ return null; }
  }
  function paintOne(w, on){
    try{
      var sfx = (w === 'src') ? 'Src' : 'Tgt';
      var b = el('v334Tap' + sfx); if(!b) return;
      if(b.classList) b.classList.toggle('on', !!on);
      var par = on ? 'true' : 'false';
      if(b.getAttribute('aria-pressed') !== par) b.setAttribute('aria-pressed', par);
      var ic = el('v334Tap' + sfx + 'Ic'), lab = el('v334Tap' + sfx + 'Lab'), sub = el('v334Tap' + sfx + 'Sub');
      var icx = on ? '■' : '🎤', l1 = on ? T('tapOn') : T('tap'), l2 = on ? T('tapOnSub') : T('tapSub');
      if(ic && ic.textContent !== icx) ic.textContent = icx;
      if(lab && lab.textContent !== l1) lab.textContent = l1;
      if(sub && sub.textContent !== l2) sub.textContent = l2;
      var aria = on ? T('tapOnAria') : T('tapAria');
      if(b.getAttribute('aria-label') !== aria){ b.setAttribute('aria-label', aria); b.title = aria; }
    }catch(e){}
  }
  function paint(){
    var a = activeTap();
    paintOne('src', a === 'src');
    paintOne('tgt', a === 'tgt');
  }

  /* ---------- ② 일반 자동모드 에코 가드 ---------- */
  var ttsOnPrev = false, lastTtsEndAt = 0, lastTtsText = '';
  function pollTts(){
    var on = false, txt = '';
    try{ if(window.jb177 && typeof window.jb177.ttsOn === 'function') on = !!window.jb177.ttsOn(); }catch(e){}
    try{ if(window.jb177 && typeof window.jb177.state === 'function'){ var st = window.jb177.state(); if(st && st.spokeText) txt = String(st.spokeText); } }catch(e2){}
    if(on){
      if(!ttsOnPrev){
        ttsOnPrev = true;
        if(!txt){ try{ var o = el('out'); if(o) txt = String(o.textContent || ''); }catch(e3){} }
      }
      if(txt) lastTtsText = txt;
    } else if(ttsOnPrev){
      ttsOnPrev = false; lastTtsEndAt = nowMs();
      if(txt) lastTtsText = txt;
    }
  }
  function norm(s){
    return String(s == null ? '' : s).toLowerCase()
      .replace(/[\s\u00A0.,!?~…·'"“”‘’()\[\]{}:;_\-–—]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function tokens(s){ var n = norm(s); return n ? n.split(' ') : []; }
  function overlap(a, b){
    var A = tokens(a), B = tokens(b);
    if(!A.length || !B.length) return 0;
    var counts = {}, i, w, common = 0;
    for(i = 0; i < A.length; i++) counts[A[i]] = (counts[A[i]] || 0) + 1;
    for(i = 0; i < B.length; i++){ w = B[i]; if(counts[w] > 0){ common++; counts[w]--; } }
    return common / Math.max(A.length, B.length);
  }
  function bigramSim(a, b){
    if(!a || !b) return 0;
    if(a === b) return 1;
    if(a.length < 2 || b.length < 2) return 0;
    var m = {}, i, g, common = 0;
    for(i = 0; i < a.length - 1; i++){ g = a.substr(i, 2); m[g] = (m[g] || 0) + 1; }
    for(i = 0; i < b.length - 1; i++){ g = b.substr(i, 2); if(m[g] > 0){ common++; m[g]--; } }
    return (2 * common) / (a.length - 1 + b.length - 1);
  }
  /* dialogHandle 이 기존 에코 필터와 함께 부른다 — true 면 에코로 보고 버린다 */
  function echoDrop(q){
    try{
      var now = nowMs();
      var on = false;
      try{ on = !!(window.jb177 && window.jb177.ttsOn && window.jb177.ttsOn()); }catch(e){}
      var endAt = on ? now : lastTtsEndAt;
      if(!endAt) return false;
      var dt = now - endAt;
      if(dt < 0 || dt > ECHO_TAIL_MS) return false;
      var said = lastTtsText;
      if(!said){ try{ var o = el('out'); said = o ? String(o.textContent || '') : ''; }catch(e2){} }
      var s = norm(said), t = norm(q);
      if(t.length < 2 || s.length < 2) return false;
      if(t === s) return true;
      if(s.indexOf(t) >= 0 || t.indexOf(s) >= 0){
        var sh = Math.min(t.length, s.length), lg = Math.max(t.length, s.length);
        if(sh / lg >= 0.45) return true;
      }
      if(overlap(q, said) >= 0.4) return true;
      if(bigramSim(t.replace(/ /g, ''), s.replace(/ /g, '')) >= 0.58) return true;
      var n = Math.min(t.length, s.length), i = 0;
      while(i < n && t.charAt(i) === s.charAt(i)) i++;
      if(n >= 4 && (i / n) >= 0.6 && (n / Math.max(t.length, s.length)) >= 0.4) return true;
      return false;
    }catch(e){ return false; }
  }

  /* ---------- ③ 진단 바 클래스 · 최근 목록 따라가기 ---------- */
  function syncDiag(){
    try{
      var chip = el('v322Diag');
      var on = !!(chip && chip.style && chip.style.display && chip.style.display !== 'none');
      var root = document.documentElement;
      if(!root || !root.classList) return;
      if(on && !root.classList.contains('jb334diagon')) root.classList.add('jb334diagon');
      else if(!on && root.classList.contains('jb334diagon')) root.classList.remove('jb334diagon');
    }catch(e){}
  }
  var nearBottom = true;
  function updNear(){
    try{
      var d = document.documentElement;
      var h = Math.max((d && d.scrollHeight) || 0, (document.body && document.body.scrollHeight) || 0);
      var y = (window.pageYOffset || (d && d.scrollTop) || 0) + (window.innerHeight || 0);
      nearBottom = (y >= h - 140);
    }catch(e){}
  }
  function watchRecent(){
    try{
      var rec = el('recent');
      if(!rec || !window.MutationObserver) return false;
      var mo = new MutationObserver(function(){
        try{
          if(!nearBottom) return;
          setTimeout(function(){
            try{ window.scrollTo(0, Math.max((document.documentElement && document.documentElement.scrollHeight) || 0, (document.body && document.body.scrollHeight) || 0)); }catch(e1){}
          }, 60);
        }catch(e2){}
      });
      mo.observe(rec, { childList: true });
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ④ 이어폰 자동모드 setSilenceMs 안전망 분리 (3600 → 1400) ---------- */
  function wrapSilence(){
    try{
      var n = window.AndroidNative;
      if(!n || typeof n.setSilenceMs !== 'function' || n.__v334SilenceWrap) return false;
      var orig = n.setSilenceMs;
      n.setSilenceMs = function(ms){
        var v = parseInt(ms, 10);
        if(!isFinite(v)) v = 700;
        if(v === V334_SRC_SILENCE) v = V334_NATIVE_EAR_MS;   /* 이어폰 자동모드 JS 안전망 3600 → Deepgram 1.4초 */
        try{ return orig.call(n, v); }catch(e){}
      };
      n.__v334SilenceWrap = true;
      return true;
    }catch(e){ return false; }
  }

  var tapSide = null, tapAt = 0;
  function tick(){
    if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v334Tick')) return;
    try{ ensureButtons(); }catch(e0){}
    try{ paint(); }catch(e1){}
    try{ wrapSilence(); }catch(e2){}
    try{ syncDiag(); }catch(e3){}
    try{ pollTts(); }catch(e4){}
    try{
      var a = activeTap();
      if(a !== tapSide){ tapSide = a; tapAt = a ? nowMs() : 0; }
      else if(a && tapAt && (nowMs() - tapAt) > V334_TAP_MAX_MS){
        try{ if(typeof window.jb334Tap === 'function') window.jb334Tap(a); }catch(e5){}
        tapSide = null; tapAt = 0; paint();
      }
    }catch(e6){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureButtons(); }catch(e1){}
    try{ watchRecent(); }catch(e2){}
    try{ updNear(); window.addEventListener('scroll', updNear, { passive: true }); }catch(e3){}
    try{
      if(window.__jbOn){
        window.__jbOn('srStart', function(){ try{ updNear(); }catch(e4){} });
      }
    }catch(e5){}
    try{ pollTts(); }catch(e6){}
    tick();
    try{ setInterval(tick, 1000); }catch(e7){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb334Echo = echoDrop;
      window.jb334 = { version: 334, echoDrop: echoDrop, T: T, ensureButtons: ensureButtons, paint: paint,
        syncDiag: syncDiag, wrapSilence: wrapSilence, activeTap: activeTap, tick: tick,
        ECHO_TAIL_MS: ECHO_TAIL_MS, NATIVE_EAR_MS: V334_NATIVE_EAR_MS, SRC_SILENCE: V334_SRC_SILENCE };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
