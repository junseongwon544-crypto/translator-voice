/* =====================================================================
   v433 June bee — 155번 아이콘 마이크로 애니메이션 (진입·전환 때 1회만)
   ---------------------------------------------------------------------
   · 여행 비서(#aiModal) 진입/전환: #v214IconGrid 아이콘들이 왼쪽→오른쪽 ·
     위→아래 순서로 55ms 간격 파도타기처럼 한 번 움직이고 멈춘다.
   · 커뮤니티(#v276CommModal) 진입/전환: #v276Grid 아이콘들이 무작위 순서로
     한 번 움직이고 멈춘다.
   · 경량 CSS transform/opacity(@keyframes v433Wave) · iteration 1회 · 유휴 CPU 0
     (끝나면 클래스·인라인 스타일을 지운다 · setInterval 없음)
   · prefers-reduced-motion: reduce 면 움직이지 않는다.
   · ES5 · index.html 무증가 — v347-gems v433-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  if (window.jb433Anim) return;

  var VERSION = 433;
  var STEP_MS = 55;
  var DUR_MS = 460;
  var TAIL_MS = 90;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function nowMs() { try { return Date.now(); } catch (e) { return (new Date()).getTime(); } }

  var ASST_SEL = ['#v205PrepToggle', '#v210AirToggle', '#v356TripToggle', '#v205RestToggle', '#aiLiveBtn', '#hubViewerBtn', '#v210TransitBtn', '#v240AllToolsBtn', '#v265CallBtn'];
  var COMM_SEL = '#v276Grid > button.v276item';

  var running = false, runningKind = '', token = 0, timer = null, kickTimer = null;
  var activeRoots = [], activeCells = [];
  var last = null;

  function reducedMotion() {
    try { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); } catch (e) { return false; }
  }

  function injectCss() {
    try {
      if (el('v433AnimCss')) return;
      var st = document.createElement('style'); st.id = 'v433AnimCss';
      st.textContent =
        '@keyframes v433Wave{0%{transform:translateY(0) scale(1);opacity:1}38%{transform:translateY(-9px) scale(1.07);opacity:.86}100%{transform:translateY(0) scale(1);opacity:1}}' +
        '.v433WaveRun .v433Cell{animation:v433Wave ' + DUR_MS + 'ms cubic-bezier(.3,.7,.4,1) 1 both !important;will-change:transform}' +
        '@media (prefers-reduced-motion: reduce){.v433WaveRun .v433Cell{animation:none !important}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function isShown(node) {
    try {
      if (!node) return false;
      if (node.hidden) return false;
      var cs = window.getComputedStyle(node);
      if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) return false;
      return true;
    } catch (e) { return false; }
  }

  function asstCells() {
    var root = el('v214IconGrid'); if (!root || !isShown(root)) return [];
    var hit = qsa(ASST_SEL.join(','), root);
    var out = [];
    for (var i = 0; i < hit.length; i++) {
      var b = hit[i];
      try { if (b.offsetParent === null && !b.getClientRects().length) continue; } catch (e0) { }
      out.push(b);
    }
    /* 화면에 보이는 순서(위→아래, 같은 줄은 왼쪽→오른쪽)로 파도타기 */
    try {
      out.sort(function (a, b) {
        var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
        var dy = Math.round(ra.top) - Math.round(rb.top);
        if (Math.abs(dy) > 12) return dy;
        return Math.round(ra.left) - Math.round(rb.left);
      });
    } catch (e1) { }
    return out;
  }
  function commCells() {
    var root = el('v276Grid'); if (!root || !isShown(root)) return [];
    var hit = qsa(COMM_SEL, root), out = [];
    for (var i = 0; i < hit.length; i++) {
      var b = hit[i];
      try { if (b.offsetParent === null && !b.getClientRects().length) continue; } catch (e0) { }
      out.push(b);
    }
    return out;
  }

  function clearRun() {
    if (timer) { try { clearTimeout(timer); } catch (e0) { } timer = null; }
    var i;
    for (i = 0; i < activeRoots.length; i++) { try { activeRoots[i].classList.remove('v433WaveRun'); } catch (e1) { } }
    for (i = 0; i < activeCells.length; i++) {
      try {
        activeCells[i].classList.remove('v433Cell');
        activeCells[i].style.animationDelay = '';
        activeCells[i].style.removeProperty('animation-delay');
        activeCells[i].style.removeProperty('animation');
      } catch (e2) { }
    }
    activeRoots = []; activeCells = [];
    running = false; runningKind = '';
  }

  function shuffle(arr) {
    for (var i = arr.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = arr[i]; arr[i] = arr[j]; arr[j] = t;
    }
    return arr;
  }

  function finish(my) {
    if (my !== token) return;
    var endedAt = nowMs();
    clearRun();
    if (last) { last.endedAt = endedAt; last.running = false; }
    try { window.__v433AnimLastEnd = endedAt; } catch (e0) { }
  }

  function run(kind, opts) {
    kind = (kind === 'community') ? 'community' : 'assistant';
    injectCss();
    var cells = kind === 'community' ? commCells() : asstCells();
    if (!cells.length) return 0;
    if (running) {
      if (runningKind === kind) return 0;          /* 같은 화면에서 겹쳐 다시 울리지 않는다 */
      token++; clearRun();
    }
    var startedAt = nowMs();
    if (reducedMotion()) {
      last = { kind: kind, count: cells.length, ids: [], delays: [], startedAt: startedAt, endedAt: startedAt, running: false, skipped: 'reduced-motion', random: kind === 'community' };
      return 0;
    }
    token++;
    var my = token;
    var roots = kind === 'community' ? [el('v276Grid')] : [el('v214IconGrid')];
    var order = [];
    for (var i = 0; i < cells.length; i++) order.push(i);
    if (kind === 'community') shuffle(order);
    last = { kind: kind, count: cells.length, ids: [], delays: [], startedAt: startedAt, endedAt: 0, running: true, random: kind === 'community', manual: !!(opts && opts.manual) };
    running = true; runningKind = kind;
    activeCells = cells; activeRoots = [];
    for (var r = 0; r < roots.length; r++) {
      if (!roots[r]) continue;
      try { roots[r].classList.add('v433WaveRun'); activeRoots.push(roots[r]); } catch (e0) { }
    }
    for (var pos = 0; pos < order.length; pos++) {
      var idx = order[pos], c = cells[idx], delay = pos * STEP_MS;
      try { c.classList.add('v433Cell'); c.style.animationDelay = delay + 'ms'; } catch (e1) { }
      last.ids.push(c.id || ('cell' + idx));
      last.delays.push(delay);
    }
    try { window.__v433AnimLastStart = startedAt; } catch (e2) { }
    var total = (cells.length - 1) * STEP_MS + DUR_MS + TAIL_MS;
    timer = setTimeout(function () { finish(my); }, total);
    return cells.length;
  }

  function kick(kind, waitMs) {
    try {
      if (kickTimer) { clearTimeout(kickTimer); kickTimer = null; }
      kickTimer = setTimeout(function () {
        kickTimer = null;
        try {
          if (kind === 'community') { if (!isShown(el('v276CommModal'))) return; }
          else { if (!isShown(el('aiModal'))) return; if (isShown(el('v276CommModal'))) return; }
          run(kind, { manual: false });
        } catch (e0) { }
      }, typeof waitMs === 'number' ? waitMs : 40);
    } catch (e1) { }
  }

  function watchModal(id, onOpen, onClose) {
    var m = el(id); if (!m || typeof MutationObserver === 'undefined') return false;
    var wasOpen = !m.hidden;
    try {
      var mo = new MutationObserver(function () {
        var open = !m.hidden;
        if (open === wasOpen) return;
        wasOpen = open;
        try { if (open) onOpen(); else if (onClose) onClose(); } catch (e0) { }
      });
      mo.observe(m, { attributes: true, attributeFilter: ['hidden', 'class', 'style'] });
      return true;
    } catch (e1) { return false; }
  }

  function init() {
    injectCss();
    /* 여행 비서 진입 */
    watchModal('aiModal', function () { kick('assistant'); }, function () { });
    /* 커뮤니티 진입 · 커뮤니티에서 여행 비서로 돌아올 때 */
    watchModal('v276CommModal', function () { kick('community'); }, function () { if (isShown(el('aiModal'))) kick('assistant'); });
    /* 이미 열려 있는 채로 시작하면 한 번 */
    try {
      if (isShown(el('v276CommModal'))) kick('community', 120);
      else if (isShown(el('aiModal'))) kick('assistant', 120);
    } catch (e0) { }
  }

  window.jb433Anim = {
    version: VERSION,
    stepMs: STEP_MS,
    durMs: DUR_MS,
    replay: function (kind) { return run(kind || 'assistant', { manual: true }); },
    cancel: function () { token++; clearRun(); if (last) { last.running = false; last.endedAt = nowMs(); } return true; },
    isRunning: function () { return running; },
    state: function () { try { return last ? JSON.parse(JSON.stringify(last)) : null; } catch (e) { return null; } },
    selectors: { assistant: ASST_SEL.slice(), community: COMM_SEL }
  };

  if (document.readyState === 'loading') { try { document.addEventListener('DOMContentLoaded', init); } catch (eR) { } }
  else { init(); }
})();
