/* =====================================================================
   v374 🔍 AI 렌즈 — 워커 v375 /shop/image-search 연결 · raw JSON 노출 금지 · 90% 멈춤 방지
   v400 (1.0.200 / 400) — 107번 진행 링 14초 유지(28초 상한 · "거의 다 찾았어요") · 108번 알리익스프레스 실상품 카드
     · POST /shop/image-search (AbortController 타임아웃 + finally 정리) → 같은 상품 찾기 카드
     · 중복 「아마존」 버튼 정리 · 남아 있던 「구글 렌즈」(#v217LensBtn) 제거
     · raw JSON({"product":"…") 노출 가드(제목·설명 글 모두)
     · 앱 전환 복귀 시 AI 렌즈만 닫히던 문제 — 모달 상태 보존 + 카메라만 재연결
     · 0원 선명도 검사(Laplacian variance) → 흐리면 “화면을 뚜렷하게 잡아 주세요”
     · 워커 v374: POST /translate/retranslate · /translate/report (#42 🔄 다시 번역) · GET /rec/rank · POST /rec/click
     · window.jb374Lens = { version, imageSearch, sharpness, clarityGate, retranslate, report, recRank, recClick, keepLiveState, ui }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb374Lens) return;
  var VERSION = 374;
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var LS_CONSENT = 'jb374_retrans_consent_v1';
  var TIMEOUT_MS = 27000;        /* v400 107: 12초 → 27초 (알리 실상품 검색 포함 늦은 응답 허용) */
  var LENS_SOFT_MS = 14000;      /* v400 107: 14초부터 링 유지 + "거의 다 찾았어요" 안내 */
  var LENS_WATCHDOG_MS = 28000;  /* v400 107: 상한 14초 → 28초 */
  var LENS_WAIT_TXT = '거의 다 찾았어요 · 조금만 더 기다려 주세요';
  var SHARP_MIN = 22;         /* Laplacian 분산 문턱 (0원 캔버스) */

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function lang() { try { return String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { return 'ko'; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    /* v400: 토스트가 화면에 실제로 보이도록 전역 토스트(jb397Toast)를 먼저 쓴다 */
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (eT) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (eT2) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e1) { }
  }
  function headersFor(url, base) {
    var h = base || { 'Content-Type': 'application/json' };
    try { if (typeof window.jb283WorkerHeaders === 'function') h = window.jb283WorkerHeaders(url, h) || h; } catch (e) { }
    return h;
  }

  /* =====================================================================
     1. 워커 v375 — POST /shop/image-search (타임아웃 + abort + finally)
     ===================================================================== */
  function numOrNull(v) {
    if (v === null || v === undefined || v === '') return null;
    var n = Number(v);
    return isFinite(n) ? n : null;
  }
  /* v400 108번: 알리익스프레스 실상품 — 워커 계약 10키(title, imageUrl, price, originalPrice, currency, url, affiliateUrl, shopName, orders, rating) */
  function normalizeAliProducts(arr) {
    var out = [];
    if (!Array.isArray(arr)) return out;
    for (var i = 0; i < arr.length && out.length < 8; i++) {
      var it = arr[i] || {};
      var title = String(it.title == null ? '' : it.title).replace(/\s+/g, ' ').trim();
      if (!title) continue;
      out.push({
        title: title.slice(0, 200),
        imageUrl: String(it.imageUrl || ''),
        price: numOrNull(it.price),
        originalPrice: numOrNull(it.originalPrice),
        currency: String(it.currency || 'KRW').toUpperCase(),
        url: String(it.url || ''),
        affiliateUrl: String(it.affiliateUrl || ''),
        shopName: String(it.shopName || ''),
        orders: numOrNull(it.orders),
        rating: numOrNull(it.rating)
      });
    }
    return out;
  }
  function normalizeShop(j, dataUrl) {
    var p = (j && j.product) || {};
    var aliProducts = normalizeAliProducts(j && j.aliProducts);
    var aliStatus = String((j && j.aliStatus) || '');
    var out = {
      ok: true,
      product: { name: String(p.name || '').trim(), brand: String(p.brand || '').trim(), category: String(p.category || '').trim(), confidence: Number(p.confidence) || 0, features: Array.isArray(p.features) ? p.features.slice(0, 6) : [] },
      queries: j && j.queries ? { ko: String(j.queries.ko || ''), en: String(j.queries.en || '') } : { ko: '', en: '' },
      links: [], aliProducts: aliProducts, aliStatus: aliStatus, aliError: String((j && j.aliError) || ''),
      model: String((j && j.model) || ''), latencyMs: Number((j && j.latencyMs) || 0), raw: j
    };
    var lks = (j && Array.isArray(j.links)) ? j.links : [];
    var seen = {};
    for (var i = 0; i < lks.length; i++) {
      var l = lks[i] || {}; var u = String(l.url || l.u || ''); if (!u) continue;
      var store = String(l.store || l.id || ''); var key = store + '|' + u;
      if (seen[key]) continue; seen[key] = 1;
      out.links.push({ store: store, label: String(l.label || l.name || store), url: u });
    }
    out.dataUrl = dataUrl || '';
    return out;
  }
  function imageSearch(dataUrl, opts) {
    opts = opts || {};
    var src = String(dataUrl == null ? '' : dataUrl);
    if (!src) return Promise.resolve({ ok: false, error: 'no_image' });
    /* v382 BYOK — 개인 키 있으면 Gemini 비전 직접(워커 0) · 잠금이면 고정 팝업 · 없으면 기존 워커 */
    try { if (window.jb382Byok && typeof window.jb382Byok.shopSearch === 'function') { var __by = window.jb382Byok.shopSearch(src, opts); if (__by) return __by; } } catch (e382s) { }
    var url = WORKER + '/shop/image-search';
    var body = { dataUrl: src, locale: lang() };
    try { if (opts.country) body.country = opts.country; } catch (e0) { }
    var m = /^data:([^;]+);base64,(.*)$/.exec(src);
    if (m) { body.mimeType = m[1]; body.imageBase64 = m[2]; } else { body.imageBase64 = src.replace(/^data:[^,]*,/, ''); }
    var ctrl = null, signal;
    try { if (typeof AbortController !== 'undefined') { ctrl = new AbortController(); signal = ctrl.signal; } } catch (e1) { ctrl = null; }
    var timedOut = false;
    var timer = setTimeout(function () { timedOut = true; try { if (ctrl) ctrl.abort(); } catch (e2) { } }, Number(opts.timeoutMs) || TIMEOUT_MS);
    var init = { method: 'POST', headers: headersFor(url), body: JSON.stringify(body) };
    if (signal) init.signal = signal;
    var p;
    try {
      p = fetch(url, init).then(function (r) {
        return r.text().then(function (raw) {
          var j = null; try { j = raw ? JSON.parse(raw) : null; } catch (eP) { j = null; }
          if (!r.ok || !j || j.ok === false) {
            var er = (j && (j.error || j.code)) || ('http_' + r.status);
            if (er && typeof er === 'object') er = er.code || er.message || 'error';
            return { ok: false, error: String(er), status: r.status };
          }
          /* 빈 응답({}) 이나 상품·링크·검색어가 하나도 없으면 성공으로 취급하지 않는다 */
          var hasAny = !!(j.product && (j.product.name || j.product.brand)) || !!(j.queries && (j.queries.ko || j.queries.en)) || (Array.isArray(j.links) && j.links.length > 0) || (Array.isArray(j.aliProducts) && j.aliProducts.length > 0);
          if (!hasAny) return { ok: false, error: 'no_result', status: r.status };
          return normalizeShop(j, src);
        });
      }).catch(function (err) {
        return { ok: false, error: timedOut ? 'timeout' : ((err && err.name === 'AbortError') ? 'abort' : 'network') };
      });
    } catch (e3) { p = Promise.resolve({ ok: false, error: 'network' }); }
    return p.then(function (res) {
      /* finally: 타이머 해제 + aborted 상태 정리 (90% 멈춤 방지) */
      try { clearTimeout(timer); } catch (eC) { }
      try { if (ctrl) ctrl.abort(); } catch (eA) { }
      res.timeout = timedOut;
      return res;
    });
  }

  /* =====================================================================
     2. 0원 선명도 검사 — Laplacian variance
     ===================================================================== */
  function sharpnessFromImage(img) {
    try {
      var w = img.naturalWidth || img.videoWidth || img.width, h = img.naturalHeight || img.videoHeight || img.height;
      if (!w || !h) return 0;
      var S = 128; var sw = w, sh = h;
      if (w > S || h > S) { var k = S / Math.max(w, h); sw = Math.max(8, Math.round(w * k)); sh = Math.max(8, Math.round(h * k)); }
      var c = document.createElement('canvas'); c.width = sw; c.height = sh;
      var cx = c.getContext('2d'); cx.drawImage(img, 0, 0, sw, sh);
      var d = cx.getImageData(0, 0, sw, sh).data;
      var g = new Float32Array(sw * sh);
      for (var i = 0, p = 0; i < d.length; i += 4, p++) g[p] = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
      var sum = 0, sum2 = 0, n = 0;
      for (var y = 1; y < sh - 1; y++) {
        for (var x = 1; x < sw - 1; x++) {
          var idx = y * sw + x;
          var v = 4 * g[idx] - g[idx - 1] - g[idx + 1] - g[idx - sw] - g[idx + sw];
          sum += v; sum2 += v * v; n++;
        }
      }
      if (!n) return 0;
      var mean = sum / n; var varr = (sum2 / n) - mean * mean;
      return varr > 0 ? varr : 0;
    } catch (e) { return 0; }
  }
  function sharpness(dataUrl) {
    return new Promise(function (resolve) {
      try {
        if (!dataUrl) { resolve(0); return; }
        var img = new Image();
        img.onload = function () { resolve(sharpnessFromImage(img)); };
        img.onerror = function () { resolve(0); };
        img.src = dataUrl;
      } catch (e) { resolve(0); }
    });
  }
  /* 캔버스에서 바로 재기 (비디오 프레임) */
  function sharpnessFromEl(elm) { return sharpnessFromImage(elm); }

  var lastSharp = { key: '', v: -1 };
  function clarityGate(dataUrl) {
    var src = String(dataUrl || '');
    return sharpness(src).then(function (v) {
      lastSharp = { key: src.slice(0, 64) + '|' + src.length, v: v };
      return { ok: v >= SHARP_MIN, variance: v, threshold: SHARP_MIN };
    });
  }
  function showSharpHint(on) {
    try {
      var host = el('liveFullModal'); if (!host) return false;
      var h = el('v374SharpHint');
      if (!h) {
        h = document.createElement('div'); h.id = 'v374SharpHint';
        h.style.cssText = 'position:fixed;left:50%;top:calc(14px + env(safe-area-inset-top));transform:translateX(-50%);z-index:1360;max-width:calc(100vw - 28px);box-sizing:border-box;padding:10px 16px;border-radius:999px;background:rgba(15,23,42,.86);color:#fde68a;font-size:13.5px;font-weight:900;line-height:1.3;text-align:center;border:1.5px solid rgba(253,224,71,.55);box-shadow:0 6px 18px rgba(0,0,0,.35);pointer-events:none';
        h.textContent = '화면을 뚜렷하게 잡아 주세요';
        (document.body || document.documentElement).appendChild(h);
      }
      h.hidden = !on;
      if (on) { try { if (window.jb374Haptic) window.jb374Haptic('long'); } catch (e0) { } setTimeout(function () { try { if (h) h.hidden = true; } catch (e1) { } }, 2200); }
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     3. raw JSON 노출 가드 · 중복 버튼 정리 · /shop/image-search 카드
     ===================================================================== */
  var RAW_JSON_RE = /^\s*[\[{]\s*"(?:product|name|price|query|currency|verdict|text|summary)"/;
  function looksRawJson(s) { s = String(s || ''); return RAW_JSON_RE.test(s) || /^\s*\{\s*"(product|name)"/.test(s) || /"product"\s*:\s*"[^"]*$/.test(s) && s.indexOf('{') === 0; }
  function cleanJsonText(s) {
    var t = String(s == null ? '' : s).trim();
    if (!looksRawJson(t)) return t;
    var m = t.match(/"(?:product|name)"\s*:\s*"((?:[^"\\]|\\.)*)/);
    var p = m ? String(m[1]).replace(/\\+$/, '').trim() : '';
    if (p && p.length >= 1 && !/[{}]/.test(p)) return p;
    return '';
  }
  var FALLBACK_TXT = { ko: '가격표·영수증을 촬영해 주세요', en: 'Capture the price tag or receipt', ja: '値札・レシートを撮影してください', zh: '请拍摄价签或收据', th: 'ถ่ายป้ายราคาหรือใบเสร็จ', vi: 'Hãy chụp bảng giá hoặc hóa đơn', es: 'Fotografía la etiqueta de precio o el recibo', ru:'Сфотографируйте ценник или чек' };
  function fbTxt() { return FALLBACK_TXT[lang()] || FALLBACK_TXT.en; }

  function sanitizeCard(card) {
    if (!card) return false;
    try {
      /* ① 구글 렌즈 버튼 제거 */
      var lens = card.querySelectorAll('#v217LensBtn,.v217lens');
      for (var i = 0; i < lens.length; i++) { try { lens[i].parentNode.removeChild(lens[i]); } catch (e0) { } }
      /* ② raw JSON 노출 제목 정리 */
      var prods = card.querySelectorAll('.v217prod,.v217pvTtl,.v217pvSnip');
      for (var j = 0; j < prods.length; j++) {
        var tx = String(prods[j].textContent || '');
        if (looksRawJson(tx)) {
          var c = cleanJsonText(tx);
          prods[j].textContent = c || fbTxt();
        }
      }
      /* ③ 중복 아마존 버튼 제거 */
      var malls = card.querySelectorAll('.v217mall');
      var seenAz = false;
      for (var k = 0; k < malls.length; k++) {
        var t = String(malls[k].textContent || '');
        if (/아마존|amazon/i.test(t)) {
          if (seenAz) { try { malls[k].style.display = 'none'; malls[k].setAttribute('data-v374-dup', '1'); } catch (e1) { } }
          seenAz = true;
        }
      }
      return true;
    } catch (e) { return false; }
  }
  function sanitizeGlobalText() {
    try {
      var ids = ['liveFullText', 'aiAns'];
      for (var i = 0; i < ids.length; i++) {
        var n = el(ids[i]); if (!n) continue;
        var tx = String(n.textContent || '');
        if (looksRawJson(tx)) {
          var c = cleanJsonText(tx);
          n.textContent = c || fbTxt();
          try { if (window.__jb217LiveRawFix !== c) window.__jb217LiveRawFix = c; } catch (e0) { }
        }
      }
    } catch (e) { }
  }

  var SHOP = { busy: false, lastKey: '', last: null, seq: 0 };
  function shopCardEl() {
    var card = el('v217LiveCard'); if (!card) return null;
    var box = el('v374ShopCard');
    if (!box) {
      box = document.createElement('div'); box.id = 'v374ShopCard';
      box.style.cssText = 'margin:8px 0 0;padding:10px 12px;border-radius:14px;background:rgba(15,23,42,.72);border:1px solid rgba(255,255,255,.22);color:#f1f5f9;font-size:12.5px;font-weight:800;line-height:1.45';
      card.appendChild(box);
    }
    return box;
  }
  /* v400 108번: 알리익스프레스 상품 카드 — 이미지 onerror 안전 폴백 · 가격/원가 취소선 · 평점·주문 수 · affiliateUrl 우선 */
  function commaNum(n) { var x = Math.round(Number(n) || 0); return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function fmtPriceText(price, currency) {
    if (price === null || price === undefined || !isFinite(Number(price))) return '';
    var cur = String(currency || 'KRW').toUpperCase();
    var n = Number(price);
    if (cur === 'KRW') return '\u20A9' + commaNum(n);
    if (cur === 'USD') return '$' + (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, '');
    return commaNum(n) + ' ' + cur;
  }
  function aliOpenUrlOf(it) {
    var a = String((it && it.affiliateUrl) || ''), u = String((it && it.url) || '');
    var pick = /^https?:\/\//i.test(a) ? a : (/^https?:\/\//i.test(u) ? u : '');
    return pick;
  }
  var V400_ALI_PH = '상품 사진';
  function aliCardHtml(it, idx) {
    if (!it) return '';
    var url = aliOpenUrlOf(it);
    var img = String(it.imageUrl || '');
    var priceTxt = fmtPriceText(it.price, it.currency);
    var origTxt = fmtPriceText(it.originalPrice, it.currency);
    var hasOrig = (it.originalPrice !== null && it.originalPrice !== undefined && it.price !== null && it.price !== undefined && Number(it.originalPrice) > Number(it.price));
    var meta = [];
    if (it.rating !== null && it.rating !== undefined && Number(it.rating) > 0) meta.push('평점 ' + (Math.round(Number(it.rating) * 10) / 10));
    if (it.orders !== null && it.orders !== undefined && Number(it.orders) > 0) meta.push('주문 ' + commaNum(it.orders));
    var h = '<button type="button" class="v400AliCard" data-v400-ali-url="' + esc(url) + '" data-v400-ali-idx="' + idx + '">';
    h += '<span class="v400AliImgBox">';
    if (/^(https?:\/\/|data:image\/)/i.test(img)) h += '<img class="v400AliImg" src="' + esc(img) + '" alt="" loading="lazy" onerror="try{window.v400AliImgErr(this)}catch(e){}">';
    h += '<span class="v400AliPh"' + (img ? ' hidden' : '') + '>' + V400_ALI_PH + '</span></span>';
    h += '<span class="v400AliBody"><b class="v400AliTitle">' + esc(it.title || '') + '</b>';
    if (priceTxt || (hasOrig && origTxt)) {
      h += '<span class="v400AliPriceRow">' + (priceTxt ? '<b class="v400AliPrice">' + esc(priceTxt) + '</b>' : '') +
        (hasOrig && origTxt ? '<s class="v400AliOrig">' + esc(origTxt) + '</s>' : '') + '</span>';
    }
    if (meta.length) h += '<span class="v400AliMeta">' + esc(meta.join(' · ')) + '</span>';
    if (it.shopName) h += '<span class="v400AliShop">' + esc(String(it.shopName).slice(0, 40)) + '</span>';
    h += '</span></button>';
    return h;
  }
  function aliSectionHtml(list) {
    if (!Array.isArray(list) || !list.length) return '';
    var h = '<div class="v400AliSec" id="v400AliSec" aria-label="알리익스프레스 상품">';
    h += '<div class="v400AliHead">알리익스프레스 상품</div><div class="v400AliList">';
    for (var i = 0; i < list.length && i < 8; i++) h += aliCardHtml(list[i], i);
    return h + '</div></div>';
  }
  function renderShopLoading() {
    var box = shopCardEl(); if (!box) return;
    box.hidden = false;
    box.innerHTML = '<div style="font-size:13px;font-weight:900;color:#fde68a">🔎 같은 상품 찾는 중…</div><div style="margin-top:4px;color:#cbd5e1">사진으로 제품을 확인하고 있어요</div>';
  }
  function renderShopResult(res) {
    var box = shopCardEl(); if (!box) return;
    box.hidden = false;
    if (!res || !res.ok) {
      var em = (res && res.error === 'timeout') ? '시간이 오래 걸려요 · 다시 시도해 주세요' : '같은 상품을 찾지 못했어요';
      box.innerHTML = '<div style="font-size:13px;font-weight:900;color:#fecaca">⚠️ ' + esc(em) + '</div>' +
        '<button type="button" id="v374ShopRetry" style="margin-top:7px;min-height:34px;padding:4px 12px;border-radius:999px;border:1px solid rgba(253,224,71,.55);background:rgba(30,41,59,.8);color:#fde68a;font-family:inherit;font-size:12px;font-weight:900">🔄 다시 찾기</button>';
      return;
    }
    var p = res.product || {};
    var h = '<div style="font-size:13.5px;font-weight:900;color:#fde68a">🔎 같은 상품 찾기</div>';
    if (p.name) h += '<div style="margin-top:4px;font-size:14px;font-weight:900;color:#fff">' + esc(p.name) + (p.brand ? ' <span style="font-size:11.5px;color:#cbd5e1">· ' + esc(p.brand) + '</span>' : '') + '</div>';
    if (p.category) h += '<div style="margin-top:2px;font-size:11.5px;color:#cbd5e1">' + esc(p.category) + (p.confidence ? (' · ' + Math.round(p.confidence * 100) + '%') : '') + '</div>';
    if (p.features && p.features.length) h += '<div style="margin-top:3px;font-size:11.5px;color:#cbd5e1">' + esc(p.features.slice(0, 3).join(' · ')) + '</div>';
    var lks = res.links || [];
    if (lks.length) {
      h += '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">';
      for (var i = 0; i < lks.length; i++) {
        var l = lks[i];
        var ic = /amazon|아마존/i.test(l.store + l.label) ? '🅰️' : (/coupang|쿠팡/i.test(l.store + l.label) ? '🟥' : (/naver|네이버/i.test(l.store + l.label) ? '🟩' : (/aliexpress|알리/i.test(l.store + l.label) ? '🟧' : '🛒')));
        h += '<button type="button" data-v374-shop-url="' + esc(l.url) + '" data-v374-shop-store="' + esc(l.store) + '" style="flex:1 1 46%;min-height:38px;padding:5px 10px;border-radius:11px;border:1px solid rgba(255,255,255,.28);background:rgba(30,41,59,.86);color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;text-align:left;cursor:pointer">' + ic + ' ' + esc(l.label || l.store) + ' ↗</button>';
      }
      h += '</div>';
    } else if (res.queries && (res.queries.ko || res.queries.en)) {
      h += '<div style="margin-top:5px;font-size:11.5px;color:#cbd5e1">검색어: ' + esc(res.queries.ko || res.queries.en) + '</div>';
    }
    /* v400 108번: aliStatus === 'ok' 이고 상품이 있을 때만 카드 노출 · empty/timeout/error/disabled/없음은 조용히 숨김 */
    if (res.aliStatus === 'ok' && Array.isArray(res.aliProducts) && res.aliProducts.length > 0) {
      h += aliSectionHtml(res.aliProducts);
    }
    box.innerHTML = h;
  }
  function shopStart(dataUrl) {
    if (!dataUrl) return false;
    var key = dataUrl.slice(0, 48) + '|' + dataUrl.length;
    if (SHOP.busy) return false;
    if (SHOP.lastKey === key && SHOP.last) { renderShopResult(SHOP.last); return true; }
    SHOP.busy = true; SHOP.lastKey = key; SHOP.seq++;
    SHOP.startedAt = Date.now();
    var mySeq = SHOP.seq;
    renderShopLoading();
    imageSearch(dataUrl, { timeoutMs: TIMEOUT_MS }).then(function (res) {
      if (mySeq !== SHOP.seq) return;
      SHOP.last = res; SHOP.busy = false; SHOP.startedAt = 0;
      /* 응답이 왔으니 멈춘 진행 링은 반드시 치운다 (v400: 타이머·대기 안내 상태도 함께 초기화) */
      try { var ring = el('liveFullRing'); if (ring) ring.hidden = true; } catch (e0) { }
      ringReset();
      renderShopResult(res);
      try { if (window.jb374Haptic) window.jb374Haptic('tap'); } catch (e1) { }
      if (res && res.ok && window.jb374Lens.onShopResult) { try { window.jb374Lens.onShopResult(res); } catch (e2) { } }
    });
    return true;
  }
  function isShopCard(card) {
    try {
      if (!card || card.hidden) return false;
      var mode = ''; try { mode = (window.jb215 && window.jb215.liveModeNow) ? String(window.jb215.liveModeNow() || '') : ''; } catch (e0) { }
      if (mode === 'shop') return true;
      return !!card.querySelector('.v217lens,#v217LensBtn');
    } catch (e) { return false; }
  }
  function onCardMutated() {
    var card = el('v217LiveCard'); if (!card || card.hidden) return;
    sanitizeCard(card);
    sanitizeGlobalText();
    if (!isShopCard(card)) return;
    var img = ''; try { img = String(window.__jb299LastImg || ''); } catch (e0) { }
    if (!img) return;
    var hasResult = !!card.querySelector('#v374ShopCard .v374ShopItem, #v374ShopCard [data-v374-shop-url], #v374ShopCard .v400AliCard');
    if (!SHOP.busy && !hasResult && SHOP.lastKey !== (img.slice(0, 48) + '|' + img.length)) shopStart(img);
  }
  function watchShop() {
    try {
      var card = el('v217LiveCard');
      if (card && typeof MutationObserver === 'function' && !card.__v374obs) {
        card.__v374obs = true;
        var t = 0;
        var mo = new MutationObserver(function () { if (t) clearTimeout(t); t = setTimeout(function () { t = 0; try { onCardMutated(); } catch (e0) { } }, 60); });
        mo.observe(card, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['hidden'] });
      }
      var live = el('liveFullModal');
      if (live && !live.__v374obs) {
        live.__v374obs = true;
        var mo2 = new MutationObserver(function () { try { sanitizeGlobalText(); } catch (e1) { } });
        mo2.observe(live, { childList: true, subtree: true, characterData: true });
      }
    } catch (e) { }
  }
  /* v400 107번: 90% 멈춤 방지 watchdog
     · 14초까지는 진행 링 그대로 (90% 근처)
     · 14초 초과 ~ 28초: 링을 끄지 않고 "거의 다 찾았어요 · 조금만 더 기다려 주세요" 상태 유지 (진행률 타이머 정지)
     · 28초 상한을 넘으면 링을 치우고 안내 (이전 14초에 꺼지던 버그 수정) */
  var ringSince = 0, ringSoft = false, ringObs = null;
  function ringReset() {
    ringSince = 0; ringSoft = false;
    if (ringObs) { try { ringObs.disconnect(); } catch (eRD) { } ringObs = null; }
  }
  /* 14초 뒤에도 진행률 인터벌이 "90%" 로 문구를 덮지 않게 대기 문구를 지킨다 */
  function ensureRingWaitObserver() {
    try {
      if (ringObs) return;
      var rtx0 = el('liveFullRingTx'); if (!rtx0 || typeof MutationObserver !== 'function') return;
      ringObs = new MutationObserver(function () {
        try {
          if (!ringSoft) return;
          var n = el('liveFullRingTx');
          if (n && n.textContent !== LENS_WAIT_TXT) n.textContent = LENS_WAIT_TXT;
        } catch (eO0) { }
      });
      ringObs.observe(rtx0, { childList: true, characterData: true, subtree: true });
    } catch (eO) { }
  }
  function watchdog() {
    try {
      var ring = el('liveFullRing'); var live = el('liveFullModal');
      if (ring && !ring.hidden && live && !live.hidden) {
        if (!ringSince) { ringSince = Date.now(); ringSoft = false; }
        var waited = Date.now() - ringSince;
        if (waited >= LENS_SOFT_MS) {
          if (!ringSoft) {
            ringSoft = true;
            /* 진행률 인터벌(160ms)이 문구를 90% 로 덮어도 대기 문구를 유지하도록 옵저버로 지킨다 */
            ensureRingWaitObserver();
          }
          var rtx = el('liveFullRingTx');
          if (rtx && rtx.textContent !== LENS_WAIT_TXT) rtx.textContent = LENS_WAIT_TXT;
          if (waited > LENS_WATCHDOG_MS) {
            ring.hidden = true; ringReset();
            var tx = el('liveFullText'), hint = el('liveFullHint');
            if (tx && !String(tx.textContent || '').trim() && hint) { hint.hidden = false; }
            toast('응답이 오래 걸려요 · 다시 시도해 주세요');
            try { if (window.jb374Haptic) window.jb374Haptic('long'); } catch (e0) { }
          }
        }
      } else { ringReset(); }
      sanitizeGlobalText();
      var card = el('v217LiveCard'); if (card && !card.hidden) sanitizeCard(card);
      if (SHOP.busy && SHOP.startedAt && Date.now() - SHOP.startedAt > 29000) { SHOP.busy = false; }
      if (!SHOP.busy) SHOP.startedAt = 0;
    } catch (e) { }
  }

  /* =====================================================================
     4. 앱 전환 복귀 — AI 렌즈 모달 상태 보존 + 카메라만 재연결
     ===================================================================== */
  var KEEP = { active: false, text: '', textHidden: true, hintHidden: true, resultHidden: true, mode: '', hadResult: false, at: 0 };
  function liveOpen() { try { var m = el('liveFullModal'); return !!(m && !m.hidden); } catch (e) { return false; } }
  function saveLiveState() {
    try {
      if (!liveOpen()) return false;
      var tx = el('liveFullText'), hint = el('liveFullHint'), rb = el('aiResultBox');
      KEEP.active = true; KEEP.at = Date.now();
      KEEP.text = tx ? String(tx.textContent || '') : '';
      KEEP.textHidden = tx ? !!tx.hidden : true;
      KEEP.hintHidden = hint ? !!hint.hidden : true;
      KEEP.resultHidden = rb ? !!rb.hidden : true;
      try { KEEP.mode = (window.jb215 && window.jb215.liveModeNow) ? String(window.jb215.liveModeNow() || '') : ''; } catch (e0) { KEEP.mode = ''; }
      /* 카메라 트랙 정리 (다른 앱 카메라와 충돌 방지) — 모달은 닫지 않는다 */
      try {
        var fv = el('liveFullVideo'), av = el('aiLiveVideo');
        [fv, av].forEach(function (v) { try { if (v && v.srcObject && v.srcObject.getTracks) v.srcObject.getTracks().forEach(function (t) { try { t.stop(); } catch (e1) { } }); v.srcObject = null; } catch (e2) { } });
      } catch (e3) { }
      return true;
    } catch (e) { return false; }
  }
  function restoreLiveUi() {
    try {
      if (!KEEP.active) return false;
      var m = el('liveFullModal'); if (!m) return false;
      m.hidden = false;
      try { document.body.classList.add('liveFullOpen'); } catch (e0) { }
      var tx = el('liveFullText'), hint = el('liveFullHint'), rb = el('aiResultBox'), ring = el('liveFullRing');
      if (tx) { tx.textContent = KEEP.text; tx.hidden = KEEP.textHidden; }
      if (hint) hint.hidden = KEEP.hintHidden;
      if (rb) rb.hidden = KEEP.resultHidden;
      if (ring) ring.hidden = true;
      ringReset();
      return true;
    } catch (e) { return false; }
  }
  var reacqBusy = false;
  function reacquireCamera() {
    if (reacqBusy) return false;
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return false;
      reacqBusy = true;
      navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false }).then(function (stream) {
        reacqBusy = false;
        var fv = el('liveFullVideo'), av = el('aiLiveVideo');
        try { if (fv) { fv.srcObject = stream; if (fv.play) fv.play().catch(function () { }); } } catch (e0) { }
        try { if (av) { av.srcObject = stream; if (av.play) av.play().catch(function () { }); } } catch (e1) { }
        try { window.__v374LiveStream = stream; } catch (e2) { }
      }, function () { reacqBusy = false; });
      return true;
    } catch (e) { reacqBusy = false; return false; }
  }
  function wireKeepLive() {
    /* ① 캡처 단계(window) — index.html 숨김 처리보다 먼저 상태 저장 + 트랙 정리 */
    try {
      window.addEventListener('visibilitychange', function () {
        try { if (document.hidden) { saveLiveState(); } } catch (e0) { }
      }, true);
    } catch (e1) { }
    /* ② 버블 단계(window) — index.html 의 onAppPause(stopAiLive → liveFullClose) 가 돈 뒤 모달 UI 되살림 */
    try {
      window.addEventListener('visibilitychange', function () {
        try {
          if (document.hidden) { if (KEEP.active) { restoreLiveUi(); } }
          else if (KEEP.active) { restoreLiveUi(); reacquireCamera(); }
        } catch (e2) { }
      }, false);
    } catch (e3) { }
    /* ③ 네이티브가 직접 부르는 __onAppPause / __onAppResume 래핑 */
    try {
      if (typeof window.__onAppPause === 'function' && !window.__onAppPause.__v374wrap) {
        var oP = window.__onAppPause;
        var wP = function () { try { saveLiveState(); } catch (e0) { } var r = oP.apply(this, arguments); try { if (KEEP.active) restoreLiveUi(); } catch (e1) { } return r; };
        wP.__v374wrap = true; window.__onAppPause = wP;
      }
      if (typeof window.__onAppResume === 'function' && !window.__onAppResume.__v374wrap) {
        var oR = window.__onAppResume;
        var wR = function () { var r = oR.apply(this, arguments); try { if (KEEP.active) { restoreLiveUi(); reacquireCamera(); } } catch (e2) { } return r; };
        wR.__v374wrap = true; window.__onAppResume = wR;
      }
    } catch (e4) { }
    /* ④ 사용자가 직접 ✕/끄기로 닫으면 보존 상태 해제 */
    try {
      document.addEventListener('click', function (ev) {
        var tg = ev && ev.target;
        if (tg && tg.closest && tg.closest('#liveFullCloseBtn,#aiLiveStopBtn')) { KEEP.active = false; }
      }, true);
    } catch (e5) { }
    /* ⑤ 모달이 사용자에 의해 hidden 되면(닫힘) 보존 상태 해제 */
    try {
      var m = el('liveFullModal');
      if (m && typeof MutationObserver === 'function' && !m.__v374keep) {
        m.__v374keep = true;
        var mo = new MutationObserver(function () { if (m.hidden && !KEEP.holding) { setTimeout(function () { try { if (m.hidden) KEEP.active = false; } catch (e0) { } }, 120); } });
        mo.observe(m, { attributes: true, attributeFilter: ['hidden'] });
      }
    } catch (e6) { }
  }

  /* =====================================================================
     5. 선명도 게이트 훅 — 라이브 「이 화면 설명」 누를 때 흐리면 안내
     ===================================================================== */
  function wireClarity() {
    try {
      document.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target;
          if (!tg || !tg.closest) return;
          if (!tg.closest('#liveFullExplainBtn,#aiLiveExplainBtn')) return;
          var img = String(window.__jb299LastImg || '');
          if (!img) return;
          /* 캡처 시점에 마지막 프레임 선명도를 비동기로 재서 흐리면 안내(진행은 막지 않아 조작이 막히지 않게) */
          sharpness(img).then(function (v) {
            if (v < SHARP_MIN) { showSharpHint(true); toast('화면을 뚜렷하게 잡아 주세요'); }
            else showSharpHint(false);
          });
        } catch (e0) { }
      }, true);
      document.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target;
          var rb = tg && tg.closest ? tg.closest('#v374ShopRetry') : null;
          if (rb) { ev.preventDefault(); var img = String(window.__jb299LastImg || ''); SHOP.lastKey = ''; SHOP.last = null; if (img) shopStart(img); }
          var sb = tg && tg.closest ? tg.closest('[data-v374-shop-url]') : null;
          if (sb) {
            ev.preventDefault();
            var u = sb.getAttribute('data-v374-shop-url');
            if (u) openShopLink(u, sb.getAttribute('data-v374-shop-store') || '');
          }
          /* v400 108번: 알리 상품 카드 — affiliateUrl 우선, http(s) 주소만 연다 */
          var ab = tg && tg.closest ? tg.closest('[data-v400-ali-url]') : null;
          if (ab) {
            ev.preventDefault();
            var au = String(ab.getAttribute('data-v400-ali-url') || '');
            if (/^https?:\/\//i.test(au)) openShopLink(au, 'aliexpress');
          }
        } catch (e1) { }
      }, true);
    } catch (e) { }
  }
  function openShopLink(u, store) {
    try {
      if (window.jb311ShopOpenLink) { window.jb311ShopOpenLink(u, store || '🛍️'); return true; }
    } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openShopBrowser === 'function' && window.AndroidBridge.openShopBrowser(u, store || '', lang())) return true; } catch (e1) { }
    try { if (window.AndroidNative && typeof window.AndroidNative.openInAppBrowser === 'function' && window.AndroidNative.openInAppBrowser(u, store || '')) return true; } catch (e2) { }
    try { window.open(u, '_blank'); return true; } catch (e3) { }
    try { location.href = u; return true; } catch (e4) { }
    return false;
  }

  /* =====================================================================
     6. 워커 v374 — #42 🔄 다시 번역 · /translate/report · /rec/rank · /rec/click
     ===================================================================== */
  function postJson(path, body, timeoutMs) {
    var url = WORKER + path;
    var ctrl = null, signal; try { if (typeof AbortController !== 'undefined') { ctrl = new AbortController(); signal = ctrl.signal; } } catch (e0) { }
    var timer = setTimeout(function () { try { if (ctrl) ctrl.abort(); } catch (e1) { } }, timeoutMs || 15000);
    var init = { method: 'POST', headers: headersFor(url), body: JSON.stringify(body || {}) };
    if (signal) init.signal = signal;
    return fetch(url, init).then(function (r) { return r.text().then(function (raw) { var j = null; try { j = raw ? JSON.parse(raw) : null; } catch (e2) { } return { ok: r.ok && !!j && j.ok !== false, status: r.status, j: j || {} }; }); })
      .catch(function (e) { return { ok: false, status: 0, j: { error: (e && e.name) || 'network' } }; })
      .then(function (res) { try { clearTimeout(timer); if (ctrl) ctrl.abort(); } catch (e3) { } return res; });
  }
  function getJson(path, timeoutMs) {
    var url = WORKER + path;
    var ctrl = null, signal; try { if (typeof AbortController !== 'undefined') { ctrl = new AbortController(); signal = ctrl.signal; } } catch (e0) { }
    var timer = setTimeout(function () { try { if (ctrl) ctrl.abort(); } catch (e1) { } }, timeoutMs || 8000);
    var init = { method: 'GET', headers: headersFor(url, { 'Accept': 'application/json' }) };
    if (signal) init.signal = signal;
    return fetch(url, init).then(function (r) { return r.text().then(function (raw) { var j = null; try { j = raw ? JSON.parse(raw) : null; } catch (e2) { } return { ok: r.ok && !!j, status: r.status, j: j || {} }; }); })
      .catch(function () { return { ok: false, status: 0, j: {} }; })
      .then(function (res) { try { clearTimeout(timer); if (ctrl) ctrl.abort(); } catch (e3) { } return res; });
  }
  function pairOf() {
    var f = 'ko', t = 'en';
    try { f = String((el('srcBtn') && el('srcBtn').getAttribute('data-code')) || (el('srcLabel') && el('srcLabel').textContent) || 'auto'); } catch (e0) { }
    try { t = String((el('tgtBtn') && el('tgtBtn').getAttribute('data-code')) || (el('tgtLabel') && el('tgtLabel').textContent) || 'en'); } catch (e1) { }
    return { from: 'auto', to: t };
  }
  function retranslate(source, opts) {
    opts = opts || {};
    var src = String(source == null ? '' : source).trim();
    if (!src) return Promise.resolve({ ok: false, error: 'empty' });
    var p = pairOf();
    var body = { from: opts.from || p.from, to: opts.to || p.to, source: src.slice(0, 300) };
    if (opts.firstOut) body.firstOut = String(opts.firstOut).slice(0, 500);
    if (opts.situation) body.situation = String(opts.situation);
    if (opts.glossary) body.glossary = String(opts.glossary).slice(0, 500);
    /* v382 BYOK — 개인 키 있으면 Gemini 직접 · 잠금이면 고정 팝업 · 없으면 기존 워커 */
    try { if (window.jb382Byok && typeof window.jb382Byok.retranslate === 'function') { var __br = window.jb382Byok.retranslate(body); if (__br) return __br; } } catch (e382r) { }
    return postJson('/translate/retranslate', body, 16000).then(function (r) {
      if (!r.ok) return { ok: false, error: (r.j && r.j.error) || ('http_' + r.status) };
      var j = r.j;
      return { ok: true, pair: j.pair || '', source: j.source || src, first: String(j.first || ''), second: String(j.second || ''), changed: !!j.changed, masked: !!j.masked, engine: j.engine || '', model: j.model || '', cached: !!j.cached };
    });
  }
  function report(payload) {
    var o = payload || {};
    if (o.consent !== true) return Promise.resolve({ ok: false, error: 'no_consent' });
    var body = { from: o.from || 'auto', to: o.to || 'en', source: String(o.source || '').slice(0, 300), firstOut: String(o.firstOut || '').slice(0, 500), secondOut: String(o.secondOut || '').slice(0, 500), consent: true };
    return postJson('/translate/report', body, 10000).then(function (r) { return { ok: !!r.ok, candidate: !!(r.j && r.j.candidate), j: r.j }; });
  }
  var REC = { last: null, at: 0 };
  function recRank(country, month, situation, limit) {
    var q = '/rec/rank?country=' + encodeURIComponent(country || 'TH') + '&month=' + encodeURIComponent(month || (new Date().getMonth() + 1)) + '&situation=' + encodeURIComponent(situation || 'general') + '&limit=' + encodeURIComponent(limit || 10);
    return getJson(q, 7000).then(function (r) { if (r.ok) { REC.last = r.j; REC.at = Date.now(); } return r.ok ? r.j : { ok: false, error: 'http_' + r.status }; });
  }
  function recClick(country, month, itemId, situation) {
    return postJson('/rec/click', { country: country || 'TH', month: Number(month) || (new Date().getMonth() + 1), itemId: String(itemId || ''), situation: situation || 'general' }, 7000);
  }

  /* ---------- #42 🔄 다시 번역 버튼 UI ---------- */
  var CONSENT = null;
  function consentGiven() { try { CONSENT = localStorage.getItem(LS_CONSENT) === '1'; } catch (e) { CONSENT = false; } return CONSENT; }
  function ensureRetryUi() {
    try {
      var out = el('out'); if (!out) return false;
      if (el('v374RetryRow')) {
        /* 번역 결과가 비었으면 버튼 숨김 */
        var has = !out.classList.contains('empty') && String(out.textContent || '').trim().length > 0;
        el('v374RetryRow').hidden = !has;
        return true;
      }
      var row = document.createElement('div'); row.id = 'v374RetryRow'; row.hidden = true;
      row.innerHTML = '<button type="button" id="v374RetryBtn" aria-label="다시 번역">🔄 다시 번역</button>';
      if (out.parentNode) out.parentNode.insertBefore(row, out.nextSibling);
      el('v374RetryBtn').addEventListener('click', function () {
        try { if (window.jb382Byok && typeof window.jb382Byok.gate === 'function' && !window.jb382Byok.gate('retranslate')) return; } catch (e382g) { }
        if (consentGiven()) doRetranslate();
        else openConsentModal();
      });
      return true;
    } catch (e) { return false; }
  }
  function openConsentModal() {
    try {
      var m = el('v374ConsentModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v374ConsentModal'; m.hidden = true;
        m.innerHTML = '<div class="v374cmCard" role="dialog" aria-modal="true"><b>번역 품질을 높이는 데 이 문장을 쓸까요?</b><p>동의하면 오번역 사례를 익명으로 모아 더 나은 번역을 만드는 데 씁니다 (이메일·전화·카드번호는 자동으로 가려요). 설정에서 언제든 끌 수 있어요.</p><div class="v374cmBtns"><button type="button" id="v374ConsentNo">취소</button><button type="button" class="pri" id="v374ConsentYes">동의</button></div></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) { if (ev.target === m) m.hidden = true; });
        el('v374ConsentNo').addEventListener('click', function () { m.hidden = true; });
        el('v374ConsentYes').addEventListener('click', function () {
          try { localStorage.setItem(LS_CONSENT, '1'); } catch (e0) { }
          m.hidden = true; doRetranslate();
        });
      }
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  var retryBusy = false;
  function doRetranslate() {
    if (retryBusy) return;
    try { if (window.jb382Byok && typeof window.jb382Byok.gate === 'function' && !window.jb382Byok.gate('retranslate')) return; } catch (e382g2) { }
    var inp = el('input'), out = el('out'); if (!inp || !out) return;
    var src = String(inp.value || '').trim(); var first = String(out.textContent || '').trim();
    if (!src) { toast('먼저 번역할 문장을 적어 주세요'); return; }
    retryBusy = true; var btn = el('v374RetryBtn'); if (btn) { btn.disabled = true; btn.textContent = '🔄 다시 번역 중…'; }
    var p = pairOf();
    retranslate(src, { from: p.from, to: p.to, firstOut: first }).then(function (r) {
      retryBusy = false; if (btn) { btn.disabled = false; btn.textContent = '🔄 다시 번역'; }
      if (!r.ok) { if (r.error === 'byok_locked' || r.error === 'byok_error') return; /* v382: 이미 안내 팝업/토스트를 띄웠다 */ toast('다시 번역하지 못했어요' + (r.error ? ' · ' + r.error : '')); return; }
      if (r.second) {
        out.textContent = r.second; try { out.classList.remove('empty'); } catch (e0) { }
        toast(r.changed ? '더 자연스럽게 다시 번역했어요' : '이미 자연스러운 번역이에요');
      } else toast('다시 번역할 문장이 없어요');
      if (consentGiven()) report({ from: p.from, to: p.to, source: src, firstOut: first, secondOut: r.second, consent: true });
    });
  }

  /* ---------- v400 108번 CSS · 이미지 실패 폴백 · 결과 표시 여부 ---------- */
  function injectCss() {
    try {
      if (el('v400LensCss')) return;
      var st = document.createElement('style'); st.id = 'v400LensCss';
      st.textContent =
        '.v400AliSec{margin-top:10px;padding-top:9px;border-top:1px solid rgba(255,255,255,.16)}' +
        '.v400AliHead{font-size:12.5px;font-weight:900;color:#fde68a;margin-bottom:6px}' +
        '.v400AliList{display:flex;flex-direction:column;gap:7px}' +
        '.v400AliCard{display:flex;gap:9px;width:100%;box-sizing:border-box;padding:7px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(30,41,59,.72);color:#f8fafc;text-align:left;font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v400AliImgBox{flex:none;width:62px;height:62px;border-radius:9px;overflow:hidden;background:rgba(255,255,255,.08);display:flex;align-items:center;justify-content:center}' +
        '.v400AliImg{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v400AliPh{font-size:10.5px;font-weight:700;color:#94a3b8;text-align:center;line-height:1.25;padding:2px}' +
        '.v400AliPh[hidden]{display:none}' +
        '.v400AliBody{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}' +
        '.v400AliTitle{font-size:12px;font-weight:800;line-height:1.35;color:#fff;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}' +
        '.v400AliPriceRow{display:flex;align-items:baseline;gap:6px;flex-wrap:wrap}' +
        '.v400AliPrice{font-size:13.5px;font-weight:900;color:#fde68a}' +
        '.v400AliOrig{font-size:11px;font-weight:700;color:#94a3b8;text-decoration:line-through}' +
        '.v400AliMeta{font-size:11px;font-weight:700;color:#cbd5e1}' +
        '.v400AliShop{font-size:10.5px;font-weight:700;color:#94a3b8}' +
        /* v400 107: 14초 대기 문구가 단어 중간에서 줄바꿈되지 않게 */
        '#liveFullModal #liveFullRing{max-width:calc(100vw - 24px)}' +
        '#liveFullModal #liveFullRing .rgTx{word-break:keep-all;white-space:nowrap;line-height:1.3;letter-spacing:-.2px}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  window.v400AliImgErr = function (img) {
    try {
      if (!img) return;
      img.onerror = null;
      try { img.style.display = 'none'; } catch (e0) { }
      var box = img.parentNode;
      if (box) { var ph = box.querySelector ? box.querySelector('.v400AliPh') : null; if (ph) ph.hidden = false; }
    } catch (e) { }
  };
  /* v400 107번 B: BYOK 오류 때 결과가 이미 보이는지 — 화면 전체 모달 대신 한 줄 배너 판단용 */
  function resultsVisible() {
    try {
      var live = el('liveFullModal');
      if (live && !live.hidden) {
        var shop = el('v374ShopCard');
        if (shop && !shop.hidden && shop.querySelector('[data-v374-shop-url],.v400AliCard,.v374ShopItem')) return true;
        var tx = el('liveFullText'); if (tx && !tx.hidden && String(tx.textContent || '').trim()) return true;
        var card = el('v217LiveCard'); if (card && !card.hidden && card.querySelector('.v217prod,.v217pvTtl,.v400AliCard,[data-v374-shop-url]')) return true;
        var rb = el('aiResultBox'); if (rb && !rb.hidden && String(rb.textContent || '').trim()) return true;
      }
      return false;
    } catch (e) { return false; }
  }

  /* ---------- 초기화 ---------- */
  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (eCss) { }
    try { watchShop(); } catch (e0) { }
    try { wireKeepLive(); } catch (e1) { }
    try { wireClarity(); } catch (e2) { }
    try { ensureRetryUi(); } catch (e3) { }
    try { setInterval(function () { try { if (typeof document !== 'undefined' && document.hidden) return; watchdog(); watchShop(); ensureRetryUi(); } catch (e4) { } }, 900); } catch (e5) { }
    try { setTimeout(function () { try { recRank('TH', (new Date()).getMonth() + 1, 'general', 10); } catch (e6) { } }, 2600); } catch (e7) { }
  }
  window.jb374Lens = {
    version: VERSION, WORKER: WORKER, SHARP_MIN: SHARP_MIN,
    imageSearch: imageSearch, sharpness: sharpness, sharpnessFromEl: sharpnessFromEl, clarityGate: clarityGate,
    retranslate: retranslate, report: report, recRank: recRank, recClick: recClick,
    shopStart: shopStart, sanitizeCard: sanitizeCard, looksRawJson: looksRawJson, cleanJsonText: cleanJsonText,
    keepLive: { save: saveLiveState, restore: restoreLiveUi, state: function () { return KEEP; }, reacquire: reacquireCamera },
    ali: { normalize: normalizeAliProducts, cardHtml: aliCardHtml, sectionHtml: aliSectionHtml, fmtPrice: fmtPriceText, openUrl: aliOpenUrlOf },
    resultsVisible: resultsVisible,
    watchdog: watchdog, ringState: function () { return { since: ringSince, soft: ringSoft }; }, ringReset: ringReset,
    limits: { timeoutMs: TIMEOUT_MS, softMs: LENS_SOFT_MS, watchdogMs: LENS_WATCHDOG_MS, waitText: LENS_WAIT_TXT },
    setSharpMin: function (n) { var v = Number(n); if (isFinite(v) && v >= 0) SHARP_MIN = v; return SHARP_MIN; },
    retry: { doRetranslate: doRetranslate, consentGiven: consentGiven, openConsent: openConsentModal },
    ui: function () { return { shop: SHOP, rec: REC, live: KEEP, sharpMin: SHARP_MIN }; }
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
