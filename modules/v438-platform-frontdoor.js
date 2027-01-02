/* =====================================================================
   v438 June bee (1.0.238 / 438) — 4대 오너 플랫폼 앞문 완성
   ---------------------------------------------------------------------
   · ① 2. 섹션·품목 상단 — 업종별 전용 바로가기 바 (클릭 시 해당 전용 패널 바로 열기)
        · massage : [룸·코스 설정]  → 간편 POS 코스 관리(jb417Ux.pos.setCat('__menu'))
        · food    : [테이블 맵] · [주방 보드] · [테이블 QR]  → jb428Rest.open(hall|kitchen|qr)
        · hotel   : [객실 보드] · [주간 달력] · [체크인 QR]  → jb429Hotel.open(rooms|cal|qr)
        · tour    : [회차·정원] · [픽업 배차] · [바우처 QR]  → jb430Tour.open(board|pickup|qr)
   · ② 2. 섹션·품목 플레이스홀더·라벨·빈 화면·추천 예시 업종별 완전 전환
        · food  : 새 섹션 이름 (예: 메인 메뉴) · 시그니처 팟타이 · 예: 팟타이 · 조리·대기(분, 선택)
        · hotel : 새 섹션 이름 (예: 디럭스 객실) · 오션뷰 · 조식 포함 · 예: 디럭스 트윈
        · tour  : 새 섹션 이름 (예: 데이 투어) · 호텔 픽업 · 가이드 포함 · 예: 산호섬 투어
        · massage: 기존 마사지 예시 유지(v426 룸·코스 용어 치환과 동일 결과)
        · [추천 섹션 1탭 채우기]도 업종별 예시(메인 메뉴·디럭스 객실·데이 투어 등)로 채운다
   · ③ 오른쪽 잘림 수정 — [+ 섹션 추가] · [이 섹션 삭제] · 사진 카운트 0/10 ·
        flex/grid min-width:0 · flex-shrink:0 · white-space:nowrap · box-sizing:border-box
   · ④ 제휴 할인권 정리 — 옛 단일 [할인율 (%)] 드롭다운 행 숨김(저장값·동기화 호환 유지)
        · 등급별 할인 줄(일반/PRO/프리미엄)은 태블릿 가로에서도 라벨 옆에 % 입력칸 밀착
   · 새 가게 4대 플랫폼 우선 선택 카드 CSS(.v438PickGrid/.v438PickCard)
   · ES5 · index.html 무증가 — v347-gems v438-loader 가 맨 뒤에서 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || window.jb438Front) return;
  var VERSION = 438;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (window.jb397Toast && typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (window.jb381 && jb381.util && typeof jb381.util.toast === 'function') { jb381.util.toast(m); return; } } catch (e2) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e3) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e4) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function OForm() { try { var o = OState(); return (o && o.form) || null; } catch (e) { return null; } }
  function rid(p) { return p + Math.random().toString(36).slice(2, 8); }
  function objCopy(o) { return JSON.parse(JSON.stringify(o)); }

  /* =====================================================================
     업종별 설정 — 바로가기 · 예시 문구 · 추천 섹션
     ===================================================================== */
  var SHORTS = {
    massage: [['course', '룸·코스 설정']],
    food: [['hall', '테이블 맵'], ['kitchen', '주방 보드'], ['qr', '테이블 QR']],
    hotel: [['rooms', '객실 보드'], ['cal', '주간 달력'], ['qr', '체크인 QR']],
    tour: [['board', '회차·정원'], ['pickup', '픽업 배차'], ['qr', '바우처 QR']]
  };
  var CFG = {
    massage: {
      newSec: '새 섹션 이름 (예: 마사지)',
      secDesc: '예: 타이 전통 마사지 · 아로마 오일 선택 가능',
      item: '예: 타이 마사지 60분',
      dur: '소요 시간(분)',
      empty: '아직 섹션이 없어요 — 아래 [추천 섹션 1탭 채우기]로 마사지 · 스파 · 네일 예시를 채운 뒤 고쳐도 돼요',
      rec: '추천 섹션 1탭 채우기 (마사지 · 스파 · 네일)'
    },
    food: {
      newSec: '새 섹션 이름 (예: 메인 메뉴)',
      secDesc: '예: 시그니처 팟타이 · 맵기 선택 가능',
      item: '예: 팟타이',
      dur: '조리·대기(분, 선택)',
      empty: '아직 섹션이 없어요 — 아래 [추천 섹션 1탭 채우기]로 메인 메뉴 · 사이드 · 음료·디저트 예시를 채운 뒤 고쳐도 돼요',
      rec: '추천 섹션 1탭 채우기 (메인 메뉴 · 사이드 · 음료·디저트)'
    },
    hotel: {
      newSec: '새 섹션 이름 (예: 디럭스 객실)',
      secDesc: '예: 오션뷰 · 조식 포함',
      item: '예: 디럭스 트윈',
      dur: '소요 시간(분)',
      empty: '아직 섹션이 없어요 — 아래 [추천 섹션 1탭 채우기]로 디럭스 · 스위트 · 조식·옵션 예시를 채운 뒤 고쳐도 돼요',
      rec: '추천 섹션 1탭 채우기 (디럭스 · 스위트 · 조식·옵션)'
    },
    tour: {
      newSec: '새 섹션 이름 (예: 데이 투어)',
      secDesc: '예: 호텔 픽업 · 가이드 포함',
      item: '예: 산호섬 투어',
      dur: '소요 시간(분)',
      empty: '아직 섹션이 없어요 — 아래 [추천 섹션 1탭 채우기]로 데이 투어 · 액티비티 · 픽업 예시를 채운 뒤 고쳐도 돼요',
      rec: '추천 섹션 1탭 채우기 (데이 투어 · 액티비티 · 픽업)'
    }
  };
  var REC = {
    food: [
      { name: '메인 메뉴', items: [
        { name: '팟타이', durationMin: 15, price: 180, currency: 'THB', description: '시그니처 팟타이 · 맵기 선택 가능' },
        { name: '팟씨유', durationMin: 10, price: 150, currency: 'THB', description: '' },
        { name: '그린 커리', durationMin: 15, price: 200, currency: 'THB', description: '' }
      ] },
      { name: '사이드', items: [
        { name: '스프링롤', durationMin: 10, price: 120, currency: 'THB', description: '' },
        { name: '새우 케이크', durationMin: 10, price: 160, currency: 'THB', description: '' }
      ] },
      { name: '음료·디저트', items: [
        { name: '아이스 타이티', durationMin: 5, price: 60, currency: 'THB', description: '' },
        { name: '망고 스티키 라이스', durationMin: 10, price: 120, currency: 'THB', description: '' }
      ] }
    ],
    hotel: [
      { name: '디럭스', items: [
        { name: '디럭스 트윈', durationMin: 0, price: 1200, currency: 'THB', description: '오션뷰 · 조식 포함' },
        { name: '디럭스 더블', durationMin: 0, price: 1150, currency: 'THB', description: '오션뷰 · 조식 포함' }
      ] },
      { name: '스위트', items: [
        { name: '풀빌라 스위트', durationMin: 0, price: 2500, currency: 'THB', description: '프라이빗 풀 · 조식 포함' }
      ] },
      { name: '조식·옵션', items: [
        { name: '조식 뷔페', durationMin: 0, price: 250, currency: 'THB', description: '' },
        { name: '레이트 체크아웃', durationMin: 0, price: 300, currency: 'THB', description: '' }
      ] }
    ],
    tour: [
      { name: '데이 투어', items: [
        { name: '산호섬 투어', durationMin: 480, price: 1500, currency: 'THB', description: '호텔 픽업 · 가이드 포함' },
        { name: '시티 투어', durationMin: 240, price: 800, currency: 'THB', description: '호텔 픽업 · 가이드 포함' }
      ] },
      { name: '액티비티', items: [
        { name: '스노클링 체험', durationMin: 180, price: 900, currency: 'THB', description: '장비 대여 포함' }
      ] },
      { name: '픽업', items: [
        { name: '공항 픽업 차량', durationMin: 60, price: 700, currency: 'THB', description: '호텔 픽업 · 기사 포함' }
      ] }
    ]
  };
  /* POS 직접 입력(품목 이름) 플레이스홀더 — 업종별 자동 교체 */
  var POS_PH = {
    massage: '품목 이름 (예: 추가 마사지)',
    food: '품목 이름 (예: 음료 추가)',
    hotel: '품목 이름 (예: 레이트 체크아웃)',
    tour: '품목 이름 (예: 픽업 추가)'
  };

  function mapPlat438(raw) {
    try { var x = window.jb432Polish; if (x && x.owner && typeof x.owner.platformOf === 'function') return x.owner.platformOf(raw); } catch (e1) { }
    var s = String(raw || '').toLowerCase();
    if (/food|restaurant|cafe|식당|카페/.test(s)) return 'food';
    if (/hotel|resort|호텔|숙박/.test(s)) return 'hotel';
    if (/tour|activity|ticket|투어|액티비티/.test(s)) return 'tour';
    return 'massage';
  }
  function platform438() {
    var raw = '';
    try { var f0 = OForm() || {}; if (f0.category) raw = String(f0.category); } catch (eF) { }
    if (!raw) { try { var sel = el('v381OBCategory'); if (sel && sel.value) raw = String(sel.value); } catch (e0) { } }
    if (!raw) raw = 'massage';
    return mapPlat438(raw);
  }
  /* 간편 POS 는 단일 현재 가게(shopId) 기준 — 제목·메뉴·카테고리·컨트롤이 모두 같은 shopId 데이터만 본다 */
  function platformPos438() {
    var raw = '';
    var sh = currentShopObj438();
    try { if (sh && sh.category) raw = String(sh.category); } catch (e0) { }
    if (!raw) { try { var id = currentShopId438(); var x = window.jb420Ux; if (id && x && x.cat && x.cat.get) { var g = x.cat.get(id); raw = String((g && g.cat) || ''); } } catch (e1) { } }
    if (!raw) { try { var w = window.jb389OwnerWin; var st = w && w.state ? w.state() : null; var s2 = st && st.shop; if (s2 && s2.category) raw = String(s2.category); } catch (e1b) { } }
    if (!raw) { try { var f = OForm() || {}; if (f.category) raw = String(f.category); } catch (e2) { } }
    return mapPlat438(raw);
  }
  /* v426 마사지 용어 치환과 같은 결과를 계산해 두어, 매 틱 서로 덮어쓰며 깜빡이지 않게 한다 */
  function trans426(s) {
    try {
      var m = window.jb426Massage;
      if (m && m.terms && typeof m.terms.replace === 'function' && typeof m.terms.pairs === 'function') {
        var out = m.terms.replace(String(s), m.terms.pairs());
        if (out) return out;
      }
    } catch (e) { }
    return String(s);
  }
  function want(plat, s) { return plat === 'massage' ? trans426(s) : String(s); }

  /* =====================================================================
     v438 P0 — 지점 고정 순서 · 단일 현재 가게(shopId) 기준
     · 서버 /owner/shops 가 updatedAt 최신순으로 순서를 바꿔 돌려줘도
       createdAt 오름차순 + 첫 등장 순서(jb438_shop_order_v1)로 항상 같은 번호를 유지한다.
     · POS · 예약 현황 · 플랫폼 패널 · 테마가 모두 같은 shopId 하나만 바라본다.
     ===================================================================== */
  var LS_ORDER = 'jb438_shop_order_v1';
  function sKey438(s) { return s ? String(s.shopId || s._draftId || '') : ''; }
  function orderIds438() {
    try { var a = JSON.parse(localStorage.getItem(LS_ORDER) || '[]'); return (Object.prototype.toString.call(a) === '[object Array]') ? a.map(String) : []; } catch (e) { return []; }
  }
  function saveOrderIds438(a) { try { localStorage.setItem(LS_ORDER, JSON.stringify(a || [])); } catch (e) { } }
  function registerShopIds438(list) {
    var ids = orderIds438(); var ch = false;
    if (list && list.length) {
      for (var i = 0; i < list.length; i++) {
        var k = sKey438(list[i]); if (k && ids.indexOf(k) < 0) { ids.push(k); ch = true; }
      }
    }
    if (ch) saveOrderIds438(ids);
    return ids;
  }
  function registerDraft438(id) {
    id = String(id || ''); if (!id) return;
    var ids = orderIds438(); if (ids.indexOf(id) < 0) { ids.push(id); saveOrderIds438(ids); }
  }
  function replaceShopId438(oldId, newId) {
    oldId = String(oldId || ''); newId = String(newId || ''); if (!oldId || !newId) return;
    var ids = orderIds438(); var ix = ids.indexOf(oldId);
    if (ix >= 0) ids[ix] = newId; else if (ids.indexOf(newId) < 0) ids.push(newId);
    saveOrderIds438(ids);
    /* 첫 저장으로 초안 id → 실제 shopId 가 되면 shopId 키 저장소도 그 자리에서 옮긴다(카테고리·세부업종·색·테이블 등) */
    var KEYS = ['jb420_shopcat_v1', 'jb436_subcat_v1', 'jb423_shop_mgmt_v1', 'jb427_shop_labels_v1', 'jb427_shop_base_v1', 'jb427_shop_ctrl_v1', 'jb426_course_meta_v1', 'jb428_rest_v1', 'jb429_hotel_v1', 'jb430_tour_v1'];
    for (var k = 0; k < KEYS.length; k++) {
      try {
        var raw = localStorage.getItem(KEYS[k]); if (!raw) continue;
        var obj = JSON.parse(raw); if (!obj || typeof obj !== 'object') continue;
        if (Object.prototype.hasOwnProperty.call(obj, oldId) && !Object.prototype.hasOwnProperty.call(obj, newId)) {
          obj[newId] = obj[oldId]; delete obj[oldId];
          localStorage.setItem(KEYS[k], JSON.stringify(obj));
        }
      } catch (e0) { }
    }
    try {
      var lk = 'jb385_shop_local_v1:' + oldId; var lv = localStorage.getItem(lk);
      if (lv && !localStorage.getItem('jb385_shop_local_v1:' + newId)) { localStorage.setItem('jb385_shop_local_v1:' + newId, lv); try { localStorage.removeItem(lk); } catch (eR) { } }
    } catch (e1) { }
  }
  function sortShops438(list) {
    if (Object.prototype.toString.call(list) !== '[object Array]') return list;
    var ids = registerShopIds438(list);
    var arr = list.map(function (s, i) { return { s: s, i: i, k: sKey438(s), c: Number(s && s.createdAt) || 0 }; });
    arr.sort(function (a, b) {
      if (a.c && b.c && a.c !== b.c) return a.c - b.c;
      var ia = ids.indexOf(a.k), ib = ids.indexOf(b.k);
      if (ia < 0) ia = 1000000 + a.i; if (ib < 0) ib = 1000000 + b.i;
      if (ia !== ib) return ia - ib;
      return a.k < b.k ? -1 : (a.k > b.k ? 1 : 0);
    });
    return arr.map(function (x) { return x.s; });
  }
  function findShop438(id) {
    id = String(id || ''); if (!id) return null;
    try { var o = OState(); var arr = (o && o.shops) || []; for (var i = 0; i < arr.length; i++) if (sKey438(arr[i]) === id) return arr[i]; } catch (e0) { }
    try { var w = window.jb389OwnerWin; var st = w && w.state ? w.state() : null; var a2 = (st && st.shops) || []; for (var j = 0; j < a2.length; j++) if (sKey438(a2[j]) === id) return a2[j]; if (st && st.shop && sKey438(st.shop) === id) return st.shop; } catch (e1) { }
    try { var o2 = OState(); if (o2 && o2.shop && sKey438(o2.shop) === id) return o2.shop; if (o2 && o2.form && sKey438(o2.form) === id) return o2.form; } catch (e2) { }
    return null;
  }
  /* 단일 현재 가게 id — 오너 모달이 열려 있으면 편집 중인 가게, 아니면 예약 현황에서 선택된 지점(shopFilter|shopId) */
  function currentShopId438() {
    try {
      var om = el('v381OwnerModal'); var o = OState();
      if (om && !om.hidden && o) {
        if (o.form && o.form.shopId) return String(o.form.shopId);
        if (o.form && o.form._draftId) return String(o.form._draftId);
        if (o.shop && (o.shop.shopId || o.shop._draftId)) return String(o.shop.shopId || o.shop._draftId);
      }
      /* 미저장 초안(새 가게 · [새로 쓰기] 직후)은 모달이 잠시 닿겨도 그 초안이 현재 가게다 */
      if (o && o.form && o.form._v438New === true && (o.form.shopId || o.form._draftId)) return String(o.form.shopId || o.form._draftId);
      var w = window.jb389OwnerWin; var st = w && w.state ? w.state() : null;
      if (st) { var f = String(st.shopFilter || ''); if (f) return f; if (st.shopId) return String(st.shopId); }
      if (o) {
        if (o.shop && (o.shop.shopId || o.shop._draftId)) return String(o.shop.shopId || o.shop._draftId);
        if (o.form && (o.form.shopId || o.form._draftId)) return String(o.form.shopId || o.form._draftId);
        var a = o.shops || []; if (a.length && sKey438(a[0])) return sKey438(a[0]);
      }
      if (st && st.shop && (st.shop.shopId || st.shop._draftId)) return String(st.shop.shopId || st.shop._draftId);
    } catch (e) { }
    return '';
  }
  function currentShopObj438() {
    var id = currentShopId438();
    if (id) { var s = findShop438(id); if (s) return s; }
    try { var o = OState(); if (o && o.shop) return o.shop; } catch (e0) { }
    return null;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* 새 가게 4대 플랫폼 우선 선택 카드 */
    s += '.v438PickGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0 10px}' +
         '.v438PickCard{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:4px;min-width:0;min-height:92px;padding:12px 12px;border-radius:14px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:#111318;font-family:inherit;text-align:left;cursor:pointer;box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
         '.v438PickCard b{font-size:15px;font-weight:900;line-height:1.2}' +
         '.v438PickCard small{font-size:11.5px;font-weight:800;color:#6B7280;line-height:1.3;word-break:keep-all}' +
         '.v438PickCard:active,.v438PickCard.on{border-color:var(--v427Theme,#2563EB);background:#F4F8FF}' +
         'html[data-theme="dark"] .v438PickCard{background:#1C2028;color:#F2F4F8;border-color:#3B4354}' +
         'html[data-theme="dark"] .v438PickCard small{color:#AAB3C2}' +
         'html[data-theme="dark"] .v438PickCard:active,html[data-theme="dark"] .v438PickCard.on{background:#172033;border-color:var(--v427Theme,#2563EB)}' +
         '#v393AddShopModal .v381Sub{margin:2px 0 6px}';
    /* 2. 섹션·품목 상단 업종별 바로가기 바 */
    s += '#v438ShortBar{display:grid;grid-template-columns:repeat(1,minmax(0,1fr));gap:6px;margin:2px 0 10px}' +
         '#v438ShortBar.v438N3{grid-template-columns:repeat(3,minmax(0,1fr))}' +
         '#v438ShortBar .v438ShortBtn{min-width:0;min-height:42px;padding:0 6px;border-radius:12px;border:1.5px solid var(--v427Theme,#2563EB);background:#F4F8FF;color:var(--v427Theme,#2563EB);font-family:inherit;font-size:12.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer;box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
         '#v438ShortBar .v438ShortBtn:active{background:var(--v427Theme,#2563EB);color:var(--v427Ink,#FFFFFF)}' +
         'html[data-theme="dark"] #v438ShortBar .v438ShortBtn{background:#172033}' +
         'html[data-theme="dark"] #v438ShortBar .v438ShortBtn:active{background:var(--v427Theme,#2563EB)}';
    /* 오른쪽 잘림 방지 — [+ 섹션 추가] · [이 섹션 삭제] · 사진 카운트 0/10 */
    s += '#v381OwnerBody{min-width:0;max-width:100%;box-sizing:border-box}' +
         '#v381OwnerBody *{box-sizing:border-box}' +
         '#v381OwnerBody .v381AddRow{display:flex !important;gap:6px !important;min-width:0 !important;max-width:100% !important;flex-wrap:nowrap !important;align-items:center}' +
         '#v381OwnerBody .v381AddRow .v381Input{flex:1 1 auto !important;min-width:0 !important;width:auto !important}' +
         '#v381OwnerBody #v381SecAddBtn{flex:0 0 auto !important;min-width:0 !important;padding:0 10px !important;white-space:nowrap !important}' +
         '#v381OwnerBody .v381SecEditor{min-width:0 !important;max-width:100% !important}' +
         '#v381OwnerBody .v381SecEditor > *{min-width:0 !important;max-width:100% !important}' +
         '#v381OwnerBody .v381SecEditor > .v381BtnXs[data-v381-act="ownerSecDel"]{flex:0 0 auto !important;align-self:flex-end !important;min-width:0 !important;max-width:100% !important;white-space:nowrap !important}' +
         '#v381OwnerBody .v381Row2{min-width:0 !important;max-width:100% !important}' +
         '#v381OwnerBody .v381Row2 > *{min-width:0 !important}' +
         '#v381OwnerBody .v381ItemCard,#v381OwnerBody .v381ItemGrid3,#v381OwnerBody #v398SecExtra{min-width:0 !important;max-width:100% !important}' +
         '#v381OwnerBody .v398SecPhotosHead{display:flex !important;align-items:center !important;justify-content:space-between !important;gap:8px !important;min-width:0 !important;max-width:100% !important;flex-wrap:nowrap !important}' +
         '#v381OwnerBody .v398SecPhotosHead b{flex:1 1 auto !important;min-width:0 !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important}' +
         '#v381OwnerBody #v398SecPhotoCnt{flex:0 0 auto !important;white-space:nowrap !important;min-width:0 !important}' +
         '#v381OwnerBody .v398SecPhotoBtns{display:flex !important;gap:6px !important;min-width:0 !important;max-width:100% !important}' +
         '#v381OwnerBody .v398SecPhotoBtns .v398SecPhotoBtn{flex:1 1 0 !important;min-width:0 !important;padding:0 6px !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important}' +
         '#v381OwnerBody #v381SecChips{min-width:0 !important;max-width:100% !important}';
    /* 제휴 할인권 — 옛 단일 할인율(%) 드롭다운 숨김(값·동기화 유지) + 등급별 줄 밀착 정렬 */
    s += '#v394PromoFld .v394PctRow{display:none !important}' +
         '#v381OwnerModal .v420TierRow{display:flex !important;align-items:center !important;justify-content:flex-start !important;gap:12px !important;min-width:0 !important;max-width:100% !important;flex-wrap:nowrap !important}' +
         '#v381OwnerModal .v420TierRow > label{flex:0 1 auto !important;width:auto !important;min-width:0 !important;justify-content:flex-start !important;gap:6px !important;margin:0 !important}' +
         '#v381OwnerModal .v420TierRow > label > span{white-space:nowrap !important}' +
         '#v381OwnerModal .v420TierRow > input[type="number"]{flex:0 0 58px !important;width:58px !important;min-width:0 !important}' +
         '#v381OwnerModal .v420TierRow > span{flex:0 0 auto !important}' +
         'html[data-theme="dark"] #v394PromoFld .v394PctRow{display:none !important}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v438Style')) return;
      var st = document.createElement('style'); st.id = 'v438Style'; st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     업종 전용 패널 열기
     ===================================================================== */
  function closeOwner438() {
    try { var om = el('v381OwnerModal'); if (om) om.hidden = true; } catch (e0) { }
    try { var st = OState(); if (st && st.step === 'preview') st.step = 'home'; } catch (e1) { }
    try { setTimeout(function () { try { if (window.jb395Chrome && typeof window.jb395Chrome.sync === 'function') window.jb395Chrome.sync(); } catch (e2) { } }, 0); } catch (e3) { }
  }
  function openPanel438(plat, key) {
    try {
      if (plat === 'massage') {
        var u = window.jb417Ux; var okM = false;
        if (u) {
          if (typeof u.posShow === 'function') okM = u.posShow(true) !== false;
          if (u.pos && typeof u.pos.setTab === 'function') { try { u.pos.setTab('pay'); } catch (e0) { } }
          if (u.pos && typeof u.pos.setCat === 'function') u.pos.setCat('__menu');
        }
        closeOwner438();
        return okM;
      }
      /* v438 P0: 플랫폼 판별(isRest/isHotel/isTour)이 오너 모달을 보는 동안 끝나도록 먼저 연 뒤 모달을 닫는다 */
      if (plat === 'food' && window.jb428Rest && typeof jb428Rest.open === 'function') { var ok1 = !!jb428Rest.open(key || 'hall'); closeOwner438(); return ok1; }
      if (plat === 'hotel' && window.jb429Hotel && typeof jb429Hotel.open === 'function') { var ok2 = !!jb429Hotel.open(key || 'rooms'); closeOwner438(); return ok2; }
      if (plat === 'tour' && window.jb430Tour && typeof jb430Tour.open === 'function') { var ok3 = !!jb430Tour.open(key || 'board'); closeOwner438(); return ok3; }
    } catch (e) { }
    return false;
  }

  /* =====================================================================
     2. 섹션·품목 — 바로가기 바 · 예시 문구 · 빈 화면 · 추천 예시
     ===================================================================== */
  function buildBar438(plat) {
    var arr = SHORTS[plat] || SHORTS.massage;
    var d = document.createElement('div');
    d.id = 'v438ShortBar';
    d.className = 'v438ShortBar' + (arr.length === 1 ? ' v438N1' : ' v438N3');
    d.setAttribute('data-plat', plat);
    d.setAttribute('role', 'group');
    d.setAttribute('aria-label', '업종 전용 바로가기');
    var h = '';
    for (var i = 0; i < arr.length; i++) h += '<button type="button" class="v438ShortBtn" data-v438-short="' + arr[i][0] + '">' + esc(arr[i][1]) + '</button>';
    d.innerHTML = h;
    d.setAttribute('data-v438-bar', '1');
    return d;
  }
  function setText(e, t) { if (e && e.textContent !== t) e.textContent = t; }
  function setPh(e, t) { if (e && e.getAttribute('placeholder') !== t) { try { e.setAttribute('placeholder', t); } catch (e0) { } } }
  function decorateSections438() {
    var modal = el('v381OwnerModal'); if (!modal || modal.hidden) return;
    var body = el('v381OwnerBody'); if (!body) return;
    if (String(body.getAttribute('data-tab') || '') !== 'sections') return;
    if (String(body.className || '').indexOf('Locked') >= 0) return;
    if (el('v397LockBanner') && el('v397LockBanner').parentNode === body) return;
    var plat = platform438();
    var cfg = CFG[plat] || CFG.massage;
    /* 바로가기 바 (맨 위) */
    var bar = el('v438ShortBar');
    if (!bar || String(bar.getAttribute('data-plat') || '') !== plat) {
      var nb = buildBar438(plat);
      if (bar && bar.parentNode) bar.parentNode.removeChild(bar);
      try { body.insertBefore(nb, body.firstChild); } catch (e0) { }
    } else if (body.firstElementChild !== bar) {
      try { body.insertBefore(bar, body.firstChild); } catch (e1) { }
    }
    /* 예시 문구 */
    setPh(el('v381NewSecName'), want(plat, cfg.newSec));
    setPh(el('v398SecDesc'), want(plat, cfg.secDesc));
    var names = qsa('#v381OwnerBody .v381ItemName');
    for (var i = 0; i < names.length; i++) setPh(names[i], want(plat, cfg.item));
    var durs = qsa('#v381OwnerBody .v381ItemDur');
    var durTxt = want(plat, cfg.dur);
    for (var d = 0; d < durs.length; d++) {
      var lb = durs[d].closest ? durs[d].closest('label') : null;
      var sp = lb ? lb.querySelector('span') : null;
      if (sp) setText(sp, durTxt);
      try { if (durs[d].getAttribute('aria-label') !== durTxt) durs[d].setAttribute('aria-label', durTxt); } catch (e2) { }
    }
    /* 빈 화면 안내 + [추천 섹션 1탭 채우기] 문구 */
    var hasSec = !!qs('#v381OwnerBody .v381SecEditor');
    var recBtn = el('v381RecFillBtn');
    if (!hasSec) {
      var empties = qsa('#v381OwnerBody .v381Empty');
      for (var e = 0; e < empties.length; e++) {
        var tx = String(empties[e].textContent || '');
        if (tx.indexOf('아직 섹션') === 0 || tx.indexOf('아직 룸') === 0 || tx.indexOf('추천 섹션') >= 0 || tx.indexOf('추천 룸') >= 0) setText(empties[e], want(plat, cfg.empty));
      }
      if (recBtn) setText(recBtn, want(plat, cfg.rec));
    } else if (recBtn) {
      /* 섹션이 이미 있을 때의 하단 버튼도 업종별 문구로 (마사지는 기존 문구 유지) */
      setText(recBtn, plat === 'massage' ? trans426('추천 섹션 1탭 채우기') : '추천 섹션 1탭 채우기 (' + (plat === 'food' ? '메인 메뉴 · 사이드 · 음료·디저트' : (plat === 'hotel' ? '디럭스 · 스위트 · 조식·옵션' : '데이 투어 · 액티비티 · 픽업')) + ')');
    }
  }
  function recLabel438(plat) {
    if (plat === 'massage') return trans426('추천 섹션 1탭 채우기 (마사지 · 스파 · 네일)');
    if (plat === 'food') return '추천 섹션 1탭 채우기 (메인 메뉴 · 사이드 · 음료·디저트)';
    if (plat === 'hotel') return '추천 섹션 1탭 채우기 (디럭스 · 스위트 · 조식·옵션)';
    return '추천 섹션 1탭 채우기 (데이 투어 · 액티비티 · 픽업)';
  }
  /* 간편 POS 직접 입력 품목 이름 플레이스홀더 — 업종별 자동 교체 */
  function decoratePos438() {
    var inp = el('v419ManualName'); if (!inp) return;
    var pos = el('v417Pos'); if (pos && pos.hidden) return;
    var plat = platformPos438();
    var wantPh = POS_PH[plat] || POS_PH.massage;
    if (plat === 'massage') wantPh = trans426(wantPh);
    if (inp.getAttribute('placeholder') !== wantPh) { try { inp.setAttribute('placeholder', wantPh); } catch (e0) { } }
  }
  function recFill438(plat) {
    var O = OState(); if (!O || !O.form) return false;
    var set = REC[plat]; if (!set || !set.length) return false;
    var secs = O.form.sections || [];
    var existing = {};
    for (var i = 0; i < secs.length; i++) existing[String(secs[i].name || '').trim()] = 1;
    var added = 0;
    for (var k = 0; k < set.length; k++) {
      if (existing[String(set[k].name || '').trim()]) continue;
      var c = objCopy(set[k]);
      c.id = rid('sec_'); c.enabled = true;
      for (var q = 0; q < c.items.length; q++) {
        c.items[q].id = rid('itm_'); c.items[q].quoteOnly = false;
      }
      secs.push(c); added++;
    }
    O.form.sections = secs;
    if (added && !O.schedSectionId) O.schedSectionId = secs[0].id;
    try { var j = J381(); if (j && j.owner && typeof j.owner.render === 'function') j.owner.render(); } catch (e0) { }
    toast(added ? ('추천 섹션 ' + added + '개를 채웠어요 — 이름·품목·가격을 고친 뒤 [섹션 · 품목 저장]을 눌러 주세요') : '이미 추천 섹션이 다 들어 있어요');
    return true;
  }

  /* =====================================================================
     이벤트 — 바로가기 · 추천 예시
     ===================================================================== */
  function onClick438(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var sb = tg.closest('#v438ShortBar [data-v438-short]');
      if (sb) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
        var bar = sb.closest('#v438ShortBar');
        var plat = bar ? String(bar.getAttribute('data-plat') || 'massage') : platform438();
        openPanel438(plat, String(sb.getAttribute('data-v438-short') || ''));
        return;
      }
      var rf = tg.closest('#v381RecFillBtn');
      if (rf && el('v381OwnerModal') && !el('v381OwnerModal').hidden) {
        var platR = platform438();
        if (platR !== 'massage') {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { }
          if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
          recFill438(platR);
          return;
        }
      }
    } catch (e) { }
  }

  /* =====================================================================
     감시 · 주기
     ===================================================================== */
  var busy = false, MO = null;
  function watchOwner() {
    try {
      if (MO) return;
      var om = el('v381OwnerModal'); if (!om) return;
      MO = new MutationObserver(function () { try { if (!busy) { busy = true; decorateSections438(); busy = false; } } catch (e) { busy = false; } });
      MO.observe(om, { childList: true, subtree: true });
    } catch (e) { }
  }
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    if (busy) return; busy = true;
    try { watchOwner(); decorateSections438(); } catch (e0) { }
    try { decoratePos438(); } catch (e1) { }
    busy = false;
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { window.addEventListener('click', onClick438, true); } catch (e1) { }
    try { window.addEventListener('jb438:probe', function () { tick(); }); } catch (e2) { }
    try { setInterval(tick, 450); } catch (e3) { }
    try { setTimeout(tick, 150); } catch (e4) { }
  }

  /* 단일 현재 가게 기준을 쓰도록 다른 모듈(로드 순서 상 이전 모듈 포함)이 호출하는 공용 함수 */
  window.jb438CurrentShopId = currentShopId438;
  window.jb438CurrentShop = function () { return currentShopObj438(); };
  window.jb438FindShop = findShop438;
  window.jb438SortShops = sortShops438;
  window.jb438RegisterDraft = registerDraft438;
  window.jb438ReplaceShopId = replaceShopId438;
  window.jb438ShopKey = sKey438;

  window.jb438Front = {
    version: VERSION,
    platform: platform438,
    currentShopId: currentShopId438,
    platformPos: platformPos438,
    decorate: decorateSections438,
    decoratePos: decoratePos438,
    openPanel: openPanel438,
    recFill: recFill438,
    shorts: SHORTS,
    cfg: CFG,
    tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
