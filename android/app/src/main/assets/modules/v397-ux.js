/* =====================================================================
   v397 June bee (1.0.197 / 397) — 할인가·지도검색·저장 토스트·카테고리 통일·드롭다운/PIN·hero·회원 탈퇴
   ---------------------------------------------------------------------
   · 85번 품목 할인 UI CSS · 예약 카드 스냅샷 취소선/강조 CSS
   · 89번 오너 모드 [지도 검색] — 구글 지도 열기 + OSM Nominatim 무료 검색 시트(주소 · lat/lng · 구글 지도 링크 채움)
   · 90번 "저장되었습니다" 토스트 — 오너 시트(z 100060) 위 #v397Toast(z 100300) · 저장 버튼 '저장됨' 피드백
   · 92번 [가게명 ▾] 드롭다운 + [직원|사장] + [🔒] PIN 잠금(로컬 해시 저장 · 사장 계정 확인 후 재설정) · 직원 모드 잠금
   · 82번 hero 전환 효과 12종 CSS · 상단 화이트 그라데이션 72px · 본문 시트 라운딩(-20px · 20px 20px 0 0)
   · Play 출시: 설정(#setModal) 맨 아래 개인정보처리방침(privacy.html) + 회원 탈퇴(2단계 확인 → mailto 폴백)
   · index.html 무증가 — v347-gems v397-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb397Ux) return;
  var VERSION = 397;
  var LS_PIN = 'jb397_owner_pin_v1';
  var OWNER_MAIL = 'junbeesupport@gmail.com';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function toast(m, kind) {
    try {
      if (typeof window.jb397Toast === 'function') { window.jb397Toast(m, kind); return; }
      if (window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.toast === 'function') { JB_CH3_MESSENGER.toast(m); return; }
    } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e2) { }
  }
  function openExt(u) {
    u = String(u || ''); if (!u) return false;
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openInAppBrowser === 'function') { window.AndroidBridge.openInAppBrowser(u, '지도 검색'); return true; } } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function') { window.AndroidBridge.openExternal(u); return true; } } catch (e1) { }
    try { if (window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function') { window.AndroidNative.openExternalUrl(u); return true; } } catch (e2) { }
    try { if (typeof window.open === 'function') { window.open(u, '_blank'); return true; } } catch (e3) { }
    try { location.href = u; return true; } catch (e4) { }
    return false;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v397UxCss')) return;
      var st = document.createElement('style'); st.id = 'v397UxCss';
      st.textContent =
        /* ---------- 90번 토스트 (오너 시트 100060 위) ---------- */
        '#v397Toast{position:fixed;left:50%;top:calc(18px + env(safe-area-inset-top,0px));transform:translate(-50%,-14px);z-index:100300;max-width:88vw;padding:12px 18px;border-radius:14px;background:#1F2937;color:#fff;font-size:14px;font-weight:900;line-height:1.35;text-align:center;box-shadow:0 6px 22px rgba(0,0,0,.34);opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease;word-break:keep-all}' +
        '#v397Toast.show{opacity:1;transform:translate(-50%,0)}' +
        '#v397Toast.err{background:#B91C1C}' +
        '#v397Toast.ok{background:#166534}' +
        /* ---------- 89번 주소 + [지도 검색] ---------- */
        '.v397AddrRow{display:flex;align-items:center;gap:6px}' +
        '.v397AddrRow input{flex:1 1 auto;min-width:0}' +
        '.v397MapBtn{flex:none;min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid #B45309;background:#FFF7D6;color:#7C4A03;font-family:inherit;font-size:13px;font-weight:900;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v397MapBtn{background:#4a3506;color:#fde68a;border-color:#B8860B}' +
        '#v397MapSheet{position:fixed;inset:0;z-index:100120;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v397MapSheet[hidden]{display:none!important}' +
        '.v397SheetCard{width:100%;max-width:460px;max-height:86dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:14px 14px calc(18px + env(safe-area-inset-bottom,0px));box-sizing:border-box;display:flex;flex-direction:column;gap:10px}' +
        'html[data-theme="dark"] .v397SheetCard{background:#1D212A;color:#F2F4F8}' +
        '.v397SheetHead{display:flex;align-items:center;gap:8px}' +
        '.v397SheetHead b{flex:1;font-size:17px;font-weight:900}' +
        '.v397SheetX{width:36px;height:36px;border-radius:50%;border:0;background:rgba(128,128,128,.16);color:inherit;font-family:inherit;font-size:17px;font-weight:900;cursor:pointer}' +
        '.v397MapHint{margin:0;font-size:12.5px;font-weight:700;line-height:1.5;color:#6B7280;word-break:keep-all}' +
        'html[data-theme="dark"] .v397MapHint{color:#AAB3C2}' +
        '.v397MapGoogleBtn{width:100%;min-height:46px;border-radius:14px;border:0;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:14.5px;font-weight:900;cursor:pointer}' +
        '.v397MapRow{display:flex;gap:6px}' +
        '.v397MapRow input{flex:1;min-width:0;min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14.5px;box-sizing:border-box}' +
        '.v397MapGo{flex:none;min-height:44px;padding:0 14px;border-radius:12px;border:1.5px solid #B45309;background:#FFF7D6;color:#7C4A03;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v397MapGo{background:#4a3506;color:#fde68a}' +
        '.v397MapStatus{font-size:12.5px;font-weight:800;color:#6B7280;min-height:18px}' +
        '.v397MapList{display:flex;flex-direction:column;gap:6px}' +
        '.v397MapItem{width:100%;text-align:left;padding:10px 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;cursor:pointer;display:flex;flex-direction:column;gap:3px}' +
        '.v397MapItem b{font-size:13.5px;font-weight:900;line-height:1.4;word-break:keep-all}' +
        '.v397MapItem small{font-size:11.5px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v397MapItem small{color:#AAB3C2}' +
        /* ---------- 92번 오너 상단 드롭다운 · 직원|사장 · 잠금 ---------- */
        '.v397OwnerHead{gap:4px!important}' +
        '.v397DdWrap{position:relative;flex:1 1 auto;min-width:0}' +
        '.v397DdBtn{display:flex;align-items:center;gap:4px;max-width:100%;min-height:38px;padding:0 6px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:15.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v397DdName{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v397DdCaret{font-style:normal;font-size:11px;opacity:.75}' +
        '.v397DdMenu{position:absolute;left:0;top:100%;margin-top:2px;z-index:30!important;min-width:200px;max-width:78vw;max-height:260px;overflow-y:auto!important;overflow-x:auto!important;display:flex!important;flex-direction:column!important;gap:4px;padding:6px;border-radius:14px;border:1.5px solid rgba(128,128,128,.3);background:#fff;color:#111318;box-shadow:0 8px 24px rgba(0,0,0,.22);box-sizing:border-box}' +
        'html[data-theme="dark"] .v397DdMenu{background:#1C2028;color:#F2F4F8;border-color:#3B4354}' +
        '.v397DdMenu[hidden]{display:none!important}' +
        '#v393BranchTabs.v397DdMenu{flex-wrap:nowrap!important}' +
        '.v397DdItem{flex:0 0 auto!important;display:flex!important;align-items:center;gap:6px;width:100%;min-height:40px;padding:0 10px!important;border-radius:10px!important;border:1.5px solid transparent!important;background:transparent!important;color:inherit!important;font-size:14px!important;font-weight:800!important;text-align:left;white-space:nowrap;cursor:pointer}' +
        '.v397DdItem.on{border-color:#F59E0B!important;background:#FFF7D6!important;color:#7C4A03!important}' +
        'html[data-theme="dark"] .v397DdItem.on{background:#4a3506!important;color:#fde68a!important}' +
        '.v397DdItemName{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}' +
        '.v397DdCheck{font-style:normal;font-weight:900;color:#B45309}' +
        '.v397HeadRight{flex:none;display:flex;align-items:center;gap:4px}' +
        '.v397HeadAdd{width:32px;height:32px;min-width:32px;border-radius:50%;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:18px;font-weight:900;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0}' +
        '.v397HeadAdd.locked,.v397HeadAdd:disabled{opacity:.35}' +
        '.v397RoleSeg{display:inline-flex;border-radius:999px;border:1.5px solid rgba(128,128,128,.4);overflow:hidden}' +
        '.v397RoleBtn{min-height:30px;padding:0 8px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v397RoleBtn.on{background:#2B2110;color:#FFD43B}' +
        '.v397RoleBtn.owner.on{background:#F59E0B;color:#2B1D00}' +
        'html[data-theme="dark"] .v397RoleBtn.on{background:#FFD43B;color:#171200}' +
        '.v397LockBtn{width:32px;height:32px;border-radius:50%;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:14px;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0}' +
        '.v397LockBtn.locked{background:#FEE2E2;border-color:#DC2626}' +
        'html[data-theme="dark"] .v397LockBtn.locked{background:#4c1d1d}' +
        '.v397LockBanner{margin:0 0 10px;padding:11px 12px;border-radius:14px;border:1.5px solid #DC2626;background:#FEF2F2;color:#7F1D1D;display:flex;flex-direction:column;gap:6px;font-size:12.5px;font-weight:800;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v397LockBanner{background:#3a1414;color:#fecaca;border-color:#B91C1C}' +
        '.v397LockBanner b{font-size:14px;font-weight:900}' +
        '.v397LockUnlockBtn{align-self:flex-start;min-height:40px;padding:0 12px;border-radius:11px;border:1.5px solid #B45309;background:#FFF7D6;color:#7C4A03;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v397LockUnlockBtn{background:#4a3506;color:#fde68a}' +
        '.v397StaffNote{margin:0 0 10px;padding:8px 11px;border-radius:12px;border:1.5px solid #F59E0B;background:rgba(255,212,59,.14);color:#7C4A03;font-size:12.5px;font-weight:800}' +
        'html[data-theme="dark"] .v397StaffNote{background:#3a2f06;color:#fde68a}' +
        '.v397BodyLocked .v381SecEditor,.v397BodyLocked .v397ItemDisc{opacity:.6}' +
        '.v397BodyLocked input:disabled,.v397BodyLocked select:disabled,.v397BodyLocked textarea:disabled,.v397BodyLocked button:disabled{opacity:.5;cursor:not-allowed}' +
        /* PIN 모달 */
        '#v397PinModal{position:fixed;inset:0;z-index:100150;display:flex;align-items:center;justify-content:center;background:rgba(10,12,16,.6);padding:16px;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v397PinModal[hidden]{display:none!important}' +
        '.v397PinCard{width:100%;max-width:380px;background:#fff;color:#111318;border-radius:18px;padding:16px 16px 14px;box-sizing:border-box;display:flex;flex-direction:column;gap:10px;box-shadow:0 12px 34px rgba(0,0,0,.35)}' +
        'html[data-theme="dark"] .v397PinCard{background:#1C2028;color:#F2F4F8}' +
        '.v397PinCard>b{font-size:17px;font-weight:900}' +
        '.v397PinCard p{margin:0;font-size:12.5px;font-weight:700;line-height:1.5;color:#6B7280;word-break:keep-all}' +
        'html[data-theme="dark"] .v397PinCard p{color:#AAB3C2}' +
        '.v397PinCard input{width:100%;box-sizing:border-box;min-height:46px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:18px;font-weight:900;letter-spacing:4px;text-align:center}' +
        '.v397PinErr{min-height:18px;font-size:12.5px;font-weight:800;color:#B91C1C}' +
        'html[data-theme="dark"] .v397PinErr{color:#fca5a5}' +
        '.v397PinRow{display:flex;gap:8px}' +
        '.v397PinRow button{flex:1;min-height:46px;border-radius:12px;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v397PinCancel{border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit}' +
        '.v397PinOk{border:0;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00}' +
        '.v397PinLink{align-self:center;border:0;background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:800;text-decoration:underline;cursor:pointer;opacity:.8;padding:4px}' +
        /* ---------- 85번 품목 할인 UI + 카드 ---------- */
        '.v397ItemDisc{margin:4px 0 2px;padding:9px 10px;border-radius:12px;border:1.5px dashed rgba(128,128,128,.35);display:flex;flex-direction:column;gap:7px}' +
        '.v397ItemDisc.on{border-style:solid;border-color:#F59E0B;background:rgba(255,212,59,.12)}' +
        'html[data-theme="dark"] .v397ItemDisc.on{background:#3a2f06}' +
        '.v397DiscSwitch{display:inline-flex;align-items:center;gap:7px;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '.v397DiscSwitch input{width:20px;height:20px;accent-color:#F59E0B}' +
        '.v397DiscRow{display:flex;gap:8px}' +
        '.v397DiscFld{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:3px;font-size:12px;font-weight:800}' +
        '.v397DiscFld span{color:#6B7280}' +
        'html[data-theme="dark"] .v397DiscFld span{color:#AAB3C2}' +
        '.v397DiscFld input{width:100%;box-sizing:border-box;min-height:40px;padding:0 8px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14.5px;font-weight:800}' +
        '.v397DiscPrev{font-size:12px;font-weight:800;color:#B45309;line-height:1.4;word-break:keep-all}' +
        'html[data-theme="dark"] .v397DiscPrev{color:#fde68a}' +
        '.v397DiscWrap{display:inline-flex;align-items:baseline;gap:4px;flex-wrap:wrap}' +
        '.v397Orig{color:#6B7280;font-weight:700;text-decoration:line-through}' +
        'html[data-theme="dark"] .v397Orig{color:#9AA4B5}' +
        '.v397SaleAmt{color:#DC2626;font-weight:900}' +
        'html[data-theme="dark"] .v397SaleAmt{color:#fca5a5}' +
        '.v397DiscBadge{display:inline-flex;align-items:center;padding:1px 6px;border-radius:999px;background:#FEE2E2;color:#B91C1C;font-style:normal;font-size:10.5px;font-weight:900;line-height:1.4;white-space:nowrap}' +
        'html[data-theme="dark"] .v397DiscBadge{background:#4c1d1d;color:#fca5a5}' +
        '.v397DiscLine{flex-wrap:wrap}' +
        /* ---------- 82번 hero 효과 12종 · 그라데이션 · 라운딩 ---------- */
        '#ch3App .v397Hero:before{content:"";position:absolute;left:0;right:0;top:0;height:72px;background:linear-gradient(180deg,#fff 0%,rgba(255,255,255,.86) 34%,rgba(255,255,255,0) 100%);z-index:2;pointer-events:none}' +
        'html[data-theme="dark"] #ch3App .v397Hero:before{background:linear-gradient(180deg,#12141A 0%,rgba(18,20,26,.82) 34%,rgba(18,20,26,0) 100%)}' +
        '#ch3App .v386Detail > .v386DHead{margin-top:-20px;border-radius:20px 20px 0 0;background:#fff;position:relative;z-index:3;padding-top:22px}' +
        'html[data-theme="dark"] #ch3App .v386Detail > .v386DHead{background:#16191F}' +
        'html[data-theme="light"] #ch3App .v386Detail > .v386DHead{background:#fff}' +
        '#ch3App .v397Hero[data-fx="fade"] .v391HeroTrack .v386HeroSlide{opacity:0;transform:none;transition:opacity .85s ease}' +
        '#ch3App .v397Hero[data-fx="fade"] .v391HeroTrack .v386HeroSlide.on{opacity:1;z-index:2}' +
        '#ch3App .v397Hero[data-fx="fade"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="slide_x"] .v391HeroTrack .v386HeroSlide{opacity:1;transform:translateX(100%);transition:transform .62s cubic-bezier(.22,.75,.25,1),opacity .35s ease;z-index:1}' +
        '#ch3App .v397Hero[data-fx="slide_x"] .v391HeroTrack .v386HeroSlide.on{transform:translateX(0);z-index:2;opacity:1}' +
        '#ch3App .v397Hero[data-fx="slide_x"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="slide_y"] .v391HeroTrack .v386HeroSlide{opacity:1;transform:translateY(100%);transition:transform .62s cubic-bezier(.22,.75,.25,1),opacity .35s ease;z-index:1}' +
        '#ch3App .v397Hero[data-fx="slide_y"] .v391HeroTrack .v386HeroSlide.on{transform:translateY(0);z-index:2;opacity:1}' +
        '#ch3App .v397Hero[data-fx="slide_y"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="zoom_cut"] .v391HeroTrack .v386HeroSlide{opacity:0;transform:scale(1.28);transition:opacity .26s ease,transform .55s cubic-bezier(.2,.7,.2,1);z-index:1}' +
        '#ch3App .v397Hero[data-fx="zoom_cut"] .v391HeroTrack .v386HeroSlide.on{opacity:1;transform:scale(1);z-index:2}' +
        '#ch3App .v397Hero[data-fx="zoom_cut"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="pan_kb"] .v391HeroTrack .v391ZoomIn .v388Ken{animation:v397PanA 4.2s linear both}' +
        '#ch3App .v397Hero[data-fx="pan_kb"] .v391HeroTrack .v391ZoomOut .v388Ken{animation:v397PanB 4.2s linear both}' +
        '@keyframes v397PanA{0%{transform:scale(1.12) translateX(-2.2%)}100%{transform:scale(1.12) translateX(2.2%)}}' +
        '@keyframes v397PanB{0%{transform:scale(1.12) translateX(2.2%)}100%{transform:scale(1.12) translateX(-2.2%)}}' +
        '#ch3App .v397Hero[data-fx="card_stack"] .v391HeroTrack .v386HeroSlide{opacity:0;transform:translateY(28px) scale(.9) rotate(-1.5deg);transition:transform .6s cubic-bezier(.2,.75,.2,1),opacity .5s ease;z-index:1}' +
        '#ch3App .v397Hero[data-fx="card_stack"] .v391HeroTrack .v386HeroSlide.on{opacity:1;transform:translateY(0) scale(1) rotate(0deg);z-index:2}' +
        '#ch3App .v397Hero[data-fx="card_stack"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="blur_fade"] .v391HeroTrack .v386HeroSlide{opacity:0;filter:blur(16px);transform:none;transition:opacity .8s ease,filter .8s ease}' +
        '#ch3App .v397Hero[data-fx="blur_fade"] .v391HeroTrack .v386HeroSlide.on{opacity:1;filter:blur(0);z-index:2}' +
        '#ch3App .v397Hero[data-fx="blur_fade"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="wipe"] .v391HeroTrack .v386HeroSlide{opacity:1;clip-path:inset(0 100% 0 0);transition:clip-path .75s cubic-bezier(.3,.7,.2,1);z-index:1}' +
        '#ch3App .v397Hero[data-fx="wipe"] .v391HeroTrack .v386HeroSlide.on{clip-path:inset(0 0 0 0);z-index:2}' +
        '#ch3App .v397Hero[data-fx="wipe"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="flip"] .v391HeroTrack{perspective:1200px}' +
        '#ch3App .v397Hero[data-fx="flip"] .v391HeroTrack .v386HeroSlide{opacity:0;transform:rotateY(82deg);backface-visibility:hidden;transition:transform .7s cubic-bezier(.25,.8,.25,1),opacity .35s ease;z-index:1}' +
        '#ch3App .v397Hero[data-fx="flip"] .v391HeroTrack .v386HeroSlide.on{opacity:1;transform:rotateY(0deg);z-index:2}' +
        '#ch3App .v397Hero[data-fx="flip"] .v391HeroTrack .v388Ken{animation:none!important}' +
        '#ch3App .v397Hero[data-fx="none"] .v391HeroTrack .v386HeroSlide{transition:none!important;transform:none}' +
        '#ch3App .v397Hero[data-fx="none"] .v391HeroTrack .v388Ken{animation:none!important}' +
        /* 홍보 영상 제목 숨김(백업) */
        '#ch3App .v388PromoVidHead{display:none!important}' +
        /* ---------- Play 출시: 개인정보처리방침 · 회원 탈퇴 ---------- */
        '.v397LegalBox{margin:10px 0 8px;padding:10px 11px;border:1.5px solid var(--line,#D1D5DB);border-radius:14px;background:var(--bg,#F8FAFC);display:flex;flex-direction:column;gap:8px}' +
        '.v397LegalLink{display:flex;align-items:center;justify-content:center;min-height:42px;border-radius:11px;border:1.5px solid rgba(128,128,128,.35);color:inherit;font-size:13px;font-weight:900;text-decoration:none}' +
        '.v397WithdrawBtn{min-height:42px;border-radius:11px;border:1.5px solid #DC2626;background:transparent;color:#DC2626;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '#v397WithdrawModal{position:fixed;inset:0;z-index:100200;display:flex;align-items:center;justify-content:center;background:rgba(10,12,16,.62);padding:16px;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v397WithdrawModal[hidden]{display:none!important}' +
        '.v397WdCard{width:100%;max-width:400px;background:#fff;color:#111318;border-radius:18px;padding:16px;box-sizing:border-box;display:flex;flex-direction:column;gap:10px;box-shadow:0 12px 34px rgba(0,0,0,.35)}' +
        'html[data-theme="dark"] .v397WdCard{background:#1C2028;color:#F2F4F8}' +
        '.v397WdCard>b{font-size:17px;font-weight:900}' +
        '.v397WdCard p{margin:0;font-size:12.5px;font-weight:700;line-height:1.55;color:#4B5563;word-break:keep-all}' +
        'html[data-theme="dark"] .v397WdCard p{color:#BAC2CF}' +
        '.v397WdList{margin:0;padding-left:18px;font-size:12.5px;font-weight:700;line-height:1.6;color:#4B5563}' +
        'html[data-theme="dark"] .v397WdList{color:#BAC2CF}' +
        '.v397WdBtns{display:flex;gap:8px}' +
        '.v397WdBtns button{flex:1;min-height:46px;border-radius:12px;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v397WdNo{border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit}' +
        '.v397WdGo{border:0;background:#DC2626;color:#fff}' +
        '.v397WdInfo{padding:9px 11px;border-radius:11px;background:rgba(128,128,128,.12);font-size:12px;font-weight:800;line-height:1.5;word-break:break-all}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     90번 토스트 — 오너 시트 위 z 100300 · 저장 버튼 '저장됨' 잠깐 피드백
     ===================================================================== */
  var toastT = 0;
  window.jb397Toast = function (msg, kind) {
    try {
      msg = String(msg == null ? '' : msg).trim(); if (!msg) return;
      if (!kind && /못했|실패|오류|입력해 주세요|없어요/.test(msg)) kind = 'err';
      var t = el('v397Toast');
      if (!t) { t = document.createElement('div'); t.id = 'v397Toast'; t.className = 'v397Toast'; t.setAttribute('role', 'status'); t.setAttribute('aria-live', 'polite'); (document.body || document.documentElement).appendChild(t); }
      t.textContent = msg;
      t.className = 'v397Toast' + (kind === 'err' ? ' err' : (kind === 'ok' ? ' ok' : ''));
      /* 다음 프레임에 show — transition 이 걸리도록 */
      void t.offsetWidth;
      t.className += ' show';
      if (toastT) { try { clearTimeout(toastT); } catch (e0) { } }
      toastT = setTimeout(function () { try { var t2 = el('v397Toast'); if (t2) t2.className = 'v397Toast'; } catch (e1) { } }, kind === 'err' ? 3200 : 2200);
    } catch (e) { }
  };
  var SAVE_LABEL = { v381OBBasicSave: '가게 정보 저장', v381OSecSave: '섹션 · 품목 저장', v381OwnerSave: '시간표 저장' };
  window.jb397FlashSaveBtn = function (btnId) {
    try {
      setTimeout(function () {
        try {
          var O = OState(); var id = btnId || (O && O.tab === 'sections' ? 'v381OSecSave' : (O && O.tab === 'schedule' ? 'v381OwnerSave' : 'v381OBBasicSave'));
          var b = el(id); if (!b || !b.textContent) return;
          b.setAttribute('data-v397-orig', String(b.textContent));
          b.textContent = '저장됨 ✓';
          b.classList.add('v397SavedBtn');
          setTimeout(function () { try { var b2 = el(id); if (b2 && b2.textContent === '저장됨 ✓') b2.textContent = SAVE_LABEL[id] || String(b2.getAttribute('data-v397-orig') || '저장'); } catch (e1) { } }, 1600);
        } catch (e0) { }
      }, 80);
    } catch (e) { }
  };

  /* =====================================================================
     92번 — 직원 모드 잠금 DOM 적용
     ===================================================================== */
  function applyLockUi() {
    try {
      var O = OState(); if (!O || O.step !== 'home') return;
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      /* v401 56번: 서버 직원 계정(shop.role==='staff')은 권한(perms) 별 화면을 v381·v401 이 따로 잠그므로 로컬 PIN 직원 잠금을 적용하지 않는다 */
      var srvStaff401 = !!(O.shop && String(O.shop.role || '') === 'staff');
      var staff = String(O.role || 'owner') === 'staff' && !srvStaff401;
      var body = el('v381OwnerBody');
      var lockedView = !!(staff && O.tab !== 'schedule');
      /* 먼저 이전 잠금 해제 속성 제거 */
      if (body) {
        var prev = qsa('[data-v397-disabled="1"]', body);
        for (var p = 0; p < prev.length; p++) { try { prev[p].disabled = false; prev[p].removeAttribute('data-v397-disabled'); prev[p].removeAttribute('aria-disabled'); } catch (e0) { } }
        if (lockedView) body.classList.add('v397LockedView'); else body.classList.remove('v397LockedView');
      }
      var addBtn = el('v393BranchAdd'); if (addBtn) { addBtn.disabled = !!staff; if (staff) addBtn.setAttribute('data-v397-disabled', '1'); }
      if (!lockedView) return;
      var conts = [body];
      var pub = el('v392PublishBox'); if (pub) conts.push(pub);
      for (var c = 0; c < conts.length; c++) {
        var cont = conts[c]; if (!cont) continue;
        var nodes = qsa('input,select,textarea,button', cont);
        for (var i = 0; i < nodes.length; i++) {
          var n = nodes[i];
          if (n.getAttribute && n.getAttribute('data-v397-act') === 'roleOwner') continue; /* 잠금 배너의 해제 버튼은 살림 */
          if (n.closest && n.closest('.v397LockBanner')) continue;
          try { n.disabled = true; n.setAttribute('data-v397-disabled', '1'); n.setAttribute('aria-disabled', 'true'); } catch (e1) { }
        }
      }
    } catch (e) { }
  }

  /* =====================================================================
     92번 — 사장 PIN (로컬 해시 저장 · 본인 계정 확인 후 설정/재설정)
     ===================================================================== */
  function pinStore() { try { var raw = localStorage.getItem(LS_PIN); var o = raw ? JSON.parse(raw) : null; return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; } }
  function pinSave(o) { try { localStorage.setItem(LS_PIN, JSON.stringify(o || {})); return true; } catch (e) { return false; } }
  function acctKey() { try { var O = OState(); var s = O && O.shop; var uid = s && (s.ownerUid || s.owner_uid); if (uid) return String(uid); } catch (e) { } return 'owner'; }
  function hashPin(pin) {
    /* 로컬 해시 저장(평문 저장 안 함) — djb2 변형 2중 해시 · 기기 안에서만 확인용 */
    var s = 'jb397:' + String(pin) + ':v1', h1 = 5381, h2 = 52711, i;
    for (i = 0; i < s.length; i++) { var c = s.charCodeAt(i); h1 = (((h1 * 33) ^ c) >>> 0); h2 = (((h2 * 31) + c * (i + 7)) >>> 0); }
    var a = ('00000000' + h1.toString(16)).slice(-8), b = ('00000000' + h2.toString(16)).slice(-8);
    return a + b;
  }
  var pin = {
    has: function () { var st = pinStore(); return !!(st[acctKey()] && st[acctKey()].h); },
    set: function (code) { var st = pinStore(); st[acctKey()] = { h: hashPin(code), len: String(code).length, at: Date.now() }; return pinSave(st); },
    verify: function (code) { var st = pinStore(); var e = st[acctKey()]; return !!(e && e.h && e.h === hashPin(code)); },
    clear: function () { var st = pinStore(); delete st[acctKey()]; return pinSave(st); }
  };
  var PIN = { mode: '', verified: false, busy: false };

  function ensurePinModal() {
    var m = el('v397PinModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v397PinModal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '사장 모드 PIN');
    m.innerHTML = '<div class="v397PinCard" id="v397PinCard">' +
      '<b id="v397PinTitle">사장 모드 확인</b>' +
      '<p id="v397PinMsg"></p>' +
      '<input type="password" id="v397PinInput" inputmode="numeric" maxlength="6" autocomplete="off" placeholder="4~6자리 숫자" aria-label="사장 PIN">' +
      '<input type="password" id="v397PinInput2" inputmode="numeric" maxlength="6" autocomplete="off" placeholder="새 PIN 한 번 더" aria-label="새 사장 PIN 확인" hidden>' +
      '<div class="v397PinErr" id="v397PinErr" role="alert"></div>' +
      '<div class="v397PinRow"><button type="button" class="v397PinCancel" id="v397PinCancel">취소</button><button type="button" class="v397PinOk" id="v397PinOk">확인</button></div>' +
      '<button type="button" class="v397PinLink" id="v397PinForgot">비밀번호(PIN) 찾기 · 재설정 — 사장님 계정 확인</button>' +
      '</div>';
    (document.body || document.documentElement).appendChild(m);
    try {
      m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closePin(); } catch (e0) { } }, false);
      el('v397PinCancel').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closePin(); }, false);
      el('v397PinOk').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } pinSubmit(); }, false);
      el('v397PinForgot').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } pinForgot(); }, false);
      el('v397PinInput').addEventListener('keydown', function (ev) { try { if (ev && ev.key === 'Enter') { ev.preventDefault(); pinSubmit(); } } catch (e0) { } }, false);
      el('v397PinInput2').addEventListener('keydown', function (ev) { try { if (ev && ev.key === 'Enter') { ev.preventDefault(); pinSubmit(); } } catch (e0) { } }, false);
    } catch (e1) { }
    return m;
  }
  function closePin() { var m = el('v397PinModal'); if (m) m.hidden = true; PIN.busy = false; }
  function pinShow(mode, msg, err) {
    var m = ensurePinModal();
    PIN.mode = mode;
    var t = el('v397PinTitle'), p = el('v397PinMsg'), i1 = el('v397PinInput'), i2 = el('v397PinInput2'), ok = el('v397PinOk'), fg = el('v397PinForgot'), er = el('v397PinErr');
    if (t) t.textContent = (mode === 'set') ? '사장 PIN 설정' : '사장 모드 확인';
    if (p) p.textContent = msg || '';
    if (i1) { i1.value = ''; i1.placeholder = (mode === 'set') ? '새 PIN (4~6자리 숫자)' : '사장 PIN (4~6자리 숫자)'; }
    if (i2) { i2.value = ''; i2.hidden = (mode !== 'set'); }
    if (ok) ok.textContent = (mode === 'set') ? 'PIN 저장' : '확인';
    if (fg) fg.hidden = (mode === 'set');
    if (er) er.textContent = err || '';
    m.hidden = false;
    try { setTimeout(function () { try { var x = el('v397PinInput'); if (x && !m.hidden) x.focus(); } catch (e0) { } }, 60); } catch (e1) { }
  }
  function verifyOwnerAccount(cb) {
    try {
      var j = J381();
      if (!j || !j.api || typeof j.api.ownerMe !== 'function') { cb(false, 'offline'); return; }
      j.api.ownerMe().then(function (r) {
        if (r && r.ok && r.owner) cb(true, '');
        else cb(false, 'not_owner');
      }, function () { cb(false, 'network'); });
    } catch (e) { cb(false, 'network'); }
  }
  function pinOpenEnter() {
    /* PIN 미설정 → 사장님 본인 계정 확인 후 최초 설정 · 설정됨 → PIN 입력 */
    if (!pin.has()) {
      pinShow('enter', '사장님 계정을 확인하는 중…', '');
      verifyOwnerAccount(function (ok, why) {
        if (ok) pinShow('set', '사장님 본인 계정이 확인됐어요 · 처음 쓸 사장 PIN을 4~6자리 숫자로 정해 주세요', '');
        else pinShow('enter', 'PIN이 아직 없어요 · 사장님 계정으로 확인되지 않아 PIN을 만들 수 없어요', '사장님 계정 확인 실패 (' + why + ') · 잠시 후 다시 시도해 주세요');
      });
      return;
    }
    pinShow('enter', '사장 모드는 PIN을 입력해야 열려요 · 직원은 PIN을 해제하거나 재설정할 수 없어요', '');
  }
  function pinForgot() {
    pinShow(PIN.mode, '사장님 본인 계정을 다시 확인하는 중…', '');
    verifyOwnerAccount(function (ok, why) {
      if (ok) pinShow('set', '사장님 본인 계정 확인 완료 · 새 PIN을 4~6자리 숫자로 다시 정해 주세요', '');
      else pinShow('enter', 'PIN 재설정은 사장님 본인 계정으로만 할 수 있어요 · 직원은 해제·재설정할 수 없어요', '사장님 계정으로 확인되지 않았어요 (' + why + ')');
    });
  }
  function pinSubmit() {
    if (PIN.busy) return;
    var i1 = el('v397PinInput'), i2 = el('v397PinInput2'), er = el('v397PinErr');
    var v1 = i1 ? String(i1.value || '').trim() : '';
    if (PIN.mode === 'set') {
      var v2 = i2 ? String(i2.value || '').trim() : '';
      if (!/^\d{4,6}$/.test(v1)) { if (er) er.textContent = 'PIN은 4~6자리 숫자로 정해 주세요'; return; }
      if (v1 !== v2) { if (er) er.textContent = '두 PIN이 서로 달라요 · 다시 확인해 주세요'; return; }
      if (pin.set(v1)) {
        closePin();
        try { var j = J381(); if (j && j.owner && j.owner.setRole) j.owner.setRole('owner'); } catch (e0) { }
        toast('사장 PIN을 저장했어요 · 다음부터 [사장]을 누르면 PIN을 확인해요', 'ok');
        try { var j2 = J381(); if (j2 && j2.owner && j2.owner.render) j2.owner.render(); } catch (e1) { }
      } else { if (er) er.textContent = 'PIN을 저장하지 못했어요 · 기기 저장 공간을 확인해 주세요'; }
      return;
    }
    if (!/^\d{4,6}$/.test(v1)) { if (er) er.textContent = '4~6자리 숫자 PIN을 입력해 주세요'; return; }
    if (!pin.verify(v1)) { if (er) er.textContent = 'PIN이 맞지 않아요 · 다시 입력하거나 [비밀번호 찾기]를 눌러 주세요'; if (i1) { i1.value = ''; try { i1.focus(); } catch (e2) { } } return; }
    closePin();
    try { var j3 = J381(); if (j3 && j3.owner && j3.owner.setRole) j3.owner.setRole('owner'); } catch (e3) { }
    toast('사장 모드로 열렸어요', 'ok');
    try { var j4 = J381(); if (j4 && j4.owner && j4.owner.render) j4.owner.render(); } catch (e4) { }
  }
  function roleStaff() {
    try { var j = J381(); if (j && j.owner && j.owner.setRole) j.owner.setRole('staff'); } catch (e) { }
    toast('직원 모드 · 3. 시간표만 수정할 수 있어요');
  }
  function roleOwnerTap() {
    var O = OState(); if (O && String(O.role || 'owner') === 'owner') { toast('사장 모드예요 · 모든 항목을 수정할 수 있어요'); return; }
    pinOpenEnter();
  }
  function lockTap() {
    var O = OState();
    if (O && String(O.role || 'owner') === 'owner') { roleStaff(); return; }
    pinOpenEnter();
  }
  function ddToggle(ev) {
    var menu = el('v393BranchTabs'), btn = el('v397ShopDdBtn');
    if (!menu) return;
    var open = !!menu.hidden; /* hidden 이면 지금 연다 */
    menu.hidden = !open;
    if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  function ddClose() {
    var menu = el('v393BranchTabs'), btn = el('v397ShopDdBtn');
    if (menu && !menu.hidden) { menu.hidden = true; if (btn) btn.setAttribute('aria-expanded', 'false'); }
  }

  /* =====================================================================
     89번 — [지도 검색] : 앱 내 0원 무료 검색 시트 + 구글 지도 검색 열기
     ===================================================================== */
  var MAP = { busy: false, last: [] };
  function ownerFormValue(id) { var e = el(id); return e ? String(e.value || '').trim() : ''; }
  function mapPrefillQuery() {
    var addr = ownerFormValue('v381OBAddress');
    if (addr) return addr;
    var nm = ownerFormValue('v381OBName'), rg = ownerFormValue('v381OBRegion');
    return (nm + ' ' + rg).replace(/\s+/g, ' ').trim();
  }
  function googleMapSearchUrl(q) { return 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(String(q || '')); }
  function ensureMapSheet() {
    var m = el('v397MapSheet');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v397MapSheet'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '지도 검색');
    m.innerHTML = '<div class="v397SheetCard">' +
      '<div class="v397SheetHead"><b>지도 검색</b><button type="button" class="v397SheetX" id="v397MapClose" aria-label="닫기">✕</button></div>' +
      '<button type="button" class="v397MapGoogleBtn" id="v397MapGoogle">구글 지도에서 검색 열기</button>' +
      '<p class="v397MapHint">구글 지도에서 가게를 찾은 뒤 [공유] → 링크 복사한 주소를 오너 모드 [구글 지도 공유 링크] 칸에 붙여넣으면 위치가 자동 저장돼요. 또는 아래 무료 검색(OpenStreetMap)으로 찾아 주소·좌표·구글 지도 링크를 한 번에 채울 수 있어요. (유료 Google Places API는 쓰지 않아요 · 0원)</p>' +
      '<div class="v397MapRow"><input type="text" id="v397MapQuery" maxlength="120" placeholder="가게 이름 · 주소 (영문 추천)" aria-label="지도 검색어" autocomplete="off"><button type="button" class="v397MapGo" id="v397MapGo">검색</button></div>' +
      '<div class="v397MapStatus" id="v397MapStatus"></div>' +
      '<div class="v397MapList" id="v397MapList"></div>' +
      '</div>';
    (document.body || document.documentElement).appendChild(m);
    try {
      m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) m.hidden = true; } catch (e0) { } }, false);
      el('v397MapClose').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } m.hidden = true; }, false);
      el('v397MapGoogle').addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        var q = ownerFormValue('v397MapQuery') || mapPrefillQuery();
        if (!q) { setMapStatus('가게 이름이나 주소를 먼저 입력해 주세요'); return; }
        openExt(googleMapSearchUrl(q));
      }, false);
      el('v397MapGo').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } mapSearch(); }, false);
      el('v397MapQuery').addEventListener('keydown', function (ev) { try { if (ev && ev.key === 'Enter') { ev.preventDefault(); mapSearch(); } } catch (e0) { } }, false);
    } catch (e1) { }
    return m;
  }
  function setMapStatus(t) { var s = el('v397MapStatus'); if (s) s.textContent = String(t || ''); }
  function openMapSheet() {
    try {
      var m = ensureMapSheet();
      var qin = el('v397MapQuery'); if (qin) qin.value = mapPrefillQuery();
      var list = el('v397MapList'); if (list) list.innerHTML = '';
      setMapStatus('');
      m.hidden = false;
    } catch (e) { }
  }
  function mapSearch() {
    if (MAP.busy) return;
    var qin = el('v397MapQuery'); var q = qin ? String(qin.value || '').trim() : '';
    if (!q) { setMapStatus('검색어를 입력해 주세요 (가게 이름이나 주소)'); return; }
    if (typeof fetch !== 'function') { setMapStatus('이 환경에서는 무료 검색을 쓸 수 없어요 · [구글 지도에서 검색 열기]를 눌러 주세요'); return; }
    MAP.busy = true; setMapStatus('주소를 찾는 중…');
    var list = el('v397MapList'); if (list) list.innerHTML = '';
    var url = 'https://nominatim.openstreetmap.org/search?format=json&limit=6&q=' + encodeURIComponent(q);
    try {
      fetch(url, { method: 'GET', headers: { 'Accept': 'application/json' } }).then(function (res) { return res && res.json ? res.json() : []; }).then(function (j) {
        MAP.busy = false;
        var arr = Array.isArray(j) ? j : [];
        MAP.last = arr;
        if (!arr.length) { setMapStatus('검색 결과가 없어요 · 더 구체적인 주소나 영문 가게 이름으로 다시 검색해 보세요'); return; }
        setMapStatus('검색 결과 ' + arr.length + '곳 · 주소를 고르면 주소 · 좌표 · 구글 지도 링크가 자동으로 채워져요');
        var h = '';
        for (var i = 0; i < arr.length && i < 6; i++) {
          var r0 = arr[i] || {};
          var lat = Number(r0.lat), lon = Number(r0.lon);
          if (!(lat >= -90 && lat <= 90) || !(lon >= -180 && lon <= 180)) continue;
          h += '<button type="button" class="v397MapItem" data-v397-act="mapPick" data-i="' + i + '"><b>' + esc(String(r0.display_name || '').slice(0, 120)) + '</b><small>' + esc(lat.toFixed(6) + ', ' + lon.toFixed(6)) + '</small></button>';
        }
        if (list) list.innerHTML = h;
      }, function () { MAP.busy = false; setMapStatus('검색 결과를 불러오지 못했어요 · 인터넷 연결을 확인하거나 [구글 지도에서 검색 열기]를 눌러 주세요'); });
    } catch (e) { MAP.busy = false; setMapStatus('검색 결과를 불러오지 못했어요 · [구글 지도에서 검색 열기]를 눌러 주세요'); }
  }
  function mapPick(i) {
    var r0 = MAP.last && MAP.last[i]; if (!r0) return;
    var lat = Number(r0.lat), lon = Number(r0.lon);
    if (!(lat >= -90 && lat <= 90) || !(lon >= -180 && lon <= 180)) return;
    var name = String(r0.display_name || '').slice(0, 200);
    var link = 'https://www.google.com/maps/search/?api=1&query=' + lat + ',' + lon;
    var a = el('v381OBAddress'); if (a) a.value = name;
    var la = el('v381OBLat'); if (la) la.value = String(lat);
    var ln = el('v381OBLng'); if (ln) ln.value = String(lon);
    var mu = el('v381OBMapUrl'); if (mu) mu.value = link;
    try {
      var O = OState();
      if (O && O.form) { O.form.address = name; O.form.lat = lat; O.form.lng = lon; O.form.mapUrl = link; }
    } catch (e0) { }
    var note = el('v385LocNote'); if (note) note.textContent = '위치 좌표를 찾았어요 · ' + lat.toFixed(6) + ', ' + lon.toFixed(6);
    var m = el('v397MapSheet'); if (m) m.hidden = true;
    toast('주소 · 좌표 · 구글 지도 링크를 채웠어요 · [가게 정보 저장]을 눌러 저장해 주세요', 'ok');
  }

  /* =====================================================================
     85번 — 품목 할인 양방향 자동 계산
     ===================================================================== */
  function discPreviewFor(it) {
    it = it || {};
    var pr = Number(it.price) || 0, sale = Number(it.salePrice) || 0, pct = Math.round(Number(it.discountPct) || 0);
    var on = (it.discountEnabled === true || it.discountEnabled === 'true');
    var cur = String(it.currency || 'THB');
    if (!on) return '할인을 켜면 유저 예약 화면에 원래 가격(취소선)과 할인가가 함께 보여요';
    if (sale > 0 && pr > sale) return '할인가 ' + comma(sale) + ' ' + cur + ' · 원래 ' + comma(pr) + ' ' + cur + ' (' + pct + '% 할인)';
    if (pct > 0 && pr > 0) return '할인율 ' + pct + '% → 할인가 ' + comma(Math.round(pr * (100 - pct) / 100)) + ' ' + cur + ' · [섹션 · 품목 저장]을 눌러 저장해요';
    return '할인율이나 할인가를 입력해 주세요';
  }
  function comma(n) { var x = Math.round(Number(n) || 0); return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function discCtx(tg) {
    try {
      var card = tg && tg.closest ? tg.closest('.v381ItemCard') : null; if (!card) return null;
      var box = card.querySelector('.v397ItemDisc');
      var O = OState(); if (!O || !O.form) return null;
      var sec = (O.form.sections || [])[O.secIdx]; if (!sec) return null;
      var j = Number(card.getAttribute('data-j')); var it = (sec.items || [])[j]; if (!it) return null;
      var priceEl = card.querySelector('.v381ItemPrice');
      var pctEl = box ? box.querySelector('.v397ItemDiscPct') : null;
      var saleEl = box ? box.querySelector('.v397ItemSalePrice') : null;
      var onEl = box ? box.querySelector('.v397ItemDiscOn') : null;
      var prevEl = box ? box.querySelector('.v397DiscPrev') : null;
      return { card: card, box: box, it: it, priceEl: priceEl, pctEl: pctEl, saleEl: saleEl, onEl: onEl, prevEl: prevEl };
    } catch (e) { return null; }
  }
  function syncDisc(c, opts) {
    try {
      var it = c.it; var price = c.priceEl ? Math.max(0, Math.round(Number(c.priceEl.value) || 0)) : (Number(it.price) || 0);
      var on = c.onEl ? !!c.onEl.checked : (it.discountEnabled === true);
      var pct = c.pctEl ? Math.round(Number(c.pctEl.value) || 0) : (Number(it.discountPct) || 0);
      var sale = c.saleEl ? Math.round(Number(c.saleEl.value) || 0) : (Number(it.salePrice) || 0);
      if (pct < 0) pct = 0; if (pct > 99) pct = 99;
      if (opts && opts.src === 'sale') {
        if (sale > 0) on = true;
        if (price > 0 && sale > 0 && sale < price) pct = Math.max(1, Math.min(99, Math.round((1 - sale / price) * 100)));
        else if (sale >= price && price > 0) { pct = 0; }
        if (c.pctEl) c.pctEl.value = String(pct);
      } else if (opts && opts.src === 'pct') {
        if (pct > 0) on = true;
        if (price > 0) sale = Math.round(price * (100 - pct) / 100);
        if (c.saleEl) c.saleEl.value = String(sale);
      } else if (opts && opts.src === 'on') {
        if (on) {
          if (!(sale > 0 && sale < price) && !(pct > 0)) { pct = 10; if (price > 0) sale = Math.round(price * (100 - pct) / 100); }
          else if (!(sale > 0 && sale < price) && pct > 0) { sale = Math.round(price * (100 - pct) / 100); }
          if (c.pctEl) c.pctEl.value = String(pct);
          if (c.saleEl) c.saleEl.value = String(sale);
        }
        /* OFF 일 때는 입력해 둔 할인율·할인가 값을 그대로 둔다(다시 켤 때 유지) */
      } else if (opts && opts.src === 'price') {
        if (on && pct > 0 && price > 0) sale = Math.round(price * (100 - pct) / 100);
        if (c.saleEl) c.saleEl.value = String(sale);
      }
      if (c.onEl) c.onEl.checked = !!on;
      if (c.box) { if (on) c.box.classList.add('on'); else c.box.classList.remove('on'); }
      it.price = price; it.discountEnabled = !!on; it.discountPct = pct; it.salePrice = on ? sale : (Number(it.salePrice) || 0);
      if (c.prevEl) c.prevEl.textContent = discPreviewFor(it);
    } catch (e) { }
  }

  /* =====================================================================
     Play 출시 — 개인정보처리방침(privacy.html) 링크 + 회원 탈퇴(2단계 모달)
     ===================================================================== */
  function ensureLegalSettings() {
    try {
      var card = qs('#setModal .procard'); if (!card || el('v397LegalBox')) return false;
      var box = document.createElement('div'); box.id = 'v397LegalBox'; box.className = 'v397LegalBox';
      box.innerHTML = '<a class="v397LegalLink" id="v397PrivacyLink" href="privacy.html" target="_blank" rel="noopener">개인정보처리방침</a>' +
        '<button type="button" class="v397WithdrawBtn" id="v397WithdrawBtn">회원 탈퇴</button>';
      var close = el('setCloseBtn');
      if (close && close.parentNode === card) card.insertBefore(box, close); else card.appendChild(box);
      return true;
    } catch (e) { return false; }
  }
  var WD = { step: 0 };
  function appVersion() { try { if (window.V265_VERSION) return String(window.V265_VERSION); } catch (e0) { } try { var j = J381(); if (j && j.version) return '1.0.' + String(j.version); } catch (e1) { } return '1.0.216'; }
  function userIdentity() {
    try {
      var m = window.JB_CH3_MESSENGER; var st = (m && m.getState) ? m.getState() : null; var pr = st && st.profile;
      if (pr) return { uid: String(pr.userId || pr.uid || pr.id || ''), nick: String(pr.nickname || pr.name || '') };
    } catch (e) { }
    return { uid: '', nick: '' };
  }
  function ensureWithdrawModal() {
    var m = el('v397WithdrawModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v397WithdrawModal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '회원 탈퇴');
    m.innerHTML = '<div class="v397WdCard" id="v397WdCard"></div>';
    (document.body || document.documentElement).appendChild(m);
    try { m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) { m.hidden = true; WD.step = 0; } } catch (e0) { } }, false); } catch (e1) { }
    return m;
  }
  function renderWithdraw() {
    var m = ensureWithdrawModal(); var card = el('v397WdCard'); if (!card) return;
    var id = userIdentity();
    if (WD.step === 1) {
      card.innerHTML = '<b>회원 탈퇴</b>' +
        '<p>정말 June bee를 떠나시겠어요? 아래 내용을 꼭 확인해 주세요.</p>' +
        '<ul class="v397WdList"><li>계정 · 프로필과 BeeChat 대화 · 친구 목록이 삭제돼요</li><li>예약 내역 · 내 가게(오너) 정보 · 가게 사진과 소개글은 복구할 수 없어요</li><li>탈퇴 요청을 보낸 뒤에는 되돌릴 수 없어요</li></ul>' +
        '<div class="v397WdInfo">요청 계정 · ' + esc((id.nick ? id.nick + ' ' : '') + (id.uid ? '(' + id.uid + ')' : '(로그인 계정)')) + '<br>앱 버전 · ' + esc(appVersion()) + '</div>' +
        '<div class="v397WdBtns"><button type="button" class="v397WdNo" id="v397WdNo1">돌아가기</button><button type="button" class="v397WdGo" id="v397WdNext">계속</button></div>';
    } else if (WD.step === 2) {
      card.innerHTML = '<b>정말 탈퇴하시겠어요?</b>' +
        '<p>마지막 확인이에요 · [탈퇴 요청 보내기]를 누르면 계정과 내 가게 정보가 바로 삭제되고 로그아웃돼요. 서버에 연결하지 못하면 아래 주소로 [회원 탈퇴] 메일을 보내 주세요.</p>' +
        '<div class="v397WdInfo">받는 곳 · ' + esc(OWNER_MAIL) + '<br>제목 · [June bee 회원 탈퇴 요청] ' + esc(appVersion()) + (id.uid ? ' · ' + esc(id.uid) : '') + '</div>' +
        '<div class="v397WdBtns"><button type="button" class="v397WdNo" id="v397WdNo2">돌아가기</button><button type="button" class="v397WdGo" id="v397WdGo">탈퇴 요청 보내기</button></div>';
    } else if (WD.step === 4) {
      /* v407: 서버 즉시 탈퇴(DELETE /ch3/auth/account) 성공 — 로그아웃 완료 안내 */
      card.innerHTML = '<b>탈퇴가 완료됐어요</b>' +
        '<p>계정과 내 가게 정보가 바로 삭제됐고 로그아웃되었어요. 그동안 June bee와 함께해 주셔서 감사해요.</p>' +
        '<div class="v397WdBtns"><button type="button" class="v397WdGo" id="v397WdClose">닫기</button></div>';
    } else {
      card.innerHTML = '<b>탈퇴 요청을 준비했어요</b>' +
        '<p id="v397WdDoneMsg">메일 앱이 열리지 않았다면 아래 주소로 [회원 탈퇴] 메일을 보내 주세요 · 운영팀이 확인 후 계정과 데이터를 삭제해요.</p>' +
        '<div class="v397WdInfo">' + esc(OWNER_MAIL) + '<br>제목 · [June bee 회원 탈퇴 요청] ' + esc(appVersion()) + (id.uid ? ' · ' + esc(id.uid) : '') + '</div>' +
        '<div class="v397WdBtns"><button type="button" class="v397WdNo" id="v397WdOpenMail">메일 앱 다시 열기</button><button type="button" class="v397WdGo" id="v397WdClose">닫기</button></div>';
    }
  }
  function withdrawMailto() {
    var id = userIdentity();
    var sub = '[June bee 회원 탈퇴 요청] ' + appVersion() + (id.uid ? ' · ' + id.uid : (id.nick ? ' · ' + id.nick : ''));
    var body = 'June bee 회원 탈퇴를 요청합니다.\n\n계정: ' + (id.nick || '(닉네임 없음)') + (id.uid ? ' (' + id.uid + ')' : '') + '\n앱 버전: ' + appVersion() + '\n기기: ' + String((navigator && navigator.userAgent) || '').slice(0, 120);
    return 'mailto:' + OWNER_MAIL + '?subject=' + encodeURIComponent(sub) + '&body=' + encodeURIComponent(body);
  }
  function openWithdrawMailto() {
    var url = withdrawMailto();
    var opened = false;
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function') { window.AndroidBridge.openExternal(url); opened = true; } } catch (e1) { }
    if (!opened) { try { window.location.href = url; opened = true; } catch (e2) { } }
    if (!opened) { try { window.open(url, '_blank'); } catch (e3) { } }
    return opened;
  }
  function withdrawConfirm() {
    /* v407: 실제 탈퇴 API 우선(설정 훅 window.jb397WithdrawApi(fn) → DELETE /ch3/auth/account → 로컬 세션 정리),
       API 가 없거나 실패할 때만 기존 메일 안내 폴백 */
    try {
      if (typeof window.jb397WithdrawApi === 'function') {
        window.jb397WithdrawApi(function (ok) {
          if (ok) { WD.step = 4; renderWithdraw(); toast('탈퇴가 완료됐어요 · 로그아웃되었어요', 'ok'); }
          else { WD.step = 3; renderWithdraw(); var d0 = el('v397WdDoneMsg'); if (d0) d0.textContent = '탈퇴 요청을 보내지 못했어요 · 잠시 후 다시 시도하거나 아래 주소로 메일을 보내 주세요.'; }
        });
        return;
      }
    } catch (e0) { }
    openWithdrawMailto();
    WD.step = 3; renderWithdraw();
    toast('탈퇴 요청 메일을 열었어요 · 메일을 보내면 접수돼요', 'ok');
  }
  function openWithdraw() {
    WD.step = 1; renderWithdraw();
    var m = ensureWithdrawModal(); m.hidden = false;
  }

  /* =====================================================================
     클릭 · 입력 핸들러
     ===================================================================== */
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* 드롭다운 밖 클릭 → 접기 */
      if (!tg.closest('#v397ShopDd') && !tg.closest('#v393BranchAdd')) ddClose();
      var a397 = tg.closest('[data-v397-act]');
      if (a397) {
        var act = String(a397.getAttribute('data-v397-act') || '');
        if (act === 'ddToggle') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } ddToggle(ev); return; }
        if (act === 'roleStaff') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } roleStaff(); return; }
        if (act === 'roleOwner') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { } roleOwnerTap(); return; }
        if (act === 'lockTap') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { } lockTap(); return; }
        if (act === 'mapSearch') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { } openMapSheet(); return; }
        if (act === 'mapPick') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e5) { } mapPick(Number(a397.getAttribute('data-i')) || 0); return; }
      }
      if (tg.closest('#v393BranchTabs .v393BranchTab')) { try { setTimeout(ddClose, 0); } catch (e6) { } return; }
      if (tg.closest('#v393BranchAdd')) { ddClose(); return; }
      if (tg.closest('#v397PrivacyLink')) {
        try {
          var href = String(a397 ? a397.href : tg.closest('#v397PrivacyLink').href || 'privacy.html');
          if (window.AndroidBridge && typeof window.AndroidBridge.openInAppBrowser === 'function') { ev.preventDefault(); window.AndroidBridge.openInAppBrowser(href, '개인정보처리방침'); return; }
        } catch (e7) { }
        return;
      }
      if (tg.closest('#v397WithdrawBtn')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e8) { } openWithdraw(); return; }
      var wd = tg.closest('#v397WithdrawModal');
      if (wd) {
        if (tg.closest('#v397WdNo1') || tg.closest('#v397WdNo2')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e9) { } wd.hidden = true; WD.step = 0; return; }
        if (tg.closest('#v397WdNext')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e10) { } WD.step = 2; renderWithdraw(); return; }
        if (tg.closest('#v397WdGo')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e11) { } withdrawConfirm(); return; }
        if (tg.closest('#v397WdOpenMail')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e12) { } openWithdrawMailto(); toast('탈퇴 요청 메일을 열었어요 · 메일을 보내면 접수돼요', 'ok'); return; }
        if (tg.closest('#v397WdClose')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e13) { } wd.hidden = true; WD.step = 0; return; }
      }
    } catch (e) { }
  }
  function onDocInputCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.classList) return;
      var isSale = tg.classList.contains('v397ItemSalePrice'), isPct = tg.classList.contains('v397ItemDiscPct'), isOn = tg.classList.contains('v397ItemDiscOn'), isPrice = tg.classList.contains('v381ItemPrice');
      if (!isSale && !isPct && !isOn && !isPrice) return;
      var c = discCtx(tg); if (!c) return;
      if (isOn && ev.type === 'input' && !ev.checked && !/change/.test(ev.type)) { /* checkbox 는 change 에서 처리 */ }
      if (isOn) syncDisc(c, { src: 'on' });
      else if (isSale) syncDisc(c, { src: 'sale' });
      else if (isPct) syncDisc(c, { src: 'pct' });
      else if (isPrice) syncDisc(c, { src: 'price' });
    } catch (e) { }
  }
  function onDocChangeCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.classList) return;
      if (tg.classList.contains('v397ItemDiscOn') || tg.classList.contains('v397ItemSalePrice') || tg.classList.contains('v397ItemDiscPct') || tg.classList.contains('v381ItemPrice')) onDocInputCapture(ev);
    } catch (e) { }
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClickCapture, true); } catch (e1) { }
    try { document.addEventListener('input', onDocInputCapture, true); } catch (e2) { }
    try { document.addEventListener('change', onDocChangeCapture, true); } catch (e3) { }
    try {
      setInterval(function () {
        try { ensureLegalSettings(); } catch (e4) { }
        try { if (el('setModal') && !el('setModal').hidden) ensureLegalSettings(); } catch (e5) { }
      }, 500);
    } catch (e6) { }
    try { setTimeout(function () { try { ensureLegalSettings(); } catch (e7) { } }, 600); } catch (e8) { }
    /* 설정 열림 감지용: 클릭 시 한 번 더 시도 */
    try { document.addEventListener('click', function (ev) { try { var t = ev && ev.target; if (t && t.closest && t.closest('[data-open-set], #settingsBtn, #v385SetBtn, #ch3SetBtn')) ensureLegalSettings(); } catch (e9) { } }, false); } catch (e10) { }
  }

  window.jb397Ux = {
    version: VERSION, LS_PIN: LS_PIN,
    injectCss: injectCss, applyLockUi: applyLockUi,
    pin: pin, hashPin: hashPin, acctKey: acctKey, openPin: pinOpenEnter, closePin: closePin,
    openMapSheet: openMapSheet, mapSearch: mapSearch, mapPick: mapPick, googleMapSearchUrl: googleMapSearchUrl,
    ensureLegalSettings: ensureLegalSettings, openWithdraw: openWithdraw, withdrawMailto: withdrawMailto, withdrawConfirm: withdrawConfirm,
    syncDisc: syncDisc, ddClose: ddClose
  };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
