/* =====================================================================
   v420 June bee (1.0.220 / 420) — 꿀단지 · 특가 · 업체 홍보 게시판 · 4대 카테고리 · 142/145/146
   ---------------------------------------------------------------------
   · ① 커뮤니티
        · #v276IcoAutoReserve : 옛 autoReserveSoon 토스트 → 실제 HoneyWay 오픈, PREMIUM 배지 제거,
          다크 미니멀 골드 「꿀단지」 SVG 아이콘 교체
        · #v276IcoPromo : 빈 네모(이모지) → 매장 SVG 아이콘 정상 복구
        · 「제휴 특가」 → 「특가」 개명 · 2열 사진 카드형 목록 · 직접 글쓰기 영구 금지
        · 오너 모드 [특가 신청] 흐름 : 안내 [확인] → 할인율(%) · 기간(메뉴 금액 자동 계산 미리보기) → 신청
          (운영자 승인 대기 → 승인 시 HoneyWay + 특가 탭 + 현지 첫 화면 슬라이드 3곳 동시 게시)
        · 위치 기반 첫 화면 특가 자동 전환 : 모국 = 항공 특가(오늘 땡처리) / 해외·지역 시뮬 = 해당 도시 로컬 제휴 특가
          (할인율 높은 순 + 사진 전환 슬라이드) · 닫아도 [특가] 탭에서 다시 열람
        · 등급별 할인권 (일반 / PRO / 프리미엄) + 상위 호환(<상위 등급은 하위 할인 가게도 사용) + 노출 순위 프리미엄 > PRO > 일반
        · 업체 홍보 게시판 단순화 : 상단 공식 제휴 문의 + [← 돌아가기] 업체 홍보 게시판 [작은 검색창] [글쓰기]
          · 준수 사항은 [글쓰기] 확인 창 내부에만 · 연락처 「선택 사항 (운영자 전용)」 4택 1 (인스타|카톡|위챗|WhatsApp)
          · 유저 목록 2열 사진 카드 + 대형 제휴사(클룩·eSIM·아고다) 지그재그 교차 배치
   · ③ 4대 카테고리별 오너 플랫폼 (투어·액티비티 / 마사지 / 호텔 중소형 / 식당)
        · 카테고리 선택·표시 + 카테고리별 특화 필드/가이드 슬롯
        · 식당 : ESC/POS 80mm 이미지 출력 규격 어댑터 stub (window.jb420PrinterAdapter) · 다중 테이블 태블릿 연동 준비 상태
   · ④ 142번 보강 : 오너 모드 ON = 상단 내 프로필 사진 자리 → ON/OFF 토글 버튼 / OFF = 프로필 사진 탭 → [오너 모드 켜기]
   · ES5 · index.html 무증가 — v347-gems v420-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb420Ux) return;
  var VERSION = 420;

  var LS_DEALS = 'jb420_deals_v1';
  var LS_TIERS = 'jb420_tiers_v1';
  var LS_CAT = 'jb420_shopcat_v1';
  var LS_CITY = 'jb420_city_v1';
  var LS_FIRST = 'jb420_first_closed_v1';
  var LS_APPLY = 'jb420_apply_draft_v1';
  var PALETTE = ['#EF4444', '#F97316', '#F59E0B', '#EAB308', '#22C55E', '#14B8A6', '#3B82F6', '#8B5CF6', '#EC4899', '#64748B'];
  var TIER_KEYS = ['general', 'pro', 'premium'];
  var TIER_LAB = { general: '일반', pro: 'PRO', premium: '프리미엄' };
  var TIER_RANK = { general: 1, pro: 2, premium: 3 };
  var CATS4 = [
    { k: 'tour', lab: '투어·액티비티', fields: [['meetTime', '집합 시간'], ['meetPlace', '집합 장소'], ['pickup', '픽업 여부'], ['included', '포함 인원·옵션']] },
    { k: 'massage', lab: '마사지', fields: [['durationMin', '소요 시간(분)'], ['strength', '강도 선택'], ['tipGuide', '팁 안내']] },
    { k: 'hotel', lab: '호텔 중소형', fields: [['checkIn', '체크인 시간'], ['checkOut', '체크아웃 시간'], ['rooms', '객실 수'], ['breakfast', '조식 포함']] },
    { k: 'food', lab: '식당', fields: [['tables', '테이블 수'], ['printer', 'ESC/POS 80mm 프린터'], ['tabletSync', '다중 테이블 태블릿 연동'], ['paymentQr', '결제 QR 이미지 URL']] }
  ];
  var CITY_BY_CC = { TH: '방콕', VN: '호치민', JP: '오사카', TW: '타이베이', PH: '세부', ID: '발리', MY: '쿠알라룸푸르', SG: '싱가포르', KH: '시엠립', LA: '비엔티안' };

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function jGet(k, d) { try { var v = JSON.parse(localStorage.getItem(k) || 'null'); return v == null ? d : v; } catch (e) { return d; } }
  function jSet(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function addDays(ds, n) { var p = String(ds || todayStr()).split('-'); var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); d.setDate(d.getDate() + (Number(n) || 0)); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function num(v) { var n = Number(v); return isFinite(n) ? n : 0; }
  function comma(n) { var v = Math.round(num(n)); var s = String(Math.abs(v)); var o = ''; while (s.length > 3) { o = ',' + s.slice(-3) + o; s = s.slice(0, -3); } return (v < 0 ? '-' : '') + s + o; }
  function uid(p) { return (p || 'id') + '_' + Date.now().toString(36) + Math.floor(Math.random() * 900 + 100); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function ownerModeOn() { try { if (window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function') return !!window.jb410OwnerMode.isOn(); if (window.jb410OwnerMode && typeof window.jb410OwnerMode.state === 'function') return !!window.jb410OwnerMode.state().ownerOn; } catch (e) { } try { return document.documentElement.getAttribute('data-v410-owner') === '1'; } catch (e2) { return false; } }
  function isOwnerAccount() {
    try { var j = J381(); if (j && j.sector && j.sector.isAuthed && j.sector.isAuthed()) return true; } catch (e0) { }
    try { var O = OState(); if (O && ((O.shops && O.shops.length) || O.step === 'home' || O.shop)) return true; } catch (e1) { }
    try { if (window.jb410OwnerMode && typeof window.jb410OwnerMode.isOwnerAccount === 'function') return !!window.jb410OwnerMode.isOwnerAccount(); } catch (e2) { }
    return false;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  var HONEYPOT_SVG = '<svg class="v420PotSvg" data-v420-honeypot="1" viewBox="0 0 48 48" width="34" height="34" aria-hidden="true" focusable="false">' +
    '<defs><linearGradient id="v420GoldG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE08A"/><stop offset=".55" stop-color="#F5B301"/><stop offset="1" stop-color="#B47800"/></linearGradient></defs>' +
    '<rect x="15" y="7" width="18" height="5" rx="2.4" fill="#2B2110"/><rect x="18.6" y="11.6" width="10.8" height="3.6" rx="1.4" fill="#3B2E16"/>' +
    '<path d="M10.5 22.5c0-4.2 3.5-7 7.2-7h12.6c3.7 0 7.2 2.8 7.2 7v8.8c0 6.2-5.6 10.7-13.5 10.7s-13.5-4.5-13.5-10.7z" fill="url(#v420GoldG)"/>' +
    '<path d="M12.8 24.2h22.4" stroke="#2B2110" stroke-opacity=".35" stroke-width="1.6" stroke-linecap="round"/>' +
    '<path d="M17.5 28.5c1.6 3.2 4.2 4.8 6.5 4.8s4.9-1.6 6.5-4.8" fill="none" stroke="#2B2110" stroke-opacity=".55" stroke-width="1.7" stroke-linecap="round"/>' +
    '<circle cx="19.4" cy="21.6" r="1.7" fill="#2B2110"/><circle cx="28.6" cy="21.6" r="1.7" fill="#2B2110"/>' +
    '</svg>';
  var PROMO_SVG = '<svg class="v420PromoSvg" viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#171200" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
    '<path d="M4 9.5l1.6-4.3h12.8L20 9.5"/><path d="M4 9.5h16v9.5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><path d="M9 20v-5h6v5"/><path d="M4 9.5c0 1.2 1 2 2 2s2-.8 2-2c0 1.2 1 2 2 2s2-.8 2-2c0 1.2 1 2 2 2s2-.8 2-2c0 1.2 1 2 2 2s2-.8 2-2"/></svg>';

  function cssText() {
    var s = '';
    /* ---------- 커뮤니티 아이콘 ---------- */
    s += '#v276Grid #v276IcoAutoReserve .v366commPrem{display:none!important}' +
         '#v276Grid #v276IcoAutoReserve .v276ico{background:#14120C!important;border:1.5px solid #B8860B!important;box-shadow:0 4px 12px rgba(180,134,11,.35)!important;display:inline-flex;align-items:center;justify-content:center}' +
         '#v276Grid #v276IcoAutoReserve .v420PotSvg{display:block}' +
         '#v276Grid #v276IcoPromo .v276ico.v420PromoIco{background:#FFF4CC!important;border:1.5px solid #B8860B!important;display:inline-flex;align-items:center;justify-content:center}' +
         '#v276Grid #v276IcoPromo .v420PromoSvg{display:block}' +
         '#v276Grid #v276IcoDeals .v276soonBadge{display:none!important}';
    /* ---------- 특가 패널 ---------- */
    s += '#v420Deals{max-width:440px;width:100%;margin:0 auto;display:flex;flex-direction:column;gap:8px}' +
         '#v420Deals[hidden]{display:none!important}' +
         '#v420Deals .v420dHead{display:flex;align-items:center;gap:8px}' +
         '#v420Deals .v420dHead h4{flex:1 1 auto;min-width:0;margin:0;font-size:17px;font-weight:900;letter-spacing:-.3px}' +
         '#v420Deals .v420dBack{min-height:34px;padding:0 10px;border:1.5px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
         '#v420Deals .v420dApply{min-height:34px;padding:0 12px;border:1.5px solid #B45309;border-radius:999px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '#v420Deals .v420dApply[hidden]{display:none!important}' +
         '#v420Deals .v420dSlide{position:relative;border-radius:16px;overflow:hidden;background:#14120C;color:#FFF7DD;min-height:150px;display:flex;flex-direction:column;justify-content:flex-end;box-shadow:0 8px 20px rgba(15,23,42,.18)}' +
         '#v420Deals .v420dSlideTag{position:absolute;left:10px;top:10px;z-index:2;padding:3px 9px;border-radius:999px;background:rgba(20,18,12,.72);color:#FFD86B;font-size:11px;font-weight:900;border:1px solid rgba(255,216,107,.5)}' +
         '#v420Deals .v420dSlideImg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .6s ease}' +
         '#v420Deals .v420dSlideImg.on{opacity:1}' +
         '#v420Deals .v420dSlideShade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.05),rgba(0,0,0,.72));z-index:1}' +
         '#v420Deals .v420dSlideTx{position:relative;z-index:2;padding:12px 14px 12px;display:flex;flex-direction:column;gap:2px}' +
         '#v420Deals .v420dSlideTx b{font-size:16px;font-weight:900;line-height:1.25}' +
         '#v420Deals .v420dSlideTx span{font-size:12.5px;font-weight:800;opacity:.95}' +
         '#v420Deals .v420dSlideTx em{font-style:normal;font-size:15px;font-weight:900;color:#FFE08A}' +
         '#v420Deals .v420dDots{position:absolute;right:10px;bottom:10px;z-index:3;display:flex;gap:4px}' +
         '#v420Deals .v420dDot{width:6px;height:6px;border-radius:50%;border:0;padding:0;background:rgba(255,255,255,.45);cursor:pointer}' +
         '#v420Deals .v420dDot.on{background:#FFD43B;width:14px;border-radius:999px}' +
         '#v420Deals .v420dSec{display:flex;align-items:baseline;gap:6px;margin-top:4px}' +
         '#v420Deals .v420dSec b{font-size:14px;font-weight:900}' +
         '#v420Deals .v420dSec span{font-size:11px;font-weight:700;color:var(--sub)}' +
         '#v420Deals .v420DealGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}' +
         '#v420Deals .v420DealGrid:empty{display:none}' +
         '#v420Deals .v420DealCard{position:relative;display:flex;flex-direction:column;text-align:left;padding:0;border:1.5px solid var(--line);border-radius:15px;overflow:hidden;background:var(--card);color:var(--ink);font-family:inherit;cursor:pointer}' +
         '#v420Deals .v420DealPhoto{position:relative;display:block;width:100%;aspect-ratio:4/3;background:linear-gradient(135deg,#FFE08A,#F5B301);overflow:hidden}' +
         '#v420Deals .v420DealPhoto img{width:100%;height:100%;object-fit:cover;display:block}' +
         '#v420Deals .v420DealPhoto em{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:26px;font-weight:900;color:#7C4A00}' +
         '#v420Deals .v420DealDisc{position:absolute;left:7px;top:7px;padding:2px 8px;border-radius:999px;background:#DC2626;color:#fff;font-size:12px;font-weight:900;letter-spacing:-.2px}' +
         '#v420Deals .v420DealTier{position:absolute;right:7px;top:7px;padding:2px 7px;border-radius:999px;background:rgba(20,18,12,.78);color:#FFD86B;font-size:10px;font-weight:900;border:1px solid rgba(255,216,107,.55)}' +
         '#v420Deals .v420DealBody{display:flex;flex-direction:column;gap:2px;padding:8px 9px 10px}' +
         '#v420Deals .v420DealName{font-size:13.5px;font-weight:900;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v420Deals .v420DealItem{font-size:11.5px;font-weight:700;color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v420Deals .v420DealPrice{display:flex;align-items:baseline;gap:5px;margin-top:2px;font-size:13px;font-weight:900;color:#B45309}' +
         '#v420Deals .v420DealPrice s{font-size:11px;font-weight:700;color:var(--sub);opacity:.85}' +
         '#v420Deals .v420DealPlace{font-size:11px;font-weight:800;color:var(--sub)}' +
         '#v420Deals .v420dNote{margin:0;font-size:10.5px;font-weight:700;color:var(--sub);line-height:1.45;text-align:center}' +
         '#v420Deals .v420dEmpty{margin:4px 0;padding:14px 10px;border:1.5px dashed var(--line);border-radius:14px;text-align:center;font-size:12px;font-weight:800;color:var(--sub);line-height:1.5}';
    /* ---------- 시트(오버레이) 공용 ---------- */
    s += '.v420Sheet{position:fixed;inset:0;z-index:100260;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,23,42,.5);padding:12px}' +
         '.v420Sheet[hidden]{display:none!important}' +
         '.v420SheetCard{width:100%;max-width:440px;max-height:88dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px;padding:14px 14px 16px;box-sizing:border-box;display:flex;flex-direction:column;gap:9px;font-family:inherit}' +
         'html[data-theme="dark"] .v420SheetCard{background:#161A22;color:#F2F4F8}' +
         '.v420SheetCard h3{margin:0;font-size:16px;font-weight:900}' +
         '.v420SheetCard p{margin:0;font-size:12.5px;font-weight:700;line-height:1.55;color:#475569;word-break:keep-all}' +
         'html[data-theme="dark"] .v420SheetCard p{color:#BAC2CF}' +
         '.v420SheetX{flex:none;width:30px;height:30px;border:0;border-radius:50%;background:rgba(128,128,128,.16);color:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         '.v420SheetRow{display:flex;align-items:center;gap:8px}' +
         '.v420SheetRow h3{flex:1;min-width:0}' +
         '.v420Btn{min-height:46px;border-radius:13px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
         '.v420Btn.ghost{background:transparent;border-color:rgba(128,128,128,.4);color:inherit}' +
         '.v420Btn[hidden]{display:none!important}' +
         '.v420Fld{display:flex;flex-direction:column;gap:4px;font-size:12px;font-weight:800;color:#475569}' +
         'html[data-theme="dark"] .v420Fld{color:#BAC2CF}' +
         '.v420Fld input,.v420Fld select{min-height:42px;padding:0 11px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);background:#fff;color:#111318;font-family:inherit;font-size:13.5px;font-weight:800;box-sizing:border-box}' +
         'html[data-theme="dark"] .v420Fld input,html[data-theme="dark"] .v420Fld select{background:#1C2028;color:#F2F4F8}' +
         '.v420Chips{display:flex;gap:6px;flex-wrap:wrap}' +
         '.v420Chips button{min-height:36px;padding:0 12px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v420Chips button.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
         '.v420PrevBox{padding:10px 11px;border-radius:13px;border:1.5px solid #E3CF92;background:#FFF9E6;color:#5A3E00;font-size:12.5px;font-weight:800;line-height:1.5}' +
         'html[data-theme="dark"] .v420PrevBox{background:#3A2A12;border-color:#8A6A1E;color:#FDE68A}' +
         '.v420PrevBox b{font-weight:900}';
    /* ---------- 첫 화면 특가 ---------- */
    s += '#v420FirstDeal{position:fixed;left:0;right:0;bottom:0;z-index:100200;display:flex;justify-content:center;padding:10px 10px calc(10px + env(safe-area-inset-bottom,0px));pointer-events:none}' +
         '#v420FirstDeal[hidden]{display:none!important}' +
         '#v420FirstDeal .v420FirstCard{pointer-events:auto;width:100%;max-width:440px;border-radius:18px;overflow:hidden;background:#14120C;color:#FFF7DD;box-shadow:0 14px 34px rgba(0,0,0,.4);display:flex;flex-direction:column}' +
         '#v420FirstDeal .v420FirstTop{display:flex;align-items:center;gap:6px;padding:8px 10px 6px}' +
         '#v420FirstDeal .v420FirstTop b{flex:1;min-width:0;font-size:13px;font-weight:900;color:#FFD86B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v420FirstDeal .v420FirstX{flex:none;width:28px;height:28px;border:0;border-radius:50%;background:rgba(255,255,255,.14);color:#fff;font-size:12px;font-weight:900;cursor:pointer}' +
         '#v420FirstDeal .v420FirstStage{position:relative;min-height:150px}' +
         '#v420FirstDeal .v420FirstSlide{position:absolute;inset:0;display:flex;align-items:stretch;opacity:0;transition:opacity .55s ease;pointer-events:none}' +
         '#v420FirstDeal .v420FirstSlide.on{opacity:1;pointer-events:auto}' +
         '#v420FirstDeal .v420FirstSlide img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.75}' +
         '#v420FirstDeal .v420FirstShade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.1),rgba(0,0,0,.78))}' +
         '#v420FirstDeal .v420FirstTx{position:relative;z-index:1;display:flex;flex-direction:column;justify-content:flex-end;gap:2px;padding:14px;width:100%}' +
         '#v420FirstDeal .v420FirstTx b{font-size:17px;font-weight:900;line-height:1.25}' +
         '#v420FirstDeal .v420FirstTx span{font-size:12.5px;font-weight:800}' +
         '#v420FirstDeal .v420FirstTx em{font-style:normal;font-size:16px;font-weight:900;color:#FFE08A}' +
         '#v420FirstDeal .v420FirstDots{position:absolute;right:12px;bottom:10px;z-index:2;display:flex;gap:4px}' +
         '#v420FirstDeal .v420FirstDot{width:6px;height:6px;border-radius:999px;border:0;padding:0;background:rgba(255,255,255,.4)}' +
         '#v420FirstDeal .v420FirstDot.on{background:#FFD43B;width:14px}' +
         '#v420FirstDeal .v420FirstBtns{display:flex;gap:6px;padding:8px 10px 10px}' +
         '#v420FirstDeal .v420FirstBtns button{flex:1;min-height:38px;border-radius:11px;border:1.5px solid rgba(255,216,107,.55);background:rgba(255,216,107,.12);color:#FFD86B;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '#v420FirstDeal .v420FirstBtns button.pri{background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;border-color:#2B2110}';
    /* ---------- 등급별 할인권 설정 ---------- */
    s += '.v420TierBox{margin-top:8px;padding:10px 10px 8px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFFBEF;display:flex;flex-direction:column;gap:6px}' +
         'html[data-theme="dark"] .v420TierBox{background:#262012;border-color:#8A6A1E}' +
         '.v420TierBox>b{font-size:12.5px;font-weight:900;color:#7C4A00}' +
         'html[data-theme="dark"] .v420TierBox>b{color:#FDE68A}' +
         '.v420TierRow{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:800}' +
         '.v420TierRow label{display:flex;align-items:center;gap:5px;flex:1;min-width:0}' +
         '.v420TierRow input[type="checkbox"]{width:18px;height:18px;accent-color:#F59E0B;flex:none;margin:0}' +
         '.v420TierRow input[type="number"]{width:58px;min-height:32px;padding:0 6px;border-radius:9px;border:1.5px solid rgba(128,128,128,.32);background:#fff;color:inherit;font-family:inherit;font-size:12px;font-weight:900;text-align:right}' +
         'html[data-theme="dark"] .v420TierRow input[type="number"]{background:#1C2028}' +
         '.v420TierNote{font-size:10.5px;font-weight:700;line-height:1.45;color:#6B5B2A;word-break:keep-all}' +
         'html[data-theme="dark"] .v420TierNote{color:#D6C48A}';
    /* ---------- 4대 카테고리 ---------- */
    s += '.v420CatBar{display:flex;gap:5px;overflow-x:auto;padding:2px 0 6px;scrollbar-width:none}' +
         '.v420CatBar::-webkit-scrollbar{display:none}' +
         '.v420CatBtn{flex:none;min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid #E5E8EB;background:#F2F4F6;color:#4E5968;font-family:inherit;font-size:11.5px;font-weight:800;white-space:nowrap;cursor:pointer}' +
         '.v420CatBtn.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
         'html[data-theme="dark"] .v420CatBtn{background:#1C2028;border-color:#2B313C;color:#B0B8C1}' +
         '.v420CatFields{display:flex;flex-direction:column;gap:5px;margin:2px 0 7px;padding:8px;border-radius:12px;border:1.5px dashed #C9A227;background:#FFFCF0}' +
         'html[data-theme="dark"] .v420CatFields{background:#221D10;border-color:#8A6A1E}' +
         '.v420CatFields b{font-size:11.5px;font-weight:900;color:#7C4A00}' +
         'html[data-theme="dark"] .v420CatFields b{color:#FDE68A}' +
         '.v420CatFields input,.v420CatFields select{width:100%;min-height:34px;padding:0 9px;border-radius:9px;border:1.5px solid #E3E8EE;background:#fff;color:inherit;font-family:inherit;font-size:12px;font-weight:800;box-sizing:border-box}' +
         'html[data-theme="dark"] .v420CatFields input,html[data-theme="dark"] .v420CatFields select{background:#11151C;border-color:#2B313C}' +
         '.v420CatRow{display:flex;align-items:center;gap:6px}' +
         '.v420CatRow label{flex:1;min-width:0;font-size:11px;font-weight:800;color:#5B6472}' +
         'html[data-theme="dark"] .v420CatRow label{color:#AAB3C2}' +
         '.v420CatSt{font-size:10.5px;font-weight:800;line-height:1.45;color:#7C4A00}' +
         'html[data-theme="dark"] .v420CatSt{color:#FDE68A}';
    /* ---------- 고객 공개 메뉴 필터 · 145번 도크 하단 밀착 ---------- */
    s += 'html.v402DockOn #ch3App .ch3-tabs{padding-bottom:4px !important}html.v402DockOn #ch3App .ch3-main{padding-bottom:10px !important}' +
         'html.v402DockOn.v403Split.v404Stack #ch3App{bottom:var(--v402DockH,0px) !important;margin-bottom:0 !important}';
    /* ---------- BeeChat [가게] 탭 — 제목·안내 삭제 + 상태 필터 칩 ---------- */
    s += '#ch3App #v406ShopTab .v406ShopTabHead,#ch3App #v406ShopTab .v406ShopTabNote{display:none!important}' +
         '#ch3App #v406ShopTab{padding-top:0 !important}' +
         '#ch3App .v420ShopChips{display:flex;gap:4px;overflow-x:auto;flex-wrap:nowrap;margin:0 0 5px;padding:1px 1px 2px;scrollbar-width:none}' +
         '#ch3App .v420ShopChips::-webkit-scrollbar{display:none}' +
         '#ch3App .v420ShopChip{flex:none;min-height:28px;padding:0 10px;border-radius:999px;border:1.5px solid rgba(128,128,128,.32);background:#FFFFFF;color:#475569;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '#ch3App .v420ShopChip.on{background:#2B2110;color:#FFD43B;border-color:#2B2110}' +
         'html[data-theme="dark"] #ch3App .v420ShopChip{background:#1C2028;color:#BAC2CF}' +
         'html[data-theme="dark"] #ch3App .v420ShopChip.on{background:#FFD43B;color:#171200;border-color:#FFD43B}' +
         '#ch3App #v406ShopList .ch3-room.v420Filtered{display:none !important}' +
         /* 146번: 1호점 배지 → 아바타 아래 겹침 + 가로 2분할 세로 여백 축소 */
         '#ch3App .v393BkAvWrap{position:relative;display:inline-flex;flex:none;align-items:center;justify-content:center}' +
         '#ch3App .v420AvBranch{position:absolute;left:50%;bottom:-7px;transform:translateX(-50%);font-style:normal;font-size:8.5px !important;line-height:1.25 !important;padding:0 4px !important;white-space:nowrap;z-index:2;border-radius:999px}' +
         'html.v404Split2 #ch3App .v406ShopRoom,html.v403Split #ch3App .v406ShopRoom{padding:4px 8px !important;gap:6px !important}' +
         'html.v403Split #ch3App #v406ShopList{gap:5px !important;padding:4px 2px 3px !important}' +
         'html.v403Split #ch3App .v406ShopRoom .ch3-av{width:30px !important;height:30px !important;border-radius:9px !important}' +
         'html.v403Split #ch3App .v406ShopRoom .ch3-roomsub{margin-top:-1px !important;line-height:1.25 !important}';
    /* ---------- 업체 홍보 게시판 ---------- */
    s += '#v381PromoPanel.v420Promo .v420PrHead{display:flex;align-items:center;gap:6px;flex-wrap:nowrap}' +
         '#v381PromoPanel.v420Promo .v420PrHead h4{flex:none;margin:0;font-size:16px;font-weight:900;white-space:nowrap}' +
         '#v381PromoPanel.v420Promo .v420PrBack{min-height:32px;padding:0 9px;border:1.5px solid var(--line);border-radius:9px;background:var(--card);color:var(--ink);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '#v381PromoPanel.v420Promo .v420PrSearch{flex:1 1 auto;min-width:0;min-height:32px;padding:0 9px;border:1.5px solid var(--line);border-radius:9px;background:var(--card);color:var(--ink);font-family:inherit;font-size:11.5px;font-weight:800}' +
         '#v381PromoPanel.v420Promo .v420PrWrite{flex:none;min-height:32px;padding:0 11px;border:1.5px solid #B45309;border-radius:9px;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         '#v381PromoPanel.v420Promo .v420PrMail{margin:2px 0 8px;text-align:center;font-size:12px;font-weight:900;color:#B45309;word-break:break-all}' +
         'html[data-theme="dark"] #v381PromoPanel.v420Promo .v420PrMail{color:#FFD86B}' +
         '#v381PromoPanel.v420Promo .v420PrGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}' +
         '#v381PromoPanel.v420Promo .v420PrCard{position:relative;display:flex;flex-direction:column;text-align:left;padding:0;border:1.5px solid var(--line);border-radius:15px;overflow:hidden;background:var(--card);color:var(--ink);font-family:inherit;cursor:pointer}' +
         '#v381PromoPanel.v420Promo .v420PrPhoto{width:100%;aspect-ratio:4/3;background:linear-gradient(135deg,#E2E8F0,#CBD5E1);display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative}' +
         'html[data-theme="dark"] #v381PromoPanel.v420Promo .v420PrPhoto{background:#1C2028}' +
         '#v381PromoPanel.v420Promo .v420PrPhoto img{width:100%;height:100%;object-fit:cover;display:block}' +
         '#v381PromoPanel.v420Promo .v420PrPhoto em{font-style:normal;font-size:24px;font-weight:900;color:#64748B}' +
         '#v381PromoPanel.v420Promo .v420PrBigTag{position:absolute;left:6px;top:6px;padding:1px 7px;border-radius:999px;background:#111827;color:#FFD86B;font-size:10px;font-weight:900}' +
         '#v381PromoPanel.v420Promo .v420PrBody{padding:8px 9px 10px;display:flex;flex-direction:column;gap:2px}' +
         '#v381PromoPanel.v420Promo .v420PrName{font-size:13px;font-weight:900;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v381PromoPanel.v420Promo .v420PrMeta{font-size:11px;font-weight:700;color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v381PromoPanel.v420Promo .v420PrEmpty{grid-column:1/-1;padding:14px 10px;border:1.5px dashed var(--line);border-radius:14px;text-align:center;font-size:12px;font-weight:800;color:var(--sub)}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v420Css')) return;
      var st = document.createElement('style'); st.id = 'v420Css';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① 커뮤니티 아이콘 — 꿀단지(HoneyWay) · 업체 홍보 · 특가
     ===================================================================== */
  function openHoneyWay() {
    try { if (window.jb276 && typeof window.jb276.commBack === 'function') window.jb276.commBack(); } catch (e0) { }
    try { if (window.jb276 && typeof window.jb276.resetOnClose === 'function') window.jb276.resetOnClose(); } catch (e0b) { }
    try { var ai = el('aiModal'); if (ai && !ai.hidden && typeof window.closeAiModal === 'function') window.closeAiModal(); } catch (e1) { }
    if (ownerModeOn()) {
      try { if (window.jb400OwnerPip && typeof window.jb400OwnerPip.openHoney === 'function') { window.jb400OwnerPip.openHoney(); return true; } } catch (e2) { }
      try { if (window.jb402TabletDesktop && window.jb402TabletDesktop.dockClick) { window.jb402TabletDesktop.dockClick('v409'); } } catch (e2b) { }
    }
    try {
      if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) {
        var st = JB_CH3_MESSENGER.getState();
        if (st) { st.tab = 'autoreserve'; st.view = 'tabs'; st.roomId = null; st.room = null; }
      }
    } catch (e3) { }
    try { if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ tab: 'autoreserve' }); return true; } } catch (e4) { }
    try { var tabBtn = qs('#ch3Tabs5 .ch3-tabAuto'); if (tabBtn && tabBtn.click) { tabBtn.click(); return true; } } catch (e5) { }
    return false;
  }
  var ICON_DONE = false;
  function decorateIcons() {
    try {
      var grid = el('v276Grid'); if (!grid) return;
      /* HoneyWay 꿀단지 */
      var b = el('v276IcoAutoReserve');
      if (b) {
        if (b.getAttribute('data-v420-pot') !== '1') { b.setAttribute('data-v420-pot', '1'); b.setAttribute('aria-label', 'HoneyWay 꿀단지'); b.title = 'HoneyWay · 꿀단지'; }
        var icoA = qs('.v276ico', b);
        if (icoA && !qs('[data-v420-honeypot]', icoA)) {
          /* v372 아이콘 칠하기가 SVG 를 갈아끼우면 매 tick 다시 꿀단지로 */
          icoA.className = 'v276ico v276icoAuto v420PotIco';
          icoA.innerHTML = HONEYPOT_SVG;
        }
        var cp = qs('#v276IcoAutoReserve .v366commPrem'); if (cp && cp.parentNode) cp.parentNode.removeChild(cp);
        var lab = el('v276LabAuto'); if (lab && lab.textContent !== 'HoneyWay') lab.textContent = 'HoneyWay';
      }
      /* 업체 홍보 아이콘 정상 복구 */
      var p = el('v276IcoPromo');
      if (p) {
        var ico = qs('.v276ico', p);
        if (ico && p.getAttribute('data-v420-promo-ico') !== '1') {
          p.setAttribute('data-v420-promo-ico', '1');
          ico.className = 'v276ico v276icoPromo v420PromoIco';
          ico.innerHTML = PROMO_SVG;
        }
        var pl = el('v276LabPromo'); if (pl && pl.textContent !== '업체 홍보') pl.textContent = '업체 홍보';
      }
      /* 제휴 특가 → 특가 */
      var dl = el('v276IcoDeals');
      if (dl) {
        var dlab = qs('.v276lab', dl);
        if (dlab && dlab.textContent !== '특가') dlab.textContent = '특가';
        var sb = qs('.v276soonBadge', dl); if (sb && sb.style.display !== 'none') sb.style.display = 'none';
      }
      ICON_DONE = true;
    } catch (e) { }
  }

  /* =====================================================================
     특가 데이터 모델 · 등급
     ===================================================================== */
  function dealList() { var a = jGet(LS_DEALS, []); if (Object.prototype.toString.call(a) !== '[object Array]') a = []; return a; }
  function dealSave(arr) { jSet(LS_DEALS, arr || []); }
  function numDeal(d) {
    d = d || {};
    var pct = Math.max(0, Math.min(90, Math.round(num(d.discountPct))));
    var orig = Math.max(0, Math.round(num(d.origPrice)));
    var sale = (orig > 0 && pct > 0) ? Math.max(0, Math.round(orig * (100 - pct) / 100)) : Math.max(0, Math.round(num(d.salePrice)));
    return {
      id: String(d.id || ''), shopId: String(d.shopId || ''), shopName: String(d.shopName || '가게'), city: String(d.city || ''),
      tier: TIER_RANK[d.tier] ? String(d.tier) : 'general', discountPct: pct, itemId: String(d.itemId || ''), itemName: String(d.itemName || ''),
      origPrice: orig, salePrice: sale, currency: String(d.currency || 'THB'), photos: (Object.prototype.toString.call(d.photos) === '[object Array]') ? d.photos.slice(0, 3) : [],
      startDate: String(d.startDate || ''), endDate: String(d.endDate || ''), status: String(d.status || 'pending'), source: String(d.source || 'owner'),
      createdAt: num(d.createdAt)
    };
  }
  function dealExpired(d, today) { var t = today || todayStr(); if (!d) return false; if (d.startDate && t < d.startDate) return true; if (d.endDate && t > d.endDate) return true; return false; }
  function sweepExpired() {
    var a = dealList(), ch = false, t = todayStr();
    for (var i = 0; i < a.length; i++) { if (a[i] && a[i].status === 'approved' && dealExpired(a[i], t)) { a[i].status = 'expired'; ch = true; } }
    if (ch) { dealSave(a); refreshDealsUi(); }
    return ch;
  }
  function rankDeals(list) {
    var arr = (list || []).slice();
    arr.sort(function (a, b) {
      var ra = TIER_RANK[a && a.tier] || 1, rb = TIER_RANK[b && b.tier] || 1;
      if (ra !== rb) return rb - ra;
      var da = num(a && a.discountPct), db = num(b && b.discountPct);
      if (da !== db) return db - da;
      return num(b && b.createdAt) - num(a && a.createdAt);
    });
    return arr;
  }
  function approvedDeals(city) {
    var a = dealList(), out = [], t = todayStr();
    for (var i = 0; i < a.length; i++) {
      var d = a[i]; if (!d || d.status !== 'approved') continue;
      if (dealExpired(d, t)) continue;
      if (city && String(d.city || '') && String(d.city) !== String(city)) continue;
      out.push(d);
    }
    return rankDeals(out);
  }
  function addDeal(d) {
    var a = dealList(); var nd = numDeal(d);
    if (!nd.id) nd.id = uid('dl');
    if (!nd.createdAt) nd.createdAt = Date.now();
    a.unshift(nd); dealSave(a);
    return nd;
  }
  function approveDeal(id) {
    var a = dealList(), hit = null;
    for (var i = 0; i < a.length; i++) { if (a[i] && String(a[i].id) === String(id)) { a[i].status = 'approved'; hit = a[i]; break; } }
    if (!hit) return false;
    dealSave(a); refreshDealsUi(); renderFirstDeal(); syncHoneyDeals();
    toast('특가를 승인했어요 · HoneyWay · 특가 탭 · 현지 첫 화면 3곳에 게시돼요');
    return true;
  }

  /* ---------- 등급별 할인권 ---------- */
  function tiersAll() { var o = jGet(LS_TIERS, {}); return (o && typeof o === 'object') ? o : {}; }
  function tiersGet(shopId) {
    var all = tiersAll(); var t = all[String(shopId || '')] || null;
    var out = { general: { on: false, pct: 5 }, pro: { on: false, pct: 10 }, premium: { on: false, pct: 10 } };
    if (t && typeof t === 'object') {
      for (var i = 0; i < TIER_KEYS.length; i++) { var k = TIER_KEYS[i]; if (t[k]) { out[k].on = !!t[k].on; var p = Math.round(num(t[k].pct)); if (p > 0) out[k].pct = Math.max(0, Math.min(50, p)); } }
    }
    return out;
  }
  function tiersSet(shopId, t) {
    var all = tiersAll(); var sid = String(shopId || ''); if (!sid) return null;
    var clean = { general: { on: !!(t && t.general && t.general.on), pct: Math.max(0, Math.min(50, Math.round(num(t.general && t.general.pct)))) },
      pro: { on: !!(t && t.pro && t.pro.on), pct: Math.max(0, Math.min(50, Math.round(num(t.pro && t.pro.pct)))) },
      premium: { on: !!(t && t.premium && t.premium.on), pct: Math.max(5, Math.min(50, Math.round(num(t.premium && t.premium.pct)))) } };
    if (clean.premium.on && clean.premium.pct < 5) clean.premium.pct = 5;
    all[sid] = clean; jSet(LS_TIERS, all);
    return clean;
  }
  function tierSet(shopId, tier, on, pct) {
    var t = tiersGet(shopId); if (!TIER_RANK[tier]) return null;
    t[tier].on = !!on; if (pct != null) t[tier].pct = Math.max(0, Math.min(50, Math.round(num(pct))));
    if (tier === 'premium' && t.premium.on && t.premium.pct < 5) t.premium.pct = 5;
    var out = tiersSet(shopId, t);
    try { if (OState() && OState().form) OState().form.v420Tiers = out; } catch (e0) { }
    try {
      var cb = el('v420TierOn_' + tier), pc = el('v420TierPct_' + tier);
      if (cb) cb.checked = !!t[tier].on;
      if (pc) pc.value = String(t[tier].pct);
    } catch (e1) { }
    return out;
  }
  function tierOfShop(shopId) {
    var t = tiersGet(shopId);
    if (t.premium.on) return 'premium';
    if (t.pro.on) return 'pro';
    if (t.general.on) return 'general';
    return '';
  }
  function canUseCoupon(memberTier, shopTier) {
    var mr = TIER_RANK[memberTier] || 0, sr = TIER_RANK[shopTier] || 0;
    if (!sr) return false; if (!mr) return false;
    return mr >= sr;
  }
  function couponFor(shopId, memberTier, amount) {
    var t = tiersGet(shopId); var mt = String(memberTier || 'general');
    var best = null;
    for (var i = 0; i < TIER_KEYS.length; i++) {
      var k = TIER_KEYS[i]; if (!t[k].on) continue;
      if (!canUseCoupon(mt, k)) continue;
      if (!best || t[k].pct > best.pct) best = { tier: k, pct: t[k].pct };
    }
    if (!best) return { ok: false, pct: 0, discount: 0, final: Math.round(num(amount)) };
    var amt = Math.max(0, Math.round(num(amount)));
    var disc = Math.round(amt * best.pct / 100);
    return { ok: true, tier: best.tier, pct: best.pct, discount: disc, final: amt - disc };
  }
  function couponPreviewHtml(shopId, amount, memberTier) {
    var c = couponFor(shopId, memberTier || 'premium', amount);
    if (!c.ok) return '<div class="v420PrevBox" data-v420-coupon="0"><b>' + esc(TIER_LAB[memberTier || 'premium']) + '</b> 회원 사용 가능한 할인권이 없어요</div>';
    return '<div class="v420PrevBox" data-v420-coupon="1"><b>' + esc(TIER_LAB[memberTier || 'premium']) + '</b> 회원 자동 할인 미리보기 · ' + esc(comma(amount)) + ' → <b>' + esc(comma(c.final)) + '</b> (' + c.pct + '% · ' + esc(comma(c.discount)) + ' 절약)</div>';
  }

  /* ---------- 도시/위치 ---------- */
  function detectMode() {
    var forced = lsGet(LS_CITY);
    if (forced) return { mode: 'abroad', city: forced, src: 'sim' };
    try {
      var b = window.jb355Deals;
      if (b && typeof b.detectCc === 'function') {
        var c = b.detectCc() || {};
        var cc = String(c.cc || '').toUpperCase();
        if (cc && cc !== 'KR') return { mode: 'abroad', city: (CITY_BY_CC[cc] || cc), cc: cc, src: c.src || '' };
        return { mode: 'home', city: '', cc: cc || 'KR', src: c.src || '' };
      }
    } catch (e0) { }
    return { mode: 'home', city: '', cc: 'KR', src: 'default' };
  }
  function flightDeals() {
    try {
      var b = window.jb355Deals; if (!b || typeof b.state !== 'function') return [];
      var st = b.state(); var arr = (st && st.deals) || []; var out = [];
      for (var i = 0; i < arr.length && i < 8; i++) {
        var d = arr[i] || {}; if (!d.destination) continue;
        var city = String(d.city || d.destinationName || '');
        try { if (b.cityName) city = String(b.cityName(d.destination) || city); } catch (e0) { }
        out.push({ id: 'fl_' + String(d.destination) + '_' + i, dest: String(d.destination), city: city || String(d.destination), price: num(d.price), currency: String(d.currency || (st.currency || 'krw')).toUpperCase() });
      }
      return out;
    } catch (e1) { return []; }
  }

  /* =====================================================================
     특가 패널 (#v420Deals)
     ===================================================================== */
  var PANEL = { slideIdx: 0, slideAt: 0, mode: '' };
  function ensureDealsPanel() {
    var card = el('v276CommCard'); if (!card) return null;
    var box = el('v420Deals'); if (box) return box;
    box = document.createElement('div'); box.id = 'v420Deals'; box.hidden = true; box.setAttribute('data-v420-deals', '1');
    var foot = el('v287CommFoot');
    if (foot && foot.parentNode === card) card.insertBefore(box, foot); else card.appendChild(box);
    return box;
  }
  function dealSlideItems() {
    var m = detectMode();
    if (m.mode === 'abroad') {
      var loc = approvedDeals(m.city);
      var out = [];
      for (var i = 0; i < loc.length; i++) out.push({ kind: 'local', id: loc[i].id, title: loc[i].shopName, sub: (loc[i].itemName || '') + ' · ' + loc[i].discountPct + '% 할인', price: loc[i].salePrice + ' ' + loc[i].currency, photo: (loc[i].photos && loc[i].photos[0]) || '', disc: loc[i].discountPct, city: loc[i].city || m.city });
      return { mode: 'abroad', city: m.city, tag: (m.city || '현지') + ' 로컬 제휴 특가', items: out };
    }
    var fl = flightDeals(); var fo = [];
    for (var j = 0; j < fl.length; j++) fo.push({ kind: 'flight', id: fl[j].id, title: fl[j].city + ' 항공권', sub: '오늘 땡처리 항공 특가', price: comma(fl[j].price) + ' ' + fl[j].currency, photo: '', disc: 0, city: fl[j].city });
    return { mode: 'home', city: '', tag: '항공 특가 (오늘 땡처리)', items: fo };
  }
  function dealCardHtml(d) {
    var ph = (d.photos && d.photos[0]) || '';
    var h = '<button type="button" class="v420DealCard" data-v420-act="dealOpen" data-id="' + esc(d.id) + '">';
    h += '<span class="v420DealPhoto"><img src="' + esc(ph) + '" alt="" loading="lazy" onerror="try{this.style.display=&quot;none&quot;}catch(e){}">' + (ph ? '' : '<em>' + esc(String(d.shopName || '특').charAt(0)) + '</em>') + '</span>';
    h += '<em class="v420DealDisc">-' + esc(String(d.discountPct)) + '%</em>';
    h += '<span class="v420DealTier">' + esc(TIER_LAB[d.tier] || '일반') + '</span>';
    h += '<span class="v420DealBody"><b class="v420DealName">' + esc(d.shopName) + '</b>' +
      '<span class="v420DealItem">' + esc(d.itemName || '') + (d.city ? (' · ' + esc(d.city)) : '') + '</span>' +
      '<span class="v420DealPrice"><s>' + esc(comma(d.origPrice)) + '</s>' + esc(comma(d.salePrice)) + ' ' + esc(d.currency) + '</span></span>';
    h += '</button>';
    return h;
  }
  function paintDealsPanel() {
    var box = el('v420Deals'); if (!box) return false;
    var sl = dealSlideItems();
    var loc = approvedDeals(sl.mode === 'abroad' ? sl.city : '');
    var fl = flightDeals();
    PANEL.mode = sl.mode;
    var items = sl.items;
    if (PANEL.slideIdx >= items.length) PANEL.slideIdx = 0;
    if (PANEL.slideIdx < 0) PANEL.slideIdx = 0;
    var isOwner = ownerModeOn() && isOwnerAccount();
    var h = '<div class="v420dHead"><button type="button" class="v420dBack" data-v420-act="dealsBack">← 돌아가기</button><h4>특가</h4>' +
      (isOwner ? '<button type="button" class="v420dApply" id="v420ApplyBtn" data-v420-act="applyStart">특가 신청</button>' : '') + '</div>';
    /* 사진 전환 슬라이드 */
    h += '<div class="v420dSlide" id="v420DealSlide" data-mode="' + esc(sl.mode) + '" data-city="' + esc(sl.city || '') + '" data-n="' + items.length + '">' +
      '<span class="v420dSlideTag" id="v420SlideTag">' + esc(sl.tag) + '</span>';
    if (items.length) {
      for (var i = 0; i < items.length; i++) {
        var it = items[i];
        h += '<img class="v420dSlideImg' + (i === PANEL.slideIdx ? ' on' : '') + '" data-v420-slide="' + i + '" src="' + esc(it.photo || '') + '" alt="" onerror="try{this.style.visibility=&quot;hidden&quot;}catch(e){}">';
      }
      h += '<span class="v420dSlideShade"></span><div class="v420dSlideTx" id="v420SlideTx"><b>' + esc(items[PANEL.slideIdx].title) + '</b><span>' + esc(items[PANEL.slideIdx].sub) + '</span><em>' + esc(items[PANEL.slideIdx].price) + '</em></div>';
      h += '<div class="v420dDots">';
      for (var dd = 0; dd < items.length; dd++) h += '<button type="button" class="v420dDot' + (dd === PANEL.slideIdx ? ' on' : '') + '" data-v420-act="slideDot" data-i="' + dd + '" aria-label="특가 ' + (dd + 1) + '"></button>';
      h += '</div>';
    } else {
      h += '<span class="v420dSlideShade"></span><div class="v420dSlideTx"><b>' + esc(sl.tag) + '</b><span>' + (sl.mode === 'abroad' ? '이 도시에 승인된 로컬 제휴 특가가 아직 없어요' : '오늘 롼처리 항공 특가를 불러오는 중이에요') + '</span></div>';
    }
    h += '</div>';
    /* 로컬 제휴 특가 */
    h += '<div class="v420dSec"><b>로컬 제휴 특가</b><span>할인율 높은 순 · 프리미엄 &gt; PRO &gt; 일반</span></div>';
    if (loc.length) { h += '<div class="v420DealGrid" id="v420LocalGrid">'; for (var l = 0; l < loc.length; l++) h += dealCardHtml(loc[l]); h += '</div>'; }
    else h += '<div class="v420dEmpty" id="v420LocalEmpty">아직 승인된 로컬 제휴 특가가 없어요</div>';
    /* 항공 특가 */
    h += '<div class="v420dSec"><b>항공 특가 · 오늘 땡처리</b><span>실시간 최저가</span></div>';
    if (fl.length) {
      h += '<div class="v420DealGrid" id="v420FlightGrid">';
      for (var f = 0; f < fl.length; f++) h += '<div class="v420DealCard" data-v420-flight="' + esc(fl[f].id) + '"><span class="v420DealPhoto"><em>✈</em></span><span class="v420DealBody"><b class="v420DealName">' + esc(fl[f].city) + '</b><span class="v420DealItem">오늘 땡처리 항공 특가</span><span class="v420DealPrice">' + esc(comma(fl[f].price)) + ' ' + esc(fl[f].currency) + '</span></span></div>';
      h += '</div>';
    } else h += '<div class="v420dEmpty" id="v420FlightEmpty">오늘 항공 특가를 불러오지 못했어요</div>';
    h += '<p class="v420dNote">특가는 운영자 승인으로만 게시돼요 · 직접 글쓰기는 없어요 · 허위 할인 금지</p>';
    box.innerHTML = h;
    return true;
  }
  function openDeals() {
    var box = ensureDealsPanel(); if (!box) return false;
    var v310 = el('v310Deals'); if (v310) v310.hidden = true;
    var ids = ['v276SharePanel', 'v276BoardPanel', 'v276QaPanel', 'v276BestPanel', 'v276SoonPanel', 'v310CommSet', 'v381PromoPanel'];
    for (var i = 0; i < ids.length; i++) { var p = el(ids[i]); if (p) p.hidden = true; }
    var grid = el('v276Grid'); if (grid) grid.hidden = true;
    var sub = el('v276CommSub'); if (sub) sub.hidden = true;
    var nick = el('v276HubNickRow'); if (nick) nick.hidden = true;
    box.hidden = false; PANEL.slideIdx = 0;
    paintDealsPanel();
    try { var card = el('v276CommCard'); if (card) card.scrollTop = 0; } catch (e) { }
    return true;
  }
  function closeDeals() {
    var box = el('v420Deals'); if (box) box.hidden = true;
    var grid = el('v276Grid'); if (grid) grid.hidden = false;
    var sub = el('v276CommSub'); if (sub) sub.hidden = false;
    try { if (window.jb276 && typeof window.jb276.panelBack === 'function') { /* 커뮤니티 상태 동기화 */ } } catch (e0) { }
    return true;
  }
  function slideNext(step) {
    var info = dealSlideItems(); var n = info.items.length; if (n <= 0) return false;
    PANEL.slideIdx = (PANEL.slideIdx + (step || 1) + n) % n; PANEL.slideAt = Date.now();
    var imgs = qsa('#v420DealSlide .v420dSlideImg');
    if (imgs.length === n) {
      for (var i = 0; i < n; i++) { if (i === PANEL.slideIdx) imgs[i].classList.add('on'); else imgs[i].classList.remove('on'); }
      var tx = el('v420SlideTx'); var it = info.items[PANEL.slideIdx];
      if (tx && it) tx.innerHTML = '<b>' + esc(it.title) + '</b><span>' + esc(it.sub) + '</span><em>' + esc(it.price) + '</em>';
      var dots = qsa('#v420DealSlide .v420dDot');
      for (var j = 0; j < dots.length; j++) { if (j === PANEL.slideIdx) dots[j].classList.add('on'); else dots[j].classList.remove('on'); }
    } else paintDealsPanel();
    return true;
  }
  function refreshDealsUi() {
    try { var box = el('v420Deals'); if (box && !box.hidden) paintDealsPanel(); } catch (e0) { }
    try { renderFirstDeal(); } catch (e1) { }
  }

  /* ---------- 특가 상세 (할인권 미리보기) ---------- */
  function openDealDetail(id) {
    var a = dealList(); var d = null;
    for (var i = 0; i < a.length; i++) if (a[i] && String(a[i].id) === String(id)) { d = a[i]; break; }
    if (!d) return false;
    var box = el('v420DealDetail');
    if (!box) { box = document.createElement('div'); box.id = 'v420DealDetail'; box.className = 'v420Sheet'; box.hidden = true; (document.body || document.documentElement).appendChild(box); }
    var h = '<div class="v420SheetCard" role="dialog" aria-label="특가 상세"><div class="v420SheetRow"><h3>' + esc(d.shopName) + '</h3><button type="button" class="v420SheetX" data-v420-act="sheetClose" data-target="v420DealDetail" aria-label="닫기">✕</button></div>' +
      '<p>' + esc(d.itemName || '') + ' · ' + esc(d.city || '') + ' · ' + esc(TIER_LAB[d.tier] || '일반') + ' 등급 할인권</p>' +
      '<div class="v420PrevBox"><s>' + esc(comma(d.origPrice)) + ' ' + esc(d.currency) + '</s> → <b>' + esc(comma(d.salePrice)) + ' ' + esc(d.currency) + '</b> · ' + esc(String(d.discountPct)) + '% 할인' + (d.endDate ? (' · ' + esc(d.endDate) + '까지') : '') + '</div>' +
      couponPreviewHtml(d.shopId, d.origPrice, 'premium') +
      couponPreviewHtml(d.shopId, d.origPrice, 'pro') +
      couponPreviewHtml(d.shopId, d.origPrice, 'general') +
      '<p>상위 등급 회원은 하위 등급 할인 가게에서도 자동으로 더 높은 할인을 받아요.</p>' +
      '<button type="button" class="v420Btn" data-v420-act="sheetClose" data-target="v420DealDetail">닫기</button></div>';
    box.innerHTML = h; box.hidden = false;
    return true;
  }

  /* ---------- 오너 [특가 신청] 흐름 ---------- */
  var APPLY = { step: 0, shopId: '', pct: 10, period: 7, itemId: '' };
  function ownerShops() {
    var out = [], seen = {};
    function push(s) { if (!s) return; var id = String(s.shopId || s._draftId || s.name || ''); if (!id || seen[id]) return; seen[id] = 1; out.push(s); }
    try { var w = window.jb389OwnerWin && jb389OwnerWin.state ? jb389OwnerWin.state() : null; if (w && w.shop) push(w.shop); } catch (e0) { }
    var O = OState();
    if (O) {
      if (Object.prototype.toString.call(O.shops) === '[object Array]') for (var i = 0; i < O.shops.length; i++) push(O.shops[i]);
      push(O.shop); push(O.form);
    }
    return out;
  }
  function applyItems(shop) {
    var out = []; if (!shop) return out;
    var secs = shop.sections || [];
    for (var i = 0; i < secs.length; i++) {
      var its = (secs[i] && secs[i].items) || [];
      for (var k = 0; k < its.length; k++) { var it = its[k]; if (!it) continue; var pr = num(it.price); if (!(pr > 0)) continue; out.push({ id: String(it.id || it.name || ('it' + k)), name: String(it.name || '메뉴'), price: pr, currency: String(it.currency || shop.currency || 'THB'), sectionName: String((secs[i] && secs[i].name) || '') }); }
    }
    return out;
  }
  function applyShop() {
    var shops = ownerShops(); if (!shops.length) return null;
    for (var i = 0; i < shops.length; i++) if (String(shops[i].shopId || shops[i]._draftId) === APPLY.shopId && applyItems(shops[i]).length) return shops[i];
    for (var j = 0; j < shops.length; j++) if (applyItems(shops[j]).length) return shops[j];
    return shops[0];
  }
  function applyEnsure() { return { warn: el('v420ApplyWarn'), form: el('v420ApplyForm') }; }
  function applyOverlay(id) {
    var o = el(id);
    if (!o) { o = document.createElement('div'); o.id = id; o.className = 'v420Sheet'; o.hidden = true; (document.body || document.documentElement).appendChild(o); }
    return o;
  }
  function applyStart() {
    var shops = ownerShops(); if (!shops.length) { toast('먼저 가게를 등록해 주세요'); return false; }
    var pick = applyShop() || shops[0];
    APPLY.step = 1; APPLY.shopId = String(pick.shopId || pick._draftId || ''); APPLY.itemId = '';
    var w = applyOverlay('v420ApplyWarn'); w.hidden = false;
    w.innerHTML = '<div class="v420SheetCard" role="dialog" aria-label="특가 신청 안내"><div class="v420SheetRow"><h3>특가 신청</h3><button type="button" class="v420SheetX" data-v420-act="sheetClose" data-target="v420ApplyWarn" aria-label="닫기">✕</button></div>' +
      '<p id="v420ApplyWarnTxt">할인율 높은 순 현지 첫 화면 노출 · 승인 후 게시 · 허위 할인 금지</p>' +
      '<p>승인되면 HoneyWay · 특가 탭 · 현지 첫 화면 슬라이드 3곳에 함께 게시됩니다. 기간이 끝나면 자동 종료돼요.</p>' +
      '<button type="button" class="v420Btn" id="v420ApplyWarnOk" data-v420-act="applyWarnOk">확인</button>' +
      '<button type="button" class="v420Btn ghost" data-v420-act="sheetClose" data-target="v420ApplyWarn">취소</button></div>';
    return true;
  }
  function applyOpenForm() {
    var w = el('v420ApplyWarn'); if (w) w.hidden = true;
    var shops = ownerShops(); var sh = applyShop();
    var items = applyItems(sh);
    if (sh) APPLY.shopId = String(sh.shopId || sh._draftId || '');
    if (!items.length) { toast('가게 메뉴에 금액이 있는 품목이 있어야 특가를 계산할 수 있어요'); return false; }
    if (!APPLY.itemId || !applyFindItem(items, APPLY.itemId)) APPLY.itemId = items[0].id;
    var t = tiersGet(APPLY.shopId);
    var tier = t.premium.on ? 'premium' : (t.pro.on ? 'pro' : (t.general.on ? 'general' : 'general'));
    if (!APPLY.pct || APPLY.pct < 5) APPLY.pct = t[tier].pct > 0 ? t[tier].pct : 10;
    var f = applyOverlay('v420ApplyForm'); f.hidden = false;
    var shopOpts = '';
    for (var i = 0; i < shops.length; i++) { var sid = String(shops[i].shopId || shops[i]._draftId || ''); shopOpts += '<option value="' + esc(sid) + '"' + (sid === APPLY.shopId ? ' selected' : '') + '>' + esc(String(shops[i].name || '가게 ' + (i + 1))) + '</option>'; }
    var itemOpts = '';
    for (var k = 0; k < items.length; k++) itemOpts += '<option value="' + esc(items[k].id) + '"' + (items[k].id === APPLY.itemId ? ' selected' : '') + '>' + esc(items[k].name + ' · ' + comma(items[k].price) + ' ' + items[k].currency) + '</option>';
    var h = '<div class="v420SheetCard" role="dialog" aria-label="특가 신청"><div class="v420SheetRow"><h3>특가 신청 · 할인율 · 기간</h3><button type="button" class="v420SheetX" data-v420-act="sheetClose" data-target="v420ApplyForm" aria-label="닫기">✕</button></div>' +
      '<label class="v420Fld">가게<select id="v420ApShop">' + shopOpts + '</select></label>' +
      '<label class="v420Fld">메뉴 품목 (기존 가게 금액 자동 계산)<select id="v420ApItem">' + itemOpts + '</select></label>' +
      '<label class="v420Fld">할인율 (%)<input type="number" id="v420ApPct" min="5" max="50" step="1" value="' + esc(String(APPLY.pct)) + '" inputmode="numeric"></label>' +
      '<div class="v420Chips" id="v420ApPctChips"><button type="button" data-v420-act="applyPct" data-v="5">5%</button><button type="button" data-v420-act="applyPct" data-v="10">10%</button><button type="button" data-v420-act="applyPct" data-v="15">15%</button><button type="button" data-v420-act="applyPct" data-v="20">20%</button></div>' +
      '<label class="v420Fld">기간<select id="v420ApPeriod"><option value="3"' + (APPLY.period === 3 ? ' selected' : '') + '>3일</option><option value="7"' + (APPLY.period === 7 ? ' selected' : '') + '>7일</option><option value="14"' + (APPLY.period === 14 ? ' selected' : '') + '>14일</option><option value="30"' + (APPLY.period === 30 ? ' selected' : '') + '>30일</option></select></label>' +
      '<div class="v420PrevBox" id="v420ApPreview">' + applyPreviewHtml() + '</div>' +
      '<div class="v420PrevBox" id="v420ApTierInfo">' + applyTierInfoHtml(t) + '</div>' +
      '<button type="button" class="v420Btn" id="v420ApSubmit" data-v420-act="applySubmit">신청하기</button>' +
      '<button type="button" class="v420Btn ghost" data-v420-act="sheetClose" data-target="v420ApplyForm">취소</button></div>';
    f.innerHTML = h;
    paintApplyChips();
    return true;
  }
  function applyFindItem(items, id) { for (var i = 0; i < items.length; i++) if (items[i].id === id) return items[i]; return null; }
  function applyPreviewHtml() {
    var sh = applyShop(); var items = applyItems(sh); var it = applyFindItem(items, APPLY.itemId);
    if (!it) return '품목을 골라 주세요';
    var pct = Math.max(0, Math.min(90, Math.round(num(APPLY.pct))));
    var sale = Math.round(it.price * (100 - pct) / 100);
    var end = addDays(todayStr(), APPLY.period);
    return '기존 가격 <b>' + esc(comma(it.price)) + ' ' + esc(it.currency) + '</b> → <b>' + esc(comma(sale)) + ' ' + esc(it.currency) + '</b> · ' + pct + '% 할인 (' + esc(comma(it.price - sale)) + ' 절약) · ' + esc(todayStr()) + ' ~ ' + esc(end);
  }
  function applyTierInfoHtml(t) {
    t = t || tiersGet(APPLY.shopId);
    var tier = t.premium.on ? 'premium' : (t.pro.on ? 'pro' : 'general');
    return '게시 등급 <b>' + esc(TIER_LAB[tier]) + '</b> · 노출 순위 프리미엄 &gt; PRO &gt; 일반' + (t.premium.on ? ' · 상위 노출 제공' : ' · 프리미엄 할인을 켜면 상위 노출이 제공됩니다');
  }
  function paintApplyChips() {
    var chips = qsa('#v420ApPctChips button');
    for (var i = 0; i < chips.length; i++) { if (num(chips[i].getAttribute('data-v')) === num(APPLY.pct)) chips[i].classList.add('on'); else chips[i].classList.remove('on'); }
  }
  function applySyncFromDom() {
    var s = el('v420ApShop'); if (s && s.value) APPLY.shopId = String(s.value);
    var it = el('v420ApItem'); if (it && it.value) APPLY.itemId = String(it.value);
    var p = el('v420ApPct'); if (p && p.value !== '') APPLY.pct = Math.max(0, Math.min(90, Math.round(num(p.value))));
    var pe = el('v420ApPeriod'); if (pe && pe.value) APPLY.period = Number(pe.value) || 7;
  }
  function applyRefreshPreview() {
    var pv = el('v420ApPreview'); if (pv) pv.innerHTML = applyPreviewHtml();
    var ti = el('v420ApTierInfo'); if (ti) ti.innerHTML = applyTierInfoHtml(tiersGet(APPLY.shopId));
    paintApplyChips();
  }
  function applySubmit() {
    applySyncFromDom();
    var sh = applyShop(); var items = applyItems(sh); var it = applyFindItem(items, APPLY.itemId);
    if (!sh || !it) { toast('가게와 품목을 골라 주세요'); return false; }
    var pct = Math.max(5, Math.min(50, Math.round(num(APPLY.pct))));
    var t = tiersGet(APPLY.shopId);
    var tier = t.premium.on ? 'premium' : (t.pro.on ? 'pro' : 'general');
    var sale = Math.round(it.price * (100 - pct) / 100);
    var photos = [];
    try { var ps = sh.photos || sh.cover || []; if (Object.prototype.toString.call(ps) === '[object Array]') photos = ps.slice(0, 3); else if (ps) photos = [ps]; } catch (e0) { }
    var nd = addDeal({ shopId: APPLY.shopId, shopName: String(sh.name || '가게'), city: String(sh.city || sh.region || ''), tier: tier, discountPct: pct, itemId: it.id, itemName: it.name, origPrice: it.price, salePrice: sale, currency: it.currency, photos: photos, startDate: todayStr(), endDate: addDays(todayStr(), APPLY.period), status: 'pending', source: 'owner' });
    var f = el('v420ApplyForm'); if (f) f.hidden = true;
    refreshDealsUi();
    try { if (window.jb397Toast) jb397Toast('특가 신청 완료 · 운영자 승인 대기 중이에요'); else toast('특가 신청 완료 · 운영자 승인 대기 중이에요'); } catch (e1) { }
    return nd;
  }

  /* =====================================================================
     첫 화면 특가 (#v420FirstDeal)
     ===================================================================== */
  var FIRST = { idx: 0, at: 0, shown: false };
  function firstSlides() {
    /* v439: 첫 화면 특가(#v420FirstDeal)는 항공 특가 전용으로 원복 — 유저 위치 기반 일반 가게 카드는 예약 홈/특가 목록에서만 노출 */
    var fl = flightDeals(); var fo = [];
    for (var j = 0; j < fl.length; j++) fo.push({ kind: 'flight', id: fl[j].id, title: fl[j].city + ' 항공권', sub: '오늘 땡처리 항공 특가', price: comma(fl[j].price) + ' ' + fl[j].currency, photo: '', disc: 0, city: fl[j].city });
    return { mode: 'home', city: '', tag: '항공 특가 (오늘 땡처리)', items: fo };
  }
  function ensureFirst() {
    var box = el('v420FirstDeal'); if (box) return box;
    box = document.createElement('div'); box.id = 'v420FirstDeal'; box.hidden = true;
    box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', '첫 화면 특가');
    (document.body || document.documentElement).appendChild(box);
    return box;
  }
  function renderFirstDeal() {
    var box = el('v420FirstDeal'); if (!box || box.hidden) return false;
    var sl = firstSlides(); var items = sl.items;
    if (FIRST.idx >= items.length) FIRST.idx = 0;
    var dots = '';
    for (var i = 0; i < items.length; i++) dots += '<button type="button" class="v420FirstDot' + (i === FIRST.idx ? ' on' : '') + '" data-v420-act="firstDot" data-i="' + i + '" aria-label="' + (i + 1) + '"></button>';
    var h = '<div class="v420FirstCard">' +
      '<div class="v420FirstTop"><b id="v420FirstTitle">' + esc(sl.tag) + '</b><button type="button" class="v420FirstX" id="v420FirstClose" data-v420-act="firstClose" aria-label="닫기">✕</button></div>' +
      '<div class="v420FirstStage" id="v420FirstStage" data-mode="' + esc(sl.mode) + '" data-city="' + esc(sl.city || '') + '" data-n="' + items.length + '">';
    if (items.length) {
      for (var k = 0; k < items.length; k++) {
        var it = items[k];
        h += '<div class="v420FirstSlide' + (k === FIRST.idx ? ' on' : '') + '" data-v420-first-slide="' + k + '">' +
          (it.photo ? '<img src="' + esc(it.photo) + '" alt="" onerror="try{this.style.display=&quot;none&quot;}catch(e){}">' : '') +
          '<span class="v420FirstShade"></span><div class="v420FirstTx"><b>' + esc(it.title) + '</b><span>' + esc(it.sub) + '</span><em>' + esc(it.price) + '</em></div></div>';
      }
      h += '<div class="v420FirstDots">' + dots + '</div>';
    } else {
      h += '<div class="v420FirstSlide on"><span class="v420FirstShade"></span><div class="v420FirstTx"><b>' + esc(sl.tag) + '</b><span>' + (sl.mode === 'abroad' ? '이 도시에 승인된 로컬 제휴 특가가 아직 없어요' : '오늘 땡처리 항공 특가를 준비 중이에요') + '</span></div></div>';
    }
    h += '</div><div class="v420FirstBtns"><button type="button" class="pri" id="v420FirstOpen" data-v420-act="firstOpenDeals">특가 전체 보기</button><button type="button" data-v420-act="firstClose">닫기</button></div></div>';
    box.innerHTML = h;
    return true;
  }
  function firstShow(force) {
    try { if (!force && lsGet(LS_FIRST) === todayStr()) return false; } catch (e0) { }
    var box = ensureFirst(); FIRST.idx = 0; FIRST.at = Date.now(); box.hidden = false; FIRST.shown = true;
    renderFirstDeal();
    return true;
  }
  function firstClose() {
    var box = el('v420FirstDeal'); if (box) box.hidden = true;
    lsSet(LS_FIRST, todayStr()); FIRST.shown = false;
    return true;
  }
  function firstNext(step) {
    var sl = firstSlides(); var n = sl.items.length; if (n <= 0) return false;
    FIRST.idx = (FIRST.idx + (step || 1) + n) % n; FIRST.at = Date.now();
    var box = el('v420FirstDeal'); if (!box) return false;
    var slides = qsa('.v420FirstSlide', box);
    if (slides.length === n) {
      for (var i = 0; i < n; i++) { if (i === FIRST.idx) slides[i].classList.add('on'); else slides[i].classList.remove('on'); }
      var dots = qsa('.v420FirstDot', box);
      for (var j = 0; j < dots.length; j++) { if (j === FIRST.idx) dots[j].classList.add('on'); else dots[j].classList.remove('on'); }
    } else renderFirstDeal();
    return true;
  }
  function firstOpenDeals() {
    firstClose();
    try { if (window.jb276 && typeof window.jb276.openCommunity === 'function') window.jb276.openCommunity('left'); } catch (e0) { }
    var box = el('v276CommModal');
    if (box) { box.hidden = false; try { box.classList.remove('v276slidein'); } catch (e1) { } }
    openDeals();
    return true;
  }
  /* HoneyWay 홈에 승인 특가 카드 삽입 */
  function syncHoneyDeals() {
    try {
      var home = el('v386Home'); if (!home) return false;
      var old = el('v420HoneyStrip'); if (old && old.parentNode) old.parentNode.removeChild(old);
      var loc = approvedDeals('');
      if (!loc.length) return false;
      var h = '<div class="v420HoneyStrip" id="v420HoneyStrip" style="display:flex;gap:8px;overflow-x:auto;padding:2px 0 6px">';
      for (var i = 0; i < loc.length && i < 6; i++) {
        var d = loc[i];
        h += '<button type="button" class="v420DealCard" data-v420-act="dealOpen" data-id="' + esc(d.id) + '" style="flex:0 0 150px"><span class="v420DealPhoto">' + (d.photos && d.photos[0] ? '<img src="' + esc(d.photos[0]) + '" alt="">' : '<em>' + esc(String(d.shopName).charAt(0)) + '</em>') + '</span><em class="v420DealDisc">-' + esc(String(d.discountPct)) + '%</em><span class="v420DealBody"><b class="v420DealName">' + esc(d.shopName) + '</b><span class="v420DealPrice"><s>' + esc(comma(d.origPrice)) + '</s>' + esc(comma(d.salePrice)) + ' ' + esc(d.currency) + '</span></span></button>';
      }
      h += '</div>';
      var head = el('v392HomeHead');
      if (head && head.parentNode === home) home.insertBefore((function () { var w = document.createElement('div'); w.innerHTML = h; return w.firstChild; })(), head.nextSibling);
      else home.insertBefore((function () { var w = document.createElement('div'); w.innerHTML = h; return w.firstChild; })(), home.firstChild);
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     업체 홍보 게시판 단순화
     ===================================================================== */
  var PR420 = { q: '', photos: [], contactType: 'instagram', contactVal: '', busy: false };
  var CONTACT_TYPES = [['instagram', '인스타'], ['kakao', '카톡'], ['wechat', '위챗'], ['whatsapp', 'WhatsApp']];
  var BIG_PARTNERS = [
    { name: 'Klook', label: '클룩', desc: '투어 · 입장권 · eSIM 제휴', ph: 'K' },
    { name: 'eSIM', label: 'eSIM', desc: '여행 데이터 요금제 제휴', ph: 'e' },
    { name: 'Agoda', label: '아고다', desc: '호텔 최저가 제휴', ph: 'A' }
  ];
  function promoPostsArr() {
    try { var j = J381(); if (j && j.promo && typeof j.promo.list === 'function') { var l = j.promo.list(); return (Object.prototype.toString.call(l) === '[object Array]') ? l : []; } } catch (e0) { }
    return [];
  }
  function promoCardHtml420(it, big, idx) {
    var ph = (it && it.photos && it.photos[0]) || '';
    var nm = big ? big.label : String((it && it.name) || '업체');
    var meta = big ? big.desc : (String((it && it.region) || '') + (it && it.desc ? (' · ' + String(it.desc).slice(0, 22)) : ''));
    var act = big ? 'data-v420-act="bigPartner" data-name="' + esc(big.name) + '"' : 'data-v381-act="promoOpen" data-id="' + esc(it && it.id) + '"';
    var h = '<button type="button" class="v420PrCard' + (big ? ' v420PrBig' : '') + '" data-v420-prcard="' + (big ? 'big' : 'shop') + '" ' + act + '>';
    h += '<span class="v420PrPhoto">' + (ph ? '<img src="' + esc(ph) + '" alt="" loading="lazy">' : '<em>' + esc(big ? big.ph : String(nm).charAt(0)) + '</em>') + (big ? '<span class="v420PrBigTag">공식 제휴</span>' : '') + '</span>';
    h += '<span class="v420PrBody"><b class="v420PrName">' + esc(nm) + '</b><span class="v420PrMeta">' + esc(meta) + '</span></span></button>';
    return h;
  }
  function promoPanelHtml420() {
    var items = promoPostsArr();
    var q = String(PR420.q || '').trim().toLowerCase();
    if (q) { var f = []; for (var qi = 0; qi < items.length; qi++) { var it = items[qi] || {}; var hay = (String(it.name || '') + ' ' + String(it.region || '') + ' ' + String(it.desc || '')).toLowerCase(); if (hay.indexOf(q) >= 0) f.push(it); } items = f; }
    var h = '<div class="v420PrHead"><button type="button" class="v420PrBack" id="v420PrBack" data-v420-act="promoBack">← 돌아가기</button><h4>업체 홍보 게시판</h4>' +
      '<input type="search" class="v420PrSearch" id="v420PrSearch" value="' + esc(PR420.q || '') + '" placeholder="검색" aria-label="검색">' +
      '<button type="button" class="v420PrWrite" id="v420PrWrite" data-v420-act="promoWrite">글쓰기</button></div>' +
      '<p class="v420PrMail" id="v420PrMail">공식 제휴 문의: junbeesupport@gmail.com</p>';
    h += '<div class="v420PrGrid" id="v420PrGrid">';
    var bigI = 0, shopI = 0, col = 0, count = 0;
    /* 2열 사진 카드 + 대형 제휴사 지그재그 교차 배치 */
    while (shopI < items.length || (bigI < BIG_PARTNERS.length && (shopI >= items.length || col >= 2))) {
      if (bigI < BIG_PARTNERS.length && (shopI >= items.length || shopI === 0 || col >= 2)) {
        h += promoCardHtml420(null, BIG_PARTNERS[bigI++], col); col++;
      }
      if (shopI < items.length && col < 2) { h += promoCardHtml420(items[shopI++], null, col); col++; }
      if (col >= 2) col = 0;
      count++;
      if (count > 60) break;
    }
    if (!items.length) h += '<div class="v420PrEmpty" id="v420PrEmpty">아직 등록된 업체 홍보 글이 없어요</div>';
    h += '</div>';
    return h;
  }
  function applyPromoPanel() {
    try {
      var p = el('v381PromoPanel'); if (!p || p.hidden) return false;
      if (!p.classList.contains('v420Promo')) p.classList.add('v420Promo');
      if (p.querySelector && p.querySelector('.v420PrHead')) return true;
      p.innerHTML = promoPanelHtml420();
      p.setAttribute('data-v420-pr', '1');
      return true;
    } catch (e) { return false; }
  }
  function openPromo420() {
    try { if (window.jb276 && typeof window.jb276.showPanel === 'function') window.jb276.showPanel('promo'); } catch (e0) { }
    var p = el('v381PromoPanel');
    if (p) { p.hidden = false; p.setAttribute('data-v420-pr', '1'); p.classList.add('v420Promo'); p.innerHTML = promoPanelHtml420(); }
    try { var j = J381(); if (j && j.promo && j.promo.load) { var pr = j.promo.load(true); if (pr && pr.then) pr.then(function () { try { applyPromoPanel(); } catch (e0p) { } }, function () { try { applyPromoPanel(); } catch (e1p) { } }); } } catch (e1) { }
    return true;
  }
  function openPromoWarn420() {
    var w = applyOverlay('v420PromoWarn'); w.hidden = false;
    w.innerHTML = '<div class="v420SheetCard" role="dialog" aria-label="업체 홍보 글쓰기 전 확인"><div class="v420SheetRow"><h3>업체 홍보 글쓰기 전 확인</h3><button type="button" class="v420SheetX" data-v420-act="sheetClose" data-target="v420PromoWarn" aria-label="닫기">✕</button></div>' +
      '<div class="v420PrevBox" id="v420PromoWarnList">· 디지털 명함 필수 연동 — 연락은 앱 안 디지털 명함으로만 받아요<br>· 외부 연락처(전화번호 · 카톡/라인 ID · 링크)를 적으면 제휴 자격이 박탈될 수 있어요<br>· 업체당 홍보 글 1개 · 같은 글 반복 금지<br>· 월간 평점 3.5 이하 게시 제한 · 4.5 이상 제휴 연장</div>' +
      '<button type="button" class="v420Btn" id="v420PromoWarnOk" data-v420-act="promoWarnOk">동의하고 글쓰기</button>' +
      '<button type="button" class="v420Btn ghost" data-v420-act="sheetClose" data-target="v420PromoWarn">취소</button></div>';
    return true;
  }
  function contactFieldsHtml420() {
    var h = '<div class="v420Fld" id="v420PrivSec"><b style="font-size:12.5px;font-weight:900">선택 사항 (운영자 전용)</b>' +
      '<span style="font-size:11px;font-weight:700;color:#6B7280">예약 시 예약 요청 문자가 날아가요</span>' +
      '<div class="v420Chips" id="v420PrivType">';
    for (var i = 0; i < CONTACT_TYPES.length; i++) {
      var ct = CONTACT_TYPES[i];
      h += '<button type="button" data-v420-act="privType" data-k="' + ct[0] + '"' + (PR420.contactType === ct[0] ? ' class="on"' : '') + '>' + ct[1] + '</button>';
    }
    h += '</div><input type="text" id="v420PrivVal" maxlength="100" autocomplete="off" value="' + esc(PR420.contactVal || '') + '" placeholder="' + esc(privPlaceholder()) + '"></div>';
    return h;
  }
  function privPlaceholder() {
    var k = PR420.contactType;
    if (k === 'instagram') return '인스타 아이디';
    if (k === 'kakao') return '카톡 오픈채팅 주소·ID';
    if (k === 'wechat') return '위챗 ID';
    return 'WhatsApp 번호';
  }
  function openPromoForm420() {
    var w = el('v420PromoWarn'); if (w) w.hidden = true;
    PR420.photos = [];
    var f = applyOverlay('v420PromoForm'); f.hidden = false;
    f.innerHTML = '<div class="v420SheetCard" role="dialog" aria-label="업체 홍보 글쓰기"><div class="v420SheetRow"><h3>업체 홍보 글쓰기</h3><button type="button" class="v420SheetX" data-v420-act="sheetClose" data-target="v420PromoForm" aria-label="닫기">✕</button></div>' +
      '<div class="v420Fld" id="v420PrPhotosWrap"><span>사진</span><div id="v420PrPhotos">' + promoPhotosHtml420() + '</div><input type="file" id="v420PrPhotoInput" accept="image/*" multiple hidden></div>' +
      '<label class="v420Fld"><span>가게 이름</span><input type="text" id="v420PrName" maxlength="60" placeholder="예: 오션 스파"></label>' +
      '<label class="v420Fld"><span>지역</span><input type="text" id="v420PrCity" maxlength="60" placeholder="예: 방콕"></label>' +
      '<label class="v420Fld"><span>한 줄 소개</span><textarea id="v420PrBody" maxlength="500" rows="3" style="min-height:76px;padding:9px 11px;border-radius:12px;border:1.5px solid rgba(128,128,128,.32);font-family:inherit;font-size:13px;font-weight:700"></textarea></label>' +
      contactFieldsHtml420() +
      '<div class="v420SheetCard" id="v420PrErr" style="display:none;padding:8px 10px;border:1.5px solid #FCA5A5;background:#FFF1F1;color:#B91C1C;font-size:12px;font-weight:800"></div>' +
      '<button type="button" class="v420Btn" id="v420PrSubmit" data-v420-act="promoSubmit">등록</button>' +
      '<button type="button" class="v420Btn ghost" data-v420-act="sheetClose" data-target="v420PromoForm">취소</button></div>';
    return true;
  }
  function promoPhotosHtml420() {
    var h = '';
    for (var i = 0; i < PR420.photos.length; i++) h += '<span style="display:inline-flex;width:58px;height:58px;margin:0 4px 4px 0;border-radius:10px;overflow:hidden"><img src="' + esc(PR420.photos[i]) + '" alt="홍보 사진" style="width:100%;height:100%;object-fit:cover"></span>';
    if (PR420.photos.length < 3) h += '<label style="display:inline-flex;align-items:center;justify-content:center;width:58px;height:58px;border-radius:10px;border:1.5px dashed #9CA3AF;font-size:11px;font-weight:900;cursor:pointer">+ 사진<input type="file" id="v420PrPhotoInput2" accept="image/*" multiple hidden></label>';
    return h;
  }
  function promoReadContact() {
    var out = {}; var v = String(PR420.contactVal || '').replace(/[\u0000-\u001F\u007F]/g, '').trim().slice(0, 100);
    if (v) out[PR420.contactType] = v;
    return out;
  }
  function promoSubmit420() {
    var er = el('v420PrErr');
    var name = String((el('v420PrName') || {}).value || '').replace(/\s+/g, ' ').trim();
    var region = String((el('v420PrCity') || {}).value || '').replace(/\s+/g, ' ').trim();
    var desc = String((el('v420PrBody') || {}).value || '').trim();
    var valEl = el('v420PrivVal'); if (valEl) PR420.contactVal = String(valEl.value || '').trim();
    if (!name) { if (er) { er.style.display = 'block'; er.textContent = '가게 이름을 입력해 주세요'; } return false; }
    if (!desc) { if (er) { er.style.display = 'block'; er.textContent = '한 줄 소개를 입력해 주세요'; } return false; }
    var payload = { name: name.slice(0, 60), region: region.slice(0, 60), desc: desc.slice(0, 500), price: 0, priceText: '', category: 'etc', categoryLabel: '', photos: PR420.photos.slice(0, 3) };
    var j = J381();
    if (j && j.promo && typeof j.promo.validate === 'function') {
      var v = j.promo.validate(payload, promoPostsArr());
      if (v && v.ok === false) { if (er) { er.style.display = 'block'; er.textContent = v.error || '입력 내용을 다시 확인해 주세요'; } return false; }
    }
    var priv = promoReadContact();
    var hasPriv = false; for (var k in priv) if (Object.prototype.hasOwnProperty.call(priv, k) && priv[k]) hasPriv = true;
    if (hasPriv) payload.privateContact = priv;
    if (PR420.busy) return false;
    var done = function (okPost) {
      PR420.busy = false;
      try { if (okPost && okPost.id && hasPriv && window.jb384Promo && jb384Promo.savePrivate) jb384Promo.savePrivate(okPost.id, priv); } catch (e0) { }
      var f = el('v420PromoForm'); if (f) f.hidden = true;
      PR420.contactVal = ''; PR420.photos = [];
      try { if (j && j.promo && j.promo.load) j.promo.load(true); } catch (e1) { }
      var p = el('v381PromoPanel'); if (p) p.setAttribute('data-v420-pr', '0');
      applyPromoPanel();
      toast('업체 홍보 글을 올렸어요');
    };
    if (j && j.api && typeof j.api.isLive === 'function' && j.api.isLive() && typeof j.api.promoPostCreate === 'function') {
      PR420.busy = true;
      j.api.promoPostCreate(payload).then(function (r) { if (r && r.ok) done(r.post || r); else { PR420.busy = false; if (er) { er.style.display = 'block'; er.textContent = (r && (r.message || r.error)) || '홍보 글을 올리지 못했어요'; } } }, function () { PR420.busy = false; if (j.promo && typeof j.promo.add === 'function') { var lr = j.promo.add(payload); if (lr && lr.ok) done(lr.post); } });
      return true;
    }
    if (j && j.promo && typeof j.promo.add === 'function') { var lr2 = j.promo.add(payload); if (lr2 && lr2.ok) { done(lr2.post); return true; } if (er) { er.style.display = 'block'; er.textContent = (lr2 && lr2.error) || '홍보 글을 올리지 못했어요'; } return false; }
    if (er) { er.style.display = 'block'; er.textContent = 'BeeChat 로그인 후 홍보 글을 쓸 수 있어요'; }
    return false;
  }

  /* =====================================================================
     ③ 4대 카테고리별 오너 플랫폼
     ===================================================================== */
  function catAllStore() { var o = jGet(LS_CAT, {}); return (o && typeof o === 'object') ? o : {}; }
  function catGet(shopId) {
    var all = catAllStore(); var r = all[String(shopId || '')];
    if (r && typeof r === 'object') return { cat: String(r.cat || ''), fields: (r.fields && typeof r.fields === 'object') ? r.fields : {} };
    return { cat: '', fields: {} };
  }
  function catSet(shopId, cat) {
    var all = catAllStore(); var sid = String(shopId || ''); if (!sid) return null;
    var cur = catGet(sid); var ok = false;
    for (var i = 0; i < CATS4.length; i++) if (CATS4[i].k === cat) ok = true;
    if (!ok) return null;
    all[sid] = { cat: String(cat), fields: cur.fields || {} }; jSet(LS_CAT, all);
    try { if (OState() && OState().form) { OState().form.v420Cat = String(cat); } } catch (e0) { }
    return all[sid];
  }
  function catSetField(shopId, k, v) { var all = catAllStore(); var sid = String(shopId || ''); if (!sid) return false; var cur = catGet(sid); if (!cur.cat) return false; cur.fields[String(k)] = String(v == null ? '' : v).slice(0, 120); all[sid] = cur; jSet(LS_CAT, all); return true; }
  function catDef(k) { for (var i = 0; i < CATS4.length; i++) if (CATS4[i].k === k) return CATS4[i]; return null; }
  function catLabel(k) { var d = catDef(k); return d ? d.lab : ''; }
  function posShopId420() {
    /* v438 P0: 모든 모듈과 같은 단일 현재 가게(shopId) 우선 — 저장/재조회 후 카테고리 저장소가 섞이지 않는다 */
    try { if (typeof window.jb438CurrentShopId === 'function') { var cid = String(window.jb438CurrentShopId() || ''); if (cid) return cid; } } catch (eH) { }
    try {
      var w = window.jb389OwnerWin && jb389OwnerWin.state ? jb389OwnerWin.state() : null; var sid = w && w.shop && w.shop.shopId ? String(w.shop.shopId) : '';
      if (sid) return sid;
    } catch (e0) { }
    try { var u = window.jb417Ux && jb417Ux.pos && jb417Ux.pos.catCur ? true : false; } catch (e1) { }
    var O = OState(); if (O) { if (O.shop && O.shop.shopId) return String(O.shop.shopId); if (O.shops && O.shops[0]) return String(O.shops[0].shopId || O.shops[0]._draftId || ''); if (O.form) return String(O.form.shopId || O.form._draftId || 'myshop'); }
    return 'myshop';
  }
  function catBarHtml420(shopId) {
    var cur = catGet(shopId);
    var h = '<div class="v420CatBar" id="v420CatBar" role="tablist" aria-label="가게 카테고리 (4대 업종)">';
    for (var i = 0; i < CATS4.length; i++) h += '<button type="button" class="v420CatBtn' + (cur.cat === CATS4[i].k ? ' on' : '') + '" data-v420-act="catPick" data-k="' + CATS4[i].k + '" role="tab" aria-selected="' + (cur.cat === CATS4[i].k ? 'true' : 'false') + '">' + esc(CATS4[i].lab) + '</button>';
    h += '</div>';
    var d = catDef(cur.cat);
    if (d) {
      h += '<div class="v420CatFields" id="v420CatFields" data-cat="' + esc(d.k) + '"><b>' + esc(d.lab) + ' 맞춤 설정</b>';
      for (var k = 0; k < d.fields.length; k++) {
        var fk = d.fields[k][0], fl = d.fields[k][1];
        var val = cur.fields[fk] != null ? cur.fields[fk] : '';
        h += '<div class="v420CatRow"><label>' + esc(fl) + '</label><input type="text" data-v420-catfield="' + esc(fk) + '" value="' + esc(val) + '" maxlength="60" aria-label="' + esc(fl) + '"></div>';
      }
      if (d.k === 'food') {
        h += '<div class="v420CatSt" id="v420FoodStatus">ESC/POS 80mm 이미지 출력 규격 어댑터 준비됨 · 다중 테이블 태블릿 연동 준비 상태</div>' +
          '<button type="button" class="v420Btn" id="v420PrinterTest" data-v420-act="printerStub" style="min-height:36px;font-size:12px">프린터 연결 테스트 (stub)</button>';
      }
      h += '</div>';
    } else h += '<div class="v420CatFields" id="v420CatFields" data-cat=""><b>4대 카테고리</b><span class="v420CatSt">업종을 고르면 맞춤 입력칸과 가이드가 열려요 (투어·액티비티 / 마사지 / 호텔 중소형 / 식당)</span></div>';
    return h;
  }
  function injectCatIntoPos() {
    try {
      if (!el('v419PosCats')) return;
      var curCat = ''; try { curCat = jb417Ux && jb417Ux.pos && jb417Ux.pos.catCur ? jb417Ux.pos.catCur() : ''; } catch (e0) { }
      if (curCat !== '__menu') { var old0 = el('v420CatWrap'); if (old0 && old0.parentNode) old0.parentNode.removeChild(old0); return; }
      if (el('v420CatWrap')) return;
      var anchor = el('v419MngHead'); if (!anchor || !anchor.parentNode) return;
      var w = document.createElement('div'); w.id = 'v420CatWrap';
      w.innerHTML = catBarHtml420(posShopId420());
      anchor.parentNode.insertBefore(w, anchor);
    } catch (e) { }
  }
  function injectCatIntoOwnerSettings() {
    try {
      var fld = el('v394PromoFld'); if (!fld || !fld.parentNode) return;
      if (el('v420OwnerCatBox')) return;
      var box = document.createElement('div'); box.id = 'v420OwnerCatBox'; box.style.marginTop = '8px';
      box.innerHTML = '<div style="font-size:12.5px;font-weight:900;margin:0 0 4px">가게 카테고리 (4대 업종)</div>' + catBarHtml420(posShopId420());
      if (fld.nextSibling && fld.nextSibling.parentNode === fld.parentNode) fld.parentNode.insertBefore(box, fld.nextSibling); else fld.parentNode.appendChild(box);
    } catch (e) { }
  }
  /* ESC/POS 80mm 이미지 출력 규격 어댑터 stub */
  try {
    window.jb420PrinterAdapter = {
      provider: 'escpos80-stub', standard: 'ESC/POS', widthMm: 80, dotsPerLine: 576, raster: true, encoding: 'image-raster (다국어 깨짐 방지)',
      status: function () { return { ok: false, ready: false, state: 'stub', standard: 'ESC/POS', widthMm: 80, dotsPerLine: 576 }; },
      connect: function () { return Promise.resolve({ ok: false, state: 'stub', error: 'not_configured', standard: 'ESC/POS', widthMm: 80, dotsPerLine: 576 }); },
      printImage: function (data) { return Promise.resolve({ ok: false, state: 'stub', error: 'not_configured', raster: true, input: typeof data === 'string' ? data.slice(0, 24) : '' }); },
      printReceipt: function (tx) { return Promise.resolve({ ok: false, state: 'stub', error: 'not_configured', tx: tx || null }); }
    };
    window.jb420TabletSync = {
      status: function (n) { return { state: 'ready_stub', wifi: 'same-lan', protocol: 'jb420-tablet-v1', tables: Number(n) || 0, hint: '같은 와이파이에서 테이블 번호만 고르면 카운터 POS 와 실시간 동기화 준비 완료' }; },
      setTables: function (n) { var v = Math.max(0, Math.min(99, Math.round(Number(n) || 0))); try { localStorage.setItem('jb420_tables_v1', String(v)); } catch (e) { } return v; },
      join: function (n) { return Promise.resolve({ ok: false, state: 'stub', table: Number(n) || 0 }); }
    };
  } catch (eP) { }

  /* =====================================================================
     ④ 142번 — 오너 모드 ON/OFF 토글을 상단 내 프로필 사진 자리에
     ===================================================================== */
  function applyOwnerHeader() {
    try {
      var line = el('v366ProfileLine'); if (!line) return;
      var on = ownerModeOn(); var acct = isOwnerAccount();
      var btn = el('v420OwnerToggleBtn');
      var av = qs('.ch3-av', line);
      if (acct && on) {
        if (av) av.style.display = 'none';
        if (!btn) {
          btn = document.createElement('button'); btn.type = 'button'; btn.id = 'v420OwnerToggleBtn'; btn.className = 'v420OwnerToggleBtn';
          btn.setAttribute('data-v420-act', 'ownerToggle'); btn.setAttribute('aria-label', '오너 모드 끄기');
          btn.style.cssText = 'flex:none;min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFE08A,#F5B301);color:#2B1D00;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer';
          if (av && av.parentNode === line) line.insertBefore(btn, av); else line.insertBefore(btn, line.firstChild);
        }
        btn.textContent = '오너 모드 ON';
        btn.setAttribute('data-v420-owner-state', 'on');
      } else {
        if (btn && btn.parentNode) btn.parentNode.removeChild(btn);
        if (av) av.style.display = '';
        if (acct && !line.getAttribute('data-v420-avtap')) {
          line.setAttribute('data-v420-avtap', '1');
        }
      }
    } catch (e) { }
  }
  function showOwnerSheet() {
    var s = applyOverlay('v420OwnerSheet'); s.hidden = false;
    s.innerHTML = '<div class="v420SheetCard" role="dialog" aria-label="오너 모드 켜기"><div class="v420SheetRow"><h3>제휴 업체 계정</h3><button type="button" class="v420SheetX" data-v420-act="sheetClose" data-target="v420OwnerSheet" aria-label="닫기">✕</button></div>' +
      '<p>오너 모드로 전환하면 예약 현황 · BeeChat [가게] · 간편 POS 를 한 화면에서 열 수 있어요.</p>' +
      '<button type="button" class="v420Btn" id="v420OwnerOnBtn" data-v420-act="ownerTurnOn">오너 모드 켜기</button>' +
      '<button type="button" class="v420Btn ghost" data-v420-act="sheetClose" data-target="v420OwnerSheet">닫기</button></div>';
    return true;
  }
  function turnOwner(on) {
    try {
      if (window.jb410OwnerMode && typeof window.jb410OwnerMode.setOn === 'function') { window.jb410OwnerMode.setOn(!!on); applyOwnerHeader(); return true; }
      if (window.jb410OwnerMode && typeof window.jb410OwnerMode.toggle === 'function') { window.jb410OwnerMode.toggle(); applyOwnerHeader(); return true; }
    } catch (e0) { }
    return false;
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function closeSheetById(id) { var e = el(id); if (e) e.hidden = true; }
  function onDocClick420(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* 커뮤니티 — 꿀단지(HoneyWay) */
      var ih = tg.closest('#v276IcoAutoReserve');
      if (ih) {
        try { ev.preventDefault(); } catch (eI0) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (eI1) { }
        try { ev.stopPropagation(); } catch (eI2) { }
        openHoneyWay();
        return;
      }
      /* 커뮤니티 — 특가 */
      var ic = tg.closest('#v276IcoDeals');
      if (ic) {
        try { ev.preventDefault(); } catch (e0) { }
        try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0b) { }
        try { ev.stopPropagation(); } catch (e0c) { }
        var v310 = el('v310Deals'); if (v310) v310.hidden = true;
        openDeals();
        return;
      }
      /* 142 — 프로필 사진 탭 → [오너 모드 켜기] */
      var pline = tg.closest('#v366ProfileLine');
      if (pline) {
        if (isOwnerAccount() && !ownerModeOn()) {
          var avEl = tg.closest('.ch3-av');
          if (avEl) { try { ev.preventDefault(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); ev.stopPropagation(); } catch (e1) { } showOwnerSheet(); return; }
        }
      }
      var actEl = tg.closest('[data-v420-act]');
      if (!actEl) {
        /* 홍보 패널 복구·특가 패널 복구 등 */
        return;
      }
      var act = String(actEl.getAttribute('data-v420-act') || '');
      switch (act) {
        case 'dealsBack': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { } closeDeals(); try { if (window.jb276 && jb276.panelBack) jb276.panelBack(); } catch (e2b) { } return; }
        case 'slideDot': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { } PANEL.slideIdx = Number(actEl.getAttribute('data-i')) || 0; PANEL.slideAt = Date.now(); paintDealsPanel(); return; }
        case 'dealOpen': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { } openDealDetail(actEl.getAttribute('data-id')); return; }
        case 'sheetClose': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e5) { } closeSheetById(actEl.getAttribute('data-target')); return; }
        case 'applyStart': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e6) { } applyStart(); return; }
        case 'applyWarnOk': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e7) { } applyOpenForm(); return; }
        case 'applyPct': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e8) { } applySyncFromDom(); APPLY.pct = Number(actEl.getAttribute('data-v')) || 10; var pi = el('v420ApPct'); if (pi) pi.value = String(APPLY.pct); applyRefreshPreview(); return; }
        case 'applySubmit': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e9) { } applySubmit(); return; }
        case 'firstClose': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e10) { } firstClose(); return; }
        case 'firstOpenDeals': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e11) { } firstOpenDeals(); return; }
        case 'firstDot': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e12) { } FIRST.idx = Number(actEl.getAttribute('data-i')) || 0; FIRST.at = Date.now(); renderFirstDeal(); return; }
        case 'promoBack': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e13) { } closeDeals(); try { if (window.jb276 && jb276.panelBack) jb276.panelBack(); } catch (e13b) { } var pp = el('v381PromoPanel'); if (pp) pp.hidden = true; return; }
        case 'promoWrite': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e14) { } openPromoWarn420(); return; }
        case 'promoWarnOk': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e15) { } openPromoForm420(); return; }
        case 'privType': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e16) { } var vEl = el('v420PrivVal'); if (vEl) PR420.contactVal = String(vEl.value || ''); PR420.contactType = String(actEl.getAttribute('data-k') || 'instagram'); var wrap = el('v420PrivSec'); if (wrap) { var tmp = document.createElement('div'); tmp.innerHTML = contactFieldsHtml420(); wrap.parentNode.replaceChild(tmp.firstChild, wrap); } return; }
        case 'promoSubmit': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e17) { } promoSubmit420(); return; }
        case 'bigPartner': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e18) { } toast(String(actEl.getAttribute('data-name') || '제휴사') + ' 공식 제휴 · HoneyWay 에서 예약할 수 있어요'); return; }
        case 'catPick': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e19) { } var sid19 = posShopId420(); catSet(sid19, String(actEl.getAttribute('data-k') || '')); repaintCat(); return; }
        case 'printerStub': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e20) { } try { window.jb420PrinterAdapter.connect(); } catch (e20b) { } toast('ESC/POS 80mm 프린터 어댑터 · 준비 상태 (stub)'); return; }
        case 'ownerToggle': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e21) { } turnOwner(!ownerModeOn()); return; }
        case 'ownerTurnOn': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e22) { } closeSheetById('v420OwnerSheet'); turnOwner(true); return; }
        case 'shopFilter': { try { ev.preventDefault(); ev.stopPropagation(); } catch (e23) { } SHOP_FILTER.f = String(actEl.getAttribute('data-f') || 'all'); var chb = el('v420ShopChips'); if (chb) chb.setAttribute('data-sig', ''); applyShopTab420(); return; }
      }
    } catch (e) { }
  }
  function repaintCat() {
    try {
      var w = el('v420CatWrap'); if (w) { w.innerHTML = catBarHtml420(posShopId420()); }
      var o = el('v420OwnerCatBox'); if (o) { o.innerHTML = '<div style="font-size:12.5px;font-weight:900;margin:0 0 4px">가게 카테고리 (4대 업종)</div>' + catBarHtml420(posShopId420()); }
    } catch (e) { }
  }
  function onDocInput420(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      if (tg.id === 'v420ApPct' || tg.id === 'v420ApItem' || tg.id === 'v420ApShop' || tg.id === 'v420ApPeriod') { applySyncFromDom(); applyRefreshPreview(); return; }
      if (tg.id === 'v420PrSearch') { PR420.q = String(tg.value || ''); var p = el('v381PromoPanel'); if (p && !p.hidden) { p.setAttribute('data-v420-pr', '1'); p.innerHTML = promoPanelHtml420(); var si = el('v420PrSearch'); if (si) { si.focus(); try { si.setSelectionRange(si.value.length, si.value.length); } catch (e0) { } } } return; }
      if (tg.id === 'v420PrivVal') { PR420.contactVal = String(tg.value || ''); return; }
      if (tg.getAttribute('data-v420-catfield')) { var k = tg.getAttribute('data-v420-catfield'); var sid = posShopId420(); var cg = catGet(sid); var c0 = cg.cat || ''; if (c0) { for (var i = 0; i < CATS4.length; i++) if (CATS4[i].k === c1(cg)) { /* noop */ } } catSetField(sid, k, tg.value); return; }
    } catch (e) { }
  }
  function c1(cg) { return cg && cg.cat ? cg.cat : ''; }
  function onDocChange420(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      if (tg.id === 'v420PrPhotoInput' || tg.id === 'v420PrPhotoInput2') {
        var files = Array.prototype.slice.call(tg.files || []);
        var slots = Math.max(0, 3 - PR420.photos.length);
        var list = files.slice(0, slots);
        for (var i = 0; i < list.length; i++) (function (file) {
          try {
            var fr = new FileReader();
            fr.onload = function () { var u = String(fr.result || ''); if (u.indexOf('data:image/') === 0 && u.length <= 250000 && PR420.photos.length < 3) { PR420.photos.push(u); var pw = el('v420PrPhotos'); if (pw) pw.innerHTML = promoPhotosHtml420(); } };
            fr.readAsDataURL(file);
          } catch (e0) { }
        })(list[i]);
        try { tg.value = ''; } catch (e1) { }
        return;
      }
      if (tg.id === 'v420ApPct' || tg.id === 'v420ApItem' || tg.id === 'v420ApShop' || tg.id === 'v420ApPeriod') { applySyncFromDom(); applyRefreshPreview(); return; }
      if (tg.getAttribute && tg.getAttribute('data-v420-catfield')) { var k = String(tg.getAttribute('data-v420-catfield')); var cg = catGet(posShopId420()); if (cg.cat) catSetField(posShopId420(), k, tg.value); return; }
      /* 등급별 할인권 설정 */
      if (tg.getAttribute && tg.getAttribute('data-v420-tier')) {
        var tier = String(tg.getAttribute('data-v420-tier')); var sid = posShopId420();
        var t = tiersGet(sid);
        var cb = el('v420TierOn_' + tier); var pc = el('v420TierPct_' + tier);
        var on = cb ? !!cb.checked : t[tier].on; var pct = pc ? num(pc.value) : t[tier].pct;
        if (tier === 'premium' && on && pct < 5) { pct = 5; if (pc) pc.value = '5'; }
        tierSet(sid, tier, on, pct);
        if (tier === 'premium' && on) toast('상위 노출이 제공됩니다');
        try { applyRefreshPreview(); } catch (e2) { }
        return;
      }
    } catch (e) { }
  }

  /* 등급별 할인권 박스 — 오너 설정의 PREMIUM 할인권 칸 아래에 */
  function injectTierBox() {
    try {
      var fld = el('v394PromoFld'); if (!fld || !fld.parentNode) return;
      if (el('v420TierBox')) return;
      var sid = posShopId420(); var t = tiersGet(sid);
      var box = document.createElement('div'); box.className = 'v420TierBox'; box.id = 'v420TierBox';
      var h = '<b>등급별 제휴 할인권 (일반 / PRO / 프리미엄)</b>';
      for (var i = 0; i < TIER_KEYS.length; i++) {
        var k = TIER_KEYS[i];
        h += '<div class="v420TierRow"><label><input type="checkbox" id="v420TierOn_' + k + '" data-v420-tier="' + k + '"' + (t[k].on ? ' checked' : '') + '><span>' + TIER_LAB[k] + ' 할인</span></label>' +
          '<input type="number" id="v420TierPct_' + k + '" data-v420-tier="' + k + '" min="' + (k === 'premium' ? '5' : '1') + '" max="50" step="1" value="' + esc(String(t[k].pct)) + '" aria-label="' + TIER_LAB[k] + ' 할인율"> <span>%</span></div>';
      }
      h += '<div class="v420TierNote">초반 무료 입점 조건 · 수수료 0% · 광고비 0원 — 프리미엄 회원 최소 5% 이상 할인(10~20% 자율) · 프리미엄 할인을 켜면 상위 노출이 제공됩니다 · 노출 순위 프리미엄 &gt; PRO &gt; 일반 · 상위 등급은 하위 할인 가게에서도 사용</div>';
      box.innerHTML = h;
      if (fld.nextSibling && fld.nextSibling.parentNode === fld.parentNode && fld.nextSibling.id !== 'v420OwnerCatBox') fld.parentNode.insertBefore(box, fld.nextSibling); else fld.parentNode.appendChild(box);
    } catch (e) { }
  }

  /* =====================================================================
     고객 공개 메뉴 — showCustomer===false 또는 hidden===true 품목 숨김
     ===================================================================== */
  function filterShopForCustomer(s) {
    try {
      if (!s || Object.prototype.toString.call(s.sections) !== '[object Array]') return s;
      var secs = [], changed = false;
      for (var i = 0; i < s.sections.length; i++) {
        var sec = s.sections[i]; if (!sec) continue;
        var its = sec.items || [], ni = [];
        for (var k = 0; k < its.length; k++) {
          var it = its[k]; if (!it) continue;
          var hid = (it.hidden === true || it.hidden === 'true');
          var noCust = (it.showCustomer === false || it.showCustomer === 'false');
          if (hid || noCust) { changed = true; continue; }
          ni.push(it);
        }
        if (ni.length !== its.length) {
          var ns = {}; for (var a in sec) if (Object.prototype.hasOwnProperty.call(sec, a)) ns[a] = sec[a];
          ns.items = ni; secs.push(ns);
        } else secs.push(sec);
      }
      if (!changed) return s;
      var c = {}; for (var b in s) if (Object.prototype.hasOwnProperty.call(s, b)) c[b] = s[b];
      c.sections = secs; return c;
    } catch (e) { return s; }
  }
  function wrapCustomerMenu() {
    try {
      var B = window.jb386Booking; if (!B || B.__v420wrapped) return false;
      var od = B.detailHtml, oh = B.homeHtml, oc = B.shopCardData;
      if (typeof od === 'function') B.detailHtml = function (s, S, C) { return od.call(B, filterShopForCustomer(s), S, C); };
      if (typeof oh === 'function') B.homeHtml = function (S, C) {
        try { if (S && S.shops && S.shops.length) { var ns = {}; for (var k in S) ns[k] = S[k]; var arr = []; for (var i = 0; i < S.shops.length; i++) arr.push(filterShopForCustomer(S.shops[i])); ns.shops = arr; S = ns; } } catch (eS) { }
        return oh.call(B, S, C);
      };
      B.__v420wrapped = true;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     BeeChat [가게] 탭 — 제목·안내 삭제 + [전체|새 요청|승인|종료] 필터 칩 · 종료 자동 분리
     ===================================================================== */
  var SHOP_FILTER = { f: 'all' };
  var CLOSED_ST = { rejected: 1, canceled: 1, cancelled: 1, expired: 1, completed: 1, done: 1 };
  var PEND_ST = { requested: 1, counter_proposed: 1, cancel_requested: 1 };
  function shopRoomItems() {
    try { var w = window.jb389OwnerWin; if (w && w.chatRooms && w.chatRooms.items) return w.chatRooms.items() || []; } catch (e0) { }
    return [];
  }
  function shopFilterOfStatus(st) {
    st = String(st || '');
    if (CLOSED_ST[st]) return 'closed';
    if (PEND_ST[st]) return 'new';
    if (st === 'approved') return 'approved';
    return 'new';
  }
  function applyShopTab420() {
    try {
      /* v421 ②③④: 상태 칩 5종(전체·새 요청·승인·대기·종료) · 선택 방 최상단 정렬 · 3열 작은 카드형 · 종료 24시간 자동 정리 → v421 이 맡는다 */
      if (window.jb421Ux && window.jb421Ux.shop && typeof window.jb421Ux.shop.apply === 'function') return window.jb421Ux.shop.apply();
    } catch (e421d) { }
    try {
      var tab = el('v406ShopTab'); if (!tab || !tab.parentNode) return;
      var list = el('v406ShopList'); if (!list) return;
      var chips = el('v420ShopChips');
      if (!chips) {
        chips = document.createElement('div'); chips.id = 'v420ShopChips'; chips.className = 'v420ShopChips';
        chips.setAttribute('role', 'tablist'); chips.setAttribute('aria-label', '가게 예약 상태 필터');
        tab.insertBefore(chips, tab.firstChild);
      }
      var items = shopRoomItems(); var byRoom = {}, cnt = { all: 0, 'new': 0, approved: 0, closed: 0 };
      for (var i = 0; i < items.length; i++) {
        var it = items[i] || {}; var rid = String(it.roomId || '');
        var f = shopFilterOfStatus(it.status); byRoom[rid] = f;
        if (f === 'closed') cnt.closed++; else { cnt.all++; if (f === 'new') cnt['new']++; else cnt.approved++; }
      }
      var cur = SHOP_FILTER.f;
      var h = '';
      var defs = [['all', '전체'], ['new', '새 요청'], ['approved', '승인'], ['closed', '종료']];
      for (var d = 0; d < defs.length; d++) h += '<button type="button" class="v420ShopChip' + (cur === defs[d][0] ? ' on' : '') + '" data-v420-act="shopFilter" data-f="' + defs[d][0] + '" role="tab" aria-selected="' + (cur === defs[d][0] ? 'true' : 'false') + '">' + defs[d][1] + ' ' + cnt[defs[d][0]] + '</button>';
      if (chips.getAttribute('data-sig') !== h) { chips.innerHTML = h; chips.setAttribute('data-sig', h); }
      var rows = qsa('.ch3-room', list);
      for (var r = 0; r < rows.length; r++) {
        var row = rows[r]; var rid2 = String(row.getAttribute('data-v393-bkroom') || '');
        var f2 = byRoom[rid2] || 'new';
        var show = (cur === 'closed') ? (f2 === 'closed') : (f2 !== 'closed' && (cur === 'all' || f2 === cur));
        if (show) { if (row.classList.contains('v420Filtered')) row.classList.remove('v420Filtered'); }
        else { if (!row.classList.contains('v420Filtered')) row.classList.add('v420Filtered'); }
      }
    } catch (e) { }
  }

  /* =====================================================================
     주기 동기화
     ===================================================================== */
  var lastFirstTick = 0, lastSlideTick = 0, lastHoneyTick = 0;
  function tick() {
    try { decorateIcons(); } catch (e0) { }
    try { applyOwnerHeader(); } catch (e1) { }
    try { injectCatIntoPos(); } catch (e2) { }
    try { injectCatIntoOwnerSettings(); } catch (e3) { }
    try { injectTierBox(); } catch (e4) { }
    try { applyPromoPanel(); } catch (e5) { }
    try { applyShopTab420(); } catch (e5b) { }
    try { wrapCustomerMenu(); } catch (e5c) { }
    try { var p = el('v381PromoPanel'); if (p && p.hidden && p.getAttribute('data-v420-pr') === '1') p.setAttribute('data-v420-pr', '0'); } catch (e6) { }
    var now = Date.now();
    try {
      var pd = el('v420Deals');
      if (pd && !pd.hidden) { if (now - PANEL.slideAt > 3600) { PANEL.slideAt = now; var n = qsa('#v420DealSlide .v420dSlideImg').length; if (n > 1) slideNext(1); } }
    } catch (e7) { }
    try {
      var fd = el('v420FirstDeal');
      if (fd && !fd.hidden) { if (now - FIRST.at > 3600) { FIRST.at = now; var sn = qsa('#v420FirstDeal .v420FirstSlide[data-v420-first-slide]').length; if (sn > 1) firstNext(1); } }
    } catch (e8) { }
    try { if (now - lastHoneyTick > 4000) { lastHoneyTick = now; syncHoneyDeals(); } } catch (e9) { }
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function init() {
    try { injectCss(); } catch (e0) { }
    try { window.addEventListener('click', onDocClick420, true); } catch (e1w) { }
    try { document.addEventListener('input', onDocInput420, true); } catch (e2) { }
    try { document.addEventListener('change', onDocChange420, true); } catch (e3) { }
    try { tick(); } catch (e4) { }
    try { wrapCustomerMenu(); } catch (e4b) { }
    try { setInterval(tick, 600); } catch (e5) { }
    try { setTimeout(function () { try { tick(); } catch (e6) { } }, 400); } catch (e7) { }
    try { setTimeout(function () { try { sweepExpired(); if (ownerModeOn()) return; /* 오너 포스 화면에서는 첫 화면 특가를 자동으로 띄우지 않는다 */ if (firstSlides().items.length || detectMode().mode === 'home') { firstShow(false); } } catch (e8) { } }, 5200); } catch (e9) { }
  }

  window.jb420Ux = {
    version: VERSION, PALETTE: PALETTE.slice(), CATS4: CATS4, TIER_KEYS: TIER_KEYS, TIER_LAB: TIER_LAB, LS: { DEALS: LS_DEALS, TIERS: LS_TIERS, CAT: LS_CAT, CITY: LS_CITY, FIRST: LS_FIRST },
    toast: toast, openHoneyWay: openHoneyWay, decorateIcons: decorateIcons,
    deals: {
      list: dealList, save: dealSave, add: addDeal, approve: approveDeal, expireSweep: sweepExpired,
      approved: approvedDeals, rank: rankDeals, numDeal: numDeal, flightDeals: flightDeals,
      open: openDeals, close: closeDeals, paint: paintDealsPanel, slideNext: slideNext, detail: openDealDetail,
      remove: function (id) { var a = dealList(), o = []; for (var i = 0; i < a.length; i++) if (a[i] && String(a[i].id) !== String(id)) o.push(a[i]); dealSave(o); refreshDealsUi(); return true; }
    },
    apply: {
      state: function () { return { step: APPLY.step, shopId: APPLY.shopId, pct: APPLY.pct, period: APPLY.period, itemId: APPLY.itemId }; },
      start: applyStart, warnOk: applyOpenForm, setPct: function (n) { APPLY.pct = Math.max(0, Math.min(90, Math.round(num(n)))); var pi = el('v420ApPct'); if (pi) pi.value = String(APPLY.pct); applyRefreshPreview(); return APPLY.pct; },
      setPeriod: function (n) { APPLY.period = Number(n) || 7; var pe = el('v420ApPeriod'); if (pe) pe.value = String(APPLY.period); applyRefreshPreview(); return APPLY.period; },
      previewHtml: applyPreviewHtml, submit: applySubmit,
      items: function () { return applyItems(applyShop()); }
    },
    tiers: {
      get: tiersGet, set: tiersSet, setOne: tierSet, ofShop: tierOfShop, canUse: canUseCoupon, coupon: couponFor, previewHtml: couponPreviewHtml
    },
    first: {
      state: function () { var sl = firstSlides(); return { open: !!(el('v420FirstDeal') && !el('v420FirstDeal').hidden), mode: sl.mode, city: sl.city, tag: sl.tag, idx: FIRST.idx, items: sl.items }; },
      show: function () { return firstShow(true); }, close: firstClose, next: firstNext, paint: renderFirstDeal, slides: firstSlides, openDeals: firstOpenDeals
    },
    mode: detectMode,
    setCity: function (c) { var v = String(c || '').trim(); if (v) { lsSet(LS_CITY, v); } else { try { localStorage.removeItem(LS_CITY); } catch (e) { } } refreshDealsUi(); return detectMode(); },
    promo: {
      open: openPromo420, paint: applyPromoPanel, html: promoPanelHtml420,
      warn: openPromoWarn420, form: openPromoForm420, submit: promoSubmit420,
      contact: function () { return promoReadContact(); }, setContact: function (t, v) { PR420.contactType = String(t || 'instagram'); PR420.contactVal = String(v || ''); return PR420; },
      photoAdd: function (u) { if (u && PR420.photos.length < 3) PR420.photos.push(String(u)); return PR420.photos.length; },
      state: function () { return PR420; }
    },
    cat: {
      get: catGet, set: catSet, setField: catSetField, label: catLabel, html: catBarHtml420,
      shopId: posShopId420, repaint: repaintCat
    },
    ownerHeader: applyOwnerHeader, ownerSheet: showOwnerSheet, turnOwner: turnOwner,
    syncHoneyDeals: syncHoneyDeals, tick: tick,
    shop: { filter: function () { return SHOP_FILTER.f; }, setFilter: function (f) { SHOP_FILTER.f = String(f || 'all'); var c = el('v420ShopChips'); if (c) c.setAttribute('data-sig', ''); applyShopTab420(); return SHOP_FILTER.f; }, apply: applyShopTab420, byStatus: shopFilterOfStatus },
    customer: { filterShop: filterShopForCustomer, wrap: wrapCustomerMenu }
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
