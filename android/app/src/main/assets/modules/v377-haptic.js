/* =====================================================================
   v377 ① 📳 탭 진동(햅틱) 보강 — modules/v377-haptic.js (v377Loader)
     · jb374Haptic 래퍼 — 같은 종류 60ms 안 중복 진동 무시(스와이프 클릭·겹친 리스너 중복 방지)
       · tap → AndroidBridge.hapticFeedback('tap') = v377 네이티브 VibrationEffect.createOneShot(13ms, 진폭 190)
               실패/없음 → navigator.vibrate(15) 폴백 (v374 haptic 안에 유지)
       · long → 기존 v375 래퍼(native oneShot 50ms, 240 · vibrate(45) 폴백) 그대로
     · 캡처 위임 리스너 1개(pointerdown)만 등록 — 중복 리스너 없음
       (a) BeeChat 하단 탭(.ch3-tab · [data-act="tab"][data-tab]) — 비활성/PRO 안내 토스트 때도 진동
       (b) 비서 홈 격자 타일(#v214IconGrid 내부 타일 버튼)
       (c) 비서 헤더 우상단 버튼(.aihead button — 🌤️ 날씨 · Pro · 🎨 배경 · ⚙️ 설정)
       (d) 전체 도구 · 전체 메뉴 열림(#v240AllToolsBtn · #v234DrawerBtn · [data-v269-run="alltools"])
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 377;
  if (window.jb377Haptic) return;

  var lastKind = '', lastAt = 0, seq = 0;
  function bridge() { try { return window.AndroidBridge || null; } catch (e) { return null; } }

  /* v377 네이티브 tap 직접 진동 우선 — 실패하면 navigator.vibrate(15) 폴백 */
  function paintTap() {
    try {
      var B = bridge();
      if (B && typeof B.hapticFeedback === 'function') { if (B.hapticFeedback('tap')) return true; }
      if (B && typeof B.haptic === 'function') { if (B.haptic(15)) return true; }
    } catch (e0) { }
    try { if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') { navigator.vibrate(15); return true; } } catch (e1) { }
    return false;
  }

  function installWrapper() {
    try {
      var prev = window.jb374Haptic;
      if (typeof prev !== 'function' || prev.__v377) return false;
      var w = function (kind) {
        var k = String(kind || 'tap').toLowerCase();
        var isLong = (k === 'long' || k === 'longpress' || k === 'long_press');
        lastKind = isLong ? 'long' : 'tap'; lastAt = Date.now(); seq++;
        if (isLong) { try { return prev.apply(this, arguments); } catch (e0) { } }
        return paintTap();
      };
      w.__v377 = true;
      window.jb374Haptic = w;
      return true;
    } catch (e) { return false; }
  }

  function inGridTile(tg) {
    try {
      var grid = tg.closest ? tg.closest('#v214IconGrid') : null;
      if (!grid) return false;
      var tile = tg.closest ? tg.closest('button,[role="button"],.v214cell,.v265cell,.v209item,.v356folder') : null;
      if (!tile) return false;
      return grid === tile || (grid.contains ? grid.contains(tile) : true);
    } catch (e) { return false; }
  }
  function hitTarget(tg) {
    if (!tg || !tg.closest) return '';
    try {
      if (tg.closest('input,textarea,select,[contenteditable="true"]')) return '';
      if (tg.closest('.ch3-tab,.ch3-tabs [data-act="tab"],[data-act="tab"][data-tab]')) return 'ch3tab';
      if (inGridTile(tg)) return 'grid';
      if (tg.closest('#aiModal .aihead button,#v357WxBtn,#v240AiProLink,#aiSettingsBtn,#v265BgBtn')) return 'aihead';
      if (tg.closest('#v240AllToolsBtn,#v240AllToolsCell,#v234DrawerBtn,[data-v269-run="alltools"]')) return 'alltools';
    } catch (e) { }
    return '';
  }
  function onDown(ev) {
    try {
      if (ev && ev.button != null && ev.button !== 0) return;
      var hit = hitTarget(ev && ev.target);
      if (!hit) return;
      if (typeof window.jb374Haptic === 'function') window.jb374Haptic('tap');
    } catch (e0) { }
  }
  function wire() {
    if (window.__v377HapticWire) return false;
    window.__v377HapticWire = true;
    document.addEventListener('pointerdown', onDown, true);
    return true;
  }

  window.jb377Haptic = {
    version: VERSION,
    hitTarget: hitTarget,
    tap: paintTap,
    onDown: onDown,
    rewrap: installWrapper,
    wire: wire,
    last: function () { return { kind: lastKind, at: lastAt, seq: seq }; }
  };
  installWrapper();
  if (typeof document !== 'undefined') wire();
})();
