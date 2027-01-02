/* =====================================================================
   v354 🗣️ 자유게시판 — 내 글 🗑️ 삭제 버튼(목록 카드 + 상세 화면 위쪽) + 내 기기 ID 백업
     ① 원인: 앱 업데이트(재설치) 때 WebView localStorage 가 비워지면 jb276_comm_uid_v1 까지
        사라져, 전에 쓴 글이 '남의 글'로 판별돼 목록·내 글·상세 어디에도 🗑️ 삭제 버튼이
        없어졌다. (v307/v312 는 jb276.state 를 함수처럼 불러 TypeError 가 try/catch 에 삼켜져
        '내 글' 조회·삭제 후 상태 반영도 조용히 실패하고 있었다 — v312/v307 쪽 수정 완료.)
        → 기기 SharedPreferences(AndroidBridge.savePref / loadAllPrefs)에
          uid · 닉네임 · 내 글 목록(jb312_my_posts_v1)을 백업하고, 비었을 때 그대로 되살린다.
     ② 글을 등록(POST /community/posts)하면 돌려받은 글 id 를 '내 글' 목록에 바로 기록
        → ah 가 어긋나도(기기 ID 가 바뀌어도) 내 글로 인식.
        글을 지우면(DELETE 성공) '내 글' 목록에서도 뺀다.
     ③ 목록 카드: 내 글이면 .v307rowMeta 에 🗑️ 삭제 버튼 보장(없으면 부착 · data-v307-del).
     ④ 상세 화면: 내 글이면 글 제목 바로 위에 큰 「🗑️ 이 글 삭제」 버튼(#v354DetailDel).
        버튼에 data-v307-del · data-v307-delkind 를 달아 기존 v312 확인창(#v312Confirm) →
        DELETE /community/posts/:id 흐름을 그대로 탄다.
     ⑤ 목록 맨 아래 여백 — 마지막 글의 삭제 버튼이 💬 BeeChat 런처에 가리지 않게 스크롤 여유.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var K_UID = 'jb276_comm_uid_v1';
  var K_NICK = 'jb276_comm_nick_v1';
  var K_MINE = 'jb312_my_posts_v1';

  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var V354_T = {
    del:{ko:'삭제', en:'Delete', ja:'削除', zh:'删除', th:'ลบ', vi:'Xóa', es:'Eliminar', ru:'Удалить'},
    detailDel:{ko:'이 글 삭제', en:'Delete this post', ja:'この投稿を削除', zh:'删除这篇帖子', th:'ลบโพสต์นี้', vi:'Xóa bài này', es:'Eliminar esta publicación', ru:'Удалить этот пост'},
    mineChip:{ko:'내 글', en:'My post', ja:'自分の投稿', zh:'我的帖子', th:'โพสต์ของฉัน', vi:'Bài của tôi', es:'Mi publicación', ru:'Мой пост'}
  };
  function t(k){ return L(V354_T[k] || {}) || k; }

  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function closest(n, sel){ try{ return n && n.closest ? n.closest(sel) : null; }catch(e){ return null; } }
  function bridge(){
    try{ if(typeof window !== 'undefined' && window.AndroidBridge) return window.AndroidBridge; }catch(e){}
    return null;
  }
  function validUid(u){ return /^[a-f0-9]{16,32}$/i.test(String(u || '')); }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); return true; }catch(e){ return false; } }

  /* ---------- ① 기기 SharedPreferences 백업/복원 (v147 prefs 와 같은 저장소 jb_ai_prefs) ---------- */
  function prefsAll(){
    try{
      var b = bridge();
      if(!b || typeof b.loadAllPrefs !== 'function') return null;
      var raw = b.loadAllPrefs();
      if(!raw) return null;
      var o = JSON.parse(raw);
      return (o && typeof o === 'object') ? o : null;
    }catch(e){ return null; }
  }
  function prefSave(k, v){
    try{
      var b = bridge();
      if(!b || typeof b.savePref !== 'function') return false;
      b.savePref(k, String(v == null ? '' : v));
      return true;
    }catch(e){ return false; }
  }
  function mineRegistry(){
    try{ var raw = lsGet(K_MINE); var o = raw ? JSON.parse(raw) : null; return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function mineRegistrySet(o){
    try{ return lsSet(K_MINE, JSON.stringify(o || {})); }catch(e){ return false; }
  }
  function isMineId(id){ try{ var o = mineRegistry(); return !!o[String(id)]; }catch(e){ return false; } }

  function restoreUidOnly(){
    var all = prefsAll(); if(!all) return false;
    var nu = String(all[K_UID] || '');
    var lu = lsGet(K_UID);
    if(validUid(nu) && nu !== lu){ lsSet(K_UID, nu); return true; }
    return false;
  }
  function restorePrefs(){
    var all = prefsAll(); if(!all) return false;
    var changed = false;
    /* uid — 기기 백업본이 진본. localStorage 가 비었거나 새로 만든 값이면 백업본으로 되돌린다 */
    var nu = String(all[K_UID] || '');
    var lu = lsGet(K_UID);
    if(validUid(nu)){
      if(nu !== lu){ lsSet(K_UID, nu); changed = true; }
    } else if(validUid(lu)){
      prefSave(K_UID, lu);
    }
    /* 닉네임 — localStorage 가 비었을 때만 되살린다(사용자가 바꾼 닉네임은 localStorage 가 우선) */
    var nn = String(all[K_NICK] || '');
    var ln = lsGet(K_NICK);
    if(!ln && nn){ lsSet(K_NICK, nn); changed = true; }
    else if(ln && ln !== nn){ prefSave(K_NICK, ln); }
    /* 내 글 목록 — 합쳐서 둘 다 보존 */
    var nm = null;
    try{ nm = all[K_MINE] ? JSON.parse(all[K_MINE]) : null; }catch(eN){ nm = null; }
    var lm = mineRegistry();
    var merged = {}, cnt = 0, diff = false;
    if(nm && typeof nm === 'object'){
      for(var a in nm){ if(Object.prototype.hasOwnProperty.call(nm, a)){ merged[a] = String(nm[a] || ''); cnt++; } }
    }
    for(var b in lm){ if(Object.prototype.hasOwnProperty.call(lm, b)){ if(merged[b] !== String(lm[b] || '')) diff = true; merged[b] = String(lm[b] || ''); cnt++; } }
    if(cnt){
      var keys = Object.keys(merged);
      if(keys.length > 100){ for(var i = 0; i < keys.length - 100; i++) delete merged[keys[i]]; }
      if(diff || JSON.stringify(merged) !== JSON.stringify(lm)){ mineRegistrySet(merged); changed = true; }
      if(JSON.stringify(merged) !== JSON.stringify(nm)){ prefSave(K_MINE, JSON.stringify(merged)); }
    }
    return changed;
  }
  function rememberMyPost(id, nick){
    try{
      var k = String(id || ''); if(!k) return false;
      var o = mineRegistry(); o[k] = String(nick || '');
      var keys = Object.keys(o);
      if(keys.length > 100){ for(var i = 0; i < keys.length - 100; i++) delete o[keys[i]]; }
      mineRegistrySet(o);
      prefSave(K_MINE, JSON.stringify(o));
      return true;
    }catch(e){ return false; }
  }
  function forgetMyPost(id){
    try{
      var k = String(id || ''); if(!k) return false;
      var o = mineRegistry();
      if(o[k] == null) return false;
      delete o[k];
      mineRegistrySet(o);
      prefSave(K_MINE, JSON.stringify(o));
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ② fetch 훅 — 내가 등록한 글 id · 삭제한 글 id 를 '내 글' 목록에 반영 ---------- */
  function wrapFetch(){
    try{
      if(typeof window === 'undefined' || typeof window.fetch !== 'function' || window.__v354FetchWrapped) return false;
      window.__v354FetchWrapped = true;
      var orig = window.fetch;
      window.fetch = function(input, init){
        var url = (typeof input === 'string') ? input : ((input && input.url) ? input.url : '');
        var method = String((init && init.method) || (input && input.method) || 'GET').toUpperCase();
        var p = orig.apply(this, arguments);
        try{
          if(/\/community\/posts(\?|$)/.test(url) && method === 'POST'){
            p.then(function(r){
              try{
                r.clone().text().then(function(tx){
                  try{ var j = JSON.parse(tx); if(j && j.ok && j.item && j.item.id) rememberMyPost(j.item.id, j.item.nick || ''); }catch(e0){}
                }, function(){});
              }catch(e1){}
            }, function(){});
          } else if(/\/community\/posts\/[^\/?#]+/.test(url) && method === 'DELETE'){
            var m = /\/community\/posts\/([^\/?#]+)/.exec(url);
            var did = m ? decodeURIComponent(m[1]) : '';
            p.then(function(r){
              try{
                if(r && r.ok && did) forgetMyPost(did);
              }catch(e2){}
            }, function(){});
          }
        }catch(e){}
        return p;
      };
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ③④ 내 글 판별 · 목록 카드 / 상세 화면 🗑️ 삭제 버튼 ---------- */
  function isMineArt(art){
    try{
      if(!art) return false;
      try{ if(window.v312 && typeof window.v312.isMine === 'function' && window.v312.isMine(art)) return true; }catch(e0){}
      var id = String(art.getAttribute ? (art.getAttribute('data-v276-post') || '') : '');
      if(id && isMineId(id)) return true;
      return false;
    }catch(e){ return false; }
  }
  function kindOfArt(art){
    try{
      var host = closest(art, '.v276feed');
      if(host){
        if(host.id === 'v276BoardList') return 'board';
        if(host.id === 'v276QaList') return 'qa';
        if(host.id === 'v276DiaryList' || host.id === 'v276BestList') return 'diary';
      }
      var d = closest(art, '#v307PostDetail');
      if(d){ var k = String(d.getAttribute('data-v307-kind') || ''); if(k) return k; }
    }catch(e){}
    return 'board';
  }
  function mkDelBtn(id, kind, cls){
    var b = document.createElement('button');
    b.type = 'button'; b.className = cls;
    b.setAttribute('data-v307-del', id);
    b.setAttribute('data-v307-delkind', kind);
    b.setAttribute('data-v354-del', '1');
    b.textContent = t('del');
    return b;
  }
  function ensureListDel(art){
    try{
      if(!art || !art.getAttribute || art.getAttribute('data-v344-seed') === '1') return;
      var id = String(art.getAttribute('data-v276-post') || '');
      if(!id) return;
      if(!isMineArt(art)) return;
      if(art.querySelector('[data-v307-del]')) return;
      var kind = kindOfArt(art);
      var meta = art.querySelector ? art.querySelector('.v307rowMeta') : null;
      if(meta){ meta.appendChild(mkDelBtn(id, kind, 'v307kdel v312RowDel')); return; }
      var acts = art.querySelector ? art.querySelector('.v276postActs') : null;
      if(acts){ acts.appendChild(mkDelBtn(id, kind, 'v307kdel')); return; }
      var ttl = art.querySelector ? art.querySelector('.v276postTtl') : null;
      if(ttl && ttl.appendChild) ttl.appendChild(mkDelBtn(id, kind, 'v307kdel'));
    }catch(e){}
  }
  function ensureDetailDel(){
    try{
      var det = el('v307PostDetail');
      var body = el('v307DetailBody');
      var old = el('v354DetailDel');
      if(!det || det.hidden || !body){
        if(old && old.parentNode) old.parentNode.removeChild(old);
        return;
      }
      var art = body.querySelector ? body.querySelector('article.v276post') : null;
      if(!art || art.getAttribute('data-v344-seed') === '1'){ if(old && old.parentNode) old.parentNode.removeChild(old); return; }
      var id = String(art.getAttribute('data-v276-post') || '');
      if(!id || !isMineArt(art)){ if(old && old.parentNode) old.parentNode.removeChild(old); return; }
      var kind = String(det.getAttribute('data-v307-kind') || '') || kindOfArt(art);
      if(!old){
        old = document.createElement('button');
        old.type = 'button'; old.id = 'v354DetailDel'; old.className = 'v354DetailDel';
        var ttl = art.querySelector ? art.querySelector('.v276postTtl') : null;
        if(ttl && ttl.parentNode === art) art.insertBefore(old, ttl);
        else art.insertBefore(old, art.firstChild);
      }
      if(old.getAttribute('data-v307-del') !== id){ old.setAttribute('data-v307-del', id); old.setAttribute('data-v307-delkind', kind); }
      var tx = t('detailDel');
      if(old.textContent !== tx) old.textContent = tx;
    }catch(e){}
  }
  function injectCss(){
    try{
      if(el('v354FreeCss')) return;
      var st = document.createElement('style'); st.id = 'v354FreeCss';
      st.textContent =
        /* ⑤ 목록 맨 아래 여백 — 마지막 글의 🗑️ 버튼이 💬 BeeChat 런처에 가리지 않게 */
        '#v276BoardList{padding-bottom:58px}' +
        /* ③ 목록 카드 삭제 버튼은 오른쪽 끝 정렬 · 살짝 크게 */
        '.v307rowMeta .v312RowDel{margin-left:auto !important}' +
        /* ④ 상세 화면 위쪽 큰 삭제 버튼 */
        '#v354DetailDel{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;box-sizing:border-box;margin:8px 0 8px;padding:9px 12px;min-height:42px;border-radius:12px;border:1.5px solid #fca5a5;background:#fef2f2;color:#b91c1c;font-family:inherit;font-size:13.5px;font-weight:900;line-height:1.25;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation}' +
        'html[data-theme="dark"] #v354DetailDel{background:rgba(153,27,27,.3);border-color:rgba(252,165,165,.5);color:#fecaca}' +
        '#v354DetailDel:active{filter:brightness(.95)}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- 장식 · 주기 점검 ---------- */
  function decorate(){
    try{
      var modal = el('v276CommModal');
      if(modal && !modal.hidden){
        var ids = ['v276DiaryList', 'v276BestList', 'v276BoardList', 'v276QaList'];
        for(var i = 0; i < ids.length; i++){
          var l = el(ids[i]); if(!l || !l.querySelectorAll) continue;
          var arts = l.querySelectorAll('article.v276post');
          for(var k = 0; k < arts.length; k++) ensureListDel(arts[k]);
        }
      }
      ensureDetailDel();
    }catch(e){}
  }
  function wrapEnsureUid(){
    try{
      var j = window.jb276;
      if(j && typeof j.ensureUid === 'function' && !j.ensureUid.__v354wrap){
        var orig = j.ensureUid;
        var w = function(){ try{ restoreUidOnly(); }catch(e0){} return orig.apply(this, arguments); };
        w.__v354wrap = true;
        j.ensureUid = w;
      }
    }catch(e){}
  }
  var pend = 0;
  function schedule(){
    if(pend) return;
    pend = setTimeout(function(){ pend = 0; try{ decorate(); }catch(e){} }, 140);
  }
  function observe(){
    try{
      if(typeof MutationObserver !== 'function' || window.__v354Obs) return;
      window.__v354Obs = true;
      var mo = new MutationObserver(function(){ schedule(); });
      var targets = ['v276CommModal', 'v307PostDetail'];
      for(var i = 0; i < targets.length; i++){
        var x = el(targets[i]);
        if(x){ try{ mo.observe(x, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden'] }); }catch(e0){} }
      }
    }catch(e){}
  }
  var lastSync = 0;
  function tick(){
    try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v354Free')) return; }catch(e0){}
    try{
      var now = Date.now();
      if(now - lastSync > 2500){
        lastSync = now;
        restorePrefs();
        var lu = lsGet(K_UID);
        if(validUid(lu)) prefSave(K_UID, lu);
        var ln = lsGet(K_NICK);
        if(ln) prefSave(K_NICK, ln);
      }
    }catch(e1){}
    try{ decorate(); }catch(e2){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ restorePrefs(); }catch(e1){}
    try{ wrapEnsureUid(); }catch(e2){}
    try{ wrapFetch(); }catch(e3){}
    try{ observe(); }catch(e4){}
    try{ decorate(); }catch(e5){}
    try{ setInterval(tick, 800); }catch(e6){}
  }

  /* 모듈이 로드되는 즉시 기기 백업본을 먼저 되살린다 (v276EnsureUid 가 새 uid 를 만들기 전에) */
  try{ restorePrefs(); }catch(eEarly){}
  try{ wrapEnsureUid(); }catch(eEarly2){}

  try{
    if(typeof window !== 'undefined'){
      window.jb354Free = {
        version: 373, T: V354_T, t: t,
        restorePrefs: restorePrefs, rememberMyPost: rememberMyPost, forgetMyPost: forgetMyPost,
        isMineId: isMineId, isMineArt: isMineArt, decorate: decorate, ensureListDel: ensureListDel,
        ensureDetailDel: ensureDetailDel, tick: tick
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
