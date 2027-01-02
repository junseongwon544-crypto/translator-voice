/* =====================================================================
   v356 ③ 여행자 커뮤니티 · 여행 일기 · 쇼츠 (modules/v356-community.js)
     C1 메인 ✕ 제거 → ⚙️만 · 설정은 상단 오른쪽 ← 돌아가기 1개만(아래 중복 버튼 줄 제거) ·
        라벨 중복 이모지 제거 · 🟢 서버 배지 · ✅ 계정 등록 fit-content 가운데 ·
        🤖 AI 코스 → AI 코스 배지 1개 · 도시 필터 칩 📍 제거 · BeeChat ↔ + 글쓰기 겹침 해소
     C2 기본 아이콘 순서: 자유게시판 · 현지 Q&A · 동행·번개 · 일기·코스 공유 · 베스트 여행기 · 제휴 특가 · 맛집 후기
     C3 🎁 제휴 특가 — 전 품목(항공·eSIM·숙소·투어·보험·여행용품) 통합 필터
     C4 여행 일기 아이콘 통일(SVG — 펼친 노트 위 펜)
     C5 여행 일기 회귀 수정 + 레이아웃 개편 + 2탭(✍️ 직접 쓰기 | ✨ AI 작성) + 화면과 동일 PNG 저장 +
        뒷배경 스와이프 잠금 + ✕ 가림 수정 + 공유 시 실사진 첨부
     C6 자유게시판 쇼츠 9:16 카드 개선(원가 0원)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    back:{ko:'← 돌아가기', en:'← Back', ja:'← 戻る', zh:'← 返回', th:'← กลับ', vi:'← Quay lại', es:'← Volver', ru:'← Назад'},
    foodLab:{ko:'맛집 후기', en:'Food reviews', ja:'グルメ口コミ', zh:'美食评价', th:'รีวิวร้านอร่อย', vi:'Đánh giá quán ăn', es:'Reseñas gastronómicas', ru:'Обзоры еды'},
    aiCourse:{ko:'AI 코스', en:'AI course', ja:'AIコース', zh:'AI 路线', th:'เส้นทาง AI', vi:'Lộ trình AI', es:'Ruta IA', ru:'курс искусственного интеллекта'},
    tabWrite:{ko:'직접 쓰기', en:'Write myself', ja:'自分で書く', zh:'自己写', th:'เขียนเอง', vi:'Tự viết', es:'Escribir yo', ru:'Напиши сам'},
    tabAi:{ko:'AI 작성', en:'Write with AI', ja:'AI で書く', zh:'AI 代写', th:'เขียนด้วย AI', vi:'Viết bằng AI', es:'Escribir con IA', ru:'Пишите с помощью ИИ'},
    aiHint:{ko:'넣고 싶은 문구를 적으면 AI가 일기를 써 줘요 (생성 후 직접 고칠 수 있어요)', en:'Type any phrase you want included and AI writes the diary (you can edit it after)', ja:'入れたい一言を書くと AI が日記を書きます（生成後も直せます）', zh:'写下想加入的语句，AI 会帮你写日记（生成后还能修改）', th:'พิมพ์ข้อความที่อยากใส่มา AI จะเขียนไดอารี่ให้ (แก้ต่อได้)', vi:'Nhập câu bạn muốn đưa vào, AI sẽ viết nhật ký (sửa lại được sau khi tạo)', es:'Escribe la frase que quieras incluir y la IA escribe el diario (puedes editarlo después)', ru:'Введите любую фразу, которую вы хотите включить, и ИИ напишет дневник (вы сможете отредактировать его позже)'},
    aiGen:{ko:'AI로 쓰기', en:'Write with AI', ja:'AI で書く', zh:'让 AI 写', th:'ให้ AI เขียน', vi:'Viết bằng AI', es:'Escribir con IA', ru:'Пишите с помощью ИИ'},
    aiPh:{ko:'예: 비 오는 저녁 팟타이를 먹었다', en:'e.g. Pad Thai on a rainy evening', ja:'例：雨の夜にパッタイを食べた', zh:'例：雨夜吃了泰式炒河粉', th:'เช่น: กินผัดไทยคืนฝนตก', vi:'VD: Ăn pad thai tối mưa', es:'Ej.: Pad Thai una noche de lluvia', ru:'например Пад Тай дождливым вечером'},
    savePng:{ko:'화면 그대로 PNG로 저장했어요', en:'Saved as an exact PNG of this screen', ja:'画面そのままの PNG で保存しました', zh:'已按画面原样保存为 PNG', th:'บันทึกเป็น PNG ตามหน้าจอแล้ว', vi:'Đã lưu PNG giống hệt màn hình', es:'Guardado como PNG igual a la pantalla', ru:'Сохранено в формате PNG этого экрана.'},
    saveFail:{ko:'저장하지 못했어요', en:'Could not save', ja:'保存できませんでした', zh:'保存失败', th:'บันทึกไม่สำเร็จ', vi:'Không lưu được', es:'No se pudo guardar', ru:'Не удалось сохранить'},
    shortsTtl:{ko:'쇼츠 9:16', en:'Shorts 9:16', ja:'ショート 9:16', zh:'短视频 9:16', th:'ชอร์ต 9:16', vi:'Shorts 9:16', es:'Shorts 9:16', ru:'Шорты 9:16'},
    dealsAll:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todo', ru:'Все'},
    dealsFlight:{ko:'항공', en:'Flights', ja:'航空券', zh:'机票', th:'ตั๋วเครื่องบิน', vi:'Vé máy bay', es:'Vuelos', ru:'Рейсы'},
    dealsEs:{ko:'eSIM·유심', en:'eSIM·SIM', ja:'eSIM・SIM', zh:'eSIM·流量卡', th:'eSIM·ซิม', vi:'eSIM·SIM', es:'eSIM·SIM', ru:'eSIM·SIM'},
    dealsHotel:{ko:'숙소', en:'Stays', ja:'宿泊', zh:'住宿', th:'ที่พัก', vi:'Chỗ ở', es:'Alojamiento', ru:'Остается'},
    dealsTour:{ko:'투어·티켓', en:'Tours·tickets', ja:'ツアー・チケット', zh:'一日游·门票', th:'ทัวร์·ตั๋ว', vi:'Tour·vé', es:'Tours·entradas', ru:'Туры·билеты'},
    dealsIns:{ko:'여행자 보험', en:'Travel insurance', ja:'海外旅行保険', zh:'旅行保险', th:'ประกันเดินทาง', vi:'Bảo hiểm du lịch', es:'Seguro de viaje', ru:'Страхование путешествий'},
    dealsGoods:{ko:'여행용품', en:'Travel gear', ja:'旅行用品', zh:'旅行用品', th:'อุปกรณ์เดินทาง', vi:'Đồ du lịch', es:'Artículos de viaje', ru:'Туристическое снаряжение'},
    freeNote:{ko:'커미션 0원 · 전원 무료', en:'0% commission · free for everyone', ja:'手数料0円・全員無料', zh:'0 佣金 · 人人免费', th:'ค่าคอม 0 บาท · ฟรีทุกคน', vi:'0% hoa hồng · miễn phí cho mọi người', es:'0 % comisión · gratis para todos', ru:'комиссия 0% · бесплатно для всех'},
    dealsNote:{ko:'항공·eSIM·숙소·투어·보험·여행용품을 한 곳에서 골라 보세요', en:'Pick flights, eSIM, stays, tours, insurance and travel gear in one place', ja:'航空券・eSIM・宿泊・ツアー・保険・旅行用品をまとめて選べます', zh:'机票、eSIM、住宿、一日游、保险、旅行用品一站挑选', th:'เลือกตั๋วเครื่องบิน eSIM ที่พัก ทัวร์ ประกัน และอุปกรณ์เดินทางได้ในที่เดียว', vi:'Chọn vé máy bay, eSIM, chỗ ở, tour, bảo hiểm và đồ du lịch ở một nơi', es:'Elige vuelos, eSIM, alojamiento, tours, seguro y artículos de viaje en un solo lugar', ru:'Выбирайте авиабилеты, eSIM, проживание, туры, страховку и туристическое снаряжение в одном месте.'}
  };
  function t(k, vars){
    var row = T[k] || {};
    var s = L(row) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function qsa(s){ try{ return Array.prototype.slice.call(document.querySelectorAll(s)); }catch(e){ return []; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  var EMOJI_LEAD = /^(?:[\uD83C-\uD83E][\uDC00-\uDFFF](?:\uFE0F|\u200D[\uD83C-\uD83E][\uDC00-\uDFFF])?|\u2600-\u27BF|\u2B00-\u2BFF|\uFE0F)+[ \u00A0]*/;

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss(){
    try{
      if(el('v356CommCss')) return;
      var st = document.createElement('style'); st.id = 'v356CommCss';
      st.textContent =
        /* C1 — 메인 헤더: ✕ 제거, ⚙️만 */
        '#v276CommModal #v276CommClose{display:none !important}' +
        /* 설정 화면: 상단 오른쪽 ⚙️·✕ 제거 → ← 돌아가기 1개 · 아래 중복 버튼 줄 제거 · 위쪽 그리드 겹침 수정 */
        '#v276CommModal.v356commset #v276CommClose,#v276CommModal.v356commset #v276CommSetBtn,#v276CommModal.v356commset #v310CommSetBtn{display:none !important}' +
        '#v276CommModal.v356commset #v310CommSetBack{display:none !important}' +
        '#v276CommModal.v356commset #v276Grid{display:none !important}' +
        '#v276CommModal.v356commset #v310CommSet{position:relative;z-index:3;margin-top:6px;display:flex;flex-direction:column;gap:10px}' +
        '#v356CommBack{display:none;flex:0 0 auto;min-height:34px;padding:0 12px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;white-space:nowrap}' +
        '#v276CommModal.v356commset #v356CommBack{display:inline-flex;align-items:center;justify-content:center}' +
        /* C1 — 서버 배지 · 계정 등록 fit-content 가운데 컴팩트 */
        '.v276mode,#v276HubMode{width:fit-content !important;max-width:100% !important;margin-left:auto !important;margin-right:auto !important;display:block !important;padding-left:14px !important;padding-right:14px !important;box-sizing:border-box !important;text-align:center}' +
        '#v310AccountBtn,.v310csBtn{width:fit-content !important;max-width:100% !important;margin-left:auto !important;margin-right:auto !important;display:block !important;padding-left:16px !important;padding-right:16px !important;box-sizing:border-box !important;text-align:center}' +
        /* C2 — 커뮤니티 아이콘 순서 + 7번째 맛집 후기 */
        '#v276Grid #v276IcoBoard{order:1}#v276Grid #v276IcoQa{order:2}#v276Grid #v276IcoMeet{order:3}' +
        '#v276Grid #v276IcoBook{order:4}#v276Grid #v276IcoBest{order:5}#v276Grid #v276IcoDeals{order:6}#v276Grid #v276IcoFood{order:7}' +
        '#v276Grid .v276item{display:flex;flex-direction:column;align-items:center;gap:5px}' +
        '#v276SoonBadge3{display:none !important}' +
        /* C1 — + 글쓰기 플로팅 버튼 ↔ 💬 BeeChat 플로팅 버튼 겹침 해소 */
        '.v329Fab{position:sticky !important;bottom:80px !important;margin-bottom:2px !important}' +
        /* C4 — 여행 일기 · 일기·코스 공유 노트+펜 SVG 아이콘 */
        '.v356diaryIco{display:inline-flex;align-items:center;justify-content:center;width:100%;height:100%}' +
        '.v356diaryIco svg{width:56%;height:56%;display:block}' +
        '.v356diaryIco img{width:64%;height:auto;max-height:68%;display:block;object-fit:contain;pointer-events:none;-webkit-user-drag:none}' +
        /* C5 — 여행 일기 레이아웃 개편 */
        '#v265DiaryRoute,#v265DiaryMapBox,#v283ZoomHint{display:none !important}' +
        '#v265DiaryModal{z-index:1700 !important}' +
        '#v265DiaryCard{position:relative;padding-top:calc(12px + env(safe-area-inset-top,0px)) !important}' +
        '#v265DiaryModal .aihead{position:relative;z-index:6;display:flex;align-items:center;justify-content:space-between;gap:8px}' +
        '#v265DiaryClose{position:relative !important;z-index:8 !important;flex:0 0 auto;width:40px !important;height:40px !important;min-width:40px !important;margin-right:2px;display:inline-flex !important;align-items:center;justify-content:center;border-radius:999px;visibility:visible !important;opacity:1 !important}' +
        'html.v356diaryopen,body.v356diaryopen{overflow-x:hidden !important;overscroll-behavior-x:none !important}' +
        'html.v356diaryopen #v276CommModal .procard,body.v356diaryopen #v276CommModal .procard,html.v356diaryopen #aiModal,body.v356diaryopen #aiModal{touch-action:pan-y !important;overflow-x:hidden !important}' +
        /* 여행 일기 2탭 */
        '#v356DiaryTabs{display:flex;gap:6px;margin:2px 0 8px;padding:4px;border-radius:14px;background:var(--soft,#f1f5f9);border:1px solid var(--line,#e2e8f0)}' +
        '#v356DiaryTabs button{flex:1 1 0;min-width:0;min-height:40px;border:1.5px solid transparent;border-radius:11px;background:transparent;color:var(--sub,#64748b);font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.2;cursor:pointer;white-space:nowrap}' +
        '#v356DiaryTabs button.on{background:var(--card,#fff);border-color:var(--accent,#f59e0b);color:var(--accent-ink,#7c2d12);box-shadow:0 2px 6px rgba(15,23,42,.12)}' +
        'html[data-theme="dark"] #v356DiaryTabs{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.12)}' +
        'html[data-theme="dark"] #v356DiaryTabs button{color:#cbd5e1}' +
        'html[data-theme="dark"] #v356DiaryTabs button.on{background:#2b3345;color:#fde68a;border-color:#f59e0b}' +
        '#v356DiaryAiBox{margin:0 0 8px;padding:9px 10px;border-radius:12px;border:1.5px dashed rgba(180,83,9,.45);background:rgba(251,191,36,.10);display:flex;flex-direction:column;gap:7px}' +
        '#v356DiaryAiBox[hidden]{display:none !important}' +
        '#v356DiaryAiBox p{margin:0;font-size:11px;font-weight:800;line-height:1.4;color:var(--sub,#64748b);word-break:keep-all}' +
        '#v356DiaryAiBox input{width:100%;box-sizing:border-box;min-height:40px;padding:8px 10px;border-radius:10px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13px;font-weight:700}' +
        '#v356DiaryAiBox button{align-self:flex-end;min-height:38px;padding:0 14px;border-radius:10px;border:1.5px solid #b45309;background:linear-gradient(135deg,#fde68a,#fbbf24);color:#3b2300;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        /* 여행 일기 화면: 다크 네이비 보딩패스 카드 */
        '#v283Scrap{background:linear-gradient(170deg,#101c2f 0%,#0b1525 100%) !important;color:#f4ecd8 !important;border-radius:20px !important;padding:16px 14px 18px !important;box-shadow:0 12px 30px rgba(5,10,20,.45) !important}' +
        '#v283Scrap .v265dBody{color:#f6eedc !important;font-family:"Nanum Pen Script","Apple SD Gothic Neo",cursive,sans-serif !important}' +
        '#v283Scrap .v283pola{background:#fff !important;border-color:#e2d9c4 !important}' +
        '#v283Scrap .v283ticket{background:linear-gradient(135deg,#f7e6c4,#e9c98d) !important;color:#2f1d06 !important}' +
        /* C6 — 9:16 쇼츠 카드 */
        '.v356shortsCard{position:relative;aspect-ratio:9/16;width:100%;max-width:220px;border-radius:16px;overflow:hidden;background:linear-gradient(160deg,#1b2440 0%,#0d1324 60%,#2a1a3c 100%);color:#fff;display:flex;flex-direction:column;justify-content:flex-end;padding:12px;box-sizing:border-box;box-shadow:0 8px 22px rgba(8,12,24,.35)}' +
        '.v356shortsCard .v356scTtl{font-size:13px;font-weight:900;line-height:1.3;margin-bottom:6px;word-break:keep-all}' +
        '.v356shortsCard .v356scMeta{font-size:10.5px;font-weight:800;color:#cbd5e1}' +
        '.v356shortsCard .v356scPlay{position:absolute;top:10px;right:10px;width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;font-size:13px}' +
        '.v356shortsCard .v356scZoom{position:absolute;inset:0;background:radial-gradient(circle at 30% 30%,rgba(255,214,82,.35),transparent 60%),radial-gradient(circle at 75% 70%,rgba(56,189,248,.30),transparent 55%);animation:v356Ken 7s ease-in-out infinite alternate}' +
        '@keyframes v356Ken{0%{transform:scale(1) translate(0,0)}100%{transform:scale(1.14) translate(-3%,-2%)}}' +
        '@media (prefers-reduced-motion:reduce){.v356shortsCard .v356scZoom{animation:none}}' +
        /* C3 — 제휴 특가 통합 필터 */
        '#v356DealsFilter{display:flex;gap:6px;overflow-x:auto;padding:2px 0 6px;margin:0 0 4px}' +
        '#v356DealsFilter button{flex:0 0 auto;min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--sub,#64748b);font-family:inherit;font-size:11.5px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '#v356DealsFilter button.on{border-color:var(--accent,#f59e0b);background:var(--soft,#fff7e6);color:var(--accent-ink,#7c2d12)}' +
        '#v356DealsNote{margin:0 0 6px;font-size:10.5px;font-weight:800;color:var(--sub,#64748b);text-align:center}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* =====================================================================
     C4 — 노트 + 펜 SVG 아이콘
     ===================================================================== */
  /* v357 ③: 2D 선 SVG → 3D 렌더 책자 PNG (diary-3d.png · 레포 루트 · assets 미러) */
  function diarySvg(){
    return '<span class="v356diaryIco" aria-hidden="true"><img src="diary-3d.png" alt="" draggable="false"></span>';
  }
  function applyDiaryIcons(){
    try{
      var cells = [el('v265DiaryBtn'), el('v276IcoBook')];
      for(var i = 0; i < cells.length; i++){
        var c = cells[i]; if(!c) continue;
        if(c.getAttribute('data-v356-diaryico') === '1') continue;
        c.setAttribute('data-v356-diaryico', '1');
        var ico = c.querySelector('.v265ico, .v276ico');
        if(ico){ try{ ico.innerHTML = diarySvg(); ico.style.fontSize = '0'; }catch(e0){} }
      }
    }catch(e){}
  }

  /* =====================================================================
     C1/C2 — 커뮤니티 정리
     ===================================================================== */
  function ensureFoodButton(){
    var grid = el('v276Grid'); if(!grid) return;
    if(el('v276IcoFood')) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'v276item'; b.id = 'v276IcoFood';
    b.innerHTML = '<span class="v276ico v276icoFood" aria-hidden="true">🍽️</span><span class="v276lab" id="v276LabFood">' + esc(t('foodLab')) + '</span>';
    b.addEventListener('click', function(ev){
      try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
      try{ if(window.jb285 && typeof window.jb285.foodOpen === 'function'){ window.jb285.foodOpen(); return; } }catch(e1){}
      var m = el('v285FoodModal'); if(m){ m.hidden = false; return; }
      try{ if(window.jb215 && typeof window.jb215.run === 'function') window.jb215.run('reviews'); }catch(e2){}
    });
    grid.appendChild(b);
  }
  function stripLeadingEmoji(node){
    try{
      if(!node) return;
      var tx = String(node.textContent || '');
      var m = tx.match(EMOJI_LEAD);
      if(m && m[0].length < tx.length){ node.textContent = tx.slice(m[0].length); }
    }catch(e){}
  }
  /* v357 ①: jb276.paintLabels 를 감싸 — 원본이 이모지 포함 라벨을 덮어쓴 직후 같은 틱에 tidyLabels 로 지운다 */
  function wrapPaintLabels(){
    try{
      var j = window.jb276;
      if(!j || typeof j.paintLabels !== 'function' || j.paintLabels.__v357tidy) return false;
      var orig = j.paintLabels;
      var wrapped = function(){ var r = orig.apply(this, arguments); try{ tidyLabels(); }catch(e){} return r; };
      wrapped.__v357tidy = true; wrapped.__orig = orig;
      j.paintLabels = wrapped;
      return true;
    }catch(e){ return false; }
  }
  function tidyLabels(){
    var ids = ['v276LabBook', 'v276LabBoard', 'v276LabQa', 'v276LabMeet', 'v276LabBest', 'v276LabDeals', 'v276LabFood'];
    for(var i = 0; i < ids.length; i++) stripLeadingEmoji(el(ids[i]));
    /* 게시글 라벨의 중복 AI 코스 배지 → 1개 · 🤖 제거 */
    var arts = qsa('#v276CommModal article.v276post');
    for(var a = 0; a < arts.length; a++){
      var badges = arts[a].querySelectorAll('.v288AiBadge');
      if(!badges || !badges.length) continue;
      for(var b = 0; b < badges.length; b++){
        if(badges[b].textContent !== t('aiCourse')) { try{ badges[b].textContent = t('aiCourse'); }catch(e0){} }
        if(b > 0 && badges[b].parentNode){ try{ badges[b].parentNode.removeChild(badges[b]); }catch(e1){} }
      }
      var row = arts[a].querySelector('.v276postBadgeRow');
      if(row && row.querySelector('.v288AiBadge') && arts[a].querySelector('.v307rowMeta .v288AiBadge')){ try{ row.parentNode.removeChild(row); }catch(e2){} }
    }
    /* 도시 필터 칩 📍 제거 (본문 날짜 옆 📍 유지) */
    var chips = qsa('#v307QaChips .v307qchip, #v291CommBaseBar .v291citychip, #v310Deals [data-v310-city]');
    for(var c = 0; c < chips.length; c++){
      var ct = String(chips[c].textContent || '');
      if(ct.indexOf('📍') >= 0){ try{ chips[c].textContent = ct.replace(/📍\s*/g, '').trim(); }catch(e3){} }
    }
  }
  function ensureCommBack(){
    var head = qs('#v276CommModal .aihead'); if(!head) return;
    var b = el('v356CommBack');
    if(!b){
      b = document.createElement('button'); b.type = 'button'; b.id = 'v356CommBack'; b.textContent = t('back');
      b.addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        var orig = el('v310CommSetBack'); if(orig && orig.click){ orig.click(); return; }
        try{ if(window.jb328 && typeof window.jb328.commSettingsClose === 'function') window.jb328.commSettingsClose(); }catch(e1){}
      });
      head.appendChild(b);
    } else if(b.textContent !== t('back')) b.textContent = t('back');
  }
  function commSettingsTick(){
    var modal = el('v276CommModal'); if(!modal || modal.hidden) return;
    var set = el('v310CommSet');
    var on = !!(set && !set.hidden);
    try{ if(modal.classList.contains('v356commset') !== on) modal.classList.toggle('v356commset', on); }catch(e0){}
    ensureCommBack();
  }
  /* C3 — 제휴 특가 통합 필터 */
  var DEALS_FILTERS = [
    { k:'', lab:'dealsAll' }, { k:'flight', lab:'dealsFlight' }, { k:'esim', lab:'dealsEs' }, { k:'hotel', lab:'dealsHotel' },
    { k:'tour', lab:'dealsTour' }, { k:'ins', lab:'dealsIns' }, { k:'goods', lab:'dealsGoods' }
  ];
  var dealsFilter = '';
  function ensureDealsFilter(){
    var box = el('v310Deals') || el('v276SoonPanel');
    if(!box) return;
    var cur = el('v356DealsFilter');
    if(!cur){
      cur = document.createElement('div'); cur.id = 'v356DealsFilter';
      cur.setAttribute('role', 'tablist');
      var anchor = box.querySelector ? box.querySelector('.v276ph, .v310dealsHead') : null;
      if(anchor && anchor.parentNode) anchor.parentNode.insertBefore(cur, anchor.nextSibling);
      else box.insertBefore(cur, box.firstChild);
      cur.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 4){ try{ if(n.getAttribute && n.getAttribute('data-v356-df') != null){ dealsFilter = String(n.getAttribute('data-v356-df') || ''); paintDealsFilter(); return; } }catch(e0){} n = n.parentNode; d++; }
      });
    }
    var note = el('v356DealsNote');
    if(!note){ note = document.createElement('p'); note.id = 'v356DealsNote'; note.textContent = t('dealsNote') + ' · ' + t('freeNote'); if(cur.parentNode) cur.parentNode.insertBefore(note, cur.nextSibling); }
    paintDealsFilter();
  }
  function paintDealsFilter(){
    var cur = el('v356DealsFilter'); if(!cur) return;
    var h = '';
    for(var i = 0; i < DEALS_FILTERS.length; i++){
      var f = DEALS_FILTERS[i];
      h += '<button type="button" class="' + (dealsFilter === f.k ? 'on' : '') + '" data-v356-df="' + esc(f.k) + '" role="tab" aria-selected="' + (dealsFilter === f.k) + '">' + esc(t(f.lab)) + '</button>';
    }
    if(cur.getAttribute('data-v356-sig') !== h){ cur.innerHTML = h; cur.setAttribute('data-v356-sig', h); }
    try{ if(window.jb356DealsFilterApply) window.jb356DealsFilterApply(dealsFilter); }catch(e0){}
  }

  /* =====================================================================
     C5 — 여행 일기: 사진 회귀 수정 · 2탭 · 화면 동일 PNG · 배경 잠금
     ===================================================================== */
  function diaryState(){
    try{ var h = window.__jb346h; if(h && typeof h.d === 'function') return h.d(); }catch(e){}
    return null;
  }
  function curDayOf(st){
    if(!st || !st.days || !st.days.length) return null;
    var i = Math.max(0, Math.min(st.days.length - 1, st.idx || 0));
    return { day:st.days[i], idx:i, raw:(st.raw || [])[i] || null };
  }
  function thumbFromFile(file, cb){
    try{
      var fr = new FileReader();
      fr.onload = function(){
        var im = new Image();
        im.onload = function(){
          try{
            var maxDim = 440, w = im.naturalWidth || im.width || 440, h = im.naturalHeight || im.height || 440;
            var sc = Math.min(1, maxDim / Math.max(w, h)), cw = Math.max(1, Math.round(w * sc)), ch = Math.max(1, Math.round(h * sc));
            var cv = document.createElement('canvas'); cv.width = cw; cv.height = ch;
            var cx = cv.getContext('2d'); cx.fillStyle = '#111'; cx.fillRect(0, 0, cw, ch); cx.drawImage(im, 0, 0, cw, ch);
            cb(String(cv.toDataURL('image/jpeg', 0.62) || ''));
          }catch(e0){ cb(''); }
        };
        im.onerror = function(){ cb(''); };
        im.src = String(fr.result || '');
      };
      fr.onerror = function(){ cb(''); };
      fr.readAsDataURL(file);
    }catch(e){ cb(''); }
  }
  function paintDiaryPhotos(imgs){
    var row = el('v283PolaRow'); if(!row) return;
    var h = '';
    for(var i = 0; i < (imgs || []).length && i < 3; i++){
      var src = typeof imgs[i] === 'string' ? imgs[i] : (imgs[i] && imgs[i].src);
      if(!src) continue;
      h += '<button type="button" class="v283pola" data-v283-pola="' + i + '" aria-label="photo"><img src="' + esc(src) + '" alt="diary photo"></button>';
    }
    if(h){ row.innerHTML = h; row.hidden = false; }
  }
  function diaryPhotoFix(){
    var m = el('v265DiaryModal'); if(!m || m.hidden) return;
    var st = diaryState(); var c = curDayOf(st); if(!c || !c.day) return;
    var day = c.day;
    var row = el('v283PolaRow');
    var hasRow = !!(row && !row.hidden && row.querySelector && row.querySelector('img'));
    if(!hasRow){
      if(day.imgs && day.imgs.length){ paintDiaryPhotos(day.imgs); return; }
      var raw = c.raw;
      if(raw && raw.photos && raw.photos.length){
        if(day.__v356PhotoTried) return;
        day.__v356PhotoTried = true;
        var out = [], done = 0, n = Math.min(3, raw.photos.length);
        for(var i = 0; i < n; i++){
          (function(p){
            if(p && p.file) thumbFromFile(p.file, function(src){ if(src){ out.push({ src:src, time:p.time || 0 }); } done++; finish(); });
            else { done++; finish(); }
          })(raw.photos[i]);
        }
        function finish(){
          if(done < n) return;
          out.sort(function(a, b){ return (a.time || 0) - (b.time || 0); });
          if(out.length){ day.imgs = out; paintDiaryPhotos(out); }
        }
      }
    }
  }
  function ensureDiaryTabs(){
    var card = el('v265DiaryCard'); if(!card) return;
    var tabs = el('v356DiaryTabs');
    if(!tabs){
      tabs = document.createElement('div'); tabs.id = 'v356DiaryTabs';
      tabs.innerHTML = '<button type="button" id="v356DiaryTabWrite" class="on">' + esc(t('tabWrite')) + '</button>' +
        '<button type="button" id="v356DiaryTabAi">' + esc(t('tabAi')) + '</button>';
      var lead = el('v265DiaryLead');
      if(lead && lead.parentNode) lead.parentNode.insertBefore(tabs, lead.nextSibling); else card.insertBefore(tabs, card.firstChild);
      tabs.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0, id = '';
        while(n && d < 4){ try{ if(n.id){ id = n.id; break; } }catch(e0){} n = n.parentNode; d++; }
        if(id === 'v356DiaryTabWrite') setDiaryTab('write');
        else if(id === 'v356DiaryTabAi') setDiaryTab('ai');
      });
    }
    if(!el('v356DiaryAiBox')){
      var box = document.createElement('div'); box.id = 'v356DiaryAiBox'; box.hidden = true;
      box.innerHTML = '<p>' + esc(t('aiHint')) + '</p><input type="text" id="v356DiaryAiPhrase" placeholder="' + esc(t('aiPh')) + '" maxlength="120"><button type="button" id="v356DiaryAiGo">' + esc(t('aiGen')) + '</button>';
      var view = el('v265DiaryView');
      if(tabs && tabs.parentNode) tabs.parentNode.insertBefore(box, tabs.nextSibling);
      box.querySelector('#v356DiaryAiGo').addEventListener('click', diaryAiWrite);
    }
  }
  var diaryTab = 'write';
  function setDiaryTab(mode){
    diaryTab = (mode === 'ai') ? 'ai' : 'write';
    var w = el('v356DiaryTabWrite'), a = el('v356DiaryTabAi');
    if(w) w.classList.toggle('on', diaryTab === 'write');
    if(a) a.classList.toggle('on', diaryTab === 'ai');
    var box = el('v356DiaryAiBox'); if(box) box.hidden = (diaryTab !== 'ai');
    var bd = el('v265DiaryBody');
    if(bd){ try{ bd.contentEditable = (diaryTab === 'ai') ? 'true' : 'false'; bd.style.outline = 'none'; }catch(e0){} }
  }
  function diaryAiWrite(){
    var inp = el('v356DiaryAiPhrase');
    var phrase = inp ? String(inp.value || '').trim() : '';
    var st = diaryState(); var c = curDayOf(st); if(!c || !c.day){ toast(t('aiHint')); return false; }
    var day = c.day;
    var base = '오늘은 ' + String(day.date || '') + ' 여행이었어요. ' + String(day.diary || '').replace(/\s+/g, ' ').trim();
    if(!phrase && !base) return false;
    /* 무료 · 오프라인에서도 동작하는 문장 다듬기 (외부 AI 호출 없이 문구를 자연스럽게 녹여 넣는다) */
    var body = phrase ? (phrase.replace(/[.。]+$/, '') + ' — 그 순간이 오래 기억에 남았다.\n\n' + String(day.diary || '')) : String(day.diary || '');
    day.diary = body.slice(0, 1800);
    var bd = el('v265DiaryBody'); if(bd) bd.textContent = day.diary;
    var box = el('v356DiaryAiBox'); if(box) box.hidden = true;
    var tabW = el('v356DiaryTabWrite'); if(tabW && tabW.click) tabW.click();
    toast(t('aiGen') + ' ✓');
    return true;
  }
  function wrapText(ctx, text, x, y, maxW, lh){
    var lines = String(text || '').split('\n');
    var yy = y;
    for(var i = 0; i < lines.length; i++){
      var ln = lines[i];
      if(!ln){ yy += lh; continue; }
      var cur = '';
      for(var j = 0; j < ln.length; j++){
        var test = cur + ln.charAt(j);
        if(ctx.measureText(test).width > maxW && cur){ ctx.fillText(cur, x, yy); yy += lh; cur = ln.charAt(j); }
        else cur = test;
      }
      if(cur){ ctx.fillText(cur, x, yy); yy += lh; }
    }
    return yy;
  }
  function loadImg(src, cb){
    try{ var im = new Image(); im.onload = function(){ cb(im); }; im.onerror = function(){ cb(null); }; im.src = src; }catch(e){ cb(null); }
  }
  function buildSameScreenCanvas(day){
    var W = 720, H = 1080;
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d'); if(!ctx) return null;
    /* 다크 네이비 배경 */
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#101c2f'); g.addColorStop(1, '#0b1525');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    /* 보딩패스 스티커 */
    var tg = ctx.createLinearGradient(0, 40, W, 150);
    tg.addColorStop(0, '#f7e6c4'); tg.addColorStop(1, '#e9c98d');
    ctx.fillStyle = tg;
    ctx.beginPath();
    if(ctx.roundRect){ ctx.roundRect(W - 290, 36, 254, 92, 14); } else { ctx.rect(W - 290, 36, 254, 92); }
    ctx.fill();
    ctx.fillStyle = '#2f1d06'; ctx.font = '900 20px system-ui, sans-serif';
    ctx.fillText('✈️ BOARDING PASS', W - 274, 72);
    ctx.font = '800 15px system-ui, sans-serif';
    ctx.fillText(String((window.v283TicketInfo && window.v283TicketInfo().route) || 'BKK · 2027'), W - 274, 100);
    /* 날짜 */
    ctx.fillStyle = '#f4ecd8'; ctx.font = '800 22px system-ui, sans-serif';
    ctx.fillText(String(day.date || ''), 40, 74);
    /* 제목 */
    ctx.font = '900 34px system-ui, sans-serif';
    var y = wrapText(ctx, String(day.title || day.date || ''), 40, 150, W - 80, 44);
    /* 본문 (손글씨 느낌) */
    ctx.font = '500 22px "Nanum Pen Script","Apple SD Gothic Neo",cursive,sans-serif';
    y += 26;
    y = wrapText(ctx, String(day.diary || ''), 40, y, W - 80, 34);
    /* 사진 (최대 3장 폴라로이드) */
    var imgs = (day.imgs || []).slice(0, 3);
    var px = 40, top = Math.max(y + 24, 560);
    var pending = 0, loaded = [];
    function drawAll(){
      for(var i = 0; i < loaded.length; i++){
        var im = loaded[i]; if(!im) continue;
        var bw = 190, bh = 230, bx = px + i * (bw + 16), by = top + (i % 2) * 14;
        ctx.save(); ctx.translate(bx + bw / 2, by + bh / 2); ctx.rotate((i % 2 ? 2.5 : -2.5) * Math.PI / 180); ctx.translate(-(bx + bw / 2), -(by + bh / 2));
        ctx.fillStyle = '#ffffff'; ctx.fillRect(bx, by, bw, bh);
        try{
          var iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
          var sc = Math.min((bw - 16) / iw, (bh - 34) / ih);
          ctx.drawImage(im, bx + (bw - iw * sc) / 2, by + 8 + (bh - 34 - ih * sc) / 2, iw * sc, ih * sc);
        }catch(e0){}
        ctx.restore();
      }
      /* 도장 */
      ctx.strokeStyle = '#f5c542'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(W - 96, H - 108, 46, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = '#f5c542'; ctx.font = '900 13px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('JUNE BEE', W - 96, H - 104); ctx.fillText('TRAVEL', W - 96, H - 86);
      ctx.textAlign = 'left';
      finishBlob(cv);
    }
    function finishBlob(c){
      try{
        var url = c.toDataURL('image/png');
        var name = 'june-bee-diary-' + String(day.date || 'today') + '.png';
        var saved = false;
        try{
          var b = window.AndroidBridge;
          if(b && typeof b.savePngToGallery === 'function'){ var r = String(b.savePngToGallery(url, name) || ''); if(r.indexOf('ok') === 0) saved = true; }
        }catch(eA){}
        if(!saved){
          try{
            var a = document.createElement('a'); a.href = url; a.download = name; a.style.position = 'fixed'; a.style.left = '-9999px';
            (document.body || document.documentElement).appendChild(a); a.click();
            setTimeout(function(){ try{ if(a.parentNode) a.parentNode.removeChild(a); }catch(e0){} }, 500);
          }catch(eB){}
        }
        toast(t('savePng'));
      }catch(eC){ toast(t('saveFail')); }
    }
    if(imgs.length){
      pending = imgs.length;
      for(var i = 0; i < imgs.length; i++){
        (function(idx){
          loadImg(imgs[idx].src || imgs[idx], function(im){ loaded[idx] = im; pending--; if(pending <= 0){ loaded = loaded.filter(Boolean); drawAll(); } });
        })(i);
      }
    } else drawAll();
    return cv;
  }
  function diarySameSave(){
    var st = diaryState(); var c = curDayOf(st); if(!c || !c.day) return false;
    try{ buildSameScreenCanvas(c.day); return true; }catch(e){ toast(t('saveFail')); return false; }
  }
  var diaryWasHidden = true;
  function diaryTick(){
    var m = el('v265DiaryModal'); if(!m) return;
    var hid = !!m.hidden;
    if(diaryWasHidden && !hid){
      diaryWasHidden = false;
      try{ document.documentElement.classList.add('v356diaryopen'); document.body.classList.add('v356diaryopen'); }catch(e0){}
      try{ document.documentElement.classList.add('jbBgLock'); }catch(e1){}
      ensureDiaryTabs();
      setDiaryTab('write');
      setTimeout(diaryPhotoFix, 60);
      setTimeout(diaryPhotoFix, 400);
      setTimeout(diaryPhotoFix, 1200);
    } else if(!diaryWasHidden && hid){
      diaryWasHidden = true;
      try{ document.documentElement.classList.remove('v356diaryopen'); document.body.classList.remove('v356diaryopen'); }catch(e2){}
      try{ if(!el('setModal') || el('setModal').hidden) document.documentElement.classList.remove('jbBgLock'); }catch(e3){}
    } else if(!hid){
      diaryPhotoFix();
    }
  }
  function wireDiarySave(){
    if(window.__v356DiarySaveWire) return; window.__v356DiarySaveWire = true;
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(tg.closest('#v265DiarySave')){ setTimeout(diarySameSave, 0); }
      }catch(e){}
    }, true);
  }

  /* =====================================================================
     C5-공유: 자유게시판 공유 시 실사진 첨부 (v346 공유 버튼 클릭을 가로채 img 를 붙인다)
     ===================================================================== */
  function currentDiaryImg(){
    var st = diaryState(); var c = curDayOf(st); if(!c || !c.day) return '';
    var imgs = c.day.imgs || [];
    for(var i = 0; i < imgs.length; i++){ if(imgs[i] && imgs[i].src) return imgs[i].src; }
    return '';
  }
  function wireDiarySharePhoto(){
    if(window.__v356ShareWire) return; window.__v356ShareWire = true;
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        if(!tg.closest('#v346ShareDiary')) return;
        var img = currentDiaryImg(); if(!img) return;
        setTimeout(function(){
          try{
            var j = window.jb276;
            var st = (j && j.state) ? j.state() : null;
            var list = st && st.items && st.items.board;
            if(Array.isArray(list) && list.length){ var top = list[0]; if(top && !top.img) top.img = img; }
            try{ if(j && j.paintFeed) j.paintFeed('board'); }catch(e0){}
            decorateBoardPhotos();
          }catch(e1){}
        }, 350);
      }catch(e){}
    }, true);
  }
  function decorateBoardPhotos(){
    try{
      var j = window.jb276; var st = (j && j.state) ? j.state() : null;
      if(!st || !st.items || !Array.isArray(st.items.board)) return;
      for(var i = 0; i < st.items.board.length; i++){
        var it = st.items.board[i]; if(!it || !it.img) continue;
        var art = document.querySelector('#v276BoardList article.v276post[data-v276-post="' + String(it.id).replace(/"/g, '') + '"]');
        if(!art) continue;
        if(art.querySelector && art.querySelector('.v356postImg')) continue;
        var d = document.createElement('div'); d.className = 'v356postImg'; d.style.cssText = 'margin:6px 0 2px;border-radius:12px;overflow:hidden;max-width:220px';
        d.innerHTML = '<img src="' + esc(it.img) + '" alt="travel photo" style="display:block;width:100%;height:auto;border-radius:12px">';
        var bd = art.querySelector('.v276postBody');
        if(bd && bd.parentNode) bd.parentNode.insertBefore(d, bd.nextSibling);
      }
    }catch(e){}
  }

  /* =====================================================================
     C6 — 자유게시판 쇼츠 9:16 카드
     ===================================================================== */
  function decorateShorts(){
    try{
      var arts = qsa('#v276BoardList article.v276post');
      for(var i = 0; i < arts.length; i++){
        var a = arts[i];
        if(a.getAttribute('data-v356-shorts') === '1') continue;
        var ttl = a.querySelector('.v276postTtl');
        var txt = String(ttl ? ttl.textContent : '');
        if(txt.indexOf('🎬') !== 0 && txt.toLowerCase().indexOf('shorts') < 0 && txt.indexOf('쇼츠') < 0) continue;
        a.setAttribute('data-v356-shorts', '1');
        var body = a.querySelector('.v276postBody');
        if(body && !a.querySelector('.v356shortsCard')){
          var card = document.createElement('div'); card.className = 'v356shortsCard';
          card.innerHTML = '<div class="v356scZoom"></div><span class="v356scPlay" aria-hidden="true">▶</span><b class="v356scTtl">' + esc(txt.replace(/^🎬\s*/, '')) + '</b><span class="v356scMeta">' + esc(t('shortsTtl')) + '</span>';
          body.parentNode.insertBefore(card, body);
        }
      }
    }catch(e){}
  }

  /* =====================================================================
     틱
     ===================================================================== */
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wireDiarySave(); wireDiarySharePhoto(); }catch(e1){}
    try{ wrapPaintLabels(); }catch(eW0){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v356Comm')) return; }catch(eP){}
        try{ wrapPaintLabels(); }catch(eW1){}
        var cm = el('v276CommModal');
        if(cm && !cm.hidden){
          try{ ensureFoodButton(); }catch(e2){}
          try{ tidyLabels(); }catch(e3){}
          try{ commSettingsTick(); }catch(e4){}
          try{ applyDiaryIcons(); }catch(e5){}
          try{ decorateBoardPhotos(); }catch(e6){}
          try{ decorateShorts(); }catch(e7){}
          try{ ensureDealsFilter(); }catch(e8){}
        }
        try{ diaryTick(); }catch(e9){}
        try{ applyDiaryIcons(); }catch(e10){}
      }, 500);
    }catch(e11){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(function(){ try{ tidyLabels(); ensureDealsFilter(); }catch(e){} }, 420); }catch(e0){}
      }, true);
    }catch(e12){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb356Comm = {
        version: VERSION, T: T, t: t, injectCss: injectCss, diarySvg: diarySvg,
        applyDiaryIcons: applyDiaryIcons, ensureFoodButton: ensureFoodButton, tidyLabels: tidyLabels, wrapPaintLabels: wrapPaintLabels,
        ensureCommBack: ensureCommBack, commSettingsTick: commSettingsTick, ensureDealsFilter: ensureDealsFilter,
        DEALS_FILTERS: DEALS_FILTERS, diaryPhotoFix: diaryPhotoFix, ensureDiaryTabs: ensureDiaryTabs,
        setDiaryTab: setDiaryTab, diaryAiWrite: diaryAiWrite, diarySameSave: diarySameSave,
        buildSameScreenCanvas: buildSameScreenCanvas, decorateShorts: decorateShorts, decorateBoardPhotos: decorateBoardPhotos
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
