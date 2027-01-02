/* =====================================================================
   v329 🧹 메뉴·커뮤니티 정리 6건 (index.html 여유 1,564B 유지 — 새 UI/동작은 이 모듈에 모은다)
   ① 🛵 현지 배달 앱 정리 — index.html V229_DELIVERY 에서 Play 설치 불가/종료 앱 제거(데이터 수정)
   ② 🧭 번역기 상단 — 📥 오프라인팩은 🐝 June bee 옆 · 오른쪽 끝 [ᛒ 블루투스][🐝 플로팅][⚙️ 설정] (index.html DOM 이동 + 여기 CSS 컴팩트)
   ③ 🎧 주머니 모드 2줄 캡슐(위 「주머니 모드」 + 아래 ON/OFF, 초록 점·바지 아이콘 없음) — v318 이 그린다
   ④ 🤝 동행·번개 한국 GPS 임시 해제 — v310-polish.js JB_ALLOW_KR_MEET_TEMP
   ⑤ 📰 커뮤니티 4곳(현지 Q&A · 여행자 보드 · 일기·코스 공유 · 동행·번개) 네이버 카페형 목록 + 상단 대청소
   ⑥ 🛂 출국 준비 서류 5번 비자·전자 허가 기본 접힘
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V329_T = {
    myPostsShort:{ko:'내 글', en:'My posts', ja:'自分の投稿', zh:'我的帖子', th:'โพสต์ของฉัน', vi:'Bài của tôi', es:'Mis publicaciones', ru:'Мои сообщения'},
    myPostsAria:{ko:'내가 쓴 글만 보기', en:'Show only my posts', ja:'自分の投稿だけ表示', zh:'只看我的帖子', th:'แสดงเฉพาะโพสต์ของฉัน', vi:'Chỉ xem bài của tôi', es:'Ver solo mis publicaciones', ru:'Показать только мои сообщения'},
    search:{ko:'검색', en:'Search', ja:'検索', zh:'搜索', th:'ค้นหา', vi:'Tìm kiếm', es:'Buscar', ru:'Поиск'},
    searchPh:{ko:'제목·내용·닉네임 검색', en:'Search title, text, nickname', ja:'タイトル・本文・ニックネーム検索', zh:'搜索标题·内容·昵称', th:'ค้นหาหัวข้อ เนื้อหา ชื่อเล่น', vi:'Tìm tiêu đề, nội dung, biệt danh', es:'Buscar título, texto, apodo', ru:'Поиск по названию, тексту, нику'},
    writeFab:{ko:'글쓰기', en:'Write', ja:'投稿', zh:'发帖', th:'เขียน', vi:'Viết bài', es:'Escribir', ru:'Писать'},
    foldOpen:{ko:'▾ 비자·전자허가 자세히 보기', en:'▾ Visa · e-permit details', ja:'▾ ビザ・電子許可の詳細を見る', zh:'▾ 查看签证·电子许可详情', th:'▾ ดูรายละเอียดวีซ่า·e-permit', vi:'▾ Xem chi tiết Visa·e-permit', es:'▾ Ver detalles de Visado·e-permit', ru:'▾ Виза · Детали электронного разрешения'},
    foldClose:{ko:'▴ 접기', en:'▴ Fold', ja:'▴ 閉じる', zh:'▴ 收起', th:'▴ ยุบ', vi:'▴ Thu gọn', es:'▴ Plegar', ru:'▴ Сложить'}
  };
  function v329Lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function T(k, vars){
    var row = V329_T[k] || {};
    var s = String(row[v329Lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel, root){ try{ return (root || document).querySelector(sel); }catch(e){ return null; } }
  function qsa(sel, root){ try{ return (root || document).querySelectorAll(sel); }catch(e){ return []; } }
  function closest(n, sel){ var d = 0; while(n && d < 8){ try{ if(n.matches && n.matches(sel)) return n; }catch(e0){} n = n.parentNode; d++; } return null; }
  function on(node, ev, fn, cap){ if(node && node.addEventListener) node.addEventListener(ev, fn, !!cap); }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v329Css')) return;
      var st = document.createElement('style'); st.id = 'v329Css';
      st.textContent =
        /* ② 헤더 컴팩트 — 360px 에서 [🐝 June bee][📥 오프라인팩] … [💎 Pro][ᛒ][🐝][⚙️] 한 줄 · 잘림 0 */
        '@media (max-width:430px){' +
          '.brandline{gap:2px !important}' +
          '.brandline > #proBtn{height:22px !important;min-height:0 !important;padding:0 3px !important;font-size:8px !important}' +
          '.brandline > #v240TrProLink{padding:0 4px !important;font-size:8.5px !important}' +
          '.brandline > #btSetBtn{width:22px !important;height:22px !important;min-width:22px !important;font-size:12px !important}' +
          '.brandline > #v178FloatBtn{width:23px !important;height:23px !important;min-width:23px !important}' +
          '.brandline > #v234TopPro{height:23px !important;padding:0 5px 0 4px !important;font-size:8px !important}' +
          '.brandline > #v273SetWrap > #setBtn{width:29px !important;height:29px !important;min-width:29px !important;min-height:29px !important;font-size:14px !important;border-radius:9px !important}' +
        '}' +
        /* ⑤ 커뮤니티 4곳 상단 대청소 */
        '.v329board .v276hint{display:none !important}' +
        '.v329board .v276mode{display:none !important}' +
        '.v329board .v276ph{flex-wrap:nowrap !important;gap:4px !important}' +
        '.v329board .v276ph h4{font-size:15px !important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v329board .v276back{min-height:30px !important;padding:4px 7px !important;font-size:11px !important}' +
        '.v329board .v307writeBtn{margin-left:0 !important;min-height:30px !important;padding:4px 8px !important;font-size:11px !important}' +
        '.v329board .v328MyBtn{margin-left:auto !important;min-height:30px !important;padding:4px 7px !important;font-size:11px !important}' +
        '.v329board .v312Tools{margin:6px 0 2px !important;gap:4px !important}' +
        '.v329board .v312Tools .v312Fbtn{display:none !important}' +
        '.v329board .v312Tools .v312Q{display:none !important;flex:1 1 100% !important;order:9}' +
        '.v329board .v312Tools.v329searchOpen .v312Q{display:block !important}' +
        '.v329SearchBtn{flex:0 0 auto;margin-left:auto;width:34px;height:34px;min-height:34px;padding:0;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font-size:15px;line-height:1;cursor:pointer}' +
        '.v329SearchBtn.on{border-color:var(--accent);background:var(--soft)}' +
        /* 행(네이버 카페형) — 왼쪽 제목 2줄 → 작성자·날짜·도시 → ♡·💬 / 오른쪽 정사각 둥근 썸네일 */
        '.v329board .v276feed{display:block !important}' +
        '.v329board article.v276post.v307row{display:grid !important;grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"ttl thumb" "meta thumb" "act thumb";column-gap:10px;row-gap:3px;align-items:start;padding:12px 2px !important;margin:0 !important;border:0 !important;border-bottom:1px solid var(--line) !important;border-radius:0 !important;background:transparent !important;box-shadow:none !important}' +
        /* v332 🔴 v329 회귀 수정 — v312 검색·내 글 필터가 인라인 style="display: none" 로 숨긴 글을 grid !important 가 덮어쓰지 않게 */
        '.v329board article.v276post.v307row[style*="display: none"]{display:none !important}' +
        '.v329board article.v276post.v307row[hidden]{display:none !important}' +
        '.v329board article.v276post.v307row .v276postTtl{grid-area:ttl;margin:0 !important;font-size:15.5px !important;font-weight:900 !important;line-height:1.36 !important;color:var(--ink) !important;display:-webkit-box !important;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all;overflow-wrap:anywhere}' +
        '.v329board article.v276post.v307row .v276postTop{display:none !important}' +
        '.v329board article.v276post.v307row .v307rowMeta{grid-area:meta;display:flex !important;flex-wrap:wrap;align-items:center;gap:2px 6px;margin:0 !important;font-size:11.5px !important;font-weight:800 !important;color:var(--sub) !important;line-height:1.35;max-height:32px;overflow:hidden}' +
        '.v329board .v329br{flex:0 0 100%;height:0;line-height:0;font-size:0}' +
        '.v329board .v329Count{color:var(--sub);font-weight:800}' +
        '.v329board .v329thumb{grid-area:thumb;width:60px;height:60px;border-radius:11px;overflow:hidden;background:var(--fill);flex:0 0 auto}' +
        '.v329board .v329thumb img.v312CommPhoto{width:100% !important;height:100% !important;max-height:none !important;object-fit:cover !important;display:block !important;margin:0 !important;border-radius:0 !important}' +
        '.v329Fab{display:block;position:sticky;bottom:12px;align-self:flex-end;order:99;margin:6px 2px 10px auto;width:52px;height:52px;border-radius:50%;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-family:inherit;font-size:27px;font-weight:900;line-height:1;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,.22);z-index:6}' +
        '.v329Fab:active{filter:brightness(.95)}' +
        /* 🤝 동행·번개 모달 */
        '#v306MeetModal.v329meet .v306lead{display:none !important}' +
        '#v306MeetModal.v329meet .v306head{gap:4px}' +
        '#v306MeetModal.v329meet #v328MeetBar{margin:0 0 0 auto !important;flex-wrap:nowrap !important;gap:4px !important}' +
        '#v306MeetModal.v329meet #v328MeetBar .v328btn{min-height:30px !important;padding:4px 8px !important;font-size:11px !important}' +
        '#v306MeetModal.v329meet .v306list .v306room{border:0 !important;border-bottom:1px solid #ecdfc0 !important;border-radius:0 !important;background:transparent !important;padding:11px 2px !important;margin:0 !important}' +
        '#v306MeetModal.v329meet .v306rtitle{display:-webkit-box !important;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:15.5px !important;line-height:1.36 !important;word-break:keep-all}' +
        '#v329MeetSearchWrap{display:flex;gap:4px;align-items:center;margin:4px 0}' +
        '#v329MeetSearch{flex:1 1 auto;min-height:34px;padding:6px 10px;border:1.5px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font-family:inherit;font-size:12px}' +
        /* ⑥ 출국 준비 서류 5번 접기 */
        '.v329foldBtn{display:block;width:100%;margin:2px 0 0;padding:5px 8px;border:1px dashed var(--line);border-radius:9px;background:var(--card);color:var(--sub);font-family:inherit;font-size:11.5px;font-weight:800;text-align:left;cursor:pointer}' +
        '.v329foldBtn.open{border-style:solid;color:var(--accent-ink)}' +
        '.v329foldBody[hidden]{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- ② 헤더 순서 (index.html 에서 옮긴 DOM 의 안전망 — 이미 맞으면 그대로) ---------- */
  function headerLayout(){
    try{
      var bl = qs('.brandline'); if(!bl) return;
      var logo = qs('.jblogo', bl), proBtn = el('proBtn'), bt = el('btSetBtn'), fl = el('v178FloatBtn'), sw = el('v273SetWrap');
      if(logo && proBtn && proBtn.previousElementSibling !== logo) bl.insertBefore(proBtn, logo.nextSibling);
      if(bt){
        if(fl && fl.parentNode === bl){ if(bt.nextElementSibling !== fl) bl.insertBefore(bt, fl); }
        else if(sw && bt.nextElementSibling !== sw) bl.insertBefore(bt, sw);
      }
    }catch(e){}
  }

  /* ---------- ③ 주머니 모드 2줄 캡슐 (v318 이 라벨을 리셋해도 유지) ---------- */
  function pocketPaint(){
    try{
      var btn = el('v304EarModeBtn'); if(!btn || !btn.classList) return;
      if(!btn.classList.contains('v329pk2')) btn.classList.add('v329pk2');
      var lab = el('v304EarModeLab');
      if(lab && String(lab.textContent || '').indexOf('👖') >= 0) lab.textContent = String(lab.textContent).replace(/👖\s*/g, '');
      var st2 = el('v329PocketState');
      if(!st2 && btn.appendChild){ st2 = document.createElement('span'); st2.id = 'v329PocketState'; st2.className = 'v329pkState'; st2.setAttribute('aria-hidden', 'true'); btn.appendChild(st2); }
      var onNow = btn.classList.contains('pocket');
      if(st2){ var tx = onNow ? 'ON' : 'OFF'; if(st2.textContent !== tx) st2.textContent = tx; var cl = 'v329pkState ' + (onNow ? 'on' : 'off'); if(st2.className !== cl) st2.className = cl; }
    }catch(e){}
  }

  /* ---------- ⑤ 커뮤니티 3패널(일기·보드·Q&A) — 네이버 카페형 ---------- */
  var BOARDS = [['v276SharePanel', 'diary', 'v276DiaryList'], ['v276BoardPanel', 'board', 'v276BoardList'], ['v276QaPanel', 'qa', 'v276QaList']];
  function openComposer(kind){
    try{
      var wb = el('v307WriteBtn-' + (kind === 'diary' ? 'share' : kind));   /* v332: 일기 칸 버튼 id 는 v307WriteBtn-share */
      if(wb){ if(!(wb.classList && wb.classList.contains('on'))){ try{ wb.click(); }catch(e0){} } }
      var pid = kind === 'diary' ? 'v276SharePanel' : (kind === 'qa' ? 'v276QaPanel' : 'v276BoardPanel');
      var p = el(pid); if(p && p.scrollIntoView) try{ p.scrollIntoView({ block:'start' }); }catch(e1){}
    }catch(e){}
  }
  function decorateRow(art){
    try{
      if(!art || !art.getAttribute) return;
      var meta = qs('.v307rowMeta', art); if(!meta) return;
      var top = qs('.v276postTop', art);
      var ttl = qs('.v276postTtl', art);
      /* 이미 옮겼으면 카운트만 새로고침 */
      if(art.getAttribute('data-v329row') !== '1'){
        art.setAttribute('data-v329row', '1');
        var nick = null, likes = null, cmts = null, rest = [];
        var kids = meta.children ? Array.prototype.slice.call(meta.children) : [];
        for(var i = 0; i < kids.length; i++){
          var k = kids[i], tx = String(k.textContent || '');
          /* v365 (#17): 메타 이모지 제거 — 좋아요/댓글 칸은 data 속성으로 구분 */
          if((k.getAttribute && k.getAttribute('data-v307-like')) || tx.indexOf('👍') === 0 || /^(좋아요|Likes|いいね|点赞|ถูกใจ|Thích|Me gusta)/.test(tx)){ if(!likes) likes = k; }
          else if((k.getAttribute && k.getAttribute('data-v307-cmt')) || tx.indexOf('💬') === 0 || /^(댓글|Comments|コメント|评论|ความคิดเห็น|Bình luận|Comentarios)/.test(tx)){ if(!cmts) cmts = k; }
          else if(k.className && String(k.className).indexOf('v312RowDel') >= 0) rest.push(k);
          else if(!nick && k.tagName === 'SPAN' && tx.trim()) nick = k;
        }
        if(top){
          var at = qs('.v276postAt', top), room = qs('.v276postRoom', top);
          var anchor = nick || meta.firstChild;
          if(at){ if(nick && nick.parentNode === meta) meta.insertBefore(at, nick.nextSibling); else meta.insertBefore(at, meta.firstChild); }
          if(room && String(room.textContent || '').trim()){
            var rc = document.createElement('span'); rc.className = 'v329City'; rc.textContent = String(room.textContent || '').trim();
            if(at && at.parentNode === meta) meta.insertBefore(rc, at.nextSibling); else meta.insertBefore(rc, anchor);
          }
        }
        if(nick) nick.className = (nick.className ? nick.className + ' ' : '') + 'v329Nick';
        if(likes){
          likes.className = 'v329Count v329Likes';
          if(!qs('.v329br', meta)){ var br = document.createElement('i'); br.className = 'v329br'; br.setAttribute('aria-hidden', 'true'); meta.insertBefore(br, likes); }
        }
        if(cmts) cmts.className = 'v329Count v329Cmts';
      }
      var lkEl = qs('.v329Likes', meta);
      /* v365 (#17): 좋아요 칸 앞 이모지(👍·♡) 제거 — v307 의 새 라벨(좋아요 N)은 그대로, 예전 '👍 N' 만 숫자로 정리 */
      if(lkEl){ var curLk = String(lkEl.textContent || ''); if(curLk.indexOf('👍') >= 0 || curLk.indexOf('♡') >= 0){ var mm = curLk.match(/[0-9]+/); var nt = (mm ? mm[0] : '0'); if(lkEl.textContent !== nt) lkEl.textContent = nt; } }
      /* 썸네일(사진 있을 때만) */
      var img = qs('img.v312CommPhoto', art);
      if(img && !img.closest('.v329thumb')){
        var tw = document.createElement('div'); tw.className = 'v329thumb';
        img.parentNode.insertBefore(tw, img); tw.appendChild(img);
      }
    }catch(e){}
  }
  function decorateBoard(panelId, kind, listId){
    try{
      var panel = el(panelId); if(!panel) return;
      if(!panel.classList.contains('v329board')) panel.classList.add('v329board');
      var ph = qs('.v276ph', panel);
      var wb = el('v307WriteBtn-' + (kind === 'diary' ? 'share' : kind));   /* v332: 일기 칸 버튼 id 는 v307WriteBtn-share — [📝 내 글][✏️ 글쓰기] 순서 통일 */
      var myBtn = ph ? qs('.v328MyBtn', ph) : null;
      if(myBtn){
        var mt = T('myPostsShort');
        if(myBtn.textContent !== mt) myBtn.textContent = mt;
        if(myBtn.getAttribute('aria-label') !== T('myPostsAria')) myBtn.setAttribute('aria-label', T('myPostsAria'));
        if(!myBtn.classList.contains('v329MineBtn')) myBtn.classList.add('v329MineBtn');
        if(wb && myBtn.nextElementSibling !== wb && wb.parentNode === ph) ph.insertBefore(myBtn, wb);
      }
      var box = el('v312Tools-' + kind);
      if(box){
        if(!qs('.v329SearchBtn', box)){
          var sb = document.createElement('button'); sb.type = 'button'; sb.className = 'v329SearchBtn'; sb.textContent = '🔍';
          sb.setAttribute('aria-label', T('search')); sb.title = T('search');
          box.appendChild(sb);
          on(sb, 'click', function(ev){
            try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
            try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
            var op = !box.classList.contains('v329searchOpen');
            box.classList.toggle('v329searchOpen', op);
            sb.classList.toggle('on', op);
            var inp = qs('.v312Q', box);
            if(op && inp){ try{ inp.placeholder = T('searchPh'); inp.focus(); }catch(e2){} }
            if(!op && inp){ try{ inp.value = ''; inp.dispatchEvent(new Event('input', { bubbles:true })); }catch(e3){} }
          });
        }
        var inp2 = qs('.v312Q', box);
        if(inp2 && !inp2.__v329blur){ inp2.__v329blur = true; on(inp2, 'blur', function(){ setTimeout(function(){ if(!String(inp2.value || '').trim()){ box.classList.remove('v329searchOpen'); var b2 = qs('.v329SearchBtn', box); if(b2) b2.classList.remove('on'); } }, 180); }); }
      }
      if(!qs('.v329Fab', panel)){
        var fab = document.createElement('button'); fab.type = 'button'; fab.className = 'v329Fab'; fab.textContent = '+';
        fab.setAttribute('aria-label', T('writeFab')); fab.title = T('writeFab');
        (function(kd){ on(fab, 'click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} openComposer(kd); }); })(kind);
        panel.appendChild(fab);
      }
      var list = el(listId);
      if(list){ var arts = qsa('article.v276post', list); for(var i = 0; i < arts.length; i++) decorateRow(arts[i]); }
    }catch(e){}
  }

  /* 내 글 버튼 토글(전체 버튼을 숨겼으니 내 글을 다시 누르면 꺼지게) */
  try{
    document.addEventListener('click', function(ev){
      var b = closest(ev && ev.target, '.v329MineBtn'); if(!b) return;
      var panel = closest(b, '.v276panel'); if(!panel) { panel = closest(b, '[id$="Panel"]'); }
      var kind = '';
      if(panel){ if(panel.id === 'v276QaPanel') kind = 'qa'; else if(panel.id === 'v276BoardPanel') kind = 'board'; else if(panel.id === 'v276SharePanel') kind = 'diary'; }
      if(!kind) return;
      var onNow = (b.classList && b.classList.contains('on')) || b.getAttribute('aria-pressed') === 'true';
      if(!onNow) return;              /* 꺼져 있으면 v328 기본 동작(켜기)에 맡긴다 */
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
      var box = el('v312Tools-' + kind);
      var allBtn = box && qs('[data-v312-mine="0"]', box);
      if(allBtn){ try{ allBtn.click(); }catch(e2){} }
      setTimeout(function(){ try{ window.jb328 && window.jb328.decorate && window.jb328.decorate(); }catch(e3){} }, 60);
    }, true);
  }catch(e){}

  /* 🤝 동행·번개 모달 — 설명 한 줄 숨김 · 내 글/글쓰기 헤더로 · 🔍 검색 · + 플로팅 */
  var meetQ = '';
  function meetSearchApply(){
    try{
      var m = el('v306MeetModal'); if(!m) return;
      var cards = qsa('#v306MeetList .v306room', m);
      var q = String(meetQ || '').trim().toLowerCase();
      for(var i = 0; i < cards.length; i++){
        var t = String(cards[i].textContent || '').toLowerCase();
        try{ cards[i].style.display = (q && t.indexOf(q) < 0) ? 'none' : ''; }catch(e0){}
      }
    }catch(e){}
  }
  function decorateMeet(){
    try{
      var m = el('v306MeetModal'); if(!m || m.hidden) return;
      if(!m.classList.contains('v329meet')) m.classList.add('v329meet');
      var bar = el('v328MeetBar');
      var head = qs('.v306head', m);
      if(bar && head && bar.parentNode !== head){
        var x = qs('.v306x', head);
        head.insertBefore(bar, x || null);
        bar.style.marginLeft = 'auto';
      }
      if(bar){
        var mb = el('v328MeetMine'), wb2 = el('v328MeetWrite');
        var mt2 = T('myPostsShort'), wt2 = T('writeFab');
        if(mb && mb.textContent !== mt2) mb.textContent = mt2;
        if(wb2 && wb2.textContent !== wt2 && false){ wb2.textContent = wt2; }
        /* v332: [📝 내 글][✏️ 글쓰기] 순서로 통일 */
        if(mb && wb2 && mb.nextElementSibling !== wb2){ try{ bar.insertBefore(wb2, mb.nextSibling); }catch(eOrd){} }
      }
      /* 내 글 토글(v328MeetMine) 은 v328 자체 토글이라 그대로 둔다 */
      var row = qs('.v306row', m);
      if(row && !el('v329MeetSearchWrap')){
        var wrap = document.createElement('div'); wrap.id = 'v329MeetSearchWrap';
        wrap.innerHTML = '<button type="button" class="v329SearchBtn" id="v329MeetSearchBtn" aria-label="' + T('search') + '">🔍</button>'
          + '<input type="text" id="v329MeetSearch" placeholder="' + T('searchPh') + '" autocomplete="off" hidden>';
        row.parentNode.insertBefore(wrap, row.nextSibling);
        on(el('v329MeetSearchBtn'), 'click', function(ev){
          var inp = el('v329MeetSearch'); if(!inp) return;
          var show = inp.hidden;
          inp.hidden = !show;
          if(show){ try{ inp.focus(); }catch(e0){} } else { inp.value = ''; meetQ = ''; meetSearchApply(); }
        });
        on(el('v329MeetSearch'), 'input', function(){ meetQ = String(this.value || ''); meetSearchApply(); });
      }
      if(!m.querySelector('.v329Fab')){
        var fab = document.createElement('button'); fab.type = 'button'; fab.className = 'v329Fab v329FabMeet'; fab.textContent = '+';
        fab.setAttribute('aria-label', T('writeFab')); fab.title = T('writeFab');
        on(fab, 'click', function(){ var b = qs('[data-v306-act="meet-create"]', m); if(b && b.click) b.click(); });
        var card = qs('.v306card', m); if(card) card.appendChild(fab);
      }
      if(meetQ) meetSearchApply();
    }catch(e){}
  }

  /* ---------- ⑥ 출국 준비 서류 5번 비자·전자 허가 기본 접힘 ---------- */
  function foldStep5(root){
    var mains = qsa('[data-v238-step="5"] .v238stepmain', root);
    for(var i = 0; i < mains.length; i++){
      var m = mains[i];
      var head = qs('.v238stephead', m);
      var body = qs('.v329foldBody', m);
      if(!head) continue;
      if(!body){
        body = document.createElement('div'); body.className = 'v329foldBody'; body.hidden = true;
        var kids = Array.prototype.slice.call(m.children);
        for(var k = 0; k < kids.length; k++){ if(kids[k] !== head) body.appendChild(kids[k]); }
        m.appendChild(body);
        var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'v329foldBtn';
        btn.setAttribute('aria-expanded', 'false');
        btn.textContent = T('foldOpen');
        m.insertBefore(btn, body);
        on(btn, 'click', function(e){
          var b2 = e.currentTarget, bd = qs('.v329foldBody', b2.parentNode);
          if(!bd) return;
          var open = bd.hidden;
          bd.hidden = !open;
          b2.classList.toggle('open', open);
          b2.setAttribute('aria-expanded', open ? 'true' : 'false');
          b2.textContent = open ? T('foldClose') : T('foldOpen');
        });
      } else {
        /* 늦게 붙는 v310AllViewBtn · v310VisaHint 는 접힌 몸통 안으로 */
        var extra = qs('.v310AllViewBtn', m), hint = qs('.v310VisaHint', m);
        if(extra && extra.parentNode === m) body.appendChild(extra);
        if(hint && hint.parentNode === m) body.appendChild(hint);
        var fb = qs('.v329foldBtn', m);
        if(fb){ var want = body.hidden ? T('foldOpen') : T('foldClose'); if(fb.textContent !== want) fb.textContent = want; }
      }
    }
  }
  function decoratePrep(){
    try{ var a = el('v238PreTripList'); if(a) foldStep5(a); }catch(e0){}
    try{ var b = el('v205PrepSteps'); if(b) foldStep5(b); }catch(e1){}
  }

  /* ---------- tick ---------- */
  function tick(){
    if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v329Tick')) return;
    try{ headerLayout(); }catch(e0){}
    try{ pocketPaint(); }catch(e1){}
    try{
      var cm = el('v276CommModal');
      if(cm && !cm.hidden){ for(var i = 0; i < BOARDS.length; i++) decorateBoard(BOARDS[i][0], BOARDS[i][1], BOARDS[i][2]); }
    }catch(e2){}
    try{ decorateMeet(); }catch(e3){}
    try{ decoratePrep(); }catch(e4){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    tick();
    try{ setInterval(tick, 1200); }catch(e1){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb329 = {
        version: 329, i18n: V329_T, T: T, t: T, lang: v329Lang,
        headerLayout: headerLayout, pocketPaint: pocketPaint, decorate: tick,
        step5Fold: decoratePrep
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
