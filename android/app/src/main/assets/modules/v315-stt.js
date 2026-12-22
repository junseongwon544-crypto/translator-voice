(function(){
  /* ================================================================
     v315 🎤 기본 말 인식 = 폰 내장 실시간 SpeechRecognizer(무료 · 서버비 0원) · ⚡ 정밀 = Deepgram
       Q1 1탭 전환 스위치
          · localStorage 'jb315_stt_engine' — 기본 'native' (📱 기본) / 'deepgram' (⚡ 정밀)
          · 로드·변경·화면 복귀 때마다 AndroidBridge.setSttEngine(mode) 로 앱(SharedPreferences)과 동기화
          · 번역기 상단 자동모드 줄 옆 칩 #v315SttChip (📱 기본 ↔ ⚡ 정밀) · ⚙️ 설정 맨 위 같은 토글 행 #v315SetRow
          · 토글 전환 토스트 7개 국어
       Q2 ⇄ 방향 라벨 불일치 보정 (자동모드)
          · 듣는 차례(listenLang → 상대)와 하단 본문 라벨(#detectTag)이 어긋나면
            "자동 감지 · 한국어 → 영어" 처럼 명확히 구분해 표시 (엉뚱한 방향 문구가 그대로 보이지 않게)
          · 듣는 차례가 다음 턴으로 넘어갔는데 지난 턴 입력/라벨이 남아 있으면 지우고 새 방향으로 다시 칠한다
          · 상단/하단 언어 라벨을 현재 듣는 차례에 맞춘다 (값이 다를 때만 쓴다)
       안전 규칙 (v310 P0 재발 금지)
          · MutationObserver 는 반드시 disconnect() + 180ms 디바운스 + 값 비교 가드
          · 변경이 없으면 DOM 에 쓰지 않는다 · 재진입(_inDir) 가드
       window.v315 — 진단·테스트 API (version · getEngine · setEngine · toggle · dirFix · T)
     ================================================================ */
  if(typeof window === 'undefined') return;
  var doc = (typeof document !== 'undefined') ? document : null;
  var STORE_KEY = 'jb315_stt_engine';
  var DIR_DEBOUNCE_MS = 180;
  var POLL_MS = 1500;

  var T = {
    toNative: {
      ko: '📱 기본 인식 — 폰 내장 실시간 인식(무료)으로 바꿨어요',
      en: '📱 Basic — Switched to the phone’s built-in real-time speech recognition (free)',
      ja: '📱 基本 — スマホ内蔵のリアルタイム音声認識（無料）に切り替えました',
      zh: '📱 基本 — 已切换到手机内置实时语音识别（免费）',
      th: '📱 พื้นฐาน — เปลี่ยนเป็นระบบรู้จำเสียงเรียลไทม์ในเครื่อง (ฟรี) แล้ว',
      vi: '📱 Cơ bản — Đã chuyển sang nhận dạng giọng nói thời gian thực tích hợp sẵn (miễn phí)',
      es: '📱 Básico — Cambiado al reconocimiento de voz en tiempo real del teléfono (gratuito)'
    },
    toDeepgram: {
      ko: '⚡ 정밀 인식 — Deepgram으로 바꿨어요',
      en: '⚡ Precision — Switched to Deepgram',
      ja: '⚡ 高精度 — Deepgram に切り替えました',
      zh: '⚡ 精准 — 已切换到 Deepgram',
      th: '⚡ แม่นยำ — เปลี่ยนเป็น Deepgram แล้ว',
      vi: '⚡ Chính xác — Đã chuyển sang Deepgram',
      es: '⚡ Precisión — Cambiado a Deepgram'
    },
    chipNative: {ko:'📱 기본', en:'📱 Basic', ja:'📱 基本', zh:'📱 基本', th:'📱 พื้นฐาน', vi:'📱 Cơ bản', es:'📱 Básico'},
    chipDeepgram: {ko:'⚡ 정밀', en:'⚡ Precision', ja:'⚡ 高精度', zh:'⚡ 精准', th:'⚡ แม่นยำ', vi:'⚡ Chính xác', es:'⚡ Precisión'},
    chipTitleNative: {
      ko: '지금: 📱 기본(폰 내장 실시간 · 무료) · 눌러서 ⚡ 정밀(Deepgram)로 바꾸기',
      en: 'Now: 📱 Basic (phone built-in · free) · tap to switch to ⚡ Precision (Deepgram)',
      ja: '現在: 📱 基本（スマホ内蔵・無料）· 押して ⚡ 高精度（Deepgram）へ',
      zh: '当前: 📱 基本（手机内置 · 免费）· 点按切换到 ⚡ 精准（Deepgram）',
      th: 'ตอนนี้: 📱 พื้นฐาน (ในเครื่อง · ฟรี) · แตะเพื่อเปลี่ยนเป็น ⚡ แม่นยำ (Deepgram)',
      vi: 'Hiện tại: 📱 Cơ bản (tích hợp sẵn · miễn phí) · nhấn để chuyển sang ⚡ Chính xác (Deepgram)',
      es: 'Ahora: 📱 Básico (del teléfono · gratuito) · toca para cambiar a ⚡ Precisión (Deepgram)'
    },
    chipTitleDeepgram: {
      ko: '지금: ⚡ 정밀(Deepgram) · 눌러서 📱 기본(폰 내장 · 무료)으로 바꾸기',
      en: 'Now: ⚡ Precision (Deepgram) · tap to switch to 📱 Basic (phone built-in · free)',
      ja: '現在: ⚡ 高精度（Deepgram）· 押して 📱 基本（スマホ内蔵・無料）へ',
      zh: '当前: ⚡ 精准（Deepgram）· 点按切换到 📱 基本（手机内置 · 免费）',
      th: 'ตอนนี้: ⚡ แม่นยำ (Deepgram) · แตะเพื่อเปลี่ยนเป็น 📱 พื้นฐาน (ในเครื่อง · ฟรี)',
      vi: 'Hiện tại: ⚡ Chính xác (Deepgram) · nhấn để chuyển sang 📱 Cơ bản (tích hợp sẵn · miễn phí)',
      es: 'Ahora: ⚡ Precisión (Deepgram) · toca para cambiar a 📱 Básico (del teléfono · gratuito)'
    },
    setHead: {
      ko: '🎤 말 인식 방식', en: '🎤 Speech engine', ja: '🎤 音声認識方式', zh: '🎤 语音识别方式',
      th: '🎤 ระบบรู้จำเสียง', vi: '🎤 Cách nhận dạng giọng nói', es: '🎤 Motor de voz'
    },
    setNative: {
      ko: '📱 기본 (폰 내장 · 무료)', en: '📱 Basic (phone built-in · free)', ja: '📱 基本（スマホ内蔵・無料）',
      zh: '📱 基本（手机内置 · 免费）', th: '📱 พื้นฐาน (ในเครื่อง · ฟรี)', vi: '📱 Cơ bản (tích hợp sẵn · miễn phí)',
      es: '📱 Básico (del teléfono · gratuito)'
    },
    setDeepgram: {
      ko: '⚡ 정밀 (Deepgram)', en: '⚡ Precision (Deepgram)', ja: '⚡ 高精度（Deepgram）', zh: '⚡ 精准（Deepgram）',
      th: '⚡ แม่นยำ (Deepgram)', vi: '⚡ Chính xác (Deepgram)', es: '⚡ Precisión (Deepgram)'
    },
    setDesc: {
      ko: '기본은 폰 내장 실시간 인식으로 서버비 0원 · 정밀은 Deepgram으로 바로 비교해 볼 수 있어요',
      en: 'Basic uses the phone’s built-in real-time recognition (zero server cost) · Precision uses Deepgram for comparison',
      ja: '基本はスマホ内蔵のリアルタイム認識（サーバー費0円）· 高精度はDeepgramで比較できます',
      zh: '基本使用手机内置实时识别（零服务器费用）· 精准使用 Deepgram 方便对比',
      th: 'พื้นฐานใช้การรู้จำเรียลไทม์ในเครื่อง (ไม่มีค่าเซิร์ฟเวอร์) · แม่นยำใช้ Deepgram เพื่อเปรียบเทียบ',
      vi: 'Cơ bản dùng nhận dạng thời gian thực tích hợp sẵn (không tốn phí máy chủ) · Chính xác dùng Deepgram để so sánh',
      es: 'Básico usa el reconocimiento en tiempo real del teléfono (sin costo de servidor) · Precisión usa Deepgram para comparar'
    },
    autoDetect: {
      ko: '자동 감지', en: 'Auto-detect', ja: '自動検出', zh: '自动检测', th: 'ตรวจอัตโนมัติ', vi: 'Tự nhận diện', es: 'Detección automática'
    }
  };

  function curLang(){
    try{ return String(window.uiLang || 'ko'); }catch(e){ return 'ko'; }
  }
  function T_(key){
    var m = T[key] || T.toNative;
    var lg = curLang();
    return m[lg] || m.en || m.ko;
  }
  function byId(id){
    try{ return doc ? doc.getElementById(id) : null; }catch(e){ return null; }
  }
  function toast(msg){
    var s = String(msg == null ? '' : msg).trim();
    if(!s) return;
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(s); return; } }catch(e){}
    try{ if(typeof window.toast === 'function'){ window.toast(s); return; } }catch(e2){}
  }
  function normMode(mode){
    var m = String(mode == null ? '' : mode).trim().toLowerCase();
    return (m === 'deepgram') ? 'deepgram' : 'native';
  }
  function getEngine(){
    try{
      if(typeof localStorage === 'undefined' || !localStorage) return 'native';
      var v = localStorage.getItem(STORE_KEY);
      return normMode(v == null ? 'native' : v);
    }catch(e){ return 'native'; }
  }
  function syncNative(mode){
    var m = normMode(mode);
    try{
      var B = window.AndroidBridge;
      if(B && typeof B.setSttEngine === 'function'){ B.setSttEngine(m); }
    }catch(e){}
    try{
      var N = window.AndroidNative;
      if(N && typeof N.setSttEngine === 'function'){ N.setSttEngine(m); }
    }catch(e2){}
  }
  function setEngine(mode, opts){
    var m = normMode(mode);
    try{ if(typeof localStorage !== 'undefined' && localStorage) localStorage.setItem(STORE_KEY, m); }catch(e){}
    syncNative(m);
    paint();
    if(!(opts && opts.silent === true)){
      toast(T_(m === 'deepgram' ? 'toDeepgram' : 'toNative'));
    }
    return m;
  }
  function toggleEngine(){
    return setEngine(getEngine() === 'native' ? 'deepgram' : 'native');
  }

  /* ===================== Q1 1탭 전환 UI ===================== */
  var _styleEl = null, _chipEl = null, _setRowEl = null, _setNativeBtn = null, _setDeepgramBtn = null;
  var _setHeadEl = null, _setDescEl = null;
  var CSS = '.v315SttChip{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;border:1.5px solid var(--line,#d8d8d8);background:var(--bg,#fff);color:var(--ink,#222);font-family:inherit;font-size:12px;font-weight:900;line-height:1;padding:8px 10px;border-radius:999px;cursor:pointer;white-space:nowrap}'
    + '.v315SttChip.on{background:#fff4d6;border-color:#e0a800;color:#6d4c00}'
    + '.v315SetRow{margin:0 0 12px;border:1.5px solid var(--line,#d8d8d8);border-radius:14px;padding:10px 11px;background:var(--bg,#fff)}'
    + '.v315SetHead{font-size:13px;font-weight:900;color:var(--ink,#222);margin:0 0 6px}'
    + '.v315SetSeg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}'
    + '.v315SetBtn{border:1.5px solid var(--line,#d8d8d8);background:transparent;color:var(--ink,#222);border-radius:10px;padding:9px 6px;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer;line-height:1.25}'
    + '.v315SetBtn.on{background:var(--accent,#ffb300);border-color:var(--accent,#ffb300);color:#111}'
    + '.v315SetDesc{margin:6px 2px 0;font-size:11.5px;line-height:1.45;color:var(--sub,#777)}';
  function ensureStyle(){
    if(!doc) return;
    if(_styleEl || byId('v315SttStyle')) return;
    try{
      var st = doc.createElement('style');
      st.id = 'v315SttStyle';
      st.textContent = CSS;
      var head = doc.head || doc.getElementsByTagName('head')[0] || doc.documentElement;
      if(head && head.appendChild) head.appendChild(st);
      _styleEl = st;
    }catch(e){}
  }
  function setTextIf(el, txt){
    if(!el) return false;
    var want = String(txt == null ? '' : txt);
    if(String(el.textContent || '') === want) return false;
    el.textContent = want;
    return true;
  }
  function setClassIf(el, cls, on){
    if(!el) return;
    try{
      if(el.classList && el.classList.toggle){ el.classList.toggle(cls, !!on); return; }
    }catch(e){}
    try{
      var want = String(el.className || '');
      var has = want.indexOf(cls) >= 0;
      if(!!on === has) return;
      el.className = on ? (want ? want + ' ' + cls : cls) : want.replace(cls, '').replace(/\\s+/g, ' ').trim();
    }catch(e2){}
  }
  function ensureChip(){
    if(!doc) return null;
    if(_chipEl || byId('v315SttChip')){ if(!_chipEl) _chipEl = byId('v315SttChip'); return _chipEl; }
    try{
      var db = byId('dialogBtn');
      var row = (db && db.parentNode) ? db.parentNode : null;
      if(!row || !row.appendChild) return null;
      var chip = doc.createElement('button');
      chip.type = 'button';
      chip.id = 'v315SttChip';
      chip.className = 'v315SttChip';
      if(chip.setAttribute){ chip.setAttribute('aria-label', 'STT'); chip.setAttribute('aria-pressed', 'false'); }
      if(chip.addEventListener){
        chip.addEventListener('click', function(){ toggleEngine(); });
      }
      var sw = byId('dialogSwitch');
      if(sw && sw.parentNode === row && row.insertBefore){
        row.insertBefore(chip, sw.nextSibling || null);
      } else {
        row.appendChild(chip);
      }
      _chipEl = chip;
      return chip;
    }catch(e){ return null; }
  }
  function ensureSetRow(){
    if(!doc) return null;
    if(_setRowEl || byId('v315SetRow')){ if(!_setRowEl) _setRowEl = byId('v315SetRow'); return _setRowEl; }
    try{
      var sm = byId('setModal');
      if(!sm) return null;
      var card = sm.firstElementChild || sm.firstChild;
      if(!card || !card.appendChild) return null;
      var row = doc.createElement('div');
      row.id = 'v315SetRow';
      row.className = 'v315SetRow';
      var head = doc.createElement('div');
      head.id = 'v315SetHead';
      head.className = 'v315SetHead';
      row.appendChild(head);
      var seg = doc.createElement('div');
      seg.id = 'v315SetSeg';
      seg.className = 'v315SetSeg';
      if(seg.setAttribute) seg.setAttribute('role', 'group');
      var bn = doc.createElement('button');
      bn.type = 'button'; bn.id = 'v315SetNative'; bn.className = 'v315SetBtn';
      if(bn.addEventListener) bn.addEventListener('click', function(){ setEngine('native'); });
      var bd = doc.createElement('button');
      bd.type = 'button'; bd.id = 'v315SetDeepgram'; bd.className = 'v315SetBtn';
      if(bd.addEventListener) bd.addEventListener('click', function(){ setEngine('deepgram'); });
      seg.appendChild(bn);
      seg.appendChild(bd);
      row.appendChild(seg);
      var desc = doc.createElement('p');
      desc.id = 'v315SetDesc';
      desc.className = 'v315SetDesc';
      row.appendChild(desc);
      var lead = byId('setLead');
      if(lead && lead.parentNode === card && lead.nextSibling && card.insertBefore){
        card.insertBefore(row, lead.nextSibling);
      } else if(lead && lead.nextSibling === null && card.insertBefore){
        card.appendChild(row);
      } else {
        card.appendChild(row);
      }
      _setRowEl = row; _setHeadEl = head; _setNativeBtn = bn; _setDeepgramBtn = bd; _setDescEl = desc;
      return row;
    }catch(e){ return null; }
  }
  function paint(){
    try{
      var eng = getEngine();
      var isDg = (eng === 'deepgram');
      if(!_chipEl) ensureChip();
      if(_chipEl){
        setTextIf(_chipEl, isDg ? T_('chipDeepgram') : T_('chipNative'));
        setClassIf(_chipEl, 'on', isDg);
        var ctitle = isDg ? T_('chipTitleDeepgram') : T_('chipTitleNative');
        try{ if(_chipEl.title !== ctitle) _chipEl.title = ctitle; }catch(eT){}
        try{ if(_chipEl.setAttribute) _chipEl.setAttribute('aria-label', ctitle); }catch(eA){}
        try{ if(_chipEl.setAttribute) _chipEl.setAttribute('aria-pressed', isDg ? 'true' : 'false'); }catch(eP){}
      }
      if(!_setRowEl) ensureSetRow();
      if(_setRowEl){
        setTextIf(_setHeadEl, T_('setHead'));
        setTextIf(_setNativeBtn, T_('setNative'));
        setTextIf(_setDeepgramBtn, T_('setDeepgram'));
        setTextIf(_setDescEl, T_('setDesc'));
        setClassIf(_setNativeBtn, 'on', !isDg);
        setClassIf(_setDeepgramBtn, 'on', isDg);
        try{ if(_setNativeBtn && _setNativeBtn.setAttribute) _setNativeBtn.setAttribute('aria-pressed', (!isDg) ? 'true' : 'false'); }catch(eN){}
        try{ if(_setDeepgramBtn && _setDeepgramBtn.setAttribute) _setDeepgramBtn.setAttribute('aria-pressed', isDg ? 'true' : 'false'); }catch(eD){}
      }
    }catch(e){}
  }

  /* ===================== Q2 ⇄ 방향 라벨 보정 ===================== */
  var _lastDir = null;       // { key:'ko|en', label:'한국어 → 영어' } — 직전에 관찰한 듣는 차례
  var _lastCommit = null;    // '한국어 → 영어' — 화면의 입력·결과가 실제로 번역된 방향 (자동 모드)
  var _inDir = false;
  var _dirMo = null, _dirMoTimer = 0, _moEls = [];
  function isAuto(){ try{ return !!window.dialogOn; }catch(e){ return false; } }
  function nameOf(code){
    try{ if(typeof window.langLabel === 'function') return String(window.langLabel(code) || ''); }catch(e){}
    return String(code || '');
  }
  function dirState(){
    var from = 'ko';
    try{ from = String(window.listenLang || 'ko'); }catch(e){ from = 'ko'; }
    var to = '';
    try{ to = (typeof window.dialogOther === 'function') ? String(window.dialogOther(from)) : (from === 'ko' ? 'en' : 'ko'); }
    catch(e2){ to = (from === 'ko' ? 'en' : 'ko'); }
    return { from:from, to:to, fromName:nameOf(from), toName:nameOf(to) };
  }
  function autoPrefix(){ return T_('autoDetect') + ' · '; }
  function stripAutoPrefix(s){
    var t = String(s == null ? '' : s).trim();
    var p = autoPrefix();
    if(t.indexOf(p) === 0) return t.slice(p.length).trim();
    if(t.indexOf('자동 감지 · ') === 0) return t.slice('자동 감지 · '.length).trim();
    return t;
  }
  function parsePair(txt){
    var s = stripAutoPrefix(txt);
    if(!s || s.indexOf('→') < 0) return null;
    if(s.indexOf('번역 중') >= 0) return null;
    var p = s.split('→');
    if(p.length !== 2) return null;
    var a = p[0].replace(/^\s*감지\s*:\s*/, '').trim();
    var b = p[1].trim();
    if(!a || !b) return null;
    return { fromName:a, toName:b };
  }
  function setTextGuarded(el, txt){
    if(!el) return false;
    var want = String(txt == null ? '' : txt);
    if(String(el.textContent || '') === want) return false;
    el.textContent = want;
    return true;
  }
  function v315DirFix(){
    if(_inDir) return false;
    if(!isAuto()){ _lastDir = null; _lastCommit = null; return false; }
    _inDir = true;
    var changed = false;
    try{
      if(_dirMo){ try{ _dirMo.disconnect(); }catch(e0){} }
      var d = dirState();
      if(!d.fromName || !d.toName) return false;
      var cur = d.fromName + ' → ' + d.toName;
      var curKey = d.from + '|' + d.to;
      var tag = byId('detectTag');
      var inp = byId('input');
      var inpTx = inp ? String(inp.value || '').trim() : '';
      var tagTx = tag ? String(tag.textContent || '').trim() : '';

      /* 1) 듣는 차례가 다음 턴으로 넘어갔는데 지난 턴 입력/라벨이 남아 있으면 비우고 새 방향으로 다시 칠한다 */
      if(_lastDir && _lastDir.key !== curKey){
        var prevPair = parsePair(tagTx);
        var prevTxt = prevPair ? (prevPair.fromName + ' → ' + prevPair.toName) : tagTx;
        var stale = inpTx && (prevTxt === _lastDir.label || _lastCommit === _lastDir.label || tagTx === _lastDir.label);
        if(stale){
          if(typeof window.v314ClearStaleTurn === 'function'){
            try{ window.v314ClearStaleTurn(); changed = true; }catch(eC){}
          } else {
            if(inp){ inp.value = ''; }
            try{ if(typeof window.showEmpty === 'function') window.showEmpty((typeof window.uiT === 'function') ? window.uiT('outEmpty') : '번역이 여기에 나와요'); }catch(eE){}
            changed = true;
          }
          _lastCommit = null;
          tagTx = tag ? String(tag.textContent || '').trim() : '';
          /* 지난 턴 라벨이 그대로 남았다면 새 듣는 차례로 다시 칠한다 */
          if(tag && tagTx !== cur && tagTx !== autoPrefix() + cur){
            if(setTextGuarded(tag, cur)) changed = true;
            tagTx = cur;
          }
          inpTx = inp ? String(inp.value || '').trim() : '';
        }
      }
      _lastDir = { key:curKey, label:cur };

      /* 2) 하단 본문 라벨 — 실제 번역 방향이 현재 듣는 차례와 다르면 "자동 감지 · 실제 방향"으로 명확히 구분 */
      if(tag && tagTx !== '번역 중…'){
        var autoTagCur = autoPrefix() + cur;
        var pair = parsePair(tagTx);
        if(pair){
          var pairLabel = pair.fromName + ' → ' + pair.toName;
          if(pairLabel === cur){
            /* v314AutoDirPaint 가 칠한 현재 듣는 차례 표기인지, 실제 번역 방향이 다른데 덮어썼는지 구분 */
            if(_lastCommit && _lastCommit !== cur && inpTx){
              if(setTextGuarded(tag, autoPrefix() + _lastCommit)) changed = true;
            } else {
              _lastCommit = cur;
              if(setTextGuarded(tag, cur)) changed = true;
            }
          } else {
            _lastCommit = pairLabel;
            if(setTextGuarded(tag, autoPrefix() + pairLabel)) changed = true;
          }
        } else if(tagTx === ''){
          if(!inpTx) _lastCommit = null;
        }
        if(!inpTx){
          /* 입력이 비었다 — 지난 턴 결과의 방향 기억도 비운다 */
          if(tagTx === '' || tagTx === cur || tagTx === autoTagCur) _lastCommit = null;
        }
      } else if(!inpTx){
        _lastCommit = null;
      }

      /* 3) 상단·하단 언어 라벨을 현재 듣는 차례에 맞춘다 (값이 다를 때만 쓴다) */
      var s = byId('srcLabel'), t = byId('tgtLabel'), ol = byId('outLang');
      if(s && setTextGuarded(s, d.fromName)) changed = true;
      if(t && setTextGuarded(t, d.toName)) changed = true;
      if(ol && setTextGuarded(ol, d.toName)) changed = true;
      var hint = byId('micLangHint');
      if(hint && String(hint.textContent || '').indexOf(d.fromName) < 0){
        try{ if(typeof window.updateMicLangHint === 'function'){ window.updateMicLangHint(); changed = true; } }catch(eH){}
      }
      return changed;
    }catch(e){ return false; }
    finally{
      _inDir = false;
      try{ v315ObserveDir(); }catch(eR){}
    }
  }
  function v315ObserveDir(){
    if(!_dirMo || !_moEls.length) return;
    for(var i = 0; i < _moEls.length; i++){
      try{ _dirMo.observe(_moEls[i], { childList:true, characterData:true, subtree:true }); }catch(e){}
    }
  }
  function startDirObserver(){
    if(typeof MutationObserver !== 'function' || !doc) return;
    var ids = ['detectTag', 'srcLabel', 'tgtLabel', 'outLang', 'inTurnLang'];
    _moEls = [];
    for(var i = 0; i < ids.length; i++){
      var el = byId(ids[i]);
      if(el) _moEls.push(el);
    }
    if(!_moEls.length) return;
    _dirMo = new MutationObserver(function(){
      if(_dirMoTimer) return;
      _dirMoTimer = setTimeout(function(){
        _dirMoTimer = 0;
        try{ v315DirFix(); }catch(e0){}
      }, DIR_DEBOUNCE_MS);
    });
    v315ObserveDir();
  }

  /* 설정 창이 다시 그려지면 토글 행이 사라질 수 있다 — disconnect + 180ms 디바운스 + 값 비교 가드로 복구 */
  var _setMo = null, _setMoTimer = 0;
  function startSetModalObserver(){
    if(typeof MutationObserver !== 'function' || !doc) return;
    var sm = byId('setModal');
    if(!sm) return;
    _setMo = new MutationObserver(function(){
      if(_setMoTimer) return;
      _setMoTimer = setTimeout(function(){
        _setMoTimer = 0;
        try{ _setMo.disconnect(); }catch(e0){}
        var need = !byId('v315SetRow');
        if(need){
          /* 참조가 옛 노드를 가리키고 있으면 새로 만들 수 있게 비운다 */
          _setRowEl = null; _setHeadEl = null; _setNativeBtn = null; _setDeepgramBtn = null; _setDescEl = null;
          try{ ensureSetRow(); paint(); }catch(e1){}
        }
        try{
          var sm2 = byId('setModal');
          if(sm2 && _setMo) _setMo.observe(sm2, { childList:true, subtree:true });
        }catch(e2){}
      }, 180);
    });
    try{ _setMo.observe(sm, { childList:true, subtree:true }); }catch(e){}
  }

  /* ===================== 초기 연결 ===================== */
  function v315Init(){
    try{ ensureStyle(); }catch(e1){}
    try{ ensureChip(); }catch(e2){}
    try{ ensureSetRow(); }catch(e3){}
    try{ syncNative(getEngine()); }catch(e4){}
    try{ paint(); }catch(e5){}
    try{ startDirObserver(); }catch(e6){}
    try{ startSetModalObserver(); }catch(e7){}
    try{
      window.setInterval(function(){
        try{ if(typeof window.v313Hidden === 'function' && window.v313Hidden('v315SttPoll')) return; }catch(eH){}
        if(isAuto()){ try{ v315DirFix(); }catch(eF){} }
      }, POLL_MS);
    }catch(e8){}
    try{
      if(doc && doc.addEventListener){
        doc.addEventListener('visibilitychange', function(){
          try{
            if(doc.hidden) return;
            ensureChip(); ensureSetRow(); paint(); syncNative(getEngine());
            if(isAuto()) v315DirFix();
          }catch(eV){}
        });
      }
    }catch(e9){}
    try{ setTimeout(function(){ try{ ensureChip(); ensureSetRow(); paint(); }catch(eA){} }, 1200); }catch(eB){}
  }

  try{
    window.v315 = {
      version: 315,
      getEngine: getEngine,
      setEngine: setEngine,
      toggle: toggleEngine,
      syncNative: syncNative,
      dirFix: v315DirFix,
      dirState: dirState,
      paint: paint,
      ensureChip: ensureChip,
      ensureSetRow: ensureSetRow,
      T: T_
    };
  }catch(eW){}

  v315Init();
})();
