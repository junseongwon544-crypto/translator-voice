/* =====================================================================
   v386 오너 모드 가게 소개글 — 네이버 스마트에디터 스타일 전체 화면 편집기
   modules/v386-editor.js  (v392 개편)
   ---------------------------------------------------------------------
   · #v386EditorModal — 상단 [✕ 닫기] · 블록 수(0/12) · [임시저장] · [등록]
     · 본문 #v386EdBody (contenteditable) — 글을 쓰다가 하단 [사진]을 누르면 커서 위치에 사진이 끼워지고,
       사진 아래 빈 줄을 터치하면 바로 이어서 글이 써진다.
     · 하단 툴바 4개: 사진 · T(글꼴 고딕/명조/둥근 · 크기 소/중/대) · 인용구(") · 구분선(—)   [v392: 이모지 삭제]
     · v392: 사진 탭/길게 누르기 → 사진 편집 툴바 [잘라내기(크롭)] · [크기(작게/중간/크게/가로 가득)]
             · [정렬(왼쪽/가운데/오른쪽)] · [보정(밝기/대비/채도 슬라이더 + 원본 복원)] · [삭제]
             + 귀퉁이 드래그로 사진 크기 조절(작게/중간/크게 스냅)
     · v392: 사진 다중 선택(input multiple) → 한 번에 여러 장 순서대로 삽입 · 블록 최대 12개(워커 v78 introBlocks 한도)
     · v392: 글꼴 둥근/고딕/명조를 실제로 구분되는 폰트 패밀리 + 굵기/자간으로 분기
     · v392: T 패널 우상단 닫기(X) · T 재탭/본문 바깥 탭 시 닫힘
     · v392: focus · input · visualViewport 변화 시 입력 중인 블록이 툴바·키보드·패널 위로 자동 스크롤
     · 저장 형식은 기존 introBlocks JSON 과 100% 호환 (+ photo.size 'full' · photo.align)
       {type:'text',text,font,size} · {type:'photo',url,size,align} · {type:'quote',text,font,size} · {type:'divider'}
   · index.html 무증가 — v347-gems v386-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb386Editor) return;
  var VERSION = 392;
  var LS_DRAFT = 'jb386_editor_draft_v1:';
  var FONTS = ['gothic', 'serif', 'round'];
  var SIZES = ['sm', 'md', 'lg', 'full'];
  var ALIGNS = ['left', 'center', 'right'];
  var MAX_BLOCKS = 12;
  var MAX_PHOTO_LEN = 260000;

  var ST = { open: false, shopId: '', opts: null, savedRange: null, selFig: null, photoTab: 'edit', crop: null, stage: null };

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
  function pick(v, arr, def) { v = String(v || ''); return arr.indexOf(v) >= 0 ? v : def; }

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
        '.v386EdTop{flex:none;display:flex;align-items:center;gap:6px;height:58px;padding:0 10px;border-bottom:1px solid rgba(128,128,128,.2);background:#fff}' +
        'html[data-theme="dark"] .v386EdTop{background:#16191F;border-bottom-color:#2C3342}' +
        '.v386EdX{flex:none;width:42px;height:42px;border-radius:50%;border:0;background:transparent;color:inherit;font-size:22px;font-weight:700;cursor:pointer;line-height:1}' +
        '.v386EdTitle{flex:1 1 auto;min-width:0;font-size:17px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v386EdCount{flex:none;padding:2px 8px;border-radius:999px;background:rgba(128,128,128,.14);font-size:12px;font-weight:900;color:#4B5563;white-space:nowrap}' +
        'html[data-theme="dark"] .v386EdCount{color:#CBD5E1}' +
        '.v386EdCount.full{background:#FEE2E2;color:#991B1B}' +
        'html[data-theme="dark"] .v386EdCount.full{background:#3b0a0a;color:#fecaca}' +
        '.v386EdDraftBtn{flex:none;min-height:40px;padding:0 9px;border:0;background:transparent;color:#374151;font-family:inherit;font-size:14px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v386EdDraftBtn{color:#CBD5E1}' +
        '.v386EdSaveBtn{flex:none;min-height:40px;padding:0 15px;border-radius:999px;border:0;background:#EBF3FF;color:#1D4ED8;font-family:inherit;font-size:14.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v386EdSaveBtn{background:#1E3A8A;color:#DBEAFE}' +
        '.v386EdBodyWrap{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;background:#fff}' +
        'html[data-theme="dark"] .v386EdBodyWrap{background:#16191F}' +
        '#v386EdBody{min-height:100%;padding:18px 16px 300px;outline:none;font-size:16px;line-height:1.75;word-break:break-word;caret-color:#F59E0B}' +
        '#v386EdBody .v386EdP{margin:0 0 12px;min-height:1.75em;font-size:16px;line-height:1.75}' +
        '#v386EdBody .v386EdP:empty:before{content:"내용을 입력해 주세요";color:#9AA1AB}' +
        /* v396 87번: 연속 사진 사이·사진 위/아래 빈 곳을 탭하면 텍스트 블록 삽입 + 포커스 */
        '#v386EdBody .v386EdGap{display:flex;align-items:center;justify-content:center;min-height:26px;margin:2px 0 8px;border:1.5px dashed rgba(128,128,128,.35);border-radius:8px;background:rgba(128,128,128,.04);color:#9AA1AB;font-size:11.5px;font-weight:800;cursor:text;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent}' +
        '#v386EdBody .v386EdGap span{pointer-events:none;opacity:.85}' +
        '#v386EdBody .v386EdGap:active{background:rgba(245,158,11,.14);border-color:#F59E0B;color:#B45309}' +
        'html[data-theme="dark"] #v386EdBody .v386EdGap{border-color:rgba(148,163,184,.35);color:#8C95A6}' +
        /* v392: 둥근/고딕/명조를 실제로 구분 — 폰트 패밀리 + 굵기 + 자간을 함께 분기 */
        '#v386EdBody [data-font="gothic"]{font-family:-apple-system,BlinkMacSystemFont,"Roboto","Noto Sans KR","Malgun Gothic",sans-serif;font-weight:500;letter-spacing:0}' +
        '#v386EdBody [data-font="serif"]{font-family:"Noto Serif KR","Nanum Myeongjo","Batang",Georgia,"Times New Roman",serif;font-weight:600;letter-spacing:-.1px}' +
        '#v386EdBody [data-font="round"]{font-family:"SF Pro Rounded","Noto Sans KR Round","Nanum Round","sans-serif-rounded","Trebuchet MS","Arial Rounded MT Bold",sans-serif;font-weight:800;letter-spacing:.25px;-webkit-text-stroke:.25px currentColor}' +
        '#v386EdBody [data-size="sm"]{font-size:14px}' +
        '#v386EdBody [data-size="md"]{font-size:16px}' +
        '#v386EdBody [data-size="lg"]{font-size:19px}' +
        '.v386EdQuote{margin:0 0 14px;padding:8px 0 8px 14px;border-left:3px solid #F59E0B;color:#374151;font-style:italic;min-height:1.6em;font-size:18px;line-height:1.65}' +
        'html[data-theme="dark"] .v386EdQuote{color:#D7DEE8}' +
        '.v386EdHr{position:relative;height:30px;margin:4px 0 10px;display:flex;align-items:center}' +
        '.v386EdHr span{display:block;width:100%;height:1.5px;background:rgba(128,128,128,.4)}' +
        /* v392: 사진 기본 가운데 정렬(width 100% · margin 0 auto) + border-radius 12px · 정렬/크기 분기 */
        '.v386EdFig{margin:8px auto 14px;padding:0;display:flex;flex-direction:column;align-items:center;gap:6px;position:relative;width:100%;max-width:100%}' +
        '.v386EdFig img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover;border-radius:12px;margin:0 auto}' +
        '.v386EdFig[data-size="sm"]{width:58%}' +
        '.v386EdFig[data-size="md"]{width:84%}' +
        '.v386EdFig[data-size="lg"]{width:100%}' +
        '.v386EdFig[data-size="full"]{width:calc(100% + 32px);max-width:none;margin-left:-16px;margin-right:-16px}' +
        '.v386EdFig[data-size="full"] img{border-radius:0;max-height:none}' +
        '.v386EdFig[data-align="left"]{margin-left:0;margin-right:auto}' +
        '.v386EdFig[data-align="center"]{margin-left:auto;margin-right:auto}' +
        '.v386EdFig[data-align="right"]{margin-left:auto;margin-right:0}' +
        '.v386EdFig[data-size="full"][data-align]{margin-left:-16px;margin-right:-16px;max-width:none}' +
        '.v386EdFig.sel img{outline:2.5px solid #F59E0B;outline-offset:1px}' +
        '.v386EdFig.dragging{opacity:.9}' +
        /* v397 82번: 노란 귀퉁이 핸들 ┘ 터치 영역 44×44px · touch-action:none */
        '.v386EdFigHandle{display:none;position:absolute;right:-10px;bottom:-10px;width:44px;height:44px;border-radius:50%;background:#F59E0B;border:2.5px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.3);cursor:nwse-resize;touch-action:none;-webkit-tap-highlight-color:transparent;z-index:4}' +
        '.v386EdFig.sel .v386EdFigHandle{display:block}' +
        '.v386EdFigHandle:before{content:"";position:absolute;left:14px;top:14px;width:12px;height:12px;border-right:2.5px solid #2B1D00;border-bottom:2.5px solid #2B1D00}' +
        '.v386EdFigHint{display:none;font-size:12px;font-weight:800;color:#B45309;text-align:center}' +
        '.v386EdFig.sel .v386EdFigHint{display:block}' +
        /* 하단 툴바 4개 — v396 87번: env(safe-area-inset-bottom) + 하단 패딩으로 아이콘 잘림 방지 */
        '.v386EdToolbar{flex:none;display:flex;align-items:center;justify-content:space-around;gap:2px;min-height:58px;height:auto;padding:6px 6px calc(14px + env(safe-area-inset-bottom,0px));border-top:1px solid rgba(128,128,128,.22);background:#fff;position:relative;box-sizing:border-box}' +
        'html[data-theme="dark"] .v386EdToolbar{background:#16191F;border-top-color:#2C3342}' +
        '.v386EdTool{flex:1 1 0;min-height:44px;border:0;background:transparent;color:#374151;font-family:inherit;font-size:14.5px;font-weight:800;cursor:pointer;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;gap:4px}' +
        'html[data-theme="dark"] .v386EdTool{color:#E2E8F0}' +
        '.v386EdTool.on{background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdTool.on{background:#4a3506;color:#fde68a}' +
        '.v386EdTool b{font-size:19px;font-weight:900;line-height:1}' +
        '.v386EdTool svg{width:22px;height:22px;display:block}' +
        /* T 패널 (우상단 닫기 X) */
        '.v386EdPop{position:absolute;left:8px;right:8px;bottom:calc(68px + env(safe-area-inset-bottom,0px));z-index:6;padding:12px 14px;border-radius:16px;border:1px solid rgba(128,128,128,.25);background:#fff;box-shadow:0 -6px 24px rgba(0,0,0,.16);display:flex;flex-direction:column;gap:10px}' +
        'html[data-theme="dark"] .v386EdPop{background:#1C2028;border-color:#3B4354}' +
        '.v386EdPop[hidden]{display:none!important}' +
        '.v386EdPopX{position:absolute;right:8px;top:8px;width:32px;height:32px;border-radius:50%;border:0;background:rgba(128,128,128,.16);color:inherit;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;line-height:1;z-index:2}' +
        '.v386EdPopRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding-right:30px}' +
        '.v386EdPopRow>span{flex:0 0 44px;font-size:12.5px;font-weight:800;color:#6B7280}' +
        '.v386EdPopBtn{min-height:38px;padding:0 13px;border-radius:10px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800;cursor:pointer}' +
        '.v386EdPopBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdPopBtn.on{background:#4a3506;color:#fde68a}' +
        /* 사진 편집 툴바 (편집 | 보정) */
        '.v386EdPhotoBar{position:absolute;left:8px;right:8px;bottom:calc(68px + env(safe-area-inset-bottom,0px));z-index:7;padding:10px 12px 12px;border-radius:16px;border:1px solid rgba(128,128,128,.25);background:#fff;box-shadow:0 -6px 24px rgba(0,0,0,.18);display:flex;flex-direction:column;gap:9px;max-height:56dvh;overflow-y:auto}' +
        'html[data-theme="dark"] .v386EdPhotoBar{background:#1C2028;border-color:#3B4354}' +
        '.v386EdPhotoBar[hidden]{display:none!important}' +
        '.v386EdPbHead{display:flex;align-items:center;gap:6px}' +
        '.v386EdPbHead b{flex:1;font-size:14.5px;font-weight:900}' +
        '.v386EdPbX{width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.16);color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;line-height:1}' +
        '.v386EdPbTabs{display:flex;gap:6px}' +
        '.v386EdPbTab{flex:1 1 0;min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.3);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v386EdPbTab.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdPbTab.on{background:#4a3506;color:#fde68a}' +
        '.v386EdPbPane{display:flex;flex-direction:column;gap:8px}' +
        '.v386EdPbPane[hidden]{display:none!important}' +
        '.v386EdPbRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '.v386EdPbRow>span{flex:0 0 44px;font-size:12.5px;font-weight:800;color:#6B7280}' +
        '.v386EdPbRow .v386EdPopBtn{flex:1 1 auto;min-height:36px;padding:0 6px;font-size:12.5px;white-space:nowrap}' +
        '.v386EdPbRow .v386EdPopBtn.on{border-color:#F59E0B;background:#FFF7D6;color:#7C4A03}' +
        'html[data-theme="dark"] .v386EdPbRow .v386EdPopBtn.on{background:#4a3506;color:#fde68a}' +
        '.v386EdDelWide{border-color:#DC2626!important;color:#991B1B!important;background:transparent}' +
        'html[data-theme="dark"] .v386EdDelWide{color:#FCA5A5!important}' +
        '.v386EdAdjRow{display:flex;align-items:center;gap:8px}' +
        '.v386EdAdjRow>span{flex:0 0 44px;font-size:12.5px;font-weight:800;color:#6B7280}' +
        '.v386EdAdjRow input[type="range"]{flex:1 1 auto;min-width:0;accent-color:#F59E0B;height:28px}' +
        '.v386EdAdjRow em{flex:0 0 48px;font-style:normal;font-size:12.5px;font-weight:900;text-align:right}' +
        '.v386EdAdjBtns{display:flex;gap:6px}' +
        '.v386EdAdjBtns .v386EdPopBtn{flex:1 1 0}' +
        /* 크롭 창 */
        '#v386EdCropModal{position:fixed;inset:0;z-index:100090;display:flex;flex-direction:column;background:rgba(10,12,16,.94);color:#fff;font-family:-apple-system,BlinkMacSystemFont,"Roboto","Noto Sans KR",sans-serif}' +
        '#v386EdCropModal[hidden]{display:none!important}' +
        '.v386EdCropTop{flex:none;display:flex;align-items:center;gap:8px;height:56px;padding:0 12px}' +
        '.v386EdCropTop b{flex:1;font-size:16px;font-weight:900}' +
        '.v386EdCropBtn{min-height:40px;padding:0 14px;border-radius:12px;border:1.5px solid rgba(255,255,255,.35);background:transparent;color:#fff;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v386EdCropBtn.pri{border-color:#F59E0B;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00}' +
        '.v386EdCropStageWrap{flex:1 1 auto;min-height:0;display:flex;align-items:center;justify-content:center;padding:10px 12px 24px}' +
        '.v386EdCropStage{position:relative;display:inline-block;max-width:100%;max-height:100%;line-height:0;touch-action:none;user-select:none;-webkit-user-select:none}' +
        '.v386EdCropStage img{display:block;max-width:100%;max-height:72dvh;width:auto;height:auto;pointer-events:none}' +
        '#v386EdCropBox{position:absolute;left:10%;top:10%;width:80%;height:80%;border:2px solid #FFD43B;box-shadow:0 0 0 9999px rgba(0,0,0,.55);cursor:move;touch-action:none}' +
        '.v386EdCropH{position:absolute;width:26px;height:26px;background:#FFD43B;border:2px solid #2B1D00;border-radius:50%;touch-action:none}' +
        '.v386EdCropH[data-h="nw"]{left:-13px;top:-13px}.v386EdCropH[data-h="ne"]{right:-13px;top:-13px}.v386EdCropH[data-h="sw"]{left:-13px;bottom:-13px}.v386EdCropH[data-h="se"]{right:-13px;bottom:-13px}' +
        '.v386EdCropNote{flex:none;padding:0 14px 16px;text-align:center;font-size:12.5px;font-weight:700;opacity:.85}' +
        '.v392ImgFilterHint{font-size:12px;font-weight:800;color:#B45309;text-align:center}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  DOM 조각
   * ------------------------------------------------------------------ */
  function pNode(b) {
    var p = document.createElement('p');
    p.className = 'v386EdP';
    p.setAttribute('data-font', pick(b && b.font, FONTS, 'gothic'));
    p.setAttribute('data-size', b && b.size === 'sm' ? 'sm' : (b && b.size === 'lg' ? 'lg' : 'md'));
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
    q.setAttribute('data-font', b && b.font ? pick(b.font, FONTS, 'serif') : 'serif');
    q.setAttribute('data-size', b && b.size ? pick(b.size, ['sm', 'md', 'lg'], 'lg') : 'lg');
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
  function figNode(url, size, align) {
    var f = document.createElement('figure');
    f.className = 'v386EdFig';
    f.setAttribute('contenteditable', 'false');
    f.setAttribute('data-size', pick(size, SIZES, 'md'));
    f.setAttribute('data-align', pick(align, ALIGNS, 'center'));
    f._origUrl = String(url || '');
    f._adj = { b: 100, c: 100, s: 100 };
    f._baked = false;
    var rmuUrl386 = url; try { if (typeof window.v398ResolveMediaUrl === 'function') rmuUrl386 = window.v398ResolveMediaUrl(url); } catch (eRM386) { }
    f.innerHTML = '<img src="' + esc(rmuUrl386) + '" alt="소개 사진" draggable="false" onerror="try{window.v398ImgErr(this)}catch(e){}">' +
      '<span class="v386EdFigHint">사진을 누르면 편집 툴바 · 귀퉁이를 끌어 크기 조절</span>' +
      '<span class="v386EdFigHandle" data-v386-handle="1" aria-hidden="true"></span>';
    return f;
  }
  function blockCount() { var body = el('v386EdBody'); if (!body) return 0; var n = 0; for (var i = 0; i < body.children.length; i++) { if (!(body.children[i].classList && body.children[i].classList.contains('v386EdGap'))) n++; } return n; }
  /* v396 87번: 사진 사이/위/아래 탭하면 글 쓰기 — 빈 곳에만 슬림 삽입 영역(26px) 표시 */
  function isPhotoNode(n) { return !!(n && n.nodeType === 1 && String(n.className || '').indexOf('v386EdFig') >= 0); }
  function isGapNode(n) { return !!(n && n.nodeType === 1 && String(n.className || '').indexOf('v386EdGap') >= 0); }
  function gapNode() {
    var d = document.createElement('div');
    d.className = 'v386EdGap'; d.setAttribute('contenteditable', 'false'); d.setAttribute('data-v386-gap', '1');
    d.setAttribute('role', 'button'); d.setAttribute('aria-label', '여기에 글 쓰기');
    d.innerHTML = '<span>+ 글 쓰기</span>';
    return d;
  }
  var gapSyncT = 0;
  function syncGapZones() {
    try {
      var body = el('v386EdBody'); if (!body) return;
      var gs = qsa('.v386EdGap', body);
      for (var i = 0; i < gs.length; i++) {
        var g = gs[i]; var p = g.previousElementSibling, n = g.nextElementSibling;
        var keep = (isPhotoNode(n) && (!p || isPhotoNode(p) || isGapNode(p))) || (isPhotoNode(p) && (!n || isPhotoNode(n) || isGapNode(n)));
        if (!keep && g.parentNode) g.parentNode.removeChild(g);
      }
      var kids = Array.prototype.slice.call(body.children);
      for (var k = 0; k < kids.length; k++) {
        var ph = kids[k]; if (!isPhotoNode(ph)) continue;
        var pv = ph.previousElementSibling;
        if (!pv || isPhotoNode(pv)) { if (!isGapNode(pv)) body.insertBefore(gapNode(), ph); }
        var nx = ph.nextElementSibling;
        if (!nx || isPhotoNode(nx)) { if (!isGapNode(nx)) body.insertBefore(gapNode(), nx || null); }
      }
    } catch (e) { }
  }
  function scheduleGapSync(ms) {
    try { if (gapSyncT) clearTimeout(gapSyncT); } catch (e0) { }
    gapSyncT = setTimeout(function () { gapSyncT = 0; try { syncGapZones(); } catch (e1) { } }, ms || 40);
  }
  function insertTextFromGap(g) {
    if (!g || !g.parentNode) return null;
    if (blockCount() >= MAX_BLOCKS) { toast('소개글은 최대 ' + MAX_BLOCKS + '개 블록까지 넣을 수 있어요'); return null; }
    var p = pNode({ text: '' });
    g.parentNode.replaceChild(p, g);
    setDirty(true); updateCount();
    caretIn(p, true);
    try { syncGapZones(); } catch (e0) { }
    try { setTimeout(function () { try { p.focus(); caretIn(p, true); } catch (e1) { } }, 20); } catch (e2) { }
    scheduleScroll(80);
    return p;
  }
  function updateCount() {
    var c = el('v386EdCount'); if (!c) return;
    var n = blockCount();
    c.textContent = n + '/' + MAX_BLOCKS;
    c.className = 'v386EdCount' + (n >= MAX_BLOCKS ? ' full' : '');
  }
  function canAddBlock() {
    if (blockCount() >= MAX_BLOCKS) { toast('소개글은 최대 ' + MAX_BLOCKS + '개 블록까지 넣을 수 있어요 (사진·글·인용구·구분선 합계)'); return false; }
    return true;
  }
  function loadBlocks(blocks) {
    var body = el('v386EdBody'); if (!body) return;
    body.innerHTML = '';
    var arr = Array.isArray(blocks) ? blocks : [];
    var used = 0;
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i]; if (!b || typeof b !== 'object') continue;
      if (b.type === 'photo') { if (b.url && used < MAX_BLOCKS) { body.appendChild(figNode(String(b.url), String(b.size || 'md'), String(b.align || 'center'))); used++; } }
      else if (b.type === 'quote') { if (String(b.text || '').trim() && used < MAX_BLOCKS) { body.appendChild(quoteNode({ text: String(b.text), font: b.font || 'serif', size: b.size || 'lg' })); used++; } }
      else if (b.type === 'divider') { if (used < MAX_BLOCKS) { body.appendChild(hrNode()); used++; } }
      else if (String(b.text || '').trim()) { if (used < MAX_BLOCKS) { body.appendChild(pNode({ text: String(b.text), font: b.font || 'gothic', size: b.size || 'md' })); used++; } }
    }
    if (!body.lastElementChild || !(body.lastElementChild.classList && body.lastElementChild.classList.contains('v386EdP'))) {
      if (blockCount() < MAX_BLOCKS) body.appendChild(pNode({ text: '' }));
    }
    try { syncGapZones(); } catch (eG0) { }
    updateCount();
  }
  function ensureTrailingP() {
    var body = el('v386EdBody'); if (!body) return null;
    var last = body.lastElementChild;
    if (!last || !(last.classList && last.classList.contains('v386EdP'))) {
      if (blockCount() >= MAX_BLOCKS) return last;
      var p = pNode({ text: '' });
      body.appendChild(p);
      updateCount();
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
    return null;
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
    var after = document.createRange();
    after.setStart(range.startContainer, range.startOffset);
    after.setEnd(block, block.childNodes.length);
    return after.extractContents();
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
        if (blockCount() < MAX_BLOCKS) { nextP = pNode({ text: '' }); body.appendChild(nextP); }
      }
    }
    /* 초과 블록 정리 — 빈 문단이 12개를 넘어가지 않게 */
    while (body.children.length > MAX_BLOCKS) {
      var last = body.lastElementChild;
      if (last && last.classList && last.classList.contains('v386EdP') && !String(last.textContent || '').trim()) { body.removeChild(last); continue; }
      break;
    }
    ensureTrailingP();
    updateCount();
    ST.savedRange = null;
    if (afterKind === 'quote') { caretIn(node, true); return node; }
    if (nextP) caretIn(nextP, true);
    return nextP;
  }
  function insertPhotoAtCaret(url) {
    if (!canAddBlock()) return null;
    var fig = figNode(url, 'md', 'center');
    var res = insertNodeAtCaret(fig, 'photo');
    selectFig(fig, false);
    try { syncGapZones(); } catch (eG1) { }
    updateCount();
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
      updateCount();
      return ok;
    } catch (e) { return false; }
  }

  /* ------------------------------------------------------------------ *
   *  사진 축소 (dataURL · 260KB 이하)
   * ------------------------------------------------------------------ */
  function encodeCanvas(cv, tries, cb) {
    var last = '';
    for (var i = 0; i < tries.length; i++) {
      try { last = cv.toDataURL('image/jpeg', tries[i]); if (last.length <= MAX_PHOTO_LEN) { cb(last); return; } } catch (e0) { }
    }
    cb(last || '');
  }
  function fileToDataUrl(file, cb) {
    try {
      var fr = new FileReader();
      fr.onload = function () {
        var img = new Image();
        img.onload = function () {
          var tries = [0.74, 0.64, 0.56, 0.48, 0.42];
          var dims = [[960, 0], [820, 0], [700, 0], [580, 0]];
          var n = 0;
          function attempt() {
            if (n >= dims.length) { cb(''); return; }
            var md = dims[n++][0];
            var sc = Math.min(1, md / Math.max(img.width || md, img.height || md));
            var w = Math.max(1, Math.round((img.width || md) * sc)), hh = Math.max(1, Math.round((img.height || md) * sc));
            try {
              var cv = document.createElement('canvas'); cv.width = w; cv.height = hh;
              cv.getContext('2d').drawImage(img, 0, 0, w, hh);
              encodeCanvas(cv, tries, function (u) {
                if (u && u.length <= MAX_PHOTO_LEN) cb(u); else attempt();
              });
            } catch (e0) { attempt(); }
          }
          attempt();
        };
        img.onerror = function () { cb(''); };
        img.src = fr.result;
      };
      fr.onerror = function () { cb(''); };
      fr.readAsDataURL(file);
    } catch (e) { cb(''); }
  }
  /* 파일 선택 — v392(4): 한 번에 여러 장 선택(multiple) → 순서대로 삽입
     v396 78번: 에디터 사진도 긴 변 1600px WebP/JPEG → 순차 POST /owner/media(R2) · 실패 시 기존 압축 dataURL 폴백 + 안내 */
  function fileToR2DataUrl(file, cb) {
    try {
      var fr = new FileReader();
      fr.onload = function () {
        var img = new Image();
        img.onload = function () {
          var useW = false; try { var t0 = document.createElement('canvas'); t0.width = 2; t0.height = 2; useW = t0.toDataURL('image/webp', 0.8).indexOf('data:image/webp') === 0; } catch (eW0) { useW = false; }
          var mime = useW ? 'image/webp' : 'image/jpeg';
          var tries = useW ? [[1600, 0.88], [1600, 0.85], [1440, 0.84], [1280, 0.82], [1080, 0.8]] : [[1600, 0.88], [1600, 0.85], [1440, 0.84], [1280, 0.82], [1080, 0.8]];
          var last = '';
          for (var i = 0; i < tries.length; i++) {
            var md = tries[i][0], q = tries[i][1];
            var sc = Math.min(1, md / Math.max(img.width || md, img.height || md));
            var w = Math.max(1, Math.round((img.width || md) * sc)), hh = Math.max(1, Math.round((img.height || md) * sc));
            try {
              var cv = document.createElement('canvas'); cv.width = w; cv.height = hh;
              cv.getContext('2d').drawImage(img, 0, 0, w, hh);
              last = cv.toDataURL(mime, q);
              if (last.length * 0.75 <= 2500000) { cb({ dataUrl: last, mime: mime }); return; }
            } catch (e0) { }
          }
          if (last) cb({ dataUrl: last, mime: last.indexOf('data:image/webp') === 0 ? 'image/webp' : 'image/jpeg' }); else cb(null);
        };
        img.onerror = function () { cb(null); };
        img.src = fr.result;
      };
      fr.onerror = function () { cb(null); };
      fr.readAsDataURL(file);
    } catch (e1) { cb(null); }
  }
  function uploadEditorMedia(dataUrl, meta, cb) {
    try {
      if (!ST.shopId || !window.jb381 || !jb381.api || typeof jb381.api.ownerMediaUpload !== 'function') { cb(null); return; }
      jb381.api.ownerMediaUpload(ST.shopId, dataUrl, meta || {}).then(function (r) { cb(r && r.ok && r.url ? String(r.url) : null); }, function () { cb(null); });
    } catch (e) { cb(null); }
  }
  function handleFiles(fileList) {
    var files = Array.prototype.slice.call(fileList || []);
    if (!files.length) return;
    var idx = 0, total = files.length;
    function next() {
      if (idx >= files.length) { updateCount(); return; }
      if (blockCount() >= MAX_BLOCKS - 1) { toast('소개글은 최대 ' + MAX_BLOCKS + '개 블록까지 넣을 수 있어요 · 사진을 더 넣을 자리가 없어요'); return; }
      var file = files[idx++]; var n = idx;
      try { toast('사진 올리는 중 ' + n + '/' + total + '…'); } catch (eT) { }
      function legacy(sayErr) {
        fileToDataUrl(file, function (url) {
          if (url && url.indexOf('data:image/') === 0 && url.length <= MAX_PHOTO_LEN) {
            insertPhotoAtCaret(url); setDirty(true);
            if (sayErr) toast('R2 업로드에 실패해 기존 압축 사진으로 넣었어요');
          } else toast('사진을 줄이지 못했어요 — 다른 사진으로 다시 시도해 주세요');
          setTimeout(next, 10);
        });
      }
      fileToR2DataUrl(file, function (enc) {
        if (!enc || !enc.dataUrl) { legacy(false); return; }
        uploadEditorMedia(enc.dataUrl, { mime: enc.mime, kind: 'photo', name: file.name || '' }, function (url) {
          if (url) { insertPhotoAtCaret(url); setDirty(true); setTimeout(next, 10); return; }
          legacy(true);
        });
      });
    }
    next();
  }

  /* ------------------------------------------------------------------ *
   *  사진 편집 — 선택 · 크기/정렬 · 크롭 · 보정(bake) · 귀퉁이 드래그
   * ------------------------------------------------------------------ */
  function selectFig(fig, openBar) {
    var body = el('v386EdBody');
    qsa('.v386EdFig.sel', body).forEach(function (x) { if (x !== fig) x.classList.remove('sel'); });
    if (!fig) { ST.selFig = null; hidePhotoBar(); return; }
    fig.classList.add('sel'); ST.selFig = fig;
    syncPhotoBar();
    if (openBar) showPhotoBar();
  }
  function hidePhotoBar() { var b = el('v386EdPhotoBar'); if (b) b.hidden = true; closePops(); }
  function showPhotoBar() {
    var b = el('v386EdPhotoBar'); if (!b) return;
    closePops(); b.hidden = false; syncPhotoBar(); scrollActiveIntoView();
  }
  function syncPhotoBar() {
    var fig = ST.selFig; if (!fig) return;
    var bar = el('v386EdPhotoBar'); if (!bar || bar.hidden) return;
    var sz = pick(fig.getAttribute('data-size'), SIZES, 'md'), al = pick(fig.getAttribute('data-align'), ALIGNS, 'center');
    qsa('[data-v386-size]', bar).forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-v386-size') === sz); });
    qsa('[data-v386-align]', bar).forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-v386-align') === al); });
    qsa('[data-v386-pbtab]', bar).forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-v386-pbtab') === ST.photoTab); });
    var pe = el('v386EdPbEdit'), pa = el('v386EdPbAdjust');
    if (pe) pe.hidden = ST.photoTab !== 'edit';
    if (pa) pa.hidden = ST.photoTab !== 'adjust';
    var adj = fig._adj || { b: 100, c: 100, s: 100 };
    var sb = el('v386EdAdjB'), sc = el('v386EdAdjC'), ss = el('v386EdAdjS');
    if (sb) sb.value = String(adj.b); if (sc) sc.value = String(adj.c); if (ss) ss.value = String(adj.s);
    var lb = el('v386EdAdjBv'), lc = el('v386EdAdjCv'), ls = el('v386EdAdjSv');
    if (lb) lb.textContent = adj.b + '%'; if (lc) lc.textContent = adj.c + '%'; if (ls) ls.textContent = adj.s + '%';
  }
  function applyFigFilter(fig) {
    try {
      var img = fig.querySelector('img'); if (!img) return;
      var a = fig._adj || { b: 100, c: 100, s: 100 };
      if (a.b === 100 && a.c === 100 && a.s === 100) img.style.filter = '';
      else img.style.filter = 'brightness(' + a.b + '%) contrast(' + a.c + '%) saturate(' + a.s + '%)';
    } catch (e) { }
  }
  /* 보정값을 실제 dataURL 에 구워 넣기(bake) — 유저 폰에서도 똑같이 보인다 */
  function bakeFig(fig) {
    try {
      var img = fig.querySelector('img'); if (!img) return false;
      var a = fig._adj || { b: 100, c: 100, s: 100 };
      if (!a.b && !a.c && !a.s) return false;
      if (a.b === 100 && a.c === 100 && a.s === 100) return false;
      var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
      if (!w || !h) return false;
      var maxD = 960, sc = Math.min(1, maxD / Math.max(w, h));
      var cv = document.createElement('canvas'); cv.width = Math.max(1, Math.round(w * sc)); cv.height = Math.max(1, Math.round(h * sc));
      var cx = cv.getContext('2d');
      cx.filter = 'brightness(' + a.b + '%) contrast(' + a.c + '%) saturate(' + a.s + '%)';
      cx.drawImage(img, 0, 0, cv.width, cv.height);
      var out = '';
      var tries = [0.82, 0.72, 0.62, 0.52, 0.44];
      for (var i = 0; i < tries.length; i++) {
        try { out = cv.toDataURL('image/jpeg', tries[i]); if (out.length <= MAX_PHOTO_LEN) break; } catch (e1) { out = ''; }
      }
      if (out && out.indexOf('data:image/') === 0 && out.length <= MAX_PHOTO_LEN) {
        img.style.filter = ''; img.src = out; fig._baked = true; return true;
      }
    } catch (e) { }
    return false;
  }
  /* 현재 사진(보정 반영)을 dataURL 로 만들어 돌려준다 — 크롭용 */
  function currentBakedUrl(fig, cb) {
    try {
      var img = fig.querySelector('img');
      var a = fig._adj || { b: 100, c: 100, s: 100 };
      var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
      if (!w || !h) { cb(fig._origUrl || img.src, w, h); return; }
      var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
      var cx = cv.getContext('2d');
      if (a.b !== 100 || a.c !== 100 || a.s !== 100) cx.filter = 'brightness(' + a.b + '%) contrast(' + a.c + '%) saturate(' + a.s + '%)';
      cx.drawImage(img, 0, 0, w, h);
      var out = ''; var tries = [0.82, 0.72, 0.62, 0.52, 0.44];
      for (var i = 0; i < tries.length; i++) { try { out = cv.toDataURL('image/jpeg', tries[i]); if (out.length <= MAX_PHOTO_LEN) break; } catch (e1) { out = ''; } }
      cb((out && out.indexOf('data:image/') === 0) ? out : (fig._origUrl || img.src), w, h);
    } catch (e) { cb(fig._origUrl || '', 0, 0); }
  }
  /* --- 크롭 창 --- */
  function openCropModal() {
    var fig = ST.selFig; if (!fig) return;
    hidePhotoBar();
    currentBakedUrl(fig, function (dataUrl, w, h) {
      if (!dataUrl) { toast('사진을 불러오지 못했어요'); return; }
      var m = el('v386EdCropModal'); if (!m) return;
      var img = el('v386EdCropImg'); if (img) img.src = dataUrl;
      ST.crop = { fig: fig, url: dataUrl, x: 10, y: 10, w: 80, h: 80, drag: null };
      paintCropBox();
      m.hidden = false;
      scrollActiveIntoView();
    });
  }
  function paintCropBox() {
    var box = el('v386EdCropBox'); var c = ST.crop; if (!box || !c) return;
    box.style.left = c.x + '%'; box.style.top = c.y + '%'; box.style.width = c.w + '%'; box.style.height = c.h + '%';
  }
  function closeCropModal() {
    var m = el('v386EdCropModal'); if (m) m.hidden = true;
    ST.crop = null;
  }
  function applyCrop() {
    var c = ST.crop; if (!c || !c.fig) { closeCropModal(); return; }
    var img = el('v386EdCropImg'); if (!img) { closeCropModal(); return; }
    try {
      var nw = img.naturalWidth || img.width, nh = img.naturalHeight || img.height;
      var sx = Math.round(nw * c.x / 100), sy = Math.round(nh * c.y / 100), sw = Math.max(8, Math.round(nw * c.w / 100)), sh = Math.max(8, Math.round(nh * c.h / 100));
      var maxD = 960, sc = Math.min(1, maxD / Math.max(sw, sh));
      var cv = document.createElement('canvas'); cv.width = Math.max(1, Math.round(sw * sc)); cv.height = Math.max(1, Math.round(sh * sc));
      cv.getContext('2d').drawImage(img, sx, sy, sw, sh, 0, 0, cv.width, cv.height);
      var out = ''; var tries = [0.82, 0.72, 0.62, 0.52, 0.44];
      for (var i = 0; i < tries.length; i++) { try { out = cv.toDataURL('image/jpeg', tries[i]); if (out.length <= MAX_PHOTO_LEN) break; } catch (e1) { out = ''; } }
      if (out && out.indexOf('data:image/') === 0 && out.length <= MAX_PHOTO_LEN) {
        var fig = c.fig; var fim = fig.querySelector('img');
        if (fim) { fim.src = out; fim.style.filter = ''; }
        fig._origUrl = out; fig._adj = { b: 100, c: 100, s: 100 }; fig._baked = false;
        setDirty(true); toast('사진을 잘라냈어요'); hap(15);
        closeCropModal(); selectFig(fig, true);
      } else toast('잘라낸 사진을 저장하지 못했어요 — 조금 더 작게 잘라 주세요');
    } catch (e) { toast('사진을 자르지 못했어요'); }
  }
  function bindCropDrag() {
    var stage = el('v386EdCropStage'), box = el('v386EdCropBox');
    if (!stage || !box) return;
    function pos(ev) {
      var r = stage.getBoundingClientRect();
      var t = (ev.touches && ev.touches[0]) || (ev.changedTouches && ev.changedTouches[0]) || ev;
      var x = (t.clientX - r.left) / r.width * 100, y = (t.clientY - r.top) / r.height * 100;
      return { x: Math.max(0, Math.min(100, x)), y: Math.max(0, Math.min(100, y)) };
    }
    function start(kind, ev) {
      if (!ST.crop) return;
      ev.preventDefault(); ev.stopPropagation();
      var p = pos(ev);
      ST.crop.drag = { kind: kind, px: p.x, py: p.y, x: ST.crop.x, y: ST.crop.y, w: ST.crop.w, h: ST.crop.h };
    }
    function move(ev) {
      var d = ST.crop && ST.crop.drag; if (!d) return;
      ev.preventDefault();
      var p = pos(ev); var dx = p.x - d.px, dy = p.y - d.py;
      var c = ST.crop; var min = 12;
      if (d.kind === 'move') {
        c.x = Math.max(0, Math.min(100 - c.w, d.x + dx));
        c.y = Math.max(0, Math.min(100 - c.h, d.y + dy));
      } else {
        var left = d.x, top = d.y, right = d.x + d.w, bottom = d.y + d.h;
        if (d.kind.indexOf('w') >= 0) left = Math.max(0, Math.min(right - min, d.x + dx));
        if (d.kind.indexOf('e') >= 0) right = Math.min(100, Math.max(left + min, d.x + d.w + dx));
        if (d.kind.indexOf('n') >= 0) top = Math.max(0, Math.min(bottom - min, d.y + dy));
        if (d.kind.indexOf('s') >= 0) bottom = Math.min(100, Math.max(top + min, d.y + d.h + dy));
        c.x = left; c.y = top; c.w = right - left; c.h = bottom - top;
      }
      paintCropBox();
    }
    function end() { if (ST.crop) ST.crop.drag = null; }
    box.addEventListener('mousedown', function (ev) { if (ev.target && ev.target.getAttribute && ev.target.getAttribute('data-h')) return; start('move', ev); });
    box.addEventListener('touchstart', function (ev) { if (ev.target && ev.target.getAttribute && ev.target.getAttribute('data-h')) return; start('move', ev); }, { passive: false });
    qsa('.v386EdCropH', stage).forEach(function (h) {
      var kind = String(h.getAttribute('data-h') || 'se');
      h.addEventListener('mousedown', function (ev) { start(kind, ev); });
      h.addEventListener('touchstart', function (ev) { start(kind, ev); }, { passive: false });
    });
    document.addEventListener('mousemove', move, false);
    document.addEventListener('touchmove', move, { passive: false });
    document.addEventListener('mouseup', end, false);
    document.addEventListener('touchend', end, false);
    document.addEventListener('touchcancel', end, false);
  }
  /* --- 귀뚱이 드래그 크기 조절 --- */
  function bindFigHandle(fig) {
    var h = fig.querySelector('[data-v386-handle]'); if (!h) return;
    function down(ev) {
      ev.preventDefault(); ev.stopPropagation();
      var body = el('v386EdBody'); if (!body) return;
      var bw = body.clientWidth - 32; if (!(bw > 0)) bw = 320;
      var startX = (ev.touches && ev.touches[0] ? ev.touches[0].clientX : ev.clientX);
      var startW = fig.getBoundingClientRect().width;
      var moved = false;
      function mv(e2) {
        e2.preventDefault();
        var x = (e2.touches && e2.touches[0] ? e2.touches[0].clientX : e2.clientX);
        var nw = Math.max(70, Math.min(bw, startW + (x - startX)));
        fig.style.width = Math.round(nw) + 'px';
        fig.setAttribute('data-size', 'custom');
        fig.classList.add('dragging'); moved = true;
      }
      function up() {
        document.removeEventListener('mousemove', mv, false); document.removeEventListener('touchmove', mv);
        document.removeEventListener('mouseup', up, false); document.removeEventListener('touchend', up);
        fig.classList.remove('dragging');
        if (!moved) return;
        var rat = fig.getBoundingClientRect().width / bw * 100;
        fig.style.width = '';
        var snap = rat < 70 ? 'sm' : (rat < 94 ? 'md' : 'lg');
        fig.setAttribute('data-size', snap);
        setDirty(true); syncPhotoBar(); scrollActiveIntoView();
      }
      document.addEventListener('mousemove', mv, false); document.addEventListener('touchmove', mv, { passive: false });
      document.addEventListener('mouseup', up, false); document.addEventListener('touchend', up);
    }
    h.addEventListener('mousedown', down);
    h.addEventListener('touchstart', down, { passive: false });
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
      if (cls.indexOf('v386EdGap') >= 0) continue;
      if (cls.indexOf('v386EdFig') >= 0) {
        try { if (n._adj && (n._adj.b !== 100 || n._adj.c !== 100 || n._adj.s !== 100)) bakeFig(n); } catch (eB0) { }
        var img = n.querySelector('img'); var src = img ? String(img.getAttribute('src') || '') : '';
        if (src) out.push({ type: 'photo', url: src, size: pick(n.getAttribute('data-size'), SIZES, 'md'), align: pick(n.getAttribute('data-align'), ALIGNS, 'center') });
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
  function closePops() {
    ['v386EdFontPop'].forEach(function (x) { var p = el(x); if (p) p.hidden = true; });
    var btn = el('v386EdFontBtn'); if (btn) btn.classList.remove('on');
  }
  function toggleFontPop() {
    var pop = el('v386EdFontPop'); if (!pop) return;
    var wasHidden = pop.hidden;
    closePops();
    pop.hidden = !wasHidden;
    var btn = el('v386EdFontBtn'); if (btn) btn.classList.toggle('on', !pop.hidden);
    if (!pop.hidden) { syncFontPop(); scrollActiveIntoView(); }
  }
  function applyFont(kind, val) {
    var blks = selectedBlocks();
    for (var i = 0; i < blks.length; i++) blks[i].setAttribute(kind === 'font' ? 'data-font' : 'data-size', val);
    syncFontPop();
    setDirty(true);
    scrollActiveIntoView();
  }

  /* ------------------------------------------------------------------ *
   *  키보드·패널 자동 스크롤
   * ------------------------------------------------------------------ */
  function scrollActiveIntoView() {
    try {
      if (!isOpen()) return;
      var blk0 = currentBlock() || (ST.selFig || ensureTrailingP());
      var wrap = el('v386EdBodyWrap');
      if (!wrap) { if (blk0 && blk0.scrollIntoView) blk0.scrollIntoView({ block: 'center' }); return; }
      var blk = blk0;
      if (!blk || !blk.getBoundingClientRect) return;
      var vv = window.visualViewport;
      var kb = vv ? Math.max(0, window.innerHeight - vv.height - (vv.offsetTop || 0)) : 0;
      var popOpen = el('v386EdFontPop') && !el('v386EdFontPop').hidden;
      var barOpen = el('v386EdPhotoBar') && !el('v386EdPhotoBar').hidden;
      var extra = (kb > 80 ? kb : 0) + (popOpen ? 170 : 0) + (barOpen ? 260 : 0);
      var wr = wrap.getBoundingClientRect(), br = blk.getBoundingClientRect();
      var top = wr.top + 10, bottom = wr.bottom - extra - 14;
      if (br.bottom > bottom) wrap.scrollTop += (br.bottom - bottom + 28);
      else if (br.top < top) wrap.scrollTop -= (top - br.top + 20);
    } catch (e) { }
  }
  var scrollT = 0;
  function scheduleScroll(ms) {
    try { if (scrollT) clearTimeout(scrollT); } catch (e0) { }
    scrollT = setTimeout(function () { scrollT = 0; scrollActiveIntoView(); }, ms || 90);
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
        '<span class="v386EdCount" id="v386EdCount" aria-label="소개글 블록 최대 12개" title="소개글 블록 최대 12개">0/12</span>' +
        '<button type="button" class="v386EdDraftBtn" id="v386EdDraft">임시저장</button>' +
        '<button type="button" class="v386EdSaveBtn" id="v386EdSave">등록</button>' +
      '</div>' +
      '<div class="v386EdBodyWrap" id="v386EdBodyWrap"><div id="v386EdBody" contenteditable="true" spellcheck="false" role="textbox" aria-multiline="true" aria-label="가게 소개글 본문"></div></div>' +
      /* v392 73번(7): 하단 툴바는 사진 · T · 인용구 · 구분선 4개만 (이모지 삭제) */
      '<div class="v386EdToolbar" id="v386EdToolbar">' +
        '<button type="button" class="v386EdTool" data-v386-ed="photo" id="v386EdPhotoBtn" aria-label="사진"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8.5h3l1.4-2h7.2l1.4 2h3v10H4z"/><circle cx="12" cy="13" r="3.2"/></svg></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="font" id="v386EdFontBtn" aria-label="글꼴 · 크기"><b>T</b></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="quote" id="v386EdQuoteBtn" aria-label="인용구"><b>❝</b></button>' +
        '<button type="button" class="v386EdTool" data-v386-ed="hr" id="v386EdHrBtn" aria-label="구분선"><b>—</b></button>' +
      '</div>' +
      /* T 패널 — 우상단 닫기 X (v392 73번 6) */
      '<div class="v386EdPop" id="v386EdFontPop" hidden>' +
        '<button type="button" class="v386EdPopX" id="v386EdFontPopX" aria-label="글꼴 패널 닫기">✕</button>' +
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
      /* v392 73번(1)(5): 사진 편집 툴바 [편집 | 보정] */
      '<div class="v386EdPhotoBar" id="v386EdPhotoBar" hidden>' +
        '<div class="v386EdPbHead"><b>사진 편집</b><button type="button" class="v386EdPbX" id="v386EdPbX" aria-label="사진 편집 닫기">✕</button></div>' +
        '<div class="v386EdPbTabs">' +
          '<button type="button" class="v386EdPbTab on" data-v386-pbtab="edit" id="v386EdPbTabEdit">편집</button>' +
          '<button type="button" class="v386EdPbTab" data-v386-pbtab="adjust" id="v386EdPbTabAdjust">보정</button>' +
        '</div>' +
        '<div class="v386EdPbPane" id="v386EdPbEdit">' +
          '<div class="v386EdPbRow"><span>크기</span>' +
            '<button type="button" class="v386EdPopBtn" data-v386-size="sm">작게</button>' +
            '<button type="button" class="v386EdPopBtn" data-v386-size="md">중간</button>' +
            '<button type="button" class="v386EdPopBtn" data-v386-size="lg">크게</button>' +
            '<button type="button" class="v386EdPopBtn" data-v386-size="full">가로 가득</button>' +
          '</div>' +
          '<div class="v386EdPbRow"><span>정렬</span>' +
            '<button type="button" class="v386EdPopBtn" data-v386-align="left">왼쪽</button>' +
            '<button type="button" class="v386EdPopBtn" data-v386-align="center">가운데</button>' +
            '<button type="button" class="v386EdPopBtn" data-v386-align="right">오른쪽</button>' +
          '</div>' +
          '<div class="v386EdPbRow"><span>사진</span>' +
            '<button type="button" class="v386EdPopBtn" data-v386-pb="crop" id="v386EdCropBtn">잘라내기(크롭)</button>' +
            '<button type="button" class="v386EdPopBtn v386EdDelWide" data-v386-pb="del" id="v386EdFigDelBtn">삭제</button>' +
          '</div>' +
          '<div class="v392ImgFilterHint">귀퉁이 주황 손잡이를 끌면 사진 크기를 바로 조절할 수 있어요</div>' +
        '</div>' +
        '<div class="v386EdPbPane" id="v386EdPbAdjust" hidden>' +
          '<div class="v386EdAdjRow"><span>밝기</span><input type="range" id="v386EdAdjB" min="50" max="150" step="1" value="100" aria-label="밝기"><em id="v386EdAdjBv">100%</em></div>' +
          '<div class="v386EdAdjRow"><span>대비</span><input type="range" id="v386EdAdjC" min="50" max="150" step="1" value="100" aria-label="대비"><em id="v386EdAdjCv">100%</em></div>' +
          '<div class="v386EdAdjRow"><span>채도</span><input type="range" id="v386EdAdjS" min="0" max="200" step="1" value="100" aria-label="채도"><em id="v386EdAdjSv">100%</em></div>' +
          '<div class="v386EdAdjBtns">' +
            '<button type="button" class="v386EdPopBtn" id="v386EdAdjReset">원본 복원</button>' +
            '<button type="button" class="v386EdPopBtn pri" id="v386EdAdjApply" style="border-color:#F59E0B;background:#FFF7D6;color:#7C4A03">보정 적용</button>' +
          '</div>' +
        '</div>' +
      '</div>' +
      '<input type="file" id="v386EdFile" accept="image/*" multiple hidden>';
    (document.body || document.documentElement).appendChild(m);

    /* 크롭 모달 */
    var cm = document.createElement('div');
    cm.id = 'v386EdCropModal'; cm.hidden = true; cm.setAttribute('role', 'dialog'); cm.setAttribute('aria-modal', 'true');
    cm.innerHTML =
      '<div class="v386EdCropTop"><button type="button" class="v386EdCropBtn" id="v386EdCropCancel">취소</button><b>사진 잘라내기</b><button type="button" class="v386EdCropBtn pri" id="v386EdCropApply">적용</button></div>' +
      '<div class="v386EdCropStageWrap"><div class="v386EdCropStage" id="v386EdCropStage">' +
        '<img id="v386EdCropImg" alt="잘라낼 사진" draggable="false">' +
        '<div id="v386EdCropBox">' +
          '<span class="v386EdCropH" data-h="nw"></span><span class="v386EdCropH" data-h="ne"></span>' +
          '<span class="v386EdCropH" data-h="sw"></span><span class="v386EdCropH" data-h="se"></span>' +
        '</div>' +
      '</div></div>' +
      '<div class="v386EdCropNote">노란 상자를 끌어 옮기고, 네 모서리 손잡이로 자를 범위를 정하세요</div>';
    (document.body || document.documentElement).appendChild(cm);
    el('v386EdCropCancel').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeCropModal(); });
    el('v386EdCropApply').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } applyCrop(); });
    bindCropDrag();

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
        if (k === 'photo') { saveCaret(); hidePhotoBar(); closePops(); var f = el('v386EdFile'); if (f) f.click(); }
        else if (k === 'font') { saveCaret(); toggleFontPop(); }
        else if (k === 'quote') { closePops(); hidePhotoBar(); if (!canAddBlock()) return; ST.savedRange = null; insertNodeAtCaret(quoteNode({ text: '' }), 'quote'); setDirty(true); scheduleScroll(80); }
        else if (k === 'hr') { closePops(); hidePhotoBar(); if (!canAddBlock()) return; ST.savedRange = null; insertNodeAtCaret(hrNode(), 'hr'); setDirty(true); scheduleScroll(80); }
      } catch (e1) { }
    });

    /* T 패널 — 닫기 X · 글꼴/크기 */
    var fp = el('v386EdFontPop');
    el('v386EdFontPopX').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closePops(); });
    fp.addEventListener('mousedown', function (ev) { try { ev.preventDefault(); } catch (e0) { } });
    fp.addEventListener('click', function (ev) {
      try {
        var b = ev.target && ev.target.closest ? ev.target.closest('button') : null; if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        if (b.hasAttribute('data-v386-font')) applyFont('font', b.getAttribute('data-v386-font'));
        else if (b.hasAttribute('data-v386-size')) applyFont('size', b.getAttribute('data-v386-size'));
      } catch (e1) { }
    });

    /* 사진 편집 툴바 */
    var pb = el('v386EdPhotoBar');
    pb.addEventListener('mousedown', function (ev) { try { ev.preventDefault(); } catch (e0) { } });
    pb.addEventListener('click', function (ev) {
      try {
        var tg = ev.target; if (!tg || !tg.closest) return;
        var fig = ST.selFig; if (!fig) return;
        var tab = tg.closest('[data-v386-pbtab]');
        if (tab) { ev.preventDefault(); ev.stopPropagation(); ST.photoTab = tab.getAttribute('data-v386-pbtab') === 'adjust' ? 'adjust' : 'edit'; syncPhotoBar(); return; }
        if (tg.closest('#v386EdPbX')) { ev.preventDefault(); ev.stopPropagation(); selectFig(null); return; }
        var sz = tg.closest('[data-v386-size]');
        if (sz) { ev.preventDefault(); ev.stopPropagation(); fig.setAttribute('data-size', pick(sz.getAttribute('data-v386-size'), SIZES, 'md')); setDirty(true); syncPhotoBar(); scheduleScroll(80); return; }
        var al = tg.closest('[data-v386-align]');
        if (al) { ev.preventDefault(); ev.stopPropagation(); fig.setAttribute('data-align', pick(al.getAttribute('data-v386-align'), ALIGNS, 'center')); setDirty(true); syncPhotoBar(); return; }
        var actb = tg.closest('[data-v386-pb]');
        if (actb) {
          ev.preventDefault(); ev.stopPropagation();
          var act = actb.getAttribute('data-v386-pb');
          if (act === 'crop') { openCropModal(); return; }
          if (act === 'del') {
            var nx = fig.nextElementSibling, pv = fig.previousElementSibling;
            if (fig.parentNode) fig.parentNode.removeChild(fig);
            ST.selFig = null; hidePhotoBar();
            if (nx && nx.nodeType === 1) caretIn(nx, true); else if (pv && pv.nodeType === 1) caretIn(pv, false);
            ensureTrailingP(); try { syncGapZones(); } catch (eG3) { } updateCount(); setDirty(true);
            return;
          }
        }
        if (tg.closest('#v386EdAdjReset')) {
          ev.preventDefault(); ev.stopPropagation();
          fig._adj = { b: 100, c: 100, s: 100 };
          var im = fig.querySelector('img'); if (im) { im.style.filter = ''; if (fig._origUrl) im.src = fig._origUrl; }
          fig._baked = false; setDirty(true); syncPhotoBar(); toast('원본 사진으로 되돌렸어요'); return;
        }
        if (tg.closest('#v386EdAdjApply')) {
          ev.preventDefault(); ev.stopPropagation();
          hidePhotoBar();
          var ok = bakeFig(fig);
          if (ok) { setDirty(true); toast('보정을 사진에 적용했어요'); hap(15); }
          else { applyFigFilter(fig); toast('보정을 사진에 반영했어요 · 등록할 때 저장돼요'); }
          selectFig(fig, true);
          return;
        }
      } catch (e2) { }
    });
    /* 보정 슬라이더 — 실시간 미리보기(CSS filter)만, 저장 시 canvas 에 구워 넣는다 */
    ['B', 'C', 'S'].forEach(function (k) {
      var inp = el('v386EdAdj' + k), out = el('v386EdAdj' + k + 'v');
      if (!inp) return;
      inp.addEventListener('input', function () {
        var fig = ST.selFig; if (!fig) return;
        if (!fig._adj) fig._adj = { b: 100, c: 100, s: 100 };
        var v = Math.max(Number(inp.min), Math.min(Number(inp.max), Number(inp.value) || 100));
        if (k === 'B') fig._adj.b = v; else if (k === 'C') fig._adj.c = v; else fig._adj.s = v;
        if (out) out.textContent = v + '%';
        fig._baked = false;
        applyFigFilter(fig);
        setDirty(true);
      });
    });

    /* 파일 선택 — v392(4): 한 번에 여러 장 선택(multiple) → 순서대로 삽입 */
    el('v386EdFile').addEventListener('change', function () {
      /* FileList 는 live 라서 value='' 전에 배열로 복사한다(v392 다중 선택) */
      var arr = [];
      try { for (var fi = 0; fi < this.files.length; fi++) arr.push(this.files[fi]); } catch (e0) { }
      try { this.value = ''; } catch (e1) { }
      handleFiles(arr);
    });

    /* 본문 — 사진 탭(편집 툴바) / 길게 누르기 · 본문 바깥 클릭 시 T 패널 닫기 */
    var body = el('v386EdBody');
    var pressT = 0, pressFig = null, longFired = false;
    body.addEventListener('mousedown', function (ev) { }, false);
    body.addEventListener('touchstart', function (ev) {
      try {
        var f = ev.target && ev.target.closest ? ev.target.closest('.v386EdFig') : null;
        if (!f || (ev.target.closest && ev.target.closest('[data-v386-handle]'))) return;
        pressFig = f; longFired = false;
        if (pressT) clearTimeout(pressT);
        pressT = setTimeout(function () {
          pressT = 0; if (ST.selFig === pressFig && pressFig) { longFired = true; showPhotoBar(); hap(20); }
        }, 420);
      } catch (e0) { }
    }, { passive: true });
    var cancelPress = function () { if (pressT) { try { clearTimeout(pressT); } catch (e0) { } pressT = 0; } };
    body.addEventListener('touchmove', cancelPress, { passive: true });
    body.addEventListener('touchend', cancelPress, { passive: true });
    body.addEventListener('touchcancel', cancelPress, { passive: true });

    body.addEventListener('click', function (ev) {
      try {
        var tg = ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('[data-v386-handle]')) return;
        /* v396 87번: 사진 사이/위/아래 빈 삽입 영역을 탭하면 즉시 텍스트 블록을 넣고 커서 이동 */
        var g0 = tg.closest('.v386EdGap');
        if (g0) { ev.preventDefault(); closePops(); selectFig(null); try { ST.savedRange = null; } catch (eGS) { } insertTextFromGap(g0); return; }
        /* 본문 바깥(사진 아님) 탭 → 열린 T 패널 닫기 */
        var f2 = tg.closest('.v386EdFig');
        if (!f2) {
          closePops(); selectFig(null);
          try { ST.savedRange = null; } catch (eS0) { }
          return;
        }
        closePops();
        if (longFired) { longFired = false; return; }
        var was = f2.classList.contains('sel') && ST.selFig === f2;
        if (!was) selectFig(f2, true);
        else { selectFig(f2, false); }
      } catch (e0) { }
    });
    body.addEventListener('input', function () { setDirty(true); try { ST.savedRange = null; } catch (e0) { } updateCount(); try { scheduleGapSync(60); } catch (eG2) { } scheduleScroll(90); });
    body.addEventListener('focusin', function () { scheduleScroll(120); });
    body.addEventListener('keydown', function (ev) {
      try {
        if (!ev || ev.key !== 'Enter' || ev.shiftKey) return;
        if (ev.target && ev.target.closest && ev.target.closest('.v386EdFig')) { ev.preventDefault(); return; }
        var blk = currentBlock();
        if (blk && /v386EdQuote/.test(blk.className || '')) {
          ev.preventDefault();
          if (blockCount() >= MAX_BLOCKS + 1) return;
          var np = pNode({ text: '' });
          if (blk.parentNode) blk.parentNode.insertBefore(np, blk.nextSibling);
          while (body.children.length > MAX_BLOCKS) {
            var lst = body.lastElementChild;
            if (lst && lst.classList && lst.classList.contains('v386EdP') && !String(lst.textContent || '').trim()) { body.removeChild(lst); continue; }
            break;
          }
          caretIn(np, true); updateCount(); scheduleScroll(90);
        }
      } catch (e0) { }
    });

    /* 모달 바깥 영역(T 패널 밖) 탭 → T 패널 닫기 */
    m.addEventListener('click', function (ev) {
      try {
        var tg = ev.target; if (!tg || !tg.closest) return;
        var pop = el('v386EdFontPop'); if (!pop || pop.hidden) return;
        if (tg.closest('#v386EdFontPop') || tg.closest('#v386EdFontBtn') || tg.closest('#v386EdPhotoBar')) return;
        closePops();
      } catch (e0) { }
    });
    m.addEventListener('scroll', function () { }, true);
    /* v392(8): visualViewport(키보드) 변화 시 현재 입력 줄 자동 스크롤 */
    try {
      if (window.visualViewport && window.visualViewport.addEventListener) {
        window.visualViewport.addEventListener('resize', function () { scheduleScroll(120); });
        window.visualViewport.addEventListener('scroll', function () { scheduleScroll(120); });
      }
    } catch (eVV) { }
    return m;
  }

  function editorHasFocus() {
    try { var a = document.activeElement; var m = el('v386EditorModal'); return !!(m && !m.hidden && a && m.contains(a)); } catch (e) { return false; }
  }
  function draftKey() { return LS_DRAFT + String(ST.shopId || ''); }
  function saveDraft() {
    try {
      var blocks = serializeDom();
      if (blocks.length > MAX_BLOCKS) blocks = blocks.slice(0, MAX_BLOCKS);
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
      if (blocks.length > MAX_BLOCKS) { blocks = blocks.slice(0, MAX_BLOCKS); toast('소개글은 최대 ' + MAX_BLOCKS + '개 블록까지만 저장돼요'); }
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
    ST.opts = opts; ST.shopId = String(opts.shopId || ''); ST.savedRange = null; ST.selFig = null; ST.photoTab = 'edit'; setDirty(false);
    var draft = ST.shopId ? loadJson(draftKey(), null) : null;
    var blocks = (draft && Array.isArray(draft.blocks)) ? draft.blocks : (opts.blocks || []);
    var ttl = el('v386EdTitle'); if (ttl) ttl.textContent = opts.title || '가게 소개글';
    loadBlocks(blocks);
    closePops();
    var fp = el('v386EdFontPop'); if (fp) fp.hidden = true;
    var pb = el('v386EdPhotoBar'); if (pb) pb.hidden = true;
    var cm = el('v386EdCropModal'); if (cm) cm.hidden = true;
    ST.open = true;
    m.hidden = false;
    try { var wrap = el('v386EdBodyWrap'); if (wrap) wrap.scrollTop = 0; } catch (eS) { }
    if (draft) toast('임시저장한 글을 불러왔어요');
    setTimeout(function () { try { var first = el('v386EdBody').querySelector('p.v386EdP,blockquote.v386EdQuote'); if (first) caretIn(first, false); } catch (e0) { } }, 60);
    return true;
  }
  function close() {
    var m = el('v386EditorModal');
    if (m) m.hidden = true;
    var cm = el('v386EdCropModal'); if (cm) cm.hidden = true;
    ST.open = false; ST.savedRange = null; ST.selFig = null; ST.crop = null;
    closePops();
    var pb = el('v386EdPhotoBar'); if (pb) pb.hidden = true;
    if (ST.opts && typeof ST.opts.onClose === 'function') { try { ST.opts.onClose(); } catch (e0) { } }
    return true;
  }
  function isOpen() { var m = el('v386EditorModal'); return !!(m && !m.hidden && ST.open); }

  /* 다른 곳을 눌러도 커서 위치를 기억 */
  document.addEventListener('selectionchange', function () {
    try { if (!isOpen()) return; var body = el('v386EdBody'); if (!body) return; var sel = window.getSelection(); if (sel && sel.rangeCount && body.contains(sel.anchorNode)) ST.savedRange = sel.getRangeAt(0).cloneRange(); } catch (e) { }
  }, false);

  window.jb386Editor = {
    version: VERSION, LS_DRAFT: LS_DRAFT, FONTS: FONTS, SIZES: SIZES, ALIGNS: ALIGNS, MAX_BLOCKS: MAX_BLOCKS,
    open: open, close: close, isOpen: isOpen, saveDraft: saveDraft, submit: submit,
    serializeDom: serializeDom, loadBlocks: loadBlocks, insertPhotoAtCaret: insertPhotoAtCaret,
    bakeFig: bakeFig, applyFigFilter: applyFigFilter, scrollActiveIntoView: scrollActiveIntoView,
    blockCount: blockCount, syncGapZones: syncGapZones, insertTextFromGap: insertTextFromGap,
    state: function () { return ST; }, dirty: function () { return dirty; }
  };
})();
