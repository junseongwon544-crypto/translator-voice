/* =====================================================================
   v418 June bee (1.0.218 / 418) — 편의 기능 · 2차 다이어트 · 긴급 수정
   ---------------------------------------------------------------------
   · ① 간편 POS 영수증 [손님 대화방에 보내기] 1탭 버튼 + 확인창
        — "○○님께 ○○ THB 영수증을 보낼까요?" → 예약 대화방에 영수증 메시지 카드 전송
        — 메시지는 [영수증] 첫 줄 + [[JBRECEIPT]]{json} 마커 (v381 roomMessagesHtml 이 카드로 렌더)
   · ④ 135번 오늘 지나간 시간 슬롯 회색 비활성(요약 모달 .v394SumSlot.past) · '오늘 예약 불가' 안내 + [내일 보기]
        138번 가게 상세 첫 진입 날짜 OFF — 날짜 선택 시 시간·예약 버튼 펼침
   · ⑤ 137번 하단 바 ? → AI 시트 안쪽 ? 버튼(v410 수정) · 접기 손잡이 v → 바 위쪽 탭 손잡이
        143번 태블릿 가로 분할 BeeChat 오너 화면 중복 큰 버튼(내 가게 관리·예약 현황) 숨김
   · 긴급 ① BeeChat 토스트(#ch3Toast)가 분할 창(100062)·도크(100068) 뒤에 가려 안 보이던 문제
        → z-index 100140 으로 항상 맨 위 (Google 로그인 안내 토스트가 보이게)
   · 긴급 ② HoneyWay 모바일 X 닫기 버튼을 헤더 줄 오른쪽 끝으로 합침 · 본문 가로 100%
   · index.html 무증가 — v347-gems v418-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb418Ux) return;
  var VERSION = 418;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function toast(m) {
    try { if (window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function CH3S() { try { return (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) ? JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* 긴급 ①: BeeChat 토스트 — 분할 창(100062)·도크(100068)·오버레이(100069) 위, 항상 맨 위 */
    s += '#ch3Toast{z-index:100140 !important}';
    /* ④ 135번: 지나간 시간 슬롯 회색 비활성 */
    s += '.v394SumSlot.past{border-style:dashed !important;background:rgba(128,128,128,.14) !important;color:#8A93A3 !important;opacity:.62 !important}' +
         'html[data-theme="dark"] .v394SumSlot.past{background:rgba(148,163,184,.12) !important;color:#94A3B8 !important}' +
         '.v418TodayNone{margin:8px 0 6px;padding:10px 12px;border-radius:12px;border:1.5px solid #F59E0B;background:#FFF7D6;color:#7C4A03;display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12.5px;font-weight:800}' +
         'html[data-theme="dark"] .v418TodayNone{background:#3A2A12;border-color:#92610C;color:#FDE68A}' +
         '.v418TodayNone b{font-size:13px;font-weight:900}' +
         '.v418TodayNone span{flex:1 1 auto;min-width:120px;font-weight:700}' +
         '.v418TodayNone .v381BtnSm{flex:none;min-height:34px}' +
         '.v418PickHint{margin:6px 0 8px;padding:9px 11px;border-radius:11px;border:1.5px dashed #C9A300;background:#FFFBEA;color:#7A6A45;font-size:12px;font-weight:800}' +
         'html[data-theme="dark"] .v418PickHint{background:#2A2212;border-color:#92610C;color:#FDE68A}' +
         '.v386DateChip.v418ChipOff{opacity:.55;text-decoration:line-through}' +
         '.v386OptCard em.v418NeedDate{color:#A16207;font-weight:800}' +
         'html[data-theme="dark"] .v386OptCard em.v418NeedDate{color:#FDE68A}';
    /* v418 ② 일정 탭 버튼 */
    s += '.v418SchedActs{margin-top:8px}' +
         '.v418SchedActs .v381BtnSm{min-height:38px;font-weight:800}';
    /* ① 영수증 [손님 대화방에 보내기] 버튼 + 확인창 */
    s += '#v418RcSend{display:block;width:100%;min-height:46px;margin-top:10px;border-radius:13px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
         '#v418RcSend:disabled{opacity:.5;cursor:default;background:rgba(128,128,128,.18);border-color:rgba(128,128,128,.4);color:#6B7280}' +
         '.v418RcSendNote{margin-top:6px;text-align:center;font-size:11.5px;font-weight:700;color:#6B7280}' +
         '#v418Confirm{position:fixed;inset:0;z-index:100160;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(15,23,42,.45)}' +
         '#v418Confirm[hidden]{display:none !important}' +
         '.v418CfmCard{width:min(360px,100%);border-radius:18px;background:#FFFDF5;color:#1F2937;border:1.5px solid #E3CF92;box-shadow:0 18px 48px rgba(15,23,42,.35);padding:16px 16px 12px;font-family:inherit}' +
         'html[data-theme="dark"] .v418CfmCard{background:#1C2028;color:#F2F4F8;border-color:#92610C}' +
         '.v418CfmCard b{display:block;font-size:15px;font-weight:900;line-height:1.35;margin-bottom:6px;word-break:keep-all}' +
         '.v418CfmCard small{display:block;font-size:12px;font-weight:700;color:#6B7280;line-height:1.45;margin-bottom:12px}' +
         'html[data-theme="dark"] .v418CfmCard small{color:#AAB3C2}' +
         '.v418CfmBtns{display:flex;gap:8px}' +
         '.v418CfmBtns button{flex:1 1 0;min-height:44px;border-radius:12px;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
         '#v418CfmNo{border:1.5px solid rgba(128,128,128,.45);background:transparent;color:inherit}' +
         '#v418CfmYes{border:1.5px solid #B45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00}';
    /* ① 채팅방 영수증 카드 */
    s += '.v418RcMsg{display:flex;justify-content:center;margin:8px 0}' +
         '.v418RcCard{width:100%;max-width:300px;border-radius:14px;border:1.5px solid #C9A300;background:#FFFBEA;color:#2B2110;padding:10px 12px;font-size:12.5px;box-sizing:border-box;box-shadow:0 2px 8px rgba(15,23,42,.08)}' +
         'html[data-theme="dark"] .v418RcCard{background:#2A2212;border-color:#92610C;color:#FDE68A}' +
         '.v418RcHead{display:flex;align-items:baseline;gap:6px;margin-bottom:4px}' +
         '.v418RcHead b{font-size:13.5px;font-weight:900}' +
         '.v418RcHead span{font-size:11px;font-weight:700;opacity:.75;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         '.v418RcMeta{font-size:11.5px;font-weight:700;opacity:.8;margin-bottom:6px}' +
         '.v418RcRow{display:flex;justify-content:space-between;gap:8px;padding:3px 0;font-weight:700}' +
         '.v418RcRow span{opacity:.8}' +
         '.v418RcRow b{font-weight:900;text-align:right}' +
         '.v418RcDisc b{color:#B91C1C}' +
         'html[data-theme="dark"] .v418RcDisc b{color:#FCA5A5}' +
         '.v418RcTotal{margin-top:5px;padding-top:6px;border-top:1.5px dashed #C9A300;font-size:14px}' +
         '.v418RcTotal b{font-size:15px}';
    /* ⑤ 137번 접기 손잡이 v → 하단 바 위쪽 탭 손잡이 */
    s += '#v402Dock{overflow:visible !important}' +
         '#v408DockToggle{position:absolute !important;left:50% !important;top:-20px !important;transform:translateX(-50%) !important;width:56px !important;min-width:56px !important;height:20px !important;min-height:0 !important;align-self:auto !important;padding:0 !important;display:flex !important;align-items:center;justify-content:center;border-radius:10px 10px 0 0 !important;border:1.5px solid #E3CF92 !important;border-bottom:0 !important;background:#FFFDF5 !important;color:#7A6A45 !important;font-size:10px !important;line-height:1 !important;box-shadow:0 -3px 8px rgba(15,23,42,.10) !important;z-index:2 !important}' +
         'html[data-theme="dark"] #v408DockToggle{background:#1C2028 !important;border-color:#92610C !important;color:#FDE68A !important}' +
         'html.v408DockMin #v402Dock{overflow:visible !important}' +
         'html.v408DockMin #v408DockToggle{position:absolute !important;left:50% !important;top:-20px !important;width:56px !important;height:20px !important;border:1.5px solid #E3CF92 !important;border-bottom:0 !important;border-radius:10px 10px 0 0 !important;background:#FFFDF5 !important}';
    /* AI 시트 안쪽 ? 버튼 */
    s += '#v418AiHelp{width:34px;min-width:34px;height:34px;padding:0;border-radius:11px;border:1.5px solid #94A3B8;background:#fff;color:#1F2937;font-family:inherit;font-size:16px;font-weight:900;line-height:1;cursor:pointer;margin-right:4px}' +
         'html[data-theme="dark"] #v418AiHelp{background:#1C2028;color:#FDE68A;border-color:#475569}';
    /* ⑤ 143번: 태블릿 가로 분할(3분할 비스택) BeeChat 오너 화면 중복 큰 버튼 2개 숨김 */
    s += 'html.v403Split:not(.v404Stack) #v396OwnerFab{display:none !important}' +
         'html.v403Split:not(.v404Stack) #v386CtaBar.v393MineCtaBar{display:none !important}' +
         '@media (min-width:950px) and (orientation:landscape){html.v403Split #v396OwnerFab{display:none !important}html.v403Split #v386CtaBar.v393MineCtaBar{display:none !important}}';
    /* 긴급 ②: HoneyWay 모바일 홈 — X 를 헤더 줄 오른쪽 끝으로 합침 · 본문 100% 폭 */
    s += '#ch3App.v395BookHome .v392HomeHead{padding-right:2px !important;align-items:center !important;flex-wrap:nowrap !important}' +
         '#ch3App.v395BookHome .v392HomeHead .v392HomeTitle{flex:none}' +
         '#ch3App.v395BookHome .v392HomeHead small{flex:1 1 auto;min-width:0}' +
         '#ch3App .v418HeadX{flex:none;width:38px;min-width:38px;height:38px;min-height:38px;padding:0;margin:0;border:0;border-radius:12px;background:transparent;color:#1F2937;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
         'html[data-theme="dark"] #ch3App .v418HeadX{color:#F2F4F8}' +
         '#ch3App .v418HeadX .v395Ico{width:24px;height:24px;display:block;pointer-events:none}' +
         '#ch3App.v395BookHome.v395BookUser .v392HomeHead small{display:none}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v418Css')) return;
      var st = document.createElement('style'); st.id = 'v418Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     긴급 ② HoneyWay 모바일 X 닫기 버튼 — 헤더 줄 오른쪽 끝으로 합침
     ===================================================================== */
  function syncHoneyWayX() {
    try {
      var app = el('ch3App'); if (!app) return;
      var home = app.classList.contains('v395BookHome');
      var head = el('v392HomeHead');
      var chrome = el('v395Chrome');
      var x = el('v395CloseBtn');
      var inHead = !!qs('#v392HomeHead .v418HeadX');
      if (home && head && x && chrome && chrome.contains(x)) {
        x.classList.add('v418HeadX');
        x.style.position = 'static';
        x.style.right = '';
        x.style.top = '';
        x.style.pointerEvents = 'auto';
        head.appendChild(x);
      } else if (!home && inHead && chrome) {
        x.classList.remove('v418HeadX');
        x.style.position = ''; x.style.right = ''; x.style.top = ''; x.style.pointerEvents = '';
        chrome.appendChild(x);
      }
    } catch (e) { }
  }

  /* =====================================================================
     ① 간편 POS 영수증 → 손님 BeeChat 대화방으로 보내기
     ===================================================================== */
  function moneyStr(n, cur) {
    var v = Number(n) || 0;
    var s = String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return s + (cur ? (' ' + cur) : '');
  }
  function posShopName418() {
    try {
      var n = el('v417PosShop'); if (n && n.textContent) return String(n.textContent);
      var w = window.jb389OwnerWin && jb389OwnerWin.state ? jb389OwnerWin.state() : null;
      if (w && w.shop && w.shop.name) return String(w.shop.name);
      var j = J381(); var O = j && j.owner && j.owner.state ? j.owner.state() : null;
      if (O && O.form && O.form.name) return String(O.form.name);
    } catch (e) { }
    return '내 가게';
  }
  function txByKey418(key) {
    try {
      var u = U417(); if (!u || typeof u.posTxns !== 'function') return null;
      var list = u.posTxns(todayStr()) || [];
      for (var i = 0; i < list.length; i++) if (String(list[i].key) === String(key)) return list[i];
    } catch (e) { }
    return null;
  }
  function receiptPayload418(t) {
    var cur = String(t.currency || 'THB');
    var rno = '';
    try { var n = el('v417PosRcNo'); rno = n ? String(n.textContent || '') : ''; } catch (e0) { }
    if (!rno) rno = String(t.receiptNo || '');
    var total = Number(t.amount) || 0;
    var orig = Number(t.orig) || total;
    var discount = Number(t.discount) || 0;
    var o = {
      v: 1, shop: posShopName418(), name: String(t.name || '손님'), date: todayStr(), time: String(t.time || ''),
      items: [{ n: String(t.item || '예약'), q: Number(t.party) || 1, u: Number(t.unit != null ? t.unit : total) || total, a: total }],
      orig: orig, discount: discount, pct: Number(t.pct) || 0, total: total, cur: cur,
      pay: String(t.payMethod || 'cash'), receiptNo: rno, status: String(t.status || 'unpaid')
    };
    return o;
  }
  var PEND = { key: '', roomId: '', t: null };
  function closeConfirm418() {
    var m = el('v418Confirm'); if (m) m.hidden = true;
    PEND = { key: '', roomId: '', t: null };
  }
  function honor418(n) { n = String(n || '손님').trim() || '손님'; return /님$/.test(n) ? n : (n + '님'); }
  function openConfirm418(t) {
    var cur = String(t.currency || 'THB');
    var total = Number(t.amount) || 0;
    var amtTxt = t.quote ? '상담 후 견적' : moneyStr(total, cur);
    var msg = honor418(t.name) + '께 ' + amtTxt + ' 영수증을 보낼까요?';
    var m = el('v418Confirm');
    if (!m) {
      m = document.createElement('div'); m.id = 'v418Confirm'; m.hidden = true;
      m.innerHTML = '<div class="v418CfmCard" role="dialog" aria-modal="true" aria-labelledby="v418CfmTtl">' +
        '<b id="v418CfmTtl"></b><small id="v418CfmSub">예약 대화방(BeeChat)으로 영수증 카드를 보내요</small>' +
        '<div class="v418CfmBtns"><button type="button" id="v418CfmNo">취소</button><button type="button" id="v418CfmYes">보내기</button></div></div>';
      (document.body || document.documentElement).appendChild(m);
    }
    var ttl = el('v418CfmTtl'); if (ttl) ttl.textContent = msg;
    PEND = { key: String(t.key || ''), roomId: String(t.roomId || ''), t: t };
    m.hidden = false;
    return msg;
  }
  function sendReceipt418() {
    var t = PEND.t, rid = PEND.roomId;
    if (!t || !rid) { toast('대화방을 찾을 수 없어요'); closeConfirm418(); return false; }
    var j = J381();
    if (!j || !j.api || typeof j.api.roomSend !== 'function') { toast('실서버 연결 후 보낼 수 있어요'); closeConfirm418(); return false; }
    var o = receiptPayload418(t);
    var nm418 = /님$/.test(String(o.name)) ? String(o.name) : (String(o.name) + '님');
    var txt = '[영수증] ' + nm418 + ' · ' + (t.quote ? '상담 후 견적' : moneyStr(o.total, o.cur)) + '\n[[JBRECEIPT]]' + JSON.stringify(o);
    PEND.busy = true;
    j.api.roomSend(rid, txt).then(function (r) {
      PEND.busy = false;
      if (r && r.ok) {
        try { if (window.jb389OwnerWin && jb389OwnerWin.noteRoomLast) jb389OwnerWin.noteRoomLast(rid, txt, Date.now()); } catch (eN) { }
        toast(honor418(t.name) + '께 영수증을 보냈어요');
        closeConfirm418();
      } else {
        var em = '';
        try { if (j.api.apiErrText) em = j.api.apiErrText(r, ''); } catch (eA) { }
        toast('영수증을 보내지 못했어요' + (em ? (' · ' + em) : ''));
        closeConfirm418();
      }
    }, function () { PEND.busy = false; toast('영수증을 보내지 못했어요 · 인터넷 연결을 확인해 주세요'); closeConfirm418(); });
    return true;
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var sb = tg.closest('[data-v418-rc-send]');
      if (sb) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        if (sb.disabled) return;
        var key = String(sb.getAttribute('data-v418-rc-send') || '');
        var t = txByKey418(key);
        if (!t) { toast('영수증 정보를 찾지 못했어요'); return; }
        if (!t.roomId) { toast('예약 대화방이 없어 보낼 수 없어요'); return; }
        openConfirm418(t);
        return;
      }
      if (tg.closest('#v418CfmNo')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } closeConfirm418(); return; }
      if (tg.closest('#v418CfmYes')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { } sendReceipt418(); return; }
      if (tg.id === 'v418Confirm') { closeConfirm418(); return; }
      if (tg.closest('#v418AiHelp')) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { }
        try { if (window.jb410 && typeof jb410.openHelpSheet === 'function') jb410.openHelpSheet(); } catch (e4) { }
        return;
      }
    } catch (e) { }
  }

  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    try { syncHoneyWayX(); } catch (e0) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e1) { }
    try { setInterval(tick, 500); } catch (e2) { }
    try { setTimeout(tick, 200); } catch (e3) { }
  }

  window.jb418Ux = {
    version: VERSION,
    openConfirm: openConfirm418, sendReceipt: sendReceipt418, closeConfirm: closeConfirm418,
    txByKey: txByKey418, receiptPayload: receiptPayload418,
    confirmText: function () { var t = el('v418CfmTtl'); return t ? t.textContent : ''; },
    confirmOpen: function () { var m = el('v418Confirm'); return !!(m && !m.hidden); },
    syncHoneyWayX: syncHoneyWayX, tick: tick
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
