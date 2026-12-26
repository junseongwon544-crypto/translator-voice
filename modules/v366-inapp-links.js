/* =====================================================================
   v366 ✈️ #38 항공권 예약·제휴 링크 → 인앱 브라우저 통일 — modules/v366-inapp-links.js
     · 🔥 뚝 떨어진 항공권 「예약 페이지 열기 →」 등 window.jb215.openUrl / v215OpenUrl 로
       열던 http(s) 링크가 외부 Chrome(Custom Tab)으로 새던 문제 → 앱 안 브라우저
       (MainActivity.showAppBrowser · ComponentDialog · 자동 번역 ON)로 먼저 연다.
     · 스킴 대소문자·스킴 없는 주소(www.…)를 정리하고, 지도·Play 스토어만 예전처럼 외부로 보낸다.
     · v310 커뮤니티 제휴 특가 행(a.v310dRow[data-v310-deal], target=_blank)도 인앱 브라우저로 가로챈다.
     · 외부 앱·결제는 인앱 브라우저 화면의 ↗ 버튼으로 (페이지 안 비-http 스킴은 앱이 기기 앱으로 넘김).
     · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 368;
  var MAP_PLAY = /^https?:\/\/(play\.google\.com|maps\.google\.com|www\.google\.com\/maps|google\.com\/maps|maps\.app\.goo\.gl)/i;

  function norm(u){
    var s = String(u == null ? '' : u).trim();
    if(!s) return '';
    if(/^\/\//.test(s)) s = 'https:' + s;
    /* 스킴 대소문자 → 소문자 (Android 다리는 소문자 http(s) 만 인앱 브라우저로 받는다) */
    s = s.replace(/^([A-Za-z][A-Za-z0-9+.-]*):/, function(m, sc){ return sc.toLowerCase() + ':'; });
    if(!/^[a-z][a-z0-9+.-]*:/i.test(s) && /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+(?:[\/?#].*)?$/i.test(s)) s = 'https://' + s;
    return s;
  }
  function langCode(){
    try{
      var c = String((typeof window.uiLang === 'string' && window.uiLang) || localStorage.getItem('ui_lang_v1') || 'ko').toLowerCase();
      if(c.indexOf('zh') === 0) return 'zh-CN';
      if(c === 'ko' || c === 'en' || c === 'ja' || c === 'th' || c === 'vi' || c === 'es') return c;
      return 'ko';
    }catch(e){ return 'ko'; }
  }
  function tryInApp(s, title){
    if(!/^https?:\/\//.test(s)) return false;
    if(MAP_PLAY.test(s)) return false;
    var t = String(title || '');
    try{ var br = window.AndroidBridge || null; if(br && typeof br.openInAppBrowserLang === 'function'){ if(br.openInAppBrowserLang(s, t, langCode())) return true; } }catch(e0){}
    try{ var n = window.AndroidNative; if(n && typeof n.openInAppBrowser === 'function'){ if(n.openInAppBrowser(s, t)) return true; } }catch(e1){}
    try{ var br2 = window.AndroidBridge || null; if(br2 && typeof br2.openInAppBrowser === 'function'){ if(br2.openInAppBrowser(s, t)) return true; } }catch(e2){}
    return false;
  }
  function openInApp(u, title){
    var s = norm(u); if(!s) return false;
    /* 쇼핑 제휴 변환 훅은 그대로 거친다 (기본은 원본 유지) */
    try{ if(typeof window.v267AffUrl === 'function') s = window.v267AffUrl(s, { source:'open_url', title:String(title || ''), shopping:true }); }catch(eA){}
    if(tryInApp(s, title)) return true;
    try{ if(typeof window.__v366Orig215 === 'function') return !!window.__v366Orig215(u); }catch(eB){}
    try{ if(window.jb215 && window.jb215.__origOpenUrl) return !!window.jb215.__origOpenUrl(u); }catch(eB2){}
    try{ if(window.open){ window.open(s, '_blank'); return true; } }catch(eC){}
    try{ location.href = s; return true; }catch(eD){}
    return false;
  }
  function install(){
    try{
      var j = window.jb215;
      if(j && typeof j.openUrl === 'function' && !j.openUrl.__v366){
        var orig = j.openUrl;
        j.__origOpenUrl = orig;
        var w = function(u, opts){ try{ if(openInApp(u, opts && opts.title)) return true; }catch(e){} return orig.apply(this, arguments); };
        w.__v366 = true;
        j.openUrl = w;
      }
    }catch(e0){}
    try{
      if(typeof window.v215OpenUrl === 'function' && !window.v215OpenUrl.__v366){
        var o2 = window.v215OpenUrl;
        window.__v366Orig215 = o2;
        var w2 = function(u){ try{ if(openInApp(u)) return true; }catch(e){} return o2.apply(this, arguments); };
        w2.__v366 = true;
        window.v215OpenUrl = w2;
      }
    }catch(e1){}
  }
  function wireDealAnchors(){
    if(window.__v366DealAnchor) return; window.__v366DealAnchor = true;
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        var a = tg.closest('a.v310dRow[data-v310-deal], a[data-v366-inapp]');
        if(!a) return;
        var href = a.getAttribute('href') || '';
        if(!href || !/^https?:\/\//i.test(href)) return;
        if(openInApp(href, a.getAttribute('data-title') || '')){
          ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation();
        }
      }catch(e){}
    }, true);
  }
  install();
  try{ if(typeof document !== 'undefined') wireDealAnchors(); }catch(e){}
  try{
    setTimeout(function(){ try{ install(); wireDealAnchors(); }catch(e){} }, 600);
    setTimeout(function(){ try{ install(); }catch(e){} }, 1800);
    setInterval(function(){ try{ install(); }catch(e){} }, 1500);
  }catch(e2){}
  try{ window.jb366Links = { version: VERSION, openInApp: openInApp, tryInApp: tryInApp, normalize: norm }; }catch(eW){}
})();
