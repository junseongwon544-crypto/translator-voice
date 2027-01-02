/* =====================================================================
   v356 ① 프론트 · UI · UX 전면 수정 (modules/v356-front.js)
     A. 비서 홈 3축 재배치(🧳 출국 준비 7 · 🛫 공항·혼잡도 9 · 🗺️ 여행 중 6)·
        동적 그리드(9개 이하 3×3 ↔ 10개 이상 4×N)·라벨 4종 통일(7개 국어)·
        중복 이모지 제거·AI 렌즈 실행 화면 버튼 슬림·
        🧰 전체 도구 꾹 누르기 → 홈 아이콘 꺼내기(입체 유리구슬) / 홈에서 꾹 눌러 제거·
        바텀시트 직전 단계 복귀(v347-quick-sheet 히스토리 스택)
     B. 상단 1줄 바 push-down 슬라이드다운 슬롯(🌸 행사 ↔ 🔥 땡처리, 위/옆 스와이프 닫기)·
        번역기 상단 모드 행(대화 모드 확대 · ⚡ 방금 모드)·
        좌우 엣지 탭 3종 통일(커뮤니티 · 비서 · 🤖 대화 딥틸/네이비)·
        다크 모드 주황 번역 카드 버튼 대비·
        어떻게 대화할까요? 3단 등급 컬러(슬레이트 블루 / 샴페인 골드 / 로열 퍼플+골드)·
        낙서장 기본 타이핑 + 저장(앱 목록) / 사진첩 저장 분리
   index.html 바이트 한도(4,290,000 B) 때문에 모든 코드를 이 모듈에 담는다.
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
    labAir:{ko:'공항·혼잡도', en:'Airport·Crowd', ja:'空港・混雑', zh:'机场·拥挤度', th:'สนามบิน·ความแออัด', vi:'Sân bay·Đông', es:'Aeropuerto·Afluencia', ru:'Аэропорт·Толпа'},
    labEntryPass:{ko:'입국 패스', en:'Entry pass', ja:'入国パス', zh:'入境通行证', th:'บัตรผ่านเข้าเมือง', vi:'Thẻ nhập cảnh', es:'Pase de entrada', ru:'Входной пропуск'},
    labAiLens:{ko:'AI 렌즈', en:'AI lens', ja:'AIレンズ', zh:'AI 镜头', th:'เลนส์ AI', vi:'Ống kính AI', es:'Lente IA', ru:'AI-объектив'},
    labOneTouch:{ko:'원터치 말하기', en:'One-touch talk', ja:'ワンタッチで話す', zh:'一键说话', th:'พูดแตะเดียว', vi:'Nói một chạm', es:'Hablar con un toque', ru:'Разговор в одно касание'},
    labPrep:{ko:'출국 준비', en:'Departure prep', ja:'出国準備', zh:'出境准备', th:'เตรียมเดินทาง', vi:'Chuẩn bị đi', es:'Prep salida', ru:'Подготовка к отъезду'},
    labAirFolder:{ko:'공항·혼잡도', en:'Airport·Crowd', ja:'空港・混雑', zh:'机场·拥挤度', th:'สนามบิน·ความแออัด', vi:'Sân bay·Đông', es:'Aeropuerto·Afluencia', ru:'Аэропорт·Толпа'},
    labTrip:{ko:'여행 중', en:'On the trip', ja:'旅行中', zh:'旅行中', th:'ระหว่างทริป', vi:'Đang đi chơi', es:'En viaje', ru:'В поездке'},
    deals:{ko:'오늘 땡처리', en:'Today’s drops', ja:'今日の激安', zh:'今日特价', th:'ดีลวันนี้', vi:'Deal hôm nay', es:'Ofertas de hoy', ru:'Сегодняшние капли'},
    hintAdd:{ko:'탭하면 바텀시트로 열려요 · 꾹 누르면 여행 비서 홈으로 꺼내고 홈에서 꾹 누르면 빼요', en:'Tap to open the bottom sheet · press and hold to pull it onto the Travel Assistant home, press and hold on home to remove', ja:'タップでボトムシートが開きます · 長押しで旅行アシスタントのホームに取り出し、ホームで長押しすると外せます', zh:'点按打开底部面板 · 长按可放到旅行助手首页，在首页长按可移除', th:'แตะเพื่อเปิดแผงด้านล่าง · กดค้างเพื่อนำไปไว้ที่หน้าหลักผู้ช่วยเดินทาง และกดค้างบนหน้าหลักเพื่อเอาออก', vi:'Nhấn giữ để đưa ra màn hình chính trợ lý du lịch · nhấn giữ ở màn hình chính để bỏ ra', es:'Mantén pulsado para sacarlo a la pantalla de inicio del asistente · mantén pulsado en inicio para quitarlo', ru:'Нажмите, чтобы открыть нижний лист · нажмите и удерживайте, чтобы переместить его на главную страницу Travel Assistant, нажмите и удерживайте домашнюю страницу, чтобы удалить'},
    addedToast:{ko:'홈에 꺼냈어요 · 홈에서 꾹 누르면 뺄 수 있어요', en:'Pulled onto the Travel Assistant home · press and hold on home to remove', ja:'旅行アシスタントのホームに取り出しました・ホームで長押しすると外せます', zh:'已放到旅行助手首页 · 在首页长按可移除', th:'นำไปไว้ที่หน้าหลักผู้ช่วยเดินทางแล้ว · กดค้างบนหน้าหลักเพื่อเอาออก', vi:'Đã đưa ra trang chính Trợ lý du lịch · nhấn giữ trên trang chính để bỏ ra', es:'Sacado a la pantalla de inicio del Asistente de viaje · mantén pulsado en inicio para quitarlo', ru:'Перенесено на главную страницу Travel Assistant · нажмите и удерживайте кнопку «Домой», чтобы удалить'},
    removedToast:{ko:'홈에서 뺐어요', en:'Removed from home', ja:'ホームから外しました', zh:'已从首页移除', th:'เอาออกจากหน้าหลักแล้ว', vi:'Đã bỏ khỏi màn hình chính', es:'Quitado de inicio', ru:'Удален из дома'},
    alreadyToast:{ko:'이미 홈에 있어요', en:'Already on home', ja:'すでにホームにあります', zh:'已经在首页了', th:'อยู่ในหน้าหลักแล้ว', vi:'Đã có ở màn hình chính', es:'Ya está en inicio', ru:'Уже дома'},
    moodLbl:{ko:'원터치 말하기', en:'One-touch talk', ja:'ワンタッチで話す', zh:'一键说话', th:'พูดแตะเดียว', vi:'Nói một chạm', es:'Hablar con un toque', ru:'Разговор в одно касание'},
    padSaveApp:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    padSaveGal:{ko:'사진첩 저장', en:'Save to gallery', ja:'ギャラリーに保存', zh:'保存到相册', th:'บันทึกลงอัลบั้ม', vi:'Lưu vào thư viện', es:'Guardar en galería', ru:'Сохранить в галерею'},
    padSavedApp:{ko:'낙서장에 저장했어요', en:'Saved to Notepad', ja:'メモに保存しました', zh:'已保存到便签', th:'บันทึกในกระดาษทดแล้ว', vi:'Đã lưu vào sổ tay', es:'Guardado en Notas', ru:'Сохранено в блокноте'},
    padSavedGal:{ko:'사진첩에 저장했어요', en:'Saved to gallery', ja:'ギャラリーに保存しました', zh:'已保存到相册', th:'บันทึกลงอัลบั้มแล้ว', vi:'Đã lưu vào thư viện', es:'Guardado en galería', ru:'Сохранено в галерее.'},
    padEmpty:{ko:'낙서하거나 입력한 내용이 없어요', en:'Nothing to save yet', ja:'保存する内容がありません', zh:'还没有可保存的内容', th:'ยังไม่มีอะไรให้บันทึก', vi:'Chưa có gì để lưu', es:'Aún no hay nada que guardar', ru:'Пока нечего сохранять'},
    padListHead:{ko:'저장한 낙서', en:'Saved notes', ja:'保存したメモ', zh:'已保存的便签', th:'บันทึกที่เก็บไว้', vi:'Ghi chú đã lưu', es:'Notas guardadas', ru:'Сохраненные заметки'}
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
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function t215(k){ try{ if(window.jb215 && typeof window.jb215.t === 'function') return String(window.jb215.t(k) || k); }catch(e){} return String(k || ''); }
  function jb318Tier(){ try{ if(typeof window.jbGetTier === 'function') return String(window.jbGetTier()); }catch(e){} return 'free'; }
  function nativeSave(k, v){
    try{ var b = window.AndroidBridge; if(b && typeof b.savePref === 'function'){ b.savePref(k, String(v == null ? '' : v)); return true; } }catch(e){}
    return false;
  }
  function nativeLoad(k){
    try{ var b = window.AndroidBridge; if(b && typeof b.loadAllPrefs === 'function'){ var raw = b.loadAllPrefs(); var o = raw ? JSON.parse(raw) : null; if(o && typeof o === 'object' && o[k] != null) return String(o[k]); } }catch(e){}
    return '';
  }
  var LS_HOME_ADDED = 'jb356_home_added_v1';
  var LS_PAD = 'jb356_pad_notes_v1';

  /* =====================================================================
     1. CSS
     ===================================================================== */
  function injectCss(){
    try{
      if(el('v356Css')) return;
      var st = document.createElement('style'); st.id = 'v356Css';
      st.textContent =
        /* ---------- B1. 상단 1줄 바 push-down 슬롯 ---------- */
        '#v356TopSlot{position:relative;z-index:92;display:none;padding:calc(env(safe-area-inset-top,0px) + 3px) 8px 0;box-sizing:border-box;width:100%}' +
        '#v356TopSlot.on{display:block;animation:v356Drop .24s cubic-bezier(.22,.72,.2,1) both}' +
        '@keyframes v356Drop{0%{transform:translateY(-120%);opacity:0}100%{transform:translateY(0);opacity:1}}' +
        '#v356TopSlot #v353EventBar,#v356TopSlot #v355DealsBar{position:relative !important;left:auto !important;right:auto !important;top:auto !important;width:100% !important;z-index:auto !important;box-shadow:0 2px 8px rgba(15,23,42,.12) !important}' +
        '#v356TopSlot #v353EventBar .v353evClose,#v356TopSlot #v355DealsBar .v355dbClose{display:none !important}' +
        'html.jb353evon body > .wrap,html.jb355dealon body > .wrap{margin-top:0 !important}' +
        'html.jb353evon #aiModal .procard,html.jb353evon #v276CommModal .procard{padding-top:16px !important}' +
        'html.v356topon #aiModal .procard,html.v356topon #v276CommModal .procard{padding-top:calc(16px + var(--v356sloth,40px)) !important}' +
        /* ---------- B4. 엣지 탭 3종 완전 통일 ---------- */
        '#v291TrCommTab,#swipeHintRight,#v283CommTab,#v291CommTrTab,#v344AiLeftTab,#swipeHintLeft{' +
          'position:fixed !important;top:66% !important;bottom:auto !important;transform:translateY(-50%) !important;' +
          'width:34px !important;min-width:34px !important;max-width:34px !important;height:86px !important;min-height:86px !important;max-height:86px !important;' +
          'padding:8px 0 !important;gap:3px !important;box-sizing:border-box !important;opacity:.97 !important;' +
          'align-items:center !important;justify-content:center !important;border-width:1.5px !important;border-style:solid !important}' +
        '#swipeHintLeft{top:44% !important}' +
        'html.jbAsstMode #v291TrCommTab,html.jbAsstMode #v344AiLeftTab,html.jbAsstMode #swipeHintRight,html.jbAsstMode #v283CommTab{top:74% !important}' +
        '#v291TrCommTab,#v344AiLeftTab,#swipeHintLeft,.v283commtab.left{border-radius:0 14px 14px 0 !important}' +
        '#swipeHintRight,#v283CommTab,#v291CommTrTab{border-radius:14px 0 0 14px !important}' +
        '#swipeHintLeft .shcircle .sharrow,#swipeHintRight .v178aarrow{display:none !important}' +
        '#swipeHintLeft .shcircle::before{content:"🤖";display:block;font-size:15px;line-height:1}' +
        '#swipeHintRight::before{content:"🧳";display:block;font-size:15px;line-height:1}' +
        '#swipeHintLeft .shlabel,#swipeHintRight .v178alabel,.v283commtabLab{writing-mode:vertical-rl !important;text-orientation:upright !important;font-family:inherit !important;font-size:9.5px !important;font-weight:900 !important;letter-spacing:.2px !important;line-height:1.05 !important;white-space:nowrap !important}' +
        '#swipeHintLeft{background:linear-gradient(170deg,#0f3b4f 0%,#0b2a3d 55%,#08202f 100%) !important;color:#e0fbff !important;border-color:#5eead4 !important;box-shadow:0 3px 12px rgba(8,32,47,.45) !important}' +
        '#swipeHintLeft .shlabel{color:#e0fbff !important}' +
        'html[data-theme="dark"] #swipeHintLeft{background:linear-gradient(170deg,#0e4c5c 0%,#0b3346 55%,#071e2c 100%) !important;border-color:#67e8f9 !important}' +
        /* ---------- B3. 번역기 상단 모드 행 ---------- */
        '#v337ModeBtn{flex:1 1 auto !important;max-width:none !important;min-width:0 !important}' +
        '.v338quickbtn{flex:0 0 auto !important;max-width:46% !important}' +
        /* ---------- B4. 다크 모드 주황 번역 카드 버튼 대비 ---------- */
        'html[data-theme="dark"] #outCard button,html[data-theme="dark"] .v176rescard button,html[data-theme="dark"] #resCard button,html[data-theme="dark"] .outcard button,html[data-theme="dark"] #outWrap button,html[data-theme="dark"] #outBubble .acts button,html[data-theme="dark"] #outBubble button{color:#11202e !important;background:#fff7e8 !important;border-color:rgba(255,255,255,.75) !important;font-weight:900 !important;opacity:1 !important;text-shadow:none !important}' +
        'html[data-theme="dark"] #outCard button:disabled,html[data-theme="dark"] .v176rescard button:disabled,html[data-theme="dark"] #outBubble button:disabled{opacity:.72 !important}' +
        '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) #outCard button,:root:not([data-theme="light"]) .outcard button{color:#11202e !important;background:#fff7e8 !important;border-color:rgba(255,255,255,.75) !important;opacity:1 !important}}' +
        /* ---------- B6. 어떻게 대화할까요? 3단 등급 컬러 ---------- */
        '#v337Sheet #v337Card_face{background:linear-gradient(160deg,#eef4ff 0%,#dbe6f7 100%) !important;border:1.5px solid #b9c7dd !important;color:#16233a !important;box-shadow:inset 0 0 0 1px rgba(255,255,255,.5) !important}' +
        '#v337Sheet #v337Card_face .v337ci{background:#c7d7ef !important;color:#1e3a5f}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_face{background:linear-gradient(160deg,#2b3b52 0%,#1f2c40 100%) !important;border-color:#9db3cf !important;color:#eef4ff !important;box-shadow:0 0 0 1px rgba(210,224,245,.28) inset !important}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_face .v337ci{background:#3d5474 !important;color:#eaf2ff}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_face .v337csub{color:#c7d6e8 !important}' +
        '#v337Sheet #v337Card_ear{background:linear-gradient(160deg,#fff8e6 0%,#ffe7b0 100%) !important;border:1.5px solid #e3b55a !important;color:#3a2a06 !important}' +
        '#v337Sheet #v337Card_ear .v337ci{background:#ffe1a1 !important;color:#7a4a00}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_ear{background:linear-gradient(160deg,#4a3812 0%,#33260c 100%) !important;border-color:#e0b25e !important;color:#fff3d6 !important;box-shadow:0 0 0 1px rgba(255,214,130,.22) inset !important}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_ear .v337ci{background:#7a5a1a !important;color:#fff1cf}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_ear .v337csub{color:#f2dcae !important}' +
        '#v337Sheet #v337Card_pocket{background:linear-gradient(160deg,#f6efff 0%,#e5d3ff 100%) !important;border:1.5px solid #b388ff !important;color:#241540 !important}' +
        '#v337Sheet #v337Card_pocket .v337ci{background:#d9c2ff !important;color:#3b1d6e}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_pocket{background:linear-gradient(160deg,#2b1a4a 0%,#160e2b 100%) !important;border:2px solid #f5c542 !important;color:#f6efff !important;box-shadow:0 0 14px rgba(245,197,66,.28) !important}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_pocket .v337ci{background:#4a2f86 !important;color:#ffe9a8}' +
        'html[data-theme="dark"] #v337Sheet #v337Card_pocket .v337csub{color:#d9c9f5 !important}' +
        '#v337Sheet #v337Card_pocket .v337bdg.bPrem{background:linear-gradient(90deg,#fff1a8,#ffcf3d,#fff1a8) !important;background-size:200% 100% !important;color:#3a2600 !important;border-color:#f5c542 !important;animation:v356Shine 1.8s linear infinite}' +
        '@keyframes v356Shine{0%{background-position:0% 0}100%{background-position:200% 0}}' +
        '@media (prefers-reduced-motion:reduce){#v337Sheet #v337Card_pocket .v337bdg.bPrem{animation:none !important}#v356TopSlot.on{animation:none !important}}' +
        /* ---------- A1/A2. 비서 홈 3축 + 동적 그리드 3×3 ↔ 4×N ---------- */
        '#v214IconGrid.v356grid4{grid-template-columns:repeat(4,minmax(0,1fr)) !important;padding-left:8px !important;padding-right:8px !important;gap:6px !important}' +
        '#v214IconGrid.v356grid4 .v205rficon,#v214IconGrid.v356grid4 .v205pficon,#v214IconGrid.v356grid4 .v205aficon,#v214IconGrid.v356grid4 .v356tripicon,' +
        '#v214IconGrid.v356grid4 #aiPhotoGrid.v211circle > button .aigicon,#v214IconGrid.v356grid4 #aiPhotoGrid.v211circle .aigicon,' +
        '#v214IconGrid.v356grid4 .v240allico,#v214IconGrid.v356grid4 .v265ico,#v214IconGrid.v356grid4 .v356addico,' +
        '#v214IconGrid.v356grid4 #aiTripRow3.v210fork > #v210HubBtn.v352wxcell .v205bico{width:66px !important;height:66px !important;font-size:31px !important}' +
        '#v214IconGrid.v356grid4 .v205rflab,#v214IconGrid.v356grid4 .v205pflab,#v214IconGrid.v356grid4 .v205aflab,#v214IconGrid.v356grid4 .v356triplab,#v214IconGrid.v356grid4 .v240alllab,#v214IconGrid.v356grid4 .v265lab,#v214IconGrid.v356grid4 .v352wxlab,#v214IconGrid.v356grid4 .v356addlab,#v214IconGrid.v356grid4 .aiglab{font-size:10.5px !important;line-height:1.16 !important}' +
        '#v214IconGrid .v205rflab,#v214IconGrid .v205pflab,#v214IconGrid .v205aflab,.v356triplab,#v214IconGrid .v240alllab,#v214IconGrid .v352wxlab{font-size:13.5px !important;line-height:1.18 !important}' +
        '@media (max-width:380px){#v214IconGrid .v205rflab,#v214IconGrid .v205pflab,#v214IconGrid .v205aflab,.v356triplab,#v214IconGrid .v240alllab,#v214IconGrid .v352wxlab{font-size:12.2px !important}}' +
        /* v365 (#24): 커뮤니티 홈 아이콘 라벨 소폭 확대(푸터 크기는 그대로) */
        '#v276Grid .v276lab{font-size:13.5px}' +
        '.v276item{font-size:14px}' +
        '@media (max-width:380px){#v276Grid .v276lab{font-size:12px}}' +
        '#v214IconGrid.v356grid4 .v210afpro{right:calc(50% - 31px) !important;top:7px !important}' +
        '#v214IconGrid.v356grid4 .v239prepbadge{right:calc(50% - 31px) !important;top:7px !important}' +
        /* v365 (#20): PRO 배지 통일 — 원형 아이콘 오른쪽 위 모서리 안쪽으로 (바깥·글자 밑으로 튀어나오지 않게) */
        '#v214IconGrid .v210afpro{top:8px;right:calc(50% - 37px);font-size:9px;padding:1px 5px}' +
        '#v214IconGrid .v239prepbadge{top:8px;right:calc(50% - 37px);font-size:9px;padding:1px 5px}' +
        '#v214IconGrid #hubViewerBtn::after{top:8px !important;right:calc(50% - 37px) !important}' +
        '@media (max-width:380px){#v214IconGrid .v210afpro,#v214IconGrid .v239prepbadge{top:7px;right:calc(50% - 33px)}#v214IconGrid #hubViewerBtn::after{top:7px !important;right:calc(50% - 33px) !important}}' +
        /* 홈 3축 순서 — 출국 준비 → 공항·혼잡도 → 여행 중 → 나머지 */
        '#v214IconGrid #v205RestFolder{order:4}' +
        '#v214IconGrid #v205PrepFolder{order:1}' +
        '#v214IconGrid #v210AirFolder{order:2}' +
        '#v214IconGrid #aiLiveBtn{order:5}' +
        '#v214IconGrid #hubViewerBtn{order:6}' +
        '#v214IconGrid #v210TransitBtn{order:7}' +
        '#v214IconGrid #v265DiaryCell{order:8}' +
        '#v214IconGrid #v210HubBtn{order:9}' +
        '#v214IconGrid #v240AllToolsCell{order:10}' +
        '#v214IconGrid #v265CallCell{order:11}' +
        '#v214IconGrid #v245FanOutWrap{display:contents}' +
        '#v214IconGrid #v214IconPanels{order:99}' +
        /* 새 🗺️ 여행 중 폴더 — 기존 원형 아이콘과 같은 모양 */
        '#v356TripFolder{order:3;display:flex;justify-content:center;margin:0;max-width:none;min-width:0}' +
        '#v356TripToggle{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;width:100%;min-height:0;padding:2px 0;border:0;border-radius:0;background:transparent;color:var(--ink);font-family:inherit;font-size:13.5px;font-weight:900;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v356TripToggle:active{transform:scale(.96)}' +
        '.v356tripicon{display:flex;align-items:center;justify-content:center;width:78px;height:78px;border:2.5px solid #7c3aed;border-radius:999px;font-size:36px;line-height:1;background:radial-gradient(circle at 32% 26%,#f5f3ff 0%,#ddd6fe 46%,#7c3aed 100%);box-shadow:0 10px 22px rgba(124,58,237,.28),inset 0 2px 8px rgba(255,255,255,.6)}' +
        'html[data-theme="dark"] .v356tripicon{background:radial-gradient(circle at 32% 26%,#3b1d6e 0%,#5b21b6 46%,#7c3aed 100%);border-color:rgba(196,181,253,.75)}' +
        '.v356triplab{flex:0 0 auto;text-align:center;font-size:14.5px;font-weight:900;color:var(--ink)}' +
        /* 전체 도구에서 꺼낸 홈 아이콘 — 입체 유리구슬 동그라미 */
        '#v245FanOutWrap .v356addcell{display:flex;justify-content:center;margin:0;min-width:0;position:relative}' +
        '.v356addbtn{display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:6px;width:100%;min-width:0;padding:2px 0;border:0;border-radius:0;background:transparent;color:var(--ink);font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.18;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}' +
        '.v356addbtn:active{transform:scale(.96)}' +
        '.v356addico{display:flex;align-items:center;justify-content:center;width:78px;height:78px;border:2.5px solid rgba(255,255,255,.7);border-radius:999px;font-size:35px;line-height:1;box-shadow:0 10px 20px rgba(15,23,42,.22),inset 0 2px 8px rgba(255,255,255,.7),inset 0 -6px 12px rgba(15,23,42,.12)}' +
        '.v356addlab{display:block;max-width:100%;padding:0 1px;text-align:center;font-size:12.5px;font-weight:900;line-height:1.18;color:var(--ink);word-break:keep-all;overflow-wrap:anywhere}' +
        '@media (max-width:380px){#v214IconGrid.v356grid4{gap:5px !important;padding-left:6px !important;padding-right:6px !important}#v214IconGrid.v356grid4 .v205rficon,#v214IconGrid.v356grid4 .v205pficon,#v214IconGrid.v356grid4 .v205aficon,#v214IconGrid.v356grid4 .v356tripicon,#v214IconGrid.v356grid4 .v240allico,#v214IconGrid.v356grid4 .v356addico{width:60px !important;height:60px !important;font-size:28px !important}#v214IconGrid.v356grid4 .v356addlab{font-size:9.5px !important}}' +
        /* ---------- A6. 전체 도구 시트 힌트 ---------- */
        '#v356SheetHint{margin:0 2px 8px;padding:6px 9px;border-radius:10px;background:rgba(251,191,36,.16);border:1px dashed rgba(180,83,9,.45);color:#7c2d12;font-size:10.5px;font-weight:900;line-height:1.35;text-align:center;word-break:keep-all}' +
        'html[data-theme="dark"] #v356SheetHint{background:rgba(180,83,9,.22);border-color:rgba(253,186,116,.5);color:#fde68a}' +
        /* ---------- A4. AI 렌즈(라이브) 실행 화면 버튼 슬림 ---------- */
        '#liveFullModal button,#liveFullModal .v352qpill{min-height:32px !important;padding-top:4px !important;padding-bottom:4px !important;font-size:12px !important}' +
        '#liveFullModal #v352Qpill_aiLiveBtn{min-height:30px !important}' +
        /* ---------- B7. 낙서장 저장한 낙서 목록 ---------- */
        '#v356PadList{margin-top:8px;display:flex;flex-direction:column;gap:6px}' +
        '#v356PadList .v356padRow{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:12px;border:1px solid var(--line,#e2e8f0);background:var(--card,#fff);font-family:inherit;font-size:12px;font-weight:800;color:var(--ink,#0f172a)}' +
        '#v356PadList .v356padRow img{width:44px;height:44px;object-fit:cover;border-radius:8px;border:1px solid var(--line,#e2e8f0)}' +
        '#v356PadList .v356padRow span{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* =====================================================================
     2. B1 — 상단 1줄 바 push-down 슬롯 + 스와이프 닫기
     ===================================================================== */
  function ensureTopSlot(){
    if(typeof document === 'undefined' || !document.body) return null;
    var slot = el('v356TopSlot');
    if(!slot){
      slot = document.createElement('div');
      slot.id = 'v356TopSlot';
      slot.setAttribute('aria-live', 'off');
      document.body.insertBefore(slot, document.body.firstChild);
      bindSwipe(slot);
    }
    var eb = el('v353EventBar'), db = el('v355DealsBar');
    if(eb && eb.parentNode !== slot) slot.appendChild(eb);
    if(db && db.parentNode !== slot) slot.appendChild(db);
    /* v361: 통합 상황 알림 슬롯(#v361StatusSlot)이 있으면 맨 위 1줄 자리는 이 슬롯이 단독으로 쓴다 */
    var ss = el('v361StatusSlot');
    if(ss && ss.parentNode !== slot) slot.appendChild(ss);
    var on;
    try{
      if(window.jb361Status && typeof window.jb361Status.enabled === 'function' && window.jb361Status.enabled()) on = !!(ss && !ss.hidden);
      else on = !!((eb && !eb.hidden) || (db && !db.hidden));
    }catch(eS361){ on = !!((eb && !eb.hidden) || (db && !db.hidden)); }
    if(on !== slot.classList.contains('on')){ try{ slot.classList.toggle('on', on); }catch(e0){} }
    try{
      var root = document.documentElement;
      if(root && root.classList){
        if(root.classList.contains('v356topon') !== on) root.classList.toggle('v356topon', on);
        if(on){ var h = Math.round(slot.getBoundingClientRect().height || 40); root.style.setProperty('--v356sloth', h + 'px'); }
      }
    }catch(e2){}
    return slot;
  }
  function bindSwipe(slot){
    if(!slot || slot.__v356Swipe) return; slot.__v356Swipe = true;
    var st = null;
    slot.addEventListener('pointerdown', function(ev){
      var bar = null;
      try{ bar = ev.target && ev.target.closest ? ev.target.closest('#v353EventBar,#v355DealsBar') : null; }catch(e0){}
      if(!bar) return;
      if(ev.target && ev.target.closest && ev.target.closest('button')) return;
      st = { bar:bar, x:Number(ev.clientX) || 0, y:Number(ev.clientY) || 0, dx:0, dy:0, on:true };
    }, true);
    slot.addEventListener('pointermove', function(ev){
      if(!st || !st.on) return;
      st.dx = (Number(ev.clientX) || 0) - st.x;
      st.dy = (Number(ev.clientY) || 0) - st.y;
      if(Math.abs(st.dx) > 6 || Math.abs(st.dy) > 6){
        try{ st.bar.style.transform = 'translate3d(' + Math.round(st.dx) + 'px,' + Math.round(st.dy) + 'px,0)'; st.bar.style.opacity = '0.55'; }catch(e0){}
      }
    }, true);
    var end = function(ev){
      if(!st || !st.on) return;
      var dx = st.dx, dy = st.dy, bar = st.bar; st.on = false;
      try{ bar.style.transform = ''; bar.style.opacity = ''; }catch(e0){}
      if(dy < -18 || Math.abs(dx) > 36){ dismissBar(bar); }
    };
    slot.addEventListener('pointerup', end, true);
    slot.addEventListener('pointercancel', end, true);
    slot.addEventListener('touchend', end, true);
  }
  function dismissBar(bar){
    try{
      if(!bar || !bar.id) return;
      if(bar.id === 'v355DealsBar'){ try{ if(window.jb355Deals && typeof window.jb355Deals.hideBarToday === 'function'){ window.jb355Deals.hideBarToday(); return; } }catch(e0){} bar.hidden = true; }
      else if(bar.id === 'v353EventBar'){
        var c = bar.querySelector('.v353evClose'); if(c && c.click){ c.click(); return; }
        bar.hidden = true;
      }
    }catch(e){}
  }

  /* =====================================================================
     3. A3 — 라벨 4종 통일 · A5 중복 이모지 제거
     ===================================================================== */
  var EMOJI_LEAD = /^(?:[\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]|[\uD83C-\uD83E][\uDC00-\uDFFF]\uFE0F?)+[ \u00A0]*/;
  function setTxt(e, tx){ try{ if(e && e.textContent !== tx) e.textContent = tx; }catch(e0){} }
  function applyLabels(){
    setTxt(el('v210AirLab'), t('labAirFolder'));
    setTxt(el('hubViewerLab'), t('labEntryPass'));
    var live = el('aiLiveBtn');
    if(live){ var lg = live.querySelector('.aiglab'); if(lg) setTxt(lg, t('labAiLens')); }
    var lab = el('v205PrepLab'); if(lab) setTxt(lab, t('labPrep'));
    var tl = el('v356TripLab'); if(tl) setTxt(tl, t('labTrip'));
    /* 원터치 말하기 버튼 라벨 (v334 탭 버튼 · 7개 국어)
       v390 ⚡ 500ms tick 마다 전체 문서 querySelectorAll 4회 → 라이브 컬렉션 조회 1회로 (5000노드 스캔 제거) */
    var txs = document.getElementsByClassName ? document.getElementsByClassName('v334tapTx') : qsa('.v334tapTx');
    var lab1 = t('labOneTouch');
    for(var i = 0; i < txs.length; i++){ var e = txs[i]; if(e && e.textContent !== lab1 && !e.classList.contains('on')) setTxt(e, lab1); }
    dedupeEmoji();
  }
  function dedupeEmoji(){
    /* 시트·최근 사용 칩·그리드의 (아이콘 + 이모지로 시작하는 라벨) 중복 제거 — v390 ⚡ getElementsByClassName 3종 */
    var pairs = [];
    if(document.getElementsByClassName){
      var cl3 = ['v347qcard', 'v353recentChip', 'v234tile'];
      for(var ci = 0; ci < cl3.length; ci++){
        var col = document.getElementsByClassName(cl3[ci]);
        for(var cj = 0; cj < col.length; cj++) pairs.push(col[cj]);
      }
    } else pairs = qsa('.v347qcard, .v353recentChip, .v234tile');
    for(var i = 0; i < pairs.length; i++){
      var c = pairs[i];
      var ico = c.querySelector('.v347qico, .v234ico, .v353rcIco');
      var lab = c.querySelector('.v347qlab, .v234ttx, .v353rcLab');
      if(!ico || !lab) continue;
      var ic = String(ico.textContent || '').trim();
      var lb = String(lab.textContent || '');
      if(!ic) continue;
      if(lb.indexOf(ic) === 0){
        var cut = lb.slice(ic.length).replace(/^[ \u00A0]+/, '');
        if(cut && cut !== lb){ try{ lab.textContent = cut; }catch(e0){} }
      }
    }
  }

  /* =====================================================================
     4. A1 — 비서 홈 3축 재배치 + 바텀시트 항목 덮어쓰기
     ===================================================================== */
  function jbItem(it){
    return { id:it.id, ico:it.ico, lab:it.lab, run:function(){ try{ if(window.jb215 && typeof window.jb215.run === 'function') window.jb215.run(it.id); }catch(e){} } };
  }
  var TRIP_ITEMS = [
    { id:'fx', ico:'💱' }, { id:'pharmNum', ico:'🏥' }, { id:'mySpots', ico:'🎯' },
    { id:'parcel', ico:'📦' }, { id:'course', ico:'🗺️' }, { id:'docent', ico:'🏛️' }
  ];
  var PREP_ITEMS = [
    { id:'pack', ico:'✅' }, { id:'plug', ico:'⚡' }, { id:'visa', ico:'🌐' }, { id:'vault', ico:'🔒' },
    { id:'customs', ico:'🛃' }, { id:'hotelTop5', ico:'🏨' }, { id:'taxRefund', ico:'🧾' }
  ];
  /* v379: 공항·혼잡도 시트 — 맨 위 골드 [공항 혼잡도 열기] 카드(topAction)와 같은 '공항 혼잡도' 타일이
     두 번 보이던 중복을 없앤다 (airport 타일 제거 · 공항 흡연실은 맨 뒤) */
  var AIR_ITEMS = [
    { id:'immStrict', ico:'🛂' }, { id:'taxiHotel', ico:'🚕' }, { id:'transfer', ico:'🔄' }, { id:'lostbag', ico:'🧳' },
    { id:'atm', ico:'🏧' }, { id:'lounge', ico:'🛋️' }, { id:'cheapFlight', ico:'💸' },
    { id:'v356Deals', ico:'🔥' }, { id:'smoke', ico:'🚬' }
  ];
  function buildSheetItems(list){
    var out = [];
    for(var i = 0; i < list.length; i++){
      var it = list[i];
      if(it.id === 'v356Deals'){
        out.push({ id:'v356Deals', ico:'🔥', lab:'🔥 ' + t('deals'), run:function(){ try{ if(window.jb347Flights && typeof window.jb347Flights.open === 'function') window.jb347Flights.open(); }catch(e){} } });
        continue;
      }
      var lab = t215(it.k || ('q_' + it.id));
      if(!lab || lab === ('q_' + it.id)){
        /* 일부 키 이름이 다르다 (taxRefund · vault 등) */
        var alt = { airport:'q_airport', taxRefund:'q_taxRefund', vault:'q_vault', immStrict:'q_immStrict', taxiHotel:'q_taxiHotel', cheapFlight:'q_cheapFlight', smoke:'q_smoke', lounge:'q_lounge', atm:'q_atm', lostbag:'q_lostbag', transfer:'q_transfer', parcel:'q_parcel', course:'q_course', docent:'q_docent', mySpots:'q_mySpots', pharmNum:'q_pharmNum', fx:'q_fx', plug:'q_plug', pack:'q_pack', visa:'q_visa', customs:'q_customs', hotelTop5:'q_hotelTop5' };
        lab = t215(alt[it.id] || ('q_' + it.id));
      }
      if(lab.indexOf(it.ico) === 0) lab = lab.slice(String(it.ico).length).replace(/^[ \u00A0]+/, '');
      out.push(jbItem({ id:it.id, ico:it.ico, lab:lab }));
    }
    return out;
  }
  window.jb356SheetItems = function(defId){
    if(defId === 'v205PrepFolder') return buildSheetItems(PREP_ITEMS);
    if(defId === 'v210AirFolder') return buildSheetItems(AIR_ITEMS);
    if(defId === 'v356TripFolder') return buildSheetItems(TRIP_ITEMS);
    return null;
  };
  function ensureTripFolder(){
    var grid = el('v214IconGrid'); if(!grid) return null;
    var f = el('v356TripFolder');
    if(!f){
      f = document.createElement('div'); f.id = 'v356TripFolder'; f.className = 'v214cell v356folder';
      f.innerHTML = '<button type="button" id="v356TripToggle" aria-expanded="false" aria-haspopup="dialog">' +
        '<span class="v356tripicon" aria-hidden="true">🗺️</span>' +
        '<span class="v356triplab" id="v356TripLab"></span></button>';
      f.querySelector('#v356TripToggle').addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
        try{ if(window.jb347Sheet && typeof window.jb347Sheet.open === 'function') window.jb347Sheet.open('v356TripFolder'); }catch(e2){}
      });
      grid.appendChild(f);
    }
    return f;
  }

  /* =====================================================================
     5. A2/A6 — 동적 그리드 + 전체 도구 꾹 누르기 → 홈 추가 / 홈에서 제거
     ===================================================================== */
  function homeAdded(){
    try{ var raw = lsGet(LS_HOME_ADDED) || nativeLoad(LS_HOME_ADDED); var a = raw ? JSON.parse(raw) : []; return Array.isArray(a) ? a : []; }catch(e){ return []; }
  }
  function saveHomeAdded(a){
    var s = JSON.stringify((a || []).slice(0, 12));
    lsSet(LS_HOME_ADDED, s); nativeSave(LS_HOME_ADDED, s);
  }
  function beadColor(id){
    var pal = ['#3b82f6,#1d4ed8', '#0d9488,#0f766e', '#7c3aed,#5b21b6', '#e11d48,#9f1239', '#16a34a,#15803d', '#ea580c,#c2410c'];
    var h = 0, s = String(id || '');
    for(var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 997;
    return pal[h % pal.length];
  }
  function renderHomeAdded(){
    var wrap = el('v245FanOutWrap'); if(!wrap) return;
    var list = homeAdded();
    var sig = JSON.stringify(list);
    if(wrap.__v356Sig === sig) return;
    wrap.__v356Sig = sig;
    var h = '';
    for(var i = 0; i < list.length; i++){
      var it = list[i]; if(!it || !it.id) continue;
      var c = beadColor(it.id).split(',');
      h += '<div class="v356addcell v214cell" data-v356-added="' + esc(it.id) + '" style="order:' + (30 + i) + '">' +
        '<button type="button" class="v356addbtn" data-v356-run="' + esc(it.id) + '" aria-label="' + esc(it.lab || '') + '" title="' + esc(it.lab || '') + '">' +
        '<span class="v356addico" aria-hidden="true" style="background:radial-gradient(circle at 32% 26%,#ffffff 0%,' + esc(c[0]) + ' 52%,' + esc(c[1]) + ' 100%)">' + esc(it.ico || '⭐') + '</span>' +
        '<span class="v356addlab">' + esc(it.lab || '') + '</span></button></div>';
    }
    wrap.innerHTML = h;
    bindAddedLongPress();
  }
  function countHomeCells(grid){
    var n = 0;
    try{
      var kids = grid.children;
      for(var i = 0; i < kids.length; i++){
        var k = kids[i]; if(!k || k.id === 'v214IconPanels') continue;
        if(k.id === 'v205FolderHub' || k.id === 'aiPhotoGrid' || k.id === 'aiTripRow3' || k.id === 'v245FanOutWrap'){
          var sub = k.children;
          for(var j = 0; j < sub.length; j++){
            var s = sub[j]; if(!s || s.id === 'v210HubMore' || s.id === 'aiSosBtn') continue;
            if(s.id === 'v210HubBtn') continue;   /* v357 ②: 🌤️ 날씨는 여행 비서 헤더 아이콘으로 이동 — 홈 개수에서 제외 */
            if(visibleIcon(s)) n++;
          }
          continue;
        }
        if(visibleIcon(k)) n++;
      }
    }catch(e){}
    return n;
  }
  function visibleIcon(e){
    try{ if(!e) return false; if(e.hidden) return false; var r = e.getBoundingClientRect(); return !(r.width === 0 && r.height === 0); }catch(e0){ return false; }
  }
  var HOME_CANON = ['v205PrepFolder', 'v210AirFolder', 'v356TripFolder', 'v205RestFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn', 'v265DiaryCell', 'v210HubBtn', 'v240AllToolsCell', 'v265CallCell'];
  function applyHomeOrder(){
    var grid = el('v214IconGrid'); if(!grid) return;
    if(grid.__v356Ordered && el('v356TripFolder') && el('v356TripFolder').style.order) return;
    for(var i = 0; i < HOME_CANON.length; i++){
      var e = el(HOME_CANON[i]);
      if(e){ try{ e.style.order = String(i + 1); }catch(e0){} }
    }
    try{ var panels = el('v214IconPanels'); if(panels) panels.style.order = '99'; }catch(e1){}
    grid.__v356Ordered = true;
  }
  function decorateHome(){
    var grid = el('v214IconGrid'); if(!grid) return;
    ensureTripFolder();
    applyHomeOrder();
    renderHomeAdded();
    var n = countHomeCells(grid);
    var want4 = n >= 10;
    try{
      if(grid.classList.contains('v356grid4') !== want4) grid.classList.toggle('v356grid4', want4);
      if(grid.classList.contains('v356grid3') === want4) grid.classList.toggle('v356grid3', !want4);
    }catch(e0){}
    grid.setAttribute('data-v356-count', String(n));
    grid.setAttribute('data-v356-cols', want4 ? '4' : '3');
    applyLabels();
  }
  function currentSheetItem(id){
    try{ var its = window.jb347Sheet && window.jb347Sheet.items ? window.jb347Sheet.items() : []; for(var i = 0; i < its.length; i++){ if(its[i] && String(its[i].id) === String(id)) return its[i]; } }catch(e){}
    return null;
  }
  function addHomeItem(id){
    var it = currentSheetItem(id);
    if(!it) return false;
    var list = homeAdded();
    for(var i = 0; i < list.length; i++){ if(list[i] && list[i].id === id){ toast(t('alreadyToast')); return false; } }
    var lab = String(it.lab || '').replace(EMOJI_LEAD, '').trim();
    list.push({ id:id, ico:it.ico || '⭐', lab:lab });
    saveHomeAdded(list);
    renderHomeAdded();
    decorateHome();
    toast(t('addedToast'));
    return true;
  }
  function removeHomeItem(id){
    var list = homeAdded(), out = [];
    for(var i = 0; i < list.length; i++){ if(list[i] && list[i].id !== id) out.push(list[i]); }
    saveHomeAdded(out);
    renderHomeAdded();
    decorateHome();
    toast(t('removedToast'));
    return true;
  }
  var LP_MS = 480, lpTimer = 0, lpTarget = null, lpFired = false;
  function bindAddedLongPress(){
    /* 이벤트 위임(문서 1곳)으로 처리 — renderHomeAdded 마다 재바인딩 불필요 */
  }
  function wireLongPress(){
    if(window.__v356LPWire) return; window.__v356LPWire = true;
    document.addEventListener('pointerdown', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        /* 홈에서 꾹 눌러 제거 (꺼낸 아이콘) */
        var added = tg.closest('#v245FanOutWrap [data-v356-added]');
        if(added && !ev.target.closest('.v356addbtn') === false){
          var aid = added.getAttribute('data-v356-added');
          clearTimeout(lpTimer); lpFired = false;
          lpTimer = setTimeout(function(){ lpFired = true; try{ if(navigator.vibrate) navigator.vibrate(14); }catch(eV){} removeHomeItem(aid); }, LP_MS);
          return;
        }
        /* 전체 도구 시트에서 꾹 눌러 꺼내기 */
        var inSheet = tg.closest('#v347Sheet');
        if(inSheet && window.jb347Sheet && window.jb347Sheet.current && window.jb347Sheet.current() === 'alltools'){
          var card = tg.closest('[data-v347-item]');
          if(card){
            var cid = card.getAttribute('data-v347-item');
            clearTimeout(lpTimer); lpFired = false;
            lpTimer = setTimeout(function(){ lpFired = true; try{ if(navigator.vibrate) navigator.vibrate(14); }catch(eV){} addHomeItem(cid); }, LP_MS);
          }
        }
      }catch(e){}
    }, true);
    var cancel = function(){ clearTimeout(lpTimer); };
    document.addEventListener('pointerup', function(ev){
      clearTimeout(lpTimer);
      if(lpFired){ try{ ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation(); }catch(e0){} lpFired = false; }
    }, true);
    document.addEventListener('pointercancel', cancel, true);
    document.addEventListener('pointermove', function(ev){
      if(!lpTimer) return;
      if(ev && (Math.abs(ev.movementX || 0) > 8 || Math.abs(ev.movementY || 0) > 8)){ /* 스크롤 시 취소 */ }
    }, true);
    /* 꺼낸 아이콘 탭 → 원래 기능 실행 */
    document.addEventListener('click', function(ev){
      try{
        var tg = ev && ev.target; if(!tg || !tg.closest) return;
        var btn = tg.closest('#v245FanOutWrap [data-v356-run]');
        if(!btn) return;
        var id = btn.getAttribute('data-v356-run');
        var it = null;
        try{
          var g = window.jb347Sheet && window.jb347Sheet.allToolsGroups ? window.jb347Sheet.allToolsGroups() : {};
          for(var k in g){ if(!Object.prototype.hasOwnProperty.call(g, k)) continue; for(var i = 0; i < g[k].length; i++){ if(g[k][i] && g[k][i].id === id){ it = g[k][i]; break; } } }
        }catch(e1){}
        if(it && typeof it.run === 'function'){ try{ ev.preventDefault(); }catch(e2){} try{ ev.stopPropagation(); }catch(e3){} setTimeout(function(){ try{ it.run(); }catch(e4){} }, 10); }
      }catch(e){}
    }, true);
  }
  function ensureSheetHint(){
    try{
      var root = el('v347SheetRoot'); if(!root || !root.classList.contains('on')) return;
      var body = el('v347SheetBody'); if(!body) return;
      var all = !!(window.jb347Sheet && window.jb347Sheet.current && window.jb347Sheet.current() === 'alltools');
      var hint = el('v356SheetHint');
      if(!all){ if(hint && hint.parentNode) hint.parentNode.removeChild(hint); return; }
      if(hint) return;
      hint = document.createElement('p'); hint.id = 'v356SheetHint'; hint.textContent = t('hintAdd');
      if(body.firstChild) body.insertBefore(hint, body.firstChild); else body.appendChild(hint);
    }catch(e){}
  }

  /* =====================================================================
     6. B7 — 낙서장: 기본 타이핑 + 저장(앱 목록) / 사진첩 저장 분리
     ===================================================================== */
  function padListLoad(){
    try{ var a = JSON.parse(lsGet(LS_PAD) || '[]'); return Array.isArray(a) ? a : []; }catch(e){ return []; }
  }
  function padListSave(a){ lsSet(LS_PAD, JSON.stringify((a || []).slice(0, 20))); }
  function paintPadList(){
    var card = el('padCard'); if(!card) return;
    var box = el('v356PadList');
    if(!box){
      box = document.createElement('div'); box.id = 'v356PadList';
      card.appendChild(box);
      box.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 5){ try{ if(n.getAttribute && n.getAttribute('data-v356-pad')){ return; } }catch(e0){} n = n.parentNode; d++; }
      });
    }
    var list = padListLoad();
    if(!list.length){ box.innerHTML = ''; box.hidden = true; return; }
    box.hidden = false;
    var h = '';
    for(var i = 0; i < list.length; i++){
      var it = list[i]; if(!it) continue;
      h += '<div class="v356padRow" data-v356-pad="' + esc(it.id || '') + '">' + (it.img ? '<img src="' + esc(it.img) + '" alt="">' : '') + '<span>' + esc(it.text || it.date || '') + '</span></div>';
    }
    box.innerHTML = h;
  }
  function padTextValue(){
    var ta = el('v310PadTypeInput');
    return ta ? String(ta.value || '').trim() : '';
  }
  function padCanvasUrl(){
    var cv = el('padCanvas'); if(!cv || !cv.toDataURL) return '';
    try{ return String(cv.toDataURL('image/png') || ''); }catch(e){ return ''; }
  }
  function padSaveApp(){
    var cvUrl = padCanvasUrl(), txt = padTextValue();
    var blank = true;
    try{ if(cvUrl){ var c = el('padCanvas'); var ctx = c.getContext('2d'); if(ctx){ var d = ctx.getImageData(0, 0, Math.min(8, c.width), Math.min(8, c.height)).data; for(var i = 3; i < d.length; i += 4){ if(d[i] !== 0){ blank = false; break; } } } } }catch(e0){}
    if(blank && !txt){ toast(t('padEmpty')); return false; }
    var list = padListLoad();
    list.unshift({ id:'p' + Date.now(), date:(new Date()).toISOString().slice(0, 16).replace('T', ' '), text:txt || t('padTitle'), img:blank ? '' : cvUrl });
    padListSave(list);
    paintPadList();
    /* 앱 내 목록(localStorage)에만 저장 — 사진첩(갤러리)에는 저장하지 않는다 */
    toast(t('padSavedApp'));
    return true;
  }
  function padEnsureButtons(){
    var tools = el('padTools'); if(!tools) return;
    var gal = el('padSaveBtn');
    if(gal){
      var gl = t('padSaveGal');
      if(gal.textContent !== '📸 ' + gl && gal.textContent !== gl) try{ gal.textContent = '📸 ' + gl; }catch(e0){}
    }
    var b = el('v356PadSaveApp');
    if(!b){
      b = document.createElement('button'); b.type = 'button'; b.className = 'padtool'; b.id = 'v356PadSaveApp';
      b.textContent = t('padSaveApp');
      b.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} padSaveApp(); });
      try{ if(gal && gal.parentNode === tools) tools.insertBefore(b, gal); else tools.appendChild(b); }catch(e1){}
    } else if(b.textContent !== t('padSaveApp')) b.textContent = t('padSaveApp');
    paintPadList();
  }
  function padOnOpen(){
    padAutoTried = false;
    padEnsureButtons();
  }
  var padAutoTried = false;
  function padAutoType(){
    /* 기본 입력 모드 = 타이핑(텍스트 입력) — v310 타이핑 버튼이 생기면 한 번 눌러 연다 */
    if(padAutoTried) return;
    var tb = el('v310PadTypeBtn'); if(!tb) return;
    padAutoTried = true;
    try{
      var box = el('v310PadTypeBox');
      if(!box || box.hidden){ if(tb.click) tb.click(); }
    }catch(e){}
  }
  var padWasHidden = true;
  function padTick(){
    var m = el('padModal'); if(!m) return;
    var hid = !!m.hidden;
    if(padWasHidden && !hid){ padWasHidden = false; padOnOpen(); }
    else if(!padWasHidden && hid){ padWasHidden = true; }
    else if(!hid){ padAutoType(); }
  }

  /* =====================================================================
     7. 초기화
     ===================================================================== */
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ ensureTopSlot(); }catch(e1){}
    try{ wireLongPress(); }catch(e2){}
    try{ decorateHome(); }catch(e3){}
    try{ ensureSheetHint(); }catch(e4){}
    try{ padTick(); }catch(e5){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v356Front')) return; }catch(eP){}
        try{ ensureTopSlot(); }catch(e0){}
        try{ decorateHome(); }catch(e1){}
        try{ ensureSheetHint(); }catch(e2){}
        try{ padTick(); }catch(e3){}
      }, 1000);   /* v390 ⚡ 500ms → 1000ms (라벨·홈 장식 주기 점검) */
    }catch(e6){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ decorateHome(); }catch(e){} }, 420); } }catch(e0){}
      }, true);
    }catch(e7){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb356Front = {
        version: VERSION, T: T, t: t,
        injectCss: injectCss, ensureTopSlot: ensureTopSlot, dismissBar: dismissBar,
        applyLabels: applyLabels, dedupeEmoji: dedupeEmoji,
        decorateHome: decorateHome, ensureTripFolder: ensureTripFolder,
        countHomeCells: countHomeCells, homeAdded: homeAdded, addHomeItem: addHomeItem, removeHomeItem: removeHomeItem,
        ensureSheetHint: ensureSheetHint, padOnOpen: padOnOpen, padSaveApp: padSaveApp, padListLoad: padListLoad,
        LS: { HOME_ADDED: LS_HOME_ADDED, PAD: LS_PAD }, TRIP_ITEMS: TRIP_ITEMS, PREP_ITEMS: PREP_ITEMS, AIR_ITEMS: AIR_ITEMS
      };
      window.jb356SheetItems = window.jb356SheetItems;
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
