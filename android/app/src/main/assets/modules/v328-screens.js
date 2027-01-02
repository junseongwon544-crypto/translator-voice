/* =====================================================================
   v328 🧭 v328 — 화면 순서(커뮤니티-번역기-비서 / 커뮤니티-비서-번역기) 보조 ·
     🧰 전체 메뉴 🌏 커뮤니티 도구 실행 · 커뮤니티 6패널 ✏️ 글쓰기 + 📝 내가 쓴 글 보기 ·
     🎁 제휴 특가 맨 위 📍 내 여행지(항공권 도착지 자동) 칩
   index.html 한도(4,290,000B) 때문에 새 UI/동작은 이 모듈 하나에 모은다.
   index.html 쪽 최소 훅: v285SwipeRing/aiSwipeFire/v178SwipeEnd(①,②) · aiSwipeModalIds(④) ·
   v234-drawer.js 의 8번째 폴더 🌏 커뮤니티(③) · v311 하단 바로가기 커뮤니티 아이콘 + 롱프레스 순서(③)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V328_T = {
    drawerComm:{ko:'🌏 커뮤니티', en:'🌏 Community', ja:'🌏 コミュニティ', zh:'🌏 社区', th:'🌏 ชุมชน', vi:'🌏 Cộng đồng', es:'🌏 Comunidad', ru:'🌏 Сообщество'},
    write:{ko:'글쓰기', en:'Write', ja:'投稿', zh:'发帖', th:'เขียน', vi:'Viết bài', es:'Escribir', ru:'Писать'},
    ask:{ko:'질문하기', en:'Ask a question', ja:'質問する', zh:'提问', th:'ถามคำถาม', vi:'Đặt câu hỏi', es:'Preguntar', ru:'Задать вопрос'},
    myPosts:{ko:'내가 쓴 글 보기', en:'My posts', ja:'自分の投稿を見る', zh:'查看我的帖子', th:'ดูโพสต์ของฉัน', vi:'Xem bài của tôi', es:'Ver mis publicaciones', ru:'Мои сообщения'},
    myPostsEmpty:{ko:'내가 쓴 글이 아직 없어요', en:'You have not posted anything yet', ja:'まだ自分の投稿がありません', zh:'我还没有发过帖子', th:'ยังไม่มีโพสต์ของฉัน', vi:'Bạn chưa đăng bài nào', es:'Todavía no has publicado nada', ru:'Вы еще ничего не опубликовали'},
    dealsWriteNote:{ko:'🎁 제휴 특가 글은 🗣️ 자유게시판에 올라가요', en:'🎁 Partner deal posts go to 🗣️ Free board', ja:'🎁 提携お得情報の投稿は 🗣️ 自由掲示板 に載ります', zh:'🎁 合作优惠帖子会发到 🗣️ 自由讨论区', th:'🎁 โพสต์ดีลพาร์ตเนอร์จะลงที่ 🗣️ กระดานพูดคุยเสรี', vi:'🎁 Bài ưu đãi đối tác sẽ đăng ở 🗣️ Bảng tự do', es:'🎁 Las ofertas aliadas se publican en 🗣️ Tablón libre', ru:'🎁 Сообщения о партнерских сделках перейдите на 🗣️ Бесплатная доска'},
    tripHead:{ko:'📍 내 여행지', en:'📍 My destination', ja:'📍 私の目的地', zh:'📍 我的目的地', th:'📍 จุดหมายของฉัน', vi:'📍 Điểm đến của tôi', es:'📍 Mi destino', ru:'📍Мой пункт назначения'},
    tripFromFlight:{ko:'✈️ 등록한 항공권 도착지에서 자동으로 가져왔어요', en:'✈️ Auto-filled from your registered flight destination', ja:'✈️ 登録した航空券の到着地から自動で読み込みました', zh:'✈️ 已自动读取已登记机票的目的地', th:'✈️ ดึงจากปลายทางตั๋วเครื่องบินที่ลงทะเบียนไว้อัตโนมัติ', vi:'✈️ Tự động lấy từ điểm đến của vé máy bay đã đăng ký', es:'✈️ Rellenado automáticamente con el destino de tu vuelo registrado', ru:'✈️ Заполняется автоматически из зарегистрированного пункта назначения рейса.'},
    tripNone:{ko:'✈️ 항공권을 등록하면 내 여행지가 가장 위에 자동으로 떠요 · 지금은 아래에서 여행지를 골라 보세요', en:'✈️ Register a flight and your destination shows up on top automatically · pick one below for now', ja:'✈️ 航空券を登録すると私の目的地が一番上に自動で表示されます · 今は下から選んでください', zh:'✈️ 登记机票后，我的目的地会自动出现在最上面 · 现在请从下面选择', th:'✈️ ลงทะเบียนตั๋วเครื่องบินแล้วจุดหมายจะขึ้นบนสุดอัตโนมัติ · ตอนนี้เลือกจากด้านล่างก่อน', vi:'✈️ Đăng ký vé máy bay để điểm đến tự hiện ở trên cùng · bây giờ hãy chọn bên dưới', es:'✈️ Registra un vuelo y tu destino aparecerá arriba automáticamente · por ahora elige abajo', ru:'✈️ Зарегистрируйте рейс, и пункт назначения автоматически появится вверху · выберите вариант ниже прямо сейчас'},
    tripMore:{ko:'그 나라 제휴 특가를 먼저 보여 드려요', en:'Showing partner deals for this country first', ja:'その国の提携お得情報を先に表示しています', zh:'正在优先显示该国的合作优惠', th:'กำลังแสดงดีลพาร์ตเนอร์ของประเทศนี้ก่อน', vi:'Đang hiển thị ưu đãi đối tác của quốc gia này trước', es:'Mostrando primero las ofertas aliadas de ese país', ru:'Сначала показаны партнерские предложения для этой страны'},
    tripPick:{ko:'여행지를 직접 골라 주세요', en:'Pick your destination', ja:'目的地を選んでください', zh:'请选择目的地', th:'เลือกจุดหมายปลายทาง', vi:'Hãy chọn điểm đến', es:'Elige tu destino', ru:'Выберите пункт назначения'},
    moved:{ko:'📍 위치를 옮겼어요', en:'📍 Moved', ja:'📍 位置を移動しました', zh:'📍 已移动位置', th:'📍 ย้ายตำแหน่งแล้ว', vi:'📍 Đã di chuyển', es:'📍 Movido', ru:'📍 Переехал'}
  };
  function v328Lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function T(k, vars){
    var row = V328_T[k] || {};
    var s = String(row[v328Lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel){ try{ return document.querySelector(sel); }catch(e){ return null; } }
  function qsa(sel, root){ try{ return (root || document).querySelectorAll(sel); }catch(e){ return []; } }
  function toast(m){ try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){} try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e1){} try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); } }catch(e2){} }
  function onclick2(node, fn){ if(node && node.addEventListener) node.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} try{ fn(ev); }catch(e2){} }); }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v328Css')) return;
      var st = document.createElement('style'); st.id = 'v328Css';
      st.textContent =
        '.v328bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:2px 0 4px}'
        + '.v328btn{min-height:34px;padding:6px 11px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--accent-ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}'
        + '.v328btn.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
        + '.v328btn.pri{border:0;background:linear-gradient(155deg,#FF9558,#FF7B32);color:#fff}'
        + '#v328DealsTrip{display:flex;flex-direction:column;gap:6px;margin:0;padding:9px 11px;border:1.5px solid #f59e0b;border-radius:14px;background:linear-gradient(150deg,rgba(250,204,21,.20),var(--card) 78%)}'
        + '#v328DealsTrip .v328dtHead{display:flex;align-items:center;gap:6px;flex-wrap:wrap}'
        + '#v328DealsTrip .v328dtLab{font-size:12px;font-weight:900;color:var(--ink)}'
        + '#v328DealsTrip .v328dtCity{padding:3px 10px;border-radius:999px;background:var(--accent);color:#fff;font-size:12.5px;font-weight:900}'
        + '#v328DealsTrip .v328dtNote{font-size:10.5px;font-weight:800;color:var(--sub);line-height:1.4}'
        + '#v328DealsTrip .v328dtChips{display:flex;gap:6px;flex-wrap:wrap}'
        + '#v328DealsTrip .v328dtChip{min-height:30px;padding:4px 10px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}'
        + '#v328DealsTrip .v328dtChip.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
        + '#v328MeetBar{display:flex;gap:6px;flex-wrap:wrap;margin:2px 0 4px}'
        + '#v328MeetEmpty{margin:8px 0;font-size:12px;font-weight:800;color:var(--sub);text-align:center}'
        + '.v328mineHide{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- ④ 전체 메뉴가 열려 있는 동안 스와이프 잠금은 index 의 aiSwipeModalIds 가 맡는다 ---------- */

  /* ---------- ③ 커뮤니티 도구 열기 ---------- */
  function ensureAssistant(){
    try{
      var m = el('aiModal');
      if(m && !m.hidden) return true;
      if(window.jb175 && typeof window.jb175.openAssistant === 'function'){ window.jb175.openAssistant(); return true; }
    }catch(e){}
    return false;
  }
  function ensureCommunityOpen(){
    try{
      var cm = el('v276CommModal');
      if(cm && !cm.hidden) return true;
      ensureAssistant();
      var j = window.jb276;
      if(j && typeof j.openCommunity === 'function'){ if(j.openCommunity('left')) return true; }
    }catch(e){}
    return false;
  }
  function openCommPanel(name){
    try{
      if(!ensureCommunityOpen()) return false;
      if(name === 'meet'){
        if(window.jb306 && typeof window.jb306.meetOpen === 'function') return !!window.jb306.meetOpen();
        if(typeof window.jb290Ensure === 'function'){ window.jb290Ensure('hub', function(){ try{ if(window.jb306 && typeof window.jb306.meetOpen === 'function') window.jb306.meetOpen(); }catch(e0){} }); return true; }
        return false;
      }
      var j = window.jb276;
      if(j && typeof j.panelOpen === 'function') return !!j.panelOpen(name);
    }catch(e){}
    return false;
  }
  function openDeals(){
    try{
      if(!ensureCommunityOpen()) return false;
      if(window.v310 && typeof window.v310.dealsOpen === 'function'){ return !!window.v310.dealsOpen(); }
    }catch(e){}
    return false;
  }
  function openFood(){
    try{
      if(window.jb285 && typeof window.jb285.open === 'function'){ return !!window.jb285.open(); }
    }catch(e){}
    return false;
  }
  function openTool(id){
    var t = String(id || '');
    if(t === 'cShare') return openCommPanel('share');
    if(t === 'cBoard') return openCommPanel('board');
    if(t === 'cQa') return openCommPanel('qa');
    if(t === 'cMeet') return openCommPanel('meet');
    if(t === 'cBest') return openCommPanel('best');
    if(t === 'cDeals') return openDeals();
    if(t === 'cFood') return openFood();
    return false;
  }

  /* ---------- ⑥ 제휴 특가 — 맨 위 📍 내 여행지 칩 (항공권 도착지 자동) ---------- */
  function v328MyCity(){
    /* ① 등록한 항공권(도착지) — 숙소 창에서 옮겨 적은 jb168_lodging_v1.flights 도 본다 */
    var raw = '';
    try{
      var m = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || 'null');
      var tk = m && m.ticket;
      if(tk && String(tk.to || '').trim()) raw = String(tk.to).trim();
      if(raw && tk && tk.flight && m.returnMode && m.returnTicket && String(m.returnTicket.to || '').trim()) raw = String(m.returnTicket.to).trim();
    }catch(e0){}
    if(!raw){
      try{
        var d = JSON.parse(localStorage.getItem('jb168_lodging_v1') || 'null');
        var f = d && d.flights && d.flights.outbound;
        if(f && String(f.to || '').trim()) raw = String(f.to).trim();
      }catch(e1){}
    }
    if(raw){
      var nm = '';
      try{ if(window.jb285 && typeof window.jb285.cityFromText === 'function') nm = String(window.jb285.cityFromText(raw) || ''); }catch(e2){}
      if(nm) return { city:nm, src:'flight' };
      return { city:raw, src:'flight' };
    }
    /* ② 항공권이 없으면 오늘의 숙소 도시 (있을 때만) */
    try{
      var hb = (window.v291 && typeof window.v291.base === 'function') ? window.v291.base() : null;
      if(hb && (hb.city || hb.cityKey)) return { city:String(hb.city || hb.cityKey), src:'hotel' };
    }catch(e3){}
    return { city:'', src:'' };
  }
  var DEALS_QUICK_CITIES = ['Bangkok', 'Tokyo', 'Da Nang', 'Taipei', 'Singapore', 'Hong Kong'];
  function v328DealsTripBar(box){
    if(!box) return null;
    var bar = el('v328DealsTrip');
    if(bar) return bar;
    bar = document.createElement('div'); bar.id = 'v328DealsTrip'; bar.hidden = true;
    var head = box.querySelector ? box.querySelector('.v310dHead') : null;
    if(head && head.parentNode === box) box.insertBefore(bar, head.nextSibling); else box.insertBefore(bar, box.firstChild);
    bar.addEventListener('click', function(ev){
      var t = ev && ev.target, d = 0, cid = '';
      while(t && d < 6){
        try{ if(t.getAttribute){ cid = String(t.getAttribute('data-v328-trip') || ''); if(cid) break; } }catch(e0){}
        t = t.parentNode; d++;
      }
      if(!cid) return;
      var inp = el('v310DealsCity');
      if(inp) inp.value = cid;
      try{ localStorage.setItem('v328_deals_trip_city', cid); }catch(e1){}
      paintDealsPicked(cid);
      try{ if(window.v310 && typeof window.v310.dealsOpen === 'function') window.v310.dealsOpen(); }catch(e2){}
    });
    return bar;
  }
  var v328DealsCityShown = '';
  function paintDealsPicked(city){
    try{
      var chips = qsa('#v328DealsTrip .v328dtChip');
      for(var i = 0; i < chips.length; i++){
        var c = String(chips[i].getAttribute('data-v328-trip') || '');
        if(c.toLowerCase() === String(city || '').toLowerCase()){ if(chips[i].classList) chips[i].classList.add('on'); }
        else { if(chips[i].classList) chips[i].classList.remove('on'); }
      }
    }catch(e){}
  }
  function v328EnsureDealsTrip(){
    var box = el('v310Deals'); if(!box) return false;
    var bar = v328DealsTripBar(box); if(!bar) return false;
    var my = v328MyCity();
    var inp = el('v310DealsCity');
    var cur = inp ? String(inp.value || '').trim() : '';
    if(my.city){
      if(!cur || cur === v328DealsCityShown || cur.toLowerCase() !== my.city.toLowerCase()){
        if(inp && cur.toLowerCase() !== my.city.toLowerCase()){
          inp.value = my.city;
          try{ localStorage.setItem('v328_deals_trip_city', my.city); }catch(e0){}
          try{ if(window.v310 && typeof window.v310.dealsOpen === 'function') window.v310.dealsOpen(); }catch(e1){}
        }
      }
      v328DealsCityShown = my.city;
    }
    var h = '<div class="v328dtHead"><span class="v328dtLab">' + esc(T('tripHead')) + '</span>';
    if(my.city) h += '<span class="v328dtCity">' + esc(my.city) + '</span>';
    h += '</div>';
    if(my.city) h += '<div class="v328dtNote">' + esc(my.src === 'flight' ? T('tripFromFlight') : '🏨 ' + T('tripMore')) + ' · ' + esc(T('tripMore')) + '</div>';
    else h += '<div class="v328dtNote">' + esc(T('tripNone')) + '</div>';
    h += '<div class="v328dtChips">';
    var list = [];
    if(my.city) list.push(my.city);
    for(var i = 0; i < DEALS_QUICK_CITIES.length; i++){ if(list.indexOf(DEALS_QUICK_CITIES[i]) < 0) list.push(DEALS_QUICK_CITIES[i]); }
    for(var j = 0; j < list.length; j++) h += '<button type="button" class="v328dtChip" data-v328-trip="' + esc(list[j]) + '">' + (j === 0 && my.city ? '📍 ' : '') + esc(list[j]) + '</button>';
    h += '</div>';
    if(bar.getAttribute('data-v328-sig') !== h){ bar.innerHTML = h; bar.setAttribute('data-v328-sig', h); }
    bar.hidden = false;
    paintDealsPicked(cur);
    return true;
  }
  var v328DealsWasOpen = false;
  function dealsTick(){
    try{
      var box = el('v310Deals'); var open = !!(box && !box.hidden);
      if(open && !v328DealsWasOpen){
        /* 들어오면 맨 위 내 여행지 칩 + 그 나라 제휴 특가 먼저 */
        v328DealsCityShown = '';
        v328EnsureDealsTrip();
      }
      v328DealsWasOpen = open;
    }catch(e){}
  }

  /* ---------- ⑤ 커뮤니티 6패널 ✏️ 글쓰기 + 📝 내가 쓴 글 보기 ---------- */
  function commKindOf(panelId){
    if(panelId === 'v276SharePanel') return 'diary';
    if(panelId === 'v276BoardPanel') return 'board';
    if(panelId === 'v276QaPanel') return 'qa';
    return '';
  }
  function mineBtnOf(kind){ return qs('#v312Tools-' + kind + ' [data-v312-mine="1"]'); }
  function mineState(kind){
    var mb = mineBtnOf(kind);
    return !!(mb && mb.classList && mb.classList.contains('on'));
  }
  function toggleMineComm(kind){
    var mb = mineBtnOf(kind);
    if(mb){ try{ mb.click(); }catch(e0){} return true; }
    /* v312 필터 UI 가 아직 없으면 목록 글을 직접 거른다 */
    try{
      var listId = (kind === 'qa') ? 'v276QaList' : (kind === 'diary' ? 'v276DiaryList' : 'v276BoardList');
      var list = el(listId); if(!list) return false;
      var arts = qsa('article.v276post', list);
      var myAh = (window.jb276 && typeof window.jb276.ah === 'function') ? String(window.jb276.ah() || '') : '';
      var myNick = (window.jb276 && typeof window.jb276.nickLoad === 'function') ? String(window.jb276.nickLoad() || '').trim().toLowerCase() : '';
      var on = !!(list.getAttribute && list.getAttribute('data-v328-mine') === '1');
      var next = !on;
      for(var i = 0; i < arts.length; i++){
        var a = arts[i], mine = false;
        try{
          var b = a.querySelector ? a.querySelector('[data-v276-block]') : null;
          var ah = b ? String(b.getAttribute('data-v276-block') || '') : String(a.getAttribute('data-v276-ah') || '');
          if(ah && myAh && ah === myAh) mine = true;
          var nk = a.querySelector ? a.querySelector('.v276postMe') : null;
          if(!mine && nk && myNick && String(nk.textContent || '').trim().toLowerCase() === myNick) mine = true;
        }catch(e1){}
        try{ if(a.classList) a.classList.toggle('v328mineHide', next && !mine); }catch(e2){}
      }
      try{ list.setAttribute('data-v328-mine', next ? '1' : '0'); }catch(e3){}
      return true;
    }catch(e4){ return false; }
  }
  function commWrite(kind){
    try{
      if(kind === 'diary' || kind === 'board' || kind === 'qa'){
        var btn = el('v307WriteBtn-' + kind);
        if(btn){
          if(btn.classList && !btn.classList.contains('on')){ try{ btn.click(); }catch(e0){} }
          var tid = (kind === 'diary') ? 'v276DiaryTitle' : (kind === 'qa' ? 'v276QaTitle' : 'v276BoardTitle');
          var inp = el(tid);
          if(inp && inp.focus){ try{ setTimeout(function(){ inp.focus(); }, 90); }catch(e1){} }
          return true;
        }
      }
    }catch(e){}
    return false;
  }
  function openCommWrite(kind){
    /* best → 일기·코스 공유 쓰기 / deals → 여행자 보드 쓰기 */
    if(kind === 'diary'){ openCommPanel('share'); setTimeout(function(){ commWrite('diary'); }, 60); return true; }
    if(kind === 'board'){ openCommPanel('board'); setTimeout(function(){ commWrite('board'); }, 60); return true; }
    if(kind === 'qa'){ openCommPanel('qa'); setTimeout(function(){ commWrite('qa'); }, 60); return true; }
    return commWrite(kind);
  }

  /* 패널 머리(.v276ph)에 버튼 추가 */
  function addPhBtn(panelId, html, cls){
    var panel = el(panelId); if(!panel) return false;
    var ph = panel.querySelector ? panel.querySelector('.v276ph') : null; if(!ph) return false;
    if(ph.querySelector && ph.querySelector('.' + cls)) return true;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'v328btn ' + cls;
    b.innerHTML = html;
    ph.appendChild(b);
    return b;
  }
  function decorateCommPanels(){
    try{
      /* 공유(일기) · 보드 · Q&A — ✏️ 글쓰기(v307) 옆에 📝 내가 쓴 글 보기 */
      var kinds = [['v276SharePanel', 'diary'], ['v276BoardPanel', 'board'], ['v276QaPanel', 'qa']];
      for(var i = 0; i < kinds.length; i++){
        var pid = kinds[i][0], kind = kinds[i][1];
        if(!el(pid)) continue;
        var panel = el(pid);
        var b = panel.querySelector ? panel.querySelector('.v328MyBtn') : null;
        if(!b){
          b = addPhBtn(pid, esc(T('myPosts')), 'v328MyBtn');
          if(b && b.addEventListener){
            (function(kd){
              b.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} toggleMineComm(kd); setTimeout(syncMineBtns, 80); });
            })(kind);
          }
        }
      }
      /* 🏆 베스트 여행기 — ✏️ 글쓰기 + 📝 내가 쓴 글 보기 */
      var best = el('v276BestPanel');
      if(best){
        var bw = best.querySelector ? best.querySelector('.v328BestWrite') : null;
        if(!bw){
          bw = addPhBtn('v276BestPanel', esc(T('write')), 'v328BestWrite');
          if(bw && bw.addEventListener) bw.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} openCommWrite('diary'); });
        }
        var bm = best.querySelector ? best.querySelector('.v328BestMy') : null;
        if(!bm){
          bm = addPhBtn('v276BestPanel', esc(T('myPosts')), 'v328BestMy');
          if(bm && bm.addEventListener) bm.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} applyBestMine(); });
        }
      }
    }catch(e){}
  }
  function syncMineBtns(){
    try{
      var kinds = [['v276SharePanel', 'diary', '.v328MyBtn'], ['v276BoardPanel', 'board', '.v328MyBtn'], ['v276QaPanel', 'qa', '.v328MyBtn']];
      for(var i = 0; i < kinds.length; i++){
        var p = el(kinds[i][0]); if(!p) continue;
        var b = p.querySelector ? p.querySelector(kinds[i][2]) : null; if(!b) continue;
        var on = mineState(kinds[i][1]);
        if(b.classList){ if(on) b.classList.add('on'); else b.classList.remove('on'); }
        try{ b.setAttribute('aria-pressed', on ? 'true' : 'false'); }catch(e0){}
      }
    }catch(e){}
  }

  /* 베스트 여행기 — 내가 쓴 글만 보기 */
  var v328BestMine = false;
  function v328IsMineArt(art){
    try{
      if(!art) return false;
      var j = window.jb276 || null; if(!j) return false;
      var id = String(art.getAttribute ? (art.getAttribute('data-v276-post') || '') : '');
      var b = art.querySelector ? art.querySelector('[data-v276-block]') : null;
      var ah = b ? String(b.getAttribute('data-v276-block') || '') : String(art.getAttribute('data-v276-ah') || '');
      var myAh = (typeof j.ah === 'function') ? String(j.ah() || '') : '';
      if(ah && myAh && ah === myAh) return true;
      try{
        var reg = JSON.parse(localStorage.getItem('jb312_my_posts_v1') || '{}');
        if(id && reg && reg[id] != null) return true;
      }catch(e0){}
      var myNick = (typeof j.nickLoad === 'function') ? String(j.nickLoad() || '').trim().toLowerCase() : '';
      var nk = art.querySelector ? art.querySelector('.v276postMe') : null;
      var nick = nk ? String(nk.textContent || '').trim().toLowerCase() : '';
      if(myNick && nick && myNick === nick) return true;
      return false;
    }catch(e){ return false; }
  }
  function applyBestMine(){
    try{
      var list = el('v276BestList'); if(!list) return false;
      v328BestMine = !v328BestMine;
      var arts = qsa('article.v276post', list);
      for(var i = 0; i < arts.length; i++){
        var mine = v328IsMineArt(arts[i]);
        try{ if(arts[i].classList) arts[i].classList.toggle('v328mineHide', v328BestMine && !mine); }catch(e0){}
      }
      var btn = qs('#v276BestPanel .v328BestMy');
      if(btn && btn.classList){ if(v328BestMine) btn.classList.add('on'); else btn.classList.remove('on'); }
      var note = el('v328BestEmpty');
      if(v328BestMine && !note && list.parentNode){
        note = document.createElement('p'); note.id = 'v328BestEmpty'; note.className = 'v276empty';
        note.textContent = T('myPostsEmpty');
        list.parentNode.insertBefore(note, list);
      }
      if(note) note.hidden = !(v328BestMine && arts.length === 0);
      return true;
    }catch(e){ return false; }
  }

  /* 🤝 동행·번개 — 모달 머리에 ✏️ 글쓰기 + 📝 내가 쓴 글 보기 + 내 방만 보기 필터 */
  var v328MeetMine = false;
  function decorateMeet(){
    try{
      var m = el('v306MeetModal'); if(!m) return false;
      var card = m.querySelector ? m.querySelector('.v306card') : null; if(!card) return false;
      var bar = el('v328MeetBar');
      if(!bar){
        bar = document.createElement('div'); bar.id = 'v328MeetBar';
        bar.innerHTML = '<button type="button" class="v328btn pri" id="v328MeetWrite">' + esc(T('write')) + '</button>'
          + '<button type="button" class="v328btn" id="v328MeetMine">' + esc(T('myPosts')) + '</button>';
        var lead = card.querySelector ? card.querySelector('.v306lead') : null;
        if(lead && lead.parentNode === card) card.insertBefore(bar, lead.nextSibling); else card.appendChild(bar);
        onclick2(el('v328MeetWrite'), function(){
          var b = m.querySelector ? m.querySelector('[data-v306-act="meet-create"]') : null;
          if(b && b.click) b.click();
        });
        onclick2(el('v328MeetMine'), function(){
          v328MeetMine = !v328MeetMine;
          el('v328MeetMine').classList.toggle('on', v328MeetMine);
          applyMeetMine();
        });
      }
      if(!m.hidden && v328MeetMine) applyMeetMine();
      return true;
    }catch(e){ return false; }
  }
  function applyMeetMine(){
    try{
      var m = el('v306MeetModal'); if(!m) return false;
      var list = el('v306MeetList'); if(!list) return false;
      var st = (window.jb306 && window.jb306.state) ? window.jb306.state() : null;
      var items = (st && st.items) || [];
      var myNick = (window.jb276 && typeof window.jb276.nickLoad === 'function') ? String(window.jb276.nickLoad() || '').trim().toLowerCase() : '';
      var cards = qsa('.v306room', list);
      var shown = 0;
      for(var i = 0; i < cards.length; i++){
        var rid = String(cards[i].getAttribute ? (cards[i].getAttribute('data-v306-room') || '') : '');
        var item = null;
        for(var j = 0; j < items.length; j++){ if(items[j] && String(items[j].id) === rid){ item = items[j]; break; } }
        var mine = false;
        if(item && myNick && String(item.nickname || '').trim().toLowerCase() === myNick) mine = true;
        if(!mine && myNick){
          var nEl = cards[i].querySelector ? cards[i].querySelector('.v306rnick') : null;
          if(nEl && String(nEl.textContent || '').trim().toLowerCase() === myNick) mine = true;
        }
        try{ if(cards[i].classList) cards[i].classList.toggle('v328mineHide', v328MeetMine && !mine); }catch(e0){}
        if(!v328MeetMine || mine) shown++;
      }
      var note = el('v328MeetEmpty');
      if(!note && list.parentNode){
        note = document.createElement('p'); note.id = 'v328MeetEmpty'; note.className = 'v306state'; note.hidden = true;
        note.textContent = T('myPostsEmpty');
        list.parentNode.insertBefore(note, list.nextSibling);
      }
      if(note) note.hidden = !(v328MeetMine && shown === 0 && cards.length > 0);
      return true;
    }catch(e){ return false; }
  }

  /* 🎁 제휴 특가 — ✏️ 글쓰기(여행자 보드에) + 📝 내가 쓴 글 보기 */
  function decorateDeals(){
    try{
      var box = el('v310Deals'); if(!box) return false;
      if(box.hidden) return false;
      if(el('v328DealsBar')) return true;
      var bar = document.createElement('div'); bar.id = 'v328DealsBar'; bar.className = 'v328bar';
      bar.innerHTML = '<button type="button" class="v328btn pri" id="v328DealsWrite">' + esc(T('write')) + '</button>'
        + '<button type="button" class="v328btn" id="v328DealsMine">' + esc(T('myPosts')) + '</button>';
      var trip = el('v328DealsTrip');
      if(trip && trip.parentNode === box) box.insertBefore(bar, trip.nextSibling); else if(box.firstChild) box.insertBefore(bar, box.firstChild); else box.appendChild(bar);
      onclick2(el('v328DealsWrite'), function(){
        openCommPanel('board');
        setTimeout(function(){ commWrite('board'); var t = el('v276BoardTitle'); if(t && !String(t.value || '').trim()) t.value = '🎁 '; }, 120);
        toast(T('dealsWriteNote'));
      });
      onclick2(el('v328DealsMine'), function(){
        try{ if(window.v310 && typeof window.v310.dealsClose === 'function') window.v310.dealsClose(); }catch(e0){}
        openCommPanel('board');
        setTimeout(function(){
          var mb = mineBtnOf('board');
          if(mb){ if(!(mb.classList && mb.classList.contains('on'))){ try{ mb.click(); }catch(e1){} } }
          else toggleMineComm('board');
        }, 140);
      });
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ③ 하단 바로가기(도크) — 커뮤니티 아이콘 클릭 → 열기 ---------- */
  var DOCK_COMM = { cShare:1, cBoard:1, cQa:1, cMeet:1, cBest:1, cDeals:1, cFood:1 };
  try{
    if(typeof document !== 'undefined' && document.addEventListener && !window.__v328dockclick){
      window.__v328dockclick = true;
      document.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0, id = '';
        while(n && d < 8){
          try{ if(n.getAttribute){ var v = String(n.getAttribute('data-v269-run') || ''); if(v){ id = v; break; } } }catch(e0){}
          n = n.parentNode; d++;
        }
        if(!id || !DOCK_COMM[id]) return;
        try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
        openTool(id);
      }, true);
    }
  }catch(e){}

  /* ---------- 주기 점검 (드로어·패널·모달이 동적으로 만들어지므로 가볍게 반복) ---------- */
  function tick(){
    if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v328Tick')) return;
    try{ decorateCommPanels(); }catch(e0){}
    try{ syncMineBtns(); }catch(e1){}
    try{ dealsTick(); }catch(e2){}
    try{ decorateDeals(); }catch(e3){}
    try{ decorateMeet(); }catch(e4){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    tick();
    try{ setInterval(tick, 1500); }catch(e1){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb328 = {
        version:328, i18n:V328_T, T:T, t:T, lang:v328Lang,
        openTool:openTool, openCommPanel:openCommPanel, openDeals:openDeals, openFood:openFood,
        myCity:v328MyCity, ensureDealsTrip:v328EnsureDealsTrip,
        toggleMine:function(kind){ return kind === 'best' ? applyBestMine() : toggleMineComm(kind); },
        commWrite:commWrite, openCommWrite:openCommWrite,
        decorate:function(){ decorateCommPanels(); decorateMeet(); decorateDeals(); dealsTick(); }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
