/* =====================================================================
   v333 🆓 무료 0원 번역기(FreeTransActivity) 진입 · JS 타이머 안전망 보조 · 스크롤 잠금 보강
     ① JS 타이머 2500ms 비상 안전망 — 평소엔 Deepgram 이 1.0초에 문장 끝을 잡는다.
        자동 대화에서 JS(dialogSilenceMs)가 네이티브 setSilenceMs 로 2500 을 넘기면
        네이티브 Deepgram endpointing 이 2.5초로 같이 늘어나므로, 그 값(>=2500)만 1000ms 로 넘긴다.
        (수동 700 · 켜놓기 1600 · 누르고 말하기 HOLD 8000 등 다른 값은 그대로 통과)
     ② 설정 시트(#setModal)·핸즈프리 설정 카드(#v221EarCard) 뒤 배경 스크롤 뚫림 수정
        · html.jbBgLock 스크롤 허용 목록에 #v221EarCard 추가(내부 스크롤 유지)
        · #setModal 열림 즉시 jbBgLock 적용 + 카드 내부만 스크롤(overscroll-behavior:contain)
     ③ 진입 버튼
        · free 등급: 번역기 입력칸 「누르고 말하기」 아래 슬림 버튼(#v333FreeTransBtn)
        · PRO/PREMIUM·전 등급: ⚙️ 설정 맨 위 버튼(#v333FreeSetBtn)
        · 둘 다 AndroidBridge.openFreeTrans() (신 APK) 로 독립 FreeTransActivity 를 연다
   ===================================================================== */
