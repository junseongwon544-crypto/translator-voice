/* =====================================================================
   v366 🛒 C. AI 쇼핑 · AI 렌즈 — 아마존 제휴 링크(Associates tag junbee20-20) + 몰 브랜드 배지
     · window.jb366MallBadge(name) : AI 쇼핑 카드 몰 링크 버튼 전부에 작은 브랜드 배지(18px 인라인 SVG)
       아마존 'a' + 미소 화살표(#FF9900·검정) · 네이버 초록 N · 쿠팡 레드 C · Google G · 楽天 R · JD · Lazada · Shopee · MercadoLibre
     · AI 렌즈(사진으로 같은 상품 찾기) 결과 카드: #v217LensBtn 옆에 「아마존에서 찾기」 버튼(제휴 태그)
       — 같은 v217MallLinks 결과의 아마존 링크, data-v217-act="url" (기존 클릭 경로 그대로)
     · index.html 쪽: JB_AFF_CONFIG.enabled=true · amazon.tag='junbee20-20' · v267AffIsAmazon · V217_MALLS.ko 아마존
     · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || (window.uiLang) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    findAmazon:{ko:'아마존에서 찾기', en:'Find on Amazon', ja:'Amazonで探す', zh:'在亚马逊上找', th:'ค้นหาใน Amazon', vi:'Tìm trên Amazon', es:'Buscar en Amazon', ru:'Найти на Амазоне'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

  /* ---------- 몰 브랜드 배지(18px 인라인 SVG) ---------- */
  function badgeHtml(letter, bg, fg, fs, extra){
    var size = fs || 11.5;
    return '<svg class="v366mb' + (extra ? ' ' + extra : '') + '" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" focusable="false">' +
      '<rect x="1" y="1" width="18" height="18" rx="5" fill="' + bg + '"/>' +
      '<text x="10" y="' + (10 + size * 0.36).toFixed(1) + '" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="' + size + '" font-weight="900" fill="' + fg + '">' + letter + '</text></svg>';
  }
  function amazonBadge(){
    /* 아마존 'a' + 미소 화살표 — 오렌지 #FF9900 · 검정(currentColor) */
    return '<svg class="v366mb v366mb-amz" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" focusable="false">' +
      '<text x="2.4" y="12.3" font-family="Arial,Helvetica,sans-serif" font-size="12.5" font-weight="900" fill="currentColor">a</text>' +
      '<path d="M2.6 13.9c4 3 9.9 3.1 14.9.5" fill="none" stroke="#FF9900" stroke-width="2.1" stroke-linecap="round"/>' +
      '<path d="M18.7 13.3l.2 2.7-2.7-.8z" fill="#FF9900"/></svg>';
  }
  function mallKind(name){
    var n = String(name || '').toLowerCase();
    if(n.indexOf('amazon') >= 0 || n.indexOf('아마존') >= 0) return 'amazon';
    if(n.indexOf('네이버') >= 0 || n.indexOf('naver') >= 0) return 'naver';
    if(n.indexOf('쿠팡') >= 0 || n.indexOf('coupang') >= 0) return 'coupang';
    if(n.indexOf('google') >= 0 || n.indexOf('구글') >= 0) return 'google';
    if(n.indexOf('楽天') >= 0 || n.indexOf('rakuten') >= 0) return 'rakuten';
    if(n.indexOf('jd') >= 0 || n.indexOf('京东') >= 0) return 'jd';
    if(n.indexOf('lazada') >= 0) return 'lazada';
    if(n.indexOf('shopee') >= 0) return 'shopee';
    if(n.indexOf('mercado') >= 0) return 'mercadolibre';
    return 'generic';
  }
  function mallBadge(name){
    var k = mallKind(name);
    if(k === 'amazon') return amazonBadge();
    if(k === 'naver') return badgeHtml('N', '#03C75A', '#fff', 12, 'v366mb-naver');
    if(k === 'coupang') return badgeHtml('C', '#E52529', '#fff', 12, 'v366mb-coupang');
    if(k === 'google') return badgeHtml('G', '#4285F4', '#fff', 12, 'v366mb-google');
    if(k === 'rakuten') return badgeHtml('R', '#BF0000', '#fff', 12, 'v366mb-rakuten');
    if(k === 'jd') return badgeHtml('JD', '#E1251B', '#fff', 9, 'v366mb-jd');
    if(k === 'lazada') return badgeHtml('L', '#F57224', '#fff', 12, 'v366mb-lazada');
    if(k === 'shopee') return badgeHtml('S', '#EE4D2D', '#fff', 12, 'v366mb-shopee');
    if(k === 'mercadolibre') return badgeHtml('M', '#FFE600', '#2D3277', 12, 'v366mb-meli');
    var ch = String(name || '?').trim().charAt(0) || '?';
    return badgeHtml(esc(ch), '#64748B', '#fff', 11, 'v366mb-generic');
  }

  /* ---------- 아마존 링크 만들기(제휴 태그) ---------- */
  function amazonTag(){ try{ var C = window.JB_AFF_CONFIG; if(C && C.amazon && C.amazon.tag) return String(C.amazon.tag); }catch(e){} return 'junbee20-20'; }
  function amazonUrlFor(q, links){
    var query = String(q == null ? '' : q).trim();
    if(!query) return '';
    /* 같은 v217MallLinks 결과의 아마존 항목(이미 v267AffUrl 로 태그된 링크)을 우선 사용 */
    try{
      for(var i = 0; i < (links || []).length; i++){
        var lk = links[i] || {};
        if(mallKind(lk.name) === 'amazon' && lk.url) return String(lk.url);
      }
    }catch(e0){}
    var base = 'https://www.amazon.com/s?k=' + encodeURIComponent(query);
    try{ if(typeof window.v267AffUrl === 'function') return String(window.v267AffUrl(base, { source:'live_lens', q:query, shopping:true }) || base); }catch(e1){}
    try{ if(typeof window.v267AffAddTag === 'function') return String(window.v267AffAddTag(base, amazonTag())); }catch(e2){}
    return base;
  }

  /* ---------- AI 렌즈 결과 카드: 「아마존에서 찾기」 버튼 ---------- */
  function injectCss(){
    try{
      if(el('v366AffCss')) return;
      var st = document.createElement('style'); st.id = 'v366AffCss';
      st.textContent =
        '.v366mb{flex:none;display:inline-block;width:18px;height:18px;vertical-align:-4px;margin-right:5px}' +
        '.v217mall,.v217lens{display:inline-flex;align-items:center;gap:0}' +
        '.v217mall .v366mb,.v366amzfind .v366mb{flex:none;margin-right:5px}' +
        '.v366amzfind{display:flex;align-items:center;width:100%;min-height:40px;margin:6px 0 0;padding:0 12px;box-sizing:border-box;border-radius:12px;border:1.5px solid #FF9900;background:rgba(255,153,0,.14);color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;text-align:left}' +
        '.v366amzfind:active{transform:scale(.98)}' +
        'html[data-theme="dark"] .v366amzfind{background:rgba(255,153,0,.2);color:#fde68a}' +
        '#v366AmzFindRow{margin:0}' +
        '.v352qico{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function cardQuery(res, st){
    try{
      var prodEl = res.querySelector('.v217prod');
      var q = prodEl ? String(prodEl.textContent || '').trim() : '';
      if(st && st.data && st.data.query) q = String(st.data.query).trim() || q;
      if(!q && st && st.data && st.data.product) q = String(st.data.product).trim();
      return q;
    }catch(e){ return ''; }
  }
  function ensureLensAmazon(){
    try{
      /* v375: 주황 「아마존에서 찾기」 중복 버튼 제거 — 「현지 최저가 검색」의 아마존 1개만 남긴다 (v375-fixes.js 가 플래그 설정) */
      if(typeof window !== 'undefined' && window.__jb375HideLensAmz){ var oldAz = el('v366LensAmazonBtn'); if(oldAz && oldAz.parentNode) oldAz.parentNode.removeChild(oldAz); return; }
      var live = el('liveFullModal'); if(!live || live.hidden) return;
      var card = el('v217LiveCard'); if(!card || card.hidden) return;
      var res = card.querySelector('.v217res'); if(!res) return;
      var lens = res.querySelector('#v217LensBtn');
      var st = null;
      try{ st = (window.jb217 && window.jb217.live && typeof window.jb217.live.state === 'function') ? window.jb217.live.state() : null; }catch(eS){}
      var isShop = false;
      try{ isShop = (st && st.mode === 'shop') || !!lens || !!card.querySelector('#v217Links'); }catch(eS0){}
      if(!isShop) return;
      var q = cardQuery(res, st);
      if(!q) return;
      var links = [];
      try{ if(window.jb217 && typeof window.jb217.mallLinks === 'function') links = window.jb217.mallLinks(q) || []; }catch(eL){}
      var url = amazonUrlFor(q, links);
      if(!url) return;
      var btn = el('v366LensAmazonBtn');
      if(btn && !res.contains(btn)){ try{ btn.parentNode.removeChild(btn); }catch(eR){} btn = null; }
      if(!btn){
        btn = document.createElement('button');
        btn.type = 'button'; btn.id = 'v366LensAmazonBtn'; btn.className = 'v366amzfind';
        btn.setAttribute('data-v217-act', 'url');
        btn.innerHTML = amazonBadge() + '<span>' + esc(t('findAmazon')) + '</span><span style="margin-left:auto;font-size:11px">↗</span>';
        /* 렌즈 버튼 바로 아래(같은 결과 카드) — 없으면 링크 묶음/카드 끝 */
        var anchor = lens || res.querySelector('#v217Links');
        if(anchor && anchor.parentNode) anchor.parentNode.insertBefore(btn, anchor.nextSibling);
        else res.appendChild(btn);
      }
      if(btn.getAttribute('data-v217-url') !== url) btn.setAttribute('data-v217-url', url);
      var txtSpan = btn.querySelector('span');
      if(txtSpan && txtSpan.textContent !== t('findAmazon')) txtSpan.textContent = t('findAmazon');
      try{ btn.setAttribute('aria-label', t('findAmazon')); btn.title = t('findAmazon'); }catch(eA){}
    }catch(e){}
  }
  function hookPaint(){
    try{
      var j = window.jb217;
      if(j && typeof j.liveCardPaint === 'function' && !j.liveCardPaint.__v366aff){
        var orig = j.liveCardPaint;
        var w = function(){ var r = orig.apply(this, arguments); try{ setTimeout(ensureLensAmazon, 30); }catch(e){} return r; };
        w.__v366aff = true; j.liveCardPaint = w;
        try{ if(j.live) j.live.paint = w; }catch(eP){}
      }
      if(window.jb311 && typeof window.jb311.shopPolishCard === 'function' && !window.jb311.shopPolishCard.__v366aff){ /* 선택 */ }
    }catch(e){}
  }
  /* v311ShopBuildLinksEl 이 만든 버튼에도 배지가 있게 보정( v311 이 직접 badge 를 넣으므로 여기선 안전망 ) */
  function ensureLinkBadges(){
    try{
      var nodes = document.querySelectorAll('#v217LiveCard .v217mall');
      for(var i = 0; i < nodes.length; i++){
        var b = nodes[i];
        if(b.querySelector('.v366mb')) continue;
        var nm = '';
        var spans = b.querySelectorAll('span');
        for(var k = spans.length - 1; k >= 0; k--){ var tx = String(spans[k].textContent || '').trim(); if(tx && tx !== '↗'){ nm = tx; break; } }
        if(!nm) continue;
        var s1 = spans[0];
        if(s1){ s1.textContent = nm; if(s1.insertAdjacentHTML) try{ s1.insertAdjacentHTML('afterbegin', mallBadge(nm)); }catch(eI){} }
      }
    }catch(e){}
  }
  function tick(){
    try{ hookPaint(); }catch(e0){}
    try{ ensureLinkBadges(); }catch(e1){}
    try{ ensureLensAmazon(); }catch(e2){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ hookPaint(); }catch(e1){}
    try{ setTimeout(tick, 500); }catch(e2){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Aff')) return; }catch(eP){} tick(); }, 600); }catch(e3){}
    try{ document.addEventListener('change', function(ev){ try{ if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(tick, 400); }catch(e){} }, true); }catch(e4){}
  }
  try{ if(typeof window !== 'undefined') window.jb366Aff = { version: VERSION, T: T, mallBadge: mallBadge, amazonBadge: amazonBadge, mallKind: mallKind, amazonUrlFor: amazonUrlFor, ensureLensAmazon: ensureLensAmazon, t: t }; }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
