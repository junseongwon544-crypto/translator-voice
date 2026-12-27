/* =====================================================================
   v377 ⑥ 🪪 내 명함 생성기 — 기본은 「이름」 칸만, 이름을 쓰면 아래 칸이 스르륵 펼쳐짐
     · #v374GenBox 자식 중 이름 칸(#v374GenName 을 품은 .v374gf)과 그 위 제목만 보이고
       한줄소개·도시·전화·메신저·디자인 선택·생성/저장 버튼은 접힘(.v377NameCollapsed > .v377GenFold)
     · #v374GenName input 이벤트: 비어 있지 않으면 펼침(짧은 페이드 슬라이드), 비우면 다시 접힘
     · 저장된 기본 정보·저장된 명함으로 미리 채워진 경우(이름 값이 이미 있음)는 펼친 상태 유지
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 377;
  if (window.jb377Cards) return;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function injectCss() {
    try {
      if (el('v377CardsCss')) return;
      var st = document.createElement('style'); st.id = 'v377CardsCss';
      st.textContent =
        '#v374GenBox.v377NameCollapsed > .v377GenFold{display:none !important}' +
        '@keyframes v377FoldIn{from{opacity:0;transform:translateY(-5px)}to{opacity:1;transform:none}}' +
        '#v374GenBox.v377Unfold > *{animation:v377FoldIn .2s ease-out both}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  var lastVal = null, wasCollapsed = null, unfoldTmr = 0;
  function sync(animate) {
    try {
      var box = el('v374GenBox'); if (!box) return false;
      var nm = el('v374GenName');
      var filled = !!(nm && String(nm.value || '').trim());
      var kids = box.children || [];
      var seenName = false;
      for (var i = 0; i < kids.length; i++) {
        var ch = kids[i];
        var hasName = !!(nm && ((ch.contains && ch.contains(nm)) || ch === nm));
        if (hasName) { seenName = true; try { ch.classList.remove('v377GenFold'); } catch (e0) { } continue; }
        if (!seenName) { try { ch.classList.remove('v377GenFold'); } catch (e1) { } continue; }
        try { ch.classList.add('v377GenFold'); } catch (e2) { }
      }
      var collapsed = !filled;
      if (wasCollapsed !== collapsed) {
        if (wasCollapsed === true && collapsed === false && animate !== false) {
          try { box.classList.remove('v377Unfold'); void box.offsetWidth; box.classList.add('v377Unfold'); } catch (eA) { }
          try { clearTimeout(unfoldTmr); unfoldTmr = setTimeout(function () { try { box.classList.remove('v377Unfold'); } catch (eB) { } }, 240); } catch (eT) { }
        }
        wasCollapsed = collapsed;
      }
      try { box.classList.toggle('v377NameCollapsed', collapsed); } catch (eC) { }
      try { box.setAttribute('data-v377-fold', collapsed ? '1' : '0'); } catch (eD) { }
      return true;
    } catch (e) { return false; }
  }
  function onChange(ev) {
    try { if (ev && ev.target && ev.target.id === 'v374GenName') sync(true); } catch (e0) { }
  }
  function wire() {
    if (window.__v377CardsWire) return false;
    window.__v377CardsWire = true;
    document.addEventListener('input', onChange, true);
    document.addEventListener('change', onChange, true);
    try {
      setInterval(function () {
        try {
          if (document.hidden) return;
          var nm = el('v374GenName'); if (!nm) return;
          var v = String(nm.value || '').trim();
          if (v !== lastVal) { lastVal = v; sync(true); } else { sync(false); }
        } catch (e0) { }
      }, 300);
    } catch (e1) { }
    sync(false);
    return true;
  }

  window.jb377Cards = { version: VERSION, sync: sync, wire: wire, state: function () { return { collapsed: wasCollapsed, value: lastVal }; } };
  injectCss();
  if (typeof document !== 'undefined') wire();
})();