(function(){
  'use strict';
  var V333_NATIVE_MS = 1000;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V333_T = {
    freeBtn: {
      ko: '🆓 0원 무료 번역기 · 내장 STT로 눌러 말하기',
      en: '🆓 Free translator · tap to talk with built-in STT',
      ja: '🆓 0円無料翻訳機 · 内蔵STTでタップして話す',
      zh: '🆓 0元免费翻译器 · 内置STT点按说话',
      th: '🆓 แปลฟรี 0 บาท · แตะพูดด้วย STT ในเครื่อง',
      vi: '🆓 Dịch miễn phí 0 đồng · nhấn để nói bằng STT có sẵn',
      es: '🆓 Traductor gratis · toca para hablar con el STT del teléfono', ru:'🆓 Бесплатный переводчик · нажмите, чтобы поговорить со встроенным STT'
    },
    setBtn: {
      ko: '🆓 0원 무료 번역기 (내장 STT · 눌러 말하기)',
      en: '🆓 Free 0-won translator (built-in STT · tap to talk)',
      ja: '🆓 0円無料翻訳機（内蔵STT · タップして話す）',
      zh: '🆓 0元免费翻译器（内置STT · 点按说话）',
      th: '🆓 แปลฟรี 0 บาท (STT ในเครื่อง · แตะพูด)',
      vi: '🆓 Dịch miễn phí 0 đồng (STT có sẵn · nhấn để nói)',
      es: '🆓 Traductor gratis de 0 wones (STT del teléfono · toca para hablar)', ru:'🆓 Бесплатный переводчик с 0 выигрышами (встроенный STT · нажмите, чтобы поговорить)'
    },
    needApp: {
      ko: '앱(APK)에서 열려요',
      en: 'Open in the June bee app',
      ja: 'June bee アプリで開きます',
      zh: '请在 June bee 应用中打开',
      th: 'เปิดในแอป June bee',
      vi: 'Mở trong ứng dụng June bee',
      es: 'Abre en la app June bee', ru:'Открыть в приложении June Bee'
    }
  };
  var lockedByMe = false;

  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel, root){ try{ return (root || document).querySelector(sel); }catch(e){ return null; } }
  function uiLang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function T(key){
    var e = V333_T[key] || {};
    return e[uiLang()] || e.ko || e.en || '';
  }
  function tier(){
    try{ if(typeof window.jbGetTier === 'function') return String(window.jbGetTier() || 'free'); }catch(e){}
    return 'free';
  }
  function hasBridge(){
    try{
      var b = window.AndroidBridge, n = window.AndroidNative;
      if(b && typeof b.openFreeTrans === 'function') return true;
      if(n && n.ok && typeof n.openFreeTrans === 'function') return true;
    }catch(e){}
    return false;
  }
  function openFree(){
    try{
      var b = window.AndroidBridge;
      if(b && typeof b.openFreeTrans === 'function'){ b.openFreeTrans(); return true; }
      var n = window.AndroidNative;
      if(n && n.ok && typeof n.openFreeTrans === 'function'){ n.openFreeTrans(); return true; }
    }catch(e){}
    try{
      var msg = T('needApp');
      if(typeof window.v215Toast === 'function') window.v215Toast(msg);
      else if(typeof toast === 'function') toast(msg);
    }catch(e2){}
    return false;
  }

  /* ---------- ① 네이티브 setSilenceMs 안전망 분리 (2500 → 1000) ---------- */
  function wrapSilence(){
    try{
      var n = window.AndroidNative;
      if(!n || typeof n.setSilenceMs !== 'function' || n.__v333SilenceWrap) return false;
      var orig = n.setSilenceMs;
      n.setSilenceMs = function(ms){
        var v = parseInt(ms, 10);
        if(!isFinite(v)) v = 700;
        if(v === 2500) v = V333_NATIVE_MS;   /* JS 비상 안전망 2500 → Deepgram 평소 1.0초 (HOLD 8000 등 다른 값은 그대로) */
        try{ return orig.call(n, v); }catch(e){}
      };
      n.__v333SilenceWrap = true;
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ② 스크롤 잠금 보강 (#setModal 즉시 잠금 · #v221EarCard 허용) ---------- */
  function lockNow(on){
    try{
      var h = document.documentElement, b = document.body;
      if(h && h.classList){ if(on) h.classList.add('jbBgLock'); else h.classList.remove('jbBgLock'); }
      if(b && b.classList){ if(on) b.classList.add('jbBgLock'); else b.classList.remove('jbBgLock'); }
      return true;
    }catch(e){ return false; }
  }
  function anyOverlayOpen(){
    try{
      if(qs('.promodal:not([hidden])') || qs('.p168modal:not([hidden])')) return true;
    }catch(e){}
    return false;
  }
  function syncScrollLock(){
    try{
      var sm = el('setModal');
      var open = !!(sm && !sm.hidden);
      if(open){
        var h = document.documentElement;
        if(!(h && h.classList && h.classList.contains('jbBgLock'))){
          if(lockNow(true)) lockedByMe = true;
        }
        return true;
      }
      if(lockedByMe){
        if(!anyOverlayOpen()){ lockNow(false); lockedByMe = false; }
        else lockedByMe = false;
      }
    }catch(e){}
    return false;
  }

  /* ---------- ③ 진입 버튼 ---------- */
  function injectCss(){
    try{
      if(el('v333Style')) return true;
      var st = document.createElement('style'); st.id = 'v333Style';
      st.textContent =
        /* ② #v221EarCard 스크롤 허용 목록 추가 (뒤 번역기 화면은 고정 · 카드 내부만 스크롤) */
        'html.jbBgLock #v221EarCard,body.jbBgLock #v221EarCard{touch-action:pan-y !important;overscroll-behavior:contain !important;overscroll-behavior-x:none !important;overflow-x:hidden !important;-webkit-overflow-scrolling:touch !important;overflow-y:auto !important}' +
        /* ② #setModal 열림 — 배경 고정 · 설정 카드 내부만 세로 스크롤 */
        'html.jbBgLock #setModal,body.jbBgLock #setModal{touch-action:none !important;overscroll-behavior:contain !important}' +
        'html.jbBgLock #setModal .procard,body.jbBgLock #setModal .procard{touch-action:pan-y !important;overscroll-behavior:contain !important;overscroll-behavior-x:none !important;overflow-x:hidden !important;-webkit-overflow-scrolling:touch;overflow-y:auto !important}' +
        /* ③ free 메인 버튼 · 설정 진입 버튼 */
        '#v333FreeTransBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;box-sizing:border-box;margin:8px 0 0;padding:9px 12px;min-height:40px;border-radius:13px;border:1.5px dashed var(--accent);background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.25;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v333FreeTransBtn[hidden]{display:none !important}' +
        '#v333FreeSetBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;box-sizing:border-box;margin:0 0 10px;padding:11px 12px;min-height:44px;border-radius:13px;border:1.5px solid var(--accent);background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:13.5px;font-weight:900;line-height:1.25;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '@media (max-width:360px){#v333FreeTransBtn{font-size:11.5px;padding:8px 10px}}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }
  function ensureFreeBtn(){
    try{
      var b = el('v333FreeTransBtn');
      if(!b){
        var row = qs('.microw'); if(!row || !row.parentNode) return false;
        b = document.createElement('button');
        b.type = 'button'; b.id = 'v333FreeTransBtn';
        b.addEventListener('click', function(){ openFree(); });
        row.parentNode.insertBefore(b, row.nextSibling);
      }
      var show = (tier() === 'free') && hasBridge();
      b.hidden = !show;
      var tx = T('freeBtn');
      if(b.textContent !== tx) b.textContent = tx;
      return true;
    }catch(e){ return false; }
  }
  function ensureSetBtn(){
    try{
      var card = qs('#setModal .procard'); if(!card) return false;
      var b = el('v333FreeSetBtn');
      if(!b){
        b = document.createElement('button');
        b.type = 'button'; b.id = 'v333FreeSetBtn';
        b.addEventListener('click', function(){ openFree(); });
        var anchor = el('v273ThemeBox');
        if(anchor && anchor.parentNode === card) card.insertBefore(b, anchor);
        else card.insertBefore(b, card.firstChild);
      }
      var show = hasBridge();
      /* v340 ⚡ 값이 그대로면 DOM 을 다시 쓰지 않는다 */
      if(!!b.hidden !== !show) b.hidden = !show;
      var disp = show ? 'flex' : 'none';
      if(b.style && b.style.display !== disp) b.style.display = disp;
      var tx = T('setBtn');
      if(b.textContent !== tx) b.textContent = tx;
      return true;
    }catch(e){ return false; }
  }

  function tick(){
    if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v333Tick')) return;
    try{ wrapSilence(); }catch(e0){}
    try{ syncScrollLock(); }catch(e1){}
    try{ ensureFreeBtn(); }catch(e2){}
    try{ ensureSetBtn(); }catch(e3){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    tick();
    try{ setInterval(tick, 1200); }catch(e1){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb333 = { version: 333, nativeSilenceMs: V333_NATIVE_MS, openFree: openFree, wrapSilence: wrapSilence,
        syncScrollLock: syncScrollLock, ensureFreeBtn: ensureFreeBtn, ensureSetBtn: ensureSetBtn, tick: tick };
      window.jb333OpenFreeTrans = openFree;
      try{
        var N = window.AndroidNative;
        if(N && N.ok && typeof N.openFreeTrans !== 'function'){
          N.openFreeTrans = function(){
            try{ var b = window.AndroidBridge; if(b && typeof b.openFreeTrans === 'function') return !!b.openFreeTrans(); }catch(e){}
            return false;
          };
        }
      }catch(eN){}
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
