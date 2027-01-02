/* =====================================================================
   v354 ⚡ 빠른 번역 — 번역기 본 화면 마이크 바로 아래 슬림 버튼 (7개 국어)
     · 원준성 님 확정: ⚙️ 설정 맨 위에 숨어 있던 🆓 0원 무료 번역기(#v333FreeSetBtn)를
       번역기 본 화면의 입력칸/마이크(#.microw) 바로 아래로 꺼내고 이름을 「⚡ 빠른 번역」으로 통일.
     · 무료·PRO·프리미엄 모두 같은 버튼 하나로 한 번에 연다 (v333 의 free 전용 메인 버튼 ·
       설정 버튼은 숨김 — 기능은 그대로).
     · 누르면 기존과 똑같이 AndroidBridge.openFreeTrans() → FreeTransActivity.
       브라우저(웹)처럼 앱 다리가 없으면 「앱(APK)에서 열려요」 안내 토스트.
     · 라벨 7개 국어: ⚡ 빠른 번역 / ⚡ Quick Translate / ⚡ クイック翻訳 / ⚡ 快速翻译 /
       ⚡ แปลด่วน / ⚡ Dịch nhanh / ⚡ Traducción rápida
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V354Q_T = {
    label:{ko:'⚡ 빠른 번역기', en:'⚡ Quick Translate', ja:'⚡ クイック翻訳', zh:'⚡ 快速翻译', th:'⚡ แปลด่วน', vi:'⚡ Dịch nhanh', es:'⚡ Traducción rápida', ru:'⚡ Быстрый перевод'},
    needApp:{ko:'앱(APK)에서 열려요', en:'Open in the June bee app', ja:'June bee アプリで開きます', zh:'请在 June bee 应用中打开', th:'เปิดในแอป June bee', vi:'Mở trong ứng dụng June bee', es:'Abre en la app June bee', ru:'Открыть в приложении June Bee'}
  };
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel){ try{ return document.querySelector(sel); }catch(e){ return null; } }
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function T(k){
    var row = V354Q_T[k] || {};
    return String(row[lang()] || row.en || row.ko || '');
  }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  function openFree(){
    try{
      if(window.jb333 && typeof window.jb333.openFree === 'function') return !!window.jb333.openFree();
    }catch(e0){}
    try{
      var b = window.AndroidBridge;
      if(b && typeof b.openFreeTrans === 'function'){ b.openFreeTrans(); return true; }
      var n = window.AndroidNative;
      if(n && n.ok && typeof n.openFreeTrans === 'function'){ n.openFreeTrans(); return true; }
    }catch(e1){}
    toast(T('needApp'));
    return false;
  }
  function injectCss(){
    try{
      if(el('v354QuickCss')) return;
      var st = document.createElement('style'); st.id = 'v354QuickCss';
      st.textContent =
        /* 옛 버튼 숨김 — 번역기 본 화면 「⚡ 빠른 번역」 하나로 통일 (v333 기능·동작은 그대로 살아 있음) */
        '#v333FreeTransBtn,#v333FreeSetBtn{display:none !important}' +
        '#v354QuickTransBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;box-sizing:border-box;margin:6px 0 2px;padding:8px 12px;min-height:40px;border-radius:13px;border:1.5px solid var(--accent);background:linear-gradient(180deg,var(--soft),var(--card));color:var(--accent-ink);font-family:inherit;font-size:13px;font-weight:900;line-height:1.2;letter-spacing:-.01em;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation}' +
        '#v354QuickTransBtn:active{filter:brightness(.96)}' +
        '#v354QuickTransBtn[hidden]{display:none !important}' +
        '@media (max-width:360px){#v354QuickTransBtn{font-size:12px;padding:7px 10px;min-height:38px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function ensureBtn(){
    try{
      var row = qs('.microw'); if(!row || !row.parentNode) return false;
      var b = el('v354QuickTransBtn');
      if(!b){
        b = document.createElement('button');
        b.type = 'button'; b.id = 'v354QuickTransBtn'; b.className = 'v354QuickTransBtn';
        b.setAttribute('data-v354-quick', '1');
        b.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openFree(); });
        row.parentNode.insertBefore(b, row.nextSibling);
      }
      var show = true;
      if(b.hidden !== !show) b.hidden = !show;
      var tx = T('label');
      if(b.textContent !== tx) b.textContent = tx;
      return true;
    }catch(e){ return false; }
  }
  function tick(){
    try{ if(document.hidden) return; }catch(eH354){}   /* v418 ⑥ 유휴 가드 */
    try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v354Quick')) return; }catch(e0){}
    try{ ensureBtn(); }catch(e1){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureBtn(); }catch(e1){}
    try{ setInterval(tick, 700); }catch(e2){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb354Quick = { version: 373, T: V354Q_T, t: T, ensureBtn: ensureBtn, openFree: openFree, tick: tick };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
