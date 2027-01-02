/* =====================================================================
   v380 ①~⑦ UX 개편 (modules/v380-ux.js · v347-gems v380-loader 가 불러온다 · index.html 무증가)
     ① AI 렌즈 — 결과 카드 전용 ✕ 닫기(카메라 유지) · 모드 칩 라벨(설명 · 제품 찾기 · 약국·화장품 · 면세환급 · 명소 해설)
        · 면세환급 안내 "가격표·영수증을 촬영해 주세요" · 설명은 「이 화면 설명」을 눌러야 시작(자동 반복 없음)
     ② 하단 바로가기 도크 — [번역] [AI 대화] [AI 렌즈] [택시] [＋] 5칸(아이콘만) · 오른쪽 ＋ 슬롯(점선/반투명) → 선택기
        · 기존에 직접 바꾼 저장값(jb311_dock_v1)은 유지, 예전 기본값(alltools·airport)만 새 기본값으로 1회 이행
     ③ AI 대화 아이콘 — 말하는 June bee 꿀벌 캐릭터 + 말풍선(ai-chat-bee.png 오프라인 번들) · 1탭으로 AI 튜터/대화
        (v379-tutor 정책 존중 — 무료 즉시 차단 / 유료 3일 체험 / 고정 팝업)
     ④ 상단 통합 알림 바 — 클릭 대상을 STATE.curAlert 로 고정 (modules/v361-status-slot.js)
     ⑤ BeeChat 슬랭 3단계 가드 — 0원 정규화·미니 사전·조용한 신고 (modules/v347-beechat.js)
     ⑥ 수하물 분실·지연 대처 — 공항별 카운터 접힘 하위 폴더(30곳 · Lost & Found/Baggage Service 위치 · 공식 신고 링크)
     ⑦ 항공권 싼 시기 — 승인 클룩(AID 150406) 제휴 최저가 링크 (기존 v294 affLink 패턴 재사용 · JB_AFF.klook)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb380) return;
  var VERSION = 380;
  var KLOOK_AID = '150406';
  var KLOOK_SEARCH = 'https://www.klook.com/ko/search/result/?query=';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  var T = {
    resClose: { ko: '결과 닫기', en: 'Close result', ja: '結果を閉じる', zh: '关闭结果', th: 'ปิดผลลัพธ์', vi: 'Đóng kết quả', es: 'Cerrar resultado', ru:'Закрыть результат' },
    dockTr: { ko: '번역', en: 'Translate', ja: '翻訳', zh: '翻译', th: 'แปล', vi: 'Dịch', es: 'Traducir', ru:'Переводить' },
    dockChat: { ko: 'AI 대화', en: 'AI chat', ja: 'AI会話', zh: 'AI 对话', th: 'คุยกับ AI', vi: 'Trò chuyện AI', es: 'Charla IA', ru:'AI чат' },
    dockLens: { ko: 'AI 렌즈', en: 'AI lens', ja: 'AIレンズ', zh: 'AI 镜头', th: 'เลนส์ AI', vi: 'Ống kính AI', es: 'Lente IA', ru:'AI-объектив' },
    bagTitle: { ko: '공항별 수하물 서비스 · 공식 신고', en: 'Baggage service by airport · official reports', ja: '空港別の手荷物サービス・公式届出', zh: '各机场行李服务 · 官方申报', th: 'บริการกระเป๋า baggage ตามสนามบิน · แจ้งทางการ', vi: 'Dịch vụ hành lý theo sân bay · khai báo chính thức', es: 'Servicio de equipajes por aeropuerto · reporte oficial', ru:'Выдача багажа в аэропорту · официальные отчеты' },
    bagSub: { ko: 'Lost & Found · Baggage Service 카운터 위치와 공식 신고 링크 30곳', en: 'Lost & Found · Baggage Service counter locations and official report links for 30 airports', ja: 'Lost & Found · Baggage Service カウンターの場所と公式届出リンク 30空港', zh: '30 个机场的 Lost & Found · Baggage Service 柜台位置与官方申报链接', th: 'ตำแหน่งเคาน์เตอร์ Lost & Found · Baggage Service และลิงก์แจ้งทางการ 30 สนามบิน', vi: 'Vị trí quầy Lost & Found · Baggage Service và liên kết khai báo chính thức 30 sân bay', es: 'Ubicación de mostradores Lost & Found · Baggage Service y enlaces oficiales de 30 aeropuertos', ru:'Бюро находок · Расположение стоек службы выдачи багажа и ссылки на официальные отчеты для 30 аэропортов.' },
    bagNote: { ko: '카운터 위치·번호는 터미널·항공사마다 달라요 — 도착 후 수하물 수취대 옆 항공사 카운터에서 신고하세요', en: 'Counter locations and phone numbers differ by terminal and airline — report at your airline desk next to the baggage carousel right after arrival', ja: 'カウンターの場所・電話番号はターミナルや航空会社ごとに異なります — 到着後、手荷物受取場の横の航空会社カウンターで届け出てください', zh: '柜台位置和电话因航站楼、航空公司而异 — 到达后请在行李提取转盘旁的航空公司柜台申报', th: 'ตำแหน่งและเบอร์เคาน์เตอร์ต่างกันตามอาคารและสายการบิน — แจ้งที่เคาน์เตอร์สายการบินข้างสายพานกระเป๋าหลังถึง', vi: 'Vị trí và số điện thoại quầy khác nhau theo nhà ga và hãng bay — hãy khai báo tại quầy hãng cạnh băng chuyền hành lý ngay khi đến', es: 'La ubicación y el teléfono del mostrador varían según la terminal y la aerolínea — decláralo en el mostrador de tu aerolínea junto a la cinta de equipajes al llegar', ru:'Расположение стоек и номера телефонов различаются в зависимости от терминала и авиакомпании — сообщите об этом на стойке авиакомпании рядом с багажной лентой сразу после прибытия.' },
    bagOfficial: { ko: '공식 신고', en: 'Official report', ja: '公式届出', zh: '官方申报', th: 'แจ้งทางการ', vi: 'Khai báo chính thức', es: 'Reporte oficial', ru:'Официальный отчет' },
    klookTitle: { ko: '클룩 항공권·공항 서비스', en: 'Klook flights & airport services', ja: 'Klook 航空券・空港サービス', zh: 'Klook 机票·机场服务', th: 'ตั๋วเครื่องบิน·บริการสนามบิน Klook', vi: 'Vé máy bay·dịch vụ sân bay Klook', es: 'Vuelos y servicios de aeropuerto Klook', ru:'Klook: авиабилеты и услуги аэропорта' },
    klookSub: { ko: '승인된 클룩 제휴 링크로 이동해요 · 항공권·공항 이동·투어를 함께 찾아볼 수 있어요', en: 'Opens the approved Klook partner link · search flights, airport transfers and tours', ja: '承認済みの Klook 提携リンクへ移動します · 航空券・空港送迎・ツアーをまとめて探せます', zh: '前往已批准的 Klook 合作链接 · 可一起查找机票、机场接送和旅游项目', th: 'ไปยังลิงก์พาร์ตเนอร์ Klook ที่อนุมัติแล้ว · ค้นหาตั๋วเครื่องบิน รถรับส่งสนามบิน และทัวร์', vi: 'Mở liên kết đối tác Klook đã duyệt · tìm vé máy bay, đưa đón sân bay và tour', es: 'Abre el enlace de socio Klook aprobado · busca vuelos, traslados y tours', ru:'Открывает утвержденную партнерскую ссылку Klook · поиск рейсов, трансферов из аэропорта и туров.' },
    klookBtn: { ko: '클룩에서 항공권 찾기', en: 'Find flights on Klook', ja: 'Klook で航空券を探す', zh: '在 Klook 查找机票', th: 'ค้นหาตั๋วเครื่องบินใน Klook', vi: 'Tìm vé máy bay trên Klook', es: 'Buscar vuelos en Klook', ru:'Найдите авиабилеты на Klook' }
  };
  function t(k) { var row = T[k] || {}; return String(row[lang()] || row.en || row.ko || k); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e2) { }
  }
  function haptic(kind) {
    try { if (typeof window.jb377Haptic === 'function') { window.jb377Haptic(kind || 'tap'); return; } } catch (e0) { }
    try { if (window.jb374Haptic) { window.jb374Haptic(kind || 'tap'); return; } } catch (e1) { }
    try { if (navigator.vibrate) navigator.vibrate(8); } catch (e2) { }
  }
  function openExt(u) {
    var url = String(u || '').trim(); if (!url) return false;
    try { if (window.jb215 && typeof window.jb215.openUrl === 'function') { window.jb215.openUrl(url); return true; } } catch (e0) { }
    try { window.open(url, '_blank'); return true; } catch (e1) { }
    try { location.href = url; return true; } catch (e2) { }
    return false;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v380Css')) return;
      var st = document.createElement('style'); st.id = 'v380Css';
      st.textContent =
        /* ② 도크 5칸 — 지도·카메라 폴더 줄은 숨기고(카메라 폴더가 열릴 때만 보임) 5칸이 화면 폭을 꽉 나눠 갖는다 */
        '#bottomToolsBar > #v287MapSlot{display:none !important}' +
        '#bottomToolsBar > #v269CamBar{display:none !important}' +
        '#bottomToolsBar.v273camopen > #v269CamBar{display:flex !important}' +
        '#bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0 !important;min-width:0 !important;width:auto !important;max-width:none !important}' +
        '#bottomToolsBar #v269AddBtn .v269qico{border:1.8px dashed rgba(100,116,139,.6) !important;border-radius:13px !important;background:rgba(148,163,184,.10) !important;box-shadow:none !important;color:#64748b !important;font-size:26px !important;line-height:1 !important;display:inline-flex !important;align-items:center !important;justify-content:center !important;font-weight:800 !important}' +
        'html[data-theme="dark"] #bottomToolsBar #v269AddBtn .v269qico{border-color:rgba(148,163,184,.55) !important;color:#cbd5e1 !important;background:rgba(148,163,184,.08) !important}' +
        '.v380tileBee{padding:1px !important;background:linear-gradient(160deg,#FFF7D6 0%,#FFE08A 100%) !important;border-color:#E5B93C !important}' +
        'html[data-theme="dark"] .v380tileBee{background:linear-gradient(160deg,#3B3119 0%,#2B2413 100%) !important;border-color:#B8860B !important}' +
        '.v380tileBee .v380beeImg{display:block !important;width:100% !important;height:100% !important;object-fit:contain !important;pointer-events:none}' +
        /* ① AI 렌즈 결과 닫기 ✕ + 카드 좌우 잘림 방지 */
        '#liveFullModal #v224LiveStack{min-width:0;max-width:100%}' +
        '#liveFullModal #liveFullScroll{overflow-x:hidden}' +
        '#liveFullModal #v217LiveCard{width:100%;min-width:0;box-sizing:border-box}' +
        '#liveFullModal #v217LiveCard *{box-sizing:border-box}' +
        '#v380ResultX{align-self:flex-end;display:inline-flex;align-items:center;gap:5px;min-height:32px;padding:4px 11px 4px 9px;border-radius:999px;border:1.5px solid rgba(255,255,255,.42);background:rgba(15,23,42,.76);color:#fff;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent;box-shadow:0 4px 14px rgba(0,0,0,.35)}' +
        '#v380ResultX:active{transform:scale(.95)}' +
        '#v380ResultX[hidden]{display:none !important}' +
        '#v380ResultX .v380rxX{font-size:14px;line-height:1;font-weight:900}' +
        '#v215LiveModes .v215lmode{white-space:nowrap !important}' +
        /* ⑥ 수하물 접힘 하위 폴더 · ⑦ 클룩 카드 */
        '.v380acc{padding:0 !important;overflow:hidden}' +
        '.v380accHead{display:flex;align-items:center;gap:9px;width:100%;min-height:54px;padding:11px 12px;border:0;background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer}' +
        '.v380accIco{flex:0 0 auto;width:34px;height:34px;border-radius:11px;display:inline-flex;align-items:center;justify-content:center;background:rgba(240,165,0,.16);font-size:17px}' +
        '.v380accTt{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v380accTt b{font-size:13.5px;font-weight:900;line-height:1.3}' +
        '.v380accTt small{font-size:11px;font-weight:700;line-height:1.35;color:var(--sub,#64748b)}' +
        '.v380accChev{flex:0 0 auto;font-size:13px;color:var(--sub,#64748b);transition:transform .18s ease}' +
        '.v380acc.open .v380accChev{transform:rotate(180deg)}' +
        '.v380accBody{border-top:1px solid rgba(100,116,139,.2);padding:10px 12px 12px}' +
        '.v380accBody[hidden]{display:none !important}' +
        '.v380bagNote{margin:0 0 9px;font-size:11.5px;font-weight:800;line-height:1.45;color:#92400E;background:rgba(240,165,0,.12);border-radius:10px;padding:8px 10px}' +
        'html[data-theme="dark"] .v380bagNote{color:#FFD98A}' +
        '.v380bagList{display:flex;flex-direction:column;gap:7px}' +
        '.v380bagRow{border:1px solid rgba(100,116,139,.24);border-radius:12px;padding:8px 10px;display:flex;flex-direction:column;gap:4px;background:var(--card,rgba(255,255,255,.6))}' +
        '.v380bagTop{display:flex;align-items:center;gap:6px}' +
        '.v380bagCode{flex:0 0 auto;min-width:38px;text-align:center;padding:2px 5px;border-radius:7px;background:#1E293B;color:#FFC62E;font-size:11px;font-weight:900;letter-spacing:.4px}' +
        '.v380bagNm{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;line-height:1.3}' +
        '.v380bagLoc{margin:0;font-size:11.5px;font-weight:700;line-height:1.45;color:var(--sub,#475569);word-break:keep-all}' +
        '.v380bagLink{align-self:flex-start;min-height:30px;padding:3px 10px;border-radius:999px;border:1.5px solid rgba(37,99,235,.45);background:rgba(37,99,235,.10);color:#1D4ED8;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v380bagLink{color:#93C5FD;border-color:rgba(147,197,253,.45);background:rgba(37,99,235,.2)}' +
        '.v380klookBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:44px;margin:8px 0 0;padding:8px 12px;border-radius:12px;border:1.5px solid #FF5722;background:linear-gradient(135deg,#FF7043,#FF5722);color:#fff;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v380klookBtn:active{filter:brightness(.96)}' +
        '.v380klookBadge{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:6px;background:#fff;color:#FF5722;font-size:12px;font-weight:900}' +
        '.v380klookNote{margin:6px 0 0;font-size:10.5px;font-weight:700;line-height:1.4;color:var(--sub,#64748b)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① AI 렌즈 — 결과 닫기 ✕ · 칩/안내 문구 · 수동 재설명
     ===================================================================== */
  var LIVE_HINTS = { '': 'liveHintGeneral', shop: 'liveHintShop', pharm: 'liveHintPharm', price: 'liveHintPrice', docent: 'liveHintDocent' };
  var LIVE_LABEL_KEY = { '': 'liveGeneral', shop: 'liveShop', pharm: 'livePharm', price: 'livePrice', docent: 'liveDocent' };
  var FALLBACK_LABEL = {
    '': { ko: '설명', en: 'Explain', ja: '説明', zh: '说明', th: 'อธิบาย', vi: 'Giải thích', es: 'Explicar', ru:'Объяснять' },
    shop: { ko: '제품 찾기', en: 'Find product', ja: '商品を探す', zh: '找同款', th: 'ค้นหาสินค้า', vi: 'Tìm sản phẩm', es: 'Buscar producto', ru:'Найти продукт' },
    pharm: { ko: '약국·화장품', en: 'Pharmacy', ja: '薬局', zh: '药店·化妆品', th: 'ร้านยา', vi: 'Nhà thuốc', es: 'Farmacia', ru:'Аптека' },
    price: { ko: '면세환급', en: 'Tax refund', ja: '免税還付', zh: '退税', th: 'คืนภาษี', vi: 'Hoàn thuế', es: 'Reembolso de impuestos', ru:'Возврат налога' },
    docent: { ko: '명소 해설', en: 'Landmark guide', ja: '名所解説', zh: '景点讲解', th: 'ไกด์สถานที่', vi: 'Thuyết minh danh thắng', es: 'Guía de lugares', ru:'Путеводитель по достопримечательностям' }
  };
  function liveModeNow() {
    try { if (window.jb215 && typeof window.jb215.liveModeNow === 'function') return String(window.jb215.liveModeNow() || ''); } catch (e0) { }
    try { return String(window.__jb215LiveMode || ''); } catch (e1) { }
    return '';
  }
  function liveOpen() { var m = el('liveFullModal'); return !!(m && !m.hidden); }
  function liveHasResult() {
    try {
      var tx = el('liveFullText'), card = el('v217LiveCard');
      if (tx && !tx.hidden && String(tx.textContent || '').trim()) return true;
      if (card && !card.hidden && String(card.innerHTML || '').trim()) return true;
      var ring = el('liveFullRing');
      if (ring && !ring.hidden) return true;
    } catch (e) { }
    return false;
  }
  function ensureResultX() {
    try {
      var live = el('liveFullModal'); if (!live) return null;
      var x = el('v380ResultX');
      if (!x) {
        var stack = el('v224LiveStack') || el('liveFullScroll') || live;
        x = document.createElement('button');
        x.type = 'button'; x.id = 'v380ResultX'; x.hidden = true;
        x.innerHTML = '<span class="v380rxX" aria-hidden="true">✕</span><span class="v380rxTxt"></span>';
        if (stack.firstChild) stack.insertBefore(x, stack.firstChild); else stack.appendChild(x);
        x.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          closeResult();
        });
      }
      var lab = t('resClose');
      x.setAttribute('aria-label', lab); x.title = lab;
      var tx = x.querySelector('.v380rxTxt'); if (tx && tx.textContent !== lab) tx.textContent = lab;
      var show = liveHasResult();
      if (x.hidden === show) x.hidden = !show;
      return x;
    } catch (e) { return null; }
  }
  /* 결과 카드만 닫고 카메라(라이브 화면)는 그대로 둔다 — 다시 「이 화면 설명」을 누르면 새로 설명 */
  function closeResult() {
    try {
      try { if (typeof window.v157MuteSpeech === 'function') window.v157MuteSpeech('v380ResultClose'); } catch (e0) { }
      try { var sb = el('liveFullStopBtn'); if (sb && sb.click) sb.click(); } catch (e1) { }
      try { if (window.jb217 && typeof window.jb217.liveCardClear === 'function') window.jb217.liveCardClear(); } catch (e2) { }
      try { var sc = el('v374ShopCard'); if (sc) { sc.innerHTML = ''; sc.hidden = true; } } catch (e3) { }
      try { var shop = (window.jb374Lens && window.jb374Lens.ui) ? window.jb374Lens.ui().shop : null; if (shop) { shop.lastKey = ''; shop.last = null; shop.busy = false; } } catch (e4) { }
      try { var ring = el('liveFullRing'); if (ring) ring.hidden = true; } catch (e5) { }
      var tx = el('liveFullText'), hint = el('liveFullHint');
      if (tx) { tx.textContent = ''; tx.hidden = true; }
      if (hint) { hint.textContent = liveHintText(); hint.hidden = false; }
      try { var ans = el('aiAns'); if (ans) { ans.dataset.empty = '1'; ans.textContent = ''; } } catch (e6) { }
      try { var x = el('v380ResultX'); if (x) x.hidden = true; } catch (e7) { }
      haptic('tap');
      return true;
    } catch (e) { return false; }
  }
  function liveHintText() {
    var m = liveModeNow();
    var key = LIVE_HINTS[m] || LIVE_HINTS[''];
    try { if (window.jb215 && typeof window.jb215.t === 'function') { var v = window.jb215.t(key); if (v && v !== key) return String(v); } } catch (e0) { }
    return '';
  }
  function paintLiveUi() {
    try {
      if (!liveOpen()) return false;
      var chips = qsa('#v215LiveModes .v215lmode');
      for (var i = 0; i < chips.length; i++) {
        var b = chips[i];
        var m = String(b.getAttribute('data-v215mode') || '');
        var lbl = '';
        var k = LIVE_LABEL_KEY[m] || 'liveGeneral';
        try { if (window.jb215 && typeof window.jb215.t === 'function') { var v = window.jb215.t(k); if (v && v !== k) lbl = String(v); } } catch (e0) { }
        if (!lbl) { var row = FALLBACK_LABEL[m] || FALLBACK_LABEL['']; lbl = row[lang()] || row.en || row.ko || ''; }
        if (lbl && b.textContent !== lbl) b.textContent = lbl;
      }
      var hint = el('liveFullHint'), tx = el('liveFullText');
      if (hint && tx && tx.hidden && !String(tx.textContent || '').trim()) {
        var ht = liveHintText();
        if (ht && hint.textContent !== ht) hint.textContent = ht;
      }
      /* 모드별 안내 문구가 예전 문구로 남아 있지 않게 — 면세환급은 항상 "가격표·영수증을 촬영해 주세요" 로 시작 */
      var mNow = liveModeNow();
      if (mNow === 'price' && hint && tx && tx.hidden && String(hint.textContent || '').indexOf('가격표·영수증') < 0) {
        hint.textContent = liveHintText();
      }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     ②③ 도크 — 번역 · AI 대화 · AI 렌즈 1탭 + ＋ 선택기
     ===================================================================== */
  function dockTranslate() {
    try { if (window.jb215 && typeof window.jb215.toolClose === 'function') window.jb215.toolClose(); } catch (e0) { }
    try { var bar = el('bottomToolsBar'); if (bar && bar.classList) bar.classList.remove('v273camopen'); } catch (e1) { }
    try { var cm = el('v276CommModal'); if (cm && !cm.hidden && window.jb371Modes && typeof window.jb371Modes.goMain === 'function') window.jb371Modes.goMain(); } catch (e2) { }
    try { if (window.jb175 && typeof window.jb175.toTranslator === 'function') window.jb175.toTranslator(); } catch (e3) { }
    try {
      var inp = el('input');
      if (inp) {
        try { if (inp.scrollIntoView) inp.scrollIntoView({ block: 'center' }); } catch (eS) { }
        try { inp.focus(); } catch (eF) { }
      }
    } catch (e4) { }
    haptic('tap');
    return true;
  }
  function dockAiChat() {
    /* v383: 도크 꿀벌 = 「AI 대화」(예약·투어 음성 대화) 전용 창 — AI 튜터(#v265CallBtn · v379 가드)와 분리.
       AI 대화 모듈이 없을 때만 예전 AI 튜터 흐름으로 조용히 되돌아간다. */
    haptic('tap');
    try {
      if (window.jb383AiChat && typeof window.jb383AiChat.open === 'function') return window.jb383AiChat.open();
    } catch (e383) { }
    /* 폴백(v379 정책): 개인 키 있으면 허용 · 무료 즉시 차단 · PRO/프리미엄 첫 3일 체험 · 그 뒤 고정 팝업 */
    try {
      if (window.jb379Tutor && typeof window.jb379Tutor.guard === 'function') {
        if (!window.jb379Tutor.guard()) { haptic('tap'); return false; }
      }
    } catch (e0) { }
    try { if (window.jb265 && typeof window.jb265.callOpen === 'function') return window.jb265.callOpen(); } catch (e1) { }
    try { var c = el('v265CallBtn'); if (c && c.click) { c.click(); return true; } } catch (e2) { }
    return false;
  }
  function dockLens() {
    haptic('tap');
    try { var b = el('aiLiveBtn'); if (b && b.click) { b.click(); return true; } } catch (e0) { }
    try { if (typeof window.startAiLive === 'function') { window.startAiLive(); return true; } } catch (e1) { }
    return false;
  }
  function dockDecorate() {
    try { if (window.v311Pure && typeof window.v311Pure.dockDecorate === 'function') window.v311Pure.dockDecorate(); return true; } catch (e0) { }
    try { var row = el('v269QuickRow'); if (row && row.setAttribute) row.removeAttribute('data-v311-sig'); } catch (e1) { }
    return false;
  }

  /* =====================================================================
     ⑤ 수하물 공항별 카운터 (접힘 하위 폴더) · ⑦ 클룩 제휴 링크
     ===================================================================== */
  var BAG_AIRPORTS = [
    { c: 'ICN', n: '인천국제공항', e: 'Incheon Intl.', l: 'T1·T2 입국장 1층 수하물 수취대 뒤 항공사 Lost Baggage 카운터', le: 'T1/T2 Arrival Hall 1F airline Lost Baggage counter behind the carousel', u: 'https://www.airport.kr/ap_en/1451/subview.do' },
    { c: 'GMP', n: '김포국제공항', e: 'Gimpo Intl.', l: '국제선 청사 1층 입국장 수하물 수취대 옆 항공사 카운터', le: 'Intl. Terminal 1F arrival hall, airline counter beside baggage claim', u: 'https://www.airport.co.kr/gimpo/main.do' },
    { c: 'KIX', n: '간사이국제공항', e: 'Kansai Intl. (Osaka)', l: 'T1·T2 1층 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'T1/T2 1F arrival hall, airline Baggage Service beside baggage claim', u: 'https://www.kansai-airport.or.jp/en/contact/lost-notes' },
    { c: 'NRT', n: '나리타국제공항', e: 'Narita Intl. (Tokyo)', l: 'T1·T2·T3 1층 입국장 항공사 Baggage Service 카운터', le: 'T1/T2/T3 1F arrival hall airline Baggage Service counter', u: 'https://www.narita-airport.jp/en/service/information/lostandfound/' },
    { c: 'HND', n: '하네다공항', e: 'Haneda (Tokyo)', l: 'T3 국제선 입국장 2층 수하물 수취대 옆 항공사 카운터', le: 'T3 Intl. Arrival 2F, airline counter beside baggage claim', u: 'https://tokyo-haneda.com/en/' },
    { c: 'FUK', n: '후쿠오카공항', e: 'Fukuoka', l: '국제선 터미널 1층 입국장 수하물 수취대 옆', le: 'Intl. Terminal 1F arrival hall beside baggage claim', u: 'https://www.fukuoka-airport.jp/en/' },
    { c: 'CTS', n: '신치토세공항(삿포로)', e: 'New Chitose (Sapporo)', l: '국제선 1층 입국장 항공사 Baggage Service', le: 'Intl. 1F arrival hall airline Baggage Service', u: 'https://www.new-chitose-airport.jp/en/' },
    { c: 'BKK', n: '수완나품국제공항(방콕)', e: 'Suvarnabhumi (Bangkok)', l: '2층 입국장 수하물 수취대 옆 항공사 Baggage Service 카운터', le: '2F arrival hall airline Baggage Service beside baggage claim', u: 'https://www.suvarnabhumiairport.com/en' },
    { c: 'DMK', n: '돈므앙국제공항(방콕)', e: 'Don Mueang (Bangkok)', l: 'T1 입국장 수하물 수취대 옆 항공사 카운터', le: 'T1 arrival hall airline counter beside baggage claim', u: 'https://www.donmueangairportthai.com/en' },
    { c: 'HKT', n: '푸켓국제공항', e: 'Phuket', l: '국제선 터미널 입국장 수하물 수취대 옆', le: 'Intl. terminal arrival hall beside baggage claim', u: 'https://www.phuketairportthai.com/en' },
    { c: 'DAD', n: '다낭국제공항', e: 'Da Nang', l: '국제선 터미널 입국장 수하물 수취대 옆 항공사 카운터', le: 'Intl. terminal arrival hall airline counter beside baggage claim', u: 'https://vietnamairport.vn/' },
    { c: 'CXR', n: '깜라인국제공항(나트랑)', e: 'Cam Ranh (Nha Trang)', l: '국제선 터미널 입국장 수하물 수취대 옆', le: 'Intl. terminal arrival hall beside baggage claim', u: 'https://vietnamairport.vn/' },
    { c: 'SGN', n: '떤선녓국제공항(호치민)', e: 'Tan Son Nhat (Ho Chi Minh)', l: '국제선 터미널 입국장 수하물 수취대 옆 항공사 카운터', le: 'Intl. terminal arrival hall airline counter beside baggage claim', u: 'https://vietnamairport.vn/' },
    { c: 'HAN', n: '노이바이국제공항(하노이)', e: 'Noi Bai (Hanoi)', l: 'T2 국제선 입국장 수하물 수취대 옆', le: 'T2 Intl. arrival hall beside baggage claim', u: 'https://vietnamairport.vn/' },
    { c: 'SIN', n: '창이국제공항', e: 'Changi (Singapore)', l: 'T1~T4 수하물 수취 구역(Baggage Claim) 안 Lost & Found 카운터', le: 'T1–T4 Lost & Found counter inside the Baggage Claim hall', u: 'https://www.changiairport.com/en/at-changi/facilities-and-services-directory/changi-airport-lost-and-found-services-retrieve-your-lost-items.html' },
    { c: 'KUL', n: '쿠알라룸푸르국제공항', e: 'Kuala Lumpur', l: 'KLIA T1·T2 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'KLIA T1/T2 arrival hall airline Baggage Service beside baggage claim', u: 'https://www.malaysiaairports.com.my/' },
    { c: 'HKG', n: '홍콩국제공항', e: 'Hong Kong', l: 'T1 도착층(L5) 수하물 수취대 옆 Baggage Enquiry Desk · 공항 Lost & Found(5A005)', le: 'T1 Arrival L5 Baggage Enquiry Desk · Airport Lost & Found (Room 5A005)', u: 'https://www.hongkongairport.com/en/passenger-guide/airport-facilities-services/lost-and-found' },
    { c: 'TPE', n: '타이베이 타오위안공항', e: 'Taoyuan (Taipei)', l: 'T1·T2 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'T1/T2 arrival hall airline Baggage Service beside baggage claim', u: 'https://www.taoyuan-airport.com/english' },
    { c: 'CEB', n: '세부 막탄국제공항', e: 'Mactan-Cebu', l: 'T2 국제선 입국장 수하물 수취대 옆', le: 'T2 Intl. arrival hall beside baggage claim', u: 'https://mactancebuairport.com/' },
    { c: 'MNL', n: '마닐라 니노이 아키노공항', e: 'NAIA (Manila)', l: 'T1·T3 입국장 수하물 수취대 옆 항공사 카운터', le: 'T1/T3 arrival hall airline counter beside baggage claim', u: 'https://www.miaa.gov.ph/' },
    { c: 'DPS', n: '발리 응우라라이공항', e: 'Ngurah Rai (Bali)', l: '국제선 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'Intl. arrival hall airline Baggage Service beside baggage claim', u: 'https://www.baliairport.com/' },
    { c: 'GUM', n: '괌국제공항', e: 'Guam', l: '입국장 수하물 수취대 옆 항공사 카운터', le: 'Arrival hall airline counter beside baggage claim', u: 'https://www.guamairport.com/' },
    { c: 'SYD', n: '시드니 킹스포드공항', e: 'Sydney', l: 'T1 국제선 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'T1 Intl. arrival hall airline Baggage Service beside baggage claim', u: 'https://www.sydneyairport.com.au/' },
    { c: 'DXB', n: '두바이국제공항', e: 'Dubai', l: 'T1·T3 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'T1/T3 arrival hall airline Baggage Service beside baggage claim', u: 'https://www.dubaiairports.ae/' },
    { c: 'CDG', n: '파리 샤를드골공항', e: 'Paris CDG', l: 'T1·T2 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'T1/T2 arrival hall airline Baggage Service beside baggage claim', u: 'https://www.parisaeroport.fr/passagers/services/pour-vous-aider/objets-trouves' },
    { c: 'LHR', n: '런던 히스로공항', e: 'London Heathrow', l: '각 터미널 수하물 수취 홀 항공사 데스크 · 분실물 사무소는 T2·T3 사이(또는 T5 국내선 도착 옆)', le: 'Airline desk in each terminal baggage reclaim · Lost Property between T2/T3 (or T5 domestic arrivals)', u: 'https://www.heathrow.com/at-the-airport/security-and-baggage/Lost-baggage' },
    { c: 'FRA', n: '프랑크푸르트공항', e: 'Frankfurt', l: 'T1 입국장 수하물 수취대 옆 항공사 Baggage Tracing · Lost & Found 사무소 T1 A U1', le: 'T1 arrival hall airline baggage tracing · Lost & Found office T1 Area A U1', u: 'https://www.frankfurt-airport.com/en/at-the-airport/facilities-and-services/lost-and-found.html' },
    { c: 'AMS', n: '암스테르담 스키폴공항', e: 'Amsterdam Schiphol', l: '입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'Arrival hall airline Baggage Service beside baggage claim', u: 'https://www.schiphol.nl/en/at-schiphol/services/lost-and-found/' },
    { c: 'JFK', n: '뉴욕 JFK공항', e: 'New York JFK', l: '각 터미널 입국장 수하물 수취대 옆 항공사 Baggage Service', le: 'Each terminal arrival hall airline Baggage Service beside baggage claim', u: 'https://www.jfkairport.com/lost-and-found' },
    { c: 'LAX', n: '로스앤젤레스국제공항', e: 'Los Angeles LAX', l: 'TBIT·각 터미널 수하물 수취대(Baggage Claim) 입국장 항공사 카운터', le: 'TBIT and each terminal Baggage Claim arrival hall airline counter', u: 'https://www.flylax.com/lax-comments-and-contact-us/baggage-lost-and-found' }
  ];
  function bagLoc(a) {
    if (lang() === 'en' && a.le) return a.le;
    return a.l;
  }
  function ensureBagFolder() {
    try {
      var sc = el('v215ToolScroll'); if (!sc) return false;
      var cur = ''; try { cur = String(window.jb215 && window.jb215.toolCur ? window.jb215.toolCur() : ''); } catch (e0) { }
      if (cur !== 'lostbag') return false;
      var box = el('v380BagFolder');
      if (box && box.parentNode === sc) return true;
      if (!box) {
        box = document.createElement('div');
        box.id = 'v380BagFolder'; box.className = 'v215card v380acc';
        var h = '<button type="button" class="v380accHead" id="v380BagToggle" aria-expanded="false"><span class="v380accIco" aria-hidden="true">🧳</span><span class="v380accTt"><b>' + esc(t('bagTitle')) + '</b><small>' + esc(t('bagSub')) + '</small></span><span class="v380accChev" aria-hidden="true">▾</span></button>' +
          '<div class="v380accBody" id="v380BagBody" hidden><p class="v380bagNote">' + esc(t('bagNote')) + '</p><div class="v380bagList">';
        for (var i = 0; i < BAG_AIRPORTS.length; i++) {
          var a = BAG_AIRPORTS[i];
          h += '<div class="v380bagRow" data-v380-iata="' + esc(a.c) + '"><div class="v380bagTop"><span class="v380bagCode">' + esc(a.c) + '</span><b class="v380bagNm">' + esc(lang() === 'en' ? a.e : a.n) + '</b></div>' +
            '<p class="v380bagLoc">' + esc(bagLoc(a)) + '</p>' +
            '<button type="button" class="v380bagLink" data-v380-url="' + esc(a.u) + '" aria-label="' + esc((lang() === 'en' ? a.e : a.n) + ' ' + t('bagOfficial')) + '">' + esc(t('bagOfficial')) + ' ↗</button></div>';
        }
        h += '</div></div>';
        box.innerHTML = h;
        box.querySelector('#v380BagToggle').addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
          var body = el('v380BagBody'), btn = el('v380BagToggle'), bx = el('v380BagFolder');
          var open = !!(body && body.hidden);
          if (body) body.hidden = !open;
          if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
          if (bx && bx.classList) bx.classList.toggle('open', open);
          haptic('tap');
        });
      }
      sc.appendChild(box);
      return true;
    } catch (e) { return false; }
  }
  function ensureKlookCard() {
    try {
      var sc = el('v215ToolScroll'); if (!sc) return false;
      var cur = ''; try { cur = String(window.jb215 && window.jb215.toolCur ? window.jb215.toolCur() : ''); } catch (e0) { }
      if (cur !== 'cheapFlight') return false;
      var box = el('v380KlookCard');
      if (box && box.parentNode === sc) return true;
      if (!box) {
        box = document.createElement('div');
        box.id = 'v380KlookCard'; box.className = 'v215card accent';
        var kurl = klookUrl('항공권');
        box.innerHTML = '<h4>' + esc(t('klookTitle')) + '</h4>' +
          '<p class="v215sub">' + esc(t('klookSub')) + '</p>' +
          '<button type="button" class="v380klookBtn" id="v380KlookBtn" data-v380-klook="' + esc(kurl) + '"><span class="v380klookBadge" aria-hidden="true">K</span><span>' + esc(t('klookBtn')) + ' ↗</span></button>' +
          '<p class="v380klookNote">' + esc(klookNote()) + '</p>';
      }
      sc.appendChild(box);
      return true;
    } catch (e) { return false; }
  }
  function klookNote() {
    var m = { ko: '제휴 링크(AID ' + KLOOK_AID + ') · 예약·결제는 클룩에서 진행돼요', en: 'Partner link (AID ' + KLOOK_AID + ') · booking and payment happen on Klook', ja: '提携リンク（AID ' + KLOOK_AID + '）· 予約・決済は Klook で行われます', zh: '合作链接（AID ' + KLOOK_AID + '）· 预约和付款在 Klook 进行', th: 'ลิงก์พาร์ตเนอร์ (AID ' + KLOOK_AID + ') · การจองและชำระเงินทำใน Klook', vi: 'Liên kết đối tác (AID ' + KLOOK_AID + ') · đặt và thanh toán trên Klook', es: 'Enlace de socio (AID ', ru:'Партнерская ссылка (AID' + KLOOK_AID + ') · la reserva y el pago se hacen en Klook' };
    return m[lang()] || m.en;
  }
  /* 기존 앱 클룩 링크 패턴: https://www.klook.com/ko/search/result/?query=…&aid=… (index.html v294AffLink 와 같은 형식) */
  function klookUrl(q) {
    var query = String(q == null ? '' : q).trim() || '항공권';
    try {
      if (window.jb215 && window.jb215.v294 && typeof window.jb215.v294.affLink === 'function') {
        var u = window.jb215.v294.affLink('klook', query);
        if (u && u.indexOf('klook.com') >= 0 && u.indexOf('aid=' + KLOOK_AID) >= 0) return u;
      }
    } catch (e0) { }
    return KLOOK_SEARCH + encodeURIComponent(query) + '&aid=' + encodeURIComponent(KLOOK_AID);
  }

  /* =====================================================================
     전역 클릭 (캡처) — 결과 닫기 · 도크 3칸 · 공식 링크 · 클룩
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* v383: 도크를 꾹 누르면 편집 창이 열리고, 손을 뗄 때 생기는 click 은 v311 이 무시한다 */
      try { if (Date.now() < (Number(window.__v311DockSuppressUntil) || 0)) return; } catch (eSup) { }
      var b = tg.closest('[data-v269-run]');
      if (b && b.closest && b.closest('#v269QuickRow')) {
        var run = String(b.getAttribute('data-v269-run') || '');
        if (run === 'photoTr' || run === 'translate' || run === 'aiChat' || run === 'lens') {
          try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
          if (run === 'photoTr' || run === 'translate') {
            try { if (window.jb383Fixes && typeof window.jb383Fixes.openPhoto === 'function') { if (window.jb383Fixes.openPhoto()) return; } } catch (ePh) { }
            dockTranslate();
          }
          else if (run === 'aiChat') dockAiChat();
          else dockLens();
          return;
        }
      }
      var lu = tg.closest('[data-v380-url]');
      if (lu) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
        openExt(lu.getAttribute('data-v380-url')); return;
      }
      var kb = tg.closest('[data-v380-klook]');
      if (kb) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { }
        openExt(kb.getAttribute('data-v380-klook') || klookUrl('항공권')); return;
      }
    } catch (e) { }
  }

  /* =====================================================================
     동기화 · 초기화
     ===================================================================== */
  function syncDock() {
    try {
      var row = el('v269QuickRow'); if (!row) return;
      /* 이미 이번 도크(sig)에 아이콘·＋ 슬롯을 다 맞췄으면 350ms 마다 같은 일을 반복하지 않는다 */
      var sig = String(row.getAttribute('data-v311-sig') || '');
      var bee = row.querySelector('[data-v269-run="aiChat"] .v269qico[data-v380-ico="bee"]');
      var tr = row.querySelector('[data-v269-run="photoTr"] .v269qico[data-v380-ico="cam"]');
      var plus = row.querySelector('#v380DockPlus[data-v380-ico="plus"]');
      if (sig && bee && tr && plus && row.getAttribute('data-v380-decorated') === sig) return;
      dockDecorate();
      if (sig) row.setAttribute('data-v380-decorated', sig);
    } catch (e) { }
  }
  function syncAll() {
    try { if (liveOpen()) { ensureResultX(); paintLiveUi(); } } catch (e0) { }
    /* 화면이 바뀌면 도크 새로 그린 것 — decorated 표시 초기화 */
    try { var rr = el('v269QuickRow'); if (rr && rr.getAttribute('data-v380-decorated') && rr.getAttribute('data-v380-decorated') !== rr.getAttribute('data-v311-sig')) rr.removeAttribute('data-v380-decorated'); } catch (e0b) { }
    try { syncDock(); } catch (e1) { }
    try {
      var tw = el('v215Tool');
      if (tw && !tw.hidden) {
        var cur = ''; try { cur = String(window.jb215 && window.jb215.toolCur ? window.jb215.toolCur() : ''); } catch (e2) { }
        if (cur === 'lostbag') ensureBagFolder();
        else if (cur === 'cheapFlight') ensureKlookCard();
      }
    } catch (e3) { }
  }
  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    /* 기존 v294 제휴 헬퍼가 클룩 링크에 aid=150406 을 붙이도록 설정 (직접 저장값이 있으면 그대로) */
    try {
      window.JB_AFF = window.JB_AFF || {};
      if (!window.JB_AFF.klook) window.JB_AFF.klook = KLOOK_AID;
    } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { syncAll(); } catch (e3) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } syncAll(); }, 500); } catch (e4) { }
    try {
      var mo = new MutationObserver(function () { try { if (liveOpen()) { ensureResultX(); paintLiveUi(); } } catch (e5) { } });
      var lv = el('liveFullModal');
      if (lv) mo.observe(lv, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] });
    } catch (e6) { }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb380 = {
        version: VERSION, T: T, t: t,
        closeResult: closeResult, ensureResultX: ensureResultX, paintLiveUi: paintLiveUi, liveHasResult: liveHasResult,
        dock: { translate: dockTranslate, aiChat: dockAiChat, lens: dockLens, decorate: dockDecorate },
        bag: { airports: BAG_AIRPORTS, ensure: ensureBagFolder },
        klook: { aid: KLOOK_AID, url: klookUrl, ensure: ensureKlookCard }
      };
    }
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eW) { }
})();
