/* =====================================================================
   v377 ③ 👆 분할 탭 화면 — 화면 아무 데서나 좌우 스와이프로 섹션 전환
     · 기존 v374(wireSwipe)는 탭바(.v363-tabs/[role=tablist]/.v374SwipeTabs) 위에서 시작한 스와이프만 처리
     · v377 은 탭바 밖(패널·본문)에서 시작한 스와이프를 맡는다:
         dx < 0 (오른쪽→왼쪽) = 다음 탭 · dx > 0 (왼쪽→오른쪽) = 이전 탭 · |dx|>=50 · |dx|>|dy|*1.5 · 800ms 이내
       - 화면에 실제로 보이고 가려지지 않은(맨 위 레이어) 탭 그룹을 찾아, 스와이프 시작점에서 가장 가까운
         그룹(같은 거리면 안쪽/깊은 DOM)을 고른다 (QR|명함 + 내 명함|명함 지갑 → 명함 패널 쪽은 서브탭).
       - BeeChat 메인(#ch3App)·번역 전화 다이얼(#v374Dialer)·흡연실(#v374SmWrap)은 각자 스와이프 제스처가 있어 제외.
       - 입력칸·드래그 요소(명함 글씨 블록·미니 QR)·가로 스크롤 컨테이너·텍스트 선택은 제외.
       - 전환 시 jb374Haptic('tap') 1회 (v377-haptic 의 60ms 중복 무시로 클릭 핸들러 hap 과 겹쳐도 한 번).
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 377;
  if (window.jb377Swipe) return;

  var THRESH = 50, RATIO = 1.5, MAXMS = 800;
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function hap() { try { if (typeof window.jb374Haptic === 'function') window.jb374Haptic('tap'); } catch (e) { } }
  function visible(el) {
    try {
      if (!el || el.hidden) return false;
      var cs = window.getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return false;
      if (el.getClientRects && el.getClientRects().length === 0) return false;
      var r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    } catch (e) { return false; }
  }
  function tabSelector() {
    return 'button[role="tab"],.v363-tab,[data-v374-tab],[data-v375-dtab],[data-v375-dltab],[data-v375-dlgrp],[data-v373-sub]';
  }
  function tabsOf(list) { return qsa(tabSelector(), list).filter(visible); }

  /* v374 의 탭바-전용 핸들러가 이 터치를 처리하는지 — 겹쳐서 두 번 전환하지 않게 */
  function v374Handles(tg) {
    try {
      if (!tg || !tg.closest) return false;
      if (tg.closest('[data-no-swipe]')) return true;
      if (tg.closest('#v374SmWrap')) return true;
      var l = tg.closest('.v363-tabs,[role="tablist"],.v374SwipeTabs');
      if (!l) return false;
      return qsa('button[role="tab"],.v363-tab,[data-v374-tab]', l).filter(visible).length >= 2;
    } catch (e) { return false; }
  }
  function inHorizScroller(node) {
    try {
      var n = node, d = 0;
      while (n && n.nodeType === 1 && d < 14) {
        var cs = window.getComputedStyle(n);
        var ox = String(cs.overflowX || cs.overflow || '');
        /* v377: overflow-y:auto 면 overflow-x 도 auto 로 계산되므로 — 세로로 스크롤되는 상자는 제외하고
           가로 전용 스크롤(내용이 가로로 넘치고 세로로는 안 넘침)만 가로 스크롤 컨테이너로 본다 */
        if ((ox === 'auto' || ox === 'scroll') && n.scrollWidth > n.clientWidth + 4 && n.scrollHeight <= n.clientHeight + 4) return true;
        n = n.parentNode; d++;
      }
    } catch (e) { }
    return false;
  }
  function depthOf(el) { var d = 0, n = el; while (n && n.parentNode && d < 64) { d++; n = n.parentNode; } return d; }
  function distToRect(x, y, r) {
    var dx = x < r.left ? r.left - x : (x > r.right ? x - r.right : 0);
    var dy = y < r.top ? r.top - y : (y > r.bottom ? y - r.bottom : 0);
    return Math.sqrt(dx * dx + dy * dy);
  }
  function findGroups(x, y) {
    var lists = qsa('[role="tablist"],.v363-tabs,.v374SwipeTabs');
    var out = [];
    for (var i = 0; i < lists.length; i++) {
      var l = lists[i];
      if (!l || l.hidden) continue;
      if (l.id === 'ch3Tabs5' || l.id === 'v366GroupTabs' || l.id === 'v374SmTabs') continue;
      /* v388 61번: [일반 모드 | 오너 모드] 탭바(.v385SectorBar)와 data-no-swipe 표시가 붙은 탭바는 좌우 스와이프로 넘기지 않는다 */
      if (l.getAttribute && l.getAttribute('data-no-swipe') != null) continue;
      if (l.id === 'v385SectorBar' || (l.classList && l.classList.contains('v385SectorBar'))) continue;
      if (l.closest && (l.closest('#ch3App') || l.closest('#v374Dialer') || l.closest('#v374SmWrap'))) continue;
      if (!visible(l)) continue;
      var r = l.getBoundingClientRect();
      if (r.width < 40 || r.height < 14) continue;
      if (r.bottom <= 0 || r.top >= (window.innerHeight || 844)) continue;
      /* 맨 위 레이어인지 — 탭 그룹 가운데 지점에 실제로 닿는 요소가 이 그룹 또는 같은 모달 안이어야 함
         (v377: 커뮤니티처럼 모달 안 sticky 헤더가 탭바 위를 덮어도 같은 모달이면 허용 · 다른 모달이 덮으면 제외) */
      var cx = Math.max(1, Math.min((window.innerWidth || 390) - 1, r.left + r.width / 2));
      var cy = Math.max(1, Math.min((window.innerHeight || 844) - 1, r.top + r.height / 2));
      var at = document.elementFromPoint ? document.elementFromPoint(cx, cy) : null;
      if (at && !(l === at || (l.contains && l.contains(at)))) {
        var contOf = function (n) { try { return (n && n.closest) ? (n.closest('#v265DiaryModal,#v376DesignPanel,#v374Dialer,#v276CommModal,#v363Add,#ch3App,#v374SmWrap') || document.body) : document.body; } catch (eC) { return document.body; } };
        if (contOf(at) !== contOf(l)) continue;
      }
      var tabs = tabsOf(l);
      if (tabs.length < 2) continue;
      out.push({ list: l, tabs: tabs, dist: distToRect(x, y, r), dep: depthOf(l) });
    }
    out.sort(function (a, b) { if (Math.abs(a.dist - b.dist) > 0.5) return a.dist - b.dist; return b.dep - a.dep; });
    return out;
  }
  function findGroup(x, y) { var g = findGroups(x, y); return g.length ? g[0] : null; }
  function nextTabOf(g, dx) {
    var tabs = g.tabs, cur = 0;
    for (var i = 0; i < tabs.length; i++) {
      var on = false;
      try { on = tabs[i].classList.contains('on') || tabs[i].getAttribute('aria-selected') === 'true'; } catch (e) { }
      if (on) { cur = i; break; }
    }
    var next = cur + (dx < 0 ? 1 : -1);
    if (next < 0 || next >= tabs.length) return null;
    return tabs[next];
  }
  function switchGroup(x, y, dx) {
    var groups = findGroups(x, y);
    for (var i = 0; i < groups.length; i++) {
      var btn = nextTabOf(groups[i], dx);
      if (!btn) continue;   /* 이 그룹은 끝 칸 — 바깥/다른 그룹으로 넘긴다 */
      var H = window.jb377Haptic;
      var n0 = (H && typeof H.last === 'function') ? H.last().seq : -1;
      try { btn.click(); } catch (e2) { continue; }
      var n1 = (H && typeof H.last === 'function') ? H.last().seq : -1;
      if (n1 === n0) hap();   /* 탭 클릭 핸들러가 이미 진동시켰으면 두 번 울리지 않게 */
      return true;
    }
    return false;
  }
  function blockedTarget(tg) {
    try {
      if (!tg || !tg.closest) return true;
      if (tg.closest('[data-no-swipe]')) return true;
      if (tg.closest('input,textarea,select,[contenteditable="true"]')) return true;
      if (tg.closest('.v376FreeBlk,.v376QrBox,[data-v375-blk],.v375Blk,canvas')) return true;
    } catch (e) { }
    return false;
  }
  var st = null;
  function onStart(ev) {
    try {
      if (!ev || !ev.touches || ev.touches.length !== 1) { st = null; return; }
      var t = ev.touches[0];
      st = { x: Number(t.clientX) || 0, y: Number(t.clientY) || 0, tg: ev.target, at: Date.now() };
    } catch (e) { st = null; }
  }
  function onEnd(ev) {
    try {
      if (!st) return;
      var t = ev && ev.changedTouches && ev.changedTouches[0];
      if (!t) { st = null; return; }
      var s = st; st = null;
      var dx = (Number(t.clientX) || 0) - s.x, dy = (Number(t.clientY) || 0) - s.y;
      if (Date.now() - s.at > MAXMS) return;
      if (Math.abs(dx) < THRESH) return;
      if (Math.abs(dx) <= Math.abs(dy) * RATIO) return;
      if (blockedTarget(s.tg)) return;
      if (v374Handles(s.tg)) return;
      if (inHorizScroller(s.tg)) return;
      /* v377: 자체 스와이프 규칙이 있는 다른 모달(영수증→지출 · 등록 단계 · 메뉴 넘김 등)은 건드리지 않는다.
         메인 화면(v178TopLayer 없음) · 커뮤니티(#v276CommModal) · 친구 추가(#v363Add)에서만 탭 전환을 맡는다. */
      var topId = '';
      try { if (typeof window.v178TopLayer === 'function') { var TL = window.v178TopLayer(); topId = (TL && TL.id) ? String(TL.id) : ''; } } catch (eT) { }
      if (topId && topId !== 'v276CommModal' && topId !== 'v363Add') return;
      try { var sel = window.getSelection && window.getSelection(); if (sel && !sel.isCollapsed && String(sel).length > 0) return; } catch (eS) { }
      var handled = switchGroup(s.x, s.y, dx);
      /* 커뮤니티(#v276CommModal)는 v178 전역 스와이프가 오른쪽→왼쪽을 「커뮤니티 닫기」로 처리한다 →
         우리가 탭을 바꿨으면 그 스와이프를 여기서 끊어 커뮤니티가 닫히지 않게 한다 */
      if (handled) { try { ev.stopPropagation(); } catch (eP) { } }
    } catch (e2) { }
  }
  function wire() {
    if (window.__v377SwipeWire) return false;
    window.__v377SwipeWire = true;
    document.addEventListener('touchstart', onStart, { passive: true, capture: true });
    document.addEventListener('touchend', onEnd, { passive: true, capture: true });
    return true;
  }

  window.jb377Swipe = { version: VERSION, findGroup: findGroup, findGroups: findGroups, switchGroup: switchGroup, v374Handles: v374Handles, tabsOf: tabsOf, inHorizScroller: inHorizScroller, wire: wire };
  if (typeof document !== 'undefined') wire();
})();
