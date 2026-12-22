/* =====================================================================
   v331 🧭 AI 연결 화면 정리(#8) · 번역기 상단 헤더 로고 2줄(#9) — CSS 보조
   · #8 동작은 modules/v238-v279.js 의 ai238Paint(#v286KeySecGet/Paste 숨김 · #aiKeyMine 배너 1개)와
     index.html 의 aiSyncAutoStatus(#aiConnStatus 중복 숨김)가 맡는다
   · #9: .brandline .jblogo 를 2줄 격자로 — 왼쪽 🐝 마크 · 오른쪽 위 June bee / 아래 작은 TRAVEL VOICE(.jbtag)
     · v310 의 .jbword::after "VOICE" 는 헤더 로고 안에서 끈다 (아래 줄 TRAVEL VOICE 와 겹치지 않게)
     · index.html 크기 한도(4,290,000B) 여유가 적어 CSS 는 이 모듈에 모은다 (v329-menu-cleanup.js 와 같은 방식)
   ===================================================================== */
(function(){
  'use strict';
  function v331El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v331InjectCss(){
    try{
      if(v331El('v331Style')) return true;
      var st = document.createElement('style'); st.id = 'v331Style';
      st.textContent =
        /* #9 2줄 로고 — 🐝 마크(두 줄 높이 가운데) · 위 June bee · 아래 TRAVEL VOICE 태그 */
        '.brandline .jblogo{display:grid!important;grid-template-columns:auto auto;grid-template-areas:"mark word" "mark tag";align-items:center;gap:1px 8px!important;flex:0 0 auto;min-width:0}' +
        '.brandline .jblogo > .jbmark{grid-area:mark}' +
        '.brandline .jblogo > .jbword{grid-area:word;align-self:end}' +
        '.brandline .jblogo > .jbword::after{content:none!important}' +
        '.brandline .jblogo > .jbtag{grid-area:tag;display:inline-flex!important;align-items:center;justify-self:start;align-self:start;padding:1px 5px!important;font-size:7.5px!important;line-height:1.25!important;letter-spacing:.7px!important;text-transform:uppercase;border-radius:999px}' +
        '@media (max-width:430px){.brandline .jblogo{gap:1px 6px!important}.brandline .jblogo > .jbtag{padding:1px 4px!important;font-size:7px!important;letter-spacing:.5px!important}}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }
  window.v331Ui = { injectCss: v331InjectCss };
  try{ v331InjectCss(); }catch(e0){}
  try{ if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', v331InjectCss); }catch(e1){}
})();
