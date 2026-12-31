/* =====================================================================
   v372 🎨 #39 앱 내부 아이콘 통일 — A안 다크 미니멀 (꿀벌 골드 #FFC62E + 화이트 #F8FAFC)
   ---------------------------------------------------------------------
   · 매트 다크 슬레이트 둥근 사각형(#1E293B) + 얇은 보더(#334155 / rgba(255,255,255,.08))
     + 플랫 벡터 심볼(inline SVG · 외부 이미지/CDN 0)
   · 범위: 여행 비서 3×3 메인(출국 준비·공항·여행 중·레스토랑·AI 렌즈·입국 패스·대중교통·여행 일기·전체 도구)
           + 비서 하위 폴더 타일(바텀시트 카드 · 전체 도구 · 홈에 꺼낸 아이콘)
           + 커뮤니티 메인 8타일 + 커뮤니티 하위(동행·번개 선택 · 준비 중 카드)
   · index.html 무증가(v347-gems 의 v372Loader 가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  if (typeof window !== 'undefined' && window.jb372Icons) return;

  var W = '#F8FAFC', G = '#FFC62E';
  function S(inner){ return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg">' + inner + '</svg>'; }
  function st(d, w, c){ return '<path d="' + d + '" fill="none" stroke="' + (c || W) + '" stroke-width="' + (w || 3) + '" stroke-linecap="round" stroke-linejoin="round"/>'; }
  function fl(d, c){ return '<path d="' + d + '" fill="' + (c || G) + '"/>'; }
  function ci(cx, cy, r, c, sw){ return '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="' + (c || 'none') + '"' + (sw ? ' stroke="' + (sw === true ? W : sw) + '" stroke-width="3"' : '') + '/>'; }

  /* ---------- 심볼 ---------- */
  var GLYPH = {
    suitcase: S(fl('M10 18h28a5 5 0 0 1 5 5v13a5 5 0 0 1-5 5H10a5 5 0 0 1-5-5V23a5 5 0 0 1 5-5z') + st('M17 18v-4a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v4', 3, W) + st('M18 18v23M30 18v23', 2.4, '#1E293B') + ci(9.5, 36.5, 2.4, '#1E293B') + ci(38.5, 36.5, 2.4, '#1E293B') + '<rect x="24" y="17" width="8" height="5" rx="1.4" fill="#38BDF8"/>'),
    airplane: S(fl('M10 29l10-5 12-13c1.5-1.6 4.2-1.8 5.6-.4 1.4 1.4 1.2 4.1-.4 5.6L24 28l-2 11-3-1 1-9-7-1-3 3-2-1 3-1z') + st('M12 38h18', 3, W)),
    map: S(fl('M7 13l11-4 12 4 11-4v26l-11 4-12-4-11 4z', W) + st('M18 9v26M30 13v26', 2.6, '#94A3B8') + ci(24.5, 21, 4.2, G) + fl('M24.5 27l-2.6-3.4h5.2z', G)),
    plate: S(ci(24, 24, 10) + ci(24, 24, 10, 'none', W) + ci(24, 24, 5.5, 'none', G) + st('M9 10v9M6.5 10v7a2.5 2.5 0 0 0 5 0v-7M9 19v19', 3, W) + fl('M37 10c-2.4 0-4 2.2-4 5.4 0 2.4 1 3.8 2.4 4.4V38h3.2V10z', G)),
    lens: S(st('M12 8H8v6M36 8h4v6M12 40H8v-6M36 40h4v-6', 3, W) + ci(24, 24, 8.5, 'none', W) + ci(24, 24, 4.6, 'none', G) + st('M24 19.4v9.2M19.4 24h9.2', 2.6, G)),
    passport: S('<rect x="8" y="8" width="24" height="33" rx="4" fill="' + G + '"/>' + ci(20, 21, 6.5, 'none', '#1E293B') + st('M13.5 21h13M20 14.5c-3 3.6-3 9.4 0 13M20 14.5c3 3.6 3 9.4 0 13', 2.2, '#1E293B') + '<rect x="22" y="26" width="21" height="14" rx="3" fill="' + W + '"/>' + ci(29.5, 31.5, 2.8, '#1E293B') + fl('M26 38c.4-2 1.8-2.8 3.5-2.8s3.1.8 3.5 2.8z', '#1E293B') + st('M35 30.5h5M35 34h5M35 37h3.5', 2.2, '#1E293B')),
    train: S('<rect x="11" y="7" width="26" height="27" rx="7" fill="' + W + '"/>' + '<rect x="15.5" y="11.5" width="17" height="9" rx="2.4" fill="' + '#1E293B' + '"/>' + ci(17, 26.5, 2.3, G) + ci(31, 26.5, 2.3, G) + ci(17, 26.5, 1, '#1E293B') + ci(31, 26.5, 1, '#1E293B') + st('M15 34l-5 7M33 34l5 7M14 39h20', 3, W)),
    diary: S(st('M24 14v26M24 14c-4-3-10-3-15-2v26c5-1 11-1 15 2 4-3 10-3 15-2V12c-5-1-11-1-15 2z', 3, W) + fl('M34 10h3v10l-1.5-1.8L34 20z', G) + fl('M16 22h4v2h-4zM16 27h4v2h-4zM28 22h4v2h-4z', G) + st('M28 30l6-4 2 2-6 4-3 1z', 2.4, G)),
    toolbox: S(fl('M8 20h32a3 3 0 0 1 3 3v3H5v-3a3 3 0 0 1 3-3z') + '<rect x="6" y="28" width="36" height="13" rx="3" fill="' + W + '"/>' + st('M16 20v-4a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v4', 3, W) + '<rect x="15" y="28" width="4" height="6" rx="1" fill="#1E293B"/><rect x="29" y="28" width="4" height="6" rx="1" fill="#1E293B"/>'),
    weather: S(ci(19, 20, 7.5, G) + st('M19 7v3M19 30v3M6 20h3M29 20h3M9.5 10.5l2 2M26.5 10.5l-2 2', 2.6, G) + fl('M18 37a6 6 0 0 1 .6-12 9 9 0 0 1 17 2.6A5 5 0 0 1 35 37z', W)),
    tutor: S(fl('M24 8L4 17l20 9 16-7.2V31h3V17z') + st('M12 23v8c0 3 5.4 6 12 6s12-3 12-6v-8', 3, W)),
    megaphone: S(fl('M9 20l24-9v26L9 28z') + '<rect x="5" y="19" width="5" height="10" rx="2" fill="' + W + '"/>' + st('M13 30l2 8h5l-2-8', 3, W) + st('M37 19c2 1.4 3 3 3 5s-1 3.6-3 5', 3, G)),
    qa: S(fl('M6 12a5 5 0 0 1 5-5h26a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5H22l-8 7v-7H11a5 5 0 0 1-5-5z', W) + st('M19.5 15.5a4.5 4.5 0 1 1 6.5 4c-1.4.8-2 1.5-2 3M24 26.5v.6', 3, G)),
    meet: S(ci(17, 15, 5.5, W) + ci(32, 15, 5.5, G) + fl('M5 38c.8-7 5.6-11 12-11s11.2 4 12 11z', W) + fl('M26 34c1.6-4.4 4.2-6.6 8-6.6 4.6 0 8 3.4 8.8 10.6H31z', G)),
    best: S(fl('M14 8h20v9a10 10 0 0 1-20 0z') + st('M14 11H8c0 6 2.6 9 6.4 9M34 11h6c0 6-2.6 9-6.4 9', 3, W) + '<rect x="21" y="26" width="6" height="7" fill="' + W + '"/><rect x="14" y="33" width="20" height="6" rx="2" fill="' + W + '"/>'),
    deals: S('<rect x="8" y="18" width="32" height="22" rx="3" fill="' + W + '"/>' + fl('M8 18h32v7H8z') + '<rect x="21" y="18" width="6" height="22" fill="' + G + '"/>' + st('M24 18c-3-7-10-7-10-2 0 2 3 2 10 2zM24 18c3-7 10-7 10-2 0 2-3 2-10 2z', 3, G)),
    calendar: S('<rect x="7" y="11" width="34" height="30" rx="5" fill="' + W + '"/>' + fl('M7 16a5 5 0 0 1 5-5h24a5 5 0 0 1 5 5v4H7z') + st('M15 7v7M33 7v7', 3, G) + '<rect x="14" y="26" width="5" height="5" rx="1" fill="#1E293B"/><rect x="22" y="26" width="5" height="5" rx="1" fill="#1E293B"/><rect x="30" y="26" width="5" height="5" rx="1" fill="#1E293B"/>'),
    book: S(st('M24 13v27M24 13c-4-3-10-3-16-2v27c6-1 12-1 16 2 4-3 10-3 16-2V11c-6-1-12-1-16 2z', 3, W) + fl('M33 9h3v10l-1.5-2L33 19z') + st('M13 20h5M13 26h5M13 32h5M30 20h5M30 26h5', 2.6, G)),
    soon: S(fl('M24 7l4.6 11.4L40 23l-11.4 4.6L24 39l-4.6-11.4L8 23l11.4-4.6z') + ci(37, 11, 2.6, W)),
    checklist: S('<rect x="10" y="7" width="28" height="35" rx="5" fill="' + W + '"/>' + st('M16 17l3 3 5-6M16 28l3 3 5-6', 3, G) + st('M28 18h5M28 29h5', 2.6, '#1E293B')),
    plug: S(fl('M27 5L12 27h10l-3 16 17-23H26z') + st('M9 41h30', 3, W)),
    globe: S(ci(24, 24, 15, 'none', W) + st('M9 24h30M24 9c-6 8-6 22 0 30M24 9c6 8 6 22 0 30', 2.6, G)),
    visa: S(ci(21, 24, 13, 'none', W) + st('M8 24h26M21 11c-5 7-5 19 0 26M21 11c5 7 5 19 0 26', 2.4, G) + fl('M30 16l13 6-13 6 3-6z')),
    vault: S(fl('M10 22h28a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H10a3 3 0 0 1-3-3V25a3 3 0 0 1 3-3z') + st('M15 22v-6a9 9 0 0 1 18 0v6', 3.4, W) + ci(24, 31, 3.4, '#1E293B') + st('M24 34v4', 2.6, '#1E293B')),
    customs: S(st('M24 6l16 6v12c0 10-6.6 16.4-16 19-9.4-2.6-16-9-16-19V12z', 3, W) + fl('M24 15l3 6 6.6 1-4.8 4.6 1.2 6.6L24 30l-6 3.2 1.2-6.6L14.4 22l6.6-1z')),
    hotel: S('<rect x="8" y="10" width="20" height="30" rx="3" fill="' + W + '"/><rect x="28" y="22" width="12" height="18" rx="3" fill="' + G + '"/>' + st('M13 16h3M20 16h3M13 23h3M20 23h3M13 30h3M20 30h3', 2.8, '#1E293B') + st('M33 28h2M33 33h2', 2.8, '#1E293B')),
    receipt: S('<path d="M11 7h26v35l-4.4-3-4.3 3-4.3-3-4.4 3-4.3-3L11 42z" fill="' + W + '"/>' + st('M16 15h16M16 22h16M16 29h10', 2.8, '#1E293B') + fl('M29 28h4v4h-4z')),
    taxi: S(fl('M8 24l3.6-8.4A4 4 0 0 1 15.2 13h17.6a4 4 0 0 1 3.6 2.6L40 24v13H8z') + fl('M17 14h14l2 5H15z', W) + ci(13.5, 37, 3.6, W) + ci(34.5, 37, 3.6, W) + ci(13.5, 37, 1.4, '#1E293B') + ci(34.5, 37, 1.4, '#1E293B')),
    transfer: S(st('M9 19h28l-7-7M39 29H11l7 7', 3.4, W) + ci(24, 24, 2, G)),
    atm: S('<rect x="8" y="8" width="32" height="26" rx="4" fill="' + W + '"/>' + '<rect x="13" y="13" width="12" height="9" rx="1.6" fill="#1E293B"/>' + st('M30 14v7M30 18h3', 2.8, G) + '<rect x="16" y="26" width="22" height="14" rx="3" fill="' + G + '" transform="rotate(-8 16 26)"/>'),
    lounge: S('<rect x="10" y="20" width="28" height="12" rx="5" fill="' + W + '"/><rect x="7" y="28" width="34" height="8" rx="3" fill="' + W + '"/>' + st('M11 36v5M37 36v5', 3, G)),
    flightdeal: S(fl('M10 24l8-4 10-11c1.4-1.5 3.5-1.6 4.7-.4 1.2 1.2 1.1 3.3-.4 4.7L22 23l-1.6 9-2.4-.8.8-7.4-5.6-.8-2.4 2.4-1.6-.8 2.4-.8z', W) + ci(34, 34, 8, G) + st('M34 30v8M30.6 32.4l3.4 2 3.4-2', 2.4, '#1E293B')),
    smoke: S('<rect x="7" y="26" width="24" height="6" rx="2" fill="' + W + '"/><rect x="29" y="26" width="5" height="6" rx="1.4" fill="' + G + '"/>' + st('M22 21c-2-3 2-4 0-7M29 21c2-3-2-4 0-7', 2.6, 'rgba(248,250,252,.7)')),
    fx: S(ci(17, 28, 10, G) + st('M17 23v10M13.6 26h6.8', 2.6, '#1E293B') + ci(32, 20, 9, 'none', W) + st('M28 15.6l8 8.8M36 15.6l-8 8.8', 2.6, W)),
    hospital: S('<rect x="7" y="9" width="34" height="32" rx="5" fill="' + W + '"/>' + fl('M21 15h6v7h7v6h-7v7h-6v-7h-7v-6h7z')),
    target: S(ci(24, 24, 14, 'none', W) + ci(24, 24, 8, 'none', G) + ci(24, 24, 2.6, G) + st('M24 24l12-12M30 12h6v6', 3, W)),
    parcel: S('<rect x="8" y="15" width="32" height="24" rx="3" fill="' + W + '"/><path d="M8 15l4-6h24l4 6z" fill="' + G + '"/>' + '<rect x="21" y="15" width="6" height="24" fill="' + G + '"/>'),
    route: S(ci(24, 22, 7, G) + fl('M24 34l-6.4-9h12.8z', G) + st('M8 40c4-4 8 2 12-2s8-4 12 0 6 0 8-2', 2.8, W)),
    museum: S(fl('M24 8L6 18h36z') + '<rect x="9" y="21" width="5" height="14" fill="' + W + '"/><rect x="17.5" y="21" width="5" height="14" fill="' + W + '"/><rect x="26" y="21" width="5" height="14" fill="' + W + '"/><rect x="34" y="21" width="5" height="14" fill="' + W + '"/><rect x="6" y="36" width="36" height="4" rx="1.4" fill="' + G + '"/>'),
    translate: S(fl('M6 11a4 4 0 0 1 4-4h18a4 4 0 0 1 4 4v11a4 4 0 0 1-4 4H17l-6 5v-5H10a4 4 0 0 1-4-4z') + fl('M24 23a4 4 0 0 1 4-4h11a4 4 0 0 1 4 4v9a4 4 0 0 1-4 4h-2v5l-6-5h-3a4 4 0 0 1-4-4z', W) + st('M11 16h11M16.5 12v4M13.5 16c1 2.6 3.4 4.6 6 5.4M19.5 16c-1 2.6-3.4 4.6-6 5.4', 2.3, '#1E293B') + st('M30 27h7M31 27l2.5 6 2.5-6', 2.3, '#1E293B')),
    camera: S('<rect x="6" y="14" width="36" height="25" rx="5" fill="' + W + '"/>' + fl('M17 14l2.6-4h8.8l2.6 4z') + ci(24, 26.5, 7, G) + ci(24, 26.5, 3.4, '#1E293B')),
    album: S('<rect x="7" y="10" width="34" height="28" rx="4" fill="' + W + '"/>' + fl('M12 31l8-9 6 7 4-4 6 6z') + ci(32, 17.5, 2.6, G)),
    doc: S('<path d="M12 7h17l8 8v26H12z" fill="' + W + '"/><path d="M29 7l8 8h-8z" fill="' + G + '"/>' + st('M18 23h12M18 29h12M18 35h7', 2.6, '#1E293B')),
    card: S('<rect x="6" y="12" width="36" height="24" rx="4" fill="' + W + '"/>' + fl('M6 16a4 4 0 0 1 4-4h28a4 4 0 0 1 4 4v3H6z') + '<rect x="11" y="26" width="10" height="4" rx="1.4" fill="#1E293B"/>'),
    key: S(ci(16, 24, 8, 'none', G) + st('M24 24h17M35 24v6M41 24v4', 3.4, W)),
    quiz: S('<rect x="9" y="8" width="30" height="34" rx="5" fill="' + W + '"/><rect x="17" y="4" width="14" height="8" rx="3" fill="' + G + '"/>' + st('M19 23a5 5 0 1 1 7.2 4.4c-1.4.8-2.2 1.5-2.2 3M24 34.4v.6', 3, '#1E293B')),
    shirt: S(fl('M17 8l-9 6 4 7 5-3v22h14V18l5 3 4-7-9-6a7 7 0 0 1-14 0z', W) + ci(33, 13, 5, G)),
    umbrella: S(fl('M24 8c-10 0-17 7-18 15h36c-1-8-8-15-18-15z') + st('M24 23v14a4 4 0 0 0 8 0', 3, W)),
    sun: S(ci(24, 24, 9, G) + st('M24 6v4M24 38v4M6 24h4M38 24h4M11.3 11.3l2.8 2.8M33.9 33.9l2.8 2.8M36.7 11.3l-2.8 2.8M14.1 33.9l-2.8 2.8', 3, W)),
    delivery: S('<rect x="6" y="16" width="22" height="18" rx="3" fill="' + W + '"/>' + st('M28 22h7l6 7v5h-13z', 3, W) + ci(14, 37, 3.6, G) + ci(34, 37, 3.6, G)),
    michelin: S(ci(24, 24, 12, 'none', W) + fl('M24 15l2.6 6 6.4.6-4.8 4.2 1.4 6.2L24 28.8 18.4 32l1.4-6.2L15 21.6l6.4-.6z')),
    shop: S(fl('M10 15l2-7h24l2 7z') + '<rect x="9" y="15" width="30" height="25" rx="3" fill="' + W + '"/>' + st('M18 20a6 6 0 0 0 12 0', 3, G)),
    tag: S(fl('M8 22l14-14h16a3 3 0 0 1 3 3v16L27 41a3 3 0 0 1-4.2 0L8 26.2A3 3 0 0 1 8 22z') + ci(33, 15, 3, '#1E293B')),
    pharm: S('<rect x="8" y="18" width="32" height="14" rx="7" fill="' + W + '" transform="rotate(-38 24 24)"/>' + fl('M21 18l6 6-6 6-6-6z') + st('M20 28l8-8', 2.6, '#1E293B')),
    ledger: S('<rect x="9" y="8" width="30" height="34" rx="4" fill="' + W + '"/>' + fl('M9 12a4 4 0 0 1 4-4h3v34h-3a4 4 0 0 1-4-4z') + st('M21 17h12M21 24h12M21 31h7', 2.6, '#1E293B')),
    play: S(ci(24, 24, 16, 'none', W) + fl('M19 15l14 9-14 9z')),
    qr: S('<rect x="9" y="9" width="12" height="12" rx="2" fill="none" stroke="' + W + '" stroke-width="3"/><rect x="27" y="9" width="12" height="12" rx="2" fill="none" stroke="' + W + '" stroke-width="3"/><rect x="9" y="27" width="12" height="12" rx="2" fill="none" stroke="' + W + '" stroke-width="3"/><rect x="13.5" y="13.5" width="3" height="3" fill="' + G + '"/><rect x="31.5" y="13.5" width="3" height="3" fill="' + G + '"/><rect x="13.5" y="31.5" width="3" height="3" fill="' + G + '"/><rect x="26" y="26" width="5" height="5" fill="' + W + '"/><rect x="34" y="26" width="5" height="5" fill="' + G + '"/><rect x="26" y="34" width="5" height="5" fill="' + G + '"/><rect x="34" y="34" width="5" height="5" fill="' + W + '"/>'),
    shield: S(st('M24 6l16 6v12c0 10-6.6 16.4-16 19-9.4-2.6-16-9-16-19V12z', 3, W) + st('M24 18v9M24 32v.6', 3.4, G)),
    sos: S(ci(24, 24, 16, 'none', G) + st('M24 15v10M24 31v.8', 4, W) + st('M17 24h14', 3, W)),
    alert: S(fl('M24 7l18 31H6z') + st('M24 19v9M24 33v.6', 3.6, '#1E293B')),
    chat: S(fl('M6 12a5 5 0 0 1 5-5h26a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5H22l-8 7v-7H11a5 5 0 0 1-5-5z') + ci(16, 19, 2.4, '#1E293B') + ci(24, 19, 2.4, G) + ci(32, 19, 2.4, '#1E293B')),
    gem: S(fl('M14 9h20l8 11-18 21L6 20z') + fl('M6 20h36M14 9l4 11 6-11 6 11 4-11', W)),
    star: S(fl('M24 7l5 11.4L41 20l-8.6 8 2.2 12L24 34.4 13.4 40l2.2-12L7 20l12-1.6z')),
    bus: S('<rect x="9" y="8" width="30" height="28" rx="6" fill="' + W + '"/>' + '<rect x="13.5" y="12.5" width="21" height="9" rx="2.4" fill="#1E293B"/>' + ci(15, 27, 2.4, G) + ci(33, 27, 2.4, G) + ci(15, 27, 1, '#1E293B') + ci(33, 27, 1, '#1E293B') + st('M14 36v6M34 36v6', 3, W)),
    seat: S('<rect x="15" y="7" width="16" height="20" rx="5" fill="' + W + '"/><rect x="11" y="25" width="26" height="14" rx="4" fill="' + G + '"/>' + st('M14 39v3M34 39v3', 3, W)),
    won: S(ci(24, 24, 16, G) + st('M15 18l4 12 5-11 5 11 4-12', 3, '#1E293B')),
    coffee: S(st('M10 15h24v12a10 10 0 0 1-20 0z', 3, W) + st('M34 18h4a4 4 0 0 1 0 8h-4', 3, W) + st('M16 8c1 2-1 3 0 5M24 8c1 2-1 3 0 5', 2.6, G)),
    hotelbed: S('<rect x="6" y="22" width="36" height="14" rx="3" fill="' + W + '"/><rect x="9" y="16" width="12" height="8" rx="3" fill="' + G + '"/>' + st('M6 36v5M42 36v5', 3, W)),
    gen: S(ci(24, 24, 14, 'none', W) + fl('M24 14l3 7 7 .8-5.2 4.6 1.5 6.8L24 29.6 17.7 33.2l1.5-6.8L14 21.8l7-.8z'))
  };

  /* ---------- id → 심볼 ---------- */
  var MAP = {
    /* 여행 비서 홈 3×3 + 날씨 */
    v205RestToggle:'plate', v205RestFolder:'plate', v205PrepToggle:'suitcase', v205PrepFolder:'suitcase',
    v210AirToggle:'airplane', v210AirFolder:'airplane', v356TripToggle:'map', v356TripFolder:'map',
    aiLiveBtn:'lens', hubViewerBtn:'passport', v210TransitBtn:'bus', v265DiaryBtn:'diary', v265DiaryCell:'diary',
    v240AllToolsBtn:'toolbox', v210HubBtn:'weather', v265CallBtn:'tutor',
    /* 커뮤니티 메인 8타일 */
    v276IcoBook:'book', v276IcoBoard:'megaphone', v276IcoQa:'qa', v276IcoMeet:'meet',
    v276IcoBest:'best', v276IcoDeals:'deals', v276IcoFood:'plate', v276IcoAutoReserve:'calendar',
    /* 공항·출국 준비·여행 중 폴더 */
    pack:'checklist', plug:'plug', visa:'visa', vault:'vault', customs:'customs', hotelTop5:'hotel', taxRefund:'receipt',
    immStrict:'customs', taxiHotel:'taxi', transfer:'transfer', lostbag:'suitcase', atm:'atm', lounge:'seat',
    cheapFlight:'flightdeal', smoke:'smoke', v356Deals:'deals', fx:'fx', pharmNum:'hospital', mySpots:'target',
    parcel:'parcel', course:'route', docent:'museum',
    /* 전체 도구 · 레스토랑 · 대중교통 · 여행 일기 */
    live:'lens', cam:'camera', album:'album', webTr:'globe', taxi:'taxi', lastTrain:'train', kick:'bus',
    map:'map', airport:'airplane', prepDocs:'doc', offline:'globe', card:'card', rent:'key', immQA:'quiz',
    wxClothes:'shirt', wxUv:'sun', wxRain:'umbrella', delivery:'delivery', restNearby:'michelin', michelin:'michelin',
    aiShop:'shop', aiPrice:'tag', aiPharm:'pharm', ledger:'ledger', ytStudy:'play', qrSafe:'qr', scamHub:'shield',
    sos:'sos', allergyScan:'alert', cShare:'book', cBoard:'megaphone', cQa:'qa', cMeet:'meet', cBest:'best',
    cDeals:'deals', cFood:'plate', v347Deals:'deals', v347Gems:'gem', aiMenuOrderBtn:'plate', menuOrder:'plate', prepTop:'checklist', v347SheetTopAct:'checklist', 'act:prep':'checklist', 'act:airport':'airplane', 'act:weather':'weather',
    totalOrder:'receipt', receipt:'receipt', ripoff:'shield', ledgerBtn:'ledger', transit:'bus',
    airdrop:'meet', camera:'camera', weather:'weather', diary:'diary', alltools:'toolbox'
  };
  var CAT_FALLBACK = {
    trans:'translate', move:'route', docs:'doc', life:'coffee', shop:'shop', safe:'shield', comm:'chat'
  };
  function glyphFor(id){
    var k = String(id || '');
    if (GLYPH[k]) return k;
    var m = MAP[k];
    if (m && GLYPH[m]) return m;
    /* 접두사·포함 규칙 */
    if (/^wx/.test(k)) return 'weather';
    if (/^ai/.test(k)) return 'lens';
    if (/^c[A-Z]/.test(k)) return 'chat';
    if (/^v36\d/.test(k)) return 'deals';
    if (GLYPH[k.toLowerCase()]) return k.toLowerCase();
    return '';
  }
  function svgFor(id, cat){
    var g = glyphFor(id) || (cat && CAT_FALLBACK[cat]) || 'gen';
    return GLYPH[g] || GLYPH.gen;
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if (document.getElementById('v372IconCss')) return;
      var stl = document.createElement('style'); stl.id = 'v372IconCss';
      stl.textContent =
        /* 매트 다크 슬레이트 둥근 사각형 + 얇은 보더 */
        '#v214IconGrid .v205rficon,#v214IconGrid .v205pficon,#v214IconGrid .v205aficon,#v214IconGrid .v356tripicon,' +
        '#v214IconGrid #aiPhotoGrid.v211circle > button .aigicon,#v214IconGrid #aiPhotoGrid.v211circle .aigicon,' +
        '#v214IconGrid .v240allico,#v214IconGrid .v265ico,#v214IconGrid .v356addico,' +
        '#v276Grid .v276ico{' +
          'border-radius:22px !important;border:1.5px solid #334155 !important;' +
          'background:#1E293B !important;box-shadow:0 8px 18px rgba(2,6,23,.34),inset 0 1px 0 rgba(255,255,255,.06) !important;' +
          'overflow:hidden !important;padding:0 !important;font-size:0 !important;line-height:0 !important}' +
        '#v214IconGrid .v205rficon svg,#v214IconGrid .v205pficon svg,#v214IconGrid .v205aficon svg,#v214IconGrid .v356tripicon svg,' +
        '#v214IconGrid #aiPhotoGrid .aigicon svg,#v214IconGrid .v240allico svg,#v214IconGrid .v265ico svg,#v214IconGrid .v356addico svg,' +
        '#v276Grid .v276ico svg{display:block !important;width:74% !important;height:74% !important;max-width:100%;max-height:100%}' +
        '#v276Grid .v276ico .v366commPrem{font-size:9px !important;line-height:1.35 !important;position:absolute;right:2px;top:2px}' +
        /* v276IcoAutoReserve 안의 기존 SVG 감싸기 */
        '#v276Grid .v276ico.v276icoAuto svg{width:70% !important;height:70% !important}' +
        /* 바텀시트·전체 도구 카드 타일 */
        '.v347qcard .v347qico{font-size:0 !important;line-height:0 !important}' +
        '.v372tile{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:12px;background:#1E293B;border:1.5px solid #334155;box-shadow:0 3px 8px rgba(2,6,23,.28),inset 0 1px 0 rgba(255,255,255,.06);overflow:hidden;box-sizing:border-box;flex:none}' +
        '.v372tile svg{display:block;width:72%;height:72%}' +
        '.v372tile.sm{width:38px;height:38px;border-radius:11px}' +
        '.v347qcard .v372tile{width:34px;height:34px;border-radius:10px}' +
        '.v347qcard .v372tile svg{width:70%;height:70%}' +
        '.v372tile.lg{width:52px;height:52px;border-radius:15px;margin:0 0 8px}' +
        '.v370msec .v372tile{margin:0 auto 8px}' +
        '.v234tile .v234ico{font-size:0 !important;line-height:0 !important}' +
        /* 커뮤니티 준비 중 카드 큰 아이콘 */
        '#v372SoonTile{display:inline-flex;align-items:center;justify-content:center;width:58px;height:58px;border-radius:17px;background:#1E293B;border:1.5px solid #334155;margin:0 auto 8px;overflow:hidden}' +
        '#v372SoonTile svg{display:block;width:72%;height:72%}';
      (document.head || document.documentElement).appendChild(stl);
    }catch(e){}
  }

  function setTile(span, id, cat){
    try{
      if (!span) return false;
      var key = 'v372:' + (glyphFor(id) || (cat && CAT_FALLBACK[cat]) || 'gen') + '|' + String(id || '');
      if (span.getAttribute && span.getAttribute('data-v372-ico') === key && span.querySelector && span.querySelector('svg')) return true;
      var cls = span.className || '';
      var hasTileKid = /v372tile/.test(span.innerHTML || '');
      var svg = svgFor(id, cat);
      if (hasTileKid){ span.innerHTML = '<span class="v372tile">' + svg + '</span>'; }
      else { span.innerHTML = svg; }
      if (span.getAttribute) span.setAttribute('data-v372-ico', key);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 적용 ---------- */
  var GRID = [
    ['v205RestToggle', '.v205rficon'], ['v205PrepToggle', '.v205pficon'], ['v210AirToggle', '.v205aficon'],
    ['v356TripToggle', '.v356tripicon'], ['aiLiveBtn', '.aigicon'], ['hubViewerBtn', '.aigicon'],
    ['v210TransitBtn', '.aigicon'], ['v265DiaryBtn', '.v265ico'], ['v240AllToolsBtn', '.v240allico'],
    ['v210HubBtn', '.v205bico']
  ];
  var COMM = [
    ['v276IcoBook', 'v276IcoBook'], ['v276IcoBoard', 'v276IcoBoard'], ['v276IcoQa', 'v276IcoQa'],
    ['v276IcoMeet', 'v276IcoMeet'], ['v276IcoBest', 'v276IcoBest'], ['v276IcoDeals', 'v276IcoDeals'],
    ['v276IcoFood', 'v276IcoFood'], ['v276IcoAutoReserve', 'v276IcoAutoReserve']
  ];
  function apply(){
    try{
      var i;
      for (i = 0; i < GRID.length; i++){
        var btn = document.getElementById(GRID[i][0]); if (!btn) continue;
        var ic = btn.querySelector(GRID[i][1]); if (!ic) continue;
        setTile(ic, GRID[i][0]);
      }
      for (i = 0; i < COMM.length; i++){
        var c = document.getElementById(COMM[i][0]); if (!c) continue;
        var ic2 = c.querySelector('.v276ico'); if (!ic2) continue;
        var prem = ic2.querySelector('.v366commPrem');
        if (!(ic2.getAttribute && /^v372:/.test(ic2.getAttribute('data-v372-ico') || '') && ic2.querySelector('svg'))){
          ic2.innerHTML = svgFor(COMM[i][1]);
          ic2.setAttribute('data-v372-ico', 'v372:' + (glyphFor(COMM[i][1]) || 'gen') + '|' + COMM[i][1]);
        }
        if (prem && prem.parentNode !== ic2) ic2.appendChild(prem);
      }
      /* 바텀시트 카드 타일 */
      var cards = document.querySelectorAll ? document.querySelectorAll('#v347Sheet .v347qcard[data-v347-item], #v347Sheet #v347SheetTopAct, .v234tile[data-v234-run]') : [];
      for (i = 0; i < cards.length; i++){
        var card = cards[i];
        var id = card.getAttribute('data-v347-item') || card.getAttribute('data-v234-run') || '';
        if (!id && card.id === 'v347SheetTopAct'){ id = card.getAttribute('data-v347-top') || 'v347SheetTopAct'; }
        var qico = card.querySelector('.v347qico, .v234ico'); if (!qico) continue;
        var cat = '';
        try{ if (window.jb347Sheet && window.jb347Sheet.catOf) cat = window.jb347Sheet.catOf(id) || ''; }catch(eC){}
        if (/^v372:/.test(qico.getAttribute('data-v372-ico') || '') && qico.querySelector('.v372tile svg')) continue;
        qico.innerHTML = '<span class="v372tile">' + svgFor(id, cat) + '</span>';
        qico.setAttribute('data-v372-ico', 'v372:' + (glyphFor(id) || CAT_FALLBACK[cat] || 'gen') + '|' + id);
      }
      /* 홈에 꺼낸 아이콘 */
      var adds = document.querySelectorAll ? document.querySelectorAll('#v245FanOutWrap [data-v356-added]') : [];
      for (i = 0; i < adds.length; i++){
        var a = adds[i]; var aid = a.getAttribute('data-v356-added') || '';
        var aico = a.querySelector('.v356addico'); if (!aico) continue;
        if (/^v372:/.test(aico.getAttribute('data-v372-ico') || '') && aico.querySelector('svg')) continue;
        try{ aico.removeAttribute('style'); }catch(eS){}
        aico.innerHTML = svgFor(aid);
        aico.setAttribute('data-v372-ico', 'v372:' + (glyphFor(aid) || 'gen') + '|' + aid);
      }
      /* 커뮤니티 동행·번개 선택 타일 2개 */
      for (var k = 0; k < 2; k++){
        var mid = (k === 0) ? 'v370McMeet' : 'v370McFlash';
        var mb = document.getElementById(mid); if (!mb) continue;
        if (!mb.querySelector('.v372tile')){
          var ts = document.createElement('span'); ts.className = 'v372tile lg'; ts.setAttribute('aria-hidden', 'true');
          ts.innerHTML = (k === 0) ? GLYPH.meet : GLYPH.bolt || GLYPH.plug;
          mb.insertBefore(ts, mb.firstChild);
        }
      }
      /* 커뮤니티 준비 중 카드 */
      var soon = document.getElementById('v276SoonIco');
      if (soon && !soon.getAttribute('data-v372-done')){
        soon.setAttribute('data-v372-done', '1');
        soon.outerHTML = '<span id="v372SoonTile" aria-hidden="true">' + GLYPH.soon + '</span>';
      }
    }catch(e){}
  }

  injectCss();
  var _t = 0;
  function soon(){ if (_t) return; try{ _t = setTimeout(function(){ _t = 0; try{ apply(); }catch(e){} }, 50); }catch(e){ _t = 0; } }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ apply(); }catch(e1){}
    try{
      if (typeof MutationObserver !== 'undefined' && document.body){
        /* v390 ⚡ apply() 가 바꾸는 것은 홈·커뮤니티·바텀시트 아이콘(#ch3App 바깥)뿐 — BeeChat 내부(#ch3App 자손)의
           잦은 DOM 재조립마다 50ms 디바운스로 전체 apply() 가 돌던 것을 막는다 */
        var mo = new MutationObserver(function(muts){
          try{ if(document.hidden) return; }catch(eHid2){}   /* v413 ⚡ 화면이 꺼져 있으면 쉼 */
          try{
            var app = document.getElementById('ch3App');
            if(app && muts && muts.length){
              var allIn = true;
              for(var i = 0; i < muts.length; i++){
                var mt = muts[i] && muts[i].target;
                if(!mt || mt === app || !app.contains(mt)){ allIn = false; break; }
              }
              if(allIn) return;
            }
          }catch(eF){}
          soon();
        });
        mo.observe(document.body, { childList:true, subtree:true, characterData:true });
      }
    }catch(e2){}
    try{ setTimeout(apply, 120); setTimeout(apply, 400); setTimeout(apply, 1200); setTimeout(apply, 2400); }catch(e3){}
    try{
      setInterval(function(){
        try{ if (document.hidden) return; }catch(eH){}
        try{ if (typeof window.v338PollSkip === 'function' && window.v338PollSkip('v372Icons')) return; }catch(eP){}
        try{ apply(); }catch(e4){}
      }, 900);
    }catch(e5){}
  }
  try{
    if (typeof window !== 'undefined'){
      window.jb372Icons = { version: VERSION, apply: apply, soon: soon, glyph: glyphFor, svg: svgFor, GLYPH: GLYPH, MAP: MAP };
    }
  }catch(eW){}
  try{
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
