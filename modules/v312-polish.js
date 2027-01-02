/* =====================================================================
   v312 ✨ June bee v312 — 커뮤니티 · 여행자 보드 · 🤝 동행·번개 실시간 채팅(chat.html)

   index.html 크기 한도(4,290,000 B) 때문에 새 UI·로직은 이 모듈 하나에 모은다.
   C1  📔 일기·코스 공유 사진 1장 첨부(가로 800px 이하 자동 축소 · 미리보기 · 빼기)
   C2  🗺️ 여행자 보드 날짜 기본값 오늘(YYYY-MM-DD)
   C3  🗺️ 여행자 보드 나갔다 재진입 시 게시글 목록 화면으로 초기화
   C4  🟢 커뮤니티 서버 연결됨 배지 중복(2회) → 1개만
   C5  댓글 등록 버튼 2줄 줄바꿈 수정 (white-space:nowrap · flex-shrink:0)
   C6  본인 글 🗑️ 삭제 버튼 미노출 수정 (ah 정규화 + 닉네임/id 보조기록 + 403 안내)
   C7  커뮤니티 내 글 모아보기 필터 + 키워드 검색
   (C8~C15 는 🤝 동행·번개 전용 chat.html)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V312_T = {
    all:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todos', ru:'Все'},
    mine:{ko:'내 글', en:'My posts', ja:'自分の投稿', zh:'我的帖子', th:'โพสต์ของฉัน', vi:'Bài của tôi', es:'Mis posts', ru:'Мои сообщения'},
    searchPh:{ko:'검색 (제목·내용·닉네임)', en:'Search (title, text, nickname)', ja:'検索（タイトル・本文・ニックネーム）', zh:'搜索（标题·内容·昵称）', th:'ค้นหา (หัวข้อ เนื้อหา ชื่อเล่น)', vi:'Tìm (tiêu đề, nội dung, biệt danh)', es:'Buscar (título, texto, apodo)', ru:'Поиск (заголовок, текст, никнейм)'},
    filterEmpty:{ko:'조건에 맞는 글이 없어요', en:'No posts match', ja:'条件に合う投稿がありません', zh:'没有符合条件的帖子', th:'ไม่มีโพสต์ที่ตรงเงื่อนไข', vi:'Không có bài phù hợp', es:'No hay publicaciones que coincidan', ru:'Ни одно сообщение не соответствует'},
    del:{ko:'삭제', en:'Delete', ja:'削除', zh:'删除', th:'ลบ', vi:'Xóa', es:'Eliminar', ru:'Удалить'},
    cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar', ru:'Отмена'},
    delConfirmTitle:{ko:'이 글을 삭제할까요?', en:'Delete this post?', ja:'この投稿を削除しますか？', zh:'要删除这篇帖子吗？', th:'ลบโพสต์นี้หรือไม่?', vi:'Xóa bài đăng này?', es:'¿Eliminar esta publicación?', ru:'Удалить этот пост?'},
    delConfirmBody:{ko:'삭제한 글은 되돌릴 수 없어요.', en:'Deleted posts cannot be restored.', ja:'削除した投稿は元に戻せません。', zh:'删除后无法恢复。', th:'โพสต์ที่ลบแล้วกู้คืนไม่ได้', vi:'Bài đã xóa không thể khôi phục.', es:'Las publicaciones eliminadas no se pueden recuperar.', ru:'Удаленные посты не подлежат восстановлению.'},
    delDone:{ko:'삭제했어요', en:'Deleted', ja:'削除しました', zh:'已删除', th:'ลบแล้ว', vi:'Đã xóa', es:'Eliminado', ru:'Удалено'},
    delOther:{ko:'다른 기기에서 작성된 글이라 삭제할 수 없어요', en:'This post was written on another device, so it cannot be deleted here', ja:'別の端末で書いた投稿のため削除できません', zh:'这篇帖子是在其他设备上发布的，无法删除', th:'โพสต์นี้เขียนจากอุปกรณ์อื่น จึงลบไม่ได้', vi:'Bài này được viết từ thiết bị khác nên không thể xóa', es:'Esta publicación se escribió en otro dispositivo y no se puede eliminar', ru:'Этот пост написан на другом устройстве, поэтому здесь его нельзя удалить.'},
    delFail:{ko:'삭제하지 못했어요', en:'Could not delete', ja:'削除できませんでした', zh:'删除失败', th:'ลบไม่สำเร็จ', vi:'Không thể xóa', es:'No se pudo eliminar', ru:'Не удалось удалить'},
    delPending:{ko:'서버 삭제 기능은 준비 중이에요 — 내 기기에서만 지웠어요', en:'Server delete is not ready yet — removed on this device only', ja:'サーバー削除は準備中です — この端末からのみ削除しました', zh:'服务器删除功能尚未准备好 — 仅在此设备上移除了', th:'ระบบลบบนเซิร์ฟเวอร์ยังไม่พร้อม — ลบเฉพาะในเครื่องนี้แล้ว', vi:'Tính năng xóa trên máy chủ chưa sẵn sàng — chỉ xóa trên thiết bị này', es:'La opción de borrar en el servidor aún no está lista — se eliminó solo en este dispositivo', ru:'Удаление сервера еще не готово — удалено только на этом устройстве.'},
    photoAdd:{ko:'사진 1장 첨부', en:'Add one photo', ja:'写真を1枚添付', zh:'添加一张照片', th:'แนบรูป 1 รูป', vi:'Đính kèm 1 ảnh', es:'Añadir una foto', ru:'Добавить одну фотографию'},
    photoRemove:{ko:'✕ 사진 빼기', en:'✕ Remove photo', ja:'✕ 写真を外す', zh:'✕ 移除照片', th:'✕ เอารูปออก', vi:'✕ Bỏ ảnh', es:'✕ Quitar foto', ru:'✕ Удалить фото'},
    photoInfo:{ko:'✓ {kb}KB · 가로 {w}px', en:'✓ {kb}KB · {w}px wide', ja:'✓ {kb}KB · 横幅 {w}px', zh:'✓ {kb}KB · 宽 {w}px', th:'✓ {kb}KB · กว้าง {w}px', vi:'✓ {kb}KB · rộng {w}px', es:'✓ {kb}KB · {w}px de ancho', ru:'✓ {kb}КБ · {w}px в ширину'},
    photoFail:{ko:'사진을 읽지 못했어요 · 다른 사진으로 해 보세요', en:'Could not read the photo · try another one', ja:'写真を読み込めませんでした · 別の写真で試してください', zh:'无法读取照片 · 请换一张试试', th:'อ่านรูปไม่สำเร็จ · ลองรูปอื่น', vi:'Không đọc được ảnh · hãy thử ảnh khác', es:'No se pudo leer la foto · prueba con otra', ru:'Не удалось прочитать фото · попробуйте другое'},
    photoSkipped:{ko:'사진은 너무 커서 빼고 글만 올렸어요', en:'The photo was too large, so the post was shared without it', ja:'写真が大きすぎるため、写真なしで投稿しました', zh:'照片过大，已不带照片发布', th:'รูปใหญ่เกินไป จึงโพสต์โดยไม่มีรูป', vi:'Ảnh quá lớn nên bài được đăng không kèm ảnh', es:'La foto era demasiado grande y se publicó sin ella', ru:'Фотография была слишком большой, поэтому пост был опубликован без нее.'},
    photoHint:{ko:'사진 1장은 가로 800px 이하로 자동으로 줄여 올라가요', en:'One photo is resized to 800px wide or less automatically', ja:'写真1枚は自動的に横幅800px以下に縮小されます', zh:'一张照片会自动缩小到宽800px以下', th:'รูป 1 รูปจะถูกย่อให้กว้างไม่เกิน 800px อัตโนมัติ', vi:'Ảnh 1 tấm tự động thu còn rộng tối đa 800px', es:'Una foto se reduce sola a 800 px de ancho o menos', ru:'Ширина одной фотографии автоматически изменяется до 800 пикселей или меньше.'},
    diaryShared:{ko:'일기 공유에 게시되었습니다', en:'Posted to Diary & course share', ja:'日記共有に投稿しました', zh:'已发布到日记·路线分享', th:'โพสต์ไปยังแชร์ไดอารี่แล้ว', vi:'Đã đăng vào mục chia sẻ nhật ký', es:'Publicado en Diarios y rutas', ru:'Опубликовано в Дневник и поделиться курсом'},
    diaryNeedContent:{ko:'공유할 일기 내용이 없어요', en:'There is no diary content to share', ja:'共有する日記の内容がありません', zh:'没有可分享的日记内容', th:'ไม่มีเนื้อหาไดอารี่ที่จะแชร์', vi:'Không có nội dung nhật ký để chia sẻ', es:'No hay contenido del diario para compartir', ru:'Нет дневника, которым можно было бы поделиться'},
    diaryShareFail:{ko:'일기 공유에 게시하지 못했어요', en:'Could not post to Diary & course share', ja:'日記共有に投稿できませんでした', zh:'发布到日记·路线分享失败', th:'โพสต์ไปยังแชร์ไดอารี่ไม่สำเร็จ', vi:'Không thể đăng vào mục chia sẻ nhật ký', es:'No se pudo publicar en Diarios y rutas', ru:'Не удалось опубликовать сообщение в дневнике и поделиться курсом.'},
    saveDone:{ko:'📥 사진첩에 저장했어요', en:'📥 Saved to your gallery', ja:'📥 ギャラリーに保存しました', zh:'📥 已保存到相册', th:'📥 บันทึกลงอัลบั้มแล้ว', vi:'📥 Đã lưu vào thư viện ảnh', es:'📥 Guardado en la galería', ru:'📥 Сохранено в вашей галерее.'},
    saveFail:{ko:'저장하지 못했어요', en:'Could not save', ja:'保存できませんでした', zh:'保存失败', th:'บันทึกไม่สำเร็จ', vi:'Không thể lưu', es:'No se pudo guardar', ru:'Не удалось сохранить'}
  };
  function v312Lang(){
    try{
      var l = String((typeof uiLang !== 'undefined' && uiLang) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko');
      if(l.indexOf('zh') === 0) l = 'zh';
      if(LANGS.indexOf(l) < 0) l = 'en';
      return l;
    }catch(e){ return 'ko'; }
  }
  function v312T(k, vars){
    var row = V312_T[k] || {};
    var s = String(row[v312Lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function v312Esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\"/g, '&quot;'); }
  function v312El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v312On(el, ev, fn, opt){ try{ if(el && el.addEventListener) el.addEventListener(ev, fn, opt || false); }catch(e){} }
  function v312Closest(node, sel){
    var n = node, d = 0;
    while(n && d < 16){
      try{
        if(n.nodeType === 1){
          if(n.msMatchesSelector ? n.msMatchesSelector(sel) : (n.matches ? n.matches(sel) : false)) return n;
        }
      }catch(e){}
      n = n.parentNode; d++;
    }
    return null;
  }
  function v312Toast(m){
    var msg = String(m == null ? '' : m).trim(); if(!msg) return false;
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return true; } }catch(e0){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    try{
      var t = v312El('toast'); if(!t) return false;
      t.textContent = msg; t.classList.add('on'); clearTimeout(t._t312);
      t._t312 = setTimeout(function(){ try{ t.classList.remove('on'); }catch(e2){} }, 2400);
      return true;
    }catch(e3){ return false; }
  }
  function v312Pad2(n){ return (n < 10 ? '0' : '') + n; }
  function v312TodayStr(){
    try{ var d = new Date(); return d.getFullYear() + '-' + v312Pad2(d.getMonth() + 1) + '-' + v312Pad2(d.getDate()); }catch(e){ return ''; }
  }
  function v312NormAh(s){ return String(s == null ? '' : s).replace(/\s+/g, '').toLowerCase(); }
  function v312jb(){ try{ return window.jb276 || null; }catch(e){ return null; } }
  /* v354: jb276.state 는 객체인데 함수처럼 불러(j.state()) TypeError → try/catch 가 삼켜 '아무 일도 안 하던' 버그 수정 (객체·함수 둘 다 허용) */
  function v312St(j){
    try{ var s = j && j.state; if(typeof s === 'function') return s(); if(s && typeof s === 'object') return s; }catch(e){}
    return null;
  }
  function v312V276Text(key){
    try{
      var j = v312jb(); var row = j && j.i18n ? j.i18n[key] : null;
      if(!row) return '';
      return String(row[v312Lang()] || row.en || row.ko || '');
    }catch(e){ return ''; }
  }

  /* ===================== CSS ===================== */
  var V312_CSS = ''
    /* C5 댓글 등록 버튼 2줄 줄바꿈 방지 */
    + '.v276replyBox{display:flex;gap:5px;align-items:center;margin-top:3px}'
    + '.v276replyBox .v276replyIn{flex:1 1 auto;min-width:0}'
    + '.v276replyBox .v276btn,.v276replyBox [data-v276-reply-send],#v307DetailBody [data-v276-reply-send]{white-space:nowrap;flex:0 0 auto;flex-shrink:0;min-width:auto;word-break:keep-all}'
    /* C1 사진 첨부 UI */
    + '.v312PhotoWrap{display:none;flex-direction:column;gap:6px;margin:2px 0 4px}'
    + '#v276SharePanel.v307-open .v312PhotoWrap{display:flex}'
    + '.v312PhotoRow{display:flex;align-items:center;gap:7px;flex-wrap:wrap}'
    + '.v312PhotoBtn{min-height:36px;padding:5px 11px;border:1.5px dashed var(--line);border-radius:10px;background:var(--bg);color:var(--accent-ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}'
    + '.v312PhotoInfo{font-size:10.5px;font-weight:800;color:var(--sub)}'
    + '.v312PhotoPrev{display:flex;align-items:flex-start;gap:8px}'
    + '.v312PhotoPrev[hidden]{display:none !important}'
    + '.v312PhotoPrev img{display:block;max-width:130px;max-height:96px;border-radius:10px;object-fit:cover;border:1.5px solid var(--line);background:var(--fill)}'
    + '.v312PhotoDel{min-height:32px;padding:4px 9px;border:1.5px solid #ef4444;border-radius:9px;background:transparent;color:#ef4444;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}'
    + '.v312PhotoHint{margin:0;font-size:10.5px;font-weight:800;color:var(--sub);line-height:1.4}'
    /* 게시글 사진 표시 */
    + '.v312CommPhoto{display:block;width:100%;max-height:250px;margin:2px 0 4px;border-radius:12px;object-fit:cover;border:1.5px solid var(--line);background:var(--fill)}'
    + '.v276post.v307row .v312CommPhoto{max-height:120px}'
    /* C7 내 글 필터 + 검색 */
    + '.v312Tools{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:2px 0 4px}'
    + '.v312Fbtn{min-height:32px;padding:5px 11px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--sub);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}'
    + '.v312Fbtn.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
    + '.v312Q{flex:1 1 120px;min-width:90px;min-height:34px;padding:6px 10px;border:1.5px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font-family:inherit;font-size:12px;font-weight:700;outline:none;box-sizing:border-box}'
    + '.v312Fempty{margin:10px 0;font-size:12px;font-weight:800;color:var(--sub);text-align:center;line-height:1.5}'
    + '.v312Fempty[hidden]{display:none !important}'
    /* C6 목록 행 삭제 버튼 */
    + '.v307rowMeta .v312RowDel{margin-left:auto}'
    /* 확인 모달 */
    + '#v312Confirm{position:fixed;inset:0;z-index:2350;display:flex;align-items:center;justify-content:center;background:rgba(8,12,22,.5);padding:12px;box-sizing:border-box}'
    + '#v312Confirm[hidden]{display:none !important}'
    + '#v312Confirm .v312Cbox{width:min(420px,100%);background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:16px;box-sizing:border-box;box-shadow:0 20px 50px rgba(8,12,22,.35)}'
    + '#v312Confirm h3{margin:0 0 6px;font-size:15px;font-weight:900;color:var(--ink)}'
    + '#v312Confirm p{margin:0 0 12px;font-size:12.5px;font-weight:700;color:var(--sub);line-height:1.5}'
    + '#v312Confirm .v312Cbtns{display:flex;gap:8px}'
    + '#v312Confirm button{flex:1 1 0;min-height:44px;border:1.5px solid var(--line);border-radius:13px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}'
    + '#v312Confirm button.danger{border:0;background:#dc2626;color:#fff}'
    /* C16 하단 빈 파란 지도 제거 */
    + '#v265DiaryMapBox,.v265dMapBox{display:none !important}'
    + '/* ==== /v312 ==== */';
  function v312InjectCss(){
    try{
      if(document.getElementById('v312Css')) return;
      var st = document.createElement('style'); st.id = 'v312Css'; st.textContent = V312_CSS;
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ===================== 공용 저장소 ===================== */
  var K_PHOTO = 'jb312_comm_photo_v1';
  var K_MINE = 'jb312_my_posts_v1';
  var v312Photo = '';       /* C1 현재 첨부 사진 data URL */
  var v312PhotoBytes = 0;
  var v312PhotoW = 0;
  function v312JsonGet(key){
    try{ var raw = localStorage.getItem(key); var o = raw ? JSON.parse(raw) : null; return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function v312JsonSet(key, o){
    try{ localStorage.setItem(key, JSON.stringify(o || {})); return true; }catch(e){ return false; }
  }
  function v312PhotoCache(){ return v312JsonGet(K_PHOTO); }
  function v312PhotoCacheSet(id, url){
    if(!id || !url) return;
    var o = v312PhotoCache(); o[String(id)] = String(url);
    var keys = Object.keys(o);
    if(keys.length > 30){ for(var i = 0; i < keys.length - 30; i++) delete o[keys[i]]; }
    v312JsonSet(K_PHOTO, o);
  }
  function v312PhotoCacheDel(id){
    var o = v312PhotoCache(); if(o[String(id)]){ delete o[String(id)]; v312JsonSet(K_PHOTO, o); }
  }
  function v312MyPosts(){ return v312JsonGet(K_MINE); }
  function v312RememberMyPost(id, nick){
    if(!id) return;
    var o = v312MyPosts();
    o[String(id)] = String(nick || '');
    var keys = Object.keys(o);
    if(keys.length > 100){ for(var i = 0; i < keys.length - 100; i++) delete o[keys[i]]; }
    v312JsonSet(K_MINE, o);
  }
  function v312ForgetMyPost(id){ var o = v312MyPosts(); if(o[String(id)]){ delete o[String(id)]; v312JsonSet(K_MINE, o); } }

  function v312FindItem(kind, id){
    try{
      var j = v312jb(); if(!j || !id) return null;
      var st = v312St(j);
      var srv = (st && st.items && st.items[kind]) ? st.items[kind] : [];
      for(var i = 0; i < srv.length; i++){ if(srv[i] && String(srv[i].id) === String(id)) return srv[i]; }
      var lo = j.localLoad ? j.localLoad() : null;
      var loc = (lo && lo[kind]) ? lo[kind] : [];
      for(var k = 0; k < loc.length; k++){ if(loc[k] && String(loc[k].id) === String(id)) return loc[k]; }
      if(kind === 'diary'){
        var brr = (st && st.items && st.items.board) ? st.items.board : [];
        for(var b = 0; b < brr.length; b++){ if(brr[b] && String(brr[b].id) === String(id)) return brr[b]; }
        var lqa = (lo && (lo.board || []).concat(lo.qa || [])) ? (lo.board || []).concat(lo.qa || []) : [];
        for(var q = 0; q < lqa.length; q++){ if(lqa[q] && String(lqa[q].id) === String(id)) return lqa[q]; }
      }
    }catch(e){}
    return null;
  }
  function v312KindOfFeed(el){
    if(!el) return '';
    if(el.id === 'v276QaList') return 'qa';
    if(el.id === 'v276DiaryList' || el.id === 'v276BestList') return 'diary';
    if(el.id === 'v276BoardList') return 'board';
    return '';
  }
  function v312ListId(kind){ return kind === 'qa' ? 'v276QaList' : (kind === 'diary' ? 'v276DiaryList' : 'v276BoardList'); }
  function v312KindOfArticle(art){
    var host = v312Closest(art, '.v276feed');
    var k = v312KindOfFeed(host);
    if(k) return k;
    var ov = v312Closest(art, '#v307PostDetail');
    if(ov){ var kk = String(ov.getAttribute('data-v307-kind') || ov.getAttribute('data-v312-kind') || ''); if(kk) return kk; }
    return '';
  }
  function v312KindOfDel(el, id){
    var ov = v312Closest(el, '#v307PostDetail');
    if(ov){ var kk = String(ov.getAttribute('data-v307-kind') || ov.getAttribute('data-v312-kind') || ''); if(kk) return kk; }
    var arts = ['diary', 'board', 'qa'];
    for(var i = 0; i < arts.length; i++){
      var list = v312El(v312ListId(arts[i]));
      if(list && list.querySelector){
        try{ if(list.querySelector('article.v276post[data-v276-post="' + String(id).replace(/"/g, '') + '"]')) return arts[i]; }catch(e){}
      }
    }
    var j = v312jb(); var stp0 = v312St(j); var pnl = stp0 ? stp0.panel : '';
    if(pnl === 'board' || pnl === 'qa' || pnl === 'share' || pnl === 'best') return pnl === 'board' ? 'board' : (pnl === 'qa' ? 'qa' : 'diary');
    return 'board';
  }
  /* 본인 글 판별 — ah 정규화 + 로컬 작성 기록(id/nick) + 닉네임 보조 */
  function v312IsMine(art){
    try{
      if(!art) return false;
      var j = v312jb(); if(!j) return false;
      var id = String(art.getAttribute ? (art.getAttribute('data-v276-post') || '') : '');
      var kind = v312KindOfArticle(art) || '';
      var b = art.querySelector ? art.querySelector('[data-v276-block]') : null;
      var ah = b && b.getAttribute ? String(b.getAttribute('data-v276-block') || '') : '';
      if(!ah && art.getAttribute) ah = String(art.getAttribute('data-v276-ah') || '');
      var item = id ? v312FindItem(kind, id) : null;
      if(!ah && item && item.ah) ah = String(item.ah || '');
      var myAh = '';
      try{ myAh = (typeof j.ah === 'function') ? String(j.ah() || '') : ''; }catch(e0){}
      ah = v312NormAh(ah); myAh = v312NormAh(myAh);
      if(ah && myAh && ah === myAh) return true;
      var reg = v312MyPosts();
      if(id && reg[id] != null) return true;
      var myNick = '';
      try{ myNick = (typeof j.nickLoad === 'function') ? String(j.nickLoad() || '').trim() : ''; }catch(e1){}
      var nickEl = art.querySelector ? art.querySelector('.v276postMe') : null;
      var nick = nickEl ? String(nickEl.textContent || '').trim() : '';
      if(!nick && item && item.nick) nick = String(item.nick || '').trim();
      if(myNick && nick && nick.toLowerCase() === myNick.toLowerCase()) return true;
      return false;
    }catch(e){ return false; }
  }
  function v312PostPhoto(art, kind){
    try{
      var id = String(art.getAttribute ? (art.getAttribute('data-v276-post') || '') : '');
      if(!id) return '';
      var item = v312FindItem(kind, id);
      var p = '';
      if(item) p = String(item.photo || item.photoData || item.photoUrl || '');
      if(!p){ var cache = v312PhotoCache(); p = String(cache[id] || ''); }
      if(!p) return '';
      if(p.indexOf('data:image/') === 0) return p;
      if(/^https:\/\/[^\s"'<>]+$/i.test(p)) return p;
      if(p.charAt(0) === '/') return 'https://june-bee-ai.junseongwon544.workers.dev' + p;
      return '';
    }catch(e){ return ''; }
  }

  /* ===================== C1 사진 압축 · 첨부 ===================== */
  function v312DataUrlBytes(dataUrl){
    var s = String(dataUrl == null ? '' : dataUrl);
    var i = s.indexOf(','); var b64 = (i >= 0) ? s.slice(i + 1) : s;
    var pad = 0;
    if(b64.charAt(b64.length - 1) === '=') pad++;
    if(b64.charAt(b64.length - 2) === '=') pad++;
    return Math.max(0, Math.floor(b64.length * 3 / 4) - pad);
  }
  /* 커뮤니티 글 본문 제한(요청 JSON 32,000자) 안에 들어가도록 가로 800px 이하 + 22,000자 이하 JPEG */
  function v312CompressPhoto(file, cb){
    try{
      if(typeof FileReader === 'undefined' || !file){ cb(null); return false; }
      var fr = new FileReader();
      fr.onload = function(){
        try{
          var img = new Image();
          img.onload = function(){
            try{
              var w0 = Number(img.naturalWidth || img.width) || 0, h0 = Number(img.naturalHeight || img.height) || 0;
              if(!w0 || !h0){ cb(null); return; }
              var widths = [800, 700, 600, 500, 420, 340, 280, 220], qs = [0.82, 0.72, 0.62, 0.52, 0.44, 0.36, 0.3, 0.26];
              var best = null;
              for(var wi = 0; wi < widths.length; wi++){
                var maxW = Math.min(800, widths[wi]);
                var scale = Math.min(1, maxW / w0);
                var w = Math.max(1, Math.round(w0 * scale)), h = Math.max(1, Math.round(h0 * scale));
                var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
                var cx = cv.getContext('2d'); if(!cx){ cb(null); return; }
                try{ cx.fillStyle = '#ffffff'; cx.fillRect(0, 0, w, h); }catch(eF){}
                cx.drawImage(img, 0, 0, w, h);
                for(var qi = 0; qi < qs.length; qi++){
                  var out = cv.toDataURL('image/jpeg', qs[qi]);
                  if(!out || out.indexOf('data:image/jpeg') !== 0) continue;
                  var bytes = v312DataUrlBytes(out);
                  if(!best || bytes < best.bytes) best = { dataUrl:out, bytes:bytes, w:w, h:h };
                  if(out.length <= 22000){ cb({ dataUrl:out, bytes:bytes, w:w, h:h }); return; }
                }
              }
              cb(best && best.dataUrl.length <= 60000 ? best : null);
            }catch(e2){ cb(null); }
          };
          img.onerror = function(){ cb(null); };
          img.src = String(fr.result || '');
        }catch(e3){ cb(null); }
      };
      fr.onerror = function(){ cb(null); };
      fr.readAsDataURL(file);
      return true;
    }catch(e4){ cb(null); return false; }
  }
  function v312PaintDiaryPhoto(){
    try{
      var pv = v312El('v312DiaryPhotoPrev'), im = v312El('v312DiaryPhotoImg'), inf = v312El('v312DiaryPhotoInfo');
      if(pv) pv.hidden = !v312Photo;
      if(im && v312Photo){ try{ im.src = v312Photo; }catch(e0){} }
      if(inf) inf.textContent = v312Photo ? v312T('photoInfo', { kb:Math.max(1, Math.round((v312PhotoBytes || 0) / 1024)), w:String(v312PhotoW || 0) }) : '';
    }catch(e){}
  }
  function v312ClearDiaryPhoto(){
    v312Photo = ''; v312PhotoBytes = 0; v312PhotoW = 0;
    try{ var pi = v312El('v312DiaryPhotoInput'); if(pi) pi.value = ''; }catch(e){}
    v312PaintDiaryPhoto();
  }
  function v312InjectDiaryPhotoUi(){
    try{
      var panel = v312El('v276SharePanel'); if(!panel) return false;
      if(v312El('v312DiaryPhotoWrap')) return true;
      var wrap = document.createElement('div'); wrap.id = 'v312DiaryPhotoWrap'; wrap.className = 'v312PhotoWrap';
      wrap.innerHTML = '<div class="v312PhotoRow">'
        + '<input type="file" id="v312DiaryPhotoInput" accept="image/*" hidden>'
        + '<button type="button" class="v312PhotoBtn" id="v312DiaryPhotoBtn">' + v312Esc(v312T('photoAdd')) + '</button>'
        + '<span class="v312PhotoInfo" id="v312DiaryPhotoInfo"></span>'
        + '</div>'
        + '<div class="v312PhotoPrev" id="v312DiaryPhotoPrev" hidden>'
        + '<img id="v312DiaryPhotoImg" alt="photo preview">'
        + '<button type="button" class="v312PhotoDel" id="v312DiaryPhotoDel">' + v312Esc(v312T('photoRemove')) + '</button>'
        + '</div>'
        + '<p class="v312PhotoHint">' + v312Esc(v312T('photoHint')) + '</p>';
      var body = v312El('v276DiaryBody');
      var anchor = body && body.parentNode ? body.parentNode : null;
      var daily = v312El('v276DiaryDaily');
      if(anchor && anchor.parentNode) anchor.parentNode.insertBefore(wrap, anchor.nextSibling);
      else if(daily && daily.parentNode) daily.parentNode.insertBefore(wrap, daily);
      else {
        var post = v312El('v276DiaryPost');
        if(post && post.parentNode) post.parentNode.insertBefore(wrap, post); else panel.appendChild(wrap);
      }
      var btn = v312El('v312DiaryPhotoBtn'), inp = v312El('v312DiaryPhotoInput'), del = v312El('v312DiaryPhotoDel');
      v312On(btn, 'click', function(){ if(inp) try{ inp.click(); }catch(e){} });
      v312On(del, 'click', function(){ v312ClearDiaryPhoto(); });
      v312On(inp, 'change', function(){
        var f = inp && inp.files && inp.files[0];
        try{ inp.value = ''; }catch(e0){}
        if(!f) return;
        v312CompressPhoto(f, function(res){
          if(!res || !res.dataUrl){ v312Toast(v312T('photoFail')); return; }
          v312Photo = res.dataUrl; v312PhotoBytes = res.bytes; v312PhotoW = res.w;
          v312PaintDiaryPhoto();
        });
      });
      v312PaintDiaryPhoto();
      return true;
    }catch(e){ return false; }
  }

  /* ===================== C1/C6/C7 커뮤니티 장식 ===================== */
  function v312EnsureDeleteButtons(art, kind, id){
    try{
      var delText = v312T('del');
      var acts = art.querySelector ? art.querySelector('.v276postActs') : null;
      if(acts && !acts.querySelector('[data-v307-del]')){
        var db = document.createElement('button'); db.type = 'button'; db.className = 'v307kdel';
        db.setAttribute('data-v307-del', id); db.setAttribute('data-v307-delkind', kind);
        db.setAttribute('data-v312-del', '1'); db.textContent = delText;
        acts.appendChild(db);
      }
      /* 목록 행(.v307row)에서도 보이게 .v307rowMeta 에 삭제 버튼 */
      var meta = art.querySelector ? art.querySelector('.v307rowMeta') : null;
      if(meta && !meta.querySelector('.v312RowDel')){
        var rb = document.createElement('button'); rb.type = 'button'; rb.className = 'v307kdel v312RowDel';
        rb.setAttribute('data-v307-del', id); rb.setAttribute('data-v307-delkind', kind);
        rb.setAttribute('data-v312-del', '1'); rb.textContent = delText;
        meta.appendChild(rb);
      }
    }catch(e){}
  }
  function v312DecorateArticle(art, kind){
    try{
      if(!art || !art.getAttribute) return;
      var id = String(art.getAttribute('data-v276-post') || '');
      if(!id) return;
      if(v312IsMine(art)){
        var nickEl = art.querySelector ? art.querySelector('.v276postMe') : null;
        var nick = nickEl ? String(nickEl.textContent || '').trim() : '';
        v312RememberMyPost(id, nick);
        v312EnsureDeleteButtons(art, kind, id);
      }
      /* 사진 표시 */
      if(!art.querySelector('.v312CommPhoto')){
        var src = v312PostPhoto(art, kind);
        if(src){
          var body = art.querySelector ? art.querySelector('.v276postBody') : null;
          var img = document.createElement('img');
          img.className = 'v312CommPhoto'; img.alt = ''; img.loading = 'lazy';
          img.setAttribute('referrerpolicy', 'no-referrer');
          img.onerror = function(){ try{ img.style.display = 'none'; }catch(e0){} };
          img.src = src;
          if(body && body.parentNode) body.parentNode.insertBefore(img, body.nextSibling);
          else { var ttl = art.querySelector ? art.querySelector('.v276postTtl') : null; if(ttl && ttl.parentNode) ttl.parentNode.insertBefore(img, ttl.nextSibling); else art.appendChild(img); }
        }
      }
    }catch(e){}
  }
  /* C7 필터·검색 상태 */
  var v312MineOnly = { diary:false, board:false, qa:false };
  var v312Q = { diary:'', board:'', qa:'' };
  function v312InjectTools(){
    try{
      var kinds = ['diary', 'board', 'qa'];
      for(var i = 0; i < kinds.length; i++){
        var kind = kinds[i], listId = v312ListId(kind);
        if(v312El('v312Tools-' + kind)) continue;
        var list = v312El(listId); if(!list || !list.parentNode) continue;
        var box = document.createElement('div'); box.id = 'v312Tools-' + kind; box.className = 'v312Tools';
        box.setAttribute('data-v312-tools', kind);
        box.innerHTML = '<button type="button" class="v312Fbtn on" data-v312-mine="0" data-v312-fkind="' + kind + '">' + v312Esc(v312T('all')) + '</button>'
          + '<button type="button" class="v312Fbtn" data-v312-mine="1" data-v312-fkind="' + kind + '">' + v312Esc(v312T('mine')) + '</button>'
          + '<input type="text" class="v312Q" data-v312-q="' + kind + '" maxlength="60" autocomplete="off" placeholder="' + v312Esc(v312T('searchPh')) + '">';
        list.parentNode.insertBefore(box, list);
        var note = document.createElement('p'); note.id = 'v312Empty-' + kind; note.className = 'v312Fempty'; note.hidden = true;
        note.textContent = v312T('filterEmpty');
        if(list.nextSibling) list.parentNode.insertBefore(note, list.nextSibling); else list.parentNode.appendChild(note);
      }
      return true;
    }catch(e){ return false; }
  }
  function v312ApplyFilter(kind){
    try{
      var list = v312El(v312ListId(kind)); if(!list || !list.querySelectorAll) return;
      var arts = list.querySelectorAll('article.v276post');
      var mineOnly = !!v312MineOnly[kind];
      var qv = String(v312Q[kind] || '').trim().toLowerCase();
      var shown = 0;
      for(var i = 0; i < arts.length; i++){
        var art = arts[i];
        var show = true;
        if(mineOnly) show = v312IsMine(art);
        if(show && qv){
          var tx = String(art.textContent || '').toLowerCase();
          show = tx.indexOf(qv) >= 0;
        }
        try{ art.style.display = show ? '' : 'none'; }catch(e0){}
        if(show) shown++;
      }
      var note = v312El('v312Empty-' + kind);
      if(note) note.hidden = !(arts.length > 0 && shown === 0);
      var box = v312El('v312Tools-' + kind);
      if(box && box.querySelectorAll){
        var btns = box.querySelectorAll('[data-v312-mine]');
        for(var k = 0; k < btns.length; k++){
          var on = (String(btns[k].getAttribute('data-v312-mine')) === '1') === mineOnly;
          try{ if(on) btns[k].classList.add('on'); else btns[k].classList.remove('on'); }catch(e1){}
        }
      }
    }catch(e){}
  }
  function v312DecorateComm(){
    try{
      var modal = v312El('v276CommModal');
      var detail = v312El('v307PostDetail');
      var modalVis = !!(modal && !modal.hidden);
      var detailVis = !!(detail && !detail.hidden);
      if(modalVis){
        var lists = [['v276DiaryList', 'diary'], ['v276BestList', 'diary'], ['v276BoardList', 'board'], ['v276QaList', 'qa']];
        for(var i = 0; i < lists.length; i++){
          var l = v312El(lists[i][0]); if(!l || !l.querySelectorAll) continue;
          var arr = l.querySelectorAll('article.v276post');
          for(var j = 0; j < arr.length; j++) v312DecorateArticle(arr[j], lists[i][1]);
        }
        v312ApplyFilter('diary'); v312ApplyFilter('board'); v312ApplyFilter('qa');
      }
      if(detailVis){
        var darts = detail.querySelectorAll ? detail.querySelectorAll('article.v276post') : [];
        for(var d = 0; d < darts.length; d++){
          var kd = v312KindOfArticle(darts[d]) || String(detail.getAttribute('data-v307-kind') || '') || 'board';
          v312DecorateArticle(darts[d], kd);
        }
      }
      v312DedupeBadges();
    }catch(e){}
  }
  /* C4 🟢 커뮤니티 서버 연결됨 배지 중복 제거 — 패널이 열리면 허브 배지는 숨기고
     그 패널의 배지 1개만 보이게 (작성칸이 접혀 v307 이 숨겨 둔 배지도 다시 보여 1개 유지) */
  function v312DedupeBadges(){
    try{
      var pairs = [['v276SharePanel', 'v276DiaryMode', 'v276SharePanel'], ['v276BoardPanel', 'v276BoardMode', 'v276BoardPanel'], ['v276QaPanel', 'v276QaMode', 'v276QaPanel']];
      var activePanel = '', activeMode = '';
      for(var i = 0; i < pairs.length; i++){
        var p = v312El(pairs[i][0]);
        if(p && !p.hidden){ activePanel = pairs[i][0]; activeMode = pairs[i][1]; break; }
      }
      var hub = v312El('v276HubMode');
      if(activePanel){
        if(hub && !hub.hidden) hub.hidden = true;
        for(var k = 0; k < pairs.length; k++){
          var m = v312El(pairs[k][1]); if(!m) continue;
          if(pairs[k][1] === activeMode){
            if(m.hidden) m.hidden = false;
            try{ if(m.style) m.style.display = ''; }catch(e0){}
          } else if(!m.hidden){ m.hidden = true; }
        }
      } else {
        for(var j = 0; j < pairs.length; j++){
          var m2 = v312El(pairs[j][1]); if(m2 && !m2.hidden) m2.hidden = true;
        }
        if(hub && hub.hidden && String(hub.textContent || '').trim()) hub.hidden = false;
      }
    }catch(e){}
  }

  /* ===================== C8/C10 앱 🤝 동행·번개 모달 정리 ===================== */
  function v312StripMeetCityAll(){
    try{
      var m = v312El('v306MeetModal'); if(!m || m.hidden) return;
      var btns = m.querySelectorAll ? m.querySelectorAll('[data-v306-act="meet-city"]') : [];
      for(var i = btns.length - 1; i >= 0; i--){ if(btns[i] && btns[i].parentNode) btns[i].parentNode.removeChild(btns[i]); }
      /* 방 카드에 👥 예상 인원 · 💸 예상 비용 칩 보강 */
      var cards = m.querySelectorAll ? m.querySelectorAll('#v306MeetList .v306room') : [];
      var st = null; try{ st = window.jb306 && window.jb306.state ? window.jb306.state() : null; }catch(eS){}
      var items = (st && st.items) || [];
      for(var c = 0; c < cards.length; c++){
        var card = cards[c], rid = String(card.getAttribute('data-v306-room') || '');
        var item = null;
        for(var j = 0; j < items.length; j++){ if(items[j] && String(items[j].id) === rid){ item = items[j]; break; } }
        if(!item) continue;
        var inf = v312RoomInfo(item);
        var row = card.querySelector ? card.querySelector('.v306rmeta') : null;
        if(!row) continue;
        if(inf.place && String(card.textContent || '').indexOf(inf.place) < 0) row.appendChild(v312Chip('📍 ' + inf.place));
        if(inf.meetAt && String(card.textContent || '').indexOf(inf.meetAt) < 0) row.appendChild(v312Chip('⏰ ' + inf.meetAt));
        if(inf.people && String(card.textContent || '').indexOf(inf.people) < 0) row.appendChild(v312Chip('👥 ' + inf.people));
        if(inf.cost && String(card.textContent || '').indexOf(inf.cost) < 0) row.appendChild(v312Chip('💸 ' + inf.cost));
      }
    }catch(e){}
  }
  function v312Chip(tx){ var s = document.createElement('span'); s.className = 'v306tag'; s.textContent = tx; return s; }
  function v312RoomInfo(r){
    r = r || {};
    var desc = String(r.desc || '');
    var people = String((r.people != null ? r.people : (r.maxPeople != null ? r.maxPeople : '')) || '').trim();
    var cost = String((r.cost != null ? r.cost : (r.budget != null ? r.budget : '')) || '').trim();
    var m1 = desc.match(/👥\s*([^·|\n]+)/); if(!people && m1) people = String(m1[1]).trim();
    var m2 = desc.match(/💸\s*([^·|\n]+)/); if(!cost && m2) cost = String(m2[1]).trim();
    return { place:String(r.place || '').trim(), meetAt:String(r.meetAt || '').trim(), people:people, cost:cost };
  }

  /* ===================== C2/C3 여행자 보드 ===================== */
  function v312BoardIsOpen(){
    var p = v312El('v276BoardPanel');
    return !!(p && !p.hidden);
  }
  function v312BoardEnsureDate(){
    try{
      var room = v312El('v276BoardRoom');
      if(room && !String(room.value || '').trim()) room.value = v312TodayStr();
    }catch(e){}
  }
  function v312BoardResetToFeed(clearDraft){
    try{
      var btn = v312El('v307WriteBtn-board');
      if(btn && btn.classList && btn.classList.contains('on')){
        try{ btn.click(); }catch(e0){}
      } else if(!btn){
        var ids = ['v276BoardMode', 'v276BoardWarn', 'v276BoardCity', 'v276BoardRoom', 'v276BoardTitle', 'v276BoardBody', 'v276BoardDaily', 'v276BoardPost'];
        for(var i = 0; i < ids.length; i++){
          var el = v312El(ids[i]); if(!el) continue;
          var n = el; var p = n.parentNode;
          if(p && p.classList && p.classList.contains('v276field')) n = p;
          try{ n.style.display = 'none'; }catch(e1){}
        }
        var panel = v312El('v276BoardPanel'); if(panel) try{ panel.classList.remove('v307-open'); }catch(e2){}
      }
      if(clearDraft){
        var ids2 = ['v276BoardTitle', 'v276BoardBody', 'v276BoardRoom'];
        for(var k = 0; k < ids2.length; k++){ var e = v312El(ids2[k]); if(e) e.value = ''; }
      }
    }catch(e){}
  }
  function v312BoardOnOpen(){
    v312BoardResetToFeed(true);
    v312BoardEnsureDate();
  }
  function v312BoardOnLeave(){
    if(v312BoardIsOpen()) return;
    v312BoardResetToFeed(false);
  }

  /* ===================== C6 삭제 확인 · DELETE ===================== */
  var v312DelCb = null;
  function v312ConfirmEl(){
    var m = v312El('v312Confirm');
    if(m) return m;
    m = document.createElement('div'); m.id = 'v312Confirm'; m.hidden = true;
    m.innerHTML = '<div class="v312Cbox" role="dialog" aria-modal="true"><h3 id="v312ConfirmT"></h3><p id="v312ConfirmB"></p>'
      + '<div class="v312Cbtns"><button type="button" id="v312ConfirmNo"></button><button type="button" class="danger" id="v312ConfirmOk"></button></div></div>';
    document.body.appendChild(m);
    v312On(v312El('v312ConfirmNo'), 'click', function(){ v312ConfirmClose(); });
    v312On(m, 'click', function(ev){ if(ev && ev.target === m) v312ConfirmClose(); });
    v312On(v312El('v312ConfirmOk'), 'click', function(){ var cb = v312DelCb; v312DelCb = null; v312ConfirmClose(); if(typeof cb === 'function'){ try{ cb(); }catch(e){} } });
    return m;
  }
  function v312ConfirmClose(){ var m = v312El('v312Confirm'); if(m) m.hidden = true; v312DelCb = null; }
  function v312AskDelete(kind, id){
    if(!id) return;
    var m = v312ConfirmEl(); if(!m){ v312DoDelete(kind, id); return; }
    v312El('v312ConfirmT').textContent = v312T('delConfirmTitle');
    v312El('v312ConfirmB').textContent = v312T('delConfirmBody');
    v312El('v312ConfirmOk').textContent = v312T('del');
    v312El('v312ConfirmNo').textContent = v312T('cancel');
    v312DelCb = function(){ v312DoDelete(kind, id); };
    m.hidden = false;
  }
  function v312RemoveLocal(kind, id){
    try{
      var j = v312jb(); if(!j || typeof j.localLoad !== 'function' || typeof j.localSave !== 'function') return false;
      var lo = j.localLoad(); var arr = (lo && lo[kind] && lo[kind].length) ? lo[kind] : [];
      var out = [], removed = false;
      for(var i = 0; i < arr.length; i++){ if(arr[i] && String(arr[i].id) === String(id)){ removed = true; continue; } out.push(arr[i]); }
      if(!removed) return false;
      lo[kind] = out; j.localSave(lo); return true;
    }catch(e){ return false; }
  }
  function v312DropState(kind, id){
    try{
      var j = v312jb(); var st = v312St(j);
      if(!st || !st.items || !st.items[kind]) return;
      var arr = st.items[kind], out = [];
      for(var i = 0; i < arr.length; i++){ if(arr[i] && String(arr[i].id) !== String(id)) out.push(arr[i]); }
      st.items[kind] = out;
    }catch(e){}
  }
  function v312RepaintComm(kind){
    try{
      var j = v312jb(); if(!j) return;
      if(kind === 'diary'){ if(typeof j.diaryLoad === 'function') j.diaryLoad(false); else if(typeof j.paintFeed === 'function') j.paintFeed('diary'); if(typeof j.bestPaint === 'function') j.bestPaint(); }
      else if(typeof j.paintFeed === 'function') j.paintFeed(kind);
    }catch(e){}
  }
  function v312CloseDetail(){
    try{ var ov = v312El('v307PostDetail'); if(ov) ov.hidden = true; }catch(e){}
  }
  function v312DoDelete(kind, id){
    if(!id || !kind) return false;
    var localRemoved = v312RemoveLocal(kind, id);
    v312PhotoCacheDel(id); v312ForgetMyPost(id);
    var j = v312jb();
    var base = ''; try{ base = String(j.URL || ''); }catch(e0){}
    if(!base) base = 'https://june-bee-ai.junseongwon544.workers.dev/community';
    var uid = ''; try{ uid = (j && typeof j.ensureUid === 'function') ? String(j.ensureUid() || '') : ''; }catch(e1){}
    function dropAll(){ v312DropState(kind, id); v312RemoveLocal(kind, id); v312RepaintComm(kind); v312CloseDetail(); }
    if(typeof fetch !== 'function'){ dropAll(); v312Toast(v312T(localRemoved ? 'delDone' : 'delFail')); return false; }
    var url = base + '/posts/' + encodeURIComponent(String(id)) + (uid ? ('?uid=' + encodeURIComponent(uid)) : '');
    try{
      var headers = { 'Content-Type':'application/json', 'Accept':'application/json' };
      if(typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers);
      fetch(url, { method:'DELETE', headers:headers, body:JSON.stringify({ uid:uid, authorToken:uid }) }).then(function(r){
        return r.text().then(function(tx){ var js = null; try{ js = tx ? JSON.parse(tx) : null; }catch(e2){ js = null; } return { status:r.status, ok:r.ok, json:js }; });
      }).then(function(res){
        if(res && res.ok){ dropAll(); v312Toast(v312T('delDone')); return; }
        if(res && res.status === 403){ v312Toast(v312T('delOther')); return; }
        if(res && (res.status === 404 || res.status === 405)){
          if(localRemoved || res.status === 404) dropAll();
          v312Toast(v312T('delPending')); return;
        }
        v312Toast(v312T('delFail'));
      }, function(){ if(localRemoved){ dropAll(); v312Toast(v312T('delDone')); } else v312Toast(v312T('delFail')); });   /* v344: 오프라인·연결 실패 — 이 기기에서 지운 글이면 로컬 삭제 유지 */
      return true;
    }catch(e3){ v312Toast(v312T('delFail')); return false; }
  }

  /* ===================== C1 사진 포함 일기 제출 ===================== */
  function v312DiaryFormClear(){
    try{
      var tEl = v312El('v276DiaryTitle'), bEl = v312El('v276DiaryBody');
      if(tEl) tEl.value = ''; if(bEl) bEl.value = '';
      v312ClearDiaryPhoto();
    }catch(e){}
  }
  function v312SubmitDiaryWithPhoto(){
    var tEl = v312El('v276DiaryTitle'), bEl = v312El('v276DiaryBody');
    var f = { title:String((tEl && tEl.value) || '').trim(), body:String((bEl && bEl.value) || '').trim(), isAiCourse:false };
    var j = v312jb();
    var errKey = '';
    try{ if(j && typeof j.validatePost === 'function') errKey = String(j.validatePost('diary', f) || ''); }catch(e0){}
    if(!errKey){ if(!f.title) errKey = 'v276NeedTitle'; else if(!f.body) errKey = 'v276NeedBody'; }
    if(errKey){ v312Toast(v312V276Text(errKey) || v312T('photoFail')); return false; }
    var photo = String(v312Photo || '');
    function finishLocal(msgKey){
      var ok = false, item = null;
      try{
        var lr = j.localAddPost('diary', f);
        if(lr && lr.ok && lr.item){
          ok = true; item = lr.item;
          var lo = j.localLoad(); var arr = (lo && lo.diary) ? lo.diary : [];
          for(var i = 0; i < arr.length; i++){ if(arr[i] && String(arr[i].id) === String(item.id)){ arr[i].photo = photo; break; } }
          j.localSave(lo);
          v312PhotoCacheSet(item.id, photo);
          v312RememberMyPost(item.id, item.nick || (j.nickLoad ? j.nickLoad() : ''));
          v312DiaryFormClear();
          if(typeof j.paintFeed === 'function') j.paintFeed('diary');
          if(typeof j.bestPaint === 'function') j.bestPaint();
          v312Toast(v312V276Text(msgKey || 'v288DiaryPosted') || v312T('delDone'));
        } else {
          v312Toast(v312V276Text((lr && lr.err) || errKey) || v312T('delFail'));
        }
      }catch(e1){ v312Toast(v312T('delFail')); }
      return ok;
    }
    function postServer(withPhoto){
      var payload = { uid:(j.ensureUid ? j.ensureUid() : ''), nick:(j.nickLoad ? j.nickLoad() : ''), kind:'diary', city:'', room:'', title:f.title, body:f.body, isAiCourse:false, courseJson:'', shareCode:'' };
      if(withPhoto && photo) payload.photo = photo;
      var url = String(j.URL || 'https://june-bee-ai.junseongwon544.workers.dev/community') + '/posts';
      var headers = { 'Content-Type':'application/json', 'Accept':'application/json' };
      try{ if(typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers); }catch(eH){}
      fetch(url, { method:'POST', headers:headers, body:JSON.stringify(payload) }).then(function(r){
        return r.text().then(function(tx){ var js = null; try{ js = tx ? JSON.parse(tx) : null; }catch(e2){ js = null; } return { status:r.status, ok:r.ok, json:js }; });
      }).then(function(res){
        if(res && res.ok && res.json && res.json.item){
          var it = res.json.item;
          it.isAiCourse = false; it.courseJson = ''; it.shareCode = '';
          try{
            var st = v312St(j);
            st.diaryServer = true;
            if(!st.items) st.items = { board:[], qa:[], diary:[] };
            if(!st.items.diary) st.items.diary = [];
            st.items.diary.unshift(it);
            if(photo){ v312PhotoCacheSet(it.id, photo); if(withPhoto) it.photo = photo; }
            v312RememberMyPost(it.id, it.nick || payload.nick);
            v312DiaryFormClear();
            if(typeof j.paintFeed === 'function') j.paintFeed('diary');
            if(typeof j.bestPaint === 'function') j.bestPaint();
            v312Toast(v312V276Text('v288DiaryPosted') || v312T('delDone'));
          }catch(e3){}
          return;
        }
        var err = (res && res.json && res.json.error) || '';
        if(withPhoto && (err === 'bad_json' || err === 'photo_too_large' || (res && res.status === 413))){ postServer(false); return; }
        if(err === 'daily_limit'){ v312Toast(v312V276Text('v276DailyLimit')); return; }
        if(err === 'filtered'){ v312Toast(v312V276Text('v276FilterBad')); return; }
        if(err === 'pii'){ v312Toast(v312V276Text('v276FilterPii')); return; }
        if(err === 'ad'){ v312Toast(v312V276Text('v276FilterAd')); return; }
        if(err === 'bad_kind'){ finishLocal('v288LocalOnly'); return; }
        v312Toast(v312V276Text('v288UploadFail') || v312T('delFail'));
      }, function(){ finishLocal('v288LocalOnly'); });
    }
    var st = v312St(j);
    if(typeof fetch === 'function' && (!st || st.server !== 'off')) postServer(true);
    else finishLocal('v288DiaryPosted');
    return true;
  }

  /* ===================== C16 📸 여행 사진 일기 ===================== */
  /* 1) AI JSON 펜스/잘린 JSON 안전 정리 — 제목·일기 본문만 추출 */
    function v312UnescJsonStr(s){
    var t = String(s == null ? '' : s);
    try{ t = t.replace(/\\u([0-9a-fA-F]{4})/g, function(m, h){ return String.fromCharCode(parseInt(h, 16)); }); }catch(e){}
    return t.replace(/\\n/g, '\n').replace(/\\r/g, '').replace(/\\t/g, '\t').replace(/\\"/g, '"').replace(/\\\\/g, '\\');
  }
  function v312ExtractDiary(raw){
    var s = String(raw == null ? '' : raw).replace(/^\s+|\s+$/g, '');
    if(!s) return { title:'', diary:'', wasJson:false };
    var cleaned = s.replace(/```(?:json)?/gi, '').replace(/```/g, '').trim();
    var wasJson = /```(?:json)?/i.test(s) || /^\{/.test(cleaned) || /"diary"\s*:/.test(cleaned);
    /* 1차: 그대로 JSON.parse */
    try{
      var o = JSON.parse(cleaned);
      if(o && typeof o === 'object'){
        var d1 = (o.diary != null ? o.diary : (o.body != null ? o.body : (o.text != null ? o.text : '')));
        return { title:String(o.title || ''), diary:String(d1 || ''), wasJson:true };
      }
    }catch(e0){}
    /* 2차: 첫 { 부터 마지막 } 까지 JSON.parse (앞뒤 설명글이 섞인 경우) */
    var a = cleaned.indexOf('{'), b = cleaned.lastIndexOf('}');
    if(a >= 0 && b > a){
      try{
        var o2 = JSON.parse(cleaned.slice(a, b + 1));
        if(o2 && typeof o2 === 'object'){
          var d2 = (o2.diary != null ? o2.diary : (o2.body != null ? o2.body : (o2.text != null ? o2.text : '')));
          return { title:String(o2.title || ''), diary:String(d2 || ''), wasJson:true };
        }
      }catch(e1){}
    }
    /* 3차: 잘린 JSON — 정규식으로 title·diary 문자열 추출 */
    var title = '', diary = '';
    var mt = cleaned.match(/"title"\s*:\s*"((?:[^"\\]|\\.)*)"/);
    if(mt) title = v312UnescJsonStr(mt[1]);
    var md = cleaned.match(/"diary"\s*:\s*"((?:[^"\\]|\\.)*)"/);
    if(md){ diary = v312UnescJsonStr(md[1]); }
    else {
      var open = cleaned.match(/"diary"\s*:\s*"/);
      if(open){
        var rest = cleaned.slice(open.index + open[0].length);
        var end = rest.lastIndexOf('"');
        if(end >= 0){ rest = rest.slice(0, end); }
        rest = rest.replace(/"\s*[,}]?\s*("route"\s*:\s*\[[\s\S]*)?$/g, '');
        diary = v312UnescJsonStr(rest);
      }
    }
    if(diary || title) return { title:title, diary:diary, wasJson:true };
    /* 4차: 진짜 JSON 이 아니면 펜스만 제거한 글 그대로 */
    return { title:'', diary:cleaned, wasJson:wasJson };
  }
  function v312CleanDiaryText(el){
    try{
      if(!el) return false;
      var tx = String(el.textContent || '');
      if(!tx) return false;
      var looks = /```(?:json)?/i.test(tx) || /^\s*\{/.test(tx) || /"diary"\s*:/.test(tx);
      if(!looks) return false;
      var r = v312ExtractDiary(tx);
      if(r.diary && r.diary !== tx){ try{ el.textContent = r.diary; }catch(e0){} return true; }
      if(r.diary === '' && r.wasJson){ try{ el.textContent = ''; }catch(e1){} return true; }
    }catch(e){}
    return false;
  }
  function v312CleanDiaryDom(){
    try{
      var modal = v312El('v265DiaryModal');
      var pc = v312El('v307Postcard');
      if((!modal || modal.hidden) && (!pc || pc.hidden)) return;
      /* 본문·제목 정리 */
      var body = modal && !modal.hidden ? v312El('v265DiaryBody') : null;
      if(body){
        var cleaned = false;
        var before = String(body.textContent || '');
        cleaned = v312CleanDiaryText(body);
        var titleEl = v312El('v265DiaryDayTitle');
        if(cleaned && titleEl){
          var r = v312ExtractDiary(before);
          if(r.title && (/^\s*\{/.test(String(titleEl.textContent || '')) || !String(titleEl.textContent || '').trim())){ titleEl.textContent = r.title; }
          if(r.title && String(titleEl.textContent || '').indexOf('"title"') >= 0){ titleEl.textContent = r.title; }
        }
      }
      /* 전체 화면 포스트카드 복제본도 정리 */
      if(pc){
        var cb = pc.querySelector ? pc.querySelector('#v265DiaryBody') : null;
        var cbAll = pc.querySelectorAll ? pc.querySelectorAll('.v265dBody') : [];
        if(cb) v312CleanDiaryText(cb);
        for(var i = 0; i < cbAll.length; i++) v312CleanDiaryText(cbAll[i]);
        var ctAll = pc.querySelectorAll ? pc.querySelectorAll('.v265dDayTitle') : [];
        for(var j = 0; j < ctAll.length; j++){
          var ct = ctAll[j]; var ctt = String(ct.textContent || '');
          if(/```(?:json)?/i.test(ctt) || /^\s*\{/.test(ctt) || /"title"\s*:/.test(ctt)){ var rr = v312ExtractDiary(ctt); if(rr.title || rr.diary) ct.textContent = rr.title || ''; }
        }
      }
      /* 4) 하단 빈 파란 지도 제거 — 원본·복제본 모두 */
      var maps = document.querySelectorAll ? document.querySelectorAll('#v265DiaryMapBox, .v265dMapBox') : [];
      for(var m = maps.length - 1; m >= 0; m--){
        var mp = maps[m]; if(mp && mp.parentNode){ try{ mp.parentNode.removeChild(mp); }catch(eM){} }
      }
    }catch(e){}
  }
  /* 2) 공유 = 커뮤니티 일기·코스 공유 게시 */
  function v312DiaryDayData(){
    try{
      var titleEl = v312El('v265DiaryDayTitle'), bodyEl = v312El('v265DiaryBody');
      var pc = v312El('v307Postcard');
      var title = titleEl ? String(titleEl.textContent || '').trim() : '';
      var body = bodyEl ? String(bodyEl.textContent || '').trim() : '';
      var imgs = [];
      var row = v312El('v283PolaRow');
      if(row && row.querySelectorAll){ var ii = row.querySelectorAll('img'); for(var i = 0; i < ii.length && imgs.length < 3; i++){ if(ii[i].src) imgs.push(ii[i].src); } }
      if(!imgs.length && pc && pc.querySelectorAll){ var pi = pc.querySelectorAll('.v283pola img'); for(var k = 0; k < pi.length && imgs.length < 3; k++){ if(pi[k].src) imgs.push(pi[k].src); } }
      var r = v312ExtractDiary(body);
      if(r.diary) body = r.diary;
      var tr = v312ExtractDiary(title);
      if(tr.title) title = tr.title;
      if(title && (title.indexOf('{') >= 0 || /"title"\s*:/.test(title))) title = tr.title || '';
      return { title:title, body:body, imgs:imgs };
    }catch(e){ return { title:'', body:'', imgs:[] }; }
  }
  function v312ShareDiary(){
    var d = v312DiaryDayData();
    var title = String(d.title || '').trim().slice(0, 80);
    var body = String(d.body || '').trim().slice(0, 2000);
    if(!body){ v312Toast(v312T('diaryNeedContent')); return false; }
    if(!title) title = v312TodayStr() + ' 일기';
    var j = v312jb();
    if(!j){ v312Toast(v312T('diaryShareFail')); return false; }
    var errKey = '';
    try{ if(typeof j.validatePost === 'function') errKey = String(j.validatePost('diary', { title:title, body:body }) || ''); }catch(e0){}
    if(errKey){ v312Toast(v312V276Text(errKey) || v312T('diaryShareFail')); return false; }
    function finishLocal(){
      try{
        var lr = j.localAddPost('diary', { title:title, body:body, isAiCourse:false });
        if(lr && lr.ok && lr.item){
          v312RememberMyPost(lr.item.id, lr.item.nick || (j.nickLoad ? j.nickLoad() : ''));
          if(typeof j.paintFeed === 'function') j.paintFeed('diary');
          if(typeof j.bestPaint === 'function') j.bestPaint();
          v312Toast(v312T('diaryShared')); return true;
        }
        v312Toast(v312V276Text((lr && lr.err) || '') || v312T('diaryShareFail'));
      }catch(e1){ v312Toast(v312T('diaryShareFail')); }
      return false;
    }
    if(typeof fetch !== 'function'){ return finishLocal(); }
    var url = String(j.URL || 'https://june-bee-ai.junseongwon544.workers.dev/community') + '/posts';
    var headers = { 'Content-Type':'application/json', 'Accept':'application/json' };
    try{ if(typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers); }catch(eH){}
    var payload = { uid:(j.ensureUid ? j.ensureUid() : ''), nick:(j.nickLoad ? j.nickLoad() : ''), kind:'diary', city:'', room:'', title:title, body:body, isAiCourse:false, courseJson:'', shareCode:'' };
    try{
      fetch(url, { method:'POST', headers:headers, body:JSON.stringify(payload) }).then(function(r){
        return r.text().then(function(tx){ var js = null; try{ js = tx ? JSON.parse(tx) : null; }catch(e2){ js = null; } return { status:r.status, ok:r.ok, json:js }; });
      }).then(function(res){
        if(res && res.ok && res.json && res.json.item){
          var it = res.json.item;
          it.isAiCourse = false; it.courseJson = ''; it.shareCode = '';
          try{
            var st = v312St(j); st.diaryServer = true;
            if(!st.items) st.items = { board:[], qa:[], diary:[] };
            if(!st.items.diary) st.items.diary = [];
            st.items.diary.unshift(it);
            v312RememberMyPost(it.id, it.nick || payload.nick);
            if(typeof j.paintFeed === 'function') j.paintFeed('diary');
            if(typeof j.bestPaint === 'function') j.bestPaint();
          }catch(e3){}
          v312Toast(v312T('diaryShared')); return;
        }
        var err = (res && res.json && res.json.error) || '';
        if(err === 'bad_kind'){ finishLocal(); return; }
        if(err === 'daily_limit'){ v312Toast(v312V276Text('v276DailyLimit') || v312T('diaryShareFail')); return; }
        if(err === 'filtered'){ v312Toast(v312V276Text('v276FilterBad') || v312T('diaryShareFail')); return; }
        if(err === 'pii'){ v312Toast(v312V276Text('v276FilterPii') || v312T('diaryShareFail')); return; }
        if(err === 'ad'){ v312Toast(v312V276Text('v276FilterAd') || v312T('diaryShareFail')); return; }
        finishLocal();
      }, function(){ finishLocal(); });
      return true;
    }catch(e4){ return finishLocal(); }
  }
  /* 3)·4) 이미지 저장 — 폴라로이드 사진 + 제목 + 본문만 (버튼·안내문구·지도·동선 제외) */
  function v312WrapLines(ctx, text, maxW){
    var out = [], lines = String(text == null ? '' : text).split(/\n/);
    for(var p = 0; p < lines.length; p++){
      var line = '', para = lines[p];
      if(!para){ out.push(''); continue; }
      var words = para.split(/(\s+)/);
      for(var w = 0; w < words.length; w++){
        var word = words[w]; if(!word) continue;
        if(ctx.measureText(word).width > maxW){
          var chars = word.split('');
          for(var c = 0; c < chars.length; c++){
            if(line && ctx.measureText(line + chars[c]).width > maxW){ out.push(line); line = chars[c]; }
            else line += chars[c];
          }
        } else {
          var test = line + word;
          if(ctx.measureText(test).width > maxW && line){ out.push(line.replace(/\s+$/, '')); line = word.replace(/^\s+/, ''); }
          else line = test;
        }
      }
      if(line) out.push(line.replace(/\s+$/, ''));
    }
    return out;
  }
  function v312DiaryCanvas(cb){
    try{
      var d = v312DiaryDayData();
      if(!d.body){ cb(''); return; }
      var W = 720, pad = 36;
      var measure = document.createElement('canvas'); measure.width = W; measure.height = 20;
      var mctx = measure.getContext('2d'); if(!mctx){ cb(''); return; }
      mctx.font = '900 32px sans-serif';
      var titleLines = d.title ? v312WrapLines(mctx, d.title, W - pad * 2) : [];
      mctx.font = '600 22px sans-serif';
      var bodyLines = v312WrapLines(mctx, d.body, W - pad * 2);
      var lh = 35;
      var photoH = d.imgs.length ? 250 : 0;
      var H = 70 + photoH + (titleLines.length ? titleLines.length * 46 + 18 : 0) + Math.max(1, bodyLines.length) * lh + 70;
      H = Math.max(360, Math.min(4000, H));
      Promise.all(d.imgs.slice(0, 3).map(function(src){ return new Promise(function(res){ try{ var im = new Image(); im.onload = function(){ res(im); }; im.onerror = function(){ res(null); }; im.src = src; }catch(e){ res(null); } }); })).then(function(imgs){
        try{
          var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
          var ctx = cv.getContext('2d'); if(!ctx){ cb(''); return; }
          ctx.fillStyle = '#fffdf4'; ctx.fillRect(0, 0, W, H);
          /* 줄노트 배경 */
          ctx.strokeStyle = 'rgba(96,165,250,.22)'; ctx.lineWidth = 1.5;
          for(var y = 64; y < H - 16; y += 31){ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
          ctx.strokeStyle = 'rgba(239,98,108,.35)'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(34, 0); ctx.lineTo(34, H); ctx.stroke();
          var curY = 56;
          /* 폴라로이드 사진만 */
          var drawn = 0;
          if(imgs.length){
            var pw = 186, ph = 186, gap = 18, n = Math.min(3, imgs.length);
            var totalW = n * pw + (n - 1) * gap;
            var px = Math.max(pad, Math.round((W - totalW) / 2));
            for(var i = 0; i < n; i++){
              var im = imgs[i]; if(!im) continue;
              var x = px + drawn * (pw + gap);
              ctx.save(); ctx.translate(x + pw / 2, curY + 18 + ph / 2); ctx.rotate((drawn % 2 ? 0.04 : -0.05));
              ctx.shadowColor = 'rgba(0,0,0,.22)'; ctx.shadowBlur = 12; ctx.shadowOffsetY = 5;
              ctx.fillStyle = '#ffffff'; ctx.fillRect(-pw / 2, -ph / 2, pw, ph + 28);
              ctx.shadowColor = 'transparent';
              var s = pw - 14, iw = im.naturalWidth || im.width || 1, ih = im.naturalHeight || im.height || 1;
              var sc = Math.max(s / iw, s / ih), sw = s / sc, sh = s / sc;
              try{ ctx.drawImage(im, (iw - sw) / 2, (ih - sh) / 2, sw, sh, -s / 2, -s / 2, s, s); }catch(eI){}
              ctx.restore(); drawn++;
            }
            curY += 18 + ph + 34 + 14;
          }
          /* 제목 */
          if(titleLines.length){
            ctx.fillStyle = '#3b2a1a'; ctx.font = '900 32px sans-serif';
            for(var t = 0; t < titleLines.length && curY < H - 30; t++){ ctx.fillText(titleLines[t], pad, curY + 30); curY += 46; }
            curY += 12;
          }
          /* 본문만 */
          ctx.fillStyle = '#38322a'; ctx.font = '600 22px sans-serif';
          for(var b = 0; b < bodyLines.length && curY < H - 22; b++){
            if(bodyLines[b]) ctx.fillText(bodyLines[b], pad, curY + 26);
            curY += lh;
          }
          var url = '';
          try{ url = cv.toDataURL('image/png'); }catch(e2){ url = ''; }
          cb(url || '');
        }catch(e3){ cb(''); }
      }, function(){ cb(''); });
    }catch(e0){ cb(''); }
  }
  function v312SaveClean(){
    v312DiaryCanvas(function(url){
      if(!url){ v312Toast(v312T('saveFail')); return; }
      var name = 'june-bee-diary-' + v312TodayStr() + '.png';
      try{
        var A = window.AndroidNative;
        if(A && typeof A.savePngToGallery === 'function'){
          var r = String(A.savePngToGallery(url, name) || '');
          if(r.indexOf('ok:') === 0){ v312Toast(v312T('saveDone')); return; }
          v312Toast(v312T('saveFail')); return;
        }
      }catch(e0){}
      try{
        var a = document.createElement('a'); a.href = url; a.download = name; document.body.appendChild(a); a.click();
        setTimeout(function(){ try{ a.parentNode.removeChild(a); }catch(e1){} }, 100);
        v312Toast(v312T('saveDone'));
      }catch(e2){ v312Toast(v312T('saveFail')); }
    });
  }
  function v312ClosePostcard(){
    try{
      var pc = v312El('v307Postcard'); if(pc) pc.hidden = true;
      try{ document.body.classList.remove('v307PcOpen'); }catch(e0){}
      try{ if(window.v307 && typeof window.v307.postcardClose === 'function') window.v307.postcardClose(); }catch(e1){}
    }catch(e){}
  }
  function v312PatchDiaryParser(){
    try{
      if(window.jb265 && typeof window.jb265.parseDiaryJson === 'function' && !window.jb265.__v312parse){
        window.jb265.__v312parse = true;
        window.jb265.parseDiaryJson = function(raw){
          var r = v312ExtractDiary(raw);
          if(r.title || r.diary) return { title:r.title, diary:r.diary };
          return null;
        };
      }
    }catch(e){}
  }

  /* ===================== 이벤트 위임 ===================== */
  function v312BindEvents(){
    /* capture: 사진 있는 일기 올리기 가로채기 · 삭제 버튼 가로채기 */
    try{
      document.addEventListener('click', function(ev){
        var t = ev && ev.target;
        if(!t) return;
        var dp = v312Closest(t, '#v276DiaryPost');
        if(dp && v312Photo){
          try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
          try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
          try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e2){}
          v312SubmitDiaryWithPhoto();
          return;
        }
        var del = v312Closest(t, '[data-v307-del]');
        if(del){
          var id = String(del.getAttribute('data-v307-del') || '');
          var kind = String(del.getAttribute('data-v307-delkind') || '') || v312KindOfDel(del, id);
          try{ if(ev.preventDefault) ev.preventDefault(); }catch(e3){}
          try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e4){}
          try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e5){}
          v312AskDelete(kind, id);
          return;
        }
        /* C16 전체 화면 일기 — 버튼 제외 화면 아무 곳이나 터치하면 즉시 닫기 · 하단 버튼 분리 */
        var pc = v312El('v307Postcard');
        if(pc && !pc.hidden){
          var pbtn = v312Closest(t, '#v307PcBar button');
          if(pbtn){
            try{ if(ev.preventDefault) ev.preventDefault(); }catch(eP0){}
            try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(eP1){}
            try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(eP2){}
            if(pbtn.id === 'v307PcSave') v312SaveClean(); else v312ShareDiary();
            return;
          }
          if(v312Closest(t, '#v307Postcard')){
            try{ if(ev.preventDefault) ev.preventDefault(); }catch(eP3){}
            try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(eP4){}
            try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(eP5){}
            v312ClosePostcard();
            return;
          }
        }
        var bb = v312Closest(t, '#v276BoardBack');
        if(bb){ v312BoardResetToFeed(true); v312CloseDetail(); }
        var wb = v312Closest(t, '#v307WriteBtn-board');
        if(wb){ setTimeout(v312BoardEnsureDate, 0); }
        var ib = v312Closest(t, '#v276IcoBoard');
        if(ib){ setTimeout(v312BoardOnOpen, 0); }
      }, true);
    }catch(e){}
    /* bubble: 내 글 필터 버튼 */
    try{
      document.addEventListener('click', function(ev){
        var mb = v312Closest(ev && ev.target, '[data-v312-mine]');
        if(!mb) return;
        var kind = String(mb.getAttribute('data-v312-fkind') || '');
        if(!kind) return;
        v312MineOnly[kind] = (String(mb.getAttribute('data-v312-mine')) === '1');
        v312ApplyFilter(kind);
      });
    }catch(e){}
    /* 검색 입력 */
    try{
      document.addEventListener('input', function(ev){
        var inp = v312Closest(ev && ev.target, '[data-v312-q]');
        if(!inp) return;
        var kind = String(inp.getAttribute('data-v312-q') || '');
        if(!kind) return;
        v312Q[kind] = String(inp.value || '');
        v312ApplyFilter(kind);
      });
    }catch(e){}
  }

  /* ===================== 관찰자 · 초기화 ===================== */
  var v312Busy = false, v312DetailObs = false, v312DiaryObs = false, v312PcObs = false;
  function v312Tick(){
    if(v312Busy) return;
    if(typeof v313Hidden === 'function' && v313Hidden('v312Tick')) return;
    v312Busy = true;
    try{
      v312InjectDiaryPhotoUi();
      v312InjectTools();
      v312PatchDiaryParser();
      v312CleanDiaryDom();
      v312StripMeetCityAll();
      var modal = v312El('v276CommModal');
      var detail = v312El('v307PostDetail');
      if(modal && !modal.hidden){ v312DecorateComm(); v312BoardOnLeave(); }
      else if(detail && !detail.hidden){ v312DecorateComm(); }
      else v312DedupeBadges();
      if(detail && !v312DetailObs && typeof MutationObserver === 'function'){
        v312DetailObs = true;
        try{
          var detailTmr = 0;
          new MutationObserver(function(){
            if(typeof v313Hidden === 'function' && v313Hidden('v312DetailObs')) return;
            if(detailTmr) clearTimeout(detailTmr);
            detailTmr = setTimeout(function(){ detailTmr = 0; try{ var dt = v312El('v307PostDetail'); if(dt && !dt.hidden) v312DecorateComm(); }catch(e0){} }, 100);
          }).observe(detail, { childList:true, subtree:true });
        }catch(e0){}
      }
      var dm = v312El('v265DiaryModal');
      if(dm && !v312DiaryObs && typeof MutationObserver === 'function'){
        v312DiaryObs = true;
        try{
          var diaryTmr = 0;
          new MutationObserver(function(){
            try{ if(dm.hidden) return; }catch(eh){}
            if(typeof v313Hidden === 'function' && v313Hidden('v312DiaryObs')) return;
            if(diaryTmr) clearTimeout(diaryTmr);
            diaryTmr = setTimeout(function(){ diaryTmr = 0; try{ v312CleanDiaryDom(); }catch(e0){} }, 90);
          }).observe(dm, { childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:['hidden'] });
        }catch(e1){}
      }
      var pco = v312El('v307Postcard');
      if(pco && !v312PcObs && typeof MutationObserver === 'function'){
        v312PcObs = true;
        try{
          var pcTmr = 0;
          new MutationObserver(function(){
            if(typeof v313Hidden === 'function' && v313Hidden('v312PcObs')) return;
            if(pcTmr) clearTimeout(pcTmr);
            pcTmr = setTimeout(function(){ pcTmr = 0; try{ v312CleanDiaryDom(); }catch(e0){} }, 90);
          }).observe(pco, { childList:true, subtree:true });
        }catch(e2){}
      }
    }catch(e){}
    v312Busy = false;
  }
  function v312StartObservers(){
    try{
      if(typeof MutationObserver === 'function'){
        var cm = v312El('v276CommModal');
        if(cm){
          /* v313 ⚡ 커뮤니티 모달 변경(childList·class·style)은 120ms 한 번으로 합치고 숨은 화면은 skip —
             기존에는 변동마다 setTimeout(v312Tick, 20) 이 쌓였고, v307·v310 관측자와 겹쳐 3중 패치가 됐다 */
          var commTickTmr = 0;
          var mo = new MutationObserver(function(){
            if(typeof v313Hidden === 'function' && v313Hidden('v312CommObs')) return;
            if(commTickTmr) clearTimeout(commTickTmr);
            commTickTmr = setTimeout(function(){ commTickTmr = 0; try{ v312Tick(); }catch(e0){} }, 120);
          });
          try{ mo.observe(cm, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden', 'class', 'style'] }); }catch(e0){}
        }
        var bp = v312El('v276BoardPanel');
        if(bp){
          var mo2 = new MutationObserver(function(recs){
            /* v344: class 변경(예: v307 글쓰기 v307-open)에는 접힌 폼을 닫지 않는다 — hidden 이 실제로 바뀔 때만 */
            var hidCh = false;
            try{ for(var ri = 0; ri < (recs ? recs.length : 0); ri++){ if(recs[ri] && recs[ri].attributeName === 'hidden') hidCh = true; } }catch(eR){}
            if(hidCh){
              try{
                if(!bp.hidden){ v312BoardOnOpen(); }
                else { v312BoardResetToFeed(true); v312CloseDetail(); }
              }catch(e1){}
            }
            setTimeout(v312Tick, 60);
          });
          try{ mo2.observe(bp, { attributes:true, attributeFilter:['hidden', 'class'] }); }catch(e2){}
        }
        var sh = v312El('v276SharePanel');
        if(sh){
          var mo3 = new MutationObserver(function(){ v312BoardEnsureDate(); setTimeout(v312Tick, 60); });
          try{ mo3.observe(sh, { attributes:true, attributeFilter:['hidden', 'class'] }); }catch(e3){}
        }
        /* v313: 일기 모달 관측자는 v312Tick 이 한 번만 만든다 (여기 dm0 중복 관측자 삭제) */
      }
      setInterval(v312Tick, 1200);
    }catch(e){}
  }
  function v312Init(){
    try{
      v312InjectCss();
      v312BindEvents();
      v312StartObservers();
      /* v313 ⚡ 숨은 커뮤니티 패널 주입·첫 DOM 패치는 유휴 시간(requestIdleCallback)으로 미뤄
         첫 화면(번역기)이 그려지는 시간을 줄인다. 400ms 뒤 기존 타이머가 한 번 더 보정한다 */
      var first = function(){
        try{ v312InjectDiaryPhotoUi(); v312InjectTools(); v312PatchDiaryParser(); v312Tick(); }catch(e0){}
      };
      try{ if(typeof v313Idle === 'function'){ v313Idle(first, 1400); } else first(); }catch(e1){ first(); }
      setTimeout(v312Tick, 400);
      setTimeout(v312Tick, 1500);
    }catch(e){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.v312T = v312T; window.v312IsMine = v312IsMine;
      window.v312BoardEnsureDate = v312BoardEnsureDate;
      window.v312BoardResetToFeed = v312BoardResetToFeed;
      window.v312DedupeBadges = v312DedupeBadges;
      window.v312TodayStr = v312TodayStr;
      window.v312NormAh = v312NormAh;
      window.v312ApplyFilter = v312ApplyFilter;
      window.v312CompressPhoto = v312CompressPhoto;
      window.v312ExtractDiary = v312ExtractDiary;
      window.v312ShareDiary = v312ShareDiary;
      window.v312SaveClean = v312SaveClean;
      window.v312 = { t:v312T, isMine:v312IsMine, stOf:v312St, today:v312TodayStr, boardEnsureDate:v312BoardEnsureDate, boardResetToFeed:v312BoardResetToFeed, dedupeBadges:v312DedupeBadges, applyFilter:v312ApplyFilter, compressPhoto:v312CompressPhoto, extractDiary:v312ExtractDiary, shareDiary:v312ShareDiary, cleanDiaryDom:v312CleanDiaryDom, i18n:V312_T };
    }
  }catch(eW){}
  try{
    if(typeof document !== 'undefined' && document.getElementById){
      if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', v312Init);
      else v312Init();
    }
  }catch(eR){}
})();
