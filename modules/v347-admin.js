/* =====================================================================
   v347 ④ 🛠 운영자 모드(jb338_test_mode === 'operator') — 테스트용 전 권한 확장
     · 커뮤니티·자유게시판·Q&A·일기·동행·번개(chat.html)의 하루 글/방 개설 제한 UI 우회
       (로컬 제한 검사는 index.html 의 jb347Op() 훅으로, 서버 제한은 X-JB-Admin-Key 헤더로)
     · 모든 글·댓글·방에 🗑️ 삭제 버튼 노출 (내 글뿐 아니라 남의 글도 테스트 삭제)
     · v281-hub.js 가 chat.html 을 열 때 ?op=1 을 붙인다 (chat.html 이 읽어 배지·삭제·제한 해제)
     · v338-perf-and-ui.js 운영자 모드 설명 문구에 전 권한(글쓰기·방 개설·삭제 테스트) 반영
   ⚠️ 보안: 클라이언트의 ?op=1 · localStorage 값은 절대 권한 근거가 아니다.
      서버(워커)는 X-JB-Admin-Key 헤더와 env.ADMIN_KEY 를 고정시간 비교로 일치할 때만
      남의 글/댓글/방 삭제·일일 제한 우회를 허용한다 (키 미설정 시 항상 거부).
      테스트용 ADMIN_KEY 값은 localStorage.jb347_admin_key 에만 두고 저장소에 커밋하지 않는다.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    opBadge:{ko:'🛠 운영자 테스트 모드 · 전 권한(글쓰기 · 방 개설 · 삭제)', en:'🛠 Operator test mode · full permissions (post, create rooms, delete)', ja:'🛠 運営者テストモード · 全権限（投稿・部屋作成・削除）', zh:'🛠 运营者测试模式 · 全部权限（发帖·建房·删除）', th:'🛠 โหมดทดสอบผู้ดูแล · สิทธิ์เต็ม (โพสต์ · สร้างห้อง · ลบ)', vi:'🛠 Chế độ thử quản trị · toàn quyền (đăng bài · tạo phòng · xóa)', es:'🛠 Modo prueba operador · permisos totales (publicar, crear salas, borrar)', ru:'🛠 Тестовый режим оператора · полные разрешения (публиковать, создавать комнаты, удалять)'},
    del:{ko:'🗑️ 삭제', en:'🗑️ Delete', ja:'🗑️ 削除', zh:'🗑️ 删除', th:'🗑️ ลบ', vi:'🗑️ Xóa', es:'🗑️ Eliminar', ru:'🗑️ Удалить'},
    delConfirm:{ko:'이 항목을 삭제할까요? (운영자 테스트)', en:'Delete this item? (operator test)', ja:'この項目を削除しますか？（運営者テスト）', zh:'要删除此项吗？（运营者测试）', th:'ลบรายการนี้หรือไม่ (ทดสอบผู้ดูแล)', vi:'Xóa mục này? (thử quản trị)', es:'¿Borrar este elemento? (prueba de operador)', ru:'Удалить этот элемент? (тест оператора)'},
    delDone:{ko:'🗑️ 삭제했어요', en:'🗑️ Deleted', ja:'🗑️ 削除しました', zh:'🗑️ 已删除', th:'🗑️ ลบแล้ว', vi:'🗑️ Đã xóa', es:'🗑️ Eliminado', ru:'🗑️ Удалено'},
    delPending:{ko:'서버 삭제 기능은 준비 중이에요 — 화면에서만 지웠어요', en:'Server delete is not ready yet — removed on screen only', ja:'サーバー削除は準備中です — 画面からのみ消しました', zh:'服务器删除功能正在准备中 — 仅在画面上移除', th:'ฟังก์ชันลบฝั่งเซิร์ฟเวอร์ยังไม่พร้อม — ลบในหน้าจอเท่านั้น', vi:'Xóa phía máy chủ chưa sẵn sàng — chỉ xóa trên màn hình', es:'El borrado en servidor aún no está listo — eliminado solo en pantalla', ru:'Удаление сервера еще не готово — удалено только на экране'},
    delFail:{ko:'삭제하지 못했어요', en:'Could not delete', ja:'削除できませんでした', zh:'无法删除', th:'ลบไม่สำเร็จ', vi:'Không thể xóa', es:'No se pudo eliminar', ru:'Не удалось удалить'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function closest(n, sel){ try{ return n && n.closest ? n.closest(sel) : null; }catch(e){ return null; } }
  function toast(msg){
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return; } }catch(e0){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return; } }catch(e2){}
  }
  /* v349 🔐 release 빌드에선 테스트 모드·관리자 키를 sessionStorage 에만 둔다 (앱을 다시 열면 초기화 · 옛 localStorage 값은 init 에서 삭제)
     · 개발 앱(isDebugBuild=true) · 웹에선 지금처럼 localStorage 유지 */
  function devAllowed(){
    try{ if(typeof window !== 'undefined' && typeof window.jb349DevAllowed === 'function') return !!window.jb349DevAllowed(); }catch(e0){}
    try{
      var b = (typeof window !== 'undefined') ? window.AndroidBridge : null;
      if(b && typeof b.isDebugBuild === 'function') return !!b.isDebugBuild();
      var n = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(n && typeof n.isDebugBuild === 'function') return !!n.isDebugBuild();
      if(b || (n && n.ok)) return false;
    }catch(e1){}
    return true;
  }
  function testStore(){
    try{ return devAllowed() ? localStorage : sessionStorage; }catch(e0){
      try{ return localStorage; }catch(e1){ return null; }
    }
  }
  function isOp(){
    try{ var st = testStore(); return String(st ? st.getItem('jb338_test_mode') : '') === 'operator'; }catch(e){ return false; }
  }
  function adminKey(){
    try{ var st = testStore(); return String((st && st.getItem('jb347_admin_key')) || ''); }catch(e){ return ''; }
  }
  function workerBase(){
    try{ if(window.JB347_WORKER) return String(window.JB347_WORKER).replace(/\/+$/, ''); }catch(e){}
    return 'https://june-bee-ai.junseongwon544.workers.dev';
  }
  function withAdmin(url, headers, method){
    var h = headers || {};
    if(!isOp()) return h;
    var key = adminKey();
    if(!key) return h;
    var s = String(url || '');
    if(!/(workers\.dev|\/community\/|\/meet\/|\/ch3\/)/.test(s)) return h;
    h['X-JB-Admin-Key'] = key;
    return h;
  }
  /* ---- fetch 래퍼: 운영자 모드 + 키가 있으면 워커 요청에 X-JB-Admin-Key 헤더를 붙인다 ---- */
  function wrapFetch(){
    try{
      if(window.__v347FetchWrapped || typeof window.fetch !== 'function') return;
      window.__v347FetchWrapped = true;
      var orig = window.fetch;
      window.fetch = function(input, init){
        try{
          if(isOp() && adminKey()){
            var url = (typeof input === 'string') ? input : (input && input.url ? input.url : '');
            if(/(workers\.dev|\/community\/|\/meet\/|\/ch3\/)/.test(String(url))){
              init = init || {};
              var m = String(init.method || (input && input.method) || 'GET').toUpperCase();
              if(m !== 'GET' && m !== 'HEAD' && m !== 'OPTIONS'){
                var src = init.headers || (input && input.headers) || {};
                var h = {};
                try{
                  if(typeof Headers === 'function' && src instanceof Headers){ src.forEach(function(v, k){ h[k] = v; }); }
                  else if(Array.isArray(src)){ for(var i = 0; i < src.length; i++){ if(src[i] && src[i].length >= 2) h[src[i][0]] = src[i][1]; } }
                  else { for(var k in src){ if(Object.prototype.hasOwnProperty.call(src, k)) h[k] = src[k]; } }
                }catch(eH){}
                h['X-JB-Admin-Key'] = adminKey();
                init.headers = h;
              }
            }
          }
        }catch(e0){}
        return orig.apply(this, arguments);
      };
    }catch(e){}
  }
  function injectCss(){
    try{
      if(el('v347AdminCss')) return;
      var st = document.createElement('style'); st.id = 'v347AdminCss';
      st.textContent =
        'html.jb347op #v276BoardDaily,html.jb347op #v276QaDaily,html.jb347op #v276DiaryDaily,html.jb347op .v276daily{display:none !important}' +
        'html.jb347op .v347opbadge{display:inline-flex !important}' +
        'article.v276post[data-v347-hidden="1"],#v276BoardList article[data-v347-hidden="1"],#v276QaList article[data-v347-hidden="1"],#v276DiaryList article[data-v347-hidden="1"],#v276BestList article[data-v347-hidden="1"]{display:none !important}' +
        '.v347opbadge{display:none;align-items:center;gap:4px;margin:0 0 8px;padding:7px 10px;border-radius:11px;border:1.5px dashed #9333ea;background:rgba(147,51,234,.08);color:#6b21a8;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.35;word-break:keep-all}' +
        'html[data-theme="dark"] .v347opbadge{color:#d8b4fe;border-color:#a855f7;background:rgba(168,85,247,.14)}' +
        '.v347opdel{display:inline-flex;align-items:center;justify-content:center;margin-left:6px;padding:2px 7px;border-radius:8px;border:1px solid rgba(220,38,38,.45);background:rgba(220,38,38,.08);color:#b91c1c;font-family:inherit;font-size:10.5px;font-weight:900;line-height:1.5;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v347opdel{color:#fca5a5;border-color:rgba(248,113,113,.5);background:rgba(220,38,38,.16)}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function listKind(listId){
    if(listId === 'v276QaList') return 'qa';
    if(listId === 'v276DiaryList' || listId === 'v276BestList') return 'diary';
    if(listId === 'v276BoardList') return 'board';
    return '';
  }
  function seedHiddenList(){ try{ return JSON.parse(localStorage.getItem('jb347_seed_hidden_v1') || '[]') || []; }catch(e){ return []; } }
  function seedHidden(id){ var a = seedHiddenList(); return a.indexOf(String(id)) >= 0; }
  function markSeedHidden(arts, id){
    for(var i = 0; i < arts.length; i++){ try{ if(String(arts[i].getAttribute('data-v276-post') || '') === String(id)) arts[i].setAttribute('data-v347-hidden', '1'); }catch(e0){} }
  }
  function hideSeed(id){
    try{ var a = seedHiddenList(); if(a.indexOf(String(id)) < 0){ a.push(String(id)); localStorage.setItem('jb347_seed_hidden_v1', JSON.stringify(a)); } }catch(e){}
    try{
      var arts = document.querySelectorAll('article.v276post[data-v344-seed="1"]');
      markSeedHidden(arts, id);
    }catch(e1){}
    toast(t('delDone'));
  }
  function addPostDelete(art, kind){
    try{
      var id = String(art.getAttribute('data-v276-post') || '');
      if(!id) return;
      var isSeed = art.getAttribute('data-v344-seed') === '1';
      if(isSeed && seedHidden(id)){ art.setAttribute('data-v347-hidden', '1'); return; }
      var mk = function(cls){
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'v347opdel ' + (cls || '');
        if(isSeed){ b.setAttribute('data-v347-seeddel', id); }
        else { b.setAttribute('data-v307-del', id); b.setAttribute('data-v307-delkind', kind); b.setAttribute('data-v347-opdel', '1'); }
        b.textContent = t('del');
        return b;
      };
      var meta = art.querySelector ? art.querySelector('.v307rowMeta') : null;
      if(meta && !meta.querySelector('.v347opdel')) meta.appendChild(mk('v347oprow'));
      var acts = art.querySelector ? art.querySelector('.v276postActs') : null;
      if(acts && !acts.querySelector('.v347opdel')) acts.appendChild(mk('v347opact'));
      if(!meta && !acts){
        /* 메타/동작 줄이 없는 안내 글(시드)에는 제목 옆에 직접 단다 */
        if(art.querySelector && !art.querySelector('.v347opdel')){
          var ttl = art.querySelector('.v276postTtl') || art;
          if(ttl && ttl.appendChild) ttl.appendChild(mk('v347opseed'));
        }
      }
    }catch(e){}
  }
  function addReplyDelete(detailBody){
    try{
      var post = closest(detailBody, '.v276post') || detailBody;
      var pid = (detailBody && detailBody.getAttribute) ? String(detailBody.getAttribute('data-v347-pid') || '') : '';
      var reps = detailBody.querySelectorAll ? detailBody.querySelectorAll('.v276reply') : [];
      for(var i = 0; i < reps.length; i++){
        var r = reps[i];
        var rid = String(r.getAttribute('data-v276-rid') || '');
        if(!rid) continue;
        if(r.querySelector('.v347opdel')) continue;
        var acts = r.querySelector('.v276replyActs');
        if(!acts) continue;
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'v347opdel';
        b.setAttribute('data-v347-repdel', '1');
        b.setAttribute('data-v347-rid', rid);
        b.textContent = t('del');
        acts.appendChild(b);
      }
    }catch(e){}
  }
  function decorateCommunity(){
    if(!isOp()) return;
    try{
      var lists = ['v276DiaryList', 'v276BoardList', 'v276QaList', 'v276BestList'];
      for(var i = 0; i < lists.length; i++){
        var l = el(lists[i]); if(!l || !l.querySelectorAll) continue;
        var k = listKind(lists[i]);
        var arts = l.querySelectorAll('article.v276post');
        for(var j = 0; j < arts.length; j++) addPostDelete(arts[j], k);
      }
      var db = el('v307DetailBody');
      if(db){
        var art = closest(db, '.v276post');
        if(art) addPostDelete(art, 'board');
        addReplyDelete(db);
      }
    }catch(e){}
  }
  /* ---- 댓글 삭제 (운영자 테스트) ---- */
  function deleteReply(pid, rid, btn){
    if(!pid || !rid) return;
    var doLocal = function(){
      try{
        var j = window.jb276; var lo = j && typeof j.localLoad === 'function' ? j.localLoad() : null;
        if(lo){
          var kinds = ['board', 'qa', 'diary'];
          for(var ki = 0; ki < kinds.length; ki++){
            var arr = lo[kinds[ki]] || [];
            for(var i = 0; i < arr.length; i++){
              if(arr[i] && String(arr[i].id) === String(pid) && arr[i].replies && arr[i].replies.length){
                var out = []; for(var r = 0; r < arr[i].replies.length; r++){ if(String(arr[i].replies[r].id) !== String(rid)) out.push(arr[i].replies[r]); }
                arr[i].replies = out;
              }
            }
          }
          if(typeof j.localSave === 'function') j.localSave(lo);
        }
      }catch(e0){}
      try{ if(btn && btn.parentNode) btn.parentNode.removeChild(btn); }catch(e1){}
      try{ var reps = document.querySelectorAll('.v276reply[data-v276-rid="' + rid + '"]'); for(var ri = 0; ri < reps.length; ri++){ if(reps[ri] && reps[ri].parentNode) reps[ri].parentNode.removeChild(reps[ri]); } }catch(e2){}
      try{
        var st2 = (function(){ try{ var s = j && j.state; if(typeof s === 'function') return s(); if(s && typeof s === 'object') return s; }catch(e){ } return null; })(); if(st2 && st2.items){
          var ks = ['board','qa','diary'];
          for(var ki2 = 0; ki2 < ks.length; ki2++){
            var ar2 = st2.items[ks[ki2]] || [];
            for(var ai2 = 0; ai2 < ar2.length; ai2++){
              if(ar2[ai2] && String(ar2[ai2].id) === String(pid) && ar2[ai2].replies){ ar2[ai2].replies = ar2[ai2].replies.filter(function(x){ return String(x && x.id) !== String(rid); }); }
            }
          }
        }
      }catch(e2b){}
      toast(t('delDone'));
    };
    var base = (window.jb276 && window.jb276.URL) || 'https://june-bee-ai.junseongwon544.workers.dev/community';
    var url = String(base).replace(/\/+$/, '') + '/posts/' + encodeURIComponent(pid) + '/replies/' + encodeURIComponent(rid);
    if(typeof fetch !== 'function' || !adminKey()){ doLocal(); return; }
    fetch(url, { method:'DELETE', headers: withAdmin(url, { 'Content-Type':'application/json', 'Accept':'application/json' }, 'DELETE'), body: JSON.stringify({ admin:true }) }).then(function(r){
      if(r && r.ok){ doLocal(); return; }
      if(r && (r.status === 404 || r.status === 405 || r.status === 501)){ doLocal(); toast(t('delPending')); return; }
      toast(t('delFail'));
    }, function(){ doLocal(); });
  }
  function extractPostIdForReply(btn){
    try{
      var db = el('v307DetailBody');
      if(db){ var cur = String(db.getAttribute('data-v347-pid') || ''); if(cur) return cur; }
      var art = closest(btn, 'article.v276post');
      if(art) return String(art.getAttribute('data-v276-post') || '');
    }catch(e){}
    return '';
  }
  function decorateMeet(){
    if(!isOp()) return;
    try{
      var m = el('v306MeetModal'); if(!m || m.hidden) return;
      var rooms = m.querySelectorAll('.v306room[data-v306-room]');
      for(var i = 0; i < rooms.length; i++){
        var r = rooms[i];
        if(r.querySelector('.v347opdel')) continue;
        var rid = String(r.getAttribute('data-v306-room') || '');
        if(!rid) continue;
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'v347opdel v347opmeet';
        b.setAttribute('data-v347-meetdel', '1'); b.setAttribute('data-v347-rid', rid);
        b.setAttribute('aria-label', t('del')); b.textContent = t('del');
        r.appendChild(b);
      }
    }catch(e){}
  }
  function deleteMeetRoom(rid, btn){
    if(!rid) return;
    var doLocal = function(){ try{ var card = btn ? closest(btn, '.v306room') : null; if(card && card.parentNode) card.parentNode.removeChild(card); }catch(e0){} toast(t('delDone')); };
    var url = workerBase() + '/meet/rooms/' + encodeURIComponent(rid);
    if(typeof fetch !== 'function' || !adminKey()){ doLocal(); return; }
    fetch(url, { method:'DELETE', headers: withAdmin(url, { 'Content-Type':'application/json', 'Accept':'application/json' }, 'DELETE'), body: JSON.stringify({ uid: (window.jb276 && window.jb276.ensureUid ? window.jb276.ensureUid() : '') }) }).then(function(r){
      if(r && r.ok){ doLocal(); return; }
      if(r && (r.status === 404 || r.status === 405 || r.status === 501)){ doLocal(); toast(t('delPending')); return; }
      toast(t('delFail'));
    }, function(){ doLocal(); });
  }
  function decorateOpBadge(){
    try{
      var show = isOp();
      if(show){
        if(document.documentElement && document.documentElement.classList) document.documentElement.classList.add('jb347op');
      } else {
        if(document.documentElement && document.documentElement.classList) document.documentElement.classList.remove('jb347op');
      }
      /* 커뮤니티 상단 배지 */
      var comm = el('v276CommCard');
      if(comm && show && !comm.querySelector('.v347opbadge')){
        var b = document.createElement('div'); b.className = 'v347opbadge'; b.id = 'v347OpCommBadge'; b.textContent = t('opBadge');
        comm.insertBefore(b, comm.firstChild ? comm.firstChild.nextSibling : null);
      }
      /* 동행·번개 모달 배지 */
      var mm = el('v306MeetModal');
      if(mm && show && !mm.querySelector('.v347opbadge')){
        var b2 = document.createElement('div'); b2.className = 'v347opbadge'; b2.id = 'v347OpMeetBadge'; b2.textContent = t('opBadge');
        var body = mm.querySelector('.v306body') || mm.firstChild || mm;
        if(body && body.parentNode) body.parentNode.insertBefore(b2, body);
      }
    }catch(e){}
  }
  function wire(){
    if(!document || !document.addEventListener || window.__v347AdminWire) return;
    window.__v347AdminWire = true;
    document.addEventListener('click', function(ev){
      var tgt = ev && ev.target;
      var sd = closest(tgt, '[data-v347-seeddel]');
      if(sd){
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(eS0){}
        try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(eS1){}
        try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(eS2){}
        var sid = String(sd.getAttribute('data-v347-seeddel') || '');
        if(window.confirm && !window.confirm(t('delConfirm'))) return;
        hideSeed(sid);
        return;
      }
      var rd = closest(tgt, '[data-v347-repdel]');
      if(rd){
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
        try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
        try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
        var rid = String(rd.getAttribute('data-v347-rid') || '');
        var pid = extractPostIdForReply(rd);
        if(window.confirm && !window.confirm(t('delConfirm'))) return;
        deleteReply(pid, rid, rd);
        return;
      }
      var md = closest(tgt, '[data-v347-meetdel]');
      if(md){
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(e3){}
        try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e4){}
        try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e5){}
        var mid = String(md.getAttribute('data-v347-rid') || '');
        if(window.confirm && !window.confirm(t('delConfirm'))) return;
        deleteMeetRoom(mid, md);
        return;
      }
    }, true);
  }
  var mo = null, tmr = 0, lastDetailKey = '';
  function observe(){
    try{
      if(typeof MutationObserver !== 'function' || mo) return;
      mo = new MutationObserver(function(){
        if(tmr) clearTimeout(tmr);
        tmr = setTimeout(tick, 80);
      });
      var targets = ['v276CommModal', 'v306MeetModal', 'v307PostDetail'];
      for(var i = 0; i < targets.length; i++){ var x = el(targets[i]); if(x) try{ mo.observe(x, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden'] }); }catch(e0){} }
    }catch(e){}
  }
  var tickN = 0;
  function tick(){
    tickN++;
    try{ decorateOpBadge(); }catch(e0){}
    try{ decorateCommunity(); }catch(e1){}
    try{ decorateMeet(); }catch(e2){}
    /* 상세 오버레이에 글 id 를 기억 (댓글 삭제용) */
    try{
      var db = el('v307DetailBody');
      if(db && !db.getAttribute('data-v347-pid')){
        var p = db.getAttribute('data-v276-post') || '';
        if(p) db.setAttribute('data-v347-pid', p);
      }
    }catch(e3){}
  }
  function init(){
    try{ if(!devAllowed()){ try{ localStorage.removeItem('jb338_test_mode'); localStorage.removeItem('jb347_admin_key'); localStorage.removeItem('jb338_test_panel'); }catch(eCl){} } }catch(eC0){}
    try{ injectCss(); }catch(e0){}
    try{ wrapFetch(); }catch(e1){}
    try{ wire(); }catch(e2){}
    try{ observe(); }catch(e3){}
    try{ tick(); }catch(e4){}
    try{ setInterval(function(){ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v347Admin')) return; tick(); }, 500); }catch(e5){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb347Op = isOp;
      window.jb347Admin = {
        version: 347, isOp: isOp, adminKey: adminKey, devAllowed: devAllowed, testStore: testStore, withAdmin: withAdmin,
        decorate: tick, deleteReply: deleteReply, deleteMeetRoom: deleteMeetRoom, t: t, T: T,
        /* 서버 보안 스펙(문서용) — 클라이언트 값(?op=1·localStorage)은 권한 근거가 아니다 */
        serverSpec: 'X-JB-Admin-Key header === env.ADMIN_KEY (timing-safe) 이고 ADMIN_KEY 가 설정된 경우에만 남의 글/댓글/방 DELETE · 일일 제한 우회 허용'
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
