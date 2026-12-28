/* =====================================================================
   v386 오너 모드 가게 소개글 — 네이버 스마트에디터 스타일 전체 화면 편집기
   modules/v386-editor.js
   ---------------------------------------------------------------------
   · #v386EditorModal — 상단 [✕ 닫기] · [임시저장] · [등록]
     · 본문 #v386EdBody (contenteditable) — 글을 쓰다가 하단 [사진]을 누르면 커서 위치에 사진이 끼워지고,
       사진 아래 빈 줄을 터치하면 바로 이어서 글이 써진다.
     · 사진을 누르면 작게 / 보통 / 꽉참 · 삭제 미니 칩만 표시
     · 하단 고정 툴바: 사진 · T(글꼴 고딕/명조/둥근 · 크기 소/중/대) · 이모지 · 인용구(") · 구분선(—)
   · 저장 형식은 기존 introBlocks JSON 과 100% 호환
       {type:'text',text,font,size} · {type:'photo',url,size} · {type:'quote',text,font,size} · {type:'divider'}
   · index.html 무증가 — v347-gems v386-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb386Editor) return;
  var VERSION = 386;
  var LS_DRAFT = 'jb386_editor_draft_v1:';
  var FONTS = ['gothic', 'serif', 'round'];
  var SIZES = ['sm', 'md', 'lg'];
  var EMOJIS = ['😀', '😊', '😍', '🥰', '😎', '🤩', '👍', '🙏', '👏', '✨', '❤️', '🔥', '🌸', '🌺', '🌴', '🍃', '☕', '🍜', '🍹', '💆', '💅', '🧖', '🛍️', '📷'];

  var ST = { open: false, shopId: '', opts: null, savedRange: null, selFig: null };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function loadJson(k, def) { try { var raw = localStorage.getItem(k); if (raw == null) return def; var o = JSON.parse(raw); return o == null ? def : o; } catch (e) { return def; } }
  function saveJson(k, o) { try { localStorage.setItem(k, JSON.stringify(o)); return true; } catch (e) { return false; } }
  function hap(ms) {
    try { if (window.jb385Booking && typeof window.jb385Booking.haptic === 'function') return window.jb385Booking.haptic(ms || 20); } catch (e0) { }
    try { if (typeof navigator !== 'undefined' && navigator.vibrate) return navigator.vibrate(ms || 20); } catch (e1) { }
    return false;
  }
  function toast(m) {
    try { if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.toast === 'function') { JB_CH3_MESSENGER.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.jb386Editor && typeof window.jb386Editor._toast === 'function') { window.jb386Editor._toast(m); return; } } catch (e2) { }
  }

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v386EditorCss')) return;
      var st = document.createElement('style'); st.id = 'v386EditorCss';
      st.textContent =
        '#v386EditorModal{position:fixed;inset:0;z-index:100080;display:flex;flex-direction:column;background:#fff;color:#111318;font-family:-apple-system,BlinkMacSystemFont,"Roboto","Noto Sans KR",sans-serif}' +
        '#v386EditorModal[hidden]{display:none!important}' +
        'html[data-theme="dark"] #v386EditorModal{background:#16191F;color:#F2F4F8}' +
        '#v386EditorModal *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v386EdTop{flex:none;display:flex;align-items:center;gap:6px;height:54px;padding:0 10px;border-bottom:1px solid rgba(128,128,128,.2);background:#fff}' +
        'html[data-theme="dark"] .v386EdTop{background:#16191F;border-bottom-color:#2C3342}' +
        '.v386EdX{flex:none;width:38px;height:38px;border-radius:50%;border:0;background:transparent;color:inherit;font-size:20px;font-weight:700;cursor:pointer;line-height:1}' +
        '.v386EdTitle{flex:1 1 auto;min-width:0;font-size:15.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386EdDraftBtn{flex:none;min-height:36px;padding:0 8px;border:0;background:transparent;color:#374151;font-family:inherit;font-size:13px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v386EdDraftBtn{color:#CBD5E1}' +
        '.v386EdSaveBtn{flex:none;min-height:36px;padding:0 14px;border-radius:999px;border:0;background:#EBF3FF;color:#1D4ED8;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v386EdSaveBtn{background:#1E3A8A;color:#DBEAFE}' +
        '.v386EdBodyWrap{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;background:#fff}' +
        'html[data-theme="dark"] .v386EdBodyWrap{background:#16191F}' +
        '#v386EdBody{min-height:100%;padding:16px 16px 120px;outline:none;font-size:15px;line-height:1.75;word-break:break-word;caret-color:#F59E0B}' +
        '#v386EdBody .v386EdP{margin:0 0 10px;min-height:1.75em;font-size:15px;line-height:1.75}' +
        '#v386EdBody .v386EdP:empty:before{content:"내용을 입력해 주세요";color:#9AA1AB}' +
        '#v386EdBody [data-font="serif"]{font-family:"Noto Serif KR","Nanum Myeongjo",Georgia,"Times New Roman",serif}' +
        '#v386EdBody [data-font="round"]{font-family:"Nanum Round","Noto Sans KR","Apple SD Gothic Neo",system-ui,sans-serif;letter-spacing:-.1px}' +
        '#v386EdBody [data-font="gothic"]{font-family:-apple-system,BlinkMacSystemFont,"Roboto","Noto Sans KR",sans-serif}' +
        '#v386EdBody [data-size="sm"]{font-size:13px}' +
        '#v386EdBody [data-size="md"]{font-size:15px}' +
        '#v386EdBody [data-size="lg"]{font-size:18px;font-weight:700}' +
        '#v386EdBody.v386EdFont-serif,#v386EdBody.v386EdFont-round{font-family:inherit}' +
        '.v386EdQuote{margin:0 0 12px;padding:6px 0 6px 14px;border-left:3px solid #F59E0B;color:#374151;font-style:italic;min-height:1.6em;font-size:17px;line-height:1.65}' +
        'html[data-theme="dark"] .v386EdQuote{color:#D7DEE8}' +
        '.v386EdHr{position:relative;height:28px;margin:4px 0 8px;display:flex;align-items:center}' +
        '.v386EdHr span{display:block;width:100%;height:1.5px;background:rgba(128,128,128,.4)}' +
        '.v386EdFig{margin:6px 0 12px;padding:0;display:flex;flex-direction:column;gap:6px;position:relative}' +
        '.v386EdFig img{display:block;width:100%;height:auto;max-height:420px;object-fit:cover;border-radius:6px}' +
        '.v386EdFig[data-size="sm"] img{width:58%}' +
        '.v386EdFig[data-size="md"] img{width:84%}' +
        '.v386EdFig[data-size="lg"] img{width:100%}' +
        '.v386EdFigChips{display:none;gap:4px;flex-wrap:wrap}' +
        '.v386EdFig.sel .v386EdFigChips{display:flex}' +
        '.v386EdFig.sel img{outline:2px solid #F59E0B;outline-offset:1px}' +
        '.v386EdChip{min-height:28px;padding:0 9px;border-radius:999px;border:1px solid rgba(128,128,128,.35);background:#fff;color:#374151;font-family:inherit;font-size:11px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v386EdChip{background:#1C2028;color:#E2E8F0;border-color:#3B4354}' +
        '.v386EdFig[data-size="sm"] [data-v386-fig="sm"],.v386EdFig[data-size="md"] [data-v386-fig="md"],.v386EdFig[data-size="lg"] [data-v386-fig="lg"]{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdFig[data-size="sm"] [data-v386-fig="sm"],html[data-theme="dark"] .v386EdFig[data-size="md"] [data-v386-fig="md"],html[data-theme="dark"] .v386EdFig[data-size="lg"] [data-v386-fig="lg"]{background:#4a3506;color:#fde68a}' +
        '.v386EdChip.del{color:#C81E1E;border-color:#FCA5A5}' +
        '.v386EdToolbar{flex:none;display:flex;align-items:center;justify-content:space-around;gap:2px;height:54px;padding:0 6px calc(0px + env(safe-area-inset-bottom,0px));border-top:1px solid rgba(128,128,128,.22);background:#fff;position:relative}' +
        'html[data-theme="dark"] .v386EdToolbar{background:#16191F;border-top-color:#2C3342}' +
        '.v386EdTool{flex:1 1 0;min-height:40px;border:0;background:transparent;color:#374151;font-family:inherit;font-size:13px;font-weight:800;cursor:pointer;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;gap:4px}' +
        'html[data-theme="dark"] .v386EdTool{color:#E2E8F0}' +
        '.v386EdTool.on{background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdTool.on{background:#4a3506;color:#fde68a}' +
        '.v386EdTool b{font-size:17px;font-weight:900;line-height:1}' +
        '.v386EdTool svg{width:20px;height:20px;display:block}' +
        '.v386EdPop{position:absolute;left:8px;right:8px;bottom:58px;z-index:5;padding:10px 12px;border-radius:16px;border:1px solid rgba(128,128,128,.25);background:#fff;box-shadow:0 -6px 24px rgba(0,0,0,.16);display:flex;flex-direction:column;gap:8px}' +
        'html[data-theme="dark"] .v386EdPop{background:#1C2028;border-color:#3B4354}' +
        '.v386EdPop[hidden]{display:none!important}' +
        '.v386EdPopRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '.v386EdPopRow>span{flex:0 0 42px;font-size:11px;font-weight:800;color:#6B7280}' +
        '.v386EdPopBtn{min-height:34px;padding:0 12px;border-radius:10px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer}' +
        '.v386EdPopBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdPopBtn.on{background:#4a3506;color:#fde68a}' +
        '.v386EdEmojiGrid{display:grid;grid-template-columns:repeat(8,1fr);gap:4px}' +
        '.v386EdEmojiBtn{height:38px;border:0;border-radius:10px;background:transparent;font-size:20px;cursor:pointer}' +
        '.v386EdEmojiBtn:active{background:rgba(128,128,128,.18)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  DOM 조각
   * ------------------------------------------------------------------ */
  function pNode(b) {
    var p = document.createElement('p');
    p.className = 'v386EdP';
    p.setAttribute('data-font', (b && b.font) || 'gothic');
    p.setAttribute('data-size', (b && b.size) || 'md');
    if (b && b.text) setLines(p, b.text);
    return p;
  }
  function setLines(node, text) {
    node.textContent = '';
    var parts = String(text == null ? '' : text).split('\n');
    for (var i = 0; i < parts.length; i++) {
      if (i) node.appendChild(document.createElement('br'));
      node.appendChild(document.createTextNode(parts[i]));
    }
  }
  function quoteNode(b) {
    var q = document.createElement('blockquote');
    q.className = 'v386EdQuote';
    q.setAttribute('data-font', (b && b.font) || 'serif');
    q.setAttribute('data-size', (b && b.size) || 'lg');
    if (b && b.text) setLines(q, b.text);
    return q;
  }
  function hrNode() {
    var d = document.createElement('div');
    d.className = 'v386EdHr';
    d.setAttribute('contenteditable', 'false');
    d.setAttribute('data-v386-hr', '1');
    d.innerHTML = '<span></span>';
    return d;
  }
  function figNode(url, size) {
    var f = document.createElement('figure');
    f.className = 'v386EdFig';
    f.setAttribute('contenteditable', 'false');
    f.setAttribute('data-size', SIZES.indexOf(size) >= 0 ? size : 'md');
    f.innerHTML = '<img src="' + esc(url) + '" alt="소개 사진">' +
      '<div class="v386EdFigChips">' +
      '<button type="button" class="v386EdChip" data-v386-fig="sm">작게</button>' +
      '<button type="button" class="v386EdChip" data-v386-fig="md">보통</button>' +
      '<button type="button" class="v386EdChip" data-v386-fig="lg">꽉참</button>' +
      '<button type="button" class="v386EdChip del" data-v386-fig="del">삭제</button>' +
      '</div>';
    return f;
  }
  function loadBlocks(blocks) {
    var body = el('v386EdBody'); if (!body) return;
    body.innerHTML = '';
    var arr = Array.isArray(blocks) ? blocks : [];
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i]; if (!b || typeof b !== 'object') continue;
      if (b.type === 'photo') { if (b.url) body.appendChild(figNode(String(b.url), String(b.size || 'md'))); }
      else if (b.type === 'quote') { if (String(b.text || '').trim()) body.appendChild(quoteNode({ text: String(b.text), font: b.font || 'serif', size: b.size || 'lg' })); }
      else if (b.type === 'divider') { body.appendChild(hrNode()); }
      else if (String(b.text || '').trim()) { body.appendChild(pNode({ text: String(b.text), font: b.font || 'gothic', size: b.size || 'md' })); }
    }
    ensureTrailingP();
  }
  function ensureTrailingP() {
    var body = el('v386EdBody'); if (!body) return null;
    var last = body.lastElementChild;
    if (!last || !(last.classList && last.classList.contains('v386EdP'))) {
      var p = pNode({ text: '' });
      body.appendChild(p);
      return p;
    }
    return last;
  }
  function blockOf(node) {
    var body = el('v386EdBody');
    var n = node;
    while (n && n !== body) {
      if (n.nodeType === 1 && n.parentNode === body) return n;
      n = n.parentNode;
    }
    return body && node ? null : null;
  }
  function blockTextOf(node) {
    var t = (typeof node.innerText === 'string') ? node.innerText : (node.textContent || '');
    return String(t == null ? '' : t).replace(/\u00a0/g, ' ').replace(/\n+$/, '');
  }
  function caretIn(node, atStart) {
    try {
      var body = el('v386EdBody'); if (!body) return;
      body.focus();
      var sel = window.getSelection(); if (!sel) return;
      var r = document.createRange();
      r.selectNodeContents(node);
      r.collapse(!!atStart);
      sel.removeAllRanges(); sel.addRange(r);
    } catch (e) { }
  }
  function saveCaret() {
    try {
      var body = el('v386EdBody'); var sel = window.getSelection();
      if (!body || !sel || !sel.rangeCount) { ST.savedRange = null; return; }
      var r = sel.getRangeAt(0);
      ST.savedRange = body.contains(r.startContainer) ? r.cloneRange() : null;
    } catch (e) { ST.savedRange = null; }
  }
  function currentBlock() {
    var body = el('v386EdBody');
    try {
      var sel = window.getSelection();
      if (sel && sel.rangeCount && body && body.contains(sel.anchorNode)) {
        var b = blockOf(sel.anchorNode); if (b) return b;
      }
    } catch (e0) { }
    try {
      if (ST.savedRange && body && body.contains(ST.savedRange.startContainer)) return blockOf(ST.savedRange.startContainer);
    } catch (e1) { }
    return null;
  }
  function selectedBlocks() {
    var body = el('v386EdBody'); var out = [];
    if (!body) return out;
    try {
      var sel = window.getSelection();
      if (sel && sel.rangeCount) {
        var r = sel.getRangeAt(0);
        if (body.contains(r.commonAncestorContainer) || r.commonAncestorContainer === body) {
          if (!r.collapsed) {
            var kids = qsa('p.v386EdP,blockquote.v386EdQuote', body);
            for (var i = 0; i < kids.length; i++) { try { if (r.intersectsNode(kids[i])) out.push(kids[i]); } catch (eI) { } }
          }
          if (!out.length) { var b = blockOf(r.startContainer); if (b && /v386EdP|v386EdQuote/.test(b.className || '')) out.push(b); }
        }
      }
    } catch (e2) { }
    if (!out.length) {
      try {
        if (ST.savedRange && body.contains(ST.savedRange.startContainer)) { var b2 = blockOf(ST.savedRange.startContainer); if (b2) out.push(b2); }
      } catch (e3) { }
    }
    return out;
  }

  /* ------------------------------------------------------------------ *
   *  삽입 — 커서 위치에 사진 / 인용구 / 구분선
   * ------------------------------------------------------------------ */
  function splitAtCaret(block, range) {
    var body = el('v386EdBody');
    var after = document.createRange();
    after.setStart(range.startContainer, range.startOffset);
    after.setEnd(block, block.childNodes.length);
    var frag = after.extractContents();
    return frag;
  }
  function insertNodeAtCaret(node, afterKind) {
    var body = el('v386EdBody'); if (!body) return null;
    var range = null;
    try {
      var sel = window.getSelection();
      if (sel && sel.rangeCount) { var r = sel.getRangeAt(0); if (body.contains(r.startContainer)) range = r; }
    } catch (e0) { }
    if (!range && ST.savedRange) {
      try { var r2 = document.createRange(); r2.setStart(ST.savedRange.startContainer, ST.savedRange.startOffset); r2.collapse(true); range = r2; } catch (e1) { range = null; }
    }
    var placed = false, nextP = null;
    if (range) {
      var blk = blockOf(range.startContainer);
      if (blk && blk.parentNode === body && blk !== node) {
        var isTextBlk = /v386EdP|v386EdQuote/.test(blk.className || '');
        if (isTextBlk) {
          var frag = splitAtCaret(blk, range);
          nextP = pNode({ text: '' });
          if (frag) nextP.appendChild(frag);
          body.insertBefore(node, blk.nextSibling);
          body.insertBefore(nextP, node.nextSibling);
          var leftTxt = String(blk.textContent || '').replace(/\u00a0/g, ' ').trim();
          if (!leftTxt && !blk.querySelector('img')) body.removeChild(blk);
          placed = true;
        }
      }
    }
    if (!placed) {
      if (body.lastElementChild && body.lastElementChild.classList && body.lastElementChild.classList.contains('v386EdP') && !String(body.lastElementChild.textContent || '').trim()) {
        body.insertBefore(node, body.lastElementChild);
        nextP = body.lastElementChild;
      } else {
        body.appendChild(node);
        nextP = pNode({ text: '' });
        body.appendChild(nextP);
      }
    }
    ensureTrailingP();
    ST.savedRange = null;
    if (afterKind === 'quote') { caretIn(node, true); return node; }
    if (afterKind === 'photo') {
      if (nextP) caretIn(nextP, true);
      return nextP;
    }
    if (nextP) caretIn(nextP, true);
    return nextP;
  }
  function insertPhotoAtCaret(url) {
    var fig = figNode(url, 'md');
    var res = insertNodeAtCaret(fig, 'photo');
    ST.selFig = fig;
    qsa('.v386EdFig.sel').forEach(function (x) { if (x !== fig) x.classList.remove('sel'); });
    fig.classList.add('sel');
    try { fig.scrollIntoView({ block: 'center' }); } catch (e) { }
    return res;
  }
  function insertTextAtCaret(txt) {
    try {
      var body = el('v386EdBody');
      var sel = window.getSelection();
      var ok = false;
      if (sel && sel.rangeCount && body && body.contains(sel.anchorNode)) {
        try { ok = document.execCommand('insertText', false, txt); } catch (e0) { ok = false; }
      }
      if (!ok && ST.savedRange) {
        var r = ST.savedRange;
        try { r.deleteContents(); var tn = document.createTextNode(txt); r.insertNode(tn); r.setStartAfter(tn); r.collapse(true); sel.removeAllRanges(); sel.addRange(r); ok = true; } catch (e1) { ok = false; }
      }
      if (!ok) {
        var blk = currentBlock() || ensureTrailingP();
        if (blk) { blk.textContent = String(blk.textContent || '') + txt; caretIn(blk, false); }
      }
      ST.savedRange = null;
      return ok;
    } catch (e) { return false; }
  }

  /* ------------------------------------------------------------------ *
   *  사진 축소 (dataURL · 230KB 이하)
   * ------------------------------------------------------------------ */
  function fileToDataUrl(file, cb) {
    try {
      var fr = new FileReader();
      fr.onload = function () {
        var img = new Image();
        img.onload = function () {
          var tries = [[900, 0.72], [760, 0.62], [640, 0.55], [520, 0.5], [420, 0.45]];
          var last = '';
          for (var i = 0; i < tries.length; i++) {
            var md = tries[i][0], q = tries[i][1];
            var sc = Math.min(1, md / Math.max(img.width || md, img.height || md));
            var w = Math.max(1, Math.round((img.width || md) * sc)), hh = Math.max(1, Math.round((img.height || md) * sc));
            try {
              var cv = document.createElement('canvas'); cv.width = w; cv.height = hh;
              var cx = cv.getContext('2d'); cx.drawImage(img, 0, 0, w, hh);
              last = cv.toDataURL('image/jpeg', q);
              if (last.length <= 230000) { cb(last); return; }
            } catch (e0) { }
          }
          cb(last || '');
        };
        img.onerror = function () { cb(''); };
        img.src = fr.result;
      };
      fr.onerror = function () { cb(''); };
      fr.readAsDataURL(file);
    } catch (e) { cb(''); }
  }
  function isGifFile(file) {
    try { return !!file && (file.type === 'image/gif' || /\.gif$/i.test(String(file.name || ''))); } catch (e) { return false; }
  }
  function handleFile(file) {
    if (!file) return;
    /* v388 64번: GIF(움짤)는 <canvas> 재인코딩으로 첫 프레임이 되지 않게 원본 그대로 넣는다 (3MB 이하) */
    if (isGifFile(file)) {
      try {
        if (Number(file.size) > 3 * 1024 * 1024) { toast('GIF는 3MB 이하만 올릴 수 있어요'); return; }
      } catch (eG0) { }
      var fr = new FileReader();
      fr.onload = function () {
        var u = String(fr.result || '');
        if (u.indexOf('data:image/gif') === 0) { insertPhotoAtCaret(u); setDirty(true); }
        else toast('GIF를 읽지 못했어요 — 다른 파일로 다시 시도해 주세요');
      };
      fr.onerror = function () { toast('GIF를 읽지 못했어요 — 다른 파일로 다시 시도해 주세요'); };
      try { fr.readAsDataURL(file); } catch (eG1) { toast('GIF를 읽지 못했어요 — 다른 파일로 다시 시도해 주세요'); }
      return;
    }
    fileToDataUrl(file, function (url) {
      if (url && url.indexOf('data:image/') === 0 && url.length <= 250000) {
        insertPhotoAtCaret(url);
        setDirty(true);
      } else toast('사진을 줄이지 못했어요 — 다른 사진으로 다시 시도해 주세요');
    });
  }

  /* ------------------------------------------------------------------ *
   *  직렬화
   * ------------------------------------------------------------------ */
  function serializeDom() {
    var body = el('v386EdBody'); var out = [];
    if (!body) return out;
    var kids = body.childNodes;
    for (var i = 0; i < kids.length; i++) {
      var n = kids[i];
      if (n.nodeType === 3) {
        var tx0 = String(n.textContent || '').trim();
        if (tx0) out.push({ type: 'text', text: tx0, font: 'gothic', size: 'md' });
        continue;
      }
      if (n.nodeType !== 1) continue;
      var cls = String(n.className || '');
      if (cls.indexOf('v386EdFig') >= 0) {
        var img = n.querySelector('img'); var src = img ? String(img.getAttribute('src') || '') : '';
        if (src) out.push({ type: 'photo', url: src, size: SIZES.indexOf(n.getAttribute('data-size')) >= 0 ? n.getAttribute('data-size') : 'md' });
      } else if (cls.indexOf('v386EdQuote') >= 0) {
        var qt = blockTextOf(n).trim();
        if (qt) out.push({ type: 'quote', text: qt, font: n.getAttribute('data-font') || 'serif', size: n.getAttribute('data-size') || 'lg' });
      } else if (cls.indexOf('v386EdHr') >= 0) {
        out.push({ type: 'divider' });
      } else {
        var t = blockTextOf(n).replace(/^\n+/, '').replace(/\n+$/, '');
        if (t.trim()) out.push({ type: 'text', text: t, font: n.getAttribute('data-font') || 'gothic', size: n.getAttribute('data-size') || 'md' });
      }
    }
    return out;
  }

  /* ------------------------------------------------------------------ *
   *  스타일 상태 · 팝오버
   * ------------------------------------------------------------------ */
  var dirty = false;
  function setDirty(v) { dirty = !!v; }
  function syncFontPop() {
    var blk = currentBlock();
    var f = blk ? (blk.getAttribute('data-font') || '') : '';
    var s = blk ? (blk.getAttribute('data-size') || '') : '';
    qsa('#v386EdFontPop [data-v386-font]').forEach(function (b) { b.classList.toggle('on', !!f && b.getAttribute('data-v386-font') === f); });
    qsa('#v386EdFontPop [data-v386-size]').forEach(function (b) { b.classList.toggle('on', !!s && b.getAttribute('data-v386-size') === s); });
  }
  function togglePop(id) {
    var pop = el(id); if (!pop) return;
    var wasHidden = pop.hidden;
    ['v386EdFontPop', 'v386EdEmojiPop'].forEach(function (x) { var p = el(x); if (p) p.hidden = true; });
    pop.hidden = !wasHidden;
    var btn = el('v386EdFontBtn'); if (btn) btn.classList.toggle('on', id === 'v386EdFontPop' && !pop.hidden);
    if (id === 'v386EdFontPop' && !pop.hidden) syncFontPop();
  }
  function closePops() {
    ['v386EdFontPop', 'v386EdEmojiPop'].forEach(function (x) { var p = el(x); if (p) p.hidden = true; });
    var btn = el('v386EdFontBtn'); if (btn) btn.classList.remove('on');
  }
  function applyFont(kind, val) {
    var blks = selectedBlocks();
    for (var i = 0; i < blks.length; i++) blks[i].setAttribute(kind === 'font' ? 'data-font' : 'data-size', val);
    syncFontPop();
    setDirty(true);
  }

  /* ------------------------------------------------------------------ *
   *  모달 만들기 · 열기 · 닫기
   * ------------------------------------------------------------------ */
  function ensureModal() {
    var m = el('v386EditorModal');
    if (m) return m;
    injectCss();
    m = document.createElement('div');
    m.id = 'v386EditorModal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '가게 소개글 편집');
    m.innerHTML =
      '<div class="v386EdTop">' +
        '<button type="button" class="v386EdX" id="v386EdClose" aria-label="닫기">✕</button>' +
        '<span class="v386EdTitle" id="v386EdTitle">가게 소개글</span>' +
        '<button type="button" class="v386EdDraftBtn" id="v386EdDraft">임시저장</button>' +
        '<button type="button" class="v386EdSaveBtn" id="v386EdSave">등록</button>' +
      '</div>' +
      '<div class="v386EdBodyWrap" id="v386EdBodyWrap"><div id="v386EdBody" contenteditable="true" spellcheck="false" role="textbox" aria-multiline="true" aria-label="가게 소개글 본문"></div></div>' +
      '<div class="v386EdToolbar" id="v386EdToolbar">' +
        '<button type="button" class="v386EdTool" data-v386-ed="photo" id="v386EdPhotoBtn" aria-label="사진"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8.5h3l1.4-2h7.2l1.4 2h3v10H4z"/><circle cx="12" cy="13" r="3.2"/></svg></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="font" id="v386EdFontBtn" aria-label="글꼴 · 크기"><b>T</b></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="emoji" id="v386EdEmojiBtn" aria-label="이모지"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M8.5 14.2c1 1.2 2.2 1.8 3.5 1.8s2.5-.6 3.5-1.8"/><circle cx="9" cy="10" r="0.8" fill="currentColor"/><circle cx="15" cy="10" r="0.8" fill="currentColor"/></svg></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="quote" id="v386EdQuoteBtn" aria-label="인용구"><b>❝</b></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="hr" id="v386EdHrBtn" aria-label="구분선"><b>—</b></button>' +
      '</div>' +
      '<div class="v386EdPop" id="v386EdFontPop" hidden>' +
        '<div class="v386EdPopRow"><span>글꼴</span>' +
          '<button type="button" class="v386EdPopBtn" data-v386-font="gothic">고딕</button>' +
          '<button type="button" class="v386EdPopBtn" data-v386-font="serif">명조</button>' +
          '<button type="button" class="v386EdPopBtn" data-v386-font="round">둥근</button>' +
        '</div>' +
        '<div class="v386EdPopRow"><span>크기</span>' +
          '<button type="button" class="v386EdPopBtn" data-v386-size="sm">작게</button>' +
          '<button type="button" class="v386EdPopBtn" data-v386-size="md">보통</button>' +
          '<button type="button" class="v386EdPopBtn" data-v386-size="lg">크게</button>' +
        '</div>' +
      '</div>' +
      '<div class="v386EdPop" id="v386EdEmojiPop" hidden>' +
        '<div class="v386EdEmojiGrid">' + (function () { var h = ''; for (var i = 0; i < EMOJIS.length; i++) h += '<button type="button" class="v386EdEmojiBtn" data-v386-emoji="' + EMOJIS[i] + '">' + EMOJIS[i] + '</button>'; return h; })() + '</div>' +
      '</div>' +
      '<input type="file" id="v386EdFile" accept="image/*" hidden>';
    (document.body || document.documentElement).appendChild(m);

    /* 닫기 · 임시저장 · 등록 */
    el('v386EdClose').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } close(); });
    el('v386EdDraft').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } saveDraft(); });
    el('v386EdSave').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } submit(); });

    /* 툴바 — mousedown 기본동작을 막아 본문 커서·선택을 유지 */
    var tb = el('v386EdToolbar');
    tb.addEventListener('mousedown', function (ev) { try { ev.preventDefault(); } catch (e0) { } });
    tb.addEventListener('click', function (ev) {
      try {
        var b = ev.target && ev.target.closest ? ev.target.closest('[data-v386-ed]') : null; if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        var k = b.getAttribute('data-v386-ed');
        if (k === 'photo') { saveCaret(); closePops(); var f = el('v386EdFile'); if (f) f.click(); }
        else if (k === 'font') { saveCaret(); togglePop('v386EdFontPop'); }
        else if (k === 'emoji') { saveCaret(); togglePop('v386EdEmojiPop'); }
        else if (k === 'quote') { closePops(); ST.savedRange = null; insertNodeAtCaret(quoteNode({ text: '' }), 'quote'); setDirty(true); }
        else if (k === 'hr') { closePops(); ST.savedRange = null; insertNodeAtCaret(hrNode(), 'hr'); setDirty(true); }
      } catch (e1) { }
    });

    /* 글꼴 팝오버 */
    var fp = el('v386EdFontPop');
    fp.addEventListener('mousedown', function (ev) { try { ev.preventDefault(); } catch (e0) { } });
    fp.addEventListener('click', function (ev) {
      try {
        var b = ev.target && ev.target.closest ? ev.target.closest('button') : null; if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        if (b.hasAttribute('data-v386-font')) applyFont('font', b.getAttribute('data-v386-font'));
        else if (b.hasAttribute('data-v386-size')) applyFont('size', b.getAttribute('data-v386-size'));
      } catch (e1) { }
    });

    /* 이모지 팝오버 */
    var ep = el('v386EdEmojiPop');
    ep.addEventListener('mousedown', function (ev) { try { ev.preventDefault(); } catch (e0) { } });
    ep.addEventListener('click', function (ev) {
      try {
        var b = ev.target && ev.target.closest ? ev.target.closest('[data-v386-emoji]') : null; if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        insertTextAtCaret(b.getAttribute('data-v386-emoji')); setDirty(true);
      } catch (e1) { }
    });

    /* 파일 선택 */
    el('v386EdFile').addEventListener('change', function (ev) {
      try { var f = this.files && this.files[0]; handleFile(f); } catch (e0) { }
      try { this.value = ''; } catch (e1) { }
    });

    /* 본문 — 사진 탭 → 미니 칩(크기·삭제) */
    var body = el('v386EdBody');
    body.addEventListener('click', function (ev) {
      try {
        var chip = ev.target && ev.target.closest ? ev.target.closest('[data-v386-fig]') : null;
        if (chip) {
          var fig = chip.closest('.v386EdFig'); if (!fig) return;
          ev.preventDefault(); ev.stopPropagation();
          var act = chip.getAttribute('data-v386-fig');
          if (act === 'del') {
            var nx = fig.nextElementSibling;
            var pv = fig.previousElementSibling;
            if (fig.parentNode) fig.parentNode.removeChild(fig);
            ensureTrailingP();
            if (nx && nx.nodeType === 1 && nx.isContentEditable !== false) caretIn(nx, true);
            else if (pv && pv.nodeType === 1) caretIn(pv, false);
            ST.selFig = null;
          } else if (SIZES.indexOf(act) >= 0) {
            fig.setAttribute('data-size', act);
          }
          setDirty(true);
          return;
        }
        var f2 = ev.target && ev.target.closest ? ev.target.closest('.v386EdFig') : null;
        if (f2) {
          var was = f2.classList.contains('sel');
          qsa('.v386EdFig.sel', body).forEach(function (x) { x.classList.remove('sel'); });
          if (!was) { f2.classList.add('sel'); ST.selFig = f2; } else ST.selFig = null;
        } else {
          qsa('.v386EdFig.sel', body).forEach(function (x) { x.classList.remove('sel'); });
          ST.selFig = null;
        }
      } catch (e0) { }
    });
    body.addEventListener('input', function () { setDirty(true); try { ST.savedRange = null; } catch (e0) { } });
    body.addEventListener('keydown', function (ev) {
      try {
        if (!ev || ev.key !== 'Enter' || ev.shiftKey) return;
        if (ev.target && ev.target.closest && ev.target.closest('.v386EdFig')) { ev.preventDefault(); return; }
        var blk = currentBlock();
        if (blk && /v386EdQuote/.test(blk.className || '')) {
          /* 인용구에서 Enter → 인용구 밖 새 문단 */
          ev.preventDefault();
          var np = pNode({ text: '' });
          if (blk.parentNode) blk.parentNode.insertBefore(np, blk.nextSibling);
          caretIn(np, true);
        }
      } catch (e0) { }
    });
    return m;
  }

  function editorHasFocus() {
    try { var a = document.activeElement; var m = el('v386EditorModal'); return !!(m && !m.hidden && a && m.contains(a)); } catch (e) { return false; }
  }
  function draftKey() { return LS_DRAFT + String(ST.shopId || ''); }
  function saveDraft() {
    try {
      var blocks = serializeDom();
      saveJson(draftKey(), { blocks: blocks, at: Date.now() });
      toast('임시저장했어요');
      hap(15);
      setDirty(false);
      return true;
    } catch (e) { return false; }
  }
  function submit() {
    try {
      var blocks = serializeDom();
      try { localStorage.removeItem(draftKey()); } catch (e0) { }
      var opts = ST.opts || {};
      setDirty(false);
      close();
      if (typeof opts.onSave === 'function') opts.onSave(blocks);
      return true;
    } catch (e) { return false; }
  }
  function open(opts) {
    opts = opts || {};
    injectCss();
    var m = ensureModal();
    ST.opts = opts; ST.shopId = String(opts.shopId || ''); ST.savedRange = null; ST.selFig = null; setDirty(false);
    var draft = ST.shopId ? loadJson(draftKey(), null) : null;
    var blocks = (draft && Array.isArray(draft.blocks)) ? draft.blocks : (opts.blocks || []);
    var ttl = el('v386EdTitle'); if (ttl) ttl.textContent = opts.title || '가게 소개글';
    loadBlocks(blocks);
    closePops();
    var pop = el('v386EdFontPop'); if (pop) pop.hidden = true;
    var ep = el('v386EdEmojiPop'); if (ep) ep.hidden = true;
    ST.open = true;
    m.hidden = false;
    try { var body = el('v386EdBody'); if (body) body.scrollTop = 0; var wrap = el('v386EdBodyWrap'); if (wrap) wrap.scrollTop = 0; } catch (eS) { }
    if (typeof opts.usedDraftNotice !== 'undefined' && draft) toast('임시저장한 글을 불러왔어요');
    setTimeout(function () { try { var first = el('v386EdBody').querySelector('p.v386EdP,blockquote.v386EdQuote'); if (first) caretIn(first, false); } catch (e0) { } }, 60);
    return true;
  }
  function close() {
    var m = el('v386EditorModal');
    if (m) m.hidden = true;
    ST.open = false; ST.savedRange = null; ST.selFig = null;
    closePops();
    if (ST.opts && typeof ST.opts.onClose === 'function') { try { ST.opts.onClose(); } catch (e0) { } }
    return true;
  }
  function isOpen() { var m = el('v386EditorModal'); return !!(m && !m.hidden && ST.open); }

  /* 다른 곳을 눌러도 커서 위치를 기억 */
  document.addEventListener('selectionchange', function () {
    try { if (!isOpen()) return; var body = el('v386EdBody'); if (!body) return; var sel = window.getSelection(); if (sel && sel.rangeCount && body.contains(sel.anchorNode)) ST.savedRange = sel.getRangeAt(0).cloneRange(); } catch (e) { }
  }, false);

  window.jb386Editor = {
    version: VERSION, LS_DRAFT: LS_DRAFT, EMOJIS: EMOJIS,
    open: open, close: close, isOpen: isOpen, saveDraft: saveDraft, submit: submit,
    serializeDom: serializeDom, loadBlocks: loadBlocks, insertPhotoAtCaret: insertPhotoAtCaret,
    state: function () { return ST; }, dirty: function () { return dirty; }
  };
})();
